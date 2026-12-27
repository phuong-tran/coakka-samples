#!/usr/bin/env bash
# Install the Logger path dependency before Cargo resolves the other two products.
set -euo pipefail
project="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd "$project/../../.." && pwd)"
source "$root/scripts/resolve-artifact.sh"

cd "$project"
mkdir -p build
stage="$(mktemp -d "$project/build/.logger.XXXXXX")"
trap 'rm -rf "$stage"' EXIT
trap 'exit 1' HUP INT TERM

release="logger/rust/releases/1.2.1+f50756ebff0d/coakka-logger-rs-1.2.1.tar.gz"
sha256="142857bb805eab08da5d9243b6ddb2de2043329eb57a59572c8360b422463a14"
archive="$(coakka_resolve_pinned_artifact "${COAKKA_PUBLISH_ROOT:-$root/../coakka-publish}" \
  "$release" "$stage/logger.tar.gz" "$sha256")"

mkdir "$stage/logger"
tar -xzf "$archive" --strip-components 1 -C "$stage/logger"
test -f "$stage/logger/Cargo.toml"
# Logger resolves its native library relative to this directory at compile time.
# Leave the source and native files in place for subsequent runs.
if [[ -e build/coakka-logger-rs || -L build/coakka-logger-rs ]]; then
  if ! diff -qr "$stage/logger" build/coakka-logger-rs; then
    echo 'The existing Logger directory differs from the verified archive.' >&2
    exit 1
  fi
else
  mv "$stage/logger" build/coakka-logger-rs
fi

cargo build --locked --target-dir "${CARGO_TARGET_DIR:-build/target}"
