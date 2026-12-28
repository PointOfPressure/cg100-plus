#!/usr/bin/env python3
"""The pictures of docs/reports/REPORT-v210glide.md: tests/v210glideshots.py FOLDER (strip.png, topics.gif, search.gif, title.gif, places.png)"""
import scratch
import sys
where, sys.argv = sys.argv[1], ['x', 'none']
import os
where = os.path.abspath(where)
os.makedirs(where, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v210glidetest.py')).read().split("if want('time')")[0])
from PIL import Image
pic = lambda b: Image.frombytes('RGB', (W, H), b)


def film(name, r, wait=900):
    """the panel as it was, in time: a picture every third step (GIFs have hundredths of a second)"""
    l = [(r.ev[a], s) for a, s in zip(r.at, r.shots)]
    first = next(i for i, (e, _) in enumerate(l) if e[0] == 'SLIDE')
    ims, ms = [l[first - 1][1]], [400]
    k = 0
    for (e, s), n in zip(l[first:], l[first + 1:] + [None]):
        k += 1
        t = (n[0][-1] if n and n[0][0] == 'SLIDE' else e[-1] + wait) - e[-1]
        if t > 100 or k % 3 == 0:
            ims.append(s)
            ms.append(t + 32 if t > 100 else 50)
    ims = [pic(s).quantize(32, dither=Image.Dither.NONE) for s in ims]
    ims[0].save('%s/%s.gif' % (where, name), save_all=True, append_images=ims[1:], duration=ms, loop=0, optimize=False)


r = topics('DOWN PAUSE=4600')
film('topics', r)
s = [i for i, a in enumerate(r.at) if r.ev[a][0] == 'SLIDE']
n = next(k for k, i in enumerate(s) if r.ev[r.at[i]][5] == r.ev[r.at[i]][6])
x, y, w, h = r.ev[r.at[s[0]]][1:5]
pick = [s[0] - 1] + [s[n * k // 6] for k in range(1, 7)] + [s[n + 1]]
strip_ = Image.new('RGB', (W, 26 * len(pick)), (128, 128, 128))
for k, i in enumerate(pick): strip_.paste(pic(r.shots[i]).crop((0, y - 2, W, y + 20)), (0, 26 * k + 2))
strip_.resize((2 * W, 52 * len(pick)), Image.NEAREST).save(where + '/strip.png')
film('search', run('SHIFT CATALOG ' + T('natural frequency') + ' DOWN PAUSE=7000', theme='Femboy Dark', **N))
film('title', topics('DOWN OK PAUSE=6000'))
st = tempfile.mkdtemp()
run('XTT SQUARE ' + 'PLUS 1 ' * 30 + 'EXE HOME', app='gt', store=st, shots=False)
os.makedirs(st + '/My files')
open(st + '/My files/The products of vectors in 3D space.txt', 'w').write('x\n')
rows = [run('1 AC VARIABLE DOWN OK PAUSE=1000', app='calc', store=st, theme='Dark'),
        run('NEXTTAB OK PAUSE=900', app='memory', store=st, theme='Light'),
        run('2 1 XTT SQUARE PLUS 6 6 5 XTT PLUS ' + '1 XTT PLUS ' * 12 + '3 TOOLS PAUSE=1200', app='calc', theme='Ocean'),
        run('SHIFT CATALOG ' + T('natural frequency') + ' DOWN PAUSE=1400', theme='Pride', **N)]
sheet = Image.new('RGB', (2 * W + 8, (H + 8) * len(rows) - 8), (128, 128, 128))
for j, r in enumerate(rows):
    s = [i for i, a in enumerate(r.at) if r.ev[a][0] == 'SLIDE']
    for k, i in enumerate((s[0] - 1, s[-1]) if s else (-1, -1)): sheet.paste(pic(r.shots[i]), (k * (W + 8), j * (H + 8)))
sheet.save(where + '/places.png')
