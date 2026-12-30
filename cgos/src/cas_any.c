/* CG100+ symbolic core, part 10: Equation > Simultaneous (Any), where simult( stops (cas_sim.c): 2 to 6 equations of any
   kind, every point that fits them all, and whether that is surely every one.
   The way there is Kin1009's (pull request #149: "Simultaneous > Any", which looked for one point):
   1. Rearrange: an equation gives one unknown in terms of the others; it goes into the rest, again and again, until one
      equation in one unknown is left.
   2. That one is solved exactly, or its real line is searched.
   3. What cannot be rearranged: Newton's method on all the equations at once, from many starts.
   Every point is put back into the equations as typed before it counts.
   V210SIMANY: all the points, and proof. 2. works with intervals: what f can be on a piece of the line. A piece where f
   can't be 0 has no root, one where f only rises or only falls has one at most (its ends say which), so the list is
   complete when no piece is left over. "No Solution" is said only when it is proved; "Infinitely Many" when a point has a
   whole curve of them through it, or when a dozen starts each end on a new point of one. */
#include "cas.h"
#include <float.h>
#include <math.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif
#ifndef M_PI_2
#define M_PI_2 (M_PI / 2)
#endif

#define MV ANY_MAX
#define ME (2 * MV)                     /* equations held at once (a bottom that is 0 adds one) */
#define MP 24                           /* points kept */

static cx num[MV];                      /* the equations as left - right, angles in radians */
static int ne, nv, sym[MV];             /* how many, and the unknowns */
static cx xpr[MV];                      /* unknown j in terms of those left; 0: not found yet */
static int ord[MV], nord;               /* the unknowns found, in order */
static struct { cx c[MV]; double d[MV]; } pt[MP];
static int points, pairs;
static int before_n;                    /* the Working's lines from before this file's */
static bool sure, stuck, inf, trunk;    /* sure: nothing was left out; trunk: before the first choice (its lines are the Working) */

static double val(cx f, double const *x)
{
    double sv[S_COUNT];
    for(int i = 0; i < S_COUNT; i++) sv[i] = NAN;
    for(int j = 0; j < nv; j++) sv[sym[j]] = x[j];
    return cas_eval(f, sv);
}

/* The largest term: what "0" is measured against */
static double size(cx f, double const *x)
{
    double m = 1;
    for(int i = 0; c_type(f) == C_ADD && i < c_n(f); i++) {
        double a = fabs(val(c_arg(f, i), x));
        if(a > m) m = a;
    }
    return m;
}

/* how far off the worst equation is; INFINITY: one has no value there */
static double off(double const *x)
{
    double m = 0;
    for(int i = 0; i < ne; i++) {
        double r = fabs(val(num[i], x)) / size(num[i], x);
        if(!isfinite(r)) return INFINITY;
        if(r > m) m = r;
    }
    return m;
}

//--- Intervals: what an expression can be on a piece of the line ------------------------------------------------

typedef struct { double lo, hi; bool und, none; } iv_t;     /* und: no value somewhere on it, perhaps; none: nowhere */
static iv_t const ALL = { -INFINITY, INFINITY, false, false };

/* a bit wider, for what rounding lost (0 stays: x^2 is never below it) */
static iv_t wider(iv_t v)
{
    if(!(v.lo > -INFINITY)) v.lo = -INFINITY;
    if(!(v.hi < INFINITY)) v.hi = INFINITY;
    if(v.lo == INFINITY) v.lo = DBL_MAX;
    if(v.hi == -INFINITY) v.hi = -DBL_MAX;
    v.lo -= fabs(v.lo) * 2e-15;
    v.hi += fabs(v.hi) * 2e-15;
    return v;
}
static double times(double a, double b) { return a == 0 || b == 0 ? 0 : a * b; }
static iv_t iv_mul(iv_t a, iv_t b)
{
    double p[4] = { times(a.lo, b.lo), times(a.lo, b.hi), times(a.hi, b.lo), times(a.hi, b.hi) };
    iv_t r = { p[0], p[0], a.und || b.und, a.none || b.none };
    for(int i = 1; i < 4; i++) { r.lo = fmin(r.lo, p[i]); r.hi = fmax(r.hi, p[i]); }
    return wider(r);
}
/* only from lo to hi has the function a value */
static iv_t clip(iv_t a, double lo, double hi)
{
    if(a.hi < lo || a.lo > hi) a.none = true;
    if(a.lo < lo) { a.lo = lo; a.und = true; }
    if(a.hi > hi) { a.hi = hi; a.und = true; }
    return a;
}
static iv_t iv_ln(iv_t a)
{
    a = clip(a, 0, INFINITY);
    if(a.hi <= 0) a.none = true;
    if(a.lo <= 0) a.und = true;
    a.lo = a.lo > 0 ? log(a.lo) : -INFINITY;
    a.hi = a.hi > 0 ? log(a.hi) : -INFINITY;
    return wider(a);
}
/* b^e, e = p/q: odd (p, q odd) keeps b's sign, else b's size counts; an even root wants b >= 0 */
static iv_t iv_power(iv_t b, int64_t p, int64_t q)
{
    double e = fabs((double)p / q);
    bool odd = p % 2 && q % 2;
    if(q % 2 == 0) b = clip(b, 0, INFINITY);
    iv_t r = b;
    double l = pow(fabs(b.lo), e), h = pow(fabs(b.hi), e);
    if(odd) { r.lo = b.lo < 0 ? -l : l; r.hi = b.hi < 0 ? -h : h; }
    else { r.lo = b.lo <= 0 && b.hi >= 0 ? 0 : fmin(l, h); r.hi = fmax(l, h); }
    r = wider(r);
    if(p > 0) return r;
    if(r.lo <= 0 && r.hi >= 0) {                /* one over it */
        r.und = true;
        double a = r.lo, c = r.hi;
        if(a == 0 && c == 0) r.none = true;
        r.lo = a < 0 ? -INFINITY : 1 / c;
        r.hi = c > 0 ? INFINITY : 1 / a;
        return wider(r);
    }
    double t = r.lo;
    r.lo = 1 / r.hi;
    r.hi = 1 / t;
    return wider(r);
}
static iv_t iv_sin(iv_t a)
{
    iv_t r = { -1, 1, a.und, a.none };
    if(!(a.hi - a.lo < 2 * M_PI) || fabs(a.lo) > 1e9) return r;
    double s = sin(a.lo), t = sin(a.hi);
    bool top = floor((a.hi - M_PI_2) / (2 * M_PI) + 1e-12) > floor((a.lo - M_PI_2) / (2 * M_PI) - 1e-12);
    bool low = floor((a.hi + M_PI_2) / (2 * M_PI) + 1e-12) > floor((a.lo + M_PI_2) / (2 * M_PI) - 1e-12);
    if(!low) r.lo = fmin(s, t) - 1e-13;
    if(!top) r.hi = fmax(s, t) + 1e-13;
    return r;
}
static iv_t rises(iv_t a, double (*f)(double)) { a.lo = f(a.lo); a.hi = f(a.hi); return wider(a); }

static iv_t add(iv_t a, iv_t b)
{
    iv_t r = { a.lo + b.lo, a.hi + b.hi, a.und || b.und, a.none || b.none };
    r = wider(r);
    double m = fmax(isfinite(b.lo) ? fabs(b.lo) : 0, isfinite(b.hi) ? fabs(b.hi) : 0) * 1e-15;
    r.lo -= m;
    r.hi += m;
    return r;
}

/* f for s in x; every other letter can be anything */
static int spent;                       /* parts looked at so far: the calculator does about 100,000 a second */
#define SPEND 300000
static iv_t iv(cx f, int s, iv_t x)
{
    int n = c_n(f);
    spent++;
    switch(c_type(f)) {
    case C_NUM: { int64_t k; iv_t r = { c_float(f), c_float(f), false, false }; return c_integer(f, &k) ? r : wider(r); }
    case C_FLT: return wider((iv_t){ c_float(f), c_float(f), false, false });
    case C_SYM: {
        double v = c_kind(f) == s ? NAN : cas_eval(f, NULL);
        return c_kind(f) == s ? x : isfinite(v) ? wider((iv_t){ v, v, false, false }) : ALL; }
    case C_ADD: {
        iv_t r = { 0, 0, false, false };
        double m = 0;
        bool whole = true;                      /* whole numbers: nothing is rounded */
        for(int i = 0; i < n; i++) {
            iv_t t = iv(c_arg(f, i), s, x);
            r.und |= t.und; r.none |= t.none;
            r.lo += t.lo; r.hi += t.hi;
            if(isfinite(t.lo)) { m = fmax(m, fabs(t.lo)); if(t.lo != floor(t.lo)) whole = false; }
            if(isfinite(t.hi)) { m = fmax(m, fabs(t.hi)); if(t.hi != floor(t.hi)) whole = false; }
        }
        cx c[13];
        int d = s >= 0 && (isinf(x.lo) || isinf(x.hi)) && (x.lo > 0 || x.hi < 0) ? cas_poly(f, s, c, 12) : 0;
        cas_error = 0;
        if(d > 1) {                             /* far out x^2 - 3x is x^2 (1 - 3/x): the first term says how it goes */
            iv_t g = { 0, 0, false, false };
            for(int i = 0; i <= d; i++) g = add(g, iv_mul(iv(c[i], s, x), i < d ? iv_power(x, i - d, 1) : (iv_t){ 1, 1, false, false }));
            g = iv_mul(g, iv_power(x, d, 1));
            r.lo = fmax(r.lo, g.lo);
            r.hi = fmin(r.hi, g.hi);
        }
        r = wider(r);
        if(!whole || m > 1e15) { r.lo -= m * 1e-15; r.hi += m * 1e-15; }
        return r; }
    case C_MUL: {
        iv_t r = iv(c_arg(f, 0), s, x);
        for(int i = 1; i < n; i++) r = iv_mul(r, iv(c_arg(f, i), s, x));
        return r; }
    case C_POW: {
        int64_t p, q;
        iv_t b = iv(c_arg(f, 0), s, x);
        if(c_rational(c_arg(f, 1), &p, &q) && p) return iv_power(b, p, q);
        return rises(iv_mul(iv_ln(b), iv(c_arg(f, 1), s, x)), exp); }
    case C_FN: {
        iv_t a = iv(c_arg(f, 0), s, x), h = a;
        switch(c_kind(f)) {
        case F_SIN: return iv_sin(a);
        case F_COS: h.lo += M_PI_2; h.hi += M_PI_2; return iv_sin(h);
        case F_TAN:
            if(!(a.hi - a.lo < M_PI) || fabs(a.lo) > 1e9 || floor((a.hi + M_PI_2) / M_PI + 1e-12) > floor((a.lo + M_PI_2) / M_PI - 1e-12))
                return (iv_t){ -INFINITY, INFINITY, true, a.none };
            return rises(a, tan);
        case F_ASIN: return rises(clip(a, -1, 1), asin);
        case F_ACOS: a = clip(a, -1, 1); h = a; h.lo = acos(a.hi); h.hi = acos(a.lo); return wider(h);
        case F_ATAN: return rises(a, atan);
        case F_SINH: return rises(a, sinh);
        case F_TANH: return rises(a, tanh);
        case F_ASINH: return rises(a, asinh);
        case F_ACOSH: return rises(clip(a, 1, INFINITY), acosh);
        case F_ATANH: return rises(clip(a, -1, 1), atanh);
        case F_LN: return iv_ln(a);
        case F_COSH: case F_ABS:
            h.lo = a.lo <= 0 && a.hi >= 0 ? 0 : fmin(fabs(a.lo), fabs(a.hi));
            h.hi = fmax(fabs(a.lo), fabs(a.hi));
            return c_kind(f) == F_ABS ? h : rises(h, cosh);
        }
        return (iv_t){ -INFINITY, INFINITY, true, false }; }
    }
    return (iv_t){ -INFINITY, INFINITY, true, false };
}
static int side(iv_t v) { return v.lo > 0 ? 1 : v.hi < 0 ? -1 : 0; }

//--- One equation in one unknown: every root ----------------------------------------------------------------------

#define MR 24
#define MD 6
#define MF 4
typedef struct { cx d[MD]; int nd; } way_t;                 /* f and its derivatives */
static way_t way[MF];                                       /* f, and f times e^u: 0 at the same places */
static struct { cx const *d; int nd, s, n; double r[MR]; bool left; } L;     /* the one looked at; the roots; left: a piece was left over */
static void use(int w) { L.d = way[w].d; L.nd = way[w].nd; }

static double at(int k, double x)
{
    double sv[S_COUNT];
    for(int i = 0; i < S_COUNT; i++) sv[i] = NAN;
    sv[L.s] = x;
    return cas_eval(L.d[k], sv);
}
static bool zero(double x, double tol)
{
    double sv[S_COUNT], m = 1;
    for(int i = 0; i < S_COUNT; i++) sv[i] = NAN;
    sv[L.s] = x;
    cx f = L.d[0];
    for(int i = 0; c_type(f) == C_ADD && i < c_n(f); i++) m = fmax(m, fabs(cas_eval(c_arg(f, i), sv)));
    return isfinite(m) && fabs(cas_eval(f, sv)) <= tol * m;
}
static void root(double x)
{
    for(int i = 0; i < L.n; i++) if(fabs(L.r[i] - x) < 1e-9 * (1 + fabs(x))) return;
    if(L.n < MR) L.r[L.n++] = x;
    else L.left = true;
}
/* where the k-th derivative changes sign from a to b */
static double bisect(int k, double a, double b)
{
    bool neg = at(k, a) < 0;
    for(int i = 0; i < 100; i++) {
        double m = (a + b) / 2;
        if(m == a || m == b) break;
        if((at(k, m) < 0) == neg) a = m; else b = m;
    }
    return (a + b) / 2;
}
/* f only rises, or only falls, from a to b */
static void one_way(double a, double b)
{
    double p = at(0, a), q = at(0, b);
    if(isnan(p) || isnan(q)) { L.left = true; return; }
    if(zero(a, 1e-14)) root(a);
    else if(zero(b, 1e-14)) root(b);
    else if((p < 0) != (q < 0)) root(bisect(0, a, b));
}
/* from the end e outwards for ever: f, f' ... all go away from 0 there, the last one everywhere; true: settled */
static bool tail(iv_t x, iv_t f)
{
    bool right = x.hi == INFINITY;
    double e = right ? x.lo : x.hi;
    if(f.und) return false;
    for(int k = 1; k < L.nd; k++) {
        iv_t v = iv(L.d[k], L.s, x);
        if(v.und) return false;
        int g = side(v), want = g;
        if(!g) continue;
        bool away = true;
        for(int j = k - 1; j >= 0; j--) {
            double y = at(j, e);
            if(!right) want = -want;
            if(!(want > 0 ? y > 0 : y < 0)) away = false;
        }
        if(away) return true;
        if(k > 1) continue;
        for(double m = e * 2; fabs(m) < 1e300; m *= 8) {     /* one way, towards 0: does it get there? */
            double y = at(0, m);
            if(isnan(y)) return false;
            if((y < 0) != (at(0, e) < 0)) { one_way(right ? e : m, right ? m : e); return true; }
        }
        return false;
    }
    return false;
}

/* the powers of e in f, as e^u: up to max */
static int powers(cx f, int s, cx *u, int max, int n)
{
    if(c_type(f) == C_POW && c_free_of(c_arg(f, 0), s) && !c_free_of(c_arg(f, 1), s)) {
        for(int i = 0; i < n; i++) if(!c_cmp(u[i], f)) return n;
        if(n < max) u[n++] = f;
        return n;
    }
    if(c_type(f) == C_ADD || c_type(f) == C_MUL) for(int i = 0; i < c_n(f); i++) n = powers(c_arg(f, i), s, u, max, n);
    return n;
}
static void derive(way_t *w, cx f, int s)
{
    int e0 = cas_error;
    w->d[0] = f;
    for(w->nd = 1; w->nd < MD; w->nd++) {
        cx g = cas_diff(w->d[w->nd - 1], s);
        if(cas_error || !g) { cas_error = e0; break; }
        w->d[w->nd] = g;
    }
}

/* f(s) = 0: the real roots into L.r, those near 0 first. Afterwards L.left: there may be more */
static void line_search(cx f, int s)
{
    static double const edge[] = { 0, 1, 4, 16, 100, 1000, 1e6, INFINITY };
    iv_t st[80];
    int n = 0, e0 = cas_error, stop = spent + SPEND / 4;
    cas_mark_t m0 = cas_mark();
    double bound = INFINITY;
    cx c[13];
    int deg = cas_poly(f, s, c, 12);
    cas_error = e0;
    if(deg > 0) {                               /* no root of a polynomial is outside this */
        double m = 0, top = fabs(cas_eval(c[deg], NULL));
        for(int i = 0; i < deg; i++) m = fmax(m, fabs(cas_eval(c[i], NULL)));
        if(top > 0 && isfinite(m / top)) bound = 1.001 + m / top;
    }
    L.s = s; L.n = 0; L.left = false;
    cx u[MF - 1];
    int nw = 1, nu = powers(f, s, u, MF - 1, 0);
    derive(&way[0], f, s);
    for(int i = 0; i < nu; i++) {
        cx g = cas_expand(c_div(f, u[i]));
        if(cas_error || !g) { cas_error = e0; continue; }
        derive(&way[nw++], g, s);
    }
    for(int i = 6; i >= 0; i--) {
        if(edge[i] > bound) continue;
        st[n++] = (iv_t){ -edge[i + 1], -edge[i], false, false };
        st[n++] = (iv_t){ edge[i], edge[i + 1], false, false };
    }
    while(n) {
        if(cas_stopped() || spent > stop || spent > SPEND || L.n == MR) { L.left = true; break; }
        iv_t x = st[--n], fv[MF];
        double a = x.lo, b = x.hi;
        bool done = false;
        for(int w = 0; w < nw && !done; w++) { fv[w] = iv(way[w].d[0], s, x); done = fv[w].none || side(fv[w]); }
        if(done) continue;
        if(isinf(a) || isinf(b)) {
            for(int w = 0; w < nw && !done; w++) { use(w); done = tail(x, fv[w]); }
            if(!done) L.left = true;
            continue;
        }
        for(int w = 0; w < nw && !done; w++) {
            use(w);
            if(fv[w].und || L.nd < 2) continue;
            done = true;
            iv_t d = iv(L.d[1], s, x);
            if(!d.und && side(d)) { one_way(a, b); continue; }
            iv_t d2 = L.nd > 2 && !d.und ? iv(L.d[2], s, x) : ALL;
            if(!d2.und && side(d2)) {           /* curved one way: one turning point at most */
                double p = at(1, a), q = at(1, b);
                if((p < 0) == (q < 0)) { one_way(a, b); continue; }
                double m = bisect(1, a, b);
                if(zero(m, 1e-13)) root(m);     /* it touches 0 */
                else { one_way(a, m); one_way(m, b); }
                continue;
            }
            done = false;
        }
        if(done) continue;
        use(0);
        if(b - a < 1e-7 * (1 + fabs(a))) {      /* an end of where f has values, or flatter than a touch */
            double m = (a + b) / 2, q = round(m * 24) / 24;
            if(zero(q, 1e-14) && fabs(q - m) < 1e-6) root(q);
            else if(zero(a, 1e-14)) root(a);
            else if(zero(b, 1e-14)) root(b);
            L.left = true;
            continue;
        }
        double m = a > 0 && b > 4 * a ? sqrt(a * b) : b < 0 && a < 4 * b ? -sqrt(a * b) : (a + b) / 2;
        if(n > (int)(sizeof st / sizeof *st) - 2) { L.left = true; continue; }
        iv_t lo = { a, m, false, false }, hi = { m, b, false, false };
        st[n++] = a >= 0 ? hi : lo;             /* the half nearer 0 next */
        st[n++] = a >= 0 ? lo : hi;
    }
    cas_keep(m0, NULL, 0);                      /* (only numbers come out) */
}

/* ln s is somewhere in f */
static bool logs(cx f, int s)
{
    if(c_type(f) == C_FN && c_kind(f) == F_LN && c_type(c_arg(f, 0)) == C_SYM && c_kind(c_arg(f, 0)) == s) return true;
    for(int i = 0; i < c_n(f); i++) if(logs(c_arg(f, i), s)) return true;
    return false;
}

/* f(s) = 0 exactly where that can be done, else as decimals; false in sure: there may be more */
static int solve_one(cx f, int s, cx *r, int max)
{
    int n = 0, e0 = cas_error, w = cas_work_n(), deg = cas_poly(f, s, (cx[13]){ 0 }, 12);
    cas_error = e0;
    cx l = cas_has_trig(f, s) ? 0 : cas_solve(f, s);
    bool approx = cas_solve_approx();
    if(cas_error || !l || c_type(l) != C_LIST) { cas_error = e0; l = 0; }
    cas_work_trim(w);
    if(l && deg > 0 && !approx && !c_has_float(l) && !c_has_float(f)) {
        for(int i = 0; i < c_n(l) && n < max; i++) if(c_free_of(c_arg(l, i), S_I)) r[n++] = c_arg(l, i);
        if(n) return n;                         /* (none: looked at the other way too) */
    }
    line_search(f, s);
    if(L.left && logs(f, s)) {                  /* only s > 0 counts: again in t, s = e^t, where ln s and 1/s don't meet at 0 */
        cx g = cas_simplify(cas_subst(f, s, c_pow(c_sym(S_E), c_sym(s))));
        if(!cas_error && g) {
            int k = L.n;
            double old[MR];
            memcpy(old, L.r, sizeof old);
            line_search(g, s);
            if(L.left) { L.n = k; memcpy(L.r, old, sizeof old); }
            else for(int i = 0; i < L.n; i++) L.r[i] = exp(L.r[i]);
        }
        cas_error = e0;
    }
    if(L.left) sure = false;
    for(int i = 0; i < L.n && n < max; i++) {
        cx x = 0;
        for(int k = 0; l && k < c_n(l) && !x; k++)
            if(fabs(cas_eval(c_arg(l, k), NULL) - L.r[i]) < 1e-7 * (1 + fabs(L.r[i]))) x = c_arg(l, k);
        r[n++] = x ? x : cas_snap_root(f, s, L.r[i]);
        cas_error = e0;
    }
    for(int k = 0; l && k < c_n(l) && n < max; k++) {        /* (far out, or at an end) */
        double v = cas_eval(c_arg(l, k), NULL);
        bool have = !isfinite(v);
        for(int i = 0; i < L.n; i++) if(fabs(v - L.r[i]) < 1e-7 * (1 + fabs(v))) have = true;
        if(!have) r[n++] = c_arg(l, k);
    }
    cas_work_trim(w);
    return n;
}

//--- All equations at once ------------------------------------------------------------------------------------------

/* The step d from x where the m equations F in the letters us[0..n-1] (places in x) are r: (J'J + lam) d = -J'r */
static bool step(cx const *F, int m, int const *us, int n, double *x, double const *r, double lam, double *d, double J[ME][MV])
{
    double A[MV][MV + 1];
    for(int j = 0; j < n; j++) {
        double o = x[us[j]], h = 1e-6 * (1 + fabs(o));
        for(int i = 0; i < m; i++) {
            x[us[j]] = o + h;
            double up = val(F[i], x);
            x[us[j]] = o - h;
            J[i][j] = (up - val(F[i], x)) / (2 * h);
        }
        x[us[j]] = o;
    }
    for(int i = 0; i < n; i++) {
        for(int j = 0; j <= n; j++) {
            A[i][j] = 0;
            for(int q = 0; q < m; q++) A[i][j] += J[q][i] * (j < n ? J[q][j] : -r[q]);
        }
        A[i][i] += lam * (1e-9 + A[i][i]);
    }
    for(int c = 0; c < n; c++) {
        int p = c;
        for(int i = c + 1; i < n; i++) if(fabs(A[i][c]) > fabs(A[p][c])) p = i;
        if(!(fabs(A[p][c]) > 1e-300)) return false;
        for(int q = 0; q <= n; q++) { double t = A[p][q]; A[p][q] = A[c][q]; A[c][q] = t; }
        for(int i = 0; i < n; i++) {
            double g = A[i][c] / A[c][c];
            for(int q = c; q <= n && i != c; q++) A[i][q] -= g * A[c][q];
        }
    }
    for(int j = 0; j < n; j++) d[j] = A[j][n] / A[j][j];
    return true;
}
/* Damped Newton from x; the rank of the equations' slopes there comes back in *rank */
static bool descend(cx const *F, int m, int const *us, int n, double *x, int *rank)
{
    double r[ME], J[ME][MV], lam = 1e-3, e = 0;
    for(int i = 0; i < m; i++) { r[i] = val(F[i], x); e += r[i] * r[i]; }
    if(!isfinite(e)) return false;
    for(int it = 0; it < 60 && e != 0 && lam <= 1e12; it++) {
        double y[MV], ry[ME], d[MV], e2 = 0, far = 0;
        if(cas_stopped() || !step(F, m, us, n, x, r, lam, d, J)) return false;
        memcpy(y, x, sizeof y);
        for(int j = 0; j < n; j++) { y[us[j]] += d[j]; far += fabs(d[j]) / (1 + fabs(x[us[j]])); }
        for(int i = 0; i < m; i++) { ry[i] = val(F[i], y); e2 += ry[i] * ry[i]; }
        if(!(isfinite(e2) && e2 <= e)) { lam *= 10; continue; }
        memcpy(x, y, sizeof y);
        memcpy(r, ry, sizeof r);
        e = e2;
        lam *= 0.1;
        if(far < 1e-14) break;
    }
    for(int i = 0; i < m; i++) if(!(fabs(r[i]) <= 1e-10 * size(F[i], x))) return false;
    double d[MV], far = 0;                      /* still on its way: e^-x gets as near 0 as you like and is never there */
    if(!step(F, m, us, n, x, r, 1e-9, d, J)) return false;
    for(int j = 0; j < n; j++) far += fabs(d[j]) / (1 + fabs(x[us[j]]));
    if(!(far < 1e-4)) return false;
    if(!rank) return true;
    step(F, m, us, n, x, r, 1, d, J);           /* (for J) */
    int k = 0;
    bool used[ME] = { false };
    for(int c = 0; c < n; c++) {
        int p = -1;
        for(int i = 0; i < m; i++) if(!used[i] && fabs(J[i][c]) > 1e-4 && (p < 0 || fabs(J[i][c]) > fabs(J[p][c]))) p = i;
        if(p < 0) continue;
        used[p] = true;
        k++;
        for(int i = 0; i < m; i++) {
            double g = J[i][c] / J[p][c];
            for(int q = c; q < n && !used[i]; q++) J[i][q] -= g * J[p][q];
        }
    }
    *rank = k;
    return true;
}

static uint32_t rnd;
static double any(double sc) { rnd = rnd * 1103515245u + 12345u; return sc * (((rnd >> 8) & 0xffff) / 32768.0 - 1); }

/* 1.9999999999 as 2 where 2 fits */
static cx plain(double *x)
{
    for(int q = 1; q <= 12; q++) {
        double p = round(*x * q);
        if(fabs(*x - p / q) < 1e-7 && fabs(p) < 1e8) { *x = p / q; return c_rat((int64_t)p, q); }
    }
    return c_flt(*x);
}

/* a before b: x nearest 0 first, then y ... */
static bool before(double const *a, double const *b)
{
    for(int j = 0; j < nv; j++) {
        double p = fabs(a[j]), q = fabs(b[j]), tol = 1e-8 * (1 + p);
        if(fabs(p - q) > tol) return p < q;
        if(fabs(a[j] - b[j]) > tol) return a[j] > b[j];
    }
    return false;
}

/* A point: kept if it fits and is a new one. Decimals are sharpened on all the equations first */
static void point(cx const *c, double const *d)
{
    if(cas_mem_hit) { sure = false; return; }   /* the arena is full: nothing worked out since is right */
    double x[MV], w = off(d);
    cx v[MV];
    bool dec = false;
    if(w == INFINITY) return;
    memcpy(x, d, nv * sizeof *x);
    memcpy(v, c, nv * sizeof *v);
    for(int j = 0; j < nv; j++) if(c_has_float(v[j])) dec = true;
    if(dec && w < 1e-3) {
        int us[MV];
        double y[MV], z[MV];
        for(int j = 0; j < nv; j++) us[j] = j;
        memcpy(y, x, sizeof y);
        descend(num, ne, us, nv, y, NULL);
        bool near = off(y) <= w;
        for(int j = 0; j < nv; j++) if(!(fabs(y[j] - x[j]) < 1e-4 * (1 + fabs(x[j])))) near = false;
        if(near) memcpy(x, y, sizeof x);
        w = off(x);
        memcpy(z, x, sizeof z);
        cx p[MV];
        for(int j = 0; j < nv; j++) p[j] = plain(&z[j]);
        bool nice = off(z) < 1e-12;
        for(int j = 0; j < nv; j++) if(c_has_float(v[j])) v[j] = nice ? p[j] : c_flt(x[j]);
        if(nice) memcpy(x, z, sizeof x);
    }
    if(w > 1e-9) { if(w < 1e-4) sure = false; return; }
    for(int k = 0; k < points; k++) {
        bool same = true, kd = false;
        for(int j = 0; j < nv; j++) {
            if(fabs(pt[k].d[j] - x[j]) > 1e-6 * (1 + fabs(x[j]))) same = false;
            if(c_has_float(pt[k].c[j])) kd = true;
        }
        if(!same) continue;
        if(kd && !dec) memcpy(pt[k].c, v, sizeof v);
        return;
    }
    int k = points;
    if(k == MP) {                               /* the farthest one goes */
        sure = false;
        k = 0;
        for(int i = 1; i < MP; i++) if(before(pt[k].d, pt[i].d)) k = i;
        if(!before(x, pt[k].d)) return;
    }
    else points++;
    memset(&pt[k], 0, sizeof pt[k]);
    memcpy(pt[k].c, v, nv * sizeof *v);
    memcpy(pt[k].d, x, nv * sizeof *x);
}

/* the unknowns with an expression, from the values of those left */
static bool fill(double *x)
{
    for(int a = nord - 1; a >= 0; a--) { x[ord[a]] = val(xpr[ord[a]], x); if(!isfinite(x[ord[a]])) return false; }
    return true;
}

/* k equations, more unknowns than that: a point where they all slope their own way has a whole curve of points through it */
static void many(cx const *f, int k, int left)
{
    int us[MV], n = 0;
    for(int j = 0; j < nv; j++) if(left >> j & 1) us[n++] = j;
    for(int t = 0; t < 40 && !cas_stopped(); t++) {
        double x[MV] = { 0 };
        int rank = 0;
        for(int j = 0; j < n; j++) x[us[j]] = any(1 + t);
        if(k && !descend(f, k, us, n, x, &rank)) continue;
        if(!fill(x) || off(x) > 1e-8) continue;
        if(rank == k) { inf = true; return; }
        cx c[MV];
        for(int j = 0; j < nv; j++) c[j] = plain(&x[j]);
        point(c, x);
    }
    sure = false;
    stuck = true;
}

/* Every unknown has its expression: the point */
static void finish(void)
{
    cx v[MV];
    double d[MV];
    memcpy(v, xpr, sizeof v);
    for(int a = nord - 1; a >= 0; a--)
        for(int b = a - 1; b >= 0; b--) v[ord[b]] = cas_subst(v[ord[b]], sym[ord[a]], v[ord[a]]);
    for(int j = 0; j < nv; j++) {
        v[j] = cas_simplify(v[j]);
        if(cas_error || !v[j]) { cas_error = 0; stuck = true; sure = false; return; }
        d[j] = cas_eval(v[j], NULL);
        if(!isfinite(d[j])) return;
    }
    point(v, d);
}

static int nodes(cx a)
{
    int t = 1;
    for(int i = 0; i < c_n(a); i++) t += nodes(c_arg(a, i));
    return t;
}

/* The unknowns that f does not have as just a number of them (y^2, xy, sin y), a bit each */
static int curved(cx f)
{
    int m = 0;
    for(int j = 0; j < nv; j++) {
        cx c[2];
        if(!c_free_of(f, sym[j]) && (cas_poly(f, sym[j], c, 1) != 1 || c_type(c[1]) != C_NUM)) m |= 1 << j;
        cas_error = 0;
    }
    return m;
}

/* Two equations with y^2: one is taken from the other so that y^2 goes (the pair still means the same). Never
   one that brings another square or product in: the two would swap them for ever. */
static bool pair_off(cx *f, int k)
{
    if(pairs >= 40) return false;
    for(int p = 1; p <= nv; p++) {
        int j = p % nv;
        cx sq[ME];
        for(int i = 0; i < k; i++) {
            cx c[3];
            sq[i] = !c_free_of(f[i], sym[j]) && cas_poly(f[i], sym[j], c, 2) == 2 && c_type(c[2]) == C_NUM ? c[2] : 0;
            cas_error = 0;
        }
        for(int a = 0; a < k; a++)
            for(int i = 0; i < k; i++) {
                if(i == a || !sq[a] || !sq[i]) continue;
                cx h = cas_expand(c_sub(c_mul(sq[a], f[i]), c_mul(sq[i], f[a])));
                if(cas_error) { cas_error = 0; continue; }
                if(curved(h) & ~curved(f[i])) continue;
                f[i] = h;
                pairs++;
                if(trunk) cas_work("Take away to lose a square:", c_rel(R_EQ, h, c_int(0)));
                return true;
            }
    }
    return false;
}

static int times_in(cx f, int s)
{
    if(c_type(f) == C_SYM) return c_kind(f) == s;
    int t = 0;
    for(int i = 0; i < c_n(f); i++) t += times_in(c_arg(f, i), s);
    return t;
}
/* f = 0 solved for s leaves nothing out: s^2 with a number in front, or s in one place, nothing but numbers before it */
static bool whole_way(cx f, int s)
{
    cx c[3];
    int d = cas_poly(f, s, c, 2);
    cas_error = 0;
    if(d == 2) return c_type(c[2]) == C_NUM;
    if(times_in(f, s) != 1 || cas_has_trig(f, s)) return false;
    for(int i = 0; c_type(f) == C_ADD && i < c_n(f); i++) if(!c_free_of(c_arg(f, i), s)) { f = c_arg(f, i); break; }
    for(int i = 0; c_type(f) == C_MUL && i < c_n(f); i++) if(c_free_of(c_arg(f, i), s) && !isfinite(cas_eval(c_arg(f, i), NULL))) return false;
    return true;
}

static void rec(cx const *in, int m, int left);

/* Unknown j is e: into the k equations but skip, and on */
static void put_in(cx const *f, int k, int skip, int j, cx e, int left)
{
    cx g[ME];
    int w = 0;
    bool branch = !trunk;
    cas_mark_t m0 = cas_mark();
    for(int i = 0; i < k; i++) if(i != skip) g[w++] = cas_subst(f[i], sym[j], e);
    xpr[j] = e;
    ord[nord++] = j;
    rec(g, w, left & ~(1 << j));
    nord--;
    xpr[j] = 0;
    if(!branch || cas_error || cas_mem_hit) return;
    cx c[MP * MV];                              /* of all this only the points are kept */
    for(int i = 0; i < points * nv; i++) c[i] = pt[i / nv].c[i % nv];
    cas_keep(m0, c, points * nv);
    for(int i = 0; i < points * nv; i++) pt[i / nv].c[i % nv] = c[i];
}

/* m equations; left: the unknowns still to find, a bit each */
static void rec(cx const *in, int m, int left)
{
    cx f[ME];
    int k = 0;
    if(cas_mem_hit || cas_stopped()) { sure = false; return; }
    if(cas_error) { cas_error = 0; stuck = true; sure = false; return; }
    for(int i = 0; i < m; i++) {
        cx a = cas_top(in[i]);
        if(cas_error || !a) { cas_error = 0; a = in[i]; }
        a = cas_simplify(a);
        if(cas_error || !a) { cas_error = 0; stuck = true; sure = false; return; }
        bool letter = false;
        for(int j = 0; j < nv; j++) if(!c_free_of(a, sym[j])) letter = true;
        if(!letter) {
            double v = cas_eval(a, NULL);
            if(!isfinite(v)) return;            /* a root of a negative number: nothing this way */
            if(fabs(v) > (c_has_float(a) ? 1e-5 : 1e-9)) {
                if(trunk && nord) cas_work("Put it in:", c_rel(R_EQ, a, c_int(0)));
                return;                         /* 0 = 1 */
            }
            continue;
        }
        iv_t r = iv(a, -1, ALL);
        if(r.none || side(r)) {                 /* x^2 + y^2 + 1 is never 0 */
            if(trunk) cas_work("This can't be 0:", a);
            return;
        }
        f[k++] = a;
    }
    if(trunk && nord) for(int i = 0; i < k; i++) cas_work(i ? "" : "Put it in:", c_rel(R_EQ, f[i], c_int(0)));
    if(!left) { finish(); return; }
    if(!k) { many(f, 0, left); return; }

    /* one with a single unknown: solve it */
    for(int i = 0; i < k; i++) {
        int n = 0, j = 0;
        for(int q = 0; q < nv; q++) if(!c_free_of(f[i], sym[q])) { n++; j = q; }
        if(n != 1) continue;
        cx r[MR];
        int nr = solve_one(f[i], sym[j], r, MR);
        if(nr == MR) sure = false;
        if(trunk) cas_roots_lines(c_list(r, nr), sym[j]);
        if(nr > 1) trunk = false;
        for(int q = 0; q < nr; q++) put_in(f, k, i, j, r[q], left);
        return;
    }
    if(k < __builtin_popcount(left)) { many(f, k, left); return; }

    /* rearrange one: a number in front before a letter, then the shortest; the first letter last, so that it is the one found */
    int bi = -1, bj = 0, bc = 1 << 30;
    cx coef = 0, rest = 0;
    for(int i = 0; i < k; i++)
        for(int p = 1; p <= nv; p++) {
            int j = p % nv;
            if(!(left >> j & 1) || c_free_of(f[i], sym[j])) continue;
            cx c[2];
            int d = cas_poly(f[i], sym[j], c, 1);
            cas_error = 0;
            if(d != 1) continue;
            int cost = nodes(c[0]) * 8 + (c_type(c[1]) == C_NUM ? 0 : 2000 + 8 * nodes(c[1])) + p;
            if(cost < bc) { bc = cost; bi = i; bj = j; coef = c[1]; rest = c[0]; }
        }
    if(bi >= 0) {
        cx e = cas_simplify(c_neg(c_div(rest, coef)));
        if(cas_error || !e) { cas_error = 0; e = c_neg(c_div(rest, coef)); }
        if(trunk) cas_work("Rearrange:", c_rel(R_EQ, c_sym(sym[bj]), e));
        put_in(f, k, bi, bj, e, left);
        if(c_type(coef) != C_NUM) {             /* and where what it is divided by is 0 */
            trunk = false;
            if(k == ME) { sure = false; return; }
            f[bi] = coef;
            f[k++] = rest;
            rec(f, k, left);
        }
        return;
    }
    if(pair_off(f, k)) { rec(f, k, left); return; }

    /* one of several branches (a circle: +sqrt, -sqrt) */
    for(int t = 0; t < 2 * k; t++)              /* (first one that leaves nothing out) */
        for(int p = 1; p <= nv; p++) {
            int i = t % k, j = p % nv, w = cas_work_n();
            if(!(left >> j & 1) || c_free_of(f[i], sym[j]) || cas_has_trig(f[i], sym[j])) continue;
            if((t < k) != whole_way(f[i], sym[j])) continue;
            cx l = cas_solve(f[i], sym[j]);
            cas_work_trim(w);
            if(cas_error || !l || !c_n(l)) { cas_error = 0; continue; }
            if(!whole_way(f[i], sym[j])) { sure = false; stuck = true; }
            if(trunk && c_n(l) == 1) cas_work("Rearrange:", c_rel(R_EQ, c_sym(sym[j]), c_arg(l, 0)));
            else trunk = false;
            for(int q = 0; q < c_n(l); q++) if(c_free_of(c_arg(l, q), S_I)) put_in(f, k, i, j, c_arg(l, q), left);
            return;
        }
    stuck = true;
    sure = false;
}

/* All at once, from starts spreading out from 0, until new ones find nothing new */
static void newton(void)
{
    int us[MV], last = 0, flat = 0;
    for(int j = 0; j < nv; j++) us[j] = j;
    for(int st = 0; st < 160 && st < 40 + 2 * last && points < MP && !cas_stopped(); st++) {
        double x[MV];
        int had = points, rank = nv;
        for(int j = 0; j < nv; j++) x[j] = any(0.5 * pow(1.05, st));
        if(!descend(num, ne, us, nv, x, &rank)) continue;
        cx c[MV];
        for(int j = 0; j < nv; j++) c[j] = c_flt(x[j]);
        point(c, x);
        if(points > had) { last = st; if(rank < nv) flat++; }
    }
    if(flat >= 12) inf = true;                  /* a new one from every start, each on a curve of them */
}

/* arcsin, arccos and arctan as k of them: what they give is in the angle unit (cas_trig_radians sees to what
   sin, cos and tan take) */
static cx arcs(cx a, cx k)
{
    int n = c_n(a);
    if(!n) return a;
    cx v[n];
    for(int i = 0; i < n; i++) v[i] = arcs(c_arg(a, i), k);
    if(c_type(a) == C_ADD) return c_sum(v, n);
    if(c_type(a) == C_MUL) return c_prod(v, n);
    if(c_type(a) == C_POW) return c_pow(v[0], v[1]);
    if(c_type(a) != C_FN) return a;
    cx f = c_fn(c_kind(a), v[0]);
    return c_kind(a) >= F_ASIN && c_kind(a) <= F_ATAN ? c_mul(k, f) : f;
}

static bool trig_in(cx a)
{
    if(c_type(a) == C_FN && c_kind(a) <= F_ATAN) return true;
    for(int i = 0; i < c_n(a); i++) if(trig_in(c_arg(a, i))) return true;
    return false;
}

/* the letters in them: x, y, z, then the rest as in the alphabet */
static int letters(cx const *f, int n, int *v, int max)
{
    static int const order[] = { S_X, 24, 25, 23, S_THETA, S_R };
    int k = 0;
    for(int s = -6; s < 26; s++) {
        int l = s < 0 ? order[s + 6] : s;
        bool in = false;
        for(int i = 0; i < k; i++) if(v[i] == l) in = true;
        for(int i = 0; i < n && !in; i++) if(!c_free_of(f[i], l)) { if(k < max) v[k] = l; k++; break; }
    }
    return k;
}
int cas_any_letters(cx const *eqs, int n)
{
    int v[32];
    return letters(eqs, n, v, 32);
}

static int search(cx const *eqs, bool numbers)
{
    for(int i = 0; i < ne; i++) {
        cx f = c_type(eqs[i]) == C_REL ? c_sub(c_arg(eqs[i], 0), c_arg(eqs[i], 1)) : eqs[i];
        num[i] = cas_trig_radians(f);
        if(cas_angle_unit) num[i] = arcs(num[i], c_div(cas_trig_half(), c_sym(S_PI)));
    }
    memset(xpr, 0, sizeof xpr);
    nord = pairs = spent = 0;
    if(!numbers) points = 0;
    for(int k = 0; k < points; k++) for(int j = 0; j < nv; j++) pt[k].c[j] = c_flt(pt[k].d[j]);       /* (found before the memory was full) */
    rnd = 12345;
    stuck = inf = false;
    sure = trunk = true;
    cas_angle_unit = 0;                         /* (from here on they are in radians: sin(pi x/180) in Degree) */
    if(numbers) { stuck = true; sure = false; }
    else rec(num, ne, (1 << nv) - 1);
    cas_error = 0;
    if(cas_stopped()) return ANY_STOPPED;
    if(cas_mem_hit) return ANY_MEMORY;
    if(!inf && stuck) {
        cas_work_trim(before_n);
        cas_work("No exact method: found numerically", 0);
        newton();
        if(cas_stopped()) return ANY_STOPPED;
    }
    return inf ? ANY_INFINITE : points ? ANY_FOUND : sure ? ANY_NONE : ANY_NOTFOUND;
}

/* simult('s solutions s: its own form of each that is here too, and any that is not. True: these are all there are here */
static bool join(cx s)
{
    int n = !c_n(s) ? 0 : c_type(c_arg(s, 0)) == C_LIST ? c_n(s) : 1;
    bool mine[MP] = { false };
    for(int k = 0; k < n; k++) {
        cx one = c_type(c_arg(s, 0)) == C_LIST ? c_arg(s, k) : s, c[MV];
        double d[MV];
        if(c_n(one) != nv) return false;
        for(int j = 0; j < nv; j++) { c[j] = c_arg(c_arg(one, j), 1); d[j] = cas_eval(c[j], NULL); }
        int i = 0;
        for(; i < points; i++) {
            bool same = true;
            for(int j = 0; j < nv; j++) if(!(fabs(pt[i].d[j] - d[j]) <= 1e-6 * (1 + fabs(d[j])))) same = false;
            if(same) break;
        }
        if(i == points) {
            if(points == MP || !(off(d) < 1e-9)) continue;
            memset(&pt[points], 0, sizeof pt[points]);
            memcpy(pt[points++].d, d, nv * sizeof *d);
        }
        bool dec = false;
        for(int j = 0; j < nv; j++) if(c_has_float(c[j])) dec = true;
        if(!dec) memcpy(pt[i].c, c, nv * sizeof *c);
        else if(i == points - 1 && !mine[i] && !pt[i].c[0]) memcpy(pt[i].c, c, nv * sizeof *c);
        mine[i] = true;
    }
    for(int i = 0; i < points; i++) if(!mine[i]) return false;
    return points > 0;
}

int cas_any(cx const *typed, int n, bool numbers, cx *out, bool *all)
{
    cx eqs[MV];
    if(n > MV) return ANY_LETTERS;
    for(int i = 0; i < n; i++) eqs[i] = cas_trig_exact_values(typed[i]);         /* cos 30 in Degree */
    int unit = cas_angle_unit, st = 0, e0 = cas_error;
    cx s = 0;
    before_n = 0;
    cas_work_reset();
    if(!numbers) {                              /* a student's way first: exact, with its lines */
        cas_simult_steps = true;
        s = cas_simult(eqs, n, &st);
        cas_simult_steps = false;
        if(cas_error || !s) { cas_error = e0; s = 0; cas_work_reset(); }
        if(cas_stopped()) return ANY_STOPPED;
        *all = true;
        if(s && cas_simult_sure) { *out = s; return st == 1 ? ANY_INFINITE : st == 2 ? ANY_NONE : ANY_FOUND; }
        if(st) { s = 0; cas_work_reset(); }
        before_n = cas_work_n();
    }
    ne = n;
    nv = letters(eqs, n, sym, MV);
    *out = 0;
    *all = false;
    if(nv > n || nv < 1) return ANY_LETTERS;
    cas_mem_hit = 0;
    int r = search(eqs, numbers);
    cas_angle_unit = unit;
    *all = sure;
    if(r == ANY_MEMORY && s) { cas_error = 0; cas_work_trim(before_n); *out = s; *all = false; return ANY_FOUND; }
    if(s && r != ANY_INFINITE) {
        bool same = join(s);
        r = points ? ANY_FOUND : r;
        if(same) cas_work_trim(before_n);
        else cas_work_drop(0, before_n);
        s = same ? s : 0;
    }
    else cas_work_drop(0, before_n);
    if(r != ANY_FOUND) return r;
    /* those nearest 0, as many as a Result holds; all of them: from left to right */
    for(int pass = 0; pass < 1 + *all; pass++) {
        for(int i = 1; i < points; i++)
            for(int j = i; j > 0; j--) {
                double const *a = pt[j].d, *b = pt[j - 1].d;
                bool sw = !pass && before(a, b);
                for(int q = 0; pass && q < nv; q++) if(fabs(a[q] - b[q]) > 1e-9 * (1 + fabs(a[q]))) { sw = a[q] < b[q]; break; }
                if(!sw) break;
                __typeof__(pt[0]) t = pt[j]; pt[j] = pt[j - 1]; pt[j - 1] = t;
            }
        int max = 56 / (nv + 1) < 12 ? 56 / (nv + 1) : 12;
        if(points > max) *all = false;
        if(!*all && max > 10) max = 10;     /* (endless ones: the first ten) */
        if(points > max) points = max;
    }
    cx sol[MP];
    for(int k = 0; k < points; k++) {
        cx e[MV];
        /* a sine left in an answer would read sin(17pi/180) in Degree: its value */
        for(int j = 0; j < nv; j++) e[j] = c_rel(R_EQ, c_sym(sym[j]), unit && trig_in(pt[k].c[j]) ? c_flt(pt[k].d[j]) : pt[k].c[j]);
        sol[k] = c_list(e, nv);
    }
    if(!s) cas_work("Each one is put back into every equation: it fits", 0);
    *out = points == 1 ? sol[0] : c_list(sol, points);
    return cas_error || cas_mem_hit ? ANY_MEMORY : ANY_FOUND;
}
