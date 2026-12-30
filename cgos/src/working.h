/* The Working: rows that are data, and the one view that draws them (workview.c; V210WORKING, docs/ARCHITECTURE.md "A Working").

   A row is an expr_t with three marks on it (math2d.h): step, what kind of row it is (WK_...); lab, how many of its first items are its name;
   rule, the general rule to show beside the name (WR_...). Who makes a row says so (cas_step(), cas_let(), cas_work() do); a row without marks
   gets them once, here (work_kind). Everything that shows a Working goes through wv_wrap/wv_draw_at (lines inside a form's own page) or
   working_view (a page of its own), so there is one look. */
#ifndef WORKING_H
#define WORKING_H
#include "math2d.h"
#include <stdbool.h>
#include <stdint.h>

enum { WK_NONE,         /* no marks yet */
       WK_STEP,         /* a step's name, "By parts", and what stands under it, if anything */
       WK_LET,          /* what is called what: one IT_GRID of two columns, a definition in each cell */
       WK_LINE,         /* a line of maths */
       WK_NOTE,         /* a sentence, with or without maths in it */
       WK_ANS,          /* the answer: the last line */
       WK_END = 0x80,   /* ... or this bit on any other kind: its maths is the answer */
       WK_SET = 0x40 }; /* ... and it is ready to be drawn (its words marked, its d/dx a fraction): only on the view's own copy */
/* the general rules (workview.c has them) */
enum { WR_NONE, WR_PARTS, WR_SUBST, WR_POWER_INT, WR_POWER_DIFF, WR_CHAIN, WR_PRODUCT, WR_QUOTIENT, WR_QUAD, WR_LIMITS, WR_LOG_POWER, WR_LOG_ADD, WR_LOG_LESS, WR_MACLAURIN, WR_COUNT };

/* one line on the screen: items i0..i1-1 of e (a table's row: its number in i0), from x, up/down around its text's top row */
typedef struct { expr_t *e; int i0, i1, x, up, down; bool rule; uint8_t kind, less, big; int16_t num, w; } wvline_t;

/* e, the caller's own copy, cut into lines no wider than width (the first from x 0); appended to L from n; the new count. Changes e: its words
   are marked, integrals and d/dx written as they are read */
int wv_wrap(expr_t *e, wvline_t *L, int n, int max, int width);
bool wv_words(wvline_t const *l);                      /* words: they may be cut at a page's foot, maths not */
int wv_line_h(wvline_t const *l);                       /* its height, with the gap under it */
int wv_gap(void);                       /* the rows at its foot a lit bar leaves out */
int wv_line_w(wvline_t const *l);                       /* its width */
/* line l with its left edge at x (frame), top at y, in fg; drawn only between y0 and y1 */
void wv_draw_at(wvline_t const *l, int x, int y, uint16_t fg, int y0, int y1);
extern uint8_t wv_flat;                                 /* 1 round wv_wrap: every row as one run of words and maths: no names (dblearn.c's tables); 2 round the drawing too: in Casio's letters */
void work_kind(expr_t *row);                            /* the marks of a row that has none */
void put_or(cursor_t *c);                               /* " or " in the language */
bool work_fact(char const *label);                      /* a label that says what a value is ("Discriminant:"), not what is done */
void work_names(expr_t *const *row, int n);             /* a short sentence that says what to do ("Quadratic formula") and has a line of maths after it is a step's name */

extern bool working_notes;                              /* set before working_view: the page is one to read, not a Working */
extern char working_title[48];                          /* set before working_view: what is being worked, "Trig Solve" */
/* the page: q the question as it was typed, work the rows */
void working_view(expr_t const *q, expr_t *const *work, int nwork);
/* Calculate's blue mark at x, main line L: a row goes on to the left (left) or right */
void wv_scroll_mark(int x, int L, bool left);

#endif
