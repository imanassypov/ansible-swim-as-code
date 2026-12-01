branch_sdwan_day1
=================

Applies day-1 to the branch SD-WAN edges through SD-WAN Manager config groups,
with the cisco.catalystwan collection: one config group per edge made of the
frozen baseline's shared profiles plus a service profile built from the data
model.

```text
main.yml  →  read the WAN edges, require each target edge onboarded and the
             baseline config group (branch_sdwan_baseline)
edge.yml  →  per edge:
             1 create config group edge.config_group with its service profile
               (cisco.catalystwan.config_groups; skipped if it exists)
             2 share the baseline profiles, release the edge from other groups
               and reconcile its private CLI add-on
               (local module catalystwan_config_group)
             3 associate, set the variables, deploy
               (cisco.catalystwan.config_group_deployment)
             4 wait until the edge is In Sync
```

The service profile (`templates/service_profile.yml.j2`) has one LAN VPN per
`service_vpns` entry:

- an edge with `uplinks` (headend) gets a dot1q subinterface per uplink
  (`<interface>.<dot1q>`) and a static default route via every uplink peer;
- an edge with `lan_interfaces` (branch) gets one LAN interface per VRF.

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
| `branch_sdwan_day1_manager_credentials` | yes | | cisco.catalystwan `manager_credentials` (url, port, username, password) |
| `branch_sdwan_day1_edges` | yes | | `edges[]` entries (`edges/*.yaml`) to configure |
| `branch_sdwan_day1_service_vpns` | yes | | `service_vpns` (`service-vpns.yaml`) |
| `branch_sdwan_day1_mgmt_prefix_length` | yes | | `management.prefix_length` (`fabric.yaml`) |
| `branch_sdwan_day1_edge_admin_password` | yes | | Edge local admin password (`aaa_password`) |
| `branch_sdwan_day1_baseline_group` | no | `branch_sdwan_baseline` | Config group with the baseline profiles |
| `branch_sdwan_day1_shared_profile_types` | no | system, transport, cli, policy-object | Baseline profile types shared into each group |
| `branch_sdwan_day1_cdp_enabled` | no | `false` | Enable CDP on modeled physical LAN/core-facing interfaces, mapped from `cdp.enabled` |
| `branch_sdwan_day1_pseudo_commit_timer` | no | `300` | Baseline variable |
| `branch_sdwan_day1_ipv6_strict_control` | no | `false` | Baseline variable |
| `branch_sdwan_day1_sync_retries` / `_delay` | no | `60` / `10` | Wait for In Sync |

An existing config group is reused, not rebuilt. Re-runs update its private
`<config_group>_cli` profile with the baseline CLI plus the current CDP setting,
then re-deploy the variables. The shared baseline CLI is never edited. WAN and
management interfaces are not included. Cleanup removes the private CLI profile.
