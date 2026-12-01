# Branch SWIM — SD-WAN Manager Software Image Management

**Playbook:** [`playbooks/swim.yml`](playbooks/swim.yml)  
**Role:** [`roles/branch_swim_upgrade/`](roles/branch_swim_upgrade/README.md)  
**Data model:** [`data-models/sdwan-manager/swim.yaml`](../../data-models/sdwan-manager/swim.yaml)  
**Safety:** **Disruptive by default — a plain run activates the image and reloads
the edges.** Run `--tags setup` to stop after the install.

Upgrades the IOS-XE software on the branch SD-WAN edges (HQ headend he01 and six
branches in three regions; see [branch-sdwan](../branch-sdwan/README.md)) through
SD-WAN Manager with the
cisco.catalystwan collection. It is the branch half of this repository's
software-image-as-code workflow, next to [campus-swim](../campus-swim/README.md)
(Catalyst Center) and [dc-swim](../dc-swim/README.md) (Nexus Dashboard).

The image is not uploaded to the Manager: it stays on the script server
(`http://198.18.128.50:8080/sdwan-images/`, served by the stage-server bootstrap
from `/var/www/sdwan-images`). The Manager registers it as a remote-server
image, and the edges download it from there in **VPN 0**: the IOS-XE SD-WAN
software installer (and its "Image Repository Access Check") uses the global
table, not the VPN 512 management VRF. The frozen baseline therefore routes
`198.18.128.50/32` in VPN 0 via the lab Gateway's INET side (`172.16.1.254`),
which NATs it out through CML (the edges' VPN 0 default route is ECMP over INET
and MPLS, and MPLS has no way out). Downloads reach nginx from CML's address
`198.18.134.1`.

## Pipeline layout

Run it from `ansible/branch-swim/` on the script server.

| Path | Purpose |
|---|---|
| `ansible.cfg` | Selects this inventory and `roles/` |
| `inventories/lab/hosts.yml` | Host `manager` (runs locally, calls SD-WAN Manager `198.18.1.131`): data model paths (`swim.yaml`, `data-models/branch-sdwan/`), `branch_swim_upgrade`, `branch_swim_regions` |
| `playbooks/swim.yml` | Loads the branch-sdwan vault, validates `swim.yaml`, picks the upgrade, resolves its targets to edges by site ID, maps it onto the role's variables, runs the role |
| `roles/branch_swim_upgrade/` | The six phases ([role README](roles/branch_swim_upgrade/README.md)) |

## Standalone pre/post collection

[`playbooks/pre-post-swim-check.yaml`](playbooks/pre-post-swim-check.yaml) runs
independently of `swim.yml`, loading its own model and vault. Inventory uses
`cisco.catalystwan.devices_info`; monitoring uses native `ansible.builtin.uri`
against Manager for the collection's API gaps. Observations are structured API
equivalents of version, interface brief, CDP neighbors and routes across VPNs,
not raw CLI. No device SSH, image registration, installation or activation runs.
An empty Manager CDP list is a warning, not proof of an empty device table.

From this pipeline folder:

```bash
RUN_ID=$(date -u +%Y%m%dT%H%M%SZ)
ansible-playbook playbooks/pre-post-swim-check.yaml \
  -e "swim_evidence_phase=pre swim_evidence_run_id=$RUN_ID"
# Run the desired SWIM command separately in its approved maintenance window.
ansible-playbook playbooks/pre-post-swim-check.yaml \
  -e "swim_evidence_phase=post swim_evidence_run_id=$RUN_ID"
```

Each phase reads the current model and applies `branch_swim_upgrade` /
`branch_swim_regions` independently, resolving edges through current Manager
inventory. Use the same filters for pre, SWIM and post when you want the same
scope. Changed selections appear as unmatched observations; post does not
replay saved targets. Pre refuses an existing baseline; post requires its run
ID and controller. Omitting the pre run ID allocates and prints one.

Artifacts (`swim-pre.json`, `swim-post.json`, side-by-side `report.html` and `report.md`) are
under `<repository>/swim-evidence/branch-swim/<run-id>/`. Failures remain explicit and
warn without asserting health. Set `swim_evidence_mode=stage` on pre for post
`not_run`; otherwise post remains `pending` until invoked.
Optional controls: `swim_evidence_root`, `swim_evidence_post_delay` (30 seconds),
and caller-supplied `swim_evidence_pipeline_status` (otherwise `unknown`).
Standalone checks keep files on the script server and do not publish or serve
them. Operational data
includes topology, addresses and serials; protect copies.
Cookies, tokens, login responses and credentials are excluded from artifacts.

The [GitOps runner](../../gitops/swim-branch.sh) invokes these checks around
SWIM automatically, including post after SWIM failure, then publishes finalized
evidence to GitHub. See the
[Workflows guide](../../data-models/workflows/README.md#gitops-evidence-orchestration)
for local report access.

## Data read

[`data-models/sdwan-manager/swim.yaml`](../../data-models/sdwan-manager/swim.yaml)
→ `sdwan_manager.swim`:

| Field | Purpose |
|---|---|
| `remote_server` | Image server the Manager registers: `name`, `host`, `protocol` (`http`), `port` (`8080`), `vpn` (`0`, see above), `image_location_prefix` (`/sdwan-images`) |
| `catalog.images[]` | `id`, `image_file` (in the prefix on the remote server), optional `version` when the file name has none |
| `upgrades[].name` / `enabled` | One enabled upgrade per run (or `-e branch_swim_upgrade=<name>`) |
| `upgrades[].image` | `catalog.images[].id` to install |
| `upgrades[].activate` / `set_default` / `remove_unused` | Phases after the install |
| `upgrades[].targets.regions` | Region names from [`regions.yaml`](../../data-models/branch-sdwan/regions.yaml) (site ID ranges): `hq` 1–99, `east` 100–199, `central` 200–299, `west` 300–399 |
| `upgrades[].targets.site_ranges` | Extra `{from, to}` site ID ranges |

The targets resolve to every data model edge (`edges/*.yaml`) whose `site_id` falls in one of
the ranges, so a new branch is picked up by its site number alone. The lab model
upgrades East and West (`east-west`, enabled), and defines separate disabled
`hq` and `central` groups targeting 17.18.05. These entries describe the target,
not the version currently running on the devices. Enable the desired group
before selecting it; leave only one enabled for an unfiltered run.

## Credentials

From the branch-sdwan vault
`ansible/branch-sdwan/inventories/lab/group_vars/all/vault.yml` (template
`vault.yml.example`, README "Set up the vaults"): `sdwan_manager_username` /
`sdwan_manager_password` for the Manager, and
`sdwan_swim_remote_server_user` / `sdwan_swim_remote_server_password`, the
account the Manager stores for the remote server (the script server's nginx
serves anonymously; the Manager still requires one).

## Run

```bash
cd ~/ansible-swim-as-code/ansible/branch-swim
ansible-playbook playbooks/swim.yml --tags setup             # register + install, no reload
ansible-playbook playbooks/swim.yml                          # full upgrade, RELOADS
ansible-playbook playbooks/swim.yml --tags activate,default   # after a setup run
ansible-playbook playbooks/swim.yml -e branch_swim_regions=west  # only West of the upgrade
ansible-playbook playbooks/swim.yml -e branch_swim_upgrade=hq  # after enabling it
```

The plan at the start of every run shows the regions, site ID ranges and edges
it resolved.

It runs from the shared `~/tecops-venv` like every pipeline. Every run ends with each edge's running, default and
available versions.

## Phases

| Tag | What | Disruptive |
|---|---|---|
| `setup` (`remote_server`, `image`, `install`) | Register the remote server and the image; edges download and install it | no |
| `activate` | Activate the installed version | **reloads the edges** |
| `default` | Make it the default version | no |
| `cleanup` | Remove versions other than the running and default ones (`remove_unused: true`) | no |

Each phase reads the edges' versions first and skips edges that are already
done, so phases can run on their own and re-runs are safe.
