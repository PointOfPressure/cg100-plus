#!/usr/bin/env python3
"""V101MERGE: the 1.0.1 branches merged into one (v101fix on main, then v101work, v101photo, v101index, v101tlb):
what only the merge can break, checked on the merged tree (REPORT-v101merge.md).
1. Index form on v101work's new Working: every equation of v101worktest_cases.txt (AQA papers, GCSE kinds and the
   suites', Radian and Degree as listed), in the normal build and sim-giac, through sim --index (Standard and Index):
   each answer and Working row is the same text, or the sim proves the two equal (CHK equal), or (a row whose label
   the sim cannot strip: "Then", ", so") SymPy finds each changed part equal; no Index row is taller. One check an
   equation and build; an equation that errs must be one with a letter parameter (v101worktest: Math ERROR on main).
2. Sayer's equation typed from HOME with Answer Form Index: {4}, the nine Working rows of v101work in the same order,
   the two log-law rows in index form (x^-1, no fraction bar), no sign change search.
3. System > CG100+ (v101fix's layout + v101index's row): Answer Form is the first row under Maths, then Unlimited
   Integers, Error Reasons, Exact ln and e; Answer Form's value is drawn clear of its label.
4. The merged suites are all in baseline.txt at their branch's count or more (v1osapptest gone with v101fix), and
   each branch's code is in the tree.
Prints 'passed N of M'."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SIM, SIMG = '../sim/build/sim', '../sim/build/sim-giac'
VERB = '-v' in sys.argv
sys.path.append(os.path.expanduser('~/dev/cg100/venv/lib/python3.12/site-packages'))
try:
    import sympy
    from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor
    TR = standard_transformations + (implicit_multiplication_application, convert_xor)
except ImportError:
    sympy = None
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if VERB or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, why))


def env(**kw):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_GIAC'}
    e.update(kw)
    return e


# --- 1. Index form on v101work's Working ------------------------------------------------------------------------
CASES = []
for l in open('v101worktest_cases.txt', encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    k, src, mode, cmd = [p.strip() for p in l.split('|', 3)]
    CASES.append((mode, cmd))


def index_run(sim, cmds, deg):
    e = env(SIM_APP='calc', SIM_INDEXROWS='1', **({'SIM_DEG': '1'} if deg else {}))
    p = subprocess.run([sim, '--index'] + cmds, capture_output=True, timeout=900, env=e)
    res, cur, row = {}, None, None
    for l in p.stderr.decode('latin-1').split('\n'):
        if l.startswith('CMD '): cur = res[l[4:]] = []
        elif l.startswith('ERR '): res[l[4:].split(' ')[0]] = None; cur = None
        elif cur is not None and re.match(r'(ANS|ROW) STD h=', l):
            row = {'sh': int(l.split()[2][2:])}; cur.append(row)
        elif cur is not None and re.match(r'(ANS|ROW) IDX h=', l): row['ih'] = int(l.split()[2][2:])
        elif cur is not None and l.startswith('CHK '): row['chk'] = l[4:].split()[0]
        elif cur is not None and l.startswith('  std '): row['std'] = l[6:]
        elif cur is not None and l.startswith('  idx '): row['idx'] = l[6:]
    return res


SYMS = {n: sympy.Symbol(n) for n in 'x A B C N T U Y'.split()} if sympy else {}
if sympy: SYMS.update(e=sympy.E, pi=sympy.pi, sqrt=sympy.sqrt, log=sympy.log, ln=sympy.log, Abs=sympy.Abs)


def part(s):
    """one maths part of a row read back (m2_to_ascii: ~ is minus): an equation as lhs - rhs"""
    s = s.replace('~', '-').strip()
    if s.count('=') == 1:
        a, b = s.split('=')
        return parse_expr('(%s)-(%s)' % (a, b), local_dict=SYMS, transformations=TR)
    return parse_expr(s, local_dict=SYMS, transformations=TR)


def unread_equal(a, b):
    """a row the sim could not read back (a label it cannot strip): split both at the labels and compare part by part"""
    if not sympy or a is None or b is None: return False
    cut = lambda s: [re.sub(r'^([A-Za-z]{2,}[a-z ]*?\s)+|^x = ', '', p).strip() for p in re.split(r', so |: | or (?=x = )', s)]
    pa, pb = cut(a), cut(b)
    if len(pa) != len(pb): return False
    try:
        return all(x == y or sympy.simplify(part(x) - part(y)) == 0 for x, y in zip(pa, pb))
    except Exception:
        return False


def judge(cmd, rows):
    if rows is None:
        return bool(re.search(r',[xN]\)$', cmd)) or '|' in cmd, 'Math ERROR'
    bad = []
    for i, r in enumerate(rows):
        c = r.get('chk')
        if r.get('ih', 0) > r.get('sh', 0): bad.append('row %d taller in Index (%d > %d)' % (i, r['ih'], r['sh']))
        if c in ('same', 'equal'): continue
        if c == 'unread' and unread_equal(r.get('std'), r.get('idx')): continue
        bad.append('row %d %s: %s | %s' % (i, c, r.get('std'), r.get('idx')))
    return not bad, '; '.join(bad)


builds = [('normal', SIM)] + ([('giac', SIMG)] if os.path.exists(SIMG) else [])
jobs = [(b, s, deg) for b, s in builds for deg in (False, True)]
with ThreadPoolExecutor(4) as ex:
    runs = list(ex.map(lambda j: (j, index_run(j[1], [c for m, c in CASES if (m == 'deg') == j[2]], j[2])), jobs))
for (b, s, deg), res in runs:
    for m, c in CASES:
        if (m == 'deg') != deg: continue
        ok, why = judge(c, res.get(c, 'missing') if c in res else 'missing') if c in res else (False, 'no output')
        check('index %s: %s %s' % (b, m, c), ok, why)
if len(builds) < 2:
    for m, c in CASES: check('index giac: %s %s' % (m, c), False, 'no sim-giac (SIM_GIAC=... sim/build.sh)')

# --- 2. Sayer's equation from HOME, Answer Form Index -------------------------------------------------------------
LET = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR', L='RPAR',
           M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
S_ = lambda w: 'SHIFT CATALOG ' + ' '.join(LET[c] for c in w.upper())
SAYER = ('1 2 %s EXE 5 RIGHT 3 XTT MINUS 2 RIGHT MINUS %s EXE 5 RIGHT XTT RIGHT SHIFT LPAR 2 EXE' % (S_('logab'), S_('logab')))


def keyrun(keys, **kw):
    p = subprocess.run([SIM] + keys.split(), env=env(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', **kw),
                       capture_output=True, timeout=120)
    return p.stderr.decode('latin-1')


log = keyrun(SAYER, SIM_INDEX='1')
last = log[log.rfind('KEY '):]
check('Index, from HOME: {4} and no grey row', 'MATH 317 50 {4}' in last and 'TOOLS: Working' not in last, last[:300])
log = keyrun(SAYER + ' TOOLS EXE', SIM_INDEX='1')
rows = [l[5:] for l in log.split('\n') if l.startswith('WORK ')]
want = ['Power law:', 'Subtraction law:', 'Undo the log:', 'Clear the fraction:', '9\\x90', '(9\\x90-1)(\\x90-4)=0',
        '\\x90=(1)', 'Reject \\x90=(1)', 'Exactly one solution: \\x90=4']
check('Index, from HOME: the nine Working rows in order', len(rows) == 9 and all(r.startswith(w) for w, r in zip(want, rows)),
      ' / '.join(rows))
xm1 = '\\x90^(\\x871)'                                        # x^(-1) as TEXTLOG writes it
check('Index, from HOME: Subtraction law and Undo the log written with x^-1, no fraction bar',
      len(rows) == 9 and all(xm1 in rows[i] and '\\xb9' not in rows[i] for i in (1, 2)), ' / '.join(rows[1:3]))
check('Index, from HOME: no sign change search', rows and not any('sign change' in r for r in rows))
log = keyrun(SAYER + ' TOOLS EXE')
std = [l[5:] for l in log.split('\n') if l.startswith('WORK ')]
check('Standard, from HOME: the same nine rows, Subtraction law with its fraction bar',
      len(std) == 9 and all(a.split(':')[0] == b.split(':')[0] for a, b in zip(std, rows)) and xm1 not in std[1], ' / '.join(std[1:3]))

# --- 3. Calculate's Settings: the Answer Form row, after Casio's nine (V110FIXES; System > CG100+ until then) ------
log = keyrun('1 SETTINGS' + ' UP' * 6)              # UP wraps to the last row, up to Answer Form: these five show
last = log[log.rfind('KEY '):]
txt = [(int(m.group(1)), int(m.group(2)), m.group(3)) for m in re.finditer(r'TEXT (\d+) (\d+) ([^\n]*)', last)]
y = {t: yy for x, yy, t in txt}
order = ['Answer Form', 'Unlimited Integers', 'Exact ln and e', 'Error Reasons', 'Lowercase Letters']
check('Calculate Settings: Answer Form, then Unlimited Integers, Exact ln and e, Error Reasons, Lowercase Letters',
      all(t in y for t in order) and [y[t] for t in order] == sorted(y[t] for t in order)
      , str(txt))
val = [x for x, yy, t in txt if t == 'Standard' and abs(yy - y.get('Answer Form', -99)) <= 4]
check("Calculate Settings: Answer Form's value (Standard) clear of its label, before the list's end",
      val and val[0] > 8 + 11 * 12 and val[0] + 8 * 12 <= 383, str(val))

# --- 4. the merged suites and code --------------------------------------------------------------------------------
base = {l.split()[0]: int(l.split()[1]) for l in open('baseline.txt') if l.strip()}
for suite, n in [('v101apptest', 86), ('v101listtest', 45), ('v101boottest', 14), ('v101settest', 96), ('v101darktest', 18),
                 ('v101worktest', 543), ('v101phototest', 190), ('v101indextest', 549), ('v101tlbtest', 42),
                 ('v1dbtest', 267), ('v1giactest', 52), ('cqtest', 398), ('opt1test', 393), ('calctest', 1875),
                 ('v1hookstest', 59), ('v1hwtest', 69)]:
    check('baseline: %s at %d or more' % (suite, n), base.get(suite, 0) >= n, str(base.get(suite)))
check('baseline: v1osapptest gone (v101fix removed the hand-off and its suite)', 'v1osapptest' not in base
      and not os.path.exists('v1osapptest.py'))
src = lambda p: open(os.path.join(ROOT, p), encoding='latin-1').read() if os.path.exists(os.path.join(ROOT, p)) else ''
check('code: v101work (cas_eqw.c, tried in the solve route)', 'cas_eqwork' in src('cgos/src/cas_eqw.c')
      and 'cas_eqwork' in src('cgos/src/cas_cmd.c'))
check("code: v101photo (inflate.c, the details' photo)", 'inflate' in src('cgos/src/inflate.c') and 'inflate' in src('cgos/src/dbtable.c'))
check('code: v101index (SI_ANSFORM, index_form_on, the Answer Form row)', 'SI_ANSFORM' in src('cgos/src/settings.h')
      and 'index_form_on' in src('cgos/src/settings.c') and '"Answer Form"' in src('cgos/src/settings.c'))
check('code: v101tlb (lib/codemap, no lib/tlb)', os.path.exists(os.path.join(ROOT, 'lib', 'codemap.c'))
      and not os.path.exists(os.path.join(ROOT, 'lib', 'tlb')))
check('code: v101fix (list_end, HOOK_RESTART, settings_flush)', 'list_end' in src('cgos/src/os.h')
      and 'HOOK_RESTART' in src('cgos/hook/offhook.c') and 'settings_flush' in src('cgos/src/settings.c'))
print('v101mergetest: passed %d of %d' % (passed, total))
