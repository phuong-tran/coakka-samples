#!/usr/bin/env bash
# Install the native SDK published with the Go v2.5.1 release.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$here/sample-utils.sh"
if [[ $# != 1 || -z "$1" ]]; then
  coakka_die 'Usage: bash scripts/install-go-http-sdk.sh NEW_DIRECTORY'
fi
for tool in go curl tar; do
  coakka_require_command "$tool" "Install $tool and try again."
done
if command -v sha256sum >/dev/null; then
  verify=(sha256sum -c)
elif command -v shasum >/dev/null; then
  verify=(shasum -a 256 -c)
else
  coakka_die 'Install sha256sum or shasum to verify the SDK archive.'
fi

target="$(coakka_go_target "$(go env GOOS)/$(go env GOARCH)")"
archive="coakka-http-runtime-native-2.5.0-${target}.tar.gz"
url="https://github.com/phuong-tran/coakka-http-runtime-go/releases/download/v2.5.1/$archive"

# Unpack only after verification and leave existing installations alone.
destination="$1"
if [[ -e "$destination" || -L "$destination" ]]; then
  coakka_die 'Choose a new SDK directory or point COAKKA_HTTP_SDK at the existing installation.'
fi
parent="$(dirname "$destination")"
mkdir -p "$parent"
stage="$(mktemp -d "$parent/.coakka-http-sdk.XXXXXX")"
trap 'rm -rf "$stage"' EXIT
trap 'exit 1' HUP INT TERM
(
  cd "$stage"
  curl -fsSL --retry 2 --connect-timeout 10 --max-time 120 -o "$archive" "$url"
  awk -v archive="$archive" '$2 == archive { print }' "$here/go-http-sdk.sha256" > checksum
  test -s checksum
  "${verify[@]}" checksum
  mkdir sdk
  tar -xzf "$archive" -C sdk
  test -f sdk/include/coakka/http/host.h
  test -d sdk/lib
)
mv "$stage/sdk" "$destination"
printf 'HTTP SDK 2.5.0 installed. Run this in Bash:\nexport COAKKA_HTTP_SDK=%q\n' "$(cd "$destination" && pwd -P)"
