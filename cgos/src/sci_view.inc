/* V210FORMALL: the subjects' forms in the forms' one look (formview.h). A form here is a table already (sci.h): its look is made from that when it opens,
   so that no name is written twice. What a row says is in the table: sh its letter, ph what an empty one means, note What Is This?.
   line is a row of it[] as before; the row More has none, on_more says that it is lit */
typedef struct {
    fv_look_t look;
    fv_row_t row[SCI_NF + 1];
    expr_t *v[SCI_NF + 1];
    uint32_t key;                       /* what v was made from */
    bool made;
    char name[SCI_NF][40], none[SCI_NF][32], says[SCI_NF][150], what[400];
} sview_t;
static sview_t *sw;                     /* NULL: no form is open, or it is drawn as before */
static bool on_more;
static fv_form_t swf;                   /* (its place stays the same when another form was over this one) */

static uint32_t sw_key(void)
{
    uint32_t h = 2166136261u;
    uint8_t const *p = (uint8_t const *)S;
    for(size_t i = 0; i < state_size(); i++) h = (h ^ p[i]) * 16777619u;
    return h;
}
/* a row as it starts: a constant, or a usual count */
static bool sw_as_new(int i)
{
    sci_field_t const *f = &F->f[i];
    return (f->flags & SF_DEF) && !f->opts && S->v[i] == f->def && S->unit[i] == f->unit;
}
static expr_t *sw_text(char const *t)
{
    expr_t *e = m2_new(NULL, 0, false);
    if(e) m2_insert_string(&(cursor_t){ e, 0 }, t);
    return e;
}
static bool sw_is_formula(int i) { return (F->f[i].flags & SF_MR) && !isnan(S->v[i]) && (isalpha((unsigned char)S->txt[i][0]) || S->txt[i][0] == '('); }
static void sw_name(int i, fv_row_t *r);
/* what is typed, as it is drawn */
static void sw_read(void)
{
    uint32_t const key = sw_key();
    if(sw->made && sw->key == key) return;
    sw->made = true;
    sw->key = key;
    for(int i = 0; i < F->nf; i++) {
        char t[96];
        m2_free(sw->v[i]);
        sw->v[i] = NULL;
        if(!shown(i) || F->f[i].opts || isnan(S->v[i]) || sw_as_new(i)) continue;
        if(F->f[i].flags & (SF_EXPR | SF_ALG)) { sw->v[i] = coded(ex_of(i)); continue; }
        if(sw_is_formula(i)) sci_pretty(S->txt[i], t, sizeof t); else { typed_text(S->txt[i], t, sizeof t); neg(t); }
        sw->v[i] = sw_text(t);
    }
    for(int i = 0; i < F->nf; i++) if(F->f[i].flags & SF_LETTER) for(int k = 0; k < sw->look.n; k++) if(sw->row[k].field == i) sw_name(i, &sw->row[k]);
}

static int sw_options(int i) { return i == F->nf ? nopts(acc_opts) : F->f[i].opts ? nopts(F->f[i].opts) : 0; }
static void sw_option(int i, int k, char *t, int size) { snprintf(t, (size_t)size, "%s", opt_at(i == F->nf ? acc_opts : F->f[i].opts, k)); }
static int sw_picked(int i) { return i == F->nf ? S->acc : (int)S->v[i]; }
static int sw_usual(int i) { return i == F->nf ? 0 : (int)F->f[i].def; }
static char const *sw_unit(int i)
{
    static char mr[16];
    if(i == F->nf) return "";
    if(sw_is_formula(i)) { snprintf(mr, sizeof mr, "%.1f", S->v[i]); return mr; }
    return F->f[i].units ? F->f[i].units[S->unit[i]].name : "";
}
static char const *sw_given(int i)
{
    static char t[SCI_TXT + 8];
    if(i == F->nf || !sw_as_new(i)) return NULL;
    typed_text(S->txt[i], t, sizeof t);
    neg(t);
    return t;
}
static bool sw_idle(int i) { return i == F->nf ? !numbers() : !shown(i); }
static bool sw_no(int i) { (void)i; return false; }
static bool sw_turns(int i) { return i < F->nf && !F->f[i].opts && F->f[i].units && F->f[i].units[1].name && !sw_is_formula(i); }

/* solved with nothing shown: put's texts stand in their rows for this once */
static int sw_solve(char const *const *put, uint32_t *found, char *why, int size, int *field)
{
    int const n = (int)state_size(), line0 = line, col0 = col;
    state_t *const was = malloc((size_t)n);
    *found = 0;
    *field = -1;
    why[0] = 0;
    if(!was) return FV_MISSING;
    memcpy(was, S, (size_t)n);
    for(int i = 0; i < F->nf; i++) {
        if(!put[i] || F->f[i].opts) continue;
        bool const ex = F->f[i].flags & (SF_EXPR | SF_ALG);
        snprintf(S->txt[i], SCI_TXT, "%s", put[i]);
        S->v[i] = !put[i][0] ? NAN : ex ? 1 : strtod(put[i], NULL);
        S->sf[i] = put[i][0] ? 3 : 0;
        if(ex) snprintf(ex_of(i), sizeof S->ex, "%s", put[i]);
    }
    int at = -1, r;
    out_clear();
    items();
    load();
    sci_arg = F->arg;
    bool ok = check_given(&at) && (F->calc ? F->calc() : sci_solve_eqs()) && !failed && !sci_over;
    if(ok && !nans) { ok = false; sci_fail("Not enough values", ""); }
    if(ok) {
        r = FV_OK;
        for(int k = 0; k < nans; k++) for(int i = 0; i < F->nf; i++) if(shown(i) && !F->f[i].opts && !strcmp(ans[k].name, fname(i))) *found |= 1u << i;
    }
    else {
        bool const choose = !strcmp(fail1, "Choose first:");
        r = choose || !strcmp(fail1, "Not enough values") ? FV_MISSING : FV_WRONG;
        *field = choose || r == FV_WRONG ? at : -1;
        if(sci_over) snprintf(why, (size_t)size, "%s", TR("Too long to show here"));
        else if(!strcmp(fail1, "Check the values:") || !strcmp(fail1, "Not enough values") || !fail1[0]) snprintf(why, (size_t)size, "%s", TR(fail2));
        else snprintf(why, (size_t)size, "%s%s%s", TR(fail1), fail2[0] ? strlen(fail1) && fail1[strlen(fail1) - 1] == ':' ? " " : at >= 0 ? " " : ". " : "", TR(fail2));
    }
    out_clear();
    memcpy(S, was, (size_t)n);
    free(was);
    line = line0; col = col0;
    items();
    return r;
}

/* the answers: what was taken as something, the answers, what was counted or left out */
static bool sw_answer(int i, fio_answer_t *a)
{
    static expr_t *e;
    memset(a, 0, sizeof *a);
    if(i < nup || (i -= nup) >= nans) {
        if(i >= nup && (i += nup - nans) >= nck) return false;
        snprintf(a->text, sizeof a->text, "%s", ln_t[i]);
        return true;
    }
    m2_free(e);
    snprintf(a->name, sizeof a->name, "%s", ans[i].name);
    snprintf(a->unit, sizeof a->unit, "%s", ans[i].unit);
    a->v = ans[i].v;
    a->e = e = coded(ans[i].val);
    if(e) m2_to_shown(e, a->text, sizeof a->text);
    return true;
}
static void sw_page(bool result) { eq_blank(); eq_tab_bar(result ? TB_SOLVED : TB_SETUP); }

/* the Working: a page to read */
static bool sw_working;
static void sw_work(void)
{
    if(nln == nck) return;
    sw_working = true;
    rows_build();
    rtop = 0;
    while(1) {
        draw_rows_page();
        dupdate();
        int const k = key_wait();
        if(k == K_BACK || k == K_HOME || k == K_PREVTAB || k == K_EXE || k == K_OK || k == K_AC) break;
        if(k == K_SHIFT || k == K_ALPHA) { keypad_type(&(cursor_t){ NULL, 0 }, k); continue; }
        read_page_t const pg = res_page();
        rtop = read_key(&pg, k, rtop);
    }
    sw_working = false;
}
static bool sw_worked(void) { return nln > nck; }
static bool sw_open(void);
static bool tools(bool result);
static bool find_here(void);
static int sw_other(int k)
{
    if(k == K_CATALOG ? find_here() : tools(true)) return 1;
    return 0;
}
static char const *sw_hint(void)
{
    int const t = on_more ? I_EXEC : it[line].t;
    if(te && t == I_FIELD && (F->f[it[line].i].flags & SF_ALG)) return "[TOOLS]: < \x10 > \x12 =";
    if(typing_f && !caps && fp && isalpha((unsigned char)fs[fp - 1])) return "[\xe6\x92][\xe6\x93]: Co or CO";
    if(!editing() && t == I_GRID && F->grid->kind[col] == 's') return "[OK]: changes it";
    return NULL;
}

/* its table */
static char const *sw_head(int c) { return F->grid->head[c] ? F->grid->head[c] : ""; }
static char const *sw_row(int r) { return F->grid->names[r]; }
static bool sw_filled(void) { for(int r = 0; r < nrow_max(); r++) if(row_filled(r)) return true; return false; }
static fv_grid_t sw_grid = { grid_rows, grid_cols, sw_head, NULL, cell_text, &col, sw_filled };

static int sw_at(void) { int const t = it[line].t; return on_more ? FV_MORE_ROW : t == I_GRID ? FV_TAB + it[line].i : t == I_FIELD ? it[line].i : t == I_ACC ? F->nf : FV_EXEC; }
static void sw_go(int at)
{
    on_more = at == FV_MORE_ROW;
    items();                            /* (a formula just typed has rows of its own) */
    line = nit - 1;
    if(at == FV_EXEC || on_more) return;
    for(int k = 0; k < nit; k++) if((it[k].t == I_GRID && at == FV_TAB + it[k].i) || (it[k].t == I_FIELD && at == it[k].i) || (it[k].t == I_ACC && at == F->nf)) line = k;
}
static void sw_step(int d) { sw_go(fv_step(&swf, sw_at(), d)); }
static void sw_next(void) { sw_go(fv_next(&swf, sw_at())); }
static bool sw_execute(void)
{
    if(!fv_engine_rows() && fv_missing(&swf)) { int const at = fv_needed(&swf); if(at >= 0) sw_go(at); return false; }      /* (its name is over the tabs) */
    return execute();
}
static void sw_draw(void)
{
    expr_t *e = te;
    cursor_t at, *c = tc;
    items();
    sw_read();
    if(typing_f) {                      /* a formula: its text up to the cursor says where that is */
        char p[64], a[SCI_TXT];
        memcpy(a, fs, (size_t)fp);
        a[fp] = 0;
        sci_pretty(a, p, sizeof p);
        e = sw_text(p);
        at = (cursor_t){ e, e ? e->n : 0 };
        c = &at;
        m2_free(e);
        sci_pretty(fs, p, sizeof p);
        at.e = e = sw_text(p);
        if(!e) return;
    }
    fv_draw(&swf, sw_at(), e, c);
    if(typing_f) m2_free(e);
}
/* what it will find: worked out while no key waits */
static bool sw_settle(void) { sw_read(); return fv_settle(&swf, false); }

/* a symbol the exam uses, not a word: m, \xce\xb1, E with a small k */
static bool sw_symbol(char const *s)
{
    int n = 0, small = 0;
    for(; *s; n++) { if((uint8_t)*s == 0xe5) small++; if(*s == ' ' || *s == '%') return false; s = ex_next(s); }
    return n - small <= 2 && n <= 4;
}
static void sw_say(char *t, size_t size, int i)
{
    sci_field_t const *f = &F->f[i];
    char const *const p = f->ph;
    int n = 0;
    t[0] = 0;
    if(f->units && f->units[1].name) {
        n = snprintf(t, size, "%s ", TR("In"));
        for(int k = f->units[0].name[0] == '(', k0 = k; f->units[k].name; k++) n += snprintf(t + n, size - (size_t)n, "%s%s", k > k0 ? ", " : "", f->units[k].name);
    }
    if(p && p[0]) {
        size_t l = strlen(p);
        bool const in = p[0] == '(' && p[l - 1] == ')';
        char w[60];
        snprintf(w, sizeof w, "%s", p + in);
        if(in && strlen(w)) w[strlen(w) - 1] = 0;
        if(w[0] >= 'a' && w[0] <= 'z' && w[1] >= 'a' && w[1] <= 'z') w[0] = (char)(w[0] - 32);
        n += snprintf(t + n, size - (size_t)n, "%s%s%s", n ? ". " : "", strchr(w, '\x04') ? "e.g. " : "", w);
        /* its powers, in the table's codes: small raised digits, and k^x, which sentence() raises */
        for(char *s = t; (s = strchr(s, '\x04')) != NULL;) {
            bool const digit = s[1] >= '0' && s[1] <= '9' && s[2] == '\x02';
            if(digit) { s[2] = s[1]; s[0] = '\xe5'; s[1] = (char)(0xc0 + s[2] - '0'); memmove(s + 2, s + 3, strlen(s + 2)); }
            else { *s = '^'; char *const end = strchr(s, '\x02'); if(end) memmove(end, end + 1, strlen(end)); }
        }
    }
}
/* names that are only the exam's letter: the words a student looks for, and the letter beside them */
static struct { char const *is, *name, *sym; } const sw_words[] = {
    { "g", "Gravity", "g" }, { "Kc", "Equilibrium constant", "Kc" }, { "Kp", "Equilibrium constant", "Kp" }, { "Kw", "Ionic product of water", "Kw" },
    { "Ka", "Acid's constant", "Ka" }, { "pKa", "Its -log", "pKa" }, { "pH", "Acidity", "pH" }, { "RQ", "Respiratory quotient", "RQ" }, { "COP", "Coefficient of perf.", "COP" },
    { "Emf", "Emf of the supply", "\xe6\x44" }, { "It", "The heat", "" }, { "Use", "Readings used", "" }, { "Data", "Data given", "" }, { "From", "Worked out from", "" }, { "Test", "Which test", "" },
    { "P is", "The question says P is", "" }, { "this value", "Value it gives for P", "P" }, { "A", "Constant A (x = 0)", "A" }, { "x", "A value of x", "x" }, { "y", "The value of y", "y" },
    { "SD 1", "Standard deviation 1", "" }, { "SD 2", "Standard deviation 2", "" }, { "Loss", "Energy lost", "" }, { "Side", "Side of the square", "l" },
    { "n of where it starts", "Refr. index, first side", "n\xe5\xc1" }, { "n of the other side", "Refr. index, other side", "n\xe5\xc2" }, { "Rf", "Distance ratio", "Rf" }, { "Gap", "Gap between", "" },
};
/* the row's letter: nothing when its name says it already ("Moles of A") */
static bool sw_said(char const *name, char const *sym)
{
    size_t const l = strlen(sym);
    for(char const *p = name; l && (p = strstr(p, sym)); p++) if((p == name || p[-1] == ' ' || p[-1] == '(') && (!p[l] || p[l] == ' ' || p[l] == ',' || p[l] == ')')) return true;
    return false;
}
static void sw_name(int i, fv_row_t *r)
{
    char *const t = sw->name[i];
    snprintf(t, sizeof sw->name[i], "%s", fname(i));
    r->name = t;
    if((F->f[i].flags & SF_LETTER) && !t[1] && !fv_engine_rows()) { snprintf(t, sizeof sw->name[i], TR("Value of %s"), fname(i)); r->sym = ""; return; }
    for(unsigned k = 0; k < sizeof sw_words / sizeof *sw_words; k++) if(!strcmp(t, sw_words[k].is) && !fv_engine_rows()) {
        r->sym = r->sym[0] ? r->sym : sw_words[k].sym;
        snprintf(t, sizeof sw->name[i], "%s", sw_words[k].name);
        return;
    }
    if(sw_said(t, r->sym)) r->sym = "";
    if(t[0] >= 'a' && t[0] <= 'z' && t[1] >= 'a' && t[1] <= 'z') t[0] = (char)(t[0] - 32);
}
/* rows left empty that the answer took as their usual value: said before it (those with a .say have said so already) */
static void sw_taken(uint32_t used)
{
    if(!sw || fv_engine_rows()) return;
    for(int i = 0; i < F->nf; i++) {
        sci_field_t const *f = &F->f[i];
        if(!(used >> i & 1) || f->say || !shown(i)) continue;
        if(sw->none[i][0] && !isdigit((unsigned char)sw->none[i][0])) sci_check(TR("!%s: not given, so %s"), sw->name[i], TR(sw->none[i]));
        else sci_check(TR("!%s: not given, so %g %s"), sw->name[i], (double)f->def, f->units ? f->units[f->unit].name : "");
    }
}
/* F's look, from its table */
#ifdef M2_HOST
static void sw_was(bool words)
{
    if(!words) for(int k = 0; k < nit; k++) if(it[k].t == I_FIELD) {
        fv_was(18, VALUE_Y + 24 * k, fname(it[k].i));
        if(isnan(S->v[it[k].i]) && F->f[it[k].i].ph) fv_was(100, VALUE_Y + 24 * k, F->f[it[k].i].ph);
    }
}
#endif
static bool sw_open(void)
{
    if(sw) { for(int i = 0; i <= SCI_NF; i++) m2_free(sw->v[i]); free(sw); }
    sw = NULL;
    on_more = false;
    if(!(sw = calloc(1, sizeof *sw))) return false;
    int n = 0, rows = 0, soft = 0;
    for(int i = 0; i < F->nf; i++) if(F->f[i].sym && !(F->f[i].flags & SF_HIDE)) { rows++; soft += (F->f[i].flags & SF_SOFT) != 0; }
    for(int i = 0; i < F->nf; i++) {
        sci_field_t const *f = &F->f[i];
        if(!f->sym || (f->flags & SF_HIDE)) continue;
        fv_row_t *r = &sw->row[n++];
        sw_say(sw->says[i], sizeof sw->says[i], i);
        *r = (fv_row_t){ .field = (uint8_t)i, .sym = f->sh && sw_symbol(f->sh) ? f->sh : "", .says = sw->says[i][0] ? sw->says[i] : NULL };
        sw_name(i, r);
        /* "(empty: none)": in the row; anything else: over the tabs */
        char const *const p = f->ph ? f->ph : "";
        bool const none = !strncmp(p, "(empty: ", 8) || !strcmp(p, "(none)") || !strcmp(p, "(not given)") || !strcmp(p, "(not asked)") || !strcmp(p, "(no)") || !strcmp(p, "(the same)") || !strcmp(p, "(not rounded)");
        if(none) {
            snprintf(sw->none[i], sizeof sw->none[i], "%s", p + (p[1] == 'e' ? 8 : 1));
            sw->none[i][strlen(sw->none[i]) - 1] = 0;
            r->none = sw->none[i];
        }
        if(none || !*p) r->flags |= FV_PLAIN;
        if(f->flags & SF_SOFT) r->flags |= FV_SOFT;
        if(rows > 5 && soft > 1 && (f->flags & SF_SOFT)) r->flags |= FV_MORE;
        if(f->opts) r->says = NULL;
    }
    if(numbers()) sw->row[n++] = (fv_row_t){ (uint8_t)F->nf, (uint8_t)(FV_PLAIN | (rows > 5 && soft > 1 ? FV_MORE : 0)), "Accuracy", "", "Only if the question asks for it" };
    if(F->note) { snprintf(sw->what, sizeof sw->what, "%s", TR(F->note)); for(char *p = sw->what; *p; p++) if(*p == '|') { *p = ' '; } }
    sw->look = (fv_look_t){ .what = F->note ? sw->what : NULL, .row = sw->row, .n = (uint8_t)n, .speaks = true };        /* (the engine says what is missing: a choice alone can be all of the question) */
    if(F->grid) sw_grid.name = F->grid->names ? sw_row : NULL;
    swf = (fv_form_t){ .look = &sw->look, .title = F->name, .nf = F->nf + 1, .v = sw->v, .options = sw_options, .option = sw_option, .picked = sw_picked, .usual = sw_usual,
        .unit = sw_unit, .given = sw_given, .idle = sw_idle, .carried = sw_no, .solve = sw_solve, .page = sw_page, .answer = sw_answer, .work = sw_work, .worked = sw_worked,
        .grid = F->grid ? &sw_grid : NULL, .note = notes_lead(false, F->name, &(note_hit_t){ 0 }), .key = sw_key, .turns = sw_turns, .hint = sw_hint, .ready = true, .other = sw_other };
    for(int i = 0; i < F->nf; i++) swf.caps |= (F->f[i].flags & SF_CAPS) != 0;
#ifdef M2_HOST
    swf.was = sw_was;
#endif
    items();
    sw_read();
    fv_open(&swf);
    return true;
}
static void sw_close(void)
{
    if(!sw) return;
    fv_close();
    for(int i = 0; i <= SCI_NF; i++) m2_free(sw->v[i]);
    free(sw);
    sw = NULL;
    memset(&swf, 0, sizeof swf);        /* (its title is in the subject's part, which may go before this one) */
    on_more = false;
}
