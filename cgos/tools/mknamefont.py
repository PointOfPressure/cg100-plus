#!/usr/bin/env python3
"""The letters of the power-off picture "Name" (src/boot.c, name_begin), as outlines: src/namefont.c.
The big first letter is made from Orbitron Black, the name beside it from Michroma, each stroke a little heavier, as in
CG100+'s own wordmark (mkboot.py). Both are under the SIL Open Font License 1.1 (docs/licences).
    python3 tools/mknamefont.py Orbitron[wght].ttf Michroma-Regular.ttf        (needs fontTools)

The bytes, packed with deflate, are glyphs one after the other:
    u8 set (0 the name's, 1 the big letters'), u8 code's page (0, or Casio's 0xE5, 0xE6), u8 code, u8 how far to the next
    u8 rings; 0xff: made of two others, then u8 the first one's number, u8 the second's, i8 x and i8 y of the second
    each ring: u8 its points, a bit a point (1: on the outline, 0: a curve's control point), then x and y of each, from
    the point before: an i8, or -128 and an i16
A set's capitals are CAP high, y up. Outer rings go anticlockwise. The accents have page 1 and a number for code."""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from deflate import pack
from langlist import ACCENTS
CAP = (80, 180)                         # (boot.c: NAME_CAP)
BOLD = 0.017                            # of a capital's height: what each side of a stroke grows by (mkboot.py's 0.45 px of 26)
big = instancer.instantiateVariableFont(TTFont(sys.argv[1]), {'wght': 900})
small = TTFont(sys.argv[2])


def codes(which):
    """(page, code, character)"""
    if which: out = [(0, ord(c), c) for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789']
    else: out = [(0, c, chr(c)) for c in range(32, 127)]
    for i, c in enumerate(ACCENTS):
        if c == ' ': continue
        out.append((0xE5, i, c))
        if not which: out.append((0xE6, i, c.lower()))
    if not which: out += [(0xE6, 0x1F, 'ß'), (0xE6, 0x20, 'ÿ'), (0xE6, 0x25, 'œ')]
    return out


def bolder(ring, d):
    """each point moved out by d (TrueType: clockwise, y up; a hole gets smaller)"""
    out, n = [], len(ring)
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = ring[i - 1][:2], ring[i][:2], ring[(i + 1) % n][:2]
        u, v = (bx - ax, by - ay), (cx - bx, cy - by)
        lu, lv = (u[0] ** 2 + u[1] ** 2) ** .5 or 1, (v[0] ** 2 + v[1] ** 2) ** .5 or 1
        n1, n2 = (-u[1] / lu, u[0] / lu), (-v[1] / lv, v[0] / lv)
        k = d / max(.5, 1 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((bx + (n1[0] + n2[0]) * k, by + (n1[1] + n2[1]) * k, ring[i][2]))
    return out


def outline(f, name, k, bold):
    g = f['glyf'][name]
    pts, ends, on = g.getCoordinates(f['glyf'])
    rings, a = [], 0
    for e in ends:
        r = [(x, y, o & 1) for (x, y), o in zip(pts[a:e + 1], on[a:e + 1])]
        a = e + 1
        r = [p for i, p in enumerate(r) if p[:2] != r[i - 1][:2]]
        if bold: r = bolder(r, bold)
        r = [(round(x * k), round(y * k), o) for x, y, o in r][::-1]
        while not r[0][2]: r = r[1:] + r[:1]            # (it starts on the outline)
        rings.append(r)
    return rings


def number(v): return bytes([v & 255]) if -127 <= v <= 127 else b'\x80' + (v & 0xffff).to_bytes(2, 'big')


def glyph(rings):
    b = bytearray([len(rings)])
    x = y = 0
    for r in rings:
        b.append(len(r))
        bits = [p[2] for p in r] + [0] * 7
        b += bytes(sum(bits[i + j] << (7 - j) for j in range(8)) for i in range(0, len(r), 8))
        for px, py, _ in r:
            b += number(px - x) + number(py - y)
            x, y = px, py
    return bytes(b)


data, n = bytearray(), 0
for which, f in enumerate((small, big)):
    cap = f['OS/2'].sCapHeight
    k, bold, cmap, at = CAP[which] / cap, 0 if which else BOLD * cap, f.getBestCmap(), {}

    def add(page, code, name):
        global n
        data.extend(bytes([which, page, code, min(255, round(f['hmtx'][name][0] * k))]) + glyph(outline(f, name, k, bold)))
        at[name] = n
        n += 1
    parts, two = [], []
    for page, code, c in codes(which):
        if ord(c) not in cmap: continue
        g = f['glyf'][cmap[ord(c)]]
        if g.isComposite() and page: two.append((page, code, cmap[ord(c)], g.components))
        else: add(page, code, cmap[ord(c)])
    for _, _, name, cs in two:
        assert len(cs) == 2 and not (cs[0].x or cs[0].y), name
        for c in cs:
            if c.glyphName not in at: add(1, len(parts), c.glyphName); parts.append(c.glyphName)
    for page, code, name, cs in two:
        data.extend(bytes([which, page, code, min(255, round(f['hmtx'][name][0] * k)), 0xff, at[cs[0].glyphName], at[cs[1].glyphName],
                           round(cs[1].x * k) & 255, round(cs[1].y * k) & 255]))
        assert max(abs(cs[1].x * k), abs(cs[1].y * k)) < 128
        n += 1
z = pack(bytes(data))
o = ['/* Made by tools/mknamefont.py: do not edit. The name\'s letters are made from Michroma, Copyright 2011 The Michroma Project',
     '   Authors (https://github.com/googlefonts/Michroma-font), the big ones from Orbitron, Copyright 2018 The Orbitron Project',
     '   Authors (https://github.com/theleagueof/orbitron), with Reserved Font Name: "Orbitron". SIL Open Font License 1.1',
     '   (docs/licences/Michroma-OFL.txt, Orbitron-OFL.txt), these outlines too. */', '#include <stdint.h>', '',
     'int const namefont_len = %d, namefont_zlen = %d, namefont_n = %d;' % (len(data), len(z), n),
     'uint8_t const namefont_z[%d] = {' % len(z)]
for i in range(0, len(z), 24): o.append('    ' + ' '.join('%d,' % v for v in z[i:i + 24]))
o.append('};')
open(HERE + '/../src/namefont.c', 'w').write('\n'.join(o) + '\n')
print(n, 'glyphs,', len(data), 'bytes,', len(z), 'packed')
