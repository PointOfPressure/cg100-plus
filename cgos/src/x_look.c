/* V210FORMLOOK: the rows, the sentences and the drawings of A-level Mechanics' question types (x_look.h). How to write one: docs/FORMS.md */
#include "x_look.h"
#include "x_solve.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>


//--- Forces on a Slope --------------------------------------------------------------------

enum { SL_T, SL_M, SL_G, SL_Q, SL_P, SL_A, SL_R, SL_F, SL_B, SL_W, SL_MOVE, SL_ACC };
static fv_row_t const slope_r[] = {
    { SL_T, 0, "Slope angle", TH, "From the horizontal. Empty: the ground is flat", "flat", NULL, "Taken as flat ground (no angle given)" },
    { SL_M, FV_LETTER, "Mass", "m", "Not given: leave empty, or type its letter", NULL, "M" },
    { SL_Q, 0, "Coeff. of friction", MU, "0 for smooth. Not given and not asked for: leave empty", "smooth", "0", "Taken as smooth (no friction given)" },
    { SL_F, 0, "Friction", "F", "In newtons, if it is given: a resistance too" },
    { SL_P, 0, "Pull up the slope", "P", "A pull or push along the slope. None: leave empty", "none" },
    { SL_A, 0, "Acceleration", "a", "0: still, or steady. " WAY_KEYS, NULL, NULL, NULL, way_slope },
    { SL_R, 0, "Normal reaction", "R", "The push of the slope on it, at a right angle to it" },
    { SL_W, FV_MORE, "Weight", "W", "In newtons, if the question gives it in place of the mass" },
    { SL_B, FV_MORE, "Angle of the pull", AL, "Between P and the slope. Along the slope: leave empty", "0" },
    { SL_G, FV_MORE, "Gravity", "g", "9.8, unless the question says 10 or 9.81" },
    { SL_MOVE, FV_MORE, "It moves", "", "Friction acts the other way. From rest: it is found" },
    ROW_ACC(SL_ACC),
};
static fv_ans_t const slope_a[] = {
    { "\xce\xbc", "Coeff. of friction", MU, SL_Q }, { "At rest: a", "Acceleration", "a", SL_A },
};
static void slope_d(fp_t const *p)
{
    double const t = fp_num(SL_T, 30), a = fp_num(SL_A, 0), P = fp_num(SL_P, 0), fr = fp_num(SL_F, 0);
    bool const flat = (fp_has(SL_T) && t == 0) || fp_gone(SL_T);      /* (typed, or what an empty one was taken as) */
    double const an = flat ? 0 : clamp(t, 12, 46);
    fp_slope_t const k = fp_slope(an, 0, flat ? p->h * .58 : p->h, p->w);
    double const len = k.len, half = clamp(p->w / 11, 9, 13);
    double x, y, ex, ey;
    if(!flat) {
        fp_line(0, p->h, p->w, p->h, FP_NONE);
        double const r = clamp(len * .24, 22, 34);
        fp_arc(0, p->h, r, 0, an, SL_T);
        fp_row(cos(an * PI_ / 360) * (r + 3), p->h - sin(an * PI_ / 360) * (r + 3), FP_E, SL_T);
    }
    double const s = len * .62;
    fp_block(&k, s, half, SL_M, &x, &y);
    fp_row(x, y, FP_IN, SL_M);
    double const reach = clamp(p->h * .3, 26, 44);
    /* the weight straight down, the reaction out of the slope */
    fp_push(&k, x, y, -90 - an, half + (flat ? 0 : 3), reach + half, SL_W, &ex, &ey);
    if(fp_has(SL_W)) fp_row(ex, ey, FP_E, SL_W);
    else fp_label(ex, ey, FP_E, "mg", NULL, SL_W);
    fp_push(&k, x, y, 90, half, reach + half, SL_R, &ex, &ey);
    fp_row(ex, ey, FP_NW, SL_R);
    /* the pull up the slope; friction against the motion */
    bool const pull = !fp_gone(SL_P) && !(fp_has(SL_P) && P == 0);
    double const lift = clamp(fp_num(SL_B, 0), 0, 60);
    if(pull) {
        fp_push(&k, x, y, lift, half + 1, half + reach, SL_P, &ex, &ey);
        fp_row(ex, ey, FP_N, SL_P);
        if(lift > 0) fp_label(ex, ey, FP_SE, fp_text(SL_B), AL, SL_B);
    }
    bool const rough = !(p->answer && fr == 0) && !(fp_has(SL_Q) && fp_num(SL_Q, 1) == 0) && !(fp_gone(SL_Q) && !fp_has(SL_F));
    if(rough) {
        int const m = fp_pick(SL_MOVE);
        bool const up = m == 1 || (m == 0 && (a > 0 || (a == 0 && fp_has(SL_P) && P > 0)));     /* it goes up: friction down */
        bool const down = up || (pull && !fp_has(SL_A) && m != 2 && !p->answer);
        if(pull && !down) fp_on(&k, s, 4, &x, &y);          /* (beside the pull: along the slope's surface) */
        fp_push(&k, x, y, down ? 180 : 0, half + 1, half + reach * .8, SL_F, &ex, &ey);
        fp_row(ex, ey, down ? FP_W : FP_S, SL_F);
    }
    /* the way it speeds up: over the foot of the slope */
    if(a != 0) {
        double x0, y0, x1, y1, u = 2 * half + 16;
        fp_on(&k, a > 0 ? 6 : 40, u, &x0, &y0);
        fp_on(&k, a > 0 ? 40 : 6, u, &x1, &y1);
        fp_arrow(x0, y0, x1, y1, SL_A);
        fp_row((x0 + x1) / 2, (y0 + y1) / 2, FP_NW, SL_A);
    }
}
static fv_look_t const slope_look = {
    "One object on a slope or on flat ground, with a pull, friction and gravity.",
    "For a block, a crate, a sledge or a car on rough or smooth ground.",
    "A 5 kg box is pulled up a rough slope of 30" DEG ". Find its acceleration.",
    LOOK(slope_r, slope_a), .draw = slope_d
};

//--- Constant Acceleration ----------------------------------------------------------------

static fv_row_t const suvat_r[] = {
    { 0, 0, "Displacement", "s", "How far from the start. Behind or below it: a minus" },
    { 1, 0, "Start velocity", "u", "0 from rest, or dropped" },
    { 2, 0, "End velocity", "v", "0 if it stops, or at the highest point" },
    { 3, 0, "Acceleration", "a", "Slowing down, or thrown up: a minus, so -9.8" },
    { 4, 0, "Time", "t", "In seconds: 1 minute is 60" },
    ROW_ACC(5),
};
static void suvat_d(fp_t const *p)
{
    double const y = p->h * .62, x0 = 2, x1 = p->w - 2, m = p->w / 2;
    double const u = fp_num(1, 1), v = fp_num(2, 1), a = fp_num(3, 1), L = clamp(p->w * .28, 28, 44);
    fp_line(x0, y, x1, y, FP_NONE);
    fp_dot(x0, y, FP_NONE);
    fp_dot(x1, y, FP_NONE);
    /* the velocities over the two ends, the way they go */
    if(u != 0) fp_arrow(u > 0 ? x0 : x0 + L, y - 14, u > 0 ? x0 + L : x0, y - 14, 1);
    fp_row(x0 + L / 2, y - 14, FP_N, 1);
    if(v != 0) fp_arrow(v > 0 ? x1 - L : x1, y - 14, v > 0 ? x1 : x1 - L, y - 14, 2);
    fp_row(x1 - L / 2, y - 14, FP_N, 2);
    double const ya = y - 48;
    if(a != 0) {
        double const x = a > 0 ? m - 22 : m + 22, w = a > 0 ? 44 : -44;
        fp_arrow(x, ya, x + w, ya, 3);
        fp_arrow(x, ya, x + w - (a > 0 ? 7 : -7), ya, 3);
    }
    fp_row(m, ya, FP_N, 3);
    fp_row(m, y - 4, FP_N, 4);
    fp_measure(x0, y + 14, x1, y + 14, 0);
    fp_row(m, y + 14, FP_S, 0);
}
static fv_look_t const suvat_look = {
    "Moving in a straight line with an acceleration that doesn't change.",
    "Three of the five are given: it finds the other two. For a car, a train, or a ball going straight up or down.",
    "A car starts at 5 m/s and speeds up by 2 m/s" SQ " for 6 s. How far does it go?",
    LOOK_ROWS(suvat_r), .draw = suvat_d
};

//--- Moments ------------------------------------------------------------------------------

enum { MO_AS, MO_L, MO_M, MO_S1, MO_S2, MO_W1, MO_X1, MO_W2, MO_X2, MO_R1, MO_R2, MO_G };
static fv_row_t const moment_r[] = {
    { MO_L, 0, "Length of the beam", "L", "From end to end" },
    { MO_M, 0, "Beam's mass|Beam's weight", "M|W", "Uniform: it acts at the middle. A light beam: leave empty", "light", "0", "Taken as a light beam (no mass given)", .unit = "kg|N", .with = 1 << MO_W1 | 1 << MO_W2 },
    { MO_S1, 0, "Support 1, from left", "a", "A pivot, a string or a rope. At the left end: 0", .unit = "m" },
    { MO_S2, 0, "Support 2, from right", "b", "At the right end: 0. Only one support: leave empty", "none", .unit = "m" },
    { MO_W1, 0, "Load 1, its mass|Load 1, its weight", "m" S1 "|W" S1, "A person or an object on the beam", "none", .unit = "kg|N" },
    { MO_X1, 0, "Load 1, from left", "c", "How far along the beam it is", .unit = "m" },
    { MO_W2, 0, "Load 2, its mass|Load 2, its weight", "m" S2 "|W" S2, "A second one. None: leave empty", "none", .unit = "kg|N" },
    { MO_X2, 0, "Load 2, from left", "d", "How far along the beam it is", .unit = "m" },
    { MO_R1, 0, "Reaction at support 1", "R" S1, "Or a string's tension. About to tilt over the other: 0" },
    { MO_R2, 0, "Reaction at support 2", "R" S2, "Or a string's tension. About to tilt over the other: 0" },
    { MO_AS, FV_MORE, "Given as", "", "Masses in kg, or weights in newtons" },
    { MO_G, FV_MORE, "Gravity", "g", "9.8, or as the question says. In terms of g too" },
    ROW_ACC(12),
};
static fv_ans_t const moment_a[] = {
    { "Mass", "Beam's mass", "M", MO_M }, { "W", "Beam's weight", "W", MO_M },
    { "W" S1, "Load 1's weight", "W" S1, MO_W1 }, { "W" S2, "Load 2's weight", "W" S2, MO_W2 }, { "Load 1 mass", "Load 1's mass", "m" S1, MO_W1 }, { "Load 2 mass", "Load 2's mass", "m" S2, MO_W2 },
};
static void moment_d(fp_t const *p)
{
    double const y = p->h * .5, L = fp_num(MO_L, 0), len = L > 0 ? L : 4, k = p->w / len, up = clamp(p->h * .3, 24, 42);
    double const s1 = clamp(fp_num(MO_S1, len * .15), 0, len) * k, s2 = clamp(len - fp_num(MO_S2, len * .2), 0, len) * k;
    double const l1 = clamp(fp_num(MO_X1, len * .32), 0, len) * k, l2 = clamp(fp_num(MO_X2, len * .7), 0, len) * k;
    fp_line(0, y, p->w, y, MO_L);
    fp_line(0, y + 1, p->w, y + 1, MO_L);
    bool const two = !fp_gone(MO_S2) || fp_has(MO_R2);
    bool const one = !fp_gone(MO_S1) || fp_has(MO_R1) || !two;
    for(int i = !one; i < 1 + two; i++) {
        double const x = i ? s2 : s1;
        int const at = i ? MO_S2 : MO_S1, r = i ? MO_R2 : MO_R1;
        fp_line(x, y + 2, x - 5, y + 10, at);
        fp_line(x, y + 2, x + 5, y + 10, at);
        fp_line(x - 5, y + 10, x + 5, y + 10, at);
        if(!(fp_has(r) && fp_num(r, 1) == 0)) fp_arrow(x, y - 1, x, y - up, r);
        fp_row(x, y - up, FP_N, r);
    }
    #define NONE_OF(i) (fp_gone(i) || (fp_has(i) && fp_num(i, 1) == 0))
    if(!NONE_OF(MO_M)) { fp_arrow(p->w / 2, y + 2, p->w / 2, y + up, MO_M); fp_row(p->w / 2, y + up, FP_S, MO_M); }
    if(!NONE_OF(MO_W1)) { fp_arrow(l1, y + 2, l1, y + up, MO_W1); fp_row(l1, y + up, FP_S, MO_W1); }
    if(!NONE_OF(MO_W2) && (fp_has(MO_W2) || !p->answer)) { fp_arrow(l2, y + 2, l2, y + up, MO_W2); fp_row(l2, y + up, FP_S, MO_W2); }
    /* the distance of the lit row, under it all */
    double const yd = p->h;
    fp_lit(true);
    fp_measure(0, yd, p->w, yd, MO_L); fp_row(p->w / 2, yd, FP_S, MO_L);
    if(s1 > 4) { fp_measure(0, yd, s1, yd, MO_S1); fp_row(s1 / 2, yd, FP_S, MO_S1); }
    if(s2 < p->w - 4) { fp_measure(s2, yd, p->w, yd, MO_S2); fp_row((s2 + p->w) / 2, yd, FP_S, MO_S2); }
    if(l1 > 4) { fp_measure(0, yd, l1, yd, MO_X1); fp_row(l1 / 2, yd, FP_S, MO_X1); }
    if(l2 > 4) { fp_measure(0, yd, l2, yd, MO_X2); fp_row(l2 / 2, yd, FP_S, MO_X2); }
    fp_lit(false);
}
static fv_look_t const moment_look = {
    "A level beam, rod or plank that balances on one or two supports or strings.",
    "Finds the reactions or tensions, a mass, or how far along something is. About to tilt: the other reaction is 0.",
    "A 4 m plank of mass 20 kg rests on its two ends. A child of 30 kg stands 1 m from the left end.",
    LOOK(moment_r, moment_a), .draw = moment_d
};

//--- Projectile ---------------------------------------------------------------------------

enum { PJ_U, PJ_T, PJ_X, PJ_Y, PJ_H0, PJ_G, PJ_TIME, PJ_R, PJ_H, PJ_V, PJ_LAND, PJ_AT, PJ_RUN, PJ_ATH };
static fv_way_t way_level = { "above the horizontal", "above", "below the horizontal", "below" }, way_height = { "above the landing place", "higher", "below the landing place", "lower" };
static fv_row_t const proj_r[] = {
    { PJ_U, 0, "Launch speed", "U", "How fast it starts" },
    { PJ_T, 0, "Launch angle", TH, "Thrown level: 0. " WAY_KEYS, .way = way_level },
    { PJ_H0, 0, "Start height", "h", "Above where it lands. The same height: leave empty", "0", .way = way_height },
    { PJ_TIME, 0, "Time in the air", "t", "Until it lands" },
    { PJ_R, 0, "Horizontal range", "R", "How far across it lands" },
    { PJ_H, 0, "Greatest height", "H", "Above the place where it lands" },
    { PJ_V, 0, "Landing speed", "V", "How fast it hits the ground" },
    { PJ_AT, FV_MORE, "Where it is at time", "t" S1, "A time on the way: finds the place and the speed then", .unit = "s" },
    { PJ_ATH, FV_MORE, "Speed at the height", "y", "A height on the way: finds the speed there", .unit = "m" },
    { PJ_LAND, FV_MORE, "Caught at a height", "k", "Above the ground, when it doesn't come down to it" },
    { PJ_X, FV_MORE, "Speed across", "", "In place of U and " TH ": the i part, or the top number" },
    { PJ_Y, FV_MORE, "Speed up", "", "In place of U and " TH ": the j part, or the bottom number", .way = way_up },
    { PJ_RUN, FV_MORE, "Catcher starts at time", "", "Someone runs from rest to catch it: when they set off", .unit = "s" },
    { PJ_G, FV_MORE, "Gravity", "g", "9.8, unless the question says 10 or 9.81" },
    ROW_ACC(14),
};
static fv_ans_t const proj_a[] = {
    { "Start speed U", "Launch speed", "U", PJ_U }, { "Across", "Across from the start", "x", FP_NONE }, { "Across m/s", "Speed across", "", PJ_X }, { "Height", "Height then", "y", FP_NONE },
    { "Speed", "Speed then", "v", FP_NONE }, { "Catcher's a", "Catcher's acceleration", "a", FP_NONE }, { "Up", "Speed up at the start", "", PJ_Y },
};
static void proj_d(fp_t const *p)
{
    double g = fp_num(PJ_G, 9.8), t = fp_num(PJ_T, 45), h = fp_num(PJ_H0, 0), U = fp_num(PJ_U, 0), ux = fp_num(PJ_X, NAN), uy = fp_num(PJ_Y, NAN);
    if((!isnan(ux) && !isnan(uy)) || ((!isnan(ux) || !isnan(uy)) && !(U > 0))) { ux = isnan(ux) ? 0 : ux; uy = isnan(uy) ? 0 : uy; U = hypot(ux, uy); t = atan2(uy, ux) * 180 / PI_; }
    if(!(g > 0)) g = 9.8;
    if(t > 85) t = 85;
    if(t < -80) t = -80;
    bool const low = fp_has(PJ_H0) && h > 0;
    if(!(U > 0)) { U = 10; h = low ? 5 : h < 0 ? -2 : 0; }
    if(t <= 0 && !(h > 0)) h = U * U / g / 3;       /* (it must fall from somewhere) */
    double c = U * cos(t * PI_ / 180), s = U * sin(t * PI_ / 180), D = s * s + 2 * g * h;
    if(D < 0) { h = -s * s / (2 * g) * .7; D = s * s + 2 * g * h; }
    double const T = (s + sqrt(D)) / g, R = c * T, top = s > 0 ? h + s * s / (2 * g) : h > 0 ? h : 0;
    /* true to scale, but a flat flight half as high as the room: its labels need it */
    double const kx = (p->w - 6) / R, ky = (p->h - 26) / (top > 0 ? top : 1), kh = kx < ky ? kx : ky, k = fmax(kh, ky * .55);
    double const x0 = (p->w - R * kh) / 2, y0 = p->h - 16;      /* the ground it lands on */
    t = atan2(s * k, c * kh) * 180 / PI_;
    fp_line(0, y0, p->w, y0, FP_NONE);
    double const ys = y0 - h * k;
    if(h > 0) { fp_line(x0, y0, x0, ys, PJ_H0); fp_row(x0, (y0 + ys) / 2, FP_W, PJ_H0); }
    if(h < 0) { fp_line(0, ys, x0, ys, FP_NONE); fp_line(x0, ys, x0, y0, PJ_H0); fp_row(x0, (y0 + ys) / 2, FP_E, PJ_H0); }
    double px = x0, py = ys;
    for(int i = 1; i <= 18; i++) {
        double const q = T * i / 18, x = x0 + c * q * kh, y = y0 - (h + s * q - g * q * q / 2) * k;
        fp_line(px, py, x, y, PJ_TIME);
        px = x; py = y;
    }
    /* the start: its speed along the curve, and the angle */
    double const L = clamp(p->w * .3, 30, 46), r = 18, a = t * PI_ / 180;
    fp_arrow(x0, ys, x0 + L * cos(a), ys - L * sin(a), PJ_U);
    fp_row(x0 + L * cos(a), ys - L * sin(a), FP_NW, PJ_U);
    if(fabs(t) > 8) {
        if(h != 0 || t < 0) fp_dash(x0, ys, x0 + r + 14, ys, FP_NONE);
        fp_arc(x0, ys, r, t > 0 ? 0 : t, t > 0 ? t : 0, PJ_T);
        fp_row(x0 + (r + 1) * cos(a / 2), ys - (r + 1) * sin(a / 2), FP_E, PJ_T);
    }
    if(s > 0) {
        double const xt = x0 + c * s / g * kh, yt = y0 - top * k;
        fp_dash(xt, yt, xt, y0, PJ_H);
        fp_row(xt, (yt + y0) / 2, FP_E, PJ_H);
    }
    fp_measure(x0, y0 + 8, x0 + R * kh, y0 + 8, PJ_R);
    fp_row(x0 + R * kh / 2, y0 + 8, FP_S, PJ_R);
    double const vx = c * kh, vy = (s - g * T) * k, V = hypot(vx, vy), q = 22;
    fp_arrow(x0 + R * kh - q * vx / V, y0 + q * vy / V, x0 + R * kh, y0, PJ_V);
    fp_row(x0 + R * kh - q * vx / V, y0 + q * vy / V, FP_E, PJ_V);
    fp_row(x0 + R * kh * .72, y0 - (h + s * T * .72 - g * T * T * .2592) * k, FP_NE, PJ_TIME);
}
static fv_look_t const proj_look = {
    "Something thrown, hit or fired that then moves only under gravity.",
    "Give what the question gives: the rest of the flight is found. Thrown level, or from a cliff, too.",
    "A ball is kicked at 20 m/s at 35" DEG " above the ground. How far away does it land?",
    LOOK(proj_r, proj_a), .draw = proj_d
};

//--- Variable Acceleration ----------------------------------------------------------------

static fv_row_t const varacc_r[] = {
    { 0, 0, "The question gives", "", "What its formula in t is for" },
    { 1, 0, "Formula in t", "s|v|a", "For t: the key x," TH ",T. With i and j: the i part" },
    { 2, 0, "j part of it", "", "Only with vectors i and j. In a straight line: leave empty", "none" },
    { 8, 0, "Find it at time", "t", "The time the question asks about", .unit = "s" },
    { 4, 0, "Velocity at the start", "", "For the +c. At rest: 0. With i and j: the i part", .unit = "m/s" },
    { 6, 0, "Place at the start", "", "For the +c. At the origin O: 0. With i and j: the i part", .unit = "m" },
    { 5, FV_MORE, "Start velocity (j part)", "", "Only with vectors i and j", .unit = "m/s" },
    { 7, FV_MORE, "Start place (j part)", "", "Only with vectors i and j", .unit = "m" },
    { 3, FV_MORE, "The start is at time", "", "When the start values are of another time than t=0", "0", .unit = "s" },
    { 9, FV_FORLET, "Also given", "", "A value at a time: finds a letter such as k, or the time" },
    { 10, FV_FORLET, "Its value", "", "What it is at that time" },
    { 11, FV_FORLET, "At the time", "", "The time of that value. To find it: leave empty", .unit = "s" },
    ROW_ACC(12),
};
static fv_ans_t const varacc_a[] = {
    { "s", "Displacement", "s", FP_NONE }, { "v", "Velocity", "v", FP_NONE }, { "a", "Acceleration", "a", FP_NONE }, { "Speed", "Speed then", "", FP_NONE },
    { "|v|", "Speed", "", FP_NONE }, { "|a|", "Size of the acceleration", "", FP_NONE }, { "At rest: t", "At rest at time", "t", FP_NONE }, { "Least v: t", "Slowest at time", "t", FP_NONE }, { "Greatest v: t", "Fastest at time", "t", FP_NONE }, { "then v", "Velocity then", "v", FP_NONE },
    { "Distance", "Distance moved", "", FP_NONE }, { "At O: t", "Back at O at time", "t", FP_NONE },
};
static fv_look_t const varacc_look = {
    "Moving in a way that a formula in t gives: s, v or a.",
    "Differentiates to go from s to v to a, integrates to go back, and finds when it is at rest.",
    "A particle has v=3t" SQ "-12t. When is it at rest?",
    LOOK(varacc_r, varacc_a)
};

//--- Forces as vectors --------------------------------------------------------------------

#define FORCE(x, y, s, i) { i, 0, x, "F" s, "In newtons. Not given and asked for: type a letter", "none", .unit = "N" }, \
    { i + 1, 0, y, "", "In newtons. Empty: 0|From north, clockwise|From i, anticlockwise", "0", .unit = "N|" DEG "|" DEG }
static fv_row_t const fma_r[] = {
    { 0, 0, "Given as", "", "How the question has the forces" },
    FORCE("Force 1, i part|Force 1, size|Force 1, size", "Force 1, j part|Force 1, bearing|Force 1, angle", S1, 1),
    FORCE("Force 2, i part|Force 2, size|Force 2, size", "Force 2, j part|Force 2, bearing|Force 2, angle", S2, 3),
    FORCE("Force 3, i part|Force 3, size|Force 3, size", "Force 3, j part|Force 3, bearing|Force 3, angle", S3, 5),
    { 7, 0, "Mass", "m", "For the acceleration. None asked for: leave empty", .unit = "kg" },
    { 8, 0, "Acceleration, i part", "a", "Only if it is given. In equilibrium: 0", .unit = MS2 },
    { 9, 0, "Acceleration, j part", "", "Only if it is given. In equilibrium: 0", .unit = MS2 },
    { 12, FV_MORE, "Time", "t", "For the velocity after it", .unit = "s" },
    { 10, FV_MORE, "Start velocity (i part)", "u", "From rest: leave empty", "0", .unit = "m/s" },
    { 11, FV_MORE, "Start velocity (j part)", "", "From rest: leave empty", "0", .unit = "m/s" },
    ROW_ACC(13),
};
static fv_ans_t const fma_a[] = {
    { "R", "Resultant force", "R", 200 }, { "|R|", "Its size", "", FP_NONE }, { "a", "Acceleration", "a", FP_NONE }, { "|a|", "Its size", "", FP_NONE },
    { "v", "Velocity then", "v", FP_NONE }, { "Speed", "Speed then", "", FP_NONE }, { "Bearing", "Bearing of the resultant", "", FP_NONE }, { "Its bearing", "Its bearing", "", FP_NONE },
    { "F=-R", "Force that balances them", "", FP_NONE }, { "F=\x87R", "Force that balances them", "", FP_NONE }, { "* i", "Its direction", "", FP_NONE }, { "* -i", "Its direction", "", FP_NONE }, { "* \x87i", "Its direction", "", FP_NONE },
};
void xl_arrows(fp_t const *p, double const (*v)[2], int n, int const *part, char const *const *name)
{
    double x0 = 0, x1 = 0, y0 = 0, y1 = 0;
    for(int i = 0; i < n; i++) { x0 = fmin(x0, v[i][0]); x1 = fmax(x1, v[i][0]); y0 = fmin(y0, v[i][1]); y1 = fmax(y1, v[i][1]); }
    double const sx = fmax(x1 - x0, 1e-9), sy = fmax(y1 - y0, 1e-9), k = fmin(fmin(p->w / sx, p->h / sy), 1e9);
    double const ox = (p->w - (x0 + x1) * k) / 2, oy = (p->h + (y0 + y1) * k) / 2;
    fp_dot(ox, oy, FP_NONE);
    for(int i = 0; i < n; i++) {
        double const ex = ox + v[i][0] * k, ey = oy - v[i][1] * k, a = atan2(v[i][1], v[i][0]) * 180 / PI_;
        if(hypot(ex - ox, ey - oy) < 10) continue;
        fp_arrow(ox, oy, ex, ey, part[i]);
        fp_label(ex, ey, a > 60 && a < 120 ? FP_N : a < -60 && a > -120 ? FP_S : fabs(a) <= 60 ? FP_E : FP_W, name[i], NULL, part[i]);
    }
}
static void fma_d(fp_t const *p)
{
    static double const like[3][2] = { { 3, 1.5 }, { -1, 2.5 }, { .5, -2.5 } };
    double v[4][2];
    int part[4], n = 0;
    char const *name[4];
    int const how = fp_pick(0);
    bool any = false;
    for(int i = 0; i < 3; i++) any |= fp_has(1 + 2 * i) || fp_has(2 + 2 * i);
    for(int i = 0; i < 3; i++) {
        double a = fp_num(1 + 2 * i, any ? 0 : like[i][0]), b = fp_num(2 + 2 * i, any ? 0 : like[i][1]);
        if(how && any) { double const s = a, w = (how == 1 ? 90 - b : b) * PI_ / 180; a = s * cos(w); b = s * sin(w); }
        if(a == 0 && b == 0) continue;
        v[n][0] = a; v[n][1] = b;
        part[n] = 1 + 2 * i;
        name[n] = fv_sym(p->f, 1 + 2 * i);
        n++;
    }
    /* what they come to */
    double X = 0, Y = 0;
    for(int i = 0; i < n; i++) { X += v[i][0]; Y += v[i][1]; }
    if(any && n > 1 && hypot(X, Y) > 1e-9) { v[n][0] = X; v[n][1] = Y; part[n] = 200; name[n++] = "R"; }
    if(n) xl_arrows(p, v, n, part, name);
}
static fv_look_t const fma_look = {
    "Two or three forces given with i and j, or as sizes and directions.",
    "Adds them up for the resultant, then the acceleration from F=ma, or finds a letter in them.",
    "Forces (3i+4j) N and (5i-2j) N act on a 2 kg particle. Find its acceleration.",
    LOOK(fma_r, fma_a), .draw = fma_d
};

//--- Connected particles ------------------------------------------------------------------

enum { CO_KIND, CO_M1, CO_M2, CO_A, CO_T, CO_Q, CO_D, CO_R1, CO_R2, CO_G, CO_PA, CO_S, CO_V, CO_ACC, CO_WAY, CO_AS };
#define CONN_ROWS \
    { CO_KIND, 0, "Set-up", "", "As the question's own drawing has it" }, \
    { CO_M1, 0, "Heavier mass|Mass on the table|Mass in front|Mass on the slope", "m" S1, "Not given: type its letter", .unit = "kg" }, \
    { CO_M2, 0, "Other mass|Hanging mass|Mass behind|Hanging mass", "m" S2, "Not given: type its letter", .unit = "kg" }, \
    { CO_S, 0, "Slope angle", TH, "From the horizontal. A flat road: leave empty", "flat", .unit = DEG, .only = 8 }, \
    { CO_Q, 0, "Coeff. of friction", MU, "0 for smooth. Not given and not asked for: leave empty", "smooth", NULL, "Taken as smooth (no friction given)", .only = 10 }, \
    { CO_D, 0, "Driving force", "D", "The engine's force, or the pull on the one in front", .unit = "N", .only = 4 }, \
    { CO_PA, 0, "Angle of the pull", AL, "Above the horizontal. Level: leave empty", "flat", .unit = DEG, .only = 4 }, \
    { CO_R1, 0, "Resistance in front", "R" S1, "None: leave empty", "none", .unit = "N", .only = 4 }, \
    { CO_R2, 0, "Resistance behind", "R" S2, "None: leave empty", "none", .unit = "N", .only = 4 }, \
    { CO_A, 0, "Acceleration", "a", "At a constant speed: 0. " WAY_KEYS, .way = way_speed, .unit = MS2 }, \
    { CO_T, 0, "Tension", "T", "In the string, the rope or the tow bar", .unit = "N" }, \
    { CO_V, FV_MORE, "String breaks at speed", "v", "Or it is cut or let go: what happens after", .unit = "m/s" }
static fv_row_t const conn_r[] = { CONN_ROWS, { CO_G, FV_MORE, "Gravity", "g", "9.8, or as the question says. In terms of g too" }, ROW_ACC(CO_ACC) };
static fv_row_t const conn_e[] = { CONN_ROWS, { CO_AS, FV_MORE, "Angle given as", "", "For tan " TH "=3/4: tan " TH ", and 3/4 as the slope angle" },
    { CO_WAY, FV_MORE, "It moves", "", "Which way the mass on the slope goes, if the question says" }, { CO_G, FV_MORE, "Gravity", "g", "9.8, or as the question says. In terms of g too" }, ROW_ACC(CO_ACC) };
static fv_ans_t const conn_a[] = {
    { "Pull ends: a", "When the pull ends", "a", FP_NONE, way_speed }, { "then T", "Tension then", "T", FP_NONE }, { "Stops after s", "Then it stops after", "s", FP_NONE }, { "Bar breaks: a", "Behind, once it breaks", "a", FP_NONE, way_speed },
    { "Front a", "In front, then", "a", FP_NONE, way_speed }, { "String breaks: a", "Once it breaks", "a", FP_NONE, way_speed },
};
static void conn_d(fp_t const *p)
{
    int const kind = fp_pick(CO_KIND);
    double const b = clamp(p->w / 12, 9, 12), r = 11;
    if(kind == 0) {
        double const x = p->w / 2, y = 16, h1 = p->h * .74, h2 = p->h * .55;
        fp_line(x - 26, 0, x + 26, 0, FP_NONE);
        fp_line(x, 0, x, y, FP_NONE);
        fp_arc(x, y, r, 0, 360, FP_NONE);
        fp_line(x + r, y, x + r, h1 - b, CO_T);
        fp_line(x - r, y, x - r, h2 - b, CO_T);
        box(x + r, h1, b, CO_M1); fp_row(x + r, h1, FP_IN, CO_M1);
        box(x - r, h2, b, CO_M2); fp_row(x - r, h2, FP_IN, CO_M2);
        fp_row(x + r, (y + h1) / 2 - 8, FP_E, CO_T);
        fp_arrow(x + r + b + 14, h1 - 14, x + r + b + 14, h1 + 14, CO_A);
        fp_row(x + r + b + 14, h1, FP_E, CO_A);
        return;
    }
    if(kind == 2) {
        double const y = p->h * .62, x2 = p->w * .2, x1 = p->w * .66, an = clamp(fp_num(CO_S, 0), 0, 30);
        (void)an;
        fp_ground(0, y + b, p->w, y + b);
        box(x2, y, b, CO_M2); fp_row(x2, y, FP_IN, CO_M2);
        box(x1, y, b, CO_M1); fp_row(x1, y, FP_IN, CO_M1);
        fp_line(x2 + b, y, x1 - b, y, CO_T); fp_row((x1 + x2) / 2, y, FP_N, CO_T);
        double const lift = clamp(fp_num(CO_PA, 0), 0, 60) * PI_ / 180, L = p->w * .34 - b - 2;
        fp_arrow(x1 + b, y, x1 + b + L * cos(lift), y - L * sin(lift), CO_D); fp_row(x1 + b + L * cos(lift), y - L * sin(lift), FP_N, CO_D);
        if(!fp_gone(CO_R1)) { fp_arrow(x1 - 2, y - b - 7, x1 - 26, y - b - 7, CO_R1); fp_row(x1 - 12, y - b - 7, FP_N, CO_R1); }
        if(!fp_gone(CO_R2)) { fp_arrow(x2 + 6, y - b - 7, x2 - 18, y - b - 7, CO_R2); fp_row(x2 - 6, y - b - 7, FP_N, CO_R2); }
        double const m = p->w / 2, s = fp_num(CO_A, 1) < 0 ? -1 : 1;
        if(!(fp_has(CO_A) && fp_num(CO_A, 1) == 0)) fp_arrow(m - 18 * s, y - b - 42, m + 18 * s, y - b - 42, CO_A);
        fp_row(m, y - b - 42, FP_N, CO_A);
        if(fp_has(CO_S) && fp_num(CO_S, 0) != 0) fp_label(p->w, y + b + 4, FP_SW, fp_text(CO_S), TH, CO_S);
        return;
    }
    /* on a table, or a slope: a pulley at its right end, m2 hanging */
    double const an = kind == 3 ? clamp(fp_num(CO_S, 30), 12, 40) : 0, w = p->w - 24;
    double px, py, x, y, base = kind == 3 ? p->h : p->h * .42, up = 2 * b;
    fp_slope_t const k = { 0, base, cos(an * PI_ / 180), sin(an * PI_ / 180), w / cos(an * PI_ / 180), 1 };
    fp_on(&k, k.len, 0, &px, &py);
    fp_line(0, base, px, py, FP_NONE);
    fp_line(px, py, px, p->h, FP_NONE);
    if(kind == 3) { fp_line(0, base, px, base, FP_NONE); fp_arc(0, base, 26, 0, an, CO_S); fp_row(29 * cos(an * PI_ / 360), base - 29 * sin(an * PI_ / 360), FP_E, CO_S); }
    double const s = k.len * (kind == 3 ? .5 : .32);
    fp_block(&k, s, b, CO_M1, &x, &y); fp_row(x, y, FP_IN, CO_M1);
    /* the pulley: the string leaves the block along the surface and hangs beside the edge */
    double cx, cy, sx, sy, r2 = 8;
    fp_on(&k, k.len + 3, b - r2, &cx, &cy);
    fp_arc(cx, cy, r2, 0, 360, FP_NONE);
    fp_on(&k, s + b, b, &sx, &sy);
    fp_line(sx, sy, cx - r2 * k.s, cy - r2 * k.c, CO_T);
    fp_row((sx + cx) / 2, (sy + cy) / 2 - r2, FP_N, CO_T);
    double const hy = kind == 3 ? cy + (p->h - cy) * .62 : p->h - b - 2;
    fp_line(cx + r2, cy, cx + r2, hy - b, CO_T);
    box(cx + r2, hy, b, CO_M2); fp_row(cx + r2, hy, FP_IN, CO_M2);
    (void)up;
    if(!fp_gone(CO_Q) && !(fp_has(CO_Q) && fp_num(CO_Q, 1) == 0)) {
        double ex, ey;
        fp_push(&k, x, y, 180, b + 1, b + 26, CO_Q, &ex, &ey);
        fp_label(ex, ey, FP_NW, "F", NULL, CO_Q);
    }
    double x0, y0, x1, y1;
    fp_on(&k, s - 14, 2 * b + 26, &x0, &y0); fp_on(&k, s + 18, 2 * b + 26, &x1, &y1);
    fp_arrow(x0, y0, x1, y1, CO_A);
    fp_row((x0 + x1) / 2, (y0 + y1) / 2, FP_NW, CO_A);
}
static fv_look_t const conn_look = {
    "Two objects joined by a string over a pulley, or by a rope or a tow bar.",
    "They move together with the same acceleration, and the string pulls both with the same tension.",
    "Masses of 5 kg and 3 kg hang from a string over a smooth pulley. Find the acceleration and the tension.",
    LOOK(conn_r, conn_a), .draw = conn_d
}, conn_edx = {
    "Two objects joined by a string over a pulley, or by a rope or a tow bar.",
    "They move together with the same acceleration, and the string pulls both with the same tension.",
    "Masses of 5 kg and 3 kg hang from a string over a smooth pulley. Find the acceleration and the tension.",
    LOOK(conn_e, conn_a), .draw = conn_d
};

//--- Velocity-time graph ------------------------------------------------------------------

/* "0,5,12": its numbers; how many (a letter stops it) */
static int list_of(int i, double *v, int most)
{
    char const *t = fp_text(i);
    int n = 0;
    while(t && *t && n < most) {
        char *e;
        bool const neg = *t == '\x87' || *t == '-';
        double const d = strtod(t + neg, &e);
        if(e == t + neg) break;
        v[n++] = neg ? -d : d;
        t = *e == ',' ? e + 1 : "";
    }
    return n;
}
static void vt_draw(fp_t const *p, int area)
{
    double t[9], v[9];
    int n = list_of(0, t, 9), m = list_of(1, v, 9);
    static double const lt[4] = { 0, 3, 8, 12 }, lv[4] = { 0, 5, 5, 0 };
    bool const mine = n >= 2 && m >= 2;
    if(m < n) n = m;
    if(!mine) { n = 4; memcpy(t, lt, sizeof lt); memcpy(v, lv, sizeof lv); }
    double hi = 0, lo = 0, end = t[n - 1] > t[0] ? t[n - 1] - t[0] : 1;
    for(int i = 0; i < n; i++) { hi = fmax(hi, v[i]); lo = fmin(lo, v[i]); }
    if(!(hi > lo)) hi = lo + 1;
    double const kx = (p->w - 14) / end, ky = (p->h - 16) / (hi - lo), y0 = 10 + hi * ky;
    fp_arrow(0, p->h, 0, 0, FP_NONE); fp_label(0, 0, FP_NE, "v", NULL, FP_NONE);
    fp_arrow(0, y0, p->w, y0, FP_NONE); fp_label(p->w, y0, FP_N, "t", NULL, FP_NONE);
    for(int i = 1; i < n; i++) fp_line((t[i - 1] - t[0]) * kx, y0 - v[i - 1] * ky, (t[i] - t[0]) * kx, y0 - v[i] * ky, 1);
    char b[16];
    for(int i = 1; i < n; i++) {
        double const x = (t[i] - t[0]) * kx, y = y0 - v[i] * ky;
        if(v[i] != 0) fp_dash(x, y0, x, y, 0);
        if(!mine) continue;
        snprintf(b, sizeof b, "%.4g", t[i]);
        fp_label(x, y0, v[i] < 0 ? FP_N : FP_S, b, NULL, 0);
        if(v[i] != 0 && !(i + 1 < n && v[i + 1] == v[i])) { snprintf(b, sizeof b, "%s%.4g", v[i] < 0 ? "\x87" : "", fabs(v[i])); fp_label(x, y, v[i] < 0 ? FP_S : FP_NE, b, NULL, 1); }
    }
    /* the area is the distance: seen while its row is lit */
    fp_lit(true);
    for(double x = 5; x < end * kx; x += 6) {
        double const at = t[0] + x / kx;
        int i = 1;
        while(i < n - 1 && t[i] < at) i++;
        double const w = t[i] > t[i - 1] ? v[i - 1] + (v[i] - v[i - 1]) * (at - t[i - 1]) / (t[i] - t[i - 1]) : v[i];
        if(fabs(w * ky) > 2) { fp_line(x, y0, x, y0 - w * ky, area); if(area == 2) fp_line(x, y0, x, y0 - w * ky, 3); }
    }
    fp_lit(false);
}
static void vt_d(fp_t const *p) { vt_draw(p, 2); }
static fv_row_t const vt_r[] = {
    { 0, 0, "Times of the corners", "t", "At each corner of the graph, commas between: 0,5,12", .unit = "s" },
    { 1, 0, "Velocities", "v", "At the same corners, commas between: 0,8,8", .unit = "m/s" },
    { 4, 0, "Find it at time", "", "A time asked about: the velocity and how far by then", "none", .unit = "s" },
    { 2, 0, "Distance", "", "If it is given: finds a letter in the two lists", .unit = "m" },
    { 3, 0, "Displacement", "", "If it is given: how far from the start it ends", .unit = "m" },
    ROW_ACC(5),
};
static fv_ans_t const vt_a[] = { { "Greatest", "Greatest acceleration", "", FP_NONE }, { "v", "Velocity then", "v", FP_NONE }, { "s", "How far by then", "s", FP_NONE } };
static fv_look_t const vt_look = {
    "A velocity-time graph made of straight lines.",
    "Type its corners. Slopes give the accelerations, the area under it gives how far it goes.",
    "A car speeds up from rest to 8 m/s in 5 s, then keeps that speed for 7 s. How far does it go?",
    LOOK(vt_r, vt_a), .draw = vt_d, .speaks = true         /* (Edexcel: how to sketch one) */
};
static fv_row_t const vt_g[] = {
    { 0, 0, "Times of the corners", "t", "At each corner of the graph, commas between: 0,5,12", .unit = "s" },
    { 1, 0, "Speeds", "v", "At the same corners, commas between: 0,8,8", .unit = "m/s" },
    { 2, 0, "Distance", "", "If it is given: finds a letter in the two lists", .unit = "m" },
    ROW_ACC(3),
};
static fv_look_t const vt_gcse = {
    "A speed-time graph made of straight lines.",
    "Type its corners. Slopes give the accelerations, the area under it gives the distance.",
    "A car speeds up from rest to 8 m/s in 5 s, then keeps that speed for 7 s. How far does it go?",
    LOOK(vt_g, vt_a), .draw = vt_d
};

//--- Motion with vectors ------------------------------------------------------------------

static fv_row_t const vmove_r[] = {
    { 0, 0, "Start position", "r" "\xe5\xd0", "As printed, 3i+4j, or (3,4). At the origin O: leave empty", "at O", .unit = "m" },
    { 1, 0, "Start velocity", "u", "From rest: 0. Constant all the way: type it here", .unit = "m/s" },
    { 2, 0, "Acceleration", "a", "At a constant velocity: leave empty", "none", .unit = MS2 },
    { 3, 0, "Time", "t", "Not given: the answer is in terms of t", "t", .unit = "s" },
    { 4, 0, "Position then", "r", "Where it is after that time", .unit = "m" },
    { 5, 0, "Velocity then", "v", "After that time. No time: finds the angle it has turned", .unit = "m/s" },
};
static fv_ans_t const vmove_a[] = {
    { "Speed", "Speed at the start", "", FP_NONE }, { "Speed then", "Speed then", "", FP_NONE }, { "Turns by", "It has turned by", "", FP_NONE },
    { "Angle of the paths", "Angle between the paths", "", FP_NONE }, { "Other speed", "The other speed", "", FP_NONE },
};
static void vmove_d(fp_t const *p)
{
    double const w = p->w, h = p->h, sx = w * .3, sy = h * .45, ex = w * .85, ey = h * .28;
    fp_arrow(0, h, w, h, FP_NONE); fp_label(w, h, FP_N, "i", NULL, FP_NONE);
    fp_arrow(0, h, 0, 0, FP_NONE); fp_label(0, 0, FP_E, "j", NULL, FP_NONE);
    fp_arrow(0, h, sx, sy, 0); fp_label(sx * .5, h - (h - sy) * .5, FP_NW, "r" "\xe5\xd0", NULL, 0);
    fp_arrow(0, h, ex, ey, 4); fp_label(ex * .6, h - (h - ey) * .6, FP_SE, "r", NULL, 4);
    fp_dot(sx, sy, FP_NONE); fp_dot(ex, ey, FP_NONE);
    fp_dash(sx, sy, ex, ey, 3); fp_row((sx + ex) / 2, (sy + ey) / 2, FP_S, 3);
    fp_arrow(sx, sy, sx + 28, sy - 26, 1); fp_label(sx + 28, sy - 26, FP_N, "u", NULL, 1);
    fp_arrow(ex, ey, ex + 6, ey - 28, 5); fp_label(ex + 6, ey - 28, FP_N, "v", NULL, 5);
}
static fv_look_t const vmove_look = {
    "Moving in a plane, with positions and velocities given as i and j.",
    "At a constant velocity, or with a constant acceleration: where it is and how fast after a time.",
    "A boat is at (2i+5j) km and moves at (3i-j) km/h. Where is it after 4 hours?",
    LOOK(vmove_r, vmove_a), .draw = vmove_d
};

//--- Two strings --------------------------------------------------------------------------

static fv_row_t const strings_r[] = {
    { 0, 0, "Given as", "", "What the question says of the strings" },
    { 1, 0, "Angle of string 1|Angle of string 1|Length of string 1", AL, "The left one", .unit = DEG "|" DEG "|m" },
    { 2, 0, "Angle of string 2|Angle of string 2|Length of string 2", "\xe6\x41", "The right one", .unit = DEG "|" DEG "|m" },
    { 3, 0, "Depth below the ceiling", "d", "How far down the object hangs", .unit = "m", .only = 4 },
    { 4, 0, "Mass", "m", "One of these four is enough: the others are found" },
    { 5, 0, "Weight", "W", "In newtons: 2g too" },
    { 6, 0, "Tension in string 1", "T" S1, "In newtons" },
    { 7, 0, "Tension in string 2", "T" S2, "In newtons" },
    ROW_ACC(8),
};
static fv_ans_t const strings_a[] = { { "Angle 1", "Angle of string 1", AL, 1 }, { "Angle 2", "Angle of string 2", "\xe6\x41", 2 } };
static void strings_d(fp_t const *p)
{
    int const how = fp_pick(0);
    double a = fp_num(1, how == 2 ? 3 : 40), b = fp_num(2, how == 2 ? 4 : 55);
    if(how == 2) { double const d = fp_num(3, 2); a = a > d && d > 0 ? asin(d / a) * 180 / PI_ : 45; b = b > d && d > 0 ? asin(d / b) * 180 / PI_ : 45; }
    if(how == 1) { a = 90 - a; b = 90 - b; }
    a = clamp(a, 18, 80); b = clamp(b, 18, 80);
    double const ta = tan(a * PI_ / 180), tb = tan(b * PI_ / 180), w = p->w, room = p->h - 46;
    double d = w / (1 / ta + 1 / tb), x0 = 0, x1 = w;
    if(d > room) { double const k = room / d; d = room; x0 = w * (1 - k) / 2; x1 = w - x0; }
    double const x = x0 + d / ta, y = 6 + d;
    fp_line(0, 6, w, 6, FP_NONE);
    for(double s = 6; s < w; s += 9) fp_line(s, 6, s + 4, 2, FP_NONE);
    fp_line(x0, 6, x, y, 6); fp_line(x1, 6, x, y, 7);
    fp_dot(x, y, FP_NONE);
    fp_row((x0 + x) / 2, (6 + y) / 2, FP_SW, 6);
    fp_row((x1 + x) / 2, (6 + y) / 2, FP_SE, 7);
    if(how == 0) {
        fp_arc(x0, 6, 17, -a, 0, 1); fp_row(x0 + 29 * cos(a * PI_ / 360), 6 + 29 * sin(a * PI_ / 360), FP_IN, 1);
        fp_arc(x1, 6, 17, 180, 180 + b, 2); fp_row(x1 - 29 * cos(b * PI_ / 360), 6 + 29 * sin(b * PI_ / 360), FP_IN, 2);
    }
    if(how == 1) {
        fp_dash(x, y, x, 6, FP_NONE);
        fp_arc(x, y, 24, 90, 180 - a, 1); fp_row(x - 26 * sin((90 - a) * PI_ / 360), y - 26 * cos((90 - a) * PI_ / 360), FP_NW, 1);
        fp_arc(x, y, 20, b, 90, 2); fp_row(x + 22 * sin((90 - b) * PI_ / 360), y - 22 * cos((90 - b) * PI_ / 360), FP_NE, 2);
    }
    if(how == 2) {
        fp_dash(x, y, x, 6, 3); fp_row(x, (y + 6) / 2, FP_E, 3);
        fp_lit(true);
        fp_line(x0, 6, x, y, 1); fp_row((x0 + x) / 2, (6 + y) / 2, FP_NE, 1);
        fp_line(x1, 6, x, y, 2); fp_row((x1 + x) / 2, (6 + y) / 2, FP_NW, 2);
        fp_lit(false);
    }
    fp_arrow(x, y + 3, x, y + 28, fp_has(4) && !fp_has(5) ? 4 : 5);
    fp_label(x, y + 28, FP_S, fp_has(5) ? fp_text(5) : fp_has(4) ? NULL : "W", "mg", fp_has(4) && !fp_has(5) ? 4 : 5);
}
static fv_look_t const strings_look = {
    "An object that hangs at rest from two strings.",
    "Finds both tensions from the weight, or the weight from a tension.",
    "A 3 kg lamp hangs from two strings at 30" DEG " and 60" DEG " to the ceiling. Find the tensions.",
    LOOK(strings_r, strings_a), .draw = strings_d
};

//--- Which type has which -----------------------------------------------------------------

fv_look_t const *xl_look(int t, int how)
{
    switch(t) {
    case XS_SUVAT: return &suvat_look;
    case XS_MOMENTS: return &moment_look;
    case XS_CONNECT: return how ? &conn_edx : &conn_look;
    case XS_VTGRAPH: return how == 2 ? &vt_gcse : &vt_look;
    case XS_VMOVE: return &vmove_look;
    case XS_STRINGS: return &strings_look;
    }
    if(how) return t == XS_P3VENN ? lk_stat(t) : NULL;   /* (both boards: its form is one with the rows added, x_eqx.c MORES) */
    switch(t) {
    case XS_SLOPE: return &slope_look;
    case XS_PROJ: return &proj_look;
    case XS_VARACC: return &varacc_look;
    case XS_FMA: return &fma_look;
    }
    fv_look_t const *k = lk_pure(t);
    return k ? k : lk_stat(t);
}
void xl_draw(int t, fp_t const *p)
{
    LATE(fview);
    xl_look(t, 0)->draw(p);
}
