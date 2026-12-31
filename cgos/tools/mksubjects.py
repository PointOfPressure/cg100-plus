#!/usr/bin/env python3
"""The subjects' icons on HOME (src/subject.h), on the grid of Casio's own and in their four colours: mklink.py's.

    tools/mksubjects.py          writes assets/home_subj.png: a cell of 92 x 64 for each, in the order of subject.h's list, over the
                                 same when lit; then run tools/mkpacked.py
    tools/mksubjects.py FILE     ... and all of them, plain and lit, three times as big, into FILE to look at

A new subject: a function that draws it, and its place in ICONS. Pictures are about 38 x 28, in x 27 to 65, y 9 to 37."""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mklink import Pic, cell, HERE, W


def dots(p, x0, y0, rows):
    """a small drawing, a letter a pixel; a blank leaves what is there"""
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != ' ':
                p.p[y0 + y][x0 + x] = c


def line(p, x0, y0, x1, y1, c='N', w=2):
    n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(n + 1):
        x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
        p.rect(x, y, x + w - 1, y + w - 1, c)


def disc(p, cx, cy, r, c):
    """its middle between four pixels"""
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            if (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= r * r:
                p.p[y][x] = c


def biology():
    """a leaf, its veins, its stalk"""
    p = Pic()
    import math
    # two arcs from the tip (63, 9) to the foot (33, 33)
    for y in range(8, 38):
        for x in range(27, 67):
            u, v = x + .5, y + .5
            a = math.hypot(u - 37, v - 9)       # each circle goes through both ends
            b = math.hypot(u - 60, v - 36)
            if a <= 26.5 and b <= 27.5:
                p.p[y][x] = 'N' if a > 24.4 or b > 25.4 else 'B'
    line(p, 28, 36, 57, 13)
    line(p, 41, 25, 41, 17)
    line(p, 49, 19, 49, 13)
    line(p, 41, 26, 51, 26)
    line(p, 48, 20, 57, 20)
    return p


def chemistry():
    """a conical flask, half full"""
    p = Pic()
    for y in range(12, 37):
        half = 5 if y < 19 else 5 + (y - 18) * 13 // 18
        half = min(half, 17)
        p.rect(46 - half, y, 45 + half, y, 'N')
        inner = half - 2 if y < 19 else half - 3
        if y < 35:
            p.rect(46 - inner, y, 45 + inner, y, 'O' if y >= 25 else '.')
    p.rect(38, 9, 53, 12, 'N', 1)
    p.rect(43, 28, 45, 30, '.')
    p.rect(48, 31, 50, 33, '.')
    p.p[36][29] = p.p[36][62] = '.'
    return p


def physics():
    """an atom: two orbits and a nucleus"""
    p = Pic()
    import math
    for tilt in (28, -28):
        t = math.radians(tilt)
        for y in range(7, 40):
            for x in range(24, 69):
                dx, dy = x + .5 - 46, y + .5 - 23.5
                u, v = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)
                if (u / 20.4) ** 2 + (v / 8.4) ** 2 <= 1 and (u / 18.2) ** 2 + (v / 6.2) ** 2 > 1:
                    p.p[y][x] = 'N'
    disc(p, 46, 23.5, 5, 'O')
    disc(p, 63, 14, 3.1, 'B')
    disc(p, 29, 14, 3.1, 'B')
    return p


def computing():
    """a chip with 01 on it"""
    p = Pic()
    for k in range(4):
        x = 34 + 7 * k
        p.rect(x, 9, x + 1, 37, 'N')
    for k in range(3):
        y = 16 + 6 * k
        p.rect(28, y, 63, y + 1, 'N')
    p.box(31, 12, 60, 34, 'B', 1)
    zero = [' .... ', '......', '..  ..', '..  ..', '..  ..', '..  ..', '..  ..', '..  ..', '..  ..', '......', ' .... ']
    one = ['  .. ', ' ... ', '.... ', '  .. ', '  .. ', '  .. ', '  .. ', '  .. ', '  .. ', '.....', '.....']
    dots(p, 38, 18, zero)
    dots(p, 48, 18, one)
    return p


def gcse():
    """Pythagoras' triangle: its right angle, the sides that make it"""
    p = Pic()
    for y in range(10, 36):
        w = (y - 10) * 34 // 25
        p.rect(29, y, 31 + w, y, 'N')
        if w >= 4 and y < 34:
            p.rect(31, y, 31 + w - 4, y, 'O')
    p.rect(31, 26, 38, 33, '.')
    p.rect(31, 26, 38, 27, 'N')
    p.rect(37, 26, 38, 33, 'N')
    return p


def maths():
    """a curve, the area under it, the axes"""
    p = Pic()
    def f(x):
        return 14 + (x - 50) * (x - 50) / 22 if x < 56 else 15.6 + (x - 56) * .55
    for x in range(33, 63):
        for y in range(9, 34):
            if y > f(x) and 39 <= x <= 57:
                p.p[y][x] = 'O'
    for x in range(33, 64):
        y = f(x)
        y2 = f(x + 1)
        for v in range(int(min(y, y2)), int(max(y, y2)) + 2):
            if 9 <= v < 34:
                p.p[v][x] = 'B'
                p.p[v + 1 if v < 33 else v][x] = 'B'
    p.rect(31, 9, 32, 37, 'N')
    p.rect(28, 34, 65, 35, 'N')
    return p


def further():
    """a matrix, two by two"""
    p = Pic()
    for x0, x1, s in ((29, 30, 1), (62, 63, -1)):
        p.rect(x0, 9, x1, 37, 'N')
        a, b = (x0, x0 + 5) if s > 0 else (x1 - 5, x1)
        p.rect(a, 9, b, 10, 'N')
        p.rect(a, 36, b, 37, 'N')
    for cx, cy, c in ((40, 17, 'B'), (53, 17, 'O'), (40, 30, 'O'), (53, 30, 'B')):
        disc(p, cx, cy, 4, c)
    return p


ICONS = [maths, further, biology, chemistry, physics, computing, gcse]

if __name__ == '__main__':
    im = Image.new('RGB', (W * len(ICONS), 128))
    for i, f in enumerate(ICONS):
        im.paste(cell(f()), (W * i, 0))
    im.save(os.path.join(HERE, '..', 'assets', 'home_subj.png'))
    if len(sys.argv) > 1:
        im.resize((im.width * 3, im.height * 3), Image.NEAREST).save(sys.argv[1])
