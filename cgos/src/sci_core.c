/* CG100+: what the core has of the science forms (sci.h) while their engine, sci.c, is closed: that one is a part of its own (CGFORMS.CGP,
   docs/ARCHITECTURE.md), read when a form or a list of them is opened. Here is only what HOME's search, a subject's own search, its icon and
   Practise's list ask while no form is open: which subjects there are, the numbers of their forms, their names, key words and notes, as the
   exam board has them.
   Nothing here calls the engine: a search would open its file at the first letter. */
#include "sci.h"
#include "formio.h"
#include "notes.h"
#include "practise.h"
#include "subject.h"
#include <stdlib.h>
#include <string.h>

/* The subjects, the late pack that has each one's constants (CMakeLists.txt; a new subject's file goes under LATE and
   PARTS there) and what the core keeps of it (parts.h): its forms' names and key words. Only the addresses of a subject's tables are used here */
#if defined CG_COLD || defined CG_LATE_TEST
extern late_t const late_chem, late_bio, late_phys, late_gcse;
#endif
/* (sj: the subject of subject.h that opens it; aqa: the course that it is with AQA. A GCSE of the same part: a row more at the end with the same
   tables, its own sj, and ON_GAQA: its forms have numbers of their own then) */
sci_place_t const sci_subj[NSUBJ] = {
    { &sci_chem, LATE_PACK(chem), SJ_CHEM, ON_AQA }, { &sci_bio, LATE_PACK(bio), SJ_BIO, ON_AQA }, { &sci_phys, LATE_PACK(phys), SJ_PHYS, ON_AQA },
    { &sci_gcse, LATE_PACK(gcse), SJ_GCSE, ON_AQA } };      /* (GCSE Maths: its forms are the same for both boards, none has a mark) */
#ifdef M2_HOST
bool sci_trial_on(int s) { return !s && getenv("SIM_SCITRIAL"); }     /* forms with one of each kind of line, in Chemistry's place (sim/scitrial.h) */
#endif
/* (a subject's or a form's number is the same whatever is taken or installed: what was kept of a form, a row of a search. Which of them somebody
   takes is subject.h's) */
part_kept_t const *sci_forms_of(int s)
{
#ifdef M2_HOST
    if(sci_trial_on(s)) return PART_KEPT(sci_trial_forms);
#endif
    return s == 0 ? PART_KEPT(sci_chem_forms) : s == 1 ? PART_KEPT(sci_bio_forms) : s == 2 ? PART_KEPT(sci_phys_forms) : PART_KEPT(sci_gcse_forms);
}
static sci_subject_t const *head_of(int s)
{
    return (s == 0 ? PART_KEPT(sci_chem) : s == 1 ? PART_KEPT(sci_bio) : s == 2 ? PART_KEPT(sci_phys) : PART_KEPT(sci_gcse))->raw;
}
/* (not installed, or without the engine's file: no icon on HOME, no search finds it) */
bool sci_there(int s) { return (s == 0 ? PART_THERE(chem) : s == 1 ? PART_THERE(bio) : s == 2 ? PART_THERE(phys) : PART_THERE(gcse) && PART_THERE(cas)) && PART_THERE(sci); }

int sci_subject_of(sci_subject_t const *s) { int i = 0; while(i < NSUBJ && sci_subj[i].s != s) i++; return i; }     /* (its address only: its part may be closed) */
int sci_first_id(int s)                 /* the number of its first form (counted once: a search asks for each form) */
{
    static short at[NSUBJ + 1];
    if(!at[NSUBJ]) for(int i = 0; i < NSUBJ; i++) at[i + 1] = (short)(at[i] + sci_forms_of(i)->n);
    return at[s];
}
int sci_count(void) { return sci_first_id(NSUBJ); }
int sci_first(sci_subject_t const *s) { return sci_first_id(sci_subject_of(s)); }

/* --- The course: a level at an exam board (sci.h, HOW TO ADD A BOARD) --- */
uint8_t sci_course_of(int s)
{
    int const b = subject_board(sci_subj[s].sj);
    return (uint8_t)(sci_subj[s].aqa << (b <= BD_OCR ? b : BD_AQA));
}
uint8_t sci_course = ON_AQA;                /* the course of the subject that is open or asked for, an ON_ bit */
static bool own_mark;                       /* the last sci_text_part had a mark of the course */

/* the next part of a text, *n letters; *p goes to the one behind it. mine: it is the course's, or has no mark */
static char const *part(char const **p, int *n, bool *mine)
{
    char const *a = *p;
    *mine = *a != SCI_MARK;
    for(; *a == SCI_MARK; a += 2) *mine |= (a[1] & sci_course) != 0;
    *n = (int)strcspn(a, "\036");
    *p = a + *n;
    return a;
}
/* what the course has of a text: where it is, *n its length */
char const *sci_text_part(char const *s, int *n)
{
    char const *best = "";
    *n = 0;
    own_mark = false;
    do {
        int l;
        bool const marked = *s == SCI_MARK;
        bool mine;
        char const *a = part(&s, &l, &mine);
        if(mine && l) { best = a; *n = l; }
        own_mark |= mine && marked;
    } while(*s);
    return best;
}
/* the same as a string: in b, when another course's comes behind it */
char const *sci_text_for(char const *s, char *b, int size)
{
    int n;
    if(!s) return NULL;
    s = sci_text_part(s, &n);
    if(!s[n]) return s;
    if(n > size - 1) n = size - 1;
    memcpy(b, s, n);
    b[n] = 0;
    return b;
}
/* does the course list the form that is called this */
bool sci_has_name(char const *s) { int n; sci_text_part(s, &n); return n && (sci_course < ON_GAQA || own_mark); }
/* a name in a list, for 4 calls */
char const *sci_name_for(char const *s)
{
    static char t[4][44];
    static uint8_t k;
    k = (k + 1) & 3;
    return sci_text_for(s, t[k], sizeof t[k]);
}
/* the search words: everybody's, then the course's */
static bool not_asked;                      /* ... with NOT_ASKED among them */
char const *sci_words_for(char const *s)
{
    static char *t;
    static int size;
    not_asked = false;
    if(!strchr(s, SCI_MARK)) return s;
    int const l = (int)strlen(s) + 1;
    if(l > size) { free(t); t = malloc(size = l); }
    if(!t) { size = 0; return ""; }
    int o = 0;
    do {
        int n;
        bool mine;
        char const *a = part(&s, &n, &mine);
        if(!mine) continue;
        if(n == 1 && *a == *NOT_ASKED) { not_asked = true; continue; }
        if(o) t[o++] = ' ';
        memcpy(t + o, a, n);
        o += n;
    } while(*s);
    t[o] = 0;
    return t;
}

/* a form's name at AQA, by which Practise and the notes know it, whatever the course calls it; one that AQA hasn't: its own */
static char const *aqas(int s, char const *name, char const *own)
{
    uint8_t const was = sci_course;
    sci_course = sci_subj[s].aqa;
    if(sci_has_name(name)) own = sci_name_for(name);
    sci_course = was;
    return own;
}
char const *sci_known(int k)
{
    int i = 0;
    while(i < NSUBJ - 1 && k >= sci_first_id(i + 1)) i++;
    sci_subject_t const *s;
    char const *own = sci_form(k, &s)->name;
    return *own ? aqas(i, ((sci_row_t const *)sci_forms_of(i)->text)[k - sci_first_id(i)].name, own) : own;
}
sci_row_t const *sci_form(int k, sci_subject_t const **s)
{
    static sci_row_t const none = { "", "" };           /* (of a subject that isn't installed: nothing finds it) */
    for(int i = 0; i < NSUBJ; i++) if(k < sci_first_id(i + 1)) {
        if(s) *s = head_of(i);
        if(!sci_there(i)) return &none;
        sci_row_t const *const r = (sci_row_t const *)sci_forms_of(i)->text + k - sci_first_id(i);
        static sci_row_t own;
        uint8_t const was = sci_course;     /* (a form of another subject may be open) */
        sci_course = sci_course_of(i);
        own.name = sci_has_name(r->name) ? sci_name_for(r->name) : "";
        own.keys = *own.name ? sci_words_for(r->keys) : "";
        if(!s && *own.name) own.name = not_asked ? "" : aqas(i, r->name, own.name);
        sci_course = was;
        return &own;
    }
    return NULL;
}
/* The notes and pages of a subject (notefind.c), of its course only and nothing of the forms that it doesn't list: each form has its two texts
   still. They only get shorter: in their own place */
char *sci_notes(int s, int *len)
{
#ifdef M2_HOST
    char *const t = sci_trial_on(s) ? PART_TEXTS(sci_trial_notes, len) : s == 0 ? PART_TEXTS(sci_chem_notes, len)
#else
    char *const t = s == 0 ? PART_TEXTS(sci_chem_notes, len)
#endif
        : s == 1 ? PART_TEXTS(sci_bio_notes, len) : s == 2 ? PART_TEXTS(sci_phys_notes, len) : PART_TEXTS(sci_gcse_notes, len);
    if(!t) return NULL;
    char *p = t, *o = t, *const end = t + *len;
    uint8_t const was = sci_course;
    sci_course = sci_course_of(s);
    for(int k = sci_first_id(s); p < end; k++) {
        bool const on = *sci_form(k, NULL)->name;
        for(int page = 0; page < 2; page++) {
            bool any = false, more = true;
            while(more) {                   /* a page's lines; a note is one */
                int const l = (int)strcspn(p, "\n");
                more = p[l];
                p[l] = 0;
                int n;
                char const *const a = sci_text_part(p, &n);
                if(on && (n || !l)) { if(any) *o++ = '\n'; any = true; memmove(o, a, n); o += n; }
                p += l + 1;
            }
            *o++ = 0;
        }
    }
    sci_course = was;
    *len = (int)(o - t);
    return t;
}

/* From here and not from sci.c: a part that calls another keeps all that one calls from being closed (parts.c, busy), and Practise calls Solve
   a Question. Called by the core it is in use only while it runs */
bool sci_practise(int id) { return practise_form(FIO_ID(FIO_SCI, id)); }
bool sci_notes_run(int subject) { return notes_run(subject); }
bool sci_notes_open(int subject, int topic, int section) { return notes_open(subject, topic, section); }

/* A formula as it is written; Practise writes one too, and is not to hold the engine for it.
   The small numbers below the line are \xe5\xd0.., above \xe5\xc0.. */
static bool up(char c) { return c >= 'A' && c <= 'Z'; }
static bool low(char c) { return c >= 'a' && c <= 'z'; }
static bool dig(char c) { return c >= '0' && c <= '9'; }
void sci_pretty(char const *s, char *out, int size)
{
    int o = 0;
    char last = 0;
    bool sup = false;
    for(; *s && o < size - 3; s++) {
        if(*s == '^') { sup = true; continue; }
        if(sup && (dig(*s) || *s == '+' || *s == '-')) {
            out[o++] = '\xe5';
            out[o++] = (char)(*s == '+' ? 0xcb : *s == '-' ? 0xcc : 0xc0 + *s - '0');
        }
        else if(dig(*s) && (up(last) || low(last) || last == ')' || last == ']' || (uint8_t)last == 0xd0)) {
            out[o++] = '\xe5';
            out[o++] = (char)(0xd0 + *s - '0');
            last = '\xd0';
            continue;
        }
        else out[o++] = *s;
        last = *s;
    }
    out[o] = 0;
}
