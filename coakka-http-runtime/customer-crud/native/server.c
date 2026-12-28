#include "customers.h"

#include <stdio.h>
#include <stdlib.h>

static bool check(coakka_http_host_status_t status, const char *operation) {
    if (status == COAKKA_HTTP_HOST_OK) {
        return true;
    }
    fprintf(stderr, "%s: %s\n", operation, coakka_http_host_status_name(status));
    return false;
}

static bool serve(coakka_http_host_service_t *service, customer_store_t *store) {
    coakka_http_host_issue_t issue;
    coakka_http_host_issue_init(&issue);
    coakka_http_host_limits_t limits;
    coakka_http_host_limits_init(&limits);
    uint16_t port;
    if (!check(coakka_http_host_service_start(service, &issue), "start") ||
        !check(coakka_http_host_service_limits(service, &limits), "read accepted limits") ||
        !check(coakka_http_host_service_port(service, &port), "read port")) {
        return false;
    }
    printf("READY http://127.0.0.1:%u\n", (unsigned)port);
    fflush(stdout);

    bool draining = false;
    for (;;) {
        if (!draining && customer_stopping()) {
            if (!check(coakka_http_host_service_begin_drain(service), "begin drain")) {
                return false;
            }
            draining = true;
        }
        if (draining) {
            /* The sole reader must keep serving admitted requests while Core drains. */
            coakka_http_host_drain_state_t state;
            const coakka_http_host_status_t result =
                coakka_http_host_service_wait_drained(service, 0, &state);
            if (result != COAKKA_HTTP_HOST_TIMEOUT || state != COAKKA_HTTP_HOST_DRAIN_PENDING) {
                return check(result, "drain") && state == COAKKA_HTTP_HOST_DRAIN_COMPLETE;
            }
        }
        coakka_http_host_request_event_t event;
        coakka_http_host_request_event_init(&event);
        const coakka_http_host_status_t taken = coakka_http_host_take_request(service, 250, &event);
        if (taken == COAKKA_HTTP_HOST_TIMEOUT) {
            continue;
        }
        if (!check(taken, "receive event")) {
            return false;
        }
        coakka_http_host_status_t sent = COAKKA_HTTP_HOST_OK;
        if (event.kind == COAKKA_HTTP_HOST_REQUEST) {
            sent = customer_handle(store, service, &event, limits.max_response_body_bytes);
        }
        /* Even cancellation and terminal notifications are borrowed events. */
        if (!check(coakka_http_host_release_request(service, &event), "release event")) {
            return false;
        }
        if (sent != COAKKA_HTTP_HOST_STALE_EXCHANGE && !check(sent, "respond")) {
            return false;
        }
    }
}

int main(int argc, char **argv) {
    customer_options_t options;
    if (!customer_options(argc, argv, &options)) {
        fputs("usage: customer-c [--port PORT] [--db PATH]\n", stderr);
        return EXIT_FAILURE;
    }
    if (coakka_http_host_abi_version() != COAKKA_HTTP_HOST_ABI_VERSION) {
        fputs("HTTP SDK ABI mismatch\n", stderr);
        return EXIT_FAILURE;
    }
    customer_store_t *store = customer_open(options.database);
    if (!store) {
        return EXIT_FAILURE;
    }
    coakka_http_host_configuration_t config;
    coakka_http_host_configuration_init(&config);
    config.bind_address = (coakka_http_host_bytes_t){(const uint8_t *)"127.0.0.1", 9};
    config.port = options.port;
    customer_web(&options, &config);
    coakka_http_host_route_t routes[CUSTOMER_ROUTE_COUNT];
    customer_routes(routes);

    coakka_http_host_service_t *service = NULL;
    uint32_t failed_route;
    bool ok = check(coakka_http_host_service_create(&config, routes, CUSTOMER_ROUTE_COUNT, &service,
                                                    &failed_route),
                    "create");
    if (ok) {
        ok = serve(service, store);
        if (!check(coakka_http_host_service_destroy(&service), "close listener")) {
            ok = false;
        }
    }
    if (!customer_close(store)) {
        fputs("close customer store failed\n", stderr);
        ok = false;
    }
    if (!ok) {
        return EXIT_FAILURE;
    }
    puts("STOPPED");
    return EXIT_SUCCESS;
}
