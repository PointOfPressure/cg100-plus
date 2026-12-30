/* V210DOC: documents without the screen (included by sim.c; tests/v210doctest.py).
   sim --doc FILE.md [LINE TEXT]...  every live line and its answer as text; then LINE (from 1) becomes TEXT and what changed is written again
   sim --docfuzz SEED N              formulas made at random: written as text and read again they are the same
   sim --docjunk SEED N              lines made of a document's own words in any order: nothing may break (built with ASan) */
#include "../src/doc.h"
#ifdef __APPLE__
#include <malloc/malloc.h>
static size_t doc_inuse(void) { malloc_statistics_t t; malloc_zone_statistics(NULL, &t); return t.size_in_use; }
#else
#include <malloc.h>
static size_t doc_inuse(void) { return mallinfo2().uordblks; }
#endif
#pragma weak dt_parse
#pragma weak dt_text
#pragma weak dt_same
#pragma weak dc_read
#pragma weak dc_free_line
#pragma weak dc_update
#pragma weak dc_name_text

static unsigned dseed;
static int drnd(int n) { dseed = dseed * 1103515245u + 12345u; return (int)((dseed >> 12) % (unsigned)n); }

static void doc_line_out(doc_t *d, int i)
{
    static char const *const kinds[] = { "text", "sum", "def", "fn", "solve", "graph", "table", "if", "angle", "bad", "pic", "cas", "assume", "check", "step" };
    live_t *l = d->ln[i].l;
    if(!l) return;
    char t[600] = "", nm[8] = "";
    if(l->name >= 0) dc_name_text(l->name, nm);
    printf("%d %s %s", i + 1, kinds[l->kind], nm);
    for(int k = 0; k < l->nres; k++) { t[0] = 0; dt_text(l->res[k], t, sizeof t); printf(" | %s", t); }
    if(l->kind == DL_TABLE && l->ok) for(int k = 0; k < l->rows * (l->nfn + 1); k++) printf(" %g", l->tab[k]);
    if(l->kind == DL_GRAPH && l->ok) printf(" %g..%g %g..%g mid %g", l->lo, l->hi, l->y0, l->y1, l->tab[DOC_PTS / 2]);
    if(l->kind == DL_IF && l->ok) printf(" %s", l->t[l->yes ? 0 : 1]);
    if(l->kind == DL_STEP && l->ok) {               /* V210CHECK */
        static char const *const m[] = { "-", "follows", "after", "cant", "not", "first" };
        printf(" %s", m[l->mark]);
        for(char const *s = l->say ? l->say : ""; *s; s++) if(s == l->say) printf(" ; %c", *s); else if(*s == '\n') printf(" ; "); else putchar(*s);
        if(l->try_) printf(" ; try each answer");
    }
    if(l->note[0]) printf(" (%s)", l->note);
    if(l->more) printf(" ...");
    if(!l->ok && l->why[0]) printf(" ! %s", l->why);
    printf("\n");
}
static void doc_put(doc_t *d, int i, char const *s)
{
    if(i < d->n) dc_free_line(&d->ln[i]);
    else { d->ln = realloc(d->ln, (i + 1) * sizeof *d->ln); d->n = i + 1; }
    dc_read(&d->ln[i], strdup(s));
}
static expr_t *some(int depth)
{
    static uint16_t const ch[] = { '0','1','2','7','.','+','-',0xA9,0xB9,'=','<','>',0x10,0x11,0x12,'(',')',',',0x90,'A','B','U','V','T','I','N','C','R','P','E','X','F',
        0x65,0x7F50,0xE64F,0xE647,0x1C,0xE5B1,'!','%',0x8C,TOK_SIN,TOK_COS,TOK_ASIN,TOK_LOG,TOK_LN,TOK_ANS,0xF100,0xF120,0xF1A0,0xE691 };
    static int const tp[] = { IT_FRAC, IT_SQRT, IT_MIXED, IT_NROOT, IT_LOGB, IT_POWB, IT_ABS, IT_INTEG, IT_DERIV, IT_SUM, IT_FRAC, IT_FRAC };
    expr_t *e = m2_new(NULL, 0, false);
    int n = drnd(depth ? 4 : 9);
    for(int i = 0; i < n; i++) {
        cursor_t c = { e, e->n };
        int k = drnd(12), at = e->n;
        if(k < 8 || depth > 3) {
            m2_insert_char(&c, ch[drnd(sizeof ch / sizeof *ch)]);
            if(drnd(5) == 0) { c.e = e; c.pos = e->n; m2_insert_char(&c, TOK_SIN); expr_t *x = some(depth + 1); c.e = e; c.pos = e->n; m2_insert_expr(&c, x); m2_free(x); c.e = e; c.pos = e->n; m2_insert_char(&c, ')'); }
        }
        else if(k == 8) { m2_insert_pow(&c, NULL); if(at < e->n && e->it[at].kind == IT_POW) { cursor_t q = { e->it[at].a, 0 }; expr_t *x = some(depth + 1); m2_insert_expr(&q, x); m2_free(x); } }
        else if(k == 9 && !depth) {
            m2_insert_grid(&c, 1 + drnd(3), 1 + drnd(3));
            for(int q = 0; q < 9 && at < e->n && e->it[at].kind == IT_GRID; q++) if(q < (e->it[at].code >> 8) * (e->it[at].code & 255) && m2_grid_cell(&e->it[at], q)) {
                cursor_t z = { m2_grid_cell(&e->it[at], q), 0 }; expr_t *x = some(depth + 2); m2_insert_expr(&z, x); m2_free(x); }
        }
        else {
            m2_insert_template(&c, tp[drnd(sizeof tp / sizeof *tp)]);
            if(at < e->n && e->it[at].kind != IT_CHAR && e->it[at].kind != IT_GRID) {
                expr_t *s[4] = { e->it[at].a, e->it[at].b, e->it[at].c, e->it[at].d };
                for(int q = 0; q < 4; q++) if(s[q]) { cursor_t z = { s[q], 0 }; expr_t *x = some(depth + 1); m2_insert_expr(&z, x); m2_free(x); }
            }
        }
    }
    return e;
}
static int doc_cli(int argc, char **argv)
{
    if(!strcmp(argv[1], "--docfuzz")) {
        int bad = 0, n = atoi(argv[3]);
        dseed = (unsigned)atoi(argv[2]);
        for(int i = 0; i < n; i++) {
            static char t[8000], q[600];
            expr_t *e = some(0);
            if(dt_text(e, t, sizeof t) < 0) { m2_to_linear(e, q, sizeof q); bad++; if(strlen(t) < 60) printf("LOST [%s] %s\n", t, q); }
            m2_free(e);
        }
        printf("lost %d of %d\n", bad, n);
        return bad != 0;
    }
    doc_t d = { 0 };
    if(!strcmp(argv[1], "--docjunk")) {
        static char const *const w[] = { "= ", "derivative: ", "integral: ", "# ", "solve ", "graph ", "table ", "if ", " from ", " to ", " step ", " for ", " to 3 sf", " to 2 dp", " as decimal", ":", "|", "x", "u", "v", "f(x)", "f(",
            ")", "(", "=", "<", "1", "0", "2.5", "+", "-", "*", "/", "^", ",", "sqrt(", "int(", "sum(", "diff(", "[[", "]", "{", "}", "{E691}", "\xc3\x97" "10^", "theta", "pi", "BinomialCD(", "degrees", "radians", "V1", "\xff", "assume ", "A", "expand(", "integrate(", "solve(", ",x)", "[[1,A][2,x]]", "Ans", "{D000}", " " };
        unsigned const dseed0 = dseed = (unsigned)atoi(argv[2]);
        for(int i = 0; i < atoi(argv[3]); i++) {
            char t[400] = "= ";
            for(int k = drnd(12); k >= 0; k--) strcat(t, w[drnd(sizeof w / sizeof *w)]);
            bool cas = dseed0 % 2 == 0;            /* (every other seed: a CAS page) */
            if(cas && !i) strcpy(t, dseed0 % 4 ? "= letters" : "= check");
            doc_put(&d, d.n < 12 ? d.n : cas ? 1 + drnd(11) : drnd(12), t);
            dc_update(&d);
        }
        for(int i = 0; i < d.n; i++) { doc_line_out(&d, i); dc_free_line(&d.ln[i]); }
        free(d.ln);
        return 0;
    }
    size_t before = doc_inuse();
    FILE *f = fopen(argv[2], "rb");
    static char line[4000];
    if(!f) return 1;
    while(fgets(line, sizeof line, f)) { line[strcspn(line, "\r\n")] = 0; doc_put(&d, d.n, line); }
    fclose(f);
    printf("worked out %d\n", dc_update(&d));
    fprintf(stderr, "memory %d\n", (int)(doc_inuse() - before));
    for(int i = 0; i < d.n; i++) doc_line_out(&d, i);
    for(int a = 3; a + 1 < argc; a += 2) {
        uint32_t *was = calloc(d.n + 1, sizeof *was);
        for(int i = 0; i < d.n; i++) if(d.ln[i].l) was[i] = d.ln[i].l->out;
        doc_put(&d, atoi(argv[a]) - 1, argv[a + 1]);
        printf("worked out %d\n", dc_update(&d));
        for(int i = 0; i < d.n; i++) if(d.ln[i].l && d.ln[i].l->out != was[i]) doc_line_out(&d, i);
        free(was);
    }
    return 0;
}
