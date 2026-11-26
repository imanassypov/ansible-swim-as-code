# Ansible Automation

The Ansible automation is organized by domain and function:

| Project | Purpose |
|---|---|
| [campus-evpn/](campus-evpn/README.md) | Catalyst Center automation for the Cat9kv campus EVPN lab |
| [campus-swim/](campus-swim/README.md) | Catalyst Center software image management (SWIM) for the campus sites; run from `campus-swim/` |
| [dc-swim/](dc-swim/README.md) | Nexus Dashboard software image management (SWIM) for the DC fabric; run from `dc-swim/` |
| [dc-evpn/](dc-evpn/README.md) | Nexus Dashboard automation for the NX-OSv data-center VXLAN EVPN fabric and its IP Core handoff |
| [branch-sdwan/](branch-sdwan/README.md) | SD-WAN Manager day-1 (service VPNs) for the branch SD-WAN edges, and cleanup back to day-0; run from `branch-sdwan/` |
| [branch-swim/](branch-swim/README.md) | SD-WAN Manager software image management (SWIM) for the branch SD-WAN edges; run from `branch-swim/` |

Shared project data models live in [data-models/](../data-models/).

## Shared Ansible Environment

The Python requirements and Galaxy collection requirements are at this
directory's root. Each pipeline folder (`0.0-stage-script-server`,
`campus-evpn`, `campus-swim`, `dc-evpn`, `dc-swim`, `branch-sdwan`, `branch-swim`) has its own `ansible.cfg`
with its inventory and roles, so every pipeline runs the same way:
`cd` into its folder, then `ansible-playbook playbooks/<stage>.yml`. The
shared `catc_common` settings loader lives in `campus-evpn/roles/`;
campus-swim's `ansible.cfg` also searches there. The
script-server bootstrap is shared by both EVPN projects and must be run first.
It configures the virtual environment to read the Vault password from
`~/.ansible/vault_pass`; create that file and the vaults by following
[Set up the vaults](../README.md#set-up-the-vaults).

```bash
cd ansible/0.0-stage-script-server
./stage-script-server.sh
```

Ansible reads `ansible.cfg` only from the current directory, so always run a
pipeline from its own folder:

```bash
cd ~/ansible-swim-as-code/ansible/campus-evpn && ansible-playbook playbooks/00_site_deploy.yml
cd ~/ansible-swim-as-code/ansible/campus-swim && ansible-playbook playbooks/swim.yml
cd ~/ansible-swim-as-code/ansible/dc-evpn     && ansible-playbook playbooks/00_dc_deploy.yml
cd ~/ansible-swim-as-code/ansible/dc-swim     && ansible-playbook playbooks/swim.yml
cd ~/ansible-swim-as-code/ansible/branch-sdwan && ansible-playbook playbooks/01_day1_service_vpns.yml
cd ~/ansible-swim-as-code/ansible/branch-swim  && ansible-playbook playbooks/swim.yml
```

`packaging` is pinned to 23.2 because cisco.catalystwan's pinned SDK
(`catalystwan==0.41.5.dev2`, branch pipelines) requires `packaging<24`.

Running from another folder fails with errors such as "No inventory was
parsed" or "couldn't resolve module/action 'cisco.nd.nd_manage_links'"
(dc-evpn's `ansible.cfg` adds a pipeline-local pre-release `cisco.nd`). The
bootstrap's shell profile exports the Vault password file, so
`--ask-vault-pass` is not required.
