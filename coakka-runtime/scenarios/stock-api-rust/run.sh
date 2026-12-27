#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
if [[ ! -f build/coakka-logger-rs/Cargo.toml ]]; then
  echo 'Run bash prepare.sh in stock-api-rust first.' >&2
  exit 1
fi
# Cargo supplies the HTTP library search path even when launched from a different directory.
exec cargo run --frozen --quiet --target-dir "${CARGO_TARGET_DIR:-build/target}" -- "$@"
