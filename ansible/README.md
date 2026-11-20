# Ansible Automation

The Ansible automation is organized by domain and function:

| Project | Purpose |
|---|---|
| [campus-evpn/](campus-evpn/README.md) | Catalyst Center automation for the Cat9kv campus EVPN lab |
| [campus-swim/](campus-swim/README.md) | Catalyst Center software image management (SWIM) for the campus sites; run from `campus-swim/` |
| [dc-swim/](dc-swim/README.md) | Nexus Dashboard software image management (SWIM) for the DC fabric; run from `dc-swim/` |
| [dc-evpn/](dc-evpn/README.md) | Nexus Dashboard automation for the NX-OSv data-center VXLAN EVPN fabric and its IP Core handoff |

Shared project data models live in [data-models/](../data-models/).

## Shared Ansible Environment

The common `ansible.cfg`, Python requirements and Galaxy collection requirements
are at this directory's root. Roles live with the code that uses them:
`campus-evpn/roles/` (including the shared `catc_common` settings loader) and
`0.0-stage-script-server/roles/`; the common configuration searches both. The
script-server bootstrap is shared by both EVPN projects and must be run first.
It configures the virtual environment to read the Vault password from
`~/.ansible/vault_pass`; create that file and the vaults by following
[Set up the vaults](../README.md#set-up-the-vaults).

```bash
cd ansible
./0.0-stage-script-server/stage-script-server.sh
```

Run Ansible commands from this directory so Ansible discovers the common
configuration. The VS Code Ansible extension is also pointed at this shared
configuration so editor diagnostics resolve the same inventory and roles. The
default inventory targets the campus Catalyst Center lab. The bootstrap's shell
profile exports the Vault password file, so `--ask-vault-pass` is not required.
Run campus-evpn from this directory; campus-swim, dc-evpn and dc-swim from
their own folders, which have their own `ansible.cfg`.

The data-center pipeline has its own `dc-evpn/ansible.cfg` (inventory plus a
pipeline-local pre-release `cisco.nd` collection), so run it from
`dc-evpn/`; see the [dc-evpn README](dc-evpn/README.md).
