/* CG100+ symbolic core, part 5: inequalities (K2). The critical values are
   the exact real roots of the top and the bottom (cas_solve); the sign of
   lhs - rhs is tested between them, and the pieces where the relation holds
   are written A-level style: {x<-2, x>3}, {-2<x<3}, {-2<=x<=3}. A piece whose
   test points disagree (a domain edge cas_solve cannot see) is refused. */
#include "cas.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
#include <string.h>

#define MAXC 24

/* V210WRONG: a part of the line as typed that the tree has lost (cas_gaps) has no value at t */
static bool gap_at(int s, double t)
{
    double sv[S_COUNT];
    if(!cas_gaps_n) return false;
    for(int i = 0; i < S_COUNT; i++) sv[i] = NAN;
    sv[s] = t;
    for(int i = 0; i < cas_gaps_n; i++) if(!isfinite(cas_eval(cas_trig_radians(cas_gaps[i]), sv))) return true;
    return false;
}
/* ... at a critical value: exactly */
static bool gap_on(int s, cx x)
{
    int const nw = cas_work_n(), e0 = cas_error;
    bool const no = cas_gaps_n && cas_undefined_at(c_int(0), s, x);
    cas_work_trim(nw);
    cas_error = e0;
    return no;
}
static double val(cx f, int s, double t)
{
    double sv[S_COUNT];
    for(int i = 0; i < S_COUNT; i++) sv[i] = NAN;
    sv[s] = t;
    return cas_eval(f, sv);
}

/* numerator and denominator: factors with negative whole exponents go down */
static void split(cx a, cx *nu, cx *de)
{
    cx nv[32], dv[32];
    int nn = 0, nd = 0, n = c_type(a) == C_MUL ? c_n(a) : 1;
    for(int i = 0; i < n && i < 32; i++) {
        cx t = c_type(a) == C_MUL ? c_arg(a, i) : a;
        int64_t k;
        if(c_type(t) == C_POW && c_integer(c_arg(t, 1), &k) && k < 0) dv[nd++] = c_powi(c_arg(t, 0), (int)-k);
        else nv[nn++] = t;
    }
    *nu = c_prod(nv, nn);
    *de = c_prod(dv, nd);
}

static bool edge_pass;
static int roots(cx f, int s, cx *out, int n, bool *top, bool is_top)
{
    if(c_free_of(f, s)) return n;
    int e0 = cas_error;
    cx r = cas_solve_turn(f, s);
    if(cas_error || !r) { cas_error = e0; r = cas_solve_numeric(f, s); }     /* CQ1: |x|, mixed equations: by sign changes */
    if(cas_error || !r) { cas_error = e0; return -1; }
    for(int i = 0; i < c_n(r) && n < MAXC; i++) {
        cx v = c_arg(r, i);
        if(!c_free_of(v, S_I) || !isfinite(cas_eval(v, NULL))) continue;
        double x = cas_eval(v, NULL);
        bool dup = false;
        for(int j = 0; j < n; j++) if(fabs(cas_eval(out[j], NULL) - x) < 1e-12 * (1 + fabs(x))) { dup = true; if(!is_top && !edge_pass) top[j] = false; }
        if(!dup) { top[n] = is_top; out[n++] = v; }
    }
    return n;
}

static int edges(cx a, int s, cx *out, int n, bool *top, int *kind_edge);
/* V210WRONG: |u| against its own u or -u. |2x+5| - (2x+5) is 0 for every x from -5/2 on: no change of sign, no root to find, and
   half the line is 0 (|2x+5| > 2x+5 said All Real Numbers, |2x+5| <= 2x+5 No Solution). So where an inside changes its sign is
   looked at first: between two such places every |..| is u or -u, and f without them is 0 or isn't */
#define MAXK 12
typedef struct { cx x[MAXK]; double v[MAXK]; int n; cx f[MAXK + 1]; bool zero[MAXK + 1], any; } flat_t;     /* f 0: no value there */
bool cas_has_abs(cx a, int s)
{
    if(c_free_of(a, s)) return false;
    if(c_type(a) == C_FN && c_kind(a) == F_ABS) return true;
    for(int i = 0; i < c_n(a); i++) if(cas_has_abs(c_arg(a, i), s)) return true;
    return false;
}
static int insides(cx a, int s, cx *out, int n, int max)
{
    if(c_free_of(a, s)) return n;
    if(c_type(a) == C_FN && c_kind(a) == F_ABS) {
        bool dup = false;
        for(int i = 0; i < n; i++) if(!c_cmp(out[i], c_arg(a, 0))) dup = true;
        if(!dup) { if(n == max) return max + 1; out[n++] = c_arg(a, 0); }
    }
    for(int i = 0; i < c_n(a) && n <= max; i++) n = insides(c_arg(a, i), s, out, n, max);
    return n;
}
/* a with each |u| as u or -u, whichever it is from lo to hi; *ok false: that can't be told */
static cx opened(cx a, int s, double lo, double hi, bool *ok)
{
    int n = c_n(a);
    if(c_free_of(a, s) || !n || n > 24) { if(n > 24) *ok = false; return a; }
    if(c_type(a) == C_FN && c_kind(a) == F_ABS) {
        int g = cas_sign_between(cas_trig_radians(c_arg(a, 0)), s, lo, hi);
        if(g == 2) { *ok = false; return a; }
        cx u = opened(c_arg(a, 0), s, lo, hi, ok);
        return g < 0 ? c_neg(u) : u;
    }
    cx v[24];
    for(int i = 0; i < n; i++) v[i] = opened(c_arg(a, i), s, lo, hi, ok);
    switch(c_type(a)) {
    case C_ADD: return c_sum(v, n);
    case C_MUL: return c_prod(v, n);
    case C_POW: return c_pow(v[0], v[1]);
    case C_FN: return c_fn(c_kind(a), v[0]);
    }
    *ok = false;
    return a;
}
/* the places where an inside is 0 (from 0 to turn's end when it is above 0), f between them; false: not to be told, or no |..| */
static bool flat_parts(cx f, int s, double turn, flat_t *o)
{
    cx in[6];
    bool top[MAXC];
    int const e0 = cas_error, nw = cas_work_n(), ni = insides(f, s, in, 0, 6);
    cx const fr = cas_trig_radians(f);
    bool bad = false;
    o->n = 0; o->any = false;
    if(!ni || ni > 6) return false;
    for(int i = 0; i <= ni; i++) {              /* (the last time round: where f stops having values) */
        cx r[MAXC];
        int ke[MAXC], m = i < ni ? roots(in[i], s, r, 0, top, true) : edges(f, s, r, 0, top, ke);
        cas_work_trim(nw);
        if(m < 0) return false;
        for(int k = 0; k < m; k++) {
            double v = cas_eval(r[k], NULL);
            int j = 0;
            if(turn > 0 && (v < 1e-9 || v > turn - 1e-9)) continue;
            while(j < o->n && o->v[j] < v - 1e-9 * (1 + fabs(v))) j++;
            if(j < o->n && o->v[j] < v + 1e-9 * (1 + fabs(v))) continue;
            if(o->n == MAXK) return false;
            for(int q = o->n++; q > j; q--) { o->x[q] = o->x[q - 1]; o->v[q] = o->v[q - 1]; }
            o->x[j] = r[k]; o->v[j] = v;
        }
    }
    for(int k = 0; k <= o->n; k++) {
        double lo = k ? o->v[k - 1] : turn > 0 ? 0 : (o->n ? o->v[0] : 0) - 50, hi = k < o->n ? o->v[k] : turn > 0 ? turn : (o->n ? o->v[o->n - 1] : 0) + 50;
        bool ok = true, none = true;
        for(int i = 1; i < 8 && none; i++) none = cas_sign_at(fr, s, lo + (hi - lo) * i / 8) == 2;
        o->f[k] = none ? 0 : opened(f, s, lo, hi, &ok);
        o->zero[k] = false;
        if(none) continue;
        if(!ok || cas_error) { cas_error = e0; bad = true; continue; }
        cx z = cas_simplify(cas_expand(o->f[k]));
        if(cas_error || !z) { cas_error = e0; continue; }
        o->zero[k] = c_is(z, 0);
        if(o->zero[k]) o->any = true;
    }
    return !bad;
}
/* its critical values, in order: the ends of the pieces that are 0 (edge 2), and in the others the roots */
static int flat_crit(flat_t const *o, int s, double turn, cx *crit, bool *top, int *edge)
{
    int n = 0;
    for(int k = 0; k <= o->n; k++) {
        double lo = k ? o->v[k - 1] : turn > 0 ? 0 : -INFINITY, hi = k < o->n ? o->v[k] : turn > 0 ? turn : INFINITY;
        if(!o->zero[k] && o->f[k]) {
            cx r[MAXC], nu, de;
            bool rt[MAXC];
            split(cas_together(o->f[k]), &nu, &de);
            int m = roots(nu, s, r, 0, rt, true);
            if(m >= 0) m = roots(de, s, r, m, rt, false);
            if(m < 0) return -1;
            for(int i = 1; i < m; i++) for(int j = i; j > 0 && cas_eval(r[j], NULL) < cas_eval(r[j - 1], NULL); j--) {
                cx t = r[j]; r[j] = r[j - 1]; r[j - 1] = t;
                bool b = rt[j]; rt[j] = rt[j - 1]; rt[j - 1] = b;
            }
            for(int i = 0; i < m; i++) {
                double v = cas_eval(r[i], NULL), e = 1e-9 * (1 + fabs(v));
                if(v < lo - e || v > hi + e) continue;
                if(n && fabs(cas_eval(crit[n - 1], NULL) - v) < e) { if(!rt[i] && !edge[n - 1]) top[n - 1] = false; continue; }
                if(n == MAXC) return -1;
                crit[n] = r[i]; top[n] = rt[i]; edge[n++] = 0;
            }
        }
        if(k < o->n && o->zero[k] != o->zero[k + 1]) {
            if(n && fabs(cas_eval(crit[n - 1], NULL) - hi) < 1e-9 * (1 + fabs(hi))) n--;
            if(n == MAXC) return -1;
            crit[n] = o->x[k]; top[n] = true; edge[n++] = 2;
        }
    }
    return n;
}

static bool holds(int kind, double v)
{
    if(v != v) return false;
    if(!isfinite(v)) v = v > 0 ? 1 : -1;        /* CQ1: e^1000 is still positive */
    switch(kind) {
    case R_LT: return v < 0;
    case R_GT: return v > 0;
    case R_LE: return v <= 0;
    case R_GE: return v >= 0;
    case R_NE: return v != 0;
    case R_EQ: return v == 0;
    }
    return false;
}

/* domain edges: where the inside of a root (non-whole power) or ln is 0 */
static int edges(cx a, int s, cx *out, int n, bool *top, int *kind_edge)
{
    if(c_free_of(a, s)) return n;
    cx inside = 0;
    int64_t p, q;
    if(c_type(a) == C_POW && c_rational(c_arg(a, 1), &p, &q) && q != 1) inside = c_arg(a, 0);
    if(c_type(a) == C_FN && c_kind(a) == F_LN) inside = c_arg(a, 0);
    /* EDXFIX9: |1/x|>2: a bottom inside the modulus is 0 there, so that x is never in */
    if(!inside && c_type(a) == C_POW && c_rational(c_arg(a, 1), &p, &q) && p < 0) {
        edge_pass = false;
        n = roots(c_arg(a, 0), s, out, n, top, false);
        edge_pass = true;
    }
    if(inside) {
        int before = n;
        n = roots(inside, s, out, n, top, false);
        if(n < 0) return -1;
        for(int i = before; i < n; i++) kind_edge[i] = 1;
    }
    for(int i = 0; i < c_n(a) && n >= 0; i++) n = edges(c_arg(a, i), s, out, n, top, kind_edge);
    return n;
}

/* CQ1: where a tan jumps (its cos is 0): critical values that are never included */
static int tan_jumps(cx a, int s, cx *out, int n, bool *top)
{
    if(n < 0 || c_free_of(a, s)) return n;
    if(c_type(a) == C_FN && c_kind(a) == F_TAN) n = roots(c_fn(F_COS, c_arg(a, 0)), s, out, n, top, false);
    for(int i = 0; i < c_n(a) && n >= 0; i++) n = tan_jumps(c_arg(a, i), s, out, n, top);
    return n;
}

/* NOV4FIX2: the period of f in s when every sin/cos/tan of s has a bracket ks + c with π in k (a model:
   sin(2π(t+101.75)/365) repeats every 365), else 0 (the one-turn rule below) */
static bool trig_ks(cx a, int s, double *k, cx *kc)
{
    if(c_type(a) == C_FN && (c_kind(a) == F_SIN || c_kind(a) == F_COS || c_kind(a) == F_TAN) && !c_free_of(c_arg(a, 0), s)) {
        cx d = cas_simplify(cas_diff(c_arg(a, 0), s));
        if(cas_error || !d || !c_free_of(d, s) || c_free_of(d, S_PI)) return false;
        double v = fabs(cas_eval(d, NULL));
        if(!(v > 0) || !isfinite(v)) return false;
        if(*k > 0 && fabs(*k - v) > 1e-12 * v) return false;
        *k = v;
        *kc = d;
        return true;
    }
    for(int i = 0; i < c_n(a); i++) if(!trig_ks(c_arg(a, i), s, k, kc)) return false;
    return true;
}

char cas_ineq_note[48];

/* NOV4FIX2: numbers typed with a decimal point shown that way again (387/100 -> 3.87) in a Working line */
static cx dec_typed(cx a)
{
    int64_t p, q;
    if(c_rational(a, &p, &q)) {
        int64_t t = q;
        while(t % 10 == 0) t /= 10;
        while(t % 2 == 0) t /= 2;
        while(t % 5 == 0) t /= 5;
        return q > 1 && t == 1 ? c_flt((double)p / (double)q) : a;
    }
    int n = c_n(a);
    if(!n || n > 16) return a;
    cx v[16];
    for(int i = 0; i < n; i++) v[i] = dec_typed(c_arg(a, i));
    switch(c_type(a)) {
    case C_ADD: return c_sum(v, n);
    case C_MUL: return c_raw(C_MUL, v, n);
    case C_POW: return c_raw(C_POW, v, n);
    case C_FN: return c_fn_raw(c_kind(a), v[0]);
    case C_REL: return n == 2 ? c_rel(c_kind(a), v[0], v[1]) : a;
    }
    return a;
}

/* NOV4FIX2: 4-|2x-6|>2: one |u| with s in it, the same size c at every critical value: "|2x-6| = 2: x = 2 or x = 4" */
static cx abs_node(cx a, int s, int *count)
{
    cx found = 0;
    if(c_type(a) == C_FN && c_kind(a) == F_ABS && !c_free_of(a, s)) { (*count)++; found = a; }
    for(int i = 0; i < c_n(a); i++) { cx t = abs_node(c_arg(a, i), s, count); if(t && !found) found = t; }
    return found;
}
static void abs_line(cx f, int s, cx const *crit, bool const *top, int n)
{
    int count = 0, k = 0;
    cx A = abs_node(f, s, &count), r[3], c = 0;
    if(!A || count != 1) return;
    for(int i = 0; i < n; i++) if(top[i]) { r[k < 2 ? k : 2] = crit[i]; k++; }
    if(k < 1 || k > 2) return;                      /* (four values with roots in them filled the store: "No Solution") */
    cas_mark_t mark = cas_mark();
    for(int i = 0; i < k; i++) {
        cx v = cas_simplify(cas_subst(A, s, r[i]));
        bool bad = cas_error || !v || (c && fabs(cas_eval(c, NULL) - cas_eval(v, NULL)) > 1e-9 * (1 + fabs(cas_eval(v, NULL))));
        if(bad) { cas_error = 0; cas_keep(mark, NULL, 0); return; }
        c = v;
    }
    if(k == 2) cas_work_text("", "\x06" "0 = \x06" "1: \x06" "2 = \x06" "3 or \x06" "2 = \x06" "4", (cx[]){ A, c, c_sym(s), r[0], r[1] }, 5);
    else if(k == 1) cas_work_text("", "\x06" "0 = \x06" "1: \x06" "2 = \x06" "3", (cx[]){ A, c, c_sym(s), r[0] }, 4);
}

/* V210WRONG: where periodic() has to stop, and what f is there: 0, or as f itself says (a pole, an end of where it has values) */
typedef struct { double x[MAXC + 2]; bool zero[MAXC + 2]; int n; } stops_t;
static void stop_at(stops_t *o, double x, bool zero, double hi)
{
    if(o->n && fabs(o->x[o->n - 1] - x) < 1e-6 * hi) {      /* (both ends of where 1+cos x rounds to 0: the pole is in their middle) */
        double *was = &o->x[o->n - 1];
        if(!zero && !o->zero[o->n - 1] && *was) *was = x > hi * (1 - 1e-12) ? x : (*was + x) / 2;
        o->zero[o->n - 1] |= zero;
        return;
    }
    if(o->n > MAXC) return;
    o->x[o->n] = x; o->zero[o->n++] = zero;
}
/* f is finite and of two signs at l and r: where between them it changes, through 0 or over a pole */
static void stop_cross(stops_t *o, cx f, int s, double l, double r, double hi)
{
    double const fl = val(f, s, l), fr = val(f, s, r);
    double a = l, b = r, fa = fl, fb = fr;
    for(int k = 0; k < 80; k++) {
        double m = (a + b) / 2, fm = val(f, s, m);
        if(m <= a || m >= b) break;
        if((fm < 0) == (fl < 0)) a = m, fa = fm; else b = m, fb = fm;
    }
    stop_at(o, (a + b) / 2, fabs(fa) <= fabs(fl) && fabs(fb) <= fabs(fr), hi);
}
/* its roots, poles and ends in 0..hi, in order. A root where it only touches 0 has no change of sign: 3+2sin(pi x/6)>=5 is x=3 */
static bool stops(cx f, int s, double hi, stops_t *o)
{
    enum { STEPS = 4000 };
    double const h = hi / STEPS;
    double z = NAN, a = 0, fz = NAN, fa = val(f, s, 0);
    o->n = 0;
    if(!cas_sign_at(f, s, 0)) stop_at(o, 0, true, hi);
    for(int i = 1; i <= STEPS && o->n <= MAXC; i++) {
        double b = i == STEPS ? hi : h * i, fb = val(f, s, b);
        if(isfinite(fz) && isfinite(fa) && isfinite(fb) && (fz < 0) == (fa < 0) && (fa < 0) == (fb < 0) && fabs(fa) <= fabs(fz) && fabs(fa) <= fabs(fb)) {
            double l = z, r = b, lo, up;            /* nearest to 0 here: does it get there? */
            for(int k = 0; k < 60; k++) {
                double p = l + (r - l) * 0.382, q = l + (r - l) * 0.618;
                if(fabs(val(f, s, p)) < fabs(val(f, s, q))) r = q; else l = p;
            }
            double m = (l + r) / 2, fm = val(f, s, m);
            int g = cas_sign_at(f, s, m);
            if(g && g != 2 && (fm < 0) != (fa < 0)) { stop_cross(o, f, s, z, m, hi); stop_cross(o, f, s, m, b, hi); }
            else if(!g && cas_sure_root(f, s, &m, &lo, &up)) stop_at(o, m, true, hi);
        }
        else if(isfinite(fz) && isfinite(fa) && isfinite(fb) && (fz < 0) == (fa < 0) && (fa < 0) == (fb < 0) && fabs(fa) >= fabs(fz) && fabs(fa) >= fabs(fb)) {
            double l = z, r = b;                    /* furthest from 0: or a pole, 1/sin^2? */
            for(int k = 0; k < 60 && isfinite(fa); k++) {
                double p = l + (r - l) * 0.382, q = l + (r - l) * 0.618;
                if(fabs(val(f, s, p)) > fabs(val(f, s, q))) r = q; else l = p;
            }
            double m = (l + r) / 2, fm = val(f, s, m);
            if(!isfinite(fm) || fabs(fm) > 1e6 * (1 + fabs(fz))) stop_at(o, fabs(fa) > 1e12 ? a : m, false, hi);
        }
        if(isfinite(fa) != isfinite(fb)) {          /* it begins or ends to have values */
            double l = a, r = b;
            for(int k = 0; k < 80; k++) {
                double m = (l + r) / 2;
                if(isfinite(val(f, s, m)) == isfinite(fa)) l = m; else r = m;
            }
            double const e = isfinite(fa) ? l : r;      /* the last place with a value: 0 there, as sqrt(sin x)? */
            stop_at(o, e, !cas_sign_at(f, s, e) && fabs(val(f, s, e)) <= fabs(isfinite(fa) ? fa : fb), hi);
        }
        else if(isfinite(fa) && fa && fb && (fa < 0) != (fb < 0)) stop_cross(o, f, s, a, b, hi);
        else if(!fb && i < STEPS) stop_at(o, b, true, hi);
        z = a; fz = fa; a = b; fa = fb;
    }
    if(!cas_sign_at(f, s, hi)) stop_at(o, hi, true, hi);
    return o->n <= MAXC;
}

static cx periodic(cx rel, cx f, int s, int kind, cx per, bool *all)
{
    double P = cas_eval(per, NULL), hi = 2 * P;
    if(!(P > 0) || !isfinite(P)) return 0;
    stops_t st;
    if(!stops(f, s, hi, &st)) { cas_error = CAS_MATH; return 0; }       /* (more than fit: not the first few as if they were all) */
    /* and where a part that cancelled as it was read has none: sin^2/sin at 0, 1, 2 */
    bool hole[MAXC + 2] = { false };
    for(int g = 0; g < cas_gaps_n; g++) {
        stops_t sg;
        cx const q = cas_trig_radians(cas_gaps[g]);
        if(!stops(q, s, hi, &sg)) { cas_error = CAS_MATH; return 0; }
        for(int i = 0; i < sg.n; i++) {
            double const d = 1e-6 * hi, w = val(q, s, sg.x[i]);
            if(isfinite(w) && fabs(w) < 1e6 && isfinite(val(q, s, sg.x[i] - d)) && isfinite(val(q, s, sg.x[i] + d))) continue;     /* (only 0 there: ln 1) */
            int j = 0;
            while(j < st.n && st.x[j] < sg.x[i] - 1e-6 * hi) j++;
            if(j == st.n || st.x[j] > sg.x[i] + 1e-6 * hi) {
                if(st.n > MAXC) { cas_error = CAS_MATH; return 0; }
                for(int k = st.n++; k > j; k--) { st.x[k] = st.x[k - 1]; st.zero[k] = st.zero[k - 1]; hole[k] = hole[k - 1]; }
                st.x[j] = sg.x[i]; st.zero[j] = false;
            }
            hole[j] = true;
        }
    }
    if(st.n && hole[0] && st.x[0] < 1e-9 * hi && st.x[st.n - 1] > hi * (1 - 1e-9)) hole[st.n - 1] = true;       /* (it repeats) */
    /* c[0] = 0 and c[n + 1] = hi, the stops between them */
    cx c[MAXC + 4], shown[MAXC + 4], roots[MAXC + 2];
    double x[MAXC + 4];
    bool at[MAXC + 4], in[MAXC + 4];
    int n = 0, nr = 0;
    bool const eq = kind == R_LE || kind == R_GE;
    x[0] = 0; c[0] = shown[0] = c_int(0); at[0] = isfinite(val(f, s, 0)) && holds(kind, val(f, s, 0));
    for(int i = 0; i < st.n; i++) {
        double const v = st.x[i];
        if(st.zero[i] && !hole[i]) roots[nr++] = c_flt(v);
        if(v < 1e-9 * hi) { at[0] = hole[i] ? false : st.zero[i] ? eq : at[0]; continue; }
        if(v > hi * (1 - 1e-9)) continue;
        x[++n] = v;
        c[n] = c_flt(v);
        shown[n] = c_flt(c_sf(v, 5));               /* the answer's ends to 5 s.f.: a whole piece fits a row */
        at[n] = hole[i] ? false : st.zero[i] ? eq : isfinite(val(f, s, v)) && fabs(val(f, s, v)) < 1e12 && holds(kind, val(f, s, v));
    }
    x[n + 1] = hi; c[n + 1] = shown[n + 1] = cas_simplify(c_mul(c_int(2), per)); at[n + 1] = at[0];        /* (it repeats) */
    cas_work("Equation:", dec_typed(c_rel(R_EQ, c_arg(rel, 0), c_arg(rel, 1))));
    cas_work("Repeats every", per);
    if(nr) cas_work(nr == 1 ? "Root:" : "Roots:", c_list(roots, nr));
    for(int k = 0; k <= n; k++) {                   /* piece k: x[k] to x[k + 1] */
        int g = cas_sign_between(f, s, x[k], x[k + 1]);
        double const m = val(f, s, (x[k] + x[k + 1]) / 2);
        if(g == 2 && isfinite(m)) { cas_error = CAS_MATH; return 0; }   /* two signs: a stop was missed, so nothing is sure */
        in[k] = g != 2 && holds(kind, g) && !gap_at(s, (x[k] + x[k + 1]) / 2);
        bool const l = !k && at[0] == in[k], r = k == n && at[n + 1] == in[k];
        cas_work(in[k] ? "Holds:" : "Fails:", c_rel(r ? R_LE : R_LT, c_rel(l ? R_LE : R_LT, c[k], c_sym(s)), c[k + 1]));
    }
    cx out[2 * MAXC + 4], len[2] = { 0, 0 };
    int no = 0;
    for(int k = 0; k <= n; k++) {
        if(!in[k]) {                                /* a point by itself */
            if(!k && at[0]) out[no++] = c_rel(R_EQ, c_sym(s), shown[0]);
            if(at[k + 1] && !(k < n && in[k + 1])) out[no++] = c_rel(R_EQ, c_sym(s), shown[k + 1]);
            continue;
        }
        int j = k;
        while(j < n && at[j + 1] && in[j + 1]) j++;
        out[no++] = c_rel(at[j + 1] ? R_LE : R_LT, c_rel(at[k] ? R_LE : R_LT, shown[k], c_sym(s)), shown[j + 1]);
        if(k && j < n && !len[0]) { len[0] = c[j + 1]; len[1] = c[k]; }
        k = j;
    }
    if(len[0]) {
        double d = cas_eval(len[0], NULL) - cas_eval(len[1], NULL);
        char t[24];
        cx lc = c_flt(d);
        cas_work_text("", "Lasts \x06" "0 - \x06" "1 = \x06" "2", (cx[]){ len[0], len[1], lc }, 3);
        snprintf(t, sizeof t, "%.10g", d);
        snprintf(cas_ineq_note, sizeof cas_ineq_note, "Each lasts %s", t);
    }
    *all = false;
    return c_list(out, no);
}

/* "k is a positive constant. Solve k-|2x-3k|>x-k" (9MA0/02 Oct21 Q11b): when x and k in the same ratio make both sides
   grow alike (f(kx, k) = k^d f(x, 1) for k>0), the answer is k times the one for k=1. scale: that k, for cas_solve_ineq */
static cx scale;
static cx abs_as(cx a, cx node, cx to)         /* a with |u| as u or -u */
{
    if(!c_cmp(a, node)) return to;
    cx v[24];
    int n = c_n(a);
    if(!n || n > 24) return a;
    for(int i = 0; i < n; i++) v[i] = abs_as(c_arg(a, i), node, to);
    switch(c_type(a)) {
    case C_ADD: return c_sum(v, n);
    case C_MUL: { cx r = v[0]; for(int i = 1; i < n; i++) r = c_mul(r, v[i]); return r; }
    case C_POW: return c_pow(v[0], v[1]);
    case C_FN: return c_fn(c_kind(a), v[0]);
    case C_REL: return c_rel(c_kind(a), v[0], v[1]);
    }
    return a;
}
static double at2(cx f, int s, int k, cx x, cx kv) { return cas_eval(cas_subst(cas_subst(f, s, x), k, kv), NULL); }
static bool same_shape(cx f, int s, int k)
{
    static int8_t const top[] = { -23, -9, -5, -2, -1, 1, 2, 4, 7, 11, 17, 41 };
    double d = NAN;
    int seen = 0;
    for(int i = 0; i < (int)sizeof top; i++) {
        cx x = c_rat(top[i], 3);
        double one = at2(f, s, k, x, c_int(1));
        for(int j = 2; j < 5; j++) {
            double v = at2(f, s, k, cas_simplify(c_mul(x, c_int(j))), c_int(j));
            if(!isfinite(one) || !isfinite(v)) return false;
            if(fabs(one) < 1e-9) { if(fabs(v) > 1e-9) return false; continue; }
            double e = log(v / one) / log(j);          /* (another sign: not a number) */
            if(!isfinite(e) || (isfinite(d) && fabs(e - d) > 1e-9)) return false;
            d = e;
            seen++;
        }
    }
    return seen > 12;
}
cx cas_solve_scaled(cx rel, int s, bool *all)
{
    int k = -1, count = 0, e0 = cas_error;
    cx f = c_sub(c_arg(rel, 0), c_arg(rel, 1)), root[2] = { 0, 0 }, K;
    for(int q = 0; q < S_PI; q++) if(q != s && !c_free_of(f, q)) { if(k >= 0) return 0; k = q; }
    if(k < 0 || k > 25 || cas_has_trig(f, s) || cas_has_trig(f, k) || !same_shape(f, s, k)) { cas_error = e0; return 0; }
    K = c_sym(k);
    int nw = cas_work_n(), n = 0;
    cas_work_text("", "\x06" "0 is a positive constant", &K, 1);
    cx A = abs_node(rel, s, &count), u = A ? c_arg(A, 0) : 0;
    if(count == 1) for(int g = 0; g < 2; g++) {     /* each side of the V */
        cx e = abs_as(c_rel(R_EQ, c_arg(rel, 0), c_arg(rel, 1)), A, g ? c_neg(u) : u), h = c_sub(c_arg(e, 0), c_arg(e, 1)), m = cas_simplify(cas_diff(h, s));
        if(cas_error || !c_free_of(m, s) || !c_free_of(cas_simplify(cas_diff(u, s)), s)) { n = -1; break; }
        if(c_is(m, 0)) { if(c_is(cas_simplify(h), 0)) { n = -1; break; } continue; }
        cx r = cas_simplify(c_neg(c_div(cas_subst(h, s, c_int(0)), m)));
        double uv = at2(cas_subst(u, s, r), s, k, c_int(0), c_int(1));
        bool fits = g ? uv < -1e-9 : uv > -1e-9;
        cas_work_text("", fits ? g ? "\x06" "0 < 0: \x06" "1, \x06" "2 = \x06" "3" : "\x06" "0 \x12 0: \x06" "1, \x06" "2 = \x06" "3" : "\x06" "0: \x06" "1, \x06" "2 = \x06" "3, not in this part",
            (cx[]){ fits || !g ? u : c_neg(u), e, c_sym(s), r }, 4);
        if(fits) root[n++] = r;
    }
    if(c_kind(rel) == R_EQ) {
        if(count != 1 || n < 0 || cas_error) { cas_error = e0; cas_work_trim(nw); return 0; }
        if(n == 2 && cas_eval(cas_subst(root[0], k, c_int(1)), NULL) > cas_eval(cas_subst(root[1], k, c_int(1)), NULL)) { cx t = root[0]; root[0] = root[1]; root[1] = t; }
        return c_list(root, n);
    }
    if(n < 0) cas_work_trim(nw + 1);
    scale = K;
    cx r = cas_error ? 0 : cas_solve_ineq(cas_subst(rel, k, c_int(1)), s, all);
    scale = 0;
    if(!r || cas_error) { cas_error = e0; cas_work_trim(nw); return 0; }
    return r;
}

static int flat_only;                       /* (cas_solve_flat) */
/* the lines of an equation with several |..|: where the insides are 0, and in each part between the equation without them and its roots */
static void flat_lines(flat_t const *o, int s, cx const *crit, bool const *top, int n)
{
    int const e0 = cas_error;
    cas_work("The insides are 0 at:", c_list(o->x, o->n));
    for(int k = 0; k <= o->n; k++) {
        if(!o->f[k]) continue;
        cx X = c_sym(s), z = cas_simplify(cas_expand(o->f[k]));
        if(cas_error || !z) break;
        if(o->n) {
            cx part = !k ? c_rel(R_LE, X, o->x[0]) : k == o->n ? c_rel(R_GE, X, o->x[k - 1]) : c_rel(R_LE, c_rel(R_LE, o->x[k - 1], X), o->x[k]);
            cas_work_text("", "For \x06" "0: \x06" "1", (cx[]){ part, c_rel(c_free_of(z, s) && !c_is(z, 0) ? R_NE : R_EQ, z, c_int(0)) }, 2);       /* (never "-1=0") */
        }
        int m = 0;
        for(int i = 0; i < n; i++) {
            double v = cas_eval(crit[i], NULL), e = 1e-9 * (1 + fabs(v));
            if(!top[i] || (k && v < o->v[k - 1] - e) || (k < o->n && v > o->v[k] + e)) continue;
            cas_work("", c_rel(R_EQ, X, crit[i]));
            m++;
        }
        if(!m) cas_work("No root in this part", 0);
    }
    cas_error = e0;
}

cx cas_solve_flat(cx eq, int s, bool *all, bool pieces)
{
    if(c_type(eq) != C_REL) eq = c_rel(R_EQ, eq, c_int(0));
    if(c_kind(eq) != R_EQ || !cas_has_abs(eq, s)) return 0;
    int const e0 = cas_error, nw = cas_work_n();
    flat_only = pieces ? 2 : 1;
    cx r = cas_solve_ineq(eq, s, all);
    flat_only = 0;
    if(!r || cas_error) { cas_error = e0; cas_work_trim(nw); return 0; }
    return r;
}

cx cas_solve_ineq(cx rel, int s, bool *all)
{
    cas_ineq_note[0] = 0;
    int kind = c_kind(rel);
    cx f = c_sub(c_arg(rel, 0), c_arg(rel, 1)), nu, de;
    split(cas_together(f), &nu, &de);
    cx crit[MAXC];
    bool top[MAXC];
    int edge[MAXC] = { 0 };
    /* CQ1: the unknown inside sin/cos/tan: one turn from 0, as solve( does for the equation */
    bool turn = cas_has_trig(f, s);
    for(int q = 0; q < S_PI; q++) if(q != s && !c_free_of(f, q)) turn = false;
    if(turn) {
        double k = 0;
        cx kc = 0;
        int e0 = cas_error;
        if(trig_ks(f, s, &k, &kc) && kc && !cas_error) {
            cx per = cas_simplify(c_div(c_mul(c_int(2), cas_trig_half()), cas_eval(kc, NULL) > 0 ? kc : c_neg(kc)));
            if(per && !cas_error) return periodic(rel, f, s, kind, per, all);
        }
        cas_error = e0;
    }
    int e1 = cas_error;
    cx nz = cas_drop_never0(nu, s);                /* UX3: e^x(x-1): only x-1 gives critical values */
    if(cas_error || !nz) { cas_error = e1; nz = nu; }
    flat_t *flat = cas_has_abs(f, s) ? malloc(sizeof *flat) : NULL;       /* (too big for the stack) */
    if(flat && (!flat_parts(f, s, turn ? cas_eval(c_mul(c_int(2), cas_trig_half()), NULL) : 0, flat) || (flat_only == 1 && !flat->any))) { free(flat); flat = NULL; }
    if(flat_only && !flat) return 0;
    int n = -1;
    /* (each piece's own roots: |2x|-x as a whole only touches 0, and is no polynomial) */
    bool said = false;
    if(flat) n = flat_crit(flat, s, turn ? cas_eval(c_mul(c_int(2), cas_trig_half()), NULL) : 0, crit, top, edge);
    if(n >= 0 && flat && flat_only == 2 && !flat->any && !turn) { flat_lines(flat, s, crit, top, n); said = true; }
    if(n < 0 && !flat_only && !(flat && flat->any)) {
        free(flat); flat = NULL;
        memset(edge, 0, sizeof edge);
        n = roots(nz, s, crit, 0, top, true);
        if(n >= 0) n = roots(de, s, crit, n, top, false);
    }
    edge_pass = true;
    if(n >= 0) n = edges(f, s, crit, n, top, edge);
    for(int i = 0; i < cas_gaps_n && n >= 0; i++) n = edges(cas_gaps[i], s, crit, n, top, edge);
    if(n >= 0 && turn) {
        n = tan_jumps(f, s, crit, n, top);
        cx end[2] = { c_int(0), c_mul(c_int(2), cas_trig_half()) };
        for(int e = 0; e < 2 && n >= 0 && n < MAXC; e++) {
            double x = cas_eval(end[e], NULL);
            bool dup = false;
            for(int j = 0; j < n; j++) if(fabs(cas_eval(crit[j], NULL) - x) < 1e-9) dup = true;
            if(!dup) { crit[n] = end[e]; top[n] = false; edge[n] = 1; n++; }
        }
        f = cas_trig_radians(f);                 /* values: the functions take radians */
    }
    edge_pass = false;
    bool zero_in[MAXC + 1] = { false };         /* f is 0 all the way between two critical values */
    if(n < 0) { free(flat); return 0; }
    double x[MAXC];
    for(int i = 0; i < n; i++) x[i] = cas_eval(crit[i], NULL);
    for(int i = 1; i < n; i++) {                   /* sort */
        cx c = crit[i]; double v = x[i]; bool t = top[i]; int j = i, ed = edge[i];
        while(j > 0 && x[j - 1] > v) { crit[j] = crit[j - 1]; x[j] = x[j - 1]; top[j] = top[j - 1]; edge[j] = edge[j - 1]; j--; }
        crit[j] = c; x[j] = v; top[j] = t; edge[j] = ed;
    }
    for(int k = 0; flat && k <= n; k++) {
        double m = !n ? 0 : k == 0 ? x[0] - 1 : k == n ? x[n - 1] + 1 : (x[k - 1] + x[k]) / 2;
        int j = 0;
        while(j < flat->n && flat->v[j] < m) j++;
        zero_in[k] = flat->zero[j];
    }
    free(flat);
    /* interval k = (x[k-1], x[k]), k = 0..n (open ends at infinity) */
    bool in[MAXC + 1], at[MAXC], outside[MAXC + 1];
    for(int k = 0; k <= n; k++) {
        outside[k] = false;
        double lo = k ? x[k - 1] : (n ? x[0] - 1000 : -1000), hi = k < n ? x[k] : (n ? x[n - 1] + 1000 : 1000);
        static double const fr[] = { 0.5, 0.0001, 0.9999, 0.25, 0.75, 0.01, 0.99 };
        int yes = 0, no = 0, undef = 0, zero = 0, lost = 0;
        for(int i = 0; i < 7 && !zero_in[k]; i++) {
            double t = (k == 0 && n) ? hi - (hi - lo) * fr[i] * fr[i] : lo + (hi - lo) * (k == n && n ? fr[i] * fr[i] : fr[i]);
            double v = gap_at(s, t) ? NAN : val(f, s, t);
            if(v == 0) { zero++; continue; }      /* UX3: no root inside the piece: e^-1000 underflowed */
            if(v != v) { undef++; continue; }     /* UX3: not real there, or inf - inf (e^1000 overflowed) */
            if(kind == R_EQ) { no++; continue; }
            if(isfinite(v) && !cas_sign_at(f, s, t)) { lost++; continue; }       /* V210WRONG: rounding's sign, not f's */
            if(holds(kind, v)) yes++; else no++;
        }
        if(!yes && !no && lost) { cas_error = CAS_MATH; return 0; }
        if(!yes && !no) { if(!undef && holds(kind, 0)) yes++; else no++; }
        outside[k] = undef && undef == 7 - zero;                   /* UX3: not in the domain (x<0 for ln x): left out of the table */
        if(turn && (k == 0 || k == n)) { in[k] = false; continue; }     /* outside the turn */
        if(yes && no) { cas_error = CAS_MATH; return 0; }
        in[k] = yes > 0;
    }
    if(turn) cas_work("One turn:", c_rel(R_LE, c_rel(R_LE, c_int(0), c_sym(s)), c_mul(c_int(2), cas_trig_half())));
    if(scale) for(int i = 0; i < n; i++) crit[i] = cas_simplify(c_mul(scale, crit[i]));
    if(!said) cas_work("Critical values:", c_list(crit, n));
    if(!turn && !scale && !said) abs_line(f, s, crit, top, n);       /* NOV4FIX2 */
    for(int k = 0; k <= n; k++) {
        if(turn && (k == 0 || k == n)) continue;
        if(outside[k] || said) continue;
        cx piece = (k == 0 && n) ? c_rel(R_LT, c_sym(s), crit[0]) : (k == n && n) ? c_rel(R_GT, c_sym(s), crit[n - 1])
                 : n ? c_rel(R_LT, c_rel(R_LT, crit[k - 1], c_sym(s)), crit[k]) : c_sym(s);
        cas_work(in[k] ? "Holds:" : "Fails:", piece);
    }
    for(int i = 0; i < n; i++) {
        at[i] = top[i] && (kind == R_LE || kind == R_GE || kind == R_EQ);
        if(edge[i] && !top[i]) at[i] = isfinite(val(f, s, x[i])) && holds(kind, val(f, s, x[i]));    /* a domain edge: as it is there */
    }
    if(kind == R_NE) for(int i = 0; i < n; i++) at[i] = false;
    if(cas_gaps_n) for(int i = 0; i < n; i++) if(at[i] && gap_on(s, crit[i])) at[i] = false;
    /* (1/x <= 1/x: every x that has a value, said as it is without the 0) */
    bool every = cas_gaps_n > 0;
    for(int k = 0; k <= n && every; k++) every = in[k] && (k == n || at[k] || gap_on(s, crit[k]));
    if(every) { *all = true; return c_list(crit, 0); }
    /* pieces: runs of intervals joined through included critical values */
    cx out[MAXC + 1];
    int no = 0;
    *all = false;
    for(int k = 0; k <= n; ) {
        if(!in[k]) {
            if(k < n && at[k] && !(k + 1 <= n && in[k + 1])) {   /* an isolated point: x = c */
                out[no++] = c_rel(R_EQ, c_sym(s), crit[k]);
            }
            k++;
            continue;
        }
        int j = k;
        while(j < n && at[j] && in[j + 1]) j++;
        /* run from interval k to interval j */
        bool left_inf = k == 0, right_inf = j == n;
        if(left_inf && right_inf) { *all = true; return c_list(out, 0); }
        bool lc = !left_inf && at[k - 1], rc = !right_inf && at[j];
        if(left_inf) out[no++] = c_rel(rc ? R_LE : R_LT, c_sym(s), crit[j]);
        else if(right_inf) out[no++] = c_rel(lc ? R_GE : R_GT, c_sym(s), crit[k - 1]);
        else out[no++] = c_rel(rc ? R_LE : R_LT, c_rel(lc ? R_LE : R_LT, crit[k - 1], c_sym(s)), crit[j]);
        k = j + 1;
    }
    cx o = c_list(out, no);
    return cas_error ? 0 : o;                       /* (the store is full: not what is in out) */
}
