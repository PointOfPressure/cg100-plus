/* CG100+ (TPL1): extra types in the Equation app's Type list, below Casio's
   Simultaneous / Polynomial / Solver (CG100+ extras only). */
#ifndef X_EQX_H
#define X_EQX_H

#include <stdbool.h>

#define XQ_NTYPES 7         /* Trig Solve, Simultaneous (Any), Circle, Numerical Methods, Lines and Points (NOV2FIX3), Area (NOV3FIX3), Differential Equation */

char const *xq_type_name(int k);
/* the type's picture at the right of its row (x, y: the row's corner) */
void xq_type_icon(int k, int x, int y, bool lit);
bool xq_type_words(int k, int x, int y, bool lit, bool *brace);
/* type k chosen on the Type list (behind: that list). True: HOME */
bool xq_run(int k, void (*behind)(void));

/* HOMES2 (CG100+ extras only). Calculate > Vector tab > TOOLS > Lines & Planes: the five setups */
bool xq_vectors(void (*behind)(void));
/* Equation > Polynomial > TOOLS: tool 0 Divide, 1 Factor Theorem, 2 Root Patterns, on the editor's
   coefficients c[0..deg] (highest power first) */
#include "eval.h"
bool xq_poly(int tool, value_t const *c, int deg, void (*behind)(void));
/* Calculate > Matrix > TOOLS > With Letters: the determinant or inverse of cells ("((a,b),(c,d))"),
   Mat name; grid: the cells as shown (the Working's first row). True: HOME */
bool xq_matrix(bool inverse, char name, char const *cells, expr_t const *grid, void (*behind)(void));

/* HOMES3 (CG100+ extras only). Distribution: type k (0 Discrete (Table), 1 Continuous pdf) after
   Casio's, its row's name and picture; Binomial / Geometric > TOOLS: k 0 Least n, 1 r-th Success
   (p: the Setup's p). True: HOME */
#define XQ_NDIST 2
char const *xq_dist_name(int k);
void xq_dist_icon(int k, int x, int y, bool lit);
bool xq_dist(int k, void (*behind)(void));
bool xq_dist_tool(int k, double p, void (*behind)(void));

/* HOMES4 (CG100+ extras only). Calculate > TOOLS: tool 0 Integration Methods, 1 Expansions, 2 R Form,
   3 Show That. *paste: what OK on the Result gave for the Calculate line (NULL: none; the caller frees it).
   True: HOME */
#include "math2d.h"
bool xq_calc(int tool, expr_t **paste, void (*behind)(void));
bool xq_calc_form(int tool, int item, expr_t **paste);
bool xq_trig_with(struct expr const *e);     /* V210FIND: the same with its equation in it */
bool xq_check(struct expr const *l1, struct expr const *l2);     /* V210CHECK: Check My Working, with these lines in it (NULL: none) */
bool xq_lines_form(void);               /* NOV2FIX3: Equation > Lines and Points (search: closest, midpoint ...) */
bool xq_num_form(int r);                /* NOV0FIX2: Sign Change, Newton-Raphson, Fixed-Point, Trapezium (search by topic) */     /* PFIX4: one form, no popup (search by topic) */
/* Calculate in a+bi > TOOLS > Complex Series (Geometric, With nCr); *paste as xq_calc's */
bool xq_cplx(expr_t **paste, void (*behind)(void));
/* Recursion > TOOLS: k 0 Series Sum, 1 Induction; Statistics > Calc > TOOLS > Linearise a Model */
bool xq_recur(int k, void (*behind)(void));
bool xq_linmodel(void (*behind)(void));
/* Graph&Table: tool 0 Transformation (Function tab; f: the row the cursor is on), 1 Graph Solve > Range,
   2 Cartesian, 3 Area, 4 dy/dx (a Param row f). True: HOME */
bool xq_gt(int tool, int f, void (*behind)(void));
/* V1SOLVE: Solve a Question (HOME search's "Solve a Question", Calculate > TOOLS): the type picked by the
   question's words, its setup, the worked solution. xq_solve_name: type t's name in the picker. True: HOME */
bool xq_solve(void (*behind)(void));
bool xq_solve_from(int t, void (*behind)(void));   /* ... with type t lit */
bool xq_solve_form(int t);
bool xq_solve_at(int t, void (*behind)(void));     /* V1SOLVE2: one type, from HOME's search */
bool xq_solve_filled(int t, int choice, expr_t **e, int n);     /* V210DE: ... with its first list at choice and its fields filled (e[]: taken over) */
bool xq_what(int t, char const *name, char const *say, void (*behind)(void));     /* V210FORMLOOK: What Is This? about type t (-1: only say); true: EXE, open it */
char const *xq_type_says(int type);        /* what a type of Solve a Question does, in a few words (x_topics.c); NULL: it is in no topic */
bool xq_topics(int s);          /* V210FINDIT (x_topics.c): A-level Maths' or Further Maths' topics and tools (SJ_*); true: HOME */
bool xq_solve_only(int t);     /* V110SEARCH: the type's setup, no types list after it */
char const *xq_solve_name(int t);
char const *xq_solve_title(int t);          /* V200KINBIG: the shorter one, over its form */
/* set when a form's HOME could not be passed back (the caller's tools return nothing): go HOME */
extern bool xq_home;
extern struct expr *xq_draw_e;     /* PFIX2: Inverse / Composite > Draw: the y= row to add (the caller takes it) */

#endif
