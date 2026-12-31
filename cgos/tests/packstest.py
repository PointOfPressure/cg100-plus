#!/usr/bin/env python3
"""packstest: the packed text and code (LATE, SHARE and HEAP in CMakeLists.txt) in the built add-ins, on Casio's OS in the emulator.
    tests/packstest.py [-v]
1. build     cgos/build-cg/cgos.map and CGOS.g3a: the packs' pages are past the largest image and end before the RAM the program leaves
             alone, 15 KB of static RAM are left, the loader copies the add-in to RAM, no pack in the linked file twice
2. normal    CGOS.g3a in cgemu: every frame is the simulator's, where nothing is packed: through HOME's search, from the subjects' icons without a
             search before, and with the keys pressed at once after a start (nothing unpacked by then: job imp2's latetest had
             these); and in one session HOME, a calculation, Question, Chemistry, off and on, and both again
3. giac      the same with giac's file in storage: the same session shows the same frames
Without the emulator, the OS or a build its cases fail (v101emu.py and v1giactest.py say what they need)"""
import io, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or V: print('ok  ' if ok else 'FAIL', name, info if not ok else '')
def read(p):
    try: return open(p, encoding='latin-1').read()
    except OSError: return ''

# --- 1. build
mp = read('../build-cg/cgos.map')
at = {n: int(a, 16) for a, n in re.findall(r'^\s+0x0*([0-9a-f]+)\s+(_far_ram|_far_end|_euram)\b', mp, re.M)}
check('build: the packs start past the largest image (0x370000) and have at most 1 MiB', at.get('_far_ram') == 0x00680000 < at.get('_far_end', 0) <= 0x00780000, at)
check('build: 15 KB of static RAM are left', 0 < at.get('_euram', 0) <= 0x08180000 - 15 * 1024, hex(at.get('_euram', 0)))
sys.path.insert(0, '../tools')
import packcore
g = len(packcore.unpack(open('../CGOS.g3a', 'rb').read())) if os.path.exists('../CGOS.g3a') else 0       # (V210PACK: as it is once it runs)
check('build: the loader copies the add-in to RAM (%d B of code, %d at most)' % (g - 0x7000, 0x370000), 0 < g - 0x7000 <= 0x370000)

# --- 2. normal
import emustore
import v101emu as E
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
word = lambda w: ['DOT' if c == ' ' else LET[c] for c in w]
CHEM = ['LEFT'] * 4                     # (its icon, from HOME's first)
SESSION = [('HOME', []), ('1+2', ['1', '1', 'PLUS', '2', 'EXE']), ('a question found by its name', ['HOME', 'CATALOG'] + word('PULLEY') + ['EXE']),
           ('Chemistry', ['HOME'] + CHEM + ['OK', 'OK']), ('its first form', ['OK']), ('Chemistry, then a question again', ['HOME', 'CATALOG'] + word('PULLEY') + ['EXE'])]
AGAIN = [('off and on: HOME', ['HOME', 'OFFON']), ('then a question', ['CATALOG'] + word('PROJECTILE') + ['EXE']), ('then Chemistry', ['HOME', 'OK'])]
# name: the keys to each frame
RUNS = {
    'search': [('TITRATION in the search', ['CATALOG'] + word('TITRATION')), ('its form', ['EXE'])],
    'search-bio': [('MITOTIC in the search', ['CATALOG'] + word('MITOTIC')), ('its form', ['EXE'])],
    'database': [('the subjects', CHEM), ('Chemistry', ['OK']), ('its first topic', ['OK']), ('its first form', ['OK'])],
    'database-cs': [('Computer Science: the number tools', ['LEFT', 'LEFT', 'OK', 'OK']), ('its first form', ['OK']), ('its example', ['TOOLS', 'OK']), ('the result', ['UP', 'OK'])],
    'database-bio': [('Biology lit', CHEM + ['LEFT']), ('Biology', ['OK']), ('its first topic', ['OK'])],
    # an off draws its frames over the packs: what is open must have its tables again after ON
    'off: catalog': [('Catalog', ['1', '1', 'SHIFT', 'CATALOG']), ('Catalog, off and on, a row down', ['OFFON', 'DOWN'])],
    'off: search': [('PULL in the search', ['CATALOG'] + word('PULL')), ('PULLEY in the search, off and on in it', ['OFFON'] + word('EY'))],
    'off: tool': [('a number tool\'s form', ['LEFT', 'LEFT', 'OK', 'OK', 'OK']), ('its form, off and on, its example', ['OFFON', 'TOOLS', 'OK']), ('its form: the result', ['UP', 'OK'])],
    # from a start with nothing unpacked: the keys come while the first of it still is
    'at once: question': [('PULLEY typed at once in the search', ['CATALOG'] + word('PULLEY')), ('its form', ['EXE'])],
    'at once: search': [('MASS typed at once in the search', ['CATALOG'] + word('MASS')), ('the first found', ['EXE'])],
    'at once: calculate': [('1+2 typed at once', ['1', '1', 'PLUS', '2', 'EXE'])],
    'session': SESSION + AGAIN,
}
START = 450        # ms from the loader's EXE to the first key: HOME has just come up
SIMENV = dict({k: v for k, v in os.environ.items() if not k.startswith('SIM_')}, SIM_HOMEQ='0', SIM_SEARCHES='0')       # (the tour's keys leave Question off HOME; V210FINDIT: a new CG100+ says which key searches)
from PIL import Image, ImageChops
def ppm(keys):
    """the simulator's picture (off and on show HOME as it was: HOME itself)"""
    return Image.open(io.BytesIO(subprocess.run(['../sim/build/sim'] + [k for k in keys if k != 'OFFON'], capture_output=True, env=dict(SIMENV, SIM_APP='os')).stdout)).convert('RGB')
def frames(name):
    # ('at once': CG100+ left and started again from the loader's list, the first key as soon as HOME is there)
    once = name.startswith('at once')       # (six and a half keys a second)
    steps = ['HOME', 'wait=300', 'TOOLS', 'wait=500', 'OK', 'wait=3000', 'press=EXE', 'wait=%d' % START] if once else []
    for i, (_, k) in enumerate(RUNS[name]):
        for q in k: steps += ['down=' + q, 'wait=60', 'up=' + q, 'wait=90'] if once else ['SHIFT', 'press=AC', 'wait=6000', 'press=ON', 'wait=4000'] if q == 'OFFON' else [q, 'wait=250']
        steps += ['wait=1200', 'shot=' + E.shot('packs-%s-%d' % (name, i))]
    E.drv('load=' + st, *steps)
def crop(im, w, n):
    # (5 bits a colour; the box alone of the search; not what is lit on HOME after the off; the cursors blink: Calculate's, a form's)
    im = im.point(lambda q: q >> 3)
    if 'Chemistry' in w or 'form' in w: im.paste((0, 0, 0), (180, 24, 200, 184))
    if 'on: HOME' in w: im.paste((0, 0, 0), (0, 26, 384, 212)) if n else None
    return im.crop((11, 29, 371, 206) if 'search' in w else (0, 0, 384, 66 if '1+2' in w else 212))
if E.missing() or not os.path.exists(E.NORMAL):
    for n in RUNS:
        for w, _ in RUNS[n]: check('normal: %s: %s' % (n, w), False, 'not here: %s' % (E.missing() or E.NORMAL))
else:
    E.build()
    os.makedirs(os.path.join(E.WORK, 'shots'), exist_ok=True)
    st = E.installed(E.NORMAL, 'packs', E.TOUR_START_OFF)
    with ThreadPoolExecutor(4) as ex: list(ex.map(frames, RUNS))
    for n in RUNS:
        keys = []
        for i, (w, k) in enumerate(RUNS[n]):
            keys += k
            p = E.shot('packs-%s-%d' % (n, i))
            a = Image.open(p).convert('RGB') if os.path.exists(p) else None
            s = ppm(keys) if keys else ppm(['HOME'])      # (the driver's picture starts 4 rows above the simulator's)
            box = ImageChops.difference(crop(a.crop((0, 4, 384, 216)), w, n), crop(s.crop((0, 0, 384, 212)), w, n)).getbbox() if a and a.size == s.size == (384, 216) else 'no frame'
            # (V200CARET: the search's cursor blinks too, a column of 2 in its top line)
            if box and 'search' in w and box[2] - box[0] <= 2 and box[1] >= 2 and box[3] <= 24: box = None
            check('normal: %s: %s' % (n, w), box is None, box)

# --- 3. giac: the same keys with giac's file in storage and without
VG = os.path.expanduser('~/dev/cg100/v1giac')
CGEMU, FLASH, MPM = VG + '/cgemu', VG + '/flash-storage.bin', os.path.expanduser('~/dev/cu-loader-flash3/build/mpm.bin')
OUT = os.path.join(HERE, 'out', 'packs')
BOTH = {'giac': E.GIAC, 'normal': E.NORMAL}
def session(which):
    os.makedirs(OUT, exist_ok=True)
    from onbcfg import seen_cfg
    steps = []
    for i, (_, k) in enumerate(RUNS['session']):
        for q in k: steps += ['SHIFT', 'AC', 'wait=6000', 'ON', 'wait=4000'] if q == 'OFFON' else [q]
        steps += ['wait=1500', 'panel=%s/%s-%d.png' % (OUT, which, i)]
    for i in range(len(RUNS['session'])):
        p = '%s/%s-%d.png' % (OUT, which, i)
        if os.path.exists(p): os.remove(p)
    return emustore.cgemu(steps, BOTH[which], [(MPM, 'mpm.bin'), (seen_cfg(), 'CG100P.CFG')])
if not all(os.path.exists(p) for p in (CGEMU, FLASH, MPM, E.GIAC, E.NORMAL)):
    for w, _ in RUNS['session']: check('giac: ' + w, False, 'not here')
else:
    with ThreadPoolExecutor(2) as ex: list(ex.map(session, BOTH))
    seen = set()
    for i, (w, k) in enumerate(RUNS['session']):
        a, b = [Image.open(p).convert('RGB') if os.path.exists(p) else None for p in ('%s/%s-%d.png' % (OUT, x, i) for x in ('giac', 'normal'))]
        cut = lambda im: im.crop((0, 0, im.width, 70)) if '1+2' in w else im
        box = ImageChops.difference(cut(a), cut(b)).getbbox() if a and b and a.size == b.size else 'no frame'
        check('giac: %s: as without it' % w, box is None, box)
        if a: seen.add(a.tobytes())
    check('giac: the frames differ from each other', len(seen) >= len(RUNS['session']) - 2, len(seen))
print('passed %d of %d' % (passed, total))
