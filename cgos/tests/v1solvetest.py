#!/usr/bin/env python3
"""V1SOLVE: Solve a Question, from HOME as a student who knows nothing types it (SIM_APP=os, + on).
    tests/v1solvetest.py [-v]                     COST_SIM=path: another build
1. the way in: HOME's search finds "Solve a Question" by the question's words (QUESTION, EXAM), not by SOLVE
   alone (solve() stays first); Calculate > TOOLS lists it before CG100+ Help (+ on), and + off keeps Casio's
   four TOOLS items; its list ("Question: type its words") has every type, and the question's own words find
   each type first;
2. real AQA questions, each worked as its mark scheme does: the answers in the headline and the method lines
   in the Working (TOOLS > Show Working), the numbers as the mark scheme prints them;
3. the keys: BACK from a setup goes back to the types, BACK there to HOME, HOME from a setup HOME; a new type
   starts empty; a field left empty says which, with the cursor on it.
Prints 'passed N of M'."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from questpick import quest_topics
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv

LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def word(w): return [LET[c] if c != ' ' else 'DOT' for c in w.upper()]
def tok(s):
    """a typed expression as keys: frac{a}{b}, sqrt{a}, e^{a}, ^{a} (templates), sin( cos( tan( ln(, pi, θ, digits"""
    out = []; i = 0
    def grp(i):
        d = 1; j = i + 1
        while d:
            d += {'{': 1, '}': -1}.get(s[j], 0); j += 1
        return s[i + 1:j - 1], j
    while i < len(s):
        c = s[i]
        for name, keys in (('frac', None), ('sqrt', ['SQRT']), ('e^', ['EXP'])):
            if s.startswith(name, i):
                if name == 'frac':
                    a, i = grp(i + 4); b, i = grp(i); out += ['FRAC'] + tok(a) + ['DOWN'] + tok(b) + ['RIGHT']
                else:
                    a, i = grp(i + len(name)); out += keys + tok(a) + ['RIGHT']
                break
        else:
            for name, keys in (('ln(', ['SHIFT', 'EXP']), ('sin(', ['SIN']), ('cos(', ['COS']), ('tan(', ['TAN']), ('pi', ['SHIFT', '7'])):
                if s.startswith(name, i): out += keys; i += len(name); break
            else:
                if c == '^': a, i = grp(i + 1); out += ['POW'] + tok(a) + ['RIGHT']; continue
                m = {'+': ['PLUS'], '-': ['MINUS'], '*': ['MUL'], '(': ['LPAR'], ')': ['RPAR'], '=': ['SHIFT', 'LPAR'], '.': ['DOT'],
                     'x': ['XTT'], '²': ['SQUARE'], 'θ': ['SHIFT', '2']}.get(c)
                out += m if m else [c]
                i += 1
    return out
def keys(*parts):
    ks = []
    for p in parts:
        if isinstance(p, list): ks += p
        elif p.startswith('{'): ks += tok(p[1:-1])
        elif p.startswith('W:'): ks += word(p[2:])
        else:
            for t in p.split(): ks += tok(t) if re.fullmatch(r'[0-9.]+', t) else [t]
    return ks

REP = {b'\xe5\xc2': '²', b'\xe5\xc3': '³', b'\x87': '-', b'\xb9': '÷', b'\xa9': '×', b'\xe6\x47': 'θ', b'\xe6\x4f': 'π', b'\x86': '√',
       b'\x9c': '°', b'\xe6\x4b': 'μ', b'\xe6\x51': 'σ', b'\x10': '≤', b'\x12': '≥', b'\x11': '≠', b'\xe6\xc4': '∩', b'\xe6\xc3': '∪',
       b'\xe5\xd1': '₁', b'\xe5\xd2': '₂', b'\xc2': 'x̄', b'\x90': 'x'}
def decode(t):
    b = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), t).encode('latin-1')
    out, i = [], 0
    while i < len(b):                       # Casio's codes, two-byte ones first
        if b[i:i + 2] in REP: out.append(REP[b[i:i + 2]]); i += 2
        elif b[i:i + 1] in REP: out.append(REP[b[i:i + 1]]); i += 1
        else: out.append(chr(b[i])); i += 1
    return ''.join(out)

def run(ks, vanilla=False):
    e = dict(os.environ)
    for k in ('SIM_VANILLA', 'SIM_APP', 'SIM_STORE', 'SIM_RAD', 'SIM_LOWER'): e.pop(k, None)
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1')
    if vanilla: e['SIM_VANILLA'] = '1'
    p = subprocess.run([SIM] + ks, capture_output=True, timeout=120, env=e)
    log = p.stderr.decode('latin-1')
    last = log[log.rfind('KEY '):] if 'KEY ' in log else log
    shown = []
    for l in last.split('\n'):
        m = re.match(r'(TEXT|MATH) (-?\d+) (-?\d+) (.*)$', l)
        if m: shown.append((m.group(1), int(m.group(2)), int(m.group(3)), decode(m.group(4))))
    work = [decode(l[5:]) for l in log.split('\n') if l.startswith('WORK ')]
    return {'rc': p.returncode, 'shown': shown, 'texts': [t for k, x, y, t in shown], 'work': work}

passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

HOME_Q = ['HOME', 'OK', 'SHIFT', 'CATALOG'] + word('question')      # Calculate's search (HOME has none)
PICK = ['HOME', 'ALPHA', '7']                     # Question's Type list
FIND = PICK + ['ALPHA']                      # ... ALPHA and a letter there search by the question's words
def solve(type_words, *givens):
    return FIND + word(type_words) + ['EXE'] + keys(*givens)
rows = lambda r: [t for k, x, y, t in sorted(r['shown'], key=lambda s: s[2]) if k == 'TEXT' and x in (44, 73) and y >= 72]
head = lambda r: [t for k, x, y, t in sorted(r['shown'], key=lambda s: (s[2], s[1])) if y < 120 or k == 'MATH']

jobs = {}
def job(name, ks, vanilla=False): jobs[name] = (ks, vanilla)

# 1. the way in
job('home question', HOME_Q)
job('home exam', ['HOME', 'OK', 'SHIFT', 'CATALOG'] + word('exam'))
job('home solve', ['HOME', 'OK', 'SHIFT', 'CATALOG'] + word('solve'))
job('picker', PICK)
job('picker end', PICK + ['UP'])
TYPE_WORDS = [('STATIONARY', 'Stationary Points'), ('TURNING', 'Stationary Points'), ('TANGENT', 'Tangent and Normal'),
    ('NORMAL LINE', 'Tangent and Normal'), ('SHADED', 'Area Between'), ('ENCLOSED', 'Area Between'), ('TRIG', 'Trig Equation'),
    ('INTERVAL', 'Trig Equation'), ('PARTIAL', 'Partial Fractions'), ('EXPANSION', 'Binomial Expansion'),
    ('ASCENDING', 'Binomial Expansion'), ('PARTS', 'Integration by Parts'), ('SUBSTITUTION', 'Integration by Substitution'),
    ('NEWTON', 'Root: Sign Change, Iteration'), ('SIGN CHANGE', 'Root: Sign Change, Iteration'), ('VECTOR', 'Vectors: Points A, B, C'),
    ('BINOMIAL HYPOTHESIS', 'Binomial Hypothesis Test'), ('NORMAL HYPOTHESIS', 'Normal Hypothesis Test'),
    ('CONDITIONAL', 'Conditional Probability'), ('INDEPENDENT', 'Conditional Probability'), ('NORMALLY DISTRIBUTED', 'Normal Distribution'),
    ('SUVAT', 'Constant Acceleration'), ('ACCELERATION', 'Constant Acceleration'), ('INCLINED', 'Forces on a Slope, or Flat'),
    ('FRICTION', 'Forces on a Slope, or Flat'), ('MOMENTS', 'Moments'), ('PLANK', 'Moments'), ('PROJECTILE', 'Projectiles'), ('PROJECTED', 'Projectiles')]
for w, t in TYPE_WORDS: job('word ' + w, FIND + word(w))
job('tools', ['HOME', 'OK', 'TOOLS'])
job('tools down', ['HOME', 'OK', 'TOOLS'] + ['DOWN'] * 7)
job('tools pick', ['HOME', 'OK', 'TOOLS'] + ['DOWN'] * 6 + ['EXE'])
job('tools R Form', ['HOME', 'OK', 'TOOLS', 'UP', 'UP', 'EXE'])      # (V200ONB: Help isn't the last row any more)
job('tools Show That', ['HOME', 'OK', 'TOOLS', 'UP', 'EXE'])
job('tools Expansions', ['HOME', 'OK', 'TOOLS'] + ['DOWN'] * 5 + ['EXE'])
job('tools vanilla', ['HOME', 'OK', 'TOOLS'], vanilla=True)

# 2. AQA questions (key sequences: each field typed, EXE to the next; EXE on a choice opens its list)
Q = {}
Q['stat 7357/1 Jun19 Q13'] = solve('stationary', '{frac{e^{3x-5}}{x²}}', 'EXE NEXTTAB')
Q['stat cubic'] = solve('stationary', '{x^{3}-3x²-9x+5}', 'EXE NEXTTAB')
Q['tangent 7357/1 Jun22 Q5'] = solve('tangent', '{(x-2)^{4}}', 'EXE 0 EXE NEXTTAB')
Q['normal 7356/1 Jun19 Q9b'] = solve('tangent', '{frac{-12}{x²}+3}', 'EXE 2 EXE NEXTTAB')
Q['area 7356/2 Nov20 Q9c'] = solve('shaded', '{4x-x^{3}}', 'EXE EXE EXE EXE EXE EXE EXE')
Q['trig 7356/2 Jun18 Q4'] = solve('trig', '{(tan(2θ))²-3=0}', 'EXE EXE EXE EXE EXE')
Q['pfrac 7357/1 Nov20 Q9b'] = solve('partial', '{frac{2x²+x}{(x+1)(x+2)²}}', 'EXE EXE EXE EXE EXE EXE EXE EXE')
Q['pfrac then binomial 7357/2 Jun24 Q9c'] = solve('partial', '{frac{12x}{(1+3x)(2-3x)}}', 'EXE EXE DOWN DOWN EXE EXE EXE EXE EXE')
Q['binomial 7357/2 Jun24 Q9a'] = solve('expansion', '{(1+3x)^{-1}}', 'EXE 3 EXE DOWN DOWN DOWN EXE')
Q['binomial 7357/2 Jun24 Q9aii'] = solve('expansion', '{frac{1}{2-3x}}', 'EXE 3 EXE DOWN DOWN DOWN EXE')
Q['parts 7357/1 Jun23 Q8'] = solve('parts', '{xsin(4x)}', 'EXE EXE 0 EXE', '{frac{pi}{2}}', 'EXE EXE')
Q['subst 7357/3 Jun23 Q8'] = solve('substitution', '{frac{x^{9}}{(x^{5}+2)^{3}}}', 'EXE', '{x^{5}+2}', 'EXE 0 EXE 1 EXE EXE')
Q['subst 7357/2 Nov20 Q5'] = solve('substitution', '{xsqrt{4x+1}}', 'EXE', '{4x+1}', 'EXE', '{-frac{1}{4}}', 'EXE 6 EXE EXE')
Q['newton 7357/1 Jun18 Q8b'] = solve('newton', '{x-2sin(x)}', 'EXE EXE EXE EXE EXE EXE DOWN EXE SHIFT 7 EXE 2 EXE EXE EXE EXE')
Q['vectors 7357/2 Jun25 Q17'] = solve('vector', 'MINUS 3 EXE 5 EXE 1 EXE 5 EXE 4 EXE MINUS 2 EXE 1 EXE MINUS 1 EXE 0 EXE EXE')
Q['btest 7357/3 Jun22 Q19'] = solve('binomial hypothesis', '35 EXE 0.42 EXE EXE DOWN EXE 10 EXE 18 EXE EXE')
Q['ntest 7357/3 Jun22 Q17'] = solve('normal hypothesis', '34 EXE 4.5 EXE EXE DOWN EXE 2.5 EXE 30 EXE 36.2 EXE EXE EXE')
Q['cond 7356/2 Jun25 Q14'] = solve('conditional', '0.25 EXE 0.6 EXE EXE EXE EXE EXE EXE DOWN EXE EXE EXE EXE')
Q['cond 7357/3 Jun22 Q16c'] = solve('conditional', '{frac{153}{240}}', 'EXE', '{frac{45}{240}}', 'EXE', '{frac{21}{240}}', 'EXE EXE EXE EXE EXE EXE EXE EXE EXE')
Q['normal 7357/3 Jun22 Q18bii'] = solve('normally distributed', '1.78 EXE 0.23 EXE 1.7 EXE 1.9' + ' EXE' * 15)
Q['normal 7357/3 Jun18 Q16d'] = solve('normally distributed', 'EXE 0.21 EXE EXE EXE EXE EXE EXE 0.75 EXE EXE DOWN EXE 0.1 EXE EXE EXE EXE EXE EXE EXE EXE')
Q['suvat 7356/1 Jun22 Q16b'] = solve('suvat', 'EXE 1.2 EXE 7.8 EXE 2 EXE EXE EXE EXE EXE')
Q['slope 7357/2 Jun22 Q19a'] = solve('inclined', '25 EXE 20 EXE EXE EXE 230 EXE 1.2 EXE NEXTTAB')
Q['moments 7357/2 Jun25 Q18a'] = solve('moments', 'EXE DOWN EXE 2.5 EXE 400 EXE 0 EXE 1.9 EXE 294.3 EXE 2.3 EXE NEXTTAB')
Q['projectile 7357/2 Jun22 Q13b'] = solve('projectile', '7 EXE 60 EXE NEXTTAB')
Q['projectile 7357/2 Jun25 Q14'] = solve('projectile', '{sqrt{40²+25²}}', 'EXE SHIFT TAN', '{frac{25}{40}}', 'RPAR EXE EXE EXE 2.5 EXE NEXTTAB')
for n, ks in Q.items():
    job(n, ks)
    job(n + ' working', ks + ['TOOLS', 'EXE'])

# 3. the keys
job('back to types', solve('stationary', '{x²}', 'EXE BACK'))
job('back to topics', solve('stationary', '{x²}', 'EXE BACK BACK'))
job('back to home', PICK + ['BACK'])
job('home from setup', solve('stationary', 'HOME'))
job('new type empty', solve('stationary', '{x²}', 'EXE BACK UP EXE'))
job('same type kept', solve('stationary', '{x²}', 'EXE BACK EXE'))
job('empty field', solve('tangent', '{x²}', 'EXE NEXTTAB'))
job('picker no match', FIND + word('qqq'))

with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
    res = dict(zip(jobs, ex.map(lambda k: run(*jobs[k]), jobs)))

if os.environ.get('V1DUMP'):
    for n in os.environ['V1DUMP'].split(','):
        print('==', n); print('\n'.join(res[n]['texts'])); print('--'); print('\n'.join(res[n]['work']))
    sys.exit(0)
def has(r, *subs, where='texts'):
    blob = '\n'.join(r[where])
    return all(s in blob for s in subs)
def miss(r, *subs, where='texts'):
    blob = '\n'.join(r[where])
    return [s for s in subs if s not in blob]

# 1.
check('search: QUESTION finds Solve a Question', rows(res['home question'])[:1] == ['Solve a Question'], rows(res['home question']))
check('search: EXAM finds it', 'Solve a Question' in rows(res['home exam']), rows(res['home exam']))
check('search: SOLVE alone does not list it (solve() first)', 'Solve a Question' not in rows(res['home solve']) and rows(res['home solve'])[:1] != [], rows(res['home solve'])[:3])
NAMES = ['Stationary Points', 'Tangent and Normal', 'Area Between', 'Trig Equation', 'Partial Fractions', 'Binomial Expansion',
         'Integration by Parts', 'Integration by Substitution', 'Root: Sign Change, Iteration', 'Vectors: Points A, B, C',
         'Implicit Curve', 'Parametric Curve', 'R sin(x+α), Max and Min', 'Triangle: Sine, Cosine Rule', 'Arc and Sector',
         'Differential Equation', 'Connected Rates of Change', 'Exponential Model',
         'Binomial Hypothesis Test', 'Normal Hypothesis Test', 'Conditional Probability', 'Normal Distribution',
         'Binomial Distribution', 'Correlation Hypothesis Test',
         'Constant Acceleration', 'Forces on a Slope, or Flat', 'Moments', 'Projectiles',
         'Variable Acceleration', 'Forces as Vectors: F=ma', 'Connected Particles: Pulley']   # (V1SOLVE2: 13 types more)
# the list as a full screen: "Question" in blue, three topics at a time, a picture each; a topic has its types the same way
TOPIC_NAMES = [n for n, _ in quest_topics(0)]
is_types = lambda r: 'Question' in r['texts'] and bool(types3(r, TOPIC_NAMES))
types3 = lambda r, names=NAMES: [t for k, x, y, t in sorted(r['shown'], key=lambda s: s[2]) if k == 'TEXT' and x == 18 and t in names]
check('types: the title', 'Question' in res['picker']['texts'], res['picker']['texts'][:2])
check('types: ALPHA and a letter: the search, that letter in it', any(t.startswith('Question: S') for t in res['word STATIONARY']['texts']), res['word STATIONARY']['texts'][:2])
check('types: the first three topics in order', types3(res['picker'], TOPIC_NAMES) == TOPIC_NAMES[:3], res['picker']['texts'])
check('types: UP wraps to the last', [t for k, x, y, t in sorted(res['picker end']['shown'], key=lambda s: s[2]) if k == 'TEXT' and x == 18][-1:] == TOPIC_NAMES[-1:], res['picker end']['texts'])
for w, t in TYPE_WORDS:
    r = rows(res['word ' + w])
    check('types: %s finds %s first' % (w, t), r[:1] == [t], r)
check('types: no match says so', 'No Match' in res['picker no match']['texts'])
tl = [t for k, x, y, t in res['tools']['shown'] if k == 'TEXT' and y >= 72]
check('Calculate TOOLS: the list opens on its first item as before', tl[:1] == ['m×n'] or tl[:1] == ['m\xa9n'], tl[:3])
td = [t for k, x, y, t in res['tools down']['shown'] if k == 'TEXT' and y >= 72]
check('Calculate TOOLS: Solve a Question after Show Working ... Expansions, then Units (V210UNITS)', 'Expansions' in td and td[td.index('Expansions') + 1:][:2] == ['Solve a Question', 'Units'], td)
check('Calculate TOOLS: UP UP is R Form', 'R Form' in res['tools R Form']['texts'] and 'Question: type its words' not in res['tools R Form']['texts'], res['tools R Form']['texts'][:2])
check('Calculate TOOLS: UP is Show That', 'Show That' in res['tools Show That']['texts'], res['tools Show That']['texts'][:2])
check('Calculate TOOLS: DOWN x5 is still Expansions', any('Binomial' in t or 'Expansion' in t for t in res['tools Expansions']['texts']), res['tools Expansions']['texts'][:3])
check('Calculate TOOLS > Solve a Question opens the types', is_types(res['tools pick']), res['tools pick']['texts'][:2])
tv = [t for k, x, y, t in res['tools vanilla']['shown'] if k == 'TEXT' and y >= 60]
check('+ off: Casio\'s four TOOLS items, no Solve a Question', 'Solve a Question' not in tv and 'Delete All' in tv, tv)

# 2. what each mark scheme gives (answers in the headline, method lines in the Working)
EXPECT = {
    'stat 7357/1 Jun19 Q13': (['(b) min'], ['Quotient rule', 'dy/dx = 0: x = (2)÷(3)', 'Rejected (undefined): x=0', 'minimum']),
    'stat cubic': (['dy/dx=', 'max ', '(-1, 10)', 'min ', '(3, -22)'], ['dy/dx=3x²-6x-9', 'x = -1 or x = 3', 'maximum', 'minimum']),
    'tangent 7357/1 Jun22 Q5': (['(b) Gradient=', '-32', 'Point ', '(0, 16)', 'y=-32x+16'], ['dy/dx = 4(0-2)³ = -32', 'y = (0-2)', 'y=-32x+16']),
    'normal 7356/1 Jun19 Q9b': (['y=3x-6'], ['dy/dx = (24)÷(8) = 3', 'y=-(x)÷(3)+(2)÷(3)', 'x+3y=2']),
    'area 7356/2 Nov20 Q9c': (['(a) x=', '(-2, 0, 2)', '(b) Area=', '8'], ['-x(x-2)(x+2)=0', '= -4', '= 4', 'Area = |-4| + 4 = 8']),
    'trig 7356/2 Jun18 Q4': (['30°, 60°', '120°, 150°, 210°', '240°, 300°, 330°'], ['tan(2θ) = -√(3) or tan(2θ) = √(3)', 'θ = 60, 150, 240, 330', 'θ = 30, 120, 210, 300']),
    'pfrac 7357/1 Nov20 Q9b': (['(1)÷(x+1)+(1)÷(x+2)-(6)÷((x+2)²)'], ['Partial fractions']),
    'pfrac then binomial 7357/2 Jun24 Q9c': (['(b) 6x-9x²', 'Valid for'], ['1-3x+9x²', '1+(3x)÷(2)+(9x²)÷(4)']),
    'binomial 7357/2 Jun24 Q9a': (['(a) 1-3x+9x²', 'Valid for'], ['(1+3x)^(-1) = 1+(-1)(3x)+((-1)(-2))÷(2!)(3x)²', '= 1-3x+9x²']),
    'binomial 7357/2 Jun24 Q9aii': (['(1)÷(2)+(3x)÷(4)+(9x²)÷(8)'], ['a = 2, b = -3, n = -1']),
    'parts 7357/1 Jun23 Q8': (['-(π)÷(8)'], ['u=x', 'v=-(cos(4x))÷(4)', 'Upper - lower: -(π)÷(8)']),
    'subst 7357/3 Jun23 Q8': (['(1)÷(180)'], ['Lower limit: U=2', 'Upper limit: U=3', 'Upper - lower: (1)÷(180)']),
    'subst 7357/2 Nov20 Q5': (['(875)÷(12)'], ['Lower limit: U=0', 'Upper limit: U=25', 'Upper - lower: (875)÷(12)']),
    'newton 7357/1 Jun18 Q8b': (['1.913222955'], ["f'(x)=1-2cos(x)", '= 2.094395102', '= 1.913222955']),
    'vectors 7357/2 Jun25 Q17': (['√(74)', '√(53)', '3√(5)', 'ABC is scalene'], ['(8, -1, -3)', 'AC = OC - OA', 'BC = OC - OB', '(-4, -5, 2)', 'All three sides different lengths']),
    'btest 7357/3 Jun22 Q19': (['(a) H0: p=0.42', 'H1: p>0.42', 'P(X≥18)=0.16864', 'CR: X≥19', 'Do not reject H0'], ['X~B(35,0.42)', '0.16864 > 0.1', 'Insufficient evidence']),
    'ntest 7357/3 Jun22 Q17': (['(a) H0: μ=34', 'H1: μ>34', 'P(x̄≥36.2)=0.003706', 'Reject H0'], ['x̄~N(34, 4.5²÷30)', '2.678', '0.003706 < 0.025', 'Sufficient evidence']),
    'cond 7356/2 Jun25 Q14': (['P(A∩B)=', '(3)÷(20)'], ['Independent:']),
    'cond 7357/3 Jun22 Q16c': (['(7)÷(80)'], ['(153)÷(1280)', 'not independent']),
    'normal 7357/3 Jun22 Q18bii': (['0.3350886136'], ['X~N(1.78, 0.23²)', 'P(-0.3478<Z<0.5217)=0.3351']),
    'normal 7357/3 Jun18 Q16d': (['(a) μ=', '0.4808741712'], ['z=1.2816', 'μ=0.75-1.2816×0.21=0.48087']),
    'suvat 7356/1 Jun22 Q16b': (['s=14.85 m', 't=3.3 s'], ['7.8 = 1.2 + 2t', 's = 14.85 m']),
    'slope 7357/2 Jun22 Q19a': (['μ=0.6933650526', 'R=177.6363263 N', 'F=123.1668207 N'], ['R = mg cos θ', 'P - F - mg sin θ = ma', 'μ = 0.69337']),
    'moments 7357/2 Jun25 Q18a': (['R₂=1961.483333 N'], ['R₂=1961.5 N']),
    'projectile 7357/2 Jun22 Q13b': (['H=1.875 m'], ['H = 1.875 m']),
    'projectile 7357/2 Jun25 Q14': (['V=47.68647607 m/s'], ['No steps for these numbers', 'V=47.68647607 m/s']),
}
for n in Q:
    want_h, want_w = EXPECT[n]
    r, w = res[n], res[n + ' working']
    check(n + ': the answers', not miss(r, *want_h) and r['rc'] == 0, miss(r, *want_h))
    check(n + ': the working', not miss(w, *want_w, where='work') and w['rc'] == 0, miss(w, *want_w, where='work'))
    hd = [l for l in w['work'] if re.match(r'\([a-h]\) ', l)]
    check(n + ': parts in order (a), (b) ...', [l[1] for l in hd] == [chr(ord('a') + i) for i in range(len(hd))] and hd, hd)

# 3.
check('BACK from a setup: the types of its topic', types3(res['back to types'])[:1] == ['Tangent and Normal'] and 'Stationary Points' in types3(res['back to types']), res['back to types']['texts'])
check('BACK from them: the topics', is_types(res['back to topics']), res['back to topics']['texts'])
check('BACK on the types: HOME', not is_types(res['back to home']) and res['back to home']['rc'] == 0)
check('HOME from a setup: HOME', 'Stationary Points' not in res['home from setup']['texts'] and res['home from setup']['rc'] == 0)
check('a new type starts empty', 'Tangent and Normal' in res['new type empty']['texts'] and '?' in res['new type empty']['texts'])
check('the same type keeps its fields', 'Stationary Points' in res['same type kept']['texts'] and '?' not in res['same type kept']['texts'], res['same type kept']['texts'])
check('an empty field says so', any('ERROR' in t or 'Missing' in t for t in res['empty field']['texts']), res['empty field']['texts'])

print('passed %d of %d' % (passed, total))
