/* V210FORMLOOK: Solve a Question's types in the forms' own look (formview.h): what the look asks of this engine. A type has it when x_look.c (Further
   Maths: x_flook.c) has its rows; the others get one made from their own table (auto_look).
   line is form->nf on Execute (FV_EXEC there) and FV_MORE_ROW on the row More: no field then */
static void auto_look(void);
static bool automatic;                  /* vf.look is the one made from the form's own table */
static fv_form_t const *view(void)
{
    if(!vf.look || !form || vf.v != fv) return NULL;
    if(automatic) auto_look();          /* (a choice names other rows, or takes some away) */
    return vf.nf == form->nf && (automatic || which == X_SOLVE) ? &vf : NULL;
}

/* a table: rows of the form with the same labels under several headings (a point's x, y, z) */
static struct { uint8_t first[8], rows, cols; } tab_;
static int tab_col;
static bool in_table(int i, int *r, int *c)
{
    for(int k = 0; k < tab_.rows; k++) if(i >= tab_.first[k] && i < tab_.first[k] + tab_.cols) { if(r) *r = k; if(c) *c = i - tab_.first[k]; return true; }
    return false;
}
static int v_at(void)
{
    int r;
    if(line < form->nf && in_table(line, &r, &tab_col)) return FV_TAB + r;
    return line == form->nf ? FV_EXEC : line;
}
static void v_go(int at) { line = at == FV_EXEC ? form->nf : at >= FV_TAB && at < FV_MORE_ROW ? tab_.first[at - FV_TAB] + tab_col : at; }
/* LEFT, RIGHT; and EXE, d = 2: on to the next one, false: that was the table's last */
static bool tab_step(int d)
{
    int r, c;
    if(line >= form->nf || !in_table(line, &r, &c)) return false;
    c += d == 2 ? 1 : d;
    if(d == 2 && c == tab_.cols && r + 1 < tab_.rows) r++, c = 0;
    if(c < 0 || c >= tab_.cols) { if(d == 2) tab_col = 0; return false; }
    line = tab_.first[r] + (tab_col = c);
    return true;
}

static int v_options(int i) { return form->f[i].kind == F_CHOICE ? choice_count(&form->f[i]) : 0; }
static void v_option(int i, int k, char *t, int size) { choice_text(&form->f[i], k, t, size); }
static int v_picked(int i) { return ch[which][i]; }
static int v_usual(int i) { return which == X_SOLVE && board()->sf3 && solve_t >= XS_BTEST && form->f[i].name && !strcmp(form->f[i].name, "Accuracy:"); }
static char const *v_unit(int i) { return unit_of(&form->f[i]); }
static char given_shown[80];
static char const *v_given(int i)
{
    if(form->f[i].kind == F_GIVEN) { given_shown[0] = 0; if(given) m2_to_shown(given, given_shown, sizeof given_shown); return given_shown; }
    return default_shown(&form->f[i]);
}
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
    for(int k = 0; vf.look && k < vf.look->n; k++) {      /* (Discrete's own has none) */
        fv_row_t const *r = &vf.look->row[k];
        if((r->flags & FV_LETTER) && r->field < form->nf && !fv[r->field] && (put ? put[r->field] : fv_put(r->field))) return r->put[0];
    }
    return 0;
}
static char const *letter_in_curve(char const (*a)[200], char const *w, int *row);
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
            own_name(f, t[i]);
            if(numeric_form() && f->kind != F_EXPR && f->kind != F_EQ && f->kind != F_TEXPR && (ev_letters(t[i]) & 0x3ffffff) && lt_value(t[i], &v) == LT_OK) snprintf(t[i], sizeof t[i], f->kind == F_WHOLE ? "%.15g" : "(%.15g)", v);
        }
        else if(default_ascii(f)) snprintf(t[i], sizeof t[i], "%s", default_ascii(f));
        else if(!f->optional) { *field = i; free(t); xs_acc = acc; return FV_MISSING; }
    }
    if(which != X_SOLVE) { free(t); xs_acc = acc; return FV_OK; }      /* a tool takes nothing by itself and finds no row: solved once, when it is asked to */
    void *was = xs_carry_aside();
    char const *title = NULL, *w = NULL;
    q_got.found = 0;
    q_got.letter = v_letter(put);
    if(xs_radians(solve_t)) ev_angle = ANGLE_RAD;
    if(xs_solve(solve_t, (char const (*)[200])t, ch[X_SOLVE], &sink, &title, &w, field)) { r = q_got.letter && !q_got.found ? FV_MISSING : FV_OK; *found = q_got.found; }
    else {
        r = !title || strcmp(title, "Missing Value") ? FV_WRONG : FV_MISSING;
        char const *const l = letter_in_curve((char const (*)[200])t, w, field);
        snprintf(why, (size_t)size, "%s", TR(l ? l : w ? w : title ? title : ""));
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
static void v_say(fio_answer_t *o, bool first);
static bool v_answer(int i, fio_answer_t *o)
{
    char const letter = v_letter(NULL);
    bool seen = false;
    for(int k = 0; k < answer_rows(); k++) {
        row_t const *r = &rows[k];
        /* a long one has its "(b) s=" on a line of its own */
        size_t const n = strlen(r->lab);
        char const *over = !r->x && n && (r->lab[n - 1] == '=' || (!fv_engine_rows() && n > 1 && !strcmp(r->lab + n - 2, "\xe6\xb1"))) && k + 1 < answer_rows() && r[1].x && !r[1].lab[0] ? r->lab : NULL;
        if(over) { k++; r++; }
        if(!r->x && !r->lab[0]) continue;
        if(letter && q_letter(r->x, letter)) continue;
        if(i--) { seen = true; continue; }
        memset(o, 0, sizeof *o);
        if(!r->x) snprintf(o->text, sizeof o->text, "%s", r->lab);
        else if((r->blue || r->wrap) && !over && !is_maths(r->x)) m2_to_linear(r->x, o->text, sizeof o->text);
        else {
            snprintf(o->name, sizeof o->name, "%s", over ? over : r->lab);
            snprintf(o->unit, sizeof o->unit, "%s", r->unit ? r->unit : "");
            fio_row(o, r->x, r->d, o->name[0] != 0);
            if(!over && !r->lab[0]) o->whole = r->x;
            o->en = name_en(over ? r - 1 : r, o->name);
        }
        v_say(o, !seen);
        return true;
    }
    return false;
}
/* "y" alone says little when a curve and one of its values are both called that: "y when x=3"; the first nameless answer: what the form finds */
static void v_say(fio_answer_t *o, bool first)
{
    static struct { uint16_t t; char const *name; } const finds[] = { { XS_PARTS, "Integral" }, { XS_SUBST, "Integral" }, { XS_PFRAC, "Partial fractions" }, { XS_PERR, "Percentage error" } };
    if(which != X_SOLVE || fv_engine_rows()) return;
    if(!strcmp(o->text, "Proved (below)")) snprintf(o->text, sizeof o->text, "%s", TR("Proved: every line to write is in the Working"));
    if(!strcmp(o->text, "Shown (below)")) snprintf(o->text, sizeof o->text, "%s", TR("Shown: every line to write is in the Working"));
    char *const see = strstr(o->text, "see below");
    if(see && !o->e) snprintf(see, sizeof o->text - (size_t)(see - o->text), "%s", TR("see the Working"));
    for(unsigned k = 0; first && !o->name[0] && k < sizeof finds / sizeof *finds; k++) if(finds[k].t == solve_t && (o->e || strchr(o->text, '%'))) {
        snprintf(o->name, sizeof o->name, "%s", TR(finds[k].name));
        if(o->text[0] == '(' && o->text[1] && o->text[2] == ')' && !o->e) memmove(o->text, o->text + 4, strlen(o->text + 3));
    }
    if(solve_t == XS_FZ && !strcmp(o->name + (o->name[0] == '(' ? 4 : 0), "z=")) {       /* the same number three ways */
        char const *w = strstr(o->text, "cos") ? "Polar form" : strstr(o->text, "e^") ? "Exponential form" : "Cartesian form";
        snprintf(o->name, sizeof o->name, "%s", TR(w));
        o->en = NULL;
        return;
    }
    char const *n = o->name[0] == '(' && o->name[1] && o->name[2] == ')' ? o->name + 4 : o->name;
    bool const y = !strcmp(n, "y="), x = !strcmp(n, "x=");
    if(!y && !x) return;
    if(o->e && (solve_t == XS_FDE || solve_t == XS_FSYS || solve_t == XS_FOSC) && (q_letter(o->e, 'X') || q_letter(o->e, 'T'))) {     /* with its constants, and without */
        snprintf(o->name, sizeof o->name, TR(q_letter(o->e, 'A') || q_letter(o->e, 'B') || q_letter(o->e, 'C') ? "General %s" : "Particular %s"), x ? "x" : "y");
        o->en = NULL;
        return;
    }
    if(o->e && (q_letter(o->e, 'X') || q_letter(o->e, 'Y') || q_letter(o->e, 'T'))) return;
    for(int i = 0; i < form->nf; i++) {
        static char const *const at[2][3] = { { "At x=", "Find y at x=", "Find y when x=" }, { "At y=", "Find x for y=", "Find x when y=" } };
        bool const at_t = !strcmp(form->f[i].name, "Values at t=");
        char t[60];
        field_t const *f = &form->f[i];
        if(!fv[i] || (f->kind != F_NUM && f->kind != F_EXPR)) continue;
        bool is = at_t;
        for(int k = 0; k < 3; k++) is |= !strcmp(f->name, at[x][k]);
        if(!is) continue;
        m2_to_shown(fv[i], t, sizeof t);
        if(strlen(t) > 12) continue;
        snprintf(o->name, sizeof o->name, TR(at_t ? x ? "x when t=%s" : "y when t=%s" : x ? "x when y=%s" : "y when x=%s"), t);
        o->en = NULL;
    }
}
static void v_work(void) { show_work(); }
/* what else can be done with the answer: drawn, solved, put in Calculate's line */
static char const *v_then(bool go)
{
    if((which == X_INVERSE || which == X_COMPOSE) && draw_x) { if(go) make_draw(); return "Draw"; }
    if(is_formed() && f_ok) { if(go) want_solve = true; return "Solve It"; }
    if(!calcx() || !paste_x) return NULL;
    if(go) pasted = m2_copy(fv_decimals() && paste_d ? paste_d : paste_x, NULL, 0);
    return THEN_PASTE;
}
static void v_offer(void) { clip_offer_rows(nrows, 0, res_clip_row); }

/* type t's look, as its board has the form; NULL: it has none */
static fv_look_t const *look_of(int t, bool own)
{
    if(LOOK_FTYPE(t)) return PART_THERE(flook) ? xl_flook(t) : NULL;          /* (a pack of its own: the Formula Solver draws with it too, without all of furth) */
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

/* V210FORMALL: a form without a look written for it: one made from its own table. Its words are the row's label, or lk_words.c's where that is a letter
   only; the sentence is its Input Description, what an empty one means is what it said in brackets: "(empty: smooth)".
   base: the rows another board's form has from AQA's have AQA's look, and only its extra ones are made here, under More */
static struct { fv_look_t look; fv_row_t row[MAXF]; char pool[2600]; int at; uint32_t key; fv_look_t const *base; fv_grid_t grid; } au;
static char const *au_text(char const *s, int n)
{
    if(au.at + n + 1 > (int)sizeof au.pool) return "";
    char *t = au.pool + au.at;
    memcpy(t, s, (size_t)n);
    t[n] = 0;
    au.at += n + 1;
    return t;
}
static bool au_bare(char const *s)          /* a letter, not a word */
{
    int run = 0;
    for(; *s; s++) if((*s | 32) >= 'a' && (*s | 32) <= 'z') { if(++run == 3) return false; } else run = 0;
    return true;
}
static int au_label(char const *lab) { int n = (int)strlen(lab); while(n && strchr("=: ", lab[n - 1])) n--; return n; }
/* "(empty: smooth)": smooth. taken: it is something that was assumed, not only nothing there */
static char const *au_none(field_t const *f, int i, char const *name, char const **taken)
{
    char const *g = which == X_SOLVE ? xs_field_tag(solve_t, i, ch[which]) : NULL;
    if(!g) g = f->tag;
    if(which == X_AREA && ch[X_AREA][3] == 1 && (i == 1 || i == 2)) return "where they meet";
    if(f->def == D_ALLX) return "all real x";
    if(!g || g[0] != '(' || !f->optional) return NULL;
    if(!strcmp(g, "(none)")) return "none";
    if(!strcmp(g, "(0 if none)")) return "none";
    if(strncmp(g, "(empty: ", 8)) return NULL;
    static char const *const assumed[] = { "smooth", "uniform", "half-way", "at B", "in a line" };
    bool is = !strcmp(g + 8, "0)") && !strncmp(f->name, "Start ", 6) && (strstr(f->name, "speed") || strstr(f->name, "height"));
    for(unsigned k = 0; k < sizeof assumed / sizeof *assumed; k++) is |= !strncmp(g + 8, assumed[k], strlen(assumed[k])) && g[8 + strlen(assumed[k])] == ')';
    char const *t = TR(g), *in = strstr(t, ": ");
    in = in ? in + 2 : t + 1;
    int const n = (int)strcspn(in, ")");
    if(!strcmp(g, "(empty: found)") || !strcmp(g, "(empty: to find)")) return NULL;      /* (from what, only the solving knows) */
    char const *o = au_text(in, n);
    if(is) {
        char b[120];
        snprintf(b, sizeof b, TR("!%s: not given, so %s"), TR(name), o);
        *taken = au_text(b + 1, (int)strlen(b + 1));
    }
    return o;
}
static char const *au_says(field_t const *f, char const *lab, int n)
{
    if(!f->desc) return NULL;
    char b[200], *s = b;
    snprintf(b, sizeof b, "%s", TR(f->desc));
    for(char *p = b; *p; p++) if(*p == '\n' || *p == '|') *p = ' ';
    char *c = strstr(b, ": ");
    if(c && c - b < 34 && !strncmp(f->desc, lab, (size_t)n)) s = c + 2;
    if(*s >= 'a' && *s <= 'z' && ((s[1] >= 'a' && s[1] <= 'z') || (*s == 'a' && s[1] == ' ' && s[2] >= 'a'))) *s -= 32;
    return au_text(s, (int)strlen(s));
}
/* the headings with rows of the same labels under them */
static void au_table(void)
{
    memset(&tab_, 0, sizeof tab_);
    if(fv_engine_rows()) return;
    for(int i = 0; i < form->nf; i++) {
        if(form->f[i].kind != F_HEAD) continue;
        int n = 0;
        while(i + 1 + n < form->nf && n < 4 && (form->f[i + 1 + n].kind == F_NUM || form->f[i + 1 + n].kind == F_EXPR) && strcmp(form->f[i + 1 + n].name, "Length=")) n++;
        if(!tab_.rows) {
            static char const *const starts[] = { "x=", "x (i)=", "i=", "Time=" };
            bool is = false;
            for(unsigned k = 0; k < sizeof starts / sizeof *starts; k++) is |= !strcmp(fname(&form->f[i + 1]), starts[k]);
            if(!is || n < 2) continue;
            tab_.cols = (uint8_t)n;
        }
        else {
            int same = 0;
            while(same < n && same < tab_.cols && !strcmp(fname(&form->f[i + 1 + same]), fname(&form->f[tab_.first[0] + same]))) same++;
            if(same < 2) continue;
            tab_.cols = (uint8_t)same;
        }
        if(tab_.rows == 8) break;
        tab_.first[tab_.rows++] = (uint8_t)(i + 1);
    }
    if(tab_.rows == 1 && tab_.first[0] > 1) tab_.rows = 0;        /* (a starting point under the equation: two rows) */
}
static int tb_rows(void) { return tab_.rows; }
static int tb_cols(void) { return tab_.cols; }
static char tb_text[2][40];
static char const *tb_label(int k, char const *s) { s = TR(s); snprintf(tb_text[k], sizeof tb_text[k], "%s", s); tb_text[k][au_label(tb_text[k])] = 0; return tb_text[k]; }
static char const *tb_head(int c) { return tb_label(0, fname(&form->f[tab_.first[0] + c])); }
static char const *tb_name(int r)
{
    char *t = (char *)tb_label(1, form->f[tab_.first[r] - 1].name), *in = strchr(t, '('), *c = in ? strchr(in, ',') : NULL;
    if(in && (c || strstr(in, ": "))) { if(c) c[0] = ')', c[1] = 0; else { if(in > t && in[-1] == ' ') in--; *in = 0; } }        /* "Point C (empty: none)", "F (N, empty: none)" */
    return t;
}
static void tb_cell(int r, int c, char *t, int size)
{
    expr_t const *e = fv[tab_.first[r] + c];
    t[0] = 0;
    if(e) m2_to_shown(e, t, size);
}
static bool tb_filled(void) { for(int r = 0; r < tab_.rows; r++) for(int c = 0; c < tab_.cols; c++) if(fv[tab_.first[r] + c]) return true; return false; }
static uint32_t tb_key(void)
{
    uint32_t h = 7;
    for(int r = 0; r < tab_.rows; r++) for(int c = 0; c < tab_.cols; c++) h = fv_hash(h, fv[tab_.first[r] + c]);
    return h;
}

static void auto_look(void)
{
    uint32_t key = (uint32_t)form->nf << 24 ^ (uint32_t)(uintptr_t)form->f ^ lang_cur ^ (uint32_t)which << 16;
    for(int i = 0; i < form->nf; i++) key = (key ^ ch[which][i]) * 16777619u;
    if(which == X_SOLVE && solve_t == XS_DE && fx[X_SOLVE][1]) key ^= 5;
    if(au.look.row && key == au.key) return;
    au.key = key;
    au.at = 0;
    au.look = au.base ? *au.base : (fv_look_t){ 0 };
    au.look.row = au.row;
    int n = 0, own = 0;
    if(au.base) {
        for(int i = 0; i < au.base->n && n < MAXF; i++) if(au.base->row[i].field < more_at) au.row[n++] = au.base->row[i];
        own = more_at;
        memset(&tab_, 0, sizeof tab_);
    }
    else { au.look.speaks = true; au.look.found = which == X_SOLVE ? look_of(solve_t, true) : NULL;
        if(which == X_SOLVE) au.look.draw = solve_t == XS_BDIST ? lkd_bdist : solve_t == XS_VENN ? lkd_regions : NULL; au_table(); }
    for(int i = own; i < form->nf && n < MAXF; i++) {
        field_t const *f = &form->f[i];
        if(f->kind == F_HEAD || in_table(i, NULL, NULL)) { if(tab_.rows && i == tab_.first[0]) au.grid.after = n; continue; }
        fv_row_t *r = &au.row[n++];
        memset(r, 0, sizeof *r);
        r->field = (uint8_t)i;
        r->sym = "";
        if(f->kind == F_CHOICE && !strcmp(f->name, "Accuracy:")) { *r = (fv_row_t)ROW_ACC((uint8_t)i); continue; }
        char lab[48];
        snprintf(lab, sizeof lab, "%s", fname(f));
        int const len = au_label(lab);
        int nth = 0;
        for(int j = 0; j < i; j++) nth += !strcmp(form->f[j].name, f->name);
        if(!lk_words(form->title, lab, nth, &r->name, &r->sym)) {
            char const *t = TR(lab);
            char b[60];
            if(which == X_DE1F) {               /* (Form a DE's letters in First Order's names: Starts at T) */
                int const k = i == 0 ? 0 : i - 1;
                char const *was = TR(!k ? "Equation, dy/dx=" : "Starts at x"), *at = !k ? strstr(was, "dy/dx") : strrchr(was, 'x');
                if(at) { snprintf(b, sizeof b, "%s", was); snprintf(b + (at - was), sizeof b - (size_t)(at - was), "%s%s", f_lab[k], at + (k ? 1 : 6)); t = b; if(k) b[strlen(b) - 1] = 0; }
            }
            r->name = au_text(t, t == b && i == 0 ? (int)strlen(t) : au_label(t));
#ifdef M2_HOST
            if(strcmp(r->name, "To") && getenv("SIM_TEXTLOG") && au_bare(r->name)) fprintf(stderr, "BARE\t%s\t%s\n", form->title, lab);
#endif
        }
        r->says = au_says(f, lab, len);
        r->none = au_none(f, i, r->name, &r->taken);
        r->flags = (uint8_t)((r->says ? 0 : FV_PLAIN) | (more_at >= 0 && i >= more_at ? FV_MORE : 0) | (f->kind == F_GIVEN ? FV_SHOWN : 0) | (f->optional ? FV_SOFT : 0));
    }
    au.look.n = (uint8_t)n;
    au.look.what = which == X_SOLVE ? xq_type_says(solve_t) : NULL;
    vf.nf = form->nf;
    vf.grid = tab_.rows ? &au.grid : NULL;
}
/* what is missing, and nothing more: these forms say what is wrong when they are run */
static int tab_missing;
static int v_quiet(char const *const *put, uint32_t *found, char *why, int size, int *field)
{
    *found = 0;
    *field = tab_missing = -1;
    why[0] = 0;
    for(int i = 0; i < form->nf; i++) {
        field_t const *f = &form->f[i];
        if(f->kind == F_HEAD || f->kind == F_GIVEN || f->kind == F_CHOICE || fv[i] || put[i] || f->optional || default_ascii(f) || idle_row(i)) continue;
        if(which == X_AREA && ch[X_AREA][3] == 1 && (i == 1 || i == 2)) continue;
        int r, c;
        if(!in_table(i, &r, &c)) { *field = i; return FV_MISSING; }
        tab_missing = i;
        snprintf(why, (size_t)size, "%s %s, ", TR("Still needed:"), tb_name(r));
        snprintf(why + strlen(why), (size_t)size - strlen(why), "%s", tb_head(c));
        return FV_MISSING;
    }
    return FV_OK;
}

#ifdef M2_HOST
/* SIM_ROWS: the rows as the engine names them, for the suites that look for those names */
static void v_was(bool words)
{
    for(int i = 0, y = VALUE_Y; i < form->nf; i++) {
        field_t const *f = &form->f[i];
        if(words) {
            char b[240];
            snprintf(b, sizeof b, "%s", f->desc ? TR(f->desc) : "");
            for(char *p = strtok(b, "\n"); p; p = strtok(NULL, "\n"), y += 18) fv_was(40, y, p);
            continue;
        }
        if(idle_row(i)) continue;
        fv_was(18, y, f->kind == F_HEAD && !(which == X_SOLVE && solve_t == XS_VECT) ? f->name : fname(f));
        char t[120] = "";
        char const *g = which == X_SOLVE ? xs_field_tag(solve_t, i, ch[X_SOLVE]) : NULL;
        if(f->kind == F_CHOICE) choice_text(f, ch[which][i], t, 40);
        else if(f->kind == F_HEAD || f->kind == F_GIVEN) ;
        else if(fv[i]) m2_to_linear(fv[i], t, sizeof t);
        else snprintf(t, sizeof t, "%s", default_shown(f) ? default_shown(f) : g ? g : solve_ph(f) ? solve_tag(f, 100) : f->def == D_ALLX ? "(empty: all real x)" :
            which == X_AREA && ch[X_AREA][3] == 1 && (i == 1 || i == 2) ? "(empty: where they meet)" : f->optional ? "" : "?");
        if(t[0]) fv_was(100, y, t);
        if(unit_of(f)[0]) fv_was(340, y, unit_of(f));
        y += 24;
    }
}
#endif
/* the form that is opened: its look */
static void view_open(void)
{
    vf.look = NULL;
    automatic = false;
    if(which == X_DTABLE) return;
    fv_look_t const *k = which == X_SOLVE ? look_of(solve_t, form == &sforms[solve_t]) : NULL;
    au.base = NULL;
    if(!k) {
        if(which == X_SOLVE && more_at >= 0 && (au.base = look_of(solve_t, true)) && au.base->draw && au.base->map) au.base = NULL;
        automatic = true;
        au.look.row = NULL;
        au.grid = (fv_grid_t){ tb_rows, tb_cols, tb_head, tb_name, tb_cell, &tab_col, tb_filled };
        k = &au.look;
        tab_col = 0;
    }
    vf = (fv_form_t){ .look = k, .title = form->title, .nf = form->nf, .v = fv, .options = v_options, .option = v_option, .picked = v_picked, .usual = v_usual,
        .note = which == X_SOLVE && notes_lead(true, xq_solve_name(solve_t), &(note_hit_t){ 0 }),
        .unit = v_unit, .given = v_given, .idle = v_idle, .carried = v_carried, .solve = v_solve, .page = v_page, .answer = v_answer, .work = v_work, .then = v_then };
#ifdef M2_HOST
    vf.was = v_was;
#endif
    if(automatic) {
        if(!au.base) vf.solve = v_quiet;
        vf.key = tb_key;
        auto_look();
    }
    vf.kept = which != X_SOLVE;
    vf.digits = which == X_NEWTON || which == X_FIXED || (which == X_SOLVE && ((solve_t >= XS_NITR && solve_t <= XS_NERR) || solve_t == XS_FSIMP || solve_t == XS_FEUL || solve_t == XS_ROOT));     /* (it says itself how many are right) */
    fv_open(&vf);
}

/* Discrete (Table): its table is its own (table_key), and drawn as the others' are */
static int dv_rows(void) { return t_lines(); }
static int dv_cols(void) { return 2; }
static char const *dv_head(int c) { return c ? "P(X=x)" : "x"; }
static void dv_cell(int r, int c, char *t, int size) { t[0] = 0; if(tcell[r][c]) m2_to_shown(tcell[r][c], t, size); }
static bool dv_filled(void) { return tcell[0][0] || tcell[0][1]; }
static uint32_t dv_key(void) { uint32_t h = 7; for(int i = 0; i < TMAX; i++) h = fv_hash(fv_hash(h, tcell[i][0]), tcell[i][1]); return h; }
static int dv_at(void) { int const nt = t_lines(); return line < nt ? FV_TAB + line : t_field(line) >= 0 ? t_field(line) : FV_EXEC; }
static void dt_view(expr_t const *edit, cursor_t const *cur)
{
#define t dtf
    automatic = true;
    au.base = NULL;
    if(t.look != &au.look || vf.look) au.look.row = NULL;
    vf.look = NULL;
    auto_look();
    au.grid = (fv_grid_t){ dv_rows, dv_cols, dv_head, NULL, dv_cell, &tcol, dv_filled };
    if(!t.look) { t = (fv_form_t){ .look = &au.look, .options = v_options, .option = v_option, .picked = v_picked, .usual = v_usual, .unit = v_unit, .given = v_given,
        .idle = v_idle, .carried = v_carried, .solve = v_quiet, .page = v_page, .answer = v_answer, .work = v_work, .key = dv_key, .grid = &au.grid, .kept = true }; fv_open(&t); }
#ifdef M2_HOST
    t.was = v_was;
#endif
    t.v = fv; t.nf = form->nf; t.title = form->title;
    fv_draw(&t, dv_at(), edit, cur);
#undef t
}
/* the accuracy that was picked, in words */
static void view_acc(void)
{
    static char t[24];
    vf.acc = NULL;
    for(int i = 0; i < form->nf; i++) if(form->f[i].kind == F_CHOICE && !strcmp(form->f[i].name, "Accuracy:") && ch[which][i]) { choice_text(&form->f[i], ch[which][i], t, sizeof t); vf.acc = t; }
}
