/* V210TEX: maths set as TeX sets it, in TeX's letters, wherever it is READ: the subjects' notes, My files (docs/NOTES.md, docs/ARCHITECTURE.md). Calculate,
   the apps, forms and lists have math2d.c's, which is Casio's: this is another way through the same expressions, and shares none of its measures.

   math2d.c asks (m2_measure, m2_draw, m2_x_of) while a page has it on: m2_tex(). Pages don't call what is below. All of it and the letters are in
   CGFONT.CGP; without that part, or with Notes and Working on Casio (Display Settings > Fonts), maths is in Casio's letters */
#pragma once
#include "math2d.h"
#include "txfont.h"

#define TEX_BASE 20                         /* the base line, from the line's top (L), as for math2d.c's large letters; ... */
#define TEX_BASE_SMALL 14                   /* ... and its small ones: a formula in a line of words */
/* false: something in e is only math2d.c's, or there is no memory: it draws all of it. size: RT_*, or TEX_FIGURE */
enum { TEX_FIGURE = 3, TEX_TYPED };         /* V210TEXIN: TEX_TYPED: a line that is typed, and the lines above it (readtext.h, rt_typing) */
typedef struct {
    bool found;
    int x, y0, y1, wide;                    /* the cursor's column and rows, the item's width after it; on the panel */
    bool small, lit;
    int lx0, ly0, lx1, ly1;                 /* the lit run's box */
} tex_here_t;
/* ... and what draws it, texin.c: the same four as below, for TEX_TYPED alone. The part texin; the small letters are tex's */
bool texin_measure(expr_t const *e, int size, int *w, int *up, int *down);
bool texin_draw(expr_t const *e, int size, int x, int L, uint16_t color, tclip_t const *clip, bool bold, cursor_t const *c, tex_here_t *at);
bool texin_x_of(expr_t const *e, int size, int i, int *x);
bool texin_places(expr_t const *e, int size, int *x);
bool tex_vectors(expr_t const *e);      /* (texin) a vector or a matrix is in e's line: × and · are two things there */
#define TEX_TYPED_DOWN 26                   /* its rows from the line's top on, whatever letters it has: a y doesn't make it higher */
#define TEX_TYPED_DOWN_SMALL 18
bool tex_measure(expr_t const *e, int size, int *w, int *up, int *down);
bool tex_draw(expr_t const *e, int size, int x, int L, uint16_t color, tclip_t const *clip, bool bold, cursor_t const *c, tex_here_t *at);     /* x, L: on the panel. c: the line that is typed in (its brackets coloured); at: where that cursor is: it isn't drawn */
bool tex_x_of(expr_t const *e, int size, int i, int *x);
bool tex_places(expr_t const *e, int size, int *x);      /* ... of all of them at once (m2_places) */
bool tex_letters_line(int size);
bool tex_letters(int size);                 /* opens that size's letters: before a page is drawn, not half way through */
