/* V210PRACT: Practise (practise.h): the questions, the judge, the screens. A part: CGPRACT.CGP */
#include "practise.h"
#include "topbar.h"
#include "os.h"
#include "osfont.h"
#include "math2d.h"
#include "eval.h"
#include "eqapp.h"
#include "working.h"
#include "formio.h"
#include "x_solve.h"
#include "printed.h"
#include "catalog.h"
#include "letters.h"
#include "lang.h"
#include "parts.h"
#include "sci.h"
#include "subject.h"
#include "batlog.h"
#include "vars.h"
#include <ctype.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

//--- The questions ----------------------------------------------------------------------------------------

/* A form's name, and its ways to ask with | between them, the easy ones first. A way: what is given, with ; between, then what to find:
     m=[900..1500:100]   the field with this letter in the form's equations gets a number (draw.inc has the marks)
     m~1=...             ... in its unit number 1 (the order of its list, from 0)
     X=#1                a choice, shown with its name; X.=#1: not shown (the question is clear without it)
     g                   the value that the field starts with, shown
     <[2..9]>            at the start: drawn, for the {@1...} after it
     ?F  ?F~1            find the field F, in its unit number 1
     ?'Name'             find the answer with this name
     *                   last: it takes a constant that the question doesn't show, or counts animals: 0.5 % away is right too */
typedef struct { char const *name, *ways, *list; } recipe_t;        /* (list: a shorter name for its row, where the name is too long for the big letters) */
#include "practise_sci.inc"
#include "practise_maths.inc"
#include "draw.inc"

/* (the core has their names: a form's TOOLS asks them, sci.c, without opening this part) */
#define KEEP(t) PART_KEEP(t) = { t, sizeof t / sizeof *t, sizeof *t, .texts = 1, .text = { offsetof(recipe_t, name) } }
KEEP(pr_chem);
KEEP(pr_bio);
KEEP(pr_phys);
KEEP(pr_gcse);

enum { S_CHEM, S_BIO, S_PHYS, S_GCSE, NSCI, S_MATHS = NSCI, S_FM, NSETS };
static struct { recipe_t const *r; int n; sci_subject_t const *s; uint8_t sj; } const sets[NSCI] = {
    { pr_chem, sizeof pr_chem / sizeof *pr_chem, &sci_chem, SJ_CHEM },
    { pr_bio, sizeof pr_bio / sizeof *pr_bio, &sci_bio, SJ_BIO },
    { pr_phys, sizeof pr_phys / sizeof *pr_phys, &sci_phys, SJ_PHYS },
    { pr_gcse, sizeof pr_gcse / sizeof *pr_gcse, &sci_gcse, SJ_GCSE },
};
static int subject_of(int s) { return s == S_MATHS ? SJ_MATHS : s == S_FM ? SJ_FURTHER : sets[s].sj; }
/* the maths types, in the lists' order (practise.h) */
static uint16_t const types[] = { PRACTISE_TYPES };
#define NTYPES ((int)(sizeof types / sizeof *types))
static int types_of(int s) { int n = 0; while(n < NTYPES && types[n] < XS_FZ) n++; return s == S_MATHS ? n : NTYPES - n; }
static int type_at(int s, int r) { return types[s == S_MATHS ? r : r + types_of(S_MATHS)]; }
static way_t const *way_at(int type, int *n)        /* the type's first way, and how many it has */
{
    int k = 0;
    while(ways[k].id != type) k++;
    for(*n = 0; k + *n < (int)(sizeof ways / sizeof *ways) && ways[k + *n].id == type; ++*n) { }
    return ways + k;
}
static int forms_in(int s) { return s < NSCI ? sets[s].n : types_of(s); }
/* the forms of set s: first to end - 1 */
static void ids_of(int s, int *first, int *end)
{
    *first = sci_first(sets[s].s);
    *end = sci_count();
    for(int k = 0; k < NSCI; k++) { int const f = sci_first(sets[k].s); if(f > *first && f < *end) *end = f; }
}
static int id_of(int s, int r)          /* its form, -1: none has the name */
{
    int a, b;
    char t[48];
    if(s >= NSCI) return xq_usual_rows(type_at(s, r)) && fio_title(FIO_ID(FIO_EQX, type_at(s, r)), t, sizeof t) ? FIO_ID(FIO_EQX, type_at(s, r)) : -1;
    ids_of(s, &a, &b);
    for(int i = a; i < b; i++) if(!strcmp(sci_form(i, NULL)->name, sets[s].r[r].name)) return FIO_ID(FIO_SCI, i);
    return -1;
}
static bool recipe_of(int id, int *s, int *r)
{
    int a, b;
    if(FIO_ENGINE(id) == FIO_EQX) for(*s = NSCI; *s < NSETS; ++*s) for(*r = 0; *r < types_of(*s); ++*r) if(type_at(*s, *r) == FIO_N(id)) return true;
    if(FIO_ENGINE(id) != FIO_SCI) return false;
    for(*s = 0; *s < NSCI; ++*s) {
        ids_of(*s, &a, &b);
        if(FIO_N(id) < a || FIO_N(id) >= b) continue;
        char const *name = sci_form(FIO_N(id), NULL)->name;
        for(*r = 0; *r < sets[*s].n; ++*r) if(!strcmp(sets[*s].r[*r].name, name)) return true;
        return false;
    }
    return false;
}
static int ways_of(int s, int r)
{
    int n = 1;
    if(s >= NSCI) way_at(type_at(s, r), &n);
    else for(char const *p = sets[s].r[r].ways; *p; p++) n += *p == '|';
    return n;
}

#define ROWS 6
typedef struct {
    int s, r, way, id;
    uint32_t seed;
    char title[48];
    struct { char name[48], sh[32], unit[32], text[48]; expr_t *e; } row[ROWS];
    int n;
    char find[48], sh[32], unit[32];    /* what is asked */
    expr_t *ans;                        /* the answer as the form writes it */
    char text[96];                      /* ... on one line */
    double v;
    int sf;                             /* the figures it is given to */
    uint8_t kind;                       /* PR_EXACT ... */
    /* a maths question */
    char how;                           /* its answer's letter (practise_maths.inc); 0: a science question */
    char want[200];                     /* the answer, as text */
    char const *label;
} question_t;
static void bits_free(void);
static question_t q;
static expr_t *lines[80];               /* its Working */
static uint8_t head[80];
static int nlines;

static void q_free(void)
{
    for(int i = 0; i < ROWS; i++) m2_free(q.row[i].e);
    m2_free(q.ans);
    bits_free();
    memset(&q, 0, sizeof q);
}
static void lines_free(void) { while(nlines) m2_free(lines[--nlines]); }

/* the symbol beside a name: not one that is only the name again, or a word (reactant, c(stock)) */
static void symbol(char const *sh, char const *name, char *out)
{
    int run = 0;
    for(char const *p = sh; *p && run < 4; p++) run = islower((unsigned char)*p) ? run + 1 : 0;
    strcpy(out, run == 4 || !strcmp(sh, name) ? "" : sh);
}
static int field_with(char sym, fio_field_t *f) { for(int i = 0; fio_field(i, f); i++) if(f->sym == sym) return i; return -1; }

static int figures_in(char const *t)    /* the significant figures of a number as it is written; a whole one's last zeros don't count */
{
    int n = 0, zeros = 0;
    bool dot = false;
    for(; *t; t++) {
        if((uint8_t)*t == 0xa9 || *t == 'E') break;             /* x10 to something */
        if(*t == '.') dot = true;
        if(!isdigit((unsigned char)*t)) { if(n && *t != '.') break; continue; }
        if(*t == '0' && !n) continue;
        n++;
        zeros = *t == '0' ? zeros + 1 : 0;
    }
    return dot ? n : n - zeros;
}

/* One draw of way w of recipe r into the form that is open. false: this draw can't be asked */
static bool fill(draw_t *d, char const *w, char const *end)
{
    char t[160];
    fio_field_t f;
    d->n = 0;
    if(*w == '<') { char const *e = strchr(w, '>'); if(!fill_text(d, w + 1, e, t, sizeof t)) return false; w = e + 1; }
    for(; *w != '?'; w += *w == ';') {
        char const *e = w + strcspn(w, ";|");
        int const i = field_with(*w++, &f);
        bool show = true;
        if(i < 0 || e > end) return false;
        if(*w == '~') { if(!fio_set_unit(i, w[1] - '0')) return false; w += 2; }
        if(*w == '.') { show = false; w++; }
        if(*w == '=') {
            if(!fill_text(d, w + 1, e, t, sizeof t) || !fio_set(i, t)) return false;
        }
        w = e;
        if(!show) continue;
        if(q.n == ROWS || !fio_field(i, &f)) return false;
        fio_get(i, t, sizeof t);
        strcpy(q.row[q.n].name, f.name);
        symbol(f.sh, f.name, q.row[q.n].sh);
        strcpy(q.row[q.n].unit, f.unit);
        if(f.kind == FIO_CHOICE) fio_casio(t, q.row[q.n].text, sizeof q.row[0].text);
        else if(f.kind == FIO_FORMULA_ && !strchr("0123456789.", t[0])) {       /* a substance where its Mr could be */
            strcpy(q.row[q.n].name, "Formula");
            q.row[q.n].sh[0] = 0;
            sci_pretty(t, q.row[q.n].text, sizeof q.row[0].text);
        }
        else {
            if(!(q.row[q.n].e = fio_expr(t))) return false;
            m2_set_small(q.row[q.n].e);
        }
        q.n++;
    }
    w++;
    if(*w == '\'') {
        int const n = (int)strcspn(++w, "'");
        memcpy(q.find, w, n);
        q.find[n] = 0;
        w += n + 1;
    }
    else {
        int const i = field_with(*w++, &f);
        if(i < 0 || (*w == '~' && !fio_set_unit(i, w[1] - '0'))) return false;
        if(*w == '~') w += 2;
        strcpy(q.find, f.name);
        symbol(f.sh, f.name, q.sh);
    }
    if(!fio_solve()) return false;
    fio_answer_t a;
    for(int i = 0; fio_answer(i, &a); i++) if(!strcmp(a.name, q.find)) {
        char *e;
        if(isnan(a.v)) { a.v = strtod(a.text, &e); if(e == a.text || *e) return false; }       /* (a whole number written as a text) */
        if(!isfinite(a.v) || !a.v || !a.e) return false;
        q.v = a.v;
        q.ans = m2_copy(a.e, NULL, 0);
        m2_set_small(q.ans);
        strcpy(q.unit, a.unit);
        fio_casio(a.text, q.text, sizeof q.text);
        q.sf = figures_in(a.text);
        if(q.sf < 2) q.sf = 2;
        q.kind = (a.unit[0] ? PR_UNIT : 0) | (*w == '*' ? PR_LOOSE : 0) | (!strcmp(a.unit, "K") || !strcmp(a.unit, "\x9c" "C") ? PR_TEMP : 0);
        if(*w != '*' && !a.unit[0] && a.v == round(a.v) && strtod(a.text, NULL) == a.v) q.kind |= PR_EXACT;       /* a number of things, and written in full */
        return true;
    }
    return false;
}

/* The maths questions */
static void as_fraction(double v, char *t, int size)            /* 6.333333333: 19/3; t stays what it is if there is none */
{
    for(int d = 1; d < 1000; d++) {
        double const n = v * d;
        if(fabs(n) > 1e7 || fabs(n - round(n)) > 1e-9 * (1 + fabs(n))) continue;
        snprintf(t, size, d == 1 ? "%s%.0f" : "%s((%.0f)/(%d))", n < 0 ? "~" : "", fabs(round(n)), d);
        return;
    }
}
static void small_letters(expr_t *e)            /* Y=2X: y=2x */
{
    for(int i = 0; i < e->n; i++) {
        item_t *const it = &e->it[i];
        if(it->kind == IT_CHAR) { if(it->code >= 'A' && it->code <= 'Z') it->code += 32; continue; }
        if(it->a) small_letters(it->a);
        if(it->b) small_letters(it->b);
    }
}
static void sized(expr_t *e)            /* small; with a fraction among other things in it as it is typed: a small one's bar isn't level with the + beside it */
{
    for(int i = 0; i < e->n; i++) if(e->it[i].kind == IT_FRAC && e->n > 1) return;
    m2_set_small(e);
}
static int bar_down(expr_t const *e) { return e->n == 1 && e->it[0].kind == IT_FRAC ? 9 : 0; }      /* a fraction by itself in a sentence: its bar level with the words */

/* A maths question's words, $maths$ between them, set in lines: whole words, with what is stuck to them */
typedef struct { expr_t *e; int16_t x, w; uint16_t at; uint8_t len, line; } bit_t;       /* a piece: maths, or len letters of words from at */
static bit_t bit[96];
static int nbit;
static char words[640];          /* (a translated question is longer, and in more words) */
static void bits_free(void) { while(nbit) m2_free(bit[--nbit].e); }
static int bit_put(bit_t const *b, int x, int y, bool draw)     /* returns its width */
{
    char t[64];
    int w, up, down;
    bool const lower = m2_lower;
    m2_lower = false;                   /* (its letters are written as they are meant) */
    if(b->e) { m2_measure(b->e, &w, &up, &down); if(draw) m2_draw_color(b->e, FR_X + x - 3, FR_Y + y - 4 + bar_down(b->e), OS_BLACK); }
    m2_lower = lower;
    if(b->e) return w;
    memcpy(t, words + b->at, b->len);
    t[b->len] = 0;
    if(draw) os_text_raw(FR_X + x, FR_Y + y, OSF_MENU, OS_BLACK, t);
    return os_text_raw_width(OSF_MENU, t);
}
static bool set_words(void)             /* words in pieces; false: some maths can't be read */
{
    int x = 4, line = 0;
    char m[160];
    bits_free();
    for(char const *p = words; *p; ) {
        int const first = nbit;
        int w = 0;
        while(*p == ' ') p++;
        while(*p && *p != ' ' && nbit < 96) {
            bit_t *const b = &bit[nbit];
            int n = (int)strcspn(p + (*p == '$'), *p == '$' ? "$" : " $");
            *b = (bit_t){ .at = (uint16_t)(p - words), .len = (uint8_t)n };
            if(*p == '$') {
                if(n >= (int)sizeof m) return false;
                memcpy(m, p + 1, n);
                m[n] = 0;
                if(!(b->e = fio_expr(m))) return false;
                small_letters(b->e);
                m2_set_small(b->e);
                n += 2;
            }
            nbit++;
            p += n;
            b->w = (int16_t)bit_put(b, 0, 0, false);
            w += b->w + (b->e != NULL);
        }
        if(nbit == 96) return false;
        if(x > 4 && x + w > FR_W - 8) { x = 4; line++; }
        for(int i = first; i < nbit; i++) { bit[i].x = (int16_t)x; bit[i].line = (uint8_t)line; x += bit[i].w + (bit[i].e != NULL); }
        x += 6;
    }
    return true;
}
static int put_words(int y, bool draw)  /* from row y; the row after them */
{
    for(int i = 0; i < nbit; ) {
        int top = 0, end = 18, k;
        for(k = i; k < nbit && bit[k].line == bit[i].line; k++) if(bit[k].e) {
            int w, up, down;
            m2_measure(bit[k].e, &w, &up, &down);
            up -= bar_down(bit[k].e);
            down += bar_down(bit[k].e);
            if(up + 4 > top) top = up + 4;
            if(down - 4 > end) end = down - 4;
        }
        if(top > 12) y += top - 4;           /* (a fraction, not a small power) */
        for(; i < k; i++) if(draw) bit_put(&bit[i], bit[i].x, y, true);
        y += end + 3;
    }
    return y;
}
/* the form's answers called name (its beginning; "": the first), with the unnamed rows under it if it ends with *, into q.want */
static bool named(char const *name)
{
    fio_answer_t a;
    int const n = (int)strcspn(name, "*");
    char t[200];
    bool in = false;
    q.want[0] = 0;
    char en[28], here[64], row[64];     /* the row's name, as the form shows it in this language: alone, or before its = */
    memcpy(en, name, n < 23 ? n : 23);
    en[n < 23 ? n : 23] = 0;
    snprintf(here, sizeof here, "%s", TR(en));
    strcat(en, "=0");
    snprintf(row, sizeof row, "%s", TR(en));
    row[strcspn(row, "=")] = 0;
    for(int i = 0; fio_answer(i, &a); i++) {
        char const *p = a.name;
        if(p[0] == '(' && p[1] && p[2] == ')') p += 3 + (p[3] == ' ');
        if(in ? p[0] || !name[n] : strncmp(p, name, n) != 0 && strncmp(p, here, strlen(here)) != 0 && strncmp(p, row, strlen(row)) != 0) { if(in) break; continue; }
        if(!a.e) return false;
        m2_to_ascii(a.e, t, sizeof t);
        size_t const end = strlen(t);
        if(end && t[end - 1] == ',') t[end - 1] = 0;
        if(!isnan(a.v) && !strchr(t, ',')) snprintf(t, sizeof t, "%.12g", a.v);
        for(char *g; (g = strstr(t, "`dg")) != NULL; ) memmove(g, g + 3, strlen(g + 3) + 1);       /* (its degree signs) */
        if(q.how != 'n' && !strchr(t, '.')) m2_to_ascii(a.e, t, sizeof t);
        if(strlen(q.want) + strlen(t) + 2 > sizeof q.want) return false;
        if(in) strcat(q.want, ",");
        else if(!name[n]) q.ans = m2_copy(a.e, NULL, 0);
        strcat(q.want, t);
        in = true;
    }
    return in;
}
static int split(char *t, char **part, int max)         /* 2,3 or (2,3) or x=2,x=3: its parts; more than max: max + 1 */
{
    int depth = 0, n = 0, len = (int)strlen(t);
    if(t[0] == '(') {
        int k = 0;
        bool comma = false;
        do { depth += t[k] == '(' ? 1 : t[k] == ')' ? -1 : 0; comma |= t[k] == ',' && depth == 1; k++; } while(depth && k < len);
        if(k == len && comma) { t[len - 1] = 0; t++; }
    }
    part[n++] = t;
    for(depth = 0; *t; t++) {
        depth += *t == '(' || *t == '[' ? 1 : *t == ')' || *t == ']' ? -1 : 0;
        if(!depth && *t == '=') part[n - 1] = t + 1;
        if(depth || *t != ',') continue;
        *t = 0;
        if(n == max) return max + 1;
        part[n++] = t + 1;
    }
    return n;
}
static int number_of(char const *t, bool complex, double *re, double *im)       /* EV_OK, or its error */
{
    value_t const keep = ev_ans;
    int const was = ev_complex;
    if(complex) ev_complex = 1;
    expr_t *res = m2_new(NULL, 0, false);
    int r = ev_line(t, res);
    m2_free(res);
    *re = ev_ans.d;
    *im = ev_ans.im;
    if(r == EV_OK && ev_ans.kind) r = EV_SYNTAX;
    if(r == EV_OK && ev_ans.im && !complex) r = EV_NONREAL;
    if(r == EV_OK && (!isfinite(*re) || !isfinite(*im))) r = EV_MATH;
    ev_ans = keep;
    ev_complex = was;
    return r;
}
static bool fill_maths(draw_t *d, way_t const *w)
{
    char f[10][100], t[640], o[300];
    char const *p = w->set;
    d->n = 0;
    memset(f, 0, sizeof f);
    if(*p == '<') { char const *e = strchr(p, '>'); if(!fill_text(d, p + 1, e, t, sizeof t)) return false; p = e + 1; }
    for(int i = 0; i < 10; i++) {
        char const *e = p + strcspn(p, ";");
        if(!fill_text(d, p, e, f[i], sizeof f[0]) || (f[i][0] && !fio_set(i, f[i]))) return false;
        if(!*e) break;
        p = e + 1;
    }
    if(!fio_solve()) return false;
    int n = 0;
    for(p = TR(w->ask); *p && n < 530; p++) {
        if(*p != '%') { t[n++] = *p; continue; }
        n += snprintf(t + n, 100, "%s", f[*++p - '0']);
    }
    t[n] = 0;
    if(!fill_text(d, t, t + n, words, sizeof words) || !set_words()) return false;
    q.how = w->ans[0];
    q.label = w->label;
    strcpy(q.unit, w->unit);
    p = w->ans + 2;
    if(*p == '#') { if(!named(p + 1)) return false; }
    else if(!fill_text(d, p, p + strlen(p), q.want, sizeof q.want)) return false;
    if(q.how == 'n') {
        char *part[8];
        double im;
        snprintf(t, sizeof t, "%s", q.want);
        n = split(t, part, 8);
        o[0] = 0;
        for(int i = 0; i < n && i < 8; i++) {
            if(number_of(part[i], false, &q.v, &im) != EV_OK || !q.v) return false;
            if(i) strcat(o, ",");
            ev_num_text(q.v, 3, '~', o + strlen(o), 24);
        }
        m2_free(q.ans);
        q.ans = fio_expr(o);
    }
    else {                              /* a decimal is shown as a fraction */
        double v;
        if(q.ans) m2_to_ascii(q.ans, t, sizeof t);
        else strcpy(t, q.want);
        if(q.how == 'e' && !t[strspn(t, "~-.0123456789")] && strchr(t, '.') && ev_value(q.want, &v)) as_fraction(v, t, sizeof t);
        if(q.how == '+' && strlen(t) < sizeof t - 3) strcat(t, "+C");
        m2_free(q.ans);
        q.ans = fio_expr(t);
    }
    if(!q.ans) return false;
    small_letters(q.ans);
    sized(q.ans);
    q.sf = 3;
    q.kind = PR_UNIT * (q.unit[0] != 0) | (q.how == 'n' ? PR_SF3 : PR_EXACT);
    return true;
}

/* The question of recipe r of set s, way, seed: always the same one. working: its lines too (the form has to write them) */
static bool ask(int s, int r, int way, uint32_t seed, bool working)
{
    int const id = id_of(s, r), angle = ev_angle;
    char const *w = s < NSCI ? sets[s].r[r].ways : NULL, *end = w;
    draw_t d = { .seed = seed + 40503u + 977u * (uint32_t)way };
    bool ok = false;
    for(int k = 0; k < 3; k++) d.seed = (d.seed ^ d.seed >> 15) * 2654435761u;
    if(w) {
        for(int k = way; k; k--) w = strchr(w, '|') + 1;
        end = w + strcspn(w, "|");
    }
    ev_angle = ANGLE_DEG;               /* (the questions say degrees or radians, whatever the setting is) */
    for(int tries = 0; !ok && tries < 12; tries++) {
        q_free();
        if(id < 0 || !fio_open(id, FIO_FRESH)) break;
        int n;
        ok = w ? fill(&d, w, end) : fill_maths(&d, way_at(type_at(s, r), &n) + way);
        if(!ok) fio_close();
    }
    if(!ok) { ev_angle = angle; return false; }
    q.s = s; q.r = r; q.way = way; q.id = id; q.seed = seed;
    fio_title(id, q.title, sizeof q.title);
    if(working) {
        fio_line_t l;
        lines_free();
        for(int i = 0; i < 78 && fio_line(i, &l); i++) if(l.e && (lines[nlines] = m2_copy(l.e, NULL, 0)) != NULL) head[nlines++] = l.kind;
    }
    fio_close();
    ev_angle = angle;
    return true;
}

//--- The judge ----------------------------------------------------------------------------------------------

/* v written to k figures is x (a half may have gone either way) */
static bool rounds_to(double v, double x, int k)
{
    double const u = pow(10, floor(log10(fabs(v)) + 1e-12) + 1 - k), m = x / u;
    return fabs(m - round(m)) < 1e-6 * (1 + fabs(m) * 1e-6) && fabs(x - v) <= 0.5 * u * (1 + 1e-6);
}
static int right_to(double x, double v)             /* the most figures that x is v to: 0 none, 99 it is v */
{
    if(fabs(x - v) <= 1e-9 * fabs(v)) return 99;
    int k = 10;
    while(k && !rounds_to(v, x, k)) k--;
    return k;
}
pr_verdict_t practise_judge(double x, double v, int n, int kind, char *why, int size)
{
    bool const exact = kind & PR_EXACT;
    static struct { double k; char const *t; } const times[] = { { 60, "60" }, { 3600, "3600" }, { 3.6, "3.6" } };
    why[0] = 0;
    if(!isfinite(x)) return PR_NOT_YET;
    if(!v) return fabs(x) < 1e-9 ? PR_RIGHT : PR_NOT_YET;
    int const k = x ? right_to(x, v) : 0;
    if(k == 99 || (!exact && k >= (kind & PR_SF3 ? 3 : 2)) || ((kind & PR_LOOSE) && fabs(x - v) <= 0.005 * fabs(v))) return PR_RIGHT;
    if(exact ? k >= 2 : (k == 1 && fabs(x - v) <= 0.05 * fabs(v)) || k == 2) {
        if(exact) snprintf(why, size, v == round(v) ? "That is rounded: give all of it" : "That is rounded: give it exactly");
        else snprintf(why, size, "Right to %d s.f.: give %d", k, n);
        return PR_NEARLY;
    }
    if(exact && v == round(v) && fabs(x - v) < 0.5 && fabs(x - v) <= 0.003 * fabs(v)) { snprintf(why, size, "It is a whole number"); return PR_NEARLY; }
    if(x && right_to(-x, v) >= 2) { snprintf(why, size, "The right size: look at its sign"); return PR_NOT_YET; }
    if((kind & PR_UNIT) && x) {
        for(int p = -12; p <= 12; p++) if(p && right_to(x / pow(10, p), v) >= 2) {
            char t[16] = "1";
            if(abs(p) > 6) snprintf(t, sizeof t, "10^%d", abs(p)); else for(int i = 0; i < abs(p); i++) strcat(t, "0");
            snprintf(why, size, p > 0 ? "%s times too large: check the units" : "%s times too small: check the units", t);
            return PR_NEARLY;
        }
        for(unsigned i = 0; i < sizeof times / sizeof *times; i++) for(int big = 0; big < 2; big++) if(right_to(big ? x / times[i].k : x * times[i].k, v) >= 2) {
            snprintf(why, size, big ? "%s times too large: check the units" : "%s times too small: check the units", times[i].t);
            return PR_NEARLY;
        }
        if((kind & PR_TEMP) && fabs(fabs(x - v) - 273) < 0.6) { snprintf(why, size, "273 away: kelvin or degrees C?"); return PR_NEARLY; }
    }
    if(!exact && fabs(x - v) <= 0.02 * fabs(v)) { snprintf(why, size, "Close, but not close enough"); return PR_NEARLY; }
    return PR_NOT_YET;
}

/* The maths answers: t, what was typed, against q.want. *err: it can't be worked out (an EV_... error, or -1: a letter where a number goes) */
static int terms(char const *t)                 /* of a sum */
{
    int n = 1, depth = 0;
    for(char const *p = t; *p; p++) {
        depth += *p == '(' ? 1 : *p == ')' ? -1 : 0;
        if(!depth && p > t && (*p == '+' || *p == '-') && !strchr("*/^E", p[-1])) n++;
    }
    return n;
}
static int brackets(char const *t, bool sums)   /* the brackets on the outside (not an index); sums: all those with x and a + or - in them */
{
    int n = 0;
    for(char const *p = t; *p; p++) if(*p == '(') {
        int depth = 0;
        bool x = false, sum = false;
        char const *e = p;
        do { depth += *e == '(' ? 1 : *e == ')' ? -1 : 0; x |= *e == 'x'; sum |= depth == 1 && e > p + 1 && (*e == '+' || *e == '-'); e++; } while(depth && *e);
        bool const index = p > t && p[-1] == '^';
        n += !index && (!sums || (x && sum));
        if(!sums) p = e - 1;
    }
    return n;
}
enum { SAME_NOT, SAME, SAME_BUT_C, SAME_LONGER };
static int same(char const *a, char const *b, char how)         /* a and b as functions of every letter in them */
{
    static double const at[] = { 0.31, 0.72, 1.33, 1.94, 2.65, 3.46, -0.57, -1.78 };
    value_t *was = malloc(sizeof ev_vars);
    int seen = 0, r = SAME;
    int const angle = ev_angle;
    double c = NAN;
    if(!was) return SAME_NOT;
    memcpy(was, ev_vars, sizeof ev_vars);
    ev_angle = ANGLE_RAD;
    for(int p = 0; p < 8 && r != SAME_NOT; p++) {
        double x, y;
        for(int i = 0; i < 29; i++) ev_vars[i] = ev_real(i == 2 && how == '+' ? 0 : at[p] * (1 + 0.07 * (28 - i)));
        if(!ev_value(b, &y) || !isfinite(y)) continue;
        if(!ev_value(a, &x) || !isfinite(x)) { r = SAME_NOT; break; }
        seen++;
        if(fabs(x - y) <= 1e-8 * (fabs(x) + fabs(y) + 1e-3)) { if(r == SAME_BUT_C && fabs(c) > 1e-6) r = SAME_NOT; c = 0; continue; }
        if(how != '+' || (!isnan(c) && fabs(x - y - c) > 1e-7 * (fabs(x) + fabs(y) + 1))) r = SAME_NOT;
        else { r = SAME_BUT_C; c = x - y; }
    }
    if(r == SAME_NOT && how == 'p') {           /* the same up to x squared */
        double x, y;
        double const s = 1e-5;
        ev_vars[26] = ev_real(s);
        if(ev_value(a, &x) && ev_value(b, &y) && fabs(x - y) < 0.2 * s * s) r = SAME_LONGER;
    }
    memcpy(ev_vars, was, sizeof ev_vars);
    free(was);
    ev_angle = angle;
    return seen >= 3 || r == SAME_LONGER ? r : SAME_NOT;
}
static pr_verdict_t judge_maths(char const *typed, char *say, int size, int *err)
{
    static char t[2][200];
    char *a[9], *b[9];
    *err = EV_OK;
    say[0] = 0;
    snprintf(t[0], sizeof t[0], "%s", typed);
    snprintf(t[1], sizeof t[1], "%s", q.want);
    if(strchr("fpks+", q.how)) {
        char const *const f = strchr(t[0], '=') ? strchr(t[0], '=') + 1 : t[0];
        value_t was[29];
        expr_t *res = m2_new(NULL, 0, false);
        value_t const keep = ev_ans;
        memcpy(was, ev_vars, sizeof was);
        for(int i = 0; i < 29; i++) ev_vars[i] = ev_real(1.37 + 0.1 * i);
        *err = ev_line(f, res);                 /* (only whether it can be read) */
        if(*err != EV_SYNTAX) *err = EV_OK;
        memcpy(ev_vars, was, sizeof was);
        ev_ans = keep;
        m2_free(res);
        if(*err) return PR_NOT_YET;
        int const r = same(f, t[1], q.how), n = brackets(t[1], false);
        if(r == SAME_NOT || (r == SAME_LONGER && brackets(f, true))) return PR_NOT_YET;      /* (the question typed again) */
        if(r == SAME_LONGER) snprintf(say, size, "Right, with more terms than asked");
        else if(q.how == '+' && !strchr(f, 'C')) snprintf(say, size, "Right, but add + c");
        else if(q.how == 'k' && terms(f) > 1) snprintf(say, size, "Equal: now factorise it");
        else if(q.how == 'k' && brackets(f, false) < n) snprintf(say, size, "Equal: it factorises further");
        else if(q.how == 's' && terms(f) < terms(t[1])) snprintf(say, size, "Equal: now split it into fractions");
        else if(q.how == 'p' && brackets(f, true)) snprintf(say, size, "Equal: now multiply it out");
        else return PR_RIGHT;
        return PR_NEARLY;
    }
    int const n = split(t[0], a, 8), m = split(t[1], b, 8);
    double x[8], y[8], im[8], jm[8];
    bool decimal = false;                       /* all the digits of a root, where the root is asked for */
    for(int i = 0; i < n && i < 8 && (q.how == 'e' || q.how == 'o'); i++) decimal |= strlen(a[i]) > 9 && strchr(a[i], '.') && !a[i][strspn(a[i], "~-.0123456789")];
    for(int i = 0; i < n && i < 8; i++) {
        double v;
        lt_begin();
        if(q.how != 'z' && lt_value(a[i], &v) == LT_LETTER) { *err = -1; return PR_NOT_YET; }
        if((*err = number_of(a[i], q.how == 'z', &x[i], &im[i])) != EV_OK) return PR_NOT_YET;
    }
    for(int i = 0; i < m; i++) if(number_of(b[i], q.how == 'z', &y[i], &jm[i]) != EV_OK) return PR_NOT_YET;
    if(q.how == 'z') return n == 1 && fabs(x[0] - y[0]) < 1e-9 && fabs(im[0] - jm[0]) < 1e-9 ? PR_RIGHT : PR_NOT_YET;
    if(n == 1 && m == 1) {
        pr_verdict_t const r = practise_judge(x[0], y[0], q.sf, q.kind, say, size);
        if(r != PR_RIGHT || !decimal) return r;
        snprintf(say, size, "That is rounded: give it exactly");
        return PR_NEARLY;
    }
    /* several: each typed one is one of them, none twice */
    int taken = 0, right = 0, worst = PR_RIGHT;
    bool order = true;
    char one[80];
    for(int i = 0; i < n && i < 8; i++) {
        int best = PR_NOT_YET, at = -1;
        for(int j = 0; j < m; j++) if(!(taken >> j & 1)) {
            int const r = practise_judge(x[i], y[j], q.sf, q.kind, one, sizeof one);
            if(r < best) { best = r; at = j; if(one[0]) snprintf(say, size, "%s", one); }
        }
        if(at >= 0) taken |= 1 << at;
        right += best == PR_RIGHT;
        if(at != i) order = false;
        if(best > worst) worst = best;
    }
    if(worst == PR_NEARLY && n == m) return PR_NEARLY;
    say[0] = 0;
    if(worst == PR_RIGHT && n == m) {
        if(!decimal && (q.how != 'o' || order)) return PR_RIGHT;
        snprintf(say, size, decimal ? "That is rounded: give it exactly" : "Right numbers, wrong order");
        return PR_NEARLY;
    }
    if(worst == PR_RIGHT && n < m) { snprintf(say, size, "Right so far: there are %d answers", m); return PR_NEARLY; }
    if(right) snprintf(say, size, "One of them is right");
    return PR_NOT_YET;
}

//--- The question's screen ------------------------------------------------------------------------------------

#define GREY 0x7bef
#define TOP 48
static expr_t *te, *said;               /* the answer that is typed; the last one judged */
static cursor_t tc;

static int put_expr(expr_t const *e, int x, int y, uint16_t c)      /* e with its small line's top at row y; returns where it ends */
{
    int w, up, down;
    m2_measure(e, &w, &up, &down);
    m2_draw_color(e, FR_X + x, FR_Y + y, c);
    return x + w;
}
static int put_name(int x, int y, char const *name, char const *sh)
{
    x = eq_put(x, y, OSF_MENU, OS_BLACK, name);
    if(sh[0]) { x = eq_put(x, y, OSF_MENU, OS_BLACK, ", "); x = eq_put(x, y, OSF_MENU, OS_BLACK, sh); }
    return x;
}
static int asked(int y)                 /* what is given and what to find, from row y; the row after them */
{
    int const step = q.n > 5 ? 16 : q.n > 4 ? 18 : 21;
    for(int i = 0; i < q.n; i++, y += step) {
        int x = put_name(4, y, q.row[i].name, q.row[i].sh);
        x = eq_put(x, y, OSF_MENU, OS_BLACK, q.row[i].e ? " = " : ": ");
        x = q.row[i].e ? put_expr(q.row[i].e, x, y - 4, OS_BLACK) : eq_put(x, y, OSF_MENU, OS_BLACK, q.row[i].text);
        eq_put(x + 5, y, OSF_MENU, OS_BLACK, q.row[i].unit);
    }
    int const x = eq_put(4, y + 2, OSF_MENU, EQ_BLUE, "Find") + 6;
    put_name(x, y + 2, q.find, q.sh);
    return y + step + 2;
}
static int put_label(int x, int y, uint16_t c)          /* what stands before the answer */
{
    if(q.how) return q.label[0] ? eq_put(x, y, OSF_MENU, c, q.label) + 5 : x;
    if(q.sh[0]) { x = eq_put(x, y, OSF_MENU, c, q.sh); x = eq_put(x, y, OSF_MENU, c, " = "); }
    return x;
}
static void draw_ask(void)
{
    eq_blank();
    eq_title(q.title);
    if(q.how) put_words(TOP + 2, true);
    else asked(q.n > 5 ? TOP - 3 : TOP);
    int const y = at_bottom(164), ux = at_right(376) - os_text_width(OSF_MENU, q.unit);
    eq_bar(0, y - 4, FR_W - 1, y - 4, GREY);
    int const x = put_label(4, y + 4, OS_BLACK);
    eq_put(ux, y + 4, OSF_MENU, OS_BLACK, q.unit);
    if(m2_empty(te)) eq_put(x + 16, y + 4, OSF_MENU, GREY, "Your answer");
    int w, up, down;
    m2_measure(te, &w, &up, &down);
    field_line(te, &tc, x, ux - 6, up + down > 24 ? y - 2 + up : y, up + down > 24 ? y - 2 : y - up, FR_H - 1);
}

static pr_verdict_t verdict;
static char why[80];
/* what is typed gets its verdict; false: it can't be worked out, a message was shown */
static bool judged(void)
{
    char a[200];
    double lv, v;
    int r;
    pn_close(te);
    m2_to_ascii(te, a, sizeof a);
    if(q.how) {
        verdict = judge_maths(a, why, sizeof why, &r);
        if(r == -1) eq_error(LT_TITLE, LT_WHY, draw_ask);
        else if(r != EV_OK) eq_error(ev_message(r), NULL, draw_ask);
        return r == EV_OK;
    }
    lt_begin();
    if(lt_value(a, &lv) == LT_LETTER) { eq_error(LT_TITLE, LT_WHY, draw_ask); return false; }
    value_t const keep = ev_ans;
    expr_t *res = m2_new(NULL, 0, false);
    r = ev_line(a, res);
    m2_free(res);
    v = ev_ans.d;
    if(r == EV_OK && (ev_ans.im || ev_ans.kind)) r = ev_ans.im ? EV_NONREAL : EV_SYNTAX;
    ev_ans = keep;
    if(r == EV_OK && !isfinite(v)) r = EV_MATH;
    if(r != EV_OK) { eq_error(ev_message(r), NULL, draw_ask); return false; }
    verdict = practise_judge(v, q.v, q.sf, q.kind, why, sizeof why);
    return true;
}

enum { P_BACK, P_HOME, P_DONE, P_WORKING, P_NEXT };
static int type_answer(void)
{
    int rc;
    key_wait_release();
    field_printed = true;
    while(1) {
        draw_ask();
        dupdate();
        int const k = key_wait();
        if(k == K_HOME) { rc = P_HOME; break; }
        if(k == K_BACK) { rc = P_BACK; break; }
        if(k == K_AC) { m2_clear(te); tc = (cursor_t){ te, 0 }; continue; }
        if(k == K_TOOLS) {
            static popitem_t const it[2] = { { "Working", NULL, 0 }, { "Next Question", NULL, 0 } };
            int const r = popup_list("Tools", it, 2, 0, draw_ask);
            if(r < 0) continue;
            rc = r ? P_NEXT : P_WORKING;
            break;
        }
        if(k != K_EXE && k != K_OK) { field_type(&tc, k, draw_ask); continue; }
        if(m2_empty(te) || !judged()) continue;
        rc = P_DONE;
        break;
    }
    field_printed = false;
    return rc;
}

//--- The verdict, the Working -------------------------------------------------------------------------------------

static char const *choice[3];
static int nchoice, picked;
static int high(expr_t const *e, int *down)             /* the rows e needs over a line's usual ones; *down: the line's height with them */
{
    int w, up, d;
    m2_measure(e, &w, &up, &d);
    up -= bar_down(e);
    d += bar_down(e);
    int const over = up > 10 ? up - 2 : 0;
    *down = over + (d > 24 ? d : 24);
    return over;
}
static void draw_answer(int x, int y)
{
    int h;
    y += high(q.ans, &h);
    bool const lower = m2_lower;
    x = put_label(x, y, EQ_BLUE);
    if(q.how) m2_lower = false;
    x = put_expr(q.ans, x, y - 4 + bar_down(q.ans), EQ_BLUE);
    m2_lower = lower;
    eq_put(x + 5, y, OSF_MENU, EQ_BLUE, q.unit);
}
static void draw_verdict(void)
{
    eq_blank();
    eq_title(verdict == PR_RIGHT ? "Correct" : verdict == PR_NEARLY ? "Nearly" : "Not Yet");
    int y = TOP + 2;
    if(verdict == PR_RIGHT) {
        int h;
        high(q.ans, &h);
        draw_answer(4, y);
        y += h;
    }
    else {
        int w, up, down, h = 24, over = said ? high(said, &h) : 0;
        if(said) m2_measure(said, &w, &up, &down);
        bool const fits = said && h < 50 && w < FR_W - 160;
        if(!fits) over = 0;
        int x = eq_put(4, y + over, OSF_MENU, OS_BLACK, "Your answer") + 8;
        if(fits) { x = put_expr(said, x, y + over - 4 + bar_down(said), OS_BLACK); eq_put(x + 5, y + over, OSF_MENU, OS_BLACK, q.unit); }
        y += fits ? h : 24;
    }
    if(why[0]) { eq_put(4, y, OSF_MENU, OS_BLACK, why); y += 20; }
    int const list = y + 2 > at_bottom(112) ? y + 2 : at_bottom(112);
    for(int i = 0; i < nchoice; i++) {
        y = list + 24 * i;
        if(i == picked) eq_bar(0, y, list_end(false), y + 23, OS_BLACK);
        eq_put(18, y, OSF_MATH, i == picked ? OS_WHITE : OS_BLACK, choice[i]);
    }
}

typedef struct { int8_t what; uint8_t h; wvline_t w; } wrow_t;      /* what: 0 a line, 1 the question's, 2 its answer, 3 a rule */
static wrow_t *wr;
static int nwr, wtop;
static int w_high(int i) { return wr[i].h; }
static void draw_working(void)
{
    eq_blank();
    if(!wtop) eq_title("Working");
    read_page_t const pg = { nwr, TOP, FR_H, w_high, false };
    int const end = read_fits(&pg, wtop), y0 = read_y(&pg, wtop);
    int y, title;
    int const first = read_from(&pg, wtop, &y, &title);
    if(wtop) read_title(title, "Working");
    for(int i = first; i < nwr && (i < end || page_row(y, wr[i].h, y0, TO_PAGE)); page_row_end(), y += wr[i++].h) {
        if(wr[i].what == 2) draw_answer(4, y + 2);
        else wv_draw_at(&wr[i].w, 4, y, OS_BLACK, y0, FR_H - 1);
    }
    read_bar(&pg, wtop);
}
static bool working(void)               /* true: HOME */
{
    int const s = q.s, r = q.r, way = q.way;
    uint32_t const seed = q.seed;
    bool home = false;
    bool const lower = m2_lower;
    if(!ask(s, r, way, seed, true)) { eq_error("Memory ERROR", NULL, eq_blank); return false; }
    wr = malloc(240 * sizeof *wr);
    if(!wr) { lines_free(); eq_error("Memory ERROR", NULL, eq_blank); return false; }
    m2_lower = false;                   /* (its letters are written as they are meant) */
    nwr = wtop = 0;
    for(int i = 0; i < nlines; i++) {
        wvline_t L[8];
        int const n = wv_wrap(lines[i], L, 0, 8, FR_W - 20);
        for(int j = 0; j < n && nwr < 238; j++) wr[nwr++] = (wrow_t){ 0, (uint8_t)wv_line_h(&L[j]), L[j] };
    }
    int h;
    high(q.ans, &h);
    wr[nwr++] = (wrow_t){ .what = 2, .h = (uint8_t)(h + 2) };
    key_wait_release();
    while(1) {
        draw_working();
        dupdate();
        int const k = key_wait();
        if(k == K_HOME) home = true;
        if(k == K_HOME || k == K_BACK || k == K_EXE || k == K_OK) break;
        read_page_t const pg = { nwr, TOP, FR_H, w_high, false };
        wtop = read_key(&pg, k, wtop);
    }
    m2_lower = lower;
    free(wr);
    wr = NULL;
    lines_free();
    return home;
}

/* What next, after a verdict or the Working: P_... (P_DONE: try again) */
static void due_result(bool right);
static int after(bool *missed)
{
    nchoice = picked = 0;
    choice[nchoice++] = verdict == PR_RIGHT ? "Next Question" : "Try Again";
    choice[nchoice++] = "Working";
    if(verdict != PR_RIGHT) choice[nchoice++] = "Next Question";
    key_wait_release();
    while(1) {
        draw_verdict();
        dupdate();
        int const k = key_wait();
        if(k == K_HOME) return P_HOME;
        if(k == K_BACK) return verdict == PR_RIGHT ? P_BACK : P_DONE;
        if(k == K_UP || k == K_DOWN) picked = list_step(k, picked, nchoice);
        if(k != K_EXE && k != K_OK) continue;
        if(choice[picked][0] == 'W') {
            if(verdict != PR_RIGHT && !*missed) { char keep[80]; strcpy(keep, why); due_result(false); strcpy(why, keep); *missed = true; }
            if(working()) return P_HOME;
            continue;
        }
        return choice[picked][0] == 'N' ? P_NEXT : P_DONE;
    }
}

//--- Due today -----------------------------------------------------------------------------------------------------
/* What was wrong comes back with new numbers after 1, 3 and 7 days (dates, not hours); wrong again: from the start. A record of CG100P.VAR */

#define DUES 64
static struct { uint32_t key; uint16_t day; uint8_t stage; } due[DUES];
static int ndue;
static bool due_new;                    /* not in the file yet */
static uint8_t const wait_days[3] = { 1, 3, 7 };
static int today(void) { return (int)(os_rtc_s() / 86400u); }
static bool is_due(int i) { return today() >= due[i].day || due[i].day > today() + 7; }      /* (or the clock was set back) */
static uint32_t due_key(int s, int r, int way)          /* by the name: a form added later moves nothing */
{
    char t[80];
    if(s < NSCI) snprintf(t, sizeof t, "%d %d %s", s, way, sets[s].r[r].name);
    else snprintf(t, sizeof t, "m %d %d", way, type_at(s, r));
    uint32_t h = 2166136261u;
    for(char const *p = t; *p; p++) h = (h ^ (uint8_t)*p) * 16777619u;
    return h;
}
static void due_load(void)
{
    vread_t v;
    ndue = 0;
    if(!vr_begin(&v, VA_APP_PRACT, 1)) return;
    int const n = vr_u8(&v);
    for(int i = 0; i < n && i < DUES; i++) {
        due[i].key = (uint32_t)vr_i32(&v);
        due[i].day = (uint16_t)vr_u16(&v);
        due[i].stage = (uint8_t)vr_u8(&v);
        if(due[i].stage > 2) return;
    }
    if(vr_done(&v)) ndue = n;
}
static void due_save(void)
{
    vpack_t w;
    vp_begin(&w, 1);
    vp_u8(&w, ndue);
    for(int i = 0; i < ndue; i++) { vp_i32(&w, (int32_t)due[i].key); vp_u16(&w, due[i].day); vp_u8(&w, due[i].stage); }
    vp_end(&w, VA_APP_PRACT);
    due_new = true;
}
static void due_result(bool right)      /* the question in q: right without help, or not. Says when it comes back in why, if that is empty */
{
    uint32_t const key = due_key(q.s, q.r, q.way);
    int i = 0, days = 1;
    due_load();
    while(i < ndue && due[i].key != key) i++;
    if(right) {
        if(i == ndue || !is_due(i)) return;
        if(++due[i].stage == 3) { due[i] = due[--ndue]; days = 0; }
        else days = wait_days[due[i].stage];
    }
    else {
        if(i == DUES) for(int j = i = 0; j < DUES; j++) if(due[j].day > due[i].day) i = j;     /* (full: the one that is furthest off goes) */
        if(i == ndue) ndue++;
        due[i].key = key;
        due[i].stage = 0;
    }
    if(days) due[i].day = (uint16_t)(today() + days);
    due_save();
    if(why[0]) return;
    if(!days) snprintf(why, sizeof why, "Learnt: it was right three times");
    else if(days == 1) snprintf(why, sizeof why, "It comes back tomorrow");
    else snprintf(why, sizeof why, "It comes back in %d days", days);
}
static bool due_find(uint32_t key, int *s, int *r, int *way)    /* false: no such question here (its subject isn't taken, another exam board) */
{
    for(*s = 0; *s < NSETS; ++*s) if(subject_on(subject_of(*s))) for(*r = 0; *r < forms_in(*s); ++*r) for(*way = ways_of(*s, *r) - 1; *way >= 0; --*way)
        if(due_key(*s, *r, *way) == key) return id_of(*s, *r) >= 0;
    return false;
}
static int due_now(uint32_t *key)       /* those of today */
{
    int n = 0, s, r, way;
    due_load();
    for(int i = 0; i < ndue; i++) if(is_due(i) && due_find(due[i].key, &s, &r, &way)) key[n++] = due[i].key;
    return n;
}

/* The question in q until it is over: P_BACK, P_HOME, P_NEXT; *right: at the first or a later try, without the Working before it */
static int one(bool *right)
{
    int rc = P_NEXT;
    bool missed = false;
    *right = false;
    te = m2_new(NULL, 0, false);
    if(!te) return P_BACK;
    tc = (cursor_t){ te, 0 };
    while(1) {
        rc = type_answer();
        if(rc == P_WORKING) { if(!missed) due_result(false); missed = true; if(working()) { rc = P_HOME; break; } continue; }
        if(rc != P_DONE) break;
        m2_free(said);
        said = m2_copy(te, NULL, 0);
        if(said) sized(said);
        if(verdict == PR_RIGHT) *right = true;
        if(verdict == PR_RIGHT ? !missed : verdict == PR_NOT_YET && !missed) { due_result(*right); missed |= !*right; }
        rc = after(&missed);
        if(rc != P_DONE) break;
    }
    m2_free(te);
    m2_free(said);
    te = said = NULL;
    return rc;
}

static uint32_t new_seed(void)
{
    static uint32_t n;
#ifdef M2_HOST
    if(getenv("SIM_PRSEED")) return (uint32_t)atoi(getenv("SIM_PRSEED")) + n++;
#endif
    return os_rtc_s() * 16u + cg_us() + n++;
}

bool practise_has(int id)
{
    LATE(pract);
    int s, r;
    return recipe_of(id, &s, &r);
}

bool practise_form(int id)
{
    LATE(pract);
    int s, r, way = 0, rc = P_NEXT;
    bool right;
    if(!recipe_of(id, &s, &r)) return false;
    int const n = ways_of(s, r);
    while(rc == P_NEXT) {
        if(!ask(s, r, way, new_seed(), false)) { eq_error("Memory ERROR", NULL, eq_blank); break; }
        rc = one(&right);
        if(right && way < n - 1) way++;
    }
    q_free();
    return rc == P_HOME;
}

//--- All of them ---------------------------------------------------------------------------------------------------

static int list_set;
static uint8_t list_r[128];
static int nlist;
static char const *list_name(int i, bool list)
{
    if(!i) return "Mixed";
    int const r = list_r[i - 1];
    if(list_set >= NSCI) {
        static char t[48];
        return fio_title(id_of(list_set, r), t, sizeof t) ? t : "";
    }
    recipe_t const *const c = &sets[list_set].r[r];
    return list && c->list ? c->list : c->name;
}
static bool mixed(int s)                /* any form of the subject, harder after each right one */
{
    int level = 0, rc = P_NEXT;
    bool right;
    while(rc == P_NEXT) {
        uint32_t const seed = new_seed();
        int const r = list_r[(seed * 2654435761u >> 8) % (uint32_t)nlist], n = ways_of(s, r);
        if(!ask(s, r, level < n ? level : n - 1, seed, false)) { eq_error("Memory ERROR", NULL, eq_blank); break; }
        rc = one(&right);
        if(right && level < 2) level++;
    }
    q_free();
    return rc == P_HOME;
}
static bool topics(int s)               /* a subject's forms; true: HOME */
{
    int at = 0, top = 0;
    list_set = s;
    nlist = 0;
    for(int r = 0; r < forms_in(s) && nlist < 127; r++) if(id_of(s, r) >= 0) list_r[nlist++] = (uint8_t)r;
    while(1) {
        list_set = s;
        int const i = menu_list(subjects[subject_of(s)].name, list_name, nlist + 1, &at, &top);
        if(i < 0) return popup_exit_key == K_HOME;
        if(i ? practise_form(id_of(s, list_r[i - 1])) : mixed(s)) return true;
    }
}
static int first_of(int s) { for(int r = 0; r < forms_in(s); r++) if(id_of(s, r) >= 0) return r; return -1; }
static uint8_t page_set[NSETS];
static int page_due;                    /* how many are due: a row for them, the first */
static bool due_run(void)               /* true: HOME */
{
    uint32_t key[DUES];
    int const n = due_now(key);
    int rc = P_NEXT, s, r, way;
    bool right;
    for(int i = 0; i < n && rc == P_NEXT; i++) {
        if(!due_find(key[i], &s, &r, &way)) continue;
        if(!ask(s, r, way, new_seed(), false)) { eq_error("Memory ERROR", NULL, eq_blank); break; }
        rc = one(&right);
    }
    q_free();
    if(rc == P_NEXT && !due_now(key)) popup_message("That was all for today", NULL, eq_blank);
    return rc == P_HOME;
}
static char const *page_name(int i, bool list)
{
    static char t[24];
    (void)list;
    snprintf(t, sizeof t, "Due Today (%d)", page_due);
    return page_due && !i ? t : subjects[subject_of(page_set[i - (page_due > 0)])].name;
}
static bool page(void)
{
    static uint8_t const order[NSETS] = { S_MATHS, S_FM, S_PHYS, S_CHEM, S_BIO, S_GCSE };
    int at = 0, top = 0;
    while(1) {
        int n = 0;
        for(int i = 0; i < NSETS; i++) if(subject_on(subject_of(order[i])) && first_of(order[i]) >= 0) page_set[n++] = order[i];
        if(!n) { popup_message("Tick a subject first:", "System > CG100+ > My Subjects", eq_blank); return false; }
        uint32_t key[DUES];
        page_due = due_now(key);
        int i = menu_list("Practise", page_name, n + (page_due > 0), &at, &top);
        if(i < 0) return popup_exit_key == K_HOME;
        if(page_due && !i--) {
            if(due_run()) return true;
            at = top = 0;
        }
        else if(topics(page_set[i])) return true;
    }
}

bool practise_page(void)
{
    LATE(pract);
    bool const home = page();
    if(due_new) vars_save_if_dirty();   /* (HOME is no app: nothing else writes it when this page is left) */
    due_new = false;
    return home;
}

#ifdef M2_HOST
/* Every way of every recipe, for tests/v210practest.py and for the list a person reads: tabs between, on stdout */
static void dump_maths(int s, int r, int w, int k)
{
    char a[200];
    int const type = type_at(s, r);
    printf("%s\t%d\t%d\t%d\t", subjects[subject_of(s)].name, type, w, k);
    if(!ask(s, r, w, (uint32_t)k, false)) {
        int n;
        fio_answer_t f;
        draw_t d = { .seed = 7 };
        printf("FAIL\t%d\t%s\t%s", id_of(s, r), fio_err[0], fio_err[1]);
        q_free();
        if(id_of(s, r) >= 0 && fio_open(id_of(s, r), FIO_FRESH)) {
            bool const ok = fill_maths(&d, way_at(type, &n) + w);
            printf("\t%d %s %s want=%s", ok, fio_err[0], fio_err[1], q.want);
            for(int i = 0; fio_answer(i, &f); i++) printf("\t[%s=%s %s]", f.name, f.text, f.unit);
            fio_close();
        }
        printf("\n");
        return;
    }
    m2_to_ascii(q.ans, a, sizeof a);
    int const h = put_words(TOP + 2, false);
    printf("%s\t%s\t%c\t%s\t%s\t%s\t%s\t%d\t%d\n", q.title, words, q.how, q.want, a, q.label, q.unit, bit[nbit - 1].line + 1, h);
}
void practise_dump(int seeds)
{
    char t[600];
    double x, v;
    int n, kind;
    while(!seeds && fgets(t, sizeof t, stdin)) {
        char *a = strchr(t, '\t'), *b = a ? strchr(a + 1, '\t') : NULL;
        if(b) {                         /* (a maths answer: its letter, the answer, what is typed) */
            t[strcspn(t, "\n")] = 0;
            *b = 0;
            q.how = t[0];
            strcpy(q.want, a + 1);
            q.sf = 3;
            q.kind = q.how == 'n' ? PR_SF3 : PR_EXACT;
            int const r = judge_maths(b + 1, why, sizeof why, &n);
            printf("%s\t%s\n", n != EV_OK ? "error" : r == PR_RIGHT ? "right" : r == PR_NEARLY ? "nearly" : "not yet", why);
            continue;
        }
        if(sscanf(t, "%lf %lf %d %d", &x, &v, &n, &kind) != 4) continue;
        int const r = practise_judge(x, v, n, kind, why, sizeof why);
        printf("%s\t%s\n", r == PR_RIGHT ? "right" : r == PR_NEARLY ? "nearly" : "not yet", why);
    }
    for(int s = NSCI; s < NSETS; s++) for(int r = 0; r < forms_in(s); r++) for(int w = 0; w < ways_of(s, r); w++) for(int k = 0; k < seeds; k++) dump_maths(s, r, w, k);
    for(int s = 0; s < NSCI; s++) for(int r = 0; r < sets[s].n; r++) for(int w = 0; w < ways_of(s, r); w++) for(int k = 0; k < seeds; k++) {
        printf("%s\t%s\t%d\t%d\t", sci_first(sets[s].s) >= 0 ? subjects[sets[s].sj].name : "", sets[s].r[r].name, w, k);
        if(!ask(s, r, w, (uint32_t)k, false)) { printf("FAIL\t%d\t%s\t%s", id_of(s, r), fio_err[0], fio_err[1]); if(id_of(s, r) >= 0 && fio_open(id_of(s, r), FIO_FRESH)) { draw_t d = { .seed = 7 }; char const *p = sets[s].r[r].ways; for(int i = w; i; i--) p = strchr(p, '|') + 1; q_free(); fill(&d, p, p + strcspn(p, "|")); printf("\t%s\t%s\tfind %s\tn=%d", fio_err[0], fio_err[1], q.find, q.n); fio_answer_t a; for(int i = 0; fio_answer(i, &a); i++) printf("\t[%s=%s %s]", a.name, a.text, a.unit); fio_close(); } printf("\n"); continue; }
        for(int i = 0; i < q.n; i++) {
            if(q.row[i].e) m2_to_ascii(q.row[i].e, t, sizeof t); else strcpy(t, q.row[i].text);
            printf("%s\v%s\v%s\v%s\f", q.row[i].name, q.row[i].sh, t, q.row[i].unit);
        }
        printf("\t%s\v%s\t%s\t%s\t%.12g\t%d%s%s%s\n", q.find, q.sh, q.text, q.unit, q.v, q.sf, q.kind & PR_EXACT ? "E" : "", q.kind & PR_TEMP ? "T" : "", q.kind & PR_LOOSE ? "L" : "");
    }
    q_free();
}
#endif
