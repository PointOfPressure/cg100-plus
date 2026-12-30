/* V210TEX: maths set as TeX sets it, in TeX's letters, wherever it is READ: the subjects' notes, My files (docs/NOTES.md, docs/ARCHITECTURE.md). Calculate,
   the apps, forms and lists have math2d.c's, which is Casio's: this is another way through the same expressions, and shares none of its measures.

   math2d.c asks (m2_measure, m2_draw, m2_x_of) while a page has it on: m2_tex(). Pages don't call what is below. All of it and the letters are in
   CGFONT.CGP; without that part, or with Smooth Text off, maths is in Casio's letters */
#pragma once
#include "math2d.h"
#include "txfont.h"

#define TEX_BASE 20                         /* the base line, from the line's top (L), as for math2d.c's large letters; ... */
#define TEX_BASE_SMALL 14                   /* ... and its small ones: a formula in a line of words */
/* false: something in e is only math2d.c's, or there is no memory: it draws all of it. size: RT_*, or TEX_FIGURE */
enum { TEX_FIGURE = 3 };
bool tex_measure(expr_t const *e, int size, int *w, int *up, int *down);
bool tex_draw(expr_t const *e, int size, int x, int L, uint16_t color, tclip_t const *clip, bool bold);     /* x, L: on the panel */
bool tex_x_of(expr_t const *e, int size, int i, int *x);
bool tex_places(expr_t const *e, int size, int *x);      /* ... of all of them at once (m2_places) */
bool tex_letters_line(int size);
bool tex_letters(int size);                 /* opens that size's letters: before a page is drawn, not half way through */
