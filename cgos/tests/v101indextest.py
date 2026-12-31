#!/usr/bin/env python3
"""V101INDEX: Answer Form Index (Sayer 18 Dec 16:35: "a new type of answer form, index form, where it tries to avoid
fractions as much as possible, like I don't want to see huge fraction towers in my answer").
System > CG100+ > Answer Form: Standard (today, the default) / Index. With Index a symbolic answer's letters under a
fraction bar are written with negative and fractional indices (1/x^2 is x^-2, 3/(2x^3) is (3/2)x^-3, 1/sqrt(x) is
x^(-1/2), (x+1)/(x-1)^2 is (x+1)(x-1)^-2), wherever that is not taller than the fraction. Numbers alone, and a bottom
with no letter (ln 2, e^3, 4), stay as Standard shows them.
    tests/v101indextest.py [-v] [--update]       (--update: record the frames and the text)
1. the setting: from HOME, System > CG100+ > Answer Form (Standard, OK, Index), its row fits; Calculate's answer
   follows it; Settings search finds it by "index", "negative", "tower", "fraction"; it is kept in CG100P.CFG; + off
   (SIM_VANILLA) every screen is the plain OS's whatever it says, and the CAS's answers are Standard.
2. 78 A-level answers (derivatives, integrals, partial fractions, simplify, binomial and series, implicit and
   parametric, inverse, giac's) in both forms, as Calculate draws them (sim --index: each answer and Working row,
   its linear text and height; frames from sim --cas), with the proof that Index changed only the look: every row
   Index changed, read back, equals the Standard row read back by the CAS's simplify of the difference (0) and at 8
   random points; SymPy checks the same pairs again; no Index row is taller; no letter is left under a bar except
   in a term Index kept as it was because it would have been taller.
3. Solve a Question parts from v1solvetest (AQA 7357/7356) in Index: the answers and the Working; the same keys in
   Standard still give v1solvetest's strings; SymPy: each Index answer equals the Standard one.
4. Calculate's TOOLS > Show Working in Index, and giac's answers (sim-giac) in Index.
Prints 'passed N of M'."""
import os, re, subprocess, sys, tempfile, shutil
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
import scratch
import searchlist as SL
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
SIMG = '../sim/build/sim-giac'
REF = os.path.join(HERE, 'v101index_ref')
EXPECTED = os.path.join(HERE, 'v101indextest_expected.txt')
VERB = '-v' in sys.argv
UPDATE = '--update' in sys.argv
sys.path.append(os.path.expanduser('~/dev/cg100/venv/lib/python3.12/site-packages'))
try:
    import sympy
    from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor
except ImportError:
    sympy = None
try:
    from PIL import Image
except ImportError:
    Image = None

passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def word(w): return [LET[c] if c != ' ' else 'DOT' for c in w.upper()]
def tok(s):
    """a typed expression as keys (as v1solvetest): frac{a}{b}, sqrt{a}, e^{a}, ^{a}, sin( cos( tan( ln(, pi, digits"""
    out = []; i = 0
    def grp(i):
        d = 1; j = i + 1
        while d:
            d += {'{': 1, '}': -1}.get(s[j], 0); j += 1
        return s[i + 1:j - 1], j
    while i < len(s):
        c = s[i]
        for name, keys in (('frac', None), ('sqrt', ['SQRT']), ('e^', ['EXP'])):
            if s.startswith(name, i):
                if name == 'frac':
                    a, i = grp(i + 4); b, i = grp(i); out += ['FRAC'] + tok(a) + ['DOWN'] + tok(b) + ['RIGHT']
                else:
                    a, i = grp(i + len(name)); out += keys + tok(a) + ['RIGHT']
                break
        else:
            for name, keys in (('ln(', ['SHIFT', 'EXP']), ('sin(', ['SIN']), ('cos(', ['COS']), ('tan(', ['TAN']), ('pi', ['SHIFT', '7'])):
                if s.startswith(name, i): out += keys; i += len(name); break
            else:
                if c == '^': a, i = grp(i + 1); out += ['POW'] + tok(a) + ['RIGHT']; continue
                m = {'+': ['PLUS'], '-': ['MINUS'], '*': ['MUL'], '(': ['LPAR'], ')': ['RPAR'], '=': ['SHIFT', 'LPAR'], '.': ['DOT'],
                     'x': ['XTT'], '²': ['SQUARE'], 'θ': ['SHIFT', '2']}.get(c)
                out += m if m else [c]
                i += 1
    return out
def keys(*parts):
    ks = []
    for p in parts:
        if isinstance(p, list): ks += p
        elif p.startswith('{'): ks += tok(p[1:-1])
        elif p.startswith('W:'): ks += word(p[2:])
        else:
            for t in p.split(): ks += tok(t) if re.fullmatch(r'[0-9.]+', t) else [t]
    return ks

REP = {b'\xe5\xc2': '²', b'\xe5\xc3': '³', b'\xe5\xc4': '⁴', b'\x87': '-', b'\xb9': '÷', b'\xa9': '×', b'\xe6\x47': 'θ', b'\xe6\x4f': 'π',
       b'\x86': '√', b'\x10': '≤', b'\x12': '≥', b'\x11': '≠', b'\x90': 'x', b'\xe5\xca': '⁻¹', b'\xe6\xbb': '∫'}
def decode(b):
    if isinstance(b, bytes): b = b.decode('latin-1')
    b = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), b).encode('latin-1')   # (SIM_TEXTLOG writes \x90)
    out, i = [], 0
    while i < len(b):
        if b[i:i + 2] in REP: out.append(REP[b[i:i + 2]]); i += 2
        elif b[i:i + 1] in REP: out.append(REP[b[i:i + 1]]); i += 1
        else: out.append(chr(b[i])); i += 1
    return ''.join(out)

CLEAN = ('SIM_VANILLA', 'SIM_APP', 'SIM_STORE', 'SIM_RAD', 'SIM_LOWER', 'SIM_INDEX', 'SIM_INDEXROWS', 'SIM_THEME', 'SIM_ADVANCED')
def env(**kw):
    e = dict(os.environ)
    for k in CLEAN: e.pop(k, None)
    e.update({k: str(v) for k, v in kw.items()})
    return e

def run(ks, **kw):
    """keys from HOME (SIM_APP=os): the last screen's text and maths, the Working rows, the frame"""
    e = env(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', **kw)
    p = subprocess.run([SIM] + ks, capture_output=True, timeout=120, env=e)
    log = p.stderr
    last = log[log.rfind(b'KEY '):] if b'KEY ' in log else log
    shown = []
    for l in last.split(b'\n'):
        m = re.match(rb'(TEXT|MATH) (-?\d+) (-?\d+) (.*)$', l)
        if m: shown.append((m.group(1).decode(), int(m.group(2)), int(m.group(3)), decode(m.group(4))))
    work = [decode(l[5:]) for l in log.split(b'\n') if l.startswith(b'WORK ')]
    return {'rc': p.returncode, 'shown': shown, 'texts': [t for k, x, y, t in shown], 'work': work, 'ppm': p.stdout}

def ppm_image(data):
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s', data)
    if not m or not Image: return None
    return Image.frombytes('RGB', (int(m.group(1)), int(m.group(2))), data[m.end():])

frames_seen = []
def frame(name, img):
    """the frame against tests/v101index_ref/<name>.png (--update records it)"""
    path = os.path.join(REF, name + '.png')
    frames_seen.append(name)
    if img is None: return check('frame %s: drawn' % name, False, 'no picture (PIL?)')
    if UPDATE:
        os.makedirs(REF, exist_ok=True)
        img.save(path)
    if not os.path.exists(path): return check('frame %s: recorded' % name, False, path)
    ref = Image.open(path).convert('RGB')
    same = ref.size == img.size and ref.tobytes() == img.tobytes()
    check('frame %s: as recorded' % name, same)

# --- SymPy: Casio's linear text (as drawn) or the CAS's SymPy text, both forms equal ----------------------------
TR = standard_transformations + (implicit_multiplication_application, convert_xor) if sympy else None
SYMS = {n: sympy.Symbol(n) for n in 'x A B C T Y U u'.split()} if sympy else {}
if sympy: SYMS.update(E=sympy.E, pi=sympy.pi, I=sympy.I, oo=sympy.oo, log=sympy.log, sqrt=sympy.sqrt, Abs=sympy.Abs, tan=sympy.tan, sin=sympy.sin, cos=sympy.cos, atan=sympy.atan, sec=sympy.sec, csc=sympy.csc, cot=sympy.cot)
def from_casio(t):
    """a drawn answer as SymPy: (a)÷(b), x², √(..), e^(..), ln(..), sec(..), C"""
    t = t.replace('÷', '/').replace('²', '^2').replace('³', '^3').replace('⁴', '^4').replace('√', 'sqrt').replace('π', 'pi')
    t = re.sub(r'\+C$', '', t)
    t = t.replace('e^', 'E^').replace('ln(', 'log(').replace('tan⁻¹(', 'atan(').replace('cosec(', 'csc(')
    return parse_expr(t, local_dict=SYMS, transformations=TR)
def sym_equal(a, b, casio=False):
    if not sympy: return None
    try:
        A, B = (from_casio(a), from_casio(b)) if casio else (parse_expr(a, local_dict=SYMS), parse_expr(b, local_dict=SYMS))
        if isinstance(A, (list, tuple)):        # a list of solutions: each
            return isinstance(B, (list, tuple)) and len(A) == len(B) and all(sympy.simplify(u - v) == 0 for u, v in zip(A, B))
        return sympy.simplify(A - B) == 0
    except Exception as ex:
        return False

# --- 2. the answers ---------------------------------------------------------------------------------------------
ANSWERS = [
 # differentiation (product, quotient, chain rules; AQA 7357/1 Jun19 Q13's e^(3x-5)/x^2)
 'diff(1/x^(2))', 'diff(3/(2x^(3)))', 'diff(1/sqrt(x))', 'diff(x^(2)/(x+1))', 'diff((x+1)/(x-1))', 'diff(e^(x)/(1+e^(x)))',
 'diff(ln(x)/x)', 'diff(x/sqrt(x^(2)+1))', 'diff(sqrt(1+x^(2)))', 'diff(ln(2x+1))', 'diff(1/(1+e^(-x)))', 'diff(tan(x)/x)',
 'diff(e^(3x-5)/x^(2))', 'diff(2x/(x^(2)+4))', 'diff((2x-1)^(-3))', 'diff(x^(3)-4/x)', 'diff(1/(3x+2)^(2))',
 'diff(sin(x)/(1+cos(x)))', 'diff(x*ln(x))', 'diff(ln(x^(2)+1))', 'diff(5/x+2sqrt(x))', 'diff((x^(2)+3)/(x-1)^(2))',
 'diff(1/(x*ln(x)))', 'diff(x/(1-x)^(2))', 'diff(sqrt(x)/(x+1))', 'diff(1/(x^(2)+1)^(3))', 'diff(1/x,x,2)',
 # integration (standard results, substitution, parts, partial fractions)
 'integrate(1/x^(3))', 'integrate(1/sqrt(x))', 'integrate(x/(x^(2)+1))', 'integrate(1/(2x+1)^(2))', 'integrate((x+1)/x^(3))',
 'integrate(e^(-2x))', 'integrate(x*e^(-x))', 'integrate(1/(x(x+1)))', 'integrate(3/x^(4)+2x)', 'integrate(1/(1+x)^(3))',
 'integrate(x/(1+x^(2))^(2))', 'integrate(4/(2x-1)^(3))', 'integrate(x^(-1/2)+x^(-3/2))', 'integrate(1/x^(2)-1/x^(3))',
 'integrate(x^(2)*e^(-x))', 'integrate(1/(x^(2)-1))', 'integrate(1/(x(x+1)^(2)))', 'integrate(1/(4x^(2)))',
 # partial fractions (7357/1 Nov20 Q9b, 7357/2 Jun24 Q9c, ...)
 'partfrac((3x+1)/((x-1)(x+2)))', 'partfrac((2x^(2)+x)/((x+1)(x+2)^(2)))', 'partfrac(12x/((1+3x)(2-3x)))',
 'partfrac(5/((x-2)(x+3)))', 'partfrac((x^(2)+1)/(x(x-1)^(2)))', 'partfrac((4x-1)/(x^(2)-1))', 'partfrac((5x+3)/((2x-3)(x+2)^(2)))',
 # algebraic fractions, the towers
 'simplify(1/(1+1/x))', 'simplify((x+1/x)/(x-1/x))', 'simplify(1/x+1/x^(2))', 'simplify((x^(2)-1)/(x^(2)+2x+1))',
 'simplify(e^(x)/(e^(2x)+e^(x)))', 'simplify(1/(x+1)-1/(x+2))', 'simplify((1/x)/(1+1/(1+1/x)))', 'together(1/x+2/(x+1))',
 'together(1/(x-1)^(2)+3/(x-1))', 'simplify(x^(-2)+x^(-1))', 'expand((x+1/x)^(3))', 'expand((1+2/x)^(2))',
 # binomial and series (7357/2 Jun24 Q9a)
 'series(1/(1+3x),x,3)', 'series(1/(2-3x),x,3)', 'series(1/sqrt(1-4x),x,3)', 'binomial((1+x/2)^(-2))',
 # implicit, parametric, inverse, stationary points, differential equations, solving with letters
 'implicit(x^(2)+Y^(2)=25)', 'implicit(xY=4)', 'paramdiff(T^(2)+T,2T)', 'statpts(x+1/x)', 'statpts(e^(x)/x)',
 'statpts(x/(x^(2)+1))', 'inverse((x+1)/(x-2))', 'inverse(1/(x-3))', 'dsolve(Y/x)', 'solve(A/x+B=0,x)',
 'binomial((2+x)^(-2))',            # (last: the pictures are numbered)
]
GIAC = ['integrate(x/(A*x+B),x)', 'simplify(sin(x)/(1+cos(x))+(1+cos(x))/sin(x))']

# rows of more than one formula: the parts between the words, each checked by SymPy ('Separate' CRITCALCFIX, the others V210WORK)
PARTED = [re.compile(p) for p in (r'Separate: ∫ (.*) dy = ∫ (.*) dx$', r'y = (.*), dy/du = (.*)$', r'd/dx of (.*) = (.*)$',
                                  r'uv - ∫v\(du/dx\)dx=(.*)-∫(.*)dx$', r'∫(.*) dx = (.*)$')]
def parted(r2):
    """such a row's (Standard, Index) parts, or None"""
    for p in PARTED:
        m = [p.match(r2.get(k) or '') for k in ('std', 'idx')]
        if all(m): return list(zip(m[0].groups(), m[1].groups()))
    # V210WORKING: u, v and their derivatives are a table, d/dx is a fraction: what stands between = , ∫ and the table's lines, with the same signs between in both
    a, b = pieces(r2.get('std') or ''), pieces(r2.get('idx') or '')
    if a and a[1] == b[1] and len(a[0]) == len(b[0]) and len(a[0]) > 1: return [(x, y) for x, y in zip(a[0], b[0]) if x != y]
    return None
def pieces(t):
    out, seps, cur, deep = [], [], '', 0
    for c in t:
        if c == '(': deep += 1
        if c == ')': deep -= 1
        if not deep and c in '[],=∫|': seps.append(c); out.append(cur); cur = ''
        else: cur += c
    out.append(cur)
    return [re.sub(r'^\(d\)÷\(dx\)|\s*d[xyu]$|[+-]$', '', x.strip()) for x in out], seps
def row_equal(r2):
    """a changed row: read back by the simulator, or its parts by SymPy"""
    if r2.get('chk', '').startswith('equal'): return True
    ps = parted(r2)
    return bool(ps and (not sympy or all(sym_equal(a, b, True) for a, b in ps)))

def index_run(sim, cmds):
    p = subprocess.run([sim, '--index'] + cmds, capture_output=True, timeout=600, env=env(SIM_APP='calc', SIM_INDEXROWS='1'))
    res, cur, row = {}, None, None
    for l in p.stderr.split(b'\n'):
        if l.startswith(b'CMD '): cur = res[l[4:].decode('latin-1')] = []
        elif l.startswith(b'ERR '): res[l[4:].split(b' ')[0].decode('latin-1')] = None
        elif cur is not None and re.match(rb'(ANS|ROW) (STD|IDX) h=', l):
            m = re.match(rb'(ANS|ROW) (STD|IDX) h=(\d+) (.*)$', l)
            if m.group(2) == b'STD': row = {'std': decode(m.group(4)), 'sh': int(m.group(3)), 'sym': []}; cur.append(row)
            else: row.update(idx=decode(m.group(4)), ih=int(m.group(3)))
        elif cur is not None and l.startswith(b'CHK '): row['chk'] = l[4:].decode('latin-1')
        elif cur is not None and l.startswith(b'SYM '): row['sym'].append(l[4:].decode('latin-1'))
    return res

LETTER = re.compile(r'[xA-Z]|ln\(x|e\^\(')
def bars(t):
    """the bottoms of t's fractions: (a)÷(b) -> b"""
    out, i = [], 0
    while True:
        j = t.find('÷(', i)
        if j < 0: return out
        d, k = 1, j + 2
        while k < len(t) and d:
            d += {'(': 1, ')': -1}.get(t[k], 0); k += 1
        out.append(t[j + 2:k - 1]); i = k

def cas_frame(sim, cmd, index):
    p = subprocess.run([sim, '--cas', cmd], capture_output=True, timeout=120, env=env(SIM_APP='calc', **({'SIM_INDEX': '1'} if index else {})))
    return ppm_image(p.stdout), decode(p.stderr.split(b'\n')[0])

def both_frames(sim, cmd):
    (a, ta), (b, tb) = cas_frame(sim, cmd, False), cas_frame(sim, cmd, True)
    if a is None or b is None: return None, ta, tb
    # the top of each (the answer is drawn from y 30): Standard above, Index below
    h = 120
    im = Image.new('RGB', (a.size[0], 2 * h))
    im.paste(a.crop((0, 0, a.size[0], h)), (0, 0))
    im.paste(b.crop((0, 0, b.size[0], h)), (0, h))
    return im, ta, tb

# --- run everything ---------------------------------------------------------------------------------------------
HOMESYS = ['TAN', 'UP', 'OK']                     # HOME > System > CG100+ (as v1imptest)
CALC = ['HOME', '1']
ROW = CALC + ['SETTINGS'] + ['UP'] * 6            # V110FIXES: Calculate's Settings: the first row after Casio's nine (UP wraps)
CHOSEN = ROW + ['OK', 'DOWN', 'OK']
PICK_INDEX = CHOSEN + ['BACK']
def calc_cmd(name, *typed): return CALC + ['SHIFT', 'CATALOG'] + word(name) + ['EXE'] + keys(*typed) + ['EXE']
DIFF_X2 = calc_cmd('diff', '{frac{1}{x²}}')
HOME_Q = ['HOME', 'CATALOG'] + word('question')
def solveq(type_words, *givens): return HOME_Q + ['EXE'] + word(type_words) + ['EXE'] + keys(*givens)
SQ = {   # v1solvetest's keys, and what the Index answer and Working show
 'pfrac 7357/1 Nov20 Q9b': (solveq('partial', '{frac{2x²+x}{(x+1)(x+2)²}}', 'EXE EXE EXE EXE EXE EXE EXE EXE'),
    ['(1)÷(x+1)+(1)÷(x+2)-(6)÷((x+2)²)'], ['(x+1)^(-1)+(x+2)^(-1)-6(x+2)^(-2)'], []),
 'pfrac then binomial 7357/2 Jun24 Q9c': (solveq('partial', '{frac{12x}{(1+3x)(2-3x)}}', 'EXE EXE DOWN DOWN EXE EXE EXE EXE EXE'),
    ['(b) 6x-9x²', 'Valid for'], ['(8)÷(3)(2-3x)^(-1)-(4)÷(3)(3x+1)^(-1)', '(b) 6x-9x²', 'Valid for'], []),
 'stat 7357/1 Jun19 Q13': (solveq('stationary', '{frac{e^{3x-5}}{x²}}', 'EXE NEXTTAB'),
    ['(b) min'], ['(a) dy/dx=e^(3x-5)(3x-2)x^(-3)', '(b) min', '((2)÷(3), (9)÷(4e³))'],
    ['dy/dx=e^(3x-5)(3x-2)x^(-3)', 'd²y/dx² = e^(3x-5)((9x²-12x+6)x^(-4))', 'dy/dx = 0: x = (2)÷(3)', 'Quotient rule', 'u=e^(3x-5)', '(v(du)÷(dx)-u(dv)÷(dx))÷(v²)']),
 'normal 7356/1 Jun19 Q9b': (solveq('tangent', '{frac{-12}{x²}+3}', 'EXE 2 EXE NEXTTAB'),
    ['y=3x-6'], ['24x^(-3)', 'y=3x-6', 'y=-(x)÷(3)+(2)÷(3)'], ['dy/dx=24x^(-3)', 'When x = 2: dy/dx = (24)÷(8) = 3', 'x+3y=2']),
 'subst 7357/3 Jun23 Q8': (solveq('substitution', '{frac{x^{9}}{(x^{5}+2)^{3}}}', 'EXE', '{x^{5}+2}', 'EXE 0 EXE 1 EXE EXE'),
    ['(1)÷(180)'], ['(1)÷(180)'], ['Integral in U, of: ((u)÷(5)-(2)÷(5))u^(-3)', 'Integrate: -(1)÷(5)u^(-1)+(1)÷(5)u^(-2)', 'Upper - lower: (1)÷(180)']),
 'binomial 7357/2 Jun24 Q9aii': (solveq('expansion', '{frac{1}{2-3x}}', 'EXE 3 EXE DOWN DOWN DOWN EXE'),
    ['(1)÷(2)+(3x)÷(4)+(9x²)÷(8)'], ['(1)÷(2)+(3x)÷(4)+(9x²)÷(8)'], []),
}
# the Standard Working of each (v1solvetest's own expectations, unchanged)
SQ_STD_WORK = {'stat 7357/1 Jun19 Q13': ['Quotient rule', 'dy/dx = 0: x = (2)÷(3)', 'Rejected (undefined): x=0', 'minimum', 'dy/dx=(e^(3x-5)(3x-2))÷(x³)'],
               'normal 7356/1 Jun19 Q9b': ['dy/dx = (24)÷(8) = 3', 'y=-(x)÷(3)+(2)÷(3)', 'x+3y=2'],
               'subst 7357/3 Jun23 Q8': ['Lower limit: U=2', 'Upper limit: U=3', 'Upper - lower: (1)÷(180)']}

store = tempfile.mkdtemp(prefix='v101index-')
jobs = {
    'row': (ROW, {}), 'popup': (ROW + ['OK'], {}), 'chosen': (CHOSEN, {}),
    'route index': (PICK_INDEX + DIFF_X2, {}), 'route standard': (DIFF_X2, {}),
    'route back to standard': (CHOSEN + ['OK', '1', 'BACK'] + DIFF_X2, {}),       # (the list's 1: Standard)
    'search index': (CALC + ['SHIFT', 'CATALOG'] + word('index'), {}),
    'search negative': (CALC + ['SHIFT', 'CATALOG'] + word('negative'), {}),
    'search tower': (CALC + ['SHIFT', 'CATALOG'] + word('tower'), {}),
    'search fraction': (CALC + ['SHIFT', 'CATALOG'] + word('fraction'), {}),
    'search open': (CALC + ['SHIFT', 'CATALOG'] + word('index') + ['EXE'], {}),
    'store set': (PICK_INDEX, {'SIM_STORE': store}),
    'working index': (PICK_INDEX + calc_cmd('integrate', '{xe^{-x}}') + ['TOOLS', 'EXE'], {}),
    'working standard': (calc_cmd('integrate', '{xe^{-x}}') + ['TOOLS', 'EXE'], {}),
    'tower index': (calc_cmd('diff', '{frac{1}{1+e^{-x}}}'), {'SIM_INDEX': 1}),
    'tower standard': (calc_cmd('diff', '{frac{1}{1+e^{-x}}}'), {}),
    'sqrt index': (calc_cmd('diff', '{frac{x}{sqrt{x²+1}}}'), {'SIM_INDEX': 1}),
    'sqrt standard': (calc_cmd('diff', '{frac{x}{sqrt{x²+1}}}'), {}),
}
# + off: Casio's screens the same whatever Answer Form says (and no CG100+ page to set it on)
VAN = {'home': ['HOME'], 'calc exact': CALC + tok('frac{1}{2sqrt{3}}') + ['EXE'], 'calc fraction': CALC + tok('frac{3}{4}+frac{1}{6}') + ['EXE'],
       'system': HOMESYS, 'settings': CALC + ['SETTINGS'], 'settings fraction': CALC + ['SETTINGS', 'DOWN', 'DOWN', 'DOWN']}
for n, ks in VAN.items():
    jobs['van ' + n] = (ks, {'SIM_VANILLA': 1})
    jobs['van index ' + n] = (ks, {'SIM_VANILLA': 1, 'SIM_INDEX': 1})
for n, (ks, _, _, _) in SQ.items():
    jobs['sq ' + n] = (ks, {}); jobs['sq index ' + n] = (ks, {'SIM_INDEX': 1})
    jobs['sq work ' + n] = (ks + ['TOOLS', 'EXE'], {}); jobs['sq index work ' + n] = (ks + ['TOOLS', 'EXE'], {'SIM_INDEX': 1})

with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
    fut = {n: ex.submit(run, ks, **kw) for n, (ks, kw) in jobs.items()}
    fidx = ex.submit(index_run, SIM, ANSWERS)
    fgiac = ex.submit(index_run, SIMG, GIAC) if os.path.exists(SIMG) else None
    fframes = {c: ex.submit(both_frames, SIM, c) for c in ANSWERS}
    fgate = ex.submit(lambda: [subprocess.run([SIM, '--cas', 'diff(1/x^(2))'], capture_output=True, env=env(SIM_APP='calc', **kw)).stderr.split(b'\n')[0]
                               for kw in ({}, {'SIM_INDEX': 1}, {'SIM_INDEX': 1, 'SIM_VANILLA': 1})])
    res = {n: f.result() for n, f in fut.items()}
    # persistence: a new start with the same storage (CG100P.CFG) keeps Index
    res['store again'] = run(DIFF_X2, SIM_STORE=store)
    IDX, GIACR, FRAMES, GATE = fidx.result(), fgiac.result() if fgiac else None, {c: f.result() for c, f in fframes.items()}, fgate.result()
shutil.rmtree(store, ignore_errors=True)

# --- 1. the setting ---------------------------------------------------------------------------------------------
def at(r, text):
    return [(x, y) for k, x, y, t in r['shown'] if t == text]
r = res['row']
lab, val = at(r, 'Answer Form'), [(x, y, t) for k, x, y, t in r['shown'] if k == 'TEXT' and t == 'Standard']
check('setting: Calculate\'s Settings: "Answer Form" is lit, the first of CG100+\'s rows after Casio\'s', lab and 'FORMAT Key' not in r['texts'][r['texts'].index('Answer Form'):] and
      r['texts'][r['texts'].index('Answer Form') + 2:][:1] == ['Unlimited Integers'], r['texts'])
check('setting: its value is Standard (the default)', bool(val), r['texts'])
check('setting: "Answer Form" ends clear of its value', lab and val and lab[0][0] + 11 * 11 + 4 <= val[0][0], (lab, val))
frame('setting-row', ppm_image(r['ppm']))
r = res['popup']
check('setting: OK lists Standard, Index (Casio\'s list popup)', all(t in r['texts'] for t in ('Settings', 'Answer Form', 'Standard', 'Index')), r['texts'])
frame('setting-popup', ppm_image(r['ppm']))
r = res['chosen']
check('setting: DOWN OK: the row says Index', at(r, 'Answer Form') and 'Index' in r['texts'] and 'Standard' not in r['texts'], r['texts'])
frame('setting-index', ppm_image(r['ppm']))
maths = lambda r: [t for k, x, y, t in r['shown'] if k == 'MATH' and t.strip()]
check('route: Index chosen, then HOME > Calculate: diff(1/x²) = -2x^(-3)', '-2x^(-3)' in maths(res['route index']), maths(res['route index']))
check('route: Standard (the default): diff(1/x²) = -(2)÷(x³), as before', '-(2)÷(x³)' in maths(res['route standard']), maths(res['route standard']))
check('route: Standard chosen again: -(2)÷(x³) again', '-(2)÷(x³)' in maths(res['route back to standard']), maths(res['route back to standard']))
frame('route-index', ppm_image(res['route index']['ppm']))
frame('route-standard', ppm_image(res['route standard']['ppm']))
rows = lambda r: [t for k, x, y, t in r['shown'] if k == 'TEXT' and x == SL.X and y >= SL.Y0]
for w in ('index', 'negative', 'tower', 'fraction'):
    rr = rows(res['search ' + w])
    check('search: %s lists "Answer Form  Calculate Settings"' % w.upper(), 'Answer Form  Calculate Settings' in rr, rr)
check('search: INDEX lists it first', rows(res['search index'])[:1] == ['Answer Form  Calculate Settings'], rows(res['search index']))
check('search: FRACTION keeps Fraction Result above it', 'Fraction Result  Calculate Settings' in rows(res['search fraction']) and
      rows(res['search fraction']).index('Fraction Result  Calculate Settings') < rows(res['search fraction']).index('Answer Form  Calculate Settings'), rows(res['search fraction']))
r = res['search open']
check('search: EXE on it opens Calculate\'s Settings on Answer Form', at(r, 'Answer Form') and 'Settings' in r['texts'], r['texts'])
frame('search-open', ppm_image(r['ppm']))
check('kept: a new start with the same storage (CG100P.CFG) still answers in Index', '-2x^(-3)' in maths(res['store again']), maths(res['store again']))
for n in VAN:
    a, b = res['van ' + n], res['van index ' + n]
    check('+ off: %s: the same screen with Answer Form Index as without (plain OS)' % n, a['ppm'] == b['ppm'] and a['rc'] == b['rc'] == 0)
g = [decode(x) for x in GATE]
check('+ off: the CAS draws Standard even with Index set (sim --cas, SIM_VANILLA)', g[2] == g[0] == '-(2)÷(x³)' and g[1] == '-2x^(-3)', g)

# --- 2. the answers ---------------------------------------------------------------------------------------------
text_lines = []
changed = kept_taller = 0
for c in ANSWERS:
    rr = IDX.get(c)
    if not rr:
        check('%s: answered' % c, False, 'error or missing'); continue
    ans = rr[0]
    text_lines.append('%s\n  STD %s\n  IDX %s' % (c, ans['std'], ans['idx']))
    for r2 in rr[1:]:
        if r2['std'] != r2['idx']: text_lines.append('  row STD %s\n  row IDX %s' % (r2['std'], r2['idx']))
    diff_rows = [r2 for r2 in rr if r2.get('chk') != 'same']
    changed += ans['std'] != ans['idx']
    check('%s: %d of %d rows changed by Index, each read back equal (CAS simplify 0, 8 points)' % (c, len(diff_rows), len(rr)),
          all(row_equal(r2) for r2 in diff_rows), [(r2['std'], r2['idx'], r2.get('chk')) for r2 in diff_rows if not row_equal(r2)])
    if sympy and diff_rows:
        bad = [r2['sym'] for r2 in diff_rows if not parted(r2) and (len(r2['sym']) != 2 or not sym_equal(*r2['sym']))]
        check('%s: SymPy: simplify(Standard - Index) = 0 for each of them' % c, not bad, bad)
    taller = [(r2['std'], r2['sh'], r2['idx'], r2['ih']) for r2 in rr if r2['ih'] > r2['sh'] and not r2['std'].startswith('(d)÷(dx)')]        # (V210WORKING: beside d over dx a power's height adds to its depth)
    check('%s: no row taller in Index (answer %d px -> %d px)' % (c, ans['sh'], ans['ih']), not taller, taller)
    left = [b for b in bars(ans['idx']) if LETTER.search(b) and '÷(' + b + ')' not in ans['std']]
    kept_taller += any(LETTER.search(b) for b in bars(ans['idx']))
    check('%s: no letter left under a bar in Index (but a term kept because Index was taller)' % c, not left, (ans['idx'], left))
    im, ta, tb = FRAMES[c]
    check('%s: Calculate draws the same answers (sim --cas: Standard, Index)' % c, ta == ans['std'] and tb == ans['idx'], (ta, tb))
    frame('ans-%02d' % ANSWERS.index(c), im)
check('answers: %d A-level answers, %d of them rewritten by Index (at least 60)' % (len(ANSWERS), changed), len(ANSWERS) >= 60 and changed >= 50, changed)
check('answers: the tallest Standard answer (90 px, d/dx of 1/(1+e^-x)) is one line in Index (32 px)',
      IDX['diff(1/(1+e^(-x)))'][0]['sh'] == 90 and IDX['diff(1/(1+e^(-x)))'][0]['ih'] == 32)
for c, want in (('diff(1/x^(2))', '-2x^(-3)'), ('diff(1/sqrt(x))', '-(1)÷(2)x^(-(3)÷(2))'), ('diff((x+1)/(x-1))', '-2(x-1)^(-2)'),
                ('diff(x^(2)/(x+1))', 'x(x+2)(x+1)^(-2)'), ('diff(ln(x)/x)', '(1-ln(x))x^(-2)'), ('integrate(1/x^(3))', '-(1)÷(2)x^(-2)+C'),
                ('integrate(e^(-2x))', '-(1)÷(2)e^(-2x)+C'), ('partfrac((2x^(2)+x)/((x+1)(x+2)^(2)))', '(x+1)^(-1)+(x+2)^(-1)-6(x+2)^(-2)'),
                ('simplify((x+1/x)/(x-1/x))', '(x²+1)(x²-1)^(-1)'), ('diff(sqrt(x)/(x+1))', '(-x+1)÷(2√(x)(x+1)²)'),
                ('series(1/(2-3x),x,3)', '(1)÷(2)+(3x)÷(4)+(9x²)÷(8)+(27x³)÷(16)'), ('statpts(x/(x^(2)+1))', 'min (-1, -(1)÷(2))  max (1, (1)÷(2))')):
    got = IDX[c][0]['idx'] if IDX.get(c) else None
    check('form: %s in Index is %s' % (c, want), got == want, got)

# --- 3. Solve a Question ----------------------------------------------------------------------------------------
heads = lambda r: '\n'.join(r['texts'])
for n, (ks, std_want, idx_want, work_want) in SQ.items():
    s, i, sw, iw = res['sq ' + n], res['sq index ' + n], res['sq work ' + n], res['sq index work ' + n]
    check('Solve a Question %s: Standard as v1solvetest' % n, all(w in heads(s) for w in std_want) and s['rc'] == 0, [w for w in std_want if w not in heads(s)])
    check('Solve a Question %s: Index answers' % n, all(w in heads(i) for w in idx_want) and i['rc'] == 0, [w for w in idx_want if w not in heads(i)] + i['texts'][:6])
    if work_want:
        check('Solve a Question %s: Index Working' % n, all(w in '\n'.join(iw['work']) for w in work_want), [w for w in work_want if w not in '\n'.join(iw['work'])])
    if n in SQ_STD_WORK:
        check('Solve a Question %s: Standard Working as before' % n, all(w in '\n'.join(sw['work']) for w in SQ_STD_WORK[n]),
              [w for w in SQ_STD_WORK[n] if w not in '\n'.join(sw['work'])])
    # SymPy on the drawn headline: the first answer line (a) in both forms
    def part_a(r):          # the (a) answer: on its label's line, or the maths drawn after it
        t = r['texts']
        for k, x in enumerate(t):
            if x.startswith('(a) '): return [x[4:] if x[4:].strip() else (t[k + 1] if k + 1 < len(t) else '')]
        return []
    a_s, a_i = part_a(s), part_a(i)
    if sympy and a_s and a_i and a_s[0] != a_i[0] and '=' not in a_s[0]:
        check('Solve a Question %s: SymPy: the (a) answers are equal (%s, %s)' % (n, a_s[0], a_i[0]), sym_equal(a_s[0], a_i[0], casio=True))
    frame('sq-index-' + re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-'), ppm_image(i['ppm']))

# --- 4. Show Working in Calculate, giac -----------------------------------------------------------------------
wi, ws = res['working index'], res['working standard']
mi, ms = maths(wi), maths(ws)
check('Show Working (Calculate TOOLS, integrate(xe^(-x))): Index: dv/dx, v, v(du/dx) and the answer as e^(-x), no bar', ' '.join(mi).count('^(-x)') >= 3 and not [t for t in mi if '÷' in re.sub(r'\(d[uv]\)÷\(dx\)', '', t)], mi)
check('Show Working: Standard as before: e^(-x) under a bar ((1)÷(e^(x)))', any('(1)÷(e^(x))' in t for t in ms) and '^(-x)' not in ms[1:], ms)
check('Show Working: the method words the same in both (By parts: u=x)', all(any(t.startswith('By parts: u=x') for t in r['texts']) for r in (wi, ws)))
check('Show Working: Index: uv less the integral, then the answer, both without a bar; Standard with one',
      {'=-xe^(-x)+∫e^(-x)dx', '=-xe^(-x)-e^(-x)+c'} <= {t.replace(' ', '') for t in wi['texts']} and any(t.endswith('+c') and '÷(e^(x))' in t for t in ws['texts']), (wi['texts'], ws['texts']))
frame('working-index', ppm_image(wi['ppm']))
frame('working-standard', ppm_image(ws['ppm']))
for n in ('tower', 'sqrt'):
    a, b = res[n + ' standard'], res[n + ' index']
    check('Calculate %s: Index has no letter under a bar, Standard the fraction' % n, maths(a) != maths(b) and
          not [u for t in maths(b) if 'diff' not in t for u in bars(t) if LETTER.search(u)], (maths(a), maths(b)))
    frame('calc-%s-standard' % n, ppm_image(a['ppm'])); frame('calc-%s-index' % n, ppm_image(b['ppm']))
if GIACR is not None:
    for c, want in (('integrate(x/(A*x+B),x)', 'xA^(-1)-Bln((Ax+B))A^(-2)+C'), ('simplify(sin(x)/(1+cos(x))+(1+cos(x))/sin(x))', '2sin(x)^(-1)')):
        rr = GIACR.get(c)
        check('giac: %s: Index %s, read back equal' % (c, want), rr and rr[0]['idx'] == want and rr[0].get('chk', '').startswith('equal'), rr and rr[0])
        if sympy and rr: check('giac: %s: SymPy equal' % c, len(rr[0]['sym']) == 2 and sym_equal(*rr[0]['sym']), rr[0]['sym'])
else:
    print('v101indextest: no %s: giac\'s answers not checked' % SIMG)

# --- the text, as recorded ------------------------------------------------------------------------------------
text = '\n'.join(text_lines) + '\n'
if UPDATE:
    open(EXPECTED, 'w', encoding='utf-8').write(text)
want = open(EXPECTED, encoding='utf-8').read() if os.path.exists(EXPECTED) else ''
check('text: every answer and changed Working row in both forms as recorded (v101indextest_expected.txt)', text == want,
      [l for l in text.splitlines() if l not in want.splitlines()][:6])
if UPDATE:
    for f in os.listdir(REF):
        if f.endswith('.png') and f[:-4] not in frames_seen: os.remove(os.path.join(REF, f))
print('passed %d of %d' % (passed, total))
