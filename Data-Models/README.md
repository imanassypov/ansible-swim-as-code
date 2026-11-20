# Data Models

Intent and data models for every project in this repository. The automation
paths read them from here.

| Folder | Model | Used by |
|---|---|---|
| [campus-evpn/](campus-evpn/README.md) | The `BGP_EVPN/<site>/` Day-N templates, one folder per campus site named after the site its network profile is attached to (for example `BGP_EVPN/Building P0/`) | [Ansible campus-evpn](../ansible/campus-evpn/README.md) |
| [dc-evpn/](dc-evpn/README.md) | Nexus as Code `host_vars` for the `TECOPS-DC1` VXLAN EVPN fabric | [Ansible dc-evpn](../ansible/dc-evpn/README.md) |
| [catalyst-center/](catalyst-center/README.md) | The single `settings.json` for every Catalyst Center site (campus EVPN `Building P0`, Traditional `Building P1`), including the `swim_catalog` software image model and per-site `swim` targets | [Ansible campus-evpn](../ansible/campus-evpn/README.md) (stages 1.0–9.0 for `settings_buildings`, 10.0 SWIM for all sites) |
