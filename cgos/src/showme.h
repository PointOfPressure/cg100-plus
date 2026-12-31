/* V210SHOW: Show Me: the calculator presses the keys of a worked example itself, slowly, on the real screens, each key pictured as it
   goes; then Your Turn, the same with the student's keys. docs/LESSONS.md has the lessons' format (cgos/lessons/, text).

   A lesson is a start of CG100+ of its own, as a check of the self-test is (selftest.h): what is open is saved as SHIFT AC saves it, a
   mark goes into RAM that a start leaves alone, and CG100+ leaves with code 3. The start that finds the mark is a new CG100+ whose
   files are all in memory, so nothing of the student's can change, whatever ends the lesson. The next start opens what was open.

   strun.c (core) starts and ends it; showme.c (a part, CGSHOW.CGP) has the lessons, the player and the page. */
#ifndef SHOWME_H
#define SHOWME_H
#include <stdbool.h>
#include <stdint.h>
#include "selftest.h"

enum { SHOW_IDLE, SHOW_GO, SHOW_RUNS, SHOW_BACK };
#define SHOW_FORM_MAX 3600
typedef struct {
    uint32_t magic, build, when;
    uint8_t state, turn, speed, bright;
    int16_t lesson;                     /* (those of question types come after the others) */
    uint16_t n;                         /* the bytes of form[] */
    uint8_t look[16];                   /* the student's own: theme, language, country ... (strun.c) */
    uint8_t form[SHOW_FORM_MAX];        /* what was typed in the question type's form it was opened from */
    uint32_t sum;
} show_mark_t;

extern bool show_on ST_WEAK;            /* a lesson runs: what is drawn goes to the panel with its bar, keys come from it */
extern bool show_due;                   /* one has ended: back to where it was opened */
extern show_mark_t *show_mark;

/* the end of s's first line. Half a letter can look like a new line (é is E6 0A) */
static inline bool show_two(char const *s) { return ((uint8_t)*s == 0xe5 || (uint8_t)*s == 0xe6 || (uint8_t)*s == 0xe7 || *s == 0x7f) && s[1]; }
static inline char const *show_break(char const *s)
{
    while(*s && *s != '\n') s += show_two(s) ? 2 : 1;
    return s;
}

/* strun.c */
void show_boot(void);                   /* main.c, before anything reads a file */
void show_look(void) ST_WEAK;           /* after st_settings(): the student's theme and language */
void show_leave(int state);             /* the mark as it is, and out. Does not return */
int show_form_of(int t);                /* the lesson of question type t (XS_*): its place among those; -1: none */
int show_form_type(int i);
void os_save_leaving(void);             /* keywait.c: everything, and the open app to be opened again at the next start */
/* showme.c, the part */
int show_file(void const *call) ST_WEAK;
void show_begin(void);
void show_open(void);                   /* main.c, before HOME: the form a lesson begins in */
int show_key(int ms) ST_WEAK;
void show_out(void) ST_WEAK;            /* the screen has been drawn: to the panel, with the bar */
bool show_page(int lesson);             /* the lesson's page: true: HOME was pressed */
bool show_list(void);                   /* all of them */
bool show_form(int t, void const *typed, int n);        /* from type t's form */
void show_back(void);                   /* main.c, at the start after a lesson */
int home_app_key(int a) __attribute__((weak));                /* home.c: the key that opens app a (apps.c), in the student's country */
/* theme.c (sim.c): rows y0.. of the panel from line(), one after the other */
void panel_lines(void (*line)(uint16_t *px, int y), int y0, int n) ST_WEAK;
/* x_eqx.c: type t's form with what was typed in it (NULL: empty) */
bool xq_solve_with(int t, void const *typed, int n);
bool xq_row_says(char *t, int size);    /* what the form's lit row takes, in a few words; false: no rows are shown */
#endif
