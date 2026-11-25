#!/usr/bin/env bash
# Restore the branch SD-WAN control plane and edges into an imported CML lab from a
# csdwan backup in this folder (see README.md). Runs csdwan from ./.venv.
#
#   ./restore.sh                         # newest sdwan-baseline-* backup
#   ./restore.sh sdwan-baseline-<name>   # a specific backup
#   ./restore.sh --wipe-edges [backup]   # stop and wipe edges that were already started
#   ./restore.sh --check [backup]        # pre-flight checks only
#
# Settings and credentials: ~/.csdwan/lab.env (override with CSDWAN_ENV).
set -euo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/_common.sh"

SERIAL_FILE="${SERIAL_FILE:-${REPO}/data-models/sdwan-manager/serialFile.viptela}"
WIPE_EDGES=0
CHECK_ONLY=0
BACKUP=""

for arg in "$@"; do
  case "$arg" in
    --wipe-edges) WIPE_EDGES=1 ;;
    --check) CHECK_ONLY=1 ;;
    -h|--help) sed -n '2,11p' "${BASH_SOURCE[0]}"; exit 0 ;;
    -*) die "unknown option ${arg}" ;;
    *) BACKUP="$arg" ;;
  esac
done

# Backup: newest sdwan-baseline-* folder unless one is named.
if [[ -z "$BACKUP" ]]; then
  BACKUP="$(ls -1dt "${HERE}"/sdwan-baseline-*/ 2>/dev/null | head -1)"
  [[ -n "$BACKUP" ]] || die "no sdwan-baseline-* backup in ${HERE}"
fi
[[ -d "$BACKUP" ]] || BACKUP="${HERE}/${BACKUP}"
BACKUP="${BACKUP%/}"
[[ -f "${BACKUP}/topology.yaml" && -d "${BACKUP}/manager_configs" ]] \
  || die "${BACKUP} is not a csdwan backup (topology.yaml + manager_configs/)"

load_env CML_IP CML_USER CML_PASSWORD LAB_NAME MANAGER_IP MANAGER_MASK MANAGER_GATEWAY MANAGER_USER MANAGER_PASSWORD
[[ -f "$SERIAL_FILE" ]] || die "missing serial file ${SERIAL_FILE}"

ensure_venv

echo "Backup     : $(basename "$BACKUP")"
echo "CML lab    : ${LAB_NAME} on ${CML_IP}"
echo "Manager    : ${MANAGER_IP}${MANAGER_MASK} via ${MANAGER_GATEWAY}"
echo "Serial file: ${SERIAL_FILE#${REPO}/}"

# Pre-flight: unique lab title with the Manager marker, edges not yet booted.
WIPE_EDGES="$WIPE_EDGES" lab_python <<'PY'
import os, sys, warnings
warnings.filterwarnings("ignore")
from virl2_client import ClientLibrary

cml = ClientLibrary(f"https://{os.environ['CML_IP']}", os.environ["CML_USER"],
                    os.environ["CML_PASSWORD"], ssl_verify=False)
title, manager_ip = os.environ["LAB_NAME"], os.environ["MANAGER_IP"]
labs = [lab for lab in cml.all_labs(show_all=True) if lab.title == title]
if len(labs) != 1:
    sys.exit(f"ERROR: {len(labs)} CML labs are titled '{title}'; csdwan needs exactly one "
             "(it opens node consoles by lab title). Rename or delete the others.")
lab = labs[0]
lab.sync()
if manager_ip not in (lab.notes or ""):
    sys.exit(f"ERROR: lab '{title}' notes lack the Manager marker "
             f"'manager_external_ip = {manager_ip}:443' (csdwan restore --retry finds the lab by it).")
others = [l.title for l in cml.all_labs(show_all=True) if l.id != lab.id and manager_ip in (l.notes or "")]
if others:
    sys.exit(f"ERROR: other labs also carry the Manager marker: {others}")
edges = [n for n in lab.nodes() if n.node_definition == "cat-sdwan-edge"]
booted = [n for n in edges if n.state not in ("DEFINED_ON_CORE",)]
if booted:
    names = ", ".join(f"{n.label} ({n.state})" for n in booted)
    if os.environ.get("WIPE_EDGES") != "1":
        sys.exit(f"ERROR: edges already started: {names}. csdwan writes their one-time onboarding "
                 "config before first boot; rerun with --wipe-edges to stop and wipe them.")
    for n in booted:
        n.stop(wait=True)
        n.wipe(wait=True)
        print(f"Stopped and wiped {n.label}")
print(f"Pre-flight OK: lab {lab.id}, {len(edges)} edges ready for onboarding")
PY

[[ "$CHECK_ONLY" -eq 1 ]] && { echo "Check only; not restoring."; exit 0; }

echo "Restoring (takes 20-40 minutes)..."
"${VENV}/bin/csdwan" -v restore "$BACKUP" --lab "$LAB_NAME" --retry \
  --manager-ip "$MANAGER_IP" --manager-mask "$MANAGER_MASK" --manager-gateway "$MANAGER_GATEWAY" \
  --serial-file "$SERIAL_FILE"

cat <<EOM

Restore complete. Next:
  - If the Gateway node stopped right after start (CML iol-runner crash), start it again.
  - Validator/Controller local admin is back to csdwan's default password.
  - Day-1: on the script server, ansible/branch-sdwan:
      ansible-playbook playbooks/01_day1_service_vpns.yml
EOM
