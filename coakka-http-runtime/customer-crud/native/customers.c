#include "customers.h"

#include <signal.h>
#include <sqlite3.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <utf8proc.h>

_Static_assert(ATOMIC_BOOL_LOCK_FREE == 2, "the signal handler needs a lock-free flag");
static atomic_bool stopping;

static void request_stop(int signal_number) {
    (void)signal_number;
    atomic_store_explicit(&stopping, true, memory_order_relaxed);
}

bool customer_stopping(void) { return atomic_load_explicit(&stopping, memory_order_relaxed); }

static coakka_http_host_bytes_t bytes(const char *text) {
    const coakka_http_host_bytes_t view = {(const uint8_t *)text, strlen(text)};
    return view;
}

static bool public_paths(customer_options_t *options) {
    const char *web = getenv("CUSTOMER_WEB");
    if (!web || !*web) {
        options->app_root[0] = '\0';
        return true;
    }
    const int app = snprintf(options->app_root, sizeof(options->app_root), "%s/app", web);
    const int assets = snprintf(options->assets_root, sizeof(options->assets_root), "%s/assets", web);
    if (app < 0 || (size_t)app >= sizeof(options->app_root) || assets < 0 ||
        (size_t)assets >= sizeof(options->assets_root)) {
        fputs("CUSTOMER_WEB path too long\n", stderr);
        return false;
    }

    coakka_http_host_static_mount_t *page = &options->mounts[0];
    coakka_http_host_static_mount_init(page);
    page->url_prefix = bytes("/app");
    page->root_path = bytes(options->app_root);
    page->index_file = bytes("index.html");
    page->flags = COAKKA_HTTP_HOST_STATIC_SPA_FALLBACK;
    page->spa_fallback_file = bytes("index.html");
    page->cache_control = bytes("no-cache");

    coakka_http_host_static_mount_t *files = &options->mounts[1];
    coakka_http_host_static_mount_init(files);
    files->url_prefix = bytes("/assets");
    files->root_path = bytes(options->assets_root);
    files->cache_control = bytes("public, max-age=31536000, immutable");
    return true;
}

void customer_web(const customer_options_t *options, coakka_http_host_configuration_t *config) {
    if (options->app_root[0]) {
        config->static_mounts = options->mounts;
        config->static_mount_count = 2;
    }
}

bool customer_options(int argc, char **argv, customer_options_t *options) {
    options->port = 8080;
    options->database = ":memory:";
    for (int i = 1; i < argc; i += 2) {
        if (i + 1 == argc) {
            return false;
        }
        const char *value = argv[i + 1];
        if (!strcmp(argv[i], "--port")) {
            if (!*value || strlen(value) > 5 || strspn(value, "0123456789") != strlen(value)) {
                return false;
            }
            const unsigned long port = strtoul(value, NULL, 10);
            if (port > UINT16_MAX) {
                return false;
            }
            options->port = (uint16_t)port;
        } else if (!strcmp(argv[i], "--db") && *value) {
            options->database = value;
        } else {
            return false;
        }
    }
    return public_paths(options) && signal(SIGINT, request_stop) != SIG_ERR &&
           signal(SIGTERM, request_stop) != SIG_ERR;
}

enum binding { LIST = 1, CREATE, READ_ONE, UPDATE, REMOVE };

void customer_routes(coakka_http_host_route_t routes[CUSTOMER_ROUTE_COUNT]) {
    static const struct {
        enum binding binding;
        const char *method;
        const char *pattern;
    } api[CUSTOMER_ROUTE_COUNT] = {
        {LIST, "GET", "/customers"},           {CREATE, "POST", "/customers"},
        {READ_ONE, "GET", "/customers/{id}"},  {UPDATE, "PUT", "/customers/{id}"},
        {REMOVE, "DELETE", "/customers/{id}"},
    };
    for (size_t i = 0; i < CUSTOMER_ROUTE_COUNT; ++i) {
        coakka_http_host_route_t *route = &routes[i];
        coakka_http_host_route_init(route);
        route->route_id = api[i].binding;
        route->handler_binding_id = api[i].binding;
        route->method = bytes(api[i].method);
        route->encoded_path_pattern = bytes(api[i].pattern);
        if (api[i].binding == CREATE || api[i].binding == UPDATE) {
            coakka_http_host_body_policy_init(&route->body_policy);
            route->body_policy.enabled = 1;
            route->body_policy.accept_absent = 1;
            route->body_policy.accept_other = 1;
            route->body_policy.max_body_bytes = 4096;
        }
    }
}

/* Both modes use one connection and the same prepared statements. The main
 * reader completes an operation before dispatching another, including on stop. */
struct customer_store {
    sqlite3 *db;
    sqlite3_stmt *name;
    sqlite3_stmt *query[CUSTOMER_ROUTE_COUNT + 1];
};

bool customer_close(customer_store_t *store) {
    if (!store) {
        return true;
    }
    bool ok = sqlite3_finalize(store->name) == SQLITE_OK;
    for (int i = LIST; i <= REMOVE; ++i) {
        if (sqlite3_finalize(store->query[i]) != SQLITE_OK) {
            ok = false;
        }
    }
    if (sqlite3_close(store->db) != SQLITE_OK) {
        ok = false;
    }
    free(store);
    return ok;
}

customer_store_t *customer_open(const char *path) {
    static const char *const sql[] = {
        [LIST] = "SELECT json_object('id',id,'name',name) FROM customers ORDER BY id",
        [CREATE] = "INSERT INTO customers(id,name) VALUES(?1,?2) "
                   "RETURNING json_object('id',id,'name',name)",
        [READ_ONE] = "SELECT json_object('id',id,'name',name) FROM customers WHERE id=?1",
        [UPDATE] = "UPDATE customers SET name=?2 WHERE id=?1 "
                   "RETURNING json_object('id',id,'name',name)",
        [REMOVE] = "DELETE FROM customers WHERE id=?1 RETURNING id",
    };
    /* CASE keeps malformed JSON away from the extractors. Keep the quoted
     * token too, since older SQLite versions can truncate text at a NUL. */
    const char *read_name = "SELECT ?1 -> '$.name', json_extract(?1,'$.name') "
                            "WHERE CASE WHEN json_valid(?1) THEN json_type(?1,'$.name')='text' END";
    customer_store_t *store = calloc(1, sizeof(*store));
    if (!store) {
        return NULL;
    }
    if (sqlite3_open(path, &store->db) != SQLITE_OK) {
        goto failure;
    }
    sqlite3_limit(store->db, SQLITE_LIMIT_LENGTH, 1024 * 1024);
    if (sqlite3_exec(store->db,
                     "CREATE TABLE IF NOT EXISTS customers ("
                     "id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL)",
                     NULL, NULL, NULL) != SQLITE_OK ||
        sqlite3_prepare_v2(store->db, read_name, -1, &store->name, NULL) != SQLITE_OK) {
        goto failure;
    }
    for (int i = LIST; i <= REMOVE; ++i) {
        if (sqlite3_prepare_v2(store->db, sql[i], -1, &store->query[i], NULL) != SQLITE_OK) {
            goto failure;
        }
    }
    return store;

failure:
    fprintf(stderr, "open customer store: %s\n", sqlite3_errmsg(store->db));
    customer_close(store);
    return NULL;
}

enum { ID_BYTES = 36, NAME_BYTES = 80 };

static bool read_id(const coakka_http_host_request_event_t *event, char *id) {
    coakka_http_host_path_parameter_t param;
    if (!coakka_http_host_request_path_parameter(event, 0, &param) ||
        param.encoded_value.size != ID_BYTES) {
        return false;
    }
    for (size_t i = 0; i < ID_BYTES; ++i) {
        const uint8_t c = param.encoded_value.data[i];
        const bool dash = i == 8 || i == 13 || i == 18 || i == 23;
        if (dash ? c != '-' : !((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f'))) {
            return false;
        }
        id[i] = (char)c;
    }
    id[ID_BYTES] = '\0';
    return true;
}

static void new_id(char *id) {
    uint8_t random[16];
    sqlite3_randomness(sizeof(random), random);
    /* UUID version 4 and variant bits. The database's primary key rejects collisions. */
    random[6] = (random[6] & 0x0f) | 0x40;
    random[8] = (random[8] & 0x3f) | 0x80;
    static const char hex[] = "0123456789abcdef";
    for (size_t i = 0; i < sizeof(random); ++i) {
        if (i == 4 || i == 6 || i == 8 || i == 10) {
            *id++ = '-';
        }
        *id++ = hex[random[i] >> 4];
        *id++ = hex[random[i] & 15];
    }
    *id = '\0';
}

static bool whitespace(int32_t codepoint) {
    const utf8proc_category_t category = utf8proc_category(codepoint);
    return (codepoint >= 9 && codepoint <= 13) || codepoint == 0x85 ||
           category == UTF8PROC_CATEGORY_ZS || category == UTF8PROC_CATEGORY_ZL ||
           category == UTF8PROC_CATEGORY_ZP;
}

/* Validate the entire document before JSON extraction, then check the decoded
 * name separately. Its limit counts bytes after trimming Unicode whitespace. */
static bool valid_document(coakka_http_host_bytes_t body) {
    if (!body.size) {
        return false;
    }
    for (size_t i = 0; i < body.size;) {
        int32_t codepoint;
        const utf8proc_ssize_t count =
            utf8proc_iterate(body.data + i, (utf8proc_ssize_t)(body.size - i), &codepoint);
        if (count <= 0 || codepoint == 0) {
            return false;
        }
        i += (size_t)count;
    }
    return true;
}

/* SQLite has already selected and validated this JSON string. Skip escaped
 * backslashes so a literal "\\u0000" remains an ordinary six-character name. */
static bool has_nul_escape(const unsigned char *token, int size) {
    for (int i = 0; i < size; ++i) {
        if (token[i] == '\\') {
            if (size - i >= 6 && memcmp(token + i, "\\u0000", 6) == 0) {
                return true;
            }
            ++i;
        }
    }
    return false;
}

static int trimmed_name(const uint8_t *text, int size, char *name) {
    int first = -1, end = 0;
    for (int i = 0; i < size;) {
        int32_t codepoint;
        const int count = (int)utf8proc_iterate(text + i, size - i, &codepoint);
        if (count <= 0 || codepoint == 0 || codepoint == 0xfffd) {
            return 0;
        }
        if (!whitespace(codepoint)) {
            if (first < 0) {
                first = i;
            }
            end = i + count;
        }
        i += count;
    }
    if (first < 0 || end - first > NAME_BYTES) {
        return 0;
    }
    memcpy(name, text + first, (size_t)(end - first));
    return end - first;
}

/* Zero is a validation error, negative is a database error. */
static int read_name(sqlite3_stmt *query, coakka_http_host_bytes_t body, char *name) {
    if (!valid_document(body)) {
        return 0;
    }
    int size = -1;
    if (sqlite3_bind_text64(query, 1, (const char *)body.data, body.size, SQLITE_STATIC,
                            SQLITE_UTF8) == SQLITE_OK) {
        const int result = sqlite3_step(query);
        if (result == SQLITE_DONE) {
            size = 0;
        } else if (result == SQLITE_ROW) {
            const unsigned char *token = sqlite3_column_text(query, 0);
            const unsigned char *text = sqlite3_column_text(query, 1);
            if (token && text) {
                size = has_nul_escape(token, sqlite3_column_bytes(query, 0))
                           ? 0
                           : trimmed_name(text, sqlite3_column_bytes(query, 1), name);
            }
        }
    }
    /* SQLite borrowed the request body. Detach before releasing the Core event. */
    const int status = sqlite3_reset(query);
    sqlite3_clear_bindings(query);
    return status == SQLITE_OK ? size : -1;
}

/* Produce one JSON object or a complete list. Stop before the next row would
 * exceed the accepted HTTP response limit. SQLite also caps the builder at
 * 1 MiB. Never send a partial list or apply an implicit row limit. */
static int collect(sqlite3 *db, sqlite3_stmt *query, bool list, uint64_t limit, char **json) {
    sqlite3_str *output = sqlite3_str_new(db);
    if (list) {
        sqlite3_str_appendchar(output, 1, '[');
    }
    bool first = true;
    int step;
    while ((step = sqlite3_step(query)) == SQLITE_ROW) {
        const unsigned char *row = sqlite3_column_text(query, 0);
        if (!row) {
            step = SQLITE_NOMEM;
            break;
        }
        const int size = sqlite3_column_bytes(query, 0);
        const uint64_t needed = (uint64_t)sqlite3_str_length(output) + (uint64_t)size +
                                (first ? 0u : 1u) + (list ? 1u : 0u);
        if (needed > limit) {
            step = SQLITE_TOOBIG;
            break;
        }
        if (!first) {
            sqlite3_str_appendchar(output, 1, ',');
        }
        sqlite3_str_append(output, (const char *)row, size);
        if (sqlite3_str_errcode(output) != SQLITE_OK) {
            step = sqlite3_str_errcode(output);
            break;
        }
        first = false;
    }
    if (list) {
        sqlite3_str_appendchar(output, 1, ']');
    }
    const int status = sqlite3_str_errcode(output);
    *json = sqlite3_str_finish(output);
    if (step != SQLITE_DONE) {
        return step;
    }
    if (status != SQLITE_OK) {
        return status;
    }
    if (first && !list) {
        return SQLITE_NOTFOUND;
    }
    return *json ? SQLITE_OK : SQLITE_NOMEM;
}

static int execute(customer_store_t *store, uint64_t binding, const char *id, const char *name,
                   int size, uint64_t limit, char **json) {
    sqlite3_stmt *query = store->query[binding];
    int status = SQLITE_OK;
    if (binding != LIST) {
        status = sqlite3_bind_text(query, 1, id, ID_BYTES, SQLITE_STATIC);
    }
    if (status == SQLITE_OK && size > 0) {
        status = sqlite3_bind_text(query, 2, name, size, SQLITE_STATIC);
    }
    if (status == SQLITE_OK) {
        if (binding == REMOVE) {
            status = sqlite3_step(query);
            if (status == SQLITE_ROW) {
                status = sqlite3_step(query);
                if (status == SQLITE_DONE) {
                    status = SQLITE_OK;
                }
            } else if (status == SQLITE_DONE) {
                status = SQLITE_NOTFOUND;
            }
        } else {
            status = collect(store->db, query, binding == LIST, limit, json);
        }
    }
    /* Finish the statement before reporting a successful mutation. */
    const int reset = sqlite3_reset(query);
    sqlite3_clear_bindings(query);
    return reset == SQLITE_OK ? status : reset;
}

static coakka_http_host_status_t respond(coakka_http_host_service_t *service,
                                         coakka_http_host_exchange_t exchange, uint32_t status,
                                         const char *json, const char *created_id) {
    coakka_http_host_response_t response;
    coakka_http_host_response_init(&response);
    response.status_code = status;
    coakka_http_host_header_t headers[2];
    char location[sizeof("/customers/") + ID_BYTES];
    if (json) {
        headers[0].name = bytes("content-type");
        headers[0].value = bytes("application/json");
        response.headers = headers;
        response.header_count = 1;
        response.body = bytes(json);
    }
    if (created_id) {
        snprintf(location, sizeof(location), "/customers/%s", created_id);
        headers[1].name = bytes("location");
        headers[1].value = bytes(location);
        response.header_count = 2;
    }
    return coakka_http_host_respond(service, exchange, &response);
}

coakka_http_host_status_t customer_handle(customer_store_t *store,
                                          coakka_http_host_service_t *service,
                                          const coakka_http_host_request_event_t *event,
                                          uint64_t response_limit) {
    const uint64_t binding = event->handler_binding_id;
    const coakka_http_host_exchange_t exchange = event->exchange;
    if (binding < LIST || binding > REMOVE) {
        return COAKKA_HTTP_HOST_INVALID_ARGUMENT;
    }
    char id[ID_BYTES + 1];
    if (binding == CREATE) {
        new_id(id);
    } else if (binding != LIST && !read_id(event, id)) {
        return respond(service, exchange, 400, "{\"error\":\"invalid_id\"}", NULL);
    }

    char name[NAME_BYTES];
    int size = 0;
    if (binding == CREATE || binding == UPDATE) {
        size = read_name(store->name, coakka_http_host_request_body(event), name);
        if (size == 0) {
            return respond(service, exchange, 400, "{\"error\":\"invalid_name\"}", NULL);
        }
    }

    char *json = NULL;
    const int result =
        size < 0 ? SQLITE_ERROR : execute(store, binding, id, name, size, response_limit, &json);
    coakka_http_host_status_t sent;
    if (result == SQLITE_NOTFOUND) {
        sent = respond(service, exchange, 404, "{\"error\":\"customer_not_found\"}", NULL);
    } else if (result == SQLITE_TOOBIG) {
        sent = respond(service, exchange, 503, "{\"error\":\"response_too_large\"}", NULL);
    } else if (result != SQLITE_OK) {
        fprintf(stderr, "customer operation: %s\n", sqlite3_errstr(result));
        sent = respond(service, exchange, 500, "{\"error\":\"storage_error\"}", NULL);
    } else if (binding == CREATE) {
        sent = respond(service, exchange, 201, json, id);
    } else {
        sent = respond(service, exchange, binding == REMOVE ? 204 : 200, json, NULL);
    }
    /* Successful respond copies the bytes. A refused response is never retried. */
    sqlite3_free(json);
    return sent;
}
