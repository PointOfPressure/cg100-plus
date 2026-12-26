/* V200FONT: a size of the reading letters: its text drawn or measured. In each of rfont_s.c, rfont_n.c and rfont_l.c, after its letters (made by
   tools/mkreadfont.py): each is a pack of its own in CGFONT.CGP (docs/ARCHITECTURE.md), so only the size in use takes memory. Asked for by
   readtext.c alone.

   A letter is 4 bits a pixel, 15 the colour itself; less is mixed with what is there already, by theme_blend, so an edge is right in every theme
   and on a lit row. The mixes with one background are worked out once a text. */
#include <gint/display.h>
#include <string.h>
#include "osfont.h"
#include "theme.h"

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
        int page = *s < 0xe5 ? *s == 0x7f ? 4 : 0 : *s == 0xe5 ? 1 : *s == 0xe6 ? 2 : *s == 0xe8 ? 3 : *s == 0xe7 ? 5 : 0;
        char one[3] = { (char)*s, 0, 0 };
        if(page && s[1]) one[1] = (char)*++s;
        int const g = page < 5 ? rf_index[page][*s] : 0;
        s++;
        if(!g) {
            if(draw) os_text_raw(x, y - RF_CASIO_BASE, OSF_MENU, color, one);
            x += os_text_raw_width(OSF_MENU, one);
            continue;
        }
        rf_glyph_t const *q = &set[g - 1];
        if(draw) {
            uint8_t const *p = px + 2 * q->at;
            for(int j = 0, yy = y + q->y; j < q->h; j++, yy++, p += (q->w + 1) >> 1) {
                if((unsigned)yy >= DHEIGHT) continue;
                uint16_t *v = gint_vram + DWIDTH * yy + x + q->x;
                for(int i = 0; i < q->w; i++, v++) {
                    int const k = i & 1 ? p[i >> 1] & 15 : p[i >> 1] >> 4;
                    if(!k || (unsigned)(x + q->x + i) >= DWIDTH) continue;
                    if(k == 15) { *v = color; continue; }
                    if(*v != back) { back = *v; have = 0; }
                    if(!(have >> k & 1)) { have |= 1u << k; mix[k] = theme_blend(color, (uint16_t)back, (k * 32 + 7) / 15); }
                    *v = mix[k];
                }
            }
        }
        x += q->adv;
    }
    return x - x0;
}
