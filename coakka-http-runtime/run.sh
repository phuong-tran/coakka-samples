#!/usr/bin/env bash
set -euo pipefail

sample_root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

usage() {
  cat <<'EOF'
Usage: bash coakka-http-runtime/run.sh rust [registry-basic]
       bash coakka-http-runtime/run.sh <verify|all|c|cpp|go|kotlin|python|typescript> [check|smoke|security-smoke|run]

Rust runs the locked crates.io HTTP server. Open a second terminal and request
http://127.0.0.1:8080/hello within ten seconds of startup.

For the version-specific examples the default command is smoke. Builds and dependency trees are written under
COAKKA_HTTP_SAMPLE_WORK_ROOT. Set COAKKA_PUBLISH_ROOT to the candidate
warehouse checkout. No private source checkout or Core rebuild is used.
EOF
}

lane="${1:-}"
command="${2:-smoke}"
case "${lane}" in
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
  c|cpp|go|kotlin|python|typescript)
    bash "${sample_root}/${lane}/run.sh" "${command}"
    ;;
  *) usage; exit 2 ;;
esac
