/* V210FORMWORDS: the words of the Formula Solver's forms outside mechanics (x_look.h). Data only; how to write one: docs/FORMS.md.
   A row is the engine's field number (x_formula.c's fields). The Formula Solver's Triangle opens Solve a Question's (lk_pure.c). Normal and the two Series forms keep the old view: their own keys
   (P(X<x) turned round, the "First terms" row) are not in the new one */
#include "x_look.h"
#define R(f, n, s, y) { f, 0, n, s, y }
#define P(f, n, s, y) { f, FV_PLAIN, n, s, y }
#define M(f, n, s, y) { f, FV_MORE, n, s, y }
#define E(f, n, s, y, e) { f, 0, n, s, y, e }              /* e: what an empty one means */
#define LK(id, what, when, like, ...) static fv_row_t const id##_r[] = { __VA_ARGS__ }; static fv_look_t const id = { what, when, like, LOOK_ROWS(id##_r) };

LK(farc_k, "Arcs, sectors and segments of a circle.", "For parts of a circle, with angles in radians.", "Radius 5, angle 1.2. Find the arc and the area.",
   E(0, "Radius", "r", "Of the circle", "found"), E(1, "Angle at the centre", TH, "In radians", "found"), E(2, "Arc length", "", "The curved edge", "found"),
   E(3, "Sector area", "", "The whole slice", "found"), E(4, "Segment area", "", "Between the chord and the arc", "found"),
   E(5, "Chord length", "", "The straight line across", "found"), E(6, "Perimeter of the sector", "", "The arc and two radii", "found"))

fv_look_t const *lk_formula(int which)
{
    switch(which) {
    case 16: return &farc_k;
    }
    return NULL;
}
