#ifndef _WIN32
#define _POSIX_C_SOURCE 200809L
#endif
#include "stock.h"

#include <coakka/v2/control.h>
#include <coakka/v2/runtime_startup.h>
#include <coakka/v2/transport.h>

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
#include <time.h>
#include <unistd.h>
#endif

static const char target[] = "inventory.stock";
static const char loopback[] = "127.0.0.1";
const stock_query tea = {"stock-tea", "sku:tea", "available:7"};
const stock_query ink = {"stock-ink", "sku:ink", "unknown-sku"};

bool stock_parse(int argc, char **argv, stock_options *options) {
    static const char *const modes[] = {"local", "client",      "worker",  "slow-worker",
                                        "miss",  "unavailable", "deadline"};
    for (size_t i = 0; argc >= 2 && i < sizeof(modes) / sizeof(modes[0]); ++i) {
        if (strcmp(argv[1], modes[i]) != 0) {
            continue;
        }
        options->mode = (stock_mode)i;
        options->port = 0;
        if (i == LOCAL || i == MISS) {
            return argc == 2;
        }
        if (argc != 3 || argv[2][strspn(argv[2], "0123456789")] != '\0') {
            break;
        }
        unsigned long port = strtoul(argv[2], NULL, 10);
        if (port == 0 || port > UINT16_MAX) {
            break;
        }
        options->port = (uint16_t)port;
        return true;
    }
    return false;
}

const char *stock_success(stock_mode mode) {
    switch (mode) {
    case WORKER:
    case SLOW_WORKER:
        return "STOPPED";
    case MISS:
        return "PASS miss";
    case UNAVAILABLE:
        return "PASS unavailable";
    case DEADLINE:
        return "PASS deadline";
    default:
        return "PASS stock";
    }
}

static bool check(coakka_v2_status_t status, const char *operation) {
    if (status == COAKKA_V2_OK) {
        return true;
    }
    fprintf(stderr, "%s: %s\n", operation, coakka_v2_status_name(status));
    return false;
}

bool stock_open(stock_host *host, stock_options options) {
    const bool worker = options.mode == WORKER || options.mode == SLOW_WORKER;
    const bool embedded = options.mode == LOCAL || options.mode == MISS;
    const coakka_v2_runtime_config_t config = {
        .system_name = "stock-demo",
        .node_id = worker ? "stock-worker" : "stock-client",
        .strict_no_drop = 1,
    };
    if (!check(coakka_v2_runtime_create_native(&config, NULL, &host->runtime), "create")) {
        return false;
    }

    coakka_v2_network_options_t network = {
        .struct_size = sizeof(network),
        .fields = COAKKA_V2_NETWORK_FIELD_MODE,
        .mode = embedded ? COAKKA_V2_NETWORK_EMBEDDED : COAKKA_V2_NETWORK_OUTBOUND_ONLY,
    };
    if (worker) {
        network.mode = COAKKA_V2_NETWORK_NODE;
        network.fields = COAKKA_V2_NETWORK_ALL_FIELDS;
        network.bind_host = network.advertise_host = loopback;
        network.bind_port = network.advertise_port = options.port;
    }
    if (!check(coakka_v2_runtime_apply_network_options(host->runtime, &network), "network")) {
        return false;
    }

    host->handles.struct_size = sizeof(host->handles);
    if (!check(coakka_v2_runtime_get_host_handles(host->runtime, &host->handles),
               "export handles")) {
        return false;
    }
    host->exported = true;

    // One snapshot names the handler. Only a remote caller needs its TCP address.
    const coakka_v2_endpoint_t endpoint = {
        .host = loopback,
        .port = options.port,
        .weight = 1,
        .flags = worker || embedded ? COAKKA_V2_ENDPOINT_FLAG_LOCAL : COAKKA_V2_ENDPOINT_FLAG_NONE,
    };
    const coakka_v2_route_t route = {
        .target = target,
        .strategy = COAKKA_V2_ROUTE_STRATEGY_SINGLE_OWNER,
        .endpoints = &endpoint,
        .endpoint_count = 1,
    };
    const coakka_v2_control_snapshot_t snapshot = {
        .generation = 1,
        .routes = &route,
        .route_count = 1,
    };
    if (!check(coakka_v2_runtime_apply_control_snapshot(host->runtime, &snapshot), "route") ||
        !check(coakka_v2_runtime_start(host->runtime), "start")) {
        return false;
    }
    host->started = true;
    if ((worker || options.mode == LOCAL) &&
        !check(
            coakka_v2_runtime_request_reader_create(host->runtime, &host->handles, &host->reader),
            "attach reader")) {
        return false;
    }
    return worker ||
           check(coakka_v2_ask_client_create_ex(host->runtime, &host->handles, &host->client),
                 "attach client");
}

bool stock_close(stock_host *host) {
    // Both attachments borrow the runtime and exported descriptors.
    coakka_v2_ask_client_destroy(host->client);
    coakka_v2_request_reader_destroy(host->reader);
    bool ok = !host->started || check(coakka_v2_runtime_stop(host->runtime), "stop");
    if (host->runtime) {
        coakka_v2_runtime_destroy(host->runtime);
    }
    if (host->exported) {
        coakka_v2_host_handles_close(&host->handles);
    }
    return ok;
}

static bool equals(coakka_v2_message_span_t bytes, const char *text) {
    return bytes.size == strlen(text) && memcmp(bytes.data, text, bytes.size) == 0;
}

static bool delay_reply(void) {
    puts("HANDLING");
    fflush(stdout);
#ifdef _WIN32
    Sleep(1200);
#else
    struct timespec delay = {.tv_sec = 1, .tv_nsec = 200000000};
    while (nanosleep(&delay, &delay) != 0) {
        if (errno != EINTR) {
            return false;
        }
    }
#endif
    return true;
}

bool stock_reply(stock_host *host, const coakka_v2_owned_frame_t *frame, bool slow) {
    const uint8_t *data = coakka_v2_owned_frame_data(frame);
    const size_t size = coakka_v2_owned_frame_size(frame);
    coakka_v2_message_value_owner_t *owner = NULL;
    coakka_v2_message_value_t request = {.struct_size = sizeof(request)};
    if (!check(coakka_v2_client_decode_message_value(data, size, &owner, &request),
               "read request")) {
        return false;
    }
    bool accepted = equals(request.address.target, target) && !request.delivery.one_way;
    const char *answer = equals(request.payload, "sku:tea") ? "available:7" : "unknown-sku";
    coakka_v2_message_value_release(owner);
    if (!accepted || (slow && !delay_reply())) {
        return false;
    }

    // Core copies correlation and return addressing from the still-live frame.
    const coakka_v2_client_raw_reply_spec_t reply = {
        .struct_size = sizeof(reply),
        .request_buf = data,
        .request_len = size,
        .source = target,
        .payload = (const uint8_t *)answer,
        .payload_len = strlen(answer),
    };
    uint8_t *bytes = NULL;
    size_t length = 0;
    if (!check(coakka_v2_client_build_raw_reply(&reply, &bytes, &length), "build reply")) {
        return false;
    }
    bool ok =
        check(coakka_v2_runtime_submit_envelope(host->runtime, bytes, length), "submit reply");
    coakka_v2_client_bytes_release(bytes);
    return ok;
}

static const char *destination(stock_mode mode) {
    return mode == MISS ? "inventory.missing" : target;
}

static uint32_t timeout_ms(stock_mode mode) { return mode == DEADLINE ? 350 : 3000; }

bool stock_begin(stock_host *host, stock_mode mode, const stock_query *query,
                 coakka_v2_ask_ticket_t **ticket) {
    const coakka_v2_client_raw_request_spec_t request = {
        .struct_size = sizeof(request),
        .message_id = query->id,
        .source = "store",
        .target = destination(mode),
        .reply_to = "store/replies",
        .payload = (const uint8_t *)query->sku,
        .payload_len = strlen(query->sku),
        .timeout_ms = timeout_ms(mode),
        .delivery_hint = COAKKA_V2_CLIENT_DELIVERY_HINT_ROUTER_DEFAULT,
    };
    uint8_t *bytes = NULL;
    size_t length = 0;
    if (!check(coakka_v2_client_build_raw_request(&request, &bytes, &length), "build request")) {
        return false;
    }
    bool ok = check(coakka_v2_ask_client_begin(host->client, bytes, length, ticket), "begin ask");
    coakka_v2_client_bytes_release(bytes);
    return ok;
}

static bool expected_failure(stock_mode mode, int32_t reason) {
    if (mode == MISS) {
        return reason == COAKKA_V2_DEADLETTER_REASON_ROUTE_MISS;
    }
    if (mode == DEADLINE) {
        return reason == COAKKA_V2_DEADLETTER_REASON_REMOTE_REPLY_TIMEOUT;
    }
    return mode == UNAVAILABLE && (reason == COAKKA_V2_DEADLETTER_REASON_REMOTE_TRANSPORT_FAILED ||
                                   reason == COAKKA_V2_DEADLETTER_REASON_ENDPOINT_UNAVAILABLE ||
                                   reason == COAKKA_V2_DEADLETTER_REASON_REMOTE_REPLY_TIMEOUT);
}

bool stock_verify(coakka_v2_ask_ticket_t *ticket, stock_mode mode, const stock_query *query) {
    uint32_t kind = COAKKA_V2_CLIENT_RESULT_NONE;
    uint8_t *bytes = NULL;
    size_t size = 0;
    // Leave time to observe Core's terminal reason after the request deadline.
    // A caller-side WOULD_BLOCK alone would only mean the ticket is still pending.
    if (!check(coakka_v2_ask_ticket_await(ticket, timeout_ms(mode) + 1000, &kind, &bytes, &size),
               "await terminal result")) {
        return false;
    }
    coakka_v2_message_value_owner_t *owner = NULL;
    bool ok = false;
    if (kind == COAKKA_V2_CLIENT_RESULT_RESPONSE) {
        coakka_v2_message_value_t reply = {.struct_size = sizeof(reply)};
        if (check(coakka_v2_client_decode_message_value(bytes, size, &owner, &reply),
                  "read reply")) {
            ok = (mode == CLIENT || mode == LOCAL) &&
                 equals(reply.address.correlation_id, query->id) &&
                 equals(reply.payload, query->expected);
        }
    } else if (kind == COAKKA_V2_CLIENT_RESULT_DEADLETTER) {
        coakka_v2_deadletter_value_t letter = {.struct_size = sizeof(letter)};
        if (check(coakka_v2_client_decode_deadletter_value(bytes, size, &owner, &letter),
                  "read failure")) {
            printf("%s (%d)\n", coakka_v2_deadletter_reason_name(letter.reason), letter.reason);
            ok = expected_failure(mode, letter.reason) && letter.original &&
                 equals(letter.original->address.message_id, query->id) &&
                 equals(letter.original->address.target, destination(mode));
        }
    }
    if (owner) {
        coakka_v2_message_value_release(owner);
    }
    coakka_v2_client_bytes_release(bytes);
    if (!ok) {
        fprintf(stderr, "unexpected result for %s\n", query->sku);
    }
    return ok;
}

bool stock_stop_requested(bool *stop) {
    *stop = false;
#ifdef _WIN32
    HANDLE input = GetStdHandle(STD_INPUT_HANDLE);
    if (GetFileType(input) == FILE_TYPE_CHAR) {
        if (_kbhit()) {
            int key = _getch();
            *stop = key == '\r' || key == 26;
        }
        return true;
    }
    if (GetFileType(input) == FILE_TYPE_PIPE) {
        DWORD bytes;
        if (!PeekNamedPipe(input, NULL, 0, NULL, &bytes, NULL)) {
            *stop = GetLastError() == ERROR_BROKEN_PIPE;
            return *stop;
        }
        if (!bytes) {
            return true;
        }
    }
    char ch;
    int count = _read(_fileno(stdin), &ch, 1);
#else
    struct pollfd input = {.fd = STDIN_FILENO, .events = POLLIN};
    int ready = poll(&input, 1, 0);
    if (ready < 0) {
        return errno == EINTR;
    }
    if (!ready) {
        return true;
    }
    char ch;
    ssize_t count = read(STDIN_FILENO, &ch, 1);
#endif
    if (count < 0) {
        return false;
    }
    *stop = count == 0 || ch == '\n';
    return true;
}
