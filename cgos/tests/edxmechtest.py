#!/usr/bin/env python3
"""EDXMECH: Edexcel's mechanics and vectors in Solve a Question (src/x_mech.c), REPORT-edx-mech.md.
    tests/edxmechtest.py [-v]
1. papers     9MA0 questions of June 2022, 2023 and 2024 (paper 32, and the vectors of papers 1 and 2), key by key from
              HOME: the mark scheme's answers, and the lines its method marks want in the Working
2. by hand    other questions of the same types, worked by hand (each with its sum beside it)
3. refusals   what can't be done, or doesn't fit, says so: no letter is read as 0, no way of moving is assumed
4. words      the new types are found from HOME by the question's words
5. AQA        the same types with AQA: its own forms, no new types
Prints 'passed N of M'."""
import os, re, sys, subprocess, tempfile
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from said import Said
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = '../sim/build/sim'
V = '-v' in sys.argv
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:600]))

LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def word(w): return [LET[c] if c != ' ' else 'DOT' for c in w.upper()]
def tok(s):
    """a typed expression as keys: frac{a}{b}, ^{a} (templates), ln( tan(, digits"""
    out, i = [], 0
    def grp(i):
        d, j = 1, i + 1
        while d: d += {'{': 1, '}': -1}.get(s[j], 0); j += 1
        return s[i + 1:j - 1], j
    while i < len(s):
        if s.startswith('frac', i):
            a, i = grp(i + 4); b, i = grp(i)
            out += ['FRAC'] + tok(a) + ['DOWN'] + tok(b) + ['RIGHT']
        elif s.startswith('atan(', i): out += ['SHIFT', 'TAN']; i += 5
        elif s.startswith('ln(', i): out += ['SHIFT', 'EXP']; i += 3
        elif s[i] == '^': a, i = grp(i + 1); out += ['POW'] + tok(a) + ['RIGHT']
        else:
            m = {'+': 'PLUS', '-': 'MINUS', '(': 'LPAR', ')': 'RPAR', '.': 'DOT', 'x': 'XTT', '²': 'SQUARE'}.get(s[i], s[i])
            out += {'=': ['SHIFT', 'LPAR'], 't': ['ALPHA', 'DIV'], 'y': ['ALPHA', 'MINUS']}.get(s[i], [m])
            i += 1
    return out

REP = {b'\xe5\xc2': '²', b'\xe5\xc3': '³', b'\x87': '-', b'\xb9': '÷', b'\xa9': '×', b'\xe6\x47': 'θ', b'\xe6\x4f': 'π', b'\x86': '√',
       b'\x9c': '°', b'\xe6\x4b': 'μ', b'\xe6\x51': 'σ', b'\x10': '≤', b'\x12': '≥', b'\x11': '≠', b'\xe6\xc4': '∩', b'\xe6\xc3': '∪',
       b'\xe5\xd1': '₁', b'\xe5\xd2': '₂', b'\xe5\xd3': '₃', b'\xc2': 'x̄', b'\x90': 'x', b'\xe6\xb1': '≈', b'\xe5\xbe': '±', b'\xe5\xbf': '∓',
       b'\xe5\x51': 'Σ', b'\xe5\xde': 'ₙ', b'\x7f\x53': '∞', b'\xe6\x91': '→', b'\xe5\x94': '…', b'\xe6\xbb': '∫'}
def decode(t):
    b = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), t).encode('latin-1')
    out, i = [], 0
    while i < len(b):
        if b[i:i + 2] in REP: out.append(REP[b[i:i + 2]]); i += 2
        elif b[i:i + 1] in REP: out.append(REP[b[i:i + 1]]); i += 1
        else: out.append(chr(b[i])); i += 1
    return ''.join(out)

def run(ks, board=1, **env):
    e = dict(os.environ)
    for k in ('SIM_VANILLA', 'SIM_STORE', 'SIM_RAD', 'SIM_LOWER', 'SIM_THEME', 'SIM_FULL', 'SIM_SLOW', 'SIM_BOARD', 'SIM_ONBOARD'): e.pop(k, None)
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1')
    if board is not None: e['SIM_BOARD'] = str(board)
    e.update(env)
    p = subprocess.run([SIM] + (ks.split() if isinstance(ks, str) else ks), capture_output=True, timeout=300, env=e)
    log = p.stderr.decode('latin-1')
    frames, cur, work = [], [], []
    for l in log.split('\n'):
        if l.startswith('KEY '): frames.append(cur); cur = []
        elif l.startswith('WORK '): work.append(decode(l[5:]))
        else:
            m = re.match(r'(TEXT|MATH|FIELD) (-?\d+) (-?\d+) (.*)$', l)
            if m: cur.append((int(m[2]), int(m[3]), decode(m[4])))
    frames.append(cur)
    return {'rc': p.returncode, 'frame': p.stdout, 'frames': frames, 'last': frames[-1], 'texts': [t for x, y, t in frames[-1]], 'work': work}
def par(f, xs):
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as ex: return list(ex.map(f, xs))
def joined(r): return ' | '.join(r['texts'])

tok0 = tok
def tok(s):
    """tok with letters in it too (ALPHA and the letter's key)"""
    out, i = [], 0
    def upto(j):
        """the end of the {...} that starts at j"""
        d = 0
        while True:
            d += {'{': 1, '}': -1}.get(s[j], 0)
            j += 1
            if not d: return j
    while i < len(s):
        if s.startswith('frac{', i):
            j = upto(i + 4); k = upto(j)
            out += ['FRAC'] + tok(s[i + 5:j - 1]) + ['DOWN'] + tok(s[j + 1:k - 1]) + ['RIGHT']; i = k
        elif s.startswith('^{', i): j = upto(i + 1); out += ['POW'] + tok(s[i + 2:j - 1]) + ['RIGHT']; i = j
        else: out += ['ALPHA', LET[s[i].upper()]] if s[i].isalpha() and s[i] not in 'x²' else tok0(s[i]); i += 1
    return out

N = None
PICK = ['HOME', 'CATALOG'] + word('question') + ['EXE']
def form(t, *f):
    """a type by its words, its fields: None left as it is, a number: that many DOWN in a choice, else typed; then the Result tab"""
    ks = PICK + word(t) + ['EXE']
    for v in f: ks += ['DOWN'] if v is None else ['EXE'] + ['DOWN'] * v + ['EXE'] if isinstance(v, int) else tok(v) + ['EXE']
    return ks + ['NEXTTAB']
def every(ks, board=1):
    """the answers (the Result tab scrolled) and the Working"""
    r = run(ks + ['DOWN'] * 30, board)
    return ' | '.join(t for f in r['frames'][len(ks):] for x, y, t in f), '\n'.join(run(ks + ['TOOLS', 'EXE'], board)['work'])
SL, PJ, LD, VA, FM, ST, VP, VL = 'slope', 'projectile', 'ladder', 'variable', 'forces as', 'speed time graph', 'vectors points', 'vectors line'

#--- 1. the papers: (question, keys, answers, lines) -------------------------------------------------------------------
PAPERS = [
    ('Jun22 P32 Q1', form(VA, 1, '3t²', '-6t^{frac{1}{2}}', '4', N, N, '1', '-4', '1'), ['s=-62i+24j m'], ['c=-63', 'c=28', 's=(t³-63)i']),
    ('Jun22 P32 Q2a', form(SL, 3, 'frac{3}{4}', '5', 1, 3, N, N, N, N, '68.6'), ['P=49 N', 'F=9.8 N', 'Friction acts down the slope'], ['R=mg cos θ+P sin θ', 'P cos θ=mg sin θ+F']),
    ('Jun22 P32 Q2b', form(SL, 3, 'frac{3}{4}', '5', 3, 0, N, N, '0.5'), ['a=1.96 m/s²', '(down the slope)'], ['F=0.5×39.2', 'mg sin θ-F=ma']),
    ('Jun22 P32 Q3a', form(FM, '4', '-1', 'l', 'm', N, N, 1, '3', '1'), ['l-3m+7=0'], ['R=(l+4)i+(m-1)j N', '(l+4)÷(3) = (m-1)÷(1)']),
    ('Jun22 P32 Q3b', form(FM, '4', '-1', '2', 'm', N, N, 1, '3', '1', '4', N, N, '4'), ['m=3', 'Distance from the start=12.6 m'], ['a=1.5i+0.5j m/s²', 's=12i+4j m']),
    ('Jun22 P32 Q4', form(LD, 1, 2, 'frac{3}{5}', '2a', N, N, N, '2m', '1.5a'), ['T=', '(6)÷(5)', '(57)÷(25)', '(8)÷(19)'], ['T×2a=Mg×a cos θ+2Mg×1.5a cos θ', 'T=2Mg cos θ', 'Up: R+T cos θ=Mg+2Mg', 'F=T sin θ', 'T=(6)÷(5)Mg', 'R=(57)÷(25)Mg', '(24)÷(25)Mg≤μ×(57)÷(25)Mg']),
    ('Jun22 P32 Q5a', form(PJ, N, 0, N, N, N, N, N, N, N, N, N, '120'), ['U² sin θ cos θ=588'], ['120=U cos θ×t', '0=U sin θ×t']),
    ('Jun22 P32 Q5bc', form(PJ, N, 0, N, N, N, N, N, N, N, N, N, '120', '10'), ['U²=1960', 'U=44.3 m/s'], ['U² sin²θ=196', 'air resistance']),
    ('Jun23 P32 Q2', form(SL, 0, '0', '5', 4, 1, '28', N, N, '1.4'), ['R=49 N', 'F=21 N', '(3)÷(7)'], ['28-F=5×1.4', '21=μ×49']),
    ('Jun23 P32 Q3b', form(VA, 1, 't²-3t+7', '2t²-3', N, N, N, N, N, N, 2, 2, '1', '1'), ['t=2 s'], ['t²-3t+7 = 2t²-3', 'Not t=-5']),
    ('Jun23 P32 Q3c', form(VA, 1, 't²-3t+7', '2t²-3', N, N, N, N, N, N, 3, 4, '1', '0'), ['t=1.5 s'], ['a=(2t-3)i+4tj', '2t-3 = 0']),
    ('Jun23 P32 Q4', form(VA, 2, '2.4', '1', N, '-16', '-3', '44', '-10', N, 1, 0, '4'), ['t=3.33 s', 't=10 s'], ['i part: ', 's=4i+10j']),
    ('Jun23 P32 Q5', form(PJ, '28', 0, N, N, N, N, N, '40', '20'), ['(10)÷(7cos(θ))', 'tan²θ-4 tan θ+3=0', 'tan θ=1 or 3', 'Greatest possible H=36 m'], ['20=40 tan θ-10(1+tan²θ)', 'wind and spin']),
    ('Jun23 P32 Q6', form(LD, 0, 3, 'frac{3}{4}', '2a'), ['(2)÷(3)', '(√(13))÷(3)Mg', 'F: towards the wall'], ['S×2a sin θ=Mg×a cos θ', 'S=(1)÷(2)Mg cot θ', 'so S is larger']),
    ('Jun24 P32 Q1', form(SL, 0, '0', '0.5', 5, 1, N, N, 'frac{2}{7}'), ['R=4.9 N', 'P=1.4 N'], ['F=(2)÷(7)×4.9']),
    ('Jun24 P32 Q2', form(ST, '0', '4', '10', N, '14', N, '0', '6', N, N, N, '200'), ['a=2.5 m/s²', 'Distance in the first 18 s=160 m', 'End speed=3.33 m/s'], ['(triangle)', '(rectangle)', '(trapezium)', ' = 200']),
    ('Jun24 P32 Q3', form(SL, 3, 'frac{5}{12}', N, 3, 0), ['(12)÷(13)mg', '(g)÷(13)(5-12μ)'], ['R=mg cos θ', 'mg sin θ-F=ma', 'μ≥(5)÷(12): it stays at rest']),
    ('Jun24 P32 Q4a', form(VA, 0, 'ct^{frac{1}{2}}', '-frac{3}{8}t²', N, N, N, N, N, '4', 1, 5, '135'), ['c=3', 'Speed=3.09 m/s'], ['s=2ci-6j', '-1 = (2c)÷(-6)']),
    ('Jun24 P32 Q4c', form(VA, 0, '3t^{frac{1}{2}}', '-frac{3}{8}t²', N, N, N, N, N, N, 3, 3, '-1', '-27'), ['t=9 s'], []),
    ('Jun24 P32 Q5', form(PJ, '35', 3, 'frac{3}{4}'), ['R=120 m', 'H=22.5 m', '(x²)÷(160)'], ['x=35×0.8×t', 'y = (3)÷(4)x-(x²)÷(160)']),
    ('Jun24 P32 Q6', form(LD, 1, 3, 'frac{4}{3}', '2a', '1.5a'), ['(2)÷(5)', '(8)÷(19)'], ['T×1.5a=Mg×a cos θ', 'T=(2)÷(5)Mg', 'R=Mg-(2)÷(5)Mg×0.6']),
    ('Jun22 P1 Q9', form(VP, N, N, N, N, '2', '3', '-4', '5', '0', '-2'), ['√(29)', '√(517)', 'ABC is isosceles'], ['AB=2i+3j-4k', '|AC|=√(29)']),
    ('Jun22 P2 Q13a', form(VP, N, '4', '-3', '5', '0', '4', '6', '-16', 'p', '10'), ['p=32'], ['AB=-4i+7j+k', 'k=5']),
    ('Jun22 P2 Q13b', form(VL, N, N, N, '0', '4', '6', '-16', '32', '10', '4', '-3', '5'), ['OD=20j+30k', '10√(13)'], []),
    ('Jun23 P2 Q6', form(VP, N, '12', '0', N, '0', '16', N, '50', '136', N, '22', '24'), ['a trapezium', '176+28√(17)'], ['AD=0.2 BC: parallel']),
    ('Jun24 P2 Q7a', form(VP, N, '2', '-3', '5', '5', '6', '8'), ['AB=3i+9j+3k'], ['AB=OB-OA']),
]
#--- 2. by hand ----------------------------------------------------------------------------------------------------------
HAND = [
    # P=4x9.8(sin30+0.25cos30)=19.6+8.487
    ('about to slip up, 30 degrees', form(SL, 0, '30', '4', 6, 1, N, N, '0.25'), ['P=28.1 N', 'F=8.49 N'], ['P=mg sin θ+F']),
    # 0.8P+0.5(15.68+0.6P)=11.76: P=3.92/1.1
    ('held by a horizontal force', form(SL, 3, 'frac{3}{4}', '2', 5, 3, N, N, '0.5'), ['P=3.56 N', 'R=17.8 N', 'F=8.91 N'], ['R=mg cos θ+P sin θ']),
    # a=-(0.6+0.5x0.8)g
    ('sent up a slope, no mass given', form(SL, 1, 'frac{3}{5}', N, 4, 0, N, N, '0.5'), ['a=-9.8 m/s²', 'slowing down'], ['a=-g']),
    # R=29.4cos20-30sin15, a=(30cos15-29.4sin20-0.3R)/3
    ('pulled up at an angle', form(SL, 0, '20', '3', 4, 4, '30', '15', '0.3'), ['R=19.9 N', 'a=4.32 m/s²'], []),
    # mg cos x 1 > mg sin: 9.8x5/13
    ('let go, friction enough', form(SL, 3, 'frac{5}{12}', '1', 2, 0, N, N, '1'), ['It stays at rest: a=0', 'F=3.77 N'], ['Not more than the greatest friction']),
    # 20-19.6sin20=13.30>1.84
    ('let go, pulled up', form(SL, 0, '20', '2', 2, 1, '20', N, '0.1'), ['It slides up the slope', 'a=5.73 m/s²'], []),
    ('the steepest slope', form(SL, 0, N, '2', 5, 0, N, N, '0.75'), ['θ=36.9°'], ['so tan θ=μ=0.75']),
    # sin2t=80x9.8/900
    ('range and U: two angles', form(PJ, '30', 0, N, N, N, N, N, N, N, N, N, '80'), ['θ=30.3°', 'θ=59.7°'], ['sin 2θ=0.87111']),
    # at 45: U^2=g40^2/(2x0.5x20)
    ('U from a point', form(PJ, N, 0, '45', N, N, N, N, '40', '20'), ['U=28 m/s'], ['U²=784']),
    ('a point out of reach', form(PJ, '10', 0, N, N, N, N, N, '40', '20'), ['It can\'t reach that point'], []),
    # t=(25+sqrt(625+49))/9.8
    ('velocity as a column, from a height', form(PJ, N, 0, N, '40', '25', '2.5'), ['t=5.20 s', 'R=208 m', 'H=34.4 m'], []),
    ('all in letters', form(PJ, 'u', 0), ['tan θ', '(1+tan²θ)'], ['y=U sin θ×t']),
    # dropped level at 15: t=sqrt(40/9.8)
    ('thrown level', form(PJ, '15', 0, '0', N, N, '20'), ['t=2.02 s', 'R=30.3 m', 'Landing speed=24.8 m/s'], []),
    ('ladder in newtons', form(LD, 0, 0, '60', '6', N, '200', N, '700', '4'), ['S=327 N', 'R=900 N', '(17√(3))÷(81)'], ['S×6 sin θ=200×3 cos θ+700×4 cos θ']),
    # 300x6x2=600+800d
    ('how far up a ladder', form(LD, 0, 3, '2', '6', N, '200', N, '800', N, '0.3'), ['d=3.75'], ['S=F=μR=0.3×1000']),
    ('ladder, the angle a letter', form(LD, 0, 0, N, '2a'), ['cot θ'], ['S=(1)÷(2)Mg cot θ', 'μ=0.5 cot θ']),
    ('ladder, the least angle', form(LD, 0, 0, N, '2a', N, N, N, N, N, '0.4'), ['θ=51.3°'], ['tan θ=1.25']),
    ('centre of mass not in the middle', form(LD, 0, 3, 'frac{3}{4}', '2a', N, N, '1.2a'), ['(4)÷(5)'], ['Mg×1.2a cos θ', 'S=(4)÷(5)Mg']),
    ('at rest twice', form(VA, 1, 't²-4t+3', N, N, N, N, '0', N, N, 2, 0, '0'), ['t=1 s', 't=3 s'], ['s=1.33 m']),
    # tan30=2t/3
    ('on a bearing of 030', form(VA, 1, '2t', '3', N, N, N, N, N, N, 2, 5, '30'), ['t=0.866 s'], ['c₁']),
    ('a direction below -i', form(FM, '-1', '-27'), ['Direction: 87.9° below -i', '182°'], ['tanθ=27÷1']),
    ('equilibrium, two letters', form(FM, '3', 'p', 'q', '-2', '1', '5', 5), ['q=-4', 'p=-3'], []),
    ('the opposite way is not that way', form(FM, '-3', '-1', N, N, N, N, 1, '3', '1'), ['R does not act that way'], []),
    # 12t/2+24t+6t=36t=288
    ('stages with a letter', form(ST, '0', 't', '12', N, '2t', N, '0', 't', '0', N, N, '288'), ['t=8', 'Distance in the first 24 s=240 m'], ['Total distance']),
    # t3=40-10root6
    ('stages: V from time and distance', form(ST, '0', N, 'v', '0.5', N, N, '0', N, '0', '-1', '120', '1500'), ['End speed=15.5 m/s', 'Time=73.5 s'], []),
    # 20+140+3(10+v)=k
    ('stages, the total a letter', form(ST, '0', '4', '10', N, '14', N, '0', '6', N, N, N, 'k'), ['(k)÷(3)-(190)÷(3)'], ['v₃ = (k)÷(3)-(190)÷(3)']),
    # H=k+(20 sin30)²/19.6=k+250/49
    ('thrown from a height k', form(PJ, '20', 0, '30', N, N, 'k'), ['(250)÷(49)'], ['H=k+(250)÷(49)', '-k=20×sin 30°×t']),
    ('p for a straight line', form(VP, N, '1', '2', '3', '3', '5', '7', '7', 'p', '15'), ['p=11', 'type its value'], ['k=3']),
    ('never a straight line', form(VP, N, '0', N, N, '1', '1', N, '2', 'p', '1'), ['Never in a straight line'], []),
    ('in a straight line', form(VP, N, '1', '1', '1', '2', '2', '2', '3', '3', '3'), ['A, B, C are in a straight line'], []),
    # 1+2k=7-m, 2+6k=1+2m: k=1.1
    ('a point on a line, two dimensions', form(VL, '1', '2', N, '3', '8', N, '7', '1', N, '-1', '2'), ['OD=3.2i+8.6j'], ['μ=3.8']),
    # s=5p+3x25/2 (V110MATHS2: letters in it now)
    ('constant acceleration in p', form('constant acceleration', N, 'p', N, '3', '5'), ['5p+(75)÷(2)', 'p+15'], []),
    ('no such point', form(VL, N, N, N, '1', '0', '0', '0', '1', '0', '0', '0', '1'), ['No such point D'], []),
]
for (n, k, ans, wk), (a, w) in zip(PAPERS + HAND, par(lambda q: every(q[1]), PAPERS + HAND)):
    check(n + ': the answers', all(s in a for s in ans), ([s for s in ans if s not in a], a[:400]))
    if wk: check(n + ': the method', all(s in Said(w) for s in wk), ([s for s in wk if s not in Said(w)], w[:500]))
W = {q[0]: w for q, (a, w) in zip(PAPERS + HAND, par(lambda q: every(q[1]), PAPERS + HAND))}
check('no angle while a letter is unknown', 'BAC' not in W['p for a straight line'])
check('p is not shown when it is never a line', 'p=2' not in W['never a straight line'])

#--- 3. refusals -----------------------------------------------------------------------------------------------------------
NO = [('no way of moving chosen', form(SL, 0, '30', '2'), 'choose how it moves'), ('P without a direction', form(SL, 0, '30', '2', 3, 0, '5'), 'choose which way P acts'),
      ('an acceleration at rest', form(SL, 0, '30', '2', 1, 0, N, N, N, '2'), 'It has an acceleration'), ('sin θ=2', form(SL, 1, '2', '2', 3), 'Range ERROR'),
      ('values that fight', form(SL, 0, '10', '2', 3, 0, N, N, N, '5'), 'Friction is negative'), ('U, θ and the range', form(PJ, '20', 0, '30', N, N, N, N, N, N, N, N, '10'), 'Too Many Values'),
      ('only a height', form(PJ, N, 0, N, N, N, N, N, N, N, N, N, N, '10'), 'Give U or θ'), ('lengths in two letters', form(LD, 0, 0, '60', '2a', N, N, 'b'), 'the same letter'),
      ('a load, not where', form(LD, 0, 0, '60', '2a', N, N, N, '2'), 'Load from A'), ('two unknown letters', form(VA, 1, 'ct+d', N, N, N, N, N, N, N, 2, 0, '0'), 'Another letter'),
      ('stages out of order', form(ST, '0', N, N, N, '5'), 'in order'), ('stages that fight', form(ST, '0', '4', '10', '3'), "don't fit together"),
      ('two points the same', form(VP, N, '1', '1', '1', '1', '1', '1', '3', '3', '3'), 'the same')]
for (n, k, s), r in zip(NO, par(lambda q: run(q[1], 1), NO)): check(n + ': says why', s in joined(r), joined(r))

#--- 4. words, 5. AQA --------------------------------------------------------------------------------------------------------
FIND = [('speed time graph', 'Speed-Time Graph: Stages'), ('decelerates', 'Speed-Time Graph: Stages'), ('vector extended', 'Vectors: Point on a Line'), ('ladder', 'Ladder: Rod on Rough Ground')]
for (q, s), r, z in zip(FIND, par(lambda f: run(['HOME', 'CATALOG'] + word(f[0]), 1), FIND), par(lambda f: run(['HOME', 'CATALOG'] + word(f[0]), 0), FIND)):
    check('HOME search %s' % q, s in joined(r), joined(r))
    check('AQA: %s finds no new type' % q, s not in joined(z), joined(z))
for t in (SL, PJ, VA, FM, VP):
    a, b = joined(run(PICK + word(t) + ['EXE'], 1)), joined(run(PICK + word(t) + ['EXE'], 0))
    check('AQA: its own form for %s' % t, 'Its value' not in b and 'Through x' not in b and (a != b or t in (VA, FM, VP)), b)
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
