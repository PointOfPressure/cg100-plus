#!/usr/bin/env python3
"""critcalcfix: what the critic of Calculate found on 25 Dec 2026, each as the keys a person presses from HOME, and what the last
   screens must (and must not) say. The answers beside them are checked by SymPy (--sympy, needs it) or by hand.

    tests/critcalcfixtest.py [-v] [name...]     --png DIR: each job's last frame     --sympy: the numbers below against SymPy

   Keys: the compact ones of v200aqamathstest.py: ; EXE, _ DOWN, > RIGHT, / a fraction, $ the next tab, = SHIFT (, 'a ALPHA and
   the key, {KEY KEY} keys by name, "word" searched letters. d: that many DOWNs after them, every frame read."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
src = open('v200aqamathstest.py').read()
exec(src[src.index('LET = dict'):src.index('def run(')])
SIM = os.environ.get('SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
PNG = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None
ONLY = [a for a in sys.argv[1:] if not a.startswith('-') and a != PNG]
flat = lambda s: re.sub(r'[\s|]+|\(empty[^)]*\)', '', s)          # (a Working's fractions and digits come in pieces)

SOLVE, TRIG, SIMULT, PARTF, BINOM = ['1{CATALOG SQUARE}%d' % n for n in (4, 5, 6, 7)] + ['1{CATALOG EXP}3']
SIGNC = '1{CATALOG EXP}' + '_' * 19 + ';'
CMD = lambda w: '1{SHIFT CATALOG}"%s";' % w
WORK = '{TOOLS}5'
RAD = '1{SETTINGS}{OK}_{OK}{BACK}'
# (name, keys, DOWNs, what must be there, what must not; env)
JOBS = [
    # 1. x inside and outside sin, cos, tan
    ('1 sin x = x/2, radians', RAD + SOLVE[1:] + 'sx)=/x_2>);' + WORK, 6, ['found numerically'], ['Solve sin']),
    ('1 its answer', RAD + SOLVE[1:] + 'sx)=/x_2>);', 0, ['{0,1.895494267}'], []),
    ('1 tan x = 2x', RAD + SOLVE[1:] + 'tx)=2x);' + WORK, 6, ['found numerically'], ['Solve tan']),
    ('1 trigsolve sin x = x/90', TRIG + 'sx)=/x_90>,x,0,360);' + WORK, 6, ['found numerically'], ['Solve sin']),
    ('1 x sin x = 0 still has its method', SOLVE + 'xsx)=0);' + WORK, 9, ['A product is 0', 'x = 0'], ['found numerically', '(180)']),
    # 2. the highest power
    ('2 binomial(..,3)', BINOM + '(1+2x)^-2>,x,3);', 0, ['1-4x+12x²-32x³'], ['80x']),
    ('2 a root, to x^4', BINOM + '(1+x)^/1_2>>,x,4);', 0, ['5xåÄ)÷(128)'], ['xåÅ']),
    ('2 (1+x)^5 to x²', BINOM + '(1+x)^5>,x,2);', 0, ['1+5x+10x²'], ['x³']),
    # 3. calculus with sin, cos, tan is in radians
    ('3 a definite integral of cos', CMD('integrate') + 'cx),x,0,30);', 0, ['-0.9880316241', 'x in radians'], ['sin(30)']),
    ('3 its Working', CMD('integrate') + 'cx),x,0,30);' + WORK, 6, ['radians', '-0.9880316241'], ['=sin(30)']),
    ('3 no trig: no note', CMD('integrate') + 'x²,x,0,3);', 0, ['9'], ['radians']),
    # 4. = in a power
    ('4 solve(x^(2=9))', SOLVE + 'x^2=9);', 0, ['Syntax ERROR', "= can't be inside a power"], ['No Solution']),
    ('4 the cursor is at the =', SOLVE + 'x^2=9>);{BACK}+1', 0, ['x^(2+1=9)'], []),
    ('4 x^(3=1)', SOLVE + 'x^3=1);', 0, ["= can't be inside a power"], ['No Solution']),
    # 5, 6. a number in common
    ('5 partfrac', PARTF + '/1_(2x+2)(x+3)>);', 0, ['(1)÷(4(x+1))-(1)÷(4(x+3))'], ['Not', 'ERROR']),
    ('5 partfrac, both', PARTF + '/3_(2x-4)(3x-4)>);', 0, ['(3)÷(4(x-2))-(9)÷(4(3x-4))'], ['ERROR']),
    ('6 x/(2x+4)^3', CMD('integrate') + '/x_(2x+4)^3>>);', 0, ['(x+2)', '+C'], ['ERROR']),
    ('6 x/(3x+6)^3', CMD('integrate') + '/x_(3x+6)^3>>);', 0, ['(x+2)', '+C'], ['ERROR']),
    # 7. a horizontal line
    ('7 statpts(5)', CMD('statpts') + '5);', 0, ['Horizontal Line'], ['No Stat', '{}']),
    ('7 its Working', CMD('statpts') + '5);' + WORK, 4, ['0 for every x'], []),
    # 8. dy and dx
    ('8 dsolve(', CMD('dsolve') + "/x_'Y>);" + WORK, 6, ['ydy=', 'xdx'], ['Separate:y=x']),
    # 9. R sin(x + a)
    ('9 3 sin x + 4 cos x = 2', TRIG + '3sx)+4cx)=2);' + WORK, 22, ['R=5', '53.13010235', 'principal value', 'x=103.2917192,330.4480761'], []),
    ('9 = 5 touches', SOLVE + '3sx)+4cx)=5);', 0, ['36.8698976'], []),
    # 10. the closing bracket typed
    ('10 solve(x²=9) with its bracket', SOLVE + 'x²=9);', 0, ['solve(x²=9)', '{-3,3}'], ['ERROR', '))']),
    ('10 a bracket inside', SOLVE + '(x+1)(x-2)=0);', 0, ['{-1,2}'], ['ERROR']),
    ('10 factor(', CMD('factor') + 'x²-1);', 0, ['(x-1)(x+1)'], ['ERROR']),
    ('10 sin( as before', '1s30);', 0, ['sin(30)', '0.5'], ['ERROR']),
    # 11, 12: v200ux
    ('11 Old Calculations by its letter', '1{SETTINGS EXP}', 0, ['Old Calculations', 'Work Out Again'], []),
    ('12 no Working', '12+3;{TOOLS}5', 0, ['No working for this answer'], []),
    # 13. a change taken back after EXE
    ('13 SHIFT BACK after EXE', '12+3;{UP}{UP}<{DEL}8;{SHIFT BACK}', 0, ['2+3', '5'], ['2+8']),
    ('13 SHIFT OK changes it again', '12+3;{UP}{UP}<{DEL}8;{SHIFT BACK}{SHIFT OK}', 0, ['2+8', '10'], ['2+3']),
    ('13 the lines under it too', '12+3;+1;{UP}{UP}{UP}{UP}<{DEL}8;{SHIFT BACK}', 0, ['2+3', '5', 'Ans+1', '6'], ['11']),
    ('13 a line typed meanwhile is its own', '12+3;{UP}{UP}<{DEL}8;7{SHIFT BACK}', 0, ['2+8', '10'], ['2+3']),
    # 14. the quadratic to its end
    ('14 x²-x-1=0', SOLVE + 'x²-x-1=0);' + WORK, 4, ['b²-4ac=5', '±√(5)', '(1-√(5))÷(2)orx=(1+√(5))÷(2)'], []),
    ('14 factors', SOLVE + 'x²-5x+6=0);' + WORK, 2, ['(x-2)(x-3)=0', 'x=2orx=3'], []),
    ('14 no real roots', SOLVE + 'x²+2x+5=0);' + WORK, 2, ['b²-4ac=-16', 'no real roots'], []),
    ('14 Equation > Polynomial says them once', '2_{OK}{OK}1;-5;6;;{TOOLS}{OK}', 4, ['(x-2)(x-3)=0', 'x=2orx=3'], ['x=3orx=2']),
    # 15. elimination
    ('15 simult(', SIMULT + "x+'Y=3,x-'Y=1);" + WORK, 6, ['(1)+(2):2x=4', 'x=2', 'y=1'], ['Linear: eliminate']),
    ('15 Equation > Simultaneous', '2{OK}{OK}1;2;5;3;-1;1;;{TOOLS}{OK}', 8, ['x+2y=5', '3x-y=1', 'x=1', 'y=2'], []),
    # 16. between 1 and 2
    ('16 signchange(', SIGNC + 'x^3>-x-1,1,2);' + WORK, 6, ['f(1)=-1', 'f(2)=5', 'root lies between 1 and 2'], []),
    # 19. the reason under the title: seen by where it is (below)
    # 20, 21
    ('20 nproof(', CMD('nproof') + "'N²+'N);" + WORK, 4, ['n(n+1)'], ['1n(n+1)', '+0']),
    ('21 y stays small', SIMULT + "x+'Y=5,2x-'Y=1);" + WORK, 6, ['x+y=5', 'y=3'], ['Y']),
    ('21 dsolve(', CMD('dsolve') + "x'Y);" + WORK, 6, ['dsolve(xy)', 'dy='], ['Y']),
]
FORMS = [
    ('2 Question: Binomial, 3 terms', 'binomial expansion', '(1+2x)^-2>;3;$', 8, ['1-4x+12x²'], ['32x']),
    ('5 Question: Partial Fractions', 'partial fractions', '/1_(2x+2)(x+3)>;$', 8, ['(1)÷(2(2x+2))-(1)÷(4(x+3))'], ['ERROR']),
    ('7 Question: Stationary Points of 5', 'stationary points', '5;$', 8, ['Horizontal Line', '0 for every x'], ['no stationary']),
    ('9 Question: Trig Equation', 'trig equation', '3sx)+4cx)=2;$', 18, ['R=5', '53.13010235'], []),
    ('18 Stationary Points: no letter missing', 'stationary points', 'x^3>-3x+1;$', 0, ['dy/dx=3x²-3', 'Inflection'], ['(d)Inflection']),
    ('17 Velocity-Time: 150 whole', 'velocity time graph', '0,5,15,20;0,10,10,0;$', 0, ['Displacement=', '150m'], []),
]
JOBS += [(n, '{SHIFT CATALOG}"%s";%s' % (w, k), d, y, no) for n, w, k, d, y, no in FORMS]

def play(k, downs=0, vanilla=False):
    e = {a: b for a, b in os.environ.items() if not a.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_SLOW='1', SIM_SUBJ='maths')
    if vanilla: e['SIM_VANILLA'] = '1'
    p = subprocess.run([SIM] + keys(k).split() + ['DOWN'] * downs, capture_output=True, timeout=300, env=e)
    raw = re.split(r'\n(?=KEY )', p.stderr.decode('latin-1'))[-downs - 1:]
    text = ' | '.join(' | '.join(decode(m) for m in re.findall(r'^(?:TEXT|MATH|FIELD) -?\d+ -?\d+ (.*)$', r, re.M)) for r in raw)
    return p.returncode, text.replace('\xe5\xbe', '±'), raw, p.stdout

total = good = 0
def check(name, ok, info=''):
    global total, good
    total += 1
    good += bool(ok)
    if VERB or not ok: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

if __name__ == '__main__':
    jobs = [j for j in JOBS if not ONLY or any(j[0].startswith(o) for o in ONLY)]
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 3)) as ex: got = list(ex.map(lambda j: play(j[1], j[2]), jobs))
    for i, ((name, k, d, yes, no), (rc, text, raw, ppm)) in enumerate(zip(jobs, got)):
        f = flat(text)
        bad = [y for y in yes if flat(y) not in f] + ['not: ' + n for n in no if flat(n) in f]
        check(name, rc == 0 and not bad, '%s in %s' % (bad, text[:700]) if bad else '')
        if PNG: open('%s/%02d-%s.ppm' % (PNG, i, re.sub(r'\W+', '-', name)), 'wb').write(ppm)
    if not ONLY:
        # 19: the reason starts under the title (Math ERROR, x 72 in the frame), not under the icon
        raw = play(SOLVE + 'x=/1_0>);')[2][-1]
        at = {t: x for x, t in re.findall(r'^TEXT (-?\d+) -?\d+ (.*)$', raw, re.M)}
        check('19 the reason under the title', at.get('Math ERROR') and at.get('Math ERROR') == at.get('It divides by 0'), at)
        # 17: the number under its label, not cut at the edge beside it
        raw = play(dict((j[0], j[1]) for j in JOBS)['17 Velocity-Time: 150 whole'])[2][-1]
        check('17 the number on its own row', re.search(r' 150 m$', raw, re.M) and 'Displacement=150' not in raw, raw)
        # + off: Casio's own. The bracket typed twice stays typed twice, SHIFT BACK does nothing after EXE, no Working
        rc, text, _, _ = play('12+3;{UP}{UP}<{DEL}8;{SHIFT BACK}', vanilla=True)
        check('+ off: the changed line stays changed', '2+8' in text and '2+3' not in text, text)
        rc, text, _, _ = play('2{OK}{OK}1;2;5;3;-1;1;;{TOOLS}', vanilla=True)
        check('+ off: no Working in Simultaneous', 'Working' not in text, text)
        rc, text, _, _ = play('1/1_0>;', vanilla=True)
        check('+ off: Math ERROR without a reason', 'Math ERROR' in text and 'divides' not in text, text)
    print('critcalcfix: %d of %d' % (good, total))
    sys.exit(good != total)
