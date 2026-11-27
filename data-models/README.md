# Data Models

Intent and data models for every project in this repository. The automation
paths read them from here.

| Folder | Model | Used by |
|---|---|---|
| [campus-evpn/](campus-evpn/README.md) | The `BGP_EVPN/<site>/` Day-N templates, one folder per campus site named after the site its network profile is attached to (for example `BGP_EVPN/Building P0/`) | [Ansible campus-evpn](../ansible/campus-evpn/README.md) |
| [nexus-dashboard/](nexus-dashboard/README.md) | `swim.yaml`: NX-OS image catalog, SCP remote storage and per-fabric upgrade groups | [Ansible dc-swim](../ansible/dc-swim/README.md) |
| [dc-evpn/](dc-evpn/README.md) | Nexus as Code `host_vars` for the `TECOPS-DC1` VXLAN EVPN fabric | [Ansible dc-evpn](../ansible/dc-evpn/README.md) |
| [branch-sdwan/](branch-sdwan/README.md) | Functional files assembled at run time: `fabric.yaml` (control plane, management, VPN 0), `regions.yaml` (site ID ranges, LAN plan), `service-vpns.yaml`, `edges/<region>.yaml` | [Ansible branch-sdwan](../ansible/branch-sdwan/README.md) |
| [sdwan-manager/](sdwan-manager/swim.yaml) | `swim.yaml`: SD-WAN edge image catalog, remote image server and upgrades; the git-ignored `serialFile.viptela` (edge allow-list) also lives here | [Ansible branch-swim](../ansible/branch-swim/README.md), [branch-sdwan backups](../ansible/branch-sdwan/backups/README.md) |
| [cml/](cml/) | CML topology exports (`ansible-swim-as-code-v<N>.yaml`); the lab runs [v17](cml/ansible-swim-as-code-v17.yaml) | Lab build; v17 holds the SD-WAN and core startup configs |
| [catalyst-center/](catalyst-center/README.md) | Functional YAML models for every Catalyst Center site (the lab's campus EVPN `Building P0`): `site-hierarchy`, `network-settings`, `device-credentials`, `discovery`, `network-profiles` and `swim` | [Ansible campus-evpn](../ansible/campus-evpn/README.md) (stages 1.0–9.0 for `settings_sites`), [Ansible campus-swim](../ansible/campus-swim/README.md) (SWIM, all sites) |
