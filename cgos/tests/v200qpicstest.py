#!/usr/bin/env python3
"""V200KINBIG: the pictures of Question's list (src/qpics.c, tools/mkqpics.py), docs/reports/REPORT-v200kinbig.md.
1. drawings  every type of x_solve.h has its own, no two are the same, src/qpics.h is what the tool makes; the colours
             don't push each other out of a theme's tables; an unknown type gets the plain one
2. lists     every topic's rows in turn, lit and not, AQA and Edexcel: their own pictures, pixel for pixel, 3 rows, moved by DOWN, UP and PGDOWN
3. names     none cut short, no two alike, in the six languages, with either board
4. search    no line to type in on top (the topics are rows), letters search as before; a found type has its picture, a tool's row none and its words at the left
Prints 'passed N of M'."""
import os, re, shutil, subprocess, sys, tempfile, zlib
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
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
    for f in ('tools/mkqpics.py', 'tools/qpics_font.png', 'tools/qpics_font.txt', 'tools/qpics_font2.png', 'tools/qpics_font2.txt', 'tools/deflate.py', 'src/x_solve.h', 'src/question.c'): shutil.copy('../' + f, os.path.join(d, f))
    r = subprocess.run([sys.executable, os.path.join(d, 'tools/mkqpics.py')], capture_output=True, text=True)
    check('src/qpics.h is what tools/mkqpics.py makes', r.returncode == 0 and load(os.path.join(d, 'src/qpics.h'))[3:] == (PAL, OF, RAW), r.stderr[-300:])
    # (the pictures, not their packing: a Pillow of another version rounds a point or two of all of them to the colour beside it)
    def large(p):
        t = open(p).read(); nums = lambda n: [int(x) for x in re.search(n + r'\[[^]]*\] = \{(.*?)\};', t, re.S).group(1).replace('\n', '').split(',') if x.strip()]
        at, z = nums('qbig_at'), bytes(nums('qbig_z'))
        return re.search(r'qbig_of\[.*?\};', t, re.S).group(0), b''.join(zlib.decompress(z[i:j]) for i, j in zip(at, at[1:]))
    (of1, big1), (of2, big2) = large(os.path.join(d, 'src/qpics_big.h')), large('../src/qpics_big.h')
    off = sum(x != y for x, y in zip(big1, big2))
    check('... and src/qpics_big.h', of1 == of2 and len(big1) == len(big2) and off <= 4, off)
    check('nothing drawn past its picture\'s width', 'too wide' not in r.stdout, r.stdout)
    # the drawing itself, a type that has none: the last picture; twice, with the memory given back between
    c = os.path.join(d, 'h.c')
    open(c, 'w').write('''#include <stdio.h>
#include "../src/qpics.c"
#include "../src/inflate.c"
uint16_t gint_vram[DWIDTH * DHEIGHT];
int part_open_(late_t const *p, char const *name) { return 1; }       /* (without the large ones) */
bool qbig_draw(int t, int x, int y, uint16_t const pal[16]) { return false; }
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

#--- 2. the lists: each topic's types, three a screen, their pictures twice the size at the right (questtopictest.py has the topics themselves)
from questpick import quest_topics
def run(keys, **kw):
    r = subprocess.run([SIM, 'ALPHA', '7'] + keys.split(), capture_output=True, env=dict(ENV, SIM_APP='os', SIM_TEXTLOG='1', **kw))
    f = tempfile.TemporaryFile(); f.write(r.stdout); f.seek(0)
    im = Image.open(f).convert('RGB'); im.load()
    log = r.stderr.decode('latin-1')
    return r.returncode, im, log
def cut(im, x, y, w, h):
    b = im.crop((x, y, x + w, y + h)).tobytes()
    return [(b[i] >> 3) << 11 | (b[i + 1] >> 2) << 5 | b[i + 2] >> 3 for i in range(0, len(b), 3)]
def shown(im, row): return cut(im, 34, 70 + 25 * row, W, H)
def twice(k, lit):
    p = pic(k, lit)
    return [p[y // 2 * W + x // 2] for y in range(2 * H) for x in range(2 * W)]
# the same drawings made at that size (src/qpics_big.h), for the types without a logo
t = open('../src/qpics_big.h').read()
BZ = bytes(int(x) for x in re.search(r'qbig_z\[\d+\] = \{(.*?)\};', t, re.S)[1].replace('\n', '').split(',') if x.strip())
BAT = [int(x) for x in re.search(r'qbig_at\[QBIG_N \+ 1\] = \{(.*?)\};', t, re.S)[1].replace('\n', '').split(',') if x.strip()]
BOF = {k: int(v) - 1 for k, v in re.findall(r'\[XS_(\w+)\] = (\d+)', t)}
BIG = [zlib.decompress(BZ[a:b]) for a, b in zip(BAT, BAT[1:])]
def large(ty, lit): return [PAL[lit][n] for b in BIG[BOF[ty]] for n in (b >> 4, b & 15)]
T0 = [(n, [t[3:] for t in ts]) for n, ts in quest_topics(0)]
T1 = [(n, [t[3:] for t in ts]) for n, ts in quest_topics(1)]
own = set(re.findall(r'\[XS_(\w+)\] = \d+', re.search(r'pic\[XS_N\] = \{(.*?)\};', open('../src/question.c', encoding='latin1').read(), re.S)[1]))      # (drawn by logos.c: ourstest.py)
# where the first row's picture is: looked for on one topic's screen, the same for every other row and topic
check('a large picture for each type without a logo, and no other', set(BOF) == set(TYPES) - own, set(BOF) ^ (set(TYPES) - own))
check('large ones: whole, no two alike', len(set(BIG)) == len(BIG) == len(BOF) + 1 and {len(b) for b in BIG} == {4 * SIZE})
# (three are only upright boxes on whole pixels, a grid or bars: those are the same either way)
same = {x for x in BOF if large(x, 0) == twice(OF[x], 0)}
check('... drawn at that size, not doubled', same == {'P3TABLE', 'FGRP', 'FPOIS'}, same)
i = next(i for i, (n, ts) in enumerate(T1) if len(ts) > 1 and ts[0] not in own)
rc, im, log = run('DOWN ' * i + 'OK', SIM_BOARD='1')
first = large(T1[i][1][0], 1)
AT = [(x, y) for y in range(40, 90) for x in range(200, 396 - 2 * W + 1) if cut(im, x, y, 2 * W, 2 * H) == first]
check('the lit type\'s picture is on the screen, once', len(AT) == 1, AT)
X, Y = AT[0] if AT else (0, 0)
def rows(im, want, sel): return [t for i, t in enumerate(want) if t not in own and cut(im, X, Y + 48 * i, 2 * W, 2 * H) != large(t, i == sel)]
rc, im, log = run('DOWN ' * i + 'OK', SIM_BOARD='1', SIM_NOPART='qbig')
check('without their part: the small ones, doubled', rc == 0 and cut(im, X, Y, 2 * W, 2 * H) == twice(OF[T1[i][1][0]], 1))
def into(board, topic, keys=''): return run('DOWN ' * topic + 'OK ' + keys, SIM_BOARD=str(board))
at = [(b, i, k) for b, T in ((0, T0), (1, T1)) for i, (n, ts) in enumerate(T) if len(ts) > 1 for k in range(len(ts))]
with ThreadPoolExecutor(min(16, os.cpu_count() or 4)) as ex: R = list(ex.map(lambda a: into(a[0], a[1], 'DOWN ' * a[2]), at))
for (b, i, k), (rc, im, log) in zip(at, R):
    name, ts = (T0, T1)[b][i]
    top = min(max(0, k - 2), max(0, len(ts) - 3))
    bad = rows(im, ts[top:top + 3], k - top)
    check('%s, %s: row %d, %s, and those with it' % (('AQA', 'Edexcel')[b], name, k, ts[k]), rc == 0 and not bad, bad)
with ThreadPoolExecutor(min(16, os.cpu_count() or 4)) as ex: R = list(ex.map(lambda b: run('', SIM_BOARD=str(b)), (0, 1)))
for b, (rc, im, log) in enumerate(R): check('the topics show their first type\'s, %s' % ('AQA', 'Edexcel')[b], rc == 0 and not rows(im, [t[0] for n, t in (T0, T1)[b][:3]], 0))
i = max(range(len(T1)), key=lambda i: len(T1[i][1])); L = T1[i][1]; n = len(L)
for name, keys, top, sel in (('UP from the first: the last', 'UP', n - 3, 2), ('and up through the list', 'UP ' * (n - 3), 3, 0), ('down, then up', 'DOWN ' * 6 + 'UP ' * 1, 4, 1)):
    rc, im, log = into(1, i, keys)
    check(name, rc == 0 and not rows(im, L[top:top + 3], sel), rows(im, L[top:top + 3], sel))
rc, im, log = into(1, i, 'PGDOWN')
check('PGDOWN', rc == 0 and any(not rows(im, L[t_:t_ + 3], s) for t_ in range(1, n - 2) for s in range(3)))

#--- 3. the names
def names(a):
    """every type's name, topic by topic, and those that run into their picture or end in ..."""
    lang, board = a
    out, cutoff = [], []
    for i, (n_, ts) in enumerate((T0, T1)[int(board)]):
        if len(ts) < 2: continue
        rc, im, log = run('DOWN ' * i + 'OK ' + 'DOWN ' * (len(ts) - 1), SIM_BOARD=board, **({'SIM_LANG': lang} if lang else {}))
        if rc: return rc, out, cutoff
        at_ = [m.end() for m in re.finditer(r'^KEY OK.*$', log, re.M)][-1]
        got = []
        for m in re.finditer(r'^TEXT 18 (63|111|159) (.*)$', log[at_:], re.M):
            if m[2] not in got: got.append(m[2])      # (a Further topic leaves out its names' "Further: ": told apart by topic)
        if len(got) != len(ts): cutoff.append((n_, len(ts), got))
        out += [n_ + ': ' + g for g in got]
    return 0, out, cutoff
jobs = [(l, b) for l in ('', 'fr', 'es', 'pt', 'it', 'nl') for b in ('0', '1')]
with ThreadPoolExecutor(8) as ex:
    for (l, b), (rc, o, c) in zip(jobs, ex.map(names, jobs)):
        want = sum(len(ts) for n_, ts in (T0, T1)[int(b)] if len(ts) > 1)
        check('names, %s, %s: every type, none twice' % (l or 'en', ('AQA', 'Edexcel')[int(b)]), rc == 0 and len(o) == want == len(set(o)), (len(o), want, c, [x for x in o if o.count(x) > 1]))
        check('names, %s, %s: none cut short' % (l or 'en', ('AQA', 'Edexcel')[int(b)]), not [x for x in o if x.endswith('\\xe5\\x94')], [x for x in o if x.endswith('\\xe5\\x94')])

#--- 4. the search
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
rc, im, log = run('')
check('no line to type in is on the topics: they are rows', 'type its words' not in log and 'Algebra and Functions' in log, log[-200:])
for word, t_ in (('sector', 'SECTOR'), ('moments', 'MOMENTS'), ('hexagon', 'FPGON'), ('poisson', 'FPOIS')):
    rc, im, log = run(' '.join(LET[c] for c in word.upper()))
    check('typed: %s: its picture on the first row' % word, shown(im, 0) == pic(OF[t_], 1), log[-200:])
r = subprocess.run([SIM, '0'] + [LET[c] for c in 'DETERMINANT'], capture_output=True, env=dict(ENV, SIM_APP='os', SIM_TEXTLOG='1'))
log = r.stderr.decode('latin-1'); log = log[log.rfind('KEY '):]
got = {m[3]: m[1] for m in re.finditer(r'^TEXT (\d+) (\d+) (.*)$', log, re.M) if int(m[2]) >= 72}
check('from HOME: a tool found has no picture, its words at the left', any(x == '44' for x in got.values()) and got.get('Further: Matrices') == '73', got)
print('passed %d of %d' % (passed, total))
