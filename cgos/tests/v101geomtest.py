#!/usr/bin/env python3
"""V110GEOM: Geometry (HOME badge G) against OS 02.20, every pixel in RGB565.
    v101geomtest.py [-v] [word ...]      -v: side-by-side sheets in conform/v101geom

References:
  the scrape (ref/scrape, "Geometry/...", 130 frames, keys from HOME): the drawing screen, Tools and every
    submenu with its tool picture, Settings and its lists, the measurement box (VARIABLE). The scrape left
    the box up from survey/tab0/variable-no-popup on (HOME and back keeps it): those replay after VARIABLE.
  v101geom_ref/: the emulator's OS 02.20 (cgemu --os, 21 Dec 2026), drawing and measuring: keys.json
    gives each one's keys (the emulator's HOME is US: Geometry is DOWN DOWN DOWN RIGHT RIGHT OK there,
    COMMA here). V101GEOM2 added anim_*: TOOLS > Animate (Add, Trace, Edit Animations and its dialogs,
    Add/Display Table, the box's ^ menu, Go at 150 ms to 12 s after the key: the emulator's wait=, the
    sim's PAUSE=)."""
import json, sys, numpy as np, subprocess, io, os
from PIL import Image
from ref_index import scrape
from conform import cursor_mask, list_strip_mask
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = 'sim/sim'
env = dict(os.environ, SIM_APP='os', SIM_VANILLA='1')       # (the + has its own screens: v200geomboxtest)
for k in ('SIM_STORE', 'SIM_THEME', 'SIM_FULL', 'SIM_SLOW', 'SIM_LOWER'):
    env.pop(k, None)
words = sys.argv[1:]
sheet = '-v' in words
words = [w for w in words if w != '-v']

def q(im):
    a = np.asarray(im, int)
    return np.stack([a[..., 0] >> 3, a[..., 1] >> 2, a[..., 2] >> 3], axis=2)

entries = [x for x in scrape('Geometry/') if x['path'].startswith('Geometry/')]
BOX_FROM = 'survey/tab0/variable-no-popup'
cases, box, skipped = [], False, []
for x in entries:
    name = x['path'][len('Geometry/'):]
    if name == BOX_FROM:
        box = True
    if name.startswith('survey2'):
        box = False
    keys = x['keys']
    if box and name != BOX_FROM:
        keys = ['COMMA', 'VARIABLE', 'HOME'] + keys
    cases.append((name, keys, 'ref/scrape/frames/%s.png' % x['frame']))
if not os.path.isfile('ref/scrape/index.json'):
    skipped.append('ref/scrape/index.json (private OS 02.20 frames absent here)')
if os.path.exists('v101geom_ref/keys.json'):
    extra = json.load(open('v101geom_ref/keys.json'))
    for n, v in sorted(extra.items()):
        ref = 'v101geom_ref/%s.png' % n
        if os.path.isfile(ref):
            cases.append(('os/' + n, v['sim'].split(), ref))
        else:
            skipped.append(ref)

good = tot = pixels = 0
for name, keys, ref in cases:
    if words and not any(w in name for w in words):
        continue
    r = subprocess.run([SIM] + keys, capture_output=True, env=env, timeout=30)
    if r.returncode or not r.stdout:
        print('%-44s sim failed %s %s' % (name, r.returncode, r.stderr[-300:])); tot += 1; continue
    imb = Image.open(io.BytesIO(r.stdout)).convert('RGB')
    ima = Image.open(ref).convert('RGB')
    d = (q(ima) != q(imb)).any(axis=2)
    d &= ~list_strip_mask(d)
    n = int(d.sum())
    tot += 1; good += n == 0; pixels += n
    if n:
        ys, xs = np.nonzero(d)
        print('%-44s %d  x %d-%d y %d-%d' % (name, n, xs.min(), xs.max(), ys.min(), ys.max()))
    if sheet and n:
        s = Image.new('RGB', (1160, 216), (255, 0, 255))
        s.paste(ima, (0, 0)); s.paste(imb, (388, 0))
        dd = np.asarray(imb).copy(); dd[d] = (255, 128, 0)
        s.paste(Image.fromarray(dd), (776, 0))
        os.makedirs('conform/v101geom', exist_ok=True)
        s.save('conform/v101geom/' + name.replace('/', '_').replace('>', '') + '.png')
print('v101geomtest: passed %d of %d frames identical (%d pixels differ)' % (good, tot, pixels))
if skipped:
    print('v101geomtest: %d private reference inputs unavailable and excluded from the score (%s)'
          % (len(skipped), skipped[0]))
