#!/usr/bin/env python3
"""v110learn: contact sheets of the job's screens, 3 across, each captioned (Database > Formulae's pages, the unit
circle and the exact values, the rows that open a screen, themes, search; daily: HOME, the power-off effect and the
start-up, main's against this build's, pixel for pixel).
    tests/v110learnsheets.py OUTDIR [--sim SIM] [--main MAINSIM]"""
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
L = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR', L='RPAR',
         M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
def word(w): return ' '.join('DOT' if c == ' ' else L[c] for c in w.upper())
D = lambda n: ' '.join(['DOWN'] * n)
R = lambda n: ' '.join(['RIGHT'] * n)
F = 'SQRT DOWN DOWN DOWN OK'                     # HOME > Database > Formulae
BOOK, KNOW, GCSE, CIRC, EXACT = F + ' EXE', F + ' DOWN EXE', F + ' DOWN DOWN EXE', F + ' DOWN DOWN DOWN EXE', F + ' UP EXE'
def page(name, keys, rows, step):
    return [('%s, row %d lit' % (name, k + 1), 'os', keys + ' ' + D(k), {}) for k in range(0, rows, step)]
SHEETS = {
    'database': [
        ('HOME > Database (SQRT): + on', 'os', 'SQRT', {}),
        ('DOWN x3: Formulae', 'os', 'SQRT DOWN DOWN DOWN', {}),
        ('OK: the Formulae list', 'os', F, {}),
        ('+ off (SIM_VANILLA): main\'s Database', 'os', 'SQRT', {'SIM_VANILLA': '1'}),
        ('+ off, DOWN x3', 'os', 'SQRT DOWN DOWN DOWN', {'SIM_VANILLA': '1'}),
        ('the Formulae list, Exact Values lit', 'os', F + ' UP', {}),
    ],
    'booklet': page('Booklet', BOOK, 60, 5),
    'mustknow': page('Must Know', KNOW, 66, 5),
    'gcse': page('GCSE', GCSE, 18, 3),
    'circle': [
        ('Unit Circle: 30 (as it opens)', 'os', CIRC, {}),
        ('RIGHT x4: 120', 'os', CIRC + ' ' + R(4), {}),
        ('225 typed', 'os', CIRC + ' 2 2 5 EXE', {}),
        ('300 typed', 'os', CIRC + ' 3 0 0 EXE', {}),
        ('90: tan undefined', 'os', CIRC + ' 9 0 EXE', {}),
        ('UP x3: 33 (not special: approx)', 'os', CIRC + ' UP UP UP', {}),
        ('a digit: the angle asked', 'os', CIRC + ' 1 3', {}),
        ('TOOLS', 'os', CIRC + ' TOOLS', {}),
        ('TOOLS > Radian: pi/3', 'os', CIRC + ' TOOLS 2 RIGHT RIGHT', {}),
        ('Radian: 7pi/6', 'os', CIRC + ' TOOLS 2 ' + R(8), {}),
        ('Radian: 2 typed', 'os', CIRC + ' TOOLS 2 2 EXE', {}),
        ('Calculate in Radian: opens in Radian', 'os', CIRC, {'SIM_RAD': '1'}),
        ('Exact Values (Degree)', 'os', EXACT, {}),
        ('Exact Values, TOOLS > Radian', 'os', EXACT + ' TOOLS 2', {}),
        ('the circle\'s TOOLS > Exact Values', 'os', CIRC + ' TOOLS 3', {}),
    ],
    'opens': [
        ('Booklet: binomial row', 'os', BOOK, {}),
        ('OK: Solve a Question, Binomial Expansion', 'os', BOOK + ' EXE', {}),
        ('BACK: the same row', 'os', BOOK + ' EXE BACK', {}),
        ('Booklet: Newton-Raphson row', 'os', BOOK + ' ' + D(25), {}),
        ('OK: Equation\'s Newton-Raphson', 'os', BOOK + ' ' + D(25) + ' EXE', {}),
        ('Booklet: arithmetic series: OK', 'os', BOOK + ' DOWN DOWN DOWN EXE', {}),
        ('Must Know: line row', 'os', KNOW + ' ' + D(9), {}),
        ('OK: Lines and Points', 'os', KNOW + ' ' + D(9) + ' EXE', {}),
        ('GCSE: Two Events A, B', 'os', GCSE + ' UP EXE', {}),
    ],
    'themes': [
        ('Dark: Booklet', 'os', BOOK + ' DOWN DOWN', {'SIM_THEME': 'Dark'}),
        ('Dark: Unit Circle', 'os', CIRC + ' 1 2 0 EXE', {'SIM_THEME': 'Dark'}),
        ('Dark: Exact Values', 'os', EXACT, {'SIM_THEME': 'Dark'}),
        ('OLED: Must Know', 'os', KNOW + ' UP', {'SIM_THEME': 'OLED'}),
        ('Casio Unlocked: Unit Circle', 'os', CIRC + ' 2 1 0 EXE', {'SIM_THEME': 'Casio Unlocked'}),
        ('Midnight: Database', 'os', 'SQRT DOWN DOWN DOWN', {'SIM_THEME': 'Midnight'}),
        ('Full Screen: Booklet', 'os', BOOK, {'SIM_FULL': '1'}),
        ('Full Screen: Unit Circle', 'os', CIRC + ' 3 1 5 EXE', {'SIM_FULL': '1'}),
        ('Full Screen, Dark: Exact Values', 'os', EXACT, {'SIM_FULL': '1', 'SIM_THEME': 'Dark'}),
    ],
    'found': [
        ('HOME search FORMULA', 'os', 'CATALOG ' + word('formula'), {}),
        ('its EXE: the Formulae list', 'os', 'CATALOG ' + word('formula') + ' EXE', {}),
        ('HOME search UNIT CIRCLE', 'os', 'CATALOG ' + word('unit circle'), {}),
        ('HOME search EXACT VALUES', 'os', 'CATALOG ' + word('exact values'), {}),
        ('HOME search EXACT: solve() first, as main', 'os', 'CATALOG ' + word('exact'), {}),
        ('HOME search GCSE', 'os', 'CATALOG ' + word('gcse'), {}),
        ('Calculate SHIFT CATALOG MUST KNOW', 'calc', 'SHIFT CATALOG ' + word('must know'), {}),
        ('Help (SHIFT TOOLS): Database', 'calc', 'SHIFT TOOLS OK ' + R(7), {'SIM_HELP': '1'}),
        ('+ off: Calculate SHIFT CATALOG FORMULA', 'calc', 'SHIFT CATALOG ' + word('formula'), {'SIM_VANILLA': '1'}),
    ],
}

def render(job):
    cap, app, keys, extra = job[:4]
    sim = job[4] if len(job) > 4 and job[4] else SIM
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    tmp = tempfile.mkdtemp()
    e.update(SIM_APP=app, SIM_STORE=tmp, **extra)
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
    with ThreadPoolExecutor(16) as ex:
        ims = list(ex.map(render, jobs))
    sheet(name, ims, [j[0] for j in jobs], 3)

# daily screens: the power-off effect (frames 0, 30, 60, the end), ON's first frame and HOME, main's and this build's
def daily(sim):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    d = tempfile.mkdtemp()
    e.update(SIM_APP='os', SIM_FRAMEDIR=d, SIM_STORE=d)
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
    caps = ['main: ' + c for c in COLS] + ['v110learn: %s (%s)' % (c, 'same as main' if s else 'DIFFERS') for c, s in zip(COLS, same)]
    sheet('daily', a + b, caps, 6)
    print('daily: same as main:', same)
