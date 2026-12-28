/* V210PACK: what the stub does (README.md). No variables, no library, no call of the OS */
#include <stdint.h>
typedef uint32_t u32;
#define P(a) ((void *)(uintptr_t)(a))
#define REG(a) (*(volatile u32 *)P(a))
#define ALWAYS static inline __attribute__((always_inline))

/* packcore.py writes this, the table behind the stub, and the marks behind that */
extern struct {
    u32 mark;                   /* 'CGPK' */
    u32 file, image;            /* bytes the loader copies: of this file, and what it would be with the image as it is */
    u32 stub, sum;              /* bytes of the stub with all its tables; what its words add up to (this one as 0) */
    u32 n, late, block;         /* blocks; the first one to be moved away; bytes of an unpacked one */
} const head;
extern struct { u32 at, len, sum; } const blocks[];     /* where in the file, packed bytes (up to 3 more follow, to a whole word), word_sum */

uint8_t *unlzw(uint8_t *out, void const *z);            /* unlzw.S: where it ends */

/* coldlink.py's word_sum of whole words, as parts.c has it */
static u32 sum(u32 const *w, u32 n)
{
    u32 s = 0x43472B;
    #define ADD s = (s << 1 | s >> 31) + *w++
    for(; n >= 8; n -= 8) { ADD; ADD; ADD; ADD; ADD; ADD; ADD; ADD; }
    for(; n; n--) ADD;
    #undef ADD
    return s;
}

/* ---- the message ---------------------------------------------------------------------------------- */
#define PORT (*(volatile uint16_t *)0xb4000000)
#define RS   (*(volatile uint8_t *)0xa405013c)          /* bit 4: 0 a command, 1 data */
#define EN2  (*(volatile uint8_t *)0xa4050138)          /* bit 4: the backlight's upper range */
#define KEYS (*(volatile uint16_t *)0xa44b0000)         /* bit 0: AC */
#define sync() __asm__ volatile("synco" ::: "memory")
#include "message.h"            /* packcore.py: MSG_W, MSG_H, msg[]: a bit a pixel */

static void command(int c) { RS &= (uint8_t)~0x10; sync(); PORT = (uint16_t)c; sync(); RS |= 0x10; sync(); }
static void data(int v) { PORT = (uint16_t)v; sync(); }
static void range(int c, int a, int b) { command(c); data(a >> 8); data(a & 255); data(b >> 8); data(b & 255); }
static void set(int c, int v) { command(c); data(v); }
static void rest(int n) { while(n--) (void)KEYS; }      /* (a read of a key register takes some 100 ns at least) */

/* gint's r61524_start_frame and the OS's backlight level 2 (lib/backlight.c), for both kinds of panel */
static __attribute__((noinline)) void message(void)
{
    command(0xda);
    (void)PORT;
    int id = PORT & 255;
    if(id == 50 || id == 82) {
        range(0x2a, 0, 395);
        range(0x2b, 0, 223);
        command(0x2c);
    }
    else {
        set(0x210, 0); set(0x211, 395); set(0x212, 0); set(0x213, 223);
        set(0x200, 0); set(0x201, 0);
        command(0x202);
    }
    for(int y = 0; y < 224; y++)
        for(int x = 0; x < 396; x++) {
            unsigned a = (unsigned)(x - (396 - MSG_W) / 2), b = (unsigned)(y - (224 - MSG_H) / 2);
            PORT = a < MSG_W && b < MSG_H && msg[b * (MSG_W / 8) + (a >> 3)] >> (7 - (a & 7)) & 1 ? 0xffff : 0;
        }
    sync();
    EN2 &= (uint8_t)~0x10;
    if(id == 50 || id == 82) set(0x51, 0x78);
    else set(0x5a1, 0x78);
    /* AC, and up again: the press is not for what comes next. Nobody there: on after some minutes, or it would stay lit until the battery is flat */
    for(int i = 0; i < 6000 && !(KEYS & 1); i++) rest(100000);
    while(KEYS & 1) rest(1000);
}

/* ---- the work --------------------------------------------------------------------------------------- */
/* file: where the loader put it. Returns how far below that the image begins (it is there now), or -1: the file isn't whole */
int unpack(u32 file, u32 *tags)
{
    u32 end = (file + head.file + 0xffff) & ~0xffffu;           /* the loaders' own sum the other way round: file = (end - size) & ~0xffff */
    u32 stub = (u32)(uintptr_t)&head & ~31u, spare = stub + head.stub, late = file;
    /* (a file that was cut off lies higher, and its end would be past every loader's) */
    int ok = head.mark == 0x4347504b && (end == 0x8c7f0000 || end == 0x8c770000);
    u32 s = 0;
    if(ok) for(u32 const *w = P(stub); w < (u32 const *)P(spare); w++) s += *w;
    ok = ok && s - head.sum == head.sum;
    if(!ok) { message(); return -1; }

    u32 image = (end - head.image) & ~0xffffu;
    uint8_t *out = P(image);
    /* the last blocks out of the way of what the ones before them become */
    u32 const *w = P(file + blocks[head.late].at);
    for(u32 *to = P(spare), *stop = to + (blocks[head.n].at - blocks[head.late].at) / 4; to < stop; ) *to++ = *w++;
    late = spare - blocks[head.late].at;
    for(u32 i = 0; i < head.n; i++) {
        void const *z = P((i < head.late ? file : late) + blocks[i].at);
        if(sum(z, (blocks[i].len + 3) / 4) != blocks[i].sum) { message(); return -1; }
        out = unlzw(out, z);
    }
    for(u32 a = image; a < end; a += 32) __asm__ volatile("ocbwb @%0" :: "r"(a) : "memory");
    sync();
    for(; *tags; tags += 2) if(*tags == 0x11) tags[1] = image;
    return (int)(file - image);
}

/* The page table's entries of the add-in's addresses, by less than they were; then no old instruction in the cache. Runs at its uncached address, as
   lib/codemap.S does. An entry is loaded again where it is (ldtlb with MMUCR.URC), as the loader wrote it */
void remap(u32 by)
{
    u32 sr;
    __asm__ volatile("stc sr, %0" : "=r"(sr));
    __asm__ volatile("ldc %0, sr" :: "r"(sr | 0xf0) : "memory");
    u32 mmucr = REG(0xff000010) & ~(0x3fu << 10);
    #define BARRIER __asm__ volatile("icbi @%0" :: "r"(0xa0000000) : "memory")
    for(u32 i = 0; i < 64; i++) {
        u32 v = REG(0xf6000000 | i << 8), d = REG(0xf7000000 | i << 8);
        if(!(v & 0x100) || (v & 0xfffffc00) - 0x00300000 >= 0x00370000) continue;
        REG(0xff000010) = mmucr | i << 10;
        BARRIER;
        REG(0xff000000) = v & 0xfffffcff;
        REG(0xff000004) = d - by;
        __asm__ volatile("ldtlb\n\tnop" ::: "memory");
    }
    for(u32 i = 0; i < 4; i++) REG(0xf2000000 | i << 8) = 0;
    REG(0xff000010) = mmucr;
    BARRIER;
    REG(0xff00001c) |= 1u << 11;            /* ICI */
    BARRIER;
    __asm__ volatile("ldc %0, sr" :: "r"(sr) : "memory");
}
