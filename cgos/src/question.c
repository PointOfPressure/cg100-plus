/* CG100+: Question (HOME's M cell, Solve a Question). The types of question as a full screen, in the
   Equation app's Type style: "Question" blue in the maths font at (0, 24), three 48-row items from row 48
   (name in the menu font at x 18, row + 15; a picture at the right from x 295), the lit item a bar to
   list_end, a scroll bar by rows, the Type | Setup tabs. EXE, OK, RIGHT or NEXT TAB opens the type's
   Setup (x_eqx.c, its Setup | Result tabs); BACK there comes back here. ALPHA (or a letter) opens the
   old search by the question's words. The pictures are CG100+'s own
   (logos.h), in the order of XS_. */
#include "os.h"
#include "theme.h"
#include "eqapp.h"
#include "catalog.h"
#include "x_eqx.h"
#include "x_solve.h"
#include "logos.h"
#include <string.h>

_Static_assert(XS_N == LOGO_E - LOGO_Q, "one picture for each type");

static int qsel, qtop;

/* the type's name; one that would run into its picture is cut at its colon ("Largest or Smallest: Area, Volume") */
static char const *name_of(int k)
{
    static char t[48];
    char const *s = xq_solve_name(k), *c = strchr(s, ':');
    if(!c || c - s >= (int)sizeof t || 18 + os_text_width(OSF_MENU, s) <= at_right(293)) return s;
    memcpy(t, s, c - s);
    t[c - s] = 0;
    return t;
}

/* the order on the screen: pure, then statistics, then mechanics (sforms' own order) */
static int nq(void) { return xs_shown(); }

static void draw(void)
{
    eq_blank();
    eq_put(0, 24, OSF_MATH, EQ_BLUE, "Question");
    int n = nq();
    if(qsel >= n) qsel = qtop = 0;          /* (the exam board was changed) */
    if(qsel < qtop) qtop = qsel;
    if(qsel > qtop + 2) qtop = qsel - 2;
    for(int r = 0; r < 3 && qtop + r < n; r++) {
        int k = qtop + r, y = 48 + 48 * r;
        bool s = k == qsel;
        if(s) {
            eq_bar(0, y, list_end(true), y + 47, OS_BLACK);
            theme_sel_rect(FR_X, FR_Y + y, FR_X + list_end(true), FR_Y + y + 47);
        }
        eq_put(18, y + 15, OSF_MENU, s ? OS_WHITE : OS_BLACK, name_of(k));
        logo_draw(LOGO_Q + k, FR_X + at_right(295), FR_Y + y, s);
    }
    int y0 = 48 + 144 * qtop / n, y1 = 48 + 144 * (qtop + 3) / n - 1;
    eq_bar(LIST_SB_X, y0, LIST_SB_X, y1, OS_BLACK);
    eq_bar(LIST_SB_X - 1, y0 + 1, LIST_SB_X + 1, y1 - 1, OS_BLACK);
    eq_tab_bar(TB_TYPE);
    /* the second tab is the type's Setup (as the Solver's: "Setup" written over "Unknowns") */
    int w0 = os_text_width(OSF_MENU, "Unknowns"), w = os_text_width(OSF_MENU, "Setup");
    eq_bar(233, at_bottom(195), 233 + w0 - 1, at_bottom(212), OS_BLACK);
    eq_put(233 + (w0 - w) / 2, at_bottom(195), OSF_MENU, OS_WHITE, "Setup");
}

/* the letters' keys (A-Z with ALPHA): any of them starts the search by words */
static bool letter_key(int k)
{
    static int const keys[] = { K_XTT, K_FRAC, K_SQRT, K_POW, K_SQUARE, K_EXP, K_COMMA, K_SIN, K_COS, K_TAN,
        K_LPAR, K_RPAR, K_7, K_8, K_9, K_4, K_5, K_6, K_MUL, K_DIV, K_1, K_2, K_3, K_PLUS, K_MINUS, K_0 };
    for(unsigned i = 0; i < sizeof keys / sizeof *keys; i++) if(keys[i] == k) return true;
    return false;
}

int question_pick(int last)
{
    if(last >= 0 && last < nq()) qsel = last;
    key_wait_release();
    bool alpha = false;
    while(1) {
        draw();
        dupdate();
        int k = key_wait(), n = nq();
        if(k == K_HOME) return -2;
        if(k == K_BACK || k == K_AC || k == K_PREVTAB) return -1;
        if(k == K_UP) qsel = (qsel + n - 1) % n;
        else if(k == K_DOWN) qsel = (qsel + 1) % n;
        else if(k == K_PGDOWN) { qsel += 3; if(qsel >= n) qsel = n - 1; }
        else if(k == K_PGUP) { qsel -= 3; if(qsel < 0) qsel = 0; }
        else if(k == K_OK || k == K_EXE || k == K_RIGHT || k == K_NEXTTAB) { key_wait_release(); return qsel; }
        else if(k == K_ALPHA) { alpha = !alpha; continue; }
        else if(alpha && letter_key(k)) {
            /* the search by words, over this screen */
            int t = catalog_solve_pick(draw, qsel, k);
            if(t >= 0) { qsel = t; key_wait_release(); return t; }
            if(t == -2) return -3;          /* a row of HOME's search (catalog.h) */
        }
        alpha = false;
    }
}
