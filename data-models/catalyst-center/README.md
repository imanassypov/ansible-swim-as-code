# Catalyst Center Data Model

> **As-Built Documentation**
> **Authors:** Keith Baldwin — Solutions Engineer — Automation HyperSpecialist (kebaldwi@cisco.com)
> **Copyright © 2024–2026 Cisco Systems, Inc. All rights reserved.**

Declarative intent for every site managed through Cisco Catalyst Center — in
the lab, the campus BGP EVPN site (`Building P0`, Cat9kv fabric) and 50
hierarchy-only buildings (`Building P1`–`P50`, no devices) — plus the
software image catalog that keeps sites on a standard IOS-XE image.

The model is split into one self-contained YAML file per function, in the same
style as the [dc-evpn](../dc-evpn/README.md) Nexus as Code model. The
[campus-evpn](../../ansible/campus-evpn/README.md) and
[campus-swim](../../ansible/campus-swim/README.md) pipelines reassemble them at
run time with the shared `catc_common` loader. Campus EVPN Day-N templates live in
[`../campus-evpn/BGP_EVPN/<site>/`](../campus-evpn/README.md).

## Files

| File | Holds | Stage |
|---|---|---|
| [`site-hierarchy.yaml`](site-hierarchy.yaml) | Every site (full floor path) and its building address | 1.0, and the site list for all stages |
| [`network-settings.yaml`](network-settings.yaml) | DHCP, DNS, NTP, timezone, banner, SNMP/syslog/NetFlow receivers, AAA servers | 2.0 |
| [`device-credentials.yaml`](device-credentials.yaml) | CLI, SNMP v2c and NETCONF credential descriptions, usernames and port | 3.0, 4.0 |
| [`discovery.yaml`](discovery.yaml) | Device management IPs and discovery job options | 4.0, 5.0, 8.0 |
| [`network-profiles.yaml`](network-profiles.yaml) | Switching network profile and Day-N/Day-0 template bindings | 7.0, 9.0 |
| [`cli-templates.yaml`](cli-templates.yaml) | Where each site's Day-N CLI templates come from (local folder or git repo/branch/subfolder) and their template project | 6.0 |
| [`swim.yaml`](swim.yaml) | Image catalog and the images each site runs | campus-swim |

## Conventions

- **One root key.** Every file is rooted at `catalyst_center:`, so the files
  deep-merge into one model. Lists from different files are appended, so a
  section can also be split across extra files if it grows.
- **One site key.** Every per-site entry has `site:` set to the full floor path
  from `site-hierarchy.yaml`, e.g. `Global/PODS/POD 0/Building P0/Floor 1`. The
  path is split from the right into floor, building, area and parent, so it must
  end in `<area>/<building>/<floor>`.
- **Plain data.** No Jinja; values are read as-is.
- **No secrets.** Passwords, enable passwords, SNMP communities and AAA shared
  secrets live in the encrypted vaults under `ansible/campus-evpn/vaults/`,
  matched by credential description; see
  [Set up the vaults](../../README.md#set-up-the-vaults).

## How the pipeline assembles the model

`catc_common/tasks/load_settings.yml` runs at the start of every campus stage:

1. Reads every `*.yaml` in `catalyst_center_model_dir` (inventory variable) and
   deep-merges them.
2. Validates cross-references and fails with one message listing every problem:
   each `site:` exists in `site-hierarchy.yaml`, no section lists a site twice,
   every site path has area/building/floor, and every `swim.sites[].images` id
   exists in `swim.catalog`.
3. Rebuilds the master model the stages consume, one `project[]` entry per site
   (`HierarchyParent/Area/Bldg/Floor`, `network_settings`, `device_credentials`,
   `device_list`, `discovery`, `network_profile`, `cli_templates`, `swim`) plus
   `swim_catalog`.
4. Keeps only the sites in `settings_sites` (full floor paths). Stages 1.0–9.0
   use `Global/PODS/POD 0/Building P0/Floor 1`; the campus-swim pipeline leaves
   it empty and covers every site. To build the hierarchy for every site,
   including `Building P1`–`P50`, run stage 1.0 with `-e '{"settings_sites": []}'`.
   Only stage 1.0 should run that way, because the other buildings have no settings or devices.

Print the assembled model without touching Catalyst Center:

```bash
cd ~/ansible-swim-as-code/ansible
ansible-playbook campus-evpn/playbooks/render_data_model.yml
ansible-playbook campus-evpn/playbooks/render_data_model.yml -e '{"settings_sites": []}'   # every site
```

## Field reference

### `site-hierarchy.yaml` → `sites[]`

| Field | Description |
|---|---|
| `site` | Full floor path, e.g. `Global/PODS/POD 0/Building P0/Floor 1`. Parent = everything before the last three segments |
| `address` | Building street address used for geolocation |

### `network-settings.yaml` → `network_settings[]`

| Field | Description |
|---|---|
| `dhcp_server` | List of DHCP server IPs |
| `dns_server` | `domain_name`, `primary_ip_address`, `secondary_ip_address` (or `null`) |
| `ntp_server` | List of NTP server IPs |
| `timezone` | IANA timezone, e.g. `America/Los_Angeles` |
| `message_of_the_day` | `banner_message`, `retain_existing_banner` |
| `snmp_server` / `syslog_server` | `configure_dnac_ip`, `ip_addresses` |
| `netflow_server` | `configure_dnac_ip`, `ip_address`, `port` |
| `network_aaa` | Device-management AAA, or `null` to leave unset |
| `client_and_endpoint_aaa` | `server_type` (`ISE`/`AAA`), `primary_server_address`, `pan_address`, `protocol`, `secondary_server_address`. The shared secret comes from the vault |

A `null` value leaves that setting untouched in Catalyst Center.

### `device-credentials.yaml` → `device_credentials[]`

| Field | Description |
|---|---|
| `cli_credential` | `description`, `username` (`net-admin` at every site). Password and enable password come from the vault |
| `snmp_v2c_read` / `snmp_v2c_write` | `description`. Communities come from the vault |
| `netconf_credential` | `description`, `netconf_port` |

Credentials are global objects in Catalyst Center and are matched by
`description`, so a description used at several sites must carry the same
username everywhere.

### `discovery.yaml` → `discovery[]`

| Field | Description |
|---|---|
| `devices` | Management IPs discovered (4.0), assigned to the site (5.0) and provisioned (8.0). The lab uses the out-of-band GigabitEthernet0/0 addresses in `Mgmt-vrf` (`198.18.1.101`–`.106`), not the in-band Loopback0 addresses. Each entry is a plain IP or `{ip, hostname, role}` |
| `devices[].role` | Catalyst Center device role assigned by stage 5.0: `ACCESS`, `DISTRIBUTION`, `CORE`, `BORDER ROUTER` or `UNKNOWN`. Lab: spines `DISTRIBUTION`, leafs `ACCESS`, borders `BORDER ROUTER`. SWIM catalog images can target a role with `device_role` |
| `devices[].hostname` | Informational |
| `enabled` | `false` skips discovery for the site (default `true`) |
| `discovery_type`, `protocol_order`, `retry`, `timeout` | Discovery job options (defaults: `MULTI RANGE`, `ssh`) |
| `preferred_mgmt_ip_method` | `None` (default: keep the discovered OOB address) or `UseLoopBack` |
| `enable_netconf`, `netconf_port` | Enable NETCONF on discovered devices |

### `network-profiles.yaml` → `network_profiles[]`

| Field | Description |
|---|---|
| `profile_name` | Switching network profile created and assigned to the site |
| `day_n_templates[]` | `template`, `tag`, `project` (Catalyst Center template project), `targets` (device IPs), `deploy` (stage 9.0 pushes it when `true`) |
| `day0_templates[]` | Same fields, bound as PnP onboarding templates. Leave `[]` when unused |

### `cli-templates.yaml` → `cli_templates[]`

| Field | Description |
|---|---|
| `project` | Catalyst Center template project the templates are synced into; matches `project` in the site's `day_n_templates` |
| `source` | `local` or `git` |
| `local_dir` | `source: local`: folder with the `.j2` member templates and `.yml` composites, relative to the repository root (e.g. `data-models/campus-evpn/BGP_EVPN/Building P0`) |
| `git.repo`, `git.branch`, `git.subfolder` | `source: git`: GitHub repository URL, branch (default `main`) and folder to scan. A private repository needs `git_token` in `ansible/campus-evpn/vaults/github.yml` |

Stage 6.0 syncs one site per run; with several entries pick one with
`-e cli_templates_site=<full floor path>`.

### `swim.yaml` → `swim`

| Field | Description |
|---|---|
| `catalog.import_source` | `remote` (HTTP from `image_base_url`) or `CCO` |
| `catalog.image_base_url` | HTTP server hosting the `.bin` files: the script server's nginx, `http://198.18.128.50:8080` (see [IOS-XE image server](../../ansible/0.0-stage-script-server/README.md#ios-xe-image-server)) |
| `catalog.images[]` | `id`, `image_file`, `image_version`, `rollback_image_file`, `rollback_image_version`, `device_role`, `device_image_family_name` (SWIM tagging name), `device_family_name` / `device_series_name` (inventory selection), `activate_lower_image_version`, `device_upgrade_mode`, `distribute_if_needed` |
| `sites[]` | `site`, `enabled`, `images` (catalog ids) |

The image is tagged golden at the site's building and activated on the devices
of its floor. See [campus-swim](../../ansible/campus-swim/README.md).

## Adding a site

1. Add the floor path and address to `site-hierarchy.yaml`.
2. Add an entry with the same `site:` to each functional file the site needs
   (network settings, credentials, discovery, network profile, CLI templates, swim). A missing
   section simply means that stage has nothing to do for the site.
3. For a campus EVPN site, add its templates under
   `../campus-evpn/BGP_EVPN/<building>/`, a `cli-templates.yaml` entry pointing
   at them, and the floor path to `settings_sites` in
   `ansible/campus-evpn/inventories/lab/hosts.yml`.
4. Check the result with `render_data_model.yml`.
