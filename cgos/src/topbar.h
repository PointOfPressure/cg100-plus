/* V220TOPBAR: Display Settings > Top Bar and Hide on Scroll (topbar.c). VRAM always has the bar as Casio draws it, solid, whatever is chosen: no
   screen, test or screenshot of VRAM knows of the looks. What a page has scrolled off its top is drawn into rows of its own ("under"), and the two
   are put together on the way to the panel. */
#pragma once
#include <stdbool.h>
#include <stdint.h>

#define TOP_ROWS 23
enum { TB_SOLID, TB_LIGHT, TB_DARK, TB_LOOKS };         /* SI_TOPBAR */

#ifdef M2_HOST
#define BAR_FN __attribute__((weak))
#define BAR_DO(f) if(f) f
#define BAR_ON(f) (f && f())
#define BAR_CAN(f) f && f
#else
#define BAR_ON(f) f()
#define BAR_CAN(f) f
#define BAR_FN
#define BAR_DO(f) f
#endif
/* A page that has something above its first row draws it as it draws the rest, only from a row further up, between these two:
       if(bar_open(y0, place, kind)) { ... the rows above, too ... }  bar_close();
   y0: the page's first row (frame, 23 to 27); place: a number for where the page is, 0 its start: nothing is above it, false. False too when nothing
   can be seen under the bar (Solid that stays): then it costs nothing. While it is open the rows over y0 are empty, m2_clip and page_row (os.h) let
   through what lies there, and bar_close() puts the bar back. BAR_INPUT: the page is where one types: Hide on Scroll leaves the bar.
   BAR_PLOT: a graph: + and - move it too, and a key that doesn't brings the bar back. BAR_MORE: over what is there already. BAR_RAW: panel colours */
enum { BAR_PAGE = 0, BAR_INPUT = 1, BAR_PLOT = 2, BAR_MORE = 4, BAR_RAW = 8 };
BAR_FN bool bar_open(int y0, uint32_t place, int kind);
BAR_FN void bar_close(void);
BAR_FN bool bar_sees(void);                     /* something can be seen under the bar */
BAR_FN bool bar_rows_get(uint16_t *to);         /* what is under it now, TOP_ROWS x DWIDTH, to keep with a kept picture; false: nothing is */
BAR_FN void bar_rows_put(uint16_t const *from, uint32_t place, int kind);

/* popup.c, theme.c: the screen is cleared; it has the status bar; a popup is over it; a lit box; a page that is black */
BAR_FN void bar_clear(void);
BAR_FN void bar_status(void);
BAR_FN void bar_popup(void);
BAR_FN void bar_panel(int x0, int y0, int x1, int y1);
BAR_FN bool bar_lit(int x0, int *y0, int x1, int y1);
BAR_FN void bar_black(void);
BAR_FN void bar_show(void);                     /* it is there from the next frame on */
BAR_FN void bar_work(void);                     /* the ring is about to be shown on it: back at once (a graph being moved goes without) */

/* the way to the panel */
BAR_FN void bar_ready(void);                    /* a frame is about to be sent */
BAR_FN bool bar_live(void);                     /* the bar on the panel is not VRAM's */
BAR_FN int bar_off(void);                       /* 0: it is there, TOP_ROWS: gone */
BAR_FN uint32_t bar_context(int y);             /* changes when this row of it has to be made again */
BAR_FN void bar_row(uint16_t *dst, uint16_t const *src, int x0, int n, int y);   /* dst: the solid bar's row of src, as the panel would have it */
BAR_FN bool bar_in(int x0, int y0, int x1, int y1);    /* Light sends VRAM itself: the bar put into the piece that is sent, and taken out again */
BAR_FN void bar_out(void);
BAR_FN bool bar_in_still(void);
BAR_FN bool bar_retitled(void);                 /* the title in the bar is a new one */

/* the key wait */
BAR_FN void bar_key(int k);
