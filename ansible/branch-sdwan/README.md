# Branch SD-WAN — day-1 service VPNs

**Playbook:** [`playbooks/01_day1_service_vpns.yml`](playbooks/01_day1_service_vpns.yml)  
**Role:** [`roles/branch_sdwan_day1/`](roles/branch_sdwan_day1/README.md)  
**Data model:** [`data-models/branch-sdwan/network.yaml`](../../data-models/branch-sdwan/network.yaml)  
**Lab topology:** [`data-models/cml/ansible-swim-as-code-v16.yaml`](../../data-models/cml/ansible-swim-as-code-v16.yaml)  
**SWIM:** [branch-swim](../branch-swim/)

A minimal Catalyst SD-WAN 20.18.5 fabric in the campus/DC CML lab: Manager,
Validator and Controller, headend **he01** (cabled to the IP Core) and branch
**branch01**, both C8000v 17.15.06. It is the branch half of this repository's
software-image-as-code workflow; [branch-swim](../branch-swim/) upgrades the
edges through SD-WAN Manager.

| Layer | What | Where |
|---|---|---|
| Baseline | Control plane, edges onboarded, VPN 512 management, hostnames, admin passwords, cabling, IP Core side of the he01 handoff | **Frozen** into the v16 topology and a `csdwan backup` (built once with [csdwan](https://github.com/cisco-open/sdwan-lab-deployment-tool)); the edges start in config group `branch_sdwan_baseline` |
| Day-1 | Service VPNs 10/20/30 (red/green/blue) on he01 and branch01 | **This pipeline** (cisco.catalystwan) |

## Addressing

| Node | System IP | Mgmt (VPN 512) | Transport |
|---|---|---|---|
| Manager01 | 100.0.0.1 | 198.18.1.131 eth0 — UI `https://198.18.1.131` | VPN0 172.16.0.1 |
| Validator01 | 100.0.0.201 | 198.18.1.132 eth0 | VPN0 172.16.0.201 |
| Controller01 | 100.0.0.101 | 198.18.1.133 eth0 | VPN0 172.16.0.101 |
| he01 (site 1) | 10.0.0.1 | 198.18.1.135 Gi4 | INET 172.16.1.1 Gi1, MPLS 172.16.2.1 Gi2 |
| branch01 (site 2) | 10.0.0.2 | 198.18.1.136 Gi4 | INET 172.16.1.2 Gi1, MPLS 172.16.2.2 Gi2 |

he01 Gi5/Gi6 hand off to core1/core2 Ethernet1/8 with dot1q 2/3/4 per VRF
(`198.19.6.0/24`, headend odd, core even). The cores route the branch subnets
`10.210.{10,20,30}.0/24` to he01 with static routes and announce them in each
VRF's BGP (core startup configs). `198.18.1.130-.139` is reserved for SD-WAN
management.

Branch LAN test clients (Alpine, user `cisco`/`cisco`, address and default route
in the CML startup config) sit on branch01's service-VPN interfaces, whose
addresses (`.1`) come from day-1:

| Client | VRF / VPN | branch01 port | Address | Default route |
|---|---|---|---|---|
| br-red01 | red / 10 | Gi5 | 10.210.10.10/24 | 10.210.10.1 |
| br-green01 | green / 20 | Gi6 | 10.210.20.10/24 | 10.210.20.1 |
| br-blue01 | blue / 30 | Gi7 | 10.210.30.10/24 | 10.210.30.1 |

Once day-1 is deployed, test from each client to the same VRF in the campus
(e.g. red01 `198.18.101.10`) and the DC (e.g. dc-red01 `10.200.10.10`).

## What day-1 builds

For each `edges[]` entry, a config group `edges[].config_group` made of the
baseline's shared profiles (system, transport with VPN 512, cli,
policy-object of `branch_sdwan_baseline`) plus one service profile:

| Edge | Per service VPN (`service_vpns`) |
|---|---|
| he01 (`uplinks`) | LAN VPN with a dot1q subinterface per uplink (`Gi5.<tag>`, `Gi6.<tag>`) and a static default route via both cores; OMP advertises it to the branches |
| branch01 (`lan_interfaces`) | LAN VPN with one LAN interface (`Gi5`/`Gi6`/`Gi7`) |

The edge is then released from `branch_sdwan_baseline`, associated with its
group, given its variables (baseline values from the data model, edge admin
password from the vault) and deployed; the play waits until it is `In Sync`.

## Layout

Run from `ansible/branch-sdwan/` on the script server.

| Path | Purpose |
|---|---|
| `playbooks/01_day1_service_vpns.yml` | Validates `network.yaml`, maps it onto the role's variables, runs the role (`-e branch_sdwan_edges=he01` limits the edges) |
| `roles/branch_sdwan_day1/` | Day-1 per edge: create the config group with its service profile, share the baseline profiles, release and deploy, wait for `In Sync` ([role README](roles/branch_sdwan_day1/README.md)); service profile template in `templates/service_profile.yml.j2` |
| `library/catalystwan_config_group.py` | Local module on the collection's SDK session: config group lookup by name and sync status, profile sharing, device release, delete |
| `ansible.cfg` | Selects this inventory, `roles/` and `library/` |
| `inventories/lab/hosts.yml` | Host `manager` (local, calls SD-WAN Manager `198.18.1.131`) |
| `inventories/lab/group_vars/all/vault.yml` | **Git-ignored, vault-encrypted.** `sdwan_manager_username`, `sdwan_manager_password`, `sdwan_edge_admin_password` (template: `vault.yml.example`). branch-swim reads it too |

## Run

The script server's bootstrap builds the SD-WAN virtualenv `~/sdwan-venv`
(`--tags sdwan_venv`): cisco.catalystwan 0.3.4 needs its pinned SDK
(`catalystwan==0.41.5.dev2`, `packaging<24`), which conflicts with
`~/tecops-venv`. Create the vault once (README "Set up the vaults"), then:

```bash
cd ~/ansible-swim-as-code/ansible/branch-sdwan
~/sdwan-venv/bin/ansible-playbook playbooks/01_day1_service_vpns.yml
~/sdwan-venv/bin/ansible-playbook playbooks/01_day1_service_vpns.yml -e branch_sdwan_edges=he01
```

## Changing day-1

An existing config group is reused, not rebuilt; re-runs only re-deploy the
variables. To change a service profile, move the edge back to
`branch_sdwan_baseline` and delete the edge's config group in SD-WAN Manager
(Configuration → Configuration Groups), then re-run the playbook.

## Bringing up the SD-WAN nodes after importing v16

The topology holds every node's startup configuration, but not the Manager's
database (config groups, certificates, device list). Restore it from the frozen
backup with csdwan (lab tooling outside this pipeline). Its settings and the
backup live outside the repository, in `~/.csdwan/` on the workstation that
runs csdwan: `lab.env` (CML and Manager login, mode 0600) and `backups/`.

1. Make sure no other CML lab carries the Manager marker
   (`manager_external_ip = 198.18.1.131`) in its notes, and import v16; do not
   start the SD-WAN edges by hand.
2. Restore (starts the control plane, restores the Manager, re-onboards the edges):
   ```bash
   set -a && source ~/.csdwan/lab.env && set +a
   csdwan restore ~/.csdwan/backups/sdwan-baseline-20261125 --lab "BGP EVPN Campus" --retry \
     --manager-ip 198.18.1.131 --manager-mask /24 --manager-gateway 198.18.1.1 \
     --serial-file data-models/sdwan-manager/serialFile.viptela
   ```
   Run it from the repository root; the serial file is git-ignored.
   `--retry` skips the lab import and starts every non-edge node in the lab.
   Restore sets the Validator and Controller local `admin` password back to
   csdwan's default; the Manager keeps the lab password.
3. Run day-1.

## Known issues

- **Gateway (IOL-XE) can stop right after start**: CML's `iol-runner` panics in
  `netio.go` (nil socket write). Start the node again; it boots normally.
- **SD-WAN Manager needs 5-20 minutes after a start** before logins work; until
  then the login page returns 404 and cisco.catalystwan reports a wrong
  username/password.
- The csdwan lab CA (`sign.sdwan_autopod.cisco.com`, self-signed, RSA 2048,
  valid to 2031-10-07) ships a SHA-1-signed copy next to the SHA-256 one. Its
  key is public, so treat this PKI as lab-only.
