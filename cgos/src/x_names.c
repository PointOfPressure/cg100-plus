/* V200CORE: what the menus and searches show of Question's solver while its part is closed or not installed (parts.h): the questions' names,
   the names and pictures of the types it adds to Equation and Distribution. Nothing here opens it. */
#include "os.h"
#include "readtext.h"
#include "x_eqx.h"
#include "x_solve.h"
#include "board.h"
#include "subject.h"
#include "parts.h"
#include "cs.h"
#include <gint/display.h>
#include <string.h>

/* With no part there are no questions: no list, no search has them */
int xs_shown(void) { return !PART_THERE(solve) ? 0 : maths_board()->edx ? XS_N : XS_NAPPROX; }
/* one tool for each job: where Edexcel's own does more of what 9MA0 asks, AQA's is not in its lists (a domain with <, the
   composite's value and range; two curves that meet, sets of values; AB, BC and AD with their lengths and the perimeter) */
int xs_kept(int t)
{
    return !maths_board()->edx ? t : t == XS_FUNC ? XS_EFUNC : t == XS_DISC ? XS_CROSS : t == XS_SHAPE ? XS_VECT : t;
}
bool xs_hidden(int t)
{
    if(!xs_shown() || xs_kept(t) != t || (t == XS_P3LDS && maths_board()->other_data)) return true;     /* (the cars are AQA's large data set: Edexcel's is in Database) */
    return t == XS_DISCR ? !dm_there() : XS_FURTHER(t) && t != XS_FDRV && !PART_THERE(furth);
}

/* V200SUBJ: whose question type t is. The Further options that not every board has, and who asks them (REPORT-v200fmopts.md, section 2;
   AQA's groups and binary operations are in its Discrete option). A type that is not here is everybody's */
/* (a discrete random variable's E(X) and Var(X) with letters: Further Maths' with AQA, in the A-level with Edexcel, 9MA0) */
static bool in_maths(int t) { return !XS_FURTHER(t) || (t == XS_FDRV && subject_taken(SJ_MATHS) && subject_board(SJ_MATHS) == BD_EDEXCEL); }
int xs_subject(int t) { return in_maths(t) ? SJ_MATHS : SJ_FURTHER; }
static struct { uint8_t t, boards; } const options[] = {
#define A_ (1 << BD_AQA)
#define E_ (1 << BD_EDEXCEL)
#define O_ (1 << BD_OCR)
#define M_ (1 << BD_MEI)
    { XS_FREC, E_ | O_ | M_ }, { XS_FSURF, O_ | M_ }, { XS_FGRP, A_ | E_ | O_ | M_ }, { XS_FBIN, A_ | E_ | O_ | M_ }, { XS_FHCF, E_ | O_ | M_ },
    { XS_FMOD, A_ | E_ | O_ | M_ }, { XS_FPOW, E_ | O_ | M_ }, { XS_FBASE, E_ | O_ | M_ }, { XS_FDIV, E_ | O_ | M_ }, { XS_FCNT, E_ }, { XS_FTAY, E_ },
    { XS_FDSR, E_ }, { XS_FLBN, E_ }, { XS_FTAN, E_ }, { XS_FDSB, E_ }, { XS_FCH, E_ | M_ }, { XS_FWPL, E_ }, { XS_FDIR, E_ | O_ }, { XS_FCNB, E_ },
    { XS_NITR, M_ }, { XS_NSEQ, M_ }, { XS_NQUA, M_ }, { XS_NDIF, M_ }, { XS_NPOL, M_ }, { XS_NERR, M_ },
    { XS_SPGF, E_ }, { XS_SVAR, E_ }, { XS_STWO, E_ }, { XS_SRANK, O_ }, { XS_SESTM, E_ | O_ },
};
bool xs_taken(int t)
{
    if(in_maths(t)) return subject_maths() || (t == XS_VTGRAPH && board_gcse());      /* (GCSE's speed-time graphs are that form) */
    if(!subject_taken(SJ_FURTHER)) return false;
    int b = subject_board(SJ_FURTHER);
    for(unsigned i = 0; b != BD_ALL && i < sizeof options / sizeof *options; i++) if(options[i].t == t) return options[i].boards >> b & 1;
    return true;
}
board_t const *xs_board(int t) { return in_maths(t) ? maths_board() : further_board(); }

/* k: 0 the name in the lists, 1 the shorter one over its form. (Edexcel's own, if it has one: as x_eqx.c's sform()) */
static char const *solve_text(int t, int k)
{
    part_kept_t const *e = PART_KEPT(eforms);
    if(t < 0 || t >= XS_N) return "";
    if(t == XS_VTGRAPH && board_gcse()) return PART_KEPT(gform)->text[k];
    return (xs_board(t)->edx && t < e->n && *e->text[2 * t] ? e : PART_KEPT(sforms))->text[2 * t + k];
}
char const *xq_solve_name(int t) { return solve_text(t, 0); }
char const *xq_solve_title(int t) { return solve_text(t, 1); }

static char const *const type_name[XQ_NTYPES] = { "Trig Equation", "Simultaneous (Any)", "Circle", "Numerical Methods",
    "Lines and Points", "Area Between", "Differential Equation" };     /* NOV3FIX3: Area */     /* NOV2FIX3: Lines and Points before DE (DE stays last: UP from Simultaneous) */
char const *xq_type_name(int k) { return type_name[k]; }

/* V110POLISH: their pictures, drawn as Casio's next to them (tools/mkxqicons.py: its letters, its blues, its
   2 px axes and filled shapes): 84 x 48, Equation's seven, then Distribution's two (72 wide). A lit row's are the
   same shapes with the colours changed (xq_lit) */
extern bopti_image_t img_xq_icons;
#include "xq_lit.h"
static void xq_icon(int row, int x, int y, int w, bool lit)
{
    if(!assets_unpack_img(&img_xq_icons)) return;
    dsubimage(FR_X + x, FR_Y + y, &img_xq_icons, 0, 48 * row, w, 48, DIMAGE_NONE);
    for(int r = 0; lit && r < 48 && FR_Y + y + r < DHEIGHT; r++) for(int c = 0; c < w; c++) {
        uint16_t *p = gint_vram + DWIDTH * (FR_Y + y + r) + FR_X + x + c;
        int k = 0;
        while(k < 15 && xq_lit[k][0] != *p) k++;
        *p = xq_lit[k][1];
    }
}
/* V210FONTS: a picture that is an equation, in smooth letters: k as in the list (Casio's three first). False: it is no equation, or the letters are Casio's.
   A brace on its left stays the picture's (the caller draws 15 pixels of it when *brace) */
bool xq_type_words(int k, int x, int y, bool lit, bool *brace)
{
    static char const *const rows[3 + XQ_NTYPES][2] = { { "\\a\\x+\\b\\y=\\c", "\\d\\x+\\e\\y=\\f" }, { "\\a\\x\xe5\xc2+\\b\\x", "+\\c\\=0" }, { "\\a\\x=\\b" },
        { "sin x=\\a" }, { "y=\\a\\x+\\b", "x\xe5\xc2+y\xe5\xc2=\\c" }, { 0 }, { "x=\\g\\(x)" }, { 0 }, { 0 }, { "[dy|dx] =\\f" } };
    if(!rows[k][0] || !rt_words(OSF_MENU)) return false;
    bool const two = rows[k][1];
    *brace = k == 0 || k == 4;
    for(int i = 0; i <= two; i++)
        rt_formula2(FR_X + x + (*brace ? 14 : 0), *brace ? 70 : 84, FR_Y + y + (two ? 6 + 17 * i : 15), lit ? OS_WHITE : OS_BLACK, lit ? 0x9e9f : 0x037d, rows[k][i]);
    return true;
}
void xq_type_icon(int k, int x, int y, bool lit)
{
    bool brace = false;
    if(!xq_type_words(k + 3, x, y, lit, &brace)) xq_icon(k, x, y, 84, lit);
    else if(brace) xq_icon(k, x, y, 15, lit);
}

char const *xq_dist_name(int k) { return k ? "Continuous pdf" : "Discrete (Table)"; }
void xq_dist_icon(int k, int x, int y, bool lit) { xq_icon(XQ_NTYPES + k, x, y, 72, lit); }
