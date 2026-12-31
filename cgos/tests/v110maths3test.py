#!/usr/bin/env python3
"""V110MATHS3: AQA 7357/3 (Paper 3, pure and statistics) from HOME, as a student with the question and the calculator types it.
   tests/v110maths3test.py [-v]          COST_SIM=path: another build
1. parts of 7357/3 June 2024, 2019 and 2025: the keys as they were pressed (HOME, CATALOG, the question's own words, the
   values as printed), then DOWN to the end of the result; the mark scheme's answer and method lines must all be there
   (v110maths3_check.py works the same answers out with SymPy and mpmath);
2. the region that satisfies two inequalities is filled, outside it is not;  3. the question's words find the tool;
4. what is typed wrong is said at once;  5. + off (SIM_VANILLA=1): none of it.
Prints 'passed N of M'."""
import os, re, subprocess, sys
from formwork import with_work
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from said import plain
import searchlist as SL
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
WORD = lambda w: ' '.join(LET[c] for c in w.upper())
REP = {b'\xe5\xc2': '²', b'\xe5\xc3': '³', b'\x87': '-', b'\xb9': '÷', b'\xa9': '×', b'\xe6\x47': 'θ', b'\xe6\x4f': 'π', b'\x86': '√',
       b'\x9c': '°', b'\x10': '≤', b'\x12': '≥', b'\xe5\xd1': '₁', b'\xe5\xd2': '₂', b'\x7f\x50': 'i', b'\xe6\x40': 'α', b'\xe6\xbb': '∫', b'\xe5\xca': '⁻¹', b'\xe5\xc4': '⁴',
       b'\xe5\xc5': '⁵', b'\xe5\xc6': '⁶', b'\xe5\xc9': '⁹', b'\x90': 'x', b'\xe5\xde': 'ₙ', b'\xe6\x4b': 'μ', b'\xe6\x51': 'σ', b'\xe6\x50': 'ρ', b'\xe5\x51': 'Σ', b'\xe5\xbe': '±',
       b'\xe6\x56': 'χ', b'\xe6\x4a': 'λ', b'\xc2': 'x̄', b'\x11': '≠', b'\xe6\xc4': '∩', b'\xe6\xc3': '∪'}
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
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1')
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



# 1. (the part, the keys after HOME, what the result must show)
Q = [
    ("Jun24 q5 sector, segment, chord", "CATALOG XTT 6 SQUARE XTT DOT 9 EXP DOT MUL SQUARE COMMA 7 SQUARE 8 DIV OK 1 8 EXE SHIFT 7 DIV 6 EXE NEXTTAB",
     ["Arc = rθ = 18×", "= 27π", "Segment = 27π - 81", "= 27(π-3)", "Perimeter=36+3π"]),
    ("Jun24 q6b dsolve with a point", "CATALOG POW MINUS DOT POW PLUS DOWN OK 6 XTT SQUARE MINUS 5 DIV SQRT XTT RIGHT COMMA 4 COMMA 9 0 EXE TOOLS OK",
     ["Integrate each term", "Using the condition: C=-18"]),
    ("Jun24 q7b where the curves meet", "CATALOG COS 8 DIV SQUARE 6 MUL SQUARE SQRT DIV DOWN OK ALPHA MINUS SHIFT LPAR 2 PLUS 3 XTT MINUS 2 XTT SQUARE EXE XTT PLUS ALPHA MINUS SHIFT LPAR 1 EXE EXE EXE",
     ["Substitute: x+(-2x", "x=(2-√(6))÷(2)", "x=(2+√(6))÷(2)"]),
    ("Jun24 q8 cooling model", "HOME 0 7 9 POW SQUARE RPAR RPAR SQUARE POW DOT DIV SQUARE 7 4 SQUARE 6 XTT DIV 1 6 SQUARE OK SHIFT 2 SHIFT LPAR 2 0 LPAR 1 1 MINUS 1 0 EXP MINUS ALPHA LPAR ALPHA DIV RIGHT RPAR EXE 1 EXE 8 6 EXE DOWN DOWN 1 EXE NEXTTAB",
     ["86 = 220-200e", "k = 0.400478", "So θ gets close to 220, never past it", "That is the room's temperature: in another place it may be different"]),
    ("Jun24 q9c angle and segment", "CATALOG SQUARE 5 1 XTT DIV COS 9 8 DOT 9 EXP DOT SQRT COS 6 SQRT RPAR SQUARE OK XTT SQUARE PLUS ALPHA MINUS SQUARE SHIFT LPAR 1 2 ALPHA MINUS MINUS 8 XTT MINUS 2 7 EXE UP UP UP UP OK 3 NEXTTAB",
     ["Complete the square: (x+4)", "y = 3 or y = 9", "θ=2sin⁻¹(0.6)=1.287", "Segment=4.08753"]),
    ("Jun24 q9d tangents from a point", "CATALOG SQUARE 5 1 XTT DIV COS 9 8 DOT 9 EXP DOT SQRT COS 6 SQRT RPAR SQUARE OK XTT SQUARE PLUS ALPHA MINUS SQUARE SHIFT LPAR 1 2 ALPHA MINUS MINUS 8 XTT MINUS 2 7 EXE UP UP UP UP UP LPAR 9 COMMA MINUS 3 RPAR EXE NEXTTAB",
     ["d² = 250 > r² = 25", "the point is outside the circle", "Tangent² = d²-r² = 250-25 = 225", "Angle between the tangents = 36.8699°"]),
    ("Jun24 q10 first principles", "CATALOG EXP COS 6 MUL DIV DOT 4 6 COS 8 SQRT COS 4 RPAR SQUARE MUL OK 5 XTT POW 3 RIGHT PLUS XTT EXE NEXTTAB",
     ["Gradient of the line AB", "15x²+15hx+5h²+1", "the line AB becomes the tangent at A", "15x²+1"]),
    ("Jun24 q11 area under the axis", "CATALOG MUL SIN XTT POW SQUARE POW DOT 6 SQUARE COMMA COS 9 8 OK LPAR XTT SQUARE MINUS 8 XTT RPAR SHIFT EXP XTT EXE NEXTTAB",
     ["ln(x) = 0: x = 1", "By parts: u=ln(x)", "Negative: the region is below the x-axis", "256ln(2)-"]),
    ("Jun24 q12 table with frequencies", "CATALOG COS 8 DIV SQUARE 6 5 1 XTT 6 DIV COS RPAR SQUARE DOT 6 XTT 8 COMMA SQUARE OK 0 COMMA 1 COMMA 2 COMMA 3 COMMA 4 COMMA 5 COMMA 6 COMMA 7 EXE 1 COMMA 4 COMMA 1 8 COMMA 1 6 COMMA 5 COMMA 3 7 COMMA 2 COMMA 1 EXE NEXTTAB",
     ["312÷84 = 3.714285714", "SD=1.49261", "Median=4", "IQR=3", "312÷84"]),
    ("Jun24 q14 two groups", "CATALOG MUL 1 7 DOT 9 EXP DOT PLUS OK DOWN DOWN 3 5 0 EXE 9 4 5 0 0 0 EXE 2 6 0 7 5 0 0 0 0 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN 3 1 0 0 EXE 3 2 5 EXE NEXTTAB",
     ["Variance = (Σx²)÷(n)-x̄²", "2607500000÷350-2700² = 160000", "On average, ___ is lower in the first group than in the other: mean 2700 < 3100.", "Mean±2SD: 1900 to 3500"]),
    ("Jun24 q15 binomial", "CATALOG 7 SQUARE XTT 8 DOT 2 XTT 6 COS XTT 8 SQRT SQUARE DOT FRAC COS 8 9 7 COS XTT RPAR OK 4 8 EXE 0 DOT 1 7 5 EXE DOWN DOWN 1 0 EXE 6 EXE NEXTTAB",
     ["Mean=np=48×0.175=8.4", "Variance=6.93", "P(X<10)=0.6741566225", "P(X≥6)=0.8675191509"]),
    ("Jun24 q15e, f binomial model", "CATALOG 7 SQUARE XTT 8 DOT 2 XTT 6 COS XTT 8 SQRT SQUARE DOT FRAC COS 8 9 7 COS XTT RPAR OK 4 8 EXE 0 DOT 1 7 5 EXE DOWN DOWN DOWN DOWN DOWN 9 EXE 1 5 EXE NEXTTAB",
     ["P(9≤X≤15)=0.4623000209", "one doesn't affect the next", "groups together: not independent", "n: not always 48 of them (not full)"]),
    ("Jun24 q16 correlation test", "CATALOG SQRT 9 6 6 SQUARE RPAR XTT DIV COS 9 8 DOWN DOWN DOWN OK MINUS 0 DOT 4 5 EXE 5 0 EXE DOWN 2 DOT 5 EXE 0 DOT 2 7 8 7 EXE NEXTTAB",
     ["H0: ρ=0", "H1: ρ<0", "-0.45 < -0.2787", "Reject H0.", "a negative correlation between", "It may still be wrong: there is a 2.5% chance of rejecting H0 when it is true"]),
    ("Jun24 q17a the Normal curve", "HOME 0 8 9 6 7 XTT RPAR DOT POW COS MUL DIV 6 COS FRAC 1 DIV COS 9 8 OK 5 0 EXE 4 EXE NEXTTAB",
     ["Changes its bend (inflection) at μ-σ=46 and μ+σ=54", "X is continuous", "About 95% is within 2σ: 42 to 58"]),
    ("Jun24 q17d", "HOME 0 8 9 6 7 XTT RPAR DOT POW COS MUL DIV 6 COS FRAC 1 DIV COS 9 8 OK 5 0 EXE 4 EXE 4 0 EXE 6 0 EXE NEXTTAB",
     ["P(40<X<60)=P(-2.5<Z<2.5)=0.9876"]),
    ("Jun24 q17e", "HOME 0 8 9 6 7 XTT RPAR DOT POW COS MUL DIV 6 COS FRAC 1 DIV COS 9 8 OK 5 0 EXE 4 EXE DOWN DOWN OK 2 DOWN 0 DOT 9 5 EXE NEXTTAB",
     ["P(X>x)=0.95, so P(X<x)=0.05", "=43.421"]),
    ("Jun24 q17f test of a mean", "CATALOG SIN MINUS 4 9 DIV SIN SQUARE MUL COS MUL DOT DIV SQUARE MUL DIV DOT 7 SQUARE XTT 8 OK 5 0 EXE 4 EXE OK 2 DOWN 1 0 EXE 4 0 EXE 2 0 6 0 DIV 4 0 EXE NEXTTAB",
     ["H0: μ=50", "H1: μ>50", "x̄~N(50, 4²÷40)", "P(x̄≥51.5)=0.008853", "0.008853 < 0.1", "Reject H0.", "Sufficient evidence at the 10% level to suggest that the mean ___ has increased"]),
    ("Jun24 q18 two-way table", "CATALOG 4 6 9 FRAC XTT FRAC COS RPAR COS DIV COS SQUARE MUL DOT DIV XTT FRAC RPAR SQUARE OK 0 DOT 2 1 COMMA 0 DOT 1 8 EXE 0 DOT 0 7 COMMA 0 DOT 5 4 EXE EXE EXE ALPHA COMMA EXE EXE ALPHA SIN EXE EXE NEXTTAB",
     ["P(G∩H) = 0.21, from the table", "P(H|G)=(7)÷(13)", "P(G)×P(H) = 0.39×0.28 = 0.1092", "G and H are not independent."]),
    ("Jun24 q19a binomial test", "CATALOG FRAC COS 8 9 7 COS XTT RPAR DOT SIN MINUS 4 9 DIV SIN SQUARE MUL COS MUL DOT DIV SQUARE MUL DIV OK 2 5 EXE 0 DOT 8 EXE OK 3 DOWN 1 0 EXE 1 8 EXE NEXTTAB",
     ["H0: p=0.8", "H1: p≠0.8", "X~B(25,0.8)", "P(X≤18)=0.21996", "half the level: 0.05", "Critical region: X≤16 or X≥24", "do not reject H0", "Insufficient evidence at the 10% level to suggest that the proportion of ___ has changed"]),
    ("Jun24 q19b large data set", "CATALOG RPAR XTT 6 COMMA SQUARE DOT POW XTT DIV XTT DOT MUL SQUARE DIV OK OK 2 NEXTTAB",
     ["It has only 2002 and 2016", "It has only 3 regions"]),
    ("Jun19 q7 fractions, then the integral", "CATALOG 4 XTT 6 DIV COS XTT RPAR DOT EXP 6 XTT SQRT DIV COS 9 8 MUL OK LPAR 4 XTT PLUS 3 RPAR DIV LPAR XTT MINUS 1 RPAR SQUARE EXE OK 2 DOWN 3 EXE 4 EXE NEXTTAB",
     ["x = 1: 7 = B, so B = 7", "x = 0: 3 = B-A, so A = 4", "=7/6+ln(81/16)"]),
    ("Jun19 q8 a model with two letters", "CATALOG 7 9 POW SQUARE RPAR RPAR SQUARE POW DOT DIV SQUARE 7 4 SQUARE 6 XTT DIV 1 6 SQUARE OK SHIFT 2 SHIFT LPAR 5 LPAR 4 PLUS ALPHA RPAR EXP MINUS ALPHA LPAR ALPHA DIV RIGHT RPAR EXE 0 EXE 7 5 EXE 2 EXE 6 8 EXE 1 5 EXE 2 1 EXE NEXTTAB",
     ["75 = 5l+20", "k = 0.0680661", "So θ gets close to 20, never past it", "= 39.81307113", "58.8742"]),
    ("Jun19 q9b misses both axes, no stationary points", "CATALOG COS 7 4 RPAR COS SQRT COS DIV OK XTT SQUARE ALPHA MINUS SQUARE PLUS XTT ALPHA MINUS POW 4 RIGHT SHIFT LPAR 1 2 EXE NEXTTAB",
     ["Differentiate each term (y terms get dy/dx)", "Put x = 0: 0 = 12, which is false", "it does not meet the y-axis", "Put y = 0: 0 = 12, which is false", "Cancel: dy/dx =", "=-48", "No real roots: no stationary point here"]),
    ("Jun19 q9b(iii) the points at y = 1", "CATALOG COS 7 4 RPAR COS SQRT COS DIV OK XTT SQUARE ALPHA MINUS SQUARE PLUS XTT ALPHA MINUS POW 4 RIGHT SHIFT LPAR 1 2 EXE DOWN 1 EXE NEXTTAB",
     ["x = -4", "x = 3", "At (3, 1): dy/dx = -", "(7)÷(30)", "y=-(7x)÷(30)+(17)÷(10)"]),
    ("Jun19 q12a outlier by 2 SD", "CATALOG 9 1 DIV RPAR COS SQUARE 6 OK 1 6 2 COMMA 1 6 9 COMMA 1 7 2 COMMA 1 5 6 COMMA 1 4 6 COMMA 1 6 1 COMMA 1 5 9 COMMA 1 6 4 COMMA 1 5 7 COMMA 1 6 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN OK 2 NEXTTAB",
     ["1606÷10 = 160.6", "SD = √46.44 = 6.8147", "x̄-2×SD = 160.6-2×6.8147 = 146.97", "146 < 146.97", "146 is the only outlier"]),
    ("Jun19 q13 each of 5 days", "CATALOG 7 SQUARE XTT 8 DOT 2 XTT 6 COS XTT 8 SQRT SQUARE DOT FRAC COS 8 9 7 COS XTT RPAR OK 3 0 EXE 0 DOT 2 EXE 1 0 EXE DOWN DOWN 5 EXE DOWN DOWN DOWN DOWN DOWN 5 EXE NEXTTAB",
     ["P(X=10)=0.03547089295", "P(X≥5)=0.7447667453", "All of 5 days: (0.744767)^5 =0.2291402503"]),
    ("Jun19 q14 a table with one more total", "CATALOG DIV XTT FRAC RPAR SQUARE DOT 4 6 9 FRAC XTT FRAC COS RPAR COS DIV MINUS OK 1 4 COMMA 7 COMMA 1 0 EXE 3 8 COMMA 1 4 COMMA 5 EXE 9 COMMA 2 COMMA 1 EXE 4 COMMA 5 COMMA 5 EXE EXE 2 EXE EXE 1 EXE 5 0 COMMA 4 0 COMMA 3 0 EXE NEXTTAB",
     ["P(A∩B) =(38)÷(120)", "14+38 = 52", "more than its total 50.", "some are in both: not mutually exclusive", "P(B|A) =(38)÷(57)", "P(A|B)=(19)÷(25)"]),
    ("Jun19 q16b two-tailed test", "CATALOG SIN MINUS 4 9 DIV SIN SQUARE MUL COS MUL DOT DIV SQUARE MUL DIV DOT 7 SQUARE XTT 8 OK 7 8 DOT 9 EXE 2 5 EXE OK 3 DOWN 5 EXE 9 1 8 EXE 8 0 DOT 4 EXE NEXTTAB",
     ["H0: μ=78.9", "H1: μ≠78.9", "P(x̄≥80.4)=0.03454", "compare with half the level, 0.025", "Do not reject H0.", "Insufficient evidence at the 5% level"]),
    ("Jun19 q17a, b μ and σ from two facts", "HOME 0 8 9 6 7 XTT RPAR DOT POW COS MUL DIV 6 COS FRAC 1 DIV COS 9 8 OK DOWN DOWN DOWN 3 5 EXE DOWN DOWN 3 0 EXE DOWN 0 DOT 1 EXE 3 2 DOT 5 EXE OK 2 DOWN 0 DOT 8 EXE NEXTTAB",
     ["P(X<30)=0.1: z=-1.2816", "32.5-μ=-0.84162σ", "σ=5.6827", "μ=30+1.2816×5.6827=37.283", "P(X<35)=P(Z<-0.4017)=0.344"]),
    ("Jun19 q17c", "CATALOG 8 9 DOT 7 9 6 SQUARE DOT DIV SIN XTT 8 DOT 4 6 9 FRAC XTT FRAC COS RPAR COS DIV MINUS OK 1 3 EXE 0 DOT 3 4 3 9 6 EXE DOWN 3 EXE NEXTTAB",
     ["P(X≤3)=0.2938575678"]),
    ("Jun25 q3 increasing for every x", "CATALOG COS 8 SQRT 6 SQUARE XTT MUL COS 8 COMMA DOT SQRT 9 8 2 SQUARE PLUS OK EXP XTT RIGHT EXE NEXTTAB",
     ["dy/dx = 0 has no real roots", "Increasing for every x", "Convex for every x (d²y/dx² > 0)"]),
    ("Jun25 q6 estimate from the terms given", "CATALOG FRAC COS 8 9 7 COS XTT RPAR DOT SQUARE PLUS 4 XTT 8 MUL COS 9 8 DOT XTT MUL SQRT SQUARE 8 POW COS 8 COMMA OK LPAR 2 MINUS 3 XTT RPAR POW 5 RIGHT EXE 4 EXE 0 DOT 0 2 EXE NEXTTAB",
     ["Estimate: x in the first 4 terms", "= 27.47936", "= 27.47948882"]),
    ("Jun25 q8 fractions, then the integral", "CATALOG 4 XTT 6 DIV COS XTT RPAR DOT EXP 6 XTT SQRT DIV COS 9 8 MUL OK XTT DIV LPAR 2 XTT SQUARE PLUS 3 XTT PLUS 1 RPAR EXE OK 2 DOWN 0 EXE 4 EXE NEXTTAB",
     ["x = -1: -1 = -A, so A = 1", "so B = -1", "Integral=ln((5)÷(3))"]),
    ("Jun25 q9a two transformations", "CATALOG MUL SQUARE 5 1 SQUARE 8 SQRT SQUARE DOT 9 EXP DOT DIV 3 9 DOT DIV 6 XTT 8 MUL EXP 9 6 7 XTT DIV COS 9 8 MUL OK 1 DIV XTT COMMA 3 DIV LPAR XTT MINUS 4 RPAR EXE TOOLS OK",
     ["Stretch parallel to the y-axis, scale factor 3", "then translation by the vector (4,0)"]),
    ("Jun25 q9c not continuous", "CATALOG SQRT SIN XTT 8 COMMA SQUARE DOT 9 EXP DOT MUL COS COMMA 8 DOWN OK 3 DIV LPAR XTT MINUS 4 RPAR MINUS XTT EXE 3 EXE 5 EXE NEXTTAB",
     ["f(3)=-6", "f(5)=-2", "f is not continuous between them: no conclusion"]),
    ("Jun25 q11 connected rates", "CATALOG 7 SQUARE RPAR DIV COS 8 COMMA DOT 6 XTT DIV SQUARE DOT 4 6 9 4 9 6 DIV COS 9 8 XTT RPAR DOWN OK 4 XTT MUL 2 XTT MUL XTT EXE DOWN MINUS 0 DOT 4 3 7 5 XTT SQUARE EXE NEXTTAB",
     ["dy/dx = 24x", "dx/dt=(dy/dt)÷(dy/dx)", "(7)÷(384)"]),
    ("Jun25 q17a, b Σx and Σx² from a table", "CATALOG 7 SQUARE XTT 8 DOT 2 XTT 6 COS XTT 8 SQRT SQUARE DOT POW XTT DIV XTT OK 2 COMMA 4 COMMA 3 COMMA 1 COMMA 4 COMMA 5 COMMA 2 COMMA 3 EXE NEXTTAB",
     ["n=8", "Variance = (Σx²)÷(n)-x̄²", "n=8, Σx=24, Σx²=84"]),
    ("Jun25 q17c binomial suitable?", "CATALOG 7 SQUARE XTT 8 DOT 2 XTT 6 COS XTT 8 SQRT SQUARE DOT FRAC COS 8 9 7 COS XTT RPAR OK 3 0 EXE 0 DOT 1 EXE NEXTTAB",
     ["Mean=np=30×0.1=3", "Variance=np(1-p)=30×0.1×(1-0.1)=2.7", "a sample's mean isn't near 3, or its variance isn't near 2.7"]),
    ("Jun25 q18a quartiles of a Normal", "CATALOG 8 9 6 7 XTT RPAR DOT POW COS MUL DIV 6 COS FRAC 1 DIV COS 9 8 OK 5 DOT 7 EXE 1 DOT 2 EXE NEXTTAB",
     ["0.6745): 4.891 and 6.509", "Interquartile range=6.50939-4.89061=1.619"]),
    ("Jun25 q18b test of a mean", "CATALOG SIN MINUS 4 9 DIV SIN SQUARE MUL COS MUL DOT DIV SQUARE MUL DIV DOT 7 SQUARE XTT 8 OK 5 DOT 7 EXE 1 DOT 2 EXE DOWN 5 EXE 1 6 0 EXE 5 DOT 6 EXE NEXTTAB",
     ["H1: μ<5.7", "P(x̄≤5.6)=0.1459", "0.1459 ≥ 0.05", "Do not reject H0.", "the mean ___ has decreased"]),
    ("Jun25 q19 a Venn diagram with one number missing", "CATALOG 2 SQUARE 8 8 DOT POW COS XTT COMMA 6 XTT 7 OK ALPHA PLUS COMMA ALPHA MINUS COMMA ALPHA 0 EXE DOWN 0 DOT 3 8 EXE 0 DOT 3 8 EXE 0 DOT 1 2 EXE 0 DOT 1 1 EXE 0 EXE DOWN DOWN 0 DOT 3 EXE NEXTTAB",
     ["the missing one, 2nd and 3rd, is 0.07", "X only: 0.38-0.11-0-0 = 0.27", "Z only: 0.12-0-0.07-0 = 0.05", "P(X|Y)=(11)÷(38)", "P(X'|Y')=(35)÷(62)", "X,Y not independent"]),
    ("Jun25 q20", "CATALOG 8 9 6 7 XTT RPAR DOT POW COS MUL DIV 6 COS FRAC 1 DIV COS 9 8 OK 0 DOT 4 1 EXE 0 DOT 0 7 EXE 0 DOT 3 EXE 0 DOT 5 EXE NEXTTAB",
     ["X~N(0.41, 0.07²)", "P(0.3<X<0.5)=P(-1.571<Z<1.286)=0.8427"]),
    ("Jun25 q20d two groups", "CATALOG SQRT 9 7 4 XTT 6 SQUARE DOT 7 SQUARE XTT 8 OK DOWN DOWN DOWN DOWN DOWN DOWN 0 DOT 4 1 EXE 0 DOT 0 7 EXE DOWN DOWN DOWN DOWN 0 DOT 3 6 EXE 0 DOT 0 9 EXE NEXTTAB",
     ["SD 0.07 < 0.09", "mean 0.41 > 0.36", "the first group is more consistent"]),
    ("Jun25 q20e, f errors in the large data set", "CATALOG 9 PLUS COS POW SQUARE MUL DOT SQUARE 7 COS MUL MUL COS 9 8 MUL OK OK 3 NEXTTAB",
     ["Mass 0 is an error, or not recorded: a car can't have no mass.", "A blank is not always an error"]),
    ("Jun25 q19a two events, neither given", "CATALOG SQRT 9 8 POW COS DIV COS 9 8 XTT RPAR DOT 4 6 9 FRAC XTT FRAC COS RPAR COS DIV MINUS OK 0 DOT 3 8 EXE 0 DOT 3 8 EXE DOWN DOWN DOWN DOWN DOWN 0 DOT 3 5 EXE NEXTTAB",
     ["P(A∪B) = 1-P(A'∩B') = 1-", "P(A∩B) = P(A)+P(B)-P(A∪B)", "(11)÷(100)"]),
]
# 2. (the part, the keys, points of the picture inside the region, points outside it)
G = [
    ("Jun24 q7a the region", "HOME 5 ALPHA MINUS CATALOG UP EXE UP EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE 2 PLUS 3 XTT MINUS 2 XTT SQUARE EXE XTT PLUS ALPHA MINUS CATALOG UP EXE UP EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE 1 EXE ALPHA MINUS CATALOG UP EXE UP EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE 0 EXE SETTINGS 4 1 BACK NEXTTAB OK", [(207, 80), (227, 98)], [(147, 80), (287, 80), (207, 140)]),
    ("Jun25 q5 the region", "HOME 5 ALPHA MINUS CATALOG UP EXE UP EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE LPAR XTT MINUS 3 RPAR LPAR XTT PLUS 4 RPAR EXE ALPHA MINUS CATALOG UP EXE UP EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE 2 XTT EXE XTT CATALOG UP EXE UP EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE 0 EXE SETTINGS 4 1 BACK NEXTTAB OK", [(172, 176)], [(240, 50), (120, 50), (150, 105)]),
    ("Jun19 q4 the region", "HOME 5 ALPHA MINUS CATALOG UP EXE UP EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE LPAR 1 MINUS 2 XTT RPAR LPAR XTT PLUS 3 RPAR EXE ALPHA MINUS MINUS XTT CATALOG UP EXE UP EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE 3 EXE SETTINGS 4 1 BACK NEXTTAB OK", [(177, 80), (147, 140)], [(77, 80), (257, 80)]),
]
# 3. (the question's words, a row they must list in the first five)
WORDS = [
    ("two way table", "Two-Way Table"), ("probability table", "Two-Way Table"),
    ("venn diagram", "Venn Diagram"), ("region inequalities", "Inequalities Drawn"),
    ("without replacement", "Picked at Random"), ("same colour", "Picked at Random"),
    ("outlier", "Mean, SD, Outliers"), ("summarised data", "Mean, SD, Outliers"),
    ("large data set", "Large Data Set"), ("normal distribution", "Normal Distribution"),
    ("temperature", "Model: a Formula"), ("modelled equation", "Model: a Formula"),
    ("sector", "Arc and Sector"), ("previous term", "Geometric Series"),
]
rows = lambda d: [t for x, y, t in sorted(d, key=lambda r: r[1]) if x in SL.XS and y >= SL.Y0]
def picture(keys):
    e = dict(os.environ)
    for k in ('SIM_VANILLA', 'SIM_APP', 'SIM_STORE', 'SIM_RAD', 'SIM_LOWER', 'SIM_THEME', 'SIM_FULL', 'SIM_BOARD'): e.pop(k, None)
    d = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=240, env=dict(e, SIM_APP='os')).stdout[-384 * 216 * 3:]     # (the screen without its margin)
    return lambda x, y: d[(y * 384 + x) * 3:(y * 384 + x) * 3 + 3]
# how much of the 9 x 9 dots about (x, y) is in a full colour (the fill is a pattern of dots; the grid is grey)
def filled(p, x, y): return sum(max(c) - min(c) > 60 for c in (p(i, j) for i in range(x - 4, x + 5) for j in range(y - 4, y + 5)))
BAD = [
    ("Venn: more than 1", "CATALOG 2 SQUARE 8 8 DOT POW COS XTT COMMA 6 XTT 7 OK DOWN DOWN 0 DOT 9 EXE 0 DOT 8 EXE 0 DOT 7 EXE 0 DOT 1 EXE 0 DOT 1 EXE 0 DOT 1 EXE 0 DOT 0 5 EXE NEXTTAB", "They add up to more than the total"),
    ("Two-way table: one column", "CATALOG DIV 3 9 DOT 3 XTT MINUS DOT DIV XTT FRAC RPAR SQUARE OK 3 EXE 4 EXE NEXTTAB", "Two columns or more"),
    ("Picked: one kind", "CATALOG 3 COS DIV SIN 9 1 DIV DOT 6 SQUARE 4 RPAR XTT SQRT SQUARE 7 SQUARE 8 DIV OK 3 EXE NEXTTAB", "How many of each kind, commas"),
    ("a frequency missing", "CATALOG 9 1 DIV RPAR COS SQUARE 6 OK 1 COMMA 2 COMMA 3 EXE 1 COMMA 2 EXE NEXTTAB", "A frequency for each value"),
]
jobs = {}
for n, k, w in Q: jobs[n] = (k + ' DOWN' * 110, False)
for q, r in WORDS:
    jobs['HOME ' + q] = ('SHIFT CATALOG ' + WORD(q), False)
    jobs['Question ' + q] = ('0 ' + WORD(q), False)
for n, k, want in BAD: jobs[n] = (k, False)
OFF = ['VENN', 'OUTLIER', 'TWO WAY', 'TEMPERATURE']
for w in OFF: jobs['off ' + w] = ('SHIFT CATALOG ' + WORD(w), True)
with ThreadPoolExecutor(os.cpu_count() or 4) as ex: R = dict(zip(jobs, ex.map(lambda j: run(*j), jobs.values())))
for n, k, want in Q:
    rc, segs = R[n]
    seen = flat(' '.join(t for s in segs[len(k.split()) - 1:] for x, y, t in s))
    miss = [w for w in want if flat(w) not in seen]
    check(n, rc == 0 and not miss, 'not shown: %r' % miss)
for n, k, inside, outside in G:
    p = picture(k)
    check(n, all(filled(p, *a) > 25 for a in inside) and not any(filled(p, *a) > 5 for a in outside), [filled(p, *a) for a in inside + outside])
for q, r in WORDS:
    for at in ('HOME ', 'Question '):
        got = rows(R[at + q][1][-1])
        if at == 'Question ' and r in ('Inequalities Drawn',): continue      # (a note of the HOME search)
        check(at + 'search: ' + q, any(g.startswith(r) for g in got[:5]), got[:6])
for n, k, want in BAD: check(n, R[n][0] == 0 and flat(want) in flat(' '.join(t for x, y, t in R[n][1][-1])), [t for x, y, t in R[n][1][-1]][-4:])
check('+ off: none of it', not any(r in t for r in ('Venn Diagram', 'Mean, SD', 'Two-Way', 'Model:') for w in OFF for s in R['off ' + w][1] for x, y, t in s))
print('passed %d of %d' % (passed, total))
