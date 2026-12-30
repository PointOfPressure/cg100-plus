/* V1PWR: CG100+'s power-off picture when the calculator is switched off
   outside CG100+ (Sayer, 15 Dec: the OS hook; "the huge v1.0.0 update").

   The Casio Unlocked OS image (cu-loader, src/blob/hooks.S) hooks the OS's
   PowerOff(1) calls: SHIFT AC in GetKey and Auto Power Off. On batteries, out
   of Exam Mode, it reads \\fls0\CUHOOKS.BIN, which CG100+ writes (oshook.c),
   puts this payload in the scratch the OS's own off message uses (the VRAM's
   memory, 0x8C000000, 162 KB: the VRAM is kept in SPU and on-chip RAM, as the
   message keeps it) and calls hook_main with every interrupt masked. Its
   answer: 0 = the OS's PowerOff(0) (the same off, no message: the picture is
   this one's), anything else = the OS's own off message. The VRAM is put back
   after it, so on ON the OS shows its screen as it always does.

   The picture is boot.c's own, built here with BOOT_HOOK: the same renderer,
   the same frames as in CG100+ (v1pwrtest.py compares them). There is no
   room for a whole frame, so every row goes to the panel as it is drawn: the
   still while boot_still draws it (taking the boxes' pixels as it goes), then
   each frame's rows. Frames are timed by the RTC's 128 Hz counter (the OS's
   timers do not run here), one every OFF_FRAME_MS as in CG100+; a late one
   is skipped to the next moment, as there.

   V200ANIM: the other styles and effects (System > Display Settings > Power-off): mode 3 is a picture CG100+ packed
   behind the payload in the file (oshook.c, still_row here), then fxdraw.c's effect, the same code and the same frames
   as in CG100+: Fade, or (V210OFF) boot.c's tube for a whole picture. Mode 4 is Your Screen: the screen is Casio's, and it
   can't be read here (the VRAM's memory is this payload's), so the tube closes over it, whatever the Effect. Mode 5 is Name with
   CRT: its picture packed, then the very code CG100+'s own goes through. The beam's colour is in hook_look.

   Modes (the word at +8 of the payload, set by CG100+ as it writes the
   file), its low byte: 1 = the picture (Power-off Effect "CG100+"), 0 = the
   panel black at once (Power-off Effect "Off"), 2 = nothing drawn: the OS's
   own off message (Power-off Effect "Casio" with bit 8; "Casio" alone: no
   entry for this payload at all). V200ANIM: 3, 4 and 5; 3 with the effect's number (fxdraw.h) in bits 16 to 19.

   V101FIX: bit 8 (HOOK_RESTART) = Start in CG100+ is On. The image's start
   hook (id 2) opens CG100+ only when the OS itself starts, and a short off
   outside CG100+ only resumes where it was (Casio's HOME), so 1.0.0's switch
   seemed to do nothing. With the bit, this sets the OS's own "restart on this
   off" byte (the one its link code sets while a session is open: PowerOff
   then takes its deep branch at once, the branch an hour off takes), so ON
   starts the OS afresh, the start hook runs and CG100+ opens. The OS clears
   the byte at every start. Only on an OS whose PowerOff and the byte's
   reader are byte for byte the ones read here (restart_on_on). */
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>

#define DWIDTH  396
#define DHEIGHT 224
#define CGOS_H
#define BOOT_HOOK
#define BOOT_NO_PLAY

void *memcpy(void *d, void const *s, size_t n);
void *memset(void *d, int c, size_t n);
int memcmp(void const *a, void const *b, size_t n);

#include "../src/boot.c"
#include "../src/fxdraw.h"
#include "../src/exam.h"

/* ---- the panel (gint's r61524.c protocol). HOOK_HOST: the host test's
   stand-in (v1pwrtest.py), a 396 x 224 panel with the same window */
#ifdef HOOK_HOST
uint16_t host_panel[W * H];
int host_dark;                  /* V103POWER: panel_dark() calls */
int host_win0, host_win1, host_at, host_rows, host_window_calls;
uint32_t host_us, host_row_us;   /* the host clock, and what a row sent costs on it */
static int newpanel;
static void panel_open(void) { newpanel = 1; }
static void panel_close(void) {}
static void panel_window(int y0, int y1)
{
    host_win0 = y0; host_win1 = y1; host_at = y0 * W; host_window_calls++;
}
static void panel_row(uint16_t const *row)
{
    for(int x = 0; x < W; x++) {
        if(host_at < (host_win1 + 1) * W) host_panel[host_at] = row[x];
        host_at++;
    }
    host_rows++;
    host_us += host_row_us;
}
static void panel_black(int n) { for(int i = 0; i < n; i++) host_panel[host_at++] = 0; }
uint32_t host_ms(void);
void host_frame(int t);         /* the panel after each frame (t: its moment) */
static uint32_t now_ms(void) { return host_ms(); }
#define HOST_FRAME(t) host_frame(t)
static void clock_start(void) {}
#else
#define DISPLAY ((volatile uint16_t *)0xB4000000)
#define PRDR    ((volatile uint8_t *)0xA405013C)
#define R64CNT  ((volatile uint8_t *)0xA413FEC0)
#define CHCR0   ((volatile uint32_t *)0xFE00802C)

static inline void synco(void) { __asm__ volatile("synco" ::: "memory"); }

static void sel(uint16_t reg)
{
    *PRDR &= ~0x10;
    synco();
    *DISPLAY = reg;
    synco();
    *PRDR |= 0x10;
    synco();
}

/* new panels (2025-2026, version 50 or 82) take 0x2a / 0x2b windows; the
   old R61524 HSTART..VEND (mirrored), which the OS's own drawing relies on:
   kept and put back */
static int newpanel;
static uint16_t win[4];

static void panel_open(void)
{
    /* a transfer of the OS's still going: let it end (DMA channel 0, the
       panel's: enabled and not ended) */
    for(int i = 0; i < 2000000 && (*CHCR0 & 3) == 1; i++) {}
    sel(0x00da);
    (void)*DISPLAY;
    uint16_t v = *DISPLAY;
    newpanel = v == 50 || v == 82;
    if(!newpanel)
        for(int i = 0; i < 4; i++) { sel(0x210 + i); win[i] = *DISPLAY; }
}

static void panel_close(void)
{
    if(!newpanel)
        for(int i = 0; i < 4; i++) { sel(0x210 + i); *DISPLAY = win[i]; }
}

static void panel_window(int y0, int y1)
{
    if(newpanel) {
        sel(0x002a);
        *DISPLAY = 0; synco();
        *DISPLAY = 0; synco();
        *DISPLAY = (395 >> 8) & 3; synco();
        *DISPLAY = 395 & 0xff; synco();
        sel(0x002b);
        *DISPLAY = (y0 >> 8) & 3; synco();
        *DISPLAY = y0 & 0xff; synco();
        *DISPLAY = (y1 >> 8) & 3; synco();
        *DISPLAY = y1 & 0xff; synco();
        sel(0x002c);
    }
    else {
        uint16_t const v[4] = { 0, 395, (uint16_t)y0, (uint16_t)y1 };
        for(int i = 0; i < 4; i++) { sel(0x210 + i); *DISPLAY = v[i]; }
        sel(0x200); *DISPLAY = 0;
        sel(0x201); *DISPLAY = 0;
        sel(0x202);
    }
}

static void panel_row(uint16_t const *row)
{
    for(int x = 0; x < W; x++) *DISPLAY = row[x];
}

static void panel_black(int n)
{
    for(int i = 0; i < n; i++) *DISPLAY = 0;
}

/* the RTC's 64 Hz divider counts 128 a second (bits 0-6); read until two
   reads agree (it may move under a read) */
static uint32_t ticks;
static uint8_t last;
static uint8_t r64(void)
{
    uint8_t a, b;
    do { a = *R64CNT & 0x7f; b = *R64CNT & 0x7f; } while(a != b);
    return a;
}
static void clock_start(void) { last = r64(); ticks = 0; }
#define HOST_FRAME(t) ((void)0)
static uint32_t now_ms(void)
{
    uint8_t v = r64();
    ticks += (uint8_t)(v - last) & 0x7f;
    last = v;
    return ticks * 1000 / 128;
}
#endif


/* ---- V103POWER: the backlight dark when the picture ends on black (or at once for
   Off), as the OS's own panel off starts (0x80074672: duty 0). PowerOff then paints its
   work area white (0x80307040) about 20 ms before its own backlight off: unseen now.
   gint's / lib/backlight.c's write: new panels command 0x51, old ones register 0x5A1;
   on 02.20 the OS's shadow of the duty too (0x8C04D7CC, as its 0x80074AF8 keeps it).
   The OS's wake lights it again (its LCD init, then the user's level). */
static void panel_dark(uint32_t os)
{
#ifdef HOOK_HOST
    (void)os;
    host_dark++;
#else
    if(newpanel) { sel(0x0051); *DISPLAY = 0; synco(); }
    else { sel(0x05a1); *DISPLAY = 0; synco(); }
    if(os == 0x0220) *(volatile uint32_t *)0x8C04D7CC = 0;
#endif
}

/* ---- the rows */
static uint16_t rowbuf[W] __attribute__((aligned(32)));   /* (rows are written in pairs of pixels) */
static bool still_rows;          /* boot_still is drawing: take the boxes' pixels */

uint16_t *boot_row(int y) { (void)y; return rowbuf; }
void boot_rows(int y0, int y1) { panel_window(y0, y1 - 1); }
void boot_row_done(int y, uint16_t *row)
{
    if(still_rows) {
        if(y == 0) off_boxes();      /* (boot_still has set mark_box by now) */
        off_still_row(y, row);
    }
    panel_row(row);
}

/* ---- memory: the area after this payload's own bytes and bss */
static uint8_t *heap, *heap_end;
void *boot_hook_alloc(unsigned n)
{
    uint8_t *p = (uint8_t *)(((uintptr_t)heap + 31) & ~(uintptr_t)31);
    if(p + n > heap_end) return NULL;
    heap = p + n;
    return p;
}

/* ---- the entry */
typedef struct {
    uint32_t size;              /* 32 */
    uint16_t abi, id;           /* 1, 1 (power-off) */
    uint32_t flags;             /* bit 0: Auto Power Off (else SHIFT AC) */
    uint32_t os;                /* 0x0220, 0x0200 */
    uint32_t r4;                /* PowerOff's r4 (1) */
    uint32_t area0, area1;      /* the area: this payload from area0 */
    uint32_t payload;           /* its bytes (bss after them) */
} hook_ctx_t;

extern uint32_t hook_mode;      /* (offhook_start.S: the header's word) */
/* V110FIXES: the User Name, filled in by CG100+ when it writes the file (oshook.c; x1 0: none) */
#ifndef HOOK_HOST
__attribute__((section(".text.owner"), used)) boot_owner_t const volatile hook_owner = { 0 };
__attribute__((section(".text.owner"), used, aligned(4))) boot_look_t const volatile hook_look = { { 255, 26, 8 }, 0, 0, { { 0 } } };
#else
boot_owner_t hook_owner;
boot_look_t hook_look = { { 255, 26, 8 }, 0, 0, { { 0 } } };
uint8_t const *host_still;      /* (the packed picture) */
#endif

/* ---- V101FIX: ON restarts the OS (Start in CG100+ On) */
#define HOOK_RESTART 0x100
static uint32_t fnv(uint8_t const *p, uint32_t n)
{
    uint32_t h = 0x811C9DC5;
    for(uint32_t i = 0; i < n; i++) h = (h ^ p[i]) * 0x01000193;
    return h;
}
#ifdef HOOK_HOST
/* the host test's ROM and RAM (v1pwrtest, v101boottest): none = nothing done */
__attribute__((weak)) uint8_t const *host_rom_at(uint32_t a) { (void)a; return NULL; }
__attribute__((weak)) uint8_t *host_ram_at(uint32_t a) { (void)a; return NULL; }
#define ROM(a) host_rom_at(a)
#define RAM(a) host_ram_at(a)
#else
#define ROM(a) ((uint8_t const *)(uintptr_t)(a))
#define RAM(a) ((uint8_t *)(uintptr_t)(a))
#endif
/* The OS's PowerOff (its bytes to the next function, literal pools included: lib/power.c's own
   proof), the word in its literal pool that holds the byte's reader (02.20 0x803070A8: mov.l, jsr,
   then the deep branch when it answers 1), the reader (mov.l @(disp,pc),r6; mov.b @r6,r2; tst;
   movt; rts; xor #1: "the byte is not 0") and the byte its literal names. */
static struct { uint32_t os, off, len, sum, lit, reader, byte; } const restart_os[] = {
    { 0x0220, 0x80306F50, 0x4D0, 0x4DA0310D, 0x80307170, 0x801B70D8, 0x8C073514 },
    { 0x0200, 0x802A2428, 0x4AC, 0xE49F7510, 0x802A2648, 0x8015DA74, 0x8C072034 },
};
static uint8_t const reader_code[12] = { 0xd6, 0x3e, 0x62, 0x60, 0x22, 0x28, 0x00, 0x29, 0x00, 0x0b, 0xca, 0x01 };
static uint32_t rd32(uint8_t const *p) { return (uint32_t)p[0] << 24 | p[1] << 16 | p[2] << 8 | p[3]; }
/* LOCK: the OS keeps which app is open (its place on HOME, -1 on HOME itself) through that
   restart and opens it again, before the start hook: CG100+ did not come up after an off inside
   one of Casio's apps (the emulator, 02.00: Calculate, Statistics). So it is set to HOME as
   well; what was typed on that app's screen is lost in the restart either way. Its getter
   (mov.l @(0x8c,pc),r6; rts; mov.l @r6,r0) and its literal are proved as the byte's are. */
static struct { uint32_t os, getter; } const app_os[] = { { 0x0220, 0x80306BDA }, { 0x0200, 0x802A20B2 } };
#define APP_OPEN 0xFD801A34u
static uint8_t const getter_code[6] = { 0xd6, 0x8c, 0x00, 0x0b, 0x60, 0x62 };
static void app_to_home(uint32_t os)
{
    for(unsigned i = 0; i < sizeof app_os / sizeof app_os[0]; i++) {
        if(app_os[i].os != os) continue;
        uint8_t const *g = ROM(app_os[i].getter), *lit = ROM(((app_os[i].getter + 4) & ~3u) + 0x8c * 4);
        uint8_t *w = RAM(APP_OPEN);
        if(!g || !lit || !w || memcmp(g, getter_code, 6) || rd32(lit) != APP_OPEN) return;
#ifdef HOOK_HOST
        memset(w, 0xff, 4);
#else
        *(volatile uint32_t *)w = 0xFFFFFFFF;
#endif
    }
}
/* 1: the byte set (ON restarts the OS); 0: an OS not proved here, nothing written */
static int restart_on_on(uint32_t os)
{
    for(unsigned i = 0; i < sizeof restart_os / sizeof restart_os[0]; i++) {
        if(restart_os[i].os != os) continue;
        uint8_t const *po = ROM(restart_os[i].off), *lit = ROM(restart_os[i].lit);
        uint8_t const *rd = ROM(restart_os[i].reader);
        uint8_t const *rdlit = ROM(((restart_os[i].reader + 4) & ~3u) + 0x3e * 4);
        uint8_t *b = RAM(restart_os[i].byte);
        if(!po || !lit || !rd || !rdlit || !b) return 0;
        if(fnv(po, restart_os[i].len) != restart_os[i].sum) return 0;
        if(rd32(lit) != restart_os[i].reader || memcmp(rd, reader_code, 12)) return 0;
        if(rd32(rdlit) != restart_os[i].byte) return 0;
        *(volatile uint8_t *)b = 1;
        return 1;
    }
    return 0;
}
extern uint8_t __bss_start[], __bss_end[];

/* ---- V200ANIM: the packed picture: u32 its bytes, u16 colours, u16 0, the colours (RGB565), 224 u16 (where each row
   starts, from the first row's), then the rows. A row is tokens: 0b0Bnnnnnn: n + 1 colours follow, a byte each, + 256 B;
   0b1PPnnnnn: n + 2 pixels as the ones 1 << PP before (n 31: and as many more as the next byte says) */
static uint8_t const *st_at, *st_pal, *st_row, *st_px;
static uint16_t (*strows)[W];           /* the last TUBE_ROWS rows */
static int16_t st_y[TUBE_ROWS];
static uint16_t st_cols[512];
static bool st_keys;                    /* rows of the colours' numbers (the tube looks them up itself, boot.c) */
static uint16_t rd16(uint8_t const *p) { return (uint16_t)(p[0] << 8 | p[1]); }
static void still_open(uint8_t const *p)
{
    st_at = p;
    st_pal = p + 8;
    st_row = st_pal + 2 * rd16(p + 4);
    st_px = st_row + 2 * H;
    for(int i = 0; i < rd16(p + 4) && i < 512; i++) st_cols[i] = rd16(st_pal + 2 * i);
    st_keys = false;
    for(int i = 0; i < TUBE_ROWS; i++) st_y[i] = -1;
    strows = boot_hook_alloc(TUBE_ROWS * sizeof *strows);
}
static uint16_t const *still_row(int y);
static bool still_tube(uint8_t const c[3])
{
    st_keys = true;
    for(int i = 0; i < TUBE_ROWS; i++) st_y[i] = -1;
    return tube_begin(still_row, c, st_cols, rd16(st_at + 4));
}
static uint16_t const *still_row(int y)
{
    int k = y % TUBE_ROWS;
    uint16_t *const strow = strows[k];
    if(y == st_y[k]) return strow;
    uint8_t const *p = st_px + rd16(st_row + 2 * y);
    uint16_t *o = strow, *e = strow + W;
    st_y[k] = (int16_t)y;
    while(o < e) {
        int c = *p++;
        if(c & 0x80) {
            uint16_t const *s = o - (1 << (c >> 5 & 3));
            int n = (c & 31) + 2;
            if(n == 33) n += *p++;
            if(s < strow) break;
            while(n-- > 0 && o < e) *o++ = *s++;
        }
        else {
            int bank = c << 2 & 256;
            for(int n = (c & 63) + 1; n > 0 && o < e; n--, p++) *o++ = st_keys ? (uint16_t)(bank + *p) : st_cols[bank + *p];
        }
    }
    return strow;
}

/* frames from the moment t0 on, one every OFF_FRAME_MS from hold, each at its moment, the last at end (black); a late one goes
   at once and the next is the one after the time it is then */
static void play(uint32_t t0, int hold, int end, void (*frame)(int t))
{
    for(int k = hold / OFF_FRAME_MS + 1; ; ) {
        int t = k * OFF_FRAME_MS < end ? k * OFF_FRAME_MS : end;
        while((int)(now_ms() - t0) < t) {}
        frame(t);
        HOST_FRAME(t);
        if(t >= end) break;
        int now = (int)(now_ms() - t0);
        k = now >= (k + 1) * OFF_FRAME_MS ? now / OFF_FRAME_MS + 1 : k + 1;
    }
}
static void tube_at(int t) { int r[2]; off_frame(t, NULL, r); }
static void screen_at(int t) { tube_at(t + OFF_HOLD_MS); }       /* (nothing is shown first) */
static void fade_at(int t)
{
    panel_window(0, H - 1);
    for(int y = 0; y < H; y++) { fade_row(t - OFF_HOLD_MS, y, rowbuf, still_row(y)); panel_row(rowbuf); }
}

#ifndef HOOK_HOST
__attribute__((section(".text.main")))
#endif
int hook_main(hook_ctx_t const *ctx)
{
    if(ctx->size < 32 || ctx->abi != 1 || ctx->id != 1) return 1;
    /* LOCK: not in Exam Mode: a restart loses what was typed in it */
    if((hook_mode & HOOK_RESTART) && !exam_log_on(ROM(EXAM_LOG)) && restart_on_on(ctx->os))
        app_to_home(ctx->os);
    if((hook_mode & 0xff) == 2) return 1;      /* V101FIX: Power-off Effect Casio: the OS's own off */
    int mode = hook_mode & 0xff, fx = hook_mode >> 16 & 15;
#ifndef HOOK_HOST
    if((uintptr_t)__bss_end > ctx->area1) return 1;
    /* the packed picture lies behind the payload's own bytes, where the bss is: up to the end of the area */
    uint32_t end = ctx->area1;
    if(mode == 3 || mode == 5) {
        uint8_t *s = __bss_start;
        uint32_t n = (rd32(s) + 3) & ~3u;
        if((uintptr_t)s + n > ctx->area0 + ctx->payload || (uintptr_t)__bss_end + n + CRT_STILL + PAL_PX * 4 + TUBE_ROWS * W * 2 + 128 > ctx->area1) mode = 1;
        else {
            end -= n;
            for(int i = (int)n / 4 - 1; i >= 0; i--) ((uint32_t *)end)[i] = ((uint32_t *)s)[i];
        }
    }
    memset(__bss_start, 0, __bss_end - __bss_start);
    heap = __bss_end;
    heap_end = (uint8_t *)end;
    if(mode == 3 || mode == 5) still_open((uint8_t *)end);
#else
    static uint8_t host_heap[0x20000];
    heap = host_heap; heap_end = host_heap + sizeof host_heap;
    crt = NULL;
    if(mode == 3 || mode == 5) still_open(host_still);
#endif
    panel_open();
    clock_start();
    uint8_t const c[3] = { hook_look.c[0], hook_look.c[1], hook_look.c[2] };
    bool shown = false;
    uint32_t t0;
    if(mode == 5) {
        tint_from(c);
        mark_cx = hook_look.cx;
        for(int b = 0; b < 2; b++) for(int i = 0; i < 4; i++) mark_box[b][i] = hook_look.box[b][i];
        mode = 3;                       /* (no room for the still's tables: as any other picture) */
        fx = FX_CRT;
        if(strows && crt_get(box_px())) {
            glow_begin();
            still_rows = true;
            panel_window(0, H - 1);
            for(int y = 0; y < H; y++) { memcpy(rowbuf, still_row(y), sizeof rowbuf); boot_row_done(y, rowbuf); }
            still_rows = false;
            HOST_FRAME(0);
            goto close;
        }
    }
    if((mode == 3 && strows && (fx == FX_FADE || tube_ahead())) || (mode == 4 && tube_begin(NULL, c, NULL, 0))) {
        if(mode == 3) {
            panel_window(0, H - 1);
            for(int y = 0; y < H; y++) panel_row(still_row(y));
            HOST_FRAME(0);
            if(fx != FX_FADE) still_tube(c);
        }
        if(mode == 4) play(now_ms(), 0, OFF_MS - OFF_HOLD_MS, screen_at);
        else if(fx == FX_FADE) play(now_ms(), OFF_HOLD_MS, OFF_HOLD_MS + FADE_MS, fade_at);
        else play(now_ms(), OFF_HOLD_MS, OFF_MS, tube_at);
        shown = true;
    }
    if(shown) {
        panel_dark(ctx->os);
        panel_close();
        return 0;
    }
    if(mode != 1 || !crt_get(16384)) {
        /* Off (or no room for the tables, which the test rules out): black */
        panel_window(0, H - 1);
        panel_black(W * H);
        HOST_FRAME(-1);
        panel_dark(ctx->os);
        panel_close();
        return 0;
    }
    boot_owner = hook_owner.x1 ? (boot_owner_t const *)&hook_owner : NULL;
    /* the still, to the panel as it is drawn (the cut) */
    panel_window(0, H - 1);
    /* its shapes lie where the tables come after it: both don't fit */
    _Static_assert(sizeof(shapes_t) + sizeof mspan <= CRT_STILL, "the shapes in the tables' place");
    sh = (shapes_t *)crt;
    still_rows = true;
    boot_still();
    still_rows = false;
    beam_tables();
    HOST_FRAME(0);
close:
    t0 = now_ms();
    off_tables();
    off_rewind(NULL);
    off_shown = true;
    play(t0, 0, OFF_MS, tube_at);
    panel_dark(ctx->os);
    panel_close();
    return 0;
}

/* ---- what the compiler may call */
#ifndef HOOK_HOST
void *memcpy(void *d, void const *s, size_t n)
{
    uint8_t *a = d; uint8_t const *b = s;
    if(!(((uintptr_t)a | (uintptr_t)b | n) & 3)) {
        uint32_t *a4 = d; uint32_t const *b4 = s;
        for(size_t i = 0; i < n / 4; i++) a4[i] = b4[i];
        return d;
    }
    for(size_t i = 0; i < n; i++) a[i] = b[i];
    return d;
}
void *memset(void *d, int c, size_t n)
{
    uint8_t *a = d;
    if(!(((uintptr_t)a | n) & 3)) {
        uint32_t v = (uint8_t)c * 0x01010101u, *a4 = d;
        for(size_t i = 0; i < n / 4; i++) a4[i] = v;
        return d;
    }
    for(size_t i = 0; i < n; i++) a[i] = (uint8_t)c;
    return d;
}
int memcmp(void const *a, void const *b, size_t n)
{
    uint8_t const *x = a, *y = b;
    for(size_t i = 0; i < n; i++) if(x[i] != y[i]) return x[i] - y[i];
    return 0;
}
void *malloc(size_t n) { return boot_hook_alloc(n); }
void free(void *p) { (void)p; }
#endif
