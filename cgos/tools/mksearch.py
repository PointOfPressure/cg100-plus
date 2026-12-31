#!/usr/bin/env python3
"""V210SEARCHICON: Search's cell for HOME (assets/home_search.png), drawn on the same grid as Link's (mklink.py): a magnifier. Run tools/mkpacked.py
after it. tools/mksearch.py [FILE.png]: the picture elsewhere, for a preview"""
import math, os, sys
from mklink import Pic, cell, HERE, PLAIN, LIT
PLAIN['G'], LIT['G'] = 'f8fcf8', 'f8fcf8'       # the shine on the glass: white on the lit tile too


def ring(p, cx, cy, r0, r1, c, part=lambda dx, dy: True):
    """the pixels r0 to r1 from a point between four pixels"""
    for y in range(p.h):
        for x in range(p.w):
            dx, dy = x + .5 - cx, y + .5 - cy
            if r0 < math.hypot(dx, dy) <= r1 and part(dx, dy):
                p.p[y][x] = c


def handle(p, x, y, n, w, c):
    """n steps down to the right, w px across"""
    for i in range(n):
        for k in range(w):
            p.p[y + i - k // 2 + w // 4][x + i + (k + 1) // 2 - w // 4] = c


def search():
    p = Pic()
    handle(p, 50, 27, 11, 9, 'N')
    handle(p, 52, 29, 8, 5, 'O')
    ring(p, 43, 20, 0, 9, 'B')
    ring(p, 43, 20, 9, 11.3, 'N')
    ring(p, 43, 20, 5, 7.1, 'G', lambda dx, dy: dx < 0 and dy < 0)
    return p


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'assets', 'home_search.png')
    cell(search()).save(out)
