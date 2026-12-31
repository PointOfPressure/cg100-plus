/* V210FORMLOOK: the rows and the sentences of the Formula Solver's Mechanics (x_formula.c). Its drawings are the ones of Solve a Question
   (x_look.c, x_flook.c); .map says which row of these forms is which there. How to write one: docs/FORMS.md */
#include "x_look.h"
#include "x_solve.h"
#include "x_formula.h"

#define G_ROW(f) { f, FV_MORE, "Gravity", "g", "9.8, unless the question says so", "9.8" }
#define W_ROW(f) { f, FV_MORE, "Weight", "W", "In newtons, if the question gives it in place of the mass", "none" }
#define AL_ROW(f, s) { f, FV_MORE, "Angle of the pull", AL, s, "0" }
#define DRAWN(m, fn) .map = m, .nmap = sizeof m, .draw = fn
#define NO FP_NONE

static void slope_d(fp_t const *p) { xl_draw(XS_SLOPE, p); }
static void proj_d(fp_t const *p) { xl_draw(XS_PROJ, p); }
static void beam_d(fp_t const *p) { xl_draw(XS_MOMENTS, p); }
static void col_d(fp_t const *p) { xl_fdraw(XS_MCOL, p); }
static void pow_d(fp_t const *p) { xl_fdraw(XS_MPOW, p); }
static void circ_d(fp_t const *p) { xl_fdraw(XS_MHC, p); }
static void spr_d(fp_t const *p) { xl_fdraw(XS_MSPR, p); }
static void shm_d(fp_t const *p) { xl_fdraw(XS_MSHM, p); }
static void obl_d(fp_t const *p) { xl_fdraw(XS_MOBL, p); }
static void wall_d(fp_t const *p) { xl_fdraw(XS_MWALL, p); }
static void we_d(fp_t const *p) { xl_fdraw(XS_MWE, p); }
static void vc_d(fp_t const *p) { xl_fdraw(XS_MVC, p); }

static fv_row_t const proj_r[] = {
    { 0, 0, "Launch speed", "U", "In m/s" },
    { 1, 0, "Launch angle", TH, "Above the horizontal. Fired horizontally: 0" },
    { 2, 0, "Starts above ground by", "h", "From the ground itself: leave empty", "0" },
    { 4, 0, "Time in the air", "t", "Until it lands" },
    { 5, 0, "Horizontal range", "R", "How far across it lands" },
    { 6, 0, "Greatest height", "H", "Above the ground" },
    { 7, 0, "Landing speed", "V", "As it reaches the ground" },
    G_ROW(3),
};
static uint8_t const proj_m[] = { 0, 1, NO, NO, 2, 3, 4, 5, 6, 7 };
static fv_look_t const proj_look = {
    "Something thrown or fired, until it lands on level ground.", "The same as Projectile in Solve a Question, with every value to find.",
    "Thrown at 14 m/s, at 60" DEG ", from 1.8 m up. How far does it go?", LOOK_ROWS(proj_r), DRAWN(proj_m, proj_d)
};

static fv_row_t const force_r[] = {
    { 0, 0, "Slope angle", TH, "From the horizontal. Flat ground: 0" },
    { 1, FV_LETTER, "Mass", "m", "In kilograms, or the weight under More", NULL, "M" },
    { 3, 0, "Coeff. of friction", MU, "0 for smooth. Not given and not asked for: leave empty", "smooth", "0", "Taken as smooth (no friction given)" },
    { 4, 0, "Pull up the slope", "P", "A pull or push along the slope. None: leave empty", "none", "0" },
    { 5, 0, "Acceleration", "a", "0: at rest, or steady. " WAY_KEYS, .way = way_slope },
    { 6, 0, "Normal reaction", "R", "The push of the slope on it, at a right angle to it" },
    { 7, 0, "Friction", "F", "In newtons, along the slope" },
    AL_ROW(8, "Between P and the slope. Along the slope: leave empty"), W_ROW(9), G_ROW(2),
};
static uint8_t const up_m[] = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, FP_IS(1) }, down_m[] = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, FP_IS(2) };
#define SLOPE_LIKE "A 2 kg block is pulled up a slope of 30" DEG " by 20 N. " MU "=0.2. Find its acceleration."
static fv_look_t const up_look = { "An object that moves, or is about to move, up a slope.", "Friction acts down the slope. Any value can be the one to find.", SLOPE_LIKE, LOOK_ROWS(force_r), DRAWN(up_m, slope_d) };
static fv_look_t const down_look = { "An object that moves, or is about to move, down a slope.", "Friction acts up the slope. Any value can be the one to find.", SLOPE_LIKE, LOOK_ROWS(force_r), DRAWN(down_m, slope_d) };

static fv_row_t const beam_r[] = {
    { 0, 0, "Length", "L", "Of the beam, the rod or the plank" },
    { 1, 0, "Its weight", "W", "In newtons: 5 kg is 5\xa9" "9.8. It acts at the middle" },
    { 2, 0, "Support 1, from the left", "p", "How far from the left end. At the end: 0" },
    { 3, 0, "Support 2, from the right", "q", "How far from the right end. At the end: 0" },
    { 4, 0, "Load 1", "W" S1, "In newtons. None: leave empty", "none" },
    { 5, 0, "Load 1, from the left", "d" S1, "How far from the left end", "0" },
    { 6, 0, "Load 2", "W" S2, "In newtons. None: leave empty", "none" },
    { 7, 0, "Load 2, from the left", "d" S2, "How far from the left end", "0" },
    { 8, 0, "Reaction 1", "R" S1, "About to tilt over the other support: 0" },
    { 9, 0, "Reaction 2", "R" S2, "About to tilt over the other support: 0" },
};
static uint8_t const beam_m[] = { FP_IS(1), 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 };
static fv_look_t const beam_look = {
    "A beam on two supports, or a rod held up by two strings.", "Moments about each support give the two reactions, or a weight or a distance.",
    "A 6 m beam of weight 40 N rests on two supports. Find the reactions.", LOOK_ROWS(beam_r), DRAWN(beam_m, beam_d)
};

static fv_row_t const col_r[] = {
    { 0, 0, "Mass of A", "m" S1, "In kilograms" }, { 1, 0, "Mass of B", "m" S2, "In kilograms" },
    { 2, 0, "A before", "u" S1, "At rest: 0. " WAY_KEYS, .way = way_across }, { 3, 0, "B before", "u" S2, "At rest: 0. " WAY_KEYS, .way = way_across },
    { 6, 0, "Coeff. of restitution", "e", "Between 0 and 1. They join: 0. Perfectly elastic: 1" },
    { 4, 0, "A after", "v" S1, "Only if it is given. " WAY_KEYS, .way = way_across }, { 5, 0, "B after", "v" S2, "Only if it is given. " WAY_KEYS, .way = way_across },
    { 7, 0, "Impulse on B", "I", "How much B's momentum changes", .way = way_across },
    { 8, 0, "Energy lost", "", "Kinetic energy" }, { 9, 0, "Energy lost, in %", "", "Of the kinetic energy before" },
    { 10, 0, "Speed of separation", "", "How fast they move apart after" },
};
static uint8_t const col_m[] = { 0, 1, 2, 3, 4, 5, 6, 8, 7 };
static fv_ans_t const col_a[] = { { "Loss", "Energy lost", "", 8 }, { "Loss %", "Energy lost, in %", "", 9 }, { "v" S2 "-v" S1, "Speed of separation", "", 10 } };
static fv_look_t const col_look = {
    "Two objects that hit each other head on, before and after.", "Momentum stays the same, and e gives how fast they part.",
    "A, 2 kg at 5 m/s, hits B, 3 kg at rest. e=0.5. Find both speeds after.", LOOK(col_r, col_a), DRAWN(col_m, col_d)
};

static fv_row_t const energy_r[] = {
    { 0, FV_LETTER, "Mass", "m", "In kilograms, or the weight under More", NULL, "M" },
    { 2, 0, "Start speed", "u", "From rest: 0" }, { 3, 0, "End speed", "v", "Comes to rest: 0" },
    { 4, 0, "Height gained", "h", "Level: leave empty. " WAY_KEYS, "0", .way = way_gain },
    { 7, 0, "Distance", "d", "Along its path, for the work of the forces", "0" },
    { 6, 0, "Resistance", "R", "A constant force against it", "none" },
    { 8, 0, "Pull or push", "P", "A force that helps it along", "none" },
    { 5, 0, "Work of an engine", "W", "In joules", "none" },
    AL_ROW(9, "To the way it moves. Along it: leave empty"), W_ROW(10), G_ROW(1),
};
static fv_look_t const energy_look = {
    "An object whose speed or height changes over a distance.", "The work done on it is the change in its kinetic and potential energy.",
    "A 5 kg box is pulled 4 m along level ground by 12 N, from rest. Find its speed.", LOOK_ROWS(energy_r)
};

static fv_row_t const power_r[] = {
    { 0, 0, "Power", "P", "In watts: 18 kW is 18000" }, { 2, 0, "Speed", "v", "The greatest speed: the acceleration is 0 then" },
    { 3, 0, "Resistance", "R", "In newtons", "none" }, { 4, FV_LETTER, "Mass", "m", "In kilograms, or the weight under More", NULL, "M" },
    { 7, 0, "Acceleration", "a", "At a steady speed or the greatest speed: 0", .way = way_speed },
    { 6, 0, "Slope angle", TH, "It goes up the slope. A level road: leave empty", "flat" },
    { 1, 0, "Driving force", "F", "Power \xb9 speed" }, W_ROW(8), G_ROW(5),
};
static uint8_t const power_m[] = { 0, 2, 3, 4, 6, FP_IS(0), 7, 1 };
static fv_look_t const power_look = {
    "A car, a train or a cyclist whose engine works at a certain power.", "Power is driving force multiplied by speed.",
    "A 1200 kg car works at 24 kW. The resistance is 600 N. Find its greatest speed.", LOOK_ROWS(power_r), DRAWN(power_m, pow_d)
};

static fv_row_t const circ_r[] = {
    { 0, 0, "Mass", "m", "In kilograms" }, { 1, 0, "Radius", "r", "Of the circle" }, { 2, 0, "Speed", "v", "Along the circle" },
    { 3, 0, "Angular speed", OM, "In rad/s: turns a second multiplied by 2\xe6\x4f" }, { 4, 0, "Acceleration", "a", "Towards the centre" },
    { 5, 0, "Force to the centre", "F", "The resultant: a tension, friction, gravity" }, { 6, 0, "Time for one turn", "T", "The period" },
};
static uint8_t const circ_m[] = { FP_IS(4), 0, NO, NO, 3, 2, 1, 5 };
static fv_look_t const circ_look = {
    "Something that goes round in a circle at a constant speed.", "The force towards the centre is mv" SQ "\xb9r, or mr" OM SQ ".",
    "A 0.5 kg ball goes round a circle of radius 0.8 m twice a second. Find the force.", LOOK_ROWS(circ_r), DRAWN(circ_m, circ_d)
};

static fv_row_t const elastic_r[] = {
    { 0, 0, "Modulus of elasticity", LA, "In newtons" }, { 1, 0, "Natural length", "l", "Its length when nothing pulls it" },
    { 2, 0, "Extension", "x", "Its length less its natural length" }, { 3, 0, "Tension", "T", "Of a spring that is squeezed: the thrust" },
    { 4, 0, "Elastic energy", "", "Stored in it" }, { 5, 0, "Stiffness", "k", "In N/m: T=kx" },
};
static uint8_t const elastic_m[] = { 0, 1, NO, 2, 3, 4, FP_IS(0) };
static fv_ans_t const elastic_a[] = { { "EPE", "Elastic energy", "", 4 } };
static fv_look_t const elastic_look = {
    "A spring or an elastic string that is stretched or squeezed.", "T=" LA "x\xb9l and the energy " LA "x" SQ "\xb9(2l).",
    "A string of natural length 0.8 m, " LA "=40 N, is stretched to 1 m. Find the tension.", LOOK(elastic_r, elastic_a), DRAWN(elastic_m, spr_d)
};

static fv_row_t const shm_r[] = {
    { 2, 0, "Amplitude", "a", "The furthest from the centre" }, { 1, 0, "Period", "T", "The time for one there and back" }, { 0, 0, "Angular frequency", OM, "2\xe6\x4f divided by the period" },
    { 3, 0, "Distance from the centre", "x", "Where it is" }, { 4, 0, "Speed there", "v", "At that distance" },
    { 5, 0, "Greatest speed", "", "At the centre" }, { 6, 0, "Greatest acceleration", "", "At the ends" },
};
static uint8_t const shm_m[] = { 2, 1, 0, 3, 4, 5, 6 };
static fv_ans_t const shm_a[] = { { "vmax", "Greatest speed", "", 5 }, { "amax", "Greatest acceleration", "", 6 } };
static fv_look_t const shm_look = {
    "Something that goes to and fro: its acceleration is always towards the centre, " OM SQ "x.", "Two things given are enough for the others.",
    "A particle moves with SHM of amplitude 0.5 m and period 2 s. Find its greatest speed.", LOOK(shm_r, shm_a), DRAWN(shm_m, shm_d)
};

#define TO_LINE "To the line of centres, from A to B: 0 to 180"
static fv_row_t const obl_r[] = {
    { 0, 0, "Mass of A", "m" S1, "In kilograms" }, { 1, 0, "Mass of B", "m" S2, "In kilograms" }, { 2, 0, "Coeff. of restitution", "e", "Between 0 and 1" },
    { 3, 0, "Speed of A before", "u" S1, "At rest: 0" }, { 4, 0, "Angle of A before", AL S1, TO_LINE }, { 5, 0, "Speed of B before", "u" S2, "At rest: 0" }, { 6, 0, "Angle of B before", AL S2, TO_LINE },
    { 9, 0, "Speed of A after", "v" S1, "If it is given" }, { 10, 0, "Angle of A after", BE S1, TO_LINE }, { 11, 0, "Speed of B after", "v" S2, "If it is given" }, { 12, 0, "Angle of B after", BE S2, TO_LINE },
    { 7, 0, "A after, along the line", "w" S1, "The part of its velocity along the line of centres" }, { 8, 0, "B after, along the line", "w" S2, "The part of its velocity along the line of centres" },
    { 13, 0, "Impulse", "I", "Along the line of centres" }, { 14, 0, "Energy lost", "", "Kinetic energy" },
};
static uint8_t const obl_m[] = { 0, 1, NO, 3, 5, 9, 11 };
static fv_ans_t const obl_a[] = { { "Loss", "Energy lost", "", 14 } };
static fv_look_t const obl_look = {
    "Two smooth spheres that hit each other at an angle.", "Only the parts along the line of centres change. The parts across it stay as they were.",
    "A at 5 m/s, at 40" DEG " to the line of centres, hits B at rest. e=0.5. Find both speeds after.", LOOK(obl_r, obl_a), DRAWN(obl_m, obl_d)
};

static fv_row_t const wall_r[] = {
    { 3, 0, "Speed before", "u", "In m/s" }, { 4, 0, "Angle before", AL, "Between its path and the wall" }, { 5, 0, "Coeff. of restitution", "e", "Between 0 and 1" },
    { 6, 0, "Speed after", "v", "If it is given" }, { 7, 0, "Angle after", BE, "Between its path and the wall" }, { 0, 0, "Mass", "m", "For the impulse and the energy" },
    { 1, 0, "Velocity along the wall", "ux", "It doesn't change" }, { 2, 0, "Velocity into the wall", "uy", "Before the impact" },
    { 8, 0, "Turns through", "", "How far its direction turns" }, { 9, 0, "Impulse", "I", "Of the wall on it" }, { 10, 0, "Energy lost", "", "Kinetic energy" },
    { 11, 0, "Energy lost, in %", "", "Of the kinetic energy before" },
};
static uint8_t const wall_m[] = { FP_IS(1), NO, 3, 4, 6, 5, 0, 9, 10 };
static fv_ans_t const wall_a[] = { { "Loss", "Energy lost", "", 10 }, { "Loss %", "Energy lost, in %", "", 11 }, { "Turn", "Turns through", "", 8 } };
static fv_look_t const wall_look = {
    "A ball that bounces off a smooth wall.", "The part along the wall stays, the part towards it is turned back and multiplied by e.",
    "A ball hits a wall at 10 m/s, at 40" DEG " to it. e=0.6. Find its speed after.", LOOK(wall_r, wall_a), DRAWN(wall_m, wall_d)
};

#define WORK_ROWS(up, h) { 0, FV_LETTER, "Mass", "m", "In kilograms, or the weight under More", NULL, "M" }, { 4, 0, "Slope angle", TH, "From the horizontal" }, \
    { 2, 0, "Start speed", "u", "From rest: 0" }, { 3, 0, "End speed", "v", "Comes to rest: 0" }, { 5, 0, "Distance", "d", up }, \
    { 6, 0, "Coeff. of friction", MU, "Smooth: leave empty", "smooth", .taken = "Taken as smooth (no friction given)" }, \
    { 7, 0, "Resistance", "R", "Any other constant force against it", "none" }, { 8, 0, "Pull", "P", "A force that helps it along", "none" }, \
    { 9, 0, h, "h", "Distance multiplied by sin " TH }, { 10, 0, "Friction", "F", "In newtons, along the slope" }, \
    AL_ROW(11, "Between P and the slope. Along the slope: leave empty"), W_ROW(12), G_ROW(1)
static fv_row_t const wup_r[] = { WORK_ROWS("How far up the slope", "Height gained") }, wdown_r[] = { WORK_ROWS("How far down the slope", "Height lost") };
static uint8_t const wup_m[] = { 0, 2, 3, 5, 4, FP_IS(1), 6, 7, 8, 11 }, wdown_m[] = { 0, 2, 3, 5, 4, FP_IS(2), 6, 7, 8, 11 };
#define WORK_LIKE "No time and no acceleration needed.", "A 5 kg box moves 4 m on a rough slope of 30" DEG ", " MU "=0.2. Find its speed."
static fv_look_t const wup_look = { "An object that moves up a slope, by work and energy.", WORK_LIKE, LOOK_ROWS(wup_r), DRAWN(wup_m, we_d) };
static fv_look_t const wdown_look = { "An object that moves down a slope, by work and energy.", WORK_LIKE, LOOK_ROWS(wdown_r), DRAWN(wdown_m, we_d) };

static fv_row_t const vc_r[] = {
    { 0, FV_LETTER, "Mass", "m", "In kilograms, or the weight under More", NULL, "M" }, { 1, 0, "Radius", "r", "Or the length of the string" },
    { 3, 0, "Speed at the bottom", "u", "At the lowest point" }, { 4, 0, "Angle from the bottom", TH, "From the downward vertical. At the top: 180" },
    { 6, 0, "Speed there", "v", "At that angle" }, { 7, 0, "Tension there", "T", "Goes slack: 0" }, { 5, 0, "Height there", "h", "Above the lowest point" },
    { 8, 0, "Least speed at the bottom", "", "To go right round on a string" }, W_ROW(9), G_ROW(2),
};
static uint8_t const vc_m[] = { FP_IS(0), 0, 1, FP_IS(0), NO, 3, 4, 7, NO, 2, FP_IS(0) };
static fv_ans_t const vc_a[] = { { "u min", "Least speed at the bottom", "", 8 } };
static fv_look_t const vc_look = {
    "Something that goes round in a circle that stands upright, on a string or in a bowl.", "Energy gives the speed, F=ma towards the centre the tension.",
    "A 0.2 kg ball on a 0.8 m string is hit at 7 m/s at the lowest point. Find the tension at the top.", LOOK(vc_r, vc_a), DRAWN(vc_m, vc_d)
};
static fv_row_t const vo_r[] = {
    { 0, FV_LETTER, "Mass", "m", "In kilograms, or the weight under More", NULL, "M" }, { 1, 0, "Radius", "r", "Of the sphere" },
    { 3, 0, "Speed at the top", "u", "From rest: 0" }, { 4, 0, "Angle from the top", TH, "From the upward vertical" },
    { 6, 0, "Speed there", "v", "At that angle" }, { 7, 0, "Reaction there", "R", "It leaves the surface: 0" }, { 5, 0, "Height below the top", "h", "At that angle" },
    W_ROW(8), G_ROW(2),
};
static uint8_t const vo_m[] = { FP_IS(2), 0, 1, FP_IS(4), NO, 3, 4, 7, NO, 2, FP_IS(3) };
static fv_look_t const vo_look = {
    "Something that slides down the outside of a smooth sphere from its top.", "It leaves the surface where the reaction is 0.",
    "A particle slides from rest from the top of a smooth sphere of radius 2 m. Where does it leave?", LOOK_ROWS(vo_r), DRAWN(vo_m, vc_d)
};

#define PART(m, x, y, s, i, none, at) { i, 0, m, "m" s, "Or its area. Cut away: negative", none }, { i + 1, 0, x, "x" s, "Of its own centre of mass", at }, \
    { i + 2, 0, y, "y" s, "Of its own centre of mass", at }
static fv_row_t const com_r[] = {
    PART("Mass of part 1", "Part 1, x", "Part 1, y", S1, 0, NULL, NULL), PART("Mass of part 2", "Part 2, x", "Part 2, y", S2, 3, NULL, NULL),
    PART("Mass of part 3", "Part 3, x", "Part 3, y", S3, 6, "none", "0"),
    { 9, 0, "Whole shape, x", "\xc2", "Its centre of mass" }, { 10, 0, "Whole shape, y", "\xc3", "Its centre of mass" },
};
static fv_look_t const com_look = {
    "The centre of mass of two or three parts whose own centres are known.", "Total mass \xa9 its x is the sum of each mass \xa9 its own x. Any value can be the one to find.",
    "2 kg at (1,2) and 3 kg at (6,2): where is the centre of mass?", LOOK_ROWS(com_r)
};

/* V210LOOKALL: the forms that are drawn as before have only What Is This? (TOOLS on the Formula Solver's lists); the last: Free Body, which is no form */
static fv_look_t const
    nx_look = { "A normally distributed variable: find a value, its probability, the mean or the standard deviation.",
        "The question gives X ~ N(\xe6\x4b, \xe6\x6a\xc2) and asks for one of the four.", "X ~ N(100, 15\xc2). Find P(X < 120)." },
    nms_look = { "The mean and the standard deviation from two probabilities.", "Both are unknown and two facts about X are given.",
        "P(X < 20) = 0.1 and P(X < 50) = 0.8" },
    ap_look = { "A sequence that goes up or down by the same amount each time, and its sum.", "The question says arithmetic, or common difference.",
        "First term 5, difference 3: the sum of 20 terms" },
    gp_look = { "A sequence multiplied by the same number each time, and its sum.", "The question says geometric, or common ratio.",
        "First term 8, ratio 0.5: the sum to infinity" },
    arc_look = { "Arc length and sector area from a radius and an angle in radians.", "A sector, an arc or a perimeter is asked about.",
        "Radius 6, angle 1.2 radians: the arc and the area" },
    free_look = { "A drawing of the forces on one body.", "Draw and label the forces, or a force diagram.", "A box pulled along a rough floor" };

fv_look_t const *xl_formula(int which)
{
    static fv_look_t const *const of[XF_NFORMS + 1] = {
        [11] = &nx_look, [12] = &nms_look, [13] = &ap_look, [14] = &gp_look, [16] = &arc_look, [XF_NFORMS] = &free_look,
        [1] = &proj_look, [2] = &up_look, [3] = &down_look, [4] = &beam_look, [5] = &col_look, [6] = &energy_look, [7] = &power_look, [8] = &circ_look, [9] = &elastic_look,
        [10] = &shm_look, [17] = &obl_look, [18] = &wall_look, [19] = &wup_look, [20] = &wdown_look, [21] = &vc_look, [22] = &vo_look, [23] = &com_look,
    };
    return of[which] ? of[which] : lk_formula(which);
}
