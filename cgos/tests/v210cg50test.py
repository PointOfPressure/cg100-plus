#!/usr/bin/env python3
"""V210CG50: fx-CG50 add-ins (cg50/): Casio's OS, the loader and CG100+ in the emulator, and in the storage the layer (CG50.g3a) and an
add-in made for this test (cg50/test/t50.c), that does what real ones do, one thing for each key.
    tests/v210cg50test.py [-v]       CG50_G3A=path: another layer    CU_MPM50=path: another loader
1. the loader starts it as it does the others, its screen is the fx-CG50's in the middle of this one, and it comes back;
2. calls, memory, its own files and records, the clock, the keyboard as an fx-CG50's;
3. what isn't its own: a file is asked about, CG100+'s are refused, the flash chip isn't written;
4. what goes wrong: an unknown call, a wrong address, an endless loop: a message or HOME, and the calculator goes on.
Prints 'passed N of M'."""
import os, re, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import emustore, v101emu
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
CG50 = os.path.join(HERE, '../../cg50')
WORK = os.environ.get('CG_V210_WORK', os.path.join(HERE, 'out', 'v210cg50'))
G3A = os.environ.get('CG50_G3A', os.path.join(CG50, 'build/CG50.g3a'))
T50 = os.path.join(CG50, 'build/T50.g3a')
CGOS = os.path.join(HERE, '..', 'CGOS.g3a')
MPM = os.environ.get('CU_MPM50') or next((p for p in (os.path.expanduser('~/dev/' + d) for d in ('cu-loader-v210cubin/build/cu.bin', 'cu-loader-v210cg50/build/mpm.bin'))
                                          if os.path.exists(p)), '')
VERB = '-v' in sys.argv
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))


def symbol(name):
    return int(re.search(r'^([0-9a-f]+) \w _%s$' % name, open(G3A[:-8] + 'layer.syms').read(), re.M)[1], 16)


def words(log, addr):
    """what peek=addr:N said"""
    m = re.search(r'^peek %x ((?:[0-9a-f]{2} )+)' % addr, log, re.M)
    return bytes.fromhex(m[1].replace(' ', '')) if m else b''


LOG = 0x8C160000            # t50.c's text: its variables' first, 0x08100000 to it
DIALOG = 0                  # the layer's in_dialog, once it is built
SENT = ['wait=700']


class Run:
    def __init__(self, state, name, *steps):
        self.shots = {}
        s = []
        for x in steps:
            if x.startswith('@'):
                self.shots[x[1:]] = p = os.path.join(WORK, '%s-%s.png' % (name, x[1:]))
                if os.path.exists(p): os.remove(p)
                x = 'panel=' + p
            s.append(x)
        self.log = v101emu.drv('load=' + state, *s, 'peek=%x:400' % LOG, 'peek=%x:4' % DIALOG, 'ls=*')
        self.dialog = int.from_bytes(words(self.log, DIALOG), 'big')
        self.text = words(self.log, LOG).split(b'\0')[0].decode('latin1')

    def said(self, what):
        m = re.findall(r'(?:^| )%s=([0-9A-F]+)' % what, self.text)
        return int(m[-1], 16) if m else None

    def picture(self, name): return Image.open(self.shots[name]).convert('RGB')

    def bars(self, name):
        """the add-in's own screen: its four bars, red green blue black, 384 wide from x 6, y 4 + 100"""
        im = self.picture(name)
        return [''.join('01'[c > 240] for c in im.getpixel((6 + 48 + 96 * i, 120))) for i in range(4)] == ['100', '010', '001', '000']


def main():
    need = [p for p in (CGOS, MPM or 'the loader') if not os.path.exists(p)] + v101emu.missing()
    if need: sys.exit('v210cg50test: not there: %s' % ', '.join(need))
    if 'CG50_G3A' not in os.environ: subprocess.run([os.path.join(HERE, '../../build.sh'), 'cg50'], check=True, stdout=subprocess.DEVNULL)
    global DIALOG
    DIALOG = symbol('in_dialog')
    os.makedirs(WORK, exist_ok=True)
    os.chmod(WORK, 0o700)
    v101emu.build()
    other = os.path.join(WORK, 'OTHER.TXT')
    open(other, 'w').write('yours.')
    base = emustore.after(emustore.stored(CGOS, loader=MPM), 'put=%s:CG50.g3a' % G3A, 'put=%s:T50.g3a' % T50, 'put=%s:OTHER.TXT' % other, 'wait=500')
    here = emustore.after(base, 'launch=T50.g3a', 'EXE', 'wait=900')

    def keys(*k): return [y for x in k for y in ((x, 'wait=700') if '=' not in x and x[0] != '@' else (x,))]
    menu, out = ('press=HOME', 'wait=900'), ('wait=3000', '@out', 'BACK', 'wait=2000', '@home')
    jobs = dict(
        calls=keys('1', '9', '0', '2', 'wait=2500', '@end'),
        keys=keys('XTT', 'FRAC', 'SQRT', 'POW', 'SQUARE', 'EXP', 'UP', 'DOWN', 'LEFT', 'RIGHT', 'EXE', 'BACK', *out),
        held=['press=8', 'wait=300', 'hold=XTT:600', 'wait=600'],
        dont=keys('3', 'wait=900', '@ask', 'BACK', '3', 'wait=900', '@after'),
        let=keys('3', 'wait=900', 'EXE', 'wait=1500', '3', 'wait=1500', '@after'),
        guard=keys('4', 'wait=900', '@ask', 'EXE', '@after', *menu, '3', *out, 'ls=CGOS.g3a'),
        unknown=keys('5', 'wait=900', '@ask', 'EXE', '5', '@after'),
        bad=keys('6', 'wait=900', '@ask', 'EXE', *out),
        flash=keys('DOT', 'wait=900', '@ask', 'EXE', *out),
        loop=keys('7', 'wait=900', *menu, '@ask', '3', *out, 'launch=T50.g3a', '1'),
        dma=keys('MINUS', 'wait=900', '1', '@after'),
        busy=keys('PLUS', 'wait=900', *menu, '@ask', '3', *out),
        goon=keys(*menu, '@ask', '1', 'wait=600', '@after', '1', 'wait=900'),
        keyset=keys(*menu, '2', '@ask', '2', '@swapped', 'EXE', 'wait=600', '1', 'wait=600', '@after', 'XTT', *menu, '3', *out, 'launch=T50.g3a', 'XTT', 'wait=600'),
    )
    with ThreadPoolExecutor(6) as ex:
        first = ex.submit(Run, base, 'first', 'launch=T50.g3a', '@ask', 'EXE', 'wait=900', '@after')
        lists = ex.submit(Run, base, 'list', 'launch=CG50.g3a', '@list', 'BACK', 'wait=2500', '@loader', 'RIGHT', 'wait=300', 'VARIABLE', 'wait=900', '@details')
        cg100 = ex.submit(Run, base, 'cg100', '@home', 'launch=CGOS.g3a', 'wait=2000', '@after')
        none = ex.submit(Run, emustore.after(emustore.stored(CGOS, loader=MPM), 'put=%s:T50.g3a' % T50, 'wait=500'), 'none', 'launch=T50.g3a', 'wait=900',
                         '@ask', 'EXE', *out)
        runs = dict(zip(jobs, ex.map(lambda n: Run(here, n, *jobs[n]), jobs)))
        runs.update(first=first.result(), list=lists.result(), cg100=cg100.result(), none=none.result())
    if VERB:
        for n, r in runs.items(): print('    ', n, r.dialog, r.text)
    R = runs

    def said(run, **want):
        for k, v in want.items(): check('%s: %s' % (run, k), R[run].said(k) == v, 'said %r, not %r' % (R[run].said(k), v))

    def asked(run): check(run + ': a message or menu came', R[run].picture('ask').tobytes() != plain, '')

    def home(run):                              # without the OS's busy ring, there after a file was written
        im = R[run].picture('home')
        im.paste((0, 0, 0), (366, 0, 396, 22))
        return im.tobytes()

    def left(run): check(run + ": Casio's HOME after it", home(run) == home('cg100'))
    # 1. started, shown, left
    r = R['first']
    check('first start: the keys are shown', not r.bars('ask'))
    check('its screen', r.bars('after'))
    plain = r.picture('after').tobytes()
    rim = r.picture('after')
    check('nothing of the key sheet round it', all(rim.getpixel(p) == (255, 255, 255) or sum(rim.getpixel(p)) > 730 for p in ((2, 5), (393, 5), (2, 218), (393, 218), (200, 220))))
    check('CG100+ starts from the same loader', emustore.STARTED in R['cg100'].log and R['cg100'].picture('after').tobytes() != R['cg100'].picture('home').tobytes())
    check('without CG50.g3a: a message, nothing run', 'start' not in R['none'].text and R['none'].picture('ask').tobytes() != R['none'].picture('out').tobytes())
    left('none')
    check('list: opened, left, then the loader and the details', len({R['list'].picture(p).tobytes() for p in ('list', 'loader', 'details')}) == 3)
    # 2. calls and hardware
    said('calls', heap=0, huge=0, put=0, len=0, n=5, same=1, create=0, write=6, size=6, read=6, remove=0, gone=1)
    check('calls: 500 ms are 64 ticks', 60 <= (R['calls'].said('ticks') or 0) <= 70, R['calls'].said('ticks'))
    check('calls: no question for its own file', R['calls'].bars('end'))
    got = [int(k, 16) for k in re.findall('key=([0-9A-F]+)', R['keys'].text)]
    want = [30009, 30010, 30011, 30012, 30013, 30014, 30018, 30023, 30020, 30021, 30004]
    for i, k in enumerate('F1 F2 F3 F4 F5 F6 UP DOWN LEFT RIGHT EXE'.split()): check('key ' + k, got[i:i + 1] == want[i:i + 1], got)
    said('keys', exit=1)
    left('keys')
    said('held', kiu=0x40, six=0)
    said('dma', half=0x56000010, own=2, red=0xF800, heap=0)
    said('dma', **{'not': 0})
    # 3. what isn't its own
    said('dont', other=0xFFFFFFF3)
    asked('dont')
    check('dont: not asked again', R['dont'].text.count('other=') == 2 and R['dont'].bars('after'), R['dont'].text)
    said('let', other=1, wrote=2)
    check('let: not asked again', R['let'].text.count('wrote=') == 2 and R['let'].bars('after'), R['let'].text)
    said('guard', guard=0xFFFFFFF3)
    asked('guard')
    check('guard: CG100+ still there', re.search(r'CGOS\.g3a \d+ %d' % os.path.getsize(CGOS), R['guard'].log), R['guard'].log[-200:])
    check('flash: not written', R['flash'].said('flash') == 1 and R['flash'].said('written') is None, R['flash'].text)
    # 4. what goes wrong
    asked('unknown')
    check('unknown: asked once, then it goes on', R['unknown'].text.count('unknown=0') == 2 and R['unknown'].bars('after'), R['unknown'].text)
    check('bad: stopped there', R['bad'].said('before') == 1 and R['bad'].said('bad') is None, R['bad'].text)
    for n in 'bad flash loop busy'.split():
        asked(n)
        left(n)
    said('loop', heap=0)
    said('busy', busy=1)
    asked('goon')
    said('goon', heap=0)
    check('goon: its screen again', R['goon'].picture('after').tobytes() == plain)
    asked('keyset')
    check('keyset: its screen again', R['keyset'].picture('after').tobytes() == plain)
    check('keyset: x is x now, and after the next start', R['keyset'].said('key') not in (None, 30009), R['keyset'].text)


if __name__ == '__main__':
    main()
    print('passed %d of %d' % (passed, total))
