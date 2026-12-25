#!/usr/bin/env python3
r"""V200CASIOLINK: Screen Receiver on the calculator build, in cgemu, with a computer that reads the pictures (tests/usbemu.py: the USB
module's pipes, a drive's commands, Casio's stream). What is right is asked of Casio's OS: its own Screen Receiver, started from Casio's
HOME, says the same things to the same computer.
  - Casio's own: who it is, how it asks, the head of a picture. Ours the same, byte for byte
  - every picture is what the panel shows, in apps, themes, Link; Full Screen waits
  - the apps in use, saves, off and on, Stop, the cable out, Casio's own USB Flash and OS Update after it, our own link (Remote) before
    and after: one device at a time, no fault, nothing sent that is not whole, and no write to the module by the OS's code
  - a computer that asks twice, resets it, sends no command, reads odd pieces, is slow, closes the program and opens it again
  - typing is not slower
The computer is a model: Casio's program for Windows has never been on the other end (docs/reports/REPORT-v200casiolink.md).
PRIVATE: both flashes hold Casio's bytes and stay out of the repo (as v200usbtest.py).
    python3 tests/v200screenemu.py [-v]"""
import os, re, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
for d in (os.environ.get('CG_REAL_EMU'), os.path.expanduser('~/dev/casio-cg100-v200real/emu_go')):      # (its USB host: as v200realtest)
    if d and os.path.exists(d + '/usb.go'):
        os.environ['CG_EMU_GO'] = d
        break
sys.path.insert(0, HERE)
import v101emu as E
import usbemu
from PIL import Image
E.WORK = W = os.environ.get('CG_V200SCREEN_WORK', os.path.join(HERE, 'out', 'v200screen'))
F200 = os.environ.get('CG_V200_FLASH', os.path.expanduser('~/dev/cg100/v200kinfix/flash-200.bin'))
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('ok   ' + name if ok else 'FAIL %s %s' % (name, str(why)[:500]))


N = 37
miss = E.missing() + [p for p in (E.EMU_GO + '/usb.go', E.NORMAL, F200) if not os.path.exists(p)]
if miss:
    print('not run: missing', *miss)
    print('v200screenemu: passed 0 of %d' % N)
    sys.exit(1)
E.build()
os.makedirs(os.path.join(W, 'shots'), exist_ok=True)
for f in os.listdir(os.path.join(W, 'shots')):
    os.remove(os.path.join(W, 'shots', f))
EMU = usbemu.build(W)
DARK = 1


def drv(flash, steps): return usbemu.drv(EMU, W, flash, steps)
def P(name): return os.path.join(W, 'shots', name + '.png')


def look(full, theme):
    c = usbemu.cfg(W, full, theme)
    def make(st): drv(E.FLASH, 'load=%s put=%s:CGOS.g3a put=%s:CG100P.CFG launch=CGOS.g3a wait=2500 save=%s' % (E.base(), E.NORMAL, c, st))
    return E.cached('scr-%d%d' % (full, theme), E.sha(E.base(), E.NORMAL, c, EMU), make)


def inst200():
    def make(st): drv(F200, 'boot wait=2000 put=%s:mpm.bin put=%s:CGOS.g3a launch=CGOS.g3a wait=2500 %s save=%s' % (E.MPM, E.NORMAL, ' '.join(E.TOUR_START_OFF), st))
    return E.cached('os200', E.sha(F200, E.MPM, E.NORMAL, EMU, ' '.join(E.TOUR_START_OFF)), make)


CASIO = E.base()
ex = ThreadPoolExecutor(int(os.environ.get('CG_USB_JOBS', '8')))
S, SFD, S200 = [f.result() for f in (ex.submit(E.installed, E.NORMAL, 'scr-n', E.TOUR_START_OFF), ex.submit(look, 1, DARK), ex.submit(inst200))]
LINK = 'CATALOG RPAR COS 8 LPAR wait=500 EXE wait=900 '                 # HOME's search: LINK
PC = 'pc=screen usb=0:1 wait=2000 '
BOX = '3 wait=1500 BACK wait=900 '
APPS = '1 wait=1500 1 PLUS 2 EXE wait=1200 '
OFFON = 'SHIFT hold=AC:200 wait=6000 hold=ON:200 wait=3000 '
SAID = 'pclog pctimes usblog'
UPD = 'wait=5000 down=AC wait=700 up=AC wait=6500 EXE wait=1500 '
KEYS = ['1', '2', 'PLUS', '4', 'SIN', '6', 'LEFT', 'DEL', '7', 'EXE', '8', 'MUL', '2', 'EXE']


def shot(n): return 'panel=%s pcshot=%s ' % (P(n), P(n + '-pc'))
def typing(n): return '1 wait=1500 ' + ''.join('down=%s chg=%s:90 up=%s wait=600 ' % (k, n, k) for k in KEYS)


ours = lambda s, st=None: (E.FLASH, 'load=%s wait=500 ' % (st or S) + s)
jobs = {
    'casio': (E.FLASH, 'load=%s wait=500 pc=screen usb=0:1 wait=300 event=756A wait=2000 3 wait=1500 EXE wait=6000 os=%s pcshot=%s RIGHT wait=2500 os=%s pcshot=%s '
              % (CASIO, P('casio'), P('casio-pc'), P('casio2'), P('casio2-pc')) + SAID),
    'casio-mute': (E.FLASH, 'load=%s wait=500 pc=screen pc=ack:none usb=0:1 wait=300 event=756A wait=2000 3 wait=1500 EXE wait=17000 ' % CASIO + SAID),
    'mute': ours('pc=ack:none ' + PC + '3 wait=17000 ' + SAID),
    'use': ours(PC + 'BACK wait=300 ' + LINK + '3 wait=900 ' + shot('link') + 'HOME wait=1200 ' + shot('home') + 'oswrites=before ' + APPS + shot('calc') + 'HOME wait=900 5 wait=1500 '
                + shot('graph') + 'HOME wait=900 TAN wait=1200 ' + shot('system') + 'oswrites=saves ' + SAID),
    'dark': ours(LINK + 'HOME wait=1200 panel=%s ' % P('dark-full') + PC + BOX + shot('dark') + APPS + shot('dark-calc') + LINK.replace('CATALOG', 'HOME wait=900 CATALOG') + '3 wait=900 HOME wait=1200 panel=%s ' % P('dark-9') + SAID, SFD),
    'stop': ours(PC + BOX + LINK + 'mark=stop 3 wait=1000 panel=%s mark=again 3 wait=2000 ' % P('stop') + shot('again') + 'mark=end ' + SAID),
    'out': ours(PC + BOX + 'mark=out usb=off wait=2500 panel=%s mark=in usb=0:1 wait=2500 panel=%s mark=end ' % (P('out'), P('in')) + SAID),
    'off': ours(PC + BOX + 'mark=off ' + OFFON + 'mark=on ' + APPS + 'panel=%s mark=end ' % P('off') + SAID),
    'flash': ours(PC + BOX + LINK + 'mark=choice 1 wait=6000 panel=%s mark=end ' % P('flash') + SAID),
    'update': ours(PC + BOX + LINK + 'mark=choice 2 wait=3000 panel=%s down=AC wait=700 up=AC wait=6500 EXE wait=1500 panel=%s mark=end ' % (P('update'), P('update-9')) + SAID),
    'remote': ours(LINK + '4 wait=700 3 wait=700 HOME wait=900 pc=screen usb=0:1 wait=6000 mark=screen ' + LINK + '3 wait=2500 ' + shot('remote') + 'mark=stop 3 wait=1000 mark=wait pc=drive BACK wait=130000 mark=end ' + SAID),
    'mean': ours('pc=mean usb=0:1 wait=2000 ' + BOX + APPS + 'wait=1500 ' + shot('mean') + SAID),
    'slow': ours('pc=slow ' + PC + BOX + APPS + 'wait=1500 ' + shot('slow') + SAID),
    'twice': ours(PC.replace('0:1', '30:3') + BOX + 'pc=reset wait=3000 ' + APPS + shot('twice') + SAID),
    'closed': ours(PC + BOX + 'pc=off wait=5000 1 wait=1500 mark=open pc=on wait=2500 7 wait=1500 ' + shot('closed') + SAID),
    'requests': ours('pc=requests usb=0:1 wait=2000 3 wait=2500 ' + SAID),
    'without': ours(PC + 'BACK wait=700 ' + LINK + 'wait=1200 HOME wait=900 ' + typing('without')),
    'with': ours(PC + 'BACK wait=700 ' + LINK + '3 wait=900 HOME wait=900 ' + typing('with') + SAID),
    # what a program that updates the OS sees and is told, from Casio's HOME, the box, System > Version > TOOLS. It only asks: nothing is written
    'upd-casio': (E.FLASH, 'load=%s wait=500 pc=installer usb=0:1 wait=300 event=756A wait=2000 2 ' % CASIO + UPD + SAID),
    'upd-box': ours('pc=installer usb=0:1 wait=2000 2 ' + UPD + SAID),
    'upd-version': ours('pc=installer usb=0:1 wait=2000 BACK wait=700 TAN wait=1000 DOWN EXE wait=1000 panel=%s TOOLS wait=600 EXE ' % P('version') + UPD + 'panel=%s ' % P('version-9') + SAID),
    '200': (F200, 'load=%s wait=500 ' % S200 + PC + BOX + APPS + 'own=%s:%s pcshot=%s ' % (P('200'), usbemu.symbol('../build-cg/cgos', '_gint_vram'), P('200-pc')) + LINK.replace('CATALOG', 'HOME wait=900 CATALOG') + '3 wait=1000 mark=end ' + SAID),
}
only = [a for a in sys.argv[1:] if a[0] != '-']
if only: jobs = {k: v for k, v in jobs.items() if k in only}
order = sorted(jobs, key=lambda k: k not in ('with', 'without', 'remote', 'casio-mute', 'mute', 'use', 'dark'))       # (the long ones first)
out = dict(zip(order, ex.map(lambda k: drv(*jobs[k]), order)))
if only:
    for k in out: print('=====', k); print(out[k])
    sys.exit()


def pic(name): return np.asarray(Image.open(P(name)).convert('RGB')).astype(int) if os.path.exists(P(name)) else np.zeros((224, 396, 3), int)
def rgb565(a): return a >> [3, 2, 3]


def same(name, blink=0):
    """the computer's picture and the panel's middle, as RGB565; blink: pixels that the caret may have changed since"""
    a, b = pic(name), pic(name + '-pc')
    if not os.path.exists(P(name + '-pc')) or b.shape != (216, 384, 3): return False
    if a.shape[0] == 224: a = a[4:220, 6:390]
    n = int((rgb565(a) != rgb565(b)).any(2).sum())
    return n <= blink and len(np.unique(b.reshape(-1, 3), axis=0)) > 1 or (n or 'one colour')


def count(k, what): return int(re.search(r'^pc .*\b%s (\d+)' % what, out[k], re.M).group(1))
def clean(k): return 'FAULT' not in out[k] and 'panic' not in out[k] and [count(k, w) for w in ('errors', 'lost', 'moved')] == [0, 0, 0]
def why(k): return [l for l in out[k].split('\n') if l.startswith('pc ') or 'FAULT' in l or re.search('stray|sum|read|answer|stopped', l)][-6:]
def lines(k, w): return [m.group(1) for m in re.finditer(r'^PC [\d.]+ ms (%s.*)$' % w, out[k], re.M)]
def bus(k): return [a and {'attached': 'on', 'detached': 'off'}[a] or m for a, m in re.findall(r'^(?:usb (\w+) at \d+|mark (\S+))$', out[k], re.M)]
def enumerated(k): return re.findall(r'^USB +[\d.]+ ms  (.*)$', out[k], re.M)


# ---- Casio's own
check('Casio\'s own Screen Receiver: this computer gets its pictures, whole', count('casio', 'pics') >= 2 and clean('casio'), why('casio'))
check('... they are its screen', same('casio2') is True, same('casio2'))
check('ours: who it is, as Casio\'s: "how many drives", INQUIRY', lines('use', '(?:drives|inquiry)') == lines('casio', '(?:drives|inquiry)') != [], lines('use', '(?:drives|inquiry)'))
check('ours: "who is there" as Casio\'s', lines('use', 'check')[0] == lines('casio', 'check')[0], lines('casio', 'check'))
check('ours: the head of a picture as Casio\'s', lines('use', 'picture')[0] == lines('casio', 'picture')[0], lines('casio', 'picture'))
a, b = [[x for x in enumerated(k) if 'config' in x or 'descriptor' in x][:5] for k in ('use', 'casio')]
check('ours: the computer sets it up as it does Casio\'s', a == b and 'configured' in a[-1], (a, b))
a, b = [[float(t) for t in re.findall(r'^PC ([\d.]+) ms check', out[k], re.M)] for k in ('mute', 'casio-mute')]
check('nobody answers: no picture, asked again as often as Casio\'s does', count('mute', 'pics') == count('casio-mute', 'pics') == 0 and len(a) >= 3 and len(b) >= 3
      and abs((a[2] - a[1]) - (b[2] - b[1])) < 100, (a, b))

# ---- the pictures
for n, w in (('link', 'Link: "Screen Receiver: connected"'), ('home', 'HOME'), ('calc', 'Calculate'), ('graph', 'Graph&Table'), ('system', 'System'), ('dark', 'HOME, Dark'), ('dark-calc', 'Calculate, Dark')):
    check('the picture is the panel: ' + w, same(n, 160) is True, same(n, 160))
check('... each another', len({pic(n + '-pc').tobytes() for n in ('link', 'home', 'calc', 'graph', 'system', 'dark', 'dark-calc')}) == 7)
check('apps in use, with their saves: no error; asked once who is there', clean('use') and count('use', 'checks') == 1 and count('use', 'pics') > 8, why('use'))
check('... one device, all the time', bus('use') == ['on'], bus('use'))
check('... the OS\'s code writes nothing to the module', re.findall(r'^oswrites \w+ (\d+)', out['use'], re.M) == ['0', '0'], re.findall(r'^oswrites.*', out['use'], re.M))
check('Full Screen waits, and is back after Stop', (pic('dark-full') == pic('dark-9')).all() and (pic('dark-full')[:, :6] != 0).any() and (pic('dark')[:, :6] == 0).all() and clean('dark'))

# ---- its end
check('Stop: off the bus; on again: another device, asked again', bus('stop') == ['on', 'stop', 'off', 'again', 'on', 'end'] and clean('stop') and count('stop', 'checks') == 2, (bus('stop'), why('stop')))
check('... with its pictures', same('again') is True, same('again'))
check('the cable out: ended, HOME; in again: asked, not started by itself', bus('out') == ['on', 'out', 'off', 'in', 'end'] and clean('out') and (pic('out') != pic('in')).any()
      and (pic('out')[4:220, 6:390] == pic('home')[4:220, 6:390]).all(), bus('out'))
check('SHIFT AC: off the bus before the calculator is off, and it stays off it', bus('off') == ['on', 'off', 'off', 'on', 'end'] and clean('off') and (np.abs(pic('off') - pic('calc')).max(2) > 0).sum() < 500, (bus('off'), why('off')))
check('USB Flash after it: ours gone first, then Casio\'s, a drive with its medium', bus('flash') == ['on', 'choice', 'off', 'on', 'end'] and 'FAULT' not in out['flash'] and lines('flash', 'ready 0') and count('flash', 'errors') == 0, (bus('flash'), why('flash')))
b = bus('update')
check('OS Update after it: the same; AC: Link again', b[:4] == ['on', 'choice', 'off', 'on'] and b[-2:] == ['off', 'end'] and 'FAULT' not in out['update'] and (pic('update-9')[:46] == pic('stop')[:46]).all(), b)
told = {k: ([x for x in enumerated(k) if 'writes' not in x], [m.group(1) for m in re.finditer(r'^PC [\d.]+ ms (.*)$', out[k], re.M)]) for k in ('upd-casio', 'upd-box', 'upd-version')}
check('OS Update from the box, and from System > Version > TOOLS: a computer sees and is told what it is from Casio\'s HOME',
      told['upd-casio'] == told['upd-box'] == told['upd-version'] and len(told['upd-casio'][0]) >= 8 and len(told['upd-casio'][1]) >= 7, told)
check('... AC: Version again, as it was', (pic('version') == pic('version-9')).all() and pic('version').any() and not any('FAULT' in out[k] for k in told))
b = bus('remote')
check('Remote before it: our link off, then this, then our link again: never two', b[-9:] == ['screen', 'on', 'off', 'on', 'stop', 'off', 'wait', 'on', 'end'] and 'FAULT' not in out['remote'], b)
check('... with its pictures', same('remote') is True, same('remote'))

# ---- computers
for k, w in (('mean', 'odd pieces, no commands in between, the drive\'s way out of a stopped pipe'), ('slow', 'a slow bus, 64 bytes at a time')):
    check('a computer: %s: every picture whole' % w, clean(k) and count(k, 'pics') >= 5 and same(k, 160) is True, (why(k), same(k, 160)))
check('a computer: requests sent twice, then a reset in use: goes on', clean('twice') and count('twice', 'checks') == 2 and same('twice', 160) is True and not any('error' in x for x in enumerated('twice')), (why('twice'), same('twice', 160)))
check('a computer: the program closed for 6 s and opened: asked again, the screen as it is now', clean('closed') and count('closed', 'checks') == 2 and same('closed', 160) is True, (why('closed'), same('closed', 160)))
q = dict(re.findall(r'^PC [\d.]+ ms req (\w+): (\w* \w+)$', out['requests'], re.M))
want = dict(getconfig='01 true', interface='00 true', ifstatus='0000 true', drives='00 true', halted='0100 true', going='0000 true', text0='04030904 true', config9='09022000010100c032 true')
check('a computer: the requests every device answers', {k: q.get(k) for k in want} == want, q)
check('... those it has not: refused, and the next is answered', q.get('none') == ' false' == q.get('vendor') and q.get('after') == '0100 true' and clean('requests') and count('requests', 'pics') >= 1, (q, why('requests')))

# ---- typing
t = {w: [float(x) for x in re.findall(r'^chg %s first [\d.]+ last ([\d.]+)' % w, out[w], re.M)] for w in ('without', 'with')}
late = [b - a for a, b in zip(t['without'], t['with'])]
check('typing: a key is on the panel, its cursor in place, as soon as without it (4 ms on average, of its 60)', len(late) == len(KEYS) and sum(late) / len(late) <= 4, late)

# ---- 02.00
check('OS 02.00: the same: pictures whole, Stop', clean('200') and count('200', 'pics') >= 4 and same('200', 160) is True and bus('200') == ['on', 'off', 'end'], (why('200'), same('200', 160), bus('200')))
print('v200screenemu: passed %d of %d' % (passed, total))
