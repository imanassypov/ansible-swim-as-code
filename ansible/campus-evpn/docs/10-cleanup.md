# 10.0 — Cisco Catalyst Center: Cleanup to Day-0

> **Data model:** the functional YAML files in
> [`data-models/catalyst-center/`](../../../data-models/catalyst-center/README.md)
> (inventory variable `catalyst_center_model_dir`), assembled by `catc_common` and
> limited to the inventory's `settings_sites`, exactly as stages 1.0–9.0 read them.

> **Playbook:** `playbooks/10_cleanup.yml`  
> **Role:** [`catc_cleanup`](../roles/catc_cleanup/README.md) (reuses `site_hierarchy` for site deletion)  
> **Modules:** `cisco.catalystcenter.areas/buildings/floors`, `cisco.dnac.inventory_workflow_manager`, `cisco.dnac.global_credential_delete`, `ansible.builtin.uri`  
> **Configured CatC:** 3.1.6 | **Collections:** `cisco.catalystcenter 2.14.0`, `cisco.dnac 6.46.0`  
> **Authors:** Igor Manassypov — Systems Engineer (imanassy@cisco.com)  
> **Copyright © 2024–2026 Cisco Systems, Inc. All rights reserved.**

---

## Table of Contents

1. [Overview](#overview)
2. [Cleanup Order](#cleanup-order)
3. [Scoping — What Is Never Deleted](#scoping--what-is-never-deleted)
4. [Running the Playbook](#running-the-playbook)
5. [Options](#options)
6. [Expected Output](#expected-output)
7. [What Is Not Undone](#what-is-not-undone)
8. [Troubleshooting](#troubleshooting)

---

## Overview

**DESTRUCTIVE.** Stage 10.0 returns Catalyst Center to the state it was in
before stages 1.0–9.0 ran: it deletes the sites, devices, discovery jobs,
credentials, templates, network profile and provisioning records the pipeline
created from the data model, and resets the site settings it set. It refuses to
run without `-e campus_cleanup_confirm=CLEANUP_OK`.

The role first reads Catalyst Center (GETs only) and builds a plan of the
objects that **both exist and match the data model**; then it deletes that plan
in reverse dependency order. A plan-only run (`-e campus_cleanup_plan_only=true`)
prints the plan and stops — no confirmation needed. Because the plan only lists
objects that still exist, a re-run at day-0 reports no changes, and a
half-finished run can simply be re-run.

`00_site_deploy.yml` does not run this stage.

## Cleanup Order

| Step | Undoes | Action | Module / API |
|---|---|---|---|
| 1 | 9.0 Composite deployment | Nothing to delete: a template push is device CLI, Catalyst Center has no undeploy. Targets are reported | — |
| 2 | 8.0 Provision devices | Un-provision the pipeline's devices (`cleanUpConfig` follows `campus_cleanup_device_config`, default `true`) | `uri` → `DELETE /dna/intent/api/v1/sda/provisionDevices/{id}` |
| 3 | 7.0 Network profile | Unassign the profile from the pipeline's sites, then delete it | `uri` → `DELETE /dna/intent/api/v1/networkProfilesForSites/{id}/siteAssignments/{siteId}`, `DELETE …/networkProfilesForSites/{id}` |
| 4 | 6.0 Template GitOps | Delete the synced templates (composites first), then the project once empty | `uri` → `DELETE /dna/intent/api/v1/template-programmer/template/{id}`, `…/project/{id}` |
| 5 | 5.0 / 4.0 Assign + discover | Remove the devices from inventory (site assignment and role go with them) | `cisco.dnac.inventory_workflow_manager` `state: deleted` |
| 6 | 4.0 Discovery | Delete the discovery job | `uri` → `DELETE /dna/intent/api/v1/discovery/{id}` |
| 7 | 3.0 Credentials | Delete the CLI, SNMPv2c RO/RW and NETCONF global credentials | `cisco.dnac.global_credential_delete` (as stage 3.0) |
| 8 | 2.0 Network settings | Reset overrides to inherit — only on sites that are kept; a deleted site takes its settings with it | `uri` → `PUT /dna/intent/api/v1/sites/{id}/{…}Settings` with the attribute `null` |
| 9 | 1.0 Site hierarchy | Delete floors → buildings → areas, keeping `Global` | `site_hierarchy` role, Phase C (`cisco.catalystcenter.floors/buildings/areas` `state: absent`) |

Every `uri` change polls `GET /dna/intent/api/v1/task/{taskId}` and fails on a
task error. The [role README](../roles/catc_cleanup/README.md#why-this-order)
explains each module/API choice.

## Scoping — What Is Never Deleted

- Only the inventory's `settings_sites` are in scope; other sites in the model
  are ignored.
- A site is deleted only if every child site and every device left on it belong
  to the pipeline. A pre-existing area (for example `Global/PODS` holding other
  pods) is kept automatically, and its ancestors with it. `Global` is never
  deleted. Add more with `campus_cleanup_keep_sites`.
- Devices: only the management IPs in `discovery.yaml`.
- Credentials: only the type + description (+ CLI username) in
  `device-credentials.yaml`; a credential assigned at `Global` is kept.
- Network profile: only the name in `network-profiles.yaml`; if it is also
  assigned to a site outside the model it is only unassigned from ours.
- Templates: only in the `cli-templates.yaml` project, named by the local
  source folder / `network-profiles.yaml`, or carrying stage 6.0's version
  description (`Template synced from …`). The project is deleted only if
  nothing else is left in it. System projects are never touched.
- Global and default network settings are never changed.

## Running the Playbook

Run it from `~/ansible-swim-as-code/ansible/campus-evpn` on the script server. That
folder's `ansible.cfg` supplies the inventory and the `catc_common` role path; from
any other folder the run fails (see [Troubleshooting](#troubleshooting)).

```bash
cd ~/ansible-swim-as-code/ansible/campus-evpn

# Read-only: show what would be removed
ansible-playbook playbooks/10_cleanup.yml -e campus_cleanup_plan_only=true

# Remove it (Catalyst Center also removes the configuration it put on the switches)
ansible-playbook playbooks/10_cleanup.yml -e campus_cleanup_confirm=CLEANUP_OK

# Confirm day-0: the plan is empty
ansible-playbook playbooks/10_cleanup.yml -e campus_cleanup_plan_only=true
```

### Switches wiped, stopped or unreachable

With the default `campus_cleanup_device_config=true`, Catalyst Center must log in to
each switch to remove its configuration. If the switches were wiped or are down, the
un-provision step fails (for example `NCIM10000: Error while deleting device`).
There is nothing left to clean on a wiped switch, so remove only the Catalyst Center
objects:

```bash
# Preview
ansible-playbook playbooks/10_cleanup.yml -e campus_cleanup_device_config=false \
  -e campus_cleanup_plan_only=true

# Remove
ansible-playbook playbooks/10_cleanup.yml -e campus_cleanup_device_config=false \
  -e campus_cleanup_confirm=CLEANUP_OK
```

### Partial cleanup

```bash
# Keep the credentials (shared with another pipeline) and the site hierarchy
ansible-playbook playbooks/10_cleanup.yml -e campus_cleanup_confirm=CLEANUP_OK \
  -e campus_cleanup_skip=credentials,sites

# Keep one site in addition to the automatically kept ones
ansible-playbook playbooks/10_cleanup.yml -e campus_cleanup_confirm=CLEANUP_OK \
  -e '{"campus_cleanup_keep_sites": ["Global/PODS/POD 0"]}'
```

A failed or interrupted run can simply be re-run: the plan only lists objects that
still exist, so finished steps are skipped.

Rebuild afterwards with `ansible-playbook playbooks/00_site_deploy.yml`.

## Options

| Extra var | Default | Effect |
|---|---|---|
| `campus_cleanup_confirm` | — | Must be `CLEANUP_OK` to change anything |
| `campus_cleanup_plan_only` | `false` | Read and report only |
| `campus_cleanup_skip` | none | Comma list of steps to leave alone: `provisioning`, `profiles`, `templates`, `devices`, `discovery`, `credentials`, `network_settings`, `sites`. Sites holding devices that stay are kept, and their setting overrides are reset instead |
| `campus_cleanup_keep_sites` | none | Site paths (JSON list, or comma list) never deleted |
| `campus_cleanup_device_config` | `true` | Let Catalyst Center also remove the configuration it put on the devices (un-provision `cleanUpConfig`, inventory delete `clean_config`); `false` removes only Catalyst Center objects |

Examples: [Running the Playbook](#running-the-playbook).

## Expected Output

Plan-only run against the lab after stages 1.0–9.0 (abridged):

```text
TASK [catc_cleanup : Cleanup plan (reverse of stages 9.0 -> 1.0)]
  "Mode: PLAN ONLY - nothing will be changed | skipped steps: none | device config cleanup: False",
  "9.0 composite deployments: nothing to delete in Catalyst Center ... Targets still in inventory: 198.18.1.101, ...",
  "8.0 un-provision: none",
  "7.0 profile unassign: BGP-EVPN-Switching @ Global/PODS/POD 0/Building P0/Floor 1 | profile delete: BGP-EVPN-Switching",
  "6.0 templates: BGP-EVPN-BUILD.j2, DEFN-CLIENT-PORTS.j2, ... FUNC-VRF-LOOKUP.j2 | projects: Building P0",
  "5.0/4.0 devices removed from inventory (site assignment and role go with them): 198.18.1.101, 198.18.1.102, 198.18.1.103, 198.18.1.104",
  "4.0 discovery jobs: Building P0 OOB",
  "3.0 credentials: cliCredential CLI-net-admin, netconfCredential NETCONF-netadmin, snmpV2cRead RO, snmpV2cWrite RW",
  "2.0 site setting overrides reset to inherit: none | removed with their site: banner, dhcp, dns, ntp, snmpTraps, syslogs, applicationVisibility, timeZone",
  "1.0 sites (deepest first): Global/PODS/POD 0/Building P0/Floor 1, Global/PODS/POD 0/Building P0, Global/PODS/POD 0, Global/PODS"

PLAY RECAP
catalyst_center : ok=40 changed=0 unreachable=0 failed=0 skipped=2
```

At day-0 every line reads `none` and an apply run reports `changed=0`.

## What Is Not Undone

- Catalyst Center clears the configuration it manages on the switches when it
  un-provisions and deletes them (`campus_cleanup_device_config`, default
  `true`). Template deployments (9.0 CLI pushes) are not tracked as removable
  config, so whatever its configuration cleanup does not cover stays on the
  switches.
- Objects the current data model no longer names (an old discovery job under a
  different name, a renamed credential) are not found; delete them by hand.
- Stage 3.0 matches an existing NETCONF credential by port and renames it; if
  one existed before the pipeline, cleanup deletes it as the pipeline's.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `10_cleanup.yml deletes the sites ...` assertion | Add `-e campus_cleanup_confirm=CLEANUP_OK`, or use `-e campus_cleanup_plan_only=true` |
| `the role 'catc_common' was not found`, `No inventory was parsed` | Run from `ansible/campus-evpn/`, not from `ansible/` or the repository root |
| `un-provision <ip> ... failed: NCIM10000: Error while deleting device` | Usually the switch is wiped, stopped or unreachable, so Catalyst Center cannot remove its configuration. Re-run with `-e campus_cleanup_device_config=false`. If it still fails, read the task in Catalyst Center (Activities → Tasks) |
| `catc_cleanup_skip may only contain ...` | Typo in `campus_cleanup_skip` |
| A site is listed under **Sites kept** | It has a child site or devices outside the model (shown in the same message), or a step was skipped; remove them or accept the site stays |
| A task fails with a Catalyst Center `failureReason` | Read the reason (for example a template still in use); fix it and re-run — finished steps are skipped |
| HTTP 502 on the first GETs | Catalyst Center services are still starting; wait and re-run |
