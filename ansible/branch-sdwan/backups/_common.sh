# Shared by restore.sh and backup.sh. Source, do not run.
# Loads ~/.csdwan/lab.env (or CSDWAN_ENV) and builds ./.venv with csdwan.

HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd -- "${HERE}/../../.." && pwd)"
VENV="${HERE}/.venv"
ENV_FILE="${CSDWAN_ENV:-${HOME}/.csdwan/lab.env}"

die() { printf 'ERROR: %s\n' "$1" >&2; exit 1; }

load_env() {
  [[ -f "$ENV_FILE" ]] || die "missing ${ENV_FILE} (see README.md, Settings)"
  set -a; source "$ENV_FILE"; set +a
  local v
  for v in "$@"; do
    [[ -n "${!v:-}" ]] || die "${v} is not set in ${ENV_FILE}"
  done
}

ensure_venv() {
  if [[ ! -x "${VENV}/bin/csdwan" ]]; then
    echo "Creating ${VENV} (catalyst-sdwan-lab, pinned requirements.txt)..."
    python3 -m venv "$VENV"
    "${VENV}/bin/pip" install -q --upgrade pip
    "${VENV}/bin/pip" install -q -r "${HERE}/requirements.txt"
  fi
}

# Python pre-flight helper: prints and exits non-zero on a problem.
# Usage: lab_python <<'PY' ... PY (runs with the .venv python)
lab_python() { "${VENV}/bin/python" - "$@"; }
