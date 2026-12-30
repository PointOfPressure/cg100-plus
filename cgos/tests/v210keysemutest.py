#!/usr/bin/env python3
r"""V210KEYS: System > CG100+ > Shortcut Keys on Casio's own OS 02.20 in the emulator, with the image and the loader that know them.

  - as it comes: TOOLS on Casio's HOME is the add-in menu, CATALOG and VARIABLE do nothing there, as on Casio's own
  - TOOLS Key CG100+: a tap opens it at once, held it is the menu; Extra Key: CATALOG or VARIABLE do what TOOLS does, the other one nothing
  - Exit Key and Exit CG100+: Casio's HOME, whichever way CG100+ was opened (the menu, the key, ON, a cold start), held on or not; the next
    key is HOME's and does what it does; 24 times in and out: the OS's memory is as it was
  - an off, a cold start: the keys stay; DEL held at ON: Casio's HOME
  - a damaged CUKEYS.BIN, one that names nothing or a cut add-in: the menu
  - this CG100+ with the loader and the image from before: the rows that can't work aren't there, TOOLS is the menu, leaving works
Needs ~/dev/cu-loader-v210cubin built (CU_KEYS) and the one before it (CU_V200, tests/v200boottest.py). PRIVATE: the flash stays out of the repo.
    python3 tests/v210keysemutest.py [-v]"""
import os, re, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
W = os.environ['CG_V200_WORK'] = os.environ.get('CG_V210KEYS_WORK', os.path.join(HERE, 'out', 'v210keysemu'))
import emustore
import v101emu as E
import v200boottest as B
V = '-v' in sys.argv
CU = os.environ.get('CU_KEYS', os.path.expanduser('~/dev/cu-loader-v210cubin'))
IMG, MPM = CU + '/build/os-2.20-cu-876.bin', CU + '/build/cu.bin'
G3A = os.path.abspath(E.NORMAL)
ALL = 96                                                    # (the number of checks, for a run without the files)
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('ok   ' + name if ok else 'FAIL %s %s' % (name, str(why)[-400:]))


LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def K(keys, ms=300): return [x for k in keys.split() for x in ('press=' + k, 'wait=%d' % ms)]
PAGE = K('CATALOG', 900) + K(' '.join(LET[c] for c in 'KEYBIND'), 250) + ['wait=600'] + K('EXE', 1200)
def pick(n): return K('EXE', 700) + K('DOWN ' * n) + K('EXE', 700)
def choose(*n): return PAGE + pick(n[0]) + K('DOWN') + pick(n[1]) + K('DOWN') + pick(n[2]) + K('HOME', 3000)
LEAVE = K('TOOLS', 800) + K('EXE', 5000)                     # Exit CG100+ in HOME's TOOLS
OUT = K('SHIFT') + K('HOME', 4000)                          # the Exit Key
IN = K('TOOLS', 4000)


def go(name, flash, state, steps):
    """'@x' in the steps is a picture: ({x: its pixels}, the log)"""
    at = lambda s: '%s/%s-%s.png' % (W, name, s)
    names = [s[1:] for s in steps if s.startswith('@')]
    for n in names:
        if os.path.exists(at(n)): os.remove(at(n))
    o = B.drv(flash, *(['load=' + state] if state else ['cold', 'wait=7000']), *['shot=' + at(s[1:]) if s.startswith('@') else s for s in steps])
    return {n: np.asarray(Image.open(at(n)).convert('RGB')) if os.path.exists(at(n)) else np.zeros((1, 1, 3)) for n in names}, o


def main():
    miss = [p for p in E.missing() + [IMG, MPM, B.IMG, B.IMG1, B.MPM, G3A] if not os.path.exists(p)]
    if miss:
        print('not run: missing', *miss); print('v210keysemutest: passed 0 of %d' % ALL); return 1
    B.build()
    new, old = B.to_image(E.FLASH, IMG, B.IMG1, W + '/new.flash'), B.to_image(E.FLASH, B.IMG, B.IMG1, W + '/old.flash')
    pool = ThreadPoolExecutor(int(os.environ.get('CG_V200_JOBS', '6')))
    T = {k: pool.submit(emustore.toured, G3A, t, m, f) for k, t, m, f in (('off', E.TOUR_START_OFF, MPM, new), ('on', E.TOUR_START_ON, MPM, new),
         ('oldloader', E.TOUR_START_OFF, B.MPM, new), ('oldimage', E.TOUR_START_OFF, MPM, old), ('oldboth', E.TOUR_START_OFF, B.MPM, old))}
    T = {k: v.result() for k, v in T.items()}
    # TOOLS Key, Extra Key, Exit Key: Casio's HOME, left by Exit CG100+
    SET = {'plain': ('off', None), 'cat': ('off', (1, 1, 1)), 'var': ('off', (0, 2, 2)), 'tools': ('off', (1, 0, 1)), 'on': ('on', (1, 1, 1))}
    S = {k: pool.submit(emustore.after, T[t], *(choose(*n) if n else []), *LEAVE, flash=new) for k, (t, n) in SET.items()}
    S = {k: v.result() for k, v in S.items()}
    J = {}
    def job(name, st, *steps, flash=new): J[name] = pool.submit(go, name, flash, S.get(st, st), [x for s in steps for x in ([s] if isinstance(s, str) else s)])
    job('ref', 'plain', '@casio', K('RIGHT', 800), '@right', K('LEFT', 800), K('CATALOG', 2500), '@catalog', K('VARIABLE', 2500), '@variable', K('TOOLS', 2500), '@menu', K('HOME', 2500), '@back')
    job('page', T['off'], '@cg', PAGE, '@page')
    # cat: TOOLS and CATALOG open it at once; held, the menu; VARIABLE nothing
    job('cat', 'cat', '@casio', IN, '@tools', OUT, '@out1', K('CATALOG', 4000), '@catalog', OUT, '@out2', K('VARIABLE', 2500), '@variable',
        'hold=TOOLS:2500', 'wait=1500', '@held', K('HOME', 2500), '@heldout', 'hold=CATALOG:2500', 'wait=1500', '@cheld', K('HOME', 2500), 'hold=CATALOG:350', 'wait=4000', '@short')
    job('var', 'var', K('CATALOG', 2500), '@catalog', K('VARIABLE', 2500), '@variable', K('HOME', 2500), K('TOOLS', 2500), '@tools', K('EXE', 4000), '@open', K('1 1 PLUS 1'),
        OUT, '@notshift', K('1', 1500), K('ALPHA'), K('HOME', 4000), '@out', K('RIGHT', 800), '@right')
    job('tools', 'tools', K('CATALOG', 2500), '@catalog', IN, '@tools', LEAVE, '@left', K('RIGHT', 800), '@right')
    # the Exit Key held on, from an app opened by each way in; the next key is Casio's
    job('held', 'cat', IN, K('1 1 PLUS 1'), K('SHIFT'), 'hold=HOME:2500', 'wait=3500', '@out', K('RIGHT', 800), '@right', K('EXE', 2500), '@equation')
    job('deep', 'cat', IN, K('1', 1500), K('CATALOG', 1200), OUT, '@out', K('RIGHT', 800), '@right')
    job('normal', 'plain', K('RIGHT', 800), K('EXE', 2500), '@equation')
    job('menu', 'cat', 'hold=TOOLS:2500', 'wait=1500', K('EXE', 4000), '@open', K('1 1 PLUS 1'), OUT, '@out', K('RIGHT', 800), '@right')
    # ON straight into CG100+, a short off and a cold start
    job('on', 'on', IN, 'SHIFT', 'press=AC', 'wait=5000', 'press=ON', 'wait=4000', '@on', K('1 1 PLUS 1'), OUT, '@out', K('RIGHT', 800), '@right', K('LEFT', 800), IN, '@again', OUT,
        'SHIFT', 'press=AC', 'wait=5000', 'saveflash=%s/on.flash' % W)
    M = ['dump=8c000000:160000:%s/ram-%%d.bin' % W]
    ROUND = IN + K('1', 1500) + OUT
    job('rounds', 'cat', *[ROUND + ([M[0] % n] if n in (4, 14, 24) else []) for n in range(1, 25)], '@out', K('RIGHT', 800), '@right', K('LEFT', 800), IN, '@in')
    # damaged files
    def f(name, b): return B.put('%s/%s.bin' % (W, name), b)
    good = b'CUKEYS01AC' + b'CGOS.g3a'.ljust(22, b'\0')
    cut = open(G3A, 'rb').read()[:900000]
    for n, b in (('short', good[:31]), ('long', good + b'\0'), ('word', b'CUKEYS02' + good[8:]), ('letter', b'CUKEYS01XC' + good[10:]), ('unended', good[:10] + b'A' * 22), ('names nothing', good[:10] + b'NO.g3a'.ljust(22, b'\0'))):
        job('bad ' + n, 'cat', 'put=%s:CUKEYS.BIN' % f('bad-' + n.replace(' ', '-'), b), 'wait=500', K('CATALOG', 2500), '@catalog', K('HOME', 2000), K('TOOLS', 2500), '@tools')
    job('bad cut', 'cat', 'put=%s:CGOS.g3a' % f('cut', cut), 'wait=500', K('TOOLS', 3000), '@tools', K('HOME', 2000), '@back')
    # with what came before
    for n, fl in (('oldloader', new), ('oldimage', old), ('oldboth', old)):
        job(n, T[n], PAGE, '@page', K('HOME', 2500), LEAVE, '@left', K('HOME', 2500), '@casio', 'put=%s:CUKEYS.BIN' % f('good', good), 'wait=500', K('CATALOG', 2500), '@catalog',
            K('TOOLS', 4000), '@tools', flash=fl)
    R = {k: v.result() for k, v in J.items()}
    # from the flash the 'on' run left: a cold start, then out; DEL held
    J.clear()
    job('cold', None, '@cg', OUT, '@out', K('RIGHT', 800), '@right', K('LEFT', 800), IN, '@in', flash=W + '/on.flash')
    J['del'] = pool.submit(B.drv, W + '/on.flash', 'cold', 'down=DEL', 'wait=6000', 'up=DEL', 'wait=1000', 'shot=%s/del-x.png' % W)
    R['cold'] = J['cold'].result()
    dlog = J['del'].result()
    ref = {'casio': R['ref'][0]['casio'], 'right': R['ref'][0]['right'], 'menu': R['ref'][0]['menu'], 'cg': R['page'][0]['cg'], 'equation': R['normal'][0]['equation']}

    def is_(run, shot, what, text):
        a, b = R[run][0][shot], ref[what]
        check(text, a.shape == b.shape and (a == b).all(), '%s-%s is not %s (%s)' % (run, shot, what, [k for k, r in ref.items() if r.shape == a.shape and (a == r).all()]))
    check('the pictures compared with are five different ones', len({v.tobytes() for v in ref.values()}) == 5 and all(v.size > 100000 for v in ref.values()))
    for k, (_, o) in R.items(): check(k + ': no fault', 'FAULT' not in o and 'fault' not in o, o)
    for s in ('catalog', 'variable', 'back'): is_('ref', s, 'casio', 'as it comes: %s: Casio\'s HOME' % s)
    for s, w, t in (('casio', 'casio', 'left: Casio\'s HOME'), ('tools', 'cg', 'TOOLS opens CG100+'), ('out1', 'casio', 'SHIFT HOME: Casio\'s HOME'), ('catalog', 'cg', 'CATALOG opens CG100+, no search'),
                    ('out2', 'casio', 'SHIFT HOME again'), ('variable', 'casio', 'VARIABLE does nothing'), ('held', 'menu', 'TOOLS held: the menu'), ('heldout', 'casio', 'HOME in it'),
                    ('cheld', 'menu', 'CATALOG held: the menu'), ('short', 'cg', 'CATALOG a third of a second: CG100+')): is_('cat', s, w, 'both CG100+ and CATALOG: ' + t)
    for s, w, t in (('catalog', 'casio', 'CATALOG does nothing'), ('variable', 'menu', 'VARIABLE: the menu'), ('tools', 'menu', 'TOOLS too'), ('open', 'cg', 'CG100+ from it'), ('notshift', 'cg', 'SHIFT HOME is CG100+\'s HOME'),
                    ('out', 'casio', 'ALPHA HOME: Casio\'s HOME'), ('right', 'right', 'the next key is Casio\'s')): is_('var', s, w, 'menu and VARIABLE: ' + t)
    for s, w, t in (('catalog', 'casio', 'CATALOG does nothing'), ('tools', 'cg', 'TOOLS opens CG100+'), ('left', 'casio', 'Exit CG100+: Casio\'s HOME'), ('right', 'right', 'the next key is Casio\'s')): is_('tools', s, w, 'TOOLS alone: ' + t)
    for r in ('held', 'deep', 'menu', 'on', 'rounds', 'cold'):
        is_(r, 'out', 'casio', r + ': SHIFT HOME: Casio\'s HOME')
        is_(r, 'right', 'right', r + ': the next key is Casio\'s')
    is_('held', 'equation', 'equation', 'held: Casio\'s Equation opens')
    for r, s in (('menu', 'open'), ('on', 'on'), ('on', 'again'), ('rounds', 'in'), ('cold', 'cg'), ('cold', 'in')): is_(r, s, 'cg', '%s: CG100+ (%s)' % (r, s))
    ram = [np.frombuffer(open('%s/ram-%d.bin' % (W, n), 'rb').read(), '>u4') for n in (4, 14, 24)]
    # (Not the OS's flash buffer, 512 bytes at 8C0B281C: it holds the sector of the OS's own wear counters, or nothing when that is in the other buffer.)
    # Nor its four sectors of the storage at 8C0ECFBC (what was read last: the folder's names, the FAT): HOME opens Casio's apps ahead, so which ones those are changes.
    d = [np.array([w for w in np.nonzero(ram[i] != ram[i + 1])[0] if not 0xB281C <= 4 * w < 0xB2A1C and not 0xECFBC <= 4 * w < 0xED7EC], int) for i in (0, 1)]
    if V: print('    words of the OS\'s RAM that changed in ten rounds:', *[len(x) for x in d], ['%x' % (0x8C000000 + 4 * i) for i in d[1][:60]])
    check('rounds: the OS\'s memory is as it was', len(ram[0]) == 0x160000 // 4 and max(map(len, d)) < 120, [len(x) for x in d])
    for r in [k for k in R if k.startswith('bad ')]:
        is_(r, 'tools', 'menu', r + ': TOOLS is the menu')
        if 'catalog' in R[r][0]: is_(r, 'catalog', 'menu' if 'names' in r else 'casio', r + ': CATALOG')
    is_('bad cut', 'back', 'casio', 'bad cut: out of it')
    p = W + '/del-x.png'
    a = np.asarray(Image.open(p).convert('RGB'))
    check('DEL held at ON: Casio\'s HOME', a.shape == ref['casio'].shape and (a == ref['casio']).all(), dlog)
    page = R['page'][0]['page']
    for n, k in (('oldloader', 1), ('oldimage', 2), ('oldboth', 1)):
        check(n + ': the page is another one, without what can\'t work', (R[n][0]['page'] != page).any() and R[n][0]['page'].std() > 5)
        is_(n, 'casio', 'casio', n + ': left, then Casio\'s HOME')
        is_(n, 'catalog', 'casio', n + ': CATALOG does nothing')
        is_(n, 'tools', 'cg' if n == 'oldimage' else 'menu', n + ': TOOLS')
    is_('oldimage', 'left', 'casio', 'oldimage: Exit CG100+: Casio\'s HOME')
    is_('oldboth', 'left', 'menu', 'oldboth: Exit CG100+: the menu, as before')
    print('v210keysemutest: passed %d of %d' % (passed, total))
    return passed != total


if __name__ == '__main__':
    sys.exit(main())
