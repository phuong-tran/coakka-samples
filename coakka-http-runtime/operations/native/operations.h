#ifndef SAMPLE_OPERATIONS_H
#define SAMPLE_OPERATIONS_H

#include <coakka/http/host.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

enum binding { STATUS_PAGE = 1, UPLOAD, DOWNLOAD, EVENTS, SOCKET_ECHO, VERSION_ONE, VERSION_TWO };

typedef struct {
    bool present;
    size_t size;
    uint8_t bytes[4096];
} upload_slot;

// The foreground reader owns all mutable application state. The root borrows argv.
typedef struct {
    const char *root;
    bool secure;
    coakka_http_host_rebind_request_t change;
    upload_slot upload;
    char command[32];
    size_t used;
} operations;

bool checked(coakka_http_host_status_t status, const char *operation);
coakka_http_host_bytes_t text(const char *value);

// Create transfers exactly one service to the caller. Start reads back accepted limits.
bool operations_create(operations *app, int argc, char **argv, coakka_http_host_service_t **out);
bool operations_start(operations *app, coakka_http_host_service_t *service);
bool operations_command(operations *app, coakka_http_host_service_t *service, bool *stop);

// Event and byte views are borrowed only through these synchronous calls.
coakka_http_host_status_t handle_request(upload_slot *slot, coakka_http_host_service_t *service,
                                         const coakka_http_host_request_event_t *event);
bool echo_turn(coakka_http_host_service_t *service);

#ifdef __cplusplus
}
#endif
#endif
