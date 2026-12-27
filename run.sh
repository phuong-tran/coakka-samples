#!/usr/bin/env bash
set -euo pipefail
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${repo_root}/scripts/sample-utils.sh"
source "${repo_root}/scripts/sample-metadata.sh"
quickstart_version="${COAKKA_RUNTIME_PYTHON_VERSION}"
quickstart_package="coakka-runtime-python==${quickstart_version}"
quickstart() {
  coakka_note "Quickstart: CPython 3.11+ with venv; install ${quickstart_package} from the registry."
  coakka_note 'The temporary virtual environment is removed after the sample exits. Expected reply: accepted-hello'
  exec bash "${repo_root}/coakka-runtime/python/registry-basic/run.sh"
}
case "${1:-quickstart}" in
  quickstart|start|try) quickstart ;;
  coverage) shift; exec "$(coakka_python_bin)" -B "${repo_root}/scripts/sample_coverage.py" "$@" ;;
  list)
    coakka_note 'Scenario index: bash run.sh coverage (see SCENARIOS.md for sources and package requirements).'
    coakka_note "Current registry first run: bash run.sh quickstart (Runtime ${quickstart_version}; CPython 3.11+)."
    coakka_note 'Named examples below retain their own package versions and prerequisites.'
    coakka_print_samples ;;
  doctor) exec bash "${repo_root}/scripts/doctor.sh" ;;
  all)
    coakka_note 'all runs the existing Logger and Runtime sample batches, with their individual prerequisites; use quickstart for the current registry first run.'
    bash "${repo_root}/coakka-logger/run.sh" all
    exec bash "${repo_root}/coakka-runtime/run.sh" all ;;
  coakka-runtime|runtime) shift; exec bash "${repo_root}/coakka-runtime/run.sh" "$@" ;;
  coakka-logger|logger) shift; exec bash "${repo_root}/coakka-logger/run.sh" "$@" ;;
  coakka-http-runtime) shift; exec bash "${repo_root}/coakka-http-runtime/run.sh" "$@" ;;
  coakka-runtime/*|runtime/*)
    selected="${1#*/}"; shift
    exec bash "${repo_root}/coakka-runtime/run.sh" "${selected}" "$@" ;;
  coakka-logger/*|logger/*)
    selected="${1#*/}"; shift
    exec bash "${repo_root}/coakka-logger/run.sh" "${selected}" "$@" ;;
  coakka-http-runtime/*)
    selected="${1#*/}"; shift
    exec bash "${repo_root}/coakka-http-runtime/run.sh" "${selected}" "$@" ;;
  runtime-test|coakka-runtime-test|runtime-client|runtime-inspect|runtime-addons|containers|scenarios|scenario|runtime-addons/*|runtime-client/*|runtime-inspect/*|containers/*)
    exec bash "${repo_root}/coakka-runtime/run.sh" "$@" ;;
  help|-h|--help)
    printf '%s\n' 'Usage: bash run.sh [list|coverage|doctor|quickstart|all]' \
      "  quickstart (default): Runtime ${quickstart_version} Python request/reply; CPython 3.11+ with venv" \
      '  coverage [--check | --require H02 H03]: compare HTTP and Runtime sources with Python 3.11+' \
      '  all: existing Logger and Runtime batches; each sample keeps its own prerequisites' \
      '  bash run.sh coakka-http-runtime swift      (serve one HTTP/1.1 GET /hello)' \
      '  bash run.sh coakka-runtime swift           (SwiftPM request and reply)' \
      '  bash run.sh coakka-logger swift [basic|pressure] (SwiftPM log records)' \
      '  bash run.sh coakka-http-runtime node|bun|python|csharp (HTTP/1.1 server)' \
      '  bash run.sh coakka-http-runtime c|cpp      (CMake, set COAKKA_HTTP_SDK to SDK 2.5.0)' \
      '  bash run.sh coakka-runtime node|bun|python (public request and reply)' \
      '  bash run.sh coakka-runtime electron        (requires a desktop session)' \
      '  bash run.sh coakka-runtime native          (C and C++ examples)' \
      '  bash run.sh coakka-logger node|bun|python|csharp|rust|c|cpp [basic|pressure]' \
      '  bash run.sh coakka-http-runtime go         (HTTP/1.1 server, set COAKKA_HTTP_SDK to SDK 2.5.0)' \
      '  bash run.sh coakka-runtime go              (Go request and reply)' \
      '  bash run.sh coakka-logger go [basic|pressure] (Go log records and queue pressure)' \
      '  bash run.sh coakka-http-runtime java        (or kotlin, HTTP/1.1 server, JDK 17 and Maven)' \
      '  bash run.sh coakka-runtime java             (or kotlin, request and reply, JDK 17)' \
      '  bash run.sh coakka-logger java              (or kotlin, read one record, JDK 17)' \
      '  bash run.sh coakka-http-runtime rust         (crates.io HTTP server)' \
      '  bash run.sh coakka-runtime csharp            (NuGet request and reply)' \
      '  bash run.sh coakka-runtime rust              (crates.io request and reply)' \
      '  bash run.sh coakka-runtime tauri             (crates.io command without a window)' \
      '  bash run.sh coakka-runtime <language> [sample]' \
      '  bash run.sh coakka-runtime [coakka-runtime-test|client|inspect|addons|containers|scenarios|scenario] ...' \
      '  bash run.sh coakka-logger <language> [sample]' \
      '  bash run.sh coakka-http-runtime help       (current listeners and explicit archive commands)' \
      '  bash run.sh coakka-http-runtime typescript smoke (archived 1.0.0 sample)' ;;
  *) coakka_die "Unknown product or command: $1" ;;
esac
