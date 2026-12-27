#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"
# Keep the generated preload bundle and browser profile inside this sample.
mkdir -p build/browser-data
cp package.json package-lock.json main.mjs lifecycle.mjs index.html preload.cjs renderer.js build/
cd build
npm ci --no-audit --no-fund
exec npm start -- --sample-data-dir "$PWD/browser-data"
