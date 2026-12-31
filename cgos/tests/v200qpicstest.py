#!/usr/bin/env python3
"""V200KINBIG: the pictures of Question's list (src/qpics.c, tools/mkqpics.py), docs/reports/REPORT-v200kinbig.md.
1. drawings  every type of x_solve.h has its own, no two are the same, src/qpics.h is what the tool makes; the colours
             don't push each other out of a theme's tables; an unknown type gets the plain one
2. list      each row in turn, lit and not: its own picture, pixel for pixel, 6 rows, moved by DOWN, UP and PGDOWN
3. names     none cut short, no two alike, in the six languages, with either board
4. search    "type its words" on top as before; a found type has its picture, a tool's row none and its words at the left
Prints 'passed N of M'."""
import os, re, shutil, subprocess, sys, tempfile, zlib
import searchlist as SL
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = '../sim/build/sim'
V = '-v' in sys.argv
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:300]))
ENV = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}

#--- 1. the drawings
def load(path):
    t = open(path).read()
    n = lambda k: int(re.search(r'#define QPIC_%s (\d+)' % k, t).group(1))
    pal = [[int(x, 16) for x in re.findall(r'0x[0-9a-f]{4}', l)] for l in re.search(r'qpic_pal\[2\]\[16\] = \{\n(.*?)\n\};', t, re.S).group(1).split('\n')]
    of = {k: int(v) - 1 for k, v in re.findall(r'\[XS_(\w+)\] = (\d+)', t)}
    raw = zlib.decompress(bytes(int(x) for x in re.search(r'qpic_z\[\d+\] = \{(.*?)\};', t, re.S).group(1).replace('\n', '').split(',') if x.strip()))
    return n('W'), n('H'), n('N'), pal, of, raw
W, H, N, PAL, OF, RAW = load('../src/qpics.h')
SIZE = W // 2 * H
t = re.search(r'enum \{ (XS_STAT.*?XS_N) \};', open('../src/x_solve.h', encoding='utf-8').read(), re.S).group(1)
TYPES = [x for x in re.findall(r'XS_(\w+)', re.sub(r'/\*.*?\*/', '', t, flags=re.S)) if x != 'N']
for x in TYPES: check('a picture for ' + x, OF.get(x, N - 1) < N - 1)
check('as many bytes as pictures', len(RAW) == N * SIZE, len(RAW))
check('no two alike', len({RAW[i * SIZE:(i + 1) * SIZE] for i in range(N)}) == N)
for j, mask in ((0, 511), (1, 255)):
    hs = {(c ^ c >> 9 ^ c >> 4) & mask for c in PAL[j]}
    check('16 colours in 16 places of a theme\'s table (%d)' % mask, len(hs) == 16, len(hs))
with tempfile.TemporaryDirectory() as d:
    for s in ('tools', 'src'): os.mkdir(os.path.join(d, s))
    for f in ('tools/mkqpics.py', 'tools/qpics_font.png', 'tools/qpics_font.txt', 'tools/deflate.py', 'src/x_solve.h'): shutil.copy('../' + f, os.path.join(d, f))
    r = subprocess.run([sys.executable, os.path.join(d, 'tools/mkqpics.py')], capture_output=True, text=True)
    check('src/qpics.h is what tools/mkqpics.py makes', r.returncode == 0 and load(os.path.join(d, 'src/qpics.h'))[3:] == (PAL, OF, RAW), r.stderr[-300:])
    check('nothing drawn past its picture\'s width', 'too wide' not in r.stdout, r.stdout)
    # the drawing itself, a type that has none: the last picture; twice, with the memory given back between
    c = os.path.join(d, 'h.c')
    open(c, 'w').write('''#include <stdio.h>
#include "../src/qpics.c"
#include "../src/inflate.c"
uint16_t gint_vram[DWIDTH * DHEIGHT];
int main(void) {
    int t[] = { -1, 9999, XS_STAT, XS_N - 1 };
    for(int again = 0; again < 2; again++, qpic_free()) for(int i = 0; i < 4; i++) for(int lit = 0; lit < 2; lit++) {
        if(!qpic_draw(t[i], 34, 70, lit)) return 1;
        for(int y = 0; y < QPIC_H; y++) for(int x = 0; x < QPIC_W; x++) printf("%d ", gint_vram[DWIDTH * (OS_Y + 70 + y) + OS_X + 34 + x]);
        printf("\\n");
    }
    return 0;
}''')
    g = subprocess.run(['gcc', '-w', '-DM2_HOST', '-I../sim', '-I../src', '-iquote', os.getcwd(), c, '-o', d + '/h'], capture_output=True, text=True)
    o = subprocess.run([d + '/h'], capture_output=True, text=True) if g.returncode == 0 else None
    def pic(k, lit): return [PAL[lit][n] for b in RAW[k * SIZE:(k + 1) * SIZE] for n in (b >> 4, b & 15)]
    want = [pic(k, lit) for k in (N - 1, N - 1, OF['STAT'], OF[TYPES[-1]]) for lit in (0, 1)] * 2
    check('an unknown type has the plain picture', o and o.returncode == 0 and [[int(x) for x in l.split()] for l in o.stdout.splitlines()] == want, g.stderr[-300:])

#--- 2. the list
LIST = 'TOOLS DOWN DOWN DOWN DOWN DOWN DOWN DOWN OK'
def run(keys, **kw):
    r = subprocess.run([SIM, '1'] + (LIST + ' ' + keys).split(), capture_output=True, env=dict(ENV, SIM_APP='os', SIM_TEXTLOG='1', **kw))
    f = tempfile.TemporaryFile(); f.write(r.stdout); f.seek(0)
    im = Image.open(f).convert('RGB'); im.load()
    log = r.stderr.decode('latin-1')
    return r.returncode, im, log
def shown(im, row):
    """the picture in a row of the screen, as RGB565"""
    return [(r >> 3) << 11 | (g >> 2) << 5 | b >> 3 for r, g, b in im.crop((12, SL.Y0 - 2 + 25 * row, 12 + W, SL.Y0 - 2 + 25 * row + H)).getdata()]
def rows(im, want, sel):
    return [t for i, t in enumerate(want) if shown(im, i) != pic(OF[t], i == sel)]
AQA = TYPES[:TYPES.index('NAPPROX')]
EDX = [x for x in TYPES if x not in ('P3LDS', 'FUNC', 'DISC', 'SHAPE')]     # (AQA's own forms: x_solve.c xs_hidden)
n = len(EDX)
def at(k): return run('DOWN ' * k, SIM_BOARD='1')
with ThreadPoolExecutor(min(16, os.cpu_count() or 4)) as ex: R = list(ex.map(at, range(n)))
for k, (rc, im, log) in enumerate(R):
    top = max(0, k - 5)
    bad = rows(im, EDX[top:top + 6], k - top)
    check('row %d, %s, and the five with it' % (k, EDX[k]), rc == 0 and not bad, bad)
rc, im, log = run('DOWN ' * AQA.index('P3LDS'), SIM_BOARD='0')
check('AQA: its large data set', not rows(im, AQA[AQA.index('P3LDS') - 5:AQA.index('P3LDS') + 1], 5))
for name, keys, top, sel in (('PGDOWN', 'PGDOWN PGDOWN', 10, None), ('UP from the first: the last', 'UP', n - 6, 5), ('and up through the list', 'UP ' * 30, n - 30, 0), ('down, then up', 'DOWN ' * 9 + 'UP ' * 3, 4, 2)):
    rc, im, log = run(keys, SIM_BOARD='1')
    if sel is None: sel = 0; ok = any(not rows(im, EDX[t_:t_ + 6], s) for t_ in range(6, 14) for s in range(6))
    else: ok = not rows(im, EDX[top:top + 6], sel)
    check(name, rc == 0 and ok)

#--- 3. the names
def names(a):
    lang, board = a
    rc, im, log = run('PGDOWN ' * (n // 5 + 2), SIM_BOARD=board, **({'SIM_LANG': lang} if lang else {}))
    log = log[log.rfind('KEY OK'):]
    out = []
    for m in re.finditer(r'^TEXT (\d+) (\d+) (.*)$', log, re.M):
        if m[1] == str(SL.PIC_X) and int(m[2]) >= SL.Y0 and m[3] not in out: out.append(m[3])
    return rc, out
jobs = [(l, b) for l in ('', 'fr', 'es', 'pt', 'it', 'nl') for b in ('0', '1')]
with ThreadPoolExecutor(8) as ex:
    for (l, b), (rc, o) in zip(jobs, ex.map(names, jobs)):
        check('names, %s, %s: every type, none twice' % (l or 'en', ('AQA', 'Edexcel')[int(b)]), rc == 0 and len(o) == len((AQA, EDX)[int(b)]), len(o))
        check('names, %s, %s: none cut short' % (l or 'en', ('AQA', 'Edexcel')[int(b)]), not [x for x in o if x.endswith('\\xe5\\x94')], [x for x in o if x.endswith('\\xe5\\x94')])

#--- 4. the search
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
rc, im, log = run('')
check('the line to type in is on top', re.search(r'^TEXT \d+ %d Question: type its words' % SL.TITLE_Y, log, re.M), log[-200:])
for word, t_ in (('sector', 'SECTOR'), ('moments', 'MOMENTS'), ('hexagon', 'FPGON'), ('poisson', 'FPOIS')):
    rc, im, log = run(' '.join(LET[c] for c in word.upper()))
    check('typed: %s: its picture on the first row' % word, shown(im, 0) == pic(OF[t_], 1), log[-200:])
r = subprocess.run([SIM, '0'] + [LET[c] for c in 'DETERMINANT'], capture_output=True, env=dict(ENV, SIM_APP='os', SIM_TEXTLOG='1'))
log = r.stderr.decode('latin-1'); log = log[log.rfind('KEY '):]
got = {m[3]: m[1] for m in re.finditer(r'^TEXT (\d+) (\d+) (.*)$', log, re.M) if int(m[2]) >= SL.Y0}
check('from HOME: a tool found has no picture, its words at the left', any(x == str(SL.X) for x in got.values()) and got.get('Further: Matrices') == str(SL.PIC_X), got)
print('passed %d of %d' % (passed, total))
