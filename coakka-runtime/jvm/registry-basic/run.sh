#!/usr/bin/env bash
set -euo pipefail

case "${1-kotlin}" in
  java) task=runJava ;;
  kotlin) task=run ;;
  *) echo 'Choose java or kotlin.' >&2; exit 2 ;;
esac
if [[ "$#" -gt 1 ]]; then
  echo 'Choose one language, java or kotlin.' >&2
  exit 2
fi

# Only the standalone registry project resolves Runtime from Maven Central.
cd "$(dirname "${BASH_SOURCE[0]}")/../../.."
exec ./gradlew -p coakka-runtime/jvm/registry-basic "${task}"
