/* V210FORMS: one way to talk to a form (docs/FORMS.md).

   CG100+ has four kinds of form, each with an engine of its own: the subjects' (sci.c), the questions of Solve a Question and the Working
   tools (x_eqx.c with x_solve.c), the Formula Solver's (x_formula.c), and Computer Science's and Discrete's tools (cs.c). What works with
   forms (practice, checking, sending one) uses the calls below and needs to know none of them: open a form, ask what its fields are, give
   them values as a student would type them, solve, read the answers and the lines of the Working.
   Nothing is drawn and no key is waited for. A value goes through the form's own editor and a solve through its own Execute, so what is
   refused on the screen is refused here in the same words (fio_err), and an answer is the one the screen shows.

       if(fio_open(FIO_ID(FIO_EQX, XS_GEOM), FIO_FRESH)) {
           if(fio_set(1, "3") && ... && fio_solve()) for(int i = 0; fio_answer(i, &a); i++) ...
           fio_close();
       }

   One form is open at a time. HOW TO ADD AN ENGINE: a function like sci_io (at the end of sci.c), its row in formio.c's call(). */
#ifndef FORMIO_H
#define FORMIO_H
#include <stdbool.h>
#include <stdint.h>
#include "math2d.h"

enum { FIO_SCI, FIO_EQX, FIO_FORMULA, FIO_CS, FIO_ENGINES };
#define FIO_ID(engine, n) ((engine) << 12 | (n))        /* n: from 0 to fio_count(engine) - 1; the same on every calculator and board */
#define FIO_ENGINE(id) ((id) >> 12)
#define FIO_N(id) ((id) & 4095)
/* In FIO_EQX: XS_... (x_solve.h) as they are; the Working tools' (x_eqx.c's X_...) from 256, of which other files name these */
enum { FIO_X_TRIG = 256, FIO_X_SIGN = 260, FIO_X_NEWTON, FIO_X_FIXED, FIO_X_TRAP };

enum { FIO_FRESH,       /* an empty form; what the student has typed in the form is not touched, and is there again after fio_close */
       FIO_MINE,        /* the student's own values: to read them, or to put a question there and show it (fio_show) */
       FIO_HERE };      /* the form that is on the screen now, with its result if it shows one: only to be read. id: the engine's, any n */

typedef enum { FIO_NUMBER, FIO_WHOLE, FIO_ANGLE,
       FIO_FORMULA_,    /* a number, or a chemical formula (its Mr) */
       FIO_EXPR,        /* an expression, with letters */
       FIO_EQUATION,
       FIO_CHOICE,      /* fio_option has its words */
       FIO_TABLE,       /* cells: '\t' between, '\n' between rows */
       FIO_TEXT } fio_kind_t;

typedef struct {
    uint8_t kind;
    bool shown;                 /* its row is on the form now (other choices may show it) */
    bool needed;                /* the form can't be solved without it */
    bool filled;
    uint8_t options, units;     /* how many; units: 0 when it has none, or only one (unit has it) */
    uint8_t rows, cols;         /* a table's: the most rows, the columns now */
    char name[48], unit[32];    /* as drawn (Casio's codes); the unit picked now */
    char sym, sh[32];           /* the letter the form's equations use for it (0: none); the symbol its Working writes ("" none) */
    char head[48];              /* the heading its row is under (Point A); "" none */
    char hint[48];              /* the grey text of an empty row */
    double lo, hi;              /* what is usual in a question, in the unit picked; NAN: not known */
} fio_field_t;

typedef struct {
    char name[48], unit[32];
    char text[128];             /* on one line, as drawn */
    uint8_t set;                /* which solution it belongs to, from 1, when there are several (Solution 1 / 2); 0: only one */
    double v;                   /* its value; NAN: it is no number, or a text */
    expr_t const *e;            /* as drawn, for m2_draw, m2_copy, m2_to_ascii; NULL: only text. Good until the next call */
    char const *en;             /* its name in English, when that is known and another language is set; else NULL. Good until the next solve */
    expr_t const *dec;          /* the same in decimals, NULL: there is none. Good until the next call */
    expr_t const *whole;        /* the row with its name in it, when it is one line (view only); NULL: not known */
} fio_answer_t;

typedef enum { FIO_L_WORK, FIO_L_HEAD, FIO_L_NOTE, FIO_L_TOP,     /* a line of the Working; a heading; said under the answers, above them */
       FIO_L_TABLE, FIO_L_PICTURE } fio_line_kind_t;
typedef struct {
    uint8_t kind;
    char text[240];
    expr_t const *e;            /* as fio_answer_t's */
} fio_line_t;

/* Which forms there are */
int fio_count(int engine);
bool fio_title(int id, char *t, int size);      /* false: not here (its part isn't installed, or this exam board has no such form) */
bool fio_show(int id);                          /* the form's own screen, with the student's values; true: HOME was pressed */

/* A form */
bool fio_open(int id, int how);                 /* false: it can't be opened (fio_err says why) */
void fio_close(void);
int fio_id(void);                               /* the form that is open (FIO_HERE: which one it is); -1: none */
int fio_fields(void);
bool fio_field(int i, fio_field_t *f);          /* false: there is no field i */
bool fio_option(int i, int k, char *t, int size);
bool fio_unit(int i, int k, char *t, int size);

/* Values. Text as the evaluator writes it: 2x^(2)-3x, (x+1)/(2), sqrt(3), sin(x), pi, 1.5E-3 (e is the number e, E the letter); "" empties a field; a choice: an option's words, or #0,
   #1 ... Choices come first: they say which rows are shown. false: refused, fio_err says why, and the field is as it was */
bool fio_set(int i, char const *text);
bool fio_set_unit(int i, int k);
bool fio_get(int i, char *t, int size);         /* what is in the field, in the same form; "" empty */

/* The result */
bool fio_solve(void);                           /* false: fio_err, and fio_err_field */
int fio_answers(void);
bool fio_answer(int i, fio_answer_t *a);
int fio_lines(void);                            /* the Working; may take as long as opening it on the screen */
bool fio_line(int i, fio_line_t *l);

extern char fio_err[3][80];                     /* what the screen would say, up to three lines */
extern int fio_err_field;                       /* the field it is about, or -1 */

/* What is usual in a question (x_usual.c: 60 maths types). Puts such values into the form that is open, just opened as FIO_FRESH, and solves it.
   seed: the same one gives the same values, seeds one after the other take the ways to ask it in turn. false: none are known for it, or none that
   could be solved were found (fio_err) */
bool fio_fill_usual(uint32_t seed);
bool fio_usual_range(int id, int i, double *lo, double *hi);   /* (what fio_field gives as lo, hi; false: not known) */

/* --- for the engines ------------------------------------------------------------------------------------ */
enum { FIO_COUNT_, FIO_TITLE_, FIO_SHOW_, FIO_OPEN_, FIO_CLOSE_, FIO_FIELDS_, FIO_FIELD_, FIO_OPTION_, FIO_UNIT_, FIO_SET_, FIO_SET_UNIT_, FIO_GET_, FIO_SOLVE_,
       FIO_ANSWERS_, FIO_ANSWER_, FIO_LINES_, FIO_LINE_ };
/* FIO_OPEN_ gives the form's number + 1, or 0 */
typedef struct fio_arg_t { int i, k; char *t; int size; char const *s; void *p; } fio_arg_t;
int sci_io(int op, fio_arg_t *q);
int xq_io(int op, fio_arg_t *q);
bool xq_usual_rows(int n);                      /* false: the exam board has a form of its own for the type, with other rows (x_usual.c) */
int xf_io(int op, fio_arg_t *q);
int cs_io(int op, fio_arg_t *q);

#ifdef M2_HOST
#define FIO_WEAK __attribute__((weak))          /* (some tests' programs are built without formio.c) */
#define FIO_ON (&fio_on && fio_on)
#else
#define FIO_WEAK
#define FIO_ON fio_on
#endif
extern bool fio_on FIO_WEAK;                    /* a call above is at work: nothing is drawn, messages are kept, a key wait gets fio_key's */
extern expr_t *fio_typed FIO_WEAK;              /* what an editor starts with; NULL: it can only be read as text */
extern char const *fio_text FIO_WEAK;           /* the same as it was given */
int fio_key(void) FIO_WEAK;                     /* EXE, then BACK as often as anyone asks: an editor that refused is left */
void fio_said(char const *l1, char const *l2, char const *l3) FIO_WEAK;
bool fio_type(char const *text) FIO_WEAK;       /* sets the two above; false: it is no expression (fio_err says so) */
void fio_type_end(void) FIO_WEAK;
expr_t *fio_expr(char const *text) FIO_WEAK;    /* that text as an expression; NULL: it is none */
int fio_pick(char const *text, int n, char const *(*word)(int k)) FIO_WEAK;     /* the option it names; -1: none (fio_err) */
void fio_casio(char const *t, char *out, int size) FIO_WEAK;    /* a coded line cut to fit, never in the middle of a character */
expr_t const *fio_keep(expr_t *e) FIO_WEAK;     /* e, freed when the next one is kept: what an answer or a line points to */
void fio_row(fio_answer_t *o, expr_t const *e, expr_t const *dec, bool named) FIO_WEAK;     /* an answer from a row as it is drawn (dec: the same as a decimal) */
#endif
