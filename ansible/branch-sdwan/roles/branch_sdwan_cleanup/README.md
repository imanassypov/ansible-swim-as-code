branch_sdwan_cleanup
====================

Undoes [branch_sdwan_day1](../branch_sdwan_day1/README.md): returns the branch
SD-WAN edges to day-0, the frozen baseline that day-1 builds on, through SD-WAN
Manager config groups with the cisco.catalystwan collection.

```text
main.yml  →  read the WAN edges, require each target edge onboarded and the
             baseline config group (branch_sdwan_baseline)
edge.yml  →  per edge:
             1 release it from its day-1 config group and associate it with the
               baseline group, set the baseline variables, deploy
               (local module catalystwan_config_group,
               cisco.catalystwan.config_group_deployment); the deploy removes
               the service VPNs and applies the data model's hostname, site ID
               and management address. Skipped when the edge is already In Sync
               there with that hostname and site ID
             2 wait until the edge is In Sync
             3 delete its day-1 config group (edges[].config_group) and the
               service and private CLI profiles day-1 created for it
               (<config_group>_lan and <config_group>_cli); a
               profile another group still uses is kept, so the baseline's
               shared profiles are never deleted
```

It also brings newly added edges (`csdwan add`, config group `edge_basic`)
to day-0, and applies renames and site renumbering from the data model.

Day-0 leaves VPN 0 (INET/MPLS transport and the `/32` route to the script
server's image store) and VPN 512 management on each edge, the control plane
and the onboarding untouched. Re-runs report no changes.

Requirements
------------

- cisco.catalystwan 0.3.4 with `catalystwan==0.41.5.dev2`, ansible.utils
  (`ipaddr`, needs `netaddr`): `ansible/requirements.txt/.yml`.
- The local module `catalystwan_config_group` (pipeline `library/`).
- A Manager restored from the frozen baseline (config group `branch_sdwan_baseline`).

Role Variables
--------------

| Variable | Required | Default | Description |
|---|---|---|---|
| `branch_sdwan_cleanup_manager_credentials` | yes | | cisco.catalystwan `manager_credentials` (url, port, username, password) |
| `branch_sdwan_cleanup_edges` | yes | | `edges[]` entries (`edges/*.yaml`) to return to day-0 |
| `branch_sdwan_cleanup_mgmt_prefix_length` | yes | | `management.prefix_length` (`fabric.yaml`) |
| `branch_sdwan_cleanup_edge_admin_password` | yes | | Edge local admin password (`aaa_password`) |
| `branch_sdwan_cleanup_baseline_group` | no | `branch_sdwan_baseline` | Config group the edges return to |
| `branch_sdwan_cleanup_service_profile_suffix` | no | `_lan` | Day-1 service profile name suffix |
| `branch_sdwan_cleanup_pseudo_commit_timer` | no | `300` | Baseline variable |
| `branch_sdwan_cleanup_ipv6_strict_control` | no | `false` | Baseline variable |
| `branch_sdwan_cleanup_deploy_retries` / `_delay` | no | `30` / `10` | Retry the deploy while the shared baseline group is still deploying another edge (Manager error GNGRP0017) |
| `branch_sdwan_cleanup_sync_retries` / `_delay` | no | `60` / `10` | Wait for In Sync |
