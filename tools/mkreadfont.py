#!/usr/bin/env python3
"""V200FONT: Smooth Text, the letters notes are read in (cgos/src/readtext.h): Inter (SIL Open Font License 1.1, docs/licences/Inter-OFL.txt)
at three sizes, regular and bold, tuned for this screen and written as 16 shades a pixel: cgos/src/readfont_{small,normal,large}.h.
    python3 tools/mkreadfont.py Inter.ttf              (the variable font, 4.001: https://github.com/rsms/inter/releases, or Google Fonts)
    python3 tools/mkreadfont.py JetBrainsMono.ttf --code       the letters of code in a note, all as wide as each other: cgos/src/readfont_code.h (the variable
                                                       font: https://github.com/JetBrains/JetBrainsMono, or Google Fonts; SIL Open Font License 1.1)
    python3 tools/mkreadfont.py Inter.ttf --typed      V210FONTS: the letters of a line that is typed, in the cells of CASIO's maths fonts, and the big signs:
                                                       cgos/src/readfont_{big,cell,signs}.h
    any of them with --sheet DIR                         pictures of every letter, 4 times as large
Run all three after a character is added to mkchars.py: the codes of those behind it move (tests/v210signstest.py finds letters made before that).
What is ours: whole-pixel steps; each letter moved by a part of a pixel to where its strokes are sharpest; figures all of one width; l with a
tail and I with bars (never mistaken for 1 or each other); DRAWN, the signs Inter has not; MEND, letters put right by hand.
The characters are mkchars.py's: all that notes can show, by CASIO's codes. One that is not here is drawn in CASIO's letters."""
import hashlib, math, os, sys, unicodedata
from PIL import Image, ImageChops, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE + '/../cgos/src/'
SIZES = (('small', 13), ('normal', 15), ('large', 18))
WEIGHTS = (580, 700)
CODE_WEIGHT = 650                           # (JetBrains Mono's strokes are thinner for their number: as heavy as Inter's 580)
TYPED = False                               # --typed: V210FONTS, below
CODE, CODE_PX, CODE_STEP = False, 15, 9     # --code: JetBrains Mono, one size, one weight: nine pixels a letter, 39 of them on a line, as CASIO's small maths letters
FEATURES = ['cv05', 'cv08', 'tnum']         # (not 'zero': 10 must not look like 1 and an empty set)
RAISED = '+±×÷<>→←↔'                        # (Inter's for beside capitals and figures: on the middle of = and our own signs, as wide as the plain ones)
def feat(ch):
    if ch in RAISED and not CODE: return FEATURES + ['case']
    return ['-liga', '-calt'] if CODE else FEATURES[:2] if ch == '-' else FEATURES          # (figures all one width; a hyphen isn't one: n-bit)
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
    if CODE: return m
    # V210FONTS: CASIO's own characters that are letters or numbers too: prefixes and figures of hexadecimal numbers, y and z as a line has them, x 10 in one or two pieces
    m.update({1 + i: c for i, c in enumerate('fpnµmkMGTPE')})
    m.update({0x1a + i: c for i, c in enumerate('ABCDEF')})
    m.update({0xe5b0: 'e', 0xe5b1: 'P', 0xe5b2: 'r', 0xe5b3: 'X', 0xe5b4: 'Y', 0xe6f0: 'y', 0xe6f1: 'y', 0xe6f2: 'z', 0xe6f3: 'z', 0xcd: 'r', 0x7f50: 'i', 0xbb: '/', 0xe5cd: '₀', 0xe5ce: '₁', 0xe5cf: '₂',
              0x0f: '\ue130', 0xb5: '\ue131', 0xe6f5: '\ue131', 0xe6fd: '\ue131', 0xe6f4: '\ue132', 0xe6fb: '\ue132', 0xe6fc: '\ue132', 0xbc: '\ue133', 0xe5ca: '\ue134', 0xe5df: '³', 0xe6fe: '\ue135'})
    m.update({0xe730 + i: chr(0xe140 + i) for i in range(10)})
    m.update({0xe700 + ord(c): chr(0xe100 + ord(c) + 0x100) for c in LETTERS})
    m[0xe788] = 'ħ'
    return m


# --- What Inter has not. Tenths of the letter size, up from the base line; capitals are 7.27 high, signs are centred on 3.64. l: a line, a: an arc
# (centre, radii, from, to in degrees), f: a filled shape, g: a letter of Inter's (moved, its size), o: a filled circle, flip: upside down ---------
M_ = 3.64
STROKE = {580: .112, 700: .134}             # of a letter's size: between Inter's level strokes and its stems
LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
WIDE = {**dict.fromkeys('ABCDEGHKNOPQRSTUVXYZ', 5.5), **dict.fromkeys('ijltfrI', 3.2), 'J': 4.6, 'M': 7, 'W': 8, 'm': 7, 'w': 6}
DOT = {(25, 580): 4, (17, 580): 3, (13, 580): 3, (15, 580): 3, (18, 580): 4, (13, 700): 3, (15, 700): 3, (18, 700): 4}
SL = ('S', 1.7, -.1, 4.9, 7.4)              # the stroke through a sign
def tilde(y, x0=.7, x1=5.7, h=.62): return [('l',) + tuple(v for t in (i / 12, (i + 1) / 12) for v in (x0 + (x1 - x0) * t, y + h * math.sin(2 * math.pi * t))) for i in range(12)]
def C(y, r, right=False, x0=.7, x1=5.6):    # a set sign's bow, open to the right (right: to the left)
    if right: return [('l', x0, y + r, x1 - r, y + r), ('a', x1 - r, y, r, r, -90, 90), ('l', x0, y - r, x1 - r, y - r)]
    return [('l', x0 + r, y + r, x1, y + r), ('a', x0 + r, y, r, r, 90, 270), ('l', x0 + r, y - r, x1, y - r)]
def arrow(x0, y, x1, h=1.5):                # level, its head at x1
    d = h if x1 < x0 else -h
    return [('l', x0, y, x1, y), ('l', x1 + d, y + h, x1, y), ('l', x1 + d, y - h, x1, y)]
def box(x0, y0, x1, y1): return [('l', x0, y0, x1, y0), ('l', x1, y0, x1, y1), ('l', x1, y1, x0, y1), ('l', x0, y1, x0, y0)]
def bars(*y): return [('l', .7, v, 5.7, v) for v in y]
def twin(x0, x1): return [('l', x0, M_ + 1.2, x1, M_ + 1.2), ('l', x0, M_ - 1.2, x1, M_ - 1.2)]      # a double arrow's shaft ...
def head(x, d): return [('l', x + d, M_ + 3, x, M_), ('l', x + d, M_ - 3, x, M_)]                        # ... and its head, the point at x
def dots(*p): return [('d', x, y) for x, y in p]
RING = [('a', 4, M_, 3.3, 3.3, 0, 360)]
T_ = 7.27 - .4                              # the middle of a stroke along the capitals' top
B_ = .4
DRAWN = {
    '\ue130': (5.2, [('g', 'E', 0, 0, .74)]), '\ue131': (9.4, [('g', '1', 0, 0, .78), ('g', '0', 4.5, 0, .78)]), '\ue132': (5.4, [('g', '×', 0, 0, .74)]), '\ue133': (4.6, [('g', 'g', 0, 4, .66)]),
    '\ue134': (6.6, [('g', '⁻', 0, 0, 1), ('g', '¹', 3.4, 0, 1)]), '\ue135': (12.4, [('g', '1', 0, 0, .74), ('g', '0', 4.2, 0, .74), ('l', 9, 5, 11.6, 5)]),
    **{chr(0xe140 + i): (5, [('g', str(i), 0, 0, .74)]) for i in range(10)},
    **{chr(0xe200 + ord(c)): (WIDE.get(c, 5), [('g', c, 0, 0, .74)]) for c in LETTERS},          # (small letters: what is under a symbol)
    '∈': (6.4, C(M_, 2.75) + [('l', .7, M_, 5.6, M_)]), '∋': (6.4, C(M_, 2.75, 1) + [('l', .7, M_, 5.6, M_)]),
    '⊂': (6.4, C(M_, 2.4)), '⊃': (6.4, C(M_, 2.4, 1)),
    '⊆': (6.4, C(4.7, 2) + bars(.2)), '⊇': (6.4, C(4.7, 2, 1) + bars(.2)),
    '∩': (8, [('l', 1.4, .5, 1.4, 3.9), ('a', 4, 3.9, 2.6, 2.5, 0, 180), ('l', 6.6, 3.9, 6.6, .5)]),
    '∪': (8, [('l', 1.4, 6.8, 1.4, 3.4), ('a', 4, 3.4, 2.6, 2.5, 180, 360), ('l', 6.6, 3.4, 6.6, 6.8)]),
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
    '∴': (7.4, dots((3.7, 5.6), (1.6, 1.7), (5.8, 1.7))), '∵': (7.4, dots((3.7, 1.7), (1.6, 5.6), (5.8, 5.6))),
    '≡': (6.4, bars(5.78, M_, 1.5)), '≢': (6.4, bars(5.78, M_, 1.5) + [SL]),
    '≈': (6.6, tilde(5) + tilde(2.3)), '≃': (6.4, tilde(5) + bars(2.3)), '≅': (6.4, tilde(5.9) + bars(3.4, 1.4)),
    '≒': (6.4, bars(4.7, 2.6) + dots((1.3, 6.6), (5.1, .7))),
    # (Inter has these, but at our sizes their level strokes fell between two rows of pixels: grey)
    '=': (6.4, bars(4.9, 2.4)), '≠': (6.4, bars(4.9, 2.4) + [SL]), '−': (6.4, bars(M_)),
    '≤': (6.4, [('l', 5.5, 6.9, 1, 4.7), ('l', 1, 4.7, 5.5, 2.5)] + bars(.4)), '≥': (6.4, [('l', .9, 6.9, 5.4, 4.7), ('l', 5.4, 4.7, .9, 2.5)] + bars(.4)),
    '–': (6.2, [('l', 1, 2.8, 5.2, 2.8)]), '—': (9.4, [('l', 1, 2.8, 8.4, 2.8)]), '¯': (4.6, [('l', 1, 7.4, 3.6, 7.4)]),
    '⇒': (10, twin(1, 7.3) + head(9, -3)), '⇐': (10, twin(2.7, 9) + head(1, 3)), '⇔': (12.4, twin(2.7, 9.7) + head(1, 3) + head(11.4, -3)),
    'x̄': (6, [('g', 'x', 0, 0, 1), ('l', 1.4, 7, 4.5, 7)]), 'ȳ': (6, [('g', 'y', 0, 0, 1), ('l', 1.4, 7, 4.5, 7)]),
    '∅': (8, [('a', 4, M_, 3, 3, 0, 360), ('S', 1.3, .2, 6.7, 7.1)]),
    '♦': (7, [('f', (3.5, 7.6), (6.2, 3.6), (3.5, -.4), (.8, 3.6))]), '▸': (5, [('f', (1, 6), (4.4, 3.6), (1, 1.2))]), '⇩': (8, [('flip', '⇧')]),
    '✖': (7, [('f', (.6, 5.6), (1.9, 6.8), (6.4, 1.7), (5.1, .5)), ('f', (5.1, 6.8), (6.4, 5.6), (1.9, .5), (.6, 1.7))]),
    '⋮': (3.2, dots((1.6, 6.4), (1.6, M_), (1.6, .9))), '⋯': (7.6, dots((1.3, M_), (3.8, M_), (6.3, M_))),
    '⌈': (3.8, [('l', 1.2, -1.2, 1.2, 7.6), ('l', 1.2, 7.6, 3.4, 7.6)]), '⌉': (3.8, [('l', 2.6, -1.2, 2.6, 7.6), ('l', .4, 7.6, 2.6, 7.6)]),
    '⌊': (3.8, [('l', 1.2, -1.2, 1.2, 7.6), ('l', 1.2, -1.2, 3.4, -1.2)]), '⌋': (3.8, [('l', 2.6, -1.2, 2.6, 7.6), ('l', .4, -1.2, 2.6, -1.2)]),
    '⟨': (3.8, [('l', 3, 7.8, .9, 3.3), ('l', .9, 3.3, 3, -1.2)]), '⟩': (3.8, [('l', .8, 7.8, 2.9, 3.3), ('l', 2.9, 3.3, .8, -1.2)]),
    '∓': (6.4, [('flip', '±')]), 'ᵀ': (4.2, [('l', .8, 7, 3.4, 7), ('l', 2.1, 7, 2.1, 3.6)]), '∘': (4.6, [('a', 2.3, M_, 1.2, 1.2, 0, 360)]),
    '∥': (5.4, [('l', 1.6, -.8, 1.6, 7.8), ('l', 3.8, -.8, 3.8, 7.8)]),
    '⊕': (8, RING + [('S', 4, .8, 4, 6.5), ('S', 1.1, M_, 6.9, M_)]), '⊖': (8, RING + [('l', 1.3, M_, 6.7, M_)]),
    '⊗': (8, RING + [('S', 1.9, 1.5, 6.1, 5.8), ('S', 1.9, 5.8, 6.1, 1.5)]), '⊘': (8, RING + [('l', 2, 1.7, 6, 5.6)]),
    '∬': (6.8, [('g', '∫', 0, 0, 1), ('g', '∫', 2.7, 0, 1)]), '∮': (4.6, [('g', '∫', .2, 0, 1), ('a', 2.3, 2.9, 1.5, 1.5, 0, 360)]),
    '∛': (8.4, [('g', '√', 1.3, 0, 1), ('g', '3', 0, 4.2, .55)]), '∜': (8.4, [('g', '√', 1.3, 0, 1), ('g', '4', 0, 4.2, .55)]),
    '↦': (10.4, [('g', '→', .7, 0, 1), ('l', 1.6, 1.3, 1.6, 5.98)]), '⇄': (9.4, arrow(.9, 5.3, 8.4) + arrow(8.4, 1.9, .9)),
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
    'ℝ': (7.8, [('l', 1, B_, 2.7, B_), ('L', 1, 0, 1, 7.27), ('L', 2.7, 0, 2.7, 7.27), ('l', 1, T_, 4.6, T_), ('a', 4.6, 5.4, 1.7, 7.27 - .4 - 5.4, -90, 90), ('l', 2.7, 2 * 5.4 - T_, 4.6, 2 * 5.4 - T_), ('l', 4.3, 3.7, 6.4, .5)]),
    'ℙ': (7.4, [('l', 1, B_, 2.7, B_), ('L', 1, 0, 1, 7.27), ('L', 2.7, 0, 2.7, 7.27), ('l', 1, T_, 4.6, T_), ('a', 4.6, 5.1, 1.8, T_ - 5.1, -90, 90), ('l', 2.7, 2 * 5.1 - T_, 4.6, 2 * 5.1 - T_)]),
    'ℕ': (8.8, [('l', 1, T_, 2.7, T_), ('l', 1, B_, 2.7, B_), ('L', 1, 0, 1, 7.27), ('L', 2.7, 0, 2.7, 7.27), ('l', 2.9, 6.7, 7.4, .6), ('l', 7.6, 0, 7.6, 7.27)]),
    'ℤ': (7.8, [('l', .9, T_, 6.8, T_), ('l', .9, B_, 6.8, B_), ('L', 4.7, T_, .9, .7), ('L', 6.7, 6.5, 2.9, B_)]),
    'ℂ': (8, [('a', 4.3, M_, 3.3, T_ - M_, 48, 312), ('L', 2.8, .8, 2.8, 6.5)]),
    'ℚ': (8.6, [('a', 4.3, M_, 3.4, T_ - M_, 0, 360), ('L', 2.8, .8, 2.8, 6.5), ('l', 4.9, 1.8, 7.3, -.7)]),
}
DRAWN['∉'] = (6.4, DRAWN['∈'][1] + [SL]); DRAWN['∌'] = (6.4, DRAWN['∋'][1] + [SL])
DRAWN['⊄'] = (6.4, DRAWN['⊂'][1] + [SL]); DRAWN['⊅'] = (6.4, DRAWN['⊃'][1] + [SL])
DRAWN['⊈'] = (6.4, DRAWN['⊆'][1] + [SL]); DRAWN['⊉'] = (6.4, DRAWN['⊇'][1] + [SL])

CODED = {'←': (6, arrow(5.2, M_, .7, 1.9)), '→': (6, arrow(.8, M_, 5.3, 1.9)), '↔': (6.4, arrow(3.2, M_, 5.8, 1.7) + arrow(3.2, M_, .6, 1.7))}       # (JetBrains Mono's are thin and small, and ← is in every program)

for _c in '⊕⊖⊗⊘':            # (half a unit more air on each side: A⊕B)
    DRAWN[_c] = (9, [('a', s[1] + .5) + s[2:] if s[0] == 'a' else ('l', s[1] + .5, s[2], s[3] + .5, s[4]) for s in DRAWN[_c][1]])

# --- Put right by hand: (size, weight, character) -> (left, top, step, rows), a row a hex figure a pixel; weight 0: both. SIDE: a letter's step
# made longer or shorter by so many pixels (0 or a size: which one) ---------------------------------------------------------------------------------
MEND = {}
SIDE = {}

FONTS = {}
def font(px, w):
    if (PATH, px, w) not in FONTS:
        f = ImageFont.truetype(PATH, px, layout_engine=ImageFont.Layout.RAQM)
        f.set_variation_by_axes([CODE_WEIGHT] if CODE else [14, w])
        FONTS[PATH, px, w] = f
    return FONTS[PATH, px, w]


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
    """a sign of DRAWN: its strokes as thick as those of Inter's + and letters, not in whole pixels: a level or upright one has one sharp edge, the rest
    of it is a grey row or column on the other side"""
    adv, parts = CODED[ch] if CODE and ch in CODED else DRAWN[ch]
    u, thick = px / 10, round(px * STROKE[w] * K) / K
    L, T, base = 3, int(px * 1.1), int(px * 1.1)            # (room round it, in pixels; base: the letters' line)
    room = CODE_STEP if CODE else FIT[px][0] + 1 if TYPED else 999
    if adv * u > room:                      # (as wide as a letter of code, or as a cell: smaller, its middle where it was, the strokes as they are)
        u = room / adv
        T = round(T - M_ * (px / 10 - u))
    W, H = int(adv * u) + 10, int(px * 1.6)
    im = Image.new('L', (W * K, H * K), 0)
    d = ImageDraw.Draw(im)
    def level(y, t):                        # the middle of a level stroke: grey outside, so what is between two is clear; along a capital's edge grey inside
        c = T - y * u
        low = (y < M_) if y in (T_, B_) else (y > M_) if abs(y - M_) > .05 else abs(round(c + t / 2) - t / 2 - c) < abs(round(c - t / 2) + t / 2 - c)
        return round(c + t / 2) - t / 2 if low else round(c - t / 2) + t / 2
    def upright(x, t): return round(L + x * u - t / 2) + t / 2
    # (a sloping stroke's height is counted from where the level ones came to lie, or an arrow's point is beside its shaft)
    ys = [p[2] for p in parts if p[0] == 'l' and p[2] == p[4] and p[2] not in (T_, B_)]
    ax = [(level(y, thick) + level(2 * M_ - y, thick)) / 2 for y in ys if any(abs(2 * M_ - y - z) < .01 for z in ys)]
    ax = ax[0] if ax else T - M_ * u
    X, Y = (lambda x: (L + x * u) * K), (lambda y: (ax - (y - M_) * u) * K)
    extra = []
    for p in parts:
        k, t = p[0], thick
        if k == 'L': k, t = 'l', max(1, round(thick * .6))      # (one of a double stroke)
        if k == 'S': k, t = 'l', thick * .8                     # (one across others)
        if k == 'l':
            _, x0, y0, x1, y1 = p
            if y0 == y1:
                c = level(y0, t)
                a, b = sorted((x0, x1))
                d.rectangle((round((L + a * u - t / 2)) * K, round((c - t / 2) * K), round(L + b * u + t / 2) * K - 1, round((c + t / 2) * K) - 1), fill=255)
            elif x0 == x1:
                c = upright(x0, t)
                b, e = sorted((T - y0 * u, T - y1 * u))
                d.rectangle((round((c - t / 2) * K), round(b) * K, round((c + t / 2) * K) - 1, round(e) * K - 1), fill=255)
            else:
                dx, dy = X(x1) - X(x0), Y(y1) - Y(y0)
                n = math.hypot(dx, dy); ox, oy = -dy / n * t * K / 2, dx / n * t * K / 2
                d.polygon([(X(x0) + ox, Y(y0) + oy), (X(x1) + ox, Y(y1) + oy), (X(x1) - ox, Y(y1) - oy), (X(x0) - ox, Y(y0) - oy)], fill=255)
                for x, y in ((X(x0), Y(y0)), (X(x1), Y(y1))): r = t * K / 2 - .5; d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        elif k == 'a':
            _, cx, cy, rx, ry, a0, a1 = p
            pts = []
            n = max(8, int(abs(a1 - a0) / 4))
            top, bot, lef, rig = level(cy + ry, t), level(cy - ry, t), upright(cx - rx, t), upright(cx + rx, t)
            mx, vx, my, vy = (lef + rig) / 2 * K, (rig - lef) / 2 * K, (top + bot) / 2 * K, (bot - top) / 2 * K
            for side in (1, -1):
                q = []
                for i in range(n + 1):
                    a = math.radians(a0 + (a1 - a0) * i / n)
                    q.append((mx + (vx + side * t * K / 2) * math.cos(a), my - (vy + side * t * K / 2) * math.sin(a)))
                pts += q if side == 1 else q[::-1]
            d.polygon(pts, fill=255)
        elif k == 'd':                      # (a dot: whole pixels across)
            n = DOT[px, w]; x, y = round(L + p[1] * u - n / 2), round(T - p[2] * u - n / 2)
            d.ellipse((x * K - 1, y * K - 1, (x + n) * K, (y + n) * K), fill=255)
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
    return bb[0] - L, bb[1] - base, im.crop(bb), max(1, round(adv * u))


# --- V210FONTS: --typed: the letters of a line that is typed, and of titles: one weight, two sizes, each in CASIO's cell for it, so that nothing of a
# line moves when they are chosen: 18 x 24 (its base line 19 rows down) and 12 x 18 (14 rows). What is wider or taller is made to fit --------------
TYPED_SIZES = (('big', 25), ('cell', 17))
FIT = {25: (17, 18, 4), 17: (12, 13, 3)}    # size: the widest ink, the most rows above the base line, below it
HEIGHTS = {25: (14, 18, 18), 17: (9, 12, 13)}       # the rows of an x, of a capital, of an l: whole ones, or every top is grey
IT, HV = 'it', 'hv'
SHAPED = {'\ue001': ('x', IT), '\ue002': ('y', IT), '\ue003': ('z', IT), '\ue004': ('θ', IT), '\ue005': ('i', IT), '\ue006': ('r', HV), '\ue007': ('e', IT)}
SHAPED.update({chr(0xe010 + i): (c, HV) for i, c in enumerate('fpnµmkMGTPE')})
SHAPED.update({chr(0xe020 + i): (c, HV) for i, c in enumerate('ABCDEFXYP')})
SHAPED.update({'\ue030': ('E', .74), '\ue031': ('10', .78), '\ue032': ('×', .7), '\ue033': ('r', .7, 6.2), '\ue034': ('g', .7, 6.2), '\ue035': ('⁻¹', 1)})
SHAPED.update({'\ue036': ('+', 1.2, -1.6), '\ue037': ('×', 1.15, -1.3), '\ue038': ('−', 1.2, -1.6), '\ue039': ('÷', 1.2, -1.6), '\ue03a': ('=', 1.15, -1.2)})      # (as large as CASIO's)
SHAPED.update({chr(0xe040 + i): (c, .78) for i, c in enumerate('0123456789')})
SHAPED.update({chr(0xe050 + i): (chr(65 + i), .78) for i in range(26)})
SHAPED.update({chr(0xe070 + i): (chr(97 + i), .78) for i in range(26)})
WD = 'wide'                                 # (as wide as Inter has them: in a title, which has no cells)
SHAPED.update({chr(0xe0c0 + i): (c, WD) for i, c in enumerate('mMWw')})
CONST = {0xe785: 'h', 0xe789: 'α', 0xe790: 'u', 0xe795: 'F', 0xe796: 'e', 0xe798: 'k', 0xe79a: 'R', 0xe79e: 'σ', 0xe7a2: 'g', 0xe7a5: 't', 0xe7a6: 'G', 0xe7ab: 'p', 0xe7ac: 'μ', 0xe7ad: 'N', 0xe7ae: 'A', 0xe7af: 'B'}
SHAPED.update({chr(0xe100 + c - 0xe780): (ch, IT) for c, ch in CONST.items()})
def typed_characters():
    m = characters()
    m = {c: x for c, x in m.items() if not (c >> 8 == 0xe8 or 0xe560 <= c <= 0xe582 or 0xe660 <= c <= 0xe682 or 0xe5e8 <= c <= 0xe5fd or 0xe5ec <= c <= 0xe5ef
        or 0xe521 <= c <= 0xe524 or 0xe526 <= c <= 0xe535 or 0xe621 <= c <= 0xe624 or 0xe626 <= c <= 0xe635 or 0xe69a <= c <= 0xe6a9 or 0xe6ae <= c <= 0xe6af or c in (0xe5a5, 0xe5ad))}
    m.update({0x90: '\ue001', 0xe6f0: '\ue002', 0xe6f1: '\ue002', 0xe6f2: '\ue003', 0xe6f3: '\ue003', 0xce: '\ue004', 0x7f50: '\ue005', 0xcd: '\ue006', 0xe5b0: '\ue007',
              0x0f: '\ue030', 0xb5: '\ue031', 0xe6f5: '\ue031', 0xe6fd: '\ue031', 0xe6f4: '\ue032', 0xe6fb: '\ue032', 0xe6fc: '\ue032', 0xac: '\ue033', 0xbc: '\ue034', 0xe5ca: '\ue035',
              0xe5b1: '\ue028', 0xe5b2: '\ue006', 0xe5b3: '\ue026', 0xe5b4: '\ue027', 0xe5cd: '₀', 0xe5ce: '₁', 0xe5cf: '₂'})
    m.update({ord('-'): '\ue038', 0x99: '\ue038', 0x87: '\ue038', ord('+'): '\ue036', 0x89: '\ue036', 0xa9: '\ue037', 0xb9: '\ue039', ord('='): '\ue03a', 0xe7ff: '-'})     # (E7FF: a hyphen, in a title)
    m.update({1 + i: chr(0xe010 + i) for i in range(11)})
    m.update({0x1a + i: chr(0xe020 + i) for i in range(6)})
    m.update({0xe730 + i: chr(0xe040 + i) for i in range(10)})
    m.update({0xe741 + i: chr(0xe050 + i) for i in range(26)})
    m.update({0xe761 + i: chr(0xe070 + i) for i in range(26)})
    m.update({c: chr(0xe100 + c - 0xe780) for c in CONST})
    m.update({0xe7c0 + i: chr(0xe0c0 + i) for i in range(4)})
    return m


def typed_glyph(px, w, ch):
    """as glyph(), in the cell: drawn eight times as large, its heights brought to whole rows, then made small"""
    N = 8
    wide, up, down = FIT[px]
    how = None
    if ch in SHAPED: ch, how = SHAPED[ch][0], SHAPED[ch][1:]
    if how and how[0] == WD: wide, how = 2 * wide, None
    if ch in DRAWN and not how:
        x, y, im, adv = drawn(px, w, ch)
        over = im.width - wide
        if over > 0: im = im.resize((wide, im.height), Image.BOX); adv = wide + 1
        if y < -up or y + im.height > down:
            top, bot = max(y, -up), min(y + im.height, down)
            im = im.resize((im.width, bot - top), Image.BOX); y = top
    else:
        size, lift, slant = px * N, 0, 0
        if how and how[0] == HV: w = 800
        elif how and how[0] == IT: slant = .19
        elif how: size, lift = int(px * N * how[0]), int(how[1] * px * N / 25) if len(how) > 1 else 0; w = min(760, int(w + (260 if how[0] < 1 else 800) * (1 - how[0])))
        f = font(size, w)
        ft = feat(ch[0])
        m, o = f.getmask2(ch, mode='L', features=ft, anchor='ls')
        adv = f.getlength(ch, features=ft) / N
        if not (m.size[0] and m.size[1]): return 0, 0, 0, 0, max(1, round(adv)), []
        g = Image.frombytes('L', m.size, bytes(m))
        x0, y0 = o[0], o[1] - lift
        if slant:
            W = g.width + int(slant * g.height) + 2
            s = Image.new('L', (W, g.height), 0)
            low = y0 + g.height
            for r in range(g.height): s.paste(g.crop((0, r, g.width, r + 1)), (int(round((g.height - r) * slant)), r))
            x0 -= int(round(low * slant)) + int(slant * g.height * .5); g = s
        # heights: rows above the line, in eighths, as Inter has them -> as we want them
        xh, cap, asc = (f.getbbox(c, anchor='ls')[1] for c in 'xHl')
        X, C, A = (-v * N for v in HEIGHTS[px])
        top, bot = y0, y0 + g.height
        base = unicodedata.normalize('NFD', ch)[0] if len(ch) == 1 else ch
        pts = [(0, 0)]
        if how and how[0] not in (IT, HV): pass
        elif len(base) == 1 and base.isalpha():
            if base.isupper(): pts.append((cap, C))
            else:
                pts.append((xh, X))
                if base in 'bdfhklijtβδζθλξ' and top < cap: pts.append((asc, A))
        elif ch.isdigit() and ch.isascii(): pts.append((cap, C))
        def to(v):
            if v >= 0: return v
            for (a, b), (c, d) in zip(pts, pts[1:]):
                if v >= c: return b + (d - b) * (v - a) / (c - a)
            return pts[-1][1] + v - pts[-1][0] if len(pts) > 1 else v
        t, b = to(top), to(bot)
        ku, kd = min(1, up * N / -t) if t < 0 else 1, min(1, down * N / b) if b > 0 else 1
        if len(pts) > 1 and t < -up * N:            # (an accent: only what is over the letter is made flatter)
            e = pts[1 if base.isupper() or len(pts) < 3 else 2][1]
            squash = (lambda v: v if v >= e else e + (v - e) * (up * N + e) / (e - t) if e > -up * N else v * ku)
            if e <= -up * N: squash = lambda v: v * ku
            if base.isupper() and t < e: k2 = up * N / -t; squash = lambda v: v * k2
        else: squash = lambda v: v * ku
        Y0, Y1 = math.floor(squash(t) / N) * N, math.ceil(b * kd / N) * N
        src = {}
        last = [squash(to(v)) if v < 0 else v * kd for v in range(top, bot + 1)]
        out = Image.new('L', (g.width, Y1 - Y0), 0)
        for r in range(g.height):
            a, z = int(round(last[r])), int(round(last[r + 1]))
            for q in range(a, z): out.paste(g.crop((0, r, g.width, r + 1)), (0, q - Y0))
        if out.width > wide * N:
            adv = adv * wide * N / out.width
            x0 = round(x0 * wide * N / out.width); out = out.resize((wide * N, out.height), Image.BOX)
        best = None                                 # moved to where it is sharpest
        for i in range(N):
            left = (x0 + i) % N
            W = -(-(left + out.width) // N)
            if W > wide and out.width <= wide * N and i: continue
            im = Image.new('L', (W * N, out.height), 0); im.paste(out, (left, 0))
            im = im.resize((W, out.height // N), Image.BOX)
            v = sum(p * p for p in im.getdata())
            if best is None or v > best[0]: best = (v, (x0 + i) // N, im)
        x, im, y = best[1], best[2], Y0 // N
        adv = max(1, round(adv))
    im = im.point(lambda v: min(15, (v + 8) // 17))
    bb = im.getbbox()
    if not bb: return 0, 0, 0, 0, adv, []
    return x + bb[0], y + bb[1], bb[2] - bb[0], bb[3] - bb[1], adv, list(im.crop(bb).getdata())


def glyph(px, w, ch):
    """(left, top, width, height, step, shades 0 to 15)"""
    if TYPED: return typed_glyph(px, w, ch)
    for ww in (w, 0):
        if (px, ww, ch) in MEND:
            x, y, adv, rows = MEND[px, ww, ch]
            return x, y, len(rows[0]), len(rows), adv, [int(c, 16) for r in rows for c in r]
    if ch in (LENT if CODE else DRAWN): x, y, im, adv = drawn(px, w, ch)
    else:
        adv = max(1, round(font(px, w).getlength(ch, features=feat(ch))))
        g = sharp(px, w, ch)
        if not g: return 0, 0, 0, 0, adv, []
        x, y, im = g
    if CODE: x, adv = x + (CODE_STEP - adv) // 2, CODE_STEP
    adv += SIDE.get((px, ch), 0) + SIDE.get((0, ch), 0)
    im = im.point(lambda v: min(15, (v + 8) // 17))
    bb = im.getbbox()
    if not bb: return 0, 0, 0, 0, adv, []
    return x + bb[0], y + bb[1], bb[2] - bb[0], bb[3] - bb[1], adv, list(im.crop(bb).getdata())


def mark(chars):
    """which code is which character: tests/v210signstest.py works it out again from mkchars.py"""
    return hashlib.sha256(''.join('%x=%s;' % (c, chars[c]) for c in sorted(chars)).encode()).hexdigest()[:16]


INTER = ['Letters of Inter, Copyright 2020 The Inter Project Authors (https://github.com/rsms/inter),', 'SIL Open Font License 1.1 (docs/licences/Inter-OFL.txt), changed for this screen. From Inter.ttf']
JETBRAINS = ['Letters of JetBrains Mono, Copyright 2020 The JetBrains Mono Project Authors (https://github.com/JetBrains/JetBrainsMono),',
             'SIL Open Font License 1.1 (docs/licences/JetBrainsMono-OFL.txt), changed for this screen. From JetBrainsMono.ttf']
def write(name, px, chars, sha):
    pages, order = [0, 0xe5, 0xe6, 0xe7, 0x7f] if TYPED else [0, 0xe5, 0xe6, 0xe8, 0x7f] + [0xe7] * (not CODE), sorted(chars)
    index = {p: [0] * 256 for p in pages}
    for i, c in enumerate(order): index[c >> 8][c & 255] = i + 1
    who = JETBRAINS if CODE else INTER
    out = ['/* V200FONT: made by tools/mkreadfont.py: do not edit. ' + who[0], '   %s, sha256 %s... */' % (who[1], sha[:16]), '/* characters %s */' % mark(chars),
           '#define RF_PX %d' % px, 'static uint16_t const rf_index[%d][256] = {' % len(pages)]
    for p in pages: out.append('    { ' + ','.join(map(str, index[p])) + ' },')
    out.append('};')
    total = 0
    for w, nm in zip(WEIGHTS, ('regular',) if CODE or TYPED else ('regular', 'bold')):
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


# the big signs of maths, each in the box that CASIO's has (math2d.c, sign_of): strokes as (width, points), y down. A row of it can be drawn more than once
def arc(cx, cy, rx, ry, a, b, n=24): return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
def flip(w, strokes): return [(k, [(w - x, y) for x, y in p]) for k, p in strokes]
BRACKET = [(2.5, arc(13.2, 10.5, 6.6, 9.6, 247, 180) + [(6.6, 10.5)] + arc(13.2, 10.5, 6.6, 9.6, 180, 113))]
BRACKET_S = [(1.9, arc(7.4, 7.5, 4.6, 6.8, 247, 180) + arc(7.4, 7.5, 4.6, 6.8, 180, 113))]
BRACE = [(2.4, [(11.4, 1.2)] + arc(9.8, 4.4, 3.1, 3.2, 270, 180) + [(6.7, 9)] + arc(3.6, 9, 3.1, 3.5, 0, 90)), (2.4, arc(3.6, 16, 3.1, 3.5, 270, 360) + [(6.7, 20.6)] + arc(9.8, 20.6, 3.1, 3.2, 180, 90) + [(11.4, 23.8)])]
INTEGRAL = [(2.7, arc(13.4, 5.2, 3.6, 4, 330, 180) + [(9.6, 14)] + [(9.6 - .25 * i, 14 + 2 * i) for i in range(1, 9)] + [(7.4, 41.8)] + arc(4, 41.8, 3.4, 3.9, 0, 150))]
INTEGRAL_S = [(1.9, arc(7.3, 3.2, 2, 2.3, 330, 180) + [(5.3, 10), (4.7, 18)] + arc(2.6, 24.8, 2, 2.3, 0, 150))]
SIGNS = [('open', 18, 21, BRACKET), ('close', 18, 21, flip(18 - 1, BRACKET)), ('brace', 16, 25, BRACE), ('unbrace', 16, 25, flip(16, BRACE)),
         ('int', 18, 47, INTEGRAL), ('sum', 32, 28, [(2.8, [(27.3, 1.4), (6.2, 1.4), (17, 14), (6.2, 26.6), (27.3, 26.6)])]), ('prod', 32, 28, [(2.8, [(4, 1.4), (28, 1.4)]), (2.8, [(8.6, 1.4), (8.6, 28)]), (2.8, [(23.4, 1.4), (23.4, 28)])]),
         ('open_s', 9, 15, BRACKET_S), ('close_s', 9, 15, flip(8, BRACKET_S)), ('int_s', 10, 28, INTEGRAL_S),
         ('sum_s', 16, 19, [(2, [(14.4, 1), (1.8, 1), (8.4, 9.5), (1.8, 18), (14.4, 18)])]), ('prod_s', 16, 19, [(2, [(.6, 1), (15.4, 1)]), (2, [(4, 1), (4, 19)]), (2, [(12, 1), (12, 19)])]),
         ('tick', 12, 8, [(1.7, [(.9, 3.9), (3.4, 2)]), (2.7, [(3.2, 1.6), (7.9, 9.5)])])]
def sign_picture(w, h, strokes):
    N = 16
    im = Image.new('L', (w * N, h * N), 0); d = ImageDraw.Draw(im)
    for k, p in strokes:
        r = k * N / 2
        q = [(x * N, y * N) for x, y in p]
        for a, b in zip(q, q[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            nx, ny = (b[1] - a[1]) / L * r, (a[0] - b[0]) / L * r
            d.polygon([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], fill=255)
        for x, y in q[1:-1]: d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return im.resize((w, h), Image.BOX).point(lambda v: min(15, (v + 8) // 17))
def write_signs():
    data, rec = bytearray(), []
    for n, w, h, s in SIGNS:
        rec.append('{%d,%d,%d}' % (len(data), w, h)); v = list(sign_picture(w, h, s).getdata())
        for r in range(h):
            row = v[r * w:(r + 1) * w] + [0] * (w & 1)
            data += bytes(row[i] << 4 | row[i + 1] for i in range(0, len(row), 2))
    out = ['/* made by tools/mkreadfont.py --typed: the big signs of maths, drawn there. 4 bits a pixel */', 'static struct { uint16_t at; uint8_t w, h; } const rf_signs[%d] = {' % len(rec), '    ' + ','.join(rec), '};',
           'static uint8_t const rf_signs_px[%d] = {' % len(data)] + ['    ' + ','.join(map(str, data[i:i + 40])) + ',' for i in range(0, len(data), 40)] + ['};']
    open(OUT + 'readfont_signs.h', 'w').write('\n'.join(out) + '\n')
    print('signs', len(data) + 4 * len(rec), 'bytes')
def sheet_signs(d, z=8):
    im = Image.new('L', (sum(s[1] + 4 for s in SIGNS), 52), 30); x = 2
    for n, w, h, s in SIGNS: im.paste(sign_picture(w, h, s).point(lambda v: v * 17), (x, 2)); x += w + 4
    im.resize((im.width * z, im.height * z), 0).save(d + '/signs.png')


def sheet(d, name, px, chars, z=4):
    order = sorted(chars); cell = int(px * 1.7); cols = 34
    for w in WEIGHTS[:1 if CODE or TYPED else 2]:
        im = Image.new('L', (cols * cell, (len(order) + cols - 1) // cols * cell), 0)
        for i, c in enumerate(order):
            x, y, gw, gh, adv, v = glyph(px, w, chars[c])
            X, Y = i % cols * cell + 4, i // cols * cell + int(px * 1.15)
            im.paste(40, (X, Y, X + adv, Y + 1))
            for k, s in enumerate(v):
                if s and X + x + k % gw < im.width and Y + y + k // gw < im.height: im.putpixel((X + x + k % gw, Y + y + k // gw), max(s * 17, 40))
        im.resize((im.width * z, im.height * z), 0).save('%s/%s-%d.png' % (d, name, w))


if __name__ == '__main__':
    PATH, CODE, TYPED = sys.argv[1], '--code' in sys.argv, '--typed' in sys.argv
    sha = hashlib.sha256(open(PATH, 'rb').read()).hexdigest()
    chars = typed_characters() if TYPED else characters()
    if CODE:                                # (no letters of other languages: 6 KB instead of 30)
        chars = {c: x for c, x in chars.items() if x.isascii() or len(x) == 1 and (not x.isalpha() or 'α' <= x <= 'ω' or 'Α' <= x <= 'Ω')}
    from fontTools.ttLib import TTFont
    have = TTFont(PATH).getBestCmap()
    LENT = set(CODED) | {c for c in DRAWN if not all(ord(x) in have for x in c) and all(p[0] not in ('g', 'flip') for p in DRAWN[c][1])}     # (signs the font for code has not)
    gone = [c for c in chars if chars[c] not in (LENT if CODE else DRAWN) and chars[c] not in SHAPED and not all(ord(x) in have for x in chars[c])]
    print('in CASIO\'s letters:', ' '.join(chars[c] for c in gone))
    for c in gone: del chars[c]
    for name, px in (('code', CODE_PX),) if CODE else TYPED_SIZES if TYPED else SIZES:
        if '--sheet' in sys.argv: sheet(sys.argv[sys.argv.index('--sheet') + 1], name, px, chars)
        else: write(name, px, chars, sha)
    if TYPED: sheet_signs(sys.argv[sys.argv.index('--sheet') + 1]) if '--sheet' in sys.argv else write_signs()
