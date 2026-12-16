branch_sdwan_day1
=================

Applies day-1 to the branch SD-WAN edges through SD-WAN Manager config groups,
with the cisco.catalystwan collection: one config group per edge made of the
frozen baseline's shared profiles plus the shared branch LAN service profile.
The headend continues to use its dedicated service profile.

```text
main.yml  →  read the WAN edges, require each target edge onboarded and the
               baseline config group (branch_sdwan_baseline), create or reuse
               branch_sdwan_lan once when branch edges are selected
edge.yml  →  per edge:
               1 create the headend config group with its dedicated service profile
                 (cisco.catalystwan.config_groups; headend only)
               2 share baseline profiles, replace the branch service profile
                 with branch_sdwan_lan, release the edge from other groups and
                 reconcile its private CLI add-on
               (local module catalystwan_config_group)
             3 associate, set the variables, deploy
               (cisco.catalystwan.config_group_deployment)
             4 wait until the edge is In Sync
```

The headend service profile (`templates/service_profile.yml.j2`) has one VPN
per `service_vpns` entry:

- an edge with `uplinks` (headend) gets a dot1q subinterface per uplink
  (`<interface>.<dot1q>`) and a static default route via every uplink peer;
- an edge with `lan_interfaces` (branch) gets one LAN interface per VRF in
  `templates/shared_branch_service_profile.yml.j2`. The shared profile is
  named `branch_sdwan_lan`; each VPN's interface name, IP and subnet are
  populated from that edge's data-model values at deployment time through
  `vpn_<id>_if_0`, `vpn_<id>_if_0_static_ipaddr` and
  `vpn_<id>_if_0_static_subnet`.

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
| `branch_sdwan_day1_shared_service_profile_name` | no | `branch_sdwan_lan` | Shared branch LAN service profile; created if absent and reused by name |
| `branch_sdwan_day1_shared_profile_types` | no | system, transport, cli, policy-object | Baseline profile types shared into each group |
| `branch_sdwan_day1_cdp_enabled` | no | `false` | Enable CDP on modeled physical LAN/core-facing interfaces, mapped from `cdp.enabled` |
| `branch_sdwan_day1_pseudo_commit_timer` | no | `300` | Baseline variable |
| `branch_sdwan_day1_ipv6_strict_control` | no | `false` | Baseline variable |
| `branch_sdwan_day1_sync_retries` / `_delay` | no | `60` / `10` | Wait for In Sync |

An existing config group is reused, not rebuilt. Re-runs update its private
`<config_group>_cli` profile with the baseline CLI plus the current CDP setting,
then re-deploy the variables. The shared baseline CLI is never edited. WAN and
management interfaces are not included. Branch config groups attach the same
shared LAN profile; obsolete per-edge LAN profiles are removed only when no
config group references them. Cleanup removes per-edge config groups and their
private CLI profiles, but retains the shared `branch_sdwan_lan` profile.
Existing shared profiles are reused by name without content reconciliation, so
verify the profile in Manager if it was edited manually.
