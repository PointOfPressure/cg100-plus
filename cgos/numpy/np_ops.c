/* CG100+ (V210NUMPY): element by element, two arrays or one, and along an axis (np.h) */
#include "np.h"

//--- complex numbers ---------------------------------------------------------------------------

static cpx c_mul(cpx a, cpx b) { return (cpx){ a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re }; }
static cpx c_div(cpx a, cpx b)
{
    if(fabs(b.re) >= fabs(b.im)) {
        if(b.re == 0) return (cpx){ a.re / 0.0, a.im / 0.0 };
        double r = b.im / b.re, d = b.re + b.im * r;
        return (cpx){ (a.re + a.im * r) / d, (a.im - a.re * r) / d };
    }
    double r = b.re / b.im, d = b.re * r + b.im;
    return (cpx){ (a.re * r + a.im) / d, (a.im * r - a.re) / d };
}
static cpx c_exp(cpx a) { double e = exp(a.re); return a.im == 0 ? (cpx){ e, a.im } : (cpx){ e * cos(a.im), e * sin(a.im) }; }
static cpx c_log(cpx a) { return (cpx){ log(hypot(a.re, a.im)), atan2(a.im, a.re) }; }
static cpx c_sqrt(cpx a)
{
    if(a.re == 0 && a.im == 0) return (cpx){ 0, a.im };
    double t = sqrt((fabs(a.re) + hypot(a.re, a.im)) / 2);
    return a.re >= 0 ? (cpx){ t, a.im / (2 * t) } : (cpx){ fabs(a.im) / (2 * t), copysign(t, a.im) };
}
static cpx c_pow(cpx a, cpx b)
{
    if(b.re == 0 && b.im == 0) return (cpx){ 1, 0 };
    if(a.re == 0 && a.im == 0) return (cpx){ 0, 0 };
    if(b.im == 0 && b.re == floor(b.re) && fabs(b.re) <= 100) {
        int n = abs((int)b.re);
        cpx r = { 1, 0 };
        for(; n; n >>= 1, a = c_mul(a, a)) if(n & 1) r = c_mul(r, a);
        return b.re < 0 ? c_div((cpx){ 1, 0 }, r) : r;
    }
    return c_exp(c_mul(b, c_log(a)));
}

//--- two arrays ------------------------------------------------------------------------------------

static double f_mod(double a, double b)
{
    double m = fmod(a, b);
    if(b == 0) return m;
    if(m != 0) return (b < 0) != (m < 0) ? m + b : m;
    return copysign(0, b);
}
static double f_floor_div(double a, double b)
{
    if(b == 0) return a / b;
    double m = fmod(a, b), d = (a - m) / b;
    if(m != 0 && (b < 0) != (m < 0)) d -= 1;
    if(d == 0) return copysign(0, a / b);
    double f = floor(d);
    return d - f > 0.5 ? f + 1 : f;
}
static double f_pow(double a, double b) { return b == 2 ? a * a : b == 1 ? a : b == 0.5 ? sqrt(a) : b == -1 ? 1 / a : pow(a, b); }

#define EACH(E) for(int i = 0; i < n; i++) o[i] = (E); return;
static void run_i(int op, i64 const *a, i64 const *b, int n, i64 *o)
{
    typedef unsigned long long u64;
    switch(op) {
    case B_ADD: EACH((i64)((u64)a[i] + (u64)b[i]))
    case B_SUB: EACH((i64)((u64)a[i] - (u64)b[i]))
    case B_MUL: EACH((i64)((u64)a[i] * (u64)b[i]))
    case B_FDIV: EACH(b[i] == 0 ? 0 : b[i] == -1 ? (i64)-(u64)a[i] : a[i] / b[i] - (a[i] % b[i] != 0 && (a[i] < 0) != (b[i] < 0)))
    case B_MOD: EACH(b[i] == 0 || b[i] == -1 ? 0 : a[i] % b[i] + (a[i] % b[i] != 0 && (a[i] < 0) != (b[i] < 0) ? b[i] : 0))
    case B_POW:
        for(int i = 0; i < n; i++) {
            u64 r = 1, x = (u64)a[i];
            if(b[i] < 0) VALUE("Integers to negative integer powers are not allowed.");
            for(i64 e = b[i]; e; e >>= 1, x *= x) if(e & 1) r *= x;
            o[i] = (i64)r;
        }
        return;
    case B_MAX: EACH(a[i] > b[i] ? a[i] : b[i])
    case B_MIN: EACH(a[i] < b[i] ? a[i] : b[i])
    case B_LT: EACH(a[i] < b[i])
    case B_GT: EACH(a[i] > b[i])
    case B_EQ: EACH(a[i] == b[i])
    case B_LE: EACH(a[i] <= b[i])
    case B_GE: EACH(a[i] >= b[i])
    case B_NE: EACH(a[i] != b[i])
    case B_AND: EACH(a[i] & b[i])
    case B_OR: EACH(a[i] | b[i])
    case B_XOR: EACH(a[i] ^ b[i])
    case B_SHL: EACH(b[i] < 0 || b[i] > 63 ? 0 : (i64)((u64)a[i] << b[i]))
    case B_SHR: EACH(b[i] < 0 || b[i] > 63 ? (a[i] < 0 ? -1 : 0) : a[i] >> b[i])
    }
}
static void run_f(int op, double const *a, double const *b, int n, double *o)
{
    switch(op) {
    case B_ADD: EACH(a[i] + b[i])
    case B_SUB: EACH(a[i] - b[i])
    case B_MUL: EACH(a[i] * b[i])
    case B_DIV: EACH(a[i] / b[i])
    case B_FDIV: EACH(f_floor_div(a[i], b[i]))
    case B_MOD: EACH(f_mod(a[i], b[i]))
    case B_POW: EACH(f_pow(a[i], b[i]))
    case B_MAX: EACH(isnan(a[i]) || a[i] >= b[i] ? a[i] : b[i])
    case B_MIN: EACH(isnan(a[i]) || a[i] <= b[i] ? a[i] : b[i])
    case B_ATAN2: EACH(atan2(a[i], b[i]))
    }
}
/* comparisons answer in whole numbers */
static void run_fc(int op, double const *a, double const *b, int n, i64 *o)
{
    switch(op) {
    case B_LT: EACH(a[i] < b[i])
    case B_GT: EACH(a[i] > b[i])
    case B_EQ: EACH(a[i] == b[i])
    case B_LE: EACH(a[i] <= b[i])
    case B_GE: EACH(a[i] >= b[i])
    case B_NE: EACH(a[i] != b[i])
    }
}
static bool c_less(cpx a, cpx b) { return a.re < b.re || (a.re == b.re && a.im < b.im); }
static void run_c(int op, cpx const *a, cpx const *b, int n, cpx *o)
{
    switch(op) {
    case B_ADD: EACH(((cpx){ a[i].re + b[i].re, a[i].im + b[i].im }))
    case B_SUB: EACH(((cpx){ a[i].re - b[i].re, a[i].im - b[i].im }))
    case B_MUL: EACH(c_mul(a[i], b[i]))
    case B_DIV: EACH(c_div(a[i], b[i]))
    case B_POW: EACH(c_pow(a[i], b[i]))
    case B_MAX: EACH(c_less(a[i], b[i]) ? b[i] : a[i])
    case B_MIN: EACH(c_less(b[i], a[i]) ? b[i] : a[i])
    }
}
static void run_cc(int op, cpx const *a, cpx const *b, int n, i64 *o)
{
    #define EQ_ (a[i].re == b[i].re && a[i].im == b[i].im)
    #define T_(c) (c[i].re != 0 || c[i].im != 0)
    switch(op) {
    case B_LT: EACH(c_less(a[i], b[i]))
    case B_GT: EACH(c_less(b[i], a[i]))
    case B_EQ: EACH(EQ_)
    case B_LE: EACH(EQ_ || c_less(a[i], b[i]))
    case B_GE: EACH(EQ_ || c_less(b[i], a[i]))
    case B_NE: EACH(!EQ_)
    }
}

static char const *const b_name[] = { "add", "subtract", "multiply", "divide", "floor_divide", "remainder", "power", "maximum", "minimum", "less", "greater",
    "equal", "less_equal", "greater_equal", "not_equal", "bitwise_and", "bitwise_or", "bitwise_xor", "left_shift", "right_shift",
    "arctan2", };
static NORETURN void not_for(char const *name) { TYPE("ufunc '%s' not supported for the input types", name); }

/* the types: what both are reckoned in, and what comes out */
static int out_type(int *op, int dt, int *k)
{
    int o = *op;
    if(o >= B_LT && o <= B_NE) { *k = np_kind[dt]; return T_BOOL; }
    if(o == B_DIV || o == B_ATAN2) {
        if(np_kind[dt] == K_I) dt = T_F64;
        if(dt == T_C128 && o != B_DIV) not_for(b_name[o]);
    }
    else if(o >= B_AND) {
        if(np_kind[dt] != K_I) not_for(b_name[o]);
        if(dt == T_BOOL && o >= B_SHL) dt = T_I8;
    }
    else if(dt == T_BOOL) {
        if(o == B_ADD) *op = B_OR;
        else if(o == B_MUL) *op = B_AND;
        else if(o == B_SUB) TYPE("numpy boolean subtract, the '-' operator, is not supported, use the bitwise_xor, the '^' operator, or the logical_xor function instead.");
        else if(o < B_MAX) dt = T_I8;
    }
    else if(dt == T_C128 && (o == B_FDIV || o == B_MOD)) not_for(b_name[o]);
    *k = np_kind[dt];
    return dt;
}
static void run(int op, int k, bool truth, void const *a, void const *b, int n, void *o)
{
    if(k == K_I) run_i(op, a, b, n, o);
    else if(k == K_F) { if(truth) run_fc(op, a, b, n, o); else run_f(op, a, b, n, o); }
    else { if(truth) run_cc(op, a, b, n, o); else run_c(op, a, b, n, o); }
}
/* r: where it goes (a += b), or NULL: a new one */
static arr_t *both(int op, arr_t *a, arr_t *b, int dt, arr_t *r)
{
    int k, out = out_type(&op, dt, &k), sh[ND], nd;
    if(r) {
        if(np_kind[out] > np_kind[r->dt] || (r->dt == T_BOOL && out != T_BOOL))
            TYPE("Cannot cast ufunc '%s' output from dtype('%s') to dtype('%s') with casting rule 'same_kind'", b_name[op], mp_obj_str_get_str(mp_load_attr(MP_OBJ_FROM_PTR(&np_dtypes[0][out]), MP_QSTR_name)),
                mp_obj_str_get_str(mp_load_attr(MP_OBJ_FROM_PTR(&np_dtypes[0][r->dt]), MP_QSTR_name)));
        nd = r->nd;
        memcpy(sh, r->sh, sizeof sh);
        if(b->own == r->own && b->p != r->p) b = np_copy_as(b, -1);
    }
    else {
        nd = np_shapes(a, b, sh);
        r = np_new(out, nd, sh);
    }
    arr_t *x = np_stretch(a, nd, sh), *y = np_stretch(b, nd, sh);
    bool truth = out == T_BOOL && op >= B_LT && op <= B_NE;
    int ko = truth ? K_I : k, size = k == K_C ? 16 : 8, sizeo = ko == K_C ? 16 : 8;
    int native = k == K_I ? T_I64 : k == K_F ? T_F64 : T_C128, nativeo = ko == K_I ? T_I64 : ko == K_F ? T_F64 : T_C128;
    cpx bx[CH], by[CH], bo[CH];
    for(np_it_t t = np_it(nd, sh, 3, r, x, y); t.more; np_next(&t)) {
        bool dx = x->dt == native && t.s[1] == size, dy = y->dt == native && t.s[2] == size, dr = r->dt == nativeo && t.s[0] == sizeo;
        /* (the same number all along is read once) */
        if(!t.s[1]) np_load(x->dt, t.p[1], 0, t.n < CH ? t.n : CH, k, bx);
        if(!t.s[2]) np_load(y->dt, t.p[2], 0, t.n < CH ? t.n : CH, k, by);
        for(int i = 0; i < t.n; i += CH) {
            int n = t.n - i < CH ? t.n - i : CH;
            char *px = t.p[1] + (long)i * t.s[1], *py = t.p[2] + (long)i * t.s[2], *pr = t.p[0] + (long)i * t.s[0];
            if(!dx && t.s[1]) np_load(x->dt, px, t.s[1], n, k, bx);
            if(!dy && t.s[2]) np_load(y->dt, py, t.s[2], n, k, by);
            run(op, k, truth, dx ? (void *)px : bx, dy ? (void *)py : by, n, dr ? (void *)pr : bo);
            if(!dr) np_store(r->dt, pr, t.s[0], n, ko, bo);
            np_tick(n * 2);
        }
    }
    return r;
}
arr_t *np_bin(int op, arr_t *a, arr_t *b) { return both(op, a, b, np_promote(a->dt, b->dt), NULL); }

/* One of them may be a number of Python's: that takes the array's type, unless it is of a higher kind (2.5 with whole numbers) */
static mp_obj_t mixed(int op, mp_obj_t l, mp_obj_t r, arr_t *into)
{
    mp_obj_t o[2] = { l, r };
    int s[2] = { -1, -1 }, dt = -1;
    for(int i = 0; i < 2; i++) if(!IS_ARR(o[i])) {
        s[i] = np_scalar_dt(o[i]);
        if(s[i] < 0) {
            if(!mp_obj_is_type(o[i], &mp_type_list) && !mp_obj_is_type(o[i], &mp_type_tuple) && !mp_obj_is_type(o[i], &mp_type_range)) return MP_OBJ_NULL;
            o[i] = OBJ(np_array(o[i], -1));
        }
    }
    for(int i = 0; i < 2; i++) if(s[i] < 0) dt = dt < 0 ? ARR(o[i])->dt : np_promote(dt, ARR(o[i])->dt);
    int own = dt;
    if(dt < 0) dt = np_promote(s[0], s[1]);
    else for(int i = 0; i < 2; i++) if(s[i] >= 0) dt = s[i] == T_BOOL || (np_kind[s[i]] <= np_kind[dt] && dt != T_BOOL) ? dt : s[i];
    for(int i = 0; i < 2; i++) if(s[i] >= 0) {
        /* (a comparison takes a number of any size: 300 is more than each uint8) */
        bool as_is = own < 0 || dt != own || (op >= B_LT && op <= B_NE) || (op >= B_AND && np_kind[s[i]] == K_F);
        arr_t *x = np_new(as_is ? s[i] : dt, 0, NULL);
        np_set(x->dt, x->p, o[i]);
        o[i] = OBJ(x);
    }
    return np_ret(both(op, ARR(o[0]), ARR(o[1]), dt, into));
}
mp_obj_t np_binary(int op, mp_obj_t a, mp_obj_t b) { return mixed(op, a, b, NULL); }

mp_obj_t np_mp_binary(mp_binary_op_t op, mp_obj_t l, mp_obj_t r)
{
    static uint8_t const of[] = { B_OR, B_XOR, B_AND, B_SHL, B_SHR, B_ADD, B_SUB, B_MUL, 255, B_FDIV, B_DIV, B_MOD, B_POW };
    static uint8_t const cmp[] = { B_LT, B_GT, B_EQ, B_LE, B_GE, B_NE };
    if(op <= MP_BINARY_OP_NOT_EQUAL) return np_binary(cmp[op], l, r);
    arr_t *into = NULL;
    int o;
    if(op >= MP_BINARY_OP_INPLACE_OR && op <= MP_BINARY_OP_INPLACE_POWER) { o = op - MP_BINARY_OP_INPLACE_OR; into = ARR(l); }
    else if(op >= MP_BINARY_OP_OR && op <= MP_BINARY_OP_POWER) o = op - MP_BINARY_OP_OR;
    else if(op >= MP_BINARY_OP_REVERSE_OR && op <= MP_BINARY_OP_REVERSE_POWER) {
        o = op - MP_BINARY_OP_REVERSE_OR;
        mp_obj_t t = l; l = r; r = t;
    }
    else if(op == MP_BINARY_OP_CONTAINS) {
        mp_obj_t e = np_binary(B_EQ, l, r);
        if(e == MP_OBJ_NULL) return mp_const_false;
        return mp_obj_new_bool(!IS_ARR(e) ? e == mp_const_true : np_nonzero1(ARR(e))->n > 0);
    }
    else return MP_OBJ_NULL;
    if(of[o] == 255) {
        if(np_scalar_dt(l) >= 0 || np_scalar_dt(r) >= 0) VALUE("matmul: Input operand 1 does not have enough dimensions (a number: use *)");
        if((!IS_ARR(l) && !mp_obj_is_type(l, &mp_type_list)) || (!IS_ARR(r) && !mp_obj_is_type(r, &mp_type_list))) return MP_OBJ_NULL;
        return np_matmul(l, r);
    }
    if(into) { mp_obj_t e = mixed(of[o], l, r, into); return e == MP_OBJ_NULL ? e : OBJ(into); }
    return np_binary(of[o], l, r);
}

//--- one array ------------------------------------------------------------------------------------------

static void un_f(int op, double const *a, int n, double *o)
{
    static double (*const f[])(double) = { sin, cos, tan, asin, acos, atan, sinh, cosh, tanh, asinh, acosh, atanh, exp, expm1, log, log2, log10, sqrt };
    if(op >= U_SIN && op <= U_SQRT) { double (*g)(double) = f[op - U_SIN]; EACH(g(a[i])) }
    switch(op) {
    case U_NEG: EACH(-a[i])
    case U_POS: case U_REAL: EACH(a[i])
    case U_IMAG: EACH(0)
    case U_ABS: EACH(fabs(a[i]))
    case U_FLOOR: EACH(floor(a[i]))
    case U_CEIL: EACH(ceil(a[i]))
    case U_RINT: EACH(rint(a[i]))
    case U_DEG: EACH(a[i] * (180.0 / M_PI))
    case U_RAD: EACH(a[i] * (M_PI / 180.0))
    }
}
static void un_i(int op, i64 const *a, int n, i64 *o)
{
    switch(op) {
    case U_NEG: EACH((i64)-(unsigned long long)a[i])
    case U_ABS: EACH(a[i] < 0 ? (i64)-(unsigned long long)a[i] : a[i])
    case U_INVERT: EACH(~a[i])
    case U_IMAG: EACH(0)
    default: EACH(a[i])
    }
}
static void un_c(int op, cpx const *a, int n, cpx *o)
{
    switch(op) {
    case U_NEG: EACH(((cpx){ -a[i].re, -a[i].im }))
    case U_POS: EACH(a[i])
    case U_SIN: EACH(((cpx){ sin(a[i].re) * cosh(a[i].im), cos(a[i].re) * sinh(a[i].im) }))
    case U_COS: EACH(((cpx){ cos(a[i].re) * cosh(a[i].im), -sin(a[i].re) * sinh(a[i].im) }))
    case U_TAN: EACH(c_div((cpx){ sin(a[i].re) * cosh(a[i].im), cos(a[i].re) * sinh(a[i].im) }, (cpx){ cos(a[i].re) * cosh(a[i].im), -sin(a[i].re) * sinh(a[i].im) }))
    case U_SINH: EACH(((cpx){ sinh(a[i].re) * cos(a[i].im), cosh(a[i].re) * sin(a[i].im) }))
    case U_COSH: EACH(((cpx){ cosh(a[i].re) * cos(a[i].im), sinh(a[i].re) * sin(a[i].im) }))
    case U_EXP: EACH(c_exp(a[i]))
    case U_LOG: EACH(c_log(a[i]))
    case U_LOG10: EACH(c_div(c_log(a[i]), (cpx){ M_LN10, 0 }))
    case U_SQRT: EACH(c_sqrt(a[i]))
    case U_RINT: EACH(((cpx){ rint(a[i].re), rint(a[i].im) }))
    }
}
/* from complex to decimals */
static void un_cf(int op, cpx const *a, int n, double *o)
{
    if(op == U_ABS) { EACH(hypot(a[i].re, a[i].im)) }
    if(op == U_REAL) { EACH(a[i].re) }
    if(op == U_IMAG) { EACH(a[i].im) }
    EACH(atan2(a[i].im, a[i].re))
}
arr_t *np_un(int op, arr_t *a)
{
    int k = np_kind[a->dt], out = a->dt, ko;
    if(op >= U_LNOT && op <= U_ISFINITE) out = T_BOOL;
    else if(op >= U_FIRST_F) { if(k == K_I) out = T_F64; }
    else if(op == U_INVERT) { if(k != K_I) TYPE("ufunc 'invert' not supported for the input types"); if(out == T_BOOL) op = U_LNOT; }
    else if(out == T_BOOL && op == U_NEG) TYPE("The numpy boolean negative, the '-' operator, is not supported, use the '~' operator or the logical_not function instead.");
    if(k == K_C && (op == U_ABS || op == U_REAL || op == U_IMAG)) out = T_F64;
    else if(k == K_C && out != T_BOOL && !(strchr)((char const[]){ U_POS, U_NEG + 100, U_SIN, U_COS, U_TAN, U_SINH, U_COSH, U_EXP, U_LOG, U_LOG10, U_SQRT, U_RINT, 0 }, op ? op : 100))
        TYPE("this function is not available for complex numbers");
    int kr = out == T_BOOL ? k : k == K_C ? K_C : np_kind[out];      /* reckoned in */
    ko = np_kind[out];
    arr_t *r = np_like(a, out);
    int native = kr == K_I ? T_I64 : kr == K_F ? T_F64 : T_C128, size = kr == K_C ? 16 : 8;
    cpx ba[CH], bo[CH];
    int heavy = op >= U_FIRST_F ? 8 : 2;
    for(np_it_t t = np_it(a->nd, a->sh, 2, r, a, NULL); t.more; np_next(&t)) {
        bool da = a->dt == native && t.s[1] == size, dr = out == (ko == K_I ? T_I64 : ko == K_F ? T_F64 : T_C128) && t.s[0] == (ko == K_C ? 16 : 8);
        for(int i = 0; i < t.n; i += CH) {
            int n = t.n - i < CH ? t.n - i : CH;
            char *pa = t.p[1] + (long)i * t.s[1], *pr = t.p[0] + (long)i * t.s[0];
            if(!da) np_load(a->dt, pa, t.s[1], n, kr, ba);
            void *in = da ? (void *)pa : ba, *o_ = dr ? (void *)pr : bo;
            if(out == T_BOOL && op >= U_LNOT && op <= U_ISFINITE) {
                i64 *o = o_;
                if(kr == K_I) { i64 *v = in; for(int j = 0; j < n; j++) o[j] = op == U_LNOT ? !v[j] : op == U_ISFINITE; }
                else {
                    double *v = in;
                    int w = kr == K_C ? 2 : 1;
                    for(int j = 0; j < n; j++, v += w) {
                        double y = w == 2 ? v[1] : 0;
                        o[j] = op == U_LNOT ? *v == 0 && y == 0 : op == U_ISNAN ? isnan(*v) || isnan(y) : op == U_ISINF ? isinf(*v) || isinf(y) : isfinite(*v) && isfinite(y);
                    }
                }
            }
            else if(kr == K_I) un_i(op, in, n, o_);
            else if(kr == K_F) un_f(op, in, n, o_);
            else if(ko == K_F) un_cf(op, in, n, o_);
            else un_c(op, in, n, o_);
            if(!dr) np_store(out, pr, t.s[0], n, ko, o_);
            np_tick(n * heavy);
        }
    }
    return r;
}
mp_obj_t np_unary(int op, mp_obj_t a) { return np_ret(np_un(op, np_array(a, -1))); }

mp_obj_t np_mp_unary(mp_unary_op_t op, mp_obj_t o)
{
    arr_t *a = ARR(o);
    switch(op) {
    case MP_UNARY_OP_LEN: if(!a->nd) TYPE("len() of unsized object"); return MP_OBJ_NEW_SMALL_INT(a->sh[0]);
    case MP_UNARY_OP_BOOL:
        if(a->n != 1) VALUE(a->n ? "The truth value of an array with more than one element is ambiguous. Use a.any() or a.all()" : "The truth value of an empty array is ambiguous. Use array.size > 0 to check that an array is not empty.");
        return mp_obj_new_bool(np_nonzero1(a)->n);
    case MP_UNARY_OP_POSITIVE: return np_unary(U_POS, o);
    case MP_UNARY_OP_NEGATIVE: return np_unary(U_NEG, o);
    case MP_UNARY_OP_INVERT: return np_unary(U_INVERT, o);
    case MP_UNARY_OP_ABS: return np_unary(U_ABS, o);
    /* (only one with no dimension: 2.0 * a would take the array [3] for the number 3) */
    case MP_UNARY_OP_INT_MAYBE: return a->nd ? MP_OBJ_NULL : mp_obj_new_int_from_ll(np_i64(o));
    case MP_UNARY_OP_COMPLEX_MAYBE: return a->nd ? MP_OBJ_NULL : np_get(a->dt, a->p);
    case MP_UNARY_OP_FLOAT_MAYBE: return a->nd || a->dt == T_C128 ? MP_OBJ_NULL : mp_obj_new_float(np_f64(o));
    default: return MP_OBJ_NULL;
    }
}

//--- along an axis ----------------------------------------------------------------------------------------

arr_t *np_lines(arr_t *a, mp_obj_t axis, bool keep, int k, int outdt, int nout, np_line_t *fn, void *ctx)
{
    int ax, was = a->nd;
    bool all = !GIVEN(axis);
    if(!all && mp_obj_is_type(axis, &mp_type_tuple)) {
        size_t n;
        mp_obj_t *v;
        mp_obj_get_array(axis, &n, &v);
        if((int)n == a->nd) all = true;
        else if(n == 1) axis = v[0];
        else TYPE("axis: one of them, or all");
    }
    if(all) { a = np_reshape(a, 1, (int[]){ -1 + (a->n == 0) }); ax = 0; }
    else { if(!a->nd) a = np_reshape(a, 1, (int[]){ 1 }); ax = np_axis(axis, a->nd); }
    int n = a->sh[ax], sh[ND], wide = nout < 0 ? 1 : nout, size = k == K_C ? 16 : 8, ko = np_kind[outdt], sizeo = ko == K_C ? 16 : 8;
    memcpy(sh, a->sh, sizeof sh);
    sh[ax] = wide;
    arr_t *r = np_new(outdt, a->nd, sh);
    /* the axis goes last in both, and each line is worked on in one piece */
    arr_t from = *a, to = *r;
    int sa = a->st[ax], sr = r->st[ax];
    from.nd = to.nd = 0;
    for(int i = 0; i < a->nd; i++) if(i != ax) {
        from.sh[from.nd] = to.sh[to.nd] = a->sh[i];
        from.st[from.nd++] = a->st[i];
        to.st[to.nd++] = r->st[i];
    }
    bool direct = sa == size && a->dt == (k == K_I ? T_I64 : k == K_F ? T_F64 : T_C128) && !(ctx == (void *)1);
    void *line = direct ? NULL : m_malloc((size_t)(n + 1) * size), *out = m_malloc((size_t)(wide + 1) * sizeo);
    if(r->n) for(np_it_t t = np_it(from.nd, from.sh, 2, &from, &to, NULL); t.more; np_next(&t))
        for(int i = 0; i < t.n; i++) {
            char *p = t.p[0] + (long)i * t.s[0];
            if(!direct) np_load(a->dt, p, sa, n, k, line);
            fn(direct ? p : line, n, out, ctx);
            np_store(outdt, t.p[1] + (long)i * t.s[1], sr, wide, ko, out);
            np_tick(n);
        }
    if(nout < 0) {
        if(!keep) return np_at(r, ax, 0);
        if(all) { int one[ND] = { 1, 1, 1, 1 }; return np_reshape(r, was, one); }
    }
    return r;
}

/* as numpy adds: in halves, so that a long sum loses as little */
double np_sum(double const *p, int n)
{
    if(n < 8) { double s = n ? p[0] : 0; for(int i = 1; i < n; i++) s += p[i]; return s; }
    if(n <= 128) {
        double r[8];
        int i = 8;
        memcpy(r, p, sizeof r);
        for(; i < n - n % 8; i += 8) for(int j = 0; j < 8; j++) r[j] += p[i + j];
        double s = ((r[0] + r[1]) + (r[2] + r[3])) + ((r[4] + r[5]) + (r[6] + r[7]));
        for(; i < n; i++) s += p[i];
        return s;
    }
    int h = n / 2;
    h -= h % 8;
    return np_sum(p, h) + np_sum(p + h, n - h);
}
typedef struct { int what, ddof; double q; } red_t;
enum { R_SUM, R_PROD, R_MEAN, R_VAR, R_STD, R_MIN, R_MAX, R_ARGMIN, R_ARGMAX, R_ANY, R_ALL, R_DIFF, R_QUANT, R_SORT, R_ARGSORT };

static void red_i(void *in, int n, void *out, void *ctx)
{
    red_t *c = ctx;
    i64 *a = in, *o = out, s = c->what == R_PROD || c->what == R_ALL;
    int at = 0;
    switch(c->what) {
    case R_SUM: for(int i = 0; i < n; i++) s += a[i]; break;
    case R_PROD: for(int i = 0; i < n; i++) s *= a[i]; break;
    case R_DIFF: for(int i = 0; i + 1 < n; i++) o[i] = a[i + 1] - a[i]; return;
    case R_ANY: for(int i = 0; i < n && !s; i++) s = a[i] != 0; break;
    case R_ALL: for(int i = 0; i < n && s; i++) s = a[i] != 0; break;
    case R_MIN: case R_ARGMIN: for(int i = 1; i < n; i++) if(a[i] < a[at]) at = i; s = c->what == R_MIN ? a[at] : at; break;
    case R_MAX: case R_ARGMAX: for(int i = 1; i < n; i++) if(a[i] > a[at]) at = i; s = c->what == R_MAX ? a[at] : at; break;
    }
    o[0] = s;
}
static void red_f(void *in, int n, void *out, void *ctx)
{
    red_t *c = ctx;
    double *a = in, *o = out, s = 1;
    int at = 0;
    switch(c->what) {
    case R_SUM: s = np_sum(a, n); break;
    case R_PROD: for(int i = 0; i < n; i++) s *= a[i]; break;
    case R_MEAN: s = np_sum(a, n) / n; break;
    case R_VAR: case R_STD: {
        double m = np_sum(a, n) / n, *d = m_new(double, n + 1);
        for(int i = 0; i < n; i++) { double e = a[i] - m; d[i] = e * e; }
        s = n - c->ddof > 0 ? np_sum(d, n) / (n - c->ddof) : np_sum(d, n) / 0.0;
        m_del(double, d, n + 1);
        if(c->what == R_STD) s = sqrt(s);
        break;
    }
    case R_DIFF: for(int i = 0; i + 1 < n; i++) o[i] = a[i + 1] - a[i]; return;
    case R_MIN: case R_ARGMIN: for(int i = 1; i < n && !isnan(a[at]); i++) if(a[i] < a[at] || isnan(a[i])) at = i; break;
    case R_MAX: case R_ARGMAX: for(int i = 1; i < n && !isnan(a[at]); i++) if(a[i] > a[at] || isnan(a[i])) at = i; break;
    case R_QUANT: {
        double *b = m_new(double, n + 1);
        memcpy(b, a, n * sizeof *b);
        np_sort_line(K_F, b, n, NULL);
        double x = c->q * (n - 1), f = floor(x);
        int i = (int)f, j = i + 1 < n ? i + 1 : i;
        /* (as numpy's lerp: from the nearer end) */
        double d = b[j] - b[i], t = x - f;
        s = isnan(b[n - 1]) ? NAN : t >= 0.5 ? b[j] - d * (1 - t) : b[i] + d * t;
        m_del(double, b, n + 1);
        break;
    }
    }
    if(c->what == R_MIN || c->what == R_MAX) s = a[at];
    else if(c->what == R_ARGMIN || c->what == R_ARGMAX) { *(i64 *)out = at; return; }
    o[0] = s;
}
static void red_c(void *in, int n, void *out, void *ctx)
{
    red_t *c = ctx;
    cpx *a = in, *o = out, s = { c->what == R_PROD, 0 };
    for(int i = 0; i < n; i++) {
        if(c->what == R_PROD) s = c_mul(s, a[i]);
        else { s.re += a[i].re; s.im += a[i].im; }
    }
    if(c->what == R_DIFF) { for(int i = 0; i + 1 < n; i++) o[i] = (cpx){ a[i + 1].re - a[i].re, a[i + 1].im - a[i].im }; return; }
    if(c->what == R_MEAN) { s.re /= n; s.im /= n; }
    o[0] = s;
}

/* sorted and stable; not-a-number goes last. By halves, short pieces by putting each in its place */
static bool before(int k, void const *v, int a, int b)
{
    if(k == K_I) return ((i64 const *)v)[a] < ((i64 const *)v)[b];
    if(k == K_F) { double x = ((double const *)v)[a], y = ((double const *)v)[b]; return x < y || (isnan(y) && !isnan(x)); }
    return c_less(((cpx const *)v)[a], ((cpx const *)v)[b]);
}
static void sort_part(int k, void const *v, int *o, int *t, int n)
{
    if(n <= 12) {
        for(int i = 1; i < n; i++) {
            int x = o[i], j = i;
            for(; j > 0 && before(k, v, x, o[j - 1]); j--) o[j] = o[j - 1];
            o[j] = x;
        }
        return;
    }
    int h = n / 2, i = 0, j = h, q = 0;
    sort_part(k, v, o, t, h);
    sort_part(k, v, o + h, t, n - h);
    if(!before(k, v, o[h], o[h - 1])) return;
    memcpy(t, o, h * sizeof *t);
    while(i < h) o[q++] = j < n && before(k, v, o[j], t[i]) ? o[j++] : t[i++];
    np_tick(n);
}
void np_sort_line(int k, void *v, int n, int *order)
{
    int *o = order ? order : m_new(int, n + 1), *t = m_new(int, n / 2 + 1);
    for(int i = 0; i < n; i++) o[i] = i;
    sort_part(k, v, o, t, n);
    m_del(int, t, n / 2 + 1);
    if(order) return;
    if(k == K_C) { cpx *a = v, *c = m_new(cpx, n + 1); memcpy(c, a, n * sizeof *c); for(int i = 0; i < n; i++) a[i] = c[o[i]]; m_del(cpx, c, n + 1); }
    else { i64 *a = v, *c = m_new(i64, n + 1); memcpy(c, a, n * sizeof *c); for(int i = 0; i < n; i++) a[i] = c[o[i]]; m_del(i64, c, n + 1); }
    m_del(int, o, n + 1);
}
typedef struct { int k; bool arg; } sort_t_;
static void sort_line(void *in, int n, void *out, void *ctx)
{
    sort_t_ *s = ctx;
    if(s->arg) {
        int *o = m_new(int, n + 1);
        np_sort_line(s->k, in, n, o);
        for(int i = 0; i < n; i++) ((i64 *)out)[i] = o[i];
        m_del(int, o, n + 1);
        return;
    }
    memcpy(out, in, (size_t)n * (s->k == K_C ? 16 : 8));
    np_sort_line(s->k, out, n, NULL);
}

static int last_axis(mp_obj_t *axis, arr_t *a)
{
    if(*axis == MP_OBJ_NULL) *axis = MP_OBJ_NEW_SMALL_INT(-1);
    return *axis == mp_const_none ? a->n : a->nd ? a->sh[np_axis(*axis, a->nd)] : 1;
}
static mp_obj_t reduce(int what, mp_obj_t *q, mp_obj_t axis, mp_obj_t dtype, mp_obj_t keep, int ddof, double quant)
{
    static char const *const name[] = { "add", "multiply", "mean", "var", "std", "minimum", "maximum", "argmin", "argmax" };
    arr_t *a = np_array(q[0], -1);
    int k = np_kind[a->dt], out = a->dt, nout = -1, dt = DT(dtype);
    if(dt >= 0) { a = np_array(OBJ(a), dt); k = np_kind[dt]; out = dt; }
    red_t c = { what, ddof, quant };
    bool line = what == R_DIFF;
    if(what == R_MEAN || what == R_VAR || what == R_STD || what == R_QUANT) { if(k == K_I) { k = K_F; out = T_F64; } }
    else if(what == R_ANY || what == R_ALL) { a = np_un(U_LNOT, np_un(U_LNOT, a)); k = K_I; out = T_BOOL; }
    else if(what == R_ARGMIN || what == R_ARGMAX) out = T_I64;
    else if(k == K_I && dt < 0 && what != R_MIN && what != R_MAX && what != R_DIFF) out = T_I64;
    if(k == K_C && what != R_SUM && what != R_PROD && what != R_MEAN && !line) TYPE("this function is not available for complex numbers");
    if(line) {
        nout = last_axis(&axis, a) - 1;
        if(nout < 0) nout = 0;
    }
    else if(!a->n && what >= R_MIN && what != R_ANY && what != R_ALL) {
        if(what == R_ARGMIN || what == R_ARGMAX) VALUE("attempt to get %s of an empty sequence", name[what]);
        if(what != R_QUANT) VALUE("zero-size array to reduction operation %s which has no identity", name[what]);
    }
    return np_ret(np_lines(a, axis, YES(keep, false), k, out, nout, k == K_I ? red_i : k == K_F ? red_f : red_c, &c));
}
#define RED(id, qn, what) NPF(id, qn, 1, NPQ(a), NPQ(axis), NPQ(dtype), NPQ(keepdims)) { return reduce(what, a, a[1], a[2], a[3], 0, 0); }
#define RED2(id, qn, what) NPF(id, qn, 1, NPQ(a), NPQ(axis), NPQ(keepdims)) { return reduce(what, a, a[1], MP_OBJ_NULL, a[2], 0, 0); }
#define VAR(id, qn, what) NPF(id, qn, 1, NPQ(a), NPQ(axis), NPQ(dtype), NPQ(ddof), NPQ(keepdims)) { return reduce(what, a, a[1], a[2], a[4], GIVEN(a[3]) ? mp_obj_get_int(a[3]) : 0, 0); }
RED(sum, NPQ(sum), R_SUM)
RED(prod, NPQ(prod), R_PROD)
RED(mean, NPQ(mean), R_MEAN)
VAR(var, NPQ(var), R_VAR)
VAR(std, NPQ(std), R_STD)
RED2(min, NPQ(min), R_MIN)
RED2(max, NPQ(max), R_MAX)
RED2(argmin, NPQ(argmin), R_ARGMIN)
RED2(argmax, NPQ(argmax), R_ARGMAX)
RED2(any, NPQ(any), R_ANY)
RED2(all, NPQ(all), R_ALL)
NPF(median, NPQ(median), 1, NPQ(a), NPQ(axis), NPQ(keepdims)) { return reduce(R_QUANT, a, a[1], MP_OBJ_NULL, a[2], 0, 0.5); }
NPF(diff, NPQ(diff), 1, NPQ(a), NPQ(n), NPQ(axis))
{
    int n = GIVEN(a[1]) ? np_len(a[1]) : 1;
    mp_obj_t o = OBJ(np_array(a[0], -1));
    if(!ARR(o)->nd) VALUE("diff requires input that is at least one dimensional");
    if(a[2] == MP_OBJ_NULL) a[2] = MP_OBJ_NEW_SMALL_INT(-1);
    while(n-- > 0) o = ARR(o)->dt == T_BOOL ? reduce(R_DIFF, &o, a[2], MP_OBJ_FROM_PTR(&np_dtypes[0][T_I64]), MP_OBJ_NULL, 0, 0) : reduce(R_DIFF, &o, a[2], MP_OBJ_NULL, MP_OBJ_NULL, 0, 0);
    return o;
}

static arr_t *sorted(arr_t *a, mp_obj_t axis, bool arg)
{
    if(!a->nd) np_no(&mp_type_ValueError, "axis -1 is out of bounds for array of dimension 0");
    int n = last_axis(&axis, a);
    sort_t_ s = { np_kind[a->dt], arg };
    return np_lines(a, axis, false, s.k, arg ? T_I64 : a->dt, n, sort_line, &s);
}
NPF(sort, NPQ(sort), 1, NPQ(a), NPQ(axis), NPQ(kind)) { return OBJ(sorted(np_array(a[0], -1), a[1], false)); }
NPF(argsort, NPQ(argsort), 1, NPQ(a), NPQ(axis), NPQ(kind)) { return OBJ(sorted(np_array(a[0], -1), a[1], true)); }
NPF(m_sort, NPQ(sort), 1, NPQ(a), NPQ(axis), NPQ(kind)) { np_put(ARR(a[0]), sorted(ARR(a[0]), a[1], false)); return mp_const_none; }
