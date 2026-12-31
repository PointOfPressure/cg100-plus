#!/usr/bin/env python3
"""V200CATBACK: a key that types, held down, goes on typing; System > CG100+ > Key Repeat (docs/reports/REPORT-v200catback.md).

1. keys    lib/keys.c on the host (v200keyrepkeys.c): 500 ms after the press, then every 50 ms; nothing after it is let go, no burst after a
           slow step; off by default; two keys rolled one over the other are two keys, in their order
2. kinds   Calculate's line: each key that types a character, held 0.2, 0.3, 0.4, 1 and 3 s: the screen that so many presses give; with ALPHA,
           SHIFT and the ALPHA lock too; the keys that put in more than a character, open or do something: one press
3. places  each kind of field: cells, rows of forms, popups with a value, searches, names, Python's Editor and Shell, My files' editor
4. choice  where a key is a choice it stays one, and types nothing on the screen it opened
5. ends    a full field; a message in the way; Undo takes the held run back at once
6. off     the + off, and Key Repeat off: only the arrows (and DEL) repeat
7. setting its row, kept after the end, an older settings file has it on, HOME's search finds it
    python3 tests/v200keyreptest.py [-v] [part ...]
Prints 'passed N of M'."""
import scratch
import io, os, re, struct, subprocess, sys, tempfile
import onbcfg
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['keys', 'kinds', 'places', 'choice', 'ends', 'off', 'setting']
SIM = os.path.abspath(os.environ.get('SIM', '../sim/build/sim'))
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', 8)))
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))


def run(app, keys, store=None, **env):
    """the last picture, the log"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP=app, SIM_RAD='1', SIM_HOMEQ='0', SIM_TEXTLOG='1', **{k: str(v) for k, v in env.items()})
    with tempfile.TemporaryDirectory() as d:
        for n, t in (('a.py', 'x=1\n'), ('b.txt', 'text\n')): open(os.path.join(d, n), 'w').write(t)
        e['SIM_STORE'] = store or d
        p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=600)
    if p.returncode: return b'rc %d' % p.returncode, ''
    return p.stdout, p.stderr.decode('latin-1')


def par(f, xs): return list(pool.map(f, xs))
def presses(ms): return 1 if ms < 500 else 2 + (ms - 500) // 50
def repeats(log): return len(re.findall(r'^KEY \(repeat', log, re.M))


def held(name, app, pre, key, ms, mod='', **env):
    """key (after mod) held for ms is so many presses of it, each with its mod"""
    n = presses(ms)
    a, log = run(app, '%s %s %s:%d' % (pre, mod, key, ms), **env)
    b, _ = run(app, '%s %s' % (pre, ' '.join(['%s %s' % (mod, key)] * n)), **env)
    c, _ = run(app, '%s %s %s' % (pre, mod, key), **env)
    want = n - 1
    return name, a == b and (n == 1 or a != c) and repeats(log) == want, '%s held %d ms: %d repeats (%d), as %d presses: %s' % (key, ms, repeats(log), want, n, a == b)


def once(name, app, keys, key, **env):
    a, log = run(app, '%s %s:3000' % (keys, key), **env)
    b, _ = run(app, '%s %s' % (keys, key), **env)
    return name, a == b and a[:2] != b'rc' and not repeats(log), '%s held 3 s: %d repeats, as one press: %s' % (key, repeats(log), a == b)


def all_of(part, jobs):
    for r in par(lambda j: j[0](*j[1:-1], **j[-1]), jobs): check(part + ' ' + r[0], *r[1:])


if 'keys' in PARTS:
    exe = tempfile.mktemp(prefix='v200keyrep_')
    r = subprocess.run(['gcc', '-O1', '-w', '-DKEYS_HOST', '-I', '../../lib', '-I', '../sim', '-o', exe, '../../lib/keys.c', 'v200keyrepkeys.c'],
                       capture_output=True, text=True)
    check('keys built', r.returncode == 0, r.stderr)
    ev = {}
    if r.returncode == 0:
        for l in subprocess.run([exe], capture_output=True, text=True).stdout.splitlines():
            p = l.split()
            ev[p[0]] = [tuple(int(v) for v in s.split(':')) for s in p[1:]]
        os.unlink(exe)
    at = lambda n: [e[0] for e in ev.get(n, [])]
    for ms in (200, 300, 400, 480):
        check('keys %d ms' % ms, len(at('held%d' % ms)) == 1, at('held%d' % ms))
    t = at('held1000')
    check('keys 1 s', len(t) in (11, 12) and 500 <= t[1] - t[0] <= 517, t)
    t = at('held3000')
    gaps = [b - a for a, b in zip(t[1:], t[2:])]
    check('keys 3 s', len(t) in (51, 52) and max(t) <= 3000 and abs(sum(gaps) / len(gaps) - 50) < 1, t)
    t = at('slow')
    check('keys a screen that takes 120 ms', max(t) <= 2000 and min(b - a for a, b in zip(t[1:], t[2:])) >= 100, t)
    check('keys off by default', len(at('default')) == 1, at('default'))
    check('keys not asked for', len(at('notasked')) == 1, at('notasked'))
    for gap in (20, 60, 200):
        k = [e[1] for e in ev.get('roll%d' % gap, [])]
        check('keys rolled %d ms' % gap, k == [1, 2, 3], ev.get('roll%d' % gap))
    o = ev.get('held_other', [])
    check('keys another key ends the run', o and o[-1][1] == 2 and [e[1] for e in o].count(2) == 1 and o[-1][0] < 850, o)
    k = [e[1] for e in ev.get('both', [])]
    check('keys two in one scan', sorted(k) == [1, 2], ev.get('both'))

TYPES = '0 1 2 3 4 5 6 7 8 9 DOT PLUS MINUS MUL DIV LPAR RPAR COMMA XTT'.split()
ONCE = 'SIN COS TAN SQUARE POW SQRT FRAC EXP EXP10 FORMAT EXE OK SETTINGS TOOLS CATALOG VARIABLE AC BACK SHIFT ALPHA PGUP PGDOWN NEXTTAB'.split()
if 'kinds' in PARTS:
    jobs = []
    for k in TYPES:
        for ms in (200, 300, 400, 1000) + ((3000,) if k in ('1', 'PLUS', 'XTT') else ()): jobs.append((held, '%s %d ms' % (k, ms), 'calc', '5', k, ms, {}))
    for mod, k in (('ALPHA', 'XTT'), ('ALPHA', '7'), ('ALPHA', 'SIN'), ('SHIFT', '4'), ('SHIFT', 'LPAR'), ('SHIFT', '7')):
        for ms in (400, 1000): jobs.append((held, '%s %s %d ms' % (mod, k, ms), 'calc', '5', k, ms, dict(mod=mod)))
    jobs.append((held, 'ALPHA lock', 'calc', '5 SHIFT ALPHA', 'XTT', 1000, {}))
    jobs.append((held, 'an empty line', 'calc', '', '1', 1000, {}))
    jobs.append((held, 'in a fraction', 'calc', '1 FRAC', '2', 1000, {}))
    jobs.append((held, 'in the middle of a line', 'calc', '1 2 3 LEFT', '4', 1000, {}))
    jobs.append((held, 'after an answer', 'calc', '1 EXE', '2', 1000, {}))
    for k in ONCE: jobs.append((once, k, 'calc', '1 PLUS 1', k, {}))
    for k in ('SQUARE', 'EXP', 'SQRT', 'SIN'): jobs.append((once, 'SHIFT ' + k, 'calc', '1 SHIFT', k, {}))
    all_of('kinds', jobs)
    # after ALPHA or SHIFT for one key, the next key is plain again
    a = run('calc', 'ALPHA XTT:1000 1')[0]
    check('kinds ALPHA is over when the key is let go', a == run('calc', ' '.join(['ALPHA XTT'] * 12) + ' 1')[0])

PLACES = [
    ('Equation, a cell', 'equation', 'DOWN OK OK', '3'), ('Distribution, a row', 'dist', 'OK DOWN DOWN', '3'), ('Statistics, a cell', 'stat', '', '3'),
    ('Graph&Table, a function', 'gt', '1 PLUS', 'XTT'), ('... its first key', 'gt', '', 'XTT'), ('Inequality, a cell', 'numineq', 'OK OK', '3'),
    ('Recursion', 'recur', '', '3'), ('Conic Graphs', 'conic', 'OK OK', '3'), ('Spreadsheet, a cell', 'sheet', '', '3'), ('... a formula', 'sheet', 'SHIFT LPAR 1', 'PLUS'),
    ('Base-N', 'basen', '1', '0'), ('Base-N, hex', 'basen', 'FORMAT', 'XTT'), ('Financial', 'fin', 'OK DOWN DOWN', '3'),
    ('Science, a number', 'os', 'LEFT LEFT LEFT OK OK OK', '3'), ('HOME\'s search', 'os', 'CATALOG', '7'),
    ('... a space', 'os', 'CATALOG 7', 'XTT'), ('Calculate\'s search', 'calc', 'SHIFT CATALOG', '7'), ('Solve a Question\'s search', 'calc', 'TOOLS 8', '7'),
    ('a history line', 'calc', '1 EXE UP UP', '2'), ('Python\'s Editor, letters', 'python', 'OK', '7'), ('... digits', 'python', 'OK ALPHA ALPHA', '7'),
    ('... a sign', 'python', 'OK ALPHA ALPHA', 'PLUS'), ('Python\'s Shell', 'python', 'OK NEXTTAB 2', '7'),
    ('My files\' editor, letters', 'memory', 'NEXTTAB OK', '7'), ('... digits', 'memory', 'NEXTTAB OK ALPHA', '7'),
]
if 'places' in PARTS:
    jobs = []
    for name, app, pre, key in PLACES:
        for ms in (400, 1000): jobs.append((held, '%s %d ms' % (name, ms), app, pre, key, ms, {}))
    jobs.append((held, 'Python, one ALPHA letter', 'python', 'OK ALPHA ALPHA', '7', 1000, dict(mod='ALPHA')))
    jobs.append((held, 'My files\' editor, a SHIFT sign', 'memory', 'NEXTTAB OK ALPHA', 'LPAR', 1000, dict(mod='SHIFT')))
    all_of('places', jobs)

if 'choice' in PARTS:
    all_of('choice', [
        (once, 'HOME: 1 opens Calculate', 'os', '', '1', {}), (once, 'HOME: a letter opens an app', 'os', '', 'XTT', {}),
        (once, 'Calculate\'s Tools', 'calc', '1 TOOLS', '2', {}), (once, 'Settings', 'calc', 'SETTINGS', '3', {}), (once, 'the Catalog', 'calc', 'CATALOG', '3', {}),
        (once, 'Distribution\'s list', 'dist', '', '1', {}), (once, 'Equation\'s list', 'equation', '', '1', {}), (once, 'the periodic table', 'db', '', '7', {}),
        (once, 'the graph', 'gt', 'XTT EXE NEXTTAB OK', '1', {})])

if 'ends' in PARTS:
    a, log = run('probsim', 'OK OK DEL 3:3000')
    check('ends Prob Sim: three digits', a == run('probsim', 'OK OK DEL 3 3 3')[0] and 2 <= repeats(log) <= 3, repeats(log))
    a, log = run('os', 'CATALOG 7:9000', SIM_SEARCHLOG=1)
    check('ends HOME\'s search is full at 64 letters', repeats(log) in (63, 64), repeats(log))
    a, log = run('python', 'OK ALPHA 7:20000')
    check('ends Python\'s line is full: no more keys', 0 < repeats(log) < 260 and a[:2] != b'rc', repeats(log))
    a, log = run('python', 'OK ALPHA 1 7:2000 SHIFT BACK')
    check('ends Python: one Undo', a == run('python', 'OK ALPHA 1 7 SHIFT BACK')[0])
    a, log = run('memory', 'NEXTTAB OK ALPHA 1 7:2000 SHIFT BACK')
    check('ends My files\' editor: one Undo', a == run('memory', 'NEXTTAB OK ALPHA 1 7 SHIFT BACK')[0])
    a, log = run('memory', 'NEXTTAB OK ALPHA 1 7:2000 SHIFT BACK SHIFT OK')
    check('ends ... and Redo', a == run('memory', 'NEXTTAB OK ALPHA 1 7:2000')[0])
    a, log = run('calc', '1 PLUS EXE AC 7:2000 SHIFT BACK')
    b = run('calc', '1 PLUS EXE AC')[0]
    check('ends Calculate: one Undo', a == b)

if 'off' in PARTS:
    jobs = []
    for how in (dict(SIM_VANILLA=1), dict(SIM_KEYREP=0)):
        t = 'the + off: ' if 'SIM_VANILLA' in how else 'Key Repeat off: '
        for name, app, pre, key in PLACES:
            if 'SIM_VANILLA' in how and (app == 'os' or 'search' in name): continue
            jobs.append((once, t + name, app, pre, key, how))
        for k in TYPES: jobs.append((once, t + k, 'calc', '5', k, how))
    all_of('off', jobs)
    a, log = run('calc', '1 2 3 4 5 6 LEFT:1000', SIM_KEYREP=0)
    check('off the arrows repeat', repeats(log) == 11, repeats(log))
    a, log = run('calc', '1 2 3 4 5 6 DEL:700', SIM_KEYREP=0)
    check('off DEL repeats', repeats(log) == 5, repeats(log))

LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def rows(log): return [l.split(' ', 3)[3] for l in re.split(r'^KEY .*$', log, flags=re.M)[-1].splitlines() if l.startswith('TEXT ')]
if 'setting' in PARTS:
    Q = lambda s: 'CATALOG ' + ' '.join('DOT' if c == ' ' else LET[c] for c in s.upper())
    for q in ('key repeat', 'repeat keys', 'hold', 'held key', 'repeat'):
        _, log = run('os', Q(q))
        check('setting HOME\'s search: ' + q, 'Key Repeat  System > CG100+' in rows(log)[:4], rows(log)[:12])
    a, log = run('os', Q('key repeat') + ' OK')
    check('setting its row lit in System > CG100+', 'Key Repeat' in rows(log), rows(log))
    with tempfile.TemporaryDirectory() as d:
        run('os', Q('key repeat') + ' OK OK HOME IDLE', store=d)
        cfg = os.path.join(d, 'CG100P.CFG')
        check('setting written', os.path.exists(cfg))
        _, log = run('calc', '1:1000', store=d)
        check('setting Off is kept', repeats(log) == 0, repeats(log))
        b = bytearray(open(cfg, 'rb').read())
        n = onbcfg.settings().index('SI_KEYREP') + 1 - 80       # (where it is in the second part: others came after it)
        i = 96 + n - 1
        check('setting its value in the file', b[i] == 0, list(b[96:124]))
        b[i] = 0
        b[123] = n - 1                          # as 2.0.0 before this wrote it
        s = 0x5a
        for x in b[96:124]: s = (s * 31 + x) & 0xffffffff
        b[124:128] = struct.pack('>I', s)
        open(cfg, 'wb').write(b)
        _, log = run('calc', '1:1000', store=d)
        check('setting an older file: On', repeats(log) == 11, repeats(log))

print('passed %d of %d' % (passed, total))
