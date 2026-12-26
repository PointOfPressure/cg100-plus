#!/usr/bin/env python3
"""v110implicit: contact sheets of the job's screens, 3 across, each captioned (curves: main's and this build's side
by side; daily: HOME, the power-off effect and the start-up, main's against this build's, pixel for pixel).
    tests/v110implicitsheets.py OUTDIR [--sim SIM] [--main MAINSIM]"""
import io, os, sys, subprocess, tempfile, shutil
import scratch
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
SIM = os.path.join(HERE, '../sim/build/sim')
MAIN = None
for flag in ('--sim', '--main'):
    if flag in args:
        i = args.index(flag)
        if flag == '--sim': SIM = args[i + 1]
        else: MAIN = os.path.abspath(args[i + 1])
        del args[i:i + 2]
SIM = os.path.abspath(SIM)
OUT = args[0]
X, Y, EQ = 'XTT', 'ALPHA MINUS', 'SHIFT LPAR'
SYM = 'CATALOG UP EXE UP EXE' + ' DOWN' * 5
LT, GT_, LE = SYM + ' EXE', SYM + ' DOWN EXE', SYM + ' DOWN DOWN EXE'
GR = ' NEXTTAB OK'
CIRC = X + ' SQUARE PLUS ' + Y + ' SQUARE ' + EQ + ' 9 EXE'
XY4 = X + ' ' + Y + ' ' + EQ + ' 4 EXE'
CUB = Y + ' SQUARE ' + EQ + ' ' + X + ' POW 3 RIGHT MINUS ' + X + ' EXE'
SC = 'SIN ' + X + ' RPAR ' + EQ + ' COS ' + Y + ' RPAR EXE'
ELL = X + ' SQUARE FRAC 4 RIGHT PLUS ' + Y + ' SQUARE FRAC 9 RIGHT '
NODE = Y + ' SQUARE ' + EQ + ' ' + X + ' SQUARE LPAR ' + X + ' PLUS 1 RPAR EXE'
TAN = Y + ' MINUS TAN ' + X + ' RPAR ' + EQ + ' 0 EXE'
DBL = 'LPAR ' + X + ' MINUS ' + Y + ' RPAR SQUARE ' + EQ + ' 0 EXE'
TWO = X + ' SQUARE PLUS ' + Y + ' SQUARE ' + LT + ' 9 EXE ' + Y + ' ' + GT_ + ' ' + X + ' EXE'
L = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR', L='RPAR',
         M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
def word(w): return ' '.join(L[c] for c in w.upper())
R = lambda n: ' '.join(['RIGHT'] * n)
CURVES = [('x^2+y^2=9', CIRC), ('xy=4', XY4), ('y^2=x^3-x', CUB), ('sin x=cos y', SC), ('x^2/4+y^2/9<=1 (typed <=)', ELL + LE + ' 1 EXE'),
          ('y^2=x^2(x+1): the node', NODE), ('y-tan x=0: poles', TAN), ('(x-y)^2=0: a double line', DBL),
          ('x^2+y^2=0: one point', X + ' SQUARE PLUS ' + Y + ' SQUARE ' + EQ + ' 0 EXE')]
SHEETS = {
    'curves': [x for c, k in CURVES for x in (('main: ' + c, 'gt', k + GR, {}, MAIN), ('v110implicit: ' + c, 'gt', k + GR, {}, None))],
    'regions': [
        ('Function tab: typed with SHIFT ( and CATALOG', 'gt', TWO + ' ' + ELL + LE + ' 1 EXE', {}),
        ('x^2/4+y^2/9<=1', 'gt', ELL + LE + ' 1 EXE' + GR, {}),
        ('x^2+y^2<9, y>x: Intersection', 'gt', TWO + ' SETTINGS 4 1 BACK' + GR, {}),
        ('x^2+y^2<9, y>x: Union', 'gt', TWO + ' SETTINGS 4 2 BACK' + GR, {}),
        ('y<x^2 typed: a y1< row', 'gt', Y + ' ' + LT + ' ' + X + ' SQUARE EXE' + GR, {}),
        ('Settings > Ineq Region Type', 'gt', 'SETTINGS 4', {}),
        ('an Equation row: TOOLS', 'gt', CIRC + ' UP TOOLS', {}),
        ('TOOLS > Change Symbol', 'gt', CIRC + ' UP TOOLS 2', {}),
        ('Change Symbol <=: shaded', 'gt', CIRC + ' UP TOOLS 2 5 BACK' + GR, {}),
    ],
    'trace-gsolve': [
        ('Trace: the circle from its top', 'gt', CIRC + GR + ' TOOLS 3', {}),
        ('RIGHT x48: stops on ROOT (3,0)', 'gt', CIRC + GR + ' TOOLS 3 ' + R(48), {}),
        ('Settings > Derivative: dy/dx', 'gt', CIRC + ' SETTINGS 5 BACK' + GR + ' TOOLS 3 ' + R(5), {}),
        ('Trace y^2=x^3-x, RIGHT x10: its MAX', 'gt', CUB + GR + ' TOOLS 3 ' + R(10), {}),
        ('Graph Solve > Root', 'gt', CIRC + GR + ' TOOLS 2 1', {}),
        ('Graph Solve > Maximum', 'gt', CIRC + GR + ' TOOLS 2 2', {}),
        ('x-Cal Y=1', 'gt', CIRC + GR + ' TOOLS 2 7 1 EXE', {}),
        ('Intersection with y=x', 'gt', CIRC + ' ' + X + ' EXE' + GR + ' TOOLS 2 4', {}),
        ('two Equation rows: xy=2 and the circle', 'gt', X + ' ' + Y + ' ' + EQ + ' 2 EXE ' + CIRC + GR + ' TOOLS 2 4 RIGHT', {}),
    ],
    'themes': [
        ('Dark', 'gt', TWO + ' SETTINGS 4 2 BACK' + GR, {'SIM_THEME': 'Dark'}),
        ('Casio Unlocked', 'gt', TWO + ' SETTINGS 4 2 BACK' + GR, {'SIM_THEME': 'Casio Unlocked'}),
        ('Midnight, Trace', 'gt', CIRC + GR + ' TOOLS 3 ' + R(10), {'SIM_THEME': 'Midnight'}),
        ('Full Screen', 'gt', TWO + ' SETTINGS 4 2 BACK' + GR, {'SIM_FULL': '1'}),
        ('Full Screen, Dark', 'gt', SC + GR, {'SIM_FULL': '1', 'SIM_THEME': 'Dark'}),
        ('+ off (SIM_VANILLA): main\'s Graph&Table', 'gt', CIRC + GR, {'SIM_VANILLA': '1'}),
    ],
    'found': [
        ('HOME search CIRCLE', 'os', 'CATALOG ' + word('circle'), {}),
        ('its EXE', 'os', 'CATALOG ' + word('circle') + ' UP EXE', {}),
        ('HOME search INEQUALITY', 'os', 'CATALOG ' + word('inequality'), {}),
        ('Help: Graph&Table', 'calc', 'SHIFT TOOLS OK ' + R(5) + ' DOWN' * 10, {'SIM_HELP': '1'}),
        ('from HOME: 5, typed, drawn', 'os', '5 ' + X + ' SQUARE PLUS ' + Y + ' SQUARE ' + LT + ' 9 EXE' + GR, {}),
        ('+ off: no Circle, Inequality', 'os', 'CATALOG ' + word('circle'), {'SIM_VANILLA': '1'}),
    ],
}

def render(job):
    cap, app, keys, extra = job[:4]
    sim = job[4] if len(job) > 4 and job[4] else SIM
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    tmp = tempfile.mkdtemp()
    e.update(SIM_APP=app, SIM_RAD='1', SIM_STORE=tmp, **extra)
    try:
        p = subprocess.run([sim] + keys.split(), capture_output=True, timeout=300, env=e)
        return Image.open(io.BytesIO(p.stdout)).convert('RGB')
    except Exception:
        return Image.new('RGB', (396, 224), (255, 0, 0))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

def sheet(name, ims, caps, cols=3):
    w = max(i.size[0] for i in ims); h = max(i.size[1] for i in ims)
    rows = (len(ims) + cols - 1) // cols
    s = Image.new('RGB', (cols * (w + 8) + 8, rows * (h + 24) + 8), (200, 200, 200))
    d = ImageDraw.Draw(s)
    for i, (im, c) in enumerate(zip(ims, caps)):
        x, y = 8 + (i % cols) * (w + 8), 8 + (i // cols) * (h + 24)
        d.text((x, y), c, fill=(0, 0, 0))
        s.paste(im, (x, y + 16))
    s.save(os.path.join(OUT, name + '.png'))
    print(name, len(ims))

os.makedirs(OUT, exist_ok=True)
for name, jobs in SHEETS.items():
    if name == 'curves' and not MAIN: continue
    with ThreadPoolExecutor(16) as ex:
        ims = list(ex.map(render, jobs))
    sheet(name, ims, [j[0] for j in jobs], 2 if name == 'curves' else 3)

# daily screens: the power-off effect (frames 0, 30, 60, the end), ON's first frame and HOME, main's and this build's
def daily(sim):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    d = tempfile.mkdtemp()
    e.update(SIM_APP='os', SIM_RAD='1', SIM_FRAMEDIR=d, SIM_STORE=d)
    try:
        p = subprocess.run([sim, 'wait=100', 'SHIFT', 'AC', 'wait=3000', 'ON', 'wait=1500'], capture_output=True, timeout=300, env=e)
        fr = {}
        for f in os.listdir(d):
            if f.endswith('.ppm'):
                n, what = f[:-4].split('-', 1)
                fr[int(n)] = (what, Image.open(os.path.join(d, f)).convert('RGB'))
        pick = lambda n: fr[n][1] if n in fr else Image.new('RGB', (396, 224), (255, 0, 0))
        first = lambda what: next((fr[n][1] for n in sorted(fr) if fr[n][0] == what), None)
        last_off = max((n for n in fr if fr[n][0].startswith('off')), default=0)
        end = Image.open(io.BytesIO(p.stdout)).convert('RGB').resize((396, 224)) if p.stdout else pick(-1)
        return [pick(0), pick(30), pick(60), pick(last_off), first('cg-wake') or pick(-1), end]
    finally:
        shutil.rmtree(d, ignore_errors=True)
if MAIN:
    COLS = ['SHIFT AC: frame 0', 'frame 30', 'frame 60', 'off', 'ON: first frame', 'HOME']
    a, b = daily(MAIN), daily(SIM)
    same = [ImageChops.difference(x, y).getbbox() is None for x, y in zip(a, b)]
    caps = ['main: ' + c for c in COLS] + ['v110implicit: %s (%s)' % (c, 'same as main' if s else 'DIFFERS') for c, s in zip(COLS, same)]
    sheet('daily', a + b, caps, 6)
    print('daily: same as main:', same)
