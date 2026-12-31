#!/usr/bin/env python3
"""V200PAPERS: a sentence typed as a question prints it finds its tool, from HOME and in Solve a Question.
    tests/v200paperstest.py [-v]                     COST_SIM=path: another build
1. sentences in this suite's own words (no exam paper's), most with words no row knows: the right tool is in the first three;
2. words that were taken for a slip of another word (calculus for calculate) keep their own rows;
3. a type's own name typed opens its form, not a note that says where a screen is or a command to type;
4. what must stay as it was: a constant's name, dx alone, one word, Calculate's own search;
5. + off (SIM_VANILLA=1): HOME has no search.
Prints 'passed N of M'."""
import os, re, subprocess, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
import searchlist as SL
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
WORD = lambda w: ' '.join(LET[c] for c in w.upper())
def frames(keys, app='os', vanilla=False):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(SIM_APP=app, SIM_TEXTLOG='1')
    if vanilla: e['SIM_VANILLA'] = '1'
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=240, env=e)
    out = []
    for part in re.split(r'\n(?=KEY )', p.stderr.decode('latin-1')):
        out.append([(int(x), int(y), t) for x, y, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', part, re.M)])
    return out
def rows(lead, q, **k):
    """the rows the search shows for q"""
    return [t for x, y, t in frames(lead + ' ' + WORD(q), **k)[-1] if x in SL.XS and y >= SL.Y0]
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
HOME, ASK = 'HOME CATALOG', '0'

# 1. (the sentence, the start of the row that does it)
Q = [
    ('lorry tows a broken bus find tension', 'Connected Particles'),
    ('two buckets hang over a pulley', 'Connected Particles'),
    ('see saw pivot uniform plank', 'Moments'),
    ('parcel on a rough slope friction', 'Forces on a Slope'),
    ('golf ball projected at an angle', 'Projectiles'),
    ('resultant of the forces in newtons', 'Forces as Vectors'),
    ('tram speed after ten seconds', 'Constant Acceleration'),
    ('displacement of the drone in terms of time', 'Variable Acceleration'),
    ('rabbits population model after eight years', 'Exponential Model'),
    ('rate of increase of the volume of a balloon', 'Connected Rates'),
    ('minor sector angle in radians', 'Arc and Sector'),
    ('obtuse angle of the triangle', 'Triangle'),
    ('position vectors of a parallelogram', 'Points: Parallel, Which Shape?'),
    ('calculus maximum area of a pen', 'Largest or Smallest'),
    ('shaded region bounded by the curves', 'Area'),
    ('estimate area four strips ordinates', 'Trapezium Rule'),
    ('parametric equations of a rollercoaster', 'Parametric Curve'),
    ('differentiate from first principles', 'Gradient from First'),
    ('coordinates of the turning points', 'Stationary Points'),
    ('perpendicular bisector of pq', 'Lines and Points'),
    ('expansion in ascending powers', 'Binomial Expansion'),
    ('newton raphson second approximation', 'Root'),
    ('stretch then translation of the graph', 'transf()'),
    ('hypothesis test mean of the sample claim', 'Normal Hypothesis'),
    ('hypothesis test proportion of voters claim', 'Binomial Hypothesis'),
    ('masses of plums normally distributed', 'Normal Distribution'),
    ('assumption for a binomial distribution of buses', 'Binomial Distribution'),
    ('describe the correlation in the scatter diagram', 'Correlation r'),
    ('disadvantage of this sampling method', 'Sampling'),
    ('prove the sum of three odd integers', 'Show That'),
    ('solutions of cos theta in the interval', 'Trig Equation'),
    ('solve the inequality logarithms', 'solve()'),
    ('approximation small angle sin cos', 'Small Angles'),
    ('equation can be rearranged into the form', 'Show That'),
    ('evaluate dx exactly', 'integrate()'),
    ('curve with xy in it', 'Implicit Curve'),
    ('sketch the cubic curve', 'Graph&Table'),
    ('exact value of sin a', 'trigexact()'),
    ('probability rainy given that windy', 'Conditional Probability'),
    ('dv dt of a cone', 'Connected Rates'),
    ('coordinates where the gradient of the curve is four', 'gradpt()'),
    ('tangent is parallel to the road', 'gradpt()'),
]
jobs = [(q, r, lead) for q, r in Q for lead in (HOME, ASK)]
with ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) // 2)) as ex:
    for (q, r, lead), got in zip(jobs, ex.map(lambda j: rows(j[2], j[0]), jobs)):
        check('%s: %s' % ('HOME' if lead == HOME else 'Solve a Question', q), any(g.startswith(r) for g in got[:3]), '-> %s, not %s' % (got[:3], r))

# 2. no slips
for q, r in (('calculus wire maximum', 'Largest or Smallest'), ('taut inextensible', 'Connected Particles')):
    got = rows(HOME, q)
    check('its own word: ' + q, any(g.startswith(r) for g in got[:3]), got[:3])

# 3. the type's own name
for q, first, form in (('trig equation', 'Trig Equation', 'Eq:'), ('stationary points', 'Stationary Points  Question', 'Curve y='),
                       ('tangent and normal', 'Tangent and Normal', 'At x=')):
    got = rows(HOME, q)
    check('own name: ' + q, got and got[0].startswith(first), got[:3])
    shown = ' '.join(t for _, _, t in frames(HOME + ' ' + WORD(q) + ' EXE')[-1])
    check('own name: %s, EXE opens the form' % q, form in shown, shown[:120])

# 4. as it was
for q, first in (('speed of light', 'Speed of light'), ('dx', 'diff()'), ('statistics', 'Statistics')):
    got = rows(HOME, q)
    check('as it was: ' + q, got and got[0].startswith(first), got[:3])
got = rows('HOME 1 SHIFT CATALOG', 'evaluate dx')
check("Calculate's own search: dx is dy/dx first", got and not got[0].startswith('integrate'), got[:3])

# 5. + off
f = ' '.join(t for _, _, t in frames(HOME + ' ' + WORD('trig equation'), vanilla=True)[-1])
check('+ off: nothing found from HOME', 'Trig Equation' not in f, f[:100])
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
