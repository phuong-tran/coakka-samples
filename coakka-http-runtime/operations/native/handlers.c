#include "operations.h"

#include <string.h>

static coakka_http_host_status_t reply(coakka_http_host_service_t *service,
                                       coakka_http_host_exchange_t exchange, uint32_t status,
                                       const char *content_type, coakka_http_host_bytes_t body) {
    coakka_http_host_response_t response;
    coakka_http_host_response_init(&response);
    response.status_code = status;
    coakka_http_host_header_t header;
    if (content_type) {
        header.name = text("content-type");
        header.value = text(content_type);
        response.headers = &header;
        response.header_count = 1;
        response.body = body;
    }
    return coakka_http_host_respond(service, exchange, &response);
}

static coakka_http_host_status_t finish_events(coakka_http_host_service_t *service,
                                               coakka_http_host_exchange_t exchange) {
    coakka_http_host_sse_event_t update;
    coakka_http_host_sse_event_init(&update);
    update.data = text("ready");
    const coakka_http_host_status_t status = coakka_http_host_write_sse(service, exchange, &update);
    if (status != COAKKA_HTTP_HOST_OK) {
        return status;
    }
    return coakka_http_host_finish_response_stream(service, exchange, NULL, 0);
}

coakka_http_host_status_t handle_request(upload_slot *slot, coakka_http_host_service_t *service,
                                         const coakka_http_host_request_event_t *event) {
    const coakka_http_host_exchange_t exchange = event->exchange;
    if (event->kind == COAKKA_HTTP_HOST_RESPONSE_WRITABLE) {
        // The finite SSE route is the only streamed response. Wait for Core's first
        // writable notification before producing its single event.
        return finish_events(service, exchange);
    }
    if (event->kind != COAKKA_HTTP_HOST_REQUEST) {
        return COAKKA_HTTP_HOST_OK;
    }

    const coakka_http_host_bytes_t empty = {0};
    // Use the binding captured at admission, even if a later command changed it.
    switch (event->handler_binding_id) {
    case STATUS_PAGE:
        return reply(service, exchange, 200, "text/plain", text("online"));
    case UPLOAD: {
        const coakka_http_host_bytes_t body = coakka_http_host_request_body(event);
        // Core enforces the route limit. Keep the destination bound local to the copy.
        if (body.size > sizeof(slot->bytes)) {
            return COAKKA_HTTP_HOST_INVALID_ARGUMENT;
        }
        if (body.size) {
            memcpy(slot->bytes, body.data, body.size);
        }
        slot->size = body.size;
        slot->present = true;
        return reply(service, exchange, 204, NULL, empty);
    }
    case DOWNLOAD: {
        if (!slot->present) {
            return reply(service, exchange, 404, NULL, empty);
        }
        const coakka_http_host_bytes_t body = {slot->bytes, slot->size};
        return reply(service, exchange, 200, "application/octet-stream", body);
    }
    case EVENTS:
        return coakka_http_host_start_sse(service, exchange, NULL, 0);
    case SOCKET_ECHO:
        return coakka_http_host_accept_websocket(service, exchange, empty);
    case VERSION_ONE:
        return reply(service, exchange, 200, "text/plain", text("v1"));
    case VERSION_TWO:
        return reply(service, exchange, 200, "text/plain", text("v2"));
    default:
        return COAKKA_HTTP_HOST_INVALID_ARGUMENT;
    }
}

bool echo_turn(coakka_http_host_service_t *service) {
    coakka_http_host_websocket_event_t event;
    coakka_http_host_websocket_event_init(&event);
    const coakka_http_host_status_t taken = coakka_http_host_take_websocket(service, 0, &event);
    if (taken == COAKKA_HTTP_HOST_TIMEOUT) {
        return true;
    }
    if (!checked(taken, "take WebSocket")) {
        return false;
    }

    // A session can disappear after delivery. Never retry on a later session.
    coakka_http_host_status_t status = COAKKA_HTTP_HOST_OK;
    if (event.kind == COAKKA_HTTP_HOST_WEBSOCKET_TEXT) {
        status = coakka_http_host_send_websocket(service, event.session, event.kind, event.data);
        if (status == COAKKA_HTTP_HOST_CAPACITY_EXHAUSTED) {
            status = coakka_http_host_close_websocket(service, event.session, 1013, text("busy"));
        }
    } else if (event.kind == COAKKA_HTTP_HOST_WEBSOCKET_BINARY) {
        status = coakka_http_host_close_websocket(service, event.session, 1003, text("text only"));
    }
    if (!checked(coakka_http_host_release_websocket(service, &event), "release WebSocket")) {
        return false;
    }
    return status == COAKKA_HTTP_HOST_STALE_EXCHANGE || checked(status, "WebSocket reply");
}
