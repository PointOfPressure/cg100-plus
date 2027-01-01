/* V210FORMLOOK: how a form that is filled in looks (formview.h) */
#include "formview.h"
#include "words.h"
#include "eqapp.h"
#include "readtext.h"
#include "catalog.h"
#include "lang.h"
#include "slide.h"
#include "popup_panel.h"
#include "gt.h"
#include <gint/display.h>
#include <ctype.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef M2_HOST
extern __attribute__((weak)) bool sim_log_on(void);        /* (the simulator says what doesn't fit: v210formlooktest) */
#endif

#define GREY 0x8410
#define ROW 21                          /* a row's height, unless what is in it is taller */
#define TOP 46
#define FOOT at_bottom(171)             /* the last row of the rows */
#define RULE at_bottom(173)
#define SAY at_bottom(175)
#define LEFT 7                          /* a row's words */
#define CUT_END "\xe5\x94"            /* … */
#define PIC_MIN 126                     /* the narrowest room for a drawing */

static struct {
    fv_look_t const *look;
    bool more;                          /* More is open */
    bool letter;                        /* something typed has a letter to find in it */
    uint32_t minus;                     /* a bit for each direction row that is empty: the - one */
    uint32_t key;                       /* what was in the form when the rest was worked out */
    bool known;
    int state;
    uint32_t found, taken, needed;
    bool typed;                         /* there is something in it: until then nothing is said of the empty rows */
    char say[90];
    bool asked;                         /* Execute was pressed and something is missing: it is said whatever row is lit */
    int off;                            /* how far the rows are scrolled, in pixels */
} vw;

bool fv_there(void) { return true; }

//--- A look's rows ------------------------------------------------------------------------

fv_row_t const *fv_row(fv_look_t const *k, int field)
{
    for(int i = 0; i < k->n; i++) if(k->row[i].field == field) return &k->row[i];
    return NULL;
}
char const *fv_says(fv_look_t const *k, int field) { fv_row_t const *r = fv_row(k, field); return r ? r->says : NULL; }

/* "Mass that falls|Front mass": the one of the first row's choice */
static int pick0;
static char const *part_of(char const *s)
{
    static char b[48][46];              /* (all the rows of a form at once: names and letters) */
    static char says[100];
    static int k;
    if(!s || !strchr(s, '|')) return s ? s : "";
    for(int i = pick0; i > 0 && strchr(s, '|'); i--) s = strchr(s, '|') + 1;
    size_t n = strcspn(s, "|");
    if(n > sizeof says - 1) n = sizeof says - 1;
    char *t = n < sizeof b[0] ? b[k = (k + 1) % 48] : says;
    memcpy(t, s, n);
    t[n] = 0;
    return t;
}
static void pick_now(fv_form_t const *f) { int const i = f->look->pick; pick0 = f->nf && f->options(i) ? f->picked(i) : 0; }
static char const *unit_now(fv_form_t const *f, int i)
{
    char const *u = f->unit(i);
    fv_row_t const *r = u && *u ? NULL : fv_row(f->look, i);
    return r && r->unit ? part_of(r->unit) : u ? u : "";
}
/* is it that row's letter, or its name? (of a row with several: any of them) */
static bool one_of(char const *s, char const *b)
{
    size_t const n = strlen(b);
    for(; s && *s && n; s += *s == '|') {
        size_t const k = strcspn(s, "|");
        if(k == n && !memcmp(s, b, n)) return true;
        s += k;
    }
    return false;
}

/* an answer's label is the look's: as it is written there, or as the engine put it into the language that is set ("Across m/s": without its unit) */
static bool said_as(char const *lab, char const *b)
{
    if(!strcmp(lab, b)) return true;
    if(!lang_cur || !lab[0] || !lab[1]) return false;
    if(!strcmp(TR(lab), b)) return true;
    char const *u = strrchr(lab, ' '), *v = strrchr(b, ' ');
    if(!u || !v || strcmp(u, v) || u - lab > 40) return false;
    char t[48];
    memcpy(t, lab, (size_t)(u - lab));
    t[u - lab] = 0;
    char const *w = lang_piece(t);
    return strlen(w) == (size_t)(v - b) && !memcmp(w, b, (size_t)(v - b));
}

/* the row an answer's label is about ("(a) R=" is R's), -1: none; name, sym: its words */
static char label_b[64];                /* a label no row and no answer of the look has */
static int label_row(fv_look_t const *k, char const *lab, fv_ans_t *o)
{
    char *const b = label_b;
    if(lab[0] == '(' && lab[1] >= 'a' && lab[1] <= 'n' && lab[2] == ')' && lab[3] == ' ') lab += 4;
    while(*lab == ' ') lab++;
    snprintf(b, sizeof label_b, "%s", lab);
    int n = (int)strlen(b);
    while(n && (b[n - 1] == '=' || b[n - 1] == ' ')) b[--n] = 0;
    *o = (fv_ans_t){ lab, b, "", FP_NONE, NULL };
    for(int i = 0; i < k->nans; i++) if(said_as(k->ans[i].lab, b)) { *o = k->ans[i]; return o->field == FP_NONE ? -1 : o->field; }
    for(int i = 0; i < k->n; i++) if(one_of(k->row[i].sym, b) || one_of(k->row[i].name, b) || (lang_cur && !strchr(k->row[i].name, '|') && said_as(k->row[i].name, b))) {
        *o = (fv_ans_t){ lab, part_of(k->row[i].name), part_of(k->row[i].sym), k->row[i].field, k->row[i].way };
        return o->field;
    }
    return -1;
}
int fv_field_of(fv_look_t const *k, char const *lab) { fv_ans_t o; return label_row(k, lab, &o); }

//--- What is typed ------------------------------------------------------------------------

static bool is_minus(item_t const *t) { return t->kind == IT_CHAR && (t->code == '-' || t->code == 0x87 || t->code == 0x99); }
/* e begins with a minus that is all of its sign: -2, -3g, -(a+b); not -2+5 */
extern bopti_image_t img_eq_execute;
static bool negative(expr_t const *e)
{
    if(!e || e->n < 2 || !is_minus(&e->it[0])) return false;
    int deep = 0;
    for(int i = 1; i < e->n; i++) {
        item_t const *t = &e->it[i];
        if(t->kind != IT_CHAR) continue;
        if(m2_opens(t->code)) deep++;
        else if(t->code == ')') deep--;
        else if(!deep && i > 1 && (t->code == '+' || is_minus(t)) && !(e->it[i - 1].kind == IT_CHAR && e->it[i - 1].code == 0x0f)) return false;
    }
    return true;
}
static void negate(expr_t *e)
{
    if(m2_empty(e)) return;
    if(negative(e)) {
        m2_delete_range(e, 0, 1);
        return;
    }
    cursor_t c = { e, 0 };
    bool sum = false;
    for(int i = 1; i < e->n; i++) sum |= e->it[i].kind == IT_CHAR && (e->it[i].code == '+' || is_minus(&e->it[i]));
    if(is_minus(&e->it[0])) sum = true;
    m2_insert_string(&c, sum ? "\x87(" : "\x87");
    if(sum) { c.pos = e->n; m2_insert_char(&c, ')'); }
}
static bool minus_now(fv_form_t const *f, int i) { return f->v[i] ? negative(f->v[i]) : vw.minus >> i & 1; }
expr_t *fv_edit(fv_form_t const *f, int i)
{
    expr_t *e = f->v[i] ? m2_copy(f->v[i], NULL, 0) : NULL;
    fv_row_t const *r = fv_row(f->look, i);
    if(e && r && r->way && negative(e)) negate(e);
    return e;
}
void fv_typed(fv_form_t const *f, int i, expr_t *e)
{
    fv_row_t const *r = fv_row(f->look, i);
    if(!r || !r->way || m2_empty(e)) return;
    if(minus_now(f, i)) negate(e);
    if(negative(e)) vw.minus |= 1u << i;
    else vw.minus &= ~(1u << i);
}
bool fv_turn_round(fv_form_t const *f, int i)
{
    fv_row_t const *r = i < f->nf ? fv_row(f->look, i) : NULL;
    if(!r || !r->way) return false;
    if(f->v[i]) negate(f->v[i]);
    vw.minus ^= 1u << i;
    if(f->v[i]) vw.minus = negative(f->v[i]) ? vw.minus | 1u << i : vw.minus & ~(1u << i);
    return true;
}

/* e on one line, if it is nothing but characters */
static bool plain(expr_t const *e, char *t, int size)
{
    for(int i = 0; i < e->n; i++) if(e->it[i].kind != IT_CHAR) return false;
    m2_to_shown(e, t, size);
    return true;
}

//--- Which rows there are -----------------------------------------------------------------

/* under More: seldom needed, or not with this choice in the first row */
static bool under(fv_row_t const *r) { return (r->flags & FV_MORE) || ((r->flags & FV_FORLET) && !vw.letter); }
/* is there a letter to find in it: k (which: that one; -1: any that has no value, t too, but g). t and x are what a formula is in, e a number, i and j a vector's */
static bool letter_in(expr_t const *e, int which)
{
    for(int i = 0; e && i < e->n; i++) {
        item_t const *t = &e->it[i];
        if(t->kind != IT_CHAR) { if(letter_in(t->a, which) || letter_in(t->b, which) || letter_in(t->c, which) || letter_in(t->d, which)) return true; continue; }
        int const c = t->code | 0x20;
        if(t->code < 0x80 && c >= 'a' && c <= 'z' && (which > 0 ? c == which : !strchr(which ? "eg" : "txeij", c))) return true;
        if(which == 'x' && t->code == 0x90) return true;
        if(which < 0 && (t->code == 0xe647 || t->code == 0xe640)) return true;      /* theta, alpha */
    }
    return false;
}
static bool any_letter(fv_form_t const *f, int which)
{
    for(int i = 0; i < f->nf; i++) if(f->v[i] && letter_in(f->v[i], which)) return true;
    return false;
}
static bool filled(fv_form_t const *f, fv_row_t const *r) { return f->v[r->field] || (f->options(r->field) && f->picked(r->field) != f->usual(r->field)); }
/* a row that says nothing here: by the engine, or by the choice it belongs to. With something typed in it, it is there all the same */
static bool pointless(fv_form_t const *f, fv_row_t const *r) { return (f->idle(r->field) || (r->only && !(r->only >> pick0 & 1))) && !f->v[r->field]; }
/* the fields in the order they are shown; at the end More (while it is closed) and Execute */
#ifdef M2_HOST
/* SIM_ROWS=1: the suites from before the forms' own look, which press the engine's rows in the engine's order: all of them, none under More; and
   each answer in the log with the label and the digits the engine gave it. (tests/v210formlooktest.py presses the rows as they are shown) */
#include <stdio.h>
extern char *getenv(char const *);
bool fv_engine_rows(void) { static int on = -1; if(on < 0) on = getenv("SIM_ROWS") != NULL; return on; }
void fv_was(int x, int y, char const *t)
{
    if(!sim_log_on || !sim_log_on()) return;
    fprintf(stderr, "TEXT %d %d ", x, y);
    for(unsigned char const *p = (unsigned char const *)t; *p; p++) fprintf(stderr, *p >= 0x20 && *p < 0x7f && *p != '\\' ? "%c" : "\\x%02x", *p);
    fputc('\n', stderr);
}
static char const *not_rounded(int i);
static void engine_answers(fv_form_t const *f, bool dec)
{
    fio_answer_t *a = malloc(sizeof *a);
    for(int i = 0; a && fv_engine_rows() && f->answer(i, a); i++) {
        char t[600];
        if(a->e && !(dec && isfinite(a->v) && a->v)) m2_to_linear(a->e, t, sizeof t);
        else if(a->e) snprintf(t, sizeof t, "%.10g", a->v);
        else snprintf(t, sizeof t, "%s", a->text);
        char all[700];
        size_t const nl = strlen(a->name);
        bool const eq = nl && !strchr("=:", a->name[nl - 1]) && a->name[nl - 1] != ' ', un = a->e && a->unit[0];
        snprintf(all, sizeof all, "%s%s%s%s%s", a->name, eq ? "=" : "", t, un && a->unit[0] != '\x9c' ? " " : "", un ? a->unit : "");
        fv_was(4, 48 + 24 * i, all);
        char const *const whole = f->ready ? not_rounded(i) : NULL;
        if(whole) { snprintf(all, sizeof all, "(%s)", whole); fv_was(4, 48 + 24 * i, all); }
        if(a->name[0] && a->e) {                /* (and as the old page drew it: the name, then the value) */
            snprintf(all, sizeof all, "%s%s", a->name, eq ? "=" : "");
            fv_was(4, 48 + 24 * i, all);
            fv_was(100, 48 + 24 * i, t);
        }
    }
    free(a);
}
#endif
static int grid_order(fv_form_t const *f, uint8_t *o, int n)
{
    o[n++] = FV_HEAD;
    for(int r = 0; r < f->grid->rows() && r < FV_LIST - FV_FIELDS - 3; r++) o[n++] = (uint8_t)(FV_TAB + r);
    return n;
}
static int order(fv_form_t const *f, uint8_t *o)
{
    fv_look_t const *k = f->look;
    int n = 0;
    if(f->grid && !f->grid->after) n = grid_order(f, o, n);
#ifdef M2_HOST
    if(fv_engine_rows()) {
        int const lead = f->nf > 9 && k->row[0].field == f->nf - 1 ? f->nf - 1 : -1;     /* (Arithmetic Series' first terms: over its numbers) */
        if(lead >= 0) o[n++] = (uint8_t)lead;
        for(int i = 0; i < f->nf; i++) if(i != lead && fv_row(k, i) && !f->idle(i)) o[n++] = (uint8_t)i;
        o[n++] = FV_EXEC;
        return n;
    }
#endif
    bool hidden = false;
    pick_now(f);
    vw.letter = any_letter(f, 0);
    for(int i = 0; i < k->n; i++) if(under(&k->row[i]) && k->row[i].field < f->nf && filled(f, &k->row[i])) vw.more = true;
    for(int i = 0; i < k->n; i++) {
        fv_row_t const *r = &k->row[i];
        if(r->field < f->nf && !pointless(f, r)) { if(under(r)) hidden = true; else o[n++] = r->field; }
        if(f->grid && f->grid->after == i + 1) n = grid_order(f, o, n);
    }
    for(int i = 0; i < k->n && hidden && vw.more; i++) {
        fv_row_t const *r = &k->row[i];
        if(under(r) && r->field < f->nf && !pointless(f, r)) o[n++] = r->field;
    }
    if(vw.more) hidden = false;
    if(hidden) o[n++] = FV_MORE_ROW;
    o[n++] = FV_EXEC;
    return n;
}
static bool shown_only(fv_form_t const *f, int at) { fv_row_t const *r = at < FV_FIELDS ? fv_row(f->look, at) : NULL; return r && (r->flags & FV_SHOWN); }
static int place_of(uint8_t const *o, int n, int at) { for(int i = 0; i < n; i++) if(o[i] == at) return i; return 0; }
int fv_first(fv_form_t const *f)
{
    uint8_t o[FV_LIST];
    int i = 0;
    order(f, o);
    while(o[i] == FV_HEAD || shown_only(f, o[i])) i++;
    return o[i];
}
int fv_step(fv_form_t const *f, int at, int d)
{
    uint8_t o[FV_LIST];
    int const n = order(f, o);
    int i = place_of(o, n, at);
    bool const held = os_extras && key_held_ms() > 0;       /* (as list_step: a held arrow stops at the end) */
    do {
        if(held && (d < 0 ? !i : i == n - 1)) return at;
        i = (i + n + d) % n;
    } while(o[i] == FV_HEAD || shown_only(f, o[i]));
    return o[i];
}
int fv_next(fv_form_t const *f, int at)
{
    uint8_t o[FV_LIST];
    int const n = order(f, o), i = place_of(o, n, at);
    if(i + 1 >= n) return FV_EXEC;
    int const next = o[i + 1];
#ifdef M2_HOST
    if(fv_engine_rows()) return next;
#endif
    fv_row_t const *r = next < FV_MORE_ROW ? fv_row(f->look, next) : NULL, *was = at < FV_MORE_ROW ? fv_row(f->look, at) : NULL;
    return next == FV_MORE_ROW || (r && under(r) && !(was && under(was))) ? FV_EXEC : next;
}
int fv_more(fv_form_t const *f)
{
    vw.more = true;
    for(int i = 0; i < f->look->n; i++) if(under(&f->look->row[i]) && f->look->row[i].field < f->nf && !f->idle(f->look->row[i].field)) return f->look->row[i].field;
    return FV_EXEC;
}
void fv_open(fv_form_t const *f)
{
    memset(&vw, 0, sizeof vw);
    vw.look = f->look;
    for(int i = 0; i < f->look->n; i++) if(f->look->row[i].flags & FV_MINUS) vw.minus |= 1u << f->look->row[i].field;
}

//--- What it will find --------------------------------------------------------------------

static uint32_t mix(uint32_t h, uint32_t v) { return (h ^ v) * 16777619u; }
uint32_t fv_hash(uint32_t h, expr_t const *e)
{
    if(!e) return mix(h, 7);
    for(int i = 0; i < e->n; i++) {
        item_t const *t = &e->it[i];
        h = mix(mix(h, t->kind), t->code);
        if(t->kind != IT_CHAR) h = fv_hash(fv_hash(fv_hash(fv_hash(h, t->a), t->b), t->c), t->d);
    }
    return mix(h, 11);
}
static uint32_t form_key(fv_form_t const *f)
{
    uint32_t h = mix(2166136261u, (uint32_t)(uintptr_t)f->look);
    for(int i = 0; i < f->nf && i < FV_FIELDS; i++) h = f->options(i) ? mix(h, (uint32_t)f->picked(i)) : fv_hash(h, f->v[i]);
    if(f->asked) h = mix(h, f->asked());
    if(f->key) h = mix(h, f->key());
    return mix(h, (uint32_t)ev_angle);
}
/* a list of rows' names after a text: with their letters; without, if they don't all fit; and as many as do */
static void names(fv_form_t const *f, char *t, int size, char const *start, uint32_t rows)
{
    int const room = FR_W - 12, dots = wd_raw_width(WD_GREY, ", ...");
    for(int pass = 0; pass < 3; pass++) {
        bool first = true, cut = false;
        snprintf(t, (size_t)size, "%s", TR(start));
        for(int i = 0; i < f->look->n && !cut; i++) {
            fv_row_t const *r = &f->look->row[i];
            if(!(rows >> r->field & 1)) continue;
            char b[90], n[60];
            snprintf(n, sizeof n, "%s", TR(part_of(r->name)));
            /* (Mass: mass; but P stays P) */
            if(n[0] >= 'A' && n[0] <= 'Z' && n[1] >= 'a' && n[1] <= 'z') n[0] = (char)(n[0] + 32);
            char const *sym = pass ? "" : part_of(r->sym), *last = strrchr(n, ' ');
            if(last && !strcmp(last + 1, sym)) sym = "";              /* (Value of y: not "value of y y") */
            snprintf(b, sizeof b, "%s%s%s%s%s", t, first ? " " : ", ", n, sym[0] ? " " : "", sym);
            if(wd_raw_width(WD_GREY, b) > room - (pass == 2 ? dots : 0) || (int)strlen(b) >= size - 6) cut = true;
            else strcpy(t, b);
            first = false;
        }
        if(!cut) return;
        if(pass == 2) strcat(t, ", ...");
    }
}
/* worked out behind the screen: a key ends it, in the middle of a trial too (busy.c); nothing of it is kept then */
static bool stop(void) { return work_stop(); }        /* (AC too, when it is Execute that asks) */
static bool settle(fv_form_t const *f, bool now, uint32_t key);
/* harmless numbers to try an empty row with, by its unit */
static char const *trial(fv_form_t const *f, int i)
{
    char const *u = unit_now(f, i);
    return !strcmp(u, "\x9c") ? "30" : !strcmp(u, "kg") ? "2" : !u[0] ? "0.5" : "3";
}
bool fv_values(fv_form_t const *f)
{
    if(f->grid) return true;
    for(int i = 0; i < f->look->n; i++) if(f->look->row[i].field < f->nf && !f->options(f->look->row[i].field)) return true;
    return false;
}
/* a part's file is damaged or gone: nothing is known of the rows, and Execute says why */
static bool quiet(fv_form_t const *f, bool now, uint32_t key)
{
    parts_hush = 1;
    bool const all = settle(f, now, key);
    if(parts_hush == 2 && all) vw.state = FV_OK, vw.found = vw.taken = vw.needed = 0, vw.typed = false, vw.say[0] = 0;
    parts_hush = 0;
    return all;
}
bool fv_settle(fv_form_t const *f, bool now)
{
    uint32_t const key = form_key(f);
    pick_now(f);
    if(vw.known && vw.key == key) return false;
    if(now) return quiet(f, true, key);
    work_begin();
    work_any_key();
    work_icon_own();
    bool const all = quiet(f, false, key);
    return !work_end() && all;
}
static bool settle(fv_form_t const *f, bool now, uint32_t key)
{
    fv_look_t const *k = f->look;
    char const *put[FV_FIELDS] = { NULL };
    char why[90] = "", w2[90];
    int field = -1, fi;
    uint32_t found = 0, taken = 0, needed = 0, junk;
    uint8_t can[FV_FIELDS], empty[FV_FIELDS];
    int ncan = 0, nempty = 0, typed = f->grid && f->grid->filled(), values = f->grid != NULL;
    for(int i = 0; i < k->n; i++) {
        fv_row_t const *r = &k->row[i];
        if(r->field >= f->nf || f->options(r->field)) continue;
        values++;
        if(f->v[r->field]) { typed++; continue; }
        if(pointless(f, r) || f->given(r->field)) continue;
        bool with = !r->with;
        for(int j = 0; j < f->nf && j < 16; j++) with |= (r->with >> j & 1) && f->v[j];
        if(r->put && with) can[ncan++] = (uint8_t)i;
        if(!under(r) && !(r->flags & FV_SOFT) && nempty < 9) empty[nempty++] = (uint8_t)i;
    }
#ifndef __sh__
    if(!typed && values && !k->speaks && getenv("SIM_TRYEMPTY")) fprintf(stderr, "EMPTY %d\n", f->solve(put, &found, why, sizeof why, &field) != FV_OK);     /* (.speaks is missing: v210formlooktest.py) */
#endif
    int state = !typed && values && !k->speaks ? FV_MISSING : f->solve(put, &found, why, sizeof why, &field);
    if(stop()) return false;
    if(!typed && values && state != FV_OK) state = FV_MISSING;       /* (OK: it has something to say to an empty form, as how to sketch a graph) */
    uint32_t const either = field == -4 ? found : 0;
    if(!typed) field = -2;
    /* an empty row that nothing finds and that has a meaning of its own: the fewest of them that make it work */
    for(int many = 1; typed && state == FV_MISSING && many <= ncan; many++) for(uint32_t set = 1; set < 1u << ncan && state == FV_MISSING; set++) {
        if(__builtin_popcount(set) != many) continue;
        if(stop()) return false;
        taken = 0;
        for(int i = 0; i < ncan; i++) { fv_row_t const *r = &k->row[can[i]]; put[r->field] = set >> i & 1 ? r->put : NULL; if(set >> i & 1) taken |= 1u << r->field; }
        state = f->solve(put, &found, w2, sizeof w2, &fi);
        if(state != FV_OK) taken = 0, state = FV_MISSING;
    }
    if(state == FV_OK && typed) {
        for(int i = 0; i < k->n; i++) { fv_row_t const *r = &k->row[i]; if((r->flags & FV_MUST) && r->field < f->nf && !(found >> r->field & 1) && !f->v[r->field] && !pointless(f, r)) needed |= 1u << r->field; }
        if(needed) state = FV_MISSING, taken = 0;
    }
    vw.say[0] = 0;
    if(!typed && values) snprintf(vw.say, sizeof vw.say, "%s", TR("Type what the question gives"));
    if(state == FV_MISSING && either) names(f, vw.say, sizeof vw.say, "[DEL] on what to find:", either);
    else if(state == FV_MISSING && typed) {
        /* what would do: one more row, or two */
        for(int i = 0; i < ncan; i++) put[k->row[can[i]].field] = k->row[can[i]].put;
        if(field >= 0 && !f->v[field] && !needed) needed = 1u << field;
        for(int two = 0; two < 2 && !needed; two++) {
            int ways = 0;
            for(int i = 0; i < nempty && ways < 2; i++) for(int j = two ? i + 1 : i; j < (two ? nempty : i + 1) && ways < 2; j++) {      /* (two ways say as much as ten) */
                if(stop()) return false;
                int const a = k->row[empty[i]].field, b = k->row[empty[j]].field;
                char const *pa = put[a], *pb = put[b];
                put[a] = trial(f, a); put[b] = trial(f, b);
                if(f->solve(put, &junk, w2, sizeof w2, &fi) != FV_MISSING) { ways++; if(ways == 1) needed = 1u << a | 1u << b; }
                put[b] = pb; put[a] = pa;
            }
            if(!ways) continue;
            if(ways > 1) { needed = 0; snprintf(vw.say, sizeof vw.say, "%s", TR(two ? "Still needed: two more values" : "Still needed: one more value")); break; }
        }
        bool pick = true;
        for(int i = 0; i < f->nf && i < FV_FIELDS; i++) if((needed >> i & 1) && !f->options(i)) pick = false;
        if(needed) names(f, vw.say, sizeof vw.say, pick ? "Choose:" : "Still needed:", needed);
        else if(!vw.say[0]) snprintf(vw.say, sizeof vw.say, "%s", why[0] && strncmp(why, "Not enough", 10) ? why : TR("Still needed: more values"));
    }
    if(state == FV_WRONG) {
        snprintf(vw.say, sizeof vw.say, "%s", why);
        if(!why[0] || field == -3 || !strncmp(why, "No solution", 11)) {    /* (the engine only knows that they don't agree) */
            uint32_t odd = 0;
            for(int i = 0; i < k->n; i++) {
                int const a = k->row[i].field;
                if(a >= f->nf || !f->v[a]) continue;
                if(stop()) return false;
                memset(put, 0, sizeof put);
                put[a] = "";
                if(f->solve(put, &junk, w2, sizeof w2, &fi) == FV_OK) odd |= 1u << a;
            }
            if(odd) names(f, vw.say, sizeof vw.say, "These don't fit together:", odd);
        }
    }
    if(work_halted()) return false;
    uint32_t given = 0;                         /* (the lengths of two strings find their angles: "finds" is for empty rows) */
    for(int i = 0; i < f->nf && i < 32; i++) if(f->v[i]) given |= 1u << i;
    vw.key = key; vw.known = true; vw.typed = typed || !values;
    vw.state = state; vw.found = state == FV_OK ? found & ~given : 0; vw.taken = taken; vw.needed = needed;
    return true;
}
static uint32_t key_drawn;              /* form_key, while the form is drawn: every row asks for it */
static bool drawing;
static bool settled(fv_form_t const *f) { return vw.known && vw.key == (drawing ? key_drawn : form_key(f)); }
int fv_state(fv_form_t const *f) { fv_settle(f, true); return vw.state; }
/* a row is empty that something could be taken for, or that may be needed */
static bool gaps(fv_form_t const *f)
{
    for(int i = 0; i < f->look->n; i++) {
        fv_row_t const *r = &f->look->row[i];
        if(r->field < f->nf && !f->options(r->field) && !f->v[r->field] && !pointless(f, r) && !f->given(r->field) && (r->put || (r->flags & FV_MUST) || !(under(r) || (r->flags & FV_SOFT)))) return true;
    }
    return f->grid != NULL;
}
bool fv_missing(fv_form_t const *f)
{
    pick_now(f);
    if(!gaps(f) && fv_values(f)) return false;      /* (every row has its value: Execute's own work says what comes of it, once) */
    return fv_state(f) == FV_MISSING && !work_halted();
}
int fv_needed(fv_form_t const *f)
{
    if(vw.state != FV_MISSING) return -1;
    vw.asked = true;
    for(int i = 0; i < f->look->n; i++) if(vw.needed >> f->look->row[i].field & 1) return f->look->row[i].field;
    return -1;
}
char const *fv_put(int i)
{
    fv_row_t const *r = vw.known && vw.look && (vw.taken >> i & 1) ? fv_row(vw.look, i) : NULL;
    return r ? r->put : NULL;
}
static fv_row_t const *taken_row(fv_form_t const *f, int n)
{
    for(int i = 0; i < f->look->n; i++) {
        fv_row_t const *r = &f->look->row[i];
        if(!r->taken || r->field >= f->nf || f->v[r->field] || pointless(f, r) || (under(r) && !(r->flags & FV_MORE))) continue;
        /* (what the engine takes so by itself counts too) */
        if((r->put ? vw.taken : ~vw.found) >> r->field & 1) if(!n--) return r;
    }
    return NULL;
}
char const *fv_taken(fv_form_t const *f, int n) { fv_row_t const *r = taken_row(f, n); return r ? r->taken : NULL; }
void fv_taken_line(fv_form_t const *f, int n, char *t, int size)
{
    fv_row_t const *r = taken_row(f, n);
    t[0] = 0;
    if(!r) return;
    char const *u = r->put ? unit_now(f, r->field) : "", *sym = part_of(r->sym);
    if(r->put && sym[0]) snprintf(t, (size_t)size, "%s: %s=%s%s", TR(r->taken), sym, r->put, *u == '\x9c' ? u : "");
    else snprintf(t, (size_t)size, "%s", TR(r->taken));
}

//--- A row --------------------------------------------------------------------------------

/* what a row shows: its words, its letter; at the right a value (text, or maths in e) with its unit and its direction, or a word in grey or blue */
typedef struct {
    char const *name, *sym, *unit, *word;
    expr_t const *e;
    expr_t *own;                        /* e, when it was made for this */
    char val[100];
    uint16_t ink;                       /* the value's */
    bool small;                         /* the value in the smaller letters: a word */
    bool turns;                         /* LEFT, RIGHT change the unit: an arrow at each side of it while it is lit */
    int (*line)(int i, int x0, int x1, int y, uint16_t c);      /* the value is the engine's own line of text: row i */
    int row;
} cell_t;
#define LINE_MIN 150                    /* the least of such a line that is seen */
#define ARROW_L "\xe6\x90"
#define ARROW_R "\xe6\x91"
static int arrows_w(void) { return 2 * (wd_raw_width(WD_GREY, ARROW_L) + 3); }

static void value_size(expr_t const *e, int *w, int *up, int *down)
{
    expr_t *s = m2_copy(e, NULL, 0);
    bool const face = m2_notes_face(true);
    m2_set_small(s);
    m2_small_mid = true;
    m2_measure(s, w, up, down);
    m2_small_mid = false;
    m2_notes_face(face);
    m2_free(s);
}
/* longer than its room (x0 on): from its start, as much as fits, and … */
static void value_draw(expr_t const *e, int x, int y, int h, uint16_t c, int x0)
{
    int w, up, down;
    expr_t *s = m2_copy(e, NULL, 0);
    bool const face = m2_notes_face(true);
    m2_set_small(s);
    m2_small_mid = m2_prob = true;
    m2_measure(s, &w, &up, &down);
    if(x >= x0) m2_draw_color(s, x, y + (h - up - down) / 2 + up, c);
    else {
        int y0, y1, l, r;
        int const end = x + w - 1 - wd_raw_width(WD_GREY, CUT_END) - 2;
        m2_clip_get(&y0, &y1, &l, &r);
        m2_clip_x(x0, end);
        m2_whole_chars = true;
        m2_draw_color(s, x0, y + (h - up - down) / 2 + up, c);
        m2_whole_chars = false;
        m2_clip_x(l, r);
        wd_raw(end + 2, y + (h - ROW) / 2 + 3, WD_GREY, c, CUT_END);
    }
    m2_small_mid = m2_prob = false;
    m2_notes_face(face);
    m2_free(s);
}
static int name_w(cell_t const *c, int size) { return wd_width(size, c->name) + (c->sym[0] ? 6 + wd_raw_width(size, c->sym) : 0); }
static int unit_gap(char const *u) { return *u == '\x9c' ? 1 : 5; }
static int right_w(cell_t const *c)
{
    int w = 0, up, down;
    if(c->line) { w = c->line(c->row, -1, 0, 0, 0); if(w > LINE_MIN) w = LINE_MIN; }
    else if(c->e) value_size(c->e, &w, &up, &down);
    else if(c->val[0]) w = wd_raw_width(c->small ? WD_GREY : WD_ROW, c->val);
    if(c->unit[0]) w += wd_raw_width(WD_GREY, c->unit) + unit_gap(c->unit) + (c->turns ? arrows_w() : 0);
    if(c->word) w += wd_width(WD_GREY, c->word) + 7;
    return w;
}
static int cell_h(cell_t const *c)
{
    if(!c->e) return ROW;
    int w, up, down;
    value_size(c->e, &w, &up, &down);
    return up + down + 3 > ROW ? up + down + 3 : ROW;
}
/* from x0 to x1 at y, h high; where its value begins */
static int cell_draw(cell_t const *c, int x0, int x1, int y, int h, bool lit, int size)
{
    uint16_t const fg = lit ? OS_WHITE : OS_BLACK, dim = lit ? OS_WHITE : GREY;
    int const ty = y + (h - ROW) / 2 + 2, ny = size == WD_ROW ? ty : ty + 1;
    if(lit) eq_bar(x0, y, x1, y + h - 1, OS_BLACK);
    int x = wd_text(x0 + LEFT, ny, size, fg, c->name);
    if(c->sym[0]) x = wd_raw(x + 6, ny, size, dim, c->sym);
    int r = x1 - 6;
    if(c->word) r = wd_right(r, ty + 1, WD_GREY, fg, TR(c->word)) - 7;
    if(c->unit[0]) {
        if(c->turns && lit) r = wd_right(r, ty + 1, WD_GREY, dim, ARROW_R) - 3;
        r = wd_right(r, ty + 1, WD_GREY, dim, c->unit);
        if(c->turns && lit) r = wd_right(r - 3, ty + 1, WD_GREY, dim, ARROW_L);
        r -= unit_gap(c->unit);
    }
    if(c->line) { int const w = c->line(c->row, x + 9, r, ty, lit ? OS_WHITE : c->ink); r = r - w < x + 9 ? x + 9 : r - w; }
    else if(c->e) {
        int w, up, down;
        value_size(c->e, &w, &up, &down);
        bool const alone = !c->name[0] && !c->sym[0] && !c->unit[0];
        if(alone) x = x0 + LEFT - 9;
        if(alone && x0 + LEFT + w < r) r = x0 + LEFT + w - 1;       /* (maths that is a line of its own starts where the words do) */
        value_draw(c->e, r - w + 1, y, h, lit ? OS_WHITE : c->ink, x + 9);
        r = r - w < x + 8 ? x + 8 : r - w;
    }
    else if(c->val[0] && !c->small && wd_raw_width(WD_ROW, c->val) > r - x - 8) {
        char t[sizeof c->val + 4];
        int n = (int)strlen(c->val);
        do { n--; if(n && (uint8_t)c->val[n - 1] >= 0xE5) n--; snprintf(t, sizeof t, "%s", c->val); snprintf(t + n, sizeof t - (size_t)n, CUT_END); } while(n && wd_raw_width(WD_ROW, t) > r - x - 8);
        r = wd_right(r, ty, WD_ROW, lit ? OS_WHITE : c->ink, t);
    }
    else if(c->val[0]) r = wd_right(r, c->small ? ty + 1 : ty, c->small ? WD_GREY : WD_ROW, lit ? OS_WHITE : c->ink, c->val);
#ifdef M2_HOST
    if(r < x + 3 && (c->e || c->val[0] || c->unit[0] || c->word) && !c->line && sim_log_on && sim_log_on()) fprintf(stderr, "OVER %s\n", c->name);
#endif
    return r;
}

//--- The rows -----------------------------------------------------------------------------

static bool equation(expr_t const *e) { for(int i = 0; i < e->n; i++) if(e->it[i].kind == IT_CHAR && e->it[i].code == '=') return true; return false; }
static void row_cell(fv_form_t const *f, int i, cell_t *c, expr_t const *typing)
{
    fv_row_t const *r = fv_row(f->look, i);
    *c = (cell_t){ .name = part_of(r->name), .sym = part_of(r->sym), .unit = "", .ink = OS_BLACK, .turns = f->turns && f->turns(i) };
    if(f->options(i)) { char o[60]; f->option(i, f->picked(i), o, sizeof o); snprintf(c->val, sizeof c->val, "%s", TR(o)); c->small = true; return; }
    if(f->line) {
        if(f->line(i, -1, 0, 0, 0)) { c->line = f->line; c->row = i; }
        else if(r->none) { snprintf(c->val, sizeof c->val, "%s", TR(r->none)); c->small = true; c->ink = GREY; }
        return;
    }
    if(typing) { c->unit = unit_now(f, i); if(r->way) c->word = r->way[minus_now(f, i) ? 3 : 1]; if(c->word && !c->word[0]) c->word = NULL; return; }
    expr_t const *e = f->v[i];
    if(e) {
        if(!equation(e)) c->unit = unit_now(f, i);      /* (tan(theta)=3/4 is no number of degrees) */
        if(!plain(e, c->val, sizeof c->val)) c->e = e;
        if(f->carried(i)) c->ink = EQ_BLUE;
        if(!r->way) return;
        bool const neg = negative(e);
        if(neg && !c->e) memmove(c->val, c->val + 1, strlen(c->val));
        else if(neg && (c->own = m2_copy(e, NULL, 0))) { m2_delete_range(c->own, 0, 1); c->e = c->own; }
        if(strcmp(c->val, "0") && r->way[neg ? 3 : 1][0]) c->word = r->way[neg ? 3 : 1];
        return;
    }
    if(f->given(i)) { c->unit = unit_now(f, i); snprintf(c->val, sizeof c->val, "%s", f->given(i)); return; }
    c->small = true;
    char const *t = NULL;
    if(settled(f) && vw.state == FV_OK && vw.typed && (vw.found >> i & 1)) { t = "finds it"; c->ink = EQ_BLUE; }
    else if(settled(f) && vw.state == FV_MISSING && (vw.needed >> i & 1)) { t = "needed"; c->ink = EQ_BLUE; }
    else if(r->none && (settled(f) || (f->look->draw && vw.known && vw.look == f->look)) && vw.state == FV_OK && vw.typed) {      /* (it stays while the next answer is looked for: no drawing moves for that) */ t = r->none; c->ink = GREY; }
    if(t) snprintf(c->val, sizeof c->val, "%s", TR(t));
    else c->unit = unit_now(f, i);
    /* turned round before anything is typed: which way it is now */
    if(r->way && (vw.minus >> i & 1) != !!(r->flags & FV_MINUS) && !(t && c->ink == EQ_BLUE && !strcmp(t, "finds it"))) {
        if(t) c->val[0] = 0, c->unit = unit_now(f, i);
        c->word = r->way[vw.minus >> i & 1 ? 3 : 1];
        if(!c->word[0]) c->word = NULL;
    }
}

/* the typed line's cursor, in a copy of the line */
static bool same_place(expr_t *copy, expr_t const *e, cursor_t const *c, cursor_t *o)
{
    if(e == c->e) { *o = (cursor_t){ copy, c->pos }; return true; }
    for(int i = 0; e && copy && i < e->n; i++) {
        item_t const *a = &e->it[i], *b = &copy->it[i];
        if(a->kind != IT_CHAR && (same_place(b->a, a->a, c, o) || same_place(b->b, a->b, c, o) || same_place(b->c, a->c, c, o) || same_place(b->d, a->d, c, o))) return true;
    }
    return false;
}
/* what is typed, its end at r, not further left than x0 */
static void typed_draw(expr_t const *e, cursor_t const *c, int x0, int r, int y, int h)
{
    int const tex = rt_typing();
    M2_TEX(tex);
    expr_t *s = m2_copy(e, NULL, 0);
    cursor_t at = { s, 0 };
    if(!s) return;
    same_place(s, e, c, &at);
    bool const face = m2_notes_face(true);
    if(tex < 0) m2_set_small(s);
    m2_small_mid = true;
    int w, up, down;
    m2_measure(s, &w, &up, &down);
    int x = r - w - 3;
    if(x < x0) x = x0;
    field_lmark_bare = true;
    field_line(s, &at, x, r + 1, y + (h - up - down) / 2 + up, y, y + h - 1);
    field_lmark_bare = false;
    m2_small_mid = false;
    m2_notes_face(face);
    m2_free(s);
}

#define LONG_VAL 250                    /* a longer value is cut: the names don't get smaller for it */
typedef struct { int right, size; bool pic, bar; int first; } plan_t;       /* the rows' last column; the names' letters; is there a drawing, a scroll bar */
/* how wide the rows are: beside a drawing as narrow as they can be, without one all of it */
static void plan(plan_t *p, cell_t *(*cell)(void *w, int i), void *who, int n, bool draw, int high)
{
    int const most = FR_W - 1 - PIC_MIN;
    p->bar = high > FOOT - TOP + 1;
    p->pic = false;
    p->size = WD_ROW;
    p->right = list_end(p->bar);
    for(int size = WD_ROW; size <= WD_GREY; size++) {
        int need = 0;
        for(int i = 0; i < n; i++) { cell_t const *c = cell(who, i); if(!c) continue; int v = right_w(c); if(!draw && v > LONG_VAL) v = LONG_VAL; int const w = LEFT + name_w(c, size) + 9 + v + 6; if(w > need) need = w; }
        need += p->bar ? 5 : 0;
        if(draw && need <= most) { p->pic = true; p->size = size; p->right = (need < 214 ? 214 : need) - (p->bar ? 5 : 0); return; }
        if(!draw && need <= FR_W) { p->size = size; return; }
    }
    if(draw) plan(p, cell, who, n, false, high);
    else p->size = WD_GREY;
}
static void scroll_bar(int right, int high)
{
    int const room = FOOT - TOP + 1, y0 = TOP + room * vw.off / high, y1 = TOP + room * (vw.off + room) / high - 1;
    eq_bar(right + 3, y0, right + 3, y1, OS_BLACK);
    eq_bar(right + 2, y0 + 1, right + 4, y1 - 1, OS_BLACK);
}
/* the line over the tabs. Longer than the screen in this language: as many of its sentences, or parts, as fit (all of it is in
   Input Descriptions) */
static bool short_word(char const *t, int dot)      /* "e.g.", in every language: its dot ends no sentence */
{
    static char const *const w[] = { "e.g", "bijv", "ex", "ej", "es", "afw", "gem", "i.e", "dev", "st" };
    for(unsigned i = 0; i < sizeof w / sizeof *w; i++) {
        int const n = (int)strlen(w[i]);
        if(dot >= n && !memcmp(t + dot - n, w[i], (size_t)n) && (dot == n || strchr(" .(", t[dot - n - 1]))) return true;
    }
    return false;
}
static void sentence(char const *s)
{
    if(!s || !*s) return;
    int const room = FR_W - 8;
    char t[160];
    snprintf(t, sizeof t, "%s", s);
    if(wd_raw_width(WD_GREY, t) > room) {
        int stop = 0, part = 0, word = 0, deep = 0;
        for(int i = 1; t[i]; i++) {
            deep += (t[i - 1] == '(') - (t[i - 1] == ')');
            if(t[i] != ' ' && t[i + 1]) continue;
            char const was = t[i];
            if(was == ' ') t[i] = 0;
            bool const ok = wd_raw_width(WD_GREY, t) <= room;
            t[i] = was;
            if(!ok) break;
            if(deep > 0) continue;      /* (never half of what is in brackets) */
            bool const shortened = t[i - 1] == '.' && short_word(t, i - 1);
            if(shortened) continue;
            if(t[i - 1] == '.') stop = i - 1; else if(strchr(":,;", t[i - 1])) part = i - 1; else if(t[i] == ' ' && t[i + 1] == '(') part = i; else word = i;
        }
        t[stop ? stop : part ? part : word] = 0;
#ifdef M2_HOST
        if(sim_log_on && sim_log_on()) fprintf(stderr, "CUT %s%s << %s\n", stop || part ? "" : "WORD ", t, s);
#endif
    }
    eq_bar(0, RULE, FR_W - 1, RULE, GREY);
    char *const eg = strchr(t, '^') ? strstr(t, "e.g. ") : NULL;
    expr_t *const e = eg ? fio_expr(eg + 5) : NULL;
    if(e) {                             /* y=k^x: its power raised */
        eg[5] = 0;
        int const x = wd_raw(5, SAY, WD_GREY, OS_BLACK, t);
        value_draw(e, x, SAY - 3, 17, OS_BLACK, 0);
        m2_free(e);
        return;
    }
    wd_raw(5, SAY, WD_GREY, OS_BLACK, t);
}
static char const *line_says(fv_form_t const *f, int at)
{
    static char t[90];
    bool const ok = settled(f);
    if(ok && vw.state == FV_WRONG) return vw.say;
    fv_row_t const *r = at < FV_MORE_ROW ? fv_row(f->look, at) : NULL;
    if(ok && vw.state == FV_MISSING && vw.say[0] && (vw.asked || !r || (r->flags & FV_PLAIN) || (vw.needed >> at & 1))) return vw.say;
    if(r) return r->flags & FV_PLAIN ? NULL : TR(part_of(r->says));
    if(at != FV_EXEC || !ok || vw.state != FV_OK || !vw.found) return NULL;
    names(f, t, sizeof t, "Finds:", vw.found);
    return t;
}

#ifdef M2_HOST
static fv_look_t const *look_said;
#endif
typedef struct { fv_form_t const *f; uint8_t o[FV_LIST]; int n; cell_t c[FV_LIST]; } rows_t;
static cell_t *form_cell(void *w, int i) { rows_t *r = w; return r->o[i] < FV_FIELDS ? &r->c[i] : NULL; }

/* a table: its heads or one of its rows at y, h high; lit: the lit column (-1: none), typing: what is typed there */
static int grid_x(fv_grid_t const *g, int c, int right)
{
    int x0 = 0;
    for(int r = 0; g->name && r < g->rows(); r++) { int const w = LEFT + wd_width(WD_ROW, g->name(r)) + 9; if(w > x0) x0 = w; }
    return x0 + (right - x0) * c / g->cols();
}
static void grid_row(fv_grid_t const *g, int r, int right, int y, int h, bool lit, expr_t const *typing, cursor_t const *cur)
{
    int const n = g->cols(), ty = y + (h - ROW) / 2 + 2;
    if(r >= 0 && g->name) wd_text(LEFT, ty, WD_ROW, OS_BLACK, g->name(r));
    for(int c = 0; c < n; c++) {
        int const x = grid_x(g, c, right), x1 = c + 1 < n ? grid_x(g, c + 1, right) - 1 : right;
        if(r < 0) { wd_text(x + LEFT, ty + 1, WD_GREY, GREY, g->head(c)); continue; }
        if(c) eq_bar(x, y, x, y + h - 1, GREY);
        bool const here = lit && c == *g->col;
        if(here && typing) { typed_draw(typing, cur, x + LEFT, x1 - 5, y, h); continue; }
        if(here) eq_bar(x + (c > 0), y, x1, y + h - 1, OS_BLACK);
        if(g->draw) { g->draw(r, x + LEFT, x1 - 5, ty, here ? OS_WHITE : OS_BLACK); continue; }
        char t[100];
        g->cell(r, c, t, sizeof t);
        int const size = wd_raw_width(WD_ROW, t) <= x1 - x - LEFT - 5 ? WD_ROW : WD_GREY;
        m2_clip_x(x, x1);
        wd_raw(x + LEFT, size == WD_ROW ? ty : ty + 1, size, here ? OS_WHITE : OS_BLACK, t);
        m2_clip_x(-1000, 1000);
    }
    if(r < 0) eq_bar(0, y + h - 1, right, y + h - 1, GREY);
}

/* with the + off whole rows only, as Casio's lists are (page_row cuts them at the page's ends otherwise) */
static void whole(int *top, int h) { if(!os_extras && *top < vw.off && *top + h > vw.off) vw.off = *top + h; *top += h; }
static bool fits(int y, int h) { return os_extras || (y >= TOP && y + h <= FOOT + 2) || h > FOOT - TOP; }
static void form_page(fv_form_t const *f, int at, expr_t const *typing, cursor_t const *cur)
{
    rows_t *q = calloc(1, sizeof *q);
#ifdef M2_HOST
    if(f->was && fv_engine_rows()) f->was(false);
    if(look_said != f->look && sim_log_on && sim_log_on()) {      /* the look as it is written, once */
        look_said = f->look;
        fprintf(stderr, "LOOK\t%s\t%s\t%s\t%s\n", f->title, f->look->what ? f->look->what : "", f->look->when ? f->look->when : "", f->look->like ? f->look->like : "");
        for(int i = 0; i < f->look->n; i++) { fv_row_t const *r = &f->look->row[i]; fprintf(stderr, "LOOKROW\t%d\t%d\t%s\t%s\t%s\n", r->field, r->flags, r->name, r->sym, r->says ? r->says : ""); }
        fprintf(stderr, "LOOKEND\t%d\n", f->nf);
        for(int i = 0; i < f->look->n + f->look->nans; i++) {               /* and each short word in the language that is set */
            fv_row_t const *r = i < f->look->n ? &f->look->row[i] : NULL;
            fv_ans_t const *a = r ? NULL : &f->look->ans[i - f->look->n];
            char const *w[] = { r ? r->name : a->name, r ? r->none : NULL, r && r->way ? r->way[0] : a && a->way ? a->way[0] : NULL, r && r->way ? r->way[1] : a && a->way ? a->way[1] : NULL };
            for(int j = 0; j < 4; j++) for(char const *s = w[j]; s && *s; ) {
                char b[90];
                int n = 0;
                while(s[n] && s[n] != '|' && n < 89) { b[n] = s[n]; n++; }
                b[n] = 0;
                fprintf(stderr, "LOOKTR\t%s\t%s\n", b, TR(b));
                s += n + (s[n] == '|');
            }
        }
    }
#endif
    f->page(false);
    if(!q) return;
    q->f = f;
    pick_now(f);
    q->n = order(f, q->o);
    key_drawn = form_key(f);
    drawing = true;
    int high = 0, y0 = 0, lit_h = ROW, lit = place_of(q->o, q->n, at);
    for(int i = 0; i < q->n; i++) {
        int h = ROW;
        if(q->o[i] >= FV_TAB && q->o[i] < FV_MORE_ROW && i == lit && typing) { cell_t t = { .e = typing }; h = cell_h(&t); }
        if(q->o[i] < FV_FIELDS) {
            row_cell(f, q->o[i], &q->c[i], i == lit ? typing : NULL);
            h = cell_h(&q->c[i]);
            if(i == lit && typing) { cell_t t = { .e = typing }; int const a = cell_h(&t); if(a > ROW) h = a; }
        }
        if(i == lit) y0 = high, lit_h = h;
        high += h;
    }
    plan_t p;
    plan(&p, form_cell, q, q->n, f->look->draw != NULL, high);
    /* the lit row on the screen, and a little of what is next */
    int const room = FOOT - TOP + 1;
    if(y0 + lit_h - vw.off > room) vw.off = y0 + lit_h - room;
    if(y0 < vw.off) vw.off = y0;
    if(lit && q->o[lit - 1] == FV_HEAD && y0 - ROW < vw.off) vw.off = y0 - ROW;          /* (the first row of a table: its heads with it) */
    if(vw.off > high - room) vw.off = high > room ? high - room : 0;
    for(int i = 0, t = 0; i < lit; i++) whole(&t, q->o[i] < FV_FIELDS ? cell_h(&q->c[i]) : ROW);
    wd_text(4, 25, WD_ROW, EQ_BLUE, f->title);
    if(f->note) {       /* (only where the title leaves room) */
        char const *const s = TR("[FORMAT]: Notes");
        int const x = FR_W - 3 - wd_width(WD_GREY, s);
        if(x > 4 + wd_width(WD_ROW, f->title) + 8) wd_text(x, 25, WD_GREY, GREY, s);
    }
    if(p.pic && fp_make(f, f->look->draw, p.right + (p.bar ? 7 : 3), 28, FR_W - 2, FOOT, false, key_drawn ^ (uint32_t)wd_smooth() ^ (uint32_t)lang_cur << 8 ^ vw.minus << 12 ^ (settled(f) && vw.state == FV_OK ? mix(5, vw.found) : 0))) fp_show(at);
    int y = TOP - vw.off;
    for(int i = 0; i < q->n; i++) {
        int const o = q->o[i];
        cell_t const *c = &q->c[i];
        int h = o < FV_FIELDS ? cell_h(c) : ROW;
        bool const on = i == lit;
        if(on) h = lit_h;
        if((on || fits(y, h)) && page_row(y, h, TOP, FOOT)) {
            if(o == FV_EXEC) dsubimage(FR_X + (p.right < FR_W - 5 ? p.right : FR_W - 5) - 90, FR_Y + y, &img_eq_execute, 0, on ? 25 : 1, 90, 21, DIMAGE_NONE);
            else if(o >= FV_HEAD && o < FV_MORE_ROW) grid_row(f->grid, o - FV_TAB, p.right, y, h, on, on ? typing : NULL, cur);
            else if(o == FV_MORE_ROW) {
                cell_t m = { .name = "More", .sym = "", .unit = "", .ink = GREY, .small = true };
                int const left = p.right - 6 - LEFT - wd_width(p.size, "More") - 12;
                for(int k = 0; k < f->look->n; k++) {
                    fv_row_t const *r = &f->look->row[k];
                    char b[100], nm[48];
                    if(!under(r) || r->field >= f->nf || pointless(f, r)) continue;
                    snprintf(nm, sizeof nm, "%s", TR(part_of(r->name)));
                    if(nm[0] >= 'A' && nm[0] <= 'Z' && nm[1] >= 'a' && nm[1] <= 'z') nm[0] = (char)(nm[0] + 32);
                    snprintf(b, sizeof b, "%s%s%s", m.val, m.val[0] ? ", " : "", nm);
                    if(strlen(b) > 95 || wd_raw_width(WD_GREY, b) > left) continue;
                    strcpy(m.val, b);
                }
                cell_draw(&m, 0, p.right, y, h, on, p.size);
            }
            else {
                int right = p.right;
                if(on && typing) {      /* (a long line: over the drawing, as far as it needs) */
                    int w, up, down;
                    value_size(typing, &w, &up, &down);
                    int need = LEFT + name_w(c, p.size) + 9 + w + 6 + right_w(c) + 6;
                    if(need > FR_W - 1) need = FR_W - 1;
                    if(need > right && !(p.bar && !p.pic)) {
                        if(p.pic) eq_bar(right + (p.bar ? 6 : 0), y, need + 3, y + h - 1, OS_WHITE);
                        right = need;
                    }
                }
                int const r = cell_draw(c, 0, right, y, h, on && !typing, p.size);
                if(on && typing) typed_draw(typing, cur, LEFT + name_w(c, p.size) + 9, r, y, h);
            }
            page_row_end();
        }
        y += h;
    }
    if(p.bar) scroll_bar(p.right, high);
    char const *const hint = f->hint ? f->hint() : NULL;
    if(hint) sentence(TR(hint));
    else if(!typing) sentence(line_says(f, at));
    drawing = false;
    vw.asked = false;
    if(typing && !hint) { fv_row_t const *r = at < FV_MORE_ROW ? fv_row(f->look, at) : NULL; if(r && !(r->flags & FV_PLAIN)) sentence(TR(part_of(r->says))); }
    for(int i = 0; i < q->n; i++) m2_free(q->c[i].own);
    free(q);
}

/* a diagram's letters stay capitals */
static bool caps_on(fv_form_t const *f) { bool const was = m2_lower; if(f->caps) m2_lower = false; return was; }
void fv_draw(fv_form_t const *f, int at, expr_t const *typing, cursor_t const *cur)
{
    bool const was = caps_on(f);
    form_page(f, at, typing, cur);
    m2_lower = was;
}

//--- The answer ---------------------------------------------------------------------------

typedef struct {
    char name[64], sym[16], unit[32];
    char full[128], sf3[80];            /* all its digits; to 3 significant figures ("" the same) */
    expr_t *ed;                         /* a line of maths in decimals, for FORMAT */
    expr_t *e, *e3;                     /* as maths, when it is more than a number; its decimals to 3 significant figures (NULL: it has none longer) */
    char const *const *way;
    uint8_t field;
    bool then;                          /* it is a time: what comes after it is then */
    bool minus, zero, text;             /* text: a line of words (in full) */
} ans_t;
static struct { ans_t *a; int n; bool all; fv_look_t const *look; } res;       /* all: FORMAT: every digit, a decimal */
#define ANSWERS 40

/* to 3 significant figures, as an exam writes it: 4.90, 0.0342, 1270. false: v has no more than that as it is */
#ifdef M2_HOST
static char const *not_rounded(int i) { return i < res.n && res.a[i].sf3[0] ? res.a[i].full : NULL; }
#endif
static bool to_3(double v, char *t, int size)
{
    double const a = fabs(v);
    if(!isfinite(v) || a >= 1e7 || (a && a < 1e-4)) return false;
    if(!a || (a == floor(a) && a < 1e6)) return false;
    int d = 2 - (int)floor(log10(a));
    double p = pow(10, d);
    if(fabs(v * p - round(v * p)) < 1e-9 * (1 + fabs(v * p))) return false;
    double r = round(a * p * (1 + 1e-12)) / p;
    if(r > 0 && floor(log10(r) + 1e-12) > floor(log10(a))) d--;
    char how[12];
    snprintf(how, sizeof how, "%%.%df", d > 0 ? d : 0);
    snprintf(t, (size_t)size, how, r);
    if(v < 0) { memmove(t + 1, t, strlen(t) + 1); t[0] = '\x87'; }
    return true;
}
static bool a_number(char const *t)
{
    if(!*t) return false;
    for(; *t; t++) if(!((*t >= '0' && *t <= '9') || *t == '.' || *t == '-' || *t == '\x87')) return false;
    return true;
}
void fv_result_free(void)
{
    for(int i = 0; i < res.n; i++) { m2_free(res.a[i].e); m2_free(res.a[i].e3); m2_free(res.a[i].ed); }
    free(res.a);
    res.a = NULL;
    res.n = 0;
}
/* the numbers in a sentence, no longer than they need be: 63.43494882 is 63.4 */
static void short_numbers(char *t)
{
    for(char *p = t; *p; ) {
        int n = 0, digits = 0;
        bool dot = false;
        while((p[n] >= '0' && p[n] <= '9') || p[n] == '.') { digits += p[n] != '.'; dot |= p[n] == '.'; n++; }
        char s[32];
        if(dot && digits > 5 && to_3(strtod(p, NULL), s, sizeof s) && (int)strlen(s) < n) {
            int const k = (int)strlen(s);
            memcpy(p, s, (size_t)k);
            memmove(p + k, p + n, strlen(p + n) + 1);
            n = k;
        }
        p += n ? n : 1;
    }
}
static bool all_digits;                 /* (how many are right is what the form finds: none is cut) */
static void short_text(ans_t *o)
{
    if(all_digits) return;
    if(strlen(o->full) >= sizeof o->sf3) { short_numbers(o->full); return; }
    strcpy(o->sf3, o->full);
    short_numbers(o->sf3);
    if(!strcmp(o->sf3, o->full)) o->sf3[0] = 0;
}
/* t as an expression, its roots roots: (5+\x86(13))/2 */
static expr_t *roots_drawn(char const *t)
{
    char b[200];
    int n = 0;
    for(; *t && n < (int)sizeof b - 5; t++) if(*t == '\x86' && t[1] == '(') { memcpy(b + n, "sqrt", 4); n += 4; } else b[n++] = *t;
    b[n] = 0;
    return fio_expr(b);
}
static int closes(char const *t)         /* t is a (: how far on its ) is, 0: it has none */
{
    int deep = 0;
    for(int n = 0; t[n]; n++) if(t[n] == '(') deep++; else if(t[n] == ')' && !--deep) return n;
    return 0;
}
static int run_of(char const *t)         /* the letters and digits t starts with */
{
    int n = 0;
    while(1) {
        if(isalnum((unsigned char)t[n]) || t[n] == '.' || (uint8_t)t[n] == 0x90) n++;
        else if((uint8_t)t[n] == 0xe6 && (uint8_t)t[n + 1] >= 0x40 && (uint8_t)t[n + 1] < 0x5a) n += 2;
        else return n;
    }
}
/* a line of words with maths in it ("On x>=5: y=\x86(x-5)"): the maths t starts with, a root, a fraction or a power, as an expression; *n: how much of t it is.
   NULL: it starts with words, *n of them (0: at its end) */
static expr_t *maths_at(char const *t, int *n)
{
    int k = 0;
    for(; t[k]; k++) {
        if(k && (isalnum((unsigned char)t[k - 1]) || t[k - 1] == '.') && isalnum((unsigned char)t[k])) continue;     /* (inside a word) */
        int all = 0;
        if(t[k] == '\x86' && t[k + 1] == '(') { int const c = closes(t + k + 1); all = c ? c + 2 : 0; }
        else {
            int a = 0;
            if(t[k] == '(') { a = closes(t + k); a += a > 0; }
            else a = run_of(t + k);
            int const d = a && t[k] != '(' && (t[k + a] == '\xb9' || t[k + a] == '/') ? run_of(t + k + a + 1) : 0;
            if(d && (t[k + a] == '\xb9' || (t[k + a + 1 + d] == '(' && isdigit((unsigned char)t[k + a + 1])))) all = a + 1 + d;          /* 1\xb9\xe6\x40, 0.25/2(0+1) */
            else if(a && (t[k + a] == '\xb9' ? t[k] == '(' : t[k + a] == '^') && t[k + a + 1] == '(') { int const c = closes(t + k + a + 1); all = c ? a + c + 2 : 0; }
        }
        if(!all || all > 100) continue;
        if(k) break;
        char b[104];
        memcpy(b, t, (size_t)all);
        b[all] = 0;
        for(char *p = b; *p; p++) if(*p == '\xb9') *p = '/';
        expr_t *e = roots_drawn(b);
        char *const bar = strchr(b, '/');
        if(!e && bar && b[0] != '(' && (e = m2_new(NULL, 0, false))) {      /* (Greek letters: no line that can be worked out) */
            cursor_t c = { e, 0 };
            *bar = 0;
            m2_insert_template(&c, IT_FRAC);
            m2_insert_string(&c, b);
            m2_right(&c);
            m2_insert_string(&c, bar + 1);
        }
        if(e) { *n = all; return e; }
    }
    *n = k;
    return NULL;
}
/* 5e^(0.927295218i): the decimals in it to 3 significant figures; NULL: it has none that long */
static expr_t *short_maths(expr_t *e)
{
    char was[200], t[200], again[200];
    m2_to_linear(e, was, sizeof was);
    if(strlen(was) > sizeof was - 8) return NULL;
    strcpy(t, was);
    short_numbers(t);
    if(!strcmp(t, was)) return NULL;
    expr_t *r = fio_expr(was);          /* (only where the text says all there is) */
    if(!r) return NULL;
    m2_to_linear(r, again, sizeof again);
    m2_free(r);
    return strcmp(was, again) ? NULL : fio_expr(t);
}
bool fv_decimals(void) { return res.a && res.all; }
static char const *text_of(ans_t const *a) { return a->sf3[0] && !res.all ? a->sf3 : a->full; }
/* a line of words that is an answer all the same: "(b) F=-R=10i-5j N", "26.6\x9c above i": the look has a name for what is before
   its last "=", or (lab "*above i") for what it ends with */
static bool named_line(fv_look_t const *k, char *t, fv_ans_t *w)
{
    char *eq = strrchr(t, '=');
    for(int i = 0; i < k->nans; i++) {
        char const *lab = k->ans[i].lab;
        for(int own = 0; own < (lang_cur ? 2 : 1) && lab[0] == '*'; own++) {
            char const *end = own ? TR(lab + 1) : lab + 1;
            size_t const n = strlen(t), l = strlen(end);
            if(l && n > l && !strcmp(t + n - l, end)) { *w = k->ans[i]; return true; }
        }
    }
    if(!eq) return false;
    char b[64];
    fv_ans_t o;
    snprintf(b, sizeof b, "%s", t);
    if(eq - t >= (int)sizeof b) return false;
    b[eq - t] = 0;
    label_row(k, b, &o);
    for(int i = 0; i < k->nans; i++) if(k->ans[i].name == o.name) { *w = o; memmove(t, eq + 1, strlen(eq)); return true; }
    return false;
}
/* t, as it is rounded, says all of v: 4.80 for 4.8, 1.5\xa9 10^-3 for 0.0015 */
static bool same_digits(char const *t, double v)
{
    char a[16], b[24];
    int n = 0;
    for(; *t && *t != '\xa9' && n < 14; t++) if(*t >= '0' && *t <= '9' && (n || *t != '0')) a[n++] = *t;
    while(n && a[n - 1] == '0') n--;
    a[n] = 0;
    snprintf(b, sizeof b, "%.9e", fabs(v));
    int m = 1;
    for(int i = 2; b[i] >= '0' && b[i] <= '9'; i++) b[m++] = b[i];
    while(m && b[m - 1] == '0') m--;
    b[m] = 0;
    return !strcmp(a, b);
}
/* x=30, 90, and 150, 270 on the engine's next line: one row while it fits, else a row of its own under it, never a line of words. Fractions stay fractions */
static bool goes_on(fv_form_t const *f, fio_answer_t const *a, ans_t *b, ans_t *o)
{
    size_t const n = strlen(b->full);
    char p[128];
    if(b->text || !n || b->full[n - 1] != ',') return false;
    expr_t *e = a->e && !plain(a->e, p, sizeof p) ? m2_copy(a->e, NULL, 0) : NULL;
    int w, up, down;
    if(n + strlen(o->full) + 2 < sizeof b->full) {
        expr_t *all = NULL;
        if(b->e || e) {
            all = b->e ? m2_copy(b->e, NULL, 0) : m2_new(NULL, 0, false);
            if(all) {
                cursor_t c = { all, all->n };
                if(!b->e) m2_insert_string(&c, b->full);
                m2_insert_char(&c, ' ');
                if(e) m2_insert_expr(&c, e); else m2_insert_string(&c, o->full);
            }
        }
        snprintf(p, sizeof p, "%s %s", b->full, o->full);
        if(all) value_size(all, &w, &up, &down); else w = wd_raw_width(WD_ROW, p);
        if(w + wd_width(WD_ROW, b->name) + wd_raw_width(WD_GREY, b->sym) + 40 < (f->look->draw ? 210 : FR_W)) {
            char s[160];
            snprintf(s, sizeof s, "%s %s", b->sf3[0] ? b->sf3 : b->full, o->full);
            strcpy(b->full, p);
            short_numbers(s);
            b->sf3[0] = 0;
            if(!all && strcmp(s, p) && strlen(s) < sizeof b->sf3) strcpy(b->sf3, s);
            m2_free(b->e);
            b->e = all;
            m2_free(e);
            memset(o, 0, sizeof *o);
            return true;
        }
        m2_free(all);
    }
    o->e = e;
    o->text = false;
    if(!e) {
        snprintf(p, sizeof p, "%s", o->full);
        short_numbers(p);
        if(strcmp(p, o->full) && strlen(p) < sizeof o->sf3) strcpy(o->sf3, p);
    }
    return true;
}
/* the engine's "(b) ": which part of its Working an answer is from, nothing to who reads the answer */
/* a value that is one fraction, "256\xe6\x4f/3", "-3/4": with its bar; NULL: it isn't one (km/h, 1/2 or 3) */
static expr_t *one_fraction(char const *s)
{
    char t[48], *bar = NULL;
    if(strlen(s) >= sizeof t) return NULL;
    strcpy(t, s);
    bool const less = *t == '-' || (uint8_t)*t == 0x87;
    for(char *p = t + less; *p; p++) {
        if(*p == '/') { if(bar || p == t + less || !p[1]) return NULL; bar = p; }
        else if(*p == '\xe6' && p[1] == '\x4f') p++;
        else if(!isdigit((uint8_t)*p) && *p != '\x86') return NULL;
    }
    expr_t *e = bar ? m2_new(NULL, 0, false) : NULL;
    if(!e) return NULL;
    *bar = 0;
    cursor_t c = { e, 0 };
    if(less) m2_insert_char(&c, 0x87);
    m2_insert_template(&c, IT_FRAC);
    m2_insert_string(&c, t + less);
    m2_right(&c);
    m2_insert_string(&c, bar + 1);
    return e;
}
static char const *no_part(char const *s) { return s[0] == '(' && s[1] >= 'a' && s[1] <= 'n' && s[2] == ')' && s[3] == ' ' ? s + 4 : s; }
/* w\xe5\xc3-4w\xe5\xc2-20w+48=0, -4<=f(x)<=5: maths and no word, the answer itself (not "H0: p=0.5", not "x=3 or 5") */
static bool is_equation(char const *s)
{
    int run = 0, letters = 0;
    for(char const *p = s; *p; p++) {
        if(*p == ' ' || *p == ':' || *p == ',') return false;
        run = isalpha((uint8_t)*p) ? run + 1 : 0;
        if(run > 2) return false;
        letters += run == 1 || (uint8_t)*p == 0x90;
    }
    return letters > 0 && strlen(s) > 5;
}
static bool sums_to(char const *s)      /* "(x-3)\xe5\xc2+(y+2)\xe5\xc2" and "H0: p": what is before the = is no name of what is after it */
{
    if(s[0] == 'H' && (strstr(s, ": ") == s + 2 || strstr(s, ": ") == s + 3)) return true;
    if(strstr(s, ", ") && strstr(s, ": ")) return true;         /* "+: 4, -: 1, n" */
    bool digits = s[0] != 0;
    int deep = 0, run = 0;
    bool word = false;
    for(char const *p = s; *p && *p != '='; p++) word |= (run = isalpha((uint8_t)*p) ? run + 1 : 0) > 2;
    for(char const *p = s; *p && *p != '='; p++) {
        digits &= *p >= '0' && *p <= '9';
        deep += *p == '(' ? 1 : *p == ')' ? -1 : 0;
        if(p > s && !deep && (*p == '+' || (uint8_t)*p == 0x87 || (uint8_t)*p == 0x99 || (*p == '-' && !word)) && p[-1] != ' ') return true;
    }
    return digits;
}
/* an answer that is maths and no more: "(b) 1-x+..." and "(x-3)\xe5\xc2+(y+2)\xe5\xc2=25" are shown whole, from the left */
static void whole_line(ans_t *o, char const *before, fio_answer_t const *a)
{
    char p[128];
    char const *s = no_part(before);
    if(!s[0] || (a->e && plain(a->e, p, sizeof p) && !is_equation(s))) {
        snprintf(p, sizeof p, "%s", o->full);
        snprintf(o->full, sizeof o->full, "%s%s%s", s, s[0] && s[strlen(s) - 1] != '=' ? "=" : "", no_part(p));
        o->text = true;
        return;
    }
    expr_t *e = m2_new(NULL, 0, false);
    if(!e) { o->text = true; return; }
    cursor_t c = { e, 0 };
    m2_insert_string(&c, s);
    if(s[strlen(s) - 1] != '=') m2_insert_char(&c, '=');
    if(a->e) m2_insert_expr(&c, a->e); else m2_insert_string(&c, o->full);
    o->e = e;
}
/* an expression too long for the engine's own screen came in pieces: "(2+3x)^5 =", "32+240x", "+1080x^3+...": one again, while it fits */
static bool starts_with(expr_t const *e, uint16_t c) { return e->n && e->it[0].kind == IT_CHAR && e->it[0].code == c; }
static bool joins(fio_answer_t const *a, ans_t *b, ans_t const *o)
{
    bool const is = !strcmp(a->name, "=");
    size_t const n = strlen(b->full);
    if((a->name[0] && !is) || !a->e || a->unit[0]) return false;
    char p[128];
    if(b->text && !b->e && !is) {               /* "y=" alone, and what it is under it */
        if(n < 2 || n > 24 || b->full[n - 1] != '=' || strchr(b->full, ' ')) return false;
        snprintf(b->name, sizeof b->name, "%s", b->full);
        b->name[n - 1] = 0;
        snprintf(b->full, sizeof b->full, "%s", o->full);
        b->text = false;
        if(!plain(a->e, p, sizeof p)) b->e = m2_copy(a->e, NULL, 0);
        to_3(a->v, b->sf3, sizeof b->sf3);
        return true;
    }
    if(!b->e || (b->sym[0] && is)) return false;
    item_t const *last = b->e->n ? &b->e->it[b->e->n - 1] : NULL;
    if(!is && !(last && last->kind == IT_CHAR && last->code == '=') && !starts_with(a->e, '+') && !starts_with(a->e, 0x99)) return false;
    expr_t *all = m2_copy(b->e, NULL, 0);
    if(!all) return false;
    cursor_t c = { all, all->n };
    if(is) m2_insert_char(&c, '=');
    m2_insert_expr(&c, a->e);
    int w, up, down;
    value_size(all, &w, &up, &down);
    if(w > FR_W - 14 && !is) { m2_free(all); return false; }
    m2_free(b->e);
    b->e = all;
    if(b->ed) {                         /* (0.37+0.072 =0.442) */
        c = (cursor_t){ b->ed, b->ed->n };
        if(is) m2_insert_char(&c, '=');
        m2_insert_expr(&c, a->dec ? a->dec : a->e);
    }
    b->sf3[0] = 0;
    if(n + strlen(o->full) + 2 < sizeof b->full) { if(is) strcat(b->full, "="); strcat(b->full, o->full); }
    return true;
}
static bool result_make(fv_form_t const *f)
{
    fv_result_free();
    fio_answer_t *a = malloc(sizeof *a);
    res.a = calloc(ANSWERS, sizeof *res.a);
    if(!a || !res.a) { free(a); fv_result_free(); return false; }
    res.look = f->look;
    pick_now(f);
    res.all = false;
    all_digits = f->digits;
    for(int k = 0; res.n < ANSWERS - 1; k++) {
        char const *t = fv_taken(f, k);
        if(!t) break;
        ans_t *o = &res.a[res.n++];
        snprintf(o->full, sizeof o->full, "%s", TR(t));
        o->text = true;
        o->field = FP_NONE;
    }
    for(int i = 0; res.n < ANSWERS && f->answer(i, a); i++) {
        ans_t *o = &res.a[res.n++];
        fv_ans_t w;
        o->field = FP_NONE;
        snprintf(o->full, sizeof o->full, "%s", a->text);
        if(!f->ready && !no_part(a->name)[0]) a->name[0] = 0;       /* "(a) " and c-2=0 */
        if(!f->ready && res.n > 1 && joins(a, o - 1, o)) { memset(o, 0, sizeof *o); res.n--; continue; }
        if(!strcmp(a->name, "=")) a->name[0] = 0;
        bool const line = !a->name[0];
        if(line && !f->ready && res.n > 1 && goes_on(f, a, o - 1, o)) { if(!o->full[0]) res.n--; continue; }
        if(line && !(!f->ready && named_line(f->look, o->full, &w))) {
            char p[128];
            int wide = 0, up, down;
            if(!f->ready && a->e && strchr(a->text, ' ')) value_size(a->e, &wide, &up, &down);
            if(wide <= FR_W - 14 && !f->ready && a->e && (!plain(a->e, p, sizeof p) || is_equation(a->text)) && (o->e = m2_copy(a->e, NULL, 0))) {        /* (a sentence that is wider: over as many lines as it needs) */
                if(no_part(a->text) != a->text) m2_delete_range(o->e, 0, 4);
                else if(a->dec) o->ed = m2_copy(a->dec, NULL, 0);
                continue;
            }
            o->text = true;
            char const *s = no_part(o->full);
            if(!f->ready && !strncmp(s, "CR: ", 4)) {      /* (the tests' short word, for a row that has room) */
                snprintf(o->name, sizeof o->name, "%s", TR("Critical region"));
                memmove(o->full, s + 4, strlen(s + 4) + 1);
                o->text = false;
                continue;
            }
            if(!f->ready && s != o->full) memmove(o->full, s, strlen(s) + 1);
            if(!f->ready) short_text(o);
            continue;
        }
        char const *const lab = a->en ? a->en : a->name;      /* (one word can stand for two of ours in another language) */
        fv_ans_t good = { 0 };
        if(!line && f->look->found) { label_row(f->look->found, lab, &good); if(good.name == label_b || strchr(good.name, '|') || strchr(good.sym, '|')) good.name = NULL; }
        if(!line) label_row(f->look, lab, &w);
        if(good.name) { w.name = good.name; w.sym = good.sym; }
        if(!line && !f->ready && w.name == label_b && (!strcmp(label_b, "CF: Y") || !strcmp(label_b, "PI: Y"))) { w.name = label_b[0] == 'C' ? TR("Complementary") : TR("Particular"); w.sym = "y"; }
        if(!line && a->unit[0]) {           /* (the same word for a speed and for a place: "Across m/s") */
            char b[100], n[64];
            snprintf(n, sizeof n, "%s", lab);
            n[strcspn(n, "=")] = 0;
            snprintf(b, sizeof b, "%s %s", n, a->unit);
            fv_ans_t t;
            label_row(f->look, b, &t);
            for(int k = 0; k < f->look->nans; k++) if(f->look->ans[k].name == t.name) w = t;
        }
        /* "Greatest v: t=5.9" and the v that goes with it: the look's "then v" */
        if(res.n > 1 && res.a[res.n - 2].then && w.sym[0]) { char b[24]; fv_ans_t t; snprintf(b, sizeof b, "then %s", part_of(w.sym)); label_row(f->look, b, &t); if(strcmp(t.name, b)) w = t; }
        if(!line && !f->ready) {
            char *const last = a->unit[0] ? strrchr(a->unit, ':') : NULL;
            if(last && !last[1]) {              /* "From y=50 to 74:" */
                snprintf(o->full + strlen(o->full), sizeof o->full - strlen(o->full), " %s", a->unit);
                o->text = true;
                char p[128];
                snprintf(p, sizeof p, "%s", o->full);
                snprintf(o->full, sizeof o->full, "%s%s", no_part(a->name), p);
                short_text(o);
                continue;
            }
            if(a->whole && w.name == label_b) {         /* the name is a fraction: 1/(r(r+1))=... */
                int n = 0;
                while(n < a->whole->n && !(a->whole->it[n].kind == IT_CHAR && a->whole->it[n].code == '=')) n++;
                bool frac = false;
                for(int j = 0; j < n; j++) frac |= a->whole->it[j].kind == IT_FRAC;
                if(frac && (o->e = m2_copy(a->whole, NULL, 0))) { if(no_part(a->name) != a->name) m2_delete_range(o->e, 0, 4); else if(a->dec) o->ed = m2_copy(a->dec, NULL, 0); continue; }
            }
            if(w.name == label_b && sums_to(label_b)) { whole_line(o, a->name, a); if(o->text) short_text(o); continue; }
            /* "x=5: 13", "h=0.1: 0.488" */
            char *v = strstr(o->full, ": ");
            int const at = v ? (int)(v - o->full) : 0;
            if(at && !strpbrk(o->full, "=") && (int)strspn(o->full, "\x87-0123456789.") == at && strlen(label_b) + (size_t)at + 2 < sizeof label_b) {
                snprintf(label_b + strlen(label_b), sizeof label_b - strlen(label_b), "=%s", o->full);
                label_b[strcspn(label_b, ":")] = 0;
                memmove(o->full, v + 2, strlen(v + 2) + 1);
                snprintf(o->name, sizeof o->name, "%s", label_b);
                if(a_number(o->full) && !f->digits) to_3(strtod(o->full[0] == '\x87' ? o->full + 1 : o->full, NULL) * (o->full[0] == '\x87' ? -1 : 1), o->sf3, sizeof o->sf3);
                o->field = FP_NONE;
                continue;
            }
        }
        char own[64];
        char const *const sa = strstr(label_b, "s: a");
        size_t const bl = sa ? (size_t)(sa - label_b) : 0;
        if(!line && w.name == label_b && bl && (!sa[4] || sa[4] == ' ') && label_b[0] >= '0' && label_b[0] <= '9') {      /* "0-4s: a" */
            snprintf(own, sizeof own, "%s ", TR("Acceleration"));
            strncat(own, label_b, bl < 20 ? bl : 20);
            strcat(own, " s");
            w.name = own;
        }
        if(a->en && w.name == label_b) {     /* no name in the look: the engine's, in the language that is set */
            char const *s = a->name;
            if(s[0] == '(' && s[1] && s[2] == ')' && s[3] == ' ') s += 4;
            snprintf(own, sizeof own, "%s", s);
            size_t n = strlen(own);
            while(n && (own[n - 1] == '=' || own[n - 1] == ' ')) own[--n] = 0;
            w.name = own;
        }
        /* a row's name asks for something; found, it is just that: "Mean, if given" is the mean */
        char cut[64];
        if(w.field != FP_NONE && !f->ready) {
            char const *const s = !strncmp(w.name, "Known ", 6) ? w.name + 6 : w.name;
            snprintf(cut, sizeof cut, "%s", s);
            char *const c = strstr(cut, ", if "), *const d = strstr(cut, ", or ");
            if(c) *c = 0;
            if(d) *d = 0;
            if(cut[0] >= 'a' && cut[0] <= 'z' && s != w.name) cut[0] -= 32;
            if(!strncmp(cut, "Where ", 6) && !strcmp(cut + 7, " is")) { char const l = cut[6]; snprintf(cut, sizeof cut, TR("Value of %s"), (char[]){ l, 0 }); w.sym = ""; }
            if(!strcmp(cut, "A known time")) strcpy(cut, "Time");
            if(strcmp(cut, w.name)) w.name = cut;
        }
        if(!f->ready && w.sym[0] && !strcmp(w.name, "First x")) { w.name = w.sym; w.sym = ""; }        /* (x1, x2, x3 ... in a list) */
        size_t wl = strlen(w.name);
        if(!f->ready && !fv_engine_rows() && wl > 3 && wl < sizeof cut && !strcmp(w.name + wl - 2, "\xe6\xb1")) { memmove(cut, w.name, wl); cut[wl -= 2] = 0; w.name = cut; }      /* ("Integral\xe6\xb1") */
        if(wl > 1 && w.name[wl - 1] == ':' && wl < sizeof cut) { memmove(cut, w.name, wl); cut[wl - 1] = 0; w.name = cut; }     /* ("Tangent:" and its equation) */
        o->then = strstr(w.name, " at time") || !strncmp(w.name, "When ", 5);
        snprintf(o->name, sizeof o->name, "%s", TR(w.name));
        char *const inv = f->ready ? NULL : strstr(o->name, "^(-1)") ? strstr(o->name, "^(-1)") : strstr(o->name, "^(\x87" "1)");
        if(inv) { memcpy(inv, "\xe5\xca", 2); memmove(inv + 2, inv + 5, strlen(inv + 5) + 1); }
        snprintf(o->sym, sizeof o->sym, "%s", w.sym);
        snprintf(o->unit, sizeof o->unit, "%s", a->unit);
        if(!f->ready && no_part(o->full) != o->full) memmove(o->full, o->full + 4, strlen(o->full + 3));
        size_t const nl = strlen(o->name), ul = strlen(o->unit);        /* (a label with its unit in it: "Speed after m/s") */
        if(ul && nl > ul + 1 && o->name[nl - ul - 1] == ' ' && !strcmp(o->name + nl - ul, o->unit)) o->name[nl - ul - 1] = 0;
        o->way = w.way;
        o->field = w.field;
        o->zero = !line && a->v == 0;
        char p[128];
        if(!line && a->e && !a_number(o->full) && (!plain(a->e, p, sizeof p) || (!f->ready && strstr(o->full, "\xe6\x4f")))) o->e = m2_copy(a->e, NULL, 0);     /* (11pi is exact, 34.6 is not) */
        if(!line && !o->e && (strstr(o->full, "^(") ? !f->ready : strstr(o->full, "\x86(") && strstr(o->full, ")/"))) o->e = roots_drawn(o->full);      /* 20+65e^(-0.115x), its power raised */
        if(!line && !f->ready && o->e && a->dec && !isfinite(a->v)) {             /* (Max at x=...: no one number) */
            o->ed = m2_copy(a->dec, NULL, 0);
            char t[128];
            m2_to_linear(a->dec, t, sizeof t);
            size_t const k = strlen(o->name);
            if(o->ed && !strncmp(t, o->name, k) && t[k] == '=') m2_delete_range(o->ed, 0, (int)k + 1);       /* "median", median=2.38 */
        }
        if(f->ready) {                  /* what the engine rounded it to; FORMAT: what it was before that */
            if(isfinite(a->v) && strlen(o->full) < sizeof o->sf3 && !same_digits(o->full, a->v)) {
                strcpy(o->sf3, o->full);
                ev_num_text(a->v, 10, '\x87', o->full, sizeof o->full);
            }
            continue;
        }
        if(!line && !f->digits && (!f->acc || o->e)) to_3(a->v, o->sf3, sizeof o->sf3);
        if(!f->acc && !f->digits && !o->e && !o->sf3[0] && !a_number(o->full) && strlen(o->full) < sizeof o->sf3) {     /* 16.7i-2.92j */
            strcpy(o->sf3, o->full);
            short_numbers(o->sf3);
            if(!strcmp(o->sf3, o->full)) o->sf3[0] = 0;
        }
        /* how many terms: 133.98, not 134 (it is 133 of them that fit) */
        if(o->sf3[0] && !strcmp(o->sym, "n") && fabs(a->v) < 1e6 && fabs(a->v - round(a->v)) > 1e-9 && !strchr(o->sf3, '.')) snprintf(o->sf3, sizeof o->sf3, "%.2f", a->v);
        if(o->e && !o->sf3[0] && isfinite(a->v)) ev_num_text(a->v, 10, '\x87', o->sf3, sizeof o->sf3);
        if(o->way) {
            o->minus = o->e ? negative(o->e) : o->full[0] == '-' || o->full[0] == '\x87';
            if(o->minus && o->e) m2_delete_range(o->e, 0, 1);
            if(o->full[0] == '-' || o->full[0] == '\x87') memmove(o->full, o->full + 1, strlen(o->full));
            if(o->sf3[0] == '\x87') memmove(o->sf3, o->sf3 + 1, strlen(o->sf3));
        }
    }
    free(a);
    if(f->ready) goto done;
    /* the same thing found twice is one answer */
    for(int i = 1; i < res.n; i++) for(int j = 0; j < i; j++) {
        ans_t const *p = &res.a[i], *q = &res.a[j];
        if(p->text || q->text || !p->name[0] || strcmp(p->name, q->name) || strcmp(p->sym, q->sym) || strcmp(p->full + strspn(p->full, " "), q->full + strspn(q->full, " ")) || strcmp(p->unit, q->unit) || p->minus != q->minus) continue;
        m2_free(p->e);
        memmove(&res.a[i], &res.a[i + 1], (size_t)(--res.n - i) * sizeof *res.a);
        i--;
        break;
    }
    if(f->kept) goto done;
    /* T1=0.577T2, and further on T1=9.8: what is a number goes first */
    for(int i = 0, n = res.n; i < n; i++) for(int j = i + 1; j < n; j++) {
        if(res.a[i].text || res.a[i].field == FP_NONE || res.a[j].field != res.a[i].field || res.a[i].sf3[0] || a_number(res.a[i].full) || !(res.a[j].sf3[0] || a_number(res.a[j].full))) continue;
        ans_t const t = res.a[i];
        memmove(&res.a[i], &res.a[i + 1], (size_t)(res.n - i - 1) * sizeof t);
        res.a[res.n - 1] = t;
        i--; n--;
        break;
    }
    /* a load's weight and its mass, both of one row: what the row is in goes first */
    for(int i = 0; i < res.n; i++) for(int j = i + 1; j < res.n; j++) {
        if(res.a[i].text || res.a[i].field == FP_NONE || res.a[j].field != res.a[i].field) continue;
        char const *u = unit_now(f, res.a[i].field);
        if(!*u || !strcmp(res.a[i].unit, u) || strcmp(res.a[j].unit, u)) continue;
        ans_t const t = res.a[j];
        memmove(&res.a[i + 1], &res.a[i], (size_t)(j - i) * sizeof t);
        res.a[i] = t;
        break;
    }
    /* what a row of the form asks for goes before what else comes out, with the text that belongs to it ("4g (in terms of g)") */
    for(int i = 0, to = -1; i < res.n; i++) {
        if(res.a[i].text) continue;
        if(res.a[i].field == FP_NONE) { if(to < 0 && res.a[i].name[0]) to = i; continue; }
        if(to < 0) continue;
        int n = 1;
        while(i + n < res.n && (res.a[i + n].text ? strstr(res.a[i + n].full, " g)") != NULL : !res.a[i + n].name[0])) n++;
        while(n--) {
            ans_t const t = res.a[i];
            memmove(&res.a[to + 1], &res.a[to], (size_t)(i - to) * sizeof t);
            res.a[to++] = t;
            i++;
        }
        i--;
    }
    /* and a letter that was typed for something not known goes before all: "Find k" */
    int to = 0;
    while(to < res.n && res.a[to].text) to++;
    for(int i = to; i < res.n; i++) {
        ans_t const t = res.a[i];
        int const c = t.name[0] | 0x20;
        if(t.text || t.name[1] || t.sym[0] || c < 'a' || c > 'z' || !any_letter(f, c) || (c == 'x' && !any_letter(f, 'y'))) continue;     /* (x alone is what a curve is in) */
        memmove(&res.a[to + 1], &res.a[to], (size_t)(i - to) * sizeof t);
        res.a[to++] = t;
    }
done:
    for(int i = 0; i < res.n; i++) if(!res.a[i].e && !res.a[i].text && !res.a[i].sf3[0]) res.a[i].e = one_fraction(res.a[i].full);
    for(int i = 0; i < res.n && !f->ready && !f->digits; i++) if(res.a[i].e) res.a[i].e3 = short_maths(res.a[i].e);
#ifndef __sh__
    if(getenv("SIM_TEXTLOG")) for(int i = 0; i < res.n; i++) fprintf(stderr, "LOOKANS\t%d\t%d\t%s\t%s\n", res.a[i].text ? -2 : res.a[i].field, res.a[i].minus, res.a[i].text ? text_of(&res.a[i]) : res.a[i].full, res.a[i].name);
#endif
    return true;
}
static void answer_cell(ans_t const *a, cell_t *c, bool brief)
{
    *c = (cell_t){ .name = a->name, .sym = a->sym, .unit = a->unit, .ink = OS_BLACK };
    if(a->e && !(res.all && a->sf3[0])) c->e = res.all ? a->ed ? a->ed : a->e : a->e3 ? a->e3 : a->e;
    else snprintf(c->val, sizeof c->val, "%s", !res.all && a->sf3[0] ? a->sf3 : a->full);
    if(a->e && res.all && a->sf3[0]) snprintf(c->val, sizeof c->val, "%s", a->sf3);
    if(a->way && !a->zero) c->word = a->way[(a->minus ? 2 : 0) + brief];
    if(c->word && !c->word[0]) c->word = NULL;
}
typedef struct { cell_t c[ANSWERS + 1]; } cells_t;
static cell_t *answer_at(void *w, int i) { return i < res.n && res.a[i].text ? NULL : &((cells_t *)w)->c[i]; }
/* the next line of a text that is no wider than w; what is left */
static char const *wrap(char const *s, int size, int w, char *t, int room)
{
    int n = 0, cut = 0;
    while(s[n] && n < room - 2) {
        uint8_t const c = (uint8_t)s[n];
        if(c == '\n') { cut = n; break; }
        int const k = (c == 0x7f || (c >= 0xe5 && c <= 0xe8)) && s[n + 1] ? 2 : 1;
        if(c == ' ') cut = n;
        memcpy(t + n, s + n, (size_t)k);
        n += k;
        t[n] = 0;
        if(wd_raw_width(size, t) > w) { if(!cut) cut = n - k; break; }
        if(!s[n]) cut = n;
    }
    t[cut] = 0;
    s += cut;
    while(*s == ' ' || *s == '\n') s++;
    return s;
}
/* one line of it at y, with the maths in it as maths: how high it is */
static int text_line(char const *t, int y, bool draw)
{
    while(*t == ' ') t++;                       /* (an engine's line under another: "    H1: p<0.3") */
    int over = 0, under = 17, n;
    for(int pass = 0; pass <= draw; pass++) {
        int x = LEFT;
        for(char const *s = t; *s; s += n) {
            expr_t *e = maths_at(s, &n);
            int w, up, down;
            if(e) {
                value_size(e, &w, &up, &down);
                if(up > over) over = up;
                if(down > under) under = down;
                if(pass) value_draw(e, x, y + over - up, up + down, OS_BLACK, 0);
                m2_free(e);
            }
            else {
                char b[128];
                snprintf(b, sizeof b, "%s", s);
                if(n < (int)sizeof b) b[n] = 0;
                w = wd_raw_width(WD_GREY, b);
                if(pass) wd_raw(x, y + over, WD_GREY, OS_BLACK, b);
            }
            x += w;
        }
    }
    return over + under;
}
static int text_h(char const *s, int w)
{
    char t[128];
    int h = 0;
    do { s = wrap(s, WD_GREY, w, t, sizeof t); h += text_line(t, 0, false); } while(*s);
    return h + 4;
}
static int go_far;                      /* how far this key may move the page: less than all of it, so that nothing is gone past unread. -1: it stays */
static bool unseen;                     /* ... and the lit row is further away than that: the same key goes on */
static int wide_x;                      /* LEFT, RIGHT: how far an answer wider than the screen is moved */
/* there is a Working to show: not where the answer is words, or a number read off a table */
static int works(fv_form_t const *f) { return !f->worked || f->worked(); }
static int over_h(cell_t const *c) { return *c->name || *c->sym ? ROW : 0; }       /* the words over a value too wide to be beside them */
static void result_page(fv_form_t const *f, int lit)
{
    cells_t *q = calloc(1, sizeof *q);
    int const rows = res.n + works(f);
    f->page(true);
    if(!q) return;
    wd_text(4, 25, WD_ROW, EQ_BLUE, f->title);
    plan_t p;
    int high = 0, y0 = 0, lit_h = ROW;
    int h[ANSWERS + 1];
    bool two[ANSWERS + 1] = { false };
    /* the directions in full where there is room beside the drawing, else short */
    for(int brief = 0; brief < 2; brief++) {
        for(int i = 0; i < res.n; i++) if(!res.a[i].text) answer_cell(&res.a[i], &q->c[i], brief);
        q->c[res.n] = (cell_t){ .name = "Show Working", .sym = "", .unit = "", .ink = OS_BLACK };
        high = 0;
        for(int i = 0; i < rows; i++) high += i < res.n && res.a[i].text ? 21 : cell_h(&q->c[i]);
        plan(&p, answer_at, q, rows, f->look->draw != NULL, high);
        if(p.pic || !f->look->draw) break;
    }
    if(!p.pic) for(int i = 0; i < res.n; i++) if(!res.a[i].text) answer_cell(&res.a[i], &q->c[i], false);
    high = 0;
    for(int i = 0; i < rows; i++) {
        if(i < res.n && res.a[i].text) h[i] = text_h(text_of(&res.a[i]), p.right - 2 * LEFT);
        else {
            h[i] = cell_h(&q->c[i]);
            two[i] = LEFT + name_w(&q->c[i], p.size) + 9 + right_w(&q->c[i]) + 6 > p.right;
            if(two[i]) h[i] += over_h(&q->c[i]);
        }
        if(i == lit) y0 = high, lit_h = h[i];
        high += h[i];
    }
    int const room = FOOT - TOP + 1;
    if(high > room && !p.bar) { p.bar = true; p.right -= 5; }
    int const at = vw.off;
    if(lit < rows && y0 + lit_h - vw.off > room) vw.off = y0 + lit_h - room;
    if(lit < rows && y0 < vw.off) vw.off = y0;
    /* the lines of text over the first answer with it */
    bool first = true;
    for(int i = 0; i < lit; i++) first &= res.a[i].text;
    if(first && lit < rows && y0 + lit_h <= room) vw.off = 0;
    if(vw.off > high - room) vw.off = high > room ? high - room : 0;
    if(unseen && go_far < 0) vw.off = at;
    else if(go_far >= 0) {
        int const to = vw.off < at - go_far ? at - go_far : vw.off > at + go_far ? at + go_far : vw.off;
        unseen = to != vw.off;
        vw.off = to;
    }
    go_far = -1;
    for(int i = 0, t = 0; i < lit; i++) whole(&t, h[i]);
    if(p.pic && fp_make(f, f->look->draw, p.right + (p.bar ? 7 : 3), 28, FR_W - 2, FOOT, true, form_key(f) ^ 0x5a5a ^ (uint32_t)wd_smooth() ^ (uint32_t)lang_cur << 8 ^ (uint32_t)res.all << 13)) fp_show(lit < res.n ? res.a[lit].field : FP_NONE);
    int y = TOP - vw.off;
    for(int i = 0; i < rows; y += h[i++]) {
        if((i != lit && !fits(y, h[i])) || !page_row(y, h[i], TOP, FOOT)) continue;
        if(i < res.n && res.a[i].text) {
            char const *s = text_of(&res.a[i]);
            char t[128];
            int ty = y + 2;
            do { s = wrap(s, WD_GREY, p.right - 2 * LEFT, t, sizeof t); ty += text_line(t, ty, true); } while(*s);
        }
        else if(two[i]) {               /* the words over the value */
            cell_t n = { .name = q->c[i].name, .sym = q->c[i].sym, .unit = "" }, v = q->c[i];
            v.name = v.sym = "";
            int const w = right_w(&v), most = p.right - 2 * LEFT, vy = y + over_h(&n);
            bool const on = i == lit;
            if(on) eq_bar(0, y, p.right, y + h[i] - 1, OS_BLACK);
            if(vy > y) cell_draw(&n, 0, p.right, y, ROW, on, p.size);
            int const over = w > most ? w - most : 0, at = on ? (wide_x > over ? wide_x = over : wide_x) : 0;
            m2_clip_x(LEFT, p.right - LEFT);
            if(over && v.e) value_draw(v.e, LEFT - at, vy, y + h[i] - vy, on ? OS_WHITE : OS_BLACK, -30000);
            else cell_draw(&v, 0, p.right, vy, y + h[i] - vy, on, p.size);
            m2_clip_x(-1000, 1000);
        }
        else cell_draw(&q->c[i], 0, p.right, y, h[i], i == lit, p.size);
        page_row_end();
    }
    if(p.bar) scroll_bar(p.right, high);
    char t[90];
    ans_t const *a = lit < res.n ? &res.a[lit] : NULL;
    if(f->ready) { if(a && a->sf3[0] && !res.all) { snprintf(t, sizeof t, TR("Before rounding: %s"), a->full); sentence(t); } }
    else if(a && a->e && a->sf3[0] && !res.all) { snprintf(t, sizeof t, TR("As a decimal: %s"), a->sf3); sentence(t); }
    else if(f->acc) { snprintf(t, sizeof t, TR("To %s"), TR(f->acc)); sentence(t); }
    else if(!res.all) {
        bool any = false;
        for(int i = 0; i < res.n; i++) any |= res.a[i].e3 || (res.a[i].sf3[0] && !res.a[i].e);
        if(any) sentence(TR("To 3 significant figures"));
    }
    free(q);
}
static void draw_result(fv_form_t const *f, int lit)
{
    bool const was = caps_on(f);
    result_page(f, lit);
    m2_lower = was;
}
static fv_form_t const *shown;
static int shown_lit;
static void behind_result(void) { draw_result(shown, shown_lit); }
void fv_behind(void) { if(shown) behind_result(); }
int fv_result(fv_form_t const *f, void (*offer)(void))
{
    if(!result_make(f)) return K_BACK;
    int lit = 0, out;
    int const was = vw.off;
    while(lit < res.n && res.a[lit].text) lit++;
    vw.off = 0;
    wide_x = go_far = 0;
    unseen = false;
    while(1) {
        draw_result(f, lit);
#ifdef M2_HOST
        engine_answers(f, res.all);
#endif
        dupdate();
        if(offer) offer();
        int const k = key_wait();
        shown = f;
        shown_lit = lit;
        if(k == K_HOME || k == K_BACK || k == K_PREVTAB) { out = k == K_HOME ? K_HOME : K_BACK; break; }
        if(k == K_SHIFT || k == K_ALPHA) { keypad_type(&(cursor_t){ NULL, 0 }, k); continue; }
        if(k == K_FORMAT) res.all = !res.all;
        else if(k == K_OK && f->then && f->then(false) && !strcmp(f->then(false), THEN_PASTE)) { f->then(true); out = K_BACK; break; }
        else if(k == K_EXE || k == K_OK) { if(works(f)) f->work(); }
        else if(f->other && (k == K_TOOLS || k == K_CATALOG)) {
            if(f->other(k)) { out = K_HOME; break; }
            if(!res.a && !result_make(f)) { out = K_BACK; break; }     /* (another form was over this one) */
        }
        else if(k == K_TOOLS) {
            popitem_t it[3] = { { "Show Working", NULL, 0 } };
            char const *const then = f->then ? f->then(false) : NULL;
            int n = 1;
            if(then) it[n++] = (popitem_t){ then, NULL, 0 };
            if(f->look->what) it[n++] = (popitem_t){ "What Is This?", NULL, 0 };
            int const r = popup_list_own("Tools", it, n, 0, behind_result);
            if(r == 0) f->work();
            else if(r == 1 && then) { f->then(true); out = K_BACK; break; }
            else if(r > 0) fv_what(f->title, f->look, behind_result);
        }
        else if(k == K_LEFT) wide_x = wide_x > 24 ? wide_x - 24 : 0;
        else if(k == K_RIGHT) wide_x += 24;
        else if(k == K_UP || k == K_DOWN) {
            int const rows = res.n + works(f);
            int to = lit;
            static int way;
            go_far = FOOT - TOP + 1 - 2 * ROW;
            if(unseen && (way == k || k == K_DOWN)) continue;
            way = k;
#ifdef M2_HOST
            if(k == K_DOWN && fv_engine_rows() && works(f) && lit == rows - 1) { f->work(); continue; }     /* (the old suites walk down from the answer into its method) */
#endif
            if(lit >= rows) { vw.off += k == K_UP ? -17 : 17; if(vw.off < 0) vw.off = 0; continue; }       /* (only words: they move) */
            do to = list_step(k, to, rows); while(to < res.n && res.a[to].text && to != lit);
            if(to < res.n && res.a[to].text) to = lit;
            if(k == K_DOWN ? to < lit : to > lit) go_far = -1, unseen = false;             /* round to the other end: all the way */
            if(to != lit) wide_x = 0;
            lit = to;
        }
    }
    vw.off = was;
    fv_result_free();
    return out;
}

//--- For the drawing ----------------------------------------------------------------------

static ans_t const *found_for(int i)
{
    for(int k = 0; res.a && k < res.n; k++) if(!res.a[k].text && res.a[k].field == i) return &res.a[k];
    return NULL;
}
char const *fv_sym(fv_form_t const *f, int i)
{
    fv_row_t const *r = fv_row(f->look, i);
    return r ? part_of(r->sym) : "";
}
char const *fv_text(fv_form_t const *f, int i, bool answer)
{
    static char b[4][48];
    static int k;
    char *t = b[k = (k + 1) & 3];
    fv_row_t const *r = fv_row(f->look, i);
    if(i >= f->nf || !r) return NULL;
    char const *u = unit_now(f, i);
    if(f->v[i]) {
        char l[100];
        bool const neg = r->way && negative(f->v[i]);
        m2_to_shown(f->v[i], l, sizeof l);
        if(strlen(l) > 40 || strchr(l, '=')) return NULL;      /* (sin(θ)=1/40: its letter, in a drawing) */
        snprintf(t, sizeof b[0], "%s%s", l + neg, *u == '\x9c' ? u : "");
        return t;
    }
    ans_t const *a = answer ? found_for(i) : NULL;
    if(!a) return NULL;
    char const *s = a->sf3[0] ? a->sf3 : a->full;      /* (all the digits are in the rows, a drawing has no room for them) */
    if(strlen(s) > 40 || (strlen(s) > 12 && strchr(s, '('))) return NULL;     /* (49sin(2A)/g: its letter, in a drawing) */
    snprintf(t, sizeof b[0], "%s%s", s, *u == '\x9c' && !strchr(s, '\x9c') ? u : "");
    return t;
}
bool fv_has(fv_form_t const *f, int i, bool answer) { return i < f->nf && (f->v[i] || (answer && found_for(i))); }
bool fv_gone(fv_form_t const *f, int i, bool answer)
{
    if(i >= f->nf || f->v[i]) return false;
    return answer ? !found_for(i) : settled(f) && vw.state == FV_OK && !(vw.found >> i & 1);
}
double fv_num(fv_form_t const *f, int i, bool answer, double none)
{
    char t[128];
    double v;
    if(i < f->nf && f->v[i]) {
        if(letter_in(f->v[i], -1)) return none;     /* (not what the memory of that letter has) */
        m2_to_ascii(f->v[i], t, sizeof t);
        return ev_value(t, &v) && isfinite(v) ? v : none;
    }
    ans_t const *a = answer ? found_for(i) : NULL;
    if(!a) {                                    /* (an empty row with a direction: as it would be typed) */
        fv_row_t const *r = i < f->nf ? fv_row(f->look, i) : NULL;
        return !r || !r->way || isnan(none) ? none : vw.minus >> i & 1 ? -fabs(none) : fabs(none);
    }
    char const *s = a->e ? a->sf3 : a->full;
    if(!a_number(s)) return none;
    v = strtod(*s == '\x87' ? s + 1 : s, NULL);
    return a->minus || *s == '\x87' ? -v : v;
}

/* the two numbers of the answer "(-1, 2)", where a curve meets a line */
bool fv_pair(double *x, double *y)
{
    for(int k = 0; res.a && k < res.n; k++) if(res.a[k].full[0] == '(') {
        char t[48], *e;
        snprintf(t, sizeof t, "%s", res.a[k].full + 1);
        for(char *p = t; *p; p++) if((uint8_t)*p == 0x87 || (uint8_t)*p == 0x99) *p = '-';
        *x = strtod(t, &e);
        if(e == t || *e != ',') return false;
        char *const s = e + 1;
        *y = strtod(s, &e);
        return e > s && *e == ')' && !e[1];
    }
    return false;
}
/* what row i, an expression in x, is at x: for its curve */
double fv_at(fv_form_t const *f, int i, double x, bool *ok)
{
    enum { T = 19, X = 26, THETA = 27 };        /* (in ev_vars) */
    char t[256];
    double v = 0;
    *ok = false;
    if(i >= f->nf || !f->v[i]) return 0;
    m2_to_ascii(f->v[i], t, sizeof t);
    char const *s = strchr(t, '=');
    s = s ? s + 1 : t;
    uint32_t const in = ev_letters_in(s);
    if(in & (in - 1) || in & ~(1u << T | 1u << X | 1u << THETA)) return 0;     /* (y=kx: k isn't what the memory has) */
    int const var = in >> T & 1 ? T : in >> THETA & 1 ? THETA : X, angle = ev_angle;
    value_t const was = ev_vars[var];
    ev_vars[var] = (value_t){ .d = x };
    ev_angle = ANGLE_RAD;
    *ok = ev_value(s, &v) && isfinite(v);
    ev_vars[var] = was;
    ev_angle = angle;
    return v;
}

/* The form is left: what was kept for it goes, and no pointer to its look stays (its part may go too: x_furth's looks are in another than this) */
void fv_close(void)
{
    memset(&vw, 0, sizeof vw);
    fv_result_free();
    memset(&res, 0, sizeof res);
    fp_free();
    shown = NULL;
#ifdef M2_HOST
    look_said = NULL;
#endif
}

//--- TOOLS --------------------------------------------------------------------------------

/* Casio's panel, y and h as popup_frame has them; what is in it, in the frame's coordinates */
#define PX (OS_X - FR_X)
#define PY (OS_Y - FR_Y)
#define PANEL_W 300                     /* the words' room, from x 40 */
static int panel_text(int x, int y, int size, uint16_t c, char const *s, bool draw)
{
    char t[128];
    int const step = size == WD_ROW ? 19 : 17;
    do {
        s = wrap(s, size, PANEL_W, t, sizeof t);
        if(draw) wd_raw(PX + x, PY + y, size, c, t);
        y += step;
    } while(*s);
    return y;
}
void fv_descriptions(fv_form_t const *f, int at, void (*behind)(void))
{
    fv_look_t const *k = f->look;
    int top = 0, n = 0;
    uint8_t it[FV_FIELDS];
    for(int i = 0; i < k->n; i++) {
        if(k->row[i].field >= f->nf || !k->row[i].says || (f->idle && f->idle(k->row[i].field))) continue;     /* (a page that isn't a form of ours: only its texts) */
        if(k->row[i].field == at) top = n;
        it[n++] = (uint8_t)i;
    }
#ifdef M2_HOST
    if(f->was && fv_engine_rows()) f->was(true);
#endif
    if(!n) return;
    key_wait_release();
    while(1) {
        behind();
        popup_dim();
        popup_frame(28, 180);
        int y = 40, i = top;
        for(; i < n; i++) {
            fv_row_t const *r = &k->row[it[i]];
            int const end = panel_text(40, y + 19, WD_GREY, OS_BLACK, TR(part_of(r->says)), false);
            if(end > 202 && i > top) break;
            int const x = wd_text(PX + 40, PY + y, WD_ROW, EQ_BLUE, part_of(r->name));
            if(r->sym[0]) wd_raw(x + 6, PY + y, WD_ROW, GREY, part_of(r->sym));
            panel_text(40, y + 19, WD_GREY, OS_BLACK, TR(part_of(r->says)), true);
            y = end + 5;
        }
        bool const more = i < n;
        if(top || more) {
            int const y0 = 42 + 156 * top / n, y1 = 42 + 156 * i / n - 1;
            eq_bar(PX + 351, PY + y0, PX + 351, PY + y1, OS_BLACK);
            eq_bar(PX + 350, PY + y0 + 1, PX + 352, PY + y1 - 1, OS_BLACK);
        }
        dupdate();
        int const key = key_wait();
        if(key == K_UP && top) top--;
        else if(key == K_DOWN && more) top++;
        else if(key == K_PGUP) top = top > 3 ? top - 3 : 0;
        else if(key == K_PGDOWN && more) top = i;
        else if(key == K_BACK || key == K_OK || key == K_EXE || key == K_HOME || key == K_AC || key == K_TOOLS) break;
    }
    key_wait_release();
}
bool fv_what(char const *name, fv_look_t const *k, void (*behind)(void))
{
    key_wait_release();
    int key;
    char like[200] = "";
    if(k->like) snprintf(like, sizeof like, TR("Example: %s"), TR(k->like));
    int h = 0, gap = 5, max = 180;
    /* V210LOOKALL: measured first; what is too long for the panel is set closer in a taller one, and nothing runs out of it */
    for(int pass = 0; pass < 2; pass++) {
        int y = pass ? 28 + (180 - h) / 2 : 28;
        if(pass) { behind(); popup_dim(); popup_frame(y, h); }
        y += gap == 5 ? 13 : 10;
        if(pass) wd_text(PX + 40, PY + y, WD_ROW, EQ_BLUE, name);
        y += gap == 5 ? 23 : 20;
        if(k->what) y = panel_text(40, y, WD_GREY, OS_BLACK, TR(k->what), pass) + gap;
        if(k->when) y = panel_text(40, y, WD_GREY, OS_BLACK, TR(k->when), pass) + gap;
        if(like[0]) y = panel_text(40, y, WD_GREY, GREY, like, pass) + gap;
        h = y - 28 + (gap == 5 ? 8 : 6);
        if(h > max && gap == 5) { gap = 1; max = 188; pass--; continue; }
        if(h > max) {
#ifdef M2_HOST
            if(getenv("SIM_TEXTLOG") && !pass) fprintf(stderr, "OVER WHAT %d %s\n", h - max, name);
#endif
            h = max;
        }
    }
    dupdate();
    do key = key_wait(); while(key != K_BACK && key != K_HOME && key != K_EXE && key != K_OK && key != K_AC && key != K_TOOLS);
    key_wait_release();
    return key == K_EXE || key == K_OK;
}
