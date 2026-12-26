#ifndef _WIN32
#define _POSIX_C_SOURCE 200809L
#endif
#include "warehouse.h"

#include <coakka/v2/control.h>
#include <coakka/v2/runtime_startup.h>
#include <coakka/v2/transport.h>
#include <coakka/v2/utils.h>

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <conio.h>
#include <io.h>
#include <winsock2.h>
#include <ws2tcpip.h>
#else
#include <arpa/inet.h>
#include <errno.h>
#include <poll.h>
#include <unistd.h>
#endif

static const char target[] = "warehouse.bin";
static const char notice[] = "stock.changed:tea:7";

bool checked(coakka_v2_status_t status, const char *operation) {
    if (status == COAKKA_V2_OK) {
        return true;
    }
    fprintf(stderr, "%s: %s\n", operation, coakka_v2_status_name(status));
    return false;
}

static bool port(const char *arg, uint16_t *value) {
    if (!*arg || arg[strspn(arg, "0123456789")]) {
        return false;
    }
    unsigned long number = strtoul(arg, NULL, 10);
    if (number == 0 || number > UINT16_MAX) {
        return false;
    }
    *value = (uint16_t)number;
    return true;
}

bool parse(int argc, char **argv, options *args) {
    if (argc < 2) {
        return false;
    }
    const char *mode = argv[1];
    if (!strcmp(mode, "stream") && argc == 2) {
        args->mode = STREAM_DEMO;
        return true;
    }
    if ((!strcmp(mode, "file") && argc == 4) || (!strcmp(mode, "pressure") && argc == 3)) {
        args->mode = argc == 4 ? FILE_DEMO : PRESSURE;
        args->root = argv[2];
        args->sha256 = argc == 4 ? argv[3] : NULL;
        return *args->root != 0;
    }
    if (argc == 4 && (!strcmp(mode, "replicas") || !strcmp(mode, "reload"))) {
        args->mode = !strcmp(mode, "replicas") ? REPLICAS : RELOAD;
        args->address = "127.0.0.1";
        return port(argv[2], &args->first) && port(argv[3], &args->second) &&
               args->first != args->second;
    }
    if (!strcmp(mode, "worker") && argc == 5) {
        args->mode = WORKER;
        args->label = argv[4];
        if (strcmp(args->label, "A") && strcmp(args->label, "B")) {
            return false;
        }
    } else if (argc == 4 && (!strcmp(mode, "client") || !strcmp(mode, "publish"))) {
        args->mode = !strcmp(mode, "client") ? CLIENT : PUBLISH;
    } else {
        return false;
    }
    args->address = argv[2];
    uint8_t address[16];
    return port(argv[3], &args->first) && (inet_pton(AF_INET, args->address, address) == 1 ||
                                           inet_pton(AF_INET6, args->address, address) == 1);
}

// Core copies the snapshot during apply. Both equal weights are declared once,
// leaving endpoint selection and generation enforcement with the runtime.
static coakka_v2_status_t routes(warehouse *host, const options *args, uint64_t generation) {
    const bool replicas = args->mode == REPLICAS;
    const coakka_v2_endpoint_t endpoints[] = {
        {.host = args->address,
         .port = generation == 1 ? args->first : args->second,
         .weight = 1,
         .flags =
             args->mode == WORKER ? COAKKA_V2_ENDPOINT_FLAG_LOCAL : COAKKA_V2_ENDPOINT_FLAG_NONE},
        {.host = args->address, .port = args->second, .weight = 1},
    };
    const coakka_v2_route_t route = {
        .target = target,
        .strategy = replicas ? COAKKA_V2_ROUTE_STRATEGY_WEIGHTED_ROUND_ROBIN
                             : COAKKA_V2_ROUTE_STRATEGY_SINGLE_OWNER,
        .endpoints = endpoints,
        .endpoint_count = replicas ? 2 : 1,
    };
    const coakka_v2_control_snapshot_t snapshot = {
        .generation = generation, .routes = &route, .route_count = 1};
    return coakka_v2_runtime_apply_control_snapshot(host->runtime, &snapshot);
}

bool warehouse_open(warehouse *host, const options *args) {
    const bool worker = args->mode == WORKER;
    const coakka_v2_runtime_config_t config = {
        .system_name = "warehouse-demo",
        .node_id = worker ? (*args->label == 'A' ? "bin-A" : "bin-B") : "store-client",
        .strict_no_drop = 1,
    };
    if (!checked(coakka_v2_runtime_create_native(&config, NULL, &host->runtime), "create")) {
        return false;
    }
    coakka_v2_network_options_t network = {
        .struct_size = sizeof(network),
        .fields = COAKKA_V2_NETWORK_FIELD_MODE,
        .mode = COAKKA_V2_NETWORK_OUTBOUND_ONLY,
    };
    if (worker) {
        network.mode = COAKKA_V2_NETWORK_NODE;
        network.fields = COAKKA_V2_NETWORK_ALL_FIELDS;
        network.bind_host = network.advertise_host = args->address;
        network.bind_port = network.advertise_port = args->first;
    }
    host->handles.struct_size = sizeof(host->handles);
    if (!checked(coakka_v2_runtime_apply_network_options(host->runtime, &network),
                 "configure network") ||
        !checked(coakka_v2_runtime_get_host_handles(host->runtime, &host->handles),
                 "export handles")) {
        return false;
    }
    host->exported = true;
    if (!checked(routes(host, args, 1), "configure route") ||
        !checked(coakka_v2_runtime_start(host->runtime), "start")) {
        return false;
    }
    host->started = true;
    if (worker) {
        return checked(
            coakka_v2_runtime_request_reader_create(host->runtime, &host->handles, &host->reader),
            "attach reader");
    }
    return checked(coakka_v2_ask_client_create_ex(host->runtime, &host->handles, &host->client),
                   "attach client");
}

bool warehouse_close(warehouse *host) {
    // Attachments borrow both runtime and descriptors. All frame and ticket
    // owners must have finished before this call.
    coakka_v2_request_reader_destroy(host->reader);
    coakka_v2_ask_client_destroy(host->client);
    bool ok = !host->started || checked(coakka_v2_runtime_stop(host->runtime), "stop");
    coakka_v2_runtime_destroy(host->runtime);
    if (host->exported) {
        coakka_v2_host_handles_close(&host->handles);
    }
    return ok;
}

static bool equals(coakka_v2_message_span_t payload, const char *expected) {
    return payload.size == strlen(expected) && !memcmp(payload.data, expected, payload.size);
}

bool warehouse_reply(warehouse *host, const coakka_v2_owned_frame_t *frame, const char *label) {
    const uint8_t *data = coakka_v2_owned_frame_data(frame);
    const size_t size = coakka_v2_owned_frame_size(frame);
    coakka_v2_message_value_owner_t *owner = NULL;
    coakka_v2_message_value_t message = {.struct_size = sizeof(message)};
    if (!checked(coakka_v2_client_decode_message_value(data, size, &owner, &message),
                 "decode request")) {
        return false;
    }
    const bool accepted = equals(message.address.target, target) && !message.delivery.one_way;
    const char *answer = "unknown";
    if (equals(message.payload, "locate")) {
        answer = label;
    } else if (accepted && equals(message.payload, notice)) {
        // This is an acknowledged application message. Record before replying.
        printf("RECEIVED %s\n", notice);
        fflush(stdout);
        answer = "recorded";
    }
    coakka_v2_message_value_release(owner);
    if (!accepted) {
        return false;
    }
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
    if (!checked(coakka_v2_client_build_raw_reply(&reply, &bytes, &length), "build reply")) {
        return false;
    }
    bool ok =
        checked(coakka_v2_runtime_submit_envelope(host->runtime, bytes, length), "submit reply");
    coakka_v2_client_bytes_release(bytes);
    return ok;
}

typedef enum { UNEXPECTED, BIN_A, BIN_B, RECORDED } answer;

static answer read_reply(coakka_v2_ask_ticket_t *ticket, const char *id) {
    uint8_t *bytes = NULL;
    size_t length = 0;
    uint32_t kind = 0;
    if (!checked(coakka_v2_ask_ticket_await(ticket, 3000, &kind, &bytes, &length), "await")) {
        return UNEXPECTED;
    }
    coakka_v2_message_value_owner_t *owner = NULL;
    coakka_v2_message_value_t message = {.struct_size = sizeof(message)};
    answer result = UNEXPECTED;
    if (kind == COAKKA_V2_CLIENT_RESULT_RESPONSE &&
        checked(coakka_v2_client_decode_message_value(bytes, length, &owner, &message),
                "decode response") &&
        equals(message.address.correlation_id, id)) {
        if (equals(message.payload, "A")) {
            result = BIN_A;
        }
        if (equals(message.payload, "B")) {
            result = BIN_B;
        }
        if (equals(message.payload, "recorded")) {
            result = RECORDED;
        }
    }
    if (owner) {
        coakka_v2_message_value_release(owner);
    }
    coakka_v2_client_bytes_release(bytes);
    if (result == UNEXPECTED) {
        fprintf(stderr, "unexpected ask result for %s (kind %u)\n", id, (unsigned)kind);
    }
    return result;
}

static answer ask(warehouse *host, const char *id, const char *payload) {
    const coakka_v2_client_raw_request_spec_t spec = {
        .struct_size = sizeof(spec),
        .message_id = id,
        .source = "store",
        .target = target,
        .reply_to = "store/replies",
        .payload = (const uint8_t *)payload,
        .payload_len = strlen(payload),
        .timeout_ms = 3000,
        .delivery_hint = COAKKA_V2_CLIENT_DELIVERY_HINT_ROUTER_DEFAULT,
    };
    uint8_t *bytes = NULL;
    size_t size = 0;
    if (!checked(coakka_v2_client_build_raw_request(&spec, &bytes, &size), "build request")) {
        return UNEXPECTED;
    }
    coakka_v2_ask_ticket_t *ticket = NULL;
    const coakka_v2_status_t status =
        coakka_v2_ask_client_begin(host->client, bytes, size, &ticket);
    coakka_v2_client_bytes_release(bytes);
    if (!checked(status, "begin ask")) {
        return UNEXPECTED;
    }
    const answer result = read_reply(ticket, id);
    coakka_v2_ask_ticket_destroy(ticket);
    return result;
}

const char *warehouse_call(warehouse *host, const options *args) {
    switch (args->mode) {
    case CLIENT: {
        answer result = ask(host, "locate", "locate");
        if (result == BIN_A) {
            return "BIN A";
        }
        if (result == BIN_B) {
            return "BIN B";
        }
        return NULL;
    }
    case PUBLISH:
        return ask(host, "tea-update", notice) == RECORDED ? "PASS publish" : NULL;
    case REPLICAS: {
        const char *ids[] = {"bin-1", "bin-2", "bin-3", "bin-4"};
        unsigned a = 0, b = 0;
        for (size_t i = 0; i < 4; ++i) {
            answer result = ask(host, ids[i], "locate");
            if (result == BIN_A) {
                ++a;
            } else if (result == BIN_B) {
                ++b;
            } else {
                return NULL;
            }
        }
        printf("A=%u B=%u\n", a, b);
        return a == 2 && b == 2 ? "PASS replicas" : NULL;
    }
    case RELOAD: {
        if (ask(host, "before", "locate") != BIN_A ||
            !checked(routes(host, args, 2), "reload route") ||
            ask(host, "after", "locate") != BIN_B) {
            return NULL;
        }
        coakka_v2_status_t stale = routes(host, args, 1);
        printf("generation 1 replay=%s\n", coakka_v2_status_name(stale));
        if (stale != COAKKA_V2_ERR_STALE_GENERATION || ask(host, "retained", "locate") != BIN_B) {
            return NULL;
        }
        return "PASS reload";
    }
    default:
        return NULL;
    }
}

bool stop_requested(bool *stop) {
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
