#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../../../scripts/sample-utils.sh
source "${script_dir}/../../../scripts/sample-utils.sh"
# shellcheck source=../../scripts/sample-metadata.sh
source "${script_dir}/../../scripts/sample-metadata.sh"
PIP_ONLY_BINARY=:all: coakka_with_python_package_env \
  "coakka-runtime-python==${COAKKA_RUNTIME_PYTHON_VERSION}" \
  -I -B "${script_dir}/main.py"
