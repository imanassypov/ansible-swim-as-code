#!/usr/bin/env bash
# Mirror this repository (working tree and .git) to the stage script server.
# Server-only files (encrypted vaults, vendored collections, generated lab data)
# are protected from --delete. Image files (*.bin, *.qcow2, all of sdwan-images/)
# and SD-WAN serial files are never synced; excluded files are also left alone
# on the server. Nor are the csdwan backups in ansible/branch-sdwan/backups/
# (only its README, scripts and requirements.txt are synced); the csdwan credentials live in ~/.csdwan/lab.env.
set -euo pipefail

STAGE_HOST="${STAGE_HOST:-dcloud@198.18.128.50}"
STAGE_SSH_KEY="${STAGE_SSH_KEY:-${HOME}/.ssh/script_server_ed25519}"
STAGE_DIR="${STAGE_DIR:-ansible-swim-as-code}"
REPO_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

rsync -a --delete \
  -e "ssh -i ${STAGE_SSH_KEY} -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=10" \
  --exclude .DS_Store --exclude __pycache__/ --exclude '*.bin' \
  --exclude '*.qcow2' --exclude '*.viptela' \
  --exclude 'sdwan-images/' \
  --include 'ansible/branch-sdwan/backups/README.md' --include 'ansible/branch-sdwan/backups/*.sh' \
  --include 'ansible/branch-sdwan/backups/requirements.txt' --exclude 'ansible/branch-sdwan/backups/*' \
  --exclude 'ansible_catalystwan*.log' \
  --filter='P **/vault.yml' \
  --filter='P ansible/campus-evpn/vaults/*.yml' \
  --filter='P ansible/campus-evpn/group_vars/' \
  --filter='P ansible/campus-evpn/artifacts/' \
  --filter='P ansible/dc-evpn/collections/ansible_collections/' \
  --filter='P ansible/dc-evpn/evidence/' \
  --filter='P ansible/dc-evpn/inventory/group_vars/all/dc_device_serials.yml' \
  --filter='P data-models/dc-evpn/host_vars/*/topology_switches.nac.yaml' \
  "${REPO_ROOT}/" "${STAGE_HOST}:${STAGE_DIR}/"

printf 'Synced %s to %s:%s\n' "${REPO_ROOT}" "${STAGE_HOST}" "${STAGE_DIR}"
