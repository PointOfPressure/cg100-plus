/* V210FORMWORDS: the words of Solve a Question's Further pure types, the second file (x_look.h). Data only; how to write one: docs/FORMS.md.
   A row is the engine's field number (x_eqx.c's sforms[], headings counted), its words, the exam's letter and one sentence */
#include "x_look.h"
#include "x_solve.h"
#include "showme.h"
#define R(f, n, s, y) { f, 0, n, s, y }
#define P(f, n, s, y) { f, FV_PLAIN, n, s, y }
#define M(f, n, s, y) { f, FV_MORE, n, s, y }
#define E(f, n, s, y, e) { f, 0, n, s, y, e }              /* e: what an empty one means */
#define LK_(id, talks, what, when, like, ...) static fv_row_t const id##_r[] = { __VA_ARGS__ }; static fv_look_t const id = { what, when, like, LOOK_ROWS(id##_r), .speaks = talks };
#define LK(id, ...) LK_(id, false, __VA_ARGS__)

LK(feig_k, "Eigenvalues, eigenvectors and powers of a matrix.", "For M=UDU^-1 and M to a high power.", "M has rows 4,1 and 2,3. Find M^5.",
   R(1, "M: row 1", "", "Commas between, such as 4,1"), R(2, "M: row 2", "", "Commas between"), E(3, "M: row 3", "", "Empty: no more rows", "none"),
   E(4, "Number in front of M", "", "A fraction written there, such as 1/5", "1"),
   M(6, "Eigenvector 1", "", "If given, such as 1,0,3"), M(7, "Its eigenvalue", "", "For eigenvector 1, if given"),
   M(8, "Eigenvector 2", "", "If the question gives it"), M(9, "Its eigenvalue", "", "For eigenvector 2"),
   M(10, "Eigenvector 3", "", "If the question gives it"), M(11, "Its eigenvalue", "", "For eigenvector 3"),
   E(12, "Power of M", "n", "Such as 5, or N (ALPHA 8). Empty: not asked", "none"))

LK(fdet_k, "Factorises a determinant with letters.", "For a 3 by 3 determinant of letters.", "Rows 1,a,a" SQ " / 1,b,b" SQ " / 1,c,c" SQ,
   R(0, "Row 1", "", "Commas between, letters with ALPHA"), R(1, "Row 2", "", "Commas between"), R(2, "Row 3", "", "Commas between"))

LK(ftrm_k, "The matrix of a transformation.", "For write down or combine transformations.", "Rotation of 90" DEG " about O, then enlarge by 2.",
   R(0, "Transformation", "", "What the question describes"), E(1, "Angle, m or factor", "", "Angle as printed, m, or the scale factor", "none"),
   M(3, "Done before: row 1", "", "Matrix of a first transformation"), M(4, "Done before: row 2", "", "Commas between"), M(5, "Done before: row 3", "", "For three dimensions"),
   M(6, "Point it ends at", "", "Such as (3,8): finds where it was"))

LK(flim_k, "A limit by series or l'H" "\xe6\x15" "pital's rule.", "For limits that give 0/0.", "(1-cos x)/x" SQ " as x tends to 0.",
   R(0, "Method", "", "The one the question asks for"), R(1, "Function", "f(x)", "What the limit is of"), E(2, "x tends to", "", "Empty: infinity", "infinity"))

LK(fineq_k, "Solves an inequality with fractions or |x|.", "For where one side is bigger.", "Solve |2x-1| < x+3",
   R(0, "Left side", "", "A fraction, Abs(x) or a cubic in x"), R(1, "Sign", "", "As printed"), R(2, "Right side", "", "In x"),
   E(3, "From x", "", "If x is limited to a range. Empty: all x", "all x"), E(4, "To x", "", "Empty: all x", "all x"))

LK(frat_k, "Asymptotes, range and turning points of a fraction.", "For sketching y=a polynomial over another.", "y=(x" SQ "+1)/(x-2)",
   R(0, "Curve", "y=", "The fraction in x"), E(1, "Meets the line y=", "", "K gives the range and turning points", "K"))

LK(fcon_k, "Ellipses, hyperbolas and parabolas.", "For conics, tangents and transformations.", "x" SQ "/9-y" SQ "/4=1. Find its asymptotes.",
   R(0, "Equation of curve", "", "In x and Y"), E(1, "Line", "", "One that meets or touches it: Y=Mx+C", "none"),
   M(2, "Moved by", "", "A translation, such as (2,-3)"), M(3, "Matrix: row 1", "", "Stretches or turns the curve: 2,0"),
   M(4, "Matrix: row 2", "", "Commas between"), M(5, "Second curve", "", "Finds what moves the first to it"),
   M(6, "Point on it", "", "Tangent and normal there: (4,3)"))

LK(farc_fk, "Arc length and surface of revolution.", "For length of a curve or area it sweeps.", "Length of y=x^1.5 from x=0 to 4.",
   R(0, "What to find", "", "Length, or surface about an axis"), E(1, "x in terms of t", "x=", "Parametric curve only. Empty: y is in x", "y=f(x)"),
   R(2, "y in x or t", "y=", "The curve"), R(3, "From", "", "Of x, t or \xe6\x47"), R(4, "To", "", "Of x, t or \xe6\x47"),
   M(5, "Or polar curve", "r=", "In \xe6\x47: leave x and y empty"))

LK(fred_k, "A reduction formula linking I(n) to a lower one.", "For find a reduction formula, then I(3).", "I(n) = integral of x^n e^x, 0 to 1",
   R(0, "Function integrated", "I(n)", "In x and N, such as x^N e^x"), R(1, "From", "", "Lower limit"), R(2, "To", "", "Upper limit"),
   E(3, "Then work out n=", "", "Empty: the formula only", "none"))

LK(fsimp_k, "Estimates an area from strips.", "For Simpson's rule or mid-ordinate rule.", "y=1/(1+x" SQ ") from 0 to 1 with 4 strips",
   R(0, "Rule", "", "The one the question names"), E(1, "Function", "y=", "In x. Empty: type the y values", "y values"),
   R(2, "From", "", "Lower limit"), R(3, "To", "", "Upper limit"), R(4, "Number of strips", "", "Or give the ordinates"),
   M(5, "Number of ordinates", "", "One more than the strips"), E(6, "y values of a table", "", "In order: 1.2,3.4,5", "none"))

LK(feul_k, "Steps along a differential equation.", "For Euler's method and improved ones.", "dy/dx=x+y, y=1 at x=0, step 0.1",
   R(0, "Method", "", "The formula the question prints"), R(1, "Right side of equation", "", "In x, Y and D for dy/dx (ALPHA)"),
   R(2, "Start x", "x\xe5\xd0", "Where it starts"), R(3, "Start y", "y\xe5\xd0", "The value there"), R(4, "Step length", "h", "Size of each step"),
   R(5, "Find y at x", "", "Where the question stops"), E(6, "dy/dx at the start", "", "Second order only", "none"),
   E(7, "Or y one step on", "y" S1, "Second order only", "none"))

LK(fosc_k, "A mass on a spring, with resistance and force.", "For damping and forced oscillation.", "m=2, k=50, resistance 4v, x=0.1, v=0",
   R(0, "Mass", "m", "In kg, or a letter"), E(1, "Stiffness", "k", "T=ke. Empty: two strings below", "two strings"),
   E(2, "Resistance divided by v", "", "4 for a resistance of 4v. Empty: none", "none"), E(3, "Other force", "", "In T, along x. Empty: none", "none"),
   E(4, "x when t=0", "x", "From the equilibrium position", "none"), E(5, "v when t=0", "v", "0 when it is let go", "none"),
   M(7, "Upper string: T per e", "", "Its tension divided by extension"), M(8, "Upper natural length", "", "Of the upper string"),
   M(9, "Lower string: T per e", "", "Its tension divided by extension"), M(10, "Lower natural length", "", "Of the lower string"),
   M(11, "Distance A to C", "", "Between the two fixed ends"))

LK_(fhfn_k, true, "A hyperbolic function: graph, range, derivative.", "For what sinh, cosh or tanh do.", "Find the exact value of cosh(ln 2).",
   R(0, "Function", "", "Which one"), E(1, "Value of", "", "Such as ln 2. Empty: x itself", "x"))

LK(frec_k, "Solves a recurrence relation.", "For u(n+2) = 5u(n+1) - 6u(n) and like.", "u(n+1)=2u(n)+1 with u(0)=1",
   R(0, "Equation", "", "U is u(n), V is u(n+1), W is u(n+2)"), E(1, "Number of first term", "", "Empty: 0", "0"),
   E(2, "First term", "", "The value given. Empty: letters", "letters"), E(3, "Next term", "", "Second order only", "none"),
   E(4, "Find u(n) for n=", "", "Empty: not asked", "none"), M(5, "First term beyond", "", "Finds the least n past this"))

LK(fsurf_k, "A surface z=f(x,y): stationary points and planes.", "For partial derivatives and tangent planes.", "z=x" SQ "+y" SQ "-4x. Find its stationary point.",
   R(0, "What to find", "", "What the question asks"), R(1, "Surface", "", "In x, Y, Z (ALPHA): Z=x" SQ "Y-3Y"),
   R(2, "Point", "", "On it: (1,2,3), or just x and y"), R(3, "Normal direction", "", "Wanted, such as (2,1,-1)"),
   R(4, "Section or contour", "", "x=2, Y=1 or Z=3"), E(5, "Change in x, y", "", "0.1,-0.2 for the change in z", "none"))

fv_look_t const *lk_fmore(int t)
{
    if(show_on) return NULL;    /* a Show Me lesson presses the keys of the form as it was (cgos/lessons/forms/) */
    switch(t) {
    case XS_FEIG: return &feig_k; case XS_FDET: return &fdet_k; case XS_FTRM: return &ftrm_k; case XS_FLIM: return &flim_k; case XS_FINEQ: return &fineq_k;
    case XS_FRAT: return &frat_k; case XS_FCON: return &fcon_k; case XS_FARC: return &farc_fk; case XS_FRED: return &fred_k; case XS_FSIMP: return &fsimp_k;
    case XS_FEUL: return &feul_k; case XS_FOSC: return &fosc_k; case XS_FHFN: return &fhfn_k; case XS_FREC: return &frec_k; case XS_FSURF: return &fsurf_k;
    }
    return NULL;
}
