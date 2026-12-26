#!/usr/bin/env python3
"""V200FONT: Smooth Text, the letters notes are read in (cgos/src/readtext.h): Inter (SIL Open Font License 1.1, docs/licences/Inter-OFL.txt)
at three sizes, regular and bold, tuned for this screen and written as 16 shades a pixel: cgos/src/readfont_{small,normal,large}.h.
    python3 tools/mkreadfont.py Inter.ttf              (the variable font, 4.001: https://github.com/rsms/inter/releases, or Google Fonts)
    python3 tools/mkreadfont.py Inter.ttf --sheet DIR  pictures of every letter, 4 times as large
What is ours: whole-pixel steps; each letter moved by a part of a pixel to where its strokes are sharpest; figures all of one width; l with a
tail and I with bars (never mistaken for 1 or each other); DRAWN, the signs Inter has not; MEND, letters put right by hand.
The characters are mkchars.py's: all that notes can show, by CASIO's codes. One that is not here is drawn in CASIO's letters."""
import hashlib, math, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE + '/../cgos/src/'
SIZES = (('small', 13), ('normal', 15), ('large', 18))
WEIGHTS = (580, 700)
FEATURES = ['cv05', 'cv08', 'tnum']         # (not 'zero': 10 must not look like 1 and an empty set)
def feat(ch): return FEATURES[:2] if ch == '-' else FEATURES          # (figures all one width; a hyphen isn't one: n-bit)
K = 8                                       # drawn signs: 8 x 8 points a pixel


def characters():
    """CASIO's code -> the character"""
    import io, contextlib
    argv, sys.argv = sys.argv, ['mkchars.py', '--list']
    was = {'__name__': '__main__', '__file__': HERE + '/mkchars.py'}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(open(HERE + '/mkchars.py').read(), HERE + '/mkchars.py', 'exec'), was)
    sys.argv = argv
    m = {}
    for u, c in was['M'].items():           # (the first that has a code is the one CASIO's picture shows)
        if isinstance(c, int) and c > 0xff and u > 32: m.setdefault(c, chr(u))
    m.update({c: chr(c) for c in range(32, 127)})
    m.update({0x10: '≤', 0x11: '≠', 0x12: '≥', 0x13: '⇒', 0x86: '√', 0x87: '−', 0x8c: '°', 0x9c: '°', 0xce: 'θ', 0x90: 'x', 0xa9: '×', 0xb9: '÷', 0xc2: 'x̄', 0xc3: 'ȳ', 0xcb: 'x̂', 0xcc: 'ŷ',
              0x7fc7: 'p̂', 0x7f53: '∞', 0x7f54: '∠'})
    return m


# --- What Inter has not. Tenths of the letter size, up from the base line; capitals are 7.27 high, signs are centred on 3.64. l: a line, a: an arc
# (centre, radii, from, to in degrees), f: a filled shape, g: a letter of Inter's (moved, its size), o: a filled circle, flip: upside down ---------
M_ = 3.64
SL = ('l', 1.7, -.1, 4.9, 7.4)              # the stroke through a sign
def tilde(y, x0=.7, x1=5.7, h=.62): return [('l',) + tuple(v for t in (i / 12, (i + 1) / 12) for v in (x0 + (x1 - x0) * t, y + h * math.sin(2 * math.pi * t))) for i in range(12)]
def C(y, r, right=False, x0=.7, x1=5.6):    # a set sign's bow, open to the right (right: to the left)
    if right: return [('l', x0, y + r, x1 - r, y + r), ('a', x1 - r, y, r, r, -90, 90), ('l', x0, y - r, x1 - r, y - r)]
    return [('l', x0 + r, y + r, x1, y + r), ('a', x0 + r, y, r, r, 90, 270), ('l', x0 + r, y - r, x1, y - r)]
def arrow(x0, y, x1, h=1.5):                # level, its head at x1
    d = h if x1 < x0 else -h
    return [('l', x0, y, x1, y), ('l', x1 + d, y + h, x1, y), ('l', x1 + d, y - h, x1, y)]
def box(x0, y0, x1, y1): return [('l', x0, y0, x1, y0), ('l', x1, y0, x1, y1), ('l', x1, y1, x0, y1), ('l', x0, y1, x0, y0)]
def bars(*y): return [('l', .7, v, 5.7, v) for v in y]
def dots(*p): return [('o', x, y, .72) for x, y in p]
RING = [('a', 4, M_, 3.1, 3.1, 0, 360)]
T_ = 7.27 - .4                              # the middle of a stroke along the capitals' top
B_ = .4
DRAWN = {
    '∈': (6.4, C(M_, 2.5) + [('l', .7, M_, 5.6, M_)]), '∋': (6.4, C(M_, 2.5, 1) + [('l', .7, M_, 5.6, M_)]),
    '⊂': (6.4, C(M_, 2.4)), '⊃': (6.4, C(M_, 2.4, 1)),
    '⊆': (6.4, C(4.4, 2.1) + bars(.5)), '⊇': (6.4, C(4.4, 2.1, 1) + bars(.5)),
    '∩': (6.6, [('l', .9, .6, .9, 3.9), ('a', 3.3, 3.9, 2.4, 2.6, 0, 180), ('l', 5.7, 3.9, 5.7, .6)]),
    '∪': (6.6, [('l', .9, 6.6, .9, 3.3), ('a', 3.3, 3.3, 2.4, 2.6, 180, 360), ('l', 5.7, 3.3, 5.7, 6.6)]),
    '∧': (6.6, [('l', .8, .8, 3.3, 6.3), ('l', 3.3, 6.3, 5.8, .8)]), '∨': (6.6, [('l', .8, 6.3, 3.3, .8), ('l', 3.3, .8, 5.8, 6.3)]),
    '∀': (7.0, [('l', .6, 7.2, 3.5, .4), ('l', 3.5, .4, 6.4, 7.2), ('l', 1.7, 4.5, 5.3, 4.5)]),
    '∃': (6.0, [('l', 5.1, B_, 5.1, T_), ('l', 1, T_, 5.1, T_), ('l', 1.4, M_, 5.1, M_), ('l', 1, B_, 5.1, B_)]),
    '∇': (7.2, [('l', .8, T_, 6.4, T_), ('l', .8, 6.5, 3.6, .5), ('l', 6.4, 6.5, 3.6, .5)]),
    '∝': (7.0, [('a', 2.3, M_, 1.6, 1.7, 0, 360), ('a', 6.3, M_, 2.4, 1.7, 100, 260)]),
    '∟': (6.4, [('l', 1, 6.2, 1, .8), ('l', 1, .8, 5.8, .8)]),
    '∠': (6.8, [('l', .8, .7, 6, .7), ('l', .8, .7, 5.4, 6.3)]),
    '∡': (6.8, [('l', .8, .7, 6, .7), ('l', .8, .7, 5.4, 6.3), ('a', .8, .7, 3.6, 3.6, -8, 60)]),
    '∦': (6.2, [('l', 2.1, 0, 2.1, 7.2), ('l', 4.1, 0, 4.1, 7.2), ('l', .6, 1.9, 5.6, 5.4)]),
    '⫽': (6.6, [('l', .8, 0, 3.4, 7.2), ('l', 3.2, 0, 5.8, 7.2)]),
    '⊥': (6.4, [('l', 3.2, .8, 3.2, 6.6), ('l', .7, .8, 5.7, .8)]),
    '∴': (6.4, dots((3.2, 5.4), (1.4, 1.7), (5, 1.7))), '∵': (6.4, dots((3.2, 1.7), (1.4, 5.4), (5, 5.4))),
    '≡': (6.4, bars(5.6, M_, 1.7)), '≢': (6.4, bars(5.6, M_, 1.7) + [SL]),
    '≃': (6.4, tilde(5) + bars(2.3)), '≅': (6.4, tilde(5.9) + bars(3.4, 1.4)),
    '≒': (6.4, bars(4.7, 2.6) + dots((1.3, 6.6), (5.1, .7))),
    # (Inter has these, but at our sizes their level strokes fell between two rows of pixels: grey)
    '=': (6.4, bars(4.9, 2.4)), '≠': (6.4, bars(4.9, 2.4) + [SL]), '−': (6.4, bars(M_)),
    '≤': (6.4, [('l', 5.5, 6.6, 1, 4.4), ('l', 1, 4.4, 5.5, 2.2)] + bars(.5)), '≥': (6.4, [('l', .9, 6.6, 5.4, 4.4), ('l', 5.4, 4.4, .9, 2.2)] + bars(.5)),
    '–': (6.2, [('l', 1, 2.8, 5.2, 2.8)]), '—': (9.4, [('l', 1, 2.8, 8.4, 2.8)]), '¯': (4.6, [('l', 1, 7.4, 3.6, 7.4)]),
    '⇒': (9.2, [('l', .9, 4.7, 6.6, 4.7), ('l', .9, 2.5, 6.6, 2.5), ('l', 5.5, 6.5, 8.3, 3.6), ('l', 5.5, .7, 8.3, 3.6)]),
    '⇐': (9.2, [('l', 2.6, 4.7, 8.3, 4.7), ('l', 2.6, 2.5, 8.3, 2.5), ('l', 3.7, 6.5, .9, 3.6), ('l', 3.7, .7, .9, 3.6)]),
    '⇔': (10.6, [('l', 2.7, 4.7, 7.9, 4.7), ('l', 2.7, 2.5, 7.9, 2.5), ('l', 3.6, 6.5, .9, 3.6), ('l', 3.6, .7, .9, 3.6), ('l', 7, 6.5, 9.7, 3.6), ('l', 7, .7, 9.7, 3.6)]),
    'x̄': (6, [('g', 'x', 0, 0, 1), ('l', 1.4, 7, 4.5, 7)]), 'ȳ': (6, [('g', 'y', 0, 0, 1), ('l', 1.4, 7, 4.5, 7)]),
    '∅': (7.4, [('a', 3.7, M_, 2.8, 3.1, 0, 360), ('l', 1.3, -.3, 6.1, 7.6)]),
    '♦': (7, [('f', (3.5, 7.6), (6.2, 3.6), (3.5, -.4), (.8, 3.6))]), '▸': (5, [('f', (1, 6), (4.4, 3.6), (1, 1.2))]), '⇩': (8, [('flip', '⇧')]),
    '✖': (7, [('f', (.6, 5.6), (1.9, 6.8), (6.4, 1.7), (5.1, .5)), ('f', (5.1, 6.8), (6.4, 5.6), (1.9, .5), (.6, 1.7))]),
    '⋮': (3.2, dots((1.6, 6.4), (1.6, M_), (1.6, .9))), '⋯': (7.6, dots((1.3, M_), (3.8, M_), (6.3, M_))),
    '⌈': (3.8, [('l', 1.2, -1.2, 1.2, 7.6), ('l', 1.2, 7.6, 3.4, 7.6)]), '⌉': (3.8, [('l', 2.6, -1.2, 2.6, 7.6), ('l', .4, 7.6, 2.6, 7.6)]),
    '⌊': (3.8, [('l', 1.2, -1.2, 1.2, 7.6), ('l', 1.2, -1.2, 3.4, -1.2)]), '⌋': (3.8, [('l', 2.6, -1.2, 2.6, 7.6), ('l', .4, -1.2, 2.6, -1.2)]),
    '⟨': (3.8, [('l', 3, 7.8, .9, 3.3), ('l', .9, 3.3, 3, -1.2)]), '⟩': (3.8, [('l', .8, 7.8, 2.9, 3.3), ('l', 2.9, 3.3, .8, -1.2)]),
    '∓': (6.4, [('flip', '±')]), 'ᵀ': (4.2, [('l', .8, 7, 3.4, 7), ('l', 2.1, 7, 2.1, 3.6)]), '∘': (4.6, [('a', 2.3, M_, 1.2, 1.2, 0, 360)]),
    '∥': (5.4, [('l', 1.6, -.8, 1.6, 7.8), ('l', 3.8, -.8, 3.8, 7.8)]),
    '⊕': (8, RING + [('l', 4, 1, 4, 6.3), ('l', 1.3, M_, 6.7, M_)]), '⊖': (8, RING + [('l', 1.3, M_, 6.7, M_)]),
    '⊗': (8, RING + [('l', 2, 1.7, 6, 5.6), ('l', 2, 5.6, 6, 1.7)]), '⊘': (8, RING + [('l', 2, 1.7, 6, 5.6)]),
    '∬': (6.8, [('g', '∫', 0, 0, 1), ('g', '∫', 2.7, 0, 1)]), '∮': (4.6, [('g', '∫', .2, 0, 1), ('a', 2.3, 2.9, 1.5, 1.5, 0, 360)]),
    '∛': (8.4, [('g', '√', 1.3, 0, 1), ('g', '3', 0, 4.2, .55)]), '∜': (8.4, [('g', '√', 1.3, 0, 1), ('g', '4', 0, 4.2, .55)]),
    '↦': (9.4, arrow(1.1, M_, 8.4, 2.1) + [('l', 1.1, 1.7, 1.1, 5.6)]), '⇄': (9.4, arrow(.9, 5.3, 8.4) + arrow(8.4, 1.9, .9)),
    '⇌': (9.4, [('l', .9, 4.7, 8.4, 4.7), ('l', 6.4, 6.6, 8.4, 4.7), ('l', .9, 2.6, 8.4, 2.6), ('l', 2.9, .7, .9, 2.6)]),
    '⇓': (6.8, [('l', 2.4, 7.2, 2.4, 1.9), ('l', 4.4, 7.2, 4.4, 1.9), ('l', .7, 2.9, 3.4, .2), ('l', 6.1, 2.9, 3.4, .2)]),
    '⇑': (6.8, [('l', 2.4, 0, 2.4, 5.3), ('l', 4.4, 0, 4.4, 5.3), ('l', .7, 4.3, 3.4, 7), ('l', 6.1, 4.3, 3.4, 7)]),
    '⇦': (9, [('l', .9, M_, 4, 6.7), ('l', 4, 6.7, 4, 5), ('l', 4, 5, 8, 5), ('l', 8, 5, 8, 2.3), ('l', 8, 2.3, 4, 2.3), ('l', 4, 2.3, 4, .6), ('l', 4, .6, .9, M_)]),
    '⇨': (9, [('l', 8.1, M_, 5, 6.7), ('l', 5, 6.7, 5, 5), ('l', 5, 5, 1, 5), ('l', 1, 5, 1, 2.3), ('l', 1, 2.3, 5, 2.3), ('l', 5, 2.3, 5, .6), ('l', 5, .6, 8.1, M_)]),
    '▫': (4.6, box(1, 2.4, 3.6, 5)), '☑': (8.8, box(.9, B_, 7.7, T_) + [('l', 2.5, 3.8, 3.9, 2.2), ('l', 3.9, 2.2, 6.2, 5.4)]),
    '☒': (8.8, box(.9, B_, 7.7, T_) + [('l', 2.7, 2.2, 5.9, 5.2), ('l', 2.7, 5.2, 5.9, 2.2)]),
    '♀': (6.4, [('a', 3.2, 4.9, 2.2, 2.2, 0, 360), ('l', 3.2, 2.7, 3.2, -.8), ('l', 1.4, .9, 5, .9)]),
    '♂': (7.6, [('a', 2.9, 2.6, 2.2, 2.2, 0, 360), ('l', 4.5, 4.2, 6.7, 6.6), ('l', 4.6, 6.7, 6.7, 6.7), ('l', 6.7, 6.7, 6.7, 4.6)]),
    '♢': (6.6, [('l', 3.3, 7.4, 5.8, 3.6), ('l', 5.8, 3.6, 3.3, -.2), ('l', 3.3, -.2, .8, 3.6), ('l', .8, 3.6, 3.3, 7.4)]),
    '♠': (7.6, [('o', 2.2, 2.7, 1.7), ('o', 5.4, 2.7, 1.7), ('f', (.75, 3.6), (3.8, 7.4), (6.85, 3.6), (3.8, 1.9)), ('f', (3.8, 3), (2.5, -.1), (5.1, -.1))]),
    '♣': (7.6, [('o', 3.8, 5.5, 1.7), ('o', 2.1, 2.9, 1.7), ('o', 5.5, 2.9, 1.7), ('f', (3.8, 4.6), (2.5, -.1), (5.1, -.1))]),
    'ℝ': (7.2, [('l', .9, 0, .9, 7.27), ('l', 2.5, 0, 2.5, 7.27), ('l', .9, T_, 4.4, T_), ('a', 4.4, 5.2, 1.7, 1.67, -90, 90), ('l', .9, 3.53, 4.4, 3.53), ('l', 3.6, 3.5, 6.1, .1)]),
    'ℙ': (6.8, [('l', .9, 0, .9, 7.27), ('l', 2.5, 0, 2.5, 7.27), ('l', .9, T_, 4.3, T_), ('a', 4.3, 5, 1.8, 1.87, -90, 90), ('l', .9, 3.13, 4.3, 3.13)]),
    'ℕ': (7.6, [('l', .9, 0, .9, 7.27), ('l', 6.7, 0, 6.7, 7.27), ('l', .9, 7, 5.3, .3), ('l', 2.3, 7, 6.7, .3)]),
    'ℤ': (6.8, [('l', .7, T_, 6, T_), ('l', .7, B_, 6, B_), ('l', 4.6, T_, .8, B_), ('l', 6, T_, 2.2, B_)]),
    'ℂ': (7.4, [('a', 4.1, M_, 3.3, 3.25, 48, 312), ('l', 2.5, 1, 2.5, 6.3)]),
    'ℚ': (8, [('a', 4, M_, 3.2, 3.25, 0, 360), ('l', 2.4, 1, 2.4, 6.3), ('l', 4.5, 1.9, 6.8, -.6)]),
}
STACKED = '≡≢≅≃≒⊆⊇⊈⊉∈∋∉∌⇌⇄'         # (level strokes one row high below 18 pixels)
THIN = 'ℝℙℕℤℂℚ'                         # (their lines stand close)
DRAWN['∉'] = (6.4, DRAWN['∈'][1] + [SL]); DRAWN['∌'] = (6.4, DRAWN['∋'][1] + [SL])
DRAWN['⊄'] = (6.4, DRAWN['⊂'][1] + [SL]); DRAWN['⊅'] = (6.4, DRAWN['⊃'][1] + [SL])
DRAWN['⊈'] = (6.4, DRAWN['⊆'][1] + [SL]); DRAWN['⊉'] = (6.4, DRAWN['⊇'][1] + [SL])

for _c in '⊕⊖⊗⊘':            # (half a unit more air on each side: A⊕B)
    DRAWN[_c] = (9, [('a', s[1] + .5) + s[2:] if s[0] == 'a' else ('l', s[1] + .5, s[2], s[3] + .5, s[4]) for s in DRAWN[_c][1]])

# --- Put right by hand: (size, weight, character) -> (left, top, step, rows), a row a hex figure a pixel; weight 0: both. SIDE: a letter's step
# made longer or shorter by so many pixels (0 or a size: which one) ---------------------------------------------------------------------------------
MEND = {}
SIDE = {}

FONTS = {}
def font(px, w):
    if (px, w) not in FONTS:
        f = ImageFont.truetype(PATH, px, layout_engine=ImageFont.Layout.RAQM)
        f.set_variation_by_axes([14, w])
        FONTS[px, w] = f
    return FONTS[px, w]


def inked(px, w, ch, dx=0.0, scale=1.0):
    """(left, top, picture) of a letter of Inter's: from the pen, down from the base line"""
    if scale != 1: w = min(900, int(w + 160))
    m, o = font(max(6, round(px * scale)), w).getmask2(ch, mode='L', features=feat(ch), anchor='ls', start=(dx % 1, 0))
    if not (m.size[0] and m.size[1]): return None
    return o[0] + math.floor(dx), o[1], Image.frombytes('L', m.size, bytes(m))


def sharp(px, w, ch):
    """the letter moved by up to 3/8 of a pixel to where most of it is black or white; marks and signs that repeat stay"""
    best = None
    for i in (0, 1, -1, 2, -2, 3, -3):
        g = inked(px, w, ch, i / 8)
        if not g: return None
        v = sum(p * p for p in g[2].getdata()) / 65025 - abs(i) * .02 * g[2].height
        if best is None or v > best[0] + 1e-9: best = (v, g)
    return best[1]


def drawn(px, w, ch):
    """a sign of DRAWN: level and upright strokes begin on a pixel's edge"""
    adv, parts = DRAWN[ch]
    u, thick = px / 10, px * (.1 if w < 650 else .125)
    if ch in THIN: thick = px * (.075 if w < 650 else .095)
    flat = max(1, round(thick - .15))
    if ch in STACKED and px < 18: flat = 1
    L, T = 3, int(px * 1.1)                 # (room round it, in pixels)
    W, H = int(adv * u) + 8, int(px * 1.6)
    im = Image.new('L', (W * K, H * K), 0)
    d = ImageDraw.Draw(im)
    X, Y = (lambda x: (L + x * u) * K), (lambda y: (T - y * u) * K)
    extra = []
    for p in parts:
        k = p[0]
        if k == 'l':
            _, x0, y0, x1, y1 = p
            if y0 == y1:
                t = round(T - y0 * u - flat / 2) * K
                a, b = sorted((X(x0), X(x1)))
                d.rectangle((round((a - thick * K / 2) / K) * K, t, round((b + thick * K / 2) / K) * K - 1, t + flat * K - 1), fill=255)
            elif x0 == x1:
                a = round(L + x0 * u - thick / 2) * K
                b, c = sorted((Y(y0), Y(y1)))
                d.rectangle((a, round(b / K) * K, a + thick * K - 1, round(c / K) * K - 1), fill=255)
            else:
                dx, dy = X(x1) - X(x0), Y(y1) - Y(y0)
                n = math.hypot(dx, dy); ox, oy = -dy / n * thick * K / 2, dx / n * thick * K / 2
                d.polygon([(X(x0) + ox, Y(y0) + oy), (X(x1) + ox, Y(y1) + oy), (X(x1) - ox, Y(y1) - oy), (X(x0) - ox, Y(y0) - oy)], fill=255)
                for x, y in ((X(x0), Y(y0)), (X(x1), Y(y1))): r = thick * K / 2 - .5; d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        elif k == 'a':
            _, cx, cy, rx, ry, a0, a1 = p
            pts = []
            n = max(8, int(abs(a1 - a0) / 4))
            top = round(T - (cy + ry) * u - flat / 2) + flat / 2; bot = round(T - (cy - ry) * u - flat / 2) + flat / 2
            my, vy = (top + bot) / 2 * K, (bot - top) / 2 * K
            for side in (1, -1):
                q = []
                for i in range(n + 1):
                    a = math.radians(a0 + (a1 - a0) * i / n)
                    q.append((X(cx) + (rx * u * K + side * thick * K / 2) * math.cos(a), my - (vy + side * flat * K / 2) * math.sin(a)))
                pts += q if side == 1 else q[::-1]
            d.polygon(pts, fill=255)
        elif k == 'o':
            r = p[3] * u * K; d.ellipse((X(p[1]) - r, Y(p[2]) - r, X(p[1]) + r, Y(p[2]) + r), fill=255)
        elif k == 'f': d.polygon([(X(x), Y(y)) for x, y in p[1:]], fill=255)
        elif k == 'g':
            g = inked(px, w, p[1], 0, p[4]); extra.append((L + round(p[2] * u) + g[0], T - round(p[3] * u) + g[1], g[2]))
        elif k == 'flip':
            g = sharp(px, w, p[1]); extra.append((L + g[0], T + g[1], g[2].transpose(Image.FLIP_TOP_BOTTOM)))
    im = im.resize((W, H), Image.BOX)
    for x, y, g in extra:
        full = Image.new('L', im.size, 0); full.paste(g, (x, y)); im = ImageChops.lighter(im, full)
    bb = im.getbbox()
    return bb[0] - L, bb[1] - T, im.crop(bb), max(1, round(adv * u))


def glyph(px, w, ch):
    """(left, top, width, height, step, shades 0 to 15)"""
    for ww in (w, 0):
        if (px, ww, ch) in MEND:
            x, y, adv, rows = MEND[px, ww, ch]
            return x, y, len(rows[0]), len(rows), adv, [int(c, 16) for r in rows for c in r]
    if ch in DRAWN: x, y, im, adv = drawn(px, w, ch)
    else:
        adv = max(1, round(font(px, w).getlength(ch, features=feat(ch))))
        g = sharp(px, w, ch)
        if not g: return 0, 0, 0, 0, adv, []
        x, y, im = g
    adv += SIDE.get((px, ch), 0) + SIDE.get((0, ch), 0)
    im = im.point(lambda v: min(15, (v + 8) // 17))
    bb = im.getbbox()
    if not bb: return 0, 0, 0, 0, adv, []
    return x + bb[0], y + bb[1], bb[2] - bb[0], bb[3] - bb[1], adv, list(im.crop(bb).getdata())


def write(name, px, chars, sha):
    pages, order = [0, 0xe5, 0xe6, 0xe8, 0x7f], sorted(chars)
    index = {p: [0] * 256 for p in pages}
    for i, c in enumerate(order): index[c >> 8][c & 255] = i + 1
    out = ['/* V200FONT: made by tools/mkreadfont.py: do not edit. Letters of Inter, Copyright 2020 The Inter Project Authors (https://github.com/rsms/inter),',
           '   SIL Open Font License 1.1 (docs/licences/Inter-OFL.txt), changed for this screen. From Inter.ttf, sha256 %s... */' % sha[:16],
           '#define RF_PX %d' % px, 'static uint16_t const rf_index[%d][256] = {' % len(pages)]
    for p in pages: out.append('    { ' + ','.join(map(str, index[p])) + ' },')
    out.append('};')
    total = 0
    for w, nm in zip(WEIGHTS, ('regular', 'bold')):
        data, rec = bytearray(), []
        for c in order:
            x, y, gw, gh, adv, v = glyph(px, w, chars[c])
            rec.append('{%d,%d,%d,%d,%d,%d}' % (len(data) // 2, x, y, gw, gh, adv))
            for r in range(gh):
                row = v[r * gw:(r + 1) * gw] + [0] * (gw & 1)
                data += bytes(row[i] << 4 | row[i + 1] for i in range(0, len(row), 2))
            data += bytes(len(data) & 1)
        assert len(data) < 131072
        total += len(data) + 8 * len(rec)
        out += ['static rf_glyph_t const rf_%s[%d] = {' % (nm, len(rec))] + ['    ' + ','.join(rec[i:i + 8]) + ',' for i in range(0, len(rec), 8)] + ['};']
        out += ['static uint8_t const rf_%s_px[%d] = {' % (nm, len(data))] + ['    ' + ','.join(map(str, data[i:i + 40])) + ',' for i in range(0, len(data), 40)] + ['};']
    open(OUT + 'readfont_%s.h' % name, 'w').write('\n'.join(out) + '\n')
    print(name, px, len(order), 'characters', total + 2 * 256 * len(pages), 'bytes')


def sheet(d, name, px, chars, z=4):
    order = sorted(chars); cell = int(px * 1.7); cols = 34
    for w in WEIGHTS:
        im = Image.new('L', (cols * cell, (len(order) + cols - 1) // cols * cell), 0)
        for i, c in enumerate(order):
            x, y, gw, gh, adv, v = glyph(px, w, chars[c])
            X, Y = i % cols * cell + 4, i // cols * cell + int(px * 1.15)
            im.paste(40, (X, Y, X + adv, Y + 1))
            for k, s in enumerate(v):
                if s and X + x + k % gw < im.width and Y + y + k // gw < im.height: im.putpixel((X + x + k % gw, Y + y + k // gw), max(s * 17, 40))
        im.resize((im.width * z, im.height * z), 0).save('%s/%s-%d.png' % (d, name, w))


if __name__ == '__main__':
    PATH = sys.argv[1]
    sha = hashlib.sha256(open(PATH, 'rb').read()).hexdigest()
    chars = characters()
    from fontTools.ttLib import TTFont
    have = TTFont(PATH).getBestCmap()
    gone = [c for c in chars if chars[c] not in DRAWN and not all(ord(x) in have for x in chars[c])]
    print('in CASIO\'s letters:', ' '.join(chars[c] for c in gone))
    for c in gone: del chars[c]
    for name, px in SIZES:
        if '--sheet' in sys.argv: sheet(sys.argv[sys.argv.index('--sheet') + 1], name, px, chars)
        else: write(name, px, chars, sha)
