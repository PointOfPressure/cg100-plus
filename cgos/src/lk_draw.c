/* V210FORMALL: drawings that forms of more than one file share (lk_draw.h) */
#include "lk_draw.h"
#include <math.h>
#include <stddef.h>
#include <stdio.h>
#define PI 3.14159265358979
#define SIGMA "\xe6\x51"

/* --- the normal curve */
static void at_z(fp_bell_t const *b, double z, int i)
{
    double const x = fp_bell_x(b, z), t = z > 3 ? 3 : z < -3 ? -3 : z;
    fp_line(x, b->y + 3, x, b->y - b->h * exp(-t * t / 2), i);
    fp_row(x, b->y + 3, FP_S, i);
}
void lkd_normal(fp_t const *p)
{
    fp_bell_t const b = fp_bell(p);
    double const m = fp_num(0, NAN), s = fp_num(1, NAN);
    double lo = fp_num(2, NAN), hi = fp_num(3, NAN);
    bool const scale = isfinite(m) && s > 0, l = fp_has(2), h = fp_has(3);
    fp_dash(b.x, b.y, b.x, b.y - b.h, 0);
    fp_row(b.x, b.y, FP_S, 0);
    if(!l && !h && fp_has(5)) {                     /* a value with a probability on one side */
        double q = fp_num(5, 0.25);
        if(!(q > 0 && q < 1)) q = 0.25;
        bool const up = fp_pick(4) == 1;
        double const z = fp_z(up ? 1 - q : q), x = fp_bell_x(&b, z);
        fp_shade(&b, up ? z : -4, up ? 4 : z, 5);
        fp_line(x, b.y + 3, x, b.y - b.h * exp(-z * z / 2), 5);
        fp_label(x, b.y + 3, FP_S, "\x90", NULL, 5);
        fp_row(fp_bell_x(&b, up ? (z > 1 ? z : 1) : (z < -1 ? z : -1)), b.y - b.h / 2, up ? FP_NE : FP_NW, 5);
        return;
    }
    if(!l && !h && fp_has(6) && fp_has(8)) {        /* a value whose probability is known */
        double q = fp_num(8, 0.25);
        if(!(q > 0 && q < 1)) q = 0.25;
        bool const up = fp_pick(7) == 1;
        double const z = fp_z(up ? 1 - q : q);
        fp_shade(&b, up ? z : -4, up ? 4 : z, 8);
        at_z(&b, z, 6);
        if(fp_has(9) && fp_has(11)) { double const r = fp_num(11, 0.25); if(r > 0 && r < 1) at_z(&b, fp_z(fp_pick(10) == 1 ? 1 - r : r), 9); }
        return;
    }
    lo = scale && isfinite(lo) ? (lo - m) / s : -1;
    hi = scale && isfinite(hi) ? (hi - m) / s : 1;
    if(l && h && !(lo < hi)) return;
    if(!l && !h) { fp_shade(&b, -1, 1, FP_NONE); at_z(&b, -1, 2); at_z(&b, 1, 3); return; }
    fp_shade(&b, l ? lo : -4, h ? hi : 4, l ? 2 : 3);
    if(l) at_z(&b, lo, 2);
    if(h) at_z(&b, hi, 3);
}
/* the ends of the critical region of a test at field level (per cent), which: 0 less, 1 more, 2 both ends */
static double tail(int level, int which)
{
    double q = fp_num(level, 5) / 100;
    if(!(q > 0.0005 && q < 0.4)) q = 0.05;
    return -fp_z(which == 2 ? q / 2 : q);
}
void lkd_ntest(fp_t const *p)
{
    fp_bell_t const b = fp_bell(p);
    int const which = fp_pick(2);
    double const c = tail(3, which), m = fp_num(0, NAN), s = fp_num(1, NAN), n = fp_num(4, NAN);
    double x = fp_num(5, NAN);
    if(!isfinite(x)) x = fp_num(6, NAN) / n;
    fp_dash(b.x, b.y, b.x, b.y - b.h, 0);
    fp_row(b.x, b.y, FP_S, 0);
    if(which != 1) fp_shade(&b, -4, -c, 3);
    if(which != 0) fp_shade(&b, c, 4, 3);
    if(fp_has(3)) {
        char t[24];
        snprintf(t, sizeof t, "%g%%", which == 2 ? fp_num(3, 5) / 2 : fp_num(3, 5));
        fp_label(fp_bell_x(&b, which == 0 ? -c : c), b.y - b.h * exp(-c * c / 2), which == 0 ? FP_NW : FP_NE, t, "", 3);
        if(which == 2) fp_label(fp_bell_x(&b, -c), b.y - b.h * exp(-c * c / 2), FP_NW, t, "", 3);
    }
    if(isfinite(x) && isfinite(m) && s > 0 && n > 0) {
        double z = (x - m) / (s / sqrt(n));
        z = z > 3 ? 3 : z < -3 ? -3 : z;
        fp_line(fp_bell_x(&b, z), b.y + 3, fp_bell_x(&b, z), b.y - b.h * 0.4, 5);
        if(fp_has(5)) fp_row(fp_bell_x(&b, z), b.y + 3, FP_S, 5);
    }
}

/* --- the bars of B(n, p) from its first to its last that shows; those from a to b are thick, and part's */
static void bars(fp_t const *p, double n, double q, double a, double b, int part)
{
    if(!(n >= 1 && n <= 100000 && q > 0 && q < 1)) n = 10, q = 0.5, a = b = -1;
    n = floor(n);
    double const s = sqrt(n * q * (1 - q)), mode = floor((n + 1) * q) > n ? n : floor((n + 1) * q), h = (p->h < p->w * 0.62 ? p->h : p->w * 0.62) - 12, y = p->h / 2 + h / 2 + 4;
    double lo = floor(mode - 3.3 * s - 1), hi = ceil(mode + 3.3 * s + 1);
    if(lo < 0) lo = 0;
    if(hi > n) hi = n;
    double const most = floor(p->w / 4), each = ceil((hi - lo + 1) / most), gap = p->w / (floor((hi - lo) / each) + 1);
    fp_line(0, y, p->w, y, FP_NONE);
    for(int way = -1; way <= 1; way += 2) {
        double t = 1;                               /* this bar's height with the highest 1: each from the one next to it */
        for(double k = mode; k >= lo && k <= hi; k += way) {
            double const x = (floor((k - lo) / each) + 0.5) * gap, top = y - 1 - t * h;
            bool const on = k >= a && k <= b;
            if((way < 0 || k != mode) && fmod(k - lo, each) == 0) {
                if(top < y - 1.5) fp_line(x, y - 1, x, top, on ? part : FP_NONE);
                if(on && gap >= 4 && top < y - 1.5) fp_line(x + 1, y - 1, x + 1, top, part);
            }
            t *= way < 0 ? k / (n - k + 1) * (1 - q) / q : (n - k) / (k + 1) * q / (1 - q);
        }
    }
    double const at = a >= lo && a <= hi && a > 0 ? a : b;
    if(at >= lo && at <= hi && part != FP_NONE && fp_has(part)) fp_row((floor((at - lo) / each) + 0.5) * gap, y, FP_S, part);
}
void lkd_btest(fp_t const *p)
{
    double const x = fp_num(4, NAN), n = fp_num(0, NAN), q = fp_num(1, NAN);
    int const which = fp_pick(2);
    bool const low = which == 0 || (which == 2 && x < n * q);
    double const lev = fp_num(3, NAN) / 100;
    if(isfinite(x)) bars(p, n, q, low ? 0 : x, low ? x : n, 4);
    else if(which != 2 && lev > 0 && lev < 1 && n >= 1 && n <= 2000 && q > 0 && q < 1) {       /* the region asked for: as far in as the level lets it */
        double const qq = which == 0 ? q : 1 - q;
        double t = pow(1 - qq, n), sum = 0;
        int k = 0;
        if(t > 0) for(; k <= n && sum + t <= lev; k++) { sum += t; t *= (n - k) / (k + 1) * qq / (1 - qq); }
        if(!k) bars(p, n, q, -1, -1, FP_NONE);
        else if(which == 0) bars(p, n, q, 0, k - 1, 4);
        else bars(p, n, q, n - k + 1, n, 4);
    }
    else bars(p, n, q, -1, -1, FP_NONE);
}
void lkd_bdist(fp_t const *p)
{
    double const n = fp_num(0, NAN), q = fp_num(1, NAN);
    for(int i = 2; i <= 6; i++) if(fp_has(i)) {
        double const x = fp_num(i, NAN);
        /* X=, X at most, X<, X at least, X> */
        bars(p, n, q, i == 2 || i == 5 ? x : i == 6 ? x + 1 : 0, i == 2 || i == 3 ? x : i == 4 ? x - 1 : n, i);
        return;
    }
    if(fp_has(7) && fp_has(8)) bars(p, n, q, fp_num(7, -1), fp_num(8, -1), 8);
    else bars(p, n, q, -1, -1, FP_NONE);
}

/* --- triangle, sector, circle */
void lkd_triangle(fp_t const *p)
{
    double s[3], a[3], t = 0;                       /* sides and angles as far as they are known; else a triangle like most in papers */
    int ns = 0;
    for(int i = 0; i < 3; i++) { s[i] = fp_num(i, 0); a[i] = fp_num(3 + i, 0); ns += s[i] > 0; }
    bool real = ns == 3;
    for(int i = 0; i < 3 && !real; i++) {           /* two sides and the angle between them */
        int const j = (i + 1) % 3, k = (i + 2) % 3;
        if(a[i] > 0 && a[i] < 180 && s[j] > 0 && s[k] > 0) { s[i] = sqrt(s[j] * s[j] + s[k] * s[k] - 2 * s[j] * s[k] * cos(a[i] * PI / 180)); real = true; }
    }
    if(!real || !(s[0] + s[1] > s[2] * 1.05 && s[1] + s[2] > s[0] * 1.05 && s[0] + s[2] > s[1] * 1.05)) s[0] = 7, s[1] = 8, s[2] = 10;
    t = (s[1] * s[1] + s[2] * s[2] - s[0] * s[0]) / (2 * s[2]);         /* C over AB, from A */
    double const up = sqrt(s[1] * s[1] - t * t > 0 ? s[1] * s[1] - t * t : 0);
    double const x0 = t < 0 ? t : 0, x1 = t > s[2] ? t : s[2], k0 = p->w / (x1 - x0), k1 = p->h / (up > 0 ? up : 1), k = k0 < k1 ? k0 : k1;
    double const left = (p->w - (x1 - x0) * k) / 2 - x0 * k, y = p->h / 2 + up * k / 2;
    double const X[3] = { left, left + s[2] * k, left + t * k }, Y[3] = { y, y, y - up * k };
    static signed char const at[3] = { FP_SW, FP_SE, FP_N };
    for(int i = 0; i < 3; i++) {
        int const j = (i + 1) % 3, l = (i + 2) % 3;             /* side i is between the other two corners */
        fp_line(X[j], Y[j], X[l], Y[l], i);
        fp_row((X[j] + X[l]) / 2, (Y[j] + Y[l]) / 2, i == 0 ? FP_NE : i == 1 ? FP_NW : FP_S, i);
        fp_row(X[i], Y[i], at[i], 3 + i);
    }
    /* the angles' arcs, only the lit one's */
    fp_lit(true);
    for(int i = 0; i < 3; i++) {
        int const j = (i + 1) % 3, l = (i + 2) % 3;
        double a0 = atan2(Y[i] - Y[j], X[j] - X[i]) * 180 / PI, a1 = atan2(Y[i] - Y[l], X[l] - X[i]) * 180 / PI;
        while(a1 < a0) a1 += 360;
        if(a1 - a0 > 180) { double const m = a0 + 360; a0 = a1; a1 = m; }
        fp_arc(X[i], Y[i], 12, a0, a1, 3 + i);
    }
    fp_lit(false);
}
void lkd_sector(fp_t const *p)
{
    double a = fp_num(1, 1.1) * 180 / PI;
    if(!(a >= 15 && a <= 345)) a = a > 345 && a <= 361 ? 345 : 63;
    double const half = a / 2, r0 = p->w / 2 / (half < 90 ? sin(half * PI / 180) : 1), r1 = p->h / (half < 90 ? 1 : 1 - cos(half * PI / 180)), r = r0 < r1 ? r0 : r1;
    double const x = p->w / 2, y = p->h / 2 + (half < 90 ? r / 2 : (r + r * cos(half * PI / 180)) / 2), a0 = 90 - half, a1 = 90 + half;
    double const c = cos(a0 * PI / 180) * r, s = sin(a0 * PI / 180) * r;
    fp_line(x, y, x + c, y - s, 0);
    fp_line(x, y, x - c, y - s, 0);
    fp_arc(x, y, r, a0, a1, 2);
    fp_arc(x, y, 11, a0, a1, 1);
    fp_row(x + c / 2, y - s / 2, a > 180 ? FP_NE : FP_SE, 0);
    fp_row(x, y - 11, FP_N, 1);
    if(fp_has(2)) fp_row(x, y - r, FP_N, 2);
    fp_lit(true);
    fp_line(x - c, y - s, x + c, y - s, 4);
    fp_line(x - c, y - s, x + c, y - s, 5);
    fp_lit(false);
    if(fp_has(5)) { fp_dash(x - c, y - s, x + c, y - s, 5); fp_row(x, y - s, FP_S, 5); }
}
void lkd_circle(fp_t const *p)
{
    double const r = (p->w < p->h ? p->w : p->h) / 2 - 2, x = p->w / 2, y = p->h / 2;
    fp_arc(x, y, r, 0, 180, 0);
    fp_arc(x, y, r, 180, 360, 0);
    fp_dot(x, y, 1);
    fp_line(x, y, x + r * 0.94, y - r * 0.34, 2);
    fp_row(x, y, FP_SW, 1);
    fp_row(x + r * 0.5, y - r * 0.18, FP_N, 2);
    static float const at[3] = { 150, 330, 80 };                        /* A and B: a diameter; C: on it too */
    static char const *const name[3] = { "A", "B", "C" };
    static signed char const to[3] = { FP_NW, FP_SE, FP_N };
    for(int i = 0; i < 3; i++) if(fp_has(3 + i)) {
        double const c = x + r * cos(at[i] * PI / 180), s = y - r * sin(at[i] * PI / 180);
        fp_dot(c, s, 3 + i);
        fp_label(c, s, to[i], name[i], NULL, 3 + i);
    }
    if(fp_has(6)) { fp_dot(x - r * 0.45, y + r * 0.6, 6); fp_label(x - r * 0.45, y + r * 0.6, FP_E, "P", NULL, 6); }
    if(fp_has(8)) fp_line(x - r, y + r, x + r, y + r, 8);
}

/* --- the area under a curve */
/* the curve that was typed, between numbers; false: there are none yet, or it isn't all there */
static bool real_area(fp_t const *p)
{
    enum { N = 24, A = 4, B = 20 };             /* points across, and those the ends are at (a drawing has 90 pieces at most) */
    double a = fp_num(3, NAN), b = fp_num(4, NAN);
    double const w = p->w, h = p->h - 14;
    bool const met = !fp_has(3) && !fp_has(4) && fp_pair(&a, &b);     /* (no ends given: where they meet) */
    int const edge = fp_pick(1);
    if(!(a < b) || edge > 1 || (edge && !fp_has(2))) return false;
    double y[N + 1], e[N + 1], lo = 0, hi = 0;
    bool in[N + 1];
    for(int i = 0; i <= N; i++) {
        double const x = a + (b - a) * (i - A) / (B - A);
        bool ok = true;
        y[i] = fp_at(0, x, &in[i]);
        e[i] = edge ? fp_at(2, x, &ok) : 0;
        if(i < A || i > B) continue;
        if(!in[i] || !ok) return false;
        lo = fmin(lo, fmin(y[i], e[i]));
        hi = fmax(hi, fmax(y[i], e[i]));
    }
    if(!(hi > lo)) return false;
    #define X(i) (w * (i) / N)
    #define Y(v) (2 + h * (hi - (v)) / (hi - lo))
    #define IN(i) (in[i] && Y(y[i]) >= -1 && Y(y[i]) <= p->h - 10)
    fp_line(0, Y(0), w, Y(0), edge ? FP_NONE : 1);
    if(a < 0 && b > 0) fp_line(w * (A - a / (b - a) * (B - A)) / N, 0, w * (A - a / (b - a) * (B - A)) / N, h + 4, FP_NONE);
    for(int i = 0; i < N; i++) {
        if(IN(i) && IN(i + 1)) fp_line(X(i), Y(y[i]), X(i + 1), Y(y[i + 1]), 0);
        if(edge && Y(e[i]) >= -1 && Y(e[i + 1]) >= -1 && Y(e[i]) <= h + 4 && Y(e[i + 1]) <= h + 4) fp_line(X(i), Y(e[i]), X(i + 1), Y(e[i + 1]), 2);
    }
    for(double x = ceil(X(A)); x <= X(B); x += 4) {
        double const t = x * N / w;
        int const i = t >= N ? N - 1 : (int)t;
        double const c = Y(y[i] + (y[i + 1] - y[i]) * (t - i)), d = Y(e[i] + (e[i + 1] - e[i]) * (t - i)), top = fmin(c, d) + 2, end = fmax(c, d) - 1;
        if(end > top) fp_line(x, top, x, end, FP_NONE);
    }
    fp_line(X(A), Y(0), X(A), Y(y[A]), 3);
    fp_line(X(B), Y(0), X(B), Y(y[B]), 4);
    double const under = fmax(Y(0), Y(lo)) + 3;
    if(met) {
        char t[2][16];
        for(int i = 0; i < 2; i++) { snprintf(t[i], sizeof t[i], "%s%.3g", (i ? b : a) < 0 ? "\x87" : "", fabs(i ? b : a)); fp_label(X(i ? B : A), under, FP_S, t[i], "", 3 + i); }
    }
    else { fp_row(X(A), under, FP_S, 3); fp_row(X(B), under, FP_S, 4); }
    #undef X
    #undef Y
    #undef IN
    return true;
}
void lkd_area(fp_t const *p)
{
    if(real_area(p)) return;
    bool const line = fp_pick(1) != 0;
    double const h = p->h < p->w * 0.75 ? p->h : p->w * 0.75, y0 = p->h / 2 + h / 2 - 2, a = p->w * 0.2, b = p->w * 0.8, w = p->w;
    #define CURVE(x) (y0 - h * 0.9 * (1 - ((x) - w / 2) * ((x) - w / 2) / (w * w * 0.36)))
    #define EDGE(x) (line ? y0 - h * 0.12 - ((x) - a) / (b - a) * h * 0.22 : y0)
    int const n = 16;
    for(int i = 0; i < n; i++) { double const x = w * 0.03 + w * 0.94 * i / n, x1 = x + w * 0.94 / n; fp_line(x, CURVE(x), x1, CURVE(x1), 0); }
    fp_line(0, y0, w, y0, line ? FP_NONE : 1);
    if(line) fp_line(w * 0.03, EDGE(w * 0.03), w * 0.97, EDGE(w * 0.97), fp_has(2) ? 2 : 1);
    for(double x = ceil(a); x <= b; x += 4) fp_line(x, EDGE(x) - 1, x, CURVE(x) + 2, FP_NONE);
    fp_line(a, y0 + 3, a, CURVE(a), 3);
    fp_line(b, y0 + 3, b, CURVE(b), 4);
    if(fp_has(3)) fp_row(a, y0 + 3, FP_S, 3); else fp_label(a, y0 + 3, FP_S, "From", "", 3);
    if(fp_has(4)) fp_row(b, y0 + 3, FP_S, 4); else fp_label(b, y0 + 3, FP_S, "To", "", 4);
}

/* --- sets */
static void ring(double x, double y, double r, int part) { fp_arc(x, y, r, 0, 180, part); fp_arc(x, y, r, 180, 360, part); }
void lkd_events(fp_t const *p)
{
    double const r0 = p->w / 3.3, r1 = p->h / 2 - 8, r = r0 < r1 ? r0 : r1, y = p->h / 2, x = p->w / 2, d = r * 0.6;
    ring(x - d, y, r, 0);
    ring(x + d, y, r, 1);
    fp_label(x - d - r * 0.6, y - r * 0.8, FP_NW, "A", NULL, 0);
    fp_label(x + d + r * 0.6, y - r * 0.8, FP_NE, "B", NULL, 1);
    if(fp_has(2)) fp_row(x, y, FP_IN, 2);
    if(fp_has(7)) fp_row(x + d + r * 0.7, y + r * 0.75, FP_SE, 7);
}
static void three(fp_t const *p, double *x, double *y, double *r, int n)
{
    /* (three: as big as there is room, for a number in each part; the corners beside them are free for the names) */
    double const r0 = p->w / (n > 2 ? 2.9 : 3.3), r1 = n > 2 ? p->h / 2.45 : p->h / 2 - 8;
    *r = r0 < r1 ? r0 : r1;
    double const d = *r * (n > 2 ? 0.58 : 0.6), up = n > 2 ? *r * 0.46 : 0;
    x[0] = p->w / 2 - d; x[1] = p->w / 2 + d; x[2] = p->w / 2;
    y[0] = y[1] = p->h / 2 - up; y[2] = p->h / 2 + up;
}
/* the numbers of the sets by their names, those of the parts where they are: only[] the parts' rows (A, B, C, AB, AC, BC, ABC, outside) */
static void sets(fp_t const *p, int n, int const *ring_of, int const *part, double const *is)
{
    double x[3], y[3], r;
    three(p, x, y, &r, n);
    static char const *const name[3] = { "A", "B", "C" };
    for(int i = 0; i < n; i++) ring(x[i], y[i], r, ring_of[i]);
    fp_label(x[0] - r * 0.7, y[0] - r * 0.75, FP_NW, name[0], NULL, ring_of[0]);
    fp_label(x[1] + r * 0.7, y[1] - r * 0.75, FP_NE, name[1], NULL, ring_of[1]);
    if(n > 2) fp_label(x[2] + r * 0.75, y[2] + r * 0.7, FP_SE, name[2], NULL, ring_of[2]);
    double const mx = p->w / 2, my = n > 2 ? (y[0] * 2 + y[2]) / 3 : y[0];
    double const at[8][2] = { { x[0] - r * 0.5, y[0] - r * 0.15 }, { x[1] + r * 0.5, y[1] - r * 0.15 }, { mx, y[2] + r * 0.55 }, { mx, n > 2 ? y[0] - r * 0.3 : my },
        { mx - r * 0.6, y[0] + r * 0.68 }, { mx + r * 0.6, y[0] + r * 0.68 }, { mx, y[0] + r * 0.23 }, { x[0] - r * 0.7, y[2] + r * 0.8 } };
    for(int i = 0; i < 8; i++) if(part[i] >= 0 && fp_has(part[i]) && (n > 2 || i < 2 || i == 3 || i == 7)) {
        char t[24];
        if(is && !isfinite(is[i])) continue;                            /* the row counts more than this part, and how much more isn't known */
        if(is) snprintf(t, sizeof t, "%.4g", is[i]);
        fp_label(at[i][0], at[i][1], i == 7 ? FP_IN : FP_HERE, is ? t : fp_text(part[i]), "", part[i]);
    }
}
void lkd_sets(fp_t const *p)
{
    int const n = fp_has(4) || fp_has(6) || fp_has(7) || fp_has(8) ? 3 : 2;
    static int const ring_of[3] = { 2, 3, 4 }, whole[8] = { 2, 3, 4, 5, 6, 7, 8, 9 }, each[8] = { 2, 3, 4, 5, 6, 7, 8, 9 };
    if(fp_pick(1)) { sets(p, n, ring_of, each, NULL); return; }
    double v[8];                                    /* whole sets are given: what is left for each part */
    for(int i = 0; i < 8; i++) v[i] = fp_num(whole[i], NAN);
    double const abc = n > 2 ? v[6] : 0, ab = v[3] - abc, ac = n > 2 ? v[4] - abc : 0, bc = n > 2 ? v[5] - abc : 0;
    double const only[8] = { v[0] - ab - ac - abc, v[1] - ab - bc - abc, v[2] - ac - bc - abc, ab, ac, bc, abc, v[7] };
    sets(p, n, ring_of, whole, only);
}
void lkd_regions(fp_t const *p)
{
    static int const ring_of[3] = { FP_NONE, FP_NONE, FP_NONE }, each[8] = { 0, 1, 2, 3, 4, 5, 6, 7 };
    sets(p, fp_has(2) || fp_has(4) || fp_has(5) || fp_has(6) ? 3 : 2, ring_of, each, NULL);
}
