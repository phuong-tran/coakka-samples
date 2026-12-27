#include "stock.h"

#include <coakka/v2/control.h>
#include <coakka/v2/message_value.h>
#include <coakka/v2/runtime_startup.h>
#include <coakka/v2/transport.h>
#include <coakka/v2/utils.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <uuid/uuid.h>

static const char target[] = "inventory.lookup";
static const char missing_target[] = "inventory.missing";
static const char loopback[] = "127.0.0.1";
enum { body_limit = 64, request_ms = 1000, event_ms = 5000 };

static bool runtime_ok(coakka_v2_status_t status, const char *operation) {
    if (status == COAKKA_V2_OK) {
        return true;
    }
    fprintf(stderr, "%s: %s\n", operation, coakka_v2_status_name(status));
    return false;
}

static bool http_ok(coakka_http_host_status_t status, const char *operation) {
    if (status == COAKKA_HTTP_HOST_OK) {
        return true;
    }
    fprintf(stderr, "%s: %s\n", operation, coakka_http_host_status_name(status));
    return false;
}

static bool open_inventory(stock_service *service) {
    const coakka_v2_runtime_config_t config = {
        .system_name = "shop", .node_id = "local-shop", .strict_no_drop = 1};
    if (!runtime_ok(coakka_v2_runtime_create_native(&config, NULL, &service->runtime),
                    "create runtime")) {
        return false;
    }

    // Core selects separate request and reply lanes at native startup.
    const coakka_v2_network_options_t network = {.struct_size = sizeof(network),
                                                 .fields = COAKKA_V2_NETWORK_FIELD_MODE,
                                                 .mode = COAKKA_V2_NETWORK_EMBEDDED};
    service->handles.struct_size = sizeof(service->handles);
    if (!runtime_ok(coakka_v2_runtime_apply_network_options(service->runtime, &network),
                    "embedded mode") ||
        !runtime_ok(coakka_v2_runtime_get_host_handles(service->runtime, &service->handles),
                    "export handles")) {
        return false;
    }
    service->exported = true;
    const coakka_v2_endpoint_t local = {
        .host = loopback, .weight = 1, .flags = COAKKA_V2_ENDPOINT_FLAG_LOCAL};
    const coakka_v2_route_t route = {.target = target,
                                     .strategy = COAKKA_V2_ROUTE_STRATEGY_SINGLE_OWNER,
                                     .endpoints = &local,
                                     .endpoint_count = 1};
    const coakka_v2_control_snapshot_t snapshot = {
        .generation = 1, .routes = &route, .route_count = 1};
    if (!runtime_ok(coakka_v2_runtime_apply_control_snapshot(service->runtime, &snapshot),
                    "register route") ||
        !runtime_ok(coakka_v2_runtime_start(service->runtime), "start runtime")) {
        return false;
    }
    service->started = true;
    return runtime_ok(coakka_v2_runtime_request_reader_create(service->runtime, &service->handles,
                                                              &service->reader),
                      "attach reader") &&
           runtime_ok(coakka_v2_ask_client_create_ex(service->runtime, &service->handles,
                                                     &service->client),
                      "attach client");
}

static coakka_http_host_bytes_t bytes(const char *text) {
    return (coakka_http_host_bytes_t){(const uint8_t *)text, strlen(text)};
}

bool stock_open(stock_service *service, bool failures) {
    if (!open_inventory(service)) {
        return false;
    }
    coakka_http_host_configuration_t config;
    coakka_http_host_configuration_init(&config);
    config.bind_address = bytes(loopback);
    config.port = 0;
    config.protocol = COAKKA_HTTP_HOST_PROTOCOL_HTTP_1_1;
    config.limits.max_request_body_bytes = body_limit;

    const uint32_t count = failures ? 2 : 1;
    coakka_http_host_route_t routes[2];
    for (uint32_t i = 0; i < count; ++i) {
        coakka_http_host_route_init(&routes[i]);
        routes[i].route_id = i + 1;
        routes[i].handler_binding_id = i + 1;
        routes[i].method = bytes("POST");
        routes[i].encoded_path_pattern = bytes(i == 0 ? "/stock" : "/stock/missing");
    }

    coakka_http_host_issue_t issue;
    coakka_http_host_issue_init(&issue);
    uint32_t failed_route;
    uint16_t port;
    if (!http_ok(
            coakka_http_host_service_create(&config, routes, count, &service->http, &failed_route),
            "create HTTP") ||
        !http_ok(coakka_http_host_service_start(service->http, &issue), "start HTTP") ||
        !http_ok(coakka_http_host_service_port(service->http, &port), "read port")) {
        return false;
    }
    printf("READY %u\n", (unsigned)port);
    return fflush(stdout) == 0;
}

static bool equals(coakka_v2_message_span_t span, const char *text) {
    return span.size == strlen(text) && memcmp(span.data, text, span.size) == 0;
}

// The worker reads only the request delivered by Runtime. The original frame
// must remain live until Core has copied its return address and correlation.
static bool answer(stock_service *service, const coakka_v2_owned_frame_t *frame) {
    const uint8_t *data = coakka_v2_owned_frame_data(frame);
    size_t size = coakka_v2_owned_frame_size(frame);
    coakka_v2_message_value_owner_t *owner = NULL;
    coakka_v2_message_value_t request = {.struct_size = sizeof(request)};
    if (!runtime_ok(coakka_v2_client_decode_message_value(data, size, &owner, &request),
                    "decode request")) {
        return false;
    }
    bool valid = equals(request.address.target, target) && !request.delivery.one_way;
    const char *quantity = equals(request.payload, "tea") ? "7" : "unknown";
    coakka_v2_message_value_release(owner);
    if (!valid) {
        return false;
    }

    const coakka_v2_client_raw_reply_spec_t reply = {.struct_size = sizeof(reply),
                                                     .request_buf = data,
                                                     .request_len = size,
                                                     .source = target,
                                                     .payload = (const uint8_t *)quantity,
                                                     .payload_len = strlen(quantity)};
    uint8_t *buffer = NULL;
    size_t length = 0;
    if (!runtime_ok(coakka_v2_client_build_raw_reply(&reply, &buffer, &length), "build reply")) {
        return false;
    }
    bool ok = runtime_ok(coakka_v2_runtime_submit_envelope(service->runtime, buffer, length),
                         "submit reply");
    coakka_v2_client_bytes_release(buffer);
    return ok;
}

static bool handle_one(stock_service *service) {
    coakka_v2_owned_frame_t *frame = NULL;
    if (!runtime_ok(coakka_v2_request_reader_read(service->reader, request_ms, &frame),
                    "read lookup")) {
        return false;
    }
    bool ok = answer(service, frame);
    coakka_v2_owned_frame_release(frame);
    return ok;
}

static bool finish_lookup(stock_service *service, coakka_v2_ask_ticket_t *ticket, bool missing,
                          stock_result *result) {
    uint8_t *buffer = NULL;
    size_t size = 0;
    uint32_t kind = COAKKA_V2_CLIENT_RESULT_NONE;
    // A caller wait timeout means a pending ticket. Only an actual matched
    // deadletter for the deliberately absent target justifies this test's 503.
    if (!runtime_ok(coakka_v2_ask_ticket_await(ticket, request_ms, &kind, &buffer, &size),
                    "await lookup")) {
        return false;
    }

    bool ok = false;
    coakka_v2_message_value_owner_t *owner = NULL;
    if (!missing && kind == COAKKA_V2_CLIENT_RESULT_RESPONSE) {
        coakka_v2_message_value_t reply = {.struct_size = sizeof(reply)};
        if (runtime_ok(coakka_v2_client_decode_message_value(buffer, size, &owner, &reply),
                       "decode reply") &&
            equals(reply.address.correlation_id, result->id)) {
            bool found = equals(reply.payload, "7");
            ok = found || equals(reply.payload, "unknown");
            result->status = found ? 200 : 404;
            result->body = found ? "7" : "unknown";
            if (ok) {
                ++service->responses;
            }
        }
    } else if (missing && kind == COAKKA_V2_CLIENT_RESULT_DEADLETTER) {
        coakka_v2_deadletter_value_t letter = {.struct_size = sizeof(letter)};
        ok = runtime_ok(coakka_v2_client_decode_deadletter_value(buffer, size, &owner, &letter),
                        "decode deadletter") &&
             letter.reason == COAKKA_V2_DEADLETTER_REASON_ROUTE_MISS && letter.original &&
             equals(letter.original->address.message_id, result->id) &&
             equals(letter.original->address.target, missing_target);
        if (ok) {
            ++service->deadletters;
            result->status = 503;
            result->body = "unavailable";
        }
    }
    if (owner) {
        coakka_v2_message_value_release(owner);
    }
    coakka_v2_client_bytes_release(buffer);
    return ok;
}

bool stock_lookup(stock_service *service, stock_result *result) {
    coakka_http_host_request_event_t event;
    coakka_http_host_request_event_init(&event);
    if (!http_ok(coakka_http_host_take_request(service->http, event_ms, &event),
                 "receive HTTP request")) {
        return false;
    }
    bool missing = event.handler_binding_id == 2;
    bool valid =
        event.kind == COAKKA_HTTP_HOST_REQUEST && (event.handler_binding_id == 1 || missing);
    result->exchange = event.exchange;

    // Only the bounded SKU and exchange identity cross the HTTP lease.
    uint8_t sku[body_limit];
    size_t length = 0;
    if (valid) {
        coakka_http_host_bytes_t body = coakka_http_host_request_body(&event);
        length = body.size;
        valid = length <= sizeof(sku);
        if (valid && length) {
            memcpy(sku, body.data, length);
        }
    }
    if (!http_ok(coakka_http_host_release_request(service->http, &event), "release HTTP request") ||
        !valid) {
        return false;
    }

    uuid_t uuid;
    uuid_generate_random(uuid);
    uuid_unparse_lower(uuid, result->id);
    const coakka_v2_client_raw_request_spec_t request = {
        .struct_size = sizeof(request),
        .message_id = result->id,
        .source = "stock-api",
        .target = missing ? missing_target : target,
        .reply_to = "stock-api/replies",
        .payload = sku,
        .payload_len = length,
        .timeout_ms = request_ms,
        .delivery_hint = COAKKA_V2_CLIENT_DELIVERY_HINT_ROUTER_DEFAULT};
    uint8_t *buffer = NULL;
    size_t size = 0;
    if (!runtime_ok(coakka_v2_client_build_raw_request(&request, &buffer, &size), "build lookup")) {
        return false;
    }
    coakka_v2_ask_ticket_t *ticket = NULL;
    bool started = runtime_ok(coakka_v2_ask_client_begin(service->client, buffer, size, &ticket),
                              "begin lookup");
    coakka_v2_client_bytes_release(buffer);
    if (!started) {
        return false;
    }

    // A single application thread serves one local request before awaiting
    // its ticket. There is no worker for the test-only missing target.
    bool ok = (missing || handle_one(service)) && finish_lookup(service, ticket, missing, result);
    if (!ok) {
        coakka_v2_ask_ticket_cancel(ticket);
    }
    coakka_v2_ask_ticket_destroy(ticket);
    if (!ok) {
        return false;
    }
    int n = snprintf(result->record, sizeof(result->record), "{\"requestId\":\"%s\",\"status\":%u}",
                     result->id, result->status);
    return n > 0 && (size_t)n < sizeof(result->record);
}

bool stock_respond(stock_service *service, const stock_result *result) {
    const coakka_http_host_header_t header = {bytes("x-correlation-id"), bytes(result->id)};
    coakka_http_host_response_t response;
    coakka_http_host_response_init(&response);
    response.status_code = result->status;
    response.body = bytes(result->body);
    response.header_count = 1;
    response.headers = &header;
    if (!http_ok(coakka_http_host_respond(service->http, result->exchange, &response),
                 "send response")) {
        return false;
    }
    coakka_http_host_request_event_t event;
    coakka_http_host_request_event_init(&event);
    if (!http_ok(coakka_http_host_take_request(service->http, event_ms, &event),
                 "receive completion")) {
        return false;
    }
    bool matched = event.kind == COAKKA_HTTP_HOST_REQUEST_TERMINAL &&
                   event.exchange.slot == result->exchange.slot &&
                   event.exchange.generation == result->exchange.generation;
    return http_ok(coakka_http_host_release_request(service->http, &event), "release completion") &&
           matched;
}

bool stock_drain(stock_service *service, bool failures) {
    coakka_v2_runtime_stats_t stats = {.struct_size = sizeof(stats)};
    coakka_http_host_drain_state_t drain;
    return http_ok(coakka_http_host_service_begin_drain(service->http), "begin drain") &&
           http_ok(coakka_http_host_service_wait_drained(service->http, event_ms, &drain),
                   "wait for drain") &&
           drain == COAKKA_HTTP_HOST_DRAIN_COMPLETE &&
           http_ok(coakka_http_host_service_stop(service->http), "stop HTTP") &&
           runtime_ok(coakka_v2_runtime_get_stats(service->runtime, &stats), "read stats") &&
           service->responses == (failures ? 1u : 4u) &&
           service->deadletters == (failures ? 1u : 0u) &&
           stats.route_miss_count == service->deadletters &&
           stats.deadletter_count == service->deadletters;
}

bool stock_close(stock_service *service) {
    if (service->http &&
        !http_ok(coakka_http_host_service_destroy(&service->http), "destroy HTTP")) {
        // A retained service could still need its dependencies. This finite
        // program cannot recover an outstanding lease or claim a clean exit.
        _Exit(EXIT_FAILURE);
    }
    coakka_v2_ask_client_destroy(service->client);
    coakka_v2_request_reader_destroy(service->reader);
    bool ok =
        !service->started || runtime_ok(coakka_v2_runtime_stop(service->runtime), "stop runtime");
    if (service->runtime) {
        coakka_v2_runtime_destroy(service->runtime);
    }
    if (service->exported) {
        coakka_v2_host_handles_close(&service->handles);
    }
    return ok;
}
