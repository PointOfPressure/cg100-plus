#!/usr/bin/env python3
"""V200FMOPTS: the other boards' Further options (OCR B (MEI) Y434 to Y436, OCR A Y542, Y543 and Y545, Edexcel 9FM0's
Further Pure, Statistics and Mechanics options) from HOME, as a student with the question types them.
    tests/v200fmoptstest.py [-v]                     COST_SIM=path: another build
1. a typical question of each kind, on our own numbers: HOME, 0 for Solve a Question, the question's words, the values, then
   DOWN to the end; the answers must be there (v200fmopts_check.py works the same ones out with SymPy or by brute force);
2. a Further question's words find its type first, and an A-level question's words list A-level types first;
3. + off (SIM_VANILLA=1): none of it.
Prints 'passed N of M'."""
import os, re, subprocess, sys
from formwork import with_work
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
       b'\xe5\xdb': '₊', b'\xe5\xdc': '₋', b'\xe5\xe5': '±', b'\xe5\xbe': '±', b'\xb1': '±', b'\xe6\x4a': 'λ', b'\xe6\x4b': 'μ', b'\xe6\x51': 'σ', b'\xe6\x56': 'χ', b'\xe6\x50': 'ρ', b'\xe6\x91': '→', b'\xe6\xb1': '≈', b'\xe6\xb2': '≡',
       b'\xe5\x51': 'Σ', b'\xe6\xb9': '∂', b'\x11': '≠'}
REP.update({bytes([0xe5, 0xd0 + i]): '₀₁₂₃₄₅₆₇₈₉'[i] for i in range(10)})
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
    e.update(SIM_APP='os', SIM_ROWS='1', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', MALLOC_PERTURB_='165')     # (new memory is full of 0x5A, not zeros: what was never written is seen)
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


# 1. (the kind, the keys, what the result must show)
Q = [
    ('rec1', '0 6 SQUARE SQRT 1 6 6 SQUARE 8 SQRT SQUARE DOT 9 6 POW SQUARE 6 EXE ALPHA 3 SHIFT LPAR 5 ALPHA 2 MINUS 6 ALPHA 1 EXE 0 EXE 2 EXE 5 EXE EXE 5 EXE 1 0 0 0 EXE EXE',
     ["uₙ = 2^(n)+3^(n)", "First above 5: n=2", "Terms: 2, 5, 13, 35, 97, 275"]),
    ('rec2', '0 6 SQUARE SQRT 1 6 6 SQUARE 8 SQRT SQUARE DOT 9 6 POW SQUARE 6 EXE ALPHA 2 SHIFT LPAR 3 ALPHA 1 PLUS 4 EXE 0 EXE 2 EXE EXE 5 EXE EXE EXE',
     ["uₙ = 4×3^(n)-2", "n=5:970"]),
    ('rec3', '0 6 SQUARE SQRT 1 6 6 SQUARE 8 SQRT SQUARE DOT 9 6 POW SQUARE 6 EXE ALPHA 3 SHIFT LPAR 4 ALPHA 2 MINUS 4 ALPHA 1 EXE 0 EXE 1 EXE 5 EXE EXE EXE EXE',
     ["uₙ = 2^(n)((3n)÷(2)+1)"]),
    ('logis', '0 6 SQUARE SQRT 1 6 6 SQUARE 8 SQRT SQUARE DOT 9 6 POW SQUARE 6 EXE ALPHA 2 SHIFT LPAR 3 DOT 2 ALPHA 1 LPAR 1 MINUS ALPHA 1 RPAR EXE EXE DOT 5 EXE EXE EXE EXE EXE',
     ["Stays at x = 0", "It goes round 2 values: 0.51304451, 0.79945549"]),
    ('logi2', '0 6 SQUARE SQRT 1 6 6 SQUARE 8 SQRT SQUARE DOT 9 6 POW SQUARE 6 EXE ALPHA 2 SHIFT LPAR FRAC 1 DOWN 2 RIGHT LPAR ALPHA 1 PLUS FRAC 5 DOWN ALPHA 1 RIGHT RPAR EXE 1 EXE 2 EXE EXE 6 EXE EXE EXE',
     ["uₙ → √(5)"]),
    ('logik', '0 6 SQUARE SQRT 1 6 6 SQUARE 8 SQRT SQUARE DOT 9 6 POW SQUARE 6 EXE ALPHA 2 SHIFT LPAR ALPHA LPAR MINUS ALPHA 1 SQUARE EXE EXE 2 EXE EXE EXE EXE EXE',
     ["Constant if k = 6"]),
    ('logi4', '0 6 SQUARE SQRT 1 6 6 SQUARE 8 SQRT SQUARE DOT 9 6 POW SQUARE 6 EXE ALPHA 2 SHIFT LPAR 2 DOT 5 ALPHA 1 LPAR 1 MINUS ALPHA 1 RPAR EXE EXE DOT 2 EXE EXE 5 0 EXE DOT 5 EXE EXE',
     ["uₙ → (3)÷(5)", "First above 0.5: n=2"]),
    ('surf', '0 MUL XTT POW POW RPAR SQUARE EXE DOWN ALPHA 0 SHIFT LPAR XTT POW 3 RIGHT PLUS ALPHA MINUS POW 3 RIGHT MINUS 3 XTT ALPHA MINUS EXE EXE',
     ["(0, 0): saddle point", "(1, 1): minimum"]),
    ('surfa', '0 MUL XTT POW POW RPAR SQUARE EXE DOWN ALPHA 0 SHIFT LPAR XTT POW 3 RIGHT PLUS ALPHA MINUS POW 3 RIGHT MINUS 3 ALPHA XTT XTT ALPHA MINUS EXE EXE',
     ["(a, a, -a³)", "(a, a): minimum if a>0, maximum if a<0"]),
    ('tplane', '0 DIV XTT 8 COMMA SQUARE 8 DIV DOT 4 RPAR XTT 8 SQUARE EXE EXE DOWN EXE ALPHA 0 SHIFT LPAR XTT SQUARE ALPHA MINUS EXE 1 COMMA 2 EXE DOT 1 COMMA MINUS DOT 2 EXE EXE',
     ["4x+y-z = 4", "Change in z≈(1)÷(5)", "Normal line r=(1, 2, 2)+λ(4, 1, -1)"]),
    ('sect', '0 MUL SQUARE SQRT DIV COS 9 8 EXE EXE DOWN DOWN EXE ALPHA 0 SHIFT LPAR XTT POW 3 RIGHT PLUS ALPHA XTT ALPHA MINUS XTT PLUS 5 ALPHA MINUS XTT EXE ALPHA MINUS SHIFT LPAR ALPHA XTT EXE EXE',
     ["z = x³+ax(a+5)"]),
    ('grp', '0 SQRT XTT MINUS RPAR SQUARE MINUS DOT DIV XTT FRAC RPAR SQUARE EXE DOWN 7 EXE EXE EXE',
     ["Cyclic", "Generators: 3, 5", "Order 3: {1, 2, 4}"]),
    ('grp2', '0 MUL 1 FRAC COMMA 6 9 1 4 EXE DOWN 2 0 EXE 1 COMMA 3 COMMA 7 COMMA 9 COMMA 1 1 COMMA 1 3 COMMA 1 7 COMMA 1 9 EXE EXE',
     ["Not cyclic", "Isomorphic to C₄×C₂", "Order 4: {1, 9, 13, 17}"]),
    ('sq', '0 MUL MINUS 7 7 SQUARE DIV 6 COS SQUARE MUL EXE EXE DOWN DOWN DOWN DOWN EXE 4 EXE EXE',
     ["Not abelian", "Order 4: r, r³", "Order 4: {e, r², rs, r³s}"]),
    ('pairs', '0 MUL 1 FRAC COMMA 6 9 1 4 EXE EXE DOWN DOWN DOWN DOWN DOWN EXE 2 COMMA 4 EXE EXE',
     ["Order 4: {(0,0), (0,2), (1,1), (1,3)}", "Isomorphic to C₄×C₂"]),
    ('bin', '0 XTT MUL MUL 9 SQRT COS XTT DIV COS 2 SQUARE EXE ALPHA XTT PLUS ALPHA FRAC PLUS 2 ALPHA XTT ALPHA FRAC EXE EXE EXE',
     ["Associative", "a⁻¹=-(a)÷(2a+1)", "No inverse for a = -(1)÷(2)"]),
    ('euc', '0 SQUARE 1 SQRT RPAR COS POW EXE 2 5 2 EXE 1 0 5 EXE 4 2 EXE EXE',
     ["HCF=21", "21 = 252×(-2) + 105×(5)", "x=1+5t", "y=-2-12t"]),
    ('mod', '0 SQRT 9 8 COMMA 6 1 SQUARE 8 SQRT SQUARE EXE 7 XTT SHIFT LPAR 3 EXE 1 1 EXE EXE EXE EXE EXE EXE',
     ["x ≡ 2 (mod 11)"]),
    ('crt', '0 SQRT SIN COS 8 SQUARE MUL SQUARE DOT 6 SQUARE 7 XTT COS 8 POW SQUARE 6 EXE XTT SHIFT LPAR 2 EXE 3 EXE XTT SHIFT LPAR 3 EXE 5 EXE XTT SHIFT LPAR 2 EXE 7 EXE EXE',
     ["x ≡ 23 (mod 105)"]),
    ('pow', '0 EXP SQUARE 6 7 XTT DIV EXE 7 EXE 1 0 0 EXE 1 3 EXE EXE',
     ["Remainder 9", "Order 12", "Residues: 1, 3, 4, 9, 10, 12"]),
    ('base', '0 8 1 7 FRAC SQUARE 6 DOT FRAC XTT MUL SQUARE EXE 1 0 1 1 EXE 2 EXE 1 0 EXE DOWN EXE',
     ["11 in base 10"]),
    ('div', '0 7 COS MUL MUL COS 8 COMMA DOT POW COS COMMA COS DIV EXE 5 3 ALPHA XTT 7 2 EXE 9 EXE EXE',
     ["a=1: 53172"]),
    ('fdv', '0 7 COS MUL MUL COS 8 COMMA DOT POW COS COMMA COS DIV EXE ALPHA XTT ALPHA FRAC ALPHA SQRT ALPHA XTT ALPHA FRAC ALPHA SQRT EXE 7 EXE EXE',
     ["Always divisible", "100100 = 14300×7"]),
    ('cntw', '0 XTT 6 6 XTT 8 COMMA SQUARE 7 SQUARE 8 DIV EXE DOWN ALPHA RPAR ALPHA SQUARE ALPHA 2 ALPHA SQUARE ALPHA RPAR EXE EXE',
     ["30 ways"]),
    ('cnt4', '0 XTT 6 6 XTT 8 COMMA SQUARE 7 SQUARE 8 DIV EXE EXE DOWN DOWN DOWN DOWN EXE 1 2 EXE 5 EXE 7 COMMA 5 EXE 2 COMMA 3 EXE EXE',
     ["210 ways", "Probability=(35)÷(132)"]),
    ('tay', '0 DIV XTT MINUS RPAR 9 6 EXE SHIFT EXP XTT RPAR EXE 1 EXE 3 EXE 1 DOT 1 EXE EXE',
     ["f(x)=(x-1)-(1)÷(2)(x-1)²+(1)÷(3)(x-1)³", "(143)÷(1500)"]),
    ('dser', '0 MUL SQUARE 6 COS SQUARE MUL DOT MUL 9 RPAR 1 DIV COS 9 8 EXE XTT ALPHA POW MINUS 2 ALPHA MINUS EXE EXE 0 EXE 1 EXE 2 EXE 4 EXE EXE EXE',
     ["y=1+2x-x²-(1)÷(3)x³"]),
    ('lbn', '0 RPAR SQUARE COS FRAC 8 COS DIV 0 EXE EXP 3 XTT RIGHT EXE XTT SQUARE EXE 4 EXE EXE',
     ["Derivative=81x²e^(3x)+216xe^(3x)+108e^(3x)"]),
    ('tan', '0 3 SQUARE COS SQUARE 6 MUL DIV 6 XTT MUL MUL EXE 3 SIN XTT RPAR PLUS 4 COS XTT RPAR SHIFT LPAR 2 EXE 0 EXE 3 6 0 EXE EXE',
     ["x = 103.2917192°", "x = 330.4480761°"]),
    ('tint', '0 3 SQUARE COS SQUARE 6 MUL DIV 6 XTT MUL MUL EXE FRAC 1 DOWN 3 PLUS 5 SIN XTT RPAR RIGHT EXE EXE EXE EXE',
     ["Integral=(ln(((3tan((x)÷(2))+1))÷((tan((x)÷(2))+3))))÷(4)+c"]),
    ('dsb', '0 MUL 1 FRAC MUL DIV COS DIV 1 DIV COS 9 8 DOT POW COS EXP EXP SQUARE 6 SQUARE 8 DIV COS XTT RPAR EXE XTT SQUARE EXE MINUS 4 XTT EXE 6 EXE 0 EXE EXE XTT SHIFT LPAR EXP ALPHA DIV EXE EXE EXE EXE EXE EXE EXE',
     ["y=ax³+bx²"]),
    ('bvp', '0 MUL 1 FRAC MUL DIV COS DIV 1 DIV COS 9 8 DOT POW COS EXP EXP SQUARE 6 SQUARE 8 DIV COS XTT RPAR EXE XTT SQUARE EXE MINUS 4 XTT EXE 6 EXE 0 EXE EXE XTT SHIFT LPAR EXP ALPHA DIV EXE 1 EXE 3 EXE EXE 2 EXE 2 0 EXE EXE',
     ["y=2x³+x²"]),
    ('ch', '0 SQRT XTT MINUS RPAR SQUARE MINUS DOT SIN XTT 7 COS RPAR DIV 9 8 EXE 2 COMMA 1 EXE 1 COMMA 3 EXE EXE 4 EXE EXE',
     ["M² = 5M-5I", "M⁴ = 75M-100I", "M⁻¹ = [[(3)÷(5),-(1)÷(5)][-(1)÷(5),(2)÷(5)]]"]),
    ('wpl', '0 3 DOT 4 RPAR XTT 8 SQUARE EXE FRAC 1 DOWN ALPHA 0 RIGHT EXE SHIFT CATALOG XTT FRAC MUL EXE ALPHA 0 RPAR SHIFT LPAR 2 EXE EXE EXE',
     ["Image: circle", "radius (1)÷(2)"]),
    ('dir1', '0 POW COS 6 SQUARE SQRT DIV COS 9 8 DOT SQRT 9 MUL COS 8 SQUARE MUL EXE 2 COMMA MINUS 1 COMMA 2 EXE EXE EXE EXE EXE',
     ["Cosines ((2)÷(3), -(1)÷(3), (2)÷(3))", "y-axis: 109.47°"]),
    ('dir2', '0 POW COS 6 SQUARE SQRT DIV COS 9 8 DOT SQRT 9 MUL COS 8 SQUARE MUL EXE EXE 6 0 EXE 4 5 EXE EXE EXE',
     ["z-axis: 60° or 120°"]),
    ('con1', '0 EXP 9 SQRT 1 MUL DOT POW COS 6 SQUARE SQRT DIV 6 COS PLUS EXE DOWN EXE EXE EXE 4 EXE 9 EXE EXE',
     ["(x²)÷(36)+(y²)÷(20) = 1"]),
    ('con2', '0 EXP COS 8 POW DOT SQRT 9 8 COS SQRT EXE EXE DOWN EXE EXE EXE EXE 1 0 EXE EXE FRAC 3 DOWN 4 RIGHT EXE EXE',
     ["(x²)÷(64)-(y²)÷(36) = 1", "e = (5)÷(4)"]),
    ('con5', '0 EXP COS 8 POW DOT SQRT 9 8 COS SQRT EXE DOWN EXE EXE FRAC 1 DOWN 2 RIGHT EXE 3 EXE EXE EXE',
     ["(x²)÷(36)+(y²)÷(27) = 1"]),
    ('crz2', '0 2 SQUARE SQRT DIV 9 6 DOT 4 6 9 POW 1 SQRT DIV EXE 2 COMMA ALPHA XTT COMMA 3 EXE 4 COMMA 6 COMMA ALPHA FRAC EXE 0 COMMA 0 COMMA 0 EXE EXE EXE',
     ["a = 3", "b = 6"]),
    ('crz3', '0 DIV 6 COS 4 RPAR SQUARE DOT 4 6 9 POW 1 SQRT DIV EXE 1 COMMA 2 COMMA 3 EXE 2 COMMA 0 COMMA 1 EXE EXE 1 COMMA 1 COMMA 4 EXE EXE',
     ["u×(v×w)=(25, -5, -5)", "Tetrahedron=(3)÷(2)"]),
    ('plane', '0 4 RPAR XTT 8 SQUARE DOT SQRT 9 8 DIV XTT COS 8 MUL EXE EXE EXE EXE LPAR 1 COMMA 0 COMMA 2 RPAR PLUS ALPHA DIV LPAR 1 COMMA 2 COMMA 1 RPAR EXE LPAR 2 COMMA 2 COMMA 3 RPAR PLUS ALPHA DIV LPAR 0 COMMA 1 COMMA 3 RPAR EXE EXE EXE EXE EXE EXE',
     ["5x-3y+z = 7"]),
    ('red3', '0 6 SQUARE POW 1 SQRT DIV COS 9 8 EXE XTT POW ALPHA 8 RIGHT SQRT LPAR 1 PLUS XTT POW 3 RIGHT EXE 0 EXE 1 EXE 5 EXE EXE',
     ["Iₙ = (4√(2))÷(2n+5)-(2n-4)÷(2n+5)Iₙ₋₃", "I(5)=(4+4√(2))÷(45)"]),
    ('red4', '0 6 SQUARE POW 1 SQRT DIV COS 9 8 EXE XTT POW ALPHA 8 RIGHT LPAR 1 MINUS XTT SQUARE RPAR POW FRAC 3 DOWN 2 EXE 0 EXE 1 EXE 4 EXE EXE',
     ["Iₙ = (n-1)÷(n+4)Iₙ₋₂", "I(4)=(3π)÷(256)"]),
    ('li', '0 RPAR 9 COMMA DOT COS 6 6 XTT DIV COS 9 8 XTT RPAR EXE SHIFT CATALOG RPAR 9 COMMA XTT FRAC EXE 2 RIGHT 3 RIGHT EXE DOWN DOWN DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE EXE',
     ["Proved", "The side with 2 is even"]),
    ('li2', '0 RPAR 9 COMMA DOT COS 6 6 XTT DIV COS 9 8 XTT RPAR EXE SHIFT CATALOG RPAR 9 COMMA XTT FRAC EXE 4 RIGHT 8 RIGHT EXE DOWN DOWN DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE EXE',
     ["Not true: rational"]),
    ('rk4', '0 6 1 8 COMMA SQUARE DOT LPAR 1 DIV DIV XTT EXE EXE DOWN DOWN DOWN DOWN EXE XTT PLUS ALPHA MINUS EXE 0 EXE 1 EXE DOT 1 EXE DOT 2 EXE EXE',
     ["x=0.2: y=1.242805142"]),
    ('meul', '0 7 9 POW COS EXP COS SQUARE POW DOT SQUARE 1 RPAR SQUARE 6 EXE EXE DOWN DOWN DOWN EXE XTT MINUS ALPHA MINUS SQUARE EXE 0 EXE 1 EXE DOT 1 EXE DOT 2 EXE EXE',
     ["x=0.2: y=0.8523314558"]),
    ('bis', '0 FRAC COS MUL SQUARE SQRT DIV COS 9 8 EXE DOWN XTT POW 3 RIGHT MINUS XTT MINUS 2 EXE 1 EXE 2 EXE 4 EXE EXE EXE',
     ["In (1.5, 1.5625)", "5 d.p.: 18 steps"]),
    ('bis2', '0 FRAC COS MUL SQUARE SQRT DIV COS 9 8 EXE DOWN XTT POW 3 RIGHT MINUS XTT MINUS 2 EXE 1 EXE 2 EXE EXE DOT 0 0 1 EXE EXE',
     ["Error under 0.001: 10 steps", "1.521 (3 d.p.)"]),
    ('sec', '0 MUL SQUARE SQRT XTT 8 DIV DOT 7 SQUARE DIV SIN 9 POW EXE EXE DOWN DOWN EXE XTT POW 3 RIGHT MINUS XTT MINUS 2 EXE 1 EXE 2 EXE EXE EXE EXE',
     ["x₈=1.521379707", "Faster than first order"]),
    ('newt', '0 MUL SQUARE SQRT XTT 8 DIV DOT 7 SQUARE DIV SIN 9 POW EXE EXE DOWN DOWN DOWN DOWN EXE XTT POW 3 RIGHT MINUS XTT MINUS 2 EXE 1 DOT 5 EXE 3 EXE EXE EXE',
     ["x₃=1.521379707", "Second order"]),
    ('rel', '0 6 SQUARE RPAR XTT PLUS XTT DIV COS 9 8 EXE EXE DOWN DOWN DOWN DOWN DOWN EXE COS XTT RPAR EXE DOT 5 EXE 4 EXE EXE EXE EXE',
     ["Best λ=0.59751", "0.73909 (5 d.p.)"]),
    ('seq', '0 9 6 POW SQUARE 6 DOT 9 EXP DOT SQRT 9 8 2 SQUARE 6 COMMA SQUARE 8 SQRT SQUARE EXE 1 DOT 5 COMMA 1 DOT 3 COMMA 1 DOT 2 1 COMMA 1 DOT 1 7 COMMA 1 DOT 1 5 EXE EXE EXE',
     ["Limit 1.13", "First order"]),
    ('seq3', '0 9 6 POW SQUARE 6 DOT 9 EXP DOT SQRT 9 8 2 SQUARE 6 COMMA SQUARE 8 SQRT SQUARE EXE 1 DOT 2 3 4 5 6 COMMA 1 DOT 1 3 4 5 6 COMMA 1 DOT 1 0 0 0 6 COMMA 1 DOT 0 8 7 8 6 EXE EXE EXE',
     ["Order about 1.4997", "1.08 (2 d.p.) is secure"]),
    ('qua', '0 7 COS POW 4 9 COS 8 DIV DOT 6 1 RPAR SQUARE EXE EXP XTT SQUARE RIGHT EXE 0 EXE 1 EXE EXE EXE EXE EXE EXE',
     ["M₈=1.459128344", "T₁₆=1.46442031", "S₁₆=1.462656321", "1.4627 (4 d.p.) is secure"]),
    ('dif', '0 SQRT SQUARE 8 DIV 6 XTT RPAR DOT POW COS EXP EXP SQUARE 6 SQUARE 8 SQRT SQUARE EXE EXE DOWN EXE SHIFT EXP XTT RPAR EXE 2 EXE DOT 1 EXE EXE EXE EXE',
     ["h=0.0125: 0.5000065106", "Second order"]),
    ('ndf', '0 SQRT SQUARE 8 DIV 6 XTT RPAR DOT POW COS EXP EXP SQUARE 6 SQUARE 8 SQRT SQUARE EXE DOWN EXE 2 EXE DOT 1 EXE EXE 1 DOT 2 1 COMMA 1 DOT 4 4 EXE EXE',
     ["f'(2)≈2.3"]),
    ('pol', '0 RPAR XTT COMMA 6 XTT 8 COMMA SQUARE EXE EXE DOWN EXE 1 COMMA 2 COMMA 4 EXE 3 COMMA 5 COMMA 1 5 EXE 3 EXE EXE',
     ["f(x)=x²-x+3"]),
    ('npol2', '0 8 SQUARE 3 DIV 9 8 DOT EXP 9 6 3 XTT 6 POW DOT POW COS EXP EXP SQUARE 6 SQUARE 8 SQRT SQUARE EXE DOWN 0 COMMA 1 COMMA 2 COMMA 3 COMMA 4 EXE 1 DOT 0 1 COMMA 2 DOT 5 2 COMMA 5 DOT 9 8 COMMA 1 1 DOT 5 1 COMMA 1 8 DOT 9 9 EXE EXE EXE EXE',
     ["About degree 2"]),
    ('err', '0 6 SQUARE RPAR XTT DIV COS 2 SQUARE DOT SQUARE 6 6 9 6 EXE DOWN SHIFT 7 EXE FRAC 2 2 DOWN 7 RIGHT EXE EXE',
     ["Absolute error 0.001264489267", "Relative 0.0004025"]),
    ('err2', '0 6 SQUARE RPAR XTT DIV COS 2 SQUARE DOT SQUARE 6 6 9 6 EXE EXE DOWN DOWN EXE XTT POW 3 RIGHT EXE 2 DOT 5 EXE DOT 0 5 EXE EXE',
     ["Error ≈±0.9375", "14.706125 to 16.581375"]),
    ('pgf', '0 4 COMMA EXP EXE DOWN ALPHA LPAR LPAR 1 PLUS 2 ALPHA DIV RPAR POW 3 RIGHT EXE EXE EXE EXE EXE EXE',
     ["k=(1)÷(27)", "E(X)=2", "Var(X)=(2)÷(3)", "P(X=3)=(8)÷(27)"]),
    ('pgf1', '0 4 COMMA EXP EXE EXE DOWN EXE 5 EXE DOT 3 EXE EXE EXE EXE EXE EXE',
     ["E(X)=(3)÷(2)", "P(X=2)=(3087)÷(10000)"]),
    ('svar', '0 EXP DOT DIV SQUARE MUL DIV EXE DOWN 1 2 DOT 1 COMMA 1 1 DOT 8 COMMA 1 2 DOT 6 COMMA 1 2 DOT 3 COMMA 1 1 DOT 9 COMMA 1 2 DOT 4 EXE EXE EXE DOT 0 5 EXE DOWN 5 EXE 9 5 EXE EXE',
     ["χ²=9.3667", "σ²: (0.0365, 0.5634)"]),
    ('sreg', '0 EXP DOT DIV SQUARE MUL DIV EXE EXE DOWN EXE EXE 8 EXE EXE EXE 1 1 EXE EXE EXE DOWN DOWN EXE 5 EXE EXE EXE',
     ["Reject if sy²÷sx²>4.761", "Reject if sx²÷sy²>3.95"]),
    ('stwo', '0 4 9 9 RPAR SQUARE POW EXE DOWN 1 2 COMMA 1 5 COMMA 1 1 COMMA 1 4 COMMA 1 3 EXE EXE EXE EXE 1 0 COMMA 9 COMMA 1 2 COMMA 1 1 EXE EXE EXE EXE EXE DOWN 5 EXE 9 5 EXE EXE',
     ["t=2.546", "(0.178, 4.822)"]),
    ('rank', '0 6 XTT 8 LPAR DOT MUL 1 7 EXE DOWN 1 2 COMMA 1 5 COMMA 1 8 COMMA 2 0 EXE 1 4 COMMA 1 9 COMMA 2 2 COMMA 2 5 COMMA 3 0 EXE EXE EXE EXE DOWN 5 EXE EXE',
     ["W=14", "P(W≤14) = 0.09524"]),
    ('sgn', '0 MUL COS COMMA 8 DOT DIV SQUARE MUL DIV EXE EXE DOWN EXE 3 COMMA 5 COMMA MINUS 2 COMMA 6 COMMA 7 COMMA 8 COMMA 1 COMMA 9 EXE EXE EXE EXE EXE DOWN 5 EXE EXE',
     ["P(X≤7)=0.9961"]),
    ('est', '0 SQUARE MUL DIV COS 7 XTT DIV 9 6 EXE DOWN ALPHA 7 EXE ALPHA MUL SQUARE EXE FRAC 1 DOWN 4 RIGHT COMMA FRAC 1 DOWN 4 RIGHT COMMA FRAC 1 DOWN 2 RIGHT EXE FRAC 1 DOWN 3 RIGHT COMMA FRAC 1 DOWN 3 RIGHT COMMA FRAC 1 DOWN 3 RIGHT EXE EXE EXE',
     ["Var(T)=(3s²)÷(8)", "T₂ is better"]),
    ('max', '0 SQUARE MUL DIV COS 7 XTT DIV 9 6 EXE EXE DOWN EXE FRAC XTT DOWN ALPHA XTT RIGHT EXE 0 EXE ALPHA XTT EXE ALPHA 8 EXE EXE',
     ["E(M)=(an)÷(n+1)", "Var(M)=(a²n)÷((n+1)²(n+2))"]),
    ('est1', '0 1 8 FRAC COS XTT MUL SQUARE POW DOT SQUARE MUL DIV COS 7 XTT DIV 9 6 EXE DOWN ALPHA 7 EXE ALPHA MUL SQUARE EXE 2 ALPHA 6 FRAC ALPHA 8 LPAR ALPHA 8 PLUS 1 RPAR RIGHT EXE FRAC 1 DOWN ALPHA 8 RIGHT EXE ALPHA 8 EXE EXE',
     ["Var(T)=(2s²(2n+1))÷(3n(n+1))", "T₂ is better"]),
    ('est2', '0 1 8 FRAC COS XTT MUL SQUARE POW DOT SQUARE MUL DIV COS 7 XTT DIV 9 6 EXE DOWN ALPHA 7 EXE ALPHA MUL SQUARE EXE ALPHA XTT COMMA ALPHA FRAC EXE FRAC 1 DOWN ALPHA 8 RIGHT EXE 2 COMMA ALPHA 8 MINUS 2 EXE EXE',
     ["Least when b = (1)÷(n)"]),
    ('frss1', '0 6 SQUARE MUL COS POW 1 XTT RPAR DOT MUL 1 7 EXE 1 0 EXE 4 DOT 2 EXE 7 DOT 5 EXE 3 3 DOT 6 EXE 8 8 EXE MINUS 5 2 DOT 4 EXE EXE EXE EXE 5 EXE 4 COMMA 8 EXE EXE',
     ["RSS=6.281", "r=-0.9637", "y=14.05-1.5595x", "Residual=0.1881"]),
    ('frss2', '0 6 MUL MUL EXE EXE EXE EXE 4 0 EXE 6 0 EXE EXE 3 DOT 1 PLUS DOT 9 XTT EXE EXE EXE EXE EXE EXE',
     ["RSS=27.6", "r=0.7348"]),
    ('geo1', '0 COMMA SQUARE 9 7 SQUARE DIV 6 COS SQRT DOT DIV SQUARE MUL DIV EXE EXE DOWN DOWN DOWN DOWN EXE DOT 3 EXE DOWN 5 EXE 9 EXE EXE EXE DOT 1 EXE DOWN EXE EXE EXE',
     ["CR: X≥10", "P(Type I)=0.040354", "Power=0.38742", "Power: (1-p)^9"]),
    ('geo3', '0 COMMA SQUARE 9 7 SQUARE DIV 6 COS SQRT DOT DIV SQUARE MUL DIV EXE EXE DOWN DOWN DOWN DOWN EXE DOT 3 5 EXE DOWN 5 EXE 1 4 EXE 3 EXE EXE DOT 2 EXE DOWN EXE EXE EXE',
     ["p-value=0.11319", "CR: X≥17", "P(Type II)=0.64816"]),
    ('des1', '0 4 9 3 SQUARE 6 DOT DIV SQUARE MUL DIV EXE EXE DOWN DOWN EXE 5 0 EXE EXE DOWN EXE 5 EXE EXE EXE 6 EXE 5 2 EXE DOWN EXE EXE DOT 1 EXE EXE',
     ["n=78", "c=51.117"]),
    ('msuc1', '0 MUL SQUARE SQRT 9 8 POW DOT SQRT 9 RPAR RPAR COS MUL COS 9 8 EXE DOWN ALPHA 7 EXE 2 ALPHA 7 EXE ALPHA 1 EXE 0 EXE EXE FRAC 1 DOWN 2 RIGHT EXE EXE DOWN EXE',
     ["Meet again if 0 ≤ e < 1"]),
    ('msuc2', '0 MUL SQUARE SQRT 9 8 POW DOT SQRT 9 RPAR RPAR COS MUL COS 9 8 EXE EXE DOWN EXE 2 ALPHA 7 EXE ALPHA 7 EXE ALPHA 1 EXE 0 EXE EXE 4 ALPHA 7 EXE 0 EXE EXE DOWN EXE',
     ["Yes: A and B meet again"]),
    ('msuc4', '0 MUL SQUARE SQRT 9 8 POW DOT SQRT 9 RPAR RPAR COS MUL COS 9 8 EXE DOWN ALPHA 7 EXE 3 ALPHA 7 EXE ALPHA 1 EXE 0 EXE EXE EXE EXE DOWN EXE',
     ["Again if f > (3e-1)÷(e+1)"]),
    ('msuc5', '0 MUL SQUARE SQRT 9 8 POW DOT SQRT 9 RPAR RPAR COS MUL COS 9 8 EXE DOWN ALPHA 7 EXE ALPHA LPAR ALPHA 7 EXE ALPHA 1 EXE 0 EXE FRAC 1 DOWN 2 RIGHT EXE FRAC 1 DOWN 4 RIGHT EXE EXE DOWN EXE',
     ["Meet again if 0 < k < (11)÷(4)"]),
    ('msuc7', '0 MUL SQUARE SQRT 9 8 POW DOT SQRT 9 RPAR RPAR COS MUL COS 9 8 EXE DOWN ALPHA 7 EXE 2 ALPHA 7 EXE ALPHA 1 EXE 0 EXE FRAC 1 DOWN 4 RIGHT EXE FRAC 1 DOWN 2 RIGHT EXE ALPHA POW EXE DOWN EXE',
     ["From the wall=(d)÷(3)", "Time after the first hit=(4d)÷(u)"]),
    ('wall1', '0 FRAC 9 1 8 SQRT SQUARE EXE EXE DOWN DOWN EXE 2 ALPHA COS PLUS ALPHA TAN EXE 7 ALPHA COS MINUS 4 ALPHA TAN EXE EXE FRAC 1 DOWN 3 RIGHT EXE 3 EXE DOWN EXE',
     ["Velocity after=3i+4j m/s", "Impulse=-12i+24j N s", "Energy lost=60 J"]),
    ('wall2', '0 FRAC 9 1 8 SQRT SQUARE EXE EXE DOWN DOWN EXE EXE 4 ALPHA COS MINUS 3 ALPHA TAN EXE ALPHA COS PLUS 3 ALPHA TAN EXE EXE EXE DOWN EXE',
     ["The wall is along 2i+j", "e=0.5"]),
    ('dens1', '0 POW SQUARE 8 MUL COS DIV MINUS DOT 2 XTT 6 COS SQUARE MUL EXE DOWN FRAC XTT DOWN 2 RIGHT EXE 0 EXE 4 EXE EXE EXE EXE EXE EXE EXE ALPHA LPAR LPAR 1 PLUS XTT RIGHT EXE DOWN EXE',
     ["(32)÷(11)", "(8)÷(11)"]),
    ('dens2', '0 POW SQUARE 8 MUL COS DIV MINUS DOT 2 XTT 6 COS SQUARE MUL EXE EXE DOWN DOWN DOWN EXE 0 EXE ALPHA RPAR EXE EXE 1 PLUS FRAC XTT DOWN ALPHA RPAR RIGHT EXE DOWN EXE',
     ["(5l)÷(9)"]),
    ('nbclt', '0 SQRT SQUARE 8 DIV 6 XTT RPAR DOT RPAR COS 7 COS DIV EXE EXE DOWN EXE DOWN ALPHA 8 ALPHA FRAC LPAR 3 COMMA DOT 2 5 RPAR EXE 4 0 EXE EXE EXE EXE EXE EXE EXE DOWN EXE 4 6 0 EXE EXE EXE EXE EXE EXE',
     ["W~N(480,1440)", "P(W<460)=0.2991"]),
    ('fixd', '0 MUL SQUARE SQRT XTT 8 DIV DOT 7 SQUARE DIV SIN 9 POW EXE EXE DOWN DOWN DOWN EXE XTT POW 3 RIGHT MINUS XTT MINUS 2 EXE 1 DOT 5 EXE 3 EXE EXE EXE',
     ["It does not converge"]),
    ('fix', '0 MUL SQUARE SQRT XTT 8 DIV DOT 7 SQUARE DIV SIN 9 POW EXE EXE DOWN DOWN DOWN EXE COS XTT RPAR EXE DOT 5 EXE 4 EXE EXE EXE',
     ["Ratio -0.67361", "Extrapolated 0.7376528714"]),
    ('red5', '0 6 SQUARE POW 1 SQRT DIV COS 9 8 EXE XTT POW ALPHA 8 RIGHT SQRT LPAR 4 MINUS XTT SQUARE RPAR EXE 0 EXE 2 EXE 4 EXE EXE',
     ["Iₙ = (4n-4)÷(n+2)Iₙ₋₂", "I(4)=2π"]),
    ('ties', '0 MUL 4 SQUARE XTT 6 7 XTT 8 EXE 1 COMMA 2 COMMA 2 COMMA 4 COMMA 5 COMMA 6 EXE 2 COMMA 1 COMMA 3 COMMA 3 COMMA 6 COMMA 5 EXE EXE EXE DOWN 5 EXE EXE',
     ["rs=0.8143", "r of ranks=0.8088"]),
    ('zero', '0 POW SQUARE 8 MUL COS DIV MINUS DOT 2 XTT 6 COS SQUARE MUL EXE DOWN FRAC XTT DOWN 2 RIGHT EXE 0 EXE 0 EXE EXE EXE EXE EXE EXE EXE ALPHA LPAR LPAR 1 PLUS XTT RIGHT EXE DOWN EXE',
     ["Math ERROR"]),
    ('total', '0 XTT 6 6 XTT 8 COMMA SQUARE 7 SQUARE 8 DIV EXE EXE DOWN DOWN DOWN DOWN EXE 1 3 EXE 5 EXE 7 COMMA 5 EXE 2 COMMA 3 EXE EXE',
     ["The groups have 12 together"]),
    ('dsu', '0 MUL 1 FRAC MUL DIV COS DIV 1 DIV COS 9 8 DOT POW COS EXP EXP SQUARE 6 SQUARE 8 DIV COS XTT RPAR EXE XTT SQUARE EXE MINUS 2 XTT LPAR XTT PLUS 1 RPAR EXE 2 LPAR XTT PLUS 1 RPAR EXE XTT POW 3 RIGHT EXP 3 XTT RIGHT EXE EXE ALPHA MINUS SHIFT LPAR XTT ALPHA 1 EXE EXE EXE EXE EXE EXE EXE',
     ["y=axe^(2x)+bx+(xe^(3x))÷(3)", "(Z is the question's u)"]),
    ('mtg', '0 7 COS POW 4 9 COS 8 DIV DOT 6 1 RPAR SQUARE EXE DOWN DOWN DOWN DOWN DOWN 1 EXE DOT 7 1 2 3 COMMA DOT 7 6 4 5 EXE EXE',
     ["Extrapolated 0.7941733333", "0.8 (1 d.p.) is secure"]),
    ('reck', '0 6 SQUARE SQRT 1 6 6 SQUARE 8 SQRT SQUARE DOT 9 6 POW SQUARE 6 EXE ALPHA 2 SHIFT LPAR 2 ALPHA 1 LPAR 1 MINUS ALPHA LPAR ALPHA 1 RPAR MINUS 3 0 0 EXE EXE 1 0 0 0 EXE EXE EXE EXE EXE',
     ["Constant if k = (7)÷(20000)"]),
]
# 2. a question's words, the row they find first
WORDS = [
    ("solve the recurrence", "Further: Recurrence"),
    ("saddle point", "Further: Surface"),
    ("tangent plane", "Further: Surface"),
    ("cayley table", "Further: Groups"),
    ("subgroup", "Further: Groups"),
    ("isomorphic", "Further: Groups"),
    ("binary operation", "Further: Binary"),
    ("euclidean algorithm", "Further: Euclid"),
    ("congruence", "Further: Congruences"),
    ("chinese remainder", "Further: Congruences"),
    ("fermat little", "Further: Remainders"),
    ("quadratic residue", "Further: Remainders"),
    ("number base", "Further: Number Bases"),
    ("leibnitz", "Further: Leibnitz"),
    ("weierstrass", "Further: t=tan"),
    ("series solution", "Further: Series Solution"),
    ("substitution differential", "Further: DE by a Sub"),
    ("cayley hamilton", "Further: Cayley-Hamilton"),
    ("w plane", "Further: w=f(z)"),
    ("direction cosines", "Further: Direction"),
    ("focus directrix", "Further: Conic from"),
    ("bisection", "Further: Root by"),
    ("relaxation", "Further: Root by"),
    ("ratio of differences", "Further: Ratio"),
    ("lagrange", "Further: Polynomial"),
    ("newton forward difference", "Further: Polynomial"),
    ("relative error", "Further: Relative Error"),
    ("runge kutta", "Further: Euler"),
    ("generating function", "Further: Generating"),
    ("f test", "Further: Variance, F Test"),
    ("pooled", "Further: Difference of Two"),
    ("rank sum", "Further: Rank-Sum"),
    ("unbiased estimator", "Further: Estimators"),
    ("power of test", "Further: Test, Type I"),
    ("volume tetrahedron", "Further: Vector Product"),
    ("residual sum of squares", "Further: RSS"),
    ("power function", "Further: Test, Type I"),
    ("second collision", "Further: Another"),
    ("third sphere", "Further: Another"),
    ("variable density", "Further: Centre of Mass, Curve"),
]
ALEVEL = ["stationary point", "differential equation", "hypothesis test", "binomial expansion", "newton raphson", "trapezium rule", "sequence", "regression line", "vectors", "iteration", "integral", "parametric", "normal distribution", "moments", "proof"]
rows = lambda d: [t for x, y, t in sorted(d, key=lambda r: r[1]) if x in SL.XS and y >= SL.Y0]
jobs = {}
for n, k, w in Q: jobs[n] = (k + (' DOWN' * 80 + ' EXE' + ' DOWN' * 60 if re.match('msuc|wall|dens', n) else ' DOWN' * 110), False)       # (V210FORMLOOK, Mechanics: EXE, its Working; what was at rest is typed: 0)
for q in [q for q, r in WORDS] + ALEVEL: jobs['Question ' + q] = ('0 ' + WORD(q), False)
for q in ('recurrence', 'cayley', 'estimator', 'relaxation'): jobs['off ' + q] = ('SHIFT CATALOG ' + WORD(q), True)
with ThreadPoolExecutor(os.cpu_count() or 4) as ex: R = dict(zip(jobs, ex.map(lambda j: run(*j), jobs.values())))
for n, k, want in Q:
    rc, segs = R[n]
    seen = flat(' '.join(t for s in segs[len(k.split()) - 1:] for x, y, t in s))
    miss = [w for w in want if flat(w) not in seen]
    check(n, rc == 0 and not miss, 'not shown: %r' % miss)
for q, r in WORDS:
    got = [full(t) for t in rows(R['Question ' + q][1][-1])]
    check('search: ' + q, got and got[0].startswith(r), got[:3])
for q in ALEVEL:                            # (Further rows come after the A-level ones)
    got = [full(t) for t in rows(R['Question ' + q][1][-1])]
    check('search, A-level first: ' + q, got and not got[0].startswith('Further'), got[:3])
for q in ('recurrence', 'cayley', 'estimator', 'relaxation'): check('+ off: ' + q, not any('Further' in t for s in R['off ' + q][1] for x, y, t in s))
print('passed %d of %d' % (passed, total))
