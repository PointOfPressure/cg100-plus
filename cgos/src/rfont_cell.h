/* V210FONTS: smooth letters in the cells of CASIO's maths fonts: a line that is typed, and titles. In rfont_b.c (18 x 24) and rfont_m.c (12 x 18), after their
   letters (made by tools/mkreadfont.py --typed): each a pack of CGFONT.CGP. Asked for by readtext.c alone. Shades as in rfont_draw.h */
#include <gint/display.h>
#include "rfont.h"
#include "theme.h"

#define RC_PUT(P, k) { \
    if((k) == 15) *(P) = color; \
    else { \
        if(*(P) != back) { back = *(P); have = 0; } \
        if(!(have >> (k) & 1)) { have |= 1u << (k); mix[k] = theme_blend(color, (uint16_t)back, ((k) * 32 + 7) / 15); } \
        *(P) = mix[k]; } }
/* a row of w pixels at X, Y (the panel's), what of it is inside clip */
#define RC_ROW(p, w, X, Y) \
    for(int i = X < clip->x0 ? clip->x0 - X : 0, n = X + (w) - 1 > clip->x1 ? clip->x1 - X + 1 : (w); i < n; i++) { \
        int const k = i & 1 ? (p)[i >> 1] & 15 : (p)[i >> 1] >> 4; \
        if(k) RC_PUT((gint_vram + DWIDTH * (Y) + X + i), k) }

/* the character of that code: false: it isn't here. g: its box and step; clip NULL: nothing is drawn. y: the base line */
__attribute__((optimize("O2")))
bool RC_NAME(uint16_t code, int x, int y, uint16_t color, rf_clip_t const *clip, rf_glyph_t *g)
{
    int const high = code >> 8, page = !high ? 0 : high == 0xe5 ? 1 : high == 0xe6 ? 2 : high == 0xe7 ? 3 : high == 0x7f ? 4 : -1;
    int const at = page < 0 ? 0 : rf_index[page][code & 0xff];
    if(!at) return false;
    rf_glyph_t const *const q = &rf_regular[at - 1];
    if(g) *g = *q;
    if(!clip) return true;
    uint16_t mix[16];
    uint32_t have = 0, back = 0x10000;
    uint8_t const *p = rf_regular_px + 2 * q->at;
    int const wide = (q->w + 1) >> 1, X = x + q->x;
    bool const whole = X >= clip->x0 && X + q->w - 1 <= clip->x1;
    for(int j = 0, Y = y + q->y; j < q->h; j++, Y++, p += wide) {
        if(Y < clip->y0 || Y > clip->y1) continue;
        if(!whole) { RC_ROW(p, q->w, X, Y) continue; }
        uint16_t *v = gint_vram + DWIDTH * Y + X;       /* (as in rfont_draw.h: two at a time, most of a box is empty) */
        for(uint8_t const *r = p, *e = p + wide; r < e; v += 2) {
            int const two = *r++;
            if(!two) continue;
            if(two >> 4) RC_PUT(v, two >> 4)
            if(two & 15) RC_PUT((v + 1), two & 15)
        }
    }
    return true;
}
