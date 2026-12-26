/* GnuCOBOL keeps indexed files in Berkeley DB: this writes their keys and records in key order, so that they can be compared with ours.
   Each entry: the size of the key, the key, the size of the record, the record. The sizes take 4 bytes, the high one first.
   cc read_bdb.c -o read_bdb -ldb */
#include <db.h>
#include <stdio.h>

static void put(const DBT *part) {
    for (int shift = 24; shift >= 0; shift -= 8) putchar(part->size >> shift & 255);
    fwrite(part->data, 1, part->size, stdout);
}

int main(int argc, char **argv) {
    DB *database;
    DBC *cursor;
    DBT key = {0}, record = {0};
    int status;

    if (argc != 2 || db_create(&database, NULL, 0)) return 2;
    if (database->open(database, NULL, argv[1], NULL, DB_UNKNOWN, DB_RDONLY, 0)) return 2;
    if (database->cursor(database, NULL, &cursor, 0)) return 2;
    while (!(status = cursor->get(cursor, &key, &record, DB_NEXT))) {
        put(&key);
        put(&record);
    }
    return status == DB_NOTFOUND ? 0 : 2;
}
