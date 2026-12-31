/* V210SHOW: Show Me: the lessons, their player and pages (showme.h). A part: CGSHOW.CGP */
#include "os.h"
#include "showme.h"
#include "settings.h"
#include "theme.h"
#include "osfont.h"
#include "math2d.h"
#include "parts.h"
#include "lang.h"
#include "x_solve.h"
#include "x_eqx.h"
#include "batt.h"
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

//--- the lessons -----------------------------------------------------------------------------------------------------------

/* keys: as the self-test's (selftest_player.inc), and {n}: from here on show_says[n] is said; #n: app n's key on HOME */
typedef struct { char const *title, *find, *ask, *keys; } lesson_t;
typedef struct { char const *ask, *keys; } form_lesson_t;
#include "showme_lessons.inc"
#define NLESSONS ((int)(sizeof show_lessons / sizeof *show_lessons))
#define NFORMS_ ((int)(sizeof show_form_lessons / sizeof *show_form_lessons))
PART_KEEP(show_lessons) = { show_lessons, NLESSONS, sizeof *show_lessons, .texts = 2, .text = { offsetof(lesson_t, title), offsetof(lesson_t, find) } };

static char const *lesson_keys(int i) { return i < NLESSONS ? show_lessons[i].keys : show_form_lessons[i - NLESSONS].keys; }
static char const *lesson_ask(int i) { return i < NLESSONS ? show_lessons[i].ask : show_form_lessons[i - NLESSONS].ask; }
static char const *lesson_title(int i) { return i < NLESSONS ? show_lessons[i].title : xq_solve_title(show_form_type(i - NLESSONS)); }

#define READ_REAL "CG100P.THM"          /* (the student's own theme) */
#define PLAYER_FILE show_file
#include "selftest_player.inc"

void os_wait_begin(void);               /* keywait.c */

//--- the bar over the status bar ---------------------------------------------------------------------------------------------

#define BAR (FR_Y + 24)
#define CAP_H 20
static int now_key = -1, now_mod = -1, says = -1;       /* the key shown, SHIFT or ALPHA pressed before it, what is said */
static bool lit, paused, over;          /* the key is going down; the end is reached */
static bool on_page;                    /* on the lesson's page: a white key with an outline */
static char const *over_says;           /* at the end, after the answer: what EXE does */

/* What is said beside the key: the lesson's own text, or in a question type's form what the lit row takes */
static char row_says[100];
static char const *said(void)
{
    if(show_mark->lesson >= NLESSONS) return *row_says ? row_says : NULL;
    return says < 0 ? NULL : TR(show_says[says]);
}

static void tri(int x, int y, int dir)  /* an arrow, 9 x 9: 0 up, 1 down, 2 left, 3 right */
{
    uint16_t c = lit ? OS_WHITE : OS_BLACK;
    for(int i = 0; i < 5; i++) {
        int a = 4 - i, b = 4 + i, d = 2 + i;
        if(dir == 0) drect(x + a, y + d, x + b, y + d, c);
        if(dir == 1) drect(x + a, y + 8 - d, x + b, y + 8 - d, c);
        if(dir == 2) drect(x + d, y + a, x + d, y + b, c);
        if(dir == 3) drect(x + 8 - d, y + a, x + 8 - d, y + b, c);
    }
}
static void box(int x, int y, int w, int h)
{
    uint16_t c = lit ? OS_WHITE : OS_BLACK;
    drect(x, y, x + w - 1, y, c);
    drect(x, y + h - 1, x + w - 1, y + h - 1, c);
    drect(x, y, x, y + h - 1, c);
    drect(x + w - 1, y, x + w - 1, y + h - 1, c);
}

/* A key with what is printed on it; only: its outline. Returns the x after it */
static int cap(int x, int y, int code, bool only)
{
    static struct { uint8_t code; char t[9]; } const legends[] = {
        { K_ON, "ON" }, { K_HOME, "HOME" }, { K_SETTINGS, "SETTINGS" }, { K_BACK, "BACK" }, { K_OK, "OK" }, { K_PGUP, "PAGE UP" }, { K_PGDOWN, "PAGE DN" },
        { K_SHIFT, "SHIFT" }, { K_ALPHA, "ALPHA" }, { K_VARIABLE, "VARIABLE" }, { K_CATALOG, "CATALOG" }, { K_TOOLS, "TOOLS" }, { K_DEL, "DEL" },
        { K_DIV, "\xb9" }, { K_COMMA, "," }, { K_EXP10, "\xa9" "10" }, { K_FORMAT, "FORMAT" }, { K_EXE, "EXE" }, { K_AC, "AC" }, { K_XTT, "x" },
        { K_SQRT, "\x86" }, { K_POW, "x" }, { K_SQUARE, "x\xe5\xc2" }, { K_EXP, "e" }, { K_SIN, "sin" }, { K_COS, "cos" }, { K_TAN, "tan" },
        { K_LPAR, "(" }, { K_RPAR, ")" }, { K_MUL, "\xa9" }, { K_PLUS, "+" }, { K_MINUS, "-" }, { K_DOT, "." } };
    static uint8_t const digits[] = { K_0, K_1, K_2, K_3, K_4, K_5, K_6, K_7, K_8, K_9 };
    char t[9] = "";
    for(unsigned i = 0; i < sizeof legends / sizeof *legends; i++) if(legends[i].code == code) strcpy(t, legends[i].t);
    for(int i = 0; i < 10; i++) if(digits[i] == code) t[0] = (char)('0' + i);
    bool raised = code == K_POW || code == K_EXP, root = code == K_SQRT;
    int tw = os_text_raw_width(OSF_NARROW, t), in = *t ? tw + (raised ? 7 : root ? 8 : 0) : code == K_FRAC ? 8 : 11, w = in + 10;
    if(w < 22) w = 22;
    bool was = lit;
    if(only) lit = true;                /* (its text is white, on the bar) */
    uint16_t face = only ? OS_BLACK : lit ? 0x001f : OS_WHITE, ink = lit ? OS_WHITE : OS_BLACK, edge = lit ? OS_WHITE : on_page ? OS_BLACK : face;
    int x1 = x + w - 1, y1 = y + CAP_H - 1, tx = x + (w - in) / 2;
    drect(x + 1, y, x1 - 1, y1, edge);
    drect(x, y + 1, x1, y1 - 1, edge);
    drect(x + 1, y + 1, x1 - 1, y1 - 1, face);
    if(*t) os_text_raw(tx, y + 2, OSF_NARROW, ink, t);
    if(raised) box(tx + tw + 2, y + 3, 5, 7);
    if(root) box(tx + tw + 1, y + 6, 6, 9);
    if(code == K_FRAC) { box(tx + 1, y + 2, 6, 7); drect(tx - 1, y + 10, tx + 8, y + 10, ink); box(tx + 1, y + 12, 6, 6); }
    if(code == K_UP || code == K_DOWN || code == K_LEFT || code == K_RIGHT)
        tri(tx + 1, y + 5, code == K_UP ? 0 : code == K_DOWN ? 1 : code == K_LEFT ? 2 : 3);
    if(code == K_PREVTAB || code == K_NEXTTAB) {
        bool r = code == K_NEXTTAB;
        drect(r ? tx + 10 : tx, y + 5, r ? tx + 10 : tx, y + 14, ink);
        drect(r ? tx : tx + 3, y + 9, r ? tx + 7 : tx + 10, y + 10, ink);
        tri(r ? tx : tx + 1, y + 5, r ? 3 : 2);
    }
    lit = was;
    return x + w;
}

/* EXE Your Turn: caps between words */
static int cap_text(int x, int y, int code, char const *t, uint16_t ink)
{
    x = cap(x, y, code, false) + 5;
    return os_text(x, y + 2, OSF_NARROW, ink, t) + 12;
}

/* a form's words where they don't fit: to the end of a sentence, or before a bracket or a comma outside one, or of a word */
static char const *short_said(char const *s, int room)
{
    static char t[sizeof row_says];
    int cut[3] = { 0, 0, 0 }, deep = 0, n = 0;
    while(s[n] && n < (int)sizeof t - 3) {
        char const *p = s + n;
        t[n] = 0;
        if(n && os_text_raw_width(OSF_NARROW, t) > room) break;
        int const i = !strncmp(p, ". ", 2) || !strncmp(p, "; ", 2) ? 0 : !strncmp(p, " (", 2) || !strncmp(p, ", ", 2) ? 1 : 2;
        if(!deep && (i < 2 || *p == ' ')) cut[i] = n;
        if(*p == '(') deep++;
        if(*p == ')' && deep) deep--;
        for(int k = show_two(p) ? 2 : 1; k--; n++) t[n] = s[n];
    }
    t[cut[0] ? cut[0] : cut[1] ? cut[1] : cut[2] ? cut[2] : n] = 0;
    return t;
}

static void bar(void)
{
    drect(0, 0, DWIDTH - 1, BAR - 1, OS_BLACK);
    int x = FR_X + 6, y = FR_Y + 2, right = FR_X + FR_W - 6;
    if(over && over_says) {
        lit = false;
        x = cap_text(x, y, K_EXE, over_says, OS_WHITE);
        cap_text(x, y, K_AC, "End", OS_WHITE);
        return;
    }
    if(!show_mark->turn) {              /* how fast, or standing still */
        if(paused) { drect(right - 9, y + 4, right - 7, y + 15, OS_WHITE); drect(right - 3, y + 4, right - 1, y + 15, OS_WHITE); right -= 16; }
        else for(int i = 0; i <= show_mark->speed; i++) {
            for(int k = 0; k < 5; k++) drect(right - 5 + k, y + 5 + k, right - 5 + k, y + 13 - k, OS_WHITE);
            right -= 7;
        }
        right -= 4;
    }
    if(now_mod >= 0) x = cap(x, y, now_mod, true) + 3;
    if(now_key >= 0) x = cap(x, y, now_key, false) + 8;
    char const *t = said();
    if(!t) return;
    osfont_t f = x + os_text_raw_width(OSF_MENU, t) <= right ? OSF_MENU : OSF_NARROW;
    if(f == OSF_NARROW && x + os_text_raw_width(f, t) > right) t = short_said(t, right - x);
    os_text_raw(x, f == OSF_MENU ? y + 1 : y + 2, f, OS_WHITE, t);
}

//--- the panel, and what was on it ---------------------------------------------------------------------------------------------

#define BAR_MAX 28
static uint16_t *under;                 /* the screen's own rows under the bar */
static bool late;                       /* drawn since the panel had it last */
static uint32_t sent;
static void live_line(uint16_t *px, int y)
{
    uint16_t const *v = gint_vram + DWIDTH * y;
    theme_shown(px, v, 0, DWIDTH, y);
}
static bool with_bar(void)
{
    if(!under && !(under = malloc(BAR_MAX * DWIDTH * 2))) return false;
    memcpy(under, gint_vram, (size_t)(BAR * DWIDTH * 2));
    bar();
    if(theme_cur) theme_frame();
    return true;
}
static void without_bar(void) { memcpy(gint_vram, under, (size_t)(BAR * DWIDTH * 2)); }
static void live(int rows)
{
    if(!with_bar()) return;
    panel_lines(live_line, 0, rows);
    without_bar();
    if(rows < DHEIGHT) return;
    late = false;
    sent = cg_ms();
}
/* (a plot sends every point: 25 pictures a second are enough, the last one is sent when the app waits for a key) */
void show_out(void)
{
    if((int)(cg_ms() - sent) < 40) { late = true; return; }
    live(DHEIGHT);
}

/* The screen at each key, for the step back: runs of one colour (0x8000 + n, colour) and what is none (n, then n colours) */
#define STEPS 80
#define STEPS_ROOM (512 * 1024)
static struct step { uint16_t *d; int n; } steps[STEPS];
static int nsteps, steps_size;
static uint16_t const *step_at;
static void step_drop(void)
{
    steps_size -= steps[0].n;
    free(steps[0].d);
    memmove(steps, steps + 1, sizeof *steps * (size_t)--nsteps);
}
static int pack_row(uint16_t *d, uint16_t const *p)
{
    int n = 0, x = 0;
    while(x < DWIDTH) {
        int r = 1;
        while(x + r < DWIDTH && p[x + r] == p[x]) r++;
        if(r > 2) { d[n++] = (uint16_t)(0x8000 | r); d[n++] = p[x]; x += r; continue; }
        int from = x;
        while(x < DWIDTH && !(x + 2 < DWIDTH && p[x] == p[x + 1] && p[x] == p[x + 2])) x++;
        d[n++] = (uint16_t)(x - from);
        memcpy(d + n, p + from, (size_t)(x - from) * 2);
        n += x - from;
    }
    return n;
}
static void step_keep(void)
{
    if(nsteps == STEPS) step_drop();
    uint16_t *line = malloc(DWIDTH * 2 + DWIDTH * 4), *d = NULL;
    if(!line || !with_bar()) { free(line); return; }
    for(int pass = 0; pass < 2; pass++) {
        int n = 0;
        for(int y = 0; y < DHEIGHT; y++) {
            live_line(line, y);
            int k = pack_row(line + DWIDTH, line);
            if(pass) memcpy(d + n, line + DWIDTH, (size_t)k * 2);
            n += k;
        }
        if(pass) { steps[nsteps++] = (struct step){ d, n * 2 }; steps_size += n * 2; break; }
        while(nsteps && steps_size + n * 2 > STEPS_ROOM) step_drop();
        while(!(d = malloc((size_t)n * 2)) && nsteps) step_drop();
        if(!d) break;
    }
    without_bar();
    free(line);
}
static void step_row(uint16_t *px, int y)
{
    (void)y;
    for(int x = 0; x < DWIDTH; ) {
        int n = *step_at++;
        if(n & 0x8000) { n &= 0x7fff; for(int i = 0; i < n; i++) px[x + i] = *step_at; step_at++; }
        else { memcpy(px + x, step_at, (size_t)n * 2); step_at += n; }
        x += n;
    }
}
static void step_show(int i) { step_at = steps[i].d; panel_lines(step_row, 0, DHEIGHT); }

//--- the student's keys --------------------------------------------------------------------------------------------------------

#define ALONE_MS 180000                 /* nobody there: back to CG100+, which dims and turns off as set */
#ifdef M2_HOST
int sim_show_wait(int ms);              /* the next key of the script, -1: ms went by */
#else
#include "usbflash.h"
static uint8_t down[12];
static int fresh(void)                  /* a key that has gone down since the last look */
{
    uint8_t now[12];
    int k = -1;
    keys_raw(now);
    for(int r = 0; r < 12; r++) {
        for(int b = 0; b < 8; b++) if((now[r] & ~down[r]) >> b & 1) k = r << 4 | (7 - b);
        down[r] = now[r];
    }
    return k;
}
#endif
static int wait_for(int ms)
{
#ifdef M2_HOST
    return sim_show_wait(ms);
#else
    uint32_t t0 = cg_ms();
    while(1) {
        cg_key_looks++;
        int k = fresh();
        if(st_ac || k == K_AC) return K_AC;
        if(k >= 0) return k;
        int gone = (int)(cg_ms() - t0);
        if(ms >= 0 && gone >= ms) return -1;
        if(gone > ALONE_MS || cg_usb_cable() == 1) return K_AC;
        cg_idle();
    }
#endif
}
static void end(void) { show_leave(SHOW_BACK); }

//--- the player --------------------------------------------------------------------------------------------------------------------

#define SPEEDS 4
static bool new_says;                   /* said for the first time with the next key */
enum { READ = -20 };                    /* something to read before it goes on */
static int coming(void)                 /* the next key; END; READ */
{
    if(show_mark->lesson >= NLESSONS) {
        char t[sizeof row_says];
        if(!xq_row_says(t, sizeof t)) *t = 0;
        if(strcmp(t, row_says)) { strcpy(row_says, t); new_says = *t; }
    }
    while(1) {
        if(typed && (!*at || *at == ' ')) typed = false;
        if(!again && !typed) {
            while(*at == ' ') at++;
            if(*at == '#') {            /* the key that opens an app from HOME */
                int a = atoi(++at);
                while(*at >= '0' && *at <= '9') at++;
                return home_app_key(a);
            }
            if(*at == '{') {
                if(new_says) return READ;
                says = atoi(at + 1);
                at = strchr(at, '}') + 1;
                new_says = true;
                continue;
            }
        }
        return next();
    }
}
static int took_ms(bool word)           /* how long a key is shown before it goes down */
{
    static uint16_t const base[SPEEDS] = { 2400, 1400, 800, 350 };
    int t = base[show_mark->speed];
    if(new_says && said()) t += base[show_mark->speed] * (int)strlen(said()) / 24;     /* (time to read it) */
    else if(word) t = t * 2 / 3;
    return t;
}

/* The student's keys while it goes on by itself. true: the key is due */
static int seen;                        /* the step on the panel: nsteps - 1 is the screen as it is */
static bool go_on(int ms)
{
    seen = nsteps - 1;
    while(1) {
        int k = wait_for(paused ? -1 : ms);
        if(k == -1) return true;
        if(k == K_AC || k == K_BACK || k == K_HOME) end();
        int was = seen;
        if(k == K_LEFT && seen > 0) { paused = true; seen--; }
        else if(k == K_LEFT) paused = true;
        else if(k == K_RIGHT) { if(seen >= nsteps - 1) return paused = true; seen++; }
        else if(k == K_EXE || k == K_OK) { if(over) return true; paused = !paused; seen = nsteps - 1; }
        else if(k == K_PLUS && show_mark->speed < SPEEDS - 1) show_mark->speed++;
        else if(k == K_MINUS && show_mark->speed) show_mark->speed--;
        else continue;
        if(seen < nsteps - 1) step_show(seen);
        else if(was != seen) live(DHEIGHT);
        else live(BAR);
    }
}

static bool word;                       /* the key before typed a digit too */
static int shown(void)
{
    int k;
    while((k = coming()) == READ) {
        now_key = -1;
        live(DHEIGHT);
        step_keep();
        go_on(took_ms(false) * 2);
        new_says = false;
    }
    if(k == END) {
        now_key = -1;
        over = true;
        lit = false;
        live(DHEIGHT);
        step_keep();
        over_says = NULL;
        bool on = go_on(took_ms(false) + 2500);
        paused = false;
        if(on) { over_says = "Your Turn"; live(BAR); }
        while(1) {
            int e = wait_for(-1);
            if(e == K_EXE || e == K_OK) { show_mark->turn = 1; show_leave(SHOW_GO); }
            if(e == K_AC || e == K_BACK || e == K_HOME) end();
            if(e == K_LEFT) { over_says = NULL; live(DHEIGHT); paused = true; go_on(-1); over_says = "Your Turn"; paused = false; live(DHEIGHT); }
        }
    }
    now_key = k;
    live(DHEIGHT);
    step_keep();
    bool digit = typed;
    go_on(took_ms(word && digit));
    word = digit;
    lit = true;
    live(BAR);
    wait_for(show_mark->speed == SPEEDS - 1 ? 60 : 140);
    lit = false;
    return k;
}

#define STUCK_MS 9000
static int asked(void)                  /* Your Turn: the key once it is the right one */
{
    int k, early = -1;                  /* (pressed before all has been read) */
    now_key = -1;
    while((k = coming()) == READ) {
        live(DHEIGHT);
        if((early = wait_for(3000)) == K_AC) end();
        new_says = false;
    }
    if(k == END) {
        over = true;
        live(DHEIGHT);
        int e = wait_for(4000);
        if(e < 0) { over_says = "Done"; live(BAR); wait_for(-1); }
        end();
    }
    live(DHEIGHT);
    while(1) {
        int e = early >= 0 ? early : wait_for(now_key < 0 ? STUCK_MS : -1);
        early = -1;
        if(e == K_AC) end();
        if(e == k || (e == K_OK && k == K_EXE) || (e == K_EXE && k == K_OK)) return k;
        if(now_key < 0) { now_key = k; live(BAR); }         /* another key, or none: which one it is */
    }
}

int show_key(int ms)
{
    (void)ms;
    int k = os_home_forced();
    if(k < 0) k = work_back();
    if(k >= 0) return k;
    os_wait_begin();
    while(1) {
        cg_key_looks++;
        k = os_key_handed();
        if(k < 0) {
            k = show_mark->turn ? asked() : shown();
            new_says = false;
            now_mod = k == K_SHIFT || k == K_ALPHA ? k : -1;
#ifdef M2_HOST
            void sim_show_log(int k);
            sim_show_log(k);
#endif
        }
        m2_blink_key();
        k = os_key_filter(k);
        if(k == K_SWALLOWED) { os_wait_begin(); continue; }
        return k;
    }
}

/* A question type's lesson begins in its form */
void show_open(void)
{
    if(show_mark->lesson < NLESSONS) return;
    os_home_nest(true);
    xq_solve_only(show_form_type(show_mark->lesson - NLESSONS));
    os_home_nest(false);
}

void show_begin(void)
{
    at = lesson_keys(show_mark->lesson);
#ifndef M2_HOST
    keys_raw(down);                     /* (EXE is still down) */
    st_ac = false;
#endif
}

//--- the pages -----------------------------------------------------------------------------------------------------------------------

extern bopti_image_t img_sys_status;
static int page_of, page_sel;
#define ROW_Y 124
static void draw_page(void)
{
    os_clear();
    os_status(&img_sys_status);
    os_text(FR_X, FR_Y + 24, OSF_MATH, 0x001f, lesson_title(page_of));
    char const *p = TR(lesson_ask(page_of));
    for(int i = 0; *p; i++) {
        char t[64];
        int const len = (int)(show_break(p) - p), n = len < (int)sizeof t ? len : (int)sizeof t - 1;
        memcpy(t, p, (size_t)n);
        t[n] = 0;
        os_text(FR_X + 8, FR_Y + 50 + 18 * i, OSF_MENU, OS_BLACK, t);
        p += len + (p[len] == '\n');
    }
    for(int i = 0; i < 2; i++) {
        int y = FR_Y + ROW_Y + 24 * i;
        if(page_sel == i) {
            drect(FR_X, y, FR_X + list_end(false), y + 23, OS_BLACK);
            theme_sel_rect(FR_X, y, FR_X + list_end(false), y + 23);
        }
        os_text(FR_X + 18, y, OSF_MATH, page_sel == i ? OS_WHITE : OS_BLACK, i ? "Your Turn" : "Show Me");
    }
    int x = FR_X + 6, y = FR_Y + 184;
    on_page = true;
    if(!page_sel) {
        x = cap_text(x, y, K_EXE, "Pause", OS_BLACK);
        x = cap(x, y, K_LEFT, false) + 1;
        x = cap_text(x, y, K_RIGHT, "Step", OS_BLACK);
        x = cap(x, y, K_MINUS, false) + 1;
        x = cap_text(x, y, K_PLUS, "Speed", OS_BLACK);
    }
    cap_text(x, y, K_AC, "End", OS_BLACK);
    on_page = false;
}

static void start(int lesson, int turn, void const *typed_in, int n)
{
#ifndef M2_HOST
    if(!st_can()) { popup_message("Install CG100+ again with the", "newest Casio Unlocked first.", draw_page); return; }
    if(cg_usb_cable() == 1 || cg_remote_open()) { popup_message("Take the USB cable out first.", "", draw_page); return; }
#endif
    if(lesson >= NLESSONS && (!typed_in || n > SHOW_FORM_MAX)) { popup_message("Too much is typed in this form", "to keep it. Clear some first.", draw_page); return; }
    show_mark_t *m = calloc(1, sizeof *m);
    if(!m) return;
    m->lesson = (int16_t)lesson;
    m->turn = (uint8_t)turn;
    m->speed = 1;
    m->bright = (uint8_t)(os_backlight > 0 ? os_backlight : 0);
    if(typed_in) { memcpy(m->form, typed_in, (size_t)n); m->n = (uint16_t)n; }
    os_save_leaving();
    show_mark = m;
    show_leave(SHOW_GO);
}

static bool page(int lesson, void const *typed_in, int n)
{
    page_of = lesson;
    while(1) {
        draw_page();
        dupdate();
        int k = key_wait();
        if(k == K_HOME) return true;
        if(k == K_BACK || k == K_LEFT || k == K_AC) return false;
        if(k == K_UP || k == K_DOWN) page_sel = list_step(k, page_sel, 2);
        if(k == K_OK || k == K_EXE) start(lesson, page_sel, typed_in, n);
    }
}
bool show_page(int lesson) { page_sel = 0; return lesson >= 0 && lesson < NLESSONS && page(lesson, NULL, 0); }
bool show_form(int t, void const *typed_in, int n)
{
    int i = show_form_of(t);
    page_sel = 0;
    return i >= 0 && page(NLESSONS + i, typed_in, n);
}

static void no_page(void) { os_clear(); os_status(&img_sys_status); }
bool show_list(void)
{
    static int sel;
    popitem_t it[NLESSONS];
    for(int i = 0; i < NLESSONS; i++) it[i] = (popitem_t){ show_lessons[i].title, 0, 0 };
    while(1) {
        int r = popup_list_own("Show Me", it, NLESSONS, sel, no_page);
        if(r < 0) return popup_exit_key == K_HOME;
        sel = r;
        if(show_page(r)) return true;
    }
}

/* the start after a lesson: its page again, Your Turn lit if that is what comes next; of a question type: its form as it was */
void show_back(void)
{
    show_mark_t *m = show_mark;
    show_mark = NULL;
    if(!m) return;
    page_sel = m->turn ? 0 : 1;
    int i = m->lesson - NLESSONS;
    if(i < 0) page(m->lesson, NULL, 0);
    else if(!page(m->lesson, m->form, m->n)) xq_solve_with(show_form_type(i), m->form, m->n);
    free(m);
}
