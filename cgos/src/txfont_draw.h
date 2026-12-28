/* V210TEX: a size of the letters of maths: measured or drawn. In each of txfont_15.c ... txfont_28.c, after its letters (made by tools/mktexfont.py), as
   rfont_draw.h is for the words: each is a pack of its own in CGFONT.CGP, so only the sizes in use take memory.

   Bold Maths, and what has no bold letter of its own: a pixel takes 3/8 of what the one at its left or right has more, 3/16 of the one above or below: as if
   every stroke were .7 pixels wider. A second set of letters would be sharper by a trace and take 90 KB */
#include <gint/display.h>
#include <string.h>
#include "osfont.h"
#include "theme.h"

#define TX_PUT(P, k) { \
    if((k) == 15) *(P) = color; \
    else { \
        if(*(P) != back) { back = *(P); have = 0; } \
        if(!(have >> (k) & 1)) { have |= 1u << (k); mix[k] = theme_blend(color, (uint16_t)back, ((k) * 32 + 7) / 15); } \
        *(P) = mix[k]; } }
#define FAT_W 80                            /* (the widest and highest, and a pixel more at each side) */
#define FAT_H 72
__attribute__((optimize("O2")))
void TX_NAME(TX_ARGS)
{
    if(!draw) { *g = tx_glyphs[id - 1]; return; }
    uint16_t mix[16];
    uint32_t have = 0, back = 0x10000;
    uint8_t fat[FAT_W + 2], rows[3][FAT_W + 2];
    for(; n > 0; n--, draw++) {
        if(draw->kind > TP_FAT || draw->set != set) continue;
        tx_glyph_t const *q = &tx_glyphs[draw->id - 1];
        uint8_t const *p = tx_px + 2 * q->at;
        int const wide = (q->w + 1) >> 1;
        int X = x + draw->x + q->x, Y = y + draw->y + q->y;
        if(!bold && draw->kind == TP_LETTER) {
            if(X > clip->x1 || X + q->w <= clip->x0) continue;
            bool const whole = X >= clip->x0 && X + q->w - 1 <= clip->x1;
            for(int j = 0; j < q->h; j++, Y++, p += wide) {
                if(Y < clip->y0 || Y > clip->y1) continue;
                uint16_t *v = gint_vram + DWIDTH * Y + X;
                if(whole) {
                    for(uint8_t const *e = p + wide, *r = p; r < e; v += 2) {
                        int const two = *r++;
                        if(!two) continue;
                        if(two >> 4) TX_PUT(v, two >> 4)
                        if(two & 15) TX_PUT((v + 1), two & 15)
                    }
                    continue;
                }
                for(int i = 0; i < q->w; i++, v++) {
                    int const k = i & 1 ? p[i >> 1] & 15 : p[i >> 1] >> 4;
                    if(k && X + i >= clip->x0 && X + i <= clip->x1) TX_PUT(v, k)
                }
            }
            continue;
        }
        int const w = q->w;
        if(!w || w > FAT_W - 2 || q->h > FAT_H - 2) continue;
        memset(rows, 0, sizeof rows);
        uint8_t *a = rows[0], *b = rows[1], *c = rows[2];      /* the row above, this one, the one below; a column of nothing on each side */
        for(int j = -1; j <= q->h; j++) {
            uint8_t *const t = a; a = b; b = c; c = t;
            memset(c, 0, (size_t)w + 4);
            if(j + 1 < q->h) { for(int i = 0; i < w; i++) c[i + 2] = i & 1 ? p[i >> 1] & 15 : p[i >> 1] >> 4; p += wide; }
            if(Y + j < clip->y0 || Y + j > clip->y1) continue;
            uint16_t *const line = gint_vram + DWIDTH * (Y + j) + X - 2;
            for(int i = 1; i <= w + 2; i++) {
                int const m = b[i], l = b[i - 1] - m, r = b[i + 1] - m, u = a[i] - m, d = c[i] - m;
                int k = 16 * m + 8 + (l > 0 ? 6 * l : 0) + (r > 0 ? 6 * r : 0) + (u > 0 ? 3 * u : 0) + (d > 0 ? 3 * d : 0);
                k >>= 4;
                fat[i] = (uint8_t)(k > 15 ? 15 : k);
            }
            for(int i = 1; i <= w + 2; i++) if(fat[i] && X - 2 + i >= clip->x0 && X - 2 + i <= clip->x1) TX_PUT((line + i), fat[i])
        }
    }
}
