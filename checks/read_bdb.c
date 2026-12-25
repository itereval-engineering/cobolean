/* GnuCOBOL keeps indexed files in Berkeley DB: this writes their records in key order, so that they can be compared with ours.
   The number of records goes to the standard error output.
   cc read_bdb.c -o read_bdb -ldb */
#include <db.h>
#include <stdio.h>

int main(int argc, char **argv) {
    DB *database;
    DBC *cursor;
    DBT key = {0}, record = {0};
    int status;
    long count = 0;

    if (argc != 2 || db_create(&database, NULL, 0)) return 2;
    if (database->open(database, NULL, argv[1], NULL, DB_UNKNOWN, DB_RDONLY, 0)) return 2;
    if (database->cursor(database, NULL, &cursor, 0)) return 2;
    while (!(status = cursor->get(cursor, &key, &record, DB_NEXT))) {
        count++;
        fwrite(record.data, 1, record.size, stdout);
    }
    fprintf(stderr, "%ld", count);
    return status == DB_NOTFOUND ? 0 : 2;
}
