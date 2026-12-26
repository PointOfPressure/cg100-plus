/* What an fx-CG50 has at an address and the fx-CG100 hasn't, or has in another way.
 *
 * addin.c moves the add-in's hardware addresses to addresses where nothing is mapped: 0xA4xxxxxx to
 * 0x44xxxxxx, 0xB4000000 to 0x54000000, 0xFExxxxxx to 0x5Exxxxxx. Each access misses the TLB and comes
 * here; the instruction is read, done by hand, and skipped:
 *   the screen: the fx-CG50's controller takes window registers 0x210-0x213 and data register 0x202, the
 *     fx-CG100's takes MIPI commands. Once the data register is chosen the port itself is mapped, so the
 *     picture goes at full speed; choosing another register takes it away again.
 *   the keys: the six words an fx-CG50 would show.
 *   the DMA: passed on, with the screen's and the screen memory's addresses put right.
 *   clocks, power, bus timing: read as they are; only the switches that turn a module on are written. */
#include "layer.h"

#define PORT 0xB4000000u
#define PRDR 0xA405013Cu

int last_w, last_h, last_x, last_y;
u32 last_src;

static u8 rs, mapped, windowed;
static u16 reg_now;
static u16 regs[0x20];                          /* 0x200-0x21F */
static u32 dar[6];
static int win[4];                              /* x0, x1, y0, y1 of the last window sent */

/* ---- the fx-CG100's screen ---- */

static void cmd(int c)
{
    R8(PRDR) &= ~0x10;
    __asm__ volatile("synco");
    R16(PORT) = c;
    __asm__ volatile("synco");
    R8(PRDR) |= 0x10;
    __asm__ volatile("synco");
}

static void param(int v)
{
    R16(PORT) = (v >> 8) & 3;
    __asm__ volatile("synco");
    R16(PORT) = v & 0xFF;
    __asm__ volatile("synco");
}

void lcd_window(int x0, int x1, int y0, int y1)
{
    cmd(0x2A);
    param(x0);
    param(x1);
    cmd(0x2B);
    param(y0);
    param(y1);
    cmd(0x2C);
}

void lcd_rect(int x0, int x1, int y0, int y1, const u16 *px, int stride)
{
    int x, y;
    lcd_window(x0, x1, y0, y1);
    for(y = y0; y <= y1; y++, px += stride)
        for(x = 0; x <= x1 - x0; x++) R16(PORT) = px[x];
}

void lcd_fill(int x0, int x1, int y0, int y1, u16 c)
{
    int n = (x1 - x0 + 1) * (y1 - y0 + 1);
    if(n <= 0) return;
    lcd_window(x0, x1, y0, y1);
    while(n--) R16(PORT) = c;
}

/* ---- the fx-CG50's, as the add-in sees it ---- */

static void map_port(int on)
{
    if(on == mapped) return;
    mapped = on;
    /* UTLB entry 54: the first the OS never replaces, and the loader leaves free */
    utlb_set(54, on ? 0x54000300u : 0, on ? 0x14000174u : 0);
}

static void send_window(void)
{
    int x0 = 395 - regs[0x11], x1 = 395 - regs[0x10], y0 = regs[0x12], y1 = regs[0x13];
    if(x0 < 0) x0 = 0;
    if(x1 > 395) x1 = 395;
    if(y1 > 223) y1 = 223;
    if(x0 > x1) { x0 = 0; x1 = 395; }
    if(y0 > y1) { y0 = 0; y1 = 223; }
    win[0] = x0; win[1] = x1; win[2] = y0; win[3] = y1;
    lcd_window(x0, x1, y0, y1);
    windowed = 1;
}

static void set_rs(int v)
{
    v = !!v;
    if(v == rs) return;
    rs = v;
    if(rs && reg_now == 0x202) {
        send_window();
        map_port(1);
    }
    else map_port(0);
}

void lcd_reg(int n)                             /* Bdisp_DDRegisterSelect */
{
    set_rs(0);
    reg_now = n;
    set_rs(1);
}

void lcd_reg_write(int n, int v)
{
    if(n >= 0x200 && n < 0x220) regs[n - 0x200] = v;
}

void lcd_repaint(void)
{
    u32 sr;

    if(!last_src) return;
    sr = get_sr();
    set_sr(sr | 0xF0);
    lcd_rect(last_x, last_x + last_w - 1, last_y, last_y + last_h - 1, (const u16 *)last_src, last_w);
    if(last_x == 6) sys_drawframe(border);      /* the OS's 384 x 216: our key sheet was on what is round it too */
    if(mapped) send_window();
    set_sr(sr);
}

void trap_reset(void)
{
    map_port(0);
    rs = 1;
    reg_now = 0;
    windowed = 0;
    memset(regs, 0, sizeof regs);
    regs[0x11] = 395;
    regs[0x13] = 223;
    last_src = 0;
    mapped = 0;
}

/* ---- one access ---- */

static u32 real(u32 a)
{
    return (a >> 24) == 0x5E ? a + 0xA0000000u : a + 0x60000000u;
}

static u32 rd(u32 a, int size)
{
    return size == 1 ? R8(a) : size == 2 ? R16(a) : R32(a);
}

static void wr(u32 a, int size, u32 v)
{
    if(size == 1) R8(a) = v;
    else if(size == 2) R16(a) = v;
    else R32(a) = v;
}

static u32 dev_read(u32 a, int size)
{
    u32 page = a >> 12;

    if((a >> 24) == 0x54) {
        if(!rs) return reg_now;
        if(reg_now >= 0x200 && reg_now < 0x220) return regs[reg_now - 0x200];
        return reg_now ? 0 : 0xB509;            /* an R61524's own number: gint then speaks to that one */
    }
    if(page == 0x444B0 && (a & 0xFFF) < 12) {
        u16 six[6];
        const u8 *p = (const u8 *)six;
        u32 v = 0;
        keys_as_cg50(six);
        for(a &= 0xFFF; size--; a++) v = v << 8 | (a < 12 ? p[a] : 0);
        return v;
    }
    if(a == 0x4405013C && size == 1) return (R8(PRDR) & ~0x10) | (rs ? 0x10 : 0);
    return rd(real(a), size);
}

static u32 dma_addr(u32 v)
{
    if((v >> 24) == 0x54) return v - 0x40000000u;
    if(v >= 0x80000000u && v < 0xC0000000u) v &= 0x1FFFFFFF;
    if((v >> 24) == 0x08) v += 0x04000000;      /* an fx-CG10's RAM */
    return v;
}

/* May this transfer write where it is about to? The screen's port, on-chip memory, and the RAM that is the add-in's: the
 * DMA goes past the MMU, and over the OS's data or this code there is no way back. */
static int dma_allowed(u32 base, u32 chcr)
{
    static const u8 unit[8] = { 0, 1, 2, 4, 5, 7, 7, 3 };           /* bytes of one transfer, as a power of 2 */
    u32 to = R32(base + 4) & 0x1FFFFFFF, mode = chcr >> 14 & 3, len;

    if((to >> 24) != 0x0C && (to >> 24) != 0x08) return 1;
    len = mode ? (R32(base + 8) & 0xFFFFFF) << unit[(chcr >> 18 & 4) | (chcr >> 3 & 3)] : 32;
    if(mode == 2) return 0;
    if(to >= 0x0C000000 && to + len <= 0x0C000000 + VRAM_SIZE) return 1;
    return to >= (URAM_P1 & 0x1FFFFFFF) && to + len <= (UI_FB & 0x1FFFFFFF);
}

static void dma_write(u32 a, int size, u32 v)
{
    u32 r = a & 0xFF;                           /* channels at 20, 30, 40, 50, 70, 80 */
    int ch = r >= 0x20 && r < 0x60 ? (int)(r >> 4) - 2 : r >= 0x70 && r < 0x90 ? (int)(r >> 4) - 3 : -1;

    if(ch >= 0 && size == 4) {
        u32 base = 0xFE008000u + (r & 0xF0);
        if((r & 15) < 8) v = dma_addr(v);
        if((r & 15) == 4) dar[ch] = v;
        if((r & 15) == 12 && (v & 1) && !dma_allowed(base, v)) v &= ~1u;
        if((r & 15) == 12 && (v & 1) && (dar[ch] >> 24) == 0x14 && windowed) {
            int w = win[1] - win[0] + 1, h = win[3] - win[2] + 1;
            if((R32(base) & 0x1C000000) == 0x0C000000 && w >= 320 && h >= 160) {   /* a whole picture */
                last_src = R32(base) | 0x80000000u;
                last_x = win[0]; last_y = win[2]; last_w = w; last_h = h;
            }
        }
    }
    wr(real(a), size, v);
}

static void dev_write(u32 a, int size, u32 v)
{
    u32 page = a >> 12;

    if((a >> 24) == 0x54) {
        if(!rs) reg_now = v;
        else lcd_reg_write(reg_now, v);
        return;
    }
    if(a == 0x4405013C) { set_rs(v & 0x10); return; }
    if((a & ~0xFFu) == 0x5E008000) { dma_write(a, size, v); return; }
    if(page == 0x44150) {                       /* power: only MSTPCR0-2 and STBCR, only with nothing the OS needs off */
        u32 r = a & 0xFF;
        if(r == 0x20) wr(real(a), size, v);
        if((r == 0x30 || r == 0x38) && size == 4) R32(real(a)) &= v;
        return;
    }
    /* everything else there (clock, bus timing, backlight pins, keyboard and serial set-up): not done */
}

/* ---- the instruction ---- */

u8 *code_ptr(u32 a)
{
    if(a >= ADDIN && a < ADDIN + cur.size) return (u8 *)(cur.code + a - ADDIN);
    if(a >= URAM && a < URAM + 0x80000) return (u8 *)(URAM_P1 + a - URAM);
    if(a >= 0x80000000u && a < 0xC0000000u) return (u8 *)a;
    if((a >> 24) == 0xE5) return (u8 *)a;       /* on-chip memory: gint runs code there */
    return 0;
}

static void load(struct frame *f, int n, int size, u32 a)
{
    u32 v = dev_read(a, size);
    f->r[n] = size == 1 ? (u32)(s8)v : size == 2 ? (u32)(s16)v : v;
}

/* 1: done; 0: not an access this knows. slot: the instruction is a branch's delay slot */
static int access(struct frame *f, u16 op)
{
    int n = (op >> 8) & 15, m = (op >> 4) & 15, lo = op & 15;
    u32 *r = f->r, a;

    switch(op >> 12) {
    case 0:
        if(lo >= 4 && lo <= 6) dev_write(r[0] + r[n], 1 << (lo & 3), r[m]);
        else if(lo >= 12 && lo <= 14) load(f, n, 1 << (lo & 3), r[0] + r[m]);
        else if(lo == 3 && m >= 8) {            /* pref, ocbi, ocbp, ocbwb; movca.l */
            if(m == 12) dev_write(r[n], 4, r[0]);
        }
        else return 0;
        return 1;
    case 1:
        dev_write(r[n] + 4 * lo, 4, r[m]);
        return 1;
    case 2:
        if(lo <= 2) dev_write(r[n], 1 << lo, r[m]);
        else if(lo >= 4 && lo <= 6) {
            u32 v = r[m];
            r[n] -= 1 << (lo & 3);
            dev_write(r[n], 1 << (lo & 3), v);
        }
        else return 0;
        return 1;
    case 4:
        if((op & 0xFF) != 0x1B) return 0;       /* tas.b */
        a = dev_read(r[n], 1);
        dev_write(r[n], 1, a | 0x80);
        f->ssr = (f->ssr & ~1u) | (a == 0);
        return 1;
    case 5:
        load(f, n, 4, r[m] + 4 * lo);
        return 1;
    case 6:
        if(lo <= 2) load(f, n, 1 << lo, r[m]);
        else if(lo >= 4 && lo <= 6) {
            a = r[m];
            r[m] += 1 << (lo & 3);
            load(f, n, 1 << (lo & 3), a);
        }
        else return 0;
        return 1;
    case 8:
        if(n < 2) dev_write(r[m] + (lo << n), 1 << n, r[0]);
        else if(n == 4 || n == 5) load(f, 0, 1 << (n & 1), r[m] + (lo << (n & 1)));
        else return 0;
        return 1;
    case 12:
        if(n < 3) dev_write(f->gbr + ((op & 0xFF) << n), 1 << n, r[0]);
        else if(n >= 4 && n < 7) load(f, 0, 1 << (n & 3), f->gbr + ((op & 0xFF) << (n & 3)));
        else if(n >= 12) {
            u32 v = dev_read(a = r[0] + f->gbr, 1), i = op & 0xFF;
            if(n == 12) f->ssr = (f->ssr & ~1u) | ((v & i) == 0);
            else dev_write(a, 1, n == 13 ? v & i : n == 14 ? v ^ i : v | i);
        }
        else return 0;
        return 1;
    }
    return 0;
}

/* The branch at the frame's spc whose delay slot made the access: where it goes. 0: no such branch */
static int branch(struct frame *f, u16 op, u32 *to, u32 *pr)
{
    int n = (op >> 8) & 15;
    u32 pc = f->spc;
    int t = f->ssr & 1;

    *pr = f->pr;
    if((op >> 12) == 10 || (op >> 12) == 11) {  /* bra, bsr */
        *to = pc + 4 + 2 * ((int)((u32)op << 20) >> 20);
        if((op >> 12) == 11) *pr = pc + 4;
    }
    else if((op & 0xFF00) == 0x8D00 || (op & 0xFF00) == 0x8F00) {   /* bt/s, bf/s */
        *to = t == !(op & 0x200) ? pc + 4 + 2 * (s8)op : pc + 4;
    }
    else if((op & 0xF0FF) == 0x402B) *to = f->r[n];
    else if((op & 0xF0FF) == 0x400B) { *to = f->r[n]; *pr = pc + 4; }
    else if((op & 0xF0FF) == 0x0023) *to = pc + 4 + f->r[n];
    else if((op & 0xF0FF) == 0x0003) { *to = pc + 4 + f->r[n]; *pr = pc + 4; }
    else if(op == 0x000B) *to = f->pr;
    else return 0;
    return 1;
}

static int emulate(struct frame *f)
{
    u16 *p = (u16 *)code_ptr(f->spc);
    u32 to, pr;

    if(!p || (f->spc & 1)) return 0;
    if(branch(f, p[0], &to, &pr)) {
        if(!access(f, *(u16 *)code_ptr(f->spc + 2))) return 0;
        f->spc = to;
        f->pr = pr;
        return 1;
    }
    if(!access(f, p[0])) return 0;
    f->spc += 2;
    return 1;
}

/* gint has its own exception code, and its own way to say an add-in stopped; ours lets the user leave.
   Its table is found through VBR: the first instructions of its +0x100 become a jump to ours. */
static void hook_gint(void)
{
    u32 v = get_vbr();
    u16 *p = (u16 *)(v + 0x100);

    if(v == (u32)layer_vbr || (v & 3) || !code_ptr(v) || p[0] == 0xD001) return;
    p[0] = 0xD001;                              /* mov.l @(4, pc), r0 */
    p[1] = 0x402B;                              /* jmp @r0 */
    p[2] = p[3] = 0x0009;
    *(u32 *)(p + 4) = (u32)layer_exc;
    sync_code((u32)p, 16);
}

static void to_dialog(struct frame *f, void (*entry)(void))
{
    static u32 stack[1024];

    memcpy(&held, f, sizeof held);
    in_dialog = 1;
    f->spc = (u32)entry;
    f->ssr = 0x400000F0;                        /* its own stack, no interrupts */
    f->r[15] = (u32)(stack + N(stack));
}

static int crash(struct frame *f, u32 code, u32 tea)
{
    if(in_dialog) {                             /* in a dialog of ours: nothing left to trust but the way out */
        to_dialog(f, ui_lost_entry);
        return 0;
    }
    crash_tea = tea;
    crash_code = code;
    to_dialog(f, ui_crash_entry);
    return 0;
}

extern u32 os_vbr;
u32 os_vbr;

/* what: 1 an exception, 4 a TLB miss, 6 an interrupt */
u32 exc_c(struct frame *f, int what)
{
    u32 code = R32(0xFF000024), tea = R32(0xFF00000C), own;

    own = running && (code_ptr(f->spc) && (f->spc < 0x80000000u || f->spc >= 0xE0000000u ||
          (f->spc >= URAM_P1 && f->spc < URAM_P1 + 0x80000)));
    if(what == 6) {
        if(own && !in_dialog && home_down()) {
            to_dialog(f, ui_home_entry);
            return 0;
        }
        if(running && !own && !in_dialog && home_down()) home_wanted = 1;
        return os_vbr + 0x600;
    }
    if(what == 1) {
        if(code == 0x160 || code == 0x1E0 || code < 0x80 || !running) return os_vbr + 0x100;
        return crash(f, code, tea);
    }
    if(tea >= ADDIN && tea < ADDIN + CODE_MAX && tea < ADDIN + ((cur.size + 0xFFFF) & ~0xFFFFu)) {
        u32 i = (tea - ADDIN) >> 16;
        utlb_set(i, (ADDIN + (i << 16)) | 0x300, ((cur.code + (i << 16)) & 0x1FFFFFFF) | 0x1EC);
        return 0;
    }
    if(tea >= URAM && tea < URAM + 0x80000) {
        u32 i = (tea - URAM) >> 16;
        utlb_set(55 + i, (URAM + (i << 16)) | 0x300, ((URAM_P1 + (i << 16)) & 0x1FFFFFFF) | 0x1EC);
        return 0;
    }
    if(running && ((tea >> 24) == 0x44 || (tea >> 24) == 0x54 || (tea >> 24) == 0x5E)) {
        int keys = (tea >> 12) == 0x444B0;
        hook_gint();
        if(!emulate(f)) return crash(f, code, tea);
        if(keys && !in_dialog && home_down()) to_dialog(f, ui_home_entry);
        return 0;
    }
    /* Nothing else is mapped here. Not on to the OS: its answer is "System ERROR", and EXE there wipes the
       calculator. A function of the OS's that was given a bad address ends here too. */
    if(running) return crash(f, code, tea);
    return os_vbr + 0x400;
}
