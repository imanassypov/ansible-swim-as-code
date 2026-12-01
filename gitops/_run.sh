#!/usr/bin/env bash
# Internal detached worker; the entry script passes the environment lock on fd 9.
set -euo pipefail
umask 077

venv="$1"; workdir="$2"; result="$3"; evidence_vars="$4"
environment="$5"; run_id="$6"; evidence_root="$7"; state_root="$8"; token_file="$9"; shift 9
printf 'started\n' >"${result}.worker"
# shellcheck source=/dev/null
if ! source "${venv}/bin/activate" || ! cd -- "$workdir"; then
  printf 'skipped\n' >"${result}.publish.rc"
  printf '97\n' >"${result}.rc"
  exit 97
fi
pre_rc=0
ansible-playbook playbooks/pre-post-swim-check.yaml -e "$evidence_vars" \
  -e swim_evidence_phase=pre -e swim_evidence_pipeline_status=not_started || pre_rc=$?
printf '%s\n' "$pre_rc" >"${result}.pre.rc"
if ((pre_rc != 0)); then echo "WARNING: pre collection failed (${pre_rc}); SWIM will still run."; fi

echo "+ ansible-playbook playbooks/swim.yml $*"
swim_rc=0
ansible-playbook playbooks/swim.yml "$@" || swim_rc=$?
pipeline_status=failed
if ((swim_rc == 0)); then pipeline_status=succeeded; fi

# These are separate processes: SWIM's tags cannot propagate into collection.
post_rc=0
ansible-playbook playbooks/pre-post-swim-check.yaml -e "$evidence_vars" \
  -e swim_evidence_phase=post -e "swim_evidence_pipeline_status=${pipeline_status}" || post_rc=$?
printf '%s\n' "$post_rc" >"${result}.post.rc"
if ((post_rc != 0)); then echo "WARNING: post collection failed (${post_rc})."; fi

finalize_rc=0
ansible-playbook -i localhost, ../shared/playbooks/evidence-finalize.yaml -e "$evidence_vars" \
  -e "swim_evidence_pipeline_status=${pipeline_status}" -e "swim_evidence_pipeline_rc=${swim_rc}" \
  -e "swim_evidence_pre_rc=${pre_rc}" -e "swim_evidence_post_rc=${post_rc}" || finalize_rc=$?
printf '%s\n' "$finalize_rc" >"${result}.finalize.rc"
if ((finalize_rc != 0)); then echo "WARNING: evidence finalization failed (${finalize_rc}); inspect this log."; fi
publish_rc=skipped
if ((finalize_rc == 0)); then
  publish_rc=0
  bash "$(dirname -- "${BASH_SOURCE[0]}")/_publish.sh" "$environment" "$run_id" \
    "$evidence_root" "$state_root" "$token_file" || publish_rc=$?
  if ((publish_rc != 0)); then echo "WARNING: evidence publication failed (${publish_rc}); local evidence is retained."; fi
fi
printf '%s\n' "$publish_rc" >"${result}.publish.rc"
printf '%s\n' "$swim_rc" >"${result}.rc"
exit "$swim_rc"
