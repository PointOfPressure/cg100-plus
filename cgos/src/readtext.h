/* V200FONT: the letters of what is read: notes, results in lines, Help (docs/cudb.md, docs/ARCHITECTURE.md).

   Smooth letters in three sizes ([+] and [-] on every page that uses this), or Casio's menu font: with Smooth Text off (Display Settings), with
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

enum { RT_SMALL, RT_NORMAL, RT_LARGE, RT_SIZES };
void rt_page(void);
bool rt_smooth(void);                   /* smooth letters, not Casio's (after rt_page) */
int rt_size(void);                      /* RT_*; Casio's letters: RT_NORMAL */
int rt_high(void);                      /* 16, 19, 23; Casio's: 20 */
int rt_base(void);                      /* the base line, from a line's top */
int rt_text(int x, int y, uint16_t color, char const *s, bool bold);       /* panel coordinates, as os_text; gives the width */
int rt_width(char const *s, bool bold);
bool rt_key(int k);                     /* [+] or [-], taken; true: another size, lay it out again */
int rt_hold(int at);                    /* the place (a page's own number) at the first of several size keys in a row: up and down again is where it was */
void rt_sign(void);
popitem_t rt_item(void);
bool rt_choose(void (*behind)(void));   /* true: another size */
bool rt_tools(int k, void (*behind)(void));     /* a page with nothing else in its TOOLS: [+], [-] and TOOLS, taken; true: another size */
