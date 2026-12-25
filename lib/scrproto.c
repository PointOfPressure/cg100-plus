/* cg: Screen Receiver, what is said over the cable: scrproto.h. Written from how OS 02.20 behaves; none of its code or tables. */
#include "scrproto.h"
#include <string.h>

enum { SCR_SENSE_NOMEDIUM, SCR_SENSE_UNKNOWN };

static void be32(uint8_t *p, uint32_t v) { p[0] = v >> 24; p[1] = v >> 16; p[2] = v >> 8; p[3] = v; }
static void le32(uint8_t *p, uint32_t v) { p[3] = v >> 24; p[2] = v >> 16; p[1] = v >> 8; p[0] = v; }
static uint32_t rd_be32(uint8_t const *p) { return (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 8 | p[3]; }
static uint32_t rd_le32(uint8_t const *p) { return (uint32_t)p[3] << 24 | (uint32_t)p[2] << 16 | (uint32_t)p[1] << 8 | p[0]; }
static void hex(uint8_t *p, uint32_t v, int digits)
{
    while(digits-- > 0) { p[digits] = (uint8_t)"0123456789ABCDEF"[v & 15]; v >>= 4; }
}

//--- The stream ------------------------------------------------------------------------

/* "who is there": its type, five characters, and the check sum: two digits of minus the sum of all after the first byte */
static uint8_t const check_packet[8] = { 0x16, 'C', 'A', 'L', '0', '0', 'D', '0' };

void scr_init(scr_t *s, uint8_t *room)
{
    uint8_t *packet = room + (4 - SCR_HEAD % 4) % 4;    /* (the rows are compared and copied by words) */
    memset(s, 0, sizeof *s);
    s->packet = packet;
    memset(packet, 0, SCR_PACKET);
    memcpy(packet, "\x0BTYPZ2", 6);
    hex(packet + 6, SCR_PIXELS, 8);
    hex(packet + 14, SCR_H, 4);
    hex(packet + 18, SCR_W, 4);
    memcpy(packet + 22, "1RC2", 4);                     /* RGB565, the high byte first */
}

void scr_gone(scr_t *s)
{
    s->state = SCR_OFF;
    s->out = NULL;
    s->out_n = 0;
    s->pic = s->missed = s->known = false;
    s->in_n = 0;
}

void scr_configured(scr_t *s, uint32_t now)
{
    scr_gone(s);
    s->out = check_packet;
    s->out_n = sizeof check_packet;
    s->heard = now;
    s->whole = true;
    s->state = SCR_CHECK;
}

void scr_taken(scr_t *s, uint32_t n, uint32_t now)
{
    if(n > s->out_n) n = s->out_n;
    s->out += n;
    s->out_n -= n;
    s->heard = now;
    if(!n || s->out_n) return;
    if(s->pic) { s->pic = false; s->pics++; }
    else s->asked = now;
}

/* Its answer: 0x06, five characters (its version), the check sum. What else it sends means nothing to us */
void scr_given(scr_t *s, uint8_t const *p, uint32_t n, uint32_t now)
{
    s->heard = now;
    while(n--) {
        uint8_t b = *p++;
        if(!s->in_n && b != 0x06) continue;
        s->in[s->in_n++] = b;
        if(s->in_n < 8) continue;
        s->in_n = 0;
        uint8_t sum = 0, want[2];
        for(int i = 1; i < 6; i++) sum += s->in[i];
        hex(want, (uint8_t)-sum, 2);
        if(!memcmp(want, s->in + 6, 2) && s->state == SCR_CHECK && !s->out_n) { s->state = SCR_READY; s->known = true; }
    }
}

void scr_tick(scr_t *s, uint32_t now)
{
    if(s->state == SCR_CHECK && !s->out_n && s->known && (int32_t)(now - s->asked) >= SCR_KNOWN_MS) s->state = SCR_READY;
    if(s->state == SCR_CHECK && !s->out_n && !s->missed && (int32_t)(now - s->asked) >= SCR_ASK_MS) {
        s->out = check_packet;
        s->out_n = sizeof check_packet;
    }
    if(s->state != SCR_OFF && !s->missed && (int32_t)(now - s->heard) >= SCR_QUIET_MS) {
        /* the program was closed, in the middle of a picture perhaps: the rest is of no use to the next one */
        s->missed = true;
        if(s->pic) { s->pic = false; s->out_n = 0; }
        s->whole = true;
    }
}

bool scr_room(scr_t const *s, uint32_t now)
{
    return s->state == SCR_READY && !s->missed && !s->out_n && (!s->pics || (int32_t)(now - s->began) >= SCR_GAP_MS);
}

void scr_row(scr_t *s, int y, uint16_t const *px)
{
    uint8_t *d = s->packet + SCR_HEAD + y * SCR_W * 2;
#if __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__
    uint16_t const *src = px;
#else
    uint16_t src[SCR_W];
    for(int x = 0; x < SCR_W; x++) src[x] = (uint16_t)(px[x] << 8 | px[x] >> 8);
#endif
    if(!memcmp(d, src, SCR_W * 2)) return;
    memcpy(d, src, SCR_W * 2);
    uint8_t sum = 0;
    for(int i = 0; i < SCR_W * 2; i++) sum += d[i];
    s->row_sum[y] = sum;
    s->changed = true;
}

bool scr_send(scr_t *s, uint32_t now)
{
    if(!s->changed && !s->whole) return false;
    uint8_t sum = 0;
    for(int i = 1; i < SCR_HEAD; i++) sum += s->packet[i];
    for(int y = 0; y < SCR_H; y++) sum += s->row_sum[y];
    hex(s->packet + SCR_PACKET - 2, (uint8_t)-sum, 2);
    s->changed = s->whole = false;
    s->began = now;
    s->pic = true;
    s->out = s->packet;
    s->out_n = SCR_PACKET;
    return true;
}

//--- The drive's commands --------------------------------------------------------------

bool scr_command(scr_t *s, uint8_t const *b, int n, uint32_t now, scr_cmd_t *c)
{
    memset(c, 0, sizeof *c);
    if(n != 31 || memcmp(b, "USBC", 4) || b[13] || b[14] < 1 || b[14] > 16) return false;
    uint8_t const *cdb = b + 15;
    c->tag = rd_le32(b + 4);
    c->len = rd_le32(b + 8);
    c->in = (b[12] & 0x80) != 0;
    c->data = c->small;
    bool bad = false;
    uint32_t room = 0;                                  /* the answer, never more than what is asked for */
    switch(cdb[0]) {
    case 0x00:                                          /* ready? never: no medium */
        bad = true;
        break;
    case 0x03:                                          /* what was wrong */
        c->small[0] = 0x70;
        c->small[2] = s->sense == SCR_SENSE_UNKNOWN ? 5 : 2;
        c->small[7] = 10;
        c->small[12] = s->sense == SCR_SENSE_UNKNOWN ? 0x20 : 0x3A;
        s->sense = SCR_SENSE_NOMEDIUM;
        c->n = 18;
        break;
    case 0x12:                                          /* who are you: the drive Casio's program looks for */
        c->small[1] = 0x80;
        c->small[3] = 1;
        c->small[4] = 0x75;
        memcpy(c->small + 8, "CASIO", 5);
        memcpy(c->small + 16, "ColorGraph", 10);
        memcpy(c->small + 32, "1.00", 4);
        c->n = 36;
        break;
    case 0x1A:                                          /* mode pages: none */
        c->small[0] = 3;
        c->n = 4;
        break;
    case 0x5A:
        c->small[1] = 6;
        c->n = 8;
        break;
    case 0x1B: case 0x1E:                               /* eject, lock */
        break;
    case 0x23:                                          /* which sizes: no medium in it */
        c->small[3] = 8;
        c->small[8] = 3;
        c->small[10] = 2;
        c->n = 12;
        break;
    case 0x25: case 0x28: case 0x2A: case 0x2E: case 0x2F:      /* its size, its blocks */
        bad = true;
        break;
    case 0xC0:                                          /* how much waits, how much may come */
        if(s->missed) {                                 /* back after a silence: another program perhaps, from the beginning */
            bool known = s->known;
            scr_configured(s, now);
            s->known = known;
        }
        s->heard = now;
        c->small[0] = 0xD0;
        be32(c->small + 4, s->out_n > SCR_WAITING ? SCR_WAITING : s->out_n);
        be32(c->small + 8, SCR_WAITING);
        c->n = 16;
        break;
    case 0xC1:
        room = rd_be32(cdb + 4);
        c->vendor = true;
        c->data = s->out;
        c->n = s->out_n > SCR_WAITING ? SCR_WAITING : s->out_n;
        if(c->n > room) c->n = room;
        s->heard = now;
        break;
    case 0xC2:
        c->vendor = true;
        c->n = c->len;
        s->heard = now;
        break;
    default:
        s->sense = SCR_SENSE_UNKNOWN;
        c->status = 1;
    }
    if(bad) { s->sense = SCR_SENSE_NOMEDIUM; c->status = 1; }
    if(c->status) c->n = 0;
    if(cdb[0] == 0xC1 && !c->in) { c->n = 0; c->vendor = false; c->status = 1; }
    if(cdb[0] == 0xC2 && c->in) { c->n = 0; c->vendor = false; c->status = 1; }
    if(c->in) {
        /* A failed one has zeros for the whole of what was asked for: no pipe has to be stopped and started again */
        if(c->status) { c->n = c->len; c->data = NULL; }
        if(c->n > c->len) c->n = c->len;
    }
    else c->n = c->len;                                 /* all it brings is taken, wanted or not */
    return true;
}

void scr_status(scr_cmd_t const *c, uint32_t done, uint8_t out[13])
{
    memcpy(out, "USBS", 4);
    le32(out + 4, c->tag);
    le32(out + 8, c->status ? c->len : c->len - (done > c->len ? c->len : done));
    out[12] = c->status;
}

//--- Who is on the cable ---------------------------------------------------------------

/* As Casio's: vendor and product, one interface, the drive's class, end points 0x01 and 0x82 */
int scr_descriptor(int type, int num, bool fast, uint8_t out[64])
{
    static uint8_t const device[18] = { 18, 1, 0x00, 0x02, 0, 0, 0, 64, 0xCF, 0x07, 0x02, 0x61, 0x00, 0x01, 1, 2, 0, 1 };
    static uint8_t const other[10] = { 10, 6, 0x00, 0x02, 0, 0, 0, 64, 1, 0 };
    static uint8_t const config[32] = { 9, 2, 32, 0, 1, 1, 0, 0xC0, 50,  9, 4, 0, 0, 2, 8, 6, 0x50, 0,
        7, 5, 0x01, 2, 64, 0, 0,  7, 5, 0x82, 2, 64, 0, 0 };
    static char const *const text[] = { "CASIO", "fx-CG100 Screen Receiver" };
    if(type == 1 && !num) { memcpy(out, device, sizeof device); return sizeof device; }
    if(type == 6 && !num) { memcpy(out, other, sizeof other); return sizeof other; }
    if((type == 2 || type == 7) && !num) {
        memcpy(out, config, sizeof config);
        out[1] = (uint8_t)type;
        if(fast == (type == 2)) { out[22] = out[29] = 0; out[23] = out[30] = 2; }       /* 512 */
        return sizeof config;
    }
    if(type == 3 && !num) { memcpy(out, "\x04\x03\x09\x04", 4); return 4; }
    if(type == 3 && num <= 2) {
        char const *t = text[num - 1];
        int n = 2;
        for(; *t; t++) { out[n++] = (uint8_t)*t; out[n++] = 0; }
        out[0] = (uint8_t)n;
        out[1] = 3;
        return n;
    }
    return 0;
}
