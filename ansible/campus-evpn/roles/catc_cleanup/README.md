catc_cleanup
============

Undoes campus-evpn stages 1.0–9.0: returns Catalyst Center to its day-0 state
for the sites in `catc_cleanup_sites` by deleting what the pipeline created
from the data model, in reverse dependency order. Called by
[`playbooks/10_cleanup.yml`](../../playbooks/10_cleanup.yml), which maps the
data model onto the role inputs.

```text
main.yml      →  validate inputs, get a token, discover, report, apply
discover.yml  →  GETs only: read Catalyst Center and build catc_cleanup_plan —
                 objects that exist AND match the data model
report.yml    →  print the plan and anything the data model names but is kept
apply.yml     →  delete the plan, in this order:
  9.0  nothing (see "What is not undone")
  8.0  un-provision the devices            DELETE /dna/intent/api/v1/sda/provisionDevices/{id}?cleanUpConfig=
  7.0  unassign the profile from the sites DELETE /dna/intent/api/v1/networkProfilesForSites/{id}/siteAssignments/{siteId}
       delete the profile                  DELETE /dna/intent/api/v1/networkProfilesForSites/{id}
  6.0  delete the templates, composites    DELETE /dna/intent/api/v1/template-programmer/template/{id}
       first; then the empty project       DELETE /dna/intent/api/v1/template-programmer/project/{id}
  5.0/ remove the devices from inventory   cisco.dnac.inventory_workflow_manager state: deleted
  4.0  (drops site assignment and role)
  4.0  delete the discovery jobs           DELETE /dna/intent/api/v1/discovery/{id}
  3.0  delete the global credentials       cisco.dnac.global_credential_delete (as stage 3.0's NETCONF delete)
  2.0  reset site setting overrides        PUT /dna/intent/api/v1/sites/{id}/{dhcp|dns|ntp|banner|aaa|telemetry|timeZone}Settings
       to inherit (sites that are kept)    with the attribute set to null
  1.0  delete the sites, deepest first     site_hierarchy role, Phase C (cisco.catalystcenter areas/buildings/floors)
api_call.yml  →  one mutating REST call, then poll GET /dna/intent/api/v1/task/{taskId}
```

Why this order
--------------

Each object is removed before the objects it depends on:
provisioning records and profile assignments reference sites and devices;
the profile binds the composite template; a composite references its member
templates and a project can only go once it is empty; devices hold the site
assignment and were discovered with the credentials; discovery jobs reference
the credentials; a site cannot be deleted while devices or profiles are
assigned to it, and a parent only once its children are gone.

Choice of module or API per step:

- **Sites** reuse the `site_hierarchy` role's delete path (Phase C of stage 1.0)
  with a deletion list built here, so a site is deleted exactly as
  `01_site_hierarchy.yml -e state=deleted` would — but only the sites that are safe
  to delete (below).
- **Credentials** use `cisco.dnac.global_credential_delete` by ID, the same
  call stage 3.0 uses for NETCONF. `device_credential_workflow_manager` is not
  used: its delete path needs the stage-3.0 payload, which carries the vault
  secrets.
- **Devices** use `inventory_workflow_manager` (`state: deleted`), which on
  Catalyst Center ≥ 2.3.7.9 deletes each device by IP with or without
  configuration cleanup and is a no-op for IPs not in the inventory.
- **Provisioning, profiles, templates, discovery, network settings** use
  `ansible.builtin.uri` against the documented REST endpoints (the same family
  stages 2.0, 8.0 and 9.0 use). The workflow-manager modules either act on
  everything a name matches (`network_profile_switching_workflow_manager`
  unassigns every site, `template_workflow_manager` deletes a project with all
  its templates) or require creation-only parameters
  (`discovery_workflow_manager`), so the role deletes by the IDs it discovered.
  `sda_provision_devices` is not used because it defaults to
  `cleanUpConfig: true`.

Scoping: what is never deleted
------------------------------

The plan holds only objects that both exist and match the data model, for the
inventory's `settings_sites`:

| Object | Owned by the pipeline when | Kept when |
|---|---|---|
| Site | a prefix (below `Global`) of a `settings_sites` floor path | it has a child site outside the data model, a device that stays (outside the data model, or `devices` skipped), it is in `catc_cleanup_keep_sites`, or it is an ancestor of a kept site. `Global` is never touched |
| Site setting override | `network-settings.yaml` sets that key for the site | the site is deleted (the settings go with it) |
| Device | its management IP is in `discovery.yaml` | — |
| Provisioning record | it belongs to one of those devices | — |
| Discovery job | its name is the `discovery.yaml` `discovery_name` (default: the site path) | — |
| Credential | same type and description (and CLI username) as `device-credentials.yaml` | it is assigned at `Global` |
| Network profile | its name is in `network-profiles.yaml` | it is still assigned to a site outside the data model (only our site assignments are removed) |
| Template | it is in the `cli-templates.yaml` project and either its name comes from the local source folder / `network-profiles.yaml`, or a version description matches stage 6.0's (`catc_cleanup_template_signature`) | — |
| Template project | named in `cli-templates.yaml` and deletable | any template in it is not the pipeline's |

System projects, default and Global settings, other sites, other profiles and
credentials not named in the model are never read for deletion.

Idempotence
-----------

`apply.yml` only acts on the plan, and the plan only lists objects that still
exist, so a re-run at day-0 changes nothing. A half-finished run can be
re-run.

What is not undone
------------------

- **9.0 deployments**: a template push is CLI on the device; Catalyst Center
  has no "undeploy". The deployment history goes with the templates and
  devices; the running configuration stays on the switches.
- **Device configuration from 8.0**: with the default
  `catc_cleanup_device_config: true` Catalyst Center also removes the
  configuration it put on the devices: un-provision with `cleanUpConfig`, and
  inventory delete with `clean_config` (its delete-with-configuration-cleanup
  API, which a provisioned device requires). `false` removes only the Catalyst
  Center objects and leaves the switches' configuration alone.
- **Objects the data model no longer names** (renamed credentials, an old
  discovery job under another name): the role only knows the current model.

Role Variables
--------------

| Variable | Default | Description |
|---|---|---|
| `catc_cleanup_sites` | `[]` | Floor paths to clean (required) |
| `catc_cleanup_device_ips` | `[]` | Device management IPs |
| `catc_cleanup_discovery_names` | `[]` | Discovery job names |
| `catc_cleanup_credentials` | `[]` | `{type, description, username}`; type is the `/v2/global-credential` key (`cliCredential`, `snmpV2cRead`, `snmpV2cWrite`, `netconfCredential`) |
| `catc_cleanup_profiles` | `[]` | Switching network profile names |
| `catc_cleanup_template_projects` | `[]` | `{project, templates: [names]}` |
| `catc_cleanup_network_settings` | `[]` | `{site, keys: [network-settings.yaml keys]}` |
| `catc_cleanup_deployments` | `[]` | `{template, project, targets}`, reported only |
| `catc_cleanup_plan_only` | `false` | Read and report only |
| `catc_cleanup_skip` | `[]` | Steps to leave alone: `provisioning`, `profiles`, `templates`, `devices`, `discovery`, `credentials`, `network_settings`, `sites` |
| `catc_cleanup_keep_sites` | `[]` | Site paths never deleted (with their ancestors) |
| `catc_cleanup_device_config` | `true` | Also clean the configuration Catalyst Center put on the devices (un-provision `cleanUpConfig`, inventory delete `clean_config`) |
| `catc_cleanup_template_signature` | `^(Composite t\|T)emplate synced from ` | Stage 6.0 template version description |
| `catc_cleanup_task_retries` / `_delay` | `36` / `5` | Task polling |

Connection: `catc_host`, `catc_port`, `catc_verify`, `catc_username`,
`catc_password` (vault). The calling play sets `module_defaults` for
`cisco.catalystcenter.areas/buildings/floors`,
`cisco.dnac.inventory_workflow_manager` and `cisco.dnac.global_credential_delete`.

Requirements
------------

cisco.catalystcenter 2.14.0 and cisco.dnac 6.46.0 (`ansible/requirements.yml`),
Catalyst Center 3.1.6 (the v1 site settings and `networkProfilesForSites` APIs
need 2.3.7.6 or later), and the `site_hierarchy` role.
