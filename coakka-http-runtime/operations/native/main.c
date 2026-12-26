#include "operations.h"

#include <stdio.h>

static bool dispatch(operations *app, coakka_http_host_service_t *service) {
    coakka_http_host_request_event_t event;
    coakka_http_host_request_event_init(&event);
    // A short bounded wait lets this same reader handle stdin and WebSocket traffic.
    const coakka_http_host_status_t taken = coakka_http_host_take_request(service, 25, &event);
    if (taken != COAKKA_HTTP_HOST_TIMEOUT) {
        if (!checked(taken, "take request")) {
            return false;
        }
        const coakka_http_host_status_t sent = handle_request(&app->upload, service, &event);
        if (!checked(coakka_http_host_release_request(service, &event), "release request")) {
            return false;
        }
        if (sent != COAKKA_HTTP_HOST_STALE_EXCHANGE && !checked(sent, "handle request")) {
            return false;
        }
    }
    return app->secure || echo_turn(service);
}

static bool run(operations *app, coakka_http_host_service_t *service) {
    if (!operations_start(app, service)) {
        return false;
    }
    bool stop = false;
    while (!stop) {
        if (!operations_command(app, service, &stop)) {
            return false;
        }
        if (!stop && !dispatch(app, service)) {
            return false;
        }
    }
    if (!checked(coakka_http_host_service_begin_drain(service), "begin drain")) {
        return false;
    }
    // Keep servicing requests already admitted before drain started.
    for (;;) {
        coakka_http_host_drain_state_t state;
        coakka_http_host_status_t status =
            coakka_http_host_service_wait_drained(service, 0, &state);
        if (status != COAKKA_HTTP_HOST_TIMEOUT || state != COAKKA_HTTP_HOST_DRAIN_PENDING) {
            return checked(status, "drain") && state == COAKKA_HTTP_HOST_DRAIN_COMPLETE;
        }
        if (!dispatch(app, service)) {
            return false;
        }
    }
}

int main(int argc, char **argv) {
    operations app = {0};
    coakka_http_host_service_t *service = NULL;
    if (!operations_create(&app, argc, argv, &service)) {
        return 1;
    }
    const bool ok = run(&app, service);
    if (!checked(coakka_http_host_service_destroy(&service), "close") || !ok) {
        return 1;
    }
    puts("STOPPED");
    return 0;
}
