/* V110FIXES: lib/cable.c, lib/remote.c and lib/remotefs.c on a computer that enumerates (v110linktest.py).
   The clock is simulated: a tick of 16 ms is one cg_idle(). The host configures the device ENUM ms after the
   module goes on with a cable in; the OS (a file save, the battery reading) runs through a world
   switch, and one with the module on is what froze the calculator: counted as BAD. usb_close() with a transfer
   that never ended waits for ever in gint: HANG.
   V200CABLE: the module as gint leaves it: usb_close() keeps SYSCFG as it is, and a world switch powers the module and puts
   that back. A pull-up with our link closed is a device nobody answers: GHOST. The computer may be slow (its -110: seconds),
   reset the device in between, or give up until it is plugged in again.
   V200CASIOLINK: Screen Receiver's session: scrusb.c's place is taken here (its module left alone by a world switch, and quiet for it),
   lib/scrproto.c is the real one, and the computer reads what waits.
     linkhost SCENARIO        prints "opens N host N bad N hang N ..."
     linkhost pipe DIR        messages on stdin ("app type hex"), answers on stdout: cg100-remote's end */
#include "../../../lib/cg.h"
#include "../../../lib/usbflash.h"
#include "../../../lib/cable.h"
#include "../../../lib/linkplan.h"
#include "../../../lib/scrusb.h"
#include <gint/gint.h>
#include <gint/drivers.h>
#include <gint/usb.h>
#include <gint/usb-ff-bulk.h>
#include <gint/mpu/usb.h>
#include <gint/clock.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dirent.h>
#include <unistd.h>
#include <sys/stat.h>

#define ENUM 300
void cg_remote_idle(void);
void cg_remote_poll(void);

static uint32_t now = 1000, on_at;
static bool cable, computer, module_on, pending, reading = true, pipe_mode;
static int opens, hosts, bad, hang, sent, max_gap_open;
static bool counted;
fake_usb_t SH7305_USB;
static uint16_t kept;                           /* gint's copy of SYSCFG */
static bool powered, wanted = true, casio, seen_up;
static int ghosts, quick, unasked, two;         /* pull-ups nobody answers; back within CG_LINK_GAP_MS; not wanted; beside Casio's */
static uint32_t down_at;
/* this computer: ms to configure, a reset on the way (0: none), never */
static uint32_t slow = ENUM, reset_at, reset_for;
static bool gives_up;
usb_interface_t const usb_ff_bulk;
/* (Select Connection Mode: no case opens it) */
char const *cg_os_version(void) { return ""; }
void cg_os_keys_drop(void) {}
uint16_t gint_vram[DWIDTH * DHEIGHT];
uint32_t key_last_at;
bool cg_files_sandbox;

uint32_t cg_ms(void) { return now; }
void sleep_us(uint64_t us) { now += (uint32_t)(us / 1000); }
bool key_fresh_down(void) { return false; }
void cg_clock_os(void) { }
void cg_mark(int id) { (void)id; }
int cg_usb_cable(void) { return cable; }
int backlight_get(void) { return 0; }
bool backlight_init(void) { return false; }
void backlight_set(int v) { (void)v; }
void backlight_restore(void) { }
void put_state(char const *t) { (void)t; }
void put_begin(uint32_t n) { (void)n; }
void put_chunk(uint32_t n) { (void)n; }
void put_version(void) { }
int put_save(char *t, int n) { (void)t; (void)n; return 0; }

/* Screen Receiver's module: on the bus, what it carries, "not now" for the OS */
static scr_t *scr;
static fast_t *fst;     /* our own program's */
static int fst_pics;
static bool scr_held, scr_set, scr_plug;
static uint32_t scr_at;
static int scr_opens, scr_shut, scr_pics, scr_checks;

static bool pulled(void) { return powered && SH7305_USB.SYSCFG.DPRPU && SH7305_USB.SYSCFG.USBE; }
/* what the computer's end sees, at every step */
static void look(void)
{
    bool up = pulled();         /* (not "and the cable": a plug that bounces is not ours to count) */
    if(pulled() && !module_on && !scr) ghosts++;
    if(pulled() && !wanted && !scr) unasked++;
    if(scr && module_on) two++;
    if(pulled() && casio) two++;
    if(up && !seen_up && down_at && now - down_at < CG_LINK_GAP_MS) quick++;
    if(!up && seen_up) down_at = now;
    seen_up = up;
}
static bool configured(void)
{
    uint32_t t = now - on_at;
    if(!module_on || !cable || !computer || gives_up || t < slow) return false;
    return !(reset_at && t >= reset_at && t < reset_at + reset_for);
}
bool cg_link_wanted(void) { return wanted; }
static bool hpowered(void) { return powered; }
static void hpoweron(void) { powered = true; }
static void hpoweroff(void) { powered = false; look(); }
gint_driver_t drv_usb = { hpowered, hpoweron, hpoweroff };
/* the OS: the module's registers kept before it and put back after it, the module powered for that */
int gint_world_switch(gint_call_t ms)
{
    if(module_on) bad++;
    if(scr) {                   /* (shared: gint leaves it alone) */
        if(!scr_held) bad++;
        now += ms ? (uint32_t)ms : 40;
        return 0;
    }
    if(powered) kept = SH7305_USB.SYSCFG.word;
    now += ms ? (uint32_t)ms : 40;
    powered = true;
    SH7305_USB.SYSCFG.word = kept;
    /* (as it was before V200CABLE, look() here saw the pull-up of the last link) */
    return 0;
}
int usb_open(usb_interface_t const **i, int cb)
{
    (void)i; (void)cb;
    module_on = powered = true; on_at = now; opens++; counted = false; pending = false;
    SH7305_USB.SYSCFG.word = 0x491;
    look();
    SH7305_USB.INTSTS0.VBSTS = cable;
    return 0;
}
void scr_usb_open(scr_t *s, fast_t *f)
{
    if(!s == !f) bad++;
    fst = f;
    if(f) { static scr_t none; scr = &none; } else scr = s;
    scr_at = now; scr_opens++; scr_held = scr_set = scr_plug = false;
    if(module_on) two++;
    powered = true;
    SH7305_USB.SYSCFG.word = 0x491;
    look();
}
void scr_usb_close(void)
{
    if(!scr) scr_shut++;        /* (closed twice) */
    scr = NULL;
    fst = NULL;
    SH7305_USB.SYSCFG.DPRPU = 0; SH7305_USB.SYSCFG.USBE = 0;
    powered = false;
    look();
}
void scr_usb_hold(bool on) { if(!scr || on == scr_held) bad++; scr_held = on; }
bool scr_usb_plug_moved(void) { bool m = scr_plug; scr_plug = false; return m; }
void scr_usb_lock(void) { }
void scr_usb_unlock(void) { }
void scr_usb_go(void) { if(!fst) bad++; }
/* Our own program: says it is there, reads what waits, answers each picture */
static void fst_step(void)
{
    static uint8_t m[FAST_SLOT];
    static uint32_t hello;
    static int n;
    bool there = cable && !scr_held && now - scr_at > 300;
    if(there != scr_set) { scr_set = there; fast_reset(fst); hello = now - 3000; n = 0; }
    if(!there || !reading) return;
    uint8_t say[46] = { [12] = 'c', 'g' };
    if(!fst->watched && now - hello > 1000) { memcpy(say + 28, "cgview", 6); fast_given(fst, say, 44); hello = now; }
    uint8_t const *p;
    for(int k; (k = fast_next(fst, 512, &p));) {
        memcpy(m + n, p, (size_t)k);
        n += k;
        if(k == 512) continue;
        uint32_t size = m[4] | m[5] << 8;
        if(size + 44 != (uint32_t)n) bad++;
        if(!memcmp(m + 28, "area", 4) && m[47] & FAST_LAST) {
            memcpy(say + 28, "got\0\0\0", 6); say[44] = m[44]; say[45] = m[45];
            fast_given(fst, say, 46);
            fst_pics++;
        }
        n = 0;
    }
}
static void scr_ask(int op, uint32_t n, scr_cmd_t *c)
{
    uint8_t b[31] = { 'U', 'S', 'B', 'C', 1, 0, 0, 0, (uint8_t)n, (uint8_t)(n >> 8), 0, 0, op == 0xC2 ? 0 : 0x80, 0, 16, (uint8_t)op };
    b[21] = (uint8_t)(n >> 8); b[22] = (uint8_t)n;
    if(!scr_command(scr, b, 31, now, c)) bad++;
}
/* ... and the computer it is on: a program that reads all that waits */
static void scr_step(void)
{
    static bool was;
    if(!scr) return;
    if(was != cable) { was = cable; scr_plug = true; }
    if(fst) { fst_step(); return; }
    uint32_t t = now - scr_at;
    bool there = cable && computer && !gives_up && t >= slow && !(reset_at && t >= reset_at && t < reset_at + reset_for);
    if(there != scr_set) { scr_set = there; if(there) scr_configured(scr, now); else scr_gone(scr); }
    if(!there || !reading) return;
    for(int i = 0; i < 12; i++) {
        scr_cmd_t c;
        scr_ask(0xC0, 16, &c);
        uint32_t n = (uint32_t)c.small[6] << 8 | c.small[7], p = scr->pics;
        if(!n) return;
        scr_ask(0xC1, n, &c);
        bool q = c.n == 8 && c.data[0] == 0x16;
        scr_taken(scr, c.n, now);
        scr_pics += (int)(scr->pics - p);
        if(q) { scr_checks++; scr_ask(0xC2, 8, &c); scr_given(scr, (uint8_t const *)"\x06" "020010D", 8, now); }
    }
}
void usb_pipe_init_transfers(void) { pending = false; }
void usb_close(void)
{
    if(pending) { hang++; pending = false; }
    look();                     /* (rule 2: the pull-up is off before it) */
    module_on = false;
    kept = SH7305_USB.SYSCFG.word;
    powered = false;
    look();
}
bool usb_is_open(void) { return configured(); }
static void out_bytes(void const *d, int n)
{
    if(pipe_mode) for(int k = 0; k < n; k++) printf("%02x", ((uint8_t const *)d)[k]);
}
int usb_write_sync_timeout(int p, void const *d, int n, bool dma, timeout_t const *t)
{
    (void)p; (void)dma;
    if(!configured() || !reading) { pending = true; now += (uint32_t)t->ms; return -1; }
    sent += n;
    out_bytes(d, n);
    return 0;
}
int usb_commit_sync_timeout(int p, timeout_t const *t)
{
    (void)p;
    if(!configured() || !reading) { pending = true; now += (uint32_t)t->ms; return -1; }
    if(pipe_mode) { printf("\n"); fflush(stdout); }
    return 0;
}
int usb_ff_bulk_output(void) { return 0; }
int usb_ff_bulk_input(void) { return 1; }

static usb_fxlink_header_t mh;
static bool have;
static uint8_t body[4096];
static uint32_t body_at;
int usb_read_sync_timeout(int p, void *d, int n, bool dma, timeout_t const *t)
{
    (void)p; (void)dma; (void)t;
    if(body_at + (uint32_t)n > mh.size) return -1;
    memcpy(d, body + body_at, (size_t)n);
    body_at += (uint32_t)n;
    return n;
}
bool usb_fxlink_fill_header(usb_fxlink_header_t *h, char const *app, char const *type, uint32_t size)
{
    memset(h, 0, sizeof *h);
    h->version = 0x100; h->size = size;
    snprintf(h->application, 16, "%s", app); snprintf(h->type, 16, "%s", type);
    return true;
}
bool usb_fxlink_handle_messages(usb_fxlink_header_t *h) { if(!have) return false; have = false; *h = mh; return true; }
void usb_fxlink_drop_transaction(void) { }
static void message(char const *type, char const *text)
{
    usb_fxlink_fill_header(&mh, "cg", type, (uint32_t)strlen(text));
    memcpy(body, text, strlen(text));
    body_at = 0;
    have = true;
}

/* lib/files.c's and lib/battery.c's way in (their source: v110linktest.py reads it) */
#ifndef OLD
static void os_file(void) { cg_os_run(0); look(); }
static void os_battery(void) { if(!cg_remote_open()) { cg_os_run(0); look(); } }
#else       /* as it was to 1.0.4 (built against that remote.c by hand: REPORT-v110fixes.md has the counts) */
static void world_switch(void) { gint_world_switch(0); look(); }
static void os_file(void) { bool u = usb_is_open(); if(u) cg_remote_stop(); world_switch(); if(u) cg_remote_start(); }
static void os_battery(void) { if(!usb_is_open()) world_switch(); }
bool fs_ask(char const *r) { (void)r; return false; }
int usb_write_sync(int p, void const *d, int n, bool dma) { timeout_t t = { 1000000 }; if(!configured() || !reading) hang++; return usb_write_sync_timeout(p, d, n, dma, &t); }
int usb_read_sync(int p, void *d, int n, bool dma) { return usb_read_sync_timeout(p, d, n, dma, 0); }
int usb_commit_sync(int p) { return configured() && reading ? 0 : -1; }
void usb_fxlink_text(char const *t, int n) { (void)t; (void)n; }
void usb_fxlink_image(int t, int w, int h, int s, void const *d) { (void)t; (void)w; (void)h; (void)s; (void)d; if(!configured() || !reading) hang++; }
void usb_fxlink_screenshot(bool b) { usb_fxlink_image(b, 0, 0, 0, 0); }
#endif

static char dir[256] = "/nowhere";
static void path(char *o, char const *n) { snprintf(o, 512, "%s/%s", dir, n); for(; *o; o++) if(*o == '\\') *o = '/'; }
int file_size(char const *n)
{
    char p[512]; struct stat s;
    os_file(); path(p, n);
    return stat(p, &s) ? -1 : (int)s.st_size;
}
int file_delete(char const *n) { char p[512]; os_file(); path(p, n); return unlink(p) ? -1 : 0; }
int file_read_part(char const *n, int at, void *d, int size)
{
    char p[512];
    os_file(); path(p, n);
    FILE *f = fopen(p, "rb");
    if(!f) return -1;
    fseek(f, (long)at, SEEK_SET);
    int r = (int)fread(d, 1, (size_t)size, f);
    fclose(f);
    return r;
}
int file_read(char const *n, void *d, int size) { (void)n; (void)d; (void)size; return -1; }
int file_find_all(char const *pat, file_find_t *e, int max)
{
    char p[512];
    os_file(); path(p, pat);
    p[strlen(p) - 1] = 0;
    DIR *d = opendir(p);
    if(!d) return -1;
    int n = 0;
    struct dirent *q;
    while(n < max && (q = readdir(d))) {
        if(q->d_name[0] == '.') continue;
        char f[1024]; struct stat s;
        snprintf(f, sizeof f, "%s/%s", p, q->d_name);
        stat(f, &s);
        snprintf(e[n].name, sizeof e[n].name, "%.*s", (int)sizeof e[n].name - 1, q->d_name);
        e[n].size = s.st_size; e[n].folder = S_ISDIR(s.st_mode); n++;
    }
    closedir(d);
    return n;
}

/* ms of a waiting add-in; keys, saves, battery readings and messages every so many ms (0: never) */
static void run(uint32_t ms, uint32_t key, uint32_t save, uint32_t batt, uint32_t msg)
{
    uint32_t t0 = now, k = now, s = now, b = now, m = now, closed = 0;
    while(now - t0 < ms) {
        now += 16;
        SH7305_USB.INTSTS0.VBSTS = module_on && cable;
        if(configured() && !counted) { counted = true; hosts++; }
        scr_step();
        cg_remote_idle();
        cg_remote_poll();
        look();
        if(key && now - k >= key) { k = now; key_last_at = now; gint_vram[(now >> 4) % (DWIDTH * DHEIGHT)] ^= 0xffff; cg_screen_drawn(); }
        if(save && now - s >= save) { s = now; os_file(); }
        if(batt && now - b >= batt) { b = now; os_battery(); }
        if(msg && now - m >= msg && configured()) { m = now; message("ver", ""); }
        if(configured()) closed = now;
        else if(closed && (int)(now - closed) > max_gap_open) max_gap_open = (int)(now - closed);
    }
}
static void say_all(void)
{
    printf("opens %d host %d bad %d hang %d sent %d gap %d up %d ghosts %d quick %d unasked %d two %d screens %d pics %d on %d\n", opens, hosts, bad, hang, sent, max_gap_open,
           configured(), ghosts, quick, unasked, two + scr_shut, scr_opens, scr_pics + fst_pics, cg_screen_on());
}

/* any order of a cable that bounces, keys, saves, battery readings, Casio's sessions, the setting, messages, a restart; a
   computer that is slow, resets, gives up. Then quiet: a wanted link comes up, one that is not wanted leaves the bus alone */
static uint32_t seed;
static uint32_t rnd(uint32_t n) { seed = seed * 1103515245u + 12345u; return (seed >> 16) % n; }
static void other_computer(void)
{
    slow = rnd(4) ? 200 + rnd(400) : 1000 + rnd(9000);
    reset_at = rnd(3) ? 0 : slow + rnd(4000);
    reset_for = 300 + rnd(5000);
    gives_up = !rnd(6);
}
static void random_order(uint32_t s, uint32_t things)
{
    seed = s;
    wanted = rnd(3) != 0;
    cable = rnd(2);
    other_computer();
    cg_remote_start(); look();
    for(int i = 0; i < 400; i++) {
        int was = opens;
        switch(rnd(things)) {
        case 0: cable = !cable; run(rnd(300), 0, 0, 0, 0); break;                                   /* in, out */
        case 1: for(uint32_t n = rnd(6); n--; run(16 + rnd(60), 0, 0, 0, 0)) cable = !cable; break;  /* it bounces */
        case 2: for(uint32_t n = 1 + rnd(8); n--; ) os_file(); break;
        case 3: os_battery(); break;
        case 4:                                 /* a session of Casio's, the cable pulled out in it or not */
            cg_cable_casio(true);
            casio = true; look(); casio = false;
            cg_os_run((int)(5 + rnd(60000)));
            if(!rnd(3)) cable = !cable;
            cg_cable_casio(false); look();
            break;
        case 5: wanted = !wanted; cg_remote_idle(); look(); break;                                   /* Link > When plugged in */
        case 6: cg_remote_stop(); look(); now += rnd(3000); cg_remote_start(); look(); break;       /* off and on, a restart */
        case 7: if(configured()) message("ver", ""); run(500, 0, 0, 0, 0); break;
        case 8: now += rnd(20000); look(); break;                                                   /* a long sum: nobody looks */
        case 9: other_computer(); break;
        case 12: case 13: if(!cg_screen_on()) { cg_screen_start(rnd(2)); look(); run(rnd(9000), rnd(2) ? 300 : 0, rnd(2) ? 0 : 2000, 10000, 0); break; } /* fall through */
        case 14: cg_screen_stop("Screen Receiver ended: Stop"); look(); break;
        case 15: reading = !reading; cg_screen_drawn(); break;
        default: run(rnd(30000), rnd(2) ? 700 : 0, rnd(3) ? 0 : 3000, 10000, 0);
        }
        (void)was;
    }
    /* the end: the cable put in again, a computer that answers */
    reading = true;
    cable = false; run(3000, 0, 0, 0, 0);
    if(cg_screen_on()) bad++;
    slow = ENUM; reset_at = 0; gives_up = false; computer = true;
    cable = true; run(5000, 0, 0, 0, 0);
    printf("wanted %d ", wanted);
}

int main(int argc, char **argv)
{
    char const *w = argc > 1 ? argv[1] : "";
    cable = computer = true;
    if(!strcmp(w, "lying")) { cg_remote_start(); run(3600000, 0, 0, 10000, 0); }       /* next to a computer */
    else if(!strcmp(w, "work")) { cg_remote_start(); run(3600000, 4000, 30000, 10000, 0); } /* plugged in and used */
    else if(!strcmp(w, "pauses"))       /* a burst of keys and its save, then a pause of 5 minutes, 12 times */
        for(int i = 0; i < 12; i++) { if(!i) cg_remote_start(); run(20000, 2000, 7000, 10000, 0); run(280000, 0, 0, 10000, 0); }
    else if(!strcmp(w, "enum"))         /* a save at every moment of an enumeration */
        for(int i = 0; i < 400; i += 8) { cg_remote_start(); now += 200; cg_remote_idle(); now += (uint32_t)i; os_battery(); os_file(); cg_remote_stop(); }
    else if(!strcmp(w, "nocable")) { cable = false; cg_remote_start(); run(3600000, 0, 60000, 10000, 0); }
    else if(!strcmp(w, "charger")) { computer = false; cg_remote_start(); run(3600000, 0, 0, 10000, 0); }
    else if(!strcmp(w, "used")) { cg_remote_start(); run(600000, 1000, 10000, 10000, 5000); }
    else if(!strcmp(w, "replug")) {
        cg_remote_start(); run(60000, 2000, 5000, 10000, 0);
        cable = false; run(5000, 0, 0, 0, 0);
        int o = opens; cable = true; run(2500, 0, 0, 0, 0);
        printf("again %d ", opens - o);
    }
    else if(!strcmp(w, "cut")) {        /* the host stops reading in the middle of a screenshot */
        cg_remote_start(); run(1000, 0, 0, 0, 0);
        reading = false; message("shot", ""); uint32_t t = now; run(16, 0, 0, 0, 0);
        printf("took %u ", (unsigned)(now - t));
        run(5000, 0, 1000, 0, 0);
    }
    /* V200CABLE */
    else if(!strcmp(w, "asked")) {      /* Remote off, the default: an hour of keys, saves and readings with the cable in */
        wanted = false; cg_remote_start(); run(3600000, 4000, 30000, 10000, 0);
    }
    else if(!strcmp(w, "slow")) { slow = 9000; cg_remote_start(); run(600000, 0, 60000, 10000, 0); }   /* a computer that takes 9 s */
    else if(!strcmp(w, "resets")) { slow = 700; reset_at = 800; reset_for = 5000; cg_remote_start(); run(600000, 0, 0, 10000, 0); }
    else if(!strcmp(w, "giveup")) { gives_up = true; cg_remote_start(); run(3600000, 0, 0, 10000, 0); }
    else if(!strcmp(w, "session")) {    /* the link in use, then USB Flash, then left alone */
        cg_remote_start(); run(10000, 0, 0, 0, 2000);
        int o = opens;
        cg_cable_casio(true); casio = true; look(); casio = false; cg_os_run(60000); cg_cable_casio(false);
        run(10000, 0, 0, 0, 0);
        printf("soon %d ", opens - o);
        run(120000, 0, 0, 0, 0);
    }
    else if(!strcmp(w, "random")) random_order(argc > 2 ? (uint32_t)atoi(argv[2]) : 1, 12);
    /* V200CASIOLINK */
    else if(!strcmp(w, "mixed")) random_order(argc > 2 ? (uint32_t)atoi(argv[2]) : 1, 16);
    else if(!strcmp(w, "screen") || !strcmp(w, "ours")) {     /* ten minutes of keys and saves with the picture on a computer; then the cable goes out; in again: not by itself */
        bool ours = w[0] == 'o';
        wanted = argc > 2; cg_remote_start(); run(5000, 0, 0, 0, 0);
        printf("started %d ", cg_screen_start(ours));
        run(600000, 1000, 10000, 10000, 0);
        printf("shown %d checks %d ", cg_cable_state() == CG_CABLE_SHOWN, scr_checks);
        if(ours) printf("ours %d ", fst_pics);
        cable = false; uint32_t t = now;
        while(cg_screen_on() && now - t < 9000) run(16, 0, 0, 0, 0);
        printf("ended %u without %d ", (unsigned)(now - t), cg_screen_start(ours));
        cable = true; run(30000, 0, 0, 0, 0);
    }
    else if(!strcmp(w, "screenlazy")) { /* ten minutes in which nothing changes; then the program is closed for a minute, and opened */
        wanted = false; cg_remote_start(); cg_screen_start(false); run(600000, 0, 0, 10000, 0);
        printf("first %d busy %d ", scr_pics, cg_remote_busy());
        reading = false; run(60000, 1000, 0, 10000, 0);
        printf("then %d state %d busy2 %d ", scr_pics, cg_cable_state() == CG_CABLE_SCREEN, cg_remote_busy());
        reading = true; run(5000, 0, 0, 0, 0);
    }
    else if(!strcmp(w, "screenflash")) {    /* USB Flash while it is on */
        wanted = false; cg_remote_start(); cg_screen_start(false); run(5000, 0, 0, 0, 0);
        cg_cable_casio(true); casio = true; look(); casio = false;
        printf("refused %d ", !cg_screen_start(false) && !cg_screen_start(true));
        cg_os_run(60000); cg_cable_casio(false); run(60000, 1000, 5000, 10000, 0);
    }
    else if(!strcmp(w, "notes")) {      /* what cg100-remote log prints */
        static char t[CG_CABLE_NOTES * 72];
        cg_remote_start(); run(5000, 0, 0, 0, 1000);
        for(int i = 0; i < 100; i++) { os_file(); run(500, 0, 0, 0, 100); }
        cg_cable_casio(true); cg_cable_note("Casio: USB Flash"); cg_os_run(5000); cg_cable_note("USB Flash ended"); cg_cable_casio(false);
        int n = cg_cable_text(t, sizeof t), m = cg_cable_text(t + 3000, 100);
        printf("%d %d\n%s", n == (int)strlen(t), m < 100, t);
        return 0;
    }
    else if(!strcmp(w, "pipe")) {
        static char line[9000], app[16], type[16], hex[8200];
        pipe_mode = true;
        if(argc > 2) snprintf(dir, sizeof dir, "%s", argv[2]);
        for(int i = 0; i < DWIDTH * DHEIGHT; i++) gint_vram[i] = (uint16_t)i;
        cg_remote_start(); run(1000, 0, 0, 0, 0);
        while(fgets(line, sizeof line, stdin)) {
            hex[0] = 0;
            if(sscanf(line, "%15s %15s %8199s", app, type, hex) < 2) continue;
            char t[4096]; int n = 0;
            for(char *h = hex; h[0] && h[1]; h += 2) { unsigned v; sscanf(h, "%2x", &v); t[n++] = (char)v; }
            t[n] = 0;
            message(type, t);
            int o = opens;
            run(1000, 0, 0, 0, 0);
            printf("%s\n", opens != o ? "reopened" : "same");
            fflush(stdout);
        }
        return bad || hang;
    }
    else return 2;
    say_all();
    return 0;
}
