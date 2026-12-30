#!/usr/bin/env python3
"""v210work: "Why?": OK on a line of a Working says why it is allowed (cas_why.c).

Every line of every sum in v210working_table.txt has a text (or is in NONE, with the reason); the texts fit the box; and the
keys, from HOME: OK lights a line, UP and DOWN move it, OK shows the text, BACK takes the light off, EXE closes, all as it was
for who never presses OK and with the + off.    tests/v210whytest.py [-v]"""
import os, re, sys
import scratch
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for k in [k for k in os.environ if k.startswith('SIM_')]: del os.environ[k]
sys.path.insert(0, '.')
from v210worklib import run, readable
from v210workingtest import table
import critcalcfixtest as K
VERB = '-v' in sys.argv
# lines that only say what is so, not what is done
NONE = [r'^= ', r'^[xuvyYABCUn] ?=', r'^[xuvyABCUn] ?≠', r'^x ?[<>≤≥]', r'^du/dx ?=', r'^dv/dx ?=', r'^dy/du ?=', r'^cos\(2x\) ?= ', r'^dU', r'^dx', r'is prime$', r'^\(\d\) ', r'^Y\+']
good = total = 0
def check(name, ok, info=''):
    global good, total
    total += 1; good += bool(ok)
    if not ok or VERB: print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else ': ' + str(info)))

src = open('../src/cas_why.c', encoding='latin-1').read()
texts = re.findall(r'^    \{ "((?:[^"\\]|\\.)*)", "((?:[^"\\]|\\.)*)", (?:NULL|"[^"]*") \},$', src, re.M)
length = lambda t: len(re.sub(r'\\x[0-9a-f]{2}', '.', t))
check('the table is read', len(texts) > 100, len(texts))
for l, t in texts: check('fits: ' + l, length(t) <= 122 and t.endswith('.'), length(t))

# the other languages (cgos/lang): the box takes "Why?" and five lines of 286 dots, broken at spaces (popup.c, message_long)
sys.path.insert(0, '../tools')
import langlist, langpack
WIDE = langlist.widths()
def lines(t):
    n, w = 1, 0
    for word in re.sub(rb'[\xe5\xe6].', b'\xff', t, flags=re.S).split(b' '):
        x = sum(WIDE[c] if c < 128 else 10 for c in word)
        if w and w + WIDE[32] + x > 286: n += 1; w = x
        else: w += x + (WIDE[32] if w else 0)
    return n
if WIDE:
    for lang in langpack.CODES[1:]:
        have = dict(langpack.table(lang))
        for l, t in texts:
            en = langpack.bare(re.sub(rb'\\x([0-9a-f]{2})', lambda m: bytes([int(m[1], 16)]), t.encode('latin-1')))
            check('%s fits: %s' % (lang, l), en in have and lines(have[en] + b'.') <= 5, lines(have[en] + b'.') if en in have else 'no translation')
else: print('skipped 1: the languages: no OS image for the widths')

def whys(cmd, **env):
    out = []
    for l in run([cmd], SIM_DEG='1', SIM_WORKWHY='1', **env).split(b'\n'):
        if l.startswith(b'    | '): out.append([readable(l[6:]), ''])
        elif l.startswith(b'    ? '): out[-1][1] = readable(l[6:])
    return out
jobs = [c for c, _ in table()]
with ThreadPoolExecutor(8) as ex: got = list(ex.map(whys, jobs))
for c, rows in zip(jobs, got):
    bad = [r for r, y in rows if not y and not any(re.search(p, r) for p in NONE)]
    check('every line of ' + c, rows and not bad, bad)
    if VERB:
        for r, y in rows: print('       %-60s %s' % (r, y or '-'))

# a line in another language has the reason of the English one
with ThreadPoolExecutor(8) as ex: fr = list(ex.map(lambda c: whys(c, SIM_LANG='fr', SIM_LANGDIR='../sim/build'), jobs))
for c, a, b in zip(jobs, got, fr): check('in French, the reasons of ' + c, [y for _, y in a] == [y for _, y in b] and [r for r, _ in a] != [r for r, _ in b], b)

# lines of other Workings that begin like one in the table and mean something else: no reason, or their own
import ctypes, subprocess, tempfile
so = os.path.join(tempfile.mkdtemp(prefix='v210why'), 'why.so')
subprocess.run(['gcc', '-shared', '-fPIC', '-w', '-I', '../src', '-I', '../../lib', '-I', '../sim', '-o', so, '../src/cas_why.c'], check=True)
lib = ctypes.CDLL(so); lib.cas_why_of.restype = ctypes.c_bool
def why_of(l):
    b = ctypes.create_string_buffer(200)
    return b.value.decode('latin-1') if lib.cas_why_of(l.encode('latin-1'), b, 200) else ''
for l in ('So n is even.', 'So the area is in 2 parts:', 'Rejected: no way on from S1 with a', 'Rejected: not real', 'Subtract: S - rS = a - ar', "Subtract by adding -B: flip B's bits, add 1",
          'Add the two, term by term: each pair makes 2a+(n-1)d', 'Add P(X=x) for the values of x asked', 'The others: 1-0.3=0.7 in all', 'Turning point: gradient 0.', 'Try a value between them',
          'Critical values 0.2, 3.1', '= 2x+cos(x)', '= 1-P(X<3)', 'Fails the condition: x = 2', 'Take out factors by rows and columns', 'Put in the values: 3 = 2a+1, so a = 1', 'Repeats every 360', 'Roots: 2, 3', 'Root at x = 2',
          'tan is undefined there', 'sin(x) = 2', 'cos C < 0, so C is obtuse', 'F(x) = 1, x>3', 'y = mx + k', 'Put f(x) in place of x in g:'):
    check('no reason for: ' + l, not why_of(l), why_of(l))
for l, w in (('F(r+1)-F(r) = 2r+1', 'cancels'), ('Same base: k log a = log a^k, log a + log b = log ab', 'Laws of logs'), ('Chain rule: dx/dt=(dy/dt)/(dy/dx)', 'chain'), ('= x+c', 'any number'),
             ('Subtract 3 from both sides: 2x < 8', 'smaller'), ('R2-3R1: 1', 'column 0'), ('R1 \xb9 2: 1', 'divided')):
    check('its own reason: ' + l, w in why_of(l), why_of(l))

W = K.WORK
Q = K.SOLVE + '2x+3=11);' + W
last = lambda k, **kw: K.play(k, **kw)
flat = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())
plain, lit, down, box, back, shut = (last(Q + k) for k in ('', '{OK}', '{OK}{DOWN}', '{OK}{DOWN}{OK}', '{OK}{BACK}', '{OK};'))
check('the hint', 'OK: Why?' in plain[1], plain[1])
check('OK lights a line', plain[3] != lit[3])
check('DOWN goes to the next', lit[3] != down[3])
check('OK says why', flat('It undoes the multiplying.') in flat(box[1]), box[1])
check('BACK takes the light off, the Working stays', back[3] == plain[3])
check('EXE closes', 'Working:' not in shut[1], shut[1])
check('BACK in the box: back to the line', last(Q + '{OK}{DOWN}{OK}{BACK}')[3] == down[3])
check('DOWN at the last line stays', last(Q + '{OK}{DOWN}{DOWN}{DOWN}')[3] == down[3])
check('UP goes back', last(Q + '{OK}{DOWN}{UP}')[3] == lit[3])
v = last(Q, vanilla=True)
check('the + off: no such words', 'Why' not in v[1], v[1])
print('passed %d of %d' % (good, total))
sys.exit(good != total)
