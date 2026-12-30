#!/usr/bin/env python3
"""V1TRIG: sec, cosec and cot in the CAS (WhatUSay forum post 8 Dec; AQA 7357 Year 2 trig; ~/dev/cg100/TODO.md).
Replayed from HOME (SIM_APP=os, + on) with the novice's keys: the search finds sec, cosec, cot by name.
1. Entering: search SEC, COSEC, COT (and secant, cosecant, cotangent) types them; Catalog > Algebra ends with
   "sec x = 1÷cos x", "cosec x = 1÷sin x", "cot x = 1÷tan x" (EXE types sec( ...); Catalog > All > C has cosec(), cot()
   and All > S has sec() with + on, none of them with + off (SIM_VANILLA=1).
2. Evaluating: sec(60)=2, cosec(30)=2, cot(45)=1 (Degree), sec(π/3)=2, cosec(π/4)=√2, cot(π/6)=√3 (Radian), cosec(0)
   Math ERROR, cot(90)=0; more exact values through sim --eval.
3. The printed results (diff, integrate, simplify typed from the search), on screen in the textbook form:
   d/dx tan x = sec²x, sec x tan x, -cosec x cot x, -cosec²x; ∫sec²x = tan x, ∫sec x tan x = sec x, ∫cosec²x = -cot x,
   ∫cosec x cot x = -cosec x, ∫tan x = ln|sec x|, ∫cot x = ln|sin x|; 1+tan²x = sec²x, 1+cot²x = cosec²x. Each also
   checked to be the right value (the CAS's answer against the printed formula at 7 points).
4. Show Working uses them: the quotient rule rows end on sec²(x) ...; an integral names the standard result it used
   (∫sec²(x)dx=tan(x)); sec(2x) by the chain rule with dy/du = sec(u)tan(u); trig equations by the identities
   (Use sec²=1+tan², tan²=sec²-1, cot²=cosec²-1, cosec=1/sin, cot=1/tan), no spurious roots to reject; Show That keeps
   its tan = sin/cos rows.
5. Every answer drawn with sec, cosec, tan or cot (60 commands) has the value of the CAS's own answer.
    python3 tests/v1trigtest.py [-v]"""
import math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

def esc(s):
    return ''.join(c if ord(c) < 0x80 else '\\x%02x' % ord(c) for c in s)

def run(keys, vanilla=False, rad=False):
    e = dict(os.environ, SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_SLOW='1')     # (V200HOLD: SLOW: every row's words are logged)
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_DEG', 'SIM_LOWER'): e.pop(k, None)
    if vanilla: e['SIM_VANILLA'] = '1'
    if rad: e['SIM_RAD'] = '1'
    r = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=120)
    return esc(r.stderr.decode('latin-1'))

def strings(log):
    after = log[log.find('\n', log.rfind('KEY ')) + 1:].splitlines()
    out = []
    for l in after:
        p = l.split(' ', 3)
        if p[0] in ('TEXT', 'MATH', 'FIELD') and len(p) == 4 and p[3].strip(): out.append(p[3])
    return out

def ordered(have, want):
    at, miss = 0, []
    for w in want:
        for i in range(at, len(have) + 1):
            if i == len(have): miss.append(w); break
            if w in have[i]: at = i + 1; break
    return miss

L = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR', L='RPAR',
         M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
L[' '] = 'DOT'
def word(w): return ' '.join(L[c] for c in w.upper())
def S(w): return '1 SHIFT CATALOG ' + word(w) + ' '               # HOME > Calculate, then the search
def fn(w): return 'SHIFT CATALOG ' + word(w) + ' EXE '           # sec( cosec( cot( diff( ... typed from the search
SEC, CSC, COT, PI = fn('sec'), fn('cosec'), fn('cot'), 'SHIFT 7 '
X, SQ, FR, NEG, TM, INT = r'\x90', r'\xe5\xc2', r'\xb9', r'\x87', r'\xa9', r'\xe6\xbb'
W = ' TOOLS EXE'                                                  # TOOLS > Show Working
DIFF, INTG, SIMP = S('diff') + 'EXE ', S('integrate') + 'EXE ', S('simplify') + 'EXE '

#--- 1. entering --------------------------------------------------------------------------------------
CASES = []          # (name, keys, rad, vanilla, [shown, in order], [never shown])
for w, first in (('sec', 'sec()  1' + FR + 'cos x'), ('cosec', 'cosec()  1' + FR + 'sin x'), ('cot', 'cot()  1' + FR + 'tan x'),
                 ('secant', 'sec()'), ('cosecant', 'cosec()'), ('cotangent', 'cot()')):
    CASES.append(('search "%s": %s first' % (w, first.split()[0]), S(w), False, False, ['Search: ' + w.upper(), first], ['No Match']))
ALG = '1 CATALOG UP UP UP EXE DOWN DOWN EXE UP UP UP'     # Catalog > Algebra > Trigonometry, from its end
CASES += [
    ('Catalog > Algebra > Trigonometry: sec, cosec, cot rows after the commands', ALG, False, False,
     ['Trigonometry', 'sec x = 1' + FR + 'cos x', 'cosec x = 1' + FR + 'sin x', 'cot x = 1' + FR + 'tan x'], []),
    ('Catalog > Algebra > sec x = 1/cos x: EXE types sec()', ALG + ' EXE 6 0 EXE', False, False, ['sec(60)', '2'], ['ERROR', '))']),
    ('Catalog > Algebra > cot x = 1/tan x: EXE types cot()', ALG + ' DOWN DOWN EXE 4 5 EXE', False, False, ['cot(45)', '1'], ['ERROR', '))']),
    ('Catalog > All > C: cosec() between cos^-1() and cosh()', '1 CATALOG UP EXE DOWN DOWN EXE' + ' DOWN' * 25, False, False,
     ['cos()', 'cos' + r'\xe5\xca' + '()', 'cosec()', 'cosh()'], []),
    ('Catalog > All > C: cot() before CrossP(,)', '1 CATALOG UP EXE DOWN DOWN EXE' + ' DOWN' * 29, False, False, ['cot()', 'CrossP(,)'], []),
    ('Catalog > All > S: sec() before Seq(,,,,)', '1 CATALOG UP EXE' + ' DOWN' * 18 + ' EXE' + ' DOWN' * 4, False, False, ['sec()', 'Seq('], []),
    ('+ off: Catalog > All > C has no cosec() or cot()', '1 CATALOG UP EXE DOWN DOWN EXE' + ' DOWN' * 25, False, True, ['cosh()'], ['cosec()', 'cot()']),
]
#--- 2. evaluating ------------------------------------------------------------------------------------
CASES += [
    ('sec(60) = 2 (Degree)', S('sec') + 'EXE 6 0 RPAR EXE', False, False, ['sec(60)', '2'], ['ERROR']),
    ('cosec(30) = 2 (Degree)', S('cosec') + 'EXE 3 0 RPAR EXE', False, False, ['cosec(30)', '2'], ['ERROR']),
    ('cot(45) = 1 (Degree)', S('cot') + 'EXE 4 5 RPAR EXE', False, False, ['cot(45)', '1'], ['ERROR']),
    ('cot(90) = 0 (Degree)', S('cot') + 'EXE 9 0 RPAR EXE', False, False, ['cot(90)', '0'], ['ERROR']),
    ('sec(pi/3) = 2 (Radian)', S('sec') + 'EXE ' + PI + 'DIV 3 RPAR EXE', True, False, ['sec(' + r'\xe6O' + FR + '3)', '2'], ['ERROR', '1.99']),
    ('cosec(pi/4) = sqrt 2 (Radian)', S('cosec') + 'EXE ' + PI + 'DIV 4 RPAR EXE', True, False, [r'\x86(2)'], ['ERROR']),
    ('cot(pi/6) = sqrt 3 (Radian)', S('cot') + 'EXE ' + PI + 'DIV 6 RPAR EXE', True, False, [r'\x86(3)'], ['ERROR']),
    ('cosec(0): Math ERROR', S('cosec') + 'EXE 0 RPAR EXE', False, False, ['Math ERROR'], []),
]
#--- 3. and 4. the printed results and their Working ---------------------------------------------------
X_ = 'XTT '
R = [
    # name, keys after the command, answer shown, Working rows in order
    ('d/dx tan x = sec^2 x', DIFF + 'TAN XTT RPAR EXE', 'sec(' + X + ')' + SQ,
     ['Quotient rule: u=sin(x), v=cos(x)', '=sec' + SQ + '(x)']),
    ('d/dx sec x = sec x tan x', DIFF + SEC + 'XTT RPAR EXE', 'sec(' + X + ')tan(' + X + ')',
     ['sec(x)=(1)' + FR + '(cos(x))', 'Quotient rule: u=1, v=cos(x)', '=sec(x)tan(x)']),
    ('d/dx cosec x = -cosec x cot x', DIFF + CSC + 'XTT RPAR EXE', NEG + 'cosec(' + X + ')cot(' + X + ')',
     ['Quotient rule: u=1, v=sin(x)', '=-cosec(x)cot(x)']),
    ('d/dx cot x = -cosec^2 x', DIFF + COT + 'XTT RPAR EXE', NEG + 'cosec(' + X + ')' + SQ,
     ['Quotient rule: u=cos(x), v=sin(x)', '=-cosec' + SQ + '(x)']),
    ('integral sec^2 x = tan x', INTG + SEC + 'XTT RPAR SQUARE EXE', 'tan(' + X + ')+C',
     ['Standard integral', INT + 'sec' + SQ + '(' + X + ')d' + X + '=tan(' + X + ')', '= tan(' + X + ')+c']),
    ('integral sec x tan x = sec x', INTG + SEC + 'XTT RPAR TAN XTT RPAR EXE', 'sec(' + X + ')+C',
     ['Standard integral', INT + 'sec(' + X + ')tan(' + X + ')d' + X + '=sec(' + X + ')', '= sec(' + X + ')+c']),
    ('integral cosec^2 x = -cot x', INTG + CSC + 'XTT RPAR SQUARE EXE', NEG + 'cot(' + X + ')+C',
     ['Standard integral', INT + 'cosec' + SQ + '(' + X + ')d' + X + '=-cot(' + X + ')']),
    ('integral cosec x cot x = -cosec x', INTG + CSC + 'XTT RPAR ' + COT + 'XTT RPAR EXE', NEG + 'cosec(' + X + ')+C',
     ['Standard integral', INT + 'cosec(' + X + ')cot(' + X + ')d' + X + '=-cosec(' + X + ')']),
    ('integral tan x = ln|sec x|', INTG + 'TAN XTT RPAR EXE', 'sec(' + X + ')',
     ['Standard integral', INT + 'tan(' + X + ')d' + X + '=ln|sec(' + X + ')|']),
    ('integral cot x = ln|sin x|', INTG + COT + 'XTT RPAR EXE', 'sin(' + X + ')',
     ['Standard integral', INT + 'cot(' + X + ')d' + X + '=ln|sin(' + X + ')|']),
    ('1+tan^2 x = sec^2 x (simplify)', SIMP + '1 PLUS TAN XTT RPAR SQUARE EXE', 'sec(' + X + ')' + SQ, []),
    ('1+cot^2 x = cosec^2 x (simplify)', SIMP + '1 PLUS ' + COT + 'XTT RPAR SQUARE EXE', 'cosec(' + X + ')' + SQ, []),
    ('d/dx sec 2x = 2sec 2x tan 2x, by the chain rule', DIFF + SEC + '2 XTT RPAR EXE', '2sec(2' + X + ')tan(2' + X + ')',
     ['Chain rule: u=2' + X, 'du/dx=2', 'y=sec(u), dy/du=sec(u)tan(u)', 'dy/dx = dy/du ' + TM + ' du/dx = 2sec(2' + X + ')tan(2' + X + ')']),
    ('d/dx x sec x: product rule, v=sec x', DIFF + 'XTT ' + SEC + 'XTT RPAR EXE', X + 'sec(' + X + ')tan(' + X + ')+sec(' + X + ')',
     ['Product rule: u=' + X, 'v=sec(' + X + ')', 'dv/dx=sec(' + X + ')tan(' + X + ')']),
    ('d/dx sec^2 x = 2sec^2 x tan x, ends on it', DIFF + SEC + 'XTT RPAR SQUARE EXE', '2sec(' + X + ')' + SQ + 'tan(' + X + ')',
     ['Chain rule: u=cos(' + X + ')', '=2sec(' + X + ')' + SQ + 'tan(' + X + ')']),
    ('d/dx ln(sec x) = tan x', DIFF + 'SHIFT EXP ' + SEC + 'XTT RPAR RPAR EXE', 'tan(' + X + ')', ['Chain rule: u=sec(' + X + ')']),
    ('integral sec x = ln|sec x + tan x|', INTG + SEC + 'XTT RPAR EXE', 'sec(' + X + ')+tan(' + X + ')',
     [INT + 'sec(' + X + ')d' + X + '=ln|sec(' + X + ')+tan(' + X + ')|']),
    ('integral tan 2x = ln|sec 2x|/2', INTG + 'TAN 2 XTT RPAR EXE', 'sec(2' + X + ')', ['Standard integral']),
    ('d/dx tan x / x = (x sec^2 x - tan x)/x^2', DIFF + 'TAN XTT RPAR DIV XTT EXE', X + 'sec(' + X + ')' + SQ + '-tan(' + X + ')',
     ['Quotient rule: u=tan(' + X + ')']),
]
for name, keys, ans, rows in R:
    CASES.append((name + ': on screen', keys, True, False, [ans], ['ERROR', '(1)' + FR + '(cos(', '(1)' + FR + '(sin(']))
    if rows: CASES.append((name + ': Working', keys + W, True, False, rows, ['ERROR'], 'work'))
#--- trig equations: the identities (Trig Solve's screen through the search; the critique's nov5/q12b) --
Q12B = ('1 SHIFT CATALOG SQUARE PLUS XTT SQRT DIV DOT 2 XTT RPAR 1 SQUARE DOT 9 EXP DOT DIV XTT 8 DOWN DOWN DOWN DOWN EXE 2 '
        'SHIFT CATALOG SQRT 9 DIV EXE SQUARE XTT PLUS 2 SHIFT CATALOG SQRT 9 MUL SQUARE SQRT EXE SQUARE XTT SHIFT LPAR 1 PLUS 4 '
        'SHIFT CATALOG SQRT 9 MUL SQUARE SQRT EXE XTT EXE EXE EXE EXE EXE')
CASES += [
    ('Trig Solve 2cot^2 x + 2cosec^2 x = 1 + 4cosec x: 41.81, 138.19, cot^2=cosec^2-1, no rejected roots', Q12B, False, False,
     ['41.81', '138.18', 'Every root in', 'Use cot' + SQ + '=cosec' + SQ + '-1, cosec=1/sin', '3sin(' + X + ')', '+4sin(' + X + ')-4=0'],
     ['Rejected', 'A denominator is 0']),
]
TS = S('trigsolve') + 'EXE '
CASES += [
    ('trigsolve 2sec^2 x = 3tan x + 3: sec^2=1+tan^2, a quadratic in tan', TS + '2 ' + SEC + 'XTT RPAR SQUARE SHIFT LPAR 3 TAN XTT RPAR PLUS 3 EXE EXE EXE EXE EXE' + ' DOWN' * 12,
     False, False, ['60.68348889', '164.3165111', '240.6834889', '344.3165111', 'Use sec' + SQ + '=1+tan' + SQ, '2tan(' + X + ')', '-3tan(' + X + ')-1=0', 'In the range: ' + X + ' = 164.3165111, '], ['Rejected'], 'form'),
    ('trigsolve tan^2 x - 3sec x + 3 = 0: tan^2=sec^2-1, 2cos^2 x - 3cos x + 1 = 0', TS + 'TAN XTT RPAR SQUARE MINUS 3 ' + SEC + 'XTT RPAR PLUS 3 SHIFT LPAR 0 EXE EXE EXE EXE EXE' + ' DOWN' * 12,
     False, False, ['Use tan' + SQ + '=sec' + SQ + '-1, sec=1/cos', '2cos(' + X + ')', '-3cos(' + X + ')+1=0', 'In the range: ' + X + ' = 60, 300'], ['Rejected'], 'form'),
    ('trigsolve cot x = sqrt 3: cot=1/tan, 30 and 210, not by sin', TS + COT + 'XTT RPAR SHIFT LPAR SQRT 3 RIGHT EXE EXE EXE EXE EXE' + ' DOWN' * 12,
     False, False, ['Use cot=1/tan', 'tan(' + X + ') = ', 'In the range: ' + X + ' = 30, 210'], ['Solve sin'], 'form'),
    ('trigsolve cosec x = 2: cosec=1/sin, 30 and 150', TS + CSC + 'XTT RPAR SHIFT LPAR 2 EXE EXE EXE EXE EXE' + ' DOWN' * 12,
     False, False, ['Use cosec=1/sin', '2sin(' + X + ')-1=0', 'In the range: ' + X + ' = 30, 150'], [], 'form'),
    ('trigsolve cosec^2 x - cot x = 3: cosec^2=1+cot^2, no root rejected', TS + CSC + 'XTT RPAR SQUARE MINUS ' + COT + 'XTT RPAR SHIFT LPAR 3 EXE EXE EXE EXE EXE' + ' DOWN' * 12,
     False, False, ['26.56505118', '135', '206.5650512', 'Use cosec' + SQ + '=1+cot' + SQ + ', cot=1/tan', '2tan(' + X + ')', '+tan(' + X + ')-1=0', '135, 315'], ['Rejected'], 'form'),
]

def work(log):
    return [l[5:] for l in log.splitlines() if l.startswith('WORK ')]

def since_run(log):
    """every row drawn from the last EXE on (the form's results, scrolled through)"""
    out = []
    for l in log[log.rfind('KEY EXE'):].splitlines():
        p = l.split(' ', 3)
        if p[0] in ('TEXT', 'MATH', 'FIELD') and len(p) == 4 and p[3].strip(): out.append(p[3])
    return out

def case(c):
    name, keys, rad, van, want, never = c[:6]
    how = c[6] if len(c) > 6 else ''
    log = run(keys, van, rad)
    s = work(log) if how == 'work' else since_run(log) if how == 'form' else strings(log)
    miss = ordered(s, want)
    bad = [n for n in never if any(n in x for x in s)]
    return name, not miss and not bad, ('missing %s; never %s; drawn: %s' % (miss, bad, ' | '.join(s)[:600])) if miss or bad else ''

#--- 5. every answer drawn with sec, cosec, tan, cot: the value of the CAS's own answer ------------------
def casrun(cmds, rad=True):
    e = dict(os.environ, SIM_CASTEXT='1')
    if rad: e['SIM_RAD'] = '1'
    r = subprocess.run([SIM, '--cas'] + cmds, env=e, capture_output=True, timeout=300)
    lines = r.stderr.decode('latin-1').splitlines()
    out, cur = [], None
    for l in lines:
        if not l.startswith('    '):
            cur = [l, None]; out.append(cur)
        elif l.startswith('    = ') and cur: cur[1] = l[6:]
    return out

def drawn_value(t, x):
    """the drawn answer (Casio linear text) as a value at x: sec, cosec, cot, |..| read as plain brackets (x in (0.2, 1.2))"""
    s = t.replace('+C', '')
    for a, b in (('\x90', 'x'), ('\xe5\xc2', '**2'), ('\xe5\xc3', '**3'), ('\xb9', '/'), ('\x87', '-'), ('\xa9', '*'), ('\x86', 'sqrt'),
                 ('\xe6O', 'pi'), ('ln(', 'log('), ('^', '**')):
        s = s.replace(a, b)
    s = re.sub(r'(?<=[0-9x)])(?=[a-z(])', '*', s)
    s = s.replace('**', '^^').replace('*^^', '**').replace('^^', '**')
    s = re.sub(r'(?<=[a-z])\*\(', '(', s)
    env = dict(x=x, sin=math.sin, cos=math.cos, tan=math.tan, sec=lambda u: 1 / math.cos(u), cosec=lambda u: 1 / math.sin(u),
               cot=lambda u: 1 / math.tan(u), log=lambda v: math.log(abs(v)), sqrt=math.sqrt, pi=math.pi, exp=math.exp, e=math.e)
    return eval(s, {'__builtins__': {}}, env)

def cas_value(t, x):
    s = t.replace('Abs', 'abs').replace('log', 'log').replace('E', 'e')
    env = dict(x=x, sin=math.sin, cos=math.cos, tan=math.tan, log=math.log, abs=abs, pi=math.pi, e=math.e, sqrt=math.sqrt, exp=math.exp)
    return eval(s, {'__builtins__': {}}, env)

FNS = ['sec(x)', 'cosec(x)', 'cot(x)', 'tan(x)', 'sec(2x)', 'cosec(3x)', 'cot(x/2)', 'sec(x)^(2)', 'cosec(x)^(2)', 'cot(x)^(2)',
       'x*sec(x)', 'x^(2)*tan(x)', 'sec(x)tan(x)', 'cosec(x)cot(x)', 'tan(x)/x', 'sec(x)/x', 'e^(x)*sec(x)', 'ln(sec(x))', 'ln(sin(x))',
       'sec(x)^(3)', 'tan(x)^(2)', '1/(1+tan(x))', 'sin(x)/cos(x)^(2)', 'cos(x)/sin(x)^(2)', '1/cos(x)', '1/sin(x)^(2)']
CMDS = ['diff(%s)' % f for f in FNS] + ['integrate(%s)' % f for f in FNS[:14] if f not in ('x*sec(x)', 'x^(2)*tan(x)')] + \
       ['simplify(%s)' % f for f in ('1+tan(x)^(2)', '1+cot(x)^(2)', 'sec(x)^(2)-tan(x)^(2)', 'sin(x)*sec(x)', 'tan(x)/sin(x)',
                                    'sec(x)/cosec(x)', 'cos(x)*cosec(x)', '1/tan(x)', 'tan(x)+cot(x)')]

def main():
    with ThreadPoolExecutor(16) as ex:
        for name, ok, info in ex.map(case, CASES): check(name, ok, info)
    # exact values through the evaluator (sim --eval)
    ev = [('@rad', None), ('sec(pi/3)', '2'), ('cosec(pi/6)', '2'), ('cot(pi/4)', '1'), ('sec(pi/4)', '\x86(2)'), ('cosec(pi/3)', '(2\x86(3))\xb9(3)'),
          ('cot(pi/6)', '\x86(3)'), ('sec(2pi/3)', '\x872'), ('cot(3pi/4)', '\x871'), ('cosec(pi/2)', '1'), ('@deg', None), ('sec(60)', '2'),
          ('cosec(30)', '2'), ('cot(45)', '1'), ('sec(45)', '\x86(2)'), ('cosec(60)', '(2\x86(3))\xb9(3)'), ('cot(30)', '\x86(3)'),
          ('sec(120)', '\x872'), ('cot(135)', '\x871'), ('cot(90)', '0'), ('sec(90)', 'ERR'), ('cosec(180)', 'ERR')]
    r = subprocess.run([SIM, '--eval'], input='\n'.join(l for l, w in ev).encode('latin-1'), capture_output=True, timeout=60)
    outs = r.stdout.decode('latin-1').splitlines()
    for (l, w), o in zip([e for e in ev if e[1]], outs):
        ok = o.startswith('ERR') if w == 'ERR' else o.startswith('OK ' + w + ' |')
        check('exact value %s = %s' % (l, esc(w)), ok, esc(o))
    # the listed results are the right values (the CAS's answer against the printed formula)
    lst = [('diff(tan(x))', lambda x: 1 / math.cos(x) ** 2), ('diff(sec(x))', lambda x: math.tan(x) / math.cos(x)),
           ('diff(cosec(x))', lambda x: -1 / (math.sin(x) * math.tan(x))), ('diff(cot(x))', lambda x: -1 / math.sin(x) ** 2),
           ('integrate(sec(x)^(2))', math.tan), ('integrate(sec(x)tan(x))', lambda x: 1 / math.cos(x)),
           ('integrate(cosec(x)^(2))', lambda x: -1 / math.tan(x)), ('integrate(cosec(x)cot(x))', lambda x: -1 / math.sin(x)),
           ('integrate(tan(x))', lambda x: math.log(abs(1 / math.cos(x)))), ('integrate(cot(x))', lambda x: math.log(abs(math.sin(x)))),
           ('simplify(1+tan(x)^(2))', lambda x: 1 / math.cos(x) ** 2), ('simplify(1+cot(x)^(2))', lambda x: 1 / math.sin(x) ** 2)]
    res = casrun([c for c, f in lst])
    for (c, f), (shown, ct) in zip(lst, res):
        pts = [0.3, 0.7, 1.1, 2.0, 2.6, 4.0, 5.5]
        ok = ct is not None and all(abs(cas_value(ct, x) - f(x)) < 1e-9 * (1 + abs(f(x))) for x in pts)
        check('%s is the printed formula (7 points)' % c, ok, esc(str(ct)))
    # 5. drawn == CAS value
    res = casrun(CMDS)
    for c, (shown, ct) in zip(CMDS, res):
        if ct is None: check('%s: answered' % c, False, esc(shown)); continue
        try:
            ok = all(abs(drawn_value(shown, x) - cas_value(ct, x)) < 1e-9 * (1 + abs(cas_value(ct, x))) for x in (0.25, 0.5, 0.8, 1.1))
        except Exception as e:
            ok = False; shown += '  (%s)' % e
        check('%s: drawn %s = the CAS value' % (c, esc(shown)), ok, esc(str(ct)))
    print('v1trigtest: passed %d of %d' % (passed, total))

if __name__ == '__main__':
    main()
