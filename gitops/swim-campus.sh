#!/usr/bin/env bash
# GitOps entry point for the campus SWIM pipeline (ansible/campus-swim).
# Called by Cisco Workflows over SSH; see _common.sh for the interface.
# stage mode: imports, tags and distributes the image. No reload.
# full mode:  also activates the image. RELOADS the switches.
set -euo pipefail

ENVIRONMENT=campus
ROOT_KEY=catalyst_center
MODEL=data-models/catalyst-center/swim.yaml
PIPELINE=ansible/campus-swim
STAGE_ARGS=(-e swim_activate=false)
FULL_ARGS=()

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/_common.sh"
swim_gitops_main "$@"
