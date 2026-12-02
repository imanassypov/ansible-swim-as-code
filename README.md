# Ansible SWIM as Code

Infrastructure as Code for **software image management (SWIM) at scale** across
three environments, each driven from a declarative data model by an Ansible
pipeline:

| Environment | Controller | Pipeline | Data model |
|---|---|---|---|
| Campus (Catalyst 9000 BGP EVPN) | Cisco Catalyst Center | [ansible/campus-evpn](ansible/campus-evpn/README.md) (build), [ansible/campus-swim](ansible/campus-swim/README.md) (SWIM) | [data-models/catalyst-center](data-models/catalyst-center/README.md) (functional YAML models), [data-models/campus-evpn](data-models/campus-evpn/README.md) (templates) |
| Data center (VXLAN EVPN) | Cisco Nexus Dashboard | [ansible/dc-evpn](ansible/dc-evpn/README.md) (build), [ansible/dc-swim](ansible/dc-swim/README.md) (SWIM) | [data-models/dc-evpn](data-models/dc-evpn/README.md) (Nexus as Code), [data-models/nexus-dashboard](data-models/nexus-dashboard/README.md) (SWIM) |
| Branch (Catalyst SD-WAN, C8000v) | Cisco Catalyst SD-WAN Manager | [ansible/branch-sdwan](ansible/branch-sdwan/README.md) (day-1, cleanup to day-0), [ansible/branch-swim](ansible/branch-swim/README.md) (SWIM) | [data-models/branch-sdwan](data-models/branch-sdwan/README.md) (fabric), [data-models/sdwan-manager](data-models/sdwan-manager/swim.yaml) (SWIM) |

Campus images are declared in the Catalyst Center data model,
[data-models/catalyst-center/swim.yaml](data-models/catalyst-center/swim.yaml),
and rolled out by the
[campus-swim](ansible/campus-swim/README.md) pipeline. Data-center images are
declared in [data-models/nexus-dashboard/swim.yaml](data-models/nexus-dashboard/swim.yaml)
and rolled out by the [dc-swim](ansible/dc-swim/README.md) pipeline. Branch
SD-WAN edge images are declared in
[data-models/sdwan-manager/swim.yaml](data-models/sdwan-manager/swim.yaml) and
rolled out by the [branch-swim](ansible/branch-swim/README.md) pipeline.

## Layout

```
ansible/       Requirements, 0.0-stage-script-server bootstrap and the pipelines
               (campus-evpn, campus-swim, dc-evpn, dc-swim, branch-sdwan,
               branch-swim); each folder has its own ansible.cfg, so run it from there
data-models/   Declarative intent consumed by the pipelines
iosxe-images/  Drop folder for SWIM .bin files (git-ignored), served by the script server
sdwan-images/  SD-WAN lab images (.qcow2, .bin; git-ignored)
```

## Getting started

1. Stage the script server with the
   [bootstrap](ansible/0.0-stage-script-server/README.md). It installs
   the toolchain only; it asks for the sudo password (`-K`) but never for lab
   credentials.
2. [Set up the vaults](#set-up-the-vaults) below.
3. Follow the [Ansible README](ansible/README.md) to run a pipeline.

To push local changes to the stage script server, run
[`./sync-stage-server.sh`](sync-stage-server.sh) from the repository root. It
mirrors the working tree and git history to
`dcloud@198.18.128.50:~/ansible-swim-as-code` and keeps the server's vaults and
generated lab files. Override `STAGE_HOST`, `STAGE_SSH_KEY` or `STAGE_DIR` as
needed. To run it after every commit, install the hook once:

```bash
printf '#!/usr/bin/env bash\n"$(git rev-parse --show-toplevel)/sync-stage-server.sh"\n' > .git/hooks/post-commit
chmod +x .git/hooks/post-commit
```

### Set up the vaults

Credentials are never stored in this repository. Each pipeline reads them from
an Ansible Vault file that you create once on the script server from the
tracked `*.example` template. The real vault files are git-ignored.

| Vault (under `ansible/`) | Used by | Contents |
|---|---|---|
| `campus-evpn/group_vars/all/vault.yml` | campus-evpn, every stage | Catalyst Center API login |
| `campus-evpn/vaults/network_settings.yml` | campus-evpn 2.0 | ISE RADIUS shared secrets |
| `campus-evpn/vaults/device_credentials.yml` | campus-evpn 3.0 | Device CLI/enable passwords, SNMP communities |
| `campus-evpn/vaults/github.yml` (optional) | campus-evpn 6.0 | GitHub token, only for a private template repo |
| `dc-evpn/inventory/group_vars/all/vault.yml` | dc-evpn, dc-swim | Nexus Dashboard and NX-OS switch logins; image-store SCP password for dc-swim |
| `branch-sdwan/inventories/lab/group_vars/all/vault.yml` | branch-sdwan, branch-swim | SD-WAN Manager login, edge local admin password, branch-swim remote image server account |

1. Create the Vault password file once (skip if `~/.ansible/vault_pass`
   already exists, since existing vaults are encrypted with it):

   ```bash
   install -d -m 700 ~/.ansible
   (umask 077; openssl rand -base64 32 > ~/.ansible/vault_pass)
   ```

   The bootstrap exports `ANSIBLE_VAULT_PASSWORD_FILE` pointing at this file
   from `~/.bashrc` and `~/.profile` (once the file exists) and from the
   virtual environment's `activate`, so `ansible-vault` and `ansible-playbook`
   need no `--ask-vault-pass`. Open a new shell after creating the file.

2. For each vault you need, copy the example, replace the placeholder values,
   and encrypt it in place:

   ```bash
   source ~/tecops-venv/bin/activate
   cd ~/ansible-swim-as-code/ansible
   for v in campus-evpn/group_vars/all/vault.yml \
            campus-evpn/vaults/network_settings.yml \
            campus-evpn/vaults/device_credentials.yml \
            dc-evpn/inventory/group_vars/all/vault.yml \
            branch-sdwan/inventories/lab/group_vars/all/vault.yml; do
     [ -e "$v" ] || cp "$v.example" "$v"
   done
   ```

   Edit each newly copied file and replace the `replace_with_…` / `<…>`
   placeholders, then encrypt the new files together (list only files that are
   still plaintext; `ansible-vault` refuses to re-encrypt a vault):

   ```bash
   ansible-vault encrypt campus-evpn/group_vars/all/vault.yml \
     campus-evpn/vaults/network_settings.yml \
     campus-evpn/vaults/device_credentials.yml \
     dc-evpn/inventory/group_vars/all/vault.yml \
     branch-sdwan/inventories/lab/group_vars/all/vault.yml
   ```

3. Check a vault, or change a value later:

   ```bash
   ansible-vault view campus-evpn/group_vars/all/vault.yml
   ansible-vault edit campus-evpn/group_vars/all/vault.yml
   ```

## License

Cisco Sample Code License, Version 1.1: see [LICENSE](LICENSE). The
[`nd_swim_upgrade`](ansible/dc-swim/roles/nd_swim_upgrade/LICENSE) role, adopted
from github.com/rjohnston6/ansible-nd-swim, carries its own copy of the same license.
