#ifndef _WIN32
#define _POSIX_C_SOURCE 200809L
#endif
#include "operations.h"

#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <conio.h>
#include <io.h>
#include <windows.h>
#else
#include <errno.h>
#include <poll.h>
#include <unistd.h>
#endif

bool checked(coakka_http_host_status_t status, const char *operation) {
    if (status == COAKKA_HTTP_HOST_OK) {
        return true;
    }
    fprintf(stderr, "%s: %s\n", operation, coakka_http_host_status_name(status));
    return false;
}

coakka_http_host_bytes_t text(const char *value) {
    const coakka_http_host_bytes_t view = {(const uint8_t *)value, strlen(value)};
    return view;
}

enum { PATH_CAPACITY = 4096, CONNECTIONS = 2, ROUTES = 6 };

static bool path(char *dest, const char *root, const char *relative) {
    int size = snprintf(dest, PATH_CAPACITY, "%s/%s", root, relative);
    if (size < 0 || size >= PATH_CAPACITY) {
        fputs("fixture path too long\n", stderr);
        return false;
    }
    return true;
}

static void route(coakka_http_host_route_t *item, enum binding id, const char *method,
                  const char *pattern) {
    coakka_http_host_route_init(item);
    item->route_id = id;
    item->handler_binding_id = id;
    item->method = text(method);
    item->encoded_path_pattern = text(pattern);
}

static void listener(coakka_http_host_configuration_t *config, coakka_http_host_route_t *status) {
    coakka_http_host_configuration_init(config);
    config->bind_address = text("127.0.0.1");
    config->port = 0;
    route(status, STATUS_PAGE, "GET", "/api/status");
}

static bool secure_service(const operations *app, coakka_http_host_service_t **out) {
    coakka_http_host_configuration_t config;
    coakka_http_host_route_t status;
    listener(&config, &status);
    char cert[PATH_CAPACITY], key[PATH_CAPACITY], ca[PATH_CAPACITY];
    if (!path(cert, app->root, "a/server.pem") || !path(key, app->root, "a/server.key") ||
        !path(ca, app->root, "a/ca.pem")) {
        return false;
    }

    config.security = COAKKA_HTTP_HOST_SECURITY_MUTUAL_TLS;
    config.credential_id = text("local-a");
    config.credential_generation = 1;
    config.certificate_chain_file = text(cert);
    config.private_key_file = text(key);
    config.trust_roots_file = text(ca);
    uint32_t failed;
    return checked(coakka_http_host_service_create(&config, &status, 1, out, &failed),
                   "create mTLS service");
}

static bool plain_service(const operations *app, uint16_t upstream,
                          coakka_http_host_service_t **out) {
    coakka_http_host_configuration_t config;
    coakka_http_host_route_t routes[ROUTES];
    listener(&config, &routes[0]);
    route(&routes[1], UPLOAD, "PUT", "/upload");
    coakka_http_host_body_policy_t *body = &routes[1].body_policy;
    coakka_http_host_body_policy_init(body);
    body->enabled = 1;
    body->accept_absent = 1;
    body->accept_other = 1;
    body->max_body_bytes = sizeof(app->upload.bytes);
    route(&routes[2], DOWNLOAD, "GET", "/download");
    route(&routes[3], EVENTS, "GET", "/events");
    route(&routes[4], SOCKET_ECHO, "GET", "/socket");
    routes[4].flags = COAKKA_HTTP_HOST_ROUTE_WEBSOCKET;
    route(&routes[5], VERSION_ONE, "GET", "/version");

    char public_dir[PATH_CAPACITY], token[PATH_CAPACITY];
    if (!path(public_dir, app->root, "public") || !path(token, app->root, "inspect.token")) {
        return false;
    }
    coakka_http_host_static_mount_t mount;
    coakka_http_host_static_mount_init(&mount);
    mount.url_prefix = text("/app");
    mount.root_path = text(public_dir);
    config.static_mounts = &mount;
    config.static_mount_count = 1;

    coakka_http_host_outbound_endpoint_t origin;
    coakka_http_host_outbound_endpoint_init(&origin);
    origin.node_id = text("local-origin");
    origin.connect_host = text("127.0.0.1");
    origin.connect_port = upstream;
    origin.http_authority = text("localhost");
    origin.available = 1;
    coakka_http_host_outbound_target_t target;
    coakka_http_host_outbound_target_init(&target);
    target.name = text("sample.origin");
    target.generation = 1;
    target.endpoints = &origin;
    target.endpoint_count = 1;
    config.outbound_targets = &target;
    config.outbound_target_count = 1;

    config.limits.max_connections = CONNECTIONS;
    config.monitor.initial_collection = COAKKA_HTTP_HOST_MONITOR_AGGREGATES;
    config.monitor.categories = COAKKA_HTTP_HOST_MONITOR_EXCHANGE;
    // Inspect is separate from aggregate monitoring. Its bearer file is outside
    // the only public mount, and this opt-in is confined to numeric loopback.
    coakka_http_host_inspection_options_t inspect;
    coakka_http_host_inspection_options_init(&inspect);
    inspect.allow_plaintext_loopback = 1;
    inspect.runtime_instance_id = 1;
    inspect.runtime_generation = 1;
    inspect.bearer_file = text(token);
    uint32_t failed;
    // Core copies all declarations before these stack values leave scope.
    return checked(coakka_http_host_service_create_with_inspection(&config, &inspect, routes,
                                                                   ROUTES, out, &failed),
                   "create service");
}

bool operations_create(operations *app, int argc, char **argv, coakka_http_host_service_t **out) {
    if (coakka_http_host_abi_version() != COAKKA_HTTP_HOST_ABI_VERSION) {
        fputs("HTTP SDK ABI mismatch\n", stderr);
        return false;
    }
    app->secure = argc == 3 && !strcmp(argv[1], "secure");
    if ((!app->secure && (argc != 4 || strcmp(argv[1], "serve"))) || !*argv[2]) {
        fputs("usage: serve ROOT UPSTREAM_PORT | secure ROOT\n", stderr);
        return false;
    }
    app->root = argv[2];
    if (app->secure) {
        return secure_service(app, out);
    }
    const unsigned long port = strtoul(argv[3], NULL, 10);
    if (argv[3][strspn(argv[3], "0123456789")] || !port || port > UINT16_MAX) {
        fputs("invalid upstream port\n", stderr);
        return false;
    }
    return plain_service(app, (uint16_t)port, out);
}

static bool prepare_switch(operations *app, coakka_http_host_service_t *service) {
    coakka_http_host_route_identity_t identity;
    coakka_http_host_route_identity_init(&identity);
    coakka_http_host_route_state_t routes[ROUTES];
    if (!checked(coakka_http_host_route_snapshot(service, routes, ROUTES, &identity), "snapshot")) {
        return false;
    }

    for (uint32_t i = 0; i < identity.route_count; ++i) {
        if (routes[i].route_id != VERSION_ONE) {
            continue;
        }
        coakka_http_host_rebind_request_init(&app->change);
        app->change.expected_route_generation = identity.route_generation;
        app->change.route_id = routes[i].route_id;
        app->change.expected_binding_revision = routes[i].binding_revision;
        app->change.new_handler_binding_id = VERSION_TWO;
        return true;
    }
    fputs("missing version route\n", stderr);
    return false;
}

bool operations_start(operations *app, coakka_http_host_service_t *service) {
    coakka_http_host_issue_t issue;
    coakka_http_host_issue_init(&issue);
    uint16_t port;
    if (!checked(coakka_http_host_service_start(service, &issue), "start") ||
        !checked(coakka_http_host_service_port(service, &port), "port")) {
        return false;
    }

    if (!app->secure) {
        coakka_http_host_limits_t limits;
        coakka_http_host_limits_init(&limits);
        if (!checked(coakka_http_host_service_limits(service, &limits), "limits") ||
            limits.max_connections != CONNECTIONS || !prepare_switch(app, service)) {
            return false;
        }
    }
    printf("READY %s://127.0.0.1:%u\n", app->secure ? "https" : "http", (unsigned)port);
    return fflush(stdout) == 0;
}

static bool rotate(operations *app, coakka_http_host_service_t *service) {
    char cert[PATH_CAPACITY], key[PATH_CAPACITY], ca[PATH_CAPACITY];
    if (!path(cert, app->root, "b/server.pem") || !path(key, app->root, "b/server.key") ||
        !path(ca, app->root, "b/ca.pem")) {
        return false;
    }

    coakka_http_host_tls_reload_request_t update;
    coakka_http_host_tls_reload_request_init(&update);
    update.security = COAKKA_HTTP_HOST_SECURITY_MUTUAL_TLS;
    update.expected_generation = 1;
    update.credential_generation = 2;
    update.credential_id = text("local-b");
    update.certificate_chain_file = text(cert);
    update.private_key_file = text(key);
    update.trust_roots_file = text(ca);
    coakka_http_host_tls_reload_outcome_t result;
    coakka_http_host_tls_reload_outcome_init(&result);
    if (!checked(coakka_http_host_tls_reload(service, &update, &result), "reload")) {
        return false;
    }
    if (result.reason != COAKKA_HTTP_HOST_TLS_RELOAD_APPLIED || !result.changed ||
        result.effective.generation != 2 || result.effective.security != update.security) {
        fprintf(stderr, "reload reason=%" PRIu32 "\n", result.reason);
        return false;
    }
    puts("ROTATED");
    return true;
}

static bool switch_handler(operations *app, coakka_http_host_service_t *service) {
    // A fresh activation with the original revision demonstrates stale-write
    // rejection. No handler is unloaded while old requests may still refer to it.
    if (app->change.activation_id == UINT64_MAX) {
        return false;
    }
    ++app->change.activation_id;
    coakka_http_host_rebind_outcome_t result;
    coakka_http_host_rebind_outcome_init(&result);
    if (!checked(coakka_http_host_rebind(service, &app->change, &result), "switch")) {
        return false;
    }
    if (result.effective_handler_binding_id == VERSION_TWO &&
        result.effective_binding_revision > app->change.expected_binding_revision) {
        if (result.code == COAKKA_HTTP_HOST_CONTROL_APPLIED && result.changed) {
            puts("SWITCHED");
            return true;
        }
        if (result.code == COAKKA_HTTP_HOST_CONTROL_REVISION_MISMATCH && !result.changed) {
            puts("STALE");
            return true;
        }
    }
    fprintf(stderr, "unexpected control result=%" PRIu32 "\n", result.code);
    return false;
}

static bool stats(coakka_http_host_service_t *service) {
    coakka_http_host_health_t health;
    coakka_http_host_health_init(&health);
    coakka_http_host_monitor_snapshot_t counters;
    coakka_http_host_monitor_snapshot_init(&counters);
    if (!checked(coakka_http_host_service_health(service, &health), "health") ||
        !checked(coakka_http_host_monitor_snapshot(service, &counters), "monitor")) {
        return false;
    }
    printf("admitted=%" PRIu64 " completed=%" PRIu64 " ready=%u\n", counters.admitted_requests,
           counters.exchange_completed, (unsigned)health.ready);
    if (!health.ready || !counters.collecting) {
        return false;
    }
    puts("STATS ready");
    return true;
}

static bool fetch(coakka_http_host_service_t *service) {
    coakka_http_host_outbound_request_t request;
    coakka_http_host_outbound_request_init(&request);
    request.logical_target = text("sample.origin");
    request.method = text("GET");
    request.target = text("/source");
    request.timeout_ms = 3000;
    coakka_http_host_outbound_call_t call;
    if (!checked(coakka_http_host_submit_outbound(service, &request, &call), "submit fetch")) {
        return false;
    }

    // This console issues one call at a time. Keep its terminal result borrowed
    // only through comparison and diagnostics, including a provider failure.
    coakka_http_host_outbound_event_t event;
    coakka_http_host_outbound_event_init(&event);
    if (!checked(coakka_http_host_take_outbound(service, 4000, &event), "await fetch")) {
        checked(coakka_http_host_cancel_outbound(service, call), "cancel fetch");
        return false;
    }
    bool matches = call.slot == event.call.slot && call.generation == event.call.generation;
    bool valid = event.reason == COAKKA_HTTP_HOST_OUTBOUND_RESPONSE &&
                 event.response_status == 200 && event.response_body.size == 6 &&
                 !memcmp(event.response_body.data, "origin", 6);
    bool network_failure = event.reason == COAKKA_HTTP_HOST_OUTBOUND_PROVIDER_FAILURE ||
                           event.reason == COAKKA_HTTP_HOST_OUTBOUND_DEADLINE_EXCEEDED;
    if (!matches || !valid) {
        printf("fetch reason=%" PRIu32 " phase=%" PRIu32 " provider=%" PRId32 " status=%u\n",
               event.reason, event.phase, event.provider_code, (unsigned)event.response_status);
    }
    if (!checked(coakka_http_host_release_outbound(service, &event), "release fetch")) {
        return false;
    }
    if (!matches || (!valid && !network_failure)) {
        return false;
    }
    puts(valid ? "FETCH origin" : "FETCH failed");
    return true;
}

// Sample stdin between bounded Core reads. An incomplete line cannot block
// request handling, and the same reader owns commands and service destruction.
static int next_byte(void) {
#ifdef _WIN32
    HANDLE input = GetStdHandle(STD_INPUT_HANDLE);
    if (GetFileType(input) == FILE_TYPE_CHAR) {
        if (!_kbhit()) {
            return -1;
        }
        const int key = _getche();
        return key == '\r' ? '\n' : key == 26 ? -2 : key;
    }
    if (GetFileType(input) == FILE_TYPE_PIPE) {
        DWORD count;
        if (!PeekNamedPipe(input, NULL, 0, NULL, &count, NULL)) {
            return GetLastError() == ERROR_BROKEN_PIPE ? -2 : -3;
        }
        if (!count) {
            return -1;
        }
    }
    unsigned char data;
    int size = _read(_fileno(stdin), &data, 1);
#else
    struct pollfd input = {.fd = STDIN_FILENO, .events = POLLIN};
    int ready = poll(&input, 1, 0);
    if (ready < 0) {
        return errno == EINTR ? -1 : -3;
    }
    if (!ready) {
        return -1;
    }
    unsigned char data;
    ssize_t size = read(STDIN_FILENO, &data, 1);
#endif
    if (size < 0) {
        return -3;
    }
    return size ? data : -2;
}

bool operations_command(operations *app, coakka_http_host_service_t *service, bool *stop) {
    for (;;) {
        const int byte = next_byte();
        if (byte == -1) {
            return true;
        }
        if (byte == -2) {
            *stop = true;
            return true;
        }
        if (byte <= 0 || app->used == sizeof(app->command) - 1) {
            fputs("invalid console input\n", stderr);
            return false;
        }
        if (byte == '\n') {
            break;
        }
        app->command[app->used++] = (char)byte;
    }
    if (app->used && app->command[app->used - 1] == '\r') {
        --app->used;
    }
    app->command[app->used] = 0;
    app->used = 0;
    bool ok;
    if (!strcmp(app->command, "stop")) {
        *stop = true;
        return true;
    } else if (app->secure && !strcmp(app->command, "rotate")) {
        ok = rotate(app, service);
    } else if (!app->secure && !strcmp(app->command, "fetch")) {
        ok = fetch(service);
    } else if (!app->secure && !strcmp(app->command, "stats")) {
        ok = stats(service);
    } else if (!app->secure && !strcmp(app->command, "switch")) {
        ok = switch_handler(app, service);
    } else {
        fputs("unknown command for listener mode\n", stderr);
        return false;
    }
    return fflush(stdout) == 0 && ok;
}
