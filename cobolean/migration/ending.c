/* Linked with the original COBOL program: a process only returns 8 bits of RETURN-CODE, and a job looks at all of it. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>

void cob_stop_run(const int status)
{
    const char *place = getenv("COBOLEAN_ENDING");
    FILE *file = place ? fopen(place, "w") : NULL;
    void (*real)(const int) = (void (*)(const int))dlsym(RTLD_NEXT, "cob_stop_run");

    if (file) {
        fprintf(file, "code %d", status);
        fclose(file);
    }
    if (real)
        real(status);
    exit(status);
}
