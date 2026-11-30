# CML campus Alpine nodes

The v17 topology uses `alpine-campus-e1000` for red01, green01 and blue01.
The e1000 NIC pads ARP requests that otherwise fail on the Cat9kv path. Other
Alpine nodes retain the built-in virtio definition.

Before importing v17 into a CML installation:

1. Import [alpine-campus-e1000-node-definition.yaml](alpine-campus-e1000-node-definition.yaml)
   under Tools > Node and Image Definitions.
2. Upload the CML Alpine 3.23.3 reference image as
   `alpine-base-3-23-3.qcow2`. Verify its SHA-256 is
   `47befcb915d4d15a924b043a4ff6e1c524d98dcf7a45aadb73f251177ebe2230`.
   On this cluster, the original is at
   `/var/lib/libvirt/images/virl-base-images/alpine-base-3-23-3/alpine-base-3-23-3.qcow2`
   on the controller. CML requires a separate uploaded copy for the custom
   image definition.
3. Import [alpine-campus-e1000-image-definition.yaml](alpine-campus-e1000-image-definition.yaml)
   or create an image definition with those values, then import the topology.

See Cisco's [node definition](https://developer.cisco.com/docs/modeling-labs/creating-a-new-node-definition/)
and [custom image](https://developer.cisco.com/docs/modeling-labs/preparing-a-custom-image/)
instructions. The image file is not stored in this repository.

In the current live lab, the original hosts remain stopped and disconnected as
`red01-virtio-backup`, `green01-virtio-backup` and `blue01-virtio-backup`.
They retain their original disks and are not included in v17. To roll back a
host, stop its replacement, disconnect its leaf link, reconnect the matching
backup to that leaf port, and start the backup. Rename the nodes as needed to
restore the original label. A lab-wide start may start the disconnected backups;
keep them stopped. Do not connect both copies at once: they use the same IP and
MAC addresses. Rollback restores the original virtio behavior, including the ARP
problem.

## Tenant Internet egress

The v17 topology connects core1 and core2 Ethernet1/4 to `nat-egress-sw`,
an IOL L2 switch. Its Ethernet0/0 access port connects to the CML NAT
connector; Ethernet0/1-2 carry native VLAN 1 and tenant VLANs 3101-3103 to
the cores, and Ethernet0/3 carries only the tenant VLANs to Gateway. Tenant
VLANs are not bridged onto the CML NAT connector.

The cores obtain their global Ethernet1/4 addresses by DHCP and use the CML
NAT gateway `192.168.255.1` as their global default. The former Ethernet1/4
dCloud OSPF uplinks were removed; OSPF remains on Ethernet1/5. Each core
advertises a tenant default over BGP and forwards it to Gateway:

| VRF | VLAN | Gateway | core1 | core2 |
|---|---:|---|---|---|
| red | 3101 | 198.19.7.1/29 | 198.19.7.2 | 198.19.7.3 |
| green | 3102 | 198.19.7.9/29 | 198.19.7.10 | 198.19.7.11 |
| blue | 3103 | 198.19.7.17/29 | 198.19.7.18 | 198.19.7.19 |

Gateway imports its global default into separate egress VRFs and performs
VRF-aware NAT overload via Ethernet7/3. Ingress ACLs allow the campus, DC
and branch source ranges for each VRF and deny private and lab destinations
on this path. The branch range is `10.210.0.0/16` in each VRF; DC ranges are
`10.200.10.0/24`, `10.200.20.0/24`, and `10.200.30.0/24`; campus ranges are
`198.18.100.0/22`, `198.18.220.0/23`, and `198.18.200.0/23` respectively.
These ACLs are lab egress controls, not a comprehensive Internet firewall.
Gateway return routes track each core using IP SLA. The Gateway and transit
switch are single points of failure; failover has not been tested.

The 14 connected Alpine startup configurations set DNS to `8.8.8.8`.
Normal restart and fresh-import behavior have not been verified. The live
cores, Gateway, and transit switch have saved running configurations, but the
existing live lab's CML startup records for the cores, Gateway and hosts still
contain the old configuration. Use the updated v17 topology for a rebuild,
and validate its startup behavior after import; do not assume the live CML
records have been updated. No fabric day-1 running configuration was imported
into v17.

To roll back, restore the previous v17 topology and original Ethernet1/4
management-switch links and core/Gateway configuration together. This removes
tenant Internet egress and restores the former dCloud OSPF uplinks. Plan the
resulting connectivity interruption before changing the live lab.
