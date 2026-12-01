#!/usr/bin/env bash
# Linux integration tests. All upgrade/check invocations use a fake executable.
set -euo pipefail
source_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
temporary="$(mktemp -d)"
trap 'rm -rf -- "$temporary"' EXIT
repository="${temporary}/repository"
mkdir -p "$repository/gitops" "${temporary}/venv/bin"
cp "$source_root"/gitops/{_common.sh,_run.sh,swim-campus.sh,swim-dc.sh,swim-branch.sh} "$repository/gitops/"
ln -s "$(command -v python3)" "${temporary}/venv/bin/python"
cat >"${temporary}/venv/bin/activate" <<'ACTIVATE'
export PATH="${venv}/bin:${PATH}"
ACTIVATE
cat >"${temporary}/venv/bin/ansible-playbook" <<'STUB'
#!/usr/bin/env bash
set -eu
phase=swim
for arg in "$@"; do
  case "$arg" in
    swim_evidence_phase=pre) phase=pre ;;
    swim_evidence_phase=post) phase=post ;;
    ../shared/playbooks/evidence-finalize.yaml) phase=finalize ;;
  esac
done
printf '%s|%s\n' "$phase" "$*" >>"$FIXTURE_CALLS"
sleep "${FIXTURE_DELAY:-0}"
case "$phase" in
  pre) exit "${FIXTURE_PRE_RC:-0}" ;;
  swim) exit "${FIXTURE_SWIM_RC:-0}" ;;
  post) exit "${FIXTURE_POST_RC:-0}" ;;
  finalize) exit "${FIXTURE_FINALIZE_RC:-0}" ;;
esac
STUB
chmod +x "${temporary}/venv/bin/ansible-playbook"
cat >"$repository/gitops/_publish.sh" <<'STUB'
#!/usr/bin/env bash
printf 'publish|%s\n' "$*" >>"$FIXTURE_CALLS"
exit "${FIXTURE_PUBLISH_RC:-0}"
STUB
export SWIM_GITOPS_VENV="${temporary}/venv" SWIM_GITOPS_STATE="${temporary}/state"
export SWIM_EVIDENCE_ROOT="${temporary}/evidence with spaces"
export FIXTURE_CALLS="${temporary}/calls"
export HOME="${temporary}/home"
mkdir -p "$HOME"

wait_for_run() {
  local result="$1" attempt
  for ((attempt=0; attempt<200; attempt++)); do
    if [[ -f "$result" ]]; then
      flock -w 5 "${result%/runs/*}/lock" true
      return
    fi
    sleep 0.1
  done
  echo "Timed out waiting for fixture run: $result" >&2
  return 1
}

run_case() {
  local environment="$1" mode="$2" root="$3" model="$4"
  local content sha run result answer
  local expected_evidence_root="${SWIM_EVIDENCE_ROOT:-${repository}/swim-evidence}"
  mkdir -p "$repository/ansible/${environment}-swim" "$repository/$(dirname "$model")"
  printf '%s:\n  swim: {fixture: previous}\n' "$root" >"$repository/$model"
  content="$(printf '%s:\n  swim: {fixture: "%s-%s"}\n' "$root" "$environment" "$mode" | base64 -w0)"
  sha="$(printf '%s' "$content" | base64 -d | git hash-object --stdin)"
  : >"$FIXTURE_CALLS"
  answer="$(bash "$repository/gitops/swim-${environment}.sh" apply "$sha" "$content" "$mode")"
  grep -Fq '"action": "started"' <<<"$answer"
  run="$(<"${SWIM_GITOPS_STATE}/${environment}/current")"
  result="${SWIM_GITOPS_STATE}/${environment}/runs/${run}"
  if [[ "${FIXTURE_CHECK_BUSY:-false}" == true ]]; then
    answer="$(bash "$repository/gitops/swim-${environment}.sh" status)"
    grep -Fq '"action": "running"' <<<"$answer"
    local competing_content competing_sha
    competing_content="$(printf '%s:\n  swim: {fixture: competing}\n' "$root" | base64 -w0)"
    competing_sha="$(printf '%s' "$competing_content" | base64 -d | git hash-object --stdin)"
    answer="$(bash "$repository/gitops/swim-${environment}.sh" apply "$competing_sha" "$competing_content" "$mode")"
    grep -Fq '"action": "busy"' <<<"$answer"
  fi
  wait_for_run "${result}.rc"
  [[ "$(<"${result}.rc")" == "${FIXTURE_SWIM_RC:-0}" ]]
  [[ "$(<"${result}.pre.rc")" == "${FIXTURE_PRE_RC:-0}" ]]
  [[ "$(<"${result}.post.rc")" == "${FIXTURE_POST_RC:-0}" ]]
  [[ "$(<"${result}.finalize.rc")" == "${FIXTURE_FINALIZE_RC:-0}" ]]
  local expected_calls=4 expected_scopes=3 expected_phases=pre,swim,post,finalize
  local expected_publish=skipped
  if [[ "${FIXTURE_FINALIZE_RC:-0}" == 0 ]]; then
    expected_calls=5
    expected_phases+=,publish
    expected_publish="${FIXTURE_PUBLISH_RC:-0}"
  fi
  [[ "$(<"${result}.publish.rc")" == "$expected_publish" ]]
  [[ "$(cut -d'|' -f1 "$FIXTURE_CALLS" | paste -sd,)" == "$expected_phases" ]]
  [[ "$(grep -c "\"swim_evidence_run_id\": \"$run\"" "$FIXTURE_CALLS")" == "$expected_scopes" ]]
  grep -Fq "\"swim_evidence_root\": \"$expected_evidence_root\"" "$FIXTURE_CALLS"
  if [[ "$mode" == stage ]]; then
    if [[ "$environment" == campus ]]; then
      grep '^swim|' "$FIXTURE_CALLS" | grep -Fq -- '-e swim_activate=false'
    else
      grep '^swim|' "$FIXTURE_CALLS" | grep -Fq -- '--tags setup'
    fi
  else
    [[ "$(grep '^swim|' "$FIXTURE_CALLS")" == 'swim|playbooks/swim.yml' ]]
  fi
  answer="$(bash "$repository/gitops/swim-${environment}.sh" status)"
  grep -Fq "\"rc\": \"${FIXTURE_SWIM_RC:-0}\"" <<<"$answer"
  grep -Fq "\"pre_rc\": \"${FIXTURE_PRE_RC:-0}\"" <<<"$answer"
  grep -Fq "\"finalize_rc\": \"${FIXTURE_FINALIZE_RC:-0}\"" <<<"$answer"
  grep -Fq "\"publish_rc\": \"$expected_publish\"" <<<"$answer"
  [[ "$answer" != *'"notify_rc"'* ]]
  answer="$(bash "$repository/gitops/swim-${environment}.sh" apply "$sha" "$content" "$mode")"
  grep -Fq '"action": "none"' <<<"$answer"
  [[ "$(wc -l <"$FIXTURE_CALLS")" -eq "$expected_calls" ]]
}

run_case campus stage catalyst_center data-models/catalyst-center/swim.yaml
export FIXTURE_SWIM_RC=7
run_case dc full nexus_dashboard data-models/nexus-dashboard/swim.yaml
export FIXTURE_SWIM_RC=0 FIXTURE_PRE_RC=3 FIXTURE_POST_RC=4 FIXTURE_FINALIZE_RC=5
run_case branch full sdwan_manager data-models/sdwan-manager/swim.yaml
export FIXTURE_PRE_RC=0 FIXTURE_POST_RC=0 FIXTURE_FINALIZE_RC=0 FIXTURE_PUBLISH_RC=9
run_case branch stage sdwan_manager data-models/sdwan-manager/swim.yaml
unset SWIM_EVIDENCE_ROOT
export FIXTURE_DELAY=0.5 FIXTURE_CHECK_BUSY=true FIXTURE_PUBLISH_RC=0
run_case campus full catalyst_center data-models/catalyst-center/swim.yaml

retry_case() {
  local environment="$1" mode="$2" model="$3" request_id="$4"
  local sha answer run result calls
  sha="$(git hash-object "$repository/$model")"
  : >"$FIXTURE_CALLS"
  answer="$(bash "$repository/gitops/swim-${environment}.sh" retry "$sha" "$mode" "$request_id")"
  grep -Fq '"action": "started"' <<<"$answer"
  run="$(<"${SWIM_GITOPS_STATE}/${environment}/current")"
  result="${SWIM_GITOPS_STATE}/${environment}/runs/${run}"
  answer="$(bash "$repository/gitops/swim-${environment}.sh" retry "$sha" "$mode" "$request_id")"
  grep -Fq '"action": "busy"' <<<"$answer"
  wait_for_run "${result}.rc"
  if [[ "$mode" == stage ]]; then
    grep '^swim|' "$FIXTURE_CALLS" | grep -Fq -- '--tags setup'
  else
    [[ "$(grep '^swim|' "$FIXTURE_CALLS")" == 'swim|playbooks/swim.yml' ]]
  fi
  calls="$(wc -l <"$FIXTURE_CALLS")"
  answer="$(bash "$repository/gitops/swim-${environment}.sh" retry "$sha" "$mode" "$request_id")"
  grep -Fq '"action": "duplicate"' <<<"$answer"
  [[ "$(wc -l <"$FIXTURE_CALLS")" -eq "$calls" ]]
  answer="$(bash "$repository/gitops/swim-${environment}.sh" retry "$sha" invalid "$request_id")"
  grep -Fq '"action": "error"' <<<"$answer"
  answer="$(bash "$repository/gitops/swim-${environment}.sh" retry "$sha" "$mode" invalid)"
  grep -Fq '"action": "error"' <<<"$answer"
  answer="$(bash "$repository/gitops/swim-${environment}.sh" retry "$sha" "$([[ "$mode" == full ]] && echo stage || echo full)" "$request_id")"
  grep -Fq '"action": "error"' <<<"$answer"
  rm "${result}.worker"
  answer="$(bash "$repository/gitops/swim-${environment}.sh" retry "$sha" "$mode" "$request_id")"
  grep -Fq 'startup is unconfirmed' <<<"$answer"
  [[ "$(wc -l <"$FIXTURE_CALLS")" -eq "$calls" ]]
}

retry_case dc full data-models/nexus-dashboard/swim.yaml 11111111111111111111111111111111
retry_case branch stage data-models/sdwan-manager/swim.yaml 22222222222222222222222222222222
dc_sha="$(git hash-object "$repository/data-models/nexus-dashboard/swim.yaml")"
answer="$(bash "$repository/gitops/swim-dc.sh" retry 0000000000000000000000000000000000000000 full 33333333333333333333333333333333)"
grep -Fq 'recorded applied model' <<<"$answer"
printf 'changed\n' >>"$repository/data-models/nexus-dashboard/swim.yaml"
answer="$(bash "$repository/gitops/swim-dc.sh" retry "$dc_sha" full 44444444444444444444444444444444)"
grep -Fq 'does not match the server model' <<<"$answer"
echo "PASS: three environments, stage/full, failure ordering, original SWIM exit code, separate evidence results, idempotency and environment locking."
