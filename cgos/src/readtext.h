/* V200FONT: the letters of what is read: notes, results in lines, Help (docs/cudb.md, docs/ARCHITECTURE.md).

   Smooth letters in three sizes ([+] and [-] on every page that uses this), or Casio's menu font: with Notes and Working on Casio (Display Settings > Fonts), with
   the + off, and when their file CGFONT.CGP isn't there. Menus, titles, lists and maths stay Casio's: os_text and math2d.

       rt_page();                                  first in a page's layout and in its drawing: their file is opened here, not half way through a page
       h = rt_high();                              a line's height
       rt_text(x, y, colour, text, bold);          y: the line's top row; the text as it is drawn (TR() for our own English)
       rt_sign();                                  last in the drawing: which size, after [+] or [-]
       if(rt_key(k)) lay the page out again        in its keys
       it[n++] = rt_item();  ...  rt_choose(behind)    Text Size in its TOOLS, if rt_smooth() */
#pragma once
#include <stdint.h>
#include <stdbool.h>
#include "os.h"
#include "osfont.h"

enum { RT_SMALL, RT_NORMAL, RT_LARGE, RT_SIZES };
void rt_page(void);
bool rt_smooth(void);                   /* smooth letters, not Casio's (after rt_page) */
void rt_casio(void);                    /* until the next rt_page: Casio's letters after all: a picture's words, whose places are for those */
int rt_size(void);                      /* RT_*; Casio's letters: RT_NORMAL */
void rt_at_most(int size);              /* a table too wide for the page: no letters above that size, until RT_LARGE is said again */
int rt_high(void);                      /* 16, 19, 23; Casio's: 20 */
int rt_base(void);                      /* the base line, from a line's top */
int rt_text(int x, int y, uint16_t color, char const *s, bool bold);       /* panel coordinates, as os_text; gives the width */
int rt_width(char const *s, bool bold);
bool rt_key(int k);                     /* [+] or [-], taken; true: another size, lay it out again */
int rt_hold(int at);                    /* the place (a page's own number) at the first of several size keys in a row: up and down again is where it was */
/* V210NOTES: the words in a drawing: the small letters whatever size is chosen, for a drawing's places are fixed; without them Casio's narrow ones */
#define RT_LABEL_H 16
void rt_label_page(void);               /* as rt_page, for these */
int rt_label(int x, int y, uint16_t color, char const *s, bool bold);
int rt_label_width(char const *s, bool bold);
/* V210SIGNS: code in a note: letters all RT_CODE_W wide, one size whatever Text Size is, so a line holds as many as before; Casio's small maths letters
   (as in the Python app) with Notes and Working on Casio or without the file */
#define RT_CODE_W 9
#define RT_CODE_BASE 13                 /* the base line, from the top row */
void rt_code_page(void);                /* as rt_page, for these */
void rt_code(int x, int y, uint16_t color, char const *s);      /* s in Casio's codes; a space draws nothing */
/* V210TEX: maths on such a page: which size m2_tex_size (math2d.h) is to have, -1: Casio's letters. After rt_page, and as it: opens the letters */
int rt_maths(void);
int rt_maths_of(bool line);              /* line: none on a line of its own at that size (a form's), 45 KB less */
/* V210TEXIN: the lines that are typed (Fonts > Typing > LaTeX): TEX_TYPED, or -1: Casio's cells (their letters are math2d.c's to pick): it is not chosen, the part isn't there, there is no room for it. For
   M2_TEX() round a screen's layout and its drawing, as rt_maths() is for a page's. No page is asked for: the other rows of Fonts have no say */
int rt_typing(void);
/* V210FORMLOOK, V210FONTS: the place that is drawn (osfont.h, FONT_PLACE): is it Smooth in System > Display Settings > Fonts? Its words, its maths */
bool font_words(void);
bool font_maths(void);
/* ... and the letters for that Casio font are open: osfont.c's os_text and words.c ask. f: the font it is written for, whose top row y is */
bool rt_words(osfont_t f);
/* a round badge of d pixels with a letter or a number in it, where rt_words(OSF_SMALL) */
void rt_badge(int x, int y, int d, char c, uint16_t ink, uint16_t paper);
#ifdef M2_HOST
void rt_badge_log(bool smooth, int x, int y, char c);
#else
#define rt_badge_log(smooth, x, y, c) ((void)0)
#endif
/* a formula Casio has as a picture, where rt_words(OSF_MENU): its signs are at the function */
int rt_formula(int x, int y, uint16_t c, char const *s);
void rt_formula2(int x, int w, int y, uint16_t c, uint16_t c2, char const *s);      /* in the middle of w pixels; between two \ in c2 */
#define RT_TYPED_ROOM (128 * 1024)      /* the two sizes that are typed (rfb, rfm) take 92 KB */
int rt_all_text(int x, int y, osfont_t f, uint16_t color, char const *s, int draw);     /* its width */
void rt_all_ink(osfont_t f, char const *s, int x, int y, os_ink_t *k);
#define RT_ROOM (256 * 1024)
bool rt_room(void);
popitem_t rt_bold_item(void);           /* Bold Maths, for its TOOLS, if rt_maths() >= 0; chosen: rt_bold_turn(), then lay it out again as after another size */
void rt_bold_turn(void);
void rt_sign(void);
bool rt_signed(void);                     /* it is on the screen */
popitem_t rt_item(void);
bool rt_choose(void (*behind)(void));   /* true: another size */
bool rt_tools(int k, void (*behind)(void));     /* a page with nothing else in its TOOLS: [+], [-] and TOOLS, taken; true: another size */
