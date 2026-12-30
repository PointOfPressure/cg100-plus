/* E-CON5's link, the part that is the same on both ends (docs/ECON5.md). Plain C: the ESP32 sketch, the calculator's
   app and the simulator's fake box all build from this one file.

   Lines of text, each "words*XX\n" (XX: the XOR of the characters before the *, in hex). The calculator only asks and
   the sensor box only answers, so nothing arrives while the calculator draws its screen. A channel is any number from 0
   up: what it measures is the box's own code. A value is in thousandths (1.65 V is 1650), "-" where there is none.
     ?                               ECON 2 <shortest interval in us>
     R n1 n2 n3                      V <v1> <v2> <v3>              (-1 for a channel: that column is not used)
     S n period_us c1 c2 c3 t lvl up OK, or ERR <why>     (t: the column, 0-2, whose level starts it, -1: at once;
                                                           lvl in thousandths; up 1 rising, 0 falling, 2 either)
     G i                             D <i> <v1> <v2> <v3>, up to EC_BATCH of them, then N <taken> <W|R|F>
     X                               OK                                                        (stop)             */
#ifndef ECON_CORE_H
#define ECON_CORE_H

#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define EC_BAUD      38400
#define EC_COLS      3           /* channels measured at once */
#define EC_CH_MAX    9999        /* the largest channel number */
#define EC_MAX       999         /* samples: a list's limit */
#define EC_BATCH     8
#define EC_LINE      64
#define EC_NONE      INT32_MIN

static inline uint8_t ec_sum(char const *s, int n)
{
    uint8_t x = 0;
    for(int i = 0; i < n; i++) x ^= (uint8_t)s[i];
    return x;
}
/* "text" as it goes on the wire; out needs strlen(text) + 5 */
static inline void ec_frame(char const *text, char *out)
{
    static char const hex[] = "0123456789ABCDEF";
    int n = (int)strlen(text);
    uint8_t x = ec_sum(text, n);
    memcpy(out, text, n);
    out[n] = '*'; out[n + 1] = hex[x >> 4]; out[n + 2] = hex[x & 15]; out[n + 3] = '\n'; out[n + 4] = 0;
}
static inline int ec_hex(char c) { return c >= '0' && c <= '9' ? c - '0' : c >= 'A' && c <= 'F' ? c - 'A' + 10 : -1; }
/* A received line (without its newline) checked and cut at the *; 0: damaged */
static inline int ec_check(char *line)
{
    int n = (int)strlen(line);
    while(n && (line[n - 1] == '\r' || line[n - 1] == '\n')) line[--n] = 0;
    if(n < 4 || line[n - 3] != '*') return 0;
    int hi = ec_hex(line[n - 2]), lo = ec_hex(line[n - 1]);
    if(hi < 0 || lo < 0 || ec_sum(line, n - 3) != (hi << 4 | lo)) return 0;
    line[n - 3] = 0;
    return 1;
}
/* " 12 -1 - 3300" -> numbers, a lone "-" is EC_NONE; how many were read (at most max) */
static inline int ec_nums(char const *s, int32_t *v, int max)
{
    int n = 0;
    while(n < max) {
        while(*s == ' ') s++;
        int neg = *s == '-';
        if(neg) s++;
        if(*s < '0' || *s > '9') {
            if(!neg) break;
            v[n++] = EC_NONE;
            continue;
        }
        int32_t x = 0;
        while(*s >= '0' && *s <= '9') { if(x < 200000000) x = x * 10 + (*s - '0'); s++; }
        v[n++] = neg ? -x : x;
    }
    return n;
}
/* a value as it is sent, and back */
static inline int32_t ec_pack(float x)
{
    if(!(x > -2000000.0f && x < 2000000.0f)) return EC_NONE;       /* (NAN too) */
    return (int32_t)(x * 1000.0f + (x < 0 ? -0.5f : 0.5f));
}

#ifndef ECON_NO_DEVICE
/* The sensor box. The caller sets min_us, read and micros, then ec_init; after that ec_rx for each byte that came,
   ec_poll as often as it can, and ec_tx for the next byte to send (-1: none). Only read() may wait. */
#define EC_OUT 640
typedef struct {
    uint32_t min_us;                        /* the shortest interval the sensors can keep */
    float (*read)(int channel);             /* NAN: there is no such channel */
    uint32_t (*micros)(void);

    char in[EC_LINE];
    int in_n;
    char out[EC_OUT];
    int out_head, out_tail;
    char state;                             /* 0 idle, 'W' for the trigger, 'R' running, 'F' finished */
    int n, have;
    uint32_t period, due;
    int ch[EC_COLS];
    int trig, trig_up;
    int32_t trig_level, trig_was;
    int32_t data[EC_MAX][EC_COLS];
} ec_dev_t;

static inline void ec_init(ec_dev_t *d)
{
    d->in_n = d->out_head = d->out_tail = 0;
    d->state = 0;
    d->n = d->have = 0;
}
static inline void ec_put(ec_dev_t *d, char const *text)
{
    char f[EC_LINE + 8];
    ec_frame(text, f);
    for(char const *p = f; *p; p++) {
        int next = (d->out_head + 1) % EC_OUT;
        if(next == d->out_tail) return;
        d->out[d->out_head] = *p;
        d->out_head = next;
    }
}
static inline int ec_tx(ec_dev_t *d)
{
    if(d->out_head == d->out_tail) return -1;
    int c = (uint8_t)d->out[d->out_tail];
    d->out_tail = (d->out_tail + 1) % EC_OUT;
    return c;
}
static inline int32_t ec_read(ec_dev_t *d, int channel)
{
    return channel < 0 || channel > EC_CH_MAX ? EC_NONE : ec_pack(d->read(channel));
}
/* "D 5 1650 - -40" */
static inline void ec_values(char *t, int size, char const *head, int32_t const *v)
{
    int n = snprintf(t, size, "%s", head);
    for(int c = 0; c < EC_COLS; c++)
        n += v[c] == EC_NONE ? snprintf(t + n, size - n, " -") : snprintf(t + n, size - n, " %ld", (long)v[c]);
}
static inline void ec_command(ec_dev_t *d, char *s)
{
    char t[EC_LINE], head[16];
    int32_t v[8], now[EC_COLS];
    if(!strcmp(s, "?")) {
        snprintf(t, sizeof t, "ECON 2 %lu", (unsigned long)d->min_us);
        ec_put(d, t);
    }
    else if(s[0] == 'R' && ec_nums(s + 1, v, 3) == 3) {
        for(int c = 0; c < EC_COLS; c++) now[c] = ec_read(d, (int)v[c]);
        ec_values(t, sizeof t, "V", now);
        ec_put(d, t);
    }
    else if(s[0] == 'S' && ec_nums(s + 1, v, 8) == 8) {
        if(v[0] < 1 || v[0] > EC_MAX) { ec_put(d, "ERR count"); return; }
        if(v[1] < (int32_t)d->min_us) { ec_put(d, "ERR rate"); return; }
        if(v[5] >= EC_COLS || (v[5] >= 0 && v[2 + v[5]] < 0)) { ec_put(d, "ERR channel"); return; }
        d->n = (int)v[0];
        d->period = (uint32_t)v[1];
        for(int c = 0; c < EC_COLS; c++) d->ch[c] = (int)v[2 + c];
        d->trig = (int)v[5];
        d->trig_level = v[6];
        d->trig_up = v[7] == 2 ? 2 : v[7] != 0;
        d->have = 0;
        d->state = d->trig < 0 ? 'R' : 'W';
        if(d->state == 'W') d->trig_was = ec_read(d, d->ch[d->trig]);
        d->due = d->micros();
        ec_put(d, "OK");
    }
    else if(s[0] == 'G' && ec_nums(s + 1, v, 1) == 1) {
        for(int i = v[0] < 0 ? 0 : (int)v[0], k = 0; i < d->have && k < EC_BATCH; i++, k++) {
            snprintf(head, sizeof head, "D %d", i);
            ec_values(t, sizeof t, head, d->data[i]);
            ec_put(d, t);
        }
        snprintf(t, sizeof t, "N %d %c", d->have, d->state ? d->state : 'F');
        ec_put(d, t);
    }
    else if(!strcmp(s, "X")) {
        d->state = 0;
        ec_put(d, "OK");
    }
    else ec_put(d, "ERR what");
}
static inline void ec_rx(ec_dev_t *d, char c)
{
    if(c != '\n') {
        if(d->in_n < EC_LINE - 1) d->in[d->in_n++] = c;
        return;
    }
    d->in[d->in_n] = 0;
    d->in_n = 0;
    if(!d->in[0]) return;
    if(ec_check(d->in)) ec_command(d, d->in);
    else ec_put(d, "ERR sum");
}
static inline void ec_poll(ec_dev_t *d)
{
    if(d->state == 'W') {
        int32_t v = ec_read(d, d->ch[d->trig]), was = d->trig_was, level = d->trig_level;
        bool rose = d->trig_up != 0 && was < level && v >= level, fell = d->trig_up != 1 && was > level && v <= level;
        if(v != EC_NONE && was != EC_NONE && (rose || fell)) {
            d->state = 'R';
            d->due = d->micros();
        }
        d->trig_was = v;
    }
    /* sample i at i periods from the start; late ones are caught up one a call */
    if(d->state == 'R' && (int32_t)(d->micros() - d->due) >= 0) {
        for(int c = 0; c < EC_COLS; c++) d->data[d->have][c] = ec_read(d, d->ch[c]);
        d->due += d->period;
        if(++d->have >= d->n) d->state = 'F';
    }
}
#endif
#endif
