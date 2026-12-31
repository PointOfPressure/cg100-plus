#!/usr/bin/env python3
"""EDXFIX5 (23 Dec): what was wrong or missing in 9MA0/01 October 2020 (and hunt-pure's faults of the same kind), a question
type at a time: the paper's own numbers (its mark scheme's answers) and others of the kind, worked by hand. Then at random: a
form's question in t against the same one in x; factor( of a product multiplied out; f(ax+b)=f(cx+d) against its roots here.

    python3 tests/edxfix5test.py [-v]          (SIM=... another build)"""
from said import Said
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
import math, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
_s = open('edxfix3test.py').read()
exec(_s[:_s.index("#--- a series with")].split('"""', 2)[2])        # its F(), K(), P()

#--- a letter other than x (Q10b by Partial Fractions) -----------------------------------------------
PF, BIN, TAN, STAT = ('Partial Fractions', 'partial fractions'), ('Binomial Expansion', 'binomial exp'), ('Tangent and Normal', 'tangent'), ('Stationary Points', 'stationary points')
FP, TR = ('Gradient from First', 'first principles'), ('Transformations of a Graph', 'transformations')
for b in '10':
    e = ' (AQA)' if b == '0' else ''
    F('Q10b: 6/(u(3+2u)), 2 to 3' + e, *PF, ['frac{6}{u(3+2u)}', 'c1', '2', '3'], ['2ln((7)/(6))', 'ln(49/36)'], ['2u^2+3u'], board=b)
    F('(1+2t)^-2 is expanded' + e, *BIN, ['(1+2t)^{-2}', '4'], ['1-4t+12t^2', '-32t'], ['1+4t+4t^2'], board=b)
    F('first principles of t^2 at 3' + e, *FP, ['t^{2}', '3'], ['h+6'], ['stationary'], board=b)
    F('2f(3t+1)+4 of t^2' + e, *TR, ['t^{2}', '2', '3', '1', '4'], ['18t^2+12t+6'], board=b)
    F('tangent to t^2+1 at 2' + e, *TAN, ['t^{2}+1', '2'], ['y=4t-3'], ['no point', '4x'], board=b)
    F('t^3-3t is stationary' + e, *STAT, ['t^{3}-3t'], ['3t^2-3'], ['dy/dx=0 |'], board=b)
F('a pdf in t: f(t)=t/2', 'Further: pdf', 'continuous random', ['c0', 'frac{T}{2}', '0', '2'], ['F(t)=(t^2)/(4)', '(4)/(3)'], board='0')
K('implicit( with X by ALPHA', 'implicit(X^2+3X*Y-Y^2=9)', ['3Y', '2x + 3Y'])
K('diff( of U^2', 'diff(U^2)', ['2U', 'd/dU'])
K('diff( with another letter: x still', 'diff(K*x^2)', ['2Kx'])
#--- "in the form ln a" --------------------------------------------------------------------------------
F('Q10b: a = 49/36', 'Integration by Substitution', 'by substitution', ['frac{3}{(x-1)(3+2sqrt{x-1})}', 'c1', 'u^2+1', '5', '10'], ['2ln((7)/(6))', 'ln(49/36)', '(6)/(u(2u+3))'])
K('one ln', 'logcombine(2ln(7/6))', ['ln((49)/(36))'])
K('ln 4', 'logcombine(3ln(2)-ln(2))', ['ln('], ['ERROR'])
#--- factor( with several letters (Q16) ------------------------------------------------------------------
for c, w in (('4P^2-Q^2', '(2P-Q)(2P+Q)'), ('P^2+2P*Q+Q^2', '(P+Q)^2'), ('9A^2+6A*B', '3A(3A+2B)'), ('A^2+B^2', 'does not factorise'), ('12A^3*B-27A*B^3', '3AB(2A-3B)(2A+3B)')):
    K('factor ' + c, 'factor(%s)' % c, [w])
#--- the labels say of what (Q11b), a constant is any constant (Q14a), the unit --------------------------------
SEC = 'Arc and Sector', 'sector'
for b in '10': F('one sector\'s perimeter, board ' + b, *SEC, ['10', '0.635'], ['Perimeter=26.35 (one sector)'], board=b)
K('Q14a: -k/R^2', 'derates(V=4/3*pi*R^3,V,-K,-K/R^2)', ['As required if K is a new constant, not the K above'], ['NOT'])
K('+k/R^2: the sign differs', 'derates(V=4/3*pi*R^3,V,-K,K/R^2)', ['NOT the printed form, the sign differs', 'With K>0 it is wrong'], ['As required'])
K('the same with a growing sphere', 'derates(V=4/3*pi*R^3,V,K,-C/R^2)', ['NOT the printed form, the sign differs'], ['As required'])
K('-c/R^2, another letter', 'derates(V=4/3*pi*R^3,V,-K,-C/R^2)', ['As required, with a new constant C for'], ['NOT'])
K('the rate known, 3: k is new', 'derates(V=4/3*pi*R^3,V,-3,-K/R^2)', ['As required, with a new constant K for'], ['NOT'])
K('the rate known, 3: +k/R^2', 'derates(V=4/3*pi*R^3,V,-3,K/R^2)', ['the sign differs'], ['As required'])
K('k known, 3, in the printed form', 'derates(V=4/3*pi*R^3,V,-3,-3/R^2)', ['NOT the printed form'], ['As required'])
K('a rate of either sign', 'derates(V=4/3*pi*R^3,V,A-B,K/R^2)', ['As required only if this is positive'], ['NOT'])
K('-k/R^3 is still not it', 'derates(V=4/3*pi*R^3,V,-K,-K/R^3)', ['NOT the printed form'])
K('vangle( in Radian', 'vangle((1,2,2),(4,1,3))', ['0.66896', 'rad'], [], deg=False)
K('vangle( in Degree', 'vangle((1,2,2),(4,1,3))', ['38.'], ['rad'], deg=True)
#--- one function of two angles (Q12b) ---------------------------------------------------------------------
K('Q12b: 25, 90, 115', 'trigsolve(cosec(x)-sin(x)=cos(x)cot(3x-50),x,0,180)', ['[25,90,115]', 'cos(x) = 0', '3x-50 = x + 180n'], ['ERROR'], deg=True)
K('Q12b by solve(', 'solve(cosec(x)-sin(x)=cos(x)cot(3x-50))', ['25,90,115'], ['ERROR'], deg=True)
K('in Radian', 'trigsolve(cosec(x)-sin(x)=cos(x)cot(3x-1),x,0,3)', ['(1/2)*pi', '[(1/2)'], ['ERROR'])
K('sin 2x = cos(x+30)', 'trigsolve(sin(2x)-cos(x+30)=0,x,0,360)', ['[20,120,140,260]'], deg=True)
#--- round two circles (Q11b) --------------------------------------------------------------------------------
F('Q11: 0.635 and 89.7', *SEC, ['10'] + ['-'] * 7 + ['sqrt{40}', '15'], ['0.63512', 'Outline=89.6876', 'Overlap=12.88259'])
F('two of radius 5, 5 apart: 20pi/3 each', *SEC, ['5'] + ['-'] * 7 + ['5', '5'], ['2.09439', '41.8879', '20.9439'])
F('they do not cross', *SEC, ['10'] + ['-'] * 7 + ['4', '15'], ['do not cross'])
#--- a proof by cases from the side as printed (Q16) -------------------------------------------------------------
PR = 'Proof: Sums', 'no solutions'
F('Q16: 4p^2-q^2=25', *PR, ['c4', '4P^2-Q^2', '-', '25'], ['(2p-q)(2p+q)', '(13)/(2)', '(5)/(2)', 'proved'])
F('p^2-q^2=8 has 3, 1', *PR, ['c4', 'P^2-Q^2', '-', '8'], ['q = 1: they do work', 'false'])
F('p^2+q^2 has no brackets', *PR, ['c4', 'P^2+Q^2', '-', '25'], ['Not two brackets'])
#--- the lines the scheme marks --------------------------------------------------------------------------------------
FN = 'Functions', 'functions f and g'
F('Q4b: every term times x-2', *FN, ['c3', 'frac{3x-7}{x-2}', '-', 'frac{3x-7}{x-2}'], ['(3(3x-7)-7(x-2))/((3x-7)-2(x-2))', '(2x-7)/(x-3)'])
F('f a line, g a fraction', *FN, ['c3', '2x+1', '-', 'frac{3}{x-2}'], ['((x-2)+2*3)/(x-2)'])
REC = 'Sequence u(n+1)', 'recurrence'
F('Q13: order 3', *REC, ['2', 'frac{K(U+2)}{U}', 'c2', '2'], ['k^2+k-2=0', 'order 3', 'order 1'])
F('a sum of -3 says nothing of order', *REC, ['2', 'frac{K(U+2)}{U}', 'c4', '-3'], [], ['order 3)'])
IMP = 'Implicit Curve', 'implicit'
F('Q15a: x^2 tan y=9', *IMP, ['x^{2}tan(y)=9'], ['(18x)/(xåÄ+81)', '1 + tan^2y'])
F('x=3cos y+1', *IMP, ['x=3cos(y)+1'], ['in x alone', 'for y from 0'])
F('x^2+y^2=9 has no such line', *IMP, ['x^{2}+y^{2}=9'], ['-(x)/(y)'], ['in x alone'])
F('Q15b: an inflection at 27^(1/4)', *STAT, ['frac{-18x}{x^{4}+81}', 'c1'], ['Inflection x=', '(4,27)', '<0 before and >0 after'])
F('Q1b: root 5 is about 2.236', *BIN, ['(1+8x)^{frac{1}{2}}', '4', 'frac{1}{32}'], ['5 is about', '2.236328125'])
K('Q12a: cos x cot x', 'showthat(cosec(x)-sin(x),cos(x)cot(x))', ['Shown'], board='1')

passed = 0
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '4'))) as ex: got = list(ex.map(lambda c: c[1](), C))
for (name, _, want, no), g in zip(C, got):
    flat = re.sub(r' *\| *', ' ', g)
    miss = [w for w in want if w not in Said(g) and w not in flat] + ['NOT ' + w for w in no if w in g]
    passed += not miss
    if V or miss: print('ok  ' if not miss else 'FAIL', name, miss, g[:1200] if miss else '')

#--- at random -------------------------------------------------------------------------------------------------------
R, J = random.Random(int(os.environ.get('SEED', '5'))), []
r = lambda a, b: R.choice([i for i in range(a, b + 1) if i])
def cubic(): return 'x^{3}%+dx^{2}%+dx%+d' % (r(-4, 4), r(-9, 9), r(-9, 9))
def same(t, fs, b):                                          # in t, and in x with every x and t alike (wherever a line is broken)
    def run():
        two = [re.sub(r'[ :]', '', re.sub('[xt]', '#', form(*t, [f.replace('x', v) if f[0] != 'c' else f for f in fs], board=b))) for v in 'xt']
        return set(re.split('[|,]+', two[0])) == set(re.split('[|,]+', two[1])) or re.sub('[|]', '', two[0]) == re.sub('[|]', '', two[1]), (      # (or the same words with a line broken elsewhere: t is narrower than x)
            t[0], fs, b, two)
    J.append(run)
for i in range(4):
    for b in '10':
        same(PF, ['frac{%d}{(x%+d)(%dx%+d)}' % (r(1, 9), r(1, 5), r(2, 5), r(6, 9)), 'c1', '1', '2'], b)
        same(BIN, ['(1%+dx)^{%s}' % (r(-5, 5), R.choice(['-2', '-1', 'frac{1}{2}', 'frac{1}{3}'])), '3'], b)
        same(TR, [cubic(), '2', '3', '1', '4'], b)
        same(('Area Between', 'area between'), ['x^{2}-%d' % r(1, 9) ** 2], b)
        same(FP, [cubic(), str(r(-3, 3))], b)
    same(TAN, [cubic(), str(r(-3, 3))], '0')
    same(STAT, ['x^{3}-%dx' % (3 * r(1, 5) ** 2)], '0')
def poly(*fs):                                               # {(power of A, of B): coefficient}
    p = {(0, 0): 1}
    for f in fs:
        q = {}
        for (a, b), c in p.items():
            for (d, e), k in f.items(): q[a + d, b + e] = q.get((a + d, b + e), 0) + c * k
        p = {k: v for k, v in q.items() if v}
    return p
def factored():
    p, l = r(1, 4), lambda: {(1, 0): r(1, 5), (0, 1): r(-6, 6)}
    kind, a = R.randrange(4), l()
    fs = [{(R.randrange(2), R.randrange(2)): p}, a] + ([{(1, 0): a[1, 0], (0, 1): -a[0, 1]}] if kind == 0 else [a] if kind == 1 else [l()])
    q = poly(*fs)
    txt = ''.join('%+d%s%s' % (c, '*A^%d' % a if a else '', '*B^%d' % b if b else '') for (a, b), c in q.items()).lstrip('+')
    def run():
        t = cas('factor(%s)' % txt)
        m = re.search(r'= (\(.*\)|\S+)', t)
        if not m: return False, (txt, t)
        e, ok = m.group(1), True
        for A, B in ((3, 7), (-2, 5), (11, -4)):
            ok &= abs(eval(e, {'A': A, 'B': B}) - sum(c * A ** a * B ** b for (a, b), c in q.items())) < 1e-6
        return ok and (e.count('(A') + e.count('A)') + e.count('**2') > 1) and '+' in e, (txt, t[:200])
    J.append(run)
for i in range(30): factored()
def two_angles():
    f, a, b, d = R.choice(['sin', 'cos', 'tan']), r(2, 4), 5 * r(-12, 12), 5 * R.randrange(0, 12)
    com = R.choice(['', '', 'cos(x)*', 'sin(x)*'])
    q = 'trigsolve(%s%s(%dx%+d)=%s%s(x%s),x,0,360)' % (com, f, a, b, com, f, '%+d' % d if d else '')
    want = set()
    for n in range(-10, 20):
        P_ = 180 if f == 'tan' else 360
        want.add(round((n * P_ + d - b) / (a - 1), 6))
        if f != 'tan': want.add(round((n * 360 - b + (180 - d if f == 'sin' else -d)) / (a + 1), 6))
    if com: want |= {90, 270} if com[0] == 'c' else {0, 180, 360}
    s = lambda x: math.isclose(math.cos(math.radians(x)), 0, abs_tol=1e-9)
    want = sorted(w for w in want if 0 <= w <= 360 and not (f == 'tan' and (s(a * w + b) or s(w + d))))
    def run():
        t = cas(q, deg=True)
        m = re.search(r'= \[(.*)\]', t)
        got = sorted(eval(v) for v in m.group(1).split(',')) if m else []
        return len(got) == len(want) and all(abs(g - w) < 1e-5 for g, w in zip(got, want)), (q, want, got, t[:200])
    J.append(run)
for i in range(40): two_angles()
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '4'))) as ex: res = list(ex.map(lambda f: f(), J))
for ok, why in res:
    passed += ok
    if not ok: print('FAIL', why)
print('passed %d of %d' % (passed, len(C) + len(J)))
