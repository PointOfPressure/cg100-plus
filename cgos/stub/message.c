/* V210CUBIN: what is said when CG100+ can't start, and whether whoever started it did what a loader does. Both are also called where the add-in lies
   (0x00300000, not where stub.ld says), before anything is copied: so nothing here may name an address of the stub (packcore.py looks) */
#include "stub.h"

#define PORT (*(volatile uint16_t *)0xb4000000)
#define RS   (*(volatile uint8_t *)0xa405013c)          /* bit 4: 0 a command, 1 data */
#define EN2  (*(volatile uint8_t *)0xa4050138)          /* bit 4: the backlight's upper range */
#define KEYS ((volatile uint16_t *)0xa44b0000)          /* six words, a bit a key; bit 0 of the first: AC */

ALWAYS void command(int c) { RS &= (uint8_t)~0x10; sync(); PORT = (uint16_t)c; sync(); RS |= 0x10; sync(); }
ALWAYS void data(int v) { PORT = (uint16_t)v; sync(); }
ALWAYS void range(int c, int a, int b) { command(c); data(a >> 8); data(a & 255); data(b >> 8); data(b & 255); }
ALWAYS void set(int c, int v) { command(c); data(v); }
ALWAYS void rest(int n) { while(n--) (void)*KEYS; }     /* (a read of a key register takes some 100 ns at least) */
ALWAYS int down(int any)
{
    int k = KEYS[0];
    if(!any) return k & 1;
    for(int i = 1; i < 6; i++) k |= KEYS[i];
    return k;
}

/* The picture in white on black. gint's r61524_start_frame and the OS's backlight level 2 (lib/backlight.c), for both kinds of panel.
   any: any key leaves it, not only AC, and the OS sees nothing of that key: in the menu it goes back to, EXE would start CG100+ again */
void message(struct picture const *p, int any)
{
    u32 sr;
    __asm__ volatile("stc sr, %0" : "=r"(sr));
    if(any) __asm__ volatile("ldc %0, sr" :: "r"(sr | 0xf0) : "memory");
    command(0xda);
    (void)PORT;
    int id = PORT & 255, dcs = id == 50 || id == 82;
    if(dcs) {
        range(0x2a, 0, 395);
        range(0x2b, 0, 223);
        command(0x2c);
    }
    else {
        set(0x210, 0); set(0x211, 395); set(0x212, 0); set(0x213, 223);
        set(0x200, 0); set(0x201, 0);
        command(0x202);
    }
    unsigned w = p->w, h = p->h;
    for(int y = 0; y < 224; y++)
        for(int x = 0; x < 396; x++) {
            unsigned a = (unsigned)x - (396 - w) / 2, b = (unsigned)y - (224 - h) / 2;
            PORT = a < w && b < h && p->bits[b * (w / 8) + (a >> 3)] >> (7 - (a & 7)) & 1 ? 0xffff : 0;
        }
    sync();
    if(!any) {                                          /* (at a power-on it is dark still) */
        EN2 &= (uint8_t)~0x10;
        if(dcs) set(0x51, 0x78);
        else set(0x5a1, 0x78);
    }
    /* The key that started CG100+ may be down still; then a key, and up again: the press is not for what comes next. Nobody there: on after some
       minutes, or it would stay lit until the battery is flat */
    if(any) for(int n = 0; n < 3; n++) { rest(100000); if(down(1)) n = -1; }
    for(int i = 0; i < 6000 && !down(any); i++) rest(100000);
    if(any) for(int n = 0; n < 3; n++) { rest(100000); if(down(1)) n = -1; }
    else while(down(0)) rest(1000);
    if(any) __asm__ volatile("ldc %0, sr" :: "r"(sr) : "memory");
}

/* The file as the loader copied it to RAM, or 0: this is no loader CG100+ can run with. sig and tags: r4 and r5 as they came: with another
   one they can be anything, so nothing is read through r5 before r4 is right. here: the head where the add-in runs */
u32 copied(u32 sig, u32 const *tags, u32 const *here)
{
    u32 file = 0, ram = 0;
    if(sig != 0x4d504d30 || !tags || (u32)(uintptr_t)tags & 3) return 0;
    for(; *tags; tags += 2) {
        if(*tags == 0x10 && !ram) ram = tags[1];
        if(*tags == 0x11 && !file) file = tags[1];
    }
    if(ram - 0x8c000000 > 0x200000 || file - 0x8c240000 >= 0x5b0000 || file & 0xffff) return 0;
    for(int i = 0; i < 8; i++) if(((u32 const *)P(file + 4))[i] != here[i]) return 0;       /* (it runs somewhere else: from storage) */
    return file;
}
