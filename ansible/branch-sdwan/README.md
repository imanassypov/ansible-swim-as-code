# Branch SD-WAN — Catalyst SD-WAN fabric for the branch

**Data model:** [`data-models/branch-sdwan/network.yaml`](../../data-models/branch-sdwan/network.yaml)  
**Lab topology:** [`data-models/cml/ansible-swim-as-code-v16.yaml`](../../data-models/cml/ansible-swim-as-code-v16.yaml)  
**SWIM:** [branch-swim](../branch-swim/README.md)

A minimal Catalyst SD-WAN 20.18.5 fabric in the campus/DC CML lab: Manager,
Validator and Controller, headend **he01** (cabled to the IP Core) and branch
**branch01**, both C8000v 17.15.06. It is the branch half of this repository's
software-image-as-code workflow; [branch-swim](../branch-swim/README.md)
upgrades the edges through SD-WAN Manager.

The fabric is built in three layers:

| Layer | What | How |
|---|---|---|
| Build | Control plane, edges onboarded, `edge_basic` config group | [csdwan](https://github.com/cisco-open/sdwan-lab-deployment-tool) in a standalone CML lab (`SDWAN-SWIM`) |
| Baseline | VPN 512 management, hostnames, admin passwords, cabling, IP Core side of the he01 handoff | Staged once with `tools/`, then **frozen** into the v16 topology and a `csdwan backup` |
| Day-1 | Service VPNs 10/20/30 (red/green/blue) on he01 and branch01 | This pipeline (cisco.catalystwan) — *to be added* |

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
VRF's BGP. `198.18.1.130-.139` is reserved for SD-WAN management.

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

## Layout

Run everything from `ansible/branch-sdwan/` after `source .env`.

| Path | Purpose |
|---|---|
| `.env` | **Gitignored.** `CML_IP/USER/PASSWORD`, `LAB_NAME`, `MANAGER_IP/MASK/GATEWAY`, `MANAGER_USER/PASSWORD` (lab-standard login), `CSDWAN_CONTROLLER_PASSWORD` (csdwan's controller console default, for `backup-prep`); add `CORE_USER/CORE_PASSWORD` for the IP Core |
| `inventories/lab/hosts.yml` | `manager` (local, cisco.catalystwan) and `ip_core` (core1/core2 over SSH) |
| `library/catalystwan_config_group.py` | Local module on the collection's SDK session: config group lookup by name, profile sharing, device release |
| `tools/stage_baseline.py` | One-time baseline staging on SD-WAN Manager (controllers, edges) |
| `tools/sdwan_cml.py` | CML helpers: `wire-mgmt` (management cabling in the build lab), `merge` (backup → new campus/DC topology version) |
| `backups/` | **Gitignored.** `csdwan backup` directories (Manager config, certificates) |

## Environment

Two virtualenvs, both outside the repo:

```bash
# csdwan (lab build, backup, restore, CML helpers)
python3 -m venv ~/.venvs/csdwan && ~/.venvs/csdwan/bin/pip install catalyst-sdwan-lab

# catalystwan (branch-sdwan and branch-swim pipelines, stage_baseline.py)
python3 -m venv ~/.venvs/catalystwan
~/.venvs/catalystwan/bin/pip install -r ../requirements-sdwan.txt
~/.venvs/catalystwan/bin/ansible-galaxy collection install -r ../requirements-sdwan.yml
```

The catalystwan virtualenv is separate because cisco.catalystwan 0.3.4 (installed
from GitHub; Galaxy stops at 0.3.2) needs `catalystwan==0.41.5.dev2`, which needs
`packaging<24`, while `../requirements.txt` pins `packaging==24.2`.

## Rebuilding the frozen baseline

Only needed to change the baseline; the v16 topology and the backup already hold it.

1. Images and lab (images in the repo's gitignored `sdwan-images/`):
   ```bash
   export PATH=~/.venvs/csdwan/bin:$PATH
   csdwan setup && csdwan images upload --dir ../../sdwan-images
   csdwan deploy 20.18.5 --bridge bridge1 --dns 198.18.133.1 \
     --serial-file ../../sdwan-images/serialFile.viptela
   csdwan add 2 edges 17.15.06
   ```
   Rename the CML nodes `Edge01`/`Edge02` to `he01`/`branch01`.
2. Management cabling and baseline:
   ```bash
   ~/.venvs/csdwan/bin/python tools/sdwan_cml.py wire-mgmt
   ~/.venvs/catalystwan/bin/python tools/stage_baseline.py controllers edges
   ```
3. Freeze. csdwan logs in to the controller consoles as `admin`/`admin`, so set
   the controllers back to that first, then back up and merge:
   ```bash
   ~/.venvs/catalystwan/bin/python tools/stage_baseline.py backup-prep
   csdwan backup --directory -o backups/sdwan-baseline-<date>
   ~/.venvs/csdwan/bin/python tools/sdwan_cml.py merge backups/sdwan-baseline-<date> \
     --base ../../data-models/cml/ansible-swim-as-code-v15.yaml \
     --out ../../data-models/cml/ansible-swim-as-code-v16.yaml
   ```

## Bringing up the SD-WAN nodes after importing v16

The topology holds every node's startup configuration, but not the Manager's
database (config groups, certificates, device list). Restore it from the backup
the topology was made from:

1. Stop and delete the `SDWAN-SWIM` build lab first: it uses the same IP
   addresses, and its notes carry the same Manager marker that
   `csdwan restore --retry` uses to find the lab.
2. Import v16 into CML; do not start the SD-WAN edges by hand.
3. Restore (starts the control plane, restores the Manager, re-onboards the edges):
   ```bash
   export PATH=~/.venvs/csdwan/bin:$PATH
   csdwan restore backups/sdwan-baseline-20261125 --lab "BGP EVPN Campus" --retry \
     --manager-ip 198.18.1.131 --manager-mask /24 --manager-gateway 198.18.1.1 \
     --serial-file ../../sdwan-images/serialFile.viptela
   ```
   `--retry` skips the lab import and starts every non-edge node in the lab.
4. Re-apply the controller admin password (restore resets it to `admin`):
   ```bash
   ~/.venvs/catalystwan/bin/python tools/stage_baseline.py controllers
   ```

## Known issues

- **Gateway (IOL-XE) can stop right after start**: CML's `iol-runner` panics in
  `netio.go` (nil socket write). Start the node again; it boots normally.
- **Interfaces cabled while a node runs stay `STOPPED`** in CML, so the guest has
  no carrier. `sdwan_cml.py wire-mgmt` starts them; fresh imports are not affected.
- **csdwan hardcodes controller console logins as `admin`/`admin`** (backup) and
  sets them back to that on restore. Run `stage_baseline.py backup-prep` before a
  backup and `stage_baseline.py controllers` after a backup or restore.
- **`csdwan deploy` may fail on its last step** ("Controller ... is not connected
  to vmanage") when control connections are slow. Run the tool's
  `configure_controller_network_settings()` and `trigger_rediscovery()` once they
  are up instead of `deploy --retry`, which repeats the onboarding.
- The tool's lab CA (`sign.sdwan_autopod.cisco.com`, self-signed, RSA 2048,
  valid to 2031-10-07) ships a SHA-1-signed copy next to the SHA-256 one. It is
  public, so treat this PKI as lab-only.
