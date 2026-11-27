#!/usr/bin/env bash
set -euo pipefail

BOOTSTRAP_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ANSIBLE_ROOT="$(dirname "${BOOTSTRAP_DIR}")"
VENV="${TECOPS_ANSIBLE_VENV:-${HOME}/tecops-venv}"
PYTHON="${PYTHON:-python3}"

die() {
  printf 'ERROR: %s\n' "$1" >&2
  exit 1
}

[[ "$(uname -s)" == "Linux" ]] || die "Run this script on the Ubuntu script server, not on your workstation."
[[ "${EUID}" -ne 0 ]] || die "Run as a regular user with sudo privileges."
[[ -f /etc/os-release ]] || die "Cannot identify the operating system."

# shellcheck disable=SC1091
source /etc/os-release
[[ "${ID:-}" == "ubuntu" ]] || die "Ubuntu is required (detected: ${PRETTY_NAME:-unknown})."
[[ "${VERSION_ID:-}" == "22.04" || "${VERSION_ID:-}" == "24.04" ]] \
  || die "Supported Ubuntu releases are 22.04 and 24.04 (detected: ${VERSION_ID:-unknown})."

REQUIREMENTS="${ANSIBLE_ROOT}/requirements.txt"
[[ -f "${REQUIREMENTS}" ]] || die "Missing requirements file: ${REQUIREMENTS}"

printf 'Staging Ansible on %s (%s)\n' "$(hostname)" "${PRETTY_NAME}"
PACKAGES=(git python3 python3-pip python3-venv nginx)
MISSING=()
for pkg in "${PACKAGES[@]}"; do
  dpkg -s "${pkg}" >/dev/null 2>&1 || MISSING+=("${pkg}")
done
if ! command -v docker >/dev/null 2>&1; then
  MISSING+=(docker.io)
fi
if ! docker compose version >/dev/null 2>&1; then
  MISSING+=(docker-compose-v2)
fi
# sudo (and its password prompt) only when something actually needs installing.
if ((${#MISSING[@]})); then
  printf 'Installing Ubuntu packages: %s\n' "${MISSING[*]}"
  sudo env DEBIAN_FRONTEND=noninteractive apt-get update
  sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "${MISSING[@]}"
else
  printf 'Ubuntu packages already installed: %s\n' "${PACKAGES[*]}"
fi

if ! systemctl is-active --quiet docker || ! systemctl is-enabled --quiet docker; then
  sudo systemctl enable --now docker
fi
systemctl is-active --quiet docker || die "Docker service is not running."
docker --version
docker compose version

"${PYTHON}" -m venv "${VENV}"
"${VENV}/bin/python" -m pip install --upgrade pip
"${VENV}/bin/python" -m pip install -r "${REQUIREMENTS}"

# Playbooks read the Vault password from this file; see "Set up the vaults" in the root README.
ACTIVATE="${VENV}/bin/activate"
grep -q ANSIBLE_VAULT_PASSWORD_FILE "${ACTIVATE}" || cat >> "${ACTIVATE}" <<'ACTIVATE_EOF'

if [ -z "${ANSIBLE_VAULT_PASSWORD_FILE:-}" ]; then
  export ANSIBLE_VAULT_PASSWORD_FILE="${HOME}/.ansible/vault_pass"
fi
ACTIVATE_EOF

printf '\nAnsible environment staged at %s\n' "${VENV}"
"${VENV}/bin/ansible-playbook" --version
printf '\nFrom %s (its ansible.cfg sets the roles path), run:\n' "${BOOTSTRAP_DIR}"
printf '  cd "%s"\n' "${BOOTSTRAP_DIR}"
printf '  %s/bin/ansible-playbook -i localhost, -K playbooks/00_preflight.yml\n' "${VENV}"
printf '  %s/bin/ansible-playbook -i localhost, -K playbooks/01_bootstrap_script_server.yml\n' "${VENV}"
printf 'Then create the vaults: see "Set up the vaults" in the repository README.\n'
printf 'Open a new shell after bootstrap so the updated PATH is loaded.\n'
