/* The requests a computer begins with, against lib/scrusb.c's interrupt, for v211usbtest.py: does each get its own answer, however soon
   after the one before it comes? After the module's manual (R8A66597): a SETUP is never refused; it puts its 8 bytes in the registers, sets
   VALID and CTRT, and PID to NAK; while VALID is set PID can't be changed; a flag is cleared by writing 0, a 1 changes nothing; CTRT is
   also set by the status stage and by the end of a transfer.
   scrusbhost MODE GAP: GAP moments between a transfer's end and the next request. MODE 0: as above. 1: each request is sent twice, the
   second GAP moments after the first (its acknowledgement was lost). 2: the computer gives a request up after GAP moments, and sends the
   next. Prints the requests answered, lost and answered wrong. */
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <gint/mpu/usb.h>
#include <gint/drivers.h>

Module SH7305_USB;
static uint16_t reg[0x104 / 2];
static uint8_t fifo[256];
static int fifo_n;
static bool full;                               /* told to send, not fetched */

enum { VALID = 8, CTRT = 0x800 };
static struct Req { uint8_t type, req; uint16_t val, ind, len; } const list[] = {
    { 0x80, 6, 0x0100, 0, 8 }, { 0x80, 6, 0x0100, 0, 18 }, { 0x80, 6, 0x0302, 0x409, 2 }, { 0x80, 6, 0x0302, 0x409, 64 },
    { 0x80, 6, 0x0301, 0x409, 2 }, { 0x80, 6, 0x0301, 0x409, 12 }, { 0x80, 6, 0x0200, 0, 9 }, { 0x80, 6, 0x0200, 0, 32 },
    { 0x00, 9, 1, 0, 0 }, { 0x80, 8, 0, 0, 1 } };
enum { REQS = sizeof list / sizeof *list };
static int mode, gap, nth, wait_n, age, good, lost, wrong;
static bool twice;
static enum { PAUSE, DATA, END, DONE } stage;
extern "C" int answer_of(int type, int num, uint8_t *out);

static void setup(Req const &r)
{
    reg[REQ_ / 2] = (uint16_t)(r.req << 8 | r.type);
    reg[VAL_ / 2] = r.val, reg[IND_ / 2] = r.ind, reg[LEN_ / 2] = r.len;
    reg[INTSTS0_ / 2] |= VALID | CTRT;
    reg[DCPCTR_ / 2] &= (uint16_t)~7;
}
static void over(int *what)
{
    ++*what;
    nth++;
    wait_n = mode ? 300 : gap;
    stage = nth < REQS ? PAUSE : DONE;
}
void tick()
{
    if(stage == DONE) return;
    if(stage == PAUSE) {
        if(wait_n-- > 0) return;
        setup(list[nth]);
        stage = DATA, age = 0, twice = false;
        return;
    }
    Req const &r = list[nth];
    age++;
    if(mode == 1 && !twice && age > gap) { twice = true; setup(r); return; }
    if(mode == 2 && age > gap && nth < REQS - 1 && !(nth & 1)) { over(&lost); wait_n = 0; return; }
    if(age > 200000) { over(&lost); return; }
    int pid = reg[DCPCTR_ / 2] & 3;
    if((reg[INTSTS0_ / 2] & VALID) || age < 20) return;
    if(pid >= 2) { over(&wrong); return; }
    if(stage == DATA) {
        if(r.len) {
            uint8_t want[64] = { 0 };
            if(pid != 1 || !full) return;
            int n = r.req == 6 ? answer_of(r.val >> 8, r.val & 0xff, want) : 1;
            if(r.req == 8) want[0] = fifo[0];
            if(n > r.len) n = r.len;
            bool ok = n == fifo_n && !memcmp(want, fifo, (size_t)n);
            fifo_n = 0, full = false;
            if(!ok) { over(&wrong); return; }
            reg[INTSTS0_ / 2] |= CTRT;
        }
        stage = END;
        return;
    }
    if(pid == 1 && (reg[DCPCTR_ / 2] & 4)) {
        reg[INTSTS0_ / 2] |= CTRT;
        reg[DCPCTR_ / 2] &= (uint16_t)~4;
        over(&good);
    }
}
uint32_t reg_read(int o)
{
    if(o == CCTR_) return full ? 0 : 0x2000;
    if(o == NONE_) return 0;
    if(o == DVSTCTR_) return 3;
    return reg[o / 2];
}
void reg_write(int o, uint32_t v)
{
    if(o == INTSTS0_) { reg[o / 2] &= (uint16_t)(v | ~(VALID | 0x9800)); return; }
    if(o == CCTR_) {
        if(v & 0x4000) fifo_n = 0, full = false;
        if(v & 0x8000) full = true;
        return;
    }
    if(o == DCPCTR_ && (reg[INTSTS0_ / 2] & VALID)) return;
    if(o == REQ_ || o == VAL_ || o == IND_ || o == LEN_) return;
    reg[o / 2] = (uint16_t)v;
}

static bool yes(void) { return true; }
static void nothing(void) {}
gint_driver_t gint_drivers[1] = { { yes, nothing, nothing } };
#define drv_usb gint_drivers[0]              /* (its place in the list says which flag is its; v211usbtest.py leaves its declaration out) */
unsigned char gint_driver_flags[1];

extern "C" {
void usb_pipe_write4(void const *data, int size, uint32_t volatile *, uint8_t volatile *, void volatile *f)
{
    for(int i = 0; i < size; i++) {
        if(!(i & 3)) tick();
        if(f == &SH7305_USB.CFIFO && !full && fifo_n < 256) fifo[fifo_n++] = ((uint8_t const *)data)[i];
    }
}
void usb_pipe_flush4(uint32_t, int, void volatile *) {}
#include "scrusb.c"
int answer_of(int type, int num, uint8_t *out) { return fast_descriptor(type, num, true, out); }
}

int main(int argc, char **argv)
{
    static fast_t f;
    static uint8_t room[FAST_ROOM] __attribute__((aligned(4)));
    if(argc != 3) return 2;
    stage = DONE;                               /* (not yet) */
    fast_init(&f, room);
    scr_usb_open(NULL, &f);
    mode = atoi(argv[1]), gap = atoi(argv[2]);
    stage = PAUSE, wait_n = 50;
    for(long i = 0; stage != DONE && i < 5000000; i++) {
        tick();
        if(reg[INTSTS0_ / 2] & reg[INTENB0_ / 2] & 0x9800) interrupt();
    }
    printf("%d %d %d\n", good, lost, wrong);
}
