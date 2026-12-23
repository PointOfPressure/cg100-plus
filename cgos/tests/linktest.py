#!/usr/bin/env python3
"""LINKLIVE: Link follows the USB cable by itself.   tests/linktest.py [-v]   LINK_ROOT=<tree>: another version

The simulator has its own key waits and USB, so it can't show whether the cable is really looked at.
Here the calculator's own code runs on this computer with a clock, a cable and a computer made up:
lib/keys.c (key_wait_timeout, tickless), lib/remote.c's link (the VBUS port is a variable),
src/keywait.c's os_key_wait, os_key_wait_timeout and idle steps, src/usblink.c. No key is pressed
unless a case says so. Not here: the real port, and gint's USB driver (usb_is_open is made up:
a computer answers 400 ms after the link opens, and gint does not notice a pulled cable itself).
Prints 'passed N of M'."""
import os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.environ.get('LINK_ROOT', os.path.join(HERE, '../..')))
VERB = '-v' in sys.argv
def src(p): return open(os.path.join(ROOT, p), encoding='utf-8', errors='surrogateescape').read()
def cut(s, a, b):
    i = s.index(a)
    return s[i:s.index(b, i)]

remote = src('lib/remote.c')
# (the bytes themselves, between link_open and the cable's part, are v110linktest.py's)
usb1 = '//--- USB1: the cable'
stop = remote.index('}\n', remote.index('void cg_remote_stop(void)')) + 2
rem = remote[remote.index('static bool g_open;'):stop] + cut(remote, usb1, '/* The OS\'s USBConnectPopup')
i = rem.index('static bool link_open(void)\n{'); j = rem.index('\n}\n', i) + 3
rem = rem[:i] + 'static bool link_open(void) { if(!g_open) { t_opens++; g_open = true; g_since = cg_ms(); t_host_at = cg_ms() + 400; } return true; }\n' + rem[j:]
kw = src('cgos/src/keywait.c')
idle = cut(kw, 'int os_idle_next(void)', '/* One thing at a time') + cut(kw, 'void os_idle_step(void)', '/* the app to open at start')
waits = cut(kw, 'static bool held;', '/* KEYS1: the capture box')
link = re.sub(r'#include "[^"]*"\n', '', src('cgos/src/usblink.c'))
C = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <stdint.h>
#include "cg.h"
#include "idle.h"
#include "linkplan.h"
uint16_t keys_host_sc[6];
static uint32_t t_now, t_spin, t_scans, t_host_at;
static uint8_t t_port;
static int t_opens, t_offs, t_dims, t_undims, t_draws, t_saves, t_boxes, t_modes, t_msgs, t_locked, t_popup;
static bool t_host;             /* the cable goes to a computer (else a charger) */
static char const *script;      /* "ms:what,": 0 no cable, c charger, h computer; K<code> a key for 60 ms; E end */
static int t_key = -1; static uint32_t t_key_to;
uint32_t cg_ms(void) { return t_now; }
void cg_sleep_ms(int ms) { t_now += ms; }
bool usb_is_open(void);
static int usb_open_now(void);
static cg_kw_t t_kw;
static void events(void)
{
    static char const *p; static char const *of;
    if(of != script) { of = script; p = script; }
    while(*p) {
        char *e; uint32_t at = strtoul(p, &e, 10);
        if(at > t_now) break;
        char w = e[1]; p = e + 2;
        if(w == '0') t_port = 0;
        if(w == 'c' || w == 'h') { t_port = 2; t_host = w == 'h'; if(t_host) t_host_at = t_now + 400; }
        if(w == 'K') { t_key = strtol(p, &e, 10); p = e; t_key_to = t_now + 60; printf("%u key %d\n", t_now, t_key); }
        if(w == 'E') { printf("END at=%u open=%d scans=%u opens=%d draws=%d dims=%d undims=%d offs=%d saves=%d\n", t_now, usb_open_now(), t_scans, t_opens, t_draws, t_dims, t_undims, t_offs, t_saves); exit(0); }
        if(*p == ',') p++;
    }
}
void cg_remote_poll(void)       /* a scan of the keys: 0.05 ms, so a wait that spins shows in the count */
{
    t_scans++;
    if(++t_spin >= 20) { t_spin = 0; t_now++; }
    events();
    memset(keys_host_sc, 0, sizeof keys_host_sc);
    if(t_key >= 0 && t_now < t_key_to) {
        int row = t_key >> 4, col = 7 - (t_key & 15);
        keys_host_sc[row / 2] |= (uint16_t)(1 << col) << ((row & 1) ? 8 : 0);
    }
}
void cg_remote_idle(void);
/* lib/sys.c's cg_idle_for */
void cg_idle_for(int ms)
{
    cg_remote_idle();
    bool armed;
    ms = cg_idle_plan(&t_kw, ms, t_key >= 0 && t_now < t_key_to, true, usb_is_open(), false, 16, 100, &armed);
    if(ms > 0) t_now += ms;
}
void cg_idle(void) { cg_idle_for(16); }
#define usb_close() ((void)0)
bool cg_files_sandbox;
void cg_mark(int id) { (void)id; }
void usb_pipe_init_transfers(void) {}
int cg_usb_cable(void) { return t_port ? 1 : 0; }
bool cg_remote_connected(void);
#define file_read(a, b, c) 0
''' + rem + r'''
bool usb_is_open(void) { static bool seen; if(!g_open) seen = false; else if(t_port && t_host && (int)(t_now - t_host_at) >= 0) seen = true; return seen; }
bool cg_remote_connected(void) { return g_open && usb_is_open(); }
bool cg_remote_kept(void) { return g_open || g_back; }
static int usb_open_now(void) { return g_open; }
/* what keywait.c and usblink.c use of the rest */
#define M2_HOST_NO
#define os_extras true
enum { LOGO_LINK = 41, LOGO_USB = 44 };
#define DHEIGHT 224
#define IDLE_MS 5000
extern bool key_del_repeats;
static bool since, dimmed; static uint32_t last, key_at, dim_at; static int boot_key = -1;
static int os_dim_ms(void) { return 30000; }
static int os_off_ms(void) { return 600000; }
static int batt_next(void) { return -1; }
static int batlog_next(void) { return -1; }
static void batt_step(void) {} static void batlog_step(void) {}
static void pause_save(void) { t_saves++; cg_remote_hold(); cg_remote_release();     /* (a file: lib/files.c) */ printf("%u save\n", t_now); }
/* V200SNAP's: the save in pieces is one here, no power-off picture, no times kept */
static uint8_t by_now; static bool off_ran;
static bool watch_take(void) { return false; } static void watch_from(uint8_t const r[12]) { (void)r; }
static uint32_t on_at, step_t0, step_end; static uint8_t save_at, step_by, on_wait; static bool on_note, shift_on; static int idle_ms = IDLE_MS;
static struct { uint16_t v[8]; } on_log;
enum { TR_BATT = 1, TR_SAVE, TR_APP, TR_WAIT };
static int tlog_ms(int32_t m) { return m; }
static void on_log_end(void) {} static void on_note_now(void) {}
static bool off_prep_due(void) { return false; } static void off_prep_step(void) {}
static int calm_left(void) { int l = 1000 - (int)(cg_ms() - last); return l > 0 ? l : 0; }
static int save_gap(void) { return 0; }
static void save_start(bool o) { (void)o; save_at = 1; }
static bool save_piece(void) { pause_save(); save_at = 0; return false; }
static void power_off(bool a) { (void)a; t_offs++; printf("%u OFF\n", t_now); key_at = t_now; dimmed = false; }
static void os_hw_dim(bool d) { if(d) t_dims++; else t_undims++; printf("%u %s\n", t_now, d ? "DIM" : "UNDIM"); }
enum { K_SWALLOWED = -3 };
static int handed = -1; static int os_key_handed(void) { int k = handed; handed = -1; return k; }
static int os_home_forced(void) { return -1; }
static bool m2_blink_live(void) { return false; } static void m2_blink_key(void) {} static void m2_blink_set(bool b) { (void)b; }
static struct { bool off; } m2_blink;
static void os_wait_begin(void) {}
static int os_key_filter(int k) { if(k >= 0) { since = true; last = key_at = cg_ms(); if(dimmed) { dimmed = false; os_hw_dim(false); } } return k; }
int usb_idle_next(void);
''' + idle + waits + r'''
#define key_wait os_key_wait
#define key_wait_timeout os_key_wait_timeout
#define key_wait_release os_keys_released
bopti_image_t img_sys_status;
typedef int osfont_t; enum { OSF_MATH, OSF_MENU, OSF_SMALL };
#define FR_X 6
#define FR_Y 4
#define FR_W 384
#define OS_WHITE 0xffff
#define OS_BLACK 0
#define at_right(x) (x)
#define list_end(x) 383
static bool lock_link; static bool lock_showing(void) { return t_locked; }
static void os_clear(void) {} static void os_status(bopti_image_t const *i) { (void)i; }
static int t_shown = -1;
static int os_text(int x, int y, osfont_t f, uint16_t c, char const *s) { (void)x; (void)y; (void)f; (void)c; if(!strncmp(s, "USB: ", 5)) t_shown = s[5] == 'N' ? 0 : s[7] == 'b' ? 1 : 2; return 0; }
static void logo_draw(int k, int x, int y, bool l) { (void)k; (void)x; (void)y; (void)l; }
#undef drect
#define drect(...) ((void)0)
#define theme_sel_rect(...) ((void)0)
void dupdate(void) { t_draws++; printf("%u draw %d\n", t_now, t_shown); }
void home_addins_load(void) {}
bool cg_usb_popup(void) { t_boxes++; printf("%u box\n", t_now); return true; }
bool cg_usb_mode(int m) { t_modes++; printf("%u mode %d\n", t_now, m); return true; }
static void popup_message(char const *a, char const *b, void (*d)(void)) { (void)b; d(); printf("%u message %s\n", t_now, a); os_key_wait(); printf("%u closed\n", t_now); }
static int popup_ask(char const *a, char const *const *l, int n, void (*d)(void)) { (void)l; (void)n; d(); printf("%u ask %s\n", t_now, a); int k = os_key_wait(); return k == K_EXE || k == K_1 ? 0 : 1; }
''' + link + r'''
#undef key_wait
int main(int argc, char **argv)
{
    script = argv[2];
    t_kw.kw = atoi(argv[3]);    /* the key wake: 1 works, 0 not seen yet, -1 off */
    t_now = 1000; events();
    usb_start();
    lock_link = !strchr(argv[1], 'n');
    if(lock_link) cg_remote_start();    /* n: main.c's lock_link off: no USB at all */
    if(strchr(argv[1], 'h')) while(1) { int k = os_key_wait(); printf("%u got %d\n", t_now, k); }   /* another screen */
    if(strchr(argv[1], 'r')) os_key_wait();     /* another screen, until a key */
    link_run();
    printf("%u left\n", t_now);
    while(1) os_key_wait();
}
'''
tmp = tempfile.mkdtemp()
open(tmp + '/t.c', 'w', encoding='utf-8', errors='surrogateescape').write(C)
r = subprocess.run(['cc', '-w', '-O1', '-DKEYS_HOST', '-DKEYS_TICKLESS', '-I' + ROOT + '/lib', '-I' + HERE + '/../sim', '-o', tmp + '/t',
                    tmp + '/t.c', ROOT + '/lib/keys.c'], capture_output=True, text=True)
if r.returncode: print(r.stderr[:3000]); print('passed 0 of 1'); sys.exit(1)

passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or VERB: print('%-4s %s   %s' % ('ok' if ok else 'FAIL', name, info))
def run(script, how='l', kw=1):
    p = subprocess.run([tmp + '/t', how, script, str(kw)], capture_output=True, text=True, timeout=60)
    ev = []; end = {}
    for l in p.stdout.splitlines():
        if l.startswith('END'): end = {a: int(b) for a, b in (x.split('=') for x in l.split()[1:])}
        else:
            t, w = l.split(' ', 1); ev.append((int(t), w))
    return ev, end
draws = lambda ev: [(t, int(w[5:])) for t, w in ev if w.startswith('draw')]
KEY = {}
for m in re.finditer(r'#define (K_\w+)\s+(0x[0-9a-fA-F]+|\d+)', src('lib/cg.h')): KEY[m[1]] = int(m[2], 0)
for m in re.finditer(r'\b(K_\w+)\s*=\s*(0x[0-9a-fA-F]+|\d+)', src('lib/cg.h')): KEY[m[1]] = int(m[2], 0)
k = lambda n: 'K%d' % KEY[n]

for kw in (1, 0, -1):
    n = ' (key wake %d)' % kw
    ev, end = run('5000:c,9000:h,15000:0,20000:h,26000:0,30000:E', kw=kw)
    d = draws(ev); info = str(d)
    want = [(0, 1000), (1, 5000), (2, 9000), (0, 15000), (1, 20000), (2, 20000), (0, 26000)]
    check('each state shown by itself, once' + n, [s for _, s in d] == [s for s, _ in want], info)
    check('... within 0.35 s of the change (a computer: 1 s)' + n, len(d) == len(want) and all(0 <= t - w <= (1000 if s == 2 else 350) for (t, s), (_, w) in zip(d, want)), info)
    check('... the wait sleeps (does not spin)' + n, end['scans'] < 12000, end)
ev, end = run('700000:E')
check('nothing changes: drawn once in 11 minutes', end['draws'] <= 2 and draws(ev)[0][1] == 0, end)
check('dimmed at 30 s, off at 10 min, from the last key', [w for t, w in ev if w in ('DIM', 'OFF')][:2] == ['DIM', 'OFF'] and abs([t for t, w in ev if w == 'DIM'][0] - 30000) < 600 and abs([t for t, w in ev if w == 'OFF'][0] - 600000) < 600, ev[:6])
ev, end = run('5000:h,12000:0,18000:h,700000:E')
check('cable changes are not keys: the same dim and off times', abs([t for t, w in ev if w == 'DIM'][0] - 30000) < 600 and abs([t for t, w in ev if w == 'OFF'][0] - 600000) < 600 and end['undims'] == 0, ev[:12])
ev, end = run('3000:%s,700000:E' % k('K_DOWN'))
check('the save 5 s after a key, once; the dim 30 s after it', end['saves'] == 1 and abs([t for t, w in ev if w == 'save'][0] - 8000) < 600 and abs([t for t, w in ev if w == 'DIM'][0] - 33000) < 600, ev[:6])
ev, end = run('5000:c,90000:0,95000:E')
check('a charger pulled out after 85 s (the link let go at 30 s)', [x for _, x in draws(ev)] == [0, 1, 0] and draws(ev)[-1][0] < 90400, draws(ev))
check('... and the USB is not opened over and over for it (30 s, then again after 20)', end['opens'] <= 2, end)
ev, end = run('5000:c,90000:0,95000:h,99000:E')
check('... then a computer', draws(ev)[-1][1] == 2 and draws(ev)[-1][0] < 96000, draws(ev))
ev, end = run('0:h,60000:0,62000:E')
check('opened with a cable in, pulled out', draws(ev)[-1] [1] == 0 and draws(ev)[-1][0] < 60400, draws(ev))
ev, end = run('3000:%s,6000:h,9000:%s,25000:E' % (k('K_1'), k('K_BACK')))
check('a cable put in under "No USB cable": right as it closes', any(w.startswith('message No USB') for _, w in ev) and [t for t, x in draws(ev) if x][0] < 9300, ev)
check('... Connected once the save there is over and the keys are quiet for 10 s', draws(ev)[-1][1] == 2 and draws(ev)[-1][0] < 20500, ev)
ev, end = run('0:h,3000:%s,5000:0,8000:%s,12000:E' % (k('K_2'), k('K_BACK')))
check('pulled out under "Start OS Update mode?": right as it closes', any('ask' in w for _, w in ev) and draws(ev)[-1][1] == 0 and draws(ev)[-1][0] < 8300, ev)
for key, want in (('K_1', 'mode 1'), ('K_3', 'box')):
    ev, _ = run('0:h,3000:%s,5000:E' % k(key)); check('key %s with a cable: %s' % (key[2:], want), any(w == want for _, w in ev), ev)
ev, end = run('5000:h,9000:%s,12000:E' % k('K_1'), 'ln')
check('USB kept off (started with 7+3+AC): never opened, no way in', end['opens'] == 0 and all(s == 0 for _, s in draws(ev)) and any('No USB' in w for _, w in ev), ev)
ev, end = run('5000:h,30000:E', 'l')
check('no OS box over Link', not any(w == 'box' for _, w in ev), ev)
# --- the other screens (22 Dec: "Fix it, but no pop-up"): nothing opens, and the wait sleeps
def other(script, how='h', kw=1): return run(script, how, kw)
none = {kw: other('60000:E', kw=kw)[1]['scans'] for kw in (1, 0, -1)}       # no cable at all: how often it wakes in a minute
for kw in (1, 0, -1):
    for name, script in (('in at 8 s', '8000:h'), ('a charger', '8000:c'), ('in, out, in', '8000:h,15000:0,22000:h')):
        ev, end = other(script + ',60000:E', kw=kw)
        check('another screen, %s: no box, no USB (key wake %d)' % (name, kw), end['opens'] == 0 and not any(w == 'box' for _, w in ev), (end, ev[:6]))
        check('... it sleeps as with no cable', end['scans'] <= none[kw] + 10, (end['scans'], none[kw]))
ev, end = other('700000:E')
check('another screen: dimmed at 30 s, off at 10 min', [w for t, w in ev if w in ('DIM', 'OFF')][:2] == ['DIM', 'OFF'] and abs(ev[0][0] - 30000) < 600, ev[:4])
ev, end = other('0:h,25000:E')
check('started with the cable in: the link opened then stays, no box', end['opens'] == 1 and end['open'] == 1 and not any(w == 'box' for _, w in ev), (end, ev))
check('... the wait there does not spin', end['scans'] < 3000, end)
ev, end = other('0:h,3000:%s,60000:E' % k('K_DOWN'))
check('... closed for a file save, open again after it', end['saves'] == 1 and end['opens'] == 2 and end['open'] == 1, end)
ev, end = other('0:h,10000:0,20000:h,60000:E')
check('... pulled out: closed, and not opened again by a cable on another screen', end['opens'] == 1 and end['open'] == 0, end)
ev, end = other('0:h,3000:%s,9000:0,20000:h,60000:E' % k('K_DOWN'))
check('... pulled out while it was closed for the save: the same', end['opens'] == 1 and end['open'] == 0, end)
ev, end = other('0:c,60000:E')
check('started on a charger: let go after 30 s, for good', end['opens'] == 1 and end['open'] == 0, end)
ev, end = run('3000:%s,10000:h,40000:E' % k('K_BACK'), 'l')
check('Link left, then a cable: nothing opens', end['opens'] == 0 and not any(w == 'box' for _, w in ev), (end, ev))
ev, end = run('5000:h,8000:%s,45000:E' % k('K_BACK'), 'l')
check('Link left with a computer connected: the link stays (closed for a save, then open again)', end['saves'] == 1 and end['opens'] == 2 and end['open'] == 1, (end, ev))
ev, end = run('5000:h,10000:%s,14000:0,18000:h,22000:E' % k('K_DOWN'), 'r')
check('Link opened after another screen, the cable already in: Connected, live as before', [x for _, x in draws(ev)] == [1, 2, 0, 1, 2], ev)
print('linktest: passed %d of %d' % (passed, total))
