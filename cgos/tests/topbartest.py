#!/usr/bin/env python3
"""The top bar as a new CG100+ has it: Top Bar on Light Tint and Hide on Scroll on (src/settings.c, settings_default_topbar), and what
this version adds to src/topbar.c: a flag theme's stripes stay whole on it. The rest of the bar is in v200dimtest's parts bar and hide.
    tests/topbartest.py [-v]          Prints 'passed N of M'."""
import scratch
import io, os, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.environ.get('THEME_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

def run(keys, app='calc', theme='Light', store=None, vanilla=False, **more):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP=app, SIM_STORE=store or scratch.tempfile.mkdtemp(), SIM_PANEL='1', SIM_FULLDEF='1', SIM_THEME=theme, SIM_NEWBAR='1')
    env.update({k: str(v) for k, v in more.items()})
    if vanilla: env['SIM_VANILLA'] = '1'
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=env)
    return Image.open(io.BytesIO(p.stdout)).convert('RGB') if p.stdout else None

HIST = '1 PLUS 2 EXE SQRT 8 EXE 7 MUL 6 EXE SIN 3 0 RPAR EXE'
UP = HIST + ' UP UP UP'
def bar(im): return im.crop((0, 0, 396, 23))
def colours(im, y0, y1): return {im.getpixel((x, y)) for x in range(396) for y in range(y0, y1)}

new, solid = run(HIST), run(HIST, SIM_TOPBAR=0, SIM_BARHIDE=0)
check('new: the history shows under the bar', new and len(colours(new, 0, 21)) > len(colours(solid, 0, 21)))
check('new: the same as Light Tint chosen', bar(new).tobytes() == bar(run(HIST, SIM_TOPBAR=1)).tobytes() != bar(run(HIST, SIM_TOPBAR=2)).tobytes())
a, b = run(UP), run(UP, SIM_BARHIDE=0)
check('new: the bar goes while the history is looked through', bar(a).tobytes() != bar(b).tobytes() and a.crop((0, 23, 396, 224)).tobytes() == b.crop((0, 23, 396, 224)).tobytes())
check('new: SHIFT brings it back', bar(run(UP + ' SHIFT')).tobytes() == bar(run(UP + ' SHIFT', SIM_BARHIDE=0)).tobytes())
check('the + off: solid', bar(run(HIST, vanilla=True)).tobytes() == bar(run(HIST, vanilla=True, SIM_TOPBAR=0, SIM_BARHIDE=0)).tobytes())
st = scratch.tempfile.mkdtemp()
run('TAN DOWN DOWN DOWN DOWN OK ' + 'UP ' * 6 + 'OK UP OK', app='os', store=st)          # (System > Display Settings > Top Bar: Solid)
check('System: Solid (Casio) is saved', bar(run(HIST, store=st)).tobytes() == bar(solid).tobytes())
for t in ('Trans', 'Lesbian', 'Bi', 'Pride'):          # (Nonbinary's bars are the flag, with no stripes)
    c, d = run(HIST, theme=t), run(HIST, theme=t, SIM_TOPBAR=0)
    check('%s: the flag under the bar is whole' % t, c.crop((0, 21, 396, 23)).tobytes() == d.crop((0, 21, 396, 23)).tobytes())
    check('%s: the page is the same' % t, c.crop((0, 23, 396, 224)).tobytes() == d.crop((0, 23, 396, 224)).tobytes())

# the mix is kept from frame to frame: only pixels that changed are mixed again, and what is kept is what a fresh mix gives (SIM_BARMIX: topbar.c)
def mixes(keys, **more):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP='os', SIM_STORE=scratch.tempfile.mkdtemp(), SIM_FULLDEF='1', SIM_NEWBAR='1', SIM_BARMIX='1', **more)
    e = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=env).stderr.decode('latin1')
    return [tuple(map(int, l.split()[1:])) for l in e.splitlines() if l.startswith('BARMIX')]
ALL = 23 * 396
WALKS = {'Calculate': '1 ' + UP + ' DOWN DOWN SHIFT ALPHA TOOLS DOWN BACK SETTINGS DOWN BACK 3 EXE', 'Statistics': '4 1 EXE 2 EXE 3 EXE UP UP RIGHT TOOLS BACK NEXTTAB OK BACK',
         'Graph': '5 XTT SQUARE EXE NEXTTAB EXE RIGHT LEFT UP DOWN PLUS MINUS TOOLS BACK', 'System': 'TAN DOWN DOWN DOWN DOWN DOWN DOWN UP OK DOWN BACK BACK', 'HOME': 'DOWN DOWN RIGHT UP TOOLS BACK SHIFT CATALOG Q U A D DOWN BACK'}
for look in (1, 2):
    for n, k in WALKS.items():
        m = mixes(k, SIM_TOPBAR=str(look))
        check('kept mix: %s, %s: every frame is what a fresh mix gives' % (n, ('', 'Light Tint', 'Dark Tint')[look]), len(m) > 5 and not any(b for _, b in m), m)
m = mixes('RIGHT LEFT RIGHT LEFT')
check('kept mix: a key on HOME mixes nothing again', len(m) >= 5 and m[0][0] == ALL and not any(a for a, _ in m[1:]), m)

# the busy icon of a file being written: CG100+'s own on this bar, on its tint; the OS's is a black box
def busy(**more):
    d = scratch.tempfile.mkdtemp()
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP='os', SIM_STORE=scratch.tempfile.mkdtemp(), SIM_PANEL='1', SIM_NEWBAR='1', SIM_BUSYSHOT=d, **more)
    subprocess.run([SIM] + 'BACK OK 1 PLUS 2 EXE SHIFT EXP10 PAUSE=2500'.split(), capture_output=True, timeout=120, env=env)
    f = sorted((x for x in os.listdir(d) if x[:-4].isdigit()), key=lambda x: int(x[:-4]))
    return Image.open(os.path.join(d, f[0])).convert('RGB').crop((360, 5, 390, 27)) if f else None
b, w = busy(), busy(SIM_TOPBAR='0', SIM_BARHIDE='0')
px = list(b.get_flattened_data() if hasattr(b, "get_flattened_data") else b.getdata()) if b else []
check('busy: the ring is on the tint, no black box', px and px.count((0, 0, 0)) == 0 and 25 < sum(min(p) > 200 for p in px) < 420, b and sorted(b.getcolors())[-4:])
check("busy: on the solid bar it is the OS's own", not w or not any(min(w.getpixel((x, y))) > 200 for x in range(30) for y in range(22)), w)
print('passed %d of %d' % (passed, total))
