/* V210WORKING: the Working, drawn (working.h says what a row is). Words are in the letters of what is read (readtext.h), maths in TeX's (tex.h);
   with Notes and Working on Casio (Display Settings > Fonts), or without its file, both in Casio's: the same page in other letters.

   A row becomes lines (row_lines): its name, a table's rows, maths broken at + - = where it is too wide. Lines are measured once, when the page
   is laid out. A page stops only between lines, so a fraction is never cut. */
#include "os.h"
#include "osfont.h"
#include "theme.h"
#include "working.h"
#include "readtext.h"
#include "tex.h"
#include "parts.h"
#include "cas.h"
#include "cas_steps.h"
#include "eval.h"
#include "settings.h"
#include "lang.h"
#include "topbar.h"
#include "catalog.h"
#include "database.h"
#include "menuanim.h"
#include <gint/display.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { LN_TEXT, LN_NAME, LN_MATH, LN_LET, LN_ANS };
#define LEFT   4
#define INDENT 16
#define WIDTH  (FR_W - 14)                /* text ends before the scroll bar */
#define BLUE   0x001f
#define GREY   0x7bef

char working_title[48];
bool working_notes;
uint8_t wv_flat;
static int ts;                              /* TeX's size of this page, -1: Casio's letters */
static bool lit_line;                     /* the line being drawn is the lit one: all of it in fg */

//--- What a row is -------------------------------------------------------------------------------------------------------

static inline int at(expr_t const *e, int i) { return i >= 0 && i < e->n && e->it[i].kind == IT_CHAR ? e->it[i].code : 0; }
static inline bool letter(int c) { return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c > 0xE600 && c < 0xE640) || c == '\''; }
/* letters that stand for maths though there are several: names of functions, products, sides, rates */
static bool maths_letters(char const *t, int n)
{
    /* (by length: a page of notes asks this of every word of its sentences) */
    static char const two[] = "lndxdydtdudvdrdwdzdVdUdTdhdsdAdnabacbcadcduvxykxmxnxaxbxpqrspxqxnpnqMgfxfytitjarktmgmvmagtutatrkqyrxsypyReIm";
    static char const three[] = "sincostanseccotlogexpdetlimmaxminPdxQdxydxudvvdunpqMghmghabcnCrnPrVarCovadjargmodlnxlna";
    static char const more[] = "cosec\0sinh\0cosh\0tanh\0coth\0arcsin\0arccos\0arctan\0arsinh\0arcosh\0artanh\0isin\0sinx\0cosx\0tanx\0sinu\0cosu\0";
    bool up = n < 5;
    for(int i = 0; i < n; i++) up &= t[i] >= 'A' && t[i] <= 'Z';
    if(up) return true;
    if(n > 6 || (n == 2 && !memcmp(t, "at", 2))) return false;       /* (6: arcsin, the longest) */
    if(n < 4) {
        char const *s = n == 3 ? three : two;
        if(n < 2) return false;
        for(; *s; s += n) if(*s == *t && s[1] == t[1] && (n == 2 || s[2] == t[2])) return true;
        return false;
    }
    if(!strchr("sctai", *t)) return false;
    for(char const *s = more; *s; s += strlen(s) + 1) if(*s == *t && !strncmp(s, t, (size_t)n) && !s[n]) return true;
    return false;
}
/* two letters are a product (mu, gh), but for these words */
static bool two_letters(char const *t)
{
    static char const two[] = "is at in on of or to by so if an as up no it be do we us my nd rd st th ie eg Eq vs de";
    char const a_[3] = { (char)(*t | 32), t[1], 0 }, *w = strstr(two, a_);
    return *t == 'E' ? t[1] == 'q' : t[1] == 'r' && (*t == 'M' || *t == 'A') ? true : w && (w - two) % 3 == 0 && !(*t < 'a' && t[1] == 'd');
}
static int low_digit(int c) { return c >= 0xE5D0 && c <= 0xE5D9 ? c - 0xE5D0 : -1; }
/* CO₂, C₆H₁₂O₆: a formula of chemistry is upright; P₁V₁ and Q₃ are maths */
static void mark_formula(expr_t *e)
{
    for(int i = 0; i < e->n; i++) {
        int k = i, caps = 0, plain = 0, high = 0;
        while(at(e, k) >= 'A' && at(e, k) <= 'Z') {
            int const was = k++;
            if(at(e, k) >= 'a' && at(e, k) <= 'z') k++;
            int const digits = k;
            while(low_digit(at(e, k)) >= 0) high |= low_digit(at(e, k++)) > 2 || k - digits > 1;
            caps++;
            plain += k == digits;
            if(k == was) break;
        }
        if(caps > 1 && (high || plain) && plain < caps && !letter(at(e, k)) && !(i && letter(at(e, i - 1)))) for(int j = i; j < k; j++) e->it[j].up = 1;
        if(k > i) i = k - 1;
    }
}
/* the letters that are words get their mark (item_t.up: upright, as they are), with the spaces and stops beside them */
static bool mark_words(expr_t *e)
{
    bool any = false;
    for(int i = 0; i < e->n; ) {
        if(!letter(at(e, i)) || e->it[i].up) { any |= e->it[i].up; i++; continue; }
        char t[24];
        int k = i;
        for(; letter(at(e, k)); k++) if(k - i < 23) t[k - i] = (char)at(e, k);
        int n = k - i, letters = n;
        while(letters && t[letters < 24 ? letters - 1 : 22] == '\'') letters--;           /* A' is one letter */
        if(letters == 1) n = 1;
        if(n == 2 && *t == 'a' && t[1] == 't') {                    /* u+at, not "at" */
            int b = i;
            while(b && at(e, b - 1) == ' ') b--;
            int const p = b ? at(e, b - 1) : 0;
            if(p == '+' || p == '-' || p == '=' || p == 0x99) { i = k; continue; }
        }
        if(n == 2 && i && *t == 'a' && t[1] == 't' && e->it[i - 1].kind == IT_FRAC) { i = k; continue; }       /* ½at² */
        bool word = n > 1 && !(n < 24 && maths_letters(t, letters)) && !(n < 4 && at(e, k) == '(' && memcmp(t, "of", 2));
        if((n == 2 && !memcmp(t, "SD", 2)) || (n == 3 && !memcmp(t, "IQR", 3))) word = true;
        if(n == 3 && lang_cur && !memcmp(t, "min", 3) && at(e, k) == ' ' && letter(at(e, k + 1))) word = true;       /* (Dutch: minus) */
        if(n == 2 && t[1] == 'r' && (*t == 'M' || *t == 'A')) word = true;                                         /* Mr, Ar */
        if(n == 2 && !memcmp(t, "as", 2) && i && at(e, i - 1) >= '1' && at(e, i - 1) <= '9') word = false;       /* u²+2as */
        if(n == 2 && t[1] >= 'A' && t[1] <= 'Z' && *t >= 'a') word = false;                                       /* dN, iS */
        if(n == 2 && t[1] == 'e' && *t < 'a' && k < e->n && e->it[k].kind == IT_POW) word = false;              /* Be²ˣ */
        if(word && n == 2 && !lang_cur && t[1] >= 'a') {            /* mu², 2gh, mj: two letters are a product, but for these */
            word = two_letters(t);
        }
        if(n == 1 && (*t == 'a' || *t == 'A') && at(e, k) == ' ' && letter(at(e, k + 1)) && letter(at(e, k + 2)) && (!i || (*t == 'a' && at(e, i - 1) == ' ')) && at(e, k + 1) >= 'a') word = true;      /* a number */
        if(n == 1 && *t == 'a' && i > 1 && at(e, i - 1) == ' ' && (at(e, i - 2) == ':' || (e->it[i - 2].up && letter(at(e, i - 2)))) && at(e, k) == ' ' && at(e, k + 1) >= '0' && at(e, k + 1) <= '9') word = true;      /* a 10% chance */
        if(n == 1 && lang_cur && i > 1 && at(e, i - 1) == ' ' && e->it[i - 2].up && at(e, k) == ' ' && letter(at(e, k + 1)) && letter(at(e, k + 2))) word = true;
        /* "x = 2 o x = 3", "um deles é 0": a word of one letter, with no sign beside it */
        if(n == 1 && lang_cur && i > 1 && at(e, i - 1) == ' ' && at(e, k) == ' ' && k + 1 < e->n && (at(e, i) > 0xE600 || strchr("oeya", *t))) {
            int const p = at(e, i - 2), q = at(e, k + 1);
            word = !(p && p < 0x80 && strchr("=+-<>*/(,", p)) && p != 0x99 && p != 0x87 && !(q && q < 0x80 && strchr("=+-<>*/),", q)) && q != 0x99 && q != 0x87;
        }
        if(i > 3 && at(e, i - 1) == ' ' && at(e, i - 2) == 'n' && at(e, i - 3) == 'i' && at(e, i - 4) == ' ' && (at(e, k) == ' ' || k == e->n) && ((n == 2 && t[1] == 'm' && strchr("cmkd", *t)) || (n == 2 && !memcmp(t, "kg", 2)))) word = true;      /* the bars in cm */
        if(word) {
            any = true;
            for(int j = i; j < k; j++) e->it[j].up = 1;
            if(n > 1 && at(e, k) >= '1' && at(e, k) <= '9' && !(at(e, k + 1) >= '0' && at(e, k + 1) <= '9')) e->it[k++].up = 1;       /* Eq1 */
        }
        i = k;
    }
    mark_formula(e);
    for(int i = 0; i + 1 < e->n; i++) if(at(e, i) == '_' && at(e, i + 1) == '_') { any = true; e->it[i].up = e->it[i + 1].up = 1; }      /* a blank to fill in */
    if(!any) return false;
    for(int i = 0; i < e->n; i++) {
        int const c = at(e, i);
        if((c == ':' || c == ';' || c == ',' || c == '.' || c == '?') && i && (e->it[i - 1].up || c == ':' || c == ';') && (i + 1 == e->n || at(e, i + 1) == ' ')) e->it[i].up = 1;
        if(c == '-' && i && i + 1 < e->n && e->it[i + 1].up && strchr("tsdVSP", at(e, i + 1)) && at(e, i - 1) >= '1' && at(e, i - 1) <= '3' && (i == 1 || at(e, i - 2) == ' ' || at(e, i - 2) == '(')) e->it[i].up = e->it[i - 1].up = 1;       /* 2-tailed */
        if(c == '-' && i && i + 1 < e->n && e->it[i + 1].up && at(e, i + 1) >= 'a' && at(e, i + 1) <= 'z' && (letter(at(e, i - 1)) || at(e, i - 1) == 0x90) && (i == 1 || at(e, i - 2) == ' ')) e->it[i].up = 1;      /* y-axis */
        if(c >= '1' && c <= '9' && i + 1 < e->n && e->it[i + 1].up && letter(at(e, i + 1)) && !(i && at(e, i - 1) != ' ')) e->it[i].up = 1;             /* 2nd */
        if((i == 1 || (i == 2 && (e->step & 0x3f) == WK_NOTE)) && c == '.' && at(e, 0) >= '1' && at(e, 0) <= '9' && at(e, i - 1) >= '0' && at(e, i - 1) <= '9' && at(e, i + 1) == ' ') for(int j = 0; j <= i + 1; j++) e->it[j].up = 1;       /* 1. Number the ..., 10. */
        if((c == '-' || c == '/') && i && e->it[i - 1].up && i + 1 < e->n && e->it[i + 1].up && at(e, i - 1) != ' ') e->it[i].up = 1;
        if(c == ' ' && i && e->it[i - 1].up) e->it[i].up = 1;
    }
    for(int i = e->n - 2; i >= 0; i--) if(at(e, i) == ' ' && e->it[i + 1].up) e->it[i].up = 1;
    for(int i = 0; i + 2 < e->n; i++) if(at(e, i) == '(' && (!i || at(e, i - 1) == ' ') && e->it[i + 1].up && letter(at(e, i + 1))) {       /* (sample mean): the words' own brackets */
        int k = i + 1, d = 1;
        for(; k < e->n && d; k++) d += (at(e, k) == '(') - (at(e, k) == ')');
        if(!d && e->it[k - 2].up) e->it[i].up = e->it[k - 1].up = 1;
    }
    return true;
}
/* what is behind a number at a row's end is upright: 39.2 N, 16 m/s, 0.05 (3 s.f.) */
static char const *const unit[] = { "N", "m", "s", "J", "W", "kg", "m/s", "m/s\xe5\xc2", "Nm", "N m", "kW", "kJ", "cm", "km", "km/h", "N s", "Ns", "Pa", "Hz", "kHz", "MHz", "V", "A", "C", "K", "mA", "kV", "eV", "T", "h", "g", "mol", "ms", "mm", "nm", "dm", "(3 s.f.)", "(4 s.f.)", "(2 s.f.)", "(5 s.f.)", "(2 d.p.)", "(3 d.p.)" };
static void mark_units(expr_t *e, int end)
{
    /* in a sentence: "0 to 4 s: ...", "10 m/s at the start" */
    bool words = false;
    for(int i = 0; i < end; i++) words |= e->it[i].up && letter(at(e, i));
    for(int i = 1; i + 2 < end && words; i++) {
        if(at(e, i) != ' ' || !(at(e, i - 1) >= '0' && at(e, i - 1) <= '9') || e->it[i + 1].up) continue;
        char t[10];
        int n = 0, k = i + 1;
        for(; k < end && n < 8 && at(e, k) && at(e, k) != ' ' && at(e, k) != ':' && at(e, k) != ','; k++) {
            if(at(e, k) >= 0x100) t[n++] = (char)(at(e, k) >> 8);
            t[n++] = (char)at(e, k);
        }
        t[n] = 0;
        if(k == end || (at(e, k) == ' ' && !(k + 1 < end && (e->it[k + 1].up || at(e, k + 1) == '(')))) continue;
        for(unsigned u = 0; u < sizeof unit / sizeof *unit; u++) if(!strcmp(t, unit[u])) for(int j = i; j < k; j++) e->it[j].up = 1;
    }
    /* 4500 Hz = 4.5 kHz, 36 km h⁻¹ = 10 m s⁻¹, 0.758 (3 s.f.), ... wherever it stands */
    for(int i = 1; i + 1 < end; i++) {
        if(!(at(e, i - 1) >= '0' && at(e, i - 1) <= '9')) continue;
        int k = i + (at(e, i) == ' ');
        if(at(e, k) == '(' && at(e, k + 1) >= '1' && at(e, k + 1) <= '9' && at(e, k + 2) == ' ' && at(e, k + 4) == '.' && at(e, k + 6) == '.' && at(e, k + 7) == ')') {
            if(k == i) { cursor_t at_ = { e, i }; m2_insert_char(&at_, ' '); k++; end++; }
            for(int j = i; j < k + 8; j++) e->it[j].up = 1;
            continue;
        }
        while(at(e, i) == ' ') {
            char t[6];
            int n = 0, signs;
            for(k = i + 1; k < end && n < 5 && at(e, k) < 0x80 && letter(at(e, k)); k++) t[n++] = (char)at(e, k);
            t[n] = 0;
            for(signs = k; k < end && at(e, k) >= 0xE5C0 && at(e, k) <= 0xE5DF; ) k++;
            bool const stop = k >= end || (at(e, k) && strchr(k == signs ? "=,:;)" : "=,:;) ", at(e, k) < 0x80 ? at(e, k) : 'x')) || (at(e, k) == ' ' && (at(e, k + 1) == '=' || at(e, k + 1) == '(' || (letter(at(e, k + 1)) && at(e, k + 1) < 0x80)));
            bool known = false;
            for(unsigned u = 0; u < sizeof unit / sizeof *unit && n && stop; u++) known |= !strcmp(t, unit[u]);
            if(!known) break;
            for(int j = i; j < k; j++) e->it[j].up = 1;
            i = k;
        }
    }
    /* (from the longest: "N m" has a space of its own) */
    for(int i = end > 11 ? end - 11 : 1; i < end - 1; i++) {
        int const c = at(e, i);
        if(c != ' ' && at(e, i + 1) != '(') continue;
        if(at(e, i - 1) == '=' || at(e, i - 1) == '+' || at(e, i - 1) == '-') continue;
        char t[14];
        int n = 0, k = i + 1;
        for(; k < end && n < 11 && at(e, k); k++) {
            if(at(e, k) >= 0x100) t[n++] = (char)(at(e, k) >> 8);
            t[n++] = (char)at(e, k);
        }
        if(k < end) continue;
        t[n] = 0;
        for(unsigned u = 0; u < sizeof unit / sizeof *unit; u++) if(!strcmp(t, unit[u])) {
            if(c != ' ') { cursor_t at_ = { e, i + 1 }; m2_insert_char(&at_, ' '); i++; end++; }
            for(int j = i; j < end; j++) e->it[j].up = 1;
            if(at(e, i + 1) == '(') mark_units(e, i);       /* 2.39 m (3 s.f.) */
            return;
        }
    }
}
bool work_fact(char const *l)              /* a label that says what a value is, not what is done: no step of its own */
{
    static char const *const w[] = { "Holds", "Fails", "Domain", "Interval", "Set notation", "In set notation", "Discriminant", "Turning point:", "Coefficient", "Quotient", "Remainder", "Radius",
        "Centre", "Top:", "Bottom:", "x:", "y:", "A:", "B:", "Solution", "Exactly one", "Value", "Point", "Median", "Rejected", "In decimals", "As a decimal", "In the ", "None", "Singular", "Term",
        "Not ", "Modulus:", "Area", "Given", "Gives", "Found num", "Check n", "Neither", "Only ", "Claim", "Root:", "Roots:", "Root (", "Grows", "Exact", "No ", "n is", "The value", "The total",
        "The target", "Taken", "To solve it", "Less than", "Least", "Greatest", "Smallest", "Outside", "Independent", "Every ", "For ", "Rectangles", "Printed", "Concentration", "This can" };
    for(unsigned i = 0; i < sizeof w / sizeof *w; i++) if(!strncmp(l, w[i], strlen(w[i]))) return true;
    return (*l >= 'a' && *l <= 'z' && strncmp(l, "nth", 3)) || (*l >= '0' && *l <= '9') || strstr(l, " is ") || strstr(l, " are ");      /* (a sentence; "1. Mean 3" of a list) */
}
static int part_letter(expr_t const *e)      /* "(a) Differentiate": a part of the question; how long "(a)" is, 0: none */
{
    int k = 1;
    while(k < 5 && at(e, k) >= 'a' && at(e, k) <= 'z') k++;
    return at(e, 0) == '(' && k > 1 && at(e, k) == ')' && at(e, k + 1) == ' ' ? k + 1 : 0;
}
/* the marks of a row that nobody gave any: a name before a ":", words, or maths alone */
void work_kind(expr_t *e)
{
    if(e->step & 0x3f) return;
    int const end = e->step & WK_END;
    int const part = part_letter(e);
    bool rate = false, value = false;
    if(part) {                              /* "(a) dV/dr =", "(b) P(A)": what its lines are of */
        for(int i = part; i + 1 < e->n; i++) value |= at(e, i) == '=' || at(e, i) == '<' || at(e, i) == '>' || at(e, i) == 0x10 || at(e, i) == 0x12;
        rate = !value;
        while(rate && e->n > part + 1 && (at(e, e->n - 1) == '=' || at(e, e->n - 1) == ' ')) m2_delete_range(e, e->n - 1, e->n);
        for(int i = 0; i <= part && i < e->n; i++) e->it[i].up = 1;
    }
    bool const words = mark_words(e) || rate;
    int colon = -1, eq = -1, letters = 0;
    for(int i = 0; i < e->n && colon < 0; i++) {
        if(at(e, i) == '=' && eq < 0) eq = i;
        if(at(e, i) == ':' && e->it[i].up && (i + 1 == e->n || at(e, i + 1) == ' ')) colon = i;
        else letters += e->it[i].up && letter(at(e, i));
    }
    char name[24];
    int k = 0;
    for(; k < e->n && k < 23 && at(e, k) < 0x80; k++) name[k] = (char)at(e, k);
    name[k] = 0;
    int more = 0;                           /* "Ordinates: 5, Strips: 4": facts, one line */
    for(int i = colon + 1; colon > 0 && i < e->n; i++) more += at(e, i) == ',' && more == 0 ? 1 : at(e, i) == ':' && at(e, i + 1) == ' ' && more == 1 ? 2 : 0;
    if(more > 1 && colon < 16) e->step = WK_NOTE;
    else if(part && words && (!value || colon > 0) && e->n < 250) { e->step = WK_STEP; e->lab = (uint8_t)(colon > 0 ? colon : e->n); }
    else if(words && colon > 0 && colon < 250 && letters > 2 && eq < 0 && !work_fact(name) && !(at(e, e->n - 1) == 's' && at(e, e->n - 2) == 'i' && at(e, e->n - 3) == ' ')) { e->step = WK_STEP; e->lab = (uint8_t)colon; }
    else e->step = words || !e->n ? WK_NOTE : WK_LINE;
    e->step |= (uint8_t)end;
}

static int plain_kind(expr_t const *e)      /* what a row without marks will be, near enough: a sentence or a line */
{
    if(e->step & 0x3f) return e->step & 0x3f;
    int run = 0;
    for(int i = 0; i < e->n; i++) { run = at(e, i) >= 'a' && at(e, i) <= 'z' ? run + 1 : 0; if(run > 3) return WK_NOTE; }
    return WK_LINE;
}
void work_names(expr_t *const *row, int n)
{
    for(int i = 0; i + 1 < n; i++) {
        expr_t *e = row[i];
        if(((e->step & 0x3f) && (e->step & 0x3f) != WK_NOTE) || e->step & (WK_END | WK_SET) || e->n < 5 || e->n > (lang_cur ? 60 : 44)) continue;
        if(!(((at(e, 0) >= 'A' && at(e, 0) <= 'Z') || (lang_cur && at(e, 0) >= 'a' && at(e, 0) <= 'z')) &&       /* (Dutch: abc-formule) */ at(e, 1) >= 'a' && at(e, 2) >= 'a' && at(e, 2) < 0x100)) continue;
        bool plain = true;
        for(int k = 0; k < e->n && plain; k++) {
            int const c = at(e, k);
            plain = e->it[k].kind == IT_CHAR && c != ':' && c != '=' && c != '.' && c != '<' && c != '>' && c != 0x10 && c != 0x12 && c != '?' && c != 0xE69E;        /* ("Als x->0": no name) */
        }
        int const next = row[i + 1]->n ? plain_kind(row[i + 1]) : WK_NOTE;
        if(!plain || (next != WK_LINE && next != WK_LET && next != WK_ANS)) continue;
        e->step = WK_STEP;
        e->lab = (uint8_t)e->n;
        if(e->n > 15 && at(e, 0) == 'Q' && !e->rule) e->rule = at(e, 10) == 'f' ? WR_QUAD : 0;       /* Quadratic formula */
    }
}

//--- As it is read ----------------------------------------------------------------------------------------------------------

/* a fraction at the cursor */
static void put_frac(cursor_t *c, expr_t const *n, expr_t const *d)
{
    m2_insert_template(c, IT_FRAC);
    m2_insert_expr(c, n);
    m2_right(c);
    m2_insert_expr(c, d);
    m2_right(c);
}
static expr_t *of_text(char const *s)
{
    expr_t *e = m2_new(NULL, 0, false);
    cursor_t c = { e, 0 };
    if(e) m2_insert_string(&c, s);
    return e;
}
static bool is_sum(expr_t const *e)         /* two terms or more: in brackets behind a ∫, Σ or d/dx */
{
    int deep = 0;
    for(int i = 0; i < e->n; i++) {
        int const c = at(e, i);
        deep += m2_opens(c) - (c == ')');
        if(!deep && i && (c == '+' || c == 0x99 || c == 0x87 || c == '-')) return true;
    }
    return false;
}
static void put_term(cursor_t *c, expr_t const *a)
{
    bool const br = is_sum(a);
    if(br) m2_insert_char(c, '(');
    m2_insert_expr(c, a);
    if(br) m2_insert_char(c, ')');
}
static bool rate_letter(int c) { return (letter(c) && c < 0x100) || c == 0x90 || c == 0xE647; }
/* dy/dx typed as letters from item i on: how many items it is, 0: it isn't */
static int typed_rate(expr_t const *e, int i, int *top)
{
    int k = i;
    if(at(e, k++) != 'd') return 0;
    if(at(e, k) == 0xE5C2) k++;
    if(!rate_letter(at(e, k++)) || at(e, k) != '/') return 0;
    *top = k++;
    if(at(e, k++) != 'd' || !rate_letter(at(e, k++))) return 0;
    if(at(e, k) == 0xE5C2) k++;
    return k - i;
}
/* ((x+1)) over ..., ln(|x|): brackets that a fraction's bar or the |..| make needless */
static void bare(expr_t *e)
{
    int deep = 0;
    if(e->n < 3 || at(e, 0) != '(' || at(e, e->n - 1) != ')') return;
    for(int i = 0; i < e->n; i++) { deep += m2_opens(at(e, i)) - (at(e, i) == ')'); if(!deep && i + 1 < e->n) return; }
    m2_delete_range(e, e->n - 1, e->n);
    m2_delete_range(e, 0, 1);
}
static void no_brackets(expr_t *e)
{
    for(int i = 0; i < e->n; i++) {
        item_t *it = &e->it[i];
        if(it->kind == IT_FRAC || it->kind == IT_POW) { if(it->a) bare(it->a); if(it->b) bare(it->b); }       /* x^(-3) is raised: it needs none */
        if(it->kind == IT_ABS && i > 2 && at(e, i - 1) == '(' && at(e, i + 1) == ')' && at(e, i - 2) == 'n' && at(e, i - 3) == 'l') {
            m2_delete_range(e, i + 1, i + 2); m2_delete_range(e, i - 1, i);
            i--;
        }
        else if(it->kind == IT_ABS && i && at(e, i - 1) == TOK_LN && at(e, i + 1) == ')') {        /* ln(|x|): ln|x| */
            m2_delete_range(e, i + 1, i + 2); m2_delete_range(e, i - 1, i);
            cursor_t c = { e, i - 1 };
            m2_insert_char(&c, 'l'); m2_insert_char(&c, 'n');
            i++;
        }
        it = &e->it[i];
        if(it->kind == IT_CHAR) continue;
        if(it->a) no_brackets(it->a);
        if(it->b) no_brackets(it->b);
        if(it->c) no_brackets(it->c);
        if(it->kind == IT_GRID) for(int k = 0; k < (it->code >> 8) * (it->code & 255); k++) no_brackets(m2_grid_cell(it, k));
    }
}
/* integrals, sums, d/dx and limits as print has them: the sign, then what it is of */
static void as_read(expr_t *e)
{
    for(int i = 0; i < e->n; i++) {
        item_t const it = e->it[i];
        cursor_t c = { e, i + 1 };
        int top;
        switch(it.kind) {
        case IT_CHAR:
            if(it.up) continue;
            if(it.code >= 0xD000 && it.code < 0xE000) { e->it[i].up = 1; continue; }       /* a unit: km/h */
            if(it.code == 0xE6BB) m2_insert_ends(&c, ND_INT, NULL, NULL, NULL);
            else if(it.code == 'H' && !(i && letter(at(e, i - 1))) && (at(e, i + 1) == '0' || at(e, i + 1) == '1') && (i + 2 == e->n || at(e, i + 2) == ' ' || at(e, i + 2) == ':' || at(e, i + 2) == ',')) {
                char const n[2] = { (char)at(e, i + 1), 0 };        /* the hypotheses: H₀ */
                expr_t *a = of_text(n);
                c.pos = i + 2;
                if(a) { m2_insert_note(&c, ND_SUB, a); m2_delete_range(e, i + 1, i + 2); m2_free(a); }
                i++;
                continue;
            }
            else if(it.code == 0x1C && i) {         /* 5C2: the two under each other in brackets */
                int a = i, b = i + 1;
                while(a && at(e, a - 1) >= '0' && at(e, a - 1) <= '9') a--;
                if(a == i && letter(at(e, a - 1))) a--;
                while(at(e, b) >= '0' && at(e, b) <= '9') b++;
                if(b == i + 1 && letter(at(e, b))) b++;
                expr_t *top_ = m2_copy_range(e, a, i), *low = m2_copy_range(e, i + 1, b), *in = m2_new(NULL, 0, false);
                if(top_ && low && in && a < i && b > i + 1) {
                    cursor_t g = { in, 0 };
                    m2_insert_grid(&g, 2, 1);
                    cursor_t u = { m2_grid_cell(&in->it[0], 0), 0 }, d = { m2_grid_cell(&in->it[0], 1), 0 };
                    m2_insert_expr(&u, top_); m2_insert_expr(&d, low);
                    c.pos = b;
                    m2_insert_note(&c, ND_COL, in);
                    m2_delete_range(e, a, b);
                    i = a;
                }
                m2_free(top_); m2_free(low); m2_free(in);
                continue;
            }
            else if(it.code == 0xE5CA && i) {        /* tan⁻¹ */
                m2_insert_pow(&c, "-1");
                m2_delete_range(e, i, i + 1);
                continue;
            }
            else if(it.code == '^' && i) {  /* ax^n as characters */
                int k = i + 1, deep = 0;
                if(at(e, k) == 0xE6BB) { while(k < e->n && at(e, k) != '=' && !(at(e, k) == ' ' && at(e, k + 1) == '=')) k++; }        /* e^∫Pdx */
                else if(m2_opens(at(e, k))) { do { deep += m2_opens(at(e, k)) - (at(e, k) == ')'); k++; } while(deep && k < e->n); if(deep) continue; }
                else { if(at(e, k) == '-' || at(e, k) == 0x87) k++; if(letter(at(e, k)) || at(e, k) == 0x90) k++; else while((at(e, k) >= '0' && at(e, k) <= '9') || (at(e, k) == '.' && at(e, k + 1) >= '0' && at(e, k + 1) <= '9')) k++; }
                expr_t *a = k > i + 1 ? m2_copy_range(e, i + 1, k) : NULL;
                if(!a) continue;
                c.pos = k;
                bare(a);
                if(ts >= 0) as_read(a);
                m2_insert_template(&c, IT_POW);
                m2_insert_expr(&c, a);
                m2_free(a);
                m2_delete_range(e, i, k);
                continue;
            }
            else if(it.code == 0x86) {      /* √(3²+4²), √21 as characters: a root */
                int k = i + 1, deep = 0;
                if(m2_opens(at(e, k))) { do { deep += m2_opens(at(e, k)) - (at(e, k) == ')'); k++; } while(deep && k < e->n); if(deep) continue; }
                else if(letter(at(e, k)) && letter(at(e, k + 1)) && letter(at(e, k + 2)) && m2_opens(at(e, k + 3))) {        /* √Var(X) */
                    k += 3;
                    do { deep += m2_opens(at(e, k)) - (at(e, k) == ')'); k++; } while(deep && k < e->n);
                    if(deep) continue;
                }
                else if(k < e->n && e->it[k].up && letter(at(e, k))) while(k < e->n && e->it[k].up && letter(at(e, k))) k++;        /* √variance */
                else { while((at(e, k) >= '0' && at(e, k) <= '9') || at(e, k) == '.') k++; if(k == i + 1 && (letter(at(e, k)) || at(e, k) == 0x90)) k++; }
                if(k == i + 1) continue;
                expr_t *a = m2_copy_range(e, i + 1, k);
                c.pos = k;
                if(a) { bare(a); m2_insert_template(&c, IT_SQRT); m2_insert_expr(&c, a); m2_free(a); }
                m2_delete_range(e, i, k);
                if(e->it[i].a) as_read(e->it[i].a);
                continue;
            }
            else if(it.code == 'd' && at(e, i + 1) == '/' && at(e, i + 2) == 'd' && rate_letter(at(e, i + 3)) && m2_opens(at(e, i + 4))) {         /* d/dx(...) */
                expr_t *a = of_text("d"), *b = m2_copy_range(e, i + 2, i + 4);
                c.pos = i + 4;
                if(a && b) put_frac(&c, a, b);
                m2_free(a); m2_free(b);
                m2_delete_range(e, i, i + 4);
                continue;
            }
            else if(it.code == 'd' && (!i || !letter(at(e, i - 1)) || (at(e, i + 1) == 0xE5C2 && (i < 2 || !letter(at(e, i - 2)))))) {       /* (m d²x/dt² too) */
                int const n = typed_rate(e, i, &top);
                if(!n) continue;
                expr_t *a = m2_copy_range(e, i, top), *b = m2_copy_range(e, top + 1, i + n);
                c.pos = i + n;
                if(a && b) put_frac(&c, a, b);
                m2_free(a); m2_free(b);
                m2_delete_range(e, i, i + n);
                continue;
            }
            else continue;
            break;
        case IT_INTEG: {
            m2_insert_ends(&c, ND_INT, NULL, it.b, it.c);
            put_term(&c, it.a);
            m2_insert_char(&c, 'd');
            if(it.d && it.d->n) m2_insert_expr(&c, it.d); else m2_insert_char(&c, 0x90);
            break; }
        case IT_DERIV: {
            expr_t *n = of_text("d"), *d = of_text("d");
            cursor_t dc = { d, 1 };
            if(d) { if(it.d && it.d->n) m2_insert_expr(&dc, it.d); else m2_insert_char(&dc, 0x90); }
            if(it.code > 1) {
                char const p[2] = { (char)('0' + it.code), 0 };
                cursor_t nc = { n, 1 };
                m2_insert_pow(&nc, p); m2_insert_pow(&dc, p);
            }
            put_frac(&c, n, d);
            m2_free(n); m2_free(d);
            m2_insert_char(&c, '('); m2_insert_expr(&c, it.a); m2_insert_char(&c, ')');
            if(it.b && it.b->n) {
                expr_t *s = of_text("\x90=");
                cursor_t sc = { s, 2 };
                m2_insert_expr(&sc, it.b);
                m2_insert_note(&c, ND_SUB, s);
                m2_free(s);
            }
            break; }
        case IT_SUM: {
            expr_t *lo = m2_copy(it.b, NULL, 0);
            if(lo && it.c) { cursor_t l = { lo, lo->n }; m2_insert_char(&l, '='); m2_insert_expr(&l, it.c); }
            m2_insert_ends(&c, it.code == 1 ? ND_PROD : ND_SUM, NULL, lo, it.d);
            m2_free(lo);
            put_term(&c, it.a);
            break; }
        case IT_LIM: {
            expr_t *lo = m2_copy(it.b, NULL, 0);
            if(lo) { cursor_t l = { lo, lo->n }; m2_insert_string(&l, "\xe6\x9e"); m2_insert_expr(&l, it.c); }
            m2_insert_note(&c, ND_LIM, lo);
            m2_free(lo);
            put_term(&c, it.a);
            break; }
        case IT_MIXED:
            m2_insert_expr(&c, it.a);
            put_frac(&c, it.b, it.c);
            break;
        default:
            if(it.a) as_read(it.a);
            if(it.b) as_read(it.b);
            if(it.c) as_read(it.c);
            if(it.d) as_read(it.d);
            continue;
        }
        m2_delete_range(e, i, i + 1);       /* (what it became is looked at next: an integral of a sum of integrals) */
        i--;
        if(e->it[i + 1].kind == IT_NOTE || e->it[i + 1].kind == IT_FRAC) {          /* the new sign: its slots */
            item_t const n = e->it[++i];
            if(n.a) as_read(n.a);
            if(n.b) as_read(n.b);
            if(n.c) as_read(n.c);
        }
    }
}
/* (a) in front of a step's name is upright like it */
static void part_up(expr_t *name)
{
    int const n = part_letter(name);
    for(int i = 0; n && i <= n; i++) name->it[i].up = 1;
}
/* a word and the sign behind it have a space between them: "From = 0" */
static void unit_space(expr_t *e)           /* 9000 Hz = 9 kHz */
{
    for(int i = 1; ts >= 0 && i + 1 < e->n; i++) if(at(e, i) == '=' && !e->it[i].up && e->it[i - 1].up && at(e, i - 1) != ' ') {
        cursor_t at_ = { e, i };
        m2_insert_char(&at_, ' ');
        if(i < e->lab) e->lab++;
        e->it[i++].up = 1;
    }
}
static void word_space(expr_t *e)
{
    if(ts < 0) return;                      /* (Casio's letters: spaced as the row is written) */
    for(int i = 1; i < e->n; i++) {
        int const c = at(e, i), p = at(e, i - 1);
        /* a sign between a word and maths is drawn with the maths, which has nothing on its other side: "1 - variance", "mean ÷ p" */
        bool const sign = !e->it[i].up && (c == 0xB9 || c == 0xA9 || c == '+' || c == 0x99 || c == 0x87 || c == '-'), was = !e->it[i - 1].up && (p == 0xB9 || p == 0xA9 || p == '+');      /* ("below -i": a minus sign with nothing behind it is the number's own) */
        if((sign && !e->it[i - 1].up && p != '(' && p != '=' && p != ' ' && p != ',' && i + 1 < e->n && e->it[i + 1].up && letter(at(e, i + 1))) || (was && i > 2 && !(p == '+' && (i < 5 || at(e, i - 5) == ' ' || i == 4)) && at(e, i - 2) == ' ' && e->it[i - 2].up && e->it[i - 3].up && !e->it[i].up && c != ' ')) {
            cursor_t at_ = { e, i };
            m2_insert_char(&at_, ' ');
            e->it[i].up = 1;
            if(sign) i++;
            continue;
        }
        if(sign && c != '+' && e->it[i - 1].up && letter(p) && i + 1 < e->n && !e->it[i + 1].up && at(e, i + 1) != ' ' && at(e, i + 1) != ')') {      /* "Med - Q1", as "Q3 - Med" */
            for(int k = 0; k < 2; k++) {
                cursor_t at_ = { e, i + 2 * k };
                m2_insert_char(&at_, ' ');
                e->it[i + 2 * k].up = 1;
            }
            i += 2;
            continue;
        }
        if(e->it[i - 1].up && letter(p) && !e->it[i].up && (e->it[i].kind == IT_SQRT || e->it[i].kind == IT_FRAC || e->it[i].kind == IT_ABS || c == 0x90 || (c == '(' && i > 1 && e->it[i - 2].up) || (letter(c) && c != '\''))) {      /* log of x */
            cursor_t at_ = { e, i };
            m2_insert_char(&at_, ' ');
            e->it[i].up = 1;
            continue;
        }
        if(!e->it[i - 1].up && e->it[i].up && c < 0x100 && letter(c) && (p == '=' || p == '<' || p == '>' || p == '+' || p == 0xA9 || p == 0xB9 || p == 0x99 || p == 0x87 || p == '-')) {}       /* "n = gradient" */
        else if(e->it[i].up || !e->it[i - 1].up || !letter(p) || !(c == '=' || c == '+' || c == 0xB9 || c == '<' || c == '>' || c == 0x10 || c == 0x12)) continue;
        cursor_t at_ = { e, i };
        m2_insert_char(&at_, ' ');
        e->it[i].up = 1;
    }
}
/* lists come as {1,2}: solutions are "x = 1 or x = 2", a list behind its name has no brackets, a vector or a point has ( ). A set {x: x > 2} stays */
static int closing(expr_t const *e, int i, int *commas)
{
    int deep = 0;
    *commas = 0;
    for(int k = i; k < e->n; k++) {
        int const c = at(e, k);
        if(c == '{' || m2_opens(c)) deep++;
        else if((c == '}' || c == ')') && !--deep) return k;
        else if(c == ',' && deep == 1) ++*commas;
        else if(c == ':' || c == '<' || c == '>' || c == 0x10 || c == 0x12 || c == '{') return -1;
    }
    return -1;
}
static void bars(expr_t *e)                  /* abs(2x-1): |2x-1| */
{
    for(int i = 0; i + 4 < e->n; i++) {
        if(at(e, i) != 'a' || at(e, i + 1) != 'b' || at(e, i + 2) != 's' || at(e, i + 3) != '(' || (i && letter(at(e, i - 1)))) continue;
        int to = i + 4, deep = 1;
        for(; to < e->n && deep; to++) deep += m2_opens(at(e, to)) - (at(e, to) == ')');
        expr_t *in = deep ? NULL : m2_copy_range(e, i + 4, to - 1);
        if(!in) continue;
        cursor_t c = { e, to };
        m2_insert_template(&c, IT_ABS);
        m2_insert_expr(&c, in);
        m2_free(in);
        m2_delete_range(e, i, to);
    }
}
static void raised_fraction(expr_t *e)       /* 4/x typed, then ^3: (4/x)^3 */
{
    for(int i = 1; i < e->n; i++) if(e->it[i].kind == IT_POW && e->it[i - 1].kind == IT_FRAC) {
        cursor_t c = { e, i };
        m2_insert_char(&c, ')');
        c.pos = i - 1;
        m2_insert_char(&c, '(');
        i += 2;
    }
}
void put_or(cursor_t *c)
{
    static char const or_[LANG_COUNT][6] = { " or ", " ou ", " o ", " ou ", " o ", " of " };
    for(char const *o = or_[lang_cur]; *o; o++) m2_insert_char(c, (uint8_t)*o);        /* (m2_insert_string would make "van" of Dutch "of") */
}
static void lists(expr_t *e)
{
    static char const *const many[] = { "alues", "oots", "ordinates", "olutions", "erms", "aths", "alue", "ata", "equence" };
    for(int i = 0; i < e->n; i++) {
        int commas;
        item_t const *const it = &e->it[i];
        if(it->kind == IT_GRID || it->kind == IT_NOTE) continue;
        if(it->kind != IT_CHAR) { if(it->a) lists(it->a); if(it->b) lists(it->b); if(it->c) lists(it->c); if(it->d) lists(it->d); continue; }
        bool const round = at(e, i) == '(' && i && (at(e, i - 1) == ':' || at(e, i - 1) == '=' || at(e, i - 1) == ' ');        /* the same list as an app has the CAS write it: Roots m=(1, 2) */
        int const to = at(e, i) == '{' || round ? closing(e, i, &commas) : -1;
        if(to < 0 || (round && !commas)) continue;
        int b = i, colon;
        while(b && at(e, b - 1) == ' ') b--;
        colon = b && (at(e, b - 1) == ':' || at(e, b - 1) == '=') ? b - 1 : 0;
        bool named = false;
        for(unsigned k = 0; k < sizeof many / sizeof *many && colon; k++) {
            int const l = (int)strlen(many[k]);
            bool same = colon >= l;
            for(int j = 0; j < l && same; j++) same = at(e, colon - l + j) == many[k][j];
            named |= same;
        }
        int v_ = b - 2;                     /* the letter in front of "= {" */
        while(v_ > 0 && at(e, v_) == ' ') v_--;
        int const var = v_ >= 0 && at(e, b - 1) == '=' ? at(e, v_) : 0;
        bool const alone = (var == 0x90 || var == 0xE647 || var == 't' || var == 'y' || var == 'Y') && to == e->n - 1 && (!v_ || at(e, v_ - 1) == ' ');
        if(v_ > 5 && at(e, v_ - 1) == ' ' && at(e, v_ - 2) == 's' && at(e, v_ - 3) == 't' && at(e, v_ - 4) == 'o') named = true;        /* Roots m = 1, 2 */
        if(round && !named && !(alone && (var == 0x90 || var == 0xE647))) continue;         /* (a point, a vector) */
        named |= at(e, i + 2) == '=';       /* {x=.., y=..} */
        named |= commas > 2;                /* (four numbers or more are no vector) */
        if(alone) {
            int deep = 0;
            m2_delete_range(e, to, to + 1);
            m2_delete_range(e, i, i + 1);
            for(int k = i; k < e->n; k++) {
                int const c = at(e, k);
                deep += (c == '{' || m2_opens(c)) - (c == '}' || c == ')');
                if(c != ',' || deep) continue;
                m2_delete_range(e, k, k + 1);
                while(at(e, k) == ' ') m2_delete_range(e, k, k + 1);
                cursor_t c_ = { e, k };
                put_or(&c_);
                m2_insert_char(&c_, (uint16_t)var); m2_insert_char(&c_, '=');
                k = c_.pos - 1;
            }
            return;
        }
        if(named || !commas) { m2_delete_range(e, to, to + 1); m2_delete_range(e, i, i + 1); i--; }
        else { e->it[i].code = '('; e->it[to].code = ')'; }
    }
}
/* + -3 is - 3, and - -3 is + 3; ×1, 1× and "+0" are left out by who writes a line (cas_steps.c) */
static bool tight(int c, bool line) { return line && (c == '(' || c == ')') ? true : c == '=' || c == '+' || c == '-' || c == 0x99 || c == 0x87 || c == '<' || c == '>' || c == 0x10 || c == 0x12 || c == 0xA9 || c == 0xB9; }
/* TeX puts its own room round a sign: a space typed there, or between a letter and a fraction, goes; one between two values stays */
static void no_spaces(expr_t *e, bool line)
{
    if(ts < 0) {                            /* (no room of its own round a sign: the row's spaces are needed) */
        while(e->n && at(e, 0) == ' ') m2_delete_range(e, 0, 1);
        while(e->n && at(e, e->n - 1) == ' ') m2_delete_range(e, e->n - 1, e->n);
        return;
    }
    for(int i = 0; i < e->n; i++) {
        if(at(e, i) != ' ' || e->it[i].up) continue;
        bool const edge = !i || i + 1 == e->n || at(e, i + 1) == ' ', odd = i && i + 1 < e->n && (e->it[i - 1].kind != IT_CHAR || e->it[i + 1].kind != IT_CHAR) && !(at(e, i - 1) == ',') && !(at(e, i + 1) == '(' && i + 2 < e->n && e->it[i + 2].up);
        if((i && e->it[i - 1].up) || (i + 1 < e->n && e->it[i + 1].up)) continue;
        if(edge || odd || tight(at(e, i - 1), line) || tight(at(e, i + 1), line)) { m2_delete_range(e, i, i + 1); i--; }
    }
}
/* sin(x)² is printed sin²(x), as the rules beside it are */
static void fn_powers(expr_t *e)
{
    static char const *const fn[] = { "cosech", "cosec", "sinh", "cosh", "tanh", "sech", "coth", "sin", "cos", "tan", "sec", "cot" };
    for(int i = 3; i < e->n; i++) {
        item_t const *it = &e->it[i];
        int const c = at(e, i);
        if(at(e, i - 1) != ')' || !(c == 0xE5C2 || c == 0xE5C3 || (it->kind == IT_POW && it->a && it->a->n == 1 && at(it->a, 0) >= '2' && at(it->a, 0) <= '9'))) continue;
        int a = i - 1, deep = 0, l = 0;
        for(; a >= 0; a--) { deep += at(e, a) == ')' ? 1 : at(e, a) == '(' || m2_opens(at(e, a)) ? -1 : 0; if(!deep) break; }
        if(a < 0) continue;
        char name[12] = "";                 /* "sin(" is one item, or letters and a bracket */
        bool const whole = at(e, a) >= TOK_BASE;
        if(whole) { snprintf(name, sizeof name, "%s", m2_token_text((uint16_t)at(e, a))); l = (int)strlen(name) - 1; if(l < 0) continue; name[l] = 0; }
        else { while(l < a && l < 8 && letter(at(e, a - l - 1))) l++; for(int k = 0; k < l; k++) name[k] = (char)at(e, a - l + k); name[l] = 0; }
        bool is = false;
        for(unsigned k = 0; k < sizeof fn / sizeof *fn; k++) is |= !strcmp(fn[k], name);
        if(!is) continue;
        expr_t *p = m2_copy_range(e, i, i + 1);
        if(!p) continue;
        m2_delete_range(e, i, i + 1);
        cursor_t at_ = { e, a };
        if(whole) { m2_delete_range(e, a, a + 1); for(int k = 0; k < l; k++) m2_insert_char(&at_, (uint16_t)name[k]); m2_insert_expr(&at_, p); m2_insert_char(&at_, '('); }
        else m2_insert_expr(&at_, p);
        m2_free(p);
    }
}
static void tidy(expr_t *e)
{
    fn_powers(e);
    for(int i = 0; i < e->n; i++) {
        item_t *it = &e->it[i];
        int const c = at(e, i), d = at(e, i + 1);
        if(!i && (c == '-' || c == 0x87 || c == 0x99) && d == '0' && (at(e, 2) == ' ' || at(e, 2) == '=')) m2_delete_range(e, 0, 1);         /* -0 */
        else if(c == '+' && (d == 0x87 || d == 0x99 || d == '-')) m2_delete_range(e, i, i + 1);
        else if((c == 0x99 || c == '-') && i && !it->up && (d == 0x87 || d == '-')) { it->code = '+'; m2_delete_range(e, i + 1, i + 2); }
        else if(c == '(' && at(e, i + 2) == ')' && (at(e, i + 3) == 0xE5C2 || at(e, i + 3) == 0xE5C3) && (letter(d) || d == 0x90) && !(i && (letter(at(e, i - 1)) || at(e, i - 1) == 0x90 || at(e, i - 1) >= TOK_BASE))) { m2_delete_range(e, i + 2, i + 3); m2_delete_range(e, i, i + 1); }       /* (n)² */
        if(i >= e->n) break;
        it = &e->it[i];
        if(it->kind == IT_CHAR) continue;
        if(it->a) tidy(it->a);
        if(it->b) tidy(it->b);
        if(it->c) tidy(it->c);
    }
}
/* "[x²] from 0 to 2": the ends on the bracket */
static void bracket_ends(expr_t *e)
{
    int a = 0, b, deep = 0;
    while(a < e->n && at(e, a) != '[') a++;
    for(b = a; b < e->n; b++) { deep += at(e, b) == '['; if(at(e, b) == ']' && !--deep) break; }
    static char const from[] = " from ", to[] = " to ";
    int f = b + 1, t;
    if(b >= e->n) return;
    for(int k = 0; k < 6; k++) if(at(e, f + k) != from[k]) return;
    for(t = f + 6; t < e->n; t++) { int k = 0; while(k < 4 && at(e, t + k) == to[k]) k++; if(k == 4) break; }
    int end = t + 4;
    while(end < e->n && at(e, end) != ' ' && at(e, end) != '=') end++;
    if(t >= e->n || end == t + 4) return;
    expr_t *in = m2_copy_range(e, a + 1, b), *lo = m2_copy_range(e, f + 6, t), *hi = m2_copy_range(e, t + 4, end);
    cursor_t c = { e, end };
    if(in && lo && hi) { m2_insert_ends(&c, ND_ENDS, in, lo, hi); m2_delete_range(e, a, end); }
    m2_free(in); m2_free(lo); m2_free(hi);
}
/* "Area: Area = ...": said once */
static void once(expr_t *e)
{
    int k = 0;
    while(k < e->n && at(e, k) != ':') k++;
    if(k < 3 || k > 12 || at(e, k + 1) != ' ' || (e->step & 0x3f) == WK_STEP || (e->step & 0x3f) == WK_LET) return;
    for(int i = 0; i < k; i++) if(at(e, i) != at(e, k + 2 + i)) return;
    if(at(e, 2 * k + 2) == ' ' || at(e, 2 * k + 2) == '=') m2_delete_range(e, 0, k + 2);
}
/* V210FORMALL: (52 - 50) ÷ 4 is a fraction with a bar, as anyone writes it. What ÷ takes on each side is its bracket or the run of letters, numbers and
   powers that touches it; a word, a unit, or a sum of two ÷ stays as it is */
static bool in_run(expr_t const *e, int i)
{
    int const c = at(e, i), k = e->it[i].kind;
    if(e->it[i].up) return false;
    if(k != IT_CHAR) return k == IT_POW || k == IT_SQRT || k == IT_NROOT || k == IT_ABS || k == IT_FRAC || k == IT_NOTE;
    return (c >= '0' && c <= '9') || c == '.' || letter(c) || c == 0x86 || c == 0x90 || c == 0xD0 || (c >= 0xE5C0 && c <= 0xE5C9) || (c >= 0xE5D0 && c <= 0xE5D9) || (c >= 0xE640 && c < 0xE65A);
}
static void over(expr_t *e)
{
    for(int i = 1; i + 1 < e->n; i++) {
        bool const flat = at(e, i) == '/';                  /* h/2 (first + last + ...), 0.25/2(0+1+...): only the number is under it */
        if((at(e, i) != 0xB9 && !flat) || e->it[i].up) continue;
        int a = i, b = i + 1, deep = 0;
        if(flat) {
            while(b < e->n && at(e, b) >= '0' && at(e, b) <= '9') b++;
            if(b == i + 1 || !(at(e, b) == '(' || (at(e, b) == ' ' && at(e, b + 1) == '(')) || !in_run(e, i - 1)) continue;
            b = i + 1;
        }
        while(a > 0 && at(e, a - 1) == ' ') a--;
        while(b < e->n && at(e, b) == ' ') b++;
        int const a1 = a, b0 = b;
        for(bool on = true; on && a > 0; ) {
            if(at(e, a - 1) == ')') {
                int k = a - 1;
                for(deep = 0; k >= 0; k--) { deep += (at(e, k) == ')') - m2_opens(at(e, k)); if(!deep) break; }
                if(k < 0) break;
                a = k;
            }
            else if(in_run(e, a - 1)) a--;
            else on = false;
        }
        if(b < e->n && (at(e, b) == '-' || at(e, b) == 0x87)) b++;
        for(bool on = true; on && b < e->n; ) {
            if(flat && !(at(e, b) >= '0' && at(e, b) <= '9')) break;
            if(m2_opens(at(e, b))) {
                int k = b;
                for(deep = 0; k < e->n; k++) { deep += m2_opens(at(e, k)) - (at(e, k) == ')'); if(!deep) break; }
                if(k >= e->n) break;
                b = k + 1;
            }
            else if(in_run(e, b)) b++;
            else on = false;
        }
        int const before = a ? at(e, a - 1) : 0, after = b < e->n ? at(e, b) : 0;
        if(a == a1 || b == b0 || before == 0xB9 || after == 0xB9 || (after == ' ' && at(e, b + 1) == 0xB9)) continue;
        if(before == ' ' && a > 1 && ((at(e, a - 2) >= '0' && at(e, a - 2) <= '9') || e->it[a - 2].kind != IT_CHAR || at(e, a - 2) == ')')) continue;     /* 45 m ÷ 3 */
        if(before == ' ' && a > 1 && at(e, a - 2) == 0xB9) continue;
        expr_t *n = m2_copy_range(e, a, a1), *d = m2_copy_range(e, b0, b);
        if(n && d) {
            cursor_t c = { e, b };
            bare(n); bare(d);
            put_frac(&c, n, d);
            m2_delete_range(e, a, b);
            i = a;
        }
        if(n) m2_free(n);
        if(d) m2_free(d);
    }
}
static void ready_(expr_t *e)
{
    if(!e->lab) { once(e); bracket_ends(e); }
    if(!e->lab) no_brackets(e);
    work_kind(e);
    /* (the name keeps its length: only what is behind it changes) */
    int const tail = e->n - e->lab;
    int const was = e->n;
    (void)tail;
    if((e->step & 0x3f) == WK_STEP && e->lab) {
        expr_t *name = m2_copy_range(e, 0, e->lab), *rest = m2_copy_range(e, e->lab, was);
        if(name && rest) {
            while(rest->n && (at(rest, 0) == ':' || at(rest, 0) == ' ')) m2_delete_range(rest, 0, 1);
            mark_words(name);
            part_up(name);
            for(int i = 0; i < name->n; i++) {              /* "must be 0": a number that is a word of its own */
                int const c = at(name, i), a = i ? at(name, i - 1) : ' ', b = i + 1 < name->n ? at(name, i + 1) : ' ';
                if(c >= '0' && c <= '9' && (a == ' ' || (i && name->it[i - 1].up)) && (b == ' ' || b == ':' || (b >= '0' && b <= '9')) && (!i || name->it[i - 1].up)) name->it[i].up = 1;
            }
            no_brackets(rest);
            over(rest);
            as_read(name); tidy(rest); bool const said = mark_words(rest); as_read(rest); no_spaces(rest, !said); word_space(rest);
            m2_delete_range(e, 0, was);
            cursor_t c = { e, 0 };
            m2_insert_expr(&c, name);
            e->lab = (uint8_t)e->n;
            m2_insert_expr(&c, rest);
        }
        if(name) m2_free(name);
        if(rest) m2_free(rest);
    }
    else {
        int const k = e->step & 0x3f;
        if(k == WK_NOTE || k == WK_ANS) mark_words(e);
        if(!wv_flat) over(e);
        tidy(e); as_read(e);
        if(k == WK_LET && e->n && e->it[0].kind == IT_GRID) { for(int i = 0; i < (e->it[0].code >> 8) * (e->it[0].code & 255); i++) no_spaces(m2_grid_cell(&e->it[0], i), true); }
        else { no_spaces(e, k == WK_LINE); word_space(e); }
    }
    int const kind = e->step & 0x3f;
    if(kind != WK_LET && (kind != WK_STEP || e->lab < e->n)) { mark_units(e, e->n); unit_space(e); }
    /* "Area: integrate" on two lines: "Integrate" */
    if(kind == WK_STEP && e->lab + 1 < e->n && e->it[e->lab].up && e->it[e->lab + 1].up && at(e, e->lab) >= 'a' && at(e, e->lab) <= 'z' && at(e, e->lab + 1) >= 'a' && at(e, e->lab + 1) <= 'z') {
        e->it[e->lab].code -= 32;
        e->it[e->lab].up = 2;
    }
    /* "1/cos² = 1+tan²:" is a line by itself */
    while(kind == WK_LINE && e->n > 1 && (at(e, e->n - 1) == ':' || at(e, e->n - 1) == ' ')) m2_delete_range(e, e->n - 1, e->n);
    e->step |= WK_SET;
}
/* a sentence of nothing but words ("Every member has the same chance."), as most rows of a page of notes are: seen in one look, all of it upright.
   false: anything else, which goes the long way */
static bool plain_words(expr_t *e)
{
    if(lang_cur || e->lab || !e->n || ((e->step & 0x3f) && (e->step & 0x3f) != WK_NOTE)) return false;
    int i = 0;
    while(at(e, i) >= '0' && at(e, i) <= '9') i++;
    if(i && (i > 2 || at(e, i) != '.' || at(e, i + 1) != ' ' || at(e, 0) == '0')) return false;       /* 10. No indication ... */
    if(i) i += 2;
    bool const note = i || (e->step & 0x3f) == WK_NOTE;                              /* (else a colon is behind a step's name) */
    #define STOP(c) ((c) == ',' || (c) == '.' || (note && ((c) == ':' || (c) == ';')))
    for(int const i0 = i; i < e->n; ) {
        int c = at(e, i);
        if(e->it[i].up) return false;
        if(c == ' ' || STOP(c)) {
            int const p = i > i0 ? at(e, i - 1) : 0;
            if(!(letter(p) || p == '_') && !(c == ' ' && p && p != ' ')) return false;
            if(i + 1 == e->n ? c == ' ' : c != ' ' && at(e, i + 1) != ' ') return false;
            i++;
            continue;
        }
        if(c == '_' && at(e, i + 1) == '_' && (i == i0 || at(e, i - 1) == ' ')) {       /* a blank to fill in */
            while(at(e, i) == '_') i++;
            if(i < e->n && at(e, i) != ' ' && !STOP(at(e, i))) return false;
            continue;
        }
        char t[8];
        int n = 0, low = 0;
        for(; (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z'); c = at(e, i + n)) { if(n < 7) t[n] = (char)c; low += c >= 'a'; n++; }
        if(!n || (c && c != ' ' && !STOP(c)) || (!c && i + n < e->n)) return false;
        if(n == 1) { if(*t != 'a' || !i || at(e, i - 1) != ' ' || c != ' ' || at(e, i + 2) < 'a' || at(e, i + 2) > 'z' || at(e, i + 3) < 'a' || at(e, i + 3) > 'z') return false; }
        else if(n == 2) { if(!low || t[1] < 'a' || !two_letters(t)) return false; }
        else if(low < n - 1 || (n < 7 && maths_letters(t, n))) return false;
        i += n;
    }
    #undef STOP
    for(i = 0; i < e->n; i++) e->it[i].up = 1;
    e->step = (uint8_t)((e->step & ~0x3f) | WK_NOTE | WK_SET);
    return true;
}
static void ready(expr_t *e)
{
    if(e->step & WK_SET) return;
#ifdef PLAIN_CHECK
    { expr_t *q = m2_copy(e, NULL, 0); q->step = e->step; q->lab = e->lab; if(plain_words(q)) { ready_(e); bool same = q->n == e->n && q->step == e->step && q->lab == e->lab; for(int i = 0; i < q->n && same; i++) same = q->it[i].code == e->it[i].code && q->it[i].kind == e->it[i].kind && !q->it[i].up == !e->it[i].up;
      fprintf(stderr, "PLAIN %s ", same ? "same" : "OTHER"); for(int i = 0; i < q->n; i++) fputc(at(q, i), stderr); fputc('\n', stderr); } else ready_(e); m2_free(q); return; }
#endif
    if(!plain_words(e)) ready_(e);
}

//--- A run of words and maths -----------------------------------------------------------------------------------------------

typedef struct { int w, up, down; } size_;
static bool page_on_;                       /* the lines are for the page of its own, not inside a form */
static bool dots;                           /* V210TEXIN: Typing is LaTeX: × is a dot here as in the line that was typed */
static bool no_room;                        /* a form without the memory for them: laid out and drawn in Casio's */
static void letters_on(bool own)            /* own: a page of its own */
{
    dots = false;
    if(wv_flat == 2 || (!own && no_room)) { rt_casio(); ts = -1; return; }
    rt_page();
    ts = rt_maths_of(!own);
    dots = ts >= 0 && os_extras && set_v[SI_TEXTYPE] == 1 && PART_QUIET(texin);
}

static void hold(size_ *s, int up, int down) { if(up > s->up) s->up = up; if(down > s->down) s->down = down; }
static void code_text(uint16_t code, char *t)
{
    if(code >= TOK_BASE || (code >= 0xD000 && code < 0xE000)) { snprintf(t, 24, "%s", m2_token_text(code)); return; }
    if(code == 0x99 || (code == 0x87 && !rt_smooth())) code = rt_smooth() ? 0x87 : '-';
    if(code < 0x100) { t[0] = (char)code; t[1] = 0; }
    else { t[0] = (char)(code >> 8); t[1] = (char)code; t[2] = 0; }
}
/* items i0..i1-1 at x, their text's top row L (draw), or only how large they are. big: maths as on a line of its own. less: how many sizes smaller */
static size_ run(expr_t const *e, int i0, int i1, int x, int L, uint16_t fg, bool bold, bool big, int less, bool draw)
{
    size_ s = { 0, 0, rt_smooth() ? rt_high() - 3 : 17 };
    char buf[160];
    for(int i = i0; i < i1; ) {
        int nb = 0, k = i;
        /* words; with Casio's letters every character */
        while(k < i1 && e->it[k].kind == IT_CHAR && (e->it[k].up || ts < 0)) {
            char t[24];
            code_text(ts < 0 ? m2_shown_code(e, k) : e->it[k].code, t);
            int const n = (int)strlen(t);
            if(nb + n >= (int)sizeof buf) break;
            memcpy(buf + nb, t, (size_t)n); nb += n;
            k++;
        }
        if(nb) {
            buf[nb] = 0;
            uint8_t const lang = lang_cur;
#ifdef M2_HOST
            if(draw && getenv("SIM_UPLOG")) fprintf(stderr, "UP %s\n", buf);          /* (what is drawn as words: v210workviewtest) */
#endif
            lang_cur = 0;                   /* (the row is in the language already: Dutch "of" isn't English "of") */
            if(draw) rt_text(FR_X + x + s.w, FR_Y + L, fg, buf, bold);
            s.w += rt_width(buf, bold);
            lang_cur = lang;
            i = k;
            continue;
        }
        if(ts < 0) k = i + 1;
        else while(k < i1 && !(e->it[k].kind == IT_CHAR && e->it[k].up)) k++;
        expr_t one = *e;
        one.it = e->it + i; one.n = one.cap = k - i;
        one.small = ts < 0 || !big;
        one.less = (uint8_t)less;
        int w = 0, up = 0, down = 0, dy;
        M2_TEX(ts);
        m2_tex_dot = dots && ts >= 0 && !tex_vectors(e);
        m2_small_line = ts < 0;
        if(!draw || k < i1) m2_measure(&one, &w, &up, &down);        /* (drawn: only for where the next piece goes) */
        /* where m2_draw's line is for its base line to be the words' */
        dy = ts < 0 ? (one.it->kind == IT_FRAC && !e->parent ? 13 : 0) + (rt_smooth() ? rt_base() - 14 : 0) : rt_base() - (one.small ? 14 : 20);
        if(draw) m2_draw_color(&one, x + s.w, L + dy, fg);
        m2_small_line = m2_tex_dot = false;
        hold(&s, up - dy, down + dy - (ts >= 0));
        s.w += w;
        i = k;
    }
    return s;
}
/* where each item begins in an unbroken line; -1: a line can't be broken in front of it */
static void places(expr_t const *e, int i0, int *x, bool bold, bool big, int less)
{
    int w = 0;
    for(int i = i0; i < e->n; ) {
        if(ts >= 0 && e->it[i].kind == IT_CHAR && e->it[i].up) {           /* a word in one piece: no line ends inside it (good_place) */
            int k = i + 1;
            while(k < e->n && e->it[k].kind == IT_CHAR && e->it[k].up && at(e, k - 1) != ' ' && at(e, k - 1) != ',') k++;
            x[i - i0] = w;
            for(int j = i + 1; j < k; j++) x[j - i0] = -1;
            w += run(e, i, k, 0, 0, 0, bold, big, less, false).w;
            i = k;
            continue;
        }
        if(ts < 0) { x[i - i0] = w; w += run(e, i, i + 1, 0, 0, 0, bold, big, less, false).w; i++; continue; }
        int k = i;
        while(k < e->n && !(e->it[k].kind == IT_CHAR && e->it[k].up)) k++;
        expr_t one = *e;
        one.it = e->it + i; one.n = one.cap = k - i;
        one.small = !big; one.less = (uint8_t)less;
        M2_TEX(ts);
        m2_tex_dot = dots && !tex_vectors(e);
        m2_places(&one, x + i - i0);
        m2_tex_dot = false;
        int const from = w;
        w += x[k - i0];
        for(int j = i; j < k; j++) if(x[j - i0] >= 0) x[j - i0] += from;
        i = k;
    }
    x[e->n - i0] = w;
}
static bool sign_of_order(int c) { return c == '=' || c == '<' || c == '>' || c == 0x10 || c == 0x12; }
/* how good a place to begin a line item i is: 3 after ", ", 2 before = + -, 1 after a space, 0: none */
static int good_place(expr_t const *e, int i, int i0, bool text)       /* text: a sentence, whose "x - 3" stays in one piece */
{
    int const c = at(e, i), p = at(e, i - 1);
    if(i <= i0 || c == ' ') return 0;
    if(p != ' ' && p != ',' && e->it[i].up) return 0;          /* (inside a word) */
    int in = 0, g = 0, eq = 0;              /* eq: "median = 4, lower quartile = 3": the clause's first = stays with its name. in: brackets that are open here: "(mean of x)²" stays in one piece if anything else will do */
    for(int k = i0; k < i; k++) { in += at(e, k) == '(' ? 1 : at(e, k) == ')' && in ? -1 : 0; eq = at(e, k) == ',' || at(e, k) == ':' ? 0 : eq | (at(e, k) == '='); }
    if(p == ',' || (p == ' ' && at(e, i - 2) == ',')) {
        g = 3;
        for(int k = i; text && k < e->n && at(e, k) != ','; k++) if(at(e, k) == '=') g = 4;      /* "..., so p = 1" begins a line */
    }
    else if(p == '(' || p == '=' || p == '+' || p == 0x99) return 0;
    else if(!e->it[i].up && (m2_sign_kind((uint16_t)c) == 2 || c == '+' || c == 0x99 || c == 0x87 || c == '-')) g = i > i0 + 1 ? 2 - (text && !(c == '=' && eq)) : 0;
    else if(p == ' ') {
        static char const *const f[] = { "sin", "cos", "tan", "sec", "cot", "log", "ln" };
        for(unsigned k = 0; k < sizeof f / sizeof *f; k++) {        /* cos 2x is one thing */
            int const l = (int)strlen(f[k]);
            bool same = i - 1 - l >= 0;
            for(int j = 0; j < l && same; j++) same = at(e, i - 1 - l + j) == f[k][j];
            if(same) return 0;
        }
        /* and so is kJ mol⁻¹ */
        if(e->it[i].up && e->it[i - 1].up) {
            int k = i;
            while(k < e->n && letter(at(e, k)) && at(e, k) < 0x80) k++;
            if(k > i && k < e->n && at(e, k) >= 0xE5C0 && at(e, k) <= 0xE5DF) return 0;
        }
        g = 1 + text;
        /* "x = 1 or x = 2": a line begins with the or, not inside one of the roots */
        int k = i;
        while(k < e->n && letter(at(e, k)) && e->it[k].up) k++;
        if(k > i && k - i < 4 && i > 1 && !e->it[i - 2].up && at(e, k) == ' ' && k + 1 < e->n && !e->it[k + 1].up) for(k++; k < e->n && !(at(e, k) == ' ' && e->it[k].up); k++) if(sign_of_order(at(e, k))) { g = 4; break; }
    }
    return in && g > 1 ? 1 : g;
}

//--- A row's lines -----------------------------------------------------------------------------------------------------------

/* w: how wide it is if it is known (a line of nothing but words: every one is as high), or -1. is: its size, if it was measured already */
static wvline_t *put_line(wvline_t *L, int *n, int max, expr_t *e, int i0, int i1, int x, int kind, bool big, int less, int w, size_ const *is)
{
    if(*n >= max) return NULL;
    size_ const s = is ? *is : w >= 0 ? (size_){ w, 0, rt_smooth() ? rt_high() - 3 : 17 } : run(e, i0, i1, 0, 0, 0, kind == LN_NAME, big, less, false);
    L[*n] = (wvline_t){ .e = e, .i0 = i0, .i1 = i1, .x = x, .up = s.up, .down = s.down, .kind = (uint8_t)kind, .less = (uint8_t)less, .big = big, .w = (int16_t)s.w };
    return &L[(*n)++];
}
/* items i0.. of e, broken where they are too wide */
static int broken(expr_t *e, int i0, wvline_t *L, int n, int max, int x0, int width, int kind, bool big)
{
    int less = !page_on_ && big ? 1 : 0;
    if(i0 >= e->n) return n;
    int *x = NULL, all = i0;
    while(all < e->n && e->it[all].kind == IT_CHAR && e->it[all].up) all++;
    bool const words = ts >= 0 && all == e->n;         /* nothing but words: the places of the words say it all */
    if(words && (x = malloc((size_t)(e->n - i0 + 1) * sizeof *x))) places(e, i0, x, kind == LN_NAME, big, less);
    size_ s = x ? (size_){ x[e->n - i0], 0, 0 } : run(e, i0, e->n, 0, 0, 0, kind == LN_NAME, big, less, false);
    if(!x && s.w > width && big && ts > RT_SMALL + less) s = run(e, i0, e->n, 0, 0, 0, false, big, ++less, false);
    if(s.w <= width) { put_line(L, &n, max, e, i0, e->n, x0, kind, big, less, x ? s.w : -1, x ? NULL : &s); free(x); return n; }
    if(!x) {
        x = malloc((size_t)(e->n - i0 + 1) * sizeof *x);
        if(!x) { put_line(L, &n, max, e, i0, e->n, x0, kind, big, less, -1, &s); return n; }
        places(e, i0, x, kind == LN_NAME, big, less);
    }
    int const space = words ? run(&(expr_t){ .it = &(item_t){ .kind = IT_CHAR, .code = ' ', .up = 1 }, .n = 1, .cap = 1 }, 0, 1, 0, 0, 0, kind == LN_NAME, big, less, false).w : 0;
    for(int a = i0; a < e->n && n < max; ) {
        int const room = width - (a > i0 ? INDENT : 0), from = x[a - i0];
        int best = e->n, q = 0;             /* (q: how far along, and a quarter of a line more for each step of good_place) */
        if(x[e->n - i0] - from > room) {
            for(int i = a + 1; i < e->n; i++) {
                if(x[i - i0] < 0) continue;
                if(x[i - i0] - from > room && q) break;
                int const g = good_place(e, i, a, kind == LN_TEXT || kind == LN_NAME);
                int const far = g ? x[i - i0] - from + g * room / 4 : 0;
                if(far > q) { best = i; q = far; }
                if(x[i - i0] - from > room && q) break;
            }
        }
        int b = best;
        while(b > a + 1 && at(e, b - 1) == ' ') b--;
        put_line(L, &n, max, e, a, b, x0 + (a > i0 ? INDENT : 0), kind, big, less, words && best - b < 2 && x[best - i0] >= 0 ? x[best - i0] - from - (b < best ? space : 0) : -1, NULL);
        a = best;
        while(a < e->n && at(e, a) == ' ') a++;
    }
    free(x);
    return n;
}
/* the names and values of a WK_LET row: rows of two, or one under another when they are too wide for that */
static int let_lines(expr_t *e, wvline_t *L, int n, int max, int width)
{
    item_t const *g = &e->it[0];
    int const rows = g->code >> 8, cols = g->code & 255;
    int w[2] = { 0, 0 }, W = page_on_ ? width - 2 : width > 330 ? 330 : width;
    for(int i = 0; i < rows * cols; i++) {
        expr_t const *c = m2_grid_cell(g, i);
        int const cw = run(c, 0, c->n, 0, 0, 0, false, false, 0, false).w + 12;
        if(cw > w[i % cols & 1]) w[i % cols & 1] = cw;
    }
    bool const two = cols == 2 && w[0] + w[1] <= W;
    int split = W;
    if(two) { split = W * 2 / 5; if(split < w[0]) split = w[0]; if(W - split < w[1]) split = W - w[1]; }
    for(int r = 0; r < (two ? rows : rows * cols) && n < max; r++) {
        size_ s = { 0, 0, rt_high() - 3 };
        bool any = false;
        for(int k = 0; k < (two ? 2 : 1); k++) {
            expr_t const *c = m2_grid_cell(g, two ? r * 2 + k : r);
            size_ const q = run(c, 0, c->n, 0, 0, 0, false, false, 0, false);
            hold(&s, q.up, q.down);
            any |= c->n > 0;
        }
        if(!any) continue;
        L[n++] = (wvline_t){ .e = e, .i0 = r, .i1 = r + 1, .x = 0, .up = s.up + 3, .down = s.down + 3, .rule = r == (two ? rows : rows * cols) - 1, .kind = LN_LET, .less = two ? 2 : 1, .num = (int16_t)split, .w = (int16_t)W };
    }
    return n;
}
static expr_t *rule_of(int r);
static int row_lines(expr_t *e, wvline_t *L, int n, int max, int width, int num)
{
    ready(e);
    int const kind = e->step & 0x3f, n0 = n;
    if(kind == WK_LET && e->n && e->it[0].kind == IT_GRID) return let_lines(e, L, n, max, width);
    if(kind == WK_STEP) {
        int const n1 = e->n;
        e->n = e->lab;                                      /* (only the name) */
        n = broken(e, 0, L, n, max, 0, width - (num ? 12 : 0), LN_NAME, false);
        e->n = n1;
        if(n > n0) L[n0].num = (int16_t)num;
        if(n > n0 && e->rule && page_on_ && ts >= 0) {      /* room for the rule beside it */
            expr_t *r = rule_of(e->rule);
            if(r) { size_ const s = run(r, 0, r->n, 0, 0, 0, false, false, 1, false); size_ t = { 0, L[n0].up, L[n0].down }; hold(&t, s.up, s.down); L[n0].up = t.up; L[n0].down = t.down; m2_free(r); }
        }
        for(int i = n0; i < n; i++) if(num) L[i].x += i > n0 ? 12 - INDENT : 0;
        bool words = false;
        for(int i = e->lab; i < e->n; i++) words |= e->it[i].kind == IT_CHAR && e->it[i].up;
        return broken(e, e->lab, L, n, max, page_on_ ? 0 : 8, width - (page_on_ ? 0 : 8), e->step & WK_END ? LN_ANS : words ? LN_TEXT : LN_MATH, !words);
    }
    return broken(e, 0, L, n, max, 0, width, kind == WK_ANS || e->step & WK_END ? LN_ANS : kind == WK_LINE ? LN_MATH : LN_TEXT, kind != WK_NOTE);
}

static int wrap(expr_t *e, wvline_t *L, int n, int max, int width);
int wv_wrap(expr_t *e, wvline_t *L, int n, int max, int width)
{
    FONT_PLACE(wv_flat == 2 ? FP_FORM : FP_NOTES);        /* (2: Unit Circle's and Exact Values' answers) */
    bool const low = m2_lower;
    m2_lower = false;
    n = wrap(e, L, n, max, width);
    m2_lower = low;
    return n;
}
static int wrap(expr_t *e, wvline_t *L, int n, int max, int width)
{
    no_room = !rt_room();
    letters_on(false);
    page_on_ = false;
    if(wv_flat) {
        if(!(e->step & WK_SET)) { mark_words(e); as_read(e); e->step = WK_NOTE | WK_SET; }
        return broken(e, 0, L, n, max, 0, width, LN_TEXT, false);
    }
    if(!e->n) { put_line(L, &n, max, e, 0, 0, 0, LN_TEXT, false, 0, -1, NULL); return n; }
    return row_lines(e, L, n, max, width, 0);
}
bool wv_words(wvline_t const *l) { return l->kind == LN_TEXT || l->kind == LN_NAME; }
int wv_line_h(wvline_t const *l) { return l->up + l->down + (l->kind == LN_LET ? l->rule ? 5 : 0 : l->kind == LN_ANS ? 7 : l->kind == LN_MATH && page_on_ ? l->up + l->down > 30 ? 8 : 5 : 3); }
int wv_gap(void) { letters_on(false); return ts < 0 ? 3 : 1; }      /* what of it is below its ink: the rows a lit bar leaves out */
int wv_line_w(wvline_t const *l) { return l->x + l->w; }

//--- Drawing -----------------------------------------------------------------------------------------------------------------

/* the general rules, in grey beside a step's name when there is room. \1 a fraction, \2 its bottom, \3 its end, \4 a power, up to \3 */
static char const *const rules[WR_COUNT] = {
    [WR_PARTS] = "\xe6\xbb" "udv=uv-\xe6\xbb" "vdu",
    [WR_POWER_INT] = "\xe6\xbb\x90\x04n\x03" "d\x90=\x01\x90\x04n+1\x03\x02n+1\x03",
    [WR_POWER_DIFF] = "\x90\x04n\x03\xe6\x9en\x90\x04n-1\x03",
    [WR_CHAIN] = "\x01" "dy\x02" "d\x90\x03=\x01" "dy\x02" "du\x03\xa9\x01" "du\x02" "d\x90\x03",
    [WR_PRODUCT] = "u\x01" "dv\x02" "d\x90\x03+v\x01" "du\x02" "d\x90\x03",
    [WR_QUOTIENT] = "\x01v\x01" "du\x02" "d\x90\x03-u\x01" "dv\x02" "d\x90\x03\x02v\x04" "2\x03\x03",
    [WR_LOG_POWER] = "k ln a=ln a\x04k\x03",
    [WR_LOG_ADD] = "ln a+ln b=ln ab",
    [WR_LOG_LESS] = "ln a-ln b=ln\x01" "a\x02" "b\x03",
    [WR_MACLAURIN] = "f(0)+f'(0)\x90+\x01" "f''(0)\x02" "2!\x03\x90\x04" "2\x03+...",
    [WR_QUAD] = "\x90=\x01-b\xe5\xbe\x05" "b\x04" "2\x03-4ac\x03\x02" "2a\x03",
};
static expr_t *rule_of(int r)
{
    expr_t *e = r > 0 && r < WR_COUNT && rules[r] ? m2_new(NULL, 0, false) : NULL;
    if(!e) return NULL;
    cursor_t c = { e, 0 };
    for(char const *s = rules[r]; *s; s++) {
        unsigned char const u = (unsigned char)*s;
        if(u == 1) m2_insert_template(&c, IT_FRAC);
        else if(u == 2 || u == 3) m2_right(&c);
        else if(u == 4) m2_insert_template(&c, IT_POW);
        else if(u == 5) m2_insert_template(&c, IT_SQRT);
        else if((u == 0xe5 || u == 0xe6) && s[1]) { m2_insert_char(&c, (uint16_t)(u << 8 | (unsigned char)s[1])); s++; }
        else m2_insert_char(&c, u);
    }
    as_read(e);
    return e;
}
static void box(int x0, int y0, int x1, int y1, uint16_t c, int k, int c0, int c1)      /* k of 32 of c over what is there */
{
    if(y0 < c0) y0 = c0;
    if(y1 > c1) y1 = c1;
    if(x0 < 0) x0 = 0;
    if(x1 >= FR_W) x1 = FR_W - 1;
    if(y0 > y1 || x0 > x1) return;
    if(k == 32) { drect(FR_X + x0, FR_Y + y0, FR_X + x1, FR_Y + y1, c); return; }
    uint16_t was = *(gint_vram + DWIDTH * (FR_Y + y0) + FR_X + x0), is = theme_blend(c, was, k);        /* (the page is nearly always one colour) */
    /* what is written above can only hang into its first line: with that one clean it is one filling, a tenth of the time */
    uint16_t const *t = gint_vram + DWIDTH * (FR_Y + y0) + FR_X + x0, *const te = t + x1 - x0;
    while(t <= te && *t == was) t++;
    if(t > te) { drect(FR_X + x0, FR_Y + y0, FR_X + x1, FR_Y + y1, is); return; }
    for(int y = y0; y <= y1; y++) {
        uint16_t *p = gint_vram + DWIDTH * (FR_Y + y) + FR_X + x0, *const end = p + x1 - x0;
        for(; p <= end; p++) {
            if(*p != was) { was = *p; is = theme_blend(c, was, k); }
            *p = is;
        }
    }
}
#ifdef M2_HOST
__attribute__((weak)) void sim_raw_log(int x, int y, int font, char const *str);
__attribute__((weak)) bool sim_log_on(void);
extern bool rt_hush;
static void say_line(wvline_t const *l, int x, int y)       /* the line whole, as os_text writes one for the tests */
{
    if(!sim_raw_log || !sim_log_on || !sim_log_on()) return;
    char t[400];
    for(int k = 0; k < (l->kind == LN_LET ? l->less : 1); k++) {
        expr_t one = l->kind == LN_LET ? *m2_grid_cell(&l->e->it[0], l->less == 2 ? l->i0 * 2 + k : l->i0) : *l->e;
        if(l->kind != LN_LET) { one.it += l->i0; one.n = one.cap = l->i1 - l->i0; }
        if(!one.n) continue;
        m2_to_linear(&one, t, sizeof t);
        sim_raw_log(FR_X + x + k * l->num, FR_Y + y, l->kind == LN_NAME || l->kind == LN_TEXT ? -2000 - l->w : l->kind == LN_LET ? -1 - (l->w - k * l->num) : -1 - l->w, t);
    }
}
/* ... and once whole as a sentence, however it is laid out: "By parts: u=x, dv/dx=sin(4x)" for a name and its table (x 900: not where it is
   drawn, as sci.c's): what a Working says is checked there, how it looks in v210workingtest */
static char said_name[100];
static int said;                    /* (from the page's first: the same page opened again logs the same) */
static void say_out(char const *t)
{
    fprintf(stderr, "TEXT 900 %d ", 1000 + said++);
    for(unsigned char const *p = (unsigned char const *)t; *p; p++) fprintf(stderr, *p >= 0x20 && *p < 0x7f && *p != '\\' ? "%c" : "\\x%02x", *p);
    fputc('\n', stderr);
}
static void say_row(expr_t *e)
{
    if(!sim_log_on || !sim_log_on()) return;
    if(!sim_raw_log || !getenv("SIM_TEXTLOG")) return;
    char t[900];
    int n = 0;
    if(e->n && e->it[0].kind == IT_GRID && (e->step & 0x3f) == WK_LET) {
        int const cols = e->it[0].code & 255, all = (e->it[0].code >> 8) * cols;
        for(int i = 0; i < all; i++) {
            expr_t const *c = m2_grid_cell(&e->it[0], i);
            if(!(i % cols)) { n = i ? 0 : snprintf(t, sizeof t, "%s%s", said_name, said_name[0] ? ": " : ""); }
            else if(c->n) n += snprintf(t + n, 4, ", ");
            m2_to_linear(c, t + n, 400);
            n += (int)strlen(t + n);
            if(i % cols == cols - 1) say_out(t);
        }
        said_name[0] = 0;
        return;
    }
    said_name[0] = 0;
    if((e->step & 0x3f) == WK_STEP && e->lab) {
        expr_t one = *e;
        one.n = one.cap = e->lab;
        m2_to_linear(&one, t, sizeof said_name);
        if(e->lab >= e->n) snprintf(said_name, sizeof said_name, "%s", t);
        n = (int)strlen(t);
        n += snprintf(t + n, 4, e->lab < e->n ? ": " : ":");
        one.it += e->lab; one.n = one.cap = e->n - e->lab;
        for(int k = 0; k < one.n; k++) if(one.it[k].up == 2) one.it[k].code += 32;      /* (its capital is the page's) */
        if(one.n) m2_to_linear(&one, t + n, 700);
        for(int k = 0; k < one.n; k++) if(one.it[k].up == 2) one.it[k].code -= 32;
    }
    else m2_to_linear(e, t, sizeof t);
    say_out(t);
}
#endif
static int clip_a, clip_b;
static bool page_moved;
static void draw_line(wvline_t const *l, int x, int y, uint16_t fg)
{
    int const L = y + l->up;
#ifdef M2_HOST
    say_line(l, x, L);
    if(!page_on_ && !l->i0 && (l->kind == LN_LET || l->kind == LN_NAME || l->i1 < l->e->n)) say_row(l->e);       /* (a form's line that isn't the whole row) */
    rt_hush = true;
#endif
    if(l->kind == LN_LET) {
        item_t const *g = &l->e->it[0];
        int const h = l->up + l->down, x1 = x + l->w - 1;
        uint16_t const edge = lit_line ? fg : GREY;
        if(!l->i0 && !lit_line) box(x, y, x1, y + h - 1, BLUE, 4, clip_a, clip_b);
        box(x, y, x1, y, edge, 32, clip_a, clip_b);
        if(l->rule) box(x, y + h, x1, y + h, edge, 32, clip_a, clip_b);
        box(x, y, x, y + h, edge, 32, clip_a, clip_b);
        box(x1, y, x1, y + h, edge, 32, clip_a, clip_b);
        if(l->less == 2) box(x + l->num, y, x + l->num, y + h, edge, 32, clip_a, clip_b);
        for(int k = 0; k < l->less; k++) {
            expr_t const *c = m2_grid_cell(g, l->less == 2 ? l->i0 * 2 + k : l->i0);
            run(c, 0, c->n, x + 6 + k * l->num, L, fg, false, false, 0, true);
        }
    }
    else {
        if(l->kind == LN_ANS && !lit_line) {
            int const a = page_on_ ? LEFT : x - 4, b = page_on_ ? WIDTH : x + l->w + 4;
            box(a, y - 2, b, y + l->up + l->down + 1, BLUE, 5, clip_a, clip_b);
            box(a, y - 2, a + 2, y + l->up + l->down + 1, BLUE, 32, clip_a, clip_b);
        }
        if(l->kind == LN_NAME) {
            if(!lit_line) fg = BLUE;
            if(l->num) { char t[8]; snprintf(t, sizeof t, "%d ", l->num); x += rt_text(FR_X + x, FR_Y + L, fg, t, true); }
        }
        run(l->e, l->i0, l->i1, x, L, fg, l->kind == LN_NAME, l->big, l->less, true);
        if(l->kind == LN_NAME && page_on_ && l->i1 >= l->e->lab && l->e->rule) {
            expr_t *r = rule_of(l->e->rule);
            if(r) {
                size_ const s = run(r, 0, r->n, 0, 0, 0, false, false, 1, false);
                if(x + l->w + 14 + s.w <= WIDTH && ts >= 0) run(r, 0, r->n, WIDTH - s.w, L, lit_line ? fg : GREY, false, false, 1, true);
                m2_free(r);
            }
        }
    }
#ifdef M2_HOST
    rt_hush = false;
#endif
}
void wv_draw_at(wvline_t const *l, int x, int y, uint16_t fg, int y0, int y1)
{
    FONT_PLACE(wv_flat == 2 ? FP_FORM : FP_NOTES);
    letters_on(false);
    page_on_ = false;
    lit_line = fg == OS_WHITE;
    if(y + l->up + l->down < y0 || y > y1) return;
    clip_a = y0 < PAGE_TOP ? PAGE_TOP : y0; clip_b = y1 < 0 ? FR_H - 1 : y1;
    bool const low = m2_lower;
    m2_lower = false;                       /* (a row has its letters as they are to be: F(x), A and B of partial fractions) */
    draw_line(l, x + l->x, y, fg);
    m2_lower = low;
}

//--- The question ---------------------------------------------------------------------------------------------------------------

typedef struct { int a, b; } args_t;
static int parts_of(expr_t const *q, int from, args_t *p, int max)      /* the arguments from item from on, to its closing bracket */
{
    int deep = 0, n = 0, a = from, i = from;
    for(; i < q->n; i++) {
        int const c = at(q, i);
        if(c == '{' || c == '[' || m2_opens(c)) deep++;
        else if(c == ')' || c == '}' || c == ']') { if(!deep--) break; }
        else if(c == ',' && !deep) { if(n < max) p[n++] = (args_t){ a, i }; a = i + 1; }
    }
    if(a < i && n < max) p[n++] = (args_t){ a, i };
    return i + 1 < q->n ? -1 : n;           /* (more behind the bracket: not one command) */
}
static bool relation(expr_t const *q, args_t p)
{
    for(int i = p.a; i < p.b; i++) if(at(q, i) == '=' || at(q, i) == '<' || at(q, i) == '>' || at(q, i) == 0x10 || at(q, i) == 0x12) return true;
    return false;
}
static bool part_letters, own_letters;      /* a part's letters as they are shown; the question has them so already (its names stay capitals: A, B) */
static void put_part(cursor_t *c, expr_t const *q, args_t p)
{
    expr_t *e = m2_copy_range(q, p.a, p.b);
    if(!e) return;
    while(e->n && at(e, 0) == ' ') m2_delete_range(e, 0, 1);
    if(part_letters) shown_letters(e);
    m2_insert_expr(c, e);
    m2_free(e);
}
static void put_equation(cursor_t *c, expr_t const *q, args_t p)
{
    put_part(c, q, p);
    if(!relation(q, p)) m2_insert_string(c, "=0");
}
static bool endless(expr_t const *q, args_t p)      /* oo, -oo, ∞ */
{
    for(int i = p.a; i < p.b; i++) if(at(q, i) == 0x7F53 || (at(q, i) == 'o' && at(q, i + 1) == 'o')) return true;
    return false;
}
static int only_letter(item_t const *it)   /* the letter an item is in, 0: none */
{
    if(it->kind == IT_CHAR) return it->code == 0x90 || (it->code >= 'A' && it->code <= 'Z') ? it->code : 0;
    expr_t *const in[4] = { it->a, it->b, it->c, it->d };
    for(int k = 0; k < 4; k++) if(in[k]) for(int i = 0; i < in[k]->n; i++) { int const l = only_letter(&in[k]->it[i]); if(l) return l; }
    return 0;
}
/* ", 0 ≤ x ≤ 2"; an end that is infinity is left out */
static void put_range(cursor_t *c, expr_t const *q, args_t lo, args_t hi, uint16_t var)
{
    bool const l = !endless(q, lo), h = !endless(q, hi);
    if(!l && !h) return;
    m2_insert_string(c, ",  ");
    if(l && h) { put_part(c, q, lo); m2_insert_char(c, 0x10); }
    m2_insert_char(c, var);
    if(h) { m2_insert_char(c, 0x10); put_part(c, q, hi); }
    else { m2_insert_char(c, 0x12); put_part(c, q, lo); }
}
/* the commands: what a person calls them. How the rest is written: i ∫, d y=, s an equation, m equations under each other, t an equation and a range, n: the
   first, then the others behind "for" words of their own,
   L lim, S Σ, / a fraction, u: and its last power, N: f(x)= and x₀, a: y= and where on it, f: f(x)= and where, p: x= and y= in t and where. No verb: the Catalog's name */
static struct { char const *cmd; char how; char const *verb; } const verbs[] = {
    { "integrate", 'i', "Integrate" }, { "diff", 'd', "Differentiate" }, { "solve", 's', "Solve" }, { "csolve", 's', "Solve (complex)" }, { "simult", 'm', "Solve" },
    { "trigsolve", 't', "Solve" }, { "factor", 'n', "Factorise" }, { "expand", 'n', "Expand" }, { "simplify", 'n', "Simplify" }, { "partfrac", 'n', "Partial fractions" },
    { "compsq", 'n', "Complete the square" }, { "series", 'u', "Maclaurin series" }, { "binomial", 'u', "Binomial expansion" }, { "rationalise", 'n', "Rationalise" },
    { "logcombine", 'n', "Write as one log" }, { "mdet", 'n', "Determinant" }, { "minv", 'n', "Inverse matrix" }, { "statpts", 'y', "Stationary points" },
    { "inflect", 'y', "Points of inflection" }, { "rform", 'n', "Write as one sin or cos" }, { "firstp", 'y', "Differentiate from first principles" },
    { "dsolve", 'D', "Solve" }, { "dsolve2", 'n', "Solve" }, { "implicit", 's', "Differentiate implicitly" }, { "limit", 'L', "Limit" },
    { "polydiv", '/', "Divide" }, { "sumseries", 'S', "Sum of the series" }, { "tangent", 'a', "Tangent" }, { "newton", 'N', "Newton-Raphson" },
    { "FMin(", 'm' - 32, "Minimum" }, { "FMax(", 'm' - 32, "Maximum" }, { "inverse", 'f', NULL }, { "gradpt", 'a', NULL }, { "fnrange", 'f', NULL }, { "signchange", 'f', NULL }, { "trap", 'f', NULL }, { "meanval", 'f', NULL }, { "rmsval", 'f', NULL }, { "parea", 'p', NULL }, { "pcart", 'p', NULL }, { "paramdiff", 'p', NULL },
};
/* what the numbers in a command's brackets are, one by one; -: no more (the first lines say the rest); |for one|for two or more */
static struct { char const *cmd, *names; } const given[] = {
    { "cosrule(", "a= b= C=" }, { "cosrulea(", "a= b= c=" }, { "trisin(", "a= b= C=" }, { "vmag(", "|a=|A= B=" }, { "vratio(", "A= B= m= n=" }, { "vpar(", "u= v=" },
    { "vpgram(", "A= B= C=" }, { "vtri(", "A= B= C=" }, { "factorthm(", "f(\x90)= -" }, { "transf(", "y= \xe6\x91y=" }, { "quadtp(", "-" }, { "linmodel(", "-" }, { "detank(", "-" },
    { "binomtest(", "x= n= p= -" },
};
/* the question as a person writes it: its verb into *verb (English), the maths returned (the caller's) */
static expr_t *question(expr_t const *q, char const **verb)
{
    *verb = NULL;
    char name[24];
    int n = 0, i = 0;
    for(; i < q->n && n < 22; i++) {
        int const c = at(q, i);
        if(c >= TOK_BASE) {                 /* a command as one item, its bracket with it */
            char const *t = m2_token_text((uint16_t)c);
            int const l = (int)strlen(t);
            if(n || l > 22 || t[l - 1] != '(') break;
            memcpy(name, t, (size_t)l); n = l; i++;
            break;
        }
        if(c == '(') { name[n++] = '('; i++; break; }
        if(!letter(c) && !(c >= '0' && c <= '9')) break;
        name[n++] = (char)(c >= 'A' && c <= 'Z' ? c + 32 : c);
    }
    name[n] = 0;                            /* ("FMin(" is compared with its bracket) */
    args_t p[8];
    expr_t *e = NULL;
    if(n > 2 && name[n - 1] == '(') {
        if(strcmp(name, "FMin(") && strcmp(name, "FMax(")) name[n - 1] = 0;
        int const np = parts_of(q, i, p, 8);
        for(unsigned k = 0; k < sizeof verbs / sizeof *verbs && np > 0; k++) if(!strcmp(verbs[k].cmd, name)) {
            *verb = verbs[k].verb;
            if(!*verb) {
                char full[26];
                snprintf(full, sizeof full, "%s(", name);
                *verb = cat_command_name(full);
                if(!*verb) break;
            }
            e = m2_new(NULL, 0, false);
            if(!e) return NULL;
            cursor_t c = { e, 0 };
            int rest = 1;
            switch(verbs[k].how) {
            case 'i': {
                int const var = np == 2 || np == 4 ? 1 : 0;
                expr_t *f = m2_copy_range(q, p[0].a, p[0].b), *lo = NULL, *hi = NULL;
                if(np >= 3) { lo = m2_copy_range(q, p[np - 2].a, p[np - 2].b); hi = m2_copy_range(q, p[np - 1].a, p[np - 1].b); }
                m2_insert_ends(&c, ND_INT, NULL, lo, hi);
                int own = 0x90;
                bool has_x = false;
                for(int j = p[0].a; j < p[0].b; j++) { has_x |= at(q, j) == 0x90; if(own == 0x90 && letter(at(q, j)) && !letter(at(q, j + 1)) && !(j && letter(at(q, j - 1)))) own = at(q, j); }
                if(f) put_term(&c, f);
                m2_insert_char(&c, 'd');
                if(var) put_part(&c, q, p[1]); else m2_insert_char(&c, (uint16_t)(has_x ? 0x90 : own));
                if(f) m2_free(f);
                if(lo) m2_free(lo);
                if(hi) m2_free(hi);
                rest = np;
                break; }
            case 'd': case 'y':
                if(!relation(q, p[0])) m2_insert_string(&c, "y=");
                put_part(&c, q, p[0]);
                if(np == 2 && p[1].b - p[1].a == 1 && !(at(q, p[1].a) >= '0' && at(q, p[1].a) <= '9')) rest = 2;      /* (its letter) */
                break;
            case 's':
                put_equation(&c, q, p[0]);
                if(np == 2 && p[1].b - p[1].a == 1) rest = 2;
                break;
            case 'D':
                m2_insert_string(&c, "dy/d\x90=");
                put_part(&c, q, p[0]);
                if(np == 3) { m2_insert_string(&c, ",  \x90="); put_part(&c, q, p[1]); m2_insert_string(&c, ", y="); put_part(&c, q, p[2]); rest = 3; }
                break;
            case 'L': {
                int const to = np >= 3 ? 2 : 1;
                expr_t *lo = np < 2 ? NULL : to == 2 ? m2_copy_range(q, p[1].a, p[1].b) : of_text("\x90"), *f = m2_copy_range(q, p[0].a, p[0].b);
                if(lo) { cursor_t l = { lo, lo->n }; m2_insert_string(&l, "\xe6\x9e"); put_part(&l, q, p[to]); m2_insert_note(&c, ND_LIM, lo); m2_free(lo); }
                if(f) { put_term(&c, f); m2_free(f); }
                rest = to + 1;
                break; }
            case 'S': {
                if(np != 4) { put_part(&c, q, p[0]); break; }
                expr_t *lo = m2_copy_range(q, p[1].a, p[1].b), *hi = m2_copy_range(q, p[3].a, p[3].b), *f = m2_copy_range(q, p[0].a, p[0].b);
                if(lo) { cursor_t l = { lo, lo->n }; m2_insert_char(&l, '='); put_part(&l, q, p[2]); }
                m2_insert_ends(&c, ND_SUM, NULL, lo, hi);
                if(f) put_term(&c, f);
                m2_free(lo); m2_free(hi); m2_free(f);
                rest = 4;
                break; }
            case 'M':                       /* FMin(, FMax(: "h=..., 0 ≤ t ≤ 350" */
                if(!relation(q, p[0])) m2_insert_string(&c, "y=");
                put_part(&c, q, p[0]);
                if(np >= 3) {
                    uint16_t x = 0x90;
                    bool eq = !relation(q, p[0]);
                    for(int j = p[0].a; j < p[0].b; j++) { eq |= at(q, j) == '='; }
                    if(eq) for(int j = p[0].b - 1; j >= p[0].a; j--) { int const l = only_letter(&q->it[j]); if(l) { x = (uint16_t)l; break; } }
                    put_range(&c, q, p[1], p[2], x);
                    rest = 3;
                }
                break;
            case '/': {
                if(np != 2) { put_part(&c, q, p[0]); break; }
                expr_t *t = m2_copy_range(q, p[0].a, p[0].b), *b = m2_copy_range(q, p[1].a, p[1].b);
                if(t && b) put_frac(&c, t, b);
                m2_free(t); m2_free(b);
                rest = 2;
                break; }
            case 'u':
                put_part(&c, q, p[0]);
                if(np < 2 || np > 3 || p[np - 1].b - p[np - 1].a > 2) break;
                m2_insert_string(&c, ", ");
                m2_insert_string(&c, TR("Up to power"));
                if(at(e, e->n - 1) != '^') m2_insert_char(&c, ' ');       /* (Dutch says "Tot en met x^") */
                put_part(&c, q, p[np - 1]);
                rest = 3;
                break;
            case 'N':
                m2_insert_string(&c, "f(\x90)=");
                put_part(&c, q, p[0]);
                if(np >= 2) { m2_insert_string(&c, ",  \x90\xe5\xd0="); put_part(&c, q, p[1]); rest = np; }
                break;
            case 'a': {
                if(!relation(q, p[0])) m2_insert_string(&c, "y=");
                put_part(&c, q, p[0]);
                int const on = np >= 3 && p[1].b - p[1].a == 1 && !(at(q, p[1].a) >= '0' && at(q, p[1].a) <= '9') ? 2 : 1;
                if(np > on) { m2_insert_string(&c, relation(q, p[on]) || at(q, p[on].a) == '(' ? ",  " : ",  \x90="); put_part(&c, q, p[on]); rest = on + 1; }
                break; }
            case 't':
                if(np == 4) { put_equation(&c, q, p[0]); put_range(&c, q, p[2], p[3], (uint16_t)at(q, p[1].a)); rest = 4; break; }
                put_equation(&c, q, p[0]);
                if(np == 3) { m2_insert_string(&c, ", "); put_part(&c, q, p[1]); m2_insert_string(&c, "\x10\x90\x10"); put_part(&c, q, p[2]); rest = 3; }
                break;
            case 'f': {
                bool const values = at(q, p[0].a) == '{' || relation(q, p[0]);      /* (a list of y values, not a function) */
                if(!values) m2_insert_string(&c, "f(\x90)=");
                put_part(&c, q, p[0]);
                if(np >= 3) { put_range(&c, q, p[1], p[2], 0x90); rest = 3; }
                else if(np == 2 && !relation(q, p[1]) && !endless(q, p[1])) { m2_insert_string(&c, ",  \x90\x12"); put_part(&c, q, p[1]); rest = 2; }
                break; }
            case 'p': {
                uint16_t t = 't';
                for(int j = p[0].a; j < p[0].b; j++) if(at(q, j) == 'T') t = 'T';
                m2_insert_string(&c, "\x90=");
                put_part(&c, q, p[0]);
                if(np < 2) break;
                m2_insert_string(&c, ",  y=");
                put_part(&c, q, p[1]);
                rest = 2;
                if(np == 4) { put_range(&c, q, p[2], p[3], t); rest = 4; }
                break; }
            case 'm': {
                m2_insert_grid(&c, np, 1);
                item_t *g = &e->it[0];
                for(int j = 0; j < np && g->kind == IT_GRID; j++) { cursor_t d = { m2_grid_cell(g, j), 0 }; put_equation(&d, q, p[j]); }
                expr_t *in = e;
                e = m2_new(NULL, 0, false);
                if(e) { cursor_t d = { e, 0 }; m2_insert_note(&d, ND_CASES, in); }
                m2_free(in);
                return e;
            }
            default: put_part(&c, q, p[0]);
            }
            for(int j = rest; j < np; j++) { m2_insert_string(&c, ",  "); put_part(&c, q, p[j]); }
            return e;
        }
    }
    if(n > 2 && name[n - 1] == 0) {         /* any other command: what the Catalog calls it, and what is in its brackets */
        name[n - 1] = '(';
        name[n] = 0;
        args_t const in = { i, q->n - (at(q, q->n - 1) == ')') };
        if(parts_of(q, i, p, 8) > 0 && (*verb = cat_command_name(name)) && (e = m2_new(NULL, 0, false))) {
            cursor_t c = { e, 0 };
            char const *names = NULL;
            for(unsigned k = 0; k < sizeof given / sizeof *given; k++) if(!strcmp(given[k].cmd, name)) names = given[k].names;
            if(!names) { put_part(&c, q, in); return e; }
            int const np = parts_of(q, i, p, 8);
            if(*names == '|') names = np == 1 ? names + 1 : strchr(names + 1, '|') + 1;       /* (|one argument|more) */
            part_letters = m2_lower && os_extras;
            for(int j = 0; j < np && *names && *names != '-' && *names != '|'; j++) {
                if(j) m2_insert_string(&c, *names == '\xe6' ? " " : ",  ");      /* (an arrow needs no comma) */
                char t[12];
                int k = 0;
                for(; *names && *names != ' '; names++) {
                    if(k < 10) t[k++] = *names;
                    if(k == 2 && t[0] == '\xe6') t[k++] = ' ';
                }
                t[k] = 0;
                if(*names) names++;
                m2_insert_string(&c, t);
                put_part(&c, q, p[j]);
            }
            part_letters = false;
            own_letters = true;
            return e;
        }
        *verb = NULL;
    }
    if(q->n == 1 && q->it[0].kind == IT_INTEG) *verb = "Integrate";      /* Casio's own templates */
    if(q->n == 1 && q->it[0].kind == IT_DERIV) *verb = "Differentiate";
    return m2_copy(q, NULL, 0);
}

//--- The page ------------------------------------------------------------------------------------------------------------------------

/* Calculate's letters in a copy, as its line shows them (Lowercase Letters) */
static void as_drawn(expr_t *to, expr_t const *e, bool named)
{
    for(int i = 0; i < e->n && i < to->n; i++) {
        item_t const *a = &e->it[i];
        item_t *b = &to->it[i];
        int const next = at(e, i + 1);
        bool const name = (i > 1 && at(e, i - 1) == ' ' && at(e, i - 2) >= 'a' && at(e, i - 2) <= 'z' && next != '=')      /* Point A */
            || (named && (next == '=' || (next >= 0x100 && next != 0x90 && next < 0xF000)) && (!i || (at(e, i - 1) == ' ' && at(e, i - 2) == ',')))      /* W=100: a form's own name */
            || (next == '(' && (at(e, i) == 'P' || at(e, i) == 'N' || at(e, i) == 'B' || at(e, i) == 'E'));
        if(a->kind == IT_CHAR) { if(a->code >= 'A' && a->code <= 'Z' && !name) b->code = m2_shown_code(e, i); continue; }
        if(a->a && b->a) as_drawn(b->a, a->a, named);
        if(a->b && b->b) as_drawn(b->b, a->b, named);
        if(a->c && b->c) as_drawn(b->c, a->c, named);
        if(a->d && b->d) as_drawn(b->d, a->d, named);
    }
}
#ifdef M2_HOST
static void row_log(expr_t const *e, char const *what)     /* SIM_TEXTLOG: each row whole (tests/worktest.py) */
{
    if(!getenv("SIM_TEXTLOG")) return;
    if(e->step == WK_LET && e->n && e->it[0].kind == IT_GRID) {
        for(int i = 0; i < (e->it[0].code >> 8) * (e->it[0].code & 255); i++) { expr_t const *c = m2_grid_cell(&e->it[0], i); if(c->n) row_log(c, what); }
        return;
    }
    char a[400];
    m2_to_linear(e, a, sizeof a);
    fprintf(stderr, "%s ", what);
    for(unsigned char const *p = (unsigned char const *)a; *p; p++) fprintf(stderr, *p >= 0x20 && *p < 0x7f && *p != '\\' ? "%c" : "\\x%02x", *p);
    fputc('\n', stderr);
}
#else
#define row_log(e, what) ((void)0)
#endif

/* SHIFT 0's Clipboard list: the lines with a value: what comes after the last "=" */
static expr_t **cl;                       /* the lines: a table's cells one by one (the page's own copies) */
static char (*cl_name)[30];
static int ncl;
static int value_from(expr_t const *e)      /* where the value starts (0: there is none) */
{
    int from = 0, run_ = 0;
    for(int i = 0; i < e->n; i++) if(at(e, i) == '=') from = i + 1;
    while(from < e->n && at(e, from) == ' ') from++;
    if(from >= e->n) return 0;
    for(int i = from; i < e->n; i++) {      /* no ":" "," "<" ">" after it, no word ("12 > 0: minimum" is none) */
        int const c = at(e, i);
        if(c == ':' || c == ',' || c == '<' || c == '>' || c == 0x10 || c == 0x12) return 0;
        run_ = letter(c) && c < 0x100 ? run_ + 1 : 0;
        if(run_ >= 3) return 0;
    }
    return from;
}
static bool clip_row(int i, popitem_t *it, expr_t *out)
{
    expr_t const *e = cl[i];
    int const from = value_from(e);
    if(!from) return false;
    char t[120];
    m2_to_linear(e, t, sizeof t);
    size_t const m = sizeof cl_name[i] - 1;
    if(strlen(t) > m) { memcpy(cl_name[i], t, m - 3); strcpy(cl_name[i] + m - 3, "..."); }
    else strcpy(cl_name[i], t);
    it->label = cl_name[i];
    it->value = NULL;
    it->flags = 0;
    if(out) { expr_t *v = m2_copy_range(e, from, e->n); if(v) { cursor_t c = { out, 0 }; m2_insert_expr(&c, v); m2_free(v); } }
    return true;
}
static void clip_make(expr_t *const *work, int nwork)
{
    int max = 0;
    for(int i = 0; i < nwork; i++) max += work[i]->n && work[i]->it[0].kind == IT_GRID && work[i]->step == WK_LET ? (work[i]->it[0].code >> 8) * (work[i]->it[0].code & 255) : 1;
    cl = malloc((size_t)max * sizeof *cl);
    cl_name = malloc((size_t)max * sizeof *cl_name);
    ncl = 0;
    if(!cl || !cl_name) { free(cl); free(cl_name); cl = NULL; cl_name = NULL; return; }
    for(int i = 0; i < nwork; i++) {
        expr_t *const e = work[i];
        if(e->step == WK_LET && e->n && e->it[0].kind == IT_GRID) for(int k = 0; k < (e->it[0].code >> 8) * (e->it[0].code & 255); k++) cl[ncl++] = m2_grid_cell(&e->it[0], k);
        else cl[ncl++] = e;
    }
}

/* "Why?": OK lights a line, UP and DOWN go to the next one there is a text for (cas_why.c), OK again shows it */
#define WHY_HINT "OK: Why?"
static bool why_row(expr_t const *row, char *out)
{
    char t[200];
    if(row->why) {
        char const *why = cas_why_text(row->why - 1);
        if(why) strcpy(out, why);
        return why != NULL;
    }
    if(row->step == WK_LET) return false;
    m2_to_linear(row, t, sizeof t);
    return cas_why_of(t, out, CAS_WHY_MAX);
}
/* the next row there is a text for, from row at by step (1, -1); at itself when there is none */
static expr_t *const *why_rows;            /* the page's copies: a row that isn't shown has none */
static int why_next(expr_t *const *work, int nwork, int from, int step)
{
    char t[CAS_WHY_MAX];
    for(int i = from + step; i >= 0 && i < nwork; i += step) if(!(why_rows && !why_rows[i]) && why_row(work[i], t)) return i;
    return from;
}

static struct { wvline_t *L; int n, max, top, hx, maxx; read_page_t pg; expr_t const *lit; bool why, notes; char title[48]; } v;
#define STEP_PX 36                          /* what UP and DOWN move at least */
static int high(int i) { return wv_line_h(&v.L[i]); }

/* lines from a on that are maths, one under another: = under =, the whole in the middle */
static void line_up(int a, int b)
{
    int left = 0, right = 0;
    int eq[40];
    if(b - a > 40) return;
    for(int i = a; i < b; i++) {
        wvline_t const *l = &v.L[i];
        eq[i - a] = -1;
        int k = l->i0;
        while(k < l->i1 && m2_sign_kind((uint16_t)at(l->e, k)) != 2) k++;
        if(k >= l->i1) continue;
        eq[i - a] = k > l->i0 ? run(l->e, l->i0, k, 0, 0, 0, false, l->big, l->less, false).w : 0;
        if(eq[i - a] > left) left = eq[i - a];
        if(l->w - eq[i - a] > right) right = l->w - eq[i - a];
    }
    int const room = WIDTH - LEFT;
    for(int i = a; i < b; i++) {
        wvline_t *l = &v.L[i];
        if(l->w > room) { l->x = LEFT; continue; }
        if(eq[i - a] < 0 || left + right > room) l->x = LEFT + (room - l->w) / 2;
        else l->x = LEFT + (room - left - right) / 2 + left - eq[i - a];
    }
}
static void lay_out_(expr_t **row, int nrow, int first);
static void lay_out(expr_t **row, int nrow, int first)      /* row[0..first-1]: the question's */
{
    bool const low = m2_lower;
    m2_lower = false;
    lay_out_(row, nrow, first);
    m2_lower = low;
}
static void lay_out_(expr_t **row, int nrow, int first)
{
    FONT_PLACE(FP_NOTES);
    int num = 0;
    bool parts = false;
    v.n = 0;
    page_on_ = true;
    for(int i = 0; i < nrow; i++) {
        if(!row[i]) continue;
        ready(row[i]);
        bool const step = (row[i]->step & 0x3f) == WK_STEP && i >= first && !v.notes;
        int const n0 = v.n;
        bool const part = step && at(row[i], 0) == '(';       /* "(a) Differentiate" has its own letter, and its steps count from 1 */
        parts |= part_letter(row[i]) > 0 && i >= first;
        if(part) num = 0;
        bool only = parts && !num;                            /* the one step of a part has no number */
        for(int k = i + 1; k < nrow && only && step && !part; k++) if(row[k]) {
            ready(row[k]);
            if((row[k]->step & 0x3f) == WK_STEP) { only = at(row[k], 0) == '('; break; }
        }
        v.n = row_lines(row[i], v.L, v.n, v.max, WIDTH - LEFT, step && !part && !only ? ++num : 0);
        for(int k = n0; k < v.n; k++) v.L[k].x += LEFT;
        if(step && v.n > n0 && n0) v.L[n0].up += 4;           /* room above a step's name */
    }
    for(int a = 0; a < v.n; a++) {
        if(v.L[a].kind != LN_MATH && v.L[a].kind != LN_ANS) continue;
        int b = a;
        while(b < v.n && (v.L[b].kind == LN_MATH || v.L[b].kind == LN_ANS)) b++;
        /* a row that was broken keeps its own places */
        for(int k = a; k < b; ) {
            int m = k;
            while(m < b && !(m > k && at(v.L[m].e, v.L[m].i0) != '=') && !(v.L[m].i0 > 0 && m > k && v.L[m].e == v.L[m - 1].e) && !(m + 1 < b && v.L[m + 1].e == v.L[m].e)) m++;
            if(m > k) line_up(k, m);
            while(m < b && ((m + 1 < b && v.L[m + 1].e == v.L[m].e) || (m > a && v.L[m - 1].e == v.L[m].e))) m++;
            k = m > k ? m : k + 1;
        }
        a = b - 1;
    }
    v.maxx = 0;
    for(int i = 0; i < v.n; i++) { int const over = wv_line_w(&v.L[i]) - WIDTH; if(over > v.maxx) v.maxx = over; }
    v.pg = (read_page_t){ v.n, READ_TOP + 2, FR_H + 3, high, true };
    if(v.top > read_last(&v.pg)) v.top = read_last(&v.pg);
}
/* the last line that is there whole, from top y on. Maths is there whole or not at all; words may be cut (*cut: the next line is) */
static int page_last(int y, bool *cut, bool *more)
{
    int i = read_line(&v.pg, v.top);
    bool split = false;                     /* a table is on the page in part */
    *cut = *more = false;
    for(; i < v.n; i++) {
        wvline_t const *l = &v.L[i];
        int const h = high(i);
        if(i > v.top) {
            /* (a small fraction is a dot deeper than it measures; the answer has its shade) */
            if(y + l->up + l->down + (ts < 0 ? 0 : l->kind == LN_ANS ? 3 : 2) > FR_H) {
                *more = true;
                *cut = y < FR_H && (l->kind == LN_NAME || l->kind == LN_TEXT || (l->kind == LN_ANS && l->e->it[l->i0].up));
                for(int k = l->i0; k < l->i1; k++) if(l->e->it[k].kind != IT_CHAR && l->e->it[k].kind != IT_POW) *cut = false;      /* (a fraction is there whole or not at all) */
            }
            /* a name stands with what it is the name of, a table's first row with its last */
            if(l->kind == LN_NAME || (l->kind == LN_LET && !l->rule)) {
                int k = i, room = h, one = 0;
                while(k + 1 < v.n && (v.L[k].kind == LN_NAME ? k == i && v.L[k + 1].kind != LN_NAME : v.L[k].kind == LN_LET && !v.L[k].rule)) { k++; room += high(k); if(!one && v.L[k].kind == LN_LET) one = room; }
                /* (large letters: half a page left empty is worse than a table's first row alone) */
                if(l->kind == LN_NAME) split = one && FR_H - y > 70 && y + one + 2 < FR_H && y + room - high(k) + v.L[k].up + v.L[k].down > FR_H;
                if(split) k = i;
                if(!*more && k > i && y + room - high(k) + v.L[k].up + v.L[k].down + (ts < 0 ? 0 : v.L[k].kind == LN_ANS ? 3 : 2) > FR_H) { *more = true; *cut = false; }
            }
            if(*more) break;
        }
        y += h;
        if(i + 1 < v.n && y >= FR_H) { *more = true; i++; break; }
    }
    return i - 1;
}
/* What stays on the page when it scrolls is moved, not drawn again: drawing it is most of a DOWN. was_top, was_last: the page VRAM has, -1: it
   can't be used. from..to: the lines there are to draw; false: all of it. (v210workviewtest: SIM_MOVECHECK compares the two) */
static int was_top = -1, was_last;
static bool was_cut;
static bool has_rule(int i) { return v.L[i].kind == LN_NAME && v.L[i].e->rule; }
static void wipe(int y0, int y1) { if(y0 < READ_TOP - 1) y0 = READ_TOP - 1; if(y0 < FR_H) drect(FR_X, FR_Y + y0, FR_X + FR_W - 1, FR_Y + (y1 < FR_H ? y1 : FR_H - 1), OS_WHITE); }
static int tall(int a, int b) { int h = 0; while(a < b) h += high(a++); return h; }
static bool by_moving(int last, bool cut, int *from, int *to, int *also)
{
    if(was_top < 0) return false;
    int const t = v.top, up = t > was_top, d = up ? tall(was_top, t) : tall(t, was_top), a = READ_TOP - 1, y = read_y(&v.pg, t);
    if(t == was_top || v.lit || v.maxx || BAR_ON(bar_sees)) return false;
    /* (a table's edge and the answer's shade reach into the line beside them) */
    int const edge = up ? t : was_top;
    if(d > 120 || v.L[edge].kind == LN_ANS || v.L[edge - 1].kind == LN_LET || v.L[edge - 1].kind == LN_ANS || has_rule(edge - 1)) return false;
    uint16_t *const p = gint_vram + DWIDTH * FR_Y;
    if(up) {
        int k = was_last + 1;
        if(y + tall(was_top, k) > FR_H - 6) k--;        /* (its last rows may have been cut off) */
        while(k > t && (v.L[k - 1].kind == LN_LET || has_rule(k - 1))) k--;
        if(k <= t) return false;
        for(int r = a; r < FR_H - d; r++) memcpy(p + DWIDTH * r, p + DWIDTH * (r + d), DWIDTH * 2);
        wipe(a, y - 2);                     /* (a line's ink may stand a row over it or under it) */
        wipe(k > was_last && !was_cut ? FR_H - d : y + tall(t, k) - (k < v.n && v.L[k].kind == LN_ANS ? 2 : 0), FR_H - 1);
        *from = k; *to = last + cut;
    }
    else {
        if(last > was_last || cut || v.L[last].kind == LN_LET || has_rule(last) || (last && has_rule(last - 1))) return false;
        for(int r = FR_H - 1; r >= a + d; r--) memcpy(p + DWIDTH * r, p + DWIDTH * (r - d), DWIDTH * 2);
        wipe(a, y + d - 2);
        *from = t; *to = was_top - 1;
        if(last < was_top) return false;
        wipe(y + tall(t, last) - (v.L[last].kind == LN_ANS ? 2 : 0), FR_H - 1);     /* (that line is drawn again: the ink of the next one stands in it) */
        *also = last;
    }
    drect(FR_X + WIDTH + 1, FR_Y + a, FR_X + FR_W - 1, FR_Y + FR_H - 1, OS_WHITE);
    return true;
}
static void page_(void);
static void page(void)
{
#ifdef M2_HOST
    if(getenv("SIM_MOVECHECK") && was_top >= 0) {
        static uint16_t a[DWIDTH * DHEIGHT];
        int const t = was_top;
        page_();
        memcpy(a, gint_vram, sizeof a);
        bool const did = page_moved;
        was_top = -1;
        page_();
        int x0 = DWIDTH, y0 = -1, x1 = -1, y1 = -1;
        for(int i = 0; i < DWIDTH * DHEIGHT; i++) if(a[i] != gint_vram[i]) { int const x = i % DWIDTH; if(y0 < 0) y0 = i / DWIDTH; y1 = i / DWIDTH; if(x < x0) x0 = x; if(x > x1) x1 = x; }
        if(did) fprintf(stderr, "MOVED %d %d %s %d,%d-%d,%d\n", t, v.top, y0 < 0 ? "same" : "WRONG", x0, y0, x1, y1);
        return;
    }
    was_top = -1;                           /* (what a page says is said whole) */
#endif
    page_();
}
static void page_(void)
{
    FONT_PLACE(FP_NOTES);
    letters_on(true);
    page_on_ = true;
    m2_clip(READ_TOP - 1, FR_H - 1);
    clip_a = READ_TOP - 1; clip_b = FR_H - 1;
    int y = read_y(&v.pg, v.top), first = read_line(&v.pg, v.top), end, also = -1;
    bool cut, more;
    int const last = page_last(y, &cut, &more);
    page_moved = by_moving(last, cut, &first, &end, &also);
    if(page_moved) y += tall(v.top, first);
    else {
        end = last + cut;
        os_clear();
        db_status_more(v.title[0] ? TR(v.title) : TR("Working"), NULL);
        { FONT_PLACE(FP_BAR); if(v.why) os_text(FR_X + at_right(380) - os_text_width(OSF_MENU, WHY_HINT), FR_Y + 3, OSF_MENU, 0xad55, WHY_HINT); }
        if(v.top && BAR_CAN(bar_open)(y, (uint32_t)v.top, BAR_PAGE)) {      /* V220TOPBAR: what has gone off the top shows through it */
            while(first > 0 && y > 0) y -= high(--first);
            m2_clip(0, FR_H - 1);
            clip_a = 0;
        }
    }
    was_top = v.top; was_last = last; was_cut = cut;
#ifdef M2_HOST
    /* the rows that aren't there whole: what a Working says doesn't depend on where the page ends */
    for(int i = 0; i < v.n; i++) if(!v.L[i].i0 && (v.L[i].kind == LN_LET || v.L[i].kind == LN_NAME || v.L[i].i1 < v.L[i].e->n || i < v.top || i > last)) say_row(v.L[i].e);
#endif
    for(int i = first; i <= end || also >= 0; i++) {
        if(i > end) { y += tall(i, also); i = also; also = -1; }
        wvline_t const *l = &v.L[i];
        int const h = high(i);
        lit_line = v.lit && l->e == v.lit;
        if(lit_line) {
            int const b = y + h - 2 < FR_H ? y + h - 2 : FR_H - 1;
            drect(FR_X, FR_Y + y - 1, FR_X + WIDTH, FR_Y + b, OS_BLACK);
            theme_sel_rect(FR_X, FR_Y + y - 1, FR_X + WIDTH, FR_Y + b);
        }
        int const over = wv_line_w(l) - WIDTH, hx = over <= 0 ? 0 : v.hx < over ? v.hx : over;
        bool const low = m2_lower;
        m2_lower = false;
        if(i <= last || page_row(y, h, READ_TOP, TO_PAGE)) draw_line(l, l->x - hx, y, lit_line ? OS_WHITE : OS_BLACK);
        m2_lower = low;
        page_row_end();
        if(hx > 0) wv_scroll_mark(2, y + l->up, true);
        if(over > hx) wv_scroll_mark(WIDTH - 12, y + l->up, false);
        y += h;
    }
    lit_line = false;
    read_bar(&v.pg, v.top);
    if(more) for(int k = 0; k < 5; k++) drect(FR_X + FR_W - 13 + k, FR_Y + FR_H - 7 + k, FR_X + FR_W - 5 - k, FR_Y + FR_H - 7 + k, BLUE);      /* there is more below */
    m2_clip(23, FR_H - 1);
    rt_sign();
    if(rt_signed()) was_top = -1;           /* (the next key takes it away again) */
}
/* the lines of e on the page, all of them if they fit */
static void in_sight(expr_t const *e)
{
    int a = 0, b;
    while(a < v.n && v.L[a].e != e) a++;
    for(b = a; b < v.n && v.L[b].e == e; b++) ;
    if(a == v.n) return;
    while(v.top < read_last(&v.pg) && read_fits(&v.pg, v.top) < b) v.top++;
    while(v.top > 0 && v.top > a) v.top--;
}

/* u=, dv/dx=, du/dx=, v= under one another (a form's own lines): the table they are everywhere else */
static int let_head(expr_t const *e)        /* 1 u, 2 v, 3 du/dx, 4 dv/dx; 0: neither */
{
    int const k = e->step & 0x3f;
    if((k && k != WK_LINE) || e->step & WK_END) return 0;
    int const c = at(e, 0);
    if((c == 'u' || c == 'v') && at(e, 1) == '=') return c == 'u' ? 1 : 2;
    int top;
    int const n = typed_rate(e, 0, &top);
    return n == 5 && at(e, 5) == '=' && (at(e, 1) == 'u' || at(e, 1) == 'v') ? at(e, 1) == 'u' ? 3 : 4 : 0;
}
static void let_table(expr_t **row, int n)
{
    for(int i = 0; i + 3 < n; i++) {
        int at_[5] = { 0 };
        for(int k = 0; k < 4 && row[i + k]; k++) at_[let_head(row[i + k])] = k + 1;
        if(!at_[1] || !at_[2] || !at_[3] || !at_[4]) continue;
        bool const parts = at_[4] < at_[2];         /* dv/dx is chosen, v found from it */
        int const place[4] = { 1, parts ? 4 : 2, 3, parts ? 2 : 4 };
        expr_t *t = m2_new(NULL, 0, false);
        if(!t) return;
        cursor_t c = { t, 0 };
        m2_insert_grid(&c, 2, 2);
        for(int k = 0; k < 4; k++) { cursor_t d = { m2_grid_cell(&t->it[0], k), 0 }; m2_insert_expr(&d, row[i + at_[place[k]] - 1]); }
        t->step = WK_LET;
        t->why = row[i]->why;
        for(int k = 0; k < 4; k++) { m2_free(row[i + k]); row[i + k] = NULL; }
        row[i] = t;
        i += 3;
    }
}
/* the same line twice, one under the other */
static bool same_line(expr_t const *a, expr_t const *b)
{
    if(!a->n || a->n != b->n || (a->step & 0x3f) == WK_LET || (b->step & 0x3f) == WK_LET || (a->step & 0x3f) == WK_STEP || a->it[0].kind == IT_GRID) return false;
    char s[300], t[300];
    m2_to_linear(a, s, sizeof s);
    m2_to_linear(b, t, sizeof t);
    return !strcmp(s, t);
}
/* "= A" and right under it "dy/dx = A": the first says nothing more. Where "= A" begins in it (behind a step's name), -1: no such rows */
static int said_again(expr_t const *a, expr_t const *b)
{
    int k = 0;
    int from = (a->step & 0x3f) == WK_STEP ? a->lab : 0;
    while(from && (at(a, from) == ':' || at(a, from) == ' ')) from++;
    if(at(a, from) != '=' || (a->step & 0x3f) == WK_ANS || a->step & WK_END) return -1;
    while(k < b->n && at(b, k) != '=') k++;
    if(!k || k > 7 || b->n - k != a->n - from || (b->step & 0x3f) == WK_LET) return -1;
    char s[300], t[300];
    expr_t tail = *b, first = *a;
    tail.it = b->it + k; tail.n = tail.cap = b->n - k;
    first.it = a->it + from; first.n = first.cap = a->n - from;
    m2_to_linear(&first, s, sizeof s);
    m2_to_linear(&tail, t, sizeof t);
    return strcmp(s, t) ? -1 : from;
}
#define WORK_ROOM 40000     /* bytes: a long one takes 30000 at most, its rows' copies with it */
void working_view(expr_t const *q, expr_t *const *work, int nwork)
{
    char title[48];
    snprintf(title, sizeof title, "%s", strncmp(working_title, "Working: ", 9) ? working_title : working_title + 9);
    working_title[0] = 0;
    memset(&v, 0, sizeof v);
#ifdef M2_HOST
    said = 0;
#endif
    v.notes = working_notes;
    working_notes = false;
    /* the rows: the verb, the question, the Working's: copies, for they are changed. What they and their drawing take is asked for first, and held
       while the letters come from their part: nothing later on finds the heap full */
    int const nrow = nwork + 2;
    void *room = malloc(WORK_ROOM + (size_t)nrow * 512);
    if(!room) { popup_message("Not enough memory", NULL, NULL); return; }
    letters_on(true);
    free(room);
    expr_t **row = calloc((size_t)nrow, sizeof *row);
    v.max = 6 * nrow + 40;
    v.L = malloc((size_t)v.max * sizeof *v.L);
    if(!row || !v.L) { free(row); free(v.L); return; }
    char const *verb;
    row_log(q, "WORKQ");
    own_letters = false;
    row[1] = question(q, &verb);
    if(row[1] && !verb) {
        as_drawn(row[1], q, title[0]);
        for(int i = 0; i < q->n && !verb && !title[0]; i++) if(at(q, i) == '=' || at(q, i) == '<' || at(q, i) == '>' || at(q, i) == 0x10 || at(q, i) == 0x12) verb = "Solve";       /* sin x = 1/2 */
    }
    else if(row[1] && m2_lower && os_extras && !own_letters) shown_letters(row[1]);
    if(title[0]) verb = title;
    if(v.notes && title[0]) { memcpy(v.title, title, sizeof v.title); verb = NULL; }      /* a page to read has its name in the bar */
    if(verb || (q->n && !v.notes)) {
        row[0] = m2_new(NULL, 0, false);
        if(row[0]) {
            cursor_t c = { row[0], 0 };
            m2_insert_string(&c, TR(verb ? verb : "Work out"));
            row[0]->step = WK_STEP;
            row[0]->lab = (uint8_t)row[0]->n;
            for(int i = 0; i < row[0]->n; i++) row[0]->it[i].up = 1;
        }
    }
    if(row[1] && title[0]) {                /* "Proof: Sums" with nothing typed: the title is enough */
        char t[120];
        m2_to_linear(row[1], t, sizeof t);
        if(!strcmp(t, title) || !strcmp(t, TR(title))) m2_clear(row[1]);
    }
    if(row[1] && !row[1]->n) { m2_free(row[1]); row[1] = NULL; }
    for(int i = 0; i < nwork; i++) { row_log(work[i], "WORK"); row[i + 2] = m2_copy(work[i], NULL, 0); }
    if(row[1]) {
        /* a form's "y =" with "y = x²" typed behind it: said once */
        int eq = 0;
        while(eq < row[1]->n && at(row[1], eq) != '=') eq++;
        if(at(row[1], eq + 2) == '=' && (at(row[1], eq + 1) == 'Y' || at(row[1], eq + 1) == 'y' || at(row[1], eq + 1) == 0x90)) m2_delete_range(row[1], eq + 1, eq + 3);
        lists(row[1]);
        bars(row[1]);
        raised_fraction(row[1]);
        work_kind(row[1]);
        if((row[1]->step & 0x3f) == WK_STEP) { row[1]->step = WK_NOTE; row[1]->lab = 0; }        /* ("Graph: y1=x²": what is given is no step) */
        /* "y = x²-2x" is the first line: not "x²-2x" over it too */
        char s[300], t[300];
        if(nwork && at(work[0], 1) == '=' && work[0]->n == row[1]->n + 2) {
            expr_t tail = *work[0];
            tail.it += 2; tail.n = tail.cap = tail.n - 2;
            m2_to_linear(row[1], s, sizeof s);
            m2_to_linear(&tail, t, sizeof t);
            if(!strcmp(s, t)) { m2_free(row[1]); row[1] = NULL; }
        }
    }
    for(int i = 2; i < nrow; i++) if(row[i]) lists(row[i]);
    if(!v.notes && nwork) {
        work_names(row + 2, nwork);
        let_table(row + 2, nwork);
        /* a caller that marks no answer: the last line of maths is it */
        bool said = false;
        for(int i = 2; i < nrow && !said; i++) said = row[i] && (row[i]->step & WK_END || (row[i]->step & 0x3f) == WK_ANS);
        expr_t *last = row[nrow - 1];
        if(!said && last && last->n) {
            work_kind(last);
            int const k = last->step & 0x3f;
            if(k == WK_LINE || (k == WK_STEP && last->lab < last->n)) last->step |= WK_END;
        }
    }
    for(int i = 2; i + 1 < nrow; i++) if(row[i] && row[i + 1]) {
        int const from = said_again(row[i], row[i + 1]);
        if(same_line(row[i], row[i + 1])) { m2_free(row[i]); row[i] = NULL; }
        else if(from > 0) m2_delete_range(row[i], row[i]->lab, row[i]->n);
        else if(!from) { m2_free(row[i]); row[i] = NULL; }
    }
    why_rows = row + 2;
    int lit = -1;
    v.why = os_extras && !v.notes && nwork > 0 && PART_QUIET(cas) && why_next(work, nwork, -1, 1) >= 0;
    if(os_extras && nwork > 0) clip_make(work, nwork);
    expr_t const *at_e = NULL;              /* laid out again: what the first line on show began with */
    int at_i = 0;
    key_wait_release();
    anim_settle(24, FR_H - 1);
    letters_on(true);
    if(ts < 0) for(int i = 0; i < nrow; i++) if(row[i]) {        /* (Casio's letters: maths of the words' size) */
        m2_set_small(row[i]);
        if(row[i]->n && row[i]->it[0].kind == IT_GRID) for(int k = 0; k < (row[i]->it[0].code >> 8) * (row[i]->it[0].code & 255); k++) m2_set_small(m2_grid_cell(&row[i]->it[0], k));
    }
    lay_out(row, nrow, 2);
    bool same = false;                      /* a key that moved nothing: the page is there already */
    while(v.n) {
        if(!same) {
            page();
            dupdate();
        }
        same = false;
        if(cl) clip_offer_rows(ncl, ncl - 1, clip_row);
        int const k = key_wait();
        if(v.why && (k == K_OK || (lit >= 0 && (k == K_UP || k == K_DOWN || k == K_BACK)))) {
            char t[CAS_WHY_MAX];
            if(k == K_BACK) lit = -1;
            else if(lit >= 0 && k == K_OK) {
                if(why_row(work[lit], t)) { popup_tip = true; popup_message3("Why?", t, NULL, page); }
            }
            else if(lit >= 0) lit = why_next(work, nwork, lit, k == K_UP ? -1 : 1);
            else {                          /* the first one on the page */
                int r = -1;
                for(int i = 0; i < nwork; i++) if(v.L[v.top].e == row[i + 2]) r = i - 1;
                lit = why_next(work, nwork, r, 1);
                if(lit < 0 || lit == r) lit = why_next(work, nwork, nwork, -1);
            }
            v.lit = lit >= 0 ? row[lit + 2] : NULL;
            if(v.lit) in_sight(v.lit);
        }
        else if(k == K_UP || k == K_DOWN || k == K_PGUP || k == K_PGDOWN) {
            int const was = v.top, from = read_line(&v.pg, was), last = read_last(&v.pg);
            v.top = read_key(&v.pg, k, was);
            /* a press moves two lines of words or one of maths, not one short line */
            int moved = 0;
            if(k == K_DOWN) for(int i = from; i < read_line(&v.pg, v.top) || (moved < STEP_PX && v.top < last); i++) { if(i >= read_line(&v.pg, v.top)) v.top++; moved += high(i); }
            if(k == K_UP) for(int i = from - 1; i >= read_line(&v.pg, v.top) || (moved < STEP_PX && v.top > 0); i--) { if(i < read_line(&v.pg, v.top)) v.top--; if(i < 0) { v.top = 0; break; } moved += high(i); }
#ifdef M2_HOST                              /* (the simulator says each page again where a test reads them) */
            same = v.top == was && !(sim_log_on && sim_log_on());
#else
            same = v.top == was;
#endif
            continue;
        }
        else if(k == K_LEFT) { v.hx -= 24; if(v.hx < 0) v.hx = 0; }
        else if(k == K_RIGHT) { v.hx += 24; if(v.hx > v.maxx) v.hx = v.maxx; }
        else if(k == K_PLUS || k == K_MINUS || k == K_TOOLS) {
            wvline_t const was = v.L[v.top];
            if(rt_tools(k, page)) {
                at_e = v.top ? was.e : NULL; at_i = was.i0;
                letters_on(true);
                v.top = 0;
                lay_out(row, nrow, 2);
                for(int i = 0; at_e && i < v.n; i++) if(v.L[i].e == at_e && v.L[i].i0 <= at_i) v.top = i;
                if(v.top > read_last(&v.pg)) v.top = read_last(&v.pg);
            }
            else if(k == K_TOOLS && !rt_smooth()) break;
        }
        else if(k != K_SHIFT && k != K_ALPHA) break;
        was_top = -1;                       /* (the next page is drawn whole) */
    }
    was_top = -1;
    why_rows = NULL;
    for(int i = 0; i < nrow; i++) if(row[i]) m2_free(row[i]);
    free(row);
    free(v.L);
    v.L = NULL;
    v.lit = NULL;
    clip_offer_drop();
    free(cl); free(cl_name);
    cl = NULL; cl_name = NULL;
}
