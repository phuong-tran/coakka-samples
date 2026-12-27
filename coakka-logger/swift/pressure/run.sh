#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
exec swift run --scratch-path build --force-resolved-versions Pressure
