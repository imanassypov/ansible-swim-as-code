# SWIM pre/post evidence

<pre>Pipeline: campus-swim
Run ID: 20261201T011530Z-12cd782b
Controller: 198.18.129.100
Mode: full
Pipeline status: succeeded
Source model blobs: pre 12cd782b504fdcccb18dbdc95b86314bd5d0efcc, post 12cd782b504fdcccb18dbdc95b86314bd5d0efcc
Exit codes: SWIM 0, pre collection 0, post collection 0
Pre: collected (2026-12-01T01:15:56Z)
Post: collected (2026-12-01T01:51:40Z)</pre>

> Observational comparison, not a health certification. Software versions,
> counters and uptime are expected to change. Missing or failed observations
> do not prove health. Collection completeness is reported separately below.
> SD-WAN observations are structured Manager API equivalents, not raw CLI.
> Empty Manager CDP lists may omit learned device neighbors.

## Device

<pre>Hostname: Spine-01.dcloud.cisco.com
ID: 531c9597-c2ee-4816-962e-b808274c6942</pre>

### version - changed

#### Pre

<pre>Status: ok
Command: show version
Message: 
Output:
show version
Cisco IOS XE Software, Version 17.18.02
Cisco IOS Software [IOSXE], Catalyst L3 Switch Software (CAT9KV_IOSXE), Version 17.18.2, RELEASE SOFTWARE (fc3)
Technical Support: http://www.cisco.com/techsupport
Copyright (c) 1986-2025 by Cisco Systems, Inc.
Compiled Fri 19-Dec-25 03:43 by mcpre


Cisco IOS-XE software, Copyright (c) 2005-2025 by cisco Systems, Inc.
All rights reserved.  Certain components of Cisco IOS-XE software are
licensed under the GNU General Public License (&#34;GPL&#34;) Version 2.0.  The
software code licensed under GPL Version 2.0 is free software that comes
with ABSOLUTELY NO WARRANTY.  You can redistribute and/or modify such
GPL code under the terms of GPL Version 2.0.  For more details, see the
documentation or &#34;License Notice&#34; file accompanying the IOS-XE software,
or the applicable URL provided on the flyer accompanying the IOS-XE
software.


ROM: IOS-XE ROMMON
BOOTLDR: ^FH
Spine-01 uptime is 3 days, 10 hours, 56 minutes
Uptime for this control processor is 3 days, 10 hours, 58 minutes
System returned to ROM by unknown reload cause - reason ptr 0xF, PC 0x0,address 0x0
System image file is &#34;bootflash:packages.conf&#34;
Last reload reason: unknown reload cause - reason ptr 0xF, PC 0x0,address 0x0



This product contains cryptographic features and is subject to United
States and local country laws governing import, export, transfer and
use. Delivery of Cisco cryptographic products does not imply
third-party authority to import, export, distribute or use encryption.
Importers, exporters, distributors and users are responsible for
compliance with U.S. and local country laws. By using this product you
agree to comply with applicable laws and regulations. If you are unable
to comply with U.S. and local laws, return this product immediately.

A summary of U.S. laws governing Cisco cryptographic products may be found at:
http://www.cisco.com/wwl/export/crypto/tool/stqrg.html

If you require further assistance please contact us by sending email to
export@cisco.com.


Technology Package License Information: 

------------------------------------------------------------------------------
Technology-package                                     Technology-package
Current                        Type                       Next reboot  
------------------------------------------------------------------------------
network-advantage   	Smart License                 	 network-advantage   
dna-advantage       	Subscription Smart License    	 dna-advantage                 


Smart Licensing Status: Smart Licensing Using Policy

cisco C9KV-Q200-8P (VXE) processor (revision VXE) with 1787967K/3075K bytes of memory.
Processor board ID CML12101Q20
4 Virtual Ethernet interfaces
24 Gigabit Ethernet interfaces
32768K bytes of non-volatile configuration memory.
12582912K bytes of physical memory.
28303360K bytes of virtual hard disk at bootflash:.

Base Ethernet MAC Address          : 52:54:00:dc:82:c3
Motherboard Assembly Number        : 
Motherboard Serial Number          : 
Model Revision Number              : 
Motherboard Revision Number        : 
Model Number                       : C9300-4V
System Serial Number               : CML12101Q20
CLEI Code Number                   : 
Platform board ID                  : CAT9K_VIRTUAL Q200


Switch Ports Model              SW Version        SW Image              Mode   
------ ----- -----              ----------        ----------            ----   
*    1 24    CAT9K_VIRTUAL Q200                   CAT9KV_IOSXE          INSTALL


Configuration register is 0x2102

Spine-01#</pre>

#### Post

<pre>Status: ok
Command: show version
Message: 
Output:
show version
Cisco IOS XE Software, Version 17.18.05
Cisco IOS Software [IOSXE], Catalyst L3 Switch Software (CAT9KV_IOSXE), Version 17.18.5, RELEASE SOFTWARE (fc2)
Technical Support: http://www.cisco.com/techsupport
Copyright (c) 1986-2026 by Cisco Systems, Inc.
Compiled Fri 09-Oct-26 17:30 by mcpre


Cisco IOS-XE software, Copyright (c) 2005-2026 by cisco Systems, Inc.
All rights reserved.  Certain components of Cisco IOS-XE software are
licensed under the GNU General Public License (&#34;GPL&#34;) Version 2.0.  The
software code licensed under GPL Version 2.0 is free software that comes
with ABSOLUTELY NO WARRANTY.  You can redistribute and/or modify such
GPL code under the terms of GPL Version 2.0.  For more details, see the
documentation or &#34;License Notice&#34; file accompanying the IOS-XE software,
or the applicable URL provided on the flyer accompanying the IOS-XE
software.


ROM: IOS-XE ROMMON
BOOTLDR: k(
Spine-01 uptime is 21 minutes
Uptime for this control processor is 22 minutes
System returned to ROM by Image Install 
System image file is &#34;bootflash:packages.conf&#34;
Last reload reason: Image Install 



This product contains cryptographic features and is subject to United
States and local country laws governing import, export, transfer and
use. Delivery of Cisco cryptographic products does not imply
third-party authority to import, export, distribute or use encryption.
Importers, exporters, distributors and users are responsible for
compliance with U.S. and local country laws. By using this product you
agree to comply with applicable laws and regulations. If you are unable
to comply with U.S. and local laws, return this product immediately.

A summary of U.S. laws governing Cisco cryptographic products may be found at:
http://www.cisco.com/wwl/export/crypto/tool/stqrg.html

If you require further assistance please contact us by sending email to
export@cisco.com.


Technology Package License Information: 

------------------------------------------------------------------------------
Technology-package                                     Technology-package
Current                        Type                       Next reboot  
------------------------------------------------------------------------------
network-advantage   	Smart License                 	 network-advantage   
dna-advantage       	Subscription Smart License    	 dna-advantage                 


Smart Licensing Status: Smart Licensing Using Policy

cisco C9KV-Q200-8P (VXE) processor (revision VXE) with 1787321K/3075K bytes of memory.
Processor board ID CML12101Q20
4 Virtual Ethernet interfaces
24 Gigabit Ethernet interfaces
32768K bytes of non-volatile configuration memory.
12582912K bytes of physical memory.
28303360K bytes of virtual hard disk at bootflash:.

Base Ethernet MAC Address          : 52:54:00:dc:82:c3
Motherboard Assembly Number        : 
Motherboard Serial Number          : 
Model Revision Number              : 
Motherboard Revision Number        : 
Model Number                       : C9300-4V
System Serial Number               : CML12101Q20
CLEI Code Number                   : 
Platform board ID                  : CAT9K_VIRTUAL Q200


Switch Ports Model              SW Version        SW Image              Mode   
------ ----- -----              ----------        ----------            ----   
*    1 24    CAT9K_VIRTUAL Q200                   CAT9KV_IOSXE          INSTALL


Configuration register is 0x2102

Spine-01#</pre>

### interfaces - changed

#### Pre

<pre>Status: ok
Command: show ip interface brief
Message: 
Output:
show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
Vlan1                  unassigned      YES NVRAM  administratively down down    
Vlan901                198.19.1.1      YES unset  up                    up      
Vlan902                198.19.1.1      YES unset  up                    up      
Vlan903                198.19.1.1      YES unset  up                    up      
GigabitEthernet0/0     198.18.1.101    YES NVRAM  up                    up      
GigabitEthernet1/0/1   198.19.2.1      YES NVRAM  up                    up      
GigabitEthernet1/0/2   198.19.2.5      YES NVRAM  up                    up      
GigabitEthernet1/0/3   unassigned      YES unset  administratively down down    
GigabitEthernet1/0/4   unassigned      YES unset  administratively down down    
GigabitEthernet1/0/5   198.19.2.33     YES NVRAM  up                    up      
GigabitEthernet1/0/5.2 198.19.2.50     YES manual up                    up      
GigabitEthernet1/0/5.3 198.19.5.2      YES manual up                    up      
GigabitEthernet1/0/5.4 198.19.5.18     YES manual up                    up      
GigabitEthernet1/0/6   198.19.2.37     YES NVRAM  up                    up      
GigabitEthernet1/0/6.2 198.19.2.54     YES manual up                    up      
GigabitEthernet1/0/6.3 198.19.5.6      YES manual up                    up      
GigabitEthernet1/0/6.4 198.19.5.22     YES manual up                    up      
GigabitEthernet1/0/7   unassigned      YES unset  up                    up      
GigabitEthernet1/0/8   unassigned      YES unset  up                    up      
GigabitEthernet1/0/9   unassigned      YES unset  up                    up      
GigabitEthernet1/0/10  unassigned      YES unset  up                    up      
GigabitEthernet1/0/11  unassigned      YES unset  up                    up      
GigabitEthernet1/0/12  unassigned      YES unset  up                    up      
GigabitEthernet1/0/13  unassigned      YES unset  up                    up      
GigabitEthernet1/0/14  unassigned      YES unset  up                    up      
GigabitEthernet1/0/15  unassigned      YES unset  up                    up      
GigabitEthernet1/0/16  unassigned      YES unset  up                    up      
GigabitEthernet1/0/17  unassigned      YES unset  up                    up      
GigabitEthernet1/0/18  unassigned      YES unset  up                    up      
GigabitEthernet1/0/19  unassigned      YES unset  up                    up      
GigabitEthernet1/0/20  unassigned      YES unset  up                    up      
GigabitEthernet1/0/21  unassigned      YES unset  up                    up      
GigabitEthernet1/0/22  unassigned      YES unset  up                    up      
GigabitEthernet1/0/23  unassigned      YES unset  up                    up      
GigabitEthernet1/0/24  unassigned      YES unset  up                    up      
nve1                   unassigned      YES unset  up                    up      
Loopback0              198.19.1.1      YES NVRAM  up                    up      
Loopback2              198.19.1.100    YES manual up                    up      
Loopback901            198.18.100.1    YES manual up                    up      
Loopback902            198.18.200.1    YES manual up                    up      
Loopback903            198.18.220.1    YES manual up                    up      
Tunnel0                198.19.1.1      YES unset  up                    up      
Tunnel1                198.19.1.100    YES unset  up                    up      
Tunnel2                198.18.100.1    YES unset  up                    up      
Tunnel3                198.18.200.1    YES unset  up                    up      
Tunnel4                198.18.220.1    YES unset  up                    up      
Tunnel5                198.19.1.100    YES unset  up                    up      
Spine-01#</pre>

#### Post

<pre>Status: ok
Command: show ip interface brief
Message: 
Output:
show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
Vlan1                  unassigned      YES NVRAM  administratively down down    
Vlan901                198.19.1.1      YES unset  up                    up      
Vlan902                198.19.1.1      YES unset  up                    up      
Vlan903                198.19.1.1      YES unset  up                    up      
GigabitEthernet0/0     198.18.1.101    YES NVRAM  up                    up      
GigabitEthernet1/0/1   198.19.2.1      YES NVRAM  up                    up      
GigabitEthernet1/0/2   198.19.2.5      YES NVRAM  up                    up      
GigabitEthernet1/0/3   unassigned      YES unset  administratively down down    
GigabitEthernet1/0/4   unassigned      YES unset  administratively down down    
GigabitEthernet1/0/5   198.19.2.33     YES NVRAM  up                    up      
GigabitEthernet1/0/5.2 198.19.2.50     YES NVRAM  up                    up      
GigabitEthernet1/0/5.3 198.19.5.2      YES NVRAM  up                    up      
GigabitEthernet1/0/5.4 198.19.5.18     YES NVRAM  up                    up      
GigabitEthernet1/0/6   198.19.2.37     YES NVRAM  up                    up      
GigabitEthernet1/0/6.2 198.19.2.54     YES NVRAM  up                    up      
GigabitEthernet1/0/6.3 198.19.5.6      YES NVRAM  up                    up      
GigabitEthernet1/0/6.4 198.19.5.22     YES NVRAM  up                    up      
GigabitEthernet1/0/7   unassigned      YES unset  up                    up      
GigabitEthernet1/0/8   unassigned      YES unset  up                    up      
GigabitEthernet1/0/9   unassigned      YES unset  up                    up      
GigabitEthernet1/0/10  unassigned      YES unset  up                    up      
GigabitEthernet1/0/11  unassigned      YES unset  up                    up      
GigabitEthernet1/0/12  unassigned      YES unset  up                    up      
GigabitEthernet1/0/13  unassigned      YES unset  up                    up      
GigabitEthernet1/0/14  unassigned      YES unset  up                    up      
GigabitEthernet1/0/15  unassigned      YES unset  up                    up      
GigabitEthernet1/0/16  unassigned      YES unset  up                    up      
GigabitEthernet1/0/17  unassigned      YES unset  up                    up      
GigabitEthernet1/0/18  unassigned      YES unset  up                    up      
GigabitEthernet1/0/19  unassigned      YES unset  up                    up      
GigabitEthernet1/0/20  unassigned      YES unset  up                    up      
GigabitEthernet1/0/21  unassigned      YES unset  up                    up      
GigabitEthernet1/0/22  unassigned      YES unset  up                    up      
GigabitEthernet1/0/23  unassigned      YES unset  up                    up      
GigabitEthernet1/0/24  unassigned      YES unset  up                    up      
nve1                   unassigned      YES unset  up                    up      
Loopback0              198.19.1.1      YES NVRAM  up                    up      
Loopback2              198.19.1.100    YES NVRAM  up                    up      
Loopback901            198.18.100.1    YES NVRAM  up                    up      
Loopback902            198.18.200.1    YES NVRAM  up                    up      
Loopback903            198.18.220.1    YES NVRAM  up                    up      
Tunnel0                198.19.1.1      YES unset  up                    up      
Tunnel1                198.19.1.100    YES unset  up                    up      
Tunnel2                198.18.100.1    YES unset  up                    up      
Tunnel3                198.18.200.1    YES unset  up                    up      
Tunnel4                198.18.220.1    YES unset  up                    up      
Tunnel5                198.19.1.100    YES unset  up                    up      
Spine-01#</pre>

### cdp - changed

#### Pre

<pre>Status: ok
Command: show cdp neighbors
Message: 
Output:
show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone, 
                  D - Remote, C - CVTA, M - Two-port Mac Relay 

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
dc-border1(9AR2W47P3KV)
                 Gig 0/0           166             R S C  N9K-C9300 mgmt0
core2.dcloud.cisco.com(919H8RUNU7K)
                 Gig 1/0/6         166             R S C  N9K-C9300 Eth 1/1
core2.dcloud.cisco.com(919H8RUNU7K)
                 Gig 0/0           166             R S C  N9K-C9300 mgmt0
Leaf-01.dcloud.cisco.com
                 Gig 1/0/1         160             R S I  C9KV-Q200 Gig 1/0/1
Leaf-01.dcloud.cisco.com
                 Gig 0/0           144             R S I  C9KV-Q200 Gig 0/0
Leaf-02.dcloud.cisco.com
                 Gig 1/0/2         164             R S I  C9KV-Q200 Gig 1/0/1
Leaf-02.dcloud.cisco.com
                 Gig 0/0           134             R S I  C9KV-Q200 Gig 0/0
dc-spine1(9P64QP72H7Z)
                 Gig 0/0           154             R S C  N9K-C9300 mgmt0
Spine-02.dcloud.cisco.com
                 Gig 0/0           139             R S I  C9KV-Q200 Gig 0/0
dc-leaf1(9LDVCLIWY7E)
                 Gig 0/0           166             R S C  N9K-C9300 mgmt0
dc-border2(90Y8S3DRYXX)
                 Gig 0/0           154             R S C  N9K-C9300 mgmt0
dc-spine2(9ALYQJGESIM)
                 Gig 0/0           166             R S C  N9K-C9300 mgmt0
dc-leaf2(9AYMO2JWLQX)
                 Gig 0/0           166             R S C  N9K-C9300 mgmt0
core1.dcloud.cisco.com(9SU2NBAXNXT)
                 Gig 1/0/5         166             R S C  N9K-C9300 Eth 1/1
core1.dcloud.cisco.com(9SU2NBAXNXT)
                 Gig 0/0           166             R S C  N9K-C9300 mgmt0

Total cdp entries displayed : 15
Spine-01#</pre>

#### Post

<pre>Status: ok
Command: show cdp neighbors
Message: 
Output:
show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone, 
                  D - Remote, C - CVTA, M - Two-port Mac Relay 

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
dc-border1(9AR2W47P3KV)
                 Gig 0/0           160             R S C  N9K-C9300 mgmt0
core2.dcloud.cisco.com(919H8RUNU7K)
                 Gig 1/0/6         160             R S C  N9K-C9300 Eth 1/1
core2.dcloud.cisco.com(919H8RUNU7K)
                 Gig 0/0           160             R S C  N9K-C9300 mgmt0
Leaf-01.dcloud.cisco.com
                 Gig 1/0/1         162             R S I  C9KV-Q200 Gig 1/0/1
Leaf-01.dcloud.cisco.com
                 Gig 0/0           143             R S I  C9KV-Q200 Gig 0/0
Leaf-02.dcloud.cisco.com
                 Gig 1/0/2         156             R S I  C9KV-Q200 Gig 1/0/1
Leaf-02.dcloud.cisco.com
                 Gig 0/0           135             R S I  C9KV-Q200 Gig 0/0
dc-spine1(9P64QP72H7Z)
                 Gig 0/0           155             R S C  N9K-C9300 mgmt0
Spine-02.dcloud.cisco.com
                 Gig 0/0           158             R S I  C9KV-Q200 Gig 0/0
dc-leaf1(9LDVCLIWY7E)
                 Gig 0/0           160             R S C  N9K-C9300 mgmt0
dc-border2(90Y8S3DRYXX)
                 Gig 0/0           155             R S C  N9K-C9300 mgmt0
dc-spine2(9ALYQJGESIM)
                 Gig 0/0           160             R S C  N9K-C9300 mgmt0
core1.dcloud.cisco.com(9SU2NBAXNXT)
                 Gig 1/0/5         160             R S C  N9K-C9300 Eth 1/1
core1.dcloud.cisco.com(9SU2NBAXNXT)
                 Gig 0/0           160             R S C  N9K-C9300 mgmt0
dc-leaf2(9AYMO2JWLQX)
                 Gig 0/0           160             R S C  N9K-C9300 mgmt0

Total cdp entries displayed : 15
Spine-01#</pre>

### routes - changed

#### Pre

<pre>Status: ok
Command: show ip route vrf *
Message: 
Output:
show ip route vrf *
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.2.34 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.2.34, 3d10h
      198.19.1.0/32 is subnetted, 6 subnets
C        198.19.1.1 is directly connected, Loopback0
O        198.19.1.2 [110/3] via 198.19.2.6, 3d10h, GigabitEthernet1/0/2
                    [110/3] via 198.19.2.2, 3d10h, GigabitEthernet1/0/1
O        198.19.1.3 [110/2] via 198.19.2.2, 3d10h, GigabitEthernet1/0/1
O        198.19.1.4 [110/2] via 198.19.2.6, 3d10h, GigabitEthernet1/0/2
C        198.19.1.100 is directly connected, Loopback2
B        198.19.1.254 [20/0] via 198.19.2.34, 3d10h
      198.19.2.0/24 is variably subnetted, 10 subnets, 2 masks
C        198.19.2.0/30 is directly connected, GigabitEthernet1/0/1
L        198.19.2.1/32 is directly connected, GigabitEthernet1/0/1
C        198.19.2.4/30 is directly connected, GigabitEthernet1/0/2
L        198.19.2.5/32 is directly connected, GigabitEthernet1/0/2
O        198.19.2.16/30 [110/2] via 198.19.2.2, 3d10h, GigabitEthernet1/0/1
O        198.19.2.20/30 [110/2] via 198.19.2.6, 3d10h, GigabitEthernet1/0/2
C        198.19.2.32/30 is directly connected, GigabitEthernet1/0/5
L        198.19.2.33/32 is directly connected, GigabitEthernet1/0/5
C        198.19.2.36/30 is directly connected, GigabitEthernet1/0/6
L        198.19.2.37/32 is directly connected, GigabitEthernet1/0/6

Routing Table: Mgmt-vrf
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.18.1.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 198.18.1.1
      198.18.1.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.1.0/24 is directly connected, GigabitEthernet0/0
L        198.18.1.101/32 is directly connected, GigabitEthernet0/0

Routing Table: red
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.2.53 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.2.53, 3d02h
                [20/0] via 198.19.2.49, 3d02h
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.10.0/24 [20/0] via 198.19.2.53, 3d09h
                        [20/0] via 198.19.2.49, 3d09h
B        10.210.0.0/16 [20/0] via 198.19.2.53, 3d08h
                       [20/0] via 198.19.2.49, 3d08h
      198.18.100.0/24 is variably subnetted, 4 subnets, 2 masks
B        198.18.100.0/24 [200/0], 3d09h, Null0
C        198.18.100.1/32 is directly connected, Loopback901
B        198.18.100.3/32 [200/0] via 198.19.1.3, 3d09h, Vlan901
B        198.18.100.4/32 [200/0] via 198.19.1.4, 3d09h, Vlan901
      198.18.101.0/24 is variably subnetted, 2 subnets, 2 masks
B        198.18.101.0/24 [200/0], 05:39:31, Null0
B        198.18.101.10/32 [200/0] via 198.19.1.3, 05:39:31, Vlan901
B     198.18.102.0/24 [200/0] via 198.19.1.4, 2d09h, Vlan901
                      [200/0] via 198.19.1.3, 2d09h, Vlan901
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [20/0] via 198.19.2.53, 3d09h
                      [20/0] via 198.19.2.49, 3d09h
      198.19.2.0/24 is variably subnetted, 5 subnets, 2 masks
C        198.19.2.48/30 is directly connected, GigabitEthernet1/0/5.2
L        198.19.2.50/32 is directly connected, GigabitEthernet1/0/5.2
C        198.19.2.52/30 is directly connected, GigabitEthernet1/0/6.2
L        198.19.2.54/32 is directly connected, GigabitEthernet1/0/6.2
B        198.19.2.76/30 [20/0] via 198.19.2.49, 3d09h
      198.19.5.0/30 is subnetted, 1 subnets
B        198.19.5.32 [20/0] via 198.19.2.53, 3d09h

Routing Table: blue
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.5.21 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.5.21, 3d02h
                [20/0] via 198.19.5.17, 3d02h
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.30.0/24 [20/0] via 198.19.5.21, 3d09h
                        [20/0] via 198.19.5.17, 3d09h
B        10.210.0.0/16 [20/0] via 198.19.5.21, 3d08h
                       [20/0] via 198.19.5.17, 3d08h
B     198.18.144.0/24 [20/0] via 198.19.5.17, 3d09h
B     198.18.146.0/24 [20/0] via 198.19.5.21, 3d09h
      198.18.200.0/24 is variably subnetted, 4 subnets, 2 masks
B        198.18.200.0/24 [200/0], 3d09h, Null0
C        198.18.200.1/32 is directly connected, Loopback902
B        198.18.200.3/32 [200/0] via 198.19.1.3, 3d09h, Vlan902
B        198.18.200.4/32 [200/0] via 198.19.1.4, 3d09h, Vlan902
      198.18.201.0/24 is variably subnetted, 2 subnets, 2 masks
B        198.18.201.0/24 [200/0], 3d07h, Null0
B        198.18.201.10/32 [200/0] via 198.19.1.3, 3d07h, Vlan902
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [20/0] via 198.19.5.21, 3d09h
                      [20/0] via 198.19.5.17, 3d09h
      198.19.5.0/24 is variably subnetted, 4 subnets, 2 masks
C        198.19.5.16/30 is directly connected, GigabitEthernet1/0/5.4
L        198.19.5.18/32 is directly connected, GigabitEthernet1/0/5.4
C        198.19.5.20/30 is directly connected, GigabitEthernet1/0/6.4
L        198.19.5.22/32 is directly connected, GigabitEthernet1/0/6.4

Routing Table: green
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.5.5 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.5.5, 3d02h
                [20/0] via 198.19.5.1, 3d02h
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.20.0/24 [20/0] via 198.19.5.5, 3d09h
                        [20/0] via 198.19.5.1, 3d09h
B        10.210.0.0/16 [20/0] via 198.19.5.5, 3d08h
                       [20/0] via 198.19.5.1, 3d08h
B     198.18.143.0/24 [20/0] via 198.19.5.1, 3d09h
B     198.18.145.0/24 [20/0] via 198.19.5.5, 3d09h
      198.18.220.0/24 is variably subnetted, 4 subnets, 2 masks
B        198.18.220.0/24 [200/0], 3d09h, Null0
C        198.18.220.1/32 is directly connected, Loopback903
B        198.18.220.3/32 [200/0] via 198.19.1.3, 3d09h, Vlan903
B        198.18.220.4/32 [200/0] via 198.19.1.4, 3d09h, Vlan903
      198.18.221.0/24 is variably subnetted, 2 subnets, 2 masks
B        198.18.221.0/24 [200/0], 00:49:38, Null0
B        198.18.221.10/32 [200/0] via 198.19.1.4, 00:49:38, Vlan903
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [20/0] via 198.19.5.5, 3d09h
                      [20/0] via 198.19.5.1, 3d09h
      198.19.5.0/24 is variably subnetted, 4 subnets, 2 masks
C        198.19.5.0/30 is directly connected, GigabitEthernet1/0/5.3
L        198.19.5.2/32 is directly connected, GigabitEthernet1/0/5.3
C        198.19.5.4/30 is directly connected, GigabitEthernet1/0/6.3
L        198.19.5.6/32 is directly connected, GigabitEthernet1/0/6.3
Spine-01#</pre>

#### Post

<pre>Status: ok
Command: show ip route vrf *
Message: 
Output:
show ip route vrf *
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.2.34 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.2.34, 00:18:21
      198.19.1.0/32 is subnetted, 6 subnets
C        198.19.1.1 is directly connected, Loopback0
O        198.19.1.2 [110/3] via 198.19.2.6, 00:02:55, GigabitEthernet1/0/2
                    [110/3] via 198.19.2.2, 00:03:40, GigabitEthernet1/0/1
O        198.19.1.3 [110/2] via 198.19.2.2, 00:03:46, GigabitEthernet1/0/1
O        198.19.1.4 [110/2] via 198.19.2.6, 00:02:56, GigabitEthernet1/0/2
C        198.19.1.100 is directly connected, Loopback2
B        198.19.1.254 [20/0] via 198.19.2.34, 00:18:21
      198.19.2.0/24 is variably subnetted, 10 subnets, 2 masks
C        198.19.2.0/30 is directly connected, GigabitEthernet1/0/1
L        198.19.2.1/32 is directly connected, GigabitEthernet1/0/1
C        198.19.2.4/30 is directly connected, GigabitEthernet1/0/2
L        198.19.2.5/32 is directly connected, GigabitEthernet1/0/2
O        198.19.2.16/30 [110/2] via 198.19.2.2, 00:03:46, GigabitEthernet1/0/1
O        198.19.2.20/30 [110/2] via 198.19.2.6, 00:02:56, GigabitEthernet1/0/2
C        198.19.2.32/30 is directly connected, GigabitEthernet1/0/5
L        198.19.2.33/32 is directly connected, GigabitEthernet1/0/5
C        198.19.2.36/30 is directly connected, GigabitEthernet1/0/6
L        198.19.2.37/32 is directly connected, GigabitEthernet1/0/6

Routing Table: Mgmt-vrf
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.18.1.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 198.18.1.1
      198.18.1.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.1.0/24 is directly connected, GigabitEthernet0/0
L        198.18.1.101/32 is directly connected, GigabitEthernet0/0

Routing Table: blue
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.5.21 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.5.21, 00:18:17
                [20/0] via 198.19.5.17, 00:18:17
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.30.0/24 [20/0] via 198.19.5.21, 00:18:17
                        [20/0] via 198.19.5.17, 00:18:17
B        10.210.0.0/16 [20/0] via 198.19.5.21, 00:18:17
                       [20/0] via 198.19.5.17, 00:18:17
B     198.18.144.0/24 [20/0] via 198.19.5.17, 00:18:17
B     198.18.146.0/24 [20/0] via 198.19.5.21, 00:18:17
      198.18.200.0/24 is variably subnetted, 4 subnets, 2 masks
B        198.18.200.0/24 [200/0], 00:18:17, Null0
C        198.18.200.1/32 is directly connected, Loopback902
B        198.18.200.3/32 [200/0] via 198.19.1.3, 00:03:45, Vlan902
B        198.18.200.4/32 [200/0] via 198.19.1.4, 00:02:00, Vlan902
B     198.18.201.0/24 [200/0] via 198.19.1.4, 00:02:00, Vlan902
                      [200/0] via 198.19.1.3, 00:02:00, Vlan902
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [20/0] via 198.19.5.21, 00:18:17
                      [20/0] via 198.19.5.17, 00:18:17
      198.19.5.0/24 is variably subnetted, 4 subnets, 2 masks
C        198.19.5.16/30 is directly connected, GigabitEthernet1/0/5.4
L        198.19.5.18/32 is directly connected, GigabitEthernet1/0/5.4
C        198.19.5.20/30 is directly connected, GigabitEthernet1/0/6.4
L        198.19.5.22/32 is directly connected, GigabitEthernet1/0/6.4

Routing Table: green
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.5.5 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.5.5, 00:18:17
                [20/0] via 198.19.5.1, 00:18:17
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.20.0/24 [20/0] via 198.19.5.5, 00:18:17
                        [20/0] via 198.19.5.1, 00:18:17
B        10.210.0.0/16 [20/0] via 198.19.5.5, 00:18:17
                       [20/0] via 198.19.5.1, 00:18:17
B     198.18.143.0/24 [20/0] via 198.19.5.1, 00:18:17
B     198.18.145.0/24 [20/0] via 198.19.5.5, 00:18:17
      198.18.220.0/24 is variably subnetted, 4 subnets, 2 masks
B        198.18.220.0/24 [200/0], 00:18:17, Null0
C        198.18.220.1/32 is directly connected, Loopback903
B        198.18.220.3/32 [200/0] via 198.19.1.3, 00:03:45, Vlan903
B        198.18.220.4/32 [200/0] via 198.19.1.4, 00:02:00, Vlan903
B     198.18.221.0/24 [200/0] via 198.19.1.4, 00:02:00, Vlan903
                      [200/0] via 198.19.1.3, 00:02:00, Vlan903
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [20/0] via 198.19.5.5, 00:18:17
                      [20/0] via 198.19.5.1, 00:18:17
      198.19.5.0/24 is variably subnetted, 4 subnets, 2 masks
C        198.19.5.0/30 is directly connected, GigabitEthernet1/0/5.3
L        198.19.5.2/32 is directly connected, GigabitEthernet1/0/5.3
C        198.19.5.4/30 is directly connected, GigabitEthernet1/0/6.3
L        198.19.5.6/32 is directly connected, GigabitEthernet1/0/6.3

Routing Table: red
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.2.53 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.2.53, 00:18:17
                [20/0] via 198.19.2.49, 00:18:17
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.10.0/24 [20/0] via 198.19.2.53, 00:18:17
                        [20/0] via 198.19.2.49, 00:18:17
B        10.210.0.0/16 [20/0] via 198.19.2.53, 00:18:17
                       [20/0] via 198.19.2.49, 00:18:17
      198.18.100.0/24 is variably subnetted, 4 subnets, 2 masks
B        198.18.100.0/24 [200/0], 00:18:17, Null0
C        198.18.100.1/32 is directly connected, Loopback901
B        198.18.100.3/32 [200/0] via 198.19.1.3, 00:03:45, Vlan901
B        198.18.100.4/32 [200/0] via 198.19.1.4, 00:02:00, Vlan901
B     198.18.101.0/24 [200/0] via 198.19.1.3, 00:03:45, Vlan901
B     198.18.102.0/24 [200/0] via 198.19.1.4, 00:02:00, Vlan901
                      [200/0] via 198.19.1.3, 00:02:00, Vlan901
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [20/0] via 198.19.2.53, 00:18:17
                      [20/0] via 198.19.2.49, 00:18:17
      198.19.2.0/24 is variably subnetted, 5 subnets, 2 masks
C        198.19.2.48/30 is directly connected, GigabitEthernet1/0/5.2
L        198.19.2.50/32 is directly connected, GigabitEthernet1/0/5.2
C        198.19.2.52/30 is directly connected, GigabitEthernet1/0/6.2
L        198.19.2.54/32 is directly connected, GigabitEthernet1/0/6.2
B        198.19.2.76/30 [20/0] via 198.19.2.49, 00:18:17
      198.19.5.0/30 is subnetted, 1 subnets
B        198.19.5.32 [20/0] via 198.19.2.53, 00:18:17
Spine-01#</pre>

## Device

<pre>Hostname: Spine-02.dcloud.cisco.com
ID: 83c0020f-5fa5-4215-a037-2255205a452a</pre>

### version - changed

#### Pre

<pre>Status: ok
Command: show version
Message: 
Output:
show version
Cisco IOS XE Software, Version 17.18.02
Cisco IOS Software [IOSXE], Catalyst L3 Switch Software (CAT9KV_IOSXE), Version 17.18.2, RELEASE SOFTWARE (fc3)
Technical Support: http://www.cisco.com/techsupport
Copyright (c) 1986-2025 by Cisco Systems, Inc.
Compiled Fri 19-Dec-25 03:43 by mcpre


Cisco IOS-XE software, Copyright (c) 2005-2025 by cisco Systems, Inc.
All rights reserved.  Certain components of Cisco IOS-XE software are
licensed under the GNU General Public License (&#34;GPL&#34;) Version 2.0.  The
software code licensed under GPL Version 2.0 is free software that comes
with ABSOLUTELY NO WARRANTY.  You can redistribute and/or modify such
GPL code under the terms of GPL Version 2.0.  For more details, see the
documentation or &#34;License Notice&#34; file accompanying the IOS-XE software,
or the applicable URL provided on the flyer accompanying the IOS-XE
software.


ROM: IOS-XE ROMMON
BOOTLDR: 40
Spine-02 uptime is 3 days, 10 hours, 56 minutes
Uptime for this control processor is 3 days, 10 hours, 58 minutes
System returned to ROM by unknown reload cause - reason ptr 0xF, PC 0x0,address 0x0
System image file is &#34;bootflash:packages.conf&#34;
Last reload reason: unknown reload cause - reason ptr 0xF, PC 0x0,address 0x0



This product contains cryptographic features and is subject to United
States and local country laws governing import, export, transfer and
use. Delivery of Cisco cryptographic products does not imply
third-party authority to import, export, distribute or use encryption.
Importers, exporters, distributors and users are responsible for
compliance with U.S. and local country laws. By using this product you
agree to comply with applicable laws and regulations. If you are unable
to comply with U.S. and local laws, return this product immediately.

A summary of U.S. laws governing Cisco cryptographic products may be found at:
http://www.cisco.com/wwl/export/crypto/tool/stqrg.html

If you require further assistance please contact us by sending email to
export@cisco.com.


Technology Package License Information: 

------------------------------------------------------------------------------
Technology-package                                     Technology-package
Current                        Type                       Next reboot  
------------------------------------------------------------------------------
network-advantage   	Smart License                 	 network-advantage   
dna-advantage       	Subscription Smart License    	 dna-advantage                 


Smart Licensing Status: Smart Licensing Using Policy

cisco C9KV-Q200-8P (VXE) processor (revision VXE) with 1787967K/3075K bytes of memory.
Processor board ID CML12102Q20
4 Virtual Ethernet interfaces
24 Gigabit Ethernet interfaces
32768K bytes of non-volatile configuration memory.
12582912K bytes of physical memory.
28303360K bytes of virtual hard disk at bootflash:.

Base Ethernet MAC Address          : 52:54:00:14:5b:bb
Motherboard Assembly Number        : 
Motherboard Serial Number          : 
Model Revision Number              : 
Motherboard Revision Number        : 
Model Number                       : C9300-4V
System Serial Number               : CML12102Q20
CLEI Code Number                   : 
Platform board ID                  : CAT9K_VIRTUAL Q200


Switch Ports Model              SW Version        SW Image              Mode   
------ ----- -----              ----------        ----------            ----   
*    1 24    CAT9K_VIRTUAL Q200                   CAT9KV_IOSXE          INSTALL


Configuration register is 0x2102

Spine-02#</pre>

#### Post

<pre>Status: ok
Command: show version
Message: 
Output:
show version
Cisco IOS XE Software, Version 17.18.05
Cisco IOS Software [IOSXE], Catalyst L3 Switch Software (CAT9KV_IOSXE), Version 17.18.5, RELEASE SOFTWARE (fc2)
Technical Support: http://www.cisco.com/techsupport
Copyright (c) 1986-2026 by Cisco Systems, Inc.
Compiled Fri 09-Oct-26 17:30 by mcpre


Cisco IOS-XE software, Copyright (c) 2005-2026 by cisco Systems, Inc.
All rights reserved.  Certain components of Cisco IOS-XE software are
licensed under the GNU General Public License (&#34;GPL&#34;) Version 2.0.  The
software code licensed under GPL Version 2.0 is free software that comes
with ABSOLUTELY NO WARRANTY.  You can redistribute and/or modify such
GPL code under the terms of GPL Version 2.0.  For more details, see the
documentation or &#34;License Notice&#34; file accompanying the IOS-XE software,
or the applicable URL provided on the flyer accompanying the IOS-XE
software.


ROM: IOS-XE ROMMON
BOOTLDR: $0
Spine-02 uptime is 20 minutes
Uptime for this control processor is 22 minutes
System returned to ROM by Image Install 
System image file is &#34;bootflash:packages.conf&#34;
Last reload reason: Image Install 



This product contains cryptographic features and is subject to United
States and local country laws governing import, export, transfer and
use. Delivery of Cisco cryptographic products does not imply
third-party authority to import, export, distribute or use encryption.
Importers, exporters, distributors and users are responsible for
compliance with U.S. and local country laws. By using this product you
agree to comply with applicable laws and regulations. If you are unable
to comply with U.S. and local laws, return this product immediately.

A summary of U.S. laws governing Cisco cryptographic products may be found at:
http://www.cisco.com/wwl/export/crypto/tool/stqrg.html

If you require further assistance please contact us by sending email to
export@cisco.com.


Technology Package License Information: 

------------------------------------------------------------------------------
Technology-package                                     Technology-package
Current                        Type                       Next reboot  
------------------------------------------------------------------------------
network-advantage   	Smart License                 	 network-advantage   
dna-advantage       	Subscription Smart License    	 dna-advantage                 


Smart Licensing Status: Smart Licensing Using Policy

cisco C9KV-Q200-8P (VXE) processor (revision VXE) with 1787321K/3075K bytes of memory.
Processor board ID CML12102Q20
4 Virtual Ethernet interfaces
24 Gigabit Ethernet interfaces
32768K bytes of non-volatile configuration memory.
12582912K bytes of physical memory.
28303360K bytes of virtual hard disk at bootflash:.

Base Ethernet MAC Address          : 52:54:00:14:5b:bb
Motherboard Assembly Number        : 
Motherboard Serial Number          : 
Model Revision Number              : 
Motherboard Revision Number        : 
Model Number                       : C9300-4V
System Serial Number               : CML12102Q20
CLEI Code Number                   : 
Platform board ID                  : CAT9K_VIRTUAL Q200


Switch Ports Model              SW Version        SW Image              Mode   
------ ----- -----              ----------        ----------            ----   
*    1 24    CAT9K_VIRTUAL Q200                   CAT9KV_IOSXE          INSTALL


Configuration register is 0x2102

Spine-02#</pre>

### interfaces - changed

#### Pre

<pre>Status: ok
Command: show ip interface brief
Message: 
Output:
show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
Vlan1                  unassigned      YES NVRAM  administratively down down    
Vlan901                198.19.1.2      YES unset  up                    up      
Vlan902                198.19.1.2      YES unset  up                    up      
Vlan903                198.19.1.2      YES unset  up                    up      
GigabitEthernet0/0     198.18.1.102    YES NVRAM  up                    up      
GigabitEthernet1/0/1   198.19.2.17     YES NVRAM  up                    up      
GigabitEthernet1/0/2   198.19.2.21     YES NVRAM  up                    up      
GigabitEthernet1/0/3   unassigned      YES unset  administratively down down    
GigabitEthernet1/0/4   unassigned      YES unset  administratively down down    
GigabitEthernet1/0/5   198.19.2.41     YES NVRAM  up                    up      
GigabitEthernet1/0/5.2 198.19.2.58     YES manual up                    up      
GigabitEthernet1/0/5.3 198.19.5.10     YES manual up                    up      
GigabitEthernet1/0/5.4 198.19.5.26     YES manual up                    up      
GigabitEthernet1/0/6   198.19.2.45     YES NVRAM  up                    up      
GigabitEthernet1/0/6.2 198.19.2.62     YES manual up                    up      
GigabitEthernet1/0/6.3 198.19.5.14     YES manual up                    up      
GigabitEthernet1/0/6.4 198.19.5.30     YES manual up                    up      
GigabitEthernet1/0/7   unassigned      YES unset  up                    up      
GigabitEthernet1/0/8   unassigned      YES unset  up                    up      
GigabitEthernet1/0/9   unassigned      YES unset  up                    up      
GigabitEthernet1/0/10  unassigned      YES unset  up                    up      
GigabitEthernet1/0/11  unassigned      YES unset  up                    up      
GigabitEthernet1/0/12  unassigned      YES unset  up                    up      
GigabitEthernet1/0/13  unassigned      YES unset  up                    up      
GigabitEthernet1/0/14  unassigned      YES unset  up                    up      
GigabitEthernet1/0/15  unassigned      YES unset  up                    up      
GigabitEthernet1/0/16  unassigned      YES unset  up                    up      
GigabitEthernet1/0/17  unassigned      YES unset  up                    up      
GigabitEthernet1/0/18  unassigned      YES unset  up                    up      
GigabitEthernet1/0/19  unassigned      YES unset  up                    up      
GigabitEthernet1/0/20  unassigned      YES unset  up                    up      
GigabitEthernet1/0/21  unassigned      YES unset  up                    up      
GigabitEthernet1/0/22  unassigned      YES unset  up                    up      
GigabitEthernet1/0/23  unassigned      YES unset  up                    up      
GigabitEthernet1/0/24  unassigned      YES unset  up                    up      
nve1                   unassigned      YES unset  up                    up      
Loopback0              198.19.1.2      YES NVRAM  up                    up      
Loopback2              198.19.1.100    YES manual up                    up      
Loopback901            198.18.100.2    YES manual up                    up      
Loopback902            198.18.200.2    YES manual up                    up      
Loopback903            198.18.220.2    YES manual up                    up      
Tunnel0                198.19.1.2      YES unset  up                    up      
Tunnel1                198.19.1.100    YES unset  up                    up      
Tunnel2                198.18.100.2    YES unset  up                    up      
Tunnel3                198.18.200.2    YES unset  up                    up      
Tunnel4                198.18.220.2    YES unset  up                    up      
Tunnel5                198.19.1.100    YES unset  up                    up      
Spine-02#</pre>

#### Post

<pre>Status: ok
Command: show ip interface brief
Message: 
Output:
show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
Vlan1                  unassigned      YES NVRAM  administratively down down    
Vlan901                198.19.1.2      YES unset  up                    up      
Vlan902                198.19.1.2      YES unset  up                    up      
Vlan903                198.19.1.2      YES unset  up                    up      
GigabitEthernet0/0     198.18.1.102    YES NVRAM  up                    up      
GigabitEthernet1/0/1   198.19.2.17     YES NVRAM  up                    up      
GigabitEthernet1/0/2   198.19.2.21     YES NVRAM  up                    up      
GigabitEthernet1/0/3   unassigned      YES unset  administratively down down    
GigabitEthernet1/0/4   unassigned      YES unset  administratively down down    
GigabitEthernet1/0/5   198.19.2.41     YES NVRAM  up                    up      
GigabitEthernet1/0/5.2 198.19.2.58     YES NVRAM  up                    up      
GigabitEthernet1/0/5.3 198.19.5.10     YES NVRAM  up                    up      
GigabitEthernet1/0/5.4 198.19.5.26     YES NVRAM  up                    up      
GigabitEthernet1/0/6   198.19.2.45     YES NVRAM  up                    up      
GigabitEthernet1/0/6.2 198.19.2.62     YES NVRAM  up                    up      
GigabitEthernet1/0/6.3 198.19.5.14     YES NVRAM  up                    up      
GigabitEthernet1/0/6.4 198.19.5.30     YES NVRAM  up                    up      
GigabitEthernet1/0/7   unassigned      YES unset  up                    up      
GigabitEthernet1/0/8   unassigned      YES unset  up                    up      
GigabitEthernet1/0/9   unassigned      YES unset  up                    up      
GigabitEthernet1/0/10  unassigned      YES unset  up                    up      
GigabitEthernet1/0/11  unassigned      YES unset  up                    up      
GigabitEthernet1/0/12  unassigned      YES unset  up                    up      
GigabitEthernet1/0/13  unassigned      YES unset  up                    up      
GigabitEthernet1/0/14  unassigned      YES unset  up                    up      
GigabitEthernet1/0/15  unassigned      YES unset  up                    up      
GigabitEthernet1/0/16  unassigned      YES unset  up                    up      
GigabitEthernet1/0/17  unassigned      YES unset  up                    up      
GigabitEthernet1/0/18  unassigned      YES unset  up                    up      
GigabitEthernet1/0/19  unassigned      YES unset  up                    up      
GigabitEthernet1/0/20  unassigned      YES unset  up                    up      
GigabitEthernet1/0/21  unassigned      YES unset  up                    up      
GigabitEthernet1/0/22  unassigned      YES unset  up                    up      
GigabitEthernet1/0/23  unassigned      YES unset  up                    up      
GigabitEthernet1/0/24  unassigned      YES unset  up                    up      
nve1                   unassigned      YES unset  up                    up      
Loopback0              198.19.1.2      YES NVRAM  up                    up      
Loopback2              198.19.1.100    YES NVRAM  up                    up      
Loopback901            198.18.100.2    YES NVRAM  up                    up      
Loopback902            198.18.200.2    YES NVRAM  up                    up      
Loopback903            198.18.220.2    YES NVRAM  up                    up      
Tunnel0                198.19.1.2      YES unset  up                    up      
Tunnel1                198.19.1.100    YES unset  up                    up      
Tunnel2                198.18.100.2    YES unset  up                    up      
Tunnel3                198.18.200.2    YES unset  up                    up      
Tunnel4                198.18.220.2    YES unset  up                    up      
Tunnel5                198.19.1.100    YES unset  up                    up      
Spine-02#</pre>

### cdp - changed

#### Pre

<pre>Status: ok
Command: show cdp neighbors
Message: 
Output:
show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone, 
                  D - Remote, C - CVTA, M - Two-port Mac Relay 

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
dc-border1(9AR2W47P3KV)
                 Gig 0/0           162             R S C  N9K-C9300 mgmt0
core2.dcloud.cisco.com(919H8RUNU7K)
                 Gig 1/0/6         162             R S C  N9K-C9300 Eth 1/2
core2.dcloud.cisco.com(919H8RUNU7K)
                 Gig 0/0           162             R S C  N9K-C9300 mgmt0
Leaf-01.dcloud.cisco.com
                 Gig 1/0/1         125             R S I  C9KV-Q200 Gig 1/0/2
Leaf-01.dcloud.cisco.com
                 Gig 0/0           139             R S I  C9KV-Q200 Gig 0/0
Leaf-02.dcloud.cisco.com
                 Gig 1/0/2         122             R S I  C9KV-Q200 Gig 1/0/2
Leaf-02.dcloud.cisco.com
                 Gig 0/0           130             R S I  C9KV-Q200 Gig 0/0
dc-spine1(9P64QP72H7Z)
                 Gig 0/0           150             R S C  N9K-C9300 mgmt0
Spine-01.dcloud.cisco.com
                 Gig 0/0           124             R S I  C9KV-Q200 Gig 0/0
dc-leaf1(9LDVCLIWY7E)
                 Gig 0/0           162             R S C  N9K-C9300 mgmt0
dc-border2(90Y8S3DRYXX)
                 Gig 0/0           150             R S C  N9K-C9300 mgmt0
dc-spine2(9ALYQJGESIM)
                 Gig 0/0           162             R S C  N9K-C9300 mgmt0
dc-leaf2(9AYMO2JWLQX)
                 Gig 0/0           162             R S C  N9K-C9300 mgmt0
core1.dcloud.cisco.com(9SU2NBAXNXT)
                 Gig 1/0/5         162             R S C  N9K-C9300 Eth 1/2
core1.dcloud.cisco.com(9SU2NBAXNXT)
                 Gig 0/0           162             R S C  N9K-C9300 mgmt0

Total cdp entries displayed : 15
Spine-02#</pre>

#### Post

<pre>Status: ok
Command: show cdp neighbors
Message: 
Output:
show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone, 
                  D - Remote, C - CVTA, M - Two-port Mac Relay 

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
dc-border1(9AR2W47P3KV)
                 Gig 0/0           156             R S C  N9K-C9300 mgmt0
core2.dcloud.cisco.com(919H8RUNU7K)
                 Gig 1/0/6         156             R S C  N9K-C9300 Eth 1/2
core2.dcloud.cisco.com(919H8RUNU7K)
                 Gig 0/0           156             R S C  N9K-C9300 mgmt0
Leaf-01.dcloud.cisco.com
                 Gig 1/0/1         168             R S I  C9KV-Q200 Gig 1/0/2
Leaf-01.dcloud.cisco.com
                 Gig 0/0           139             R S I  C9KV-Q200 Gig 0/0
Leaf-02.dcloud.cisco.com
                 Gig 1/0/2         153             R S I  C9KV-Q200 Gig 1/0/2
Leaf-02.dcloud.cisco.com
                 Gig 0/0           131             R S I  C9KV-Q200 Gig 0/0
dc-spine1(9P64QP72H7Z)
                 Gig 0/0           151             R S C  N9K-C9300 mgmt0
Spine-01.dcloud.cisco.com
                 Gig 0/0           130             R S I  C9KV-Q200 Gig 0/0
dc-leaf1(9LDVCLIWY7E)
                 Gig 0/0           156             R S C  N9K-C9300 mgmt0
dc-border2(90Y8S3DRYXX)
                 Gig 0/0           151             R S C  N9K-C9300 mgmt0
dc-spine2(9ALYQJGESIM)
                 Gig 0/0           156             R S C  N9K-C9300 mgmt0
core1.dcloud.cisco.com(9SU2NBAXNXT)
                 Gig 1/0/5         156             R S C  N9K-C9300 Eth 1/2
core1.dcloud.cisco.com(9SU2NBAXNXT)
                 Gig 0/0           156             R S C  N9K-C9300 mgmt0
dc-leaf2(9AYMO2JWLQX)
                 Gig 0/0           156             R S C  N9K-C9300 mgmt0

Total cdp entries displayed : 15
Spine-02#</pre>

### routes - changed

#### Pre

<pre>Status: ok
Command: show ip route vrf *
Message: 
Output:
show ip route vrf *
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.2.46 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.2.46, 3d10h
      198.19.1.0/32 is subnetted, 6 subnets
O        198.19.1.1 [110/3] via 198.19.2.22, 3d10h, GigabitEthernet1/0/2
                    [110/3] via 198.19.2.18, 3d10h, GigabitEthernet1/0/1
C        198.19.1.2 is directly connected, Loopback0
O        198.19.1.3 [110/2] via 198.19.2.18, 3d10h, GigabitEthernet1/0/1
O        198.19.1.4 [110/2] via 198.19.2.22, 3d10h, GigabitEthernet1/0/2
C        198.19.1.100 is directly connected, Loopback2
B        198.19.1.254 [20/0] via 198.19.2.46, 3d10h
      198.19.2.0/24 is variably subnetted, 10 subnets, 2 masks
O        198.19.2.0/30 [110/2] via 198.19.2.18, 3d10h, GigabitEthernet1/0/1
O        198.19.2.4/30 [110/2] via 198.19.2.22, 3d10h, GigabitEthernet1/0/2
C        198.19.2.16/30 is directly connected, GigabitEthernet1/0/1
L        198.19.2.17/32 is directly connected, GigabitEthernet1/0/1
C        198.19.2.20/30 is directly connected, GigabitEthernet1/0/2
L        198.19.2.21/32 is directly connected, GigabitEthernet1/0/2
C        198.19.2.40/30 is directly connected, GigabitEthernet1/0/5
L        198.19.2.41/32 is directly connected, GigabitEthernet1/0/5
C        198.19.2.44/30 is directly connected, GigabitEthernet1/0/6
L        198.19.2.45/32 is directly connected, GigabitEthernet1/0/6

Routing Table: Mgmt-vrf
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.18.1.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 198.18.1.1
      198.18.1.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.1.0/24 is directly connected, GigabitEthernet0/0
L        198.18.1.102/32 is directly connected, GigabitEthernet0/0

Routing Table: red
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.2.61 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.2.61, 3d02h
                [20/0] via 198.19.2.57, 3d02h
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.10.0/24 [20/0] via 198.19.2.61, 3d09h
                        [20/0] via 198.19.2.57, 3d09h
B        10.210.0.0/16 [20/0] via 198.19.2.61, 3d08h
                       [20/0] via 198.19.2.57, 3d08h
      198.18.100.0/24 is variably subnetted, 4 subnets, 2 masks
B        198.18.100.0/24 [200/0], 3d09h, Null0
C        198.18.100.2/32 is directly connected, Loopback901
B        198.18.100.3/32 [200/0] via 198.19.1.3, 3d09h, Vlan901
B        198.18.100.4/32 [200/0] via 198.19.1.4, 3d09h, Vlan901
      198.18.101.0/24 is variably subnetted, 2 subnets, 2 masks
B        198.18.101.0/24 [200/0], 05:39:35, Null0
B        198.18.101.10/32 [200/0] via 198.19.1.3, 05:39:35, Vlan901
B     198.18.102.0/24 [200/0] via 198.19.1.4, 2d09h, Vlan901
                      [200/0] via 198.19.1.3, 2d09h, Vlan901
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [20/0] via 198.19.2.61, 3d09h
                      [20/0] via 198.19.2.57, 3d09h
      198.19.2.0/24 is variably subnetted, 5 subnets, 2 masks
C        198.19.2.56/30 is directly connected, GigabitEthernet1/0/5.2
L        198.19.2.58/32 is directly connected, GigabitEthernet1/0/5.2
C        198.19.2.60/30 is directly connected, GigabitEthernet1/0/6.2
L        198.19.2.62/32 is directly connected, GigabitEthernet1/0/6.2
B        198.19.2.76/30 [20/0] via 198.19.2.57, 3d09h
      198.19.5.0/30 is subnetted, 1 subnets
B        198.19.5.32 [20/0] via 198.19.2.61, 3d09h

Routing Table: blue
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.5.29 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.5.29, 3d02h
                [20/0] via 198.19.5.25, 3d02h
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.30.0/24 [20/0] via 198.19.5.29, 3d09h
                        [20/0] via 198.19.5.25, 3d09h
B        10.210.0.0/16 [20/0] via 198.19.5.29, 3d08h
                       [20/0] via 198.19.5.25, 3d08h
B     198.18.144.0/24 [20/0] via 198.19.5.25, 3d09h
B     198.18.146.0/24 [20/0] via 198.19.5.29, 3d09h
      198.18.200.0/24 is variably subnetted, 4 subnets, 2 masks
B        198.18.200.0/24 [200/0], 3d09h, Null0
C        198.18.200.2/32 is directly connected, Loopback902
B        198.18.200.3/32 [200/0] via 198.19.1.3, 3d09h, Vlan902
B        198.18.200.4/32 [200/0] via 198.19.1.4, 3d09h, Vlan902
      198.18.201.0/24 is variably subnetted, 2 subnets, 2 masks
B        198.18.201.0/24 [200/0], 3d07h, Null0
B        198.18.201.10/32 [200/0] via 198.19.1.3, 3d07h, Vlan902
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [20/0] via 198.19.5.29, 3d09h
                      [20/0] via 198.19.5.25, 3d09h
      198.19.5.0/24 is variably subnetted, 4 subnets, 2 masks
C        198.19.5.24/30 is directly connected, GigabitEthernet1/0/5.4
L        198.19.5.26/32 is directly connected, GigabitEthernet1/0/5.4
C        198.19.5.28/30 is directly connected, GigabitEthernet1/0/6.4
L        198.19.5.30/32 is directly connected, GigabitEthernet1/0/6.4

Routing Table: green
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.5.13 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.5.13, 3d02h
                [20/0] via 198.19.5.9, 3d02h
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.20.0/24 [20/0] via 198.19.5.13, 3d09h
                        [20/0] via 198.19.5.9, 3d09h
B        10.210.0.0/16 [20/0] via 198.19.5.13, 3d08h
                       [20/0] via 198.19.5.9, 3d08h
B     198.18.143.0/24 [20/0] via 198.19.5.9, 3d09h
B     198.18.145.0/24 [20/0] via 198.19.5.13, 3d09h
      198.18.220.0/24 is variably subnetted, 4 subnets, 2 masks
B        198.18.220.0/24 [200/0], 3d09h, Null0
C        198.18.220.2/32 is directly connected, Loopback903
B        198.18.220.3/32 [200/0] via 198.19.1.3, 3d09h, Vlan903
B        198.18.220.4/32 [200/0] via 198.19.1.4, 3d09h, Vlan903
      198.18.221.0/24 is variably subnetted, 2 subnets, 2 masks
B        198.18.221.0/24 [200/0], 00:49:41, Null0
B        198.18.221.10/32 [200/0] via 198.19.1.4, 00:49:41, Vlan903
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [20/0] via 198.19.5.13, 3d09h
                      [20/0] via 198.19.5.9, 3d09h
      198.19.5.0/24 is variably subnetted, 4 subnets, 2 masks
C        198.19.5.8/30 is directly connected, GigabitEthernet1/0/5.3
L        198.19.5.10/32 is directly connected, GigabitEthernet1/0/5.3
C        198.19.5.12/30 is directly connected, GigabitEthernet1/0/6.3
L        198.19.5.14/32 is directly connected, GigabitEthernet1/0/6.3
Spine-02#</pre>

#### Post

<pre>Status: ok
Command: show ip route vrf *
Message: 
Output:
show ip route vrf *
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.2.42 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.2.42, 00:18:06
      198.19.1.0/32 is subnetted, 6 subnets
O        198.19.1.1 [110/3] via 198.19.2.22, 00:02:59, GigabitEthernet1/0/2
                    [110/3] via 198.19.2.18, 00:03:50, GigabitEthernet1/0/1
C        198.19.1.2 is directly connected, Loopback0
O        198.19.1.3 [110/2] via 198.19.2.18, 00:03:50, GigabitEthernet1/0/1
O        198.19.1.4 [110/2] via 198.19.2.22, 00:02:59, GigabitEthernet1/0/2
C        198.19.1.100 is directly connected, Loopback2
B        198.19.1.254 [20/0] via 198.19.2.42, 00:18:06
      198.19.2.0/24 is variably subnetted, 10 subnets, 2 masks
O        198.19.2.0/30 [110/2] via 198.19.2.18, 00:03:50, GigabitEthernet1/0/1
O        198.19.2.4/30 [110/2] via 198.19.2.22, 00:02:59, GigabitEthernet1/0/2
C        198.19.2.16/30 is directly connected, GigabitEthernet1/0/1
L        198.19.2.17/32 is directly connected, GigabitEthernet1/0/1
C        198.19.2.20/30 is directly connected, GigabitEthernet1/0/2
L        198.19.2.21/32 is directly connected, GigabitEthernet1/0/2
C        198.19.2.40/30 is directly connected, GigabitEthernet1/0/5
L        198.19.2.41/32 is directly connected, GigabitEthernet1/0/5
C        198.19.2.44/30 is directly connected, GigabitEthernet1/0/6
L        198.19.2.45/32 is directly connected, GigabitEthernet1/0/6

Routing Table: Mgmt-vrf
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.18.1.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 198.18.1.1
      198.18.1.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.1.0/24 is directly connected, GigabitEthernet0/0
L        198.18.1.102/32 is directly connected, GigabitEthernet0/0

Routing Table: blue
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.5.29 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.5.29, 00:18:01
                [20/0] via 198.19.5.25, 00:18:01
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.30.0/24 [20/0] via 198.19.5.29, 00:18:01
                        [20/0] via 198.19.5.25, 00:18:01
B        10.210.0.0/16 [20/0] via 198.19.5.29, 00:18:01
                       [20/0] via 198.19.5.25, 00:18:01
B     198.18.144.0/24 [20/0] via 198.19.5.25, 00:18:01
B     198.18.146.0/24 [20/0] via 198.19.5.29, 00:18:01
      198.18.200.0/24 is variably subnetted, 4 subnets, 2 masks
B        198.18.200.0/24 [200/0], 00:18:01, Null0
C        198.18.200.2/32 is directly connected, Loopback902
B        198.18.200.3/32 [200/0] via 198.19.1.3, 00:03:49, Vlan902
B        198.18.200.4/32 [200/0] via 198.19.1.4, 00:02:04, Vlan902
B     198.18.201.0/24 [200/0] via 198.19.1.4, 00:02:04, Vlan902
                      [200/0] via 198.19.1.3, 00:02:04, Vlan902
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [20/0] via 198.19.5.29, 00:18:01
                      [20/0] via 198.19.5.25, 00:18:01
      198.19.5.0/24 is variably subnetted, 4 subnets, 2 masks
C        198.19.5.24/30 is directly connected, GigabitEthernet1/0/5.4
L        198.19.5.26/32 is directly connected, GigabitEthernet1/0/5.4
C        198.19.5.28/30 is directly connected, GigabitEthernet1/0/6.4
L        198.19.5.30/32 is directly connected, GigabitEthernet1/0/6.4

Routing Table: green
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.5.13 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.5.13, 00:18:01
                [20/0] via 198.19.5.9, 00:18:01
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.20.0/24 [20/0] via 198.19.5.13, 00:18:01
                        [20/0] via 198.19.5.9, 00:18:01
B        10.210.0.0/16 [20/0] via 198.19.5.13, 00:18:01
                       [20/0] via 198.19.5.9, 00:18:01
B     198.18.143.0/24 [20/0] via 198.19.5.9, 00:18:01
B     198.18.145.0/24 [20/0] via 198.19.5.13, 00:18:01
      198.18.220.0/24 is variably subnetted, 4 subnets, 2 masks
B        198.18.220.0/24 [200/0], 00:18:01, Null0
C        198.18.220.2/32 is directly connected, Loopback903
B        198.18.220.3/32 [200/0] via 198.19.1.3, 00:03:49, Vlan903
B        198.18.220.4/32 [200/0] via 198.19.1.4, 00:02:04, Vlan903
B     198.18.221.0/24 [200/0] via 198.19.1.4, 00:02:04, Vlan903
                      [200/0] via 198.19.1.3, 00:02:04, Vlan903
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [20/0] via 198.19.5.13, 00:18:01
                      [20/0] via 198.19.5.9, 00:18:01
      198.19.5.0/24 is variably subnetted, 4 subnets, 2 masks
C        198.19.5.8/30 is directly connected, GigabitEthernet1/0/5.3
L        198.19.5.10/32 is directly connected, GigabitEthernet1/0/5.3
C        198.19.5.12/30 is directly connected, GigabitEthernet1/0/6.3
L        198.19.5.14/32 is directly connected, GigabitEthernet1/0/6.3

Routing Table: red
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.2.61 to network 0.0.0.0

B*    0.0.0.0/0 [20/0] via 198.19.2.61, 00:18:01
                [20/0] via 198.19.2.57, 00:18:01
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.10.0/24 [20/0] via 198.19.2.61, 00:18:01
                        [20/0] via 198.19.2.57, 00:18:01
B        10.210.0.0/16 [20/0] via 198.19.2.61, 00:18:01
                       [20/0] via 198.19.2.57, 00:18:01
      198.18.100.0/24 is variably subnetted, 4 subnets, 2 masks
B        198.18.100.0/24 [200/0], 00:18:01, Null0
C        198.18.100.2/32 is directly connected, Loopback901
B        198.18.100.3/32 [200/0] via 198.19.1.3, 00:03:49, Vlan901
B        198.18.100.4/32 [200/0] via 198.19.1.4, 00:02:04, Vlan901
B     198.18.101.0/24 [200/0] via 198.19.1.3, 00:03:49, Vlan901
B     198.18.102.0/24 [200/0] via 198.19.1.4, 00:02:04, Vlan901
                      [200/0] via 198.19.1.3, 00:02:04, Vlan901
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [20/0] via 198.19.2.61, 00:18:01
                      [20/0] via 198.19.2.57, 00:18:01
      198.19.2.0/24 is variably subnetted, 5 subnets, 2 masks
C        198.19.2.56/30 is directly connected, GigabitEthernet1/0/5.2
L        198.19.2.58/32 is directly connected, GigabitEthernet1/0/5.2
C        198.19.2.60/30 is directly connected, GigabitEthernet1/0/6.2
L        198.19.2.62/32 is directly connected, GigabitEthernet1/0/6.2
B        198.19.2.76/30 [20/0] via 198.19.2.57, 00:18:01
      198.19.5.0/30 is subnetted, 1 subnets
B        198.19.5.32 [20/0] via 198.19.2.61, 00:18:01
Spine-02#</pre>

## Device

<pre>Hostname: Leaf-02.dcloud.cisco.com
ID: 9d092a40-881e-42e7-873e-d9d509bf50ef</pre>

### version - changed

#### Pre

<pre>Status: ok
Command: show version
Message: 
Output:
show version
Cisco IOS XE Software, Version 17.18.02
Cisco IOS Software [IOSXE], Catalyst L3 Switch Software (CAT9KV_IOSXE), Version 17.18.2, RELEASE SOFTWARE (fc3)
Technical Support: http://www.cisco.com/techsupport
Copyright (c) 1986-2025 by Cisco Systems, Inc.
Compiled Fri 19-Dec-25 03:43 by mcpre


Cisco IOS-XE software, Copyright (c) 2005-2025 by cisco Systems, Inc.
All rights reserved.  Certain components of Cisco IOS-XE software are
licensed under the GNU General Public License (&#34;GPL&#34;) Version 2.0.  The
software code licensed under GPL Version 2.0 is free software that comes
with ABSOLUTELY NO WARRANTY.  You can redistribute and/or modify such
GPL code under the terms of GPL Version 2.0.  For more details, see the
documentation or &#34;License Notice&#34; file accompanying the IOS-XE software,
or the applicable URL provided on the flyer accompanying the IOS-XE
software.


ROM: IOS-XE ROMMON
BOOTLDR: ^D0
Leaf-02 uptime is 3 days, 10 hours, 56 minutes
Uptime for this control processor is 3 days, 10 hours, 58 minutes
System returned to ROM by unknown reload cause - reason ptr 0xF, PC 0x0,address 0x0
System image file is &#34;bootflash:packages.conf&#34;
Last reload reason: unknown reload cause - reason ptr 0xF, PC 0x0,address 0x0



This product contains cryptographic features and is subject to United
States and local country laws governing import, export, transfer and
use. Delivery of Cisco cryptographic products does not imply
third-party authority to import, export, distribute or use encryption.
Importers, exporters, distributors and users are responsible for
compliance with U.S. and local country laws. By using this product you
agree to comply with applicable laws and regulations. If you are unable
to comply with U.S. and local laws, return this product immediately.

A summary of U.S. laws governing Cisco cryptographic products may be found at:
http://www.cisco.com/wwl/export/crypto/tool/stqrg.html

If you require further assistance please contact us by sending email to
export@cisco.com.


Technology Package License Information: 

------------------------------------------------------------------------------
Technology-package                                     Technology-package
Current                        Type                       Next reboot  
------------------------------------------------------------------------------
network-advantage   	Smart License                 	 network-advantage   
dna-advantage       	Subscription Smart License    	 dna-advantage                 


Smart Licensing Status: Smart Licensing Using Policy

cisco C9KV-Q200-8P (VXE) processor (revision VXE) with 1787967K/3075K bytes of memory.
Processor board ID CML12104Q20
8 Virtual Ethernet interfaces
24 Gigabit Ethernet interfaces
32768K bytes of non-volatile configuration memory.
12582912K bytes of physical memory.
28303360K bytes of virtual hard disk at bootflash:.

Base Ethernet MAC Address          : 52:54:00:df:69:50
Motherboard Assembly Number        : 
Motherboard Serial Number          : 
Model Revision Number              : 
Motherboard Revision Number        : 
Model Number                       : C9300-4V
System Serial Number               : CML12104Q20
CLEI Code Number                   : 
Platform board ID                  : CAT9K_VIRTUAL Q200


Switch Ports Model              SW Version        SW Image              Mode   
------ ----- -----              ----------        ----------            ----   
*    1 24    CAT9K_VIRTUAL Q200                   CAT9KV_IOSXE          INSTALL


Configuration register is 0x2102

Leaf-02#</pre>

#### Post

<pre>Status: ok
Command: show version
Message: 
Output:
show version
Cisco IOS XE Software, Version 17.18.05
Cisco IOS Software [IOSXE], Catalyst L3 Switch Software (CAT9KV_IOSXE), Version 17.18.5, RELEASE SOFTWARE (fc2)
Technical Support: http://www.cisco.com/techsupport
Copyright (c) 1986-2026 by Cisco Systems, Inc.
Compiled Fri 09-Oct-26 17:30 by mcpre


Cisco IOS-XE software, Copyright (c) 2005-2026 by cisco Systems, Inc.
All rights reserved.  Certain components of Cisco IOS-XE software are
licensed under the GNU General Public License (&#34;GPL&#34;) Version 2.0.  The
software code licensed under GPL Version 2.0 is free software that comes
with ABSOLUTELY NO WARRANTY.  You can redistribute and/or modify such
GPL code under the terms of GPL Version 2.0.  For more details, see the
documentation or &#34;License Notice&#34; file accompanying the IOS-XE software,
or the applicable URL provided on the flyer accompanying the IOS-XE
software.


ROM: IOS-XE ROMMON
BOOTLDR: T0
Leaf-02 uptime is 5 minutes
Uptime for this control processor is 7 minutes
System returned to ROM by Image Install 
System image file is &#34;bootflash:packages.conf&#34;
Last reload reason: Image Install 



This product contains cryptographic features and is subject to United
States and local country laws governing import, export, transfer and
use. Delivery of Cisco cryptographic products does not imply
third-party authority to import, export, distribute or use encryption.
Importers, exporters, distributors and users are responsible for
compliance with U.S. and local country laws. By using this product you
agree to comply with applicable laws and regulations. If you are unable
to comply with U.S. and local laws, return this product immediately.

A summary of U.S. laws governing Cisco cryptographic products may be found at:
http://www.cisco.com/wwl/export/crypto/tool/stqrg.html

If you require further assistance please contact us by sending email to
export@cisco.com.


Technology Package License Information: 

------------------------------------------------------------------------------
Technology-package                                     Technology-package
Current                        Type                       Next reboot  
------------------------------------------------------------------------------
network-advantage   	Smart License                 	 network-advantage   
dna-advantage       	Subscription Smart License    	 dna-advantage                 


Smart Licensing Status: Smart Licensing Using Policy

cisco C9KV-Q200-8P (VXE) processor (revision VXE) with 1787321K/3075K bytes of memory.
Processor board ID CML12104Q20
8 Virtual Ethernet interfaces
24 Gigabit Ethernet interfaces
32768K bytes of non-volatile configuration memory.
12582912K bytes of physical memory.
28303360K bytes of virtual hard disk at bootflash:.

Base Ethernet MAC Address          : 52:54:00:df:69:50
Motherboard Assembly Number        : 
Motherboard Serial Number          : 
Model Revision Number              : 
Motherboard Revision Number        : 
Model Number                       : C9300-4V
System Serial Number               : CML12104Q20
CLEI Code Number                   : 
Platform board ID                  : CAT9K_VIRTUAL Q200


Switch Ports Model              SW Version        SW Image              Mode   
------ ----- -----              ----------        ----------            ----   
*    1 24    CAT9K_VIRTUAL Q200                   CAT9KV_IOSXE          INSTALL


Configuration register is 0x2102

Leaf-02#</pre>

### interfaces - changed

#### Pre

<pre>Status: ok
Command: show ip interface brief
Message: 
Output:
show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
Vlan1                  unassigned      YES NVRAM  administratively down down    
Vlan101                198.18.101.1    YES manual up                    down    
Vlan102                198.18.102.1    YES manual up                    up      
Vlan201                198.18.201.1    YES manual up                    up      
Vlan221                198.18.221.1    YES manual up                    up      
Vlan901                198.19.1.4      YES unset  up                    up      
Vlan902                198.19.1.4      YES unset  up                    up      
Vlan903                198.19.1.4      YES unset  up                    up      
GigabitEthernet0/0     198.18.1.104    YES NVRAM  up                    up      
GigabitEthernet1/0/1   198.19.2.6      YES NVRAM  up                    up      
GigabitEthernet1/0/2   198.19.2.22     YES NVRAM  up                    up      
GigabitEthernet1/0/3   unassigned      YES unset  up                    up      
GigabitEthernet1/0/4   unassigned      YES unset  up                    up      
GigabitEthernet1/0/5   unassigned      YES unset  up                    up      
GigabitEthernet1/0/6   unassigned      YES unset  up                    up      
GigabitEthernet1/0/7   unassigned      YES unset  up                    up      
GigabitEthernet1/0/8   unassigned      YES unset  up                    up      
GigabitEthernet1/0/9   unassigned      YES unset  up                    up      
GigabitEthernet1/0/10  unassigned      YES unset  up                    up      
GigabitEthernet1/0/11  unassigned      YES unset  up                    up      
GigabitEthernet1/0/12  unassigned      YES unset  up                    up      
GigabitEthernet1/0/13  unassigned      YES unset  up                    up      
GigabitEthernet1/0/14  unassigned      YES unset  up                    up      
GigabitEthernet1/0/15  unassigned      YES unset  up                    up      
GigabitEthernet1/0/16  unassigned      YES unset  up                    up      
GigabitEthernet1/0/17  unassigned      YES unset  up                    up      
GigabitEthernet1/0/18  unassigned      YES unset  up                    up      
GigabitEthernet1/0/19  unassigned      YES unset  up                    up      
GigabitEthernet1/0/20  unassigned      YES unset  up                    up      
GigabitEthernet1/0/21  unassigned      YES unset  up                    up      
GigabitEthernet1/0/22  unassigned      YES unset  up                    up      
GigabitEthernet1/0/23  unassigned      YES unset  up                    up      
GigabitEthernet1/0/24  unassigned      YES unset  up                    up      
nve1                   unassigned      YES unset  up                    up      
Loopback0              198.19.1.4      YES NVRAM  up                    up      
Loopback901            198.18.100.4    YES manual up                    up      
Loopback902            198.18.200.4    YES manual up                    up      
Loopback903            198.18.220.4    YES manual up                    up      
Tunnel0                198.19.1.4      YES unset  up                    up      
Tunnel1                198.19.2.22     YES unset  up                    up      
Tunnel2                198.18.100.4    YES unset  up                    up      
Tunnel3                198.18.200.4    YES unset  up                    up      
Tunnel4                198.18.220.4    YES unset  up                    up      
Leaf-02#</pre>

#### Post

<pre>Status: ok
Command: show ip interface brief
Message: 
Output:
show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
Vlan1                  unassigned      YES NVRAM  administratively down down    
Vlan101                198.18.101.1    YES NVRAM  up                    down    
Vlan102                198.18.102.1    YES NVRAM  up                    up      
Vlan201                198.18.201.1    YES NVRAM  up                    up      
Vlan221                198.18.221.1    YES NVRAM  up                    up      
Vlan901                198.19.1.4      YES unset  up                    up      
Vlan902                198.19.1.4      YES unset  up                    up      
Vlan903                198.19.1.4      YES unset  up                    up      
GigabitEthernet0/0     198.18.1.104    YES NVRAM  up                    up      
GigabitEthernet1/0/1   198.19.2.6      YES NVRAM  up                    up      
GigabitEthernet1/0/2   198.19.2.22     YES NVRAM  up                    up      
GigabitEthernet1/0/3   unassigned      YES unset  up                    up      
GigabitEthernet1/0/4   unassigned      YES unset  up                    up      
GigabitEthernet1/0/5   unassigned      YES unset  up                    up      
GigabitEthernet1/0/6   unassigned      YES unset  up                    up      
GigabitEthernet1/0/7   unassigned      YES unset  up                    up      
GigabitEthernet1/0/8   unassigned      YES unset  up                    up      
GigabitEthernet1/0/9   unassigned      YES unset  up                    up      
GigabitEthernet1/0/10  unassigned      YES unset  up                    up      
GigabitEthernet1/0/11  unassigned      YES unset  up                    up      
GigabitEthernet1/0/12  unassigned      YES unset  up                    up      
GigabitEthernet1/0/13  unassigned      YES unset  up                    up      
GigabitEthernet1/0/14  unassigned      YES unset  up                    up      
GigabitEthernet1/0/15  unassigned      YES unset  up                    up      
GigabitEthernet1/0/16  unassigned      YES unset  up                    up      
GigabitEthernet1/0/17  unassigned      YES unset  up                    up      
GigabitEthernet1/0/18  unassigned      YES unset  up                    up      
GigabitEthernet1/0/19  unassigned      YES unset  up                    up      
GigabitEthernet1/0/20  unassigned      YES unset  up                    up      
GigabitEthernet1/0/21  unassigned      YES unset  up                    up      
GigabitEthernet1/0/22  unassigned      YES unset  up                    up      
GigabitEthernet1/0/23  unassigned      YES unset  up                    up      
GigabitEthernet1/0/24  unassigned      YES unset  up                    up      
nve1                   unassigned      YES unset  up                    up      
Loopback0              198.19.1.4      YES NVRAM  up                    up      
Loopback901            198.18.100.4    YES NVRAM  up                    up      
Loopback902            198.18.200.4    YES NVRAM  up                    up      
Loopback903            198.18.220.4    YES NVRAM  up                    up      
Tunnel0                198.19.1.4      YES unset  up                    up      
Tunnel1                198.19.2.22     YES unset  up                    up      
Tunnel2                198.18.100.4    YES unset  up                    up      
Tunnel3                198.18.200.4    YES unset  up                    up      
Tunnel4                198.18.220.4    YES unset  up                    up      
Leaf-02#</pre>

### cdp - changed

#### Pre

<pre>Status: ok
Command: show cdp neighbors
Message: 
Output:
show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone, 
                  D - Remote, C - CVTA, M - Two-port Mac Relay 

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
dc-border1(9AR2W47P3KV)
                 Gig 0/0           157             R S C  N9K-C9300 mgmt0
core2.dcloud.cisco.com(919H8RUNU7K)
                 Gig 0/0           157             R S C  N9K-C9300 mgmt0
Leaf-01.dcloud.cisco.com
                 Gig 0/0           135             R S I  C9KV-Q200 Gig 0/0
dc-spine1(9P64QP72H7Z)
                 Gig 0/0           146             R S C  N9K-C9300 mgmt0
Spine-02.dcloud.cisco.com
                 Gig 1/0/2         169             R S I  C9KV-Q200 Gig 1/0/2
Spine-02.dcloud.cisco.com
                 Gig 0/0           130             R S I  C9KV-Q200 Gig 0/0
Spine-01.dcloud.cisco.com
                 Gig 1/0/1         166             R S I  C9KV-Q200 Gig 1/0/2
Spine-01.dcloud.cisco.com
                 Gig 0/0           176             R S I  C9KV-Q200 Gig 0/0
dc-leaf1(9LDVCLIWY7E)
                 Gig 0/0           157             R S C  N9K-C9300 mgmt0
dc-border2(90Y8S3DRYXX)
                 Gig 0/0           146             R S C  N9K-C9300 mgmt0
dc-spine2(9ALYQJGESIM)
                 Gig 0/0           157             R S C  N9K-C9300 mgmt0
dc-leaf2(9AYMO2JWLQX)
                 Gig 0/0           157             R S C  N9K-C9300 mgmt0
core1.dcloud.cisco.com(9SU2NBAXNXT)
                 Gig 0/0           157             R S C  N9K-C9300 mgmt0

Total cdp entries displayed : 13
Leaf-02#</pre>

#### Post

<pre>Status: ok
Command: show cdp neighbors
Message: 
Output:
show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone, 
                  D - Remote, C - CVTA, M - Two-port Mac Relay 

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
dc-border1(9AR2W47P3KV)
                 Gig 0/0           151             R S C  N9K-C9300 mgmt0
core2.dcloud.cisco.com(919H8RUNU7K)
                 Gig 0/0           151             R S C  N9K-C9300 mgmt0
Leaf-01.dcloud.cisco.com
                 Gig 0/0           134             R S I  C9KV-Q200 Gig 0/0
dc-spine1(9P64QP72H7Z)
                 Gig 0/0           146             R S C  N9K-C9300 mgmt0
Spine-02.dcloud.cisco.com
                 Gig 1/0/2         122             R S I  C9KV-Q200 Gig 1/0/2
Spine-02.dcloud.cisco.com
                 Gig 0/0           149             R S I  C9KV-Q200 Gig 0/0
Spine-01.dcloud.cisco.com
                 Gig 1/0/1         150             R S I  C9KV-Q200 Gig 1/0/2
Spine-01.dcloud.cisco.com
                 Gig 0/0           125             R S I  C9KV-Q200 Gig 0/0
dc-leaf1(9LDVCLIWY7E)
                 Gig 0/0           151             R S C  N9K-C9300 mgmt0
dc-border2(90Y8S3DRYXX)
                 Gig 0/0           146             R S C  N9K-C9300 mgmt0
dc-spine2(9ALYQJGESIM)
                 Gig 0/0           151             R S C  N9K-C9300 mgmt0
core1.dcloud.cisco.com(9SU2NBAXNXT)
                 Gig 0/0           151             R S C  N9K-C9300 mgmt0
dc-leaf2(9AYMO2JWLQX)
                 Gig 0/0           151             R S C  N9K-C9300 mgmt0

Total cdp entries displayed : 13
Leaf-02#</pre>

### routes - changed

#### Pre

<pre>Status: ok
Command: show ip route vrf *
Message: 
Output:
show ip route vrf *
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.2.21 to network 0.0.0.0

O*E2  0.0.0.0/0 [110/1] via 198.19.2.21, 3d10h, GigabitEthernet1/0/2
                [110/1] via 198.19.2.5, 3d10h, GigabitEthernet1/0/1
      198.19.1.0/32 is subnetted, 5 subnets
O        198.19.1.1 [110/2] via 198.19.2.5, 3d10h, GigabitEthernet1/0/1
O        198.19.1.2 [110/2] via 198.19.2.21, 3d10h, GigabitEthernet1/0/2
O        198.19.1.3 [110/3] via 198.19.2.21, 3d10h, GigabitEthernet1/0/2
                    [110/3] via 198.19.2.5, 3d10h, GigabitEthernet1/0/1
C        198.19.1.4 is directly connected, Loopback0
O        198.19.1.100 [110/2] via 198.19.2.21, 3d09h, GigabitEthernet1/0/2
                      [110/2] via 198.19.2.5, 3d09h, GigabitEthernet1/0/1
      198.19.2.0/24 is variably subnetted, 6 subnets, 2 masks
O        198.19.2.0/30 [110/2] via 198.19.2.5, 3d10h, GigabitEthernet1/0/1
C        198.19.2.4/30 is directly connected, GigabitEthernet1/0/1
L        198.19.2.6/32 is directly connected, GigabitEthernet1/0/1
O        198.19.2.16/30 [110/2] via 198.19.2.21, 3d10h, GigabitEthernet1/0/2
C        198.19.2.20/30 is directly connected, GigabitEthernet1/0/2
L        198.19.2.22/32 is directly connected, GigabitEthernet1/0/2

Routing Table: Mgmt-vrf
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.18.1.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 198.18.1.1
      198.18.1.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.1.0/24 is directly connected, GigabitEthernet0/0
L        198.18.1.104/32 is directly connected, GigabitEthernet0/0

Routing Table: red
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.1.2 to network 0.0.0.0

B*    0.0.0.0/0 [200/0] via 198.19.1.2, 3d02h, Vlan901
                [200/0] via 198.19.1.1, 3d02h, Vlan901
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.10.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan901
                        [200/0] via 198.19.1.1, 3d09h, Vlan901
B        10.210.0.0/16 [200/0] via 198.19.1.2, 3d08h, Vlan901
                       [200/0] via 198.19.1.1, 3d08h, Vlan901
      198.18.100.0/24 is variably subnetted, 3 subnets, 2 masks
B        198.18.100.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan901
                         [200/0] via 198.19.1.1, 3d09h, Vlan901
B        198.18.100.3/32 [200/0] via 198.19.1.3, 3d09h, Vlan901
C        198.18.100.4/32 is directly connected, Loopback901
      198.18.101.0/24 is variably subnetted, 2 subnets, 2 masks
B        198.18.101.0/24 [200/0] via 198.19.1.2, 05:39:39, Vlan901
                         [200/0] via 198.19.1.1, 05:39:39, Vlan901
B        198.18.101.10/32 [200/0] via 198.19.1.3, 05:39:56, Vlan901
      198.18.102.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.102.0/24 is directly connected, Vlan102
L        198.18.102.1/32 is directly connected, Vlan102
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [200/0] via 198.19.1.2, 3d09h, Vlan901
                      [200/0] via 198.19.1.1, 3d09h, Vlan901
      198.19.2.0/30 is subnetted, 5 subnets
B        198.19.2.48 [200/0] via 198.19.1.1, 3d09h, Vlan901
B        198.19.2.52 [200/0] via 198.19.1.1, 3d09h, Vlan901
B        198.19.2.56 [200/0] via 198.19.1.2, 3d09h, Vlan901
B        198.19.2.60 [200/0] via 198.19.1.2, 3d09h, Vlan901
B        198.19.2.76 [200/0] via 198.19.1.2, 3d09h, Vlan901
                     [200/0] via 198.19.1.1, 3d09h, Vlan901
      198.19.5.0/30 is subnetted, 1 subnets
B        198.19.5.32 [200/0] via 198.19.1.2, 3d09h, Vlan901
                     [200/0] via 198.19.1.1, 3d09h, Vlan901

Routing Table: blue
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.1.2 to network 0.0.0.0

B*    0.0.0.0/0 [200/0] via 198.19.1.2, 3d02h, Vlan902
                [200/0] via 198.19.1.1, 3d02h, Vlan902
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.30.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan902
                        [200/0] via 198.19.1.1, 3d09h, Vlan902
B        10.210.0.0/16 [200/0] via 198.19.1.2, 3d08h, Vlan902
                       [200/0] via 198.19.1.1, 3d08h, Vlan902
B     198.18.144.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan902
                      [200/0] via 198.19.1.1, 3d09h, Vlan902
B     198.18.146.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan902
                      [200/0] via 198.19.1.1, 3d09h, Vlan902
      198.18.200.0/24 is variably subnetted, 3 subnets, 2 masks
B        198.18.200.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan902
                         [200/0] via 198.19.1.1, 3d09h, Vlan902
B        198.18.200.3/32 [200/0] via 198.19.1.3, 3d09h, Vlan902
C        198.18.200.4/32 is directly connected, Loopback902
      198.18.201.0/24 is variably subnetted, 3 subnets, 2 masks
C        198.18.201.0/24 is directly connected, Vlan201
L        198.18.201.1/32 is directly connected, Vlan201
B        198.18.201.10/32 [200/0] via 198.19.1.3, 3d07h, Vlan902
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [200/0] via 198.19.1.2, 3d09h, Vlan902
                      [200/0] via 198.19.1.1, 3d09h, Vlan902
      198.19.5.0/30 is subnetted, 4 subnets
B        198.19.5.16 [200/0] via 198.19.1.1, 3d09h, Vlan902
B        198.19.5.20 [200/0] via 198.19.1.1, 3d09h, Vlan902
B        198.19.5.24 [200/0] via 198.19.1.2, 3d09h, Vlan902
B        198.19.5.28 [200/0] via 198.19.1.2, 3d09h, Vlan902

Routing Table: green
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.1.2 to network 0.0.0.0

B*    0.0.0.0/0 [200/0] via 198.19.1.2, 3d02h, Vlan903
                [200/0] via 198.19.1.1, 3d02h, Vlan903
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.20.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan903
                        [200/0] via 198.19.1.1, 3d09h, Vlan903
B        10.210.0.0/16 [200/0] via 198.19.1.2, 3d08h, Vlan903
                       [200/0] via 198.19.1.1, 3d08h, Vlan903
B     198.18.143.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan903
                      [200/0] via 198.19.1.1, 3d09h, Vlan903
B     198.18.145.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan903
                      [200/0] via 198.19.1.1, 3d09h, Vlan903
      198.18.220.0/24 is variably subnetted, 3 subnets, 2 masks
B        198.18.220.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan903
                         [200/0] via 198.19.1.1, 3d09h, Vlan903
B        198.18.220.3/32 [200/0] via 198.19.1.3, 3d09h, Vlan903
C        198.18.220.4/32 is directly connected, Loopback903
      198.18.221.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.221.0/24 is directly connected, Vlan221
L        198.18.221.1/32 is directly connected, Vlan221
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [200/0] via 198.19.1.2, 3d09h, Vlan903
                      [200/0] via 198.19.1.1, 3d09h, Vlan903
      198.19.5.0/30 is subnetted, 4 subnets
B        198.19.5.0 [200/0] via 198.19.1.1, 3d09h, Vlan903
B        198.19.5.4 [200/0] via 198.19.1.1, 3d09h, Vlan903
B        198.19.5.8 [200/0] via 198.19.1.2, 3d09h, Vlan903
B        198.19.5.12 [200/0] via 198.19.1.2, 3d09h, Vlan903
Leaf-02#</pre>

#### Post

<pre>Status: ok
Command: show ip route vrf *
Message: 
Output:
show ip route vrf *
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.2.21 to network 0.0.0.0

O*E2  0.0.0.0/0 [110/1] via 198.19.2.21, 00:03:04, GigabitEthernet1/0/2
                [110/1] via 198.19.2.5, 00:03:05, GigabitEthernet1/0/1
      198.19.1.0/32 is subnetted, 5 subnets
O        198.19.1.1 [110/2] via 198.19.2.5, 00:03:05, GigabitEthernet1/0/1
O        198.19.1.2 [110/2] via 198.19.2.21, 00:03:04, GigabitEthernet1/0/2
O        198.19.1.3 [110/3] via 198.19.2.21, 00:03:04, GigabitEthernet1/0/2
                    [110/3] via 198.19.2.5, 00:03:05, GigabitEthernet1/0/1
C        198.19.1.4 is directly connected, Loopback0
O        198.19.1.100 [110/2] via 198.19.2.21, 00:03:04, GigabitEthernet1/0/2
                      [110/2] via 198.19.2.5, 00:03:05, GigabitEthernet1/0/1
      198.19.2.0/24 is variably subnetted, 6 subnets, 2 masks
O        198.19.2.0/30 [110/2] via 198.19.2.5, 00:03:05, GigabitEthernet1/0/1
C        198.19.2.4/30 is directly connected, GigabitEthernet1/0/1
L        198.19.2.6/32 is directly connected, GigabitEthernet1/0/1
O        198.19.2.16/30 
           [110/2] via 198.19.2.21, 00:03:04, GigabitEthernet1/0/2
C        198.19.2.20/30 is directly connected, GigabitEthernet1/0/2
L        198.19.2.22/32 is directly connected, GigabitEthernet1/0/2

Routing Table: Mgmt-vrf
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.18.1.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 198.18.1.1
      198.18.1.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.1.0/24 is directly connected, GigabitEthernet0/0
L        198.18.1.104/32 is directly connected, GigabitEthernet0/0

Routing Table: blue
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.1.2 to network 0.0.0.0

B*    0.0.0.0/0 [200/0] via 198.19.1.2, 00:02:09, Vlan902
                [200/0] via 198.19.1.1, 00:02:09, Vlan902
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.30.0/24 [200/0] via 198.19.1.2, 00:02:09, Vlan902
                        [200/0] via 198.19.1.1, 00:02:09, Vlan902
B        10.210.0.0/16 [200/0] via 198.19.1.2, 00:02:09, Vlan902
                       [200/0] via 198.19.1.1, 00:02:09, Vlan902
B     198.18.144.0/24 [200/0] via 198.19.1.2, 00:02:09, Vlan902
                      [200/0] via 198.19.1.1, 00:02:09, Vlan902
B     198.18.146.0/24 [200/0] via 198.19.1.2, 00:02:09, Vlan902
                      [200/0] via 198.19.1.1, 00:02:09, Vlan902
      198.18.200.0/24 is variably subnetted, 3 subnets, 2 masks
B        198.18.200.0/24 [200/0] via 198.19.1.2, 00:02:09, Vlan902
                         [200/0] via 198.19.1.1, 00:02:09, Vlan902
B        198.18.200.3/32 [200/0] via 198.19.1.3, 00:02:09, Vlan902
C        198.18.200.4/32 is directly connected, Loopback902
      198.18.201.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.201.0/24 is directly connected, Vlan201
L        198.18.201.1/32 is directly connected, Vlan201
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [200/0] via 198.19.1.2, 00:02:09, Vlan902
                      [200/0] via 198.19.1.1, 00:02:09, Vlan902
      198.19.5.0/30 is subnetted, 4 subnets
B        198.19.5.16 [200/0] via 198.19.1.1, 00:02:09, Vlan902
B        198.19.5.20 [200/0] via 198.19.1.1, 00:02:09, Vlan902
B        198.19.5.24 [200/0] via 198.19.1.2, 00:02:09, Vlan902
B        198.19.5.28 [200/0] via 198.19.1.2, 00:02:09, Vlan902

Routing Table: green
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.1.2 to network 0.0.0.0

B*    0.0.0.0/0 [200/0] via 198.19.1.2, 00:02:09, Vlan903
                [200/0] via 198.19.1.1, 00:02:09, Vlan903
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.20.0/24 [200/0] via 198.19.1.2, 00:02:09, Vlan903
                        [200/0] via 198.19.1.1, 00:02:09, Vlan903
B        10.210.0.0/16 [200/0] via 198.19.1.2, 00:02:09, Vlan903
                       [200/0] via 198.19.1.1, 00:02:09, Vlan903
B     198.18.143.0/24 [200/0] via 198.19.1.2, 00:02:09, Vlan903
                      [200/0] via 198.19.1.1, 00:02:09, Vlan903
B     198.18.145.0/24 [200/0] via 198.19.1.2, 00:02:09, Vlan903
                      [200/0] via 198.19.1.1, 00:02:09, Vlan903
      198.18.220.0/24 is variably subnetted, 3 subnets, 2 masks
B        198.18.220.0/24 [200/0] via 198.19.1.2, 00:02:09, Vlan903
                         [200/0] via 198.19.1.1, 00:02:09, Vlan903
B        198.18.220.3/32 [200/0] via 198.19.1.3, 00:02:09, Vlan903
C        198.18.220.4/32 is directly connected, Loopback903
      198.18.221.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.221.0/24 is directly connected, Vlan221
L        198.18.221.1/32 is directly connected, Vlan221
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [200/0] via 198.19.1.2, 00:02:09, Vlan903
                      [200/0] via 198.19.1.1, 00:02:09, Vlan903
      198.19.5.0/30 is subnetted, 4 subnets
B        198.19.5.0 [200/0] via 198.19.1.1, 00:02:09, Vlan903
B        198.19.5.4 [200/0] via 198.19.1.1, 00:02:09, Vlan903
B        198.19.5.8 [200/0] via 198.19.1.2, 00:02:09, Vlan903
B        198.19.5.12 [200/0] via 198.19.1.2, 00:02:09, Vlan903

Routing Table: red
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.1.2 to network 0.0.0.0

B*    0.0.0.0/0 [200/0] via 198.19.1.2, 00:02:09, Vlan901
                [200/0] via 198.19.1.1, 00:02:09, Vlan901
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.10.0/24 [200/0] via 198.19.1.2, 00:02:09, Vlan901
                        [200/0] via 198.19.1.1, 00:02:09, Vlan901
B        10.210.0.0/16 [200/0] via 198.19.1.2, 00:02:09, Vlan901
                       [200/0] via 198.19.1.1, 00:02:09, Vlan901
      198.18.100.0/24 is variably subnetted, 3 subnets, 2 masks
B        198.18.100.0/24 [200/0] via 198.19.1.2, 00:02:09, Vlan901
                         [200/0] via 198.19.1.1, 00:02:09, Vlan901
B        198.18.100.3/32 [200/0] via 198.19.1.3, 00:02:09, Vlan901
C        198.18.100.4/32 is directly connected, Loopback901
B     198.18.101.0/24 [200/0] via 198.19.1.3, 00:02:09, Vlan901
      198.18.102.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.102.0/24 is directly connected, Vlan102
L        198.18.102.1/32 is directly connected, Vlan102
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [200/0] via 198.19.1.2, 00:02:09, Vlan901
                      [200/0] via 198.19.1.1, 00:02:09, Vlan901
      198.19.2.0/30 is subnetted, 5 subnets
B        198.19.2.48 [200/0] via 198.19.1.1, 00:02:09, Vlan901
B        198.19.2.52 [200/0] via 198.19.1.1, 00:02:09, Vlan901
B        198.19.2.56 [200/0] via 198.19.1.2, 00:02:09, Vlan901
B        198.19.2.60 [200/0] via 198.19.1.2, 00:02:09, Vlan901
B        198.19.2.76 [200/0] via 198.19.1.2, 00:02:09, Vlan901
                     [200/0] via 198.19.1.1, 00:02:09, Vlan901
      198.19.5.0/30 is subnetted, 1 subnets
B        198.19.5.32 [200/0] via 198.19.1.2, 00:02:09, Vlan901
                     [200/0] via 198.19.1.1, 00:02:09, Vlan901
Leaf-02#</pre>

## Device

<pre>Hostname: Leaf-01.dcloud.cisco.com
ID: e7057ab1-827b-4962-8fd6-8e9c6b5ac5f3</pre>

### version - changed

#### Pre

<pre>Status: ok
Command: show version
Message: 
Output:
show version
Cisco IOS XE Software, Version 17.18.02
Cisco IOS Software [IOSXE], Catalyst L3 Switch Software (CAT9KV_IOSXE), Version 17.18.2, RELEASE SOFTWARE (fc3)
Technical Support: http://www.cisco.com/techsupport
Copyright (c) 1986-2025 by Cisco Systems, Inc.
Compiled Fri 19-Dec-25 03:43 by mcpre


Cisco IOS-XE software, Copyright (c) 2005-2025 by cisco Systems, Inc.
All rights reserved.  Certain components of Cisco IOS-XE software are
licensed under the GNU General Public License (&#34;GPL&#34;) Version 2.0.  The
software code licensed under GPL Version 2.0 is free software that comes
with ABSOLUTELY NO WARRANTY.  You can redistribute and/or modify such
GPL code under the terms of GPL Version 2.0.  For more details, see the
documentation or &#34;License Notice&#34; file accompanying the IOS-XE software,
or the applicable URL provided on the flyer accompanying the IOS-XE
software.


ROM: IOS-XE ROMMON
BOOTLDR: ^T0
Leaf-01 uptime is 3 days, 10 hours, 57 minutes
Uptime for this control processor is 3 days, 10 hours, 59 minutes
System returned to ROM by unknown reload cause - reason ptr 0xF, PC 0x0,address 0x0
System image file is &#34;bootflash:packages.conf&#34;
Last reload reason: unknown reload cause - reason ptr 0xF, PC 0x0,address 0x0



This product contains cryptographic features and is subject to United
States and local country laws governing import, export, transfer and
use. Delivery of Cisco cryptographic products does not imply
third-party authority to import, export, distribute or use encryption.
Importers, exporters, distributors and users are responsible for
compliance with U.S. and local country laws. By using this product you
agree to comply with applicable laws and regulations. If you are unable
to comply with U.S. and local laws, return this product immediately.

A summary of U.S. laws governing Cisco cryptographic products may be found at:
http://www.cisco.com/wwl/export/crypto/tool/stqrg.html

If you require further assistance please contact us by sending email to
export@cisco.com.


Technology Package License Information: 

------------------------------------------------------------------------------
Technology-package                                     Technology-package
Current                        Type                       Next reboot  
------------------------------------------------------------------------------
network-advantage   	Smart License                 	 network-advantage   
dna-advantage       	Subscription Smart License    	 dna-advantage                 


Smart Licensing Status: Smart Licensing Using Policy

cisco C9KV-Q200-8P (VXE) processor (revision VXE) with 1787967K/3075K bytes of memory.
Processor board ID CML12103Q20
8 Virtual Ethernet interfaces
24 Gigabit Ethernet interfaces
32768K bytes of non-volatile configuration memory.
12582912K bytes of physical memory.
28303360K bytes of virtual hard disk at bootflash:.

Base Ethernet MAC Address          : 52:54:00:1c:8d:10
Motherboard Assembly Number        : 
Motherboard Serial Number          : 
Model Revision Number              : 
Motherboard Revision Number        : 
Model Number                       : C9300-4V
System Serial Number               : CML12103Q20
CLEI Code Number                   : 
Platform board ID                  : CAT9K_VIRTUAL Q200


Switch Ports Model              SW Version        SW Image              Mode   
------ ----- -----              ----------        ----------            ----   
*    1 24    CAT9K_VIRTUAL Q200                   CAT9KV_IOSXE          INSTALL


Configuration register is 0x2102

Leaf-01#</pre>

#### Post

<pre>Status: ok
Command: show version
Message: 
Output:
show version
Cisco IOS XE Software, Version 17.18.05
Cisco IOS Software [IOSXE], Catalyst L3 Switch Software (CAT9KV_IOSXE), Version 17.18.5, RELEASE SOFTWARE (fc2)
Technical Support: http://www.cisco.com/techsupport
Copyright (c) 1986-2026 by Cisco Systems, Inc.
Compiled Fri 09-Oct-26 17:30 by mcpre


Cisco IOS-XE software, Copyright (c) 2005-2026 by cisco Systems, Inc.
All rights reserved.  Certain components of Cisco IOS-XE software are
licensed under the GNU General Public License (&#34;GPL&#34;) Version 2.0.  The
software code licensed under GPL Version 2.0 is free software that comes
with ABSOLUTELY NO WARRANTY.  You can redistribute and/or modify such
GPL code under the terms of GPL Version 2.0.  For more details, see the
documentation or &#34;License Notice&#34; file accompanying the IOS-XE software,
or the applicable URL provided on the flyer accompanying the IOS-XE
software.


ROM: IOS-XE ROMMON
BOOTLDR: 40
Leaf-01 uptime is 6 minutes
Uptime for this control processor is 8 minutes
System returned to ROM by Image Install 
System image file is &#34;bootflash:packages.conf&#34;
Last reload reason: Image Install 



This product contains cryptographic features and is subject to United
States and local country laws governing import, export, transfer and
use. Delivery of Cisco cryptographic products does not imply
third-party authority to import, export, distribute or use encryption.
Importers, exporters, distributors and users are responsible for
compliance with U.S. and local country laws. By using this product you
agree to comply with applicable laws and regulations. If you are unable
to comply with U.S. and local laws, return this product immediately.

A summary of U.S. laws governing Cisco cryptographic products may be found at:
http://www.cisco.com/wwl/export/crypto/tool/stqrg.html

If you require further assistance please contact us by sending email to
export@cisco.com.


Technology Package License Information: 

------------------------------------------------------------------------------
Technology-package                                     Technology-package
Current                        Type                       Next reboot  
------------------------------------------------------------------------------
network-advantage   	Smart License                 	 network-advantage   
dna-advantage       	Subscription Smart License    	 dna-advantage                 


Smart Licensing Status: Smart Licensing Using Policy

cisco C9KV-Q200-8P (VXE) processor (revision VXE) with 1787321K/3075K bytes of memory.
Processor board ID CML12103Q20
8 Virtual Ethernet interfaces
24 Gigabit Ethernet interfaces
32768K bytes of non-volatile configuration memory.
12582912K bytes of physical memory.
28303360K bytes of virtual hard disk at bootflash:.

Base Ethernet MAC Address          : 52:54:00:1c:8d:10
Motherboard Assembly Number        : 
Motherboard Serial Number          : 
Model Revision Number              : 
Motherboard Revision Number        : 
Model Number                       : C9300-4V
System Serial Number               : CML12103Q20
CLEI Code Number                   : 
Platform board ID                  : CAT9K_VIRTUAL Q200


Switch Ports Model              SW Version        SW Image              Mode   
------ ----- -----              ----------        ----------            ----   
*    1 24    CAT9K_VIRTUAL Q200                   CAT9KV_IOSXE          INSTALL


Configuration register is 0x2102

Leaf-01#</pre>

### interfaces - changed

#### Pre

<pre>Status: ok
Command: show ip interface brief
Message: 
Output:
show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
Vlan1                  unassigned      YES NVRAM  administratively down down    
Vlan101                198.18.101.1    YES manual up                    up      
Vlan102                198.18.102.1    YES manual up                    up      
Vlan201                198.18.201.1    YES manual up                    up      
Vlan221                198.18.221.1    YES manual up                    up      
Vlan901                198.19.1.3      YES unset  up                    up      
Vlan902                198.19.1.3      YES unset  up                    up      
Vlan903                198.19.1.3      YES unset  up                    up      
GigabitEthernet0/0     198.18.1.103    YES NVRAM  up                    up      
GigabitEthernet1/0/1   198.19.2.2      YES NVRAM  up                    up      
GigabitEthernet1/0/2   198.19.2.18     YES NVRAM  up                    up      
GigabitEthernet1/0/3   unassigned      YES unset  up                    up      
GigabitEthernet1/0/4   unassigned      YES unset  up                    up      
GigabitEthernet1/0/5   unassigned      YES unset  up                    up      
GigabitEthernet1/0/6   unassigned      YES unset  up                    up      
GigabitEthernet1/0/7   unassigned      YES unset  up                    up      
GigabitEthernet1/0/8   unassigned      YES unset  up                    up      
GigabitEthernet1/0/9   unassigned      YES unset  up                    up      
GigabitEthernet1/0/10  unassigned      YES unset  up                    up      
GigabitEthernet1/0/11  unassigned      YES unset  up                    up      
GigabitEthernet1/0/12  unassigned      YES unset  up                    up      
GigabitEthernet1/0/13  unassigned      YES unset  up                    up      
GigabitEthernet1/0/14  unassigned      YES unset  up                    up      
GigabitEthernet1/0/15  unassigned      YES unset  up                    up      
GigabitEthernet1/0/16  unassigned      YES unset  up                    up      
GigabitEthernet1/0/17  unassigned      YES unset  up                    up      
GigabitEthernet1/0/18  unassigned      YES unset  up                    up      
GigabitEthernet1/0/19  unassigned      YES unset  up                    up      
GigabitEthernet1/0/20  unassigned      YES unset  up                    up      
GigabitEthernet1/0/21  unassigned      YES unset  up                    up      
GigabitEthernet1/0/22  unassigned      YES unset  up                    up      
GigabitEthernet1/0/23  unassigned      YES unset  up                    up      
GigabitEthernet1/0/24  unassigned      YES unset  up                    up      
nve1                   unassigned      YES unset  up                    up      
Loopback0              198.19.1.3      YES NVRAM  up                    up      
Loopback901            198.18.100.3    YES manual up                    up      
Loopback902            198.18.200.3    YES manual up                    up      
Loopback903            198.18.220.3    YES manual up                    up      
Tunnel0                198.19.1.3      YES unset  up                    up      
Tunnel1                198.19.2.18     YES unset  up                    up      
Tunnel2                198.18.100.3    YES unset  up                    up      
Tunnel3                198.18.200.3    YES unset  up                    up      
Tunnel4                198.18.220.3    YES unset  up                    up      
Leaf-01#</pre>

#### Post

<pre>Status: ok
Command: show ip interface brief
Message: 
Output:
show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
Vlan1                  unassigned      YES NVRAM  administratively down down    
Vlan101                198.18.101.1    YES NVRAM  up                    up      
Vlan102                198.18.102.1    YES NVRAM  up                    up      
Vlan201                198.18.201.1    YES NVRAM  up                    up      
Vlan221                198.18.221.1    YES NVRAM  up                    up      
Vlan901                198.19.1.3      YES unset  up                    up      
Vlan902                198.19.1.3      YES unset  up                    up      
Vlan903                198.19.1.3      YES unset  up                    up      
GigabitEthernet0/0     198.18.1.103    YES NVRAM  up                    up      
GigabitEthernet1/0/1   198.19.2.2      YES NVRAM  up                    up      
GigabitEthernet1/0/2   198.19.2.18     YES NVRAM  up                    up      
GigabitEthernet1/0/3   unassigned      YES unset  up                    up      
GigabitEthernet1/0/4   unassigned      YES unset  up                    up      
GigabitEthernet1/0/5   unassigned      YES unset  up                    up      
GigabitEthernet1/0/6   unassigned      YES unset  up                    up      
GigabitEthernet1/0/7   unassigned      YES unset  up                    up      
GigabitEthernet1/0/8   unassigned      YES unset  up                    up      
GigabitEthernet1/0/9   unassigned      YES unset  up                    up      
GigabitEthernet1/0/10  unassigned      YES unset  up                    up      
GigabitEthernet1/0/11  unassigned      YES unset  up                    up      
GigabitEthernet1/0/12  unassigned      YES unset  up                    up      
GigabitEthernet1/0/13  unassigned      YES unset  up                    up      
GigabitEthernet1/0/14  unassigned      YES unset  up                    up      
GigabitEthernet1/0/15  unassigned      YES unset  up                    up      
GigabitEthernet1/0/16  unassigned      YES unset  up                    up      
GigabitEthernet1/0/17  unassigned      YES unset  up                    up      
GigabitEthernet1/0/18  unassigned      YES unset  up                    up      
GigabitEthernet1/0/19  unassigned      YES unset  up                    up      
GigabitEthernet1/0/20  unassigned      YES unset  up                    up      
GigabitEthernet1/0/21  unassigned      YES unset  up                    up      
GigabitEthernet1/0/22  unassigned      YES unset  up                    up      
GigabitEthernet1/0/23  unassigned      YES unset  up                    up      
GigabitEthernet1/0/24  unassigned      YES unset  up                    up      
nve1                   unassigned      YES unset  up                    up      
Loopback0              198.19.1.3      YES NVRAM  up                    up      
Loopback901            198.18.100.3    YES NVRAM  up                    up      
Loopback902            198.18.200.3    YES NVRAM  up                    up      
Loopback903            198.18.220.3    YES NVRAM  up                    up      
Tunnel0                198.19.1.3      YES unset  up                    up      
Tunnel1                198.19.2.18     YES unset  up                    up      
Tunnel2                198.18.100.3    YES unset  up                    up      
Tunnel3                198.18.200.3    YES unset  up                    up      
Tunnel4                198.18.220.3    YES unset  up                    up      
Leaf-01#</pre>

### cdp - changed

#### Pre

<pre>Status: ok
Command: show cdp neighbors
Message: 
Output:
show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone, 
                  D - Remote, C - CVTA, M - Two-port Mac Relay 

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
dc-border1(9AR2W47P3KV)
                 Gig 0/0           153             R S C  N9K-C9300 mgmt0
core2.dcloud.cisco.com(919H8RUNU7K)
                 Gig 0/0           153             R S C  N9K-C9300 mgmt0
Leaf-02.dcloud.cisco.com
                 Gig 0/0           174             R S I  C9KV-Q200 Gig 0/0
dc-spine1(9P64QP72H7Z)
                 Gig 0/0           142             R S C  N9K-C9300 mgmt0
Spine-02.dcloud.cisco.com
                 Gig 1/0/2         163             R S I  C9KV-Q200 Gig 1/0/1
Spine-02.dcloud.cisco.com
                 Gig 0/0           126             R S I  C9KV-Q200 Gig 0/0
Spine-01.dcloud.cisco.com
                 Gig 1/0/1         125             R S I  C9KV-Q200 Gig 1/0/1
Spine-01.dcloud.cisco.com
                 Gig 0/0           172             R S I  C9KV-Q200 Gig 0/0
dc-leaf1(9LDVCLIWY7E)
                 Gig 0/0           153             R S C  N9K-C9300 mgmt0
dc-border2(90Y8S3DRYXX)
                 Gig 0/0           142             R S C  N9K-C9300 mgmt0
dc-spine2(9ALYQJGESIM)
                 Gig 0/0           153             R S C  N9K-C9300 mgmt0
dc-leaf2(9AYMO2JWLQX)
                 Gig 0/0           153             R S C  N9K-C9300 mgmt0
core1.dcloud.cisco.com(9SU2NBAXNXT)
                 Gig 0/0           153             R S C  N9K-C9300 mgmt0

Total cdp entries displayed : 13
Leaf-01#</pre>

#### Post

<pre>Status: ok
Command: show cdp neighbors
Message: 
Output:
show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone, 
                  D - Remote, C - CVTA, M - Two-port Mac Relay 

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
dc-border1(9AR2W47P3KV)
                 Gig 0/0           147             R S C  N9K-C9300 mgmt0
core2.dcloud.cisco.com(919H8RUNU7K)
                 Gig 0/0           147             R S C  N9K-C9300 mgmt0
Leaf-02.dcloud.cisco.com
                 Gig 0/0           176             R S I  C9KV-Q200 Gig 0/0
dc-spine1(9P64QP72H7Z)
                 Gig 0/0           142             R S C  N9K-C9300 mgmt0
Spine-02.dcloud.cisco.com
                 Gig 1/0/2         139             R S I  C9KV-Q200 Gig 1/0/1
Spine-02.dcloud.cisco.com
                 Gig 0/0           145             R S I  C9KV-Q200 Gig 0/0
Spine-01.dcloud.cisco.com
                 Gig 1/0/1         135             R S I  C9KV-Q200 Gig 1/0/1
Spine-01.dcloud.cisco.com
                 Gig 0/0           121             R S I  C9KV-Q200 Gig 0/0
dc-leaf1(9LDVCLIWY7E)
                 Gig 0/0           147             R S C  N9K-C9300 mgmt0
dc-border2(90Y8S3DRYXX)
                 Gig 0/0           142             R S C  N9K-C9300 mgmt0
dc-spine2(9ALYQJGESIM)
                 Gig 0/0           147             R S C  N9K-C9300 mgmt0
core1.dcloud.cisco.com(9SU2NBAXNXT)
                 Gig 0/0           147             R S C  N9K-C9300 mgmt0
dc-leaf2(9AYMO2JWLQX)
                 Gig 0/0           147             R S C  N9K-C9300 mgmt0

Total cdp entries displayed : 13
Leaf-01#</pre>

### routes - changed

#### Pre

<pre>Status: ok
Command: show ip route vrf *
Message: 
Output:
show ip route vrf *
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.2.17 to network 0.0.0.0

O*E2  0.0.0.0/0 [110/1] via 198.19.2.17, 3d10h, GigabitEthernet1/0/2
                [110/1] via 198.19.2.1, 3d10h, GigabitEthernet1/0/1
      198.19.1.0/32 is subnetted, 5 subnets
O        198.19.1.1 [110/2] via 198.19.2.1, 3d10h, GigabitEthernet1/0/1
O        198.19.1.2 [110/2] via 198.19.2.17, 3d10h, GigabitEthernet1/0/2
C        198.19.1.3 is directly connected, Loopback0
O        198.19.1.4 [110/3] via 198.19.2.17, 3d10h, GigabitEthernet1/0/2
                    [110/3] via 198.19.2.1, 3d10h, GigabitEthernet1/0/1
O        198.19.1.100 [110/2] via 198.19.2.17, 3d09h, GigabitEthernet1/0/2
                      [110/2] via 198.19.2.1, 3d09h, GigabitEthernet1/0/1
      198.19.2.0/24 is variably subnetted, 6 subnets, 2 masks
C        198.19.2.0/30 is directly connected, GigabitEthernet1/0/1
L        198.19.2.2/32 is directly connected, GigabitEthernet1/0/1
O        198.19.2.4/30 [110/2] via 198.19.2.1, 3d10h, GigabitEthernet1/0/1
C        198.19.2.16/30 is directly connected, GigabitEthernet1/0/2
L        198.19.2.18/32 is directly connected, GigabitEthernet1/0/2
O        198.19.2.20/30 [110/2] via 198.19.2.17, 3d10h, GigabitEthernet1/0/2

Routing Table: Mgmt-vrf
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.18.1.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 198.18.1.1
      198.18.1.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.1.0/24 is directly connected, GigabitEthernet0/0
L        198.18.1.103/32 is directly connected, GigabitEthernet0/0

Routing Table: red
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.1.2 to network 0.0.0.0

B*    0.0.0.0/0 [200/0] via 198.19.1.2, 3d02h, Vlan901
                [200/0] via 198.19.1.1, 3d02h, Vlan901
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.10.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan901
                        [200/0] via 198.19.1.1, 3d09h, Vlan901
B        10.210.0.0/16 [200/0] via 198.19.1.2, 3d08h, Vlan901
                       [200/0] via 198.19.1.1, 3d08h, Vlan901
      198.18.100.0/24 is variably subnetted, 3 subnets, 2 masks
B        198.18.100.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan901
                         [200/0] via 198.19.1.1, 3d09h, Vlan901
C        198.18.100.3/32 is directly connected, Loopback901
B        198.18.100.4/32 [200/0] via 198.19.1.4, 3d09h, Vlan901
      198.18.101.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.101.0/24 is directly connected, Vlan101
L        198.18.101.1/32 is directly connected, Vlan101
      198.18.102.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.102.0/24 is directly connected, Vlan102
L        198.18.102.1/32 is directly connected, Vlan102
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [200/0] via 198.19.1.2, 3d09h, Vlan901
                      [200/0] via 198.19.1.1, 3d09h, Vlan901
      198.19.2.0/30 is subnetted, 5 subnets
B        198.19.2.48 [200/0] via 198.19.1.1, 3d09h, Vlan901
B        198.19.2.52 [200/0] via 198.19.1.1, 3d09h, Vlan901
B        198.19.2.56 [200/0] via 198.19.1.2, 3d09h, Vlan901
B        198.19.2.60 [200/0] via 198.19.1.2, 3d09h, Vlan901
B        198.19.2.76 [200/0] via 198.19.1.2, 3d09h, Vlan901
                     [200/0] via 198.19.1.1, 3d09h, Vlan901
      198.19.5.0/30 is subnetted, 1 subnets
B        198.19.5.32 [200/0] via 198.19.1.2, 3d09h, Vlan901
                     [200/0] via 198.19.1.1, 3d09h, Vlan901

Routing Table: blue
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.1.2 to network 0.0.0.0

B*    0.0.0.0/0 [200/0] via 198.19.1.2, 3d02h, Vlan902
                [200/0] via 198.19.1.1, 3d02h, Vlan902
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.30.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan902
                        [200/0] via 198.19.1.1, 3d09h, Vlan902
B        10.210.0.0/16 [200/0] via 198.19.1.2, 3d08h, Vlan902
                       [200/0] via 198.19.1.1, 3d08h, Vlan902
B     198.18.144.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan902
                      [200/0] via 198.19.1.1, 3d09h, Vlan902
B     198.18.146.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan902
                      [200/0] via 198.19.1.1, 3d09h, Vlan902
      198.18.200.0/24 is variably subnetted, 3 subnets, 2 masks
B        198.18.200.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan902
                         [200/0] via 198.19.1.1, 3d09h, Vlan902
C        198.18.200.3/32 is directly connected, Loopback902
B        198.18.200.4/32 [200/0] via 198.19.1.4, 3d09h, Vlan902
      198.18.201.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.201.0/24 is directly connected, Vlan201
L        198.18.201.1/32 is directly connected, Vlan201
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [200/0] via 198.19.1.2, 3d09h, Vlan902
                      [200/0] via 198.19.1.1, 3d09h, Vlan902
      198.19.5.0/30 is subnetted, 4 subnets
B        198.19.5.16 [200/0] via 198.19.1.1, 3d09h, Vlan902
B        198.19.5.20 [200/0] via 198.19.1.1, 3d09h, Vlan902
B        198.19.5.24 [200/0] via 198.19.1.2, 3d09h, Vlan902
B        198.19.5.28 [200/0] via 198.19.1.2, 3d09h, Vlan902

Routing Table: green
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.1.2 to network 0.0.0.0

B*    0.0.0.0/0 [200/0] via 198.19.1.2, 3d02h, Vlan903
                [200/0] via 198.19.1.1, 3d02h, Vlan903
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.20.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan903
                        [200/0] via 198.19.1.1, 3d09h, Vlan903
B        10.210.0.0/16 [200/0] via 198.19.1.2, 3d08h, Vlan903
                       [200/0] via 198.19.1.1, 3d08h, Vlan903
B     198.18.143.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan903
                      [200/0] via 198.19.1.1, 3d09h, Vlan903
B     198.18.145.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan903
                      [200/0] via 198.19.1.1, 3d09h, Vlan903
      198.18.220.0/24 is variably subnetted, 3 subnets, 2 masks
B        198.18.220.0/24 [200/0] via 198.19.1.2, 3d09h, Vlan903
                         [200/0] via 198.19.1.1, 3d09h, Vlan903
C        198.18.220.3/32 is directly connected, Loopback903
B        198.18.220.4/32 [200/0] via 198.19.1.4, 3d09h, Vlan903
      198.18.221.0/24 is variably subnetted, 3 subnets, 2 masks
C        198.18.221.0/24 is directly connected, Vlan221
L        198.18.221.1/32 is directly connected, Vlan221
B        198.18.221.10/32 [200/0] via 198.19.1.4, 00:50:20, Vlan903
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [200/0] via 198.19.1.2, 3d09h, Vlan903
                      [200/0] via 198.19.1.1, 3d09h, Vlan903
      198.19.5.0/30 is subnetted, 4 subnets
B        198.19.5.0 [200/0] via 198.19.1.1, 3d09h, Vlan903
B        198.19.5.4 [200/0] via 198.19.1.1, 3d09h, Vlan903
B        198.19.5.8 [200/0] via 198.19.1.2, 3d09h, Vlan903
B        198.19.5.12 [200/0] via 198.19.1.2, 3d09h, Vlan903
Leaf-01#</pre>

#### Post

<pre>Status: ok
Command: show ip route vrf *
Message: 
Output:
show ip route vrf *
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.2.17 to network 0.0.0.0

O*E2  0.0.0.0/0 [110/1] via 198.19.2.17, 00:03:59, GigabitEthernet1/0/2
                [110/1] via 198.19.2.1, 00:03:59, GigabitEthernet1/0/1
      198.19.1.0/32 is subnetted, 5 subnets
O        198.19.1.1 [110/2] via 198.19.2.1, 00:03:59, GigabitEthernet1/0/1
O        198.19.1.2 [110/2] via 198.19.2.17, 00:03:59, GigabitEthernet1/0/2
C        198.19.1.3 is directly connected, Loopback0
O        198.19.1.4 [110/3] via 198.19.2.17, 00:03:08, GigabitEthernet1/0/2
                    [110/3] via 198.19.2.1, 00:03:09, GigabitEthernet1/0/1
O        198.19.1.100 [110/2] via 198.19.2.17, 00:03:59, GigabitEthernet1/0/2
                      [110/2] via 198.19.2.1, 00:03:59, GigabitEthernet1/0/1
      198.19.2.0/24 is variably subnetted, 6 subnets, 2 masks
C        198.19.2.0/30 is directly connected, GigabitEthernet1/0/1
L        198.19.2.2/32 is directly connected, GigabitEthernet1/0/1
O        198.19.2.4/30 [110/2] via 198.19.2.1, 00:03:59, GigabitEthernet1/0/1
C        198.19.2.16/30 is directly connected, GigabitEthernet1/0/2
L        198.19.2.18/32 is directly connected, GigabitEthernet1/0/2
O        198.19.2.20/30 
           [110/2] via 198.19.2.17, 00:03:59, GigabitEthernet1/0/2

Routing Table: Mgmt-vrf
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.18.1.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 198.18.1.1
      198.18.1.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.1.0/24 is directly connected, GigabitEthernet0/0
L        198.18.1.103/32 is directly connected, GigabitEthernet0/0

Routing Table: blue
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.1.2 to network 0.0.0.0

B*    0.0.0.0/0 [200/0] via 198.19.1.2, 00:03:58, Vlan902
                [200/0] via 198.19.1.1, 00:03:58, Vlan902
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.30.0/24 [200/0] via 198.19.1.2, 00:03:58, Vlan902
                        [200/0] via 198.19.1.1, 00:03:58, Vlan902
B        10.210.0.0/16 [200/0] via 198.19.1.2, 00:03:58, Vlan902
                       [200/0] via 198.19.1.1, 00:03:58, Vlan902
B     198.18.144.0/24 [200/0] via 198.19.1.2, 00:03:58, Vlan902
                      [200/0] via 198.19.1.1, 00:03:58, Vlan902
B     198.18.146.0/24 [200/0] via 198.19.1.2, 00:03:58, Vlan902
                      [200/0] via 198.19.1.1, 00:03:58, Vlan902
      198.18.200.0/24 is variably subnetted, 3 subnets, 2 masks
B        198.18.200.0/24 [200/0] via 198.19.1.2, 00:03:58, Vlan902
                         [200/0] via 198.19.1.1, 00:03:58, Vlan902
C        198.18.200.3/32 is directly connected, Loopback902
B        198.18.200.4/32 [200/0] via 198.19.1.4, 00:02:13, Vlan902
      198.18.201.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.201.0/24 is directly connected, Vlan201
L        198.18.201.1/32 is directly connected, Vlan201
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [200/0] via 198.19.1.2, 00:03:58, Vlan902
                      [200/0] via 198.19.1.1, 00:03:58, Vlan902
      198.19.5.0/30 is subnetted, 4 subnets
B        198.19.5.16 [200/0] via 198.19.1.1, 00:03:58, Vlan902
B        198.19.5.20 [200/0] via 198.19.1.1, 00:03:58, Vlan902
B        198.19.5.24 [200/0] via 198.19.1.2, 00:03:58, Vlan902
B        198.19.5.28 [200/0] via 198.19.1.2, 00:03:58, Vlan902

Routing Table: green
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.1.2 to network 0.0.0.0

B*    0.0.0.0/0 [200/0] via 198.19.1.2, 00:03:58, Vlan903
                [200/0] via 198.19.1.1, 00:03:58, Vlan903
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.20.0/24 [200/0] via 198.19.1.2, 00:03:58, Vlan903
                        [200/0] via 198.19.1.1, 00:03:58, Vlan903
B        10.210.0.0/16 [200/0] via 198.19.1.2, 00:03:58, Vlan903
                       [200/0] via 198.19.1.1, 00:03:58, Vlan903
B     198.18.143.0/24 [200/0] via 198.19.1.2, 00:03:58, Vlan903
                      [200/0] via 198.19.1.1, 00:03:58, Vlan903
B     198.18.145.0/24 [200/0] via 198.19.1.2, 00:03:58, Vlan903
                      [200/0] via 198.19.1.1, 00:03:58, Vlan903
      198.18.220.0/24 is variably subnetted, 3 subnets, 2 masks
B        198.18.220.0/24 [200/0] via 198.19.1.2, 00:03:58, Vlan903
                         [200/0] via 198.19.1.1, 00:03:58, Vlan903
C        198.18.220.3/32 is directly connected, Loopback903
B        198.18.220.4/32 [200/0] via 198.19.1.4, 00:02:13, Vlan903
      198.18.221.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.221.0/24 is directly connected, Vlan221
L        198.18.221.1/32 is directly connected, Vlan221
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [200/0] via 198.19.1.2, 00:03:58, Vlan903
                      [200/0] via 198.19.1.1, 00:03:58, Vlan903
      198.19.5.0/30 is subnetted, 4 subnets
B        198.19.5.0 [200/0] via 198.19.1.1, 00:03:58, Vlan903
B        198.19.5.4 [200/0] via 198.19.1.1, 00:03:58, Vlan903
B        198.19.5.8 [200/0] via 198.19.1.2, 00:03:58, Vlan903
B        198.19.5.12 [200/0] via 198.19.1.2, 00:03:58, Vlan903

Routing Table: red
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area 
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2, m - OMP
       n - NAT, Ni - NAT inside, No - NAT outside, Nd - NAT DIA
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       H - NHRP, G - NHRP registered, g - NHRP registration summary
       o - ODR, P - periodic downloaded static route, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR
       &amp; - replicated local route overrides by connected

Gateway of last resort is 198.19.1.2 to network 0.0.0.0

B*    0.0.0.0/0 [200/0] via 198.19.1.2, 00:03:58, Vlan901
                [200/0] via 198.19.1.1, 00:03:58, Vlan901
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
B        10.200.10.0/24 [200/0] via 198.19.1.2, 00:03:58, Vlan901
                        [200/0] via 198.19.1.1, 00:03:58, Vlan901
B        10.210.0.0/16 [200/0] via 198.19.1.2, 00:03:58, Vlan901
                       [200/0] via 198.19.1.1, 00:03:58, Vlan901
      198.18.100.0/24 is variably subnetted, 3 subnets, 2 masks
B        198.18.100.0/24 [200/0] via 198.19.1.2, 00:03:58, Vlan901
                         [200/0] via 198.19.1.1, 00:03:58, Vlan901
C        198.18.100.3/32 is directly connected, Loopback901
B        198.18.100.4/32 [200/0] via 198.19.1.4, 00:02:13, Vlan901
      198.18.101.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.101.0/24 is directly connected, Vlan101
L        198.18.101.1/32 is directly connected, Vlan101
      198.18.102.0/24 is variably subnetted, 2 subnets, 2 masks
C        198.18.102.0/24 is directly connected, Vlan102
L        198.18.102.1/32 is directly connected, Vlan102
      198.19.1.0/32 is subnetted, 1 subnets
B        198.19.1.254 [200/0] via 198.19.1.2, 00:03:58, Vlan901
                      [200/0] via 198.19.1.1, 00:03:58, Vlan901
      198.19.2.0/30 is subnetted, 5 subnets
B        198.19.2.48 [200/0] via 198.19.1.1, 00:03:58, Vlan901
B        198.19.2.52 [200/0] via 198.19.1.1, 00:03:58, Vlan901
B        198.19.2.56 [200/0] via 198.19.1.2, 00:03:58, Vlan901
B        198.19.2.60 [200/0] via 198.19.1.2, 00:03:58, Vlan901
B        198.19.2.76 [200/0] via 198.19.1.2, 00:03:58, Vlan901
                     [200/0] via 198.19.1.1, 00:03:58, Vlan901
      198.19.5.0/30 is subnetted, 1 subnets
B        198.19.5.32 [200/0] via 198.19.1.2, 00:03:58, Vlan901
                     [200/0] via 198.19.1.1, 00:03:58, Vlan901
Leaf-01#</pre>

