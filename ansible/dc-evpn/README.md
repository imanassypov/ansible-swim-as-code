# Data-Center EVPN — Nexus Dashboard Ansible Automation

This pipeline builds the VXLAN EVPN data-center fabric `TECOPS-DC1` on Cisco
Nexus Dashboard 4.3.1 from a declarative YAML model. It also hands the DC
`red`, `green` and `blue` VRFs to the IP Core (`core1`/`core2`), where each VRF
stays its own routing domain and meets the matching campus VRF.

It is a port of the CiscoOne Experience Lab data-center track to the CML
topology in [ansible-swim-as-code-v18.yaml](../../data-models/cml/ansible-swim-as-code-v18.yaml).

## What it builds

| Object | Values |
|---|---|
| Fabric | `TECOPS-DC1`, VXLAN EVPN, iBGP AS `65005`, two spine route reflectors, /31 underlay |
| Switches | dc-spine1 `198.18.1.115`, dc-spine2 `.116` (spine), dc-border1 `.117`, dc-border2 `.120` (border), dc-leaf1 `.118`, dc-leaf2 `.119` (leaf) |
| vPC | dc-leaf1/dc-leaf2, peer-link Ethernet1/3-4 (auto-detected), Port-channel5/6/7 as vPC 5/6/7 |
| VRFs | `red` 50000, `green` 50001, `blue` 50002 (VLAN 2000-2002) |
| Networks | RedNetwork1 `10.200.10.1/24`, GreenNetwork1 `10.200.20.1/24`, BlueNetwork1 `10.200.30.1/24` |
| Hosts (CML v18) | dc-red01 `10.200.10.10`, dc-green01 `10.200.20.10`, dc-blue01 `10.200.30.10`, LACP-bonded to both leaves |
| External fabric | `TECOPS-External`, AS `65002`, Monitor Mode, with `core1` `198.18.1.108` and `core2` `198.18.1.109` |
| Inter-fabric links | dc-border1 Ethernet1/3 → core1 Ethernet1/7 (`198.19.2.98/30`), Ethernet1/4 → core2 Ethernet1/7 (`.102/30`); dc-border2 Ethernet1/3 → core1 Ethernet1/6 (`198.19.2.106/30`), Ethernet1/4 → core2 Ethernet1/6 (`.110/30`); MTU 1500 |
| Handoffs | Twelve L3Outs: each VRF on each of the four inter-fabric links, so each VRF leaves through both border leaves to both cores |

### VRF-Lite handoff and per-VRF IP Core

| L3Out | VRF | Border leaf | Core | dot1q | Border address | Core address |
|---|---|---|---|---:|---|---|
| red-core1 | red | dc-border1 Ethernet1/3.2 | core1 Ethernet1/7.2 | 2 | 198.19.4.1/30 | 198.19.4.2 |
| green-core1 | green | dc-border1 Ethernet1/3.3 | core1 Ethernet1/7.3 | 3 | 198.19.4.5/30 | 198.19.4.6 |
| blue-core1 | blue | dc-border1 Ethernet1/3.4 | core1 Ethernet1/7.4 | 4 | 198.19.4.9/30 | 198.19.4.10 |
| red-core2 | red | dc-border1 Ethernet1/4.2 | core2 Ethernet1/7.2 | 2 | 198.19.4.13/30 | 198.19.4.14 |
| green-core2 | green | dc-border1 Ethernet1/4.3 | core2 Ethernet1/7.3 | 3 | 198.19.4.17/30 | 198.19.4.18 |
| blue-core2 | blue | dc-border1 Ethernet1/4.4 | core2 Ethernet1/7.4 | 4 | 198.19.4.21/30 | 198.19.4.22 |
| border2-red-core1 | red | dc-border2 Ethernet1/3.2 | core1 Ethernet1/6.2 | 2 | 198.19.4.25/30 | 198.19.4.26 |
| border2-green-core1 | green | dc-border2 Ethernet1/3.3 | core1 Ethernet1/6.3 | 3 | 198.19.4.29/30 | 198.19.4.30 |
| border2-blue-core1 | blue | dc-border2 Ethernet1/3.4 | core1 Ethernet1/6.4 | 4 | 198.19.4.33/30 | 198.19.4.34 |
| border2-red-core2 | red | dc-border2 Ethernet1/4.2 | core2 Ethernet1/6.2 | 2 | 198.19.4.37/30 | 198.19.4.38 |
| border2-green-core2 | green | dc-border2 Ethernet1/4.3 | core2 Ethernet1/6.3 | 3 | 198.19.4.41/30 | 198.19.4.42 |
| border2-blue-core2 | blue | dc-border2 Ethernet1/4.4 | core2 Ethernet1/6.4 | 4 | 198.19.4.45/30 | 198.19.4.46 |

The IP Core side is not part of the pipeline. Its configuration is in the
core1/core2 startup configs of
[CML v18](../../data-models/cml/ansible-swim-as-code-v18.yaml). On each core, `vrf red`, `vrf green` and
`vrf blue` are separate routing domains:

- each VRF has eBGP sessions (AS 65002 ↔ 65005) to dc-border1 on
  Ethernet1/7.2/.3/.4 and to dc-border2 on Ethernet1/6.2/.3/.4, and eBGP
  sessions to campus Spine-01/02 (AS 65001) on Ethernet1/1-2 sub-interfaces
  with the same dot1q tags (red 2, green 3, blue 4), with `maximum-paths 2`;
- the DC therefore reaches each core through both border leaves, and losing
  one border leaf or one core leaves every VRF connected;
- a campus VRF therefore reaches only the same DC VRF, through either core;
- the DHCP server connects to both cores (Ethernet1/3) with one subinterface
  per VRF, so each VRF reaches its DHCP server without leaking. Nothing leaks
  into the global table;
- the cores send no default route into the VRFs, and the fabric does not
  advertise one (`dc_vrf_lite_advertise_default_route: false`).

The snippets repeat values the pipeline owns: the addresses and dot1q tags in
`dc_vrf_lite.yml`. Keep them in step when either changes. The campus side
(spine sub-interfaces and per-VRF BGP) comes from the campus-evpn templates;
see [Open items](#open-items).

## How it works

```text
data-models/dc-evpn/host_vars/TECOPS-DC1/*.nac.yaml   declarative model
  -> cisco.nac_dc_vxlan.validate / dtc.create / dtc.deploy   (stages 02, 06)
  -> cisco.dcnm modules -> Nexus Dashboard 198.18.133.101 -> DC switches
dc-evpn/inventory/group_vars/all/*.yml                settings NaC cannot express
  -> cisco.nd nd_manage_* modules                     (stages 03, 04, 05, 07)
```

Nexus as Code reads the model from `playbooks/host_vars/<fabric>/`.
[playbooks/host_vars](playbooks/host_vars) is a relative link to
[data-models/dc-evpn/host_vars](../../data-models/dc-evpn/host_vars), so the
model lives with the other project data models.

## Prerequisites

1. Stage the script server once. This is the shared bootstrap from
   [0.0](../0.0-stage-script-server/README.md). It
   installs the pinned collections, installs the pre-release `cisco.nd` into
   `dc-evpn/collections/`. Then create the encrypted
   `dc-evpn/inventory/group_vars/all/vault.yml` by following
   [Set up the vaults](../../README.md#set-up-the-vaults).
2. Load [ansible-swim-as-code-v18.yaml](../../data-models/cml/ansible-swim-as-code-v18.yaml)
   in CML. It has the vPC peer-link (dc-leaf1/dc-leaf2 Ethernet1/3-4), the
   three DC hosts (each LACP-bonded to Ethernet1/5, 1/6 or 1/7 on both
   leaves), and the per-VRF IP Core configuration. dc-border2
   (`198.18.1.120`) must be cabled as the pipeline expects: Ethernet1/1-2 to
   dc-spine1/dc-spine2 Ethernet1/4 (fabric links, discovered by Nexus
   Dashboard), Ethernet1/3 to core1 Ethernet1/6 and Ethernet1/4 to core2
   Ethernet1/6 (inter-fabric links in `dc_vrf_lite.yml`).
3. Build the lab from CML v18; its core1/core2 startup configs carry the IP Core
   side (see
   [VRF-Lite handoff and per-VRF IP Core](#vrf-lite-handoff-and-per-vrf-ip-core)).
4. Make sure the script server can reach Nexus Dashboard (`198.18.133.101`) and
   the switch management network `198.18.1.0/24`.
5. Before Stage 02, configure the vault's switch user (`net-admin`) for
   SNMPv3 SHA-256/AES-128 on the **six DC fabric switches**. A fresh v18
   import or disk wipe does not carry over this live change. Leave the cores'
   settings alone. Use the existing vaulted switch password in place of
   `<password>`:

   ```text
   snmp-server user net-admin network-operator auth sha-256 <password> priv aes-128 <password>
   ```

   Verify Nexus Dashboard shallow discovery returns `manageable` for all six,
   then save with `copy running-config startup-config` after checking that
   no unrelated running changes would be saved. Do not copy localized keys
   from another instance: each switch derives its keys using its own engine ID.
6. Check that each DC switch has an NX-OS boot variable: `show boot` must not
   say "NXOS variable not set". Nexus Dashboard's import cleanup in stage 02
   needs one (see [Important behavior](#important-behavior)). v14 sets CML's
   default; to fix a running switch:

   ```text
   boot nxos bootflash:/nxos64-
   copy running-config startup-config
   ```

On a server staged before dc-evpn existed, pull the repository and rerun the
bootstrap. To install `cisco.nd` by hand instead:

```bash
cd ansible/dc-evpn
ansible-galaxy collection install -r collections/requirements-cisco-nd.yml -p collections --no-deps --force
```

## Run the pipeline

dc-evpn has its own `ansible.cfg` (its own inventory, plus the local
`cisco.nd` collection), so run it from this directory:

```bash
source ~/tecops-venv/bin/activate
cd ansible/dc-evpn
ansible-playbook playbooks/00_dc_deploy.yml
```

The orchestrator runs each stage as its own `ansible-playbook` process and
stops at the first failure. Each stage's full output is saved under
`evidence/dc-deploy-<run>/`.

| # | Playbook | Collection | Outcome |
|---|---|---|---|
| 01 | `01_discover_serials.yml` | `cisco.nxos` | Reads chassis serials from the 6 DC switches in `dc_switches.yml` and both cores over SSH, then generates `topology_switches.nac.yaml` and `inventory/group_vars/all/dc_device_serials.yml` (both git-ignored). Always reads, even when both files exist |
| 02 | `02_create_dc_fabric.yml` | `cisco.nac_dc_vxlan` / `cisco.dcnm` / `cisco.nd` | Validates the model, then creates the fabric, imports the switches with SNMPv3 SHA-256/AES, and adds the vPC pair, port-channels, VRFs, networks and attachments |
| 03 | `03_fabric_advanced_settings.yml` | `cisco.nd` | VRF-Lite manual mode, telemetry off, location (license tier left at the default) |
| 04 | `04_external_fabric.yml` | `cisco.nd` | `TECOPS-External` fabric in Monitor Mode, adds core1/core2, and builds one `ebgpVrfLite` link per `dc_vrf_lite_links` row (each border leaf to each core) |
| 05 | `05_l3out.yml` | `cisco.nd` | Creates and attaches the twelve L3Outs on both border leaves |
| 06 | `06_recalculate_and_deploy.yml` | `cisco.nac_dc_vxlan` / `cisco.dcnm` | Recalculate and Deploy. Changes the DC switches' running configuration |
| 07 | `07_cleanup.yml` | `cisco.nd` / `cisco.nxos` | Destructive teardown, not run by the orchestrator. Needs `-e dc_cleanup_confirm=CLEANUP_OK` |

Every stage can also be run on its own in the order above.

### Serial discovery in every stage that needs serials

CML gives the N9Kv nodes new serial numbers each time the lab starts, and they
cannot be pinned, so they are read off the devices instead of being stored in
git. The logic is in
[`playbooks/shared/discover_serials.yml`](playbooks/shared/discover_serials.yml).
Stage 01 imports it and always reads. Stages 02, 04 and 05, and the
[dc-swim](../dc-swim/README.md) pipeline, import it as their first play
(tagged `always`):

- When both generated files exist and hold a serial for every device in
  `dc_switches.yml` and `dc_external_settings.yml` (and the switch model carries
  the same serials and roles), it skips the SSH reads (about a second).
- Otherwise, for example after a lab restart or on a fresh checkout such as an
  AWX job, it reads the serials over SSH and writes both files first.
- `-e dc_rediscover=true` forces a fresh read from any of these playbooks.

Either way it sets `dc_device_serials` on every host of the run, because
Ansible does not re-read `group_vars` files written during a run.

## Intent and configuration

| File | Holds |
|---|---|
| `data-models/dc-evpn/host_vars/TECOPS-DC1/global.nac.yaml` | Fabric name, type, ASN, route reflectors, VNI ranges, SNMPv3 discovery authentication |
| `.../underlay.nac.yaml` | /31 underlay links |
| `.../topology_switches.nac.yaml.example` | Switches, roles, management IPs, vPC port-channels. Stage 01 copies it and fills in the serials |
| `.../topology_vpc.nac.yaml` | dc-leaf1/dc-leaf2 vPC pair |
| `.../vrfs.nac.yaml`, `.../networks.nac.yaml` | VRFs, networks, anycast gateways and attach groups |
| `inventory/group_vars/all/dc_switches.yml` | Switch names, management IPs and roles (single source for stage 01) |
| `inventory/group_vars/all/dc_external_settings.yml` | External fabric settings and the IP Core devices |
| `inventory/group_vars/all/dc_vrf_lite.yml` | VRF-Lite fabric mode, links (each with its `border` leaf), and L3Out rows. Read by stages 03-05 and 07 |
| `inventory/group_vars/all/dc_advanced_settings.yml` | Fabric options with no Nexus as Code key |
| `inventory/group_vars/all/vault.yml` | Encrypted Nexus Dashboard and NX-OS credentials ([example](inventory/group_vars/all/vault.yml.example)) |

The model is the source of truth. To change the fabric, edit the model and
rerun the pipeline. Rerunning converges the controller onto the YAML.

## Important behavior

- Stage 02 imports the six DC switches with `preserve_config: false` and
  `greenfield_cleanup: Enable`. Nexus Dashboard adds them in Migration mode,
  then cleans their running configuration without a reload and without
  prompting (`switchCleanupWithoutReload`). When the cleanup succeeds, they
  move to Normal within a few minutes.
- Before running Stage 02, configure the vaulted switch user on each fabric
  switch for SNMPv3 SHA-256 authentication and AES-128 privacy, and verify
  Dashboard shallow discovery. Stage 02 uses `cisco.nd.nd_manage_switches`
  for inventory so `SHA_256_AES` reaches Dashboard; the legacy discovery
  module does not support SHA-256. Nexus as Code still renders the fabric
  and manages the remaining intent. The inventory module does not deploy
  fabric configuration.
- The cleanup logs in to each switch over SSH with the switch's LAN
  credentials. The pre-release module saves them only after the cleanup has
  finished, so Dashboard reported "Failed to get SSH connection for switch
  cleanup" and the switches stayed in Migration mode. Stage 02 therefore
  runs the import in the background. As soon as Dashboard lists the switches,
  it saves the vaulted credentials and recalculates the fabric (a config save
  with no deploy), so Dashboard retries the cleanup. To recover by hand, save
  the LAN credentials for the switches in Dashboard, then run Recalculate.
- The cleanup needs a valid NX-OS boot variable. The CML topology sets CML's
  default, `boot nxos bootflash:/nxos64-`. If `show boot` says "NXOS variable
  not set", the cleanup fails and ND records "Boot variables are not set on
  the switch running-config" in the fabric's errors. The switches then stay
  in Migration mode. Fix the switch with `boot nxos bootflash:/nxos64-` and
  `copy running-config startup-config`; ND then retries the cleanup on its
  own. The 1000 s httpapi timeouts are deliberate.
- Stage 02 cleans the DC switches and stages 03-05 only write intent to Nexus
  Dashboard. Stage 06 pushes the fabric configuration. Nothing in the
  pipeline changes the cores.
- The External fabric is in Monitor Mode, so Nexus Dashboard never writes to
  the cores.
- `07_cleanup.yml` removes the L3Outs, overlays, links, switches and both
  fabrics, then strips the VRF-Lite sub-interfaces and defaults Ethernet1/3-4
  on each border leaf (dc-border1 and dc-border2). It does not touch the cores; their per-VRF configuration
  stays in place.

## Maintainer notes

Carried over from the reference pipeline, where they were validated on Nexus
Dashboard 4.2.1:

- **Separate processes.** ansible-core keys persistent connections on address,
  port, user and connection type, not on `ansible_network_os`. A `cisco.nd`
  stage could therefore reuse the `cisco.dcnm` httpapi connection that a
  previous stage left open. The orchestrator avoids this by running each stage
  in its own process. Stage 02 also resets the connection before and after
  the switch import because it uses both plugins in one play.
- **Chassis serial.** Use the chassis serial from `show inventory | json`. On
  Nexus 9000v, `show version` reports the supervisor board ID instead. The
  `name` field arrives with literal quotes, so it is matched by substring.
- **`cisco.nd` pre-release (planned update, end of 2026).** `cisco.nd` is pinned
  to commit `671e596` of `CiscoDevNet/ansible-nd` develop; the released 1.5.0 has
  no `nd_manage_*` modules. The collection is expected to move from pre-release
  to a full release (2.0.0) by the end of 2026, and this project must then be
  updated:
  - Pin the released version in [`../requirements.yml`](../requirements.yml) and
    delete [`collections/requirements-cisco-nd.yml`](collections/requirements-cisco-nd.yml),
    the vendored `collections/ansible_collections/`, and the `collections_path`
    override in [`ansible.cfg`](ansible.cfg).
  - Remove the pre-release install task from the
    [script-server bootstrap](../0.0-stage-script-server/roles/script_server_bootstrap/tasks/main.yml),
    and its protect filter from [`sync-stage-server.sh`](../../sync-stage-server.sh)
    (and the separate collections path in the AWX execution environment, once built).
  - Re-test stages 02, 03, 04, 05 and 07 (they use `nd_manage_*` modules or
    `nd_rest`), since module arguments may change between the pinned commit and
    the release; re-check SHA-256 discovery and the workarounds noted here
    (L3Out paging, telemetry).
  - Check whether a `cisco.nac_dc_vxlan` release then runs on `cisco.nd`; if so,
    the remaining Nexus as Code tasks in stages 02 and 06 can move from
    `cisco.dcnm.dcnm` to `cisco.nd.nd`.
- **L3Out `local-as`.** Stage 05 sets no DC-side `local_asn`. ND renders it
  as `local-as <ASN>` even when it equals the fabric's own AS (65005), which
  prepends 65005 to every route from the cores; the border leaves then never
  advertise those routes into EVPN, and the leaves learn no campus routes.
  Without it the border neighbor is a plain `remote-as 65002`.
- **Stage 05 and the 10-item page.** ND returns 10 L3Outs per page by default,
  and `nd_manage_l3out` reads only the first page. With 12 L3Outs it would
  re-create the two it cannot see and fail with "L3Out already exists". Stage 05
  therefore reads the list itself (`max=1000`), passes the module only the
  missing L3Outs, and attaches with one `nd_rest` POST to
  `l3OutActions/attach`. Existing L3Outs are not updated: to change one,
  delete it (or run stage 07) and rerun stage 05.
- **Stage 03 and module defaults.** `nd_manage_fabric_ibgp_vxlan
  state: merged` builds a full `PUT` of the fabric. Undeclared options can be
  sent with module defaults (for example in-band telemetry and traffic
  analytics `enabled`), so declare every option that matters in
  `dc_advanced_settings.yml`. A `gathered` read runs first, because `merged`
  against a missing fabric tries to create it.
- **Stage 04 safety and links.**
  - `nd_manage_switches` saves and deploys by default, so stage 04 turns both
    off, and Monitor Mode is a second guard.
  - `nd_manage_l3out` does not create links, so `nd_manage_links` builds them.
    Always set `link_mtu`; omitted template inputs fall back to policy
    defaults such as 9216.
- **Stage 05 L3Out quirks.**
  - `interface_name` must be the sub-interface (`Ethernet1/3.2`).
  - Updating an L3Out resets `attach`, so stage 05 re-attaches. The module
    reports `changed` on every attach, and attach failures arrive as
    warnings, so `failed_when` checks for them.
  - `tasks/l3out_config.yml` must build its list with a single-expression
    `set_fact` loop.
- **Stage 06 needs two calls.** `config-save` recalculates, but switches only
  read Out-of-Sync after `config-preview`, which is what the NaC deploy role
  selects on.
- **Stage 07 order.** The order is L3Outs → overlays → links → switches →
  fabrics → border-leaf sub-interfaces. Switch removal uses `force=true`
  because an unforced border-leaf removal fails. Links are matched by border
  leaf and port (`src_switch_name` + `src_interface_name`), because both
  border leaves use Ethernet1/3-4; each border leaf is cleaned over SSH for
  its own parent ports only.
- **Several border leaves.** There is no single border-leaf variable. Each
  `dc_vrf_lite_links` row names its `border` switch, and
  `dc_vrf_lite_border_leaves` is derived from the rows. An L3Out's border is
  the `border` of its `link`. Stages 04 and 05 check that every border is a
  `dc_switches.yml` switch with role `border`, that link names and
  border/port pairs are unique, and that each border is in the attach group
  of every VRF it hands off. L3Out names are the ND identity, so they must be
  unique across border leaves (dc-border2 rows use a `border2-` prefix).
- **Data model rules.**
  - Port-channel descriptions must be plain ASCII; an em dash causes HTTP 500.
  - A vPC pair cannot be edited in place.
  - Always set `vlan_id` on VRFs and networks.

## Open items

- **Campus side of the per-VRF handoff.** The cores are configured. The
  campus Spine-01/02 sub-interfaces (dot1q 2/3/4) and per-VRF BGP come from
  the campus-evpn templates (Building P0); until campus-evpn stages 06 and 09
  deploy them, the cores' campus sessions stay Idle.
- **Blue RADIUS.** Blue 802.1X/MAB sends RADIUS to `198.18.133.27` in vrf
  blue, which used to be reached through dmz1 and is not routed inside the
  core VRFs now.
- **Tenant multicast through the enterprise RP.** The cores leak the RP
  `198.19.1.254/32` into each VRF, and each VRF exports the campus tenant
  prefixes back into the global table, so the RP and the tenants can reach
  each other. Full per-VRF PIM to an RP in the default VRF also needs PIM on
  the core and campus-spine VRF subinterfaces and NX-OS cross-VRF multicast
  RPF (extranet) on the cores. Neither is built yet.
- **Fabric verification stage.** The reference track's verify report
  is intentionally not ported, so pyATS/Genie is not required.
- **First run on Nexus Dashboard 4.3.1.** The reference was validated on ND
  4.2.1.10. Confirm these on the first v14 run:
  - NX-OS core discovery over SNMPv3 into the External fabric.
  - vPC on NX-OSv 10.6.
  - LACP bonding on the CML Alpine hosts. BusyBox `ip` cannot set bond
    options, so the v14 host startup configs set 802.3ad through sysfs. They
    also set the virtio NIC speed/duplex with `ethtool`, which 802.3ad needs.
