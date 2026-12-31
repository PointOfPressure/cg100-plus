/* V210FORMLOOK: the rows, the sentences and the drawings of Further Mechanics' question types (x_look.h). How to write one: docs/FORMS.md */
#include "x_look.h"
#include "x_solve.h"
#include <math.h>

#define ANGLE_SAY "30, or as the question has it: tan(" TH ")=3/4"
#define E_SAY "Between 0 and 1. They join: 0. Perfectly elastic: 1"
#define ROW_G(f) { f, FV_MORE, "Gravity", "g", "9.8, unless the question says so", "9.8", .unit = MS2 }

//--- Dimensions ---------------------------------------------------------------------------

static fv_row_t const dim_r[] = {
    { 0, 0, "Formula", "", "As printed, with its =. Empty: the dimensions of letters" },
    { 1, 0, "Letters that are masses", "M", "Commas between: m,M" },
    { 2, 0, "Lengths", "L", "Commas between: r,h,x" },
    { 3, 0, "Periods and times", "T", "Commas between" },
    { 4, 0, "Speeds", "LT\xe5\xcc\xe5\xc1", "Commas between: u,v" },
    { 5, 0, "Accelerations", "LT\xe5\xcc\xe5\xc2", "g is one too" },
    { 6, 0, "Forces", "MLT\xe5\xcc\xe5\xc2", "Weights, tensions and reactions too" },
    { 9, 0, "Energies", "ML" SQ "T\xe5\xcc\xe5\xc2", "Work and moments too" },
    { 15, 0, "Numbers", "", "Letters without dimensions, like k. Not the powers" },
    { 7, FV_MORE, "Densities", "", "The mass in a unit of volume" }, { 8, FV_MORE, "Pressures", "", "Force on a unit of area" }, { 10, FV_MORE, "Powers", "", "Energy in a unit of time" },
    { 11, FV_MORE, "Areas", "", "Commas between" }, { 12, FV_MORE, "Angular speeds", "", "And frequencies" }, { 13, FV_MORE, "Stiffnesses", "", "Of a spring: force for each metre" },
    { 14, FV_MORE, "Mass \xb9 length", "", "Or a letter with dimensions of its own: I=ML" SQ },
};
static fv_look_t const dim_look = {
    "Mass M, length L and time T: what a formula's letters are made of.",
    "Checks that a formula can be right, or finds the powers in one such as T=k m^a L^b g^c.",
    "Show that v" SQ "=u" SQ "+2as is dimensionally consistent.",
    LOOK_ROWS(dim_r), .speaks = true
};

//--- Collisions ---------------------------------------------------------------------------

static void ball(double x, double y, double r, int part) { fp_arc(x, y, r, 0, 360, part); }
/* over a ball: the arrow of row i, the way its value goes (like: when it is empty); its label */
static void speed(double x, double y, int i, int like, double len)
{
    double const v = fp_num(i, like);
    if(!(fp_has(i) && v == 0)) { double const s = v < 0 ? -1 : 1; fp_arrow(x - s * len / 2, y, x + s * len / 2, y, i); }
    fp_row(x, y, FP_N, i);
}
static fv_row_t const col_r[] = {
    { 0, 0, "Mass of A", "mA", "Letters too: m, 2m. Not given: leave both empty", .unit = "kg" },
    { 1, 0, "Mass of B", "mB", "Letters too: m, 2m", .unit = "kg" },
    { 2, 0, "A before", "uA", "At rest: 0. " WAY_KEYS, .way = way_across, .unit = "m/s" },
    { 3, 0, "B before", "uB", "At rest: 0. " WAY_KEYS, .way = way_across, .unit = "m/s" },
    { 6, 0, "Coeff. of restitution", "e", E_SAY },
    { 4, 0, "A after", "vA", "Only if it is given. " WAY_KEYS, .way = way_across, .unit = "m/s" },
    { 5, 0, "B after", "vB", "Only if it is given. " WAY_KEYS, .way = way_across, .unit = "m/s" },
    { 7, 0, "Energy lost", "", "Kinetic energy, if it is given", .unit = "J" },
    { 8, 0, "Impulse on B", "I", "If it is given: how much B's momentum changes", .unit = "N s" },
    ROW_ACC(9),
};
static fv_ans_t const col_a[] = { { "Impulse", "Impulse on B", "I", 8, way_across }, { "Joined: v", "Joined, both move at", "v", FP_NONE, way_across } };
static void col_d(fp_t const *p)
{
    double const w = p->w, h = p->h, r = clamp(w / 13, 10, 11), xa = w * .26, xb = w * .74, y1 = h * .32, y2 = h * .86, L = w * .3;
    ball(xa, y1, r, 0); fp_label(xa, y1, FP_IN, "A", NULL, 0);
    ball(xb, y1, r, 1); fp_label(xb, y1, FP_IN, "B", NULL, 1);
    speed(xa, y1 - r - 7, 2, 1, L); speed(xb, y1 - r - 7, 3, -1, L);
    fp_dash(0, h * .5, w, h * .5, FP_NONE);
    ball(xa, y2, r, 0); fp_label(xa, y2, FP_IN, "A", NULL, 0);
    ball(xb, y2, r, 1); fp_label(xb, y2, FP_IN, "B", NULL, 1);
    speed(xa, y2 - r - 7, 4, 1, L); speed(xb, y2 - r - 7, 5, 1, L);
}
static fv_look_t const col_look = {
    "Two objects that hit each other head on, before and after.",
    "Momentum stays the same, and e gives how fast they part. Finds speeds, masses, e, the impulse and the energy lost.",
    "A, 2 kg at 5 m/s, hits B, 3 kg at rest. e=0.5. Find both speeds after.",
    LOOK(col_r, col_a), .draw = col_d
};

static fv_row_t const obl_r[] = {
    { 2, 0, "Given as", "", "(i, j) parts, or (speed, angle to the line of centres)" },
    { 0, 0, "Mass of A", "mA", "Letters too: m, km", .unit = "kg" },
    { 1, 0, "Mass of B", "mB", "Letters too: m, km", .unit = "kg" },
    { 3, 0, "Velocity of A before", "", "(3,-2) or 3i-2j", .unit = "m/s" },
    { 4, 0, "Velocity of B before", "", "At rest: 0. Along the line the other way: (-3,0)", .unit = "m/s" },
    { 7, 0, "Coeff. of restitution", "e", E_SAY },
    { 5, 0, "Velocity of A after", "", "Only if it is given", .unit = "m/s" },
    { 6, 0, "Velocity of B after", "", "Only if it is given", .unit = "m/s" },
    { 8, FV_MORE, "Energy lost", "", "Kinetic energy, if it is given", .unit = "J" },
    { 9, FV_MORE, "Angle of A after", "", "To the line of centres, if it is given", .unit = DEG },
    { 10, FV_MORE, "Angle of B after", "", "To the line of centres, if it is given", .unit = DEG },
    ROW_ACC(11),
};
static fv_ans_t const obl_a[] = { { "vA", "Velocity of A after", "", 5 }, { "vB", "Velocity of B after", "", 6 }, { "I on A", "Impulse on A", "", FP_NONE }, { "I on B", "Impulse on B", "", FP_NONE }, { "Size of I", "Size of the impulse", "", FP_NONE } };
static void obl_d(fp_t const *p)
{
    double const w = p->w, h = p->h, r = clamp(w * .15, 15, 22), x = w / 2, y = h / 2;
    fp_dash(0, y, w, y, FP_NONE);
    ball(x - r, y, r, 0); fp_label(x - r, y - 1, FP_IN, "A", NULL, 0);
    ball(x + r, y, r, 1); fp_label(x + r, y - 1, FP_IN, "B", NULL, 1);
    fp_arrow(0, h, x - r - r * .75, y + r * .75, 3); fp_label(4, h - 4, FP_SE, "A", NULL, 3);
    fp_arrow(w, h, x + r + r * .75, y + r * .75, 4); fp_label(w - 4, h - 4, FP_SW, "B", NULL, 4);
    fp_arrow(x - r - r * .5, y - r * .9, 8, 0, 5);
    fp_arrow(x + r + r * .5, y - r * .9, w - 8, 0, 6);
    fp_label(w, y, FP_N, "i", NULL, FP_NONE);
}
static fv_look_t const obl_look = {
    "Two smooth spheres that hit each other at an angle.",
    "Only the parts along the line of centres change. The parts across it stay as they were.",
    "A at (4i+3j) m/s hits B at rest. The line of centres is along i and e=0.5.",
    LOOK(obl_r, obl_a), .draw = obl_d
};

enum { WA_WAY, WA_DIR, WA_U, WA_ANG, WA_V, WA_E, WA_M, WA_I, WA_LOST, WA_T, WA_FALL, WA_RISE, WA_KEPT, WA_STOP, WA_G };
static fv_row_t const wall_r[] = {
    { WA_WAY, 0, "The surface is", "", "Which way the wall or the floor lies" },
    { WA_DIR, 0, "Its direction", "", "The vector along the wall: 2i+j or (2,1)", .only = 4 },
    { WA_U, 0, "Velocity before", "u", "A speed, or a vector: 3i-4j or (3,-4)", .unit = "m/s" },
    { WA_ANG, 0, "Angle to the surface", TH, "To the surface. Straight at it: leave empty", "90" DEG, .unit = DEG },
    { WA_E, 0, "Coeff. of restitution", "e", E_SAY },
    { WA_V, 0, "Velocity after", "v", "A speed, or a vector, if it is given", .unit = "m/s" },
    { WA_M, 0, "Mass", "m", "For the impulse and the energy", .unit = "kg" },
    { WA_FALL, 0, "Dropped from a height", "h", "In place of the velocity before", .unit = "m" },
    { WA_RISE, 0, "Rises to a height", "", "After the first bounce, if it is given", .unit = "m" },
    { WA_I, FV_MORE, "Impulse", "I", "If it is given", .unit = "N s" },
    { WA_LOST, FV_MORE, "Energy lost", "", "If it is given", .unit = "J" },
    { WA_T, FV_MORE, "Contact time", "", "How long it touches: for the average force", .unit = "s" },
    { WA_KEPT, FV_MORE, "Energy kept", "", "Kinetic energy after, as a percentage of before", .unit = "%" },
    { WA_STOP, FV_MORE, "Stops bouncing after", "", "The whole time from when it was dropped", .unit = "s" },
    ROW_G(WA_G),
    ROW_ACC(15),
};
static void wall_d(fp_t const *p)
{
    double const w = p->w, h = p->h;
    bool const wall = fp_pick(WA_WAY) == 1, drop = fp_has(WA_FALL) || fp_has(WA_RISE);
    if(wall) {
        double const x = w * .8, y = h / 2;
        fp_ground(x, h, x, 0);
        fp_arrow(6, h - 4, x - 1, y, WA_U); fp_row(x * .45, h * .76, FP_SE, WA_U);
        fp_arrow(x - 1, y, 14, 10, WA_V); fp_row(x * .5, h * .26, FP_NE, WA_V);
        fp_arc(x, y, 20, 212, 270, WA_ANG); fp_row(x - 11, y + 24, FP_S, WA_ANG);
        return;
    }
    double const y = h * .84, x = w * .46;
    fp_ground(0, y, w, y);
    if(drop) {
        ball(w * .24, 8, 7, WA_M);
        fp_arrow(w * .24, 17, w * .24, y - 2, WA_FALL); fp_row(w * .24, y * .55, FP_W, WA_FALL);
        fp_arrow(w * .66, y - 2, w * .66, y * .38, WA_RISE); fp_row(w * .66, y * .6, FP_E, WA_RISE);
        fp_label(w * .24, 8, FP_E, fp_text(WA_M), "m", WA_M);
        return;
    }
    fp_arrow(0, 6, x, y - 1, WA_U); fp_row(x * .5, y * .5, FP_SW, WA_U);
    fp_arrow(x, y - 1, w - 2, y * .34, WA_V); fp_row(x + (w - x) * .55, y * .62, FP_SE, WA_V);
    fp_arc(x, y, 20, 180 - atan2(y - 6, x) / RAD_, 180, WA_ANG); fp_row(x - 23, y - 9, FP_W, WA_ANG);
}
static fv_ans_t const wall_a[] = { { "T1", "Time, bounce 1 to 2", "T" S1, FP_NONE }, { "Tn", "Time, bounce n to n+1", "Tn", FP_NONE } };
static fv_look_t const wall_look = {
    "A ball that bounces off a smooth wall or floor.",
    "The part along the surface stays, the part towards it is turned back and multiplied by e.",
    "A ball hits a floor at 10 m/s, at 40" DEG " to it. e=0.6. Find its velocity after.",
    LOOK(wall_r, wall_a), .draw = wall_d
};

enum { SU_WHAT, SU_MA, SU_MB, SU_UA, SU_UB, SU_E1, SU_EW, SU_D, SU_MC, SU_UC, SU_E2 };
static fv_row_t const suc_r[] = {
    { SU_WHAT, 0, "After A hits B, B hits", "", "A wall, or a third ball C" },
    { SU_MA, 0, "Mass of A", "mA", "Letters too: m, 2m, km", .unit = "kg" },
    { SU_MB, 0, "Mass of B", "mB", "Letters too: m, 2m, km", .unit = "kg" },
    { SU_MC, 0, "Mass of C", "mC", "Letters too: m, 2m, km", .unit = "kg", .only = 2 },
    { SU_UA, 0, "A before", "uA", "Towards B. A letter too: u", .way = way_across, .unit = "m/s" },
    { SU_UB, FV_MUST, "B before", "uB", "At rest: 0. " WAY_KEYS, .way = way_across, .unit = "m/s" },
    { SU_UC, FV_MUST, "C before", "uC", "At rest: 0. " WAY_KEYS, .way = way_across, .unit = "m/s", .only = 2 },
    { SU_E1, 0, "e between A and B", "e", "Empty: finds for which e they meet again" },
    { SU_EW, 0, "e at the wall", "e" S2, "Empty: finds for which e they meet again", .only = 1 },
    { SU_E2, 0, "e between B and C", "e" S2, "The same as between A and B: leave empty", "the same", .only = 2 },
    { SU_D, 0, "Distance to the wall", "d", "From where A hits B: finds where they meet again", "none", .unit = "m", .only = 1 },
    ROW_ACC(11),
};
static fv_ans_t const suc_a[] = {
    { "vA", "A after", "vA", FP_NONE, way_across }, { "vB", "B after", "vB", FP_NONE, way_across }, { "vC", "C after", "vC", FP_NONE, way_across }, { "From the wall", "They meet, from the wall", "", FP_NONE },
};
static void suc_d(fp_t const *p)
{
    double const w = p->w, y = p->h * .5, r = 10, xa = w * .16, xb = w * .5, xc = w * .86;
    ball(xa, y, r, SU_MA); fp_label(xa, y, FP_IN, "A", NULL, SU_MA);
    ball(xb, y, r, SU_MB); fp_label(xb, y, FP_IN, "B", NULL, SU_MB);
    speed(xa, y - r - 8, SU_UA, 1, 28);
    if(!fp_gone(SU_UB)) speed(xb, y - r - 8, SU_UB, 1, 28);
    fp_row((xa + xb) / 2, y, FP_IN, SU_E1);
    if(fp_pick(SU_WHAT)) {
        ball(xc, y, r, SU_MC); fp_label(xc, y, FP_IN, "C", NULL, SU_MC);
        if(!fp_gone(SU_UC)) speed(xc, y - r - 8, SU_UC, 1, 28);
        fp_row((xc + xb) / 2, y, FP_IN, SU_E2);
    }
    else {
        fp_ground(xc, y + 34, xc, y - 34);
        fp_row(xc - 4, y - 24, FP_W, SU_EW);
        fp_measure(xb, y + r + 12, xc, y + r + 12, SU_D); fp_row((xb + xc) / 2, y + r + 12, FP_S, SU_D);
    }
}
static fv_look_t const suc_look = {
    "A hits B, then B hits a wall or a third ball.",
    "Finds every speed, and whether A and B meet again.",
    "A, 2m at speed u, hits B, m at rest. B then hits a wall. Show that they meet again.",
    LOOK(suc_r, suc_a), .draw = suc_d
};

static fv_row_t const imp_r[] = {
    { 0, 0, "Mass", "m", "In kilograms: 400 g is 0.4", .unit = "kg" },
    { 1, 0, "Velocity before", "u", "One way is +, the other -. Or a vector: 3i-2j", .unit = "m/s" },
    { 2, 0, "Velocity after", "v", "Turned back: the other sign. Or a vector", .unit = "m/s" },
    { 3, 0, "Impulse", "I", "Or its size and direction: 15,(1,2,-2)", .unit = "N s" },
    { 4, 0, "Force", "F", "A constant one, or a formula in t: 3t" SQ, .unit = "N" },
    { 5, 0, "Time", "t", "How long the force acts", .unit = "s" },
    ROW_ACC(6),
};
static fv_ans_t const imp_a[] = { { "Size of I", "Size of the impulse", "", FP_NONE } };
static void imp_d(fp_t const *p)
{
    double const w = p->w, y = p->h * .45, r = 11, x0 = w * .14, x1 = w * .78;
    ball(x0, y, r, 0); fp_row(x0, y, FP_IN, 0);
    speed(x0 + 10, y - r - 9, 1, 1, 36);
    ball(x1, y, r, 0);
    speed(x1, y - r - 9, 2, 1, 36);
    fp_arrow(w * .3, y, w * .62, y, 3); fp_row(w * .46, y, FP_N, 3);
}
static fv_look_t const imp_look = {
    "One object that a blow, a bat or a force acts on for a time.",
    "Impulse is the change in momentum, and force multiplied by time.",
    "A 0.4 kg ball at 6 m/s is hit back at 10 m/s. Find the impulse.",
    LOOK(imp_r, imp_a), .draw = imp_d
};

//--- Work, energy, power ------------------------------------------------------------------

enum { PW_P, PW_V, PW_R, PW_M, PW_S, PW_WAY, PW_A, PW_D, PW_G, PW_X, PW_T, PW_V2, PW_W, PW_ANG };
static fv_row_t const pow_r[] = {
    { PW_WAY, 0, "The road goes", "", "Level, or which way on a slope" },
    { PW_S, 0, "Slope angle", TH, "Or as given: sin(" TH ")=1/20", .unit = DEG, .only = 6 },
    { PW_P, 0, "Power", "P", "In watts: 18 kW is 18000", .unit = "W" },
    { PW_V, 0, "Speed", "v", "The greatest speed: the acceleration is 0 then", .unit = "m/s" },
    { PW_R, 0, "Resistance", "R", "A number, or with v: kv or 120+2v", .unit = "N" },
    { PW_M, 0, "Mass", "m", "Not given: leave empty", "none", .unit = "kg" },
    { PW_A, 0, "Acceleration", "a", "At a steady speed or the greatest speed: 0", .way = way_speed, .unit = MS2 },
    { PW_D, 0, "Driving force", "D", "Power \xb9 speed, if it is given", .unit = "N" },
    { PW_X, FV_MORE, "Distance", "s", "For the work done over a stretch of road", .unit = "m" },
    { PW_T, FV_MORE, "Time", "t", "At a constant power: the work is Pt", .unit = "s" },
    { PW_V2, FV_MORE, "End speed", "", "After that time or distance", .unit = "m/s" },
    { PW_W, FV_MORE, "Work against resistance", "", "When the resistance isn't constant", .unit = "J" },
    { PW_ANG, FV_MORE, "Angle of the force", AL, "To the way it moves. Straight ahead: leave empty", "0", .unit = DEG },
    ROW_G(PW_G),
    ROW_ACC(14),
};
/* an object on a slope or level ground that moves up (or down) it: its forces */
static void road_d(fp_t const *p, bool sloped, bool down, double t, int slope, int mass, int fwd, int back, int moves, int speed_)
{
    double const an = sloped ? clamp(t, 12, 34) : 0;
    double x, y, ex, ey;
    double const base = sloped ? p->h : p->h * .68;
    fp_slope_t const k = fp_slope(an, 0, base, p->w);
    if(sloped) { fp_arc(0, base, 28, 0, an, slope); fp_row(31 * cos(an * RAD_ / 2), base - 31 * sin(an * RAD_ / 2), FP_E, slope); }
    fp_block(&k, k.len * .56, 12, mass, &x, &y); fp_row(x, y, FP_IN, mass);
    int const s = down ? 180 : 0;
    fp_push(&k, x, y, s, 13, 46, fwd, &ex, &ey); fp_row(ex, ey, FP_N, fwd);
    if(back >= 0 && !fp_gone(back)) { fp_push(&k, x, y, 180 - s, 13, 42, back, &ex, &ey); fp_row(ex, ey, FP_N, back); }
    double x0, y0, x1, y1;
    fp_on(&k, k.len * .56 - (down ? -18 : 18), 44, &x0, &y0); fp_on(&k, k.len * .56 + (down ? -18 : 18), 44, &x1, &y1);
    fp_arrow(x0, y0, x1, y1, moves); fp_row((x0 + x1) / 2, (y0 + y1) / 2, FP_N, moves);
    fp_push(&k, x, y, -90 - an, sloped ? 16 : 13, 40, speed_, &ex, &ey); fp_label(ex, ey, FP_E, "mg", NULL, speed_);
}
static void pow_d(fp_t const *p) { int const way = fp_has(PW_S) && !fp_pick(PW_WAY) ? 1 : fp_pick(PW_WAY); road_d(p, way > 0, way == 2, fp_num(PW_S, 18), PW_S, PW_M, PW_D, PW_R, PW_V, FP_NONE); }
static fv_look_t const pow_look = {
    "A car, a train or a cyclist whose engine works at a certain power.",
    "Power is driving force multiplied by speed. Finds the greatest speed, the acceleration or the resistance.",
    "A 1200 kg car works at 24 kW. The resistance is 600 N. Find its greatest speed.",
    LOOK_ROWS(pow_r), .pick = PW_WAY, .draw = pow_d
};

enum { WE_M, WE_U, WE_V, WE_S, WE_T, WE_WAY, WE_Q, WE_R, WE_P, WE_PA, WE_W, WE_G };
static fv_row_t const we_r[] = {
    { WE_WAY, 0, "It moves", "", "Level, on a slope, or thrown, dropped, lifted" },
    { WE_T, 0, "Slope angle", TH, ANGLE_SAY, .unit = DEG, .only = 6 },
    { WE_M, 0, "Mass", "m", "Letters too: m", .unit = "kg" },
    { WE_U, FV_MUST, "Start speed", "u", "From rest: 0", .unit = "m/s" },
    { WE_V, 0, "End speed", "v", "Comes to rest: 0", .unit = "m/s" },
    { WE_S, FV_MUST, "Distance", "s", "Along its path. Straight up or down: the height", .unit = "m" },
    { WE_Q, 0, "Coeff. of friction", MU, "Smooth: 0", "smooth" },
    { WE_R, 0, "Resistance", "R", "A constant force against it", "none", .unit = "N" },
    { WE_P, 0, "Pull or push", "P", "A force that helps it along", "none", .unit = "N" },
    { WE_PA, FV_MORE, "Angle of the pull", AL, "To the way it moves. To find it: type " AL, "0", .unit = DEG },
    { WE_W, FV_MORE, "Other work done on it", "", "By an engine, say. Against it: a minus", .unit = "J" },
    ROW_G(WE_G),
    ROW_ACC(12),
};
static fv_ans_t const we_a[] = { { "Pull's angle", "Angle of the pull", AL, WE_PA } };
static void we_d(fp_t const *p)
{
    int const way = fp_has(WE_T) && !fp_pick(WE_WAY) ? 1 : fp_pick(WE_WAY);     /* (the engine: an angle is no level ground) */
    if(way >= 3) {
        double const x = p->w * .4, y = way == 3 ? p->h - 14 : 14, s = way == 3 ? -1 : 1, end = p->h / 2 + s * (p->h / 2 - 14);
        ball(x, y, 9, WE_M); fp_row(x, y, FP_E, WE_M);
        fp_arrow(x, y + s * 11, x, y + s * 40, WE_U); fp_row(x, y + s * 30, FP_E, WE_U);
        fp_dash(x, y + s * 42, x, end, FP_NONE);
        fp_dot(x, end, WE_V); fp_row(x, end, FP_E, WE_V);
        fp_measure(x - 26, y, x - 26, end, WE_S); fp_row(x - 26, p->h / 2, FP_W, WE_S);
        return;
    }
    road_d(p, way > 0, way == 2, fp_num(WE_T, 25), WE_T, WE_M, WE_P, fp_gone(WE_R) ? WE_Q : WE_R, WE_S, FP_NONE);
}
static fv_look_t const we_look = {
    "An object that speeds up or slows down over a distance.",
    "The work done on it is the change in its kinetic and potential energy. No time and no acceleration needed.",
    "A 5 kg box slides 4 m down a rough slope of 30" DEG " from rest. " MU "=0.2. Find its speed.",
    LOOK(we_r, we_a), .pick = WE_WAY, .draw = we_d, .speaks = true
};

enum { BK_A, BK_T, BK_Q, BK_B, BK_U, BK_V, BK_S, BK_WAY, BK_G };
static fv_row_t const blk_r[] = {
    { BK_A, 0, "Mass of A", "mA", "On the ramp or the table", .unit = "kg" },
    { BK_B, 0, "Mass of B", "mB", "Hangs from the pulley", .unit = "kg" },
    { BK_T, 0, "Ramp angle", TH, "A level table: leave empty", "a table", .unit = DEG },
    { BK_Q, 0, "Coeff. of friction", MU, "0 for smooth", "smooth" },
    { BK_U, FV_MUST, "Start speed", "u", "From rest: 0", .unit = "m/s" },
    { BK_V, 0, "End speed", "v", "Of both: the string joins them", .unit = "m/s" },
    { BK_S, 0, "Distance", "s", "How far each one moves", .unit = "m" },
    { BK_WAY, 0, "A moves", "", "B then moves the other way" },
    ROW_G(BK_G),
    ROW_ACC(9),
};
static void blk_d(fp_t const *p)
{
    bool const table = !fp_has(BK_T);
    double const an = table ? 0 : clamp(fp_num(BK_T, 30), 12, 40), w = p->w - 24, b = 10, r = 8, base = table ? p->h * .42 : p->h;
    double px, py, x, y, cx, cy, sx, sy, ex, ey;
    fp_slope_t const k = { 0, base, cos(an * RAD_), sin(an * RAD_), w / cos(an * RAD_), 1 };
    fp_on(&k, k.len, 0, &px, &py);
    fp_line(0, base, px, py, FP_NONE);
    fp_line(px, py, px, p->h, FP_NONE);
    if(!table) { fp_line(0, base, px, base, FP_NONE); fp_arc(0, base, 28, 0, an, BK_T); fp_row(31 * cos(an * RAD_ / 2), base - 31 * sin(an * RAD_ / 2), FP_E, BK_T); }
    double const s = k.len * (table ? .34 : .5);
    fp_block(&k, s, b, BK_A, &x, &y); fp_row(x, y, FP_IN, BK_A);
    fp_on(&k, k.len + 3, b - r, &cx, &cy);
    ball(cx, cy, r, FP_NONE);
    fp_on(&k, s + b, b, &sx, &sy);
    fp_line(sx, sy, cx - r * k.s, cy - r * k.c, FP_NONE);
    double const hy = table ? p->h - b - 2 : cy + (p->h - cy) * .62;
    fp_line(cx + r, cy, cx + r, hy - b, FP_NONE);
    box(cx + r, hy, b, BK_B); fp_row(cx + r, hy, FP_IN, BK_B);
    bool const down = fp_pick(BK_WAY) == 1;
    if(!fp_gone(BK_Q)) { fp_push(&k, x, y, down ? 0 : 180, b + 1, b + 26, BK_Q, &ex, &ey); fp_label(ex, ey, FP_NW, "F", NULL, BK_Q); }
    double x0, y0, x1, y1, d = down ? -16 : 16;
    fp_on(&k, s - d, 2 * b + 18, &x0, &y0); fp_on(&k, s + d, 2 * b + 18, &x1, &y1);
    fp_arrow(x0, y0, x1, y1, BK_S); fp_row((x0 + x1) / 2, (y0 + y1) / 2, FP_NW, BK_S);
}
static fv_ans_t const blk_a[] = { { "d", "Distance", "s", BK_S } };
static fv_look_t const blk_look = {
    "A block on a ramp or a table, joined over a pulley to one that hangs.",
    "By energy: what B loses in height goes into speed, A's height and the work against friction.",
    "A, 3 kg on a rough table, is joined to B, 2 kg, that hangs. Find their speed after 1 m.",
    LOOK(blk_r, blk_a), .draw = blk_d
};

//--- Circles ------------------------------------------------------------------------------

enum { HC_HOW, HC_M, HC_L, HC_T, HC_W, HC_V, HC_R, HC_F, HC_T2, HC_F2, HC_G, HC_D, HC_M2 };
static fv_row_t const hc_r[] = {
    { HC_HOW, 0, "Held by", "", "What keeps it on its circle" },
    { HC_M, 0, "Mass", "m", "Not given: leave empty", "m", .unit = "kg" },
    { HC_L, 0, "String length|Radius of the bowl|Length|Slant length|String length|Lengths of the parts", "L", "From the fixed point|From its centre to its side|Not needed for a track|From the top of the cone|From the centre|The two parts: 5,3", .unit = "m" },
    { HC_T, 0, "Angle to the vertical", TH, ANGLE_SAY, .unit = DEG },
    { HC_R, 0, "Radius of the circle", "r", "The circle it moves on", .unit = "m" },
    { HC_V, 0, "Speed", "v", "In m/s, along the circle", .unit = "m/s" },
    { HC_W, 0, "Angular speed", OM, "In rad/s: turns a second multiplied by 2\xe6\x4f", .unit = "rad/s" },
    { HC_F, 0, "Tension|Force of the bowl|Force of the track|Tension|Tension|Tension", "T|R|R|T|T|T", "If it is given", .unit = "N" },
    { HC_D, FV_MORE, "Depth below the top", "h", "How far the circle is below the fixed point", .unit = "m" },
    { HC_T2, FV_MORE, "Second string's angle", TH S2, "To the vertical. A level one: 90", .unit = DEG },
    { HC_F2, FV_MORE, "Second string's tension", "T" S2, "If it is given", .unit = "N" },
    { HC_M2, FV_MORE, "Hanging mass", "M", "The string goes through a hole to it: it hangs at rest", .unit = "kg" },
    ROW_G(HC_G),
    ROW_ACC(13),
};
static void ring(double x, double y, double a, double b, int part)      /* a circle seen from the side */
{
    double px = x + a, py = y;
    for(int i = 1; i <= 16; i++) { double const t = i * 22.5 * RAD_, qx = x + a * cos(t), qy = y + b * sin(t); fp_line(px, py, qx, qy, part); px = qx; py = qy; }
}
static void hc_d(fp_t const *p)
{
    int const how = fp_pick(HC_HOW);
    double const w = p->w, h = p->h, t = clamp(fp_num(HC_T, 35), 20, 65);
    if(how == 4) {                      /* from above */
        double const r = fmin(w, h) * .38, x = w / 2, y = h / 2;
        ball(x, y, r, HC_R); fp_dot(x, y, FP_NONE);
        fp_line(x, y, x + r, y, HC_F); fp_row(x + r / 2, y, FP_N, HC_F);
        ball(x + r, y, 5, HC_M); fp_row(x + r, y, FP_E, HC_M);
        fp_arrow(x + r, y - 7, x + r, y - 34, HC_V); fp_row(x + r, y - 34, FP_NE, HC_V);
        return;
    }
    if(how == 1) {                      /* in a bowl */
        double const r = fmin(w / 2, h * .8), x = w / 2, y = 4, a = clamp(t, 25, 60) * RAD_, bx = x + (r - 7) * sin(a), by = y + (r - 7) * cos(a);
        fp_arc(x, y, r, 180, 360, HC_L); fp_dot(x, y, FP_NONE);
        fp_dash(x, y, x, y + r, FP_NONE);
        fp_dash(x, y, bx, by, HC_F); fp_arrow(bx, by, bx - 36 * sin(a), by - 36 * cos(a), HC_F); fp_row(bx - 30 * sin(a), by - 30 * cos(a), FP_NE, HC_F);
        ball(bx, by, 6, HC_M); ring(x, by, bx - x, 7, HC_R);
        fp_arc(x, y, 20, 270, 270 + a / RAD_, HC_T); fp_row(x + 26 * sin(a / 2), y + 26 * cos(a / 2), FP_S, HC_T);
        fp_row((x + bx) / 2, by, FP_S, HC_R);
        return;
    }
    if(how == 2) {                      /* a banked road, seen along it */
        double x, y, ex, ey;
        fp_slope_t const k = fp_slope(clamp(t, 15, 35), 0, h, w);
        fp_arc(0, h, 28, 0, clamp(t, 15, 35), HC_T); fp_row(31, h - 8, FP_E, HC_T);
        fp_block(&k, k.len * .56, 11, HC_M, &x, &y); fp_row(x, y, FP_IN, HC_M);
        fp_push(&k, x, y, 90, 11, 46, HC_F, &ex, &ey); fp_row(ex, ey, FP_E, HC_F);
        fp_arrow(x, y + 14, x, y + 40, FP_NONE); fp_label(x, y + 40, FP_E, "mg", NULL, FP_NONE);
        fp_arrow(x - 16, y - 2, x - 52, y - 2, HC_R); fp_label(x - 52, y - 2, FP_N, "to the centre", "", HC_R);
        return;
    }
    /* a string from a point above (how 3: along a cone's side; 5: a ring, its second part to a point below) */
    double const x = w * .4, y = 2, L = fmin((w - x - 8) / sin(t * RAD_), (h - 34) / cos(t * RAD_)), bx = x + L * sin(t * RAD_), by = y + L * cos(t * RAD_);
    fp_dot(x, y, FP_NONE);
    fp_dash(x, y, x, by, HC_D);
    fp_line(x, y, bx, by, HC_F); fp_row((x + bx) / 2, (y + by) / 2, FP_NE, HC_F);
    if(how == 3) fp_line(x, y, 2 * x - bx, by, FP_NONE);
    fp_arc(x, y, 24, 270, 270 + t, HC_T); fp_row(x + 31 * sin(t * RAD_ / 2), y + 31 * cos(t * RAD_ / 2), FP_IN, HC_T);
    ring(x, by, bx - x, 8, HC_R); fp_line(x, by, bx - 6, by, HC_R); fp_row((x + bx) / 2, by + 8, FP_S, HC_R);
    if(how == 5 || fp_has(HC_T2)) { fp_line(bx, by, x, h, HC_F2); fp_dot(x, h, FP_NONE); }
    ball(bx, by, 6, HC_M); fp_row(bx, by, FP_E, HC_M);
    fp_lit(true);
    fp_line(x, y, bx, by, HC_L); fp_row((x + bx) / 2, (y + by) / 2, FP_SW, HC_L);
    fp_lit(false);
}
static fv_ans_t const hc_a[] = { { "KE", "Kinetic energy", "", FP_NONE }, { "Contact force", "Contact force", "R", HC_F } };
static fv_look_t const hc_look = {
    "Something that goes round in a level circle at a constant speed.",
    "On a string (a conical pendulum), in a bowl, on a banked track, on a cone or on a table.",
    "A 2 kg ball on a 1.5 m string moves in a circle, the string 40" DEG " from the vertical. Find its speed.",
    LOOK(hc_r, hc_a), .draw = hc_d
};

enum { VC_HOW, VC_M, VC_R, VC_FROM, VC_VAL, VC_U, VC_AT, VC_F, VC_DIFF, VC_G, VC_LINE, VC_O, VC_MORE };
static fv_row_t const vc_r[] = {
    { VC_HOW, 0, "It moves on", "", "A string can go slack, a rod can push" },
    { VC_M, 0, "Mass", "m", "Not given: leave empty", "m", .unit = "kg" },
    { VC_R, 0, "Radius", "r", "Or the length of the string or the rod", "r", .unit = "m" },
    { VC_FROM, 0, "It starts", "", "Where it is when it has its start speed" },
    { VC_VAL, 0, "|Its angle there|Its angle there|Its angle there||Its height there|", "", "|30, or cos(" TH ")=2/3. From the downward vertical|30, or sin(" TH ")=2/3. From the horizontal|30, or sin(" TH ")=2/3. From the horizontal||Above the lowest point|", .unit = "|" DEG "|" DEG "|" DEG "||m|", .only = 46 },
    { VC_U, 0, "Start speed", "u", "From rest: 0. Not given: leave empty", "u", .unit = "m/s" },
    { VC_AT, 0, "At the angle", TH, "Where it is asked about. In terms of " TH ": leave empty", TH, .unit = DEG },
    { VC_LINE, 0, "Measured from", "", "The line that angle is from" },
    { VC_F, 0, "Force there", "T", "The tension or the contact force. About to leave: 0", .unit = "N" },
    { VC_DIFF, FV_MORE, "Difference of the forces", "", "How much more it is there than at the start", .unit = "N" },
    { VC_O, FV_MORE, "Centre above the floor", "", "The string breaks: finds where it lands", .unit = "m" },
    { VC_MORE, FV_MORE, "Also find", "", "The vertical acceleration too" },
    ROW_G(VC_G),
    ROW_ACC(13),
};
static fv_ans_t const vc_a[] = {
    { "v", "Speed there", "v", FP_NONE }, { "R", "Force there", "T", VC_F }, { "Greatest a", "Greatest acceleration", "a", FP_NONE },
    { "R (or T)", "Force there", "T", VC_F }, { "v" SQ, "Speed there, squared", "v" SQ, FP_NONE }, { "to the horizontal", "To the horizontal", "", FP_NONE }, { "at height", "At the height", "", FP_NONE },
    { "Down: a", "Acceleration downwards", "a", FP_NONE },
};
static void vc_d(fp_t const *p)
{
    int const how = fp_pick(VC_HOW), from = fp_pick(VC_LINE);
    double const r = fmin(p->w, p->h - 6) * .4, x = p->w / 2, y = p->h / 2;
    double a = fp_num(VC_AT, how == 2 ? 35 : 55);       /* from the downward vertical */
    if(from == 1) a = 90 - a;
    if(from == 2) a = 90 + a;
    if(from == 3 || (how == 2 && !fp_has(VC_AT))) a = 180 - a;
    double const bx = x + r * sin(a * RAD_), by = y + r * cos(a * RAD_);
    ball(x, y, r, VC_R); fp_dot(x, y, FP_NONE);
    bool const up = from == 3 || how == 2;
    fp_dash(x, y, x, up ? y - r : y + r, FP_NONE);
    fp_line(x, y, bx, by, how == 2 ? VC_R : VC_F);
    ball(bx, by, 5, VC_M);
    fp_row(bx, by, how == 2 ? FP_NE : FP_E, VC_M);
    fp_row((x + bx) / 2, (y + by) / 2, FP_NE, how == 2 ? VC_R : VC_F);
    if(!from || up) {
        double const s = up ? 180 - a : a, t0 = up ? 90 - s : 270, t1 = up ? 90 : 270 + s;
        if(s > 8 && s <= 180) { fp_arc(x, y, 14, t0, t1, VC_AT); fp_row(x + 21 * sin(s * RAD_ / 2), y + (up ? -21 : 21) * cos(s * RAD_ / 2), FP_IN, VC_AT); }
    }
    if(fp_pick(VC_FROM) == 0 && how != 2) { fp_dot(x, y + r, VC_U); fp_arrow(x, y + r + 4, x + 32, y + r + 4, VC_U); fp_row(x + 32, y + r + 4, FP_E, VC_U); }
}
static fv_look_t const vc_look = {
    "Something that goes round in a circle that stands upright.",
    "On a string, a rod, a wire, or inside or on top of a sphere. Energy gives the speed, F=ma towards the centre the force.",
    "A ball on a 0.8 m string is hit at 7 m/s at the lowest point. Does it go right round?",
    LOOK(vc_r, vc_a), .pick = VC_FROM, .draw = vc_d, .speaks = true
};

//--- Centre of mass, toppling -------------------------------------------------------------

#define PART(n, size, at, i, s) { i, 0, n, "", "What it is. Solids lie along the x-axis" }, \
    { i + 1, 0, size, "", s }, { i + 2, 0, at, "", "Its centre or its flat end, (x,y). At (0,0): leave empty", "(0,0)" }
#define SIZE_SAY "A mass; a radius; radius,height; or its corners"
static fv_row_t const comp_r[] = {
    PART("Part 1", "Size of part 1", "Position of part 1", 0, SIZE_SAY), PART("Part 2", "Size of part 2", "Position of part 2", 3, SIZE_SAY),
    PART("Part 3", "Size of part 3", "Position of part 3", 6, "No more parts: leave empty"),
    { 12, 0, "Densities", "", "One for each part: 1,2. A part cut away: -1", "all the same" },
    { 13, 0, "Hung from", "", "The point (x,y) it hangs from: finds the angle", "none" },
    { 14, 0, "Centre of mass", "G", "If it is given: finds a letter in the sizes", "finds it" },
    { 9, FV_MORE, "Part 4", "", "What it is. Solids lie along the x-axis" }, { 10, FV_MORE, "Size of part 4", "", "No more parts: leave empty" }, { 11, FV_MORE, "Position of part 4", "", "Its centre or its flat end, (x,y)" },
    ROW_ACC(15),
};
static fv_ans_t const comp_a[] = {
    { "\xc2", "Centre of mass", "\xc2", FP_NONE }, { "\xc3", "Centre of mass", "\xc3", FP_NONE }, { "x-direction with vertical", "x-direction to the vertical", "", FP_NONE }, { "y-direction with vertical", "y-direction to the vertical", "", FP_NONE },
};
static fv_look_t const comp_look = {
    "The centre of mass of something made of simple parts.",
    "Masses at points, rods, plates cut from a sheet, or solids such as a cone on a hemisphere. Also when a part is cut away.",
    "A 6 by 4 rectangle has a circle of radius 1 cut out at (4,2). Where is its centre of mass?",
    LOOK(comp_r, comp_a)
};
static fv_row_t const comc_r[] = {
    { 0, 0, "Shape", "", "A flat plate, a solid of revolution, or a rod" },
    { 1, 0, "Curve", "y", "Its formula in x: 4-x" SQ ". About the y-axis: x, in terms of y" },
    { 2, 0, "From", "x" S1, "Empty: from 0", "0" },
    { 3, 0, "To", "x" S2, "Empty: to where it meets the axis. Letters too", "the axis" },
    { 4, 0, "Lower curve", "y" S2, "Between two curves: the lower one", "x-axis" },
    { 10, 0, "Density", "", "Only when it isn't uniform, as printed: k(1+x)", "uniform" },
    { 9, 0, "Hung from", "", "The point (x,y) it hangs from: finds the angle", "none" },
    { 5, FV_MORE, "Then the curve", "", "A second curve or line, from where the first one ends" }, { 6, FV_MORE, "Up to", "", "Where the second one ends" },
    { 7, FV_MORE, "Cut off", "", "A part taken away, by its corners: (0,0),(2,0),(2,4)" }, { 8, FV_MORE, "Can it be at", "", "A height the question asks about" },
    ROW_ACC(11),
};
static fv_look_t const comc_look = {
    "The centre of mass of a plate or a solid with a curved edge.",
    "Integrates: under a curve, between two curves, or turned about an axis. A rod whose density changes too.",
    "The region under y=4-x" SQ " from 0 to 2 is a uniform plate. Find its centre of mass.",
    LOOK(comc_r, comp_a)
};

static fv_row_t const top_r[] = {
    { 0, 0, "Width of the base", "w", "Along the slope. A round base: its diameter", .unit = "m" },
    { 1, 0, "Height", "h", "Not needed when the height of G is given", .unit = "m" },
    { 2, 0, "Coeff. of friction", MU, "Decides whether it slides first" },
    { 5, 0, "Slope angle", TH, ANGLE_SAY, .unit = DEG },
    { 3, 0, "G above the base", "", "G is the centre of mass. Half-way up: leave empty", "half-way", .unit = "m" },
    { 4, 0, "G to the lower edge", "", "Along the base. In the middle: leave empty", "half-way", .unit = "m" },
    ROW_ACC(6),
};
static fv_ans_t const top_a[] = { { "Topples at " AL, "It topples at", AL, 5 }, { "Slides at " AL, "It slides at", AL, FP_NONE } };
static void top_d(fp_t const *p)
{
    double const an = clamp(fp_num(5, 22), 12, 32), bw = clamp(fp_num(0, 2), .01, 1e6), bh = clamp(fp_num(1, 4), .01, 1e6);
    fp_slope_t const k = fp_slope(an, 0, p->h, p->w);
    double const m = 24 / fmax(bw, bh) * 1.7, a = clamp(bw * m / 2, 8, 24), b = clamp(bh * m, 14, 52), s = k.len * .55;
    double q[4][2], gx, gy;
    for(int i = 0; i < 4; i++) fp_on(&k, s + (i == 1 || i == 2 ? a : -a), i >= 2 ? b : 0, &q[i][0], &q[i][1]);
    for(int i = 0; i < 4; i++) fp_line(q[i][0], q[i][1], q[(i + 1) & 3][0], q[(i + 1) & 3][1], i == 0 ? 0 : 1);
    fp_row((q[1][0] + q[2][0]) / 2, (q[1][1] + q[2][1]) / 2, FP_E, 1);
    fp_row((q[2][0] + q[3][0]) / 2, (q[2][1] + q[3][1]) / 2, FP_N, 0);
    fp_on(&k, s, b / 2, &gx, &gy);
    fp_dot(gx, gy, 3); fp_label(gx, gy, FP_NW, "G", NULL, 3);
    fp_arrow(gx, gy, gx, gy + 38, 4);
    fp_arc(0, p->h, 28, 0, an, 5); fp_row(31 * cos(an * RAD_ / 2), p->h - 31 * sin(an * RAD_ / 2), FP_E, 5);
}
static fv_look_t const top_look = {
    "A block, a cylinder or a cone on a slope that gets steeper.",
    "It topples when its centre of mass passes the lower edge, and slides when tan " TH " is more than " MU ".",
    "A cube of side 2 m on a rough slope, " MU "=0.6. Does it slide or topple first?",
    LOOK(top_r, top_a), .draw = top_d
};

//--- Forces that balance ------------------------------------------------------------------

#define PFORCE(n, s, i, f, e) { i, f, "Force " n, "F" s, e, "none", .unit = "N" }, { i + 1, f, "Direction " n, TH s, "From the right, anticlockwise: up 90, down 270", .unit = DEG }
static fv_row_t const pt_r[] = {
    PFORCE("1", S1, 0, 0, "In equilibrium: what to find stays empty. A weight: mg"), PFORCE("2", S2, 2, 0, "In equilibrium: what to find stays empty"), PFORCE("3", S3, 4, 0, "In equilibrium: what to find stays empty"),
    PFORCE("4", S4, 6, FV_MORE, "None: leave empty"), ROW_ACC(8),
};
static fv_ans_t const pt_a[] = {
    { "F1", "Force 1", "F" S1, 0 }, { "F2", "Force 2", "F" S2, 2 }, { "F3", "Force 3", "F" S3, 4 }, { "F4", "Force 4", "F" S4, 6 },
    { "F1's direction", "Direction 1", TH S1, 1 }, { "F2's direction", "Direction 2", TH S2, 3 }, { "F3's direction", "Direction 3", TH S3, 5 }, { "F4's direction", "Direction 4", TH S4, 7 },
    { "to the horizontal", "To the horizontal", "", FP_NONE }, { "m", "Mass", "m", FP_NONE },
};
static void pt_d(fp_t const *p)
{
    static char const *const name[4] = { "F" S1, "F" S2, "F" S3, "F" S4 };
    static double const like[4] = { 20, 145, 270, 60 };
    double v[4][2];
    int part[4], n = 0;
    char const *nm[4];
    double big = 0;
    for(int i = 0; i < 4; i++) { double const f = fp_num(2 * i, 0); if(f > big) big = f; }
    for(int i = 0; i < 4; i++) {
        bool const any = fp_has(2 * i) || fp_has(2 * i + 1);
        if(!any && (i == 3 || p->answer)) continue;
        double f = fp_num(2 * i, big > 0 ? big * .7 : 1);
        if(big > 0 && f < big * .35) f = big * .35;             /* (a short one is still an arrow) */
        double const a = fp_num(2 * i + 1, like[i]) * RAD_;
        v[n][0] = f * cos(a); v[n][1] = f * sin(a);
        part[n] = 2 * i; nm[n++] = name[i];
    }
    if(n) xl_arrows(p, v, n, part, nm);
}
static fv_look_t const pt_look = {
    "Three or four forces that all act at one point.",
    "In equilibrium they add up to nothing: finds a force or a direction. All of them given: finds the resultant.",
    "Forces of 5 N at 0" DEG ", 7 N at 120" DEG " and F are in equilibrium. Find F.",
    LOOK(pt_r, pt_a), .draw = pt_d
};

static fv_row_t const cpl_r[] = {
    { 0, 0, "Shape", "", "Its corners A, B, C, D go round it in order" },
    { 1, 0, "Side AB|Diagonal AC|Side AB", "", "In metres", .unit = "m", .only = 6 },
    { 2, 0, "Side BC|Diagonal BD|Side BC", "", "In metres", .unit = "m", .only = 6 },
    { 3, 0, "Point A", "", "As (x,y), in metres", "(0,0)", .only = 1 }, { 4, 0, "Point B", "", "As (x,y), in metres", .only = 1 }, { 5, 0, "Point C", "", "As (x,y), in metres", .only = 1 }, { 6, 0, "Point D", "", "As (x,y), in metres", .only = 1 },
    { 7, 0, "Forces along the sides", "", "2AB,4BC: 2 N from A to B and 4 N from B to C", "none" },
    { 8, 0, "Force at A", "", "3i-2j or (3,-2)", "none", .unit = "N" }, { 9, 0, "Force at B", "", "3i-2j or (3,-2)", "none", .unit = "N" },
    { 10, 0, "Force at C", "", "3i-2j or (3,-2)", "none", .unit = "N" }, { 11, 0, "Force at D", "", "3i-2j or (3,-2)", "none", .unit = "N" },
    { 12, FV_MORE, "One more force acts", "F", "The one that keeps it in equilibrium: where" },
    ROW_ACC(13),
};
static fv_ans_t const cpl_a[] = { { "G", "Couple", "G", FP_NONE }, { "Its size", "Size of the total", "", FP_NONE } };
static void cpl_d(fp_t const *p)
{
    static char const *const name[4] = { "A", "B", "C", "D" };
    double const w = p->w, h = p->h, x = w / 2, y = h / 2;
    int const s = fp_pick(0);
    double a = fp_num(1, s == 1 ? 6 : 5), b = fp_num(2, 4);
    if(!(a > 0)) a = 5;
    if(!(b > 0)) b = 4;
    double const k = fmin(w * .8 / a, h * .8 / b);
    a *= k / 2; b *= k / 2;
    double const q[4][2] = { { x - a, s == 1 ? y : y + b }, { s == 1 ? x : x + a, y + b }, { x + a, s == 1 ? y : y - b }, { s == 1 ? x : x - a, y - b } };
    static uint8_t const side[2][4] = { { FP_SW, FP_SE, FP_NE, FP_NW }, { FP_W, FP_S, FP_E, FP_N } };
    for(int i = 0; i < 4; i++) {
        double const *u = q[i], *v = q[(i + 1) & 3];
        fp_line(u[0], u[1], v[0], v[1], FP_NONE);
        fp_label(u[0], u[1], side[s == 1][i], name[i], NULL, 8 + i);
        fp_dot(u[0], u[1], 8 + i);
        fp_lit(true); fp_arrow(u[0], u[1], (u[0] + 2 * v[0]) / 3, (u[1] + 2 * v[1]) / 3, 7); fp_lit(false);
    }
}
static fv_look_t const cpl_look = {
    "Forces at the corners or along the sides of a flat shape.",
    "Finds whether they come to a single force or a couple, and what it is. Or the force that balances them.",
    "Forces of 3 N act along AB and CD of a square of side 2 m. Find the couple.",
    LOOK(cpl_r, cpl_a), .draw = cpl_d
};

enum { RD_T, RD_L, RD_S, RD_W, RD_G, RD_Q1, RD_Q2, RD_LO, RD_LX, RD_P, RD_PAT, RD_PIS, RD_GO };
static fv_row_t const rod_r[] = {
    { RD_L, 0, "Length, floor to wall", "L", "From the foot A to the wall. Letters too: 2a", .unit = "m" },
    { RD_T, 0, "Angle with the floor", TH, "30 or tan(" TH ")=3/4. Given with the wall, 25: type 90-25", .unit = DEG },
    { RD_W, 0, "Weight", "W", "In newtons: a mass of 20 kg is 20g", "W", .unit = "N" },
    { RD_Q1, 0, "Friction at the floor", MU, "The coefficient. To find it: leave empty" },
    { RD_Q2, 0, "Friction at the wall", MU S2, "A smooth wall: leave empty", "smooth" },
    { RD_LO, 0, "Load on it", "P", "A person standing on it, in newtons", "none", .unit = "N" },
    { RD_LX, 0, "Load, from its foot", "x", "How far along it from A", .unit = "m" },
    { RD_G, 0, "Centre, from its foot", "", "Only if it isn't uniform", "half-way", .unit = "m" },
    { RD_GO, 0, "It is about to", "", "If the question says so" },
    { RD_P, FV_MORE, "Push or pull", "F", "Another force on it. To find it: type P", .unit = "N" }, { RD_PAT, FV_MORE, "It acts", "", "Where that force acts" }, { RD_PIS, FV_MORE, "Its direction", "", "Which way it pushes" },
    { RD_S, FV_MORE, "Second side", "", "For a triangular prism: its other side at the floor", "a rod", .unit = "m" },
    ROW_ACC(13),
};
static fv_ans_t const rod_a[] = {
    { "Least " MU, "Least coeff. of friction", MU, RD_Q1 }, { "R", "Reaction of the floor", "R", FP_NONE }, { "S", "Reaction of the wall", "S", FP_NONE }, { "F", "Friction at the floor", "F", FP_NONE },
    { "Contact force at A", "Whole force at its foot", "", FP_NONE }, { "Greatest F", "Greatest friction", "F", FP_NONE },
};
/* a rod from the floor at A to a smooth or rough wall */
static void lean_d(fp_t const *p, double t, int ang, int len, int weight, int load, int along, int mu)
{
    double const an = clamp(t, 30, 58) * RAD_, h = p->h - 6, w = p->w - 10, y0 = h, L = fmin((w - 26) / cos(an), (h - 14) / sin(an)), x0 = w - L * cos(an), y1 = y0 - L * sin(an);
    fp_ground(x0 - 24, y0, w, y0);
    fp_ground(w, y0, w, y1 - 12);
    fp_line(x0, y0, w, y1, len); fp_line(x0, y0 - 1, w, y1 - 1, len);
    double const mx = (x0 + w) / 2, my = (y0 + y1) / 2;
    fp_arrow(mx, my, mx, my + 26, weight); fp_row(mx, my + 26, FP_E, weight);
    fp_arc(x0, y0, 22, 0, an / RAD_, ang); fp_row(x0 + 30 * cos(an / 2), y0 - 30 * sin(an / 2), FP_IN, ang);
    fp_arrow(x0, y0 - 2, x0, y0 - 38, FP_NONE); fp_label(x0, y0 - 38, FP_N, "R", NULL, FP_NONE);
    fp_arrow(w, y1, w - 34, y1, FP_NONE); fp_label(w - 34, y1, FP_NW, "S", NULL, FP_NONE);
    fp_label(x0, y0, FP_SW, "A", NULL, FP_NONE);
    if(mu >= 0) { fp_lit(true); fp_arrow(x0 - 22, y0 - 4, x0 - 2, y0 - 4, mu); fp_lit(false); }
    if(load >= 0 && fp_has(load)) {
        double const q = clamp(fp_num(along, .75 * fp_num(len, 1)) / fmax(fp_num(len, 1), 1e-9), .08, .95), lx = x0 + (w - x0) * q, ly = y0 + (y1 - y0) * q;
        fp_arrow(lx, ly, lx, ly + 26, load); fp_row(lx, ly + 26, FP_E, load);
    }
}
static void rod_d(fp_t const *p) { lean_d(p, fp_num(RD_T, 58), RD_T, RD_L, RD_W, RD_LO, RD_LX, RD_Q1); }
static fv_look_t const rod_look = {
    "A ladder, a rod or a prism that leans on a wall, with rough ground.",
    "Resolves up and across and takes moments about its foot. Finds the reactions and the least friction.",
    "A uniform ladder leans on a smooth wall at 60" DEG " to the ground. Find the least " MU ".",
    LOOK(rod_r, rod_a), .draw = rod_d
};

enum { PG_A, PG_T, PG_L, PG_W, PG_G, PG_LO, PG_LX, PG_BY, PG_SA, PG_AT, PG_H, PG_Q };
static fv_row_t const peg_r[] = {
    { PG_A, 0, "Its end A is on", "", "Rough ground, or a hinge that is fixed" },
    { PG_BY, 0, "It is held up by", "", "What else holds it" },
    { PG_T, 0, "Angle with the ground", TH, "25, or as the question has it: tan(" TH ")=3/4", .unit = DEG },
    { PG_L, 0, "Length of the rod", "L", "Not given: fill in its centre and the place of the peg", .unit = "m" },
    { PG_W, 0, "Weight", "W", "In newtons: a mass of 3 kg is 3g", "W", .unit = "N" },
    { PG_AT, 0, "Peg or string, from A", "d", "How far along the rod it is", "at B", .unit = "m" },
    { PG_G, 0, "Centre, from A", "", "Only if it isn't uniform", "half-way", .unit = "m" },
    { PG_LO, 0, "Load on it", "P", "Something that hangs from it, in newtons", "none", .unit = "N" },
    { PG_LX, 0, "Load, from A", "x", "How far along the rod it hangs", "at B", .unit = "m" },
    { PG_Q, 0, "Coeff. of friction", MU, "At A. To check whether it is enough" },
    { PG_SA, FV_MORE, "Angle, string to rod", AL, "At right angles: leave empty", "90" DEG, .unit = DEG },
    { PG_H, FV_MORE, "Height of the peg", "", "Above A, in place of how far along it is", .unit = "m" },
    ROW_ACC(12),
};
static fv_ans_t const peg_a[] = {
    { "Force at the peg", "Force at the peg", "S", FP_NONE }, { "Friction F", "Friction at A", "F", FP_NONE }, { "Normal force R", "Reaction at A", "R", FP_NONE }, { "Total force at A", "Whole force at A", "", FP_NONE },
    { "Peg from A", "Peg, from A", "d", PG_AT }, { "X (across)", "Force of the hinge, across", "X", FP_NONE }, { "Y (up)", "Force of the hinge, up", "Y", FP_NONE },
    { "Tension", "Tension", "T", FP_NONE },
};
static void peg_d(fp_t const *p)
{
    int const by = fp_pick(PG_BY);
    double const an = clamp(fp_num(PG_T, 30), 15, 50) * RAD_, h = p->h - 6, L = fmin((p->w - 14) / cos(an), (h - 30) / sin(an)), x0 = 8, y0 = h, x1 = x0 + L * cos(an), y1 = y0 - L * sin(an);
    if(fp_pick(PG_A)) { fp_ground(x0, y0 + 0, x0, y0 - 34); ball(x0 + 1, y0 - 4, 3, FP_NONE); }
    else fp_ground(0, y0, p->w, y0);
    double const len = fp_num(PG_L, 1), q = by == 0 ? clamp(fp_num(PG_AT, len * .68) / fmax(len, 1e-9), .35, .95) : clamp(fp_num(PG_AT, len) / fmax(len, 1e-9), .35, 1);
    fp_line(x0, y0, x1, y1, PG_L); fp_line(x0, y0 - 1, x1, y1 - 1, PG_L);
    fp_label(x0, y0, FP_NW, "A", NULL, FP_NONE);
    double const sx = x0 + L * q * cos(an), sy = y0 - L * q * sin(an);
    if(by == 0) {
        ball(sx + 5 * sin(an), sy + 5 * cos(an) + 1, 4, PG_AT);
        fp_arrow(sx, sy - 2, sx - 32 * sin(an), sy - 32 * cos(an), PG_AT); fp_label(sx - 32 * sin(an), sy - 32 * cos(an), FP_N, "S", NULL, PG_AT);
    }
    else {
        double const a = by == 3 ? PI_ / 2 : by == 2 ? PI_ : an + clamp(fp_num(PG_SA, 90), 20, 160) * RAD_;
        fp_arrow(sx, sy, sx + 34 * cos(a), sy - 34 * sin(a), PG_BY); fp_label(sx + 34 * cos(a), sy - 34 * sin(a), FP_N, "T", NULL, PG_BY);
    }
    double const mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
    fp_arrow(mx, my, mx, my + 28, PG_W); fp_row(mx, my + 28, FP_E, PG_W);
    fp_arc(x0, y0, 30, 0, an / RAD_, PG_T); fp_row(x0 + 33 * cos(an / 2), y0 - 33 * sin(an / 2), FP_E, PG_T);
    if(fp_has(PG_LO)) { double const r = clamp(fp_num(PG_LX, len) / fmax(len, 1e-9), .1, 1), lx = x0 + L * r * cos(an), ly = y0 - L * r * sin(an); fp_arrow(lx, ly, lx, ly + 28, PG_LO); fp_row(lx, ly + 28, FP_E, PG_LO); }
}
static fv_look_t const peg_look = {
    "A rod with one end on the ground or a hinge, held up by a peg or a string.",
    "Moments about A give the force of the peg or the string, then resolving gives the forces at A.",
    "A 4 m rod of weight 30 N rests on rough ground and on a smooth peg 3 m along it, at 25" DEG ".",
    LOOK(peg_r, peg_a), .draw = peg_d
};

//--- Projectiles --------------------------------------------------------------------------

static fv_row_t const ipl_r[] = {
    { 0, 0, "Launch speed", "U", "Letters too: u", "U", .unit = "m/s" },
    { 1, 0, "Launch angle", TH, ANGLE_SAY, .unit = DEG },
    { 2, 0, "Measured from", "", "The slope itself, or the horizontal" },
    { 3, 0, "Slope angle", AL, ANGLE_SAY, .unit = DEG },
    { 4, 0, "It is fired", "", "Up the slope, or down it" },
    { 6, 0, "Range along the slope", "R", "For the greatest range, leave the launch angle empty", .unit = "m" },
    ROW_G(5),
    ROW_ACC(7),
};
static char const *const way_none[4] = { "", "", "", "" }, *const way_along[4] = { "", "", "downwards", "down" };
static fv_ans_t const ipl_a[] = {
    { "Along the slope", "Speed along the slope", "", FP_NONE, way_along }, { "At right angles", "Speed into the slope", "", FP_NONE, way_none }, { "Distance", "Range along the slope", "R", 6 }, { "Greatest", "Furthest from the slope", "", FP_NONE },
    { "t", "Time in the air", "t", FP_NONE }, { TH " (from the slope)", "Launch angle", TH, 1 },
};
static void ipl_d(fp_t const *p)
{
    bool const down = fp_pick(4) == 1;
    double const a = clamp(fp_num(3, 22), 14, 24), t0 = fp_num(1, down ? 40 : 38), t = clamp(fp_pick(2) == 1 ? (down ? t0 + a : t0 - a) : t0, 34, 54) * RAD_, al = a * RAD_;     /* (steep enough for its two angles to have room) */
    double const w = p->w, x0 = down ? w - 2 : 2, m = down ? -1 : 1, rise = w * tan(al), y0 = down ? p->h - rise : p->h;
    fp_line(0, p->h, w, p->h, FP_NONE); fp_line(0, p->h, w, p->h - rise, FP_NONE); fp_line(w, p->h, w, p->h - rise, FP_NONE);
    /* the flight: s along the slope, u from it; down it the slope's pull helps */
    double const R = w / cos(al) * .82, gx = down ? sin(al) : -sin(al), gy = cos(al), V2 = R / (2 * sin(t) * cos(t) / gy + 2 * sin(t) * sin(t) * gx / (gy * gy)), V = sqrt(V2 > 0 ? V2 : R), T = 2 * V * sin(t) / gy;
    double px = x0, py = y0;
    for(int i = 1; i <= 16; i++) {
        double const q = T * i / 16, s = V * cos(t) * q + gx * q * q / 2, u = V * sin(t) * q - gy * q * q / 2;
        double const x = x0 + m * (s * cos(al) - (down ? -u : u) * sin(al)), y = y0 + (down ? s : -s) * sin(al) - u * cos(al);
        fp_line(px, py, x, y, FP_NONE);
        px = x; py = y;
    }
    double const dir = down ? PI_ - (t - al) : al + t;
    fp_arrow(x0, y0, x0 + 36 * cos(dir), y0 - 36 * sin(dir), 0); fp_row(x0 + 36 * cos(dir), y0 - 36 * sin(dir), down ? FP_NE : FP_NW, 0);
    if(down) { fp_arc(0, p->h, 26, 0, a, 3); fp_row(29, p->h - 6, FP_E, 3); }
    else { fp_arc(0, p->h, 58, 0, a, 3); fp_row(61, p->h - 9, FP_E, 3); fp_arc(x0, y0, 24, a, a + t / RAD_, 1); fp_row(x0 + 27 * cos(al + t / 2), y0 - 27 * sin(al + t / 2), FP_E, 1); }
    fp_lit(true); fp_measure(x0, y0 + 0, px, py, 6); fp_row((x0 + px) / 2, (y0 + py) / 2, FP_S, 6); fp_lit(false);
}
static fv_look_t const ipl_look = {
    "Something thrown or fired from a point on a slope, that lands on the slope.",
    "Works along the slope and at right angles to it. Finds the time, the range and the greatest range.",
    "A ball is fired up a slope of 20" DEG " at 30 m/s, at 35" DEG " to the slope. Find its range.",
    LOOK(ipl_r, ipl_a), .draw = ipl_d
};

static fv_row_t const trj_r[] = {
    { 0, 0, "Launch speed", "U", "Empty, with a point below: the least speed to reach it", "U", .unit = "m/s" },
    { 1, 0, "Launch angle", AL, "Empty: every angle, and what can be reached", AL, .unit = DEG },
    { 3, 0, "Point, how far across", "x", "A point to hit or to pass over", .unit = "m" },
    { 4, 0, "Point, how high", "y", "Above where it starts", .unit = "m" },
    { 5, 0, "Range to check", "", "Can it get so far on level ground?", "none", .unit = "m" },
    ROW_G(2),
    ROW_ACC(6),
};
static fv_ans_t const trj_a[] = { { "y", "Height at x", "y", FP_NONE }, { "Edge: y", "Edge of what it can reach", "y", FP_NONE }, { "Least U", "Least launch speed", "U", 0 } };
static void trj_d(fp_t const *p)
{
    double const w = p->w, y0 = p->h - 2, h = p->h * .66;
    fp_line(0, y0, w, y0, FP_NONE);
    double px = 0, py = y0;
    for(int i = 1; i <= 18; i++) { double const q = i / 18., x = w * q, y = y0 - 4 * h * q * (1 - q); fp_line(px, py, x, y, FP_NONE); px = x; py = y; }
    double const a = atan2(4 * h, w);
    fp_arrow(0, y0, 40 * cos(a), y0 - 40 * sin(a), 0); fp_row(40 * cos(a), y0 - 40 * sin(a), FP_NW, 0);
    fp_arc(0, y0, 18, 0, a / RAD_, 1); fp_row(26 * cos(a / 2), y0 - 26 * sin(a / 2), FP_E, 1);
    double const qx = w * .74, qy = y0 - 4 * h * .74 * .26;
    fp_dot(qx, qy, 3); fp_dash(qx, qy, qx, y0, 4); fp_row(qx, (qy + y0) / 2, FP_W, 4);
    fp_label(qx, qy, FP_NE, "(x, y)", NULL, 3);
    fp_lit(true); fp_measure(0, y0 + 8, qx, y0 + 8, 3); fp_row(qx / 2, y0 + 8, FP_S, 3); fp_lit(false);
}
static fv_look_t const trj_look = {
    "The path of something thrown, as an equation in x and y.",
    "Finds the angles that hit a point, what can be reached, and the least speed for it.",
    "A ball is thrown at 25 m/s. At which angles does it hit a point 30 m away and 10 m up?",
    LOOK(trj_r, trj_a), .draw = trj_d, .speaks = true
};

static fv_row_t const air_r[] = {
    { 1, 0, "P starts upwards at", "uP", "P is the lower one", .unit = "m/s" },
    { 3, 0, "Q starts above P by", "h", "How far apart they are", .unit = "m" },
    { 4, FV_MUST, "Q starts at", "uQ", "Dropped: 0. " WAY_KEYS, .way = way_up, .unit = "m/s" },
    { 5, 0, "P is above the ground by", "", "On the ground: leave empty", "0", .taken = "P taken as starting from the ground", .unit = "m" },
    { 0, 0, "Mass of P", "mP", "For what happens when they hit", "none", .unit = "kg" }, { 2, 0, "Mass of Q", "mQ", "For what happens when they hit", "none", .unit = "kg" },
    { 6, 0, "Coeff. of restitution", "e", E_SAY, "none" },
    ROW_G(7),
    ROW_ACC(8),
};
static fv_ans_t const air_a[] = {
    { "They meet at t", "They meet at time", "t", FP_NONE }, { "Height then", "Height above the ground", "", FP_NONE }, { "P before", "P just before", "", FP_NONE, way_up }, { "Q before", "Q just before", "", FP_NONE, way_up },
    { "P after", "P just after", "", FP_NONE, way_up }, { "Q after", "Q just after", "", FP_NONE, way_up }, { "P: time to the ground", "P lands after", "", FP_NONE }, { "Q: time to the ground", "Q lands after", "", FP_NONE },
};
static void air_d(fp_t const *p)
{
    double const x = p->w * .42, h = p->h, yp = h - 28, yq = 26, q = fp_num(4, 0);
    fp_ground(0, h - 6, p->w, h - 6);
    ball(x, yp, 8, 0); fp_label(x, yp, FP_W, "P", NULL, 0);
    fp_arrow(x, yp - 10, x, yp - 40, 1); fp_row(x, yp - 30, FP_E, 1);
    ball(x, yq, 8, 2); fp_label(x, yq, FP_W, "Q", NULL, 2);
    if(q != 0 || (!fp_has(4) && !fp_gone(4))) { double const s = q > 0 ? -1 : 1; if(s > 0) fp_arrow(x, yq + 10, x, yq + 32, 4); else fp_arrow(x, yq - 10, x, yq - 28, 4); fp_row(x, yq + s * 22, FP_E, 4); }
    fp_measure(x + 40, yq, x + 40, yp, 3); fp_row(x + 40, (yp + yq) / 2, FP_E, 3);
}
static fv_look_t const air_look = {
    "One thrown up, the other dropped or thrown from above it: they meet in the air.",
    "Finds when and where they meet, and with masses and e what happens after they hit.",
    "P is thrown up at 14 m/s as Q is dropped from 5 m above it. When do they meet?",
    LOOK(air_r, air_a), .draw = air_d
};

//--- Springs, oscillations ----------------------------------------------------------------

enum { SP_LAM, SP_L, SP_M, SP_X, SP_T, SP_E, SP_THEN, SP_U, SP_RES, SP_TOP, SP_G, SP_K, SP_ANG, SP_FURTHER, SP_LEN, SP_START, SP_PULL, SP_PA, SP_Q };
static fv_row_t const spr_r[] = {
    { SP_LAM, 0, "Modulus of elasticity", LA, "In newtons. Letters too: 4mg", .unit = "N" },
    { SP_L, 0, "Natural length", "L", "Its length when nothing pulls it", .unit = "m" },
    { SP_M, 0, "Mass", "m", "What hangs from it, or is joined to it", "none", .unit = "kg" },
    { SP_X, 0, "Extension", "x", "Its length less its natural length", .unit = "m" },
    { SP_T, 0, "Tension", "T", "Of a spring that is squeezed: the thrust", .unit = "N" },
    { SP_E, 0, "Elastic energy", "E", "Stored in it", .unit = "J" },
    { SP_K, 0, "Stiffness", "k", "In N/m, in place of the modulus: T=kx", .unit = "N/m" },
    { SP_THEN, 0, "What happens", "", "To the mass on it" },
    { SP_ANG, FV_MORE, "Slope angle", TH, "Hanging: leave empty. On a table: 0", .unit = DEG },
    { SP_Q, FV_MORE, "Coeff. of friction", MU, "On a rough slope or table" },
    { SP_FURTHER, FV_MORE, "Pulled further by", "", "Beyond where it rests, then let go", .unit = "m" },
    { SP_START, FV_MORE, "Length at the start", "", "How long it is when it is let go", .unit = "m" },
    { SP_LEN, FV_MORE, "Speed when it is long", "", "Finds the speed when it is this long", .unit = "m" },
    { SP_U, FV_MORE, "Start speed", "u", "Downwards", .unit = "m/s" },
    { SP_PULL, FV_MORE, "Pull", "P", "Along a table, away from the fixed end", .unit = "N" }, { SP_PA, FV_MORE, "Angle of the pull", AL, "Above the table", "0", .unit = DEG },
    { SP_RES, FV_MORE, "Resistance \xb9 speed", "", "A resistance of 3v: 3" }, { SP_TOP, FV_MORE, "Top end's acceleration", "", "Moved upwards, a formula in t: kt", .unit = MS2 },
    ROW_G(SP_G),
    ROW_ACC(19),
};
static void coil(double x0, double y0, double x1, double y1, int part)
{
    double const L = hypot(x1 - x0, y1 - y0), ux = (x1 - x0) / L, uy = (y1 - y0) / L, n = 10;
    double px = x0 + 6 * ux, py = y0 + 6 * uy;
    fp_line(x0, y0, px, py, part);
    for(int i = 0; i < n; i++) {
        double const s = 6 + (L - 12) * (i + .5) / n, q = i & 1 ? -5 : 5, x = x0 + s * ux - q * uy, y = y0 + s * uy + q * ux;
        fp_line(px, py, x, y, part);
        px = x; py = y;
    }
    fp_line(px, py, x1 - 6 * ux, y1 - 6 * uy, part);
    fp_line(x1 - 6 * ux, y1 - 6 * uy, x1, y1, part);
}
static void spr_d(fp_t const *p)
{
    double const w = p->w, h = p->h;
    if(fp_has(SP_ANG) && fp_num(SP_ANG, 1) != 0) {      /* on a slope, held from its top end */
        double const deg = clamp(fp_num(SP_ANG, 28), 14, 34), a = deg * PI_ / 180;
        fp_slope_t const k = fp_slope(deg, 4, h * .86, w - 4);
        double bx, by, x0, y0, x1, y1, r = 24;
        fp_on(&k, k.len * .96, 0, &x0, &y0); fp_on(&k, k.len * .96, 20, &x1, &y1); fp_line(x0, y0, x1, y1, FP_NONE);
        fp_block(&k, k.len * .36, 10, SP_M, &bx, &by); fp_row(bx, by, FP_IN, SP_M);
        fp_on(&k, k.len * .36 + 10, 10, &x1, &y1); fp_on(&k, k.len * .96, 10, &x0, &y0);
        coil(x0, y0, x1, y1, SP_LAM); fp_row((x0 + x1) / 2 - 6, (y0 + y1) / 2 - 6, FP_NW, SP_LAM);
        fp_arc(4, h * .86, r, 0, deg, SP_ANG); fp_row(4 + (r + 1) * cos(a / 2), h * .86 - (r + 1) * sin(a / 2), FP_E, SP_ANG);
        return;
    }
    if(fp_pick(SP_THEN) == 5 || fp_has(SP_Q) || fp_has(SP_ANG)) {       /* on a table */
        double const y = h * .5, x1 = w * .62;
        fp_ground(0, y + 24, 0, y - 24); fp_ground(0, y + 11, w, y + 11);
        coil(0, y, x1, y, SP_LAM); fp_row(x1 / 2, y - 4, FP_N, SP_LAM);
        box(x1 + 10, y, 10, SP_M); fp_row(x1 + 10, y, FP_IN, SP_M);
        fp_arrow(x1 + 21, y, w, y, SP_PULL); fp_row(w - 4, y, FP_N, SP_PULL);
        fp_measure(0, y + 28, x1 * .7, y + 28, SP_L); fp_row(x1 * .35, y + 28, FP_S, SP_L);
        fp_measure(x1 * .7, y + 28, x1, y + 28, SP_X); fp_row(x1 * .85, y + 28, FP_S, SP_X);
        return;
    }
    double const x = w * .4, y1 = h * .62;
    fp_ground(x + 30, 6, x - 30, 6);
    coil(x, 6, x, y1, SP_LAM); fp_row(x - 6, y1 * .5, FP_W, SP_LAM);
    box(x, y1 + 10, 10, SP_M); fp_row(x, y1 + 10, FP_IN, SP_M);
    fp_measure(x + 34, 6, x + 34, y1 * .66, SP_L); fp_row(x + 34, y1 * .36, FP_E, SP_L);
    fp_measure(x + 34, y1 * .66, x + 34, y1, SP_X); fp_row(x + 34, y1 * .84, FP_E, SP_X);
    fp_lit(true); fp_arrow(x, y1, x, y1 - 30, SP_T); fp_row(x - 6, y1 - 24, FP_W, SP_T); fp_lit(false);
    fp_arrow(x, y1 + 21, x, y1 + 42, FP_NONE); fp_label(x, y1 + 42, FP_E, "mg", NULL, FP_NONE);
}
static fv_ans_t const spr_a[] = { { "x", "Displacement at time t", "x", FP_NONE }, { "Greatest x", "Greatest displacement", "x", FP_NONE }, { "Highest: x", "Highest point", "x", FP_NONE } };
static fv_look_t const spr_look = {
    "A spring or an elastic string that is stretched or squeezed.",
    "T=" LA "x\xb9L and the energy " LA "x" SQ "\xb9(2L). With a mass on it: where it rests, how fast and how far it goes.",
    "A 2 kg mass hangs from a string of natural length 0.8 m, " LA "=40 N. Find the extension.",
    LOOK(spr_r, spr_a), .draw = spr_d
};

static fv_row_t const shm_r[] = {
    { 0, 0, "Amplitude", "a", "The furthest from the centre", .unit = "m" },
    { 1, 0, "Period", "T", "The time for one there and back", .unit = "s" },
    { 2, 0, "Angular frequency", OM, "2\xe6\x4f divided by the period", .unit = "rad/s" },
    { 3, 0, "Distance from the centre", "x", "Where it is", .unit = "m" },
    { 4, 0, "Speed there", "v", "At that distance", .unit = "m/s" },
    { 5, 0, "Greatest speed", "", "At the centre", .unit = "m/s" },
    { 6, 0, "Greatest acceleration", "", "At the ends", .unit = MS2 },
    { 7, 0, "It starts from", "", "Where it is at t=0" },
    { 8, 0, "Find it at time", "t", "Where it is then", "none", .unit = "s" },
    { 9, FV_MORE, "Mass on a platform", "m", "For the force of a platform that moves with it", .unit = "kg" },
    ROW_ACC(10),
};
static void shm_d(fp_t const *p)
{
    double const w = p->w, y = p->h * .5, m = w / 2, q = clamp(fp_num(3, .55 * fp_num(0, 1)) / fmax(fabs(fp_num(0, 1)), 1e-9), -.9, .9), x = m + m * q;
    fp_line(0, y, w, y, FP_NONE);
    fp_line(0, y - 6, 0, y + 6, FP_NONE); fp_line(w, y - 6, w, y + 6, FP_NONE);
    fp_dot(m, y, 5); fp_label(m, y, FP_N, "O", NULL, 5);
    ball(x, y, 6, 4); fp_arrow(x, y - 14, x + 28, y - 14, 4); fp_row(x + 14, y - 14, FP_N, 4);
    fp_measure(m, y + 14, x, y + 14, 3); fp_row((m + x) / 2, y + 14, FP_S, 3);
    fp_measure(m, y + 42, w, y + 42, 0); fp_row((m + w) / 2, y + 42, FP_S, 0);
}
static fv_look_t const shm_look = {
    "Something that goes to and fro: its acceleration is always towards the centre, " OM SQ "x.",
    "Two things given are enough for the others: the period, the amplitude, a speed at a distance.",
    "A particle moves with SHM of amplitude 0.5 m and period 2 s. Find its greatest speed.",
    LOOK_ROWS(shm_r), .draw = shm_d
};

//--- Vectors, forces that vary ------------------------------------------------------------

static fv_row_t const vec_r[] = {
    { 0, 0, "The question gives", "", "What its formula in t is for" },
    { 1, 0, "i part, in t", "", "For t: the key x," TH ",T" }, { 2, 0, "j part, in t", "", "For t: the key x," TH ",T" },
    { 6, 0, "Find it at time", "t", "The time the question asks about", .unit = "s" },
    { 3, 0, "Mass", "m", "For the force and the kinetic energy", "none", .unit = "kg" },
    { 4, 0, "Start velocity", "", "3i-2j or (3,-2). At rest: 0", .unit = "m/s" }, { 5, 0, "Start position", "", "3i-2j or (3,-2). At the origin O: 0", .unit = "m" },
    { 7, FV_MORE, "Moves parallel to", "", "A vector: finds when" }, { 11, FV_MORE, "Moves at 90" DEG " to", "", "A vector: finds when" },
    { 8, FV_MORE, "Has the speed", "", "Finds when", .unit = "m/s" }, { 9, FV_MORE, "Size of a is", "", "Finds when", .unit = MS2 },
    { 10, FV_MORE, "The start is at time", "", "When the start values are of another time than t=0", "0", .unit = "s" }, { 12, FV_MORE, "k part, in t", "", "In three dimensions" },
    ROW_ACC(13),
};
static fv_ans_t const vec_a[] = { { "a", "Acceleration", "a", FP_NONE }, { "v", "Velocity", "v", FP_NONE }, { "r", "Position", "r", FP_NONE }, { "F", "Force", "F", FP_NONE }, { "KE", "Kinetic energy", "", FP_NONE }, { "t", "At the time", "t", FP_NONE } };
static fv_look_t const vec_look = {
    "Moving in a plane: a position, a velocity or a force given with i and j as formulas in t.",
    "Differentiates r to v to a, or integrates back with the start values. Finds when it goes a certain way.",
    "v=(3t" SQ "i-4tj) m/s, and it starts at O. Find where it is at t=2.",
    LOOK(vec_r, vec_a)
};
static fv_row_t const vf_r[] = {
    { 0, 0, "Mass", "m", "Not given: leave empty", "m", .unit = "kg" },
    { 6, 0, "It moves", "", "Up or down: its weight is put in for you" },
    { 1, 0, "Force", "F", "With v, x or t in it. A constant power P: P/v", "0", .unit = "N" },
    { 2, 0, "Resistance", "R", "As printed: 3v or kv" SQ, "none", .unit = "N" },
    { 3, 0, "Start speed", "u", "From rest: leave empty", "0", .taken = "Taken as starting from rest", .unit = "m/s" },
    { 5, 0, "Find", "", "How long it takes, or how far it goes" },
    { 7, 0, "Until the speed is", "v", "And the work done up to then", "none", .unit = "m/s" },
    { 9, 0, "Until x or t is", "", "The distance or the time asked about", "none" },
    { 8, FV_MORE, "Until the acceleration is", "a", "Instead of a speed", .unit = MS2 }, { 4, FV_MORE, "Start place", "x", "At the origin O: leave empty", "0", .unit = "m" },
    ROW_G(10),
    ROW_ACC(11),
};
static fv_ans_t const vf_a[] = {
    { "v", "Speed", "v", FP_NONE }, { "v" SQ, "Speed squared", "v" SQ, FP_NONE }, { "x", "Distance", "x", FP_NONE }, { "t", "Time", "t", FP_NONE },
    { "v then", "Speed then", "v", FP_NONE }, { "x then", "Distance then", "x", FP_NONE }, { "t then", "Time then", "t", FP_NONE },
};
static fv_look_t const vf_look = {
    "A force or a resistance that changes with the speed, the place or the time.",
    "Writes F=ma as a differential equation and solves it: v dv/dx for a distance, dv/dt for a time.",
    "A 2 kg ball falls from rest with resistance 0.1v" SQ ". How far has it fallen at 5 m/s?",
    LOOK(vf_r, vf_a), .speaks = true
};
static fv_row_t const say_r[] = { { 0, 0, "About", "", "What the question asks you to explain or improve" } };
static fv_look_t const say_look = {
    "Sentences that get the mark when a question asks why, or what was assumed.",
    "For \"explain\", \"state an assumption\" and \"how could the model be improved\".",
    "Explain how you used the fact that the string is inextensible.",
    LOOK_ROWS(say_r)
};

fv_look_t const *xl_flook(int t)
{
    switch(t) {
    case XS_MDIM: return &dim_look;
    case XS_MCOL: return &col_look;
    case XS_MOBL: return &obl_look;
    case XS_MWALL: return &wall_look;
    case XS_MSUC: return &suc_look;
    case XS_MIMP: return &imp_look;
    case XS_MPOW: return &pow_look;
    case XS_MWE: return &we_look;
    case XS_MBLK: return &blk_look;
    case XS_MHC: return &hc_look;
    case XS_MVC: return &vc_look;
    case XS_MCOMP: return &comp_look;
    case XS_MCOMC: return &comc_look;
    case XS_MTOP: return &top_look;
    case XS_MPT: return &pt_look;
    case XS_MCPL: return &cpl_look;
    case XS_MROD: return &rod_look;
    case XS_MIPL: return &ipl_look;
    case XS_MTRJ: return &trj_look;
    case XS_MSPR: return &spr_look;
    case XS_MSHM: return &shm_look;
    case XS_MVEC: return &vec_look;
    case XS_MVF: return &vf_look;
    case XS_MPEG: return &peg_look;
    case XS_MAIR: return &air_look;
    case XS_MSAY: return &say_look;
    }
    return lk_fpure(t);
}
void xl_fdraw(int t, fp_t const *p)
{
    LATE(flook);
    xl_flook(t)->draw(p);
}
