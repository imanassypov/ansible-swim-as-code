# Branch SWIM — SD-WAN Manager Software Image Management

**Playbook:** [`playbooks/swim.yml`](playbooks/swim.yml)  
**Role:** [`roles/branch_swim_upgrade/`](roles/branch_swim_upgrade/README.md)  
**Data model:** [`data-models/sdwan-manager/swim.yaml`](../../data-models/sdwan-manager/swim.yaml)  
**Safety:** **Disruptive by default — a plain run activates the image and reloads
the edges.** Run `--tags setup` to stop after the install.

Upgrades the IOS-XE software on the branch SD-WAN edges (he01, branch01; see
[branch-sdwan](../branch-sdwan/README.md)) through SD-WAN Manager with the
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
| `inventories/lab/hosts.yml` | Host `manager` (runs locally, calls SD-WAN Manager `198.18.1.131`): data model path, `branch_swim_upgrade` |
| `playbooks/swim.yml` | Loads the branch-sdwan vault, validates `swim.yaml`, picks the upgrade, maps it onto the role's variables, runs the role |
| `roles/branch_swim_upgrade/` | The six phases ([role README](roles/branch_swim_upgrade/README.md)) |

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
| `upgrades[].edges` | Edge hostnames (`data-models/branch-sdwan/network.yaml`) |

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
```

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
