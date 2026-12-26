#include <sqlite3.h>

// SQLite owns a copy after the Swift string's temporary UTF-8 storage expires.
static inline int bind_text_copy(sqlite3_stmt *statement, int index, const char *text, int bytes)
{
    return sqlite3_bind_text(statement, index, text, bytes, SQLITE_TRANSIENT);
}
