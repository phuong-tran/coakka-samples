#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/../../.." && pwd)"
# An explicit 3.0.0 qualification must never fall through to a PyPI run.
if [[ -n "${COAKKA_PYTHON_CANDIDATE_WHEEL+x}" ]]; then
  : "${COAKKA_SAMPLE_WORK_ROOT:?Set an existing absolute work directory}"
  : "${COAKKA_PYTHON_CANDIDATE_WHEEL:?Set the exact matching private wheel}"
  exec "${PYTHON:-python3}" -I -X utf8 -B -Werror "${repo_root}/coakka-runtime/scripts/runtime-python-candidate.py" --repo-root "${repo_root}" hot-reload
fi

source "${repo_root}/scripts/sample-utils.sh"
PIP_ONLY_BINARY=:all: coakka_with_python_package_env \
  "coakka-runtime-python==3.4.1" \
  -I -B -X utf8 -Werror "${script_dir}/main.py"
