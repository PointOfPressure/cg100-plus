/* V210FORMWORDS: the words of the Formula Solver's forms outside mechanics (x_look.h). Data only; how to write one: docs/FORMS.md.
   A row is the engine's field number (x_formula.c's fields); Arithmetic's "First terms" is the one after its last. The Formula Solver's Triangle opens Solve a
   Question's (lk_pure.c) */
#include "x_look.h"
#include "lk_draw.h"
#include <math.h>
#define R(f, n, s, y) { f, 0, n, s, y }
#define P(f, n, s, y) { f, FV_PLAIN, n, s, y }
#define M(f, n, s, y) { f, FV_MORE, n, s, y }
#define E(f, n, s, y, e) { f, 0, n, s, y, e }              /* e: what an empty one means */
#define LK(id, what, when, like, ...) static fv_row_t const id##_r[] = { __VA_ARGS__ }; static fv_look_t const id = { what, when, like, LOOK_ROWS(id##_r) };

#define LKD(id, d, what, when, like, ...) static fv_row_t const id##_r[] = { __VA_ARGS__ }; static fv_look_t const id = { what, when, like, LOOK_ROWS(id##_r), .draw = d };
LKD(farc_k, lkd_sector, "Arcs, sectors and segments of a circle.", "For parts of a circle, with angles in radians.", "Radius 5, angle 1.2. Find the arc and the area.",
   E(0, "Radius", "r", "Of the circle", "found"), E(1, "Angle at the centre", TH, "In radians", "found"), E(2, "Arc length", "", "The curved edge", "found"),
   E(3, "Sector area", "", "The whole slice", "found"), E(4, "Segment area", "", "Between the chord and the arc", "found"),
   E(5, "Chord length", "", "The straight line across", "found"), E(6, "Perimeter of the sector", "", "The arc and two radii", "found"))

/* where a value stands on the curve: from its z, its probability, or itself with the mean and the standard deviation; none: at */
static double z_of(int x, int pr, int z, int mean, int sd, double at)
{
    double const v = fp_num(z, NAN), p = fp_num(pr, NAN), a = fp_num(x, NAN), m = fp_num(mean, NAN), s = fp_num(sd, NAN);
    if(isfinite(v)) return v;
    if(isfinite(a) && isfinite(m) && s > 0) return (a - m) / s;
    if(p > 0 && p < 1) return fp_z(fp_unit(pr)[0] == 'a' ? 1 - p : p);
    return isfinite(a) && isfinite(m) && a != m ? a > m ? 1 : -1 : at;
}
static void side(fp_bell_t const *b, double z, int pr) { bool const up = fp_unit(pr)[0] == 'a'; fp_shade(b, up ? z : -4, up ? 4 : z, pr); }
static void norm_d(fp_t const *p)
{
    fp_bell_t const b = fp_bell(p);
    double const z = z_of(0, 1, 2, 3, 4, 1);
    bool const up = fp_unit(1)[0] == 'a';
    side(&b, z, 1);
    fp_dash(b.x, b.y, b.x, b.y - b.h, 3);
    fp_line(fp_bell_x(&b, z), b.y + 3, fp_bell_x(&b, z), b.y - b.h * exp(-z * z / 2), 0);
    fp_row(fp_bell_x(&b, z), b.y + 3, FP_S, 0);
    fp_row(b.x, b.y, FP_S, 3);
    fp_row(fp_bell_x(&b, up ? (z > 1 ? z : 1) : (z < -1 ? z : -1)), b.y - b.h / 2, up ? FP_NE : FP_NW, 1);
}
static void norm2_d(fp_t const *p)
{
    fp_bell_t const b = fp_bell(p);
    double z1 = z_of(0, 1, 2, 6, 7, -1), z2 = z_of(3, 4, 5, 6, 7, 1);
    fp_dash(b.x, b.y, b.x, b.y - b.h, 6);
    for(int i = 0; i < 2; i++) {
        double const z = i ? z2 : z1, x = fp_bell_x(&b, z);
        fp_line(x, b.y + 3, x, b.y - b.h * exp(-z * z / 2), 3 * i);
        fp_row(x, b.y + 3, FP_S, 3 * i);
        fp_lit(true);
        side(&b, z, 3 * i + 1);
        fp_lit(false);
    }
    fp_row(b.x, b.y, FP_S, 6);
}
#define SI "\xe6\x51"
#define PROB "Above for \"exceeds\", \"more than\""
static fv_row_t const norm_r[] = {
    { 0, FV_PLAIN, "Value", "x", "Of what is measured" }, { 1, FV_PLAIN, "Probability", "", PROB }, { 3, FV_PLAIN, "Mean", MU, "Of the distribution" },
    { 4, 0, "Standard deviation", SI, "N(" MU "," SI SQ ") has its square" }, { 2, FV_MORE, "Standardised value", "z", "How many standard deviations above the mean" },
};
static fv_ans_t const norm_a[] = { { "P(X<x)", "Probability", "", 1 } };
static fv_look_t const norm_k = {
    "A normal distribution: a value and the probability below or above it.", "To find the mean, the standard deviation, a value or a probability from the others.",
    "X ~ N(" MU ",16) and P(X>30)=0.2. Find " MU ".", LOOK(norm_r, norm_a), .draw = norm_d
};
static fv_row_t const norm2_r[] = {
    { 0, FV_PLAIN, "First value", "x" S1, "Of what is measured" }, { 1, FV_PLAIN, "Its probability", "", PROB }, { 3, FV_PLAIN, "Second value", "x" S2, "Of what is measured" }, { 4, FV_PLAIN, "Its probability", "", PROB },
    { 6, FV_PLAIN, "Mean", MU, "Of the distribution" }, { 7, 0, "Standard deviation", SI, "N(" MU "," SI SQ ") has its square" },
    { 2, FV_MORE, "First, standardised", "z" S1, "How many standard deviations above the mean" }, { 5, FV_MORE, "Second, standardised", "z" S2, "How many standard deviations above the mean" },
};
static fv_ans_t const norm2_a[] = { { "P(X<x" S1 ")", "First probability", "", 1 }, { "P(X<x" S2 ")", "Second probability", "", 4 } };
static fv_look_t const norm2_k = {
    "A normal distribution with two values and their probabilities.", "To find the mean and the standard deviation when neither is given.",
    "P(X<40)=0.1 and P(X>60)=0.25. Find " MU " and " SI ".", LOOK(norm2_r, norm2_a), .draw = norm2_d
};
static fv_row_t const ap_r[] = {
    { 13, 0, "The first few terms", "", "As the question has them: 3,7,11" }, P(3, "First term", "a", "The one it starts with"), P(4, "Common difference", "d", "Added each time"),
    R(5, "Which term, how many", "n", "The 20th term, or 20 terms: 20"), P(6, "Value of that term", "u\xe5\xde", "The nth term"), P(7, "Sum of the first n", "S\xe5\xde", "Of n terms"),
    M(11, "Which other term", "", "Two terms are given: the second one's number"), M(12, "Value of the other term", "", "Two terms are given: the second one"),
    M(0, "Term after the \xe5\x51", "", "As it is printed: 3r+2"), M(1, "\xe5\x51 starts at", "", "The number under it"), M(2, "\xe5\x51 ends at", "", "The number over it"),
    M(8, "Terms in the sum", "", "Only if it is another n than the term's"), M(9, "Second series: a", "", "Its first term"), M(10, "Second series: d", "", "Its common difference"),
};
static fv_ans_t const ap_a[] = {
    { "First term a", "First term", "a", 3 }, { "Difference d", "Common difference", "d", 4 }, { "nth term: n", "Which term, how many", "n", 5 }, { "nth term", "Value of that term", "u\xe5\xde", 6 },
    { "Sum S\xe5\xde", "Sum of the first n", "S\xe5\xde", 7 }, { "l", "Value of that term", "u\xe5\xde", 6 }, { "S", "Sum of the first n", "S\xe5\xde", 7 },
};
static fv_look_t const ap_k = {
    "A series that goes up or down by the same amount each time.", "To find a term, a sum, how many terms, or the first term and the difference.",
    "The 5th term is 14 and the sum of the first 10 terms is 155. Find a and d.", LOOK(ap_r, ap_a)
};
static fv_row_t const gp_r[] = {
    P(2, "First term", "a", "The one it starts with"), P(3, "Common ratio", "r", "Multiplied by each time"), R(4, "Which term, how many", "n", "The 20th term, or 20 terms: 20"),
    P(5, "Value of that term", "u\xe5\xde", "The nth term"), P(6, "Sum of the first n", "S\xe5\xde", "Of n terms"), R(7, "Sum to infinity", "S\x7f\x53", "Only if r is between -1 and 1"),
    M(8, "Which other term", "", "Two terms are given: the second one's number"), M(9, "Value of the other term", "", "Two terms are given: the second one"),
    M(0, "Term after the \xe5\x51", "", "As it is printed: 3\xa9" "2^n"), M(1, "\xe5\x51 starts at", "", "The number under it"),
};
static fv_ans_t const gp_a[] = { { "Term n", "Value of that term", "u\xe5\xde", 5 }, { "Sum n", "Sum of the first n", "S\xe5\xde", 6 } };
static fv_look_t const gp_k = {
    "A series that is multiplied by the same number each time.", "To find a term, a sum, a sum to infinity, how many terms, or the ratio.",
    "The first term is 12 and the sum to infinity is 16. Find the common ratio.", LOOK(gp_r, gp_a)
};

fv_look_t const *lk_formula(int which)
{
    switch(which) {
    case 11: return &norm_k;
    case 12: return &norm2_k;
    case 13: return &ap_k;
    case 14: return &gp_k;
    case 16: return &farc_k;
    }
    return NULL;
}
