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
