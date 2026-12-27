/* V210FORMS: the subjects' forms for formio.h (the end of sci.c). A form's fields there: its table if it has one, its rows in their order (the
   steps that are never on the form left out), Accuracy if it has that row. */
static struct {
    bool open, fresh, result;           /* result: the form under it showed one */
    int s;
    view_t *v;                          /* the form, as its course has it */
    sci_form_t const *F;                /* what was on the screen */
    int sn, id;
    uint8_t course;
    sci_group_t const *lg;
    sci_subject_t const *ls;
    state_t *S;
    int line, col, off, top;
} io;
static expr_t *io_e;                    /* the last line given out */

enum { IO_TABLE = -1, IO_ACC = -2, IO_NONE = -3 };
static int io_at(int n)                 /* which row field n is */
{
    if(F->grid && !n--) return IO_TABLE;
    for(int i = 0; i < F->nf; i++) if(F->f[i].sym && !(F->f[i].flags & SF_HIDE) && !n--) return i;
    return !n && numbers() ? IO_ACC : IO_NONE;
}
static int io_fields(void) { int n = 0; while(io_at(n) != IO_NONE) n++; return n; }

static char const *io_opts;
static char const *io_word(int k) { return opt_at(io_opts, k); }
static void io_put(char *t, int size, char const *s) { fio_casio(s ? s : "", t, size); }

static void io_field(int i, fio_field_t *f)
{
    if(i == IO_ACC) {
        f->kind = FIO_CHOICE; f->shown = f->filled = true; f->options = (uint8_t)nopts(acc_opts);
        strcpy(f->name, "Accuracy");
        return;
    }
    if(i == IO_TABLE) {
        f->kind = FIO_TABLE; f->shown = true;
        f->rows = F->grid->rows; f->cols = (uint8_t)grid_cols();
        for(int r = 0; r < f->rows; r++) f->filled |= row_filled(r);
        for(int c = 0; c < f->cols; c++) snprintf(f->name + strlen(f->name), sizeof f->name - strlen(f->name), "%s%s", c ? ", " : "", F->grid->head[c] ? F->grid->head[c] : "");
        return;
    }
    sci_field_t const *q = &F->f[i];
    f->kind = q->opts ? FIO_CHOICE : q->flags & (SF_EXPR | SF_ALG) ? FIO_EXPR : q->flags & SF_MR ? FIO_FORMULA_ : q->flags & SF_WHOLE ? FIO_WHOLE : FIO_NUMBER;
    f->shown = shown(i);
    f->needed = q->flags & SF_ASK;
    f->filled = !isnan(S->v[i]) && !(q->opts && f->needed && !S->v[i]);
    io_put(f->name, sizeof f->name, fname(i));
    f->sym = q->sym;
    io_put(f->sh, sizeof f->sh, q->sh);
    io_put(f->hint, sizeof f->hint, q->ph);
    if(q->opts) { f->options = (uint8_t)nopts(q->opts); return; }
    if(!q->units) { if(q->lo != q->hi) { f->lo = (double)q->lo; f->hi = (double)q->hi; } }
    else {
        int n = 0;
        while(q->units[n].name) n++;
        sci_unit_t const *u = &q->units[S->unit[i]];
        double lo = (double)q->lo, hi = (double)q->hi;
        for(unsigned k = 0; lo == hi && k < sizeof usual / sizeof *usual; k++) if(usual[k].u == q->units) { lo = (double)usual[k].lo; hi = (double)usual[k].hi; }
        if(lo != hi) { f->lo = (lo - u->a) / u->k; f->hi = (hi - u->a) / u->k; }
        f->units = n > 1 ? (uint8_t)n : 0;
        io_put(f->unit, sizeof f->unit, u->name);
    }
    if((q->flags & SF_MR) && isnan(f->lo)) { f->lo = 0.99; f->hi = 1e5; }
    if((q->flags & SF_PCT) && isnan(f->lo)) { f->lo = 0; f->hi = 100; }
}

/* the lit row typed as the student would: the form's own editor, and what it says */
static bool io_enter(char const *t)
{
    bool const words = it[line].t == I_GRID ? strchr("ftv", F->grid->kind[col]) != NULL : F->f[it[line].i].flags & SF_MR;
    bool ok = fio_type(t);
    if(!ok && words) { memset(fio_err, 0, sizeof fio_err); ok = true; }
    if(ok) ok = enter(-1) == E_DONE;
    fio_type_end();
    return ok;
}
static bool io_table(char const *t)
{
    for(int r = 0; r < nrow_max(); r++) {
        memset(S->row[r].cell, 0, sizeof S->row[r].cell);
        memset(S->row[r].csf, 0, sizeof S->row[r].csf);
        for(int c = 0; c < SCI_COLS; c++) S->row[r].cv[c] = NAN;
    }
    for(int r = 0, c = 0; *t; ) {
        char w[96];
        int n = (int)strcspn(t, "\t\n");
        if(n >= (int)sizeof w || r >= nrow_max() || c >= grid_cols()) { fio_said("The table is full", NULL, NULL); return false; }
        memcpy(w, t, n);
        w[n] = 0;
        items();
        if(r >= grid_rows()) { fio_said("The rows have no gap", NULL, NULL); return false; }
        line = r + 1; col = c;
        if(F->grid->kind[c] == 's') {
            io_opts = F->grid->sides;
            int k = n ? fio_pick(w, nopts(io_opts), io_word) : 0;
            if(k < 0) return false;
            S->row[r].cell[c][0] = (char)('0' + k);
        }
        else if(n && !io_enter(w)) return false;
        t += n;
        if(*t == '\t') c++;
        else { r++; c = 0; }
        t += *t != 0;
    }
    return true;
}
static bool io_put_value(int i, char const *t)
{
    if(i == IO_TABLE) return io_table(t);
    if(i == IO_ACC || F->f[i].opts) {
        io_opts = i == IO_ACC ? acc_opts : F->f[i].opts;
        int k = fio_pick(t, nopts(io_opts), io_word);
        if(k < 0) return false;
        if(i == IO_ACC) S->acc = (uint8_t)k; else S->v[i] = k;
        return true;
    }
    items();
    line = 0;
    while(line < nit && !(it[line].t == I_FIELD && it[line].i == i)) line++;
    if(line == nit) { line = 0; fio_said("Not on the form now", fname(i), NULL); return false; }
    bool const formula = F->f[i].flags & (SF_EXPR | SF_ALG);
    S->v[i] = NAN; S->txt[i][0] = 0; S->sf[i] = 0;
    if(!*t) { if(formula) ex_of(i)[0] = 0; return true; }
    return io_enter(t);
}
static bool io_set(int i, char const *t)
{
    void *was = malloc(state_size());
    if(!was) { fio_said("Memory ERROR", NULL, NULL); return false; }
    memcpy(was, S, state_size());
    bool const ok = io_put_value(i, t);
    if(!ok) memcpy(S, was, state_size());
    free(was);
    return ok;
}
/* what is in a field, as io_set takes it */
static void io_get(int i, char *t, int size)
{
    if(i == IO_ACC || (i >= 0 && F->f[i].opts)) { io_put(t, size, opt_at(i == IO_ACC ? acc_opts : F->f[i].opts, i == IO_ACC ? S->acc : (int)S->v[i])); return; }
    if(i >= 0) {
        if(isnan(S->v[i])) return;
        if(F->f[i].flags & (SF_EXPR | SF_ALG)) sci_ascii(ex_of(i), t, size); else io_put(t, size, S->txt[i]);
        return;
    }
    int n = 0, rows = grid_rows();
    if(!F->grid->names) while(rows && !row_filled(rows - 1)) rows--;
    for(int r = 0; r < rows; r++) for(int c = 0; c < grid_cols(); c++) {
        char const *w = S->row[r].cell[c];
        if(F->grid->kind[c] == 's') w = opt_at(F->grid->sides, *w ? *w - '0' : 0);
        if(n + (int)strlen(w) + 2 > size) return;
        n += snprintf(t + n, size - n, "%s%s", c ? "\t" : r ? "\n" : "", w);
    }
}

static expr_t const *io_line_e(char const *cd)
{
    m2_free(io_e);
    return io_e = coded(cd);
}
static void io_text(expr_t const *e, char *t, int size) { if(e) m2_to_linear(e, t, size); }

/* form n: its subject and its row there; NULL: the course has no such form */
static sci_form_t const *io_find(int n, int *s)
{
    *s = 0;
    while(*s < NSUBJ && n >= first_id(*s + 1)) ++*s;
    if(*s == NSUBJ || !*sci_form(n, &(sci_subject_t const *){ NULL })->name) return NULL;
    LATE_TAKE(subj[*s].pack);
    if(!sci_open_now(*s)) return NULL;
    n -= first_id(*s);
    sci_group_t const *G = subj[*s].s->groups;
    while(n >= G->n) n -= G++->n;
    return &G->forms[n];
}
static void io_back(void)               /* what was open before it */
{
    view_free(io.v);
    io.v = NULL;
    F = io.F; lg = io.lg; ls = io.ls; S = io.S; sn = io.sn; form_id = io.id; course = io.course;
}
static int io_open(int n, int how)      /* its number + 1; 0: not opened */
{
    int s;
    if(how == FIO_HERE) {
        if(!F || !S || F->page) return 0;
        io.s = sn;
        io.fresh = false;
        io.open = true;
        io.result = rr != NULL;
        return form_id + 1;
    }
    sci_form_t const *f = io_find(n, &s);
    if(!f || f->page) return false;             /* (a page is a table to read: it has nothing to fill in) */
    io.result = rr != NULL;
    io.F = F; io.lg = lg; io.ls = ls; io.sn = sn; io.id = form_id; io.course = course; io.S = S; io.line = line; io.col = col; io.off = off; io.top = rtop;
    LATE_TAKE(subj[s].pack);
    io.s = s;
    look_at(s);
    io.v = view(f);
    if(io.v) F = &io.v->f;
    state_t *mine = !io.v ? NULL : how == FIO_FRESH ? malloc(state_size()) : kept_for(n);
    if(!mine) { io_back(); fio_said("Memory ERROR", NULL, NULL); return false; }
    form_id = n;
    S = mine;
    if(how == FIO_FRESH) state_new();
    rows_free();
    out_clear();
    line = col = off = 0;
    if(F->sync) F->sync();
    io.fresh = how == FIO_FRESH;
    io.open = true;
    return n + 1;
}
static void io_close(bool here)
{
    io.open = false;
    m2_free(io_e);
    io_e = NULL;
    if(here) return;
    out_clear();
    if(io.fresh) free(S);
    io_back();
    line = io.line; col = io.col; off = io.off;
    if(!F) ps = NULL;
    if(!F || !ls || F->page) return;
    int const s = sn;
    LATE_TAKE(subj[s].pack);
    if(!sci_open_now(s)) return;
    items();
    if(!io.result) return;
    bool const was = fio_on;                    /* the result that was on show, worked out again (as find_here has it) */
    fio_on = false;
    execute();
    fio_on = was;
    line = io.line; rtop = io.top;
}

static bool io_answer(int i, fio_answer_t *a)
{
    if(i >= nans) return false;
    io_put(a->name, sizeof a->name, ans[i].name);
    io_put(a->unit, sizeof a->unit, ans[i].unit);
    a->v = ans[i].v;
    a->e = io_line_e(ans[i].val);
    io_text(a->e, a->text, sizeof a->text);
    return true;
}
static bool io_line(int i, fio_line_t *l)
{
    if(i >= nln) return false;
    l->kind = i < nup ? FIO_L_TOP : i < nck ? FIO_L_NOTE : FIO_L_WORK;
    l->e = io_line_e(ln_t[i]);
    io_text(l->e, l->text, sizeof l->text);
    return true;
}

int sci_io(int op, fio_arg_t *q)
{
    LATE(sci);
    static bool here;
    if(op == FIO_COUNT_) return sci_count();
    if(op == FIO_SHOW_) return sci_open(q->i);
    if(op == FIO_TITLE_) { int s; sci_form_t const *f = io_find(q->i, &s); if(!f || f->page) return 0; io_put(q->t, q->size, sci_form(q->i, &(sci_subject_t const *){ NULL })->name); return 1; }
    if(op == FIO_OPEN_) { here = q->k == FIO_HERE; return io_open(q->i, q->k); }
    if(!io.open) return 0;
    if(op == FIO_CLOSE_) { io_close(here); return 1; }
    LATE_TAKE(subj[io.s].pack);
    if(!sci_open_now(io.s)) return 0;
    if(op == FIO_FIELDS_) return io_fields();
    if(here && !io.result && (op == FIO_ANSWERS_ || op == FIO_LINES_)) return 0;      /* (a refused solve leaves lines behind that the screen never shows) */
    if(op == FIO_ANSWERS_) return nans;
    if(op == FIO_ANSWER_) return io_answer(q->i, q->p);
    if(op == FIO_LINES_) return nln;
    if(op == FIO_LINE_) return io_line(q->i, q->p);
    if(op == FIO_SOLVE_) {
        items();
        line = nit - 1;
        bool const ok = execute();
        if(!ok && it[line].t == I_FIELD) for(int n = 0, i; (i = io_at(n)) != IO_NONE; n++) if(i == it[line].i) fio_err_field = n;
        return ok;
    }
    int const i = io_at(q->i);
    if(i == IO_NONE) return 0;
    if(op == FIO_FIELD_) io_field(i, q->p);
    else if(op == FIO_OPTION_) io_put(q->t, q->size, opt_at(i == IO_ACC ? acc_opts : F->f[i].opts, q->k));
    else if(op == FIO_UNIT_) io_put(q->t, q->size, F->f[i].units[q->k].name);
    else if(op == FIO_SET_UNIT_) S->unit[i] = (uint8_t)q->k;
    else if(op == FIO_GET_) io_get(i, q->t, q->size);
    else if(op == FIO_SET_) { out_clear(); return io_set(i, q->s); }
    return 1;
}
