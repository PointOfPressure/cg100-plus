#!/usr/bin/env python3
"""V200ANIM: the contact sheets and GIFs in docs/shots/v200anim/ (REPORT-v200anim.md).  python3 tests/v200animsheets.py [name ...]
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
OFFK = 'OK 1 PLUS 2 EXE SHIFT AC'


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


def own_file():
    """an example of one's own: a rising spark"""
    d = tempfile.mkdtemp()
    for i in range(20):
        f = Image.new('RGB', (240, 160), (0, 0, 0)); g = ImageDraw.Draw(f)
        for k in range(8):
            import math
            a, r = k * math.pi / 4 + i / 9, 6 + i * 3
            x, y = 120 + r * math.cos(a), 80 + r * math.sin(a)
            g.ellipse((x - 9, y - 9, x + 9, y + 9), fill=[(255, 170, 40), (90, 170, 255)][k % 2])
        f.save(d + '/%02d.png' % i)
    subprocess.run([sys.executable, HERE + '/../tools/mkanim.py', d, d + '/A.CGA', '--fps', '25'], check=True, stdout=subprocess.DEVNULL)
    b = open(d + '/A.CGA', 'rb').read()
    shutil.rmtree(d)
    return {'My files/POWEROFF.CGA': b, 'My files/STARTUP.CGA': b}


OWN = own_file()


def off(style, fx=0, th='Amber'):
    f = [b for w, b in frames(OFFK, th, style, fx, files=OWN if style == 7 else None)[0] if w.startswith('off-')]
    return f


def off_gif(name, f):
    """a frame is 16 ms, the first picture as long as it stays"""
    scr = run('OK 1 PLUS 2 EXE', 1, TH, shots=True).shots[-1]
    gif(name, [(scr, 700)] + [(b, 160) for b in f[:1]] + [(b, 20) for b in f[1:-1]] + [(f[-1], 700)])


STY = [1, 3, 4, 5, 6, 7]
TH = 'Amber'
if want('all-styles'):
    t = [(OFF_STYLES[s] + ', ' + th, s, th) for th in ('Amber', 'Femboy Dark', 'OLED') for s in STY]
    f = par(lambda x: off(x[1], 0, x[2]), t)
    # (one's own: a frame of it, not its first)
    grid('off-all-styles.png', [(a, g[0] if s != 7 else g[len(g) // 2 - 6]) for (a, s, _), g in zip(t, f)], 6, 264)
if want('gif-off'):
    for s, f in zip(STY, par(lambda s: off(s, 0 if s != 3 else 1), STY)): off_gif('off-%s.gif' % OFF_STYLES[s].lower().replace(' ', '-').replace('+', ''), f)
    for e, f in zip(range(6), par(lambda e: off(4, e), range(6))): off_gif('effect-%s.gif' % EFFECTS[e].lower(), f)
if want('off-frames'):
    J = [(s, e) for s in (1, 3, 4) for e in range(6)] + [(5, 0), (5, 1), (6, 0), (6, 3), (7, 0)]
    sheet('off-frames.png', [('%s, %s' % (OFF_STYLES[s], EFFECTS[e]), f) for (s, e), f in zip(J, par(lambda j: off(*j), J))])
    J = [(4, 1, 'Femboy Dark'), (4, 3, 'Femboy Dark'), (3, 5, 'Femboy Dark'), (6, 4, 'Femboy Dark'), (4, 1, 'OLED'), (3, 0, 'OLED'), (6, 5, 'OLED'), (4, 0, 'Light'), (3, 1, 'Light')]
    sheet('off-frames-themes.png', [('%s, %s, %s' % (OFF_STYLES[s], EFFECTS[e], t), f) for (s, e, t), f in zip(J, par(lambda j: off(*j), J))])
if want('start'):
    def start(j):
        s, th = j
        return [b for w, b in frames('IDLE RIGHT', th, 1, 0, s, files=OWN, SIM_POWERON='1')[0] if w == 'start-anim']
    J = [(s, 'Amber') for s in range(1, 5)] + [(1, 'Femboy Dark'), (3, 'OLED')]
    R1 = par(start, J)
    sheet('start-frames.png', [('%s, %s' % (STARTS[s], t), f) for (s, t), f in zip(J, R1)])
    for (s, t), f in list(zip(J, R1))[:4]:
        gif('start-%s.gif' % STARTS[s].lower().replace(' ', '-').replace('+', ''), [(f[0], 600)] + [(b, 20) for b in f[1:-1]] + [(f[-1], 900)])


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
    J = [('Display Settings', D, {}), ('... its end', D + 'DOWN ' * 9, {}), ('Start-up', D + 'DOWN ' * 4 + 'OK', {}), ('Animation Speed', D + 'DOWN ' * 10 + 'OK', {}), ('Opening Animations', D + 'DOWN ' * 8 + 'OK', {}), ('Power-off: Theme', D + 'DOWN ' * 3 + 'OK', dict(SIM_OFFSTYLE='4')), ('Power-off: Style', D + 'DOWN ' * 3 + 'OK OK', dict(SIM_OFFSTYLE='4')),
         ('Power-off: Name', D + 'DOWN ' * 3 + 'OK', dict(SIM_OFFSTYLE='6')), ('Power-off: Effect', D + 'DOWN ' * 3 + 'OK DOWN OK', dict(SIM_OFFSTYLE='4', SIM_OFFFX='3'))]
    grid('settings.png', [(w, run(k, 1, 'Amber', shots=True, files=owner(), **e).shots[-1]) for w, k, e in J], 3)
