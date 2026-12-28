/* V210PACK: packs CGOS.g3a's image (cgos/tools/packcore.py) in 16 bit words: an eighth bigger than lzpack.c's bytes, unpacked four times as fast,
   which counts at every start. cgos/stub/unlzw.S unpacks it on the calculator, unwords() in unlz.py on the PC.
   A program for the PC: lzwords IN OUT BLOCK PRICE: a stream for each BLOCK bytes, whose matches may lie in the blocks before it; how long each is,
   is printed. PRICE: a token costs so many 16ths of a byte more than it is long: fewer and longer ones

   A token is a word: 1 bit far, 2 bits literals (3: and more), 3 bits match (7: and more), 10 bits distance. After it, in this order:
     more literals: a word that is added, up to 65535
     the literals, words
     far: a word, the low 16 bits of the distance; the token's 10 are above them
     more match: a word that is added; 0: no match, the stream ends here
   A match is 2 words longer than it says, a far one 3, and with "more" one more still, as 0 is taken. Its distance is in words, from 1 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

enum { NEAR = 1023, FAR = 1 << 26, DEEP = 4000, LONG = 4000, NONE = 1 << 30, W = 32 };       /* (costs are in 16ths of a byte) */
typedef struct { int off, len; } match;
typedef struct { int cost, lit, off, len; } step;       /* the cheapest way to a place that ends in a match: literals before it, the match */

static uint16_t *o;

int main(int argc, char **argv)
{
    FILE *f = argc == 5 ? fopen(argv[1], "rb") : NULL;
    if(!f) return 2;
    fseek(f, 0, SEEK_END);
    int bytes = (int)ftell(f), n = bytes / 2, block = atoi(argv[3]) / 2, price = W + atoi(argv[4]);     /* (of a token) */
    rewind(f);
    if(bytes & 1 || block < 1) return 2;
    uint16_t *d = calloc(2, n + 8), *z = malloc(2 * (n + n / 100 + 64 + 8 * (n / block)));
    for(int i = 0; i < n; i++) { int a = fgetc(f); d[i] = (uint16_t)(a << 8 | fgetc(f)); }
    enum { H = 18 };
    int *head = malloc(sizeof(int) << H), *prev = malloc(sizeof(int) * (n + 1));
    for(int i = 0; i < 1 << H; i++) head[i] = -1;
    static match m[LONG + 2];
    step *at = malloc(sizeof(step) * (n + 1)), *way = malloc(sizeof(step) * (n + 1));
    o = z;
    for(int first = 0, end; first < n; first = end) {
        end = n - first < block ? n : first + block;
        for(int i = first; i <= end; i++) at[i].cost = NONE;
        at[first] = (step){ 0, 0, 0, 0 };
        /* the cheapest ways here that end in one literal, in two, in three or more (those cost a word) */
        struct { int cost, lit; } run[4] = { [1 ... 3] = { NONE, 0 } };
        for(int i = first; i < end; i++) {
            int max = end - i < LONG ? end - i : LONG, ms = 0, best = 1;
            /* the matches that begin here, each longer than all that are nearer */
            if(max >= 2) {
                uint32_t h = ((uint32_t)d[i] << 16 | d[i + 1]) * 2654435761u >> (32 - H);
                for(int c = head[h], k = 0; c >= 0 && i - c < FAR && k < DEEP && best < max; c = prev[c], k++) {
                    if(d[c] != d[i] || d[c + best] != d[i + best]) continue;
                    int l = 0;
                    while(l < max && d[c + l] == d[i + l]) l++;
                    if(l > best) m[ms++] = (match){ i - c, best = l };
                }
                prev[i] = head[h];
                head[h] = i;
            }
            run[0].cost = at[i].cost;
            for(int s = 0; s < 4; s++) {
                if(run[s].cost >= NONE) continue;
                for(int j = 0, k = 2; j < ms; j++) {
                    int far = m[j].off > NEAR, c0 = run[s].cost + price + (far ? W : 0);
                    if(k < 2 + far) k = 2 + far;
                    for(; k <= m[j].len; k++) {
                        if(k > 300 && k < m[j].len) k = m[j].len;
                        int c = c0 + (k - 2 - far >= 7 ? W + (price - W) / 2 : 0);
                        if(c < at[i + k].cost) at[i + k] = (step){ c, run[s].lit, m[j].off, k };
                    }
                }
            }
            if(run[3].cost < NONE) { run[3].cost += W; run[3].lit++; }
            int c = run[2].cost < NONE ? run[2].cost + 2 * W + (price - W) / 2 : NONE;
            if(c <= run[3].cost && c < NONE) { run[3].cost = c; run[3].lit = 3; }
            for(int s = 2; s; s--) { run[s].cost = run[s - 1].cost < NONE ? run[s - 1].cost + W : NONE; run[s].lit = s; }
        }
        /* the way there, from its end */
        int steps = 0, tail = 0, least = at[end].cost;
        for(int s = 1; s < 4; s++) if(run[s].cost < least) { least = run[s].cost; tail = run[s].lit; }
        for(int i = end - tail; i > first; i -= at[i].len + at[i].lit) way[steps++] = at[i];
        uint16_t const *from = d + first, *began = o;
        while(steps--) {
            step s = way[steps];
            int far = s.off > NEAR, l = s.len - 2 - far;
            *o++ = (uint16_t)(far << 15 | (s.lit < 3 ? s.lit : 3) << 13 | (l < 7 ? l : 7) << 10 | (far ? s.off >> 16 : s.off));
            if(s.lit >= 3) *o++ = (uint16_t)(s.lit - 3);
            memcpy(o, from, 2 * s.lit);
            o += s.lit;
            if(far) *o++ = (uint16_t)s.off;
            if(l >= 7) *o++ = (uint16_t)(l - 6);
            from += s.lit + s.len;
        }
        *o++ = (uint16_t)((tail < 3 ? tail : 3) << 13 | 7 << 10);
        if(tail >= 3) *o++ = (uint16_t)(tail - 3);
        memcpy(o, from, 2 * tail);
        o += tail;
        *o++ = 0;
        printf("%d\n", (int)(o - began) * 2);
    }
    FILE *g = fopen(argv[2], "wb");
    if(!g) return 1;
    for(uint16_t const *p = z; p < o; p++) { fputc(*p >> 8, g); fputc(*p & 255, g); }
    return fclose(g);
}
