#!/usr/bin/env python3
"""V200GIAC: giac's own file, CGGIAC.CGP, that CG100+ runs in place from flash (src/giac_run.c, docs/ARCHITECTURE.md "giac"), on the
calculator build in cgemu with Casio's OS and the loader of 1.0.0: the file as its format says; its pages asked for before every use and
gone after it; the file moved, by us and by the OS's own tidying, between two sums; storage written by Python, by the variables and by a
delete while giac is open; the file missing, another one's, damaged, cut off, replaced and back; its memory given back; no memory; AC.
(The answers themselves: v1giactest.py, giac1test.py.)
    tests/giacparttest.py [-v]          Prints 'passed N of M'."""
import hashlib, json, os, re, struct, sys, zlib
os.environ['CG_V200ANIM_WORK'] = os.path.join(os.environ.get('CG_V200ANIM_WORK') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'), 'giacpart')
from concurrent.futures import ThreadPoolExecutor
import partfiles
import v200animemu as A
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
def done():
    print('passed %d of %d' % (passed, total))
    sys.exit(passed != total)
CG, FILE = partfiles.CG, partfiles.GIAC_FILE
need = [p for p in A.missing() + [A.E.NORMAL, A.ELF, A.GIAC_ELF, FILE] if not os.path.exists(p)]
if need:
    print('needs: %s (./build.sh cgos, tools/build-giac.sh)' % need)
    sys.exit(1)

#--- the file
b = open(FILE, 'rb').read()
h = open(CG + '/giac/giac_part.h').read()
num = lambda n: int(re.search(r'#define GIAC_PART_%s\s+(\w+?)u?\s' % n, h)[1], 0)
size, head = struct.unpack('>II', b[8:16])
check('file: header', b[:8] == b'CGPARTS\1' and size == len(b) and head == 128 and struct.unpack('>I', b[92:96])[0] == zlib.crc32(b[:92] + b'\0' * 4 + b[96:128]))
check('file: its mark is the interface\'s', b[16:24].decode() == re.search(r'GIAC_PART_MARK "(\w+)"', h)[1])
at, zlen, ln, crc, how = struct.unpack('>5I', b[108:128])
check('file: the image is not packed, and begins on a page', (at, zlen, how) == (num('HEAD'), ln, 2) and at + ln == len(b) and not ln % 32 and zlib.crc32(b[at:]) == crc)
x = y = 0
for w in struct.unpack('>%dI' % (ln // 4), b[at:]):
    x = x + w & 0xffffffff
    y = y + x & 0xffffffff
check('file: the sums that CG100+ checks', struct.unpack('>II', b[0x48:0x50]) == (x, y))
_, end, v0, v1 = struct.unpack('>4I', b[at:at + 16])
check('file: image and variables have pages of their own', num('BASE') + ln <= end <= v0 < v1 <= num('BASE') + num('MAX') and not v0 % 4096 and not v1 % 4096)
j = json.load(open(CG + '/parts.json'))
p = next((p for p in j['parts'] if p['file'] == 'CGGIAC.CGP'), {})
check('parts.json: optional, for the 15 MB storage, whole', p.get('storage') == '15 MB' and p.get('default') is False and p.get('required') is False and p.get('size') == len(b)
      and p.get('sha256') == hashlib.sha256(b).hexdigest() and p.get('mark', '').encode() == b[16:24], p)

#--- on the emulated calculator
A.build()
def sym(n):
    try: return A.sym(n)
    except KeyError: return max(v for k, v in A._sym[A.ELF].items() if k.startswith(n + '.'))
ELSE = {'other': b[:16] + b'GIACRUN0' + b[24:92], 'damaged': b[:0x200000] + bytes([b[0x200000] ^ 16]) + b[0x200001:], 'short': b[:1 << 20], 'empty': b'\0' * 40}
ELSE['other'] += struct.pack('>I', zlib.crc32(ELSE['other'] + b'\0' * 4 + b[96:128])) + b[96:]
FILES = {'there': FILE, 'missing': None}
for n, d in ELSE.items():
    FILES[n] = '%s/%s.cgp' % (A.WORK, n)
    if not os.path.exists(FILES[n]) or open(FILES[n], 'rb').read() != d: open(FILES[n], 'wb').write(d)
FILL = A.WORK + '/fill.bin'
if not os.path.exists(FILL): open(FILL, 'wb').write(hashlib.shake_256(b'fill').digest(1 << 20))
SCRIPT = A.WORK + '/writes.py'
open(SCRIPT, 'w').write("for i in range(4):\n with open('f%d.txt'%i,'w') as f: f.write('0123456789'*3000)\n")
WHY = {'there': 0, 'missing': 1, 'other': 2, 'damaged': 3, 'short': 3, 'empty': 3}
def state(name='there', more=()): return A.installed('g_' + name + ''.join('_' + n for _, n in more), {'BOARD': 0, 'HOMEQ': 1}, files=(((FILES[name], 'CGGIAC.CGP'),) if FILES[name] else ()) + tuple(more))
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def press(s): return [x for k in s.split() for x in ([k] if '=' in k else ['press=' + k, 'wait=700'])]
def cmd(n): return 'SHIFT CATALOG ' + ' '.join(LET[c] for c in n) + ' EXE '
# x^4-4x^3+2x^2+4x-1=0: 1 +- sqrt(2 +- sqrt 2) by giac, decimals without it
SUM = press(cmd('SOLVE') + 'XTT POW 4 RIGHT MINUS 4 XTT POW 3 RIGHT PLUS 2 XTT SQUARE PLUS 4 XTT MINUS 1 SHIFT LPAR 0 EXE wait=1500')
CALC, AGAIN = press('1'), press('AC EXE') + SUM              # (AC on an empty line: "Delete All?", OK: the picture is as the first time)
MEM, KW = ['peek=%x:56' % sym('giac_mem')], sym('key_wait_timeout')
ASKED, HELD, MOST, FIND, LOOK, BEGIN, OUT, LAST, LONGEST, STARTS, LOOKS, PIECES, WHERE = range(1, 14)
def mems(o): return [struct.unpack('>14I', bytes.fromhex(x.replace(' ', ''))) for x in re.findall(r'^peek %x ((?:\w\w ?)+)' % sym('giac_mem'), o, re.M)]
def peek(o, n): return [bytes.fromhex(x.replace(' ', '')) for x in re.findall(r'^peek %x ((?:\w\w ?)+)' % (sym(n) if isinstance(n, str) else n), o, re.M)]
def call(f, *a): return 'call=%x@%x:%s' % (sym(f), KW, ','.join('#%d' % x if isinstance(x, int) else x for x in a))
_n = [0]
def pic():
    _n[0] += 1
    return A.WORK + '/s%d.png' % _n[0]
def frame(p):                           # without the cursor, which blinks
    from PIL import Image
    i = Image.open(p).convert('RGB')
    i.paste((255, 255, 255), (6, 26, 14, 200))
    return i.tobytes()
ARENAS = next(v for k, v in A._sym[A.ELF].items() if re.match(r'_?arenas\b', k) and v >> 24 == 8)      # gint's: in RAM (LTO may add to its name; another table of that name is not)
o = A.drv('load=' + state(), 'peek=%x:32' % ARENAS)
arenas = [p for p in struct.unpack('>8I', peek(o, ARENAS)[0]) if p]
o = A.drv('load=' + state(), *['peek=%x:28' % p for p in arenas])
LD1_START, LD1_END = next((a[5], a[6]) for p in arenas for a in [struct.unpack('>7I', peek(o, p)[0])] if a[5] == 0x8c200000)      # the heap that parts use
def middle():
    """of the longest free piece of it while giac is open: nothing in these runs gets that far (V210PERF: the heap's end is the variables')"""
    m = b''.join(peek(A.drv('load=' + state(), *CALC, *SUM, 'peek=%x:%d' % (LD1_START, LD1_END - LD1_START)), LD1_START))
    at, best = 96, (0, 0)               # (gint's blocks: a word, bits 0-23 the length, 25 in use, 26 the last one)
    while at < len(m):
        v, = struct.unpack('>I', m[at:at + 4])
        if not v >> 25 & 1: best = max(best, (v & 0xffffff, LD1_START + at + 4))
        if v >> 26 & 1: break
        at += 4 + (v & 0xffffff)
    assert best[0] > 0x80000, 'no free piece of the heap to copy with: %s' % (best,)
    return best[1] + best[0] // 2 - 0x10000 & ~31
ROOM = middle()
def copy(a, to, n):                     # by CG100+'s own file functions. A key now and then: on a dimmed screen (V200POWER) the cursor rests, and so does the key wait
    return [s for at in range(0, n, 131072) for s in (*(press('SHIFT SHIFT') if at % 393216 == 0 else ()), call('file_read_part', a, at, ROOM, min(131072, n - at)), call('file_write_part_exact', to, at, ROOM, min(131072, n - at), n))]

def asked_twice():
    s = [pic() for _ in range(3)]
    o = A.drv('load=' + state(), *CALC, *SUM, 'panel=' + s[0], *MEM, *AGAIN, 'panel=' + s[1], *MEM, 'peek=%x:4' % sym('g_table'), *press('1 PLUS 2 EXE'), *MEM)
    m, t = mems(o), struct.unpack('>I', peek(o, 'g_table')[0])[0]
    base = int(re.search(r'#define BASE\s+(\w+?)u?\s', open(CG + '/../lib/codemap.c').read())[1], 0)
    n = (ln + 4095) // 4096
    o2 = A.drv('load=' + state(), *CALC, *SUM, 'peek=%x:4' % sym('g_table'), 'peek=%x:%d' % (t + (num('BASE') - base >> 12) * 4, n * 4), 'peek=%x:4' % sym('g_zero'))
    pages, zero = peek(o2, t + (num('BASE') - base >> 12) * 4), peek(o2, 'g_zero')
    return [('asked: the answer is giac\'s', frame(s[0]) != frame(NONE)), ('asked again: the same', frame(s[0]) == frame(s[1]) == frame(GOOD)),
            ('asked twice, found twice, looked through and started once', len(m) == 3 and m[1][ASKED] == 2 and m[1][STARTS] == m[1][LOOKS] == 1 and m[0][FIND], m),
            ('a plain sum does not ask it', m[-1][:14] == m[1][:14], m), ('its file is in many pieces', m[0][PIECES] > 10, m[0][PIECES]),
            ('its memory: at most 1 MB for this', 0 < m[1][HELD] <= m[1][MOST] <= 1 << 20, m[1]),
            ('no page of it is mapped after a sum', bool(pages) and pages[0] == zero[0] * n, (o2[-300:], base))]

def moved():
    s = pic()
    o = A.drv('load=' + state(), *CALC, *SUM, *MEM, *copy('CGGIAC.CGP', 'T.TMP', len(b)), call('file_delete', 'CGGIAC.CGP'),
              *[x for k in range(12) for x in copy('CGMATHS.CGP', 'J%d.TMP' % k, 262144)], call('file_rename', 'T.TMP', 'CGGIAC.CGP'), *AGAIN, *MEM, 'panel=' + s)
    m = mems(o)
    return [('moved, its old place written over: every call worked', 'call failed' not in o and not re.search(r'call ok -', o), o[-300:]),
            ('moved: it is elsewhere', len(m) == 2 and m[0][WHERE] != m[1][WHERE], m), ('moved: the next sum is right', frame(s) == frame(GOOD) and 'FAULT' not in o),
            ('moved by CG100+\'s own hand: looked through again', m[-1][LOOKS] == 2, m)]

def tidied():
    st = state('there', [(FILL, 'A%d.BIN' % i) for i in range(3)] + [(FILL, 'B%d.BIN' % i) for i in range(3)])
    s, S = [pic() for _ in range(3)], []
    for i in range(3):
        S += (AGAIN if i else CALC + SUM) + MEM + ['panel=' + s[i]]
        if i < 2: S += [x for k in range(6) for x in copy('CGMATHS.CGP', 'J.TMP', 262144) + [call('file_delete', 'J.TMP')]]
    o = A.drv('load=' + st, *S)
    m = mems(o)
    return [('storage nearly full, other files written: the OS moves its pages by itself', len({x[WHERE] for x in m}) == 3 and m[-1][STARTS] == m[-1][LOOKS] == 1, m),
            ('... and every sum is right', len(m) == 3 and all(frame(x) == frame(GOOD) for x in s) and 'FAULT' not in o)]

def written():
    s = [pic() for _ in range(3)]
    o = A.drv('load=' + state('there', [(SCRIPT, 'module.py')]), *CALC, *SUM, *MEM,
              *press('HOME wait=1500 POW wait=2500 NEXTTAB wait=6000'), 'peek=%x:1' % sym('mpy_ok'), *press('HOME wait=1500 1 wait=1000'), call('file_size', 'f3.txt'), *AGAIN, *MEM, 'panel=' + s[0],
              *press('5 EXE HOME wait=2500 1 wait=1000'), *AGAIN, *MEM, 'panel=' + s[1],
              call('file_delete', 'f1.txt'), *AGAIN, *MEM, 'panel=' + s[2])
    m = mems(o)
    return [('Python writes files while it is open: they are there', peek(o, 'mpy_ok') == [b'\1'] and 'call ok 30000' in o, o[-600:]), ('... the next sum is right', len(m) == 4 and m[1][ASKED] == 2 and frame(s[0]) == frame(GOOD), m),
            ('the variables and settings written at HOME: right', len(m) == 4 and m[2][ASKED] == 3 and frame(s[1]) == frame(GOOD), m), ('a file deleted: right', 'call ok 0' in o and m[-1][ASKED] == 4 and frame(s[2]) == frame(GOOD), m)]

def without(name):
    s, v = pic(), pic()
    o = A.drv('load=' + state(name), 'bpt=%x:9' % sym('can_not'), *CALC, *SUM, 'panel=' + s, *MEM, 'peek=%x:1' % sym('failed'), *press('HOME TAN DOWN OK TOOLS DOWN DOWN DOWN EXE'), 'peek=%x:4' % sym('exact_why'), 'panel=' + v)
    m, f, w = mems(o), peek(o, 'failed'), peek(o, 'exact_why')
    return [('%s: CG100+\'s own answer, no message, no crash' % name, frame(s) == frame(NONE) and 'BP ' not in o and 'FAULT' not in o and m and m[0][ASKED] == 0, (m, o[-300:])),
            ('%s: Version > TOOLS says why' % name, w and w[0][-1] == WHY[name], (f, w))]

def swapped(name):
    s = [pic() for _ in range(3)]
    o = A.drv('load=' + state('there', [(FILES[name] or SCRIPT, 'O.TMP')]), *CALC, *SUM, 'panel=' + s[0], *MEM, call('file_rename', 'CGGIAC.CGP', 'G.TMP'),
              *([call('file_rename', 'O.TMP', 'CGGIAC.CGP')] if FILES[name] else []), *AGAIN, 'panel=' + s[1], *MEM,
              *([call('file_delete', 'CGGIAC.CGP')] if FILES[name] else []), call('file_rename', 'G.TMP', 'CGGIAC.CGP'), *AGAIN, 'panel=' + s[2], *MEM)
    m = mems(o)
    return [('%s while it is open: as without it, its memory given back' % name, len(m) == 3 and frame(s[0]) == frame(GOOD) and frame(s[1]) == frame(NONE) and m[1][ASKED] == 1 and not m[1][HELD] and 'FAULT' not in o, (m, o[-300:])),
            ('%s, then the good one is back: found, started, right' % name, len(m) == 3 and frame(s[2]) == frame(GOOD) and m[2][STARTS] == 2, m)]

def closed():
    s = [pic() for _ in range(2)]
    o = A.drv('load=' + state(), *CALC, *SUM, *MEM, call('giac_close'), *MEM, *AGAIN, *MEM, 'panel=' + s[0], call('giac_close'), *MEM, *AGAIN, *MEM, 'panel=' + s[1])
    m = mems(o)
    return [('closed: all of its memory is back', len(m) == 5 and m[1][HELD] == 0 < m[0][HELD], m), ('closed and asked: started again, right', len(m) == 5 and m[2][STARTS] == 2 and m[2][LOOKS] == 1 and frame(s[0]) == frame(GOOD), m),
            ('a second time', len(m) == 5 and m[3][HELD] == 0, m), ('... and right again', len(m) == 5 and m[4][STARTS] == 3 and frame(s[1]) == frame(GOOD), m)]

def memory():
    """Most of the heap taken by a block of ours, so that giac can't start (176 KB of variables, 128 KB to begin with), or can but has no more"""
    eq, r = press(cmd('SOLVE') + 'XTT SQUARE MINUS 9 SHIFT LPAR 0 EXE wait=1500'), []       # (the symbolic maths is open then)
    eq = [call('shut_one', 999)] * 14 + eq        # (V210PACK: Casio's apps, which HOME opened ahead, would be closed for it. The places they
        # leave are free: more blocks take those that giac could use)
    most = int(re.search(r'heap free \d+ largest (\d+)', A.drv('load=' + state(), *CALC, *eq, 'heap=%x' % LD1_START))[1])
    for left, what in ((200 << 10, 'too little memory to start it'), (420 << 10, 'enough to start it and not much more')):
        s, take = [pic() for _ in range(2)], call('kmalloc', most - left, '_ld1')
        block = int(re.findall(r'call ok (-?\d+)', A.drv('load=' + state(), *CALC, *eq, take))[-1]) & 0xffffffff
        more, one = [], call('kmalloc', 128 << 10, '_ld1')      # (then every free piece that holds 128 KB, and no more: one that doesn't fit has the idle
        while left < 300 << 10 and len(more) < 12:              # symbolic maths closed for it. How many there are is the heap's affair: V300HEAP)
            free = int(re.search(r'heap free \d+ largest (\d+)', A.drv('load=' + state(), *CALC, *eq, take, *more, 'heap=%x' % LD1_START))[1])
            if free < (128 << 10) + 64: break
            more.append(one)
        o = A.drv('load=' + state(), *CALC, *eq, take, *more, *AGAIN, *MEM, 'panel=' + s[0], call('kfree', block), *AGAIN, *MEM, 'panel=' + s[1])
        m = mems(o)
        r += [(what + ': an answer, no crash', block > LD1_START and len(m) == 2 and frame(s[0]) in ((frame(NONE),) if left < 300 << 10 else (frame(GOOD), frame(NONE))) and 'FAULT' not in o, (hex(block), m, o[-300:])),
              (what + ', then there is more: right', len(m) == 2 and frame(s[1]) == frame(GOOD), m)]
    return r

def stopped():
    """giac(IFACTOR(10^70+7)) in the Advanced level, stopped by AC"""
    s = pic()
    o = A.drv('load=' + state(), *press('TAN UP OK UP OK DOWN EXE HOME'), *press(cmd('GIAC') + ' '.join('ALPHA ' + LET[c] for c in 'IFACTOR') + ' LPAR 1 0 POW 7 0 RIGHT PLUS 7 RPAR EXE wait=4000'), *MEM, 't0', 'slice=10', 'press=AC', 'trace=10:200',
              'wait=500', *MEM, 'panel=' + s, *press('AC wait=500'), *AGAIN, *MEM, 'panel=' + A.WORK + '/stopped.png')
    m, t = mems(o), [float(x) for x in re.findall(r'^T ([\d.]+) lit', o, re.M)]
    return [('a long sum: AC stops it within half a second', len(m) == 3 and m[0][ASKED] == 0 and m[1][ASKED] == 1 and any(0 < x < 500 for x in t), (m, t)),
            ('... it keeps its memory or is started again: the next sum is right', len(m) == 3 and m[2][ASKED] == 2 and 'FAULT' not in o, (m, o[-300:]))]

JOBS = {'memory': memory, 'stopped': stopped, 'asked': asked_twice, 'moved': moved, 'tidied': tidied, 'written': written, 'closed': closed}
for n in ('missing', *ELSE): JOBS['without ' + n], JOBS['swapped ' + n] = (lambda n=n: without(n)), (lambda n=n: swapped(n))
NONE, GOOD = pic(), pic()
A.drv('load=' + state('missing'), *CALC, *SUM, 'panel=' + NONE)
A.drv('load=' + state(), *CALC, *SUM, 'panel=' + GOOD)
def safe(f):
    try: return f()
    except Exception as e: return [('ran', False, repr(e))]
only = [a for a in sys.argv[1:] if a in JOBS] or JOBS
with ThreadPoolExecutor(int(os.environ.get('CG_PARTS_JOBS', '6'))) as ex:
    for k, r in zip(only, ex.map(lambda k: safe(JOBS[k]), only)):
        for c in r: check(k + ': ' + c[0], *c[1:])
done()
