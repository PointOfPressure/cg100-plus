/* V210FORMLOOK: the letters of our own pages (words.h) */
#include "words.h"
#include "readtext.h"
#include "lang.h"
#include <string.h>
#ifdef M2_HOST
#include <stdio.h>
#include <stdlib.h>
#endif

static osfont_t const casio[2] = { [WD_ROW] = OSF_MENU, [WD_GREY] = OSF_NARROW };

/* (V210FONTS: an app that calls these is a question page, unless it says what it is) */
#define PLACE() FONT_PLACE(font_place == FP_APP ? FP_FORM : font_place)
bool wd_smooth(void) { PLACE(); return rt_words(OSF_MENU); }
static int put(int x, int y, int size, uint16_t color, char const *s, int how, os_ink_t *k)
{
    PLACE();
    char b[160];
    if(strstr(s, "\xe6\x7f")) {            /* (the root sign the small letters haven't: the one they have) */
        int n = 0;
        for(; *s && n < (int)sizeof b - 1; s++) if(s[0] == '\xe6' && s[1] == '\x7f') { b[n++] = '\x86'; s++; } else b[n++] = *s;
        b[n] = 0;
        s = b;
    }
    if(!rt_words(casio[size])) return os_close_raw(x, y, casio[size], color, s, how, k);
#ifdef M2_HOST
    extern __attribute__((weak)) void sim_raw_log(int x, int y, int font, char const *str);
    if((how & CLOSE_DRAW) && sim_raw_log) sim_raw_log(x, y, casio[size] + 32, s);
#endif
    if(k) rt_all_ink(casio[size], s, x, y, k);
    return x + rt_all_text(x, y, casio[size], color, s, how & CLOSE_DRAW);
}
int wd_raw(int x, int y, int size, uint16_t color, char const *s) { return put(FR_X + x, FR_Y + y, size, color, s, CLOSE_DRAW, NULL) - FR_X; }
/* (a page asks for the same words' widths at every key, several times each: a third of a key's time. Casio's letters are as wide as they were; the smooth ones' size and face can be set) */
int wd_raw_width(int size, char const *s)
{
    static struct { uint32_t h; int16_t w; uint8_t n; } was[64];
    PLACE();
    if(rt_words(casio[size])) return put(0, 0, size, 0, s, 0, NULL);
    uint32_t h = (2166136261u ^ (uint32_t)size) * 16777619u;       /* (only added, a large n and a small m were one) */
    char const *p = s;
    for(; *p; p++) h = (h ^ (uint8_t)*p) * 16777619u;
    int const i = (h ^ h >> 16) & 63, n = size << 7 | ((int)(p - s) & 127);
    if(p == s) return put(0, 0, size, 0, s, 0, NULL);
    if(was[i].h != h || was[i].n != n) was[i].w = (int16_t)put(0, 0, size, 0, s, 0, NULL), was[i].h = h, was[i].n = (uint8_t)n;
#ifdef M2_HOST
    static int on = -1;
    if(on < 0) on = getenv("SIM_WIDTHS") != NULL;
    if(on) fprintf(stderr, "WIDTH %x/%d\t%d %s\n", (unsigned)h, n, size, s);       /* (v210formalltest.py: no two words have one key) */
#endif
    return was[i].w;
}
int wd_text(int x, int y, int size, uint16_t color, char const *s) { return wd_raw(x, y, size, color, TR(s)); }
int wd_width(int size, char const *s) { return wd_raw_width(size, TR(s)); }
int wd_right(int x1, int y, int size, uint16_t color, char const *s)
{
    int const x = x1 + 1 - wd_raw_width(size, s);
    wd_raw(x, y, size, color, s);
    return x;
}
void wd_ink(int size, char const *s, os_ink_t *k) { put(0, 0, size, 0, s, 0, k); }
