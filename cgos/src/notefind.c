#include "notefind.h"
#include "sci.h"
#include "cs.h"
#include "cudb.h"
#include "board.h"
#include "database.h"
#include "os.h"
#include "osfont.h"
#include "inflate.h"
#include "slide.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Formulae's text (cgos/sheets), for its pages (dblearn.c) too. V210PACK: here, as a search looks into it and is no part */
extern int const sheets_len, sheets_zlen;
extern uint8_t const sheets_z[];
char *sheets_text(int *len)                 /* (for the searches too, notefind.c: sheet after sheet, each ends with a 0) */
{
    char *t = malloc(sheets_len);
    *len = sheets_len;
    if(t && zinflate_packed((uint8_t *)t, sheets_len, sheets_z, sheets_zlen) != sheets_len) { free(t); t = NULL; }
    return t;
}

static char *all[NSRC];                     /* a source's text, from the first look into it until its memory is wanted */
static int all_len[NSRC];
static bool all_used;                       /* (until notes_free) */
static char const *text_of(int s)
{
    all_used = true;
    if(all[s]) return all[s];
    int *l = &all_len[s];
    all[s] = s == NS_CHEM ? PART_TEXTS(sci_chem_notes, l) : s == NS_BIO ? PART_TEXTS(sci_bio_notes, l) : s == NS_PHYS ? PART_TEXTS(sci_phys_notes, l)
           : s == NS_GCSE ? PART_TEXTS(sci_gcse_notes, l) : s == NS_CS ? PART_TEXTS(cs_facts_notes, l) : sheets_text(l);
    return all[s];
}
bool note_ready(uint32_t src)
{
    for(int s = 0; s < NSRC; s++) if(src >> s & 1 && !all[s]) return text_of(s) != NULL;
    return false;
}

//--- The words -----------------------------------------------------------------------------------------------------

#define NW 8
static struct { char w[NW][32]; int8_t len[NW], stem[NW]; int n; uint32_t first; } wd;
/* Where in a text a word of the search begins, a bit for every 64 bytes: only the lines there are looked at (scan) */
static uint32_t (*marks)[32], *near;        /* (a text is less than 64 KB) */
static uint32_t marked;                     /* the texts whose marks are of these words, or of what these began as */
void note_words(char const (*w)[32], int8_t const *stem, int n)
{
    /* a word more letters of which are typed begins nowhere else than before (but for its other forms): the marks stay */
    bool longer = n == wd.n;
    for(int j = 0; longer && j < n; j++) longer = !strcmp(wd.w[j], w[j]) || (wd.len[j] > 2 && !strncmp(wd.w[j], w[j], (size_t)wd.len[j]) && (stem[j] >= 4 ? stem[j] : 99) >= wd.len[j]);
    if(!longer) marked = 0;
    wd.n = n < NW ? n : NW;
    wd.first = 0;
    for(int j = 0; j < wd.n; j++) {
        snprintf(wd.w[j], sizeof wd.w[j], "%s", w[j]);
        wd.len[j] = (int8_t)strlen(wd.w[j]);
        wd.stem[j] = stem[j] >= 4 && stem[j] < wd.len[j] ? stem[j] : wd.len[j];
        wd.first |= 1u << (*w[j] & 31);
    }
}
static inline bool letter(int c) { return ((c | 32) >= 'a' && (c | 32) <= 'z') || (c >= '0' && c <= '9'); }
static inline bool two_bytes(uint8_t c) { return (c >= 0xe5 && c <= 0xe7) || c == 0x7f; }     /* a sign of Casio's: its second byte is no letter */
/* word j at p, where a word of the text begins: 0 no, 1 another form of it, 2 its start, 3 the word itself; *n: its letters that are the same */
static int is_word(char const *p, char const *e, int j, int *n)
{
    int k = 0, l = wd.len[j];
    while(k < l && p + k < e && (p[k] | 32) == wd.w[j][k]) k++;
    *n = k;
    if(k == l) {
        bool const s = p + k < e && (p[k] | 32) == 's' && l > 2;
        if(p + k + s >= e || !letter(p[k + s])) return 3;
        return l > 2 ? 2 : 0;
    }
    if(k < wd.stem[j]) return 0;
    *n = wd.stem[j];
    for(k = wd.stem[j]; p + k < e && letter(p[k]); ) k++;
    return k <= l + 4;
}
/* HOME's search goes through all 60 KB: this is its one loop over them */
static char const *near_of;
static bool scan(int src)                   /* false: there is no such text */
{
    char const *const s = text_of(src);
    if(!s || (!marks && !(marks = malloc(NSRC * sizeof *marks)))) return false;
    near = marks[src];
    near_of = s;
    if(marked >> src & 1) return true;
    marked |= 1u << src;
    uint8_t cls[256];                       /* 1 a letter, 3 one that a word begins with, 2 a sign's first byte */
    for(int c = 0; c < 256; c++) cls[c] = (uint8_t)(two_bytes((uint8_t)c) ? 2 : c > 127 || !letter(c) ? 0 : wd.first >> (c & 31) & 1 ? 3 : 1);
    memset(near, 0, sizeof *marks);
    int n;
    for(char const *p = s, *e = s + all_len[src]; p < e; ) {
        int const c = cls[(uint8_t)*p];
        if(!c) { p++; continue; }
        if(!(c & 1)) { p += 2; continue; }
        if(c == 3) for(int j = 0; j < wd.n; j++) if(is_word(p, e, j, &n)) { int const b = (int)(p - s) >> 6 & 1023; near[b >> 5] |= 1u << (b & 31); break; }
        do p++; while(cls[(uint8_t)*p] & 1);
    }
    return true;
}
/* V210PERF: 60 KB unpacked, 45 ms: they stay for the next search until their memory is wanted (subject.c, notes_give) */
void notes_free(void) { all_used = false; marked = 0; }
uint32_t note_texts_held(void)
{
    uint32_t n = 0;
    if(!all_used) for(int s = 0; s < NSRC; s++) if(all[s]) n += (uint32_t)all_len[s];
    return n;
}
bool note_texts_has(void const *p)
{
    for(int s = 0; s < NSRC; s++) if(p && all[s] == p) return !all_used;
    return p && marks == p && !all_used;
}
void note_texts_give(void)
{
    for(int s = 0; s < NSRC; s++) { free(all[s]); all[s] = NULL; }
    free(marks);
    marks = NULL;
    marked = 0;
}
static bool any_near(char const *s, char const *e)
{
    for(int b = (int)(s - near_of) >> 6, l = (int)(e - near_of) >> 6; b <= l; b++) if(near[b >> 5 & 31] >> (b & 31) & 1) return true;
    return false;
}
/* the words a line has, a bit each; *score: how well */
static int line_has(char const *p, char const *e, int *score)
{
    int has = 0, best[NW] = { 0 }, n;
    for(bool in = false; p < e; p++) {
        if(two_bytes((uint8_t)*p)) { p++; in = false; continue; }
        bool const l = letter(*p);
        if(l && !in && wd.first >> (*p & 31) & 1)
            for(int j = 0; j < wd.n; j++) { int k = is_word(p, e, j, &n); if(k > best[j]) best[j] = k; }
        in = l;
    }
    *score = 0;
    for(int j = 0; j < wd.n; j++) if(best[j]) { has |= 1 << j; *score += best[j]; }
    return has;
}
int note_mark(char const *t, int i, int *end)
{
    for(bool in = false; t[i]; i++) {
        if(two_bytes((uint8_t)t[i]) && t[i + 1]) { i++; in = false; continue; }
        bool const l = letter(t[i]);
        int most = 0, n;
        if(l && !in) for(int j = 0; j < wd.n; j++) if(is_word(t + i, t + strlen(t), j, &n) && n > most) most = n;
        if(most) { *end = i + most; return i; }
        in = l;
    }
    return -1;
}

//--- The pages ----------------------------------------------------------------------------------------------------------

static note_hit_t *hits;
static int nhits, most_hits;
static void add(note_hit_t h)               /* (equally good: in their order) */
{
    int at = nhits;
    while(at > 0 && hits[at - 1].score < h.score) at--;
    if(at == most_hits) return;
    if(nhits < most_hits) nhits++;
    memmove(hits + at + 1, hits + at, (size_t)(nhits - 1 - at) * sizeof *hits);
    hits[at] = h;
}
static int bits(int m) { int n = 0; for(; m; m &= m - 1) n++; return n; }

/* one page: its lines end with sep; empty: those without a letter count too. It is found by its best line, if the page has the words */
static void look(note_hit_t h, char const *s, char sep, bool empty, int need)
{
    int has = 0, best = -1, line = 0;
    if(!any_near(s, s + strlen(s))) return;
    while(*s) {
        char const *e = strchr(s, sep);
        if(!e) e = s + strlen(s);
        int v = 0, m = any_near(s, e) ? line_has(s, e, &v) : 0;
        has |= m;
        v += 32 * bits(m);
        if(m && v > best) { best = v; h.line = (int16_t)line; h.s = s; h.len = (uint16_t)(e - s); }
        line += empty || e > s;
        s = e + (*e != 0);
    }
    if(!has || bits(has) < need) return;
    h.score = (uint8_t)(best > 255 ? 255 : best);
    add(h);
}
/* a sheet of formulae: each of its lines is a formula of its own, and its heading says what it is about */
static void look_sheet(int sheet, int item, int need)
{
    if(!scan(NS_SHEETS)) return;
    char const *s = text_of(NS_SHEETS);
    for(; sheet; sheet--) s += strlen(s) + 1;
    int head = 0, hv = 0, v;
    for(int line = 0; *s; line++, s++) {
        char const *const at = s, *const e = strchr(s, '\n');       /* (every line ends with one) */
        s = e;
        if(*at == '[' || e - at < 3) continue;                      /* (what opens a screen, an empty line) */
        int m = (v = 0, any_near(at, e)) ? line_has(at, e, &v) : 0, both = m;
        if(*at == '#') { head = m; hv = v; }
        else {
            /* (under a heading that has them all already, its lines would only say it again) */
            if(!(m & ~head) && bits(head) >= need) continue;
            both |= head;
            if(m & ~head && head & ~m) v += hv;
        }
        if(!m || bits(both) < need) continue;
        v += 32 * bits(both);
        add((note_hit_t){ .id = (int16_t)item, .line = (int16_t)line, .src = NS_SHEETS, .page = true, .score = (uint8_t)(v > 255 ? 255 : v), .s = at, .len = (uint16_t)(e - at) });
    }
}
static void look_all(uint32_t src, int need)
{
    for(int i = NS_CHEM; i <= NS_GCSE; i++) if(src >> i & 1) {
        if(!scan(i)) continue;
        char const *s = text_of(i);
        sci_subject_t const *const sj = i == NS_CHEM ? &sci_chem : i == NS_BIO ? &sci_bio : i == NS_PHYS ? &sci_phys : &sci_gcse;
        note_hit_t h = { .id = (int16_t)sci_first(sj), .src = (uint8_t)i };
        for(char const *end = s + all_len[i]; s < end; h.id++) for(int page = 0; page < 2; page++, s += strlen(s) + 1) {
            h.page = page;
            if(*s) look(h, s, page ? '\n' : '|', true, need);
        }
    }
    if(src >> NS_CS & 1 && scan(NS_CS)) {
        char const *s = text_of(NS_CS);
        note_hit_t h = { .src = NS_CS, .page = true };
        for(char const *end = s + all_len[NS_CS]; s < end; h.id++, s += strlen(s) + 1) look(h, s, '|', false, need);
    }
    if(!(src >> NS_SHEETS & 1)) return;
    board_t const *b = board();
    for(int r = 0; r < b->nrow; r++) {
        int const i = b->row[r];
        if(i < 3) look_sheet(b->sheet[i], i, need);
        if(i == 6) { look_sheet(SH_LDS, 7, need); look_sheet(SH_WORDS, 8, need); }
    }
}
/* V300WORTHFIX1: the line of one page that has what was typed (its lines end with '|'), for a page that was found by its name or keywords: rarer
   words say more, a heading a little more; words of the name say nothing. -1: none */
int note_best_line(int src, int id, char const *name)
{
    if(!wd.n || !scan(src)) return -1;
    char const *s = text_of(src), *const end = s + all_len[src];
    for(; id > 0 && s < end; id--) s += strlen(s) + 1;
    if(s >= end) return -1;
    int v, count[NW] = { 0 }, best = 0, at = -1;
    int const own = line_has(name, name + strlen(name), &v);
    for(int pass = 0; pass < 2; pass++) {
        int line = 0;
        for(char const *p = s, *e; *p; p = e + (*e != 0)) {
            if(!(e = strchr(p, '|'))) e = p + strlen(p);
            int const m = line_has(p, e, &v) & ~own;
            int score = m && *p == '#' ? 4 : 0;
            for(int j = 0; j < wd.n; j++) if(m >> j & 1) { if(pass) score += 64 / count[j]; else count[j]++; }
            if(pass && score > best) { best = score; at = line; }
            line += e > p;
        }
    }
    return at;
}
int note_find(uint32_t src, note_hit_t *out, int max, bool loose)
{
    hits = out;
    most_hits = max;
    nhits = 0;
    if(!wd.n) return 0;
    for(int need = wd.n; !nhits && need * 2 > wd.n && (need == wd.n || (loose && need > 1)); need--) look_all(src, need);
    return nhits;
}

//--- A line in a row -------------------------------------------------------------------------------------------------------

/* The templates of the sciences (sci.h: fraction, root, power ...) on one line */
static char *o_, *o_end;
static void out(char const *s, int n) { while(n-- > 0 && o_ < o_end) *o_++ = *s++; }
static char const *maths(char const *s, char const *e);
static bool plain(char const *a) { for(; a < o_; a++) if(!letter(*a) && !two_bytes((uint8_t)*a) && (uint8_t)*a < 0x80) return false; return true; }
/* a box of a template, in brackets where it needs them on a line */
static char const *boxed(char const *s, char const *e, bool drop)
{
    char *a = o_;
    s = maths(s, e);
    if(drop) o_ = a;
    else if(!plain(a) && o_ + 2 < o_end) { memmove(a + 1, a, (size_t)(o_ - a)); *a = '('; o_++; *o_++ = ')'; }
    return s;
}
static char const *maths(char const *s, char const *e)       /* to the end of its box, and past it */
{
    while(s < e) {
        uint8_t const c = (uint8_t)*s;
        if(c == 2) return s + 1;
        if(two_bytes(c) && s + 1 < e) { out(s, 2); s += 2; continue; }
        s++;
        if(c == 1) { s = boxed(s, e, false); out("/", 1); s = boxed(s, e, false); }
        else if(c == 3) { out("\x86", 1); s = boxed(s, e, false); }
        else if(c == 4) {                   /* (a whole number as the units have it: small) */
            char const *d = s;
            while(d < e && *d >= '0' && *d <= '9') d++;
            if(d > s && d < e && *d == 2) { for(; s < d; s++) out((char[2]){ '\xe5', (char)(0xc0 + *s - '0') }, 2); s++; }
            else { out("^", 1); s = boxed(s, e, false); }
        }
        else if(c == 5) { out("|", 1); s = maths(s, e); out("|", 1); }
        else if(c == 6) { out("log", 3); s = boxed(s, e, false); out(" ", 1); s = boxed(s, e, false); }
        else if(c == 7) { out("\xe6\xbb", 2); s = maths(s, e); out(" dx", 3); s = boxed(s, e, true); s = boxed(s, e, true); }
        else if(c == '\t') out("   ", 3);
        else out(s - 1, 1);
    }
    return s;
}
/* Computer Science's signs (cs.h); the bar of a NOT is left out */
static void signs(char const *s, char const *e)
{
    if(s < e && (*s == '#' || *s == '.')) s++;
    for(; s < e; s++) {
        if(*s == 1) out("NOT ", 4);
        else if(*s == 2) continue;
        else if(*s == 3) out(" XOR ", 5);
        else if(*s == 4) out(".", 1);
        else if(*s == 5) out(" ", 1);
        else if(*s == 7) out("\x7f\x53", 2);
        else out(s, 1);
    }
}
/* V210SHEETS: a line of a sheet as it is typed ($$S_n=1/2*n(a+l)$$) in a row's plain letters: Sₙ=1/2n(a+l) */
static int plain_maths(char const *s, char const *e, char *u, int size)
{
    static char const low[] = "0123456789n+-", sub[] = "\x80\x81\x82\x83\x84\x85\x86\x87\x88\x89\x99\x8a\x8b";
    int n = 0;
    bool lowered = false, lim = false, in = false;
    while(s < e && (*s == '#' || *s == ' ')) s++;
    bool const row = s < e && *s == '|';                /* (of a table) */
    for(int left; (left = (int)(e - s)) > 0 && n < size - 8; s++) {
        if(*s == '$' || *s == '"') { in ^= *s == '$' && s[1] != '$'; continue; }
        if(in && left > 3 && n && u[n - 1] > ' ' && u[n - 1] != '(' && (!memcmp(s, "sin", 3) || !memcmp(s, "cos", 3) || !memcmp(s, "tan", 3))) { u[n++] = ' '; memcpy(u + n, s, 3); n += 3; s += 2; continue; }      /* 2bc cos(A) */
        if(*s == '\n') { u[n++] = ' '; continue; }
        if(*s == '\\' && left > 1) { u[n++] = *++s; continue; }
        if(*s == '|' && row) { if(n && left > 1) n += sprintf(u + n, "  "); continue; }
        if(*s == '*') { if(left > 1 && s[1] == 'd') u[n++] = ' '; continue; }
        if(left > 7 && !memcmp(s, "col(", 4)) { u[n++] = s[4]; u[n++] = 'C'; u[n++] = s[6]; s += 7; continue; }
        if(left > 5 && !memcmp(s, "vec(", 4)) { u[n++] = s[4]; s += 5; continue; }
        if(left > 4 && !memcmp(s, "lim(", 4)) { lim = true; n += sprintf(u + n, "lim "); while(s < e && *s != ',') s++; continue; }
        if(left > 4 && !memcmp(s, "\xe2\x88\xab_", 4)) {      /* an integral: without its ends */
            memcpy(u + n, s, 3);
            n += 3;
            while(s < e && *s != ' ') s++;
            continue;
        }
        if(*s == '^' && left > 2 && s[1] >= '0' && s[1] <= '9') {
            int const d = *++s - '0';
            n += d == 2 || d == 3 ? sprintf(u + n, "\xc2%c", 0xb0 + d) : sprintf(u + n, "\xe2\x81%c", 0xb0 + d);
            continue;
        }
        bool const one = *s == '_';
        if(one && left > 2 && *++s == '(') { lowered = true; continue; }
        if(lowered && *s == ')') { lowered = false; continue; }
        char const *const c = one || lowered ? strchr(low, *s) : NULL;
        if(c && *c) n += sprintf(u + n, "\xe2\x82%c", sub[c - low]);
        else u[n++] = *s;
    }
    if(lim && n && u[n - 1] == ')') n--;
    return n;
}
int note_line(note_hit_t const *h, char *to, int size, int room)
{
    #define DOTS_ "\xe5\x94"
    char t[420], u[200];
    char const *s = h->s, *e = h->s + h->len;
    char own[420];
    if(lang_cur && h->src < NS_SHEETS && h->len < sizeof own) {   /* V200LANGTEXT: the line as its page has it; what was searched is the English */
        memcpy(own, s, h->len);
        own[h->len] = 0;
        s = TR(own);
        if(s == own && (*own == '#' || *own == '.')) s = TR(own + 1);
        e = s + strlen(s);
    }
    o_ = t;
    o_end = t + sizeof t - 1;
    if(h->src >= NS_TOPIC) {                /* V210NOTES: a heading, as it was typed */
        int k = 0;
        for(; s < e && k < (int)sizeof u - 1; s++) if(*s != '$' && *s != '*') u[k++] = *s;
        cudb_text(u, k, t, sizeof t);
        o_ = t + strlen(t);
    }
    else if(h->src == NS_SHEETS) {
        if(s < e && e[-1] == ':' && e[1] == '$' && e[2] == '$') e = strchr(e + 1, '\n');         /* (what it says is the formula under it) */
        cudb_text(u, plain_maths(s, e, u, sizeof u), t, sizeof t);
        o_ = t + strlen(t);
    }
    else if(h->src == NS_CS) signs(s, e);
    else { if(s < e && *s == '#') s++; while(s < e) s = maths(s, e); }
    *o_ = 0;
    if(!room) { snprintf(to, size, "%s", t); return 0; }
    /* a long one from a word so far before the first of the search that both are in view */
    int from = 0, end = 0, m = note_mark(t, 0, &end);
    if(m > 0 && os_text_raw_width(OSF_MENU, t) > room) {
        char const was = t[end];
        t[end] = 0;
        if(os_text_raw_width(OSF_MENU, t) > room * 3 / 4)
            for(from = m; from > 0; ) {
                int b = from - 1;
                while(b > 0 && t[b - 1] != ' ') b--;
                if(os_text_raw_width(OSF_MENU, t + b) > room / 2) {        /* (no nearer than that, but when all that follows is in view) */
                    t[end] = was;
                    bool const all = os_text_raw_width(OSF_MENU, t + b) + 12 <= room;
                    t[end] = 0;
                    if(!all) break;
                }
                from = b;
            }
        t[end] = was;
    }
    int const d = from ? os_text_raw_width(OSF_MENU, DOTS_) : 0;
    if(from) strcpy(to, DOTS_);
    text_cut(to + (from ? 2 : 0), size - 2, OSF_MENU, t + from, room - d);
    return from;
}
