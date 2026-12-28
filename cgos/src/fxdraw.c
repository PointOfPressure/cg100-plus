/* V200ANIM: fxdraw.h. Each pixel is a multiplication and a mask, two at a time: a frame has 16 ms (offfx.c). */
#include "fxdraw.h"
#include <string.h>

#define W 396

/* level l of 16: every channel times l, rounded up or down by a fine 2 x 2 pattern: cut off instead, the dark parts of a
   theme came apart into green and red bands. A run of one colour is worked out once */
#define SPREAD(v) (((v) | (v) << 16) & 0x07e0f81fu)
#define ONES 0x00200801u
__attribute__((optimize("O2")))
static void dim_row(uint16_t *o, uint16_t const *s, int l, int y)
{
    uint32_t const b0 = ONES * (y & 1 ? 14 : 2), b1 = ONES * (y & 1 ? 6 : 10);
    uint32_t *d = (uint32_t *)o, last = 0, t = 0, last2 = 0, t2 = 0;     /* (two: a fine pattern has two pairs in turn) */
    uint32_t const *p = (uint32_t const *)s;
    for(int n = W / 2; n > 0; n--) {
        uint32_t v = *p++;
        if(v == last) {}
        else if(v == last2) { uint32_t q = last, u = t; last = v; t = t2; last2 = q; t2 = u; }
        else {
            last2 = last; t2 = t;
            last = v;
#if __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__
            uint32_t a = v >> 16, b = v & 0xffff;
#else
            uint32_t b = v >> 16, a = v & 0xffff;
#endif
            a = a ? ((SPREAD(a) * l + b0) >> 4) & 0x07e0f81fu : 0;
            b = b ? ((SPREAD(b) * l + b1) >> 4) & 0x07e0f81fu : 0;
            a = (a | a >> 16) & 0xffff; b = (b | b >> 16) & 0xffff;
#if __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__
            t = a << 16 | b;
#else
            t = b << 16 | a;
#endif
        }
        *d++ = t;
    }
}

void fade_row(int ms, int y, uint16_t *o, uint16_t const *s)
{
    int l = ms >= FADE_MS ? 0 : 16 - (ms * 16 + FADE_MS / 2) / FADE_MS;
    if(l <= 0) memset(o, 0, W * 2);
    else if(l >= 16) memcpy(o, s, W * 2);
    else dim_row(o, s, l, y);
}
