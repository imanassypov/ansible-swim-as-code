# Cisco Workflows definitions

Cisco Workflows (Meraki dashboard, Automation) definitions for the GitOps part of this project.
An operator edits a SWIM data model through a form. The change reaches GitHub as a pull request.
After the merge, the dispatcher hands the data models to the scripts in [gitops/](../../gitops/).

| File | Kind | Purpose |
|---|---|---|
| `github-get-file.atomic.json` | Atomic | Reads a file and its blob SHA from a repository |
| `github-create-branch.atomic.json` | Atomic | Creates a branch from the head of another branch |
| `github-update-file.atomic.json` | Atomic | Commits a file to a branch |
| `github-create-pull-request.atomic.json` | Atomic | Opens a pull request |
| `data-model-read.atomic.json` | Atomic | Lists the targets, image ids and current state in a `swim.yaml` |
| `data-model-patch.atomic.json` | Atomic | Changes one target's image or enabled state and keeps the comments |
| `swim-data-model-editor.workflow.json` | Workflow | Operator form: choose a change, review the diff, open a pull request |
| `swim-gitops-dispatcher.workflow.json` | Workflow | Reads the three `swim.yaml` files and calls `gitops/swim-<environment>.sh apply` over SSH |

## Placeholders

The files hold no tenant IDs and no secrets. Replace every placeholder before you import a file.

| Placeholder | Replace with | Used by |
|---|---|---|
| `REPLACE_WITH_GITHUB_TARGET_ID` | ID of the HTTP Endpoint target for `api.github.com`. Starts with `definition_target_`. | Four GitHub atomics, both workflows |
| `REPLACE_WITH_GITHUB_ACCOUNT_KEY_ID` | ID of the HTTP Bearer Authentication account key that holds the GitHub token. Starts with `definition_runtime_user_`. | Four GitHub atomics, both workflows |
| `REPLACE_WITH_SCRIPT_SERVER_TARGET_ID` | ID of the Unix/Linux Endpoint target for the script server. Starts with `definition_target_`. | Dispatcher |
| `REPLACE_WITH_SCRIPT_SERVER_ACCOUNT_KEY_ID` | ID of the Terminal Key-Based Credentials account key for the script server. Starts with `definition_runtime_user_`. | Dispatcher |
| `REPLACE_WITH_REMOTE_ID` | ID of the Automation Remote the script server target uses. 35 characters, no prefix. | Dispatcher |
| `REPLACE_WITH_REMOTE_META_ID` | ID of that Remote's entry under `remotemetas`. Starts with `remote_meta_`. | Dispatcher |

The GitHub token and the SSH private key appear as `*****`. Workflows writes that mask on export.

## Find the IDs in your tenant

1. Create the objects in Workflows under **Automation > Targets**:
   - an HTTP Bearer Authentication account key with a GitHub fine-grained token (Contents: read and write, Pull requests: read and write, Metadata: read)
   - an HTTP Endpoint target for `https://api.github.com` with that account key as its default
   - an Automation Remote that can reach the script server
   - a Terminal Key-Based Credentials account key and a Unix/Linux Endpoint target for the script server, bound to the Remote
2. Create a scratch workflow with one HTTP Request activity on the GitHub target and one Execute Linux/Unix SSH Command activity on the script server target.
3. Export the scratch workflow as JSON.
4. Read the IDs from the export:

| Placeholder | Where it is in the export |
|---|---|
| `REPLACE_WITH_GITHUB_TARGET_ID` | Key under `targets` whose `type` is `web-service.endpoint` |
| `REPLACE_WITH_GITHUB_ACCOUNT_KEY_ID` | `default_runtime_user_id` of that target |
| `REPLACE_WITH_SCRIPT_SERVER_TARGET_ID` | Key under `targets` whose `type` is `terminal.unix_linux_endpoint` |
| `REPLACE_WITH_SCRIPT_SERVER_ACCOUNT_KEY_ID` | `default_runtime_user_id` of that target |
| `REPLACE_WITH_REMOTE_ID` | `ao_remote_id` of that target |
| `REPLACE_WITH_REMOTE_META_ID` | Key under `remotemetas` |

## Fill in the placeholders

Run this from the repository root. It writes import-ready copies outside the repository and leaves the tracked files unchanged.

```bash
GITHUB_TARGET_ID='definition_target_...'
GITHUB_ACCOUNT_KEY_ID='definition_runtime_user_...'
SCRIPT_SERVER_TARGET_ID='definition_target_...'
SCRIPT_SERVER_ACCOUNT_KEY_ID='definition_runtime_user_...'
REMOTE_ID='...'
REMOTE_META_ID='remote_meta_...'

OUT=~/workflows-import
mkdir -p "$OUT"
for f in data-models/workflows/*.json; do
  sed -e "s/REPLACE_WITH_GITHUB_TARGET_ID/$GITHUB_TARGET_ID/g" \
      -e "s/REPLACE_WITH_GITHUB_ACCOUNT_KEY_ID/$GITHUB_ACCOUNT_KEY_ID/g" \
      -e "s/REPLACE_WITH_SCRIPT_SERVER_TARGET_ID/$SCRIPT_SERVER_TARGET_ID/g" \
      -e "s/REPLACE_WITH_SCRIPT_SERVER_ACCOUNT_KEY_ID/$SCRIPT_SERVER_ACCOUNT_KEY_ID/g" \
      -e "s/REPLACE_WITH_REMOTE_ID/$REMOTE_ID/g" \
      -e "s/REPLACE_WITH_REMOTE_META_ID/$REMOTE_META_ID/g" \
      "$f" > "$OUT/$(basename "$f")"
done
grep -l REPLACE_WITH_ "$OUT"/*.json || echo "all placeholders filled"
```

Do not commit the filled-in copies.

## Import

1. Import the six atomics on the **Atomics** tab.
2. Import the two workflows on the **Workflows** tab. Both call `GitHub - Get File`, so the atomics must exist first.
3. Leave **Import as a new workflow (duplicate)** unchecked. The import then replaces an object that has the same ID.

Cisco documents the import dialog in [Import and Export a Workflow](https://documentation.meraki.com/Platform_Management/Workflows/Workflows/Import_and_Export_a_Workflow).

## Lab values to review

These values describe the reference lab. Change them in the JSON or in the Workflows editor.

| Value | Where |
|---|---|
| `imanassypov/ansible-swim-as-code` | Default of the `Repository` input in both workflows |
| `198.18.128.50`, port `22`, user `dcloud` | Script server target and account key in the dispatcher |
| `~/ansible-swim-as-code/gitops` | Default of the `Script Folder` input in the dispatcher |
| `GitHub API`, `github-swim-as-code`, `SWIM Script Server`, `script-server-dcloud` | Display names of the targets and account keys |
| `category_02Q3JWJZSKWMQ7NII1RMc7xi2WDcAAW9SHo` | The `GITHUB UTILITIES` category every file is filed under |

## Test status

- The six atomics and `swim-data-model-editor.workflow.json` were imported and run in one tenant on Python 3.12.3 with PyYAML 6.0.1.
- `swim-gitops-dispatcher.workflow.json` was imported and run by hand in the same tenant. All three scripts answered `none` and no pipeline started.
- A dispatcher run that starts a pipeline has not been tested. Neither has a webhook trigger.
- Import into a second tenant has not been tested. That includes whether the `GITHUB UTILITIES` category ID exists there.
