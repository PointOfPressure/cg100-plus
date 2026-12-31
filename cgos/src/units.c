/* CG100+: calculations with units (unit.h says how it is put together). A part of its own, CGUNITS.CGP: the numbers of the units, what
   +, x, / and powers do to them, the unit an answer is given in, FORMAT's list, the list to type them from and the Working.

   A quantity is a value_t of kind EVK_QTY: its number is in SI units, by the evaluator's own sums (so 3/4 m stays 3/4 m), and
   what it is of lies in the place of the imaginary part: the powers of m, kg, s, A, K and mol, in sixths (a root of a root is one). */
#include "unit.h"
#include "matrix.h"
#include "vars.h"
#include "homesearch.h"
#include "database.h"
#include "osfont.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { UF_P = 1, UF_C = 2, UF_F = 4, UF_X = 8, UF_D = 16 };
typedef struct { double f, over; int8_t x[6]; uint8_t fl; char const *words; } urow_t;
#define U(name, f, over, m, kg, s, A, K, mol, flags, words) { f, over, { m, kg, s, A, K, mol }, flags, words },
#define UNIT_PREFIXED
static urow_t const rows_p[] = {
#include "unit_table.h"
};
#undef UNIT_PREFIXED
static urow_t const rows_o[] = {
#include "unit_table.h"
};
#undef U
#define NP (int)(sizeof rows_p / sizeof *rows_p)
#define NO (int)(sizeof rows_o / sizeof *rows_o)

/* what stands in value_t.im */
enum { Q_PURE = 1,      /* the unit itself, no number yet: the [g/mol] of 40[g/mol] */
       Q_TEMP = 2,      /* a temperature that was given in degrees C or F: a point on the scale, not a rise */
       Q_MINUS = 4,     /* ... with a minus before it */
       Q_RISE = 8,      /* the difference of two of them */
       Q_CONV = 16 };   /* + off: [km], arrow, [m] */
typedef union { double d; struct { int8_t x[6]; uint8_t fl, show; } q; } qd_t;     /* show: the unit to give it in, in shows[], + 1 */

#define NSHOW 32
static unit_t shows[NSHOW];
static int nshow;
#define NSEEN 16
static uint16_t seen[NSEEN];            /* the units of the line, in its order, a [km/h] also as its [km] and [h] */
static int nseen;
static char why[100], note[48];
static bool hz, rads;                   /* the line has [Hz], has [rad/s]: a turn is 2 pi of them */

//--- Units and what they are made of ---------------------------------------------

static char const *name_of(uint16_t c, char *t, int size);
static urow_t const *row_of(uint16_t code, int *ten)
{
    int i = unit_split(code, ten);
    if(i < UNIT_P) return i < NP ? &rows_p[i] : NULL;
    i -= UNIT_P;
    return i < NO ? &rows_o[i] : NULL;
}

/* f as a fraction when its digits are few: 0.0254 is 254/10000 */
static value_t digits(double f)
{
    double ten = 1;
    for(int k = 0; k <= 14; k++, ten *= 10) {
        double x = f * ten, r = floor(x + 0.5);
        if(fabs(x) >= 1e15) break;
        if(r && fabs(x - r) <= 4e-16 * fabs(x)) return ev_frac((int64_t)r, (int64_t)ten);
    }
    return ev_real(f);
}

/* + off: the OS's own factors (measured, OS 02.20: one of every unit of its Catalog): seven figures of the true one, and six of its own */
static value_t casio(uint16_t c, urow_t const *r)
{
    static struct { char const *name; double f; } const own[] = {
        { "eV", 1.602176e-19 }, { "u", 1.660538782e-27 }, { "fath", 1.828804 }, { "rd", 5.02921 }, { "acre", 4046.873 }, { "knot", 0.5144444 },
    };
    char t[24];
    name_of(c, t, sizeof t);
    for(unsigned i = 0; i < sizeof own / sizeof *own; i++) if(!strcmp(own[i].name, t)) return digits(own[i].f);
    snprintf(t, sizeof t, "%.6e", r->f);
    return ev_div(digits(strtod(t, NULL)), digits(r->over));
}

/* how much of the SI unit one of it is */
static value_t scale(unit_t const *u)
{
    value_t v = ev_frac(1, 1);
    for(int i = 0; i < u->n; i++) {
        int ten;
        urow_t const *r = row_of(u->c[i], &ten);
        if(!r) continue;
        value_t f = os_extras ? ev_div(digits(r->f), digits(r->over)) : casio(u->c[i], r);
        int64_t p = 1;
        for(int k = abs(ten); k > 0; k--) p *= 10;
        if(ten) f = ev_mul(f, ten > 0 ? ev_frac(p, 1) : ev_frac(1, p));
        for(int k = abs(u->e[i]); k > 0; k--) v = u->e[i] > 0 ? ev_mul(v, f) : ev_div(v, f);
    }
    return v;
}

static void dims(unit_t const *u, int *x)
{
    memset(x, 0, 6 * sizeof *x);
    for(int i = 0; i < u->n; i++) {
        int ten;
        urow_t const *r = row_of(u->c[i], &ten);
        for(int k = 0; r && k < 6; k++) x[k] += r->x[k] * u->e[i];
    }
}

/* degrees C or F by themselves: UF_C, UF_F, or 0 */
static int degrees(unit_t const *u)
{
    int ten;
    urow_t const *r = u && u->n == 1 && u->e[0] == 1 ? row_of(u->c[0], &ten) : NULL;
    return r ? r->fl & (UF_C | UF_F) : 0;
}
/* the unit of a rise in temperature: K, C or F again, under numbers of their own */
static bool is_rise(uint16_t c) { int ten; urow_t const *r = row_of(c, &ten); return r && r->fl & UF_D; }
static uint16_t code(char const *name) { return unit_find(name, (int)strlen(name)); }
static uint16_t rise_of(uint16_t c)
{
    int i = c == code("K") ? 3 : c == code(DG "C") ? 2 : c == code(DG "F") ? 1 : 0;
    return i ? (uint16_t)(UNIT_TOK + UNIT_P + NO - i) : c;
}
/* their zero, in the degrees themselves above the absolute one */
static value_t zero_at(int deg) { return deg == UF_F ? ev_frac(45967, 100) : ev_frac(27315, 100); }

static value_t to_si(value_t n, unit_t const *u, bool rise)
{
    int d = rise ? 0 : degrees(u);
    if(d) n = ev_add(n, zero_at(d));
    return ev_mul(n, scale(u));
}
static value_t from_si(value_t n, unit_t const *u, bool rise)
{
    int d = rise ? 0 : degrees(u);
    n = ev_div(n, scale(u));
    return d ? ev_sub(n, zero_at(d)) : n;
}

static bool ut_add(unit_t *u, uint16_t c, int e)
{
    for(int i = 0; i < u->n; i++) if(u->c[i] == c) {
        u->e[i] = (int8_t)(u->e[i] + e);
        if(!u->e[i]) {
            u->n--;
            memmove(u->c + i, u->c + i + 1, (u->n - i) * sizeof *u->c);
            memmove(u->e + i, u->e + i + 1, u->n - i);
        }
        return true;
    }
    if(u->n == UNIT_PARTS || !c) return false;
    u->c[u->n] = c;
    u->e[u->n++] = (int8_t)e;
    return true;
}

/* its name without the brackets */
static char const *name_of(uint16_t c, char *t, int size)
{
    if(!unit_text(c, t, size)) { t[0] = 0; return t; }
    int n = (int)strlen(t);
    memmove(t, t + 1, n);
    t[n - 2] = 0;
    return t;
}

/* a unit in words: "km/h", "kg m^2/s^3" is [kg][m]2/[s]3 */
static void ut_name(unit_t const *u, char *t, int size)
{
    int n = 0;
    t[0] = 0;
    for(int pass = 0; pass < 2; pass++)
        for(int i = 0; i < u->n; i++) {
            char a[24];
            int e = u->e[i];
            if((e < 0) != pass) continue;
            char const *sep = pass ? "/" : n ? " " : "";
            if(abs(e) == 1) n += snprintf(t + n, size - n, "%s%s", sep, name_of(u->c[i], a, sizeof a));
            else n += snprintf(t + n, size - n, "%s%s\xe5%c", sep, name_of(u->c[i], a, sizeof a), 0xc0 + abs(e) % 10);
            if(n >= size) { t[size - 1] = 0; return; }
        }
}

static bool simple(uint16_t c);
/* one item for all of it, if there is one: [km]/[h] is [km/h], [m]2 is [m2] */
static void ut_join(unit_t *u)
{
    char t[64], a[24], b[24], c[24];
    uint16_t one = 0;
    int up[UNIT_PARTS], dn[UNIT_PARTS], nu = 0, nd = 0;
    if(!u->n) return;
    if(u->n == 1 && u->e[0] == 1) return;
    for(int i = 0; i < u->n; i++) if(!simple(u->c[i])) return;      /* ([m/s] squared is not [m/s2]) */
    for(int i = 0; i < u->n; i++) if(u->e[i] > 0) up[nu++] = i; else dn[nd++] = i;
    char *w[3] = { a, b, c };
    if(nu > 1 || nu + nd > 3 || (!nu)) {
        if(nd || nu != 2 || u->e[0] != 1 || u->e[1] != 1) return;
        for(int k = 0; k < 2 && !one; k++) {
            snprintf(t, sizeof t, "%s %s", name_of(u->c[up[k]], a, sizeof a), name_of(u->c[up[!k]], b, sizeof b));
            one = code(t);
        }
    }
    else {
        for(int swap = 0; swap < (nd == 2 ? 2 : 1) && !one; swap++) {
            for(int i = 0; i < nu + nd; i++) {
                int k = !i ? up[0] : dn[nd == 2 && swap ? 2 - i : i - 1], e = abs(u->e[k]);
                name_of(u->c[k], w[i], 20);
                if(e > 1) { int l = (int)strlen(w[i]); snprintf(w[i] + l, 24 - l, "\xe5%c", 0xc0 + e % 10); }
            }
            if(!nd) snprintf(t, sizeof t, "%s", a);
            else if(nd == 1) snprintf(t, sizeof t, "%s/%s", a, b);
            else snprintf(t, sizeof t, "%s/(%s %s)", a, b, c);
            one = code(t);
        }
    }
    if(one) { u->n = 1; u->c[0] = one; u->e[0] = 1; }
}

static void put_unit(cursor_t *c, unit_t const *u)
{
    for(int pass = 0; pass < 2; pass++)
        for(int i = 0; i < u->n; i++) {
            char t[8];
            int e = u->e[i];
            if((e < 0) != pass) continue;
            m2_insert_char(c, u->c[i]);
            if(e == 1) continue;
            snprintf(t, sizeof t, "%s%d", e < 0 ? "\x87" : "", abs(e));
            m2_insert_pow(c, t);
        }
}

//--- The line's units --------------------------------------------------------------

static bool simple(uint16_t c)
{
    char t[24];
    name_of(c, t, sizeof t);
    return !strpbrk(t, "/ ") && !strstr(t, "\xe5\xc2") && !strstr(t, "\xe5\xc3");
}

static void see(uint16_t c)
{
    if(is_rise(c)) { char k[24]; c = code(name_of(c, k, sizeof k)); }
    if(!c) return;
    for(int i = 0; i < nseen; i++) if(seen[i] == c) return;
    if(nseen < NSEEN) seen[nseen++] = c;
    if(c == code("Hz")) hz = true;
    if(c == code("rad/s")) rads = true;
    if(simple(c)) return;
    char t[24];
    name_of(c, t, sizeof t);
    for(int i = 0; t[i]; ) {                    /* its pieces */
        int n = (int)strcspn(t + i, "/ ()");
        while(n > 2 && (uint8_t)t[i + n - 2] == 0xe5 && ((uint8_t)t[i + n - 1] == 0xc2 || (uint8_t)t[i + n - 1] == 0xc3)) n -= 2;
        uint16_t p = n ? unit_find(t + i, n) : 0;
        if(p && p != c) see(p);
        i += n;
        while(t[i] && (strchr("/ ()", t[i]) || (uint8_t)t[i] == 0xe5)) i += (uint8_t)t[i] == 0xe5 ? 2 : 1;
    }
}

static int show_add(unit_t const *u)
{
    for(int i = 0; i < nshow; i++) if(!memcmp(&shows[i], u, sizeof *u)) return i + 1;
    if(nshow == NSHOW) return 0;
    shows[nshow++] = *u;
    return nshow;
}
static unit_t const *show_of(qd_t q) { return q.q.show ? &shows[q.q.show - 1] : NULL; }

/* What the Working says: each number typed in another unit than the SI's, and the answer before it got its own */
#define NROW 10
static struct { value_t v; uint8_t show; } urow[NROW];
static int nurow;
static struct { value_t v; int x[6]; } si_row;
static bool si_none;                        /* uq_finish has not been there: a side of an = that is a plain number */
static void row_add(value_t v, int show)
{
    for(int i = 0; i < nurow; i++) if(urow[i].show == show && urow[i].v.d == v.d) return;
    if(nurow < NROW && show) { urow[nurow].v = v; urow[nurow++].show = (uint8_t)show; }
}

//--- The values ----------------------------------------------------------------------

static qd_t of(value_t v)
{
    qd_t q = { 0 };
    if(v.kind == EVK_QTY) q.d = v.im;
    return q;
}
static value_t num(value_t v) { v.kind = EVK_NUM; v.im = 0; v.obj = NULL; return v; }
static bool same(qd_t a, qd_t b) { return !memcmp(a.q.x, b.q.x, 6); }
static bool none(qd_t a) { static qd_t const z; return same(a, z); }

static value_t tag(value_t n, qd_t q);
static value_t qty(value_t n, qd_t q)
{
    if(ev_error()) return ev_real(0);
    if(none(q) && !(q.q.fl & Q_CONV)) return n;
    return tag(n, q);
}
static value_t tag(value_t n, qd_t q)
{
    n.kind = EVK_QTY;
    n.im = q.d;
    n.obj = NULL;
    return n;
}

/* the unit a quantity is spoken of in: as typed, or the SI's */
static void si_unit(int const *x, unit_t *u);
static void spoken(value_t v, char *t, int size)
{
    if(v.kind != EVK_QTY) { snprintf(t, size, "a number"); return; }
    qd_t q = of(v);
    unit_t u;
    if(show_of(q)) u = *show_of(q);
    else { int x[6]; for(int i = 0; i < 6; i++) x[i] = q.q.x[i] / 6; si_unit(x, &u); }
    ut_name(&u, t, size);
}

static value_t fail(int e, char const *t) { snprintf(why, sizeof why, "%s", t); return ev_fail(e, why); }
static value_t no_number(void) { return fail(EV_TYPE, "This needs a number without a unit"); }
static value_t degrees_times(void) { return fail(EV_CONV, "\x9c" "C can't be multiplied or divided:\ngive the temperature in K"); }

value_t uq_token(int c)
{
    uint16_t cd = (uint16_t)(UNIT_TOK + c);
    unit_t u = { 0 };
    int x[6];
    qd_t q = { 0 };
    ut_add(&u, cd, 1);
    dims(&u, x);
    see(cd);
    for(int i = 0; i < 6; i++) q.q.x[i] = (int8_t)(6 * x[i]);
    q.q.fl = Q_PURE | (is_rise(cd) ? Q_RISE : 0);
    q.q.show = (uint8_t)show_add(&u);
    return qty(scale(&u), q);
}

static value_t add(value_t a, value_t b)
{
    qd_t p = of(a), q = of(b);
    if(a.kind != b.kind || !same(p, q)) {
        char s[24], t[24];
        spoken(a, s, sizeof s);
        spoken(b, t, sizeof t);
        snprintf(why, sizeof why, "Can't add %s and %s", s, t);
        return ev_fail(EV_CONV, why);
    }
    if((p.q.fl | q.q.fl) & Q_CONV) return ev_fail(EV_SYNTAX, NULL);
    bool tp = p.q.fl & Q_TEMP, tq = q.q.fl & Q_TEMP, mp = p.q.fl & Q_MINUS, mq = q.q.fl & Q_MINUS;
    qd_t r = p;
    r.q.fl = p.q.fl & q.q.fl & Q_RISE;
    value_t x = num(a), y = num(b);
    if(!r.q.show) r.q.show = q.q.show;
    if(!tp && !tq) {                            /* 300 K - 280 K is a rise too (nothing is below 0 K) */
        if(p.q.x[4] == 6 && !p.q.x[0] && !p.q.x[1] && !p.q.x[2] && !p.q.x[3] && !p.q.x[5] && !((p.q.fl | q.q.fl) & Q_RISE) && (x.d < 0) != (y.d < 0)) r.q.fl = Q_RISE;
        return qty(ev_add(x, y), r);
    }
    if(tp && tq && mp != mq) {                  /* 25 C - 20 C: a rise of 5 K */
        unit_t k = { 0 };
        ut_add(&k, code("K"), 1);
        r.q.fl = Q_RISE;
        r.q.show = (uint8_t)show_add(&k);
        return qty(mp ? ev_sub(y, x) : ev_sub(x, y), r);
    }
    if(tp && tq) {                              /* 20 C + 5 C: the second is how much warmer */
        unit_t const *u = show_of(q);
        if(mp || !u) return degrees_times();
        value_t rise = ev_sub(y, ev_mul(zero_at(degrees(u)), scale(u)));
        snprintf(note, sizeof note, "The second temperature is a rise");
        r.q.fl = Q_TEMP;
        return qty(ev_add(x, rise), r);
    }
    if(tq && mq) { r.q.fl = Q_RISE; return qty(ev_sub(x, y), r); }     /* 300 K - 20 C */
    if(mp) { r.q.fl = Q_RISE; return qty(ev_sub(y, x), r); }
    r.q.fl = Q_TEMP;                            /* a temperature and a rise in K */
    r.q.show = tp ? p.q.show : q.q.show;
    return qty(ev_add(x, y), r);
}

static value_t neg(value_t a)
{
    qd_t q = of(a);
    if(q.q.fl & Q_TEMP) { q.q.fl ^= Q_MINUS; a.im = q.d; return a; }
    q.q.fl &= ~Q_PURE;
    return qty(ev_mul(num(a), ev_frac(-1, 1)), q);
}

static bool powers(qd_t *r, qd_t a, qd_t b, int sign)
{
    for(int i = 0; i < 6; i++) {
        int x = a.q.x[i] + sign * b.q.x[i];
        if(abs(x) > 120) return false;
        r->q.x[i] = (int8_t)x;
    }
    return true;
}

static value_t times(value_t a, value_t b, int sign)
{
    qd_t p = of(a), q = of(b), r = { 0 };
    if((!a.kind && a.im) || (!b.kind && b.im)) return no_number();
    if(q.q.fl & Q_CONV) {                       /* + off: 5, [km] arrow [m] */
        if(a.kind || sign < 0) return ev_fail(EV_SYNTAX, NULL);
        unit_t const *from = &shows[q.q.x[1]], *to = &shows[q.q.x[2]];
        value_t v = from_si(to_si(num(a), from, false), to, false);
        return ev_pow(ev_real(v.d), ev_frac(q.q.x[0], 1));
    }
    if(p.q.fl & Q_CONV) return ev_fail(EV_SYNTAX, NULL);
    if((p.q.fl | q.q.fl) & Q_TEMP) return degrees_times();
    unit_t const *u = show_of(p), *w = show_of(q);
    if(sign > 0 && !a.kind && q.q.fl & Q_PURE && degrees(w)) {      /* 20 [C] */
        q.q.fl = Q_TEMP;
        row_add(a, q.q.show);
        return qty(to_si(num(a), w, false), q);
    }
    if(!powers(&r, p, q, sign)) return fail(EV_MATH, "The power of a unit is too large");
    if(!a.kind && sign > 0 && q.q.fl & Q_PURE) row_add(a, q.q.show);
    if(!a.kind && sign > 0) r.q.show = q.q.show;            /* 3 x 5 km, 5 km x 3, 5 km / 3 */
    else if(!b.kind) r.q.show = p.q.show;
    else if((!a.kind || p.q.fl & Q_PURE) && q.q.fl & Q_PURE) {      /* a unit made of units */
        unit_t t = u ? *u : (unit_t){ 0 };
        bool ok = true;
        for(int i = 0; w && i < w->n; i++) ok = ut_add(&t, w->c[i], sign * w->e[i]) && ok;
        if(ok && t.n) r.q.show = (uint8_t)show_add(&t);
        if(a.kind) r.q.fl = Q_PURE;
    }
    if(!b.kind || !a.kind) r.q.fl |= (p.q.fl | q.q.fl) & Q_RISE;
    return qty(sign > 0 ? ev_mul(num(a), num(b)) : ev_div(num(a), num(b)), r);
}

static value_t raise(value_t a, value_t b, bool root)
{
    qd_t q = of(a), r = q;
    if(b.kind) return fail(EV_TYPE, "A power has no unit");
    if(!a.kind || b.im) return no_number();
    if(q.q.fl & Q_TEMP) return degrees_times();
    if(q.q.fl & Q_CONV) { r.q.x[0] = (int8_t)(r.q.x[0] * b.d); a.im = r.d; return a; }
    for(int i = 0; i < 6; i++) {
        double x = q.q.x[i] * b.d;
        if(fabs(x) > 120) return fail(EV_MATH, "The power of a unit is too large");
        if(fabs(x - floor(x + 0.5)) > 1e-9) return fail(EV_MATH, "No unit has that power");
        r.q.x[i] = (int8_t)floor(x + 0.5);
    }
    r.q.show = 0;
    r.q.fl &= Q_PURE;
    unit_t const *u = show_of(q);
    if(q.q.fl & Q_PURE && u && b.d == floor(b.d)) {
        unit_t t = *u;
        for(int i = 0; i < t.n; i++) t.e[i] = (int8_t)(t.e[i] * b.d);
        if(b.d) r.q.show = (uint8_t)show_add(&t);
    }
    return qty(root ? ev_sqrt(num(a)) : ev_pow(num(a), b), r);
}

value_t uq_op(int op, value_t a, value_t b)
{
    if((a.kind && a.kind != EVK_QTY) || (b.kind && b.kind != EVK_QTY)) return fail(EV_TYPE, "A list or matrix has no units");
    switch(op) {
    case UQ_ADD: return add(a, b);
    case UQ_NEG: return neg(a);
    case UQ_MUL: return times(a, b, 1);
    case UQ_DIV: return times(a, b, -1);
    case UQ_POW: return raise(a, b, false);
    case UQ_SQRT: return raise(a, ev_frac(1, 2), true);
    case UQ_ABS: return a.d < 0 ? neg(a) : a;
    default: return no_number();
    }
}

//--- The unit of the answer --------------------------------------------------------

/* What an answer is called when the line has nothing better: units with a name first */
static char const home[] = "N|J|W|Pa|V|" OHM "|C|F|T|Wb|H|A|K|mol|m|kg|s|mol/dm" CB "|kg m/s|J/(kg K)|J/(mol K)|W/(m K)|F/m|H/m|J s|" OHM " m|J/mol|J/K|V/m";
static bool dims_are(uint16_t c, int e, int const *x)
{
    int y[6];
    unit_t u = { 1, { (int8_t)e }, { c } };
    dims(&u, y);
    return !memcmp(x, y, sizeof y);
}
static uint16_t in_list(char const *l, int const *x)
{
    for(; *l; ) {
        int n = (int)strcspn(l, "|");
        uint16_t c = unit_find(l, n);
        if(c && dims_are(c, 1, x)) return c;
        l += n + (l[n] == '|');
    }
    return 0;
}

/* from m, kg, s ..., or the line's own km, g, min */
static void of_bases(int const *x, unit_t *u, bool own)
{
    static char const *const base[6] = { "m", "kg", "s", "A", "K", "mol" };
    static uint8_t const order[6] = { 1, 0, 2, 3, 4, 5 };
    u->n = 0;
    for(int j = 0; j < 6; j++) {
        int i = order[j];
        if(!x[i]) continue;
        uint16_t c = code(base[i]);
        int one[6] = { 0 };
        one[i] = 1;
        for(int k = 0; own && k < nseen; k++) {
            unit_t t = { 1, { 1 }, { seen[k] } };
            if(simple(seen[k]) && dims_are(seen[k], 1, one) && !degrees(&t)) { c = seen[k]; break; }
        }
        ut_add(u, c, x[i]);             /* (six bases, UNIT_PARTS places) */
    }
    ut_join(u);
}
static void si_unit(int const *x, unit_t *u)
{
    uint16_t c = in_list(home, x);
    if(c) { *u = (unit_t){ 1, { 1 }, { c } }; return; }
    of_bases(x, u, false);
}

static bool choose(int const *x, unit_t *u)
{
    memset(u, 0, sizeof *u);
    /* one of the line's: 5 km/h x 20 min in km */
    for(int e = 1; e <= 3; e++)
        for(int i = 0; i < nseen; i++) {
            unit_t t = { 1, { 1 }, { seen[i] } };
            if(degrees(&t) || !dims_are(seen[i], e, x)) continue;
            ut_add(u, seen[i], e);
            ut_join(u);
            return true;
        }
    uint16_t c = in_list(home, x);
    if(c && c != code("V/m") && c != code("J/mol") && c != code("J/K")) { ut_add(u, c, 1); return true; }
    /* two of the line's: 50 kJ / 2 mol in kJ/mol */
    static int8_t const pw[6] = { 1, -1, -2, 2, -3, 3 };
    for(int m = 0; m < 6; m++)
        for(int i = 0; i < nseen; i++)
            for(int j = 0; j < nseen; j++) {
                int y[6];
                if(i == j || !simple(seen[i]) || !simple(seen[j])) continue;
                unit_t t = { 2, { 1, pw[m] }, { seen[i], seen[j] } }, a = { 1, { 1 }, { seen[i] } }, b = { 1, { 1 }, { seen[j] } };
                dims(&t, y);
                if(memcmp(x, y, sizeof y) || degrees(&a) || degrees(&b)) continue;
                *u = t;
                ut_join(u);
                return true;
            }
    if(c) { ut_add(u, c, 1); return true; }
    of_bases(x, u, true);
    int y[6];
    dims(u, y);
    return !memcmp(x, y, sizeof y);
}

/* -(20 [C]) is -20 C */
static value_t settle(value_t v)
{
    qd_t q = of(v);
    unit_t const *u = show_of(q);
    q.q.fl &= ~Q_MINUS;
    return qty(to_si(ev_mul(from_si(num(v), u, false), ev_frac(-1, 1)), u, false), q);
}

/* a, the arrow, b */
value_t uq_to(value_t a, value_t b)
{
    qd_t p = of(a), q = of(b);
    unit_t const *w = show_of(q);
    if(b.kind != EVK_QTY || !(q.q.fl & Q_PURE) || !w) return fail(EV_SYNTAX, "After \xe6\x9e goes a unit");
    if(!os_extras) {                            /* (units_eval lets nothing else through) */
        if(!(p.q.fl & Q_PURE)) return ev_fail(EV_SYNTAX, NULL);
        if(!same(p, q)) return ev_fail(EV_CONV, NULL);
        qd_t r = { .q = { .fl = Q_CONV } };
        r.q.x[0] = 1;
        r.q.x[1] = (int8_t)(p.q.show - 1);
        r.q.x[2] = (int8_t)(q.q.show - 1);
        return qty(ev_frac(1, 1), r);
    }
    if(a.kind != EVK_QTY || !same(p, q)) {
        char s[24], t[24];
        spoken(a, s, sizeof s);
        spoken(b, t, sizeof t);
        snprintf(why, sizeof why, "Can't change %s to %s", s, t);
        return ev_fail(EV_CONV, why);
    }
    if(hz && rads) return fail(EV_CONV, "1 Hz is a turn a second: 2\xe6\x4f rad/s.\nMultiply or divide by 2\xe6\x4f");
    if(p.q.fl & Q_MINUS) a = settle(a);
    p = of(a);
    bool worked_out = !show_of(p);
    p.q.show = q.q.show;
    if(p.q.fl & Q_PURE) p.q.fl &= ~Q_PURE;
    if(degrees(w) && !(p.q.fl & Q_RISE)) p.q.fl |= Q_TEMP;
    if(degrees(w) && p.q.fl & Q_RISE) snprintf(note, sizeof note, "A rise, not a temperature");
    else if(degrees(w) && worked_out && !(of(a).q.fl & Q_TEMP)) snprintf(note, sizeof note, "As a temperature, not a rise");
    return qty(num(a), p);
}

/* The answer v: its unit, its number, written. Ans is the number, its unit is kept beside it; a letter it is stored in the same */
void uq_finish(value_t v, expr_t *out)
{
    if(of(v).q.fl & Q_MINUS) v = settle(v);
    qd_t q = of(v);
    int x[6];
    unit_t u = { 0 };
    if(q.q.fl & Q_CONV) { ev_fail(EV_SYNTAX, NULL); return; }
    for(int i = 0; i < 6; i++) {
        if(q.q.x[i] % 6) { fail(EV_MATH, "No unit has that power"); return; }
        x[i] = q.q.x[i] / 6;
    }
    if(show_of(q)) { u = *show_of(q); ut_join(&u); }
    else if(!choose(x, &u)) { fail(EV_MATH, "No unit for this answer"); return; }
    if(degrees(&u) && !(q.q.fl & Q_TEMP)) q.q.fl |= Q_RISE;
    if(q.q.fl & Q_RISE && u.n == 1 && u.e[0] == 1) u.c[0] = rise_of(u.c[0]);
    value_t n = from_si(num(v), &u, false);
    si_row.v = num(v);
    si_none = false;
    memcpy(si_row.x, x, sizeof x);
    if(ev_error()) return;
    if(n.exact && !n.n) n.d = 0;            /* (68, not 67.99999999999999) */
    else if(n.exact && n.n == 1 && n.t[0].s == 1 && !n.t[0].pi) n.d = (double)n.t[0].p / (double)n.t[0].q;
    if(!isfinite(n.d) || fabs(n.d) >= 1e100) { ev_fail(EV_MATH, "The answer is 10^100 or more"); return; }
    ev_ans = n;
    ev_show(n, 0, out);
    cursor_t c = { out, out->n };
    put_unit(&c, &u);
}

static char const *unit_run(char const *s, bool *ops);
/* one unit, or units in brackets, with its power: what follows it (NULL: not one) */
static char const *unit_one(char const *s)
{
    if(!strncmp(s, "uq(", 3)) s = strchr(s, ')');
    else if(*s == '(') { bool o; s = unit_run(s + 1, &o); if(s && *s != ')') s = NULL; }
    else return NULL;
    if(!s) return NULL;
    s++;
    if(*s != '^') return s;
    s++;
    if(*s == '(') { while(*s && *s != ')') s++; return *s ? s + 1 : NULL; }
    while(*s >= '0' && *s <= '9') s++;
    return s;
}
static char const *unit_run(char const *s, bool *ops)
{
    *ops = false;
    for(s = unit_one(s); s; ) {
        bool op = *s == '/' || *s == '*';
        char const *n = unit_one(s + op);
        if(!n) break;
        if(op) *ops = true;
        s = n;
    }
    return s;
}

/* The line's text as units are read. + on: in 40 [g] / [mol] the units are one, g/mol. + off, the OS's: a unit is one of two round an
   arrow, and that is one thing (5 [km]>[m] squared); false: some other use */
static bool grouped(char const *s, char *out)
{
    int n = 0;
    while(*s) {
        char const *e = NULL;
        bool ops = false;
        if(!strncmp(s, "uq(", 3)) {
            if(os_extras) { e = unit_run(s, &ops); if(!ops) e = e ? e : s; }
            else {
                int len = 0;
                if(sscanf(s, "uq(%*d)`touq(%*d)%n", &len) < 0 || !len) return false;
                e = s + len;
                ops = true;
            }
        }
        if(e > s) {
            if(ops) out[n++] = '(';
            memcpy(out + n, s, e - s);
            n += (int)(e - s);
            if(ops) out[n++] = ')';
            s = e;
        }
        else out[n++] = *s++;
    }
    out[n] = 0;
    return true;
}

/* Calculate's line, with a unit in it or in one of its letters */
/* [J]=[kg]*[m/s]^2: the = between two sides (not in brackets, not of <= or >=; only one), NULL: there is none */
static char *equals(char *s)
{
    char *at = NULL;
    int deep = 0;
    for(char *p = s; *p; p++) {
        if(*p == '(') deep++;
        else if(*p == ')') deep--;
        else if(*p == '=' && !deep) {
            if(at || p == s || p[-1] == '<' || p[-1] == '>' || p[-1] == '!' || !p[1]) return NULL;
            at = p;
        }
    }
    return at;
}

/* Have both sides the same units? 1 or 0 as 5=5 gives, by the values, and the units in words; other units are refused */
static int both_sides(char *text, char *eq, expr_t *out)
{
    value_t v[2];
    int x[2][6], e = 0;
    *eq = 0;
    for(int k = 0; k < 2 && !e; k++) {
        si_row.v = (value_t){ 0 };
        memset(si_row.x, 0, sizeof si_row.x);
        si_none = true;
        e = ev_line(k ? eq + 1 : text, out);
        if(!e && ev_stored >= 0) e = EV_SYNTAX;
        v[k] = si_none ? ev_ans : si_row.v;
        memcpy(x[k], si_row.x, sizeof x[k]);
    }
    *eq = '=';
    nurow = 0;                                  /* (no Working) */
    m2_clear(out);
    if(e) return e;
    unit_t u;
    char a[34] = "no unit", b[34] = "no unit";
    of_bases(x[0], &u, false);
    if(u.n) ut_name(&u, a, sizeof a);
    of_bases(x[1], &u, false);
    if(u.n) ut_name(&u, b, sizeof b);
    if(memcmp(x[0], x[1], sizeof x[0])) {
        snprintf(why, sizeof why, "Different units: left %s,\nright %s", a, b);
        ev_reason = why;
        return EV_CONV;
    }
    bool same = fabs(v[0].d - v[1].d) <= 1e-12 * fabs(v[0].d);
    snprintf(note, sizeof note, same ? "Both sides: %s" : "Same units, other values: %s", a);
    if(strlen(note) > 44) strcpy(note, same ? "Same units on both sides" : "Same units, other values");
    ev_line(same ? "1" : "0", out);
    return EV_OK;
}

int units_eval(char const *ascii, expr_t *out)
{
    static value_t was[UNIT_ANS + 1];
    uint32_t mask = 0;
    ev_clear();
    nshow = nseen = nurow = 0;
    note[0] = 0;
    hz = rads = false;
    if(os_extras && unit_blocked(ascii)) { ev_reason = "Units don't go in a list, matrix,\n\xe6\xbb, d/dx or \xe5\x51"; return EV_TYPE; }
    char *text = malloc(2 * strlen(ascii) + 1);
    if(!text) return EV_MEMORY;
    if(!grouped(ascii, text)) { free(text); return EV_SYNTAX; }
    if(os_extras) for(int i = 0; i <= UNIT_ANS; i++) {   /* the letters that have a unit are quantities for this line */
        if(!(i == UNIT_ANS ? strstr(ascii, "Ans") != NULL : ev_letters_in(ascii) >> i & 1)) continue;
        unit_t const *u = unit_of(i);
        if(!u) continue;
        value_t *v = i == UNIT_ANS ? &ev_ans : &ev_vars[i];
        int x[6];
        qd_t q = { 0 };
        dims(u, x);
        for(int k = 0; k < 6; k++) q.q.x[k] = (int8_t)(6 * x[k]);
        q.q.show = (uint8_t)show_add(u);
        if(degrees(u)) q.q.fl = Q_TEMP;
        if(u->n == 1 && is_rise(u->c[0])) q.q.fl = Q_RISE;
        was[i] = *v;
        for(int k = 0; k < u->n; k++) see(u->c[k]);
        mask |= 1u << i;
        *v = qty(to_si(*v, u, false), q);
        row_add(was[i], q.q.show);
    }
    value_t ans = mask >> UNIT_ANS & 1 ? was[UNIT_ANS] : ev_ans;
    unit_busy = true;
    char *eq = os_extras ? equals(text) : NULL;
    int e = eq ? both_sides(text, eq, out) : ev_line(text, out);
    unit_busy = false;
    int st = ev_stored;
    for(int i = 0; i < UNIT_ANS; i++) if(mask >> i & 1 && i != st) ev_vars[i] = was[i];
    if(st >= 0 && mask >> st & 1) ev_stored_was = was[st];
    if(e) {
        ev_ans = ans;
        if(st >= 0) { ev_vars[st] = ev_stored_was; ev_stored = -1; }
    }
    else if(os_extras) {
        unit_t u;
        bool has = unit_tail(out, &u);
        if(st >= 0) { ev_vars[st] = ev_ans; unit_keep(st, has ? &u : NULL); }
        if(has || unit_kept >> UNIT_ANS & 1) unit_keep(UNIT_ANS, has ? &u : NULL);
    }
    free(text);
    return e;
}

char const *units_note(void) { return note; }

//--- The Working ----------------------------------------------------------------------

/* v with its unit, at the end of a row */
static void put_value(cursor_t *c, value_t v, unit_t const *u)
{
    expr_t *t = m2_new(NULL, 0, false);
    if(!t) return;
    ev_show(v, v.exact && v.n < 2 ? 0 : 2, t);
    m2_insert_expr(c, t);
    m2_free(t);
    put_unit(c, u);
}
static bool one_to_one(unit_t const *u) { value_t s = scale(u); return s.d == 1 && !degrees(u); }

/* 20 [min] = 1200 [s] ...; the sum in SI units; its answer in the unit it is given in. 0: nothing was changed */
int units_work(expr_t const *res, expr_t ***rows)
{
    unit_t si, u;
    int n = 0;
    expr_t **r = NULL;
    bool tail = unit_tail(res, &u), other = tail && !one_to_one(&u);
    for(int i = 0; i < nurow; i++) if(!one_to_one(&shows[urow[i].show - 1])) n++;
    if(!n || !(r = calloc(n + 2, sizeof *r))) return 0;
    n = 0;
    for(int i = 0; i < nurow; i++) {
        unit_t const *w = &shows[urow[i].show - 1];
        int x[6];
        if(one_to_one(w) || !(r[n] = m2_new(NULL, 0, false))) continue;
        cursor_t c = { r[n++], 0 };
        put_value(&c, urow[i].v, w);
        m2_insert_char(&c, '=');
        dims(w, x);
        si_unit(x, &si);
        put_value(&c, to_si(num(urow[i].v), w, false), &si);
    }
    if((r[n] = m2_new(NULL, 0, false))) {
        cursor_t c = { r[n++], 0 };
        m2_insert_string(&c, "In SI units: ");
        if(tail) si_unit(si_row.x, &si); else si.n = 0;
        put_value(&c, tail ? si_row.v : ev_ans, &si);
    }
    if(other && (r[n] = m2_new(NULL, 0, false))) {
        cursor_t c = { r[n++], 0 };
        m2_insert_char(&c, '=');
        put_value(&c, ev_ans, &u);
    }
    *rows = r;
    return n;
}

//--- The lists ----------------------------------------------------------------------

#define MU "\xe6\x4b"
#define M_ "\xe5\xca"
/* What the list has, by what is measured; the likely ones first. FORMAT offers from here too */
static char const *const kinds[] = {
    "Length|m|km|cm|mm|" MU "m|nm|mile|ft|in|yd|AU|l.y.|pc|n mile",
    "Mass|kg|g|mg|mton|u|lb|oz|stone",
    "Time|s|min|h|day|ms|" MU "s|ns|week|yr",
    "Speed, acceleration|m/s|km/h|km/s|mile/h|m/s" SQ "|rad/s|knot|ft/s",
    "Force, momentum|N|kN|N m|kg m/s|N s|N/kg|N/m|mN|lbf|kgf",
    "Energy|J|kJ|MJ|eV|keV|MeV|kW h|cal\xe7t\xe7h|kcal\xe7t\xe7h",
    "Power|W|kW|MW|mW|GW|hp",
    "Pressure|Pa|kPa|MPa|bar|atm|mmHg|lbf/in" SQ,
    "Electricity|A|mA|V|kV|mV|" OHM "|k" OHM "|M" OHM "|C|" MU "C|nC|F|" MU "F|nF|pF|" OHM " m|V/m|N/C|" MU "A|A h",
    "Magnetism|T|mT|Wb|H|mH",
    "Amount, concentration|mol|mol/dm" CB "|g/mol|mmol|g/dm" CB "|kJ/mol|J/mol",
    "Volume|dm" CB "|cm" CB "|m" CB "|mm" CB "|L|mL|gal(UK)",
    "Area|m" SQ "|cm" SQ "|mm" SQ "|km" SQ "|ha|ft" SQ,
    "Density|kg/m" CB "|g/cm" CB,
    "Temperature, heat|" DG "C|K|" DG "F|J/(kg K)|J/kg|kJ/kg|J/K|J/(mol K)|W/(m K)",
    "Waves, radiation|Hz|kHz|MHz|GHz|Bq|kBq|MBq|W/m" SQ "|J s",
};
#define NKIND (int)(sizeof kinds / sizeof *kinds)

static bool next_name(char const **s, char const **at, int *len)
{
    *s += strcspn(*s, "|");
    if(!**s) return false;
    *at = ++*s;
    *len = (int)strcspn(*s, "|");
    return true;
}

/* "kilometre", "atomic mass unit": a unit's name in words, "" for one made of others */
static void words_of(uint16_t c, char *t, int size)
{
    static char const pre[][6] = { "femto", "pico", "nano", "micro", "milli", "centi", "deci", "hecto", "kilo", "mega", "giga", "tera", "peta" };
    int ten, p = (c - UNIT_TOK - 256) >> 6;
    char a[24];
    urow_t const *r = row_of(c, &ten);
    t[0] = 0;
    if(!r || (!simple(c) && !strchr(r->words, ','))) return;
    name_of(c, a, sizeof a);
    if(strstr(a, SQ) || strstr(a, CB)) return;
    char const *w = r->words, *q = strchr(w, ',');
    int n = q ? (int)(q - w) : (int)strcspn(w, " ");
    if(n > 30) n = 30;
    char one[32];
    memcpy(one, w, n);
    one[n] = 0;
    snprintf(t, size, "%s%s", ten ? pre[p] : "", one);
}

typedef struct { char label[34], value[34]; } lrow_t;
#define NLIST 48
#define CONST_AT 0x100          /* in a list of units: a constant */

static void unit_label(uint16_t c, lrow_t *l, popitem_t *it)
{
    unit_text(c, l->label, sizeof l->label);
    words_of(c, l->value, sizeof l->value);
    *it = (popitem_t){ l->label, l->value[0] ? l->value : NULL, 0 };
}

static bool quit;               /* HOME */
/* a list of units (and constants); the one picked, 0: none */
static int pick_from(char const *title, uint16_t const *c, int n, void (*behind)(void))
{
    popitem_t *it = malloc(n * sizeof *it);
    lrow_t *l = malloc(n * sizeof *l);
    int r = -1;
    if(it && l && n) {
        for(int i = 0; i < n; i++)
            if(c[i] >= UNIT_TOK) unit_label(c[i], &l[i], &it[i]);
            else it[i] = (popitem_t){ hs_const_name(c[i] - CONST_AT), NULL, 0 };
        r = popup_list_own(title, it, n, 0, behind);
        if(r < 0 && popup_exit_key == K_HOME) quit = true;
    }
    free(it);
    free(l);
    return r < 0 ? 0 : c[r];
}

/* the constants, those of the exams first; their units: a space between two, / before those below */
static uint8_t const const_order[HS_NCONST] = { 0, 5, 10, 29, 33, 4, 32, 38, 20, 25, 27, 2, 1, 31, 30, 35, 34, 6, 17, 18, 19, 3, 22, 24, 15, 16, 21, 23, 26, 28, 11, 12, 13, 14, 7, 8, 9, 36, 37 };
static char const const_unit[] = "m/s|H/m|F/m|" OHM "|N m" SQ "/kg" SQ "|J s|J s|kg|m|s|C|Wb|/" OHM "|Hz/V|" OHM "|J/T|J/T||/m|m|kg|J/T|kg|J/T|kg|kg|J/T|kg|J/T|/mol|kg|"
    "C/mol|J/(mol K)|J/K|m" CB "/mol|W/m" SQ " K\xe5\xc4|Hz/V|" OHM "|m/s" SQ;

static void read_unit(char const *s, int n, unit_t *u)
{
    memset(u, 0, sizeof *u);
    uint16_t one = n ? unit_find(s, n) : 0;
    if(one) { ut_add(u, one, 1); return; }
    int sign = 1;
    for(int i = 0; i < n; ) {
        if(s[i] == '/') { sign = -1; i++; continue; }
        if(s[i] == ' ') { i++; continue; }
        int l = 0, e = 1;
        while(i + l < n && s[i + l] != ' ' && s[i + l] != '/') l++;
        if(l > 2 && (uint8_t)s[i + l - 2] == 0xe5 && (uint8_t)s[i + l - 1] >= 0xc2 && (uint8_t)s[i + l - 1] <= 0xc9) e = (uint8_t)s[i + l - 1] - 0xc0;
        ut_add(u, unit_find(s + i, e > 1 ? l - 2 : l), sign * e);
        i += l;
    }
}

static void put_constant(cursor_t *c, int i)
{
    char t[40];
    db_const_digits(i, t, sizeof t);
    char *e = strchr(t, 'e');
    int x = e ? atoi(e + 1) : 0;
    if(e) *e = 0;
    if(t[0] == '-') t[0] = (char)0x87;
    m2_insert_string(c, t);
    if(e) {
        snprintf(t, sizeof t, "%s%d", x < 0 ? "\x87" : "", abs(x));
        m2_insert_string(c, "\xe6\xf4\xe6\xf5");
        m2_insert_pow(c, t);
    }
    char const *s = const_unit;
    while(i--) s += strcspn(s, "|") + 1;
    unit_t u;
    read_unit(s, (int)strcspn(s, "|"), &u);
    put_unit(c, &u);
}

/* q starts a, whatever the case of either */
static bool starts(char const *a, char const *q)
{
    for(; *q; a++, q++) if((*a | 32) != (*q | 32)) return false;
    return true;
}
static bool word_starts(char const *w, char const *q)
{
    for(bool first = true; *w; first = false) {
        if(!first) { w += strcspn(w, " "); while(*w == ' ') w++; }
        if(*w && starts(w, q)) return true;
        if(!*w) break;
    }
    return false;
}

/* how well a unit fits what was typed; 0: not at all */
static int fits(uint16_t c, char const *q)
{
    char a[34], w[34], t[34];
    int ten, n = 0;
    name_of(c, a, sizeof a);
    for(char const *s = a; *s && n < 33; s++) {          /* as the keys type it: um, ohm, C */
        if(!strncmp(s, MU, 2)) { t[n++] = 'u'; s++; }
        else if(!strncmp(s, OHM, 2)) { n += snprintf(t + n, sizeof t - n, "ohm"); s++; }
        else if((uint8_t)*s == 0xe5 && (uint8_t)s[1] >= 0xc0 && (uint8_t)s[1] <= 0xc9) { t[n++] = (char)((uint8_t)s[1] - 0xc0 + '0'); s++; }
        else if((uint8_t)*s < 0x80 && *s != ' ') t[n++] = *s;
    }
    t[n] = 0;
    if(!strcmp(t, q)) return 4;
    if(starts(t, q) && strlen(t) == strlen(q)) return 3;
    words_of(c, w, sizeof w);
    if(strlen(q) < 2) return 0;
    if(starts(w, q) || starts(t, q)) return 2;
    urow_t const *r = row_of(c, &ten);
    return !ten && r && word_starts(r->words, q) ? 1 : 0;
}

static int listed(uint16_t *c, int n, uint16_t one)
{
    for(int i = 0; i < n; i++) if(c[i] == one) return n;
    if(n < NLIST) c[n++] = one;
    return n;
}

/* Search: what was typed, a unit's sign or a word */
static int search(void (*behind)(void))
{
    char q[16] = "";
    if(!popup_filename("Unit:", q, 14, behind)) return 0;
    uint16_t *c = malloc((NLIST + 1) * sizeof *c);
    if(!c) return 0;
    int n = 0;
    for(int want = 4; want > 0; want--) {
        for(int k = 0; k < NKIND; k++) {
            char const *s = kinds[k], *a;
            int l;
            while(next_name(&s, &a, &l)) { uint16_t u = unit_find(a, l); if(u && fits(u, q) == want) n = listed(c, n, u); }
        }
        for(int i = 0; i < NP; i++) for(int p = want > 2 ? 13 : 0; p >= 0; p--) {
            uint16_t u = (uint16_t)(p ? UNIT_TOK + 256 + 64 * (p - 1) + i : UNIT_TOK + i);
            if(fits(u, q) == want) n = listed(c, n, u);
        }
        for(int i = 0; i < NO; i++) if(!(rows_o[i].fl & UF_D) && (want > 1 || !(rows_o[i].fl & UF_X))) {
            uint16_t u = (uint16_t)(UNIT_TOK + UNIT_P + i);
            if(fits(u, q) == want) n = listed(c, n, u);
        }
        if(want == 2 && strlen(q) > 1) for(int i = 0; i < HS_NCONST; i++) if(word_starts(hs_const_name(const_order[i]), q)) n = listed(c, n, (uint16_t)(CONST_AT + const_order[i]));
    }
    int r = 0;
    if(n) r = pick_from("Search", c, n, behind);
    else popup_message("No unit has that name", NULL, behind);
    free(c);
    return r;
}

/* the list: 0: left */
enum { P_SEARCH = 1, P_TO = 2 };
static int pick(bool to, void (*behind)(void))
{
    int lit = 0;
    while(1) {
        popitem_t it[UNIT_RECENT + 3 + NKIND];
        lrow_t l[UNIT_RECENT];
        char kind[NKIND][26];
        int id[UNIT_RECENT + 3 + NKIND], n = 0;
        for(int i = 0; i < UNIT_RECENT; i++) if(unit_recent[i]) { unit_label(unit_recent[i], &l[i], &it[n]); id[n++] = unit_recent[i]; }
        it[n] = (popitem_t){ "Search", NULL, POP_CHEVRON };
        id[n++] = P_SEARCH;
        if(!to) { it[n] = (popitem_t){ "Convert to \xe6\x9e", NULL, POP_CHEVRON }; id[n++] = P_TO; }
        for(int k = 0; k < NKIND; k++) {
            int len = (int)strcspn(kinds[k], "|");
            memcpy(kind[k], kinds[k], len);
            kind[k][len] = 0;
            it[n] = (popitem_t){ kind[k], NULL, POP_CHEVRON };
            id[n++] = 16 + k;
        }
        if(!to) { it[n] = (popitem_t){ "Constants", NULL, POP_CHEVRON }; id[n++] = 16 + NKIND; }
        int r = popup_list_own(to ? "Convert to" : "Units", it, n, lit, behind), got = 0;
        if(r < 0) { if(popup_exit_key == K_HOME) quit = true; return 0; }
        lit = r;
        if(id[r] >= UNIT_TOK || id[r] == P_TO) return id[r];
        if(id[r] == P_SEARCH) got = search(behind);
        else {
            uint16_t c[HS_NCONST];
            int m = 0;
            if(id[r] == 16 + NKIND) for(; m < HS_NCONST; m++) c[m] = (uint16_t)(CONST_AT + const_order[m]);
            else {
                char const *s = kinds[id[r] - 16], *a;
                int len;
                while(next_name(&s, &a, &len)) if((c[m] = unit_find(a, len))) m++;
            }
            got = pick_from(it[r].label, c, m, behind);
        }
        if(got || quit) return got;
    }
}

bool units_pick(cursor_t *c, bool ans, void (*behind)(void))
{
    bool to = false;
    quit = false;
    unit_load();
    int r = pick(false, behind);
    if(r == P_TO) {
        to = true;
        r = pick(true, behind);
        if(!r) return quit;
        if(ans) m2_insert_char(c, TOK_ANS);
        m2_insert_char(c, 0xE69E);
    }
    if(r >= UNIT_TOK) {
        if(ans && !to) m2_insert_char(c, TOK_ANS);
        m2_insert_char(c, (uint16_t)r);
        unit_used((uint16_t)r);
    }
    else if(r) put_constant(c, r - CONST_AT);
    return quit;
}

//--- FORMAT ---------------------------------------------------------------------------

/* The fewest significant figures of the numbers with a unit (0: none): 0.050 has 2, 20 has 2 */
static int figures(expr_t const *e)
{
    int least = 0;
    for(int i = 0; e && i < e->n; ) {
        int n = 0, j = i;
        bool lead = true;
        for(; j < e->n && e->it[j].kind == IT_CHAR && ((e->it[j].code >= '0' && e->it[j].code <= '9') || e->it[j].code == '.'); j++) {
            int c = e->it[j].code;
            if(c == '.') continue;
            if(c != '0') lead = false;
            if(!lead) n++;
        }
        if(j == i) {
            expr_t const *in[4] = { e->it[i].a, e->it[i].b, e->it[i].c, e->it[i].d };
            for(int k = 0; k < 4 && e->it[i].kind != IT_POW; k++) { int m = figures(in[k]); if(m && (!least || m < least)) least = m; }
            i++;
            continue;
        }
        i = j;
        if(j + 2 < e->n && e->it[j].kind == IT_CHAR && e->it[j].code == 0xE6F4 && e->it[j + 2].kind == IT_POW) j += 3;
        else if(j < e->n && e->it[j].kind == IT_CHAR && (e->it[j].code == 0x0F || e->it[j].code == 0xE6FC))
            for(j++; j < e->n && e->it[j].kind == IT_CHAR && !unit_token(e->it[j].code) && (e->it[j].code >= 0xE500 || (e->it[j].code >= '0' && e->it[j].code <= '9') || e->it[j].code == 0x87); ) j++;
        if(n && j < e->n && e->it[j].kind == IT_CHAR && unit_token(e->it[j].code) && (!least || n < least)) least = n;
    }
    return least;
}

/* v to n figures, with its zeros: 3.0; 8.4x10^04 when its last figure is not in the units */
static void to_figures(double v, int n, char *out, int size)
{
    char f[8], t[32];
    if(n > 10) n = 10;
    snprintf(f, sizeof f, "%%.%de", n - 1);
    v *= 1 + 1e-14;                             /* (2.675 is 2.68 to 3) */
    snprintf(t, sizeof t, f, fabs(v));
    char *e = strchr(t, 'e');
    int x = e ? atoi(e + 1) : 0;
    char const *neg = v < 0 ? "\x87" : "";
    if(e) *e = 0;
    if(!v) snprintf(out, size, "0");
    else if(x < n && x > -3) {
        snprintf(f, sizeof f, "%%.%df", n - 1 - x);
        double r = strtod(t, NULL) * pow(10, x);
        snprintf(t, sizeof t, f, r);
        snprintf(out, size, "%s%s", neg, t);
    }
    else snprintf(out, size, "%s%s\xe6\xfc\xe6%c\xe5%c\xe5%c", neg, t, x < 0 ? 0xfe : 0xfd, 0xc0 + abs(x) / 10 % 10, 0xc0 + abs(x) % 10);
}

static void put_answer(expr_t *res, value_t v, int mode, unit_t const *u)
{
    m2_clear(res);
    ev_show(v, mode, res);
    cursor_t c = { res, res->n };
    put_unit(&c, u);
}

/* the unit c for a quantity of this kind: of a rise the rise's */
static int offer(unit_t *to, int n, unit_t u, int const *x, unit_t const *now)
{
    int y[6];
    dims(&u, y);
    if(n >= 20 || !u.n || memcmp(x, y, sizeof y)) return n;
    char a[34], b[34];
    if(now->n == 1 && now->e[0] == 1 && is_rise(now->c[0]) && u.n == 1) u.c[0] = rise_of(u.c[0]);
    ut_name(&u, a, sizeof a);
    if(!memcmp(&u, now, sizeof u)) return n;
    for(int i = -1; i < n; i++) {
        unit_t const *w = i < 0 ? now : &to[i];
        ut_name(w, b, sizeof b);
        if(!strcmp(a, b) && is_rise(w->c[0]) == is_rise(u.c[0])) return n;
    }
    to[n] = u;
    return n + 1;
}

void units_format(expr_t const *line, expr_t *res, value_t *val, bool *decimal, void (*behind)(void))
{
    enum { MAX = 24 };
    unit_t now, *to = calloc(MAX, sizeof *to);
    popitem_t *it = calloc(MAX + 2, sizeof *it);
    lrow_t *l = calloc(MAX + 2, sizeof *l);
    int x[6], n = 0, m = 0;
    ev_clear();
    if(!to || !it || !l || !unit_tail(res, &now)) goto out;
    dims(&now, x);
    bool dg = degrees(&now) != 0, plain_k = now.n == 1 && now.e[0] == 1 && now.c[0] == code("K");
    unit_t u;
    if(!dg) { si_unit(x, &u); n = offer(to, n, u, x, &now); }
    of_bases(x, &u, false);                     /* J: kg m2 s-2 */
    n = offer(to, n, u, x, &now);
    for(int k = 0; k < NKIND; k++) {
        char const *s = kinds[k], *a;
        int len;
        while(next_name(&s, &a, &len)) n = offer(to, n, (unit_t){ 1, { 1 }, { unit_find(a, len) } }, x, &now);
    }
    if(plain_k && n < MAX) to[n++] = (unit_t){ 1, { 1 }, { rise_of(code(DG "C")) } };
    it[m++] = (popitem_t){ "\x02" "0", NULL, 0 };
    int sf = figures(line);
    if(sf) {
        snprintf(l[1].label, sizeof l[1].label, sf == 1 ? "%d significant figure" : "%d significant figures", sf);
        to_figures(val->d, sf, l[1].value, sizeof l[1].value);
        it[m++] = (popitem_t){ l[1].label, l[1].value, 0 };
    }
    int first = m;
    value_t si = to_si(*val, &now, false);
    for(int i = 0; i < n; i++, m++) {
        ut_name(&to[i], l[m].label, sizeof l[m].label - 8);
        if(is_rise(to[i].c[0])) strcat(l[m].label, " (rise)");
        ev_num_text(from_si(si, &to[i], false).d, 7, '-', l[m].value, sizeof l[m].value);
        it[m] = (popitem_t){ l[m].label, l[m].value, 0 };
    }
    int r = popup_list_own("Convert to", it, m, 0, behind);
    if(r < 0) goto out;
    if(!r) { *decimal = !*decimal; put_answer(res, *val, *decimal ? 2 : 1, &now); }
    else if(r < first) {
        m2_clear(res);
        cursor_t c = { res, 0 };
        m2_insert_string(&c, l[1].value);
        put_unit(&c, &now);
        *decimal = true;
    }
    else {
        value_t v = from_si(si, &to[r - first], false);
        if(v.exact && !v.n) v.d = 0;
        else if(v.exact && v.n == 1 && v.t[0].s == 1 && !v.t[0].pi) v.d = (double)v.t[0].p / (double)v.t[0].q;
        *val = v;
        *decimal = true;
        put_answer(res, v, 2, &to[r - first]);
    }
out:
    free(to);
    free(it);
    free(l);
}
