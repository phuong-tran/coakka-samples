#!/usr/bin/env bash
set -euo pipefail
product_root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${product_root}/.." && pwd)"
source "${repo_root}/scripts/sample-utils.sh"
source "${repo_root}/scripts/sample-metadata.sh"
case "${1:-all}" in
  all) exec bash "${product_root}/run-all.sh" ;;
  list) coakka_print_product_samples coakka-logger; exit 0 ;;
  help|-h|--help)
    printf '%s\n' 'Usage: bash run.sh coakka-logger <language> [sample]' \
      '  coakka-logger swift [basic|pressure] (SwiftPM)' \
      '  coakka-logger node|bun|python|csharp [basic|pressure]' \
      '  coakka-logger rust|native [basic|pressure] (published archives)' \
      '  coakka-logger c|cpp [basic|pressure] (choose one native language)' \
      '  coakka-logger electron|tauri [basic] (desktop intent bridge)' \
      '  coakka-logger zig|mojo [basic] (published native Logger archive)' \
      '  coakka-logger go [basic|pressure] (public Go module v1.2.6)' \
      '  coakka-logger java|kotlin [basic|pressure] (Maven Central)'
    exit 0 ;;
  java|kotlin|go|swift|bun|node|python|csharp|rust|native|c|cpp)
    sample="${2-basic}"
    if [[ "$#" -gt 2 || ( "${sample}" != basic && "${sample}" != pressure ) ]]; then
      coakka_die "Usage: coakka-logger $1 [basic|pressure]"
    fi
    case "$1" in
      java) set -- jvm "java-${sample}" ;;
      kotlin) set -- jvm "${sample}" ;;
      c|cpp) exec bash "${product_root}/native/${sample}/run.sh" "$1" ;;
      *) set -- "$1" "${sample}" ;;
    esac ;;
  electron|tauri|zig|mojo)
    if [[ "$#" -gt 2 || "${2-basic}" != basic ]]; then
      coakka_die "Usage: coakka-logger $1 [basic]"
    fi
    set -- "$1" basic ;;
  jvm)
    if [[ "$#" == 1 ]]; then set -- jvm basic; fi ;;
esac
if [[ "$1" == */* && "$#" == 1 ]]; then selected="$1"
elif [[ "$#" == 1 && "$1" =~ ^(java-)?(basic|pressure)$ ]]; then selected="jvm/$1"
elif [[ "$#" == 2 ]]; then selected="$1/$2"
else coakka_die 'Usage: coakka-logger <language> [sample]. See coakka-logger help.'; fi
[[ "${selected}" =~ ^[a-z0-9-]+/[a-z0-9-]+$ ]] || coakka_die 'Invalid Logger sample path'
entry="${product_root}/${selected}/run.sh"
coakka_require_file "${entry}" "Use 'bash run.sh coakka-logger list'."
exec bash "${entry}"
