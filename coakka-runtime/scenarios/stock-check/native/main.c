#include "stock.h"

#include <stdio.h>

// A bounded wait lets the single worker check for Enter without adding a thread.
static bool handle_one(stock_host *host, stock_mode mode) {
    coakka_v2_owned_frame_t *frame = NULL;
    uint32_t wait_ms = mode == LOCAL ? 3000 : 250;
    coakka_v2_status_t status = coakka_v2_request_reader_read(host->reader, wait_ms, &frame);
    if (mode != LOCAL && status == COAKKA_V2_ERR_WOULD_BLOCK) {
        return true;
    }
    if (status != COAKKA_V2_OK) {
        fprintf(stderr, "read: %s\n", coakka_v2_status_name(status));
        return false;
    }
    bool ok = stock_reply(host, frame, mode == SLOW_WORKER);
    coakka_v2_owned_frame_release(frame);
    return ok;
}

static bool ask(stock_host *host, stock_mode mode, const stock_query *query) {
    coakka_v2_ask_ticket_t *ticket = NULL;
    if (!stock_begin(host, mode, query, &ticket)) {
        return false;
    }
    // In local mode this same thread owns both sides of the exchange.
    bool ok = (mode != LOCAL || handle_one(host, mode)) && stock_verify(ticket, mode, query);
    coakka_v2_ask_ticket_destroy(ticket);
    return ok;
}

static bool run(stock_host *host, stock_options options) {
    if (options.mode == WORKER || options.mode == SLOW_WORKER) {
        printf("READY 127.0.0.1:%u\n", (unsigned)options.port);
        fflush(stdout);
        for (;;) {
            bool stop;
            if (!stock_stop_requested(&stop)) {
                return false;
            }
            if (stop) {
                return true;
            }
            if (!handle_one(host, options.mode)) {
                return false;
            }
        }
    }
    if (!ask(host, options.mode, &tea)) {
        return false;
    }
    return (options.mode != LOCAL && options.mode != CLIENT) || ask(host, options.mode, &ink);
}

int main(int argc, char **argv) {
    stock_options options;
    if (!stock_parse(argc, argv, &options)) {
        fputs(
            "usage: stock-c local | miss | (worker|slow-worker|client|deadline|unavailable) PORT\n",
            stderr);
        return 2;
    }
    stock_host host = {0};
    bool ok = stock_open(&host, options) && run(&host, options);
    if (!stock_close(&host) || !ok) {
        return 1;
    }
    puts(stock_success(options.mode));
    return 0;
}
