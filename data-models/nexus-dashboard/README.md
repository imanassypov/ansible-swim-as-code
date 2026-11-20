# Nexus Dashboard Data Model

Software image management intent for fabrics managed by Cisco Nexus Dashboard,
read by the [dc-swim pipeline](../../ansible/dc-swim/README.md). The fabric build
itself is modelled in [`../dc-evpn/`](../dc-evpn/README.md) (Nexus as Code).

| File | Holds |
|---|---|
| [`swim.yaml`](swim.yaml) | SCP remote storage ND pulls images from, the NX-OS image catalog, and per-fabric upgrade groups (switches by name) |

Conventions match the [Catalyst Center model](../catalyst-center/README.md):
rooted at a single key (`nexus_dashboard:`), plain data, no secrets. Switches are
listed by name and resolved to serial numbers at run time from dc-evpn stage
01's `dc_device_serials.yml`. The ND API key and SCP password live in the
dc-evpn vault.

The field reference is in the [dc-swim README](../../ansible/dc-swim/README.md#data-read).
