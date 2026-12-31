/* CG100+ (V110LEARN): Database > Formulae, the reference a student looks up (+ on only).
   - Three pages of formulae, the chosen exam board's (board.c), each line checked against the board's own
     documents (REPORT-v110learn.md, REPORT-v110edexcel.md cite the pages). AQA's: the booklet for AS/A-level Mathematics 7356/7357 (v2.0), what the 7357 specification
     says must be known without it (Appendix B), and the GCSE 8300 Higher formulae sheet given in the paper.
     V210SHEETS: their text is cgos/sheets, written and drawn as a subject's note (docs/NOTES.md, notepage.c); a row under a
     group of formulae opens the screen that does their sums (Solve a Question, Formula Solver, Equation's forms).
   - The unit circle: the angle's point, sin, cos and tan as lengths in Graph's colours, CAST, the
     exact values and the other angles in 0-360 (0-2pi) with the same sin, cos or tan.
   - The exact values table (0, 30, 45, 60, 90).
   The look is Database's own (dbconst.c): the title in blue, 24 px rows with chevrons. */
#include "os.h"
#include "topbar.h"
#include "letters.h"
#include "osfont.h"
#include "theme.h"
#include "lines.h"
#include "gt.h"
#include "math2d.h"
#include "working.h"
#include "readtext.h"
#include "database.h"
#include "cudb.h"
#include "x_eqx.h"
#include "x_solve.h"
#include "x_formula.h"
#include "eval.h"
#include "numfmt.h"
#include "inflate.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

extern bopti_image_t img_sys_status;
bool gt_ask_number(char const *label, double *v, int first, void (*under)(void));     /* gt_graph.c */
bool keypad_type(cursor_t *c, int k);           /* gt_func.c */

#include "sheet_codes.h"         /* the rows' templates and codes */
#include "board.h"
#include "catalog.h"

/* The sheets' text is cgos/sheets, kept deflated (sheets_packed.c, tools/mksheets.py): one after the other, each ends with a 0 */
static char *text_all;          /* all of it, while a page is open */
static char *sheet_get(int n)
{
    int len;
    text_all = sheets_text(&len);
    char *s = text_all;
    if(s) for(; n; n--) s += strlen(s) + 1;
    return s;
}
static void sheet_free(void) { free(text_all); text_all = NULL; }

/* what a row opens: 1 Solve a Question's type, 2 a Formula Solver form, 3 Equation's numerical form, 4 Lines */
#define SQT(t) (0x100 | (t))        /* (a byte for the number: there are more than 32 types) */
#define FSF(n) (0x200 | (n))
static uint16_t const to[] = {          /* (tools/mksheets.py, OPENS: their words in the sheets) */
    SQT(XS_BINOM), FSF(XF_PURE), FSF(XF_PURE + 1), SQT(XS_PARTS), 0x300 | 1, 0x300 | 3, SQT(XS_SUVAT), SQT(XS_COND),     /* a-h */
    SQT(XS_BDIST), SQT(XS_NTEST), 0x400, SQT(XS_TRIANGLE), FSF(XF_PURE + 3), SQT(XS_AREA), SQT(XS_VECT), SQT(XS_SLOPE),   /* i-p */
    SQT(XS_FMA), SQT(XS_VARACC), SQT(XS_NORMAL), SQT(XS_TRIG),                                                          /* q-t */
    0x500, 0x501, 0x502, 0x503,                                                                               /* u-x: Edexcel's tables */
};

static bool stat_open(int t);
static bool go(int t)
{
    int i = t & 255;
    switch(t >> 8) {
    case 1: return xq_solve_only(i);
    case 2: return x_formula_form(i);
    case 3: return xq_num_form(i);
    case 5: return stat_open(i);            /* a statistical table */
    default: return xq_lines_form();
    }
}

/* a row's maths: the templates above, the rest Casio characters */
static void put(expr_t *e, char const *s, char const *end)
{
    static uint8_t const kind[8] = { 0, IT_FRAC, 0, IT_SQRT, IT_POW, IT_ABS, IT_LOGB, IT_INTEG };
    cursor_t c = { e, 0 };
    bool big = false;                       /* an integral with limits: drawn at the big size only (its dx), so the row is */
    while(s < end) {
        unsigned ch = (uint8_t)*s++;
        big |= ch == 7;
        if(ch == 2) m2_right(&c);
        else if(ch < 8) m2_insert_template(&c, kind[ch]);
        else {
            if((ch == 0xe5 || ch == 0xe6 || ch == 0xe7 || ch == 0x7f) && s < end) ch = ch << 8 | (uint8_t)*s++;
            m2_insert_char(&c, ch);
        }
    }
    if(!big) m2_set_small(e);
}

static expr_t *made(char const *s, char const *end)
{
    expr_t *e = m2_new(NULL, 0, false);
    if(e) put(e, s, end);
    return e;
}

//--- A page ----------------------------------------------------------------------------

static bool find_here(void);
static int go_row = -1;                 /* V200SUBJSEARCH: the line a search opens a page at */
static int left_sheet = -1;             /* V110AUDITMATHS: the page HOME left, and its place (db_resume) */
static cudb_place_t left_place;
static char const *page_title;

/* V210SHEETS: the sheet as a page of the notes: a copy, which the page gives back. The sheets are the British exam's: in another language a line
   above them says so, in Casio's letters (casio: its bytes). *at: where line row begins */
static char *sheet_page(int sheet, int row, int *n, int *at, int *casio)
{
    char const *const s = sheet_get(sheet), *const say = lang_cur != LANG_EN ? TR("These pages are in English, as in the exam") : "";
    int const m = (int)strlen(say), len = s ? (int)strlen(s) : 0;
    char *t = s ? malloc((size_t)(m + len + 3)) : NULL;
    if(t) {
        *casio = m;
        *n = sprintf(t, m ? "%s\n\n%s" : "%s%s", say, s);
        for(int i = 0; i + 1 < m; i++) if((t[i] & 0xff) == 0xe6 && (t[i + 1] & 0xff) < 0x40) { t[i + 1] = (char)(t[i + 1] + 0xc0); i++; }      /* (the second byte of a letter may be a line's end: cudb.c turns it back) */
        char const *p = t + *n - len;
        *at = row < 0 ? -1 : 0;
        for(; row > 0 && (p = strchr(p, '\n')) != NULL; row--) *at = (int)(++p - t);
    }
    sheet_free();
    return t;
}
static bool page_run(int sheet, char const *title)
{
    cudb_place_t p = { .lit = -1 };
    int row = go_row;
    if(db_resume && sheet == left_sheet) p = left_place;
    go_row = left_sheet = -1;
    db_resume = false;
    bool home = false;
    key_wait_release();
    while(!home) {
        int n, at, casio;
        char *t = sheet_page(sheet, row, &n, &at, &casio);
        if(!t) { popup_message("Not enough memory", NULL, os_clear); break; }
        page_title = title;
        p.sheet = true;
        p.casio = (int16_t)casio;
        row = -1;
        char const *const key = cudb_view_text(t, n, title, at, &p);
        if(!key) break;
        unsigned const k = strncmp(key, "open:", 5) ? 99 : (unsigned)(key[5] - 'a');
        home = !strcmp(key, "HOME") || (!strcmp(key, "find") && find_here()) || (k < sizeof to / sizeof *to && go(to[k]));
        key_wait_release();
    }
    if(home) { left_sheet = sheet; left_place = p; }
    return home;
}

//--- The unit circle ---------------------------------------------------------------------

#define CX 72
#define CY 104
#define RAD 60
#define RED 0xf800
#define BLUE 0x001f
#define GREEN 0x07e0

static double deg = 30;
static bool in_rad;

static void line(int x0, int y0, int x1, int y1, uint16_t c)
{
    int dx = abs(x1 - x0), dy = -abs(y1 - y0), sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1, err = dx + dy;
    while(1) {
        if(y0 >= 23 && y0 < FR_H) dpixel(FR_X + x0, FR_Y + y0, c);
        if(x0 == x1 && y0 == y1) break;
        int e2 = 2 * err;
        if(e2 >= dy) { err += dy; x0 += sx; }
        if(e2 <= dx) { err += dx; y0 += sy; }
    }
}

/* (whole degrees d that are a multiple of 30 or 45) the exact value: "1/2", "-root3/2" ... with the templates; NULL when not one */
static int special(double d)
{
    int i = (int)lround(d);
    return fabs(d - i) < 1e-9 && (i % 30 == 0 || i % 45 == 0) ? (i % 360 + 360) % 360 : -1;
}
static char const *const val[5] = { "0", F "1" N "2" N, F R "2" N N "2" N, F R "3" N N "2" N, "1" };
static char const *const tval[5] = { "0", F R "3" N N "3" N, "1", R "3" N, NULL };
static int ref_i(int r) { return r == 0 ? 0 : r == 30 ? 1 : r == 45 ? 2 : r == 60 ? 3 : 4; }

/* v to 4 decimal places, trailing zeros dropped (a value that is not exact: shown after "≈") */
static void dec4(double v, char *out)
{
    long n = lround(fabs(v) * 10000);
    int k = sprintf(out, "%s%ld.%04ld", n && v < 0 ? NG : "", n / 10000, n % 10000);
    while(out[k - 1] == '0') out[--k] = 0;
    if(out[k - 1] == '.') out[k - 1] = 0;
}

/* sin (f 0), cos (1) or tan (2) of d into out, exact for a special angle (true), else to 4 decimal
   places (false); *def false: undefined */
static bool value(int f, double d, char *out, bool *def)
{
    int s = special(d);
    *def = true;
    if(s >= 0) {
        if(f == 1) s = (s + 90) % 360;          /* cos d = sin(d + 90) */
        int r = s % 180, neg;
        if(f == 2) { neg = r > 90; if(r > 90) r = 180 - r; }
        else { neg = s > 180; if(r > 90) r = 180 - r; }
        char const *v = (f == 2 ? tval : val)[ref_i(r)];
        if(!v) { *def = false; return true; }
        sprintf(out, "%s%s", neg && r ? NG : "", v);
        return true;
    }
    double a = d * M_PI / 180, v = f == 0 ? sin(a) : f == 1 ? cos(a) : tan(a);
    if(f == 2 && fabs(cos(a)) < 1e-12) { *def = false; return true; }
    dec4(v, out);
    return false;
}

/* d in the unit shown first, then the other (both false: that one only). Whole degrees: exact (33°, 11π/60);
   else to 4 decimal places after "≈". Returns whether the first is exact */
static bool angle_text(double d, char *out, bool both)
{
    char a[40], b[40];
    int i = (int)lround(d);
    bool whole = fabs(d - i) < 1e-9;
    if(whole) {
        sprintf(a, "%d" DEG, i);
        int g = i, h = 180;
        while(h) { int t = g % h; g = h; h = t; }
        int p = g ? i / g : 0, q = g ? 180 / g : 1;
        if(!p) strcpy(b, "0");
        else if(!both && special(d) < 0) dec4(d * M_PI / 180, b);      /* (a list of them: short) */
        else {
            char k[8] = "";
            if(p != 1) sprintf(k, "%d", p);
            if(q == 1) sprintf(b, "%s" PI, k);
            else sprintf(b, F "%s" PI N "%d" N, k, q);
        }
    }
    else {
        dec4(d, a);
        strcat(a, DEG);
        dec4(d * M_PI / 180, b);
    }
    bool exact = whole && (!in_rad || both || special(d) >= 0 || !i);
    if(!both) strcpy(out, in_rad ? b : a);
    else sprintf(out, "%s%s%s", in_rad ? b : a, whole ? "=" : APX, in_rad ? a : b);
    return exact;
}

/* a row of n pieces of text and maths, piece i at frame x[i] (its middle: mid), in fg[i], their main
   lines level, its top at y; returns its height */
static int row(int y, int n, char const *const *s, int const *x, uint16_t const *fg, bool mid)
{
    wvline_t l[6];
    expr_t *e[6];
    int U = 0, D = 0;
    wv_flat = 2;                            /* (the columns' places are for Casio's letters) */
    for(int i = 0; i < n; i++) {
        e[i] = made(s[i], s[i] + strlen(s[i]));
        l[i].e = NULL;
        if(!e[i] || !wv_wrap(e[i], &l[i], 0, 1, 400)) continue;
        if(l[i].up > U) U = l[i].up;
        if(l[i].down > D) D = l[i].down;
    }
    /* a value too wide for the column after it (a decimal): that column goes under it */
    int under = 0;
    if(n == 3 && !mid && l[1].e && l[2].e && x[1] + wv_line_w(&l[1]) + 12 > x[2]) under = l[2].up + l[2].down + 1;
    for(int i = 0; i < n; i++) {
        if(l[i].e) {
            int xu = FR_W - 8 - wv_line_w(&l[i]);       /* (its place under the value, or further left to fit) */
            if(i == 2 && under) wv_draw_at(&l[i], xu < x[1] ? xu : x[1], y + U + D + 1, fg[i], 23, FR_H);
            else wv_draw_at(&l[i], x[i] - (mid ? wv_line_w(&l[i]) / 2 : 0), y + U - l[i].up, fg[i], 23, FR_H);
        }
        m2_free(e[i]);
    }
    wv_flat = 0;
    return U + D + 3 + under;
}

static void circle_draw(void)
{
    FONT_PLACE(FP_FORM);              /* (answers and a drawing, no notes) */
    os_clear();
    db_status("Unit Circle");
    /* the axes, the circle, the CAST letters (this quadrant's lit) */
    drect(FR_X + CX - RAD - 10, FR_Y + CY, FR_X + CX + RAD + 10, FR_Y + CY, OS_BLACK);
    drect(FR_X + CX, FR_Y + CY - RAD - 10, FR_X + CX, FR_Y + CY + RAD + 10, OS_BLACK);
    int const box[4] = { 0, 23, FR_W - 1, FR_H - 1 };          /* V200SMOOTH */
    if(!ln_arc(box, CX, CY, RAD, 0, 2 * M_PI, OS_BLACK, GT_THIN))
    for(int t = 0; t < 360; t++) {
        double a = t * M_PI / 180;
        dpixel(FR_X + CX + (int)lround(RAD * cos(a)), FR_Y + CY - (int)lround(RAD * sin(a)), OS_BLACK);
    }
    int s = (int)floor(fmod(deg, 360) + 360) % 360;
    bool axis = fabs(fmod(deg, 90)) < 1e-9;
    int q = axis ? -1 : s / 90;
    static char const cast[4] = { 'A', 'S', 'T', 'C' };
    for(int i = 0; i < 4; i++) {
        char t[2] = { cast[i], 0 };
        int x = CX + (i == 0 || i == 3 ? 24 : -32), y = CY + (i < 2 ? -40 : 22);
        if(i != q) os_text(FR_X + x, FR_Y + y, OSF_MENU, 0x8410, t);
    }
    /* the point, its cos (blue), sin (red), tan on the tangent at (1, 0) (green) */
    double a = deg * M_PI / 180, c = cos(a), sn = sin(a);
    int px = CX + (int)lround(RAD * c), py = CY - (int)lround(RAD * sn);
    for(int w = 0; w < 2; w++) {
        line(CX, CY - w, px, CY - w, BLUE);
        line(px + w, CY, px + w, py, RED);
    }
    if(fabs(c) > 1e-9) {
        double t = sn / c;
        double lo = (double)(CY - at_bottom(178) + 4) / RAD;     /* (above the angle under the circle) */
        int ty = CY - (int)lround(RAD * (t > 2 ? 2 : t < lo ? lo : t));
        line(CX + RAD, CY, CX + RAD, ty, GREEN);
        line(CX + RAD + 1, CY, CX + RAD + 1, ty, GREEN);
        if(!ln_line(box, CX, CY, CX + RAD, ty, 0x8410, GT_THIN))
        line(CX, CY, CX + RAD, ty, 0x8410);         /* (OP carried on to the tangent) */
    }
    if(axis || !ln_line(box, CX, CY, CX + RAD * c, CY - RAD * sn, OS_BLACK, GT_NORMAL)) {
        line(CX, CY, px, py, OS_BLACK);
        line(CX + 1, CY, px + 1, py, OS_BLACK);
    }
    if(q >= 0) {                            /* CRITSUBJECTSFIX: this quadrant's letter over the lines (120°: sin's went through it) */
        char t[2] = { cast[q], 0 };
        int x = CX + (q == 0 || q == 3 ? 24 : -32), y = CY + (q < 2 ? -40 : 22);
        drect(FR_X + x - 4, FR_Y + y - 2, FR_X + x + 11, FR_Y + y + 18, OS_WHITE);
        drect(FR_X + x - 3, FR_Y + y - 1, FR_X + x + 10, FR_Y + y + 17, OS_BLACK);
        os_text(FR_X + x, FR_Y + y, OSF_MENU, OS_WHITE, t);
    }
    drect(FR_X + px - 2, FR_Y + py - 2, FR_X + px + 2, FR_Y + py + 2, OS_BLACK);
    if(!ln_arc(box, CX, CY, 14, 0, a, OS_BLACK, GT_THIN))
    for(int t = 0; t <= 60; t++) {          /* the angle, from the x axis */
        double b = a * t / 60;
        dpixel(FR_X + CX + (int)lround(14 * cos(b)), FR_Y + CY - (int)lround(14 * sin(b)), OS_BLACK);
    }
    /* the angle in both units under the circle (as Trace's readout); on the right each value and every
       angle in one turn that has it */
    char tx[120], v[60];
    angle_text(deg, v, true);
    sprintf(tx, TH "=%s", v);
    char const *p[3] = { tx };
    int xs[3] = { 4, 0, 0 };
    uint16_t fg[3] = { OS_BLACK, OS_BLACK, OS_BLACK };
    row(at_bottom(178), 1, p, xs, fg, false);
    int x0 = at_right(146), y = 26;
    char const *hd = in_rad ? "Same, 0" LE TH "<2" PI : "Same, 0" LE TH "<360" DEG;
    os_text(FR_X + FR_W - 4 - os_text_width(OSF_MENU, hd), FR_Y + y, OSF_MENU, BLUE, hd);
    y += 22;
    static uint16_t const col[3] = { RED, BLUE, GREEN };
    for(int f = 0; f < 3; f++) {
        char an[60] = "", lab[16];
        bool def, ex = value(f, deg, v, &def);
        sprintf(lab, "%s %s%s", f == 0 ? "sin" : f == 1 ? "cos" : "tan", TH, ex ? "=" : APX);
        if(def) {
            /* the same value: d and 180-d (sin), 360-d (cos), d+180 (tan) */
            double d = fmod(fmod(deg, 360) + 360, 360), e = fmod((f == 0 ? 180 - d : f == 1 ? 360 - d : d + 180) + 360, 360);
            if(e < d) { double k = d; d = e; e = k; }
            char x1[40], x2[40];
            angle_text(d, x1, false);
            angle_text(e, x2, false);
            if(fabs(e - d) < 1e-9) strcpy(an, x1);
            else sprintf(an, "%s, %s", x1, x2);
        }
        char const *ps[3] = { lab, def ? v : "undefined", an };
        int xx[3] = { x0, x0 + os_text_width(OSF_MENU, lab), x0 + 116 };
        uint16_t cc[3] = { col[f], OS_BLACK, OS_BLACK };
        y += row(y, 3, ps, xx, cc, false);
    }
    static char const *const qs[5] = { "A: all are +", "S: only sin is +", "T: only tan is +", "C: only cos is +", "On an axis" };
    os_text(FR_X + x0, FR_Y + y + 2, OSF_MENU, OS_BLACK, qs[q < 0 ? 4 : q]);
}

static bool table_run(void);
static int tools(bool table, void (*behind)(void));

static bool circle_run(void)
{
    key_wait_release();
    while(1) {
        circle_draw();
        dupdate();
        int k = key_wait();
        if(k == K_HOME) return true;
        if(k == K_BACK) return false;
        if(k == K_CATALOG) { if(find_here()) return true; continue; }
        if(k == K_SHIFT) { keypad_type(&(cursor_t){ NULL, 0 }, k); continue; }     /* (SHIFT 7: pi) */
        if(k == K_RIGHT || k == K_LEFT) {       /* the next angle of 30 or 45 degrees round */
            int d = k == K_RIGHT ? 1 : -1, n = (int)(d > 0 ? floor(deg + 1e-9) : ceil(deg - 1e-9));
            do n += d; while(special(n) < 0);
            deg = (n % 360 + 360) % 360;
        }
        if(k == K_UP) deg = fmod(floor(deg + 1e-9) + 1, 360);
        if(k == K_DOWN) deg = fmod(ceil(deg - 1e-9) + 359, 360);
        if(k == K_TOOLS && tools(false, circle_draw) == 2 && table_run()) return true;
        if(k == K_0 || k == K_DOT || k == K_MINUS || (k >= K_1 && k <= K_3) || (k >= K_4 && k <= K_6) || (k >= K_7 && k <= K_9)) {
            double v;
            lt_ask = true;                  /* (letters.h) */
            bool got = gt_ask_number(in_rad ? TH " (rad):" : TH " (" DEG "):", &v, k, circle_draw);
            lt_ask = false;
            if(got) {
                if(in_rad) v = v * 180 / M_PI;
                if(fabs(v - round(v)) < 1e-9) v = round(v);
                deg = fmod(fmod(v, 360) + 360, 360);
            }
            key_wait_release();
        }
        keypad_mod_clear();
    }
}

//--- The exact values ----------------------------------------------------------------------

static void table_draw(void)
{
    FONT_PLACE(FP_FORM);
    os_clear();
    db_status("Exact Values");
    static char const *const head[5] = { "0" DEG, "30" DEG, "45" DEG, "60" DEG, "90" DEG };
    static char const *const radn[5] = { "0", F PI N "6" N, F PI N "4" N, F PI N "3" N, F PI N "2" N };
    static char const *const lab[4] = { TH, "sin " TH, "cos " TH, "tan " TH };
    static uint8_t const at[5] = { 0, 30, 45, 60, 90 };
    int y = 26;
    for(int r = 0; r < 4; r++) {
        char v[5][40];
        char const *s[6] = { lab[r] };
        int x[6] = { 4 };
        uint16_t fg[6] = { OS_BLACK, OS_BLACK, OS_BLACK, OS_BLACK, OS_BLACK, OS_BLACK };
        for(int c = 0; c < 5; c++) {
            bool def = true;
            if(r) value(r - 1, at[c], v[c], &def);
            s[c + 1] = r == 0 ? (in_rad ? radn : head)[c] : def ? v[c] : "undefined";
            x[c + 1] = at_mid_x(70 + 64 * c);
        }
        /* (the label at its left, the values each in the middle of its column) */
        row(y, 1, s, x, fg, false);
        y += row(y, 5, s + 1, x + 1, fg, true) + 4 * !r;
        if(!r) for(int i = 4; i < FR_W - 8; i += 2) dpixel(FR_X + i, FR_Y + y - 3, OS_BLACK);
    }
}

/* TOOLS: Degree or Radian (both screens), and from the unit circle the table */
static int tools(bool table, void (*behind)(void))
{
    popitem_t it[3] = { { "Degree", NULL, POP_CHECK_ANY | (in_rad ? 0 : POP_CHECK) }, { "Radian", NULL, POP_CHECK_ANY | (in_rad ? POP_CHECK : 0) },
                        { "Exact Values", NULL, POP_CHEVRON } };
    int r = popup_list(table ? "Exact Values" : "Unit Circle", it, table ? 2 : 3, in_rad, behind);
    if(r == 0 || r == 1) in_rad = r;
    key_wait_release();
    return r;
}

static bool table_run(void)
{
    key_wait_release();
    while(1) {
        table_draw();
        dupdate();
        int k = key_wait();
        if(k == K_HOME) return true;
        if(k == K_BACK || k == K_EXE || k == K_OK || k == K_AC) return false;
        if(k == K_CATALOG) { if(find_here()) return true; continue; }
        if(k == K_TOOLS && !board_gcse()) tools(true, table_draw);       /* (Degree or Radian: GCSE has no radians) */
    }
}

//--- The statistical tables (V110EDEXCEL: Edexcel prints them in its booklet) -----------------

#include "sheet_tables.h"         /* the printed ones, cgos/sheets: here, as HOME's search has no use for them */
static char const *const stat_names[4] = { "Binomial Cumulative", "Percentage Points", "Correlation (PMCC)", "Random Numbers" };
static uint8_t const bn[] = { 5, 6, 7, 8, 9, 10, 12, 15, 20, 25, 30, 40, 50 };     /* the booklet's n */
#define NBN (int)sizeof bn

/* P(X <= x) for B(n, p), p = 5k %, to 4 decimal places as printed (0.03125 is printed 0.0312) */
static int bin_cdf(int n, int k, int x)
{
    double p = k * 0.05, t = pow(1 - p, n), s = 0;
    for(int i = 0; i <= x; i++) { s += t; t *= p * (n - i) / ((1 - p) * (i + 1)); }
    return (int)floor(s * 10000 + (n == 5 && k == 10 && !x ? 0 : 0.5 + 1e-9));
}
/* its rows: to the first x where p = 0.50 gives 1.0000, or n - 1 */
static int bin_rows(int n)
{
    int x = 0;
    while(x < n - 1 && bin_cdf(n, 10, x) < 10000) x++;
    return x + 1;
}

/* column c of a tab-separated row */
static void col_of(char const *s, int c, char *out)
{
    for(; c > 0 && *s; s++) c -= *s == '\t';
    int n = (int)strcspn(s, "\t\n");
    memcpy(out, s, n);
    out[n] = 0;
}

static bool stat_open(int t)
{
    FONT_PLACE(FP_FORM);
    int ni = 5, half = 0, tp = 0;           /* (n = 10 first) */
    char const *s = t ? sheet_tables[t - 1] : NULL;
    char const *rows[40];
    int nr = 0;
    for(; s && *s && nr < 40; s++) { rows[nr++] = s; s = strchr(s, '\n'); if(!s) break; }
    key_wait_release();
    bool home = false;
    while(1) {
        int n = bn[ni], tot = t == 0 ? bin_rows(n) : t == 3 ? nr : nr - 1;
        int y0 = t == 3 ? 28 : 70, pitch = 20, vis = (FR_H - y0) / pitch, cols = t == 1 ? 4 : t == 3 ? 20 : 6;
        int most = tot > vis ? tot - vis : 0;
        if(tp > most) tp = most;
        os_clear();
        db_status(stat_names[t]);
        char b[80];
        if(t < 3) {
            if(t) strcpy(b, t == 1 ? "Normal: P(Z>z)=p, where Z~N(0, 1)" : "Critical values: level, one-tailed test");
            else sprintf(b, "P(X" LE "x), where X~B(%d, p)", n);
            os_text(FR_X + 8, FR_Y + 28, OSF_MENU, OS_BLACK, b);
            if(!t) {
                char const *h = "LEFT/RIGHT: p, n";
                os_text(FR_X + FR_W - 10 - os_text_width(OSF_MENU, h), FR_Y + 28, OSF_MENU, 0x8410, h);
            }
        }
        for(int r = t == 3 ? 0 : -1; r + tp < tot && (r < 0 || page_row(y0 + pitch * r, pitch, y0, TO_PAGE)); r++, page_row_end()) for(int c = 0; c < cols; c++) {
            int x = tp + r;
            if(t) col_of(rows[r < 0 ? 0 : t == 3 ? x : x + 1], c, b);
            else if(r < 0) { if(c) sprintf(b, "%s0.%02d", c == 1 ? "p=" : "", 5 * (c + 5 * half)); else strcpy(b, "x"); }
            else if(!c) sprintf(b, "%d", x);
            else { int v = bin_cdf(n, c + 5 * half, x); sprintf(b, "%d.%04d", v / 10000, v % 10000); }
            /* (the columns end at the same x: numbers of one length) */
            int xr = t == 3 ? 21 + 37 * (c / 2) + 17 * (c & 1) : t == 1 ? 80 + 84 * c : 36 + 64 * c;
            osfont_t f = t == 1 ? OSF_MENU : OSF_NARROW;     /* (six columns, or twenty) */
            os_text(FR_X + at_mid_x(xr) - os_text_width(f, b), FR_Y + (r < 0 ? 49 : y0 + pitch * r), f, r < 0 ? 0x001f : OS_BLACK, b);
        }
        if(most) {                              /* the scrollbar, as page_draw's */
            int track = FR_H - y0 - 2, len = track * vis / tot, t0 = y0 + (track - len) * tp / most, x = FR_X + LIST_SB_X;
            drect(x, FR_Y + t0, x, FR_Y + t0 + len - 1, OS_BLACK);
            drect(x - 1, FR_Y + t0 + 1, x + 1, FR_Y + t0 + len - 2, OS_BLACK);
        }
        dupdate();
        int k = key_wait();
        if(k == K_HOME || (k == K_CATALOG && find_here())) { home = true; break; }
        if(k == K_BACK) break;
        if(k == K_DOWN || k == K_UP) tp = list_step(k, tp, most + 1);      /* V200HOLD */
        if(k == K_PGDOWN) tp += vis;
        if(k == K_PGUP) tp = tp > vis ? tp - vis : 0;
        page_on(k, tp, most + 1);
        if(!t && (k == K_RIGHT || k == K_LEFT)) {       /* p up to 0.25, p to 0.50, then the next n */
            int i = (2 * ni + half + (k == K_RIGHT ? 1 : 2 * NBN - 1)) % (2 * NBN);
            if(i / 2 != ni) tp = 0;
            ni = i / 2;
            half = i & 1;
        }
    }
    return home;
}

//--- Formulae --------------------------------------------------------------------------------

/* a list of pages: Formulae's own, the tables' */
static int list_at, left_item = -1;     /* V110AUDITMATHS: the row lit first; the item HOME left (db_resume) */
static char const *const *run_names;
/* (the names too long for a row's big letters, with the numbers on or without) */
static char const *run_name(int i, bool list)
{
    static char const *const small[][2] = { { "Binomial Cumulative", "Binomial Tables" }, { "Statistics in Words", "Stats in Words" } };
    if(list) {
        for(unsigned k = 0; k < sizeof small / sizeof *small; k++) if(!strcmp(run_names[i], small[k][0])) return small[k][1];
        return NULL;
    }
    return run_names[i];
}
#ifdef M2_HOST
void learn_fit_all(void)
{
    char const *const *const t[] = { learn_items, learn_words, stat_names };
    int const n[] = { 7, 2, 4 };
    for(int k = 0; k < 3; k++) for(int i = 0; i < n[k]; i++) { run_names = t[k]; menu_name_fit(run_name(i, false), run_name(i, true)); }
}
#endif
static bool list_run(char const *title, char const *const *names, int n, bool (*open)(int))
{
    int at = list_at, top = 0;
    list_at = 0;
    if(db_resume && names == learn_words && left_sheet >= 0) {     /* (HOME left one of its pages: back there) */
        at = left_sheet == SH_WORDS;
        if(open(at)) return true;
    }
    db_resume = false;
    while(1) {
        run_names = names;
        menu_find = find_here;
        int p = menu_list(title, run_name, n, &at, &top);
        if(p == -2) { list_at = at; return true; }
        if(p < 0) return false;
        if(open(at)) return true;
    }
}

/* a board with names of its own for all three pages lists them by those (GCSE); the row at i of its list */
static bool row_open(int at) { return learn_open(board()->row[at]); }

static bool words_open(int i) { return page_run(i ? SH_WORDS : SH_LDS, learn_words[i]); }

/* item i's page (true: HOME was pressed); 7, 8: Edexcel's data set and words, straight there */
bool learn_open(int i)
{
    in_rad = ev_angle == ANGLE_RAD && !board_gcse();         /* as Calculate's angle setting, till TOOLS changes it */
    board_t const *b = board();
    bool home = i < 3 ? page_run(b->sheet[i], b->title[i] ? b->title[i] : learn_items[i])
              : i > 6 ? words_open(i - 7) : i == 6 ? list_run(learn_items[6], learn_words, 2, words_open)
              : i == 3 ? circle_run() : i == 4 ? table_run() : list_run(learn_items[5], stat_names, 4, stat_open);
    left_item = home ? i : -1;
    return home;
}

/* V200SUBJSEARCH: its page from a line of it on */
bool learn_open_at(int i, int row)
{
    db_resume = false;
    go_row = row;
    bool home = learn_open(i);
    go_row = -1;
    return home;
}
/* CATALOG in any of its lists and pages. Another page may open from there: what this one needs is kept */
static bool find_here(void)
{
    char *text = text_all;
    char const *const *names = run_names;
    char const *title = page_title;
    double d = deg;
    bool rad = in_rad;
    find_t f = { .subject = FIND_LEARN, .name = board()->formulae };
    text_all = NULL;
    bool home = find_in_subject(&f);
    text_all = text;
    run_names = names;
    page_title = title;
    deg = d;
    in_rad = rad;
    return home;
}

bool learn_run(void)
{
    int i = db_resume ? left_item : -1;
    if(!db_resume) list_at = 0;
    if(i >= 0) {
        if(learn_open(i)) return true;
        for(int r = 0; r < board()->nrow; r++) if(board()->row[r] == (i > 6 ? 6 : i)) list_at = r;
    }
    char const *names[7];
    for(int r = 0; r < board()->nrow; r++) names[r] = learn_item_name(board()->row[r]);
    return list_run(board()->formulae, names, board()->nrow, row_open);
}
