#!/usr/bin/env python3
"""V1SOLVE2: Solve a Question, the rest (SIM_APP=os, + on).
    tests/v1solve2test.py [-v]                    COST_SIM=path: another build
1. the 13 new types, each found first by its question's own words;
2. real AQA questions for each new type, worked as the mark scheme does (answers and Working);
3. parts that are another type take the last answer (7357/2 Jun22 Q19: slope a=1.2, then SUVAT finds OA);
4. the mark schemes' working: partial fractions' identity and constants, a quotient's d2y/dx2 simplified,
   a velocity given as a column, answers to the accuracy asked, a test's conclusion asks for the context;
5. a tall answer row that only partly fits is drawn cut, not left as a gap (Conditional Probability (c));
6. k×n^x is written with its × (3×2^(2t), not 32^(2t)).
Prints 'passed N of M'."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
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
                if 'A' <= c <= 'Z': out += ['ALPHA', LET[c]]; i += 1; continue
                m = {'/': ['DIV'], ',': ['COMMA'], '+': ['PLUS'], '-': ['MINUS'], '*': ['MUL'], '(': ['LPAR'], ')': ['RPAR'], '=': ['SHIFT', 'LPAR'], '.': ['DOT'],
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
       b'\x9c': '°', b'\xe6\x4b': 'μ', b'\xe6\x51': 'σ', b'\xe6\x40': 'α', b'\x10': '≤', b'\x12': '≥', b'\x11': '≠', b'\xe6\xc4': '∩', b'\xe6\xc3': '∪',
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

PICK = ['HOME', 'ALPHA', '7']                     # Question's Type list
FIND = PICK + ['ALPHA']                      # ... ALPHA and a letter there search by the question's words
rows = lambda r: [t for k, x, y, t in sorted(r['shown'], key=lambda s: s[2]) if k == 'TEXT' and x == 44 and y >= 72]
jobs = {}
def job(name, ks, vanilla=False): jobs[name] = (ks, vanilla)

# 1. the words
TYPE_WORDS = [('IMPLICIT', 'Implicit Curve'), ('PARAMETRIC', 'Parametric Curve'), ('RSIN', 'R sin(x+α), Max and Min'),
    ('HARMONIC', 'R sin(x+α), Max and Min'), ('SINE RULE', 'Triangle: Sine, Cosine Rule'), ('COSINE RULE', 'Triangle: Sine, Cosine Rule'),
    ('SECTOR', 'Arc and Sector'), ('ARC', 'Arc and Sector'), ('DIFFERENTIAL EQUATION', 'Differential Equation'),
    ('SEPARATING', 'Differential Equation'), ('RATE OF CHANGE', 'Connected Rates of Change'), ('EXPONENTIAL MODEL', 'Exponential Model'),
    ('LN Y', 'Exponential Model'), ('BINOMIAL DISTRIBUTION', 'Binomial Distribution'), ('CORRELATION', 'Correlation Hypothesis Test'),
    ('PMCC', 'Correlation Hypothesis Test'), ('VARIABLE ACCELERATION', 'Variable Acceleration'), ('RESULTANT', 'Forces as Vectors: F=ma'),
    ('PULLEY', 'Connected Particles: Pulley'), ('TOW BAR', 'Connected Particles: Pulley'), ('TRAILER', 'Connected Particles: Pulley')]
for w, t in TYPE_WORDS: job('word ' + w, FIND + word(w))

# 2-6. the questions (key lists as a student types them from HOME)
Q = {"param":["HOME","ALPHA","7","ALPHA","4","XTT","6","XTT","7","SQUARE","DIV","6","COS","SQRT","EXE","4","MUL","2","POW","MINUS","ALPHA","DIV","RIGHT","PLUS","3","EXE","3","MUL","2","POW","ALPHA","DIV","RIGHT","MINUS","5","EXE","EXE","EXE","EXE","EXE"],
    "rform":["HOME","ALPHA","7","ALPHA","SIN","XTT","6","7","9","8","COS","SQRT","EXE","2","SIN","XTT","RPAR","PLUS","5","COS","XTT","RPAR","EXE","EXE","EXE","1","4","DOT","2","MINUS","LPAR","2","SIN","XTT","RPAR","PLUS","5","COS","XTT","RPAR","RPAR","EXE","EXE","EXE","EXE"],
    "tri":["HOME","ALPHA","7","ALPHA","MUL","COS","8","SQUARE","DOT","6","1","RPAR","SQUARE","EXE","4","0","EXE","EXE","EXE","EXE","2","5","EXE","3","0","EXE","EXE","EXE","DOWN","EXE","EXE"],
    "sector":["HOME","ALPHA","7","ALPHA","MUL","SQUARE","SQRT","DIV","9","6","EXE","4","EXE","0","DOT","8","EXE","EXE","EXE","EXE","EXE","EXE","EXE","EXE","EXE"],
    "de1":["HOME","ALPHA","7","ALPHA","POW","COS","EXP","EXP","SQUARE","6","SQUARE","8","DIV","COS","XTT","RPAR","EXE","EXE","DOWN","DOWN","DOWN","DOWN","DOWN","DOWN","DOWN","DOWN","DOWN","DOWN","EXE","FRAC","SHIFT","EXP","XTT","RPAR","DOWN","XTT","SQUARE","ALPHA","DIV","RIGHT","EXE","1","EXE","2","EXE","EXE"],
    "de2":["HOME","ALPHA","7","ALPHA","POW","COS","EXP","EXP","SQUARE","6","SQUARE","8","DIV","COS","XTT","RPAR","EXE","EXE","DOWN","DOWN","DOWN","EXE","MINUS","0","DOT","0","1","2","LPAR","ALPHA","SIN","MINUS","5","RPAR","EXE","0","EXE","1","3","0","EXE","EXE"],
    "model":["HOME","ALPHA","7","ALPHA","SQUARE","PLUS","4","9","8","SQUARE","8","DIV","COS","XTT","RPAR","EXE","EXE","EXE","EXE","DOWN","EXE","EXE","EXE","EXE","EXE","EXE","EXE","MINUS","0","DOT","0","8","EXE","5","DOT","3","0","EXE","DOWN","EXE","EXE","EXE","EXE","EXE"],
    "bdist":["HOME","ALPHA","7","ALPHA","FRAC","COS","8","9","7","COS","XTT","RPAR","DOT","POW","COS","MUL","DIV","6","COS","FRAC","1","DIV","COS","9","8","EXE","4","8","EXE","0","DOT","1","7","5","EXE","EXE","EXE","1","0","EXE","6","EXE","EXE","9","EXE","1","5","EXE","EXE","DOWN","DOWN","DOWN","DOWN","DOWN","DOWN","DOWN","EXE","EXE"],
    "corr":["HOME","ALPHA","7","ALPHA","SQRT","9","6","6","SQUARE","RPAR","XTT","DIV","COS","9","8","EXE","MINUS","0","DOT","4","5","EXE","5","0","EXE","EXE","EXE","2","DOT","5","EXE","0","DOT","2","7","8","7","EXE","EXE"],
    "corr2":["HOME","ALPHA","7","ALPHA","SQRT","9","6","6","SQUARE","RPAR","XTT","DIV","COS","9","8","EXE","MINUS","0","DOT","4","5","EXE","5","0","EXE","EXE","EXE","2","DOT","5","EXE","EXE","EXE"],
    "varacc":["HOME","ALPHA","7","ALPHA","2","XTT","6","COS","XTT","FRAC","RPAR","SQUARE","DOT","XTT","SQRT","SQRT","SQUARE","RPAR","SQUARE","6","XTT","DIV","COS","9","8","EXE","EXE","DOWN","DOWN","EXE","6","ALPHA","DIV","EXE","7","EXE","EXE","0","EXE","4","EXE","EXE","EXE","2","EXE","EXE","EXE","EXE"],
    "fma":["HOME","ALPHA","7","ALPHA","6","SQUARE","MUL","1","RPAR","DIV","XTT","8","DIV","EXE","3","EXE","2","EXE","1","EXE","MINUS","3","EXE","EXE","EXE","EXE","EXE","EXE","EXE","EXE","EXE","EXE"],
    "conn1":["HOME","ALPHA","7","ALPHA","4","1","RPAR","RPAR","SQUARE","MINUS","EXE","EXE","EXE","3","DOT","5","EXE","0","DOT","5","EXE","EXE","EXE","EXE","EXE","EXE","EXE","EXE","DOWN","DOWN","EXE","EXE","EXE","EXE"],
    "conn2":["HOME","ALPHA","7","ALPHA","DIV","9","3","DOT","FRAC","XTT","6","EXE","EXE","DOWN","DOWN","EXE","ALPHA","7","EXE","4","ALPHA","7","EXE","0","DOT","8","EXE","EXE","EXE","1","1","0","8","0","EXE","1","6","0","EXE","6","0","0","EXE","EXE","EXE","EXE","EXE","EXE"],
    "rates":["HOME","ALPHA","7","ALPHA","SQRT","9","8","8","SQUARE","SQRT","DIV","SQUARE","POW","DOT","6","XTT","DIV","SQUARE","MUL","EXE","FRAC","4","DOWN","3","RIGHT","SHIFT","7","XTT","POW","3","RIGHT","EXE","EXE","EXE","1","0","EXE","5","EXE","EXE"],
    "proj":["HOME","ALPHA","7","ALPHA","4","6","9","TAN","SQUARE","SQRT","DIV","COS","RPAR","SQUARE","EXE","EXE","EXE","4","0","EXE","2","5","EXE","2","DOT","5","EXE","EXE","EXE","EXE","EXE","EXE","EXE","EXE","EXE"],
    "impl":["HOME","ALPHA","7","ALPHA","COS","7","4","RPAR","COS","SQRT","COS","DIV","EXE","LPAR","XTT","PLUS","ALPHA","MINUS","MINUS","2","RPAR","SQUARE","SHIFT","LPAR","EXP","ALPHA","MINUS","RIGHT","MINUS","1","EXE","EXE","EXE","EXE","EXE","EXE"],
    "carry":["HOME","ALPHA","7","ALPHA","COS","8","SQRT","RPAR","COS","8","SQUARE","POW","EXE","2","5","EXE","2","0","EXE","EXE","EXE","2","3","0","EXE","1","DOT","2","EXE","EXE","EXE","EXE","EXE","EXE","EXE","EXE","EXE","BACK","BACK","ALPHA","MUL","1","2","XTT","DIV","EXE","EXE","0","EXE","EXE","EXE","3","DOT","8","EXE","EXE","EXE","EXE"],
    "pfrac":["HOME","ALPHA","7","ALPHA","4","XTT","6","DIV","COS","XTT","RPAR","EXE","FRAC","2","XTT","SQUARE","PLUS","XTT","DOWN","LPAR","XTT","PLUS","1","RPAR","LPAR","XTT","PLUS","2","RPAR","SQUARE","RIGHT","EXE","EXE","EXE","EXE","EXE","EXE","EXE","EXE"],
    "stat":["HOME","ALPHA","7","ALPHA","MUL","DIV","XTT","DIV","COS","9","8","XTT","6","MINUS","EXE","FRAC","EXP","3","XTT","MINUS","5","RIGHT","DOWN","XTT","SQUARE","RIGHT","EXE","EXE"],
    "btest":["HOME","ALPHA","7","ALPHA","FRAC","COS","8","9","7","COS","XTT","RPAR","DOT","SIN","MINUS","4","9","DIV","SIN","SQUARE","MUL","COS","MUL","EXE","3","5","EXE","0","DOT","4","2","EXE","EXE","DOWN","EXE","1","0","EXE","1","8","EXE","EXE"]}
for n, ks in Q.items():
    job(n, ks)
    job(n + ' working', ks + ['TOOLS', 'EXE'])
job('cond page', FIND + word('conditional') + ['EXE'] + keys('0.25 EXE 0.6 EXE EXE EXE EXE EXE EXE DOWN EXE EXE'))
job('proj both', FIND + word('projectile') + ['EXE'] + keys('40 EXE EXE 40 EXE 25 EXE EXE EXE EXE EXE EXE EXE EXE EXE EXE'))
job('tools vanilla', ['HOME', 'OK', 'TOOLS'], vanilla=True)
HOME_S = ['HOME', 'OK', 'SHIFT', 'CATALOG']      # Calculate's search (HOME has none)
for w in ('pulley', 'sector', 'projectile', 'tow bar', 'stationary', 'positive integer', 'qqq'): job('home ' + w, HOME_S + word(w))
job('home pulley open', HOME_S + word('pulley') + ['EXE'])
job('home pulley back', HOME_S + word('pulley') + ['EXE', 'BACK'])
job('homes pulley back', ['HOME', 'CATALOG'] + word('pulley') + ['EXE', 'BACK'])
# a row of HOME's search picked from Question's own search (V110MATHS1): question_pick gives -3, xq_solve opens it
for n, w, k in (('app', 'statistics', []), ('table', 'periodic', []), ('setting', 'brightness', []), ('command', 'sin', ['DOWN'] * 3)):
    for t in ('', 'BACK', 'HOME'): job('pick %s %s' % (n, t), FIND + word(w) + k + ['EXE'] + t.split())
job('home vanilla', ['HOME'], vanilla=True)

with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
    res = dict(zip(jobs, ex.map(lambda k: run(*jobs[k]), jobs)))
if os.environ.get('V1DUMP'):
    for n in os.environ['V1DUMP'].split(','):
        print('==', n); print('\n'.join(res[n]['texts'])); print('--'); print('\n'.join(res[n]['work']))
    sys.exit(0)
def miss(r, *subs, where='texts'):
    blob = '\n'.join(r[where])
    return [s for s in subs if s not in blob]

for w, t in TYPE_WORDS:
    r = rows(res['word ' + w])
    check('types: %s finds %s first' % (w, t), r[:1] == [t], r[:3])

EXPECT = {
    'impl': (['(b) Point', '(2, 0)'], ['y terms get', 'dy/dx = 0 where the top is 0', 'x = 2, y = 0']),                          # 7357/2 Jun18 Q6
    'param': (['-(3×2^(2t))÷(4)', 'No stationary points'], ['dy/dx=(dy/dt)÷(dx/dt)']),                                          # 7357/1 Jun18 Q5
    'rform': (['√(29)sin(x+68.19859051)', 'Max=19.58516481 at x=201.8014095°', 'Min=8.814835193 at x=21.80140949°'], ['R cos', 'compare coefficients']),  # 7357/3 Jun25 Q10
    'tri': (['b=20.6', 'c=24.4', 'A=125°', 'Area=206'], ['A + B + C = 180°']),                                                     # 7356/2 Jun19 Q5, 3 s.f.
    'sector': (['Arc=3.2', 'Sector=6.4'], []),                                                                                      # 7357/1 Jun19 Q3
    'de1': (['t²=(6x-2ln(x)-2)÷(x)'], ['Separate the variables', 'Integrate both sides']),                                          # 7357/2 Jun19 Q5
    'de2': (['h=(125)÷(e^((3t)÷(250)))+5'], ['Separate the variables']),                                                           # 7357/1 Jun24 Q20b
    'model': (['A=200.33681', 'k=-0.08'], ['ln y=ln A+kx', 'k=gradient=-0.08']),                                                    # 7356/1 Jun25 Q13c
    'bdist': (['Mean=8.4', 'P(X<10)=0.6742', 'P(X≥6)=0.8675', 'P(9≤X≤15)=0.4623'], ['Mean and variance']),                          # 7357/3 Jun24 Q15
    'corr': (['H0: ', '-0.45 < -0.2787', 'Reject H0'], ['Sufficient evidence to suggest', 'a negative correlation', "Write ___ in the question's"]),  # 7357/3 Jun24 Q16
    'corr2': (['-0.45 < -0.2787', 'Reject H0'], []),
    'varacc': (['v=3t²i+(7t+4)j', 'v=12i+18j m/s'], ['c = 4', '|v|=√(12²+18²)']),                                                   # 7357/2 Jun25 Q19b
    'fma': (['R=4i-j N', '|R|=4.123105626 N', 'F=-R=-4i+j N'], ['R=(3i+2j)+(i-3j)', '|R|=√(4²+(-1)²)']),                           # 7356/1 Jun24 Q14
    'conn1': (['a=', '(3g)÷(4)', '(7g)÷(8)'], ['3.5g-T=3.5a', 'T-0.5g=0.5a']),                                                      # 7356/1 Jun25 Q21
    'conn2': (['m=2580 kg', 'T=8856 N'], ['11080-160-T=0.8M']),                                                                     # 7356/1 Jun19 Q15
    'rates': (['dx/dt=', '(1)÷(10π)'], ['dy/dx']),
    'proj': (['t=5.200154079 s', 'V=47.68647607 m/s'], ['Up: v²=25²+2(-9.8)(-2.5)=674', 'Speed=√(40²+674)=47.68647607 m/s']),       # 7357/2 Jun25 Q14
    'carry': (['s=8.664 m'], ['v = 0 + 1.2×3.8']),                                                                                  # 7357/2 Jun22 Q19b(i)
    'pfrac': (['(1)÷(x+1)+(1)÷(x+2)-(6)÷((x+2)²)'], ['2x²+x = A(x+2)²+B(x+1)(x+2)+C(x+1)', 'so A = 1', 'so C = -6', 'so B = 1']),  # 7357/1 Nov20 Q9b
    'stat': (['min'], ['d²y/dx² = e^(3x-5)((9x²-12x+6)÷(x']),                                                                       # 7357/1 Jun19 Q13
    'btest': (['Do not reject H0'], ["Write ___ in the question's", 'faulty chargers']),
}
for n in Q:
    want_h, want_w = EXPECT[n]
    r, w = res[n], res[n + ' working']
    check(n + ': the answers', not miss(r, *want_h) and r['rc'] == 0, miss(r, *want_h))
    check(n + ': the working', not miss(w, *want_w, where='work') and w['rc'] == 0, miss(w, *want_w, where='work'))
check('stat: no x^11 form', not any('11' in l for l in res['stat working']['work'] if 'd²y' in l), [l for l in res['stat working']['work'] if 'd²y' in l])
check('param: no 32^(2t)', not any('-(32^' in t for t in res['param']['texts']), res['param']['texts'][:4])
check('carry: a=1.2 typed by the slope, not retyped', 'Constant Acceleration' in res['carry']['texts'])
srow = lambda r: [t for k, x, y, t in sorted(r['shown'], key=lambda s: s[2]) if k == 'TEXT' and y >= 60 and not t.startswith('Search')]
check('search: PULLEY (No Match before) lists Connected Particles', srow(res['home pulley'])[:1] == ['Connected Particles: Pulley'], srow(res['home pulley']))
check('search: SECTOR lists Arc and Sector', srow(res['home sector'])[:1] == ['Arc and Sector  Solve a Question'], srow(res['home sector']))
check('search: PROJECTILE lists Projectiles', srow(res['home projectile'])[:1] == ['Projectiles  Solve a Question'], srow(res['home projectile']))
check('search: TOW BAR lists Connected Particles', srow(res['home tow bar'])[:1] == ['Connected Particles: Pulley'], srow(res['home tow bar']))
check('search: a word that finds a command is as before', srow(res['home stationary'])[:1] == ['statpts()  Stationary Points'], srow(res['home stationary']))
check('search: INTEGER is not INTEGRATE (whole words only)', not any('Solve a Question' in t or 'Integration' in t for t in srow(res['home positive integer'])), srow(res['home positive integer']))
check('search: no word, still No Match', 'No Match' in res['home qqq']['texts'])
check('search: EXE opens the type', 'Connected Particles' in res['home pulley open']['texts'] and 'Set-up:' in res['home pulley open']['texts'], res['home pulley open']['texts'][:4])
check('search: BACK from it goes to the types', 'Question' in res['home pulley back']['texts'] and 'Connected Particles: Pulley' in res['home pulley back']['texts'], res['home pulley back']['texts'][:3])
# V110SEARCH: HOME's own search opens the type alone: BACK goes back to HOME's list, as it was
check('HOME search: BACK from it goes back to the search', 'Search: PULLEY' in res['homes pulley back']['texts'] and 'Connected Particles: Pulley' in res['homes pulley back']['texts'], res['homes pulley back']['texts'][:3])
for n, there, q in (('app', 'List 3', 'STATISTICS'), ('table', '[OK]:Detail', 'PERIODIC'), ('setting', 'Backlight Level', 'BRIGHTNESS'), ('command', 'sin()', 'SIN')):
    r, b, h = (res['pick %s %s' % (n, t)] for t in ('', 'BACK', 'HOME'))
    check("Question's search: EXE on HOME's %s opens it" % n, r['rc'] == 0 and there in r['texts'] and not any('Question: ' in t for t in r['texts']), r['texts'][-6:])
    check("Question's search: BACK from the %s is HOME's search, the word kept" % n, b['rc'] == 0 and 'Search: ' + q in b['texts'], b['texts'][-6:])
    check("Question's search: HOME from the %s is HOME" % n, h['rc'] == 0 and any(w in ''.join(h['texts']) for w in ('Periodic Table', 'eActivity')) and not any('Search: ' in t for t in h['texts']), h['texts'][-6:])
check('accuracy: 3 s.f. (b=20.6, not 20.62...)', 'b=20.6' in '\n'.join(res['tri']['texts']) and 'b=20.62' not in '\n'.join(res['tri']['texts']))
check('result: a tall row that partly fits is drawn cut', any(t.startswith('(c)') for t in res['cond page']['texts']), res['cond page']['texts'])
check('projectile: U and Across both: says so', any('Too Many' in t for t in res['proj both']['texts']), res['proj both']['texts'][:3])
tv = [t for k, x, y, t in res['tools vanilla']['shown'] if k == 'TEXT' and y >= 60]
check("+ off: Casio's TOOLS, no Solve a Question", 'Solve a Question' not in tv and 'Delete All' in tv, tv)
print('passed %d of %d' % (passed, total))
