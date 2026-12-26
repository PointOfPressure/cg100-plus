#!/usr/bin/env python3
"""v110trace: contact sheets of the job's screens (Trace's stops, Key Points, search and help), 3 across, each captioned.  tests/v110tracesheets.py OUTDIR [--sim SIM]"""
import io, os, sys, subprocess, tempfile, shutil
import scratch
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
SIM = os.path.join(HERE, '../sim/build/sim')
if '--sim' in args:
    i = args.index('--sim'); SIM = args[i + 1]; del args[i:i + 2]
SIM = os.path.abspath(SIM)
OUT = args[0]
GR = ' NEXTTAB OK'
C3 = 'XTT POW 3 RIGHT MINUS XTT EXE' + GR
TAN = 'TAN XTT RPAR EXE' + GR
RAT = 'LPAR 2 XTT PLUS 1 RPAR DIV LPAR XTT MINUS 3 RPAR EXE' + GR
LN = 'SHIFT EXP XTT RPAR EXE' + GR
TWO = 'XTT SQUARE EXE XTT PLUS 2 EXE' + GR
MEET2 = 'SIN XTT RPAR EXE COS XTT RPAR EXE' + GR
XEXP = 'XTT EXP MINUS XTT RIGHT EXE' + GR
TWOP = '1 DIV LPAR XTT SQUARE MINUS 4 RPAR EXE' + GR
KP = ' TOOLS 2 UP OK'
def lst(vals): return ' '.join(' '.join('DOT' if c == '.' else 'MINUS' if c == '-' else c for c in v) + ' EXE' for v in vals)
D1 = 'RIGHT LEFT ' + lst('12345678') + ' RIGHT ' + lst('24545789') + ' LEFT' + ' UP' * 8
D2 = 'RIGHT LEFT ' + lst(['-3', '-2', '-1', '0', '1', '2', '3', '4']) + ' RIGHT ' + lst(['7', '2', '-1', '-3', '-2', '1', '5', '11']) + ' LEFT' + ' UP' * 8
REG = ' NEXTTAB PGUP PGUP OK 1 DOWN OK %d NEXTTAB'
def sgraph(n): return D2 + ' NEXTTAB PGUP PGUP OK 2 DOWN OK OK' + ' DOWN' * n + ' OK NEXTTAB TOOLS 2'
R = lambda n: ' '.join(['RIGHT'] * n)
L = lambda n: ' '.join(['LEFT'] * n)
SHEETS = {
    'trace': [
        ('Trace x^3-x: starts on (0,0)', 'gt', C3 + ' TOOLS 3', {}),
        ('RIGHT x6: stops on the MIN, exact', 'gt', C3 + ' TOOLS 3 ' + R(6), {}),
        ('RIGHT once more: Casio\'s 3-dot step', 'gt', C3 + ' TOOLS 3 ' + R(7), {}),
        ('tan x: the asymptote x=pi/2', 'gt', TAN + ' TOOLS 3 ' + R(16), {}),
        ('x e^-x: MAX at (1, e^-1)', 'gt', XEXP + ' TOOLS 3 ' + R(10), {}),
        ('sin x and cos x: INTSECT', 'gt', MEET2 + ' TOOLS 3 ' + R(8), {}),
        ('Full Screen', 'gt', C3 + ' TOOLS 3 ' + R(6), {'SIM_FULL': '1'}),
        ('Dark', 'gt', C3 + ' TOOLS 3 ' + R(6), {'SIM_THEME': 'Dark'}),
        ('+ off (SIM_VANILLA): Casio\'s Trace', 'gt', C3 + ' TOOLS 3 ' + R(6), {'SIM_VANILLA': '1'}),
    ],
    'keypoints': [
        ('Graph Solve: Key Points last', 'gt', C3 + ' TOOLS 2 UP', {}),
        ('Key Points: x^3-x', 'gt', C3 + KP, {}),
        ('(2x+1)/(x-3): asymptotes', 'gt', RAT + KP, {}),
        ('tan x', 'gt', TAN + KP, {}),
        ('ln x', 'gt', LN + KP, {}),
        ('1/(x^2-4)', 'gt', TWOP + KP, {}),
        ('x e^-x', 'gt', XEXP + KP, {}),
        ('two graphs: Select graph', 'gt', TWO + ' TOOLS 2 UP OK', {}),
        ('two graphs: x^2', 'gt', TWO + KP + ' OK', {}),
        ('Not Found', 'gt', 'SQRT XTT MINUS 1 0 0 RIGHT EXE' + GR + KP, {}),
        ('Full Screen', 'gt', C3 + KP, {'SIM_FULL': '1'}),
        ('Dark', 'gt', C3 + KP, {'SIM_THEME': 'Dark'}),
        ('OLED', 'gt', RAT + KP, {'SIM_THEME': 'OLED'}),
    ],
    'find': [
        ('Search KEY', 'calc', '1 SHIFT CATALOG LPAR SQUARE MINUS', {}),
        ('EXE: where it is', 'calc', '1 SHIFT CATALOG LPAR SQUARE MINUS EXE', {}),
        ('Help: Graph&Table', 'calc', 'SHIFT TOOLS OK ' + R(5), {'SIM_HELP': '1'}),
    ],
}

def render(job):
    cap, app, keys, extra = job
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    tmp = tempfile.mkdtemp()
    e.update(SIM_APP=app, SIM_RAD='1', SIM_STORE=tmp, **extra)
    try:
        p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=300, env=e)
        return Image.open(io.BytesIO(p.stdout)).convert('RGB')
    except Exception:
        return Image.new('RGB', (396, 224), (255, 0, 0))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

os.makedirs(OUT, exist_ok=True)
for name, jobs in SHEETS.items():
    with ThreadPoolExecutor(16) as ex:
        ims = list(ex.map(render, jobs))
    w, h = ims[0].size
    cols = 3
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (w + 8) + 8, rows * (h + 24) + 8), (200, 200, 200))
    d = ImageDraw.Draw(sheet)
    for i, (im, job) in enumerate(zip(ims, jobs)):
        x, y = 8 + (i % cols) * (w + 8), 8 + (i // cols) * (h + 24)
        d.text((x, y), job[0], fill=(0, 0, 0))
        sheet.paste(im, (x, y + 16))
    sheet.save(os.path.join(OUT, name + '.png'))
    print(name, len(ims))
