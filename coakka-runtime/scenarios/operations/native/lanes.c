#ifndef _WIN32
#define _POSIX_C_SOURCE 200809L
#endif
#include "lanes.h"

#include <stdio.h>
#ifdef _WIN32
#include <windows.h>

#include <bcrypt.h>
#else
#include <time.h>
#endif

bool new_token(char token[TOKEN_SPACE]) {
    uint8_t bytes[32];
#ifdef _WIN32
    if (BCryptGenRandom(NULL, bytes, sizeof(bytes), BCRYPT_USE_SYSTEM_PREFERRED_RNG) != 0) {
        return false;
    }
#else
    FILE *source = fopen("/dev/urandom", "rb");
    if (!source) {
        return false;
    }
    const size_t count = fread(bytes, 1, sizeof(bytes), source);
    if (fclose(source) != 0 || count != sizeof(bytes)) {
        return false;
    }
#endif
    const char digits[] = "0123456789abcdef";
    for (size_t i = 0; i < sizeof(bytes); ++i) {
        token[2 * i] = digits[bytes[i] >> 4];
        token[2 * i + 1] = digits[bytes[i] & 15];
    }
    token[TOKEN_SPACE - 1] = 0;
    return true;
}

static uint64_t now_ms(void) {
#ifdef _WIN32
    return GetTickCount64();
#else
    struct timespec time;
    if (clock_gettime(CLOCK_MONOTONIC, &time)) {
        return UINT64_MAX;
    }
    return (uint64_t)time.tv_sec * 1000 + (uint64_t)time.tv_nsec / 1000000;
#endif
}

uint64_t lane_deadline(void) {
    uint64_t now = now_ms();
    return now == UINT64_MAX ? 0 : now + 5000;
}

uint32_t lane_remaining(uint64_t deadline) {
    const uint64_t now = now_ms();
    return deadline > now ? (uint32_t)(deadline - now) : 0;
}
