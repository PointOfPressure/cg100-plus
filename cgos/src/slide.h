/* V210GLIDE: a row's text in the room it has (slide.c). Too long for it: cut, with the OS's three dots; and when somebody stands on the
   row, all of it slides past. Nothing else cuts a row's text: call these */
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include "osfont.h"

/* what the text is: a row, the lit row (it slides), a second line of the lit row, the title of a page (it slides once, when the page
   opens) */
enum { ROW_PLAIN, ROW_LIT, ROW_UNDER, ROW_TITLE };
/* s at x, y, w pixels wide at most; the x after it. _raw: s is not translated (a name of the user's, or done already) */
int row_fit(int x, int y, osfont_t f, uint16_t c, char const *s, int w, int how);
int row_fit_raw(int x, int y, osfont_t f, uint16_t c, char const *s, int w, int how);
/* s for w pixels, for a text that is no row of its own (a question's file name) */
void text_cut(char *out, int size, osfont_t f, char const *s, int w);

/* (the tests' harnesses link what draws without slide.c) */
#ifdef M2_HOST
#define SLIDE_FN __attribute__((weak))
#define SLIDE(f) if(f) f
#else
#define SLIDE_FN
#define SLIDE(f) f
#endif
/* The row's text s was just drawn cut, by whoever calls this: draw(x, y, s) draws all of it (NULL: s, in f and c). from: the pixels
   of it that are left out in front (a line shown from the word that was searched) */
void slide_line(int x, int y, osfont_t f, uint16_t c, char const *s, int w, int from, int how, void (*draw)(int x, int y, char const *s)) SLIDE_FN;

void slide_clear(void) SLIDE_FN;            /* a new screen, or a popup over it: what was drawn so far is no row to slide */
void slide_again(void) SLIDE_FN;            /* the same screen goes out once more, with SHIFT's sign in its bar: its rows are the same */
void slide_sent(int x0, int y0, int x1, int y1) SLIDE_FN;       /* this much of the screen goes to the panel next */
bool slide_out(void) SLIDE_FN;              /* the panel has a line on its way: the next frame goes out whole */
void slide_key(void) SLIDE_FN;              /* a key: the row as it was drawn, at once */
int slide_next(void) SLIDE_FN;              /* the key waits: ms to the next step, -1: nothing slides */
void slide_step(void) SLIDE_FN;
#ifdef M2_HOST
void slide_shown(int x, int y, int w, int h, int off, int end) __attribute__((weak));   /* sim.c: a step is on the panel; off -1: at rest */
extern bool slide_making;
#endif
