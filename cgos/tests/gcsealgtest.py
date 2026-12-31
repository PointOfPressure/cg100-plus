#!/usr/bin/env python3
"""GCSE Maths, algebra: what scitest.py does not see. The questions' words lead to the forms; factor( with several letters, Check My
Working that finds a and b, and solve( with a double inequality (June 2022 to 2024 papers: edx 2H Q1c, 3H Q15a, 2H Q4; aqa 2H Q8);
the number line's open and filled ends. Prints 'passed N of M'."""
import io, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sciplay
from sciplay import LET, expression, plain, play, sim
from PIL import Image
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
def last(log): return plain(log[log.rfind('\nKEY '):])

WORDS = {'expand and simplify': 'Expand Brackets', 'factorise fully': 'Factorise', 'algebraic fraction': 'Algebraic Fractions', 'make the subject': 'Change the Subject', 'subject of the formula': 'Change the Subject',
    'simultaneous equations': 'Two Equations', 'integer': 'Inequality', 'number line': 'Inequality', 'shade': 'Inequalities: Region', 'counters': 'Total with x', 'ages': 'Total with x', 'perimeter': 'Shapes with x',
    'prove algebraically': 'Algebraic Proof', 'consecutive': 'Algebraic Proof', 'triangular': 'Algebraic Proof', 'fg': 'Functions f, g, fg', 'inverse function': 'Functions f, g, fg', 'quadratic sequence': 'nth Term of a Sequence',
    'nth term': 'nth Term of a Sequence', 'geometric sequence': 'Sequence with Letters', 'iteration': 'Iteration, Next Term', 'change of sign': 'Root and Rearrange', 'perpendicular': 'Straight Line', 'tangent to circle': 'Circle, Tangent',
    'turning point': 'Quadratic Graph', 'translation': 'Move a Graph', 'reflection': 'Move a Graph', 'acceleration': 'Curve: Gradient, Area', 'exponential': 'Letters from Points', 'represent': 'What Graphs Mean', 'cubic': 'Graph Shapes'}
for w, f in WORDS.items():
    log = sim(['CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in w.upper()], SIM_SEARCHLOG='1', SIM_BOARD='2')[1]
    m = re.search(r'\nSCIENCE@\d+\|(.*)', plain(log[log.rfind('\nSCIENCE'):]))
    check('%r leads to %s' % (w, f), m and any(x.startswith(f + '  ') for x in m.group(1).split('|')), m and m.group(1))

def typed(word, keys, down=0): return last(sim(['CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in word.upper()] + ['DOWN'] * down + ['EXE'] + keys, SIM_MATHLOG='1')[1])
def factor(e): return typed('factorise', expression(e) + ['EXE'])
flat = lambda s: re.sub('[^0-9A-WYZ()+<>=≤≥-]', '', s.upper())       # (without the x key's letter: the log has its code)
for e, want in (('15x^3+3x^2y', '(5x+y)'), ('a^2-b^2', '(a-b)(a+b)'), ('6ab-9b^2', '(2a-3b)'), ('a^2+b^2', 'does not factorise')):     # (irreducible: said)
    l = factor(e)
    check('factor(%s' % e, flat(want) in flat(l), l[-300:])
LT, LE = ['SHIFT', 'CATALOG', 'L', 'E', 'S', 'S', 'DOWN', 'EXE'], ['SHIFT', 'CATALOG', 'L', 'E', 'S', 'S', 'DOWN', 'DOWN', 'EXE']
key = lambda ks: [LET[k] if len(k) == 1 and k.isalpha() else k for k in ks]
def solve(ks): return typed('inequality', key(ks) + ['EXE'], 1)      # (Casio's own, for a polynomial, is above solve())
l = solve(['MINUS', '2'] + LE + ['XTT'] + LT + ['5']); check('solve(-2<=x<5)', flat(l).count(flat('-2\u2264x<5')) == 2 and 'ERROR' not in l, l[-300:])
l = solve(['MINUS', '3'] + LT + ['2', 'XTT', 'PLUS', '1'] + LE + ['7']); check('solve(-3<2x+1<=7)', flat('-2<x\u22643') in flat(l), l[-300:])
l = solve(['1'] + LT + ['5', 'MINUS', '2', 'XTT'] + LT + ['9']); check('solve(1<5-2x<9): the signs turn', flat('-2<x<2') in flat(l), l[-300:])
l = solve(['9'] + LT + ['XTT'] + LT + ['2']); check('solve(9<x<2)', 'No Solution' in l, l[-300:])
l = solve(['XTT', 'SQUARE'] + LT + ['4', '9', 'COMMA', 'XTT'] + LT + ['2']); check('two inequalities: said in words', 'ne inequality at a time' in l, l[-300:])

L = ['LPAR', 'ALPHA', 'XTT', 'MINUS', '3', 'RPAR', 'XTT', 'SQUARE', 'PLUS', '2', 'ALPHA', 'FRAC']; R = ['5', 'XTT', 'SQUARE', 'PLUS', '1', '2']      # aqa-jun23-2H 8
l = typed('identity check', L + ['EXE'] + R + ['EXE', 'NEXTTAB']); check('Check My Working finds a and b', 'An identity when' in l and flat(l).count(flat('A=8')) and flat(l).count(flat('B=6')) and 'As required' not in l, l[-300:])
l = typed('identity check', ['XTT', 'SQUARE', 'EXE', 'XTT', 'PLUS', '1', 'EXE', 'NEXTTAB']); check('Check My Working: x^2 and x+1 are not the same', "Doesn't follow" in l, l[-300:])

def ends(e):                                    # the number line's two circles: what colour is their middle
    keys = play('Inequality', [('Inequality', e)], subject='GCSE Maths')[3]
    im = Image.open(io.BytesIO(sim(list(keys) + ['TOOLS', 'EXE'])[0].stdout)).convert('RGB')
    w, h = im.size
    blue = lambda x, y: im.getpixel((x, y))[2] > 200 and im.getpixel((x, y))[0] < 90
    tall = [x for x in range(w) if sum(blue(x, y) for y in range(24, h)) >= 6]
    if not tall: return None
    ys = [y for y in range(24, h) if blue(tall[0], y)]; y = (ys[0] + ys[-1]) // 2
    left = tall[:1]; right = tall[-1:]
    return [blue(left[0] + 4, y), blue(right[0] - 4, y)]
check('-2<x<=3: open, filled', ends('-2<x\u22643') == [False, True], ends('-2<x\u22643'))
check('-4<=x<1: filled, open', ends('-4\u2264x<1') == [True, False], ends('-4\u2264x<1'))

# a refusal says the true reason, and a working never shows a value it does not reject (December 2026's hunt)
def said(form, typed, grid=None): a, work, err, k = play(form, [tuple(x.strip().split('=', 1)) for x in typed.split(';') if x.strip()], grid, subject='GCSE Maths'); return plain(err), [plain(w) for w in work]
for form, typed_, want in (('Functions f, g, fg', 'f(x)=#{x-5}; Work out=f(1)', 'No value there'), ('Straight Line', 'Points on it=(1,2),(3,8),(5,14)', 'Too many points'),
    ('Cone', 'Slant=10; Volume=168', 'Type the radius too'), ('Recurring Decimal', 'Digits before=2; Digits that=7', 'Type it with its point'),
    ('Sine Rule', 'Side a=9.4; Angle A=110; Side b=9.4', 'No triangle has these values')):
    e = said(form, typed_)[0]
    check('%s: %s is refused with %r' % (form, typed_, want), want in e, e)
e = said('Factorise', 'Expression=πR^2-πr^2')[0]
check('R and r are one letter: said so', 'the same letter' in e, e)
e = said('Expand Brackets', 'Expression=(a+b+c)^4')[0]
check('a line too long for its buffer is refused in words', 'Too long to show here' in e, e)
r = subprocess.run([sciplay.SIM, '--cas', 'fixedpt({3}/{x+2},1,8)'.replace('{', '(').replace('}', ')')], env=dict({k: v for k, v in os.environ.items() if not k.startswith('SIM_')}, SIM_BOARD='2', SIM_WORK='1'), capture_output=True).stderr.decode('latin1')
check('Fixed-Point Iteration with GCSE: no gradient, no diagram', 'settle' in r and "g'" not in r and 'diagram' not in r, r)
w = said('Algebraic Fractions', 'Expression={x+1}/{3}')[1]
check('one fraction with a number below: nothing over 1', w and not any('/{1}' in x for x in w), w)
# a value set and used in one call: C leaves the order open, the simulator's compiler goes right to left and the calculator's left to right
import subprocess
cg = os.path.dirname(os.path.abspath(__file__)) + '/..'
r = subprocess.run(['gcc', '-O2', '-Wsequence-point', '-fsyntax-only', '-DM2_HOST', '-DSIM_COST_ON', '-Isim', '-Isrc', '-include', 'sim/fxprintf.h', 'src/sci_gcse.c'], cwd=cg, capture_output=True, text=True)
check('no call of the GCSE forms depends on the order of its arguments', r.returncode == 0 and 'sequence-point' not in r.stderr, r.stderr[-400:])
print('passed %d of %d' % (passed, total))
