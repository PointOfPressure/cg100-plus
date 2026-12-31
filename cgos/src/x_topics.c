/* V210FINDIT: A-level Maths and Further Maths as subjects of their own: HOME's icons, their names in a search (subject.c). The topics in the
   order of the specifications (Pure, Statistics, Mechanics), a topic's tools with the pictures Question's list has, and what each is for:
   two grey words, and a sentence in TOOLS > What Is This? In Solve a Question's part (CMakeLists.txt, solve), whose forms these are.

   HOW TO ADD A TOOL
   T(type, "what it does", "two words"): a type of Solve a Question (x_solve.h), shown to whom the type belongs (xs_taken: subject and board).
   R("Label", type, "what it does"): a row of HOME's search by its label (its start, up to "  "), with that type's picture.
   Every type is in one topic: tests/v210findittest.py. What it does: 46 letters at most, in the question's words: TOOLS > What Is This? has it, for a type
   without a look of its own (x_look.h). The two words (15 letters) stand grey at the row's right; they can be left out. */
#include "os.h"
#include "osfont.h"
#include "parts.h"
#include "x_eqx.h"
#include "x_solve.h"
#include "qpics_draw.h"
#include "subject.h"
#include "catalog.h"
#include "notes.h"
#include "database.h"
#include <stdio.h>
#include <string.h>

typedef struct { char const *say, *label; uint8_t type; char const *grey; } tool_t;
typedef struct { char const *name, *say; tool_t const *t; uint8_t n; } topic_t;
#define T(t, s, ...) { .say = s, .type = t __VA_OPT__(, .grey = __VA_ARGS__) }
#define R(l, t, s) { .say = s, .label = l, .type = t }
#define TOPIC(name, what, ...) { name, what, (tool_t const[]){ __VA_ARGS__ }, sizeof((tool_t const[]){ __VA_ARGS__ }) / sizeof(tool_t) }

static topic_t const maths[] = {
    TOPIC("Proof", "Prove, show that, disprove",
        T(XS_PROOF, "Prove it, or find a counter example"),
        T(XS_EPROOF, "Sums of terms, no solutions, contradiction"),
        R("Show That", XS_PROOF, "Every line from one side to the other")),
    TOPIC("Algebra", "Roots, factors, functions, graphs moved",
        R("Simultaneous (Any)", XS_CROSS, "Where a line and a curve meet"),
        R("Polynomial", XS_FACTOR, "Roots of a quadratic, cubic or quartic"),
        T(XS_DISC, "How many roots, or k for equal roots"),
        T(XS_CROSS, "The values of k for which they meet or not"),
        T(XS_FACTOR, "Show a factor, find k, factorise fully"),
        T(XS_PFRAC, "Split a fraction into A/( ) + B/( )"),
        T(XS_FUNC, "Domain, range, inverse, composite fg(x)"),
        T(XS_EFUNC, "Domain, range, inverse, composite fg(x)"),
        T(XS_TRANS, "What f(x+a), f(ax), af(x) do to the graph"),
        T(XS_IMAGE, "Where a point goes when the graph moves"),
        T(XS_FIT, "Find a, b, c from points and conditions")),
    TOPIC("Coordinates", "Lines, circles, parametric curves",
        R("Lines and Points", XS_SHAPE, "Midpoint, length, gradient, line equation"),
        T(XS_CIRCLE, "Centre, radius, equation, tangent"),
        T(XS_PARAM, "dy/dx, tangent, area, Cartesian equation"),
        T(XS_SHAPE, "Parallel, perpendicular, which shape it is")),
    TOPIC("Sequences", "Series, sums, binomial expansion",
        T(XS_BINOM, "(a+bx)^n in rising powers, where valid"),
        T(XS_COEF, "One term, or the unknown in the bracket"),
        R("Arithmetic Series", XS_SEQ, "nth term and sum, with a and d"),
        R("Geometric Series", XS_SEQ, "nth term, sum, sum to infinity, with a and r"),
        T(XS_SEQ, "u(n+1)=pu(n)+q: find p and q, the limit"),
        T(XS_TERMS, "Terms with k in them: find k"),
        T(XS_RECUR, "u(n+1) with k in it: find k, add the terms")),
    TOPIC("Trigonometry", "Triangles, sectors, trig equations",
        T(XS_TRIG, "Every angle in the range, in any unit"),
        T(XS_RFORM, "a sin x + b cos x as one sine or cosine"),
        T(XS_TRIANGLE, "Missing sides, angles and the area"),
        T(XS_SECTOR, "Arc length, area of a sector or segment"),
        T(XS_WAVE, "Tides, wheels, daylight: a sine model")),
    TOPIC("Exponentials, Logs", "Growth, decay, equations with logs",
        T(XS_LOGS, "Solve it with the laws of logs"),
        T(XS_ELOGS, "Write a log with the letters given"),
        T(XS_MODEL, "Growth, decay: constants, values, times"),
        T(XS_P3MODEL, "Put values in, solve for the one missing")),
    TOPIC("Differentiation", "Gradients, tangents, turning points, rates",
        T(XS_STAT, "Turning points, maximum or minimum"),
        T(XS_TANGENT, "The line that touches, or is perpendicular"),
        T(XS_CHORD, "Differentiate from first principles"),
        T(XS_IMPLICIT, "dy/dx when x and y are mixed"),
        T(XS_OPT, "The largest area or volume, the least cost"),
        T(XS_RATES, "dV/dt from dr/dt: the chain rule")),
    TOPIC("Integration", "Areas, methods, differential equations",
        T(XS_AREA, "Area between a curve and a line or the axis"),
        T(XS_SUBST, "Integrate with a letter u for part of it"),
        T(XS_PARTS, "Integrate a product: x sin x, x ln x"),
        T(XS_INTGIVEN, "A new integral from the values given"),
        T(XS_DE, "Separate the variables, find the constant")),
    TOPIC("Numerical Methods", "Roots by iteration, the trapezium rule",
        T(XS_ROOT, "Show a root lies between, then iterate"),
        R("Newton-Raphson", XS_ROOT, "Closer to a root, one step at a time"),
        R("Trapezium Rule", XS_AREA, "Estimate an area from strips"),
        T(XS_PERR, "How far an estimate is from the true value")),
    TOPIC("Vectors", "Position vectors, lengths, shapes",
        T(XS_VECT, "AB, its length, the angle, a unit vector"),
        T(XS_VLINE, "A point that divides a line in a ratio")),
    TOPIC("Data", "Averages, spread, outliers, correlation",
        T(XS_P3DATA, "Averages, spread, outliers, comparing"),
        T(XS_HIST, "Heights and widths of bars, frequencies"),
        T(XS_HCURVE, "A curve over a histogram"),
        T(XS_P3LDS, "What AQA's data on cars says"),
        R("Regression", XS_CORR, "The line of best fit, y = a + bx")),
    TOPIC("Probability", "Venn diagrams, tables, given that",
        T(XS_COND, "P(A and B), P(A or B), P(A given B)"),
        T(XS_P3TABLE, "Probabilities from a two-way table"),
        T(XS_TABLE, "Probabilities from a two-way table"),
        T(XS_P3VENN, "Three sets: fill the diagram, read it"),
        T(XS_VENN, "Fill the diagram, find the missing values"),
        T(XS_P3PICK, "Two or more picked, without replacement"),
        T(XS_BOTH, "Two things, each normal: both happen"),
        T(XS_JOINT, "The chance doesn't change with x"),
        T(XS_PROFIT, "What is expected to be won or lost"),
        T(XS_FDRV, "A table of x and P(X=x): E(X), Var(X)")),
    TOPIC("Distributions", "Binomial and normal",
        T(XS_BDIST, "P(X=x), at most, at least, mean, variance"),
        T(XS_NORMAL, "P(a<X<b), or find x, the mean or the SD"),
        T(XS_NAPPROX, "A binomial worked out with the normal")),
    TOPIC("Hypothesis Tests", "H0, H1, critical region, conclusion",
        T(XS_BTEST, "Has the proportion changed? And why"),
        T(XS_NTEST, "Has the mean changed? And why"),
        T(XS_CORR, "Is there correlation? And why")),
    TOPIC("Motion, Speed", "suvat, graphs, projectiles, calculus",
        T(XS_SUVAT, "s, u, v, a, t: any three give the others", "s, u, v, a, t"),
        T(XS_VTGRAPH, "Distance and acceleration from the graph", "distance, area"),
        T(XS_STAGES, "Speeds up, steady, slows down", "speeds up, slows"),
        T(XS_VARACC, "s, v, a as formulae in t: from one to another", "formula in t"),
        T(XS_VMOVE, "Position, velocity, force with i and j", "r, v, a, F"),
        T(XS_PROJ, "Range, height, time and speed of a throw", "thrown, fired")),
    TOPIC("Forces", "F=ma, friction, pulleys, moments",
        T(XS_FMA, "Add the forces, then F=ma", "add the forces"),
        T(XS_SLOPE, "Weight, reaction, friction, acceleration", "friction"),
        T(XS_CONNECT, "Tension, acceleration of two things joined", "tension"),
        T(XS_STRINGS, "The tension in each string", "two tensions"),
        T(XS_MOMENTS, "A beam on supports: reactions, distances", "beam, supports"),
        T(XS_LADDER, "A ladder on a wall: friction and reactions", "against a wall"),
        T(XS_ASSUME, "What to write for: state an assumption", "what to write")),
};

static topic_t const further[] = {
    TOPIC("Complex Numbers", "a+bi, Argand diagrams, roots",
        T(XS_FZ, "Add, multiply, divide, modulus, argument"),
        T(XS_FZEQ, "Solve z^n = w, or a polynomial"),
        T(XS_FPGON, "The roots as corners of a polygon"),
        T(XS_FLOCI, "Draw a locus, greatest and least |z| and arg"),
        T(XS_FDM, "cos 5x in powers of cos x, and back"),
        T(XS_FCIS, "Sum a series of sines or cosines"),
        T(XS_FWPL, "What w = f(z) does to a line or circle")),
    TOPIC("Matrices", "Inverse, transformations, eigenvalues",
        T(XS_FMAT, "Multiply, determinant, inverse, solve"),
        T(XS_FTRM, "Matrix of a rotation, reflection, stretch"),
        T(XS_FPLANES, "Three equations: one point, a line, or none"),
        T(XS_FDET, "Factorise it by rows and columns"),
        T(XS_FEIG, "Eigenvectors, powers of a matrix"),
        T(XS_FCH, "A matrix fits its own equation")),
    TOPIC("3D Vectors", "Lines, planes, distances, angles",
        T(XS_FVEC, "Where they meet, the angle, the distance"),
        T(XS_FCROSS, "Normal to two vectors, area, volume"),
        T(XS_FDIR, "The angles a vector makes with the axes")),
    TOPIC("Induction", "Prove for every whole number n",
        T(XS_FINDSUM, "Prove the formula for a sum"),
        T(XS_FINDDIV, "Prove it is divisible by a number"),
        T(XS_FINDMAT, "Prove the formula for a power of a matrix"),
        T(XS_FINDSEQ, "Prove the formula for a sequence"),
        T(XS_FINDDER, "Prove the formula for the nth derivative")),
    TOPIC("Algebra, Series", "Roots, sums, Maclaurin, limits",
        T(XS_FROOTS, "Sums and products of roots, new equations"),
        T(XS_FSUM, "Standard sums, the method of differences"),
        T(XS_FMAC, "The series of f(x) in powers of x"),
        T(XS_FTAY, "The series of f(x) in powers of x-a"),
        T(XS_FLIM, "The limit of a fraction that gives 0/0"),
        T(XS_FINEQ, "Solve it with a fraction or a modulus"),
        T(XS_FLBN, "The nth derivative of a product")),
    TOPIC("Curves", "Asymptotes, conics, polar curves",
        T(XS_FRAT, "Asymptotes, turning points, the range"),
        T(XS_FCON, "Ellipse, hyperbola, parabola: draw, move"),
        T(XS_FCNB, "Its equation from focus and directrix"),
        T(XS_FPOLAR, "Draw it, area, tangents, Cartesian form")),
    TOPIC("Calculus", "Improper integrals, volumes, arc length",
        T(XS_FINT, "To infinity, mean value, volume turned"),
        T(XS_FARC, "Length of a curve, area of its surface"),
        T(XS_FRED, "Find and use a formula for I(n)"),
        T(XS_FTAN, "Integrate or solve with t=tan(x/2)"),
        T(XS_FSURF, "Partial derivatives, saddle, tangent plane")),
    TOPIC("Hyperbolic", "sinh, cosh, tanh",
        T(XS_FHYP, "Solve it, with the answers as logs"),
        T(XS_FHFN, "Definitions, graphs, identities, inverses")),
    TOPIC("Diff. Equations", "First and second order, coupled, damping",
        T(XS_FDE, "Integrating factor, or second order"),
        T(XS_FSYS, "Two equations together: x and y in t"),
        T(XS_FOSC, "Light, heavy or critical damping"),
        T(XS_FDSB, "Solve it with the substitution given"),
        T(XS_FDSR, "The solution as a series in x")),
    TOPIC("Numerical Methods", "Simpson, Euler, iteration, errors",
        T(XS_FSIMP, "Estimate an area: Simpson, mid-ordinate"),
        T(XS_FEUL, "Estimate y step by step from dy/dx"),
        T(XS_NITR, "Bisection, false position, secant"),
        T(XS_NSEQ, "How fast it converges, a better value"),
        T(XS_NQUA, "Midpoint, trapezium, Simpson together"),
        T(XS_NDIF, "Forward and central difference"),
        T(XS_NPOL, "Newton's and Lagrange's polynomial"),
        T(XS_NERR, "Absolute and relative error, rounding")),
    TOPIC("Random Variables", "Poisson, uniform, exponential, pdf",
        T(XS_FDRV, "E(X), Var(X), and of aX+b"),
        T(XS_FPOIS, "P(X=x), at most, at least, two together"),
        T(XS_FGEO, "How many tries until the first success"),
        T(XS_FUNIF, "Any value as likely as another"),
        T(XS_FEXPO, "The waiting time until it happens"),
        T(XS_FPDF, "Find k, the mean, the median, F(x)"),
        T(XS_SPGF, "G(t): mean and variance from it"),
        T(XS_FLIN, "Several normal values added or averaged"),
        T(XS_FGROUP, "The chance that some of them do it"),
        T(XS_FSIM, "Random numbers used for a probability")),
    TOPIC("Tests, Estimates", "Chi squared, t test, intervals",
        T(XS_FCHI, "Are two things linked? A table of counts"),
        T(XS_FGOF, "Does the data fit the model?"),
        T(XS_FMEAN, "Has the mean or median changed?"),
        T(XS_FCI, "Between which values the mean lies"),
        T(XS_FPTEST, "Critical region, both errors, power"),
        T(XS_STWO, "Do two groups have the same mean?"),
        T(XS_SVAR, "Has the spread changed? Are two the same?"),
        T(XS_SRANK, "Compare two groups by their ranks"),
        T(XS_FSPEAR, "Do two rankings agree?"),
        T(XS_FREG, "r and the line from the data"),
        T(XS_FRSS, "The line and residuals from Sxx, Sxy, Syy"),
        T(XS_FEST, "Use the line: is the estimate reliable?"),
        T(XS_SESTM, "Is it unbiased? Which one is better?"),
        T(XS_FSAY, "What to write for: explain, comment")),
    TOPIC("Momentum, Energy", "Collisions, impulse, work, power",
        T(XS_MCOL, "Speeds after they hit, e, energy lost", "head on"),
        T(XS_MSUC, "Will they collide again?", "hit again?"),
        T(XS_MWALL, "Speed and direction after a wall or floor", "bounces"),
        T(XS_MOBL, "Two spheres that hit at an angle", "at an angle"),
        T(XS_MIMP, "Force x time = change of momentum", "force, time"),
        T(XS_MWE, "Work done, kinetic and potential energy", "speed, height"),
        T(XS_MPOW, "Power, driving force, greatest speed", "engine, car"),
        T(XS_MBLK, "Two blocks joined, by energy", "by energy"),
        T(XS_MSPR, "Hooke's law, the energy in a spring", "Hooke's law"),
        T(XS_MDIM, "Check or find a formula by M, L, T", "M, L, T")),
    TOPIC("Circles, SHM", "Circular motion, oscillations",
        T(XS_MHC, "Conical pendulum, bends, a turning disc", "bends, cones"),
        T(XS_MVC, "Will it go all the way round? Tension", "on a string"),
        T(XS_MSHM, "Period, amplitude, speed, time", "to and fro")),
    TOPIC("Equilibrium", "Centre of mass, toppling, rods",
        T(XS_MCOMP, "A lamina or solid made of parts", "parts"),
        T(XS_MCOMC, "Of a region under a curve, by integration", "under a curve"),
        T(XS_MTOP, "Which happens first on a slope", "or slides?"),
        T(XS_MPT, "Three forces that balance", "triangle"),
        T(XS_MCPL, "One force and a turning effect instead", "one force"),
        T(XS_MROD, "Friction at the wall and at the ground", "ladder"),
        T(XS_MPEG, "A rod on a peg, or fixed at a hinge", "hinge, peg")),
    TOPIC("More Motion", "Projectiles, vectors, variable force",
        T(XS_MIPL, "Thrown up or down a slope", "on a slope"),
        T(XS_MTRJ, "y in terms of x, what can be reached", "y in terms of x"),
        T(XS_MVEC, "Differentiate and integrate i, j, k", "i, j, k"),
        T(XS_MVF, "Resistance that depends on speed, or x", "resistance"),
        T(XS_MAIR, "Where and when they meet", "where they meet"),
        T(XS_MSAY, "What to write for: explain, improve", "what to write")),
    TOPIC("Discrete, Numbers", "Networks, groups, congruences, counting",
        T(XS_DISCR, "Networks, critical path, games, simplex"),
        T(XS_FGRP, "Cayley tables, subgroups, order"),
        T(XS_FBIN, "Is it associative? Identity, inverses"),
        T(XS_FMOD, "Solve ax = b (mod n)"),
        T(XS_FHCF, "The HCF, and ax + by = HCF"),
        T(XS_FPOW, "The remainder or last digit of a power"),
        T(XS_FDIV, "Tests for 3, 9, 11, missing digits"),
        T(XS_FBASE, "Change a number to another base"),
        T(XS_FCNT, "Arrangements, choices, codes"),
        T(XS_FREC, "The formula for u(n) from u(n+1)")),
};

/* The page on the screen. (static: what the lists' rows are asked with; a page that a search opens over this one has its own, and this is made
   again after it) */
#define TOPICS 20
#define TOOLS 16
static struct { topic_t const *of; int8_t s, topic[TOPICS], n, tool[TOOLS], nt; bool notes; } P;

static bool shown(int s, tool_t const *t)
{
    if(t->label) return catalog_row_there(t->label);
    return t->type < xs_shown() && !xs_hidden(t->type) && xs_taken(t->type) && xs_subject(t->type) == s;
}
static void topics_make(int s)
{
    P.of = s == SJ_FURTHER ? further : maths;
    P.s = (int8_t)s;
    P.n = 0;
    P.notes = notes_there(s);
    int const all = s == SJ_FURTHER ? sizeof further / sizeof *further : sizeof maths / sizeof *maths;
    for(int g = 0; g < all && P.n < TOPICS; g++) {
        bool any = false;
        for(int i = 0; i < P.of[g].n && !any; i++) any = shown(s, &P.of[g].t[i]);
        if(any) P.topic[P.n++] = (int8_t)g;
    }
}
static topic_t const *topic(int row) { return &P.of[P.topic[row]]; }
static topic_t const *lit_topic;
static void tools_make(int row)
{
    lit_topic = topic(row);
    P.nt = 0;
    for(int i = 0; i < lit_topic->n && P.nt < TOOLS; i++) if(shown(P.s, &lit_topic->t[i])) P.tool[P.nt++] = (int8_t)i;
}
static tool_t const *tool(int i) { return &lit_topic->t[P.tool[i]]; }

static char const *topic_name(int i, bool list) { (void)list; return P.notes && !i ? "Notes" : topic(i - P.notes)->name; }
static char const *topic_say(int i) { return P.notes && !i ? "What to know, topic by topic" : topic(i - P.notes)->say; }
static char const *tool_name(int i, bool list)
{
    (void)list;
    tool_t const *t = tool(i);
    if(t->label) return t->label;
    char const *n = xq_solve_name(t->type);
    return !strncmp(n, "Further: ", 9) ? n + 9 : n;
}
static char const *tool_say(int i) { return tool(i)->say; }
static char const *tool_grey(int i) { return tool(i)->grey; }
static bool tool_pic(int i, int x, int y, bool lit) { return qpic_draw(tool(i)->type, x, y, lit); }
char const *xq_type_says(int type)
{
    for(int s = 0; s < 2; s++) {
        topic_t const *of = s ? further : maths;
        for(int g = 0; g < (int)(s ? sizeof further / sizeof *further : sizeof maths / sizeof *maths); g++)
            for(int i = 0; i < of[g].n; i++) if(of[g].t[i].type == type && !of[g].t[i].label) return of[g].t[i].say;
    }
    return NULL;
}
static bool topic_what(int i, void (*behind)(void)) { return xq_what(-1, topic_name(i, false), topic_say(i), behind); }
static bool tool_what(int i, void (*behind)(void)) { return xq_what(tool(i)->label ? -1 : tool(i)->type, tool_name(i, false), tool_say(i), behind); }
static bool find_all(void) { qpic_free(); return find_in_subject(NULL); }

#ifdef M2_HOST
/* (tests/v210findittest.py: every topic and tool, "TOPIC subject|name|type or label|name|what it does|shown") */
void xq_topics_dump(void)
{
    for(int s = SJ_MATHS; s <= SJ_FURTHER; s++) {
        topic_t const *of = s == SJ_FURTHER ? further : maths;
        for(int g = 0; g < (int)(s == SJ_FURTHER ? sizeof further / sizeof *further : sizeof maths / sizeof *maths); g++)
            for(int i = 0; i < of[g].n; i++) {
                tool_t const *t = &of[g].t[i];
                fprintf(stderr, "TOPIC %d|%s|%d|%s|%s|%d|%d\n", s, of[g].name, t->label ? -1 : t->type, t->label ? t->label : xq_solve_name(t->type), t->say, shown(s, t), os_text_width(OSF_MENU, TR(t->say)));
            }
    }
    for(int t = 0; t < XS_N; t++) fprintf(stderr, "TYPE %d|%d|%d|%s\n", t, xs_subject(t), t < xs_shown() && !xs_hidden(t) && xs_taken(t), xq_solve_name(t));
}
#endif

/* true: HOME was pressed. HOME's icon opens it where HOME left it (db_resume, as the sciences) */
bool xq_topics(int s)
{
    LATE(solve);
    static int8_t g, at, was = -1;          /* the rows lit; whose they are */
    static int gt, top;
    static bool deep;
#ifdef M2_HOST
    extern char *getenv(char const *);
    if(getenv("SIM_TOPICDUMP")) xq_topics_dump();
#endif
    bool in = db_resume && was == s && deep;
    if(!db_resume || was != s) g = at = 0, gt = top = 0;
    db_resume = false;
    was = (int8_t)s;
    while(1) {
        topics_make(s);
        int row = g;
        if(row >= P.n + P.notes) row = 0;
        if(!in) {
            menu_find = find_all;
            menu_what = topic_what;
            int const p = menu_list(subjects[s].name, topic_name, P.n + P.notes, &row, &gt);
            was = (int8_t)s;                /* (a page over this one had its own) */
            g = (int8_t)row;
            deep = false;
            if(p < 0) return p == -2;
            if(P.notes && !g) { if(notes_run(s)) return true; continue; }
            at = 0; top = 0;
        }
        in = false;
        int const mine = g;
        while(1) {
            topics_make(s);
            tools_make(mine - P.notes);
            int i = at < P.nt ? at : 0;
            menu_find = find_all;
            menu_say = tool_grey;
            menu_what = tool_what;
            menu_pic = tool_pic;
            int const p = menu_list(lit_topic->name, tool_name, P.nt, &i, &top);
            was = (int8_t)s; g = (int8_t)mine; at = (int8_t)i;
            deep = true;
            qpic_free();
            if(p == -2) return true;
            if(p < 0) break;
            tools_make(mine - P.notes);
            tool_t const *t = tool(i);
            bool const home = t->label ? catalog_open_row(t->label) : (catalog_used(t->type), xq_solve_only(t->type));
            was = (int8_t)s; g = (int8_t)mine; at = (int8_t)i; deep = true;
            if(home) return true;
        }
    }
}
