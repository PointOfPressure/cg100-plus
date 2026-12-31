#!/usr/bin/env python3
"""V110MATHS1: AQA A-level Paper 1 (7357/1, pure) from HOME, as a student with the question and the calculator types it.
    tests/v110maths1test.py [-v]                     COST_SIM=path: another build
1. the parts of June 2018 and of AQA's practice set 2 Paper 1 (PP2) that this job fixed: the keys as they were pressed
   (HOME, the question's own words in the search, the values as printed), then DOWN to the end of the result; the
   mark scheme's answer and method lines must all be there;
2. a question's words find the right row first, from HOME and in Solve a Question;
3. an empty search shows the symbols a question prints; Solve a Question's index words open their type;
4. + off (SIM_VANILLA=1): none of it.
Prints 'passed N of M'."""
import os, re, subprocess, sys
from formwork import with_work
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from said import plain
import searchlist as SL
from qnames import full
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
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_SLOW='1')      # (V200HOLD: SLOW: every row's words are logged)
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
flat = plain

# 1. (the question, the keys, what the result must show)
Q = [
    ("Jun18 Q3 period of sin(n pi/2)",
     'SHIFT CATALOG 4 SQUARE 6 COS 9 POW COS SQRT DOT MUL SQUARE 5 1 SQUARE 8 SQRT SQUARE EXE UP EXE EXE EXE DOWN SIN ALPHA 8 SHIFT 7 FRAC 2 EXE DOWN EXE',
     ["Period 4"]),
    ("Jun18 Q5b xy+ax+by=c",
     'SHIFT CATALOG SQRT XTT 6 DIV SQUARE MUL COS XTT 8 DOT SQUARE 5 1 XTT DIV COS 9 8 EXE 4 MUL 2 POW MINUS ALPHA DIV RIGHT PLUS 3 EXE 3 MUL 2 POW ALPHA DIV RIGHT MINUS 5 EXE NEXTTAB TOOLS EXE',
     ["(x-3)(y+5) = 12"]),
    ("Jun18 Q5b the answer",
     'SHIFT CATALOG SQRT XTT 6 DIV SQUARE MUL COS XTT 8 DOT SQUARE 5 1 XTT DIV COS 9 8 EXE 4 MUL 2 POW MINUS ALPHA DIV RIGHT PLUS 3 EXE 3 MUL 2 POW ALPHA DIV RIGHT MINUS 5 EXE NEXTTAB',
     ["5x+xy-3y=27"]),
    ("Jun18 Q6b x cubed inside the bracket",
     '0 XTT MUL SQRT SQUARE 8 POW COS 8 COMMA DOT 4 9 3 SQUARE 6 MUL EXE FRAC 1 DOWN SQRT 4 MINUS XTT POW 3 RIGHT RIGHT RIGHT EXE 3 EXE DOWN DOWN DOWN EXE',
     ["Valid for", "Let u = -x³"]),
    ("Jun18 Q6c the integral from the expansion, Q6d(i) too small",
     '0 XTT MUL SQRT SQUARE 8 POW COS 8 COMMA DOT 4 9 3 SQUARE 6 MUL EXE FRAC 1 DOWN SQRT 4 MINUS XTT POW 3 RIGHT RIGHT RIGHT EXE 3 EXE DOWN 0 EXE 1 EXE EXE',
     ["0.5172991071", "Every term left out is positive", "underestimate"]),
    ("Jun18 Q6d(ii) x=-2 is outside",
     '0 XTT MUL SQRT SQUARE 8 POW COS 8 COMMA DOT 4 9 3 SQUARE 6 MUL EXE FRAC 1 DOWN SQRT 4 MINUS XTT POW 3 RIGHT RIGHT RIGHT EXE 3 EXE DOWN MINUS 2 EXE 0 EXE EXE',
     ["Not valid"]),
    ("Jun18 Q7 right angle, diameter, D outside",
     '0 COS 8 MUL COS POW SQUARE DOT DIV SIN SQUARE DOT SQRT COS 6 SQRT RPAR SQUARE EXE DOWN DOWN DOWN LPAR 8 COMMA 1 7 RPAR EXE LPAR 1 5 COMMA 1 0 RPAR EXE LPAR MINUS 2 COMMA MINUS 7 RPAR EXE LPAR MINUS 8 COMMA MINUS 2 RPAR EXE NEXTTAB',
     ["AC is a diameter", "98 + 578 = 676", "So angle ABC = 90", "170", "169", "So the point is outside the circle"]),
    ("Jun18 Q8c percentage error",
     '0 4 SQUARE 6 SQRT SQUARE 8 DIV XTT COMMA SQUARE DOT SQUARE 6 6 9 6 EXE 2 DOT 0 0 2 6 5 EXE 1 DOT 8 9 5 4 9 EXE DOWN EXE',
     ["5.653419432", "too big"]),
    ("Jun18 Q9a S36=(S6) squared",
     '0 XTT 6 COS DIV SIN 7 SQUARE DIV COS SQRT DOT MUL SQUARE 5 1 SQUARE 8 SQRT SQUARE EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN ALPHA MUL 6 SQUARE EXE 3 6 EXE DOWN DOWN EXE',
     ["4a+70d=4a²+20ad+25d²"]),
    ("Jun18 Q9b smallest a",
     '0 XTT 6 COS DIV SIN 7 SQUARE DIV COS SQRT DOT MUL SQUARE 5 1 SQUARE 8 SQRT SQUARE EXE DOWN DOWN DOWN DOWN DOWN DOWN 6 EXE 2 5 EXE ALPHA MUL 6 SQUARE EXE 3 6 EXE DOWN DOWN EXE',
     ["Smallest a=-55", "a=-5 with d=6"]),
    ("Jun18 Q10b a clock time, Q10c a limit of the model",
     '0 7 9 POW SQUARE RPAR EXE DOWN DOWN DOWN 0 EXE 4 0 0 EXE 5 DOT 7 EXE 2 0 0 EXE DOWN DOWN 4 EXE 2 8 0 EXE DOWN DOWN EXE',
     ["2.933067085", "2 h 56 min", "Limits of the model"]),
    ("Jun18 Q11a(i) rearranged to the iteration",
     '0 MUL SIN 9 3 DOT DIV SIN XTT DIV EXE 1 0 PLUS 1 0 0 LPAR ALPHA DIV FRAC 3 0 RIGHT RPAR POW 3 RIGHT MINUS 5 0 LPAR ALPHA DIV FRAC 3 0 RIGHT RPAR POW 4 RIGHT SHIFT LPAR 0 EXE ALPHA DIV SHIFT LPAR SHIFT SQRT 3 RIGHT 6 0 ALPHA DIV SQUARE PLUS FRAC 1 6 2 0 0 0 DOWN ALPHA DIV RIGHT RIGHT EXE EXE',
     ["Shown", "Isolate:", "Divide by", "Cube root:", "As required"]),
    ("Jun18 Q11a(ii) the iteration, g(x) alone",
     'SHIFT CATALOG COS DIV SQUARE 6 XTT DIV COS 2 SQUARE EXE DOWN DOWN DOWN EXE DOWN EXE SHIFT SQRT 3 RIGHT 6 0 XTT SQUARE PLUS FRAC 1 6 2 0 0 0 DOWN XTT RIGHT EXE EXE DOWN EXE 3 8 EXE DOWN DOWN EXE',
     ["44.96345311", "49.98741724"]),
    ("Jun18 Q13 the largest rectangle in a circle",
     '0 RPAR XTT 6 COMMA SQUARE DOT XTT MUL DOT 4 9 MUL MUL COS FRAC RPAR SQUARE EXE DOWN 4 EXE DOWN DOWN EXE',
     ["Max area=32", "Negative, so this is a maximum"]),
    ("Jun18 Q14d sin(A-B) from sin(A+B)",
     '0 MUL SIN 9 3 DOT DIV SIN XTT DIV EXE SIN ALPHA XTT MINUS ALPHA FRAC RPAR EXE SIN ALPHA XTT RPAR COS ALPHA FRAC RPAR MINUS COS ALPHA XTT RPAR SIN ALPHA FRAC RPAR EXE EXE',
     ["Put -B for B:", "cos(-B) = cos B, sin(-B) = -sin B", "As required"]),
    ("Jun18 Q15 first principles, a stationary point",
     '0 COMMA 6 XTT POW COS SQUARE 8 DIV DOT 9 EXP DOT DIV SIN SQUARE DOT RPAR COS 8 SQUARE DOT XTT FRAC DOWN EXE XTT POW 3 RIGHT MINUS 4 8 XTT EXE MINUS 4 EXE EXE',
     ["h²-12h", "A is stationary", "so A is a stationary point"]),
    ("PP2 Q1 R sin(x+a)",
     '0 6 DOT MUL COS 8 EXE 1 2 SIN XTT RPAR MINUS 5 COS XTT RPAR EXE DOWN DOWN DOWN EXE',
     ["13sin(x-22.6198", "Max=13"]),
    ("PP2 Q4 p and q from three terms, the limit",
     'SHIFT CATALOG MUL SQUARE 5 1 SQUARE 8 SQRT SQUARE DOT POW SQUARE EXP COS 8 SQUARE POW EXE DOWN DOWN DOWN 6 0 0 EXE 5 0 0 EXE DOWN 3 5 6 EXE DOWN EXE',
     ["(680, 420)", "p=-1.8, q=1580", "p=0.8, q=20", "600p+q = 500", "100p²+100p-144 = 0", "no limit", "L=100: the terms decrease to it"]),
    ("PP2 Q5b curve and line",
     '0 XTT 6 SQUARE XTT DOT 9 EXP DOT 6 SQUARE COMMA COS 9 8 EXE XTT SQUARE MINUS 8 XTT PLUS 1 2 EXE EXE DOWN EXE 1 2 MINUS 2 XTT EXE DOWN DOWN EXE',
     ["Top - bottom:", "Area = 36"]),
    ("PP2 Q6 geometric from two terms, the sum from n=5",
     '0 COMMA SQUARE 9 7 SQUARE DIV 6 COS SQRT EXE DOWN 5 EXE DOWN DOWN 2 EXE 1 6 EXE DOWN DOWN 4 EXE 8 EXE EXE',
     ["All terms positive:", "ar=16", "Divide: r", "Sum to infinity:", "Sum from n=5:"]),
    ("PP2 Q8 proof by contradiction",
     'SHIFT CATALOG SQRT 9 8 DIV 6 XTT POW COS SQRT DIV COS 9 8 EXE XTT PLUS 1 FRAC XTT RIGHT EXE EXE DOWN DOWN DOWN DOWN EXE 2 EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE EXE DOWN DOWN EXE NEXTTAB',
     ["Proved", "Proof by contradiction", "Multiply by x (positive):", "(x-1)²<0", "But a square is never negative:", "This is a contradiction"]),
    ("PP2 Q9 y=c+Ae^(-kx)",
     '0 7 9 POW SQUARE RPAR EXE EXE DOWN DOWN DOWN EXE DOWN DOWN 0 EXE 1 0 0 EXE 1 5 EXE 4 5 EXE DOWN DOWN DOWN 6 0 EXE 2 1 EXE DOWN EXE',
     ["A=79", "k=0.07942626814", "8.887314271", "6.112685729", "What 21 means"]),
    ("PP2 Q10 arithmetic from its sum",
     'SHIFT CATALOG 4 6 9 2 SQUARE DOT MUL SQUARE 5 1 SQUARE 8 SQRT SQUARE DOT XTT 6 COS DIV SIN 7 SQUARE DIV COS SQRT EXE EXE DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN ALPHA 8 SQUARE PLUS 2 ALPHA 8 EXE EXE',
     ["2n+1", "Arithmetic", "The same for every n: arithmetic", "not the difference between two terms"]),
    ("PP2 Q11a a circle from its parametric equations",
     'SHIFT CATALOG SQRT XTT 6 DIV SQUARE MUL COS XTT 8 DOT SQUARE 5 1 XTT DIV COS 9 8 EXE 5 COS SHIFT 2 RPAR MINUS 6 EXE 5 SIN SHIFT 2 RPAR PLUS 1 EXE NEXTTAB TOOLS EXE',
     ["A circle: centre (-6, 1), radius 5", "25(sin²t+cos²t) = 25"]),
    ("PP2 Q11b chord, angle, segment",
     'SHIFT CATALOG SQRT 1 DIV MUL DOT DIV SIN SQUARE DOT PLUS DOT XTT PLUS COS MUL EXE LPAR XTT PLUS 6 RPAR SQUARE PLUS LPAR ALPHA MINUS MINUS 1 RPAR SQUARE SHIFT LPAR 2 5 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE DOWN EXE NEXTTAB',
     ["Chord=", "Angle=2.73888", "Segment=29.337", "34.236", "4.89898"]),
    ("PP2 Q12b five rectangles",
     'SHIFT CATALOG DIV 6 XTT 4 SQUARE 0 COS 1 7 EXE LPAR XTT PLUS 1 RPAR EXP XTT FRAC 2 RIGHT RIGHT EXE DOWN 0 EXE 2 EXE DOWN 5 EXE EXE',
     ["Rectangles, left heights: 6.07613", "More strips: smaller gaps, a closer area"]),
    ("PP2 Q12d by parts",
     '0 XTT 6 SQUARE XTT DOT 1 8 POW SQUARE 6 DOT DIV SIN SQUARE DOT COMMA 6 XTT 4 SIN EXE LPAR XTT PLUS 1 RPAR EXP XTT FRAC 2 RIGHT RIGHT EXE DOWN 0 EXE 2 EXE EXE',
     ["By parts: u=x+1", "=(2e(1+2)-4e)-(-4+2(1+0))", "2+2e"]),
    ("PP2 Q13a the domain",
     'SHIFT CATALOG POW 9 7 XTT COS 8 EXE XTT PLUS 2 SHIFT EXP EXP 1 RIGHT MINUS XTT RPAR EXE NEXTTAB',
     ["Domain: x < e"]),
    ("PP2 Q13b(ii) the triangle with the axes",
     '0 SQUARE 5 1 XTT DIV COS 9 8 DOT 9 EXP DOT DIV SIN SQUARE DOT 8 9 6 7 XTT RPAR EXE XTT PLUS 2 SHIFT EXP EXP 1 RIGHT MINUS XTT RPAR EXE 0 EXE NEXTTAB',
     ["Triangle with the axes", "Normal: x=0, y=2; y=0, x="]),
    ("PP2 Q13c(i) no value at 3",
     'SHIFT CATALOG RPAR COS SQUARE MUL DOT FRAC SQUARE DIV 3 SQUARE SQUARE 8 EXE XTT PLUS 2 SHIFT EXP EXP 1 RIGHT MINUS XTT RPAR EXE 2 EXE 3 EXE EXE',
     ["f(2)=1.338213464", "f(2.7)=-5.303695386", "f(3) has no value: 2.7 is used", "so a root lies in 2<x<3"]),
    ("PP2 Q13c(ii) the ln on its own",
     '0 MUL SIN 9 3 DOT DIV SIN XTT DIV EXE XTT PLUS 2 SHIFT EXP EXP 1 RIGHT MINUS XTT RPAR SHIFT LPAR 0 EXE XTT SHIFT LPAR EXP 1 RIGHT MINUS EXP MINUS XTT FRAC 2 RIGHT RIGHT EXE EXE',
     ["Shown", "Isolate:2ln(e-x)=-x", "e to the power of each side:", "As required"]),
    ("PP2 Q13c(iii) the iteration",
     'SHIFT CATALOG COS DIV SQUARE 6 XTT DIV COS 2 SQUARE EXE DOWN DOWN DOWN EXE DOWN EXE EXP 1 RIGHT MINUS EXP MINUS XTT FRAC 2 RIGHT RIGHT EXE EXE DOWN EXE 2 EXE DOWN DOWN EXE',
     ["2.350402387", "2.409"]),
    ("x²+5>4x for every x",
     '0 MUL SIN 9 3 DOT DIV SIN XTT DIV EXE XTT SQUARE PLUS 5 SHIFT CATALOG DOWN DOWN EXE 4 XTT EXE EXE EXE',
     ["Shown", "(x-2)²+1"]),
    ("x²+1≥3x is not true",
     '0 MUL SIN 9 3 DOT DIV SIN XTT DIV EXE XTT SQUARE PLUS 1 SHIFT CATALOG DOWN DOWN DOWN DOWN EXE 3 XTT EXE EXE EXE',
     ["Not true for every value"]),
    ("x+1/x≥2 needs its condition",
     '0 MUL SIN 9 3 DOT DIV SIN XTT DIV EXE XTT PLUS 1 FRAC XTT RIGHT SHIFT CATALOG DOWN DOWN DOWN DOWN EXE 2 EXE EXE EXE',
     ["Type its condition in Target,"]),
    ("geometric: r cubed",
     '0 COMMA SQUARE 9 7 SQUARE DIV 6 COS SQRT EXE DOWN DOWN DOWN DOWN 3 EXE 1 2 EXE DOWN DOWN 6 EXE 9 6 EXE EXE',
     ["Ratio r=2", "First term a=3", "No sum to infinity:"]),
    ("geometric: one term short",
     '0 COMMA SQUARE 9 7 SQUARE DIV 6 COS SQRT EXE DOWN DOWN DOWN DOWN 2 EXE 1 6 EXE DOWN DOWN 4 EXE EXE EXE',
     ["Missing Value"]),
    ("inflection, convex and concave",
     '0 4 9 COS 8 DIV DOT 9 EXP DOT COS 8 EXP RPAR SQUARE SQRT DIV COS 9 8 EXE XTT POW 3 RIGHT MINUS 3 XTT SQUARE EXE NEXTTAB',
     ["inflection", "(1, -2)"]),
    # every shape of Largest or Smallest with 120 given (the values: SymPy)
    ("largest or smallest: a semicircle",
     'SHIFT CATALOG 7 XTT PLUS COS 7 1 7 DOT XTT 6 SQUARE XTT EXE EXE DOWN EXE 1 2 0 EXE DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN',
     ["A = 14400"]),
    ("largest or smallest: a rectangle, perimeter known",
     'SHIFT CATALOG 7 XTT PLUS COS 7 1 7 DOT XTT 6 SQUARE XTT EXE EXE DOWN DOWN EXE 1 2 0 EXE DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN',
     ["A = 900"]),
    ("largest or smallest: a cylinder, area known",
     'SHIFT CATALOG 7 XTT PLUS COS 7 1 7 DOT XTT 6 SQUARE XTT EXE EXE DOWN DOWN DOWN EXE 1 2 0 EXE DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN',
     ["(4√(5))", "(80√(5))"]),
    ("largest or smallest: a cylinder, volume known",
     'SHIFT CATALOG 7 XTT PLUS COS 7 1 7 DOT XTT 6 SQUARE XTT EXE EXE DOWN DOWN DOWN DOWN EXE 1 2 0 EXE DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN',
     ["r = 2.673009235", "S = 134.6796694"]),
    ("largest or smallest: an open cylinder, area known",
     'SHIFT CATALOG 7 XTT PLUS COS 7 1 7 DOT XTT 6 SQUARE XTT EXE EXE DOWN DOWN DOWN DOWN DOWN EXE 1 2 0 EXE DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN',
     ["(2√(10))", "(80√(10))"]),
    ("largest or smallest: an open cylinder, volume known",
     'SHIFT CATALOG 7 XTT PLUS COS 7 1 7 DOT XTT 6 SQUARE XTT EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE 1 2 0 EXE DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN',
     ["r = 3.367780602", "S = 106.8953244"]),
    ("largest or smallest: a box, area known",
     'SHIFT CATALOG 7 XTT PLUS COS 7 1 7 DOT XTT 6 SQUARE XTT EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE 1 2 0 EXE DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN',
     ["V = 40√(5)"]),
    ("largest or smallest: a box, volume known",
     'SHIFT CATALOG 7 XTT PLUS COS 7 1 7 DOT XTT 6 SQUARE XTT EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE 1 2 0 EXE DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN',
     ["(3,15)", "(3,225)"]),
    ("largest or smallest: an open box, area known",
     'SHIFT CATALOG 7 XTT PLUS COS 7 1 7 DOT XTT 6 SQUARE XTT EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE 1 2 0 EXE DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN',
     ["V = 40√(10)"]),
    ("largest or smallest: an open box, volume known",
     'SHIFT CATALOG 7 XTT PLUS COS 7 1 7 DOT XTT 6 SQUARE XTT EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE 1 2 0 EXE DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN',
     ["(3,30)", "(3,900)"]),
    ("points with a letter",
     'SHIFT CATALOG 7 COS POW 4 9 COS 8 DIV',
     ["Lines and Points"]),
    # Trig Solve: a multiple or a shifted angle written out (the range, its values, then x); tan with sin or cos
    ("2tan(3θ)-3=0: the new range, the values in it, then divided by 3",
     'SHIFT CATALOG DIV 6 COS COMMA DOT MUL 9 RPAR 2 SQUARE EXE 2 TAN 3 SHIFT 2 RPAR MINUS 3 SHIFT LPAR 0 EXE EXE EXE EXE EXE',
     ["New range: 0≤3θ≤1080", "3θ=56.30993247,", "236.3099325,416.3099325,", "596.3099325,776.3099325,", "956.3099325", "Divide by 3", "θ=18.76997749,78.76997749,", "138.7699775,198.7699775,", "258.7699775,318.7699775"]),
    ("sin(2x+30)=0.5: subtract, then divide",
     'SHIFT CATALOG DIV 6 COS COMMA DOT MUL 9 RPAR 2 SQUARE EXE SIN 2 XTT PLUS 3 0 RPAR SHIFT LPAR 0 DOT 5 EXE EXE EXE EXE EXE',
     ["New range: 30≤2x+30≤750", "2x+30=30,150,390,", "510,750", "x=0,60,180,240,360"]),
    ("cos(2x-40)=0.3: add, then divide",
     'SHIFT CATALOG DIV 6 COS COMMA DOT MUL 9 RPAR 2 SQUARE EXE COS 2 XTT MINUS 4 0 RPAR SHIFT LPAR 0 DOT 3 EXE EXE EXE EXE EXE',
     ["New range: -40≤2x-40≤680", "2x-40=72.54239688,287.4576031,", "432.5423969,647.4576031", "x=56.27119844,163.7288016,", "236.2711984,343.7288016"]),
    ("sin(3x)=0.2: the new range, then divided by 3",
     'SHIFT CATALOG DIV 6 COS COMMA DOT MUL 9 RPAR 2 SQUARE EXE SIN 3 XTT RPAR SHIFT LPAR 0 DOT 2 EXE EXE EXE EXE EXE',
     ["New range: 0≤3x≤1080", "3x=11.53695903,", "168.463041,371.536959,", "528.463041,731.536959,", "888.463041", "Divide by 3", "x=3.845653011,56.15434699,", "243.845653,296.154347"]),
    ("cos(x/2)=0.7: times 2",
     'SHIFT CATALOG DIV 6 COS COMMA DOT MUL 9 RPAR 2 SQUARE EXE COS XTT DIV 2 RPAR SHIFT LPAR 0 DOT 7 EXE EXE EXE EXE EXE',
     ["New range:", "=45.572996", "x=91.145992"]),
    ("2tan x=3cos x: tan=sin/cos, a quadratic in sin x",
     'SHIFT CATALOG DIV 6 COS COMMA DOT MUL 9 RPAR 2 SQUARE EXE 2 TAN XTT RPAR SHIFT LPAR 3 COS XTT RPAR EXE EXE EXE EXE EXE',
     ["Use tan=sin/cos, then cos²=1-sin²", "+2sin(x)-3=0", "no solution", "x=46.11719867,133.8828013"]),
    ("tan x=2sin x: factorised, sin x=0 kept",
     'SHIFT CATALOG DIV 6 COS COMMA DOT MUL 9 RPAR 2 SQUARE EXE TAN XTT RPAR SHIFT LPAR 2 SIN XTT RPAR EXE EXE EXE EXE EXE',
     ["Use tan=sin/cos", "Factorise: sin(x)(1-2cos(x))=0", "x=0,180,360", "x=60,300"]),
]

# 2. (a question's words, the first row)
WORDS = [
    ("circle", "Circle: Centre, Radius, Points"),
    ("length of the chord", "Circle: Centre, Radius, Points"),
    ("cuts the x axis", "Circle: Centre, Radius, Points"),
    ("first principles", "Gradient from First Principles"),
    ("sequence defined by", "Sequence: p and q, Limit, Sum"),
    ("prove sequence arithmetic", "Sequence: p and q, Limit, Sum"),
    ("proof by contradiction", "Proof, Counter Example"),
    ("r sin", "R sin(x+"),
    ("large as possible", "Largest or Smallest: Area, Volume"),
    ("limitation of the model", "Exponential Model"),
    ("ascending powers", "Binomial Expansion"),
    ("point of inflection", "Stationary Points"),
    ("convex", "Stationary Points"),
    ("area under the curve", "Area Between"),
    ("two real roots", "Polynomial"),
    ("discriminant", "Discriminant: How Many Roots"),
    ("iterative formula", "Root: Sign Change, Iteration"),
    ("sum of the first", "Arithmetic Series"),
    ("decimal places", "Display"),
    ("domain", "Function: Domain, Range, Inverse"),
    ("rectangles", "Trapezium Rule"),
    ("area enclosed by the normal and axes", "Tangent and Normal"),
    ("solve the equation", "solve()"),
    ("percentage error", "Percentage Error"),
    ("geometric", "Geometric Series"),
    ("arithmetic", "Arithmetic Series"),
]
rows = lambda d: [t for x, y, t in sorted(d, key=lambda r: r[1]) if x in SL.XS and y >= SL.Y0]
jobs = {}
for n, k, w in Q: jobs[n] = (k + ' UP EXE' + ' DOWN' * 60, False)      # (the answer, then Show Working, its last row)
for q, r in WORDS:
    jobs['HOME ' + q] = ('SHIFT CATALOG ' + WORD(q), False)
    jobs['Question ' + q] = ('0 ' + WORD(q), False)
jobs['symbols'] = ('SHIFT CATALOG', False)
jobs['symbols DOWN'] = ('SHIFT CATALOG' + ' DOWN' * 24, False)      # (V210FINDIT: the signs are below what is searched for most)
jobs['vanilla'] = ('SHIFT CATALOG', True)
with ThreadPoolExecutor(os.cpu_count() or 4) as ex: R = dict(zip(jobs, ex.map(lambda j: run(*j), jobs.values())))

for n, k, want in Q:
    rc, segs = R[n]
    seen = flat(' '.join(t for s in segs[len(k.split()) - 1:] for x, y, t in s))
    miss = [w for w in want if flat(w) not in seen]
    check(n, rc == 0 and not miss, 'not shown: %r' % miss)
for q, r in WORDS:
    for at in ('HOME ', 'Question '):
        got = [full(t) for t in rows(R[at + q][1][-1])]
        check(at + 'search: ' + q, got and got[0].startswith(r), got[:2])
sym = ' '.join(t for s in R['symbols DOWN'][1][1:] for t in rows(s))
for s in ('sum', 'modulus', '>', '<', '≥', '≤', 'inverse function', 'integral', 'derivative'): check('an empty search lists ' + s, s in sym, sym)
check('+ off: no search on HOME', not any('Search' in t or 'sum' in t for x, y, t in R['vanilla'][1][-1]))
print('passed %d of %d' % (passed, total))
