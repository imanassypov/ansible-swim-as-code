# Cisco Workflows definitions

Cisco Workflows (Meraki dashboard, Automation) definitions for the GitOps part of this project.
An operator edits a SWIM data model through a form. The change reaches GitHub as a pull request.
After the merge, the dispatcher hands the data models to the scripts in [gitops/](../../gitops/).

For initial setup or a tenant reset, create the Remote, account keys and
targets below, then run [prepare_import.py](prepare_import.py) to discover
their references and generate import-ready JSON files. No scratch workflow
is required.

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
| `swim-retry.workflow.json` | Workflow | Reviews and retries an unchanged model without a pull request |

## Rebuild after a tenant reset

The nine JSON files preserve the workflow logic and dependency IDs. They
also include the category definitions, target definitions and masked
account-key definitions needed by each workflow. They are **not a complete
tenant backup**: credentials, Remote enrollment, webhooks and rules must be
recreated separately using the settings below. Webhook/rule settings below
are manual recreation definitions, not additional importable workflow JSON.

The tracked files are the reusable source. The gitignored
[imanassypov-workflows/](imanassypov-workflows/) copies contain the previous
tenant's actual object references; do not reuse those references after a
reset. Regenerate the populated copies with the new tenant's IDs.

### Before resetting

- Preserve these nine definitions and this README outside the tenant.
- Ensure the GitHub token and the script-server SSH private key are available
  in secure storage outside this repository. The exported `*****` values
  cannot recover either secret. If a credential is lost, create a replacement
  and, for SSH, authorize its public key on the server.
- Keep the script server, its Ansible vaults, images, repository, and
  `~/.swim-gitops/` and the repository's `swim-evidence/` state intact. A Workflows tenant reset does not require a
  CML rebuild or importing any fabric day-1 configuration.
- Record the Remote deployment location and arrange a maintenance window
  for replacing its registration. Do not assume the old tenant's Remote
  package or registration will work in the reset tenant.

### Recreation order

1. Create a new Automation Remote and enroll its deployment in the new
   tenant.
2. Create the two account keys and two targets described below.
3. Run the [setup collector](#collect-ids-and-prepare-imports) to discover
   the new references and generate import-ready definitions.
4. [Import](#import) all six atomics, then the three parent workflows, preserving
   their definition IDs.
5. Create the Workflows webhook and rule, initially leaving the rule disabled.
6. Update the existing GitHub repository webhook with the new destination URL
   and API key.
7. Run the [post-reset checks](#post-reset-checks), then enable the rule.

### Remote, account keys and targets

| Object | Type | Settings to recreate |
|---|---|---|
| `ansible-swim-as-code` | Automation Remote | Deploy on the script server `198.18.128.50`; reference deployment uses Docker Compose and no proxy. Generate fresh enrollment/configuration in the destination tenant and follow its deployment wizard. |
| `github-swim-as-code` | HTTP Bearer Authentication account key | Supply a GitHub fine-grained token for `imanassypov/ansible-swim-as-code`: Contents read/write, Pull requests read/write, Metadata read. Record its expiry. |
| `GitHub API` | HTTP Endpoint target | HTTPS, host `api.github.com`, port `443`; default account key `github-swim-as-code`; certificate validation enabled. |
| `script-server-dcloud` | Terminal Key-Based Credentials account key | User `dcloud`; supply the private key corresponding to the server's authorized public key. The existing local key is `~/.ssh/script_server_ed25519`. |
| `SWIM Script Server` | Unix/Linux Endpoint target | Host `198.18.128.50`, port `22`, Bash `/bin/bash`; default account key `script-server-dcloud`; bind to the new `ansible-swim-as-code` Remote. |

The [stage bootstrap](../../ansible/0.0-stage-script-server/) ensures Docker
Engine and Compose are installed; it does not enroll or deploy a Remote.
The reference Remote was version 1.4. Use the package supplied by the new
tenant, not a guessed enrollment configuration. Its deployment needs DNS and
outbound connectivity to the endpoints specified by the wizard; the reference
Remote used outbound TCP 5671. It must also reach the SSH target on port 22.
Keep generated deployment packages, registration credentials and private keys
outside this repository.

### Workflows webhook definition

Create under **Automation > Rules > Webhooks**:

| Setting | Value |
|---|---|
| Name | `github-swim-as-code-push` |
| Request Content Type | `application/json` |
| Authentication | Generate a new Workflows webhook API key; copy it into secure storage when shown and record its expiry |
| URL | Use the URL generated by the destination tenant, not the old webhook ID |

The reference URL has the form
`https://us.workflows.meraki.com/webhooks/v2/<webhook-id>`.
The API key is shown on creation or refresh, not recoverable later from its
masked display; refresh it if lost.
GitHub cannot supply a custom authentication header, so the validated lab
configuration places the URL-encoded key in the `api_key` query parameter.
Treat the **entire resulting URL as a secret** and enter it only in GitHub's
webhook settings; do not save it in this folder or commit it.
The reference GitHub deliveries used `Accept: */*` and received HTTP 202.

### Workflows rule definition

Create under **Automation > Rules**, initially disabled:

| Setting | Value |
|---|---|
| Name | `SWIM GitOps - GitHub push` |
| Rule type | Webhook |
| Webhook | The newly created `github-swim-as-code-push` |
| Condition combination | ALL conditions |
| Condition source | Request Body |
| Comparison | Matches wildcard |
| Comparison value | `*refs/heads/main*` |
| Workflow | Imported `SWIM GitOps Dispatcher` |

Bind the Dispatcher inputs as constants:

| Input | Value |
|---|---|
| Repository | `imanassypov/ansible-swim-as-code` |
| Git Branch | `main` |
| Mode | `stage` |
| Script Folder | `~/ansible-swim-as-code/gitops` |

The Dispatcher does not take a webhook-body input: the body is used by the
rule condition, while the workflow reads the merged models from GitHub.
The reference tenant required at least one condition before the rule could
be saved. GitHub's initial ping event does not match this condition; a push
to `main` does.

**Keep Mode set to `stage`.** Campus staging disables activation; DC and
branch staging use `--tags setup`. `full` runs can reload devices.

### GitHub repository webhook definition

In `imanassypov/ansible-swim-as-code`, open **Settings > Webhooks** and update
the existing webhook rather than leaving an obsolete tenant destination
active:

| Setting | Value |
|---|---|
| Payload URL | New Workflows webhook URL with its URL-encoded `api_key` |
| Content type | `application/json` |
| Events | Push events only |
| SSL verification | Enabled |
| Active | Enabled after the destination rule is ready |

The existing lab flow does not verify GitHub webhook signatures and its
GitHub webhook had no signature secret. Merely setting a GitHub Secret field
does not add signature verification to the receiving workflow. The current
authentication is the Workflows API key; do not treat this as a production
webhook-hardening design.

### Post-reset checks

- Confirm the Remote is connected and both targets have their real account
  keys; `*****` is an export mask, not a working credential.
- Confirm every atomic and parent workflow is valid, with no missing
  sub-workflow, category, target or Remote references.
- Run the Editor against the repository and review a proposed change, then
  cancel it. This checks read access, model parsing and the form without
  committing a model change.
- Before testing the Dispatcher, check all three scripts' `status` on the
  server and confirm no upgrade is running. A Dispatcher run in `stage` mode
  can start image staging if a model SHA differs from the recorded baseline;
  it is not a guaranteed dry run.
- When safe, run the Dispatcher manually with `Mode = stage`. If the models
  and saved baselines match, each environment should return `action: none`.
  Otherwise, inspect the returned action and server run log.
- Enable the rule, then test with a controlled push to `main` that leaves the
  three SWIM models unchanged, or redeliver an appropriate previous main push.
  Verify GitHub delivery acceptance, a rule-triggered Dispatcher run, and
  idempotent script results. HTTP 202 alone does not prove the workflow ran.
- After validation, regenerate the gitignored populated copies using the
  new IDs. Preserve the tracked placeholder templates and keep all real
  credentials and webhook URLs outside both sets of definitions.

See Cisco's [Webhooks](https://documentation.meraki.com/Platform_Management/Workflows/Automation_Rules/Webhooks)
and [Webhook Rule](https://documentation.meraki.com/Platform_Management/Workflows/Automation_Rules/Webhook_Rule)
documentation for the UI fields.

## Placeholders

The templates use placeholders for six environment-specific object
references and contain no credential secrets. These are not a single tenant
ID. Replace every placeholder before you import a file.

| Placeholder | Replace with | Used by |
|---|---|---|
| `REPLACE_WITH_GITHUB_TARGET_ID` | ID of the HTTP Endpoint target for `api.github.com`. Starts with `definition_target_`. | Four GitHub atomics, Editor and Dispatcher |
| `REPLACE_WITH_GITHUB_ACCOUNT_KEY_ID` | ID of the HTTP Bearer Authentication account key that holds the GitHub token. Starts with `definition_runtime_user_`. | Four GitHub atomics, Editor and Dispatcher |
| `REPLACE_WITH_SCRIPT_SERVER_TARGET_ID` | ID of the Unix/Linux Endpoint target for the script server. Starts with `definition_target_`. | Dispatcher |
| `REPLACE_WITH_SCRIPT_SERVER_ACCOUNT_KEY_ID` | ID of the Terminal Key-Based Credentials account key for the script server. Starts with `definition_runtime_user_`. | Dispatcher |
| `REPLACE_WITH_REMOTE_ID` | ID of the Automation Remote the script server target uses. 35 characters, no prefix. | Dispatcher |
| `REPLACE_WITH_REMOTE_META_ID` | ID of that Remote's entry under `remotemetas`. Starts with `remote_meta_`. | Dispatcher |

The GitHub token and the SSH private key appear as `*****`. Workflows writes that mask on export.

## Collect IDs and prepare imports

Prerequisites:

1. Create and enroll the Remote, create both account keys and both targets,
   and assign each target its default account key as described above.
2. Obtain the numeric organization ID from the Meraki Dashboard footer.
3. Have a Meraki Dashboard API key available. This is separate from the
   GitHub token and the webhook key. Cisco currently requires full
   organization access for Workflows API use, even for this read-only
   collector. See [API Usage](https://documentation.meraki.com/Platform_Management/Workflows/Workflows/API_Usage).
4. Use Python 3.9 or newer; no additional packages are needed.

Run from the repository root in an interactive terminal:

```bash
python3 data-models/workflows/prepare_import.py \
  --organization-id YOUR_NUMERIC_ORGANIZATION_ID \
  --output ~/workflows-import
```

The script prompts for the API key without echoing it; it does not accept
the key as a command-line argument, write it to disk, or print API response
bodies. HTTPS certificate verification stays enabled, and redirects are
rejected to avoid forwarding credentials. No certificate data is embedded
or loaded from project files; the standard HTTPS trust store is used.

The collector makes only GET requests to the documented `/v1/targets`,
`/v1/targets/<target-id>`, `/v1/runtime_users` and `/v1/remotes` endpoints
under `https://api.meraki.com/api/automate/organizations/<organization-id>`.
It finds the two targets by exact name, follows their default account-key
references, reads the server target's `ao_remote_id`, and selects the
Remote metadata by exact name. Override names when necessary:

```bash
python3 data-models/workflows/prepare_import.py \
  --organization-id YOUR_NUMERIC_ORGANIZATION_ID \
  --github-target "GitHub API" \
  --server-target "SWIM Script Server" \
  --remote-name "ansible-swim-as-code" \
  --output ~/workflows-import-new
```

Missing/duplicate objects, incorrect types, invalid references, API failures
and unexpected response shapes stop setup with a nonzero exit status.
The published schema describes lists for targets/account keys and a
singleton for Remote metadata; the collector accepts either a singleton
Remote definition or a list of Remote definitions, not guessed wrappers.

The API schema does not document a reliable relationship between the
Remote metadata object and the target's runtime Remote ID. **Verify in the
UI that the uniquely named Remote metadata selected by `--remote-name`
corresponds to the Remote bound to the script-server target.** The script
does not infer this association from similar-looking IDs.

Output is nine populated JSON definitions in a **new directory outside
the repository**, with directory mode 0700 and file mode 0600. Existing
output directories are never overwritten. The tracked templates and the
old gitignored tenant copies are unchanged. API response properties are
not copied into output, so any returned credential secrets are excluded;
the templates' `*****` masks remain.

Review the reference lab target/Remote settings in the generated files
against the objects you created; the collector substitutes references,
not arbitrary configuration changes. Remote metadata in JSON does not
enroll a running Remote. Import the generated files using the order below.
Do not commit the filled-in copies.

## Environment selection

The Editor starts with a single-choice **Choose SWIM Environment** prompt:
`campus`, `dc` (data center), or `branch`. These values come from the supplied
SWIM Environment Selector table's `optionValue` column and are stored as a
local options array using the same dropdown pattern as the target/image form.
The path-resolution activity reads `prompt_response.Environment`, validates
it against the three supported environments, and selects the corresponding
data model before any GitHub read.

There is no free-text Environment run input or editable selector-table input.
This is an initial workflow prompt, not a native Enum on the launch dialog.
Re-import the Editor by ID (without duplicating it) and complete the environment
prompt before the existing target/image and review prompts. Live prompt
behavior must be verified after import.

## String input editing

String inputs use Data Type **String** and String Type **Text**. The exported
setting is `"variable_string_format": "text"` in the variable's `properties`;
`"type": "datatype.string"` alone does not select the text editing experience.
All string inputs in the six atomics and three parent workflows explicitly set
this format. Output and local variables retain their existing formats.

Re-import the updated definitions into an existing tenant, replacing by ID
rather than importing duplicates. Then open a fresh run dialog and verify its
string inputs default to Text without manually switching from JSON. The Editor
and Dispatcher inputs use the same setting as the atomics.

## Import

1. Import the six atomics on the **Atomics** tab.
2. Import the three workflows on the **Workflows** tab. The Editor references
   all six atomics; the Dispatcher references `GitHub - Get File`; Retry
   references `GitHub - Get File` and `Data Model - Read`.
3. Leave **Import as a new workflow (duplicate)** unchecked to preserve the
   definition IDs referenced by the parent workflows. The import replaces
   any existing object with the same ID; check before overwriting an object.
4. Each JSON includes the `GITHUB UTILITIES` category definition. If the
   destination importer reports a category/integration issue, resolve it
   using the destination tenant's integration setup or an exported category
   definition; do not invent IDs or assume display names alone are sufficient.

Cisco documents the import dialog in [Import and Export a Workflow](https://documentation.meraki.com/Platform_Management/Workflows/Workflows/Import_and_Export_a_Workflow).

## Lab values to review

These values describe the reference lab. Change them in the JSON or in the Workflows editor.

| Value | Where |
|---|---|
| `imanassypov/ansible-swim-as-code` | Default of the `Repository` input in the three workflows |
| `198.18.128.50`, port `22`, user `dcloud` | Script server target and account key in the Dispatcher |
| `~/ansible-swim-as-code/gitops` | Dispatcher `Script Folder` input and Retry command path |
| `GitHub API`, `github-swim-as-code`, `SWIM Script Server`, `script-server-dcloud` | Display names of the targets and account keys |
| `category_02Q3JWJZSKWMQ7NII1RMc7xi2WDcAAW9SHo` | The `GITHUB UTILITIES` category every file is filed under |

## Retry an unchanged model

Run **SWIM Retry** manually and select the environment and mode. The mode
options list `full` first; an empty selection resolves to `full`. **Full can
reload devices**; choose `stage` to stage only. Review the model summary,
blob SHA and resolved mode, then explicitly select `start retry`. Cancelling
starts nothing. No model is edited and no pull request is created.

The workflow re-reads GitHub after approval and refuses a changed model.
The runner also requires the GitHub SHA to match both its recorded applied
SHA and the server's model, and refuses while that environment is busy.
Each submission has a unique request ID; duplicate or uncertain submissions
must be inspected before starting another run. A `started` response confirms
the worker started, not that the upgrade succeeded. Check the matching
`gitops/swim-<environment>.sh status`, controller and evidence for the result.
The mode dropdown and import have not yet been verified in a live tenant;
verify its displayed default before using it.

## GitOps evidence orchestration

The three [runner entry points](../../gitops/) now execute:

1. `playbooks/pre-post-swim-check.yaml`, phase `pre`.
2. The existing `playbooks/swim.yml` with its original stage/full arguments.
3. The standalone check again, phase `post`, even if SWIM failed.
4. A local-only finalizer that records exit codes and renders HTML.
5. Publication of the finalized report and snapshots to GitHub's `evidence`
   branch by the same runner, not by a Workflows Publisher.

All phases share the GitOps run ID. Pre and post independently select the
current model's devices through their controller. In `stage` mode, post is
explicitly `not_run` and performs no controller collection. Running a SWIM
playbook directly does not add these steps.

Evidence failures warn but do not prevent SWIM or replace its exit code.
The runner's `status` action reports the SWIM result and separate `pre_rc`,
`post_rc`, `finalize_rc` and `publish_rc` values. `publish_rc` is `skipped`
if finalization failed. Zero process exit codes do not certify
complete observations or device health; inspect the JSON/report statuses.
The finalizer preserves existing pre observations and explicitly represents
missing phases rather than inventing results.

Snapshots live in the ignored project directory at
`~/ansible-swim-as-code/swim-evidence/<environment>-swim/<run-id>/`. Set `SWIM_EVIDENCE_ROOT` in
the runner environment or `~/.swim-gitops/config` to change this root.
Each new run contains `swim-pre.json`, `swim-post.json`, `report.html` and `report.md`;
directories are private and files are mode 0600. Both reports are updated
after pre, post and finalization. They summarize recorded check results and
show before/after output side by side. Highlighting marks lines absent from
the other output; raw differences caused only by ordering or repeated lines
may not be highlighted. GitHub Markdown wraps long lines and expands tabs
for side-by-side viewing; the JSON snapshots retain the original output.
Changes are observations, not health verdicts.
No web endpoint is configured. To view a
report locally, copy the desired file over SSH, for example:

```bash
scp -i ~/.ssh/script_server_ed25519 \
  'dcloud@198.18.128.50:~/ansible-swim-as-code/swim-evidence/campus-swim/<run-id>/report.html' .
```

Replace `<run-id>` with the ID from `gitops/swim-campus.sh status`. Reports
contain operational inventory, topology and command output; protect local copies.
The `swim-evidence/` folder is ignored by Git and excluded from stage sync;
back it up separately. Existing reports from the old `~/.swim-evidence/`
location can be copied into the corresponding pipeline folders. Old publication
queues and completion records are not used by the new runner.

### GitHub evidence publication

On the script server, place a fine-grained GitHub token in the private file
`~/.swim-gitops/github-token`, owned by the runner account and mode **0600**
or **0400**. Set `SWIM_GITHUB_TOKEN_FILE` in `~/.swim-gitops/config` to use
another private file. The token must have access to this repository with
Contents read/write and Metadata read permissions. Create and rotate it
outside the checkout; never put it in a URL, command argument, Git config,
source file or log. A repository-scoped token can write more than the
`evidence` branch: protect `main` with appropriate GitHub branch rules.

The runner uses an isolated temporary Git checkout and publishes exactly:

```text
evidence/<environment>-swim/<run-id>/
  swim-pre.json
  swim-post.json
  report.html
  report.md
```

The repository is `imanassypov/ansible-swim-as-code`. If `evidence` does not
exist, the first publication creates an orphan branch containing only the
run artifacts. Different environments serialize their local Git operations;
pushes are non-force and retry against a newly read head. Publication does
not change `main` and its push does not match the main-push rule. Existing
run paths are never overwritten with different content. A private SHA-256
manifest records the finalized bytes for retries; if they change, publication
fails rather than silently publishing different data.

Finalization and publication are attempted even when SWIM fails, but
publication is skipped if finalization fails. A publication failure leaves
the original SWIM exit code and local evidence intact. After correcting the
problem, retry the same finalized run:

```bash
~/ansible-swim-as-code/gitops/swim-campus.sh publish <run-id>
```

Use the matching environment script and run ID. The retry refuses a running
pipeline or a run without successful finalization; it does not rerun SWIM.
Existing historical reports are not automatically published. Reports contain
operational details; review repository visibility before publishing. GitHub
renders `report.md` directly; download `report.html` to view it. Previously
sealed publication attempts without Markdown remain retryable with their
original three artifacts; historical runs are not backfilled automatically.

## Test status

- The six atomics and `swim-data-model-editor.workflow.json` were imported and run in one tenant on Python 3.12.3 with PyYAML 6.0.1.
- `swim-gitops-dispatcher.workflow.json` was imported and run by hand in the same tenant. All three scripts answered `none` and no pipeline started.
- On 2026-11-27, merging PR #4 triggered the GitHub webhook, Workflows rule,
  Dispatcher and DC image staging end to end. The DC run started about
  three seconds after the webhook event arrived.
- Import into a reset/second tenant has not been tested, including category
  handling and new Remote enrollment. The recreation guide is not evidence
  of a completed fresh-tenant restore.
- The setup collector is covered by local fixture tests, including ID
  resolution, complete rendering, missing/ambiguous objects and API failures.
  Live API discovery has not been tested with a destination tenant's
  Dashboard API key.
- The Retry definition and mode dropdown have not been imported or exercised
  in a tenant; isolated runner and definition tests do not establish live UI
  behavior.
- Isolated Linux runner tests cover all three environments, stage/full
  arguments, failed SWIM followed by post collection, separate evidence
  errors and idempotency. No actual upgrade commands run in those tests.
- Native Ansible regressions cover missing-phase finalization, immutable pre
  evidence, private reports and changed model selections.
