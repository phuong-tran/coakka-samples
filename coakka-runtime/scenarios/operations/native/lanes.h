#ifndef SAMPLE_LANES_H
#define SAMPLE_LANES_H

#include "warehouse.h"

enum { TOKEN_SPACE = 65, IO_TIMEOUT_MS = 3000 };

// Fresh per grant. Keep all token and grant bytes out of logs.
bool new_token(char token[TOKEN_SPACE]);

// Each transfer or session has one wait budget across progress updates.
uint64_t lane_deadline(void);
uint32_t lane_remaining(uint64_t deadline);

#endif
