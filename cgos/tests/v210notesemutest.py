#!/usr/bin/env python3
"""V210NOTES: the subjects' notes on the calculator build in cgemu: their part and their files are found, a topic is the same picture as in the
simulator, a drawing moves, the search finds them, a damaged file gives a message; and the times: HOME and a search with the files there and
without. (cgemu has no caches or bus waits: a real calculator is some 2 times slower.)
    python3 tests/v210notesemutest.py [-v]"""
import contextlib, io, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['CG_V200ANIM_WORK'] = os.path.join(os.environ.get('CG_V200ANIM_WORK') or os.path.join(HERE, 'out'), 'notesemu')
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import v200animemu as A
import notes
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))


need = A.missing()
if need: print('needs: %s' % need); sys.exit(1)
A.build()
D = A.WORK + '/packs'
os.makedirs(D, exist_ok=True)
X = A.WORK + '/more/physics'                              # (V210TYPESET: three pages of twelve formulas each, drawn small and full size)
os.makedirs(X, exist_ok=True)
SMALL = 'Then $x=-b/(2a)$ and $∫_0^2 3x^2 dx$ with $√(l/g)$ is it.'
open(X + '/zz.md', 'w', encoding='utf-8').write('ref: 3.99.1\ngroup: Further mechanics\n\n# Zebra Formulas\n\n' + (SMALL + '\n') * 12)
with contextlib.redirect_stdout(io.StringIO()): notes.build(D, [os.path.join(HERE, '..', 'notes'), A.WORK + '/more'], False)
for f in os.listdir(D):                                 # (physics alone, in the simulator as on the calculator)
    if f.startswith('.CGN') and f != '.CGNPHYS.CGP': os.remove(D + '/' + f)
P = D + '/.CGNPHYS.CGP'
b = bytearray(open(P, 'rb').read())
body = int.from_bytes(b[128 + 16:128 + 20], 'big')        # (every block of the texts has a wrong byte: which one a topic is in depends on how long the notes are)
for i in range(len(b) - 9, len(b) - body, -4096): b[i] ^= 0x41
open(D + '/bad.cgp', 'wb').write(b)
os.makedirs(D + '/bad', exist_ok=True)
open(D + '/bad/.CGNPHYS.CGP', 'wb').write(b)
open(D + '/s.txt', 'w').write('CG100+ subjects 1\nmaths=aqa\nphysics\n')
OPTS = {'full': 1, 'CASHOME': 1, 'STARTANIM': 0, 'MENUANIM': 0}
SUBJ = ((D + '/s.txt', 'CGSUBJ.TXT'),)
none, there, bad = [A.installed(n, OPTS, files=SUBJ + f) for n, f in (('none', ()), ('there', ((P, '.CGNPHYS.CGP'),)), ('bad', ((D + '/bad.cgp', '.CGNPHYS.CGP'),)))]
LET = dict(zip('abcdefghijklmnopqrstuvwxyz ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
T = lambda w: ' '.join(LET[c] for c in w)
keys = lambda s, w=700: [x for k in s.split() for x in ('press=' + k, 'wait=%d' % w)]
FRAMES = ['%x' % A.sym(n) for n in ('__wrap_dupdate'.lstrip('_'), 'os_update_rows')]


def run(name, state, before, key, wait=2500, w=700):
    """key after before: the ms until its last frame, the picture then"""
    p = '%s/%s.png' % (A.WORK, name)
    o = A.drv('load=' + state, *keys(before, w), 'slice=1', *['bpt=%s:200' % f for f in FRAMES], 't0', 'down=' + key, 'wait=60', 'up=' + key, 'wait=%d' % wait, 'shot=' + p)
    t = [t for _, t in A.hits(('\n' + o)[('\n' + o).rfind('\nt0\n'):], *FRAMES) if t < wait]
    return t[0] if t else 0, None if 'FAULT' in o or not os.path.exists(p) else Image.open(p).convert('RGB'), o


def sim(*k, d=D, **more):
    e = {n: v for n, v in os.environ.items() if not n.startswith('SIM_')}
    r = subprocess.run([notes.SIM, *' '.join(k).split()], env=dict(e, SIM_APP='os', SIM_NOTES=d, SIM_SUBJ='maths=aqa,physics', SIM_FULL='1', **more), capture_output=True, timeout=120)
    return Image.open(io.BytesIO(r.stdout)).convert('RGB')


def same(a, b, y0=23, y1=216):                           # below the title and its last row: the bar is see-through. (the driver's shot is the OS's part of the panel, 384 x 216)
    cut = lambda i: i.crop((6, y0, 390, y1) if i.width == 396 else (0, y0, 384, y1)).tobytes()
    return a is not None and cut(a) == cut(b)


S = 'SHIFT CATALOG '
W = 'resonance'
jobs = dict(open=(there, S + T('simple harmonic') + ' DOWN', 'EXE', 4000), fig=(there, S + T('simple harmonic') + ' DOWN' + ' EXE', 'PGDOWN'), next=(there, S + T('simple harmonic') + ' DOWN' + ' EXE PGDOWN PGDOWN', 'PGDOWN'),
            moving=(there, S + T('simple harmonic') + ' DOWN' + ' EXE PGDOWN', 'PGDOWN'),
            twelve=(there, S + T('zebra formulas') + ' EXE', 'PGDOWN'),
            bad=(bad, S + T('simple harmonic') + ' DOWN', 'EXE'), home0=(none, 'RIGHT', 'RIGHT'), home1=(there, 'RIGHT', 'RIGHT'),
            icon=(there, 'LEFT', 'EXE'),
            **{'%s%d' % (n, i): (s, S + T(W[:i]), LET[W[i]]) for n, s in (('none', none), ('there', there)) for i in range(len(W))})
with ThreadPoolExecutor(6) as pool: R = dict(zip(jobs, pool.map(lambda n: run(n, *jobs[n]), jobs)))
check('a topic opens in 250 ms', 0 < R['open'][0] < 250, '%.0f ms %s' % (R['open'][0], R['open'][2][-200:] if not R['open'][0] else ''))
for n, more in (('open', ''), ('next', ' PGDOWN PGDOWN PGDOWN')):   # (V210TEX: the drawing is on the page before)
    check('... as in the simulator: ' + n, same(R[n][1], sim('CATALOG', T('simple harmonic'), 'DOWN EXE', more)), '%s/%s.png' % (A.WORK, n))
s = sim('CATALOG', T('simple harmonic'), 'DOWN EXE PGDOWN')      # (V210TYPESET: the page stops at the whole drawing, so its clock runs here; the simulator's stands)
check('... as in the simulator: fig, what stands still; the rest moves', same(R['fig'][1], s, 165) and not same(R['fig'][1], s, 22, 150), '%s/fig.png' % A.WORK)
top = R['moving'][1] and R['moving'][1].convert('L').crop((0, 0, 384, 23))       # (Hide on Scroll: white but for the page's words. The drawing is sent in blocks of 8 rows that begin in the bar's)
check('the bar stays gone while a drawing moves', top and max(sum(top.getpixel((x, y)) < 128 for x in range(384)) for y in range(23)) < 192, '%s/moving.png' % A.WORK)
check('a page on in 100 ms', 0 < R['next'][0] < 100 and 0 < R['fig'][0] < 100, '%.0f %.0f ms' % (R['next'][0], R['fig'][0]))
check('a page of twelve formulas: as in the simulator', same(R['twelve'][1], sim('CATALOG', T('zebra formulas'), 'EXE PGDOWN')), '%s/twelve.png' % A.WORK)
check('... in 100 ms', 0 < R['twelve'][0] < 100, '%.0f ms' % R['twelve'][0])
check('a damaged file: a message, as in the simulator', not same(R['bad'][1], R['open'][1]) and same(R['bad'][1], sim('CATALOG', T('simple harmonic'), 'DOWN EXE', d=D + '/bad')), '%s/bad.png' % A.WORK)
check('Notes on HOME opens: as in the simulator', same(R['icon'][1], sim('LEFT EXE')) and 0 < R['icon'][0] < 250, '%.0f ms %s/icon.png' % (R['icon'][0], A.WORK))
check('HOME is as fast', abs(R['home1'][0] - R['home0'][0]) < 5, '%.0f ms, without %.0f' % (R['home1'][0], R['home0'][0]))
a, b = [[R['%s%d' % (n, i)][0] for i in range(len(W))] for n in ('there', 'none')]
check('a letter in HOME\'s search: at most 15 ms more', all(x and y and x - y < 15 for x, y in zip(a, b)), '%s, without %s' % ([round(x) for x in a], [round(x) for x in b]))
print('v210notesemutest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
