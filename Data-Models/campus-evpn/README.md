# Campus EVPN Data Model — Day-N Templates

This folder holds the campus BGP EVPN configuration templates, one folder per
campus site under `BGP_EVPN/`. Each folder is named after the site its network
profile is attached to, for example [`BGP_EVPN/Building P0/`](BGP_EVPN/Building%20P0/),
and contains the Jinja2 member templates (`.j2`) and the composite definition
(`BGP-EVPN-BUILD.yml`) that stage 6.0 syncs into the Catalyst Center template
project of the same name.

Site intent — hierarchy, network settings, credentials, discovery, device list,
network profile and software images — is not kept here. It lives in the single
Catalyst Center data model,
[`../catalyst-center/settings.json`](../catalyst-center/settings.json), documented in
[`../catalyst-center/README.md`](../catalyst-center/README.md).

## Adding a campus site

1. Add the site's `project[]` entry to `../catalyst-center/settings.json` and its
   `HierarchyBldg` to `settings_buildings` in
   `ansible/campus-evpn/inventories/lab/hosts.yml`.
2. Add `BGP_EVPN/<HierarchyBldg>/` with that site's templates and point
   `template_local_dir` at it.
3. Reference the templates from the site's `network_profile.DayNTemplateNames`
   with `Project` set to the same building name.
