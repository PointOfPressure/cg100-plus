/* V210PACK: what the stub does (README.md). No variables, no library, no call of the OS */
#include "stub.h"
#include "message.h"            /* packcore.py: the pictures */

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

/* ---- the work --------------------------------------------------------------------------------------- */
/* Is the add-in's address space the copy, 64 KiB by 64 KiB, as far as the image will go? Every loader of ours maps all of it before it starts one; the
   page table's entries are all that remap() below can move. Runs at its uncached address, as that does */
int mapped(u32 file, u32 bytes)
{
    for(u32 a = 0; a < bytes; a += 0x10000) {
        int i = 0;
        while((REG(0xf6000000 | i << 8) & 0xffff0100) != 0x00300100 + a || (REG(0xf7000000 | i << 8) & 0x1fff0190) != ((file + a) & 0x1fff0000) + 0x180)
            if(++i == 64) return 0;
    }
    return 1;
}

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
    u32 image = (end - head.image) & ~0xffffu;
    if(end < 0x8c770000 || (ok && !((int (*)(u32, u32))P((u32)(uintptr_t)mapped + 0x20000000))(file, end - image))) { message(&needs, 1); return -1; }
    if(!ok) { message(&damaged, 0); return -1; }

    uint8_t *out = P(image);
    /* the last blocks out of the way of what the ones before them become */
    u32 const *w = P(file + blocks[head.late].at);
    for(u32 *to = P(spare), *stop = to + (blocks[head.n].at - blocks[head.late].at) / 4; to < stop; ) *to++ = *w++;
    late = spare - blocks[head.late].at;
    for(u32 i = 0; i < head.n; i++) {
        void const *z = P((i < head.late ? file : late) + blocks[i].at);
        if(sum(z, (blocks[i].len + 3) / 4) != blocks[i].sum) { message(&damaged, 0); return -1; }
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
