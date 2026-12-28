#!/usr/bin/env python3
"""v1smalltest: the small 1.0.0 items (REPORT-v1small.md), replayed from HOME as a novice would.

  poly   Equation > Polynomial: a repeated root is said in words under the table, as Sayer asked
         ("x = 2 (repeated, x2)"): exact or decimal as the value below it (FORMAT), double and
         triple roots, surds, fractions, complex pairs; nothing when no root repeats (nor for two
         roots that are only close), nothing with CG100+'s extras off (Casio's screen as it was).
  ac     AC then a digit at once (the device note of 8 Dec): on a typed line AC clears it and the
         digit types; on an empty line after a result AC is Casio's own "Delete All?" (OK lit), so
         the digit answers it, exactly as the real OS 02.20 does (emulator frames, v1small_ref/);
         lib/keys.c (v1smallkeys.c) loses no key at a 150 ms pace or faster; AC's step costs what
         a digit's does.
  lower  Lowercase Letters is on for a fresh CG100+ in Graph&Table and the Equation Solver.
  crash  the night runs' four crashes (10 Dec), under AddressSanitizer: Graph&Table Linear
         Equation's Syntax ERROR, the Formula Solver's "First terms=" row (Dark), a tall nest in
         Equation's editor, the power-off picture in Full Screen.
  basen  Base-N's answers wrap by their measured width (they were cut at 36 characters).

    tests/v1smalltest.py [word ...]       only the checks whose name has a word
"""
import os, re, subprocess, sys, tempfile, concurrent.futures
import scratch
from conform import strip_keep          # V101FIX: the lists' right-hand strips are not compared
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('V1SMALL_SIM', '../sim/build/sim')
words = [a for a in sys.argv[1:] if not a.startswith('-')]
passed = total = 0

def want(name):
    return not words or any(w in name for w in words)

def check(name, ok, what):
    global passed, total
    if not want(name): return
    total += 1
    passed += bool(ok)
    print('%s %-24s %s' % ('ok  ' if ok else 'FAIL', name, what))

def sim(keys, sim=None, **env):
    e = dict(os.environ)
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_DEG', 'SIM_APP', 'SIM_LOWER', 'SIM_STORE', 'SIM_THEME', 'SIM_FULL'): e.pop(k, None)
    e.update({'SIM_APP': 'os', 'SIM_TEXTLOG': '1', 'SIM_MATHLOG': '1'})
    e.update({k: str(v) for k, v in env.items()})
    p = subprocess.run([sim or SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    return p.returncode, p.stdout, p.stderr.decode('latin-1')

def last(err):
    return err[err.rfind('\nKEY '):] if '\nKEY ' in err else err

# --- poly ----------------------------------------------------------------------------------
P2 = 'HOME 2 DOWN OK OK '                   # Equation > Polynomial > degree 2, the Editor
P3 = 'HOME 2 DOWN OK DOWN OK '
P4 = 'HOME 2 DOWN OK DOWN DOWN OK '
def coefs(*cs):
    out = []
    for c in cs:
        c = str(c)
        out += (['MINUS'] if c.startswith('-') else []) + [{'.': 'DOT'}.get(ch, ch) for ch in c.lstrip('-')] + ['EXE']
    return ' '.join(out) + ' EXE'           # the last EXE solves
A_BI = 'HOME 2 SETTINGS DOWN OK DOWN OK BACK '[:-1]  # Settings > Complex Mode > a+bi

def said(err):
    """the repeated-root line on the last screen: (x=..., (repeated, xN)) or None"""
    s = last(err)
    m = re.findall(r'^MATH -?\d+ -?\d+ (\\x90=.*)$', s, re.M)
    t = re.findall(r'^TEXT -?\d+ -?\d+ \(repeated, \\xa9(\d)\)$', s, re.M)
    return (m[-1] if m else None, t[-1] if t else None)

POLY = [
    # name, keys, (x= as logged, multiplicity) or None
    ('poly-double', P2 + coefs(1, -4, 4), ('\\x90=2', '2')),
    ('poly-double-frac', P2 + coefs(4, -12, 9), ('\\x90=(3)\\xb9(2)', '2')),
    ('poly-double-frac-decimal', P2 + coefs(4, -12, 9) + ' FORMAT', ('\\x90=1.5', '2')),
    ('poly-triple', P3 + coefs(1, -6, 12, -8), ('\\x90=2', '3')),
    ('poly-triple-decimal', P3 + coefs(8, -36, 54, -27) + ' FORMAT', ('\\x90=1.5', '3')),
    ('poly-triple-exact', P3 + coefs(8, -36, 54, -27), ('\\x90=(3)\\xb9(2)', '3')),
    ('poly-triple-in-quartic', P4 + coefs(1, -1, -3, 5, -2), ('\\x90=1', '3')),
    ('poly-triple-lit-other', P4 + coefs(1, -1, -3, 5, -2) + ' DOWN', ('\\x90=1', '3')),     # X2=-2 lit: the repeated one is still said
    ('poly-double-and-single', P3 + coefs(1, 0, -3, 2), ('\\x90=1', '2')),
    ('poly-surd-double', P4 + coefs(1, 0, -4, 0, 4), ('\\x90=\\x86(2)', '2')),
    ('poly-surd-double-2nd', P4 + coefs(1, 0, -4, 0, 4) + ' DOWN', ('\\x90=\\x87\\x86(2)', '2')),
    ('poly-surd-decimal', P4 + coefs(1, 0, -4, 0, 4) + ' FORMAT', ('\\x90=1.414213562', '2')),
    # (P4[7:]: in Equation already; its 2 there opens the second row)
    ('poly-complex-double', A_BI + ' ' + P4[7:] + coefs(1, 4, 14, 20, 25), ('\\x90=\\x871+2\\x7fP', '2')),
    ('poly-complex-double-2nd', A_BI + ' ' + P4[7:] + coefs(1, 4, 14, 20, 25) + ' DOWN', ('\\x90=\\x871-2\\x7fP', '2')),
    ('poly-complex-i-double', A_BI + ' ' + P4[7:] + coefs(1, 0, 2, 0, 1), ('\\x90=\\x7fP', '2')),
    ('poly-complex-real-mode', P4 + coefs(1, 4, 14, 20, 25), None),      # Real: No Real Roots, nothing said
    ('poly-distinct', P2 + coefs(1, -5, 6), None),
    ('poly-near-not-repeated', P2 + coefs(1, -2, '0.9999999999'), None),
    ('poly-near-cubic', P3 + coefs(1, -3, 3, '-0.999999999'), None),
]
for name, keys, exp in POLY:
    if not want(name): continue
    rc, out, err = sim(keys)
    got = said(err)
    ok = rc == 0 and (got == exp if exp else got == (None, None))
    check(name, ok, 'said %s, want %s' % (got, exp))
if want('poly-magenta'):
    # Casio's own magenta x2 is still drawn beside the cell
    rc, out, err = sim(P2 + coefs(1, -4, 4))
    check('poly-magenta', re.search(r'^TEXT -?\d+ -?\d+ \\xa9$', last(err), re.M) is not None, "Casio's x2 mark kept")
if want('poly-vanilla'):
    for keys in (P2 + coefs(1, -4, 4), P4 + coefs(1, 0, -4, 0, 4)):
        rc, out, err = sim(keys, SIM_VANILLA=1)
        check('poly-vanilla', said(err) == (None, None) and 'repeated' not in err, 'extras off: no line (%s)' % keys[-30:])

# --- ac --------------------------------------------------------------------------------------
def input_line(err):
    s = last(err)
    m = re.findall(r'^MATH -?\d+ (\d+) (.*)$', s, re.M)
    return [t for y, t in m if int(y) < 40]
if want('ac'):
    rc, out, err = sim('HOME 1 1 PLUS 2 AC 1 DIV LPAR XTT PLUS 1 RPAR')
    line = input_line(err)
    check('ac-typed-line', rc == 0 and line and line[-1].startswith('1\\xb9('), 'AC on 1+2, then 1/(x+1) at once: %s' % line[-1:])
    rc, out, err = sim('HOME 1 2 EXE 3 AC 1 DIV LPAR XTT PLUS 1 RPAR')
    ms = re.findall(r'^MATH -?\d+ -?\d+ (.*)$', last(err), re.M)
    check('ac-after-result-typed', rc == 0 and '1\\xb9(\\x90+1)' in ms and '2' in ms, 'after a result, 3 typed, AC, 1/(x+1): the line %s, the history kept' % ms)

def pixels(ppm):
    m = re.match(rb'P6\n(\d+) (\d+)\n255\n', ppm)
    return int(m.group(1)), int(m.group(2)), ppm[m.end():]
def far(ppm, png, skip=None):
    """pixels further apart than the emulator's colour rounding (skip: x range of the blinking cursor)"""
    from PIL import Image
    w, h, d = pixels(ppm)
    im = Image.open(png).convert('RGB')
    if im.size != (w, h): return 10 ** 6
    ref = im.tobytes()
    n = 0
    for i in strip_keep(len(d)):
        x = (i // 3) % w
        if skip and skip[0] <= x <= skip[1]: continue
        if abs(d[i] - ref[i]) + abs(d[i + 1] - ref[i + 1]) + abs(d[i + 2] - ref[i + 2]) > 48: n += 1
    return n
if want('ac-os'):
    # the real OS 02.20 (emulator, Rad): AC on an empty line after a result asks Delete All? with OK
    # lit; 1 answers it and the rest types: the device's "AC 1 / (x+1)" arriving as "/(x+1)"
    rc, out, err = sim('HOME 1 2 EXE AC', SIM_VANILLA=1, SIM_RAD=1)
    n = far(out, 'v1small_ref/ac-empty-line-delete-all.png')
    check('ac-os-dialog', n == 0, 'HOME 1 2 EXE AC: Delete All? as the OS, %d pixels off' % n)
    rc, out, err = sim('HOME 1 2 EXE AC 1 DIV LPAR XTT PLUS 1 RPAR', SIM_VANILLA=1, SIM_RAD=1)
    n = far(out, 'v1small_ref/ac-then-1-div.png', skip=(100, 115))
    check('ac-os-then-1', n == 0, '... 1 / ( x + 1 ): history gone, line /(x+1), as the OS: %d pixels off' % n)
    rc, out, err = sim('HOME 1 2 EXE AC 1 DIV LPAR XTT PLUS 1 RPAR')
    line = input_line(err)
    check('ac-extras-same', line and line[-1].startswith('\\xb9('), 'with the extras on the same (Casio\'s key): %s' % line[-1:])
if want('ac-keys'):
    exe = os.path.join(tempfile.mkdtemp(prefix='v1k'), 'v1smallkeys')
    r = subprocess.run(['gcc', '-O1', '-w', '-DKEYS_HOST', '-I', '../../lib', '-I', '../sim', '-o', exe,
                        '../../lib/keys.c', 'v1smallkeys.c'], capture_output=True, text=True)
    check('ac-keys-build', r.returncode == 0, 'v1smallkeys.c builds ' + r.stderr[:200])
    if r.returncode == 0:
        out = subprocess.run([exe], capture_output=True, text=True).stdout
        codes = dict(kv.split('=') for kv in out.split('\n')[0].split()[1:])
        runs = {l.split()[0]: [int(t.split(':')[1]) for t in l.split()[1:]] for l in out.split('\n')[1:] if l.strip()}
        AC, ONE, DIV = int(codes['AC']), int(codes['1']), int(codes['DIV'])
        check('ac-keys-150ms', runs.get('ac150') == [AC, ONE, DIV], 'AC 1 / at 150 ms a key: %s' % runs.get('ac150'))
        check('ac-keys-80ms', runs.get('ac80') == [AC, ONE, DIV], 'AC 1 / at 70 ms a key: %s' % runs.get('ac80'))
        check('ac-keys-rollover', runs.get('acroll') == [AC, ONE], '1 pressed before AC is let go: %s' % runs.get('acroll'))
        check('ac-keys-dialog', runs.get('acdialog') == [AC, ONE], 'AC opening Delete All? (60 ms): %s' % runs.get('acdialog'))
        check('ac-keys-busy-rule', runs.get('acbusy') == [AC], 'a tap wholly inside a 300 ms step is not replayed (INP1): %s' % runs.get('acbusy'))
if want('ac-cost'):
    # AC's step costs what a digit's does (instructions, SIM_COST): no stall after it to lose a key in
    for keys, what in (('HOME 1 1 PLUS 2 AC 1', 'AC on a typed line'), ('HOME 1 1 PLUS 2 EXE AC 1', 'AC opening Delete All?')):
        rc, out, err = sim(keys, SIM_COST=1)
        cost = [(l.split()[1], int(l.split()[2])) for l in err.split('\n') if l.startswith('COST ')]
        ac = [c for k, c in cost if k == 'AC']
        check('ac-cost', ac and ac[-1] < 3000000, '%s: %s instructions (a digit about 0.87M)' % (what, ac))

# --- lower -----------------------------------------------------------------------------------
if want('lower'):
    rc, out, err = sim('HOME 5 ALPHA FRAC XTT SQUARE PLUS ALPHA SQRT')
    check('lower-gt-default', re.search(r'^SHOWN .*b\\x90.*c', last(err), re.M) is not None, 'fresh CG100+: Graph&Table y1 shows bx^2+c')
    rc, out, err = sim('HOME 2 DOWN DOWN OK ALPHA FRAC XTT PLUS ALPHA SQRT')
    check('lower-solver-default', re.search(r'^SHOWN .*b\\x90\+c', last(err), re.M) is not None, 'fresh CG100+: Solver Eq: bx+c')

# --- crash (AddressSanitizer build) ------------------------------------------------------------
def asan_sim():
    """the crash hunt's simulator (V210GHFAST: this suite made one of its own, the same but for the record of the code reached)"""
    import crashhunt
    try: crashhunt.build()
    except subprocess.CalledProcessError: return None
    return crashhunt.SIM
CRASH = [
    ('crash-gt-linear', 'TOOLS 2 EXE MUL OK', dict(SIM_VANILLA=1, SIM_APP='gt'), 'Syntax ERROR'),
    ('crash-formula-first-terms', 'TOOLS 3 EXE', dict(SIM_THEME='Dark', SIM_APP='equation'), None),
    ('crash-eq-tall-nest', 'EXE RIGHT RPAR 6 LPAR SHIFT FRAC 9 FRAC DIV FRAC FRAC DIV FRAC LPAR 1 PLUS FRAC TAN FRAC 0 PLUS 0 PLUS FRAC',
     dict(SIM_VANILLA=1, SIM_APP='equation'), None),
    ('crash-poweroff-fullscreen', 'SHIFT AC', dict(SIM_FULL=1, SIM_APP='db'), None),
]
if any(want(c[0]) for c in CRASH):
    exe = asan_sim()
    check('crash-asan-build', exe is not None, 'the simulator builds with -fsanitize=address,undefined')
    for name, keys, env, text in CRASH:
        if not exe or not want(name): continue
        rc, out, err = sim(keys, sim=exe, ASAN_OPTIONS='detect_leaks=0', **env)
        bad = [l for l in err.split('\n') if 'runtime error' in l or 'ERROR: AddressSanitizer' in l]
        ok = rc == 0 and not bad and (text is None or text in err)
        check(name, ok, 'exit %d %s' % (rc, bad[:1] or (text or 'clean')))

# --- basen -----------------------------------------------------------------------------------
BN = [
    ('0;-2147483648;0;32;0', ['-2147483648 = 1000 0000 0000 0000 0000 0000 0000 0000', 'Hex: 80000000']),
    ('0;-1;0;32;0', ['-1 = 1111 1111 1111 1111 1111 1111 1111 1111', 'Hex: FFFFFFFF']),
    ('0;FFFFFFFF;2;32;1', ['FFFFFFFF hex = 4294967295', 'Binary: 1111 1111 1111 1111 1111 1111 1111 1111']),
    ('1;1111111111111111;2;1111111111111111;0;', ['A \xa9 B = 11111111111111100000000000000001 (4294836225)']),
    ('2;1;;;0.1;16;8', ['Mantissa 0.110011001100110', 'Exponent 11111101']),
]
for spec, answers in BN:
    name = 'basen-wrap-' + spec.split(';')[0] + '-' + str(BN.index((spec, answers)))
    if not want(name): continue
    e = dict(os.environ, SIM_APP='basen', SIM_BNTOOL=spec, SIM_TEXTW='1')
    r = subprocess.run([SIM, 'SQUARE'], capture_output=True, env=e, timeout=30)
    lines = r.stderr.decode('latin-1').split('\n')
    widths = [tuple(map(int, l.split()[1:])) for l in lines if l.startswith('W ')]
    joined = []
    for l in lines:
        if l[:1] == '=' and len(l) > 2:
            if l[1] == '+' and joined: joined[-1] += l[2:].strip() if joined[-1][-1:].isalnum() and l[2:].strip()[:1].isalnum() and ' ' not in joined[-1][-12:] else ' ' + l[2:].strip()
            else: joined.append(l[2:].strip())
    fits = widths and all(w <= lim for w, lim in widths)
    miss = [a for a in answers if not any(' '.join(a.split()) == ' '.join(j.split()) or a.replace(' ', '') == j.replace(' ', '') for j in joined)]
    check(name, fits and not miss, 'widest %s of %s; missing %s' % (max(w for w, _ in widths) if widths else None, widths[0][1] if widths else None, miss))

print('v1smalltest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
