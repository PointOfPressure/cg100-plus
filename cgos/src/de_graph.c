/* CG100+ (V210DE): Slope Field: the Graph tab (de.h). The window, its axes, View Window, Zoom, Pan and the arrows are
   Graph&Table's (gt_graph.c), as in Recursion's graphs; the field and the curves are drawn into its kept picture
   (gt_data_draw), so that a pointer moves over them without working anything out again. */
#include "de.h"
#include "conic.h"
#include "eval.h"
#include "gt.h"
#include "lines.h"
#include "os.h"
#include "osfont.h"
#include "settings.h"
#include "theme.h"
#include "vars.h"

#include <gint/display.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define GREY 0x8410
#define GAP 18                          /* between two dashes: half of what an arrow moves the window by, so they go with it */

de_sys_t de_sys;
de_curve_t de_cv[DE_STARTS];
int de_ncv, de_view;
double de_t0, de_t1;

/* View Windows: First Order's, the others' against the time, the phase plane's */
static double win[3][6] = { { -6.3, 6.3, 1, -3.1, 3.1, 1 }, { -6.3, 6.3, 1, -3.1, 3.1, 1 }, { -6.3, 6.3, 1, -3.1, 3.1, 1 } }, other[6];
static int depth;
static bool full;
static gt_setup_t set_keep;
static bool vwin_keep, bare_keep, full_keep;
static int nfn_keep, nmark_keep;

static int wi(void) { return de_sys.kind ? 1 + de_view : 0; }
static bool phase(void) { return de_sys.kind && de_view; }
static void get(double *w) { w[0] = gt_xmin; w[1] = gt_xmax; w[2] = gt_xscl; w[3] = gt_ymin; w[4] = gt_ymax; w[5] = gt_yscl; }
static void put(double const *w) { gt_xmin = w[0]; gt_xmax = w[1]; gt_xscl = w[2]; gt_ymin = w[3]; gt_ymax = w[4]; gt_yscl = w[5]; }
void de_window(int v, double *w, bool set)
{
    if(set) memcpy(win[v], w, sizeof win[v]);
    else memcpy(w, win[v], sizeof win[v]);
}
char const *de_name(int kind, int i)
{
    static char const *const n[4][3] = { { "y" }, { "y", "dy/dx" }, { "x", "y" }, { "x", "y", "z" } };
    return n[kind][i];
}
static uint16_t colour(int i) { static uint8_t const c[4] = { 1, 2, 4, 3 }; return popup_colours[c[i & 3]]; }

static void draw_data(void);
static void draw_over(void);
static void draw_exact(void);
static bool auto_range(double *w);

static void draw_tabs(void) { conic_tabs(3); }
static void draw_status(void)           /* radians here, whatever the setting */
{
    int was = ev_angle;
    ev_angle = ANGLE_RAD;
    conic_status();
    ev_angle = was;
}

/* between these two Graph&Table's window and its drawing are this app's */
static void enter(void)
{
    if(depth++) return;
    get(other); put(win[wi()]);
    set_keep = gt_set; vwin_keep = gt_show_vwin; bare_keep = gt_bare_axes; full_keep = gt_graph_full;
    nfn_keep = gt_nfn; nmark_keep = gt_nmark;
    gt_set.grid = set_v[SI_GRID]; gt_set.axes = set_v[SI_AXES]; gt_set.coord = set_v[SI_COORD];
    gt_set.label = false; gt_set.showeq = set_v[SI_SHOWEQ]; gt_set.plot = set_v[SI_PLOTCOL];
    gt_set.sketch = set_v[SI_SKETCH]; gt_set.plot_type = set_v[SI_DRAWTYPE];
    gt_show_vwin = set_v[SI_VWIN];
    gt_nfn = 0; gt_nmark = 0;
    gt_bare_axes = true;
    gt_graph_full = full;
    gt_data_draw = draw_data;
    gt_extra_draw = draw_over;
    gt_auto_range = auto_range;
    gt_tabs_draw = draw_tabs;
    gt_status_draw = draw_status;
}
static void leave(void)
{
    if(--depth) return;
    get(win[wi()]); put(other);
    full = gt_graph_full;
    gt_set = set_keep; gt_show_vwin = vwin_keep; gt_bare_axes = bare_keep; gt_graph_full = full_keep;
    gt_nfn = nfn_keep; gt_nmark = nmark_keep;
    gt_data_draw = NULL;
    gt_extra_draw = NULL;
    gt_auto_range = NULL;
    gt_tabs_draw = NULL;
    gt_status_draw = NULL;
}
static void behind(void) { enter(); gt_behind_graph(); leave(); }
static void behind_tool(void) { enter(); gt_behind_tool(); leave(); }

//--- the curves -----------------------------------------------------------------------------

static void curve_start(de_curve_t *c, double a, double b)
{
    if(de_sys.kind) { de_start(&de_sys, &c->p[0], c->t, c->y, de_t1, fabs(de_t1 - de_t0)); return; }
    de_start(&de_sys, &c->p[0], c->t, c->y, fmax(b, c->t), b - a);
    de_start(&de_sys, &c->p[1], c->t, c->y, fmin(a, c->t), b - a);
}
/* the letters as they are now: a slider moved one, and every curve is another */
bool de_letters_moved(void)
{
    uint32_t all = 0;
    bool moved = false;
    for(int i = 0; i < de_sys.n; i++) all |= de_sys.f[i].letters;
    for(int v = 0; v < 26; v++) if(all >> v & 1) {
        double d = vars_alpha_d(v);
        if(d != de_let[v]) { de_let[v] = d; moved = true; }
    }
    return moved;
}
/* every curve from a to b (First Order), or its whole time; AC stops it between two steps */
static void work_out(double a, double b)
{
    bool again = de_letters_moved();
    if(again) de_ex_drop();
    for(int i = 0; i < de_ncv; i++) {
        de_curve_t *c = &de_cv[i];
        if(again || !(c->p[0].n || c->p[0].stop)) curve_start(c, a, b);
        for(int k = 0; k < (de_sys.kind ? 1 : 2); k++) {
            de_path_t *p = &c->p[k];
            /* the window went further than the curve: on from where it was */
            if(!de_sys.kind && (p->stop == DE_END || p->stop == DE_GOING)) {
                double to = k ? a : b;
                if(k ? to < p->end : to > p->end) {
                    p->end = to;
                    if(b - a > p->range) p->range = b - a;
                    if(p->stop == DE_END) { p->h = p->range / 1000; p->stop = DE_GOING; }
                }
            }
            while(!work_stop() && de_go(&de_sys, p, 40)) ;
        }
    }
}

void de_line_up(double a, double b) { work_begin(); work_out(a, b); work_end(); }

/* where a point of a curve is on the graph: component j against the time, or the phase plane */
static void place(double t, double const *y, int j, double *px, double *py)
{
    double v = phase() ? y[1] : y[j];
    *px = gt_px(phase() ? y[0] : t);
    *py = gt_py(v);
    if(!(fabs(*px) < 20000)) *px = *px < 0 ? -20000 : 20000;
    if(!(fabs(*py) < 20000)) *py = *py < 0 ? -20000 : 20000;
}

/* between two kept points: the cubic through both with their slopes */
static void between(de_sys_t const *s, double const *a, double const *b, double u, double *t, double *y)
{
    double h = b[0] - a[0], u2 = u * u, u3 = u2 * u;
    *t = a[0] + u * h;
    for(int i = 0; i < s->n; i++)
        y[i] = (2 * u3 - 3 * u2 + 1) * a[1 + i] + (3 * u2 - 2 * u3) * b[1 + i]
             + h * ((u3 - 2 * u2 + u) * a[1 + s->n + i] + (u3 - u2) * b[1 + s->n + i]);
}

static void draw_path(de_path_t const *p, int j, uint16_t c)
{
    if(p->n < 2) return;
    bool smooth = gt_ln_begin(c, GT_NORMAL);
    double lx, ly, y[DE_MAX], t;
    double const *a = de_node(&de_sys, p, 0);
    place(a[0], a + 1, j, &lx, &ly);
    bool pen = false;
    for(int i = 1; i < p->n && !work_halted(); i++) {
        double const *b = de_node(&de_sys, p, i);
        double x1, y1;
        place(b[0], b + 1, j, &x1, &y1);
        /* what is off the same side of the window is not drawn */
        bool out = (lx < PX0 - 4 && x1 < PX0 - 4) || (lx > PX1 + 4 && x1 > PX1 + 4) || (ly < PY0 - 4 && y1 < PY0 - 4) || (ly > PY1 + 4 && y1 > PY1 + 4);
        if(out) { if(pen && smooth) ln_lift(); pen = false; }
        else {
            double far = fmax(fabs(x1 - lx), fmin(fabs(y1 - ly), 400));
            int n = (int)(far / 4) + 1;
            if(n > 60) n = 60;
            if(!pen && smooth) ln_move(lx, ly);
            pen = true;
            double qx = lx, qy = ly;
            for(int k = 1; k <= n; k++) {
                double sx = x1, sy = y1;
                if(k < n) { between(&de_sys, a, b, (double)k / n, &t, y); place(t, y, j, &sx, &sy); }
                if(smooth) ln_to(sx, sy);
                else gt_curve_line((int)round(qx), (int)round(qy), (int)round(sx), (int)round(sy), c);
                qx = sx; qy = sy;
            }
        }
        a = b; lx = x1; ly = y1;
    }
    if(smooth) ln_end();
}

/* the dashes: the way a curve goes through that place */
static void field(void)
{
    double ux = (gt_px(1) - gt_px(0)), uy = (gt_py(1) - gt_py(0));
    bool arrows = de_sys.kind != DE_FIRST, smooth = gt_ln_begin(GREY, GT_THIN);
    for(int r = GY0 + 9 - (GY0 + 9 - PY0) / GAP * GAP; r <= PY1; r += GAP) {
        if(work_stop()) break;
        for(int c = GX0 + 9 - (GX0 + 9 - PX0) / GAP * GAP; c <= PX1; c += GAP) {
            double x = gt_col_x(c), y[DE_MAX] = { gt_row_y(r), 0, 0 }, f[DE_MAX], dx = ux, dy;
            if(arrows) {
                y[1] = y[0]; y[0] = x;
                de_slope(&de_sys, 0, y, f);
                dx = f[0] * ux; dy = f[1] * uy;
            }
            else { dy = de_run1(&de_sys.f[0], x, y) * uy; if(isinf(dy)) { dx = 0; dy = 1; } }
            double l = sqrt(dx * dx + dy * dy);
            if(!isfinite(l) || l == 0) continue;
            dx *= 6 / l; dy *= 6 / l;
            if(smooth) { ln_move(c - dx, r - dy); ln_to(c + dx, r + dy); }
            else gt_step(GT_THIN, (int)round(c - dx), (int)round(r - dy), (int)round(c + dx), (int)round(r + dy), GREY, GT_THIN);
            if(!arrows) continue;
            /* the head: which way it goes */
            double hx = c + dx, hy = r + dy, bx = dx / 2, by = dy / 2;
            if(smooth) { ln_move(hx - bx - by * 0.7, hy - by + bx * 0.7); ln_to(hx, hy); ln_to(hx - bx + by * 0.7, hy - by - bx * 0.7); }
            else for(int s = -1; s <= 1; s += 2)
                gt_step(GT_THIN, (int)round(hx), (int)round(hy), (int)round(hx - bx + s * by * 0.7), (int)round(hy - by - s * bx * 0.7), GREY, GT_THIN);
        }
    }
    if(smooth) ln_end();
}
static bool has_field(void) { return !de_sys.kind || (phase() && de_sys.n == 2 && de_autonomous(&de_sys)); }

static void draw_data(void)
{
    work_out(gt_frac_x(PX0 - 1), gt_frac_x(PX1 + 1));
    if(has_field()) field();
    for(int i = 0; i < de_ncv && !work_halted(); i++) {
        de_curve_t *c = &de_cv[i];
        if(phase()) draw_path(&c->p[0], 0, colour(i));
        else if(de_sys.kind) for(int j = 0; j < (de_sys.kind == DE_SECOND ? 1 : de_sys.n); j++) draw_path(&c->p[0], j, colour(j));
        else for(int k = 0; k < 2; k++) draw_path(&c->p[k], 0, colour(i));
    }
    draw_exact();
}

/* why a curve ended before the edge, in plain words; false: it didn't */
static bool stopped(de_path_t const *p, bool back, char *t, int size)
{
    char a[24];
    char const *v = de_sys.kind > DE_SECOND ? "T" : "x";
    if(p->stop <= DE_END) return false;
    double at = p->at;
    /* (a whole number or a short decimal, worked out to 6 figures) */
    snprintf(a, sizeof a, "%.5g", fabs(at) < 1e-6 * p->range ? 0 : at);
    de_num_text(strtod(a, NULL), a, sizeof a);
    switch(p->stop) {
    case DE_INF: snprintf(t, size, "Goes to infinity near %s=%s", v, a); break;
    case DE_STEEP: snprintf(t, size, "Slope goes to infinity near %s=%s", v, a); break;
    case DE_NONE:
        if(p->n < 2) snprintf(t, size, "No slope at the start");
        else snprintf(t, size, back ? "No slope before %s=%s" : "No slope after %s=%s", v, a);
        break;
    case DE_STIFF: snprintf(t, size, back ? "Changes too fast before %s=%s" : "Changes too fast after %s=%s", v, a); break;
    case DE_BIG: snprintf(t, size, back ? "Too big to draw before %s=%s" : "Too big to draw after %s=%s", v, a); break;
    default: snprintf(t, size, back ? "Memory full before %s=%s" : "Memory full after %s=%s", v, a);
    }
    return true;
}
/* the exact solution over its curve, in dashes, and only as far as the curve goes: beyond a pole it is another solution */
static void draw_exact(void)
{
    if(de_ex < 0) return;
    de_curve_t const *c = &de_cv[de_ex];
    double y[DE_MAX] = { 0, 0, 0 }, a = c->t, b = c->t, sx, sy;
    if(c->p[0].n) b = de_node(&de_sys, &c->p[0], c->p[0].n - 1)[0];
    if(c->p[1].n) a = de_node(&de_sys, &c->p[1], c->p[1].n - 1)[0];
    if(!de_sys.kind) { a = fmax(a, gt_frac_x(PX0)); b = fmin(b, gt_frac_x(PX1)); }
    for(int j = 0; j < (phase() || de_sys.kind < DE_TWO ? 1 : de_sys.n); j++) {
        bool smooth = gt_ln_begin(OS_BLACK, GT_BROKEN), pen = false;
        int lx = 0, ly = 0, s = 0;
        for(int i = 0; i <= 250 && !work_stop(); i++) {
            double t = a + (b - a) * i / 250;
            if(!de_exact_at(t, y)) { pen = false; if(smooth) ln_lift(); continue; }
            place(t, y, j, &sx, &sy);
            if(smooth) ln_to(sx, sy);
            else {
                int px = (int)round(sx), py = (int)round(sy);
                if(pen && abs(py - ly) < 2000) gt_step(s++, lx, ly, px, py, OS_BLACK, GT_BROKEN);
                lx = px; ly = py;
            }
            pen = true;
        }
        if(smooth) ln_end();
    }
}

static bool tracing;
static int cur;                         /* the curve looked at last: Exact Solution and the table are about it */

/* over the picture: the starting points, and why a curve stops short */
static void draw_over(void)
{
    if(tracing) return;
    int line = 0;
    for(int i = 0; i < de_ncv; i++) {
        de_curve_t *c = &de_cv[i];
        double x, y;
        if(phase() || !de_sys.kind) {
            place(c->t, c->y, 0, &x, &y);
            for(int r = -2; r <= 2; r++) for(int k = -2; k <= 2; k++) if(abs(r) + abs(k) < 4) gt_plot((int)round(x) + k, (int)round(y) + r, colour(i));
        }
        for(int k = 0; k < 2 && line < 2 && !gt_band; k++) {
            char t[64];
            if(!stopped(&c->p[k], k, t, sizeof t)) continue;
            /* only what can be seen here */
            if(!de_sys.kind && (c->p[k].at < gt_frac_x(PX0) || c->p[k].at > gt_frac_x(PX1))) continue;
            gt_readout(0, 24 + 15 * line++, de_sys.kind ? OS_BLACK : colour(i), t);
        }
    }
}

//--- the window that shows it ---------------------------------------------------------------

static double nice(double span)
{
    double s = span / 10, p = pow(10, floor(log10(s))), m = s / p;
    return m <= 1 ? p : m <= 2 ? 2 * p : m <= 5 ? 5 * p : 10 * p;
}
/* the least and the most of component j (of the time: -1) */
static bool spread(int j, double *lo, double *hi)
{
    *lo = 1e300; *hi = -1e300;
    double far = 0;
    bool wild = false;
    for(int i = 0; i < de_ncv; i++) {
        double y0 = fabs(de_cv[i].y[j]);
        if(y0 > far) far = y0;
        for(int k = 0; k < 2; k++) {
            de_path_t const *p = &de_cv[i].p[k];
            double a = 1e300, b = -1e300;
            for(int q = 0; q < p->n; q++) { double v = de_node(&de_sys, p, q)[1 + j]; if(v < a) a = v; if(v > b) b = v; }
            if(a > b) continue;
            /* a curve that runs away would leave the others a flat line */
            if(p->stop > DE_END && p->stop != DE_NONE) wild = true;
            if(!de_sys.kind && p->n > 1 && fabs(p->f[0]) * p->range > 2 * (b - a) + 1e-9) wild = true;
            if(a < *lo) *lo = a;
            if(b > *hi) *hi = b;
        }
    }
    if(*lo > *hi) return false;
    if(wild) { double r = 12 * (far > 0 ? far : 1); if(*lo < -r) *lo = -r; if(*hi > r) *hi = r; }
    return true;
}
static void side(double *w, double lo, double hi)
{
    double m = (hi - lo) * 0.08;
    if(m <= 1e-12 * (fabs(lo) + fabs(hi))) m = lo ? fabs(lo) : 1;
    w[0] = lo - m; w[1] = hi + m;
    w[2] = nice(w[1] - w[0]);
    /* ends as someone would type them */
    double u = w[2] / 5;
    w[0] = floor(w[0] / u) * u; w[1] = ceil(w[1] / u) * u;
}
static bool auto_range(double *w)
{
    double lo, hi, s[3];
    work_begin();
    work_out(gt_frac_x(PX0 - 1), gt_frac_x(PX1 + 1));
    if(work_end() || !de_ncv) return false;
    if(phase()) { if(!spread(0, &lo, &hi)) return false; side(s, lo, hi); w[0] = s[0]; w[1] = s[1]; }
    else if(de_sys.kind) { side(s, fmin(de_t0, de_t1), fmax(de_t0, de_t1)); w[0] = s[0]; w[1] = s[1]; }
    double a = 1e300, b = -1e300;
    for(int j = 0; j < (de_sys.kind < DE_TWO ? 1 : de_sys.n); j++) {
        if(phase() && j != 1) continue;
        if(!spread(j, &lo, &hi)) return false;
        a = fmin(a, lo); b = fmax(b, hi);
    }
    if(phase() && de_sys.kind == DE_SECOND && !spread(1, &a, &b)) return false;
    side(s, a - (b - a) * 0.16, b);         /* (the tab bar lies over the lowest rows) */
    w[2] = s[0]; w[3] = s[1];
    return true;
}
/* the window for new equations: First Order keeps its own if the starting points are in it */
static void fit(int v)
{
    int keep = de_view;
    if(de_sys.kind) de_view = v;
    double *w = win[wi()], g[4];
    if(!de_sys.kind) {
        bool in = true;
        double a = 1e300, b = -1e300;
        for(int i = 0; i < de_ncv; i++) {
            double x = de_cv[i].t, y = de_cv[i].y[0];
            a = fmin(a, x); b = fmax(b, x);
            if(x < w[0] || x > w[1] || y < w[3] || y > w[4]) in = false;
        }
        if(in) { de_view = keep; return; }
        double wide = fmax(12.6, (b - a) * 1.5);
        w[2] = nice(wide);
        w[0] = floor((a - wide / 10) / w[2]) * w[2]; w[1] = w[0] + ceil(wide / w[2]) * w[2];
    }
    enter();
    g[0] = gt_xmin; g[1] = gt_xmax;         /* (First Order: auto_range leaves the x's as they are) */
    if(auto_range(g)) {
        gt_xmin = g[0]; gt_xmax = g[1]; gt_ymin = g[2]; gt_ymax = g[3];
        if(de_sys.kind) gt_xscl = nice(g[1] - g[0]);
        gt_yscl = nice(g[3] - g[2]);
    }
    leave();
    de_view = keep;
}

void de_graph_new(bool f)
{
    for(int v = 0; v < 26; v++) de_let[v] = vars_alpha_d(v);
    gt_data_key++;
    de_ex = -1;
    cur = 0;
    full = false;
    gt_sketch_clear();
    if(!f) return;
    if(de_sys.kind) fit(1);
    fit(0);
}
void de_graph_free(void)
{
    for(int i = 0; i < DE_STARTS; i++) for(int k = 0; k < 2; k++) de_path_free(&de_cv[i].p[k]);
    de_ncv = 0;
}

//--- Trace, and a starting point picked -----------------------------------------------------

static void say(int x, int y, uint16_t c, char const *name, double v)
{
    char a[24], t[48];
    de_num_text(v, a, sizeof a);
    snprintf(t, sizeof t, "%s=%s", name, a);
    gt_readout(x, y, c, t);
}

/* First Order and against the time: a column at a time; the phase plane: along the curve by its time */
static void trace(void)
{
    int i = cur < de_ncv ? cur : 0, j = 0, each = phase() || !de_sys.kind || de_sys.kind == DE_SECOND ? 1 : de_sys.n;
    if(!de_ncv) { popup_message("No curve yet", "Pick a starting point", gt_behind_graph); return; }
    double t = de_cv[i].t, dt = (de_t1 - de_t0) / 120, px = (gt_xmax - gt_xmin) / (GX1 - GX0);
    tracing = true;
    key_wait_release();
    while(!de_home) {
        de_curve_t *c = &de_cv[i];
        double y[DE_MAX], f[DE_MAX], x0 = c->p[0].n ? de_node(&de_sys, &c->p[0], c->p[0].n - 1)[0] : c->t, x1 = c->p[1].n ? de_node(&de_sys, &c->p[1], c->p[1].n - 1)[0] : c->t;
        char why[64];
        bool stop = false;
        double lo = fmin(x0, x1), hi = fmax(x0, x1);
        if(de_sys.kind) { lo = fmin(c->t, x0); hi = fmax(c->t, x0); }
        if(t >= hi && hi != de_t1) { t = hi; stop = stopped(&c->p[0], false, why, sizeof why); }
        if(t <= lo) { t = lo; if(!de_sys.kind) stop = stopped(&c->p[1], true, why, sizeof why); }
        bool ok = de_at(&de_sys, &c->p[0], t, y) || (!de_sys.kind && de_at(&de_sys, &c->p[1], t, y));
        gt_draw_bare();
        gt_status_prompt("Use the arrow keys.");
        uint16_t col = colour(phase() || !de_sys.kind ? i : j);
        if(stop) gt_readout(0, 24, col, why);
        if(ok) {
            de_slope(&de_sys, t, y, f);
            double qx, qy;
            place(t, y, j, &qx, &qy);
            int cx = (int)round(qx), cy = (int)round(qy);
            if(cx >= PX0 && cx <= PX1 && cy >= PY0 && cy <= PY1) gt_pointer(cx, cy, 0xf81f);
            int r1 = at_bottom(198), r0 = at_bottom(183), mid = at_mid_x(192);
            char d[16];
            char const *v = de_sys.kind > DE_SECOND ? "T" : "x";
            if(phase()) {
                say(0, r0, OS_BLACK, v, t);
                say(0, r1, OS_BLACK, de_name(de_sys.kind, 0), y[0]);
                say(mid, r1, OS_BLACK, de_name(de_sys.kind, 1), y[1]);
                if(de_sys.n == 3) say(mid, r0, OS_BLACK, "z", y[2]);
            }
            else {
                say(0, r1, OS_BLACK, v, t);
                say(mid, r1, OS_BLACK, de_name(de_sys.kind, j), y[j]);
                if(de_sys.kind > DE_SECOND) snprintf(d, sizeof d, "d%s/dT", de_name(de_sys.kind, j));
                else snprintf(d, sizeof d, "dy/dx");
                say(0, r0, OS_BLACK, d, f[j]);
            }
        }
        dupdate();
        int k = key_wait();
        if(k == K_HOME) de_home = true;
        if(k == K_BACK || k == K_AC || k == K_HOME || k == K_PREVTAB || k == K_NEXTTAB) break;
        if(k == K_LEFT || k == K_RIGHT) {
            int way = k == K_RIGHT ? 1 : -1;
            if(phase()) { double n = round((t - de_t0) / dt) + way; t = de_t0 + n * dt; if((n > 0 && (t - de_t1) * dt > 0) || n > 120) t = de_t1; }
            else {
                /* columns, so that x is as short a number as the window gives; the window follows */
                int col0 = (int)round(gt_px(t));
                t = gt_clean(gt_col_x(col0 + 3 * way), gt_xmax - gt_xmin);
                if(t > gt_xmax && t <= hi + 3 * px) { gt_xmin += 36 * px; gt_xmax += 36 * px; }
                if(t < gt_xmin && t >= lo - 3 * px) { gt_xmin -= 36 * px; gt_xmax -= 36 * px; }
            }
        }
        if(k == K_UP || k == K_DOWN) {
            int n = de_ncv * each, at = (i * each + j + (k == K_DOWN ? 1 : n - 1)) % n;
            cur = i = at / each; j = at % each;
        }
        if(k == K_SHIFT || k == K_ALPHA) { keypad_type(&(cursor_t){ NULL, 0 }, k); continue; }
        if(popup_value_key(k) && k != K_PLUS) {
            double v;
            if(gt_ask_number(de_sys.kind > DE_SECOND ? "T:" : "x:", &v, k, gt_draw_bare)) t = v;
        }
    }
    tracing = false;
}

/* one more curve, from where the pointer is; it stays for another one */
static void add_start(double x, double y)
{
    de_in_t *d = &de_in[de_sys.kind];
    /* its numbers go in the Setup tab too, as short as the window's dots allow */
    int i = d->nst;
    if(i == 1 && !d->st[0][0] && !d->st[0][1]) i = 0;
    double v[DE_MAX] = { x, y, 0 };
    for(int j = 0; j < 2; j++) {
        double dot = j ? (gt_ymax - gt_ymin) / (GY1 - GY0) : (gt_xmax - gt_xmin) / (GX1 - GX0), u = pow(10, floor(log10(dot)));
        v[j] = round(v[j] / u) * u;
        d->st[i][j] = m2_new(NULL, 0, false);
        char t[32];
        snprintf(t, sizeof t, "%.8g", v[j]);
        v[j] = strtod(t, NULL);
        if(d->st[i][j]) conic_value_expr(d->st[i][j], v[j]);
    }
    d->nst = i + 1;
    cur = de_ncv;
    de_curve_t *c = &de_cv[de_ncv++];
    memset(c, 0, sizeof *c);
    c->t = de_sys.kind ? de_t0 : v[0];
    if(de_sys.kind) memcpy(c->y, v, sizeof v); else c->y[0] = v[1];
    gt_data_key++;
}
static bool can_pick(void) { return !de_sys.kind || (phase() && de_sys.n == 2); }
static void pick(void)
{
    int col = (GX0 + GX1) / 2, row = (GY0 + GY1) / 2;
    tracing = true;
    key_wait_release();
    while(!de_home) {
        gt_draw_bare();
        gt_status_prompt(de_ncv < DE_STARTS ? "Press [OK] to start here" : "8 curves at most");
        double x = gt_clean(gt_col_x(col), gt_xmax - gt_xmin), y = gt_clean(gt_row_y(row), gt_ymax - gt_ymin);
        gt_pointer(col, row, 0xf81f);
        say(0, at_bottom(198), OS_BLACK, phase() ? de_name(de_sys.kind, 0) : "x", x);
        say(at_mid_x(192), at_bottom(198), OS_BLACK, phase() ? de_name(de_sys.kind, 1) : "y", y);
        dupdate();
        int k = key_wait();
        if(k == K_HOME) de_home = true;
        if(k == K_BACK || k == K_AC || k == K_HOME) break;
        if(k == K_OK || k == K_EXE) { if(de_ncv < DE_STARTS) add_start(x, y); }
        else gt_pointer_move(k, &col, &row);
    }
    tracing = false;
}

/* the equilibrium points in the window, one after another */
static void points(void)
{
    de_point_t p[12];
    double w[4] = { gt_xmin, gt_xmax, gt_ymin, gt_ymax };
    de_letters_moved();
    work_begin();
    int n = de_points(&de_sys, w, p, 12), how = work_end(), i = 0;
    if(how) { work_break(how, gt_behind_graph); return; }
    if(!n) { popup_message("Not Found", "in this window", gt_behind_graph); return; }
    tracing = true;
    key_wait_release();
    while(!de_home) {
        gt_draw_bare();
        gt_status_prompt(n > 1 ? "Use [\xe6\x90]/[\xe6\x91]keys." : "Equilibrium Point");
        char t[64], a[24], b[24];
        double half = p[i].tr / 2, d = half * half - p[i].det, r = sqrt(fabs(d));
        if(d < 0) {
            de_num_text(half, a, sizeof a); de_num_text(r, b, sizeof b);
            if(fabs(half) < 1e-9 * r) snprintf(t, sizeof t, "Eigenvalues %si, -%si", b, b);
            else snprintf(t, sizeof t, "Eigenvalues %s+%si, %s-%si", a, b, a, b);
        }
        else {
            de_num_text(half + r, a, sizeof a); de_num_text(half - r, b, sizeof b);
            snprintf(t, sizeof t, "Eigenvalues %s, %s", a, b);
        }
        gt_readout(0, 24, OS_BLACK, t);
        int r0 = at_bottom(183);
        gt_readout(0, r0, 0x001f, de_point_name[p[i].type]);
        say(0, at_bottom(198), OS_BLACK, de_name(de_sys.kind, 0), p[i].x);
        say(at_mid_x(192), at_bottom(198), OS_BLACK, de_name(de_sys.kind, 1), p[i].y);
        gt_pointer((int)round(gt_px(p[i].x)), (int)round(gt_py(p[i].y)), 0xf81f);
        dupdate();
        int k = key_wait();
        if(k == K_HOME) de_home = true;
        if(k == K_LEFT || k == K_UP) i = (i + n - 1) % n;
        else if(k == K_RIGHT || k == K_DOWN) i = (i + 1) % n;
        else break;
    }
    tracing = false;
}

//--- the tab --------------------------------------------------------------------------------

static uint32_t letters(void)
{
    uint32_t all = 0;
    for(int i = 0; i < de_sys.n; i++) all |= de_sys.f[i].letters;
    return all;
}

static void tools(void)
{
    enum { TRACE, START, MODIFY, OTHER, POINTS, EXACT, TABLE, WINDOW, ZOOM, PAN, ALL };
    static char const *const name[ALL] = { "Trace", "New Starting Point", "Modify", "Phase Plane", "Equilibrium Points", "Exact Solution", "Numerical Table",
        "View Window", "Zoom", "Pan" };
    popitem_t it[ALL];
    int ids[ALL], n = 0, sel = 0;
    for(int i = 0; i < ALL; i++) {
        if((i == EXACT && (!de_ncv || de_sys.kind == DE_THREE)) || (i == TABLE && (!de_ncv || de_sys.kind > DE_SECOND)) || (i == START && !can_pick()) || (i == MODIFY && !letters()) || (i == OTHER && !de_sys.kind) || (i == POINTS && !(phase() && has_field()))) continue;
        it[n] = (popitem_t){ i == OTHER && de_view ? "Against the Time" : name[i], NULL, i == ZOOM ? POP_CHEVRON : 0 };
        if(i == OTHER && de_view && de_sys.kind == DE_SECOND) it[n].label = "Against x";
        ids[n++] = i;
    }
    while((sel = popup_list_own("Tools", it, n, sel, behind)) >= 0) {
        int t = ids[sel];
        if(t == OTHER) { if(de_ncv || !de_view) de_view = !de_view; else popup_message("Pick a starting", "point first", behind); return; }
        if(t == EXACT) { de_exact(cur, true, behind); full = true; return; }
        if(t == TABLE) { de_table_run(cur, behind); de_ex_drop(); full = true; return; }
        enter();
        gt_hold_graph();
        bool done = true;
        if(t == TRACE) trace();
        if(t == START) pick();
        if(t == MODIFY) { gt_mod_letters = letters(); gt_modify_run(); gt_mod_letters = 0; }
        if(t == POINTS) points();
        if(t == WINDOW) gt_view_window(behind_tool, false);
        if(t == ZOOM) done = gt_zoom_menu(behind);
        if(t == PAN) gt_pan();
        if(done) gt_graph_full = true;
        leave();
        if(done) return;
    }
    full = true;
    if(popup_exit_key == K_HOME) de_home = true;
}

void de_graph_tab(void)
{
    /* a phase plane needs two unknowns to be one */
    if(!de_sys.kind) de_view = 0;
    gt_graph_keep(true);
    while(!de_home) {
        enter();
        work_begin();
        gt_graph_screen();
        int how = work_end();
        leave();
        if(how) { work_break(how, de_draw_setup); break; }
        dupdate();
        int k = key_wait();
        if(k == K_HOME) { de_home = true; break; }
        if(k == K_BACK || k == K_PREVTAB) break;
        if(k == K_TOOLS) { tools(); continue; }
        if(k == K_SETTINGS) { conic_settings(behind); continue; }
        if(k == K_SHIFT || k == K_ALPHA) { if(os_shift_unused) full = true; continue; }
        enter();
        if((k == K_OK || k == K_EXE) && can_pick()) { pick(); gt_graph_full = true; }
        else gt_graph_key(k);
        leave();
    }
    gt_graph_keep(false);
}
