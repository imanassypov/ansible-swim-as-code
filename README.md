# Ansible SWIM as Code

Infrastructure as Code for **software image management (SWIM) at scale** across
two environments, each driven from a declarative data model by an Ansible
pipeline:

| Environment | Controller | Pipeline | Data model |
|---|---|---|---|
| Campus (Catalyst 9000 BGP EVPN) | Cisco Catalyst Center | [Resources/Ansible/campus-evpn](Resources/Ansible/campus-evpn/README.md) | [Data-Models/campus-evpn](Data-Models/campus-evpn/README.md), [Data-Models/catalyst-center](Data-Models/catalyst-center/README.md) |
| Data center (VXLAN EVPN) | Cisco Nexus Dashboard | [Resources/Ansible/dc-evpn](Resources/Ansible/dc-evpn/README.md) | [Data-Models/dc-evpn](Data-Models/dc-evpn/README.md) |

## Layout

```
Resources/Ansible/   Shared ansible.cfg, requirements, roles, script-server bootstrap,
                     and the campus-evpn and dc-evpn pipelines
Data-Models/         Declarative intent consumed by the pipelines
```

## Getting started

Stage the script server with the
[bootstrap](Resources/Ansible/0.0-Cisco-Catalyst-Center-Script-Server-Bootstrap/README.md),
then follow the [Ansible README](Resources/Ansible/README.md).

Credentials are never stored in this repository. They are kept in encrypted
Ansible Vault files created during bootstrap; only `*.example` templates are
tracked.

## Origin

Seeded from the `cl27-feat-evpn-rebase` branch of TECOPS-2599 (Cisco Live 2026),
limited to the Ansible pipelines and data models. CML topologies, Cisco
Workflows, Python examples and lab guides remain in that repository.
