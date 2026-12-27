#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"
mkdir -p build
cp package.json bun.lock main.mjs build/
cd build
bun install --frozen-lockfile
exec bun main.mjs
