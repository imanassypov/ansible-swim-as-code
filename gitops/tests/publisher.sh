#!/usr/bin/env bash
# Linux integration tests against an isolated local bare repository.
set -euo pipefail
source_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
temporary="$(mktemp -d /tmp/swim-publisher-test.XXXXXXXX)"
trap 'rm -rf -- "$temporary"' EXIT
real_git="$(command -v git)"
mkdir -p "$temporary/bin" "$temporary/state/campus/runs" "$temporary/state/dc/runs" "$temporary/evidence"
"$real_git" init -q --bare "$temporary/remote.git"
cat >"$temporary/bin/git" <<STUB
#!/usr/bin/env bash
for arg in "\$@"; do
  if [[ "\$arg" == ls-remote ]]; then
    credentials="\$(printf 'protocol=https\\nhost=github.com\\n\\n' | "$real_git" credential fill)" || exit 1
    [[ "\$credentials" == *'username=x-access-token'* && "\$credentials" == *'password=fixture-token'* ]] || exit 1
    if printf 'protocol=https\\nhost=example.invalid\\n\\n' | "$real_git" credential fill >/dev/null 2>&1; then exit 1; fi
  fi
  if [[ "\$arg" == push && -f "$temporary/fail-push" ]]; then exit 1; fi
  if [[ "\$arg" == push && -f "$temporary/fail-once" ]]; then rm "$temporary/fail-once"; exit 1; fi
done
exec "$real_git" -c "url.file://$temporary/remote.git.insteadOf=https://github.com/imanassypov/ansible-swim-as-code.git" "\$@"
STUB
chmod 700 "$temporary/bin/git"
export PATH="$temporary/bin:$PATH"
token="$temporary/token"
printf 'fixture-token\n' >"$token"
chmod 600 "$token"

make_run() {
  local environment="$1" run="$2" directory="$temporary/evidence/${1}-swim/${2}"
  mkdir -p "$directory"
  printf '{"schema_version":1,"pipeline":"%s-swim","environment":"%s","run_id":"%s","phase":"pre","controller":"fixture","mode":"full"}\n' "$environment" "$environment" "$run" >"$directory/swim-pre.json"
  printf '{"schema_version":1,"pipeline":"%s-swim","environment":"%s","run_id":"%s","phase":"post","controller":"fixture","mode":"full","finalized_at":"fixture","pipeline_status":"failed","pipeline_rc":7}\n' "$environment" "$environment" "$run" >"$directory/swim-post.json"
  printf '<html>%s</html>\n' "$run" >"$directory/report.html"
  printf '# %s\n' "$run" >"$directory/report.md"
}
publish() {
  bash "$source_root/gitops/_publish.sh" "$1" "$2" "$temporary/evidence" "$temporary/state" "$token"
}

make_run campus first
publish campus first
for file in swim-pre.json swim-post.json report.html report.md; do
  "$real_git" --git-dir="$temporary/remote.git" show "evidence:evidence/campus-swim/first/$file" |
    cmp -s - "$temporary/evidence/campus-swim/first/$file"
done
before="$("$real_git" --git-dir="$temporary/remote.git" rev-parse refs/heads/evidence)"
publish campus first
[[ "$before" == "$("$real_git" --git-dir="$temporary/remote.git" rev-parse refs/heads/evidence)" ]]

make_run campus legacy
rm "$temporary/evidence/campus-swim/legacy/report.md"
(cd "$temporary/evidence/campus-swim/legacy" && sha256sum swim-pre.json swim-post.json report.html) \
  >"$temporary/state/campus/runs/legacy.publish.sha256"
publish campus legacy
publish campus legacy
"$real_git" --git-dir="$temporary/remote.git" cat-file -e evidence:evidence/campus-swim/legacy/report.html
if "$real_git" --git-dir="$temporary/remote.git" cat-file -e evidence:evidence/campus-swim/legacy/report.md 2>/dev/null; then
  echo "Legacy evidence unexpectedly gained a Markdown report" >&2; exit 1
fi
make_run campus missing-markdown
rm "$temporary/evidence/campus-swim/missing-markdown/report.md"
if publish campus missing-markdown; then echo "Missing Markdown was accepted" >&2; exit 1; fi

make_run campus second
make_run dc third
publish campus second >"$temporary/campus.log" 2>&1 & first_pid=$!
publish dc third >"$temporary/dc.log" 2>&1 & second_pid=$!
wait "$first_pid"
wait "$second_pid"
"$real_git" --git-dir="$temporary/remote.git" cat-file -e evidence:evidence/campus-swim/second/report.html
"$real_git" --git-dir="$temporary/remote.git" cat-file -e evidence:evidence/dc-swim/third/report.html

make_run campus retry-once
touch "$temporary/fail-once"
publish campus retry-once
"$real_git" --git-dir="$temporary/remote.git" cat-file -e evidence:evidence/campus-swim/retry-once/report.html

printf 'changed\n' >>"$temporary/evidence/campus-swim/first/report.html"
if publish campus first; then echo "Changed evidence was accepted" >&2; exit 1; fi
mkdir -p "$temporary/other-state/campus/runs"
head_before_conflict="$("$real_git" --git-dir="$temporary/remote.git" rev-parse refs/heads/evidence)"
if bash "$source_root/gitops/_publish.sh" campus first "$temporary/evidence" "$temporary/other-state" "$token"; then
  echo "A conflicting published run was overwritten" >&2; exit 1
fi
[[ "$head_before_conflict" == "$("$real_git" --git-dir="$temporary/remote.git" rev-parse refs/heads/evidence)" ]]
make_run campus markdown-conflict
publish campus markdown-conflict
printf 'changed\n' >>"$temporary/evidence/campus-swim/markdown-conflict/report.md"
if publish campus markdown-conflict; then echo "Changed Markdown was accepted" >&2; exit 1; fi
make_run campus offline
touch "$temporary/fail-push"
if publish campus offline; then echo "A failed push was accepted" >&2; exit 1; fi
rm "$temporary/fail-push"
publish campus offline
mkdir -p "$temporary/project/gitops" "$temporary/home"
cp "$source_root"/gitops/{_common.sh,_publish.sh,swim-campus.sh} "$temporary/project/gitops/"
printf '0\n' >"$temporary/state/campus/runs/offline.finalize.rc"
result="$(HOME="$temporary/home" SWIM_GITOPS_STATE="$temporary/state" \
  SWIM_EVIDENCE_ROOT="$temporary/evidence" SWIM_GITHUB_TOKEN_FILE="$token" \
  bash "$temporary/project/gitops/swim-campus.sh" publish offline)"
[[ "$result" == *'"action": "published"'* ]]
[[ "$(<"$temporary/state/campus/runs/offline.publish.rc")" == 0 ]]

make_run campus automatic
mkdir -p "$temporary/venv/bin" "$temporary/workdir"
cat >"$temporary/venv/bin/activate" <<'STUB'
export PATH="${venv}/bin:${PATH}"
STUB
cat >"$temporary/venv/bin/ansible-playbook" <<'STUB'
#!/usr/bin/env bash
case "$1" in playbooks/swim.yml) exit 7 ;; esac
exit 0
STUB
chmod 700 "$temporary/venv/bin/ansible-playbook"
runner_rc=0
bash "$source_root/gitops/_run.sh" "$temporary/venv" "$temporary/workdir" \
  "$temporary/state/campus/runs/automatic" '{}' campus automatic \
  "$temporary/evidence" "$temporary/state" "$token" || runner_rc=$?
[[ "$runner_rc" == 7 ]]
[[ "$(<"$temporary/state/campus/runs/automatic.rc")" == 7 ]]
[[ "$(<"$temporary/state/campus/runs/automatic.publish.rc")" == 0 ]]
"$real_git" --git-dir="$temporary/remote.git" cat-file -e evidence:evidence/campus-swim/automatic/report.html
"$real_git" --git-dir="$temporary/remote.git" cat-file -e evidence:evidence/campus-swim/automatic/report.md

make_run campus badtoken
chmod 644 "$token"
if publish campus badtoken; then echo "An exposed token file was accepted" >&2; exit 1; fi
chmod 600 "$token"
printf 'invalid\ntoken\n' >"$token"
if publish campus badtoken; then echo "A multiline token was accepted" >&2; exit 1; fi
printf 'fixture-token\n' >"$token"
if publish campus ../escape; then echo "An invalid run was accepted" >&2; exit 1; fi
echo "PASS: exact publication, Git credential restrictions, idempotency, concurrency, retry, token validation, and identity validation."
