/* V110FIXES: lib/remote.c and lib/remotefs.c on a computer that enumerates (v110linktest.py).
   The clock is simulated: a tick of 16 ms is one cg_idle(). The host configures the device ENUM ms after the
   module goes on with a cable in; the OS (a file save, the battery reading) runs through a world
   switch, and one with the module on is what froze the calculator: counted as BAD. usb_close() with a transfer
   that never ended waits for ever in gint: HANG.
     linkhost SCENARIO        prints "opens N host N bad N hang N ..."
     linkhost pipe DIR        messages on stdin ("app type hex"), answers on stdout: cg100-remote's end */
#include "../../../lib/cg.h"
#include "../../../lib/usbflash.h"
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

static uint32_t now = 1000, on_at, conf_at;
static bool cable, computer, module_on, pending, reading = true, pipe_mode;
static int opens, hosts, bad, hang, sent, max_gap_open;
static bool counted;
fake_usb_t SH7305_USB;
usb_interface_t const usb_ff_bulk;
/* (Select Connection Mode: no case opens it) */
char const *cg_os_version(void) { return ""; }
void cg_os_keys_drop(void) {}
uint16_t gint_vram[DWIDTH * DHEIGHT];
uint32_t key_last_at;
bool cg_files_sandbox;

uint32_t cg_ms(void) { return now; }
void sleep_us(uint64_t us) { now += (uint32_t)(us / 1000); }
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

static bool configured(void) { return module_on && cable && computer && now - on_at >= ENUM; }
int usb_open(usb_interface_t const **i, int cb)
{
    (void)i; (void)cb;
    module_on = true; on_at = now; opens++; counted = false; pending = false;
    SH7305_USB.INTSTS0.VBSTS = cable;
    return 0;
}
void usb_pipe_init_transfers(void) { pending = false; }
void usb_close(void)
{
    if(pending) { hang++; pending = false; }
    module_on = false;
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
static void world_switch(void) { if(module_on) bad++; now += 40; }
#ifndef OLD
static void os_file(void) { cg_remote_hold(); world_switch(); cg_remote_release(); }
static void os_battery(void) { if(!cg_remote_open()) world_switch(); }
#else       /* as it was to 1.0.4 (built against that remote.c by hand: REPORT-v110fixes.md has the counts) */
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
        cg_remote_idle();
        cg_remote_poll();
        if(key && now - k >= key) { k = now; key_last_at = now; }
        if(save && now - s >= save) { s = now; os_file(); }
        if(batt && now - b >= batt) { b = now; os_battery(); }
        if(msg && now - m >= msg && configured()) { m = now; message("ver", ""); }
        if(configured()) closed = now;
        else if(closed && (int)(now - closed) > max_gap_open) max_gap_open = (int)(now - closed);
    }
}
static void say_all(void)
{
    printf("opens %d host %d bad %d hang %d sent %d gap %d up %d\n", opens, hosts, bad, hang, sent, max_gap_open, configured());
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
        for(int i = 0; i < 400; i += 8) { cg_remote_start(); now += (uint32_t)i; os_battery(); os_file(); cg_remote_stop(); }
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
