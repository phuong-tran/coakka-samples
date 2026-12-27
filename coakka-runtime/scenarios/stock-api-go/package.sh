#!/usr/bin/env bash
# Build a movable application directory for the current Go host.
set -euo pipefail
project="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../../../scripts/sample-utils.sh
source "$project/../../../scripts/sample-utils.sh"
coakka_prepare_go
if [[ "$#" -gt 1 ]]; then
  coakka_die 'Usage: bash package.sh [new-output-directory]'
fi
destination="${1-$project/build/stock-api-go}"
if [[ -z "$destination" || -e "$destination" || -L "$destination" ]]; then
  coakka_die 'Choose a new output directory. Existing bundles are left untouched.'
fi
if [[ -z "${COAKKA_HTTP_SDK:-}" || ! -f "$COAKKA_HTTP_SDK/include/coakka/http/host.h" ]]; then
  coakka_die 'Set COAKKA_HTTP_SDK to the extracted HTTP SDK 2.5.0 directory first.'
fi
sdk="$(cd "$COAKKA_HTTP_SDK" && pwd -P)"
platform="$(go env GOOS)/$(go env GOARCH)"
if [[ "$platform" != "$(go env GOHOSTOS)/$(go env GOHOSTARCH)" ]]; then
  coakka_die 'Build on the target system with a matching Go toolchain.'
fi
target="$(coakka_go_target "$platform")"

# Resolve HTTP alongside the executable. Never write the build machine's
# absolute SDK path into the runtime search path.
executable=stock-api-go
case "$platform" in
  darwin/*)
    http="$sdk/lib/libcoakka_http_host.1.dylib"
    extension=dylib
    search_path='-r=@executable_path'
    ;;
  linux/*)
    http="$sdk/lib/libcoakka_http_host.so.1"
    extension=so
    search_path="-r=\$ORIGIN"
    ;;
  windows/*)
    http="$sdk/bin/coakka_http_host.dll"
    extension=dll
    search_path=''
    executable=stock-api-go.exe
    ;;
esac
coakka_require_file "$http" "Check the SDK for $target."
flags_root="$sdk"
if [[ "$platform" == windows/* ]]; then
  flags_root="$(cygpath -m "$sdk")"
fi
export CGO_CFLAGS="\"-I$flags_root/include\""
export CGO_LDFLAGS="\"-L$flags_root/lib\""

parent="$(dirname "$destination")"
mkdir -p "$parent"
parent="$(cd "$parent" && pwd -P)"
destination="$parent/$(basename "$destination")"
stage="$(mktemp -d "$parent/.stock-api-go.XXXXXX")"
trap 'rm -rf "$stage"' EXIT
trap 'exit 1' HUP INT TERM
cd "$project"
go mod download
go mod verify
module_dir() {
  go list -mod=readonly -m -f '{{.Dir}}' "github.com/phuong-tran/$1"
}
logger="$(module_dir coakka-logger-go)"
library="libcoakka_logger_core-1.2.1+f50756ebff0d.$extension"
coakka_require_file "$logger/native/$target/$library" "Check Logger v1.2.6 for $target."
cp "$logger/native/$target/$library" "$stage/"
cp -L "$http" "$stage/"
go build -mod=readonly -trimpath -ldflags "-X main.packagedLogger=$library $search_path" -o "$stage/$executable" .

# Keep each published license and notice with the code it covers.
copy_terms() {
  local source="$1" label="$2" file
  mkdir -p "$stage/licenses/$label"
  for file in LICENSE NOTICE NATIVE-LICENSE.md PACKAGE-LICENSE.md; do
    if [[ -f "$source/$file" ]]; then
      cp "$source/$file" "$stage/licenses/$label/"
    fi
  done
}
copy_terms "$project/../../.." samples
copy_terms "$logger" logger
copy_terms "$(module_dir coakka-runtime-go/v3)" runtime
copy_terms "$(module_dir coakka-http-runtime-go/v2)" http
copy_terms "$sdk/share/licenses/coakka-http-runtime" http-sdk
goroot="$(go env GOROOT)"
# Homebrew installs Go's license next to libexec.
go_license="${GO_LICENSE_FILE:-$goroot/LICENSE}"
if [[ -z "${GO_LICENSE_FILE:-}" && ! -f "$go_license" && "$goroot" == */libexec ]]; then
  go_license="$goroot/../LICENSE"
fi
coakka_require_file "$go_license" 'Set GO_LICENSE_FILE to the LICENSE from your Go distribution.'
cp "$go_license" "$stage/licenses/Go-LICENSE"
mv "$stage" "$destination"
printf 'Run the bundled sample with %q\n' "$destination/$executable"
