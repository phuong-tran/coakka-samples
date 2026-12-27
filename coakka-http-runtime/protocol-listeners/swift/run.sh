#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"
if [[ -n "${COAKKA_HTTP_SWIFT_PACKAGE+x}" ]]; then
  echo 'Unset COAKKA_HTTP_SWIFT_PACKAGE for the public listener. To test a local package, invoke SwiftPM directly in protocol-listeners/swift.' >&2
  exit 2
fi

# SwiftPM writes the lock beside the manifest. Keep both that file and the
# resolved checkout in the ignored build tree, separate from candidate runs.
mkdir -p build/Sources/Server
cp -p Package.swift build/
cp -p Sources/Server/main.swift build/Sources/Server/
cd build
case "$(uname -s)" in
  Darwin) exec swift run Server "$@" ;;
  Linux) swift build -Xswiftc -use-ld=lld ;;
  MINGW*|MSYS*|CYGWIN*) swift build ;;
  *) echo 'Use a supported macOS, Linux or Windows Swift toolchain.' >&2; exit 2 ;;
esac

# SwiftPM supplies the macOS frameworks automatically. On Linux and Windows
# select the libraries for the built target, which may differ from the shell.
bin="$(swift build --show-bin-path)"
if [[ "${bin}" == *\\* ]]; then bin="$(cygpath -u "${bin}")"; fi
target="$(basename "$(dirname "${bin}")")"
case "${target}" in
  x86_64-*) arch=x64 ;;
  aarch64-*|arm64-*) arch=arm64 ;;
  *) echo "Unsupported Swift target: ${target}" >&2; exit 2 ;;
esac
native=.build/checkouts/coakka-http-runtime-swift/Native
case "${target}" in
  *-linux-*)
    cp -f "${native}/linux-${arch}/"{libcoakka_http_host.so.1,libcoakka_http_managed_host.so} "${bin}/"
    exec "${bin}/Server" "$@" ;;
  *-windows-*)
    cp -f "${native}/win-${arch}/"{coakka_http_host.dll,coakka_http_managed_host.dll} "${bin}/"
    exec "${bin}/Server.exe" "$@" ;;
  *) echo "Unsupported Swift target: ${target}" >&2; exit 2 ;;
esac
