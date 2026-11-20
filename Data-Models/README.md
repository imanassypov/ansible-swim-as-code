# Data Models

Intent and data models for every project in this repository. The automation
paths read them from here.

| Folder | Model | Used by |
|---|---|---|
| [campus-evpn/](campus-evpn/README.md) | `settings.json` and the `BGP_EVPN/<site>/` Day-N templates, one folder per campus site named after the site its network profile is attached to (for example `BGP_EVPN/Building P0/`) | [Ansible campus-evpn](../ansible/campus-evpn/README.md) |
| [dc-evpn/](dc-evpn/README.md) | Nexus as Code `host_vars` for the `TECOPS-DC1` VXLAN EVPN fabric | [Ansible dc-evpn](../ansible/dc-evpn/README.md) |
| [catalyst-center/](catalyst-center/README.md) | `settings.json` for the Traditional (non-EVPN) project, including the `swim_catalog` software image model and per-site `swim` targets | [Ansible campus-evpn stage 10.0 (SWIM)](../ansible/campus-evpn/docs/10-swim.md); Cisco Workflows and Python in TECOPS-2599 |
