#!/usr/bin/env bash
# Publish one finalized GitOps run without modifying the source checkout.
set -euo pipefail
set +x
umask 077

environment="$1"
run_id="$2"
evidence_root="$3"
state_root="$4"
token_file="$5"

case "$environment" in campus|dc|branch) ;; *) echo "Invalid evidence environment." >&2; exit 1 ;; esac
if [[ ! "$run_id" =~ ^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$ || "$run_id" == *..* ]]; then
  echo "Invalid evidence run identifier." >&2
  exit 1
fi

run_dir="${evidence_root}/${environment}-swim/${run_id}"
state_dir="${state_root}/${environment}/runs"
manifest="${state_dir}/${run_id}.publish.sha256"
files=(swim-pre.json swim-post.json report.html report.md)
# Existing publication attempts remain retryable without changing their sealed artifacts.
if [[ -f "$manifest" && ! -L "$manifest" && ! -e "${run_dir}/report.md" && ! -L "${run_dir}/report.md" ]]; then
  files=(swim-pre.json swim-post.json report.html)
fi
for file in "${files[@]}"; do
  if [[ ! -f "${run_dir}/${file}" || -L "${run_dir}/${file}" ]]; then
    echo "Missing or non-regular evidence file: ${file}" >&2
    exit 1
  fi
done

temporary="$(mktemp -d /tmp/swim-publish.XXXXXXXX)"
trap 'rm -rf -- "$temporary"' EXIT
mkdir -m 700 "${temporary}/snapshot"
for file in "${files[@]}"; do
  cp -- "${run_dir}/${file}" "${temporary}/snapshot/${file}"
done

python3 - "${temporary}/snapshot" "$environment" "$run_id" <<'PY'
import json
import sys
from pathlib import Path

root, environment, run_id = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
try:
    pre = json.loads((root / "swim-pre.json").read_text(encoding="utf-8"))
    post = json.loads((root / "swim-post.json").read_text(encoding="utf-8"))
    valid = (
        isinstance(pre, dict) and isinstance(post, dict)
        and pre.get("schema_version") == post.get("schema_version") == 1
        and pre.get("run_id") == post.get("run_id") == run_id
        and pre.get("environment") == post.get("environment") == environment
        and pre.get("pipeline") == post.get("pipeline") == environment + "-swim"
        and pre.get("phase") == "pre" and post.get("phase") == "post"
        and isinstance(pre.get("controller"), str) and bool(pre["controller"])
        and pre.get("controller") == post.get("controller")
        and pre.get("mode") == post.get("mode") and pre.get("mode") in ("stage", "full")
        and isinstance(post.get("finalized_at"), str) and bool(post["finalized_at"])
        and post.get("pipeline_status") in ("succeeded", "failed")
        and type(post.get("pipeline_rc")) is int
        and (post["pipeline_rc"] == 0) == (post["pipeline_status"] == "succeeded")
    )
except (OSError, UnicodeError, json.JSONDecodeError):
    valid = False
if not valid:
    sys.exit("Evidence is not a matching finalized run.")
PY

(cd "${temporary}/snapshot" && sha256sum "${files[@]}") >"${temporary}/manifest"
(cd "$run_dir" && sha256sum "${files[@]}") >"${temporary}/source-manifest"
if ! cmp -s "${temporary}/manifest" "${temporary}/source-manifest"; then
  echo "Evidence changed while preparing publication; retry after it is stable." >&2
  exit 1
fi
if [[ -e "$manifest" ]]; then
  if [[ ! -f "$manifest" || -L "$manifest" ]] || ! cmp -s "$manifest" "${temporary}/manifest"; then
    echo "Finalized evidence differs from the original publication attempt." >&2
    exit 1
  fi
else
  cp -- "${temporary}/manifest" "$manifest"
  chmod 600 "$manifest"
fi

if [[ ! -f "$token_file" || -L "$token_file" || ! -r "$token_file" ]]; then
  echo "GitHub token file is missing or not a readable regular file." >&2
  exit 1
fi
token_mode="$(stat -c '%a' "$token_file")"
token_owner="$(stat -c '%u' "$token_file")"
if [[ ( "$token_mode" != 400 && "$token_mode" != 600 ) || "$token_owner" != "$(id -u)" ]]; then
  echo "GitHub token file must be owned by the runner and mode 0400 or 0600." >&2
  exit 1
fi
mapfile -t token_lines < "$token_file"
if [[ "${#token_lines[@]}" != 1 || ! "${token_lines[0]}" =~ ^[A-Za-z0-9_-]+$ ]]; then
  echo "GitHub token file must contain one nonempty token line." >&2
  exit 1
fi
unset token_lines

cat >"${temporary}/credential-helper" <<'HELPER'
#!/usr/bin/env bash
set -euo pipefail
set +x
[[ "${1:-}" == get ]] || exit 0
protocol= host=
while IFS='=' read -r key value; do
  [[ -n "$key" ]] || break
  case "$key" in protocol) protocol="$value" ;; host) host="$value" ;; esac
done
[[ "$protocol" == https && "$host" == github.com ]] || exit 1
mapfile -t lines < "$SWIM_GITHUB_TOKEN_FILE"
[[ "${#lines[@]}" == 1 && "${lines[0]}" =~ ^[A-Za-z0-9_-]+$ ]] || exit 1
printf 'username=x-access-token\npassword=%s\n\n' "${lines[0]}"
HELPER
chmod 700 "${temporary}/credential-helper"

git_safe() {
  env -i PATH="$PATH" HOME="$temporary" GIT_CONFIG_NOSYSTEM=1 \
    GIT_CONFIG_GLOBAL="${temporary}/gitconfig" GIT_TERMINAL_PROMPT=0 \
    SWIM_GITHUB_TOKEN_FILE="$token_file" git "$@"
}
git_safe config --global credential.helper "${temporary}/credential-helper"
git_safe config --global http.followRedirects false
git_safe config --global core.hooksPath /dev/null
git_safe config --global user.name "SWIM Evidence"
git_safe config --global user.email "swim-evidence@users.noreply.github.com"

exec 8>"${state_root}/publish.lock"
if ! flock -w 60 8; then
  echo "Timed out waiting for another evidence publisher." >&2
  exit 1
fi

remote="https://github.com/imanassypov/ansible-swim-as-code.git"
destination="evidence/${environment}-swim/${run_id}"
for attempt in 1 2 3; do
  checkout="${temporary}/checkout-${attempt}"
  git_safe init -q --initial-branch=evidence "$checkout"
  git_safe -C "$checkout" remote add origin "$remote"
  remote_rc=0
  git_safe -C "$checkout" ls-remote --exit-code --heads origin refs/heads/evidence >"${temporary}/remote-ref" || remote_rc=$?
  if [[ "$remote_rc" == 0 ]]; then
    git_safe -C "$checkout" fetch -q origin refs/heads/evidence
    git_safe -C "$checkout" checkout -q -B evidence FETCH_HEAD
  elif [[ "$remote_rc" != 2 ]]; then
    echo "Unable to inspect the GitHub evidence branch." >&2
    exit 1
  fi

  if [[ -L "${checkout}/evidence" || -L "${checkout}/evidence/${environment}-swim" || -L "${checkout}/${destination}" ]]; then
    echo "The evidence branch contains a symbolic-link destination." >&2
    exit 1
  fi
  if [[ -e "${checkout}/${destination}" ]]; then
    for file in "${files[@]}"; do
      if [[ ! -f "${checkout}/${destination}/${file}" || -L "${checkout}/${destination}/${file}" ]] ||
        ! cmp -s "${temporary}/snapshot/${file}" "${checkout}/${destination}/${file}"; then
        echo "This run already exists on the evidence branch with different content." >&2
        exit 1
      fi
    done
    echo "Evidence already published for ${environment}-swim/${run_id}."
    exit 0
  fi

  mkdir -p "${checkout}/${destination}"
  for file in "${files[@]}"; do
    cp -- "${temporary}/snapshot/${file}" "${checkout}/${destination}/${file}"
    git_safe -C "$checkout" add -f -- "${destination}/${file}"
    if ! git_safe -C "$checkout" show ":${destination}/${file}" | cmp -s - "${temporary}/snapshot/${file}"; then
      echo "Git changed the staged evidence bytes; refusing publication." >&2
      exit 1
    fi
  done
  git_safe -C "$checkout" commit -q -m "Add ${environment}-swim evidence for ${run_id}"
  if git_safe -C "$checkout" push -q origin HEAD:refs/heads/evidence; then
    echo "Published ${environment}-swim/${run_id} to the evidence branch."
    exit 0
  fi
  echo "Evidence push failed; retrying against the latest branch (attempt ${attempt}/3)." >&2
done

echo "Evidence publication failed after three attempts; local evidence is retained." >&2
exit 1
