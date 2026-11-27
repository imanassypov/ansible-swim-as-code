#!/usr/bin/env bash
# GitOps entry point for the dc SWIM pipeline (ansible/dc-swim).
# Called by Cisco Workflows over SSH; see _common.sh for the interface.
# stage mode: storage, image, upgrade group and staging. No reload.
# full mode:  also starts the upgrade. RELOADS the switches.
set -euo pipefail

ENVIRONMENT=dc
ROOT_KEY=nexus_dashboard
MODEL=data-models/nexus-dashboard/swim.yaml
PIPELINE=ansible/dc-swim
STAGE_ARGS=(--tags setup)
FULL_ARGS=()

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/_common.sh"
swim_gitops_main "$@"
