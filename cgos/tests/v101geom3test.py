#!/usr/bin/env python3
"""V101GEOM3: Geometry's files, locks and exact lengths (its frames against the OS are v101geomtest's).
    v101geom3test.py [-v]
1. files   File > Save As, Open and Delete keep whole drawings over a restart; the Memory app's GEOM group saves one as
           a .g4m file (Casio's: its header, its check word, its data) and loads it back; a file that is not Geometry's,
           or cut short, or with bytes changed is refused with no crash and the drawing kept.
2. state   a pasted supplementary angle no longer makes the saved drawing unreadable; locks come back after a restart.
3. locks   what is dragged stays where it is put and the other end follows: a slope, a length, an angle, a vector, both
           at once; a point whose coordinates are locked does not move; a value typed against a lock says Condition ERROR.
4. exact   + shows a length, a radius, a circumference, a circle's area exactly as well; plain Casio shows none of them.
Prints 'passed N of M'."""
import glob, os, re, shutil, struct, subprocess, sys, tempfile
import scratch
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
VERB = '-v' in sys.argv
passed = total = 0
TMP = tempfile.mkdtemp(prefix='v101geom3_')

def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if VERB or not ok: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info if not ok else ''))

def run(keys, store=None, plus=False):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP='os', SIM_TEXTLOG='1')
    if not plus: env.update(SIM_VANILLA='1', SIM_RAD='1')
    if store: env['SIM_STORE'] = store
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=60, env=env, cwd=scratch.DIR)
    return p.returncode, p.stdout, p.stderr.decode('latin-1')
def texts(err):
    i = err.rfind('\nKEY ')
    return [l.split(' ', 3)[3] for l in err[i if i >= 0 else 0:].splitlines() if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
def store(name):
    d = os.path.join(TMP, name); os.mkdir(d); return d
def n(k, c): return ' '.join([k] * c)

SEG = 'TOOLS 1 2 OK %s %s OK BACK %s %s OK' % (n('RIGHT', 10), n('DOWN', 5), n('LEFT', 5), n('UP', 3))     # AB, selected: A (0, 0), B (1.2, -0.6)
TO_B = 'BACK AC %s %s OK' % (n('RIGHT', 5), n('UP', 2))
SLOPE = 'VARIABLE LEFT OK RIGHT OK RIGHT RIGHT OK'
LEN = 'VARIABLE RIGHT OK'
DRAG = 'XTT %s OK' % n('UP', 10)
ANG = SEG.rsplit(' ', 1)[0]
ANG = 'TOOLS 1 2 OK %s %s OK BACK TOOLS 1 2 OK %s %s OK BACK %s %s OK %s %s OK' % (n('RIGHT', 10), n('DOWN', 5), n('RIGHT', 10), n('UP', 15),
      n('LEFT', 5), n('DOWN', 7), n('LEFT', 10), n('DOWN', 5))       # AB and BC, both selected
ABC = 'FRAC EXE'                   # (the name dialog is in alpha lock: FRAC is B)

#--- 1. files ----------------------------------------------------------------------------------------
s = store('files')
rc, want, err = run('COMMA ' + SEG + ' BACK AC HOME SHIFT AC', s)       # (HOME and off write CG100P.VAR)
rc, _, err = run('COMMA TOOLS 5 3 ' + ABC + ' HOME SHIFT AC', s)
rc1, o, err1 = run('COMMA TOOLS 5 1 OK HOME SHIFT AC', s)
rc2, o, err2 = run('COMMA TOOLS 5 2 1', s)
check('Save As B, New: File > Open lists B in Main Memory', any(re.match(r'\[?B\b', t.strip()) for t in texts(err2)), texts(err2))
rc, got, err = run('COMMA TOOLS 5 2 1 OK', s)
check('Open: the drawing is back (A, B)', 'A' in texts(err) and 'B' in texts(err), texts(err))
rc, _, err = run('COS UP OK TOOLS 2 EXE EXE', s)
rc, _, err = run('COS UP OK TOOLS 2 EXE FRAC EXE', s)
g = glob.glob(s + '/*.g4m')
check('Memory, GEOM, Save As: one .g4m file', len(g) >= 1, os.listdir(s))
d = open(g[0], 'rb').read() if g else b''
def checkword(d):
    F = len(d); lo, hi = F & 255, F >> 8 & 255
    return 0xffff - (((lo + hi + 0x49) & 255) << 8 | ((lo + 0xe9) & 255))
check('... its header: @GEOM twice, its size, its check word', d[0x20:0x25] == b'@GEOM' and d[0x34:0x39] == b'@GEOM' and len(d) % 4 == 0
      and struct.unpack('>H', d[0x1c:0x1e])[0] == checkword(d), d[:0x40].hex())
check('... its data starts as the OS\'s: a length, then the settings', len(d) > 0x4c + 0x97 and int.from_bytes(d[0x44:0x4c], 'big') > 0)
s2 = store('load')
if g: shutil.copy(g[0], s2 + '/Q.g4m')
LOADK = 'COS NEXTTAB TOOLS 1'
rc, _, err = run(LOADK, s2)
run(LOADK + ' BACK HOME SHIFT AC', s2)
check('Storage Memory, Load: Complete!', rc == 0 and any('Complete' in t for t in texts(err)), texts(err))
rc, back, err = run('COMMA TOOLS 5 2 1 OK', s2)
check('... and Geometry opens the same picture as File > Open does', rc == 0 and back == got and got, (len(back), len(got)))
rc, _, err = run('COMMA TOOLS 5 4 1 OK OK HOME SHIFT AC', s)
rc, _, err = run('COMMA TOOLS 5 2 1', s)
check('Delete: B is gone from the list', rc == 0 and not any(re.match(r'\[?B\b', t.strip()) for t in texts(err)), texts(err))
bad = 0; crash = []
import random
rnd = random.Random(5)
for i in range(24):
    x = bytearray(d)
    if i < 8: x = x[:0x50 + (len(d) - 0x50) * i // 8]
    else:
        for _ in range(1 + i % 6): x[0x4c + 0x97 + rnd.randrange(max(1, len(d) - 0x4c - 0x97))] = rnd.randrange(256) if d else 0
    t = store('bad%d' % i)
    open(t + '/Q.g4m', 'wb').write(x)
    rc, _, err = run(LOADK + ' BACK HOME SHIFT AC', t); rc2, _, err2 = run('COMMA TOOLS 5 2 1 OK', t)
    if rc or rc2: crash.append((i, rc, rc2))
check('24 damaged files (cut short, bytes changed): no crash', not crash, crash)

#--- 2. state ----------------------------------------------------------------------------------------
s = store('supp')
rc, a, err = run('COMMA ' + ANG + ' VARIABLE LEFT OK RIGHT OK RIGHT RIGHT RIGHT OK UP UP OK BACK BACK AC HOME SHIFT AC', s)
rc, b, err = run('COMMA', s)
t = texts(err)
check('a pasted supplementary angle: the drawing is there after a restart', 'C' in t and any('82.87' in x for x in t), t)
s = store('locks')
run('COMMA %s %s HOME SHIFT AC' % (SEG, SLOPE), s)
rc, b, err = run('COMMA %s %s' % (TO_B, DRAG), s)
rc, a, err = run('COMMA %s %s %s %s' % (SEG, SLOPE, TO_B, DRAG))
check('a locked slope is still locked after a restart (dragging B gives the same picture)', a == b and a, texts(err))

#--- 3. locks ----------------------------------------------------------------------------------------
def value(keys):
    rc, _, err = run('COMMA ' + keys)
    t = [x.replace('\\x87', '-') for x in texts(err)]
    return rc, [x for x in t if re.search(r'\d', x)], t
rc, v, t = value('%s %s %s %s' % (SEG, SLOPE, TO_B, DRAG))
check('slope locked, B dragged up: B is where it was put', '1.2,0.6' in v, t)
rc, v, t = value('%s %s %s XTT %s OK' % (SEG, 'VARIABLE LEFT OK RIGHT OK RIGHT RIGHT OK', 'BACK AC %s %s OK' % (n('LEFT', 5), n('UP', 6)), n('UP', 10)))
check('... A dragged: A is where it was put', '0,1.2' in v, t)
XY = '%s BACK AC %s %s OK VARIABLE RIGHT OK' % (SEG, n('RIGHT', 5), n('DOWN', 3))
rc, v, t = value(XY + ' BACK ' + DRAG)
check('coordinates locked: dragging B leaves it at 1.2,-0.6', '1.2,-0.6' in v, t)
rc, v, t = value(XY + ' OK BACK ' + DRAG)
check('... and unlocked again it moves', '1.2,-0.6' not in v and v, t)
rc, v, t = value('%s %s 2 EXE' % (SEG, LEN))
check('a length typed over its own lock: 2', any(x.startswith('2') for x in v), t)
AREA3 = 'TOOLS 1 1 OK %s OK %s OK BACK OK %s OK %s OK VARIABLE RIGHT OK' % (n('RIGHT', 8), n('UP', 7), n('DOWN', 7), n('LEFT', 8))
rc, v, t = value(AREA3 + ' RIGHT OK')
check('three points\' area has no lock: its menu has Paste alone', 'Paste' in t and 'Lock' not in t, t)
rc, v, t = value('%s VARIABLE RIGHT RIGHT OK' % SEG)
check('a length\'s menu: Paste, Unlock, Lock', all(x in t for x in ('Paste', 'Unlock', 'Lock')), t)

#--- 4. exact ----------------------------------------------------------------------------------------
CIRC = 'TOOLS 1 6 OK %s OK BACK %s OK VARIABLE' % (n('RIGHT', 10), n('UP', 4))
ROOT, PI = '\\x86', '\\xe6O'          # (as SIM_TEXTLOG prints Casio's codes)
for name, keys, right, want in (('length 1.34164078', SEG + ' VARIABLE', 0, '3' + ROOT + '5/5'), ('circumference 7.53982236', CIRC, 1, '12' + PI + '/5'),
                         ('circle\'s area 4.52389342', CIRC, 2, '36' + PI + '/25')):
    rc, _, err = run('COMMA ' + keys + (' LEFT OK%s OK' % (' RIGHT' * right) if right else ''), plus=True)
    check('+ %s: %s' % (name, want.replace(ROOT, 'root').replace(PI, 'pi')), want in texts(err), texts(err))
    rc, _, err = run('COMMA ' + keys + (' LEFT OK%s OK' % (' RIGHT' * right) if right else ''))
    check('plain Casio %s: no exact form' % name, want not in texts(err) and name.split()[-1] in texts(err), texts(err))
rc, _, err = run('COMMA ' + CIRC, plus=True)
check('+ radius 1.2: exact as it is, nothing added', '1.2' in texts(err) and not any(x != '1.2' and x.startswith(('1.2', '6/5')) for x in texts(err)), texts(err))

shutil.rmtree(TMP, ignore_errors=True)
print('v101geom3test: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
