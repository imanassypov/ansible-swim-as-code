#!/usr/bin/env bash
# Take a fresh csdwan backup of the branch SD-WAN lab into this folder (see README.md).
# Runs csdwan from ./.venv.
#
#   ./backup.sh <tag>        # -> sdwan-baseline-<YYYYMMDD>-<tag>
#   ./backup.sh              # -> sdwan-baseline-<YYYYMMDD>-<HHMM>
#   ./backup.sh --check      # pre-flight checks only
#
# Settings and credentials: ~/.csdwan/lab.env (override with CSDWAN_ENV).
# The Validator/Controller local admin password must be csdwan's default (csdwan
# logs in to their consoles with it), as it is right after a restore.
set -euo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/_common.sh"

CHECK_ONLY=0
TAG=""
for arg in "$@"; do
  case "$arg" in
    --check) CHECK_ONLY=1 ;;
    -h|--help) sed -n '2,12p' "${BASH_SOURCE[0]}"; exit 0 ;;
    -*) die "unknown option ${arg}" ;;
    *) TAG="$arg" ;;
  esac
done
[[ "$TAG" =~ ^[A-Za-z0-9._-]*$ ]] || die "tag may only contain letters, digits, '.', '_' and '-'"

NAME="sdwan-baseline-$(date +%Y%m%d)-${TAG:-$(date +%H%M)}"
OUT="${HERE}/${NAME}"
[[ -e "$OUT" ]] && die "${NAME} already exists; pick another tag"

load_env CML_IP CML_USER CML_PASSWORD LAB_NAME MANAGER_IP MANAGER_USER MANAGER_PASSWORD
ensure_venv

echo "CML lab : ${LAB_NAME} on ${CML_IP}"
echo "Manager : ${MANAGER_IP}"
echo "Backup  : ${NAME}"

# Pre-flight: unique, running lab carrying the Manager marker; SD-WAN nodes booted.
lab_python <<'PY'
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
    sys.exit(f"ERROR: lab '{title}' notes lack the Manager marker 'manager_external_ip = {manager_ip}:443'.")
sdwan = [n for n in lab.nodes() if n.node_definition.startswith("cat-sdwan")]
down = [f"{n.label} ({n.state})" for n in sdwan if n.state != "BOOTED"]
if down:
    sys.exit(f"ERROR: SD-WAN nodes not running: {', '.join(down)}. csdwan extracts their configs live.")
print(f"Pre-flight OK: lab {lab.id}, {len(sdwan)} SD-WAN nodes running")
PY

[[ "$CHECK_ONLY" -eq 1 ]] && { echo "Check only; not backing up."; exit 0; }

echo "Backing up (takes a few minutes)..."
cd "$HERE"
"${VENV}/bin/csdwan" -v backup --lab "$LAB_NAME" --directory -o "$NAME"

cat <<EOM

Backup written to ${NAME}.
Add it to the Backups table in README.md; ./restore.sh uses the newest backup by default.
EOM
