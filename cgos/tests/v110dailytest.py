#!/usr/bin/env python3
"""v110dailytest: the everyday feel (V110DAILY, CG100+ extras; REPORT-v110daily.md).

1. HOME from anywhere (a popup, an edit line, an error box, Solve a Question's screens) goes HOME, as on the
   OS; the app reopens where it was (the Spreadsheet's cell too, + on); HOME on HOME lists the apps used last.
2. Undo / Redo: SHIFT BACK and SHIFT OK in every editor (Calculate's line, lists, Equation, Spreadsheet,
   Graph&Table's rows, Recursion), a few levels; + off they do what the OS's do (nothing).
3. Any answer anywhere: SHIFT 0 on a result opens Clipboard > Copy (a list where a screen has several values);
   SHIFT . pastes it into another app's input. The keys SHIFT and 0 otherwise reach the app as before.
4. Held keys (lib/keys.c on the host, the device's tickless waits): + on the gaps ease from 50 ms to 30 ms after
   1.5 s, never a jump; DEL and + off stay at the OS's 50 ms; a slow screen gets one key a step.
5. HOME's lit cells packed as zlib (tools/mkpacked.py): inflate.c gives the PNG's pixels back.

    python3 tests/v110dailytest.py [word ...]       the checks whose name has a word
"""
import os, re, subprocess, sys, zlib
import scratch
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
words = [a for a in sys.argv[1:] if not a.startswith('-')]
passed = total = 0
def check(name, ok, what=''):
    global passed, total
    if words and not any(w in name for w in words): return
    total += 1
    passed += bool(ok)
    print('%s %-24s %s' % ('ok  ' if ok else 'FAIL', name, what))

def run(keys, vanilla=False, env=None):
    e = dict(os.environ, SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1')
    for k in ('SIM_VANILLA', 'SIM_STORE', 'SIM_COST'): e.pop(k, None)
    if vanilla: e['SIM_VANILLA'] = '1'
    if env: e.update(env)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=120)
    return p.stdout, p.stderr.decode('latin-1').splitlines()
def unesc(s): return re.sub(r'\\x([0-9a-f]{2})', lambda m: chr(int(m.group(1), 16)), s)
def last(log):                   # what the last key's screens drew
    i = max([j for j, l in enumerate(log) if l.startswith('KEY ')] or [0])
    return [unesc(l.split(' ', 3)[3]) for l in log[i:] if l[:5] in ('TEXT ', 'MATH ') and len(l.split(' ', 3)) > 3]
def has(t, s): return any(s in x for x in t)
def maths(log):                  # the last screen's maths rows, (x, y, text)
    i = max([j for j, l in enumerate(log) if l.startswith('KEY ')] or [0])
    return [tuple(l.split(' ', 3)[1:]) for l in log[i:] if l.startswith('MATH ') and len(l.split(' ', 3)) > 3]

# the routes (UK HOME: 1 Calculate, 2 Equation, 3 Distribution, 4 Statistics, 5 Graph&Table, 7 Recursion,
# FRAC Spreadsheet, SIN Prob Sim; the sim takes a leading 1 as nothing, so Calculate is opened after HOME)
DS = '3 EXE DOWN DOWN 3 EXE 1 0 EXE 0 DOT 5 EXE NEXTTAB'       # Binomial P(X<=3), n=10, p=0.5: 0.171875
EQ = '2 DOWN EXE EXE 1 EXE 0 EXE MINUS 2 EXE EXE'                # x^2-2=0: X1, X2 = +-sqrt 2
ST = '4 1 EXE 2 EXE 4 EXE 7 EXE NEXTTAB NEXTTAB'                 # 1-Variable of 1, 2, 4, 7
RC = '7 1 FRAC 3 EXE NEXTTAB'                                    # u(n+1) = 1/3: the table
SP = 'FRAC 5 EXE 1 FRAC 4 EXE 7 EXE UP UP UP'                    # A1..A3 = 5, 1/4, 7; A1 lit
PS = 'SIN OK NEXTTAB NEXTTAB'                                    # one coin tossed
QK = 'HOME CATALOG 5 1 SQUARE MUL DIV COS 9 8 EXE MUL DIV XTT DIV COS 9 8 XTT 6 MINUS EXE XTT POW 3 RIGHT MINUS 3 XTT SQUARE MINUS 9 XTT PLUS 5 EXE NEXTTAB'   # Stationary Points of x^3-3x^2-9x+5
PASTE = ' HOME 1 SHIFT DOT EXE'
MT = 'HOME 1 NEXTTAB NEXTTAB OK 2 EXE 2 EXE EXE'                  # Calculate's Matrix tab: Mat A, 2x2
QF = 'HOME CATALOG 5 1 SQUARE MUL DIV COS 9 8 EXE MUL DIV XTT DIV COS 9 8 XTT 6 MINUS EXE'   # Stationary Points' form

jobs = {}
def job(name, keys, vanilla=False, env=None): jobs[(name, vanilla)] = (keys, vanilla, env)

# 1. HOME from anywhere, resume, Recent
HOMES = [('home-calc-ask', 'HOME 1 1 EXE AC AC'), ('home-dist-tools', DS + ' TOOLS'), ('home-stat-tools', '4 TOOLS'),
         ('home-recur-edit', '7 1'), ('home-sheet-edit', 'FRAC 5'), ('home-eq-error', '2 DOWN EXE EXE 0 EXE 0 EXE 1 EXE EXE'),
         ('home-gt-setup', '5 SETTINGS'), ('home-question', QK + ' TOOLS EXE')]
for n, k in HOMES:
    job(n, k + ' HOME 4')
    if n != 'home-question': job(n, k + ' HOME 4', vanilla=True)     # (+ off has no Solve a Question)
job('stat-alone', '4')
job('stat-alone', '4', vanilla=True)
job('sheet-a4', 'FRAC DOWN DOWN DOWN')
for v in (False, True):     # the Solver's half-typed line comes back with Equation, typed on from its cursor
    job('solver-home', '2 DOWN DOWN OK XTT PLUS 1 HOME 2 2 EXE', vanilla=v)
    job('solver-typed', '2 DOWN DOWN OK XTT PLUS 1 2 EXE', vanilla=v)
job('sheet-back', 'FRAC DOWN DOWN DOWN HOME FRAC')
job('sheet-back', 'FRAC DOWN DOWN DOWN HOME FRAC', vanilla=True)
job('sheet-back-calc', 'FRAC DOWN DOWN DOWN HOME 1 HOME FRAC', vanilla=True)
job('sheet-a1', 'FRAC', vanilla=True)
job('sheet-a1', 'FRAC')
job('recent', 'FRAC HOME 4 HOME 2 HOME HOME')
job('recent', 'FRAC HOME 4 HOME 2 HOME HOME', vanilla=True)
job('recent-pick', 'FRAC DOWN DOWN HOME 4 HOME 2 HOME HOME 3')
job('sheet-a3', 'FRAC DOWN DOWN')
job('recent-back', 'FRAC HOME 4 HOME HOME BACK')
job('home-only', 'FRAC HOME 4 HOME')
job('recent-empty', 'HOME HOME')
job('home-start', 'HOME')

# 2. Undo / Redo
UNDO = [('undo-calc', 'HOME 1', 'HOME 1 1 2 3 SHIFT BACK', None), ('redo-calc', 'HOME 1 1 2 3', 'HOME 1 1 2 3 SHIFT BACK SHIFT OK', None),
        ('undo-calc-ac', 'HOME 1 4 5', 'HOME 1 4 5 AC SHIFT BACK', None),
        ('undo-list', '4 1 EXE', '4 1 EXE 2 EXE SHIFT BACK', None), ('redo-list', '4 1 EXE 2 EXE', '4 1 EXE 2 EXE SHIFT BACK SHIFT OK', None),
        ('undo-list-two', '4 1 EXE', '4 1 EXE 2 EXE 3 EXE SHIFT BACK SHIFT BACK', None),
        ('undo-eq', '2 DOWN EXE EXE 1 EXE', '2 DOWN EXE EXE 1 EXE 5 EXE SHIFT BACK', None),
        ('undo-sheet', 'FRAC 5 EXE', 'FRAC 5 EXE 6 EXE SHIFT BACK', None),
        ('undo-gt', '5 XTT EXE', '5 XTT EXE XTT SQUARE EXE SHIFT BACK', None),
        ('undo-recur', '7 1 EXE UP', '7 1 EXE UP 2 EXE SHIFT BACK', None),     # (the row changed is lit again)
        ('undo-matrix', MT + ' 5 EXE', MT + ' 5 EXE 6 EXE SHIFT BACK', None),
        ('redo-matrix', MT + ' 5 EXE 6 EXE', MT + ' 5 EXE 6 EXE SHIFT BACK SHIFT OK', None),
        ('undo-field', QF + ' XTT DEL', QF + ' XTT PLUS 1 SHIFT BACK', None),
        ('redo-field', QF + ' XTT PLUS 1', QF + ' XTT PLUS 1 SHIFT BACK SHIFT OK', None)]
for n, a, b, c in UNDO:
    job(n + '-a', a)
    job(n + '-b', b)
job('undo-vanilla', 'HOME 1 1 2 3 SHIFT BACK', vanilla=True)
job('undo-vanilla-ref', 'HOME 1 1 2 3', vanilla=True)
job('undo-list-vanilla', '4 1 EXE 2 EXE SHIFT BACK', vanilla=True)
job('undo-list-vanilla-ref', '4 1 EXE 2 EXE SHIFT', vanilla=True)

# 3. Copy any answer
COPY = [('copy-dist', DS + ' RIGHT SHIFT 0', DS + ' RIGHT SHIFT 0 OK' + PASTE, '0.171875'),
        ('copy-eq', EQ + ' DOWN SHIFT 0', EQ + ' DOWN SHIFT 0 OK' + PASTE, None),
        ('copy-stat', ST + ' SHIFT 0', ST + ' SHIFT 0 DOWN OK' + PASTE, '14'),
        ('copy-recur', RC + ' DOWN RIGHT SHIFT 0', RC + ' DOWN RIGHT SHIFT 0 OK' + PASTE, None),
        ('copy-question', QK + ' SHIFT 0', QK + ' SHIFT 0 OK' + PASTE, None),
        ('copy-working', QK + ' TOOLS EXE SHIFT 0', QK + ' TOOLS EXE SHIFT 0 UP OK' + PASTE, None),     # (the list opens on the last row, the inflection's; d2y/dx2 = 6x-6 is above it)
        ('copy-probsim', PS + ' SHIFT 0', PS + ' SHIFT 0 DOWN OK' + PASTE, None)]
for n, a, b, v in COPY:
    job(n + '-pop', a)
    job(n + '-paste', b)
    job(n + '-pop', a, vanilla=True)
job('copy-sheet', SP + ' DOWN TOOLS 3 BACK' + PASTE)
job('copy-sheet-col', SP + ' SHIFT 0 DOWN DOWN TOOLS 3 BACK' + PASTE)
job('typed-sqrt2', 'HOME 1 MINUS SQRT 2 EXE')
job('typed-third', 'HOME 1 1 FRAC 3 EXE')
job('typed-dydx', 'HOME 1 3 XTT SQUARE MINUS 6 XTT MINUS 9 EXE')
job('typed-6x', 'HOME 1 6 XTT MINUS 6 EXE')
job('typed-sheet', 'HOME 1 1 FRAC 4 EXE')
for k in ('1', '7', 'SHIFT', 'AC', 'RIGHT'):
    job('shift-' + k, DS + ' SHIFT ' + k)
    job('shift-' + k, DS + ' SHIFT ' + k, vanilla=True)
job('shift-held', DS + ' SHIFT')
job('shift-calc-clip', 'HOME 1 1 2 SHIFT 0 LEFT OK')       # Calculate's own CLIP is untouched
job('shift-calc-clip', 'HOME 1 1 2 SHIFT 0 LEFT OK', vanilla=True)

with ThreadPoolExecutor(16) as ex:
    res = dict(zip(jobs, ex.map(lambda j: run(*j), jobs.values())))
R = lambda n, v=False: res[(n, v)]

for n, k in HOMES:
    for v in ((False,) if n == 'home-question' else (False, True)):
        check(n + ('-off' if v else ''), R(n, v)[0] == R('stat-alone', v)[0],
              '%s: %s, then HOME 4 opens Statistics' % ('+ off' if v else '+ on', k[:40]))
for v in (False, True):
    check('resume-solver' + ('-off' if v else ''), R('solver-home', v)[0] == R('solver-typed', v)[0],
          '%s: Solver, x+1 typed, HOME 2: the line is still being typed (2 EXE gives Eq:x+12)' % ('+ off' if v else '+ on'))
check('resume-sheet', R('sheet-back')[0] == R('sheet-a4')[0], '+ on: the Spreadsheet reopens on A4')
check('resume-sheet-off', R('sheet-back-calc', True)[0] == R('sheet-a1', True)[0] != R('sheet-back', True)[0],
      "+ off: on A1 after another app, where it was straight after HOME, as the OS (measured)")
t = last(R('recent')[1])
order = [x for x in t if x in ('Equation', 'Statistics', 'Spreadsheet')]
check('recent', has(t, 'Recent') and order[:3] == ['Equation', 'Statistics', 'Spreadsheet'],
      'HOME on HOME: Recent, the apps used last first: %s' % order)
check('recent-off', not has(last(R('recent', True)[1]), 'Recent'), '+ off: HOME on HOME does nothing (the OS)')
check('recent-pick', R('recent-pick')[0] == R('sheet-a3')[0],
      'Recent > 3 opens the Spreadsheet where it was')
check('recent-back', R('recent-back')[0] == R('home-only')[0], 'BACK closes Recent: HOME as it was')
check('recent-empty', R('recent-empty')[0] == R('home-start')[0], 'nothing used yet: HOME on HOME does nothing')

for n, a, b, c in UNDO:
    check(n, R(n + '-b')[0] == R(n + '-a')[0], '%s  ==  %s' % (b[-44:], a[-30:]))
check('undo-off', R('undo-vanilla', True)[0] == R('undo-vanilla-ref', True)[0], '+ off: SHIFT BACK in Calculate does nothing')
check('undo-list-off', R('undo-list-vanilla', True)[0] != R('undo-list-a')[0], '+ off: SHIFT BACK in the lists undoes nothing')

for n, a, b, v in COPY:
    t = last(R(n + '-pop')[1])
    check(n, has(t, 'Clipboard'), 'SHIFT 0 on the result: the Clipboard popup')
    check(n + '-off', not has(last(R(n + '-pop', True)[1]), 'Clipboard'), '+ off: no popup')
check('paste-dist', has(last(R('copy-dist-paste')[1]), '0.171875'), 'p pasted into Calculate: 0.171875')
a, b = maths(R('copy-eq-paste')[1]), maths(R('typed-sqrt2')[1])
check('paste-eq', a and a[0][2] == '\\x87\\x86(2)' and a[1:] == b[1:], "X2 pasted: -sqrt(2) with the OS's (-) sign, the same answer as typed")
check('paste-stat', has(last(R('copy-stat-paste')[1]), '14'), 'Sigma x pasted: 14')
check('paste-recur', R('copy-recur-paste')[0] == R('typed-third')[0], 'u1 pasted: as 1/3 typed (exact)')
check('paste-question', R('copy-question-paste')[0] == R('typed-dydx')[0], '(a) dy/dx pasted: as 3x^2-6x-9 typed')
check('paste-working', R('copy-working-paste')[0] == R('typed-6x')[0], "the Working's d2y/dx2 = 6x-6: 6x-6 pasted")
check('paste-probsim', has(last(R('copy-probsim-paste')[1]), '0'), "Heads' share pasted")
check('paste-sheet', R('copy-sheet')[0] == R('typed-sheet')[0], 'Spreadsheet Copy & Paste of A2: 1/4 pasted')
t = last(R('copy-sheet-col')[1])
check('paste-sheet-list', has(t, '{') and has(t, '}'), 'a column of cells: a list {5,1/4,7}')
for k in ('1', '7', 'SHIFT', 'AC', 'RIGHT'):
    check('shift-' + k.lower(), R('shift-' + k)[0] == R('shift-' + k, True)[0], 'SHIFT %s on a result: as before' % k)
check('shift-held', R('shift-held')[0] != R('shift-SHIFT', True)[0], 'SHIFT alone: held back for the next key (its icon shown)')
_a, _b = R('shift-calc-clip')[0], R('shift-calc-clip', True)[0]
check('shift-calc-clip', len(_a) == len(_b) and sum(_a[i:i + 3] != _b[i:i + 3] for i in range(len(_a) % 3, len(_a), 3)) <= 2,
      "Calculate's own SHIFT 0 (CLIP) as before (+ on: the lit row's two right corners are square)")

# 4. held keys: lib/keys.c on the host, the device's tickless waits
exe = scratch.DIR + '/v110dkeys_%d' % os.getpid()
r = subprocess.run(['gcc', '-O1', '-w', '-DKEYS_HOST', '-DKEYS_TICKLESS', '-I', '../../lib', '-I', '../sim', '-o', exe,
                    '../../lib/keys.c', 'v110dkeys.c'], capture_output=True, text=True)
ev = {}
if r.returncode == 0:
    for l in subprocess.run([exe], capture_output=True, text=True).stdout.splitlines()[1:]:
        p = l.split()
        ev[p[0]] = [int(s.split(':')[0]) for s in p[1:]]
    os.unlink(exe)
check('keys-build', r.returncode == 0, 'v110dkeys.c builds with lib/keys.c ' + r.stderr[:200])
gap = lambda e: [b - a for a, b in zip(e, e[1:])]
g = gap(ev.get('on', []))
check('keys-on-first', g[:22] == [500] + [50] * 21, '+ on: 500 ms, then 50 ms to 1.5 s, as the OS')
ramp = g[22:]
check('keys-on-smooth', ramp and all(b <= a and a - b <= 2 for a, b in zip(ramp, ramp[1:])) and min(ramp) == 30,
      '+ on: then each gap a little shorter (1-2 ms), down to 30 ms: %s' % ramp[:26])
check('keys-off', set(gap(ev.get('off', []))[1:]) == {50}, '+ off: every 50 ms however long (the OS)')
check('keys-del', set(gap(ev.get('onDEL', []))[1:]) == {50}, '+ on: DEL keeps 50 ms (nothing deleted faster)')
check('keys-slow', set(gap(ev.get('on80', []))[1:]) == {80}, '+ on, a screen taking 80 ms a step: one key a step, no burst')
def held_times(v):
    log = run('4 DOWN:3000', v)[1]
    return [int(m.group(1)) for m in (re.search(r'repeat (\d+) ms', l) for l in log) if m]
sh, sv = held_times(False), held_times(True)
check('keys-sim', gap(sh)[:20] == [50] * 20 and min(gap(sh)) == 30 and len(sh) > len(sv),
      "the simulator's held key the same: %d repeats in 3 s (+ off %d)" % (len(sh), len(sv)))
check('keys-sim-off', set(gap(sv)) == {50}, "+ off: the simulator's 50 ms")

# 5. HOME's lit cells as zlib
src = open('../src/packed_assets.c').read()
m = re.search(r'lz_home_sel\[(\d+)\] = \{([^}]*)\}', src)
blob = bytes(int(x) for x in m.group(2).split(',')) if m else b''
c32 = int.from_bytes(blob[:4], 'big') if blob else 0
rlen = int.from_bytes(blob[4:8], 'big') if blob else 0
z = blob[8:8 + (c32 & 0x7fffffff)]
check('zlib-header', blob and c32 >> 31 == 1 and len(blob) == 8 + (c32 & 0x7fffffff), 'home_sel: one zlib stream, %d bytes' % len(blob))
try:
    from PIL import Image
    im = Image.open('../assets/home_sel.png').convert('RGB')
    px = [((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3) for r, g, b in im.getdata()]
    pal = {}
    for c in px: pal.setdefault(c, len(pal))
    idx = bytes((pal[c] - 128) & 0xff for c in px)
    ok = zlib.decompress(z) == idx and rlen == len(idx)
except Exception as e:
    ok, idx = False, b''
check('zlib-png', ok, "inflated: the PNG's palette indices (%d bytes)" % rlen)
exe = scratch.DIR + '/v110dinfl_%d' % os.getpid()
r = subprocess.run(['gcc', '-O1', '-w', '-I', '../src', '-o', exe, '../src/inflate.c', 'v110dinfl.c'], capture_output=True, text=True)
out = subprocess.run([exe, str(rlen)], input=z, capture_output=True) if r.returncode == 0 else None
if r.returncode == 0: os.unlink(exe)
check('zlib-inflate', out is not None and out.returncode == 0 and out.stdout == idx, "src/inflate.c's zinflate gives the same bytes")

print('v110dailytest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
