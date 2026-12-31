/* V210FONTS: ... as its small maths font, and the big signs. A pack of CGFONT.CGP */
#include "rfont.h"
#include "readfont_cell.h"
#include "readfont_signs.h"
#define RC_NAME rfont_m
#include "rfont_cell.h"

/* rows y to y + n - 1 (the panel's) of a sign, row[k]: which of its own is drawn there */
void rfont_sign(int sign, int x, int y, uint8_t const *row, int n, uint16_t color, rf_clip_t const *clip)
{
    uint16_t mix[16];
    uint32_t have = 0, back = 0x10000;
    int const w = rf_signs[sign].w, wide = (w + 1) >> 1;
    for(int k = 0; k < n; k++, y++) {
        if(y < clip->y0 || y > clip->y1 || row[k] >= rf_signs[sign].h) continue;
        uint8_t const *const p = rf_signs_px + rf_signs[sign].at + wide * row[k];
        RC_ROW(p, w, x, y)
    }
}
