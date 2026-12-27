/* What a COBOL program calls instead of EXEC SQL: it asks cobolean-migrate, which talks to the database.
 *
 *   S NUMBER SIZE...    the statement of this number, with the bytes of all its fields
 *   A SIZE...           the answer: the new bytes of each field, or - for one that does not change
 *   X                   no answer: the run stops here */
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include <libcob.h> /* after the others: it needs them */

#define LINE 8192

static void stop(const char *why)
{
    fflush(NULL);
    fprintf(stderr, "COBOLEAN: EXEC SQL: %s\n", why);
    _exit(77);
}

/* The arguments: the number of the statement, RETURN-CODE, then the fields that are sent, those that are filled, and the SQLCA. */
int cobolean_sql(void)
{
    static FILE *coming, *going;
    const char *place = getenv("COBOLEAN_CROSSING");
    int count = cob_get_num_params(), in, out, i;
    char line[LINE], *word;

    if (!coming) {
        if (!place || sscanf(place, "%d,%d", &in, &out) != 2 || !(coming = fdopen(in, "rb")) || !(going = fdopen(out, "wb")))
            stop("this program only runs under cobolean-migrate");
        signal(SIGPIPE, SIG_IGN);
    }
    fprintf(going, "S %.*s", cob_get_param_size(1), (char *)cob_get_param_data(1));
    for (i = 3; i <= count; i++)
        fprintf(going, " %d", cob_get_param_size(i));
    fputc('\n', going);
    for (i = 3; i <= count; i++)
        fwrite(cob_get_param_data(i), 1, (size_t)cob_get_param_size(i), going);
    fflush(going);
    if (!fgets(line, sizeof line, coming) || line[0] != 'A' || !strtok(line, " \n"))
        stop("no answer");
    for (i = 3; i <= count; i++) {
        if (!(word = strtok(NULL, " \n")))
            stop("an answer that is too short");
        if (*word == '-')
            continue;
        if (atoi(word) != cob_get_param_size(i) || fread(cob_get_param_data(i), 1, (size_t)atoi(word), coming) != (size_t)atoi(word))
            stop("an answer that does not fit");
    }
    return *(int *)cob_get_param_data(2); /* a CALL sets RETURN-CODE to what it returns: here it does not change */
}
