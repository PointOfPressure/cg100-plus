/* CG100+ (V210PACK): what Equation and Database draw that the forms of nearly every part draw too. In the core, so that Solve a Question
   or a subject doesn't open Casio's apps (CGCASIO.CGP) for it. As conic.c (its cells, tabs and buttons) and sheet_calc.c (a cell's line read) are */
#include "eqapp.h"
#include "database.h"
#include "cudb.h"
#include "art.h"
#include "board.h"
#include "slide.h"
#include <stdio.h>
#include <string.h>

extern bopti_image_t img_calc_status, img_calc_status_deg, img_calc_status_gra, img_eq_tabs, img_sys_status;

//--- Equation ------------------------------------------------------------------------

void eq_bar(int x0, int y0, int x1, int y1, uint16_t c)
{
    drect(FR_X + x0, FR_Y + y0, FR_X + x1, FR_Y + y1, c);
}

int eq_put(int x, int y, osfont_t f, uint16_t c, char const *s)
{
    return os_text(FR_X + x, FR_Y + y, f, c, s) - FR_X;
}

void eq_pencil(int y)
{
    static uint16_t const pr[15] = { 0x0018, 0x003c, 0x001e, 0x00ce, 0x01e4, 0x03f0, 0x07f0,
        0x0fe0, 0x1fc0, 0x3f80, 0x7f00, 0xfe00, 0xfc00, 0xf800, 0xf000 };
    for(int j = 0; j < 15; j++)
        for(int i = 0; i < 15; i++)
            if((pr[j] >> (15 - i)) & 1) eq_bar(at_right(362 + i), y + 4 + j, at_right(362 + i), y + 4 + j, OS_WHITE);
}

void eq_blank(void)
{
    os_clear();
    os_status(&img_calc_status);
    if(ev_angle != ANGLE_RAD)
        dsubimage(FR_X + 77, FR_Y, ev_angle == ANGLE_DEG ? &img_calc_status_deg : &img_calc_status_gra, 77, 0, 25, 23, DIMAGE_NONE);
    keypad_mod_icon(FR_X + 16, FR_Y);      /* KEYS1: SHIFT, ALPHA, alpha lock or CLIP */
}

void eq_tab_bar(int which)
{
    os_strip_rows(at_bottom(193), &img_eq_tabs, 23 * which, 23, OS_SPLIT);
}

void eq_error(char const *l1, char const *l2, void (*behind)(void))
{
    popup_message(l1, l2, behind);
}

//--- Database ------------------------------------------------------------------------

/* the status bar (System's), with text in white after the battery */
void db_status_more(char const *title, char const *more)
{
    char t[200];
    bool const two = more && *more;
    int const x = FR_X + 39, y = FR_Y + 3, room = at_right(380) - 39;
    os_status(&img_sys_status);
    snprintf(t, sizeof t, two ? "%s  %s" : "%s", title, more);
    if(!two || os_text_raw_width(OSF_MENU, t) <= room) { row_fit_raw(x, y, OSF_MENU, OS_WHITE, t, room, ROW_TITLE); return; }
    int const w = os_text_raw_width(OSF_MENU, more);
    row_fit_raw(x, y, OSF_MENU, OS_WHITE, title, room - w - 10, ROW_TITLE);
    os_text_raw(x + room - w, y, OSF_MENU, OS_WHITE, more);
}
void db_status(char const *text) { db_status_more(text ? TR(text) : "", NULL); }

char db_letter_of(int k)
{
    static int const keys[26] = { K_XTT, K_FRAC, K_SQRT, K_POW, K_SQUARE, K_EXP, K_COMMA, K_SIN, K_COS,
        K_TAN, K_LPAR, K_RPAR, K_7, K_8, K_9, K_4, K_5, K_6, K_MUL, K_DIV, K_1, K_2, K_3, K_PLUS, K_MINUS, K_0 };
    for(int i = 0; i < 26; i++) if(keys[i] == k) return (char)('A' + i);
    return 0;
}

/* Formulae's rows, for the searches too (dblearn.c) */
char const *const learn_items[7] = { "A-level: Booklet", "A-level: Must Know", "GCSE: Formulae", "Unit Circle", "Exact Values",
                                     "Statistical Tables", "Statistics Help" };
char const *const learn_words[2] = { "Large Data Set", "Statistics in Words" };
char const *learn_item_name(int i) { return board_gcse() && i < 3 ? board()->title[i] : learn_items[i]; }
/* V200SUBJSEARCH: a row of Formulae found by the search of it: its name, NULL if this board's list has it not */
char const *learn_name(int i)
{
    board_t const *b = board();
    for(int r = 0; r < b->nrow; r++) if(b->row[r] == (i > 6 ? 6 : i)) return i > 6 ? learn_words[i - 7] : learn_item_name(i);
    return NULL;
}
