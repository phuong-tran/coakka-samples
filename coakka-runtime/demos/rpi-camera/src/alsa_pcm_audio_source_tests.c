#define _POSIX_C_SOURCE 200809L

#include "alsa_pcm_audio_source.h"

#include <alsa/asoundlib.h>
#include <errno.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

/* The ALSA null device exercises configuration and cleanup without a mic.
 * Only this test executable intercepts start and wait for deterministic faults.
 */
int __real_snd_pcm_start(snd_pcm_t *pcm);
int __real_snd_pcm_wait(snd_pcm_t *pcm, int timeout);

static unsigned starts;
static unsigned waits;
static bool fail_start;
static bool inject_overrun;

int __wrap_snd_pcm_start(snd_pcm_t *pcm) {
  ++starts;
  return fail_start ? -EIO : __real_snd_pcm_start(pcm);
}

int __wrap_snd_pcm_wait(snd_pcm_t *pcm, int timeout) {
  ++waits;
  if (waits == 1u) {
    return 0;
  }
  if (inject_overrun) {
    inject_overrun = false;
    if (snd_pcm_drop(pcm) < 0) {
      return -EIO;
    }
    return -EPIPE;
  }
  return __real_snd_pcm_wait(pcm, timeout);
}

static void check(bool ok, const char *message) {
  if (!ok) {
    fprintf(stderr, "%s\n", message);
    exit(EXIT_FAILURE);
  }
}

static coakka_v2_alsa_pcm_source_t *open_source(void) {
  char detail[256] = {0};
  coakka_v2_alsa_pcm_source_t *source =
      coakka_v2_alsa_pcm_source_open("null", detail, sizeof(detail));
  check(source != NULL, detail);
  return source;
}

int main(void) {
  uint8_t bytes[COAKKA_V2_CAMERA_AUDIO_FRAME_BYTES];
  coakka_v2_stream_frame_t frame = {0};
  coakka_v2_alsa_pcm_snapshot_t snapshot = {0};

  coakka_v2_alsa_pcm_source_t *source = open_source();
  coakka_v2_alsa_pcm_source_close(source);
  check(starts == 0u, "capture started without a reader");

  source = open_source();
  check(coakka_v2_alsa_pcm_source_next(source, bytes, sizeof(bytes) - 1u,
                                       &frame) == COAKKA_V2_ERR_INVALID_ARG &&
            starts == 0u,
        "an invalid read started capture");
  fail_start = true;
  check(coakka_v2_alsa_pcm_source_next(source, bytes, sizeof(bytes), &frame) ==
                COAKKA_V2_ERR_IO &&
            starts == 1u && waits == 0u,
        "a failed start must return an I/O error before waiting");
  coakka_v2_alsa_pcm_source_close(source);

  fail_start = false;
  source = open_source();
  check(coakka_v2_alsa_pcm_source_next(source, bytes, sizeof(bytes), &frame) ==
                COAKKA_V2_ERR_WOULD_BLOCK &&
            starts == 2u && waits == 1u,
        "first valid read must start capture before waiting");
  check(coakka_v2_alsa_pcm_source_next(source, bytes, sizeof(bytes), &frame) ==
                COAKKA_V2_OK &&
            starts == 2u && frame.size == sizeof(bytes) &&
            frame.dropped_before == 0u,
        "timeout must leave capture running");
  inject_overrun = true;
  check(coakka_v2_alsa_pcm_source_next(source, bytes, sizeof(bytes), &frame) ==
                COAKKA_V2_OK &&
            starts == 3u && frame.dropped_before == 1u,
        "overrun must restart capture and mark the gap");
  check(coakka_v2_alsa_pcm_source_next(source, bytes, sizeof(bytes), &frame) ==
                COAKKA_V2_OK &&
            starts == 3u && frame.dropped_before == 0u,
        "the recovered stream must continue without another start");
  check(coakka_v2_alsa_pcm_source_snapshot(source, &snapshot) == 0 &&
            snapshot.delivered_frames == 3u &&
            snapshot.recovered_overruns == 1u,
        "unexpected capture counters");
  coakka_v2_alsa_pcm_source_close(source);
  return EXIT_SUCCESS;
}
