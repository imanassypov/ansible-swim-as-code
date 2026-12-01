#!/usr/bin/env bash
# Durable results and completion delivery; GitHub credentials stay in Workflows.
set -euo pipefail
ENVIRONMENT=evidence
source "$(dirname -- "${BASH_SOURCE[0]}")/_common.sh"

valid_identity() {
  [[ "${1:-}" =~ ^(campus|dc|branch)-swim$ ]] &&
    [[ "${2:-}" =~ ^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$ && "$2" != *..* ]] &&
    [[ "${3:-}" =~ ^[0-9a-f]{64}$ ]]
}

get_bundle() {
  if [[ $# != 3 ]] || ! valid_identity "$@"; then
    reply error "get requires a valid pipeline, run ID and generation"
  fi
  local queue="${EVIDENCE_ROOT}/queue"
  local pipeline="$1" run_id="$2" generation="$3"
  if [[ -f "${queue}/${pipeline}--${run_id}--${generation}.published.json" &&
    ! -L "${queue}/${pipeline}--${run_id}--${generation}.published.json" ]]; then
    reply published "exact generation was already published" pipeline "$pipeline" run_id "$run_id" generation "$generation"
  fi
  [[ -d "$queue" ]] || reply error "no durable evidence exists for this completion"
  [[ -x "${VENV}/bin/ansible-playbook" ]] || reply error "ansible-playbook not found in ${VENV}"
  local temporary
  temporary="$(mktemp -d "${queue}/.read.XXXXXX")"
  trap 'rm -f -- "$temporary/result" "$temporary/log"; rmdir -- "$temporary"' EXIT
  local variables
  variables="$(json swim_evidence_root "$EVIDENCE_ROOT" swim_evidence_queue_pipeline "$pipeline" \
    swim_evidence_run_id "$run_id" swim_evidence_queue_generation "$generation" \
    swim_evidence_queue_result "${temporary}/result" swim_evidence_require_completion true)"
  if ! ANSIBLE_ROLES_PATH="${REPO}/ansible/shared/roles" "${VENV}/bin/ansible-playbook" \
    -i localhost, "${REPO}/ansible/shared/playbooks/evidence-queue.yaml" -e "$variables" \
    >"${temporary}/log" 2>&1; then
    cp -- "${temporary}/log" "${EVIDENCE_ROOT}/publication-last-error.log"
    reply error "queue validation failed; see ${EVIDENCE_ROOT}/publication-last-error.log"
  fi
  cat -- "${temporary}/result"
  exit 0
}

notify_completions() {
  [[ $# == 0 ]] || reply error "notify takes no arguments"
  [[ -x "${VENV}/bin/ansible-playbook" ]] || reply error "ansible-playbook not found in ${VENV}"
  ANSIBLE_ROLES_PATH="${REPO}/ansible/shared/roles" "${VENV}/bin/ansible-playbook" \
    -i localhost, "${REPO}/ansible/shared/playbooks/evidence-notify.yaml" \
    -e "$(json swim_evidence_root "$EVIDENCE_ROOT")"
}

acknowledge_bundle() {
  if [[ $# != 3 ]] || ! valid_identity "$@"; then
    reply error "ack requires a valid pipeline, run ID and generation"
  fi
  local stem="${EVIDENCE_ROOT}/queue/$1--$2--$3"
  if [[ -f "${stem}.ready.json" && ! -L "${stem}.ready.json" ]]; then
    if ! mv -T -- "${stem}.ready.json" "${stem}.published.json"; then
      [[ -f "${stem}.published.json" && ! -L "${stem}.published.json" ]] ||
        reply error "could not acknowledge the queued generation"
    fi
  elif [[ ! -f "${stem}.published.json" || -L "${stem}.published.json" ]]; then
    reply error "generation not found; no acknowledgement recorded"
  fi
  reply published "exact generation acknowledged" pipeline "$1" run_id "$2" generation "$3"
}

case "${1:-}" in
  get) shift; get_bundle "$@" ;;
  ack) shift; acknowledge_bundle "$@" ;;
  notify) shift; notify_completions "$@" ;;
  *) reply error "usage: swim-evidence.sh get|ack <pipeline> <run_id> <generation> | notify" ;;
esac
