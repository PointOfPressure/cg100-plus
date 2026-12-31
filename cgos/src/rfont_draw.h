/* V200FONT: a size of the reading letters: its text drawn or measured. In each of rfont_s.c, rfont_n.c, rfont_l.c and rfont_c.c, after its letters (made by
   tools/mkreadfont.py): each is a pack of its own in CGFONT.CGP (docs/ARCHITECTURE.md), so only the size in use takes memory. Asked for by
   readtext.c alone.

   A letter is 4 bits a pixel, 15 the colour itself; less is mixed with what is there already, by theme_blend, so an edge is right in every theme
   and on a lit row. The mixes with one background are worked out once a text. */
#include <gint/display.h>
#include <string.h>
#include "osfont.h"
#include "theme.h"

/* a letter's box added to rf_ink */
#define RF_BOX(a, b, c, d) { if((a) < rf_ink.x0) rf_ink.x0 = (int16_t)(a); if((b) > rf_ink.x1) rf_ink.x1 = (int16_t)(b); if((c) < rf_ink.y0) rf_ink.y0 = (int16_t)(c); if((d) > rf_ink.y1) rf_ink.y1 = (int16_t)(d); }
/* a pixel of strength k, 1 to 15, at P */
#define RF_PUT(P, k) { \
    if((k) == 15) *(P) = color; \
    else { \
        if(*(P) != back) { back = *(P); have = 0; } \
        if(!(have >> (k) & 1)) { have |= 1u << (k); mix[k] = theme_blend(color, (uint16_t)back, ((k) * 32 + 7) / 15); } \
        *(P) = mix[k]; } }
/* s in Casio's codes from x on, y its base line; bold: the heavier letters. Gives its width. A character that isn't here is Casio's own */
__attribute__((optimize("O2")))
int RF_NAME(int x, int y, uint16_t color, char const *str, int bold, int draw)
{
    rf_glyph_t const *set = bold ? rf_bold : rf_regular;
    uint8_t const *px = bold ? rf_bold_px : rf_regular_px, *s = (uint8_t const *)str;
    uint16_t mix[16];
    uint32_t have = 0, back = 0x10000;
    int const x0 = x;
    while(*s) {
        if(!draw) {                         /* V103PERF: a page's words are measured by the thousand */
            for(int g; *s && *s < 0x7f && (g = rf_index[0][*s]) != 0; s++) x += set[g - 1].adv;
            if(!*s) break;
        }
        int page = *s < 0xe5 ? *s == 0x7f ? 4 : 0 : *s == 0xe5 ? 1 : *s == 0xe6 ? 2 : *s == 0xe8 ? 3 : *s == 0xe7 ? 5 : 0;
        char one[3] = { (char)*s, 0, 0 };
        if(page && s[1]) one[1] = (char)*++s;
        int const g = page < (int)(sizeof rf_index / sizeof *rf_index) ? rf_index[page][*s] : 0;
        s++;
        if(!g) {
#ifdef RF_STEP                              /* (code: Casio's that are as wide as each other too) */
            if(draw) m2_small_char(x - FR_X, y - RT_CODE_BASE - FR_Y, one[1] ? (uint16_t)((uint8_t)one[0] << 8 | (uint8_t)one[1]) : (uint8_t)one[0], color);
            x += RF_STEP;
#else
            int const w = os_casio_raw(x, y - RF_CASIO_BASE, OSF_MENU, color, one, draw == 1) - x;
            if(draw == 2 && w > 2) RF_BOX(x, x + w - 2, y - 11, y)
            x += w;
#endif
            continue;
        }
        rf_glyph_t const *q = &set[g - 1];
        if(draw == 2 && q->w && q->h) RF_BOX(x + q->x, x + q->x + q->w - 1, y + q->y, y + q->y + q->h - 1)
        if(draw == 1) {
            uint8_t const *p = px + 2 * q->at;
            bool const whole = x + q->x >= 0 && x + q->x + q->w <= DWIDTH;
            for(int j = 0, yy = y + q->y; j < q->h; j++, yy++, p += (q->w + 1) >> 1) {
                if((unsigned)yy >= DHEIGHT) continue;
                uint16_t *v = gint_vram + DWIDTH * yy + x + q->x;
                if(whole) {                 /* V103PERF: two pixels at a time; most of a letter's box is empty */
                    for(uint8_t const *e = p + ((q->w + 1) >> 1), *r = p; r < e; v += 2) {
                        int const two = *r++;
                        if(!two) continue;
                        if(two >> 4) RF_PUT(v, two >> 4)
                        if(two & 15) RF_PUT((v + 1), two & 15)
                    }
                    continue;
                }
                for(int i = 0; i < q->w; i++, v++) {
                    int const k = i & 1 ? p[i >> 1] & 15 : p[i >> 1] >> 4;
                    if(!k || (unsigned)(x + q->x + i) >= DWIDTH) continue;
                    RF_PUT(v, k)
                }
            }
        }
        x += q->adv;
    }
    return x - x0;
}
