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
   virtual environment, installs the pinned Python dependencies, and configures
   the virtual environment to export
   `ANSIBLE_VAULT_PASSWORD_FILE=~/.ansible/vault_pass` when activated.
2. `playbooks/00_preflight.yml` verifies the host, checkout, virtual
   environment, and sudo access.
3. `playbooks/01_bootstrap_script_server.yml` installs the pinned collections,
   installs the pre-release `cisco.nd` collection into `dc-evpn/collections/`,
   and verifies Ansible.

Staging does not prompt for or create any credentials. After staging, create
the Vault password file and the encrypted vaults by following
[Set up the vaults](../../../README.md#set-up-the-vaults) in the repository
README.

The bootstrap does not configure lab-specific DNS, prompt for a pod number,
install wireless components, or host IOS-XE images.

## Run

Run on the Ubuntu script server as a regular user with sudo privileges:

```bash
cd Resources/Ansible
./0.0-stage-script-server/stage-script-server.sh
~/tecops-venv/bin/ansible-playbook -i localhost, 0.0-stage-script-server/playbooks/00_preflight.yml
~/tecops-venv/bin/ansible-playbook -i localhost, 0.0-stage-script-server/playbooks/01_bootstrap_script_server.yml
```

Open a new shell after bootstrap, or activate the environment in the current
shell:

```bash
source ~/tecops-venv/bin/activate
```

