/* E-CON5 (CG100+, the + only), drawn after CASIO's E-CON5 for its CLAB data logger: the same two tabs (Preparation,
   Analysis), top screen with a row for each channel, Measurement Method page, custom sensors with calibration, graph,
   table and menus. The box here is an ESP32 on the 3-pin port (econ_esp32/econ_esp32.ino, docs/ECON5.md): each of the
   three rows is any channel number of the box's; a custom sensor is a file <name>.g4c (from the box's value x to the
   shown one, its quantity and unit). In a part of its own (.CGECON.CGP): opened from HOME's E-CON5 cell. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "apps.h"
#include "conic.h"
#include "csvio.h"
#include "econ_fs.h"
#include "econ_link.h"
#include "eqapp.h"
#include "eval.h"
#include "gt.h"
#include "lang.h"
#include "lines.h"
#include "math2d.h"
#include "os.h"
#include "osfont.h"
#include "theme.h"
#include "vars.h"
#include "../econ_esp32/econ_core.h"

#define NAME_MAX_ (FILE_NAME_MAX - 4)
#define FILES_MAX 64
#define LIVE_MS  500                /* the values on the top screen */
#define QUIET_MS 120000             /* no key for so long: no more asking, so that Auto Power Off comes */
#define BLUE     0x001f
#define RED      0xf800
#define GREY     0x8410
#define HEAD_ON  0x037c             /* the table's headers, as Casio's: the lit column, the others */
#define HEAD_OFF 0x967f
#define GRID     0xdefb
#define FAINT    0xbdf7

enum { CH_VOLT, CH_FILE };
typedef struct {
    uint8_t kind, digits, style, color;     /* style: Dot 7, Dot 5, Dot 3, Mark, Line */
    uint16_t num;                           /* the box's channel */
    double offset;                          /* added to the value (Edit Value) */
    double ymin, ymax;                      /* the graph's (NAN: fitted) */
    char name[NAME_MAX_ + 1];               /* the custom sensor's file */
} chan_t;

enum { CV_LINEAR, CV_QUADRATIC, CV_LN, CV_FX };
typedef struct {
    char q[10], unit[10];           /* Casio's codes, at most 8 bytes */
    uint8_t conv, digits;
    double co[3];                   /* a, b, c */
    char f[120];                    /* CV_FX: for the evaluator */
    uint8_t ex[160];                /* ... and as typed (vars_pack_expr); exn 0: from a PC */
    int exn;
} sensor_t;

enum { T_NONE, T_CH1, T_CH2, T_CH3, T_OK, T_COUNT };
enum { U_MSEC, U_SEC, U_MIN, U_HOUR };
static struct {
    chan_t ch[EC_COLS];
    uint8_t type;                   /* 0: time-based, 1: manual */
    uint8_t unit, trig, dir, list;  /* dir: 0 up, 1 down, 2 both; list: the first one, 1 up */
    uint16_t n, n_manual, countdown;
    double secs, level;
} S;
static sensor_t sen[EC_COLS];

/* the samples of the last measurement: x is t in seconds, or n */
static float *t_data, *v_data[EC_COLS];
static int have, room;
static uint8_t data_on;             /* the channels in it, as bits */
static bool data_manual;

static bool box_on;                 /* the sensor box answered */
static uint32_t box_min;
static double live[EC_COLS];        /* what the box read last; NAN: nothing */
static bool inited, go_home;

static char const *const units[] = { "\x9c" "C", "K", "\x9c" "F", "V", "mV", "A", "mA", "Pa", "kPa", "N", "m", "cm", "m/s", "lux", "%", "pH", "Hz", "dB", "ppm" };
#define UNITS (int)(sizeof units / sizeof *units)
static char const *const style_name[5] = { "Dot 7", "Dot 5", "Dot 3", "Mark", "Line" };
static char const *const colour_name[7] = { "\x03" "0Black", "\x03" "1Blue", "\x03" "2Red", "\x03" "3Magenta",
                                            "\x03" "4Green", "\x03" "5Cyan", "\x03" "6Yellow" };
static char const *const conv_name[4] = { "y=ax+b", "y=ax\xe5\xc2+bx+c", "y=a\xe5\x8d" "ln(x)+b", "y=f(x)" };

void os_awake(void);            /* keywait.c */

//--- the sensor box --------------------------------------------------------------------------------------------

/* one question, its answer in r; the port is open */
static bool ask(char const *q, char *r, int size)
{
    for(int attempt = 0; attempt < 2; attempt++) {
        link_send(q);
        int n = link_recv(r, size, 80);
        if(n > 0 && strcmp(r, "ERR sum")) return true;
        if(!n) return false;            /* nothing at all: not plugged in, no second wait */
    }
    return false;
}

static int wire_ch(int c) { return S.ch[c].num; }

static double unpack_value(int32_t v) { return v == EC_NONE ? NAN : v / 1000.0; }

/* "R", its answer into live; the port is open */
static bool read_now(void)
{
    char q[40], r[EC_LINE];
    int32_t v[EC_COLS];
    snprintf(q, sizeof q, "R %d %d %d", wire_ch(0), wire_ch(1), wire_ch(2));
    if(!ask(q, r, sizeof r) || r[0] != 'V' || ec_nums(r + 1, v, EC_COLS) != EC_COLS) return false;
    for(int c = 0; c < EC_COLS; c++) live[c] = unpack_value(v[c]);
    return true;
}

/* is it there, and what does it read now */
static bool box_read(void)
{
    char r[EC_LINE];
    int32_t v[2];
    bool ok = link_begin();
    if(ok && !box_on) {
        ok = ask("?", r, sizeof r) && !strncmp(r, "ECON 2 ", 7) && ec_nums(r + 7, v, 1) == 1;
        if(ok) box_min = (uint32_t)v[0];
    }
    if(ok) ok = read_now();
    link_end();
    box_on = ok;
    if(!ok) for(int c = 0; c < EC_COLS; c++) live[c] = NAN;
    return ok;
}

//--- sensors ---------------------------------------------------------------------------------------------------

/* the box's value x as the sensor shows it; false: it has none there */
static bool apply(sensor_t const *s, double x, double *out)
{
    switch(s->conv) {
    case CV_LINEAR: *out = s->co[0] * x + s->co[1]; return true;
    case CV_QUADRATIC: *out = (s->co[0] * x + s->co[1]) * x + s->co[2]; return true;
    case CV_LN: if(x <= 0) return false; *out = s->co[0] * log(x) + s->co[1]; return true;
    }
    if(!s->f[0]) { *out = x; return true; }
    value_t was = ev_vars[26];
    ev_vars[26] = ev_real(x);
    bool ok = ev_value(s->f, out);
    ev_vars[26] = was;
    return ok;
}

static bool channel_value(int c, double x, double *out)
{
    if(isnan(x) || !apply(&sen[c], x, out)) return false;
    *out += S.ch[c].offset;
    return true;
}

/* a value with so many places, its last noughts gone, as CASIO shows one */
static void value_text(double v, int digits, char *out, int size)
{
    if(isnan(v)) { snprintf(out, size, "-"); return; }
    double m = pow(10, digits), r = round(v * m) / m;
    if(r == 0) r = 0;               /* (not -0) */
    ev_num_text(r, 10, '-', out, size);
}
static void number_text(double v, char *out, int size) { ev_num_text(v, 6, '-', out, size); }

/* in the file a unit is UTF-8, on the screen Casio's codes: the degree sign and a squared */
static void unit_convert(char const *in, char *out, int size, bool to_casio)
{
    static char const *const map[][2] = { { "\xc2\xb0", "\x9c" }, { "\xc2\xb2", "\xe5\xc2" }, { "\xc2\xb3", "\xe5\xc3" } };
    int n = 0;
    while(*in && n < size - 3) {
        int k;
        for(k = 0; k < 3; k++) if(!strncmp(in, map[k][!to_casio ? 1 : 0], strlen(map[k][!to_casio ? 1 : 0]))) break;
        if(k < 3) {
            char const *to = map[k][to_casio ? 1 : 0];
            in += strlen(map[k][to_casio ? 0 : 1]);
            while(*to) out[n++] = *to++;
        }
        else out[n++] = *in++;
    }
    out[n] = 0;
}

/* "T(°C)": a channel's axis, table head and list name */
static void label(int c, char *out, int size)
{
    sensor_t const *s = &sen[c];
    if(s->q[0] && s->unit[0]) snprintf(out, size, "%s(%s)", s->q, s->unit);
    else snprintf(out, size, "%s", s->q[0] ? s->q : s->unit);
}
static void ch_name(int c, char *out, int size) { snprintf(out, size, "CH%d", S.ch[c].num); }

static void sensor_volt(sensor_t *s)
{
    memset(s, 0, sizeof *s);
    s->conv = CV_LINEAR;
    s->co[0] = 1;
    s->digits = 2;
    strcpy(s->q, "V");
    strcpy(s->unit, "V");
}

static void file_of(char const *name, char const *ending, char *path) { snprintf(path, FILE_NAME_MAX + 1, "%s.%s", name, ending); }

/* a .g4c: "G4C1", then lines key=text (unit and q in UTF-8). One without conv= is f(x) */
static bool sensor_load(char const *name, sensor_t *s)
{
    char path[FILE_NAME_MAX + 1], b[700];
    file_of(name, "g4c", path);
    int n = econ_read(path, b, sizeof b - 1);
    if(n < 4 || strncmp(b, "G4C1", 4)) return false;
    b[n] = 0;
    memset(s, 0, sizeof *s);
    s->conv = CV_FX;
    s->digits = 2;
    for(char *p = b; p && *p; ) {
        char *end = strchr(p, '\n');
        if(end) *end = 0;
        int len = strlen(p);
        if(len && p[len - 1] == '\r') p[len - 1] = 0;
        char *v = strchr(p, '=');
        if(v) {
            *v++ = 0;
            if(!strcmp(p, "unit")) unit_convert(v, s->unit, sizeof s->unit, true);
            else if(!strcmp(p, "q")) unit_convert(v, s->q, sizeof s->q, true);
            else if(!strcmp(p, "f")) snprintf(s->f, sizeof s->f, "%s", v);
            else if(!strcmp(p, "conv")) s->conv = v[0] >= '0' && v[0] <= '3' ? v[0] - '0' : CV_FX;
            else if(!strcmp(p, "digits")) s->digits = v[0] >= '0' && v[0] <= '7' ? v[0] - '0' : 2;
            else if(!p[1] && p[0] >= 'a' && p[0] <= 'c') ev_value(v, &s->co[p[0] - 'a']);
            else if(!strcmp(p, "e"))
                for(char const *h = v; h[0] && h[1] && s->exn < (int)sizeof s->ex; h += 2) {
                    int hi = ec_hex(h[0]), lo = ec_hex(h[1]);
                    if(hi < 0 || lo < 0) break;
                    s->ex[s->exn++] = (uint8_t)(hi << 4 | lo);
                }
        }
        p = end ? end + 1 : NULL;
    }
    return true;
}

static bool sensor_save(char const *name, sensor_t const *s)
{
    char path[FILE_NAME_MAX + 1], b[700], unit[24], q[24], co[3][32];
    file_of(name, "g4c", path);
    unit_convert(s->unit, unit, sizeof unit, false);
    unit_convert(s->q, q, sizeof q, false);
    for(int i = 0; i < 3; i++) ev_num_text(s->co[i], 10, '-', co[i], sizeof co[i]);
    int n = snprintf(b, sizeof b, "G4C1\nq=%s\nunit=%s\ndigits=%d\nconv=%d\na=%s\nb=%s\nc=%s\nf=%s\ne=",
                     q, unit, s->digits, s->conv, co[0], co[1], co[2], s->f);
    for(int i = 0; i < s->exn && n < (int)sizeof b - 4; i++) n += snprintf(b + n, sizeof b - n, "%02X", s->ex[i]);
    b[n++] = '\n';
    return econ_write(path, b, n) == 0;
}

/* a channel's sensor as its setting says (a file that has gone: the voltage) */
static void channel_load(int c)
{
    if(S.ch[c].kind != CH_FILE || !sensor_load(S.ch[c].name, &sen[c])) {
        S.ch[c].kind = CH_VOLT;
        sensor_volt(&sen[c]);
    }
}

/* the files with an ending, their names without it; how many */
static int file_names(char const *pattern, char (*names)[NAME_MAX_ + 1])
{
    file_find_t *f = calloc(FILES_MAX, sizeof *f);
    if(!f) return 0;
    int got = econ_find(pattern, f, FILES_MAX), n = 0;
    for(int i = 0; i < got; i++) {
        int len = strlen(f[i].name) - 4;
        if(f[i].folder || f[i].cut || len < 1 || f[i].name[0] == '.') continue;
        memcpy(names[n], f[i].name, len);
        names[n++][len] = 0;
    }
    free(f);
    return n;
}

//--- kept settings ---------------------------------------------------------------------------------------------

static void pack(void)
{
    vpack_t w;
    vp_begin(&w, 2);
    for(int c = 0; c < EC_COLS; c++) {
        chan_t const *h = &S.ch[c];
        vp_u8(&w, h->kind); vp_u8(&w, h->digits); vp_u8(&w, h->style); vp_u8(&w, h->color); vp_u16(&w, h->num);
        vp_d(&w, h->offset); vp_d(&w, h->ymin); vp_d(&w, h->ymax); vp_text(&w, h->name);
    }
    vp_u8(&w, S.type); vp_u8(&w, S.unit); vp_u8(&w, S.trig); vp_u8(&w, S.dir); vp_u8(&w, S.list);
    vp_u16(&w, S.n); vp_u16(&w, S.n_manual); vp_u16(&w, S.countdown);
    vp_d(&w, S.secs); vp_d(&w, S.level);
    vp_end(&w, VA_APP_ECON);
}

static void defaults(void)
{
    static uint8_t const colour[EC_COLS] = { 2, 4, 1 };     /* red, green, blue */
    memset(&S, 0, sizeof S);
    for(int c = 0; c < EC_COLS; c++)
        S.ch[c] = (chan_t){ .digits = 2, .style = 1, .color = colour[c], .num = c + 1, .ymin = NAN, .ymax = NAN };
    S.unit = U_SEC; S.secs = 10; S.n = 11; S.n_manual = 10; S.countdown = 10; S.dir = 2; S.level = 1; S.list = 1;
}

/* the kept record into S; false: none, or not one of these */
static bool unpack_record(void)
{
    vread_t r;
    if(!vr_begin(&r, VA_APP_ECON, 2)) return false;
    __typeof__(S) t = S;
    for(int c = 0; c < EC_COLS; c++) {
        chan_t *h = &t.ch[c];
        h->kind = vr_u8(&r); h->digits = vr_u8(&r); h->style = vr_u8(&r); h->color = vr_u8(&r); h->num = vr_u16(&r);
        h->offset = vr_d(&r); h->ymin = vr_d(&r); h->ymax = vr_d(&r); vr_text(&r, h->name, sizeof h->name);
        if(h->kind > CH_FILE || h->digits > 7 || h->style > 4 || h->color >= POPUP_COLOURS) return false;
    }
    t.type = vr_u8(&r); t.unit = vr_u8(&r); t.trig = vr_u8(&r); t.dir = vr_u8(&r); t.list = vr_u8(&r);
    t.n = vr_u16(&r); t.n_manual = vr_u16(&r); t.countdown = vr_u16(&r);
    t.secs = vr_d(&r); t.level = vr_d(&r);
    if(!vr_done(&r) || t.type > 1 || t.unit > U_HOUR || t.trig > T_COUNT || t.dir > 2 || t.n < 2 || t.n > EC_MAX
       || t.n_manual < 1 || t.n_manual > EC_MAX || t.list < 1 || t.list > VARS_LISTS - EC_COLS || !(t.secs > 0)) return false;
    S = t;
    return true;
}

static void unpack(void)
{
    defaults();
    unpack_record();
    for(int c = 0; c < EC_COLS; c++) { channel_load(c); live[c] = NAN; }
}

//--- drawing ---------------------------------------------------------------------------------------------------

static void px(int x, int y, uint16_t c) { if(x >= 0 && x < FR_W && y >= 0 && y < FR_H) gint_vram[DWIDTH * (FR_Y + y) + FR_X + x] = c; }
static void bar(int x0, int y0, int x1, int y1, uint16_t c) { drect(FR_X + x0, FR_Y + y0, FR_X + x1, FR_Y + y1, c); }
static int put(int x, int y, osfont_t f, uint16_t c, char const *s) { return os_text_raw(FR_X + x, FR_Y + y, f, c, s) - FR_X; }
static int width(osfont_t f, char const *s) { return os_text_raw_width(f, s); }
static void put_right(int x, int y, osfont_t f, uint16_t c, char const *s) { put(x - width(f, s), y, f, c, s); }
static void put_mid(int x, int y, osfont_t f, uint16_t c, char const *s) { put(x - width(f, s) / 2, y, f, c, s); }

/* a new screen with its status bar: the battery, and what OK does or what the row is */
static void begin(char const *hint)
{
    os_clear();
    os_status(&img_status_list);
    bar(28, 0, FR_W - 1, 22, OS_BLACK);
    if(hint) put(at_mid_x(40), 3, OSF_MENU, OS_WHITE, hint);
}

/* Preparation | Analysis, the one shown lit: the OS's own bar. (A bar drawn here had white gaps: the themes, which look for a black bar with a
   white tab, lit the wrong tab) */
static void tabs(int which)
{
    eq_tab_bar(which ? TB_RESULT : TB_EDITOR);
    conic_tab_words(which, "Preparation", "Analysis");
}

static void chevron(int x, int y, uint16_t c)
{
    for(int i = 0; i < 6; i++) { bar(x + i, y + i, x + i + 1, y + i, c); bar(x + i, y + 10 - i, x + i + 1, y + 10 - i, c); }
}
static void pencil(int x, int y, uint16_t c)
{
    for(int i = 0; i < 9; i++) bar(x + i + 1, y + 11 - i - 2, x + i + 3, y + 11 - i - 2, c);
    bar(x, y + 10, x + 2, y + 11, c);
    bar(x + 11, y, x + 13, y + 1, c);
}
/* the circle with three dots at a lit row that has a TOOLS menu */
static void more(int x, int y)
{
    static uint8_t const half[8] = { 3, 5, 6, 7, 7, 7, 8, 8 };
    for(int i = 0; i < 16; i++) { int h = half[i < 8 ? i : 15 - i]; bar(x + 8 - h, y + i, x + 8 + h - 1, y + i, OS_WHITE); }
    for(int k = 0; k < 3; k++) bar(x + 3 + 4 * k, y + 7, x + 4 + 4 * k, y + 8, OS_BLACK);
}
static void lit_row(int y, int end)
{
    bar(2, y, end, y + 23, OS_BLACK);
    theme_sel_rect(FR_X + 2, FR_Y + y, FR_X + end, FR_Y + y + 23);
}
/* a file, as the OS's lists show one */
static void file_icon(int x, int y, uint16_t c)
{
    bar(x, y, x + 9, y + 1, c); bar(x, y + 15, x + 12, y + 16, c); bar(x, y, x + 1, y + 15, c); bar(x + 11, y + 3, x + 12, y + 15, c);
    for(int i = 0; i < 3; i++) px(x + 9 + i, y + 1 + i, c);
    bar(x + 4, y + 7, x + 5, y + 12, c); bar(x + 4, y + 11, x + 9, y + 12, c);
}
static void title(char const *t) { put(2, 24, OSF_MATH, BLUE, t); }
static void scrollbar(int n, int top, int shown, int y0, int y1)
{
    if(n <= shown) return;
    int t = y0 + (y1 - y0) * top / n, e = y0 + (y1 - y0) * (top + shown) / n, x = at_right(378);
    bar(x, t, x + 1, e, OS_BLACK);
}
/* "Label      :value", the Measurement Method, Properties and Graph View rows */
#define COLON 164
static void field(int y, char const *l, char const *v, bool lit, char mark, bool grey)
{
    uint16_t fg = lit ? OS_WHITE : grey ? GREY : OS_BLACK;
    if(lit) lit_row(y, at_right(375));
    int end = put(2, y, OSF_MATH, fg, l);
    if(v) {
        put(at_mid_x(COLON) > end ? at_mid_x(COLON) : end + 2, y, OSF_MATH, fg, ":");
        put((at_mid_x(COLON) > end ? at_mid_x(COLON) : end + 2) + 18, y, OSF_MATH, fg, v);
    }
    if(lit && mark == '>') chevron(at_right(367), y + 6, fg);
    if(lit && mark == 'e') pencil(at_right(358), y + 5, fg);
}

//--- asking for things ------------------------------------------------------------------------------------------

static void (*ask_behind)(void);
static int digit_of(int k)
{
    static int const keys[10] = { K_0, K_1, K_2, K_3, K_4, K_5, K_6, K_7, K_8, K_9 };
    for(int d = 0; d < 10; d++) if(k == keys[d]) return d;
    return -1;
}
static bool starts_number(int k) { return digit_of(k) >= 0 || k == K_DOT || k == K_MINUS; }

static void expr_put(expr_t *e, double v)
{
    cursor_t c = { e, 0 };
    char t[24];
    number_text(v, t, sizeof t);
    for(char const *p = t; *p; p++) m2_insert_char(&c, *p == '-' ? 0x87 : *p);
}

/* a number typed in its row, over the value there: the row's value from x, y; draw draws the screen. EXE or OK takes it */
static bool edit_row(void (*draw)(void), int x, int y, double *v, double lo, double hi, int first)
{
    expr_t *e = m2_new(NULL, 0, false);
    if(!e) return false;
    bool fresh = first < 0, ok = false;
    if(fresh) expr_put(e, *v);
    cursor_t c = { e, e->n };
    if(first >= 0) keypad_type(&c, first);
    while(1) {
        draw();
        bar(x, y, at_right(375), y + 23, OS_WHITE);
        m2_clip_x(FR_X + x, FR_X + at_right(375));
        m2_draw(e, FR_X + x, FR_Y + y - 2, &c);
        m2_clip_x(0, DWIDTH - 1);
        dupdate();
        int k = key_wait();
        if(k == K_HOME) { go_home = true; break; }
        if(k == K_BACK) break;
        if(k == K_EXE || k == K_OK) {
            if(m2_empty(e)) break;
            char a[64];
            double value;
            m2_to_ascii(e, a, sizeof a);
            if(!ev_value(a, &value)) popup_message("Syntax ERROR", NULL, draw);
            else if(value < lo || value > hi) popup_message("Out of Domain", NULL, draw);
            else { *v = value; ok = true; break; }
            continue;
        }
        if(k == K_AC || (fresh && starts_number(k))) { m2_clear(e); c = (cursor_t){ e, 0 }; }
        if(k != K_SHIFT && k != K_ALPHA) fresh = false;
        if(k != K_AC) keypad_type(&c, k);
    }
    keypad_mod_clear();
    m2_free(e);
    return ok;
}

/* the box "label:" with a number in it, as CASIO asks for one */
static double ask_v;
static char const *ask_label;
static void ask_draw(void)
{
    ask_behind();
    bar(at_mid_x(33), 71, at_mid_x(351), 154, OS_BLACK);
    bar(at_mid_x(35), 73, at_mid_x(349), 152, OS_WHITE);
    put(at_mid_x(50), 82, OSF_MENU, OS_BLACK, ask_label);
    bar(at_mid_x(160), 143, at_mid_x(334), 143, OS_BLACK);
}
static bool ask_number(char const *what, double *v, double lo, double hi)
{
    ask_label = what;
    ask_v = *v;
    bool ok = edit_row(ask_draw, at_mid_x(160), 117, &ask_v, lo, hi, -1);
    if(ok) *v = ask_v;
    return ok;
}

static bool ask_yes(char const *q, char const *yes, char const *no)
{
    char const *const it[2] = { yes, no };
    return popup_ask(q, it, 2, ask_behind) == 0;
}

/* one of n choices, now's ticked; -1: none taken */
static int choose(char const *head, char const *const *names, int n, int now, void (*behind)(void))
{
    static popitem_t it[24];            /* (not on the heap: it points into this part, which can go) */
    for(int i = 0; i < n; i++) it[i] = (popitem_t){ names[i], NULL, POP_CHECK_ANY | (i == now ? POP_CHECK : 0) };
    return popup_list(head, it, n, now < 0 ? 0 : now, behind);
}
/* a menu; chev: the bits of the rows that open another */
static int menu(char const *head, char const *const *names, int n, unsigned chev, void (*behind)(void))
{
    static popitem_t it[8];
    for(int i = 0; i < n; i++) it[i] = (popitem_t){ names[i], NULL, chev >> i & 1 ? POP_CHEVRON : 0 };
    return popup_list(head, it, n, 0, behind);
}

/* lines in a box with OK under them */
static char info_line[8][48];
static int info_n;
static char const *info_at(int i) { return info_line[i]; }
static void info_show(void (*behind)(void)) { popup_lines(info_at, info_n, 0, behind); }
#define INFO(...) snprintf(info_line[info_n++], sizeof info_line[0], __VA_ARGS__)

static char const *const wiring_lines[] = {
    "Measure the calculator's", "TX first: 3.3 V at most.",
    "2.5 mm plug:", "Sleeve: GND",
    "Ring: calculator sends,", "  1k to the box's RX",
    "Tip: calculator listens,", "  1k to the box's TX",
    "Pins: 0 to 3.3 V only",
};
static char const *wiring_line(int i) { return TR(wiring_lines[i]); }
static void wiring_help(void (*behind)(void))
{
    info_n = 0;
    popup_lines(wiring_line, sizeof wiring_lines / sizeof *wiring_lines, 0, behind);
}

//--- the sensor list and a custom sensor's pages ---------------------------------------------------------------

static sensor_t edit;
static char edit_name[NAME_MAX_ + 1];
static int edit_ch;

static void grey_note(char const *t) { put_mid(at_mid_x(192), 100, OSF_MATH, FAINT, TR(t)); }

/* a line typed in a panel over the screen: label, what it holds now. false: BACK */
static bool ask_expr(char const *label, expr_t *e, int first)
{
    cursor_t c = { e, e->n };
    if(first >= 0) keypad_type(&c, first);
    key_wait_release();
    bool once = true, taken = false;
    while(1) {
        popup_under(ask_behind, &once);
        popup_frame(53, 132);
        os_text(OS_X + 40, OS_Y + 67, OSF_MENU, OS_BLACK, label);
        for(int x = 32; x <= 344; x += 2) gint_vram[DWIDTH * (OS_Y + 108) + OS_X + x] = OS_BLACK;
        int w, up, down;
        m2_measure(e, &w, &up, &down);
        m2_clip_x(OS_X + 36, OS_X + 344);
        m2_draw(e, w > 296 ? OS_X + 340 - w : OS_X + 40, OS_Y + 144, &c);
        m2_clip_x(0, DWIDTH - 1);
        dupdate();
        int k = key_wait();
        if(k == K_HOME) { go_home = true; break; }
        if(k == K_BACK) break;
        if(k == K_EXE || k == K_OK) { taken = !m2_empty(e); break; }
        if(k == K_AC) { m2_clear(e); c = (cursor_t){ e, 0 }; }
        else keypad_type(&c, k);
    }
    keypad_mod_clear();
    return taken;
}

static bool edit_formula(void)
{
    expr_t *e = edit.exn ? vars_unpack_expr(edit.ex, edit.exn) : NULL;
    if(!e) {                    /* none yet, or written on a computer: its characters */
        if(!(e = m2_new(NULL, 0, false))) return false;
        cursor_t c = { e, 0 };
        for(char const *p = edit.f; *p; p++) m2_insert_char(&c, *p == 'x' ? 0x90 : *p == '*' ? 0xA9 : *p == '/' ? 0xB9 : *p == '~' ? 0x87 : (uint8_t)*p);
    }
    bool ok = false;
    while(ask_expr("f(x)=   (x: the box's value)", e, -1)) {
        char a[sizeof edit.f + 8];
        double v;
        m2_to_ascii(e, a, sizeof a);
        sensor_t was = edit;
        snprintf(edit.f, sizeof edit.f, "%s", a);
        if(strlen(a) >= sizeof edit.f - 1) popup_message("Too long", NULL, ask_behind);
        else if(ev_letters_in(a) & ~(1u << 26)) popup_message("Use x only", NULL, ask_behind);
        else if(!apply(&edit, 1, &v) && !apply(&edit, 2, &v)) popup_message("Syntax ERROR", NULL, ask_behind);
        else {
            int n = vars_pack_expr(e, edit.ex, sizeof edit.ex);
            edit.exn = n > 0 ? n : 0;
            ok = true;
            break;
        }
        edit = was;
    }
    m2_free(e);
    return ok;
}

/* Calibration: the box's value at [OK], then what it stands for; 2 points (3 for a quadratic) */
static struct { double x[3], y[3]; int at, have; bool typing; } cal;
static double live1(int c) { return live[c]; }

static void sub_row(int y, char const *word, int k, char const *value, bool grey)
{
    uint16_t fg = grey ? FAINT : OS_BLACK;
    int end = put(2, y, OSF_MATH, fg, TR(word));
    char d[2] = { (char)('1' + k), 0 };
    put(end, y + 8, OSF_SMALL, fg, d);
    put(at_mid_x(COLON), y, OSF_MATH, fg, ":");
    if(value) put(at_mid_x(COLON) + 18, y, OSF_MATH, fg, value);
}

static void cal_draw(void)
{
    begin(TR(cal.typing ? "Enter new value." : "When stable, press [OK]."));
    title(TR("Calibration"));
    for(int k = 0, y = 48; k <= cal.at; k++) {
        char s[32], t[24];
        bool now = k == cal.at;
        value_text(now && !cal.typing ? live1(edit_ch) : cal.x[k], 3, t, sizeof t);
        snprintf(s, sizeof s, "%s V", t);
        sub_row(y - (cal.at == 2 ? 48 * (k > 0) : 0), "Point", k, s, !now);
        y += 24;
        if(k < cal.have) { number_text(cal.y[k], t, sizeof t); sub_row(y - (cal.at == 2 ? 24 : 0), "Quantity", k, t, !now); }
        else if(now && cal.typing) sub_row(y - (cal.at == 2 ? 24 : 0), "Quantity", k, NULL, false);
        else if(now) {
            bar(2, y, at_right(381), y + 23, OS_BLACK);
            put_mid(at_mid_x(192), y, OSF_MATH, OS_WHITE, TR("Press [OK] to add"));
        }
        y += 24;
    }
}

static double cal_value;
static void calibrate(void)
{
    int points = edit.conv == CV_QUADRATIC ? 3 : 2;
    if(edit.conv == CV_FX) edit.conv = CV_LINEAR;
    void (*behind)(void) = ask_behind;
    ask_behind = cal_draw;
    memset(&cal, 0, sizeof cal);
    bool done = false;
    uint32_t read_at = 0;
    while(!go_home) {
        if(cg_ms() - read_at >= LIVE_MS) { box_read(); read_at = cg_ms(); }
        cal_draw();
        dupdate();
        int k = key_wait_timeout(LIVE_MS);
        if(k == K_HOME) { go_home = true; break; }
        if(k == K_BACK) break;
        if(k != K_EXE && k != K_OK) continue;
        double x = live1(edit_ch);
        if(isnan(x)) { popup_message("Box disconnected", NULL, cal_draw); continue; }
        cal.x[cal.at] = x;
        cal.typing = true;
        cal_value = 0;
        /* the row for Quantity: empty till typed */
        int yy = 72 + (cal.at == 2 ? 24 : 48 * cal.at);
        bool ok = edit_row(cal_draw, at_mid_x(COLON) + 18, yy, &cal_value, -1e12, 1e12, K_AC);
        cal.typing = false;
        if(!ok) continue;
        cal.y[cal.at] = cal_value;
        cal.have = ++cal.at;
        if(cal.at < points) continue;
        cal.at--;
        done = true;
        break;
    }
    ask_behind = behind;
    if(!done) return;
    double *px_ = cal.x, *py = cal.y, co[3] = { 0, 0, 0 };
    double u0 = px_[0], u1 = px_[1];
    if(edit.conv == CV_LN) {
        if(u0 <= 0 || u1 <= 0) { popup_message("Out of Domain", NULL, ask_behind); return; }
        u0 = log(u0); u1 = log(u1);
    }
    if(u0 == u1 || (points == 3 && (px_[2] == u0 || px_[2] == u1))) { popup_message("The points", "must differ", ask_behind); return; }
    if(points == 2) {
        co[0] = (py[1] - py[0]) / (u1 - u0);
        co[1] = py[0] - co[0] * u0;
    }
    else {                      /* divided differences */
        double d01 = (py[1] - py[0]) / (u1 - u0), d12 = (py[2] - py[1]) / (px_[2] - u1);
        co[0] = (d12 - d01) / (px_[2] - u0);
        co[1] = d01 - co[0] * (u0 + u1);
        co[2] = py[0] - (co[0] * u0 + co[1]) * u0;
    }
    memcpy(edit.co, co, sizeof co);
}

enum { P_CAL, P_NAME, P_QUANTITY, P_UNIT, P_DIGITS, P_CONVERT, P_A, P_B, P_C, P_F, P_CONFIRM, P_COUNT };
static int p_rows[P_COUNT], p_n, p_sel, p_top;

static void props_rows(void)
{
    p_n = 0;
    for(int r = 0; r <= P_CONVERT; r++) p_rows[p_n++] = r;
    if(edit.conv == CV_FX) p_rows[p_n++] = P_F;
    else {
        p_rows[p_n++] = P_A;
        p_rows[p_n++] = P_B;
        if(edit.conv == CV_QUADRATIC) p_rows[p_n++] = P_C;
    }
    p_rows[p_n++] = P_CONFIRM;
}

static void props_draw(void)
{
    static char const *const name[P_CONFIRM] = { "Calibration", "Name", "Quantity", "Unit", "Digits", "Convert", " a", " b", " c", " f(x)" };
    int r = p_rows[p_sel];
    begin(TR(r == P_CAL ? "Press [OK]" : r == P_CONFIRM ? "Save the sensor." : "Enter new value."));
    title(TR("Properties"));
    for(int i = p_top, y = 48; i < p_n && i < p_top + 6; i++, y += 24) {
        int k = p_rows[i];
        bool lit = i == p_sel;
        char v[64];
        char const *s = v;
        v[0] = 0;
        if(k == P_CONFIRM) { conic_pill(at_right(283), y, 92, TR("Confirm"), lit); continue; }
        if(k == P_CAL) s = NULL;
        else if(k == P_NAME) s = edit_name;
        else if(k == P_QUANTITY) s = edit.q;
        else if(k == P_UNIT) s = edit.unit;
        else if(k == P_DIGITS) snprintf(v, sizeof v, "%d", edit.digits);
        else if(k == P_CONVERT) s = conv_name[edit.conv];
        else if(k <= P_C) number_text(edit.co[k - P_A], v, sizeof v);
        else snprintf(v, sizeof v, "%s", edit.f);
        field(y, k >= P_A ? name[k] : TR(name[k]), s, lit, k == P_CAL || k == P_CONVERT ? '>' : 'e', false);
    }
    scrollbar(p_n, p_top, 6, 48, 191);
    tabs(0);
}

/* the sensor's Properties; c: the channel it is for. true: saved as edit_name */
static bool properties(char const *name, int c)
{
    snprintf(edit_name, sizeof edit_name, "%s", name);
    sensor_volt(&edit);
    if(name[0]) sensor_load(name, &edit);
    else {
        edit.q[0] = 0;
        edit.unit[0] = 0;
    }
    edit_ch = c;
    p_sel = p_top = 0;
    void (*behind)(void) = ask_behind;
    ask_behind = props_draw;
    bool saved = false;
    while(!go_home) {
        props_rows();
        if(p_sel >= p_n) p_sel = p_n - 1;
        props_draw();
        dupdate();
        int k = key_wait();
        if(k == K_HOME) { go_home = true; break; }
        if(k == K_BACK) break;
        if(k == K_UP || k == K_DOWN) p_sel = list_step(k, p_sel, p_n);
        if(p_sel < p_top) p_top = p_sel;
        if(p_sel >= p_top + 6) p_top = p_sel - 5;
        int r = p_rows[p_sel], y = 48 + 24 * (p_sel - p_top), x = at_mid_x(COLON) + 18;
        bool typed = starts_number(k) && (r == P_DIGITS || (r >= P_A && r <= P_C));
        if(k != K_EXE && k != K_OK && !typed) continue;
        if(r == P_CAL) calibrate();
        else if(r == P_NAME || r == P_QUANTITY) {
            char t[NAME_MAX_ + 1];
            int max = r == P_NAME ? NAME_MAX_ : (int)sizeof edit.q - 1;
            snprintf(t, sizeof t, "%s", r == P_NAME ? edit_name : edit.q);
            popup_filename_space = popup_filename_end = true;
            if(popup_filename(r == P_NAME ? "Name" : "Quantity", t, max, props_draw)) {
                if(r == P_NAME) snprintf(edit_name, sizeof edit_name, "%s", t);
                else snprintf(edit.q, sizeof edit.q, "%.9s", t);
            }
            popup_filename_space = popup_filename_end = false;
        }
        else if(r == P_UNIT) {
            static popitem_t it[UNITS + 1];
            for(int i = 0; i < UNITS; i++) it[i] = (popitem_t){ units[i], NULL, POP_RAW };
            it[UNITS] = (popitem_t){ "Other", NULL, 0 };
            int got = popup_list("Unit", it, UNITS + 1, 0, props_draw);
            if(got >= 0 && got < UNITS) snprintf(edit.unit, sizeof edit.unit, "%s", units[got]);
            else if(got == UNITS) {
                char t[9] = "";
                if(popup_filename("Unit", t, 8, props_draw)) snprintf(edit.unit, sizeof edit.unit, "%s", t);
            }
        }
        else if(r == P_DIGITS) {
            double v = edit.digits;
            if(edit_row(props_draw, x, y, &v, 0, 7, typed ? k : -1)) edit.digits = (int)v;
        }
        else if(r == P_CONVERT) {
            int got = choose("Convert", conv_name, 4, edit.conv, props_draw);
            if(got >= 0) edit.conv = got;
        }
        else if(r >= P_A && r <= P_C) edit_row(props_draw, x, y, &edit.co[r - P_A], -1e12, 1e12, typed ? k : -1);
        else if(r == P_F) edit_formula();
        else {
            if(!edit_name[0]) popup_message("Type a name first", NULL, props_draw);
            else if(edit.conv == CV_FX && !edit.f[0]) popup_message("Type f(x) first", NULL, props_draw);
            else {
                char path[FILE_NAME_MAX + 1];
                file_of(edit_name, "g4c", path);
                if(strcmp(edit_name, name) && econ_size(path) >= 0 && !ask_yes("Overwrite?", "Yes", "No")) continue;
                if(sensor_save(edit_name, &edit)) { saved = true; break; }
                popup_message("Can't save", "Check the name and storage", props_draw);
            }
        }
    }
    ask_behind = behind;
    return saved;
}

/* the custom sensors: New, then the files */
static char (*s_names)[NAME_MAX_ + 1];
static int s_n, s_sel, s_top;

static void sensors_draw(void)
{
    begin(s_sel ? NULL : TR("[OK]: Create new custom."));
    if(!s_sel) lit_row(24, at_right(375));
    put(4, 27, OSF_MENU, s_sel ? OS_BLACK : OS_WHITE, TR("New Custom Sensor"));
    chevron(at_right(363), 30, s_sel ? OS_BLACK : OS_WHITE);
    if(!s_n) grey_note("No sensor defined");
    for(int i = s_top, y = 48; i < s_n && i < s_top + 6; i++, y += 24) {
        bool lit = s_sel == i + 1;
        uint16_t fg = lit ? OS_WHITE : OS_BLACK;
        if(lit) lit_row(y, at_right(375));
        file_icon(5, y + 3, fg);
        char s[NAME_MAX_ + 8];
        snprintf(s, sizeof s, "%s.g4c", s_names[i]);
        put(20, y, OSF_MATH, fg, s);
        if(lit) more(at_right(357), y + 4);
    }
    scrollbar(s_n, s_top, 6, 48, 191);
    tabs(0);
}

static void sensor_list(int c)
{
    s_names = calloc(FILES_MAX, sizeof *s_names);
    if(!s_names) { popup_message("Memory ERROR", NULL, ask_behind); return; }
    void (*behind)(void) = ask_behind;
    ask_behind = sensors_draw;
    s_n = file_names("*.g4c", s_names);
    s_sel = s_top = 0;
    bool picked = false;            /* another sensor on the channel: its digits, no offset */
    for(int i = 0; i < s_n; i++) if(S.ch[c].kind == CH_FILE && !strcmp(s_names[i], S.ch[c].name)) s_sel = i + 1;
    if(s_sel > 6) s_top = s_sel - 6;
    while(!go_home) {
        sensors_draw();
        dupdate();
        int k = key_wait();
        if(k == K_HOME) { go_home = true; break; }
        if(k == K_BACK) break;
        if(k == K_UP || k == K_DOWN) s_sel = list_step(k, s_sel, s_n + 1);
        if(s_sel && s_sel - 1 < s_top) s_top = s_sel - 1;
        if(!s_sel) s_top = 0;
        if(s_sel > s_top + 6) s_top = s_sel - 6;
        int use = -1;
        if(!s_sel && (k == K_EXE || k == K_OK)) {
            if(properties("", c)) {
                S.ch[c].kind = CH_FILE;
                S.ch[c].offset = 0;
                S.ch[c].ymin = S.ch[c].ymax = NAN;
                snprintf(S.ch[c].name, sizeof S.ch[c].name, "%s", edit_name);
                picked = true;
                break;
            }
        }
        else if(s_sel && (k == K_EXE || k == K_OK)) use = 0;
        else if(s_sel && k == K_TOOLS) {
            static char const *const it[3] = { "Use Custom Sensor", "Edit custom sensor", "Delete Custom Sensor" };
            use = menu("Tools", it, 3, 0, sensors_draw);
        }
        if(use == 0) {
            S.ch[c].kind = CH_FILE;
            S.ch[c].offset = 0;
            S.ch[c].ymin = S.ch[c].ymax = NAN;
            snprintf(S.ch[c].name, sizeof S.ch[c].name, "%s", s_names[s_sel - 1]);
            picked = true;
            break;
        }
        if(use == 1) properties(s_names[s_sel - 1], c);
        if(use == 2 && ask_yes("Delete custom sensor?", "Yes", "No")) {
            char path[FILE_NAME_MAX + 1];
            file_of(s_names[s_sel - 1], "g4c", path);
            econ_remove(path);
        }
        if(use >= 1) {
            s_n = file_names("*.g4c", s_names);
            if(s_sel > s_n) s_sel = s_n;
        }
    }
    free(s_names);
    s_names = NULL;
    ask_behind = behind;
    for(int i = 0; i < EC_COLS; i++) channel_load(i);
    if(picked) S.ch[c].digits = sen[c].digits;
}

//--- the data ----------------------------------------------------------------------------------------------------

static int columns(int *col)
{
    int n = 0;
    for(int c = 0; c < EC_COLS; c++) if(data_on >> c & 1) col[n++] = c;
    return n;
}

static void free_data(void)
{
    free(t_data);
    t_data = NULL;
    for(int c = 0; c < EC_COLS; c++) { free(v_data[c]); v_data[c] = NULL; }
    have = room = 0;
    data_on = 0;
}

static bool alloc_data(int n)
{
    free_data();
    bool ok = (t_data = malloc(n * sizeof *t_data)) != NULL;
    data_on = (1 << EC_COLS) - 1;
    for(int c = 0; c < EC_COLS; c++) ok = ok && (v_data[c] = malloc(n * sizeof **v_data)) != NULL;
    if(!ok) free_data();
    else room = n;
    return ok;
}

static void add_sample(double t, double const *x)
{
    if(have >= room) return;
    t_data[have] = (float)t;
    for(int c = 0; c < EC_COLS; c++) {
        double v;
        v_data[c][have] = channel_value(c, x[c], &v) ? (float)v : NAN;
    }
    have++;
}

/* a channel with no value in any sample is not in the data */
static void drop_empty(void)
{
    for(int c = 0; c < EC_COLS; c++) {
        bool any = false;
        for(int i = 0; i < have && !any; i++) any = !isnan(v_data[c][i]);
        if(!any) data_on &= ~(1 << c);
    }
    if(!data_on) data_on = 1;
}

/* a stored float without its binary tail (0.4, not 0.4000000059) */
static double tidy(float x)
{
    if(x == 0 || isnan(x)) return x;
    double m = pow(10, 6 - floor(log10(fabs((double)x))));
    return round(x * m) / m;
}

/* the time (or n) and each channel into the lists from S.list on, their SUB names as the table's heads */
static void to_lists(void (*behind)(void))
{
    int col[EC_COLS], nc = columns(col);
    double *d = malloc(have * sizeof *d);
    if(!d || !have) { free(d); return; }
    info_n = 0;
    for(int k = 0; k <= nc; k++) {
        char sub[24];
        if(k) label(col[k - 1], sub, sizeof sub);
        else strcpy(sub, data_manual ? "n" : "t(s)");
        for(int i = 0; i < have; i++) {
            float x = k ? v_data[col[k - 1]][i] : t_data[i];
            d[i] = isnan(x) ? 0 : tidy(x);
        }
        if(!vars_list_store(S.list - 1 + k, d, have)) { popup_message("Memory ERROR", NULL, behind); info_n = 0; break; }
        vars_set_list_sub(S.list - 1 + k, sub);
        INFO("%.16s:List %d", sub, S.list + k);
    }
    free(d);
    if(info_n) info_show(behind);
}

static bool csv_cell(int r, int k, double *v)
{
    int col[EC_COLS];
    columns(col);
    float x = k ? v_data[col[k - 1]][r] : t_data[r];
    *v = tidy(x);
    return !isnan(x);
}

static void save_csv(void (*behind)(void))
{
    int col[EC_COLS], nc = columns(col);
    static char sub[EC_COLS + 1][24];
    char const *subs[EC_COLS + 1] = { sub[0] };
    strcpy(sub[0], data_manual ? "n" : "t(s)");
    for(int k = 0; k < nc; k++) { label(col[k], sub[k + 1], sizeof sub[0]); subs[k + 1] = sub[k + 1]; }
    csv_save("ECON", have, nc + 1, csv_cell, subs, behind);
}

//--- the graph ---------------------------------------------------------------------------------------------------

static int g_ch, g_row, g_col, g_top, g_left, g_trace;  /* the graph's channel; the table's cell; the trace, -1: none */
static double g_x0, g_x1;                               /* the graph's t range (NAN: fitted) */
static char const *g_note;                              /* while measuring: the line under the graph, else NULL */
static double g_live_secs;                              /* while measuring: the duration, for the x axis */

static double nice_step(double range, int want)
{
    double raw = range / want, m = pow(10, floor(log10(raw))), r = raw / m;
    return m * (r <= 1 ? 1 : r <= 2 ? 2 : r <= 2.5 ? 2.5 : r <= 5 ? 5 : 10);
}

/* the ranges as fitted to the data, or as Graph View set them */
static void ranges(int c, double *x0, double *x1, double *y0, double *y1)
{
    double t0 = have ? t_data[0] : 0, t1 = have > 1 ? t_data[have - 1] : t0 + 1;
    if(g_note) { t0 = 0; t1 = g_live_secs; }
    if(t1 <= t0) t1 = t0 + 1;
    double pad = (t1 - t0) * 0.0275;
    *x0 = isnan(g_x0) ? t0 - pad : g_x0;
    *x1 = isnan(g_x1) ? t1 + pad : g_x1;
    double lo = 0, hi = 0;
    int n = 0;
    for(int i = 0; i < have; i++) {
        double v = v_data[c][i];
        if(isnan(v)) continue;
        if(!n || v < lo) lo = v;
        if(!n || v > hi) hi = v;
        n++;
    }
    double h = hi - lo;
    if(h < 1e-9) h = fabs(hi) > 1 ? fabs(hi) * 0.2 : 2;
    *y0 = isnan(S.ch[c].ymin) ? lo - h * 0.12 : S.ch[c].ymin;
    *y1 = isnan(S.ch[c].ymax) ? hi + h * 0.2 : S.ch[c].ymax;
}

static void dot(int x, int y, int style, uint16_t c)
{
    if(style == 0) { bar(x - 1, y - 3, x + 1, y + 3, c); bar(x - 3, y - 1, x + 3, y + 1, c); bar(x - 2, y - 2, x + 2, y + 2, c); }
    else if(style == 1 || style == 4) { bar(x - 1, y - 2, x + 1, y + 2, c); bar(x - 2, y - 1, x + 2, y + 1, c); }
    else if(style == 2) bar(x - 1, y - 1, x + 1, y + 1, c);
    else px(x, y, c);
}

/* a channel's graph from the status bar down to bottom */
static void plot(int c, int bottom)
{
    double x0, x1, y0, y1;
    ranges(c, &x0, &x1, &y0, &y1);
    int left = 2, right = at_right(378), top = 26, base = bottom - 12;
    uint16_t ink = popup_colours[S.ch[c].color];
#define GX(t) (left + ((t) - x0) / (x1 - x0) * (right - left))
#define GY(v) (base - ((v) - y0) / (y1 - y0) * (base - top))
    double sx = nice_step(x1 - x0, 12), sy = nice_step(y1 - y0, 5);
    int axis_x = x0 <= 0 && x1 >= 0 ? (int)GX(0) : 12;
    int axis_y = y0 <= 0 && y1 >= 0 ? (int)GY(0) : base;
    char s[24];
    for(double k = ceil(x0 / sx); k * sx <= x1; k++) {
        int x = (int)GX(k * sx);
        bar(x, 24, x, bottom - 1, GRID);
        number_text(tidy((float)(k * sx)), s, sizeof s);
        put(x + 3, axis_y < base ? axis_y + 1 : base + 1, OSF_SMALL, FAINT, s);
    }
    for(double k = ceil(y0 / sy); k * sy <= y1; k++) {
        int y = (int)GY(k * sy);
        bar(0, y, FR_W - 1, y, GRID);
        number_text(tidy((float)(k * sy)), s, sizeof s);
        if(y > 54 && y < base - 8) put(axis_x + 4, y - 11, OSF_SMALL, FAINT, s);
    }
    bar(axis_x, 24, axis_x, bottom - 1, OS_BLACK);
    bar(0, axis_y, FR_W - 1, axis_y, OS_BLACK);
    char name[24];
    label(c, name, sizeof name);
    put(at_mid_x(0) + 13, 25, OSF_MENU, ink, name);
    put_right(right, axis_y - 20, OSF_MENU, OS_BLACK, data_manual ? "n" : "t(s)");
    int style = S.ch[c].style;
    bool drawn = style == 4 && ln_begin_own(left, top, right, base, ink, 384, 0);
    bool up = true;
    for(int i = 0; i < have; i++) {
        double v = v_data[c][i];
        if(isnan(v)) { up = true; continue; }
        double x = GX(t_data[i]), y = GY(v);
        if(x < left || x > right || y < 24 || y > bottom - 2) { up = true; continue; }
        if(!drawn) dot((int)x, (int)y, style, ink);
        else if(up) ln_move(x, y);
        else ln_to(x, y);
        up = false;
    }
    if(drawn) ln_end();
    if(g_trace >= 0 && g_trace < have && !isnan(v_data[c][g_trace])) {
        int x = (int)GX(t_data[g_trace]), y = (int)GY(v_data[c][g_trace]);
        for(int i = 0; i < FR_W; i += 8) bar(i, y, i + 3, y, OS_BLACK);
        for(int i = 24; i < bottom - 4; i += 8) bar(x, i, x, i + 3, OS_BLACK);
        bar(x - 6, y - 1, x + 6, y, OS_BLACK);
        bar(x - 1, y - 6, x, y + 6, OS_BLACK);
    }
#undef GX
#undef GY
}

static int graph_col(void)
{
    int col[EC_COLS], nc = columns(col);
    if(!nc) return 0;
    if(g_ch >= nc) g_ch = 0;
    return col[g_ch];
}

static void graph_draw(void)
{
    char s[64], t[24];
    int c = graph_col();
    ch_name(c, s, sizeof s);
    begin(g_trace >= 0 ? TR("Move cursor to trace value.") : have ? s : NULL);
    if(!have && !g_note) {
        grey_note("No data");
        tabs(1);
        return;
    }
    plot(c, g_trace >= 0 ? at_bottom(192) : g_note ? at_bottom(196) : at_bottom(191));
    if(g_note) {
        bar(0, at_bottom(196), FR_W - 1, FR_H - 1, OS_WHITE);
        put_mid(at_mid_x(192), at_bottom(196), OSF_MENU, OS_BLACK, g_note);
    }
    else if(g_trace >= 0) {
        bar(0, at_bottom(192), FR_W - 1, FR_H - 1, OS_WHITE);
        value_text(t_data[g_trace], 3, t, sizeof t);
        snprintf(s, sizeof s, "%s=%s", data_manual ? "n" : "t(s)", t);
        put(2, at_bottom(194), OSF_MENU, OS_BLACK, s);
        value_text(v_data[c][g_trace], S.ch[c].digits, t, sizeof t);
        char name[24];
        label(c, name, sizeof name);
        snprintf(s, sizeof s, "%s=%s", name, t);
        put(at_mid_x(190), at_bottom(194), OSF_MENU, popup_colours[S.ch[c].color], s);
    }
    else tabs(1);
}

//--- the table ---------------------------------------------------------------------------------------------------

#define TB_ROWS 6
static void cell_text(int i, int k, int const *col, char *s, int size)
{
    if(!k) value_text(t_data[i], data_manual ? 0 : 3, s, size);
    else value_text(v_data[col[k - 1]][i], S.ch[col[k - 1]].digits, s, size);
}

static void table_draw(void)
{
    int col[EC_COLS], nc = columns(col);
    begin(NULL);
    for(int j = 0; j < 3 && g_left + j <= nc; j++) {
        int k = g_left + j, x = 72 + 103 * j;
        char s[24];
        if(k) label(col[k - 1], s, sizeof s);
        else strcpy(s, data_manual ? "n" : "t(s)");
        bar(x, 26, x + 102, 47, k == g_col ? HEAD_ON : HEAD_OFF);
        put_mid(x + 51, 28, OSF_MENU, OS_BLACK, s);
        for(int i = g_top, y = 48; i < have && i < g_top + TB_ROWS; i++, y += 24) {
            bar(x, y + 23, x + 102, y + 23, GRID);
            bar(x + 102, y, x + 102, y + 23, GRID);
            cell_text(i, k, col, s, sizeof s);
            put_right(x + 97, y + 3, OSF_MENU, OS_BLACK, s);
            if(i == g_row && k == g_col)
                for(int e = 0; e < 2; e++) {
                    bar(x + e, y + e, x + 101 - e, y + e, OS_BLACK); bar(x + e, y + 23 - e, x + 101 - e, y + 23 - e, OS_BLACK);
                    bar(x + e, y, x + e, y + 23, OS_BLACK); bar(x + 101 - e, y, x + 101 - e, y + 23, OS_BLACK);
                }
        }
    }
    for(int i = g_top, y = 48; i < have && i < g_top + TB_ROWS; i++, y += 24) {
        char s[12];
        bar(4, y, 71, y + 23, i == g_row ? HEAD_ON : HEAD_OFF);
        bar(4, y + 23, 71, y + 23, GRID);
        snprintf(s, sizeof s, "%d", i + 1);
        put_right(64, y + 3, OSF_MENU, OS_BLACK, s);
    }
    scrollbar(have, g_top, TB_ROWS, 48, 191);
    tabs(1);
}


//--- Measurement Method ------------------------------------------------------------------------------------------

static double const unit_secs[4] = { 0.001, 1, 60, 3600 };
static char const *const unit_name[4] = { "msec, /msec", "sec, /sec", "min, /min", "hour, /hour" };
static char const *const unit_short[4] = { "ms", "s", "min", "h" };
static char const *const type_name[2] = { "Time-based", "Manual" };
static char const *const dir_name[3] = { "Up", "Down", "Both" };

static double duration(void) { return S.secs / unit_secs[S.unit]; }
static double frequency(void) { return (S.n - 1) / duration(); }

static void trigger_name(int t, char *out, int size)
{
    if(t >= T_CH1 && t <= T_CH3) snprintf(out, size, "CH%d", S.ch[t - T_CH1].num);
    else snprintf(out, size, "%s", t == T_NONE ? TR("None") : t == T_OK ? "[OK]" : TR("Countdown"));
}

/* a level in the channel's own unit only where the box's value can be worked back from it */
static bool level_linear(int c) { return sen[c].conv == CV_LINEAR && sen[c].co[0] != 0; }

enum { M_TYPE, M_UNIT, M_DURATION, M_FREQUENCY, M_SAMPLES, M_TRIGGER, M_LEVEL, M_DIRECTION, M_COUNTDOWN, M_COUNT_ };
static int mm_rows[M_COUNT_], mm_n, mm_sel, mm_top;

static void method_rows(void)
{
    mm_n = 0;
    mm_rows[mm_n++] = M_TYPE;
    if(S.type) { mm_rows[mm_n++] = M_SAMPLES; return; }
    for(int r = M_UNIT; r <= M_TRIGGER; r++) mm_rows[mm_n++] = r;
    if(S.trig >= T_CH1 && S.trig <= T_CH3) { mm_rows[mm_n++] = M_LEVEL; mm_rows[mm_n++] = M_DIRECTION; }
    if(S.trig == T_COUNT) mm_rows[mm_n++] = M_COUNTDOWN;
}

static void method_draw(void)
{
    static char const *const name[M_COUNT_] = { "Type", "Unit", "Duration", "Frequency", "Samples", "Trigger", " Level", " Direction", " Countdown" };
    method_rows();
    if(mm_sel >= mm_n) mm_sel = mm_n - 1;
    int lit = mm_rows[mm_sel];
    begin(TR(lit == M_SAMPLES ? "Set number of Samples." : lit == M_DURATION ? "Set time of measurement."
             : lit == M_FREQUENCY ? "Set sampling frequency." : lit == M_TRIGGER ? "Set the start condition."
             : "Set the measurement method."));
    title(TR("Measurement Method"));
    for(int i = mm_top, y = 48; i < mm_n && i < mm_top + 6; i++, y += 24) {
        int r = mm_rows[i];
        char v[48], t[24];
        switch(r) {
        case M_TYPE: snprintf(v, sizeof v, "%s", TR(type_name[S.type])); break;
        case M_UNIT: snprintf(v, sizeof v, "%s", unit_name[S.unit]); break;
        case M_DURATION: number_text(duration(), t, sizeof t); snprintf(v, sizeof v, "%s %s", t, unit_short[S.unit]); break;
        case M_FREQUENCY: number_text(frequency(), t, sizeof t); snprintf(v, sizeof v, "%s /%s", t, unit_short[S.unit]); break;
        case M_SAMPLES: snprintf(v, sizeof v, "%d", S.type ? S.n_manual : S.n); break;
        case M_TRIGGER: trigger_name(S.trig, v, sizeof v); break;
        case M_LEVEL:
            number_text(S.level, t, sizeof t);
            if(level_linear(S.trig - T_CH1)) snprintf(v, sizeof v, "%s %s", t, sen[S.trig - T_CH1].unit);
            else snprintf(v, sizeof v, "%s (x)", t);
            break;
        case M_DIRECTION: snprintf(v, sizeof v, "%s", TR(dir_name[S.dir])); break;
        default: snprintf(v, sizeof v, "%d s", S.countdown); break;
        }
        bool choice = r == M_TYPE || r == M_UNIT || r == M_TRIGGER || r == M_DIRECTION;
        field(y, TR(name[r]), v, i == mm_sel, choice ? '>' : 'e', false);
    }
    scrollbar(mm_n, mm_top, 6, 48, 191);
    tabs(0);
}

static void method_screen(void)
{
    void (*behind)(void) = ask_behind;
    ask_behind = method_draw;
    mm_sel = mm_top = 0;
    while(!go_home) {
        method_rows();
        method_draw();
        dupdate();
        int k = key_wait();
        if(k == K_HOME) { go_home = true; break; }
        if(k == K_BACK) break;
        if(k == K_UP || k == K_DOWN) mm_sel = list_step(k, mm_sel, mm_n);
        if(mm_sel < mm_top) mm_top = mm_sel;
        if(mm_sel >= mm_top + 6) mm_top = mm_sel - 5;
        int r = mm_rows[mm_sel], y = 48 + 24 * (mm_sel - mm_top), x = at_mid_x(COLON) + 18;
        bool number = r == M_DURATION || r == M_FREQUENCY || r == M_SAMPLES || r == M_LEVEL || r == M_COUNTDOWN;
        bool typed = number && starts_number(k);
        if(k != K_EXE && k != K_OK && !typed) continue;
        int first = typed ? k : -1;
        double v;
        if(r == M_TYPE) {
            int got = choose("Type", type_name, 2, S.type, method_draw);
            if(got >= 0) S.type = got;
        }
        else if(r == M_UNIT) {
            int got = choose("Unit", unit_name, 4, S.unit, method_draw);
            if(got >= 0) {          /* the same numbers in the new unit, as CASIO's row reads */
                double d = duration();
                S.unit = got;
                S.secs = d * unit_secs[got];
            }
        }
        else if(r == M_DURATION) {  /* the frequency stays, the samples follow */
            double f = frequency();
            v = duration();
            if(edit_row(method_draw, x, y, &v, 0.001, 100000, first)) {
                double n = round(v * f) + 1;
                S.secs = v * unit_secs[S.unit];
                S.n = n < 2 ? 2 : n > EC_MAX ? EC_MAX : (int)n;
            }
        }
        else if(r == M_FREQUENCY) { /* the duration stays */
            v = frequency();
            if(edit_row(method_draw, x, y, &v, 1e-6, 1e6, first)) {
                double n = round(v * duration()) + 1;
                if(n < 2 || n > EC_MAX) popup_message("Out of Domain", NULL, method_draw);
                else S.n = (int)n;
            }
        }
        else if(r == M_SAMPLES) {   /* n captures in the duration: the frequency follows */
            v = S.type ? S.n_manual : S.n;
            if(edit_row(method_draw, x, y, &v, S.type ? 1 : 2, EC_MAX, first)) {
                if(S.type) S.n_manual = (int)v;
                else S.n = (int)v;
            }
        }
        else if(r == M_TRIGGER) {
            static char names[5][24];
            char const *p[5];
            for(int t = 0; t <= T_COUNT - 1; t++) { trigger_name(t, names[t], sizeof names[t]); p[t] = names[t]; }
            char count[24];
            trigger_name(T_COUNT, count, sizeof count);
            static char const *all[T_COUNT + 1];
            static char last[24];
            for(int t = 0; t < T_COUNT; t++) all[t] = p[t];
            snprintf(last, sizeof last, "%s", count);
            all[T_COUNT] = last;
            int got = choose("Trigger", all, T_COUNT + 1, S.trig, method_draw);
            if(got >= 0) S.trig = got;
        }
        else if(r == M_LEVEL) edit_row(method_draw, x, y, &S.level, -1e6, 1e6, first);
        else if(r == M_DIRECTION) {
            int got = choose("Direction", dir_name, 3, S.dir, method_draw);
            if(got >= 0) S.dir = got;
        }
        else {
            v = S.countdown;
            if(edit_row(method_draw, x, y, &v, 1, 3599, first)) S.countdown = (int)v;
        }
    }
    ask_behind = behind;
}

//--- measuring ----------------------------------------------------------------------------------------------------

/* "In progress": before the samples begin */
static void wait_draw(char const *middle, char const *foot)
{
    begin(NULL);
    title(TR("In progress"));
    put(2, 48, OSF_MATH, OS_BLACK, TR(" AC  :Cancel"));
    if(middle) put_mid(at_mid_x(192), 110, OSF_MATH, OS_BLACK, middle);
    put(2, at_bottom(196), OSF_MENU, OS_BLACK, foot);
    dupdate();
}

static bool cancels(int k)
{
    if(k == K_HOME) go_home = true;
    return k == K_HOME || k == K_AC || k == K_BACK;
}

/* the trigger that is the calculator's own: [OK] or a countdown. false: cancelled */
static bool wait_start(void)
{
    key_wait_release();
    if(S.trig == T_OK) {
        while(1) {
            wait_draw(TR("Press [OK]"), TR("Waiting for trigger..."));
            int k = key_wait();
            if(cancels(k)) return false;
            if(k == K_OK || k == K_EXE) return true;
        }
    }
    if(S.trig == T_COUNT) {
        uint32_t start = cg_ms();
        while(1) {
            int left = S.countdown - (int)((cg_ms() - start) / 1000);
            if(left <= 0) return true;
            char s[16];
            snprintf(s, sizeof s, "%d s", left);
            wait_draw(s, TR("Counting down..."));
            os_awake();         /* (nobody presses a key meanwhile: no dimming, no Auto Power Off) */
            if(cancels(os_key_wait_watch(100))) return false;
        }
    }
    return true;
}

/* an interrupted measurement: keep what there is? */
static void interrupted(void)
{
    if(go_home || !have) { if(!have) free_data(); return; }
    g_note = NULL;
    char const *const it[2] = { "Yes", "No" };
    if(popup_ask("Save measurement data?", it, 2, graph_draw) != 0) free_data();
}

/* the samples timed by the box. true: there is data to show */
static bool timed(void)
{
    double period = S.secs * 1e6 / (S.n - 1);
    if(period < box_min) { popup_message("Too fast for the box", "Lower the frequency", ask_behind); return false; }
    if(period > 1.9e9) { popup_message("Too slow", "Shorten the duration", ask_behind); return false; }
    int t = S.trig >= T_CH1 && S.trig <= T_CH3 ? S.trig - T_CH1 : -1;
    double level = S.level;
    int up = S.dir == 0 ? 1 : S.dir == 1 ? 0 : 2;
    if(t >= 0 && level_linear(t)) {         /* into the box's own value; a falling line swaps the direction */
        level = (S.level - S.ch[t].offset - sen[t].co[1]) / sen[t].co[0];
        if(sen[t].co[0] < 0 && up < 2) up = !up;
    }
    if(!wait_start()) return false;
    if(!alloc_data(S.n)) { popup_message("Memory ERROR", NULL, ask_behind); return false; }
    data_manual = false;
    char q[96], r[EC_LINE], note[48];
    snprintf(q, sizeof q, "S %d %ld %d %d %d %d %ld %d", S.n, (long)(period + 0.5), wire_ch(0), wire_ch(1), wire_ch(2),
             t, (long)ec_pack((float)level), up);
    link_begin();
    if(!ask(q, r, sizeof r) || strcmp(r, "OK")) {
        link_end();
        free_data();
        popup_message("The box said no", NULL, ask_behind);
        return false;
    }
    uint32_t heard = cg_ms();
    char state = t >= 0 ? 'W' : 'R';
    bool stop = false, lost = false;
    int32_t v[1 + EC_COLS];
    g_live_secs = duration() * unit_secs[S.unit];
    g_trace = -1;
    while(1) {
        snprintf(q, sizeof q, "G %d", have);
        link_send(q);
        for(int lines = 0; lines <= EC_BATCH + 1; lines++) {
            int n = link_recv(r, sizeof r, 100);
            if(!n) break;
            if(n < 0) continue;                 /* damaged: asked for again */
            heard = cg_ms();
            if(r[0] == 'D' && ec_nums(r + 1, v, 1 + EC_COLS) == 1 + EC_COLS && v[0] == have && have < S.n) {
                for(int c = 0; c < EC_COLS; c++) live[c] = unpack_value(v[1 + c]);
                add_sample(have * period / 1e6, live);
            }
            if(r[0] == 'N') {
                if(r[strlen(r) - 1] != ' ') state = r[strlen(r) - 1];
                break;
            }
        }
        if(have >= S.n) break;
        if(state == 'W') {
            if(read_now()) heard = cg_ms();
            wait_draw(NULL, TR("Waiting for trigger..."));
        }
        else {
            snprintf(note, sizeof note, TR("Measuring: %d s"), have ? (int)t_data[have - 1] : 0);
            g_note = note;
            graph_draw();
            dupdate();
        }
        os_awake();             /* a measurement is not idle time, however long */
        int k = os_key_wait_watch(50);
        if(cancels(k)) stop = true;
        if(k == K_UP || k == K_DOWN) g_ch = (g_ch + (k == K_UP ? EC_COLS - 1 : 1)) % EC_COLS;
        if(!stop && cg_ms() - heard > 3000) lost = stop = true;
        if(stop) break;
    }
    g_note = NULL;
    if(stop) ask("X", r, sizeof r);
    link_end();
    if(lost) { box_on = false; popup_message("Connection lost", NULL, graph_draw); }
    else if(stop) interrupted();
    return have > 0;
}

/* Manual: a sample at each [OK] */
static bool manual(void)
{
    if(!alloc_data(S.n_manual)) { popup_message("Memory ERROR", NULL, ask_behind); return false; }
    data_manual = true;
    g_live_secs = S.n_manual + 1;
    g_trace = -1;
    char note[64];
    bool stop = false;
    key_wait_release();
    while(!go_home && have < S.n_manual) {
        bool ok = box_read();
        snprintf(note, sizeof note, TR("[OK]: Sample %d of %d"), have + 1, S.n_manual);
        g_note = note;
        graph_draw();
        dupdate();
        int k = key_wait_timeout(LIVE_MS);
        if(cancels(k)) { stop = true; break; }
        if(k == K_UP || k == K_DOWN) g_ch = (g_ch + (k == K_UP ? EC_COLS - 1 : 1)) % EC_COLS;
        if((k == K_EXE || k == K_OK) && ok) add_sample(have + 1, live);
    }
    g_note = NULL;
    if(stop) interrupted();
    return have > 0;
}

/* Start Measurement. true: there is data to show */
static bool measure(void)
{
    if(!box_read()) { popup_message("Box disconnected", NULL, ask_behind); return false; }
    g_x0 = g_x1 = NAN;
    g_ch = 0;
    bool got = S.type ? manual() : timed();
    if(got) {
        drop_empty();
        int col[EC_COLS], nc = columns(col);
        for(g_ch = 0; g_ch < nc - 1 && S.ch[col[g_ch]].kind != CH_FILE; g_ch++) ;
        if(S.ch[col[g_ch]].kind != CH_FILE) g_ch = 0;
    }
    return got;
}

//--- Graph View ----------------------------------------------------------------------------------------------------

enum { V_CH, V_NAME, V_XAXIS, V_XMIN, V_XMAX, V_YAXIS, V_YMIN, V_YMAX, V_STYLE, V_COLOR, V_COUNT_ };
static int gv_sel, gv_top;

static void view_draw(void)
{
    static char const *const name[V_COUNT_] = { "", "Name", "X-axis", " Minimum", " Maximum", "Y-axis", " Minimum", " Maximum", " Style", " Color" };
    int c = graph_col();
    double x0, x1, y0, y1;
    ranges(c, &x0, &x1, &y0, &y1);
    begin(TR(gv_sel == V_CH ? "Select the graph." : "Set the graph."));
    title(TR("Graph View"));
    for(int i = gv_top, y = 48; i < V_COUNT_ && i < gv_top + 6; i++, y += 24) {
        char v[32];
        v[0] = 0;
        bool lit = i == gv_sel;
        if(i == V_CH) {
            ch_name(c, v, sizeof v);
            field(y, v, NULL, lit, '>', false);
            continue;
        }
        switch(i) {
        case V_NAME: if(S.ch[c].kind == CH_FILE) snprintf(v, sizeof v, "%s", S.ch[c].name); else ch_name(c, v, sizeof v); break;
        case V_XAXIS: snprintf(v, sizeof v, "%s", TR(data_manual ? "Number" : "Time(s)")); break;
        case V_XMIN: number_text(x0, v, sizeof v); break;
        case V_XMAX: number_text(x1, v, sizeof v); break;
        case V_YAXIS: label(c, v, sizeof v); break;
        case V_YMIN: number_text(y0, v, sizeof v); break;
        case V_YMAX: number_text(y1, v, sizeof v); break;
        case V_STYLE: snprintf(v, sizeof v, "%s", style_name[S.ch[c].style]); break;
        }
        field(y, TR(name[i]), v, lit, i >= V_STYLE ? '>' : i == V_NAME || i == V_XAXIS || i == V_YAXIS ? 0 : 'e', false);
        if(i == V_COLOR) popup_swatch(FR_X + at_mid_x(COLON) + 18, FR_Y + y + 4, popup_colours[S.ch[c].color], lit ? OS_WHITE : OS_BLACK);
    }
    scrollbar(V_COUNT_, gv_top, 6, 48, 191);
    tabs(1);
}

static void graph_view(void)
{
    void (*behind)(void) = ask_behind;
    ask_behind = view_draw;
    gv_sel = gv_top = 0;
    while(!go_home) {
        view_draw();
        dupdate();
        int k = key_wait();
        if(k == K_HOME) { go_home = true; break; }
        if(k == K_BACK) break;
        if(k == K_UP || k == K_DOWN) gv_sel = list_step(k, gv_sel, V_COUNT_);
        if(gv_sel < gv_top) gv_top = gv_sel;
        if(gv_sel >= gv_top + 6) gv_top = gv_sel - 5;
        int c = graph_col(), y = 48 + 24 * (gv_sel - gv_top), x = at_mid_x(COLON) + 18;
        bool number = gv_sel == V_XMIN || gv_sel == V_XMAX || gv_sel == V_YMIN || gv_sel == V_YMAX;
        bool typed = number && starts_number(k);
        if(k != K_EXE && k != K_OK && !typed) continue;
        double x0, x1, y0, y1;
        ranges(c, &x0, &x1, &y0, &y1);
        if(number) {
            double *val = gv_sel == V_XMIN ? &x0 : gv_sel == V_XMAX ? &x1 : gv_sel == V_YMIN ? &y0 : &y1;
            if(!edit_row(view_draw, x, y, val, -1e9, 1e9, typed ? k : -1)) continue;
            if(x0 >= x1 || y0 >= y1) popup_message("Out of Domain", NULL, view_draw);
            else if(gv_sel <= V_XMAX) { g_x0 = x0; g_x1 = x1; }
            else { S.ch[c].ymin = y0; S.ch[c].ymax = y1; }
        }
        else if(gv_sel == V_CH) {
            int col[EC_COLS], nc = columns(col);
            static char names[EC_COLS][12];
            char const *p[EC_COLS];
            for(int i = 0; i < nc; i++) { ch_name(col[i], names[i], sizeof names[i]); p[i] = names[i]; }
            static char const *keep[EC_COLS];
            memcpy(keep, p, sizeof p);
            int got = choose("Graph", keep, nc, g_ch, view_draw);
            if(got >= 0) g_ch = got;
        }
        else if(gv_sel == V_STYLE) {
            int got = choose("Line Style", style_name, 5, S.ch[c].style, view_draw);
            if(got >= 0) S.ch[c].style = got;
        }
        else if(gv_sel == V_COLOR) {
            int got = choose("Line Color", colour_name, POPUP_COLOURS, S.ch[c].color, view_draw);
            if(got >= 0) S.ch[c].color = got;
        }
    }
    ask_behind = behind;
}

//--- the top screen and its menus ----------------------------------------------------------------------------------

enum { R_SETUP, R_START, R_CH1, R_CH2, R_CH3, R_LAST, R_ROWS };
static int m_sel;

/* a channel's picture: its graph's colour with three dots going up */
static void ch_icon(int x, int y, uint16_t colour)
{
    bar(x + 2, y, x + 25, y + 15, colour);
    bar(x, y + 2, x + 27, y + 13, colour);
    bar(x + 1, y + 1, x + 26, y + 14, colour);
    for(int i = 0; i < 3; i++) bar(x + 7 + 5 * i, y + 10 - 4 * i, x + 9 + 5 * i, y + 12 - 4 * i, OS_WHITE);
}
/* a custom sensor's */
static void lock_icon(int x, int y, uint16_t c)
{
    bar(x + 1, y, x + 4, y, c); bar(x, y + 1, x, y + 4, c); bar(x + 5, y + 1, x + 5, y + 4, c); bar(x - 1, y + 5, x + 6, y + 11, c);
}

static void main_draw(void)
{
    begin(m_sel == R_SETUP ? TR("[OK]: Change Setup") : NULL);
    bool lit = m_sel == R_SETUP;
    uint16_t fg = lit ? OS_WHITE : OS_BLACK;
    if(lit) bar(2, 26, at_right(375), 48, OS_BLACK);
    put(9, 29, OSF_MENU, fg, TR(box_on ? "Box: ESP32" : "Box: None"));
    bar(at_mid_x(193), 29, at_mid_x(193), 45, fg);
    put(at_mid_x(199), 29, OSF_MENU, fg, TR("Setup"));
    chevron(at_right(363), 32, fg);
    if(!box_on) { grey_note("Box disconnected"); tabs(0); return; }
    conic_pill(at_right(196), 49, 181, TR("Start Measurement"), m_sel == R_START);
    for(int c = 0; c < EC_COLS; c++) {
        int y = 72 + 24 * c;
        bool on = m_sel == R_CH1 + c;
        uint16_t ink = on ? OS_WHITE : OS_BLACK;
        if(on) { lit_row(y, at_right(375)); more(at_right(357), y + 4); }
        if(S.ch[c].kind == CH_FILE) lock_icon(2, y + 6, ink);
        ch_icon(9, y + 4, popup_colours[S.ch[c].color]);
        char s[64], t[24];
        double v;
        ch_name(c, s, sizeof s);
        if(channel_value(c, live[c], &v)) {
            value_text(v, S.ch[c].digits, t, sizeof t);
            snprintf(s + strlen(s), sizeof s - strlen(s), ":%s %s", t, sen[c].unit);
        }
        else snprintf(s + strlen(s), sizeof s - strlen(s), ":-");
        put(43, y, OSF_MATH, ink, s);
    }
    conic_pill(at_right(202), 143, 175, TR("Last Sampled Data"), m_sel == R_LAST);
    tabs(0);
}

static void channel_menu(int c)
{
    static char const *const top[6] = { "Sensor Menu", "Box Channel", "Decimal Digits", "Edit Value", "Line Style", "Line Color" };
    int r = menu("Tools", top, 6, 0x39, main_draw);
    chan_t *h = &S.ch[c];
    double v, raw;
    if(r == 0) {
        static char const *const sm[3] = { "Custom Sensor", "Information", "Remove Sensor" };
        int s = menu("Sensor Menu", sm, 3, 1, main_draw);
        if(s == 0) sensor_list(c);
        else if(s == 1) {
            info_n = 0;
            INFO("Sensor   :%s", h->kind == CH_FILE ? h->name : TR("Voltage"));
            INFO("Quantity :%s", sen[c].q);
            INFO("Unit     :%s", sen[c].unit);
            INFO("Box Ch.  :%d", h->num);
            info_show(main_draw);
        }
        else if(s == 2) {
            h->kind = CH_VOLT;
            h->offset = 0;
            h->ymin = h->ymax = NAN;
            channel_load(c);
        }
    }
    else if(r == 1) {
        v = h->num;
        if(ask_number("Box channel:", &v, 0, EC_CH_MAX)) { h->num = (int)v; box_read(); }
    }
    else if(r == 2) {
        v = h->digits;
        if(ask_number("Decimal Digits:", &v, 0, 7)) h->digits = (int)v;
    }
    else if(r == 3) {
        static char const *const ev[3] = { "New Value", "Reset to Zero", "Reset Value" };
        int s = menu("Edit Value", ev, 3, 0, main_draw);
        if(s < 0) return;
        if(s == 2) { h->offset = 0; return; }
        if(isnan(live[c]) || !apply(&sen[c], live[c], &raw)) { popup_message("No value to change", NULL, main_draw); return; }
        v = s == 1 ? 0 : raw + h->offset;
        if(s == 1 || ask_number("New value:", &v, -1e12, 1e12)) h->offset = v - raw;
    }
    else if(r == 4) {
        int got = choose("Line Style", style_name, 5, h->style, main_draw);
        if(got >= 0) h->style = got;
    }
    else if(r == 5) {
        int got = choose("Line Color", colour_name, POPUP_COLOURS, h->color, main_draw);
        if(got >= 0) h->color = got;
    }
}

static void sensor_information(void)
{
    info_n = 0;
    for(int c = 0; c < EC_COLS; c++)
        INFO("CH%d :%.16s %s%s%s", S.ch[c].num, S.ch[c].kind == CH_FILE ? S.ch[c].name : TR("Voltage"),
             "(", sen[c].unit, ")");
    info_show(main_draw);
}

static void setup_menu(void)
{
    static char const *const it[4] = { "Measurement Method", "Sensor Information", "Box Version", "Wiring" };
    int r = menu("Setup", it, 4, 0, main_draw);
    if(r == 0) method_screen();
    else if(r == 1) sensor_information();
    else if(r == 2) {
        info_n = 0;
        if(box_read()) {
            INFO("Box      :ESP32");
            INFO("Protocol :2");
            char t[24];
            number_text(box_min / 1000.0, t, sizeof t);
            INFO("Interval :%s ms", t);
            info_show(main_draw);
        }
        else popup_message("Box disconnected", NULL, main_draw);
    }
    else if(r == 3) wiring_help(main_draw);
}

/* Save Format > List (Overwrite, or another first list) or CSV */
static void save_format(void (*behind)(void))
{
    static char const *const it[2] = { "List", "CSV" };
    int r = menu("Save Format", it, 2, 1, behind);
    if(r == 1) save_csv(behind);
    if(r != 0) return;
    static char const *const how[2] = { "Overwrite", "Select First List" };
    r = menu("List", how, 2, 0, behind);
    if(r < 0) return;
    if(r == 1) {
        double v = S.list;
        if(!ask_number("First list [1~23]:", &v, 1, VARS_LISTS - EC_COLS)) return;
        S.list = (int)v;
    }
    to_lists(behind);
}

//--- the two tabs ---------------------------------------------------------------------------------------------------

enum { PREPARATION, GRAPH, TABLE };

os_next_t econ_main(void)
{
    key_wait_release();
    if(!inited) { inited = true; unpack(); }
    else for(int c = 0; c < EC_COLS; c++) channel_load(c);
    vars_app_hook(pack);
    go_home = false;
    int view = PREPARATION;
    m_sel = 0;
    g_trace = -1;
    g_note = NULL;
    uint32_t key_at = cg_ms(), read_at;
    box_on = false;
    ask_behind = main_draw;
    box_read();
    read_at = cg_ms();
    while(!go_home) {
        void (*draw)(void) = view == PREPARATION ? main_draw : view == GRAPH ? graph_draw : table_draw;
        ask_behind = draw;
        if(!box_on) m_sel = R_SETUP;
        draw();
        dupdate();
        int k = view == PREPARATION && cg_ms() - key_at < QUIET_MS ? key_wait_timeout(LIVE_MS) : key_wait();
        if(k < 0) {
            if(cg_ms() - read_at >= (box_on ? LIVE_MS : 3 * LIVE_MS)) { box_read(); read_at = cg_ms(); }
            continue;
        }
        key_at = cg_ms();
        if(k == K_HOME) break;
        if(k == K_PREVTAB) { view = PREPARATION; g_trace = -1; continue; }
        if(k == K_NEXTTAB) { if(view == PREPARATION) view = GRAPH; continue; }
        bool go = k == K_EXE || k == K_OK;
        if(view == PREPARATION) {
            if(k == K_BACK) break;
            if((k == K_UP || k == K_DOWN) && box_on) m_sel = list_step(k, m_sel, R_ROWS);
            if(k == K_TOOLS) {
                if(m_sel >= R_CH1 && m_sel <= R_CH3) channel_menu(m_sel - R_CH1);
                else setup_menu();
            }
            else if(!go) continue;
            else if(m_sel == R_SETUP) setup_menu();
            else if(m_sel == R_START) { if(measure()) view = GRAPH; }
            else if(m_sel == R_LAST) {
                if(have) view = GRAPH;
                else popup_message("No Data", NULL, main_draw);
            }
            else channel_menu(m_sel - R_CH1);
            continue;
        }
        int col[EC_COLS], nc = columns(col);
        if(view == GRAPH && g_trace >= 0) {
            if(k == K_BACK || go) g_trace = -1;
            if(k == K_LEFT && g_trace > 0) g_trace--;
            if(k == K_RIGHT && g_trace < have - 1) g_trace++;
            if((k == K_UP || k == K_DOWN) && nc) g_ch = (g_ch + (k == K_UP ? nc - 1 : 1)) % nc;
            continue;
        }
        if(k == K_BACK) { view = view == TABLE ? GRAPH : PREPARATION; continue; }
        if(view == GRAPH) {
            if((k == K_UP || k == K_DOWN) && nc) g_ch = (g_ch + (k == K_UP ? nc - 1 : 1)) % nc;
            if(k != K_TOOLS) continue;
            static char const *const it[5] = { "Display Table", "Analyze Graph", "Graph View", "Save Format", "Start Measurement" };
            int r = menu("Tools", it, 5, 0x0a, graph_draw);
            if(r == 4) { measure(); continue; }
            if(r < 0) continue;
            if(!have) { popup_message("No Data", NULL, graph_draw); continue; }
            if(r == 0) { view = TABLE; g_row = g_col = g_top = g_left = 0; }
            else if(r == 1) {
                static char const *const an[1] = { "Trace" };
                if(menu("Analyze Graph", an, 1, 0, graph_draw) == 0) g_trace = 0;
            }
            else if(r == 2) graph_view();
            else save_format(graph_draw);
            continue;
        }
        if(k == K_UP && g_row > 0) g_row--;
        if(k == K_DOWN && g_row < have - 1) g_row++;
        if(k == K_PGUP) g_row = g_row > TB_ROWS ? g_row - TB_ROWS : 0;
        if(k == K_PGDOWN) g_row = g_row + TB_ROWS < have ? g_row + TB_ROWS : have - 1;
        if(k == K_LEFT && g_col > 0) g_col--;
        if(k == K_RIGHT && g_col < nc) g_col++;
        if(g_row < g_top) g_top = g_row;
        if(g_row >= g_top + TB_ROWS) g_top = g_row - TB_ROWS + 1;
        if(g_col < g_left) g_left = g_col;
        if(g_col > g_left + 2) g_left = g_col - 2;
        if(k == K_TOOLS) {
            static char const *const it[2] = { "Save Format", "Start Measurement" };
            int r = menu("Tools", it, 2, 1, table_draw);
            if(r == 0) save_format(table_draw);
            if(r == 1 && measure()) view = GRAPH;
        }
    }
    return GO_HOME;
}
