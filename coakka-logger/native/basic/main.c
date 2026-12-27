#include <coakka/logger/core.h>
#include <coakka/logger/utils.h>

#include <inttypes.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

static bool checked(coakka_logger_status_t status, const char *step) {
    if (status == COAKKA_LOGGER_STATUS_OK) {
        return true;
    }
    fprintf(stderr, "%s: %s\n", step, coakka_logger_status_name(status));
    return false;
}

static bool check_record(coakka_logger_core_handle_t *logger) {
    const char category[] = "samples.logger.native.c.basic";
    const char message[] = "{\"event\":\"hello\",\"language\":\"c\"}";
    uint64_t sequence = 0;
    if (!checked(coakka_logger_core_log_info(logger, category, message, &sequence), "write INFO")) {
        return false;
    }

    // The application supplies both buffers. Compare the returned byte lengths
    // before reading the contents, without assuming a trailing NUL.
    char name[96], text[160];
    coakka_logger_core_record_buffer_t record = {
        .struct_size = sizeof(record),
        .category = name,
        .category_capacity = sizeof(name),
        .message = text,
        .message_capacity = sizeof(text),
    };
    if (!checked(coakka_logger_core_read_next(logger, 1000, &record), "read INFO") ||
        sequence != 1 || record.sequence != sequence || record.level != COAKKA_LOGGER_LEVEL_INFO ||
        record.category_length != strlen(category) ||
        memcmp(name, category, strlen(category)) != 0 || record.message_length != strlen(message) ||
        memcmp(text, message, strlen(message)) != 0) {
        fputs("Missing or incorrect INFO record\n", stderr);
        return false;
    }
    coakka_logger_core_stats_t stats = {.struct_size = sizeof(stats)};
    if (!checked(coakka_logger_core_get_stats(logger, &stats), "read stats") ||
        stats.emitted_count != 1 || stats.delivered_count != 1 || stats.dropped_count != 0 ||
        stats.queue_depth != 0) {
        fputs("Unexpected Logger counters\n", stderr);
        return false;
    }
    printf("coakka_logger_record sequence=%" PRIu64 " level=%s category=%.*s message=%.*s\n",
           record.sequence, coakka_logger_level_name(record.level), (int)record.category_length,
           name, (int)record.message_length, text);
    printf("coakka_logger_stats emitted=%" PRIu64 " delivered=%" PRIu64 " dropped=%" PRIu64
           " language=c\n",
           stats.emitted_count, stats.delivered_count, stats.dropped_count);
    return true;
}

int main(void) {
    coakka_logger_core_info_t info = {.struct_size = sizeof(info)};
    if (!checked(coakka_logger_core_get_info(&info), "read info")) {
        return 1;
    }
    printf("coakka_logger_info abi=%u version=%s git=%s language=c\n", info.abi_version,
           info.runtime_version, info.git_commit);

    coakka_logger_core_config_t config = coakka_logger_core_default_config();
    config.system_name = "native-c-basic-logger";
    config.min_level = COAKKA_LOGGER_LEVEL_INFO;
    config.queue_capacity = 8;
    config.category_capacity = 96;
    config.message_capacity = 160;

    coakka_logger_core_handle_t *logger = NULL;
    if (!checked(coakka_logger_core_create(&config, &logger), "create")) {
        return 1;
    }
    bool started = checked(coakka_logger_core_start(logger), "start");
    bool ok = started && check_record(logger);
    if (started && !checked(coakka_logger_core_stop(logger), "stop")) {
        ok = false;
    }
    coakka_logger_core_destroy(logger);
    return ok ? 0 : 1;
}
