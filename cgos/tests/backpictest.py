#!/usr/bin/env python3
"""BACKPIC: Display Settings > Background, a picture of one's own behind every screen (src/backpic.c, theme_back in src/theme.c).
    tests/backpictest.py [-v] [K/N]          (K/N: 1 to 5, and that part of 6)
1. The row: Off for a new setup; no pictures in My files is said; the list has Off and the pictures, not the other files.
2. Picking a .png and a .bmp: CG100P.BGP holds the picture's own pixels, cut to the middle of 396 x 224 (against Pillow's), the row
   shows its name, the screen shows it, a restart too, also with the file gone from My files. Off: the plain screen again.
3. A picture that can't be opened: said, and the one before stays.
4. CG100P.BGP cut short, changed or with a wrong start, or missing: the plain screen, no crash. Without the Documents
   part (the lists are in it): said, and the picture of before is still shown.
5. Light, and the + off: frame for frame as without a picture. A theme chosen afterwards has it too. Picture Level: its row is there
   while a picture is on; Medium first; each choice shows another screen, stays after a restart and after Off.
6. Every theme and strength with the hardest pictures (black, white, squares of both, all colours) over the main screens: runs, and every frame passes the
   simulator's readability check as in themetest 6, with the strength's own least contrasts (sim.c theme_check).
Prints 'passed N of M'."""
import scratch
import io, os, re, shutil, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.environ.get('THEME_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
PART, PARTS = next((tuple(map(int, a.split('/'))) for a in sys.argv[1:] if re.fullmatch(r'\d+/\d+', a)), (1, 1))
W, H, HEAD = 396, 224, 64
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

def run(keys, vanilla=False, **kw):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k in ('SIM_RAD', 'SIM_LOWER')}
    env.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_LINES='1', SIM_PANEL='1')
    if vanilla: env['SIM_VANILLA'] = '1'
    env.update(kw)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=env)
    return p.returncode, p.stdout, p.stderr.decode('latin-1')
def texts(log): return re.findall(r'TEXT \d+ \d+ (.+)', log.split('KEY ')[-1])
def store(name, files={}):
    d = scratch.path(name)
    os.makedirs(os.path.join(d, 'My files'))
    for n, b in files.items(): open(os.path.join(d, 'My files', n), 'wb').write(b)
    return d
def pic(im, fmt):
    b = io.BytesIO()
    im.save(b, fmt)
    return b.getvalue()
def to565(im): return [(r >> 3) << 11 | (g >> 2) << 5 | b >> 3 for r, g, b in zip(*[iter(im.convert('RGB').tobytes())] * 3)]
def summed(px):
    a, b = 1, 0
    for v in px:
        a = (a + v) & 0xffffffff
        b = (b + a) & 0xffffffff
    return a ^ (b << 7) & 0xffffffff
def bgp(px, name=b'x.png'): return struct.pack('<III52s', 0x43474250, summed(px), 1, name) + struct.pack('<%dH' % len(px), *px)

ROUTE = 'TAN DOWN DOWN DOWN DOWN OK UP'       # System > Display Settings > Background, the last row; with a picture on that is Picture Level
ON = ROUTE + ' UP'                               # ... and this is Background
colours = Image.new('RGB', (W, H))
colours.putdata([(x * 255 // (W - 1), y * 255 // (H - 1), (x + y) * 5 & 255) for y in range(H) for x in range(W)])
wide = Image.new('RGB', (W + 100, H), (255, 0, 0))      # (its sides are cut off)
wide.paste(colours, (50, 0))

#--- 1. The row and the list
st = store('none', {'notes.txt': b'hello'})
rc, p, log = run(ROUTE, SIM_STORE=st, SIM_THEME='1')
check('a Background row, Off', rc == 0 and 'Background' in texts(log) and 'Off' in texts(log), str(texts(log)))
rc, p, log = run(ROUTE + ' OK', SIM_STORE=st, SIM_THEME='1')
check('no pictures: said', rc == 0 and 'No pictures in My files' in texts(log), str(texts(log)))
FILES = {'a.png': pic(colours, 'PNG'), 'b.bmp': pic(wide, 'BMP'), 'c.png': (lambda b: b[:41] + bytes(40) + b[81:])(pic(colours, 'PNG')), 'notes.txt': b'hello'}
st = store('list', FILES)
rc, p, log = run(ROUTE + ' OK', SIM_STORE=st, SIM_THEME='1')
t = texts(log)
check('the list: Off and the pictures only', all(n in t for n in ('Off', 'a.png', 'b.bmp', 'c.png')) and 'notes.txt' not in t, str(t))

#--- 2. Picking one
want = to565(colours)
calc = 'OK 1 FRAC 2 RIGHT PLUS SQRT 3 EXE'
plain = run(calc, SIM_THEME='1')[1]
for n, (name, downs) in enumerate((('a.png', 1), ('b.bmp', 2))):
    st = store('pick%d' % n, FILES)
    rc, p, log = run(ROUTE + ' OK' + ' DOWN' * downs + ' OK', SIM_STORE=st, SIM_THEME='1')
    check('%s picked: the row shows it' % name, rc == 0 and name in texts(log), str(texts(log)))
    f = os.path.join(st, 'CG100P.BGP')
    b = open(f, 'rb').read() if os.path.exists(f) else b''
    check('%s: the file is the picture, 396 x 224, its own colours' % name, len(b) == HEAD + W * H * 2 and list(struct.unpack('<%dH' % (W * H), b[HEAD:])) == want, len(b))
    a = run(calc, SIM_STORE=st, SIM_THEME='1')[1]
    check('%s: behind Calculate after a restart' % name, a != plain)
    shutil.rmtree(os.path.join(st, 'My files'))
    check('%s: also with it gone from My files' % name, run(calc, SIM_STORE=st, SIM_THEME='1')[1] == a)
    check('%s: another theme has it too' % name, run(calc, SIM_STORE=st, SIM_THEME='4')[1] not in (a, run(calc, SIM_THEME='4')[1]))
    rc, p, log = run(ON + ' OK UP OK', SIM_STORE=st, SIM_THEME='1')
    check('%s: Off again' % name, rc == 0 and 'Off' in texts(log) and run(calc, SIM_STORE=st, SIM_THEME='1')[1] == plain, str(texts(log)))
    if not n: shown = a

#  ... and how strong
st = store('strength', FILES)
rc, p, log = run(ROUTE, SIM_STORE=st, SIM_THEME='1')
check('no picture: no Picture Level row', 'Picture Level' not in texts(log), str(texts(log)))
run(ROUTE + ' OK DOWN OK', SIM_STORE=st, SIM_THEME='1')
rc, p, log = run(ROUTE, SIM_STORE=st, SIM_THEME='1')            # (UP from the first row: the last, now the strength)
check('a picture: Picture Level, Medium', 'Picture Level' in texts(log) and 'Medium' in texts(log), str(texts(log)))
frames = {}
for n, key, value in (('Strong', 'DOWN', 5), ('Soft', 'UP UP', 3), ('Medium', 'DOWN', 1)):
    rc, p, log = run(ROUTE + ' OK %s OK' % key, SIM_STORE=st, SIM_THEME='1')
    check('%s: the row shows it' % n, rc == 0 and n in texts(log), str(texts(log)))
    frames[n] = run(calc, SIM_STORE=st, SIM_THEME='1')[1]
    check('%s: the same as the setting %d' % (n, value), frames[n] == run(calc, SIM_STORE=st, SIM_THEME='1', SIM_BACKPIC=str(value))[1])
check('Medium is what a new picture has', frames['Medium'] == shown)
check('three different screens', len(set(frames.values())) == 3)
run(ROUTE + ' OK DOWN OK', SIM_STORE=st, SIM_THEME='1')
run(ON + ' OK UP OK', SIM_STORE=st, SIM_THEME='1')
check('Off with Strong set: the plain screen', run(calc, SIM_STORE=st, SIM_THEME='1')[1] == plain)
run(ROUTE + ' OK DOWN OK', SIM_STORE=st, SIM_THEME='1')
check('...and on again: still Strong', run(calc, SIM_STORE=st, SIM_THEME='1')[1] == frames['Strong'])

#  ... kept in CG100P.CFG's third part (settings.c, cfg3_t)
def part_sum(b, s=0x5a):
    for x in b: s = (s * 31 + x) & 0xffffffff
    return struct.pack('<I', s)
def with_cfg(name, b):
    d = store(name)
    open(os.path.join(d, 'CG100P.BGP'), 'wb').write(good)
    if b is not None: open(os.path.join(d, 'CG100P.CFG'), 'wb').write(b)
    return run(calc, SIM_STORE=d, SIM_THEME='1'), d
good = bgp(want)
cfg = open(os.path.join(st, 'CG100P.CFG'), 'rb').read()
check('the file: 128 bytes as before, then a part of its own', len(cfg) == 168 and cfg[160] >= 7 and cfg[134] == 5 and cfg[124:128] == part_sum(cfg[96:124]) and cfg[164:] == part_sum(cfg[128:161], 0x5b), cfg[96:].hex())
check('... its second copy the same', open(os.path.join(st, 'CG100P.CF2'), 'rb').read() == cfg)
check('... read again: Strong', with_cfg('cfg3', cfg)[0][1] == frames['Strong'])
for n, b in (('from before it', cfg[:128]), ('its third part cut short', cfg[:164]), ('its third part damaged', cfg[:134] + bytes([1]) + cfg[135:]), ('its third part with too many values', cfg[:160] + bytes([33, 0, 0, 0]) + part_sum(cfg[128:160] + bytes([33]), 0x5b))):
    r = with_cfg('cfg3_' + n.replace(' ', '_'), b)[0]
    check('... a file %s: no picture, nothing else lost' % n, r[0] == 0 and r[1] == plain)
run(ON + ' OK UP OK', SIM_STORE=st, SIM_THEME='1')
off = open(os.path.join(st, 'CG100P.CFG'), 'rb').read()
check('... Off: still there, and Off', len(off) == 168 and off[134] == 4 and off[164:] == part_sum(off[128:161], 0x5b), off[96:].hex())
d = store('nopic')
run('TAN DOWN DOWN DOWN DOWN OK DOWN OK DOWN OK HOME', SIM_STORE=d, SIM_THEME='1')
check('... no picture chosen yet: the file is as long as before', os.path.exists(os.path.join(d, 'CG100P.CFG')) and os.path.getsize(os.path.join(d, 'CG100P.CFG')) == 128)

#--- 3. One that can't be opened
st = store('bad', FILES)
run(ROUTE + ' OK DOWN OK', SIM_STORE=st, SIM_THEME='1')
rc, p, log = run(ON + ' OK DOWN DOWN OK', SIM_STORE=st, SIM_THEME='1')     # (from a.png, the one lit)
check('a damaged picture: said', rc == 0 and any('picture' in x.lower() for x in texts(log)), str(texts(log)))
check('...and the one before stays', run(calc, SIM_STORE=st, SIM_THEME='1')[1] == shown)

#  ... one cut short shows the rows that are there, as My files does
st = store('cut', {'c.png': (lambda b: b[:len(b) // 2])(pic(colours, 'PNG'))})
rc, p, log = run(ROUTE + ' OK DOWN OK', SIM_STORE=st, SIM_THEME='1')
check('a picture cut short: what there is of it', rc == 0 and texts(log).count('c.png') and os.path.getsize(os.path.join(st, 'CG100P.BGP')) == HEAD + W * H * 2, str(texts(log)))

#--- 4. A file that isn't whole
good = bgp(want)
def with_file(name, b):
    d = store(name)
    if b is not None: open(os.path.join(d, 'CG100P.BGP'), 'wb').write(b)
    return run(calc, SIM_STORE=d, SIM_THEME='1', SIM_BACKPIC='1')
check('a whole file is shown', with_file('whole', good)[1] == shown)
for i, (what, b) in enumerate((('none', None), ('empty', b''), ('cut short', good[:-2]), ('only its start', good[:HEAD]), ('one bit changed', good[:9000] + bytes([good[9000] ^ 1]) + good[9001:]),
                               ('a wrong start', b'XXXX' + good[4:]), ('too long', good + b'\0\0'))):
    r = with_file('broken%d' % i, b)
    check('the file %s: the plain screen' % what, r[0] == 0 and r[1] == plain)

#--- 4b. Without the Documents part, which has the two lists: said, nothing changes, and the picture of before is still shown
d = store('nopart', {'a.png': pic(colours, 'PNG')})
open(os.path.join(d, 'CG100P.BGP'), 'wb').write(good)
no = dict(SIM_STORE=d, SIM_NOPART='docs')
check('no Documents part: the picture is shown', run(calc, SIM_THEME='1', SIM_BACKPIC='1', **no)[1] == shown)
for what, keys, v in (('Background', ROUTE, '0'), ('Background, a picture on', ON, '1'), ('Picture Level', ROUTE, '1')):
    r, r2 = run(keys + ' OK', SIM_THEME='1', SIM_BACKPIC=v, **no), run(keys + ' OK AC', SIM_THEME='1', SIM_BACKPIC=v, **no)
    said = texts(r[2])
    if VERB: print('     ', said)
    check('no Documents part: %s says so' % what, r[0] == r2[0] == 0 and "Can't open Documents" in said, str(said))
check('no Documents part: the picture\'s file is as it was', open(os.path.join(d, 'CG100P.BGP'), 'rb').read() == good)

#--- 5, 6. Light, the + off, every theme
# 6. MEMKEEP: a part that finds no memory takes the picture's: the app goes on over the plain page, HOME has the picture again
d = store('lowmem')
open(os.path.join(d, 'CG100P.BGP'), 'wb').write(bgp(to565(colours)))
low = lambda keys, on='1': run(keys, SIM_STORE=d, SIM_BACKPIC=on, SIM_THEME='22')[:2]
check('its memory taken in an app: the plain page there', low('1 1 LOWMEM 2')[1] == low('1 1 2', '0')[1] != low('1 1 2')[1])
check('... HOME has it again', low('1 1 LOWMEM 2 HOME')[1] == low('1 1 2 HOME')[1] != low('1 1 2 HOME', '0')[1])
check('... and the app after that', low('1 1 LOWMEM 2 HOME 1 3')[1] == low('1 1 2 HOME 1 3')[1])
check('no picture to take: nothing changes', low('1 1 LOWMEM 2 HOME', '0') == low('1 1 2 HOME', '0'))
r = subprocess.run([SIM, '--palettes'], capture_output=True).stdout.decode('latin-1')
NAMES = [l[4:].split('|')[1] for l in r.splitlines() if l.startswith('PAL ')]
check('the themes are listed', len(NAMES) >= 12, len(NAMES))
squares = Image.new('RGB', (W, H))
squares.putdata([(255,) * 3 if (x // 3 + y // 3) & 1 else (0,) * 3 for y in range(H) for x in range(W)])
PICS = [('black', Image.new('RGB', (W, H))), ('white', Image.new('RGB', (W, H), (255,) * 3)), ('squares', squares), ('colours', colours)]
ST = {}
for n, im in PICS:
    ST[n] = store('hard-' + n)
    open(os.path.join(ST[n], 'CG100P.BGP'), 'wb').write(bgp(to565(im)))
SCREENS = [('HOME', ''), ('Calculate', calc + ' SIN 3 0 EXE 2 POW'), ('Settings', 'OK SETTINGS'), ('Catalog', 'OK CATALOG'), ('Search', 'SHIFT CATALOG'), ('Equation', '2'),
           ('Graph', '5 XTT SQUARE MINUS 2 EXE SIN XTT EXE'), ('Distribution', '3'), ('Statistics', '4 1 EXE 2 EXE 3 EXE'), ('Display Settings', ROUTE)]
def same(a):
    (n, keys), vanilla, light = a
    kw = {'SIM_THEME': '0'} if light else {}
    x = run(keys, vanilla, SIM_STORE=ST['squares'], SIM_BACKPIC='1', **kw)
    y = run(keys, vanilla, SIM_STORE=store('same%d%d%s' % (vanilla, light, n)), **kw)
    return x[0] == y[0] == 0 and (x[1] == y[1] or n == 'Display Settings' and not vanilla)     # (its row shows the name)
def hard(a):
    t, (v, vn), pn, (sn, keys) = a
    lg = scratch.path('log-%d-%d-%s-%s' % (t, v, pn, sn))
    rc = run(keys, SIM_STORE=ST[pn], SIM_BACKPIC=str(v), SIM_THEME=str(t), SIM_THEMECHECK='1', SIM_THEMELOG=lg)[0]
    bad = open(lg).read().strip() if os.path.exists(lg) else ''
    return t, vn, pn, sn, rc == 0 and not bad, bad[:200]
with ThreadPoolExecutor(int(os.environ.get('CG_JOBS', 6))) as ex:
    js = [(s, v, l) for s in SCREENS for v, l in ((False, True), (True, False))]
    for (s, v, l), ok in zip(js, ex.map(same, js)): check('%s: as without a picture: %s' % ('the + off' if v else 'Light', s[0]), ok)
    for t, vn, pn, sn, ok, bad in ex.map(hard, [(t, v, n, s) for t in range(1, len(NAMES)) for v in ((3, 'Soft'), (1, 'Medium'), (5, 'Strong')) for n, _ in PICS for s in SCREENS][PART - 1::PARTS]):
        check('%s / %s / %s / %s: readable' % (NAMES[t], vn, pn, sn), ok, bad)
print('passed %d of %d' % (passed, total))
