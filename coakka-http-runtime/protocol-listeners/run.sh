#!/usr/bin/env bash
# The product dispatcher has already resolved the mode and certificate directory.
set -euo pipefail

project="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../../scripts/sample-utils.sh
source "${project}/../../scripts/sample-utils.sh"
if [[ "$#" != 3 ]]; then
  coakka_die 'Run bash run.sh coakka-http-runtime help from the Samples root.'
fi
language="$1"
shift

case "${language}" in
  python)
    PIP_ONLY_BINARY=:all: coakka_with_python_package_env \
      'coakka-http-runtime-python==2.5.1' -I -B "${project}/server.py" "$@" ;;
  node|bun)
    # The listener imports a different native package on each host. Keep
    # each installation next to its own copy of the same JavaScript source.
    app="${project}/build/${language}"
    mkdir -p "${app}"
    cp "${project}/server.mjs" "${app}/"
    cd "${app}"
    printf '%s\n' '{"private":true,"type":"module"}' > package.json
    if [[ "${language}" == node ]]; then
      npm install --no-audit --no-fund --no-save --no-package-lock coakka-http-runtime-node@2.5.1
    else
      bun add --exact coakka-http-runtime-bun@2.5.1
    fi
    exec "${language}" server.mjs "$@" ;;
  c|cpp)
    if [[ -z "${COAKKA_HTTP_SDK:-}" || ! -f "${COAKKA_HTTP_SDK}/lib/cmake/CoAkkaHttpHost/CoAkkaHttpHostConfig.cmake" ]]; then
      coakka_die 'Set COAKKA_HTTP_SDK to the extracted native SDK 2.5.0 directory containing include and lib.'
    fi
    sdk="$(CDPATH='' cd -P -- "${COAKKA_HTTP_SDK}" && pwd)"
    coakka_select_macos_sdk
    build="${project}/build/${language}"
    target="coakka-http-${language}"
    cmake -S "${project}" -B "${build}" -DCMAKE_BUILD_TYPE=Release \
      "-DCoAkkaHttpHost_DIR=${sdk}/lib/cmake/CoAkkaHttpHost" \
      "-DCMAKE_RUNTIME_OUTPUT_DIRECTORY_RELEASE=${build}/bin"
    cmake --build "${build}" --config Release --target "${target}"
    exec "${build}/bin/${target}" "$@" ;;
  *) coakka_die "Unsupported protocol listener: ${language}" ;;
esac
