/* V220TOPBAR: the see-through top bar (Sayer, 27 Dec) and Hide on Scroll (Kin1009's idea). topbar.h says how a page takes part.

   The bar's black is mixed over what lies under it: the page's colour, or what has scrolled off its top. In a theme the bar's own colour is the
   tint, one even tint all along and nothing else: no patches behind the signs, no blur (Sayer, 28 Dec: "i just want top bar to be tint and thats it").
   Each theme's tint is as strong as it has to be for the bar's text to keep 4.5 : 1 on the page and on its text. */
#include "os.h"
#include "theme.h"
#include "settings.h"
#include "menuanim.h"
#include "topbar.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MOST 29                         /* 32nds of the bar's colour, at most */
#define N (TOP_ROWS * DWIDTH)

static uint16_t *under, *solid;         /* one block: what is under the bar (VRAM's colours); Light: the bar's rows of VRAM while the mix is in them */
static uint16_t *saved;                 /* the rows of VRAM a page draws over while it is open */
static int saved_rows, open_kind;
static bool has, raw, tagged, there, popup, black, live, in_vram;
static uint32_t sums[TOP_ROWS], look_sum, place, frame_place;       /* sums: of each row of under */
static int kind, frame_kind;
static int16_t litr[4][4], pan[4];
static int nlit;
static bool scrolled, fresh;            /* the last key was one that scrolls; no frame since it */
static int at;                          /* how far up it is: 0 there, TOP_ROWS gone. It goes and comes back at once, with no slide (Sayer, 29 Dec) */
static uint32_t title_sum;
static bool retitled;
static int amount;                      /* the tint, 32nds */
static uint16_t base_bar;               /* the bare bar */

static int look(void) { return os_extras && set_v[SI_TOPBAR] < TB_LOOKS ? set_v[SI_TOPBAR] : TB_SOLID; }
static bool hides(void) { return os_extras && set_v[SI_BARHIDE]; }
bool bar_sees(void) { return look() || hides(); }

static bool room(void)
{
    if(!under && (under = malloc(2 * N * sizeof *under))) solid = under + N;
    return under;
}

//--- what is under it ---------------------------------------------------------------

bool bar_open(int y0, uint32_t p, int k)
{
    if(bar_open_to || !bar_sees() || !room()) return false;
    place = p;
    kind = k;
    if(!p) return false;
    saved_rows = FR_Y + y0;
    if(!(saved = malloc((size_t)saved_rows * DWIDTH * 2))) return false;
    memcpy(saved, gint_vram, (size_t)saved_rows * DWIDTH * 2);
    if(k & BAR_MORE && has) memcpy(gint_vram + DWIDTH * FR_Y, under, N * 2);
    else drect(FR_X, FR_Y, FR_X + FR_W - 1, FR_Y + TOP_ROWS - 1, OS_WHITE);
    if(!(k & BAR_MORE)) nlit = 0;
    open_kind = k;
    bar_open_to = y0;
    return true;
}

__attribute__((optimize("O2")))
static uint32_t sum_of(uint16_t const *p, int n)
{
    typedef uint32_t __attribute__((may_alias)) two_t;
    two_t const *q = (two_t const *)p;
    uint32_t h = 2166136261u;
    for(n /= 2; n > 0; n--) h = (h ^ *q++) * 16777619u;
    return h;
}

static void sum_rows(void) { for(int r = 0; r < TOP_ROWS; r++) sums[r] = sum_of(under + DWIDTH * r, DWIDTH); }

void bar_close(void)
{
    if(!bar_open_to) return;
    bar_open_to = 0;
    raw = open_kind & BAR_RAW;
    memcpy(under, gint_vram + DWIDTH * FR_Y, N * 2);
    for(int i = 0; theme_cur && !raw && i < nlit; i++)
        for(int y = litr[i][1]; y <= litr[i][3]; y++)
            for(uint16_t *p = under + DWIDTH * y + litr[i][0], *e = p + litr[i][2] - litr[i][0]; p <= e; p++)
                if(*p == 0x0000) *p = TH_T_SEL; else if(*p == 0xffff) *p = TH_T_SEL_INK;
    tagged = nlit > 0;
    sum_rows();
    has = true;
    /* the bar again; the few rows between it and the page's first one keep what was drawn there: a letter is not cut in two */
    int const top = (FR_Y + TOP_ROWS) * DWIDTH;
    memcpy(gint_vram, saved, (size_t)top * 2);
    for(int i = top; i < saved_rows * DWIDTH; i++) if(saved[i] != OS_WHITE) gint_vram[i] = saved[i];
    free(saved);
    saved = NULL;
}

bool bar_rows_get(uint16_t *t) { if(has) memcpy(t, under, N * 2); return has; }
void bar_rows_put(uint16_t const *f, uint32_t p, int k)
{
    if(!bar_sees() || !room()) return;
    place = p; kind = k;
    raw = k & BAR_RAW;
    tagged = false;
    memcpy(under, f, N * 2);
    sum_rows();
    has = true;
}

void bar_clear(void) { has = there = popup = black = tagged = false; nlit = 0; pan[2] = -1; place = 0; kind = 0; }
void bar_status(void) { there = true; }
void bar_black(void) { black = true; }
void bar_popup(void) { popup = true; bar_show(); }
void bar_panel(int x0, int y0, int x1, int y1)
{
    if(y0 >= FR_Y + TOP_ROWS) return;
    pan[0] = (int16_t)x0; pan[1] = (int16_t)y0; pan[2] = (int16_t)x1; pan[3] = (int16_t)y1;
}
/* a lit box while a page is open: its part under the bar is noted here; true: there is more of it, from *y0 on */
bool bar_lit(int x0, int *y0, int x1, int y1)
{
    if(!bar_open_to || *y0 >= FR_Y + TOP_ROWS) return true;
    if(nlit < 4) {
        int const a = *y0 - FR_Y, b = y1 - FR_Y;
        if(b >= 0) {
            litr[nlit][0] = (int16_t)(x0 < 0 ? 0 : x0); litr[nlit][1] = (int16_t)(a < 0 ? 0 : a);
            litr[nlit][2] = (int16_t)(x1 > DWIDTH - 1 ? DWIDTH - 1 : x1); litr[nlit][3] = (int16_t)(b > TOP_ROWS - 1 ? TOP_ROWS - 1 : b);
            nlit++;
        }
    }
    *y0 = FR_Y + TOP_ROWS;
    return y1 >= *y0;
}

//--- the mix ------------------------------------------------------------------------

/* the bar's text reads with that much of the bar's colour, on the bare page and on the page's own text (46: theme_contrast rounds, 4.496 was 45) */
static bool reads(palette_t const *p, int a)
{
    return theme_contrast(p->bar_ink, theme_mix32(p->bar, p->bg, a)) >= 46 && theme_contrast(p->bar_ink, theme_mix32(p->bar, p->ink, a)) >= 46;
}
static int tint(void)
{
    static int theme = -1, of, a;
    static uint16_t bg;
    palette_t const *p = theme_pal(theme_cur);
    if(theme == theme_cur && of == look() && bg == p->bg) return a;
    theme = theme_cur; of = look(); bg = p->bg;
    a = of == TB_DARK ? 24 : 19;                        /* 75 %, 60 % */
    while(a < MOST && !reads(p, a)) a++;
    if(of == TB_DARK) {                                 /* (never the same as Light Tint) */
        int l = 19;
        while(l < MOST && !reads(p, l)) l++;
        if(a < l + 3) a = l + 3 < 31 ? l + 3 : 31;
    }
    return a;
}

static void base_of(void)
{
    amount = tint();
    base_bar = theme_cur ? theme_pal(theme_cur)->bar : OS_BLACK;
}

void bar_show(void) { at = 0; }

void bar_ready(void)
{
    live = there && bar_sees() && theme_status_bar() && room();
    if(live && hides() && !popup) {
        bool const moved = place != frame_place || kind != frame_kind;
        if(!has || kind & BAR_INPUT || !scrolled) at = 0;
        else if(moved && fresh) at = TOP_ROWS;
        else if(kind & BAR_PLOT && fresh) at = 0;
    }
    else bar_show();
    fresh = false;
    frame_place = place; frame_kind = kind;
    if(live && !look() && !at) live = false;          /* Solid, and it is there: VRAM's */
    if(live && look()) base_of();
    if(live && anim_glides()) {
        uint32_t h = 0;
        for(int y = FR_Y; y < FR_Y + TOP_ROWS; y++) h = h * 31 + sum_of(gint_vram + DWIDTH * y + FR_X + 40, 270);
        retitled = h != title_sum;
        title_sum = h;
    }
    look_sum = live ? ((uint32_t)(look() << 8 | has << 7 | black << 6 | raw << 5 | at)) * 16777619u | 1 : 0;
}
bool bar_live(void) { return live; }
int bar_off(void) { return live ? at : 0; }
/* (V210PERF: each row by itself: the ones between two lines of text stay what they were, and are neither made nor sent again) */
uint32_t bar_context(int y) { return has ? look_sum ^ sums[y - FR_Y] : look_sum; }

/* menuanim.c: the bar's title is another than in the frame before: asked here, for what has scrolled under it would look like one */
bool bar_retitled(void) { return retitled; }

__attribute__((optimize("O2")))
void bar_row(uint16_t *dst, uint16_t const *src, int x0, int n, int y)
{
    int const r = y - FR_Y;
    if(!live || r < 0 || r >= TOP_ROWS) return;
    int a = FR_X - x0, b = FR_X + FR_W - x0;
    if(a < 0) a = 0;
    if(b > n) b = n;
    if(a >= b) return;
    /* what is under it. With a page's colours (paged) a pixel is mapped when it is looked at, or all of them when they are shown as they are, or there
       is a lit box, whose edge looks at the pixels beside it */
    uint16_t ub[DWIDTH] __attribute__((aligned(4)));
    uint16_t const *u = ub;
    bool paged = false;
    if(has) {
        u = under + DWIDTH * r + x0;
        paged = theme_cur && !raw;
        if(paged && (at || tagged || theme_backed())) { theme_page_row(ub, u, a, b, tagged, x0, y); u = ub; paged = false; }
    }
    else {
        uint16_t const c = black ? theme_cur ? theme_map(0x0000, TH_ON_BLACK) : OS_BLACK : theme_cur ? theme_map(OS_WHITE, 0) : OS_WHITE;
        for(int i = a; i < b; i++) ub[i] = c;
        if(theme_cur && !black) {       /* (the background picture) */
            uint16_t up[DWIDTH] __attribute__((aligned(4)));
            for(int i = a; i < b; i++) up[i] = OS_WHITE;
            theme_page_row(ub, up, a, b, false, x0, y);
        }
    }
    if(at) { memcpy(dst + a, u + a, (size_t)(b - a) * 2); return; }          /* it is gone: the page's */
    if(!look() || (theme_cur && theme_flag_row(y))) return;       /* (a flag's stripes keep their colours) */
    bool const panel = pan[2] >= 0 && y >= pan[1] && y <= pan[3];
    /* (most of a row is the bare bar: two pixels at once. A mix a pixel was 15 ms a frame) */
    bool const pairs = !panel && !(x0 & 1) && !(((uintptr_t)src | (uintptr_t)dst | (uintptr_t)u) & 3);
    uint32_t was = 0, now;
    uint16_t m = 0;
    for(int i = a; i < b; i++) {
        if(pairs && !(i & 1)) {
            i = theme_bar_mix(dst, src, u, i, b, base_bar, amount, !paged);
            if(i >= b) break;
        }
        uint16_t const s = src[i];
        if(s == OS_WHITE) continue;
        if(panel && x0 + i >= pan[0] && x0 + i <= pan[2]) continue;
        uint16_t c = u[i];
        if(paged && !theme_page_px(c, &c)) {                        /* (a colour whose looks are its row's) */
            theme_page_row(ub, u, a, b, false, x0, y);
            u = ub;
            paged = false;
            c = u[i];
        }
        now = (uint32_t)dst[i] << 16 | c;
        if(now != was || i == a) { was = now; m = theme_mix32(dst[i], c, amount); }
        if(!s) { dst[i] = m; continue; }
        if(theme_cur && (s == TH_T_DIM || s == TH_T_DIM2)) continue;           /* (behind a popup: it is as it was shown) */
        int k = s >> 5 & 63;            /* a sign's soft edge */
        if((s >> 11) * 2 > k) k = (s >> 11) * 2;
        if((s & 31) * 2 > k) k = (s & 31) * 2;
        dst[i] = theme_mix32(dst[i], m, (k + 1) >> 1);
    }
}

/* The rows as they were mixed last. A frame seldom has another bar than the one before, and mixing all of it was 4 ms of every key and of every turn
   of the busy ring: a row is mixed again when what bar_row() goes by is another, and else only from the first pixel of its solid bar that is
   another to the last one (the ring's columns, the title's). No room: all of it each time */
static uint16_t *mixed;
static uint32_t mixed_of[TOP_ROWS];
static int mixes;                       /* pixels mixed (the tests') */
static uint32_t mixed_ok;               /* bit r: row r of solid and mixed belong together */

static uint32_t row_of(int r)
{
    int const y = FR_Y + r;
    uint32_t h = bar_context(y);
    if(pan[2] < 0 || y < pan[1] || y > pan[3]) return h;
    return (h ^ ((uint32_t)(uint16_t)pan[0] << 16 | (uint16_t)pan[2]) ^ 0x80000000u) * 16777619u;
}

static struct { int8_t r0, r1; int16_t a, b; } part;     /* the piece of the bar that is mixed in VRAM: rows, pairs of pixels */

/* x0 to x1, y0 to y1: what is sent; the rest of VRAM's bar stays as it is */
__attribute__((optimize("O2")))
bool bar_in(int x0, int y0, int x1, int y1)
{
    typedef uint32_t __attribute__((may_alias)) two_t;
    if(!live || theme_cur || in_vram) return false;
    if(x0 < 0) x0 = 0;
    if(x1 > DWIDTH - 1) x1 = DWIDTH - 1;
    if((y0 -= FR_Y) < 0) y0 = 0;
    if((y1 -= FR_Y) > TOP_ROWS - 1) y1 = TOP_ROWS - 1;
    if(x0 > x1 || y0 > y1) return false;
    if(!mixed) { mixed = malloc(N * sizeof *mixed); mixed_ok = 0; }
    in_vram = true;
    int const pa = x0 >> 1, pb = (x1 >> 1) + 1;
    part.r0 = (int8_t)y0; part.r1 = (int8_t)y1; part.a = (int16_t)pa; part.b = (int16_t)pb;
    for(int r = y0; r <= y1; r++) {
        uint16_t *v = gint_vram + DWIDTH * (FR_Y + r), *s = solid + DWIDTH * r, *m = mixed ? mixed + DWIDTH * r : NULL;
        uint32_t const of = row_of(r);
        bool const kept = m && mixed_ok >> r & 1 && mixed_of[r] == of;
        int a = pa, b = pb;
        if(kept) {
            two_t const *p = (two_t const *)v, *q = (two_t const *)s;
            while(a < b && p[a] == q[a]) a++;
            while(b > a && p[b - 1] == q[b - 1]) b--;
        }
        else if(m) {                    /* (all of the row, so that it can be kept) */
            memcpy(s, v, DWIDTH * 2);
            memcpy(m, v, DWIDTH * 2);
            bar_row(m, s, 0, DWIDTH, FR_Y + r);
            mixed_of[r] = of;
            mixed_ok |= 1u << r;
            mixes += DWIDTH;
            b = a;
        }
        int const n = (b - a) * 2;
        if(n) {
            memcpy(s + a * 2, v + a * 2, (size_t)n * 2);
            bar_row(v + a * 2, s + a * 2, a * 2, n, FR_Y + r);
            mixes += n;
            if(m) memcpy(m + a * 2, v + a * 2, (size_t)n * 2);
        }
        if(m) memcpy(v + pa * 2, m + pa * 2, (size_t)(pb - pa) * 4);
    }
#ifdef M2_HOST
    if(getenv("SIM_BARMIX")) {          /* how many pixels were mixed, and whether the kept ones are what a fresh mix gives */
        int bad = 0;
        for(int r = y0; r <= y1; r++) {
            uint16_t t[DWIDTH] __attribute__((aligned(4)));
            memcpy(t, solid + DWIDTH * r, sizeof t);
            bar_row(t, solid + DWIDTH * r, 0, DWIDTH, FR_Y + r);
            bad += memcmp(t + pa * 2, gint_vram + DWIDTH * (FR_Y + r) + pa * 2, (size_t)(pb - pa) * 4) != 0;
        }
        fprintf(stderr, "BARMIX %d %d\n", mixes, bad);
        mixes = 0;
    }
#endif
    return true;
}
bool bar_in_still(void) { return in_vram; }
void bar_out(void)
{
    if(!in_vram) return;
    for(int r = part.r0; r <= part.r1; r++)
        memcpy(gint_vram + DWIDTH * (FR_Y + r) + part.a * 2, solid + DWIDTH * r + part.a * 2, (size_t)(part.b - part.a) * 4);
    in_vram = false;
}

//--- there and gone -----------------------------------------------------------------------

static void send(void)
{
    look_sum = (look_sum ^ (uint32_t)at) * 16777619u | 1;
    cg_update_rect(0, FR_Y, DWIDTH - 1, FR_Y + TOP_ROWS - 1);
#ifdef M2_HOST
    if(getenv("SIM_TOPBARLOG")) fprintf(stderr, "BAR %d\n", at);
#endif
}
void bar_key(int k)
{
    scrolled = k == K_UP || k == K_DOWN || k == K_PGUP || k == K_PGDOWN || k == K_LEFT || k == K_RIGHT
               || (frame_kind & BAR_PLOT && (k == K_PLUS || k == K_MINUS));
    fresh = true;
    if(scrolled || !at) return;
    at = 0;                             /* SHIFT's and ALPHA's signs are on it */
    send();
    if(!look()) live = false;
}
void bar_work(void)
{
    if(!at || frame_kind & BAR_PLOT) return;
    bar_show();
    send();
    if(!look()) live = false;
}
