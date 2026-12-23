/* Host harness for cas_any.c: one system per line on stdin ("E;E[;E...]").
   Output: "x;y;..." (Python/SymPy syntax), or NONE, INFINITE, NOTFOUND, NOTEQ n, LETTER n, MEMORY, STOPPED.
   ANY_DEG=1: Degree. ANY_STOP=n: the n-th look at AC finds it down. */
#include "cas.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
void elog_error(char const *what) { (void)what; }      /* cas.c logs "no memory" there */
static int looks;
static bool stop(void) { return --looks == 0; }
int main(void)
{
    static char const *const word[] = { "", "NONE", "INFINITE", "NOTFOUND", "NOTEQ", "LETTER", "MEMORY", "STOPPED" };
    static char in[2048], line[2048], out[8192];
    if(getenv("ANY_DEG")) cas_angle_unit = 1;
    cas_any_stop = stop;
    while(fgets(in, sizeof in, stdin)) {
        in[strcspn(in, "\r\n")] = 0;
        int n = 0, bad = -1, r = ANY_MEMORY;
        cx e[ANY_MAX], v[ANY_MAX];
        looks = getenv("ANY_STOP") ? atoi(getenv("ANY_STOP")) : 0;
        for(int numbers = 0; numbers < 2 && r == ANY_MEMORY; numbers++) {
            cas_reset();
            strcpy(line, in);
            n = 0;
            for(char *p = strtok(line, ";"); p && n < ANY_MAX; p = strtok(NULL, ";")) e[n++] = cas_parse(p);
            r = cas_any(e, n, v, numbers, &bad);
        }
        if(r == ANY_NOTEQ || r == ANY_LETTER) printf("%s %d\n", word[r], bad + 1);
        else if(r != ANY_FOUND) puts(word[r]);
        else for(int i = 0; i < n; i++) { cas_text(v[i], out, sizeof out); printf("%s%c", out, i + 1 < n ? ';' : '\n'); }
    }
    return 0;
}
