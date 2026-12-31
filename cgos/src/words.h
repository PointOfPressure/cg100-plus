/* V210FORMLOOK: the letters of our own full pages (forms, sciences, Practise, drawings). ONE place picks them:

   - Casio's smaller letters, set close (osfont.h, os_close_raw): the default;
   - smooth letters, with System > Display Settings > Fonts > Question Pages on Smooth (readtext.h; CGFONT.CGP). The other words of the screen follow their own rows there:
     os_text asks the same switch.

   Two sizes: WD_ROW for a title, a row, a value (18 rows high), WD_GREY for what stands beside or under them (16). A layout made with these
   heights and with wd_width is right in both. x, y: the frame's (os.h), y the line's top row. Our English in, drawn in the language; wd_raw, wd_raw_width: as it is. A screen Casio's OS has uses
   os_text, never this. */
#pragma once
#include "os.h"
#include "osfont.h"

enum { WD_ROW, WD_GREY };
enum { WD_ROW_H = 18, WD_GREY_H = 16 };
int wd_text(int x, int y, int size, uint16_t color, char const *s);     /* the x after the last letter's ink */
int wd_raw(int x, int y, int size, uint16_t color, char const *s);
int wd_right(int x1, int y, int size, uint16_t color, char const *s);   /* its ink ends at x1; the x it begins at. (as it is: values, units) */
int wd_width(int size, char const *s);                                  /* its ink, from the pen's x */
int wd_raw_width(int size, char const *s);
void wd_ink(int size, char const *s, os_ink_t *k);                      /* the ink's box with the pen at 0, 0. (as it is) */
bool wd_smooth(void);
