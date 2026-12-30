r"""OUREMU: a suite of ours, not one of the owner's: the calculator's own build against the simulator.
    tests/ouremutest.py [-v] [--keep DIR]      needs CG100_EMU, CG100_EMU_IMG; CG100_G3A=path: another build; about 25 minutes
    CG100_EMU_STATE=name: goes on from that snapshot (CG100+ and its parts put, its HOME on the screen): about 5 minutes
CGOS.g3a (the SH-4 code) and its parts run in the calculator emulator on Casio's OS 02.00, started with the launcher (TOOLS on
HOME, mpm.bin) as on the calculator; the same keys go into the PC simulator. The image must have the launcher's hook, not be in
Exam Mode and have no CG100+ built in. After every step the two screens must be the same, pixel for pixel, except the
battery's level (the emulator has a full one). A cursor blinks on the calculator and the simulator's stays on, so each
step has PHASES pictures a little apart and one of them must be the simulator's. So what the other suites check
in the simulator holds for the calculator's compiler, byte order and double arithmetic too.
It does not check speed, power, the real keyboard or flash: only a calculator shows those.

The emulator and the OS image hold Casio's code, so neither is in the repo: without them nothing is counted ("skipped").
The driver is a Go test program (TestFlow). It runs in a folder with ../flash (its snapshots) and ../shots beside it, and
takes NAME, IMG, RESUME and DO; "tap" and "wait" leave a picture in ../shots, "key" does not."""
import glob, io, os, re, shutil, subprocess, sys, tempfile
import scratch                                                                  # noqa: F401 (the temporary folder)
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.environ.get('COST_SIM', os.path.join(HERE, '../sim/build/sim'))
G3A = os.environ.get('CG100_G3A', os.path.join(HERE, '..', 'CGOS.g3a'))
MPM = os.path.join(HERE, '../../mpm-menu/build/mpm.bin')
V = '-v' in sys.argv
STATE = os.environ.get('CG100_EMU_STATE', '')
NEED = {'CG100_EMU': 'the driver', 'CG100_EMU_IMG': 'an OS image for it'}
miss = [n for n in NEED if not os.path.isfile(os.environ.get(n, ''))] + [f for f in (G3A, MPM) if not os.path.isfile(f)]
if miss:
    print('ouremutest: skipped, no ' + ', '.join('%s (%s)' % (m, NEED.get(m, 'the build')) for m in miss))
    print('ouremutest: passed 0 of 0')
    sys.exit(0)

passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, info if not ok else ''))


# the OS's first start (its language, its power and battery pages); then TOOLS is the launcher, EXE opens CG100+, BACK skips the tour
SETUP = ['tap:' + k for k in 'DOWN EXE DOWN EXE DOWN DOWN EXE EXE EXE DOWN EXE HOME'.split()]
START = ['tap:TOOLS:2500', 'tap:EXE:4000', 'tap:BACK:2500', 'tap:HOME:1500']
SAME = {'SIM_ONBOARD': '1', 'SIM_OSVER': '02.00'}       # (the simulator starts the same way: BACK first)
CODE = {n: int(c, 16) for n, c in re.findall(r'\bK_(\w+) = (0x\w+)', open(os.path.join(HERE, '../../lib/cg.h')).read())}
def press(k): return 'key:%d:%d:1500' % (7 - (CODE[k] & 15), CODE[k] >> 4)       # (the emulator's row and column)


# (what it is, the keys): one picture after each, all in one run
APPS = [
    ('HOME', 'HOME'),
    ('Calculate', '1'),
    ('Calculate: 1/3 + 1/4', '1 DIV 3 PLUS 1 DIV 4 EXE'),
    ('Calculate: root 50', 'SQRT 5 0 EXE'),
    ('Calculate: 2 to the 40', '2 POW 4 0 EXE'),
    ('Calculate: sin 30', 'SIN 3 0 EXE'),
    ('Calculate: cos 77, ten digits', 'COS 7 7 EXE'),
    ('Calculate: 9.87 / 0.0123', '9 DOT 8 7 DIV 0 DOT 0 1 2 3 EXE'),
    ('Calculate: division by 0', '5 DIV 0 EXE'),
    ('Equation', 'HOME 2'),
    ('Equation: Polynomial', '2'),
    ('Equation: x squared - 3x + 2', '1 1 EXE MINUS 3 EXE 2 EXE'),
    ('Equation: its roots', 'NEXTTAB'),
    ('Distribution', 'HOME 3'),
    ('Distribution: Normal', '2'),
    ('Distribution: P(X < 1.96)', 'DOWN DOWN DOWN 1 DOT 9 6 EXE NEXTTAB'),
    ('Statistics', 'HOME 4'),
    ('Statistics: three values', '4 EXE 7 EXE 1 2 EXE'),
    ('Graph', 'HOME 5'),
    ('Graph: x squared - 2', 'XTT SQUARE MINUS 2 EXE'),
    ('Graph: drawn', 'NEXTTAB'),
    ('Num Ineq', 'HOME 6'),
    ('Recursion', 'HOME 7'),
    ('Conic Graphs', 'HOME 8'),
    ('3D Graph', 'HOME 9'),
    ('Spreadsheet', 'HOME FRAC'),
    ('Python: its editor', 'HOME POW'),
    ('Python: its shell', 'NEXTTAB'),
    ('Python: 7/2', '7 DIV 2 EXE'),
    ('Python: 2**100', '2 MUL MUL 1 0 0 EXE'),
    ('Base-N', 'HOME SQUARE'),
    ('Financial', 'HOME EXP'),
    ('Geometry', 'HOME COMMA'),
    ('Periodic Table', 'HOME SQRT'),
    ('HOME: its last row', 'HOME UP'),
    ('Question', 'HOME ALPHA RPAR'),
    ('Science', 'HOME ALPHA 8'),
    ('Catalog', 'HOME 1 CATALOG'),
]
DARK = [('Femboy Dark: HOME', 'HOME TAN DOWN DOWN DOWN DOWN OK DOWN OK UP UP UP OK DOWN OK HOME')] + \
       [('Femboy Dark: ' + n, k) for n, k in (('Calculate', '1'), ('Equation', 'HOME 2'), ('Distribution', 'HOME 3'),
                                             ('Python', 'HOME POW'), ('Financial', 'HOME EXP'))]
STEPS = APPS + DARK
PHASES = 3

work = tempfile.mkdtemp(prefix='ouremu')        # (Casio's code runs in it: nothing of it is kept)
for d in ('emu', 'flash', 'shots'): os.mkdir(os.path.join(work, d))
env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
if STATE:                                       # (a path: .../flash/name, with .snap, .flash and .json)
    for f in glob.glob(STATE + '.*'): os.symlink(os.path.abspath(f), os.path.join(work, 'flash', os.path.basename(f)))
parts = [p for p in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(G3A)), '.CG*.CGP'))) if 'LANG' not in p and 'GIAC' not in p]
do = [] if STATE else SETUP + ['put:%s:%s' % (os.path.basename(p), p) for p in parts + [os.path.abspath(MPM), os.path.abspath(G3A)]] + START
do += [x for _, k in STEPS for x in [press(q) for q in k.split()] + ['wait:20'] * PHASES]
r = subprocess.run([os.environ['CG100_EMU'], '-test.run', '^TestFlow$', '-test.timeout', '2h'], capture_output=True, text=True,
                   cwd=os.path.join(work, 'emu'), env=dict(env, NAME='s', IMG=os.environ['CG100_EMU_IMG'], SMALLCHIP='1', GOMAXPROCS='1',
                                                          RESUME=os.path.basename(STATE), DO=';'.join(do)))
log = r.stdout + r.stderr
check('the emulator ran every step, with no fault', r.returncode == 0 and 'bad=0 fault=""' in log, log[-400:])
shots = sorted(glob.glob(os.path.join(work, 'shots', 's-*-wait.png')), key=lambda f: int(os.path.basename(f).split('-')[1]))
check('a picture for every step', len(shots) >= len(STEPS) * PHASES, len(shots))
shots = shots[-len(STEPS) * PHASES:]


def sim(keys):
    st = tempfile.mkdtemp(dir=work)
    p = subprocess.run([SIM, 'BACK'] + keys, capture_output=True, env=dict(env, SIM_APP='os', SIM_FULL='1', SIM_STORE=st, **SAME), timeout=300)
    return np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int) if p.stdout else None


keep = sys.argv[sys.argv.index('--keep') + 1] if '--keep' in sys.argv else None
keys, seen = [], set()


def differ(a, b):
    d = np.abs(a - b).sum(2) > 24                       # (the panel's 5 and 6 bits widened to 8 two ways)
    d[4:9, 5:12] = False                                # the battery's level
    return np.nonzero(d)


for i, (name, k) in enumerate(STEPS):
    keys += k.split()
    pics, b = [np.asarray(Image.open(f).convert('RGB')).astype(int) for f in shots[i * PHASES:(i + 1) * PHASES]], sim(keys)
    if b is None or len(pics) < PHASES or pics[0].shape != b.shape:
        check(name, False, 'no picture, or another size')
        continue
    a = min(pics, key=lambda q: len(differ(q, b)[0]))
    if keep:
        os.makedirs(keep, exist_ok=True)
        Image.fromarray(a.astype(np.uint8)).save(os.path.join(keep, '%02d-calc.png' % i))
        Image.fromarray(b.astype(np.uint8)).save(os.path.join(keep, '%02d-sim.png' % i))
    y, x = differ(a, b)
    check(name, not len(x), '%d pixels differ, from (%d,%d) to (%d,%d)' % (len(x), x.min(), y.min(), x.max(), y.max()) if len(x) else '')
    seen.add(a.tobytes())
check('the steps show %d different screens or more' % (len(STEPS) - 4), len(seen) >= len(STEPS) - 4, len(seen))
shutil.rmtree(work, ignore_errors=True)
print('ouremutest: passed %d of %d' % (passed, total))
