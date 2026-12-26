#!/usr/bin/env python3
"""V200EQFAST: Equation rows are quick and not a dot of them has changed; the loading bar (REPORT-v200eqfast.md). The simulator.

1. pictures  equations and inequalities of all kinds, in five windows, Degree and Radian, Smooth and Casio lines, moved and zoomed,
             some in Full Screen: v200eqfast_ref.txt has each picture's number, made by CG100+ as it was before
2. settle    a slow calculator's quick frames (SIM_GTSLOW): the picture they come to rest at is the one drawn at once
3. bar       every kind of work that has the loading bar, slowed down (SIM_LOOKUS): it comes after 100 ms, only grows, ends full
4. nobar     quick work, the + off, a work AC stops: none, or gone with it; the picture is the same with it and without
    python3 tests/v200eqfasttest.py [-v] [part ...]        --record SIM: the pictures of that simulator are the reference
Prints 'passed N of M'."""
import os, re, shutil, subprocess, sys, tempfile, zlib
import scratch
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
RECORD = sys.argv[sys.argv.index('--record') + 1] if '--record' in sys.argv else None
PARTS = [a for a in sys.argv[1:] if a in ('pictures', 'settle', 'bar', 'nobar')] or ['pictures', 'settle', 'bar', 'nobar']
SIM = RECORD or os.environ.get('SIM', '../sim/build/sim')
REF = 'v200eqfast_ref.txt'
passed = total = 0
TMP = tempfile.mkdtemp(prefix='v200eqfast-')


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:400]))


def run(keys, **kw):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update({k: str(v) for k, v in kw.items()})
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=600)
    return p.stdout if p.returncode == 0 else b'rc %d' % p.returncode, p.stderr.decode('latin1')


SYM = 'CATALOG UP EXE UP EXE' + ' DOWN' * 5
KEY = {'x': 'XTT', 'y': 'ALPHA MINUS', '=': 'SHIFT LPAR', '<': SYM + ' EXE', '>': SYM + ' DOWN EXE', '{': SYM + ' DOWN DOWN EXE', '}': SYM + ' DOWN DOWN DOWN EXE',
       '+': 'PLUS', '-': 'MINUS', '(': 'LPAR', ')': 'RPAR', '"': 'SQUARE', '.': 'DOT', 's': 'SIN', 'c': 'COS', 't': 'TAN', 'l': 'SHIFT EXP', 'q': 'SQRT', '^': 'POW',
       '~': 'RIGHT', '_': 'DOWN', '|': 'EXE', 'f': 'FRAC'}
def typed(s): return ' '.join(KEY.get(c, c) for c in s)


# s c t l: sin( cos( tan( ln(; ": squared; { }: at most, at least; ~ RIGHT (out of a power, a root), _ DOWN (a fraction's bottom), |: the next row
ROWS = ['cx)"=sx)"', 'cx)"=sy)"', 'x"+y"=9', 'c2x)=0', 'xy=4', 'y"=x^3~-x', 'sx)=cy)', '(x-y)"=0', 'y"=x"(x+1)', 'y-tx)=0', 'y-f1_x~=0', 'x"+y"=0', '(x"+y"-4)"=0',
        'lx)=y"', 'lx)+ly)=1', 'sxy)=0', 'x^y~=y^x~', 'x^y~=2', 'qx~+qy~=2', 'qx"+y"~=3', 'x^3~=y"', 'tx)=ty)', 'tx)"=1', 'xy(x+y-1)=0', '(x"+y"-1)(x-2)=0', '(x"+y")"=9(x"-y")',
        'x=3', 'sx)=0.5', 'cx)"+0.001=0', 'y"=4', 'x"-y"=1', 'fx_y~=2', 'f1_x~+f1_y~=1', 'x^3~+y^3~=6xy', 'sx)+sy)=1', 'x"sy)=1', '2.7^x~=y"+1',
        'x"+y"<9', 'x"+y"}4', 'xy>1', 'sx)<cy)', 'x"<4', 'f1_x~<y"', 'lx)>y"', 'x"+y"<9|y>x', 'x"+y"{9|xy>1|x>1', '1<x<3', '1<x"+y"<4', 'x"+y"=9|xy=1', 'x"+y"=4|sx)=y|x"-y"=1']
WIN = {'std': 'OK', 'trig': '2 2 OK', 'uneven': 'DOWN DOWN MINUS 2 EXE DOT 1 EXE 1 EXE MINUS DOT 3 EXE DOT 0 5 EXE 1 EXE' + ' UP' * 8 + ' OK',
       'wide': 'DOWN DOWN MINUS 1 2 7 EXE 1 1 1 EXE 2 0 EXE MINUS 8 1 EXE 9 0 EXE 2 0 EXE' + ' UP' * 8 + ' OK',
       'tiny': 'DOWN DOWN 1 DOT 9 9 EXE 2 DOT 0 1 EXE 1 EXE MINUS DOT 0 1 EXE DOT 0 1 EXE 1 EXE' + ' UP' * 8 + ' OK'}
MOVES = ['', 'RIGHT', 'UP LEFT LEFT', 'PLUS', 'MINUS']


def jobs():
    """three pictures of each row: which window, angle, lines and move goes round"""
    for i, r in enumerate(ROWS):
        for n in range(3):
            k = 3 * i + n
            env = {'SIM_APP': 'gt'}
            if (k // 2) % 2 == 0: env['SIM_RAD'] = 1
            if k % 4 == 1: env['SIM_LINES'] = 1
            if k % 7 == 2: env['SIM_FULL'] = 1
            w = list(WIN)[(i + 2 * n) % 5]
            yield '%s, %s%s%s%s%s' % (r, w, ', Rad' if 'SIM_RAD' in env else ', Deg', ', Casio' if 'SIM_LINES' in env else '', ', Full' if 'SIM_FULL' in env else '', ', ' + MOVES[k % 5] if k % 5 else ''), \
                '%s EXE NEXTTAB %s %s' % (typed(r), WIN[w], MOVES[k % 5]), env


pool = ThreadPoolExecutor(12)
if 'pictures' in PARTS or RECORD:
    J = list(jobs())
    got = ['%08x' % zlib.crc32(o) if len(o) > 1000 else o.decode() for o, _ in pool.map(lambda j: run(j[1], **j[2]), J)]
    if RECORD:
        open(REF, 'w').write(''.join('%s %s\n' % (g, j[0]) for g, j in zip(got, J)))
        print('%d pictures recorded' % len(J)); sys.exit(0)
    ref = dict(reversed(l.rstrip('\n').split(' ', 1)) for l in open(REF))
    for g, j in zip(got, J): check('pictures: ' + j[0], ref.get(j[0]) == g, (ref.get(j[0]), g))

if 'settle' in PARTS:
    J = [(r, k) for r in ROWS[::4] + ['x"+y"<9'] for k in ('RIGHT', 'UP UP LEFT', 'PLUS', 'MINUS RIGHT')]
    def settle(j):
        k = '%s EXE NEXTTAB OK %s' % (typed(j[0]), j[1])
        return run(k + ' PAUSE=500', SIM_APP='gt', SIM_RAD=1)[0], run(k + ' PAUSE=500', SIM_APP='gt', SIM_RAD=1, SIM_GTSLOW=1)[0]
    for (r, k), (a, b) in zip(J, pool.map(settle, J)): check('settle: %s, %s: the exact picture' % (r, k), len(a) > 1000 and a == b)

#---- the bar -----------------------------------------------------------------------------------------------------
CSV = ''.join('%.9g,%.9g,%d\n' % ((i * 37 % 211) / 7, 3 + (i * 29 % 97) / 8, i * 53 % 89 + 1) for i in range(999))
nstore = 0


def bar(keys, us, **kw):
    """the bar's steps after the last key: [(ms, thousandths)], -1 as it goes; the picture"""
    global nstore
    nstore += 1
    d = os.path.join(TMP, 's%d' % nstore)
    os.makedirs(d)
    open(d + '/LONG.CSV', 'w').write(CSV)
    out, err = run(keys, SIM_APP='os', **dict(dict(SIM_RAD=1, SIM_BARLOG=1, SIM_TEXTLOG=1, SIM_STORE=d, SIM_LOOKUS=us), **kw))
    err = err[err.rfind('\nKEY '):]
    return [(int(a), int(b)) for a, b in re.findall(r'^BAR (\d+) (-?\d+)', err, re.M)], out


NEST = 'SIN COS SIN COS XTT RPAR RPAR RPAR RPAR'
LISTS = '4 TOOLS 6 1 OK OK '
C2 = typed('cx)"=sy)"')
G = ' EXE NEXTTAB EXE'
# name, keys, how long a look at the clock takes (us): the slow calculator
BARS = [
    ('a graph', '5 ' + NEST + G, 10000), ('three graphs', '5 %s EXE %s EXE %s' % (NEST, NEST, NEST) + G, 5000),
    ('an Equation row', '5 ' + C2 + G, 5000), ('... with only x in it', '5 ' + typed('cx)=0') + G, 20000), ('an inequality', '5 ' + typed('x"+y"<9') + G, 3000),
    ('a shaded y= row', '5 ' + typed('y<x"') + G, 1000), ('an X= and an Equation row', '5 ' + typed('x=3') + ' EXE ' + C2 + G, 5000),
    ('Graph Solve: a root', '5 ' + NEST + G + ' TOOLS 2 1', 1000), ('Graph Solve: a maximum', '5 ' + NEST + G + ' TOOLS 2 2', 1000),
    ('Graph Solve: an Equation row\'s maximum', '5 ' + typed('x"+y"=9') + G + ' TOOLS 2 2', 30000), ('Key Points', '5 ' + NEST + G + ' TOOLS 2 UP EXE', 1000),
    ('Recursion: a table', '7 SIN ALPHA 8 RPAR EXE EXE EXE NEXTTAB', 100000), ('Statistics: one variable', LISTS + 'OK UP EXE', 3000),
    ('Statistics: a scatter graph', LISTS + 'OK OK 2 UP EXE', 3000), ('Statistics: a sine regression', LISTS + 'OK DOWN OK UP UP OK DOWN DOWN DOWN EXE', 200),
    ('Distribution: 999 probabilities', '3 OK OK 2 DOWN DOWN 2 EXE 5 EXE 9 9 9 EXE 0 DOT 3 EXE NEXTTAB', 10000),
    ('Distribution: a graph', '3 EXE DOWN DOWN 4 9 9 9 9 EXE 9 9 9 9 9 EXE DOT 5 EXE DOWN EXE', 10000),
]
if 'bar' in PARTS:
    for (n, k, us), (b, _) in zip(BARS, pool.map(lambda j: bar(j[1], j[2]), BARS)):
        v = [x for _, x in b if x >= 0]
        check('bar: %s: it comes' % n, len(v) >= 4, b)
        if len(v) < 4: continue
        check('bar: %s: ... empty, and grows' % n, v[0] == 0 and all(q >= p for p, q in zip(v, v[1:])), v)
        check('bar: %s: ... ends full' % n, v[-1] == 1000, v[-9:])
        check('bar: %s: ... never waits at the end' % n, sum(x >= 990 for x in v) <= max(12, len(v) // 8), v[-20:])

if 'nobar' in PARTS:
    J = [(n, k) for n, k, _ in BARS]
    for (n, k), (b, _) in zip(J, pool.map(lambda j: bar(j[1], 1), J)): check('nobar: %s, over at once: none' % n, not b, b[:5])
    J = [BARS[k] for k in (0, 2, 4, 5)]
    for (n, k, us), (b, _) in zip(J, pool.map(lambda j: bar(j[1], j[2], SIM_VANILLA=1), J)): check('nobar: %s, the + off: none' % n, not b, b[:5])
    for (n, k, us), (b, _) in zip(J, pool.map(lambda j: bar(j[1], j[2], SIM_STOPAT='80'), J)): check('nobar: %s, stopped: it goes too' % n, not b or b[-1][1] == -1, b[-5:])
    def both(j): return bar(j[1], j[2], SIM_ANIMDEF=1)[1], bar(j[1], 1, SIM_ANIMDEF=1)[1]
    for (n, k, us), (a, b) in zip(J, pool.map(both, J)): check('nobar: %s: the same picture after it' % n, len(a) > 1000 and a == b)
    # in a theme, in Full Screen and with animations: the bar is on the panel's three rows alone (SIM_ANIMDIR: its frames)
    def alone(j):
        th, full = j
        d = os.path.join(TMP, 'a%d%d' % j)
        os.makedirs(d)
        bar('5 ' + C2 + G, 5000, SIM_THEME=th, SIM_ANIMDIR=d, **({'SIM_FULL': 1} if full else {}))
        f = [open(d + '/' + p, 'rb').read()[-396 * 224 * 3:] for p in sorted(os.listdir(d))]
        y = 20 if full else 24
        rows = lambda im: {r for r in range(224) if im[0][r * 1188:(r + 1) * 1188] != im[1][r * 1188:(r + 1) * 1188]}
        steps = [rows(p) for p in zip(f, f[1:])]
        few = [s for s in steps if s and s <= {y, y + 1, y + 2}]
        return len(few), len({p[y * 1188:(y + 3) * 1188] for p in f})
    J = [(t, k % 2) for k, t in enumerate((0, 1, 3, 5, 19, 22, 23))]
    for j, (few, looks) in zip(J, pool.map(alone, J)): check('nobar: theme %d%s: the bar\'s steps change its three rows alone' % (j[0], ', Full Screen' if j[1] else ''), few >= 8 and looks >= 8, (few, looks))
print('v200eqfasttest: passed %d of %d' % (passed, total))
shutil.rmtree(TMP, ignore_errors=True)
