#!/usr/bin/env python3
"""V300WORTHFIX1: what a critique of Physics and Computer Science found wrong (docs/reports/REPORT-v300worthfix1.md),
each replayed as the student typed it. Prints 'passed N of M'."""
import os, sys, subprocess
os.environ['SIM_ROWS'] = '1'
os.environ.pop('SIM_VANILLA', None)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sciplay
import scratch
from sciplay import LET, plain
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok and not VERB else str(info)[:600]))

def sim(keys, **env):
    p, log = sciplay.sim(keys, **env)
    return plain(log) if p.returncode == 0 else 'EXIT %d' % p.returncode
def words(w):
    return ['SHIFT', 'CATALOG'] + [k for c in w for k in ([LET[c.upper()]] if c != ' ' else ['DOT'])]
def form(name, values):
    got, work, err, keys = sciplay.play(name, [tuple(v.split('=', 1)) for v in values.split('; ')])
    return got, ' / '.join(work), err

# 1: a charge smaller than an electron's is a unit slip, not an answer
got, work, err = form('Point Charges', 'Charge 1=3.2e-19; Distance=0.020')
check('charge typed in C into nC: no answer', not got and 'Is it in C?' in err, (got, err))
got, work, err = form('Point Charges', 'Charge 1=3.2e-19 C; Distance=0.020')
check('the same charge in C', got.get('Field of charge 1') == '7.2x10-6 V m-1', (got, err))
got, work, err = form('Point Charges', 'Charge 1=1 e; Distance=0.020')
check('one electron is a charge', bool(got), (got, err))

# 2: the transformer's rows say rms
v = 'Primary rms voltage=35.36; Primary rms current=3.536; Secondary rms voltage=20; Secondary rms current=5'
got, work, err = form('Transformer', v)
check('transformer, rms values', got.get('Efficiency') == '80 %', (got, err))
f = sciplay.form('Transformer')
names = [x['name'] for x in f['f']]
check('every voltage and current row says rms', sum('rms' in n for n in names) == 4, names)
log = sim(sciplay.path(f))
check('the hint on the rows', 'peak' in log, log[-900:])

# 3: a rotating coil's mean over a turn
got, work, err = form('Rotating Coil', 'Flux density=0.2; Area=0.05; Number=50; Frequency=50')
check('mean emf over a whole turn', got.get('Mean emf over a whole turn') == '0 V', (got, err))

# 4: a mass typed in grams
log = sim(words('impulse') + ['EXE'] + '4 1 0 EXE 0 EXE DOWN 6 DOT 5 5 EXE NEXTTAB'.split())
check('Impulse: 410 kg is questioned', 'Check the mass' in log, log[-900:])
log = sim(words('impulse') + ['EXE'] + '0 DOT 4 1 EXE 0 EXE DOWN 6 DOT 5 5 EXE NEXTTAB'.split())
check('Impulse: 0.41 kg is not', 'Check the mass' not in log, log[-900:])
got, work, err = form('Impulse and Force', 'Mass=410; Velocity before=0; Velocity after=16')
check('Impulse and Force: 410 kg is questioned', 'Check the unit: Mass' in work and 'in g' in work, (got, work, err))

# 5: the string's rows are on the first screen
f = sciplay.form('Stationary Waves')
names = [x['name'] for x in f['f']]
at = names.index('Mass per unit length')
check('mass and length of the string under mass per unit length', names[at + 1:at + 3] == ['Mass of the string', 'Its whole length'] and at + 2 < 7, names)
got, work, err = form('Stationary Waves', 'Length=0.80; Mass of the string=3.2 g; Its whole length=2.0; Tension=40')
check('string mass and length give the frequency', 'Frequency' in got, (got, err))

# 10: one key (FORMAT) from a tool to its note page
import contextlib, io, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import notes
NOTES = tempfile.mkdtemp()
notes.names()
with contextlib.redirect_stdout(io.StringIO()): notes.build(NOTES, [notes.NOTES], False)
N = dict(SIM_NOTES=NOTES, SIM_SUBJ='maths=aqa,further,physics,computing')
def tool(name, query, page):
    at = words(query) + ['EXE']
    log = sim(at, **N)
    check(name + ': nothing is added to the form', '[FORMAT]' not in log and page not in log, log[-700:])
    log = sim(at + ['FORMAT'], **N)
    check(name + ': one key opens its note', page in log, log[-700:])
    log = sim(at + ['FORMAT', 'BACK'], **N)
    check(name + ': BACK is the form', log.split('KEY ')[-1].count(page) == 0, log[-700:])
    log = sim(at + ['FORMAT'], **dict(N, SIM_NOTES='/nowhere'))
    check(name + ': without notes the key does nothing', page not in log.split('KEY ')[-1] and log.startswith('EXIT') is False, log[-700:])
tool('a science form', 'impulse', 'MB3 Impulse')     # (looked up at the key, not when the form opens: that loads the notes)
tool('a maths form', 'discriminant', 'B3 Quadratics')

# 8: a page of facts found by what was typed opens at the line, not at its top
def screen(keys, **env):
    log = sim(keys, **env).split('KEY ')[-1]
    return ''.join(l.split(' ', 3)[3] for l in log.split('\n') if l.startswith('TEXT ') and l.count(' ') >= 3)
CS = dict(N, SIM_SUBJ='computing')
for q, want in [('websocket protocol', 'A full-duplex connection'), ('nat web server', 'DHCP gives out'),
                ('io controller', 'I/O controller:'), ('synchronous transmission', 'Synchronous: a common clock')]:
    s = screen(words(q) + ['EXE'], **CS)
    check('search opens at the line: ' + q, want in s, s[:500])
s = screen(words('networks') + ['EXE'], **CS)
check('the page name alone: its top', 'TCP/IP' in s, s[:500])

# 6: a long page starts with its section list, EXE jumps
KT = words('kinetic theory') + ['DOWN', 'EXE']
s = screen(KT, **N)
check('a long note starts with its sections', 'Explain the pressureDerive the equationAssumptions' in s, s[:500])
s = screen(KT + ['DOWN', 'DOWN', 'EXE'], **N)
check('EXE on Assumptions goes there', 'volume is negligible' in s, s[:500])

# 7: after SHIFT AC and on again, the same page at the same line
def shot(keys, **env):
    p, log = sciplay.sim(keys, **env)
    return p.stdout
ST = dict(N, SIM_STORE=tempfile.mkdtemp())
deep = KT + ['DOWN'] * 14
before = shot(deep, **ST)
shot(deep + ['SHIFT', 'AC'], **ST)
after = shot(['DOWN', 'UP'], **ST)          # (the next start: no key that moves)
check('off on a note page: the same page at the same line', before == after, screen(['DOWN', 'UP'], **ST)[:300])
s = screen(['BACK'], **ST)
check('BACK from it: the subject\'s lists', 'Physics: Notes' in s, s[:300])
shot(['HOME', 'SHIFT', 'AC'], **ST)
s = screen(['SHIFT', 'CATALOG'], **ST)
check('off on HOME: HOME, no note', 'A-level Maths  HOME' in s and 'Kinetic' not in s, s[:300])

# 9: each fact on the page whose name promises it (the notes as they are written)
def page(path): return open(os.path.join(notes.NOTES, path), encoding='utf-8').read()
for path, name, words_ in [('physics/3.2.1.2-strong-force.md', 'electron capture takes an orbital electron', ['## Electron capture', 'orbital electrons']),
                           ('physics/3.4.2.2-young.md', 'strain has no unit', ['strain has **none**']),
                           ('physics/3.8.1.5-radius.md', 'the limits of closest approach', ['## Limits of closest approach', 'upper limit']),
                           ('computing/4.7.3.5.md', 'why assembly language', ['## Why write in it', '**faster**', '**registers']),
                           ('computing/4.12.1.1.md', 'Functions as Types leads to distributed processing', ['## Distributed processing', 'note:4.11.1#Functional programming'])]:
    t = page(path)
    check(name, all(w in t for w in words_), path)
s = screen(words('electron capture'), **dict(N, SIM_SUBJ='physics'))
check('search: electron capture lists Strong Force, Decay', 'Strong Force, Decay' in s, s[:500])
s = screen(words('advantages of assembly language') + ['EXE'], **dict(N, SIM_SUBJ='computing'))
check('search: advantages of assembly language', 'Against a high-level' in s, s[:500])


# 11, 12: physics words don't lead with a statistics command; flux density has both its tools; a file's size is Computer Science's
H = dict(N, SIM_APP='os')
def rows(keys, **env): return screen(keys, **env)
def before(s, a, b): return a in s and (b not in s or s.index(a) < s.index(b))
s = rows(words('gamma inverse square'), **H)
check('gamma inverse square: the law, not InvChiCD', before(s, 'Inverse Square Law', 'CD('), s)
s = rows(words('magnetic flux density'), **H)
check('flux density: Force on a Wire and Charge in a Field', 'Force on a Wire' in s and 'Charge in a Field' in s, s)
s = rows(words('file size'), **H)
check('file size: the file tool and the bitmap note, no sound sampling first', before(s, 'File Size', 'Bitmap') and 'Bitmap Images' in s and 'Digital Sampling' not in s, s)
s = rows(words('file size'), **dict(H, SIM_SUBJ='physics'))
check('file size with Physics alone still has sampling', 'Digital Sampling' in s, s)

# 13: Question looks in the ticked subjects too
Q = lambda w: ['0'] + words(w)[2:]
s = rows(Q('wire mass length'), **H)
check('Question: wire mass length is the string, not vmag()', before(s, 'Stationary Waves', 'vmag'), s)
s = rows(Q('wire mass length'), **dict(H, SIM_SUBJ='maths=aqa'))
check('Question: maths alone has no physics rows', 'Physics' not in s, s)
s = rows(Q('kinetic energy'), **H)
check('Question: a maths type with every word stays first', before(s, 'Work and Energy', 'Physics'), s)
s = rows(Q('file size'), **H)
check('Question: file size is Computer Science', 'File Size' in s and 'Digital Sampling' not in s, s)

print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
