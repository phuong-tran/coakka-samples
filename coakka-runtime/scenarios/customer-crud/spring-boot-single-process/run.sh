#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/../../../.." && pwd)"
source "${repo_root}/scripts/sample-utils.sh"
source "${repo_root}/coakka-runtime/scripts/customer-utils.sh"

app_build_task=":runtime:scenarios:customer-crud:spring-boot-single-process:customer-app:bootJar"
app_jar="${script_dir}/customer-app/build/libs/customer-app.jar"
routes_file="${script_dir}/routes.yml"

print_usage() {
  cat <<'EOF'
Spring Boot single-process customer CRUD

Usage:
  bash run.sh
  bash run.sh check
  bash run.sh dev
  bash run.sh app
  bash run.sh build
  bash run.sh reload-routes
  bash run.sh smoke
  bash run.sh stop

Default command is 'check'. Use 'dev' to build and run the single Spring Boot app.
Start commands require Python 3. Use Ctrl+C in the launching terminal to stop.
The separate 'stop' command prints instructions only.
EOF
}

require_runtime_commands() {
  coakka_require_file "${repo_root}/gradlew" "Run from a full coakka-samples checkout."
  coakka_require_command java "Install JDK 17 or newer, then retry."
}

build_jar() {
  require_runtime_commands
  bash "${repo_root}/gradlew" -p "${repo_root}" "${app_build_task}" --quiet
  coakka_note "check ok: built Spring Boot single-process customer app jar"
}

prepare_services() {
  build_jar
}

run_service() {
  exec java -jar "${app_jar}"
}

reload_routes() {
  coakka_require_command curl "Install curl, then retry."
  coakka_require_file "${routes_file}" "The route hot reload sample needs routes.yml."

  coakka_customer_smoke_request "reload runtime routes from routes.yml" \
    -X POST http://127.0.0.1:8081/api/customers/runtime/reload-routes \
    -H 'Content-Type: application/x-yaml' \
    --data-binary @"${routes_file}"
}

smoke() {
  coakka_require_command curl "Install curl, then retry."

  coakka_customer_smoke_request "read runtime diagnostics" \
    http://127.0.0.1:8081/api/customers/runtime

  reload_routes

  coakka_customer_smoke_request "create customer through local runtime target" \
    -X POST http://127.0.0.1:8081/api/customers \
    -H 'Content-Type: application/json' \
    -d '{"id":"cust-001","name":"Ada Lovelace","email":"ada@example.com","tier":"silver","notes":"smoke"}'

  coakka_customer_smoke_request "update customer through local runtime target" \
    -X PUT http://127.0.0.1:8081/api/customers/cust-001 \
    -H 'Content-Type: application/json' \
    -d '{"name":"Ada Lovelace","email":"ada@example.com","tier":"gold","notes":"updated"}'

  coakka_customer_smoke_request "list customers through local runtime target" \
    http://127.0.0.1:8081/api/customers

  coakka_customer_smoke_request "delete customer through local runtime target" \
    -X DELETE http://127.0.0.1:8081/api/customers/cust-001

  coakka_customer_smoke_request "trigger route-miss diagnostic" \
    -X POST http://127.0.0.1:8081/api/customers/route-miss
}

# The foreground launcher sources these functions to prepare and exec each service.
if [[ "${BASH_SOURCE[0]}" != "$0" ]]; then
  return 0
fi

case "${1:-}" in
  ""|check)
    build_jar
    ;;
  app|dev)
    coakka_launch_customer "${script_dir}/run.sh" 8081 19141 19142 --services app
    ;;
  build)
    build_jar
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
