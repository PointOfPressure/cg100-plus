#!/usr/bin/env python3
"""V200CORE: what a build takes and how long its parts take to open (docs/ARCHITECTURE.md's numbers): the file, the bytes the loader copies
to RAM, the heap left at HOME, in Solve a Question and in Python, the start, and the first and second opening of what is in each part.
    tests/partsmeasure.py [ADD-IN.g3a ITS-ELF]          (CGOS.g3a, build-cg/cgos; a build from before the parts too)
In the emulated calculator, which runs 45 million instructions a second and has no caches: times to compare builds with, not a calculator's."""
import hashlib, os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
g3a, elf = [os.path.abspath(x) for x in sys.argv[1:3]] or [os.path.join(HERE, '..', 'CGOS.g3a'), os.path.join(HERE, '..', 'build-cg', 'cgos')]
os.environ.setdefault('CG_V200ANIM_WORK', os.path.join(HERE, 'out', 'measure_' + hashlib.sha256(g3a.encode()).hexdigest()[:6]))
import partfiles
import v200animemu as A
A.build()
def sym(*n):
    s = [x for x in n if x in A._sym.get(elf, {})] if elf in A._sym else []
    if not s:
        try: return A.sym(n[0], elf)
        except KeyError: s = [k for k in A._sym[elf] for x in n if k == x or k.startswith(x + '.')]
    return max(A.sym(x, elf) for x in s) if s else A.sym(n[0], elf)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import packcore
size, parts = os.path.getsize(g3a), partfiles.of(g3a)
ram = len(packcore.unpack(open(g3a, 'rb').read())) - 0x7000
if ram > 0x370000: ram = 0
print('file %d, parts %d, together %d; copied to RAM %d' % (size, sum(os.path.getsize(p) for p, _ in parts), size + sum(os.path.getsize(p) for p, _ in parts), ram))
script = os.path.join(A.WORK, 'module.py')
open(script, 'w').write('print(1+1)\n')
files = ((script, 'module.py'),)
BOARD = int(os.environ.get('MEASURE_BOARD', 2))        # Exam Board: GCSE; 0 for a build that has none (it would start with its welcome)
st = A.installed('m', {'BOARD': BOARD, 'HOMEQ': 1}, g3a=g3a, files=files)
off = A.installed('m0', {'BOARD': BOARD, 'HOMEQ': 1}, g3a=g3a, files=files, start=False)
def peek(o): return [bytes.fromhex(x.replace(' ', '')) for x in re.findall(r'^peek \w+ ((?:\w\w ?)+)', o, re.M)]
ptrs = [p for p in struct.unpack('>8I', peek(A.drv('load=' + st, 'peek=%x:32' % sym('arenas')))[0]) if p]
ar = [struct.unpack('>7I', x) for x in peek(A.drv('load=' + st, *['peek=%x:28' % p for p in ptrs]))]
names = [x.split(b'\0')[0] for x in peek(A.drv('load=' + st, *['peek=%x:8' % a[4] for a in ar]))]
START = ar[names.index(b'_ld1')][5]
FRAME = '%x' % sym('__wrap_dupdate', 'wrap_dupdate', 'dupdate')
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
word = lambda w: 'CATALOG ' + ' '.join(LET[c] for c in w)
CASES = [('Solve a Question', '', '0'), ('Solve a Question: a type', '0 ' + ' '.join(LET[c] for c in 'TANGENT'), 'OK'), ('Further Maths: a type', '0 ' + ' '.join(LET[c] for c in 'EIGENVALUES'), 'OK'), ('Calculate: x^2=9', '1 XTT SQUARE SHIFT LPAR 9', 'EXE'), 
         ('Python: a script', 'POW', 'NEXTTAB'), ('Chemistry: a form', word('TITRATION'), 'OK'), ('GCSE Maths: a form', word('TAGGED'), 'OK'),
         ('Computer Science: a form', word('TURING'), 'OK')]
press = lambda s: [x for k in s.split() for x in ('press=' + k, 'wait=700')]
def timed(before, key, wait=4500):
    return [*press(before), 'slice=1', 'bpt=%s:200' % FRAME, 't0', 'press=' + key, 'wait=%d' % wait]
def frames(o): return [[float(t) for t in re.findall(r'^BP \w+ ([\d.]+) ', x, re.M)] for x in ('\n' + o).split('\nt0\n')[1:]]
o = A.drv('load=' + off, 'slice=1', 'bpt=%s:200' % FRAME, 't0', 'launch=CGOS.g3a', 'wait=2500')
f = frames(o)
print('start: HOME on the screen after %s ms' % (f and f[0] and '%.0f' % f[0][0]))
o = A.drv('load=' + st, 'heap=%x' % START)
print('at HOME:                    ', re.search('heap free.*', o).group(0))
for name, before, key in CASES:
    o = A.drv('load=' + st, *timed(before, key), 'shot=%s/m_%s.png' % (A.WORK, re.sub(r'\W', '', name)), 'heap=%x' % START, 'slice=4', 'press=HOME', 'wait=1500', *(['press=1', 'wait=900', 'press=HOME', 'wait=1500'] if key == 'NEXTTAB' else []), *timed(before, key))
    f = frames(o)
    one = lambda x: '%4.0f ms' % max(t for t in x if t < 4500) if x and x[0] < 4500 else '?'
    print('%-28s first %s, again %s   %s%s' % (name + ':', one(f[0]) if f else '?', one(f[1]) if len(f) > 1 else '?', (re.search('heap free.*', o) or [''])[0], '  FAULT' if 'FAULT' in o else ''))
print('pictures in', A.WORK)
