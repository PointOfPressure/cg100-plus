/* V210FORMLOOK: the drawing beside a form (formview.h). A form's own function draws it, in any size it is asked for, with the
   calls below; it is kept as a list, so that the next key only draws it again with another part lit.

   One function places every label of every drawing (fpic.c, place): it measures the label's ink, looks for room round the point the label
   belongs to, 3 px clear of every line, arrow and other label, first on the side that was asked for. No room: the drawing is made again
   with wider margins; only then the shorter text is taken (the letter for the value).

   Coordinates: 0, 0 is the top left of the room there is, p->w and p->h its size; y goes down. Stay inside: a line that leaves the room is
   the test's error (tests/v210formlooktest.py) */
#ifndef FPIC_H
#define FPIC_H
#include <stdbool.h>

typedef struct fp {
    double w, h;                        /* the room for lines: labels may also stand in the margin round it */
    bool answer;                        /* beside an answer: directions as they were found; else as the form's words say */
    struct fv_form const *f;
} fp_t;
enum { FP_IN, FP_E, FP_NE, FP_N, FP_NW, FP_W, FP_SW, FP_S, FP_SE, FP_HERE };     /* where a label stands from its point; FP_IN: on it (inside a block);
                                                                                      FP_HERE: on it or not at all (a part of a Venn diagram: beside it is another part) */
#define FP_NONE 255                     /* a part that no row has: never lit */
#define FP_IS(k) (224 + (k))            /* (fv_look_t.map) */

void fp_line(double x0, double y0, double x1, double y1, int part);
void fp_dash(double x0, double y0, double x1, double y1, int part);
void fp_arrow(double x0, double y0, double x1, double y1, int part);          /* its head at x1, y1 */
void fp_arc(double cx, double cy, double r, double a0, double a1, int part);    /* degrees, from the right, anticlockwise */
void fp_dot(double x, double y, int part);
void fp_measure(double x0, double y0, double x1, double y1, int part);         /* a length: a line with a tick at each end */
void fp_ground(double x0, double y0, double x1, double y1);                    /* a surface: its line, short strokes below it */
/* text: what is wanted there; less: what will do ("" or NULL: only the text) */
void fp_label(double x, double y, int side, char const *text, char const *less, int part);
/* from here on (until fp_lit(false)): only seen while its row is lit, such as a beam's distances, that would not all have room */
void fp_lit(bool only);
/* the label of row i: its value with its unit if it has one ("30\x9c"), else its letter. Beside an answer the answer's value, or what was typed */
void fp_row(double x, double y, int side, int i);
/* what is in row i: the text as it would be drawn (NULL: empty); its number, or none */
char const *fp_text(int i);
double fp_num(int i, double none);
bool fp_pair(double *x, double *y);         /* beside an answer that is two numbers in brackets */
double fp_at(int i, double x, bool *ok);    /* what row i, an expression in x, is at x */
bool fp_has(int i);                     /* typed, or beside an answer found */
bool fp_gone(int i);                    /* empty, and there is none of it: "none" and "smooth" in the form, not found beside an answer */
int fp_pick(int i);                     /* a row of choices: which */
char const *fp_unit(int i);             /* ... its unit ("" none) */
/* the curve of the normal distribution over its axis, with the part between z0 and z1 shaded (nothing if they are the same); where a z is on the axis, and what
   is left of it, and back */
typedef struct { double x, y, h, s; } fp_bell_t;
fp_bell_t fp_bell(fp_t const *p);
void fp_shade(fp_bell_t const *b, double z0, double z1, int part);
double fp_bell_x(fp_bell_t const *b, double z);
double fp_phi(double z);
double fp_z(double p);
/* a slope from A at the bottom left (or right: turn), s along it from its foot and u out of it; angle in degrees as it is drawn */
typedef struct { double x, y, c, s, len; int m; } fp_slope_t;
fp_slope_t fp_slope(double angle, double x0, double y0, double x1);
void fp_on(fp_slope_t const *k, double s, double u, double *x, double *y);
void fp_block(fp_slope_t const *k, double s, double half, int part, double *x, double *y);     /* a block with the middle of its base s along; its centre */
void fp_push(fp_slope_t const *k, double x, double y, double turn, double r0, double r1, int part, double *ex, double *ey);  /* an arrow from (x, y), turn degrees from up the slope; where it ends */

/* --- for formview.c */
bool fp_make(struct fv_form const *f, void (*draw)(fp_t const *), int x0, int y0, int x1, int y1, bool answer, unsigned key);    /* false: no memory, or no room for its labels */
void fp_show(int lit);
void fp_free(void);
#endif
