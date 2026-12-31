/* V210FORMS: Solve a Question's types and the Working tools' forms for formio.h (the end of x_eqx.c). Numbers: a type's own (XS_STAT ...), and
   IO_X + a form's (X_TRIG ...). A field is a row of the form that can be filled in; a heading's words (Point A) go with the rows under it.
   Four kinds are filled in elsewhere on the calculator and here: the f(x) or matrix a tool was opened on is its first field; Transformation and
   the others that choose among Graph&Table's graphs need graphs there; a type of its own screens (Discrete: cs.c) is not here. */
_Static_assert(256 + X_TRIG == FIO_X_TRIG && 256 + X_SIGN == FIO_X_SIGN && 256 + X_NEWTON == FIO_X_NEWTON && 256 + X_FIXED == FIO_X_FIXED && 256 + X_TRAP == FIO_X_TRAP, "formio.h");
#define IO_X 256
static struct {
    bool open, fresh;
    int n;                              /* the form's number */
    /* what was there before: the form on the screen with its result, and what the student typed in form w */
    int which, line, more_at, solve_t, w, nrows, res_head, tcol;
    form_t const *form;
    form_t tform;
    expr_t **fv, *fx[MAXF], *cell[TMAX][2], *carried[MAXF], *given, *given_grid;
    uint8_t ch[MAXF];
    char given_ascii[sizeof given_ascii];
    row_t *rows;
    bool any_dec, carry_live, f_ok;
    char const *res_unit;
    expr_t **work_rows, *work_q, *paste_x, *paste_d, *f_rhs;
    int work_n, letter_said, f_dep, f_ind;
    uint64_t solve_shown;
    uint8_t work_blue[sizeof work_blue];
    void (*err_behind)(void);
    void *carry;
} *io;

bool xq_usual_rows(int n) { return n >= IO_X || (n < XS_N && !(n < NEFORMS && sform(n) == &eforms[n]) && sform(n) != &gcse_vt); }     /* (its rows are those x_usual.c's string is for) */
static bool io_graphs(int w) { return w == X_TRANSF || w == X_RANGE || w == X_INVERSE || w == X_COMPOSE; }
static bool io_matrix(void) { return which == X_MDET || which == X_MINV; }
static bool io_there(int n)
{
    if(n < XS_N) return n >= 0 && n != XS_DISCR && !xs_hidden(n);
    n -= IO_X;
    return n >= 0 && n < X_SOLVE && n != X_DE1F;
}
/* (Area's last row comes and goes with a choice: it always has a number) */
static int io_nf(void) { return which == X_AREA ? forms[X_AREA].nf : form->nf; }
static field_t const *io_f(int i) { return which == X_AREA ? &forms[X_AREA].f[i] : &form->f[i]; }
static int io_at(int n)                 /* field n's row, -1: none */
{
    if(io_matrix()) return n ? -1 : 0;
    if(which == X_DTABLE && !n--) return 0;                 /* (its cells) */
    for(int i = 0; i < io_nf(); i++) if(io_f(i)->kind != F_HEAD && !n--) return i;
    return -1;
}
static void io_put(char *t, int size, char const *s) { fio_casio(s ? s : "", t, size); }

/* Graph&Table's graphs as the choices, as xq_gt has them */
static bool io_graph_form(int w)
{
    if(graph_options(-1) < 0) { fio_said("No Graph", "Type a y= function first", NULL); return false; }
    static field_t tf[MAXF];
    tform = forms[w];
    memcpy(tf, tform.f, sizeof(field_t) * tform.nf);
    tform.f = tf;
    for(int i = 0; i < (w == X_TRANSF || w == X_COMPOSE ? 2 : 1); i++) tf[i].tag = ttag;
    int const n = choice_count(&tform.f[0]);
    for(int i = 0; i < 2; i++) if(ch[w][i] >= n) ch[w][i] = 0;
    return true;
}
static void io_empty(int w)             /* form w as it is before anything is typed */
{
    for(int i = 0; i < MAXF; i++) fx[w][i] = NULL;
    memset(ch[w], 0, sizeof ch[w]);
    if(w == X_DTABLE) memset(tcell, 0, sizeof tcell);
}
static void io_free(int w)
{
    for(int i = 0; i < MAXF; i++) m2_free(fx[w][i]);
    for(int i = 0; w == X_DTABLE && i < 2 * TMAX; i++) m2_free(tcell[i / 2][i % 2]);
}
static void io_close(void);
static bool io_open(int n, int how)
{
    if(how == FIO_HERE) {
        if(!on_show) return false;
        n = which == X_SOLVE ? solve_t : IO_X + which;
    }
    else if(!io_there(n)) return false;
    int const w = n < XS_N ? X_SOLVE : n - IO_X;
    if(how != FIO_HERE && w == X_SOLVE && XS_FURTHER(n) && n != XS_FDRV && !PART_READY(furth, NULL)) return false;
    io = calloc(1, sizeof *io);
    if(io && how != FIO_HERE) io->rows = malloc((size_t)(nrows + 1) * sizeof *rows);
    if(!io || (how != FIO_HERE && !io->rows)) { free(io); io = NULL; fio_said("Memory ERROR", NULL, NULL); return false; }
    io->n = n;
    io->w = w;
    if(how == FIO_HERE) return io->open = true;
    io->which = which; io->form = form; io->fv = fv; io->line = line; io->more_at = more_at; io->solve_t = solve_t; io->tform = tform;
    io->nrows = nrows; io->res_head = res_head;
    io->any_dec = any_dec; io->res_unit = res_unit; io->tcol = tcol; io->err_behind = err_behind;
    memcpy(io->rows, rows, (size_t)nrows * sizeof *rows);
    io->work_rows = work_rows; io->work_n = work_n; io->work_q = work_q; io->letter_said = letter_said; io->paste_x = paste_x; io->paste_d = paste_d;
    io->solve_shown = solve_shown;
    memcpy(io->work_blue, work_blue, sizeof work_blue);
    io->f_ok = f_ok; io->f_dep = f_dep; io->f_ind = f_ind; io->f_rhs = f_rhs;
    nrows = work_n = letter_said = 0;
    work_rows = NULL;
    work_q = paste_x = paste_d = f_rhs = NULL;
    f_ok = false;
    io->fresh = io_fresh = how == FIO_FRESH;
    if(io->fresh) {
        memcpy(io->fx, fx[w], sizeof io->fx);
        memcpy(io->ch, ch[w], sizeof io->ch);
        memcpy(io->cell, tcell, sizeof io->cell);
        memcpy(io->carried, carried, sizeof carried);
        memcpy(io->given_ascii, given_ascii, sizeof given_ascii);
        io->given = given; io->given_grid = given_grid;
        io->carry_live = carry_live;
        io->carry = xs_carry_aside();
        io_empty(w);
        memset(carried, 0, sizeof carried);
        given = given_grid = NULL;
        given_ascii[0] = 0;
        carry_live = false;
    }
    else if(w == X_SOLVE && n != solve_t) io_free(w), io_empty(w), memset(carried, 0, sizeof carried);
    bool const new_type = w == X_SOLVE && (io->fresh || n != solve_t);
    if(w == X_SOLVE) solve_t = n;
    for(int k = 0; new_type && board()->sf3 && n >= XS_BTEST && k < sform(n)->nf; k++)      /* (as solve_form has it) */
        if(!strcmp(sform(n)->f[k].name, "Accuracy:")) ch[X_SOLVE][k] = 1;
    if(io_graphs(w) && !io_graph_form(w)) { io->open = true; io_close(); return false; }
    enter_form(w);
    if(io->fresh && family(w) >= 0) { m2_free(fv[0]); fv[0] = NULL; }       /* (not the family's f(x)) */
    if(!given_name[0]) given_name[0] = 'A';
    return io->open = true;
}
static void io_close(void)
{
    if(!io->rows) { free(io); io = NULL; return; }        /* (only read) */
    free_results();
    m2_free(f_rhs);
    memcpy(rows, io->rows, (size_t)io->nrows * sizeof *rows);
    nrows = io->nrows; res_head = io->res_head;
    any_dec = io->any_dec; res_unit = io->res_unit; tcol = io->tcol; err_behind = io->err_behind;
    work_rows = io->work_rows; work_n = io->work_n; work_q = io->work_q; letter_said = io->letter_said; paste_x = io->paste_x; paste_d = io->paste_d;
    solve_shown = io->solve_shown;
    memcpy(work_blue, io->work_blue, sizeof work_blue);
    f_ok = io->f_ok; f_dep = io->f_dep; f_ind = io->f_ind; f_rhs = io->f_rhs;
    if(io->fresh) {
        io_free(io->w);
        memcpy(fx[io->w], io->fx, sizeof io->fx);
        memcpy(ch[io->w], io->ch, sizeof io->ch);
        memcpy(tcell, io->cell, sizeof io->cell);
        memcpy(carried, io->carried, sizeof carried);
        m2_free(given); m2_free(given_grid);
        given = io->given; given_grid = io->given_grid;
        memcpy(given_ascii, io->given_ascii, sizeof given_ascii);
        xs_carry_back(io->carry);
        carry_live = io->carry_live;
        solve_t = io->solve_t;
    }
    io_fresh = false;
    which = io->which; form = io->form; fv = io->fv; line = io->line; more_at = io->more_at;
    if(which == X_AREA) area_rows();
    if(form == &tform) { tform = io->tform; io_graph_form(which); }
    free(io->rows);
    free(io);
    io = NULL;
}

static void io_field(int i, fio_field_t *f)
{
    if(io_matrix()) {
        f->kind = FIO_TABLE; f->shown = f->needed = true; f->rows = f->cols = which == X_MDET ? 4 : 3; f->filled = given_grid != NULL;
        strcpy(f->name, "Matrix");
        return;
    }
    static uint8_t const kind[] = { [F_EQ] = FIO_EQUATION, [F_EXPR] = FIO_EXPR, [F_TEXPR] = FIO_EXPR, [F_NUM] = FIO_NUMBER, [F_ANGLE] = FIO_ANGLE, [F_WHOLE] = FIO_WHOLE,
        [F_GIVEN] = FIO_EXPR, [F_CHOICE] = FIO_CHOICE };
    field_t const *q = io_f(i);
    f->kind = kind[q->kind];
    io_put(f->name, sizeof f->name, fname(which == X_AREA ? q : &form->f[i]));
    int h = i;
    while(h >= 0 && io_f(h)->kind != F_HEAD) h--;
    if(which == X_DTABLE) h = -1;
    if(h >= 0) io_put(f->head, sizeof f->head, fname(io_f(h)));
    if(q->kind == F_GIVEN) { f->shown = f->needed = true; f->filled = given != NULL; return; }
    f->shown = i < form->nf && !idle_row(i);
    if(q->kind == F_CHOICE) { f->options = (uint8_t)choice_count(q); f->filled = true; return; }
    f->filled = fv[i] != NULL;
    f->needed = !q->optional && !default_ascii(q) && f->shown;
    io_put(f->unit, sizeof f->unit, unit_of(q));
    char const *t = which == X_SOLVE ? xs_field_tag(solve_t, i, ch[which]) : NULL;
    if(default_shown(q)) t = default_shown(q);
    else if(!t && q->tag && !f->unit[0]) t = q->tag;
    io_put(f->hint, sizeof f->hint, t);
}

static char const *io_word(int k) { static char t[64]; choice_text(io_f(io_row), k, t, sizeof t); return t; }
static expr_t *io_take(void) { expr_t *e = fio_typed; fio_typed = NULL; return e; }        /* what fio_type read */
static bool io_cells(char const *t, int cols, int rows_, expr_t **out)       /* a table's text into rows_ x cols cells */
{
    for(int r = 0, c = 0; *t; ) {
        char w[200];
        int const n = (int)strcspn(t, "\t\n");
        if(n >= (int)sizeof w || r >= rows_ || c >= cols) { fio_said("The table is full", NULL, NULL); return false; }
        memcpy(w, t, n);
        w[n] = 0;
        if(n) {
            if(!fio_type(w)) return false;
            out[r * cols + c] = io_take();
            fio_type_end();
        }
        t += n;
        if(*t == '\t') c++;
        else { r++; c = 0; }
        t += *t != 0;
    }
    return true;
}
static bool io_set_matrix(char const *t)
{
    expr_t *cell[16] = { NULL };
    int n = 1;
    for(char const *p = t; *p; p++) n += *p == '\n';
    if(n < 2 || n > (which == X_MDET ? 4 : 3)) { fio_said("Dimension ERROR", which == X_MDET ? "A square matrix, 2x2 to 4x4" : "Inverse: 2x2 or 3x3", NULL); return false; }
    bool const ok = io_cells(t, n, n, cell);
    if(ok) {
        m2_free(given_grid);
        given_grid = m2_new(NULL, 0, false);
        cursor_t c = { given_grid, 0 };
        if(given_grid) m2_insert_grid(&c, n, n);
        for(int k = 0; given_grid && given_grid->n && k < n * n; k++) {
            expr_t *g = m2_grid_cell(&given_grid->it[0], k);
            cursor_t cc = { g, 0 };
            if(g && cell[k]) m2_insert_expr(&cc, cell[k]);
            else if(g) m2_insert_char(&cc, '0');
        }
    }
    for(int k = 0; k < 16; k++) m2_free(cell[k]);
    return ok;
}
static bool io_set(int i, char const *t)
{
    if(io_matrix()) return io_set_matrix(t);
    field_t const *q = io_f(i);
    if(q->kind == F_CHOICE) {
        int const k = fio_pick(t, choice_count(q), io_word);
        if(k < 0) return false;
        ch[which][i] = (uint8_t)k;
        if(which == X_AREA) area_rows();
        return true;
    }
    if(*t && !fio_type(t)) return false;
    expr_t *e = *t ? io_take() : NULL;
    fio_type_end();
    if(q->kind == F_GIVEN) {
        m2_free(given);
        given = NULL;
        given_ascii[0] = 0;
        if(!e) return true;
        m2_to_ascii(e, given_ascii, sizeof given_ascii);
        m2_free(e);
        cas_reset();
        cx p = cas_parse(given_ascii);
        if(p && !cas_error) given = show(cas_expand(p));
        cas_reset();
        if(!given) fio_said(ev_message(EV_SYNTAX), NULL, NULL);
        return given != NULL;
    }
    m2_free(fv[i]);
    fv[i] = e;
    carried[i] = which == X_SOLVE ? NULL : carried[i];
    shared_put(i);
    if(which == X_TRAP && (i == 4 || i == 5)) trap_sync(i);
    return true;
}
/* Discrete (Table): its cells are the first field, before Find, From and To */
static bool io_set_cells(char const *t)
{
    expr_t *cell[2 * TMAX] = { NULL };
    bool const ok = io_cells(t, 2, TMAX, cell);
    for(int k = 0; k < 2 * TMAX; k++) {
        if(!ok) { m2_free(cell[k]); continue; }
        m2_free(tcell[k / 2][k % 2]);
        tcell[k / 2][k % 2] = cell[k];
    }
    return ok;
}
static void io_get_cells(expr_t *const *cell, int n, int cols, char *t, int size)
{
    int at = 0;
    for(int k = 0; k < n && at < size - 1; k++) {
        if(k) t[at++] = k % cols ? '\t' : '\n';
        t[at] = 0;
        if(cell[k]) m2_to_ascii(cell[k], t + at, size - at);
        at += (int)strlen(t + at);
    }
}
static void io_get(int i, char *t, int size)
{
    if(io_matrix()) {
        expr_t *cell[16];
        int const n = given_grid && given_grid->n ? given_grid->it[0].code & 255 : 0;
        for(int k = 0; k < n * n; k++) cell[k] = m2_grid_cell(&given_grid->it[0], k);
        io_get_cells(cell, n * n, n, t, size);
        return;
    }
    if(io_f(i)->kind == F_CHOICE) io_put(t, size, io_word(ch[which][i]));
    else if(io_f(i)->kind == F_GIVEN) io_put(t, size, given_ascii);
    else if(fv[i]) m2_to_ascii(fv[i], t, size);
}

static bool io_solve(void)
{
    line = form->nf;
    if(!io_matrix()) return execute();
    if(!given_grid || !given_grid->n) { fio_said("Missing Value", "Fill in the matrix", NULL); return false; }
    static char cmd[1200];
    int const n = given_grid->it[0].code & 255;
    int len = snprintf(cmd, sizeof cmd, "%s((", which == X_MINV ? "minv" : "mdet");
    for(int k = 0; k < n * n; k++) {
        char t[120];
        m2_to_ascii(m2_grid_cell(&given_grid->it[0], k), t, sizeof t);
        len = txt_add(cmd, sizeof cmd, len, "%s%s", k % n ? "," : k ? "),(" : "(", t);
    }
    txt_add(cmd, sizeof cmd, len, ")))");
    a[0][0] = 0;
    return run_cmd(cmd);
}

/* the rows of the headline that are answers; the rest are lines */
static bool io_is_answer(int r) { return r < head_rows() && !rows[r].blue && !rows[r].wrap && rows[r].x; }
static int io_nth(int n, bool answer) { for(int r = 0; r < nrows; r++) if(io_is_answer(r) == answer && !n--) return r; return -1; }
static int io_count(bool answer) { int n = 0; while(io_nth(n, answer) >= 0) n++; return n; }
static bool io_answer(int i, fio_answer_t *o)
{
    int const k = io_nth(i, true);
    if(k < 0) return false;
    row_t const *r = &rows[k];
    io_put(o->name, sizeof o->name, r->lab[0] || !k || rows[k - 1].x ? r->lab : rows[k - 1].lab);      /* (Inflection, and the point under it) */
    io_put(o->unit, sizeof o->unit, r->unit);
    fio_row(o, r->x, r->d, r->lab[0] != 0);
    return true;
}
static bool io_line(int i, fio_line_t *l)
{
    int const k = io_nth(i, false);
    expr_t const *e;
    if(k >= 0) {
        e = fio_keep(row_expr(&rows[k], rows[k].x));
        l->kind = k < head_rows() ? FIO_L_TOP : rows[k].blue ? FIO_L_NOTE : FIO_L_WORK;
    }
    else {
        int const w = i - io_count(false);
        if(w < 0 || w >= work_n) return false;
        e = work_rows[w];
        l->kind = work_is_blue(w) ? FIO_L_HEAD : FIO_L_WORK;
    }
    l->e = e;
    if(e) m2_to_linear(e, l->text, sizeof l->text);
    return true;
}

static bool io_show(int n)
{
    if(!io_there(n)) return false;
    if(n < XS_N) return xq_solve_only(n);
    int const w = n - IO_X;
    if(io_graphs(w) && !io_graph_form(w)) { eq_error("No Graph", "Type a y= function first", NULL); return false; }
    bool home;
    pasted = NULL;
    in_dist = w >= X_DTABLE && w <= X_RTH;
    if(w == X_MDET || w == X_MINV) {
        which = w; form = &forms[w]; fv = fx[w];
        on_show++;
        home = io_solve() && answer_only();
        on_show--;
    }
    else home = run_form(w);
    in_dist = false;
    m2_free(pasted);
    pasted = NULL;
    return home;
}
static int io_ask(int op, fio_arg_t *q)
{
    bool const cells = which == X_DTABLE;
    if(op == FIO_CLOSE_) { io_close(); return 1; }
    if(op == FIO_FIELDS_) { int n = 0; while(io_at(n) >= 0) n++; return n; }
    if(op == FIO_SOLVE_) {
        bool const ok = io_solve();
        if(!ok && cells) { fio_err_field = line < t_lines() ? 0 : t_field(line) > 0 ? t_field(line) - 1 : -1; return ok; }
        if(!ok && line < form->nf) for(int n = 0; io_at(n) >= 0; n++) if(io_at(n) == line) fio_err_field = n;
        return ok;
    }
    if(op == FIO_ANSWERS_) return io_count(true);
    if(op == FIO_LINES_) return io_count(false) + work_n;
    if(op == FIO_ANSWER_) return io_answer(q->i, q->p);
    if(op == FIO_LINE_) return io_line(q->i, q->p);
    int const i = io_row = io_at(q->i);
    if(i < 0) return 0;
    if(cells && q->i == 0) {
        if(op == FIO_SET_) { free_results(); return io_set_cells(q->s); }
        if(op == FIO_GET_) io_get_cells(tcell[0], 2 * table_rows(), 2, q->t, q->size);
        if(op == FIO_FIELD_) {
            fio_field_t *f = q->p;
            f->kind = FIO_TABLE; f->shown = f->needed = true; f->rows = TMAX; f->cols = 2; f->filled = table_rows() > 0;
            strcpy(f->name, "x, P(X=x)");
        }
        return 1;
    }
    if(op == FIO_FIELD_) io_field(i, q->p);
    else if(op == FIO_OPTION_) io_put(q->t, q->size, io_word(q->k));
    else if(op == FIO_GET_) io_get(i, q->t, q->size);
    else if(op == FIO_SET_) { free_results(); return io_set(i, q->s); }
    return 1;
}
int xq_io(int op, fio_arg_t *q)
{
    LATE(solve);
    if(op == FIO_COUNT_) return IO_X + X_COUNT;
    if(op == FIO_TITLE_) { if(!io_there(q->i)) return 0; io_put(q->t, q->size, q->i < XS_N ? xq_solve_name(q->i) : forms[q->i - IO_X].title); return 1; }
    if(op == FIO_SHOW_) return io_show(q->i);
    if(op != FIO_OPEN_ && !io) return 0;
    int const n = op == FIO_OPEN_ && q->k != FIO_HERE ? q->i : io ? io->n : which == X_SOLVE ? solve_t : IO_X;
    int const was = n < XS_N ? subject_use(xs_subject(n)) : subject_in_use();        /* (the board that answers is its subject's: xq_solve_form) */
    int const r = op == FIO_OPEN_ ? io_open(q->i, q->k) ? io->n + 1 : 0 : io_ask(op, q);
    subject_use(was);
    return r;
}
