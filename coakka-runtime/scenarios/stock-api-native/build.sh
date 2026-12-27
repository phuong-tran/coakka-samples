#!/usr/bin/env bash
# Build from the public archives. No source checkout of a Core is needed.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
source "$root/scripts/resolve-artifact.sh"
source "$root/coakka-runtime/scripts/sample-metadata.sh"

case "$(uname -s):$(uname -m)" in
  Darwin:arm64)
    platform=macos-aarch64
    export SDKROOT="${SDKROOT:-$(xcrun --sdk macosx --show-sdk-path)}"
    export CC="${CC:-$(xcrun --sdk macosx --find clang)}"
    export CXX="${CXX:-$(xcrun --sdk macosx --find clang++)}"
    ;;
  Linux:aarch64 | Linux:arm64) platform=linux-aarch64 ;;
  Linux:x86_64 | Linux:amd64) platform=linux-x86_64 ;;
  *)
    echo 'Use an Apple silicon Mac, Linux ARM64 or Linux x86-64.' >&2
    exit 1
    ;;
esac

build="${COAKKA_STOCK_NATIVE_BUILD:-$here/build}"
mkdir -p "$build"
build="$(cd "$build" && pwd)"
publish="${COAKKA_PUBLISH_ROOT:-$root/../coakka-publish}"
archives="$build/archives"
mkdir -p "$archives"
runtime="$(coakka_resolve_pinned_artifact "$publish" "$COAKKA_RUNTIME_NATIVE_ARTIFACT" \
  "$archives/coakka-runtime-native-v2-3.4.tar.gz" "$COAKKA_RUNTIME_NATIVE_SHA256")"
logger_rel='logger/native/releases/1.2.1+f50756ebff0d/coakka-logger-native-1.2.1.tar.gz'
logger="$(coakka_resolve_pinned_artifact "$publish" "$logger_rel" \
  "$archives/coakka-logger-native-1.2.1.tar.gz" \
  6411abdc74749e48efbe3385f3be6cb280625c42659ec739a1f35e5d48bdf9f3)"

# C and C++ use the same native HTTP release as Go, without a Go toolchain.
http="${COAKKA_HTTP_SDK:-}"
if [[ -z "$http" ]]; then
  artifact="coakka-http-runtime-native-2.5.0-$platform.tar.gz"
  sha="$(awk -v file="$artifact" '$2==file {print $1}' "$root/scripts/go-http-sdk.sha256")"
  coakka_validate_sha256 "$sha"
  url="https://github.com/phuong-tran/coakka-http-runtime-go/releases/download/v2.5.1"
  curl -fsSL --connect-timeout 10 --max-time 120 --retry 2 -o "$archives/$artifact" "$url/$artifact"
  coakka_verify_artifact_sha256 "$archives/$artifact" "$artifact" "$sha"
  http="$build/http"
  mkdir -p "$http"
  tar -xzf "$archives/$artifact" -C "$http"
fi
http="$(cd "$http" && pwd)"
tar -xzf "$runtime" -C "$build"
tar -xzf "$logger" -C "$build"
cmake -S "$here" -B "$build" -DCMAKE_BUILD_TYPE=Release \
  -DCoAkkaHttpHost_DIR="$http/lib/cmake/CoAkkaHttpHost" \
  -DCoAkkaRuntimeNativeV2_DIR="$build/coakka-runtime-native-v2-3.4/cmake" \
  -DCoAkkaLoggerNative_DIR="$build/coakka-logger-native-1.2.1/cmake"
cmake --build "$build" --config Release
