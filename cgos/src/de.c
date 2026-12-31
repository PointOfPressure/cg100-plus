/* CG100+ (V210DE): Slope Field: the Setup tab, the examples and the record (de.h). The rows and their keys are those of
   the Equation app's own forms (x_eqx.c): EXE goes down, OK or a digit opens a row, EXE on Execute draws. */
#include "de.h"
#include "apps.h"
#include "catalog.h"
#include "conic.h"
#include "eqapp.h"
#include "eval.h"
#include "gt.h"
#include "os.h"
#include "osfont.h"
#include "printed.h"
#include "settings.h"
#include "coldstr.h"
#include "cas.h"
#include "theme.h"
#include "vars.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define TOP 48
#define WINDOW 144
#define GREY 0x8410
#define BLUE 0x001f
#define SQ "\xe5\xc2"

int de_kind;
de_in_t de_in[4];
bool de_home;
static uint32_t letters[4];             /* the letters in each kind's equations, as last read */
static int line, off;
static bool changed[4] = { true, true, true, true };    /* since the graph was drawn */
static void (*under)(void);

enum { R_KIND, R_EQN, R_LET, R_T0, R_ST, R_END, R_EXE };
typedef struct { uint8_t type, a, b; } row_t;
static row_t rows[64];
static int nrows;

static char const *const kind_name[4] = { "First Order", "Second Order", "Two Equations", "Three Equations" };
static char const *const eq_label[4][3] = { { "dy/dx=" }, { "d" SQ "y/dx" SQ "=" }, { "dx/dT=", "dy/dT=" }, { "dx/dT=", "dy/dT=", "dz/dT=" } };
static char const *const st_label[4][3] = { { "x=", "y=" }, { "y=", "dy/dx=" }, { "x=", "y=" }, { "x=", "y=", "z=" } };
static int typed_eqs(int k) { return k == DE_TWO ? 2 : k == DE_THREE ? 3 : 1; }

static void make_rows(void)
{
    de_in_t *d = &de_in[de_kind];
    int n = 0;
    if(d->nst < 1) d->nst = 1;
    rows[n++] = (row_t){ R_KIND, 0, 0 };
    for(int i = 0; i < typed_eqs(de_kind); i++) rows[n++] = (row_t){ R_EQN, i, 0 };
    for(int v = 0; v < 26; v++) if(letters[de_kind] >> v & 1) rows[n++] = (row_t){ R_LET, v, 0 };
    if(de_kind) rows[n++] = (row_t){ R_T0, 0, 0 };
    for(int i = 0; i < d->nst; i++) for(int j = 0; j < de_width(de_kind); j++) rows[n++] = (row_t){ R_ST, i, j };
    if(de_kind) rows[n++] = (row_t){ R_END, 0, 0 };
    rows[n++] = (row_t){ R_EXE, 0, 0 };
    nrows = n;
    if(line >= n) line = n - 1;
}
/* where a row's formula is kept (not a letter's: that is the shared memory) */
static expr_t **slot(row_t const *r)
{
    de_in_t *d = &de_in[de_kind];
    switch(r->type) {
    case R_EQN: return &d->eq[r->a];
    case R_T0: return &d->t0;
    case R_ST: return &d->st[r->a][r->b];
    case R_END: return &d->end;
    }
    return NULL;
}

//--- drawing --------------------------------------------------------------------------------

static expr_t const *typing_e;
static cursor_t const *typing_c;

static expr_t *small_of(expr_t const *e)
{
    int w, up, down;
    m2_measure(e, &w, &up, &down);
    if(up <= 0 && down <= 24 && w <= 190) return NULL;      /* (or too long for its row) */
    expr_t *s = m2_copy(e, NULL, 0);
    if(s) m2_set_small(s);
    return s;
}
static int row_h(int i)
{
    int w, up, down;
    if(typing_e && i == line) {
        m2_measure(typing_e, &w, &up, &down);
        return up > 6 || down > 24 ? up + (down > 24 ? down : 24) + 2 : 24;
    }
    expr_t **e = slot(&rows[i]), *s = e && *e ? small_of(*e) : NULL;
    if(!s) return 24;
    m2_small_mid = true;
    m2_measure(s, &w, &up, &down);
    m2_small_mid = false;
    m2_free(s);
    return up + down > 24 ? up + down + 2 : 24;
}
static int row_y(int i) { int y = 0; for(int j = 0; j < i; j++) y += row_h(j); return y; }

static void draw_row(int i, int y, int rh, bool sb)
{
    row_t const *r = &rows[i];
    bool now = typing_e && i == line, lit = i == line && !now;
    int my = y + (rh - 24) / 2;
    char t[40];
    if(r->type == R_EXE) { conic_pill(at_right(290), my, 89, "Execute", lit); return; }
    uint16_t fg = lit ? OS_WHITE : OS_BLACK;
    if(lit) {
        eq_bar(0, y, list_end(sb), y + rh - 1, OS_BLACK);
        theme_sel_rect(FR_X, FR_Y + y, FR_X + list_end(sb), FR_Y + y + rh - 1);
        conic_mask(CM_PENCIL, at_right(362) - 362, my - 72, OS_WHITE);
    }
    if(r->type == R_KIND) {
        int x = eq_put(18, my, OSF_MATH, fg, "Type:");
        eq_put(x + 6, my + 3, OSF_MENU, fg, kind_name[de_kind]);
        if(de_kind == DE_SECOND) {
            snprintf(t, sizeof t, "%c is dy/dx", m2_shown_letter('D'));
            eq_put(at_right(358) - os_text_width(OSF_MENU, t), my + 3, OSF_MENU, lit ? fg : GREY, t);
        }
        return;
    }
    char const *lab = t, *tag = NULL;
    t[0] = 0;
    if(r->type == R_EQN) lab = eq_label[de_kind][r->a];
    if(r->type == R_LET) snprintf(t, sizeof t, "%c=", m2_shown_letter('A' + r->a));
    if(r->type == R_T0) lab = de_kind == DE_SECOND ? "x=" : "T=";
    if(r->type == R_END) lab = de_kind == DE_SECOND ? "To x=" : "To T=";
    if(r->type == R_ST) lab = st_label[de_kind][r->b];
    if(r->type == R_T0) tag = "Start";
    if(r->type == R_ST && !r->b) {
        static char s[16];
        if(r->a || de_in[de_kind].nst > 1) snprintf(s, sizeof s, "Start %d", r->a + 1);
        else snprintf(s, sizeof s, "Start");
        if(r->a || !de_kind) tag = s;
    }
    int x = eq_put(18, my, OSF_MATH, fg, lab), x1 = at_right(358);
    if(tag && !now) {
        int w = os_text_width(OSF_MENU, tag);
        eq_put(x1 - w, my + 3, OSF_MENU, lit ? fg : GREY, tag);
        x1 -= w + 6;
    }
    if(now) {
        int w, up, down;
        m2_measure(typing_e, &w, &up, &down);
        field_line(typing_e, typing_c, x, at_right(377), rh > 24 ? y + 1 + up : y, rh > 24 ? y : y - up, y + rh - 1);
        return;
    }
    if(r->type == R_LET) { conic_value_draw(vars_alpha_d(r->a), x, my, fg); return; }
    expr_t *e = *slot(r);
    if(!e) {
        if(r->type == R_T0) eq_put(x, my, OSF_MATH, lit ? fg : GREY, "0");
        else if(r->type == R_END) eq_put(x, my, OSF_MATH, lit ? fg : GREY, "10");
        else eq_put(x, my, OSF_MATH, fg, "?");
        return;
    }
    m2_clip_x(x, x1);
    expr_t *s = small_of(e);
    if(s) {
        int w, up, down;
        m2_small_mid = true;
        m2_measure(s, &w, &up, &down);
        m2_draw_color(s, x, y + (rh - up - down) / 2 + up, fg);
        m2_small_mid = false;
        m2_free(s);
    }
    else m2_draw_color(e, x, my, fg);
    m2_clip_x(-1000, 1000);
}

void de_draw_setup(void)
{
    make_rows();
    int was = ev_angle;
    ev_angle = ANGLE_RAD;               /* (the status bar: radians here, whatever the setting) */
    eq_blank();
    ev_angle = was;
    eq_put(0, 24, OSF_MATH, BLUE, "Slope Field");
    int all = row_y(nrows), y0 = row_y(line), y1 = y0 + row_h(line);
    if(line < nrows - 1) y1 += row_h(line + 1);
    if(y1 - off > WINDOW) off = y1 - WINDOW;
    if(y0 < off) off = y0;
    if(all <= WINDOW) off = 0;
    bool sb = all > WINDOW;
    for(int i = 0; i < nrows; i++) {
        int y = TOP + row_y(i) - off, rh = row_h(i);
        if(!page_row(y, rh, TOP, TO_TABS)) continue;
        draw_row(i, y, rh, sb);
        page_row_end();
    }
    if(sb) {
        int track = at_bottom(192) - TOP, a = TOP + track * off / all, b = TOP + track * (off + WINDOW) / all - 1;
        eq_bar(LIST_SB_X, a, LIST_SB_X, b, OS_BLACK);
        eq_bar(LIST_SB_X - 1, a + 1, LIST_SB_X + 1, b - 1, OS_BLACK);
    }
    conic_tabs(2);
}

//--- reading --------------------------------------------------------------------------------

bool de_text(char const *s, expr_t *e)
{
    /* the keys' own tokens: sin( and the others are one item each */
    static struct { char const *s; uint16_t code; } const tk[3] = { { "sin(", TOK_SIN }, { "cos(", TOK_COS }, { "ln(", TOK_LN } };
    cursor_t c = { e, 0 };
    while(*s) {
        int k = 0;
        while(k < 3 && strncmp(s, tk[k].s, strlen(tk[k].s))) k++;
        if(k < 3) { m2_insert_char(&c, tk[k].code); s += strlen(tk[k].s); continue; }
        char one[2] = { *s == 'x' ? '\x90' : *s == '*' ? '\xA9' : *s, 0 };
        m2_insert_string(&c, one);
        s++;
    }
    return true;
}
void de_num_text(double v, char *out, int size)
{
    if(fabs(v) < 1e-12) v = 0;
    char t[40];
    snprintf(t, sizeof t, "%.6g", v);
    gt_num_text(strtod(t, NULL), out, size);
}

static void read_letters(void)
{
    char a[3][300];
    char const *p[3] = { a[0], a[1], a[2] };
    de_in_t *d = &de_in[de_kind];
    for(int i = 0; i < 3; i++) { a[i][0] = 0; if(d->eq[i]) m2_to_ascii(d->eq[i], a[i], sizeof a[i]); if(!a[i][0]) strcpy(a[i], "0"); }
    int bad;
    if(!cas_here()) return;
    de_sys_t *s = malloc(sizeof *s);
    if(!s) return;
    if(de_compile(s, de_kind, p, &bad) == DE_OK) {
        letters[de_kind] = 0;
        for(int i = 0; i < s->n; i++) letters[de_kind] |= s->f[i].letters;
    }
    free(s);
}

/* a starting value: false: it can't be read */
static bool number(expr_t const *e, double *v)
{
    char a[200];
    if(!e || m2_empty(e)) return false;
    m2_to_ascii(e, a, sizeof a);
    int was = ev_angle;
    ev_angle = ANGLE_RAD;               /* sin(æO/6) at the start as in the equation */
    bool ok = ev_value(a, v) && isfinite(*v);
    ev_angle = was;
    return ok;
}
static bool say(int type, int a, int b, char const *l1, char const *l2, void (*behind)(void))
{
    make_rows();
    for(int i = 0; i < nrows; i++) if(rows[i].type == type && rows[i].a == a && rows[i].b == b) line = i;
    popup_message(l1, l2, behind);
    return false;
}

bool de_ready(void (*behind)(void))
{
    char a[3][300], t[40];
    char const *p[3] = { a[0], a[1], a[2] };
    de_in_t *d = &de_in[de_kind];
    for(int i = 0; i < typed_eqs(de_kind); i++) {
        if(!d->eq[i]) {
            snprintf(t, sizeof t, "Type %s", eq_label[de_kind][i]);
            t[strlen(t) - 1] = 0;
            return say(R_EQN, i, 0, t, "first", behind);
        }
        m2_to_ascii(d->eq[i], a[i], sizeof a[i]);
    }
    int bad;
    if(!cas_here()) { popup_message("Memory ERROR", NULL, behind); return false; }
    de_graph_free();
    int why = de_compile(&de_sys, de_kind, p, &bad);
    if(why) return say(R_EQN, bad, 0, why == DE_MEMORY ? "Memory ERROR" : why == DE_LONG ? "Too long to draw" : "Syntax ERROR", NULL, behind);
    letters[de_kind] = 0;
    for(int i = 0; i < de_sys.n; i++) letters[de_kind] |= de_sys.f[i].letters;
    vars_init();
    de_t0 = 0;
    if(d->t0 && !number(d->t0, &de_t0)) return say(R_T0, 0, 0, "Syntax ERROR", NULL, behind);
    de_t1 = de_t0 + 10;
    if(d->end && !number(d->end, &de_t1)) return say(R_END, 0, 0, "Syntax ERROR", NULL, behind);
    if(de_t1 == de_t0) return say(R_END, 0, 0, "Invalid Setting", "It ends where it starts", behind);
    /* starting points: one with nothing in it is left out, one half filled in is asked about */
    int w = de_width(de_kind), n = 0;
    for(int i = 0; i < d->nst; i++) {
        int have = 0, miss = -1;
        for(int j = 0; j < w; j++) if(d->st[i][j]) have++; else if(miss < 0) miss = j;
        if(!have && d->nst > 1) {
            memmove(d->st[i], d->st[i + 1], (DE_STARTS - 1 - i) * sizeof d->st[0]);
            memset(d->st[DE_STARTS - 1], 0, sizeof d->st[0]);
            d->nst--; i--;
            continue;
        }
        if(!have) break;
        if(miss >= 0) { snprintf(t, sizeof t, "Type %s", st_label[de_kind][miss]); t[strlen(t) - 1] = 0; return say(R_ST, i, miss, t, "of the start too", behind); }
        de_curve_t *c = &de_cv[n];
        double v[DE_MAX] = { 0, 0, 0 };
        for(int j = 0; j < w; j++) if(!number(d->st[i][j], &v[j])) return say(R_ST, i, j, "Syntax ERROR", NULL, behind);
        memset(c, 0, sizeof *c);
        c->t = de_kind ? de_t0 : v[0];
        if(de_kind) memcpy(c->y, v, sizeof v); else c->y[0] = v[1];
        n++;
    }
    de_ncv = n;
    return true;
}

//--- the record -----------------------------------------------------------------------------

#define DF_STATE 1
void de_pack(void)
{
    vpack_t w;
    vp_begin(&w, DF_STATE);
    vp_u8(&w, de_kind); vp_u8(&w, de_view); vp_u8(&w, de_method_on); vp_bytes(&w, &de_h, sizeof de_h);
    for(int v = 0; v < 3; v++) { double g[6]; de_window(v, g, false); vp_bytes(&w, g, sizeof g); }
    for(int k = 0; k < 4; k++) {
        de_in_t *d = &de_in[k];
        for(int i = 0; i < typed_eqs(k); i++) vp_expr(&w, d->eq[i]);
        vp_expr(&w, d->t0); vp_expr(&w, d->end);
        vp_u8(&w, d->nst);
        for(int i = 0; i < d->nst; i++) for(int j = 0; j < de_width(k); j++) vp_expr(&w, d->st[i][j]);
        for(int i = 0; i < 4; i++) vp_u8(&w, letters[k] >> (8 * i) & 255);
    }
    vp_end(&w, VA_APP_DIFF);
}
static void clear_in(de_in_t *d)
{
    for(int i = 0; i < DE_MAX; i++) m2_free(d->eq[i]);
    m2_free(d->t0); m2_free(d->end);
    for(int i = 0; i < DE_STARTS; i++) for(int j = 0; j < DE_MAX; j++) m2_free(d->st[i][j]);
    memset(d, 0, sizeof *d);
    d->nst = 1;
}
static void unpack(void)
{
    static bool done;
    if(done) return;
    done = true;
    vread_t r;
    if(!vr_begin(&r, VA_APP_DIFF, DF_STATE)) return;
    int kind = vr_u8(&r), view = vr_u8(&r), method = vr_u8(&r);
    double h = 0;
    double g[3][6];
    bool ok = kind < 4 && view < 2 && method <= DE_RK4 && vr_bytes(&r, &h, sizeof h) && isfinite(h) && h != 0;
    for(int v = 0; v < 3; v++) {
        ok = vr_bytes(&r, g[v], sizeof g[v]) && ok;
        for(int i = 0; ok && i < 6; i++) ok = isfinite(g[v][i]);
        ok = ok && g[v][0] < g[v][1] && g[v][3] < g[v][4];
    }
    for(int k = 0; k < 4 && ok; k++) {
        de_in_t *d = &de_in[k];
        for(int i = 0; i < typed_eqs(k); i++) d->eq[i] = vr_expr(&r);
        d->t0 = vr_expr(&r); d->end = vr_expr(&r);
        int n = vr_u8(&r);
        if(n > DE_STARTS) { ok = false; break; }
        d->nst = n;
        for(int i = 0; i < n; i++) for(int j = 0; j < de_width(k); j++) d->st[i][j] = vr_expr(&r);
        for(int i = 0; i < 4; i++) letters[k] |= (uint32_t)vr_u8(&r) << (8 * i);
    }
    if(!ok || !vr_done(&r)) { for(int k = 0; k < 4; k++) { clear_in(&de_in[k]); letters[k] = 0; } return; }
    de_kind = kind; de_view = view; de_method_on = method; de_h = h;
    for(int v = 0; v < 3; v++) de_window(v, g[v], true);
    for(int k = 0; k < 4; k++) changed[k] = false;
}

//--- examples -------------------------------------------------------------------------------

typedef struct { char const *name; uint8_t kind, view; char const *eq[3], *st, *end; char const *let; } example_t;
/* st: the starting points, "x,y" with ; between them; let: letters and their values */
static example_t const ex[] = {
    { "Exponential Growth", DE_FIRST, 0, { "AY" }, "0,1", NULL, "A0.5" },
    { "Newton's Law of Cooling", DE_FIRST, 0, { "-A(Y-B)" }, "0,90", NULL, "A0.2 B20" },
    { "Logistic Growth", DE_FIRST, 0, { "AY(1-Y/B)" }, "0,1", NULL, "A0.8 B10" },
    { "Damped Oscillation", DE_SECOND, 0, { "-AD-BY" }, "1,0", "20", "A0.4 B4" },
    { "Forced Oscillation", DE_SECOND, 0, { "-AD-BY+C*cos(x)" }, "0,0", "40", "A0.2 B1.5 C1" },
    { "Pendulum", DE_SECOND, 1, { "-A*sin(Y)-BD" }, "2,0", "20", "A1 B0.2" },
    { "Predator and Prey", DE_TWO, 1, { "Ax-BxY", "-CY+DxY" }, "2,1;4,1", "20", "A1 B0.5 C0.75 D0.25" },
    { "Competing Species", DE_TWO, 1, { "x(3-x-AY)", "Y(2-x-Y)" }, "0.5,1;1,0.5", "20", "A2" },
    { "Coupled Equations", DE_TWO, 1, { "Ax+BY", "Cx+DY" }, "1,0", "10", "A-0.5 B2 C-2 D-0.5" },
    { "Epidemic (SIR)", DE_THREE, 0, { "-AxY", "AxY-BY", "BY" }, "0.99,0.01,0", "60", "A0.5 B0.1" },
};
#define NEX (int)(sizeof ex / sizeof ex[0])

static expr_t *typed(char const *s, int n)
{
    char t[40];
    memcpy(t, s, n); t[n] = 0;
    expr_t *e = m2_new(NULL, 0, false);
    if(e) de_text(t, e);
    return e;
}
static void fill(int k)
{
    example_t const *x = &ex[k];
    de_kind = x->kind;
    de_view = x->view;
    de_in_t *d = &de_in[de_kind];
    clear_in(d);
    for(int i = 0; i < typed_eqs(de_kind); i++) d->eq[i] = typed(x->eq[i], strlen(x->eq[i]));
    if(x->end) d->end = typed(x->end, strlen(x->end));
    int i = 0, j = 0;
    for(char const *p = x->st; *p; ) {
        int n = strcspn(p, ",;");
        d->st[i][j] = typed(p, n);
        if(p[n] == ',') j++;
        if(p[n] == ';') { i++; j = 0; }
        p += n + (p[n] != 0);
    }
    d->nst = i + 1;
    double g[6] = { 100, 112, 1, -3.1, 3.1, 1 };      /* (the start isn't in it: fit() finds one that shows the curve) */
    de_window(de_kind ? 1 + de_view : 0, g, true);
    letters[de_kind] = 0;
    for(char const *p = x->let; *p; ) {
        int v = *p++ - 'A';
        char *e;
        vars_set_alpha_d(v, strtod(p, &e));
        letters[de_kind] |= 1u << v;
        p = e;
        while(*p == ' ') p++;
    }
    changed[de_kind] = true;
    line = 1; off = 0;
    de_pack();
}
static bool examples(void (*behind)(void))
{
    popitem_t it[NEX];
    static int last;
    for(int i = 0; i < NEX; i++) it[i] = (popitem_t){ ex[i].name, NULL, 0 };
    int r = popup_list_own("Examples", it, NEX, last, behind);
    if(r < 0) return false;
    last = r;
    fill(r);
    return true;
}

//--- the tab --------------------------------------------------------------------------------

static void edited(void) { changed[de_kind] = true; de_pack(); }
static void remove_start(int i)
{
    de_in_t *d = &de_in[de_kind];
    for(int j = 0; j < DE_MAX; j++) m2_free(d->st[i][j]);
    memmove(d->st[i], d->st[i + 1], (DE_STARTS - 1 - i) * sizeof d->st[0]);
    memset(d->st[DE_STARTS - 1], 0, sizeof d->st[0]);
    if(d->nst > 1) d->nst--;
    edited();
}

/* type on the lit row: first the key that started it, or -1 to go on with what is there */
static void enter(int first)
{
    row_t r = rows[line];
    expr_t **s = slot(&r), *was = s ? *s : NULL;
    expr_t *e = was && first < 0 ? m2_copy(was, NULL, 0) : m2_new(NULL, 0, false);
    if(!e) return;
    if(r.type == R_LET && first < 0) conic_value_expr(e, vars_alpha_d(r.a));
    cursor_t c = { e, first < 0 ? e->n : 0 };
    typing_e = e; typing_c = &c;
    field_printed = true;
    int k = first;
    while(1) {
        if(k >= 0) {
            if(k == K_EXE || k == K_OK) {
                pn_close(e);
                if(r.type == R_LET) {
                    double v;
                    if(!m2_empty(e)) {
                        if(!number(e, &v)) { popup_message("Syntax ERROR", NULL, de_draw_setup); k = -1; continue; }
                        vars_set_alpha_d(r.a, v);
                    }
                }
                else { *s = m2_empty(e) ? NULL : m2_copy(e, NULL, 0); m2_free(was); }
                typing_e = NULL;
                if(r.type == R_EQN) read_letters();
                edited();
                if(line < nrows - 1) line++;
                break;
            }
            if(k == K_HOME) de_home = true;
            if(k == K_BACK || k == K_HOME) break;
            if(k == K_AC) { m2_clear(e); c = (cursor_t){ e, 0 }; }
            /* x,θ,T types what the equation is in; the start of a system is a number */
            else if(k == K_XTT && !keypad_mod()) m2_insert_string(&c, "\x90");
            else field_type(&c, k, de_draw_setup);
            if(k == first && m2_empty(e) && field_popup_key(k)) break;      /* nothing picked */
        }
        de_draw_setup();
        dupdate();
        k = key_wait();
    }
    field_printed = false;
    typing_e = NULL; typing_c = NULL;
    m2_free(e);
}

static void pick_kind(void)
{
    popitem_t it[4];
    for(int i = 0; i < 4; i++) it[i] = (popitem_t){ kind_name[i], NULL, POP_CHECK_ANY | (i == de_kind ? POP_CHECK : 0) };
    int r = popup_list_own("Type", it, 4, de_kind, de_draw_setup);
    if(r < 0) { if(popup_exit_key == K_HOME) de_home = true; return; }
    if(r != de_kind) { de_kind = r; de_view = 0; changed[r] = true; de_pack(); }
    line = 1;
    off = 0;
}

static void execute(void)
{
    if(!de_ready(de_draw_setup)) return;
    if(de_kind && !de_ncv && !(de_sys.n == 2 && de_autonomous(&de_sys))) { say(R_ST, 0, 0, "Type a starting", "point first", de_draw_setup); return; }
    if(de_kind && !de_ncv) de_view = 1;
    de_graph_new(changed[de_kind]);
    changed[de_kind] = false;
    de_graph_tab();
    de_graph_free();
    de_pack();
}

static void tools(void)
{
    enum { EXAMPLES, ADD, REMOVE, TABLE, CLEAR, ALL };
    static char const *const name[ALL] = { "Examples", "Add Starting Point", "Remove Starting Point", "Numerical Table", "Clear All" };
    de_in_t *d = &de_in[de_kind];
    popitem_t it[ALL];
    int ids[ALL], n = 0;
    for(int i = 0; i < ALL; i++) {
        if(i == TABLE && de_kind > DE_SECOND) continue;
        if(i == ADD && d->nst >= DE_STARTS) continue;
        if(i == REMOVE && (rows[line].type != R_ST || d->nst < 2)) continue;
        it[n] = (popitem_t){ name[i], NULL, i == EXAMPLES ? POP_CHEVRON : 0 };
        ids[n++] = i;
    }
    int r = popup_list_own("Tools", it, n, 0, de_draw_setup);
    if(r < 0) { if(popup_exit_key == K_HOME) de_home = true; return; }
    r = ids[r];
    if(r == EXAMPLES) examples(de_draw_setup);
    if(r == ADD) {
        d->nst++;
        make_rows();
        for(int i = 0; i < nrows; i++) if(rows[i].type == R_ST && rows[i].a == d->nst - 1 && !rows[i].b) line = i;
    }
    if(r == TABLE && de_ready(de_draw_setup)) { de_table_run(0, de_draw_setup); de_graph_free(); de_pack(); }
    if(r == REMOVE) remove_start(rows[line].a);
    if(r == CLEAR) { clear_in(d); letters[de_kind] = 0; line = 1; off = 0; edited(); }
}

bool de_open(int what, void (*behind)(void))
{
    LATE(diff);
    under = behind;
    if(!cas_here() || !conic_open()) { popup_message("Memory ERROR", NULL, behind); return false; }
    bool whole = popup_whole_frame;
    popup_whole_frame = true;
    de_home = false;
    vars_init();
    unpack();
    for(int k = 0; k < 4; k++) if(de_in[k].nst < 1) de_in[k].nst = 1;
    line = 1; off = 0;
    if(what == DEW_FIRST) de_kind = DE_FIRST;
    if(what == DEW_PHASE && de_kind != DE_SECOND) de_kind = DE_TWO;
    key_wait_release();
    if(what != DEW_EXAMPLES || examples(behind)) while(!de_home) {
        de_draw_setup();
        dupdate();
        int k = key_wait(), type = rows[line].type;
        if(k == K_SHIFT || k == K_ALPHA) { keypad_type(&(cursor_t){ NULL, 0 }, k); continue; }
        if(k == K_HOME) de_home = true;
        else if(k == K_BACK || k == K_PREVTAB) break;
        else if(k == K_UP || k == K_DOWN) line = list_step(k, line, nrows);
        else if(k == K_NEXTTAB) execute();
        else if(k == K_TOOLS) tools();
        else if(k == K_SETTINGS) settings_menu(de_draw_setup);
        else if(type == R_EXE) { if(k == K_EXE || k == K_OK) execute(); }
        else if(type == R_KIND) { if(k == K_EXE) line++; else if(k == K_OK || k == K_RIGHT) pick_kind(); }
        else if(k == K_EXE) line++;
        else if(k == K_OK || k == K_RIGHT) enter(-1);
        else if((k == K_DEL || k == K_AC) && type != R_LET) {
            expr_t **s = slot(&rows[line]);
            m2_free(*s);
            *s = NULL;
            if(type == R_EQN) read_letters();
            edited();
        }
        else if(eq_types_something(k) || field_starts(k)) enter(k);
    }
    keypad_mod_clear();
    de_pack();
    conic_close();
    popup_whole_frame = whole;
    return de_home;
}
