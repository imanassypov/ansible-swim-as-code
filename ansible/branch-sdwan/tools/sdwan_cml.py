#!/usr/bin/env python3
"""CML helper for the SD-WAN lab (ansible/branch-sdwan).

Run with the csdwan virtualenv (it ships virl2_client) after `source ../.env`:

  ~/.venvs/csdwan/bin/python tools/sdwan_cml.py wire-mgmt [--lab SDWAN-SWIM]
      Add an unmanaged switch "sdwan-mgmt-sw" uplinked to an external connector
      on bridge1 and cable the Validator, Controller and edge management ports
      (VPN 512) to it. The Manager keeps its own csdwan external connector.

  ~/.venvs/csdwan/bin/python tools/sdwan_cml.py merge BACKUP_DIR --base V15.yaml --out V16.yaml
      Merge the SD-WAN nodes of a `csdwan backup -d` into a campus/DC topology file
      (patched like `csdwan restore` does): sdwan-mgmt-sw uplinked to dc-mgmt-sw,
      he01 cabled to core1/core2 Ethernet1/8 with the core side of the VRF-Lite
      handoff (subinterfaces, static routes to the branch subnets, BGP networks).
      After importing the new file into CML, run `csdwan restore BACKUP_DIR --retry`
      (see README.md).

Credentials come from CML_IP / CML_USER / CML_PASSWORD; addressing from
data-models/branch-sdwan/network.yaml.
"""
from __future__ import annotations

import argparse
import ipaddress
import os
import re
import sys
from pathlib import Path

import yaml
from virl2_client import ClientLibrary

REPO = Path(__file__).resolve().parents[3]
MODEL = REPO / "data-models" / "branch-sdwan" / "network.yaml"
MGMT_SWITCH = "sdwan-mgmt-sw"
MGMT_EXT = "sdwan-mgmt-ext"
MGMT_BRIDGE = "bridge1"


def connect() -> ClientLibrary:
    missing = [v for v in ("CML_IP", "CML_USER", "CML_PASSWORD") if not os.environ.get(v)]
    if missing:
        sys.exit(f"Missing {', '.join(missing)}; run `source .env` in ansible/branch-sdwan first.")
    return ClientLibrary(
        f"https://{os.environ['CML_IP']}",
        os.environ["CML_USER"],
        os.environ["CML_PASSWORD"],
        ssl_verify=False,
    )


def load_model() -> dict:
    return yaml.safe_load(MODEL.read_text())["branch_sdwan"]


def find_lab(cml: ClientLibrary, title: str):
    labs = [lab for lab in cml.all_labs(show_all=True) if lab.title == title]
    if len(labs) != 1:
        sys.exit(f"Expected one lab titled '{title}', found {len(labs)}.")
    lab = labs[0]
    lab.sync()
    return lab


def node_by_label(lab, label: str):
    return next((n for n in lab.nodes() if n.label == label), None)


def interface(node, label: str):
    iface = next((i for i in node.interfaces() if i.label == label), None)
    if iface is None:
        sys.exit(f"{node.label} has no interface {label}.")
    return iface


def mgmt_ports(model: dict) -> list[tuple[str, str]]:
    ports = [
        (c["name"], c["mgmt_interface"])
        for c in model["controllers"]
        if c["type"] != "manager"
    ]
    ports += [(e["name"], e["mgmt_interface"]) for e in model["edges"]]
    return ports


def ensure_switch(lab, label: str, x: int, y: int):
    node = node_by_label(lab, label)
    if node is None:
        node = lab.create_node(label, "unmanaged_switch", x=x, y=y, populate_interfaces=True)
        print(f"created {label}")
    return node


def free_port(node):
    port = next((i for i in node.interfaces() if not i.connected), None)
    return port or node.create_interface()


def wire_mgmt(args) -> None:
    model = load_model()
    cml = connect()
    lab = find_lab(cml, args.lab or model["lab"]["build_lab"])
    switch = ensure_switch(lab, MGMT_SWITCH, -560, 200)

    ext = node_by_label(lab, MGMT_EXT)
    if ext is None:
        ext = lab.create_node(MGMT_EXT, "external_connector", x=-560, y=320, populate_interfaces=True)
        ext.configuration = MGMT_BRIDGE
        print(f"created {MGMT_EXT} on {MGMT_BRIDGE}")
    ext_port = next(iter(ext.interfaces()), None) or ext.create_interface()
    if not ext_port.connected:
        lab.create_link(free_port(switch), ext_port)
        print(f"  {MGMT_SWITCH} -> {MGMT_EXT}")

    for name, ifname in mgmt_ports(model):
        node = node_by_label(lab, name)
        if node is None:
            print(f"  {name} not in lab yet, skipped")
            continue
        iface = interface(node, ifname)
        if iface.connected:
            print(f"  {name}:{ifname} already cabled")
            continue
        lab.create_link(iface, free_port(switch))
        print(f"  {name}:{ifname} -> {MGMT_SWITCH}")

    for node in (switch, ext):
        if not node.is_active():
            node.start(wait=False)
    start_link_interfaces(cml, lab, MGMT_SWITCH)
    print("done")


def start_link_interfaces(cml: ClientLibrary, lab, label: str) -> None:
    """Start the interfaces on both ends of every link to node `label`.

    CML leaves an interface STOPPED when it is cabled while its node runs, so the
    guest sees no carrier until the interface is started.
    """
    lab.sync()
    for link in lab.links():
        ends = (link.interface_a, link.interface_b)
        if label not in (ends[0].node.label, ends[1].node.label):
            continue
        for iface in ends:
            if not iface.node.is_active():
                continue
            url = f"labs/{lab.id}/interfaces/{iface.id}"
            if cml._session.get(url).json().get("state") != "STARTED":
                cml._session.put(f"{url}/state/start")
                print(f"  started {iface.node.label}:{iface.label}")


# ---------------------------------------------------------------------- merge
SDWAN_TAG = "Branch SD-WAN"
MGMT_UPLINK = "dc-mgmt-sw"
X_OFFSET, Y_OFFSET = -1100, 0


def core_config(model: dict, core: str) -> tuple[str, dict[str, list[str]], dict[str, list[str]]]:
    """Ethernet1/8 blocks, static routes and BGP networks for one IP Core switch."""
    vpns = {v["vrf"]: v for v in model["service_vpns"]}
    branch_nets = {}
    for edge in model["edges"]:
        for vrf, lan in (edge.get("lan_interfaces") or {}).items():
            branch_nets.setdefault(vrf, []).append(str(ipaddress.ip_interface(lan["ip"]).network))
    blocks, routes, networks = [], {}, {}
    for edge in model["edges"]:
        for up in edge.get("uplinks") or []:
            if up["peer"] != core:
                continue
            port = up["peer_interface"]
            blocks.append(
                f"interface {port}\n  description {edge['name']} {up['interface']}\n"
                "  no switchport\n  no shutdown\n"
            )
            for vrf, addr in up["vrfs"].items():
                tag = vpns[vrf]["dot1q"]
                peer_len = ipaddress.ip_interface(addr["ip"]).network.prefixlen
                blocks.append(
                    f"interface {port}.{tag}\n"
                    f"  description SD-WAN {vrf} to {edge['name']} {up['interface']}.{tag}\n"
                    f"  encapsulation dot1q {tag}\n  vrf member {vrf}\n"
                    f"  ip address {addr['peer_ip']}/{peer_len}\n  no shutdown\n"
                )
                next_hop = str(ipaddress.ip_interface(addr["ip"]).ip)
                for net in branch_nets.get(vrf, []):
                    routes.setdefault(vrf, []).append(f"  ip route {net} {next_hop}")
                    networks.setdefault(vrf, []).append(f"      network {net}")
    return "\n".join(blocks), routes, networks


def alpine_config(client: dict, gateway: str) -> str:
    """node.cfg for a CML Alpine test client, in the style of the campus/DC hosts."""
    return (
        "# this is a shell script which will be sourced at boot\n"
        f"hostname {client['name']}\n"
        "# configurable user account\n"
        "USERNAME=cisco\n"
        "PASSWORD=cisco\n\n"
        "kill $(cat /var/run/udhcpc.eth0.pid 2>/dev/null) 2>/dev/null\n"
        "ip addr flush dev eth0\n"
        f"ip link set dev eth0 address {client['mac']}\n"
        f"ip addr add {client['ip']} dev eth0\n"
        f"ip route add default via {gateway}"
    )


def patch_core(cfg: str, blocks: str, routes: dict, networks: dict) -> str:
    # NX-OS startup configs list every port; an unused one is an empty block.
    empty = "\ninterface Ethernet1/8\n\n"
    if "interface Ethernet1/8." in cfg or ("interface Ethernet1/8\n" in cfg and empty not in cfg):
        sys.exit("Core config already configures Ethernet1/8; merge into the pre-SD-WAN topology.")
    if empty in cfg:
        cfg = cfg.replace(empty, f"\n{blocks}\n", 1)
    else:
        cfg = cfg.replace("\ninterface mgmt0\n", f"\n{blocks}\ninterface mgmt0\n", 1)
    for vrf, lines in routes.items():
        head = f"\nvrf context {vrf}\n"
        if head not in cfg:
            sys.exit(f"vrf context {vrf} not found in core config.")
        cfg = cfg.replace(head, head + "\n".join(lines) + "\n", 1)
    for vrf, lines in networks.items():
        m = re.search(rf"\n  vrf {vrf}\n    address-family ipv4 unicast\n(      maximum-paths \d+\n)?", cfg)
        if not m:
            sys.exit(f"router bgp vrf {vrf} address-family not found in core config.")
        cfg = cfg[: m.end()] + "\n".join(lines) + "\n" + cfg[m.end():]
    return cfg


def merge(args) -> None:
    from catalyst_sdwan_lab.tasks.restore import _load_backup, _patch_topology

    model = load_model()
    base = yaml.safe_load(args.base.read_text())
    backup, _, tmp = _load_backup(args.backup)
    nodes = {n["label"]: n for n in base["nodes"]}

    # Same patching `csdwan restore` applies before importing a backup.
    cml = connect()
    manager_ip = next(c["mgmt_ip"] for c in model["controllers"] if c["type"] == "manager")
    _patch_topology(
        backup, base["lab"]["title"], manager_ip, f"/{model['management']['prefix_length']}",
        model["management"]["gateway"], 443, os.environ.get("MANAGER_USER", "admin"),
        os.environ["MANAGER_PASSWORD"], False, None, None, cml,
    )

    drop = {n["id"] for n in backup["nodes"] if n["label"] == MGMT_EXT}
    next_node = max(int(n["id"][1:]) for n in base["nodes"]) + 1
    idmap = {}
    for n in backup["nodes"]:
        if n["id"] in drop:
            continue
        idmap[n["id"]] = f"n{next_node}"
        next_node += 1
        n["id"] = idmap[n["id"]]
        n["x"] += X_OFFSET
        n["y"] += Y_OFFSET
        n["tags"] = sorted(set(n.get("tags") or []) | {SDWAN_TAG})
        base["nodes"].append(n)
        if n["label"] in nodes:
            sys.exit(f"Label {n['label']} already exists in {args.base.name}.")
        nodes[n["label"]] = n

    next_link = max(int(link["id"][1:]) for link in base["links"]) + 1
    for link in backup["links"]:
        if link["n1"] in drop or link["n2"] in drop:
            continue
        link["id"] = f"l{next_link}"
        next_link += 1
        link["n1"], link["n2"] = idmap[link["n1"]], idmap[link["n2"]]
        base["links"].append(link)

    def iface(node: dict, label: str, create_slot: bool = False) -> str:
        for i in node["interfaces"]:
            if i["label"] == label:
                return i["id"]
        if not create_slot:
            sys.exit(f"{node['label']} has no interface {label}.")
        slots = [i["slot"] for i in node["interfaces"] if i.get("slot") is not None]
        new_id = f"i{max(int(i['id'][1:]) for i in node['interfaces']) + 1}"
        node["interfaces"].append({"id": new_id, "label": label, "slot": max(slots) + 1, "type": "physical"})
        return new_id

    def connect_ports(a: dict, ia: str, b: dict, ib: str) -> None:
        nonlocal next_link
        base["links"].append(
            {
                "id": f"l{next_link}", "n1": a["id"], "n2": b["id"], "i1": ia, "i2": ib,
                "conditioning": {}, "label": f"{a['label']}-{ia}<->{b['label']}-{ib}",
            }
        )
        next_link += 1

    used = {(link["n1"], link["i1"]) for link in base["links"]} | {(link["n2"], link["i2"]) for link in base["links"]}

    def free_port(node: dict) -> str:
        for i in node["interfaces"]:
            if i.get("type") == "physical" and (node["id"], i["id"]) not in used:
                used.add((node["id"], i["id"]))
                return i["id"]
        sys.exit(f"{node['label']} has no free port.")

    # Management: sdwan-mgmt-sw uplinks to the campus/DC management switch.
    connect_ports(nodes[MGMT_SWITCH], free_port(nodes[MGMT_SWITCH]), nodes[MGMT_UPLINK], free_port(nodes[MGMT_UPLINK]))

    # Headend uplinks to the IP Core, and the core side of the handoff.
    for edge in model["edges"]:
        for up in edge.get("uplinks") or []:
            core = nodes[up["peer"]]
            connect_ports(
                nodes[edge["name"]], iface(nodes[edge["name"]], up["interface"]),
                core, iface(core, up["peer_interface"], create_slot=True),
            )
    for core in {up["peer"] for e in model["edges"] for up in e.get("uplinks") or []}:
        cfg_files = nodes[core]["configuration"]
        blocks, routes, networks = core_config(model, core)
        cfg_files[0]["content"] = patch_core(cfg_files[0]["content"], blocks, routes, networks)

    # Branch LAN test clients: one Alpine per service VPN, cabled to the edge's
    # LAN interface, with a static address and a default route via the edge.
    for edge in model["edges"]:
        edge_node = nodes[edge["name"]]
        for i, client in enumerate(edge.get("clients") or []):
            if client["name"] in nodes:
                sys.exit(f"Label {client['name']} already exists.")
            lan = edge["lan_interfaces"][client["vrf"]]
            gateway = str(ipaddress.ip_interface(lan["ip"]).ip)
            node = {
                "boot_disk_size": None,
                "configuration": [{"name": "node.cfg", "content": alpine_config(client, gateway)}],
                "cpu_limit": None, "cpus": None, "data_volume": None, "hide_links": False,
                "id": f"n{next_node}", "image_definition": None, "label": client["name"],
                "node_definition": "alpine", "parameters": {}, "priority": None,
                "pyats": {"username": None, "password": None, "enable_password": None},
                "ram": None, "tags": sorted({SDWAN_TAG, client["vrf"]}),
                "x": edge_node["x"] - 120 + 120 * i, "y": edge_node["y"] + 200,
                "interfaces": [{"id": "i0", "label": "eth0", "mac_address": None, "type": "physical", "slot": 0}],
            }
            next_node += 1
            base["nodes"].append(node)
            nodes[client["name"]] = node
            connect_ports(node, "i0", edge_node, iface(edge_node, lan["interface"]))

    for ann in backup.get("annotations", []):
        for k in ("x1", "x2"):
            if k in ann:
                ann[k] += X_OFFSET
        base["annotations"].append(ann)
    if not any(a.get("tag") == SDWAN_TAG for a in base.get("smart_annotations", [])):
        base.setdefault("smart_annotations", []).append(
            {
                "tag": SDWAN_TAG, "is_on": True, "padding": 75, "label": SDWAN_TAG,
                "tag_offset_x": 0, "tag_offset_y": 0, "tag_size": 14, "group_distance": 400,
                "thickness": 1, "border_style": "", "fill_color": "#FF8A0017",
                "border_color": "#00000080", "z_index": 3,
            }
        )

    lab = base["lab"]
    marker = backup["lab"]["notes"]
    lab["notes"] = (lab.get("notes") or "").rstrip() + ("\n" if lab.get("notes") else "") + marker
    # lab.version is the CML topology schema version (an enum), not a lab release.
    lab["description"] = (lab.get("description") or "").rstrip() + (
        " Branch SD-WAN (Catalyst SD-WAN 20.18) for SD-WAN SWIM."
    )
    args.out.write_text(yaml.safe_dump(base, sort_keys=False, width=1000))
    if tmp:
        tmp.cleanup()
    print(f"wrote {args.out} (schema {lab.get('version')}, {len(base['nodes'])} nodes, {len(base['links'])} links)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("wire-mgmt", help="cable SD-WAN management ports to bridge1")
    p.add_argument("--lab", help="CML lab title (default: lab.build_lab in network.yaml)")
    p.set_defaults(func=wire_mgmt)
    p = sub.add_parser("merge", help="merge a csdwan backup into a campus/DC topology file")
    p.add_argument("backup", type=Path, help="csdwan backup directory (backup -d)")
    p.add_argument("--base", type=Path, required=True, help="topology to extend, e.g. ...-v15.yaml")
    p.add_argument("--out", type=Path, required=True, help="new topology file, e.g. ...-v16.yaml")
    p.set_defaults(func=merge)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
