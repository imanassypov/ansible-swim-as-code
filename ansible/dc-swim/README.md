# DC SWIM — Nexus Dashboard Software Image Management

**Playbook:** [`playbooks/swim.yml`](playbooks/swim.yml)  
**Role:** [`roles/nd_swim_upgrade/`](roles/nd_swim_upgrade/README.md)  
**Data model:** [`data-models/nexus-dashboard/swim.yaml`](../../data-models/nexus-dashboard/swim.yaml)  
**Safety:** **Disruptive by default — a plain run starts the upgrade and reloads
the switches.** Run `--tags setup` to stop after staging.

Upgrades the NX-OS image on a Nexus Dashboard fabric through the unified ND REST
API (ND 4.1+). It is the data-center half of this repository's
software-image-as-code workflow; [campus-swim](../campus-swim/README.md) is the
Catalyst Center half.

## Origin and local changes

The `nd_swim_upgrade` role is adopted from
[rjohnston6/ansible-nd-swim](https://github.com/rjohnston6/ansible-nd-swim), via
the [imanassypov/ansible-nd-swim](https://github.com/imanassypov/ansible-nd-swim)
fork, under the Cisco Sample Code License 1.1; the license is kept with the role in
[roles/nd_swim_upgrade/LICENSE](roles/nd_swim_upgrade/LICENSE). Local changes:

- `tasks/main.yml`: each `include_tasks` carries `apply: tags`, so tag-filtered
  runs such as `--tags setup` also run the untagged tasks inside each phase.
- Password login, the same authentication as dc-evpn: `tasks/login.yml` logs in
  with `nd_username` / `nd_password` (or keeps the upstream `nd_api_key`) and logs
  in again once the token is older than `nd_swim_upgrade_token_refresh_after`
  (900 s; ND tokens expire after 1200 s). Every `uri` call sends
  `nd_swim_upgrade_headers` (`vars/main.yml`) instead of fixed API-key headers.
- Long polls (staging, pre-report, upgrade) go through `tasks/poll_summary.yml` /
  `poll_summary_chunk.yml`, which poll in chunks and refresh the login between
  them so a multi-hour upgrade outlives the token.
- Before staging or an isolated `start_upgrade`, the role validates current
  fabric and upgrade-group membership and requests bootflash discovery for
  each selected switch. This uses the same discovery endpoint as Cisco's
  `cisco.dcnm.dcnm_bootflash` query, with explicit response checks.

## Pipeline layout

Run it from `ansible/dc-swim/`.

| Path | Purpose |
|---|---|
| `ansible.cfg` | Selects this inventory and `roles/` |
| `inventories/lab/hosts.yml` | Host `nd` (runs locally, calls the ND API): `nd_host`, `nd_validate_certs`, data model and serial file paths, `dc_swim_fabric` |
| `playbooks/swim.yml` | Validates `swim.yaml`, resolves switch serials, maps everything onto the role's `nd_*` variables, runs the role |
| `roles/nd_swim_upgrade/` | The six upgrade phases ([role README](roles/nd_swim_upgrade/README.md)) |

## Standalone pre/post collection

[`playbooks/pre-post-swim-check.yaml`](playbooks/pre-post-swim-check.yaml) is
independent of `swim.yml`. Using `cisco.dcnm.dcnm_rest` and ND's `exec_freeform`,
it collects `show version`, `show interface brief`, `show cdp neighbors` and
`show ip route vrf all`. It resolves switch names and serials through current
ND inventory, with no direct device SSH or serial-discovery playbook dependency.
It cannot stage or start an upgrade.

From this pipeline folder:

```bash
RUN_ID=$(date -u +%Y%m%dT%H%M%SZ)
ansible-playbook playbooks/pre-post-swim-check.yaml \
  -e "swim_evidence_phase=pre swim_evidence_run_id=$RUN_ID"
# Run the desired SWIM command separately in its approved maintenance window.
ansible-playbook playbooks/pre-post-swim-check.yaml \
  -e "swim_evidence_phase=post swim_evidence_run_id=$RUN_ID"
```

Each phase reads the current model and applies `dc_swim_fabric` independently,
resolving the selected switches through current ND inventory. Use the same
selection for pre, SWIM and post when you want the same scope. Changed selections
appear as unmatched observations, not a replay of saved targets. Post requires
the original controller and run ID. Pre cannot overwrite a baseline; omitting
its run ID allocates and prints one.

The four artifacts (`swim-pre.json`, `swim-post.json`, side-by-side `report.html` and `report.md`)
live under `<repository>/swim-evidence/dc-swim/<run-id>/`. Errors remain visible and do not
certify device health. Set `swim_evidence_mode=stage` on pre for an explicit
post `not_run`; otherwise post is `pending` until invoked.
Optional controls: `swim_evidence_root`, `swim_evidence_post_delay` (30 seconds),
and caller-supplied `swim_evidence_pipeline_status` (otherwise `unknown`).
Standalone checks keep files on the script server and do not publish or serve them.
Artifacts contain operational topology and inventory, not authentication
responses or credentials; protect copies.

The [GitOps runner](../../gitops/swim-dc.sh) invokes these checks around
SWIM automatically, including post after SWIM failure, then publishes finalized
evidence to GitHub. See the
[Workflows guide](../../data-models/workflows/README.md#gitops-evidence-orchestration)
for local report access.

## Data read

[`data-models/nexus-dashboard/swim.yaml`](../../data-models/nexus-dashboard/swim.yaml)
→ `nexus_dashboard.swim`:

| Field | Purpose |
|---|---|
| `remote_storage` | SCP server ND pulls the image from: `name`, `hostname`, `path`, `username`, `type`, `ignore_host_key_validation`, `description`. The lab uses the script server, `198.18.128.50:/var/www/nxos-images/` as `dcloud` |
| `catalog.images[]` | `id` and `image_file` (the NX-OS `.bin` in `remote_storage.path`) |
| `fabrics[].fabric` | ND fabric name, e.g. `TECOPS-DC1` |
| `fabrics[].enabled` | Only enabled fabrics can be selected |
| `fabrics[].image` | Catalog id to install |
| `fabrics[].upgrade_group` | `name`, `execution` (`parallel`/`sequential`), `contingency` (`pause`/`continue`), `analysis`, `report_selection` (`noReport`/`basic`/`advanced`), `maintenance`, `disruptive` |
| `fabrics[].switches` | Switch **names** from `ansible/dc-evpn/inventory/group_vars/all/dc_switches.yml` |

ND identifies switches by serial number. The playbook resolves the names through
`ansible/dc-evpn/inventory/group_vars/all/dc_device_serials.yml`, so no serials
are kept in the data model. The first play of `swim.yml` is dc-evpn's
[serial discovery](../dc-evpn/README.md#serial-discovery-in-every-stage-that-needs-serials):
it skips the SSH reads when that file and the switch model already hold every
serial, and otherwise (for example after a lab restart) reads them from the
switches with the dc-evpn vault's `dc_switch_username` / `dc_switch_password`.
`-e dc_rediscover=true` forces a fresh read.

One fabric is upgraded per run. With several fabrics enabled, pick one with
`-e dc_swim_fabric=<name>`.

## Phases

| Phase | Tags | Effect |
|---|---|---|
| 1 Configure remote storage | `remote_storage`, `setup` | Creates the SCP remote storage entry in ND if missing |
| 2 Upload image | `image_upload`, `setup` | ND copies the NX-OS image from remote storage, unless already present |
| 3 Upgrade group | `upgrade_group`, `setup` | Creates or updates the upgrade group with the switch serials |
| Bootflash refresh | `stage_upgrade`, `setup`, `start_upgrade` | Checks target identity and requests bootflash discovery before stage or start |
| 4 Stage | `stage_upgrade`, `setup` | Stages and validates the upgrade; pre-upgrade report when `report_selection` is not `noReport` |
| 5 Start upgrade | `start_upgrade` | Runs the upgrade and polls until `success`/`failed` — **reloads the switches** |
| 6 Post-upgrade analysis | `post_upgrade_analysis` | Post-upgrade report and pre/post comparison (only with reporting enabled) |

## Prerequisites

- dc-evpn has built the fabric. The switch serials are read automatically when
  `dc_device_serials.yml` is missing or incomplete (the switches must then be
  reachable over SSH from the script server).
- The dc-evpn vault (`ansible/dc-evpn/inventory/group_vars/all/vault.yml`) holds
  `dc_nd_username` / `dc_nd_password`, the same Nexus Dashboard login dc-evpn uses
  (the role logs in and refreshes its 20-minute token itself), and
  `dc_swim_scp_password` (the script server `dcloud` password ND uses for SCP);
  see [Set up the vaults](../../README.md#set-up-the-vaults) and
  [vault.yml.example](../dc-evpn/inventory/group_vars/all/vault.yml.example).
- The NX-OS image is in `/var/www/nxos-images/` on the script server (created by
  the bootstrap's `image_server` tag) and its name matches `image_file`:

  ```bash
  scp nxos64-cs.10.4.8.M.bin dcloud@198.18.128.50:/var/www/nxos-images/
  ```

- Nexus Dashboard can reach the script server over SSH (port 22) with password
  authentication for `dcloud`.

## Running it

From `ansible/dc-swim/` with the virtual environment active:

```bash
# Storage, image, upgrade group and staging — no reload
ansible-playbook playbooks/swim.yml --tags setup

# Full upgrade — RELOADS the switches
ansible-playbook playbooks/swim.yml

# Only start the upgrade of an already staged group
ansible-playbook playbooks/swim.yml --tags start_upgrade

# A specific fabric when several are enabled
ansible-playbook playbooks/swim.yml -e dc_swim_fabric=TECOPS-DC1
```

Every run first prints the plan (fabric, image, upgrade group, switch=serial
pairs). The role's knobs (`nd_swim_upgrade_debug`, API timeouts, polling) are
described in the [role README](roles/nd_swim_upgrade/README.md).

Bootflash discovery is a Nexus Dashboard state refresh, not a switch reload.
The role requires a successful discovery response and bootflash information
for every selected serial; a failure stops before staging or activation. The
API does not expose a freshness timestamp or completion token, so a successful
response does not prove that cached space was the cause of an earlier failure
or that the next staging attempt will pass. The refresh also does not replace
ND's own space validation.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `UNREACHABLE` rows, `Require a serial for every declared device` fails | Serial discovery could not log in to a switch or core | Check reachability of 198.18.1.x and the switch login in the dc-evpn vault |
| `dc_switch_username / dc_switch_password are not set` | Discovery had to run, but no dc-evpn vault | Create the dc-evpn vault (see the repository README) |
| `dc_device_serials.yml is missing after serial discovery` | `dc_swim_serials_file` points elsewhere | Point it at `ansible/dc-evpn/inventory/group_vars/all/dc_device_serials.yml` |
| `no serial for <switch>` | Name in `swim.yaml` is not in `dc_switches.yml` | Fix the name in `swim.yaml` |
| `image id ... is not in catalog.images` | `fabrics[].image` typo | Use an id from `catalog.images` |
| `N fabrics are enabled` | More than one enabled fabric | Add `-e dc_swim_fabric=<name>` |
| Remote storage or upload fails | Wrong SCP path/credentials, or ND cannot reach the script server | Check `remote_storage`, `dc_swim_scp_password`, and SSH from ND to `198.18.128.50` |
| `Nexus Dashboard login failed` or 401/403 from ND | Wrong `dc_nd_username` / `dc_nd_password` | Fix the login in the dc-evpn vault (`ansible-vault edit`) |
