#!/usr/bin/env python3
"""Stage the branch SD-WAN BASELINE on SD-WAN Manager (one-time, then frozen).

The baseline is the minimal configuration the branch-sdwan day-1 pipeline builds on.
It is applied once to the csdwan-built lab, then frozen with `csdwan backup` and the
import into the campus/DC lab (see README.md). It is not part of a pipeline.

  controllers  Validator/Controller VPN 512 management (eth0) through the 20.18
               control-component settings, and their admin password.
  edges        Transport profile branch_sdwan_wan (copy of csdwan's edge_basic_wan
               plus management VPN 512 on the mgmt interface) and config group
               branch_sdwan_baseline (edge_basic system/cli/policy profiles +
               branch_sdwan_wan). The edges move to it from edge_basic with their
               hostname, management IP and admin password.

Run with the catalystwan virtualenv after `source .env` (MANAGER_IP/USER/PASSWORD):
  ~/.venvs/catalystwan/bin/python tools/stage_baseline.py [controllers] [edges] [backup-prep]

  backup-prep  Sets the controller admin password back to csdwan's default
               (CSDWAN_CONTROLLER_PASSWORD in .env), which `csdwan backup` uses.

Addressing comes from data-models/branch-sdwan/network.yaml. Every step looks its
objects up by name first, so a re-run only fills what is missing.
"""
from __future__ import annotations

import ipaddress
import logging
import os
import sys
import time
import warnings
from pathlib import Path

import yaml
from catalystwan.session import create_manager_session

warnings.filterwarnings("ignore")
logging.disable(logging.CRITICAL)

MODEL = Path(__file__).resolve().parents[3] / "data-models" / "branch-sdwan" / "network.yaml"
SOURCE_GROUP = "edge_basic"
WAN_PROFILE = "branch_sdwan_wan"
BASELINE_GROUP = "branch_sdwan_baseline"
SHARED_TYPES = ("system", "cli", "policy-object")
FP = "dataservice/v1/feature-profile/sdwan"


def log(msg: str) -> None:
    print(msg, flush=True)


class Manager:
    def __init__(self) -> None:
        missing = [v for v in ("MANAGER_IP", "MANAGER_PASSWORD") if not os.environ.get(v)]
        if missing:
            sys.exit(f"Missing {', '.join(missing)}; run `source .env` in ansible/branch-sdwan first.")
        self.user = os.environ.get("MANAGER_USER", "admin")
        self.password = os.environ["MANAGER_PASSWORD"]
        self.s = create_manager_session(
            url=os.environ["MANAGER_IP"], username=self.user, password=self.password, port=443
        )

    def call(self, method: str, path: str, body=None):
        r = self.s.request(method, path, json=body)
        if not r.ok:
            sys.exit(f"{method} {path} -> HTTP {r.status_code}: {r.text[:600]}")
        return r.json() if r.text else None

    def wait(self, task_id: str, label: str, timeout: int = 900) -> None:
        deadline = time.time() + timeout
        while time.time() < deadline:
            data = self.call("GET", f"dataservice/device/action/status/{task_id}")
            if data.get("summary", {}).get("status") == "done":
                failed = [d for d in data.get("data", []) if d.get("status") == "Failure"]
                if failed:
                    sys.exit(f"{label} failed: {[d.get('activity', [])[-1:] for d in failed]}")
                log(f"  {label}: done")
                return
            time.sleep(10)
        sys.exit(f"{label}: timed out after {timeout}s")


def gl(value):
    return {"optionType": "global", "value": value}


def var(name: str):
    return {"optionType": "variable", "value": "{{" + name + "}}"}


def mask(prefix_length: int) -> str:
    return str(ipaddress.IPv4Network(f"0.0.0.0/{prefix_length}").netmask)


# ---------------------------------------------------------------- controllers
def stage_controllers(m: Manager, model: dict) -> None:
    log("Controllers: VPN 512 management and admin password")
    mgmt = model["management"]
    by_ip = {d["system-ip"]: d["uuid"] for d in m.call("GET", "dataservice/system/device/controllers")["data"]}
    targets = [c for c in model["controllers"] if c["type"] != "manager"]
    uuids = []
    for c in targets:
        uuid = by_ip.get(c["system_ip"])
        if not uuid:
            sys.exit(f"{c['name']} ({c['system_ip']}) is not onboarded.")
        uuids.append(uuid)
        url = f"dataservice/v1/control-component/devices/{uuid}/settings"
        r = m.s.get(url)
        if not r.ok:
            # csdwan converts only the Controller; the Validator starts in CLI mode.
            m.call("POST", f"{url}/config-to-settings")
            log(f"  {c['name']}: converted to settings")
            r = m.s.get(url)
        payload = r.json()["payload"]
        want = {
            "ipRoute": {"route": [{"prefix": "0.0.0.0/0", "nextHop": [{"address": mgmt["gateway"]}]}]},
            "interface": [
                {
                    "ifName": c["mgmt_interface"],
                    "ip": {"address": f"{c['mgmt_ip']}/{mgmt['prefix_length']}"},
                    "shutdown": False,
                }
            ],
        }
        if payload.get("vpn", {}).get("management") != want:
            payload.setdefault("vpn", {})["management"] = want
            m.call("POST", url, payload)
            log(f"  {c['name']}: VPN 512 {c['mgmt_interface']} {c['mgmt_ip']}")

    settings = m.call("GET", "dataservice/v1/control-component/network-settings")["payload"]
    settings["aaa"]["user"] = [{"name": "admin", "password": m.password}]
    m.call("POST", "dataservice/v1/control-component/network-settings", settings)
    log("  admin password set to MANAGER_PASSWORD")

    task = m.call(
        "POST",
        "dataservice/v1/control-component/devices/settings/deploy",
        {"devices": [{"id": u} for u in uuids]},
    )
    m.wait(task["id"], "controller settings deploy")


# ---------------------------------------------------------------------- edges
def config_groups(m: Manager) -> dict:
    return {g["name"]: g for g in m.call("GET", "dataservice/v1/config-group")}


def strip(parcel: dict) -> dict:
    p = parcel["payload"]
    return {"name": p["name"], "description": p.get("description", ""), "data": p["data"]}


def mgmt_vpn_parcel(mgmt: dict) -> dict:
    return {
        "name": "branch_sdwan_vpn512",
        "description": "Management VPN 512 on the CML management network",
        "data": {
            "vpnId": {"optionType": "default", "value": 512},
            "name": gl("Management"),
            "dnsIpv4": {"primaryDnsAddressIpv4": gl(mgmt["dns"])},
            "ipv4Route": [
                {
                    "prefix": {"ipAddress": gl("0.0.0.0"), "subnetMask": gl("0.0.0.0")},
                    "gateway": gl("nextHop"),
                    "nextHop": [{"address": gl(mgmt["gateway"]), "distance": gl(1)}],
                }
            ],
        },
    }


def mgmt_if_parcel(ifname: str) -> dict:
    return {
        "name": "branch_sdwan_vpn512_mgmt",
        "description": "Management interface, address per device",
        "data": {
            "shutdown": gl(False),
            "interfaceName": gl(ifname),
            "description": gl("CML management"),
            "intfIpAddress": {
                "static": {
                    "staticIpV4AddressPrimary": {
                        "ipAddress": var("vpn512_mgmt_ip"),
                        "subnetMask": var("vpn512_mgmt_mask"),
                    }
                }
            },
            "advanced": {
                "ipMtu": {"optionType": "default", "value": 1500},
                "arpTimeout": {"optionType": "default", "value": 1200},
                "loadInterval": {"optionType": "default", "value": 30},
                "ipDirectedBroadcast": {"optionType": "default", "value": False},
                "icmpRedirectDisable": {"optionType": "default", "value": True},
            },
        },
    }


def ensure_wan_profile(m: Manager, src_profile_id: str, model: dict) -> str:
    profiles = {p["profileName"]: p for p in m.call("GET", f"{FP}/transport")}
    if WAN_PROFILE in profiles:
        pid = profiles[WAN_PROFILE]["profileId"]
    else:
        pid = m.call(
            "POST",
            f"{FP}/transport",
            {"name": WAN_PROFILE, "description": "edge_basic_wan + management VPN 512 (baseline)"},
        )["id"]
        log(f"  created transport profile {WAN_PROFILE}")
    have = m.call("GET", f"{FP}/transport/{pid}").get("associatedProfileParcels", [])
    have_names = {p["payload"]["name"] for p in have}

    src = m.call("GET", f"{FP}/transport/{src_profile_id}").get("associatedProfileParcels", [])
    for vpn in (p for p in src if p["parcelType"] == "wan/vpn"):
        if vpn["payload"]["name"] in have_names:
            continue
        # The profile listing has names only; read each parcel for its data.
        src_vpn = f"{FP}/transport/{src_profile_id}/wan/vpn/{vpn['parcelId']}"
        vid = m.call("POST", f"{FP}/transport/{pid}/wan/vpn", strip(m.call("GET", src_vpn)))["parcelId"]
        for sub in vpn.get("subparcels", []):
            body = strip(m.call("GET", f"{src_vpn}/interface/ethernet/{sub['parcelId']}"))
            m.call("POST", f"{FP}/transport/{pid}/wan/vpn/{vid}/interface/ethernet", body)
        log(f"  copied {vpn['payload']['name']} with {len(vpn.get('subparcels', []))} interfaces")

    if "branch_sdwan_vpn512" not in have_names:
        ifnames = {e["mgmt_interface"] for e in model["edges"]}
        if len(ifnames) != 1:
            sys.exit(f"Edges must share one management interface name, got {ifnames}.")
        vid = m.call("POST", f"{FP}/transport/{pid}/management/vpn", mgmt_vpn_parcel(model["management"]))[
            "parcelId"
        ]
        m.call(
            "POST",
            f"{FP}/transport/{pid}/management/vpn/{vid}/interface/ethernet",
            mgmt_if_parcel(ifnames.pop()),
        )
        log("  added management VPN 512")
    return pid


def stage_edges(m: Manager, model: dict) -> None:
    log("Edges: config group branch_sdwan_baseline")
    groups = config_groups(m)
    if SOURCE_GROUP not in groups:
        sys.exit(f"Config group {SOURCE_GROUP} (created by csdwan deploy) not found.")
    src = groups[SOURCE_GROUP]
    wan_src = next(p["id"] for p in src["profiles"] if p["type"] == "transport")
    wan_id = ensure_wan_profile(m, wan_src, model)
    shared = [p["id"] for p in src["profiles"] if p["type"] in SHARED_TYPES]

    if BASELINE_GROUP not in groups:
        m.call(
            "POST",
            "dataservice/v1/config-group",
            {
                "name": BASELINE_GROUP,
                "description": "Branch SD-WAN baseline (frozen into the lab)",
                "solution": "sdwan",
                "profiles": [{"id": i} for i in shared + [wan_id]],
            },
        )
        log(f"  created config group {BASELINE_GROUP}")
        groups = config_groups(m)
    gid = groups[BASELINE_GROUP]["id"]

    edges = {
        d["system-ip"]: d["uuid"]
        for d in m.call("GET", "dataservice/system/device/vedges")["data"]
        if d.get("system-ip")
    }
    uuids = []
    for e in model["edges"]:
        if e["system_ip"] not in edges:
            sys.exit(f"{e['name']} ({e['system_ip']}) is not onboarded.")
        uuids.append(edges[e["system_ip"]])

    for name, g in groups.items():
        if name == BASELINE_GROUP:
            continue
        assoc = m.call("GET", f"dataservice/v1/config-group/{g['id']}/device/associate").get("devices", [])
        move = [d["id"] for d in assoc if d["id"] in uuids]
        if move:
            m.call(
                "DELETE",
                f"dataservice/v1/config-group/{g['id']}/device/associate",
                {"devices": [{"id": u} for u in move]},
            )
            log(f"  released {len(move)} edge(s) from {name}")

    m.call("PUT", f"dataservice/v1/config-group/{gid}/device/associate", {"devices": [{"id": u} for u in uuids]})

    mgmt_mask = mask(model["management"]["prefix_length"])
    devices = []
    for e, uuid in zip(model["edges"], uuids):
        n = int(e["system_ip"].split(".")[-1])
        variables = {
            # csdwan's edge_basic values (see csdwan tasks/add.py), unchanged.
            "system_ip": e["system_ip"],
            "site_id": e["site_id"],
            "pseudo_commit_timer": 300,
            "ipv6_strict_control": False,
            "vpn0_gi1_inet_ip": f"172.16.1.{n}",
            "vpn0_gi1_inet_mask": "255.255.255.0",
            "vpn0_gi2_mpls_ip": f"172.16.2.{n}",
            "vpn0_gi2_mpls_mask": "255.255.255.0",
            # Baseline.
            "host_name": e["name"],
            "aaa_password": m.password,
            "vpn512_mgmt_ip": e["mgmt_ip"],
            "vpn512_mgmt_mask": mgmt_mask,
        }
        devices.append({"device-id": uuid, "variables": [{"name": k, "value": v} for k, v in variables.items()]})
    m.call("PUT", f"dataservice/v1/config-group/{gid}/device/variables", {"solution": "sdwan", "devices": devices})

    task = m.call("POST", f"dataservice/v1/config-group/{gid}/device/deploy", {"devices": [{"id": u} for u in uuids]})
    m.wait(task["parentTaskId"], "config group deploy")
    for e in model["edges"]:
        log(f"  {e['name']}: {e['system_ip']} VPN 512 {e['mgmt_interface']} {e['mgmt_ip']}")


def prepare_backup(m: Manager) -> None:
    """Set the controller admin password to the one csdwan expects.

    csdwan backup logs in to the controller consoles with its built-in controller
    password (CSDWAN_CONTROLLER_PASSWORD in .env); run `controllers` again after
    the backup (or after csdwan restore).
    """
    password = os.environ.get("CSDWAN_CONTROLLER_PASSWORD")
    if not password:
        sys.exit("Set CSDWAN_CONTROLLER_PASSWORD in .env to csdwan's controller console password.")
    log("Controllers: admin password back to csdwan's for csdwan backup")
    settings = m.call("GET", "dataservice/v1/control-component/network-settings")["payload"]
    settings["aaa"]["user"] = [{"name": "admin", "password": password}]
    m.call("POST", "dataservice/v1/control-component/network-settings", settings)
    uuids = [
        d["uuid"]
        for d in m.call("GET", "dataservice/system/device/controllers")["data"]
        if d.get("deviceType") in ("vsmart", "vbond")
    ]
    task = m.call(
        "POST",
        "dataservice/v1/control-component/devices/settings/deploy",
        {"devices": [{"id": u} for u in uuids]},
    )
    m.wait(task["id"], "controller settings deploy")


def main() -> None:
    phases = sys.argv[1:] or ["controllers", "edges"]
    unknown = set(phases) - {"controllers", "edges", "backup-prep"}
    if unknown:
        sys.exit(f"Unknown phase(s): {', '.join(sorted(unknown))}")
    model = yaml.safe_load(MODEL.read_text())["branch_sdwan"]
    m = Manager()
    try:
        if "controllers" in phases:
            stage_controllers(m, model)
        if "edges" in phases:
            stage_edges(m, model)
        if "backup-prep" in phases:
            prepare_backup(m)
    finally:
        m.s.close()


if __name__ == "__main__":
    main()
