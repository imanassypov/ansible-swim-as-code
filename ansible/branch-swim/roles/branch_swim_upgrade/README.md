branch_swim_upgrade
===================

Upgrades IOS-XE SD-WAN edges through SD-WAN Manager with the cisco.catalystwan
collection. The image stays on a remote HTTP server (the script server); the
Manager registers it from there and the edges download it in VPN 0
(`remote_server.vpn`).

```text
01_remote_server  →  register the remote image server on SD-WAN Manager        (setup)
02_image          →  register the image from it in the software repository      (setup, skipped if present)
03_install        →  edges download and install it, no reboot                    (setup, skips edges that have it)
04_activate       →  activate the new version — RELOADS the edges                (skips edges running it)
05_default        →  make it the default version                                 (skips edges with it as default)
06_cleanup        →  remove versions other than the running and default ones     (only if remove_unused)
edge_versions     →  read current/default/available versions (every phase, and the final report)
```

An image registered from a remote server has no version name in the
repository, so the role matches versions by prefix: the version in the image
file name (`17.18.05` from `c8000v-universalk9.17.18.05.SPA.bin`) against the
edges' full versions (`17.18.05.0.xxxx`). Activation uses the full version the
install reports; phase 05 sets the running version as default (`current`) on the
edges that already run the target, because once active it is no longer listed
among the device's available versions.

Requirements
------------

- cisco.catalystwan 0.3.4 with `catalystwan==0.41.5.dev2` (`ansible/requirements.txt/.yml`).
- A remote server SD-WAN Manager and the edges reach in `remote_server.vpn`
  (the script server's `http://198.18.128.50:8080/sdwan-images/`, bootstrap
  `--tags image_server`). IOS-XE SD-WAN edges download in VPN 0 (global table),
  so use `vpn: 0` and make sure VPN 0 routes to the server.
- The SDK's own downgrade check does not support remote-server images; the role
  compares versions itself (`branch_swim_upgrade_allow_downgrade`).

Role Variables
--------------

| Variable | Required | Default | Description |
|---|---|---|---|
| `branch_swim_upgrade_manager_credentials` | yes | | cisco.catalystwan `manager_credentials` |
| `branch_swim_upgrade_remote_server` | yes | | `name`, `host`, `protocol` (ftp/http/scp), `port`, `vpn`, `image_location_prefix` |
| `branch_swim_upgrade_remote_server_user` / `_password` | yes | | Account the Manager stores for the remote server (anonymous HTTP accepts any) |
| `branch_swim_upgrade_image_file` | yes | | Image file name under `image_location_prefix` |
| `branch_swim_upgrade_version_prefix` | yes | | Version the image installs, e.g. `17.18.05` |
| `branch_swim_upgrade_edges` | yes | | Edge hostnames |
| `branch_swim_upgrade_activate` | no | `true` | Run phase 04 |
| `branch_swim_upgrade_set_default` | no | `true` | Run phase 05 |
| `branch_swim_upgrade_remove_unused` | no | `false` | Run phase 06 |
| `branch_swim_upgrade_allow_downgrade` | no | `false` | Allow installing a version older than an edge runs (the role checks this; the SDK's downgrade check does not support remote-server images) |
| `branch_swim_upgrade_timeout` | no | `3600` | Seconds to wait for each Manager task |

Tags
----

`setup` (= `remote_server`, `image`, `install`), `activate`, `default`,
`cleanup`. Each phase re-reads the edges' versions, so phases can run on their
own and a re-run skips finished edges.
