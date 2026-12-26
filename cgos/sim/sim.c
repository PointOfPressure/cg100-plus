/* CG100+ simulator: runs the add-in's own source on the PC with the OS image
   as "flash" (fonts are read from it).
     sim KEY KEY ... > out.ppm
   Key names as cg100-remote's. When the keys run out, the screen is written as
   a PPM and the program exits.
     SIM_APP=<name>   start in that app (names: the first column of apps[] in
                      src/apps.c; default calc). A leading HOME and the app's
                      own HOME badge key are skipped (the scrape's key lists
                      start with them); "sys" skips nothing.
     SIM_FULL=1       Full Screen on.   SIM_PANEL=1  write the whole 396x224
                      panel instead of the OS's 384x216 area (SIM_FULL implies it).
     SIM_X=<number>   variable x before the app starts (Equation's Solver).
     SIM_TEXTLOG=1    the strings drawn, on stderr (see __wrap_os_text below).
     SIM_THEME=<n|name>  a theme (theme.c), as if chosen in Display Settings;
                      SIM_FBPLAIN=1: Femboy's extras over the frame left out (tests);
                      SIM_THEMECHECK=1 SIM_THEMELOG=<file>: frames in Casio's
                      colours, the themed frame checked (theme_check)
     RESTART (a key)  leave to a fresh start of the app from anywhere. */
#define FXPRINTF_IMPL
#include "fxprintf.h"
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <setjmp.h>
#include <math.h>
static jmp_buf restart;
extern int sim_os_lang;
extern int os_cur_app;
/* V200LANG: SIM_LANGLOG=1: each text drawn, "LANG app x y font width-in-English width|English|as drawn" */
void sim_lang_log(int x, int y, int font, char const *en, char const *t)
{
    static int on = -1;
    if(on < 0) on = getenv("SIM_LANGLOG") != NULL;
    if(!on) return;
    fprintf(stderr, "LANG %d %d %d %d %d %d|", os_cur_app, x - 6, y - 4, font, os_text_raw_width(font, en), os_text_raw_width(font, t));
    for(int k = 0; k < 2; k++) {
        for(unsigned char const *p = (unsigned char const *)(k ? t : en); *p; p++) fprintf(stderr, *p >= 0x20 && *p < 0x7f && *p != '\\' && *p != '|' ? "%c" : "\\x%02x", *p);
        fputc(k ? '\n' : '|', stderr);
    }
}
/* V200LANG: SIM_LANGMISS=<file>: each text drawn or measured that has no translation, once */
void sim_lang_miss(char const *s)
{
    static FILE *f; static int on = -1;
    static char *seen[8192]; static int n;
    if(on < 0) { char const *p = getenv("SIM_LANGMISS"); on = p != NULL; if(p) f = fopen(p, "a"); }
    if(!on || !f) return;
    for(int i = 0; i < n; i++) if(!strcmp(seen[i], s)) return;
    if(n < 8192) seen[n++] = strdup(s);
    fprintf(f, "%d\t", os_cur_app);
    for(unsigned char const *p = (unsigned char const *)s; *p; p++) fprintf(f, *p >= 0x20 && *p < 0x7f && *p != '\\' ? "%c" : "\\x%02x", *p);
    fputc('\n', f); fflush(f);
}
#define OS_PRESENT_IMPL
#include "cg.h"
#include "os.h"
#include "apps.h"
#undef dimage           /* (V200LANG: os.h's, which draw the words of a picture again; here the real ones) */
#undef dsubimage
#include "math2d.h"
#include "osfont.h"
#include "eval.h"
#include "fn_prep.h"
#include "fn_fnmem.h"
#include "cas.h"
#include "vars.h"
#include "settings.h"
#include "country.h"
#include "theme.h"
#include "onboard.h"
#include "subject.h"
#include "database.h"

uint16_t gint_vram[DWIDTH * DHEIGHT];

/* printf as the calculator's libc has it (fxprintf.h): no '*' */
static int fx_star(char const *f)
{
    for(; *f; f++) {
        if(*f != '%') continue;
        if(*++f == '%') continue;
        for(; *f && strchr("-+ #0123456789.*hlzjtL", *f); f++)
            if(*f == '*') return 1;
        if(!*f) break;
    }
    return 0;
}
static int fx_rubbish(char *out, size_t size, char const *fmt)
{
    fprintf(stderr, "SIM: '*' in a printf format, which the calculator's libc does not have: \"%s\"\n", fmt);
    return snprintf(out, size, "%s", SIM_STAR_RUBBISH);
}
int sim_snprintf(char *out, size_t size, char const *fmt, ...)
{
    va_list a;
    if(fx_star(fmt)) return fx_rubbish(out, size, fmt);
    /* V200CRASH: a size below 0 ("sizeof t - k" with k past the end) is no limit at all: it writes over what comes after */
    if(size > 1u << 30) { fprintf(stderr, "SIM: a text already longer than its place is added to: \"%s\"\n", fmt); abort(); }
    va_start(a, fmt);
    int n = vsnprintf(out, size, fmt, a);
    va_end(a);
    return n;
}
int sim_sprintf(char *out, char const *fmt, ...)
{
    va_list a;
    if(fx_star(fmt)) return fx_rubbish(out, sizeof SIM_STAR_RUBBISH, fmt);
    va_start(a, fmt);
    int n = vsprintf(out, fmt, a);
    va_end(a);
    return n;
}

/* SIM_TEXTLOG=1: every string drawn with os_text from another file, on stderr
   as "TEXT x y string" (x, y in the OS's 384x216 area; bytes outside ASCII as
   \xNN), and "KEY name" when a key is taken: tests/titletest.py reads what a
   popup's title row says. (os_text is wrapped by the linker: build.sh.) */
static int textlog;
/* (V200LANG: without LANG_ID's mark; text drawn as it is, os_text_raw, is logged here too) */
void sim_raw_log(int x, int y, int font, char const *str)
{
    if(!textlog) return;
    if(*str == LANG_MARK && strchr(str + 1, LANG_MARK)) str = strchr(str + 1, LANG_MARK) + 1;
    fprintf(stderr, "TEXT %d %d ", x - OS_X, y - OS_Y);
    for(unsigned char const *p = (unsigned char const *)str; *p; p++)
        fprintf(stderr, *p >= 0x20 && *p < 0x7f && *p != '\\' ? "%c" : "\\x%02x", *p);
    fputc('\n', stderr);
    static int tw = -1;          /* NOV1FIX2: SIM_TEXTW=1: and where it ends, "TEXTW x y right" */
    if(tw < 0) tw = getenv("SIM_TEXTW") != NULL;
    if(tw) fprintf(stderr, "TEXTW %d %d %d\n", x - OS_X, y - OS_Y, x - OS_X + os_text_raw_width(font, str));
}
#ifdef SIM_WRAP_TEXT      /* (build.sh; the harnesses that compile sim.c themselves leave it out) */
int __real_os_text(int x, int y, osfont_t font, uint16_t color, char const *str);
int __wrap_os_text(int x, int y, osfont_t font, uint16_t color, char const *str)
{
    sim_raw_log(x, y, font, lang_cur ? lang_find(str) : str);
    return __real_os_text(x, y, font, color, str);
}
/* V101SHEET: the Spreadsheet's cells in view (small maths font, drawn a glyph at a
   time, so not seen above) as "CELL A1 text" */
/* Prob Sim: one line a trial ("PS act v v ..."), for v101probsimtest's seeded counts */
void sim_ps_log(int act, unsigned char const *v, int n)
{
    if(textlog) {
        fprintf(stderr, "PS %d", act);
        for(int i = 0; i < n; i++) fprintf(stderr, " %d", v[i]);
        fputc('\n', stderr);
    }
}

void sim_cell_log(int c, int r, char const *str)
{
    if(textlog) {
        fprintf(stderr, "CELL %c%d ", 'A' + c, r + 1);
        for(unsigned char const *p = (unsigned char const *)str; *p; p++)
            fprintf(stderr, *p >= 0x20 && *p < 0x7f && *p != '\\' ? "%c" : "\\x%02x", *p);
        fputc('\n', stderr);
    }
}
/* AS2: SIM_MATHLOG=1: every expression drawn from another file (results, inputs, Working rows), on
   stderr as "MATH x y linear text" (math2d.c's own nested draws are not wrapped) */
/* NOV2FIX1: with SIM_TEXTW=1, where a logged expression ends, "MATHW x y right" (cut off past 384) */
static void mathw(expr_t const *e, int x, int L)
{
    static int tw = -1;
    if(tw < 0) tw = getenv("SIM_TEXTW") != NULL;
    if(!tw) return;
    int w, up, down;
    m2_measure(e, &w, &up, &down);
    fprintf(stderr, "MATHW %d %d %d\n", x - OS_X, L - OS_Y, x - OS_X + w);
}
void __real_m2_draw(expr_t const *e, int x, int L, cursor_t const *c);
void __wrap_m2_draw(expr_t const *e, int x, int L, cursor_t const *c)
{
    static int on = -1;
    if(on < 0) on = getenv("SIM_MATHLOG") != NULL;
    if(on && e) {
        char lin[600];
        m2_to_linear((expr_t *)e, lin, sizeof lin);
        fprintf(stderr, "MATH %d %d ", x - OS_X, L - OS_Y);
        for(unsigned char const *p = (unsigned char const *)lin; *p; p++)
            fprintf(stderr, *p >= 0x20 && *p < 0x7f && *p != '\\' ? "%c" : "\\x%02x", *p);
        fputc('\n', stderr);
        /* EZ3: Lowercase Letters on: the same, as drawn ("SHOWN x y 2a+b"), when it differs */
        char shown[600];
        m2_to_shown(e, shown, sizeof shown);
        if(strcmp(shown, lin)) {
            fprintf(stderr, "SHOWN %d %d ", x - OS_X, L - OS_Y);
            for(unsigned char const *p = (unsigned char const *)shown; *p; p++)
                fprintf(stderr, *p >= 0x20 && *p < 0x7f && *p != '\\' ? "%c" : "\\x%02x", *p);
            fputc('\n', stderr);
        }
        mathw(e, x, L);
    }
    __real_m2_draw(e, x, L, c);
}
/* NOV0FIX1: SIM_FIELDLOG=1: every expression drawn in a colour (setup fields, labels), as "FIELD x y linear text" */
void __real_m2_draw_color(expr_t const *e, int x, int L, uint16_t color);
void __wrap_m2_draw_color(expr_t const *e, int x, int L, uint16_t color)
{
    static int on = -1;
    if(on < 0) on = getenv("SIM_FIELDLOG") != NULL;
    if(on && e) {
        char lin[600];
        m2_to_linear((expr_t *)e, lin, sizeof lin);
        fprintf(stderr, "FIELD %d %d ", x - OS_X, L - OS_Y);
        for(unsigned char const *p = (unsigned char const *)lin; *p; p++)
            fprintf(stderr, *p >= 0x20 && *p < 0x7f && *p != '\\' ? "%c" : "\\x%02x", *p);
        fputc('\n', stderr);
        mathw(e, x, L);
    }
    __real_m2_draw_color(e, x, L, color);
}
#endif
uint8_t const *m2_os;
static char **keys;
static int nkeys, ki;

/* Cost counter (SIM_COST=1): one line on stderr per key press, with what the
   program did between taking that key and asking for the next one:
     COST <key> <instructions> <pixels written through dclear/drect/dpixel/
          dimage/dsubimage> <pixels that changed on the screen> <glyphs drawn>
          <glyphs and expressions measured> <lines evaluated> <images drawn>
          <frames pushed (dupdate)> <pixels copied back from a kept picture>
          <bytes written to storage files (PERF2)>
   The first line, key "(open)", is the app's first screen. Instructions are
   this PC's (perf counter, user mode): the calculator's count differs, but a
   key that takes 20 times fewer here takes far fewer there too. Direct writes
   to gint_vram are not in the pixel count; they are in the instructions.
   tests/costtest.py replays a fixed list of key sequences with this. */
#include <unistd.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <linux/perf_event.h>
long sim_cost[COST_N];
_Bool sim_slow;
static int sim_argc;            /* (the keys, for the logs) */
static char **sim_argv;
static long cost_px, cost_img, cost_frames, cost_write;   /* (cost_write: bytes written to storage files) */
static int cost_on, cost_fd = -1;
static char const *cost_key = "(open)";
static uint16_t cost_prev[DWIDTH * DHEIGHT];
static int perf_open(struct perf_event_attr *a)          /* HOST_NO_COUNTER: as on a machine that doesn't allow it (tests/public.py) */
{
    return getenv("HOST_NO_COUNTER") ? -1 : (int)syscall(SYS_perf_event_open, a, 0, -1, -1, 0);
}
static void cost_start(void)
{
    struct perf_event_attr a;
    sim_slow = getenv("SIM_SLOW") != NULL;
    cost_on = getenv("SIM_COST") != NULL;
    if(!cost_on) return;
    memset(&a, 0, sizeof a);
    a.type = PERF_TYPE_HARDWARE; a.size = sizeof a; a.config = PERF_COUNT_HW_INSTRUCTIONS;
    a.exclude_kernel = 1; a.exclude_hv = 1;
    cost_fd = perf_open(&a);
    memcpy(cost_prev, gint_vram, sizeof cost_prev);
}
static void cost_report(void)
{
    long long ins = 0;
    long changed = 0;
    if(!cost_on) return;
    if(cost_fd >= 0 && read(cost_fd, &ins, sizeof ins) != sizeof ins) ins = 0;
    for(int i = 0; i < DWIDTH * DHEIGHT; i++) changed += gint_vram[i] != cost_prev[i];
    memcpy(cost_prev, gint_vram, sizeof cost_prev);
    /* OPT1: a 12th number, the screen as the key left it (FNV-1a of the VRAM): tests/perfbench.py
       checks that an optimised build leaves every screen the same */
    uint32_t h = 2166136261u;
    for(int i = 0; i < DWIDTH * DHEIGHT; i++) h = (h ^ gint_vram[i]) * 16777619u;
    fprintf(stderr, "COST %s %lld %ld %ld %ld %ld %ld %ld %ld %ld %ld %08x\n", cost_key, ins, cost_px, changed,
        sim_cost[COST_GLYPH], sim_cost[COST_MEASURE], sim_cost[COST_EVAL], cost_img, cost_frames,
        sim_cost[COST_COPY], cost_write, h);
    memset(sim_cost, 0, sizeof sim_cost);
    cost_px = cost_img = cost_frames = cost_write = 0;
    if(cost_fd >= 0) ioctl(cost_fd, PERF_EVENT_IOC_RESET, 0);
}

/* V200EDGES: SIM_PAGELOG=<file>: the frame each key finds, and the last one, one after the other (396 x 224 pixels of
   16 bits, this PC's byte order): tests/v200edgestest.py lays the frames of a scrolling page over each other */
static void page_log(void)
{
    static FILE *f;
    char const *p = getenv("SIM_PAGELOG");
    if(p && !f) f = fopen(p, "wb");
    if(f) { fwrite(gint_vram, 2, DWIDTH * DHEIGHT, f); fflush(f); }
}

void dclear(uint16_t c) { cost_px += DWIDTH * DHEIGHT; for(int i = 0; i < DWIDTH * DHEIGHT; i++) gint_vram[i] = c; }
void dpixel(int x, int y, uint16_t c) { cost_px++; if((unsigned)x < DWIDTH && (unsigned)y < DHEIGHT) gint_vram[y * DWIDTH + x] = c; }
void drect(int x1, int y1, int x2, int y2, uint16_t c)
{
    /* a clipped fill, as gint's (one store per pixel, no call) */
    if(x1 < 0) x1 = 0;
    if(y1 < 0) y1 = 0;
    if(x2 >= DWIDTH) x2 = DWIDTH - 1;
    if(y2 >= DHEIGHT) y2 = DHEIGHT - 1;
    for(int y = y1; y <= y2; y++) {
        uint16_t *row = gint_vram + y * DWIDTH;
        for(int x = x1; x <= x2; x++) row[x] = c;
        if(x2 >= x1) cost_px += x2 - x1 + 1;
    }
}
void dsubimage(int x, int y, bopti_image_t const *img, int left, int top, int w, int h, int flags)
{
    (void)flags;
    cost_img++; cost_px += (long)w * h;
    for(int r = 0; r < h; r++)
        for(int c = 0; c < w; c++) {
            int X = x + c, Y = y + r, sx = left + c, sy = top + r;
            if(X < 0 || Y < 0 || X >= DWIDTH || Y >= DHEIGHT || sx < 0 || sy < 0 || sx >= img->width || sy >= img->height) continue;
            gint_vram[DWIDTH * Y + X] = img->px[img->width * sy + sx];
        }
}
void dimage(int x, int y, bopti_image_t const *img)
{
    cost_img++;
    for(int r = 0; r < img->height; r++)
        for(int c = 0; c < img->width; c++) dpixel(x + c, y + r, img->px[r * img->width + c]);
}
/* BAT1: PAUSE=<ms> in a key script: nothing is pressed for that long. The clock
   (cg_ms) moves on, the app's own timers fire (key_wait_timeout returns -1) and
   the idle steps (keywait.c: the pause save, the dim, the off) come at their
   times. SIM_PAUSELOG=1: a line on stderr per pause,
     PAUSE <ms> wakes <app timer wake-ups> frames <dupdate> rects <cg_update_rect>
           rectpx <pixels in them> instr <instructions, with SIM_COST>
   and DIM / UNDIM / POWER OFF / POWER ON at <ms> lines. SIM_DIM_S, SIM_OFF_S: the
   Backlight and Auto Power Off times (the OS's defaults: 30, 600). */
static uint32_t sim_now;
static uint32_t sim_slept;      /* BATLOG1: ms asleep (PAUSE=, the warning's hold) */
static long pause_left, pause_ms, pause_tok;
static long pz_wakes, pz_frames, pz_rects, pz_rectpx;
static long long pz_ins0;
static bool pauselog;
#define SIM_PAUSE (-100)
extern bool batt_frame(void) __attribute__((weak));
/* THEME2: the panel's frame, as the calculator's (theme.c __wrap_dupdate: theme_present into
   one buffer, sent by one DMA). SIM_PANELCOST=1: a line per frame on stderr,
   "PANEL <instructions> <rows mapped>" (this PC's instructions in theme_present: what a
   theme adds to a frame; Light adds none). SIM_PANELCHECK=<file>: each frame is also
   mapped whole, afresh; a line in the file for each frame where the two differ. */
static uint16_t sim_panel[DWIDTH * DHEIGHT];
static int part_y0, part_y1, part_x0, part_x1;
static void panel_frame(void)
{
    static int fd = -2;
    if(fd == -2) {
        fd = -1;
        if(getenv("SIM_PANELCOST")) {
            struct perf_event_attr a;
            memset(&a, 0, sizeof a);
            a.type = PERF_TYPE_HARDWARE; a.size = sizeof a; a.config = PERF_COUNT_HW_INSTRUCTIONS;
            a.exclude_kernel = 1; a.exclude_hv = 1;
            fd = perf_open(&a);
        }
    }
    long long i0 = 0, i1 = 0;
    if(fd >= 0 && read(fd, &i0, sizeof i0) != sizeof i0) i0 = 0;
    /* (not in a key's cost: SIM_COST counts the app's work, the same in every theme) */
    if(cost_fd >= 0) ioctl(cost_fd, PERF_EVENT_IOC_DISABLE, 0);
    int n = 0;
    if(part_x1) theme_present_in(sim_panel, part_y0, part_y1, part_x0, part_x1);     /* V200HOLD: as theme.c's os_update_rows */
    else n = theme_present(sim_panel);
    if(cost_fd >= 0 && !getenv("SIM_PANELCHECK") && !getenv("SIM_LITLOG")) ioctl(cost_fd, PERF_EVENT_IOC_ENABLE, 0);
    if(fd >= 0) {
        if(read(fd, &i1, sizeof i1) != sizeof i1) i1 = 0;
        fprintf(stderr, "PANEL %lld %d\n", i1 - i0, n);
    }
    else if(getenv("SIM_PANELCOST")) fprintf(stderr, "PANEL 0 %d\n", n);
    /* THEME2 (audit): SIM_LITLOG=<file>: a black bar (>= 120 columns, >= 12 rows) on the page
       that is not a registered lit row (theme_sel_rect) is logged: it shows as an ink bar */
    char const *ll = getenv("SIM_LITLOG");
    if(ll) {
        int run = 0, y0 = -1;
        for(int y = FR_Y + 23; y < FR_Y + FR_H - 23; y++) {
            uint16_t const *r = gint_vram + DWIDTH * y;
            int best = 0, cur = 0;
            for(int x = FR_X; x < FR_X + FR_W; x++) { cur = r[x] == 0x0000 ? cur + 1 : 0; if(cur > best) best = cur; }
            if(best >= 40) { if(!run) y0 = y; run++; }
            else {
                if(run >= 12) {
                    FILE *f = fopen(ll, "a");
                    if(f) { fprintf(f, "LIT y=%d..%d key=%s |", y0 - FR_Y, y - 1 - FR_Y, cost_key);
                            for(int i = 1; i < sim_argc; i++) fprintf(f, " %s", sim_argv[i]);
                            fprintf(f, " | %s\n", getenv("SIM_APP") ? getenv("SIM_APP") : ""); fclose(f); }
                }
                run = 0;
            }
        }
    }
    char const *chk = getenv("SIM_PANELCHECK");
    if(chk) {
        static uint16_t fresh[DWIDTH * DHEIGHT];
        theme_frame();
        for(int y = 0; y < DHEIGHT; y++) theme_row(fresh + DWIDTH * y, gint_vram + DWIDTH * y, 0, DWIDTH, y);
        int bad = 0, first = -1;
        for(int y = 0; y < DHEIGHT; y++)
            if(memcmp(fresh + DWIDTH * y, sim_panel + DWIDTH * y, DWIDTH * 2)) { bad++; if(first < 0) first = y; }
        if(bad) {
            FILE *f = fopen(chk, "a");
            if(f) {
                int fx = 0;
                while(fx < DWIDTH && fresh[DWIDTH * first + fx] == sim_panel[DWIDTH * first + fx]) fx++;
                fprintf(f, "%s rows=%d first=%d x=%d raw=%04x panel=%04x fresh=%04x key=%s |", theme_pal(theme_cur)->name, bad, first, fx,
                        gint_vram[DWIDTH * first + fx], sim_panel[DWIDTH * first + fx], fresh[DWIDTH * first + fx], cost_key);
                for(int i = 1; i < sim_argc; i++) fprintf(f, " %s", sim_argv[i]);
                fprintf(f, "\n");
                fclose(f);
            }
        }
    }
    if(cost_fd >= 0 && (getenv("SIM_PANELCHECK") || getenv("SIM_LITLOG"))) ioctl(cost_fd, PERF_EVENT_IOC_ENABLE, 0);
}
/* V110MYTHEME, V200ANIM: menu animations (menuanim.c). SIM_MENUANIM=n: style n (1 Slide ...), SIM_ANIMSPEED=n; else Off
   (a new CG100+ has Slide: SIM_ANIMDEF=1 keeps that). SIM_ANIMLOG=1: a line on stderr for each step and frame
   ("ANIM <what> dx dy ms <pixels sent since the last>", "FRAME ms <pixels sent>"; "FRAME ms cut": a key ended the
   selector's glide, nothing more is sent); SIM_ANIMDIR=<folder>: the panel after each as NNN.ppm; SIM_ANIMMS=n: a step
   takes n ms (15); SIM_ANIMKEY=n: a key goes down during the nth step (as a next key written !KEY does at once).
   V200GLIDE, a held key's steps: they wait for the clock themselves; SIM_DRAWMS=n: the program takes n ms to draw a frame while
   a key repeats, SIM_PUTPX=n: n pixels go to the panel in a ms; "LATE n": a repeat came n ms after it was due; "FRAME ms done": the
   "JUMP x0 y0 x1 y1 rows pixels app held typed graph": a frame that changed the panel at once, without a step (v200animalltest.py);
   steps have sent all of it, and "FRAME MISSED n" when n pixels of the panel are not the frame's */
#include "menuanim.h"
#include "caret.h"
extern int anim_frame(uint16_t const *f, int y0, int y1) __attribute__((weak));
extern void anim_keep(uint16_t const *f) __attribute__((weak));
extern void anim_keep_box(int x0, int y0, int x1, int y1, uint16_t const *px, int stride) __attribute__((weak));
extern bool anim_on(void) __attribute__((weak));
extern bool anim_viewed, anim_at_once;
static uint16_t anim_pan[DWIDTH * DHEIGHT];
static int anim_n, anim_steps;
int work_bar_at(void) __attribute__((weak));
static void frame_sent(void);
static uint16_t *bar_f;
static void anim_shot(void)
{
    char const *d = getenv("SIM_ANIMDIR");
    char p[300];
    if(!d) return;
    snprintf(p, sizeof p, "%s/%03d.ppm", d, anim_n++);
    FILE *f = fopen(p, "wb");
    if(!f) return;
    fprintf(f, "P6 %d %d 255\n", DWIDTH, DHEIGHT);
    for(int i = 0; i < DWIDTH * DHEIGHT; i++) {
        int c = anim_pan[i], r = c >> 11, g = c >> 5 & 63, b = c & 31;
        fputc(r << 3 | r >> 2, f); fputc(g << 2 | g >> 4, f); fputc(b << 3 | b >> 2, f);
    }
    fclose(f);
}
static int held_ms;
static int env_ms(char const *n) { char const *v = getenv(n); return v ? atoi(v) : 0; }
static int anim_win[4], anim_x, anim_y;
int anim_sent;
/* V200HOMETILE: the panel behind animstep.c, which is the calculator's own. SIM_NOSTEP=1: no memory for a step's picture */
static void sim_put_time(void)
{
    static int px;
    if(!held_ms || !env_ms("SIM_PUTPX")) { px = 0; return; }
    px += anim_sent;
    sim_now += px / env_ms("SIM_PUTPX");
    px %= env_ms("SIM_PUTPX");
}
uint16_t *pan_alloc(void) { return getenv("SIM_NOSTEP") ? NULL : malloc(DWIDTH * DHEIGHT * 2); }
void pan_free(uint16_t *step) { free(step); }
void pan_wait(void) {}
void pan_rows(uint16_t const *step, int y, int rows)
{
    if(y & 3 || rows & 3 || y < 0 || y + rows > DHEIGHT) abort();
    memcpy(anim_pan + DWIDTH * y, step + DWIDTH * y, DWIDTH * 2 * rows);
}
void pan_begin(int x0, int y0, int x1, int y1)
{
    if(x0 < 0 || y0 < 0 || x1 >= DWIDTH || y1 >= DHEIGHT || x1 < x0 || y1 < y0 || anim_win[3]) abort();
    anim_win[0] = anim_x = x0; anim_win[1] = anim_y = y0; anim_win[2] = x1; anim_win[3] = y1 + 1;
}
void pan_put(uint16_t const *px, int n)
{
    if(n < 0) abort();
    while(n-- > 0) {
        if(anim_y >= anim_win[3]) abort();
        anim_pan[DWIDTH * anim_y + anim_x] = *px++;
        if(++anim_x > anim_win[2]) { anim_x = anim_win[0]; anim_y++; }
    }
}
void pan_end(void)
{
    if(anim_y != anim_win[3] || anim_x != anim_win[0]) abort();     /* (the box is filled, no more and no less) */
    anim_win[3] = 0;
}
uint16_t const *anim_row(uint16_t const *f, int y) { if(y < 0 || y >= DHEIGHT) abort(); return f + DWIDTH * y; }
void anim_step(char const *what, int dx, int dy)
{
    anim_steps++;
    anim_show();
    sim_put_time();
    if(getenv("SIM_ANIMLOG")) fprintf(stderr, "ANIM %s %d %d %u %d\n", what, dx, dy, cg_ms(), anim_sent);
    anim_sent = 0;
    anim_shot();
    sim_now += getenv("SIM_ANIMMS") ? atoi(getenv("SIM_ANIMMS")) : 15;
}
void anim_until(char const *what, int dx, int dy, uint32_t t);
static int sim_next_early(void);
bool key_fresh_down(void)
{
    char const *n = getenv("SIM_ANIMKEY");
    return sim_next_early() || (n && anim_steps >= atoi(n));
}
#include "offstyle.h"
extern bool start_due __attribute__((weak));
extern void start_play(uint16_t const *f) __attribute__((weak));
/* V200ANIM: the screen in the panel's colours, as theme.c's */
bool theme_make_ready(void) { if(batt_frame) batt_frame(); if(theme_cur) panel_frame(); return true; }
uint16_t const *theme_ready_frame(void) { return theme_cur ? sim_panel : gint_vram; }
static void sim_anim(void)
{
    uint16_t const *f = theme_cur ? sim_panel : gint_vram;
    if(work_bar_in && work_bar_in((uint16_t *)f)) { bar_f = (uint16_t *)f; if(theme_cur) theme_dirty(FR_Y + 20, FR_Y + 22); }
    if(&start_due && start_due) start_play(f);
    anim_steps = 0;
    if(held_ms) sim_now += env_ms("SIM_DRAWMS");
    if(caret_frame && part_x1) caret_frame_part((uint16_t *)f, part_y0, part_y1, part_x0, part_x1);     /* V200CARET: as theme.c */
    else if(caret_frame) caret_frame((uint16_t *)f);
    int jump[6] = { DWIDTH, -1, -1, -1, 0, 0 };     /* V200ANIMALL: what changes: x0 y0 x1 y1, its rows, its pixels */
    if(anim_on && anim_on() && getenv("SIM_ANIMLOG")) for(int y = 0; y < DHEIGHT; y++) {
        int n = 0;
        for(int x = 0; x < DWIDTH; x++) if(anim_pan[DWIDTH * y + x] != f[DWIDTH * y + x]) { n++; if(x < jump[0]) jump[0] = x; if(x > jump[2]) jump[2] = x; }
        if(n) { if(jump[1] < 0) jump[1] = y; jump[3] = y; jump[4]++; jump[5] += n; }
    }
    int r = anim_frame(f, part_x1 ? part_y0 : 0, part_x1 ? part_y1 : DHEIGHT - 1);
    if(jump[4] && !anim_steps) fprintf(stderr, "JUMP %d %d %d %d %d %d %d %d %d %d %d\n", jump[0], jump[1], jump[2], jump[3], jump[4], jump[5], os_cur_app, held_ms, m2_line_live || m2_blink_shown() || (caret_away && caret_away()), anim_viewed, anim_at_once);
    bool cut = r == ANIM_CUT;
    if(cut && caret_frame) { caret_restore(); caret_frame(NULL); }
    if(anim_keep && r != ANIM_DONE && r != ANIM_LATER) anim_keep(f);
    if(getenv("SIM_ANIMLOG")) fprintf(stderr, cut ? "FRAME %u cut\n" : r == ANIM_DONE ? "FRAME %u done\n" : "FRAME %u\n", cg_ms());
    anim_sent = 0;
    if(r == ANIM_DONE) {
        int miss = 0;
        for(int i = 0; i < DWIDTH * DHEIGHT; i++) miss += anim_pan[i] != f[i];
        if(miss) fprintf(stderr, "FRAME MISSED %d\n", miss);
    }
    if(cut || !(anim_on && anim_on()) && !getenv("SIM_ANIMDIR")) return;
    memcpy(anim_pan, f, sizeof anim_pan);
    if(getenv("SIM_ANIMDIR")) anim_shot();
}
static uint16_t row_sent[DWIDTH * DHEIGHT];     /* V200HOLD: Light's panel (SIM_ROWCHECK) */
static bool row_check(void) { static int on = -1; if(on < 0) on = getenv("SIM_ROWCHECK") != NULL; return on; }
/* V200CARET: the cursor's steps (caret.c). SIM_CARET=n, SIM_BLINK=n, SIM_SHAPE=n: the settings' numbers (else Off, Casio's: SIM_ANIMDEF=1
   keeps a new CG100+'s). SIM_ANIMLOG=1: "CARET x y w h level ms <pixels sent>" for each step on the panel; SIM_ANIMDIR has them as
   the others' steps; SIM_CARETMS=n: a step's time (16, the calculator's tick); SIM_ANIMKEY=n: a key goes down after the nth */
void panel_done(void) {}
void caret_shown(int x, int y, int w, int h, int level)
{
    anim_steps++;
    if(getenv("SIM_ANIMLOG")) fprintf(stderr, "CARET %d %d %d %d %d %u %d\n", x, y, w, h, level, cg_ms(), anim_sent);
    anim_sent = 0;
    anim_shot();
}
/* V200EQFAST: the loading bar (busy.c). SIM_BARLOG=1: "BAR ms done" for each time its rows are sent (done: how many columns are the
   accent's, in tenths of a percent; -1: it is gone); SIM_ANIMDIR has them as the others' steps */
bool work_bar_in(uint16_t *f) __attribute__((weak));
void work_bar_out(uint16_t *f, bool in) __attribute__((weak));
uint16_t const *theme_panel_now(void) { return theme_cur ? sim_panel : NULL; }
bool theme_panel_rows(int x0, int x1, int y0, int y1, uint16_t const *px)
{
    for(int y = y0; y <= y1; y++) memcpy(anim_pan + DWIDTH * y + x0, px + DWIDTH * (y - y0) + x0, (x1 - x0 + 1) * 2);
    if(getenv("SIM_BARLOG")) fprintf(stderr, "BAR %u %d %d %d %d\n", cg_ms(), work_bar_at(), x0, x1, y0);
    anim_shot();
    return true;
}
extern bool work_leaving __attribute__((weak));
void dupdate(void) { bar_f = NULL; frame_sent(); if(bar_f) work_bar_out(bar_f, true); }
static void frame_sent(void) { static int ll = -1; if(&work_leaving && work_leaving) return; if(caret_restore) caret_restore(); if(ll < 0) ll = getenv("SIM_LANGLOG") != NULL; if(row_check()) memcpy(row_sent, gint_vram, sizeof row_sent); if(ll) fprintf(stderr, "LANGFRAME\n"); if(batt_frame) batt_frame(); /* BAT2: as theme.c's */ cost_frames++; pz_frames++; if(theme_cur) panel_frame(); /* THEME1/THEME2: as the calculator's (theme.c) */ if(anim_frame) sim_anim(); }
/* V200HOLD (os.h): the rows sent. SIM_ROWCHECK=1: a line on stderr for each ("ROWS y0 y1"), and "ROWS MISSED y" when a row
   outside them (or in them, a column outside x0-x1) is not what the panel had */
void os_update_rows(int y0, int y1, int x0, int x1)
{
    static uint16_t was[DWIDTH * DHEIGHT];
    bool check = row_check();
    uint16_t const *now = theme_cur ? sim_panel : row_sent;
    if(check) memcpy(was, now, sizeof was);
    part_y0 = y0; part_y1 = y1; part_x0 = x0; part_x1 = x1;
    dupdate();
    part_x1 = 0;
    if(!check) return;
    fprintf(stderr, "ROWS %d %d\n", y0, y1);
    for(int y = 0; y < DHEIGHT; y++)
        if(y < y0 || y > y1 ? memcmp(was + DWIDTH * y, now + DWIDTH * y, DWIDTH * 2) : memcmp(was + DWIDTH * y, now + DWIDTH * y, x0 * 2)
           || memcmp(was + DWIDTH * y + x1 + 1, now + DWIDTH * y + x1 + 1, (DWIDTH - 1 - x1) * 2)) { fprintf(stderr, "ROWS MISSED %d\n", y); break; }
}
/* V110POLISH: SIM_BUSYSHOT=<folder>: storage calls are told to busy.c as lib/files.c does, and each piece of the
   panel sent for its icon is a picture there (0.ppm on: the panel as it is then; odd ones with the icon) */
static void busy_shot(int x0, int y0, int x1, int y1)
{
    static uint16_t pan[DWIDTH * DHEIGHT];
    static int n;
    if(!n) for(int y = 0; y < DHEIGHT; y++) {
        if(theme_cur) theme_row(pan + DWIDTH * y, gint_vram + DWIDTH * y, 0, DWIDTH, y);
        else memcpy(pan + DWIDTH * y, gint_vram + DWIDTH * y, DWIDTH * 2);
    }
    for(int y = y0; y <= y1; y++) {
        if(theme_cur) theme_row(pan + DWIDTH * y + x0, gint_vram + DWIDTH * y + x0, x0, x1 - x0 + 1, y);
        else memcpy(pan + DWIDTH * y + x0, gint_vram + DWIDTH * y + x0, (x1 - x0 + 1) * 2);
    }
    char path[512];
    snprintf(path, sizeof path, "%s/%d.ppm", getenv("SIM_BUSYSHOT"), n++);
    FILE *f = fopen(path, "wb");
    if(!f) return;
    fprintf(f, "P6\n%d %d\n255\n", DWIDTH, DHEIGHT);
    for(int i = 0; i < DWIDTH * DHEIGHT; i++) { uint16_t c = pan[i]; fputc((c >> 11) << 3, f); fputc(((c >> 5) & 63) << 2, f); fputc((c & 31) << 3, f); }
    fclose(f);
}
/* V200ANIM: a box sent on its own is on the panel, and in the frame the next one comes from */
static void sim_anim_box(int x0, int y0, int x1, int y1)
{
    static uint16_t px[DWIDTH * DHEIGHT];
    if(x0 < 0) x0 = 0;
    if(y0 < 0) y0 = 0;
    if(x1 >= DWIDTH) x1 = DWIDTH - 1;
    if(y1 >= DHEIGHT) y1 = DHEIGHT - 1;
    if(x1 < x0 || y1 < y0) return;
    for(int y = y0; y <= y1; y++) {
        uint16_t *d = px + DWIDTH * y + x0;
        if(theme_cur) theme_row(d, gint_vram + DWIDTH * y + x0, x0, x1 - x0 + 1, y);
        else memcpy(d, gint_vram + DWIDTH * y + x0, (x1 - x0 + 1) * 2);
        memcpy(anim_pan + DWIDTH * y + x0, d, (x1 - x0 + 1) * 2);
    }
    if(anim_keep_box) anim_keep_box(x0, y0, x1, y1, px + DWIDTH * y0 + x0, DWIDTH);
}
bool (*cg_file_busy)(int what);
#define FILE_BUSY(w) do { if(cg_file_busy) cg_file_busy(w); } while(0)
void cg_update_rect(int x0, int y0, int x1, int y1) { if(cg_file_busy && !busy_quiet) busy_shot(x0, y0, x1, y1); if(batt_frame) batt_frame(); pz_rects++; pz_rectpx += (long)(x1 - x0 + 1) * (y1 - y0 + 1); if(theme_cur) theme_dirty(y0, y1); if((anim_on && anim_on()) || getenv("SIM_ANIMDIR")) sim_anim_box(x0, y0, x1, y1); }
void cg_tick_ms(int ms) { (void)ms; }
/* CLK1: the real lib/clock.c, with its own register file instead of the CPG (here, so
   that every harness that builds sim.c has it too) */
#define CG_CLOCK_HOST
#include "../../lib/clock.c"
void cg_idle(void) { cg_clock_wait(); }     /* CLK1: as lib/sys.c's */
/* CLK1: lib/clock.c (CG_CLOCK_HOST) reports each clock write: SIM_CLOCKLOG=1 prints
   "CLOCK high|os|low <FRQCR> at <ms>"; the file calls below log "FILE WRITE|DELETE <name> at <ms>" */
static bool clocklog_on(void) { return getenv("SIM_CLOCKLOG") != NULL; }
void cg_clock_trace(char const *what, uint32_t frqcr)
{
    if(clocklog_on()) fprintf(stderr, "CLOCK %s %08x at %u\n", what, frqcr, sim_now);
}
static int sim_dim = -1, sim_off = -1;      /* set in System > Power Properties */
/* Casio's own two values (SIM_NOCASIO=1: an OS whose RAM CG100+ does not know, 02.00); powertime.c has CG100+'s */
bool os_casio_known(void) { return !getenv("SIM_NOCASIO"); }
int os_casio_dim_ms(void) { if(!os_casio_known()) return 30000; return sim_dim >= 0 ? sim_dim : (getenv("SIM_DIM_S") ? atoi(getenv("SIM_DIM_S")) : 30) * 1000; }
int os_casio_off_ms(void) { if(!os_casio_known()) return 600000; return sim_off >= 0 ? sim_off : (getenv("SIM_OFF_S") ? atoi(getenv("SIM_OFF_S")) : 600) * 1000; }
/* SIM_CASIOLOG=1: each write, "CASIO off|dim <ms>" */
void os_casio_set_dim_ms(int ms) { if(getenv("SIM_CASIOLOG")) fprintf(stderr, "CASIO dim %d\n", ms); if(os_casio_known()) sim_dim = ms; }
void os_casio_set_off_ms(int ms) { if(getenv("SIM_CASIOLOG")) fprintf(stderr, "CASIO off %d\n", ms); if(os_casio_known()) sim_off = ms; }
void os_hw_dim(bool dim) { if(pauselog) fprintf(stderr, "%s at %u\n", dim ? "DIM" : "UNDIM", sim_now); }
/* V103POWER: the backlight dark (keywait.c, before the save and the OS's off): logged only
   (SIM_FRAMELOG "BACKLIGHT dark", SIM_PAUSELOG "DARK at"); v103powertest checks the order */
void os_hw_dark(void)
{
    if(getenv("SIM_FRAMELOG")) fprintf(stderr, "BACKLIGHT dark\n");
    if(pauselog) fprintf(stderr, "DARK at %u\n", sim_now);
}
bool os_full_screen;
int os_backlight;
void os_present(void) { dupdate(); }
void key_wait_release(void) {}
uint32_t key_last_at;       /* (lib/keys.c's: here every key comes at once) */
/* V200KINFIX: SIM_USB=2: the cable in and a computer answering; SIM_USB_AT=<ms>: the cable goes in then; SIM_USB_USED: the rig or
   the installer talks over it */
bool cg_remote_connected(void) { return getenv("SIM_USB") && atoi(getenv("SIM_USB")) == 2; }
bool cg_remote_used(void) { return getenv("SIM_USB_USED") != NULL; }
/* V200BOOT: SIM_LINKBUSY=<ms>: a computer talks over the cable until then */
bool cg_remote_busy(void) { char const *b = getenv("SIM_LINKBUSY"); return b && (int)sim_now < atoi(b); }
bool cg_remote_open(void) { return false; }     /* CLK1 (lib/remote.c): no USB link in the simulator */
bool cg_remote_start(void) { return true; }
void cg_remote_stop(void) {}
void cg_remote_hold(void) {}
void cg_remote_release(void) {}

/* V101FILES: lib/usbflash.c's cable and USB Flash */
int cg_usb_cable(void)
{
    char const *s = getenv("SIM_USB"), *at = getenv("SIM_USB_AT");
    if(at) {                /* (in,out,in: at each time the cable changes over) */
        int in = 0;
        for(char const *p = at; p; p = strchr(p, ','), p = p ? p + 1 : NULL) if(cg_ms() >= (uint32_t)atoi(p)) in = !in;
        return in;
    }
    return s ? atoi(s) == 2 ? 1 : atoi(s) : 0;
}
/* V200CASIOLINK: Screen Receiver: on until it is stopped or the cable is out. SIM_TEXTLOG: "USBSCREEN on", "USBSCREEN <why it ended>" */
static bool sim_screen;
void cg_screen_stop(char const *why)
{
    if(sim_screen && textlog) fprintf(stderr, "USBSCREEN %s\n", why);
    sim_screen = false;
}
bool cg_screen_on(void)
{
    if(sim_screen && cg_usb_cable() != 1) cg_screen_stop("the cable is out");
    return sim_screen;
}
/* (ours is opened only with When plugged in > Remote; SIM_USB=2: a computer answers it) */
cg_cable_t cg_cable_state(void)
{
    if(cg_screen_on()) return cg_remote_connected() ? CG_CABLE_SHOWN : CG_CABLE_SCREEN;
    return cg_usb_cable() != 1 ? CG_CABLE_OUT : cg_remote_connected() ? CG_CABLE_LINKED : CG_CABLE_ASKING;
}

/* V200CABLE: the page it starts from as a frame of its own; the session is Casio's: only said */
bool cg_usb_session(cg_usb_kind_t kind)
{
    if(cg_usb_cable() < 0) return false;
    if(kind == CG_USB_RECEIVER) {
        if(cg_usb_cable() != 1) return false;
        sim_screen = true;
        if(textlog) fprintf(stderr, "USBSCREEN on\n");
        return true;
    }
    cg_screen_stop("for Casio's screen");
    if(textlog) fprintf(stderr, kind == CG_USB_UPDATE ? "USBUPDATE (Casio's OS Update)\n" : "USBFLASH (Casio's USB Flash)\n");
    char const *page = getenv("SIM_USB_PAGE");
    if(page) {
        FILE *f = fopen(page, "wb");
        if(f) { fwrite(gint_vram, 2, DWIDTH * DHEIGHT, f); fclose(f); }
    }
    if(kind != CG_USB_FLASH) return true;
    char const *f = getenv("SIM_USB_FILE");
    char const *colon = f ? strrchr(f, ':') : NULL;
    if(!colon) return true;
    char host[512];
    int n = colon - f < (int)sizeof host - 1 ? (int)(colon - f) : (int)sizeof host - 1;
    memcpy(host, f, n);
    host[n] = 0;
    FILE *in = fopen(host, "rb");
    if(!in) return true;
    static char buf[1 << 22];
    int size = fread(buf, 1, sizeof buf, in);
    fclose(in);
    char name[300];
    snprintf(name, sizeof name, "My files\\%s", colon + 1);
    file_write(name, buf, size);
    return true;
}
uint32_t cg_ms(void) { return sim_now; }
uint32_t cg_us(void) { return sim_now * 1000; }
void cg_sleep_ms(int ms) { (void)ms; }

void memory_app_opened(int app) __attribute__((weak));     /* V1APPS2: memory.c (main.c calls it) */

/* Storage: nothing by default (every run starts from factory state). With
   SIM_STORE=<folder> files are really read and written there, for save and
   reload tests. */
/* V101FILES: a storage name as the host's path: "\\" is "/", and a name's Latin-1
   letters (as the calculator's file calls give them, file_find_all) are UTF-8 here */
static void sim_path(char *path, int size, char const *n)
{
    int k = snprintf(path, size, "%s/", getenv("SIM_STORE"));
    for(; *n && k < size - 3; n++) {
        uint8_t c = (uint8_t)*n;
        if(c == '\\') path[k++] = '/';
        else if(c < 0x80) path[k++] = (char)c;
        else { path[k++] = (char)(0xc0 | c >> 6); path[k++] = (char)(0x80 | (c & 0x3f)); }
    }
    path[k] = 0;
}
/* V101CRASH: SIM_FILEFAIL=<call>:<error> (read, write, delete, all; "write:-11"): every such storage call
   on any file but CG100P.LOG fails with that error, as lib/files.c tells the error log (elog.c). "log:-11": the
   writes of CG100P.LOG itself */
#include "elog.h"
#include "bigint.h"
static int file_fail(int op, char const *call, char const *n, int size)
{
    char const *f = getenv("SIM_FILEFAIL"), *c = f ? strchr(f, ':') : NULL;
    if(!c) return 0;
    char w[16];
    int k = c - f < 15 ? (int)(c - f) : 15;
    memcpy(w, f, k);
    w[k] = 0;
    bool log = !strcmp(n, ELOG_FILE);
    if(log ? strcmp(w, "log") || op != 1 : strcmp(w, call) && strcmp(w, "all")) return 0;
    int rc = atoi(c + 1);
    ELOG(elog_file, op, rc, size, n);
    return rc;
}
/* V200KINFIX (Kin1009's): SIM_CUTAT=N: the power goes at the Nth part written (half of it is), delete or rename (not done)
   of a file whose name starts with SIM_CUTIN ("" any): memfilestest.py */
static bool cut_here(char const *n)
{
    static int left = -1;
    if(left < 0) left = getenv("SIM_CUTAT") ? atoi(getenv("SIM_CUTAT")) : 0;
    char const *in = getenv("SIM_CUTIN") ? getenv("SIM_CUTIN") : "";
    return left && !strncmp(n, in, strlen(in)) && !--left;
}
static FILE *store_open(char const *n, char const *mode)
{
    char path[512];
    if(!getenv("SIM_STORE")) return NULL;
    sim_path(path, sizeof path, n);     /* KEYS1: "Capt\\Capt01.bmp" */
    return fopen(path, mode);
}
/* KEYS1: a folder in storage (SIM_STORE: a real one; SIM_FILELOG=1: a line per write) */
#include <sys/stat.h>
/* V200SELFTEST: the self-test's own files (selftest.c st_file), asked as lib/files.c asks: even sizes, 0 for a write that went well */
#include "selftest.h"
int (*cg_file_fake)(cg_file_call_t const *c);
bool cg_keys_off;
volatile uint32_t cg_key_looks;
static int fake(int op, char const *n, char const *to, void const *b, int size, int offset, int total)
{
    bool pad = (op == CG_OP_WRITE || op == CG_OP_WRITE_PART) && (size & 1);
    char *t = pad ? calloc(1, (size_t)size + 1) : NULL;
    if(pad) memcpy(t, b, (size_t)size);
    int rc = cg_file_fake(&(cg_file_call_t){ op, n, to, pad ? t : (void *)b, size + pad, offset, total + (op == CG_OP_WRITE_PART && (total & 1)) });
    free(t);
    if(rc < 0) ELOG(elog_file, op, rc, size, n);
    return rc == CG_FILE_REAL ? -1 : rc;
}
/* (lib's write with the size as it is) */
static int fake_exact(int op, char const *n, void const *b, int size, int offset, int total)
{
    int rc = cg_file_fake(&(cg_file_call_t){ op, n, NULL, (void *)b, size, offset, total });
    if(rc < 0) ELOG(elog_file, op, rc, size, n);
    return rc;
}
int file_mkdir(char const *n)
{
    if(cg_file_fake) return fake(CG_OP_MKDIR, n, NULL, NULL, 0, 0, 0);
    char path[512];
    if(getenv("SIM_FILELOG")) fprintf(stderr, "FILE MKDIR %s\n", n);
    if(!getenv("SIM_STORE")) return 0;
    sim_path(path, sizeof path, n);     /* V1APPS2: folders in folders */
    mkdir(path, 0777);
    return 0;
}
/* V200SNAP: lib/files.c's two for save.c. SIM_CUT=N: the power goes in the middle of the Nth of them (half of it
   done, as a flash write cut short), the program ends at once: savetest.py */
static bool sim_cut_n(void)
{
    static int left = -1;
    if(left < 0) { char const *s = getenv("SIM_CUT"); left = s ? atoi(s) : 0; }
    return left > 0 && --left == 0;
}
/* PY129: SIM_CUTIN=NAME: SIM_CUT counts every write, delete and rename of the files that start so, and only those */
static bool sim_cut_in(char const *n)
{
    char const *in = getenv("SIM_CUTIN");
    return in && !strncmp(n, in, strlen(in)) && sim_cut_n();
}
static bool sim_cut(void) { return !getenv("SIM_CUTIN") && sim_cut_n(); }
int file_read(char const *n, void *b, int m)
{
    if(cg_file_fake) return m ? fake(CG_OP_READ, n, NULL, b, m, 0, 0) : 0;
    int bad = file_fail(0, "read", n, m);
    if(bad) return bad;
    FILE *f = store_open(n, "rb");
    if(!f) return -1;
    int got = fread(b, 1, m, f);
    fclose(f);
    return got;
}
int file_write(char const *n, void const *d, int s)
{
    if(cg_file_fake) return fake(CG_OP_WRITE, n, NULL, d, s, 0, 0);
    int bad = file_fail(1, "write", n, s);
    if(getenv("SIM_FILELOG")) fprintf(stderr, "FILE WRITE %s %d\n", n, s);
    if(bad) return bad;
    cg_clock_os();          /* CLK1: as lib/files.c's os_call */
    FILE_BUSY(1); FILE_BUSY(-1);
    if(clocklog_on()) fprintf(stderr, "FILE WRITE %s at %u\n", n, sim_now);
    cost_write += s;
    FILE *f = store_open(n, "wb");
    if(!f) return s;
    fwrite(d, 1, s, f);
    fclose(f);
    return s;
}

/* V1APPS: the CSV file lists: the entries of SIM_STORE (or a folder in it)
   matching "*" or "*.ext", folders included (none without SIM_STORE) */
#include <dirent.h>
#include <strings.h>
int file_find(char const *pattern, file_find_t *out, int max)
{
    if(cg_file_fake) return fake(CG_OP_FINDALL, pattern, NULL, out, max, 0, 0);
    char dir[512];
    if(!getenv("SIM_STORE")) return 0;
    char const *sep = strrchr(pattern, '\\');
    char sub[64] = "";          /* (no "%.*s": fxprintf.h's printf has no '*') */
    if(sep && sep - pattern < 63) { memcpy(sub, pattern, sep - pattern); sub[sep - pattern] = 0; }
    snprintf(dir, sizeof dir, "%s/%s", getenv("SIM_STORE"), sub);
    char const *pat = sep ? sep + 1 : pattern;
    DIR *d = opendir(dir);
    if(!d) return -1;
    int n = 0;
    struct dirent *e;
    while(n < max && (e = readdir(d))) {
        if(e->d_name[0] == '.' || strlen(e->d_name) > FILE_NAME_MAX) continue;
        if(pat[0] == '*' && pat[1] == '.') {
            char const *dot = strrchr(e->d_name, '.');
            if(!dot || strcasecmp(dot, pat + 1)) continue;
        }
        char path[1100];
        struct stat st;
        snprintf(path, sizeof path, "%s/%s", dir, e->d_name);
        if(stat(path, &st)) continue;
        snprintf(out[n].name, sizeof out[n].name, "%s", e->d_name);
        out[n].folder = S_ISDIR(st.st_mode);
        out[n].size = S_ISDIR(st.st_mode) ? 0 : (uint32_t)st.st_size;
        n++;
    }
    closedir(d);
    return n;
}
/* V101FILES: lib/files.c's file_find_all: names as the calculator gives them (Latin-1;
   cut 1: longer than FILE_NAME_MAX, cut; cut 2: a letter over U+00FF, as '?') */
int file_find_all(char const *pattern, file_find_t *out, int max)
{
    if(cg_file_fake) return fake(CG_OP_FINDALL, pattern, NULL, out, max, 1, 0);
    char dir[512];
    if(!getenv("SIM_STORE")) return -1;
    char const *sep = strrchr(pattern, '\\');
    char sub[64] = "";
    if(sep && sep - pattern < 63) { memcpy(sub, pattern, sep - pattern); sub[sep - pattern] = 0; }
    sim_path(dir, sizeof dir, sub);
    DIR *d = opendir(dir);
    if(!d) return -1;
    int n = 0;
    struct dirent *e;
    /* (sorted, so that a run's order never depends on the host's file system) */
    struct dirent **list;
    closedir(d);
    int k = scandir(dir, &list, NULL, alphasort);
    if(k < 0) return -1;
    for(int i = 0; i < k; i++) {
        e = list[i];
        if(n < max && strcmp(e->d_name, ".") && strcmp(e->d_name, "..")) {
            char lat[300];
            int m = 0, wide = 0;
            for(uint8_t const *s = (uint8_t const *)e->d_name; *s && m < 299; ) {
                uint32_t u = *s++;
                if(u >= 0xc0 && (*s & 0xc0) == 0x80) {
                    int more = u >= 0xf0 ? 3 : u >= 0xe0 ? 2 : 1;
                    u &= 0x3f >> more;
                    while(more-- && (*s & 0xc0) == 0x80) u = u << 6 | (*s++ & 0x3f);
                }
                if(u > 0xff) { wide = 1; u = '?'; }
                lat[m++] = (char)u;
            }
            lat[m] = 0;
            char path[1100];
            struct stat st;
            snprintf(path, sizeof path, "%s/%s", dir, e->d_name);
            if(!stat(path, &st)) {
                int c = m > FILE_NAME_MAX ? FILE_NAME_MAX : m;
                memcpy(out[n].name, lat, c);
                out[n].name[c] = 0;
                out[n].folder = S_ISDIR(st.st_mode);
                out[n].size = S_ISDIR(st.st_mode) ? 0 : (uint32_t)st.st_size;
                out[n].cut = m > FILE_NAME_MAX ? 1 : wide ? 2 : 0;
                n++;
            }
        }
        free(e);
    }
    free(list);
    return n;
}
int file_size(char const *n)
{
    if(cg_file_fake) return fake(CG_OP_SIZE, n, NULL, NULL, 0, 0, 0);
    FILE *f = store_open(n, "rb");
    if(!f) return -1;
    fseek(f, 0, SEEK_END);
    int s = (int)ftell(f);
    fclose(f);
    return s;
}
int file_write_exact(char const *n, void const *d, int s) { if(cg_file_fake) return fake_exact(CG_OP_WRITE, n, d, s, 0, 0); return file_write(n, d, s) == s ? 0 : -1; }

int file_delete(char const *n)
{
    if(cg_file_fake) return fake(CG_OP_DELETE, n, NULL, NULL, 0, 0, 0);
    if(sim_cut_in(n)) _exit(0);
    char path[512];
    cg_clock_os();          /* CLK1: as lib/files.c's os_call */
    FILE_BUSY(1); FILE_BUSY(-1);
    if(clocklog_on()) fprintf(stderr, "FILE DELETE %s at %u\n", n, sim_now);
    if(!getenv("SIM_STORE")) return -1;
    if(cut_here(n)) _exit(9);
    sim_path(path, sizeof path, n);     /* V1APPS2: folders in folders */
    return remove(path) ? -1 : 0;
}

/* V1APPS2: Storage Memory's Rename Folder (SIM_FILELOG=1: a line) */
int file_rename(char const *from, char const *to)
{
    if(cg_file_fake) return fake(CG_OP_RENAME, from, to, NULL, 0, 0, 0);
    if(sim_cut_in(from)) _exit(0);
    char a[512], b[512];
    if(getenv("SIM_FILELOG")) fprintf(stderr, "FILE RENAME %s %s\n", from, to);
    if(!getenv("SIM_STORE")) return -1;
    if(cut_here(from)) _exit(9);
    snprintf(a, sizeof a, "%s/%s", getenv("SIM_STORE"), from);
    snprintf(b, sizeof b, "%s/%s", getenv("SIM_STORE"), to);
    for(char *p = a; *p; p++) if(*p == '\\') *p = '/';
    for(char *p = b; *p; p++) if(*p == '\\') *p = '/';
    return rename(a, b) ? -1 : 0;
}

int file_read_part(char const *n, int offset, void *b, int size)
{
    if(cg_file_fake) return size ? fake(CG_OP_READ_PART, n, NULL, b, size, offset, 0) : 0;
    FILE *f = store_open(n, "rb");
    if(!f) return -1;
    int got = fseek(f, offset, SEEK_SET) ? -1 : (int)fread(b, 1, size, f);
    fclose(f);
    return got;
}
/* V1APPS2: as lib/files.c's: the file is exactly total bytes (SIM_FILELOG=1: a line per part) */
int file_write_part_exact(char const *n, int offset, void const *d, int size, int total)
{
    if(size < 0 || offset < 0 || total < offset + size) return -102;
    if(cg_file_fake) return fake_exact(CG_OP_WRITE_PART, n, d, size, offset, total);
    if(getenv("SIM_FILELOG")) fprintf(stderr, "FILE PART %s %d %d %d\n", n, offset, size, total);
    if(sim_cut_in(n)) { file_write_part(n, offset, d, size / 2, total); _exit(0); }
    int rc = file_write_part(n, offset, d, size, total);
    if(rc < 0) return rc;
    if(offset + size == total) {
        FILE *f = store_open(n, "r+b");
        if(f) { fflush(f); if(ftruncate(fileno(f), total)) {} fclose(f); }
    }
    return 0;
}
/* V200SNAP: lib/files.c's two for save.c */
int file_create(char const *n)
{
    if(cg_file_fake) return fake(CG_OP_CREATE, n, NULL, NULL, 0, 0, 0);
    int bad = file_fail(10, "write", n, 0);
    if(getenv("SIM_FILELOG")) fprintf(stderr, "FILE CREATE %s\n", n);
    if(bad) return bad;
    cg_clock_os();
    FILE_BUSY(1); FILE_BUSY(-1);
    if(sim_cut()) { file_delete(n); _exit(9); }
    FILE *f = store_open(n, "wb");
    if(f) fclose(f);
    return 0;
}
int file_write_at(char const *n, int offset, void const *d, int size)
{
    if(cg_file_fake) return fake(CG_OP_WRITE_AT, n, NULL, d, size, offset, 0);
    int bad = file_fail(11, "write", n, size);
    if(getenv("SIM_FILELOG")) fprintf(stderr, "FILE WRITE AT %s %d %d\n", n, offset, size);
    if(bad) return bad;
    cg_clock_os();
    FILE_BUSY(1); FILE_BUSY(-1);
    if(clocklog_on()) fprintf(stderr, "FILE WRITE %s at %u\n", n, sim_now);
    cost_write += size;
    bool cut = sim_cut();
    FILE *f = store_open(n, "r+b");
    if(f) {
        fseek(f, offset, SEEK_SET);
        fwrite(d, 1, cut ? size / 2 : size, f);
        fclose(f);
    }
    if(cut) _exit(9);
    return 0;
}
int file_write_part(char const *n, int offset, void const *d, int size, int total)
{
    if(cg_file_fake) return fake(CG_OP_WRITE_PART, n, NULL, d, size, offset, total);
    (void)total;
    cg_clock_os();          /* CLK1: as lib/files.c's os_call */
    FILE_BUSY(1); FILE_BUSY(-1);
    if(clocklog_on()) fprintf(stderr, "FILE WRITE %s at %u\n", n, sim_now);
    if(getenv("SIM_FILELOG")) fprintf(stderr, "FILE WRITE PART %s %d %d\n", n, offset, size);
    { int bad = file_fail(!strcmp(n, ELOG_FILE) ? 1 : 4, "write", n, size); if(bad) return bad; }
    cost_write += size;
    FILE *f = store_open(n, offset ? "r+b" : "wb");
    if(!f) return size;
    bool cut = cut_here(n);
    fseek(f, offset, SEEK_SET);
    fwrite(d, 1, cut ? size / 2 : size, f);
    fclose(f);
    if(cut) _exit(9);
    return size;
}

/* THEME1: SIM_THEMECHECK. Two neighbouring pixels that differ in Casio's colours are
   checked in the theme when they are on the same surface (the page, a bar's rows, a lit
   row; dimmed dots and the grid are not checked, nor the edge between two surfaces):
   - text on its surface (the page's white or light-blue fill with ink, blue, grey or a
     graph colour; a bar's or lit row's black with white or a colour): WCAG contrast at
     least Casio's own or 4.5, whichever is less;
   - anything else (strokes that touch, icons, pictures): when Casio's two colours are
     clearly apart (CIE76 dE >= 20), the theme's must be apart too: dE >= 10 for two
     colours with a meaning (ink, grey, blue, graph colours), 3 inside a picture (an
     icon's two shades may come closer, as long as they still show: a just-noticeable
     difference is about 2.3; Mono's greys bring an orange and a brown of the same
     lightness to 3.2).
   A frame that breaks this gets a line in SIM_THEMELOG: how many pairs, the worst. */
static double th_lin(int v) { double x = v / 255.0; return x <= 0.04045 ? x / 12.92 : pow((x + 0.055) / 1.055, 2.4); }
static void th_rgb(uint16_t c, double *o)
{
    int r = c >> 11, g = (c >> 5) & 63, b = c & 31;
    o[0] = th_lin(r << 3 | r >> 2); o[1] = th_lin(g << 2 | g >> 4); o[2] = th_lin(b << 3 | b >> 2);
}
static double th_lum(uint16_t c) { double v[3]; th_rgb(c, v); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; }
static double th_cr(uint16_t a, uint16_t b)
{
    double x = th_lum(a), y = th_lum(b);
    return x > y ? (x + 0.05) / (y + 0.05) : (y + 0.05) / (x + 0.05);
}
static double th_f(double t) { return t > 0.008856 ? cbrt(t) : 7.787 * t + 16.0 / 116; }
static double th_de(uint16_t a, uint16_t b)
{
    double p[3], q[3], L[2][3];
    th_rgb(a, p); th_rgb(b, q);
    for(int k = 0; k < 2; k++) {
        double *v = k ? q : p;
        double X = th_f((0.4124 * v[0] + 0.3576 * v[1] + 0.1805 * v[2]) / 0.95047);
        double Y = th_f(0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]);
        double Z = th_f((0.0193 * v[0] + 0.1192 * v[1] + 0.9505 * v[2]) / 1.08883);
        L[k][0] = 116 * Y - 16; L[k][1] = 500 * (X - Y); L[k][2] = 200 * (Y - Z);
    }
    return sqrt((L[0][0] - L[1][0]) * (L[0][0] - L[1][0]) + (L[0][1] - L[1][1]) * (L[0][1] - L[1][1])
                + (L[0][2] - L[1][2]) * (L[0][2] - L[1][2]));
}
static bool th_role(uint16_t c)
{
    static uint16_t const r[] = { 0xffff, 0x0000, 0x001f, 0xf800, 0x07e0, 0xf81f, 0x07ff, 0xffe0, 0x8410, 0x7412, 0x967f };
    for(unsigned i = 0; i < sizeof r / sizeof r[0]; i++) if(r[i] == c) return true;
    return false;
}
/* 0 the page, 1 a lit row, 2 a bar's rows, 3 dimmed, 4 the grid, 5 the active tab (THEME2), 6 a black page (V103THEME) */
static int th_class(uint16_t raw, int x, int y)
{
    if(raw == TH_T_DIM || raw == TH_T_DIM2) return 3;       /* V200DIM: behind a popup */
    if(raw == TH_T_SHADOW || raw == TH_T_EDGE) return 7;    /* ... its shadow and outline: on no surface */
    if(raw == TH_T_GRID) return 4;
    if(raw == TH_T_SEL || raw == TH_T_SEL_INK) return 1;
    if(raw == TH_T_BLK || raw == TH_T_BLK_INK) return 6;     /* V103THEME: a black page */
    if(theme_bar_row(y) && theme_popup_at(x, y)) return 0;    /* V103THEME: a popup's panel over a bar is on the page */
    if(theme_tab_at(x, y)) return 5;
    return theme_bar_row(y) ? 2 : 0;
}
/* V103THEME: a grey of a lit box's blended edge (theme.c TH_ON_EDGE: up to 3 columns from a lit pixel):
   between two surfaces, not text */
static bool th_edge(uint16_t const *raw, int x, int y)
{
    uint16_t c = raw[DWIDTH * y + x];
    if(c == 0x0000 || c == 0xffff || c == TH_T_SEL || c == TH_T_SEL_INK || c == TH_T_BLK || c == TH_T_BLK_INK) return false;
    for(int d = -3; d <= 3; d++) {
        int X = x + d;
        if(d && X >= 0 && X < DWIDTH && (raw[DWIDTH * y + X] == TH_T_SEL || raw[DWIDTH * y + X] == TH_T_SEL_INK)) return true;
    }
    return false;
}
static bool th_surface(uint16_t c, int cls) { return cls == 5 ? c == 0xffff : cls ? c == 0x0000 : (c == 0xffff || c == 0x967f); }
static void theme_check(uint16_t const *raw, uint16_t const *shown)
{
    char const *log = getenv("SIM_THEMELOG");
    long bad = 0;
    double worst = 99;
    uint16_t wa = 0, wb = 0, wA = 0, wB = 0;
    int wx = 0, wy = 0, wt = 0;
    for(int y = FR_Y; y < FR_Y + FR_H; y++)
        for(int x = FR_X; x < FR_X + FR_W; x++)
            for(int d = 0; d < 2; d++) {
                int X = x + (d == 0), Y = y + (d == 1);
                if(X >= FR_X + FR_W || Y >= FR_Y + FR_H) continue;
                uint16_t ra = raw[DWIDTH * y + x], rb = raw[DWIDTH * Y + X];
                uint16_t a = theme_untag(ra), b = theme_untag(rb);
                if(a == b) continue;
                int ca = th_class(ra, x, y), cb = th_class(rb, X, Y);
                if(ca != cb || ca >= 3) continue;
                if(theme_raw_at(x, y) || theme_raw_at(X, Y)) continue;     /* THEME2: a preview card: another theme's colours */
                if(th_edge(raw, x, y) || th_edge(raw, X, Y)) continue;     /* V103THEME: a lit box's blended edge */
                uint16_t A = shown[DWIDTH * y + x], B = shown[DWIDTH * Y + X];
                bool sa = th_surface(a, ca), sb = th_surface(b, cb);
                if(sa && sb) continue;
                double got, need;
                int text = 0;
                if((sa || sb) && th_role(sa ? b : a)) {
                    double cl = th_cr(a, b);
                    need = cl < 4.5 ? cl : 4.5;
                    got = th_cr(A, B);
                    text = 1;
                }
                else {
                    if(th_de(a, b) < 20) continue;
                    need = th_role(a) && th_role(b) ? 10 : 3;    /* two meanings / a picture's shades */
                    got = th_de(A, B);
                }
                if(got + 1e-9 >= need) continue;
                bad++;
                if(got / need < worst) { worst = got / need; wa = a; wb = b; wA = A; wB = B; wx = x - FR_X; wy = y - FR_Y; wt = text; }
            }
    if(!bad || !log) return;
    FILE *f = fopen(log, "a");
    if(!f) return;
    if(wt) fprintf(f, "%s pairs=%ld worst text %04x/%04x -> %04x/%04x contrast %.2f -> %.2f at %d,%d |", theme_pal(theme_cur)->name,
                   bad, wa, wb, wA, wB, th_cr(wa, wb), th_cr(wA, wB), wx, wy);
    else fprintf(f, "%s pairs=%ld worst edge %04x/%04x -> %04x/%04x dE %.1f -> %.1f at %d,%d |", theme_pal(theme_cur)->name,
                 bad, wa, wb, wA, wB, th_de(wa, wb), th_de(wA, wB), wx, wy);
    fprintf(f, " %s", getenv("SIM_APP") ? getenv("SIM_APP") : "");
    for(int i = 1; i < sim_argc; i++) fprintf(f, " %s", sim_argv[i]);
    fprintf(f, "\n");
    fclose(f);
}

static void sim_work_log(void);
static void dump(void)
{
    if(caret_restore) caret_restore();
    page_log();
    sim_work_log();
    settings_flush();       /* V101FIX: what a pause, the off or leaving would write (settings.c) */
    /* SIM_HASHLOG=<file>: a line per run, the keys and a number made from the
       frame (tests/costtest.py --suites compares two runs of every suite) */
    if(getenv("SIM_HASHLOG")) {
        FILE *f = fopen(getenv("SIM_HASHLOG"), "a");
        uint32_t h = 2166136261u;
        for(int i = 0; i < DWIDTH * DHEIGHT; i++) h = (h ^ gint_vram[i]) * 16777619u;
        if(f) {
            char line[8192];
            int n = snprintf(line, sizeof line, "%s|%s|%s|%s", getenv("SIM_APP") ? getenv("SIM_APP") : "",
                getenv("SIM_FULL") ? "F" : "", getenv("SIM_VANILLA") ? "V" : "", getenv("SIM_STORE") ? "S" : "");
            for(int i = 1; i < sim_argc && n < 8000; i++) n += snprintf(line + n, sizeof line - n, " %s", sim_argv[i]);
            fprintf(f, "%s %08x\n", line, h);
            fclose(f);
        }
    }
    bool panel = getenv("SIM_PANEL") || getenv("SIM_FULL");
    int w = panel ? DWIDTH : OS_W, h = panel ? DHEIGHT : OS_H, x0 = panel ? 0 : OS_X, y0 = panel ? 0 : OS_Y;
    /* THEME1: the display gets the palette's colours (theme.c, as the calculator's
       dupdate); SIM_THEMECHECK=1: the frame is written in Casio's colours (tags
       undone), so a suite run in a theme still compares with the real OS, and
       the themed frame is checked (theme_check) */
    static uint16_t shown[DWIDTH * DHEIGHT];
    uint16_t const *fb = gint_vram;
    if(theme_cur) {
        theme_frame();
        for(int y = 0; y < DHEIGHT; y++) theme_row(shown + DWIDTH * y, gint_vram + DWIDTH * y, 0, DWIDTH, y);
        if(getenv("SIM_THEMECHECK")) {
            /* FEMBOY: the extras over the frame (hearts, the cursor's heart) are not the
               screen's colours and are checked by tests/femboytest.py (they cover only
               empty page or bar): the frame is checked without them */
            if(theme_pal(theme_cur)->extras && !theme_fb_plain) {
                theme_fb_plain = true;
                for(int y = 0; y < DHEIGHT; y++) theme_row(shown + DWIDTH * y, gint_vram + DWIDTH * y, 0, DWIDTH, y);
                theme_fb_plain = false;
            }
            theme_check(gint_vram, shown);
            theme_blue_untag();         /* V103THEME2 */
            for(int i = 0; i < DWIDTH * DHEIGHT; i++) gint_vram[i] = theme_untag_at(i);
        }
        else fb = shown;
    }
    printf("P6\n%d %d\n255\n", w, h);
    for(int y = 0; y < h; y++)
        for(int x = 0; x < w; x++) {
            uint16_t c = fb[(y0 + y) * DWIDTH + x0 + x];
            putchar((c >> 11) << 3); putchar(((c >> 5) & 63) << 2); putchar((c & 31) << 3);
        }
    exit(0);
}

static struct { char const *name; int code; } const names[] = {
    {"ON",K_ON},{"HOME",K_HOME},{"PREVTAB",K_PREVTAB},{"UP",K_UP},{"NEXTTAB",K_NEXTTAB},{"PGUP",K_PGUP},
    {"SETTINGS",K_SETTINGS},{"BACK",K_BACK},{"LEFT",K_LEFT},{"OK",K_OK},{"RIGHT",K_RIGHT},{"PGDOWN",K_PGDOWN},
    {"SHIFT",K_SHIFT},{"ALPHA",K_ALPHA},{"VARIABLE",K_VARIABLE},{"DOWN",K_DOWN},{"CATALOG",K_CATALOG},{"TOOLS",K_TOOLS},
    {"XTT",K_XTT},{"FRAC",K_FRAC},{"SQRT",K_SQRT},{"POW",K_POW},{"SQUARE",K_SQUARE},{"EXP",K_EXP},
    {"COMMA",K_COMMA},{"SIN",K_SIN},{"COS",K_COS},{"TAN",K_TAN},{"LPAR",K_LPAR},{"RPAR",K_RPAR},
    {"7",K_7},{"8",K_8},{"9",K_9},{"DEL",K_DEL},{"4",K_4},{"5",K_5},{"6",K_6},{"MUL",K_MUL},{"DIV",K_DIV},
    {"1",K_1},{"2",K_2},{"3",K_3},{"PLUS",K_PLUS},{"MINUS",K_MINUS},
    {"0",K_0},{"DOT",K_DOT},{"EXP10",K_EXP10},{"FORMAT",K_FORMAT},{"EXE",K_EXE},{"AC",K_AC},
};
/* HOME badge keys, in HOME order: 1-9, then the keys under A-L */
static char const *const badge[APP_COUNT] = {
    "1","2","3","4","5","6","7","8","9","XTT","FRAC","SQRT","POW","SQUARE","EXP","COMMA","SIN","COS","TAN","LPAR","RPAR",
};

extern int os_idle_next(void) __attribute__((weak));
extern void os_idle_step(void) __attribute__((weak));
static long long ins_now(void)
{
    long long v = 0;
    if(cost_fd >= 0 && read(cost_fd, &v, sizeof v) != sizeof v) v = 0;
    return v;
}
static void pause_start(long ms)
{
    pause_left = pause_ms = ms;
    pz_wakes = pz_frames = pz_rects = pz_rectpx = 0;
    pz_ins0 = ins_now();
}
static void pause_end(void)
{
    if(pauselog) fprintf(stderr, "PAUSE %ld wakes %ld frames %ld rects %ld rectpx %ld instr %lld\n",
        pause_ms, pz_wakes, pz_frames, pz_rects, pz_rectpx, ins_now() - pz_ins0);
    pause_ms = pause_left = 0;
}
/* ms of the pause pass, with the idle steps due on the way */
static void sim_pass(long ms)
{
    pause_left -= ms;
    for(int guard = 0; ms > 0 && guard < 1000; guard++) {
        int n = os_idle_next ? os_idle_next() : -1;
        if(n < 0 || n > ms) break;
        sim_now += n; ms -= n;
        sim_slept += n;     /* BATLOG1: the key wait sleeps */
        cg_clock_wait();    /* CLK1: the key wait's cg_idle, as the time passes */
        os_idle_step();
    }
    sim_now += ms;
    sim_slept += ms;
    cg_clock_wait();
}
/* EZ2: a key held down, written "NAME:ms" (RIGHT:1500 is RIGHT held 1.5 s): the press,
   then, for the cursor keys only (lib/keys.c's key_repeats), a repeat at
   KEY_REPEAT_FIRST_MS and every KEY_REPEAT_NEXT_MS after while it is held, the clock
   (cg_ms) moving with them; key_held_ms() says how long it has been held at each
   repeat. When it is let go, the next key_wait_timeout(ms) times out once (nothing
   is pressed), as on the calculator, then the script goes on. "RIGHT:1500+" at the end of a
   script: still held there, the picture is the last repeat's. */
static int hold_code = -1;
static bool hold_on;            /* "RIGHT:600+": still held when the script ends (the last quick frame is the picture) */
static uint32_t hold_t0, hold_end, hold_next;
int key_held_ms(void) { return held_ms; }
bool key_del_repeats;            /* KEYS1: as lib/keys.c (set by keywait.c: CG100+'s extras on) */
bool key_accel;                  /* V110DAILY: as lib/keys.c */
static bool sim_repeats(int k) { return k == K_UP || k == K_DOWN || k == K_LEFT || k == K_RIGHT || (k == K_DEL && key_del_repeats); }
/* V200HOLD: as lib/keys.c: hold_ask: this key's next repeat was asked for (at hold_due) */
static enum { HOLD_NOT, HOLD_STEP, HOLD_TYPE } hold_ask;
static uint32_t hold_due, hold_type_due;
bool key_type_repeats;           /* V200CATBACK: as lib/keys.c */
void key_hold_on(void)
{
    if(!key_accel || hold_code < 0 || hold_ask || sim_repeats(hold_code)) return;
    hold_next = hold_due;
    hold_ask = HOLD_STEP;
}
void key_type_on(int code)
{
    if(!key_type_repeats || hold_code != code || hold_ask || sim_repeats(code)) return;
    hold_next = hold_type_due;
    hold_ask = HOLD_TYPE;
}
void key_type_off(void) { if(hold_ask == HOLD_TYPE) hold_ask = HOLD_NOT; }
static bool hold_repeats(void) { return (sim_repeats(hold_code) || hold_ask) && hold_next <= hold_end; }
/* V200GLIDE */
int key_repeat_left(void)
{
    if(hold_code < 0 || !(sim_repeats(hold_code) || hold_ask) || (sim_now >= hold_end && !hold_on)) return -1;
    return hold_next > sim_now ? (int)(hold_next - sim_now) : 0;
}
void anim_until(char const *what, int dx, int dy, uint32_t t)
{
    bool held = key_repeat_left() >= 0;
    anim_steps++;
    anim_show();
    sim_put_time();
    if(getenv("SIM_ANIMLOG")) fprintf(stderr, "ANIM %s %d %d %u %d\n", what, dx, dy, cg_ms(), anim_sent);
    anim_sent = 0;
    anim_shot();
    while((int32_t)(t - sim_now) > 0 && !key_fresh_down() && !(held && key_repeat_left() < 0)) sim_now++;
}
/* V200CARET: the glide, in the key wait: steps until it is there, a key goes down or a held one repeats */
static void sim_caret(void)
{
    if(!caret_next) return;
    while(caret_next() >= 0 && !key_fresh_down()) {
        uint32_t st = env_ms("SIM_CARETMS") ? env_ms("SIM_CARETMS") : 16;
        if(hold_code >= 0) {
            uint32_t due = hold_repeats() ? hold_next : hold_end;
            if(sim_now + st >= due) { if(sim_now < due) sim_now = due; if(hold_repeats()) return; }
        }
        sim_now += st;
        caret_step();
    }
}
static bool sim_soft(void) { return caret_blink_style && m2_blink.text && caret_blink_style() != BLINK_CASIO; }
/* ARR1: the key "BLINK" is the cursor's blink timer firing (its off phase) instead of a key */
int key_wait_timeout(int ms)
{
    if(&st_on && st_on) return st_key(ms);      /* V200SELFTEST */
    if(hold_code >= 0) {
        /* held: the next repeat if it comes within ms, else nothing; let go: one time-out */
        bool more = hold_repeats();
        uint32_t due = more ? hold_next : hold_end;
        if(due > sim_now + (uint32_t)(ms > 0 ? ms : 0)) { sim_now += ms > 0 ? ms : 0; return -1; }
        if(!more && hold_on && ki >= nkeys) dump();
        if(!more) {
            sim_now = hold_end;
            hold_code = -1;
            held_ms = 0;
            if(textlog) fprintf(stderr, "KEY (let go)\n");
            return -1;
        }
    }
    if(!pause_left && ki < nkeys && !strcmp(keys[ki], "BLINK")) { ki++; return -1; }
    sim_caret();
    if(!pause_left && ki < nkeys && !strncmp(keys[ki], "PAUSE=", 6)) {
        if(textlog) fprintf(stderr, "KEY %s\n", keys[ki]);
        pause_start(atol(keys[ki++] + 6));
    }
    if(pause_left > 0 && ms > 0) {
        /* V200CARET: the Cursor page's line blinks too (keywait.c) */
        for(int gone = 0; caret_blink_style && caret_demo && pause_left >= ms - gone && m2_blink_live(); ) {
            int left = sim_soft() ? caret_blink_left(gone) : 500 - gone % 500;
            if(gone + left >= ms) { ms -= gone; break; }
            sim_pass(left);
            gone += left;
            if(sim_soft()) caret_blink(gone); else m2_blink_set(gone / 500 & 1);
        }
        if(pause_left >= ms) {
            sim_pass(ms);
            pz_wakes++;
            if(!pause_left) pause_end();
            return -1;
        }
        sim_pass(pause_left);
        pause_end();
    }
    return key_wait();
}
int os_key_wait_watch(int ms) { return key_wait_timeout(ms); }     /* V200POWER: nothing is dimmed here */
/* A key written "!KEY" is one pressed while the program is still working on
   the key before it (gt_clear.c asks while it plots): -1 if the next is not */
static int sim_next_early(void) { return ki < nkeys && keys[ki][0] == '!'; }
int sim_key_poll(void)
{
    if(ki >= nkeys || keys[ki][0] != '!') return -1;
    return key_wait();
}
/* V101PROBSIM2: time an app spends on its own, keys not read (Prob Sim's animations and runs): the
   clock moves on. A PAUSE= next in the keys (or one under way) is used up by it, and when the pause ends
   here with no keys left, the frame on screen is the picture: "NEXTTAB PAUSE=500" is the screen 500 ms
   after the key. With no pause the time passes at once and no key is taken. */
void sim_wait_ms(int ms)
{
    if(ms <= 0) return;
    if(!pause_left && ki < nkeys && !strncmp(keys[ki], "PAUSE=", 6)) {
        if(textlog) fprintf(stderr, "KEY %s\n", keys[ki]);
        pause_start(atol(keys[ki++] + 6));
    }
    if(pause_left > 0) {
        long step = ms < pause_left ? ms : pause_left;
        sim_pass(step);
        ms -= (int)step;
        if(!pause_left) {
            pause_end();
            if(ki >= nkeys) dump();
        }
    }
    if(ms > 0) sim_now += ms;
}
/* V101PROBSIM2: a mark in the keys written NAME=v ("TRIAL=49": the screen once trial 49 is drawn): true
   (and taken) when it is next; the picture when it was the last key */
bool sim_at(char const *name, long v)
{
    int n = strlen(name);
    if(ki >= nkeys || strncmp(keys[ki], name, n) || keys[ki][n] != '=' || atol(keys[ki] + n + 1) != v) return false;
    if(textlog) fprintf(stderr, "KEY %s\n", keys[ki]);
    ki++;
    if(ki >= nkeys) dump();
    return true;
}
/* V101PROBSIM2: whether the keys can see what is drawn while an app works on its own (a PAUSE= or a
   mark next, or a pause under way): if not, Prob Sim draws only the end of a run */
bool sim_watching(void)
{
    if(pause_left > 0) return true;
    if(ki >= nkeys) return false;
    return !strncmp(keys[ki], "PAUSE=", 6) || !strncmp(keys[ki], "TRIAL=", 6);
}
/* INP1: every key goes through keywait.c's os_key_filter (SHIFT then AC = OFF), as on
   the calculator. Weak: the harnesses build without keywait.c. */
extern int os_key_filter(int k) __attribute__((weak));
extern int os_cur_app __attribute__((weak));
extern int os_last_app __attribute__((weak));
extern int os_resume_app(void) __attribute__((weak));
extern void home_select(int app) __attribute__((weak));
extern void os_power_on_black(void) __attribute__((weak));
static int sim_key(void);
extern void os_wait_begin(void) __attribute__((weak));
extern int os_home_forced(void) __attribute__((weak));
extern int os_key_handed(void) __attribute__((weak));
extern int work_back(void) __attribute__((weak));
extern void home_opened(int app) __attribute__((weak));     /* V110DAILY (home.c: the harnesses build without it) */
#define sim_home_opened home_opened
extern void os_home_clear(void) __attribute__((weak));
int key_wait(void)
{
    if(&st_on && st_on) return st_key(-1);      /* V200SELFTEST */
    if(os_home_forced) { int h = os_home_forced(); if(h < 0 && work_back) h = work_back(); if(h >= 0) return h; }     /* V110DAILY: HOME from anywhere (keywait.c) */
    if(os_wait_begin) os_wait_begin();      /* KEYS1: a capture asked for (keywait.c) */
    sim_caret();
    int gone = 0;
    while(1) {
        /* V200CARET: ... or fades, as set */
        while(pause_left > 0 && m2_blink_live() && sim_soft()) {
            long left = caret_blink_left(gone), step = pause_left < left ? pause_left : left;
            sim_pass(step);
            pz_wakes++;
            gone += (int)step;
            if(step == left) caret_blink(gone);
            if(!pause_left) pause_end();
        }
        /* INP2: time passing blinks a cursor as keywait.c's os_key_wait does */
        while(pause_left > 0 && m2_blink_live()) {
            long step = pause_left < 500 ? pause_left : 500;
            sim_pass(step);
            pz_wakes++;
            if(step == 500) m2_blink_set(!m2_blink.off);
            if(!pause_left) pause_end();
        }
        if(pause_left > 0) { sim_pass(pause_left); pause_end(); }
        cg_clock_wait();    /* CLK1: waiting for the key (lib/sys.c's cg_idle) */
        int k = os_key_handed ? os_key_handed() : -1;      /* V110DAILY: the key after a held SHIFT (keywait.c) */
        if(k < 0) k = sim_key();
        if(k == SIM_PAUSE) { pause_start(pause_tok); continue; }
        if(!os_key_filter) return k;
        if((k = os_key_filter(k)) == -3) { if(os_wait_begin) os_wait_begin(); continue; }     /* V110DAILY: used up there */
        return k;
    }
}
/* BAT2: the battery (batt.c). SIM_BATT=3 (or 2, 1, 17, 18): the OS's state at
   every reading; SIM_BATT=3,2,17: one per reading (at start, then every 10 s in
   the key waits, after ON), the last one kept. Unset: no battery (no readings,
   the pictures' full icon, as before). SIM_BATT_TYPE: System > Battery Settings'
   byte (0 not set, 1 Alkaline, 2 Ni-MH); SIM_BATT_EXT=1: on external power. */
static char const *batt_next_val;
bool os_batt_known(void) { return getenv("SIM_BATT") && *getenv("SIM_BATT"); }
int os_batt_read(void)
{
    static int last;
    if(!batt_next_val) batt_next_val = getenv("SIM_BATT");
    if(batt_next_val && *batt_next_val) {
        last = atoi(batt_next_val);
        char const *c = strchr(batt_next_val, ',');
        if(c) batt_next_val = c + 1;
        else batt_next_val = "";
    }
    if(pauselog) fprintf(stderr, "BATT %d at %u\n", last, sim_now);
    return last;
}
static int sim_batt_type = -2;
int os_batt_type(void)
{
    if(sim_batt_type == -2) sim_batt_type = getenv("SIM_BATT_TYPE") ? atoi(getenv("SIM_BATT_TYPE")) : 0;
    return sim_batt_type;
}
bool os_batt_set_type(int t)
{
    sim_batt_type = t == 1 || t == 2 ? t : 0;
    if(textlog) fprintf(stderr, "BATTERY TYPE %d\n", sim_batt_type);
    return true;
}
bool os_batt_external(void) { return getenv("SIM_BATT_EXT") && atoi(getenv("SIM_BATT_EXT")) == 1; }
/* BATLOG1: the battery log (batlog.c). SIM_BATT_ADC=470,468,...: the raw reading at
   each log entry, one per entry, the last one kept (unset: not read). SIM_RTC: the
   calculator's clock at start, seconds since 1 Jan 2000 (default 9 Dec 2026 08:00);
   it moves with the simulator's clock, through PAUSE= while off too. SIM_USB=1: the
   cable link is open. SIM_LIGHT: the backlight level (default CG100+'s setting, or 29:
   the OS's level 3). The time slept is the PAUSE= time (and the warning's hold).
   SIM_BATLOGLOG=1: a line per entry on stderr; SIM_BATLOGOUT=<file>: at the end, the
   packed log, as the cable's "batlog" message sends it. */
static char const *adc_next;
int os_batlog_adc(void)
{
    static int last = -1;
    if(!adc_next) adc_next = getenv("SIM_BATT_ADC");
    if(adc_next && *adc_next) {
        last = atoi(adc_next);
        char const *c = strchr(adc_next, ',');
        adc_next = c ? c + 1 : "";
    }
    return last;
}
uint32_t os_rtc_s(void)
{
    uint32_t base = getenv("SIM_RTC") ? (uint32_t)strtoul(getenv("SIM_RTC"), NULL, 10) : 850118400u;
    return base + sim_now / 1000;
}
bool os_usb_on(void) { return getenv("SIM_USB") && atoi(getenv("SIM_USB")) == 1; }
uint32_t os_slept_ms(void) { return sim_slept; }
int os_light(void) { return getenv("SIM_LIGHT") ? atoi(getenv("SIM_LIGHT")) : os_backlight > 0 ? os_backlight : 29; }
#include "batlog.h"
void sim_batlog(batlog_t const *e)
{
    static int on = -1;
    if(on < 0) on = getenv("SIM_BATLOGLOG") != NULL;
    if(on) fprintf(stderr, "BATLOG %d t %u adc %u awake %u asleep %u x %u light %u flags %u level %u at %u\n",
        e->kind, e->t, e->adc, e->awake_s, e->asleep_s, e->x, e->light, e->flags, e->level, sim_now);
}
static void batlog_out(void)
{
    extern int batlog_pack(uint8_t *out, int max) __attribute__((weak));
    char const *p = getenv("SIM_BATLOGOUT");
    if(!p || !batlog_pack) return;
    static uint8_t b[BATLOG_MAX];
    int n = batlog_pack(b, sizeof b);
    FILE *f = fopen(p, "wb");
    if(f) { if(n > 0) fwrite(b, 1, n, f); fclose(f); }
}
/* the warning's 3 s: the clock moves, no key is taken */
void os_batt_hold(int ms)
{
    if(textlog) fprintf(stderr, "HOLD %d\n", ms);
    if(pauselog) fprintf(stderr, "HOLD %d at %u\n", ms, sim_now);
    if(getenv("SIM_HOLDSHOT")) { dump(); exit(0); }     /* the picture held (the warning) */
    sim_now += ms;
    sim_slept += ms;            /* BATLOG1: (cg_sleep_ms on the calculator) */
}

/* Off (keywait.c's os_power_off has saved and kept the picture). PWR1: on the
   calculator this is the OS's PowerOff (lib/power.c), which the simulator cannot
   run; here the panel goes dark as it does then (and as the old off did), the keys
   until ON are ignored, as on the OS; a script that ends here shows the dark screen */
extern bool os_off_quiet(void) __attribute__((weak));
extern bool os_power_off_message(void) __attribute__((weak));
extern void (*os_hw_wake)(void) __attribute__((weak));

/* BOOT2: what the panel shows, frame by frame, from the off to the screen
   after ON. SIM_FRAMELOG=1: a line per frame on stderr,
     FRAME <n> <what> black <px> white <px> other <px>
   (what: off-still, off-crt, off-black: boot.c's power-off, BOOT3; off-black
   also the black at once with it off; os-message, os-off, os-wake,
   os-putdisp: the OS's PowerOff as modelled below; cg-wake: CG100+ the moment
   it returns; cg-start: the black at a power-on start), and
   SIM_FRAMEDIR=<dir>: each frame as <dir>/<n>-<what>.ppm (396 x 224). */
void sim_frame(char const *what, uint16_t const *fb)
{
    static int n;
    if(!getenv("SIM_FRAMELOG") && !getenv("SIM_FRAMEDIR")) return;
    long black = 0, white = 0, other = 0;
    for(int i = 0; i < DWIDTH * DHEIGHT; i++) {
        if(fb[i] == 0x0000) black++;
        else if(fb[i] == 0xffff) white++;
        else other++;
    }
    if(getenv("SIM_FRAMELOG"))
        fprintf(stderr, "FRAME %d %s black %ld white %ld other %ld\n", n, what, black, white, other);
    char const *dir = getenv("SIM_FRAMEDIR");
    if(dir) {
        char path[512];
        snprintf(path, sizeof path, "%s/%03d-%s.ppm", dir, n, what);
        FILE *f = fopen(path, "wb");
        if(f) {
            fprintf(f, "P6\n%d %d\n255\n", DWIDTH, DHEIGHT);
            for(int i = 0; i < DWIDTH * DHEIGHT; i++) {
                uint16_t c = fb[i];
                fputc((c >> 11) << 3, f); fputc(((c >> 5) & 63) << 2, f); fputc((c & 31) << 3, f);
            }
            fclose(f);
        }
    }
    n++;
}
/* ... the screen as the panel shows it (the theme's colours) */
void sim_frame_shown(char const *what)
{
    static uint16_t shown[DWIDTH * DHEIGHT];
    if(!getenv("SIM_FRAMELOG") && !getenv("SIM_FRAMEDIR")) return;
    if(theme_cur) {
        theme_frame();
        for(int y = 0; y < DHEIGHT; y++) theme_row(shown + DWIDTH * y, gint_vram + DWIDTH * y, 0, DWIDTH, y);
        sim_frame(what, shown);
    }
    else sim_frame(what, gint_vram);
}
/* BOOT2: a key written "!KEY" next in the script: pressed while the power-off plays */
/* V200SNAP: "!ON" next: pressed while SHIFT AC's off plays (taken here: the screen after does not get it) */
bool sim_off_key_on(void)
{
    if(ki >= nkeys || strcmp(keys[ki], "!ON")) return false;
    ki++;
    return true;
}
bool sim_off_key_next(void)
{
    for(int i = ki; i < nkeys; i++) {
        if(!strncmp(keys[i], "wait=", 5)) continue;
        return keys[i][0] == '!';
    }
    return false;
}

/* Off (keywait.c's os_power_off has saved and kept the picture). PWR1: on the
   calculator this is the OS's PowerOff (lib/power.c), which the simulator cannot
   run; here the panel goes dark as it does then (and as the old off did), the keys
   until ON are ignored, as on the OS; a script that ends here shows the dark screen.
   BOOT2: the frames the OS's PowerOff puts on the panel, as read from its code
   (OS 02.20; REPORT-boot2.md), go to SIM_FRAMELOG:
   - r4 = 1 only: its off message (0x8030753E): its screen cleared to white
     (Bdisp_AllClr_VRAM) and a picture, put on the panel, for about a second;
   - the panel off (duty 0, Display OFF, Sleep In) until ON;
   - on ON (0x80307420): LCD init with 1 (0x80073FB0): the whole panel black,
     then 6..389 x 0..215 white (0x8007BA80(-1, 3)), the frame, Display ON;
     the backlight at its level;
   - r4 = 0 only: Bdisp_PutDisp_DD (0x8007B4DE) at the end: its screen, which
     lib/power.c filled from gint_vram's middle 384 x 216.
   Then it returns: os_hw_wake (lib's cg_power_wake). */
extern bool sim_power_black __attribute__((weak));  /* keywait.c: lib/power.c's cg_power_black */
void os_hw_off(void)
{
    static uint16_t pic[DWIDTH * DHEIGHT], osv[384 * 216];
    for(int y = 0; y < 216; y++)        /* lib/power.c: the OS's screen from ours */
        memcpy(osv + 384 * y, gint_vram + DWIDTH * (y + (DHEIGHT - 216) / 2) + (DWIDTH - 384) / 2, 384 * 2);
    if(&sim_power_black && sim_power_black) memset(osv, 0, sizeof osv);
    bool quiet = os_off_quiet && os_off_quiet();     /* BAT2: dead batteries (PowerOff(0)) */
    bool message = os_power_off_message ? os_power_off_message() : !quiet;
    if(getenv("SIM_FRAMELOG")) {
        long lit = 0;
        for(int i = 0; i < 384 * 216; i++) lit += osv[i] != 0;
        fprintf(stderr, "OS PowerOff(%d): its screen %ld of %d pixels not black\n", message, lit, 384 * 216);
    }
    if(message) {
        for(int i = 0; i < DWIDTH * DHEIGHT; i++) pic[i] = 0;
        for(int y = 0; y < 216; y++) for(int x = 6; x < 390; x++) pic[y * DWIDTH + x] = 0xffff;
        sim_frame("os-message", pic);
    }
    cg_clock_os();          /* CLK1: as lib/power.c, before the OS's power-off */
    if(clocklog_on()) fprintf(stderr, "POWER OFF at %u\n", sim_now);
    static uint16_t ours[DWIDTH * DHEIGHT];     /* (the OS never touches gint's VRAM) */
    memcpy(ours, gint_vram, sizeof ours);
    dclear(0x0000);
    dupdate();
    sim_frame("os-off", gint_vram);
    if(textlog) fprintf(stderr, "POWER OFF%s\n", quiet ? " (batteries)" : "");
    if(pauselog) fprintf(stderr, "POWER OFF%s at %u\n", quiet ? " (batteries)" : "", sim_now);
    while(1) {
        int k = sim_key();
        if(k == SIM_PAUSE) { sim_now += pause_tok; continue; }      /* time passes while off */
        if(k == K_ON) break;
    }
    memcpy(gint_vram, ours, sizeof ours);
    for(int i = 0; i < DWIDTH * DHEIGHT; i++) pic[i] = 0;
    for(int y = 0; y < 216; y++) for(int x = 6; x < 390; x++) pic[y * DWIDTH + x] = 0xffff;
    sim_frame("os-wake", pic);
    if(!message) {
        for(int y = 0; y < 216; y++) memcpy(pic + y * DWIDTH + 6, osv + 384 * y, 384 * 2);
        sim_frame("os-putdisp", pic);
    }
    if(&os_hw_wake && os_hw_wake) os_hw_wake();
    if(textlog) fprintf(stderr, "POWER ON\n");
    if(pauselog) fprintf(stderr, "POWER ON at %u\n", sim_now);
}
/* KEYS1 (keywait.c's os_capture_hold): a key next in the script (not a
   pause) ends the capture's box and stays there for the screen after.
   SIM_POWERON=1: the loader started CG100+ at power-on. */
bool sim_boot_key_next(void)
{
    for(int i = ki; i < nkeys; i++) {
        if(!strncmp(keys[i], "wait=", 5)) continue;
        return strncmp(keys[i], "PAUSE=", 6) && strcmp(keys[i], "IDLE") && strcmp(keys[i], "BLINK");
    }
    return false;
}
/* BOOT3: instructions so far (this PC's, user mode), for boot.c's SIM_PANELCOST */
long long sim_instructions(void)
{
    static int fd = -2;
    if(fd == -2) {
        struct perf_event_attr a;
        memset(&a, 0, sizeof a);
        a.type = PERF_TYPE_HARDWARE; a.size = sizeof a; a.config = PERF_COUNT_HW_INSTRUCTIONS;
        a.exclude_kernel = 1; a.exclude_hv = 1;
        fd = perf_open(&a);
    }
    long long v = 0;
    if(fd < 0 || read(fd, &v, sizeof v) != sizeof v) v = 0;
    return v;
}
/* V200STOP: SIM_STOPAT=N[:W[:off]]: AC at the N-th look of the W-th work (0 or none given: every one; "off": SHIFT AC);
   SIM_LOOKUS=US: a look takes that long (the clock stands still otherwise); SIM_WORKLOG=1: "WORKON n" as a work begins and "WORK n looks" once the next one does or the run ends */
static long work_n, work_looks;
static bool work_log(void) { static int on = -1; if(on < 0) on = getenv("SIM_WORKLOG") != NULL; return on; }     /* (asked once: SIM_COST counts it) */
static void sim_work_log(void) { if(work_n && work_log()) fprintf(stderr, "WORK %ld %ld\n", work_n, work_looks); }
bool sim_work_looks;            /* (else busy.c does not ask at every look: costtest.py counts what the calculator does) */
void sim_work_begin(void)
{
    sim_work_log();
    work_n++;
    work_looks = 0;
    static int looks = -1;
    if(looks < 0) looks = getenv("SIM_STOPAT") || getenv("SIM_LOOKUS") || work_log();
    sim_work_looks = looks;
    if(work_log()) fprintf(stderr, "WORKON %ld\n", work_n);
}
void sim_work_look(void)
{
    static long us;
    char const *s = getenv("SIM_STOPAT"), *t = getenv("SIM_LOOKUS");
    work_looks++;
    if(t && (us += atol(t)) >= 1000) { sim_now += us / 1000; us %= 1000; }
    if(!s) return;
    long at = atol(s), w = 0;
    char const *c = strchr(s, ':');
    if(c) w = atol(c + 1);
    if(work_looks == at && (!w || w == work_n)) work_halt = strstr(s, "off") ? WORK_OFF : WORK_BREAK;
}
/* V110PYTHON: the next key while a Python script runs (src/py_run.c): as the keyboard gives it, no filter; none
   left: the picture */
int sim_key_running(void)
{
    if(ki >= nkeys) dump();
    return sim_key();
}
bool cg_power_on_start(void) { return getenv("SIM_POWERON") && atoi(getenv("SIM_POWERON")) == 1; }
static int sim_key(void)
{
    cost_report();
    page_log();
    if(hold_code >= 0) {
        if(hold_repeats()) {
            if(sim_now > hold_next) { if(getenv("SIM_ANIMLOG")) fprintf(stderr, "LATE %u\n", sim_now - hold_next); }
            else sim_now = hold_next;
            held_ms = (int)(hold_next - hold_t0);
            hold_next += hold_ask == HOLD_TYPE ? KEY_REPEAT_NEXT_MS : hold_ask ? KEY_HOLD_NEXT_MS : key_repeat_gap(held_ms, key_accel && hold_code != K_DEL);     /* V110DAILY */
            hold_due = hold_type_due = hold_next;
            hold_ask = HOLD_NOT;
            if(textlog) fprintf(stderr, "KEY (repeat %d ms)\n", held_ms);
            m2_blink_key();
            return hold_code;
        }
        if(sim_now < hold_end) sim_now = hold_end;
        if(hold_on && ki >= nkeys) dump();
        hold_code = -1;
    }
    held_ms = 0;
    while(ki < nkeys) {
        char const *k = keys[ki++];
        if(!strncmp(k, "wait=", 5)) continue;
        cost_key = k;
        if(textlog) fprintf(stderr, "KEY %s\n", k);
        if(*k == '!') k++;
        if(!strcmp(k, "IDLE")) { os_save_now(); continue; }     /* SAVE1: a pause in the keys (keywait.c) */
        if(!strncmp(k, "PAUSE=", 6)) { pause_tok = atol(k + 6); return SIM_PAUSE; }   /* BAT1 */
        if(!strcmp(k, "BLINK")) {               /* INP2: the shared blink (math2d.h); nothing blinks: nothing happens */
            if(m2_blink_live()) m2_blink_set(!m2_blink.off);
            continue;
        }
        if(!strcmp(k, "CRASH")) {
            /* V101CRASH: a crash here: the record and CG100+'s crash screen (elog.c), made-up registers (a word
               of the stack is data, the rest are code). The key after it is RESTART, or the picture */
            static uint32_t const stack[6] = { 0x0034ABCC, 0x12345678, 0x00312340, 3, 0x08112344, 0x003FF002 };
            elog_crash_t c = { 0x0e0, 0x8C000001, 0x00345678, 0x8C000001, 0x40000000, 0x0817F000 };
            bool ok = elog_crash && elog_crash(&c, "Read address error", stack, 6);
            ELOG(elog_crash_screen, &c, "Read address error", ok);
            if(ki >= nkeys) dump();
            continue;
        }
        if(!strcmp(k, "RESTART")) { if(&os_last_app && &os_cur_app && os_cur_app >= 0) os_last_app = os_cur_app;   /* (left to HOME, then the same app again) */
            popup_whole_frame = false; popup_art = NULL; longjmp(restart, 1); }
        char const *colon = strchr(k, ':');
        int nlen = colon ? (int)(colon - k) : (int)strlen(k);
        for(unsigned i = 0; i < sizeof names / sizeof *names; i++)
            if((int)strlen(names[i].name) == nlen && !strncmp(k, names[i].name, nlen)) {
                m2_blink_key();
                if(colon) {             /* EZ2: held */
                    hold_code = names[i].code;
                    hold_t0 = sim_now;
                    hold_end = sim_now + (uint32_t)atol(colon + 1);
                    hold_next = sim_now + KEY_REPEAT_FIRST_MS;
                    hold_due = sim_now + KEY_HOLD_FIRST_MS;
                    hold_type_due = sim_now + KEY_REPEAT_FIRST_MS;
                    hold_ask = HOLD_NOT;
                    hold_on = colon[strlen(colon) - 1] == '+';
                }
                return names[i].code;
            }
        fprintf(stderr, "unknown key %s\n", k);
        exit(2);
    }
    dump();
    return 0;
}

/* V110FMPURE: --solve's rows as text */
#include "x_solve.h"
static void solve_line(expr_t *e, bool blue)
{
    char t[900] = "";
    if(e) m2_to_linear(e, t, sizeof t);
    m2_free(e);
    fprintf(stderr, "%s%s\n", blue ? "# " : "    ", t);
}
static void solve_value(char const *lab, cx v)
{
    char t[900] = "", l[200];
    expr_t *e = m2_new(NULL, 0, false);
    cas_show(v, e);
    m2_to_linear(e, t, sizeof t);
    m2_free(e);
    snprintf(l, sizeof l, "%s", lab ? lab : "");
    static double sv[S_COUNT];
    for(int i = 0; i < S_COUNT; i++) sv[i] = NAN;
    sv[S_PI] = M_PI; sv[S_E] = M_E;
    double d = cas_eval(v, sv);
    fprintf(stderr, "= %s%s", l, t);
    if(isfinite(d)) fprintf(stderr, "   [%.10g]", d);
    fprintf(stderr, "\n");
}
static void solve_shown(char const *lab, expr_t *e)
{
    char t[900] = "";
    if(e) m2_to_linear(e, t, sizeof t);
    if(e) m2_free(e);
    fprintf(stderr, "= %s%s\n", lab ? lab : "", t);
}
void home_preview(void) __attribute__((weak));   /* (tests/recurvalues.py links without home.c) */
/* V200SELFTEST: the self-test's checks (selftest.c), its own player pressing the keys, as main.c starts one. SIM_SELFTEST=n: the nth, a line
   "ST n sum" for each screen it compares; SIM_STDIR=<folder>: those screens as pictures too, n-look.ppm; SIM_SELFTEST=list: their names */
static int st_from(void) { char const *s = getenv("SIM_SELFTEST"); return s ? atoi(s) : -1; }
void sim_selftest(int what, int check, int look, uint32_t sum)
{
    if(what) { fflush(stdout); _exit(0); }
    printf("ST %d %08x\n", check, sum);
    if(!getenv("SIM_STDIR")) return;
    char p[600];
    snprintf(p, sizeof p, "%s/%03d-%d.ppm", getenv("SIM_STDIR"), check, look);
    FILE *f = fopen(p, "wb");
    if(!f) return;
    static uint16_t line[DWIDTH];
    fprintf(f, "P6\n%d %d\n255\n", DWIDTH, DHEIGHT);
    if(theme_cur) theme_frame();
    for(int y = 0; y < DHEIGHT; y++) {
        uint16_t const *r = gint_vram + DWIDTH * y;
        if(theme_cur) { theme_row(line, r, 0, DWIDTH, y); r = line; }
        for(int x = 0; x < DWIDTH; x++) { fputc((r[x] >> 11) << 3, f); fputc(((r[x] >> 5) & 63) << 2, f); fputc((r[x] & 31) << 3, f); }
    }
    fclose(f);
}
void sim_selftest_png(int check, int look, void const *d, int n)
{
    if(!getenv("SIM_STDIR")) return;
    char p[600];
    snprintf(p, sizeof p, "%s/%03d-%d.png", getenv("SIM_STDIR"), check, look);
    FILE *f = fopen(p, "wb");
    if(f) { fwrite(d, 1, (size_t)n, f); fclose(f); }
}
int st_checks_n(void) __attribute__((weak));
char const *st_title(int i) __attribute__((weak));
void st_host(int check) __attribute__((weak));
static void sim_selftest_start(void)
{
    if(st_from() < 0 || !st_checks_n) return;
    if(!strcmp(getenv("SIM_SELFTEST"), "list")) { for(int i = 0; i < st_checks_n(); i++) printf("%d %s\n", i, st_title(i)); exit(0); }
    if(st_from() >= st_checks_n()) exit(3);
    st_on = true;
    cg_file_fake = (int (*)(cg_file_call_t const *))st_file;
    settings_default_angle = settings_default_anim = settings_default_start = 0;
    settings_default_full = settings_default_lower = 1;
    setenv("SIM_APP", "os", 1);
    st_host(st_from());
}

int main(int argc, char **argv)
{
    static uint8_t os[12 << 20];
    char const *img = getenv("CG100_OS") ? getenv("CG100_OS") : "os-2.20.bin";
    FILE *f = fopen(img, "rb");
    if(!f) { fprintf(stderr, "no OS image %s: set CG100_OS (docs/DEVELOPING.md), or CG100_OS=cgos/sim/build/standin.bin after cgos/sim/standin.py\n", img); return 1; }
    fread(os, 1, sizeof os, f); fclose(f);
    m2_os = os;
    /* GT5: a fresh CG100+ starts in Degree; the suites' frames were scraped
       from the real OS in Radian, so tests/run.sh sets SIM_RAD (only the
       default: saved settings still win) */
    if(getenv("SIM_RAD")) settings_default_angle = 1;
    /* EZ3: Lowercase Letters is On for a fresh CG100+; the suites' frames have capitals, so
       tests/run.sh sets SIM_LOWER=0 (only the default: saved settings still win) */
    { char const *lw = getenv("SIM_LOWER"); if(lw) settings_default_lower = lw[0] != '0'; }
    settings_default_anim = getenv("SIM_ANIMDEF") != NULL;     /* V200ANIM: Slide for a new setup; the suites: only when asked */
    settings_default_full = getenv("SIM_FULLDEF") != NULL;      /* V110FIXES: Full Screen On for a new setup; the suites: only when asked */
    settings_default_start = getenv("SIM_STARTDEF") != NULL;    /* V200ONB: Start in CG100+ On for a new setup; the suites: only when asked */
    /* V200LANG: SIM_LANG=fr: the OS's language (en fr es pt it nl), CG100+'s too; SIM_OSLANG=fr: only the OS's
       (a CG100+ that keeps its own: SIM_STORE) */
    static char const ln[] = "enfresptitnl";
    char const *sl = getenv("SIM_LANG") ? getenv("SIM_LANG") : getenv("SIM_OSLANG");
    for(int i = 0; sl && i < 6; i++) if(!strncmp(ln + 2 * i, sl, 2)) sim_os_lang = i;
    { extern int cold_unpack(void) __attribute__((weak)); if(cold_unpack) cold_unpack(); }   /* V110G3D: as main.c, first */
    sim_selftest_start();
    calc_load_settings();
    if(settings_default_start) settings_files_check();     /* (as main.c: the loader's file agrees with the setting) */
    if(&st_on && st_on) st_settings();
    if(getenv("SIM_LANG")) set_v[SI_LANG] = 1;
    lang_start(settings_fresh);
    /* V200COUNTRY: SIM_COUNTRY=int|pt|uk|us: the OS's country, CG100+'s too; SIM_OSCOUNTRY=: only the OS's. Without them
       it is the United Kingdom, as every suite was recorded; SIM_OSCOUNTRY=none: an OS that is not known */
    { extern int sim_os_country;
      char const *sc = getenv("SIM_COUNTRY") ? getenv("SIM_COUNTRY") : getenv("SIM_OSCOUNTRY");
      if(sc) sim_os_country = !strcmp(sc, "int") ? 0 : !strcmp(sc, "pt") ? 7 : !strcmp(sc, "us") ? 4 : !strcmp(sc, "uk") ? 2 : atoi(sc) ? atoi(sc) : -1;
      if(getenv("SIM_COUNTRY")) set_v[SI_REGION] = 1;
      country_start(settings_fresh); }
    { void rawpack_init(void); rawpack_init(); }
    textlog = getenv("SIM_TEXTLOG") != NULL;
    pauselog = getenv("SIM_PAUSELOG") != NULL;
    if(getenv("SIM_FULL")) os_full_screen = true;
    if(getenv("SIM_VANILLA")) os_extras = false;
    /* V1ONB: every suite starts at HOME, so the welcome tour counts as shown; SIM_ONBOARD=1 keeps what was
       saved (none: a first start, the tour at once; onbtest.py) */
    if(!getenv("SIM_ONBOARD")) set_v[SI_WELCOME] = ONB_VERSION;
    /* V102: Question on HOME is Off by default on a calculator (Sayer, 19 Dec). The suites were recorded with the cell
       there, so the sim turns it on, as it marks the tour shown; SIM_HOMEQ=0 or the tour's own runs (SIM_ONBOARD)
       keep the real default (v102test checks that) */
    if(!getenv("SIM_ONBOARD") && !(getenv("SIM_HOMEQ") && getenv("SIM_HOMEQ")[0] == '0')) set_v[SI_HOMEQ] = 1;
    cg_clock_init();            /* CLK1: as lib's cg_init (the fake registers: the OS's clock) */
    settings_power_apply();     /* ... and main.c's Power Mode */
    if(getenv("SIM_THEME")) {
        /* THEME1: SIM_THEME=<number or name> ("dark", "solarized-light"): as if chosen in
           System > Display Settings > Theme */
        char const *t = getenv("SIM_THEME");
        int n = atoi(t);
        for(int i = 0; i < theme_count; i++) {
            char a[32], b[32]; int la = 0, lb = 0;
            for(char const *p = palettes[i].name; *p && la < 31; p++) if(*p != ' ') a[la++] = *p | 0x20;
            for(char const *p = t; *p && lb < 31; p++) if(*p != ' ' && *p != '-' && *p != '_') b[lb++] = *p | 0x20;
            a[la] = b[lb] = 0;
            if(!strcmp(a, b)) n = i;
        }
        /* V110MYTHEME: one of CG100P.THM's by its name as it is there */
        if(!atoi(t) && !n && mytheme_load && getenv("SIM_STORE"))
            for(int i = 0, m = mytheme_load(); i < m; i++) if(!strcmp(theme_pal(TH_CUSTOM + i)->name, t)) n = TH_CUSTOM + i;
        set_v[SI_THEME] = n;
        theme_set(n);
    }
    /* V110FILES: SIM_GRAPHCOL=1 Colour-blind Safe, SIM_LARGE=1 Large Text (v110a11ytest.py) */
    if(getenv("SIM_GRAPHCOL")) set_v[SI_GRAPHCOL] = 1;
    if(getenv("SIM_LARGE")) set_v[SI_LARGETEXT] = 1;
    if(getenv("SIM_BEHIND")) set_v[SI_BEHIND] = atoi(getenv("SIM_BEHIND"));  /* V200DIM: Behind Menus (theme.h BM_*) */
    if(getenv("SIM_LINES")) set_v[SI_LINES] = atoi(getenv("SIM_LINES"));     /* V200SMOOTH: 0 Smooth, 1 Casio (the suites': run.sh) */
    /* V200FONT: SIM_SMOOTHTEXT=0: Casio's letters on the pages that are read (the suites': run.sh); SIM_TEXTSIZE=0, 1, 2: small, normal, large */
    if(getenv("SIM_SMOOTHTEXT")) set_v[SI_SMOOTHTEXT] = atoi(getenv("SIM_SMOOTHTEXT"));
    if(getenv("SIM_TEXTSIZE")) set_v[SI_TEXTSIZE] = atoi(getenv("SIM_TEXTSIZE"));
    /* V200HOMETILE: SIM_MENUANIM=n Opening Animations, and Selector Animation with it as a saved Menu Animations has it; SIM_SELANIM=0, 1: that one */
    if(getenv("SIM_MENUANIM")) set_v[SI_SELANIM] = (set_v[SI_MENUANIM] = atoi(getenv("SIM_MENUANIM"))) != 0;
    if(getenv("SIM_MENUNUM")) set_v[SI_MENUNUM] = atoi(getenv("SIM_MENUNUM"));    /* V200MENUNUM: Menu Numbers: 0 Off, 1 On */
    if(getenv("SIM_HELP")) set_v[SI_HELP] = atoi(getenv("SIM_HELP"));    /* V200ONB: CG100+ Help: 0 Off (as it starts), 1 On */
    if(getenv("SIM_SELANIM")) set_v[SI_SELANIM] = atoi(getenv("SIM_SELANIM"));
    if(getenv("SIM_CARET")) set_v[SI_CARET] = atoi(getenv("SIM_CARET"));
    if(getenv("SIM_BLINK")) set_v[SI_CARETBLINK] = atoi(getenv("SIM_BLINK"));
    if(getenv("SIM_KEYREP")) set_v[SI_KEYREP] = atoi(getenv("SIM_KEYREP"));     /* V200CATBACK: 0 Off, 1 On */
    if(getenv("SIM_SHAPE")) set_v[SI_CARETSHAPE] = atoi(getenv("SIM_SHAPE"));
    if(getenv("SIM_ANIMSPEED")) set_v[SI_ANIMSPEED] = atoi(getenv("SIM_ANIMSPEED"));
    /* V200ANIM: SIM_OFFSTYLE, SIM_OFFFX, SIM_STARTANIM: the Power-off page's Style and Effect, Start-up Animation */
    if(getenv("SIM_OFFSTYLE")) set_v[SI_OFFANIM] = atoi(getenv("SIM_OFFSTYLE"));
    if(getenv("SIM_OFFFX")) set_v[SI_OFFFX] = atoi(getenv("SIM_OFFFX"));
    if(getenv("SIM_STARTANIM")) set_v[SI_STARTANIM] = atoi(getenv("SIM_STARTANIM"));
    { void oshook_sync(void); oshook_sync(); }  /* V1PWR: ... and the OS hook's file (with SIM_OSHOOK) */
    /* V200SUBJ: the subjects taken (subject.h). The suites were recorded with all of them there but GCSE Maths, as a settings file from before
       the list is carried over: SIM_BOARD=0 AQA (the default), 1 Edexcel, 2 GCSE. SIM_SUBJ=maths=edexcel,physics: those, as the installer
       writes them; SIM_SUBJ=none; SIM_SUBJ=fresh, or the tour's own runs (SIM_ONBOARD): as a new CG100+ is */
    if(getenv("SIM_SUBJ")) {
        char const *s = getenv("SIM_SUBJ");
        char t[400] = "CG100+ subjects 1\n";
        size_t k = strlen(t);
        for(; *s && k < sizeof t - 1; s++) t[k++] = *s == ',' ? '\n' : *s;
        t[k] = 0;
        if(!strcmp(getenv("SIM_SUBJ"), "none")) for(int i = 0; i < NSJ; i++) set_v[SI_SUBJ + i] = SUBJ_NO;
        else if(strcmp(getenv("SIM_SUBJ"), "fresh")) {
            bool x = os_extras;
            os_extras = true;
            if(!subject_take_text(t)) { fprintf(stderr, "SIM_SUBJ: %s?\n", getenv("SIM_SUBJ")); return 2; }
            os_extras = x;
        }
    }
    else if(getenv("SIM_BOARD") || (settings_fresh && !getenv("SIM_ONBOARD"))) {
        subject_carry(getenv("SIM_BOARD") ? atoi(getenv("SIM_BOARD")) : 0);
        set_v[SI_BOARD] = subject_old_board();
    }
    theme_graph_colours();
    if(getenv("SIM_FBPLAIN")) theme_fb_plain = true;    /* FEMBOY: the extras over the frame left out (tests) */
    /* the angle unit, for tests (cleartest.py); set_v too: a Settings menu writes it back */
    if(getenv("SIM_DEG")) { ev_angle = ANGLE_DEG; set_v[SI_ANGLE] = 0; }
    if(getenv("SIM_ADVANCED")) set_v[SI_LEVEL] = 1;
    if(getenv("SIM_INDEX")) set_v[SI_ANSFORM] = 1;      /* V101INDEX: Answer Form Index (v101indextest.py) */     /* GIAC1: the Advanced tube (giac1test.py) */
    if(getenv("SIM_GIACDIGITS")) set_v[SI_GIACDIGITS] = (uint8_t)atoi(getenv("SIM_GIACDIGITS"));  /* GIAC2: 0..4 */
    for(char const *sv = getenv("SIM_VARS"); sv && sv[0] >= 'A' && sv[0] <= 'Z' && sv[1] == '='; ) {     /* SIM_VARS=A=2,B=0.5 */
        char *end;
        ev_vars[sv[0] - 'A'].d = strtod(sv + 2, &end);
        ev_vars[sv[0] - 'A'].exact = false;
        sv = *end == ',' ? end + 1 : NULL;
    }
    if(getenv("SIM_X")) { ev_vars[26].d = atof(getenv("SIM_X")); ev_vars[26].exact = false; }
    if(getenv("SIM_ANS")) ev_ans = ev_real(atof(getenv("SIM_ANS")));       /* UX8: Ans before the app starts */
    if(getenv("SIM_ABI")) ev_complex = 1;          /* UX3: Complex Mode a+bi (sim --cas) */
    if(argc > 1 && !strcmp(argv[1], "--palettes")) {
        /* THEME1: the palettes and the settings record's layout, for tests/themetest.py */
        printf("SI_COUNT %d SI_THEME %d THEMES %d\n", SI_COUNT, SI_THEME, theme_count);
        int own = getenv("SIM_STORE") ? mytheme_load() : 0;     /* V110MYTHEME: and the ones in its CG100P.THM */
        for(int k = 0; k < theme_count + own; k++) {
            int i = k < theme_count ? k : TH_CUSTOM + k - theme_count;
            palette_t const *p = theme_pal(i);
            printf("PAL %d|%s|bg=%04x ink=%04x bar=%04x bar_ink=%04x sel=%04x sel_ink=%04x accent=%04x muted=%04x hi=%04x "
                   "dim=%04x bezel=%04x red=%04x green=%04x magenta=%04x cyan=%04x yellow=%04x ic1=%04x ic2=%04x ic3=%04x ex=%x\n", i, p->name,
                   p->bg, p->ink, p->bar, p->bar_ink, p->sel, p->sel_ink, p->accent, p->muted, p->hi, p->dim, p->bezel,
                   p->red, p->green, p->magenta, p->cyan, p->yellow, p->ic1, p->ic2, p->ic3, p->extras);
        }
        printf("TAGS %04x %04x %04x %04x %04x %04x %04x %04x %04x %04x\n", TH_T_EDGE, TH_T_DIM2, TH_T_SHADOW, TH_T_DIM, TH_T_SEL, TH_T_SEL_INK, TH_T_INK, TH_T_GRID, TH_T_BLK, TH_T_BLK_INK);
        theme_set(1);
        for(int i = 1; i < theme_count; i++) { theme_set(i); printf("GRID %d %04x\n", i, theme_map(TH_T_GRID, false)); }
        theme_set(0);
        return 0;
    }
    if(argc > 1 && !strcmp(argv[1], "--derive")) {
        /* V110MYTHEME: each stdin line's five colours (hex) as a custom theme: what the engine makes of them
           (tests/v110mythemetest.py) */
        unsigned c[5];
        theme_def(TH_CUSTOM);
        theme_customs_set(0);
        while(scanf("%x %x %x %x %x", c, c + 1, c + 2, c + 3, c + 4) == 5) {
            for(int i = 0; i < 5; i++) theme_def(TH_CUSTOM)->c[i] = c[i];
            theme_customs_set(1);
            theme_set(TH_CUSTOM);
            palette_t const *p = theme_pal(TH_CUSTOM);
            printf("bg=%04x ink=%04x bar=%04x bar_ink=%04x bar2=%04x bar2_ink=%04x sel=%04x sel_ink=%04x accent=%04x muted=%04x "
                   "dim=%04x bezel=%04x red=%04x green=%04x magenta=%04x cyan=%04x yellow=%04x grid=%04x tab=%04x tab_ink=%04x "
                   "i0=%04x i1=%04x i2=%04x l0=%04x l1=%04x l2=%04x\n",
                   p->bg, p->ink, p->bar, p->bar_ink, theme_bar2(TH_CUSTOM, false), theme_bar2(TH_CUSTOM, true), p->sel, p->sel_ink, p->accent,
                   p->muted, p->dim, p->bezel, p->red, p->green, p->magenta, p->cyan, p->yellow, theme_map(TH_T_GRID, 0),
                   theme_map(0xffff, TH_ON_TAB), theme_map(0x0000, TH_ON_TAB), theme_map(0x037d, 0), theme_map(0xf2a0, 0), theme_map(0xfd23, 0),
                   theme_map(0x969f, TH_ON_SEL), theme_map(0xfba5, TH_ON_SEL), theme_map(0xfdc5, TH_ON_SEL));
        }
        return 0;
    }
    if(argc > 1 && !strcmp(argv[1], "--width")) {
        /* NOV1FIX2: each stdin line's width in the menu font (Casio codes as bytes): tests/nov1fix2test.py checks
           that every Math ERROR reason fits its box */
        char in[512];
        while(fgets(in, sizeof in, stdin)) {
            in[strcspn(in, "\r\n")] = 0;
            printf("%d\n", os_text_width(OSF_MENU, in));
        }
        return 0;
    }
    if(argc > 1 && !strcmp(argv[1], "--value")) {
        /* OPT1: ev_value() as graphs call it: each line of stdin worked out for x = each of the values
           below (Radian, then Degree), one line out per value: ok, the bits of the result, the reason.
           tests/opt1test.py compares this with SIM_NOEVCACHE=1 (the line cache off) */
        static double const xs[] = { 0, 1, -1, 2, -2, 0.5, -0.5, 3, 1e-9, -1e-9, 1e8, -1e8, 0.1, 1.5707963267948966,
            3.141592653589793, -3.141592653589793, 45, 90, 180, 270, 360, 30, 60, 1e-300, 7.25, -7.25, 0.3333333333333333,
            2.718281828459045, 1e15, 123456789, 0.999999999, 1.000000001, 4, 9, 16, -8, -27, 0.25, 100, 1e-5 };
        char line[300];
        while(fgets(line, sizeof line, stdin)) {
            line[strcspn(line, "\n")] = 0;
            for(int ang = 0; ang < 2; ang++) {
                ev_angle = ang ? ANGLE_DEG : ANGLE_RAD;
                for(unsigned i = 0; i < sizeof xs / sizeof *xs; i++) {
                    ev_vars[26].d = xs[i]; ev_vars[26].exact = false; ev_vars[26].n = 0; ev_vars[26].im = 0;
                    ev_vars[0].d = xs[i] / 2; ev_vars[0].exact = false; ev_vars[0].n = 0; ev_vars[0].im = 0;
                    double r = 0;
                    extern char const *ev_reason;
                    ev_reason = NULL;
                    bool ok = ev_value(line, &r);
                    uint64_t b; memcpy(&b, &r, 8);
                    printf("%d %016llx %s\n", ok, (unsigned long long)b, ev_reason ? ev_reason : "-");
                }
            }
        }
        return 0;
    }
    if(argc > 4 && !strcmp(argv[1], "--cimg")) {             /* V101FILES: a picture file decoded */
        int cudb_cimg_file(char const *path, int w, int h);
        return cudb_cimg_file(argv[2], atoi(argv[3]), atoi(argv[4]));
    }
    if(argc > 1 && !strcmp(argv[1], "--cudb-chars")) { int cudb_chars(void); return cudb_chars(); }     /* V200CHARS */
    if(argc > 3 && !strcmp(argv[1], "--cudb-fuzz")) {       /* V1DB: the My files readers on broken files */
        int cudb_fuzz(uint32_t seed, int count);
        int cudb_fuzz_img(uint32_t seed, int count, char **files, int nfiles);
        /* V101FILES: picture files after N: the picture decoders on them, broken */
        if(argc > 4) return cudb_fuzz_img((uint32_t)strtoul(argv[2], NULL, 10), atoi(argv[3]), argv + 4, argc - 4) != 0;
        return cudb_fuzz((uint32_t)strtoul(argv[2], NULL, 10), atoi(argv[3]));
    }
    if(argc > 1 && !strcmp(argv[1], "--lines")) {
        /* V200SMOOTH: the line drawer (lines.h): a path a line, "width x y x y ... | x y ..." (width in 256ths; | lifts the pen):
           how much of each of 48 x 48 pixels it covers, 32nds, a letter from '0' each */
        static uint16_t page[DWIDTH * DHEIGHT];
        char in[20000];
        while(fgets(in, sizeof in, stdin)) {
            char *p = in, *e;
            memset(page, 0, sizeof page);
            int width = (int)strtol(p, &p, 10);
            if(!ln_begin_raw(page, 0, 0, 47, 47, 0xffff, width)) return 1;
            while(1) {
                while(*p == ' ') p++;
                if(*p == '|') { ln_lift(); p++; continue; }
                double x = strtod(p, &e);
                if(e == p) break;
                double y = strtod(e, &p);
                ln_to(x, y);
            }
            ln_end();
            for(int y = 0; y < 48; y++) for(int x = 0; x < 48; x++) putchar('0' + ((page[DWIDTH * y + x] >> 5 & 63) * 32 + 31) / 63);
            putchar('\n');
        }
        return 0;
    }
    if(argc > 1 && !strcmp(argv[1], "--grid")) {
        /* V200G3D: 3D Graph's reader (ev_grid) against the evaluator: a formula in X and Y a line, over -3..3 on both: how many
           of 25 x 25 values there are, how many only one of the two has, and the greatest difference, relative above 1 */
        char in[512];
        ev_angle = ANGLE_RAD;
        while(fgets(in, sizeof in, stdin)) {
            in[strcspn(in, "\r\n")] = 0;
            double V[25], row[25], worst = 0;
            int n = 0, odd = 0;
            for(int k = 0; k < 25; k++) V[k] = -3 + k / 4.0;
            ev_grid_t *g = ev_grid_open(in, 23, 24, V, 25);
            if(!g) { printf("not read\n"); continue; }
            for(int i = 0; i < 25; i++) {
                ev_grid_row(g, V[i], row);
                for(int j = 0; j < 25; j++) {
                    double x;
                    ev_vars[23] = ev_real(V[i]); ev_vars[24] = ev_real(V[j]);
                    if(!ev_value(in, &x)) x = NAN;
                    double p = ev_grid_point(g, V[i], V[j]);
                    if(isnan(x) != isnan(row[j]) || isnan(x) != isnan(p)) { odd++; continue; }
                    if(isnan(x)) continue;
                    n++;
                    double u = fabs(x) > 1 ? fabs(x) : 1, d = fmax(fabs(x - row[j]), fabs(x - p)) / u;
                    if(d > worst) worst = d;
                }
            }
            ev_grid_close(g);
            printf("%d %d %.3g\n", n, odd, worst);
        }
        return 0;
    }
    if(argc > 1 && !strcmp(argv[1], "--eval")) {
        /* Evaluator harness: one ASCII line per input line; "@deg" "@rad" "@gra"
           "@real" "@abi" set modes, "@A=expr" a variable. Prints
           "OK <result as linear text> | <value, 17 digits>" or "ERR <code>". */
        char in[1024], lin[512];
        while(fgets(in, sizeof in, stdin)) {
            in[strcspn(in, "\r\n")] = 0;
            if(!strcmp(in, "@deg")) { ev_angle = ANGLE_DEG; continue; }
            if(!strcmp(in, "@rad")) { ev_angle = ANGLE_RAD; continue; }
            if(!strcmp(in, "@gra")) { ev_angle = ANGLE_GRA; continue; }
            if(!strcmp(in, "@real")) { ev_complex = 0; continue; }
            if(!strcmp(in, "@abi")) { ev_complex = 1; continue; }
            if(!strcmp(in, "@polar")) { ev_complex = 2; continue; }       /* CX1 */
            if(in[0] == '@' && strchr("yrXt", in[1]) && in[2] >= '1' && in[2] <= '9') {    /* GT4: "@y1=expr" a function memory (r, X, t: r=, X=, Param) */
                char *q = in + 2;
                int f = (int)strtol(q, &q, 10);
                if(*q == '=' && f >= 1 && f <= VARS_FUNCS) {
                    int ty = in[1] == 'y' ? VF_Y : in[1] == 'r' ? VF_R : in[1] == 'X' ? VF_X : VF_PARAM;
                    expr_t *e = m2_new(NULL, 0, false);
                    cursor_t c = { e, 0 };
                    m2_insert_string(&c, q + 1);
                    vars_set_fn(f - 1, (vars_fnattr_t){ ty, 0, 0, 0, 1 }, e, NULL);
                    m2_free(e);
                }
                continue;
            }
            expr_t *out = m2_new(NULL, 0, false);
            fnmem_prep(in, sizeof in);   /* GT4: `y1(2) (fn_fnmem.h) */
            fn_prep(in, sizeof in);      /* as m2_to_ascii does (fn_prep.h) */
            int rc = ev_line(in, out);
            if(rc) printf("ERR %d\n", rc);
            else {
                m2_to_linear(out, lin, sizeof lin);
                printf("OK %s | %.17g | %.17g\n", lin, ev_ans.d, ev_ans.im);
                if(ev_calc_note && getenv("SIM_NOTE")) printf("NOTE %s\n", EV_CALC_NOTE);   /* UX7 (tests/ux7test.py) */
            }
            m2_free(out);
        }
        return 0;
    }
    if(argc > 1 && !strcmp(argv[1], "--big")) {
        /* KINBIG: Unlimited Integers (bigint.c) as calc.c uses it, one ASCII line per input line, Ans carried on:
           "W <digits>" a whole answer, "F <value>" another, "LONG", "STOP" (SIM_STOPAT=n: AC at the nth look of a line)
           or "-" (not one for it), then what the evaluator alone says; "@sci" is the last whole answer by FORMAT */
        char *in = malloc(8192), last[BI_DIGITS + 3] = "0", sci[48];
        while(fgets(in, 8192, stdin)) {
            in[strcspn(in, "\r\n")] = 0;
            if(!strcmp(in, "@sci")) {
                expr_t *e = m2_new(NULL, 0, false);
                cursor_t c = { e, 0 };
                bi_sci(last, sci, sizeof sci);
                m2_insert_string(&c, sci);
                char lin[128];
                m2_to_linear(e, lin, sizeof lin);
                printf("%s\n", lin);
                m2_free(e);
                continue;
            }
            fn_prep(in, 8192);
            bi_out_t b;
            work_begin();
            bool ok = bi_line(in, &b);
            work_end();
            value_t keep = ev_ans;
            expr_t *out = m2_new(NULL, 0, false);
            int rc = ev_line(in, out);
            m2_free(out);
            if(ok && b.num) { snprintf(last, sizeof last, "%s", b.num); printf("W %s%s", (uint8_t)*b.num == 0x87 ? "-" : "", b.num + ((uint8_t)*b.num == 0x87)); }
            else if(ok) printf("F %.17g", b.d);
            else printf(bi_stopped ? "STOP" : bi_too_long ? "LONG" : "-");
            if(rc) printf(" | ERR %d\n", rc);
            else printf(" | %.17g\n", ev_ans.d);
            if(ok && b.num) { ev_ans = b.digits <= 15 ? ev_frac((int64_t)b.d, 1) : ev_real(b.d); bi_set_ans(b.num); }
            else if(rc) ev_ans = keep;
            bi_free(&b);
        }
        free(in);
        return 0;
    }
    if(argc > 1 && !strcmp(argv[1], "--index")) {
        /* (index_read: below main) */
        bool index_read(char const *s, char const *t, cx *a, cx *b);
        /* V101INDEX: each command's answer and Working rows in Answer Form Standard and Index, as Calculate draws
           them (linear text, height in pixels), and the proof that Index changed only the look: each Index row read
           back (m2_to_ascii, cas_parse) equals the Standard row read back, by the CAS's simplify of the difference
           (0) and at random points. tests/v101indextest.py; SymPy checks the SYM lines again. */
        cas_area_wanted = true;
        bool rows = getenv("SIM_INDEXROWS") != NULL;
        for(int i = 2; i < argc; i++) {
            static char sa[64][700], ia[64][700], sl[64][700], il[64][700];
            int sh[64], ih[64], ns = 0, ni = 0;
            for(int pass = 0; pass < 2; pass++) {
                cas_show_index = pass == 1;
                expr_t *out = m2_new(NULL, 0, false);
                int code = 0, w, up, down;
                bool ok = cas_line(argv[i], out, &code);
                cas_show_index = false;
                if(!ok || code) { fprintf(stderr, "ERR %s %s\n", argv[i], ok ? ev_message(code) : "not a command"); m2_free(out); goto next_cmd; }
                char (*A)[700] = pass ? ia : sa, (*L)[700] = pass ? il : sl;
                int *H = pass ? ih : sh, n = 0;
                m2_to_ascii(out, A[n], 700); m2_to_linear(out, L[n], 700);
                m2_measure(out, &w, &up, &down); H[n++] = up + down;
                m2_free(out);
                for(int r = 0; rows && r < cas_work_nrows && n < 64; r++) {
                    A[n][0] = L[n][0] = 0; H[n] = 0;
                    if(cas_work_rows[r]) { m2_to_ascii(cas_work_rows[r], A[n], 700); m2_to_linear(cas_work_rows[r], L[n], 700);
                                           m2_measure(cas_work_rows[r], &w, &up, &down); H[n] = up + down; }
                    n++;
                }
                if(pass) ni = n; else ns = n;
            }
            fprintf(stderr, "CMD %s\n", argv[i]);
            for(int r = 0; r < ns && r < ni; r++) {
                fprintf(stderr, "%s STD h=%d %s\n%s IDX h=%d %s\n", r ? "ROW" : "ANS", sh[r], sl[r], r ? "ROW" : "ANS", ih[r], il[r]);
                if(!strcmp(sa[r], ia[r])) { fprintf(stderr, "CHK same\n"); continue; }
                /* a row with a label (du/dx=, "Take out 4: ", "Partial fractions: ") and a tail (+c, " dx") the two
                   share is read without them */
                cx a, b;
                if(!index_read(sa[r], ia[r], &a, &b)) { fprintf(stderr, "CHK unread\n  std %s\n  idx %s\n", sa[r], ia[r]); continue; }
                bool many = c_type(a) == C_LIST || c_type(a) == C_REL;
                bool same_shape = c_type(a) == c_type(b) && (!many || c_n(a) == c_n(b));
                int nparts = many ? c_n(a) : 1, zero = 0, pts = 0, bad = 0;
                for(int k = 0; same_shape && k < nparts; k++) {
                    cx u = many ? c_arg(a, k) : a, v = many ? c_arg(b, k) : b;
                    if(c_type(u) == C_REL && c_type(v) == C_REL && c_n(u) == 2) { u = c_sub(c_arg(u, 1), c_arg(u, 0)); v = c_sub(c_arg(v, 1), c_arg(v, 0)); }
                    cx d = cas_simplify(c_sub(u, v));
                    if(d && !cas_error && c_is(d, 0)) zero++;
                    cas_error = 0;
                    unsigned seed = 12345u + 777u * (unsigned)k;
                    for(int t = 0; t < 8; t++) {
                        double sv[S_COUNT];
                        for(int s = 0; s < S_COUNT; s++) { seed = seed * 1103515245u + 12345u; sv[s] = 0.35 + 2.3 * ((seed >> 8) & 0xffff) / 65536.0; }
                        double x = cas_eval(u, sv), y = cas_eval(v, sv);
                        if(!isfinite(x) && !isfinite(y)) continue;
                        if(!isfinite(x) || !isfinite(y) || fabs(x - y) > 1e-9 * (1 + fabs(x))) bad++;
                        else pts++;
                    }
                }
                static char ta[4096], tb[4096];
                ta[0] = tb[0] = 0;
                cas_text(a, ta, sizeof ta); cas_text(b, tb, sizeof tb);
                fprintf(stderr, "CHK %s simplify0=%d/%d points=%d bad=%d\nSYM %s\nSYM %s\n",
                        same_shape && zero == nparts && pts >= 3 && !bad ? "equal" : "DIFFER", zero, nparts, pts, bad, ta, tb);
            }
        next_cmd: ;
        }
        return 0;
    }
    if(argc > 1 && !strcmp(argv[1], "--cas")) {
        /* Symbolic commands, drawn: sim --cas "expand((x+1)^(3))" ... > out.ppm
           (one result per line, as Calculate would show them; errors as text) */
        dclear(0xffff);
        int y = OS_Y + 30;
        cas_area_wanted = true;         /* NOV1FIX3: the engine's every line; Calculate asks only after an "area" search */
        for(int i = 2; i < argc; i++) {
            expr_t *out = m2_new(NULL, 0, false);
            int code = 0, w, up, down;
            if(!cas_line(argv[i], out, &code)) { fprintf(stderr, "not a command: %s\n", argv[i]); continue; }
            if(code) { cursor_t c = { out, 0 }; m2_insert_string(&c, ev_message(code)); }
            m2_measure(out, &w, &up, &down);
            m2_draw(out, OS_X + 4, y + up, NULL);
            char lin[512];
            m2_to_linear(out, lin, sizeof lin);
            fprintf(stderr, "%s\n", lin);
            if(code && ev_reason && getenv("SIM_REASON")) fprintf(stderr, "    %s\n", ev_reason);      /* why (tests/uxtest.py) */
            if(!code && cas_note[0]) fprintf(stderr, "    note: %s\n", cas_note);           /* UX3: the line under the result */
            if(!code && cas_area_note[0] && getenv("SIM_WORK")) fprintf(stderr, "    area: %s\n", cas_area_note);     /* PFIX3: and the area's line (with the Working) */
            if(getenv("SIM_CASTEXT") && !code && cas_ans_symbolic()) {      /* CQ1: the answer in SymPy syntax (tests/cqsweep.py, cqtest.py) */
                static char ct[4096];
                cx av = cas_parse("Ans");
                if(av && cas_text(av, ct, sizeof ct) > 0) fprintf(stderr, "    = %s\n", ct);
            }
            if(getenv("SIM_WORKROWS")) {        /* V1TRIG: the Working rows as Calculate draws them (cas_show's flags) */
                extern struct expr **cas_work_rows;
                extern int cas_work_nrows;
                for(int w = 0; w < cas_work_nrows; w++) {
                    char t[600] = "";
                    if(cas_work_rows[w]) m2_to_linear(cas_work_rows[w], t, sizeof t);
                    fprintf(stderr, "    | %s\n", t);
                }
            }
            if(getenv("SIM_WORK"))              /* the Working lines too */
                for(int w = 0; w < cas_work_n(); w++) {
                    char t[300] = "";
                    if(cas_work_expr(w)) cas_text(cas_work_expr(w), t, sizeof t);
                    if(cas_work_txt(w)[0]) cas_work_row_text(w, t, sizeof t);
                    fprintf(stderr, "    %s %s\n", cas_work_label(w), t);
                }
            y += up + down + 8;
            m2_free(out);
        }
        dump();
    }
    if(argc > 3 && !strcmp(argv[1], "--solve")) {
        /* V110FMPURE: Solve a Question's solver without the screens: sim --solve TYPE CHOICES FIELD...
           (TYPE: x_solve.h's number; CHOICES: a digit a field; more after "--"). Rows as text on stderr */
        for(int i = 2; i + 1 < argc; ) {
            static char f[20][200];                 /* (as many as a form can have: x_eqx.c, MAXF) */
            uint8_t c[20] = { 0 };
            memset(f, 0, sizeof f);
            int t = atoi(argv[i++]);
            for(int k = 0; argv[i][k] && k < 20; k++) c[k] = (uint8_t)(argv[i][k] - '0');
            i++;
            for(int k = 0; i < argc && strcmp(argv[i], "--"); i++, k++) if(k < 20) snprintf(f[k], sizeof f[k], "%s", argv[i]);
            i++;
            for(int k = 0; k < 20; k++) {       /* V200CRASH: only what the form can give */
                extern int xq_solve_options(int t, int i) __attribute__((weak));
                int o = xq_solve_options ? xq_solve_options(t, k) : 0;
                if(o < 0) f[k][0] = 0;
                c[k] = o > 0 ? c[k] % o : 0;
            }
            xs_sink_t const s = { solve_value, solve_shown, solve_line };
            char const *title = "", *why = NULL;
            int field = -1;
            if(!xs_solve(t, (char const (*)[200])f, c, &s, &title, &why, &field)) fprintf(stderr, "FAIL %s: %s (field %d)\n", title, why ? why : "", field);
            fprintf(stderr, "====\n");
        }
        return 0;
    }
    keys = argv + 1; nkeys = argc - 1;
    sim_argc = argc; sim_argv = argv;

    atexit(batlog_out);         /* BATLOG1 */
    { extern void batt_start(void) __attribute__((weak)); if(batt_start) batt_start(); }   /* BAT2: as main.c */
    char const *want = getenv("SIM_APP") ? getenv("SIM_APP") : "calc";
    int app = -1;
    extern int home_run(void) __attribute__((weak));    /* (the harnesses build without home.c) */
    if(!strcmp(want, "home") && home_run) {     /* the HOME screen itself (an app picked: HOME again) */
        cost_start();
        setjmp(restart);
        ELOG(elog_start);       /* V101CRASH: as main.c */
        while(1) home_run();
    }
    if(!strcmp(want, "os") && home_run) {       /* PERF2: main.c's loop: HOME, the app picked, HOME again */
        cost_start();
        setjmp(restart);
        ELOG(elog_start);       /* V101CRASH: as main.c */
        ELOG(elog_app, NULL);
        vars_save_if_dirty();
        if(getenv("SIM_BUSYSHOT")) busy_start();        /* V110POLISH */
        int resume = os_resume_app ? os_resume_app() : -1;      /* INP1: as main.c */
        extern void home_resume_subject(int s) __attribute__((weak));
        if(os_power_on_black) os_power_on_black();           /* BOOT3: as main.c */
        onb_first_start();          /* V1ONB: as main.c */
        if(resume < 0) {            /* FEMBOY: as main.c (its line is drawn and kept, not a screen's text) */
            int tl = textlog;
            textlog = 0;
            theme_splash();
            textlog = tl;
        }
        if(resume >= APP_COUNT) { home_resume_subject(resume - APP_COUNT); resume = -1; }      /* V200SUBJ */
        while(1) {
            int a = resume >= 0 ? resume : home_run();
            if(resume >= 0) { home_select(resume); resume = -1; }
            if(a >= 0 && a < APP_COUNT) { if(&os_cur_app) os_cur_app = a; if(sim_home_opened) sim_home_opened(a); ELOG(elog_app, app_names[a]); if(memory_app_opened) memory_app_opened(a); apps[a].run(); if(&os_cur_app) os_cur_app = -1; if(os_home_clear) os_home_clear(); ELOG(elog_app, NULL); if(&os_last_app) os_last_app = a; vars_app_leave(); }
        }
    }
    /* V200SUBJ: SIM_APP=biology, chemistry, physics, computing, gcse: that subject's own screens, over and over */
    for(int i = 0; i < NSJ; i++) if(!strcmp(want, subjects[i].key)) {
        cost_start();
        setjmp(restart);
        ELOG(elog_start);
        ELOG(elog_app, subjects[i].name);
        if(&os_cur_app) { os_cur_app = 11; os_cur_subject = i; }
        while(1) { vars_save_if_dirty(); if(memory_app_opened) memory_app_opened(11); db_resume = subjects[i].run(); if(os_home_clear) os_home_clear(); vars_app_leave(); }
    }
    for(int i = 0; i < APP_COUNT; i++)
        if(!strcmp(want, apps[i].sim)) app = i;
    if(app < 0) { fprintf(stderr, "unknown SIM_APP %s\n", want); return 2; }

    if(ki < nkeys && !strcmp(keys[ki], "HOME")) ki++;
    while(ki < nkeys && !strncmp(keys[ki], "wait=", 5)) ki++;
    /* Calculate's "1" is only skipped when SIM_APP is unset, as the Calculate
       suite always ran */
    bool skip = strcmp(want, "sys") && (app != 0 || !getenv("SIM_APP"));
    if(skip && ki < nkeys && !strcmp(keys[ki], badge[app])) ki++;
    cost_start();
    setjmp(restart);
    ELOG(elog_start);           /* V101CRASH: as main.c */
    ELOG(elog_app, app_names[app]);
    if(&os_cur_app) os_cur_app = app;            /* INP1: SHIFT+AC records it */
    if(!apps[app].run) { app_coming(app, home_preview); dump(); }       /* V200KINFIX */
    while(1) { vars_save_if_dirty(); if(memory_app_opened) memory_app_opened(app); apps[app].run(); if(os_home_clear) os_home_clear(); vars_app_leave(); }     /* as main.c's loop (SIM_STORE) */
}

/* V101INDEX (--index): two rows' maths read back as trees, without the label and tail they share: from after the
   last '=' or ':' of their common start, and without a common end "+c", "dx" or " dx" */
bool index_read(char const *s, char const *t, cx *a, cx *b)
{
    int n = 0, cut = 0;
    while(s[n] && s[n] == t[n]) { if(s[n] == '=' || s[n] == ':') cut = n + 1; n++; }
    for(int pass = 0; pass < 2; pass++) {
        int from = pass ? 0 : cut;
        if(pass && !cut) break;
        if(pass) from = cut;                    /* (the same start; a tail to drop) */
        char u[700], v[700];
        snprintf(u, sizeof u, "%s", s + from);
        snprintf(v, sizeof v, "%s", t + from);
        if(pass || 1) {
            static char const *const tails[] = { " dx", "dx", "+c", "+C" };
            for(unsigned k = 0; k < sizeof tails / sizeof *tails; k++) {
                size_t lu = strlen(u), lv = strlen(v), lt = strlen(tails[k]);
                if(lu > lt && lv > lt && !strcmp(u + lu - lt, tails[k]) && !strcmp(v + lv - lt, tails[k]) && pass) { u[lu - lt] = 0; v[lv - lt] = 0; }
            }
        }
        if(pass) {          /* a common end from ", " on (a domain: ", x < 0 or x > 0") */
            size_t lu = strlen(u), lv = strlen(v), L = 0;
            while(L < lu && L < lv && u[lu - 1 - L] == v[lv - 1 - L]) L++;
            char *c = strstr(u + lu - L, ", ");
            if(c) { size_t k = (size_t)(c - u); v[lv - (lu - k)] = 0; u[k] = 0; }
        }
        char const *pu = u, *pv = v;
        while(*pu == ' ') pu++;
        while(*pv == ' ') pv++;
        /* an integral sign both start with (Take out 4: ∫...dx): the integrand */
        if(((unsigned char)*pu >= 0x80 || *pu == '?') && *pu == *pv && pass) { pu++; pv++; }
        cas_error = 0;
        *a = cas_parse(pu);
        *b = *a && !cas_error ? cas_parse(pv) : 0;
        if(*a && *b && !cas_error) return true;
        cas_error = 0;
    }
    return false;
}
