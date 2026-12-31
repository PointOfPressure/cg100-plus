/* V210FORMS: the Formula Solver's forms for formio.h (the end of x_formula.c). A form's fields there: "First terms" (Arithmetic), its rows in
   their order, and after a probability's row which side it is of (OK on that row). The unknown is the row left empty, so none is needed. */
#define IO_TERMS (-1)
#define IO_NONE (-2)
#define IO_SIDE 64                      /* row + IO_SIDE: its side */

/* what a form open on the screen has besides its rows: put aside while another one is worked on */
#define IO_ASIDE(X) X(form) X(cv) X(cs) X(line) X(off) X(filled) X(ap_terms) X(terms_rows) X(terms_n) X(terms_only) X(terms_count) \
    X(res_e) X(res_d) X(sols) X(asked) X(nsols) X(sol_at) X(res_first) X(res_dec) X(sym_result) X(letter_res) X(letter_ans) X(letter_mid) X(ap_m_only) \
    X(work_rows) X(work_n) X(work_q) X(work_joined) X(sig_row) X(gp_conv) X(gw_num) X(gw_v) X(gw_k) X(gw_kind) X(gw_from) X(result)
static struct {
    bool open, fresh, here;
    int which;
    double v[XF_MAXF];                  /* what the student typed in form which */
    expr_t *e[XF_MAXF];
    uint16_t side;
#define X(a) __typeof__(a) a;
    IO_ASIDE(X)
#undef X
} *io;

static int io_at(int n)                 /* the row that field n is */
{
    if(TOP_ROW < 0 && !n--) return IO_TERMS;
    for(int i = 0; i < form->nf; i++) {
        if(!n--) return i;
        if(form->f[i].range == XF_PROB && !n--) return i | IO_SIDE;
    }
    return IO_NONE;
}
static void io_put(char *t, int size, char const *s) { fio_casio(s ? s : "", t, size); }
static char const *io_name(int i) { if(form->f == ap_f) ap_ctr_name(); return form->f == ap_f ? ap_l[i] : form->f == gp_f ? gp_l[i] : fname(i); }
static char const *io_side(int k) { return k ? "greater than, exceeds" : "less than"; }

static void io_close(void)
{
    if(!io->here) {
        free_results();
        work_clear();
        terms_free();
        if(io->fresh) m2_free(ap_terms);
        m2_free(work_q);
        m2_free(sig_row);
        if(io->fresh) {
            for(int i = 0; i < XF_MAXF; i++) m2_free(cs[i]);
            memcpy(val[io->which], io->v, sizeof io->v);
            memcpy(sym_e[io->which], io->e, sizeof io->e);
            gt[io->which] = io->side;
        }
        uint32_t const now = filled;
        expr_t *const terms = ap_terms;
#define X(a) memcpy(&a, &io->a, sizeof a);
        IO_ASIDE(X)
#undef X
        if(!io->fresh) { filled = now; ap_terms = terms; xform_save(); }        /* (they are the student's own now) */
    }
    free(io);
    io = NULL;
}
static int io_open(int n, int how)      /* its number + 1; 0: not opened */
{
    if(how == FIO_HERE ? !on_show : n < 0 || n >= XF_NFORMS) return 0;
    if(!(io = calloc(1, sizeof *io))) { fio_said("Memory ERROR", NULL, NULL); return 0; }
    if(how == FIO_HERE) { io->here = true; return (int)(form - xf_forms) + 1; }
    xform_load();
    io->which = n;
    io->fresh = how == FIO_FRESH;
#define X(a) memcpy(&io->a, &a, sizeof a);
    IO_ASIDE(X)
#undef X
    memset(res_e, 0, sizeof res_e);
    memset(res_d, 0, sizeof res_d);
    work_rows = terms_rows = NULL;
    work_q = sig_row = NULL;
    work_n = terms_n = 0;
    work_joined = letter_res = terms_only = result = false;
    if(io->fresh) {
        memcpy(io->v, val[n], sizeof io->v);
        memcpy(io->e, sym_e[n], sizeof io->e);
        io->side = gt[n];
        memset(sym_e[n], 0, sizeof io->e);
        ap_terms = NULL;
        filled &= ~(1u << n);
    }
    set_form(n);
    return n + 1;
}

static void io_field(int i, fio_field_t *f)
{
    f->shown = true;
    if(i == IO_TERMS) { f->kind = FIO_EXPR; f->filled = ap_terms != NULL; strcpy(f->name, "First terms"); return; }
    if(i & IO_SIDE) {
        f->kind = FIO_CHOICE; f->filled = true; f->options = 2;
        io_put(f->name, sizeof f->name, form->f[i & ~IO_SIDE].name);
        return;
    }
    int const r = form->f[i].range;
    bool const angle = r == XF_ANGLE || r == XF_ANG180 || r == XF_DIR;
    f->kind = form->f[i].sym == 'E' && r == XF_IN ? FIO_EXPR : angle ? FIO_ANGLE : FIO_NUMBER;
    f->filled = cs[i] || !isnan(cv[i]);
    io_put(f->name, sizeof f->name, io_name(i));
    io_put(f->unit, sizeof f->unit, form->f[i].unit);
    if(angle || r == XF_PROB || r == XF_UNIT || r == XF_RAD) { f->lo = 0; f->hi = r == XF_ANGLE ? 90 : angle ? 180 : r == XF_RAD ? 2 * M_PI : 1; }
}
static bool io_set(int i, char const *t)
{
    if(i != IO_TERMS && (i & IO_SIDE)) {
        int const k = fio_pick(t, 2, io_side), f = (int)(form - xf_forms);
        i &= ~IO_SIDE;
        if(k >= 0) gt[f] = k ? gt[f] | 1u << i : gt[f] & ~(1u << i);
        return k >= 0;
    }
    if(!*t) {
        if(i == IO_TERMS) { m2_free(ap_terms); ap_terms = NULL; terms_free(); }
        else { cv[i] = NAN; m2_free(cs[i]); cs[i] = NULL; }
        return true;
    }
    if(!fio_type(t)) return false;
    expr_t *was = i == IO_TERMS && ap_terms ? m2_copy(ap_terms, NULL, 0) : NULL;
    line = i;
    enter(-1);
    bool const ok = line != i;                  /* (a refused value stays in its editor) */
    fio_type_end();
    if(i == IO_TERMS && !ok) { m2_free(ap_terms); ap_terms = was; }
    else m2_free(was);
    return ok;
}
static void io_get(int i, char *t, int size)
{
    if(i == IO_TERMS) { if(ap_terms) m2_to_ascii(ap_terms, t, size); return; }
    if(i & IO_SIDE) { io_put(t, size, io_side(is_gt(i & ~IO_SIDE))); return; }
    if(cs[i]) { m2_to_ascii(cs[i], t, size); return; }
    if(isnan(cv[i])) return;
    double const near = 4e-16 * fabs(cv[i]);        /* (0.6 typed may be the number next to 0.6) */
    snprintf(t, size, "%.10g", cv[i]);
    if(fabs(strtod(t, NULL) - cv[i]) > near) snprintf(t, size, "%.15g", cv[i]);
    if(fabs(strtod(t, NULL) - cv[i]) > near) snprintf(t, size, "%.17g", cv[i]);
    char *e = strchr(t, 'e');
    if(e) *e = 'E';
}

/* The answers: of each solution the rows that were asked for; a letter's own answer lines when it has those */
static int io_from(void) { return letter_ans >= 0 && letter_ans < work_n ? letter_ans : work_n; }
static int io_which(int n)      /* the row answer n is of, solution * XF_MAXF + row; -1: there are not so many */
{
    int const was = sol_at;
    for(int k = 0; k < nsols; k++) for(int i = 0; i < form->nf; i++) {
        sol_at = k;
        bool const none = !isnan(asked[i]) || no_such_n(i) || (isnan(sols[k][i]) && !(sym_result && res_e[k][i]) && !(form->f == gp_f && gp_conv < 0 && i == GP_INF));      /* (not found: no answer) */
        sol_at = was;
        if(!none && !n--) return k * XF_MAXF + i;
    }
    return -1;
}
static bool io_answer(int n, fio_answer_t *o)
{
    if(terms_only) return false;
    if(letter_res) {
        if(io_from() + n >= work_n) return false;
        fio_row(o, work_rows[io_from() + n], NULL, false);
        return true;
    }
    int const at = io_which(n), k = at / XF_MAXF, i = at % XF_MAXF;
    if(at < 0) return false;
    double const v = sols[k][i];
    o->set = nsols > 1 ? (uint8_t)(k + 1) : 0;
    io_put(o->name, sizeof o->name, io_name(i));
    if(sym_result && res_e[k][i]) {
        bool const dec = res_dec && res_d[k][i];
        fio_row(o, dec ? res_d[k][i] : res_e[k][i], NULL, true);
        o->v = v;
        if(isfinite(v)) io_put(o->unit, sizeof o->unit, form->f[i].unit);
        return true;
    }
    o->v = v;
    if(isnan(v)) { strcpy(o->text, "No sum to infinity: it diverges"); return true; }
    expr_t *e = m2_new(NULL, 0, false);
    if(e) ev_show(eq_number(v), 2, e);
    fio_row(o, fio_keep(e), NULL, true);
    o->v = v;
    io_put(o->unit, sizeof o->unit, form->f[i].unit);
    return true;
}
/* The lines: what the Result tab says besides, then the Working */
static int io_notes(int n, char *t, int size)   /* note n of the result; 0: there is none */
{
    double const still = letter_res || terms_only ? -1 : rest_f();
    if(still >= 0 && !n--) { snprintf(t, size, "If at rest, it stays at rest: a=0, F=%.4g N. If already sliding:", still * HALF_UP); return FIO_L_TOP; }
    int const was = sol_at;
    bool there = false;
    for(int k = 0; k < nsols && !there && !letter_res && !terms_only; k++) { sol_at = k; there = ap_n_line(t, form->f == gp_f ? 64 : size) && !n--; }
    sol_at = was;
    if(there) return FIO_L_NOTE;
    t[0] = 0;
    return 0;
}
static int io_lines(void)
{
    char t[120];
    int n = 0;
    int const was = sol_at;
    sol_at = 0;                                 /* (whichever solution is looked at) */
    if(!letter_res) make_work();                /* (a letter's lines are there; what the Working joins to them would move its answer) */
    sol_at = was;
    while(io_notes(n, t, sizeof t)) n++;
    return n + (letter_res ? io_from() + (sig_row != NULL) : work_n);
}
static bool io_line(int n, fio_line_t *l)
{
    char t[120];
    int k = 0;
    if(n >= io_lines()) return false;
    while(io_notes(k, t, sizeof t)) {
        if(k++ != n) continue;
        l->kind = (uint8_t)io_notes(n, t, sizeof t);
        snprintf(l->text, sizeof l->text, "%s", t);
        return true;
    }
    n -= k;
    l->e = !letter_res || !sig_row ? work_rows[n] : n ? work_rows[n - 1] : sig_row;
    l->kind = FIO_L_WORK;
    m2_to_linear(l->e, l->text, sizeof l->text);
    return true;
}

int xf_io(int op, fio_arg_t *q)
{
    LATE(formula);
    if(op == FIO_COUNT_) return XF_NFORMS;
    if((op == FIO_TITLE_ || op == FIO_OPEN_) && q->k != FIO_HERE && question_of(q->i) >= 0) return 0;      /* (Solve a Question's now) */
    if(op == FIO_TITLE_) { io_put(q->t, q->size, xf_forms[q->i].title); return 1; }
    if(op == FIO_SHOW_) return x_formula_form(q->i);
    if(op == FIO_OPEN_) return io_open(q->i, q->k);
    if(!io) return 0;
    if(op == FIO_CLOSE_) { io_close(); return 1; }
    if(op == FIO_FIELDS_) { int n = 0; while(io_at(n) != IO_NONE) n++; return n; }
    if(op == FIO_SOLVE_) {
        line = form->nf;
        bad_row = -1;
        result = execute();
        if(result) return 1;
        if(line < form->nf) bad_row = line;
        for(int n = 0; bad_row >= 0 && io_at(n) != IO_NONE; n++) if(io_at(n) == bad_row) fio_err_field = n;
        return 0;
    }
    if(op >= FIO_ANSWERS_ && !result) return 0;
    if(op == FIO_ANSWERS_) { fio_answer_t o; int n = 0; while(io_answer(n, &o)) n++; return n; }
    if(op == FIO_ANSWER_) return io_answer(q->i, q->p);
    if(op == FIO_LINES_) return io_lines();
    if(op == FIO_LINE_) return io_line(q->i, q->p);
    int const i = io_at(q->i);
    if(i == IO_NONE) return 0;
    if(op == FIO_FIELD_) io_field(i, q->p);
    else if(op == FIO_OPTION_) io_put(q->t, q->size, io_side(q->k));
    else if(op == FIO_GET_) io_get(i, q->t, q->size);
    else if(op == FIO_SET_) return io_set(i, q->s);
    return 1;
}
