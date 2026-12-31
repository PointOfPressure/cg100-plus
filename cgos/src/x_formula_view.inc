/* V210FORMLOOK: the Formula Solver's Mechanics in the forms' own look (formview.h; the rows: x_xlook.c). The rows here are numbers (cv) or, with
   letters or roots in them, expressions (cs): the look has both as expressions, made again whenever the form is drawn. */
#include "formview.h"
#include "x_look.h"
static fv_form_t xv;                    /* xv.look NULL: the form on the screen has none */
static expr_t *xv_v[XF_MAXF];
static uint32_t xv_open_;               /* the rows that a new form fills with 0, which are to be found this time */
static bool xv_done;                    /* the solution has the "Taken as ..." lines */

static __typeof__(form) xv_of;         /* the form it is of (formio.h may be at work on another one) */
static bool view(void) { return xv.look && form == xv_of; }
static bool xv_usual(int i) { int const d = form->f[i].def; return !cs[i] && ((d == XF_ZERO && cv[i] == 0) || (d == XF_NINE8 && cv[i] == 9.8)); }
static void xv_free(void) { for(int i = 0; i < XF_MAXF; i++) { m2_free(xv_v[i]); xv_v[i] = NULL; } }
static expr_t *xv_text(char const *t)
{
    expr_t *e = m2_new(NULL, 0, false);
    if(e) m2_insert_string(&(cursor_t){ e, 0 }, t);
    return e;
}
static void xv_read(void)
{
    xv_free();
    for(int i = 0; i < form->nf; i++) {
        char t[32];
        if(cs[i]) xv_v[i] = m2_copy(cs[i], NULL, 0);
        else if(!isnan(cv[i]) && !xv_usual(i)) { ev_num_text(cv[i], 10, '\x87', t, sizeof t); xv_v[i] = xv_text(t); }
    }
}
static int xv_none(int i) { (void)i; return 0; }
static char const *xv_unit(int i) { return form->f[i].unit; }
static char const *xv_given(int i) { return form->f[i].def == XF_NINE8 && xv_usual(i) ? "9.8" : NULL; }
static uint32_t xv_asked(void) { uint32_t b = 0; for(int i = 0; i < form->nf; i++) if(form->f[i].def && !cs[i] && isnan(cv[i])) b |= 1u << i; return b; }
static bool xv_no(int i) { (void)i; return false; }

/* the letter an empty row is taken as (FV_LETTER: a mass that isn't given); an answer with it still in it is none. 0: none is */
static char xv_letter;
static bool xv_in(expr_t const *e, char l)
{
    for(int i = 0; e && i < e->n; i++) {
        item_t const *t = &e->it[i];
        if(t->kind == IT_CHAR ? t->code == l || t->code == (l | 32) : xv_in(t->a, l) || xv_in(t->b, l) || xv_in(t->c, l) || xv_in(t->d, l)) return true;
    }
    return false;
}
/* the engine's own search with nothing shown */
static int xv_try(double const *kv, char (*buf)[160], bool part, uint32_t *found, int *n)
{
    int const w = (int)(form - xf_forms);
    char const *txt[XF_MAXF] = { 0 };
    bool letters = false;
    double (*s)[XF_MAXF] = malloc(XF_SOLS * sizeof *s);
    uint16_t (*o)[XF_MAXF] = malloc(XF_SOLS * sizeof *o);
    int rc = XF_MEMORY;
    *found = 0;
    for(int i = 0; i < form->nf; i++) if(isnan(kv[i]) && buf[i][0]) { txt[i] = buf[i]; letters = true; }
    bool const was = xf_partial;
    xf_partial = part;
    if(s && o && cas_init(0, 0, 0)) {
        cas_reset();
        cas_work_reset();
        rc = letters ? xf_solve_sym(w, kv, txt, o, n) : xf_solve_any(w, kv, s, n);
        if(rc == XF_OK) for(int i = 0; i < form->nf; i++) if(isnan(kv[i]) && !txt[i] && (letters ? o[0][i] != 0 && !(xv_letter && !c_free_of(o[0][i], xv_letter - 'A')) : !isnan(s[0][i]))) *found |= 1u << i;
        cas_work_reset();
    }
    xf_partial = was;
    free(s); free(o);
    return rc == XF_OK && !*found ? XF_NOTHING : rc;
}
static int xv_solve(char const *const *put, uint32_t *found, char *why, int size, int *field)
{
    double kv[XF_MAXF];
    char (*buf)[160] = calloc(XF_MAXF, sizeof *buf);
    int n = 0;
    *found = 0;
    *field = -1;
    why[0] = 0;
    xv_open_ = 0;
    xv_letter = 0;
    if(!buf) return FV_MISSING;
    for(int i = 0; i < form->nf; i++) {
        kv[i] = cv[i];
        if(cs[i]) m2_to_ascii(cs[i], buf[i], sizeof buf[i]);
        if(!put[i]) continue;
        buf[i][0] = 0;
        if(put[i][0] >= 'A' && put[i][0] <= 'Z') { snprintf(buf[i], sizeof buf[i], "%s", put[i]); xv_letter = put[i][0]; }
        else if(!ev_value(put[i], &kv[i])) kv[i] = NAN;
    }
    int rc = xv_try(kv, buf, false, found, &n);
    /* 0 for what isn't mentioned (no pull, level ground) doesn't fit: then one of those is what is asked for */
    if(rc == XF_NO_SOLUTION || rc == XF_NOTHING) {
        int ways = 0, less = 0;
        uint32_t f1 = 0, open = 0, all = 0;
        for(int i = 0; i < form->nf; i++) {
            if(put[i] || form->f[i].def != XF_ZERO || !xv_usual(i) || (fv_row(xv.look, i) && (fv_row(xv.look, i)->flags & FV_MORE))) continue;
            uint32_t f;
            int m;
            double const z = kv[i];
            kv[i] = NAN;
            int const r = xv_try(kv, buf, false, &f, &m);
            if(r == XF_OK) { ways++; f1 = f; open = 1u << i; all |= open; }
            else if(r == XF_NOT_ENOUGH) less++;
            kv[i] = z;
        }
        if(ways > 1) { free(buf); *found = all; *field = -4; return FV_MISSING; }          /* (work of an engine, or a pull?) */
        if(ways) { rc = XF_OK; *found = f1; xv_open_ = open; }
        else if(less) rc = XF_NOT_ENOUGH;              /* (... and something else besides) */
    }
    free(buf);
    if(rc == XF_OK) return FV_OK;
    if(rc == XF_RANGE) {
        *field = n;
        snprintf(why, (size_t)size, "%s %s", fname(n), range_words[form->f[n].range]);
        return FV_WRONG;
    }
    if(rc == XF_NO_SOLUTION || rc == XF_NOTHING) { *field = -3; return FV_WRONG; }
    return FV_MISSING;
}
static void xv_page(bool result) { eq_blank(); eq_tab_bar(result ? TB_SOLVED : TB_SETUP); }

/* Execute: with what the look takes the empty rows as. False: something is still needed (its row is lit), or it was said what is wrong */
static bool xv_execute(void)
{
    double was[XF_MAXF];
    fv_settle(&xv, true);
    int const state = fv_state(&xv);
    memcpy(was, cv, sizeof was);
    if(state == FV_MISSING) {
        /* what the values that are there give all the same */
        uint32_t f = 0;
        int n;
        char (*buf)[160] = calloc(XF_MAXF, sizeof *buf);
        for(int i = 0; buf && i < form->nf; i++) if(cs[i]) m2_to_ascii(cs[i], buf[i], sizeof buf[i]);
        bool const some = buf && xv_try(cv, buf, true, &f, &n) == XF_OK;
        free(buf);
        if(!some) { int const at = fv_needed(&xv); if(at >= 0) line = at; return false; }
    }
    int as = -1;
    xv_letter = 0;
    if(state == FV_OK) for(int i = 0; i < form->nf; i++) {
        char const *p = fv_put(i);
        if(p && !xv_v[i] && p[0] >= 'A' && p[0] <= 'Z') as = i;
        else if(p && !xv_v[i]) ev_value(p, &cv[i]);
        else if(xv_open_ >> i & 1) cv[i] = NAN;
    }
    /* the mass in letters, unless that much is found without it */
    if(as >= 0) {
        char (*buf)[160] = calloc(XF_MAXF, sizeof *buf);
        uint32_t with = 0, without = 0;
        int n;
        cv[as] = NAN;
        for(int i = 0; buf && i < form->nf; i++) if(cs[i]) m2_to_ascii(cs[i], buf[i], sizeof buf[i]);
        if(buf) {
            xv_try(cv, buf, true, &without, &n);
            snprintf(buf[as], sizeof buf[as], "%s", fv_put(as));
            xv_letter = buf[as][0];
            xv_try(cv, buf, false, &with, &n);
        }
        if(with & ~without) cs[as] = xv_text(fv_put(as));
        else as = -1, xv_letter = 0;
        free(buf);
    }
    xv_done = false;
    bool const ok = execute();
    memcpy(cv, was, sizeof was);
    if(as >= 0) { m2_free(cs[as]); cs[as] = NULL; }
    return ok;
}
/* the answers, solution after solution */
static bool io_answer(int n, fio_answer_t *o);
static int io_which(int n);
static bool xv_with(int n)      /* answer n has the letter in it */
{
    int const at = io_which(n);
    return at >= 0 && xv_in(res_e[at / XF_MAXF][at % XF_MAXF], xv_letter);
}
static bool xv_answer(int i, fio_answer_t *a)
{
    double const still = letter_res ? -1 : rest_f();
    if(still >= 0 && !i--) {
        memset(a, 0, sizeof *a);
        snprintf(a->text, sizeof a->text, TR("If at rest, it stays at rest: a=0, F=%.4g N. If already sliding:"), still * HALF_UP);
        return true;
    }
    int set = 0;
    for(int n = 0; ; n++) {
        memset(a, 0, sizeof *a);
        bool const sym = sym_result;
        sym_result = sym && !xv_letter;         /* (4.9, not 49/10: nothing exact was typed) */
        bool const there = io_answer(n, a);
        sym_result = sym;
        if(!there) return false;
        if(a->set && a->set != set) {
            set = a->set;
            if(!i--) { memset(a, 0, sizeof *a); snprintf(a->text, sizeof a->text, TR("Solution %d"), set); return true; }
        }
        if(xv_letter && !letter_res && xv_with(n)) continue;
        if(!i--) {
            /* (its words are the look's: the letter as the form has it) */
            int const k = letter_res ? 0 : io_which(n) % XF_MAXF;
            if(!letter_res) { snprintf(a->name, sizeof a->name, "%s", form->f[k].name); snprintf(a->unit, sizeof a->unit, "%s", form->f[k].unit); }
            return true;
        }
    }
}
static void xv_work(void)
{
    make_work();
    for(int n = 0; !xv_done && work_n; n++) {
        char t[120];
        if(!fv_taken(&xv, n)) { xv_done = true; break; }
        fv_taken_line(&xv, n, t, sizeof t);
        expr_t **nr = realloc(work_rows, (size_t)(work_n + 1) * sizeof *nr);
        if(!nr) break;
        work_rows = nr;
        memmove(nr + n + 1, nr + n, (size_t)(work_n++ - n) * sizeof *nr);
        nr[n] = xv_text(t);
    }
    show_work();
}

static void xv_open(void)
{
    int const w = (int)(form - xf_forms);
    xv.look = NULL;
    xv_of = form;
    if(!os_extras || !LOOK_FORMULA(w) || !PART_THERE(fview)) return;
    fv_look_t const *k = xl_formula(w);
    if(!k) return;
    static fv_look_t bare;
    if(k->draw && w >= 5 && !PART_THERE(furth)) { bare = *k; bare.draw = NULL; k = &bare; }       /* (Further Maths has those drawings) */
    xv = (fv_form_t){ .look = k, .title = form->title, .nf = form->nf, .v = xv_v, .options = xv_none, .picked = xv_none, .usual = xv_none, .unit = xv_unit, .given = xv_given,
        .asked = xv_asked, .idle = xv_no, .carried = xv_no, .solve = xv_solve, .page = xv_page, .answer = xv_answer, .work = xv_work };
    xv_read();
    fv_open(&xv);
    line = fv_first(&xv);
}
static void xv_draw(expr_t const *edit, cursor_t const *cur_) { fv_draw(&xv, line == form->nf ? FV_EXEC : line, edit, cur_); }
static void xv_what(void) { fv_what(form->title, xv.look, draw_form); }
static void xv_descriptions(void) { fv_descriptions(&xv, line == form->nf ? FV_EXEC : line, draw_form); }
static int xv_at(void) { return line == form->nf ? FV_EXEC : line; }
static void xv_go(int at) { line = at == FV_EXEC ? form->nf : at; }
/* the row's other direction */
static bool xv_turn(void)
{
    if(!fv_turn_round(&xv, line)) return false;
    if(cs[line]) { m2_free(cs[line]); cs[line] = m2_copy(xv_v[line], NULL, 0); }
    if(!isnan(cv[line]) && !xv_usual(line)) cv[line] = -cv[line];
    return true;
}
/* the lit row's value to type in, without its direction; before: with it, as it is read. NULL: an empty row */
static expr_t *xv_edit(char *before, int size)
{
    if(line >= form->nf || !xv_v[line]) return NULL;
    if(!cs[line] && !(cv[line] < 0)) m2_to_ascii(xv_v[line], before, size);
    return fv_edit(&xv, line);
}
/* row i was typed: its direction is put to it; on to the next row */
static void xv_typed(int i)
{
    char a[160], b[160];
    expr_t *was = xv_v[i];              /* (it was typed over: its direction is the one that is meant) */
    xv_v[i] = NULL;
    xv_read();
    expr_t *now = xv_v[i];
    if(now) {
        m2_to_ascii(now, a, sizeof a);
        xv_v[i] = was;
        fv_typed(&xv, i, now);
        xv_v[i] = now;
        m2_to_ascii(now, b, sizeof b);
        if(strcmp(a, b)) {
            if(cs[i]) { m2_free(cs[i]); cs[i] = m2_copy(xv_v[i], NULL, 0); }
            if(!isnan(cv[i])) cv[i] = -cv[i];
        }
    }
    m2_free(was);
    xv_go(fv_next(&xv, i));
}
/* a key of the form that this look decides; false: the engine's own loop has it */
static bool xv_key(int k)
{
    if(k == K_UP || k == K_DOWN) { xv_go(fv_step(&xv, xv_at(), k == K_UP ? -1 : 1)); return true; }
    if(line == FV_MORE_ROW && k != K_NEXTTAB) {
        if(k == K_EXE || k == K_OK || k == K_RIGHT) xv_go(fv_more(&xv));
        return true;
    }
    if(k == K_NEXTTAB || (line == form->nf && (k == K_EXE || k == K_OK))) { result = xv_execute(); return true; }
    if(line == form->nf) return true;
    if(k == K_LEFT || k == K_RIGHT) return xv_turn();
    if(k == K_EXE) { xv_go(fv_next(&xv, xv_at())); return true; }
    if(k == K_DEL || k == K_AC) {
        /* emptied: as in a new form. DEL on a row that has its 0 or its 9.8 without being typed: it is what is asked for */
        int const d = form->f[line].def;
        cv[line] = xv_usual(line) ? NAN : d == XF_ZERO ? 0 : d == XF_NINE8 ? 9.8 : NAN;
        m2_free(cs[line]);
        cs[line] = NULL;
        return true;
    }
    return false;
}
