#!/usr/bin/env python3
"""V110LEARN: Database > Formulae, with CG100+'s extras on: AQA's A-level formulae booklet (7356/7357 v2.0, June 2025,
pages 4-6), the A-level formulae a student must know (7357 specification v1.3, Appendix B, pages 45-48), the GCSE
8300 Higher formulae sheet (exams in 2027, page 2), a unit circle and a table of exact values.

What it checks (each line one case; PASS/FAIL, then a score line for score.py):
  * the three pages: every text and 2D formula drawn while scrolling each page end to end, against
    tests/v110learn_pages.txt (read line by line against AQA's documents: REPORT-v110learn.md), and by hand the
    formulae that matter most, in the linear form the sim logs (each with its AQA page);
  * the links that open a screen (Solve a Question's type, a Formula Solver form, Equation's numerical form): UP/DOWN reach
    every one, OK opens it, BACK comes back to the same place;
  * the unit circle: every 15 degrees round, sin, cos and tan against Python's (exact values evaluated, the others
    to 4 places after "approx"), tan undefined at 90 and 270, the angles in one turn with the same value, the CAST
    quadrant; radians; LEFT/RIGHT to the next special angle, UP/DOWN a degree, a typed angle;
  * the exact values table in degrees and radians against Python's;
  * Lowercase Letters on: the formulae keep their capitals (A, B, C, X);
  * + off (SIM_VANILLA=1): Database as main's, frame for frame (tests/v110learn_frames/, recorded with main's
    simulator), and the Database screens the job doesn't touch, + on, as main's;
  * themes: every new screen in Dark, OLED and Full Screen, SIM_THEMECHECK clean;
  * speed (SIM_COST): a key on a page and on the circle under fixed bounds;
  * found: HOME's search FORMULA, FORMULAE BOOKLET, UNIT CIRCLE, EXACT VALUES, GCSE, MUST KNOW and their EXE; the
    words that must not list them (CIRCLE, SURD), VALUES only after main's rows; Help's Database line; the novice's keys from HOME.
    tests/v110learntest.py [--update | --frames]   (--update: the pages file; --frames: the frames, with LEARN_SIM=main's simulator)
"""
import itertools, os, re, subprocess, sys, math, tempfile, warnings
warnings.filterwarnings('ignore', category=SyntaxWarning)       # (value(): a run-together text that is not one number fails, as it should)
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd())
import sheetpage
SIM = os.environ.get('LEARN_SIM', '../sim/build/sim')
FR = 'v110learn_frames'
PAGES = 'v110learn_pages.txt'
UPDATE = '--update' in sys.argv
FRAMES_UPDATE = '--frames' in sys.argv
passed = failed = 0
def check(name, ok, what=''):
    global passed, failed
    if ok: passed += 1
    else: failed += 1
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok or not what else ': ' + str(what)[:600]))

def run(keys, env=None, vanilla=False, app='db'):
    e = dict(os.environ, SIM_APP=app, SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_COST='1')
    for k in ('SIM_VANILLA', 'SIM_LOWER', 'SIM_RAD', 'SIM_SLOW', 'SIM_THEME', 'SIM_FULL', 'SIM_STORE'):
        e.pop(k, None)      # run.sh sets SIM_VANILLA=1, SIM_RAD=1 and SIM_LOWER=0: this suite checks a fresh CG100+ (Degree)
    if vanilla: e['SIM_VANILLA'] = '1'
    if env: e.update(env)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True)
    return p.stdout, p.stderr.decode('latin-1').splitlines()
def unesc(s): return re.sub(r'\\x([0-9a-f]{2})', lambda m: chr(int(m.group(1), 16)), s)
def frames(log):
    """per key (the first: before any): [(kind, x, y, text)] drawn, and the frame's hash"""
    out, cur = [], []
    for l in log:
        if l.startswith('KEY '): out.append(cur); cur = []
        elif l.startswith(('TEXT ', 'MATH ', 'FIELD ')):        # (FIELD: the lit row's maths, m2_draw_color)
            p = l.split(' ', 3)
            if len(p) > 3: cur.append(('TEXT' if p[0] == 'TEXT' else 'MATH', int(p[1]), int(p[2]), unesc(p[3])))
    out.append(cur)
    return out
def hashes(log): return [l.split()[-1] for l in log if l.startswith('COST ')]
def last(log): return frames(log)[-1]
def texts(log): return [t for k, x, y, t in last(log)]
def title(log):
    t = [t for k, x, y, t in last(log) if k == 'TEXT' and y in (3, 24, 25) and x in (0, 4, 39)]
    return t[0] if t else None
def image(ppm):
    h = ppm.split(b'\n', 3)
    w, ht = map(int, h[1].split())
    return np.frombuffer(h[3], dtype=np.uint8).reshape(ht, w, 3).astype(int)
def par(f, xs):
    with ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) // 2)) as ex: return list(ex.map(f, xs))

TH, PI, DEG, NEG, SQRT, DIV, APX = '\xe6G', '\xe6O', '\x9c', '\x87', '\x86', '\xb9', '\xe6\xb1'
def value(s):
    """a value as drawn (linear: (\x86(3))\xb9(2), \x87, \xe6O) to a number"""
    s = s.replace(NEG, '-').replace(SQRT, 'math.sqrt').replace(DIV, '/').replace(PI, '*math.pi').replace(DEG, '')
    s = re.sub(r'(^|[(,/-])\*math\.pi', r'\1math.pi', s)
    return eval(s, {'math': math})

L = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR', L='RPAR',
         M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
def word(w): return ' '.join('DOT' if c == ' ' else L[c] for c in w.upper())
FORM = 'DOWN DOWN DOWN EXE'                # Database (its menu: SIM_APP=db) > Formulae, the fourth row (the sciences are below it)
OPEN = {'book': FORM + ' EXE', 'know': FORM + ' DOWN EXE', 'gcse': FORM + ' DOWN DOWN EXE',
        'circle': FORM + ' DOWN DOWN DOWN EXE', 'exact': FORM + ' UP EXE'}
TITLE = {'book': 'A-level: Booklet', 'know': 'A-level: Must Know', 'gcse': 'GCSE: Formulae'}

#--- 1. the pages --------------------------------------------------------------------------------------------------
def page(p):
    """(V210SHEETS: the notes page draws it) the screens from top to end, and every line of words and every formula in order, each once"""
    return sheetpage.walked(run(OPEN[p] + ' DOWN' * 200)[1], 200)
got = dict(zip(TITLE, par(page, list(TITLE))))
lines = []
for p in TITLE: lines += ['== ' + p + ' %d screens' % got[p][0]] + got[p][1]
if UPDATE: open(PAGES, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
want = open(PAGES, encoding='utf-8').read().split('\n')[:-1] if os.path.exists(PAGES) else []
def part(ls, p):
    i = next((k for k in range(len(ls)) if ls[k].startswith('== ' + p + ' ')), None)
    return [] if i is None else [ls[i]] + list(itertools.takewhile(lambda l: l[:3] != '== ', ls[i + 1:]))
for p in TITLE:
    mine, theirs = part(lines, p), part(want, p)
    if os.environ.get('CG100_OS', '').endswith('standin.bin'):
        # without the OS image the letters are the stand-in's, with other widths: a line breaks at another place, and the page has another
        # number of screens. So the words and signs are compared there; where a line breaks is checked with the image
        words = lambda ls: sorted({w for l in ls[1:] for w in re.findall(r'\w+|[^\w\s]', l[2:])})
        mine, theirs = words(mine), words(theirs)
    bad = [k for k in range(max(len(mine), len(theirs))) if mine[k:k + 1] != theirs[k:k + 1]]
    check('%s: %d screens, every line as pinned (%s)' % (TITLE[p], got[p][0], PAGES), not bad and mine, [(mine[k:k + 1], theirs[k:k + 1]) for k in bad[:3]])
def has(p, *s): return all(any(x in l for l in got[p][1]) for x in s)
# by hand (AQA's own lines; the page each is on)
HAND = [
    ('book', 'p4 binomial nCr', '([[n][r]])=nCr=(n!)÷(r!(n-r)!)'),
    ('book', 'p4 (a+b)^n', '(a+b)^(n)=a^(n)+([[n][1]])a^(n-1)b+([[n][2]])a^(n-2)b²', '([[n][r]])a^(n-r)b^(r)+...+b^(n)'),
    ('book', 'p4 (1+x)^n', '=1+nx+(n(n-1))÷(2!)x²', '(n(n-1)...(n-r+1))÷(r!)x^(r)', '|x|<1', 'rational'),
    ('book', 'p4 arithmetic series', 'S(n)=(1)÷(2)n(a+l)=(1)÷(2)n(2a+(n-1)d)'),
    ('book', 'p4 geometric series', 'S(n)=(a(1-r^(n)))÷(1-r)', 'S(∞)=(a)÷(1-r)', '|r|<1'),
    ('book', 'p4 small angles', 'For small angle', ', measured in radians:', 'sin(θ)≈θ', 'cos(θ)≈1-(θ²)÷(2)', 'tan(θ)≈θ'),
    ('book', 'p4 tan(A+-B)', 'tan(A±B)=(tan(A)±tan(B))÷(1∓tan(A)tan(B))', 'A±B≠(k+(1)÷(2))π'),
    ('book', 'p4 identities', 'sin(A±B)=sin(A)cos(B)', '±cos(A)sin(B)', 'cos(A±B)=cos(A)cos(B)', '∓sin(A)sin(B)'),
    ('book', 'p5 quotient rule', "(f'(x)g(x)-f(x)g'(x))÷((g(x))²)"),
    ('book', 'p5 derivatives', 'sec²(x)', '-cosec(x)cot(x)', 'sec(x)tan(x)', '-cosec²(x)'),
    ('book', 'p5 integrals', '∫u(dv)÷(dx)dx=uv-∫v(du)÷(dx)dx', "∫(f'(x))÷(f(x))dx=ln|f(x)|+c", 'ln|sec(x)|+c', 'ln|sin(x)|+c'),
    ('book', 'p5 first principles', "f'(x)=(h→0)(f(x+h)-f(x))÷(h)"),
    ('book', 'p5 Newton-Raphson', "x(n+1)=x(n)-(f(x(n)))÷(f'(x(n)))"),
    ('book', 'p5 trapezium rule', 'The trapezium rule:', '(1)÷(2)h((y(0)+y(n))+2(y(1)+y(2)+...+y(n-1)))', 'where h=(b-a)÷(n)'),
    ('book', 'p6 suvat', 's=ut+(1)÷(2)at²', 's=vt-(1)÷(2)at²', 'v=u+at', 's=(1)÷(2)(u+v)t', 'v²=u²+2as', 'The first four hold for vectors too'),
    ('book', 'p6 probability', 'P(A∪B)=P(A)+P(B)-P(A∩B)', 'P(A∩B)=P(A)×P(B|A)'),
    ('book', 'p6 binomial distribution', 'P(X=x)=([[n][x]])p^(x)(1-p)^(n-x)', 'M np', ', variance', 'np(1-p)'),
    ('know', 'p45 quadratic roots', '(-b±√(b²-4ac))÷(2a)'),
    ('know', 'p45 logarithms', 'x=a^(n)⇔n=log(a)(x)', 'M a>0', 'M x>0'),
    ('know', 'p45 perpendicular', 'm(1)m(2)=-1'),
    ('know', 'p46 sine rule', '(a)÷(sin(A))=(b)÷(sin(B))=(c)÷(sin(C))'),
    ('know', 'p46 tan 2A', 'tan(2A)≡(2tan(A))÷(1-tan²(A))'),
    ('know', 'p46 sector', 's=rθ', 'A=(1)÷(2)r²θ'),
    ('know', 'p47 integration', '+c, n≠-1', '+c, x≠0'),
    ('know', 'p47 vectors', '=√(x²+y²+z²)'),
    ('know', 'p48 mechanics', 'Weight=mass×g', 'Friction:', 'F≤μR', "Newton's second law:", 'F=ma'),
    ('know', 'p48 statistics', '=(Sumx)÷(n)=(Sumfx)÷(Sumf)', 'Z=(X-μ)÷(σ)'),
    ('gcse', 'p2 trapezium', 'Area of a trapezium=(1)÷(2)(a+b)h'),
    ('gcse', 'p2 quadratic formula', 'The solution of', 'ax²+bx+c=0', 'M a≠0', 'x=(-b±√(b²-4ac))÷(2a)'),
    ('gcse', 'p2 compound interest', 'Total accrued=P(1+(r)÷(100))^(n)'),
    ('gcse', 'p2 probability', 'P(A or B)=P(A)+P(B)-P(A and B)', 'P(A and B)=P(A given B)P(B)'),
]
for p, what, *s in HAND:
    check('%s %s' % (TITLE[p], what), has(p, *s), [x for x in s if not has(p, x)])

#--- 2. the rows that open a screen ----------------------------------------------------------------------------------
OPENS = {   # page: the screens its links open (V210SHEETS: a link stands under its group, before every row was one)
    'book': ['Arithmetic Series', 'Binomial Distribution', 'Binomial Expansion', 'By Parts', 'Constant Acceleration', 'Geometric Series',
             'Newton-Raphson', 'Normal Test: Mean', 'Trapezium Rule', 'Trig Equation', 'Two Events A, B'],
    'know': ['Arc & Sector', 'Area Between', 'Arithmetic Series', 'Forces on a Slope', 'Forces: F=ma', 'Geometric Series', 'Lines and Points',
             'Normal Distribution', 'Triangle', 'Trig Equation', 'Variable Acceleration', 'Vectors A, B, C'],
    'gcse': ['Triangle', 'Two Events A, B'],
}
def opens(a):
    p, k = a
    _, log = run(OPEN[p] + ' DOWN' * k + ' EXE BACK')
    fr, h = frames(log), hashes(log)
    t = [t for kind, x, y, t in fr[-2] if kind == 'TEXT' and (y in (3, 24) and x in (0, 39) or (x, y) == (4, 25) and any(t in o for o in OPENS.values()))]
    return (t[0] if t else TITLE[p]), h[-1] == h[-3]        # (V200READING: no title: the page itself, scrolled)
for p in TITLE:
    n = got[p][0] or 0
    res = par(opens, [(p, k) for k in range(n)])
    tally = {}
    for t, back in res:
        if t != TITLE[p]: tally[t] = tally.get(t, 0) + 1
    backs = all(b for t, b in res if t != TITLE[p])
    check('%s: OK opens %s' % (TITLE[p], ', '.join(sorted(tally))), sorted(tally) == OPENS[p], tally)
    check('%s: BACK from each comes back to its row' % TITLE[p], backs and tally)
    if UPDATE: print('   ', p, tally)

#--- 3. the unit circle ---------------------------------------------------------------------------------------------
def circle_rows(log):
    """the three rows on the right: (f, exact, value text or None (undefined), [angles]) and the quadrant line"""
    f = last(log)
    rows, cur = [], None
    for kind, x, y, t in f:
        m = re.match(r'(sin|cos|tan) ' + TH + '(=|' + APX + ')$', t)
        if m: cur = [m.group(1), m.group(2) == '=', '', [], y]; rows.append(cur); continue
        if cur is None or x < 140 or t.startswith(('Same', 'A:', 'S:', 'T:', 'C:', 'On an')): continue
        if t == 'undefined': cur[2] = None
        elif x >= 240 or kind == 'TEXT' and y >= cur[4] + 14: cur[3].append(t)     # the same angles: their column, or under the value
        elif cur[2] is not None: cur[2] += t
    for r in rows: r[3] = [a for a in ''.join(r[3]).split(', ') if a]; del r[4:]
    quad = [t for kind, x, y, t in f if t.startswith(('A:', 'S:', 'T:', 'C:', 'On an'))]
    return rows, quad[0] if quad else None
def want_circle(d):
    a = math.radians(d)
    v = {'sin': math.sin(a), 'cos': math.cos(a), 'tan': None if d % 180 == 90 else math.tan(a)}
    q = None if d % 90 == 0 else 'ASTC'[int(d // 90)]
    return v, q
def same_angles(f, v, rad):
    out = []
    for k in range(0, 360 * 4):
        e = k / 4
        a = math.radians(e)
        w = {'sin': math.sin, 'cos': math.cos, 'tan': math.tan}[f](a)
        if not (f == 'tan' and e % 180 == 90) and abs(w - v) < 1e-9: out.append(e)
    return out
def angle_num(t, rad):
    if PI in t or rad: return math.degrees(value(t)) if PI in t else math.degrees(float(t))
    return float(t.replace(DEG, ''))
def circle_case(a):
    d, rad = a
    keys = OPEN['circle'] + ' ' + ' '.join('DOT' if c == '.' else c for c in str(d)) + ' EXE'
    if rad:     # (the special angles RIGHT by RIGHT from 30, where it opens)
        keys = OPEN['circle'] + ' TOOLS 2' + ' RIGHT' * [30, 45, 60, 90, 120, 135, 150, 180, 210, 225, 240, 270, 300, 315, 330, 0].index(d)
    _, log = run(keys)
    return circle_rows(log), texts(log)
CASES = [(d, False) for d in range(0, 360, 15)] + [(33.5, False)] + [(d, True) for d in (0, 30, 45, 120, 210, 270, 330)]
for (d, rad), ((rows, quad), ts) in zip(CASES, par(circle_case, CASES)):
    v, q = want_circle(d)
    special = d % 30 == 0 or d % 45 == 0
    bad = []
    if [r[0] for r in rows] != ['sin', 'cos', 'tan']: bad.append(('rows', rows))
    for f, exact, txt, ang in rows:
        if v[f] is None:
            if txt is not None: bad.append((f, 'not undefined', txt))
            continue
        if exact != special: bad.append((f, 'exact' if exact else 'approx'))
        try: got_v = value(txt)
        except Exception: bad.append((f, txt)); continue
        if abs(got_v - v[f]) > (1e-9 if special else 5.1e-5): bad.append((f, txt, v[f]))
        try: ga = sorted(angle_num(x, rad) for x in ang)
        except Exception: bad.append((f, 'angles', ang)); continue
        wa = same_angles(f, v[f] if special else got_v * 0 + v[f], rad)
        if len(ga) != len(wa) or any(abs(x - y) > (0.006 if (rad and not special) or not special else 1e-9) for x, y in zip(ga, wa)): bad.append((f, 'same', ga, wa))
    wq = {None: 'On an axis', 'A': 'A: all are +', 'S': 'S: only sin is +', 'T': 'T: only tan is +', 'C': 'C: only cos is +'}[q]
    if quad != wq: bad.append(('quadrant', quad))
    check('unit circle %s%s: sin, cos, tan, the same angles, %s' % (d, ' (Radian)' if rad else DEG, wq), not bad, bad)
_, log = run(OPEN['circle'] + ' 1 3 5 EXE')
check('unit circle: the angle under it, 135' + DEG + '=3' + PI + '/4', TH + '=135' + DEG + '=(3' + PI + ')' + DIV + '(4)' in texts(log), texts(log))
for keys, deg in (('RIGHT', 45), ('LEFT', 0), ('LEFT LEFT', 330), ('UP', 31), ('DOWN', 29), (' '.join(['RIGHT'] * 16), 30)):
    _, log = run(OPEN['circle'] + ' ' + keys)
    check('unit circle: %s from 30%s goes to %d%s' % (keys if len(keys) < 12 else 'RIGHT x16 (once round)', DEG, deg, DEG), any(t.startswith(TH + '=%d' % deg + DEG) for t in texts(log)), texts(log)[:8])
_, log = run(OPEN['circle'] + ' TOOLS')
check('unit circle TOOLS: Degree (checked), Radian, Exact Values', all(any(w in t for t in texts(log)) for w in ('Degree', 'Radian', 'Exact Values')), texts(log))
_, log = run(OPEN['circle'], env={'SIM_RAD': '1'})
check('unit circle in Radian when Calculate is', any(t.startswith('Same, 0\x10' + TH + '<2' + PI) for t in texts(log)), texts(log))

#--- 4. the exact values table --------------------------------------------------------------------------------------
for rad in (False, True):
    _, log = run(OPEN['exact'] + (' TOOLS 2' if rad else ''))
    f = last(log)
    rows = {}
    for kind, x, y, t in f:
        if kind == 'TEXT' and x < 40: cur = t; rows[cur] = []; continue
        if rows: rows[cur].append((x, t))
    heads = [t for x, t in sorted(rows.get(TH, []))]
    want_h = ['0', '(' + PI + ')' + DIV + '(6)', '(' + PI + ')' + DIV + '(4)', '(' + PI + ')' + DIV + '(3)', '(' + PI + ')' + DIV + '(2)'] if rad else ['0' + DEG, '30' + DEG, '45' + DEG, '60' + DEG, '90' + DEG]
    bad = [] if heads == want_h else [('head', heads)]
    for f_ in ('sin', 'cos', 'tan'):
        vals = [t for x, t in sorted(rows.get(f_ + ' ' + TH, []))]
        vals = [vals[i] + vals[i + 1] if vals[i] == NEG else vals[i] for i in range(len(vals)) if i == 0 or vals[i - 1] != NEG]
        for d, t in zip((0, 30, 45, 60, 90), vals):
            w = None if f_ == 'tan' and d == 90 else getattr(math, f_)(math.radians(d))
            if w is None: ok = t == 'undefined'
            else:
                try: ok = abs(value(t) - w) < 1e-12
                except Exception: ok = False
            if not ok: bad.append((f_, d, t))
        if len(vals) != 5: bad.append((f_, vals))
    check('exact values table (%s): the angles and 15 values' % ('Radian' if rad else 'Degree'), not bad, bad)

#--- 5. Lowercase Letters on ------------------------------------------------------------------------------------------
_, log = run(OPEN['book'] + ' DOWN' * 14, env={'SIM_LOWER': '1'})
shown = [l for l in log if l.startswith('SHOWN ')]
check('Lowercase Letters on: the formulae keep their capitals', not shown, shown[:3])

#--- 6. + off, and the Database screens the job doesn't touch: as main's ----------------------------------------
FRAMES = [
    ('van-db', '', True, 'db'),
    ('van-db-down', 'DOWN DOWN DOWN', True, 'db'),
    ('van-home-db', 'SQRT', True, 'os'),
    ('van-consts', 'DOWN EXE', True, 'db'),
    ('plus-periodic', 'EXE', False, 'db'),
    ('plus-consts', 'DOWN EXE', False, 'db'),
    ('plus-consts-cat', 'DOWN EXE EXE', False, 'db'),
    ('plus-myfiles', 'DOWN DOWN EXE', False, 'db'),
]
os.makedirs(FR, exist_ok=True)
for name, keys, van, app in FRAMES:
    ppm, _ = run(keys, vanilla=van, app=app)
    path = os.path.join(FR, name + '.png')
    if FRAMES_UPDATE: Image.fromarray(image(ppm).astype(np.uint8)).save(path)
    ok = os.path.exists(path) and (np.array(Image.open(path).convert('RGB')).astype(int) == image(ppm)).all()
    check(('+ off: ' if van else 'untouched: ') + name + " as main's", ok)
_, log = run('UP', vanilla=True)
check('+ off: Database has three rows, no Formulae', not any('Formulae' in t for t in texts(log)), texts(log))

#--- 7. themes and Full Screen ----------------------------------------------------------------------------------------
SCREENS = [('menu', 'UP'), ('list', FORM), ('book', OPEN['book'] + ' DOWN DOWN'), ('know', OPEN['know'] + ' UP'),
           ('gcse', OPEN['gcse']), ('circle', OPEN['circle'] + ' 1 2 0 EXE'), ('exact', OPEN['exact']), ('tools', OPEN['circle'] + ' TOOLS')]
for th, full in (('Dark', False), ('OLED', False), ('Light', True), ('Dark', True)):
    bad = []
    for name, keys in SCREENS:
        with tempfile.TemporaryDirectory() as d:
            lg = os.path.join(d, 'theme.log')
            env = {'SIM_THEME': th, 'SIM_THEMECHECK': '1', 'SIM_THEMELOG': lg}
            if full: env['SIM_FULL'] = '1'
            ppm, log = run(keys, env=env)
            t = open(lg).read() if os.path.exists(lg) else ''
            if t: bad.append((name, t[:200]))
            if len(np.unique(image(ppm).reshape(-1, 3), axis=0)) < 2: bad.append((name, 'blank'))
    check('%s%s: menu, list, pages, circle, table, TOOLS drawn, the theme check clean' % (th, ', Full Screen' if full else ''), not bad, bad)

#--- 8. speed -------------------------------------------------------------------------------------------------------
def cost(keys, n=1):
    """(V210SHEETS: a page is there once its first screens are laid out, FIRST; the rest follows until a key comes)"""
    _, log = run(keys)
    c = [l.split() for l in log if l.startswith('COST ')][-n:]
    first = [l.split() for l in log if l.startswith('FIRST ')]
    return int(first[-1][2]) + int(first[-1][3]) if first and n == 1 else max(int(x[2]) + int(x[10]) for x in c)
for name, keys, n, bound in (('a page opened', OPEN['book'], 1, 3000000), ('DOWN on a page', OPEN['book'] + ' DOWN' * 6, 6, 2000000),
                             ('LEFT/RIGHT on the circle', OPEN['circle'] + ' RIGHT RIGHT LEFT', 3, 2000000),
                             ('the table', OPEN['exact'], 1, 2500000)):
    c = cost(keys, n)
    check('speed: %s in under %.1fM' % (name, bound / 1e6), c < bound, c)

#--- 9. found: HOME's search, its EXE, Help; the novice from HOME ---------------------------------------------------
def first_screen(q):
    _, log = run('CATALOG ' + word(q), app='os')
    return texts(log)
for q, label, opened in (('formula', 'Formulae', 'Formulae'), ('formulae booklet', 'Formulae', 'Formulae'), ('unit circle', 'Unit Circle', 'Unit Circle'),
                         ('exact values', 'Exact Values', 'Exact Values'), ('gcse', 'GCSE Formulae', 'GCSE: Formulae'), ('must know', 'Must Know', 'A-level: Must Know'),
                         ('cast', 'Unit Circle', 'Unit Circle')):
    ts = first_screen(q)
    rows = [t for t in ts if not t.startswith('Search')]
    check('search %s lists %s' % (q.upper(), label), any(t.startswith(label) for t in rows), ts)
    k = next((i for i, t in enumerate(r for r in rows if r.strip()) if t.startswith(label)), 0)
    _, log = run('CATALOG ' + word(q) + ' DOWN' * k + ' EXE', app='os')
    check('  its EXE opens %s' % opened, title(log) == opened or opened in texts(log)[:3], texts(log)[:4])
MAIN_VALUES = ['meanval()  Mean Value of f', 'rmsval()  RMS Value of f', 'Abs()  Absolute Value', 'Range  Graph Solve']
ts = [t for t in first_screen('values') if not t.startswith('Search')]
check("search VALUES: main's four rows first, Exact Values only after them", ts[:4] == MAIN_VALUES and ts[4:5] in ([], ['Exact Values  Database']), ts)
for q in ('circle', 'surd', 'iterative formula'):
    ts = first_screen(q)
    check('search %s: none of these rows' % q.upper(), not any(t.startswith(('Formulae', 'Must Know', 'GCSE Formulae', 'Unit Circle', 'Exact Values')) for t in ts), ts)
_, log = run('CATALOG ' + word('formula'), vanilla=True, app='os')
check('+ off search FORMULA: no Formulae row', not any(t.startswith('Formulae') for t in texts(log)), texts(log))
_, log = run('SHIFT TOOLS OK' + ' RIGHT' * 30, env={'SIM_HELP': '1'}, app='calc')
alltext = [t for f in frames(log) for k, x, y, t in f]
check("Help: Database's Formulae line", any('Formulae: AQA' in t for t in alltext))
# the novice: HOME > Database (SQRT) > Formulae, the unit circle at 150 degrees; HOME goes home
_, log = run('SQRT DOWN DOWN DOWN OK DOWN DOWN DOWN EXE 1 5 0 EXE', app='os')
rows, quad = circle_rows(log)
check('from HOME: Database > Formulae > Unit Circle, 150' + DEG + ': sin 1/2, S quadrant',
      rows and rows[0][2] == '(1)' + DIV + '(2)' and quad == 'S: only sin is +', (rows, quad))
_, h1 = run('SQRT DOWN DOWN DOWN OK EXE EXE HOME', app='os')
_, h2 = run('SQRT HOME', app='os')
check('from HOME: a formula row opened, then HOME: HOME', hashes(h1)[-1] == hashes(h2)[-1])
_, log = run('SQRT DOWN DOWN DOWN OK DOWN EXE' + ' DOWN' * 2, app='os')
check('from HOME: Must Know scrolls, its title stays in the top bar', title(log) == 'A-level: Must Know' and ('T', 'Laws of indices') in sheetpage.lines(last(log)), texts(log)[:3])

print('v110learntest: passed %d of %d' % (passed, passed + failed))
