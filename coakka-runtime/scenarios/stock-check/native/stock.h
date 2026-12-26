#ifndef STOCK_H
#define STOCK_H

#include <stdbool.h>

#include <coakka/v2/client.h>
#include <coakka/v2/utils.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef enum { LOCAL, CLIENT, WORKER, SLOW_WORKER, MISS, UNAVAILABLE, DEADLINE } stock_mode;

typedef struct {
    stock_mode mode;
    uint16_t port;
} stock_options;

typedef struct {
    coakka_v2_runtime_t *runtime;
    coakka_v2_host_handles_t handles;
    bool exported;
    bool started;
    coakka_v2_request_reader_t *reader;
    coakka_v2_ask_client_t *client;
} stock_host;

typedef struct {
    const char *id;
    const char *sku;
    const char *expected;
} stock_query;

extern const stock_query tea;
extern const stock_query ink;

bool stock_parse(int argc, char **argv, stock_options *options);
const char *stock_success(stock_mode mode);

// Start with a zeroed host. Close it even after partial startup.
bool stock_open(stock_host *host, stock_options options);
bool stock_close(stock_host *host);

// The caller owns each ticket and frame. These operations borrow only for the call.
bool stock_begin(stock_host *host, stock_mode mode, const stock_query *query,
                 coakka_v2_ask_ticket_t **ticket);
bool stock_verify(coakka_v2_ask_ticket_t *ticket, stock_mode mode, const stock_query *query);
bool stock_reply(stock_host *host, const coakka_v2_owned_frame_t *frame, bool slow);

// Check stdin for Enter or EOF between bounded reads on the sole reader.
bool stock_stop_requested(bool *stop);

#ifdef __cplusplus
}
#endif
#endif
