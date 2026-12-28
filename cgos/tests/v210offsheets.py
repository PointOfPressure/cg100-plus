#!/usr/bin/env python3
"""V210OFF: the GIFs and sheets in docs/shots/v210off-private/ (REPORT-v210off-private.md).
  python3 tests/v210offsheets.py [OLDSIM]      OLDSIM: a simulator built before the job (now against new)
A frame of the simulator is 16 ms; a GIF counts in 10 ms, and viewers show 20 at the least: at real speed every fifth frame is left out
(five of 16 are four of 20), four times slower they are all there."""
import io, sys
import scratch
from PIL import Image, ImageDraw, ImageFont
from v200animlib import *
import v200animlib as L
OUT = HERE + '/../../docs/shots/v210off-private'
OLD = sys.argv[1] if len(sys.argv) > 1 else None
os.makedirs(OUT, exist_ok=True)
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
BG, FG = (24, 24, 28), (235, 235, 240)
TH = ('Amber', 'OLED', 'Light', 'Femboy Dark')
im = lambda b: Image.open(io.BytesIO(b)).convert('RGB')
KEYS = 'OK 1 DIV 3 EXE SQRT 5 0 EXE 7 POW 3 EXE SHIFT AC'


def own_file():
    """one's own: a ball that grows"""
    d = tempfile.mkdtemp()
    for i in range(12):
        f = Image.new('RGB', (396, 224), (0, 0, 30)); g = ImageDraw.Draw(f); r = 9 * i + 3
        g.ellipse((198 - r, 112 - r, 198 + r, 112 + r), fill=(250, 140 + 5 * i, 40))
        f.save(d + '/%02d.png' % i)
    subprocess.run([sys.executable, HERE + '/../tools/mkanim.py', d, d + '/A.CGA', '--fps', '20'], check=True, stdout=subprocess.DEVNULL)
    b = open(d + '/A.CGA', 'rb').read()
    shutil.rmtree(d)
    return {'My files/POWEROFF.CGA': b, 'My files/STARTUP.CGA': b}


FILES = dict(own_file(), **owner('Alex Morgan', 'Year 13'))


def off(j):
    s, e, th = j[:3]
    return [b for w, b in frames(KEYS, th, s, e, files=FILES if s in (6, 7) else None)[0] if w.startswith('off-')]


def start(j):
    s, th = j
    return [b for w, b in frames('IDLE RIGHT', th, 1, 0, s, files=FILES, SIM_POWERON='1')[0] if w == 'start-anim']


def four(name, parts, first, last):
    """the four themes beside each other, each frame 16 ms; first, last: ms its first and last picture stay"""
    n = max(map(len, parts))
    big = []
    for i in range(n):
        s = Image.new('RGB', (396 * 2 + 4, (224 + 20) * 2), BG)
        d = ImageDraw.Draw(s)
        for k, f in enumerate(parts):
            x, y = k % 2 * 400, k // 2 * 244
            d.text((x + 4, y + 2), TH[k], font=FONT, fill=FG)
            s.paste(im(f[min(i, len(f) - 1)]), (x, y + 20))
        big.append(s)
    for tag, fr in (('', [(f, 20) for i, f in enumerate(big) if i % 5 != 3 or i == n - 1]), ('-slow', [(f, (60, 60, 70)[i % 3]) for i, f in enumerate(big)])):
        fr = [(f, first if i == 0 else last if i == len(fr) - 1 else t) for i, (f, t) in enumerate(fr)]
        p = [f.quantize(255, dither=Image.Dither.NONE) for f, _ in fr]
        p[0].save('%s/%s%s.gif' % (OUT, name, tag), save_all=True, append_images=p[1:], duration=[t for _, t in fr], loop=0, disposal=1)
        print(name + tag, len(p), os.path.getsize('%s/%s%s.gif' % (OUT, name, tag)) // 1024, 'KB')


def rows(name, lines, w=198):
    """a line each: (label, frames)"""
    h, n = w * 224 // 396, max(len(f) for _, f in lines)
    s = Image.new('RGB', (n * (w + 4) + 4, len(lines) * (h + 22) + 4), BG)
    d = ImageDraw.Draw(s)
    for y, (t, f) in enumerate(lines):
        d.text((5, y * (h + 22) + 3), t, font=FONT, fill=FG)
        for i, b in enumerate(f): s.paste(im(b).resize((w, h), Image.LANCZOS), (4 + i * (w + 4), y * (h + 22) + 20))
    s.save(OUT + '/' + name, optimize=True)
    print(name, s.size, os.path.getsize(OUT + '/' + name) // 1024, 'KB')


STY = {1: 'cg100', 3: 'your-screen', 6: 'name', 7: 'your-own-file'}
J = [(s, e, th) for s in STY for e in (0, 1) for th in TH]
R = dict(zip(J, par(off, J)))
for s in STY:
    for e in (0, 1): four('off-%s-%s' % (STY[s], EFFECTS[e].lower()), [R[s, e, th] for th in TH], 700, 900)
JS = [(s, th) for s in (1, 2, 3, 4) for th in TH]
S = dict(zip(JS, par(start, JS)))
for s, n in ((1, 'cg100'), (2, 'fade'), (3, 'crt'), (4, 'your-own-file')): four('start-' + n, [S[s, th] for th in TH], 300, 1200)

# as the picture closes: from the first frame that moves
def closing(f):
    k = next((i for i in range(len(f)) if f[i] != f[0]), 0)
    return [f[0]] + [f[min(k + i, len(f) - 1)] for i in (1, 3, 5, 7, 9, 13, 17, 24)]


rows('off-crt-themes.png', [('%s, CRT, %s' % (OFF_STYLES[s], th), closing(R[s, 0, th])) for th in TH for s in (1, 3, 6)])
rows('start-themes.png', [('Start-up %s, %s' % (STARTS[s], th), [S[s, th][min(i, len(S[s, th]) - 1)] for i in (n0 + k * n1 for k in range(9))]) for th in TH for s, n0, n1 in ((1, 6, 5), (3, 1, 3))])
# the settings page: its small picture, and as it plays when a choice was made
D = 'TAN DOWN DOWN DOWN DOWN OK DOWN DOWN DOWN OK'
J9 = [(th, s, k, e) for th in ('Amber', 'Light') for s, k, e in ((1, '', 0), (3, '', 0), (6, '', 0), (6, ' OK', 0), (6, ' DOWN OK', 1))]
P9 = par(lambda j: run(D + j[2], 1, j[0], shots=True, files=FILES, SIM_OFFSTYLE=str(j[1]), SIM_OFFFX=str(j[3])).shots[-1], J9)
s9 = Image.new('RGB', (5 * 400 + 4, 2 * 228 + 4), BG)
for i, b in enumerate(P9): s9.paste(im(b), (4 + i % 5 * 400, 4 + i // 5 * 228))
s9.save(OUT + '/settings.png', optimize=True)
if OLD:
    new, L.SIM = L.SIM, OLD
    O = [(4, 0, 'Amber'), (3, 0, 'Amber'), (6, 0, 'Amber'), (3, 0, 'Light'), (4, 2, 'Amber'), (4, 4, 'Amber')]
    F = par(off, O)
    L.SIM = new
    names = {4: 'Theme', 5: 'Minimal', 3: 'Your Screen', 6: 'Name'}
    fx = ['CRT', 'Fade', 'Shutter', 'Dissolve', 'Glitch', 'Rings']
    was = lambda i: ('2.0.0: %s, %s, %s' % (names[O[i][0]], fx[O[i][1]], O[i][2]), closing(F[i]))
    now = lambda s, th: ('now: %s, CRT, %s' % (OFF_STYLES[s], th), closing(R[s, 0, th]))
    rows('now-against-new.png', [('the standard, as it was and is: CG100+, CRT', closing(R[1, 0, 'Amber'])), was(1), now(3, 'Amber'), was(2), now(6, 'Amber'), was(3), now(3, 'Light'),
                                 was(0), was(4), was(5)])
shutil.rmtree(L.TMP, True) if hasattr(L, 'TMP') else None
