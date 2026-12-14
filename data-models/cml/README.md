# CML topology

[ansible-swim-as-code-v18.yaml](ansible-swim-as-code-v18.yaml) is the current
lab topology. It equals [v17](ansible-swim-as-code-v17.yaml) except for the
four campus fabric switches (spine1, spine2, leaf1 and leaf2), which use CML's
Cat9kv UADP node definition `cat9000v-uadp` instead of `cat9000v-q200`. Their
`vswitch.xml` sets board ID 20612 and serials `CML12101UADP` to
`CML12104UADP`. CML's UADP definition defaults to 18 GB of RAM per switch
(Q200: 12 GB). Catalyst Center reports these switches as platform
`C9KV-UADP-8P` with SWIM family `Cisco Catalyst 9000 UADP 8 Port Virtual
Switch`, which the campus [swim.yaml](../catalyst-center/swim.yaml) must match.

All Alpine hosts, including campus red01, green01 and blue01,
use CML's built-in `alpine` node definition and its default image. The SD-WAN
nodes use the `cat-sdwan-*` node definitions and the image definitions
`cat-sdwan-manager-20.18.5`, `cat-sdwan-validator-20.18.5`,
`cat-sdwan-controller-20.18.5` and `cat-sdwan-edge-17.15.06`. To prepare a
CML installation without them, run csdwan from the [backups](../../ansible/branch-sdwan/backups/README.md)
folder's `.venv` with the settings in `~/.csdwan/lab.env`: `csdwan setup`,
then `csdwan images upload --dir <repository>/sdwan-images`. Then import the
topology and bring up the SD-WAN nodes as described in
[branch-sdwan](../../ansible/branch-sdwan/README.md#bringing-up-the-sd-wan-nodes-after-importing-v18).

The built-in `alpine` definition uses virtio NICs, which send 42-byte
(unpadded) ARP frames. These go unanswered on the Cat9kv path, so red01,
green01 and blue01 can fail to resolve their gateways. A custom Alpine node
definition with `nic_driver: e1000` pads ARP frames to 60 bytes and avoids
this. Its last version is in git history as
`6640dd5^:data-models/cml/alpine-campus-e1000-node-definition.yaml`, with
`alpine-campus-e1000-image-definition.yaml` alongside. To switch back, create
both definitions in CML (the image definition needs its own uploaded copy of
the Alpine 3.23.3 image), then set `node_definition` and `image_definition`
of the three campus hosts to them.

## Tenant Internet egress

The topology connects core1 and core2 Ethernet1/4 to `nat-egress-sw`,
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
A live lab whose Gateway, cores, transit switch and hosts were rebuilt from
these startup configurations (v17; unchanged in v18) brought up Gateway's SLA
tracks, and branch hosts in all three VRFs reached the Internet. v18 imports
into a fresh CML, but booting a freshly imported lab has not been tested.
Campus and DC hosts also need the fabric L3 handoffs to the cores,
which the campus-evpn (Catalyst Center) and dc-evpn (Nexus Dashboard)
pipelines configure; v18 contains no fabric day-1 configuration.

The ingress ACLs admit only tenant source ranges, so a ping sourced from a core
in a tenant VRF (to `198.19.7.x` or the Internet) returns ICMP unreachable
code 13 (administratively prohibited). Test egress from a tenant host.

CML accepts a startup configuration change only on a wiped node. To realign
a running lab with v18, stop, wipe and reconfigure the affected nodes; wiping
an NX-OS core gives it a new serial number. A node's definition cannot be
changed in place: moving a v17 lab's switches to UADP means deleting and
recreating them, so importing v18 as a new lab is simpler.

To roll back tenant Internet egress, restore the v17 topology from before that
change (git history) and the original Ethernet1/4 management-switch links and
core/Gateway configuration together. This removes
tenant Internet egress and restores the former dCloud OSPF uplinks. Plan the
resulting connectivity interruption before changing the live lab.
