#include <coakka/logger/core.h>
#include <coakka/logger/utils.h>

#include <inttypes.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

enum { attempts = 8, capacity = 2, message_capacity = 256 };
static const char category[] = "samples.logger.native.c.pressure";

static bool checked(coakka_logger_status_t status, const char *step) {
    if (status == COAKKA_LOGGER_STATUS_OK) {
        return true;
    }
    fprintf(stderr, "%s: %s\n", step, coakka_logger_status_name(status));
    return false;
}

static bool check_limits(coakka_logger_core_handle_t *logger) {
    char oversized[message_capacity + 2];
    memset(oversized, 'x', sizeof(oversized) - 1);
    oversized[sizeof(oversized) - 1] = '\0';
    uint64_t sequence = 0;
    coakka_logger_status_t status =
        coakka_logger_core_log_info(logger, category, oversized, &sequence);
    coakka_logger_core_stats_t stats = {.struct_size = sizeof(stats)};
    if (status != COAKKA_LOGGER_STATUS_RECORD_TOO_LARGE ||
        !checked(coakka_logger_core_get_stats(logger, &stats), "size counters") ||
        stats.emitted_count != 0 || stats.dropped_count != 0 || stats.queue_depth != 0) {
        fputs("Expected a size refusal before queue admission\n", stderr);
        return false;
    }
    printf("coakka_logger_oversized status=%s language=c\n", coakka_logger_status_name(status));

    // A direct below-level write is counted as a drop by native Logger.
    // It returns OK with no admitted sequence, unlike a queue refusal.
    if (coakka_logger_core_is_enabled_for_category(logger, category, COAKKA_LOGGER_LEVEL_DEBUG) ||
        !checked(coakka_logger_core_log_debug(logger, category, "filtered", &sequence),
                 "write DEBUG") ||
        sequence != 0 ||
        !checked(coakka_logger_core_get_stats(logger, &stats), "filter counters") ||
        stats.emitted_count != 0 || stats.queue_depth != 0 || stats.dropped_count != 1 ||
        stats.dropped_below_level_count != 1) {
        fputs("Expected one filtered DEBUG record\n", stderr);
        return false;
    }
    printf("coakka_logger_filtered belowLevel=%" PRIu64 " language=c\n",
           stats.dropped_below_level_count);
    return true;
}

static bool read_one(coakka_logger_core_handle_t *logger, uint64_t sequence, const char *expected) {
    char name[96], text[message_capacity];
    coakka_logger_core_record_buffer_t record = {
        .struct_size = sizeof(record),
        .category = name,
        .category_capacity = sizeof(name),
        .message = text,
        .message_capacity = sizeof(text),
    };
    return checked(coakka_logger_core_read_next(logger, 0, &record), "read INFO") &&
           record.sequence == sequence && record.level == COAKKA_LOGGER_LEVEL_INFO &&
           record.category_length == strlen(category) &&
           !memcmp(name, category, strlen(category)) && record.message_length == strlen(expected) &&
           !memcmp(text, expected, strlen(expected));
}

static bool check_pressure(coakka_logger_core_handle_t *logger) {
    uint64_t sequences[capacity];
    char messages[capacity][64];
    unsigned rejected = 0;
    for (unsigned index = 0; index < attempts; ++index) {
        char text[64];
        int length = snprintf(text, sizeof(text), "{\"event\":\"pressure\",\"index\":%u}", index);
        if (length < 0 || (size_t)length >= sizeof(text)) {
            return false;
        }
        uint64_t sequence = 0;
        coakka_logger_status_t status =
            coakka_logger_core_log_info(logger, category, text, &sequence);
        if (index < capacity) {
            if (!checked(status, "write INFO") || !sequence) {
                return false;
            }
            sequences[index] = sequence;
            memcpy(messages[index], text, (size_t)length + 1);
        } else if (status == COAKKA_LOGGER_STATUS_QUEUE_FULL) {
            ++rejected;
        } else {
            fputs("Expected QUEUE_FULL after the second INFO record\n", stderr);
            return false;
        }
    }

    coakka_logger_core_stats_t full = {.struct_size = sizeof(full)};
    if (!checked(coakka_logger_core_get_stats(logger, &full), "full queue") ||
        full.queue_capacity != capacity || full.queue_depth != capacity ||
        full.queue_high_watermark != capacity || full.delivered_count != 0 ||
        full.dropped_count != rejected) {
        fputs("Unexpected counters before drain\n", stderr);
        return false;
    }
    for (unsigned index = 0; index < capacity; ++index) {
        if (!read_one(logger, sequences[index], messages[index])) {
            fputs("Unexpected INFO record or order\n", stderr);
            return false;
        }
    }
    coakka_logger_core_stats_t stats = {.struct_size = sizeof(stats)};
    if (!checked(coakka_logger_core_get_stats(logger, &stats), "drained queue") ||
        stats.queue_depth != 0 || stats.emitted_count != capacity ||
        stats.delivered_count != capacity || stats.dropped_count != rejected ||
        stats.dropped_below_level_count != 0) {
        fputs("Unexpected counters after drain\n", stderr);
        return false;
    }
    printf("coakka_logger_pressure attempts=%d accepted=%" PRIu64
           " rejected=%u capacity=%u highWatermark=%u language=c\n",
           attempts, stats.emitted_count, rejected, full.queue_capacity, full.queue_high_watermark);
    printf("coakka_logger_stats emitted=%" PRIu64 " delivered=%" PRIu64 " dropped=%" PRIu64
           " language=c\n",
           stats.emitted_count, stats.delivered_count, stats.dropped_count);
    return true;
}

static bool run(bool pressure) {
    coakka_logger_core_config_t config = coakka_logger_core_default_config();
    config.system_name = "native-c-pressure-logger";
    config.queue_capacity = capacity;
    config.min_level = COAKKA_LOGGER_LEVEL_INFO;
    config.category_capacity = 96;
    config.message_capacity = message_capacity;
    coakka_logger_core_handle_t *logger = NULL;
    if (!checked(coakka_logger_core_create(&config, &logger), "create")) {
        return false;
    }
    bool started = checked(coakka_logger_core_start(logger), "start");
    bool ok = started && (pressure ? check_pressure(logger) : check_limits(logger));
    if (started && !checked(coakka_logger_core_stop(logger), "stop")) {
        ok = false;
    }
    coakka_logger_core_destroy(logger);
    return ok;
}

int main(void) {
    // A fresh instance isolates queue pressure from the earlier filtered write.
    return run(false) && run(true) ? 0 : 1;
}
