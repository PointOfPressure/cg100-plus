/* V210FORMWORDS: the words of Solve a Question's pure maths types (x_look.h, formview.h's fv_look_t). Data only; how to write one: docs/FORMS.md.
   A row is the engine's field number (x_eqx.c's sforms[]), its words, the exam's letter and one sentence. P: the sentence says no more than the name */
#include "x_look.h"
#include "lk_draw.h"
#include "x_solve.h"
#include "showme.h"
#define R(f, n, s, y) { f, 0, n, s, y }
#define P(f, n, s, y) { f, FV_PLAIN, n, s, y }
#define M(f, n, s, y) { f, FV_MORE, n, s, y }
#define E(f, n, s, y, e) { f, 0, n, s, y, e }              /* e: what an empty one means */
#define LKA(id, what, when, like, ans, ...) static fv_row_t const id##_r[] = { __VA_ARGS__ }; static fv_look_t const id = { what, when, like, LOOK(id##_r, ans) };
#define LK(id, what, when, like, ...) static fv_row_t const id##_r[] = { __VA_ARGS__ }; static fv_look_t const id = { what, when, like, LOOK_ROWS(id##_r) };

#define LKD(id, d, what, when, like, ...) static fv_row_t const id##_r[] = { __VA_ARGS__ }; static fv_look_t const id = { what, when, like, LOOK_ROWS(id##_r), .draw = d };
#define CURVE(f) R(f, "Curve", "y", "Its equation as the question prints it")
#define ACC(f) ROW_ACC(f)

LK(stat_k, "Where a curve is flat: dy/dx=0.", "For turning points, maximum or minimum, and their nature.", "Find the stationary points of y=x" "\xe5\xc3" "-3x.",
   CURVE(0), E(1, "Point it goes through", "", "Only to find letters such as p and q", "none"), R(2, "Flat at x", "", "Where dy/dx is 0, if the question says so"))

LK(tan_k, "The line that touches a curve, or is at right angles to it.", "For the equation of a tangent or a normal.", "Find the tangent to y=x" SQ "+3x at x=2.",
   CURVE(0), R(1, "x of the point", "", "Where the line touches. Its y is found"), R(2, "Or its gradient", "m", "Or a line it is parallel to: y=3x+1"),
   R(3, "Or y of the point", "", "If y is given instead of x"))

LKD(area_k, lkd_area, "The area between a curve and a line, or the x-axis.", "For a shaded region bounded by curves.", "Find the area between y=4-x" SQ " and the x-axis.",
   CURVE(0), R(1, "Other edge", "", "The x-axis, a line, or a flat line on the curve"), R(2, "Line", "y", "Its right side, for y="),
   R(3, "From x", "", "Left end. Empty: where they meet"), R(4, "To x", "", "Right end. Empty: where they meet"))

LK(trig_k, "An equation with sin, cos or tan.", "For every solution in a range of angles.", "Solve 2cos x=1 for 0 to 360.",
   R(0, "Equation", "", "In x or " TH ", as printed"), R(1, "From", "", "The start of the range"), R(2, "To", "", "The end of the range"),
   E(3, "Show it is", "", "The equation part (a) gives", "none"))

LK(pfrac_k, "Splits one fraction into simpler ones.", "Before integrating or expanding a fraction.", "Split (5x+1)/((x-1)(x+2)).",
   R(0, "Fraction", "", "Top and bottom as printed"), R(1, "Then", "", "What the next part asks"), R(2, "Integral from", "", "Empty: no limits, +c"),
   R(3, "Integral to", "", "Empty: no limits, +c"), R(4, "Number of terms", "", "For the expansion. Empty: 3"))

LK(binom_k, "Expands a bracket to a power as a series in x.", "For (1+ax) to the n, and estimates from it.", "Expand (1+3x)" "\xe5\xc3" " up to x" SQ ".",
   R(0, "Bracket", "", "With its power, as printed"), R(1, "Terms", "", "How many, or the last power: x" SQ), R(2, "Estimate at x", "", "The small x that gives the number wanted"),
   R(3, "Integrate from", "", "Only if the expansion is integrated"), R(4, "Integrate to", "", "Only if the expansion is integrated"))

LK(coef_k, "One coefficient of an expansion, or the k that gives it.", "When a question gives or asks one coefficient.", "Find the x" SQ " coefficient of (1-5x)" "\xe5\xc7" ".",
   R(0, "Bracket with a power", "", "Type the letter k with ALPHA"), R(1, "Bracket in front", "", "One that multiplies it. None: empty"),
   R(2, "Power of x", "", "2 for the coefficient of x" SQ), E(3, "Coefficient", "", "Given: finds k or n. Empty: it is found", "found"))

#define LIM R(3, "Lower limit", "", "Both empty: no limits, +c"), R(4, "Upper limit", "", "Both empty: no limits, +c")
LK(parts_k, "Integrates a product, one part times the other.", "For things like x sin x or x" SQ " ln x.", "Integrate x sin x.",
   R(0, "Function to integrate", "f(x)", "The whole product"), E(1, "Part to differentiate", "u", "Empty: chosen for you", "chosen"), LIM)

LK(subst_k, "Integrates by changing to a new letter u.", "When the question gives the substitution.", "Integrate 2x(x" SQ "+1)" "\xe5\xc3" " with u=x" SQ "+1.",
   R(0, "Function to integrate", "f(x)", "As the question prints it"), R(1, "Substitution", "u", "The one the question gives"), LIM)

LK(root_k, "Finds a root of f(x)=0 by trying values.", "For show there is a root, Newton-Raphson or iteration.", "Show x" "\xe5\xc3" "-2x-5=0 has a root between 2 and 3.",
   E(0, "Function", "f(x)", "A root is where this is 0", "none"), R(1, "Root lies from", "", "For the sign change. Empty: no check"),
   R(2, "Root lies to", "", "For the sign change. Empty: no check"), R(3, "Method", "", "The one the question names"),
   R(4, "Iteration formula", "g(x)", "x=g(x), for iteration only"), R(5, "First value is called", "", "x0 or x1, as the question says"),
   R(6, "First value", "", "Empty: no iterations"), R(7, "Steps", "", "How many new values, 1 to 20"), ACC(8))

#define PT(a, n) P(a, n ", x", "", "Its x"), P(a + 1, n ", y", "", "Its y"), R(a + 2, n ", z", "", "Empty: in 2D")
LK(vect_k, "Two or three points and what joins them.", "For distance, direction, angle or area from points.", "A(1,2,0), B(4,6,0): find AB and its length.",
   PT(1, "Point A"), PT(5, "Point B"), PT(9, "Point C"))

LK(impl_k, "A curve whose equation mixes x and y.", "For dy/dx, a tangent or the flat points.", "Find the tangent to x" SQ "+xy+y" SQ "=7 at (1,2).",
   R(0, "Curve", "", "Its equation. y is ALPHA Y"), R(1, "x of the point", "", "One of x, y is enough"), R(2, "y of the point", "", "One of x, y is enough"),
   R(3, "Flat points", "", "Where dy/dx is 0"))

LK(param_k, "A curve given by x and y in terms of t.", "For dy/dx, a tangent or the flat points.", "x=t" SQ ", y=2t: find the tangent at t=3.",
   R(0, "x in terms of t", "x", "t is the x," TH ",T key"), R(1, "y in terms of t", "y", "t is the x," TH ",T key"),
   E(2, "Value of t", "t", "For the tangent and normal there", "none"), R(3, "Flat points", "", "Where dy/dt is 0"))

LK(rform_k, "Turns a sin x+b cos x into one wave.", "For R and the angle, and the biggest and smallest.", "Write 2sin x+5cos x as R sin(x+" AL ").",
   R(0, "Expression", "", "Like a sin x+b cos x"), R(1, "Form", "", "The one the question asks"), E(2, "Max and min of", "", "Made from it, like 14-(...). Empty: the same", "same"), ACC(3))

LKD(tri_k, lkd_triangle, "A triangle without a right angle.", "For missing sides, angles or the area.", "Sides 7 and 8 with 60" DEG " between: find the third.",
   R(0, "Side", "a", "Opposite angle A"), R(1, "Side", "b", "Opposite angle B"), R(2, "Side", "c", "Opposite angle C"),
   R(3, "Angle", "A", "Opposite side a"), R(4, "Angle", "B", "Opposite side b"), R(5, "Angle", "C", "Opposite side c"), P(6, "Area", "", "Of the triangle"), ACC(7))

LKD(sector_k, lkd_sector, "A slice of a circle.", "For arc length, areas and perimeter, in radians.", "r=6 and angle 1.2: find the arc and the area.",
   P(0, "Radius", "r", "Of the circle"), R(1, "Angle", TH, "In radians"), R(2, "Arc length", "", "The curved edge"), R(3, "Sector area", "", "The whole slice"),
   R(4, "Segment area", "", "Between the chord and the arc"), R(5, "Chord length", "", "The straight line across"), R(6, "Perimeter of sector", "", "Arc and two radii"), ACC(7))

LK(de_k, "An equation with a rate, solved for the curve.", "For dy/dx=something, with separating the letters.", "dh/dt=24-5h with h=2 when t=0. Find h.",
   R(0, "Rate", "", "Which d over d the question uses"), E(1, "Number in front", "", "1200 in 1200dh/dt. Empty: 1", "1"), R(2, "Rest of the equation", "", "The other side, ALPHA for letters"),
   R(3, "Start: when x is", "", "Empty: the answer has +c"), R(4, "Start: y is", "", "Empty: the answer has +c"),
   E(5, "Then y when x is", "", "A later value, if asked", "not asked"), E(6, "Then x when y is", "", "A later value, if asked", "not asked"))

LK(rates_k, "Links two rates with the chain rule.", "For a shape growing or draining over time.", "A sphere grows at dr/dt=2. Find dV/dt at r=5.",
   R(0, "Formula", "y", "With its letter, like V=..."), R(1, "Rate given", "", "Which rate the question gives"), R(2, "Its value", "", "The rate, like 5"),
   R(3, "At x", "x", "Empty: the answer in terms of x"))

static fv_ans_t const model_a[] = { { "A", "Number in front", "A", FP_NONE }, { "k", "Constant in the power", "k", FP_NONE } };
LKA(model_k, "Growth and decay, or a straight line on a log graph.", "For y=Ae^(kx), ab^x or ax^n from data.", "y=Ae^(kx) goes through (0,3) and (2,12).", model_a,
   R(0, "Model", "", "As the question writes it"), R(1, "Given by", "", "What the question tells you"), R(2, "Logs used", "", "ln, or log base 10"),
   R(3, "First point, x", "", "A point on the model"), R(4, "First point, y", "", "A point on the model"), R(5, "Second point, x", "", "A point on the model"),
   R(6, "Second point, y", "", "A point on the model"), R(7, "Gradient of log graph", "", "Of the straight line"), R(8, "Intercept of log graph", "", "Where the line meets the axis"),
   E(9, "Find y when x is", "", "Empty: nothing to find", "none"), E(10, "Find x when y is", "", "Empty: nothing to find", "none"),
   M(11, "Number added", "c", "The 21 in 21+Ae^(-kt)"), ACC(12))

LK(opt_k, "The largest or smallest a shape can be.", "For maximum area or volume, or least material.", "A rectangle has perimeter 40. Find its largest area.",
   R(0, "Shape", "", "The one in the question"), E(1, "Value given", "", "A number or a letter", "a value"), R(2, "Quantity", "", "In x and y, for Other"),
   R(3, "Rule joining x and y", "", "Like 2x+y=100, for Other"))

LKD(circle_k, lkd_circle, "A circle from its equation, centre or points.", "For centre, radius, tangents and cuts.", "Find the centre of x" SQ "+y" SQ "-4x+6y=12.",
   E(0, "Equation", "", "Or give centre and radius, or points", "found"), E(1, "Centre", "", "A point, like (3,-2)", "found"), E(2, "Radius", "r", "Of the circle", "found"),
   R(3, "Point A", "", "A point on the circle"), R(4, "Point B", "", "A and B only: ends of a diameter"), R(5, "Point C", "", "A third point on the circle"),
   R(6, "Test point", "P", "Inside, on or outside it"), R(7, "Cuts the axis", "", "The chord AB where it crosses"), R(8, "Line to test", "", "Does it cut or touch the circle"))

LK(chord_k, "The gradient from the chord as h goes to 0.", "For a proof of dy/dx from first principles.", "Prove the gradient of y=x" SQ " is 2x.",
   CURVE(0), E(1, "x of point A", "", "Empty: any x, so you get dy/dx", "any x"))

LK(perr_k, "How far out a model or estimate is.", "For percentage error.", "The model gives 48 and the true value is 50.",
   R(0, "Value found", "", "By the model or method"), P(1, "True value", "", "The exact one"), ACC(2))

static fv_ans_t const seq_a[] = { { "r", "Common ratio", "r", FP_NONE }, { "d", "Common difference", "d", FP_NONE } };
LKA(seq_k, "A sequence: its terms, limit and sum.", "For u" "\xe5\xde" " rules, sum formulas and three terms.", "u1=2 and each term is 3 times the last, plus 1.", seq_a,
   R(0, "Given by", "", "How the question gives it"), E(1, "Multiplier", "p", "In the next term pu+q", "found"), E(2, "Added", "q", "In the next term pu+q", "found"),
   P(3, "First term", "u" S1, "The first term"), P(4, "Second term", "u" S2, "The second term"), P(5, "Third term", "u" S3, "The third term"),
   P(6, "Fourth term", "u" S4, "The fourth term"), R(7, "Sum formula", "S" "\xe5\xde", "Of n terms, like n" SQ "+2n"))

LK(func_k, "Domain, range, inverse and composites of f.", "For range, inverse or gf and fg.", "f(x)=2x+3 with x" "\x12" "0. Find the range and the inverse.",
   R(0, "Function", "f(x)", "As printed"), E(1, "x starts at", "", "Empty: found from the function", "found"), E(2, "x ends at", "", "Empty: found from the function", "found"),
   E(3, "Second function", "g(x)", "For gf and fg. Empty: only f", "only f"), R(4, "Range of", "", "Also its inverse"), E(5, "Inverse to show", "", "The form the question gives", "none"))

LK(disc_k, "How many roots a quadratic has.", "For equal roots, no roots or a value of k.", "Find k if x" SQ "-6x+k=0 has equal roots.",
   R(0, "Quadratic", "", "In x. A letter like k stays"), R(1, "Roots", "", "What the question says about them"))

LK(proof_k, "A proof, or one case that breaks a statement.", "For prove that, or give a counter example.", "Prove n" SQ "+n is even for every whole n.",
   E(0, "Expression", "", "The one in the statement", "my own"), R(1, "Statement says it is", "", "What the statement claims"), E(2, "Of what number", "", "For a multiple of, or more than", "none"),
   R(3, "The letters are", "", "What the question says they are"), R(4, "Do", "", "Prove it, or show it is false"), R(5, "Standard proof", "", "A proof to learn by heart"))

LK(intg_k, "New integrals from ones you are given.", "When integrals are given but not the function.", "Given the integral from 1 to 3 is 7, find it for 3f(x)+2.",
   P(0, "Given from", "", "Lower limit"), P(1, "Given to", "", "Upper limit"), P(2, "Given value", "", "What it equals"),
   R(3, "Second given from", "", "Empty: only one given"), P(4, "Second given to", "", "Upper limit"), P(5, "Second value", "", "What it equals"),
   P(6, "Find from", "", "Lower limit"), P(7, "Find to", "", "Upper limit"), E(8, "Times f(x) by", "k", "The 3 in 3f(x)+2", "1"), E(9, "Then add", "c", "The 2 in 3f(x)+2", "0"), ACC(10))

LK(assume_k, "What a modelling assumption means.", "For state an assumption, or criticise the model.", "Why is the string said to be light?",
   R(0, "About", "", "What the question asks about"))

LK(factor_k, "The factor theorem: p(a)=0 means x-a is a factor.", "For show a factor, or find letters from factors.", "p(x)=x" "\xe5\xc3" "-7x+k has factor x-2. Find k.",
   R(0, "Polynomial", "p(x)", "With its letters, as printed"), R(1, "Factor", "", "Like x-3 or 2x+1"), E(2, "Second factor", "", "Only if one is given", "none"))

LK(logs_k, "An equation with logs, all of one base.", "For log equations in x.", "Solve log(x)+log(x-3)=1.",
   R(0, "Equation", "", "Every log in the same base"), E(1, "Letter wanted", "", "If there are two. Empty: x", "x"))

LK(shape_k, "Points as vectors: in line, parallel or which shape.", "For parallel, straight line or name the shape.", "Is A(1,2), B(3,4), C(5,6) a straight line?",
   P(0, "Point A", "", "Its position vector"), P(1, "Point B", "", "Its position vector"), R(2, "Point C", "", "Is A, B, C one straight line"),
   R(3, "Point D", "", "Which shape is ABCD"), E(4, "AB parallel to", "", "A direction to test", "none"))

LK(trans_k, "Where a graph goes under y=af(bx+c)+d.", "For stretches, shifts and reflections.", "Where does (2,5) on y=f(x) go on y=3f(x)-1?",
   E(0, "Old function", "f(x)", "Only if it is printed", "not given"), E(1, "Times outside", "a", "a in af(bx+c)+d", "1"), E(2, "Times x", "b", "b in af(bx+c)+d", "1"),
   E(3, "Added inside", "c", "c in af(bx+c)+d", "0"), E(4, "Added outside", "d", "d in af(bx+c)+d", "0"), E(5, "Point on the old curve", "", "Where does it move to", "none"))

fv_look_t const *lk_pure(int t)
{
    if(show_on) return NULL;    /* a Show Me lesson presses the keys of the form as it was (cgos/lessons/forms/) */
    switch(t) {
    case XS_STAT: return &stat_k; case XS_TANGENT: return &tan_k; case XS_AREA: return &area_k; case XS_TRIG: return &trig_k; case XS_PFRAC: return &pfrac_k;
    case XS_BINOM: return &binom_k; case XS_COEF: return &coef_k; case XS_PARTS: return &parts_k; case XS_SUBST: return &subst_k; case XS_ROOT: return &root_k;
    case XS_VECT: return &vect_k; case XS_IMPLICIT: return &impl_k; case XS_PARAM: return &param_k; case XS_RFORM: return &rform_k; case XS_TRIANGLE: return &tri_k;
    case XS_SECTOR: return &sector_k; case XS_DE: return &de_k; case XS_RATES: return &rates_k; case XS_MODEL: return &model_k; case XS_OPT: return &opt_k;
    case XS_CIRCLE: return &circle_k; case XS_CHORD: return &chord_k; case XS_PERR: return &perr_k; case XS_SEQ: return &seq_k; case XS_FUNC: return &func_k;
    case XS_DISC: return &disc_k; case XS_PROOF: return &proof_k; case XS_INTGIVEN: return &intg_k; case XS_ASSUME: return &assume_k; case XS_FACTOR: return &factor_k;
    case XS_LOGS: return &logs_k; case XS_SHAPE: return &shape_k; case XS_TRANS: return &trans_k;
    }
    return NULL;
}
