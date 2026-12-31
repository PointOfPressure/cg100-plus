/* V210FORMS: one way to talk to a form (formio.h). Here: which engine a call goes to, the text of a value as an expression, and what an
   engine finds while such a call is at work. What each engine does with the calls is at the end of its own file. */
#include "formio.h"
#include "os.h"
#include "eval.h"
#include <ctype.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

bool fio_on;
expr_t *fio_typed;
char const *fio_text;
char fio_err[3][80];
int fio_err_field = -1;
static int now = -1, now_id = -1;       /* the engine that has a form open, and the form */
static bool only_read;                  /* FIO_HERE */
static bool solved;                     /* the answers are of the values as they are now: after a refusal there are none, whatever an engine had begun */
static uint8_t keys_given;

//--- Calls --------------------------------------------------------------------------------------------

static int call(int engine, int op, fio_arg_t *q)
{
    bool const was = fio_on;
    fio_on = op != FIO_SHOW_;
    keys_given = 0;
    int r = engine == FIO_SCI ? sci_io(op, q) : engine == FIO_EQX ? xq_io(op, q) : engine == FIO_FORMULA ? xf_io(op, q) : engine == FIO_CS ? cs_io(op, q) : 0;
    fio_on = was;
    return r;
}
static void no_error(void) { memset(fio_err, 0, sizeof fio_err); fio_err_field = -1; }

int fio_count(int engine) { return call(engine, FIO_COUNT_, NULL); }
bool fio_title(int id, char *t, int size)
{
    t[0] = 0;
    return FIO_N(id) < fio_count(FIO_ENGINE(id)) && call(FIO_ENGINE(id), FIO_TITLE_, &(fio_arg_t){ .i = FIO_N(id), .t = t, .size = size }) && t[0];
}
bool fio_show(int id) { fio_close(); return call(FIO_ENGINE(id), FIO_SHOW_, &(fio_arg_t){ .i = FIO_N(id) }); }

bool fio_open(int id, int how)
{
    fio_close();
    no_error();
    if(id < 0 || FIO_ENGINE(id) >= FIO_ENGINES) return false;
    int const n = call(FIO_ENGINE(id), FIO_OPEN_, &(fio_arg_t){ .i = FIO_N(id), .k = how });
    if(!n) return false;
    now = FIO_ENGINE(id);
    now_id = FIO_ID(now, n - 1);
    solved = only_read = how == FIO_HERE;
    return true;
}
void fio_close(void)
{
    int const e = now;
    now = -1;
    fio_keep(NULL);
    if(e >= 0) call(e, FIO_CLOSE_, NULL);
}
int fio_id(void) { return now < 0 ? -1 : now_id; }
static int ask(int op, fio_arg_t *q) { return now < 0 ? 0 : call(now, op, q); }
static int change(int op, fio_arg_t *q) { no_error(); solved = only_read; return now < 0 || only_read ? 0 : call(now, op, q); }

int fio_fields(void) { return ask(FIO_FIELDS_, NULL); }
bool fio_field(int i, fio_field_t *f)
{
    memset(f, 0, sizeof *f);
    f->lo = f->hi = NAN;
    if(i < 0 || i >= fio_fields() || !ask(FIO_FIELD_, &(fio_arg_t){ .i = i, .p = f })) return false;
    if(isnan(f->lo)) fio_usual_range(now_id, i, &f->lo, &f->hi);
    return true;
}
static bool words(int op, int i, int k, char *t, int size)
{
    fio_field_t f;
    t[0] = 0;
    return fio_field(i, &f) && k >= 0 && k < (op == FIO_OPTION_ ? f.options : f.units) && ask(op, &(fio_arg_t){ .i = i, .k = k, .t = t, .size = size });
}
bool fio_option(int i, int k, char *t, int size) { return words(FIO_OPTION_, i, k, t, size); }
bool fio_unit(int i, int k, char *t, int size) { return words(FIO_UNIT_, i, k, t, size); }
bool fio_set(int i, char const *text) { return i >= 0 && i < fio_fields() && change(FIO_SET_, &(fio_arg_t){ .i = i, .s = text }); }
bool fio_set_unit(int i, int k)
{
    fio_field_t f;
    return fio_field(i, &f) && k >= 0 && k < f.units && change(FIO_SET_UNIT_, &(fio_arg_t){ .i = i, .k = k });
}
bool fio_get(int i, char *t, int size) { t[0] = 0; return i >= 0 && i < fio_fields() && ask(FIO_GET_, &(fio_arg_t){ .i = i, .t = t, .size = size }); }

bool fio_solve(void) { return (solved = change(FIO_SOLVE_, NULL)); }
int fio_answers(void) { return solved ? ask(FIO_ANSWERS_, NULL) : 0; }
bool fio_answer(int i, fio_answer_t *a)
{
    memset(a, 0, sizeof *a);
    a->v = NAN;
    return i >= 0 && i < fio_answers() && ask(FIO_ANSWER_, &(fio_arg_t){ .i = i, .p = a });
}
int fio_lines(void) { return !solved ? 0 : ask(FIO_LINES_, NULL); }
bool fio_line(int i, fio_line_t *l)
{
    memset(l, 0, sizeof *l);
    return i >= 0 && i < fio_lines() && ask(FIO_LINE_, &(fio_arg_t){ .i = i, .p = l });
}

//--- What an engine finds while a call is at work ---------------------------------------------------------

int fio_key(void) { return keys_given++ ? (keys_given = 1, K_BACK) : K_EXE; }

void fio_said(char const *l1, char const *l2, char const *l3)
{
    if(fio_err[0][0]) return;           /* (the first thing said is the reason) */
    char const *const l[3] = { l1, l2, l3 };
    for(int i = 0; i < 3; i++) fio_casio(l[i] ? l[i] : "", fio_err[i], sizeof fio_err[i]);
}

/* the bytes of the character at s */
static int char_bytes(char const *s) { uint8_t const c = (uint8_t)*s; return (c == 0xe5 || c == 0xe6 || c == 0xe7 || c == 0x7f) && s[1] ? 2 : 1; }
void fio_casio(char const *t, char *out, int size)
{
    int n = 0;
    while(t[n] && n + char_bytes(t + n) < size) n += char_bytes(t + n);
    memmove(out, t, n);
    out[n] = 0;
}

int fio_pick(char const *text, int n, char const *(*word)(int k))
{
    char *end;
    if(text[0] == '#') {
        long k = strtol(text + 1, &end, 10);
        if(end > text + 1 && !*end && k >= 0 && k < n) return (int)k;
    }
    else for(int k = 0; k < n; k++) if(!strcmp(text, word(k))) return k;
    fio_said("That is not a choice", NULL, NULL);
    return -1;
}

static expr_t *kept;
expr_t const *fio_keep(expr_t *e) { m2_free(kept); return kept = e; }

/* a row that is one line, "E(X)=2.1" or "(b) a=1.2 m/s": where its value starts, after the one = that is in no bracket; 0: it has none, or more */
static int split(expr_t const *e)
{
    int at = 0, deep = 0;
    for(int i = 0; i < e->n; i++) {
        if(e->it[i].kind != IT_CHAR) continue;
        int const c = e->it[i].code;
        if(m2_opens(c)) deep++;
        else if(c == ')') deep--;
        else if(!deep && (c == '<' || c == '>' || c == 0x10 || c == 0x12)) return 0;
        else if(c == '=' && !deep) { if(at) return 0; at = i + 1; }
    }
    return at < e->n ? at : 0;
}
static double value_of(expr_t const *e)
{
    char t[200];
    double v;
    m2_to_ascii(e, t, sizeof t);
    return !m2_ascii_cut && !ev_letters(t) && !strpbrk(t, "=,?") && ev_value(t, &v) ? v : NAN;
}
/* named: it has its name already, e is the value alone; else its name is looked for in it */
void fio_row(fio_answer_t *o, expr_t const *e, expr_t const *dec, bool named)
{
    int const at = named ? 0 : split(e);
    if(at) {
        char t[96];
        expr_t *n = m2_copy_range(e, 0, at);
        if(n) { m2_to_linear(n, t, sizeof t); fio_casio(t, o->name, sizeof o->name); }
        m2_free(n);
        e = fio_keep(m2_copy_range(e, at, e->n));
        if(!e) return;
    }
    o->e = e;
    o->dec = dec;
    m2_to_linear(e, o->text, sizeof o->text);
    if(named || at) o->v = value_of(dec && !at ? dec : e);
    if(at && isnan(o->v)) {                     /* a number and its unit, 1.2 m/s */
        int const n = (int)strspn(o->text, "\x87-0123456789.");
        if(n && o->text[n] == ' ' && !strpbrk(o->text + n, "=,")) {
            fio_casio(o->text + n + 1, o->unit, sizeof o->unit);
            o->text[n] = 0;
            if((uint8_t)o->text[0] == 0x87) o->text[0] = '-';
            o->v = strtod(o->text, NULL);
        }
    }
}

//--- A value's text as an expression: m2_to_ascii the other way round ---------------------------------------

static bool parse(char const **s, cursor_t *c, int deep, bool slot);
/* what is in brackets, without them: *s is after the first, and then after the last. slot: a function's, that ends at a comma too */
static bool inside(char const **s, cursor_t *c, int deep, char end, bool slot)
{
    if(!parse(s, c, deep + 1, slot) || **s != end) return false;
    ++*s;
    return true;
}
/* one thing to raise to, or to divide by: a bracket, a number, a letter, a function */
static bool operand(char const **s, cursor_t *c, int deep);
static bool one_fraction(expr_t const *e) { return e->n == 1 && e->it[0].kind == IT_FRAC; }

typedef struct { char const *w; uint8_t kind, slots; uint16_t code; } word_t;
static word_t const word[] = {          /* (one that starts another comes after it) */
    { "asin(", IT_CHAR, 0, TOK_ASIN }, { "acos(", IT_CHAR, 0, TOK_ACOS }, { "atan(", IT_CHAR, 0, TOK_ATAN },
    { "sin(", IT_CHAR, 0, TOK_SIN }, { "cos(", IT_CHAR, 0, TOK_COS }, { "tan(", IT_CHAR, 0, TOK_TAN },
    { "log(", IT_CHAR, 0, TOK_LOG }, { "ln(", IT_CHAR, 0, TOK_LN },
    { "sqrt(", IT_SQRT, 1, 0 }, { "root(", IT_NROOT, 2, 0 }, { "logb(", IT_LOGB, 2, 0 }, { "abs(", IT_ABS, 1, 0 },
    { "integ(", IT_INTEG, 3, 0 }, { "deriv(", IT_DERIV, 2, 0 }, { "sigma(", IT_SUM, 4, 0 },
    { "Ans", IT_CHAR, 0, TOK_ANS }, { "theta", IT_CHAR, 0, 0xE647 }, { "pi", IT_CHAR, 0, 0xE64F },
};
static bool letters(char const **s, cursor_t *c, int deep)
{
    for(unsigned k = 0; k < sizeof word / sizeof *word; k++) {
        int const n = (int)strlen(word[k].w);
        if(strncmp(*s, word[k].w, n)) continue;
        *s += n;
        if(word[k].kind == IT_CHAR) {
            m2_insert_char(c, word[k].code);
            if(word[k].w[n - 1] != '(') return true;
            if(!inside(s, c, deep, ')', false)) return false;
            m2_insert_char(c, ')');
            return true;
        }
        m2_insert_template(c, word[k].kind);
        for(int i = 0; i < word[k].slots; i++) {
            if(!inside(s, c, deep, i == word[k].slots - 1 ? ')' : ',', true)) return false;
            m2_right(c);
        }
        return true;
    }
    /* (typed from CATALOG letter by letter, and never a product of them) */
    static char const *const name[] = { "sinh", "cosh", "tanh", "sech", "cosech", "coth", "sec", "cosec", "cot", "Conjg", "Arg", "Abs", "ReP", "ImP", "Intg", "Int", "Frac", "RndFix", "Rnd", "Not", "Pol", "Rec" };
    static char const *const none[] = { "exp(", "max(", "min(", "arc", "arsinh(", "arcosh(", "artanh(" };
    bool const inv = !strncmp(*s, "asinh(", 6) || !strncmp(*s, "acosh(", 6) || !strncmp(*s, "atanh(", 6);
    for(unsigned k = 0; k < sizeof name / sizeof *name; k++) {
        int n = (int)strlen(name[k]);
        char const *p = *s + inv;
        if(strncmp(p, name[k], n)) continue;
        if(!inv && !strncmp(p + n, "^(-1)(", 6)) { m2_insert_string(c, name[k]); m2_insert_string(c, "\xe5\xca("); n += 5; }      /* (as m2_to_ascii writes it) */
        else if(inv || !strncmp(p + n, "\xe5\xca(", 3)) { p += inv ? 0 : 2; m2_insert_string(c, name[k]); m2_insert_string(c, "\xe5\xca("); }
        else if(p[n] == '(') { m2_insert_string(c, name[k]); m2_insert_char(c, '('); }
        else continue;
        *s = p + n + 1;
        if(!inside(s, c, deep, ')', false)) return false;
        m2_insert_char(c, ')');
        return true;
    }
    for(unsigned k = 0; k < sizeof none / sizeof *none; k++) if(!strncmp(*s, none[k], strlen(none[k]))) return false;
    char const l = *(*s)++;
    m2_insert_char(c, l == 'x' ? 0x90 : l == 'e' ? 'e' : l == 'i' ? 0x7F50 : (uint16_t)toupper((unsigned char)l));
    return true;
}
static void digits(char const **s, cursor_t *c)
{
    while(isdigit((unsigned char)**s) || **s == '.') m2_insert_char(c, (uint8_t)*(*s)++);
    char const *e = *s;
    if(*e != 'E' || !isdigit((unsigned char)e[strchr("+-~", e[1]) && e[1] ? 2 : 1])) return;
    m2_insert_string(c, "\xe6\xf4\xe6\xf5");         /* x10 and its box, as the key types it */
    m2_insert_template(c, IT_POW);
    if(!isdigit((unsigned char)*++e) && *e++ != '+') m2_insert_char(c, 0x87);
    while(isdigit((unsigned char)*e)) m2_insert_char(c, (uint8_t)*e++);
    m2_right(c);
    *s = e;
}
static bool operand(char const **s, cursor_t *c, int deep)
{
    if(**s == '(') { ++*s; return inside(s, c, deep, ')', false); }
    if(**s == '-' || **s == '~') { m2_insert_char(c, **s == '-' ? '-' : 0x87); ++*s; }
    if(isdigit((unsigned char)**s) || **s == '.') { digits(s, c); return true; }
    return isalpha((unsigned char)**s) && letters(s, c, deep);
}
/* a fraction's top typed in brackets needs none */
static void strip(expr_t *e)
{
    int d = 0;
    if(e->n < 3 || e->it[0].kind != IT_CHAR || e->it[0].code != '(') return;
    for(int i = 0; i < e->n; i++) {
        if(e->it[i].kind != IT_CHAR) continue;
        d += m2_opens(e->it[i].code) ? 1 : e->it[i].code == ')' ? -1 : 0;
        if(!d && i < e->n - 1) return;
    }
    if(d) return;
    m2_delete_range(e, e->n - 1, e->n);
    m2_delete_range(e, 0, 1);
}
/* the small raised digit or minus at s, or 0 */
static int raised(char const *s)
{
    uint8_t const c = (uint8_t)s[0] == 0xe5 ? (uint8_t)s[1] : 0;
    return c >= 0xc0 && c <= 0xc9 ? '0' + c - 0xc0 : c == 0xcc ? '-' : 0;
}
/* up to a bracket (or in a slot a comma) that isn't its own, or the end */
static bool parse(char const **s, cursor_t *c, int deep, bool slot)
{
    static struct { char const *a; uint16_t code; } const sign[] = {
        { "<=", 0x10 }, { ">=", 0x12 }, { "<>", 0x11 }, { "*", 0xA9 }, { "~", 0x87 }, { "+", '+' }, { "-", '-' }, { "=", '=' }, { "<", '<' }, { ">", '>' }, { ":", ':' }, { "!", '!' } };
    if(deep > 12) return false;
    while(**s && **s != ')') {
        char const ch = **s;
        if(ch == ',' && slot) return true;
        if(ch == ' ') { ++*s; continue; }
        if((uint8_t)ch == 0xe5 && raised(*s) && c->pos) {       /* small raised digits, as a line drawn flat has a power */
            m2_insert_template(c, IT_POW);
            for(int k; (k = raised(*s)) != 0; *s += 2) m2_insert_char(c, k == '-' ? 0x87 : (uint16_t)k);
            m2_right(c);
        }
        else if((uint8_t)ch >= 0x7f) {          /* (Casio's own codes are taken as they are) */
            int const n = char_bytes(*s);
            m2_insert_char(c, n == 2 ? (uint16_t)((uint8_t)ch << 8 | (uint8_t)(*s)[1]) : (uint8_t)ch);
            *s += n;
        }
        else if(ch == ',') { m2_insert_char(c, ','); ++*s; }
        else if(ch == '(') {
            expr_t *e = m2_new(NULL, 0, false);
            if(!e) return false;
            cursor_t in = { e, 0 };
            ++*s;
            bool const ok = inside(s, &in, deep, ')', false), bare = ok && one_fraction(e) && **s != '^';
            if(ok && !bare) m2_insert_char(c, '(');
            if(ok) m2_insert_expr(c, e);
            if(ok && !bare) m2_insert_char(c, ')');
            m2_free(e);
            if(!ok) return false;
        }
        else if(ch == '/') {
            expr_t *const line = c->e;
            int const pos = c->pos;
            m2_insert_capture(c, IT_FRAC);
            if(c->e == line) return false;
            item_t const *it = &c->e->parent->it[c->e->parent_item];
            if(m2_empty(it->a)) {               /* nothing to divide: the sign alone, as its key types it */
                m2_delete_range(line, c->e->parent_item, c->e->parent_item + 1);
                c->e = line;
                c->pos = pos;
                m2_insert_char(c, 0xb9);
                ++*s;
                continue;
            }
            strip(it->a);
            ++*s;
            if(!operand(s, c, deep)) return false;
            m2_right(c);
        }
        else if(ch == '^') {
            if(!c->pos) return false;
            m2_insert_template(c, IT_POW);
            ++*s;
            if(!operand(s, c, deep)) return false;
            m2_right(c);
        }
        else if(isdigit((unsigned char)ch) || ch == '.') digits(s, c);
        else if(isalpha((unsigned char)ch)) { if(!letters(s, c, deep)) return false; }
        else {
            unsigned k = 0;
            while(k < sizeof sign / sizeof *sign && strncmp(*s, sign[k].a, strlen(sign[k].a))) k++;
            if(k == sizeof sign / sizeof *sign) return false;
            m2_insert_char(c, sign[k].code);
            *s += strlen(sign[k].a);
        }
    }
    return true;
}
expr_t *fio_expr(char const *text)
{
    expr_t *e = m2_new(NULL, 0, false);
    if(!e) return NULL;
    cursor_t c = { e, 0 };
    while(parse(&text, &c, 0, false)) {
        if(!*text) return e;
        m2_insert_char(&c, *text++);            /* (a ) without its (, as it was typed) */
    }
    m2_free(e);
    return NULL;
}
bool fio_type(char const *text)
{
    fio_type_end();
    fio_text = text;
    fio_typed = fio_expr(text);
    keys_given = 0;
    if(!fio_typed) fio_said(ev_message(EV_SYNTAX), NULL, NULL);
    return fio_typed != NULL;
}
void fio_type_end(void)
{
    m2_free(fio_typed);
    fio_typed = NULL;
    fio_text = NULL;
}
