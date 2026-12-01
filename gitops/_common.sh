# Shared by swim-campus.sh, swim-dc.sh and swim-branch.sh. Source, do not run.
#
# GitOps hand-off for the SWIM pipelines. Cisco Workflows calls one of the three
# entry scripts over SSH after a change to that environment's swim.yaml reaches
# the main branch on GitHub:
#
#   swim-<env>.sh apply <blob_sha> <content_base64> [stage|full]
#   swim-<env>.sh retry <blob_sha> <stage|full> <request_id>
#   swim-<env>.sh status | publish <run_id>
#
# apply   Writes the data model it was handed into this repository copy and
#         starts the pipeline in the background. It returns within seconds, so
#         the caller never waits for the upgrade. A blob SHA that was already
#         applied does nothing, which lets the caller invoke all three scripts
#         on every change and leave the decision here. The first call for an
#         environment only records a baseline when the file is already in place.
# retry   Starts the already-applied model again without changing it. The SHA
#         must match both the recorded baseline and the file on the server.
# status  Reports the last run: running, succeeded or failed, with the log tail.
# publish Retries publication of a previously finalized run.
#
# Every call prints exactly one JSON line on stdout and exits 0 when it handled
# the request, including refusals such as "busy" or a bad argument. The caller
# reads the "action" field. A non-zero exit means the script itself broke.
#
# The publisher reads a private token file; the pipelines read their vaults.
#
# Settings (environment, or KEY=value lines in ~/.swim-gitops/config):
#   SWIM_GITOPS_MODE   stage (default: no reload) or full (RELOADS the devices)
#   SWIM_GITOPS_VENV   virtual environment with ansible, default ~/tecops-venv
#   SWIM_GITOPS_STATE  state and logs, default ~/.swim-gitops (outside the repo)
#   SWIM_EVIDENCE_ROOT private snapshots and reports, default <repo>/swim-evidence
#   SWIM_GITHUB_TOKEN_FILE private GitHub token file, default ~/.swim-gitops/github-token

HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd -- "${HERE}/.." && pwd)"

CONFIG="${HOME}/.swim-gitops/config"
if [[ -f "$CONFIG" ]]; then set -a; source "$CONFIG"; set +a; fi
VENV="${SWIM_GITOPS_VENV:-${HOME}/tecops-venv}"
STATE_ROOT="${SWIM_GITOPS_STATE:-${HOME}/.swim-gitops}"
DEFAULT_MODE="${SWIM_GITOPS_MODE:-stage}"
EVIDENCE_ROOT="${SWIM_EVIDENCE_ROOT:-${REPO}/swim-evidence}"
GITHUB_TOKEN_FILE="${SWIM_GITHUB_TOKEN_FILE:-${HOME}/.swim-gitops/github-token}"
umask 077

# json KEY VALUE [KEY VALUE ...]: prints one JSON object on one line.
json() { python3 -c 'import json,sys; a=sys.argv[1:]; print(json.dumps(dict(zip(a[0::2], a[1::2]))))' "$@"; }

# reply ACTION MESSAGE [KEY VALUE ...]: the single line the caller parses.
reply() {
  local action="$1" message="$2"; shift 2
  json environment "$ENVIRONMENT" action "$action" message "$message" "$@"
  exit 0
}

# Git blob SHA of a file, the same value GitHub reports for it.
blob_sha() { git hash-object -- "$1"; }

start_run() {
  local sha="$1" mode="$2" run_id="$3" state="$4" require_worker="${5:-false}"
  local -a args=("${STAGE_ARGS[@]}")
  [[ "$mode" == full ]] && args=("${FULL_ARGS[@]}")
  local log="${state}/runs/${run_id}.log" evidence_vars
  evidence_vars="$(json swim_evidence_run_id "$run_id" swim_evidence_mode "$mode" \
    swim_evidence_root "$EVIDENCE_ROOT" swim_evidence_environment "$ENVIRONMENT" \
    swim_evidence_initial_blob_sha "$sha")"

  setsid nohup bash "${HERE}/_run.sh" "$VENV" "${REPO}/${PIPELINE}" \
    "${state}/runs/${run_id}" "$evidence_vars" "$ENVIRONMENT" "$run_id" \
    "$EVIDENCE_ROOT" "$STATE_ROOT" "$GITHUB_TOKEN_FILE" "${args[@]}" \
    >"$log" 2>&1 </dev/null &

  printf '%s\n' "$sha" >"${state}/last_sha"
  printf '%s\n' "$run_id" >"${state}/current"
  if [[ "$require_worker" == true ]]; then
    local attempt
    for ((attempt=0; attempt<50; attempt++)); do
      [[ -f "${state}/runs/${run_id}.worker" ]] && break
      sleep 0.1
    done
    [[ -f "${state}/runs/${run_id}.worker" ]] ||
      reply error "worker startup is unconfirmed; inspect the run before retrying" run "$run_id" log "$log"
  fi
  reply started "${ENVIRONMENT} pipeline started in ${mode} mode" sha "$sha" mode "$mode" run "$run_id" log "$log" \
    evidence "${EVIDENCE_ROOT}/${ENVIRONMENT}-swim/${run_id}"
}

apply() {
  local sha="${1:-}" content="${2:-}" mode="${3:-$DEFAULT_MODE}"
  [[ "$sha" =~ ^[0-9a-f]{40}$ ]] || reply error "blob SHA must be 40 hex characters"
  [[ "$content" =~ ^[A-Za-z0-9+/=]+$ ]] || reply error "content must be single-line base64"
  [[ "$mode" == stage || "$mode" == full ]] || reply error "mode must be stage or full"
  [[ -x "${VENV}/bin/ansible-playbook" ]] || reply error "ansible-playbook not found in ${VENV}"
  [[ -d "${REPO}/${PIPELINE}" ]] || reply error "pipeline folder ${PIPELINE} not found in ${REPO}"

  local state="${STATE_ROOT}/${ENVIRONMENT}"
  mkdir -p "${state}/runs"

  # Already applied: nothing to do. This is the normal answer for the two
  # environments whose data model did not change.
  if [[ -f "${state}/last_sha" && "$(<"${state}/last_sha")" == "$sha" ]]; then
    reply none "data model ${sha:0:8} was already applied" sha "$sha"
  fi

  # First call for this environment: if the file in the repository is already
  # this blob, record it as the baseline instead of running the pipeline.
  if [[ ! -f "${state}/last_sha" && -f "${REPO}/${MODEL}" && "$(blob_sha "${REPO}/${MODEL}")" == "$sha" ]]; then
    printf '%s\n' "$sha" >"${state}/last_sha"
    reply none "data model ${sha:0:8} is already in place; recorded as the baseline" sha "$sha"
  fi

  # One run per environment at a time. The background run keeps this lock.
  exec 9>"${state}/lock"
  flock -n 9 || reply busy "a ${ENVIRONMENT} run is still in progress; call again when it has finished" sha "$sha"

  # The content must be exactly the file GitHub holds under this blob SHA, and
  # it must be this environment's data model.
  local incoming; incoming="$(mktemp "${state}/incoming.XXXXXX")"
  if ! printf '%s' "$content" | base64 -d >"$incoming" 2>/dev/null; then
    rm -f "$incoming"; reply error "content is not valid base64"
  fi
  local actual; actual="$(blob_sha "$incoming")"
  if [[ "$actual" != "$sha" ]]; then
    rm -f "$incoming"; reply error "content does not match blob SHA (got ${actual:0:8}, expected ${sha:0:8})"
  fi
  if ! "${VENV}/bin/python" - "$incoming" "$ROOT_KEY" <<'PY' 2>/dev/null
import sys, yaml
doc = yaml.safe_load(open(sys.argv[1]))
sys.exit(0 if isinstance(doc, dict) and "swim" in (doc.get(sys.argv[2]) or {}) else 1)
PY
  then
    rm -f "$incoming"; reply error "content is not a ${ROOT_KEY} SWIM data model"
  fi

  # Install the data model. The previous one is kept outside the repository.
  [[ -f "${REPO}/${MODEL}" ]] && cp "${REPO}/${MODEL}" "${state}/previous.swim.yaml"
  cat "$incoming" >"${REPO}/${MODEL}"
  rm -f "$incoming"

  local run_id; run_id="$(date -u +%Y%m%dT%H%M%SZ)-${sha:0:8}"
  start_run "$sha" "$mode" "$run_id" "$state"
}

retry() {
  local sha="${1:-}" mode="${2:-}" request_id="${3:-}"
  [[ $# == 3 && "$sha" =~ ^[0-9a-f]{40}$ ]] || reply error "retry requires a 40-character blob SHA, mode and request ID"
  [[ "$mode" == stage || "$mode" == full ]] || reply error "mode must be stage or full"
  [[ "$request_id" =~ ^[0-9a-f]{32}$ ]] || reply error "request ID must be 32 lowercase hexadecimal characters"
  [[ -x "${VENV}/bin/ansible-playbook" ]] || reply error "ansible-playbook not found in ${VENV}"
  [[ -d "${REPO}/${PIPELINE}" ]] || reply error "pipeline folder ${PIPELINE} not found in ${REPO}"

  local state="${STATE_ROOT}/${ENVIRONMENT}" request="${STATE_ROOT}/${ENVIRONMENT}/retries/${request_id}"
  mkdir -p "${state}/runs" "${state}/retries"
  exec 9>"${state}/lock"
  flock -n 9 || reply busy "a ${ENVIRONMENT} run is still in progress" sha "$sha"

  if [[ -d "$request" ]]; then
    [[ -f "$request/sha" && -f "$request/mode" && -f "$request/run" ]] ||
      reply error "retry request is incomplete; inspect its state before attempting another"
    [[ "$(<"$request/sha")" == "$sha" && "$(<"$request/mode")" == "$mode" ]] ||
      reply error "retry request ID was already used with different parameters"
    [[ -f "${state}/runs/$(<"$request/run").worker" ]] ||
      reply error "retry worker startup is unconfirmed; inspect the run before attempting another" run "$(<"$request/run")"
    reply duplicate "retry request was already submitted; inspect the run status" run "$(<"$request/run")" sha "$sha" mode "$mode"
  fi

  [[ -f "${state}/last_sha" && "$(<"${state}/last_sha")" == "$sha" ]] ||
    reply error "requested model does not match the recorded applied model" sha "$sha"
  [[ -f "${REPO}/${MODEL}" && "$(blob_sha "${REPO}/${MODEL}")" == "$sha" ]] ||
    reply error "requested model does not match the server model" sha "$sha"

  local run_id; run_id="$(date -u +%Y%m%dT%H%M%SZ)-${sha:0:8}-${request_id}"
  mkdir "$request"
  printf '%s\n' "$sha" >"$request/sha"
  printf '%s\n' "$mode" >"$request/mode"
  printf '%s\n' "$run_id" >"$request/run"
  start_run "$sha" "$mode" "$run_id" "$state" true
}

status() {
  local state="${STATE_ROOT}/${ENVIRONMENT}"
  [[ -f "${state}/current" ]] || reply idle "no ${ENVIRONMENT} run has been started yet"
  local run_id; run_id="$(<"${state}/current")"
  local log="${state}/runs/${run_id}.log" rcfile="${state}/runs/${run_id}.rc"
  local tail_text; tail_text="$(tail -n 8 "$log" 2>/dev/null || true)"
  local step value
  local -a evidence_status=()
  for step in pre post finalize publish; do
    value=pending
    [[ ! -f "${state}/runs/${run_id}.${step}.rc" ]] || value="$(<"${state}/runs/${run_id}.${step}.rc")"
    evidence_status+=("${step}_rc" "$value")
  done
  evidence_status+=(evidence "${EVIDENCE_ROOT}/${ENVIRONMENT}-swim/${run_id}")
  if [[ -f "$rcfile" ]]; then
    local rc; rc="$(<"$rcfile")"
    if [[ "$rc" == 0 ]]; then reply succeeded "SWIM run ${run_id} finished; check evidence step results separately" \
      run "$run_id" rc "$rc" log "$log" tail "$tail_text" "${evidence_status[@]}"; fi
    reply failed "SWIM run ${run_id} ended with exit code ${rc}" run "$run_id" rc "$rc" log "$log" tail "$tail_text" "${evidence_status[@]}"
  fi
  exec 9>"${state}/lock"
  if flock -n 9; then reply failed "run ${run_id} ended without an exit code" run "$run_id" log "$log" tail "$tail_text" "${evidence_status[@]}"; fi
  reply running "run ${run_id} is in progress" run "$run_id" log "$log" tail "$tail_text" "${evidence_status[@]}"
}

publish() {
  local run_id="${1:-}"
  [[ $# == 1 && "$run_id" =~ ^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$ && "$run_id" != *..* ]] ||
    reply error "publish requires a valid run ID"
  local state="${STATE_ROOT}/${ENVIRONMENT}"
  local result="${state}/runs/${run_id}"
  [[ -f "${result}.finalize.rc" && "$(<"${result}.finalize.rc")" == 0 ]] ||
    reply error "run is not successfully finalized" run "$run_id"
  exec 9>"${state}/lock"
  flock -n 9 || reply busy "a ${ENVIRONMENT} run is still in progress" run "$run_id"
  local rc=0
  bash "${HERE}/_publish.sh" "$ENVIRONMENT" "$run_id" "$EVIDENCE_ROOT" "$STATE_ROOT" "$GITHUB_TOKEN_FILE" \
    >>"${result}.log" 2>&1 || rc=$?
  printf '%s\n' "$rc" >"${result}.publish.rc"
  if ((rc != 0)); then reply error "evidence publication failed; inspect the run log" run "$run_id" publish_rc "$rc"; fi
  reply published "evidence published" run "$run_id" publish_rc "$rc"
}

swim_gitops_main() {
  case "${1:-}" in
    apply)  shift; apply "$@" ;;
    retry)  shift; retry "$@" ;;
    status) status ;;
    publish) shift; publish "$@" ;;
    *)      reply error "usage: $(basename "$0") apply <blob_sha> <content_base64> [stage|full] | retry <blob_sha> <stage|full> <request_id> | status | publish <run_id>" ;;
  esac
}
