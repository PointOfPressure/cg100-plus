/* V210FORMLOOK: Solve a Question's types in the forms' own look (formview.h): what the look asks of this engine. A type has it when x_look.c (Further
   Maths: x_flook.c) has its rows; the others are drawn by draw_setup_with and draw_result as before.
   line is form->nf on Execute (FV_EXEC there) and FV_MORE_ROW on the row More: no field then */
static fv_form_t vf;                    /* vf.look NULL: the form on the screen has none */
static fv_form_t const *view(void) { return which == X_SOLVE && vf.look && form && vf.nf == form->nf && vf.v == fv ? &vf : NULL; }

static int v_at(void) { return line == form->nf ? FV_EXEC : line; }
static void v_go(int at) { line = at == FV_EXEC ? form->nf : at; }

static int v_options(int i) { return form->f[i].kind == F_CHOICE ? choice_count(&form->f[i]) : 0; }
static void v_option(int i, int k, char *t, int size) { choice_text(&form->f[i], k, t, size); }
static int v_picked(int i) { return ch[X_SOLVE][i]; }
static int v_usual(int i) { return board()->sf3 && solve_t >= XS_BTEST && form->f[i].name && !strcmp(form->f[i].name, "Accuracy:"); }
static char const *v_unit(int i) { return unit_of(&form->f[i]); }
static char const *v_given(int i) { return default_shown(&form->f[i]); }
static bool v_idle(int i) { return form->f[i].kind == F_HEAD || idle_row(i); }
static bool v_carried(int i) { return fv[i] && fv[i] == carried[i]; }
static void v_page(bool result) { xblank(); tabs(result); }

/* a solve that shows nothing: which rows get an answer */
static struct { uint32_t found; char letter; int want; expr_t *got; } q_got = { .want = -1 };
static bool q_letter(expr_t const *e, char l)       /* (not a unit's: "0.327g m/s²", "4M kg") */
{
    int i = e && e->n > 4 && e->it[0].kind == IT_CHAR && e->it[0].code == '(' && e->it[3].kind == IT_CHAR && e->it[3].code == ' ' ? 4 : 0;       /* (b) */
    for(; e && i < e->n; i++) {
        item_t const *t = &e->it[i];
        if(t->kind == IT_CHAR && t->code == ' ') return false;
        if(t->kind == IT_CHAR ? t->code == l || t->code == l + 32 : q_letter(t->a, l) || q_letter(t->b, l) || q_letter(t->c, l) || q_letter(t->d, l)) return true;
    }
    return false;
}
static expr_t *v_text(char const *t)
{
    expr_t *e = m2_new(NULL, 0, false);
    if(e) m2_insert_string(&(cursor_t){ e, 0 }, t);
    return e;
}
static void q_answer(char const *lab, expr_t const *e)
{
    fio_answer_t *a = calloc(1, sizeof *a);
    if(!a) return;
    char const *text = lab;
    expr_t const *whole = e;
    bool letter = false;
    if(!e && lab) {                         /* "(a) R=42.4 N": a line of text */
        size_t const n = strcspn(lab, "=");
        if(!lab[n]) { free(a); return; }
        for(char const *p = lab + n; q_got.letter && *p && *p != ' '; p++) letter |= (*p | 32) == (q_got.letter | 32);
        snprintf(a->name, sizeof a->name, "%s", lab);
        a->name[n < sizeof a->name ? n : sizeof a->name - 1] = 0;
        lab = a->name;
    }
    else if(e && (!lab || !lab[0])) { fio_row(a, e, NULL, false); lab = a->name; e = a->e; }
    int const i = lab && lab[0] ? fv_field_of(vf.look, lab) : -1;
    if(i >= 0 && i == q_got.want && !q_got.got) q_got.got = whole ? m2_copy(whole, NULL, 0) : v_text(text);
    if(i >= 0 && i < 32 && !letter && !(q_got.letter && q_letter(e, q_got.letter))) q_got.found |= 1u << i;
    free(a);
}
static void q_value(char const *lab, cx v)
{
    expr_t *e = q_got.letter ? show(v) : NULL;
    q_answer(lab, e);
    m2_free(e);
}
static void q_shown(char const *lab, expr_t *e) { q_answer(lab, e); m2_free(e); }
static void q_line(expr_t *e, bool blue) { (void)blue; m2_free(e); }

/* the letter an empty row is taken as (FV_LETTER): answers with it in them are not shown; 0: none is */
static char v_letter(char const *const *put)
{
    for(int k = 0; k < vf.look->n; k++) {
        fv_row_t const *r = &vf.look->row[k];
        if((r->flags & FV_LETTER) && r->field < form->nf && !fv[r->field] && (put ? put[r->field] : fv_put(r->field))) return r->put[0];
    }
    return 0;
}
static int v_solve(char const *const *put, uint32_t *found, char *why, int size, int *field)
{
    static xs_sink_t const sink = { q_value, q_shown, q_line };
    char (*t)[200] = calloc(MAXF, sizeof *t);
    *found = 0;
    *field = -1;
    why[0] = 0;
    if(!t) return FV_MISSING;
    int const ang = ev_angle, acc = xs_acc;
    int r = FV_MISSING;
    for(int i = 0; i < form->nf; i++) {
        field_t const *f = &form->f[i];
        double v;
        if(f->kind == F_HEAD || f->kind == F_GIVEN) continue;
        if(f->kind == F_CHOICE) { snprintf(t[i], sizeof t[i], "%d", ch[X_SOLVE][i]); if(!strcmp(f->name, "Accuracy:")) xs_acc = ch[X_SOLVE][i]; continue; }
        if(put[i]) snprintf(t[i], sizeof t[i], "%s", put[i]);
        else if(fv[i]) {
            m2_to_ascii(fv[i], t[i], sizeof t[i]);
            if(numeric_form() && f->kind != F_EXPR && f->kind != F_EQ && f->kind != F_TEXPR && (ev_letters(t[i]) & 0x3ffffff) && lt_value(t[i], &v) == LT_OK) snprintf(t[i], sizeof t[i], f->kind == F_WHOLE ? "%.15g" : "(%.15g)", v);
        }
        else if(default_ascii(f)) snprintf(t[i], sizeof t[i], "%s", default_ascii(f));
        else if(!f->optional) { *field = i; free(t); xs_acc = acc; return FV_MISSING; }
    }
    void *was = xs_carry_aside();
    char const *title = NULL, *w = NULL;
    q_got.found = 0;
    q_got.letter = v_letter(put);
    if(xs_radians(solve_t)) ev_angle = ANGLE_RAD;
    if(xs_solve(solve_t, (char const (*)[200])t, ch[X_SOLVE], &sink, &title, &w, field)) { r = q_got.letter && !q_got.found ? FV_MISSING : FV_OK; *found = q_got.found; }
    else {
        r = !title || strcmp(title, "Missing Value") ? FV_WRONG : FV_MISSING;
        snprintf(why, (size_t)size, "%s", TR(w ? w : title ? title : ""));
        for(char *p = why; *p; p++) if(*p == '\n') *p = ' ';
    }
    ev_angle = ang;
    xs_acc = acc;
    xs_carry_back(was);
    free(t);
    cas_reset();
    cas_error = 0;
    return r;
}

/* the English of name, what row r (or the text over it, that) is called on the screen: one word can stand for two of ours in another
   language, and the look has the English one. NULL: not known */
static char const *name_en(row_t const *r, char const *name)
{
    if(!lang_cur || !r->en[0]) return NULL;
    char const *w = r->lab[0] ? TR(r->en) : lang_words(r->en);
    if(row_letter(r) && r->en[0] != '(') name += 4;       /* (the letter came after) */
    size_t n = strlen(w), m = strlen(name);
    while(n && w[n - 1] == ' ') n--;
    while(m && name[m - 1] == ' ') m--;
    return n && n == m && !memcmp(w, name, n) ? r->en : NULL;
}
/* an answer that doesn't need the mass that wasn't given is worked out with letters, a=0.32679g: in numbers too, as the last line and the answer */
static void view_numbers(void)
{
    char const letter = v_letter(NULL);
    char const *put[MAXF] = { NULL };
    if(!letter) return;
    for(int i = 0; i < form->nf; i++) put[i] = fv[i] ? NULL : fv_put(i);
    for(int k = 0; k < vf.look->n; k++) if((vf.look->row[k].flags & FV_LETTER)) put[vf.look->row[k].field] = "1";
    for(int k = 0; k < nrows; k++) {
        row_t *r = &rows[k];
        fio_answer_t a = { 0 };
        uint32_t f;
        char w[8];
        int fi;
        if(!r->x || r->lab[0] || q_letter(r->x, letter) || !q_letter(r->x, 'G')) continue;
        fio_row(&a, r->x, NULL, false);
        char const *en = name_en(r, a.name);
        if((q_got.want = fv_field_of(vf.look, en ? en : a.name)) < 0) continue;
        v_solve(put, &f, w, sizeof w, &fi);
        q_got.want = -1;
        if(!q_got.got) continue;
        m2_free(r->x); m2_free(r->d);
        r->x = q_got.got;
        r->d = NULL;
        q_got.got = NULL;
        expr_t *l = m2_copy(r->x, NULL, 0);
        if(!l) continue;
        if(row_letter(r)) m2_delete_range(l, 0, 4);
        sv_line(l, false);
    }
}
/* the answers of the result, one row after the other; a line of text has no name */
static bool is_maths(expr_t const *e) { for(int i = 0; e && i < e->n; i++) if(e->it[i].kind != IT_CHAR) return true; return false; }
static bool v_answer(int i, fio_answer_t *o)
{
    char const letter = v_letter(NULL);
    for(int k = 0; k < head_rows(); k++) {
        row_t const *r = &rows[k];
        /* a long one has its "(b) s=" on a line of its own */
        size_t const n = strlen(r->lab);
        char const *over = !r->x && n && r->lab[n - 1] == '=' && k + 1 < head_rows() && r[1].x && !r[1].lab[0] ? r->lab : NULL;
        if(over) { k++; r++; }
        if(!r->x && !r->lab[0]) continue;
        if(letter && q_letter(r->x, letter)) continue;
        if(i--) continue;
        memset(o, 0, sizeof *o);
        if(!r->x) snprintf(o->text, sizeof o->text, "%s", r->lab);
        else if((r->blue || r->wrap) && !over && !is_maths(r->x)) m2_to_linear(r->x, o->text, sizeof o->text);
        else {
            snprintf(o->name, sizeof o->name, "%s", over ? over : r->lab);
            snprintf(o->unit, sizeof o->unit, "%s", r->unit ? r->unit : "");
            fio_row(o, r->x, r->d, o->name[0] != 0);
            o->en = name_en(over ? r - 1 : r, o->name);
        }
        return true;
    }
    return false;
}
static void v_work(void) { show_work(); }
static void v_offer(void) { clip_offer_rows(nrows, 0, res_clip_row); }

/* type t's look, as its board has the form; NULL: it has none */
static fv_look_t const *look_of(int t, bool own)
{
    if(XS_FURTHER(t)) return PART_THERE(flook) ? xl_flook(t) : NULL;          /* (a pack of its own: the Formula Solver draws with it too, without all of furth) */
    if(!LOOK_TYPE(t)) return NULL;
    return xl_look(t, own ? 0 : board_gcse() ? 2 : 1);
}
bool xq_what(int t, char const *name, char const *say, void (*behind)(void))
{
    LATE(solve);
    if(!PART_THERE(fview)) return false;
    fv_look_t const only = { .what = say }, *k = NULL;
    if(t >= 0 && (!XS_FURTHER(t) || PART_READY(furth, NULL))) {
        int const was = subject_use(xs_subject(t));
        k = look_of(t, sform(t) == &sforms[t]);
        subject_use(was);
    }
    return fv_what(name, k ? k : &only, behind);
}

/* the form that is opened: its look, if it has one */
static void view_open(void)
{
    vf.look = NULL;
    if(which != X_SOLVE || !os_extras || !PART_THERE(fview)) return;
    fv_look_t const *k = look_of(solve_t, form == &sforms[solve_t]);
    if(!k) return;
    vf = (fv_form_t){ .look = k, .title = form->title, .nf = form->nf, .v = fv, .options = v_options, .option = v_option, .picked = v_picked, .usual = v_usual,
        .unit = v_unit, .given = v_given, .idle = v_idle, .carried = v_carried, .solve = v_solve, .page = v_page, .answer = v_answer, .work = v_work };
    fv_open(&vf);
}
/* the accuracy that was picked, in words */
static void view_acc(void)
{
    static char t[24];
    vf.acc = NULL;
    for(int i = 0; i < form->nf; i++) if(form->f[i].kind == F_CHOICE && !strcmp(form->f[i].name, "Accuracy:") && ch[X_SOLVE][i]) { choice_text(&form->f[i], ch[X_SOLVE][i], t, sizeof t); vf.acc = t; }
}
