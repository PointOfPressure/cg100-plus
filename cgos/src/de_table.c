/* CG100+ (V210DE): Slope Field: the numerical methods of A-level Further Maths as a table (de.h): Euler, improved Euler, the
   midpoint formula, Runge-Kutta 4, and the second derivative formula for a second order equation. A step the user chooses,
   beside each value the exact one and the error where there is an exact solution. OK on a row opens Solve a Question's Euler's Method with
   all of it filled in, up to that row: the Working is there. */
#include "de.h"
#include "catalog.h"
#include "conic.h"
#include "eqapp.h"
#include "eval.h"
#include "gt.h"
#include "os.h"
#include "osfont.h"
#include "theme.h"
#include "vars.h"
#include "x_eqx.h"
#include "x_solve.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX 400
#define ROWS 5

int de_method_on;
double de_h = 0.1;
static double *y, x0, d0;
static int curve, row, top;
static bool exact;
static char const *const name[5] = { "Euler's Method", "Improved Euler (Heun)", "Midpoint Formula", "Runge-Kutta 4", "Second Derivative" };

static void work_out(void)
{
    double k[4];
    de_table(&de_sys, de_method_on, x0, y[0], d0, de_h, MAX, y, k);
}
/* x at row i without the last digits' noise: 0.3, not 0.30000000000000004 */
static double x_at(int i) { return gt_clean(x0 + i * de_h, fabs(x0) + fabs(de_h) * MAX); }

/* does the curve get to x? Past a pole the formula has values again, of another curve */
static bool reached(double x)
{
    for(int k = 0; k < (de_sys.kind ? 1 : 2); k++) {
        de_path_t const *p = &de_cv[curve].p[k];
        if(p->stop > DE_END && (k ? x <= p->at : x >= p->at) && x != x0) return false;
    }
    return true;
}

static void draw(void)
{
    char t[64], a[24];
    os_clear();
    int was = ev_angle;
    ev_angle = ANGLE_RAD;
    conic_status();
    ev_angle = was;
    de_num_text(de_h, a, sizeof a);
    snprintf(t, sizeof t, "%s, h=%s", name[de_method_on], a);
    eq_put(4, 25, OSF_MENU, 0x001f, t);
    char const *const head[4] = { "x", "y", "Exact y", "Error" };
    int cols = exact ? 4 : 2, end[4] = { 66, 168, 272, 374 };       /* where each column ends */
    if(!exact) end[1] = 220;
    for(int c = 0; c < cols; c++) end[c] = end[c] * at_right(376) / 376;
    for(int c = 0; c < cols; c++) eq_put(end[c] - os_text_width(OSF_MENU, head[c]), 46, OSF_MENU, OS_BLACK, head[c]);
    eq_bar(4, 64, at_right(376), 64, 0x001f);
    if(row < top) top = row;
    if(row > top + ROWS - 1) top = row - ROWS + 1;
    double far = x_at(top + ROWS > MAX ? MAX : top + ROWS);
    if(exact) de_line_up(fmin(x0, far), fmax(x0, far));
    for(int i = top; i <= MAX && page_row(68 + 24 * (i - top), 24, 68, TO_PAGE); i++, page_row_end()) {
        int yy = 68 + 24 * (i - top);
        bool lit = i == row;
        if(lit) { eq_bar(0, yy, list_end(true), yy + 23, OS_BLACK); theme_sel_rect(FR_X, FR_Y + yy, FR_X + list_end(true), FR_Y + yy + 23); }
        double x = x_at(i), v[DE_MAX] = { NAN, 0, 0 };
        bool have = exact && reached(x) && de_exact_at(x, v);
        for(int c = 0; c < cols; c++) {
            double w = c == 0 ? x : c == 1 ? y[i] : c == 2 ? v[0] : fabs(y[i] - v[0]);
            if(!isfinite(w) || (c > 1 && !have)) snprintf(t, sizeof t, "ERROR");
            else if(c < 3) de_num_text(w, t, sizeof t);
            else {                      /* (three figures of an error say all there is) */
                snprintf(a, sizeof a, "%.3g", w);
                gt_num_text(strtod(a, NULL), t, sizeof t);
            }
            eq_put(end[c] - os_text_width(OSF_MENU, t), yy + 4, OSF_MENU, lit ? OS_WHITE : OS_BLACK, t);
        }
    }
    int track = FR_H - 68, a0 = 68 + track * top / (MAX + 1), a1 = a0 + 8;
    eq_bar(LIST_SB_X - 1, a0, LIST_SB_X + 1, a1, OS_BLACK);
}

//--- the Working of one row: Solve a Question's "Euler's Method" has it --------------------

/* the letters' values in their places: that form reads x, Y and D only */
static void put_values(expr_t *e, uint32_t letters)
{
    for(int i = 0; i < e->n; i++) {
        item_t *it = &e->it[i];
        expr_t *sub[4] = { it->a, it->b, it->c, it->d };
        for(int q = 0; q < 4; q++) if(sub[q]) put_values(sub[q], letters);
        int v = it->code - 'A';
        if(it->kind != IT_CHAR || v < 0 || v > 25 || !(letters >> v & 1)) continue;
        char a[40], t[44];
        de_plain(vars_alpha_d(v), a, sizeof a);
        snprintf(t, sizeof t, "(%s)", a);
        m2_delete_range(e, i, i + 1);
        cursor_t c = { e, i };
        m2_insert_string(&c, t);
        i = c.pos - 1;
    }
}
static expr_t *plain(double v)
{
    char t[40];
    expr_t *e = m2_new(NULL, 0, false);
    de_plain(v, t, sizeof t);
    if(e) de_text(t, e);
    return e;
}
static void working(void)
{
    static uint8_t const at[5] = { 0, 3, 1, 4, 2 };          /* where that form has the method */
    if(!row) { popup_message("This is the start", "Choose a row below", draw); return; }
    expr_t *e[7] = { NULL, m2_copy(de_in[de_sys.kind].eq[0], NULL, 0), plain(x0), plain(y[0]), plain(de_h), plain(x_at(row)), de_sys.kind ? plain(d0) : NULL };
    uint32_t all = 0;
    for(int i = 0; i < de_sys.n; i++) all |= de_sys.f[i].letters;
    if(e[1]) put_values(e[1], all);
    if(xq_solve_filled(XS_FEUL, at[de_method_on], e, 7)) de_home = true;
}

//--- the screen ------------------------------------------------------------------------------

static void tools(void)
{
    char h[24];
    de_num_text(de_h, h, sizeof h);
    popitem_t it[3] = { { "Show Working", NULL, 0 }, { "Step h", h, POP_CHEVRON }, { "Method", NULL, POP_CHEVRON } };
    int r = popup_list_own("Tools", it, de_sys.kind ? 2 : 3, 0, draw);
    if(r < 0 && popup_exit_key == K_HOME) de_home = true;
    if(r == 0) working();
    if(r == 1) {
        double v = de_h;
        if(!gt_ask_number("h:", &v, -1, draw)) return;
        if(!v || !isfinite(v)) { popup_message("Invalid Setting", "h can't be 0", draw); return; }
        de_h = v;
        row = 0;
        work_out();
    }
    if(r == 2) {
        popitem_t m[4];
        for(int i = 0; i < 4; i++) m[i] = (popitem_t){ name[i], NULL, POP_CHECK_ANY | (i == de_method_on ? POP_CHECK : 0) };
        int q = popup_list_own("Method", m, 4, de_method_on, draw);
        if(q >= 0) { de_method_on = q; work_out(); }
    }
}

void de_table_run(int i, void (*behind)(void))
{
    if(i >= de_ncv) { popup_message("Type a starting", "point first", behind); return; }
    y = malloc((MAX + 1) * sizeof *y);
    if(!y) { popup_message("Memory ERROR", NULL, behind); return; }
    int m = de_method_on;
    if(de_sys.kind) de_method_on = DE_SECDER;
    else if(m > DE_RK4) de_method_on = m = DE_EULER;
    curve = i; row = top = 0;
    x0 = de_cv[i].t; y[0] = de_cv[i].y[0]; d0 = de_cv[i].y[1];
    de_letters_moved();
    de_line_up(x0 - 1, x0 + 1);         /* (de_exact holds its answer against the curve) */
    exact = de_exact(i, false, draw);
    work_out();
    key_wait_release();
    while(!de_home) {
        draw();
        dupdate();
        int k = key_wait();
        if(k == K_HOME) de_home = true;
        if(k == K_BACK || k == K_AC || k == K_PREVTAB || k == K_HOME) break;
        if(k == K_UP || k == K_DOWN) row = list_step(k, row, MAX + 1);
        if(k == K_PGDOWN) row = row + ROWS > MAX ? MAX : row + ROWS;
        if(k == K_PGUP) row = row < ROWS ? 0 : row - ROWS;
        if(k == K_OK || k == K_EXE) working();
        if(k == K_TOOLS) tools();
        if(k == K_SHIFT || k == K_ALPHA) { keypad_type(&(cursor_t){ NULL, 0 }, k); continue; }
        if(popup_value_key(k) && k != K_PLUS) {         /* a number: to the row of that x */
            double v;
            if(gt_ask_number("x:", &v, k, draw)) {
                double r = round((v - x0) / de_h);
                row = r < 0 ? 0 : r > MAX ? MAX : (int)r;
            }
        }
    }
    if(!de_sys.kind) m = de_method_on;
    de_method_on = m;
    free(y);
    y = NULL;
}
