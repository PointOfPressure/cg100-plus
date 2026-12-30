#!/usr/bin/env python3
"""V110CONIC: Conic Graphs (HOME badge 8) against OS 02.20, every pixel in RGB565.
    v101conictest.py [-v] [word ...]      -v: side-by-side sheets in conform/v101conic

References:
  the scrape (ref/scrape, "Conic Graphs/...", 124 frames, keys from HOME). Its wf1 frames and a few survey ones
    were taken with values and a View Window left from an earlier visit (K=-2, H=1; x 0 .. 90): those differ.
  v101conic_ref/: the emulator's OS 02.20 (cgemu --os, 21 Dec 2026): all 30 forms: Setup, View Window, the graph,
    Trace, every Graph Solve item with and without its coordinates, Modify, Zoom, Sketch, Pan, Settings,
    coefficients of every size. keys.json gives each one's keys from HOME and its picture (equal ones share one).
Masked: the text cursor and the trace pointer's middle pixel (both blink on the OS)."""
import json, sys, numpy as np, subprocess, io, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from ref_index import scrape
from conform import cursor_mask, list_strip_mask
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = 'sim/sim'
env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
env.update(SIM_APP='os', SIM_VANILLA='1', SIM_RAD='1', SIM_LOWER='0')
words = sys.argv[1:]
sheet = '-v' in words
words = [w for w in words if w != '-v']

def q(im):
    a = np.asarray(im, int)
    return np.stack([a[..., 0] >> 3, a[..., 1] >> 2, a[..., 2] >> 3], axis=2)

cases, skipped = [], []
if not os.path.isfile('ref/scrape/index.json'):
    skipped.append('ref/scrape/index.json (private OS 02.20 frames absent here)')
for x in scrape('Conic Graphs/'):
    if x['path'].startswith('Conic Graphs/'):
        cases.append((x['path'][len('Conic Graphs/'):], x['keys'], 'ref/scrape/frames/%s.png' % x['frame']))
for n, v in sorted(json.load(open('v101conic_ref/keys.json')).items()):
    ref = 'v101conic_ref/%s.png' % v['png']
    if os.path.isfile(ref):
        cases.append(('os/' + n, v['sim'].split(), ref))
    else:
        skipped.append(ref)
cases = [c for c in cases if not words or any(w in c[0] for w in words)]

def one(c):
    name, keys, ref = c
    r = subprocess.run([SIM] + keys, capture_output=True, env=env, timeout=120)
    if r.returncode or not r.stdout:
        return name, -1, 'sim failed %s %s' % (r.returncode, r.stderr[-300:])
    imb = Image.open(io.BytesIO(r.stdout)).convert('RGB')
    ima = Image.open(ref).convert('RGB').crop((0, 0, 384, 216))
    d = (q(ima) != q(imb)).any(axis=2)
    d &= ~list_strip_mask(d)
    if d.any():
        ka, kb = ((np.asarray(i) < 8).all(axis=2) for i in (ima, imb))
        d &= ~(cursor_mask(ka) | cursor_mask(kb))
    a = np.asarray(ima).astype(int)
    pink = (a == [248, 0, 248]).all(axis=2)
    for y, x in zip(*np.nonzero(d)):          # the pointer's middle: pink above, below, left and right of it
        if 0 < y < 215 and 0 < x < 383 and pink[y - 1, x] and pink[y + 1, x] and pink[y, x - 1] and pink[y, x + 1] \
           and a[y, x].min() >= 248 or (pink[y, x] and 0 < y < 215 and 0 < x < 383 and pink[y - 1:y + 2, x].all() and pink[y, x - 1:x + 2].all()):
            d[y, x] = False
    n = int(d.sum())
    if sheet and n:
        s = Image.new('RGB', (1160, 216), (255, 0, 255))
        s.paste(ima, (0, 0)); s.paste(imb, (388, 0))
        dd = np.asarray(imb).copy(); dd[d] = (255, 128, 0)
        s.paste(Image.fromarray(dd), (776, 0))
        os.makedirs('conform/v101conic', exist_ok=True)
        s.save('conform/v101conic/' + name.replace('/', '_').replace('>', '') + '.png')
    if not n: return name, 0, ''
    ys, xs = np.nonzero(d)
    return name, n, 'x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max())

with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, cases))
for name, n, info in res:
    if n: print('%-44s %d  %s' % (name, n, info))
print('v101conictest: passed %d of %d frames identical (%d pixels differ)' % (sum(n == 0 for _, n, _ in res), len(res), sum(max(n, 0) for _, n, _ in res)))
if skipped:
    print('v101conictest: %d private reference inputs unavailable and excluded from the score (%s)'
          % (len(skipped), skipped[0]))
