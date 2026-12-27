#!/usr/bin/env bash
# Shared by the public Go protocol listeners and Stock API.
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=sample-utils.sh
source "${script_dir}/sample-utils.sh"
project="${1:?Supply the Go project directory}"
shift
coakka_prepare_go

if [[ -z "${COAKKA_HTTP_SDK:-}" || ! -f "${COAKKA_HTTP_SDK}/include/coakka/http/host.h" ||
      ! -d "${COAKKA_HTTP_SDK}/lib" ]]; then
  coakka_die 'Set COAKKA_HTTP_SDK to the extracted SDK 2.5.0 directory containing include and lib. From the Samples root, run bash scripts/install-go-http-sdk.sh DIR to install it.'
fi
# Resolve relative SDK paths before switching to the sample module.
sdk="$(CDPATH='' cd -P -- "${COAKKA_HTTP_SDK}" && pwd)"
case "${sdk}" in
  *'"'*|*,*|*$'\n'*) coakka_die 'Choose an SDK path without double quotes, commas or newlines.' ;;
esac

compiler=(go build -mod=readonly)
executable=build/local-go-sample
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*)
    executable+=.exe
    export PATH="${sdk}/bin:${PATH}"
    sdk="$(cygpath -m "${sdk}")"
    ;;
  *)
    # Set one search path on the executable. CGO_LDFLAGS repeats it per cgo package.
    compiler+=(-ldflags "-r \"${sdk}/lib\"")
    ;;
esac
# Go splits cgo flag strings itself. Quote each complete argument for SDK paths with spaces.
export CGO_CFLAGS="\"-I${sdk}/include\""
export CGO_LDFLAGS="\"-L${sdk}/lib\""
cd "${project}"
# The listener must receive Ctrl+C itself and report its own shutdown result.
mkdir -p build
"${compiler[@]}" -o "$executable" .
exec "./$executable" "$@"
