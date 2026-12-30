#!/usr/bin/env python3
"""V110MYTHEME: the contact sheets in docs/shots/v110mytheme/ (REPORT-v110mytheme.md).  python3 tests/v110mythemesheets.py"""
import glob, io, os, shutil, subprocess, tempfile
import scratch
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
SIM, OUT = HERE + '/../sim/build/sim', HERE + '/../../docs/shots/v110mytheme'
K = ['background', 'text', 'primary', 'secondary', 'accent']
def thm(n, c): return 'name=%s\n' % n + ''.join('%s=#%s\n' % kv for kv in zip(K, c.split()))
MINE = thm('Ocean', '081828 e0f0ff 103050 0a2038 40c0f0') + thm('Bubblegum', 'fff0f6 3c143c d6336c 7048e8 f06595') + thm('Reactor', '101418 d8ffe0 0b3d2e 053c5a 00ff00')
WILD = thm('AllGrey', '808080 7f7f7f 808080 818181 808080') + thm('Red', 'ff0000 00ff00 0000ff ffff00 ff00ff') + thm('BlueYellow', '0000ff ffff00 00ffff ff0000 00ff00') \
    + thm('MidBlue', '4060a0 ffffff 203060 8090c0 f0a020') + thm('AllWhite', 'ffffff ' * 5) + thm('Yellow', 'ffff00 0000ff ff0000 00ff00 ffffff')


def run(it):
    name, keys, env = it
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    st = tempfile.mkdtemp()
    f = env.pop('thm', MINE)
    if f:
        open(st + '/CG100P.THM', 'w').write(f)
    e.update(SIM_APP='os', SIM_RAD='1', SIM_HOMEQ='0', SIM_STORE=st)
    e.update(env)
    p = subprocess.run([SIM] + (keys.split() or ['wait=1']), capture_output=True, env=e, timeout=120)
    shutil.rmtree(st, True)
    return name, Image.open(io.BytesIO(p.stdout)).convert('RGB')


def sheet(out, items, cols=3):
    with ThreadPoolExecutor(12) as ex:
        paste(out, list(ex.map(run, items)), cols)


def paste(out, r, cols):
    w, h = r[0][1].size
    s = Image.new('RGB', (cols * (w + 8), -(-len(r) // cols) * (h + 22)), (70, 70, 70))
    d = ImageDraw.Draw(s)
    for i, (n, im) in enumerate(r):
        x, y = i % cols * (w + 8), i // cols * (h + 22)
        d.text((x + 3, y + 3), n, fill=(255, 255, 255))
        s.paste(im, (x, y + 18))
    s.save(OUT + '/' + out, optimize=True)


os.makedirs(OUT, exist_ok=True)
L = 'TAN DOWN DOWN DOWN DOWN OK DOWN OK'
N = L + ' UP OK'
sheet('editor.png', [('Theme list, none of your own', L, {'thm': ''}), ('New Theme lit', L + ' UP', {'thm': ''}), ('Edit Theme', N, {'thm': ''}),
    ('Background', N + ' OK', {'thm': ''}), ('Primary, moved on the wheel', N + ' DOWN DOWN OK LEFT LEFT LEFT DOWN DOWN DOWN DOWN DOWN MINUS MINUS', {'thm': ''}), ('typing a number', N + ' OK 0 8 1', {'thm': ''}),
    ('text too close to the page', N + ' DOWN OK XTT XTT XTT XTT XTT XTT', {'thm': ''}), ('Tools', N + ' TOOLS', {'thm': ''}), ('Copy Colours From', N + ' TOOLS 2', {'thm': ''}),
    ('Name', N + ' UP OK', {'thm': ''}), ('BACK after a change', N + ' OK 0 8 1 8 2 8 OK BACK', {'thm': ''}), ('saved, in use', N + ' OK 0 8 1 8 2 8 OK BACK OK', {'thm': ''})])
sheet('list-and-file.png', [('themes from CG100P.THM', L, {}), ('Tools on your own', L + ' UP TOOLS', {}), ('Tools on a built-in one', L + ' TOOLS', {}), ('Theme Files', L + ' TOOLS 2', {}),
    ('Delete', L + ' UP TOOLS 3', {}), ('a bad line in the file', L, {'thm': MINE + 'colour=red\n'}), ('8 in the file', L, {'thm': MINE * 3}), ('a seventh', L + ' UP UP UP UP UP UP UP OK', {'thm': MINE * 2}),
    ('Opening Animations', 'TAN DOWN DOWN DOWN DOWN OK UP UP UP UP', {})])
SCR = [('HOME', ''), ('popup', '1 TOOLS'), ('list', 'TAN DOWN DOWN DOWN'), ('Calculate', '1 1 FRAC 2 RIGHT PLUS SQRT 3 EXE'), ('graph', 'RIGHT RIGHT RIGHT RIGHT OK XTT SQUARE MINUS 2 EXE DOWN OK OK'), ('Statistics', '4')]
for out, f, names in (('screens-nice.png', MINE, ('Ocean', 'Bubblegum', 'Reactor')), ('screens-wild.png', WILD, ('AllGrey', 'Red', 'BlueYellow', 'MidBlue', 'AllWhite', 'Yellow'))):
    sheet(out, [('%s: %s' % (n, s), k, {'thm': f, 'SIM_THEME': n}) for n in names for s, k in SCR], 6)
import sys
sys.argv = ['x']
_src = open(HERE + '/v110finsheets.py').read().split("def shot(")[0]        # its key sequences (SCR); it changes to tests/
OUT = os.path.abspath(OUT); SIM = os.path.abspath(SIM)
_ns = {'__file__': HERE + '/v110finsheets.py'}
exec(_src, _ns)
F = _ns['SCR']
NEW = [('Financial', F['list']), ('answer', F['answer']), ('graph', F['compound graph']), ('table', F['table']), ('Geometry', 'COMMA TOOLS 1 2 OK RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT DOWN DOWN DOWN DOWN DOWN OK BACK LEFT LEFT LEFT LEFT LEFT UP UP UP OK VARIABLE RIGHT OK LEFT LEFT OK RIGHT OK RIGHT RIGHT OK'), ('its menu', 'COMMA TOOLS')]
sheet('screens-new-apps.png', [('%s: %s' % (n, s), k, {'thm': f, 'SIM_THEME': n}) for n, f in (('Bubblegum', MINE), ('Reactor', MINE), ('MidBlue', WILD), ('Yellow', WILD)) for s, k in NEW], 6)
sheet('preview.png', [('Preview: ' + n, N + ' TOOLS 1' + ' OK' * i, {'thm': ''}) for i, n in enumerate(('HOME', 'a popup', 'a list'))] + [('Full Screen: Edit Theme', N, {'SIM_FULL': '1', 'thm': ''}), ('Full Screen: colour', N + ' OK', {'SIM_FULL': '1', 'thm': ''}), ('Full Screen: Theme Files', L + ' TOOLS 2', {'SIM_FULL': '1'})])
fr = []
for t, k in (('Light', '1 TOOLS'), ('Ocean', '4 HOME')):
    d, st = tempfile.mkdtemp(), tempfile.mkdtemp()
    open(st + '/CG100P.THM', 'w').write(MINE)
    e = {x: v for x, v in os.environ.items() if not x.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_RAD='1', SIM_HOMEQ='0', SIM_STORE=st, SIM_THEME=t, SIM_MENUANIM='1', SIM_ANIMDIR=d, SIM_ANIMMS='16')
    subprocess.run([SIM] + k.split(), capture_output=True, env=e)
    fs = sorted(glob.glob(d + '/*.ppm'))[1:]
    fr += [('%s, step %d' % (t, i + 1), Image.open(f).convert('RGB')) for i, f in enumerate(fs[:14])]
    shutil.rmtree(d, True)
    shutil.rmtree(st, True)
paste('animation-steps.png', fr, 7)
