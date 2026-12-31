/* V210FORMS: Computer Science's and Discrete's tools for formio.h (the end of cs.c). Their numbers are those of cs_open_any (cs.h); a page of
   facts is not listed. Discrete's are asked through dm_io (dm.c), so that its part is there in every call; T is looked up again each time. */
#include <ctype.h>
#define IO_ASIDE(X) X(sub) X(S) X(lt) X(line) X(fresh) X(stepped) X(rtop) X(rx) X(rtext) X(ln) X(dl) X(colw) X(text_n) X(text_size) X(nl) X(ln_size) X(nd) \
    X(dl_size) X(ncolw) X(colw_size) X(lost) X(err_behind) X(shared)
static struct {
    bool fresh_, here;
    int n, tool_was;                    /* its number in its subject; the one on the screen, -1 */
    state_t *mine;                      /* the student's own rows of it */
    uint8_t *sheet[CS_NF];              /* ... and tables */
    cs_tool_t const *T;
#define X(a) __typeof__(a) a;
    IO_ASIDE(X)
#undef X
} *io;

static void io_put(char *t, int size, char const *s) { fio_casio(s ? s : "", t, size); }
static int io_tools(void) { int n = 0; for(int i = 0; i < NTOPICS; i++) n += TOPIC(i)->n; return n; }
static int io_here(void) { int k = 0; while(k < io_tools() && tool_at(k) != T) k++; return k; }

static void io_close(void)
{
    if(!io->here) {
        lines_free();
        if(io->fresh_) {
            free(S);
            states[tool_no(T)] = io->mine;
            for(int i = 0; i < T->nf; i++) if(io->sheet[i]) { cs_sheet_load(T->f[i].sheet, io->sheet[i]); free(io->sheet[i]); }
        }
        else memcpy(io->shared, shared, sizeof shared);         /* (the student's own now) */
        T = io->T;
#define X(a) memcpy(&a, &io->a, sizeof a);
        IO_ASIDE(X)
#undef X
    }
    free(io);
    io = NULL;
}
static int io_open(cs_subject_t const *s, int n, int how)      /* its number + 1; 0: not opened */
{
    if(!(io = calloc(1, sizeof *io))) { fio_said("Memory ERROR", NULL, NULL); return 0; }
    if(how == FIO_HERE) {
        io->here = true;
        return 1 + (io->n = io_here());
    }
    io->T = T;
#define X(a) memcpy(&io->a, &a, sizeof a);
    IO_ASIDE(X)
#undef X
    sub = s;
    io->n = n;
    cs_tool_t const *t = n < io_tools() ? tool_at(n) : NULL;
    if(!t || !t->nf) { sub = io->sub; free(io); io = NULL; return 0; }
    rtext = NULL; ln = NULL; dl = NULL; colw = NULL;
    lines_free();
    T = t;
    if(how == FIO_FRESH) {
        io->fresh_ = true;
        io->mine = states[tool_no(t)];
        states[tool_no(t)] = NULL;
        memset(shared, 0, sizeof shared);
        for(int i = 0; i < t->nf; i++) if(t->f[i].kind == CF_SHEET) {
            if((io->sheet[i] = malloc(cs_sheet_bytes(t->f[i].sheet)))) cs_sheet_save(t->f[i].sheet, io->sheet[i]);
            else io->fresh_ = false;
        }
    }
    bool const room = how != FIO_FRESH || io->fresh_;
    if(room && enter_tool(t)) {
        for(int i = 0; io->fresh_ && i < t->nf; i++) if(t->f[i].kind == CF_SHEET) cs_sheet_fill(t->f[i].sheet, NULL, -1);
        line = 0;
        return n + 1;
    }
    if(how == FIO_FRESH) states[tool_no(t)] = io->mine;
    for(int i = 0; i < t->nf; i++) free(io->sheet[i]);
    T = io->T;
#define X(a) memcpy(&a, &io->a, sizeof a);
    IO_ASIDE(X)
#undef X
    free(io);
    io = NULL;
    fio_said("Memory ERROR", NULL, NULL);
    return 0;
}

static int io_i;
static char const *io_word(int k) { static char t[64]; opt_text(T->f[io_i].opts, k, t, sizeof t); return t; }
static void io_field(int i, fio_field_t *f)
{
    static uint8_t const kind[] = { [CF_TEXT] = FIO_TEXT, [CF_NUM] = FIO_NUMBER, [CF_CHOICE] = FIO_CHOICE, [CF_WORD] = FIO_TEXT, [CF_BOOL] = FIO_TEXT, [CF_PROG] = FIO_TABLE,
        [CF_NODES] = FIO_TEXT, [CF_SHEET] = FIO_TABLE };
    cs_field_t const *q = &T->f[i];
    f->kind = kind[q->kind];
    f->shown = visible(i);
    io_put(f->name, sizeof f->name, label_of(i));
    if(q->kind == CF_CHOICE) { f->options = (uint8_t)opt_count(q->opts); f->filled = true; }
    else if(q->kind == CF_PROG) { f->rows = CS_LINES; f->cols = 1; f->filled = S->np > 0; }
    else if(q->kind == CF_SHEET) {
        int r, c;
        cs_size(q->sheet, &r, &c);
        f->rows = q->sheet->rows; f->cols = q->sheet->kind == SK_ROWS || !c ? q->sheet->cols : (uint8_t)c; f->filled = r > 0;
    }
    else f->filled = S->v[i][0] != 0;
}
static bool io_set(int i, char const *t)
{
    cs_field_t const *q = &T->f[i];
    int const n = (int)strlen(t);
    if(q->kind == CF_CHOICE) {
        io_i = i;
        int const k = fio_pick(t, opt_count(q->opts), io_word);
        if(k >= 0) *choice(i) = (uint8_t)k;
        return k >= 0;
    }
    if(q->kind == CF_SHEET) {
        char *v = malloc(n + 1);
        if(!v) { fio_said("Memory ERROR", NULL, NULL); return false; }
        for(int k = 0; k <= n; k++) v[k] = t[k] == '\t' ? ':' : t[k] == '\n' ? '/' : t[k];
        cs_sheet_fill(q->sheet, v, n ? n : -1);
        free(v);
        return true;
    }
    if(q->kind == CF_PROG) {
        int lines = 0;
        for(char const *p = t; *p; p += strcspn(p, "\n"), p += *p != 0) if(strcspn(p, "\n") >= CS_LLEN || ++lines > CS_LINES) { fio_said("Too long", NULL, NULL); return false; }
        memset(S->p, 0, CS_LINES * CS_LLEN);
        S->np = 0;
        for(char const *p = t; *p; p += strcspn(p, "\n"), p += *p != 0) memcpy(S->p[S->np++], p, strcspn(p, "\n"));
        return true;
    }
    if(n >= CS_VLEN) { fio_said("Too long", NULL, NULL); return false; }
    /* (what the keys can type there) */
    if(q->kind < CF_WORD && strspn(t, "0123456789ABCDEF-.") != (size_t)n) { fio_said("Digits, A to F, - or .", NULL, NULL); return false; }
    strcpy(S->v[i], t);
    return true;
}
static void io_get(int i, char *t, int size)
{
    cs_field_t const *q = &T->f[i];
    if(q->kind == CF_CHOICE) { io_i = i; io_put(t, size, io_word(*choice(i))); }
    else if(q->kind == CF_SHEET) cs_sheet_get(q->sheet, t, size);
    else if(q->kind == CF_PROG) for(int j = 0, k = 0; j < S->np && k < size - 1; j++) k += snprintf(t + k, size - k, "%s%s", j ? "\n" : "", S->p[j]);
    else io_put(t, size, S->v[i]);
}

/* A line without this file's own signs (cs.h): a bar over a text is NOT( ), a table's cells have a tab between them */
static void io_text(char const *s, char *t, int size)
{
    int n = 0;
    for(; *s && n < size - 8; s++) {
        char const *w = *s == 1 ? "NOT(" : *s == 2 ? ")" : *s == 3 ? " XOR " : *s == 4 ? "." : *s == 5 ? "_" : *s == 7 ? "\x7f\x53" : NULL;
        if(w) { strcpy(t + n, w); n += (int)strlen(w); }
        else if(*s == 6) {
            while(n && t[n - 1] == ' ') n--;
            if(n) t[n++] = '\t';
            while(s[1] == ' ') s++;
        }
        else t[n++] = *s;
    }
    while(n && t[n - 1] == '\t') n--;           /* (the table's right side) */
    t[n] = 0;
}
static int io_nth(int n, bool answer) { for(int i = 0; i < nl; i++) if(((ln[i].kind & 7) == L_ANSWER) == answer && !n--) return i; return -1; }
static int io_count(bool answer) { int n = 0; while(io_nth(n, answer) >= 0) n++; return n; }
static bool io_answer(int i, fio_answer_t *o)
{
    int const k = io_nth(i, true);
    if(k < 0) return false;
    char t[sizeof o->text + sizeof o->name], *v = t, *e = NULL;
    io_text(rtext + ln[k].at, t, sizeof t);
    if((v = strchr(t, '=')) && !strchr(v + 1, '=') && v - t + 2 < (int)sizeof o->name) {      /* "x = 12": its name and value */
        char const c = *++v;
        *v = 0;
        strcpy(o->name, t);
        *v = c;
        while(*v == ' ') v++;
    }
    else v = t;
    io_put(o->text, sizeof o->text, v);
    char num[40];
    snprintf(num, sizeof num, "%s%s", (uint8_t)*v == 0x87 ? "-" : "", (uint8_t)*v == 0x87 ? v + 1 : v);
    double const d = strtod(num, &e);
    /* (0101 or 1100: binary, as far as anyone can tell) */
    int const n = (int)strlen(num);
    if(e > num && !*e && strspn(num, "-.0123456789") == (size_t)n && !(num[0] == '0' && isdigit((unsigned char)num[1])) && !(n > 2 && strspn(num, "01.") == (size_t)n)) o->v = d;
    return true;
}
static bool io_line(int i, fio_line_t *l)
{
    static uint8_t const kind[8] = { [L_BLACK] = FIO_L_WORK, [L_BLUE] = FIO_L_NOTE, [L_CELLS] = FIO_L_TABLE, [L_HEADS] = FIO_L_TABLE, [L_PIC] = FIO_L_PICTURE };
    int const k = io_nth(i, false);
    if(k < 0) return false;
    l->kind = ln[k].kind & L_BOLD ? FIO_L_HEAD : kind[ln[k].kind & 7];
    if(l->kind != FIO_L_PICTURE) io_text(rtext + ln[k].at, l->text, sizeof l->text);
    return true;
}

static int io_ask(cs_subject_t const *s, int op, fio_arg_t *q)
{
    if(op == FIO_OPEN_) return io_open(s, q->i, q->k);
    if(!io->here) sub = s;
    T = tool_at(io->n);                         /* (its part may have been read again since the last call) */
    if(op == FIO_CLOSE_) { io_close(); return 1; }
    if(op == FIO_FIELDS_) return T->nf;
    if(op == FIO_SOLVE_) return execute();
    if(op == FIO_ANSWERS_ || op == FIO_LINES_ || op == FIO_ANSWER_ || op == FIO_LINE_) {
        if(io->here && on_show != 2) return 0;
        return op == FIO_ANSWERS_ ? io_count(true) : op == FIO_LINES_ ? io_count(false) : op == FIO_ANSWER_ ? io_answer(q->i, q->p) : io_line(q->i, q->p);
    }
    int const i = q->i;
    if(op == FIO_FIELD_) io_field(i, q->p);
    else if(op == FIO_OPTION_) { io_i = i; io_put(q->t, q->size, io_word(q->k)); }
    else if(op == FIO_GET_) io_get(i, q->t, q->size);
    else if(op == FIO_SET_) return io_set(i, q->s);
    return 1;
}
int cs_io_for(cs_subject_t const *s, int op, fio_arg_t *q) { return io_ask(s, op, q); }

int cs_io(int op, fio_arg_t *q)
{
    static bool other;                          /* the open one is Discrete's */
    if(op == FIO_COUNT_) return cs_count();
    int const ours = cs_facts_first() + cs_facts_n();
    if(op == FIO_TITLE_) { if(q->i >= cs_facts_first() && q->i < ours) return 0; io_put(q->t, q->size, cs_name(q->i, NULL)); return 1; }
    if(op == FIO_SHOW_) return cs_open_any(q->i);
    LATE(cs);
    if(op == FIO_OPEN_) {
        if(q->k == FIO_HERE ? !on_show || !T || !T->nf : q->i >= cs_count()) return 0;
        other = q->k == FIO_HERE ? sub != NULL : q->i >= ours;
        if(other) q->i -= ours;
        int const n = other ? dm_io(op, q) : cs_io_for(NULL, op, q);
        return n ? n + (other ? ours : 0) : 0;
    }
    return !io ? 0 : other ? dm_io(op, q) : cs_io_for(NULL, op, q);
}
