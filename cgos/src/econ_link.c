/* The 3-pin 2.5 mm port (the SH7305's SCIF0), for E-CON5. The register values are OS 02.20's own (its Serial_Open and
   Serial_Close), the two port U pins included. Not yet run on a calculator (docs/ECON5.md).
   No interrupts: the sensor box only answers, so the port is read in a loop while an answer is waited for. A part, so it
   must not run from the tick. */
#include "econ_link.h"
#ifndef M2_HOST
#include <string.h>
#include <gint/clock.h>
#include <gint/cpu.h>
#include <gint/mpu/pfc.h>
#include <gint/mpu/power.h>
#include <gint/mpu/scif.h>
#include "cg.h"
#include "selftest.h"
#include "../econ_esp32/econ_core.h"

#define S       SH7305_SCIF
#define PFC     SH7305_PFC
#define MSTP    SH7305_POWER.MSTPCR0.lword
#define MSTP_SCIF 0x80u         /* 1: the module's clock is stopped */

static struct { uint32_t stopped; uint16_t smr, scr, fcr, pucr; uint8_t brr, pudr; } os;
static bool open;

static void module_clock(bool on)
{
    cpu_atomic_start();         /* (the other modules' bits are changed from interrupts) */
    MSTP = on ? MSTP & ~MSTP_SCIF : MSTP | MSTP_SCIF;
    (void)MSTP;
    cpu_atomic_end();
}

bool link_begin(void)
{
    if(st_on) return false;     /* the self-test opens E-CON5: the port stays shut, it hasn't run on a calculator */
    os.stopped = MSTP & MSTP_SCIF;
    module_clock(true);
    os.smr = S.SCSMR.word; os.brr = S.SCBRR; os.scr = S.SCSCR.word; os.fcr = S.SCFCR.word;
    os.pucr = PFC.PUCR.word; os.pudr = PFC.PUDR.byte;
    S.SCSCR.word = 0;
    S.SCFCR.word = 6;                   /* empty both FIFOs */
    S.SCSMR.word = 0;                   /* 8N1; 38400 from the 29.4912 MHz peripheral clock */
    S.SCBRR = 23;
    sleep_ms(2);
    cpu_atomic_start();                 /* without these two the jack stays shut: U3 an output, U3 and U2 high */
    PFC.PUCR.word = (PFC.PUCR.word & 0xFF3F) | 0x0040;
    PFC.PUDR.byte = PFC.PUDR.byte | 0x0C;
    cpu_atomic_end();
    (void)S.SCFSR.word; S.SCFSR.word = 0;       /* (a flag goes when 0 is written after it was read) */
    (void)S.SCLSR.word; S.SCLSR.word = 0;
    S.SCFCR.word = 0;
    S.SCSCR.word = 0x30;                /* TX and RX on, no interrupts */
    open = true;
    return true;
}

void link_end(void)
{
    if(!open) return;
    open = false;
    for(int n = 200000; n > 0 && !(S.SCFSR.word & 0x40); n--) {}       /* the last bytes out */
    S.SCSCR.word = 0;
    S.SCFCR.word = 6;
    S.SCSMR.word = os.smr; S.SCBRR = os.brr;
    sleep_us_spin(200);
    S.SCFCR.word = os.fcr; S.SCSCR.word = os.scr;
    cpu_atomic_start();
    PFC.PUDR.byte = os.pudr; PFC.PUCR.word = os.pucr;
    cpu_atomic_end();
    if(os.stopped) module_clock(false);
}

/* The next byte, or -1; errors and overruns are cleared (the line's sum finds what they damaged) */
static int get(void)
{
    if(S.SCLSR.word & 1) S.SCLSR.word = 0;
    if(S.SCFSR.word & 0x90) S.SCFSR.word = (uint16_t)~0x90;
    if(!(S.SCFDR.word & 0x1F)) return -1;
    int c = S.SCFRDR;
    (void)S.SCFSR.word;
    S.SCFSR.word = (uint16_t)~0x03;
    return c;
}

void link_send(char const *text)
{
    char f[EC_LINE + 8];
    ec_frame(text, f);
    while(get() >= 0) {}
    for(char const *p = f; *p; p++) {
        /* a byte is 0.3 ms: 20 ms with no room means that nothing is going out */
        for(int i = 0; ((S.SCFDR.word >> 8) & 0x1F) >= 16; i++) {
            if(i >= 200) return;
            sleep_us_spin(100);
        }
        S.SCFTDR = (uint8_t)*p;
        (void)S.SCFSR.word;
        S.SCFSR.word = (uint16_t)~0x60;
    }
}

int link_recv(char *line, int size, int ms)
{
    int n = 0;
    uint32_t t = cg_ms();
    while(cg_ms() - t <= (uint32_t)ms) {
        int c = get();
        if(c < 0) continue;
        if(c != '\n') {
            if(n < size - 1) line[n++] = (char)c;
            continue;
        }
        line[n] = 0;
        return ec_check(line) ? (int)strlen(line) : -1;
    }
    return 0;
}
#else
/* The simulator's pretend box: the sensor box's own code (econ_esp32/econ_core.h) with made-up voltages.
   SIM_ECON="1.65,2.0,0.5": plugged in, channels 1, 2, 3 ... (at most 10) reading these; "0.5+0.1": rising 0.1 V a second from
   the start of the run. SIM_ECON unset: nothing on the jack. SIM_ECONBAD=n: every n-th line from the box arrives
   damaged. SIM_ECONLOG=1: what goes over the line, on stderr. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "cg.h"
#include "../econ_esp32/econ_core.h"

static ec_dev_t dev;
static double base[10], slope[10];
static int inputs;
static uint32_t now_us;
static bool started;

/* channel n: the n-th number of SIM_ECON, from 1 */
static float read_channel(int ch)
{
    if(ch < 1 || ch > inputs) return NAN;
    double v = base[ch - 1] + slope[ch - 1] * now_us / 1e6;
    return (float)v;
}
static uint32_t fake_micros(void) { return now_us; }

/* what the box did meanwhile, each sample at its own time */
static void run(void)
{
    uint32_t end = cg_ms() * 1000u;
    while(dev.state == 'W' && (int32_t)(end - now_us) > 0) {
        now_us += 1000;
        ec_poll(&dev);
    }
    while(dev.state == 'R' && (int32_t)(end - dev.due) >= 0) {
        now_us = dev.due;
        ec_poll(&dev);
    }
    if((int32_t)(end - now_us) > 0) now_us = end;
}

bool link_begin(void)
{
    char const *s = getenv("SIM_ECON");
    if(s && !started) {
        started = true;
        memset(&dev, 0, sizeof dev);
        for(inputs = 0; inputs < 10 && *s; inputs++) {
            char *e;
            base[inputs] = strtod(s, &e);
            if(*e == '+') slope[inputs] = strtod(e + 1, &e);
            s = *e == ',' ? e + 1 : e;
        }
        dev.min_us = 1000;
        dev.read = read_channel;
        dev.micros = fake_micros;
        now_us = cg_ms() * 1000u;
        ec_init(&dev);
    }
    return true;
}
void link_end(void) {}

void link_send(char const *text)
{
    if(!started) return;
    char f[EC_LINE + 8];
    ec_frame(text, f);
    if(getenv("SIM_ECONLOG")) fprintf(stderr, "ECON > %s", f);
    run();
    while(ec_tx(&dev) >= 0) {}
    for(char const *p = f; *p; p++) ec_rx(&dev, *p);
}

int link_recv(char *line, int size, int ms)
{
    (void)ms;
    static int count;
    int n = 0, c;
    while(started && (c = ec_tx(&dev)) >= 0) {
        if(c != '\n') {
            if(n < size - 1) line[n++] = (char)c;
            continue;
        }
        line[n] = 0;
        char const *bad = getenv("SIM_ECONBAD");
        if(bad && atoi(bad) > 0 && ++count % atoi(bad) == 0 && n) line[0] ^= 1;
        if(getenv("SIM_ECONLOG")) fprintf(stderr, "ECON < %s\n", line);
        return ec_check(line) ? (int)strlen(line) : -1;
    }
    return 0;
}
#endif
