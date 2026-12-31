#!/usr/bin/env python3
"""V110MATHS2: AQA A-level Paper 2 (7357/2, pure and mechanics) from HOME, as a student with the question and the calculator
types it.
    tests/v110maths2test.py [-v]                     COST_SIM=path: another build
1. the parts of June 2023, June 2022 and the specimen paper (SQP) that this job fixed, and other questions of the same types:
   HOME's Question cell, the question's own words, the values as printed, then DOWN to the end of the result; the mark
   scheme's answer and method lines must all be there;
2. a question's words open the right form;
3. + off (SIM_VANILLA=1): none of it.
Prints 'passed N of M'."""
import os, re, subprocess, sys
from formwork import with_work
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
WORD = lambda w: ' '.join(LET[c] for c in w.upper())
REP = {b'\xe5\xc2': '²', b'\xe5\xc3': '³', b'\x87': '-', b'\xb9': '÷', b'\xa9': '×', b'\xe6\x47': 'θ', b'\xe6\x4f': 'π', b'\x86': '√',
       b'\x9c': '°', b'\x10': '≤', b'\x12': '≥', b'\xe5\xd1': '₁', b'\xe5\xd2': '₂', b'\x90': 'x', b'\xe5\xde': 'ₙ'}
def decode(t):
    b = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), t).encode('latin-1')
    out, i = [], 0
    while i < len(b):
        if b[i:i + 2] in REP: out.append(REP[b[i:i + 2]]); i += 2
        elif b[i:i + 1] in REP: out.append(REP[b[i:i + 1]]); i += 1
        else: out.append(chr(b[i])); i += 1
    return ''.join(out)
def run(keys, vanilla=False):
    """the text of every frame: [[(x, y, text)] per key]"""
    e = dict(os.environ)
    for k in ('SIM_VANILLA', 'SIM_APP', 'SIM_STORE', 'SIM_RAD', 'SIM_LOWER', 'SIM_THEME', 'SIM_FULL', 'SIM_BOARD'): e.pop(k, None)
    e.update(SIM_APP='os', SIM_ROWS='1', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1')
    if vanilla: e['SIM_VANILLA'] = '1'
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=240, env=e)
    segs = []
    for part in re.split(r'\n(?=KEY )', with_work(p.stderr.decode('latin-1'), lambda more: subprocess.run([SIM] + keys.split() + more, capture_output=True, timeout=240, env=e).stderr.decode('latin-1'))):
        segs.append([(int(m.group(1)), int(m.group(2)), decode(m.group(3))) for m in re.finditer(r'^(?:TEXT|MATH|FIELD) (-?\d+) (-?\d+) (.*)$', part, re.M)])
    return p.returncode, segs
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
flat = lambda s: re.sub(r'\s+', '', s)


# keys, short: "words" as letters, 'K ALPHA K, {KEY NAME}, digits; the rest by one character each
# (; EXE, _ DOWN, > RIGHT, / a fraction, ^ a power, $ the Result tab, s c t sin( cos( tan(, e e^, S SHIFT)
KEY = {}
for c, k in zip("x+-*:()^²√/>_<|;=sctelπθ.#$~!,S", "XTT PLUS MINUS MUL DIV LPAR RPAR POW SQUARE SQRT FRAC RIGHT DOWN LEFT UP EXE SHIFT_LPAR SIN COS TAN EXP SHIFT_EXP SHIFT_7 SHIFT_2 DOT TOOLS NEXTTAB BACK FORMAT COMMA SHIFT".split()): KEY[c] = k.replace('_', ' ')
def keys(s):
    o, i = [], 0
    while i < len(s):
        c = s[i]
        if c in '"{':
            j = s.index('"' if c == '"' else '}', i + 1)
            o.append(WORD(s[i + 1:j]) if c == '"' else s[i + 1:j])
            i = j + 1
            continue
        if c == "'": o.append('ALPHA ' + LET[s[i + 1].upper()]); i += 2; continue
        if c != ' ': o.append(c if c in '0123456789' else KEY[c])
        i += 1
    return ' '.join(o)

# 1. (the question, the keys, what the result must show)
Q = [
    ("Jun23 Q2 an integral from two given", "0\"given integral\";0;6;20;0;3;10;3;6;$",
     ["Integral=10", "20-10=10"]),
    ("Jun23 Q3 centre and radius", "0\"circle\";(x-5)²+('Y-13)²=16;$",
     ["(5,13)", "Radius: 4"]),
    ("Jun23 Q4a increasing, no stationary points", "0\"stationary points\";/x²_8>+4√x>;;;$",
     ["The curve has x>0 only", "no stationary points", "never 0"]),
    ("Jun23 Q4b tangent and normal", "0\"tangent and normal\";/x²_8>+4√x>;4;;$",
     ["y=2x+2", "x+2y=24"]),
    ("Jun23 Q5a arithmetic nth term", "0\"increases each day\";10,14;$",
     ["d=14-10=4", "4n+6"]),
    ("Jun23 Q5b(i) the first day over 120", "0\"minimum number of days\";10,14;___120;$",
     ["Term 28=118, term 29=122: n=29"]),
    ("Jun23 Q5b(ii) the total", "0\"total distance\";10,14;__29;$",
     ["1914"]),
    ("Jun23 Q6 log graph, 14.02% a year", "0\"percentage increase\";;2;2;2.057;1.76;16;$",
     ["a=57.54399373", "b=1.140249788", "14.02%", "469.8941086"]),
    ("Jun23 Q6c a prediction outside the data", "0\"prediction unreliable\";;9$",
     ["extrapolation"]),
    ("Jun23 Q7a composite, domain, range, inverse", "0\"domain of h\";√10-2x>;__/1_x>;;;25-/1_2x²>>;$",
     ["f(x)≥0", "x≤5", "g first, then f", "Square both sides"]),
    ("Jun23 Q7b the domain of a root on the bottom", "0\"domain of h\";/1_√10-2x>>;$",
     ["Domain: x<5", "Range: f(x)>0"]),
    ("Jun23 Q8b the least value of A", "0\"real solutions\";/1_1-cθ)>+/1_1+cθ)>='A;$",
     ["A≥2"]),
    ("Jun23 Q8c cot of an obtuse angle", "0\"trig equation\";/1_1-cθ)>+/1_1+cθ)>=16;90;180;;$",
     ["159.2951889", "-√(7)"]),
    ("Jun23 Q9b the student's mistake", "0\"mistake\";;{UP}{UP}{UP}{UP}{UP}{UP};$",
     ["valid only for |x|<1"]),
    ("Jun23 Q9c the estimate at -1/4", "0\"binomial expansion\";(1+x)^-/1_2>>;3;-/1_4>;$",
     ["1.1484375", "1.154700538"]),
    ("Jun23 Q10b a counter example", "0\"counter example\";'N+/1_'N>;;42;;8;2$",
     ["n=1", "2 is not more than 2"]),
    ("Jun23 Q10c proof by contradiction", "0\"proof by contradiction\";/'A_'B>+/'B_'A>;;42;;7;3$",
     ["a and b are different", "≤ 2ab", "But (a-b) is not 0", "This is a contradiction"]),
    ("Jun23 Q11 the tension of a hanging mass", "0\"tension in the wire\";;1.2;0;$",
     ["T=1.96 N"]),
    ("Jun23 Q12 areas above and below", "0\"velocity time graph\";0,2,4;3,0,-3;$",
     ["Displacement=0 m", "Distance=6 m"]),
    ("Jun23 Q13 u to 3u in letters", "0\"ball falls freely\";_'U;3'U;'G;$",
     ["t=2u÷g", "s=4u²÷g", "2g×s=8u²"]),
    ("Jun23 Q14 k from v at t=3", "0\"variable acceleration\";;33'Kx²-2'Kx+1;__1;_____10;3;$",
     ["18k+4=10", "c = 1"]),
    ("Jun23 Q15 a 0.65 N book pushed at 0.91", "0\"driving force friction\";_;;.4;;.91;___.65;$",
     ["0.066327 kg", "P=0.3203571429", "F = 0.4×0.65"]),
    ("Jun23 Q16 k and m from F=ma", "0\"two forces act on a particle\";_1.6;-5;'K;5'K;___3.2;12;$",
     ["k=8.8", "m=3.25 kg", "k+1.6=3.2m", "5k-5=12m"]),
    ("Jun23 Q17a a plank on two supports", "0\"uniform plank supports\";_7;_1.4;2;____4'G;$",
     ["W×1.5=4g×3.6", "Mass=9.6 kg"]),
    ("Jun23 Q17b symmetry", "0\"uniform plank supports\";_7;9.6;1.4;1.4;______;3$",
     ["R₁=4.8g N", "R₂=4.8g N", "by symmetry"]),
    ("Jun23 Q18a a speed from i and j", "0\"speed velocity vector\";_3'I+√3>'J;$",
     ["2√(3)"]),
    ("Jun23 Q18b the angle between two paths", "0\"velocity vector angle\";_3'I+√3>'J;___-3'I+√3>'J;$",
     ["Angle of the paths=60", "cos θ ="]),
    ("Jun23 Q18c where it is, how far", "0\"position vector particle\";'I;-3'I+√3>'J;_3;$",
     ["r=-8i+3√(3)j", "√(91)"]),
    ("Jun23 Q19a a train pulled at 40 degrees", "0\"toy train trailer\";;31.5;.7;.06;__2;.8;__40;$",
     ["0.6000888862", "2cos40°-.8-T=1.5×.06"]),
    ("Jun23 Q19b the string breaks", "0\"toy train trailer\";;31.5;.7;____.8;.6;___.5;$",
     ["a=-0.6363636364", "T=0.1545454545", "slows down"]),
    ("Jun23 Q19c the rod is rigid", "0\"modelling assumption about the rod\";;2$",
     ["it does not bend"]),
    ("Jun23 Q20 thrown, then caught by a dog", "0\"projectiles\";14;60;__1.8;_____.3;_.2;$",
     ["t=2.592441003 s", "R=18.14708702 m", "Catcher's a=6.340951678"]),
    ("Jun22 Q2 the gradient of sin x at pi", "0\"limit\";sx);π;$",
     ["Limit (gradient)=", "sin(a+h)=sin a cos h+cos a sin h"]),
    ("Jun22 Q4 the largest angle", "0\"largest angle\";8.7;6.1;__38;$",
     ["A=118.5890357°", "A = 118.59°"]),
    ("Jun22 Q5b two expansions, one taken from the other", "0\"binomial expansion\";(2+5x)^4>-(2-5x)^4>;$",
     ["320x+2000x³", "1000x³", "+160x-16"]),
    ("Jun22 Q5c its integral", "0\"find integral\";(2+5x)^4>-(2-5x)^4>;$",
     ["160x²", "Integrate each term"]),
    ("Jun22 Q6c no square ends in 8", "0\"proof by exhaustion\";'N²;;88;$",
     ["n=7: 49, last digit 9", "8 is never the last digit", "Proved"]),
    ("Jun22 Q8b a stretch both ways", "0\"stretch in one direction\";/1_x²>;9;$",
     ["scale factor 9 parallel to the y-axis", "Both are correct", "scale factor 3"]),
    ("Jun22 Q9 x=8y^(2/3)", "0\"log equation\";{SHIFT CATALOG}\"logab\";2>x^3>>-{SHIFT CATALOG}\"logab\";2>'Y²>=9;$",
     ["log((A)÷(B))", "8y^((2)÷(3))", "512"]),
    ("Jun22 Q10a(i) 32% more each day", "0\"increasing percent each day\";;2;5_25;32;5;$",
     ["1+(32)÷(100)=1.32", "100.1866061"]),
    ("Jun22 Q10a(ii) why not realistic", "0\"why not realistic\";;{UP}{UP}{UP}{UP}{UP}{UP}{UP}{UP}{UP}{UP};$",
     ["grows for ever", "there is a limit"]),
    ("Jun22 Q10b partial fractions, t in terms of x", "0\"differential equation\";;3{DOWN}/x(900-x)_2700>;0;25;;450;$",
     ["(3)÷(900-x)", "(3)÷(x)", "t=3ln(x)-3ln(-x+900)+3ln(35)", "3ln(35)"]),
    ("Jun22 Q14a a rod on two supports", "0\"uniform rod support\";_160;_80;;12;14;;160;$",
     ["12×9.8×66=W₂×80", "mass=(97.02)÷(9.8)=9.9 kg"]),
    ("Jun22 Q16a parallel paths: c", "0\"parallel paths\";'I-'J;10'I+'C'J;__3'I-4'J;$",
     ["c = -13", "AB = 3 times the direction"]),
    ("Jun22 Q16b not parallel", "0\"parallel paths\";-4'I+5'J;'I-'J;__3'I-4'J;$",
     ["Not parallel", "Not the same number"]),
    ("Jun22 Q17 the size of the acceleration", "0\"variable acceleration\";_e't>*c't);e't>*s't);$",
     ["√(2)e^(t)", "2e^(t)", "sin²+cos²=1"]),
    ("Jun22 Q18a two strings, 30.9% more", "0\"two strings tension\";;3.8;1.2;.6;$",
     ["T₁cos 48.59°=T₂cos 30°", "30.931% more"]),
    ("Jun22 Q18b the mass they hold", "0\"two strings tension\";;3.8;1.2;.6;___2'G;$",
     ["m=2.963961012 kg", "T₁sin 48.59°+T₂sin 30°=mg"]),
    ("Jun22 Q19b(ii) a crate as a particle", "0\"state an assumption crate\";;{UP}{UP}{UP};$",
     ["There is no air resistance", "It is a particle"]),
    ("SQP Q3b the cartesian equation", "0\"cartesian equation of a curve\";x^3>+2;x²-1;$",
     ["(x-2)²=(y+1)³"]),
    ("SQP Q4c why Newton-Raphson fails", "0\"explain why newton raphson fails\";x^3>-3x+1;___;2-1;$",
     ["f'(x)=0 here: it fails (a turning point)"]),
    ("SQP Q5b least 4, greatest 22", "0\"least value and greatest value\";3cθ)+3sθ);_4+(3cθ)+3sθ))²;$",
     ["Max=22", "Min=4", "A square is never negative"]),
    ("SQP Q7a a proof from a few cases", "0\"explain what is wrong with proof\";;{UP}{UP};$",
     ["for those cases only"]),
    ("SQP Q7b two odd numbers, two squares", "0\"prove claim consecutive odd numbers\";'A+'B;;9_;9$",
     ["a = 2n+1 and b = 2n+3", "It is 4n+4", "(n+2)² - n²", "Proved"]),
    ("SQP Q8a dy/dx collected", "0\"differentiate\";2x*c 3x)+(3x²-4)s 3x);;;$",
     ["Collect: (dy)÷(dx) = cos(3x)(9x", "(9x²-10)"]),
    ("SQP Q8b cot 3x at an inflection", "0\"differentiate\";2x*c 3x)+(3x²-4)s 3x);;;$",
     ["cot(3x)=(9x²-10)÷(6x)", "Divide by sin(3x)"]),
    ("SQP Q9a p=ln 3 or -ln 3", "0\"three consecutive terms arithmetic sequence\";;33e-'P>>;5;3e'P>>;$",
     ["a quadratic in e", "p = -ln(3)", "p = ln(3)", "-10e"]),
    ("SQP Q9b no value of q", "0\"consecutive terms geometric sequence\";;43e-'Q>>;5;3e'Q>>;$",
     ["25 = 9", "a contradiction", "No value of q"]),
    ("SQP Q11 the load that balances the rod", "0\"rod balanced on support\";_3;24;.8;_'M;0;$",
     ["Load 1 mass=21 kg", "24×9.8×0.7"]),
    ("SQP Q12a a=(v-u)/t", "0\"velocity time graph formula\";_'U;'V;_'T;$",
     ["(v-u)÷(t)", "v=u+at"]),
    ("SQP Q14d a graph with corners", "0\"explain why graph not accurate model\";;{UP};$",
     ["smooth curve"]),
    ("SQP Q15b down when 100 m across", "0\"vertical displacement parachute\";;240e-.2x>>;50(e-.2x>>-1);___0;0;_;4100;$",
     ["5ln(2)", "s=100i-48.28679514j", "c = 200", "c = 250"]),
    ("SQP Q17a the speed 3 m up", "0\"ball projected lands position vector\";_____9.81;2.5;40;__-10;__3;$",
     ["u=16 m/s", "u=8.2625 m/s", "Speed=16.29137521 m/s", "Its speed there is the speed across: 16"]),
    ("three terms: k in a geometric sequence", "0\"consecutive terms geometric sequence\";;4'K+4;'K;2'K-15;$",
     ["(k+5)(k-12) = 0", "k = 12", "Terms: 16, 12, 9", "Sum to infinity=", "64"]),
    ("sin x from 0 to 2 pi with the setting in degrees", "0\"area between\";s x);;;;$",
     ["x is in radians", "(0, π, 2π)", "Area=", "4"]),
    ("a cylinder in a hemisphere, in terms of R", "0\"maximum volume cylinder\";;___________;'R;$",
     ["(√(3)R)÷(3)", "(2√(3)πR³)÷(9)", "Negative, so this is a maximum"]),
    ("half-life 15.9: 4.27% down each time", "0\"half life\";_;3__15.9;10;$",
     ["4.266"]),
    ("both odd: a sum of squares is a multiple of 2", "0\"both odd prove multiple\";'M²+'N²;;32;;2$",
     ["m=2p+1, n=2q+1", "so it is not a multiple of 4"]),
    ("(2+3y)^4+(2-3y)^4 at least 32", "0\"prove even\";(2+3'Y)^4>+(2-3'Y)^4>;;532;$",
     ["Proved"]),
    ("a triangle's angle from its area", "0\"triangle\";5;8;____12;$",
     ["36.86989765", "143.1301024"]),
    ("the tangent parallel to a line", "0\"tangent parallel\";x²-3x+2;_'Y=x+1;$",
     ["Parallel: the same gradient", "2x-3 = 1", "(2, 0)", "y=x-2"]),
    ("the length of a tangent", "0\"length of tangent circle\";(x-1)²+('Y+2)²=9;_____(7,1);$",
     ["6"]),
    ("a line that touches a circle", "0\"touches circle\";x²+'Y²=5;_______'Y=2x+'K;$",
     ["It touches the circle", "k = -5", "k = 5"]),
    ("Factor Theorem, two letters", "0\"factor theorem\";x^3>+'Ax²+'Bx-6;x-1;x+2;$",
     ["a+b-5 = 0", "4a-2b-14 = 0", "(x-1)(x+2)(x+3)", "(-3, -2, 1)"]),
    ("a trapezium from four points", "0\"quadrilateral trapezium\";(0,0);(4,0);(3,2);(1,2);$",
     ["A trapezium"]),
    ("the fourth corner of a parallelogram", "0\"parallelogram\";(1,2,3);(2,4,1);(5,5,5);$",
     ["Not in one line", "D=c-AB=(4, 3, 7)", "Corner D=(4, 3, 7)"]),
    ("a parallelogram in 3D (7357/2 Jun18 Q14)", "0\"parallelogram\";(3,5,1);(-1,2,7);(0,7,6);(4,10,0);$",
     ["AB=DC", "so ABCD is a parallelogram", "not a rhombus"]),
    ("a stretch, a translation, a point", "0\"transformations\";x²;2;3;-6;1;(2,4);$",
     ["((8)÷(3), 9)", "Translation by (6, 0)", "18x²-72x+73"]),
    # the question types that lose most marks: their example parts, from other papers
    ("7357/2 Nov20 Q18a the friction from a pulley's acceleration", "0\"pulley slope friction\";;___;.2;2;543*9.8/625>;______{SHIFT TAN}7/24>);$",
     ["(17)÷(100)", "T=2.57152 N"]),
    ("7356/1 Nov20 Q15b back at O", "0\"displacement acceleration\";;__;4-3x²;__0;____;239;2;$",
     ["c = 35", "t=4.060787608 s"]),
    ("7357/2 Jun19 Q16a the greatest speed of a runner", "0\"maximum velocity\";;_;11.71-11.68e-0.9x>-0.03e0.3x>;$!",
     ["t=5.885873469 s", "v=11.47615898", "so v is greatest"]),
    ("7357/1 Jun22 Q13a a letter in the curve", "0\"implicit\";x²+'Y²='A√x>-'Y;16;0;$",
     ["-4a+256 = 0", "a = 64"]),
    ("a curve with a letter: dy/dx, and what to type", "0\"implicit\";x²+'Y²='Kx;;;$",
     ["(k-2x)÷(2y)", "The curve has the letter k"]),
    ("7356/1 Jun18 Q7 a prime's fourth power ends in 1", "0\"final digit\";'N^4>;;{UP};1;;6$",
     ["So a prime greater than 5 ends in 1, 3, 7 or 9", "n=7: 2401, last digit 1", "so it always ends in 1", "Proved"]),
    ("not every fourth power ends in 1", "0\"final digit\";'N^4>;;{UP};1;$",
     ["Not true: n ends in 0"]),
    ("7357/2 Jun24 Q9a(ii) the common ratio", "0\"form a geometric sequence\";;41/2>;3x/4>;9x²/8>;$",
     ["Common ratio r = ((3x)÷(4))÷((1)÷(2)) = (3x)÷(2)"]),
    ("a common difference with a letter", "0\"arithmetic consecutive terms\";;3'K;2'K;3'K;$",
     ["Common difference d = (2k) - (k) = k"]),
]
# 2. (a question's words, the form they open)
WORDS = [
    ("set size of largest angle", "Triangle"),
    ("minimum number of days", "Arithmetic Series"),
    ("tension in the wire", "Connected Particles"),
    ("toy train trailer", "Connected Particles"),
    ("uniform plank supports", "Moments"),
    ("ball projected lands", "Projectile"),
    ("ball falls freely", "Constant Acceleration"),
    ("two forces act on a particle", "Forces: F=ma"),
    ("velocity time graph", "Velocity-Time Graph"),
    ("position vector acceleration", "Motion with i and j"),
    ("prediction unreliable", "Assumptions, Comments"),
    ("counter example", "Proof"),
    ("real solutions", "Discriminant"),
    ("factor theorem", "Factor Theorem"),
    ("two strings tension", "Two Strings"),
    ("log equation", "Log Equation"),
    ("parallel paths", "Points and Shapes"),
    ("parallelogram", "Points and Shapes"),
    ("last digit", "Proof"),
    ("increasing percent each day", "Exponential Model"),
    ("differentiate", "Stationary Points"),
    ("newton raphson fails", "Locate a Root"),
    ("cartesian equation", "Parametric Curve"),
    ("three consecutive terms", "Sequence"),
    ("stretch in one direction", "Transformations"),
    ("given integral", "Given Integrals"),
    ("domain of h", "Function f(x)"),
    ("consecutive odd numbers", "Proof"),
    ("final digit", "Proof"),
    ("largest rectangle circle", "Largest or Smallest"),
]
jobs = {}
for n, k, w in Q: jobs[n] = (keys(k) + ' DOWN' * 50 + ' EXE' + ' DOWN' * 60, False)       # (EXE: its Working)
for q, f in WORDS: jobs['open ' + q] = (keys('0"%s";' % q), False)
jobs['refuse'] = (keys('0"position vector velocity";_3x*\'I+2\'J;$'), False)
jobs['vanilla'] = ('0', True)
with ThreadPoolExecutor(os.cpu_count() or 4) as ex: R = dict(zip(jobs, ex.map(lambda j: run(*j), jobs.values())))
for n, k, want in Q:
    rc, segs = R[n]
    seen = flat(' '.join(t for s in segs[len(keys(k).split()) - 1:] for x, y, t in s))
    miss = [w for w in want if flat(w) not in seen]
    check(n, rc == 0 and not miss, 'not shown: %r' % miss)
for q, f in WORDS:
    got = [t for x, y, t in R['open ' + q][1][-1] if y < 60]
    check('words: ' + q, any(t.strip() == f for t in got), got)
got = ' '.join(t for x, y, t in R['refuse'][1][-1])
check('a velocity that changes with t: which form to use', 'Variable' in got, got)
got = ' '.join(t for x, y, t in R['vanilla'][1][-1])
check('+ off: no Question cell', 'Question' not in got, got)
print('passed %d of %d' % (passed, total))
