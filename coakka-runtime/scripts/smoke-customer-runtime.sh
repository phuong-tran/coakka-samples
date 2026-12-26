#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/../.." && pwd)"
scenario_dir="${repo_root}/coakka-runtime/scenarios/customer-crud/spring-boot-spring-boot"

# The foreground launcher owns the service processes and the smoke command.
cd "${scenario_dir}"
exec bash run.sh dev --smoke
