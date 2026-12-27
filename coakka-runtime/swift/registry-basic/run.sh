#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"
exec swift run --scratch-path build --force-resolved-versions -c release CoAkkaFirstRun
