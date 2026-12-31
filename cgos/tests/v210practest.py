#!/usr/bin/env python3
"""v210practest: Practise (src/practise.h; docs/PRACTISE.md, docs/reports/REPORT-v210practise.md).
    tests/v210practest.py [-v] [--only science,maths,judge,screens,due]
science   every way of every science form from 40 seeds: the answer is what a formula from the textbook gives (v210pract_sci.py) for the numbers
          the question shows, and nothing else; a new seed gives other numbers; no value a person would laugh at
maths     every way of every maths type from 24 seeds: the answer, and the way it is shown, is what SymPy or a formula gives for the question's words
          (v210pract_maths.py); it is judged right as shown, and wrong with 1 added, the other sign or one part missing
judge     what is right, nearly and not yet, from answers written out by hand and from every figure of 400 random ones
screens   from HOME with keys: found by its words, a wrong answer, a nearly, the Working, the right one, the next; TOOLS of a form; not there
          with the + off, without its part, in Calculate
due       what was wrong comes back after 1, 3 and 7 days, with other numbers; wrong again from the start; the clock set back; what is kept in the file
Prints 'passed N of M'."""
import math, os, random, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser('~/dev/cg100/venv/lib/python3.12/site-packages'))
try: import sympy
except ImportError:
    py = os.path.expanduser('~/dev/cg100/venv/bin/python3')
    if os.path.exists(py) and sys.executable != py: os.execv(py, [py] + sys.argv)
    raise
import scratch
import v210pract_read as rd, v210pract_sci as sci, v210pract_maths as mt
A = sys.argv[1:]
V = '-v' in A
ONLY = A[A.index('--only') + 1].split(',') if '--only' in A else None
SIM = os.path.abspath(os.environ.get('COST_SIM', os.path.join(HERE, '../sim/build/sim')))
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print(('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else why))[:700])
def on(part): return not ONLY or part in ONLY
def env(**e):
    v = {k: x for k, x in os.environ.items() if not k.startswith('SIM_')}
    v.update({k: str(x) for k, x in e.items()})
    return v
def dump(seeds, text=b'', **e): return subprocess.run([SIM], input=text, capture_output=True, env=env(SIM_APP='practise', SIM_SEEDS=seeds, **e), timeout=300).stdout
def close(x, v, rel): return isinstance(x, (int, float)) and abs(x - v) <= rel * abs(v)

# ---------------------------------------------------------------- the science questions
SEEDS = 40
# (unit, least, most) of what is shown: no car of 3 g, no wire of 3 km. By the words in a row's name
SENSE = [(r'^Mass$', 'kg', .1, 1500), (r'^Mass of (reactant|gas)', 'g', .1, 60), (r'^Speed', 'm s⁻¹', .1, 1e8), (r'^Temperature', '°C', 5, 100), (r'^Body mass', 'kg', 40, 100),
         (r'^Heart rate', 'min⁻¹', 50, 200), (r'^Wavelength', 'nm', 100, 1000), (r'^Refractive index', '', 1, 2.5), (r'angle', '°', 1, 90), (r'^(Percentage|%)', '%', .5, 100)]
if on('science'):
    qs = [q for q in rd.read(dump(SEEDS)) if q.subject[0] in 'CBPG' and q.subject != 'Computer Science']
    ways = {}
    for q in qs: ways.setdefault((q.subject, q.name, q.way), []).append(q)
    check('every form in the table of formulas has its questions, and the other way round', {(s[0], n) for s, n, w in ways} == set(sci.TABLE), {(s[0], n) for s, n, w in ways} ^ set(sci.TABLE))
    check('as many ways as formulas', len(ways) == sum(map(len, sci.TABLE.values())), (len(ways), sum(map(len, sci.TABLE.values()))))
    for (s, n, w), l in ways.items():
        bad, odd = [], []
        for q in l:
            if q.fail: bad.append(('no question', q.seed, q.why)); continue
            nums = [(rd.number(v), u) for _, _, v, u in q.rows if rd.number(v) is not None]
            words = [v for _, _, v, u in q.rows if rd.number(v) is None]
            try: want = sci.right(s[0], n, w, nums, words, q.unit)
            except Exception as e: want = repr(e)
            loose = 'L' in q.kind
            if not close(want, q.value, .0045 if loose else 1e-6): bad.append((q.rows, q.find, q.unit, q.value, want))
            if bool(sci.HIDDEN.search(sci.TABLE[s[0], n][w]) or 'ecapture' in n) != loose: bad.append(('the * of a hidden constant', loose))
            for name, _, v, u in q.rows:
                for rule, unit, lo, hi in SENSE:
                    if re.search(rule, name) and unit == u and rd.number(v) is not None and rd.number(v) and not lo <= abs(rd.number(v)) <= hi: odd.append((name, v, u))
        check('%s %s, way %d: the answers' % (s, n, w), not bad, bad[:2])
        check('%s %s, way %d: sensible' % (s, n, w), not odd, odd[:3])
        check('%s %s, way %d: more than one question in it' % (s, n, w), len({str(q.rows) for q in l if not q.fail}) > 1)

# ---------------------------------------------------------------- the maths questions
def judged(cases):
    """(the answer's letter, the answer, what is typed): the verdict and its words"""
    out = dump(0, ''.join('%s\t%s\t%s\n' % c for c in cases).encode('latin-1')).decode('latin-1')
    return [tuple(l.split('\t')) for l in out.split('\n') if l.count('\t') == 1][:len(cases)]
def wrong(a):
    q, t = a
    try: return mt.wrong(q, t)
    except Exception as e: return repr(e)
if on('maths'):
    qs = rd.maths(dump(24))
    ways = {}
    for q in qs: ways.setdefault((q.type, q.way), {})[q.seed if q.fail else q.ask] = q
    check('66 ways or more of 35 types or more', len(ways) >= 66 and len({t for t, w in ways}) >= 35, len(ways))
    good = [q for l in ways.values() for q in l.values() if not q.fail]
    with ProcessPoolExecutor(int(os.environ.get('CG_QUICK_JOBS', 6))) as ex:
        res = dict(zip(map(id, good), ex.map(wrong, [(q, q.want) for q in good], chunksize=20)))
        s = [q for q in good if q.how != 'n']
        shown = dict(zip(map(id, s), ex.map(wrong, [(q, q.answer) for q in s], chunksize=20)))
    typed = dict(zip(map(id, good), judged([(q.how, q.want, re.sub('(?<![a-z])[tnc](?![a-z])', lambda m: m[0].upper(), q.answer)) for q in good])))
    off = [(q, x) for q in good for x in (['%s,%s' % (p[0] + '+1', ','.join(p[1:])) if p[1:] else p[0] + '+1' for p in [mt.split(q.want)]] if q.how in 'neoz' else [q.want + '+x', '~(' + q.want + ')'])]
    miss = {}
    for (q, x), r in zip(off, judged([(q.how, q.want, x) for q, x in off])):
        if r[0] == 'right': miss.setdefault((q.type, q.way), (q.want, x))
    used = set()
    for (ty, w), l in ways.items():
        qs = list(l.values())
        n = '%d %s, way %d' % (ty, next((q.name for q in qs if not q.fail), '?'), w)
        bad = [(q.why if q.fail else (q.ask, q.want, res[id(q)])) for q in qs if q.fail or res[id(q)]]
        check(n + ': the answers', not bad, bad[:2])
        bad = [(q.ask, q.answer, shown.get(id(q)), typed[id(q)]) for q in qs if not q.fail and (shown.get(id(q)) or typed[id(q)] != ('right', ''))]
        check(n + ': as they are shown, and typed so', not bad, bad[:2])
        check(n + ': another answer is not right', (ty, w) not in miss, miss.get((ty, w)))
        check(n + ': three questions or more, on the screen\'s rows', len(qs) >= 3 and all(q.end <= 156 for q in qs if not q.fail), (len(qs), max((q.end for q in qs if not q.fail), default=0)))
        used |= {mt.which(q)[0] for q in qs if not q.fail and mt.which(q)}
    check('every pattern of v210pract_maths.py is some question', len(used) == len(mt.WAYS), set(range(len(mt.WAYS))) - used)

# ---------------------------------------------------------------- the judge
EXACT, UNIT, TEMP, LOOSE = 1, 2, 4, 8
CASES = [  # typed, the answer, figures, kind, verdict, words
    (3000, 3000, 2, UNIT, 'right', ''), (2999.9999999999, 3000, 2, UNIT, 'right', ''), (6000, 3000, 2, UNIT, 'not yet', ''),
    (10.5, 10.4871, 3, UNIT, 'right', ''), (10, 10.4871, 3, UNIT, 'right', ''), (10.48, 10.4871, 3, UNIT, 'nearly', 'Close'), (10.49, 10.4871, 3, UNIT, 'right', ''),
    (0.82, 0.825, 2, UNIT, 'right', ''), (0.83, 0.825, 2, UNIT, 'right', ''), (0.8, 0.825, 2, UNIT, 'nearly', '1 s.f.'), (0.9, 0.825, 2, UNIT, 'not yet', ''),
    (4e-19, 4.0924e-19, 3, UNIT, 'nearly', '1 s.f.'), (4.09e-19, 4.0924e-19, 3, UNIT, 'right', ''),
    (3.2, 3200, 2, UNIT, 'nearly', '1000 times too small'), (3.2e6, 3200, 2, UNIT, 'nearly', '1000 times too large'), (32, 3200, 2, 0, 'not yet', ''),
    (2.5, 150, 2, UNIT, 'nearly', '60 times too small'), (540000, 150, 2, UNIT, 'nearly', '3600 times too large'), (54, 15, 2, UNIT, 'nearly', '3.6 times too large'),
    (20, 293, 3, UNIT | TEMP, 'nearly', '273 away'), (293, 20, 2, UNIT | TEMP, 'nearly', '273 away'), (20, 293, 3, UNIT, 'not yet', ''),
    (-15, 15, 2, 0, 'not yet', 'sign'), (15, -15, 2, 0, 'not yet', 'sign'), (0, 15, 2, 0, 'not yet', ''), (0, -4.5, 2, UNIT, 'not yet', ''),
    (256, 256, 2, EXACT, 'right', ''), (260, 256, 2, EXACT, 'nearly', 'rounded'), (255, 256, 2, EXACT, 'not yet', ''), (12.03, 12, 2, EXACT, 'nearly', 'whole number'), (13, 12, 2, EXACT, 'not yet', ''),
    (158.4, 158.83, 3, UNIT | LOOSE, 'right', ''), (158.4, 158.83, 3, UNIT, 'nearly', 'Close'), (412, 413, 3, LOOSE, 'right', ''), (420, 413, 3, LOOSE, 'nearly', 'Close'), (440, 413, 3, LOOSE, 'not yet', ''),
    (1e300, 5, 2, UNIT, 'not yet', ''), (float('inf'), 5, 2, UNIT, 'not yet', ''), (float('nan'), 5, 2, UNIT, 'not yet', '')]
def judge(cases):
    out = dump(0, ('\n'.join('%.17g %.17g %d %d' % tuple(c[:4]) for c in cases) + '\n').encode()).decode('latin-1')
    return [tuple(l.split('\t')) for l in out.split('\n') if l.count('\t') == 1][:len(cases)]
# the answer's letter (practise_maths.inc), the answer, what is typed, the verdict, its words
TYPED = [
    ('n', '14.4775,165.522', '14.5,166', 'right', ''),
    ('n', '14.4775,165.522', '166,14.5', 'right', ''),
    ('n', '14.4775,165.522', '14.5', 'nearly', 'Right so far: there are 2 answers'),
    ('n', '14.4775,165.522', '14,166', 'nearly', 'Right to 2 s.f.: give 3'),
    ('n', '14.4775,165.522', 'x=14.5,x=166', 'right', ''),
    ('n', '14.4775,165.522', '14.5,166,200', 'not yet', 'One of them is right'),
    ('e', '-1,4', '4,-1', 'right', ''),
    ('e', '6.333333333', '((19)/(3))', 'right', ''),
    ('e', '6.333333333', '6.33', 'nearly', 'That is rounded: give it exactly'),
    ('o', '2,-1', '(2,-1)', 'right', ''),
    ('o', '2,-1', '-1,2', 'nearly', 'Right numbers, wrong order'),
    ('f', '9x-3', 'y=9x-3', 'right', ''),
    ('f', '9x-3', '3(3x-1)', 'right', ''),
    ('f', '9x-3', '9x+3', 'not yet', ''),
    ('z', '22+4i', '4i+22', 'right', ''),
    ('z', '((3+11i)/(5))', '((3)/(5))+((11)/(5))i', 'right', ''),
    ('z', '22+4i', '22-4i', 'not yet', ''),
    ('p', '1+24x+240x^(2)', '1+24x+240x^(2)', 'right', ''),
    ('p', '1+24x+240x^(2)', '1+24x+240x^(2)+1280x^(3)', 'nearly', 'Right, with more terms than asked'),
    ('p', '1+24x+240x^(2)', '1+24x(1+10x)', 'nearly', 'Equal: now multiply it out'),
    ('p', '1+24x+240x^(2)', '1+24x', 'not yet', ''),
    ('k', '(x-3)(x+3)(x-7)', '(x+3)(x-3)(x-7)', 'right', ''),
    ('k', '(x-3)(x+3)(x-7)', '(x^(2)-9)(x-7)', 'nearly', 'Equal: it factorises further'),
    ('k', '(x-3)(x+3)(x-7)', 'x^(3)-7x^(2)-9x+63', 'nearly', 'Equal: now factorise it'),
    ('s', '((5)/(x-3))+((4)/(x+2))', '((4)/(x+2))+((5)/(x-3))', 'right', ''),
    ('s', '((5)/(x-3))+((4)/(x+2))', '((9x-2)/((x-3)(x+2)))', 'nearly', 'Equal: now split it into fractions'),
    ('+', '((xe^(3x))/(3))-((e^(3x))/(9))', '((xe^(3x))/(3))-((e^(3x))/(9))+C', 'right', ''),
    ('+', '((xe^(3x))/(3))-((e^(3x))/(9))', '((xe^(3x))/(3))-((e^(3x))/(9))', 'nearly', 'Right, but add + c'),
    ('+', '((xe^(3x))/(3))-((e^(3x))/(9))', '((e^(3x)(3x-1))/(9))+C', 'right', ''),
    ('+', '((xe^(3x))/(3))-((e^(3x))/(9))', '((xe^(3x))/(3))+C', 'not yet', ''),
    ('f', '6N-2', '6N-2', 'right', ''),
    ('f', '6N-2', '6x-2', 'not yet', ''),
    ('f', '6N-2', '6N-', 'error', ''),
    ('e', '16', 'K', 'error', ''),
    ('e', 'sqrt(74)', 'sqrt(74)', 'right', ''),
    ('e', '((51)/(2))pi', '25.5pi', 'right', ''),
    ('e', '((51)/(2))pi', '80.1', 'nearly', 'That is rounded: give it exactly'),
    ('e', '10,-10', '10', 'nearly', 'Right so far: there are 2 answers'),
    ('n', '11.9159', '11.9', 'right', ''),
    ('n', '11.9159', '12', 'nearly', 'Right to 2 s.f.: give 3'),
    ('n', '11.9159', '11.92', 'right', ''),
    ('n', '11.9159', '11.8', 'nearly', 'Close, but not close enough'),
    ('e', '12', '12.0000001', 'nearly', 'That is rounded: give all of it'),
    ('e', '-12', '12', 'not yet', 'The right size: look at its sign'),
    ('e', '0.5', '((2)/(4))', 'right', ''),
    ('e', '5,5', '5', 'nearly', 'Right so far: there are 2 answers'),
    ('e', '-1,4', '-1,-1', 'not yet', 'One of them is right'),
    ('n', '0.4', '0.4', 'right', ''),
    ('n', '0.7', '0.70', 'right', ''),
    ('n', '36', '36', 'right', ''),
    ('f', '9x-3', 'Y', 'not yet', ''),
    ('f', '9x-3', '9N-3', 'not yet', ''),
    ('f', '((2T+4)/(3T^(2)))', '((2)/(3T))+((4)/(3T^(2)))', 'right', ''),
    ('k', '(x-3)(x+3)(x-7)', '(3-x)(x+3)(7-x)', 'right', ''),
    ('k', '(x-3)(x+3)(x-7)', 'x^(2)(x-7)-9(x-7)', 'nearly', 'Equal: now factorise it'),
    ('s', '((5)/(x-3))+((4)/(x+2))', '5(x-3)^(-1)+4(x+2)^(-1)', 'right', ''),
    ('p', '1+24x+240x^(2)', '240x^(2)+24x+1', 'right', ''),
    ('p', '1+24x+240x^(2)', '(1+4x)^(6)', 'not yet', ''),
    ('p', '6x-18x^(2)', '6x-18x^(2)+72x^(3)', 'nearly', 'Right, with more terms than asked'),
    ('+', '((sin(4x))/(16))-((xcos(4x))/(4))', '((sin(4x))/(16))-((xcos(4x))/(4))+C', 'right', ''),
    ('+', '((sin(4x))/(16))-((xcos(4x))/(4))', '((sin(4x))/(16))-((xcos(4x))/(4))+5', 'nearly', 'Right, but add + c'),
    ('z', '7-i', '7-i', 'right', ''),
    ('z', '7-i', '7', 'not yet', ''),
    ('e', 'sqrt(74)', '74^(((1)/(2)))', 'right', ''),
    ('e', 'sqrt(74)', '8.602325267', 'nearly', 'That is rounded: give it exactly'),
    ('e', '0.2746530722', '((ln(3))/(4))', 'right', ''),
    ('e', '0.2746530722', '0.2746530722', 'nearly', 'That is rounded: give it exactly'),
    ('e', '2.5', '2.5', 'right', ''),
    ('f', '9x-3', '9x-3+0x', 'right', ''),
    ('e', '6.333333333', '6.333333333', 'nearly', 'That is rounded: give it exactly'),
]
if on('judge'):
    for c, r in zip(TYPED, judged([c[:3] for c in TYPED])): check('%s: %s for %s' % c[:3], r == c[3:], r)
    for c, r in zip(CASES, judge(CASES)): check('%g for %g, %d' % (c[0], c[1], c[3]), r[0] == c[4] and (c[5] in r[1] if c[5] else r[1] == ''), r)
    check('all of them judged', len(judge(CASES)) == len(CASES))
    R = random.Random(1)
    vs = [R.uniform(1, 10) * 10 ** R.randint(-20, 20) * R.choice((1, 1, -1)) for _ in range(400)]
    at = lambda v, k: float('%.*e' % (k - 1, v))
    for k in range(2, 9):
        l = judge([(at(v, k), v, 3, UNIT) for v in vs])
        check('rounded to %d figures: right' % k, len(l) == 400 and all(x[0] == 'right' for x in l))
    l = judge([(at(v, 1), v, 3, UNIT) for v in vs])
    check('to 1 figure: right only where that is all of it', all((x[0] == 'right') == (at(v, 1) == at(v, 2)) for v, x in zip(vs, l)))
    for f, words in ((1.03, 'not yet'), (.97, 'not yet'), (2, 'not yet'), (.5, 'not yet'), (math.pi, 'not yet'), (4, 'not yet')):
        l = judge([(v * f, v, 3, UNIT) for v in vs])
        check('%g times it: never right' % f, all(x[0] != 'right' or at(v, 2) == v * f for v, x in zip(vs, l)))
    l = judge([(v * 1.01, v, 3, UNIT) for v in vs])
    check('1 % away: nearly', sum(x[0] == 'nearly' for x in l) > 380 and not any(x[0] == 'not yet' for x in l))

# ---------------------------------------------------------------- the screens
LET = dict(zip('abcdefghijklmnopqrstuvwxyz ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
word = lambda w: 'CATALOG ' + ' '.join(LET[c] for c in w)
def run(keys, seed=3, **e):
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=300, env=env(**{**dict(SIM_APP='os', SIM_TEXTLOG=1, SIM_PRSEED=seed, SIM_SUBJ='maths,physics,chemistry'), **e}))
    log = p.stderr[p.stderr.rfind(b'\nKEY '):]
    raw = lambda t: re.sub(rb'\\x([0-9a-f]{2})', lambda g: bytes([int(g[1], 16)]), t)
    return [rd.text(raw(t)) for t in re.findall(rb'^TEXT -?\d+ -?\d+ (.*)$', log, re.M)]
def type_(x): return ' '.join({'.': 'DOT', '-': 'MINUS'}.get(c, c) for c in x)
if on('screens'):
    pool = ThreadPoolExecutor(int(os.environ.get('CG_QUICK_JOBS', 6)))
    ALL = ['practise', 'practice', 'pract', 'prac', 'quiz', 'test me', 'revise', 'revision', 'exercises', 'homework', 'practise forces']
    for w, t in zip(ALL, pool.map(lambda w: run(word(w)), ALL)): check('HOME, search %s' % w.upper(), 'Practise' in t, t)
    NOT = ['pra', 'test', 'quick', 'mass', 'force', 'revers', 'home', 'question', 'questions']
    for w, t in zip(NOT, pool.map(lambda w: run(word(w)), NOT)): check('search %s: nothing of it' % w.upper(), 'Practise' not in t, t)
    for n, e in (('with the + off', dict(SIM_VANILLA=1)), ('without its part', dict(SIM_NOPART='pract'))): check('%s: not found' % n, 'Practise' not in run(word('practise'), **e))
    check('Calculate\'s Catalog: not there', 'Practise' not in run('HOME 1 ' + word('practise')))
    P = word('practise') + ' EXE '
    t = run(P)
    check('its page: the subjects taken that have questions', [x for x in t if x in ('Physics', 'Chemistry', 'Biology', 'GCSE Maths', 'A-level Maths')] == ['A-level Maths', 'Physics', 'Chemistry'], t)
    CH = P + 'DOWN DOWN EXE DOWN EXE '                        # (Chemistry, Moles: the same question every time, from its seed)
    t = run(CH)
    q = next(q for q in rd.read(dump(12)) if (q.name, q.way, q.seed) == ('Moles', 0, 3))
    m, f = float(q.rows[0][2]), q.rows[1][2]
    check('a question is on the screen: what is given, what to find', 'Moles' in t and 'Find' in t and f in t and 'mol' in t and 'Mass' in t, t)
    n = m / sci.mr(f)
    right, near, wrong = '%.3g' % n, '%.1g' % (n * 1000), '%.3g' % (n * 2)
    check('BACK goes to the list', 'Titration' in run(CH + 'BACK'))
    t = run(CH + type_(wrong) + ' EXE')
    check('a wrong answer: Not Yet, the answer is not told', 'Not Yet' in t and {'Try Again', 'Working', 'Next Question'} <= set(t) and right not in ' '.join(t), t)
    t = run(CH + type_('%.3g' % (n * 1000)) + ' EXE')
    check('1000 times too large: Nearly, and says so', 'Nearly' in t and any('1000 times too large' in x for x in t), t)
    t = run(CH + type_(wrong) + ' EXE EXE AC ' + type_(right) + ' EXE')
    check('Try Again, then right', 'Correct' in t and 'Next Question' in t and 'Try Again' not in t, t)
    t = run(CH + type_(wrong) + ' EXE DOWN EXE')
    check('the Working: its lines, and the answer last', 'Working' in t and any('Mr' in x or 'M' in x for x in t), t)
    t2 = run(CH + type_(right) + ' EXE EXE')
    check('Next Question: another one', 'Find' in t2 and t2 != run(CH), t2)
    t = run(CH + type_(right) + ' 0 EXE')
    check('an answer with one figure more is another number', 'Correct' in t if '.' in right else True, t)
    t = run(CH + ' TOOLS EXE')
    check('TOOLS, Working before an answer', 'Working' in t, t)
    t = run(CH + ' EXE')
    check('EXE on nothing: the question stays', 'Find' in t and 'Not Yet' not in t, t)
    t = run(CH + type_(wrong) + ' EXE HOME')
    check('HOME goes HOME', 'Not Yet' not in t and 'Find' not in t, t)
    F = word('titration') + ' EXE TOOLS '
    t = run(F)
    check('TOOLS of a form: Practise', 'Practise' in t, t)
    check('... without the part it is not there', 'Practise' not in run(F, SIM_NOPART='pract'))
    for i in range(1, 5):
        t = run(F + 'DOWN ' * i + 'EXE')
        if 'Find' in t: break
    check('... opens a question of that form', 'Titration' in t and 'Find' in t, t)
    # maths: the first type's first way, as the dump has it
    q = next(q for q in rd.maths(dump(4)) if (q.type, q.way, q.seed) == (0, 0, 3))
    MA = P + 'EXE DOWN EXE '
    t = run(MA)
    check('maths: the question, its words and its maths', q.name in t and 'Find' in t and 'value' in t and 'Your answer' in t, t)
    v = int(q.want)
    t = run(MA + type_(str(v)) + ' EXE')
    check('... the answer: Correct', 'Correct' in t and 'Next Question' in t, t)
    t = run(MA + type_(str(v)) + ' DOT 0 0 3 EXE')
    check('... rounded: Nearly', 'Nearly' in t and any('rounded' in x or 'whole number' in x for x in t), t)
    t = run(MA + type_(str(v + 1)) + ' EXE DOWN EXE')
    check('... its Working', 'Working' in t and len(t) > 6, t)
    t = run(MA + 'ALPHA XTT EXE')
    check('... a letter for a number: what is wrong is said, no verdict', 'Not Yet' not in t and 'Correct' not in t, t)
    SV = word('suvat') + ' EXE '
    t = run(SV + '5 EXE TOOLS')
    check('Solve a Question, TOOLS of a type: Practise', 'Practise' in t, t)
    check('... not with the + off', 'Practise' not in run(SV + '5 EXE TOOLS', SIM_VANILLA=1))
    check('... without the part it is not there', 'Practise' not in run(SV + 'TOOLS', SIM_NOPART='pract'))
    t = run(SV + '5 EXE TOOLS DOWN DOWN DOWN EXE')       # (What Is This?, Input Descriptions, Show Me, Practise)
    check('... opens a question of the type', 'car' in t and 'v =' in t, t)
    t2 = run(SV + '5 EXE')
    t = run(SV + '5 EXE TOOLS DOWN DOWN DOWN EXE 5 EXE DOWN EXE BACK BACK BACK')
    check('... and what was typed in the form is still there after it', t == t2, (t, t2))
    t = run(word('spearman') + ' EXE TOOLS')
    check('a type without questions: no Practise', 'Practise' not in t and 'Input Descriptions' in t, t)
    t = run(word('practise') + ' EXE', SIM_SUBJ='further,maths,gcse')
    check('its page: Further Maths too', [x for x in t if 'Maths' in x] == ['A-level Maths', 'Further Maths', 'GCSE Maths'], t)

# ---------------------------------------------------------------- due today
if on('due'):
    DAY0 = 9839 * 86400 + 20 * 3600         # (an evening: days are dates)
    st = tempfile.mkdtemp(prefix='v210pract_', dir=scratch.DIR)
    qs = {q.seed: q for q in rd.maths(dump(12)) if (q.type, q.way) == (0, 0)}
    PG = word('practise') + ' EXE '
    def day(d, keys='', seed=3, **e): return run(PG + keys, seed=seed, SIM_STORE=st, SIM_RTC=DAY0 + d * 86400, **e)
    row = lambda t: next((x for x in t if x.startswith('Due Today')), None)
    right = lambda s: type_(str(int(qs[s].want))) + ' EXE '
    wrong_ = lambda s: type_(str(int(qs[s].want) + 1)) + ' EXE '
    first = 'EXE DOWN EXE '
    t = day(0, first + right(3) + 'EXE BACK BACK BACK')
    check('all right: nothing is due, nothing is kept', row(day(5)) is None and not os.path.exists(st + '/CG100P.VAR'))
    t = day(0, first + wrong_(3))
    check('wrong: it says when it comes back', 'It comes back tomorrow' in t, t)
    t = day(0, first + wrong_(3) + 'EXE AC ' + right(3) + 'BACK BACK BACK')
    check('the same evening: not due', row(day(0)) is None)
    check('four hours and a midnight later: due', row(run(PG, SIM_STORE=st, SIM_RTC=DAY0 + 4 * 3600 + 1)) == 'Due Today (1)')
    check('the next day: due, the first row', day(1)[:3][-1] == 'Due Today (1)' or day(1).index('Due Today (1)') < day(1).index('A-level Maths'), day(1))
    check('a week on, not opened: still due', row(day(8)) == 'Due Today (1)')
    check('the clock set back a month: due, not lost', row(day(-30)) == 'Due Today (1)')
    check('its subject not taken: not offered', row(day(1, SIM_SUBJ='physics')) is None)
    t = day(1, 'EXE', seed=5)
    check('it opens a question of the same kind, other numbers', qs[5].name in t and qs[5].ask != qs[3].ask, t)
    t = day(1, 'EXE ' + right(5), seed=5)
    day(1, 'EXE ' + right(5) + 'PAUSE=5000', seed=5)
    check('right: three days', 'It comes back in 3 days' in t, t)
    check('... and then only', row(day(3)) is None and row(day(4)) == 'Due Today (1)')
    keep = open(st + '/CG100P.VAR', 'rb').read()
    def put(b):
        for f in os.listdir(st):
            if f.startswith('CG100P.VA'): open(os.path.join(st, f), 'wb').write(b)
    t = day(4, 'EXE ' + wrong_(5) + 'BACK BACK BACK', seed=5)
    check('wrong again: from the start, tomorrow', row(day(4)) is None and row(day(5)) == 'Due Today (1)')
    put(keep)
    t = day(4, 'EXE ' + right(6) + 'EXE', seed=6)
    day(4, 'EXE ' + right(6) + 'EXE EXE BACK', seed=6)
    check('all of today done: it says so', any('all for today' in x for x in t), t)
    check('right twice: seven days', row(day(10)) is None and row(day(11)) == 'Due Today (1)')
    t = day(11, 'EXE ' + right(7), seed=7)
    day(11, 'EXE ' + right(7) + 'PAUSE=5000', seed=7)
    check('right three times: learnt, gone', any(x.startswith('Learnt') for x in t) and row(day(60)) is None, t)
    t = day(20, first + 'TOOLS EXE BACK ' + right(3) + 'BACK BACK BACK')
    check('the Working before the answer counts as not known', row(day(21)) == 'Due Today (1)')
    t = day(21, 'EXE TOOLS DOWN EXE PAUSE=5000', seed=5)
    check('Next Question without an answer: it stays due', row(day(21)) == 'Due Today (1)', t)
    t = day(21, 'DOWN ' + first + wrong_(8) + 'BACK BACK BACK', seed=8)
    check('the same kind wrong elsewhere: one entry, not two', row(day(22)) == 'Due Today (1)')
    shutil.rmtree(st)

print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
