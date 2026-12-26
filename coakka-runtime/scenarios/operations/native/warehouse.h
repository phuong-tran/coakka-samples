#ifndef SAMPLE_WAREHOUSE_H
#define SAMPLE_WAREHOUSE_H

#include <coakka/v2/client.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef enum { WORKER, CLIENT, PUBLISH, REPLICAS, RELOAD, FILE_DEMO, PRESSURE, STREAM_DEMO } role;

typedef struct {
    role mode;
    const char *address;
    uint16_t first;
    uint16_t second;
    const char *label;
    const char *root;
    const char *sha256;
} options;

// Zero-initialize the host. Close on every exit, including partial startup.
typedef struct {
    coakka_v2_runtime_t *runtime;
    coakka_v2_host_handles_t handles;
    bool exported;
    bool started;
    coakka_v2_request_reader_t *reader;
    coakka_v2_ask_client_t *client;
} warehouse;

bool checked(coakka_v2_status_t status, const char *operation);
bool parse(int argc, char **argv, options *args);
bool warehouse_open(warehouse *host, const options *args);
bool warehouse_close(warehouse *host);
bool stop_requested(bool *stop);
bool warehouse_reply(warehouse *host, const coakka_v2_owned_frame_t *frame, const char *label);
const char *warehouse_call(warehouse *host, const options *args);
const char *file_example(const options *args);
const char *stream_example(void);

#ifdef __cplusplus
}
#endif
#endif
