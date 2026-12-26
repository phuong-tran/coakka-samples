#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/../../../.." && pwd)"
web_build_task=":runtime:scenarios:customer-crud:spring-boot-spring-boot:customer-web:bootJar"
web_jar="${repo_root}/coakka-runtime/scenarios/customer-crud/spring-boot-spring-boot/customer-web/build/libs/customer-web.jar"
source "${repo_root}/scripts/sample-utils.sh"
source "${repo_root}/coakka-runtime/scripts/customer-utils.sh"

print_usage() {
  cat <<'EOF'
Spring Boot to C# customer CRUD

Usage:
  bash run.sh
  bash run.sh check
  bash run.sh dev
  bash run.sh store
  bash run.sh web
  bash run.sh smoke
  bash run.sh stop

Default command is 'check'. Run 'store' first, then 'web' in another terminal.
Use 'dev' to build and run both processes from one shell.
Start commands require Python 3. Use Ctrl+C in the launching terminal to stop.
The separate 'stop' command prints instructions only.
EOF
}

require_web_commands() {
  coakka_require_file "${repo_root}/gradlew" "Run from a full coakka-samples checkout."
  coakka_require_command java "Install JDK 17 or newer, then retry."
}

require_csharp_commands() {
  coakka_require_command dotnet "Install .NET SDK 8 or newer, then retry."
}

cleanup_temp_dir() {
  local exit_code="$?"
  local tmp_dir="$1"
  trap - EXIT
  rm -rf "${tmp_dir}"
  exit "${exit_code}"
}

prepare_csharp_workspace() {
  local tmp_dir="$1"

  export NUGET_PACKAGES="${tmp_dir}/nuget-packages"
  export NUGET_HTTP_CACHE_PATH="${tmp_dir}/http-cache"
  dotnet new console -o "${tmp_dir}/store" --framework net8.0 --force >/dev/null
  dotnet add "${tmp_dir}/store/store.csproj" package CoAkka.Runtime \
    --version 2.5.2 \
    --source "https://api.nuget.org/v3/index.json" >/dev/null
  cp "${script_dir}/Program.cs" "${tmp_dir}/store/Program.cs"
}

prepare_services() {
  local tmp_dir="$1" mode="$2"
  if [[ "${mode}" != web ]]; then
    require_csharp_commands
    prepare_csharp_workspace "${tmp_dir}"
    dotnet build "${tmp_dir}/store/store.csproj" --nologo --output "${tmp_dir}/app" >/dev/null
  fi
  if [[ "${mode}" == dev || "${mode}" == web ]]; then
    require_web_commands
    bash "${repo_root}/gradlew" -p "${repo_root}" "${web_build_task}" --quiet
  fi
}

run_service() {
  local tmp_dir="$1"
  case "$2" in
    store) exec dotnet "${tmp_dir}/app/store.dll" ;;
    web)
      exec java -jar "${web_jar}" \
        --sample.connector.system-name=customer-web-csharp-topology \
        --sample.connector.node-id=customer-web-csharp-topology-node \
        --sample.connector.local-port=19141 \
        --sample.connector.peer-port=19142
      ;;
  esac
}

check_scenario() {
  require_web_commands
  require_csharp_commands

  local tmp_dir
  tmp_dir="$(mktemp -d)"
  trap "cleanup_temp_dir '${tmp_dir}'" EXIT
  prepare_csharp_workspace "${tmp_dir}"

  dotnet build "${tmp_dir}/store/store.csproj" --nologo >/dev/null
  bash "${repo_root}/gradlew" -p "${repo_root}" "${web_build_task}" --quiet
  coakka_note "check ok: built Spring Boot web jar and compiled C# store"
}

smoke() {
  coakka_require_command curl "Install curl, then retry."

  coakka_customer_smoke_request "read runtime diagnostics" \
    http://127.0.0.1:8081/api/customers/runtime

  coakka_customer_smoke_request "trigger route-miss diagnostic" \
    -X POST http://127.0.0.1:8081/api/customers/route-miss

  coakka_customer_smoke_request "create customer through runtime message" \
    -X POST http://127.0.0.1:8081/api/customers \
    -H 'Content-Type: application/json' \
    -d '{"id":"cust-001","name":"Ada Lovelace","email":"ada@example.com","tier":"silver","notes":"spring to csharp smoke"}'

  coakka_customer_smoke_request "update customer through runtime message" \
    -X PUT http://127.0.0.1:8081/api/customers/cust-001 \
    -H 'Content-Type: application/json' \
    -d '{"name":"Ada Lovelace","email":"ada@example.com","tier":"gold","notes":"updated"}'

  coakka_customer_smoke_request "list customers through runtime message" \
    http://127.0.0.1:8081/api/customers

  coakka_customer_smoke_request "delete customer through runtime message" \
    -X DELETE http://127.0.0.1:8081/api/customers/cust-001
}

# The foreground launcher sources these functions to prepare and exec each service.
if [[ "${BASH_SOURCE[0]}" != "$0" ]]; then
  return 0
fi

case "${1:-}" in
  ""|check)
    check_scenario
    ;;
  dev)
    coakka_launch_customer "${script_dir}/run.sh" 8081 19141 19142 --services store web
    ;;
  web)
    coakka_launch_customer "${script_dir}/run.sh" 8081 19141 --services web
    ;;
  store)
    coakka_launch_customer "${script_dir}/run.sh" 19142 --services store
    ;;
  smoke)
    smoke
    ;;
  stop)
    coakka_customer_stop_help
    ;;
  help|-h|--help)
    print_usage
    ;;
  *)
    print_usage
    coakka_die "Unknown command: $1"
    ;;
esac
