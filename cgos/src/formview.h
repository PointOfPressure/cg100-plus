/* V210FORMLOOK: how a form that is filled in looks, for every engine (docs/FORMS.md, "How a form looks").

   A form has two screens and they are drawn here, and only here: the rows (its words first, the letter the exam uses beside them, the value
   and its unit at the right, a drawing beside them where there is something to draw, a sentence about the lit row over the tabs) and the
   answer (the same words, the direction in words, the drawing with what was found).

   What the screens say is DATA, a fv_look_t beside the engine's form. What is in the form and how it is solved stays the engine's: it hands
   over a fv_form_t, a few functions that read its rows. The engine keeps its key loop too, and asks here for what the look decides: which
   row comes next, what a value typed in a row with a direction means.

   What is typed is tried out quietly while no key is waiting (fv_settle): that is where "finds it", "smooth" and "Still needed: mass" come from. */
#ifndef FORMVIEW_H
#define FORMVIEW_H
#include <stdbool.h>
#include <stdint.h>
#include "formio.h"
#include "math2d.h"
#include "fpic.h"
#include "parts.h"

/* a direction in words: + whole, + short, - whole, - short */
typedef char const *const fv_way_t[4];      /* (the look's own: x_look.h has the usual ones) */

/* One row. The engine's row it is, and what is said of it. A row stands where the look has it, not where the engine has */
typedef struct {
    uint8_t field;              /* the engine's number for it */
    uint8_t flags;              /* FV_... */
    char const *name, *sym;     /* its words; the letter the exam uses ("" none). Both, and unit: "Mass that falls|Front mass": by the choice of the look's pick */
    char const *says;           /* one sentence: over the tabs, in Input Descriptions, in the search */
    char const *none;           /* what an empty one means when nothing finds it: "smooth", "none" (NULL: nothing, it is only empty) */
    char const *put;            /* ... and what the engine is given then; NULL: it takes it so by itself */
    char const *taken;          /* the answer's first line then: "Taken as smooth (no friction given)" */
    char const *const *way;     /* its direction in words (fv_way_t); NULL: it has none */
    char const *unit;           /* where the engine has none of its own */
    uint16_t with;              /* put is only taken with one of these rows typed (a bit for each field): a beam is light when something else is on it. 0: always */
    uint8_t only;               /* a bit for each choice (of the look's pick) it belongs to; with another it isn't there. 0: with all */
} fv_row_t;
#define FV_ROW(f, ...) { .field = f, __VA_ARGS__ }
enum { FV_MORE = 1,             /* seldom needed: under the row More, last in the table */
       FV_PLAIN = 2,            /* the sentence says no more than the name does: not over the tabs */
       FV_MINUS = 4,            /* a direction: starts as the - one */
       FV_LETTER = 8,           /* put is a letter: what comes out with it still in it is not shown */
       FV_MUST = 16,            /* the engine takes an empty one as 0 without a word: it is asked for instead, unless it is found */
       FV_SHOWN = 128,          /* it can only be read: UP and DOWN go past it */
       FV_SOFT = 64,            /* the engine takes an empty one as something by itself and says so: it is never what is missing */
       FV_FORLET = 32 };        /* under More, until something typed has a letter to find in it (3kt+1): that is what it is for */
/* an answer whose label is a letter: its words, and the row it stands for (or FP_NONE) */
typedef struct { char const *lab, *name, *sym; uint8_t field; char const *const *way; } fv_ans_t;

typedef struct fv_look {
    char const *what, *when, *like;     /* What Is This?: what it is; when a question needs it; a short example */
    fv_row_t const *row;
    fv_ans_t const *ans;
    uint8_t n, nans;
    uint8_t pick;                       /* the row whose choice says which of "A|B|C" and which rows (.only); the first one if it isn't given */
    uint8_t const *map;                 /* a drawing made for another form: which row of this one is each of its rows; FP_NONE: none; FP_IS(k): a choice, always its k-th */
    uint8_t nmap;
    void (*draw)(fp_t const *p);        /* NULL: there is nothing to draw, the rows have the whole width */
    struct fv_look const *found;        /* what is found is called as this look has it (the other board's form of the same thing), where the rows' own words don't say */
    bool speaks;                        /* it has something to say with nothing typed, as how to sketch a graph. The others aren't even tried then (it took a third of a second as the form opened: the parts the engine loads) */
} fv_look_t;

enum { FV_OK, FV_MISSING, FV_WRONG };   /* solved; something isn't given yet; what is given can't be */
#define FV_HEAD 99                      /* a table's heads: never lit; its rows are FV_TAB, FV_TAB + 1, ... */
#define FV_TAB 100
#define FV_EXEC 254                     /* the row Execute, More */
#define FV_MORE_ROW 253
#define FV_FIELDS 32
#define FV_LIST (FV_FIELDS + 48)        /* and with a table's rows and Execute */

/* a table over the rows (a subject's form) */
typedef struct {
    int (*rows)(void), (*cols)(void);   /* now: one more than are filled */
    char const *(*head)(int c);
    char const *(*name)(int r);         /* NULL: its rows have no names */
    void (*cell)(int r, int c, char *t, int size);
    int const *col;                     /* the lit row's lit column */
    bool (*filled)(void);
    int after;                          /* how many of the look's rows stand over it */
    void (*draw)(int r, int x0, int x1, int y, uint16_t c);     /* NULL, or it draws its one column itself, with what is typed (a program's lines) */
} fv_grid_t;

#define THEN_PASTE "Put in Calculate"
bool fv_decimals(void);                 /* FORMAT was pressed: the answers are decimals */
typedef struct fv_form {
    fv_look_t const *look;
    char const *title;
    bool note;                          /* FORMAT opens its note page: said beside the title */
    int nf;
    expr_t **v;                         /* what is typed, NULL: empty */
    int (*options)(int i);              /* how many choices; 0: a value is typed */
    void (*option)(int i, int k, char *t, int size);
    int (*picked)(int i), (*usual)(int i);      /* the choice now, and in a new form */
    char const *(*unit)(int i), *(*given)(int i);       /* given: what an empty row has all the same ("9.8"), NULL: nothing */
    uint32_t (*asked)(void);            /* NULL, or the empty rows that were said to be asked for (DEL on them): with others, other answers */
    bool (*idle)(int i);                /* another choice makes it useless: not shown */
    bool (*carried)(int i);             /* from the part before: in blue */
    /* the engine's own solving with nothing drawn: put[i]: that row's text for this once ("" empty; NULL: as it is). found: a bit for each row that has
       an answer; why: what is missing or wrong, field: the row it is about, or -1 (-3: values that don't agree; -4: found are rows any of which would do) */
    int (*solve)(char const *const *put, uint32_t *found, char *why, int size, int *field);
    void (*page)(bool result);          /* the empty screen: status bar, tabs */
    /* beside an answer */
    bool (*answer)(int i, fio_answer_t *a);     /* in the order they are shown; without a name and a value: a line of text */
    void (*work)(void);                 /* shows the Working */
    bool (*worked)(void);               /* there is one (NULL: always) */
    bool caps;                          /* its letters are a diagram's: ABC, never abc, whatever Lowercase Letters says */
    bool kept;                          /* the answers stay in the engine's order: "Solution 1" and what is under it */
    bool digits;                        /* the answers with all their digits: the values an iteration goes through */
    char const *acc;                    /* the accuracy that was asked for ("4 s.f."), NULL: not said */
    /* V210FORMALL: only some engines have these; NULL, false: it has none */
    fv_grid_t const *grid;
    uint32_t (*key)(void);              /* changes when something changes that v and picked don't show: a unit, a cell */
    bool (*turns)(int i);               /* LEFT, RIGHT change its unit */
    char const *(*hint)(void);          /* said over the tabs in place of the lit row's sentence, NULL: nothing now */
    bool ready;                         /* the engine rounds its answers itself, and has them in the order of a mark scheme */
    int (*line)(int i, int x0, int x1, int y, uint16_t c);      /* its values are lines of text that are typed in the row: draws one to end at x1, no further left
                                           than x0; its width, 0: empty. x0 < 0: only that */
    char const *(*then)(bool go);       /* one more thing to do with the answer, its row in TOOLS (NULL: nothing now); go: do it, the page closes. THEN_PASTE: OK does it too */
    int (*other)(int k);                /* beside an answer: a key that isn't used there, TOOLS too. 1: HOME was pressed */
#ifdef M2_HOST
    void (*was)(bool words);            /* SIM_ROWS: the engine's own labels (words: its descriptions) in the log, with fv_was */
#endif
} fv_form_t;

bool fv_there(void);                    /* the part is here */

/* The rows */
void fv_open(fv_form_t const *f);                       /* a form is opened: More closed, directions as they start */
void fv_close(void);                                    /* it is left */
void fv_draw(fv_form_t const *f, int at, expr_t const *typing, cursor_t const *c);
int fv_first(fv_form_t const *f);
int fv_step(fv_form_t const *f, int at, int d);         /* UP, DOWN */
int fv_next(fv_form_t const *f, int at);                /* EXE: past More, at the end to Execute */
int fv_more(fv_form_t const *f);                        /* opens More: its first row */
bool fv_values(fv_form_t const *f);     /* false: it has only choices */
bool fv_settle(fv_form_t const *f, bool now);           /* works out what is found, taken, needed; now: whatever keys wait. True: draw it again */
int fv_needed(fv_form_t const *f);                      /* the first row that is still needed, -1: none is known. Its name is over the tabs from now on */
int fv_state(fv_form_t const *f);
bool fv_missing(fv_form_t const *f);                    /* before Execute: something is still needed. Nothing is worked out when no row is empty */
uint32_t fv_hash(uint32_t h, expr_t const *e);         /* for .key: what is typed in a table's cells */
char const *fv_put(int i);                              /* what row i is taken as in the solution (fv_settle worked it out), NULL: nothing */
char const *fv_taken(fv_form_t const *f, int n);        /* the n-th "Taken as ...", NULL */
void fv_taken_line(fv_form_t const *f, int n, char *t, int size);       /* ... as the Working has it: "Taken as smooth (no friction given): mu=0" */
/* a row with a direction: its value without the minus, to type in; and what was typed, with the direction it is meant in */
expr_t *fv_edit(fv_form_t const *f, int i);
void fv_typed(fv_form_t const *f, int i, expr_t *e);
bool fv_turn_round(fv_form_t const *f, int i);          /* LEFT, RIGHT: the other direction; false: it has none */

/* The answer: until it is left. The key that left it (HOME, BACK); at: the engine's TOOLS and copying */
int fv_result(fv_form_t const *f, void (*offer)(void));
void fv_result_free(void);
void fv_behind(void);                   /* draws the answer again, behind a list */

/* TOOLS */
void fv_descriptions(fv_form_t const *f, int at, void (*behind)(void));
#ifdef M2_HOST
bool fv_engine_rows(void);          /* SIM_ROWS, for the suites from before: the engine's own order, names and words */
void fv_was(int x, int y, char const *t);
#else
#define fv_engine_rows() false
#endif
bool fv_what(char const *name, fv_look_t const *look, void (*behind)(void));     /* What Is This?; true: EXE, open it */
char const *fv_says(fv_look_t const *look, int field);
int fv_field_of(fv_look_t const *look, char const *label);      /* the row an answer's label is about ("(a) R="), -1: none */

/* for the drawing (fpic.c) and the tests */
fv_row_t const *fv_row(fv_look_t const *look, int field);
char const *fv_text(fv_form_t const *f, int i, bool answer);
char const *fv_sym(fv_form_t const *f, int i);
bool fv_has(fv_form_t const *f, int i, bool answer);
double fv_num(fv_form_t const *f, int i, bool answer, double none);
bool fv_pair(double *x, double *y);
double fv_at(fv_form_t const *f, int i, double x, bool *ok);
bool fv_gone(fv_form_t const *f, int i, bool answer);
#endif
