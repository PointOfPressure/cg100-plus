/* V210FORMWORDS: the words of Solve a Question's Further pure types (x_look.h). Data only; how to write one: docs/FORMS.md.
   A row is the engine's field number (x_eqx.c's sforms[], headings counted), its words, the exam's letter and one sentence */
#include "x_look.h"
#include "x_solve.h"
#include "showme.h"
#define R(f, n, s, y) { f, 0, n, s, y }
#define P(f, n, s, y) { f, FV_PLAIN, n, s, y }
#define M(f, n, s, y) { f, FV_MORE, n, s, y }
#define E(f, n, s, y, e) { f, 0, n, s, y, e }              /* e: what an empty one means */
#define LK(id, what, when, like, ...) static fv_row_t const id##_r[] = { __VA_ARGS__ }; static fv_look_t const id = { what, when, like, LOOK_ROWS(id##_r) };
LK(fz_k, "Complex numbers: modulus, argument, sums, products.", "For work with one or two complex numbers.", "z=3+4i, w=1-2i. Find z/w.",
   R(0, "First number", "z", "Such as 2+3i or 3e^(i\xe6\x4f/4)"), E(1, "Second number", "w", "Empty: only one number", "none"),
   E(2, "What to find", "", "In Z and W, such as Z/W. Conjg(Z) is z*", "|z|, arg z"))

LK(fzeq_k, "Solves an equation with complex numbers.", "For roots of z, or two equations in z and w.", "Solve z^3=-8i.",
   R(0, "Equation", "", "In Z, with W for z*: such as Z^6=-64"), E(1, "Known root", "", "One the question gives, such as 1+2i", "none"),
   E(2, "Second equation", "", "Two unknowns: Z, W, with U for z*, V for w*", "none"))

LK(fpgon_k, "The corners of a regular polygon on an Argand diagram.", "For one corner given, find the others.", "A square centred at 0 has a corner 1+i.",
   R(0, "Number of sides", "n", "5 for a pentagon, 6 for a hexagon"), R(1, "One corner", "", "As a complex number, such as 2+i"),
   E(2, "Centre", "", "As a complex number. Empty: 0", "0"))

LK(floci_k, "Draws loci on an Argand diagram.", "For |z-a|=r, arg(z-a) and regions.", "Show |Z-2|=3 and arg Z=\xe6\x4f/4.",
   R(0, "First locus", "", "In Z, as printed: Abs(Z-2)=3, Arg(Z+i)=\xe6\x4f/4"), E(1, "Second locus", "", "Where they meet, or the region with both", "none"))

LK(fmat_k, "Works out sums, products, determinants and inverses.", "For questions on one or two matrices.", "M has rows 2,1 and 1,3. Find its inverse.",
   R(1, "M: row 1", "", "Commas between, such as 2,1"), E(2, "M: row 2", "", "Empty: no more rows", "none"), E(3, "M: row 3", "", "Empty: no more rows", "none"),
   E(5, "N: row 1", "", "A second matrix, or a shape: (0,0),(1,0)", "none"), E(6, "N: row 2", "", "Empty: no more rows", "none"), E(7, "N: row 3", "", "Empty: no more rows", "none"))

LK(fplanes_k, "How three planes meet.", "For three equations in x, y and z.", "x+y+z=3, x-y=0 and 2x+z=3",
   R(0, "First plane", "", "In x, y, z as printed, letters allowed"), R(1, "Second plane", "", "In x, y, z"), R(2, "Third plane", "", "In x, y, z"))

LK(fvec_k, "Lines, planes and points in three dimensions.", "For angles, distances and where they meet.", "A(1,0,2), B(3,1,0). Find the line AB.",
   E(0, "Point A", "", "With commas, such as (1,0,-2)", "none"), E(1, "Point B", "", "With commas", "none"),
   E(2, "A vector", "", "Such as (2,-1,3) or 2i-j+3k", "none"), E(3, "First line", "", "(3,1,2)+T(1,0,4), or as (x-1)/2=y/3=z", "none"),
   E(4, "Second line", "", "Written like the first", "none"), E(5, "First plane", "", "In x, y, z, such as 2x-y+3z=4", "none"),
   E(6, "Second plane", "", "In x, y, z", "none"), M(7, "Point C", "", "With A and B: their plane and triangle"),
   M(8, "Sine or cosine of angle", "", "To find a letter, such as cos(60)"))

LK(fcross_k, "The vector product and what comes from it.", "For areas, volumes and normals.", "u=(2,1,0), v=(1,0,3). Find u\xa9v.",
   R(0, "First vector", "u", "With commas, letters allowed: (A,0,1)"), R(1, "Second vector", "v", "With commas"),
   M(2, "Given value of u\xa9v", "", "To find the letters"), M(3, "Third vector", "w", "For volumes and triple products"))

LK(fpolar_k, "A curve given by r and \xe6\x47: its shape and area.", "For polar curves, tangents and areas.", "r=1+cos \xe6\x47. Find the area inside.",
   R(0, "Equation of the curve", "r=", "In \xe6\x47 (SHIFT 2), or in x and y as printed"), E(1, "From angle", "", "In radians. Empty: 0", "0"),
   E(2, "To angle", "", "In radians. Empty: 2\xe6\x4f", "2\xe6\x4f"))

LK(finddiv_k, "Proof by induction that a number always divides.", "For prove that f(n) is divisible by a number.", "Prove 8^n-3^n is divisible by 5.",
   R(0, "Expression", "f(n)", "In N (ALPHA 8), such as 8^N-3^N"), R(1, "Divisible by", "", "The number that divides it"))

LK(findsum_k, "Proof by induction of a formula for a sum.", "For prove that a series adds up to a formula.", "Prove 1+2+...+n is n(n+1)/2.",
   R(0, "Term being added", "", "In R (ALPHA 6), such as R(R+1)"), R(1, "Formula for the sum", "", "Up to n, in N (ALPHA 8)"))

LK(findmat_k, "Proof by induction of a power of a matrix.", "For prove the formula for M to the power n.", "M has rows 1,1 and 0,1. Prove M^n.",
   R(1, "M: row 1", "", "Commas between, such as 2,1"), R(2, "M: row 2", "", "Commas between"), E(3, "M: row 3", "", "Empty: no more rows", "none"),
   R(5, "M^n: row 1", "", "The formula, in N (ALPHA 8): 2^N,0"), R(6, "M^n: row 2", "", "In N, commas between"), E(7, "M^n: row 3", "", "Empty: no more rows", "none"))

LK(findseq_k, "Proof by induction of an nth term formula.", "For a sequence given by its next term.", "u1=1, next=2u+1. Prove u(n)=2^n-1.",
   R(0, "First term", "u" S1, "The value given"), R(1, "Next term", "", "From U, the one before: 3U+2"), R(2, "nth term to prove", "", "In N (ALPHA 8)"))

LK(findder_k, "Proof by induction of the nth derivative.", "For prove a formula for the nth derivative.", "Prove for the nth derivative of xe^x.",
   R(0, "Function", "f(x)", "The function that is differentiated"), R(1, "Formula to prove", "", "The nth derivative, in N and x"))

LK(fsum_k, "Adds up a series, often by differences.", "For a sum from r=1 to n.", "Sum 1/(r(r+1)) from 1 to n.",
   R(0, "Term being added", "", "After the \xce\xa3, in R (ALPHA 6)"), E(1, "First value of r", "", "Below the \xce\xa3. Empty: 1", "1"),
   E(2, "Last value of r", "", "Above the \xce\xa3. Empty: n", "n"), E(3, "Value to go past", "", "Finds the least n. Empty: not asked", "none"))

LK(fcis_k, "Sums C and S together using C+iS.", "For series of cos or sin of multiple angles.", "Sum (1/2)^r cos(r\xe6\x47) for ever.",
   R(0, "Term of C or S", "", "In R from 0 and \xe6\x47: (1/2)^R cos(R\xe6\x47)"), E(1, "First value of r", "", "Empty: 0", "0"),
   E(2, "Last value of r", "", "Such as N. Empty: goes on for ever", "infinity"))

LK(fmac_k, "Maclaurin series, and estimates from it.", "For a function as powers of x.", "Expand ln(1+x) up to x^3.",
   R(0, "Function", "f(x)", "What is to be expanded"), E(1, "Highest power", "", "2 for up to x" SQ ". Empty: first 3 terms", "3 terms"),
   M(2, "Estimate at x", "", "Its value there and the percentage error"), M(3, "Number to estimate", "", "Such as ln(1.1): finds which x to use"))

LK(froots_k, "Roots of a polynomial without solving it.", "For sums, products and new equations.", "x^3-4x^2+7x-2=0 has roots a, b, c.",
   R(0, "Equation", "", "In x or Z, letters allowed"), E(1, "Its roots as written", "", "Such as A,B,A+B, if the question names them", "none"),
   E(2, "A root of new equation", "", "Such as 2A-1: finds that equation", "none"), E(3, "Sum to find", "", "Over the roots, such as 1/A+1/B+1/C", "none"),
   M(4, "Fact about the roots", "", "Such as A+B=4"))

LK(fde_k, "Solves a linear differential equation.", "For first and second order equations.", "y''-3y'+2y=0 with y=1 and y'=0 at x=0",
   R(0, "Letters used", "", "The question's letters for the rate"), E(1, "Times the second rate", "", "What multiplies it. Empty: not there", "absent"),
   E(2, "Times the first rate", "", "What multiplies dy/dx. Empty: not there", "absent"), E(3, "Times y", "", "What multiplies y. Empty: not there", "absent"),
   E(4, "Right side", "", "The terms without y or rates. Empty: 0", "0"), E(5, "Start: x", "", "Empty: general solution", "general"),
   E(6, "Start: y", "", "Its value at that x", "none"), E(7, "Start: dy/dx", "", "The rate at that x", "none"),
   R(8, "For large x", "", "If it says what y does far out"), M(9, "Find y at x", "", "With the start values filled in"))

LK(fsys_k, "Two linked differential equations.", "For dx/dt and dy/dt that use each other.", "dx/dt=3x-2y and dy/dt=2x-y",
   R(0, "Rate of x", "dx/dt", "In x and Y, letters allowed: KX-AY"), R(1, "Rate of y", "dy/dt", "In x and Y"),
   E(2, "x at t=0", "", "Empty: general solution", "general"), E(3, "y at t=0", "", "Empty: general solution", "general"),
   M(4, "Find values at time", "t", "x and y at that time"))

LK(fint_k, "Integrals, mean values and volumes of revolution.", "For area, mean, RMS or volume.", "Volume when y=x" SQ " from 0 to 2 turns about x.",
   R(0, "What to find", "", "What the question asks for"), R(1, "Function", "y=", "In x. About the y-axis: x in terms of Y"),
   E(2, "From", "", "Lower limit. Empty: with +c", "+c"), E(3, "To", "", "Upper limit. Empty: infinity", "infinity"),
   M(4, "Its value", "", "If it is given: finds a letter"))

LK(fdm_k, "de Moivre: multiple angles and powers of sin and cos.", "For express sin 5\xe6\x47 in powers, or the reverse.", "Express cos 3\xe6\x47 in powers of cos \xe6\x47.",
   R(0, "What to rewrite", "", "sin^3 \xe6\x47 or sin 5\xe6\x47, say"))

LK(fhyp_k, "Solves or proves with sinh, cosh and tanh.", "For hyperbolic equations and identities.", "Solve cosh x = 3.",
   R(0, "Equation", "", "As printed. An identity is proved"))

fv_look_t const *lk_fpure(int t)
{
    if(show_on) return NULL;    /* a Show Me lesson presses the keys of the form as it was (cgos/lessons/forms/) */
    switch(t) {
    case XS_FZ: return &fz_k; case XS_FZEQ: return &fzeq_k; case XS_FPGON: return &fpgon_k; case XS_FLOCI: return &floci_k; case XS_FMAT: return &fmat_k;
    case XS_FPLANES: return &fplanes_k; case XS_FVEC: return &fvec_k; case XS_FCROSS: return &fcross_k; case XS_FPOLAR: return &fpolar_k;
    case XS_FINDDIV: return &finddiv_k; case XS_FINDSUM: return &findsum_k; case XS_FINDMAT: return &findmat_k; case XS_FINDSEQ: return &findseq_k;
    case XS_FINDDER: return &findder_k; case XS_FSUM: return &fsum_k; case XS_FCIS: return &fcis_k; case XS_FMAC: return &fmac_k; case XS_FROOTS: return &froots_k;
    case XS_FDE: return &fde_k; case XS_FSYS: return &fsys_k; case XS_FINT: return &fint_k; case XS_FDM: return &fdm_k; case XS_FHYP: return &fhyp_k;
    }
    return lk_fmore(t);
}
