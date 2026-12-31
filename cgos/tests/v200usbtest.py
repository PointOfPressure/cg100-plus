#!/usr/bin/env python3
r"""V200CABLE, V200KINFIX: the USB cable through Casio's own OS, 02.20 and 02.00, in cgemu.

USB Flash and OS Update are Casio's own functions, called by address (lib/usbflash.c). Here the real OS runs, the Casio
Unlocked loader starts this CGOS.g3a, and the driver (tests/v200usb_emu, built with a copy of the emulator that has a
cable: the port bit both read, and VBUS) takes the panel at every change of it and says when the USB module's pull-up goes on
and off: that is when a computer sees a device. Casio's HOME doing the same is what it is compared with.
  - the look: from the answer to the last page of Casio's every picture on the panel is one that Casio's HOME shows too, all 396 x 224
    of it, the status bar's title aside: nothing of ours round it or under it, no theme's colour. Then our screen as it was. From HOME, Link, My files
    and System, both builds, both OSes, a light and a dark theme, Full Screen on and off
  - the bus: a computer sees nothing before the choice, one device in a session, nothing after it: not at 60 s of HOME with
    its battery readings, not at saves, an app opened, SHIFT AC and ON, a restart. (Before V200CABLE: 55 changes in 60 s)
  - our own link (Remote): one device, back at least 100 ms after it went; none beside a session of Casio's
  - any order of cable and keys: no fault, no device outside a session, and HOME at the end
  - an add-in that runs from its file's own flash pages (hwbig's HwBigF). During a session the file is left alone (a new file beside it
    is fine), replaced by the same one, deleted, or one bit of it changed: it goes on only in the first case, and is never
    run again in the others: the OS's own restart, Casio's HOME, no first-use setup
  - CG100+ with giac's file, which it runs in place (V200GIAC): the same five while giac is open, between two sums: the next
    one is giac's again, or CG100+'s own where the file is gone or damaged
The emulator has no computer at the other end: enumeration is v110linktest's model, the rest is for a real calculator.
PRIVATE: both flashes hold Casio's bytes and stay out of the repo (02.20: tests/v101emu.py; 02.00: CG_V200_FLASH).
    python3 tests/v200usbtest.py [-v]"""
import glob, os, random, re, shutil, struct, subprocess, sys, time
import numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
for d in (os.environ.get('CG_REAL_EMU'), os.path.expanduser('~/dev/casio-cg100-v200real/emu_go')):      # (its USB host: as v200realtest)
    if d and os.path.exists(d + '/usb.go'):
        os.environ['CG_EMU_GO'] = d
        break
sys.path.insert(0, HERE)
import usbemu
import v101emu as E, partfiles
from onbcfg import seen_cfg
from PIL import Image
E.WORK = W = os.environ.get('CG_V200USB_WORK', os.path.join(HERE, 'out', 'v200usb'))
F200 = os.environ.get('CG_V200_FLASH', os.path.expanduser('~/dev/cg100/v200kinfix/flash-200.bin'))
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('ok   ' + name if ok else 'FAIL %s %s' % (name, why))


N = 163
BIG = '../../hwbig/HwBigF.g3a'
miss = E.missing() + [p for p in (E.EMU_GO + '/usb.go', E.NORMAL, E.GIAC, BIG, F200) if not os.path.exists(p)]
if miss:
    print('not run: missing', *miss)
    print('v200usbtest: passed 0 of %d' % N)
    sys.exit(1)


EMU = None
def drv(flash, *steps): return usbemu.drv(EMU, W, flash, *steps)
def P(name):
    return os.path.join(W, 'shots', name + '.png')


def pic(name):
    f = name if name.startswith('/') else P(name)
    return np.asarray(Image.open(f).convert('RGB')).astype(int) if os.path.exists(f) else np.zeros((224, 396, 3), int)


def same(a, b, top=0): return os.path.exists(P(a)) and os.path.exists(P(b)) and (pic(a)[top:] == pic(b)[top:]).all()
def seq(name): return sorted(glob.glob(P(name + '-*')))
def drawn(name): return len(np.unique(pic(name).reshape(-1, 3), axis=0)) > 2


def hits(out, a):
    m = re.search(r'hits %08x (\d+)' % a, out)
    return int(m.group(1)) if m else -1


def bus(out):
    """[(what happened, ms), ...]: 'on', 'off' and the marks, in order"""
    return [(a and {'attached': 'on', 'detached': 'off'}[a] or m, int(t or 0)) for a, t, m in re.findall(r'^(?:usb (\w+) at (\d+)|mark (\S+))$', out, re.M)]


E.build()
os.makedirs(os.path.join(W, 'shots'), exist_ok=True)
for f in os.listdir(os.path.join(W, 'shots')):
    os.remove(os.path.join(W, 'shots', f))
EMU = usbemu.build(W)
LINK = 'CATALOG RPAR COS 8 LPAR wait=500 EXE wait=900 '                 # HOME's search: LINK
RESTART, FLASH_BOX = 0x80020766, 0x800E9310
UPDATE = {'220': 0x800E9674, '200': 0x800E7CA0}
DARK = 1                                                                # theme.h: Light 0, Dark 1


def big():
    def make(st):
        drv(E.FLASH, 'load=' + E.base(), 'wait=1000', 'put=%s:HwBigF.g3a' % os.path.abspath(BIG), 'launch=HwBigF.g3a wait=2500', 'save=' + st)
    return E.cached('hwbigf', E.sha(E.base(), BIG, EMU), make)


def inst200():
    def make(st):
        drv(F200, 'boot wait=2000', 'put=%s:mpm.bin' % E.MPM, 'put=%s:CGOS.g3a' % E.NORMAL, 'launch=CGOS.g3a wait=2500',
            *E.TOUR_START_OFF, 'save=' + st)
    return E.cached('os200', E.sha(F200, E.MPM, E.NORMAL, EMU, ' '.join(E.TOUR_START_OFF)), make)


def look(g3a, name, full, theme):
    c = usbemu.cfg(W, full, theme)
    more = partfiles.of(g3a)                    # (the parts, and giac's file: My files is in Casio's apps' one)
    def make(st):
        drv(E.FLASH, 'load=%s wait=1000 put=%s:CGOS.g3a put=%s:CG100P.CFG' % (E.base(), g3a, c), *('put=%s:%s' % f for f in more), 'launch=CGOS.g3a wait=2500 save=' + st)
    return E.cached(name, E.sha(E.base(), g3a, c, EMU, *(p for p, _ in more)), make)


CASIO = E.base()                                                        # (made once: the others share it)
ex = ThreadPoolExecutor(int(os.environ.get('CG_USB_JOBS', '8')))
# (V210FINDIT: with the settings of somebody who has searched: a new CG100+ says in the status bar which key searches)
fs = [ex.submit(look, E.NORMAL, 'usb-n', 0, 0), ex.submit(look, E.GIAC, 'usb-g', 0, 0), ex.submit(inst200), ex.submit(big)]
seen_cfg()
for g3a, n in ((E.NORMAL, 'n'), (E.GIAC, 'g')):
    fs += [ex.submit(look, g3a, 'usb-%s-%d%d' % (n, full, th), full, th) for full, th in ((1, 0), (0, DARK), (1, DARK))]
SN, SG, S200, SB, SNF, SND, SNFD, SGF, SGD, SGFD = [f.result() for f in fs]


def press(k): return 'down=%s seq=10:12 up=%s seq=10:' % (k, k)
def flash(n, k='EXE'):
    """USB Flash from the key that starts it to the cable pulled out, its last page left with EXE, and our screen again"""
    return ('panel=%s mark=choice seqname=%s %s450 wait=700 panel=%s cable=0 mark=out seq=20:350 panel=%s mark=done EXE wait=1500 panel=%s mark=end '
            % (P(n + '-0'), P(n + '-s')[:-4], press(k), P(n + '-tips'), P(n + '-complete'), P(n + '-9')))
def update(n, k='EXE', out=False):
    return ('panel=%s mark=choice seqname=%s %s250 panel=%s ' % (P(n + '-0'), P(n + '-s')[:-4], press(k), P(n + '-recv'))
            + 'down=AC wait=700 up=AC wait=6500 panel=%s mark=done EXE wait=1500 panel=%s mark=end ' % (P(n + '-term'), P(n + '-9')))


BOX = 'cable=1 mark=in wait=2000 '
MYFILES = 'SQRT wait=500 DOWN DOWN OK wait=1500 %s TOOLS wait=500 3 wait=900 '
VERSION = 'TAN wait=1000 DOWN EXE wait=1000 '
jobs = {'casio-flash': (E.FLASH, 'load=%s wait=500 cable=1 event=756A wait=2000 ' % CASIO + flash('casio-flash')),
        'casio-upd': (E.FLASH, 'load=%s wait=500 cable=1 event=756A wait=2000 ' % CASIO + update('casio-upd', '2')),
        'casio-home': (E.FLASH, 'load=%s wait=500 os=%s' % (CASIO, P('casio')))}
WHERE = {'home': (lambda n: BOX + flash(n)), 'home-upd': (lambda n: BOX + update(n, '2')),
         'link': (lambda n: LINK + 'cable=1 wait=1000 ' + flash(n)), 'link-upd': (lambda n: LINK + 'DOWN wait=300 ' + update(n)),
         'files': (lambda n: MYFILES % ('panel=%s cable=1 wait=700' % P(n + '-list')) + flash(n)),        # (the cable in before Add files: EXE starts it)
         'version': (lambda n: VERSION + 'panel=%s TOOLS wait=600 ' % P(n + '-list') + update(n))}
LOOKS = []
for who, fl, st, ws in (('n', E.FLASH, SN, WHERE), ('g', E.FLASH, SG, ('home', 'home-upd', 'link', 'version')), ('n-full', E.FLASH, SNF, ('home', 'home-upd')),
                        ('n-dark', E.FLASH, SND, ('home', 'files')), ('n-full-dark', E.FLASH, SNFD, ('home', 'link', 'version')), ('g-full', E.FLASH, SGF, ('link',)),
                        ('g-dark', E.FLASH, SGD, ('home-upd',)), ('g-full-dark', E.FLASH, SGFD, ('home', 'files'))):
    for w in ws:
        n = who + '-' + w
        LOOKS.append((n, w, who))
        jobs[n] = (fl, 'load=%s wait=500 panel=%s ' % (st, P(n + '-home')) + WHERE[w](n))
# OS 02.00 (the emulator has no panel of it: the add-in's screen and the OS's)
AT = usbemu.symbol('../build-cg/cgos', '_gint_vram')
own = lambda n: 'own=%s:%s ' % (P('200-' + n), AT)
jobs['200-flash'] = (F200, 'load=%s wait=500 ' % S200 + own('home') + 'cable=1 mark=in wait=2000 ' + own('box') + 'mark=choice EXE wait=5000 os=%s cable=0 mark=out wait=6000 os=%s mark=done EXE wait=1500 ' % (P('200-tips'), P('200-complete')) + own('home9') + 'mark=end')
jobs['200-upd'] = (F200, 'load=%s ' % S200 + LINK + 'DOWN wait=300 cable=1 wait=700 ' + own('link') + 'mark=choice EXE wait=2500 os=%s down=AC wait=700 up=AC wait=6500 os=%s mark=done EXE wait=2000 ' % (P('200-recv'), P('200-term')) + own('link9') + 'mark=end')
# the cable goes in while Link and Add files wait for it: it starts by itself
for who, st in (('n', SN), ('g-full-dark', SGFD)):
    jobs[who + '-wait-link'] = (E.FLASH, 'load=%s ' % st + LINK + 'EXE wait=2000 mark=in cable=1 wait=6000 panel=%s cable=0 wait=5000 EXE wait=1500 panel=%s' % (P(who + '-wait-link'), P(who + '-wait-link-9')))
    jobs[who + '-wait-files'] = (E.FLASH, 'load=%s ' % st + MYFILES % '' + 'mark=in cable=1 wait=6000 panel=%s cable=0 wait=5000 EXE wait=1500 panel=%s' % (P(who + '-wait-files'), P(who + '-wait-files-9')))
# the bus. quiet: the box left with BACK, then a minute of HOME; busy: a sum, its save, an app, a part, off and on; restart: out to the loader and in again
OFFON = 'SHIFT hold=AC:200 wait=6000 hold=ON:200 wait=3000 '
BUSY = '1 wait=1000 2 PLUS 3 EXE wait=500 HOME wait=1500 3 wait=1500 HOME wait=1500 0 wait=1500 HOME wait=1500 ' + OFFON + '1 wait=1000 4 EXE wait=500 HOME wait=2000 '
REMOTE = LINK + '4 wait=700 %d wait=700 BACK wait=700 BACK wait=700 '
for who, st in (('n', SN), ('g', SG)):
    jobs[who + '-quiet'] = (E.FLASH, 'load=%s wait=500 cable=1 mark=in wait=1300 panel=%s wait=1000 BACK wait=60000 panel=%s mark=end' % (st, P(who + '-quick'), P(who + '-quiet-9')))
    jobs[who + '-busy'] = (E.FLASH, 'load=%s wait=500 cable=1 mark=in wait=2000 BACK wait=500 ' % st + BUSY + 'mark=end')
    jobs[who + '-remote'] = (E.FLASH, 'load=%s wait=500 ' % st + REMOTE % 3 + 'cable=1 mark=in wait=8000 panel=%s mark=busy ' % P(who + '-remote-home') + BUSY + 'mark=link '
                             + LINK + 'wait=1000 panel=%s mark=choice 1 wait=6000 cable=0 wait=5000 EXE wait=1500 mark=end' % P(who + '-remote-link'))
    jobs[who + '-nothing'] = (E.FLASH, 'load=%s wait=500 ' % st + REMOTE % 2 + 'panel=%s cable=1 mark=in wait=20000 panel=%s mark=end' % (P(who + '-nothing-0'), P(who + '-nothing-9')))
    jobs[who + '-pulled'] = (E.FLASH, 'load=%s wait=500 panel=%s cable=1 wait=2000 panel=%s cable=0 wait=2000 panel=%s cable=1 wait=2000 panel=%s mark=end' % ((st,) + tuple(P(who + '-pulled-%d' % i) for i in range(4))))
# a computer that asks who this is (it does not get an answer from Casio's own code in the emulator, on Casio's HOME either: that is compared)
HOST = 'usb=0:1 wait=2000 '
jobs['pc-quiet'] = (E.FLASH, 'load=%s wait=500 ' % SN + HOST + 'BACK wait=30000 usblog')
jobs['pc-remote'] = (E.FLASH, 'load=%s wait=500 ' % SN + REMOTE % 3 + HOST + 'wait=12000 ' + LINK + 'wait=1000 panel=%s BACK wait=700 BACK wait=700 HOME wait=700 ' % P('pc-remote-link') + BUSY + 'usblog')
jobs['pc-flash'] = (E.FLASH, 'load=%s wait=500 ' % SN + HOST + 'EXE wait=8000 panel=%s usb=off wait=6000 panel=%s usblog EXE wait=1500 panel=%s' % (P('pc-flash'), P('pc-flash-end'), P('pc-flash-9')))
jobs['pc-casio'] = (E.FLASH, 'load=%s wait=500 usb=0:1 wait=300 event=756A wait=2000 EXE wait=8000 panel=%s usb=off wait=6000 panel=%s usblog' % (CASIO, P('pc-casio'), P('pc-casio-end')))
# any order: from Link, its lit row USB Flash or OS Update; then the cable out, all left with BACK
for seed in range(1, 6):
    R = random.Random(seed)
    s = LINK + ('DOWN ' if seed % 2 else '') + 'mark=walk '
    for _ in range(20):
        s += R.choice(['cable=0', 'cable=1', 'cable=1', 'cable=1 wait=25 cable=0 wait=30 cable=1', 'cable=0 wait=20 cable=1', 'EXE', 'EXE', 'BACK', 'hold=AC:600', 'hold=EXE:900', 'wait=1500'])
        s += ' wait=%d ' % R.choice([20, 100, 400, 1500, 3000])
    s += 'mark=over cable=0 wait=5000 hold=AC:700 wait=6500 EXE wait=1500 BACK wait=700 BACK wait=700 HOME wait=1500 panel=%s cable=1 wait=2000 panel=%s mark=end' % (P('walk%d' % seed), P('walk%d-box' % seed))
    jobs['walk%d' % seed] = (E.FLASH, 'load=%s ' % (SN if seed < 5 else SG) + s)
jobs['lit'] = (E.FLASH, 'load=%s ' % SN + LINK + 'BACK wait=700 BACK wait=700 HOME wait=1500 panel=%s cable=1 wait=2000 panel=%s' % (P('lit'), P('lit-box')))
# an add-in that runs from flash, its file changed while the session is open
g = 'load=%s ' % SB + 'panel=%s cable=1 wait=700 EXE wait=5000 cable=0 wait=3500 %s ' + 'bp=%08X' % RESTART + ' EXE wait=1500 panel=%s wait=6000 os=%s'
for n, step in (('same', ''), ('beside', 'put=%s:beside.png' % os.path.abspath('../assets/home_link.png')), ('replaced', 'put=%s:HwBigF.g3a' % os.path.abspath(BIG)),
                ('deleted', 'del=HwBigF.g3a'), ('changed', 'flip=%s:%d' % (os.path.abspath(BIG), 0x9000))):
    jobs['file-' + n] = (E.FLASH, g % (P('file-' + n + '-was'), step, P('file-' + n), P('file-' + n + '-os')))
# x^4-4x^3+2x^2+4x-1=0: exact by giac, decimals without it. AC EXE: "Delete All?", so that both pictures are of the same screen
SUM = ' '.join(k + ' wait=700' for k in 'AC EXE SHIFT CATALOG MUL 9 RPAR 2 SQUARE EXE XTT POW 4 RIGHT MINUS 4 XTT POW 3 RIGHT PLUS 2 XTT SQUARE PLUS 4 XTT MINUS 1 SHIFT LPAR 0 EXE'.split()) + ' wait=1500 own=%s:' + AT
GF = partfiles.GIAC_FILE
p = 'load=%s 1 wait=1000 ' % SG + SUM + ' HOME wait=1500 ' + LINK + 'cable=1 wait=700 EXE wait=5000 cable=0 wait=3500 %s EXE wait=1500 HOME wait=1500 1 wait=1000 ' + SUM
for n, step in (('same', ''), ('beside', 'put=%s:beside.png' % os.path.abspath('../assets/home_link.png')), ('replaced', 'put=%s:CGGIAC.CGP' % GF),
                ('deleted', 'del=CGGIAC.CGP'), ('changed', 'flip=%s:%d' % (GF, 0x107000))):
    jobs['giac-' + n] = (E.FLASH, p % (P('giac-' + n), step, P('giac-' + n + '-after')))
# CG100+ puts its own pages in Casio's place now (V210USBSCREENS: v210usbscreensemutest.py). Here it is kept from that, by a filler halfword in
# the session's code that nothing runs or reads and that isn't the known one: Casio's pages, which stay for an OS that differs in a byte. (HwBigF
# has no pages of its own; and there the OS restarts, sums itself up, and would take the byte for an update that broke off)
FILLER = {E.FLASH: '802A77EA', F200: '80243B26'}
for k, (fl, s) in jobs.items():
    if CASIO not in s and k[:5] != 'file-': jobs[k] = (fl, re.sub(r'(load=\S+)', r'\1 poke=%s:0009' % FILLER[fl], s, count=1))
took = {}


def go(k):
    t = time.time()
    o = drv(*jobs[k])
    took[k] = time.time() - t
    return o


order = sorted(jobs, key=lambda k: 'quiet' not in k and 'busy' not in k and 'remote' not in k and 'walk' not in k)     # (the long ones first)
out = dict(zip(order, ex.map(go, order)))
if os.environ.get('CG_USB_KEEP'):
    import json
    print(' '.join('%s:%d' % (k, t) for k, t in sorted(took.items(), key=lambda x: -x[1])))
    json.dump(out, open(os.path.join(W, 'out.json'), 'w'))

# ---- the look
STILLS = {'flash': ('tips', 'complete'), 'upd': ('recv', 'term')}
REF = {k: [pic(f)[24:] for f in seq('casio-%s-s' % k)] + [pic('casio-%s-%s' % (k, s))[24:] for s in STILLS[k]] for k in STILLS}
check('Casio\'s HOME: its own screens are there to compare with', len(REF['flash']) > 20 and len(REF['upd']) > 3 and all(drawn('casio-%s-%s' % (k, s)) for k in STILLS for s in STILLS[k]))
PAGE = np.zeros((224, 396, 3), int)                                     # what it starts from: Casio's page with nothing on it yet
PAGE[24:216, 6:390] = pic('casio-flash-tips')[200, 200]


def odd(n, kind):
    """the pictures from the answer to Casio's last page that are neither our screen as it was nor, under the status bar, one of Casio's"""
    bad, first = [], pic(n + '-0')
    for f in seq(n + '-s'):
        p = pic(f)
        if (p != first).any(2).sum() < 100 and not bad: continue        # (the lit key's row on its way; the answer not taken yet)
        if (p[24:] == PAGE[24:]).all(): first = PAGE; continue          # (from here on nothing of ours)
        if not any((p[24:] == r).all() for r in REF[kind]): bad.append((os.path.basename(f), min(int((p[24:] != r).any(2).sum()) for r in REF[kind])))
    return bad


for n, w, who in LOOKS:
    kind = 'upd' if 'upd' in w or w == 'version' else 'flash'
    bad = odd(n, kind)
    check('%s: %d pictures from the answer on, each one Casio\'s own, all of the panel' % (n, len(seq(n + '-s'))), len(seq(n + '-s')) > 3 and not bad, bad[:4])
    check('%s: ... its pages the same to the pixel' % n, all((pic(n + '-' + s)[24:] == pic('casio-%s-%s' % (kind, s))[24:]).all() for s in STILLS[kind]),
          [int((pic(n + '-' + s)[24:] != pic('casio-%s-%s' % (kind, s))[24:]).any(2).sum()) for s in STILLS[kind]])
    top = [pic(n + '-' + s)[:24] for s in STILLS[kind]]
    check('%s: ... under a status bar in Casio\'s place and colours' % n, all((t[:, :6] == 0).all() and (t[:, 390:] == 0).all() and (t.max(2) - t.min(2) < 16).all() and 20 < (t > 128).any(2).sum() < 2000 for t in top)
          and ('home' not in w or (top[0] == pic('casio-%s-%s' % (kind, STILLS[kind][0]))[:24])[:, :350].all()), [int((t > 128).any(2).sum()) for t in top])
    was = n + ('-home' if w.startswith('home') else '-list' if w in ('files', 'version') else '-0')
    if w == 'link':                                                     # (its line says "Not connected" now)
        a, b = pic(was), pic(n + '-9')
        ok = drawn(was) and (a[:46] == b[:46]).all() and (a[78:] == b[78:]).all() and (a != b).any()
    else: ok = drawn(was) and same(was, n + '-9')
    check('%s: ... then our screen as it was' % n, ok, int((pic(was) != pic(n + '-9')).any(2).sum()))
    b = [x for x, _ in bus(out[n])]
    want = {'flash': ['choice', 'on', 'out', 'off', 'done', 'end'], 'upd': ['choice', 'on', 'done', 'off', 'end']}[kind]
    if 'link-upd' in w or w == 'version': want = ['choice', 'done', 'end']      # (no cable: Casio's waits)
    got = [x for i, x in enumerate(x for x in b if x != 'in')]
    if kind == 'upd' and 'on' in got:                                   # (Casio's gives up after 5 s and tries again: the same)
        i, j = got.index('on'), len(got) - got[::-1].index('off')
        ok = got[0] == 'choice' and got[-1] == 'end' and 'end' not in got[i:j]
    else: ok = got == want
    check('%s: a computer sees nothing before the choice, one device in the session, nothing after' % n, ok and 'FAULT' not in out[n] and 'panic' not in out[n], bus(out[n]))

for who in ('n', 'g-full-dark'):
    for w in ('link', 'files'):
        k = '%s-wait-%s' % (who, w)
        check('%s: the cable going in is the answer: USB Flash, Casio\'s page' % k, [x for x, _ in bus(out[k])] == ['in', 'on', 'off'] and (pic(k)[24:] == pic('casio-flash-tips')[24:]).all(), bus(out[k]))
        check('%s: ... and ours after it' % k, drawn(k + '-9') and not same(k, k + '-9', 24) and 'FAULT' not in out[k])
o = out['200-flash']
check('02.00: USB Flash: its pages, HOME as it was', drawn('200-tips') and drawn('200-complete') and drawn('200-home') and same('200-home', '200-home9') and not same('200-home', '200-box'))
check('02.00: ... nothing on the bus before the choice or after', [x for x, _ in bus(o)] == ['in', 'choice', 'on', 'out', 'off', 'done', 'end'], bus(o))
o = out['200-upd']
check('02.00: OS Update: receiving, Terminated!, Link as it was', E.diff(P('200-recv'), P('200-term')) > 5000 and drawn('200-link') and same('200-link', '200-link9'), E.diff(P('200-recv'), P('200-term')))
b = [x for x, _ in bus(o)]
check('02.00: ... the bus', b[0] == 'choice' and b[-1] == 'end' and b.count('on') == b.count('off') >= 1 and 'FAULT' not in out['200-upd'] + out['200-flash'], bus(o))

# ---- the bus
for who in ('n', 'g'):
    o = out[who + '-quiet']
    check(who + ': HOME, the cable in: the box within 1.3 s (it was 2 to 3)', drawn(who + '-quick') and not same(who + '-quick', who + '-quiet-9') and same(who + '-quick', who + '-pulled-1'))
    check(who + ': ... BACK, then 60 s left alone: a computer sees nothing at all (it was 55 changes)', [x for x, _ in bus(o)] == ['in', 'end'] and same(who + '-quiet-9', who + '-pulled-0'), bus(o))
    check(who + ': ... nor in sums, saves, apps, SHIFT AC and ON', [x for x, _ in bus(out[who + '-busy'])] == ['in', 'end'] and 'FAULT' not in out[who + '-busy'], bus(out[who + '-busy']))
    check(who + ': ... the box goes when the cable does, and comes once when it is in again', same(who + '-pulled-0', who + '-pulled-2') and same(who + '-pulled-1', who + '-pulled-3') and [x for x, _ in bus(out[who + '-pulled'])] == ['end'])
    check(who + ': When plugged in > Nothing: nothing', same(who + '-nothing-0', who + '-nothing-9') and [x for x, _ in bus(out[who + '-nothing'])] == ['in', 'end'], bus(out[who + '-nothing']))
    b = bus(out[who + '-remote'])
    x = [a for a, _ in b]
    t = [(a, t) for a, t in b if a in ('on', 'off')]
    check(who + ': ... > Remote: our link, no box, on every screen', x.index('on') < x.index('busy') and drawn(who + '-remote-home'), b)
    check(who + ': ... never back within 100 ms, never two at once, off at the end of all', all(a != c and (a != 'off' or d - s >= 95) for (a, s), (c, d) in zip(t, t[1:])) and len(t) <= 8 and t[-1][0] == 'off', b)
    check(who + ': ... and USB Flash is there beside it: one device in it', x[x.index('choice'):].count('on') == 1 and 'FAULT' not in out[who + '-remote'], b)

# ---- a computer
def usb(k): return re.findall(r'^USB +([\d.]+) ms  (.*)$', out[k], re.M)
check('a computer on the cable, the default: it sees nothing in 30 s of HOME', out['pc-quiet'].strip() == '', out['pc-quiet'])
u = usb('pc-remote')
ev = [(e, float(t)) for t, e in u if e in ('connected', 'gone', 'configured')]
check('... Remote: each time it is there it is answered, without an error, within a second', len(ev) > 2 and not any('error' in e or 'only' in e for _, e in u)
      and all(b[0] == 'configured' and b[1] - a[1] < 1000 for a, b in zip(ev, ev[1:]) if a[0] == 'connected') and ev[-1][0] != 'connected', ev)
check('... at most 5 times in two minutes of apps, saves, off and on', sum(e == 'connected' for e, _ in ev) <= 5, ev)
a, b = pic('pc-remote-link'), pic('n-remote-link')
check('... and Link says so: Remote: connected', drawn('pc-remote-link') and (a[:46] == b[:46]).all() and (a[78:] == b[78:]).all() and (a != b).any())
check('... USB Flash: Casio\'s next pages too ("Caution", with a computer there), as on its HOME', drawn('pc-flash') and same('pc-flash', 'pc-casio') and same('pc-flash-end', 'pc-casio-end'))
check('... the computer sees the same as from Casio\'s HOME', [e for _, e in usb('pc-flash')] == [e for _, e in usb('pc-casio')] and len(usb('pc-flash')) > 0, [usb('pc-flash'), usb('pc-casio')])
check('... then HOME', same('pc-flash-9', 'n-pulled-0'))

# ---- any order
for seed in range(1, 6):
    k = 'walk%d' % seed
    b = [x for x, _ in bus(out[k])]
    i = b.index('over') if 'over' in b else 0
    check(k + ': 20 of cable and keys in any order: no fault, on and off in turn, HOME at the end, asking again', 'FAULT' not in out[k] and 'panic' not in out[k] and b[-1:] == ['end'] and i
          and all(p != q for p, q in zip([x for x in b if x in ('on', 'off')], [x for x in b if x in ('on', 'off')][1:])) and b.count('on') == b.count('off')
          and same(k, 'lit') and same(k + '-box', 'lit-box'), bus(out[k])[-8:])

# ---- an add-in's own file, and giac's
def sessions(o): return sum(a == 'on' for a, _ in bus(o))
for n, what, on in (('same', 'its file as it was', True), ('beside', 'another file written', True), ('replaced', 'its file replaced by the same one', False),
                    ('deleted', 'its file deleted', False), ('changed', 'one bit of its file changed', False)):
    o = out['file-' + n]
    if on:
        check('from flash, %s: it goes on' % what, hits(o, RESTART) == 0 and sessions(o) == 1 and drawn('file-' + n) and same('file-' + n + '-was', 'file-' + n), o[-200:])
    else:
        check('from flash, %s: restarted, not run again' % what, hits(o, RESTART) == 1 and 'FAULT' not in o, o[-200:])
        check('from flash, %s: Casio\'s HOME, not its first-use setup' % what, drawn('casio') and 0 <= E.diff(P('file-' + n + '-os'), P('casio')) < 400,
              E.diff(P('file-' + n + '-os'), P('casio')))
for n, what, on in (('same', 'as it was', True), ('beside', 'as it was, another file written', True), ('replaced', 'replaced by the same one', True),
                    ('deleted', 'deleted', False), ('changed', 'one bit of it changed', False)):
    o, d = out['giac-' + n], E.diff(P('giac-' + n), P('giac-' + n + '-after'))              # (the cursor blinks)
    check('giac open, its file %s: the next sum is %s' % (what, 'the same' if on else 'CG100+\'s own'), sessions(o) == 1 and 'FAULT' not in o
          and drawn('giac-' + n) and (0 <= d < 100 if on else d > 200), (d, o[-200:]))
s = open('../../lib/usbflash.c').read()
check('src: an OS that is not known by its bytes: nothing is called', 'if(cg_files_sandbox || !o || (kind != CG_USB_FLASH && kind != CG_USB_UPDATE && kind != CG_USB_RECEIVER)) return false;' in s)
check('src: an add-in in flash has no session without the guard', 'if(cg_flash_mode() && !(run = guard_make(' in s)
check('src: what is unsaved is saved before every session', open('../src/usblink.c').read().count('cg_usb_session(') == 2 and all(x in open('../src/usblink.c').read()
      for x in ('os_save_now();\n    session_behind = behind;\n    casio_page(behind);\n    bool ok = cg_usb_session(kind);', 'os_save_now();\n    if(!cg_usb_session(CG_USB_RECEIVER)) {')))
check('src: remote.c still refuses a cable update of an add-in that runs from flash', 'cg_flash_mode()' in open('../../lib/remote.c').read())
print('v200usbtest: passed %d of %d' % (passed, total))
