# Branch SD-WAN backups and restore

This folder holds the **frozen branch SD-WAN lab state** and the tooling to bring
it back after the CML topology is (re)imported. The backups and the scripts'
virtualenv are **git-ignored** and never synced to the script server (the
backups contain the SD-WAN Manager configuration and certificates); the README,
scripts and pinned requirements are tracked.

| Path | Tracked | Content |
|---|---|---|
| `README.md` | yes | This file |
| `restore.sh` | yes | Pre-flight checks + `csdwan restore --retry` |
| `backup.sh` | yes | Pre-flight checks + `csdwan backup` into a new `sdwan-baseline-<date>-<tag>` folder |
| `_common.sh` | yes | Shared by both scripts: loads the settings, builds `.venv` |
| `requirements.txt` | yes | Fully pinned csdwan dependencies (`catalyst-sdwan-lab==3.2.1`) |
| `.venv/` | no | Virtualenv the scripts create from `requirements.txt` on first run |
| `sdwan-baseline-<date>[-<tag>]/` | no | csdwan backups (`csdwan backup --directory`) |

## Why a restore is needed

The CML topology ([`data-models/cml/ansible-swim-as-code-v18.yaml`](../../../data-models/cml/ansible-swim-as-code-v18.yaml))
holds every node's startup configuration, but **not SD-WAN Manager's database**:
certificates, the WAN edge list, config groups, feature profiles and device
variables. After the topology is imported into CML, the control plane boots
empty and the edges cannot join. A restore loads the Manager database from a
backup here, re-onboards the Validator and Controller, and onboards the edges
with fresh one-time passwords.

## Backups

| Backup | Taken | Content |
|---|---|---|
| `sdwan-baseline-20261125` | 2026-11-25, standalone build lab `SDWAN-SWIM` | Baseline only: control plane, VPN 512 management, hostnames he01/branch01, config group `branch_sdwan_baseline`. Source of the v16 node configs |
| `sdwan-baseline-20261125-vpn0route` | 2026-11-25, lab `ansible-swim-as-code` (v16) | Baseline + VPN 0 route `198.18.128.50/32 via 172.16.1.254` in transport profile `branch_sdwan_wan` (for branch-swim) + the day-1 config groups `branch_sdwan_headend` / `branch_sdwan_branch` |
| `sdwan-baseline-20261214-7edges` | 2026-12-14, lab `ansible-swim-as-code` (v18), after `02_cleanup.yml` | **Current.** Day-0 with all seven edges: names, site IDs and management addresses from the data model, all in `branch_sdwan_baseline`, VPN 0 route as above. No day-1 groups; run day-1 after a restore |

> **Seven edges since v17.** The two 2026-11-25 backups predate the regional
> branches: they know he01 and branch01 (site 2) and the day-1 group
> `branch_sdwan_branch`. Restoring one into v18 onboards every edge (the serial
> file lists them all and csdwan injects a one-time password into each), but
> Manager has no names or sites for the five new edges. After such a restore,
> run `02_cleanup.yml` and delete the stale `branch_sdwan_branch` config group
> and its `branch_sdwan_branch_lan` profile in Manager.
> `sdwan-baseline-20261214-7edges` needs none of this.

Each backup folder contains:

| Item | Content |
|---|---|
| `topology.yaml` | CML topology of the SD-WAN nodes with configs extracted from the running nodes |
| `manager_configs/` | Sastre export of SD-WAN Manager: `config_groups/` (groups, associations, variable values), `feature_profiles/`, `feature_templates/`, `device_templates/`, `policy_lists/`, `certificates/`, `inventory/`, `server_info.json`, `mrf.json` |

## Python environment

The pipelines share one environment on the script server (`~/tecops-venv`, from
[`ansible/requirements.txt`](../../requirements.txt)). These scripts do not use
it: they run **on the workstation** next to the git-ignored backups (which are
never synced to the script server), and they need csdwan, which is not an
Ansible pipeline dependency.

On first run, `_common.sh` creates `./.venv` with `python3 -m venv` and installs
[`requirements.txt`](requirements.txt). The file is fully pinned because
`catalyst-sdwan-lab==3.2.1` imports `httpx`, and `virl2_client` 2.11+ replaced
it with `httpx2`; `virl2_client==2.10.1` is the key pin.

To rebuild it (for example after a Python upgrade, or after a
`ModuleNotFoundError`):

```bash
cd ansible/branch-sdwan/backups
rm -rf .venv
./restore.sh --check     # recreates .venv from requirements.txt
```

To move to a newer csdwan, install it into a scratch venv, confirm
`./backup.sh --check` and `./restore.sh --check` pass, then replace the pins with
that venv's `pip freeze`.

## Settings

Both scripts read `~/.csdwan/lab.env` (mode 0600, outside the repository;
override the path with `CSDWAN_ENV`):

| Variable | Example | Purpose |
|---|---|---|
| `CML_IP`, `CML_USER`, `CML_PASSWORD` | `198.18.134.1` | CML controller and API login |
| `LAB_NAME` | `ansible-swim-as-code` | Title of the CML lab to restore into (**must be unique**) |
| `MANAGER_IP`, `MANAGER_MASK`, `MANAGER_GATEWAY` | `198.18.1.131`, `/24`, `198.18.1.1` | Manager VPN 512 address (direct mode) |
| `MANAGER_USER`, `MANAGER_PASSWORD` | `admin`, lab password | SD-WAN Manager login after the restore |

The serial file is `data-models/sdwan-manager/serialFile.viptela` (git-ignored;
override with `SERIAL_FILE`). It must list every edge (10 C8000V entries; 7 used) and match the
organization `example.com`.

## Restore after importing the topology

1. Import the topology into CML. Do **not** start the SD-WAN edges (he01,
   east01..west02) yourself; the rest can be started or left to the restore.
2. Make the lab title unique and set it as `LAB_NAME` in `~/.csdwan/lab.env`.
   csdwan finds the lab and opens node consoles by title; a second lab with the
   same title, or another lab whose notes carry the Manager marker, breaks it.
3. Run the pre-flight, then the restore:

   ```bash
   cd ansible/branch-sdwan/backups
   ./restore.sh --check                 # pre-flight only
   ./restore.sh                         # newest backup
   ./restore.sh sdwan-baseline-<name>   # a specific backup
   ./restore.sh --wipe-edges            # edges were already started: stop and wipe them first
   ```

   Pre-flight checks: exactly one lab titled `LAB_NAME`; its notes carry
   `manager_external_ip = <MANAGER_IP>:443` (v18 does) and no other lab does;
   the edges are not booted yet (csdwan writes their one-time onboarding
   config before the first boot); serial file present. The restore then starts
   every non-edge node in the lab, waits for the Manager (5-20 minutes),
   restores its database, re-onboards the controllers and onboards the edges.
   Expect 20-40 minutes.
4. After the restore:
   - If the **Gateway** node stopped right after starting (CML `iol-runner`
     panic in `netio.go`), start it again.
   - The Validator/Controller local `admin` password is back to csdwan's
     default (csdwan resets it); the Manager keeps `MANAGER_PASSWORD`.
   - Run day-1 on the script server (the current backup is day-0, so it builds
     every edge's config group):
     ```bash
     cd ~/ansible-swim-as-code/ansible/branch-sdwan
     ansible-playbook playbooks/01_day1_service_vpns.yml
     ```

## Taking a new backup (re-freeze)

Re-freeze after any change that must survive a restore (a baseline change on
SD-WAN Manager, new day-1 groups, edges added):

```bash
cd ansible/branch-sdwan/backups
./backup.sh --check        # pre-flight only
./backup.sh <tag>          # -> sdwan-baseline-<YYYYMMDD>-<tag>
./backup.sh                # -> sdwan-baseline-<YYYYMMDD>-<HHMM>
```

Pre-flight checks: exactly one lab titled `LAB_NAME`, carrying the Manager
marker, with every SD-WAN node booted (csdwan extracts their configs live over
the CML consoles and exports the Manager with Sastre). The script refuses to
overwrite an existing backup folder.

The Validator/Controller local `admin` password must be csdwan's default
(csdwan logs in to their consoles with it), which it is right after a restore.
Add the new backup to the table above; `./restore.sh` uses the newest backup by
default.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `No lab found with name ...` / `Multiple labs found` | Lab title differs from `LAB_NAME` or is not unique |
| `Cannot find lab with Manager IP ... in notes` | The lab notes lack the marker; the v18 topology has it |
| Manager login fails with a 404 / "wrong username/password" for minutes after a start | SD-WAN Manager services still starting; wait |
| `ModuleNotFoundError: httpx` | `.venv` built without the pinned `requirements.txt`; delete `.venv` and rerun |
| Backup fails logging in to Controller01/Validator01 consoles | Their local `admin` password is not csdwan's default |
| Backup fails with `Timed out waiting for any of ('login:', ...) last received: ''` | CML node consoles return nothing: after a controller boot, `virl2-dispatcher` can fail to bind its cluster address. On the controller (SSH 1122, `sysadmin`), `sudo ss -ltnp \| grep :8006` lists only `[::1]`; fix with `sudo systemctl restart virl2-dispatcher` (running nodes are unaffected) |
| Edges never onboard | They booted before the restore wrote their onboarding config; rerun with `--wipe-edges` |
| Gateway `STOPPED` seconds after start | CML IOL wrapper crash; start the node again |

## Security

- Backups include SD-WAN Manager configuration and device certificates; they
  stay git-ignored, out of the stage-server sync, and on this workstation.
- csdwan signs certificates with its bundled lab CA (`sign.sdwan_autopod.cisco.com`,
  self-signed, RSA 2048, valid to 2031-10-07; one copy is SHA-1 signed). Its key
  is public, so the PKI is lab-only.
- Credentials are only in `~/.csdwan/lab.env`, never in this folder.
