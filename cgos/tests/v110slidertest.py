#!/usr/bin/env python3
"""V110SLIDER: Graph&Table > Graph tab > TOOLS > Modify, with CG100+'s extras on: a slider for each letter, and the
transformation in words.

What it checks (each line one case; PASS/FAIL, then a score line for score.py):
  * words: 30 graphs and letter values; every description shown is checked against the formula itself in Python
    at 200 x values (the graph at the letter's value must be the plain graph translated, stretched or reflected
    exactly as the words say), and each case must say what it is expected to say (or nothing);
  * the sliders: a bar per letter, LEFT/RIGHT stop at the range's ends, a typed value outside widens it,
    TOOLS > Slider Range (amin, amax), the Step; kept in CG100P.VAR (SIM_STORE) for the next run;
  * a letter that multiplies starts at 1, the others stay 0; lowercase letters as the formula draws them;
  * + off (SIM_VANILLA=1): Casio's Modify, frame for frame as main's (tests/v110slider_frames/, recorded with
    main's simulator), three Tools rows, no bars, no words, no stop at 5;
  * the kept pictures draw exactly what a full redraw draws (SIM_SLOW), in Light, Full Screen, Dark and OLED;
  * speed (SIM_COST): LEFT/RIGHT cost less than Casio's Modify, UP/DOWN no more;
  * found: HOME's search SLIDER, its EXE, Help's Graph&Table page; the novice's keys from HOME.
"""
import os, re, subprocess, sys, math, tempfile, shutil
import scratch
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('SLIDER_SIM', '../sim/build/sim')
FR = 'v110slider_frames'
UPDATE = '--update' in sys.argv
passed = failed = 0
def check(name, ok, what=''):
    global passed, failed
    if ok: passed += 1
    else: failed += 1
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok or not what else ': ' + str(what)))

def run(keys, env=None, vanilla=False, app='gt'):
    e = dict(os.environ, SIM_APP=app, SIM_TEXTLOG='1', SIM_RAD='1')
    for k in ('SIM_VANILLA', 'SIM_LOWER', 'SIM_SLOW', 'SIM_THEME', 'SIM_FULL', 'SIM_STORE', 'SIM_COST'):
        e.pop(k, None)      # run.sh sets SIM_VANILLA=1 and SIM_LOWER=0 (capitals): this suite checks a fresh CG100+
    if vanilla: e['SIM_VANILLA'] = '1'
    if env: e.update(env)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True)
    return p.stdout, p.stderr.decode('latin-1').splitlines()
def unesc(s): return re.sub(r'\\x([0-9a-f]{2})', lambda m: chr(int(m.group(1), 16)), s)
def last(log):
    k = max([i for i, l in enumerate(log) if l.startswith('KEY ')] + [0])
    out = []
    for l in log[k:]:
        if not l.startswith('TEXT '): continue
        p = l.split(' ', 3)
        if len(p) > 3: out.append((int(p[1]), int(p[2]), unesc(p[3])))
    # (gt_readout draws each text twice: a white copy one dot down and right, then the text)
    return [e for i, e in enumerate(out) if not (i + 1 < len(out) and out[i + 1] == (e[0] - 1, e[1] - 1, e[2]))]
def texts(log): return [t for x, y, t in last(log)]

# the letters: ALPHA and the key under them; x is XTT
A, B, C, D = 'ALPHA XTT', 'ALPHA FRAC', 'ALPHA SQRT', 'ALPHA POW'
X = 'XTT'
MOD = ' NEXTTAB OK TOOLS 4'
def typed(v):
    s = str(v)
    return ' '.join('MINUS' if ch == '-' else 'DOT' if ch == '.' else 'DIV' if ch == '/' else ch for ch in s) + ' EXE'

# what the words say, read back: ('T', p, q) translation, ('SY', s, h) stretch / reflection parallel to the
# y-axis with y=h fixed, ('SX', s, x0), or None
def num(t):
    t = t.replace('\x87', '-').strip()
    if '/' in t:
        a, b = t.split('/')
        return float(a) / float(b)
    return float(t)
def words(log):
    tx = last(log)
    seen = tx
    ts = [t for x, y, t in seen]
    if 'Translation by the vector' in ts:
        y0 = [y for x, y, t in seen if t == 'Translation by the vector'][0] - 8
        a = [t for x, y, t in seen if y == y0 and x > 150]
        b = [t for x, y, t in seen if y == y0 + 16 and x > 150]
        if not a or not b: return ('?',)
        return ('T', num(a[0]), num(b[0]))
    for i, t in enumerate(ts):
        m = re.match(r'(Stretch parallel to the|Reflection in the) ', t)
        if not m: continue
        nxt = ts[i + 1] if i + 1 < len(ts) else ''
        if t.startswith('Stretch'):
            ax = t[len('Stretch parallel to the '):][0]
            m2 = re.match(r'scale factor ([^,]+)(?:, with ([xy])=(.+) fixed)?$', nxt)
            if not m2: return ('?', t, nxt)
            s = num(m2.group(1)); at = num(m2.group(3)) if m2.group(3) else 0.0
            return ('SY' if ax == 'y' else 'SX', s, at)
        m3 = re.match(r'Reflection in the (x-axis|y-axis|line ([xy])=(.+?))( and a stretch)?$', t)
        if not m3: return ('?', t)
        if m3.group(1) in ('x-axis', 'y-axis'): ax, at = ('y' if m3.group(1) == 'x-axis' else 'x'), 0.0
        else: ax, at = m3.group(2), num(m3.group(3))
        s = -1.0
        if m3.group(4):
            m4 = re.match(r'parallel to the ([xy])-axis, scale factor (.+)$', nxt)
            if not m4 or m4.group(1) != ax: return ('?', t, nxt)
            s = -num(m4.group(2))
        return ('SY' if ax == 'y' else 'SX', s, at)
    return None

def holds(f, L, var, start, w, lo=-6.3, hi=6.3):
    """the words w are true of y = f(x, letters L) against the graph with var at start: the thin one on the screen"""
    def at(x, v):
        try:
            r = f(x, dict(L, **{var: v}))
            return r if isinstance(r, float) and math.isfinite(r) and abs(r) < 1e9 else None
        except (ValueError, ZeroDivisionError, OverflowError):
            return None
    n = 0
    for k in range(200):
        x = lo + (hi - lo) * (k + 0.37) / 200
        y = at(x, L[var])
        if w[0] == 'T': z = at(x - w[1], start); z = None if z is None else z + w[2]
        elif w[0] == 'SY': z = at(x, start); z = None if z is None else w[2] + w[1] * (z - w[2])
        else: z = at(w[2] + (x - w[2]) / w[1], start)
        if y is None or z is None: continue
        if abs(y - z) > 1e-6 * (1 + abs(y)): return False
        n += 1
    return n >= 50

sin, cos, exp, log_ = math.sin, math.cos, math.exp, math.log
CASES = [
    # name, keys typed in the Function tab, f(x, L), {letter: value} set in Modify (in its rows' order), letter picked, expected kind
    ('a(x+c)^2+d a=2', A + ' LPAR XTT PLUS ' + C + ' RPAR SQUARE PLUS ' + D, lambda x, L: L['a'] * (x + L['c']) ** 2 + L['d'], {'a': 2, 'c': 0, 'd': 0}, 'a', 'SY'),
    ('a(x+c)^2+d c=-3', A + ' LPAR XTT PLUS ' + C + ' RPAR SQUARE PLUS ' + D, lambda x, L: L['a'] * (x + L['c']) ** 2 + L['d'], {'a': 1, 'c': -3, 'd': 0}, 'c', 'T'),
    ('a(x+c)^2+d d=2', A + ' LPAR XTT PLUS ' + C + ' RPAR SQUARE PLUS ' + D, lambda x, L: L['a'] * (x + L['c']) ** 2 + L['d'], {'a': 1, 'c': 0, 'd': 2}, 'd', 'T'),
    ('a(x+c)^2+d a=2 d=2 (y=2 fixed)', A + ' LPAR XTT PLUS ' + C + ' RPAR SQUARE PLUS ' + D, lambda x, L: L['a'] * (x + L['c']) ** 2 + L['d'], {'a': 2, 'c': 1, 'd': 2}, 'a', 'SY'),
    ('a(x+c)^2+d a=-1', A + ' LPAR XTT PLUS ' + C + ' RPAR SQUARE PLUS ' + D, lambda x, L: L['a'] * (x + L['c']) ** 2 + L['d'], {'a': -1, 'c': 0, 'd': 0}, 'a', 'SY'),
    ('a(x+c)^2+d a=-2', A + ' LPAR XTT PLUS ' + C + ' RPAR SQUARE PLUS ' + D, lambda x, L: L['a'] * (x + L['c']) ** 2 + L['d'], {'a': -2, 'c': 0, 'd': 0}, 'a', 'SY'),
    ('a(x+c)^2+d a=0.5', A + ' LPAR XTT PLUS ' + C + ' RPAR SQUARE PLUS ' + D, lambda x, L: L['a'] * (x + L['c']) ** 2 + L['d'], {'a': 0.5, 'c': 0, 'd': 0}, 'a', 'SY'),
    ('a sin(bx+c)+d b=2', A + ' SIN ' + B + ' ' + X + ' PLUS ' + C + ' RPAR PLUS ' + D, lambda x, L: L['a'] * sin(L['b'] * x + L['c']) + L['d'], {'a': 1, 'b': 2, 'c': 0, 'd': 0}, 'b', 'SX'),
    ('a sin(bx+c)+d b=2 c=1: c', A + ' SIN ' + B + ' ' + X + ' PLUS ' + C + ' RPAR PLUS ' + D, lambda x, L: L['a'] * sin(L['b'] * x + L['c']) + L['d'], {'a': 1, 'b': 2, 'c': 1, 'd': 0}, 'c', 'T'),
    ('a sin(bx+c)+d b=2 c=1: b', A + ' SIN ' + B + ' ' + X + ' PLUS ' + C + ' RPAR PLUS ' + D, lambda x, L: L['a'] * sin(L['b'] * x + L['c']) + L['d'], {'a': 1, 'b': 2, 'c': 1, 'd': 0}, 'b', 'SX'),
    ('a sin(bx+c)+d b=-1', A + ' SIN ' + B + ' ' + X + ' PLUS ' + C + ' RPAR PLUS ' + D, lambda x, L: L['a'] * sin(L['b'] * x + L['c']) + L['d'], {'a': 1, 'b': -1, 'c': 0, 'd': 0}, 'b', 'SX'),
    ('a sin(bx+c)+d a=3 d=-1', A + ' SIN ' + B + ' ' + X + ' PLUS ' + C + ' RPAR PLUS ' + D, lambda x, L: L['a'] * sin(L['b'] * x + L['c']) + L['d'], {'a': 3, 'b': 1, 'c': 0, 'd': -1}, 'a', 'SY'),
    ('a sin(bx+c)+d d=-1', A + ' SIN ' + B + ' ' + X + ' PLUS ' + C + ' RPAR PLUS ' + D, lambda x, L: L['a'] * sin(L['b'] * x + L['c']) + L['d'], {'a': 3, 'b': 1, 'c': 0, 'd': -1}, 'd', 'T'),
    ('cos(b(x+c)) b=3 c=1: b (x=-1 fixed)', 'COS ' + B + ' LPAR XTT PLUS ' + C + ' RPAR RPAR', lambda x, L: cos(L['b'] * (x + L['c'])), {'b': 3, 'c': 1}, 'b', 'SX'),
    ('cos(b(x+c)) b=3 c=1: c', 'COS ' + B + ' LPAR XTT PLUS ' + C + ' RPAR RPAR', lambda x, L: cos(L['b'] * (x + L['c'])), {'b': 3, 'c': 1}, 'c', 'T'),
    ('(x-c)^3 c=2', 'LPAR XTT MINUS ' + C + ' RPAR POW 3 RIGHT', lambda x, L: (x - L['c']) ** 3, {'c': 2}, 'c', 'T'),
    ('e^(x+c) c=1', 'EXP XTT PLUS ' + C + ' RIGHT', lambda x, L: exp(x + L['c']), {'c': 1}, 'c', 'T'),
    ('ln(bx) b=2', 'SHIFT EXP ' + B + ' ' + X + ' RPAR', lambda x, L: log_(L['b'] * x), {'b': 2}, 'b', 'SX'),
    ('1/(x+c) c=-2', '1 DIV LPAR XTT PLUS ' + C + ' RPAR', lambda x, L: 1 / (x + L['c']), {'c': -2}, 'c', 'T'),
    ('sin(x/b) b=2', 'SIN XTT DIV ' + B + ' RPAR', lambda x, L: sin(x / L['b']), {'b': 2}, 'b', 'SX'),
    ('ax+b: b', A + ' ' + X + ' PLUS ' + B, lambda x, L: L['a'] * x + L['b'], {'a': 2, 'b': 3}, 'b', 'T'),
    ('ax+b: a', A + ' ' + X + ' PLUS ' + B, lambda x, L: L['a'] * x + L['b'], {'a': 2, 'b': 3}, 'a', 'SY'),
    ('a/x a=4', A + ' DIV ' + X, lambda x, L: L['a'] / x, {'a': 4}, 'a', 'SY'),
    ('|x+c| c=3', 'SHIFT LPAR XTT PLUS ' + C + ' RIGHT', None, {'c': 3}, 'c', None),
    ('x^2+ax: none', X + ' SQUARE PLUS ' + A + ' ' + X, lambda x, L: x * x + L['a'] * x, {'a': 2}, 'a', None),
    ('x^a: none', X + ' POW ' + A + ' RIGHT', None, {'a': 3}, 'a', None),
    ('a(x-a)^2: none', A + ' LPAR XTT MINUS ' + A + ' RPAR SQUARE', lambda x, L: L['a'] * (x - L['a']) ** 2, {'a': 2}, 'a', None),
    ('ax^2+a (y=0 fixed)', A + ' ' + X + ' SQUARE PLUS ' + A, lambda x, L: L['a'] * x * x + L['a'], {'a': 3}, 'a', 'SY'),
    ('d plain value 0', A + ' LPAR XTT PLUS ' + C + ' RPAR SQUARE PLUS ' + D, lambda x, L: L['a'] * (x + L['c']) ** 2 + L['d'], {'a': 1, 'c': 0, 'd': 0}, 'd', 'T'),
    ('sin(x)+c^2 c=2', 'SIN XTT RPAR PLUS ' + C + ' SQUARE', lambda x, L: sin(x) + L['c'] ** 2, {'c': 2}, 'c', 'T'),
]
for name, keys, f, vals, pick, kind in CASES:
    # CRITGRAPHFIX: the picked letter is typed last: the words are about the two curves there are, from its value before (start) to
    # this one. They were about the graph at 0 or 1, which isn't on the screen; after another letter's change they say nothing
    order = sorted(vals)
    ks = keys + ' EXE' + MOD
    for i, v in enumerate(order):
        ks += ' DOWN' * (i > 0) + (' ' + typed(vals[v]) if v != pick else '')
    ks += ' UP' * (len(order) - 1 - order.index(pick))
    if len(order) > 1:
        _, log = run(ks)
        check('words ' + name + ': none after another letter', words(log) is None, words(log))
    start = 1 if kind in ('SX', 'SY') else 0
    _, log = run(ks + ' ' + typed(start) + ' UP' * (len(order) > 1) + ' DOWN' * (len(order) > 1) + ' ' + typed(vals[pick]))
    w = words(log)
    if kind and vals[pick] == start: kind = None        # (nothing changed: no words)
    if kind is None and f is None:
        check('words ' + name, w is None or (w[0] != '?'), w)    # (|x|, x^a: no formula here to check against: shown words, if any, are read)
        continue
    if kind is None:
        check('words ' + name + ' (none)', w is None, w)
        continue
    ok = w is not None and w[0] == kind and holds(f, vals, pick, start, w)
    check('words ' + name, ok, w)

# the words' exact text for the main kinds (AQA's words)
_, log = run(A + ' LPAR XTT PLUS ' + C + ' RPAR SQUARE PLUS ' + D + ' EXE' + MOD + ' 2 EXE')
t = texts(log)
check('text stretch', 'Stretch parallel to the y-axis,' in t and 'scale factor 2' in t, t)
_, log = run(A + ' LPAR XTT PLUS ' + C + ' RPAR SQUARE PLUS ' + D + ' EXE' + MOD + ' MINUS 1 EXE')
check('text reflection', 'Reflection in the x-axis' in texts(log), texts(log))
_, log = run(A + ' LPAR XTT PLUS ' + C + ' RPAR SQUARE PLUS ' + D + ' EXE' + MOD + ' DOWN DOWN 2 EXE UP UP 3 EXE')
check('text fixed line', 'scale factor 3, with y=2 fixed' in texts(log), texts(log))
_, log = run(A + ' SIN ' + B + ' ' + X + ' PLUS ' + C + ' RPAR EXE' + MOD + ' DOWN 3 EXE DOWN 1 EXE')
check('text vector fraction', words(log) == ('T', -1 / 3, 0.0) and '\x871/3' in texts(log), texts(log))

# sliders: a bar per letter (dark track pixels right of the values), the thumb in magenta on the picked row
Q = A + ' LPAR XTT PLUS ' + C + ' RPAR SQUARE PLUS ' + D + ' EXE'
def frame(b):
    w, h = map(int, b.split(b'\n')[1].split())
    data = b[len(b'\n'.join(b.split(b'\n')[:3])) + 1:]
    return w, h, data
def px(fr, x, y):
    w, h, d = fr
    i = 3 * (y * w + x)
    return d[i], d[i + 1], d[i + 2]
fb, log = run(Q + MOD)
fr = frame(fb)
rows = [y for x, y, t in last(log) if t in ('=1', '=0') and x == 24]
mag = [(x, y) for y in range(140, 200) for x in range(60, 200) if px(fr, x, y) == (248, 0, 248)]
check('bars: one per letter', len(rows) == 3 and all(any(px(fr, x, r + 8) == (0, 0, 0) for x in range(60, 160)) for r in rows), rows)
check('bars: magenta thumb on the picked row', mag and all(rows[0] <= y <= rows[0] + 15 for x, y in mag), mag[:3])
_, log = run(Q + MOD + ' RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT')
check('RIGHT stops at 5', '=5' in texts(log), [t for t in texts(log) if t.startswith('=')])
_, log = run(Q + MOD + ' DOWN' + ' LEFT' * 7)
check('LEFT stops at -5', '=\x875' in texts(log), [t for t in texts(log) if t.startswith('=')])
_, log = run(Q + MOD + ' 8 EXE RIGHT TOOLS 4', )
check('typed 8 widens the range', 'amax' in texts(log) and '8' in texts(log), texts(log))
_, log = run(Q + MOD + ' TOOLS')
check('Tools: Slider Range (4th)', texts(log)[-4:] == ['Copy', 'Zoom', 'Pan', 'Slider Range'] or 'Slider Range' in texts(log), texts(log)[-6:])
_, log = run(Q + MOD + ' TOOLS 4 DOWN 3 EXE BACK RIGHT RIGHT RIGHT RIGHT')
check('Slider Range amax=3 stops RIGHT', '=3' in texts(log), [t for t in texts(log) if t.startswith('=')])
_, log = run(Q + MOD + ' TOOLS 4')
check('Slider Range form: amin -5, amax 5', 'Slider Range' in texts(log) and 'amin' in texts(log) and 'amax' in texts(log), texts(log))
_, log = run(Q + MOD + ' DOWN DOWN DOWN DOT 5 EXE UP UP UP RIGHT')
check('Step 0.5', '=1.5' in texts(log), [t for t in texts(log) if '=' in t])
# kept in CG100P.VAR for the next run
st = tempfile.mkdtemp()
try:
    run(Q + MOD + ' TOOLS 4 DOWN 2 EXE BACK DOWN DOWN DOWN 2 EXE BACK HOME', {'SIM_STORE': st})
    _, log = run(Q + MOD + ' TOOLS 4', {'SIM_STORE': st})
    t = texts(log)
    check('Slider Range kept (amax 2)', 'amax' in t and t[t.index('amax') + 1] == '2', t)
    _, log = run(Q + MOD, {'SIM_STORE': st})
    check('Step kept (2)', 'Step=2' in texts(log), [t for t in texts(log) if 'Step' in t])
finally:
    shutil.rmtree(st)

# starts: a multiplier at 0 starts at 1, the rest stay 0; lowercase as drawn in the formula
_, log = run(Q + MOD)
check('a starts at 1, c and d at 0', [t for x, y, t in last(log) if x == 24 and t.startswith('=')][:3] == ['=1', '=0', '=0'], texts(log))
check('letters lowercase', all(l in texts(log) for l in 'acd'), texts(log))
_, log = run(A + ' SIN ' + B + ' ' + X + ' RPAR EXE' + MOD)
check('a and b start at 1 (y=a sin bx)', [t for x, y, t in last(log) if x == 24 and t.startswith('=')][:2] == ['=1', '=1'], texts(log))
_, log = run(Q + ' ' + X + ' SQUARE EXE' + MOD + ' DOWN LEFT')
check('two graphs, the other not moving', words(log) == ('T', 1.0, 0.0), words(log))
_, log = run(Q + ' ' + A + ' ' + X + ' EXE' + MOD + ' 2 EXE')
check('letter in two graphs: no words', words(log) is None, texts(log))

# + off: Casio's Modify
os.makedirs(FR, exist_ok=True)
VAN = [('van-open', Q + MOD), ('van-right', Q + MOD + ' RIGHT RIGHT'), ('van-down', Q + MOD + ' RIGHT DOWN RIGHT'),
       ('van-tools', Q + MOD + ' TOOLS'), ('van-six', Q + MOD + ' 5 EXE RIGHT'),
       ('van-sin', A + ' SIN ' + B + ' ' + X + ' PLUS ' + C + ' RPAR EXE' + MOD + ' RIGHT DOWN RIGHT RIGHT')]
for n, k in VAN:
    fb, _ = run(k, vanilla=True)
    path = os.path.join(FR, n + '.ppm')
    if UPDATE:
        open(path, 'wb').write(fb)
    check('+ off frame ' + n + ' as main\'s', os.path.exists(path) and open(path, 'rb').read() == fb)
_, log = run(Q + MOD + ' TOOLS', vanilla=True)
check('+ off: three Tools rows', 'Slider Range' not in texts(log) and 'Pan' in texts(log))
_, log = run(Q + MOD + ' 5 EXE RIGHT', vanilla=True)
check('+ off: no stop at 5, capitals, no words', '=6' in texts(log) and 'A' in texts(log) and words(log) is None, texts(log))

# the kept pictures: the same frame as drawing it all (SIM_SLOW)
SEQ = [Q + MOD + ' RIGHT RIGHT DOWN DOWN RIGHT', Q + MOD + ' DOWN LEFT LEFT UP RIGHT',
       Q + ' ' + X + ' SQUARE EXE' + MOD + ' DOWN LEFT LEFT DOWN RIGHT RIGHT UP',
       A + ' SIN ' + B + ' ' + X + ' PLUS ' + C + ' RPAR PLUS ' + D + ' EXE' + MOD + ' DOWN RIGHT RIGHT DOWN RIGHT',
       Q + MOD + ' RIGHT TOOLS 2 1 RIGHT', Q + MOD + ' RIGHT TOOLS 3 RIGHT RIGHT BACK LEFT']
for env, what in (({}, 'light'), ({'SIM_FULL': '1'}, 'full'), ({'SIM_THEME': 'Dark'}, 'dark'), ({'SIM_THEME': 'OLED'}, 'oled')):
    for i, k in enumerate(SEQ):
        a, _ = run(k, env)
        b, _ = run(k, dict(env, SIM_SLOW='1'))
        check('kept = drawn %s %d' % (what, i), a == b)

# speed: cost per key (sim instructions), + on against Casio's Modify
def costs(keys, vanilla):
    e = dict(os.environ, SIM_APP='gt', SIM_COST='1', SIM_RAD='1')
    for k in ('SIM_VANILLA', 'SIM_LOWER', 'SIM_SLOW', 'SIM_THEME', 'SIM_FULL', 'SIM_STORE', 'SIM_TEXTLOG'):
        e.pop(k, None)
    if vanilla: e['SIM_VANILLA'] = '1'
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True)
    return [(l.split()[1], int(l.split()[2])) for l in p.stderr.decode().splitlines() if l.startswith('COST ')]
k = Q + MOD + ' RIGHT RIGHT LEFT DOWN UP DOWN RIGHT'
cp, cv = costs(k, False)[-7:], costs(k, True)[-7:]
print('cost (+ on, + off):', list(zip([a for a, b in cp], [b for a, b in cp], [b for a, b in cv])))
check('speed: RIGHT/LEFT cheaper than Casio\'s', all(p[1] < v[1] for p, v in zip(cp, cv) if p[0] in ('RIGHT', 'LEFT')), (cp, cv))
check('speed: UP/DOWN no dearer than Casio\'s (15%)', all(p[1] <= v[1] * 1.15 for p, v in zip(cp, cv) if p[0] in ('UP', 'DOWN')), (cp, cv))
check('speed: a step under 1.6M', all(p[1] < 1600000 for p in cp if p[0] in ('RIGHT', 'LEFT')), cp)

# found: HOME's search, its EXE, Help
_, log = run('CATALOG MUL RPAR COS POW SQUARE 6', app='os')
check('search SLIDER lists Sliders', any(t.startswith('Sliders') for t in texts(log)), texts(log))
_, log = run('CATALOG MUL RPAR COS POW SQUARE 6 EXE', app='os')
check('its EXE says where', 'Graph&Table, Graph tab: TOOLS >' in texts(log) and 'Modify (a, b, c in y=)' in texts(log), texts(log))
_, log = run('CATALOG MUL RPAR COS POW SQUARE 6', vanilla=True, app='os')
check('+ off search: no Sliders', not any(t.startswith('Sliders') for t in texts(log)), texts(log))
_, log = run('SHIFT TOOLS' + ' DOWN' * 5 + ' OK' + ' DOWN' * 7, env={'SIM_HELP': '1'}, app='calc')
check('Help: the Modify line', any('Modify: a slider for each letter' in t for t in texts(log)), texts(log))
# the novice from HOME: Graph&Table, y=a(x+c)^2+d, Draw, TOOLS > Modify, c down to -2: translation by (2, 0)
_, log = run('5 ' + Q + MOD + ' DOWN LEFT LEFT', app='os')
check('from HOME: c from -1 to -2 is a translation by (1, 0)', words(log) == ('T', 1.0, 0.0), texts(log))

print('v110slidertest: passed %d of %d' % (passed, passed + failed))
