# Campus SWIM — Software Image Management

**Playbook:** [`playbooks/swim.yml`](playbooks/swim.yml)  
**Role:** [`roles/swim/`](roles/swim/)  
**Safety:** **Disruptive by default — a plain run reloads the switches.** Opt out
with `-e swim_activate=false` to stage the image without reloading.

## Pipeline layout

A self-contained pipeline, separate from the campus build in
[campus-evpn](../campus-evpn/README.md). Run it from `ansible/campus-swim/`.

| Path | Purpose |
|---|---|
| `ansible.cfg` | Selects this inventory; `roles_path` adds `../campus-evpn/roles` for the shared `catc_common` data model loader |
| `inventories/lab/hosts.yml` | Catalyst Center connection, `catalyst_center_model_dir`, `settings_sites: []` (every site) |
| `playbooks/swim.yml` | Entry point |
| `roles/swim/` | The four SWIM phases |

Catalyst Center API credentials come from the shared vault
`../campus-evpn/group_vars/all/vault.yml`; see
[Set up the vaults](../../README.md#set-up-the-vaults).

## Standalone pre/post collection

[`playbooks/pre-post-swim-check.yaml`](playbooks/pre-post-swim-check.yaml) runs
independently of `swim.yml`. It loads its own model and vault, then uses official
`cisco.catalystcenter` Command Runner modules to collect `show version`,
`show ip interface brief`, `show cdp neighbors` and `show ip route vrf *`.
It never imports, distributes or activates an image, and never SSHes to a switch.

From this pipeline folder:

```bash
RUN_ID=$(date -u +%Y%m%dT%H%M%SZ)
ansible-playbook playbooks/pre-post-swim-check.yaml \
  -e "swim_evidence_phase=pre swim_evidence_run_id=$RUN_ID"
# Run the desired SWIM command separately in its approved maintenance window.
ansible-playbook playbooks/pre-post-swim-check.yaml \
  -e "swim_evidence_phase=post swim_evidence_run_id=$RUN_ID"
```

Each phase reads the current model and applies its `swim_images` /
`swim_device_role` filters independently. Use the same filters for pre, SWIM
and post when you want the same scope. There is no saved-target replay: changed
selections appear as unmatched observations in the report. Post requires the
original run ID and controller; pre refuses to overwrite an existing baseline.
Omitting the pre run ID allocates and prints one.

Artifacts are `swim-pre.json`, `swim-post.json`, side-by-side `report.html`
and GitHub-renderable `report.md` under `<repository>/swim-evidence/campus-swim/<run-id>/`.
Collection failures are retained and warned about, not treated as healthy.
For staging only, set `swim_evidence_mode=stage` on pre: post is explicitly
`not_run`. Otherwise post remains `pending` until invoked. Checks do not
determine upgrade success; a caller may supply `swim_evidence_pipeline_status`.
`swim_evidence_root` overrides the output root; `swim_evidence_post_delay`
defaults to 30 seconds. Standalone checks keep files on the script server and
do not publish or serve them. Outputs include topology, addresses and serials;
protect copies. Authentication responses and controller credentials are excluded.

The [GitOps runner](../../gitops/swim-campus.sh) invokes these checks around
SWIM automatically, including post after SWIM failure, then publishes finalized
evidence to GitHub. See the
[Workflows guide](../../data-models/workflows/README.md#gitops-evidence-orchestration)
for local report access.

## What it accomplishes

Lifts the campus fabric onto a declared IOS-XE image through Catalyst Center.
This is the campus half of the repository's software-image-as-code workflow:
the target image is data in `swim.yaml`, reviewed and versioned like any
other intent, and the pipeline converges the devices onto it.

The image is declared in [`data-models/catalyst-center/swim.yaml`](../../data-models/catalyst-center/swim.yaml),
one of the functional Catalyst Center data models. Images live once in
`swim.catalog`; each entry in `swim.sites` names the catalog ids that site wants. The command line only carries the safety gates and
the optional overrides in [Running it](#running-it).

## Data read

[`swim.yaml`](../../data-models/catalyst-center/swim.yaml) → `catalyst_center.swim.catalog` — the images, declared once:

| Field | Purpose |
| --- | --- |
| `import_source` | `remote` — Catalyst Center pulls the `.bin` over HTTP from `image_base_url`. `CCO` (download from cisco.com) is also supported, but needs Cisco.com credentials and only accepts images Cisco currently suggests — see the box below |
| `image_base_url` | Where the `.bin` files are served: the script server's nginx, `http://198.18.128.50:8080`. Used only when `import_source` is `remote` |
| `images[].id` | The name a site refers to, e.g. `cat9kv-26.02.01` |
| `images[].image_file` | Image filename, matching the `.bin` served at `image_base_url` |
| `images[].image_version` | Recorded in evidence; not sent to the API |
| `images[].rollback_image_file` | Recovery target, imported up front alongside the upgrade |
| `images[].device_role` | `ALL`, or `ACCESS` / `DISTRIBUTION` / `CORE` / `BORDER ROUTER`, or a list of them (`[DISTRIBUTION, ACCESS]`): each role becomes its own tag, distribution and activation. Images at one site must not share a role. Roles are assigned per device by campus-evpn stage 5.0 from `discovery.yaml` (`devices[].role`); lab: spines `DISTRIBUTION`, leafs `ACCESS`, borders `BORDER ROUTER` |
| `images[].device_image_family_name` | **SWIM identifier** for tagging, e.g. `Cisco Catalyst 9000 UADP 8 Port Virtual Switch` (lab) |
| `images[].device_family_name` | **Inventory family** for distribute/activate, e.g. `Switches and Hubs` |
| `images[].device_series_name` | **Inventory series**, e.g. `Cisco Catalyst 9000 Series Virtual Switches` |
| `images[].activate_lower_image_version` | `false` blocks accidental downgrades |
| `images[].device_upgrade_mode` | `install` — the IOS-XE three-step sequence |
| `images[].distribute_if_needed` | Fallback distribution during activation |

`swim.yaml` → `catalyst_center.swim.sites[]` — which sites want which images:

| Field | Purpose |
| --- | --- |
| `site` | Full floor path from `site-hierarchy.yaml`, e.g. `Global/PODS/POD 0/Building P0/Floor 1` |
| `enabled` | Sites without this set to `true` are skipped entirely |
| `images` | List of `catalog` ids. Two device types at one site is two ids, not a second block |

Both site scopes are derived from `site`: the floor path is where devices are
upgraded and its parent building is where the image is tagged golden, because
tagging and upgrading are different questions — see the box below.

> **Tag at the building, upgrade at the floor.**
> Golden tagging is a policy statement about a *site*, and the Catalyst Center
> Images tab can only navigate to areas and buildings. The tagging API will
> nonetheless accept a **floor** and report success — and the tag is then
> invisible: the family reads “missing standard image” at every scope you can
> select, and there is nowhere to click to remove it. Worse, the per-device view
> still shows the image as golden, so the stage passes its own checks.
> Phase 1 now refuses a floor scope outright and re-reads the site afterwards
> to confirm the tag is visible where an operator would look.
> Re-tagging at the parent **moves** the tag rather than adding a second one:
> the building then owns it and the floor reports it as inherited.

> **Three “family” names, and they are not interchangeable.**
> `device_image_family_name` is the SWIM identifier used for *tagging*;
> `device_family_name` and `device_series_name` are *inventory* fields used for
> *distribute* and *activate*. Swapping them fails with “no eligible devices
> found” and no further explanation. Discover the SWIM identifier with
> `GET /dna/intent/api/v1/image/importation/device-family-identifiers`
> (note: that endpoint answers **202**, not 200).

## Phases

| Phase | Tag | Effect |
| --- | --- | --- |
| 1 import_and_tag | `swim_import` | Pull the image into the repository, mark golden — Catalyst Center only |
| 2 distribute | `swim_distribute` | Copy into device flash — **no reload** |
| 3 activate | `swim_activate` | Reload onto the new image — **disruptive** |
| 4 rollback | `swim_rollback` | Re-tag previous image and activate it — **disruptive** |

Phase numbers are local to the `swim` role, not the pipeline — the role carries
no assumption about where it runs, so it reads correctly if reused elsewhere.
Tasks are numbered by their position in the phase — `1.1`, `1.2`, … — and tasks
contributed by a guard file nest under the step that pulls them in, so `1.7.3`
is the third check inside step `1.7`.

A default run executes phases 1–3, **including the reload in phase 3**, so a
single command performs the whole upgrade. Add `-e swim_activate=false` to stop
after phase 2: the image lands in flash, the devices keep running their current
version, and the fabric is untouched — the safe business-hours run.

> 🛑 **Campus SWIM reloads the fabric by default.** It is a separate pipeline
> from campus-evpn, never part of its `00_site_deploy.yml`, and is not safe to run casually: the fabric switches at a
> site reload together, so the overlay drops for the length of the reload. Use
> `-e swim_activate=false` when you only mean to stage the image.

The stage no longer resyncs the inventory or runs IMAGE compliance. The resync
was measured doing nothing — the module returned "No inventory actions were
performed" while the role reported success — and neither compliance run gated
anything. What actually proves the upgrade landed is the `DEVICE_UP_TO_DATE`
check inside phases 2/3. Catalyst Center re-collects each device
itself as it completes an activation, so there is nothing to refresh afterwards.

## Prerequisites

- campus-evpn stages 1.0–5.0 have run: the site exists and its devices are discovered and
  assigned to the floor.
- The lab fabric, `Global/PODS/POD 0/Building P0/Floor 1`, is four Catalyst
  9000V UADP switches (`C9KV-UADP-8P`, CML `cat9000v-uadp`) running IOS-XE
  17.18.2. `swim.yaml` catalogs three entries, all with the family and series
  names Catalyst Center reports for these switches: SWIM family `Cisco Catalyst
  9000 UADP 8 Port Virtual Switch`, inventory `Switches and Hubs` / `Cisco
  Catalyst 9000 Series Virtual Switches`.
  - `cat9kv-26.02.01`, the IOS-XE 26.02.01 release
    `cat9kv-universalk9.26.02.01.SPA.bin`, for the spines and leafs
    (`[DISTRIBUTION, ACCESS]`), not assigned to the site. Its rollback image is
    `cat9kv-universalk9.17.18.05.SPA.bin`. Swap it for `cat9kv-17.18.05` in
    `swim.sites[].images` to move the fabric to 26.02.01.
  - `cat9kv-17.18.05`, `cat9kv-universalk9.17.18.05.SPA.bin`, for the same two
    roles: the site's target. Its rollback image is
    `cat9kv-universalk9.17.15.04d.SPA.bin` (older, so a rollback is a downgrade).
  - `cat9kv-17.15.04d`, `cat9kv-universalk9.17.15.04d.SPA.bin`
    (`[DISTRIBUTION, ACCESS]`, `activate_lower_image_version: true`,
    no rollback image), not assigned to the site.
- `swim.catalog.images[]` has an entry whose family and series names match the
  devices at the site, and the site's `swim.sites[].enabled` is `true`.
- **The image files are not in git.** They are hundreds of MB and GitHub rejects
  anything over 100 MB. The script server doubles as the image server: the
  bootstrap installs nginx and serves `/var/www/iosxe-images` on port 8080,
  which is the `catalog.image_base_url` in `swim.yaml`
  (`http://198.18.128.50:8080`). Put both `.bin` files — the upgrade image and
  the rollback image — there, either directly or through the `iosxe-images/`
  drop folder in the checkout ([details](../../iosxe-images/README.md)):

  ```bash
  # straight into the web root
  scp cat9kv-universalk9.26.02.01.SPA.bin cat9kv-universalk9.17.18.05.SPA.bin \
      dcloud@198.18.128.50:/var/www/iosxe-images/

  # or drop them in ~/ansible-swim-as-code/iosxe-images/ and publish
  cd ~/ansible-swim-as-code/ansible/0.0-stage-script-server
  ~/tecops-venv/bin/ansible-playbook -i localhost, -K \
    playbooks/01_bootstrap_script_server.yml --tags image_server
  ```

  Confirm Catalyst Center can fetch them before running:

  ```bash
  curl -sI http://198.18.128.50:8080/cat9kv-universalk9.26.02.01.SPA.bin | head -1
  # HTTP/1.1 200 OK
  ```

  The filenames must match `image_file` and `rollback_image_file` exactly.

> **Why the images are served locally rather than pulled from cisco.com.**
> In the lab, CCO import is refused: Catalyst Center rejects images with
> NCSW10375 *“not the latest or suggested image from cisco”* — including builds
> its own catalogue flags `ciscoLatest` / `recommended=CISCO` — and
> software.cisco.com answers HTTP 403 from here. Serving the `.bin` from a
> local HTTP server bypasses the CCO catalogue entirely, which also means any image
> can be used, not only the handful Cisco currently suggests. If you do switch
> `import_source` back to `CCO`, it additionally needs Cisco.com credentials
> under **System > Settings > Cisco.com Credentials**.

## Running it

Run from `ansible/campus-swim/` (`ansible-playbook` comes from `~/tecops-venv`,
which the bootstrap puts on `PATH`); its
`ansible.cfg` selects the SWIM inventory (`inventories/lab/hosts.yml`).


Full upgrade. **This reloads every device** and drops the overlay until they
return:

```bash
ansible-playbook playbooks/swim.yml
```

Stage the image in flash without reloading — safe during business hours:

```bash
ansible-playbook playbooks/swim.yml -e swim_activate=false
```

One device type only. `swim_images` takes `swim.catalog` ids, comma-separated,
and limits the run to those images — no edit to `swim.yaml` and nothing to put
back afterwards:

```bash
ansible-playbook playbooks/swim.yml -e swim_images=cat9kv-26.02.01
```

A typo there fails the stage rather than quietly upgrading nothing.

One device role only. `swim_device_role` limits the run to that role: each
role gets the image `swim.yaml` assigns it (an `ALL` image is narrowed to the
role), so the golden tag, distribution and activation address only that role (roles come from `discovery.yaml` `devices[].role`, assigned by campus-evpn
stage 5.0). Upgrading role by role keeps fewer Cat9kv reloading at once:

```bash
ansible-playbook playbooks/swim.yml -e swim_device_role=DISTRIBUTION      # Spine-01/02
ansible-playbook playbooks/swim.yml -e swim_device_role=ACCESS            # Leaf-01/02
```

An unknown role fails the stage before any phase runs.

Building P0 targets `cat9kv-17.18.05` for every role
(`[DISTRIBUTION, ACCESS]`). To run different images per role,
split the roles across catalog entries and list each entry in
`swim.sites[].images`. An entry without a rollback image (such as
`cat9kv-17.15.04d`) makes a plain rollback fail; add
`-e swim_images=<id>` to roll back only the others.

Emergency rollback to the previous image. **Also reloads every device:**

```bash
ansible-playbook playbooks/swim.yml \
  -e swim_rollback=true -e swim_rollback_confirm=YES -e swim_reload_ack=RELOAD_OK
```

A single phase, or with debug output:

```bash
ansible-playbook playbooks/swim.yml --tags swim_distribute
ansible-playbook playbooks/swim.yml -e catc_debug=true
```

> **Why rollback is gated but activation is not.** Activation is the point of
> the stage, so it runs on a bare command. A downgrade is an exceptional act,
> and making it as easy as an upgrade is how a fabric gets reverted by a stray
> `--extra-var`. Its gates are asserted before any phase runs, so wrong flags
> fail immediately rather than after a twenty-minute distribute.

## Monitoring a run from the switches

`tools/swim_monitor.py` records what each device does during a SWIM run, so it
can be lined up with the Catalyst Center task timeline afterwards. Start it in
a second terminal on the script server before the playbook. Every 10 seconds
per device it records ping, SSH port, CLI login, running version, uptime, last
reload reason, `show install summary` state (`C`/`U`) and the auto-abort timer.

```bash
cd ~/ansible-swim-as-code/ansible/campus-swim
~/tecops-venv/bin/python tools/swim_monitor.py 198.18.1.101 198.18.1.102   # Ctrl-C to stop
```

Output goes to `~/swim-monitor/<UTC time>/`: `samples.csv` (every poll) and
`transitions.log` (one line per state change, UTC). The CLI password comes from
`../campus-evpn/vaults/device_credentials.yml`, so `ANSIBLE_VAULT_PASSWORD_FILE`
must be set (the shell profiles do this). Options: `--interval`, `--timeout`, `--out`.

## Knobs

| Variable | Default | Purpose |
| --- | --- | --- |
| `swim_images` | `""` | Comma-separated `swim.catalog` ids. Empty runs every enabled entry; set it to limit the run to one device type |
| `swim_device_role` | `""` | Limit the run to one role (`ACCESS`, `DISTRIBUTION`, `CORE`, `BORDER ROUTER`, `UNKNOWN`, `ALL`), each with the image `swim.yaml` assigns it. Empty runs every role |
| `swim_run_import` | `true` | Run phase 1 |
| `swim_run_distribute` | `true` | Run phase 2 |
| `swim_activate` | `true` | Run phase 3. **Set `false` to stage without reloading** |
| `swim_rollback` | `false` | Run phase 4 instead of the forward phases |
| `swim_rollback_confirm` | `""` | Must be `YES` to roll back |
| `swim_reload_ack` | `""` | Must be `RELOAD_OK` to roll back |
| `swim_task_timeout` | `7200` | Seconds; must outlast a reload |
| `swim_task_poll_interval` | `60` | Seconds between task polls |
| `swim_import_timeout` | `3600` | Seconds; a ~1.2 GB image import |

> **The timeout must outlast the reload.** Timing out would not stop the
> upgrade — it would only stop Ansible watching it, leaving the fabric
> mid-activation with no record of the outcome.

## Troubleshooting

| Symptom | Likely cause | Resolution |
| --- | --- | --- |
| `No site in swim.yaml has enabled: true` | The site is missing from `swim.sites`, or `enabled: false` | Add the site with `enabled: true` |
| `swim images not in swim.catalog` (data model check) | Typo in `swim.sites[].images`, or the id is missing from `swim.catalog` | The message lists the available ids — use one of them |
| `has enabled: true in swim.yaml but no images` | A site opted in without naming an image, so the stage would upgrade nothing | Add the catalog id, or set `enabled: false` |
| `is a floor. Golden tagging must target an area or a building` | The site path resolves the tag scope to a floor | Tag scope is the building in the site's floor path; check it matches what campus-evpn stage 1.0 built |
| `reports no standard image for …` after tagging succeeded | The tag landed somewhere the site query cannot see, or `device_image_family_name` is not a product name Catalyst Center knows at that site | The message lists the product names the site reports — match one exactly |
| Import fails 404 / “not found” | The `.bin` was never staged, or `image_file` does not match the staged filename | `ls /var/www/iosxe-images/`, then `curl -sI <image_base_url>/<image_file>` |
| Import fails NCSW10375 “not the latest or suggested image” | `import_source` is `CCO` and the image is not on Cisco's suggested list | Set `import_source: remote` and stage the image locally |
| Import fails with a credentials error | `import_source: CCO` without Cisco.com credentials | System > Settings > Cisco.com Credentials, or use `remote` |
| Tagging fails | `device_image_family_name` holds an inventory family | Use the SWIM identifier — see the box above |
| “No eligible devices found” on distribute | `device_family_name` / `device_series_name` wrong, or inventory stale | Confirm both against the Catalyst Center inventory record for the device |
| “No eligible devices” on a fabric that is already upgraded | Nothing to do — this is the idempotent case | Not a failure. Phases 2/3 pass it once Catalyst Center reports every golden-tagged device `DEVICE_UP_TO_DATE` |
| Distribute fails on flash space | Older images filling flash | Catalyst Center auto-cleans; check the device manually if it persists |
| Activation “succeeds” but version unchanged | On Catalyst Center ≥ 3.1.3.0 `schedule_validate` is never sent, so a dry run is not the cause — check `networkDeviceImageUpdates` for the real per-device status | See the activation note below |
| Rollback refused | `activate_lower_image_version` not true | The rollback phase sets this automatically, **but see the note below — the flag is not sent on Catalyst Center ≥ 3.1.3.0** |
| Activation or rollback fails with NCSW10328 or “Sync device failed”, or passes, but `show install summary` shows the image `U` (activated, uncommitted) | Lab Cat9kv UADP switches boot too slowly for Catalyst Center's post-activation commit | Run `install commit` on the switch before the auto-abort timer (about 2 hours) rolls it back. Check `show install summary` after every activation or rollback |

> **Activation looks dead for ~12 minutes, and that is normal.**
> On a verified run, three C9300 switches took **16.4 minutes**
> end to end: boot options are written at T+0, then nothing visible happens
> until the reload (~T+12), `install commit` lands ~4 minutes later, and only
> then do the Catalyst Center tasks flip to SUCCESS. During the window the
> devices show as `Unreachable` with
> `reachabilityFailureReason: "In Service Maintenace"` — that is maintenance
> mode, not a fault. Do not abort an activation that merely looks stuck; check
> per-device progress instead:
>
> ```bash
> GET /dna/intent/api/v1/networkDeviceImageUpdates?parentId=<taskId>   # order=DESC, uppercase
> GET /dna/intent/api/v1/networkDeviceImages                           # networkDeviceUpdateStatus
> ```

> **`device_upgrade_mode`, `activate_lower_image_version`, `distribute_if_needed`
> and `schedule_validate` are silently ignored on this cluster.**
> `swim_workflow_manager` branches on the Catalyst Center version. Below
> 3.1.3.0 it calls `trigger_software_image_activation` and those four options
> travel in the payload. At 3.1.3.0 and above — which is this lab — it calls
> `bulk_update_images_on_network_devices`
> (`POST /dna/intent/api/v1/networkDeviceImages/activate/bulk`), whose body
> carries only `id`, `installedImages`, `compatibleFeatures` and
> `networkValidationIds`. The options are still accepted by the argument spec,
> so nothing warns you. Catalyst Center chose install mode by itself on the
> verified run, so the upgrade was unaffected — but do not rely on those knobs,
> and treat the rollback phase as unproven until it is tested on hardware.

After activation, confirm the running image in **Catalyst Center > Provision >
Inventory** (Software Image column and Image Update Status), and that the
fabric reconverged (BGP EVPN peers and NVE up on every switch).
