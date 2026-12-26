#include "lanes.h"

#include <coakka/v2/file_lane.h>
#include <coakka/v2/utils.h>
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>

enum {
    FILE_BYTES = 65537,
    DIGEST_BYTES = COAKKA_V2_FILE_LANE_SHA256_BYTES,
    PATH_SPACE = 4096,
    SEND = COAKKA_V2_FILE_TRANSFER_DIRECTION_SEND,
    RECEIVE = COAKKA_V2_FILE_TRANSFER_DIRECTION_RECEIVE
};

static bool path(char *destination, const char *root, const char *file) {
    int length = snprintf(destination, PATH_SPACE, "%s/%s", root, file);
    return length > 0 && length < PATH_SPACE;
}

static bool absent(const char *filename) {
    struct stat info;
    return stat(filename, &info) != 0 && errno == ENOENT;
}

static bool digest_bytes(const char *hex, uint8_t *digest) {
    const char digits[] = "0123456789abcdef";
    if (strlen(hex) != 2 * DIGEST_BYTES) {
        return false;
    }
    for (size_t i = 0; i < DIGEST_BYTES; ++i) {
        const char *high = strchr(digits, hex[2 * i]);
        const char *low = strchr(digits, hex[2 * i + 1]);
        if (!high || !low) {
            return false;
        }
        digest[i] = (uint8_t)((high - digits) * 16 + (low - digits));
    }
    return true;
}

static bool matches(const char *file, const uint8_t *digest) {
    uint8_t actual[DIGEST_BYTES];
    uint64_t count;
    return checked(coakka_v2_file_sha256_path(file, actual, &count), "read file digest") &&
           count == FILE_BYTES && !memcmp(actual, digest, sizeof(actual));
}

static coakka_v2_status_t prepare(coakka_v2_file_lane_t *receiver, const char *id,
                                  const char *destination, const uint8_t *digest,
                                  coakka_v2_file_receive_grant_t *grant) {
    char token[TOKEN_SPACE];
    if (!new_token(token)) {
        return COAKKA_V2_ERR_IO;
    }
    coakka_v2_file_receive_spec_t receive = {
        .struct_size = sizeof(receive),
        .transfer_id = id,
        .authorization_token = token,
        .destination_path = destination,
        .expected_size = FILE_BYTES,
    };
    memcpy(receive.expected_sha256, digest, DIGEST_BYTES);
    grant->struct_size = sizeof(*grant);
    return coakka_v2_file_lane_prepare_receive_grant(receiver, &receive, grant);
}

static bool terminal(coakka_v2_file_lane_t *lane, const char *id, uint32_t direction,
                     uint64_t deadline, coakka_v2_file_transfer_snapshot_t *state) {
    state->struct_size = sizeof(*state);
    if (!checked(coakka_v2_file_lane_get_transfer(lane, id, direction, state),
                 "observe transfer")) {
        return false;
    }
    while (!state->terminal_mono_ns) {
        uint32_t remaining = lane_remaining(deadline);
        if (!remaining ||
            !checked(coakka_v2_file_lane_wait_transfer(lane, id, direction, state->update_sequence,
                                                       remaining, state),
                     "wait transfer")) {
            return false;
        }
    }
    return true;
}

static bool cancel_receive(coakka_v2_file_lane_t *receiver, const char *id) {
    // A prepared receive cancels synchronously. Forget releases the retained
    // record, so the next prepare can actually reuse the capacity.
    coakka_v2_file_transfer_snapshot_t state = {.struct_size = sizeof(state)};
    return checked(coakka_v2_file_lane_cancel_transfer(receiver, id, RECEIVE), "cancel receive") &&
           checked(coakka_v2_file_lane_get_transfer(receiver, id, RECEIVE, &state),
                   "check cancellation") &&
           state.state == COAKKA_V2_FILE_TRANSFER_STATE_CANCELED &&
           state.result == COAKKA_V2_FILE_TRANSFER_RESULT_CANCELED_BY_HOST &&
           checked(coakka_v2_file_lane_forget_transfer(receiver, id, RECEIVE), "forget receive");
}

static bool completed(const coakka_v2_file_transfer_snapshot_t *state) {
    return state->state == COAKKA_V2_FILE_TRANSFER_STATE_COMPLETED &&
           state->result == COAKKA_V2_FILE_TRANSFER_RESULT_OK &&
           state->transferred_bytes == FILE_BYTES;
}

static bool transfer(coakka_v2_file_lane_t *receiver, coakka_v2_file_lane_t *sender,
                     const char *source, const char *destination, const uint8_t *digest,
                     bool reject) {
    const char *id = reject ? "rejected" : "shipment";
    coakka_v2_file_receive_grant_t grant = {0};
    if (!checked(prepare(receiver, id, destination, digest, &grant), "prepare grant")) {
        return false;
    }
    // The grant pins a particular receiver. The local destination never leaves it.
    coakka_v2_file_send_spec_t send = {
        .struct_size = sizeof(send),
        .transfer_id = grant.transfer_id,
        .authorization_token = grant.authorization_token,
        .remote_host = grant.owner.advertised_host,
        .remote_port = grant.owner.port,
        .source_path = source,
        .expected_size = grant.expected_size,
        .timeout_ms = IO_TIMEOUT_MS,
    };
    memcpy(send.expected_sha256, grant.expected_sha256, DIGEST_BYTES);
    if (!checked(coakka_v2_file_lane_submit_send(sender, &send), "submit file")) {
        return false;
    }
    coakka_v2_file_transfer_snapshot_t sent, received;
    uint64_t deadline = lane_deadline();
    if (!terminal(sender, id, SEND, deadline, &sent)) {
        return false;
    }
    printf("file %s sender state=%u result=%u\n", id, (unsigned)sent.state, (unsigned)sent.result);
    if (reject) {
        // Source verification fails before network delivery. The receiver still
        // owns an unused grant, which the application explicitly cancels.
        return sent.state == COAKKA_V2_FILE_TRANSFER_STATE_FAILED &&
               sent.result == COAKKA_V2_FILE_TRANSFER_RESULT_SOURCE_CHANGED &&
               cancel_receive(receiver, id) && absent(destination);
    }
    return completed(&sent) && terminal(receiver, id, RECEIVE, deadline, &received) &&
           completed(&received) && matches(destination, digest);
}

static bool files(coakka_v2_file_lane_t *receiver, coakka_v2_file_lane_t *sender,
                  const options *args) {
    char source[PATH_SPACE], destination[PATH_SPACE], rejected[PATH_SPACE];
    uint8_t digest[DIGEST_BYTES];
    if (!path(source, args->root, "input.bin") || !path(destination, args->root, "output.bin") ||
        !path(rejected, args->root, "rejected.bin") || !absent(destination) || !absent(rejected) ||
        !digest_bytes(args->sha256, digest) || !matches(source, digest)) {
        fputs("expected a fresh directory and a verified 65537-byte input.bin\n", stderr);
        return false;
    }
    if (!transfer(receiver, sender, source, destination, digest, false)) {
        return false;
    }
    digest[0] ^= 1;
    return transfer(receiver, sender, source, rejected, digest, true);
}

static bool pressure(coakka_v2_file_lane_t *receiver, const char *root) {
    // No sender runs. Use a disposable root because Core may stage checkpoints.
    // Stop at 64 attempts even if the SDK's capacity changes.
    char ids[64][24];
    char destination[PATH_SPACE];
    const uint8_t digest[DIGEST_BYTES] = {0};
    coakka_v2_file_receive_grant_t grant = {0};
    for (size_t i = 0; i < 64; ++i) {
        snprintf(ids[i], sizeof(ids[i]), "pending-%zu", i);
        if (!path(destination, root, ids[i])) {
            return false;
        }
        coakka_v2_status_t status = prepare(receiver, ids[i], destination, digest, &grant);
        if (status == COAKKA_V2_OK) {
            continue;
        }
        coakka_v2_file_lane_stats_t stats = {.struct_size = sizeof(stats)};
        if (!checked(coakka_v2_file_lane_get_stats(receiver, &stats), "file stats")) {
            return false;
        }
        printf("admission=%s capacity=%zu prepared=%zu retained=%zu\n",
               coakka_v2_status_name(status), stats.queue_capacity, stats.prepared_receives,
               stats.retained_records);
        if (status != COAKKA_V2_ERR_WOULD_BLOCK || !i || stats.prepared_receives != i) {
            return false;
        }
        if (!cancel_receive(receiver, ids[0]) ||
            !checked(prepare(receiver, ids[i], destination, digest, &grant), "retry receive")) {
            return false;
        }
        for (size_t j = 1; j <= i; ++j) {
            if (!cancel_receive(receiver, ids[j])) {
                return false;
            }
        }
        return checked(coakka_v2_file_lane_get_stats(receiver, &stats), "final stats") &&
               stats.prepared_receives == 0 && stats.retained_records == 0;
    }
    fputs("no bounded refusal within the sample budget\n", stderr);
    return false;
}

const char *file_example(const options *args) {
    const coakka_v2_file_lane_owned_config_t incoming = {
        .struct_size = sizeof(incoming),
        .lane = {.struct_size = sizeof(incoming.lane),
                 .flags = COAKKA_V2_FILE_LANE_ENABLE_RECEIVER,
                 .bind_host = "127.0.0.1",
                 .queue_capacity = 2,
                 .max_file_size = FILE_BYTES,
                 .io_timeout_ms = IO_TIMEOUT_MS},
        .owner = {.struct_size = sizeof(incoming.owner),
                  .owner_instance_id = "warehouse-receiver",
                  .advertised_host = "127.0.0.1"},
    };
    const coakka_v2_file_lane_config_t outgoing = {
        .struct_size = sizeof(outgoing),
        .flags = COAKKA_V2_FILE_LANE_ENABLE_SENDER,
        .queue_capacity = 2,
        .max_file_size = FILE_BYTES,
        .io_timeout_ms = IO_TIMEOUT_MS,
    };
    coakka_v2_file_lane_t *receiver = NULL, *sender = NULL;
    bool receiver_started = false, sender_started = false;
    const char *success = NULL;
    if (!checked(coakka_v2_file_lane_create_owned_ex(&incoming, &receiver), "create receiver") ||
        !checked(coakka_v2_file_lane_start(receiver), "start receiver")) {
        goto done;
    }
    receiver_started = true;
    if (args->mode == PRESSURE) {
        if (pressure(receiver, args->root)) {
            success = "PASS pressure";
        }
    } else {
        if (!checked(coakka_v2_file_lane_create_ex(&outgoing, &sender), "create sender") ||
            !checked(coakka_v2_file_lane_start(sender), "start sender")) {
            goto done;
        }
        sender_started = true;
        if (files(receiver, sender, args)) {
            success = "PASS file";
        }
    }
done:
    if (sender_started && !checked(coakka_v2_file_lane_stop(sender), "stop sender")) {
        success = NULL;
    }
    if (receiver_started && !checked(coakka_v2_file_lane_stop(receiver), "stop receiver")) {
        success = NULL;
    }
    coakka_v2_file_lane_destroy(sender);
    coakka_v2_file_lane_destroy(receiver);
    return success;
}
