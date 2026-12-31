/* V103PERF (v103perftest.py letters): the reading letters (rfont_draw.h) against a loop that takes each pixel: every letter of the three sizes
   and two weights, on made-up backgrounds, also over the screen's edges */
#include <stdint.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#include "../src/rfont.h"
#include FONT                                   /* (-DFONT='"../src/readfont_small.h"') */
#define RF_NAME letters
#include "../src/rfont_draw.h"
uint16_t gint_vram[DWIDTH * DHEIGHT];
os_ink_t rf_ink;
static uint16_t b[DWIDTH * DHEIGHT];
/* (stand-ins: any function of the three will do; Casio's own letters are not looked at) */
uint16_t theme_blend(uint16_t c, uint16_t back, int k) { return (uint16_t)(c * 31 + back * 7 + k * 1021); }
int os_casio_raw(int x, int y, osfont_t f, uint16_t c, char const *s, int draw) { return x; }
int os_text_raw(int x, int y, osfont_t f, uint16_t c, char const *s) { return 0; }
int os_text_raw_width(osfont_t f, char const *s) { return 7; }
static uint32_t rnd(void) { static uint32_t s = 1; s ^= s << 13; s ^= s >> 17; return s ^= s << 5; }
static int bad, n;

static void plain(rf_glyph_t const *q, uint8_t const *p, int x, int y, uint16_t color)
{
    p += 2 * q->at;
    for(int j = 0; j < q->h; j++, p += (q->w + 1) >> 1) for(int i = 0; i < q->w; i++) {
        int const k = i & 1 ? p[i >> 1] & 15 : p[i >> 1] >> 4, X = x + q->x + i, Y = y + q->y + j;
        if(!k || X < 0 || X >= DWIDTH || Y < 0 || Y >= DHEIGHT) continue;
        b[DWIDTH * Y + X] = k == 15 ? color : theme_blend(color, b[DWIDTH * Y + X], (k * 32 + 7) / 15);
    }
}
static int const codes[5] = { 0, 0xe5, 0xe6, 0xe8, 0x7f };
int main(void)
{
    uint16_t *a = gint_vram;
    for(int bold = 0; bold < 2; bold++) for(int page = 0; page < 5; page++) for(int c = 1; c < 256; c++) {
        int const g = rf_index[page][c];
        if(!g || (!page && (c >= 0xe5 || c == 0x7f))) continue;
        rf_glyph_t const *q = &(bold ? rf_bold : rf_regular)[g - 1];
        for(int t = 0; t < 12; t++) {
            int const x = t < 6 ? 20 + (int)(rnd() % 340) : t < 9 ? (int)(rnd() % 24) - 12 : DWIDTH - (int)(rnd() % 20), y = t & 1 ? (int)(rnd() % 240) : 60;
            uint16_t const color = rnd(), one = rnd();
            for(int i = 0; i < DWIDTH * DHEIGHT; i++) a[i] = b[i] = t % 3 ? one : rnd() & 0x0101;
            char const s[3] = { page ? codes[page] : c, page ? c : 0, 0 };
            int const w = letters(x, y, color, s, bold, 1);
            plain(q, bold ? rf_bold_px : rf_regular_px, x, y, color);
            n++;
            if(memcmp(a, b, sizeof b) || w != q->adv || w != letters(x, y, color, s, bold, 0)) bad++;
        }
    }
    printf("%d letters, %d wrong\n", n, bad);
    return bad != 0;
}
