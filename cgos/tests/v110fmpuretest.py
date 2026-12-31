#!/usr/bin/env python3
"""V110FMPURE: Further Maths Core Pure (OCR B MEI H645, Y420) from HOME, as a student with the question and the calculator
types it.    tests/v110fmpuretest.py [-v]                     COST_SIM=path: another build
1. the parts of June 2023, 2024 and 2025: the keys as they were pressed (HOME, 0 for Solve a Question, the question's own
   words, the values as printed), then DOWN to the end of the result; the mark scheme's answer and method lines must all
   be there (v110fmpure_check.py works the same answers out with SymPy);
2. a Further question's words find its type first, and an A-level question's words list A-level types first;
3. + off (SIM_VANILLA=1): none of it.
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
       b'\x9c': '°', b'\x10': '≤', b'\x12': '≥', b'\xe5\xd1': '₁', b'\xe5\xd2': '₂', b'\x7f\x50': 'i', b'\xe6\x40': 'α', b'\xe6\xbb': '∫', b'\xe5\xca': '⁻¹', b'\xe5\xc4': '⁴',
       b'\xe5\xc5': '⁵', b'\xe5\xc6': '⁶', b'\xe5\xc9': '⁹', b'\x90': 'x', b'\xe5\xde': 'ₙ'}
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


# 1. (the part, the keys, what the result must show)
Q = [
    ("Jun23 q1bi", "0 SQRT 9 7 4 RPAR SQUARE PLUS DOT 8 1 7 FRAC SQUARE 6 EXE FRAC 5 PLUS SHIFT 9 SQRT 3 RIGHT DOWN 2 MINUS SHIFT 9 SQRT 3 RIGHT RIGHT EXE EXE EXE EXE",
     ["z = ((5+√(3)i)(2+√(3)i))÷((2-√(3)i)(2+√(3)i))","z = 1+√(3)i","|z| = √(1²+√(3)²) = 2","arg(z) = (π)÷(3)"]),
    ("Jun23 q1a", "0 SQRT 9 7 4 RPAR SQUARE PLUS DOT 8 1 7 FRAC SQUARE 6 EXE ALPHA XTT PLUS ALPHA FRAC SHIFT 9 EXE EXE ALPHA 0 SHIFT CATALOG SQRT 9 8 TAN EXE ALPHA 0 RIGHT EXE EXE",
     ["= (a-bi)(a+bi)","Value=a²+b²","It is real"]),
    ("Jun23 q4", "0 7 XTT SQRT RPAR XTT 1 6 COS 8 EXE SQRT 1 PLUS 2 XTT RIGHT EXE EXE EXE SQRT 5 RIGHT EXE EXE",
     ["f''(0) = -1","1+x-(x²)÷(2)","Valid: -(1)÷(2)<x<(1)÷(2)","√(5) is about (143)÷(64)"]),
    ("Jun23 q5", "0 MUL COS PLUS DIV SIN DOT 6 9 9 DIV MUL DOWN DOWN DOWN EXE ALPHA 0 POW 6 RIGHT SHIFT LPAR MINUS 6 4 EXE EXE NEXTTAB",
     ["z⁶ = 64e^(iπ)","r⁶ = 64, so r = 2","6θ = π+2kπ","z = 2e^(i(π)÷(6)) = √(3)+i","(a regular hexagon)","6 points, angle (π)÷(3) apart"]),
    ("Jun23 q6", "0 7 XTT DIV 6 COS SQRT SQUARE MUL EXE 0 COMMA 1 EXE 1 COMMA 0 EXE EXE 2 COMMA 0 EXE 0 COMMA 1 EXE EXE EXE",
     ["MN = [[0,1][1,0]][[2,0][0,1]] = [[0,1][2,0]]","NM = [[0,2][1,0]]","They do not commute","Reflection in y=x","Stretch parallel to the","x-axis, scale factor 2"]),
    ("Jun23 q7", "0 4 9 RPAR XTT 6 EXE ALPHA XTT LPAR 1 MINUS 2 SIN SHIFT 2 RPAR RPAR EXE EXE EXE EXE",
     ["θ = (π)÷(2), r = -a","sin(θ) = (1)÷(2)","Inner loop (r<0):","(π)÷(6) < θ < (5π)÷(6)"]),
    ("Jun23 q8", "0 POW COS 2 COS MUL COS FRAC RPAR SQUARE DOT FRAC MINUS EXE 8 POW ALPHA 8 RIGHT MINUS 3 POW ALPHA 8 RIGHT EXE 5 EXE EXE",
     ["f(1) = 5 = 5×1: true for n=1","f(k+1) = 8×8^(k)-3×3^(k)","= 5(8^(k)+3m)","So if it is true for n=k, it is true for n=k+1","It is true for n=1, so it is true for all n≥1"]),
    ("Jun23 q10", "0 6 9 9 DIV MUL DOT XTT RPAR 4 SIN XTT DOT FRAC SQUARE DIV XTT EXE XTT POW 3 RIGHT MINUS 4 XTT SQUARE PLUS 7 XTT PLUS ALPHA SQRT SHIFT LPAR 0 EXE ALPHA XTT COMMA ALPHA FRAC COMMA ALPHA XTT PLUS ALPHA FRAC EXE EXE EXE EXE EXE",
     ["Sum of roots: 2a+2b=4","Root 1-√(2)i","Root 1+√(2)i","Root 2","c = -6"]),
    ("Jun23 q3", "0 7 SQUARE DIV SIN 9 POW DOT 9 EXP DOT POW COS EXP EXP SQUARE 6 SQUARE 8 SQRT SQUARE MUL EXE FRAC 1 DOWN ALPHA 6 LPAR ALPHA 6 PLUS 2 RPAR RIGHT EXE EXE EXE NEXTTAB",
     ["r = 0: A = (1)÷(2)","r = 1: (1)÷(2)-(1)÷(6)","r = n: (1)÷(2n)-(1)÷(2n+4)","Left over: (3)÷(4)-(1)÷(2(n+1))-(1)÷(2(n+2))","Sum to infinity = (3)÷(4)"]),
    ("Jun23 q11", "0 COS 8 DIV SQUARE COMMA 6 XTT DIV COS 8 COMMA DOT EXP XTT SQRT DIV 9 6 EXE DOWN DOWN SHIFT CATALOG SQRT 9 MUL SIN EXE XTT RIGHT EXE MINUS 2 SHIFT CATALOG MUL COS 8 SIN EXE XTT RIGHT EXE SHIFT CATALOG SQRT 9 MUL SIN EXE XTT RIGHT EXE 0 EXE 1 EXE EXE DOWN EXE EXE",
     ["dy/dx-(2sinh(x))÷(cosh(x))y = 1","= (1)÷(cosh(x)²)","(1)÷(cosh(x)²)×y = tanh(x)+c","c = 1","y=cosh(x)²(tanh(x)+1)"]),
    ("Jun23 q12", "0 7 1 RPAR DIV COS 4 RPAR SQUARE DOT XTT 8 COMMA RPAR SQUARE MUL EXE SIN SHIFT 2 RPAR POW 5 RIGHT EXE EXE",
     ["z^(n)-(1)÷(z^(n)) = 2i sin nθ","= z⁵-5z³+10z-(10)÷(z)+(5)÷(z³)-(1)÷(z⁵)","sin(θ)⁵ = (1)÷(16)sin 5θ-(5)÷(16)sin 3θ+(5)÷(8)sin θ"]),
    ("Jun23 q15", "0 SQUARE 2 XTT RPAR 1 XTT DIV SQUARE DOT COS 8 DIV SQUARE COMMA 6 XTT RPAR EXE FRAC 1 DOWN SQRT 1 PLUS 2 XTT MINUS XTT SQUARE RIGHT RIGHT COMMA XTT COMMA 1 COMMA 2 EXE TOOLS EXE",
     ["-x²+2x+1 = 2-(x-1)²","a = √(2), u = x-1","=(π)÷(4)"]),
    ("Jun23 q2", "0 XTT 8 COMMA RPAR SQUARE DOT FRAC SQUARE DIV 3 SQUARE SQUARE 8 DOT RPAR COS 8 SQUARE DOT XTT 8 POW DOT 4 RPAR XTT 8 SQUARE EXE DOWN DOWN LPAR 3 COMMA 2 COMMA 1 RPAR EXE DOWN DOWN MINUS XTT PLUS 3 ALPHA MINUS PLUS 2 ALPHA 0 SHIFT LPAR 5 EXE EXE NEXTTAB",
     ["Normal n = (-1, 3, 2)","cosα = (5)÷(√(14)×√(14)) = (5)÷(14)","θ = 20.92483243°"]),
    ("Jun23 q13", "0 XTT 6 COMMA XTT 8 POW EXE SHIFT CATALOG 7 9 POW 1 RPAR 1 MUL EXE ALPHA 0 RIGHT SHIFT CATALOG DOWN DOWN DOWN DOWN DOWN EXE SQRT 5 RIGHT EXE SHIFT CATALOG 7 9 POW 1 RPAR 1 MUL EXE ALPHA 0 PLUS 2 MINUS 4 SHIFT 9 RIGHT SHIFT CATALOG DOWN DOWN DOWN DOWN EXE SHIFT CATALOG 7 9 POW 1 RPAR 1 MUL EXE ALPHA 0 MINUS 2 MINUS 6 SHIFT 9 RIGHT EXE EXE",
     ["x²+y² = 5","Line: y = -2x+5","Discriminant = 0","So the only value is z = 2+i"]),
    ("Jun23 q14", "0 DIV SIN 6 SQUARE SQUARE DOT 4 RPAR XTT 8 SQUARE MUL EXE ALPHA LPAR XTT MINUS ALPHA 0 SHIFT LPAR 2 EXE MINUS XTT PLUS ALPHA LPAR ALPHA MINUS PLUS 2 ALPHA 0 SHIFT LPAR 1 EXE 2 ALPHA LPAR XTT PLUS 2 ALPHA MINUS PLUS 3 ALPHA 0 SHIFT LPAR 0 EXE EXE EXE",
     ["= 5k²-4k+2","= 16-4×5×2 = -24","so det is never 0","x = (6k-10)÷(5k²-4k+2)","y = (13k+6)÷(5k²-4k+2)","z = (-4k²-2k-4)÷(5k²-4k+2)"]),
    ("Jun23 q16", "0 SQUARE 5 1 COS POW COS MUL DIV XTT 8 DIV DOT 4 RPAR XTT 8 SQUARE DOT RPAR COS 8 SQUARE EXE LPAR 4 COMMA 1 COMMA 0 RPAR EXE DOWN DOWN FRAC XTT MINUS 3 DOWN 2 RIGHT SHIFT LPAR FRAC ALPHA MINUS MINUS 1 DOWN ALPHA FRAC RIGHT SHIFT LPAR FRAC ALPHA 0 PLUS 5 DOWN 3 RIGHT EXE DOWN 2 XTT PLUS ALPHA MINUS PLUS 2 ALPHA 0 SHIFT LPAR 0 EXE EXE NEXTTAB",
     ["= (|9|)÷(3) = 3","CA×d = (-5b, 7, b)","= (√(26b²+49))÷(√(b²+13))","b = -2","b = 2"]),
    ("Jun23 q17", "0 MUL 4 SQUARE SQRT COS SQUARE MUL EXE ALPHA LPAR XTT MINUS ALPHA XTT ALPHA MINUS EXE ALPHA LPAR ALPHA MINUS MINUS ALPHA FRAC XTT EXE EXE EXE EXE EXE",
     ["x'' = kx'-a(ky-bx)","so x''-2kx'+(k²-ab)x = 0","m = k+n or m = k-n"]),
    ("Jun23 q17c", "0 MUL 4 SQUARE SQRT COS SQUARE MUL EXE 0 DOT 0 1 5 XTT MINUS 0 DOT 0 4 ALPHA MINUS EXE 0 DOT 0 1 5 ALPHA MINUS MINUS 0 DOT 0 1 XTT EXE 5 0 0 EXE 3 0 0 EXE 2 5 EXE EXE",
     ["a = -50, b = 550","x=550e^(-(t)÷(200))-50e^((7t)÷(200))","y=275e^(-(t)÷(200))+25e^((7t)÷(200))","x=365.4295317","t = 25ln((11)÷(3)) = 32.4820746","t = 25ln(11) = 59.94738182"]),
    ("Jun23 q9", "0 6 9 9 DIV DOT 7 SQUARE XTT 8 DOT MUL 5 1 XTT 6 SQUARE EXE EXE DOWN DOWN EXE ALPHA XTT SIN ALPHA 8 XTT RPAR EXE 0 EXE FRAC 2 SHIFT 7 DOWN ALPHA 8 RIGHT EXE EXE EXE",
     ["Squared: a²sin(nx)²","(1)÷(2)-(cos(2nx))÷(2)","Mean = (πa²)÷(n)÷(2π)÷(n) = (a²)÷(2)","RMS=(√(2)a)÷(2)"]),
    ("Jun24 q1", "0 MUL COS 8 COMMA RPAR SQUARE DOT EXP 6 XTT SQRT DIV COS 9 8 DOWN DOWN DOWN DOWN EXE FRAC 1 DOWN LPAR ALPHA 6 PLUS 1 RPAR LPAR ALPHA 6 PLUS 2 RPAR RIGHT EXE EXE EXE NEXTTAB",
     ["r = 1: (1)÷(2)-(1)÷(3)","= (1)÷(2)-(1)÷(n+2)","As one fraction: (n)÷(2(n+2))"]),
    ("Jun24 q2ai", "0 7 9 POW 1 RPAR 1 MUL DOT XTT 6 COMMA 1 7 SQUARE 8 DIV DOT EXP 9 6 7 EXE MINUS 1 PLUS SHIFT 9 EXE MINUS 2 MINUS SHIFT 9 EXE ALPHA 0 MINUS ALPHA 3 EXE EXE",
     ["Value=1+2i"]),
    ("Jun24 q2aii", "0 7 9 POW 1 RPAR 1 MUL DOT XTT 6 COMMA 1 7 SQUARE 8 DIV DOT EXP 9 6 7 EXE MINUS 1 PLUS SHIFT 9 EXE MINUS 2 MINUS SHIFT 9 EXE FRAC ALPHA 0 DOWN ALPHA 3 RIGHT EXE EXE",
     ["(e) z/w=(1-3i)÷(5)","so Re = (1)÷(5), Im = -(3)÷(5)"]),
    ("Jun24 q3", "0 6 9 9 DIV MUL DOT XTT DOT FRAC DOT SQRT DOWN DOWN DOWN DOWN EXE 2 XTT POW 3 RIGHT MINUS 2 XTT SQUARE PLUS 8 XTT MINUS 1 5 SHIFT LPAR 0 EXE EXE EXE ALPHA XTT SQUARE PLUS ALPHA FRAC SQUARE PLUS ALPHA SQRT SQUARE EXE EXE EXE",
     ["Sum of roots = -(b)÷(a) = 1","Sum of pairs = (c)÷(a) = 4","a²+b²+c² = (a+b+c)²-2(ab+ac+bc)","= -7"]),
    ("Jun24 q4", "0 MUL 9 RPAR COS POW DOT 9 EXP DOT 6 SQUARE 2 9 RPAR 1 DIV COS 9 8 EXE EXE DOWN DOWN DOWN EXE FRAC 1 DOWN SQRT ALPHA LPAR SQUARE PLUS XTT SQUARE RIGHT RIGHT EXE 0 EXE ALPHA LPAR EXE 1 EXE EXE",
     ["Squared: (1)÷(x²+k²)","Integral = (tan⁻¹((x)÷(k)))÷(k)","V = (π²)÷(4k)","k = (π²)÷(4)"]),
    ("Jun24 q6a", "0 XTT 6 COMMA XTT 8 POW DOT POW COS XTT COMMA 6 XTT 7 MUL EXE SHIFT CATALOG 7 9 POW 1 RPAR 1 MUL EXE ALPHA 0 MINUS 1 MINUS 2 SHIFT 9 RIGHT SHIFT CATALOG DOWN DOWN DOWN DOWN DOWN EXE 4 EXE EXE EXE",
     ["Circle","centre (1, 2)","radius 4"]),
    ("Jun24 q7", "0 COS 7 4 6 9 4 SQUARE 6 DOT COS 8 DIV SQUARE COMMA 6 XTT RPAR EXE DOWN FRAC 1 DOWN LPAR XTT MINUS 2 RPAR POW FRAC 1 DOWN 3 RIGHT RIGHT RIGHT EXE 1 EXE 2 EXE EXE EXE",
     ["Improper: the function has no value at x = 2","Integral from 1 to a = (3(a-2)^((2)÷(3)))÷(2)-((3)÷(2))","Integral=-(3)÷(2)"]),
    ("Jun24 q8", "0 7 XTT DIV 6 COS PLUS EXE 1 COMMA ALPHA 7 EXE 0 COMMA 1 EXE EXE EXE EXE EXE EXE",
     ["Shear","x-axis fixed","Every line y = c"]),
    ("Jun24 q8c", "0 4 6 9 2 SQUARE DOWN DOWN DOWN DOWN DOWN EXE 1 COMMA ALPHA 7 EXE 0 COMMA 1 EXE EXE 1 COMMA ALPHA 8 MUL ALPHA 7 EXE 0 COMMA 1 EXE EXE EXE",
     ["which is M: true for n=1","M^(k+1) = M^k M = [[1,km][0,1]][[1,m][0,1]]","= [[1,m(k+1)][0,1]]"]),
    ("Jun24 q9", "0 4 9 RPAR XTT 6 DOT SQUARE 5 1 XTT DIV COS 9 8 EXE ALPHA XTT SIN 3 SHIFT 2 RPAR EXE 0 EXE SHIFT 7 EXE EXE",
     ["r² = (a²)÷(2)-(a²cos(6θ))÷(2)","One loop=(πa²)÷(12)"]),
    ("Jun24 q10", "0 7 XTT SQRT RPAR XTT 1 6 COS 8 DOT MUL SQUARE 6 COS SQUARE MUL EXE SHIFT EXP 1 PLUS XTT POW 3 RIGHT RPAR EXE EXE EXE SHIFT EXP 1 DOT 1 2 5 RPAR EXE EXE",
     ["x³-(x⁶)÷(2)+(x⁹)÷(3)","Valid: -1<x≤1","ln((9)÷(8)) is about (181)÷(1536)"]),
    ("Jun24 q11", "0 MUL SIN 9 6 DIV SQUARE MUL DIV DOT POW COS MUL DIV XTT 8 SQRT SQUARE EXE LPAR 8 COMMA 4 COMMA 5 RPAR EXE EXE EXE FRAC XTT MINUS 2 DOWN 3 RIGHT SHIFT LPAR FRAC ALPHA MINUS DOWN 2 RIGHT SHIFT LPAR FRAC ALPHA 0 PLUS 3 DOWN 4 RIGHT EXE EXE 2 XTT MINUS ALPHA MINUS PLUS 2 ALPHA 0 SHIFT LPAR 4 EXE EXE NEXTTAB",
     ["In the plane: -2+12t = 4, so t = (1)÷(2)","They meet at ((7)÷(2), 1, -1)","= (|18|)÷(3) = 6","θ = 47.96888623°","The same t each time: A is on the line","Check=6"]),
    ("Jun24 q12a", "0 SQRT 9 MUL SIN DOT MUL COS 8 SIN EXE SHIFT CATALOG SQRT 9 MUL SIN EXE ALPHA DIV RIGHT MINUS 2 SHIFT CATALOG MUL COS 8 SIN EXE ALPHA DIV RIGHT SHIFT LPAR 0 EXE EXE",
     ["x = (ln(3))÷(2)"]),
    ("Jun24 q12b", "0 DIV XTT 8 COMMA SQUARE 8 DIV DOT 4 XTT 6 XTT 7 SQUARE DIV 6 COS SQRT EXE 2 SHIFT CATALOG SQRT 9 MUL SIN EXE ALPHA DIV RIGHT PLUS SHIFT CATALOG MUL COS 8 SIN EXE ALPHA DIV RIGHT EXE SHIFT CATALOG SQRT 9 MUL SIN EXE ALPHA DIV RIGHT MINUS 2 SHIFT CATALOG MUL COS 8 SIN EXE ALPHA DIV RIGHT EXE 0 EXE EXE EXE EXE",
     ["Gradient=-2","Tangent: y=-2x+5"]),
    ("Jun24 q13", "0 MUL 1 7 DOT DIV 9 DOT COS 8 EXP COS 8 COS DIV MINUS DOWN DOWN DOWN DOWN EXE FRAC 1 DOWN 3 RIGHT POW ALPHA 6 RIGHT SIN ALPHA 6 SHIFT 2 RPAR EXE 1 EXE EXE EXE",
     ["First term (1)÷(3)e^(iθ)","= (e^(iθ))÷(3-e^(iθ))","S = (3sin(θ))÷(10-6cos(θ))"]),
    ("Jun24 q14a", "0 COMMA SQUARE 8 SQUARE 6 XTT RPAR DOT MUL 9 RPAR 1 DIV COS 9 8 EXE DOWN 1 EXE 1 EXE MINUS 2 EXE 1 2 EXP MINUS XTT RIGHT EXE EXE EXE EXE EXE EXE EXE EXE",
     ["m = 1 or m = -2","p = -6","y = ae^(x)+(b)÷(e^(2x))-(6)÷(e^(x))"]),
    ("Jun24 q14b", "0 COMMA SQUARE 8 SQUARE 6 XTT RPAR DOT MUL 9 RPAR 1 DIV COS 9 8 EXE DOWN 1 EXE 1 EXE MINUS 2 EXE 1 2 EXP MINUS XTT RIGHT EXE 0 EXE EXE 0 EXE EXE DOWN EXE EXE EXE",
     ["so a = 0","a = 0, b = 3","y = (3)÷(e^(2x))-(6)÷(e^(x))","x = -ln(2)"]),
    ("Jun24 q15", "0 DIV SIN 6 SQUARE SQUARE DOT 4 RPAR XTT 8 SQUARE MUL EXE XTT PLUS ALPHA LPAR ALPHA MINUS PLUS 3 ALPHA 0 SHIFT LPAR 1 EXE 3 XTT PLUS 4 ALPHA MINUS PLUS 2 ALPHA 0 SHIFT LPAR 3 EXE XTT PLUS 3 ALPHA MINUS MINUS ALPHA 0 SHIFT LPAR MINUS ALPHA LPAR EXE EXE",
     ["One point, unless","k = -1","y does not depend on k","consistent, so they share a line: a sheaf"]),
    ("Jun24 q16", "0 COS 7 4 6 9 4 SQUARE 6 DOT COS 8 DIV SQUARE COMMA 6 XTT RPAR EXE DOWN FRAC 1 DOWN SQRT XTT SQUARE PLUS XTT PLUS 1 RIGHT RIGHT EXE 0 EXE 1 EXE EXE EXE",
     ["x²+x+1 = (x+(1)÷(2))²+(3)÷(4)","Integral=ln((3+2√(3))÷(3))"]),
    ("Jun24 q17a", "0 RPAR COS DIV 6 SQUARE MUL DOT MUL XTT RPAR DIV EXE 1 0 0 0 COMMA 0 COMMA 5 COMMA 1 0 EXE TOOLS EXE",
     ["Volume at time t: 1000-5t","Rate in: 10","Rate of change = rate in - rate out"]),
    ("Jun24 q17b", "0 COMMA SQUARE 8 SQUARE 6 XTT RPAR DOT MUL 9 RPAR 1 DIV COS 9 8 EXE EXE DOWN DOWN EXE DOWN 1 EXE FRAC 1 DOWN 2 0 0 MINUS ALPHA DIV RIGHT EXE 1 0 EXE 0 EXE 0 EXE EXE EXE EXE EXE EXE",
     ["= (1)÷(200-t)","(1)÷(200-t)×x = -10ln(-t+200)+c","x=10ln((200)÷(200-t))(-t+200)","t = 200-(200)÷(e)","then x = (2000)÷(e)"]),
    ("Jun24 q17c", "0 MUL DIV XTT DIV COS 9 8 XTT 6 MINUS EXE 1 0 LPAR 2 0 0 MINUS XTT RPAR SHIFT EXP FRAC 2 0 0 DOWN 2 0 0 MINUS XTT RIGHT RPAR EXE NEXTTAB",
     ["max (200-(200)÷(e), (2000)÷(e))"]),
    ("Jun24 q5", "0 2 SQUARE SQRT DIV 9 6 MUL DOT EXP COS 8 POW DOT XTT DOT XTT 8 POW DOT FRAC DOWN DOWN DOWN DOWN DOWN EXE LPAR MINUS 2 COMMA 1 COMMA 2 RPAR EXE LPAR ALPHA XTT COMMA 0 COMMA 1 RPAR EXE LPAR 1 COMMA ALPHA FRAC COMMA 3 RPAR EXE NEXTTAB",
     ["Middle: (2)(a)-(-2)(1) = 2a+2","so a = -3","so b = -4","sin θ = (√(26))÷(3×√(10))","θ = 32.51251732°","Triangle: half of it = (√(26))÷(2)"]),
    ("Jun24 q10c", "0 7 XTT SQRT RPAR XTT 1 6 COS 8 DOT MUL SQUARE 6 COS SQUARE MUL EXE SHIFT EXP 1 PLUS XTT POW 3 RIGHT RPAR EXE EXE EXE SHIFT EXP 9 RPAR EXE EXE",
     ["not valid there"]),
    ("Jun24 q6b", "0 XTT 6 COMMA XTT 8 POW DOT POW COS XTT COMMA 6 XTT 7 MUL EXE SHIFT CATALOG XTT 6 COMMA EXE ALPHA 0 PLUS SHIFT 9 RPAR SHIFT LPAR FRAC 1 DOWN 3 RIGHT SHIFT 7 EXE EXE EXE",
     ["Half-line","from (0, -1)","at angle (π)÷(3)"]),
    ("Jun24 q13b", "0 7 9 POW 1 RPAR 1 MUL DOT XTT 6 COMMA 1 7 SQUARE 8 DIV DOT EXP 9 6 7 EXE LPAR 3 MINUS EXP SHIFT 9 SHIFT 2 RIGHT RPAR LPAR 3 MINUS EXP MINUS SHIFT 9 SHIFT 2 RIGHT RPAR EXE EXE EXE EXE",
     ["Multiply out: 10-3e^(-θi)-3e^(θi)","z = 10-6cos(θ)"]),
    ("Jun25 q1", "0 SQRT 9 7 4 RPAR SQUARE PLUS DOT SQUARE 5 1 XTT DIV COS 9 8 EXE ALPHA 0 PLUS 2 SHIFT 9 SHIFT CATALOG SQRT 9 8 TAN EXE ALPHA 0 RIGHT PLUS 1 MINUS 4 SHIFT 9 SHIFT LPAR 0 EXE EXE NEXTTAB",
     ["Real parts: x+2y+1 = 0","Imaginary parts: 2x+y-4 = 0","x = 3, y = -2"]),
    ("Jun25 q2", "0 MUL SIN 9 6 DIV SQUARE MUL DIV DOT POW COS MUL DIV XTT 8 SQRT SQUARE EXE EXE EXE EXE EXE EXE 2 XTT MINUS ALPHA MINUS PLUS 2 ALPHA 0 SHIFT LPAR 5 EXE XTT PLUS 2 ALPHA MINUS PLUS ALPHA 0 SHIFT LPAR 8 EXE EXE NEXTTAB",
     ["n₁.n₂ = 2×1+(-1)×2+2×1","θ = 74.20683095°"]),
    ("Jun25 q3", "0 MUL COS 8 COMMA RPAR SQUARE DOT EXP 6 XTT SQRT DIV COS 9 8 DOWN DOWN DOWN DOWN EXE ALPHA 6 LPAR ALPHA 6 PLUS 2 RPAR EXE EXE EXE NEXTTAB",
     ["Sum = (1)÷(6)n(n+1)(2n+1)+2×(1)÷(2)n(n+1)","= (n(n+1)(2n+7))÷(6)"]),
    ("Jun25 q4", "0 7 XTT DIV 6 COS PLUS EXE ALPHA XTT COMMA 1 EXE 0 COMMA 1 EXE EXE 0 COMMA MINUS 1 EXE 1 COMMA ALPHA FRAC EXE EXE EXE",
     ["M⁻¹ = (1)÷(a)[[1,-1][0,a]]","N⁻¹ = [[b,1][-1,0]]","[[b,1][-1,0]][[1,-1][0,a]] = [[b,a-b][-1,1]]","(MN)⁻¹ = N⁻¹M⁻¹"]),
    ("Jun25 q5", "0 6 9 9 DIV MUL DOT XTT DOT FRAC DOT SQRT DOWN DOWN DOWN DOWN EXE 2 XTT POW 3 RIGHT MINUS 3 XTT PLUS 4 SHIFT LPAR 0 EXE EXE FRAC 1 DOWN 2 RIGHT LPAR ALPHA XTT PLUS 1 RPAR EXE EXE EXE EXE",
     ["so x = 2w-1","16w³-24w²+6w+5 = 0"]),
    ("Jun25 q6", "0 4 9 RPAR XTT 6 DOT SQUARE 5 1 XTT DIV COS 9 8 EXE LPAR XTT SQUARE PLUS ALPHA MINUS SQUARE RPAR SQUARE SHIFT LPAR XTT ALPHA MINUS EXE EXE EXE EXE",
     ["r² = (sin(2θ))÷(2)","Greatest r=(√(2))÷(2)","∫r²dθ = -(cos(2θ))÷(4)","One loop=(1)÷(4)"]),
    ("Jun25 q7a", "0 4 XTT 6 DIV COS XTT RPAR DOT EXP 6 XTT SQRT DIV COS 9 8 MUL EXE FRAC 1 DOWN XTT SQUARE MINUS 4 RIGHT EXE EXE EXE EXE EXE EXE EXE",
     ["(1)÷(4(x-2))-(1)÷(4(x+2))"]),
    ("Jun25 q7b", "0 COS 7 4 6 9 4 SQUARE 6 DOT COS 8 DIV SQUARE COMMA 6 XTT RPAR EXE DOWN FRAC 1 DOWN XTT SQUARE MINUS 4 RIGHT EXE 3 EXE EXE EXE EXE",
     ["As t gets large the first part goes to 0","Integral=(ln(5))÷(4)"]),
    ("Jun25 q9", "0 6 SQUARE COMMA 1 RPAR XTT 6 DOT 4 SQUARE 8 DIV XTT COMMA 9 8 EXE 5 EXE 1 EXE EXE EXE",
     ["1, w, w², w³, w⁴","z⁵ = 1","1+w+...+w⁴ = (1-w⁵)÷(1-w)","w = cos (2π)÷(5)+i sin (2π)÷(5)","= 2-2cos (2π)÷(5)","Side = 2 sin (π)÷(5)"]),
    ("Jun25 q10", "0 COS 7 4 6 9 4 SQUARE 6 DOT COS 8 DIV SQUARE COMMA 6 XTT RPAR EXE DOWN FRAC 2 DOWN XTT SQUARE MINUS XTT PLUS 1 RIGHT EXE 0 EXE FRAC 1 DOWN 2 RIGHT EXE EXE EXE",
     ["x²-x+1 = (x-(1)÷(2))²+(3)÷(4)","Integral=(2√(3)π)÷(9)"]),
    ("Jun25 q11a", "0 MUL SIN 9 6 DIV SQUARE MUL DIV DOT POW COS MUL DIV XTT 8 SQRT SQUARE EXE EXE EXE EXE FRAC XTT MINUS 3 DOWN ALPHA XTT RIGHT SHIFT LPAR FRAC ALPHA MINUS PLUS 1 DOWN ALPHA FRAC RIGHT SHIFT LPAR FRAC ALPHA 0 MINUS 2 DOWN 1 RIGHT EXE LPAR 2 COMMA 1 COMMA 3 RPAR PLUS DIV LPAR MINUS 1 COMMA 0 COMMA 2 RPAR EXE EXE EXE NEXTTAB",
     ["-a+2 = 0, so a = 2","t = -(1)÷(5), u = -(3)÷(5)","They meet at ((13)÷(5), 1, (9)÷(5))"]),
    ("Jun25 q11b", "0 MUL SIN 9 6 DIV SQUARE MUL DIV DOT POW COS MUL DIV XTT 8 SQRT SQUARE EXE EXE EXE EXE FRAC XTT MINUS 3 DOWN ALPHA XTT RIGHT SHIFT LPAR FRAC ALPHA MINUS PLUS 1 DOWN ALPHA FRAC RIGHT SHIFT LPAR FRAC ALPHA 0 MINUS 2 DOWN 1 RIGHT EXE LPAR 2 COMMA 1 COMMA 3 RPAR PLUS DIV LPAR MINUS 1 COMMA 4 COMMA 2 RPAR EXE EXE EXE NEXTTAB",
     ["a = -(1)÷(2)","b = 2","CA×d = (0, -1, 2)","= (√(5))÷(√(21))"]),
    ("Jun25 q12", "0 6 9 9 DIV MUL DOT XTT DOT FRAC DOT SQRT DOWN DOWN DOWN DOWN EXE ALPHA 0 POW 4 RIGHT MINUS ALPHA 0 POW 3 RIGHT PLUS ALPHA SQRT ALPHA 0 SQUARE PLUS ALPHA POW ALPHA 0 PLUS 1 8 SHIFT LPAR 0 EXE ALPHA XTT COMMA FRAC 2 DOWN ALPHA XTT RIGHT COMMA ALPHA FRAC COMMA MINUS ALPHA FRAC EXE EXE EXE EXE EXE",
     ["Root (1+√(7)i)÷(2)","Root (1-√(7)i)÷(2)","Root 3i","Root -3i","c = 11","d = -9"]),
    ("Jun25 q13a", "0 COMMA SQUARE 8 SQUARE 6 XTT RPAR DOT MUL 9 RPAR 1 DIV COS 9 8 EXE DOWN EXE XTT EXE MINUS 2 EXE 2 PLUS XTT SQUARE EXE 1 EXE 0 EXE EXE EXE EXE EXE EXE",
     ["= (1)÷(x²)","(1)÷(x²)×y = ln(x)-(1)÷(x²)+c","y=x²+x²ln(x)-1","x(2ln(x)+3) = 0","x = (1)÷(e^((3)÷(2)))"]),
    ("Jun25 q13b", "0 MUL DIV XTT DIV COS 9 8 XTT 6 MINUS DOT 4 9 COS 8 DIV EXE XTT SQUARE SHIFT EXP XTT RPAR PLUS XTT SQUARE MINUS 1 EXE EXE EXE EXE",
     ["min ((1)÷(e^((3)÷(2)))"]),
    ("Jun25 q14a", "0 SQRT 9 MUL SIN DOT MUL COS 8 SIN EXE SHIFT CATALOG SQRT 9 MUL SIN EXE XTT RIGHT SQUARE PLUS SHIFT CATALOG MUL COS 8 SIN EXE XTT RIGHT SQUARE SHIFT LPAR SHIFT CATALOG SQRT 9 MUL SIN EXE 2 XTT RIGHT EXE EXE",
     ["cosh(2x) = (1)÷(2e^(2x))+(e^(2x))÷(2)","The same as the left side: shown"]),
    ("Jun25 q14b", "0 7 XTT DIV 6 COS PLUS EXE SHIFT CATALOG SQRT 9 MUL SIN EXE XTT RIGHT COMMA SHIFT CATALOG MUL COS 8 SIN EXE XTT RIGHT EXE SHIFT CATALOG MUL COS 8 SIN EXE XTT RIGHT COMMA SHIFT CATALOG SQRT 9 MUL SIN EXE XTT RIGHT EXE EXE LPAR 0 COMMA 0 RPAR COMMA LPAR 1 COMMA 0 RPAR COMMA LPAR 0 COMMA 1 RPAR COMMA LPAR 1 COMMA 1 RPAR EXE EXE EXE EXE",
     ["All four sides are equal: a rhombus","Area = 1×1 = 1"]),
    ("Jun25 q15a", "0 7 9 POW 1 RPAR 1 MUL DOT XTT 6 COMMA 1 7 SQUARE 8 DIV DOT EXP 9 6 7 EXE LPAR 3 MINUS EXP 4 SHIFT 9 SHIFT 2 RIGHT RPAR LPAR 3 MINUS EXP MINUS 4 SHIFT 9 SHIFT 2 RIGHT RPAR EXE EXE EXE EXE",
     ["z = 10-6cos(4θ)"]),
    ("Jun25 q15b", "0 MUL 1 7 DOT DIV 9 DOT COS 8 EXP COS 8 COS DIV MINUS DOWN DOWN DOWN DOWN EXE LPAR FRAC 1 DOWN 3 RIGHT RPAR POW ALPHA 6 RIGHT COS LPAR 4 ALPHA 6 PLUS 1 RPAR SHIFT 2 RPAR EXE 0 EXE EXE EXE EXE",
     ["= (3e^(iθ))÷(3-e^(i4θ))","C = (9cos(θ)-3cos(3θ))÷(10-6cos(4θ))"]),
    ("Jun25 q16a", "0 COS 7 4 6 9 4 SQUARE 6 DOT COS 8 DIV SQUARE COMMA 6 XTT RPAR EXE DOWN FRAC XTT PLUS 3 DOWN SQRT XTT SQUARE PLUS 9 RIGHT RIGHT EXE 0 EXE 4 EXE EXE EXE",
     ["In one: 3ln(3) = ln(27)","or 2+ln(27)"]),
    ("Jun25 q16b", "0 MUL 9 RPAR COS POW DOT 9 EXP DOT 6 SQUARE 2 9 RPAR 1 DIV COS 9 8 EXE EXE DOWN DOWN DOWN EXE FRAC XTT PLUS 3 DOWN SQRT XTT SQUARE PLUS 9 RIGHT RIGHT EXE 0 EXE 4 EXE EXE EXE",
     ["Squared: (x²+6x+9)÷(x²+9)","Volume=π(6ln((5)÷(3))+4)"]),
    ("Jun25 q17a", "0 COMMA SQUARE 8 SQUARE 6 XTT RPAR DOT MUL 9 RPAR 1 DIV COS 9 8 EXE EXE DOWN DOWN DOWN EXE DOWN 1 EXE 0 DOT 2 EXE 4 EXE 0 EXE 0 EXE EXE DOWN 5 EXE EXE",
     ["h=20-(20)÷(e^((t)÷(5)))","Greatest: h=20","= 12.64241118"]),
    ("Jun25 q17b", "0 COMMA SQUARE 8 SQUARE 6 XTT RPAR DOT MUL 9 RPAR 1 DIV COS 9 8 EXE EXE DOWN DOWN DOWN EXE 1 EXE 0 DOT 3 EXE 0 DOT 0 2 EXE 0 DOT 4 EXE 0 EXE 0 EXE 2 DOT 9 EXE DOWN 5 EXE EXE EXE",
     ["m = -(1)÷(10) or m = -(1)÷(5)","p = 20","a = -11, b = -9","= 10.01724777"]),
    ("Jun25 q8", "0 8 DIV SIN DOT POW SQUARE 6 COS 2 XTT DIV COS 2 SQUARE DOT COS 8 POW 1 SQRT DIV COS 9 8 EXE SHIFT EXP 1 PLUS XTT RPAR EXE FRAC LPAR MINUS 1 RPAR POW ALPHA 8 PLUS 1 RIGHT LPAR ALPHA 8 MINUS 1 RPAR SHIFT CATALOG EXP XTT SQRT DIV 9 6 COS XTT RPAR EXE DOWN LPAR 1 PLUS XTT RPAR POW ALPHA 8 RIGHT RIGHT EXE EXE",
     ["The formula gives ((-1)^(1+1)(1-1)!)÷(x+1)","= (-1)^(k+2)k!(x+1)^(-k-1)","nth derivative at x=0: (-1)^(n+1)(n-1)!","f(x) = x-(x²)÷(2)+(x³)÷(3)-(x⁴)÷(4)+..."]),
    ("Jun25 q14c", "0 SQRT 9 MUL SIN DOT MUL COS 8 SIN EXE SQRT SHIFT CATALOG MUL COS 8 SIN EXE XTT RIGHT SQUARE PLUS SHIFT CATALOG SQRT 9 MUL SIN EXE XTT RIGHT SQUARE RIGHT SHIFT LPAR 2 EXE EXE",
     ["x=ln((√(6)+√(10))÷(2))"]),
]
# 2. a question's words, the row they find first
WORDS = [
    ("complex number", "Further: Complex Numbers"),
    ("argand diagram", "Further: Argand"),
    ("locus", "Further: Argand"),
    ("regular pentagon", "Further: Regular Polygon"),
    ("hexagon", "Further: "),
    ("determinant", "Further: Matrices"),
    ("invariant lines", "Further: Matrices"),
    ("unit square", "Further: Matrices"),
    ("three planes", "Further: Three Planes"),
    ("angle between planes", "Further: 3D Lines"),
    ("vector product", "Further: Vector Product"),
    ("polar curve", "Further: Polar"),
    ("divisible", "Further: Induction, Div"),
    ("induction matrix", "Further: Induction, Matrix"),
    ("nth derivative induction", "Further: Induction, Der"),
    ("method of differences", "Further: Sum of a Series"),
    ("maclaurin", "Further: Maclaurin"),
    ("alpha beta", "Further: Roots"),
    ("integrating factor", "Further: Differential"),
    ("auxiliary equation", "Further: Differential"),
    ("root mean square", "Further: Integral"),
    ("volume of revolution", "Further: Integral"),
    ("de moivre", "Further: de Moivre"),
    ("hyperbolic", "Further: Hyperbolic"),
    ("coupled", "Further: dx/dt"),
]
ALEVEL = ["stationary point","solve the equation","area under the curve","tangent","partial fractions","binomial expansion","trig equation","vectors","differential equation","geometric series","integral","roots","line","distance","angle"]
rows = lambda d: [t for x, y, t in sorted(d, key=lambda r: r[1]) if x in SL.XS and y >= SL.Y0]
jobs = {}
for n, k, w in Q: jobs[n] = (k + ' DOWN' * 110, False)
for q in [q for q, r in WORDS] + ALEVEL:
    jobs['HOME ' + q] = ('SHIFT CATALOG ' + WORD(q), False)
    jobs['Question ' + q] = ('0 ' + WORD(q), False)
# a letter where only a number will do: said so, at once (it never came back, or showed "?")
BAD = [('C+iS from r=K', '0 ' + WORD('sum to infinity') + ' DOWN DOWN DOWN EXE FRAC 1 DOWN 3 RIGHT POW ALPHA 6 RIGHT SIN ALPHA 6 SHIFT 2 RPAR EXE ALPHA LPAR EXE NEXTTAB', 'whole number'),
       ('dx/dt at t=K', '0 ' + WORD('coupled') + ' EXE ALPHA MINUS EXE XTT EXE 1 EXE 2 EXE ALPHA LPAR EXE EXE', 'a number'),
       ('y at x=K', '0 ' + WORD('integrating factor') + ' EXE DOWN DOWN 1 EXE 2 EXE 4 EXE 0 EXE 1 EXE EXE DOWN ALPHA LPAR EXE EXE', 'a number')]
for n, k, want in BAD: jobs[n] = (k, False)
jobs['vanilla'] = ('0 ' + WORD('MATRICES'), True)
with ThreadPoolExecutor(os.cpu_count() or 4) as ex: R = dict(zip(jobs, ex.map(lambda j: run(*j), jobs.values())))
for n, k, want in Q:
    rc, segs = R[n]
    seen = flat(' '.join(t for s in segs[len(k.split()) - 1:] for x, y, t in s))
    miss = [w for w in want if flat(w) not in seen]
    check(n, rc == 0 and not miss, 'not shown: %r' % miss)
for q, r in WORDS:
    for at in ('HOME ', 'Question '):      # (HOME: Casio's own Det() and the functions for the word can come first)
        got = [full(t) for t in rows(R[at + q][1][-1])]
        check(at + 'search: ' + q, any(g.startswith(r) for g in got[:2 if at == 'HOME ' else 1]), got[:3])
for q in ALEVEL:                            # (Further rows come after the A-level ones)
    for at in ('HOME ', 'Question '):
        got = [full(t) for t in rows(R[at + q][1][-1])]
        check(at + 'search, A-level first: ' + q, got and not got[0].startswith('Further'), got[:3])
for n, k, want in BAD: check(n, R[n][0] == 0 and any(want in t for x, y, t in R[n][1][-1]), [t for x, y, t in R[n][1][-1]][-4:])
check('+ off: none of it', not any('Further' in t for s in R['vanilla'][1] for x, y, t in s))
print('passed %d of %d' % (passed, total))
