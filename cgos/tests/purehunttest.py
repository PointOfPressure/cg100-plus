#!/usr/bin/env python3
"""EDXFIX6, EDXFIX9: wrong and misleading answers of the A-level pure tools, on both boards: R form with 2x, x/2 or a phase, the
discriminant's positive and equal roots, a trig range in the other unit, false lines, fields typed and not used.
tests/purehunttest.py [-v] [-k WORD] [--show]
Keys from HOME; the answers were worked by hand, never the program's own.  Prints 'passed N of M'."""
import math, os, re, subprocess, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
V, SHOW = '-v' in sys.argv, '--show' in sys.argv
ONLY = sys.argv[sys.argv.index('-k') + 1] if '-k' in sys.argv else ''
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:600]))

LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def word(w): return [LET[c] if c != ' ' else 'DOT' for c in w.upper()]
SYM = 'CATALOG UP EXE UP EXE'.split()          # Catalog > All > Symbol: sqrt ^ { } != < > <= >=
REL = {c: SYM + ['DOWN'] * (4 + k) + ['EXE'] for k, c in enumerate('≠<>≤≥')}
ABS = 'CATALOG DOWN DOWN DOWN EXE EXE'.split() # Catalog > Numeric Calc > Absolute Value (its template)
NAMES = (('sin(', ['SIN']), ('cos(', ['COS']), ('tan(', ['TAN']), ('ln(', ['SHIFT', 'EXP']), ('pi', ['SHIFT', '7']), ('theta', ['SHIFT', '2']))
def tok(s):
    """a typed expression as keys: frac{a}{b}, sqrt{a}, e^{a}, ^{a} (templates); x the x key, capitals ALPHA's letters"""
    out, i = [], 0
    def grp(i):
        d, j = 1, i + 1
        while d: d += {'{': 1, '}': -1}.get(s[j], 0); j += 1
        return s[i + 1:j - 1], j
    s = s.replace(' ', '')
    while i < len(s):
        if s.startswith('frac{', i):
            a, i = grp(i + 4); b, i = grp(i)
            out += ['FRAC'] + tok(a) + ['DOWN'] + tok(b) + ['RIGHT']; continue
        if s.startswith('sqrt{', i): a, i = grp(i + 4); out += ['SQRT'] + tok(a) + ['RIGHT']; continue
        if s.startswith('e^{', i): a, i = grp(i + 2); out += ['EXP'] + tok(a) + ['RIGHT']; continue
        if s.startswith('abs{', i): a, i = grp(i + 3); out += ABS + tok(a) + ['RIGHT']; continue
        for n, k in NAMES:
            if s.startswith(n, i): out += k; i += len(n); break
        else:
            c = s[i]
            if c == '^': a, i = grp(i + 1); out += ['POW'] + tok(a) + ['RIGHT']; continue
            if c in REL: out += REL[c]
            elif c.isupper(): out += ['ALPHA', LET[c]]
            else: out += {'=': ['SHIFT', 'LPAR'], ',': ['COMMA']}.get(c, [{'+': 'PLUS', '-': 'MINUS', '(': 'LPAR', ')': 'RPAR', '.': 'DOT', 'x': 'XTT', '²': 'SQUARE', '*': 'MUL', '/': 'DIV'}.get(c, c)])
            i += 1
    return out

REP = {b'\xe5\xc2': '²', b'\xe5\xc3': '³', b'\x87': '-', b'\xb9': '÷', b'\xa9': '×', b'\xe6\x47': 'θ', b'\xe6\x4f': 'π', b'\x86': '√',
       b'\x9c': '°', b'\x10': '≤', b'\x12': '≥', b'\x11': '≠', b'\xe6\xc3': '∪', b'\xe5\xd0': '₀', b'\xe5\xd1': '₁', b'\xe5\xd2': '₂', b'\xe5\xd3': '₃', b'\xe5\xd4': '₄',
       b'\x90': 'x', b'\xe6\xb1': '≈', b'\xe5\xbe': '±', b'\xe5\xde': 'ₙ', b'\x7f\x53': '∞', b'\xe6\x91': '→', b'\xe5\xca': '⁻¹', b'\xe6\xbb': '∫', b'\xe6\x40': 'α'}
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
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_BOARD=str(board), **env)
    p = subprocess.run([SIM] + (ks.split() if isinstance(ks, str) else ks), capture_output=True, timeout=300, env=e)
    frames, cur, work = [], [], []
    for l in p.stderr.decode('latin-1').split('\n'):
        if l.startswith('KEY '): frames.append(cur); cur = []
        elif l.startswith('WORK '): work.append(decode(l[5:]))
        else:
            m = re.match(r'(TEXT|MATH|FIELD) (-?\d+) (-?\d+) (.*)$', l)
            if m: cur.append(decode(m[4]))
    frames.append(cur)
    return {'rc': p.returncode, 'frame': p.stdout, 'frames': frames, 'texts': frames[-1], 'work': work}
def par(f, xs):
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as ex: return list(ex.map(f, xs))
def joined(r): return ' | '.join(r['texts'])

PICK = ['HOME', 'CATALOG'] + word('question') + ['EXE']
def every(ks, board=1, **env):
    """the answers (all of them: the Result tab scrolled) and the Working"""
    r = run(ks + ['DOWN'] * 16, board, **env)
    return ' | '.join(t for f in r['frames'][len(ks):] for t in f), '\n'.join(run(ks + ['TOOLS', 'EXE'], board, **env)['work'])
def form(t, *f):
    """a type by its words, its fields: None left as it is, a number: that many DOWN in a choice, else typed; then the Result tab"""
    ks = PICK + word(t) + ['EXE']
    for v in f: ks += ['DOWN'] if v is None else ['EXE'] + ['DOWN'] * v + ['EXE'] if isinstance(v, int) else tok(v) + ['EXE']
    return ks + ['NEXTTAB']
def cmd(w, *args): return ['HOME', 'CATALOG'] + word(w) + ['EXE'] + sum((tok(v) + ['EXE'] for v in args), []) + (['EXE'] if len(args) > 1 else [])
R, DISC, TRIG, TAN, CIR, SEQ, RATES, FG = 'r sin', 'discriminant', 'trig eq', 'tangent and', 'circle c', 'sequence p', 'connected rates', 'functions f and g'
def solve(t): return 'HOME CATALOG MUL 9 RPAR 2 SQUARE DOT SQUARE PLUS XTT SQRT DIV EXE EXE RIGHT'.split() + tok(t) + ['EXE']      # (the first key after the pop-up is lost)
SP = 'stationary points'
REG = '0.1 0.2 0.15 0.05 0.1 0.08 0.12 0.2'.split()      # Venn Diagram's rows: A B C AB AC BC ABC outside
DISCX = ['HOME', 'CATALOG'] + word('discrete random') + 'DOWN DOWN EXE 1 0 COMMA 2 0 COMMA 3 0 COMMA 4 0 COMMA 5 0 EXE'.split() + ' COMMA '.join('ALPHA LPAR DIV %d 0' % k for k in range(1, 6)).split() + ['EXE', 'NEXTTAB']
SHOWN = PICK + word(SP) + ['EXE'] + 'FRAC 1 2 XTT SQUARE PLUS XTT MINUS 1 6 SQRT XTT RIGHT DOWN 4 XTT SQRT XTT RIGHT RIGHT EXE EXE DOWN EXE DOWN DOWN DOWN'.split()     # typed is dy/dx; Show it is at=
Qs = [  # (question, board 0 AQA, 1 Edexcel, 2 both; keys, answers, lines of the Working, what must not be there[, Radian])
    ('3sin 2x+4cos 2x', 2, form(R, '3sin(2x)+4cos(2x)', 0, *[None] * 7), ['5sin(2x+53.13', 'Max=5 at x=18.43', 'Min=-5 at x=108.43'], ['2x=36.86989765°, so x=18.43494882°'], ['at x=36.8', 'at x=216.8', 'where x=2x']),
    # 9MA0/02 October 2020, sat blind: 13(a), 7(b), 11, 16
    ('range with ln in the bottom', 2, cmd('fnrange', 'frac{3ln(x)-7}{ln(x)-2},0,100'), [], ['undefined at x = 0 and x = e²', '3, ∞)'], ['-∞<f(x)<∞'], 1),
    ('range, rt x: 1/2 and not 0.5000026', 2, cmd('fnrange', 'frac{sqrt{x}+2}{2sqrt{x}-3},0'), [], ['(-∞, -(2)÷(3)] ∪ ((1)÷(2), ∞)'], ['0.50000'], 1),
    ('range, e^x in the bottom', 2, cmd('fnrange', 'frac{1}{e^{x}-2},0,3'), [], ['undefined at x = ln(2)', '(-∞, -1]'], [], 1),
    ('7(b): x = (4/3-rt x/12)^(2/3)', 1, SHOWN + tok('(frac{4}{3}-frac{sqrt{x}}{12})^{frac{2}{3}}') + ['EXE', 'NEXTTAB'], ['Not shown: it fits the turning'], [], ['does not rearrange', 'check what is typed']),
    ('7(b) typed wrong', 1, SHOWN + tok('(frac{5}{3}-frac{sqrt{x}}{12})^{frac{2}{3}}') + ['EXE', 'NEXTTAB'], ['Not shown: check what is typed'], [], ['x as asked', 'does not rearrange']),
    ('a form that fits by numbers only', 1, SHOWN + tok('(frac{16sqrt{x}-x}{12})^{frac{1}{2}}') + ['EXE', 'NEXTTAB'], ['hown'], [], ['does not rearrange', 'it does not fit']),
    ('a corner is no inflection', 1, form(SP, '2abs{x+4}-5', *[None] * 7), ['Min', '(-4, -5)'], ['Increasing (dy/dx>0): x>-4', 'none (a corner)'], ['Inflection']),
    ('a corner that is no turning point', 1, form(SP, 'abs{x-1}+2x', *[None] * 7), ['No stationary points'], [], ['x = 1: y = 2']),
    ('two corners', 1, form(SP, 'abs{x²-4}', *[None] * 7), ['(-2, 0)', '(0, 4)', '(2, 0)'], [], ['Inflection']),
    ('a real inflection stays', 1, form(SP, 'x^{4}-6x²', *[None] * 7), ['Inflection x='], ['x = -1. It is >0 before and <0 after'], []),
    ('proof: n² and 11', 2, form('proof', 'N²', 2, '11', *[None] * 5), ['Not true: n=11p+1', 'Always 11k or 11k+1 or 11k+3 or 11k+4 or 11k+5 or 11k+9'], ['Case 11: n=11p+10'], []),
    ('proof: nine remainders by 12, too long to list', 2, form('proof', '9N^{3}+9N²+7N+9', 2, '12', *[None] * 5), ['Not true: n=12p'], ['Case 12: n=12p+11', 'The statement is false when n=12p'], ['Always', 'So it is always']),
    ('proof: n² and 3, every case', 2, form('proof', 'N²', 2, '3', *[None] * 5), ['Not true: n=3p+1', 'Always 3k or 3k+1'], ['Case 3: n=3p+2', 'So it is always 3k or 3k+1, k an integer'], []),
    # 9MA0/31 October 2020, sat blind: Q1(d), Q4(a), Q5(d). Regions: P(C)=.45, B in C .2, A or B .65, A .37, A and B .17
    ('Venn: find P(not B given C)', 1, form('venn', *REG, None, 0, 0, None, 0, None, 31, None, None), ["P(B'|C)=(5)÷(9)=0.5556"], ["P(B'|C)=(P(B'æÄC))÷(P(C))", "P(B'|C)=(0.25)÷(0.45)=5/9"], []),
    ('Venn: P(not B given not A)', 1, form('venn', *REG, None, 0, 0, None, 0, None, 26, None, None), ["P(B'|A')=(5)÷(9)=0.5556"], ["P(B'|A')=(0.35)÷(0.63)=5/9"], []),
    ('Venn: P(not (A or B))', 1, form('venn', *REG, None, 0, 0, None, 0, None, 21, None, None), ["P((A∪B)')=0.35"], [], []),
    ('Venn: P(not B given C) given as 0.4', 1, form('venn', 'Q', '0.2', 'P', *REG[3:], None, 0, 31, '0.4', 0, None, 0, None, None), ['p=(1)÷(30)=0.03333'], ["P(B'|C)=(p+0.1)÷(p+0.3)=0.4"], []),
    ('Discrete X: the terms of the sum', 1, DISCX, ['k=(600)÷(137)'], ['(k)÷(10)+(k)÷(20)+(k)÷(30)+(k)÷(40)+(k)÷(50) = 1\nProbabilities add up to 1: (137k)÷(600) = 1'], []),
    ('Discrete X on AQA as it was', 0, DISCX, ['k=(600)÷(137)'], ['Probabilities add up to 1: (137k)÷(600) = 1'], ['(k)÷(10)+']),
    ('the median above 2', 1, form('normal distribution', '5', '3.5', None, None, 0, '0.5', *[None] * 7, '2', None, None), ['x=5.87'], [], []),
    ('plain x', 2, form(R, '3sin(x)-4cos(x)', 0, *[None] * 7), ['Max=5 at x=143.1301024', 'Min=-5 at x=323.1301024'], ['sin(x+α) is greatest (1) when\nx=143.1301024°; least (-1) when x=323.1301024°'], []),
    ('plain x, the minus in front', 2, form(R, '-3sin(x)-4cos(x)', 0, *[None] * 7), ['Max=5 at x=216.8698976', 'Min=-5 at x=36.86989765'], ['sin(x+α) is least (-1) when'], []),
    ('plain t', 2, form(R, '3cos(T)+4sin(T)', 3, *[None] * 7), ['Max=5 at t=53.13010235'], ['cos(t-α) is greatest (1) when'], []),
    ('3sin 2x+4cos 2x, radians', 2, form(R, '3sin(2x)+4cos(2x)', 0, *[None] * 7), ['Max=5 at x=0.3217505544', 'Min=-5 at x=1.892546881'], [], ['at x=0.6435'], 1),
    ('x/2', 2, form(R, '3sin(frac{x}{2})+4cos(frac{x}{2})', 0, *[None] * 7), ['Max=5 at x=73.739', 'Min=-5 at x=433.739'], [], ['x=36.8']),
    ('(a) in x, the model in 0.5t', 2, form(R, '2cos(x)-sin(x)', 2, '5+2cos(0.5T)-sin(0.5T)', *[None] * 6), ['cos(x+', 'where x= | (t)÷(2)', 'at t='], [], ['at x=']),
    ('2x+30', 2, form(R, '3sin(2x+30)+4cos(2x+30)', 0, *[None] * 7), ['Max=5 at x=3.4349', 'Min=-5 at x=93.4349'], [], []),
    ('a cos form in T', 2, form(R, '3sin(2T)-4cos(2T)', 3, *[None] * 7), ['Max=5 at t=71.56', 'Min=-5 at t=161.56'], [], ['at x=']),
    ('the square: least at two places', 2, form(R, '-2sin(4x)-8cos(4x)', 0, '(-2sin(4x)-8cos(4x))²', *[None] * 6), ['Max=68', 'Min=0 at x=26.00906087'], [], ['x=71.0090']),
    ('x²-(k+1)x+4: two positive roots', 0, form(DISC, 'x²-(K+1)x+4=0', 4, None), ['k>3'], ['They add to -b÷a = k+1 > 0: {k>-1}'], ['(b)|k<-5']),
    ('x²+kx+9: two positive roots', 0, form(DISC, 'x²+Kx+9=0', 4, None), ['k<-6'], [], ['(b)|k<-6,k>6']),
    ('x²+kx+k+3: two positive roots', 0, form(DISC, 'x²+Kx+K+3=0', 4, None), ['-3<k<-2'], [], ['(b)|k<-2,k>6']),
    ('never two positive roots', 0, form(DISC, 'x²+(3-3K)x+(-4K-3)=0', 4, None), ['Never'], ['No value makes all three so'], ['Always']),
    ('x²-6x+k: two positive roots', 0, form(DISC, 'x²-6x+K=0', 4, None), ['0<k<9'], [], []),
    ('no k gives equal roots', 0, form(DISC, 'x²-(2K+2)x+(K-2)=0', 1, None), ['Never'], ['No real value makes it 0'], ['√(11)']),
    ('equal roots', 0, form(DISC, 'x²+Kx+9=0', 1, None), ['k=|-6', 'k=|6'], [], ['Never']),
    ('0 to 360 on Radian', 2, form(TRIG, 'sin(x)=0.5', '0', '360', None, None), ['Worked in radians'], ['Worked in radians, not degrees', 'Settings > Angle > Degree'], [], 1),
    ('0 to 6.28 on Degree', 2, form(TRIG, 'sin(x)=0.5', '0', '6.28', None, None), ['Worked in degrees'], ['Worked in degrees, not radians'], []),
    ('0 to 2pi on Radian', 2, form(TRIG, 'sin(x)=0.5', '0', '2pi', None, None), [], [], ['Worked in', 'For degrees'], 1),
    ('0 to 360 on Degree', 2, form(TRIG, 'sin(x)=0.5', '0', '360', None, None), ['30°, 150°'], [], ['Worked in', 'For radians']),
    ('a model in radians', 2, form(TRIG, 'sin(frac{pix}{180})=0.5', '0', '360', None, None), [], [], ['Worked in', 'For degrees'], 1),
    ('the tangent of root x at 0', 1, form(TAN, 'sqrt{x}', '0', None, None, None), ['Point | (0, 0)', 'Tangent: | x=0', 'Normal: | y=0'], ['dy/dx has no value: the curve is upright there'], ['no point']),
    ('the tangent of root x at 0', 0, form(TAN, 'sqrt{x}', '0', None, None), ['Point | (0, 0)', 'Tangent: | x=0', 'Normal: | y=0'], [], ['no point']),
    ('1/x at 0', 1, form(TAN, 'frac{1}{x}', '0', None, None, None), ['The curve has no point at this x'], [], ['Tangent:']),
    ('1/x at 0', 0, form(TAN, 'frac{1}{x}', '0', None, None), ['The curve has no point at this x'], [], ['Tangent:']),
    ('|x| at 0', 0, form(TAN, 'abs{x}', '0', None, None), ['dy/dx is undefined at this x'], [], ['Tangent:']),
    ('a tangent in T', 0, form(TAN, 'T²+1', '2', None, None), ['Gradient= | 4', 'y=4T-3'], [], ['no point']),
    ('At y not on the curve', 1, form(TAN, 'x^{3}', '2', '7', None, None), ['At y is not used', 'y=12x-16'], ['At y = 7 is not used: the curve has y = 8'], []),
    ('At y on the curve', 1, form(TAN, 'x^{3}', '2', '8', None, None), ['y=12x-16'], [], ['not used']),
    ('A off the circle', 2, form(CIR, None, '(2,3)', '5', '(1,1)', *[None] * 6), ['A is off the circle', '(x-2)²+(y-3)²=25'], ['distance² to the centre = 5, r² = 25'], []),
    ('A off the equation, B on it', 2, form(CIR, 'x²+Y²=25', None, None, '(1,1)', '(3,4)', *[None] * 5), ['A is off the circle'], [], ['B is off']),
    ('A on the circle', 2, form(CIR, None, '(2,3)', '5', '(5,7)', *[None] * 6), [], [], ['is not on']),
    ('p=-1', 2, form(SEQ, 0, '-1', '8', '3', *[None] * 5), ['Periodic order 2'], ['3, 5, 3, 5'], []),
    ('p=-1, every term the same', 2, form(SEQ, 0, '-1', '8', '4', *[None] * 5), ['Limit L= | 4'], ['Every term is the same: 4'], ['Periodic', 'no limit']),
    ('p=2 from its limit', 2, form(SEQ, 0, '2', '-3', '3', *[None] * 5), ['Limit L= | 3'], ['Every term is the same: 3'], ['no limit']),
    ('p=2', 2, form(SEQ, 0, '2', '-3', '4', *[None] * 5), [], ['p=2: no limit'], ['Limit L=']),
    ('three points in a line', 0, form('vectors', '1', '2', '3', '3', '4', '4', '5', '6', '5', None), ['A, B, C are in a straight line'], ['AC = 2 AB: parallel, and both from A'], ['isosceles', 'Area=']),
    ('an isosceles triangle', 0, form('vectors', '0', '0', '0', '3', '4', '0', '5', '0', '0', None), ['ABC is isosceles', 'Area='], [], ['straight line']),
    ('fg is not one-to-one', 0, form('function f', 'frac{2x+3}{x-1}', '1', None, 'x²', 2, None, None), ['fg(x)>2', 'No inverse'], ['it is not one-to-one'], ['fg⁻¹']),
    ('1/x has an inverse', 0, form('function f', 'frac{1}{x}', *[None] * 6), ['f⁻¹(x)='], [], ['No inverse']),
    ('dy/dx=2x is no delay', 1, form('differential eq', 0, None, '2x', '3', '5', *[None] * 7), ['x²-4'], [], ['until', 'y=0 at']),
    ('the sine model, y at t=5', 1, form('sine or', 0, None, None, None, None, '10', '2', '6', None, '12', '5', None, None), [], ['round again and again, every 12'], ['again, every 5']),
    ('the end is a root', 2, cmd('signchange', 'x²-4', '2', '5'), ['it is itself a root'], [], ['Same sign']),
    ('the end is a root, Locate a Root', 2, form('sign change ite', 'x²-4', '2', '5', *[None] * 9), ['Root at 2'], ['x=2 is itself a root'], ['No Sign Change']),
    ('f(x) and y values', 2, ['HOME', 'CATALOG'] + word('trapezium') + ['EXE'] + tok('x²') + ['EXE'] + tok('1,2,3') + ['EXE'] + tok('0') + ['EXE'] + tok('2') + ['EXE', 'NEXTTAB'], ['From the y values: f(x) is not used', 'Estimate= | 4'], [], []),
    ('a sign change', 2, cmd('signchange', 'x²-4', '1', '5'), ['Sign Change'], [], ['itself']),
    ('half an ellipse', 2, cmd('parea', '3cos(T),2sin(T),0,pi'), ['3π'], ['x goes right to left'], [], 1),
    ('under the axis', 2, cmd('parea', 'T,-T²,0,3'), ['9'], ['below the x-axis'], []),
    ('vtri of a line', 2, cmd('vtri', '(1,2,3),(3,4,4),(5,6,5)'), ['0'], ['in a straight line'], ['isosceles']),
    # EDXFIX9: wrong answers of the smaller tools (sit/hunt-small)
    ('a sphere: 4/3 pi R^3', 2, form(RATES, 'frac{4}{3}piR^{3}', 1, '2', '5'), ['dy/dr=', '200π'], ['r = 5: 200π'], []),
    ('V=4 pi R^2, dV/dt', 2, form(RATES, 'V=4piR²', 0, '6', '2'), ['dV/dr=', '8πr', 'dr/dt='], ['dr/dt=(dV/dt)÷(dV/dr)'], ['ERROR']),
    ('y= typed', 2, form(RATES, 'Y=e^{2x}', 1, '3', '0'), ['dy/dt= | 6'], [], []),
    ('a sum keeps its brackets', 2, form(RATES, 'x^{3}-12x', 1, '4', '3'), ['60'], ['dy/dt = (3x²-12)×4 = 12x²-48'], []),
    ('x²-4x has no inverse', 1, form(FG, 6, 'x²-4x', *[None] * 4), ['No inverse'], ['f is not one-to-one: f(1) = f(3) = -3'], ['Domain:']),
    ('x²-4x, x>1', 1, form(FG, 6, 'x²-4x', 'x>1', *[None] * 3), ['No inverse'], ['Two x give the same f(x)'], []),
    ('x²-4x, x>2', 1, form(FG, 6, 'x²-4x', 'x>2', *[None] * 3), ['√(x+4)+2'], [], ['No inverse']),
    ('sin x has no inverse', 1, form(FG, 6, 'sin(x)', *[None] * 4), ['No inverse'], [], []),
    ('f⁻¹(5), f not one-to-one', 1, form(FG, 7, 'x²-4x', 'x>1', None, None, '5'), ['f is not one-to-one'], [], []),
    ('fg⁻¹, g not one-to-one', 1, form(FG, 10, 'sqrt{x-3}', None, 'x²', 'x>-1', None), ['g is not one-to-one'], [], []),
    ('2x+3 over x-1', 1, form(FG, 6, 'frac{2x+3}{x-1}', *[None] * 4), ['x≠2'], [], ['No inverse']),
    ('fg = root(x²-3)', 0, form('function f', 'sqrt{x-3}', None, None, 'x²', 2, None, None), ['Range: fg(x)≥0', 'No inverse'], ['it is not one-to-one'], ['fg⁻¹']),
    ('the sine model, k in pi', 1, form('sine or', 0, '8', '4', 'pi/6', *[None] * 6, '5', None, None), ['Greatest 12 at t=3', 'y=10', 'Worked in radians'], ['There is a π in k'], ['172', '8.18']),
    ('the sine model, k in degrees', 1, form('sine or', 0, '8', '4', '30', *[None] * 6, '1', None, None), ['y=10'], [], ['radians']),
    ('|1/x|>2', 2, solve('abs{frac{1}{x}}>2'), ['{-(1)÷(2)<x<0,0<x<(1)÷(2)}'], [], []),
    ('|(x+1)/(x-2)|>1', 2, solve('abs{frac{x+1}{x-2}}>1'), ['{(1)÷(2)<x<2,x>2}'], [], []),
    ('six roots', 2, solve('abs{frac{3x-1}{x²-2}}>1'), ['<x<-√(2)', '√(2)<x<'], [], ['No Solution']),
    ('a minus either way', 2, solve('abs{frac{-3x+2}{2x+2}}<2'), ['{x<-6,x>-(2)÷(7)}'], [], ['too large']),
    ('k is not 0', 1, form('range of k', 'Y=Kx²', 'Y=2x-3', 0, None, None), ['but | k≠0'], ['{k : k<(1)÷(3), k≠0}'], []),
    ('k is not 0, a piece', 1, form('range of k', 'Kx²+4x+K-3=0', None, 0, None, None), [], ['{k : -1<k<4, k≠0}'], []),
    ('x-A of x³-A²x', 2, form('factor th', 'x^{3}-A²x', 'x-A', None), ['Every value works'], ['True whatever the letter is'], ['No value']),
    ('u3 = 2 for every K', 1, PICK + word('sequence u') + ['DOWN', 'DOWN', 'EXE'] + tok('2') + ['EXE'] + tok('K-U') + 'EXE EXE DOWN EXE 2 EXE NEXTTAB'.split(), ['Every value works'], [], ['No real']),
    ('x=root(2x+5) as printed', 2, cmd('fixed', 'x=sqrt{2x+5}') + 'EXE EXE 2 EXE EXE NEXTTAB'.split(), ['3.43824228'], ['it converges'], ['stops']),
    ('root(x-3) stops', 2, cmd('fixed', 'sqrt{x-3}') + 'EXE EXE 1 EXE EXE NEXTTAB'.split(), [], ['the iteration stops'], ['converges', 'diverges']),
    ('x=root(2x+5) to its quadratic', 2, cmd('showt', 'x=sqrt{2x+5}', 'x²-2x-5=0') + ['NEXTTAB'], ['Shown'], ['Square both sides'], ['Cannot']),
    ('x=root(2x+5), a wrong quadratic', 2, cmd('showt', 'x=sqrt{2x+5}', 'x²-2x+5=0') + ['NEXTTAB'], ['Cannot Reach Form'], [], ['Shown']),
]
got = {}
def go(q): got[q[0], q[1]] = every(q[2], q[1], **({'SIM_RAD': '1'} if len(q) > 6 else {}))
qs = [(q[0], b) + tuple(q[2:]) for q in Qs if ONLY in q[0] for b in ((0, 1) if q[1] == 2 else (q[1],))]
with ThreadPoolExecutor(4) as ex: list(ex.map(go, qs))
for q in qs:
    n, b, ks, ans, lines, never = q[:6]
    a, w = got[n, b]
    n += ' (Edexcel)' if b else ' (AQA)'
    if SHOW: print('=====', n, '\n', a[:900], '\n--\n', w[:1500])
    norm = lambda t: t.lower().replace(' ', '').replace('\n', '')
    a, w = norm(a), norm(w)
    for t in ans: check('%s: %s' % (n, t), norm(t) in a or norm(t) in a.replace('|', ''), a)       # (a long answer is on two lines)
    for t in lines: check('%s: Working %s' % (n, t), norm(t) in w, w)
    for t in never: check('%s: no %s' % (n, t), norm(t) not in a and norm(t) not in w, 'found')
#--- words that lead there, on Edexcel (9MA0/31 October 2020 Q5(d), Q3(a))
def frame(ks, b=1): return ' | '.join(run(ks, b)['frames'][-1])
for w in ('median', 'quartile', 'percentile'):
    if ONLY in w: t = frame(['HOME', 'CATALOG'] + word(w)); check('search %s: Normal Distribution' % w, 'Normal Distribution' in t, t)
if ONLY in 'range notes':
    ks = ['HOME', 'CATALOG'] + word('extrapolation') + ['EXE']
    t = ' '.join(' '.join(x for f in run(ks + ['DOWN'] * 60)['frames'] for x in f).split())
    check('notes: what a range is', 'the largest value minus the smallest' in t, t[-600:])
    check('notes: values added near the mean', 'Values added close to the mean' in t, t[-600:])
#--- R Form's Working, every line and nothing else: plain x, 2x, x/2, a phase; the four forms; all signs; both boards
def g10(v):
    s = '%.10g' % v
    return '0' if s in ('-0', '0') else s
def rform_lines(a, b, k, ang, board):
    typed, u, wk, wp = ang
    fn = 'sin' if k < 2 else 'cos'
    sg = '+-+-'[k]
    fx = lambda i, x=None: ('sin' if i < 2 else 'cos') + '(' + (x or u) + '+-+-'[i] + 'α)'
    in2 = '(%s)' % u if '+' in u else u                     # sin (2x+30)
    PQ = [(a, b), (a, -b), (b, -a), (b, a)]
    P, Q = PQ[k]
    neg = P < 0
    signed = (P < 0) != (Q < 0)
    Pa, Qa = (-P, -Q) if neg else (P, Q)
    al = math.degrees(math.atan2(Qa, Pa))
    n = lambda v: '(%d)' % v if v < 0 else '%d' % v
    L = ['(a) R form: compare coefficients']
    if neg: L.append(('No R>0 fits: write it as -(R form)', -a, -b))
    L.append('R %s=R cosα %s %s%sR sinα %s %s' % (fx(k), fn, in2, '+--+'[k], 'cos' if k < 2 else 'sin', in2))
    L += ['R cosα=%d' % Pa, 'R sinα=%d' % Qa, 'R=√(%s²+%s²)' % (n(Pa), n(Qa)), 'R=5', 'tanα=%s(%d)÷(%d)' % ('-' if signed else '', abs(Qa), abs(Pa)), 'α=' + g10(al)]
    if signed:
        j = k ^ 1
        L.append('a%s0, b%s0: %sR %s fits' % ('<>'[a > 0], '<>'[b > 0], '' if min(PQ[j]) > 0 else '-', fx(j)))
    L.append('(b) Greatest and least values')
    top = math.degrees(math.atan2(a, b)) % 360               # a sin u + b cos u = 5 cos(u - top)
    low = (top + 180) % 360
    w1, w2 = ('least (-1)', 'greatest (1)') if neg else ('greatest (1)', 'least (-1)')
    L.append('%s is %s when' % (fx(k), w1))
    x = [((v - wp) / wk) % (360 / wk) for v in (top, low)]
    if wk == 1: L.append('x=%s°; %s when x=%s°' % (g10(top), w2, g10(low)))
    else:
        L += ['%s=%s°, so x=%s°' % (u, g10(top), g10(x[0])), '%s when %s=%s°, so x=%s°' % (w2, in2, g10(low), g10(x[1]))]
        if not board: L.append('and again every %s°' % g10(360 / wk))
    L.append('Expression: from -5 to 5')
    if wk != 1 and board:
        q = lambda v: '%.4f' % v
        L += ['When it is greatest and least', 'Greatest: %s = %s°, x = %s' % (u, '%.7g' % top, g10(x[0])), 'Least: %s = %s°, x = %s' % (u, '%.7g' % low, g10(x[1])),
              'and again every 360°÷%s = %s' % ('(1)÷(2)' if wk == 0.5 else '%g' % wk, g10(360 / wk))]
    return L
ANG = [('x', 'x', 1, 0), ('2x', '2x', 2, 0), ('frac{x}{2}', '(x)÷(2)', 0.5, 0), ('2x+30', '2x+30', 2, 30)]
def go_r(q):
    a, b, k, ang, board = q
    return every(form(R, '%dsin(%s)%+dcos(%s)' % (a, ang[0], b, ang[0]), k, *[None] * 7), board)[1].split('\n')
rq = [(a, b, k, g, bd) for g in ANG for k in range(4) for a in (3, -3) for b in (4, -4) for bd in (0, 1)] if ONLY in 'every line of R Form' else []
with ThreadPoolExecutor(4) as ex: rw = list(ex.map(go_r, rq))
for q, w in zip(rq, rw):
    want = rform_lines(*q)
    bad = '' if len(w) == len(want) else '%d lines, not %d' % (len(w), len(want))
    for h, l in zip(want, w):
        if isinstance(h, tuple):                             # -(3sin(x)-4cos(x)), its terms in either order
            t, a, b = h; x = q[3][1]
            s = '%+dsin(%s)' % (a, x), '%+dcos(%s)' % (b, x)
            ok = l in [t + ' ' + (m + n).lstrip('+') for m, n in (s, s[::-1])]
        else: ok = l == h
        if not ok and not bad: bad = '%r, not %r' % (l, h)
    check('every line of R Form %s' % (q,), not bad, bad)
print('passed %d of %d' % (passed, total))
