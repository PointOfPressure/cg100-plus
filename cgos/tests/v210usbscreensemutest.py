#!/usr/bin/env python3
r"""V210USBSCREENS: from the choice of USB Flash or OS Update until our screen is back, every page is CG100+'s: on Casio's own OS, 02.20
and 02.00, in cgemu (the harness of v200usbtest.py, which has the bus, the guard and Casio's pages, still used where ours can't be).

  - the pages: every picture on the panel from the first of ours to the last is one of the three (USB Flash) or the one (OS Update) that the
    simulator draws with the same settings, to the pixel, all 396 x 224 of it, in their order; Casio's functions that draw a page, a bar or
    a box are never called, and its screen buffer is put up twice (USB Flash) or not at all. Light, Dark, Full Screen, with giac; from
    HOME, Link and My files; then our box and our screen as it was
  - the cable out at any moment, AC and EXE held, a low battery, the storage full, a computer there: no fault, no page of Casio's, nothing
    left on the bus, our screen at the end, and the same end as from Casio's HOME
  - AC still stops the getting ready and the wait for an update, as in Casio's
  - one byte of Casio's code other than it was: its own pages, as before
PRIVATE: both flashes hold Casio's bytes and stay out of the repo (as v200usbtest.py).
    python3 tests/v210usbscreensemutest.py [-v]"""
import glob, os, re, subprocess, sys, tempfile
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
for d in (os.environ.get('CG_REAL_EMU'), os.path.expanduser('~/dev/casio-cg100-v200real/emu_go')):      # (its USB host)
    if d and os.path.exists(d + '/usb.go'):
        os.environ['CG_EMU_GO'] = d
        break
sys.path.insert(0, HERE)
import scratch, usbemu
import v101emu as E, partfiles
E.WORK = W = os.environ.get('CG_V210USB_WORK', os.path.join(HERE, 'out', 'v210usbscreens'))
F200 = os.environ.get('CG_V200_FLASH', os.path.expanduser('~/dev/cg100/v200kinfix/flash-200.bin'))
V, N = '-v' in sys.argv, 77
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('ok   ' + name if ok else 'FAIL %s %s' % (name, why))


miss = E.missing() + [p for p in (E.EMU_GO + '/usb.go', E.NORMAL, E.GIAC, F200) if not os.path.exists(p)]
if miss:
    print('not run: missing', *miss)
    print('v210usbscreensemutest: passed 0 of %d' % N)
    sys.exit(1)

# ---- Casio's functions, from the add-in's own table
src = re.sub(r'/\*.*?\*/', '', open('../../lib/usbflash.c').read(), flags=re.S)
FIELDS = 'putdisp tips popup key session prepare loop page save inner progress complete terminated error failed'.split()
nums = [int(x, 16) for x in re.findall(r'0x[0-9A-Fa-f]+', src[src.index('usb_pages[] = {'):src.index('cg_usbpages_code[]')])]
OSES = [dict(blocks=[nums[k * 27 + 3 * i:k * 27 + 3 * i + 3] for i in range(4)], **dict(zip(FIELDS, nums[k * 27 + 12:k * 27 + 27]))) for k in (0, 1)]
DRAWS = ('tips', 'page', 'progress', 'complete', 'terminated', 'error', 'failed')
def bps(o): return ' '.join('bp=%08X' % o[k] for k in DRAWS + ('putdisp',)) + ' '


def hits(out, o, k):
    m = re.search(r'hits %08x (\d+)' % o[k], out)
    return int(m.group(1)) if m else -1


def bus(out): return [a and {'attached': 'on', 'detached': 'off'}[a] or m for a, m in re.findall(r'^(?:usb (\w+) at \d+|mark (\S+))$', out, re.M)]


# ---- what the pages should be: the simulator's, as they are on the panel
def pages(theme, full):
    """[on, saving, start, update]"""
    out = []
    for row in ('', 'DOWN '):
        with tempfile.TemporaryDirectory() as d:
            env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
            env.update(SIM_APP='os', SIM_USB='1', SIM_USB_OWN=d + '/own')
            if theme: env['SIM_THEME'] = str(theme)
            if full: env['SIM_FULL'] = '1'
            subprocess.run(['../sim/build/sim'] + ('CATALOG RPAR COS 8 LPAR EXE ' + row + 'EXE').split(), env=env, capture_output=True, timeout=120, cwd=d and HERE)
            out += list(np.fromfile(d + '/own', '<u2').reshape(-1, 224, 396)) if os.path.exists(d + '/own') else []
    return out


E.build()
os.makedirs(os.path.join(W, 'shots'), exist_ok=True)
for f in os.listdir(os.path.join(W, 'shots')): os.remove(os.path.join(W, 'shots', f))
EMU = usbemu.build(W)
def P(name): return os.path.join(W, 'shots', name + '.png')


def pic(f, shape=(224, 396)):
    f = f if f.startswith('/') else P(f)
    if not os.path.exists(f): return np.zeros(shape, int) - 1
    a = np.asarray(Image.open(f).convert('RGB')).astype(int)
    return a[..., 0] >> 3 << 11 | a[..., 1] >> 2 << 5 | a[..., 2] >> 3


LINK = 'CATALOG RPAR COS 8 LPAR wait=500 EXE wait=900 '
DARK = 1
CASIO = E.base()


def inst200():
    def make(st):
        usbemu.drv(EMU, W, F200, 'boot wait=2000', 'put=%s:mpm.bin' % E.MPM, 'put=%s:CGOS.g3a' % E.NORMAL, 'launch=CGOS.g3a wait=2500', *E.TOUR_START_OFF, 'save=' + st)
    return E.cached('os200', E.sha(F200, E.MPM, E.NORMAL, EMU, ' '.join(E.TOUR_START_OFF)), make)


def look(name, g3a, full, theme, more_files=''):
    c = usbemu.cfg(W, full, theme)
    more = partfiles.of(g3a)
    def make(st):
        usbemu.drv(EMU, W, E.FLASH, 'load=%s put=%s:CGOS.g3a put=%s:CG100P.CFG' % (CASIO, g3a, c), *('put=%s:%s' % f for f in more), more_files, 'launch=CGOS.g3a wait=2500 save=' + st)
    return E.cached(name, E.sha(CASIO, g3a, c, EMU, more_files, *(p for p, _ in more)), make)


big = os.path.join(W, 'fill.bin')
if not os.path.exists(big): open(big, 'wb').write(bytes(range(256)) * 4096)          # 1 MiB
FILL = ' '.join('put=%s:FILL%02d.BIN' % (big, i) for i in range(24))
ex = ThreadPoolExecutor(int(os.environ.get('CG_USB_JOBS', '8')))
f = {k: ex.submit(look, 'v210u-' + k, *a) for k, a in {'n': (E.NORMAL, 0, 0), 'full': (E.NORMAL, 1, 0), 'dark': (E.NORMAL, 0, DARK), 'full-dark': (E.NORMAL, 1, DARK),
                                                      'giac': (E.GIAC, 1, DARK), 'filled': (E.NORMAL, 0, 0, FILL)}.items()}
f200 = ex.submit(inst200)
ST = {k: x.result() for k, x in f.items()}
S200 = f200.result()
LOOK = {'n': (0, 0), 'full': (0, 1), 'dark': (DARK, 0), 'full-dark': (DARK, 1), 'giac': (DARK, 1), 'filled': (0, 0)}
WANT = {k: pages(*LOOK[k]) for k in LOOK}
A, B = OSES


def press(k): return 'down=%s seq=10:12 up=%s seq=10:' % (k, k)
def flash(n, k='EXE'):
    return ('panel=%s mark=choice seqname=%s ' % (P(n + '-0'), P(n + '-s')[:-4]) + press(k) + '450 wait=700 cable=0 mark=out seq=20:350 panel=%s mark=done EXE wait=1500 panel=%s mark=end ' % (P(n + '-box'), P(n + '-9')))
def update(n, k='EXE'):
    return ('panel=%s mark=choice seqname=%s ' % (P(n + '-0'), P(n + '-s')[:-4]) + press(k) + '250 down=AC seq=20:35 up=AC seq=20:325 panel=%s mark=done EXE wait=1500 panel=%s mark=end ' % (P(n + '-box'), P(n + '-9')))


BOX = 'cable=1 mark=in wait=2000 '
FILES = 'SQRT wait=500 DOWN DOWN OK wait=1500 cable=1 wait=700 TOOLS wait=500 3 wait=900 '
jobs, LOOKS = {}, []
for st, ws in (('n', ('home', 'home-upd', 'link-upd')), ('full', ('link', 'home-upd')), ('dark', ('files', 'home-upd')), ('full-dark', ('home', 'link-upd')), ('giac', ('home', 'link-upd'))):
    for w in ws:
        n = st + '-' + w
        kind = 'upd' if 'upd' in w else 'flash'
        way = {'home': BOX, 'home-upd': BOX, 'link': LINK + 'cable=1 wait=1000 ', 'link-upd': LINK + 'DOWN wait=300 ', 'files': FILES}[w]
        LOOKS.append((n, st, kind))
        jobs[n] = (E.FLASH, 'load=%s wait=500 ' % ST[st] + way + bps(A) + (update(n, '2' if w == 'home-upd' else 'EXE') if kind == 'upd' else flash(n)))
START = LINK + 'cable=1 wait=1000 ' + bps(A)
def tail(n): return ' wait=9000 EXE wait=1500 cable=0 wait=500 panel=%s mark=end ' % P(n + '-9')
CUT = [40, 150, 400, 700, 1000, 1300, 1600, 1900, 2200, 2600, 3200, 5000]
for t in CUT:
    jobs['cut-%d' % t] = (E.FLASH, 'load=%s ' % ST['n'] + START + 'mark=choice down=EXE wait=40 up=EXE wait=%d cable=0' % t + tail('cut-%d' % t))
for t in (300, 1500):
    jobs['cutupd-%d' % t] = (E.FLASH, 'load=%s ' % ST['n'] + START + 'DOWN wait=300 mark=choice EXE wait=%d cable=0 wait=2000 hold=AC:700' % t + tail('cutupd-%d' % t))
# keys: the one that chose it held on; AC while it is getting ready, while it is a drive
jobs['held'] = (E.FLASH, 'load=%s ' % ST['n'] + START + 'mark=choice down=EXE wait=6000 up=EXE wait=3000 panel=%s cable=0' % P('held-on') + tail('held'))
jobs['ac-ready'] = (E.FLASH, 'load=%s ' % ST['n'] + START + 'mark=choice down=EXE wait=100 up=EXE wait=600 down=AC wait=300 up=AC wait=5000 panel=%s' % P('ac-ready-box') + tail('ac-ready'))
jobs['ac-drive'] = (E.FLASH, 'load=%s ' % ST['n'] + START + 'mark=choice EXE wait=4000 down=AC wait=300 up=AC wait=4000 panel=%s cable=0' % P('ac-drive-on') + tail('ac-drive'))
# the battery (02.20 0x8029381A, the reading, returns this: 0x100 empty, 0x160 low, 0x1A0 the last bar but one), beside Casio's HOME
LOW = {'empty': 'E0014018000B0009', 'low': 'E01640084008000B0009', 'half': 'E01A40084008000B0009'}
C0 = 'load=%s wait=500 cable=1 event=756A wait=2000 ' + bps(A) + '%s mark=choice EXE wait=4000 os=%s cable=0 wait=5000 os=%s wait=500 '
for k, p in LOW.items():
    jobs['batt-' + k] = (E.FLASH, 'load=%s ' % ST['n'] + START + 'poke=8029381A:%s mark=choice EXE wait=5000 cable=0 wait=6000 panel=%s' % (p, P('batt-%s-box' % k)))
    jobs['cbatt-' + k] = (E.FLASH, C0 % (CASIO, 'poke=8029381A:' + p, P('cbatt-%s-on' % k), P('cbatt-%s-end' % k)) + 'panel=%s' % P('cbatt-%s-box' % k))
# the storage full
jobs['full-storage'] = (E.FLASH, 'load=%s ' % ST['filled'] + START + 'mark=choice EXE wait=6000 panel=%s cable=0 wait=6000 panel=%s' % (P('fs-on'), P('fs-box')) + tail('full-storage'))
jobs['casio'] = (E.FLASH, C0 % (CASIO, '', P('casio-on'), P('casio-end')))
# a computer that asks who this is
jobs['pc'] = (E.FLASH, 'load=%s ' % ST['n'] + LINK + 'usb=0:1 wait=1000 ' + bps(A) + 'EXE wait=8000 panel=%s usb=off wait=6000 usblog panel=%s' % (P('pc-on'), P('pc-box')) + tail('pc'))
jobs['pc-casio'] = (E.FLASH, 'load=%s wait=500 usb=0:1 wait=300 event=756A wait=2000 EXE wait=8000 usb=off wait=6000 usblog' % CASIO)
# a byte of the session's block that isn't the known one (02.20 0x802A77EA, a filler that nothing runs or reads)
jobs['unknown'] = (E.FLASH, 'load=%s ' % ST['n'] + START + 'poke=802A77EA:0009 mark=choice EXE wait=4000 os=%s cable=0 wait=5000 os=%s' % (P('unknown-on'), P('unknown-end')) + tail('unknown'))
# OS 02.00 (the emulator has no panel of it: its screen buffer)
AT = usbemu.symbol('../build-cg/cgos', '_gint_vram')
own = lambda n: 'own=%s:%s ' % (P('200-' + n), AT)
jobs['200-flash'] = (F200, 'load=%s ' % S200 + LINK + 'cable=1 wait=1000 ' + own('0') + bps(B) + 'mark=choice EXE wait=700 ' + own('start') + 'wait=4300 os=%s cable=0 mark=out wait=6000 os=%s ' % (P('200-on'), P('200-saving'))
                     + own('box') + 'mark=done EXE wait=1500 ' + own('9') + 'mark=end')
jobs['200-upd'] = (F200, 'load=%s ' % S200 + LINK + 'DOWN wait=300 cable=1 wait=700 ' + own('u0') + bps(B) + 'mark=choice EXE wait=2500 ' + own('upd') + 'down=AC wait=700 up=AC wait=6500 ' + own('ubox') + 'mark=done EXE wait=2000 ' + own('u9') + 'mark=end')

out = dict(zip(jobs, ex.map(lambda k: usbemu.drv(EMU, W, *jobs[k]), jobs)))
if os.environ.get('CG_USB_KEEP'):
    import json
    json.dump(out, open(os.path.join(W, 'out.json'), 'w'))
def sound(k): return 'FAULT' not in out[k] and 'panic' not in out[k]
def none(k, o=A): return all(hits(out[k], o, x) == 0 for x in DRAWS)
def counts(k, o=A): return {x: hits(out[k], o, x) for x in DRAWS + ('putdisp',)}

# ---- the pages
check('the simulator has the pages: three of USB Flash, one of OS Update, in each look', all(len(w) == 4 and len({x.tobytes() for x in w}) == 4 for w in WANT.values()), {k: len(w) for k, w in WANT.items()})
c = counts('casio')
check('Casio\'s HOME: its functions are the ones that draw: tips, bar and Complete!', c['tips'] > 0 and c['progress'] > 5 and c['page'] > 0 and c['complete'] == 1, c)
for n, st, kind in LOOKS:
    on, saving, start, upd = WANT[st]
    fs = [pic(x) for x in sorted(glob.glob(P(n + '-s-*')))]
    order = {start.tobytes(): 'start', on.tobytes(): 'on', saving.tobytes(): 'saving'} if kind == 'flash' else {upd.tobytes(): 'upd'}
    names = [order.get(x.astype('<u2').tobytes(), '?') for x in fs]
    known = [i for i, x in enumerate(names) if x != '?']
    a, z = (known[0], known[-1]) if known else (0, -1)
    run = names[a:z + 1]
    check('%s: from our first page to the last nothing else on the panel, to the pixel: %s' % (n, ', '.join(dict.fromkeys(run))),
          list(dict.fromkeys(run)) == (['start', 'on', 'saving'] if kind == 'flash' else ['upd']) and '?' not in run and sorted(run, key=('start', 'on', 'saving', 'upd').index) == run, names)
    c = counts(n)
    check('%s: none of Casio\'s pages, bars or boxes was drawn' % n, none(n) and c['putdisp'] == (2 if kind == 'flash' else 0), c)
    check('%s: our box, then our screen as it was' % n, (pic(n + '-box') != pic(n + '-9')).any() and sound(n) and
          ((pic(n + '-0')[78:] == pic(n + '-9')[78:]).all() if 'link' in n else len(np.unique(pic(n + '-9'))) > 4), out[n][-200:])
    b = [x for x in bus(out[n]) if x != 'in']
    check('%s: the bus: one session, nothing left on it' % n, b == ['choice', 'on', 'out', 'off', 'done', 'end'] if kind == 'flash' else b.count('on') == b.count('off') and b[0] == 'choice' and b[-1] == 'end', b)

# ---- anything at any moment
after = pic('n-link-upd-9')[114:]
def home(k): return sound(k) and none(k) and bus(out[k]).count('on') == bus(out[k]).count('off')
LINK9 = pic('cut-5000-9')
check('the cable out after 5 s: Link again', len(np.unique(LINK9)) > 4 and (LINK9[186:] == pic('n-link-upd-9')[186:]).all())
# (out before it has begun: Link asks for it, which is what its row does without one)
for t in CUT: check('the cable out %d ms after the choice: Link again, no page of Casio\'s' % t, home('cut-%d' % t) and (pic('cut-%d-9' % t)[72:] == LINK9[72:]).all()
                    and ((pic('cut-%d-9' % t) == LINK9).all() or 'on' not in bus(out['cut-%d' % t])), (counts('cut-%d' % t), bus(out['cut-%d' % t]), int((pic('cut-%d-9' % t) != LINK9).sum())))
for t in (300, 1500): check('OS Update, the cable out after %d ms, then AC: Link again' % t, home('cutupd-%d' % t) and (pic('cutupd-%d-9' % t)[186:] == LINK9[186:]).all(), (counts('cutupd-%d' % t), bus(out['cutupd-%d' % t])))
ON = WANT['n'][0]
check('EXE held on for 6 s: it is a drive, nothing skipped', home('held') and (pic('held-on') == ON).all() and (pic('held-9') == LINK9).all(), counts('held'))
check('AC while it gets ready: stopped, our box says so', home('ac-ready') and (pic('ac-ready-box')[100:110] != pic('cut-5000-9')[100:110]).any() and 'on' not in bus(out['ac-ready']), (counts('ac-ready'), bus(out['ac-ready'])))
check('AC while it is a drive: it stays one, and its page says what to do', home('ac-drive') and (pic('ac-drive-on') == ON).all() and (pic('ac-drive-9') == LINK9).all(), (counts('ac-drive'), int((pic('ac-drive-on') != ON).sum())))
c = {k: (counts('cbatt-' + k), len(np.unique(pic('batt-%s-box' % k)))) for k in LOW}
check('the battery empty: the calculator goes off, as from Casio\'s HOME', sound('batt-empty') and (pic('batt-empty-box') == 0).all() and (pic('cbatt-empty-box') == 0).all() and none('batt-empty'), c)
check('... low: Casio leaves the main memory out and says so; we do, in our box', c['low'][0]['failed'] == 1 and home('batt-low') and c['low'][1] > 4 and (pic('batt-low-box')[90:130] != pic('batt-half-box')[90:130]).sum() > 100, c)
check('... half: Complete!, both', c['half'][0]['complete'] == 1 and home('batt-half') and c['half'][1] > 4, c)
check('the storage full: no page of Casio\'s, our box, Link again', home('full-storage') and (pic('fs-box') != pic('full-storage-9')).any() and (pic('fs-on') == ON).all() and (pic('full-storage-9') == LINK9).all(),
      (counts('full-storage'), 'fill errors %d' % out['full-storage'].count('put')))
usb = lambda k: re.findall(r'^USB +[\d.]+ ms  (.*)$', out[k], re.M)
check('a computer there: our page', home('pc') and (pic('pc-on') == ON).all(), (counts('pc'), int((pic('pc-on') != ON).sum())))
check('... and it sees the same as from Casio\'s HOME', usb('pc') == usb('pc-casio') and len(usb('pc')) > 0, [usb('pc'), usb('pc-casio')])
c = counts('unknown')
check('a byte of Casio\'s code that isn\'t known: Casio\'s own pages, as before', sound('unknown') and c['tips'] > 0 and c['progress'] > 5 and c['complete'] == 1 and (pic('unknown-9') == LINK9).all()
      and (pic('unknown-on', (216, 384))[30:] == pic('casio-on', (216, 384))[30:]).all(), (c, bus(out['unknown'])))

# ---- 02.00
def mid(p): return p[:216, 6:390]
s, z = pic('200-start'), WANT['n']
check('02.00: USB Flash: the first page is ours', sound('200-flash') and (s == z[2]).all(), int((s != z[2]).sum()))
check('02.00: ... "a drive now" and "updating" are what the OS puts up', (pic('200-on', (216, 384)) == mid(z[0])).all() and (pic('200-saving', (216, 384)) == mid(z[1])).all())
c = counts('200-flash', B)
check('02.00: ... none of Casio\'s', none('200-flash', B) and c['putdisp'] == 2, c)
check('02.00: ... our box, Link, the bus', (pic('200-box') != pic('200-9')).any() and (pic('200-0')[78:] == pic('200-9')[78:]).all() and bus(out['200-flash']) == ['choice', 'on', 'out', 'off', 'done', 'end'], bus(out['200-flash']))
up = z[3].copy()
d = (pic('200-upd') != up)
check('02.00: OS Update: our page (its version is this one\'s)', sound('200-upd') and not d[:168].any() and not d[190:].any() and d[168:190].any(), np.argwhere(d)[:3].tolist())
c = counts('200-upd', B)
check('02.00: ... none of Casio\'s, AC stops it, Link again', none('200-upd', B) and c['putdisp'] == 0 and (pic('200-ubox') != pic('200-u9')).any() and (pic('200-u0')[78:] == pic('200-u9')[78:]).all(), (c, bus(out['200-upd'])))
print('v210usbscreensemutest: passed %d of %d' % (passed, total))
