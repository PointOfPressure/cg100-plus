#!/usr/bin/env python3
"""V200ANIM: the contact sheets and GIFs of the menus in docs/shots/v200anim/ (REPORT-v200anim.md; the power-off's: v210offsheets.py).  python3 tests/v200animsheets.py [name ...]
The simulator's frames at the calculator's own times (a step 20 ms, a GIF's finest; the calculator: 8 to 16)."""
import io, sys
import scratch
from PIL import Image, ImageDraw, ImageFont
from v200animlib import *
OUT = HERE + '/../../docs/shots/v200anim'
ONLY = sys.argv[1:]
os.makedirs(OUT, exist_ok=True)
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
BG, FG = (24, 24, 28), (235, 235, 240)
im = lambda b: Image.open(io.BytesIO(b)).convert('RGB')


def want(n):
    return not ONLY or any(o in n for o in ONLY)


def sheet(name, rows, n=9, w=198):
    """rows: [(label, frames)]: n of each, evenly"""
    h = w * 224 // 396
    s = Image.new('RGB', (n * (w + 4) + 4, len(rows) * (h + 24) + 4), BG)
    d = ImageDraw.Draw(s)
    for y, (t, f) in enumerate(rows):
        d.text((5, y * (h + 24) + 4), t, font=FONT, fill=FG)
        for i in range(n):
            k = round(i * (len(f) - 1) / (n - 1))
            s.paste(im(f[k]).resize((w, h), Image.LANCZOS), (4 + i * (w + 4), y * (h + 24) + 22))
    s.save(OUT + '/' + name, optimize=True)
    print(name, s.size)


def grid(name, tiles, cols, w=396):
    h = w * 224 // 396
    s = Image.new('RGB', (cols * (w + 8) + 8, -(-len(tiles) // cols) * (h + 30) + 6), BG)
    d = ImageDraw.Draw(s)
    for i, (t, f) in enumerate(tiles):
        x, y = 8 + i % cols * (w + 8), i // cols * (h + 30)
        d.text((x + 1, y + 7), t, font=FONT, fill=FG)
        s.paste(im(f) if w == 396 else im(f).resize((w, h), Image.LANCZOS), (x, y + 26))
    s.save(OUT + '/' + name, optimize=True)
    print(name, s.size)


def gif(name, frames):
    """frames: [(P6, ms)]"""
    out = []
    for b, ms in frames:
        if out and out[-1][0] == b: out[-1][1] += ms
        else: out.append([b, ms])
    p = [im(b).quantize(128, dither=Image.Dither.NONE) for b, _ in out]
    p[0].save(OUT + '/' + name, save_all=True, append_images=p[1:], duration=[max(20, ms // 10 * 10) for _, ms in out], loop=0, disposal=1)
    print(name, len(p), os.path.getsize(OUT + '/' + name) // 1024, 'KB')


# the menus
def seq(keys, style, th='Amber', hold=350, speed=1):
    """every frame of keys with its time: [(P6, ms)]"""
    r = run(keys, style, th, shots=True, SIM_ANIMMS='20', SIM_ANIMSPEED=str(speed))
    out = []
    for k, ps in enumerate(r.pics):
        for i, p in enumerate(ps): out.append((r.shots[p], hold if i == len(ps) - 1 else 20))
    return out, r


def last(keys, style, th='Amber', speed=1):
    """the last key's frames, from the screen before"""
    r = run(keys, style, th, shots=True, SIM_ANIMMS='12', SIM_ANIMSPEED=str(speed))
    a = [x for x in r.pics if x]
    before = [a[-2][-1]] if len(a) > 1 else []
    return [r.shots[i] for i in before + a[-1]]


NAMES = STYLES[1:]
if want('menu-frames'):
    J = [(what, k, s) for what, k in (('an app opens', '2'), ('back to HOME', '2 HOME'), ('the next tab', '4 NEXTTAB'), ('a menu opens', 'OK 1 PLUS 2 EXE TOOLS')) for s in range(1, 6)]
    sheet('menu-frames.png', [('%s: %s' % (NAMES[s - 1], w), f) for (w, k, s), f in zip(J, par(lambda j: last(j[1], j[2]), J))], 8)
if want('selector'):
    J = [('HOME, across', 'RIGHT'), ('HOME, down', 'DOWN'), ('HOME scrolls', 'DOWN DOWN DOWN'), ('a list', '7 DOWN'), ('a settings page', 'OK SETTINGS UP UP'), ('a menu', 'OK 1 PLUS 2 EXE TOOLS DOWN'),
         ('from the last row to the first', '9 DOWN DOWN'), ('table cells', '4 1 EXE 2 EXE UP'), ('Periodic Table', 'SIN'), ('Theme list', 'TAN DOWN DOWN DOWN DOWN OK DOWN OK DOWN')]
    J = [j for j in J if j[1] != 'SIN']
    sheet('selector.png', [(w, f) for (w, k), f in zip(J, par(lambda j: last(j[1], 1), J))], 8)
if want('places'):
    J = [('an answer settles', 'OK 1 PLUS 2 EXE'), ('an error shakes once', 'OK 1 DIV 0 EXE'), ('a switch', 'OK SETTINGS UP UP UP UP OK'), ('a theme melts into the next', 'TAN DOWN DOWN DOWN DOWN OK DOWN OK DOWN'),
         ('a menu in a menu', 'OK 1 PLUS 2 EXE TOOLS OK')]
    sheet('places.png', [(w, f) for (w, k), f in zip(J, par(lambda j: last(j[1], 1), J))], 8)
WALK = 'RIGHT DOWN LEFT DOWN DOWN OK HOME 2 DOWN OK BACK HOME OK 1 PLUS 2 EXE TOOLS DOWN DOWN BACK'
if want('gif-menu'):
    for s, (f, _) in zip(range(1, 6), par(lambda s: seq(WALK, s), range(1, 6))): gif('menu-%s.gif' % STYLES[s].lower(), f)
    f = seq('RIGHT RIGHT DOWN LEFT DOWN DOWN UP TAN DOWN DOWN DOWN UP DOWN DOWN OK DOWN DOWN DOWN UP', 1, 'Femboy Dark', 250)[0]
    gif('selector.gif', f)
    gif('selector-oled.gif', seq('RIGHT RIGHT DOWN LEFT DOWN DOWN UP TAN DOWN DOWN DOWN UP DOWN DOWN OK DOWN DOWN DOWN UP', 1, 'OLED', 250)[0])
if want('settings'):
    D = 'TAN DOWN DOWN DOWN DOWN OK '
    J = [('Display Settings', D, {}), ('... its end', D + 'DOWN ' * 9, {}), ('Start-up', D + 'DOWN ' * 4 + 'OK', {}), ('Animation Speed', D + 'DOWN ' * 10 + 'OK', {}), ('Opening Animations', D + 'DOWN ' * 8 + 'OK', {}), ('Power-off: Your Screen', D + 'DOWN ' * 3 + 'OK', dict(SIM_OFFSTYLE='3')), ('Power-off: Style', D + 'DOWN ' * 3 + 'OK OK', dict(SIM_OFFSTYLE='3')),
         ('Power-off: Name', D + 'DOWN ' * 3 + 'OK', dict(SIM_OFFSTYLE='6')), ('Power-off: Effect', D + 'DOWN ' * 3 + 'OK DOWN OK', dict(SIM_OFFSTYLE='3', SIM_OFFFX='1'))]
    grid('settings.png', [(w, run(k, 1, 'Amber', shots=True, files=owner(), **e).shots[-1]) for w, k, e in J], 3)
