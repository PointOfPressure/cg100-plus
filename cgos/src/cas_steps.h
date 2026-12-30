/* v210work: the lines between the lines (cas_steps.c): what a teacher writes for an everyday sum. Each writes rows into the
   Working (cas_work) and leaves none when it can't, or when its last line isn't the answer. cas_error is as it was after them. */
#pragma once
#include "cas.h"

/* a: an equation or inequality of the first degree in v, src what was typed; ans the value found (0: don't check) */
bool cas_steps_linear(cx a, int v, char const *src, cx ans);
/* the same with v² for v and a root at the end: 3x²-1=11; false: not of that kind (or its roots not real) */
bool cas_steps_square(cx a, int v, char const *src);
/* √(...)=c: squared; then its lines */
bool cas_steps_root(cx a, int v);
/* k/(ax+b)=c: multiplied by the bottom; its answer as solve()'s list, or 0 */
cx cas_steps_over(cx a, int v, char const *src);
void cas_steps_brackets(cx fac, int v);         /* a product = 0: each bracket 0 */
void cas_steps_expand(cx a, char const *src, cx r);
void cas_steps_factor(cx a, cx r);
void cas_steps_primes(int64_t n);
void cas_steps_compsq(cx f, int v, cx r);
void cas_steps_cancel(cx a, cx r);              /* simplify( of a fraction */
void cas_steps_partfrac(cx a, int v, cx r);
void cas_steps_split(cx a, int v, cx r);         /* the same for an integral: a = A/( ) + B/( ), then A and B */
extern bool cas_steps_own_identity;     /* the caller writes the identity itself (Solve a Question): "Then match coefficients" stays */
void cas_steps_conj(cx n, cx d, cx conj, cx nn, cx dd);     /* n/d times conj/conj is nn/dd: "Multiply top and bottom by", the product, its value */
void cas_steps_line(cx a, int v);               /* "= a", or "d/dx(...) = a" */
extern cx cas_steps_of;                         /* the term the next lines of a derivative are about, 0: the question itself */
bool cas_steps_as_powers(cx const *t, int n, int v, bool integral, cx const *lim);       /* a sum's 4/x³ is 4x^(-3): said if there is one */
void cas_steps_power(cx a, int v);              /* d/dx of kx^n */
void cas_steps_term(cx t, int v);               /* d/dx of t = ... */
void cas_steps_chain(cx a, cx u, int v);        /* y = g(u), dy/du, dy/dx with u put back */
void cas_steps_product(cx u, cx w, int v, bool quot);   /* the parts put in */
void cas_steps_det(cx const *e, int n);
void cas_steps_inv(cx const *e, int n);
/* Casio's Det(, Ref(, Rref( and a matrix's inverse: op MAT_DET... (matrix.h) of e, rows x cols, whose answer is ans (one value, or the matrix) */
bool cas_steps_matrix(int op, cx const *e, int rows, int cols, cx const *ans);
#define CAS_WHY_MAX 160
bool cas_why_of(char const *line, char *out, int size);         /* cas_why.c: why a line of a Working is allowed */
int cas_why_at(char const *line);
char const *cas_why_text(int i);
char const *cas_why_line(unsigned i);
extern bool cas_show_grid;                      /* cas_show: a list of rows as a matrix */
