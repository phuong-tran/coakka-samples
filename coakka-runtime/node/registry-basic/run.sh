#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"
# Use the checked-in lock without replacing the reader's local node_modules.
mkdir -p build
cp package.json package-lock.json main.mjs build/
cd build
npm ci --no-audit --no-fund
exec node main.mjs
