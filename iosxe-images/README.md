# IOS-XE images for SWIM

Drop folder for the `.bin` files named in
[`data-models/catalyst-center/swim.yaml`](../data-models/catalyst-center/swim.yaml)
(`image_file` and `rollback_image_file`). The files are git-ignored: they are
hundreds of MB and GitHub rejects anything over 100 MB.

The script-server bootstrap publishes every `.bin` here to the nginx web root
`/var/www/iosxe-images`, served at `http://198.18.128.50:8080/`, which is the
`catalog.image_base_url` Catalyst Center imports from:

```bash
cd ~/ansible-swim-as-code/ansible/0.0-stage-script-server
~/tecops-venv/bin/ansible-playbook -i localhost, -K \
  playbooks/01_bootstrap_script_server.yml --tags image_server
```

You can also copy images straight into the web root, skipping this folder:

```bash
scp cat9kv-universalk9.BLD_V262_THROTTLE_LATEST_20260529_003538.SSA.bin cat9kv-universalk9.17.15.03.SPA.bin \
    dcloud@198.18.128.50:/var/www/iosxe-images/
curl -sI http://198.18.128.50:8080/cat9kv-universalk9.BLD_V262_THROTTLE_LATEST_20260529_003538.SSA.bin | head -1   # HTTP/1.1 200 OK
```
