/* The COBOL side of a program that is half translated: calls go to the translation, and come from it, through two pipes.
 *
 * A message is a line, then the bytes of the arguments one after the other:
 *   C NAME SIZE...    call this program
 *   R CODE SIZE...    it came back: RETURN-CODE, and what its arguments hold now
 * When the other side ends, its pipe closes, and the file named in COBOLEAN_OTHER says how. */
#include <signal.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include <libcob.h> /* after the others: it needs them */

#include "crossing.h"

#define MOST 64 /* arguments of a call */
#define LINE 2048

static FILE *from_other, *to_other;
static int serving; /* the translation waits for a program of this side */

/* No comparison may take this for a result: exit code 77, and no ending is written. */
static void refuse(const char *why, const char *name)
{
    fflush(NULL);
    fprintf(stderr, "COBOLEAN: %s: %s\n", name, why);
    _exit(77);
}

static void open_pipes(void)
{
    const char *place = getenv("COBOLEAN_CROSSING");
    int in, out;

    if (from_other)
        return;
    if (!place || sscanf(place, "%d,%d", &in, &out) != 2 || !(from_other = fdopen(in, "rb")) || !(to_other = fdopen(out, "wb")))
        refuse("this program only runs with its translated part", "crossing");
    signal(SIGPIPE, SIG_IGN); /* the end of the other side is seen when its answer is read */
}

static void send(char kind, const char *what, int count, const int *sizes, void **areas)
{
    int i;

    fflush(stdout); /* both sides write on the same screen */
    fprintf(to_other, "%c %s", kind, what);
    for (i = 0; i < count; i++)
        fprintf(to_other, " %d", sizes[i]);
    fputc('\n', to_other);
    for (i = 0; i < count; i++)
        fwrite(areas[i], 1, (size_t)sizes[i], to_other);
    fflush(to_other);
}

/* The other side has ended the run: this side ends in the same way, and closes its files. */
static void ended(void)
{
    const char *place = getenv("COBOLEAN_OTHER");
    FILE *file = place ? fopen(place, "r") : NULL;
    char how[32] = "";
    int code = 1;

    if (!file || !fgets(how, sizeof how, file))
        refuse("the translated part stopped without an ending", "crossing");
    fclose(file);
    if (sscanf(how, "code %d", &code) != 1 && strncmp(how, "abend", 5))
        refuse("the translated part has an unknown ending", "crossing");
    cob_stop_run(code);
}

/* The sizes that end the line of a message. */
static int sizes_of(char *rest, int *sizes)
{
    int count = 0;
    char *word;

    for (word = strtok(rest, " \n"); word; word = strtok(NULL, " \n")) {
        if (count == MOST)
            refuse("too many arguments", "crossing");
        sizes[count++] = atoi(word);
    }
    return count;
}

static void receive(void *area, int size)
{
    if (fread(area, 1, (size_t)size, from_other) != (size_t)size)
        refuse("the translated part stopped in the middle of a message", "crossing");
}

static void run_here(const char *name, char *rest)
{
    int sizes[MOST], count = sizes_of(rest, sizes), i, code;
    void *areas[MOST];
    char back[16];

    for (i = 0; i < count; i++) {
        areas[i] = malloc((size_t)sizes[i] + 1);
        if (!areas[i])
            refuse("no memory", name);
        receive(areas[i], sizes[i]);
    }
    serving++;
    code = cob_call(name, count, areas);
    serving--;
    snprintf(back, sizeof back, "%d", code);
    send('R', back, count, sizes, areas);
    for (i = 0; i < count; i++)
        free(areas[i]);
}

/* Runs what the translation calls, until it comes back (its RETURN-CODE) or ends (0, only when `idle`). */
static int listen(int idle, int count, const int *sizes, void **areas)
{
    char line[LINE], word[64], kind;
    int at, i, found[MOST];

    while (fgets(line, sizeof line, from_other)) {
        if (sscanf(line, "%c %63s%n", &kind, word, &at) != 2)
            refuse("a message that is not understood", "crossing");
        if (kind == 'C') {
            run_here(word, line + at);
            continue;
        }
        if (kind != 'R' || idle || sizes_of(line + at, found) != count || memcmp(found, sizes, (size_t)count * sizeof *sizes))
            refuse("an answer that is not the one expected", "crossing");
        for (i = 0; i < count; i++)
            receive(areas[i], sizes[i]);
        return atoi(word);
    }
    if (!idle)
        ended();
    return 0;
}

int cobolean_cross(const char *name, int count, const int *sizes, ...)
{
    void *areas[MOST];
    va_list given;
    int i, k;

    open_pipes();
    if (serving)
        refuse("called by a COBOL program that a translated program has called: a translation cannot be entered twice", name);
    if (cob_get_num_params() < count)
        refuse("called with fewer arguments than it has", name);
    va_start(given, sizes);
    for (i = 0; i < count; i++)
        areas[i] = va_arg(given, void *);
    va_end(given);
    for (i = 0; i < count; i++) {
        if (!areas[i] || cob_get_param_size(i + 1) < sizes[i])
            refuse("called with an argument that is omitted or shorter than its LINKAGE", name);
        for (k = 0; k < i; k++)
            if ((char *)areas[i] < (char *)areas[k] + sizes[k] && (char *)areas[k] < (char *)areas[i] + sizes[i])
                refuse("called with arguments that overlap", name);
    }
    send('C', name, count, sizes, areas);
    return listen(0, count, sizes, areas);
}

/* What HOST calls when the main program is translated. */
int cobolean_serve(void)
{
    open_pipes();
    return listen(1, 0, NULL, NULL);
}
