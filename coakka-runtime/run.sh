#!/usr/bin/env bash
set -euo pipefail
product_root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${product_root}/.." && pwd)"
source "${repo_root}/scripts/sample-utils.sh"
source "${repo_root}/scripts/sample-metadata.sh"
run_path() {
  local selected="$1"; shift
  # Accept product-relative commands only, never arbitrary filesystem paths.
  [[ "${selected}" =~ ^[a-z0-9-]+(/[a-z0-9-]+)*$ ]] || coakka_die 'Invalid Runtime sample path'
  local entry="${product_root}/${selected}/run.sh"
  coakka_require_file "${entry}" "Use 'bash run.sh coakka-runtime list'."
  bash "${entry}" "$@"
}
run_addon() {
  local addon="$1" command="${2:-published}"
  [[ "${addon}" =~ ^[a-z0-9-]+$ ]] || coakka_die 'Invalid Runtime addon'
  run_path "addons/artifact-publisher-${addon}/native" "${command}"
}
list_addons() {
  local row addon summary
  for row in "${COAKKA_ADDON_ROWS[@]}"; do
    IFS='|' read -r addon summary <<<"${row}"
    printf '  %-40s %s\n' "coakka-runtime/addons/${addon}" "${summary}"
  done
}
command="${1:-all}"
[[ "$#" == 0 ]] || shift
case "${command}" in
  all) exec bash "${product_root}/run-all.sh" "$@" ;;
  list)
    coakka_print_product_samples coakka-runtime
    printf '  %s\n' coakka-runtime/coakka-runtime-test coakka-runtime/tools/coakka-client coakka-runtime/tools/coakka-runtime-inspect coakka-runtime/demos/rpi-camera
    list_addons; coakka_print_scenarios; coakka_print_containers ;;
  test|runtime-test|coakka-runtime-test)
    publish_root="${COAKKA_PUBLISH_ROOT:-${repo_root}/../coakka-publish}"
    runner="${publish_root}/coakka-runtime/coakka-runtime-test/run.sh"
    if [[ ! -f "${runner}" ]]; then
      coakka_die 'Clone coakka-publish beside Samples or set COAKKA_PUBLISH_ROOT. See https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/coakka-runtime-test'
    fi
    exec bash "${runner}" "$@" ;;
  client|coakka-client|runtime-client) exec bash "${product_root}/tools/coakka-client/run.sh" "$@" ;;
  inspect|coakka-runtime-inspect|runtime-inspect) exec bash "${product_root}/tools/coakka-runtime-inspect/run.sh" "$@" ;;
  addons|runtime-addons)
    if [[ "$#" == 0 ]]; then list_addons
    elif [[ "$1" == all ]]; then
      shift
      for row in "${COAKKA_ADDON_ROWS[@]}"; do
        IFS='|' read -r addon _ <<<"${row}"
        run_addon "${addon}" "${1:-published}"
      done
    else run_addon "$@"; fi ;;
  addons/artifact-publisher-*/native) run_path "${command}" "$@" ;;
  runtime-addons/*|addons/*) run_addon "${command#*/}" "${1:-published}" ;;
  runtime-client/*|client/*) run_path tools/coakka-client "${command#*/}" "$@" ;;
  runtime-inspect/*|inspect/*) run_path tools/coakka-runtime-inspect "${command#*/}" "$@" ;;
  containers)
    if [[ "$#" == 0 ]]; then coakka_print_containers
    elif [[ "$1" == down || "$1" == stop ]]; then
      for row in "${COAKKA_CONTAINER_ROWS[@]}"; do
        IFS='|' read -r sample _ <<<"${row}"
        if run_path "containers/${sample}" down >/dev/null 2>&1; then
          coakka_note "containers/${sample}: down ok"
        else
          coakka_note "containers/${sample}: already stopped or not present"
        fi
      done
    else sample="$1"; shift; run_path "containers/${sample}" "$@"; fi ;;
  scenarios)
    if [[ "$#" == 0 ]]; then coakka_print_scenarios
    elif [[ "$#" == 1 && "$1" == check ]]; then
      for row in "${COAKKA_SCENARIO_ROWS[@]}"; do
        IFS='|' read -r track topology _ <<<"${row}"
        run_path "scenarios/${track}/${topology}" check
      done
    else coakka_die 'Usage: coakka-runtime scenarios [check]'; fi ;;
  scenario)
    [[ "$#" -ge 2 ]] || coakka_die 'Usage: coakka-runtime scenario <track> <topology> [command]'
    track="$1"; topology="$2"; shift 2
    run_path "scenarios/${track}/${topology}" "$@" ;;
  help|-h|--help)
    printf '%s\n' 'Usage: bash run.sh coakka-runtime <language> [sample]' \
      '  coakka-runtime swift [registry-basic]      (SwiftPM request and reply)' \
      '  coakka-runtime swift basic                 (private Swift candidate)' \
      '  coakka-runtime node|bun|python [registry-basic] (local request and reply)' \
      '  coakka-runtime electron [registry-basic]   (desktop session, npm)' \
      '  coakka-runtime node|bun|electron basic     (private candidates)' \
      '  coakka-runtime node deadletter             (private candidate)' \
      '  coakka-runtime python basic|deadletter|hot-reload' \
      '  coakka-runtime rust|tauri [registry-basic] (crates.io)' \
      '  coakka-runtime rust basic                  (legacy archive)' \
      '  coakka-runtime tauri intent-command|desktop-intent (legacy archive)' \
      '  coakka-runtime native [basic|pressure]     (C and C++ basic, C pressure)' \
      '  coakka-runtime c|cpp                       (same C and C++ basic pair)' \
      '  coakka-runtime zig|mojo [basic]            (public source archive)' \
      '  coakka-runtime java|kotlin [registry-basic] (Maven Central request and reply)' \
      '  coakka-runtime jvm                         (same as kotlin)' \
      '  coakka-runtime jvm basic|java-basic|deadletter|java-deadletter (private candidates)' \
      '  coakka-runtime go [registry-basic]         (public Go module v3.4.1)' \
      '  coakka-runtime go basic|deadletter|replica-file-fanout (private candidates)' \
      '  coakka-runtime csharp [registry-basic]     (NuGet request and reply)' \
      '  coakka-runtime csharp basic                (private candidate with local feed)' \
      '  coakka-runtime [list|all|coakka-runtime-test|client|inspect|addons|containers|scenarios|scenario] ...' ;;
  java|kotlin)
    if [[ "$#" -gt 1 || "${1-registry-basic}" != registry-basic ]]; then
      coakka_die "Usage: coakka-runtime ${command} [registry-basic]"
    fi
    run_path jvm/registry-basic "${command}" ;;
  jvm|bun|node|electron|python|csharp|go|rust|swift|tauri)
    if [[ "$#" -gt 1 ]]; then
      coakka_die 'Choose one sample name or omit it for the registry example.'
    fi
    run_path "${command}/${1:-registry-basic}" ;;
  c|cpp|native|zig|mojo)
    if [[ "$#" -gt 1 ]]; then coakka_die 'Choose one sample name.'; fi
    if [[ "${command}" == cpp && "${1-basic}" != basic ]]; then
      coakka_die 'Usage: coakka-runtime cpp [basic]. The pressure sample is C only.'
    fi
    case "${command}" in
      c|cpp) command=native ;;
    esac
    run_path "${command}/${1-basic}" ;;
  */*) run_path "${command}" "$@" ;;
  basic|java-basic|deadletter|java-deadletter|registry-basic)
    if [[ "$#" != 0 ]]; then coakka_die 'Choose one JVM sample name.'; fi
    run_path "jvm/${command}" ;;
  *)
    if [[ "$#" == 1 ]]; then run_path "${command}/$1"
    else coakka_die 'Usage: coakka-runtime <language> [sample]. See coakka-runtime help.'; fi ;;
esac
