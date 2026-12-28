#ifndef CUSTOMER_SAMPLE_H
#define CUSTOMER_SAMPLE_H

#include <coakka/http/host.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct customer_store customer_store_t;

typedef struct {
    uint16_t port;
    const char *database;
    /* These paths and descriptors stay alive through service creation. */
    char app_root[4096];
    char assets_root[4096];
    coakka_http_host_static_mount_t mounts[2];
} customer_options_t;

/* The path borrows argv. Only the main thread operates the store and HTTP reader. */
bool customer_options(int argc, char **argv, customer_options_t *options);
void customer_web(const customer_options_t *options, coakka_http_host_configuration_t *config);
bool customer_stopping(void);
customer_store_t *customer_open(const char *path);
bool customer_close(customer_store_t *store);

enum { CUSTOMER_ROUTE_COUNT = 5 };
void customer_routes(coakka_http_host_route_t routes[CUSTOMER_ROUTE_COUNT]);

/* Respond synchronously to one leased request. Neither the store nor a response
 * retains any event bytes. The caller releases every event, including terminals. */
coakka_http_host_status_t customer_handle(customer_store_t *store,
                                          coakka_http_host_service_t *service,
                                          const coakka_http_host_request_event_t *event,
                                          uint64_t response_limit);

#ifdef __cplusplus
}
#endif
#endif
