/* Reading an fx-CG50 add-in in, putting its addresses right, running it, and leaving no trace of it. */
#include "layer.h"

struct addin cur;
int running;
extern u32 os_vbr;

/* gate(): the one thing every fx-CG10/20/50 add-in has, 0x80020070 loaded by "mov.l @(disp, pc), rn".
 * An add-in for the fx-CG100 may carry it too (gint): it also knows this OS by its version or addresses. */
struct scan { int fx50, native; };

static void scan(struct scan *s, const u8 *p, int n)
{
    int i;
    for(i = 0; i + 12 <= n; i += 2) {
        u32 w = p[i] << 24 | p[i + 1] << 16 | p[i + 2] << 8 | p[i + 3];
        if(w == 0x80020070) s->fx50 = 1;
        else if(w == 0x4D504D30 || w == 0x803CBFB0 || w == 0x803985FC || w == 0x803338D0) s->native = 1;
        else if(w == 0x30322E32 && !memcmp(p + i, "02.20.0000", 10)) s->native = 1;
        else if(w == 0x30322E30 && !memcmp(p + i, "02.00.0000", 10)) s->native = 1;
    }
}

int addin_is_cg50(const u16 *path)
{
    u8 *buf = (u8 *)LOW_HEAP;                     /* (nothing runs yet) */
    struct scan s = { 0, 0 };
    int fd = os.open(path, 1), n, pos = 0x7000;

    if(fd < 0) return 0;
    n = os.read(fd, buf, 4, 0);
    if(n == 4 && R32(buf) == 0xAAACBDAF)
        while(!s.native && (n = os.read(fd, buf, 0x10000, pos)) > 12) {
            scan(&s, buf, n);
            if(n < 0x10000) break;
            pos += n - 16;
        }
    os.close(fd);
    return s.fx50 && !s.native;
}

/* What stands where add-ins look to see which calculator this is */
static const struct { char version[16]; char model[8]; char product[16]; } id = {
    "03.60.0000", "810A", "PRIZM"
};
static u32 no_table[4];                         /* 0x8002007C leads to the call table; nobody may find one here */

static u32 moved(u32 v)
{
    switch(v) {
    case 0x80020070: return (u32)gate;
    case 0x80020020: return (u32)id.version;
    case 0x80000300: return (u32)id.model;
    case 0x8001FFD0: return (u32)id.product;
    case 0x8002007C: return (u32)no_table;
    case 0x8C0F0000: return cur.stack;
    case 0xB4000000: return 0x54000000;
    }
    if(v == 0xA0000AAA || v == 0xA0000554 || v == 0xA0000555 || v == 0xA00002AA) return v - 0x60000000;  /* the flash chip's commands */
    if(v >= 0xA8000000 && v <= 0xA8000000 + VRAM_SIZE) return v + 0x04000000;  /* an fx-CG10's RAM lies elsewhere */
    if((v & 0x7FFFFFFF) >= 0x54000000 && (v & 0x7FFFFFFF) <= 0x54000000 + VRAM_SIZE / 2 && v != 0x54000000)
        return v + 0x02000000;                  /* half of such an address, doubled later: a compiler's way to it */
                                                /* (0x54000000 is the screen's port, moved above) */
    if(v >= 0x88000000 && v < 0x88160000) return v - 0x40000000;               /* its OS's data: nothing there, and no harm */
    if(v >= 0x88160000 && v < 0x881E0000) return v + 0x04000000;               /* its screen memory, an add-in's own */
    if(v >= 0xA4050138 && v <= 0xA405013C) return v - 0x60000000;
    if((v & 0xFFFFFF00) == 0xA44B0000 || (v & 0xFFFFFF00) == 0xA4150000 || (v & 0xFFFFFF00) == 0xA4410000)
        return v - 0x60000000;
    if((v & 0xFFFFFF00) == 0xFE008000 || (v & 0xFFFF0000) == 0xFEC10000) return v - 0xA0000000;
    return v;
}

static const u8 tlbh[12] = { 0xFF, 0x00, 0x00, 0x0C, 0xFF, 0xFF, 0xFF, 0xFC, 0x00, 0x30, 0x00, 0x00 };

static int has_gint(u32 base, u32 size)         /* gint's TLB-miss handler is in every add-in made with it */
{
    u32 a;
    for(a = base; a + 20 <= base + size; a += 4)
        if(R32(a) == 0xFF00000C && !memcmp((void *)a, tlbh, 12)) return 1;
    return 0;
}

static void put_right(u32 base, u32 size)
{
    static const u32 dma[6] = { 0xFE008020, 0xFE008030, 0xFE008040, 0xFE008050, 0xFE008070, 0xFE008080 };
    u32 a;
    int i;

    for(a = base; a + 20 <= base + size; a += 4) {
        if(R32(a) == 0xFF00000C && !memcmp((void *)a, tlbh, 12))
            R32(a + 12) = 0x7FFFFFFF;           /* gint maps its own pages only: every miss to call 12, to us */
        if(R32(a) == dma[0] && a + 24 <= base + size && !memcmp((void *)a, dma, 24))
            for(i = 0; i < 6; i++) R32(a + 4 * i) = dma[i] - 0xA0000000;
    }
    for(a = base; a + 2 <= base + size; a += 2) {
        u32 at;
        if((R16(a) & 0xF000) != 0xD000) continue;
        at = (a & ~3u) + 4 + 4 * (R16(a) & 0xFF);
        if(at + 4 <= base + size && R32(at) >= 0x54000000u) {
            u32 v = R32(at), w = moved(v);
            if(v != w) R32(at) = w;
        }
    }
}

/* ---- the hardware as it was before the add-in ---- */

static struct {
    u16 ipr[12]; u8 imr[13], tstr, etstr[6], etcr[6], rcr1, rcr2;
    struct { u32 cor, cnt; u16 cr; } tmu[3];
    u32 etcor[6], etcnt[6], dma[6][4], mstp[3];
    u16 dmaor;
    u32 vbr, sr;
    u32 iram[1024], xram[2048], yram[2048];
} kept;
#define TMU(i) (0xA4490008u + 12 * (i))
#define ETMU(i) (0xA44D0030u + 32 * (i))
static const u8 dma_at[6] = { 0x20, 0x30, 0x40, 0x50, 0x70, 0x80 };

static void hardware_keep(void)
{
    int i, j;
    kept.vbr = get_vbr();
    kept.sr = get_sr();
    for(i = 0; i < 12; i++) kept.ipr[i] = R16(0xA4080000u + 4 * i);
    for(i = 0; i < 13; i++) kept.imr[i] = R8(0xA4080080u + 4 * i);
    kept.tstr = R8(0xA4490004u);
    for(i = 0; i < 3; i++) {
        kept.tmu[i].cor = R32(TMU(i));
        kept.tmu[i].cnt = R32(TMU(i) + 4);
        kept.tmu[i].cr = R16(TMU(i) + 8);
    }
    for(i = 0; i < 6; i++) {
        kept.etstr[i] = R8(ETMU(i));
        kept.etcor[i] = R32(ETMU(i) + 4);
        kept.etcnt[i] = R32(ETMU(i) + 8);
        kept.etcr[i] = R8(ETMU(i) + 12);
        for(j = 0; j < 4; j++) kept.dma[i][j] = R32(0xFE008000u + dma_at[i] + 4 * j);
    }
    kept.dmaor = R16(0xFE008060u);
    kept.rcr1 = R8(0xA413FEDCu);
    kept.rcr2 = R8(0xA413FEDEu);
    for(i = 0; i < 3; i++) kept.mstp[i] = R32(i == 0 ? 0xA4150030u : i == 1 ? 0xA4150034u : 0xA4150038u);
    memcpy(kept.iram, (void *)0xE5200000u, sizeof kept.iram);
    memcpy(kept.xram, (void *)0xE500E000u, sizeof kept.xram);
    memcpy(kept.yram, (void *)0xE5010000u, sizeof kept.yram);
}

static void hardware_restore(void)
{
    int i, j;
    set_sr(kept.sr | 0xF0);
    set_vbr(kept.vbr);
    for(i = 0; i < 6; i++) {                    /* DMA: stopped, then as before */
        u32 c = 0xFE008000u + dma_at[i];
        R32(c + 12) &= ~5u;
        for(j = 0; j < 4; j++) R32(c + 4 * j) = kept.dma[i][j];
    }
    R16(0xFE008060u) = kept.dmaor;
    R8(0xA4490004u) = 0;
    for(i = 0; i < 3; i++) {
        R32(TMU(i)) = kept.tmu[i].cor;
        R32(TMU(i) + 4) = kept.tmu[i].cnt;
        R16(TMU(i) + 8) = kept.tmu[i].cr;
    }
    R8(0xA4490004u) = kept.tstr;
    for(i = 0; i < 6; i++) {
        R8(ETMU(i)) = 0;
        R32(ETMU(i) + 4) = kept.etcor[i];
        R32(ETMU(i) + 8) = kept.etcnt[i];
        R8(ETMU(i) + 12) = kept.etcr[i];
        R8(ETMU(i)) = kept.etstr[i];
    }
    R8(0xA413FEDCu) = kept.rcr1;
    R8(0xA413FEDEu) = kept.rcr2;
    memcpy((void *)0xE5200000u, kept.iram, sizeof kept.iram);
    memcpy((void *)0xE500E000u, kept.xram, sizeof kept.xram);
    memcpy((void *)0xE5010000u, kept.yram, sizeof kept.yram);
    for(i = 0; i < 12; i++) R16(0xA4080000u + 4 * i) = kept.ipr[i];
    for(i = 0; i < 13; i++) {
        R8(0xA4080080u + 4 * i) = kept.imr[i];
        R8(0xA40800C0u + 4 * i) = ~kept.imr[i];
    }
    for(i = 0; i < 3; i++) R32(i == 0 ? 0xA4150030u : i == 1 ? 0xA4150034u : 0xA4150038u) = kept.mstp[i];
}

static void drop_code_pages(void)
{
    int i;
    for(i = 0; i < 32; i++) utlb_set(i, 0, 0);
}

int addin_run(const u16 *path)
{
    int fd, size, i, n = 0, own_pages;
    u32 base;

    fd = os.open(path, 1);
    size = fd >= 0 ? os.size(fd) - 0x7000 : -1;
    if(size < 16 || size > (int)CODE_MAX) {
        if(fd >= 0) os.close(fd);
        ui_say(fd < 0 ? "The add-in can't be read." : "This is not an fx-CG50 add-in.", 0, 0);
        return -1;
    }
    base = (LOW_TOP - size) & ~0xFFFFu;
    if(os.read(fd, (void *)base, size, 0x7000) != size) {
        os.close(fd);
        ui_say("The add-in can't be read.", 0, 0);
        return -1;
    }
    os.close(fd);

    memset(&cur, 0, sizeof cur);
    for(i = 0; i < 63 && path[i]; i++) {
        cur.path[i] = path[i];
        if(path[i] == '\\' || path[i] == '/') n = i + 1;
    }
    for(i = 0; i < 23 && path[n + i]; i++) cur.name[i] = path[n + i];
    if(i > 4) cur.name[i - 4] = 0;
    cur.hash = path_hash(path);
    cur.gint = has_gint(base, size);
    if(cur.gint) {
        memmove((void *)(base + GINT_TOP - LOW_TOP), (void *)base, size);
        base += GINT_TOP - LOW_TOP;
    }
    cur.size = size;
    cur.code = base;
    cur.stack = cur.gint ? GINT_TOP : LOW_TOP;
    put_right(base, size);
    sync_code(base, size);

    memset((void *)URAM_P1, 0, 0x80000);
    memset((void *)cur.stack, 0, STACK_SIZE);
    if(cur.gint) heap_reset(GINT_HEAP, UI_FB);
    else heap_reset(LOW_HEAP, VRAM3);
    calls_reset();
    store_load();
    mcs_load();
    keys_reset();
    sys_clearkeys();
    key_mod = 0;
    hardware_keep();
    trap_reset();
    if(!store_seen()) ui_keys();
    lcd_fill(0, 395, 0, 223, 0xFFFF);
    for(i = 0; i < 384 * 216; i++) ((u16 *)0xAC000000u)[i] = 0xFFFF;

    os_vbr = get_vbr();
    own_pages = 32;
    set_vbr((u32)layer_vbr);
    for(i = 0; i < own_pages; i++)
        if((u32)i << 16 < cur.size)
            utlb_set(i, (ADDIN + (i << 16)) | 0x300, ((base + (i << 16)) & 0x1FFFFFFF) | 0x1EC);
        else utlb_set(i, 0, 0);
    in_dialog = 0;
    running = 1;
    enter(ADDIN, cur.stack + STACK_SIZE - 64);
    running = 0;
    in_dialog = 1;
    trap_reset();
    hardware_restore();
    drop_code_pages();
    for(i = 5; i <= 10; i++) os.timer_remove(i);
    set_sr(kept.sr);
    mcs_save();
    store_save();
    in_dialog = 0;
    ui_release();
    return 0;
}
