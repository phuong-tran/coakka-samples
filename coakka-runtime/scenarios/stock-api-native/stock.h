#ifndef STOCK_API_H
#define STOCK_API_H

#include <coakka/http/host.h>
#include <coakka/v2/client.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

// One caller owns the listener, local worker and ask client. Zero-initialize
// before opening. Always close, including after a partial startup.
typedef struct {
    coakka_http_host_service_t *http;
    coakka_v2_runtime_t *runtime;
    coakka_v2_host_handles_t handles;
    bool exported;
    bool started;
    coakka_v2_request_reader_t *reader;
    coakka_v2_ask_client_t *client;
    unsigned responses;
    unsigned deadletters;
} stock_service;

// Only owned values survive a lookup. The body points to a string literal.
typedef struct {
    coakka_http_host_exchange_t exchange;
    char id[37];
    unsigned status;
    const char *body;
    char record[96];
} stock_result;

bool stock_open(stock_service *service, bool failures);
bool stock_lookup(stock_service *service, stock_result *result);
bool stock_respond(stock_service *service, const stock_result *result);
bool stock_drain(stock_service *service, bool failures);
bool stock_close(stock_service *service);

#ifdef __cplusplus
}
#endif
#endif
