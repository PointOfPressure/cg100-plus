"""V101FIX: the cgemu harness of v101boottest, v101settest and v101darktest.

The real chain as on Sayer's calculator: Casio's OS 02.20 with the storage unlock and the Casio Unlocked loader as
1.0.0 installs them (cu-loader v1release), from a PRIVATE flash: that OS image spliced into Sayer's dump
(~/dev/cg100/v101fix/p100/flash-100.bin; Casio's bytes, never in a repo), the loader's mpm.bin, and a CG100+
build put in the storage and started from the loader's list as on the calculator. All of that is made once for every
suite (emustore.py); the driver (tests/v101boot_emu/main.go) and what a suite makes itself are in WORK (mode 700: Casio's
frames and states stay there)."""
import hashlib, os, subprocess
import emustore, partfiles
from emustore import CASIO_UK, EMU_GO, FLASH, GO, MPM           # noqa: F401
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
HOMED = os.path.expanduser('~')
WORK = os.environ.get('CG_V101_WORK', os.path.join(HERE, 'out', 'v101emu'))    # a folder a worktree: lanes run at once
NORMAL = os.path.join(HERE, '..', 'CGOS.g3a')
GIAC = partfiles.GIAC            # V200GIAC: the same build with giac's file in storage too
# the welcome tour: pages 1-6 (OK), then the settings in groups (V200ONB), Start lit: OK keeps them as they are (Start in
# CG100+ On, since V200ONB), START_OFF turns it Off first (START_SWITCH: Extras, the group above Start, its last row)
# V110FIXES: Full Screen is On for a new setup: the suites' frames are Casio's frame, so it goes Off first (Look, the group
# after Start, its second row); TOUR_PAGE leaves it as a new user has it
# (V200SUBJ: on "What do you study?" every subject but GCSE Maths is ticked, as the simulator has them for the suites: sim.c)
SUBJECTS = [x for k in 'DOWN DOWN OK UP OK DOWN OK DOWN OK DOWN OK DOWN OK RIGHT'.split() for x in (k, 'wait=300')]
TOUR_PAGE = ['OK', 'wait=300'] * 5 + ['wait=300'] + SUBJECTS + ['wait=500']
TOUR = TOUR_PAGE + ['DOWN', 'wait=300', 'OK', 'wait=800', 'DOWN', 'wait=300', 'OK', 'wait=500', 'BACK', 'wait=800', 'UP', 'wait=300']
START_SWITCH = ['UP', 'wait=300', 'OK', 'wait=800'] + ['DOWN', 'wait=300'] * 4 + ['OK', 'wait=500', 'BACK', 'wait=800', 'DOWN', 'wait=300']
TOUR_START_OFF = TOUR + START_SWITCH + ['OK', 'wait=3000']
TOUR_START_ON = TOUR + ['OK', 'wait=3000']


# V110FIXES: from HOME, CG100+'s settings on Casio's pages: Display Settings with Theme lit; Power Properties with
# Start in CG100+ lit (OK: its list, 1 On, 2 Off)
def sysrow(n): return ['TAN', 'wait=1500'] + ['DOWN', 'wait=300'] * n + ['EXE', 'wait=1500']
SYS_THEME = sysrow(4) + ['DOWN', 'wait=300']
SYS_START = sysrow(5) + ['UP', 'wait=300']


def missing():
    return [p for p in (GO, EMU_GO, FLASH, MPM) if not os.path.exists(p)]


def sha(*paths):
    h = hashlib.sha256()
    for p in paths:
        h.update(open(p, 'rb').read() if os.path.exists(p) else p.encode())
    return h.hexdigest()


def build():
    os.makedirs(WORK, exist_ok=True)
    os.chmod(WORK, 0o700)
    emustore.link('v101boot_emu', os.path.join(WORK, 'drv'))


def drv(*steps, flash=None):
    p = subprocess.run([os.path.join(WORK, 'drv'), flash or FLASH] + [s for s in steps if s], capture_output=True,
                       timeout=3600, cwd=WORK)
    return p.stdout.decode('latin1') + p.stderr.decode('latin1')


def cached(name, key, make):
    """a state in WORK, made again when its key (the inputs' hashes) changes"""
    st, kf = os.path.join(WORK, name + '.state'), os.path.join(WORK, name + '.key')
    if not os.path.exists(st) or not os.path.exists(kf) or open(kf).read() != key:
        make(st)
        open(kf, 'w').write(key)
    return st


def base():
    """Casio's HOME after a cold start, set to the United Kingdom, the 1.0.0 loader in the storage"""
    return emustore.home()


def installed(g3a, name, tour):
    """g3a put in the storage as CGOS.g3a and started from the loader's list; the welcome tour done with tour's keys:
    CG100+'s HOME"""
    return emustore.toured(g3a, tour)


def shot(name):
    return os.path.join(WORK, 'shots', name + '.png')


def px(path):
    return list(Image.open(path).convert('RGB').getdata())


def same(a, b):
    return os.path.exists(a) and os.path.exists(b) and px(a) == px(b)


def diff(a, b):
    if not (os.path.exists(a) and os.path.exists(b)):
        return -1
    return sum(x != y for x, y in zip(px(a), px(b)))
