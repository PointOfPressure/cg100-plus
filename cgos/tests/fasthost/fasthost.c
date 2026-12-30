/* lib/scrfast.c on a PC, for v210viewtest.py: what lib/cable.c's key wait and lib/scrusb.c's interrupt do with it, one step at a time.
   stdin: a letter and its bytes. P a picture (396 x 224, big-endian): something was drawn. S n: n steps of the key wait. M n: a packet of
   n bytes from the computer (n: 2 bytes). R: read what waits, up to the end of a message: 4 bytes for its length, and it. C: the cable in or
   out. T: a second passes. Q: 5 bytes: watched, ready, late, busy, messages waiting */
#include "../../../lib/scrfast.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint16_t vram[FAST_W * FAST_H];
static uint8_t in[FAST_W * FAST_H * 2];

static int need(int n)
{
    if(fread(in, 1, (size_t)n, stdin) != (size_t)n) exit(0);
    return in[0];
}

int main(void)
{
    static fast_t *f;                   /* (static: need() may leave in the middle, and what they point to is no leak) */
    static uint8_t *room, *out;
    f = malloc(sizeof *f);
    room = malloc(FAST_ROOM);
    out = malloc(FAST_SLOT);
    bool drawn = true;
    uint32_t ms = 5;
    fast_init(f, room);
    for(int c; (c = getchar()) != EOF;) {
        if(c == 'P') {
            need(sizeof in);
            for(int i = 0; i < FAST_W * FAST_H; i++) vram[i] = (uint16_t)(in[2 * i] << 8 | in[2 * i + 1]);
            drawn = true;
        }
        else if(c == 'S') for(int n = need(1); n > 0 && f->watched; n--) {      /* (cable.c, fast_idle) */
            if(f->sending) {
                if(!fast_free(f)) break;
                fast_make(f, ms);
                f->made++;
                continue;
            }
            if(drawn || (f->again && !f->looking)) {
                if(!fast_ready(f)) break;
                drawn = false;
                fast_look(f);
            }
            if(!f->looking) break;
            for(int i = 0; i < 28; i++) {
                memcpy(fast_line(f), vram + f->row * FAST_W, FAST_W * 2);
                fast_seen(f);
            }
        }
        else if(c == 'M') {
            int n = need(2) << 8 | in[1];
            need(n);
            uint8_t *p = malloc((size_t)n + 1);     /* (its end is watched) */
            memcpy(p, in, (size_t)n);
            uint8_t *q = realloc(p, n ? (size_t)n : 1);
            fast_given(f, q, n);
            free(q);
        }
        else if(c == 'R') {
            uint8_t const *p;
            uint32_t n = 0;
            for(int k; (k = fast_next(f, 2048, &p));) {
                if(n + (uint32_t)k > FAST_SLOT) return 3;
                memcpy(out + n, p, (size_t)k);
                n += (uint32_t)k;
                if(k < 2048) break;
            }
            uint8_t const l[4] = { n >> 24, n >> 16, n >> 8, n };
            fwrite(l, 1, 4, stdout);
            fwrite(out, 1, n, stdout);
        }
        else if(c == 'C') fast_reset(f);
        else if(c == 'T') ms += 1100;
        else if(c == 'D') {
            uint8_t d[64] = { 0 };
            int type = need(2), n = fast_descriptor(type, in[1], true, d);
            putchar(n);
            fwrite(d, 1, (size_t)n, stdout);
        }
        else if(c == 'Q') {
            uint8_t const q[5] = { f->watched, fast_ready(f), fast_late(f, ms), f->looking || f->sending || f->again || drawn, (uint8_t)(f->made - f->gone) };
            fwrite(q, 1, 5, stdout);
        }
        else return 2;
        fflush(stdout);
    }
    free(out), free(room), free(f);
    return 0;
}
