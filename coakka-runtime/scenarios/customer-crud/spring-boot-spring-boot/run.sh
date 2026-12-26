#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/../../../.." && pwd)"
source "${repo_root}/scripts/sample-utils.sh"
source "${repo_root}/coakka-runtime/scripts/customer-utils.sh"

web_build_task=":runtime:scenarios:customer-crud:spring-boot-spring-boot:customer-web:bootJar"
store_build_task=":runtime:scenarios:customer-crud:spring-boot-spring-boot:customer-store:bootJar"
web_jar="${script_dir}/customer-web/build/libs/customer-web.jar"
store_jar="${script_dir}/customer-store/build/libs/customer-store.jar"
routes_file="${script_dir}/routes.yml"

print_usage() {
  cat <<'EOF'
Spring Boot to Spring Boot customer CRUD

Usage:
  bash run.sh
  bash run.sh check
  bash run.sh dev [--smoke]
  bash run.sh store
  bash run.sh web
  bash run.sh build
  bash run.sh reload-routes
  bash run.sh smoke
  bash run.sh stop

Default command is 'check'. Run 'store' first, then 'web' in another terminal.
Use 'dev' to build and run both processes from one shell.
Use 'dev --smoke' to check those processes and stop them automatically.
Start commands require Python 3. Use Ctrl+C in the launching terminal to stop.
The separate 'stop' command prints instructions only.
EOF
}

require_runtime_commands() {
  coakka_require_file "${repo_root}/gradlew" "Run from a full coakka-samples checkout."
  coakka_require_command java "Install JDK 17 or newer, then retry."
}

build_jars() {
  require_runtime_commands
  bash "${repo_root}/gradlew" -p "${repo_root}" "${web_build_task}" "${store_build_task}" --quiet
  coakka_note "check ok: built Spring Boot web and store jars"
}

prepare_services() {
  require_runtime_commands
  case "$2" in
    dev) build_jars ;;
    store) bash "${repo_root}/gradlew" -p "${repo_root}" "${store_build_task}" --quiet ;;
    web) bash "${repo_root}/gradlew" -p "${repo_root}" "${web_build_task}" --quiet ;;
  esac
}

run_service() {
  case "$2" in
    store) exec java -jar "${store_jar}" ;;
    web) exec java -jar "${web_jar}" ;;
  esac
}

smoke_request() {
  local label="$1"
  shift
  # In supervised mode, fail closed if the web child lost the listener.
  if [[ -n "${COAKKA_SMOKE_WEB_PID:-}" ]]; then
    lsof -nP -a -p "${COAKKA_SMOKE_WEB_PID}" -iTCP:8081 -sTCP:LISTEN >/dev/null ||
      coakka_die "The supervised web service is no longer listening."
  fi
  coakka_customer_smoke_request "${label}" --noproxy '*' --connect-timeout 2 --max-time 8 --max-filesize 262144 "$@"
}

reload_routes() {
  coakka_require_command curl "Install curl, then retry."
  coakka_require_file "${routes_file}" "The route hot reload sample needs routes.yml."

  smoke_request "reload runtime routes from routes.yml" \
    -X POST http://127.0.0.1:8081/api/customers/runtime/reload-routes \
    -H 'Content-Type: application/x-yaml' \
    --data-binary @"${routes_file}"
}

smoke() {
  coakka_require_command curl "Install curl, then retry."

  smoke_request "read runtime diagnostics" \
    http://127.0.0.1:8081/api/customers/runtime

  reload_routes

  smoke_request "trigger route-miss diagnostic" \
    -X POST http://127.0.0.1:8081/api/customers/route-miss

  smoke_request "create customer through runtime message" \
    -X POST http://127.0.0.1:8081/api/customers \
    -H 'Content-Type: application/json' \
    -d '{"id":"cust-001","name":"Ada Lovelace","email":"ada@example.com","tier":"silver","notes":"smoke"}'

  smoke_request "update customer through runtime message" \
    -X PUT http://127.0.0.1:8081/api/customers/cust-001 \
    -H 'Content-Type: application/json' \
    -d '{"name":"Ada Lovelace","email":"ada@example.com","tier":"gold","notes":"updated"}'

  smoke_request "list customers through runtime message" \
    http://127.0.0.1:8081/api/customers

  smoke_request "delete customer through runtime message" \
    -X DELETE http://127.0.0.1:8081/api/customers/cust-001
}

# The foreground launcher sources these functions to prepare and exec each service.
if [[ "${BASH_SOURCE[0]}" != "$0" ]]; then
  return 0
fi

case "${1:-}" in
  ""|check)
    build_jars
    ;;
  dev)
    if [[ "$#" == 2 && "$2" == "--smoke" ]]; then
      coakka_require_command lsof "Install lsof to verify the supervised web listener."
      coakka_require_command curl "Install curl, then retry."
      coakka_launch_customer "${script_dir}/run.sh" 8081 19101 19102 --services store web --smoke
    fi
    [[ "$#" == 1 ]] || coakka_die "Usage: bash run.sh dev [--smoke]"
    coakka_launch_customer "${script_dir}/run.sh" 8081 19101 19102 --services store web
    ;;
  web)
    coakka_launch_customer "${script_dir}/run.sh" 8081 19101 --services web
    ;;
  store)
    coakka_launch_customer "${script_dir}/run.sh" 19102 --services store
    ;;
  build)
    build_jars
    ;;
  reload-routes|reload)
    reload_routes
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
