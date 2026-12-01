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
| `swim-evidence-publisher.workflow.json` | Workflow | Publishes one sealed pre/post/report bundle to the `evidence` branch, then acknowledges its generation |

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
  `~/.swim-gitops/` and `~/.swim-evidence/` state intact. A Workflows tenant reset does not require a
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
4. [Import](#import) all six atomics, then all three parent workflows, preserving
   their definition IDs.
5. Create the Workflows webhook and rule, initially leaving the rule disabled.
6. Update the existing GitHub repository webhook with the new destination URL
   and API key.
7. Run the [post-reset checks](#post-reset-checks), then enable the rule.
8. Recreate the separate [completion webhook](#completion-webhook-publication),
   update its private server configuration, and enable delivery after validation.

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
| `REPLACE_WITH_GITHUB_TARGET_ID` | ID of the HTTP Endpoint target for `api.github.com`. Starts with `definition_target_`. | Four GitHub atomics, all three workflows |
| `REPLACE_WITH_GITHUB_ACCOUNT_KEY_ID` | ID of the HTTP Bearer Authentication account key that holds the GitHub token. Starts with `definition_runtime_user_`. | Four GitHub atomics, all three workflows |
| `REPLACE_WITH_SCRIPT_SERVER_TARGET_ID` | ID of the Unix/Linux Endpoint target for the script server. Starts with `definition_target_`. | Dispatcher, Publisher |
| `REPLACE_WITH_SCRIPT_SERVER_ACCOUNT_KEY_ID` | ID of the Terminal Key-Based Credentials account key for the script server. Starts with `definition_runtime_user_`. | Dispatcher, Publisher |
| `REPLACE_WITH_REMOTE_ID` | ID of the Automation Remote the script server target uses. 35 characters, no prefix. | Dispatcher, Publisher |
| `REPLACE_WITH_REMOTE_META_ID` | ID of that Remote's entry under `remotemetas`. Starts with `remote_meta_`. | Dispatcher, Publisher |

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
   all six atomics; the Dispatcher references `GitHub - Get File`. The
   Publisher uses only native HTTP, JSONPath, SSH and condition activities.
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
| `imanassypov/ansible-swim-as-code` | Default of the `Repository` input in all three workflows |
| `198.18.128.50`, port `22`, user `dcloud` | Script server target and account key in the Dispatcher and Publisher |
| `~/ansible-swim-as-code/gitops` | Dispatcher `Script Folder` input; fixed command prefix in the Publisher's two SSH activities |
| `GitHub API`, `github-swim-as-code`, `SWIM Script Server`, `script-server-dcloud` | Display names of the targets and account keys |
| `category_02Q3JWJZSKWMQ7NII1RMc7xi2WDcAAW9SHo` | The `GITHUB UTILITIES` category every file is filed under |

## GitOps evidence orchestration

The three [runner entry points](../../gitops/) now execute:

1. `playbooks/pre-post-swim-check.yaml`, phase `pre`.
2. The existing `playbooks/swim.yml` with its original stage/full arguments.
3. The standalone check again, phase `post`, even if SWIM failed.
4. A local-only finalizer that records exit codes, renders HTML and queues a
   final immutable bundle.
5. A completion webhook carrying only that run's identity and generation.

All phases share the GitOps run ID. Pre and post independently select the
current model's devices through their controller. In `stage` mode, post is
explicitly `not_run` and performs no controller collection. Running a SWIM
playbook directly does not add these steps.

Evidence failures warn but do not prevent SWIM or replace its exit code.
The runner's `status` action reports the SWIM result and separate `pre_rc`,
`post_rc`, `finalize_rc` and `notify_rc` values. Zero process exit codes do not certify
complete observations or device health; inspect the JSON/HTML statuses.
The finalizer preserves existing pre observations and explicitly represents
missing phases rather than inventing results. `notify_rc` records the initial
delivery attempt (`98` means skipped after failed finalization); success is
not confirmation that GitHub publication has finished.

Snapshots live outside the checkout at
`~/.swim-evidence/<environment>-swim/<run-id>/`. Set `SWIM_EVIDENCE_ROOT` in
the runner environment or `~/.swim-gitops/config` to change this root for
both orchestration and exact retrieval. The CLI is:

```bash
~/ansible-swim-as-code/gitops/swim-evidence.sh get <pipeline> <run-id> <generation>
~/ansible-swim-as-code/gitops/swim-evidence.sh ack <pipeline> <run-id> <generation>
~/ansible-swim-as-code/gitops/swim-evidence.sh notify
```

`get` returns one JSON envelope without removing anything: `ready` contains
the exact three files, `published` means already acknowledged, `superseded`
means the run has a newer finalization, and `error` reports an invalid or
unavailable request. It never substitutes another run or generation.
Validation covers the finalized identity, destination, exact three-file list,
phase metadata, canonical base64 and SHA-256 seal. `ack` is idempotent and renames
only that generation from `.ready.json` to `.published.json`; newer generations
remain queued. Only the publisher should acknowledge successfully uploaded data.
`notify` retries unacknowledged final completions, logging delivery failures
and returning nonzero if any remain. Earlier intermediate/standalone bundles
without a final completion record are not automatically announced.

## Completion webhook publication

The Publisher uses the existing GitHub account key in Workflows. No GitHub
credential is installed on the script server. It writes all three artifacts
in one commit to the dedicated `evidence` branch:

```text
evidence/<campus-swim|dc-swim|branch-swim>/<run-id>/
  swim-pre.json
  swim-post.json
  report.html
```

The branch must exist before running the Publisher; the reference repository's
`evidence` branch is initialized separately from the source history. The
Publisher never creates/resets it and never updates `main`. Download
`report.html` to view it; GitHub's file viewer is not an HTML hosting service.
Artifacts contain approved operational inventory, topology and command data.
Review repository visibility and the completed runs before enabling publication.

The detached runner sends a completion event after finalization. The Publisher
validates its identifiers using native JSONPath before SSH, reads the GitHub
head, then retrieves **one exact run/generation in one SSH call**, including
both JSON snapshots and HTML. It creates the blobs/tree/commit and advances
the branch without force. **Preserve head-before-retrieval ordering** to
prevent stale overlapping publication. Already-published and superseded
events finish without uploading artifacts.

Only a successful branch update permits the separate acknowledgement call.
HTTP 202 from the webhook is not a publication acknowledgement. Durable
results and completion records remain on the server; it retries notification
until the exact generation has a `.published.json` marker. A failed
Workflows run or GitHub update therefore remains eligible for redelivery.
There is **no scheduled Workflows poller** or upgrade-status polling here.

### Create the completion webhook and rule

Import the updated `SWIM Evidence Publisher`. Create a **separate** webhook
under **Automation > Rules > Webhooks**, with name `swim-run-completed`,
content type `application/json`, and a fresh API key.
Keep the main-push webhook/rule unchanged.
Create this new rule initially disabled:

| Setting | Value |
|---|---|
| Type | Webhook |
| Name | `SWIM Evidence - runner completed` |
| Webhook | The new `swim-run-completed` webhook |
| Condition source | Request Body |
| Comparison | Matches wildcard |
| Comparison value | `*swim.completed*` |
| Workflow | `SWIM Evidence Publisher` |
| Repository input | Constant `imanassypov/ansible-swim-as-code` |
| Completion Event input | Bind to the webhook's **Request Body**, not a constant |

The event is a JSON object with `event: swim.completed`, a `pipeline` of
`campus-swim`, `dc-swim` or `branch-swim`, the `run_id`, and its 64-character
hex `generation`. It contains no command output or credentials. Rules and
webhooks are tenant configuration, not included in the workflow JSON.
Remove/disable any earlier scheduled Publisher rule.

### Configure private server delivery

On the script server, create `~/.swim-gitops/completion-webhook.yml` outside
the checkout, readable only by the runner account (mode **0600** or **0400**):

```yaml
swim_evidence_completion_url: "<authenticated HTTPS completion webhook URL>"
```

Use the tenant-generated URL with its URL-encoded `api_key` query parameter.
Treat the whole URL as a secret: enter it with a secure editor, never in
source files, shell arguments or shared logs. The notifier requires HTTPS
on port 443, a `*.workflows.meraki.com` webhook destination, certificate
validation and no redirects. GitHub credentials remain only in Workflows.
`SWIM_COMPLETION_CONFIG` can point to another private file outside the
checkout; export it from `~/.swim-gitops/config` so both the runner and retry
service inherit it.

The runner makes the first delivery attempt itself. Install the user-level
retry units on the script server, from its repository root:

```bash
install -D -m 0644 gitops/systemd/swim-evidence-notify.service \
  ~/.config/systemd/user/swim-evidence-notify.service
install -D -m 0644 gitops/systemd/swim-evidence-notify.timer \
  ~/.config/systemd/user/swim-evidence-notify.timer
systemctl --user daemon-reload
```

After the webhook/rule and private configuration are ready, enable the completion
rule while leaving the retry timer off. Validate one reviewed completed run:
confirm the three GitHub files and its exact-generation
acknowledgement. A single-run notification can be sent from the repository root
without running SWIM:

```bash
ANSIBLE_ROLES_PATH="$PWD/ansible/shared/roles" \
  ~/tecops-venv/bin/ansible-playbook -i localhost, \
  ansible/shared/playbooks/evidence-notify.yaml \
  -e swim_evidence_environment=dc -e swim_evidence_run_id=REVIEWED_RUN_ID
```

Use the reviewed run's environment and ID. This reads its existing completion
record; it does not create one for an unfinished run. Then enable unattended
redelivery:

```bash
systemctl --user enable --now swim-evidence-notify.timer
systemctl --user list-timers swim-evidence-notify.timer
```

The timer retries pending notifications every five minutes in UTC, including
after a missed interval. It does not query Workflows for completion. For
operation after logout/reboot, an administrator must enable lingering for
the runner account, for example `sudo -A loginctl enable-linger dcloud`.
The units assume the checkout is `~/ansible-swim-as-code`; adjust the service
path if it differs.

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
- Isolated Linux runner tests cover all three environments, stage/full
  arguments, failed SWIM followed by post collection, separate evidence
  errors and idempotency. No actual upgrade commands run in those tests.
- Native Ansible regressions cover missing-phase finalization, immutable pre
  evidence, sealed-bundle validation, exact retrieval, stale/duplicate events,
  retained results after failed notification, and exact-generation acknowledgement.
- The new Publisher's native action references and three-file Git tree/commit
  bodies and completion-identifier validation are checked locally. Live tenant
  import, completion webhook delivery and GitHub publication still require verification.
