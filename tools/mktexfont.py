#!/usr/bin/env python3
"""V210TEX: the letters of maths where it is read (cgos/src/tex.h): Computer Modern, from the AMS Type 1 fonts (SIL Open Font License 1.1,
docs/licences/AMSFonts-OFL.txt), at the five sizes a page needs, fitted to this screen and written as 16 shades a pixel: cgos/src/texfont.h (which
letter is where) and cgos/src/texfont_{15,17,19,24,28}.h.
    python3 tools/mktexfont.py DIR              DIR: the folder pfb of https://mirrors.ctan.org/fonts/amsfonts.zip
    python3 tools/mktexfont.py DIR --sheet OUT  a picture of every letter, 3 times as large, thin above bold maths
What is ours: a letter's foot, its middle and its top stand on whole rows of pixels (thin strokes were half grey in two rows), upright letters stand
where their stems are sharpest, whole-pixel steps, and + − = and their like are drawn anew, one row thick. Bold Maths is the same letters with their
strokes made thicker while they are drawn (txfont_draw.h; a set of its own would take 90 KB): the picture shows it as HEAVY makes it."""
import hashlib, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from fontTools import t1Lib
from fontTools.pens.recordingPen import DecomposingRecordingPen
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE + '/../cgos/src/'
# em: (the design size of the letters, of the signs, x-height in rows, the row of the bar of a fraction above the base line)
SIZES = {15: (7, 7, 7, 4), 17: (8, 8, 7, 5), 19: (9, 9, 8, 5), 24: (10, 10, 10, 7), 28: (12, 10, 12, 8)}
HEAVY = (.36, .16)                          # (a stroke grows by so many pixels at each side, across and up)
K = 16                                      # points a pixel
GREEK = 'alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi o pi rho sigma sigma1 tau upsilon phi1 chi psi omega'.split()
GREEK_AT = [0xE640 + i for i in range(25)]
UPPER = {0xE542: 'Gamma', 0xE543: 'Delta', 0xE547: 'Theta', 0xE54A: 'Lambda', 0xE54D: 'Xi', 0xE54F: 'Pi', 0xE551: 'Sigma', 0xE554: 'Upsilon', 0xE555: 'Phi',
         0xE557: 'Psi', 0xE558: 'Omega'}
LATIN = {0xE540: 'A', 0xE541: 'B', 0xE544: 'E', 0xE545: 'Z', 0xE546: 'H', 0xE548: 'I', 0xE549: 'K', 0xE54B: 'M', 0xE54C: 'N', 0xE54E: 'O', 0xE550: 'P', 0xE553: 'T', 0xE556: 'X'}
DIGITS = 'zero one two three four five six seven eight nine'.split()
# a sign: its font and name. R: roman, M: the slanted, S: signs, A, B: the AMS's two
SIGNS = {'(': 'R parenleft', ')': 'R parenright', '[': 'R bracketleft', ']': 'R bracketright', '{': 'S braceleft', '}': 'S braceright', '|': 'S bar', '/': 'M slash',
         ',': 'M comma', '.': 'M period', ':': 'R colon', ';': 'R semicolon', '!': 'R exclam', '?': 'R question', '%': 'R percent', '&': 'R ampersand', '#': 'R numbersign',
         '$': 'R dollar', '@': 'R at', '*': 'S asteriskmath', "'": 'S prime', '<': 'M less', '>': 'M greater', '~': 'S similar', '_': 'R hyphen',
         0x10: 'S lessequal', 0x12: 'S greaterequal', 0x13: 'S arrowdblright', 0x7F53: 'S infinity', 0x7F54: 'A angle', 0xE5A0: 'S logicalnot',
         0xE690: 'S arrowleft', 0xE691: 'S arrowright', 0xE692: 'S arrowup', 0xE693: 'S arrowdown', 0xE694: 'S arrowboth', 0xE6AA: 'S periodcentered', 0xE6AC: 'S triangle',
         0xE6B1: 'S approxequal', 0xE6B6: 'S proportional', 0xE6B9: 'M partialdiff', 0xE6BC: 'A measuredangle', 0xE6BD: 'S element', 0xE6BE: 'S owner',
         0xE6BF: 'S reflexsubset', 0xE6C0: 'S reflexsuperset', 0xE6C1: 'S propersubset', 0xE6C2: 'S propersuperset', 0xE6C3: 'S union', 0xE6C4: 'S intersection', 0xE6CB: 'S emptyset',
         0xE6CC: 'S existential', 0xE6CE: 'S logicalor', 0xE6CF: 'S logicaland', 0xE6D0: 'S universal', 0xE6D1: 'S circleplus', 0xE6D2: 'S circleminus', 0xE6D3: 'S circlemultiply',
         0xE6D4: 'S circledivide', 0xE6D5: 'S perpendicular', 0xE6D6: 'S arrowdblboth', 0xE6D7: 'S bardbl', 0xE6DA: 'S nabla', 0xE6DB: 'A therefore', 0xE6DC: 'A because', 0xE6DD: 'S prime',
         0xE862: 'A harpoonleftright', 0xE863: 'B R', 0xE864: 'B P', 0xE865: 'B Z', 0xE866: 'B N', 0xE867: 'B Q', 0xE868: 'B C', 0xE869: 'S angbracketleft', 0xE86A: 'S angbracketright',
         0xE86B: 'S floorleft', 0xE86C: 'S floorright', 0xE86D: 'S ceilingleft', 0xE86E: 'S ceilingright', 0xE86F: 'M lscript', 0xE873: 'S openbullet', 0xE875: 'S dagger', 0xE87B: 'S similarequal',
         0xE87C: 'dots', 0xE594: 'cdots', 0xE8EB: 'S arrowdblleft', 0xE8EC: 'maps', 0xE6C5: 'not S element', 0xE6C9: 'not S propersubset', 0xE6B4: 'cong', 0x8C: 'S openbullet'}
# drawn anew, in bars on whole rows: (its step in tenths of the letters' size)
BARS = {'-': 7.78, '+': 7.78, '=': 7.78, 0xE5BE: 7.78, 0xE5BF: 7.78, 0xE6B2: 7.78, 0x11: 7.78, 0xA9: 7.78, 0xB9: 7.78}
BIG = {'int': ('integraltext', 'integraldisplay'), 'sum': ('summationtext', 'summationdisplay'), 'prod': ('producttext', 'productdisplay'), 'oint': ('contintegraltext', 'contintegraldisplay')}
PFB = sys.argv[1] if len(sys.argv) > 1 else ''


FONTS = {}
def font(name):
    if name not in FONTS: FONTS[name] = t1Lib.T1Font('%s/%s.pfb' % (PFB, name)).getGlyphSet()
    return FONTS[name]
def family(k, em):
    d, s = SIZES[em][:2]
    return {'R': 'cmr%d' % d, 'M': 'cmmi%d' % d, 'D': 'cmbx%d' % d, 'S': 'cmsy%d' % s, 'A': 'msam%d' % s, 'B': 'msbm%d' % s, 'X': 'cmex10'}[k]


def outline(fnt, name):
    """(step, contours), in ems"""
    g = font(fnt)
    pen = DecomposingRecordingPen(g)
    g[name].draw(pen)
    out, cur = [], []
    for op, a in pen.value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'curveTo':
            p0, (p1, p2, p3) = cur[-1], a
            for i in range(1, 17):
                t = i / 16; u = 1 - t
                cur.append(tuple(u ** 3 * p0[k] + 3 * u * u * t * p1[k] + 3 * u * t * t * p2[k] + t ** 3 * p3[k] for k in (0, 1)))
        elif op in ('closePath', 'endPath'):
            if len(cur) > 2: out.append(np.array(cur, float) / 1000)
    return g[name].width / 1000, out


def fit(cs, em, kind):
    """the outline in pixels, its foot, middle and top on whole rows. kind: letter (its middle too), sign (not at all)"""
    y0, y1 = min(c[:, 1].min() for c in cs), max(c[:, 1].max() for c in cs)
    knots = {}
    X = SIZES[em][2]
    def zone(v):
        if abs(v) < .03: return 0
        if abs(v - .4306) < .025: return X
        if .6 < v < .73: return round(.665 * em if v < .673 else .69 * em)         # (figures; capitals and the tall ones)
        return round(v * em) if v < 0 else v * em
    if kind == 'letter':
        knots[y0] = zone(y0)
        knots[y1] = zone(y1)
        if y0 < -.1: knots[0] = 0
        if y1 > .6 and kind == 'letter': knots.setdefault(.4306, X * (1 if knots[y1] >= X + 2 else .9))
        elif y0 < -.1 and y1 > .46: knots[.4306] = X
    ks = sorted(knots)
    res = []
    for c in cs:
        y = np.interp(c[:, 1], ks, [knots[k] for k in ks]) if ks else c[:, 1] * em
        res.append(np.stack([c[:, 0] * em, y], 1))
    return res


def raster(cs, dx=0., heavy=False):
    """(left, top, shades 0 to 1) of an outline in pixels; top: rows down from the base line"""
    x0, x1 = min(c[:, 0].min() for c in cs) + dx, max(c[:, 0].max() for c in cs) + dx
    y0, y1 = min(c[:, 1].min() for c in cs), max(c[:, 1].max() for c in cs)
    L, T = math.floor(x0) - 1, math.ceil(y1) + 1
    w, h = math.ceil(x1) + 1 - L, T - math.floor(y0) + 1
    acc = np.zeros((h * K, w * K), bool)
    for c in cs:
        im = Image.new('1', (w * K, h * K))
        ImageDraw.Draw(im).polygon([((x + dx - L) * K - .5, (T - y) * K - .5) for x, y in c], fill=1)
        acc ^= np.array(im)
    if heavy: acc = thick(acc)
    return L, -T, acc.reshape(h, K, w, K).mean((1, 3))
def thick(a):
    rx, ry = HEAVY[0] * K, HEAVY[1] * K
    out = a.copy()
    for j in range(-int(ry), int(ry) + 1):
        r = int(rx * math.sqrt(max(0, 1 - (j / ry) ** 2)))
        s = np.roll(a, j, 0)
        for i in range(-r, r + 1): out |= np.roll(s, i, 1)
    return out


def bars(ch, em, heavy):
    """+ and its like: (left, top, shades, step)"""
    step = round(BARS[ch] * em / 10)
    a = SIZES[em][3]
    w = step - 2 * max(1, round(.056 * em))
    w -= 1 - w % 2                          # (odd: + has a middle)
    m, x = (w - 1) // 2, (step - w) // 2
    H = a + m + 6
    g = np.zeros((H + 8, w + 2))
    k = 1.0
    def row(r, x0=0, x1=None):              # r: rows above the base line, 1: the first
        g[H - r, 1 + x0:1 + (w if x1 is None else x1)] = 1
        if heavy: g[H - r + 1, 1 + x0:1 + (w if x1 is None else x1)] = np.maximum(g[H - r + 1, 1 + x0:1 + (w if x1 is None else x1)], .5)
    def col(top, bot):
        for r in range(bot, top + 1):
            g[H - r, 1 + m] = 1
            if heavy: g[H - r, 2 + m] = max(g[H - r, 2 + m], .5)
    gap = max(3, round(.2 * em))
    two = round(.27 * em)               # (between the bars of =)
    if ch == '-': row(a)
    elif ch == '+': row(a); col(a + m, a - m)
    elif ch in (0xE5BE, 0xE5BF):
        up = ch == 0xE5BE
        q = m - 1
        c = a + (2 if up else 0)
        row(c); col(c + q, c - q); row(c - q - 1 if up else c + q + 2)
    elif ch in ('=', 0x11): row(a - two // 2 + two); row(a - two // 2)
    elif ch == 0xE6B2: row(a + gap); row(a); row(a - gap)
    elif ch == 0xB9:
        row(a)
        r = max(1, round(.05 * em))
        for c in (a + gap + r, a - gap - r + 1):
            for i in range(-(r - 1), r + 1): g[H - c + (0 if r == 1 else 0), 1 + m] = 1; g[H - c - 1, 1 + m] = 1; g[H - c - 1:H - c + 1, m:m + 3] = np.maximum(g[H - c - 1:H - c + 1, m:m + 3], .55); g[H - c - 1:H - c + 1, 1 + m] = 1
    if ch in (0xA9, 0x11):                  # slanted strokes, from the outline of a line
        t = .042 * em
        q = m * .72
        cy, cx = a - .5, m + .5
        def bar(x0, y0, x1, y1):
            n = math.hypot(x1 - x0, y1 - y0); ox, oy = -(y1 - y0) / n * t / 2, (x1 - x0) / n * t / 2
            return np.array([(x0 + ox, y0 + oy), (x1 + ox, y1 + oy), (x1 - ox, y1 - oy), (x0 - ox, y0 - oy)])
        for c in ([bar(cx - q, cy - q, cx + q, cy + q), bar(cx - q, cy + q, cx + q, cy - q)] if ch == 0xA9 else [bar(cx - .19 * em, cy - .36 * em, cx + .19 * em, cy + .36 * em)]):
            L, T, s = raster([c], 0, heavy)
            for j in range(s.shape[0]):
                for i in range(s.shape[1]):
                    y, xx = H + T + j, 1 + L + i
                    if s[j, i] and 0 <= y < g.shape[0] and 0 <= xx < g.shape[1]: g[y, xx] = max(g[y, xx], min(1, s[j, i] * 1.15))
    return x - 1, -H, g, step


def glyph(what, em, heavy):
    """(left, top, shades, step)"""
    if what in BARS: return bars(what, em, heavy)
    k, _, name = what.partition(' ')
    if k in ('dots', 'cdots'):
        _, cs = outline(family('M', em), 'period')
        cs = fit(cs, em, 'letter')
        cx = sum((c[:, 0].min() + c[:, 0].max()) / 2 for c in cs) / len(cs)
        up = 0 if k == 'dots' else SIZES[em][3] - .5 - (min(c[:, 1].min() for c in cs) + max(c[:, 1].max() for c in cs)) / 2
        gap = round(.27 * em)
        return (*raster([c + np.array([gap * (i + .5) - cx, up]) for i in range(3) for c in cs], 0, heavy), 3 * gap)
    if k == 'maps':
        x, y, g, step = glyph('S arrowright', em, heavy)
        X, Y, s, _ = glyph('S mapsto', em, heavy)
        return (*join((x, y, g), (X, Y, s)), step)
    if k == 'not':
        x, y, g, step = glyph(name, em, heavy)
        _, sl = outline(family('S', em), 'negationslash')
        bb = [min(c[:, 0].min() for c in sl), max(c[:, 0].max() for c in sl)]
        X, Y, s = raster([c * em + np.array([step / 2 - (bb[0] + bb[1]) / 2 * em, 0]) for c in sl], 0, heavy)
        return (*join((x, y, g), (X, Y, s)), step)
    if k == 'cong':
        x, y, g, step = bars('=', em, heavy)
        X, Y, s, _ = glyph('S similar', em, heavy)
        return (*join((x, y, g), (X, Y - round(.27 * em), s)), step)
    fnt = family(k, em)
    adv, cs = outline(fnt, name)
    if k == 'X':                            # the large signs hang from their top: put round the axis, a whole number of rows high
        top, bot = max(c[:, 1].max() for c in cs) * em, min(c[:, 1].min() for c in cs) * em
        h = round(top - bot)
        s = h / (top - bot)
        a = SIZES[em][3] - .5
        up = math.floor(h / 2 + a + .5)
        cs = [np.stack([c[:, 0] * em, (c[:, 1] * em - top) * s + up], 1) for c in cs]
    else: cs = fit(cs, em, 'letter' if k in 'RMDB' and name not in ('parenleft', 'parenright', 'bracketleft', 'bracketright', 'slash', 'less', 'greater', 'comma') else 'sign')
    step = max(1, round(adv * em))
    best = None
    for d in ((0, 1, -1, 2, -2, 3, -3) if k in 'RDB' else (0,)):
        r = raster(cs, d / 8, heavy)
        v = (r[2] ** 2).sum() - abs(d) * .02 * r[2].shape[0]
        if best is None or v > best[0] + 1e-9: best = (v, r)
    return (*best[1], step)
def join(a, b):
    x, y = min(a[0], b[0]), min(a[1], b[1])
    w, h = max(q[0] + q[2].shape[1] for q in (a, b)) - x, max(q[1] + q[2].shape[0] for q in (a, b)) - y
    g = np.zeros((h, w))
    for X, Y, s in (a, b): g[Y - y:Y - y + s.shape[0], X - x:X - x + s.shape[1]] = np.maximum(g[Y - y:Y - y + s.shape[0], X - x:X - x + s.shape[1]], s)
    return x, y, g


def letters():
    """[(what, the sizes it is in)], {code: [slanted, upright, bold]} as places in the first"""
    ids, table = [], {}
    def add(what, sizes=None):
        ids.append((what, sizes))
        return len(ids)
    main = (17, 19, 24, 28)
    for i in range(26):
        for base in (65, 97):
            c = chr(base + i)
            table[base + i] = [add('M ' + c), add('R ' + c), add('D ' + c, main)]
    table[0x90] = table[ord('x')]
    for i, n in enumerate(DIGITS): a = add('R ' + n); table[48 + i] = [a, a, add('D ' + n, main)]
    for c, n in zip(GREEK_AT, GREEK): a = add('M ' + n); table[c] = [a, a, 0]
    table[0xCE] = table[0xE647]
    for c, n in UPPER.items(): a = add('R ' + n); table[c] = [a, a, 0]
    for c, n in LATIN.items(): table[c] = [table[ord(n)][1]] * 2 + [0]
    for c in BARS: a = add(c); table[ord(c) if isinstance(c, str) else c] = [a, a, 0]
    table[0x87] = table[ord('-')]
    for c, n in SIGNS.items(): a = add(n); table[ord(c) if isinstance(c, str) else c] = [a, a, 0]
    big = {'hat': (add('R circumflex'), 0), 'acc': (add('R dotaccent'), 0), 'root': (add('S radical'), 0)}
    for n, (t, d) in BIG.items(): big[n] = (add('X ' + t), add('X ' + d, (19, 24, 28)))
    return ids, table, big


def packed(em, ids, heavy):
    glyphs, px = [], bytearray()
    for what, sizes in ids:
        if sizes and em not in sizes: glyphs.append((0, 0, 0, 0, 0, 0)); continue
        x, y, g, step = glyph(what, em, heavy)
        q = np.minimum(15, (g * 15 + .5).astype(int))
        ys, xs = np.nonzero(q)
        q = q[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        x += xs.min(); y += ys.min()
        if len(px) & 1: px.append(0)
        glyphs.append((len(px) // 2, x, y, q.shape[1], q.shape[0], step))
        for r in q:
            r = list(r) + [0] * (len(r) & 1)
            px += bytes(r[i] << 4 | r[i + 1] for i in range(0, len(r), 2))
    return glyphs, px


HEAD = '''/* V210TEX: made by tools/mktexfont.py: do not edit. Letters of Computer Modern, from the AMS fonts, Copyright (c) 1997, 2009 American Mathematical
   Society (http://www.ams.org), SIL Open Font License 1.1 (docs/licences/AMSFonts-OFL.txt), changed for this screen */
'''
def main():
    ids, table, big = letters()
    if '--sheet' in sys.argv:
        out = sys.argv[sys.argv.index('--sheet') + 1]
        for em in SIZES:
            rows = []
            for heavy in (False, True):
                gl, px = packed(em, ids, heavy)
                im = Image.new('L', (396, 900), 255); x, y = 4, em + 4
                for (at, gx, gy, w, h, step) in gl:
                    if not w: continue
                    if x + step + 6 > 390: x = 4; y += int(em * 1.5)
                    for j in range(h):
                        for i in range(w):
                            v = px[2 * at + j * ((w + 1) // 2) + i // 2]; v = v >> 4 if not i & 1 else v & 15
                            if v and 0 <= x + gx + i < 396 and 0 <= y + gy + j < 900: im.putpixel((x + gx + i, y + gy + j), 255 - 17 * v)
                    x += step + 5
                rows.append(im.crop((0, 0, 396, y + em)))
            full = Image.new('L', (396, sum(r.height for r in rows)), 255); y = 0
            for r in rows: full.paste(r, (0, y)); y += r.height
            full.resize((full.width * 3, full.height * 3), Image.NEAREST).save('%s/tex%d.png' % (out, em))
        return
    o = [HEAD + '#pragma once', '#include <stdint.h>', 'enum { TX_N = %d, TX_CODES = %d%s };' % (len(ids), len(table), ''.join(', TX_%s = %d' % (n.upper(), a) + (', TX_%s_BIG = %d' % (n.upper(), b) if b else '') for n, (a, b) in big.items())),
         '/* Casio\'s code: the letter slanted, upright, bold; 0: there is none */', 'typedef struct { uint16_t code, it[3]; } tx_map_t;', '#ifdef TX_MAP', 'static tx_map_t const tx_map[%d] = {' % len(table)]
    o += ['    ' + ' '.join('{ 0x%x, { %d, %d, %d } },' % (c, *table[c]) for c in sorted(table)[i:i + 6]) for i in range(0, len(table), 6)]
    open(OUT + 'texfont.h', 'w').write('\n'.join(o + ['};', '#endif', '']))
    for em, (_, _, xh, axis) in SIZES.items():
        o = [HEAD + '#define TX_EM %d' % em]
        for heavy in (False,):
            nm = 'thin'
            gl, px = packed(em, ids, heavy)
            o += ['static tx_glyph_t const tx_glyphs[%d] = {' % len(gl)] + ['    ' + ' '.join('{%d,%d,%d,%d,%d,%d},' % g for g in gl[i:i + 8]) for i in range(0, len(gl), 8)] + ['};']
            o += ['static uint8_t const tx_px[%d] = {' % len(px)] + ['    ' + ','.join(map(str, px[i:i + 40])) + ',' for i in range(0, len(px), 40)] + ['};']
            import zlib
            print(em, nm, len(gl), 'letters', len(px) + 8 * len(gl), 'bytes, packed about', len(zlib.compress(bytes(px), 9)) + 4 * len(gl))
        open(OUT + 'texfont_%d.h' % em, 'w').write('\n'.join(o + ['']))
if __name__ == '__main__': main()
