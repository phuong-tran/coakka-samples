#include "lanes.h"

#include <coakka/v2/stream_lane.h>
#include <stdio.h>
#include <string.h>

enum { FRAME_LIMIT = 1024, WINDOW = 4096, FRAME_COUNT = 3 };
static const char *const frames[FRAME_COUNT] = {"frame-1", "frame-2", "frame-3"};

// A source and sink have separate cursors. Each belongs to its single worker
// until the corresponding lane is stopped and its worker has joined.
typedef struct {
    size_t count;
} cursor;

static coakka_v2_status_t next(void *context, uint8_t *destination, size_t capacity,
                               coakka_v2_stream_frame_t *frame) {
    cursor *source = context;
    if (source->count == FRAME_COUNT) {
        return COAKKA_V2_ERR_CLOSED;
    }
    const char *payload = frames[source->count];
    size_t length = strlen(payload);
    if (length > capacity) {
        return COAKKA_V2_ERR_INVALID_ARG;
    }
    memcpy(destination, payload, length);
    frame->size = length;
    ++source->count;
    return COAKKA_V2_OK;
}

static coakka_v2_status_t consume(void *context, const uint8_t *bytes,
                                  const coakka_v2_stream_frame_t *frame) {
    cursor *sink = context;
    if (sink->count == FRAME_COUNT || frame->sequence != sink->count + 1) {
        return COAKKA_V2_ERR_INVALID_ARG;
    }
    // Verify in the callback. Neither the bytes nor the metadata can escape.
    const char *expected = frames[sink->count];
    if (frame->size != strlen(expected) || memcmp(bytes, expected, frame->size)) {
        return COAKKA_V2_ERR_INVALID_ARG;
    }
    ++sink->count;
    return COAKKA_V2_OK;
}

static bool prepare(coakka_v2_stream_lane_t *publisher, const char *id, cursor *source,
                    coakka_v2_stream_publish_grant_t *grant) {
    char token[TOKEN_SPACE];
    if (!new_token(token)) {
        return false;
    }
    const coakka_v2_stream_publish_spec_t publish = {
        .struct_size = sizeof(publish),
        .session_id = id,
        .authorization_token = token,
        .format_id = 1,
        .max_frame_bytes = FRAME_LIMIT,
        .source_next = next,
        .source_context = source,
    };
    grant->struct_size = sizeof(*grant);
    return checked(coakka_v2_stream_lane_prepare_publish_grant(publisher, &publish, grant),
                   "publish grant");
}

static bool ended(coakka_v2_stream_lane_t *lane, const char *id, uint32_t direction,
                  uint64_t deadline) {
    coakka_v2_stream_session_snapshot_t state = {.struct_size = sizeof(state)};
    if (!checked(coakka_v2_stream_lane_get_session(lane, id, direction, &state),
                 "observe stream")) {
        return false;
    }
    while (!state.terminal_mono_ns) {
        const uint32_t remaining = lane_remaining(deadline);
        if (!remaining ||
            !checked(coakka_v2_stream_lane_wait_session(lane, id, direction, state.update_sequence,
                                                        remaining, &state),
                     "wait stream")) {
            return false;
        }
    }
    printf("stream direction=%u state=%u result=%u frames=%llu\n", (unsigned)direction,
           (unsigned)state.state, (unsigned)state.result, (unsigned long long)state.frames);
    return state.state == COAKKA_V2_STREAM_STATE_ENDED &&
           state.result == COAKKA_V2_STREAM_RESULT_OK && state.frames == FRAME_COUNT &&
           state.last_sequence == FRAME_COUNT && state.dropped_frames == 0 &&
           checked(coakka_v2_stream_lane_forget_session(lane, id, direction), "forget stream");
}

static bool deliver(coakka_v2_stream_lane_t *publisher, coakka_v2_stream_lane_t *subscriber,
                    cursor *source, cursor *sink) {
    coakka_v2_stream_publish_grant_t grant = {0};
    if (!prepare(publisher, "shipment-frames", source, &grant)) {
        return false;
    }
    const coakka_v2_stream_subscribe_spec_t subscribe = {
        .struct_size = sizeof(subscribe),
        .session_id = grant.session_id,
        .authorization_token = grant.authorization_token,
        .remote_host = grant.owner.advertised_host,
        .remote_port = grant.owner.port,
        .format_id = grant.format_id,
        .max_frame_bytes = grant.max_frame_bytes,
        .initial_window_bytes = WINDOW,
        .timeout_ms = IO_TIMEOUT_MS,
        .consume = consume,
        .consumer_context = sink,
    };
    if (!checked(coakka_v2_stream_lane_subscribe(subscriber, &subscribe), "subscribe")) {
        return false;
    }
    const uint64_t deadline = lane_deadline();
    return ended(subscriber, grant.session_id, COAKKA_V2_STREAM_DIRECTION_SUBSCRIBE, deadline) &&
           ended(publisher, grant.session_id, COAKKA_V2_STREAM_DIRECTION_PUBLISH, deadline);
}

static bool cancel_prepared(coakka_v2_stream_lane_t *publisher, cursor *unused) {
    const char *id = "cancel-prepared";
    const uint32_t direction = COAKKA_V2_STREAM_DIRECTION_PUBLISH;
    coakka_v2_stream_publish_grant_t grant = {0};
    coakka_v2_stream_session_snapshot_t state = {.struct_size = sizeof(state)};
    if (!prepare(publisher, id, unused, &grant) ||
        !checked(coakka_v2_stream_lane_get_session(publisher, id, direction, &state),
                 "check prepared") ||
        state.state != COAKKA_V2_STREAM_STATE_PREPARED ||
        !checked(coakka_v2_stream_lane_cancel_session(publisher, id, direction),
                 "cancel session") ||
        !checked(coakka_v2_stream_lane_get_session(publisher, id, direction, &state),
                 "check cancel")) {
        return false;
    }
    printf("canceled state=%u result=%u\n", (unsigned)state.state, (unsigned)state.result);
    return state.state == COAKKA_V2_STREAM_STATE_CANCELED &&
           state.result == COAKKA_V2_STREAM_RESULT_CANCELED_BY_HOST &&
           checked(coakka_v2_stream_lane_forget_session(publisher, id, direction),
                   "forget canceled session");
}

const char *stream_example(void) {
    const coakka_v2_stream_lane_owned_config_t publishing = {
        .struct_size = sizeof(publishing),
        .lane = {.struct_size = sizeof(publishing.lane),
                 .flags = COAKKA_V2_STREAM_LANE_ENABLE_PUBLISHER,
                 .bind_host = "127.0.0.1",
                 .max_frame_bytes = FRAME_LIMIT,
                 .max_window_bytes = WINDOW,
                 .io_timeout_ms = IO_TIMEOUT_MS},
        .owner = {.struct_size = sizeof(publishing.owner),
                  .owner_instance_id = "warehouse-publisher",
                  .advertised_host = "127.0.0.1"},
    };
    const coakka_v2_stream_lane_config_t subscribing = {
        .struct_size = sizeof(subscribing),
        .flags = COAKKA_V2_STREAM_LANE_ENABLE_SUBSCRIBER,
        .max_frame_bytes = FRAME_LIMIT,
        .max_window_bytes = WINDOW,
        .io_timeout_ms = IO_TIMEOUT_MS,
    };
    cursor source = {0}, sink = {0}, unused = {0};
    coakka_v2_stream_lane_t *publisher = NULL, *subscriber = NULL;
    bool publishing_started = false, subscribing_started = false;
    bool ok = false;
    if (!checked(coakka_v2_stream_lane_create_owned_ex(&publishing, &publisher),
                 "create publisher") ||
        !checked(coakka_v2_stream_lane_create_ex(&subscribing, &subscriber), "create subscriber") ||
        !checked(coakka_v2_stream_lane_start(publisher), "start publisher")) {
        goto done;
    }
    publishing_started = true;
    if (!checked(coakka_v2_stream_lane_start(subscriber), "start subscriber")) {
        goto done;
    }
    subscribing_started = true;
    ok = deliver(publisher, subscriber, &source, &sink) && cancel_prepared(publisher, &unused);
done:
    // Keep callback contexts alive through every failure, stop and destroy.
    if (subscribing_started &&
        !checked(coakka_v2_stream_lane_stop(subscriber), "stop subscriber")) {
        ok = false;
    }
    if (publishing_started && !checked(coakka_v2_stream_lane_stop(publisher), "stop publisher")) {
        ok = false;
    }
    coakka_v2_stream_lane_destroy(subscriber);
    coakka_v2_stream_lane_destroy(publisher);
    return ok && source.count == FRAME_COUNT && sink.count == FRAME_COUNT && unused.count == 0
               ? "PASS stream"
               : NULL;
}
