#!/usr/bin/env python3
"""The parts (docs/ARCHITECTURE.md) in the emulated calculator, with caches: the real add-in, opened from HOME's search.
Each subject is one long session. A round: a form to its result, a menu on top, the Catalog over it, Solve a Question with a menu, and
the form again.
    tests/latecodetest.py [--mixed N] [--rounds N] [--subject bio|chem|phys|gcse] [ADD-IN.g3a [REFERENCE.g3a]]        (3 rounds; ../CGOS.g3a)
--mixed N: instead, one session through all the subjects, Python and Solve a Question (GCSE as the board where there is one, so that all are there). The order is
random, but each is opened after each other one; menus on top, the calculator switched off and on at each one's second time; N forms of each in turn.
Checked: the session ends without a stop; code did run from the parts; nothing of them was fetched or read before the unpacked bytes were
written back, or from a line the caches still had of another part (latecode_emu/icache.go: a strict model of those caches, for the
emulator has none); the form's result is the same picture before and after Solve. With IC_OFF=1, where the add-in's cache
instructions do nothing, the model must complain. With a REFERENCE every picture is compared with that build's: an older one, say.
It needs the emulator (CG_EMU_GO), Go, and a private flash with the Casio Unlocked loader (CG_FLASH; Casio's bytes, never in a
repo). Pictures and states stay in CG_LATECODE_WORK. Not in run.sh: without those it says so and ends.
What it can't show: the timing and the caches of a real calculator.
Prints 'passed N of M'."""
import argparse, glob, importlib, os, random, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
HOMED = os.path.expanduser('~')
ap = argparse.ArgumentParser()
ap.add_argument('--rounds', type=int, default=3)
ap.add_argument('--subject', action='append')
ap.add_argument('--mixed', type=int, default=0)
ap.add_argument('--seed', type=int, default=1)
ap.add_argument('addin', nargs='?', default=os.path.join(HERE, '../CGOS.g3a'))
ap.add_argument('reference', nargs='?')
A = ap.parse_args()
A.addin = os.path.abspath(A.addin)
A.reference = A.reference and os.path.abspath(A.reference)
EMU = os.environ.get('CG_EMU_GO', HOMED + '/dev/cg100/casio-emu/casio-cg50/emu_go')
FLASH = os.environ.get('CG_FLASH', HOMED + '/dev/cg100/casio-emu/dump/flash_full.bin')
WORK = os.environ.get('CG_LATECODE_WORK', HOMED + '/dev/cg100/latecode')
GO = shutil.which('go') or '/usr/local/go/bin/go'
need = [p for p in (EMU, FLASH, GO, A.addin) if not os.path.exists(p)]
if need: sys.exit('latecodetest: skipped, no ' + ', '.join(need))
from PIL import Image
import partfiles, sciplay
from sciplay import LET
os.chdir(HERE)
if not sciplay.load(): sys.exit('latecodetest: the simulator does not run: cgos/sim/build.sh, CG100_OS')
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok: print('FAIL', name, info, flush=True)

# (CG_EMU_CORE=old: the emulator that runs one instruction after the other, for the model looks at each)
# the emulator with the cache model: a copy, with a line more in three places. And a key is held for 6 of the keyboard's scans, not 3: at 3
# one in some hundreds was lost (23 Dec 2026, by the build without packed code, at one key pace of five)
def emulator():
    d = WORK + '/emu'
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(EMU, d, ignore=shutil.ignore_patterns('*_test.go', 'testdata', 'android'))
    shutil.copy('latecode_emu/icache.go', d)
    for f, old, new in (
            ('cmd/cgemu/main.go', '\tlogf("pace at the end', '\tcg50emu.IcReport()\n\tlogf("pace at the end'),
            ('cpu.go', '\t\tcase 0x83, 0x93, 0xA3, 0xB3, 0xD3, 0xE3:\n', '\t\tcase 0x83, 0x93, 0xA3, 0xB3, 0xD3, 0xE3:\n\t\t\tif d := op & 0xFF; d >= 0x93 && d != 0xD3 {\n\t\t\t\tc.mem.icOp(d, c.r[n])\n\t\t\t}\n'),
            ('keysc.go', '\ttapHoldScans = 3\n', '\ttapHoldScans = 6\n'),
            ('memory.go', 'func (m *Memory) Write(va, size, val uint32) {\n', 'func (m *Memory) Write(va, size, val uint32) {\n\tm.icWrite(va)\n'),
            ('memory.go', 'func (m *Memory) fetch16(pc uint32) uint32 {\n', 'func (m *Memory) fetch16(pc uint32) uint32 {\n\tif pc-icLo < icN {\n\t\treturn m.icFetch(pc)\n\t}\n\treturn m.fetch16x(pc)\n}\n\nfunc (m *Memory) fetch16x(pc uint32) uint32 {\n'),
            ('memory.go', 'func (m *Memory) Read(va, size uint32) uint32 {\n', 'func (m *Memory) Read(va, size uint32) uint32 {\n\tif va-icLo < icN && !icIn {\n\t\tm.icRead(va, size)\n\t}\n')):
        s = open(d + '/' + f).read()
        if s.count(old) != 1: sys.exit('latecodetest: the emulator has changed: ' + f)
        open(d + '/' + f, 'w').write(s.replace(old, new))
    subprocess.run([GO, 'build', '-o', WORK + '/cgemu', './cmd/cgemu'], cwd=d, check=True)
    return WORK + '/cgemu'

FILES = {'bio': ['sci_bio_cases'], 'chem': ['sci_chem_cases'], 'phys': ['sci_phys_cases'], 'gcse': ['sci_gcse_%s_cases' % x for x in ('alg', 'geo', 'num', 'stat')]}
FILES = {s: f for s, f in FILES.items() if os.path.exists(f[0] + '.py')}             # (GCSE Maths: where it is there)
FILES['notes'] = []
if A.mixed: FILES['python'] = []         # (the largest: opening it closes the others when memory is short, and they come back at other places)
STAT = '4 PREVTAB PREVTAB PREVTAB '         # (its first tab, wherever it was left)
NOTES = [('Conditions', '3 BACK OK TOOLS DOWN OK'), ('Which Test?', STAT + 'NEXTTAB PGUP PGUP OK 3 TOOLS DOWN OK DOWN DOWN OK'), ('Design', STAT + 'TOOLS UP OK UP OK'),
         ('Conditions, on', '3 BACK OK TOOLS DOWN OK PGDOWN'), ('Other Methods', STAT + 'TOOLS UP OK UP UP OK'), ('Mean', STAT + 'NEXTTAB PGUP PGUP OK DOWN DOWN OK TOOLS DOWN OK DOWN OK')]
assert all(s in FILES for s in A.subject or [])
word = lambda s: ['CATALOG'] + [LET[c] for c in s]

def route(form, board):
    """from HOME by the search: its words, then down to its row (the simulator says which)"""
    w = ' '.join(re.findall('[A-Za-z]{2,}', form))[:18].strip().upper()
    k = ['CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in w]
    found = re.findall(r'SCIENCE@(\d+)\|(.*)', sciplay.plain(sciplay.sim(k, SIM_SEARCHLOG='1', **board)[1]))
    rows = [x.rsplit('  ', 1)[0].strip() for x in found[-1][1].split('|')] if found else []
    return k + ['DOWN'] * (int(found[-1][0]) + rows.index(form)) + ['OK'] if form in rows else None

def last(keys, board):
    log = sciplay.sim(keys, **board)[1]
    return [l for l in log[log.rfind('\nKEY '):].split('\n') if l.startswith('TEXT')]

def steady(k, board):
    """the same result at the first, second and third opening? (the keys of a unit or a choice cell step on from where the last opening left it)"""
    return all(last((k + ['HOME']) * n + k, board) == last(k, board) for n in (1, 2))

ALL = 'maths,further=all,biology,chemistry,physics,computing,gcse'
def forms(sub, want, gcse=False):
    """[(form, its keys from HOME to the result)]: forms whose own code works out something, one case each, that has an answer and is steady"""
    board = dict(SIM_SUBJ=ALL) if gcse or sub == 'gcse' else {}
    if sub == 'python': return [('Python', '1 HOME POW NEXTTAB 1 PLUS 2 EXE'.split())]       # (by another app: else its shell goes on where it was)
    if sub == 'notes': return [(f, k) for f, k in ((f, k.split()) for f, k in NOTES) if steady(k, {})][:want]
    ms = [importlib.import_module(f) for f in FILES[sub]]
    src = ''.join(open(f, encoding='latin1').read() for f in glob.glob('../src/sci_%s*' % sub))
    own = {sciplay.plain(re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g[1], 16)), x)) for x in re.findall(r'SCI_FORM\("([^"]*)"[^;]*?\.(?:calc|sync|graph) *=', src)}
    out, seen = [], set()
    longest = max(len(m.CASES) for m in ms)
    for c in [m.CASES[i] for i in range(longest) for m in ms if i < len(m.CASES)]:
        if len(out) == want: break
        if c[0] in seen or c[0] not in own: continue
        start = route(c[0], board)
        if not start: continue
        typed = [tuple(x.split('=', 1)) for x in c[1].split('; ')] if isinstance(c[1], str) and c[1] else []
        try: k = sciplay.play(c[0], typed, grid=c[3].get('table'), acc=c[3].get('acc', 0), subject=ms[0].SUBJECT, run=False, start=start)
        except (Exception, SystemExit): continue
        k = k + ['NEXTTAB']
        shown = last(k, board)
        if len(k) > 90 or not any(l.startswith('TEXT 900 ') and ' = ' in l for l in shown) or not steady(k, board): continue
        seen.add(c[0])
        out.append((c[0], k))
    return out

SOLVE = [word('PROJECTILE') + 'OK 2 0 EXE 3 0 EXE NEXTTAB'.split(), word('TANGENT') + ['OK'], word('SOLVE') + ['OK'], '2 TOOLS OK'.split()]
MENU = [['TOOLS'], ['CATALOG'], ['VARIABLE'], ['SETTINGS'], ['TOOLS', 'OK'], ['TOOLS', 'DOWN', 'OK']]
BOARD = 'HOME 1 SETTINGS UP UP UP UP UP UP UP EXE DOWN OK DOWN DOWN DOWN DOWN OK DOWN OK DOWN OK DOWN OK DOWN OK DOWN OK OK'.split() + ['shot=%s/00-board.png', 'BACK']      # (My Subjects: all seven, as ALL; HOME comes next: twice it opens Recent Apps)

def steps(sub, fs):
    s = ['BACK', 'wait=500'] + BOARD * (sub == 'gcse')
    for i, (_, k) in enumerate(fs):
        shot = lambda n: ['shot=%%s/%02d%s.png' % (i + 1, n)]
        s += (['HOME'] + k + shot('a-result') + MENU[i % len(MENU)] + shot('b-menu') + ['BACK', 'BACK', 'HOME'] + k + ['CATALOG', 'OK'] + shot('c-catalog')
              + ['HOME'] + SOLVE[i % 4] + shot('d-solve') + ['TOOLS'] + shot('e-solvemenu') + ['HOME'] + k + shot('f-again'))
    return s

def mixed(n):
    """a walk that goes from each of the five to each other one, in a random order: [(what, its keys)], and the session's steps"""
    rnd = random.Random(A.seed)
    f = {s: forms(s, n, 'gcse' in FILES) for s in FILES}
    f['solve'] = [('Projectile', SOLVE[0])]
    left, at, walk = {(a, b) for a in f for b in f if a != b}, 'solve', ['solve']
    while left:
        near = sorted(b for a, b in left if a == at)
        to = rnd.choice(near or sorted(a for a, b in left if a != at))
        left.discard((at, to))
        walk.append(to)
        at = to
    s, out = ['BACK', 'wait=500'] + BOARD * ('gcse' in FILES), []
    for i, w in enumerate(walk):
        name, k = f[w][walk[:i].count(w) % len(f[w])]
        shot = lambda x: ['shot=%%s/%02d%s.png' % (i + 1, x)]
        s += ['HOME'] + k + shot('a-result') + (['SHIFT', 'AC', 'wait=9000', 'ON', 'wait=4000'] + shot('b-on-again') if walk[:i].count(w) == 1 else []) + rnd.choice(MENU) + shot('c-menu') + ['BACK', 'BACK']
        out.append((w, name))
    return out, s

def start(g3a, name, st, **env):
    d = '%s/%s' % (WORK, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d + '/states')
    return d, subprocess.Popen([CGEMU, '-flash', FLASH, '-states', d + '/states', '-g3a', g3a, *partfiles.files(g3a), '-v', '-key-ms', '300'] + [x % d if '%s' in x else x for x in st],
                               stdout=subprocess.DEVNULL, stderr=open(d + '/log', 'w'), env=dict(os.environ, CG_EMU_CORE='old', **(dict(IC_LO='0xB00000', IC_HI='0xE80000') if 'giac' in os.path.basename(g3a) else {}), **env))

def ended(run):
    d, p = run
    p.wait()
    log = open(d + '/log', errors='replace').read()
    m = re.search(r'ICACHE: (\d+) instructions and \d+ constants from the parts, (\d+) lines dropped by icbi, (\d+) stale, (\d+) before write-back, (\d+) old', log)
    return p.returncode, [int(x) for x in m.groups()] if m else None, log[-300:]

def pic(d, n):
    try: return Image.open('%s/%s' % (d, n)).convert('RGB').tobytes()
    except OSError: return None

os.makedirs(WORK, mode=0o700, exist_ok=True)
CGEMU = emulator()
if A.mixed:
    walk, st = mixed(A.mixed)
    print('mixed, %d openings: %s' % (len(walk), ', '.join('%s (%s)' % (n, w) for w, n in walk)), flush=True)
    runs = [start(A.addin, 'mixed', st)] + ([start(A.reference, 'mixed-ref', st)] if A.reference else [])
    code, ic, log = ended(runs[0])
    print('   instructions run from the packs, lines dropped, stale, before write-back, old constants:', ic, flush=True)
    d = runs[0][0]
    check('mixed: the session ends', code == 0, log)
    check('mixed: code ran from the packs, and only what was unpacked there', ic and ic[0] > 0 and not any(ic[2:]), ic)
    check('mixed: memory of a closed part was used again for another', ic and ic[1] > 0, ic)
    first = {}
    for i, w in enumerate(walk):
        a, b = pic(d, '%02da-result.png' % (i + 1)), pic(d, '%02db-on-again.png' % (i + 1))
        check('%d, %s: a picture, the same each time' % (i + 1, w[1]), a and first.setdefault(w, a) == a)
        if [x for x, _ in walk[:i]].count(w[0]) == 1: check('%d, %s: switched off and on, the same' % (i + 1, w[1]), b == a)
    if A.reference:
        code, ic, log = ended(runs[1])
        check('mixed: the reference ends', code == 0, log)
        names = [os.path.basename(x) for x in st if x.startswith('shot=')]
        bad = [n for n in names if not pic(d, n) or pic(d, n) != pic(runs[1][0], n)]
        print('   %d pictures, %d not as the reference has them' % (len(names), len(bad)), flush=True)
        check('mixed: every picture as the reference has it', not bad, bad)
for sub in [] if A.mixed else A.subject or FILES:
    fs = forms(sub, A.rounds)
    print('%s, %d rounds: %s' % (sub, len(fs), ', '.join(f for f, _ in fs)), flush=True)
    check(sub + ': enough forms', len(fs) == A.rounds, len(fs))
    if not fs: continue
    st = steps(sub, fs)
    runs = [start(A.addin, sub, st)] + ([start(A.reference, sub + '-ref', st)] if A.reference else [])
    off = start(A.addin, sub + '-off', steps(sub, fs[:1]), IC_OFF='1')
    code, ic, log = ended(runs[0])
    print('   instructions run from the pack, lines dropped, stale, before write-back, old constants:', ic, flush=True)
    check(sub + ': the session ends', code == 0, log)
    check(sub + ': code ran from the pack, and only what was unpacked there', ic and ic[0] > 0 and not any(ic[2:]), ic)
    d = runs[0][0]
    for i in range(len(fs)):
        a = pic(d, '%02da-result.png' % (i + 1))
        check('%s, %s: the same result after Solve' % (sub, fs[i][0]), a and a == pic(d, '%02df-again.png' % (i + 1)))
    if A.reference:
        code, ic, log = ended(runs[1])
        check(sub + ': the reference ends', code == 0, log)
        names = [os.path.basename(x) for x in st if x.startswith('shot=')]
        bad = [n for n in names if not pic(d, n) or pic(d, n) != pic(runs[1][0], n)]
        print('   %d pictures, %d not as the reference has them' % (len(names), len(bad)), flush=True)
        check(sub + ': every picture as the reference has it', not bad, bad)
    code, ic, log = ended(off)
    check(sub + ': without the flush the model complains', ic is None or sum(ic[2:]) > 0, ic)
print('latecodetest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
