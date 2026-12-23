#!/usr/bin/env python3
"""V101WORK: Show Working for an equation, as the mark scheme works it (Sayer, 18 Dec: 2log5(3x-2) - log5 x = 2 said only
"Found by a sign change search, then checked exactly": subtracted logs were never taken).
    tests/v101worktest.py [--update] [-v] [--dump]      COST_SIM=path, COST_SIM_GIAC=path: other builds
1. every surveyed equation (v101worktest_cases.txt: the AQA papers' equations, GCSE-style kinds and every solve( of the other
   suites) in both builds (sim, and sim-giac: giac may find roots, the lines are CG100+'s): the screen, the answer and every
   Working line against v101worktest_expected.txt (read by hand against the mark schemes; --update writes it again);
2. the rule: no AQA-paper equation reaches the sign change search, or shows no Working, unless NO_EXACT names it (no exact
   method exists), and those say "No exact method";
3. checks written by hand: each method's lines in mark-scheme order, the roots rejected and why (log of a negative, a^x > 0,
   sqrt x >= 0, |..| = negative, a zero denominator, nCr's n), the answer;
4. Sayer's equation typed from HOME in Calculate (the log_a template from the Catalog), + on: {4} and its Working rows.
Prints 'passed N of M'.  Run without SIM_VANILLA (the script drops it)."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
UPDATE, VERB, DUMP = '--update' in sys.argv, '-v' in sys.argv, '--dump' in sys.argv
BUILDS = [('n', os.environ.get('COST_SIM', '../sim/build/sim')), ('g', os.environ.get('COST_SIM_GIAC', '../sim/build/sim-giac'))]
EXP = 'v101worktest_expected.txt'

# AQA-paper equations with no exact method (the paper asks for a sign change, iteration or Newton-Raphson)
NO_EXACT = {'solve(x-cos(x)=0)', 'solve(x^(3)=e^(6-2x))', 'solve(2x^(3)-4x-3=0)', 'solve(1/x=sec(2x))'}

CASES = []
for l in open('v101worktest_cases.txt', encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    k, src, mode, cmd = [p.strip() for p in l.split('|', 3)]
    CASES.append((k, src, mode, cmd))

TABLE = [(b'\xe5\xc2', '²'), (b'\xe5\xc3', '³'), (b'\xe6\x4f', 'π'), (b'\x90', 'x'), (b'\xb9', '/'), (b'\x87', '-'), (b'\x99', '-'),
         (b'\xa9', '×'), (b'\x86', '√'), (b'\x10', '≤'), (b'\x12', '≥'), (b'\x11', '≠'), (b'\x9c', '°')] + \
        [(bytes([0xe5, 0xc0 + d]), '⁰¹²³⁴⁵⁶⁷⁸⁹'[d]) for d in range(10)]
def readable(s):
    b = re.sub(rb'\\x([0-9a-f]{2})', lambda m: bytes([int(m.group(1), 16)]), s.encode('latin-1'))     # (TEXTLOG writes \x90)
    for a, r in TABLE: b = b.replace(a, r.encode())
    return b.decode('utf-8', 'replace')

def run_sim(sim, cmd, deg):
    e = dict(os.environ, SIM_CASTEXT='1', SIM_WORK='1', SIM_REASON='1')
    for k in ('SIM_VANILLA', 'SIM_DEG', 'SIM_RAD'): e.pop(k, None)
    if deg: e['SIM_DEG'] = '1'
    p = subprocess.run([sim.encode(), b'--cas', cmd.encode('latin-1')], capture_output=True, env=e, timeout=120)
    lines = p.stderr.decode('latin-1').split('\n')
    text = None; work = []
    for l in lines[1:]:
        if l.startswith('    = ') and text is None: text = l[6:]
        elif l.strip(): work.append(l.strip())
    return (lines[0] if lines else ''), text, work

def line(shown, text, work):
    esc = lambda s: s.encode('latin-1').decode('latin-1').encode('unicode_escape').decode('ascii')
    return ' | '.join([esc(shown)] + (['= ' + text] if text is not None else []) + [esc(w) for w in work])

num = re.compile(r'-?\d+\.\d+(?:e-?\d+)?')
def same(g, e):
    if g == e: return True
    a, b = num.findall(g), num.findall(e)
    return num.sub('#', g) == num.sub('#', e) and len(a) == len(b) and all(abs(float(x) - float(y)) < 1e-8 * (1 + abs(float(y))) for x, y in zip(a, b))

passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

builds = [(b, s) for b, s in BUILDS if os.path.exists(s)]
if len(builds) < 2: print('note: %s missing (build it: SIM_GIAC=... sim/build.sh)' % BUILDS[1][1])
jobs = [(b, s, k, src, mode, cmd) for b, s in builds for k, src, mode, cmd in CASES]
with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(lambda j: run_sim(j[1], j[5], j[4] == 'deg'), jobs))
R = {}
for j, r in zip(jobs, res): R[(j[0], j[5])] = r

if DUMP:
    for (b, s, k, src, mode, cmd), (shown, text, work) in zip(jobs, res):
        print('%s [%s] %s: %s\n   %s = %s\n   %s' % (b, k, src, cmd, readable(shown), text, '\n   '.join(readable(w) for w in work)))
    sys.exit(0)

# 1. golden
key = lambda b, mode, cmd: '%s|%s|%s' % (b, mode, cmd)
if UPDATE:
    with open(EXP, 'w', encoding='ascii') as f:
        for (b, s, k, src, mode, cmd), r in zip(jobs, res): f.write(key(b, mode, cmd) + '  =>  ' + line(*r) + '\n')
    print('wrote', EXP)
gold = {}
if os.path.exists(EXP):
    for l in open(EXP, encoding='ascii'):
        k_, _, v = l.rstrip('\n').partition('  =>  ')
        gold[k_] = v
for (b, s, k, src, mode, cmd), r in zip(jobs, res):
    g = gold.get(key(b, mode, cmd))
    got = line(*r)
    check('%s %s: %s' % (b, src, cmd), g is not None and same(got, g), '' if g is None else '\n     got  %s\n     want %s' % (got, g) if not same(got, g) else '')

# 2. the rule for AQA-paper equations
paper = [(k, src, mode, cmd) for k, src, mode, cmd in CASES if re.match(r'7356|7357', src)]
for b, s in builds:
    for k, src, mode, cmd in paper:
        shown, text, work = R[(b, cmd)]
        w = ' / '.join(readable(x) for x in work)
        if cmd in NO_EXACT:
            check('%s no exact method said: %s' % (b, cmd), 'No exact method' in w and text not in (None, '[]'), w)
        else:
            check('%s %s: a method, no sign change search' % (b, src), work and 'sign change' not in w and 'No exact method' not in w
                  and 'Found by' not in w, w)

# 3. by hand: (command, [what the Working says, in this order], answer)
HAND = [
 # Sayer's equation, as the brief gives it
 ('solve(2logb(5,3x-2)-logb(5,x)=2)', ['Power law:', 'Subtraction law:', 'Undo the log:', 'Clear the fraction:', '(4+((-37)*x)+(9*(x**2)))==0',
   '(((-1)+(9*x))*((-4)+x))==0', 'x=(1)/(9) or x=4', 'Reject x=(1)/(9): 3x-2>0 is needed for (5,3x-2)', 'Exactly one solution: x=4'], '[4]'),
]
HAND_MORE = [
 ('solve(2log(x)=log(4)+log(x+8))', ['Power law:', 'Addition law:', 'Same log both sides, so', 'x=-4 or x=8', 'Reject x=-4: x>0 is needed for log(x)',
   'Exactly one solution: x=8'], '[8]'),                                                                     # 7357/1 Jun23 Q6
 ('solve(ln(x+1)+ln(x-1)=ln(15)-2ln(7))', ['Addition law:', 'Same log both sides, so', 'Clear the fraction:',
   'Reject x=-(8)/(7): x-1>0 is needed for ln(x-1)', 'Exactly one solution: x=(8)/(7)'], '[(8/7)]'),            # 7356/2 Jun23 Q4
 ('solve(2logb(A,x)=logb(A,9)-logb(A,4),x)', ['Power law:', 'Same log both sides, so', 'Clear the fraction:', 'Reject x=-(3)/(2): x>0 is needed for',
   'Exactly one solution: x=(3)/(2)'], '[(3/2)]'),                                                          # 7357/3 Jun18 Q7b
 ('solve(logb(2,x)=3-logb(2,x-2))', ['Logs on one side:', 'Addition law:', 'Undo the log:', 'x=-2 or x=4', 'Reject x=-2: x>0 is needed for',
   'Exactly one solution: x=4'], '[4]'),
 ('solve(logb(2,x)+logb(4,x)=6)', ['Change of base:', 'Collect the logs:', 'Undo the log:', 'Exactly one solution: x=16'], '[16]'),
 ('solve(16^(x)-2^(2x+3)-9=0)', ['Let U = (4**x)', '(2**(3+(2*x)))==(8*U)', '(16**x)==(U**2)', 'A quadratic in U:', 'Factorise:', 'U=-1 or U=9',
   '4^(x)=-1 has no solution: 4^(x)>0', '4^(x)=9, so x=(ln(3))/(ln(2))', 'Exactly one solution'], '[((log(2)**(-1))*log(3))]'),   # 7356/2 Nov20 Q8b
 ('solve(5^(x-2)=7^(1570))', ['Take ln of both sides:', 'Exactly one solution: x=2+(1570ln(7))/(ln(5))'], '[(2+(1570*(log(5)**(-1))*log(7)))]'),  # 7357/2 Jun24 Q4
 ('solve(e^(2x)-3e^(x)-4=0)', ['Let U = (E**x)', 'U=-1 or U=4', 'e^(x)=-1 has no solution: e^(x)>0', 'e^(x)=4, so x=2ln(2)'], '[(2*log(2))]'),
 ('solve(2(N`C4)=51(N`C2),N)', ['Write out the combinations:', 'N=-15 or N=0 or N=1 or N=20', 'Reject N=-15, N=0, N=1: N must be a whole number, at least 4',
   'Exactly one solution: N=20'], '[20]'),                                                                    # 7357/3 Nov20 Q7b
 ('solve(2x+3sqrt(x)-2=0)', ['Let U = (x**(1/2))', 'A quadratic in U:', 'U=-2 or U=(1)/(2)', '√(x)=-2 has no solution: √(x)≥0',
   '√(x)=(1)/(2), so x=(1)/(4)'], '[(1/4)]'),
 ('solve(x^(4)-10x^(2)+1=0)', ['Let U = (x**2)', 'Quadratic formula', 'so x=√(2)-√(3) or x=√(3)-√(2)', 'so x=-√(2)-√(3) or x=√(2)+√(3)'], '*'),
 ('solve(abs(x-2)=2x+1)', ['Either', 'Or', 'Reject x=-3:', 'Check x=(1)/(3):', 'Exactly one solution: x=(1)/(3)'], '[(1/3)]'),
 ('solve(abs(x)=abs(x-2))', ['Either', 'No solution', 'Or', 'x=1', 'Exactly one solution: x=1'], '[1]'),
 ('solve(x/(x-1)=1/(x-1))', ['Multiply both sides by', 'Reject x=1: it makes x-1=0', 'No solution'], None),
 ('solve(x^(4)=-16)', ['Power on its own:', 'x⁴≥0 for every x, so no solution', 'No real roots'], None),
 ('solve(e^(x)+e^(-x)=1)', ['Let U = (E**x)', 'Multiply by U', 'A quadratic in U:', 'Quadratic formula', 'No real roots'], None),
 ('solve(tanh(x)=1/2)', ['Write in e^x:', 'Multiply by the bottom:', 'e^(x)=0 has no solution', 'so x=(ln(3))/(2)'], '*'),
]
HAND += HAND_MORE
for b, s in builds:
    for cmd, want, ans in HAND:
        shown, text, work = R.get((b, cmd)) or run_sim(s, cmd, False)
        w = [readable(x) for x in work]
        i = 0
        for x in w:
            if i < len(want) and want[i] in x: i += 1
        check('%s by hand: %s' % (b, cmd), i == len(want) and (text if ans == '*' else text == ans), 'stopped at %r; answer %s\n     %s' % (want[i] if i < len(want) else '', text, ' / '.join(w)))

# 4. typed from HOME, + on
LET = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR', L='RPAR',
           M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
S_ = lambda w: 'SHIFT CATALOG ' + ' '.join(LET[c] for c in w.upper())
SAYER = ('1 2 %s EXE 5 RIGHT 3 XTT MINUS 2 RIGHT MINUS %s EXE 5 RIGHT XTT RIGHT SHIFT LPAR 2 EXE' % (S_('logab'), S_('logab')))
def keyrun(keys):
    e = dict(os.environ, SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_APP='os')
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_DEG'): e.pop(k, None)
    return subprocess.run([builds[0][1]] + keys.split(), env=e, capture_output=True, timeout=120).stderr.decode('latin-1')
log = keyrun(SAYER)
last = log[log.rfind('KEY '):]
check('typed from HOME: {4} and no grey row', 'MATH 317 50 {4}' in last and 'TOOLS: Working' not in last, last[:400])
log = keyrun(SAYER + ' TOOLS EXE')
rows = [readable(l[5:]) for l in log.split('\n') if l.startswith('WORK ')]
want = ['Power law:', 'Subtraction law:', 'Undo the log:', 'Clear the fraction: (3x-2)²=25x', '9x²-37x+4=0', '(9x-1)(x-4)=0',
        'x=(1)/(9) or x=4', 'Reject x=(1)/(9): 3x-2>0 is needed for', 'Exactly one solution: x=4']
check('typed from HOME: the Working rows', len(rows) == len(want) and all(w in r for w, r in zip(want, rows)), ' / '.join(rows))
check('typed from HOME: no sign change search', rows and not any('sign change' in r for r in rows), ' / '.join(rows))

print('passed %d of %d' % (passed, total))
