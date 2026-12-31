#!/usr/bin/env python3
"""V110FMMECH: Further Maths Mechanics (OCR B MEI H645, Y421 Major and Y431 Minor) from HOME, as a student with the
question and the calculator types it.    tests/v110fmmechtest.py [-v]                     COST_SIM=path: another build
1. parts of the papers of 2019 to 2025: the keys as they were pressed (HOME, 0 for Solve a Question, the question's own
   words, the values as printed), then DOWN to the end of the result; the mark scheme's answer and method lines must all
   be there (v110fmmech_check.py works the same answers out with SymPy);
2. a Further question's words find its type first, and an A-level question's words list A-level types first;
3. values that can't be: a message that says what is wrong, never a wrong answer;
4. + off (SIM_VANILLA=1): none of it.
Prints 'passed N of M'."""
import os, re, subprocess, sys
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
       b'\xe5\xc5': '⁵', b'\xe5\xc6': '⁶', b'\xe5\xc9': '⁹', b'\x90': 'x', b'\xe5\xde': 'ₙ',
       b'\xe6\x4a': 'λ', b'\xe6\x4b': 'μ', b'\xe6\x58': 'ω'}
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
    for part in re.split(r'\n(?=KEY )', p.stderr.decode('latin-1')):
        segs.append([(int(m.group(1)), int(m.group(2)), decode(m.group(3))) for m in re.finditer(r'^(?:TEXT|MATH|FIELD) (-?\d+) (-?\d+) (.*)$', part, re.M)])
    return p.returncode, segs
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
flat = lambda s: re.sub(r'\s+', '', s)


# 1. (the part, the keys, what the result must show)
Q = [
    ("Jun23 q1", "0 4 9 3 SQUARE 6 DOWN DOWN DOWN DOWN EXE 2 7 0 0 0 EXE 1 5 EXE 6 0 0 EXE 8 0 0 EXE NEXTTAB",
     ["Acceleration=1.5 m/s²", "D = (27000)÷(15) = 1800", "1800-600 = 800×a", "Greatest speed=45 m/s"]),
    ("Jun23 q2", "0 SQRT 9 RPAR RPAR COS POW SQUARE EXE 0 DOT 5 EXE 2 EXE 6 EXE 2 EXE 0 DOT 2 EXE DOWN DOWN DOWN DOWN DOWN EXE",
     ["0.5×6+2×2 = 0.5×(-0.2)+2×vB", "vB = 3.55", "e=0.9375", "e=0.8125"]),
    ("Jun23 q3", "0 SIN 9 6 COS 0 9 8 DIV XTT RPAR DOT SQRT COS 6 SQRT RPAR SQUARE EXE DOWN 0 DOT 2 EXE 0 DOT 7 5 EXE DOWN DOWN DOWN DOWN 1 5 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["15cos θ = 0.2g", "θ=82.49188188", "ω=10 rad/s", "KE=5.52896 J"]),
    ("Jun23 q4", "0 SQRT 9 1 4 RPAR SQUARE EXE EXE DOWN EXE 6 EXE 8 EXE DOWN DOWN DOWN DOWN 2 ALPHA XTT ALPHA FRAC COMMA 4 ALPHA FRAC ALPHA SQRT COMMA 3 ALPHA SQRT ALPHA POW COMMA 5 ALPHA POW ALPHA XTT EXE DOWN DOWN DOWN DOWN EXE DOWN EXE DOWN EXE",
     ["F=1.2 N", "up the page, A to C", "G=33.6 N m, clockwise"]),
    ("Jun23 q12ai", "0 SQUARE PLUS 4 RPAR XTT COS 8 DOT COS 7 4 1 RPAR MUL SQUARE DOWN EXE EXE DOWN EXE EXE",
     ["The spheres are smooth", "no friction between them", "at right angles to the surfaces that touch"]),
    ("Jun23 q5b", "0 POW COS 7 SQUARE 8 MUL COS 9 8 XTT RPAR DOT XTT 8 XTT RPAR MINUS MUL COS MUL EXE ALPHA DIV SHIFT LPAR FRAC ALPHA 7 ALPHA 1 DOWN ALPHA EXP RIGHT MINUS FRAC ALPHA LPAR ALPHA 7 ALPHA 1 SQUARE DOWN 2 ALPHA EXP SQUARE RIGHT PLUS FRAC 2 DOWN 3 RIGHT ALPHA LPAR SQUARE ALPHA 7 POW ALPHA XTT RIGHT ALPHA 1 POW ALPHA FRAC RIGHT ALPHA EXP POW ALPHA SQRT RIGHT EXE ALPHA 7 EXE DOWN ALPHA DIV EXE ALPHA 1 EXE DOWN ALPHA EXP EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["[k] = MT", "M:  0 = a+c+2", "L:  0 = b+c", "a = 1", "b = 3", "c = -3"]),
    ("Jun23 q6", "0 4 9 MUL COS DIV COS 9 8 DOT 2 SQUARE SQRT DIV 9 6 DOWN DOWN DOWN EXE DOWN 2 ALPHA DIV SQUARE MINUS 1 2 ALPHA DIV PLUS 6 EXE ALPHA DIV POW 3 RIGHT PLUS 3 ALPHA DIV SQUARE MINUS 8 ALPHA DIV EXE DOWN DOWN DOWN DOWN SHIFT 9 MINUS 4 ALPHA TAN EXE DOWN 2 0 DOT 2 EXE DOWN DOWN DOWN DOWN EXE",
     ["v=4(t-3)i+(3t²+6t-8)j", "a=4i+6(t+1)j", "t=2 s", "t=2.3 s", "Speed then=16.4924225"]),
    ("Jun23 q7", "0 3 9 6 LPAR DOT SQUARE 8 SQUARE 6 COMMA MINUS DOT 4 6 COS 8 SQRT COS 4 RPAR SQUARE DOWN EXE 2 EXE 3 0 EXE FRAC 1 DOWN 2 SQRT 3 RIGHT RIGHT EXE 4 EXE 0 EXE 1 DOT 7 5 EXE DOWN DOWN DOWN DOWN EXE",
     ["Work done = F×d =", "d=0.375 m", "Give the rope a mass"]),
    ("Jun23 q8", "0 SQRT SQUARE 8 DIV 6 SQUARE DOT 9 EXP DOT 7 XTT MUL MUL DOWN EXE DOWN SQRT 3 XTT PLUS 4 RIGHT EXE 0 EXE 4 EXE DOWN DOWN DOWN LPAR ALPHA LPAR COMMA 0 RPAR COMMA LPAR 4 COMMA 0 RPAR COMMA LPAR 4 COMMA 4 RPAR EXE FRAC 3 DOWN 2 RIGHT EXE NEXTTAB",
     ["(45k²+180k+416)÷(135k+300)", "(12k+42)÷(9k+20)", "No: k=8 is not from 0 to 4"]),
    ("Jun23 q9", "0 4 6 9 TAN SQUARE SQRT DIV SQUARE POW DOT 4 RPAR XTT 8 SQUARE DOT COS 8 SQRT RPAR COS 8 SQUARE POW EXE 2 0 EXE TAN SHIFT 2 RPAR SHIFT LPAR 3 DIV 4 EXE DOWN TAN SHIFT 2 RPAR SHIFT LPAR 5 DIV 1 2 EXE DOWN 1 0 EXE DOWN DOWN EXE",
     ["t = 2.6", "Along the slope=6 m/s", "At right angles=-12 m/s", "Distance=28.6 m", "up to 86.05481377"]),
    ("Jun23 q10a", "0 FRAC 9 3 RPAR DOWN EXE DOWN DOWN DOWN EXE DOWN DOWN DOWN EXE 3 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["Width of the rim = 2r cos 30°", "u² > 2gr"]),
    ("Jun23 q10b", "0 FRAC 9 3 RPAR DOWN EXE DOWN DOWN DOWN EXE DOWN DOWN DOWN EXE 3 0 EXE DOWN DOWN DOWN 4 ALPHA 7 ALPHA COMMA EXE DOWN DOWN DOWN DOWN DOWN EXE",
     ["(5)÷(6)", "to the horizontal=56.44269024"]),
    ("Jun23 q11", "0 4 6 COS MUL 7 EXE DOWN 1 2 EXE 3 EXE 1 5 EXE DOWN FRAC 1 DOWN 2 RIGHT EXE FRAC 1 DOWN 2 RIGHT EXE DOWN DOWN ALPHA 4 EXE DOWN DOWN EXE DOWN DOWN EXE DOWN EXE",
     ["p=(95sin θ+40cos θ)÷(16sin θ-13cos θ)", "39.09385889° < θ < 75.96375653°"]),
    ("Jun23 q12", "0 SQRT 9 RPAR RPAR COS POW SQUARE DOT 9 FRAC RPAR COS 5 1 SQUARE RPAR MINUS EXE ALPHA 7 EXE ALPHA LPAR ALPHA 7 EXE DOWN LPAR ALPHA 1 COMMA ALPHA 2 RPAR EXE 0 EXE DOWN DOWN ALPHA SQUARE EXE DOWN DOWN DOWN DOWN EXE",
     ["vA=(u(1-ek))÷(k+1)i+vj m/s", "(v(k+1))÷(u(1-ek))", "(kmu²(1-e²))÷(2(k+1))"]),
    ("Jun23 q12b", "0 RPAR 9 MUL MUL DOT LPAR COS 8 SQUARE DIV COS SQRT DOT SQUARE 8 SQUARE 6 COMMA MINUS DOWN DOWN EXE ALPHA 7 EXE ALPHA LPAR ALPHA 7 EXE DOWN LPAR ALPHA 1 COMMA ALPHA 2 RPAR EXE 0 EXE DOWN DOWN DOWN FRAC 1 DOWN 8 RIGHT ALPHA 7 ALPHA 1 SQUARE EXE DOWN DOWN DOWN EXE",
     ["(3k-1)÷(4k)", "k ≥ (1)÷(3)"]),
    ("Jun23 q13", "0 RPAR COS COMMA SIN DIV DOT MUL 4 6 COS 8 COMMA EXE ALPHA 7 ALPHA XTT ALPHA 8 SQUARE EXE ALPHA XTT EXE ALPHA 7 EXE DOWN DOWN DOWN EXE DOWN DOWN EXE DOWN DOWN ALPHA LPAR ALPHA DIV EXE ALPHA COMMA EXE NEXTTAB",
     ["Up from the start=", "y-x+(g)÷(n²)", "n²x=kt+g", "(k(1-cos(nt)))÷(n²)", "it never moves nearer"]),
    ("Jun24 q2", "0 MUL DIV COS EXP EXP 8 SQUARE MUL MUL EXE DOWN DOWN 2 EXE 0 DOT 0 5 EXE NEXTTAB",
     ["k=392 N/m", "Energy=0.49 J"]),
    ("Jun24 q2d", "0 POW COS 7 SQUARE 8 MUL COS 9 8 XTT RPAR DOT XTT 8 XTT RPAR MINUS MUL COS MUL EXE ALPHA 2 SHIFT LPAR ALPHA SQRT ALPHA 7 POW ALPHA PLUS RIGHT ALPHA XTT POW ALPHA MINUS RIGHT ALPHA LPAR POW ALPHA 0 RIGHT EXE ALPHA 7 EXE ALPHA XTT EXE DOWN ALPHA 2 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN ALPHA LPAR EXE DOWN ALPHA SQRT EXE EXE",
     ["M:  0 = x+z", "T:  -1 = -2z", "y = 1"]),
    ("Jun24 q3", "0 SQRT SQUARE 8 DIV 6 SQUARE DOT 9 EXP DOT 7 XTT MUL MUL EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE 0 DOT 5 EXE LPAR 0 DOT 5 COMMA 0 RPAR EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE ALPHA 6 EXE LPAR ALPHA 6 COMMA 0 RPAR EXE DOWN DOWN DOWN DOWN DOWN DOWN 1 COMMA MINUS 1 EXE DOWN 2 ALPHA 6 EXE DOWN EXE",
     ["r=0.3090169944"]),
    ("Jun24 q4", "0 4 SQUARE COMMA EXE DOWN 2 5 EXE 4 EXE 3 ALPHA COMMA EXE DOWN DOWN DOWN DOWN DOWN DOWN 1 DOT 5 EXE DOWN DOWN EXE",
     ["N×3.5493 = 3g×2 cos 25°", "Force at the peg=15.01447109", "Friction F=6.345389671", "μ ≥ 0.4018"]),
    ("Jun24 q5b", "0 4 9 3 SQUARE 6 DOWN DOWN DOWN DOWN EXE 1 8 0 0 0 EXE 1 5 EXE DOWN 8 5 0 EXE SIN SHIFT 2 RPAR SHIFT LPAR FRAC 1 DOWN 4 0 RIGHT EXE EXE DOWN EXE DOWN DOWN DOWN DOWN 1 0 EXE 1 8 EXE 1 0 3 0 0 0 EXE NEXTTAB",
     ["Pt = 18000×10", "Distance=167.7070828 m"]),
    ("Jun24 q6", "0 4 9 MUL COS DIV COS 9 8 DOT 2 SQUARE SQRT DIV 9 6 DOWN DOWN DOWN EXE EXE DOWN DOWN EXE 2 EXE ALPHA DIV EXE DOWN 8 SHIFT 9 EXE 1 6 SHIFT 9 PLUS FRAC 3 2 DOWN 3 RIGHT ALPHA TAN EXE DOWN DOWN DOWN DOWN 4 EXE DOWN DOWN DOWN EXE",
     ["v=2ti+(t²-16)÷(2)j", "(x^((3)÷(2))-48√(x)+192)÷(6)"]),
    ("Jun24 q7a", "0 SQRT SQUARE 8 DIV 6 SQUARE DOT 9 EXP DOT 7 XTT MUL MUL DOWN EXE DOWN XTT POW 3 RIGHT MINUS 3 XTT SQUARE PLUS 4 EXE 0 EXE NEXTTAB",
     ["Meets it at x=2", "(3)÷(5)", "(52)÷(35)"]),
    ("Jun24 q7b", "0 DIV 9 4 4 RPAR SQUARE EXE DOWN DOWN DOWN FRAC 5 2 DOWN 3 5 RIGHT EXE 0 DOT 6 EXE 3 0 EXE DOWN EXE",
     ["Topples at α=21.99112992", "It topples"]),
    ("Jun24 q8", "0 SQUARE RPAR XTT MUL DIV COS SQRT DOT MUL DIV 6 COS 8 COMMA EXE 4 ALPHA 7 ALPHA COMMA EXE 0 DOT 4 EXE 3 ALPHA 7 EXE DOWN DOWN DOWN EXE DOWN EXE 2 DOT 5 EXE NEXTTAB",
     ["Extension=0.3 m", "+(98)÷(3)x=0", "Amplitude=0.4374088826", "First slack at t=0.6818983152", "Shortest distance=0.231122449"]),
    ("Jun24 q9", "0 6 SQUARE MUL COS MUL DIV XTT 8 SQRT SQUARE DOWN DOWN DOWN DOWN EXE 5 EXE DOWN 0 DOT 0 5 ALPHA 2 SQUARE EXE 0 EXE 0 EXE EXE DOWN EXE EXE DOWN EXE DOWN 8 DOT 3 6 EXE NEXTTAB",
     ["(980e^((x)÷(50))-980)÷(e^((x)÷(50)))", "v then=12 m/s", "Work against resistance=29.36369852 J"]),
    ("Jun24 q10", "0 6 SQUARE RPAR SQUARE XTT MUL SQUARE POW DOT MUL XTT 7 SQUARE DOT COS 8 MUL DIV XTT 8 DIV EXE 2 EXE 1 4 EXE 8 EXE 5 EXE 0 EXE DOWN FRAC 1 1 DOWN 1 4 RIGHT EXE DOWN DOWN EXE",
     ["They meet at t=0.3571428571 s", "P after=-9.5 m/s", "Q after=1.5 m/s", "time to the ground=0.3843366491", "time to the ground=1.110288931"]),
    ("Jun24 q11", "0 2 SQUARE 6 DIV COS SQRT XTT RPAR DOT SQRT COS 6 SQRT RPAR SQUARE EXE DOWN 1 EXE 0 DOT 5 EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE DOWN 3 DOT 2 EXE 2 0 EXE DOWN DOWN DOWN EXE DOWN EXE DOWN DOWN DOWN EXE",
     ["v²=gcos θ+(256)÷(25)", "Acceleration along it=9.208987684"]),
    ("Jun24 q11b", "0 2 SQUARE 6 DIV COS SQRT XTT RPAR DOT SQRT COS 6 SQRT RPAR SQUARE EXE DOWN 1 EXE 0 DOT 5 EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE DOWN 3 DOT 2 EXE DOWN 3 2 EXE DOWN DOWN EXE DOWN EXE 1 DOT 7 5 EXE DOWN DOWN EXE",
     ["θ=66.93116523", "Speed at the floor=6.673829485", "Distance across=0.4587309358"]),
    ("Jun24 q12", "0 SQRT 9 RPAR RPAR COS POW SQUARE DOT 9 FRAC RPAR COS 5 1 SQUARE RPAR MINUS EXE 3 EXE 5 EXE EXE DOWN EXE DOWN LPAR 2 COMMA 6 0 RPAR EXE 0 EXE DOWN 0 DOT 8 EXE DOWN DOWN DOWN DOWN EXE",
     ["uA=9i m/s", "Speed of B=6.630233782", "B turns through=44.85662962"]),
    ("Jun24 q13", "0 SQRT 9 8 COS SQRT XTT RPAR DOT MUL SIN SQUARE RPAR RPAR EXE EXE DOWN DOWN DOWN EXE 2 EXE DOWN SHIFT 2 EXE 2 DOT 8 EXE DOWN DOWN DOWN DOWN DOWN DOWN ALPHA SIN EXE 4 EXE DOWN EXE",
     ["4hsin²θ+5cos²θ=10cos θ", "Greatest depth in contact=1.25 m"]),
    ("Jun25 q1", "0 SQUARE 8 SQUARE 6 COMMA MINUS DOT 7 SQUARE DIV SIN 9 POW EXE 3 EXE 0 EXE 1 DOT 5 EXE 4 EXE DOWN DOWN DOWN 2 5 EXE 3 5 EXE SHIFT 2 EXE DOWN DOWN DOWN EXE",
     ["Pull's angle=42.40530898", "35×4 cos α = 103.38"]),
    ("Jun25 q2", "0 SQRT SQUARE 8 DIV 6 SQUARE DOT 9 EXP DOT 7 XTT MUL MUL EXE DOWN 7 ALPHA 7 EXE LPAR MINUS 2 COMMA 3 RPAR EXE DOWN 2 ALPHA 7 EXE LPAR 4 COMMA 2 RPAR EXE DOWN ALPHA LPAR ALPHA 7 EXE LPAR 1 COMMA MINUS 2 RPAR EXE DOWN DOWN DOWN DOWN DOWN LPAR 0 COMMA ALPHA POW RPAR EXE DOWN EXE",
     ["k=6", "d=0.8666666667"]),
    ("Jun25 q3", "0 2 SQUARE RPAR 9 SQRT COS DIV MINUS DOT 2 SQUARE SQRT DIV 9 6 DOWN DOWN DOWN EXE EXE DOWN DOWN DOWN EXE 3 2 COS 2 ALPHA DIV RPAR EXE MINUS 8 SIN ALPHA DIV RPAR EXE 4 EXE LPAR 0 COMMA 5 COMMA 6 RPAR EXE DOWN FRAC SHIFT 7 DOWN 3 RIGHT EXE DOWN DOWN DOWN DOWN DOWN 0 EXE DOWN EXE",
     ["a=8cos(2t)i-2sin(t)j", "v=4sin(2t)i+(2cos(t)+3)j+6k", "Speed=8 m/s"]),
    ("Jun25 q4", "0 6 9 POW DOT MUL DIV 6 COS 8 COMMA DOWN DOWN DOWN DOWN EXE DOWN 5 0 EXE 4 EXE 3 ALPHA COMMA EXE DOWN DOWN DOWN EXE DOWN EXE DOWN DOWN DOWN DOWN DOWN EXE",
     ["T×4 = 3g×2 cos 50°", "Tension=9.448977862", "Total force at A=24.42356346"]),
    ("Jun25 q5d", "0 POW COS 7 SQUARE 8 MUL COS 9 8 XTT RPAR DOT XTT 8 XTT RPAR MINUS MUL COS MUL EXE ALPHA 7 POW ALPHA XTT RIGHT ALPHA 2 POW ALPHA FRAC RIGHT MUL FRAC ALPHA 2 DOWN ALPHA PLUS RIGHT SHIFT LPAR ALPHA 4 POW ALPHA SQRT RIGHT EXE ALPHA 7 EXE ALPHA PLUS EXE DOWN ALPHA 2 EXE DOWN DOWN DOWN DOWN DOWN ALPHA 4 EXE DOWN DOWN DOWN DOWN DOWN EXE",
     ["M:  a = c", "L:  b = 2c", "T:  -b-1 = -3c", "b = 2"]),
    ("Jun25 q5e", "0 POW COS 7 SQUARE 8 MUL COS 9 8 MUL EXE ALPHA DIV SHIFT LPAR FRAC 2 ALPHA 7 ALPHA 1 SQUARE DOWN ALPHA 4 RIGHT EXE ALPHA 7 EXE DOWN ALPHA DIV EXE ALPHA 1 EXE DOWN DOWN DOWN DOWN DOWN ALPHA 4 EXE DOWN DOWN DOWN DOWN DOWN EXE",
     ["Dimensionally consistent"]),
    ("Jun25 q6", "0 DIV SIN 6 SQUARE SQUARE DOT EXP 9 6 SQRT SQUARE MUL DOT SQUARE 5 1 COS RPAR COS FRAC 6 COS 1 7 DOWN DOWN DOWN EXE 4 ALPHA COMMA EXE 2 7 0 EXE DOWN 1 5 5 EXE DOWN 5 5 EXE DOWN DOWN DOWN EXE",
     ["F2=2.3297g", "F3=3.68116g"]),
    ("Jun25 q7a", "0 SQRT 9 RPAR RPAR COS POW SQUARE EXE 4 EXE 6 EXE 6 EXE 3 EXE DOWN 5 EXE DOWN DOWN DOWN DOWN EXE",
     ["e=0.6666666667", "vA=3 m/s", "Energy lost=6 J"]),
    ("Jun25 q7b", "0 SQRT 9 RPAR RPAR COS POW SQUARE EXE 6 EXE 2 EXE 5 EXE 0 EXE DOWN DOWN 0 DOT 6 EXE DOWN DOWN DOWN EXE",
     ["vB=6 m/s", "Impulse=12 N s", "Energy lost=12 J"]),
    ("Jun25 q8", "0 MUL COS 7 4 RPAR SQUARE DOT SIN XTT 6 7 9 8 COS SQRT DOT 7 9 DIV COS 9 8 EXE ALPHA XTT EXE ALPHA DIV EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN ALPHA 7 EXE DOWN EXE",
     ["=-(4π²)÷(T²)x", "T ≥ 2π√((a)÷(g))"]),
    ("Jun25 q8c", "0 MUL COS 7 4 RPAR SQUARE DOT SIN XTT 6 7 9 8 COS SQRT DOT 7 9 DIV COS 9 8 EXE ALPHA XTT EXE 4 SHIFT 7 SQRT FRAC ALPHA XTT DOWN ALPHA COMMA RIGHT RIGHT EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN ALPHA 7 EXE DOWN EXE",
     ["(3gm)÷(4)", "(5gm)÷(4)", "5:3"]),
    ("Jun25 q9", "0 SQRT SQUARE 8 DIV 6 SQUARE DOT 9 EXP DOT 7 XTT MUL MUL DOWN EXE EXE DOWN EXE SQRT COS XTT RPAR RIGHT EXE 0 EXE NEXTTAB",
     ["(π-2)÷(2)"]),
    ("Jun25 q9b", "0 DIV 9 4 4 RPAR SQUARE EXE DOWN DOWN 0 DOT 4 EXE FRAC SHIFT 7 DOWN 2 RIGHT MINUS 1 EXE 1 EXE DOWN DOWN EXE",
     ["Topples at α=60.28243418", "Slides at α=21.80140949"]),
    ("Jun25 q10", "0 SIN 9 6 COS 0 9 8 DIV XTT RPAR DOT SQRT COS 6 SQRT RPAR SQUARE EXE EXE DOWN DOWN DOWN DOWN DOWN EXE 2 EXE DOWN DOWN SQRT 2 ALPHA COMMA RIGHT EXE DOWN DOWN DOWN DOWN DOWN DOWN 1 DOT 5 EXE DOWN DOWN EXE",
     ["Vertically: T cos θ = mg", "Towards the centre: T sin θ+T = mrω²", "ω² > (4g)÷(3)", "θ=30", "Tension=(4√(3)g)÷(3) N"]),
    ("Jun25 q11", "0 SQRT 9 RPAR RPAR COS POW SQUARE DOT 9 FRAC RPAR COS 5 1 SQUARE RPAR MINUS EXE ALPHA 7 EXE ALPHA 7 EXE EXE DOWN DOWN EXE 6 SHIFT 9 PLUS 8 ALPHA TAN EXE 0 EXE DOWN DOWN 0 DOT 6 EXE DOWN DOWN DOWN DOWN EXE",
     ["vA=6i+1.6j m/s", "A turns through=38.19868518"]),
    ("Jun25 q12", "0 SQUARE RPAR XTT MUL DIV COS SQRT DOT MUL DIV 6 COS 8 COMMA EXE 4 ALPHA 7 ALPHA COMMA EXE ALPHA XTT EXE ALPHA 7 EXE ALPHA SIN MINUS ALPHA XTT EXE DOWN DOWN EXE DOWN DOWN DOWN EXE SQRT 4 ALPHA COMMA ALPHA XTT RIGHT EXE NEXTTAB",
     ["v²=(10agh-4gh²)÷(a)", "(5a)÷(2)", "(5√(ag))÷(2)", "Greatest height above=", "(3a)÷(2)"]),
    ("Jun25 q14", "0 2 SQUARE 6 DIV COS SQRT XTT RPAR DOT SQRT COS 6 SQRT RPAR SQUARE EXE EXE DOWN EXE ALPHA 7 EXE ALPHA 6 EXE EXE DOWN DOWN DOWN DOWN EXE DOWN SQRT 2 ALPHA COMMA ALPHA 6 RIGHT EXE DOWN DOWN DOWN DOWN EXE DOWN DOWN DOWN EXE DOWN EXE DOWN EXE DOWN EXE",
     ["a=g+4gcos θ-3gcos θ²", "cos θ=(2)÷(3) there", "Force there=2gm N"]),
    ("Minor Jun25 q1a", "0 4 SQUARE 6 EXP SQUARE SQRT DIV RPAR MINUS DOT SQUARE RPAR XTT MUL DIV COS SQRT EXE DOWN DOWN 3 EXE 0 MINUS 8 EXE 0 MINUS 5 DOT 2 EXE DOWN 1 EXE DOWN DOWN DOWN EXE",
     ["vB=5.8 m/s", "Energy lost=0 J"]),
    ("Minor Jun25 q1c", "0 SQRT 9 RPAR RPAR COS MUL COS 9 8 EXE 3 DOT 5 EXE DOWN 6 DOT 4 EXE 1 DOT 9 EXE 0 MINUS 0 DOT 2 EXE DOWN 0 DOT 8 EXE DOWN DOWN DOWN EXE",
     ["vB = 3.4", "mB=15.4 kg"]),
    ("Minor Jun25 q2b", "0 POW COS 7 SQUARE 8 MUL COS 9 8 XTT RPAR RPAR MINUS DOT SQRT 9 8 MUL COS MUL DIV SQUARE 8 DIV EXE FRAC ALPHA EXP DOWN ALPHA RPAR RIGHT SHIFT LPAR FRAC ALPHA SQUARE DOWN ALPHA XTT RIGHT EXE DOWN ALPHA RPAR EXE DOWN DOWN DOWN ALPHA EXP EXE DOWN DOWN ALPHA SQUARE EXE DOWN ALPHA XTT EXE DOWN DOWN DOWN DOWN EXE",
     ["Dimensionally consistent"]),
    ("Minor Jun25 q2c", "0 POW COS 7 SQUARE 8 MUL COS 9 8 XTT RPAR DOT XTT 8 XTT RPAR MINUS MUL COS MUL EXE ALPHA SIN SHIFT LPAR ALPHA 6 ALPHA MUL POW ALPHA XTT RIGHT ALPHA COMMA POW ALPHA FRAC RIGHT ALPHA POW POW ALPHA SQRT RIGHT EXE DOWN ALPHA SIN EXE DOWN DOWN ALPHA COMMA EXE DOWN ALPHA POW EXE DOWN DOWN DOWN DOWN DOWN ALPHA MUL EXE DOWN ALPHA 6 EXE EXE",
     ["M:  0 = a+c", "L:  1 = b-3c", "T:  0 = -2a-2b"]),
    ("Minor Jun25 q3a", "0 3 9 6 LPAR DOT POW 9 8 SQUARE EXE 3 0 EXE 0 EXE 0 EXE 3 DOT 5 EXE DOWN EXE DOWN DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["Work done by it=1029 J"]),
    ("Minor Jun25 q3b", "0 4 9 3 SQUARE 6 DOWN DOWN DOWN DOWN EXE DOWN 0 DOT 8 EXE DOWN 3 0 EXE DOWN DOWN DOWN 2 0 6 EXE DOWN DOWN DOWN DOWN DOWN 1 2 EXE NEXTTAB",
     ["Power=161.1987246 W"]),
    ("Minor Jun25 q3c", "0 3 9 6 LPAR DOT POW 9 8 SQUARE EXE 3 0 EXE 0 EXE DOWN 3 DOT 5 EXE DOWN EXE DOWN DOWN DOWN DOWN EXE DOWN DOWN DOWN DOWN 0 MINUS 8 9 4 EXE DOWN DOWN EXE",
     ["v=3 m/s"]),
    ("Minor Jun25 q4b", "0 MUL RPAR COS POW COS 8 COMMA DOT DIV 9 4 4 RPAR COS 8 COMMA EXE DOWN 2 2 EXE 0 DOT 6 EXE DOWN DOWN DOWN DOWN EXE",
     ["Slides first: w > 13.2"]),
    ("Minor Jun25 q5", "0 SQRT SQUARE 8 DIV 6 SQUARE DOT 9 EXP DOT 7 XTT MUL MUL EXE DOWN 9 EXE LPAR 0 COMMA 3 0 COMMA 2 0 RPAR EXE DOWN 5 EXE LPAR 5 0 COMMA 3 0 COMMA 2 0 RPAR EXE DOWN 6 EXE LPAR 5 0 COMMA 0 COMMA 0 RPAR EXE DOWN DOWN DOWN DOWN LPAR 0 COMMA 0 COMMA 0 RPAR EXE DOWN DOWN EXE",
     ["(55)÷(2)", "z = 14", "x-direction with vertical=42.54498773"]),
    ("Minor Jun25 q6", "0 COS 7 4 1 RPAR MUL SQUARE EXE 5 0 EXE 4 SHIFT 9 EXE DOWN 3 5 SHIFT 9 PLUS 7 0 ALPHA TAN EXE DOWN DOWN DOWN EXE",
     ["v=4.7i+1.4j m/s", "Speed=4.904079934", "Change in energy=201.25 J"]),
    ("Minor Jun25 q6b", "0 COS 7 4 1 RPAR MUL SQUARE EXE 7 0 EXE 4 SHIFT 9 EXE DOWN 0 MINUS 3 5 SHIFT 9 MINUS 7 0 ALPHA TAN EXE DOWN DOWN DOWN EXE",
     ["v=3.5i-j m/s", "Change in energy=-96.25 J"]),
    ("Jun19 couple", "0 SQRT 9 1 4 RPAR SQUARE EXE DOWN DOWN DOWN LPAR 0 COMMA 0 RPAR EXE LPAR 3 COMMA 0 RPAR EXE LPAR 0 COMMA 4 RPAR EXE DOWN DOWN MINUS 4 SHIFT 9 EXE SHIFT 9 PLUS 2 ALPHA TAN EXE ALPHA LPAR SHIFT 9 MINUS 2 ALPHA TAN EXE DOWN DOWN DOWN EXE",
     ["A couple: the total force is 0, so k = 3", "Total = -6"]),
    ("Jun19 hung", "0 SQRT SQUARE 8 DIV 6 SQUARE DOT 9 EXP DOT 7 XTT MUL MUL EXE EXE DOWN EXE LPAR 0 COMMA 0 RPAR COMMA LPAR 5 ALPHA XTT COMMA 0 RPAR COMMA LPAR 5 ALPHA XTT COMMA 4 ALPHA XTT RPAR COMMA LPAR 0 COMMA 4 ALPHA XTT RPAR EXE DOWN EXE DOWN EXE LPAR 5 ALPHA XTT COMMA 0 RPAR COMMA LPAR 6 ALPHA XTT COMMA 2 ALPHA XTT RPAR COMMA LPAR 5 ALPHA XTT COMMA 4 ALPHA XTT RPAR EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN LPAR 0 COMMA 0 RPAR EXE DOWN DOWN EXE",
     ["(91a)÷(33)", "54.048°"]),
    ("Jun19 oblique", "0 SQRT 9 RPAR RPAR COS POW SQUARE DOT 9 FRAC RPAR COS 5 1 SQUARE RPAR MINUS EXE 0 DOT 2 EXE 0 DOT 6 EXE DOWN DOWN DOWN MINUS 4 SHIFT 9 PLUS 2 ALPHA TAN EXE 2 SHIFT 9 PLUS 3 ALPHA TAN EXE 0 DOT 5 EXE DOWN DOWN DOWN DOWN EXE",
     ["uA=9.5i+2j", "uB=-2.5i+3j", "Impulse=2.7 N s"]),
    ("Jun19 two strings", "0 SIN 9 6 COS 0 9 8 DIV XTT RPAR DOT SQRT COS 6 SQRT RPAR SQUARE EXE DOWN ALPHA 7 EXE DOWN SHIFT 2 EXE ALPHA 3 EXE DOWN ALPHA 6 EXE DOWN 9 0 MINUS SHIFT 2 EXE DOWN DOWN DOWN DOWN DOWN EXE",
     ["Both strings are taut when S > 0", "(gsin(θ))÷(rcos(θ))"]),
    ("Jun19 power", "0 4 9 3 SQUARE 6 DOWN DOWN DOWN DOWN EXE 2 5 0 0 0 EXE 7 EXE 7 5 0 EXE 8 0 0 EXE 5 EXE EXE DOWN EXE DOWN DOWN DOWN 1 3 1 EXE 1 0 DOT 4 EXE NEXTTAB",
     ["Greatest speed=17.44225365", "Speed at the end=15.15235674"]),
    ("Nov20 dropped", "0 SQUARE RPAR XTT MUL DIV COS SQRT DOT MUL DIV 6 COS 8 COMMA EXE 7 5 EXE 3 EXE 0 DOT 5 EXE DOWN DOWN DOWN EXE DOWN DOWN DOWN EXE NEXTTAB",
     ["Greatest extension=1.298005445 m", "Greatest speed=7.792355228 m/s"]),
    ("Nov20 bounces", "0 FRAC 9 1 8 SQRT SQUARE EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN 7 8 DOT 4 EXE DOWN DOWN 6 EXE DOWN DOWN EXE",
     ["e=0.2", "Speed after=7.84 m/s"]),
    ("Nov20 slope spring", "0 SQUARE RPAR XTT MUL DIV COS SQRT DOT MUL DIV 6 COS 8 COMMA EXE 3 ALPHA 7 ALPHA COMMA EXE 6 ALPHA XTT EXE ALPHA 7 EXE DOWN DOWN DOWN EXE DOWN EXE DOWN DOWN DOWN DOWN DOWN 3 0 EXE 2 ALPHA XTT EXE NEXTTAB",
     ["Greatest speed=", "√(2)a√((g)÷(a))", "First slack at t=", "(9a)÷(2)"]),
    ("Nov20 wire", "0 2 SQUARE 6 DIV COS SQRT XTT RPAR DOT SQRT COS 6 SQRT RPAR SQUARE EXE EXE DOWN EXE ALPHA 7 EXE ALPHA XTT EXE DOWN DOWN DOWN DOWN FRAC 7 DOWN 2 RIGHT ALPHA 7 ALPHA COMMA EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["Right round: u² ≥ 4ag"]),
    ("Nov21 floor", "0 FRAC 9 1 8 SQRT SQUARE EXE DOWN 5 EXE DOWN 4 DOT 2 EXE DOWN 0 DOT 2 5 EXE DOWN DOWN 0 DOT 0 2 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["Force=115 N", "Contact force with weight=117.45 N", "Energy lost=0.92 J"]),
    ("Nov21 greatest range", "0 4 6 9 TAN SQUARE SQRT DIV SQUARE POW DOT 4 RPAR XTT 8 SQUARE DOT COS 8 SQRT RPAR COS 8 SQUARE POW EXE 5 EXE DOWN DOWN DOWN DOWN DOWN 1 DOT 8 EXE DOWN EXE",
     ["α=24.66005336", "θ=32.66997332"]),
    ("Jun22 three forces", "0 EXP 9 6 SQRT SQUARE MUL DOT XTT DIV DOT XTT DOT 4 9 COS 8 DIV EXE 7 EXE 9 0 EXE 4 EXE 3 2 0 EXE DOWN DOWN DOWN DOWN DOWN EXE",
     ["F3=5.385526331 N", "to the horizontal=55.32189337"]),
    ("Jun22 pendulum", "0 SIN 9 6 COS 0 9 8 DIV XTT RPAR DOT SQRT COS 6 SQRT RPAR SQUARE EXE DOWN 0 DOT 1 EXE 0 DOT 5 EXE DOWN 5 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["Tension=1.25 N", "θ=38.37171515"]),
    ("Jun22 e a letter", "0 SQRT 9 RPAR RPAR COS POW SQUARE EXE 2 EXE 3 EXE 2 EXE MINUS 1 EXE DOWN DOWN ALPHA SQUARE EXE DOWN DOWN DOWN EXE",
     ["(1-9e)÷(5)", "(27(1-e²))÷(5)", "A goes back when (1)÷(9) < e ≤ 1", "Joined: v=0.2 m/s"]),
    ("Jun22 loop", "0 2 SQUARE 6 DIV COS SQRT XTT RPAR DOT SQRT COS 6 SQRT RPAR SQUARE EXE DOWN ALPHA 7 EXE ALPHA 6 EXE EXE DOWN DOWN DOWN DOWN DOWN EXE ALPHA SIN EXE 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["Right round: h ≥ (5r)÷(2)"]),
    ("Jun22 damped", "0 SQUARE RPAR XTT MUL DIV COS SQRT DOT MUL DIV 6 COS 8 COMMA EXE 1 3 DOT 5 EXE 0 DOT 4 5 EXE 0 DOT 1 5 EXE DOWN DOWN DOWN EXE DOWN EXE 1 DOT 2 5 EXE 0 DOT 6 EXE DOWN 1 0 EXE NEXTTAB",
     ["(5e^(-2t)sin(14t))÷(56)", "Greatest x=0.07206811256 m", "The string stays taut"]),
    ("angle from the upward vertical", "0 2 SQUARE 6 DIV COS SQRT XTT RPAR DOT SQRT COS 6 SQRT RPAR SQUARE EXE DOWN 0 DOT 3 EXE 0 DOT 5 EXE DOWN DOWN 5 EXE 6 0 EXE DOWN DOWN DOWN EXE DOWN DOWN DOWN EXE DOWN DOWN DOWN EXE",
     ["v=3.209361307", "R=4.71 N", "It goes right round"]),
    ("ring, two slopes", "0 SIN 9 6 COS 0 9 8 DIV XTT RPAR DOT SQRT COS 6 SQRT RPAR SQUARE EXE EXE DOWN DOWN DOWN DOWN DOWN EXE 0 DOT 5 EXE DOWN 3 0 EXE DOWN DOWN DOWN DOWN 6 0 EXE DOWN DOWN 1 DOT 2 EXE DOWN DOWN EXE",
     ["r=0.5196152423", "Tension=13.38704896", "ω=8.389689163"]),
    ("thrown up again", "0 MUL 4 6 COS 8 COMMA MUL EXE 4 0 EXE 0 DOT 8 EXE 0 DOT 5 EXE DOWN DOWN DOWN EXE DOWN DOWN DOWN EXE 8 EXE NEXTTAB",
     ["Greatest extension=0.996 m", "Greatest height above=1.404 m"]),
    ("pull's angle, rough slope", "0 3 9 6 LPAR DOT SQUARE 8 SQUARE 6 COMMA MINUS EXE 1 0 EXE 0 EXE 4 EXE 5 EXE 2 0 EXE EXE DOWN EXE 0 DOT 2 EXE DOWN 1 2 0 EXE SHIFT 2 EXE DOWN DOWN DOWN EXE",
     ["Pull's angle=67.58964366"]),
    ("3D motion", "0 7 9 DIV COS 9 8 DOT 2 SQUARE SQRT DIV 9 6 MUL EXE EXE DOWN DOWN EXE 6 ALPHA DIV EXE MINUS 4 EXE DOWN 2 ALPHA COS MINUS ALPHA TAN PLUS ALPHA LPAR EXE 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN 2 EXE DOWN EXE",
     ["v=(3t²+2)i-(4t+1)j+(2t+1)k"]),
    ("Spec q2", "0 COS 7 4 1 RPAR MUL SQUARE DOT 2 SQUARE RPAR 9 SQRT COS DIV MINUS EXE 5 EXE 2 SHIFT 9 PLUS 5 ALPHA TAN EXE DOWN 1 5 COMMA LPAR SHIFT 9 PLUS 2 ALPHA TAN MINUS 2 ALPHA LPAR RPAR EXE DOWN DOWN DOWN EXE",
     ["Size of i+2j-2k = 3", "= 5i+10j-10k", "v=3i+7j-2k m/s"]),
    ("Spec q3ii", "0 SQUARE 5 1 COS RPAR COS FRAC 6 COS 1 7 DOT MUL DIV 6 COS 8 COMMA DOWN DOWN DOWN EXE 1 2 DOT 6 EXE LPAR 0 MINUS 0 DOT 8 COMMA 0 DOT 6 RPAR EXE 1 2 DOT 6 EXE LPAR 0 DOT 8 COMMA 0 DOT 6 RPAR EXE ALPHA 7 ALPHA COMMA EXE 2 7 0 EXE NEXTTAB",
     ["12.6 cos 126.87°", "F3 = 15.12 N", "m=1.542857143 kg"]),
    ("Spec q4iii", "0 RPAR 9 MUL SQUARE MUL DOT SQRT 9 8 DIV XTT SQRT DIV EXE EXE DOWN DOWN EXE DOWN ALPHA XTT EXE EXE DOWN DOWN DOWN DOWN EXE DOWN DOWN COS SHIFT 2 RPAR SHIFT LPAR FRAC 3 DOWN 4 RIGHT EXE 0 EXE DOWN DOWN EXE DOWN DOWN DOWN EXE DOWN DOWN DOWN EXE",
     ["The start speed, from the force there", "u=(√(ag))÷(2)"]),
    ("Spec q5", "0 SIN 9 6 COS 0 9 8 DIV XTT RPAR DOT SQRT COS 6 SQRT RPAR SQUARE EXE EXE DOWN DOWN DOWN DOWN DOWN EXE 0 DOT 2 7 EXE 2 COMMA 1 DOT 3 EXE DOWN DOWN DOWN 1 DOT 2 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["cos θ = 0.8", "cos α = 0.38462", "Vertically: T cos θ-T cos α = mg", "Tension=6.37 N", "v=6.566582064 m/s"]),
    ("Spec q6ii", "0 POW COS 7 SQUARE 8 MUL COS 9 8 XTT RPAR DOT XTT 8 XTT RPAR MINUS MUL COS MUL EXE ALPHA DIV SHIFT LPAR ALPHA LPAR ALPHA COS POW ALPHA XTT RIGHT LPAR ALPHA 7 ALPHA COMMA RPAR POW ALPHA FRAC RIGHT ALPHA SIN POW ALPHA SQRT RIGHT EXE ALPHA 7 EXE ALPHA SIN EXE ALPHA DIV EXE DOWN ALPHA COMMA EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN ALPHA COS SHIFT LPAR ALPHA 7 ALPHA RPAR SQUARE EXE ALPHA LPAR EXE EXE",
     ["M:  0 = a+b", "L:  0 = 2a+b+c", "T:  1 = -2b"]),
    ("Spec q7", "0 RPAR XTT POW POW SQUARE 6 EXE 9 0 MINUS 2 0 EXE 8 EXE DOWN 1 8 0 EXE DOWN DOWN DOWN 7 2 0 EXE ALPHA PLUS EXE DOWN DOWN DOWN DOWN DOWN EXE",
     ["Across: S = F", "8Ssin θ-720xcos θ-720cos θ = 0", "F increases as x increases", "The worst is x = 8: F = 294.82", "μ ≥ 0.32757"]),
    ("Spec q8ii", "0 4 9 3 SQUARE 6 DOWN DOWN DOWN DOWN EXE 8 0 0 0 EXE 2 DOT 5 EXE DOWN 6 0 0 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN 1 0 EXE 3 EXE NEXTTAB",
     ["Pt = 8000×10 = 80000", "W = 71750", "27.5", "R = (71750)÷(27.5) = 2609.1"]),
    ("Spec q8iii", "0 4 9 3 SQUARE 6 DOWN DOWN DOWN DOWN EXE DOWN 3 EXE 2 0 0 0 EXE 6 0 0 0 EXE SIN SHIFT 2 RPAR SHIFT LPAR FRAC 1 DOWN 2 0 RIGHT EXE EXE DOWN EXE DOWN DOWN DOWN 1 0 0 EXE DOWN 3 DOT 2 5 EXE NEXTTAB",
     ["a = 0.0078125", "D = 4986.9", "4986.9×3.25 = 16207"]),
    ("Spec q9", "0 MUL 7 9 9 DIV SIN DOT MUL 4 SIN SQUARE 6 SQUARE MUL DOT SQRT 9 RPAR RPAR COS POW SQUARE DOWN EXE ALPHA 7 EXE ALPHA 7 EXE EXE DOWN EXE LPAR ALPHA 2 COMMA 0 RPAR EXE LPAR 0 MINUS ALPHA 2 COMMA 6 0 RPAR EXE DOWN DOWN FRAC 1 DOWN 2 RIGHT EXE DOWN DOWN DOWN DOWN EXE",
     ["vB-vA = 0.5(v-(-", "The j parts do not change", "% of KE lost=42.1875 %"]),
    ("Spec q10", "0 FRAC XTT RPAR RPAR DOT FRAC 9 1 8 SQRT SQUARE MUL EXE DOWN 6 5 EXE TAN SHIFT 2 RPAR SHIFT LPAR FRAC 3 DOWN 4 RIGHT EXE DOWN 0 DOT 4 EXE 0 DOT 1 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN 1 0 EXE DOWN EXE",
     ["the speed along the surface does not change", "Speed away = e×39 = 15.6", "Impulse = m(v-u) = 0.1×54.6 = 5.46", "T1=7.8 s", "Tn=7.8×(0.4)", "Sum to infinity: (T1)÷(1-e) = 13", "Distance along = 52×13 = 676", "Then slides at a steady 52 m/s"]),
    ("Spec q12", "0 DIV 6 XTT TAN SQUARE SQRT DIV 9 6 MINUS EXE 2 8 EXE DOWN DOWN DOWN DOWN 8 0 EXE DOWN EXE",
     ["Across: x = 28 cos α×t", "(1)÷(cos²α) = 1+tan²α", "Real roots when b²-4ac ≥ 0", "two values of tan α, two angles reach it", "one value, just one angle reaches it", "no real root, it can't get there", "Greatest range=80 m", "Yes: it can reach that far"]),
    ("point to hit", "0 DIV 6 XTT TAN SQUARE SQRT DIV 9 6 MINUS EXE 2 8 EXE DOWN DOWN 6 0 EXE 1 0 EXE DOWN DOWN EXE",
     ["α=37.08866308 °", "or α=62.37365913 °"]),
    ("least speed", "0 DIV 6 XTT TAN SQUARE SQRT DIV 9 6 MINUS EXE DOWN DOWN DOWN 6 0 EXE 1 0 EXE DOWN DOWN EXE",
     ["Least U=26.34598125 m/s", "at α=49.7311611 °"]),
    ("path at a given angle", "0 DIV 6 XTT TAN SQUARE SQRT DIV 9 6 MINUS EXE 2 5 EXE 3 0 EXE DOWN 2 0 EXE 5 EXE DOWN DOWN EXE",
     ["Range=55.23121198 m", "Greatest height=7.971938776 m", "Height there=7.36567205 m", "It passes above the point"]),
    ("dropped, bouncing until it stops", "0 FRAC XTT RPAR RPAR DOT FRAC 9 1 8 SQRT SQUARE MUL EXE DOWN DOWN DOWN DOWN 0 DOT 5 EXE DOWN DOWN DOWN DOWN 2 EXE DOWN DOWN DOWN 9 DOT 8 EXE DOWN EXE",
     ["First fall: t=0.638876565 s", "Stops bouncing after=1.916629695 s"]),
    ("Jun25 q13", "0 FRAC 9 1 8 POW MUL DOT DIV SIN SQUARE DOT 6 SQUARE COMMA COS 9 8 EXE 3 0 EXE DOWN 1 0 EXE ALPHA PLUS EXE 0 MINUS ALPHA SIN EXE DOWN DOWN EXE",
     ["x²tan²α-180xtan α+(x²-180h) = 0", "(180x)²-4×x²×(x²-180h) ≥ 0", "Greatest: x²=180h+8100", "x² = 8100-180y"]),
    ("landing below", "0 DIV 6 XTT TAN SQUARE SQRT DIV 9 6 MINUS EXE 2 8 EXE DOWN DOWN DOWN 0 MINUS 2 0 EXE DOWN DOWN EXE",
     ["Greatest x=97.97958971 m"]),
]
# 2. a question's words, the row they find first
WORDS = [
    ("dimensional analysis", "Further: Dimensions"),
    ("collision", "Further: Collision in a Line"),
    ("coefficient of restitution", "Further: Collision in a Line"),
    ("perfectly elastic", "Further: Collision in a Line"),
    ("oblique impact", "Further: Oblique Collision"),
    ("snooker", "Further: Oblique Collision"),
    ("bounce", "Further: Bounce"),
    ("impulse", "Further: Impulse"),
    ("work energy principle", "Further: Work and Energy"),
    ("energy method", "Further: Work and Energy"),
    ("conical pendulum", "Further: Horizontal Circle"),
    ("banked", "Further: Horizontal Circle"),
    ("ring threaded", "Further: Horizontal Circle"),
    ("vertical circle", "Further: Vertical Circle"),
    ("centre of mass", "Further: Centre of Mass, Parts"),
    ("region centre of mass", "Further: Centre of Mass, Curve"),
    ("topple", "Further: Slide or Topple"),
    ("forces at a point", "Further: Forces at a Point"),
    ("couple", "Further: Forces and a Couple"),
    ("prism", "Further: Rod or Prism"),
    ("peg", "Further: Rod, Peg"),
    ("hinge", "Further: Rod, Peg"),
    ("projected plane inclined", "Further: Projectile on a Slope"),
    ("elastic string", "Further: Springs"),
    ("modulus of elasticity", "Further: Springs"),
    ("platform", "Further: Simple Harmonic"),
    ("position vector parallel", "Further: Motion with Vectors"),
    ("variable force", "Further: Variable Force"),
    ("released same instant", "Further: Two Meet"),
    ("trajectory", "Further: Projectile, Trajectory"),
    ("tractor", "Connected Particles"),      # (V110MATHS2: AQA A-level: a tractor pulls a trailer; Power is the next row)
]
ALEVEL = ["moments","projectile","pulley","friction","slope","connected particles","velocity","acceleration","uniform rod","resultant force","suvat","vectors","equilibrium","straight line"]
rows = lambda d: [t for x, y, t in sorted(d, key=lambda r: r[1]) if x in SL.XS and y >= SL.Y0]
jobs = {}
for n, k, w in Q: jobs[n] = (k + ' DOWN' * 80 + ' EXE' + ' DOWN' * 60, False)       # (EXE: its Working)
for q in [q for q, r in WORDS] + ALEVEL:
    jobs['HOME ' + q] = ('SHIFT CATALOG ' + WORD(q), False)
    jobs['Question ' + q] = ('0 ' + WORD(q), False)
# values that can't be: said so, in words
BAD = [("e more than 1", "0 SQRT 9 RPAR RPAR COS MUL COS 9 8 EXE 2 EXE 3 EXE 4 EXE 0 EXE DOWN DOWN 2 EXE DOWN DOWN DOWN EXE", "from 0 to 1"),
       ("conical pendulum too slow", "0 SQRT 9 8 COS SQRT XTT RPAR DOT 4 SQUARE 8 POW 1 RPAR 1 7 EXE DOWN 1 EXE 1 EXE DOWN 1 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE", "Too slow"),
       ("the pull too small", "0 SQUARE 8 SQUARE 6 COMMA MINUS DOT 7 SQUARE DIV SIN 9 POW EXE 3 EXE 0 EXE 9 EXE 1 EXE DOWN DOWN DOWN 2 5 EXE 5 EXE SHIFT 2 EXE DOWN DOWN DOWN EXE", "too small"),
       ("ring, the lower part nearer the vertical", "0 6 COS 8 COMMA DOT DIV SIN 6 SQUARE XTT POW SQUARE POW EXE EXE DOWN DOWN DOWN DOWN DOWN EXE 1 EXE DOWN 6 0 EXE DOWN DOWN DOWN DOWN 3 0 EXE DOWN DOWN 1 EXE DOWN DOWN EXE", "must be nearer"),
       ("only one mass, two speeds missing", "0 SQRT 9 RPAR RPAR COS MUL COS 9 8 EXE DOWN DOWN 4 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE", "Still needed: mass of A"),
       ("a vector, but too little else", "0 COS 7 4 1 RPAR MUL SQUARE EXE 2 EXE LPAR 1 COMMA 2 COMMA 3 RPAR EXE DOWN 5 EXE DOWN DOWN DOWN EXE", "Fill in two")]
for n, k, want in BAD: jobs[n] = (k, False)
jobs['descriptions'] = ('0 ' + WORD('DIMENSIONAL') + ' EXE' + ' DOWN' * 14 + ' TOOLS EXE', False)
jobs['vanilla'] = ('0 ' + WORD('MATRICES'), True)
with ThreadPoolExecutor(os.cpu_count() or 4) as ex: R = dict(zip(jobs, ex.map(lambda j: run(*j), jobs.values())))
for n, k, want in Q:
    rc, segs = R[n]
    seen = flat(' '.join(t for s in segs[len(k.split()) - 1:] for x, y, t in s))
    miss = [w for w in want if flat(w) not in seen]
    check(n, rc == 0 and not miss, 'not shown: %r' % miss)
for q, r in WORDS:
    for at in ('HOME ', 'Question '):      # (HOME: Casio's own functions for the word can come first)
        got = [full(t) for t in rows(R[at + q][1][-1])]
        check(at + 'search: ' + q, any(g.startswith(r) for g in got[:2 if at == 'HOME ' else 1]), got[:3])
for q in ALEVEL:                            # (Further rows come after the A-level ones)
    for at in ('HOME ', 'Question '):
        got = [full(t) for t in rows(R[at + q][1][-1])]
        check(at + 'search, A-level first: ' + q, got and not got[0].startswith('Further'), got[:3])
for n, k, want in BAD: check(n, R[n][0] == 0 and any(want in t for x, y, t in R[n][1][-1]), [t for x, y, t in R[n][1][-1]][-4:])
got = [t for x, y, t in R['descriptions'][1][-1]]
check('Input Descriptions: at the field it is on, under its name', 'Mass ÷ length' in got and any('I=ML²' in t for t in got), got[-8:])
check('+ off: none of it', not any('Further' in t for s in R['vanilla'][1] for x, y, t in s))
print('passed %d of %d' % (passed, total))
