#!/usr/bin/env python3
"""v200caretsheets: the report's pictures of the smooth typing cursor and Start-up's page (docs/shots/v200caret)."""
import os
from PIL import Image, ImageDraw, ImageFont
from v200caretlib import run, W, H
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../docs/shots/v200caret/')
os.makedirs(OUT, exist_ok=True)
BG, FG = (238, 238, 242), (40, 40, 48)
def font(n):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',):
        if os.path.exists(p): return ImageFont.truetype(p, n)
    return ImageFont.load_default()
F = font(15)
im = lambda b: Image.frombytes('RGB', (W, H) if len(b) == W * H * 3 else (384, 216), b)      # (Full Screen off: Casio's 384 x 216)
def crop(b, box, z): return im(b).crop(box).resize(((box[2] - box[0]) * z, (box[3] - box[1]) * z), 0)
def grid(rows, name, gap=8):
    """rows: [(label, [(caption, picture)])]"""
    w = max(sum(p.width + gap for _, p in r) for _, r in rows) + gap
    h = sum(max(p.height for _, p in r) + 46 for _, r in rows) + gap
    s = Image.new('RGB', (w, h), BG)
    d, y = ImageDraw.Draw(s), gap
    for lab, r in rows:
        d.text((gap, y), lab, fill=FG, font=F)
        x = gap
        for cap, p in r:
            d.text((x, y + 20), cap, fill=(110, 110, 120), font=F)
            s.paste(p, (x, y + 40)); x += p.width + gap
        y += max(p.height for _, p in r) + 46
    s.save(OUT + name)
def steps(keys, box, z=4, last=1, **kw):
    """the panel at the last key's frame and at each step after it"""
    r = run(keys, caret=2, blink=0, **kw)
    n = len(keys.split()) - last
    ev = [(e, s) for e, s in zip(r.ev, r.shots) if e[0] == n]
    t0 = None
    o = []
    for e, s in ev:
        if e[1] == 'CARET':
            t0 = e[7] - 16 if t0 is None else t0
            o.append(('%d ms' % (e[7] - t0), crop(s, box, z)))
        else: o.append(('the key', crop(s, box, z)))
    return o

if __name__ == '__main__':
    B = (0, 22, 76, 50)
    grid([('A digit typed: it is there at once, the cursor follows', steps('OK 1 2 3', B)),
          ('LEFT', steps('OK 1 2 3 LEFT', B)),
          ('A fraction', steps('OK 1 FRAC', (0, 22, 76, 78))),
          ('A power: shorter on the way up', steps('OK 1 2 POW', (0, 22, 76, 60))),
          ('Out of a fraction, taller again', steps('OK FRAC 1 DOWN 2 RIGHT', (0, 22, 76, 78))),
          ('Femboy Dark: the heart goes along', steps('OK 1 2 3', B, theme='Femboy Dark')),
          ('Block, OLED', steps('OK 1 2 3 LEFT', B, theme='OLED', shape=2))], 'steps-4x.png')
    rows = []
    for th in ('Light', 'Amber', 'Femboy Dark'):
        for bl, name in ((1, 'Fade'), (2, 'Pulse')):
            r = run('OK 1 2 PAUSE=1700', caret=0, blink=bl, theme=th)
            c = [(e, s) for e, s in zip(r.ev, r.shots) if e[1] == 'CARET' and e[0] == 3]
            t0 = c[0][0][7] - 500
            rows.append(('%s, %s' % (name, th), [('%d ms' % (e[7] - t0), crop(s, (0, 22, 52, 48), 4 if bl == 1 else 3)) for e, s in c[:8 if bl == 1 else 12]]))
    grid(rows, 'blink.png')
    SH = ['Casio', 'Thin', 'Block', 'Outline', 'Underline']
    rows = []
    for name, keys, app, box, th in (('Calculate, before a digit', 'OK 1 2 3 LEFT LEFT', 'os', (0, 22, 76, 50), 'Light'), ('At the end of a line', 'OK 1 2 3', 'os', (0, 22, 76, 50), 'Light'),
                                 ('In a fraction', 'OK FRAC 1 2 DOWN 3 4 LEFT', 'os', (0, 22, 76, 78), 'Amber'), ('In a power', 'OK 2 POW 3 4 LEFT', 'os', (0, 22, 76, 60), 'Light'),
                                 ('A table cell', '4 1 2 3 LEFT', 'os', (0, 170, 100, 200), 'Light'), ('Femboy Dark', 'OK 1 2 3 LEFT', 'os', (0, 22, 76, 50), 'Femboy Dark')):
        rows.append((name, [(SH[s], crop(run(keys, shape=s, theme=th, app=app, shots=False).raw, box, 3)) for s in range(5)]))
    grid(rows, 'shapes.png')
    DISP = 'TAN DOWN DOWN DOWN DOWN OK '
    SV = dict(SIM_CARET=None, SIM_BLINK=None, SIM_SHAPE=None, SIM_ANIMDEF=1)
    S = lambda k, **kw: im(run(DISP + k, shots=False, **dict(SV, **kw)).raw)
    grid([('Display Settings and its Cursor page', [('Display Settings', S('UP UP')), ('Cursor', S('UP UP OK')), ('the live line, a moment later', S('UP UP OK PAUSE=2400'))]),
          ('The lists', [('Smooth Cursor', S('UP UP OK OK')), ('Blink', S('UP UP OK DOWN OK')), ('Shape', S('UP UP OK DOWN DOWN OK'))]),
          ('Other themes', [('Amber', S('UP UP OK PAUSE=2400', theme='Amber')), ('Femboy Dark', S('UP UP OK PAUSE=2400', theme='Femboy Dark')), ('Full Screen off', S('UP UP OK PAUSE=2400', full=False))])], 'cursor-page.png')
    grid([('Start-up Animation', [('Display Settings', S('DOWN DOWN DOWN DOWN')), ('the list', S('DOWN DOWN DOWN DOWN OK')), ('Your Own File, without one', S('DOWN DOWN DOWN DOWN OK UP OK'))]),
          ('Power-off Style', [('the list', S('DOWN DOWN DOWN OK OK')), ('Your Own File is there', S('DOWN DOWN DOWN OK OK UP UP UP')), ('Your Own File, without one', S('DOWN DOWN DOWN OK OK UP UP UP OK'))])], 'start-up.png')
