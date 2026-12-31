/* V210FORMS: SIM_APP=forms: the calls of src/formio.h from a script on stdin, one a line, its words apart by tabs ("\n" and "\t" in a value
   are written so). Everything comes out on stderr. tests/v210formstest.py uses it, and it is a way to try a form by hand:
     printf 'open\t0\t5\t0\nfields\nset\t0\t2.5\nsolve\ndump\n' | SIM_APP=forms cgos/sim/build/sim
   list E | open E N HOW | fields | set I TEXT | unit I NAME | get I | fill SEED | solve | dump | close | show E N KEYS... | parse TEXT | echo TEXT | time | used */
#include "formio.h"
#include "gt.h"
#include <ctype.h>
#include <time.h>
#include <malloc.h>
static void forms_esc(char const *t) { for(; *t; t++) if(*t == '\n') fputs("\\n", stderr); else if(*t == '\t') fputs("\\t", stderr); else fputc(*t, stderr); }
/* What an open form has: its fields' values (when get), answers, lines */
static void forms_dump(FILE *f, bool get)
{
    char t[2000];
    fio_answer_t s;
    fio_line_t v;
    for(int i = 0; get && i < fio_fields(); i++) { fio_get(i, t, sizeof t); fprintf(f, "GET\t%d\t", i); for(char const *p = t; *p; p++) if(*p == '\n') fputs("\\n", f); else if(*p == '\t') fputs("\\t", f); else fputc(*p, f); fputc('\n', f); }
    for(int i = 0; fio_answer(i, &s); i++) { t[0] = 0; if(s.e) m2_to_ascii(s.e, t, sizeof t); fprintf(f, "ANS\t%d\t%s\t%s\t%s\t%.12g\t%s\n", i, s.name, s.text, s.unit, s.v, t); }
    for(int i = 0; fio_line(i, &v); i++) fprintf(f, "LINE\t%d\t%d\t%s\n", i, v.kind, v.text);
}
/* FORMIO_LOG=file: when the keys of any run end on a form, that form is read (FIO_HERE), its values are put into a new one (FIO_FRESH) and
   solved there, and it is read again: the three are written to the file. So every suite that fills in forms is a test of formio.h as well
   (tests/v210formstest.py reads the file). */
static char forms_seen[1 << 16];        /* the last texts drawn, one after the other */
static int forms_seen_n;
static void forms_saw(char const *s)
{
    static int on = -1;
    if(on < 0) on = getenv("FORMIO_LOG") != NULL;
    int const n = (int)strlen(s) + 1;
    if(!on || n > 4000) return;
    if(forms_seen_n + n > (int)sizeof forms_seen) { memmove(forms_seen, forms_seen + sizeof forms_seen / 2, sizeof forms_seen / 2); forms_seen_n -= sizeof forms_seen / 2; }
    memcpy(forms_seen + forms_seen_n, s, n);
    forms_seen_n += n;
}
static bool forms_was_seen(char const *s)      /* (a long line is drawn in pieces: only its letters and digits count) */
{
    static char t[sizeof forms_seen];
    char w[100];
    int n = 0, k = 0;
    for(int i = 0; i < forms_seen_n; i++) if(isalnum((unsigned char)forms_seen[i])) t[n++] = forms_seen[i];
    t[n] = 0;
    for(; *s && k < 99; s++) if(isalnum((unsigned char)*s)) w[k++] = *s;
    w[k] = 0;
    return strstr(t, w) != NULL;
}
static void forms_again(void)
{
    char const *path = getenv("FORMIO_LOG");
    char *out = NULL, *here[2] = { NULL, NULL }, *anew = NULL, title[80], units[64][32], *vals[64];
    size_t n;
    int id = -1, nf = 0;
    if(!path) return;
    FILE *o = open_memstream(&out, &n);
    for(int e = 0; e < FIO_ENGINES && id < 0; e++) if(fio_open(FIO_ID(e, 0), FIO_HERE)) id = fio_id();
    if(id < 0) { fclose(o); free(out); return; }
    for(int k = 0; k < 2; k++) {
        FILE *f = open_memstream(&here[k], &n);
        if(k && !fio_open(id, FIO_HERE)) fprintf(f, "NOT HERE ANY MORE\n");
        forms_dump(f, true);
        for(nf = k ? nf : 0; !k && nf < fio_fields() && nf < 64; nf++) {
            fio_field_t q;
            vals[nf] = calloc(1, 2000);
            fio_get(nf, vals[nf], 2000);
            fio_field(nf, &q);
            snprintf(units[nf], sizeof units[nf], "%s", q.unit);
        }
        fio_close();
        fclose(f);
        if(k) break;
        f = open_memstream(&anew, &n);
        fio_title(id, title, sizeof title);
        if(!fio_open(id, FIO_FRESH)) fprintf(f, "NOT OPENED\t%s\n", fio_err[0]);
        for(int pass = 0; pass < 2; pass++) for(int i = 0; i < nf; i++) {       /* (the choices first: they say which rows there are) */
            fio_field_t q;
            char u[32];
            fio_field(i, &q);
            if((q.kind == FIO_CHOICE) != !pass) continue;
            for(int j = 0; j < q.units; j++) if(fio_unit(i, j, u, sizeof u) && !strcmp(u, units[i])) fio_set_unit(i, j);
            char now[2000];
            fio_get(i, now, sizeof now);            /* (it starts with a 0 or 9.8: one that was left so stays "taken", one emptied is emptied) */
            if(strcmp(now, vals[i]) && q.shown && !fio_set(i, vals[i]))
                fprintf(f, "REFUSED\t%d\t%s\t%s\n", i, vals[i], fio_err[0]);
        }
        if(!fio_solve()) fprintf(f, "ERR\t%s\t%s\t%s\t%d\t%s\n", fio_err[0], fio_err[1], fio_err[2], fio_err_field, forms_was_seen(fio_err[0]) && forms_was_seen(fio_err[1]) && forms_was_seen(fio_err[2]) ? "seen" : "UNSEEN");
        forms_dump(f, false);
        fio_close();
        fclose(f);
    }
    fprintf(o, "@\t%d\t%d\t%s\t", FIO_ENGINE(id), FIO_N(id), title);
    for(int i = 1; i < sim_argc; i++) fprintf(o, " %s", sim_argv[i]);
    bool const same = !strcmp(here[0], here[1]);
    fprintf(o, "\nHERE\n%sNEW\n%sAFTER\t%s\n%s", here[0], anew, same ? "same" : "DIFFERENT", same ? "" : here[1]);
    fclose(o);
    FILE *f = fopen(path, "a");
    if(f) { setvbuf(f, NULL, _IONBF, 0); fwrite(out, 1, n, f); fclose(f); }
}
static void forms_run(void)
{
    static char l[4096];
    while(fgets(l, sizeof l, stdin)) {
        char *w[64], *p = l;
        int n = 0;
        l[strcspn(l, "\n")] = 0;
        while(n < 63) { w[n++] = p; p = strchr(p, '\t'); if(!p) break; *p++ = 0; }
        for(int i = n; i < 64; i++) w[i] = "";
        for(int i = 1; i < n; i++) {
            char *o = w[i];
            for(char const *s = o; *s; s++) { if(*s == '\\' && (s[1] == 'n' || s[1] == 't')) *o++ = *++s == 'n' ? '\n' : '\t'; else *o++ = *s; }
            *o = 0;
        }
        int const a = atoi(w[1]), b = atoi(w[2]);
        bool ok = true;
        if(!strcmp(w[0], "echo")) fprintf(stderr, "%s\n", w[1]);
        else if(!strcmp(w[0], "time")) fprintf(stderr, "TIME %.3f\n", clock() * 1e3 / CLOCKS_PER_SEC);
        else if(!strcmp(w[0], "used")) fprintf(stderr, "USED\t%zu\n", mallinfo2().uordblks);         /* what is left in use: a leak */
        else if(!strcmp(w[0], "list")) for(int i = 0; i < fio_count(a); i++) { char t[80]; if(fio_title(FIO_ID(a, i), t, sizeof t)) fprintf(stderr, "FORM\t%d\t%d\t%s\n", a, i, t); }
        else if(!strcmp(w[0], "open")) ok = fio_open(FIO_ID(a, b), atoi(w[3]));
        else if(!strcmp(w[0], "close")) fio_close();
        else if(!strcmp(w[0], "set")) ok = fio_set(a, w[2]);
        else if(!strcmp(w[0], "fill")) ok = fio_fill_usual((uint32_t)a);
        else if(!strcmp(w[0], "unit")) {
            fio_field_t f;
            char u[32];
            ok = false;
            if(fio_field(a, &f)) for(int k = 0; k < f.units && !ok; k++) if(fio_unit(a, k, u, sizeof u) && !strcmp(u, w[2])) ok = fio_set_unit(a, k);
            if(!ok && fio_field(a, &f)) ok = !strcmp(f.unit, w[2]);
        }
        else if(!strcmp(w[0], "get")) { char t[2000]; ok = fio_get(a, t, sizeof t); fprintf(stderr, "GET\t%d\t", a); forms_esc(t); fputc('\n', stderr); }
        else if(!strcmp(w[0], "fields")) for(int i = 0; i < fio_fields(); i++) {
            fio_field_t f;
            char t[2000];
            fio_field(i, &f);
            fio_get(i, t, sizeof t);
            fprintf(stderr, "FIELD\t%d\t%d\t%s%s%s\t%s\t%s%s%s\t%g\t%g\t%dx%d\t%s\t", i, f.kind, f.head, f.head[0] ? " > " : "", f.name, f.unit, f.shown ? "s" : "-", f.needed ? "n" : "-", f.filled ? "f" : "-", f.lo, f.hi, f.rows, f.cols, f.hint);
            forms_esc(t);
            fputc('\t', stderr);
            for(int k = 0; k < f.options; k++) { fio_option(i, k, t, sizeof t); fprintf(stderr, "%s%s", k ? "|" : "", t); }
            fputc('\t', stderr);
            for(int k = 0; k < f.units; k++) { fio_unit(i, k, t, sizeof t); fprintf(stderr, "%s%s", k ? "|" : "", t); }
            fputc('\n', stderr);
        }
        else if(!strcmp(w[0], "solve")) { ok = fio_solve(); fprintf(stderr, "SOLVE\t%d\n", ok); }
        else if(!strcmp(w[0], "dump")) {
            forms_dump(stderr, false);
        }
        else if(!strcmp(w[0], "show")) {
            static char ks[1000];
            static char *k[200];
            fio_close();                    /* (the text of the keys outlives this line's) */
            snprintf(ks, sizeof ks, "%s", w[3]);
            nkeys = ki = 0;
            for(char *q = strtok(ks, " "); q && nkeys < 200; q = strtok(NULL, " ")) k[nkeys++] = q;
            keys = k;
            fprintf(stderr, "SHOWN\t%d\t%d\n", fio_show(FIO_ID(a, b)), nkeys - ki);
        }
        else if(!strcmp(w[0], "graph")) {        /* a graph in Graph&Table, for the forms that choose one */
            extern func_t gt_fn[];
            m2_free(gt_fn[a].e);
            gt_fn[a].e = fio_expr(w[2]);
            gt_fn[a].type = GT_Y;
            gt_fn[a].on = true;
            if(gt_nfn <= a) gt_nfn = a + 1;
        }
        else if(!strcmp(w[0], "parse")) { char t[600] = "?"; expr_t *e = fio_expr(w[1]); if(e) m2_to_ascii(e, t, sizeof t); fprintf(stderr, "PARSE\t%s\n", t); m2_free(e); }
        else { fprintf(stderr, "?? %s\n", w[0]); exit(2); }
        if(!ok) fprintf(stderr, "ERR\t%s\t%s\t%s\t%d\t%s\n", fio_err[0], fio_err[1], fio_err[2], fio_err_field, w[0]);
    }
    exit(0);
}
