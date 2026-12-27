#!/usr/bin/env bash
set -euo pipefail

sample_root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() {
  cat <<'EOF'
Usage: bash run.sh coakka-http-runtime <language> [http1]
       bash run.sh coakka-http-runtime <language> <http2|http3|multi> <certificate-directory>
       bash run.sh coakka-http-runtime rust [registry-basic]

Current protocol-listeners: swift, bun, node, python, csharp, go, java, kotlin, c, cpp.
Use a second terminal for GET http://127.0.0.1:8080/hello. For HTTPS use
port 8443 and supply a directory containing server.pem and server.key.
Swift (SwiftPM 6+) and C# (.NET 8) drain after one request or three in multi.
Go, C and C++ need COAKKA_HTTP_SDK set to the extracted SDK 2.5.0 directory.
C and C++ use CMake 3.24+. Press Enter after curl. C, C++ and C# allow 15s per request.
Use Ctrl+C for Go (1.23+ and cgo), Java or Kotlin (JDK 17 and Maven), Node.js,
Bun and Python. Rust runs the crates.io HTTP/1.1 example with a 10s timeout.

Archived 1.0.0 examples use explicit commands, e.g. python smoke or typescript check.
  bash run.sh coakka-http-runtime <c|cpp|go|kotlin|python|typescript> <check|smoke|security-smoke|run>
  bash run.sh coakka-http-runtime <verify|all> [command]
Use node or bun for the current JavaScript listener. TypeScript is archive-only.
For archives set COAKKA_HTTP_SAMPLE_WORK_ROOT and COAKKA_PUBLISH_ROOT.
EOF
}

lane="${1:-}"
command="${2:-smoke}"
case "${lane}" in
  help|-h|--help) usage ;;
  swift|go|java|kotlin|bun|node|python|csharp|c|cpp)
    # Only explicit archive commands select the historical package runner.
    archive=no
    case "${lane}" in
      c|cpp|go|python|kotlin)
        case "${2-}" in
          check|smoke|security-smoke|run) archive=yes ;;
          adverse-smoke|tuning-smoke)
            case "${lane}" in go|python|kotlin) archive=yes ;; esac ;;
          java-smoke)
            if [[ "${lane}" == kotlin ]]; then archive=yes; fi ;;
          host-server|host-outbound|host-streaming|outbound|streaming)
            case "${lane}" in c|cpp) archive=yes ;; esac ;;
        esac
        if [[ "${archive}" == yes ]]; then
          if [[ "$#" != 2 ]]; then usage >&2; exit 2; fi
          exec bash "${sample_root}/${lane}/run.sh" "$2"
        fi ;;
    esac
    mode="${2-http1}"
    case "${mode}" in
      http1)
        if [[ "$#" -gt 2 ]]; then usage >&2; exit 2; fi
        certificates=.  # Some listeners require a second argument even in HTTP/1.1 mode.
        ;;
      http2|http3|multi)
        if [[ "$#" != 3 || ! -d "${3-}" ]]; then
          echo "Supply a certificate directory containing server.pem and server.key for ${mode}." >&2
          exit 2
        fi
        # Resolve the caller's path before switching to the listener project.
        certificates="$(CDPATH='' cd -P -- "$3" && pwd)"
        ;;
      *) usage >&2; exit 2 ;;
    esac
    project="${sample_root}/protocol-listeners"
    set -- "${mode}"
    if [[ "${mode}" != http1 ]]; then set -- "${mode}" "${certificates}"; fi
    case "${lane}" in
      swift) exec bash "${project}/swift/run.sh" "$@" ;;
      csharp)
        cd "${project}"
        exec dotnet run --project csharp -- "$@" ;;
      go)
        exec bash "${sample_root}/../scripts/run-go-http.sh" \
          "${project}/go" "${mode}" "${certificates}" ;;
      java|kotlin)
        main_class=Server
        if [[ "${lane}" == kotlin ]]; then main_class=ServerKt; fi
        exec bash "${sample_root}/../scripts/run-jvm-http.sh" \
          "${project}" "${main_class}" "${mode}" "${certificates}" ;;
      node|bun|python|c|cpp)
        exec bash "${project}/run.sh" "${lane}" "${mode}" "${certificates}" ;;
    esac
    ;;
  rust|rust/registry-basic)
    if [[ "$#" -gt 2 || "${2:-registry-basic}" != registry-basic ]]; then
      usage >&2
      exit 2
    fi
    exec bash "${sample_root}/rust/registry-basic/run.sh"
    ;;
  verify)
    shellcheck -x -P SCRIPTDIR "${sample_root}/run.sh" \
      "${sample_root}/scripts/"*.sh "${sample_root}/"*/run.sh
    env PYTHONDONTWRITEBYTECODE=1 python3 \
      "${sample_root}/scripts/test-package-resolution.py"
    for item in c cpp go kotlin python typescript; do
      bash "${sample_root}/${item}/run.sh" check
      bash "${sample_root}/${item}/run.sh" smoke
      bash "${sample_root}/${item}/run.sh" security-smoke
    done
    ;;
  all)
    for item in c cpp go kotlin python typescript; do
      bash "${sample_root}/${item}/run.sh" "${command}"
    done
    ;;
  typescript)
    if [[ "$#" != 2 || -z "$2" ]]; then usage >&2; exit 2; fi
    exec bash "${sample_root}/typescript/run.sh" "$2"
    ;;
  *) usage; exit 2 ;;
esac
