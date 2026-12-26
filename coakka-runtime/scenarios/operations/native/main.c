#include "warehouse.h"

#include <stdio.h>

static const char *serve(warehouse *host, const options *args) {
    printf("READY %s:%u\n", args->address, (unsigned)args->first);
    fflush(stdout);
    for (;;) {
        bool stop;
        if (!stop_requested(&stop)) {
            return NULL;
        }
        if (stop) {
            return "STOPPED";
        }
        coakka_v2_owned_frame_t *frame = NULL;
        coakka_v2_status_t status = coakka_v2_request_reader_read(host->reader, 250, &frame);
        if (status == COAKKA_V2_ERR_WOULD_BLOCK) {
            continue;
        }
        if (!checked(status, "read")) {
            return NULL;
        }
        bool ok = warehouse_reply(host, frame, args->label);
        coakka_v2_owned_frame_release(frame);
        if (!ok) {
            return NULL;
        }
    }
}

static const char *run(const options *args) {
    if (args->mode == STREAM_DEMO) {
        return stream_example();
    }
    if (args->mode == FILE_DEMO || args->mode == PRESSURE) {
        return file_example(args);
    }
    warehouse host = {0};
    const char *result = NULL;
    if (warehouse_open(&host, args)) {
        result = args->mode == WORKER ? serve(&host, args) : warehouse_call(&host, args);
    }
    return warehouse_close(&host) ? result : NULL;
}

int main(int argc, char **argv) {
    options args = {0};
    if (!parse(argc, argv, &args)) {
        fputs("usage: worker HOST PORT A|B | client|publish HOST PORT | replicas|reload PORT_A "
              "PORT_B | file ROOT SHA256 | pressure ROOT | stream\n",
              stderr);
        return 2;
    }
    const char *result = run(&args);
    if (!result) {
        fputs("warehouse check failed\n", stderr);
        return 1;
    }
    puts(result);
    return 0;
}
