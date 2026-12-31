/* List popup panel (Tools, Settings...): border and shadow cut from the real
   OS 02.20 Calculate Tools popup over an empty screen, contents removed.
   2 bits per pixel, MSB first: 0 = leave (dimmed screen), 1 = white, 2 = black. */
#pragma once
#include <stdint.h>
#include <stdbool.h>
#define POP_X 27
#define POP_Y 35
#define POP_W 331
#define POP_H 168
/* The data: assets/raw/pop_panel.bin, LZ-packed into rawpack.c (tools/mkraw.py), unpacked at start */
extern uint8_t const *pop_panel;

/* V210BIGSEARCH: THE SIZE OF A LIST'S PANEL, and everything in it from here (popup.c's lists; catalog.c: the Catalog, the search).
   Two sizes: Casio's, and a large one for the search and for CG100+'s own lists of more rows than Casio's holds (popup_list_own, os.h).
   x, y, w and title, head (the title's row and the first item's, below y) as popups have them: Casio's 384 x 216, in the middle of the
   panel. The large one is as high as fits between the status bar and the screen's end, one row more than Casio's */
typedef struct { int16_t x, y, w; uint8_t rows, title, head; } pop_size_t;
extern pop_size_t const pop_small, pop_large;
extern pop_size_t const *pop_p;             /* the one being drawn; pop_small whenever nothing draws in the large one: an app behind it has popups too */
#define POP_MAX_ROWS 6                      /* the most rows of any */
#define PITCH      25
#define POP_HIGH   (pop_p->head + PITCH * pop_p->rows + 6)
#define POP_L      (pop_p->x + 4)                   /* what a lit row covers: to POP_BAR_END */
#define POP_R      (pop_p->x + pop_p->w - 7)        /* the last column inside: a row's end, the scroll bar's last */
#define POP_END    (POP_R - 7)                      /* where a row's words and the dotted lines end */
#define POP_MID    (pop_p->x + pop_p->w / 2 - 1)    /* the title's middle */
#define POP_TITLE  (pop_p->y + pop_p->title)
#define TITLE_W    (pop_p->w - 41)                  /* the widest title */
#define ITEM0      (pop_p->y + pop_p->head)
#define BADGE_X    (pop_p->x + 13)
#define POP_TEXT   (pop_p->x + 40)                  /* the words after a number */
#define POP_TRACK  (PITCH * pop_p->rows)            /* the scroll bar's, from ITEM0 - 4 */
#define POP_BAR_END (popup_bar_end && pop_p == &pop_small ? popup_bar_end : popup_scrolls ? POP_R - 4 : POP_R)
void popup_box(void);                       /* the empty panel, in pop_p's size */
