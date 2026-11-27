branch_sdwan_model
==================

Assembles the branch SD-WAN data model from the functional files in
[`data-models/branch-sdwan/`](../../../../data-models/branch-sdwan/README.md)
and validates it. Used by every branch-sdwan playbook and by branch-swim (its
`ansible.cfg` adds `../branch-sdwan/roles` to `roles_path`).

```text
find     →  every *.yaml / *.yml under branch_sdwan_model_dir (recursive)
merge    →  in path order: mappings merge key by key, lists (edges) append
validate →  edges, regions and service_vpns present; no duplicate edge name,
            site ID, system IP, management IP or region name; each edge's
            site_id in exactly one region
```

Result: `branch_sdwan_model` = `{branch_sdwan: {...}}`, the same shape for every
consumer.

Role Variables
--------------

| Variable | Required | Default | Description |
|---|---|---|---|
| `branch_sdwan_model_dir` | yes | | Folder of the functional files (inventory: `data-models/branch-sdwan`) |

Requirements
------------

- community.general (`counter` filter): `ansible/requirements.yml`.
