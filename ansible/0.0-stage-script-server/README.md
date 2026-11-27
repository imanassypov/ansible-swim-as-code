# 0.0 — Cisco Catalyst Center Script-Server Bootstrap

Prepares an Ubuntu 22.04 or 24.04 server to run the Ansible playbooks in this
repository. It uses an isolated virtual environment at `~/tecops-venv` and
installs the Python dependencies and Galaxy collections pinned at the Ansible
repository root.
The collection and SDK pins target Catalyst Center 3.1.6, using API profile
`3.1.6.0`.

This adapts the script-server bootstrap from the CiscoOne Experience Lab
project:

1. `stage-script-server.sh` installs the minimum Ubuntu packages, creates the
   virtual environment, installs the pinned Python dependencies and Docker and
   Docker Compose for the Cisco Workflows Automation Remote,
   enables and starts Docker, and configures the virtual environment to export
   `ANSIBLE_VAULT_PASSWORD_FILE=~/.ansible/vault_pass` when activated. The
   bootstrap playbook also adds the venv to `PATH` and exports that variable
   (when the file exists) in `~/.bashrc` and `~/.profile`.
2. `playbooks/00_preflight.yml` verifies the host, checkout, virtual
   environment, and sudo access.
3. `playbooks/01_bootstrap_script_server.yml` installs the pinned collections,
   installs the pre-release `cisco.nd` collection into `dc-evpn/collections/`,
   sets up the image server (IOS-XE, NX-OS and SD-WAN images), and verifies
   Ansible. The pinned collections include `cisco.catalystwan` 0.3.4, installed
   from GitHub for branch-sdwan/branch-swim.

Staging does not prompt for or create lab credentials. It uses `sudo` (and so
may ask for the account password) when an Ubuntu package — `git`, `python3`,
`python3-pip`, `python3-venv`, `nginx`, Docker or Docker Compose — is missing,
or when the Docker service needs to be enabled or started. Docker and Compose
are installed from Ubuntu's `docker.io` and `docker-compose-v2` packages when
not already available; an existing installation is left in place. Staging
does not add the user to the `docker` group; use sudo unless Docker access was
already granted. After staging, create
the Vault password file and the encrypted vaults by following
[Set up the vaults](../../README.md#set-up-the-vaults) in the repository
README.

The bootstrap does not configure lab-specific DNS, prompt for a pod number, or
install wireless components. It does not install or register an Automation Remote;
see [Cisco's deployment instructions](https://documentation.meraki.com/Platform_Management/Workflows/Targets/Automation_Remote/Remote_Setup_and_Deployment).

### IOS-XE image server

The script server also serves software images to Catalyst Center for SWIM
(campus-swim pipeline). Staging installs `nginx`; the bootstrap role
(tag `image_server`) then:

- creates the web root `/var/www/iosxe-images`, owned by the login user so
  images can be `scp`'d straight in;
- adds a dedicated nginx site on port **8080** (`/etc/nginx/sites-available/iosxe-images`),
  leaving the default site alone, with directory listing and long transfer
  timeouts;
- creates `/var/www/nxos-images` (owned by the login user) as the SCP image
  store Nexus Dashboard pulls NX-OS images from for
  [dc-swim](../dc-swim/README.md);
- creates `/var/www/sdwan-images` (owned by the login user) and serves it on the
  same site as `http://198.18.128.50:8080/sdwan-images/`, where the Catalyst
  SD-WAN edges download their IOS-XE images for
  [branch-swim](../branch-swim/README.md) (over VPN 0, through a /32 route to
  the script server in the SD-WAN baseline);
- publishes any `.bin` files in the checkout's git-ignored
  [`iosxe-images/`](../../iosxe-images/README.md) and `sdwan-images/` drop
  folders to the matching web root.

The images are then at `http://198.18.128.50:8080/<file>`, which must match
`catalog.image_base_url` in
[`data-models/catalyst-center/swim.yaml`](../../data-models/catalyst-center/swim.yaml).
Rebuild the server or republish images on their own with:

```bash
cd ~/ansible-swim-as-code/ansible/0.0-stage-script-server
~/tecops-venv/bin/ansible-playbook -i localhost, -K \
  playbooks/01_bootstrap_script_server.yml --tags image_server
```

## Run

Run on the Ubuntu script server as a regular user with sudo privileges:

```bash
cd ansible/0.0-stage-script-server
./stage-script-server.sh
~/tecops-venv/bin/ansible-playbook -i localhost, -K playbooks/00_preflight.yml
~/tecops-venv/bin/ansible-playbook -i localhost, -K playbooks/01_bootstrap_script_server.yml
```

`-K` (`--ask-become-pass`) asks for the sudo password once; both playbooks
need root for the sudo check, packages and the image server.

Open a new shell after bootstrap, or activate the environment in the current
shell:

```bash
source ~/tecops-venv/bin/activate
```

