#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/../../../.." && pwd)"
source "${repo_root}/scripts/sample-utils.sh"
source "${repo_root}/coakka-runtime/scripts/customer-utils.sh"

web_build_task=":runtime:scenarios:customer-crud:spring-boot-spring-boot:customer-web:bootJar"
web_jar="${repo_root}/coakka-runtime/scenarios/customer-crud/spring-boot-spring-boot/customer-web/build/libs/customer-web.jar"

print_usage() {
  cat <<'EOF'
Spring Boot to Node.js customer CRUD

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

require_node_commands() {
  coakka_require_command node "Install Node.js 20 or newer, then retry."
  coakka_require_command npm "Install npm, then retry."
}

prepare_node_workspace() {
  local tmp_dir="$1"
  cp "${script_dir}/store.mjs" "${tmp_dir}/store.mjs"
  (
    cd "${tmp_dir}"
    npm init -y >/dev/null
    npm install --prefer-online coakka-v2-connector-node@2.5.2 >/dev/null
  )
}

prepare_services() {
  local tmp_dir="$1" mode="$2"
  if [[ "${mode}" != web ]]; then
    require_node_commands
    prepare_node_workspace "${tmp_dir}"
  fi
  if [[ "${mode}" == dev || "${mode}" == web ]]; then
    require_web_commands
    bash "${repo_root}/gradlew" -p "${repo_root}" "${web_build_task}" --quiet
  fi
}

run_service() {
  local tmp_dir="$1"
  case "$2" in
    store) exec node "${tmp_dir}/$2.mjs" ;;
    web)
      exec java -jar "${web_jar}" \
        --sample.connector.system-name=customer-web-node-topology \
        --sample.connector.node-id=customer-web-node-topology-node \
        --sample.connector.local-port=19111 \
        --sample.connector.peer-port=19112
      ;;
  esac
}

check_scenario() {
  require_web_commands
  require_node_commands

  local tmp_dir
  tmp_dir="$(mktemp -d)"
  trap "rm -rf '${tmp_dir}'" EXIT
  cp "${script_dir}/store.mjs" "${tmp_dir}/store.mjs"

  bash "${repo_root}/gradlew" -p "${repo_root}" "${web_build_task}" --quiet
  (
    cd "${tmp_dir}"
    npm init -y >/dev/null
    npm install --prefer-online coakka-v2-connector-node@2.5.2 >/dev/null
    node --check store.mjs
  )
  coakka_note "check ok: built Spring Boot web jar and verified Node.js store"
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
    -d '{"id":"cust-001","name":"Ada Lovelace","email":"ada@example.com","tier":"silver","notes":"spring to node smoke"}'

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
    coakka_launch_customer "${script_dir}/run.sh" 8081 19111 19112 --services store web
    ;;
  web)
    coakka_launch_customer "${script_dir}/run.sh" 8081 19111 --services web
    ;;
  store)
    coakka_launch_customer "${script_dir}/run.sh" 19112 --services store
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
