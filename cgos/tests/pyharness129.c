/* PY129: scripts run by the + 's interpreter alone (py129test.py): pyharness129 DIR LINE...
   the files are DIR's; each LINE is one Shell line; an error's text is marked with !. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#ifdef __APPLE__
#include <malloc/malloc.h>
static size_t in_use(void) { malloc_statistics_t s; malloc_zone_statistics(NULL, &s); return s.size_in_use; }
#else
#include <malloc.h>
static size_t in_use(void) { return mallinfo2().uordblks; }
#endif
#include "../mpy129/mpy129.h"
static char const *dir;
static bool bol = true;
int mpy_pystack = 8192;
int volatile mpy129_ticks;
bool mpy_stopped, mpy_ok = true;
static uint32_t ms;
void mpy_app_out(char const *s, unsigned n, bool e) { for(unsigned i = 0; i < n; i++) { if(bol && e) putchar('!'); putchar(s[i]); bol = s[i] == '\n'; } }
int mpy_app_input(char *o, int max) { if(!fgets(o, max, stdin)) return -1; int n = strcspn(o, "\n"); o[n] = 0; return n; }
bool mpy_app_ac(void) { static int n; ms++; return getenv("PY_AC") && ++n > atoi(getenv("PY_AC")); }
uint32_t mpy_app_ms(void) { return ms; }
void mpy_app_sleep(int m) { ms += m; }
uint32_t mpy_app_clock(void) { return 851342400u + ms / 1000; }         /* 23 Dec 2026, 12:00:00 */
static char *at(char const *n) { static char p[512]; snprintf(p, sizeof p, "%s/%s", dir, n); return p; }
char *mpy_app_file(char const *name, int *n)
{
    FILE *f = fopen(at(name), "rb"); if(!f) return NULL;
    char *b = malloc(1 << 20); *n = fread(b, 1, 1 << 20, f); fclose(f); return b;
}
bool mpy_fs_key(char const *p, char *o) { snprintf(o, MPY_FS_KEY, "%s", p); return true; }
int mpy_fs_stat(char const *p, int *n) { struct stat s; if(stat(at(p), &s)) return -2; *n = s.st_size; return S_ISDIR(s.st_mode) ? PYFS_FOLDER : PYFS_FILE; }
int mpy_fs_read(char const *p, char **b, int *n) { *b = mpy_app_file(p, n); return *b ? 0 : -2; }
int mpy_fs_write(char const *p, char const *b, int n) { FILE *f = fopen(at(p), "wb"); if(!f) return -2; fwrite(b, 1, n, f); fclose(f); return 0; }
int mpy_fs_can_write(char const *p) { return 0; }
int mpy_fs_remove(char const *p) { return remove(at(p)) ? -2 : 0; }
int mpy_fs_mkdir(char const *p) { return -1; }
int mpy_fs_rmdir(char const *p) { return -1; }
int mpy_fs_rename(char const *a, char const *b) { return -1; }
int mpy_fs_list(char const *p, char **b) { *b = calloc(1, 1); return 0; }
void mpy_draw_pixel(int x, int y, uint16_t c) {}
int mpy_draw_get(int x, int y) { return -1; }
void mpy_draw_text(int x, int y, char const *s, uint16_t c, int z) {}
void mpy_draw_show(void) {}
void mpy_draw_clear(void) {}
int mpy_draw_key(void) { return 0; }
static uint16_t nw[NW_W * NW_H];
uint16_t *mpy_app_nw(void) { static bool on; if(!on) { on = true; memset(nw, 0xff, sizeof nw); } return nw; }
void mpy_app_nw_drew(int a, int b) {}
void mpy_app_nw_char(int x, int y, unsigned c, uint16_t i, uint16_t p) {}
bool mpy_app_key(int k) { return false; }
char const *mpy_app_numpy(void) { return getenv("PY_NONUMPY") ? "It isn't installed" : NULL; }
bool mpy_fs_closed(char const *p) { return false; }
int main(int c, char **v)
{
    dir = v[1];
    /* PY_LOOP=n: the app opened, the lines run and left again n times: the memory in use must not grow */
    size_t was = 0;
    for(int k = getenv("PY_LOOP") ? atoi(getenv("PY_LOOP")) : 1; k > 0; k--) {
        if(!mpy129_start()) return 2;
        for(int i = 2; i < c; i++) mpy129_line(v[i]);
        mpy129_stop();
        if(getenv("PY_LOOP")) {
            size_t now = in_use();
            fflush(stdout);
            fprintf(stderr, "%d ", was ? (int)(now - was) : 0);
            was = now;
        }
    }
    return 0;
}
