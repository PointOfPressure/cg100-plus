/* V200CASIOLINK: lib/scrproto.c against a computer (v200screentest.py has the computer): lines on stdin, answers on stdout.
     c HEX        31 bytes of a command; "IN n vendor" or "OUT n vendor" or "BAD"
     i n          its bytes to the computer, as they go over the cable (n: all of them now), hex
     o HEX        its bytes from the computer
     s            its 13 bytes of status, hex
     u / g        a computer sets it up / is gone
     t ms         the clock goes on, looked at every 16 ms
     p N R        a new picture: N colours it, R: only this row is new (-1: all); taken when there is room
     r X Y W H N  a new rectangle in it: N colours it
     l N          a list that moves: all of it up by N rows, new ones below
     w            waiting for the computer now: bytes, state, packets with pixels read, "missed", looks at the screen, packets sent
     f            the picture itself, hex
     d TYPE NUM FAST     a descriptor, hex */
#include "../../../lib/scrproto.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint32_t now = 0xFFFFF000u;              /* (the clock goes round soon) */
static scr_t s;
static scr_cmd_t c;
static uint32_t at;
static uint16_t pic[SCR_H][SCR_W] __attribute__((aligned(4)));
static bool fresh;
static int made, sent;

static void hexout(uint8_t const *p, uint32_t n)
{
    for(uint32_t i = 0; i < n; i++) printf("%02x", p ? p[i] : 0);
    printf("\n");
}
static int hexin(char const *t, uint8_t *o, int max)
{
    int n = 0;
    unsigned v;
    while(n < max && sscanf(t, "%2x", &v) == 1) { o[n++] = (uint8_t)v; t += 2; }
    return n;
}
/* lib/cable.c's key wait, without its slices */
static void idle(void)
{
    scr_tick(&s, now);
    if(!scr_room(&s)) return;
    if(fresh) {
        fresh = false;
        for(int y = 0; y < SCR_H; y++) scr_row(&s, y, pic[y]);
        scr_seen(&s, now);
        made++;
    }
    if(!scr_due(&s, now) || !scr_make(&s, now)) return;
    scr_go(&s);
    sent++;
}

int main(void)
{
    uint8_t *packet = malloc(SCR_ROOM);     /* (its own block: a byte too far is seen) */
    static char line[2 * 70000];
    static uint8_t b[70000];
    scr_init(&s, packet);
    while(fgets(line, sizeof line, stdin)) {
        char *a = line + 2;
        switch(line[0]) {
        case 'c':
            at = 0;
            if(!scr_command(&s, b, hexin(a, b, 64), now, &c)) printf("BAD\n");
            else printf("%s %u %d\n", c.in ? "IN" : "OUT", (unsigned)c.n, c.vendor);
            break;
        case 'i':
            hexout(c.data, c.n);
            at = c.n;
            if(c.vendor) scr_taken(&s, c.n, now);
            break;
        case 'o': { int n = hexin(a, b, sizeof b); if(c.vendor) scr_given(&s, b, (uint32_t)n, now); at = (uint32_t)n; printf("ok\n"); break; }
        case 's': scr_status(&c, at, b); hexout(b, 13); break;
        case 'u': scr_configured(&s, now); printf("ok\n"); break;
        case 'g': scr_gone(&s); printf("ok\n"); break;
        case 't': for(int ms = atoi(a); ms > 0; ms -= 16) { now += 16; idle(); } printf("ok\n"); break;
        case 'p': {
            int n, r;
            sscanf(a, "%d %d", &n, &r);
            for(int y = 0; y < SCR_H; y++) for(int x = 0; x < SCR_W; x++) if(r < 0 || y == r) pic[y][x] = (uint16_t)(n * 40503u + (unsigned)(y * 211 + x * 7) * (unsigned)n);
            fresh = true;
            printf("ok\n");
            break;
        }
        case 'r': {
            int x0, y0, w, h, n;
            sscanf(a, "%d %d %d %d %d", &x0, &y0, &w, &h, &n);
            for(int y = y0; y < y0 + h; y++) for(int x = x0; x < x0 + w; x++) pic[y][x] = (uint16_t)(n * 40503u + (unsigned)(y * 211 + x * 7) * (unsigned)n);
            fresh = true;
            printf("ok\n");
            break;
        }
        case 'l': {
            int n = atoi(a);
            static unsigned next = 1;
            memmove(pic, pic[n], (size_t)(SCR_H - n) * sizeof pic[0]);
            for(int y = SCR_H - n; y < SCR_H; y++) { next++; for(int x = 0; x < SCR_W; x++) pic[y][x] = (uint16_t)(next * 40503u + (unsigned)x * next * 7u); }
            fresh = true;
            printf("ok\n");
            break;
        }
        case 'f': for(int y = 0; y < SCR_H; y++) for(int x = 0; x < SCR_W; x++) printf("%04x", pic[y][x]); printf("\n"); break;
        case 'w': printf("%u %d %u %d %d %d\n", (unsigned)s.out_n, s.state, (unsigned)s.pics, s.missed, made, sent); break;
        case 'd': { int t, n, f; sscanf(a, "%d %d %d", &t, &n, &f); n = scr_descriptor(t, n, f, b); hexout(b, (uint32_t)n); break; }
        }
        fflush(stdout);
    }
    free(packet);
    return 0;
}
