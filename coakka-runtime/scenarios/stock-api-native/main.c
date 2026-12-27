#include "stock.h"

#include <coakka/logger/core.h>
#include <coakka/logger/utils.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>

static const char category[] = "stock.lookup";

static bool logger_ok(coakka_logger_status_t status) {
    if (status == COAKKA_LOGGER_STATUS_OK) {
        return true;
    }
    fprintf(stderr, "Logger: %s\n", coakka_logger_status_name(status));
    return false;
}

static bool read_one(coakka_logger_core_handle_t *logger) {
    char name[64], message[160];
    coakka_logger_core_record_buffer_t record = {.struct_size = sizeof(record),
                                                 .category = name,
                                                 .category_capacity = sizeof(name),
                                                 .message = message,
                                                 .message_capacity = sizeof(message)};
    if (!logger_ok(coakka_logger_core_read_next(logger, 1000, &record)) ||
        record.level != COAKKA_LOGGER_LEVEL_INFO || record.category_length != strlen(category) ||
        memcmp(name, category, strlen(category)) != 0) {
        return false;
    }
    printf("LOG %.*s\n", (int)record.message_length, message);
    return fflush(stdout) == 0;
}

static bool run(stock_service *service, coakka_logger_core_handle_t *logger, bool failures) {
    const int count = failures ? 2 : 4;
    for (int call = 1; call <= count; ++call) {
        stock_result result;
        if (!stock_lookup(service, &result)) {
            return false;
        }
        uint64_t sequence;
        coakka_logger_status_t status =
            coakka_logger_core_log_info(logger, category, result.record, &sequence);
        // A full queue loses only this record. A different error fails the sample.
        if (status != COAKKA_LOGGER_STATUS_QUEUE_FULL && !logger_ok(status)) {
            return false;
        }
        if (!stock_respond(service, &result)) {
            return false;
        }
        if (call == 3 && !read_one(logger)) {
            return false;
        }
    }
    if (!stock_drain(service, failures) || !read_one(logger) || !read_one(logger)) {
        return false;
    }

    coakka_logger_core_stats_t stats = {.struct_size = sizeof(stats)};
    if (!logger_ok(coakka_logger_core_get_stats(logger, &stats))) {
        return false;
    }
    printf("Logger emitted=%" PRIu64 " delivered=%" PRIu64 " dropped=%" PRIu64 "\n",
           stats.emitted_count, stats.delivered_count, stats.dropped_count);
    return stats.queue_depth == 0 && stats.queue_high_watermark == 2;
}

int main(int argc, char **argv) {
    if (argc > 2 || (argc == 2 && strcmp(argv[1], "--failures") != 0)) {
        fputs("usage: stock-c [--failures]\n", stderr);
        return 2;
    }
    bool failures = argc == 2;
    coakka_logger_core_config_t config = coakka_logger_core_default_config();
    config.system_name = "stock-api";
    config.queue_capacity = 2;
    config.min_level = COAKKA_LOGGER_LEVEL_INFO;
    config.category_capacity = 64;
    config.message_capacity = 160;
    coakka_logger_core_handle_t *logger = NULL;
    if (!logger_ok(coakka_logger_core_create(&config, &logger))) {
        return 1;
    }
    stock_service service = {0};
    bool started = logger_ok(coakka_logger_core_start(logger));
    bool ok = started && stock_open(&service, failures) && run(&service, logger, failures);
    if (!stock_close(&service)) {
        ok = false;
    }
    if (started && !logger_ok(coakka_logger_core_stop(logger))) {
        ok = false;
    }
    coakka_logger_core_destroy(logger);
    if (!ok) {
        fputs("Stock API check failed\n", stderr);
    }
    return ok ? 0 : 1;
}
