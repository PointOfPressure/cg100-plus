#!/usr/bin/env python3
"""Equation > Simultaneous (Any) (V210SIMANY, src/cas_any.c, x_eqx.c): 2 to 6 equations of any kind.

1. The engine on simanytest_cases.txt, whose answers don't come from CG100+: every solution is put back into the equations
   here, in Python; "that is all of them", "No Solution" and "Infinitely Many" are said only where they are true.
2. On the screen, keys from HOME: the entry, rows that come as they are filled, the answers, what is said when there may be
   more, the Working, AC, and the linear ones against Casio's own Simultaneous.
    python3 tests/simanytest.py [-v]"""
import math, os, re, subprocess, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from concurrent.futures import ThreadPoolExecutor
import scratch
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, SIM, VERB = HERE + '/../src/', HERE + '/../sim/build/sim', '-v' in sys.argv
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('ok  ' if ok else 'FAIL', name, info if not ok else '')


# 1. ---- the engine
def left(eq):
    """the equation as left - right in Python"""
    l, r = eq.replace('^', '**').split('=')
    return re.sub(r'\be\b', 'E_', re.sub(r'\bln\(', 'log(', '(%s)-(%s)' % (l, r)))


def names(deg):
    k = math.pi / 180 if deg else 1
    return {'sin': lambda t: math.sin(t * k), 'cos': lambda t: math.cos(t * k), 'tan': lambda t: math.tan(t * k), 'log': math.log, 'sqrt': math.sqrt,
            'abs': abs, 'Abs': abs, 'E_': math.e, 'E': math.e, 'pi': math.pi, 'asin': math.asin, 'acos': math.acos, 'atan': math.atan}


def solutions(text, deg):
    v = eval(re.sub(r'\b([xA-Z])==', r'"\1",', text).replace('E**', 'E_**'), names(deg))
    return [{s[i]: float(s[i + 1]) for i in range(0, len(s), 2)} for s in ([v] if isinstance(v[0], str) else v)]


ANY = dict.fromkeys('xYZTUV', 1.0)      # (a letter that cancels out)
exe = scratch.DIR + '/simany'
ENGINE = 'cas cas_alg cas_int cas_trig cas_ineq cas_sim cas_steps cas_series cas_ode cas_tools cas_any'.split()
OBJ = [scratch.DIR + '/%s.o' % f for f in ENGINE + ['main']]
with ThreadPoolExecutor(6) as ex:       # (each file by itself: a quarter of the time)
    list(ex.map(lambda p: subprocess.check_call(['gcc', '-O1', '-w', '-I', SRC, '-c', '-o', p[1], p[0]]), zip([SRC + f + '.c' for f in ENGINE] + [HERE + '/simanytest.c'], OBJ)))
subprocess.check_call(['gcc', '-o', exe] + OBJ + ['-lm'])
cases = [[p.strip() for p in l.split('|')] for l in open(HERE + '/simanytest_cases.txt') if l[0] != '#']
out = subprocess.run([exe], input=''.join(c[1] + '\n' for c in cases), capture_output=True, text=True).stdout.splitlines()
check('the engine answers every line', len(out) == len(cases), '%d of %d' % (len(out), len(cases)))
for (want, eqs, pts), got in zip(cases, out):
    said, sure, _, _, text = got.split('\t')
    deg, sure = eqs.startswith('deg '), sure == '1'
    sols = solutions(text, deg) if said == 'FOUND' else []
    why = []
    for s in sols:
        for e in (eqs[4:] if deg else eqs).split(';'):
            big = max([1] + [abs(x) for x in s.values()])
            if not abs(eval(left(e), dict(names(deg), **dict(ANY, **s)))) < 1e-7 * big ** 3: why.append('%s is not on %s' % (s, e))
    pts = [dict((a, float(b)) for a, b in re.findall(r'(\w)=([^,)]+)', p)) for p in re.findall(r'\(.*?\)', pts)]
    lost = [p for p in pts if not any(all(abs(s.get(a, b) - b) < 1e-4 * (1 + abs(b)) for a, b in p.items()) for s in sols)]
    if want == 'none': why += [] if said == 'NONE' or (said == 'NOTFOUND' and not sure) else [said]
    elif want == 'many': why += [] if said == 'INFINITE' else [said]
    elif want[:3] == 'all': why += ['lost %s' % lost] if lost else [] if said == 'FOUND' and len(sols) == int(want[4:]) else ['%s %d' % (said, len(sols))]
    elif want == 'some': why += [] if said == 'FOUND' and not sure else [said + ' as all of them']
    else: why += [said] if said != 'FOUND' else ['lost %s' % lost] if lost and sure else []
    check('%s: %s' % (want, eqs), not why, why[:2])
known = [(c, o.split('\t')) for c, o in zip(cases, out) if c[0][:3] in ('all', 'non', 'man')]
check('it is sure wherever that can be known (164 of the 164)', all(o[1] == '1' for _, o in known), [c[1] for c, o in known if o[1] != '1'])


# 2. ---- the screen
def sim(keys, **more):
    env = dict(os.environ, SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1')
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_LOWER'): env.pop(k, None)
    env.update(more)
    r = subprocess.run([SIM] + keys.split(), env=env, capture_output=True, timeout=120)
    log = r.stderr.decode('latin-1')
    last = re.split(r'^KEY .*\n', log, flags=re.M)[-1]
    return r.stdout, last, log


OPEN, Y, EQ, GO = 'HOME 2 DOWN DOWN DOWN DOWN EXE ', 'ALPHA MINUS ', ' SHIFT LPAR ', 'NEXTTAB'
LINE = Y + EQ + 'XTT PLUS 1 EXE '                               # Y=x+1
CIRCLE = 'XTT SQUARE PLUS ' + Y + 'SQUARE' + EQ + '2 5 EXE '    # x^2+Y^2=25
S = {
    'list': OPEN[:-4], 'empty': OPEN,
    'two': OPEN + LINE + CIRCLE, 'curves': OPEN + LINE + CIRCLE + GO,
    'three': OPEN + LINE + CIRCLE + '1' + EQ + '1 EXE',
    'none': OPEN + 'XTT SQUARE PLUS ' + Y + 'SQUARE' + EQ + 'MINUS 1 EXE ' + LINE + GO,
    'many': OPEN + LINE + LINE + GO,
    'trig': OPEN + 'SIN XTT RPAR' + EQ + '1 FRAC 2 EXE ' + Y + EQ + 'XTT EXE ' + GO,
    'letters': OPEN + 'XTT PLUS ' + Y + 'PLUS ALPHA 0' + EQ + '1 EXE ' + LINE + GO,
    'work': OPEN + LINE + CIRCLE + GO + ' TOOLS EXE',
}
with ThreadPoolExecutor(8) as ex: R = dict(zip(S, ex.map(sim, S.values())))
has = lambda k, *t: all(x in R[k][1] for x in t)
check('the list has one entry for it', has('list', 'Simultaneous (Any)') and 'Curves' not in R['list'][1])
check('the form starts with three rows', has('empty', 'Eq1:', 'Eq3:') and 'Eq4:' not in R['empty'][1])
check('two filled: still three', 'Eq4:' not in R['two'][1])
check('the third filled: a fourth comes', has('three', 'Eq4:') and 'Eq5:' not in R['three'][1], R['three'][1])
check('line and circle: both points', has('curves', 'Solution 1', 'Solution 2', '\\x90=\\x874', '\\x90=3') and 'others' not in R['curves'][1], R['curves'][1])
check('a circle with radius^2 = -1: No Solution', has('none', 'No Solution'), R['none'][1])
check('the same line twice: Infinitely Many Solutions', has('many', 'Infinitely Many Solutions'), R['many'][1])
check('sin x=1/2: it says there may be others, 30 first', has('trig', 'found: there may be others', '\\x90=30'), R['trig'][1])
check('too few equations: how many are needed', has('letters', '3 letters need 3 equations'), R['letters'][1])
check('Working: substitution, line by line', has('work', 'Substitute:', 'Solve:'), R['work'][1])

# Casio's own Simultaneous and this one agree: the same linear systems typed into both
num = lambda v: ('MINUS ' if v < 0 else '') + ' '.join(str(abs(v)))
KEY = ['XTT', 'ALPHA MINUS', 'ALPHA 0', 'ALPHA DIV', 'ALPHA 1', 'ALPHA 2']      # x y z t u v
SYS = [[[2, 1, 7], [1, -1, 2]], [[3, 2, 12], [1, 1, 5]], [[1, 2, 5], [2, 4, 11]], [[1, 1, 2], [2, 2, 4]], [[4, 3, 1], [2, -5, 3]],
       [[1, 1, 1, 6], [2, -1, 1, 3], [1, 2, -1, 2]], [[1, 1, 1, 1, 10], [1, -1, 0, 0, 1], [0, 0, 1, -1, 1], [1, 0, -1, 0, 2]],
       [[1, 1, 1, 1, 1, 15], [1, -1, 0, 0, 0, -1], [0, 1, -1, 0, 0, -1], [0, 0, 1, -1, 0, -1], [0, 0, 0, 1, -1, -1]],
       [[1, 1, 1, 1, 1, 1, 21], [1, -1, 0, 0, 0, 0, -1], [0, 1, -1, 0, 0, 0, -1], [0, 0, 1, -1, 0, 0, -1], [0, 0, 0, 1, -1, 0, -1], [0, 0, 0, 0, 1, -1, -1]]]


def linear(m):
    n = len(m)
    own = 'HOME 2 EXE ' + 'DOWN ' * (n - 2) + 'EXE ' + ''.join(num(v) + ' EXE ' for r in m for v in r) + GO + ' DOWN' * (n - 1)
    ours = OPEN + ''.join(' PLUS '.join('LPAR %s RPAR %s' % (num(v), KEY[j]) for j, v in enumerate(r[:-1]) if v) + EQ + num(r[-1]) + ' EXE ' for r in m) + GO + ' DOWN' * (2 * n)
    return own, ours


def value(t):
    t = t.replace('\\x87', '-').replace('\\xb9', '/')
    try: return float(eval(t, {}))
    except Exception: return None


def read(log):
    """{letter: value} or the word, from the Result's lines"""
    log = log[log.index('KEY NEXTTAB'):]
    for w in ('No Solution', 'Infinitely'):
        if w in log: return w
    got = {}
    for a, b in re.findall(r'^(?:MATH|TEXT) \d+ \d+ (\\x90|[yztuv])=(\S+)$', log, re.M): got['x' if a[0] == '\\' else a.upper()] = value(b)
    for part in re.split(r'^KEY .*\n', log, flags=re.M):
        at = {int(y): t for y, t in re.findall(r'^TEXT 26 (\d+) ([X-ZT-V])$', part, re.M)}
        for y, v in re.findall(r'^(?:TEXT|MATH|FIELD) (?!26 )\d+ (\d+) (\S+)$', part, re.M):
            near = [t for k, t in at.items() if abs(k - int(y)) < 9]
            if near and value(v) is not None: got.setdefault('x' if near[0] == 'X' else near[0], value(v))
    return got


keys = [linear(m) for m in SYS]
with ThreadPoolExecutor(8) as ex: logs = list(ex.map(lambda k: sim(k)[2], [k for p in keys for k in p]))
for i, m in enumerate(SYS):
    a, b = read(logs[2 * i]), read(logs[2 * i + 1])
    same = a == b if isinstance(a, str) or isinstance(b, str) else len(b) == len(m) and set(a) == set(b) and all(abs(a[k] - b[k]) < 2e-3 for k in a)      # (Casio's table cuts at 5 places: -0.384 is -5/13)
    check('as Casio\'s own: %d unknowns, %s' % (len(m), m), same, (a, b))

# AC while it works: Break, and the equations are still there
HARD = OPEN + 'XTT SQUARE ALPHA MINUS PLUS ALPHA MINUS SQUARE ALPHA MINUS' + EQ + '5 EXE XTT SQUARE XTT MINUS XTT ALPHA MINUS SQUARE' + EQ + '2 EXE ' + GO
_, last, log = sim(HARD, SIM_WORKLOG='1')
works = [(int(a), int(b)) for a, b in re.findall(r'^WORK (\d+) (\d+)', log, re.M)]
n, looks = max(works, key=lambda w: w[1])
check('a long one is found numerically, and says so', 'found: there may be others' in last, last)
for part in (2, looks // 3, looks * 2 // 3):
    _, last, log = sim(HARD, SIM_WORKLOG='1', SIM_STOPAT='%d:%d' % (part, n))
    after = dict((int(a), int(b)) for a, b in re.findall(r'^WORK (\d+) (\d+)', log, re.M)).get(n, 0)
    check('AC at look %d of %d: Break' % (part, looks), 'Break' in last and 'Eq1:' in last, last)
    check('... and it stops there', after <= part + 400, after)

print('passed %d of %d' % (passed, total))
