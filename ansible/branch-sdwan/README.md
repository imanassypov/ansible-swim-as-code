# Branch SD-WAN — day-1 service VPNs

**Playbooks:** [`playbooks/01_day1_service_vpns.yml`](playbooks/01_day1_service_vpns.yml) (build), [`playbooks/02_cleanup.yml`](playbooks/02_cleanup.yml) (back to day-0)  
**Roles:** [`roles/branch_sdwan_day1/`](roles/branch_sdwan_day1/README.md), [`roles/branch_sdwan_cleanup/`](roles/branch_sdwan_cleanup/README.md)  
**Data model:** [`data-models/branch-sdwan/`](../../data-models/branch-sdwan/README.md) (functional files, assembled at run time)
**Lab topology:** [`data-models/cml/ansible-swim-as-code-v18.yaml`](../../data-models/cml/ansible-swim-as-code-v18.yaml)  
**SWIM:** [branch-swim](../branch-swim/)

A Catalyst SD-WAN 20.18.5 fabric in the campus/DC CML lab: Manager, Validator
and Controller, the HQ headend **he01** (cabled to the IP Core) and six branch
edges in three regions (East, Central and West Canada), all C8000v 17.15.06. It is
the branch half of this repository's software-image-as-code workflow;
[branch-swim](../branch-swim/README.md) upgrades the edges by region through SD-WAN
Manager.

| Layer | What | Where |
|---|---|---|
| Baseline | Control plane, edges onboarded, VPN 512 management, hostnames, admin passwords, cabling, IP Core side of the he01 handoff | **Frozen** into the v18 topology and a `csdwan backup` (built once with [csdwan](https://github.com/cisco-open/sdwan-lab-deployment-tool)); the edges start in config group `branch_sdwan_baseline` |
| Day-0 | The baseline alone: edges in `branch_sdwan_baseline` with VPN 0 and VPN 512, no service VPNs | Where a restore lands with a day-0 backup, and where `02_cleanup.yml` returns the edges |
| Day-1 | Service VPNs 10/20/30 (red/green/blue) on he01 and every branch | **This pipeline** (cisco.catalystwan) |

## Regions and site IDs

Sites are numbered by region; [branch-swim](../branch-swim/README.md) targets
upgrades by these ranges (`regions.yaml`):

| Region | Site IDs | Branch LAN block | Edges |
|---|---|---|---|
| hq | 1–99 | — | he01 (site 1) |
| east | 100–199 | 10.210.0.0/18 | east01 (101), east02 (102) |
| central | 200–299 | 10.210.64.0/18 | central01 (201), central02 (202) |
| west | 300–399 | 10.210.128.0/18 | west01 (301), west02 (302) |

## Addressing

| Node | System IP | Mgmt (VPN 512) | Transport |
|---|---|---|---|
| Manager01 | 100.0.0.1 | 198.18.1.131 eth0 — UI `https://198.18.1.131` | VPN0 172.16.0.1 |
| Validator01 | 100.0.0.201 | 198.18.1.132 eth0 | VPN0 172.16.0.201 |
| Controller01 | 100.0.0.101 | 198.18.1.133 eth0 | VPN0 172.16.0.101 |
| he01 (site 1) | 10.0.0.1 | 198.18.1.135 Gi4 | INET 172.16.1.1 Gi1, MPLS 172.16.2.1 Gi2 |
| east01 (site 101) | 10.0.0.2 | 198.18.1.136 Gi4 | INET 172.16.1.2 Gi1, MPLS 172.16.2.2 Gi2 |
| east02 (site 102) | 10.0.0.3 | 198.18.1.137 Gi4 | INET 172.16.1.3, MPLS 172.16.2.3 |
| central01 (site 201) | 10.0.0.4 | 198.18.1.138 Gi4 | INET 172.16.1.4, MPLS 172.16.2.4 |
| central02 (site 202) | 10.0.0.5 | 198.18.1.139 Gi4 | INET 172.16.1.5, MPLS 172.16.2.5 |
| west01 (site 301) | 10.0.0.6 | 198.18.1.140 Gi4 | INET 172.16.1.6, MPLS 172.16.2.6 |
| west02 (site 302) | 10.0.0.7 | 198.18.1.141 Gi4 | INET 172.16.1.7, MPLS 172.16.2.7 |

System IPs and transport addresses come from csdwan (edge n). `198.18.1.130-.149`
is reserved for SD-WAN management (.142-.149 free for more edges).

**Branch LANs** (sized for up to 20 hosts per segment): the aggregate
`10.210.0.0/16` holds one `/18` per region; a branch's site `/24` is the region
base + `site_id % 100`, split into one `/27` per service VPN, gateway `.1` of
each (5 `/27`s spare):

| Edge | Site /24 | red (VPN 10) Gi5 | green (VPN 20) Gi6 | blue (VPN 30) Gi7 |
|---|---|---|---|---|
| east01 | 10.210.1.0/24 | 10.210.1.0/27 | 10.210.1.32/27 | 10.210.1.64/27 |
| east02 | 10.210.2.0/24 | 10.210.2.0/27 | 10.210.2.32/27 | 10.210.2.64/27 |
| central01 | 10.210.65.0/24 | 10.210.65.0/27 | 10.210.65.32/27 | 10.210.65.64/27 |
| central02 | 10.210.66.0/24 | 10.210.66.0/27 | 10.210.66.32/27 | 10.210.66.64/27 |
| west01 | 10.210.129.0/24 | 10.210.129.0/27 | 10.210.129.32/27 | 10.210.129.64/27 |
| west02 | 10.210.130.0/24 | 10.210.130.0/27 | 10.210.130.32/27 | 10.210.130.64/27 |

he01 Gi5/Gi6 hand off to core1/core2 Ethernet1/8 with dot1q 2/3/4 per VRF
(`198.19.6.0/24`, headend odd, core even). In each VRF the cores route the whole
branch aggregate `10.210.0.0/16` to he01 with a static route and announce it in
that VRF's BGP (core startup configs).

VPN 0 on every edge (baseline transport profile `branch_sdwan_wan`): csdwan's
ECMP default route via the Gateway (INET `172.16.1.254`, MPLS `172.16.2.254`)
plus `198.18.128.50/32` via INET only, so the edges reach the script server's
image store for [branch-swim](../branch-swim/README.md) (the Gateway NATs INET out
through CML; MPLS has no way out).

Alpine test clients (user `cisco`/`cisco`, address and default route in the CML
startup config) sit on the branch LAN ports; east01 has one per VRF, the other
branches one on red (Gi5). Gi6/Gi7 without a client stay down, so those `/27`s
are not advertised until something is cabled:

| Client | VRF / VPN | Edge port | Address | Default route |
|---|---|---|---|---|
| east01-red | red / 10 | east01 Gi5 | 10.210.1.10/27 | 10.210.1.1 |
| east01-green | green / 20 | east01 Gi6 | 10.210.1.42/27 | 10.210.1.33 |
| east01-blue | blue / 30 | east01 Gi7 | 10.210.1.74/27 | 10.210.1.65 |
| east02-red | red / 10 | east02 Gi5 | 10.210.2.10/27 | 10.210.2.1 |
| central01-red | red / 10 | central01 Gi5 | 10.210.65.10/27 | 10.210.65.1 |
| central02-red | red / 10 | central02 Gi5 | 10.210.66.10/27 | 10.210.66.1 |
| west01-red | red / 10 | west01 Gi5 | 10.210.129.10/27 | 10.210.129.1 |
| west02-red | red / 10 | west02 Gi5 | 10.210.130.10/27 | 10.210.130.1 |

Once day-1 is deployed, test from each client to the same VRF in the campus
(e.g. red01 `198.18.101.10`) and the DC (e.g. dc-red01 `10.200.10.10`), or from
the IP Core: `ping 10.210.129.10 vrf red` on core1.

## What day-1 builds

For each `edges[]` entry, a config group `edges[].config_group` (`branch_sdwan_headend`,
`branch_sdwan_<edge>`) made of the
baseline's shared profiles (system, transport with VPN 512, cli,
policy-object of `branch_sdwan_baseline`) plus one service profile:

| Edge | Per service VPN (`service_vpns`) |
|---|---|
| he01 (`uplinks`) | LAN VPN with a dot1q subinterface per uplink (`Gi5.<tag>`, `Gi6.<tag>`) and a static default route via both cores; OMP advertises it to the branches |
| each branch (`lan_interfaces`) | LAN VPN with one LAN interface (`Gi5`/`Gi6`/`Gi7`), one `/27` each |

Each edge also gets a private CLI add-on profile that preserves the baseline CLI
and applies `cdp.enabled` from `fabric.yaml` to LAN/core-facing physical ports.
The shared baseline CLI profile, WAN transports and management are unchanged.

The edge is then released from `branch_sdwan_baseline`, associated with its
group, given its variables (baseline values from the data model, edge admin
password from the vault) and deployed; the play waits until it is `In Sync`.

## Layout

Run from `ansible/branch-sdwan/` on the script server.

| Path | Purpose |
|---|---|
| `playbooks/01_day1_service_vpns.yml` | Assembles and validates the data model, maps it onto the role's variables, runs the role (`-e branch_sdwan_edges=he01` limits the edges) |
| `playbooks/02_cleanup.yml` | **Disruptive, needs `-e branch_sdwan_cleanup_confirm=CLEANUP_OK`.** Returns the edges to day-0 (`-e branch_sdwan_edges=he01` limits the edges) |
| `roles/branch_sdwan_cleanup/` | Per edge: move it back to `branch_sdwan_baseline` and deploy (removes the service VPNs), wait for `In Sync`, delete its day-1 config group and service profile ([role README](roles/branch_sdwan_cleanup/README.md)) |
| `roles/branch_sdwan_model/` | Assembles and validates the functional data model files in `data-models/branch-sdwan/` ([role README](roles/branch_sdwan_model/README.md)); branch-swim uses it too |
| `playbooks/render_data_model.yml` | Prints the assembled data model (read-only) |
| `roles/branch_sdwan_day1/` | Day-1 per edge: use the shared branch LAN service profile (or the headend's dedicated profile), share baseline profiles, release and deploy, wait for `In Sync` ([role README](roles/branch_sdwan_day1/README.md)); templates in `templates/` |
| `library/catalystwan_config_group.py` | Local module on the collection's SDK session: config group lookup, profile sharing/replacement, device release and safe removal of unshared profiles |
| `library/catalystwan_service_profile.py` | Creates the shared branch LAN service profile once; later runs reuse it by name |
| `ansible.cfg` | Selects this inventory, `roles/` and `library/` |
| `inventories/lab/hosts.yml` | Host `manager` (local, calls SD-WAN Manager `198.18.1.131`) |
| `backups/` | [README](backups/README.md), `restore.sh`, `backup.sh` and pinned requirements (tracked); the frozen csdwan backups and `.venv` (git-ignored) |
| `inventories/lab/group_vars/all/vault.yml` | **Git-ignored, vault-encrypted.** `sdwan_manager_username`, `sdwan_manager_password`, `sdwan_edge_admin_password` (template: `vault.yml.example`). branch-swim reads it too |

## Run

It runs from the shared `~/tecops-venv` like every pipeline (cisco.catalystwan
0.3.4 and its pinned SDK `catalystwan==0.41.5.dev2` are in `ansible/requirements.*`).
Create the vault once (README "Set up the vaults"), then:

```bash
cd ~/ansible-swim-as-code/ansible/branch-sdwan
ansible-playbook playbooks/01_day1_service_vpns.yml
ansible-playbook playbooks/01_day1_service_vpns.yml -e branch_sdwan_edges=he01

# back to day-0 (removes the service VPNs; the branch clients lose connectivity)
ansible-playbook playbooks/02_cleanup.yml -e branch_sdwan_cleanup_confirm=CLEANUP_OK
```

A demo cycle is `02_cleanup.yml` → `01_day1_service_vpns.yml`: cleanup leaves
VPN 0 and VPN 512, so branch-swim keeps working at day-0.

## Changing day-1

Branch config groups remain per edge, but all branches share the
`branch_sdwan_lan` service feature profile. Its VPN 10/20/30 interfaces use
device variables for each edge's LAN interface, IP address and mask; the zone
VPN selector should therefore show one shared branch entry per VPN rather than
one entry per branch. Other profiles, such as the headend VPNs, remain separate.
The cleanup playbook removes per-edge config groups and legacy per-edge service
profiles; it intentionally retains `branch_sdwan_lan` for the next day-1 run.

An existing config group is reused, not rebuilt; re-runs share the baseline
profiles, update its private CLI add-on from the data model, keep each edge out
of other groups, and re-deploy the variables (each edge reports `changed`).
The shared service profile is created only when absent and otherwise reused by
name, not reconciled; if its contents were changed manually, verify or remove
it in Manager before running day-1.

To change the shared profile's VPN structure, first run cleanup for every
branch that references it, remove `branch_sdwan_lan` in Manager, then run day-1
to recreate it from the model. The cleanup intentionally leaves the profile
in place for ordinary day-0/day-1 cycles.
CDP changes do not require cleanup: change `branch_sdwan.cdp.enabled` and rerun
day-1. CDP advertises device information; enable it only on trusted LAN/core links.

## Bringing up the SD-WAN nodes after importing v18

The topology holds every node's startup configuration, but not SD-WAN Manager's
database. Restore it from the frozen csdwan backup in
[`backups/`](backups/README.md) (backups git-ignored) with `backups/restore.sh`,
then run day-1; `backups/backup.sh` takes a new backup. The backups README covers the procedure,
the settings file (`~/.csdwan/lab.env`), taking a new backup and
troubleshooting.

## Adding branch edges

1. `cd backups && set -a; . ~/.csdwan/lab.env; set +a` and
   `.venv/bin/csdwan add <n> edges 17.15.06 --lab "$LAB_NAME"` (the serial file
   has 3 spare C8000V entries). csdwan names them `EdgeNN` (system IP 10.0.0.NN)
   and cables only Gi1/Gi2.
2. Add each edge to its region's `edges/<region>.yaml` (name, `site_id` in its region,
   `mgmt_ip` from `.142-.149`, LAN `/27`s by the rule above, `config_group`).
3. In CML, **before the edge's interfaces are needed**: a CML VM only gets the
   NICs that are cabled when it first boots, and csdwan has already booted it.
   Stop it, rename the node, cable Gi4 to `sdwan-mgmt-sw` (wipe the switch first
   if it needs more ports) and the LAN ports, then wipe the edge, decommission it
   in Manager (fresh one-time password), put that OTP into the node's
   cloud-init and start it.
4. `ansible-playbook playbooks/02_cleanup.yml -e branch_sdwan_cleanup_confirm=CLEANUP_OK`
   moves it into the baseline with its hostname, site ID and management address.

## Known issues

- **Gateway (IOL-XE) can stop right after start**: CML's `iol-runner` panics in
  `netio.go` (nil socket write). Start the node again; it boots normally.
- **SD-WAN Manager needs 5-20 minutes after a start** before logins work; until
  then the login page returns 404 and cisco.catalystwan reports a wrong
  username/password.
- The csdwan lab CA (`sign.sdwan_autopod.cisco.com`, self-signed, RSA 2048,
  valid to 2031-10-07) ships a SHA-1-signed copy next to the SHA-256 one. Its
  key is public, so treat this PKI as lab-only.
