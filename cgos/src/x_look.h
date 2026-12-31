/* V210FORMLOOK: what the forms of Solve a Question say and draw (formview.h's fv_look_t): x_look.c the A-level's mechanics, x_flook.c Further Maths' */
#pragma once
#include "formview.h"
/* type t's (XS_...); how: 0 AQA's rows, 1 another board's own, 2 GCSE's. NULL: it has none yet, and is drawn as it was */
fv_look_t const *xl_look(int t, int how);
/* which have one: asked before their part is opened, which takes 45 ms (a new look: here too, or its form stays as it was) */
#define LOOK_TYPE(t) (!XS_FURTHER(t))
#define LOOK_FTYPE(t) XS_FURTHER(t)       /* (Further Maths) */
#define LOOK_FORMULA(w) (((w) >= 1 && (w) <= 10) || ((w) >= 16 && (w) <= 23))
fv_look_t const *xl_flook(int t);
fv_look_t const *lk_fpure(int t), *lk_fmore(int t);
fv_look_t const *lk_pure(int t), *lk_stat(int t), *lk_formula(int which);                 /* V210FORMWORDS: the words of the other forms, a file a subject (lk_*.c) */
bool lk_words(char const *title, char const *lab, int nth, char const **name, char const **sym);        /* the words of a row that its table only gives a letter (lk_words.c) */
fv_look_t const *xl_formula(int which);         /* the Formula Solver's form (x_xlook.c) */
void xl_draw(int t, fp_t const *p), xl_fdraw(int t, fp_t const *p);     /* another form's drawing, with .map */
#define LOOK(rows, answers) .row = rows, .n = sizeof rows / sizeof *rows, .ans = answers, .nans = sizeof answers / sizeof *answers
#define LOOK_ROWS(rows) .row = rows, .n = sizeof rows / sizeof *rows
/* the last row of most of them */
#define ROW_ACC(field) { field, FV_MORE | FV_PLAIN, "Accuracy", "", "Only if the question asks for it: 3 significant figures" }
/* directions in words: + in full, + short, - in full, - short */
static fv_way_t way_slope __attribute__((unused)) = { "up the slope", "up", "down the slope", "down" }, way_across __attribute__((unused)) = { "to the right", "right", "to the left", "left" },
    way_up __attribute__((unused)) = { "upwards", "up", "downwards", "down" }, way_turn __attribute__((unused)) = { "clockwise", "clockwise", "anticlockwise", "anticlockwise" },
    way_gain __attribute__((unused)) = { "up", "up", "down", "down" }, way_speed __attribute__((unused)) = { "speeding up", "", "slowing down", "slowing" };
#define WAY_KEYS "Left, right: the other direction"

/* the signs, and what the drawings share */
/* a row and an answer name only what they have */
#pragma GCC diagnostic ignored "-Wmissing-field-initializers"
#define DEG "\x9c"
#define SQ "\xe5\xc2"
#define TH "\xe6\x47"
#define MU "\xe6\x4b"
#define AL "\xe6\x40"
#define OM "\xe6\x58"
#define BE "\xe6\x41"
#define LA "\xe6\x4a"
#define S1 "\xe5\xd1"
#define S2 "\xe5\xd2"
#define S3 "\xe5\xd3"
#define S4 "\xe5\xd4"
#define MS2 "m/s" SQ
#define PI_ 3.14159265358979323846     /* (fxlibc has no M_PI in this standard) */
#define RAD_ (PI_ / 180)
static inline double clamp(double v, double lo, double hi) { return v < lo ? lo : v > hi ? hi : v; }
/* a square object; its middle */
static __attribute__((unused)) void box(double x, double y, double half, int part)
{
    fp_line(x - half, y - half, x + half, y - half, part); fp_line(x + half, y - half, x + half, y + half, part);
    fp_line(x + half, y + half, x - half, y + half, part); fp_line(x - half, y + half, x - half, y - half, part);
}
void xl_arrows(fp_t const *p, double const (*v)[2], int n, int const *part, char const *const *name);     /* forces at a point: each to the right, up; true to scale */
