#!/usr/bin/env bash
set -euo pipefail

sample_root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() {
  cat <<'EOF'
Usage: bash coakka-http-runtime/run.sh rust [registry-basic]
       bash coakka-http-runtime/run.sh <go|java|kotlin> [http1]
       bash coakka-http-runtime/run.sh <go|java|kotlin> <http2|http3|multi> <certificate-directory>
       bash coakka-http-runtime/run.sh <verify|all|c|cpp|python|typescript> [check|smoke|security-smoke|run]
       bash coakka-http-runtime/run.sh <go|kotlin> <check|smoke|security-smoke|adverse-smoke|tuning-smoke|run>

Go uses module v2.5.1. Install Go 1.23+, a C11 compiler and SDK 2.5.0.
Set COAKKA_HTTP_SDK to the SDK directory containing include and lib.
Java and Kotlin use JDK 17 and Maven. Request http://127.0.0.1:8080/hello
for HTTP/1.1. The HTTPS modes use port 8443 and need server.pem and
server.key in the given directory. Stop the server with Ctrl+C.

Rust runs the locked crates.io HTTP server. Open a second terminal and request
http://127.0.0.1:8080/hello within ten seconds of startup.

The historical 1.0.0 examples (including go smoke and kotlin smoke) use the archive runner.
Builds and dependency trees are written under
COAKKA_HTTP_SAMPLE_WORK_ROOT. Set COAKKA_PUBLISH_ROOT to the candidate
warehouse checkout. No private source checkout or Core rebuild is used.
EOF
}

lane="${1:-}"
command="${2:-smoke}"
case "${lane}" in
  help|-h|--help) usage ;;
  go|java|kotlin)
    # Only explicit archive commands select the historical package runner.
    case "${lane}/${2-}" in
      kotlin/java-smoke|kotlin/check|go/check|kotlin/smoke|go/smoke|\
      kotlin/adverse-smoke|go/adverse-smoke|kotlin/tuning-smoke|go/tuning-smoke|\
      kotlin/security-smoke|go/security-smoke|kotlin/run|go/run)
        if [[ "$#" != 2 ]]; then usage >&2; exit 2; fi
        exec bash "${sample_root}/${lane}/run.sh" "$2" ;;
    esac
    mode="${2-http1}"
    case "${mode}" in
      http1)
        if [[ "$#" -gt 2 ]]; then usage >&2; exit 2; fi
        certificates=.  # The listeners require a second argument, unused for HTTP/1.1.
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
    if [[ "${lane}" == go ]]; then
      exec bash "${sample_root}/../scripts/run-go-http.sh" \
        "${sample_root}/protocol-listeners/go" "${mode}" "${certificates}"
    fi
    main_class=Server
    if [[ "${lane}" == kotlin ]]; then main_class=ServerKt; fi
    exec bash "${sample_root}/../scripts/run-jvm-http.sh" \
      "${sample_root}/protocol-listeners" "${main_class}" "${mode}" "${certificates}"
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
  c|cpp|python|typescript)
    bash "${sample_root}/${lane}/run.sh" "${command}"
    ;;
  *) usage; exit 2 ;;
esac
