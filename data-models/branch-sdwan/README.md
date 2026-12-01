# Branch SD-WAN Data Model

Functional YAML files for the branch Catalyst SD-WAN fabric, read by
[branch-sdwan](../../ansible/branch-sdwan/README.md) (day-1 and cleanup) and
[branch-swim](../../ansible/branch-swim/README.md) (SWIM targets by site ID). The
pipelines assemble them at run time with the
[`branch_sdwan_model`](../../ansible/branch-sdwan/roles/branch_sdwan_model/README.md)
role.

| File | Holds |
|---|---|
| [`fabric.yaml`](fabric.yaml) | Lab versions, VPN 512 management, LAN/core CDP, VPN 0 transport routes (the `/32` to the script server's image store), controllers |
| [`regions.yaml`](regions.yaml) | Branch LAN aggregate `10.210.0.0/16` and the regions by site ID: `hq` 1–99, `east` 100–199, `central` 200–299, `west` 300–399, each with its `/18` LAN block |
| [`service-vpns.yaml`](service-vpns.yaml) | Service VPNs red/green/blue (VPN 10/20/30), their IP Core dot1q tags and `/27` offset in each site |
| [`edges/hq.yaml`](edges/hq.yaml) | he01 headend and its VRF-Lite uplinks to core1/core2 |
| [`edges/east.yaml`](edges/east.yaml), [`edges/central.yaml`](edges/central.yaml), [`edges/west.yaml`](edges/west.yaml) | The branch edges of each region: system IP, site ID, management and transport addresses, day-1 config group, LAN interfaces, test clients |

## How the files are assembled

Every file is rooted at `branch_sdwan:`. The loader reads every `*.yaml` under
this folder (subfolders included) in path order and deep-merges them:
mappings merge key by key and lists append, so the `edges` of all
`edges/*.yaml` files form one list. A key that is not a list (for example
`management`) belongs in one file only; a second definition would replace the
first.

The loader then refuses the model if edge names, site IDs, system IPs or
management IPs repeat, if a region name repeats, or if an edge's `site_id` is in
no region or in more than one. `cdp.enabled`, when supplied, must be a boolean.
Print the assembled model with:

```bash
cd ~/ansible-swim-as-code/ansible/branch-sdwan
ansible-playbook playbooks/render_data_model.yml
```

## Adding a branch

Add an entry to its region's `edges/<region>.yaml` with a free `site_id` in the
region's range, a management IP from `198.18.1.142-.149`, LAN `/27`s from the
site `/24` (region base + `site_id % 100`), and `config_group:
branch_sdwan_<name>`; the CML side is in the
[branch-sdwan README](../../ansible/branch-sdwan/README.md#adding-branch-edges).
A new region is a `regions.yaml` entry plus an `edges/<region>.yaml` file.

No Jinja and no secrets: the Manager and edge credentials come from the
branch-sdwan vault.

## CDP

`fabric.yaml` sets `branch_sdwan.cdp.enabled: true`. Day-1 enables CDP on the
physical `uplinks[].interface` of the headend (Gi5/Gi6) and
`lan_interfaces.<vrf>.interface` of each branch (Gi5/Gi6/Gi7). WAN transports
and VPN 512 management are unchanged.
Neighbors appear only when the attached peers also advertise CDP.

Run the day-1 playbook to apply it through SD-WAN Manager, including to existing
config groups. Set the value to `false` and rerun to disable CDP on those links.
Cleanup returns the edge to its baseline CLI profile.

CDP advertises device and interface information to Layer 2 neighbors. This lab
enables it only on LAN/core-facing links; keep it off untrusted links.
