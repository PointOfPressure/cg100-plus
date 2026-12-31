#!/usr/bin/env python3
"""V200AQAFM: AQA A-level Further Maths (7367): 30 everyday questions from HOME by the keys a student presses, each with its key count, and a sum
for each method that job added or put right.
    tests/v200aqafmtest.py [-v]                        COST_SIM=path: another build
1. the 30 tasks (own numbers; tests/v200aqafm_check.py works every answer out with SymPy and mpmath): the words typed at HOME put the right
   tool first, the page says the answer, and the keys are no more than KEYS says. A change that makes one longer fails here;
2. the methods: the same, without the count;
3. A-level Maths stays first: its own words open the tools they opened, and the Further types come after them;
4. what a rough table, a slope of 0 and a letter for the rate do; + off: none of it.
Prints 'passed N of M' and the keys of the 30 tasks together."""
from said import Said
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
WORD = lambda w: ' '.join(LET[c] for c in w.upper())
# one character a key: i the complex i, [word] the Catalog's row for that word; ; EXE, _ DOWN, > RIGHT, / the fraction, $ the next tab, 'A ALPHA A, {..} a key by its name
K = dict(zip("x+-*:()^²√/>_<|;=sctelπθ.#$~!,S", [k.replace('_', ' ') for k in "XTT PLUS MINUS MUL DIV LPAR RPAR POW SQUARE SQRT FRAC RIGHT DOWN LEFT UP EXE SHIFT_LPAR SIN COS TAN EXP SHIFT_EXP SHIFT_7 SHIFT_2 DOT TOOLS NEXTTAB BACK FORMAT COMMA SHIFT".split()]))
REP = {b'\xe5\xc2': '²', b'\xe5\xc3': '³', b'\x87': '-', b'\xb9': '÷', b'\xa9': '×', b'\xe6\x47': 'θ', b'\xe6\x4f': 'π', b'\x86': '√',
       b'\x9c': '°', b'\x10': '≤', b'\x12': '≥', b'\xe5\xd1': '₁', b'\xe5\xc4': '⁴', b'\xe5\xc5': '⁵', b'\xe5\xc6': '⁶', b'\xe5\xca': '⁻¹', b'\x7f\x50': 'i', b'\xe6\x4a': 'λ', b'\xe6\x4b': 'μ', b'\xe6\x56': 'χ', b'\xe6\x58': 'ω', b'\xe6\x51': 'σ', b'\xe6\xbb': '∫', b'\xe5\xd2': '₂', b'\x90': 'x', b'\xe5\xde': 'ₙ', b'\xe6\xb1': '≈'}
def decode(t):
    b = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), t).encode('latin-1')
    out, i = [], 0
    while i < len(b):
        if b[i:i + 2] in REP: out.append(REP[b[i:i + 2]]); i += 2
        elif b[i:i + 1] in REP: out.append(REP[b[i:i + 1]]); i += 1
        else: out.append(chr(b[i])); i += 1
    return ''.join(out)
def keys(s):
    o, i = [], 0
    while i < len(s):
        c = s[i]
        if c == '"': j = s.index('"', i + 1); o.append(WORD(s[i + 1:j])); i = j + 1; continue
        if c == '[': j = s.index(']', i); o.append('SHIFT CATALOG ' + WORD(s[i + 1:j]) + ' EXE'); i = j + 1; continue
        if c == "'": o.append('ALPHA ' + LET[s[i + 1].upper()]); i += 2; continue
        if c == 'i': o.append('SHIFT 9'); i += 1; continue
        if c == '{': j = s.index('}', i); o.append(s[i + 1:j]); i = j + 1; continue
        o.append(c if c in '0123456789' else K[c])
        i += 1
    return ' '.join(o)
def run(k, vanilla=False):
    """the text of every frame, a string a key"""
    e = {a: b for a, b in os.environ.items() if not a.startswith('SIM_') or a == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_ROWS='1', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_SLOW='1')
    if vanilla: e['SIM_VANILLA'] = '1'
    p = subprocess.run([SIM] + k.split(), capture_output=True, timeout=240, env=e)
    out = []
    for part in re.split(r'\n(?=KEY )', p.stderr.decode('latin-1')):
        out.append(' | '.join(decode(m) for m in re.findall(r'^(?:TEXT|MATH|FIELD) -?\d+ -?\d+ (.*)$', part, re.M)))
    return p.returncode, out
flat = lambda s: re.sub(r'[\s|]+', '', s)
RAW = re.compile('[\x01-\x06]')         # a template's own codes drawn as letters (h/3 came out as "fhp3n")
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
def seen(k, downs=14, vanilla=False):
    rc, f = run(keys(k) + ' DOWN' * downs, vanilla)
    return rc, flat(' | '.join(f[-downs - 1:]))


# 1. (the task, the words typed at HOME, the keys after EXE on the first row, KEYS: all of them, what the page must say)
TASKS = [
    ('cubic with a complex root', 'roots complex', '\'Z^3>-7\'Z²+17\'Z-15=0;2+i;$', 43, ['(z²-4z+5)(z-3)', 'z=3']),
    ('equation with new roots', 'roots polynomial', 'x^3>-2x²+5x-7=0;;\'A+2;$', 42, ['w³-8w²+25w-33=0']),
    ('induction: divisible', 'induction divisible', '5^\'N>+3;4;$', 32, ['which is divisible by 4', 'it is true for all n≥1']),
    ('induction: a matrix', 'induction matrix', '3,-4;1,-1;;1+2\'N,-4\'N;\'N,1-2\'N;$', 50, ['[[2k+3,-4k-4][k+1,-2k-1]]', 'it is true for all n≥1']),
    ('factorise a determinant', 'factorise determinant', '1,1,1;\'A,\'B,\'C;\'A²,\'B²,\'C²;$', 51, ['det=(a-b)(b-c)(c-a)']),
    ('eigenvalues and eigenvectors', 'eigenvalues', '5,2;2,2;$', 22, ['λ=1', 'λ=6', '[[1][-2]]', '[[2][1]]']),
    ('invariant lines', 'invariant line', '4,1;2,3;$', 25, ['Invariant line y=-2x', 'Invariant line y=x']),
    ('a point and a plane', 'distance point plane', '3,1,-2;;;;;2x-\'Y+2\'Z=10;$', 48, ['(|-9|)÷(3)=3', '(5, 0, 0)']),
    ('shortest distance, two lines', 'shortest distance lines', ';;;(1,2,0)+\'T(1,0,1);(0,1,3)+\'T(2,1,0);$', 65, ['(√(6))÷(3)']),
    ('area in a polar curve', 'area polar curve', '3+2cθ);$', 27, ['Area=11π']),
    ('mean value', 'mean value function', ';_;sx);0;π;$', 34, ['(2)÷(π)']),
    ('improper integral', 'improper integral', '_/1_√x>>;0;9;$', 33, ['Improper', 'Integral=6']),
    ('arc length', 'arc length curve', '__/2x^/3_2>>_3>;0;3;$', 39, ['(14)÷(3)']),
    ('reduction formula', 'reduction formula', 'x^\'N>ex>;0;1;3;$', 35, ['6-2e']),
    ('a limit', 'limit function', '_/1-c3x)_x²>;0;$', 32, ['(9)÷(2)']),
    ('an inequality with a fraction', 'inequality rational', '/x+1_x-2>;_3;$', 35, ['x<2 or x>(7)÷(2)']),
    ('a rational function', 'range rational function', '/x²+3_x+1>;$', 37, ['x=-1', 'y=x-1', 'y≤-6 or y≥2']),
    ('second-order equation', 'second order differential', '_1;4;3;6x;$', 38, ['y=2x+(a)÷(e^(x))+(b)÷(e^(3x))-(8)÷(3)']),
    ('integrating factor', 'integrating factor', '___/2_x>;x^3>;1;2;$', 39, ['Factor=x²', '(x⁶+11)÷(6x²)']),
    ('damped motion', 'damping', '1;13;4;;3;0;$', 22, ['(2sin(3t)+3cos(3t))÷(e^(2t))', 'Light damping']),
    ('de Moivre', 'de moivre', 'c4θ);$', 18, ['8cos(θ)⁴-8cos(θ)²+1']),
    ('method of differences', 'method of differences', '/1_\'R(\'R+1)>;1;;$', 40, ['(n)÷(n+1)']),
    ('a collision', 'coefficient restitution', '2;3;5;-1;;;.5;$', 40, ['vA=-0.4', 'vB=2.6', '16.2']),
    ('an elastic string', 'elastic string', '40;2;3;$', 24, ['Extension=1.47', '21.609']),
    ('conical pendulum', 'conical pendulum', '_2;1.5;30;$', 29, ['22.63213', '2.7466']),
    ('vertical circle', 'vertical circle', '_.5;2;__9;60;$', 31, ['v=7.8358', 'R=17.8']),
    ('Type I and II errors', 'type error', '_5;;_;5;___8;$', 26, ['0.031828', '0.71662']),
    ('exponential distribution', 'exponential distribution', '_4;;;6;$', 34, ['P(X>6)=0.22313']),
    ('confidence interval, t', 'confidence interval', '__10;52;4;$', 32, ['49.139<μ<54.861']),
    ('chi-squared, Yates', 'chi squared', '20,30;40,10;____5;$', 32, ['16.667', '15.042', 'Reject H0']),
]
# 2. (the method, the words, the keys, what the page must say)
METHODS = [
    ('the least n for a sum', 'method of differences', '/1_\'R(\'R+1)>;1;;.99;$', ['Least n=100']),
    ('volume about the y-axis from y=x²', 'volume of revolution', ';____;x²;0;4;$', ['Volume=8π', 'x=√(y)']),
    ('a stretched string let go on a rough table', 'elastic rough', '45;1.5;.5;1;__;____;_____0;_2;___.2;$', ['Elastic energy=15', '0.49', 'v=6.560487']),
    ('pulled along a rough table by a string', 'elastic rough', '30;2;3;___;_____;_______2.5;2;40;_.2;$', ['Friction=5.88', 'Greatest speed=5.0863', 'v there=3.1817']),
    ('two spheres that join', 'coalesce', '2;3;;___;(4,1);(-1,6);$', ['v=i+4j', 'Energy lost=30']),
    ('two equations in z and w', 'simultaneous complex', '\'Z+2\'W=7+4i;;2\'Z-\'W=4-7i;$', ['3-2i', '2+3i']),
    ('an equation in z and z*', 'simultaneous complex', '2\'Z+3[conj]\'Z)=9+4i;$', ['(9-20i)÷(5)']),
    ('cot 3θ from the Catalog', 'cot theta', '[cot]3θ);$', ['(cot³θ-3cotθ)÷(3cot²θ-1)']),
    ('cos 3θ = 1/2 solved with de Moivre', 'de moivre', 'c3θ)=/1_2>;$', ['8c³-6c-1=0', 'cos(π)÷(9)=0.93969', 'cos(7π)÷(9)=-0.76604', 'cos(13π)÷(9)=-0.17364']),
    ('the image of a line', 'image line', '\'Y=3x+1;__2,1;1,3;$', ['y=2x+1']),
    ('given X > 2', 'expectation', '1,2,3,4;.1,.2,.3,.4;____4;4;2;$', ['(4)÷(7)']),
    ('a plane through three points', 'plane through points', '1,0,2;2,1,0;_____0,3,1;$', ['5x+3y+4z=13', '(5√(2))÷(2)', '60.5037915']),
    ('a point reflected in a plane', 'reflect plane', '3,1,-2;____2x-\'Y+2\'Z=10;$', ['Image(7,-1,2)']),
    ('a letter from the angle of a line and a plane', 'angle line plane', '___(1,0,2)+\'T(1,1,\'A);_0x+\'Y=2;__/1_2>;$', ['a=√(2)', 'a=-√(2)']),
    ('parallel planes: the distance between them', 'plane points', '_____2x-\'Y+2\'Z=3;2x-\'Y+2\'Z=15;$', ['Parallel planes', '=4']),
    ('matrices with letters that commute', 'solve matrix', '\'A,2;1,3;;3,\'B;2,5;$', ['Commute when', '-b+4=0', '-2a+4=0']),
    ('Mx = N solved with the inverse', 'matrix equation', '2,1;5,3;;4;11;$', ['M⁻¹=[[3,-1][-5,2]]', '[[1][2]]']),
    ('|z| and arg z on a circle', 'loci', '[Abs]\'Z-4>=2;$', ['Greatest|z|=6', 'Least|z|=2', '(π)÷(6)']),
    ('a region: least and greatest |z|', 'greatest z', '[Abs]\'Z-4>[less than or equal][Abs]\'Z-4i>;[Abs]\'Z-2>[less than or equal]2;$', ['Liney=x', 'Greatest|z|=4', '2+2i']),
    ('a polar curve in x and y', 'polar cartesian', '/6_1+cθ)>;$', ['12x+y²-36=0', 'Aparabola']),
    ('two equations in dx/dt and dy/dt with constants', 'species', '3x-4\'Y+5;2x-3\'Y+4;2;1;$', ['4e^(t)-3e^(-t)+1', '2e^(t)-3e^(-t)+2']),
    ('the general term of a Maclaurin series', 'general term maclaurin', 'e/x_2>>;$', ['(((x)÷(2))^(r))÷(r!)']),
    ('sech: its facts and a value', 'sech', ';___;l3);$', ['-sechxtanhx', 'Value=(3)÷(5)']),
    ('sech typed in an equation', 'solve hyperbolic', '[sech]x)=/3_5>;$', ['ln(3)']),
    ('a tangent to an ellipse', 'ellipse', 'x²/25>+\'Y²/9>=1;\'Y=x+\'C;$', ['c=√(34)', 'c=-√(34)']),
    ('asymptotes of a hyperbola', 'hyperbola', 'x²/9>-\'Y²/4>=1;$', ['y=(2x)÷(3)', '2x-3y=0']),
    ('Simpson\'s rule', 'simpson', '_√1+x^3>>;0;2;4;$', ['3.239611346']),
    ('Simpson\'s rule from a table', 'simpson', '__0;2;__1,2.5,4,3,1;$', ['5.333333']),
    ('the mid-ordinate rule: too small', 'ordinate', ';_;√1+x^3>>;0;2;4;$', ['3.220226', 'under-estimate']),
    ('Euler\'s method', 'euler method', '_x+\'Y²;1;.5;.1;1.2;$', ['0.7740625']),
    ('Euler, then the mid-point formula', 'euler method', ';_;x+\'Y²;1;.5;.1;1.2;$', ['0.798125']),
    ('area of a surface of revolution', 'surface area revolution', ';_;_x^3>;0;1;$', ['(10√(10)π-π)÷(27)']),
    ('a reduction formula for a power of cos', 'reduction formula', 'cx)^\'N>;0;/π_2>;4;$', ['(3π)÷(16)', '(n-1)÷(n)']),
    ('a power of a matrix from its eigenvalues', 'eigenvalues', '5,2;2,2;;;;;;;;;\'N;$', ['(4×6^(n))÷(5)+(1)÷(5)']),
    ('the matrix of a rotation about the z-axis', 'matrix rotation', ';__________;90;$', ['[[0,-1,0][1,0,0][0,0,1]]']),
    ('a mass between two strings', 'two springs', '.5;___.1;_20;.5;30;.6;2;$', ['0.638', '0.262', 'Period=(π)÷(5)']),
    ('simple harmonic motion: greatest speed', 'damping', '2;50;;;.4;0;$', ['Greatest speed=2', 'Amplitude=(2)÷(5)']),
    ('uniform on 1 to n: mean and variance proved', 'uniform distribution', ';_;1;\'n;$', ['((n+1)(2n+1))÷(6)', '(n²-1)÷(12)']),
    ('rectangular on a to b: proved', 'rectangular distribution', '_\'a;\'b;$', ['(a+b)÷(2)', '((b-a)²)÷(12)']),
    ('exponential with a letter: proved', 'exponential distribution', '\'k;$', ['Mean=1÷λ', 'Variance=1÷λ²']),
    ('a cumulative distribution function', 'cumulative distribution function', ';_;/x²_16>;0;4;$', ['f(x)=(x)÷(8)', '2√(2)', '(8)÷(3)']),
    ('part discrete, part continuous', 'part discrete', '_/x_25>;0;5;______2;5;x²;___0,5;.3,.2;$', ['E(X)=(8)÷(3)', '(149)÷(36)', 'Median=3.1623', '(45)÷(4)', 'P=0.62', 'Without ends=0.42']),
    ('part discrete: the letter from a total of 1', 'part discrete', '_\'Kx;0;2;____________0,2;/1_4>,\'K;$', ['k=(1)÷(4)', 'E(X)=(7)÷(6)', '(23)÷(36)', 'Median=1.4142']),
    ('the derivative of sin⁻¹ proved', 'arcosh', ';_________;$', ['Differentiate by x: cos y', 'cos²y=1-sin²y=1-x²', '(1)÷(√(1-x²))']),
    ('cos⁻¹ at an exact value', 'arcosh', ';__________;/1_2>;$', ['Value=(π)÷(3)', '-(1)÷(√(1-x²))']),
    ('sinh⁻¹ as a logarithm, proved', 'arcosh', ';______;$', ['x=sinhy=(e^y-e^(-y))÷(2)', 'y=ln(x+√(x²+1))']),
    ('E of 18 over x cubed, for a table', 'expectation', '1,2,3;.2,.3,.5;_18x^-3>;$', ['E(Y)=(553)÷(120)']),
    ('E of 18 over x cubed, for a pdf', 'probability density', '_/x_12>;1;5;________18x^-3>;$', ['E=(6)÷(5)', '(31)÷(9)']),
    ('work done by a force in x', 'work variable force', "2;6x+2;_0;0;__4;$", ['xthen=2m', 'vthen=4m/s', 'Workdone=16J']),
    ('a force in t, until a time', 'work variable force', "2;6't;_1;0;____2;$", ['vthen=7m/s', 'xthen=6m']),
    ('Type II error, a Normal mean', 'type error', ';__;50;;_;5;_25;10;54;$', ['0.36124', '0.63876']),
    ('Type II error, a proportion', 'type error', ';_;.3;;_;5;_20;_.5;$', ['0.04796', '0.4119']),
    ('roots of unity, both ranges of θ', 'roots unity', '\'Z^5>=32;$', ['z=2e^(i(2π)÷(5))', '(8π)÷(5)']),
]
# 3. an A-level question's words: the first row, as before the Further types came
ALEVEL = [('area under curve', 'Area Between'), ('binomial distribution', 'Binomial'), ('differential equation', 'Differential Equation'),
          ('limits', None), ('partial fractions', 'Partial Fractions'), ('trapezium rule', 'Trapezium Rule'), ('hypothesis test', 'Hypothesis'),
          ('arc length', 'Arc and Sector'), ('newton raphson', 'Newton'), ('conic', 'Conic')]
if __name__ == '__main__':
    with ThreadPoolExecutor(12) as ex:
        a = list(ex.map(lambda t: seen('0"%s";%s' % (t[1], t[2]), 40), TASKS))
        b = list(ex.map(lambda t: seen('0"%s";%s' % (t[1], t[2]), 40), METHODS))
        top = list(ex.map(lambda w: run('0 ' + WORD(w[0]))[1][-1], ALEVEL))
    all_keys = 0
    for (name, w, k, n, want), (rc, s) in zip(TASKS, a):
        c = len(keys('0"%s";%s' % (w, k)).split())
        all_keys += c
        check('%s: the answer' % name, rc == 0 and all(flat(x) in Said(s) for x in want), ([x for x in want if flat(x) not in Said(s)], s[:300]))
        check('%s: %d keys, no more than %d' % (name, c, n), c <= n)
    for (name, w, k, want), (rc, s) in zip(METHODS, b):
        check(name, rc == 0 and all(flat(x) in Said(s) for x in want), ([x for x in want if flat(x) not in Said(s)], s[:300]))
    for t, (rc, s) in list(zip(TASKS, a)) + list(zip(METHODS, b)):
        check('%s: no template code drawn as a letter' % t[0], not RAW.search(s), s[:100])
    for (w, first), s in zip(ALEVEL, top):
        rows = [x for x in s.split(' | ') if x and not x.startswith('Question')]
        i = next((i for i, x in enumerate(rows) if x.startswith('Further:')), 99)
        check('%s: A-level first' % w, i > 0 and (not first or any(first in x for x in rows[:2])), rows[:4])
    # 4.
    rc, s = seen('0"exponential distribution";\'k;___2;$', 10)
    check('a letter for the rate and a value to find P for: asks for the number', rc == 0 and 'Mean=1' not in s, s[:200])
    rc, f = run('HOME CATALOG ' + WORD('eigenvalues'), True)
    check('+ off: no search at HOME', rc == 0 and 'Eigenvalues' not in f[-1], f[-1][:100])
    print('keys for the %d tasks: %d' % (len(TASKS), all_keys))
    print('passed %d of %d' % (passed, total))
    sys.exit(passed != total)
