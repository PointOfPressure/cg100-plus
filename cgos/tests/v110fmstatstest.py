#!/usr/bin/env python3
"""V110FMSTATS: Further Maths statistics (OCR B MEI H645, Y422 Statistics Major and Y432 Minor) from HOME, as a student
with the question and the calculator types it.    tests/v110fmstatstest.py [-v]          COST_SIM=path: another build
1. the parts of Y422 June 2023, 2024 and 2025 and Y432 June 2024: the keys as they were pressed (HOME, CATALOG, the
   question's own words, the values as printed), then DOWN to the end of the result; the mark scheme's answer and method
   lines must all be there (v110fmstats_check.py works the same answers out with SymPy and mpmath);
2. a Further question's words find its type, and an A-level question's words list A-level rows first;
3. what is typed wrong is said at once; 4. + off (SIM_VANILLA=1): none of it.
Prints 'passed N of M'."""
from said import Said
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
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
       b'\xe5\xc5': '⁵', b'\xe5\xc6': '⁶', b'\xe5\xc9': '⁹', b'\x90': 'x', b'\xe5\xde': 'ₙ', b'\xe6\x4b': 'μ', b'\xe6\x51': 'σ', b'\xe6\x50': 'ρ', b'\xe5\x51': 'Σ', b'\xe5\xbe': '±',
       b'\xe6\x56': 'χ', b'\xe6\x4a': 'λ', b'\xc2': 'x̄', b'\x11': '≠'}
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
    for part in re.split(r'\n(?=KEY )', p.stderr.decode('latin-1')):
        segs.append([(int(m.group(1)), int(m.group(2)), decode(m.group(3))) for m in re.finditer(r'^(?:TEXT|MATH|FIELD) (-?\d+) (-?\d+) (.*)$', part, re.M)])
    return p.returncode, segs
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
flat = lambda s: re.sub(r'[\s()]+', '', s)        # (a fraction is logged with brackets round its two parts)


# 1. (the part, the keys after HOME CATALOG, what the result must show)
Q = [
    ("Jun23 q1b_q1c", "4 9 COS MUL MUL 9 8 EXE DOWN DOWN 1 0 0 0 0 EXE 1 DIV 1 2 9 6 EXE DOWN DOWN 1 0 EXE DOWN DOWN DOWN 1 0 EXE DOWN DOWN EXE",
     ["Mean = np = 10000×0.0007716 = 7.716", "P(X=10) = 0.091865", "P(X>10) = 1-P(X≤10) = 1-0.84304 = 0.15696"]),
    ("Jun23 q1b_why", "SQUARE PLUS 4 RPAR XTT COS 8 DOWN EXE EXE 1 EXE",
     ["n is large and p is small, so Poisson is a good model too.", "The trials are independent."]),
    ("Jun23 q1d", "4 SQUARE 9 4 RPAR SQUARE EXE EXE 1 2 0 EXE 1 DIV 1 2 9 6 EXE EXE 1 1 EXE 5 0 EXE EXE 1 2 EXE EXE",
     ["P(X≥1) = 1-0.984681 = 0.015319", "P(Y≤2) = 0.95865"]),
    ("Jun23 q2", "6 SQUARE RPAR COS XTT FRAC COS RPAR COS DIV MINUS EXE ALPHA MINUS SHIFT LPAR MINUS 1 0 DOT 2 6 XTT PLUS 1 0 1 3 EXE 0 DOT 5 9 8 6 EXE DOWN 5 COMMA MINUS 4 EXE MINUS 3 EXE 1 0 EXE EXE",
     ["x = 5: y = 961.7", "x = -4: y = 1054.04", "inside the data (interpolation), but the points do not lie close to the line", "it is outside the data (-3 to 10): extrapolation"]),
    ("Jun23 q3a", "EXP COS 6 MUL DIV DOT DIV COS 7 SQUARE EXE 0 DOT 5 5 EXE DOWN DOWN 3 EXE DOWN DOWN DOWN DOWN EXE",
     ["P(X>3) = no success in the first 3 = 0.45^3 = 0.091125", "E(X) = 1÷p = 1.8182", "Var(X) = (1-p)÷p² = 1.4876"]),
    ("Jun23 q3c", "EXP COS 6 MUL DIV DOT DIV COS 7 SQUARE EXE 0 DOT 5 5 EXE DOWN 5 EXE DOWN DOWN DOWN DOWN DOWN EXE",
     ["4 failures, then a success: 0.45^4×0.55", "P(X=5) = 0.022553"]),
    ("Jun23 q3d", "EXP COS EXP DIV SIN DOT DIV COS 7 SQUARE EXE 0 DOT 5 5 EXE 5 EXE 1 0 EXE DOWN DOWN DOWN DOWN DOWN EXE",
     ["4 successes in the first 9 tries, B(9, 0.55), then a success:", "0.21276×0.55", "P(X=10) = 0.11702"]),
    ("Jun23 q3e", "EXP COS 6 MUL DIV DOT DIV COS 7 SQUARE EXE DOWN DOWN 2 EXE DOWN DOWN DOWN 0 DOT 2 4 9 6 EXE EXE 2 EXE",
     ["p²-p+0.2496 = 0", "p = 0.48 or p = 0.52", "and it is the smaller: p = 0.48"]),
    ("Jun23 q4a", "DIV SIN COS SQRT LPAR 8 SQUARE MUL MUL DOWN EXE EXE 1 EXE 1 3 DOT 1 2 5 COMMA DOT 0 3 EXE 1 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE 1 DOWN 3 1 EXE DOWN DOWN DOWN EXE",
     ["W~N(31.25, 0.009)", "P(W<31) = 0.004204"]),
    ("Jun23 q4b", "DIV SIN COS SQRT LPAR 8 SQUARE MUL MUL DOWN EXE EXE 1 EXE 1 3 DOT 1 2 5 COMMA DOT 0 3 EXE 1 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE 2 DOWN 3 1 EXE DOWN DOWN DOWN EXE",
     ["Var(W) = 10²×0.03² = 0.09", "P(W<31) = 0.2023"]),
    ("Jun23 q4c", "DIV SIN COS SQRT LPAR 8 SQUARE MUL MUL DOWN EXE EXE 1 EXE 1 3 DOT 1 2 5 COMMA DOT 0 3 EXE DOWN 3 DOT 1 1 7 COMMA DOT 0 3 EXE DOWN 3 DOT 1 0 9 COMMA DOT 0 3 EXE DOWN DOWN DOWN EXE 1 9 DOT 4 EXE DOWN DOWN DOWN DOWN EXE",
     ["W~N(9.351, 0.0027)", "P(W>9.4) = 0.1728"]),
    ("Jun23 q4d", "DIV SIN COS SQRT LPAR 8 SQUARE MUL MUL DOWN EXE EXE 1 EXE 2 3 DOT 1 2 5 COMMA DOT 0 3 EXE 1 0 EXE 3 DOT 1 1 7 COMMA DOT 0 3 EXE 1 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["D~N(0.08, 0.018)", "P(D<0) = 0.2755"]),
    ("Jun23 q5a", "SQRT 9 8 EXP COS POW SQUARE 8 SQRT SQUARE DOT COS 8 DIV SQUARE 6 2 XTT RPAR EXE DOWN DOWN 4 0 EXE DOWN DOWN 7 6 5 EXE 1 5 0 6 5 EXE EXE 1 EXE 1 9 5 EXE DOWN 2 0 EXE DOWN DOWN DOWN EXE",
     ["= 19.125 ± 1.96×3.3373÷√40", "18.0908 < μ < 20.1592", "by the Central Limit Theorem the sample mean is nearly Normal", "if the population is Normally distributed, the t distribution can be used"]),
    ("Jun23 q5d", "SQRT 9 8 EXP COS POW SQUARE 8 SQRT SQUARE DOT COS 8 DIV SQUARE 6 2 XTT RPAR EXE DOWN DOWN DOWN 1 9 DOT 6 8 EXE DOWN DOWN DOWN DOWN DOWN DOWN 0 DOT 4 2 7 7 EXE 2 0 EXE DOWN DOWN DOWN EXE",
     ["19.2523 < μ < 20.1077", "20 is in the interval"]),
    ("Jun23 q6b", "MUL 1 7 7 XTT 6 MINUS DOT MUL DIV XTT DIV COS MUL DIV COS SQRT MUL EXE 2 0 EXE 3 4 2 DOT 1 EXE 2 7 3 DOT 6 5 EXE 5 9 8 9 DOT 5 3 EXE 3 9 1 9 DOT 5 3 EXE 4 7 1 3 DOT 6 2 EXE DOWN DOWN DOWN DOWN DOWN EXE 3 5 EXE EXE",
     ["Sxy = Σxy-ΣxΣy÷n", "= 0.2112", "H0: ρ=0", "where ρ is the population correlation coefficient", "Critical value 0.4438", "There is insufficient evidence at the 5% level to suggest that there is correlation"]),
    ("Jun23 q6a", "SQUARE PLUS 4 RPAR XTT COS 8 DOWN EXE EXE 6 EXE",
     ["roughly in an ellipse", "bivariate Normal distribution"]),
    ("Jun23 q6d", "SQUARE PLUS 4 RPAR XTT COS 8 DOWN EXE EXE 8 EXE",
     ["Its values were chosen by the experimenter, so it has no probability distribution."]),
    ("Jun23 q9b", "FRAC COS XTT MUL EXE EXE 5 EXE",
     ["what they expect may affect what they write down"]),
    ("Jun23 q7", "3 SIN COS SQRT SIN DOT DIV SQUARE MUL DIV EXE 1 DOT 0 8 7 COMMA 1 DOT 1 7 1 COMMA 1 DOT 0 4 7 COMMA DOT 8 4 6 COMMA DOT 9 0 9 COMMA 1 DOT 0 5 2 COMMA 1 DOT 0 4 2 COMMA DOT 8 9 3 COMMA 1 DOT 0 2 1 COMMA 1 DOT 0 8 5 COMMA 1 DOT 0 9 6 COMMA DOT 9 3 1 EXE DOWN DOWN DOWN DOWN DOWN DOWN 1 EXE EXE 2 5 EXE EXE 1 0 DOT 2 5 8 EXE EXE 2 EXE",
     ["consistent with the data coming from a Normal distribution", "H0: μ=1", "H1: μ>1", "s = √0.0096251 = 0.098108", "t = (x̄-μ)÷(s÷√n)", "= 0.5296", "11 degrees of freedom", "0.5296 < 1.796", "Do not reject H0"]),
    ("Jun23 q8a", "1 8 COS EXP 9 6 7 DOT POW COS MUL DIV 6 COS FRAC 1 DIV COS 9 8 EXE EXE 1 0 EXE 1 0 EXE DOWN DOWN 3 EXE 5 EXE 1 0 0 EXE 2 6 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["= 0.42", "P(T≤25) = 0.5", "N(25, 0.41667)", "P(x̄>26) = 0.06067"]),
    ("Jun23 q8c", "MUL COS 7 1 RPAR XTT DIV COS 9 8 DOWN EXE 4 8 EXE 1 0 0 EXE EXE",
     ["48÷100 = 0.48", "52÷100 = 0.52"]),
    ("Jun23 q9a", "XTT MUL MUL 9 SQRT COS XTT DIV COS 9 8 EXE 1 2 COMMA 1 1 EXE 1 5 7 COMMA 7 0 EXE DOWN DOWN DOWN DOWN 5 EXE EXE",
     ["e.g. 23×169÷250 = 15.548", "0.8096, 1.6893", "= 2.7521", "(2-1)×(2-1) = 1", "critical value 3.841", "insufficient evidence at the 5% level to suggest that there is an association"]),
    ("Jun23 q10", "POW SQUARE 8 MUL COS DIV MINUS DOT EXP 1 8 SQRT DIV COS 9 8 EXE EXE 1 FRAC 4 DOWN 1 5 RIGHT LPAR FRAC ALPHA XTT DOWN XTT SQUARE RIGHT PLUS 3 XTT SQUARE MINUS FRAC 7 DOWN 2 RIGHT RPAR EXE 1 EXE 2 EXE DOWN DOWN DOWN DOWN DOWN 1 DOT 7 4 EXE NEXTTAB",
     ["a = (1)÷(2)", "m = 1.7373", "F(1.735) = 0.4965, F(1.745) = 0.5119", "so the median is 1.74 to 2 decimal places"]),
    ("Jun23 q11", "POW COS MUL SQRT 6 SQUARE DIV SQUARE DOT 6 XTT 8 POW 9 7 DOWN DOWN EXE 1 COMMA 0 EXE ALPHA 4 COMMA 1 MINUS ALPHA 4 EXE DOWN DOWN 5 0 EXE 0 DOT 2 EXE NEXTTAB",
     ["E(X) = p", "-p²+p", "(variances add because they are independent)"]),
    ("Jun24 q1", "4 6 9 FRAC XTT FRAC COS RPAR COS DIV MINUS DOT POW COS MUL DIV 6 COS FRAC 1 DIV COS 9 8 DOWN DOWN DOWN DOWN DOWN EXE 0 COMMA 1 COMMA 2 COMMA 3 COMMA 4 COMMA 5 COMMA 6 EXE DOT 0 5 COMMA DOT 1 COMMA DOT 2 5 COMMA DOT 3 COMMA DOT 1 5 COMMA DOT 1 COMMA DOT 0 5 EXE DOWN 5 0 0 XTT PLUS 1 0 0 0 EXE NEXTTAB",
     ["Y = 500x+1000", "= 2450", "= 522500"]),
    ("Jun24 q3c", "DIV 9 DIV XTT RPAR DOWN DOWN EXE EXE 1 EXE 2 4 6 COMMA 3 DOT 1 EXE DOWN 3 5 COMMA 2 DOT 4 EXE DOWN 1 2 COMMA 2 DOT 2 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["D~N(-1, 20.21)", "P(D<0) = 0.588"]),
    ("Jun24 q3d", "DIV 9 DIV XTT RPAR DOWN DOWN EXE EXE 1 EXE 1 3 5 COMMA 2 DOT 4 EXE DOWN 4 6 COMMA 3 DOT 1 EXE DOWN 1 2 COMMA 2 DOT 2 EXE DOWN DOWN DOWN EXE 1 DOWN 9 0 EXE DOWN 5 EXE DOWN EXE",
     ["W~N(93, 4.042)", "P(W<90) = 0.06783"]),
    ("Jun24 q4", "4 6 9 FRAC XTT FRAC COS RPAR COS DIV MINUS DOT POW SQUARE 8 MUL COS DIV MINUS DOT EXP 1 8 SQRT DIV COS 9 8 EXE EXE 1 ALPHA XTT XTT EXE 0 EXE 5 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN 0 EXE 5 EXE NEXTTAB",
     ["1250a = 1", "m = 25√(2)", "(= 35.355)"]),
    ("Jun24 q5a", "SQUARE PLUS 4 RPAR XTT COS 8 DOWN EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE EXE",
     ["by the Central Limit Theorem the sample mean is nearly Normal, whatever the population is."]),
    ("Jun24 q5b", "SQRT 9 8 EXP COS POW SQUARE 8 SQRT SQUARE DOT COS 8 DIV SQUARE 6 2 XTT RPAR EXE DOWN DOWN DOWN 0 DOT 5 8 6 EXE DOWN DOWN DOWN DOWN DOWN DOWN 0 DOT 5 5 7 EXE DOWN DOWN DOWN DOWN EXE",
     ["0.029 < μ < 1.143", "0 is not in the interval, so it suggests there is a difference in the means"]),
    ("Jun24 q5d", "SQRT 9 8 EXP COS POW SQUARE 8 SQRT SQUARE DOT COS 8 DIV SQUARE 6 2 XTT RPAR EXE DOWN DOWN 4 0 EXE 0 DOT 5 8 6 EXE 2 DOT 1 4 EXE DOWN DOWN EXE 1 EXE 1 9 5 EXE DOWN 0 EXE DOWN DOWN DOWN EXE",
     ["= 0.586 ± 1.96×2.14÷√40", "-0.0771807 < μ < 1.24918", "0 is in the interval"]),
    ("Jun24 q6", "MUL 4 SQUARE XTT 6 7 XTT 8 EXE 2 2 COMMA 2 9 COMMA 3 6 COMMA 3 9 COMMA 5 3 COMMA 5 7 COMMA 6 0 COMMA 7 1 COMMA 7 6 COMMA 8 2 EXE 3 8 COMMA 4 6 COMMA 4 2 COMMA 4 9 COMMA 3 7 COMMA 4 7 COMMA 3 6 COMMA 3 3 COMMA 3 4 COMMA 2 4 EXE DOWN DOWN EXE 1 5 EXE EXE",
     ["Σd² = 284", "rs = 1-6Σd²÷(n(n²-1))", "= -0.7212", "Critical value -0.5636", "negative association between"]),
    ("Jun24 q7", "8 9 6 7 XTT RPAR COS DIV MINUS EXE 6 DOT 2 0 COMMA 1 0 DOT 7 2 COMMA 1 1 DOT 4 2 COMMA 1 6 DOT 3 2 COMMA 1 5 DOT 3 3 COMMA 1 0 DOT 5 6 COMMA 8 DOT 8 3 COMMA 9 DOT 2 1 COMMA 7 DOT 7 8 COMMA 1 4 DOT 3 2 EXE DOWN DOWN DOWN DOWN DOWN DOWN 9 DOT 4 EXE EXE 3 5 EXE EXE 1 0 DOT 6 8 EXE EXE 2 EXE",
     ["H0: μ=9.4", "= 1.585", "9 degrees of freedom", "|1.585| < 2.262", "Do not reject H0"]),
    ("Jun24 q7e", "8 9 6 7 XTT RPAR COS DIV MINUS EXE 6 DOT 2 0 COMMA 1 0 DOT 7 2 COMMA 1 1 DOT 4 2 COMMA 1 6 DOT 3 2 COMMA 1 5 DOT 3 3 COMMA 1 0 DOT 5 6 COMMA 8 DOT 8 3 COMMA 9 DOT 2 1 COMMA 7 DOT 7 8 COMMA 1 4 DOT 3 2 EXE DOWN DOWN DOWN DOWN DOWN DOWN 9 DOT 4 EXE EXE 3 5 EXE EXE 1 0 DOT 0 0 7 EXE EXE 1 EXE",
     ["Use a Wilcoxon test", "H0: median = 9.4", "W+ (above) = 4+6+10+9+3+8 = 40", "T is the smaller: T = 15", "Critical value 8", "15 > 8"]),
    ("Jun24 q8b", "6 SQUARE COMMA 6 SQUARE MUL MUL COS 9 8 DOT RPAR COS 8 SQUARE DOWN DOWN EXE 1 1 EXE 6 5 2 DOT 5 EXE 5 0 6 7 EXE 4 1 9 8 7 DOT 3 5 EXE 2 4 5 6 8 1 3 EXE 3 1 5 9 2 8 DOT 2 EXE DOWN DOWN 4 0 EXE DOWN DOWN DOWN DOWN EXE",
     ["y=4.6806x+182.99"]),
    ("Jun24 q8d", "6 SQUARE RPAR COS XTT FRAC COS RPAR COS DIV MINUS EXE ALPHA MINUS SHIFT LPAR 4 DOT 6 8 0 6 XTT PLUS 1 8 2 DOT 9 9 EXE DOWN 0 DOT 7 6 5 EXE 4 0 COMMA 1 1 0 EXE 2 5 EXE 8 5 EXE EXE",
     ["x = 40: y = 370.214", "x = 110: y = 697.856", "extrapolation"]),
    ("Jun24 q9", "XTT MUL MUL 9 SQRT COS XTT DIV COS 9 8 EXE 2 COMMA 2 1 COMMA 1 9 EXE 1 3 COMMA 4 7 COMMA 1 8 EXE DOWN DOWN DOWN DOWN 5 EXE EXE",
     ["Row 1: 5.25, 23.8, 12.95", "= 7.9504", "critical value 5.991", "There is sufficient evidence at the 5% level"]),
    ("Jun24 q10a", "DIV 9 DIV XTT RPAR DOWN DOWN EXE EXE 1 EXE 1 ALPHA 1 LPAR 0 COMMA 6 RPAR EXE DOWN ALPHA 1 LPAR 0 COMMA 4 RPAR EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["E(W) = 3+2 = 5", "= 4.333333333", "Not Normal: too few of them"]),
    ("Jun24 q10b", "1 8 COS EXP 9 6 7 DOWN DOWN DOWN EXE EXE 1 0 EXE 1 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["E(X)=5", "(25)÷(3)"]),
    ("Jun24 q10d", "DIV 9 DIV XTT RPAR DOWN DOWN EXE EXE 1 EXE 1 ALPHA 1 LPAR 0 COMMA 6 RPAR EXE 4 0 EXE ALPHA 1 LPAR 0 COMMA 4 RPAR EXE 4 0 EXE DOWN DOWN DOWN DOWN EXE 1 2 1 0 EXE DOWN DOWN DOWN DOWN EXE",
     ["by the Central Limit Theorem it is approximately Normal", "W~N(200, 173.33)", "P(W>210) = 0.2238"]),
    ("Jun24 q11b", "1 8 COS EXP 9 6 7 DOWN DOWN DOWN EXE EXE 2 2 5 EXE ALPHA 8 EXE DOWN DOWN DOWN DOWN 1 0 0 EXE DOWN DOWN LPAR ALPHA 8 PLUS 2 5 RPAR DIV 2 EXE DOWN DOWN DOWN DOWN EXE",
     ["Even: P=(1)÷(2)", "Odd: P=(n-25)÷(2(n-24))"]),
    ("Jun24 q11c", "1 8 COS EXP 9 6 7 DOWN DOWN DOWN EXE EXE 2 2 5 EXE 7 5 EXE DOWN DOWN DOWN DOWN 1 0 0 EXE DOWN 4 8 EXE DOWN DOWN DOWN DOWN DOWN EXE",
     ["N(50, 2.1667)", "P(x̄<48) = 0.08712", "use a continuity correction", "0.08658"]),
    ("Jun24 q12", "SQRT 1 7 1 RPAR XTT DIV COS 2 SQUARE DOT POW COS MUL DIV 6 COS FRAC 1 DIV COS 9 8 DOWN DOWN DOWN EXE EXE 2 ALPHA XTT LPAR XTT SQUARE PLUS ALPHA FRAC XTT PLUS ALPHA SQRT RPAR EXE 2 0 EXE 3 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN 2 7 EXE DOWN DOWN DOWN 2 5 EXE 1 1 DIV 2 4 EXE NEXTTAB",
     ["400a+20ab+ac = 0", "900a+30ab+ac = 1", "a=(1)÷(600)", "b=10", "c=-600", "(67)÷(200)"]),
    ("Jun24 q2", "SQRT 9 8 MUL DIV XTT 8 DIV DOT XTT 2 SQUARE 6 XTT COMMA SQUARE DOT 6 XTT DIV SQUARE EXE DOWN 0 DOT 6 EXE DOWN DOWN DOWN DOWN 1 EXE DOWN DOWN DOWN 1 EXE DOWN DOWN EXE",
     ["mean = variance = SD² = 0.6² = 0.36", "P(X=1) = 0.25116", "P(X>1) = 1-P(X≤1) = 1-0.94884 = 0.05116"]),
    ("Jun24 q2c", "SQRT 9 8 MUL DIV XTT 8 DIV DOT XTT 2 SQUARE 6 XTT COMMA SQUARE DOT 6 XTT DIV SQUARE EXE DOWN 0 DOT 6 EXE DOWN DOWN 2 0 EXE DOWN DOWN DOWN 5 EXE DOWN DOWN DOWN DOWN EXE",
     ["0.36×20 = 7.2", "P(X<5) = P(X≤4) = 0.15552"]),
    ("Jun25 q3", "SQRT 9 8 EXP COS POW SQUARE 8 SQRT SQUARE DOT COS 8 DIV SQUARE 6 2 XTT RPAR EXE DOWN DOWN 5 0 EXE 2 4 DOT 8 7 8 EXE 0 DOT 5 6 6 4 EXE DOWN DOWN EXE 1 EXE 1 9 5 EXE DOWN 2 5 EXE DOWN DOWN DOWN EXE",
     ["24.721 < μ < 25.035", "25 is in the interval"]),
    ("Jun25 q3d", "SQRT 9 8 EXP COS POW SQUARE 8 SQRT SQUARE DOT COS 8 DIV SQUARE 6 2 XTT RPAR EXE DOWN DOWN 5 0 EXE 2 4 DOT 8 7 8 EXE 0 DOT 5 6 6 4 EXE DOWN DOWN EXE 1 EXE 1 9 0 EXE DOWN 2 5 EXE DOWN DOWN DOWN EXE",
     ["24.7462 < μ < 25.0098"]),
    ("Jun25 q4a", "EXP COS 6 MUL DIV DOT DIV COS 7 SQUARE EXE 0 DOT 4 EXE DOWN 5 EXE 5 EXE DOWN DOWN DOWN DOWN EXE",
     ["0.6^4×0.4", "P(X=5) = 0.05184", "= 0.6^5 = 0.07776"]),
    ("Jun25 q4d", "XTT DIV DIV SQUARE 7 4 DIV MUL EXE 0 DOT 4 EXE 5 EXE 2 0 EXE DOWN DOWN DOWN DOWN DOWN EXE",
     ["0.046654×0.4", "P(X=20) = 0.018662"]),
    ("Jun25 q5", "SQRT 9 8 DIV COS 8 1 9 1 MUL DOT 1 8 COS EXP 9 6 7 EXE EXE 1 MINUS 4 EXE 2 EXE DOWN DOWN 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["E(X)=-1", "Var(X)=3", "= 0.44444"]),
    ("Jun25 q6c", "SQUARE PLUS DIV 6 XTT 4 9 RPAR XTT DIV COS 9 8 DOWN DOWN EXE ALPHA MINUS SHIFT LPAR 0 DOT 0 2 4 2 XTT PLUS 1 0 0 DOT 0 4 8 6 EXE DOWN DOWN 5 0 COMMA 2 0 0 EXE 0 EXE 1 0 0 EXE EXE",
     ["y = 101.259", "y = 104.889", "it is outside the data (0 to 100)"]),
    ("Jun25 q6e", "6 SQUARE MUL COS POW 1 XTT RPAR EXE DOWN DOWN DOWN DOWN DOWN DOWN 0 COMMA 2 0 COMMA 4 0 COMMA 6 0 COMMA 8 0 COMMA 1 0 0 EXE 1 0 0 DOT 0 3 COMMA 1 0 0 DOT 4 9 COMMA 1 0 1 DOT 1 5 COMMA 1 0 1 DOT 4 1 COMMA 1 0 2 DOT 0 4 COMMA 1 0 2 DOT 4 4 EXE DOWN DOWN 6 0 COMMA 1 0 1 DOT 4 1 EXE DOWN DOWN EXE",
     ["y=0.024229x+100.05", "Residual = observed-predicted", "-0.092286"]),
    ("Jun25 q7", "4 6 9 POW 1 SQRT DIV DOT 7 9 7 SQUARE 8 DIV DOWN EXE 3 0 EXE 2 DOT 2 1 9 EXE 3 5 7 DOT 7 EXE 0 DOT 2 3 6 8 EXE 4 6 4 8 EXE 2 5 DOT 0 1 EXE DOWN DOWN DOWN DOWN DOWN EXE 3 5 EXE EXE",
     ["-0.2744", "|-0.2744| < 0.361", "Not significant: do not reject H0"]),
    ("Jun25 q7c", "SQUARE PLUS 4 RPAR XTT COS 8 DOWN EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE EXE",
     ["about 0.1 small, 0.3 medium, 0.5 large"]),
    ("Jun25 q9", "COMMA 9 9 POW 8 SQUARE MUL MUL DOT 9 EXP DOT EXP COS DIV EXE 2 3 COMMA 4 2 COMMA 4 6 COMMA 4 5 COMMA 2 0 COMMA 1 5 COMMA 7 COMMA 2 COMMA 0 EXE EXE 5 DOWN DOWN DOWN DOWN EXE 1 5 EXE EXE",
     ["Mean = Σxf÷Σf = 480÷200 = 2.4", "P(X=2)=0.2613, expected 52.254", "Observed: 23, 42, 46, 45, 20, 15, 9", "= 4.5931", "7 classes-1-1", "4.593<11.07"]),
    ("Jun25 q12", "POW COS MUL SQRT 6 SQUARE DIV SQUARE DOT 6 XTT 8 POW 9 7 DOWN DOWN EXE 1 COMMA 0 EXE ALPHA 4 COMMA 1 MINUS ALPHA 4 EXE DOWN DOWN 6 4 EXE 0 DOT 1 EXE NEXTTAB",
     ["SD of Y = √(Var(Y)) = 2.4"]),
    ("Jun25 q2b", "8 9 6 7 XTT RPAR RPAR MINUS DOT POW COS MUL DIV 6 COS FRAC 1 DIV SQUARE POW DOWN DOWN EXE EXE 1 EXE 1 2 0 COMMA DOT 8 EXE 5 EXE 3 0 COMMA DOT 9 EXE 5 EXE 5 0 COMMA 1 DOT 2 EXE 5 EXE DOWN DOWN EXE 1 4 9 5 EXE DOWN DOWN DOWN DOWN EXE",
     ["W~N(500, 14.45)", "P(W>495) = 0.9058"]),
    ("Jun25 q2c", "8 9 6 7 XTT RPAR RPAR MINUS DOT POW COS MUL DIV 6 COS FRAC 1 DIV SQUARE POW DOWN DOWN EXE EXE 1 EXE 2 2 0 COMMA DOT 8 EXE 3 EXE 3 0 COMMA DOT 9 EXE 2 EXE DOWN DOWN DOWN DOWN EXE 1 1 EXE DOWN DOWN DOWN DOWN EXE",
     ["D~N(0, 3.54)", "P(D>1) = 0.2975"]),
    ("Jun25 q8", "POW COS EXP EXP SQUARE 6 SQUARE 8 SQRT SQUARE MUL DOWN DOWN DOWN DOWN EXE DOWN DOWN 4 0 EXE DOWN DOWN 7 2 DOT 2 EXE 1 5 1 0 EXE 0 EXE EXE 2 5 EXE DOWN DOWN DOWN EXE",
     ["H1: μ>0", "= 1.919", "1.919 > 1.685", "Reject H0"]),
    ("Jun25 q11", "SQRT 1 7 1 RPAR XTT DIV COS 2 SQUARE DOT POW COS MUL DIV 6 COS FRAC 1 DIV COS 9 8 DOT EXP 1 8 SQRT DIV COS 9 8 EXE EXE 2 FRAC ALPHA XTT XTT PLUS ALPHA FRAC DOWN 9 XTT PLUS 1 5 RIGHT MINUS FRAC 4 DOWN 3 RIGHT EXE 0 EXE 5 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN 1 COMMA 2 DOT 5 EXE DOT 5 COMMA DOT 8 EXE NEXTTAB",
     ["a = 24", "b = 20", "f(x)=(20)÷(9x²+30x+25)", "m = 1", "so F(x) is non-decreasing"]),
    ("Jun25 q1", "POW COS SQRT SQUARE DOWN DOWN EXE EXE 2 1 EXE 8 EXE DOWN DOWN 4 EXE DOWN DOWN DOWN DOWN DOWN 4 EXE 3 EXE 1 EXE DOWN EXE",
     ["(21)÷(4)", "1 of the 3 below, in any order: 3 ways", "= 0.28125"]),
    ("Jun25 q8a", "SQUARE PLUS 4 RPAR XTT COS 8 DOWN EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE EXE",
     ["the differences take away what changes from one ___ to another"]),
    ("Jun25 q6a", "SQUARE PLUS 4 RPAR XTT COS 8 DOWN EXE EXE 8 EXE",
     ["independent (control) variable"]),
    ("Jun25 q10a", "SQRT SQUARE 8 DIV 6 XTT RPAR DOT RPAR COS 7 COS DIV EXE EXE 1 EXE 2 ALPHA FRAC LPAR 6 COMMA DOT 4 RPAR EXE DOWN ALPHA FRAC LPAR 3 COMMA DOT 4 RPAR EXE 2 EXE DOWN DOWN DOWN DOWN EXE 1 0 DOT 2 5 EXE DOWN DOWN 1 0 0 EXE 5 EXE EXE",
     ["D~N(0, 0.0288)", "use 0.255: 0.06647", "A total 5, the others 0: 0.036864×0.046656 = 0.0017199", "= 0.0024843"]),
    ("Minor Jun24 q1", "COMMA SQUARE 9 7 SQUARE DIV 6 COS SQRT DOT POW COS MUL DIV 6 COS FRAC 1 DIV COS 9 8 EXE 0 DOT 1 5 EXE DOWN 3 EXE DOWN DOWN 5 EXE DOWN DOWN EXE",
     ["E(X) = 1÷p = 6.6667", "P(X=3) = 0.10838", "= 0.85^4 = 0.52201", "the probability of success is the same each time"]),
    ("Minor Jun24 q3c", "SQUARE PLUS 4 RPAR XTT COS 8 DOWN EXE EXE 6 EXE",
     ["Both variables are random."]),
    ("Minor Jun24 q3d", "4 6 9 POW 1 SQRT DIV DOT 7 9 7 SQUARE 8 DIV DOWN EXE 4 4 EXE 7 5 1 1 2 0 EXE 2 3 9 7 DOT 1 EXE 1 4 3 6 3 8 4 9 2 0 0 EXE 1 3 3 0 1 4 DOT 6 3 EXE 4 2 4 6 5 9 6 2 EXE DOWN DOWN DOWN DOWN DOWN EXE 2 1 EXE EXE",
     ["= 0.7998", "H1: ρ>0", "0.7998 > 0.3496", "sufficient evidence at the 1% level to suggest that there is positive correlation"]),
    ("Minor Jun24 q4a", "SQUARE PLUS 4 RPAR XTT COS 8 DOWN EXE EXE 4 EXE",
     ["It avoids bias"]),
    ("Minor Jun24 q4", "XTT MUL MUL 9 SQRT COS XTT DIV COS 9 8 EXE 4 7 COMMA 1 5 3 COMMA 1 9 6 COMMA 3 6 EXE 6 1 COMMA 7 8 COMMA 1 1 5 COMMA 2 6 EXE 1 9 COMMA 2 2 COMMA 3 1 COMMA 1 6 EXE DOWN DOWN DOWN 1 0 EXE EXE",
     ["Row 2: 44.45, 88.55, 119.7, 27.3", "Row 3: 1.8111", "(3-1)×(4-1) = 6", "critical value 10.64", "Observed 47 is fewer than expected 68.58"]),
    ("Minor Jun24 q5a", "SQUARE PLUS 4 RPAR XTT COS 8 DOWN EXE EXE 2 EXE",
     ["They happen one at a time (singly).", "The average rate is constant (uniform)."]),
    ("Minor Jun24 q5b3", "4 9 COS MUL MUL 9 8 EXE 5 EXE DOWN DOWN DOWN 2 EXE DOWN DOWN DOWN 6 EXE DOWN DOWN DOWN DOWN EXE",
     ["5×2 = 10", "P(X<6) = P(X≤5) = 0.067086"]),
    ("Minor Jun24 q2", "MUL 4 COS 8 8 SQUARE 6 DOWN EXE EXE 2 1 EXE 1 2 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN 1 DIV 2 EXE EXE",
     ["12 values, each", "(143)÷(12)", "= 4.774 and 8.226", "X<4.774: 4 values; X>8.226: 4 values", "(2)÷(3)"]),
    ("Minor Jun24 q3b", "SQUARE PLUS 4 RPAR XTT COS 8 DOWN EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE EXE",
     ["its ___ is lower (higher) than expected for its ___"]),
    ("Minor Jun24 q4f", "SQUARE PLUS 4 RPAR XTT COS 8 DOWN EXE EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE EXE",
     ["Significant at a lower level (1%, not 10%) is the stronger evidence"]),
    ("Minor Jun24 q5b", "4 9 COS MUL MUL 9 8 EXE 5 EXE DOWN DOWN DOWN DOWN DOWN 3 EXE DOWN 3 EXE DOWN DOWN DOWN DOWN EXE",
     ["P(X=3) = 0.14037", "P(X<3) = P(X≤2) = 0.12465"]),
    ("Minor Jun24 q5c", "RPAR COS 8 SQUARE XTT 6 DOT SQRT 9 7 FRAC COS 8 XTT DIV COS 9 8 EXE DOWN DOWN ALPHA 4 LPAR 5 RPAR EXE 2 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE 2 DOWN DOWN DOWN DOWN DOWN EXE",
     ["Var(W) = 2²×5 = 20"]),
    ("Minor Jun24 q5c2", "RPAR COS 8 SQUARE XTT 6 DOT SQRT 9 7 FRAC COS 8 XTT DIV COS 9 8 EXE DOWN DOWN ALPHA 4 LPAR 5 RPAR EXE DOWN ALPHA 4 LPAR 5 RPAR EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE",
     ["Var(W) = 5+5 = 10", "W~Po(10)"]),
    ("Minor Jun24 q6a", "POW COS MUL SQRT 6 SQUARE DIV SQUARE DOT 6 XTT 8 POW 9 7 DOWN DOWN EXE 0 COMMA 1 COMMA 2 EXE 1 MINUS ALPHA XTT MINUS ALPHA FRAC COMMA ALPHA XTT COMMA ALPHA FRAC EXE NEXTTAB",
     ["E(X) = a+2b", "Least Var(X)=0", "a=0, b=0", "a=1, b=0", "a=0, b=1"]),
    ("Minor Jun24 q6b", "POW COS MUL SQRT 6 SQUARE DIV SQUARE DOT 6 XTT 8 POW 9 7 DOWN DOWN EXE 0 COMMA 1 COMMA 2 EXE 1 MINUS ALPHA XTT MINUS ALPHA FRAC COMMA ALPHA XTT COMMA ALPHA FRAC EXE ALPHA XTT PLUS 0 DOT 4 EXE NEXTTAB",
     ["b=(1)÷(5)", "Greatest Var=(13)÷(20)", "at a=(1)÷(10)", "= 0.65"]),
]
# 2. a question's words, and a row they must find among the first six
WORDS = [
    ("geometric distribution", "Further: First or rth"),
    ("first success", "Further: First or rth"),
    ("poisson", "Further: Poisson"),
    ("constant average rate", "Further: Poisson"),
    ("association", "Further: Association"),
    ("contributions", "Further: Association"),
    ("goodness of fit", "Further: Goodness"),
    ("wilcoxon", "Further: t Test"),
    ("paired", "Further: t Test"),
    ("confidence interval", "Further: Confidence"),
    ("spearman", "Further: Spearman"),
    ("regression line", "Further: r and Reg"),
    ("residual", "Further: r and Reg"),
    ("summary statistics", "Further: "),
    ("density function", "Further: pdf"),
    ("cumulative distribution function", "Further: pdf"),
    ("uniform distribution", "Further: Uniform"),
    ("spinner", "Further: Uniform"),
    ("discrete random", "Further: Discrete X"),
    ("linear combination", "Further: Total of"),
    ("simulation", "Further: "),
    ("bias", "Further: Explain"),
    ("outlier", "Further: Explain"),
    ("evidence", "Further: Explain"),
    ("effect size", "Further: Explain"),
]
ALEVEL = ["binomial distribution", "normal distribution", "hypothesis test", "critical region", "correlation", "probability", "mean", "standard deviation", "variance", "sample", "median", "test", "independent", "significance level", "histogram"]
rows = lambda d: [t for x, y, t in sorted(d, key=lambda r: r[1]) if x in SL.XS and y >= SL.Y0]
jobs = {}
for n, k, w in Q: jobs[n] = ('HOME CATALOG ' + k + ' DOWN' * 110, False)
for q in [q for q, r in WORDS] + ALEVEL:
    jobs['HOME ' + q] = ('SHIFT CATALOG ' + WORD(q), False)
    jobs['Question ' + q] = ('0 ' + WORD(q), False)
# 3. typed wrong: said so
BAD = [
    ("P not 1", "HOME CATALOG POW COS MUL SQRT 6 SQUARE DIV SQUARE DOT 6 XTT 8 POW 9 7 DOWN DOWN EXE 1 COMMA 2 EXE DOT 5 COMMA DOT 6 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE", "add"),
    ("a above b", "HOME CATALOG 1 8 COS EXP 9 6 7 DOT POW COS MUL DIV 6 COS FRAC 1 DIV COS 9 8 EXE EXE 1 8 EXE 2 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE", "a below b"),
    ("pdf not 1", "HOME CATALOG POW SQUARE 8 MUL COS DIV MINUS DOT EXP 1 8 SQRT DIV COS 9 8 EXE EXE 1 ALPHA PLUS EXE 0 EXE 1 EXE NEXTTAB", "not 1"),
    ("pairs of different lengths", "HOME CATALOG SQRT 9 8 EXP COS POW SQUARE 8 SQRT SQUARE DOT COS 8 DIV SQUARE 6 2 XTT RPAR EXE 1 COMMA 2 COMMA 3 EXE 1 COMMA 2 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE", "As many values"),
]
for n, k, want in BAD: jobs[n] = (k, False)
OFF = ['WILCOXON', 'SPEARMAN', 'POISSON', 'OUTLIER']
for w in OFF: jobs['off ' + w] = ('SHIFT CATALOG ' + WORD(w), True)
with ThreadPoolExecutor(os.cpu_count() or 4) as ex: R = dict(zip(jobs, ex.map(lambda j: run(*j), jobs.values())))
for n, k, want in Q:
    rc, segs = R[n]
    seen = flat(' '.join(t for s in segs[len(k.split()) + 1:] for x, y, t in s))
    miss = [w for w in want if flat(w) not in Said(seen)]
    check(n, rc == 0 and not miss, 'not shown: %r' % miss)
for q, r in WORDS:
    for at in ('HOME ', 'Question '):
        got = [full(t) for t in rows(R[at + q][1][-1])]
        check(at + 'search: ' + q, any(g.startswith(r) for g in got[:6]), got[:6])
for q in ALEVEL:                            # (Further rows come after the A-level ones)
    for at in ('HOME ', 'Question '):
        got = [full(t) for t in rows(R[at + q][1][-1])]
        check(at + 'search, A-level first: ' + q, got and not got[0].startswith('Further'), got[:3])
for n, k, want in BAD: check(n, R[n][0] == 0 and any(want in t for x, y, t in R[n][1][-1]), [t for x, y, t in R[n][1][-1]][-4:])
check('+ off: none of it', not any('Further' in t for w in OFF for s in R['off ' + w][1] for x, y, t in s))
print('passed %d of %d' % (passed, total))
