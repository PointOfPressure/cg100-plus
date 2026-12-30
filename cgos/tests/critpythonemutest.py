#!/usr/bin/env python3
"""CRITPYTHONFIX: what a script does to the keys of the calculator, in the emulator (REPORT-critpythonfix.md): the real CGOS.g3a,
its keys held for a tap's length. The simulator has no interrupts and no flash that takes time, so none of this shows there.

1. stop   one tap of AC in a loop of Casio's slowest steps (a sort, a sort by key, files written, read and listed) and in quick
          ones (nothing, print, the turtle): within a second and a bit the script is over, with KeyboardInterrupt, its line and
          the prompt, and nothing else has happened (no "Delete All?"). A file being written is the old one or the new one, whole
2. long   a script whose steps take many seconds goes on: "CG100+ is not answering" never comes, and AC stops it
3. kept   a reset while a script runs loses nothing of before it
4. on     SHIFT AC with the storage full, ON soon after: the screen comes back at that ON
    critpythonemutest.py [-v] [part ...]        CG_G3A=PATH: another build (its parts beside it)"""
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
os.environ.setdefault('CG_V200ANIM_WORK', os.path.join(HERE, 'out', 'critpythonemu'))
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
import emustore
import scratch
import v200animemu as A
V = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['stop', 'long', 'kept', 'on']
G3A = os.environ.get('CG_G3A', A.E.NORMAL)
TMP = tempfile.mkdtemp(prefix='critpy-')
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:400]), flush=True)


def tap(k, ms=100, after=600): return ['down=' + k, 'wait=%d' % ms, 'up=' + k, 'wait=%d' % after]


def started(files=()):
    """HOME, with these files in storage: a state that is kept"""
    return emustore.after(emustore.stored(G3A), *['put=%s:%s' % x for x in files], 'launch=CGOS.g3a', 'wait=2000', *A.E.TOUR_PAGE, *A.E.START_SWITCH, 'OK', 'wait=3000', say=[emustore.STARTED])


def script(name, text):
    f = os.path.join(TMP, name + '.py')
    open(f, 'w').write(text)
    return f, 'a.py'


def run(name, text, *steps, files=(), wait=3000):
    """from HOME: Python, TOOLS Open the only script, TOOLS Run; then the steps"""
    return A.drv('load=' + started([script(name, text), *files]), *tap('POW', after=1000), *tap('TOOLS'), *tap('2'), *tap('2'), *tap('1', after=1500),
                 *tap('TOOLS'), *tap('4', after=wait), *steps)


def shot(name): return os.path.join(TMP, name + '.png')
def pic(f): return np.asarray(Image.open(f).convert('L')).astype(int)


def stopped(f, ref):
    """the picture ends as the reference does: a red line (the file and line; print's last 1 may stand before it),
    KeyboardInterrupt and the prompt, and under them nothing, no box either"""
    a, b, c = pic(f) < 128, pic(ref) < 128, np.asarray(Image.open(f).convert('RGB')).astype(int)
    for y in range(41, 160):                    # (the prompt's line has a cursor that blinks: only >>> is compared)
        if (a[y:y + 18, :180] == b[95:113, :180]).all() and (a[y + 18:y + 36, :24] == b[113:131, :24]).all():
            return ((c[y - 18:y, :, 0] > 180) & (c[y - 18:y, :, 1] < 80)).sum() > 300 and not a[y + 38:195, 30:350].any() and not a[y + 18:y + 36, 40:350].any()
    return False


LOOPS = {
    'nothing': 'n=0\nwhile True: n+=1\n',
    'print': 'n=0\nwhile True: print(1)\n',
    'sort': 'l=[(i*7919)%30011 for i in range(20000)]\nwhile True: sorted(l)\n',
    'sort by key': 'l=[(i*7919)%30011 for i in range(20000)]\nwhile True: sorted(l,key=abs)\n',
    'files written': 'b="x"*1000\nwhile True: open("f.bin","w").write(b)\n',
    'a big file': 'b="x"*200000\nwhile True: open("f.bin","w").write(b)\n',
    'files read': 'n=0\nwhile True: open("big.txt").read()\n',
    'listdir': 'import os\nwhile True: os.listdir()\n',
    'turtle': 'from turtle import *\nwhile True: forward(9);left(50)\n',
}


def stop():
    big = os.path.join(TMP, 'big.txt')
    open(big, 'w').write('line of text\n' * 4000)
    more = {'files read': [(big, 'big.txt')]}
    on = A.sym('script_on')
    one = [(n, ms, at) for n in LOOPS for ms in (30, 100, 200) for at in ((3000, 3370) if n == 'a big file' else (3000,))] + [(n, 1500, 3000) for n in ('nothing', 'print', 'a big file')]

    # (a big file: AC ends the script at once, then what it had written to the file it left open is saved: 200,000 letters, 1.5 s)
    most = lambda n: 2500 if n == 'a big file' else 1200

    def go(j):
        n, ms, at = j
        f = shot('stop-%s-%d-%d' % (n.replace(' ', '_'), ms, at))
        o = run('s%d' % list(LOOPS).index(n), LOOPS[n], 'down=AC', 'wait=%d' % ms, 'up=AC', 'wait=%d' % max(most(n) - ms, 300), 'peek=%x:1' % on, 'wait=300', 'shot=' + f, files=more.get(n, ()), wait=at)
        p = [l.split()[2] for l in o.split('\n') if l.startswith('peek')]
        return n, ms, at, p == ['00'], f
    r = list(ThreadPoolExecutor(8).map(go, one))
    ref = r[1][4]
    im = np.asarray(Image.open(ref).convert('RGB')).astype(int)
    red = (im[77:113, :, 0] > 180) & (im[77:113, :, 1] < 80)
    check('stop: the reference: two red lines over a prompt', red[:18].sum() > 100 and red[18:].sum() > 100, ref)
    for n, ms, at, over, f in r:
        check('stop: %s, AC for %d ms: over within %.1f s' % (n, ms, most(n) / 1000), over, f)
        check('stop: %s, AC for %d ms: KeyboardInterrupt, the prompt, no more' % (n, ms), stopped(f, ref), f)
    # the file being written when AC comes: the same script, run again, looks at it: 100000 of one letter
    T = 'import os\nif "n.txt" in os.listdir():\n b=open("f.bin").read()\n print("whole" if len(b)==100000 and len(set(b))==1 and not [n for n in os.listdir() if n[-4:]==".cgt"] else (len(b),len(set(b)),os.listdir()))\nelse:\n open("n.txt","w").write("1")\n i=0\n while True:\n  i+=1\n  open("f.bin","w").write(chr(65+i%26)*100000)\n'

    def whole(at):
        f = shot('whole%d' % at)
        run('whole', T, *tap('AC', after=1500), *tap('NEXTTAB', after=800), *tap('TOOLS'), *tap('4', after=6000), 'shot=' + f, wait=at)
        return f
    f = list(ThreadPoolExecutor(8).map(whole, range(4000, 5600, 200)))
    k = run('says', 'print("whole")\n', 'shot=' + shot('says'))
    want = pic(shot('says'))[77:95, :60] < 128
    for x in f:
        a = pic(x) < 128
        check('stop: the file it was writing is whole: ' + os.path.basename(x)[5:9], any((a[y:y + 18, :60] == want).all() for y in range(59, 180)), x)


def long():
    T = 'l=list(range(60000))\nwhile True: l.sort(key=lambda v:-v); l.reverse()\n'
    f, g = shot('long'), shot('long-ac')
    on = A.sym('script_on')
    o = run('long', T, 'wait=45000', 'peek=%x:1' % on, 'shot=' + f, *tap('AC', after=1400), 'peek=%x:1' % on, 'shot=' + g)
    p = [l.split()[2] for l in o.split('\n') if l.startswith('peek')]
    check('long: 45 s into sorts of seconds the script still runs', p[:1] == ['01'], p)
    a = pic(f)
    check('long: no message over it', (a[80:190, 20:360] > 200).all(), f)
    check('long: AC stops it', p[1:] == ['00'], p)


def kept():
    """a script saves what is still to be saved (the tour seen, the history) a few seconds after the last key, as an idle screen does: with
    the calculator reset under it, CG100+ starts at HOME and not in the tour"""
    fl, f, g = os.path.join(TMP, 'kept.bin'), shot('home'), shot('kept')
    run('kept', 'l=[1]*20000\nwhile True: l.sort()\n', 'wait=9000', 'saveflash=' + fl)
    A.drv('load=' + started(), 'wait=500', 'shot=' + f)
    subprocess.run([A.WORK + '/drv', fl, 'boot', 'wait=1500', 'launch=CGOS.g3a', 'wait=4000', 'shot=' + g], capture_output=True, timeout=1800, cwd=A.WORK)
    check('kept: after a reset in a script HOME, not the tour', os.path.exists(g) and (pic(g)[30:] == pic(f)[30:]).all(), (f, g))


def on():
    room = [(os.path.join(TMP, 'f%d.bin' % i), 'f%d.bin' % i) for i in range(int(os.environ.get('CG_ROOM', 44)))]
    for p, _ in room: open(p, 'wb').write(b'x' * 200000)
    T = 'i=0\ntry:\n  while True:\n    open("g%d.bin"%i,"w").write("x"*60000)\n    i+=1\nexcept OSError as e: print(i,e)\n'
    st = os.path.join(TMP, 'full.st')
    f = shot('full')
    run('full', T, 'wait=45000', 'shot=' + f, 'save=' + st, files=room)
    check('on: the storage is full', (pic(f)[77:93, 0:100] < 128).any(), f)

    def go(ms):
        g = shot('on%d' % ms)
        A.drv('load=' + st, 'wait=300', *tap('1', 100, 200), *tap('OK', 100, 600), *tap('SHIFT', 100, 300), *tap('AC', 100, ms), *tap('ON', 100, 3000), 'shot=' + g)
        return ms, pic(g).max() > 100, g
    for ms, ok, g in ThreadPoolExecutor(8).map(go, ONS): check('on: ON %d ms after SHIFT AC brings the screen back' % ms, ok, g)


ONS = [int(x) for x in os.environ.get('CG_ONS', '300 600 2000 3000 4000 5000 6000 8000').split()]
if A.missing():
    print('needs: %s' % A.missing())
    print('critpythonemutest: passed 0 of 1')
    sys.exit(1)
A.build()
with ThreadPoolExecutor(4) as ex:
    for r in [ex.submit({'stop': stop, 'long': long, 'kept': kept, 'on': on}[p]) for p in PARTS]: r.result()
print('critpythonemutest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
