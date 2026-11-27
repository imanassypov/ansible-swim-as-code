#!/usr/bin/env bash
# GitOps entry point for the branch SWIM pipeline (ansible/branch-swim).
# Called by Cisco Workflows over SSH; see _common.sh for the interface.
# stage mode: registers and installs the image. No reload.
# full mode:  also activates the image. RELOADS the edges.
set -euo pipefail

ENVIRONMENT=branch
ROOT_KEY=sdwan_manager
MODEL=data-models/sdwan-manager/swim.yaml
PIPELINE=ansible/branch-swim
STAGE_ARGS=(--tags setup)
FULL_ARGS=()

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/_common.sh"
swim_gitops_main "$@"
