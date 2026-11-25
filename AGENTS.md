# Agent memory — ansible-swim-as-code

Durable facts and working rules for AI agents working in this repository.
Read this before making changes, and update it when a fact below changes.

## Purpose

Infrastructure as code for **software image management (SWIM) at scale** across
three environments, each driven from declarative data models by Ansible:

| Environment | Controller | Pipeline | Data model |
|---|---|---|---|
| Campus BGP EVPN (Cat9kv) | Cisco Catalyst Center 3.1.6 (`198.18.129.100`, API profile `3.1.6.0`) | `ansible/campus-evpn/` (build, stages 1.0–9.0) and `ansible/campus-swim/` (SWIM) | `data-models/catalyst-center/` + templates in `data-models/campus-evpn/BGP_EVPN/<building>/` |
| DC VXLAN EVPN | Cisco Nexus Dashboard 4.3.1 (`198.18.133.101`) | `ansible/dc-evpn/` (build) and `ansible/dc-swim/` (SWIM) | `data-models/dc-evpn/host_vars/TECOPS-DC1/*.nac.yaml` + `data-models/nexus-dashboard/swim.yaml` |
| Branch SD-WAN (C8000v) | Catalyst SD-WAN Manager 20.18.5 (`198.18.1.131`, login `admin` / lab password) | `ansible/branch-sdwan/` (build: baseline tools, day-1) and `ansible/branch-swim/` (SWIM) | `data-models/branch-sdwan/network.yaml` + `data-models/sdwan-manager/swim.yaml` |

Seeded from TECOPS-2599 (Cisco Live 2026, branch `cl27-feat-evpn-rebase`);
the SWIM stage and image model were adopted from the CiscoOne Experience Lab
campus EVPN pipeline.

## Layout and naming

- `sdwan-images/` holds **only SD-WAN images** (gitignored `*.qcow2`, `*.bin`):
  Manager/Controller/Validator 20.18.5
  (`viptela-{vmanage,smart,bond}-20.18.5-genericx86-64.qcow2`), edge boot image
  `c8000v-universalk9_16G_serial.17.15.06.qcow2` (non-EFI; csdwan's filename
  regex skips `_serial_efi`) and the SWIM target
  `c8000v-universalk9.17.18.05.SPA.bin`. Keep Cisco's file names. The serial
  file is `data-models/sdwan-manager/serialFile.viptela` (gitignored).
- **csdwan settings** live outside the repo in `~/.csdwan/lab.env` on the Mac
  (CML login, Manager login, `LAB_NAME`; 0600). **csdwan backups** live in
  `ansible/branch-sdwan/backups/` (user decision 2026-11-25): the backup folders
  and `.venv` are git-ignored and excluded from the stage sync; the folder's
  `README.md`, `restore.sh` (pre-flight + `csdwan restore --retry`), `backup.sh`
  (pre-flight + `csdwan backup`), `_common.sh` and the fully pinned
  `requirements.txt` are tracked (virl2_client 2.11 replaced httpx with httpx2,
  which breaks catalyst-sdwan-lab 3.2.1, so pin virl2_client 2.10.1).
  Never put credentials in `sdwan-images/` or a pipeline folder.
- **Branch SD-WAN** (see `ansible/branch-sdwan/README.md`): built by csdwan in a
  standalone CML lab `SDWAN-SWIM`, then a one-time **baseline** (VPN 512 mgmt
  `198.18.1.131-.136`, hostnames `he01`/`branch01` = CML labels, admin
  passwords, cabling, core1/core2 Ethernet1/8 handoff `198.19.6.0/24` with
  static routes to `10.210.{10,20,30}.0/24`, edges in config group
  `branch_sdwan_baseline`) frozen into **v16** and the csdwan backup. The
  one-time staging scripts were removed from the repo (they are in commit
  `6d9da86`, `ansible/branch-sdwan/tools/`). After importing v16, the SD-WAN
  nodes need `csdwan restore <backup> --retry` (Manager DB is not in the
  topology). `ansible/branch-sdwan` contains **only the day-1 pipeline**
  (service VPNs 10/20/30; user decision), no IP Core hosts (core config is in
  the CML startup configs). Day-1 and SWIM use **cisco.catalystwan 0.3.4**
  (GitHub commit `b8adf36`, not on Galaxy) with `catalystwan==0.41.5.dev2`
  in the shared `ansible/requirements.txt/.yml` and `~/tecops-venv` (single
  environment, user decision 2026-11-25; the SDK needs `packaging<24`, so the
  shared pin is `packaging==23.2`). `~/.venvs/catalystwan` on the Mac mirrors it
  for local tests. Credentials come from
  the vault `ansible/branch-sdwan/inventories/lab/group_vars/all/vault.yml`
  (`sdwan_manager_username/password`, `sdwan_edge_admin_password`; branch-swim
  reads it too). User's choice: cisco.catalystwan only in the pipelines (no
  `uri`); gaps go into the local module
  `branch-sdwan/library/catalystwan_config_group.py` on the SDK session.
- **branch-swim** (2026-11-25): role `branch_swim_upgrade` (cisco.catalystwan
  `software_repository`, `software_upgrade`) with remote server
  `script-server-sdwan-images` = `http://198.18.128.50:8080/sdwan-images/`.
  Findings: the IOS-XE SD-WAN installer and its "Image Repository Access
  Check" download in **VPN 0 / global table**, not the VPN 512 `Mgmt-intf` VRF,
  even when the remote server is registered with VPN 512 ("Couldn't connect to
  server", no packet leaves). The edges' VPN 0 default is ECMP over INET/MPLS and
  only the Gateway's INET VRF NATs out (CML NAT, then `198.18.134.1`), so the
  baseline transport profile `branch_sdwan_wan` got `198.18.128.50/32 via
  172.16.1.254` (user decision; re-frozen in
  `ansible/branch-sdwan/backups/sdwan-baseline-20261125-vpn0route`, which also holds the
  day-1 config groups; the user renamed the CML lab to `ansible-swim-as-code`
  and deleted the older duplicates, since csdwan needs a unique lab title) and
  `swim.yaml` uses
  `vpn: 0`. The module wants `remote_server_protocol` upper case (`HTTP`),
  requires a remote-server user/password even for anonymous HTTP (vault
  `sdwan_swim_remote_server_*`), and the SDK's `downgrade_check` is not
  supported for remote-server images (the role checks versions itself). A
  remote-server image has no version name in the repository; the version
  (`17.18.05.0.86`) appears in `software_upgrade_info` `available_versions`
  after the install. `--tags setup` installed 17.18.05.0.86 on he01/branch01
  (2026-11-25, not yet activated). The Manager ping tool (nping) gives false
  failures on these edges; test from the edge CLI. Edge SSH (IOS-XE) closes
  after one exec command; NX-OS cores accept `net-admin`, not `admin`.
- Top-level folders are lowercase: `ansible/`, `data-models/`, `iosxe-images/`.
  (`Resources/Ansible` became `ansible/`; `Data-Models` became `data-models/`.)
- `ansible/` holds `requirements.txt`/`.yml` (keep them here, not at repo
  root), the `0.0-stage-script-server/` bootstrap and the pipelines. There is
  no shared `ansible.cfg`: every pipeline folder (`0.0-stage-script-server`,
  `campus-evpn`, `campus-swim`, `dc-evpn`, `dc-swim`, `branch-sdwan`,
  `branch-swim`) has its own and is run
  from that folder: `cd ansible/<pipeline> && ansible-playbook playbooks/<x>.yml`.
- Roles live with their code: `campus-evpn/roles/` (incl. `catc_common`, also
  used by campus-swim via its `roles_path`), `campus-swim/roles/swim/` and
  `0.0-stage-script-server/roles/`. There is no root `roles/` folder.
- `ansible/dc-evpn/playbooks/host_vars` is a symlink to
  `../../../data-models/dc-evpn/host_vars`.
- `data-models/cml/` holds the CML topology exports, created by the user;
  agents may commit them (see "Secrets and vaults").

## Catalyst Center data model (functional YAML, no settings.json)

- There is **no settings.json**. `data-models/catalyst-center/` has one
  self-contained file per function, all rooted at `catalyst_center:`:
  `site-hierarchy.yaml`, `network-settings.yaml`, `device-credentials.yaml`,
  `discovery.yaml` (device IPs live here as `devices`), `network-profiles.yaml`,
  `cli-templates.yaml` (stage 6.0 template source per site: `project`,
  `source: local|git`, `local_dir` relative to repo root, `git.repo/branch/subfolder`;
  stage 6.0 maps it onto `template_source`, `template_local_dir`, `git_*`,
  `template_project_name` (renamed from `projectName`) — no longer inventory vars), `swim.yaml`. Plain data, no Jinja, no secrets.
- **Site key = full floor path**, e.g. `Global/PODS/POD 0/Building P0/Floor 1`;
  split from the right into floor/building/area/parent.
- `catc_common/tasks/load_settings.yml` merges the files, validates
  cross-references (unknown site, duplicate site, unknown swim image id), and
  rebuilds the legacy `catc_common_settings_data` (`project[]` + `swim_catalog`)
  that every stage consumes. Stages were deliberately left unchanged.
- Inventory (`campus-evpn/inventories/lab/hosts.yml`):
  `catalyst_center_model_dir` and `settings_sites` (full floor paths; stages
  1.0–9.0 use `Building P0` only). campus-swim's own inventory sets `settings_sites: []`.
- `campus-evpn/playbooks/render_data_model.yml` prints the assembled model
  (read-only; `-e '{"settings_sites": []}'` for all sites — pass lists as JSON).
- The lab has **one site only: `Building P0`** (four Cat9kv fabric switches;
  Border-01/02 were removed on 2026-11-23).
  They are **managed out of band**: Catalyst Center discovers them on their
  GigabitEthernet0/0 addresses in `Mgmt-vrf` (`198.18.1.101`–`.104` =
  Spine-01/02, Leaf-01/02; gateway `198.18.1.1`) with
  `preferred_mgmt_ip_method: None`. Loopback0 `198.19.1.1`–`.4` is routing only
  (BGP/PIM templates). `discovery.yaml` devices and `network-profiles.yaml`
  targets must use the OOB addresses.
- Device roles: `discovery.yaml` devices are `{ip, hostname, role}` (plain IPs
  still allowed). Stage 5.0 assigns roles with `cisco.dnac.inventory_workflow_manager`
  (grouped by role). Lab: spines `DISTRIBUTION`, leafs `ACCESS`, borders
  `BORDER ROUTER`. SWIM images can target a role via `device_role`, or per run with
  campus-swim `-e 'swim_device_role="BORDER ROUTER"'`. Building P1 (TECOPS Traditional site) and wireless
  controllers are not in the CML lab — do not reintroduce them.
- CLI username is `net-admin` everywhere. Campus EVPN templates for a site live
  in `data-models/campus-evpn/BGP_EVPN/<building>/` (template project of the same name).

## SWIM (campus-swim pipeline)

- Functionally separate pipeline `ansible/campus-swim/`: `playbooks/swim.yml`,
  role `roles/swim`, own `ansible.cfg` and inventory, docs in its `README.md`.
  Shares `catc_common` and the CatC vault (`campus-evpn/group_vars/all/vault.yml`)
  with campus-evpn. Never part of campus-evpn's `00_site_deploy.yml`.
- **A plain run RELOADS devices.** `-e swim_activate=false` stages to flash only;
  rollback needs `swim_rollback=true swim_rollback_confirm=YES swim_reload_ack=RELOAD_OK`.
- Run from `ansible/campus-swim/`: `ansible-playbook playbooks/swim.yml`.
  Safe plan-only check (no CatC calls): add
  `--skip-tags swim_import,swim_distribute,swim_activate,swim_rollback`.
- Catalyst Center facts for Building P0 switches (queried): platform
  `C9KV-UADP-8P`, family `Switches and Hubs`, series
  `Cisco Catalyst 9000 Series Virtual Switches`, SWIM family identifier
  `Cisco Catalyst 9000 UADP 8 Port Virtual Switch`, running **IOS-XE 17.18.2**.
  Image repository was empty.
- Images staged by the user in `/var/www/iosxe-images` (served at
  `http://198.18.128.50:8080/`, all HTTP 200): Cat9kv naming is
  `cat9kv-universalk9.<version>.bin`:
  `cat9kv-universalk9.BLD_V262_THROTTLE_LATEST_20260529_003538.SSA.bin` (26.2 throttle),
  `cat9kv-universalk9.BLD_POLARIS_DEV_LATEST_20260617_033549_V27_1_0_8.SSA.bin` (27.1 dev, staged but not in the catalog),
  `cat9kv-universalk9.17.18.05.SPA.bin`,
  `cat9kv-universalk9.17.15.03.SPA.bin`.
- **Catalog files since 2026-11-24 (frozen-lab staging):** `swim.yaml` now names the
  files in the local `iosxe-images/` drop folder: 26.2 =
  `cat9kv-universalk9.BLD_V262_THROTTLE_LATEST_20261123_113148.SSA.bin`, rollback
  17.18.05; `cat9kv-17.18.05` rolls back to `cat9kv-universalk9.17.15.04d.SPA.bin`;
  the `cat9kv-17.15.03` entry became `cat9kv-17.15.04d`. The history below names
  the earlier files (20260529 build, 17.15.03).
- `swim.yaml` catalog (roles `[DISTRIBUTION, ACCESS]`; borders removed):
  `cat9kv-26.2-throttle` (rollback 17.18.05) is the **Building P0 target since
  2026-11-24 ~17:35 UTC** (user decision); `cat9kv-17.18.05` (rollback 17.15.03) was
  the target 2026-11-24 16:45-17:35 UTC and is catalogued, not assigned;
  `cat9kv-17.15.03` (`activate_lower_image_version: true`, no rollback image) was
  the target 2026-11-23 to 2026-11-24 and is now catalogued but not assigned;
  26.2 was also the target on 2026-11-22 ~20:50 UTC. The
  27.1 dev entry was removed (testing uses 26.2 and 17.15 only). A catalog
  `device_role` may be a list; the role expands it to one work-list row per
  role. Rollback image for 26.2 is 17.15.03 (older than the running
  17.18.2, so rollback = downgrade; no 17.18.2 image was staged).
- Uses `cisco.catalystcenter` (2.14.0) modules; other stages use `cisco.dnac` 6.46.0.
- **Q200 variant (CML `cat9000v-q200`)**: CML topology v13
  (`data-models/cml/ansible-swim-as-code-v13.yaml`, user-committed) moves the six
  fabric switches to Q200 (`vswitch.xml` `board_id` 20613, 24 ports, 12 GB RAM,
  6 vCPU; dmz1/2 stay UADP). Facts: PID `C9KV-Q200-8P`, `show version`
  board `CAT9K_VIRTUAL Q200`, same `cat9kv-universalk9` image. Catalyst Center
  product name / SWIM `device_image_family_name` (queried `productNames`):
  **`Cisco Catalyst 9000 SiliconOne 8 Port Virtual Switch`** (UADP:
  `Cisco Catalyst 9000 UADP 8 Port Virtual Switch`). When the fabric runs Q200,
  change `device_image_family_name` in `swim.yaml`; confirm `device_series_name`
  from the discovered inventory record. The nodes come back with new serials,
  so delete them from inventory and rerun stages 4.0 and 5.0.
  **Live since 2026-11-22 ~13:55 UTC:** all six fabric switches run Q200
  (`C9KV-Q200-8P`, board `CAT9K_VIRTUAL Q200`, serials truncated by IOS-XE to
  11 chars, e.g. `CML12101Q20`), IOS-XE 17.18.2. Catalyst Center kept the same
  device records (IPs, hostnames, roles); `device_series_name` is still
  `Cisco Catalyst 9000 Series Virtual Switches`. `swim.yaml` now uses
  `device_image_family_name: Cisco Catalyst 9000 SiliconOne 8 Port Virtual Switch`;
  both 17.15.03 and 26.2 show as Downloaded under that family. A golden tag made
  for the UADP family fails the 1.11 site check ("reports no standard image").
- **Q200 SWIM runs, borders, 2026-11-22** (monitor `~/swim-monitor/<UTC>/` vs
  Catalyst Center task tree):
  - 17.18.02 -> 17.15.03 (19:19-19:49 UTC): switches back on the new image ~2 min
    after the reload. Catalyst Center's "Waiting for device to be reachable"
    ended ~4 min later, then it committed (`C`) and cleaned up on its own. The
    final verify still failed with NCSW10719 "Expected 17.15.03.0.5635 but found
    17.15.03.0.5635": a false failure, cause unknown (only seen on this downgrade).
  - 17.15.03 -> 26.2 (20:52-21:20 UTC): distribute and activate **SUCCESS** for
    both, with no manual steps. Reload outage ~2 min 20 s (21:12:41 -> 21:15:01
    / 21:13:01 -> 21:15:21). Catalyst Center again noticed ~4 min after the
    switches were back (21:19:13 / 21:19:26), committed within ~15 s
    (`C` at 21:19:31 / 21:19:39), and verified 26.2 running.
  - So on Q200 the Catalyst Center commit works even on 26.2, despite the
    `write memory` `% Error` line. The missed commits seen earlier were on UADP,
    which boots too slowly for Catalyst Center's commit window. Catalyst Center
    also reports distribution done ~4 min after `install add` finishes on the
    switch.
- **SWIM runs 2026-11-24 (CML 2.10.1, images sideloaded into bootflash first):**
  distribution finished in about a minute per role because the image was already in flash.
  17.18.2 -> 17.15.03 (downgrade): all four switches upgraded and committed (`C`), but
  Catalyst Center reported NCSW10719 "Expected 17.15.03.0.5635 but found 17.15.03.0.5635"
  on every device, so step 3.5 failed the run (false failure, again only on this downgrade).
  17.15.03 -> 17.18.05 (upgrade, ~25 min, spines then leafs): clean SUCCESS, `failed=0`.
  Leaf-02 was Unreachable in Catalyst Center after a sideload stop/start and was skipped
  by distribution, but activation's `distribute_if_needed` still upgraded it.
- **Known issue, 26.2 throttle build only** (verified 2026-11-22): on
  `BLD_V262_THROTTLE_LATEST_20260529_003538`, `write memory` prints
  `% Error using the collection` before `[OK]` (Border-01/02). 17.18.02
  (Spine-01) prints a clean `Building configuration... [OK]`. Meaning unknown,
  nothing in `show logging`; whether the save completes is unproven. Effects:
  - Catalyst Center's post-activation commit failed on Border-02 with NCSW10328
    (timeout on `write mem`) and on Border-01 with "Sync device failed", leaving
    the image Activated & Uncommitted (`U`, auto-abort ~2 h rollback).
  - Ansible `cisco.ios` treats the `% Error` line as a command failure, so a
    `write memory` + `install commit` batch stops before the commit.
  - Fix used: `install commit` on its own over SSH. Both borders are now `C` and
    `DEVICE_UP_TO_DATE` on 26.2.
  - Decision: an automated commit-recovery step was added to campus-swim and then
    reverted (`1b1cf09`, reverted by `c854add`): the problem is specific to this
    pre-release build, not to released IOS-XE. Do not reintroduce it; if a device
    is left `U`, run `install commit` by hand before the auto-abort timer expires.
  - **Correction, 2026-11-22 rollback:** rolling the borders back to 17.15.03
    (`-e 'swim_device_role="BORDER ROUTER"' -e swim_rollback=true ...`) failed
    the same way: Border-02 "Sync device failed", Border-01 NCSW10328 "Error in
    Install Commit", both left `U` with uptime ~3 min. On 17.15.03
    `write memory` is clean. So the `% Error` line is 26.2-only, but the missed
    commit is not: Catalyst Center commits before the slow-booting Cat9kv is
    ready. Committed by hand (`install commit`), both are `C` on 17.15.03, and
    17.15.03 is golden for BORDER ROUTER. Phase 4.6 passed (`failed=0`) despite
    the batch failures, because it checks only the module's failed flag. Always
    check `show install summary` after any activation or rollback.

## CML platform and Cat9kv management TCP problem

- CML 2.10.1 (build 21) cluster: controller `198.18.134.1` (UI/API; its SSH 1122
  refuses port forwarding), compute hosts `cml1` 198.18.134.2, `cml2` .3, `cml3` .4
  (SSH 1122, user `sysadmin`, sudo). Node disks are on the compute host that runs
  the node: `/var/local/virl2/images/<lab-id>/<node-id>/node0.img` (qcow2 overlay
  over `/var/lib/libvirt/images/virl-base-images/...`). API: nodes'
  `operational.compute_id` maps to `GET /system/compute_hosts`.
- Lab **BGP EVPN Campus** `4c6def53-b910-4399-b9d2-7bd00ad97153` (rebuilt
  2026-11-24): leaf1 `eba0ad61…` (cml1), leaf2 `819603f4…` (cml2), spine1
  `d725a577…` and spine2 `98208ee0…` (cml3). The user rebuilt the CML management
  network on an **unmanaged switch** instead of `iol-l2-0`; the repo's v14 export
  with that change is the user's to commit.
- **Cat9kv management TCP is broken on this CML** (proven 2026-11-24): both
  `cat9000v-q200` and `cat9000v-uadp`, IOS-XE 17.18.2, default E1000 NIC.
  `show tcp statistics` counts ~17-24% of received segments as `checksum error`;
  the sender retransmits ~28-31% with cwnd 1-2; a CML link capture shows 792/794
  "missing" segments crossed the wire with **correct** checksums, so they are
  damaged inside the VM. ICMP (even 1500-byte floods) is clean; NX-OSv on the same
  path does ~3 MB/s. Not changed by: script-server checksum offload on/off, 4 vs 6
  vCPU, IOL vs unmanaged management switch, fresh default nodes. Effect: copies run
  0.25-0.5 MB/s, HTTP fails with `Broken pipe` (nginx 60 s timeout), SCP stalls
  (`Unknown error -1`), SWIM distribution takes 70-90 min or fails (NCSW32001,
  then SCP fallback). Startup configs carry `ip tcp mss 1280` / `ip tcp
  window-size 212000` (CML defaults, not the cause). Escalation text is in
  `ansible/campus-swim/README-SIDELOAD.md`.
- **Workaround: sideload images into bootflash** with the user-level agent skill
  `~/.copilot/skills/cml-sideload-images` (not in this repo). Pure-Python tool
  `scripts/cml_sideload.py`, run from the Mac with the skill's `.venv` (paramiko);
  credentials/settings in the skill's `.env` (`CML_CONTROLLER`,
  `CML_API_USERNAME/PASSWORD`, `CML_SYSADMIN_PASSWORD`, `CML_IMAGE_URL`,
  `CML_HOST_CML1..3`). It discovers the lab (optional `--lab` id/title) and every
  `cat9000v*` node, stops them via the API, SSHes to each compute host, attaches
  `node0.img` with qemu-nbd, writes to bootflash = the **largest** partition with
  `packages.conf` (`p7`; never `p2`, a 4 GB system partition that also has one),
  verifies SHA-512, detaches, restarts the nodes. Images come from the nginx
  listing at `http://198.18.128.50:8080/`, cached per host in
  `/var/tmp/iosxe-images`. Run it for the user when asked to sideload/preload; it
  stops switches, so confirm first. User guide (gitignored):
  `ansible/campus-swim/README-SIDELOAD.md`.
- After a sideload stop/start, Catalyst Center may still show a switch
  Unreachable; distribution then skips it, but activation's
  `distribute_if_needed` still upgrades it. Resyncing first avoids the warning.

## DC EVPN (dc-evpn pipeline)

- **Planned update, end of 2026: `cisco.nd` leaves pre-release** (user note,
  2026-11-24). dc-evpn pins `cisco.nd` to develop commit `671e596`
  (`collections/requirements-cisco-nd.yml`, vendored into
  `dc-evpn/collections/`) because only develop has the `nd_manage_*` modules.
  When the full release (2.0.0) ships, the project must be updated: pin it in
  `ansible/requirements.yml`, drop the vendored copy, the `collections_path`
  override, the bootstrap's pre-release task, the sync protect filter and the
  AWX EE's separate path, then re-test stages 03/04/05/07. Stages 02/06 stay on
  `cisco.dcnm.dcnm` because `cisco.nac_dc_vxlan` 0.9.0 depends on `cisco.dcnm`
  (~100 module calls) unless a Nexus as Code release moves to `cisco.nd`.
  Checklist: dc-evpn README, "`cisco.nd` pre-release".
- **ND device credentials come from stage 02.** `02_create_dc_fabric.yml` runs
  Network as Code (`cisco.nac_dc_vxlan` validate + `dtc.create`). Its switch
  import (`cisco.dcnm.dcnm_inventory`, `discoveryCredForLan`) saves a `custom`
  LAN credential per switch (the vault's `net-admin`) under Manage → Device
  Credentials. Do not add a separate credentials stage. Until stage 02 has
  imported the switches, ND shows a "set device credentials now?" dialog;
  that dialog is not an error.
- The vault's switch login (`dc_switch_username`) is **`net-admin`**, not
  `cisco`. ND uses it for SSH and for SNMPv3 discovery (`auth_proto: MD5`).
- **Stage 02 import and greenfield cleanup.** `greenfield_cleanup: Enable`
  (`GRFIELD_DEBUG_FLAG`) adds the switches in Migration mode, and ND then
  cleans them without a reload (`postAdd:switchCleanupWithoutReload`). On
  success they reach Normal within minutes, and stage 02 continues on its
  own. The cleanup **requires an NX-OS boot variable**. A switch with "NXOS
  variable not set" fails it ("Boot variables are not set on the switch
  running-config", in `GET …/fabrics/<id>/errors`) and stays in Migration
  mode. `dcnm_inventory` then polls about 25 min (300 × 5 s) and continues
  without reporting the error, so stage 02 looks hung. Cause in this lab:
  CML startup configs exported from NX-OS 10.5(3) carried
  `boot nxos bootflash:/nxos64-cs.10.5.3.F.bin`, a file not present on
  10.6(2) nodes. v13 now uses CML's default, `boot nxos bootflash:/nxos64-`
  (the image file CML always places on bootflash, independent of version).
  Fix on a live switch: set that boot line and save; ND retries the cleanup
  itself. **Confirmed 2026-11-23:** after the boot variable was set, all five
  switches reached Normal within minutes, stage 02 completed, and later runs
  no longer stalled. The running DC switches now use
  `boot nxos bootflash:/nxos64-`; core1/core2 still have none, which is fine
  because the External fabric is Monitor Mode. Check read-only:
  `switchesByFabric` (`mode`, `switchRole`, `status`) and the fabric errors.
- `dcnm_inventory` "Switch with IP … is not reachable or is not a valid IP"
  hides the real cause. Call `POST …/fabrics/<fabric>/inventory/test-reachability`
  with `dcnm_rest` and read `statusReason`. The first build failed with
  `SNMP: Authentication failure`.
- **SNMP on the CML NX-OS nodes.** `snmp-server user … localizedV2key` lines
  copied into startup configs do not authenticate on a new node. In
  `data-models/cml/ansible-swim-as-code-v13.yaml`, each DC switch and core
  sets the `net-admin` SNMP user from the plain-text lab password. The user
  authorized that value for the lab, but agents must not commit it; leave
  committing to the user. Do **not** pin `snmp-server engineID`; each switch
  generates its own (user's decision). To fix a running switch, re-enter
  `snmp-server user net-admin network-operator auth md5 <pw> priv aes-128 <pw>`
  and save.
- **Topology v16** (2026-11-25, generated by `branch-sdwan/tools/sdwan_cml.py
  merge` from v15 + the SD-WAN backup; CML schema `lab.version` stays 0.3.1): adds the 13 SD-WAN
  nodes (tag `Branch SD-WAN`, x shifted -1100), Alpine clients br-red01/
  br-green01/br-blue01 (10.210.{10,20,30}.10/24, gw .1) on branch01 Gi5/Gi6/Gi7, `sdwan-mgmt-sw` uplinked to
  `dc-mgmt-sw` port16, he01 Gi5/Gi6 to core1/core2 Ethernet1/8, the core side of
  the handoff, and the Manager marker in the lab notes. Only core1/core2 differ
  from v15 among existing nodes. To regenerate, restore `tools/sdwan_cml.py` from
  commit `6d9da86` and rerun `merge` against v15.
- **Topology:** v14 is the current lab topology (the user recreates the CML
  lab from it). Compared with v13: per-VRF IP Core config on core1/core2;
  dmz1, dmz2, FW-SHARED-SERVICES and campus Border-01/02 removed; dhcp-server
  `Gi2` cabled to core1 Ethernet1/3 and `Gi3` to core2 Ethernet1/3; a second
  DC border leaf **dc-border2** (mgmt `198.18.1.120`, Loopback0 `198.19.1.16`,
  Eth1/1-2 to dc-spine1/2 Eth1/4, Eth1/3 to core1 Eth1/6, Eth1/4 to core2
  Eth1/6, mgmt0 on dc-mgmt-sw port6). It has the
  vPC peer-link dc-leaf1/dc-leaf2 Ethernet1/3-4 and the Alpine hosts
  dc-red01/green01/blue01. Each host bonds eth0/eth1 into an LACP `bond0` on
  Ethernet1/5/6/7 of both leaves (vPC 5/6/7). The CML Alpine `ip` is BusyBox, which cannot
  `ip link add ... type bond mode 802.3ad`; `modprobe bonding` then leaves a
  round-robin `bond0` and the leaves suspend the members ("no LACP PDUs"). The
  v14 node.cfg sets mode/lacp_rate/miimon via `/sys/class/net/bond0/bonding/`
  while bond0 is down with no slaves. It also runs `ethtool -s ethN speed 10000 duplex
  full`: 802.3ad holds a slave down (MII down) until it reports speed/duplex,
  which CML virtio NICs do not. The spines' border-facing
  Gi1/0/3-4 are shut, and obsolete startup leftovers are gone (spine
  `BGP-TO-OSPF` DHCP-SERVER/MCLUSTER entries, core border loopbacks and
  `TENANT_SEGMENTS`).
- **Per-VRF IP Core design (2026-11-23, replaces VRF fusion).** On
  core1/core2, `vrf red/green/blue` are separate routing domains with no
  leaking anywhere. Each has:
  - eBGP to campus Spine-01/02 (AS 65001) on Ethernet1/1-2 subinterfaces
    dot1q 2/3/4 (red `198.19.2.48/28`, green `198.19.5.0/28`, blue
    `198.19.5.16/28`; core odd, spine even);
  - eBGP to dc-border1 (AS 65005) on Ethernet1/7.2/.3/.4 and to dc-border2 on
    Ethernet1/6.2/.3/.4. dc-border2 uses parents `198.19.2.104/30` (core1) and
    `.108/30` (core2), and VRF `/30`s `198.19.4.24-47` with the border odd and
    the core even;
  - `maximum-paths 2`;
  - the DHCP server subnet as a `network` statement. dhcp-server is on
    Ethernet1/3 with subinterfaces: core1 .100/.110/.120 (green
    `198.18.143.1/24`, blue `198.18.144.1/24`, red `198.19.2.77/30`); core2
    .101/.111/.121 (green `198.18.145.1/24`, blue `198.18.146.1/24`, red
    `198.19.5.33/30`).

  The campus DHCP helpers (`198.18.143.100`, `198.18.144.100`,
  `198.19.2.78`) are unchanged. The cores send no default route. Config lives only in the v14 core startup
  configs (no separate ip-core data model, user decision). **Enterprise RP (user decision):** the anycast RP `198.19.1.254`
  (core `loopback1`, default VRF) is in the global BGP table (`network
  198.19.1.254/32`) and imported into `vrf red/green/blue` with `import vrf
  default map ENTERPRISE-RP-TO-VRF`. That /32 is the only leak, and only from
  the global table into the VRFs. Back the other way, each VRF exports
  only the campus tenant prefixes (`TENANT-TO-GLOBAL`: `198.18.100-102`,
  `.200-201` and `.220-221.0/24`) with `export vrf default map
  TENANT-EXPORT-TO-GLOBAL`, as the RP's return path. `CAMPUS-UNDERLAY-OUT`
  keeps them out of the campus underlay global BGP. Open:
  - blue RADIUS `198.18.133.27` is unreachable in vrf blue;
  - full per-VRF multicast to that RP needs PIM on the VRF subinterfaces
    and NX-OS cross-VRF RPF (not built). History: before the simplification the cores carried a red
  DHCP leak to dmz1 (removed). In NX-OS paste/`nxos_config` order, top-level
  `no route-map` lines must come **before** `router bgp`; after it they land
  in the BGP neighbor context and fail.
- **Stage 03 settings (user decision, 2026-11-23):** telemetry stays off
  (`telemetry_collection: false`), and the license tier is left at the
  default (Essentials). Don't enable telemetry with the pre-release module:
  it can't turn telemetry on for the first time (ND requires
  `telemetrySettings.flowCollection.flowCollectionModes`, which the module
  doesn't send for a fabric that has telemetry off, so ND returns 400
  "Request validation failed"). The user chose not to add workaround
  scaffolding.
- **Campus templates (Building P0), simplified 2026-11-23.** No campus
  borders, no DMZ and no EVPN multi-cluster: the `BORDER` and `MCLUSTER`
  roles are removed from `DEFN-ROLES.j2`. Spine-01/02 carry VRFs
  901/902/903, and every VRF leaves the campus only through the spines'
  per-VRF dot1q L3OUT to the cores:
  - `DEFN-L3OUT.j2` aggregates per VRF include the DHCP relay loopbacks: red
    `198.18.100-102.0/24`, blue `198.18.200-201.0/24`, green
    `198.18.220-221.0/24`;
  - outbound `L3OUT-OUT-<vrf>` prefix-list, no Null0 block;
  - `ip as-path access-list 100` / `EVPN-PEER-BORDER-OUT` are gone (they
    were border-only);
  - `maximum-paths ibgp` uses the leaf count.

  Live spines/leaves need a one-time manual cleanup after stage 09
  (deploys only add config): old red Null0 routes, border neighbors
  `198.19.1.5/.6`, border peer-policies, `EVPN-PEER-BORDER-OUT`, as-path ACL
  100, FABRIC-LOOPBACKS seq 5/6. The design write-up is in the session file
  `campus-vrf-handoff-proposal.md`. The upstream reference
  (github.com/imanassypov/CatalystCenter-BGP-EVPN-VXLAN) has a newer
  border/DMZ design (GRE, Loopback2 `10.101.x.2`), which no longer applies
  here.
- **Two DC border leaves (2026-11-23).** dc-border1 and dc-border2 (mgmt
  `198.18.1.120`) each have one VRF-Lite parent link to each core. In
  `dc_vrf_lite.yml`:
  - every `dc_vrf_lite_links` row has a `border` field;
  - `dc_vrf_lite_border_leaves` is derived from the links (the scalar
    `dc_vrf_lite_border_leaf` is gone);
  - link keys are `borderN-coreM`;
  - dc-border2's L3Outs are named `border2-<vrf>-core<M>`.
  - L3Out `fabric1_details` has **no `local_asn`** (tested 2026-11-23). ND
    renders any fabric1 `local_asn` as `local-as <ASN>`, even when it equals the
    fabric AS 65005; that prepends 65005 to core routes and the border never
    advertises them into EVPN ("VPN AF ... not advertised to any peer"), so
    leaves see no campus routes. Omitting it renders a plain `remote-as 65002`.
  - ND pages `GET /api/v1/manage/l3Outs` at 10, and pre-release `nd_manage_l3out` reads only page 1 (still true on upstream develop). Stage 05 reads with `&max=1000`, creates only missing L3Outs with the module, and attaches via `nd_rest` POST `l3OutActions/attach`.

  Stages 04, 05 and 07 loop per border. Stages 05 and 07 match links by switch
  plus interface, because both borders use Ethernet1/3-4. These playbooks
  rely on **ansible-core 2.17.14** (pinned): on 2.21, the list-building
  templates render as strings. After adding a switch, rerun stage 01 (serials)
  before stage 02.
- **Serial discovery is shared** (`playbooks/shared/discover_serials.yml`, from
  2026-11-24): CML gives the N9Kv new serials on every lab start. Stage 01 imports
  it with `dc_rediscover: true`; stages 02, 04, 05 and dc-swim import it as their
  first play (`tags: [always]`) and skip the SSH reads when
  `dc_device_serials.yml` and `topology_switches.nac.yaml` are complete. Its paths
  hang off its own `playbook_dir` (an imported playbook's `playbook_dir` is its
  own folder), it loads `dc_switches.yml`/`dc_external_settings.yml` and the vault
  itself when the importing inventory lacks them, and play D sets
  `dc_device_serials` as a fact on every host, because group_vars written
  mid-run are not re-read. The marker is `# GENERATED BY discover_serials.yml`.
  This is the first step of the AWX work (branch `feat-awx`): every AWX job
  starts from a fresh checkout.
- **TECOPS-2599** (`~/Documents/Cisco Live 2026/TECOPS-2599/TECOPS-2599`) is a
  read-only reference. Never edit it or switch its branch. Read it with
  `git show origin/cl27-feat-evpn-rebase:<path>`; that branch holds
  `EVPN_Campus_v15.yaml` and the core fusion snippets. All work happens in
  this repo.

## DC SWIM (dc-swim pipeline)

- `ansible/dc-swim/`: own `ansible.cfg` and inventory (host `nd`, local
  connection), `playbooks/swim.yml`, role `roles/nd_swim_upgrade` adopted from
  github.com/imanassypov/ansible-nd-swim (Cisco Sample Code License). Local
  changes to the role: `apply: tags` on its `include_tasks` in `tasks/main.yml`,
  and password login (2026-11-24, user decision: same auth as dc-evpn) —
  `tasks/login.yml`, `tasks/poll_summary*.yml`, `nd_swim_upgrade_headers` in
  `vars/main.yml` used by every `uri` call. Keep it otherwise in sync with upstream.
- Uses the ND REST API with `ansible.builtin.uri` (no collections). Auth: logs in
  with `dc_nd_username` / `dc_nd_password` (`/api/v1/infra/login`, fallback
  `/login`) and sends `Authorization: Bearer` + `AuthCookie`. **ND tokens expire
  after 1200 s**: login runs at each phase start and refreshes after 900 s; the
  hour-long polls are chunked (`poll_summary.yml`) to log in between chunks, since
  an `until` loop cannot refresh headers. Setting `nd_api_key` switches the role
  back to `X-Nd-Apikey` headers; `swim.yml` sets it to `""`. Vault keys:
  `dc_nd_username`, `dc_nd_password`, `dc_swim_scp_password` (no API key).
- Never `pip install ansible-lint` into `~/tecops-venv`: it upgrades ansible-core
  past the 2.17.14 pin. Lint on the Mac.
- Data model `data-models/nexus-dashboard/swim.yaml` (root `nexus_dashboard:`):
  remote storage = script server `198.18.128.50:/var/www/nxos-images/` (SCP as
  `dcloud`), catalog, `fabrics[]` with switch **names**; the playbook resolves
  serials from dc-evpn's `dc_device_serials.yml`, which its first play (shared
  serial discovery) writes when missing. One fabric per run
  (`-e dc_swim_fabric`). Its inventory declares empty `dc_fabric_switches` /
  `dc_core_switches` groups for that play.
- **A plain run starts the upgrade and reloads switches**; `--tags setup` stops
  after staging. Plan-only check without ND calls: `--tags nothing` (needs the
  vault; the always-tagged serial discovery still SSHes to the switches if the
  serials file is missing).
- **Target image (2026-11-23):** `nxos64-cs.10.4.8.M.bin` (`nxos-10.4.8.M`);
  `nxos64-cs.10.6.4.M.bin` is catalogued but not assigned. Both are uploaded
  to `198.18.128.50:/var/www/nxos-images/`, the SCP store in `remote_storage`.
  The DC switches ran NX-OS 10.6(2), so 10.4.8.M was a **downgrade**; it was
  run on 2026-11-24 and all six DC switches now run **10.4(8)**. After the upgrade
  reloads, ND re-rendered the border L3Outs from its stored intent, so stage 06
  must be re-run if switch config was changed by hand.

## Stage / script server

- `dcloud@198.18.128.50`, SSH key `~/.ssh/script_server_ed25519`
  (`198.19.128.50` is unreachable). Ubuntu 24.04. Repo at `~/ansible-swim-as-code`,
  venv `~/tecops-venv`. `~/.bashrc`/`~/.profile` put the venv on PATH and export
  `ANSIBLE_VAULT_PASSWORD_FILE=~/.ansible/vault_pass` (guarded by `[ -f ]`) — users
  run `ansible-playbook` without activating the venv. Every pipeline runs from
  its own folder (`ansible/campus-evpn/`, `ansible/dc-evpn/`, ...).
- **Sync after every change** with `./sync-stage-server.sh` (a local `post-commit`
  hook also runs it). It rsyncs the working tree incl. `.git` with `--delete`
  and protects server-only files (vaults, `campus-evpn/group_vars/`, vendored
  `cisco.nd`, generated dc files, `iosxe-images/*.bin`). Before renaming a
  folder that contains protected files, rename it on the server first.
  It never sends `*.bin`, `*.qcow2`, `*.viptela`, `sdwan-images/` or
  `ansible_catalystwan*.log` (excluded files
  are also never deleted there, so remove strays by hand). **The hook runs the
  script as it is at commit time**: add an exclusion before committing new
  large/secret gitignored files. On 2026-11-25 an old-rule hook run copied the
  branch-sdwan `.env`, the csdwan backup and a serial file to the server
  (removed by hand), and a `.git` with 5.4 GB of unreferenced image blobs and
  `tmp_pack_*` leftovers (cleaned with `git gc --prune=now` + resync). Dry-run
  the script from the repo root only: it derives the source from its own path.
- **Passwordless sudo for `dcloud`** (user set it up 2026-11-24, sudoers drop-in),
  so agents can run `sudo -n` on the server (tcpdump, ethtool, package installs).
  Ansible `become` playbooks still conventionally take `-K`. `qemu-utils` was
  installed there for testing the sideload tool.
- The server is also the **IOS-XE image server**: nginx on port 8080 serving
  `/var/www/iosxe-images` (`image_base_url: http://198.18.128.50:8080`),
  set up by the bootstrap role with `--tags image_server` (running; directory
  listing enabled, which the sideload tool reads). nginx keeps its default
  `send_timeout` 60 s, so a stalled client copy is cut off after a minute.
  The same site serves `/var/www/sdwan-images` at
  `http://198.18.128.50:8080/sdwan-images/` (nginx `alias`, bootstrap 2026-11-25)
  for branch-swim: the SD-WAN edges download
  `c8000v-universalk9.17.18.05.SPA.bin` from there over VPN 512.
- Probe helpers left in `/tmp` on the server: `nx.py` (paramiko, one command per
  session; IOS-XE closes after the first) and `nxcfg.py` (interactive shell, reads
  commands on stdin). Both take the device IP and `NXPW` from the environment.

## Secrets and vaults

- No credentials in data models or code. Vault files (git-ignored, encrypted
  with `~/.ansible/vault_pass` on the server):
  `campus-evpn/group_vars/all/vault.yml` (CatC API),
  `campus-evpn/vaults/network_settings.yml`, `campus-evpn/vaults/device_credentials.yml`,
  optional `campus-evpn/vaults/github.yml`, `dc-evpn/inventory/group_vars/all/vault.yml`.
  Setup steps: root `README.md` → "Set up the vaults". Staging never prompts.
- Agents must not commit secrets, even when the user authorizes it; tell the
  user and give them the command to commit it themselves.
- The CML export `data-models/cml/ansible-swim-as-code-v12.yaml` embeds lab
  device credentials; **the user committed it** (`71aea5e`).
- **CML exports may be committed by agents (user decision 2026-11-24):** new or
  updated exports under `data-models/cml/` (e.g. `ansible-swim-as-code-v15.yaml`)
  can be staged by explicit path and committed. Before committing, compare the
  export's credential lines with the last committed export: the existing CML
  image logins (`cisco`/`cisco`, `admin`), NX-OS `$5$` hashes, SNMP `RO`/`RW`
  communities and the approved lab default below may be carried forward. If a
  credential not already in a committed export appears, stop and hand the
  commit to the user. Agents still must not edit an export to add credentials.
- The user committed lab default values (`C1sco12345`, SNMP `RO`) into
  `campus-evpn/vaults/device_credentials.yml.example` and
  `network_settings.yml.example` (`73e3cf5`).
- **Lab password exception (user decision):** the lab default password above
  is approved and may appear in tracked lab files, such as the CML
  topologies under `data-models/cml/` (for example the NX-OS `net-admin` SNMP
  user in v13). Agents may write it into lab files when the lab needs it. The
  user still makes those commits, except CML exports (see above): give the user
  the exact `git add <path>` / `git commit` command. Agents must not add any
  other password or secret.
- Stage files by explicit path (never `git add -A` / `git add .` / a broad
  directory) and check `git status` / `git diff --cached` before every commit,
  so user-made credential edits are never swept into an agent commit. If that
  happens, rewrite the commit and purge objects
  (`git reflog expire --expire=now --all && git gc --prune=now`, then
  `./sync-stage-server.sh` to purge the server's `.git`).

## Validation habits

- `ansible-playbook --syntax-check` for changed playbooks, run from the
  pipeline's own folder;
  four dc-evpn playbooks need the vendored pre-release `cisco.nd`.
- `ansible-lint` (production profile) on changed roles/playbooks.
- Check Markdown links resolve; verify on the server with read-only runs.
- macOS filesystem is case-insensitive: case-only renames need a two-step `git mv`.
- **Never** add a `Co-authored-by: Copilot` (or any Copilot attribution) trailer
  to commit messages — the user's standing preference, also set globally in
  `~/.copilot/copilot-instructions.md`. Earlier commits in history still carry it.
