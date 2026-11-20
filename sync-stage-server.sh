#!/usr/bin/env bash
# Mirror this repository (working tree and .git) to the stage script server.
# Server-only files (encrypted vaults, vendored collections, generated lab data)
# are protected from --delete.
set -euo pipefail

STAGE_HOST="${STAGE_HOST:-dcloud@198.18.128.50}"
STAGE_SSH_KEY="${STAGE_SSH_KEY:-${HOME}/.ssh/script_server_ed25519}"
STAGE_DIR="${STAGE_DIR:-ansible-swim-as-code}"
REPO_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

rsync -a --delete \
  -e "ssh -i ${STAGE_SSH_KEY} -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=10" \
  --exclude .DS_Store --exclude __pycache__/ \
  --filter='P **/vault.yml' \
  --filter='P Resources/Ansible/campus-evpn/vaults/*.yml' \
  --filter='P Resources/Ansible/campus-evpn/group_vars/' \
  --filter='P Resources/Ansible/campus-evpn/artifacts/' \
  --filter='P Resources/Ansible/dc-evpn/collections/ansible_collections/' \
  --filter='P Resources/Ansible/dc-evpn/evidence/' \
  --filter='P Resources/Ansible/dc-evpn/inventory/group_vars/all/dc_device_serials.yml' \
  --filter='P Data-Models/dc-evpn/host_vars/*/topology_switches.nac.yaml' \
  "${REPO_ROOT}/" "${STAGE_HOST}:${STAGE_DIR}/"

printf 'Synced %s to %s:%s\n' "${REPO_ROOT}" "${STAGE_HOST}" "${STAGE_DIR}"
