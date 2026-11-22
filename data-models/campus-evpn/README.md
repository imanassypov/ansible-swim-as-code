# Campus EVPN Data Model — Day-N Templates

This folder holds the campus BGP EVPN configuration templates, one folder per
campus site under `BGP_EVPN/`. Each folder is named after the site its network
profile is attached to, for example [`BGP_EVPN/Building P0/`](BGP_EVPN/Building%20P0/),
and contains the Jinja2 member templates (`.j2`) and the composite definition
(`BGP-EVPN-BUILD.yml`) that stage 6.0 syncs into the Catalyst Center template
project of the same name, as declared in
[`../catalyst-center/cli-templates.yaml`](../catalyst-center/cli-templates.yaml).

Site intent — hierarchy, network settings, credentials, discovery, device list,
network profile, CLI template source and software images — is not kept here. It lives in the single
Catalyst Center data model, the
functional YAML files in [`../catalyst-center/`](../catalyst-center/), documented in
[`../catalyst-center/README.md`](../catalyst-center/README.md).

## Adding a campus site

1. Add the site to the functional files in `../catalyst-center/` (see
   [Adding a site](../catalyst-center/README.md#adding-a-site)) and its full floor
   path to `settings_sites` in `ansible/campus-evpn/inventories/lab/hosts.yml`.
2. Add `BGP_EVPN/<HierarchyBldg>/` with that site's templates and a
   `cli-templates.yaml` entry for the site with `project: <HierarchyBldg>` and
   `local_dir` pointing at it (or `source: git` with the repository).
3. Reference the templates from the site's `day_n_templates` in
   `../catalyst-center/network-profiles.yaml`, with `project` set to the same
   building name.
