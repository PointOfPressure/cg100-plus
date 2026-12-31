"""V210SHEETS: a formula sheet read off the screen, for the suites that check its words and formulas. The notes page draws a line word by
word and scrolls by screens, so the pieces are put together again: every line of words as one string, every formula in the linear form the
simulator logs, in the order they come, each once."""
import re


def unesc(s): return re.sub(r'\\x([0-9a-f]{2})', lambda m: chr(int(m.group(1), 16)), s)


SIGNS = {'\xe5\xc2': '²', '\xe5\xc3': '³', '\x87': '-', '\xb9': '÷', '\xa9': '×', '\xe6\x47': 'θ', '\xe6\x4f': 'π', '\x86': '√', '\x9c': '°', '\x8c': '°', '\xe6\x4b': 'μ',
         '\xe6\x51': 'σ', '\x10': '≤', '\x12': '≥', '\x11': '≠', '\xe6\xc4': '∩', '\xe6\xc3': '∪', '\xe5\xc0': '⁰', '\x90': 'x', '\xe6\xb1': '≈', '\xe6\xb2': '≡',
         '\xe6\xd6': '⇔', '\xe5\xbe': '±', '\xe5\xbf': '∓', '\x7f\x53': '∞', '\xe6\x91': '→', '\xe5\x94': '…', '\xe8\x7c': '…', '\xe6\xbb': '∫'}


def plain(s):
    """Casio's codes as the signs they are"""
    return re.sub('|'.join(map(re.escape, sorted(SIGNS, key=len, reverse=True))), lambda m: SIGNS[m.group()], s)


def frames(log):
    """per key (the first: before any): ([(kind, x, y, text)] drawn, the frame's hash)"""
    out, cur, h = [], [], ''
    for l in log:
        if l.startswith('KEY '): out.append((cur, h)); cur = []
        elif l.startswith(('TEXT ', 'MATH ', 'FIELD ')):
            p = l.split(' ', 3)
            if len(p) > 3: cur.append(('TEXT' if p[0] == 'TEXT' else 'MATH', int(p[1]), int(p[2]), unesc(p[3])))
        elif l.startswith('COST '): h = l.split()[-1]
    out.append((cur, h))
    return out


def lines(f):
    """one screen's lines, from the top: ('T', the words of one row put together) and ('M', a formula)"""
    out, row, at, was = [], '', None, None
    for kind, x, y, t in f:
        if was == (kind, x - 1, y, t): continue     # (Casio's letters in bold: drawn twice)
        was = (kind, x, y, t)
        if kind == 'MATH':
            if row.strip(): out.append(('T', row.strip()))
            row, at = '', None; out.append(('M', t)); continue
        if at is not None and y != at and row.strip(): out.append(('T', row.strip())); row = ''
        row += (' ' if row and row[-1] != ' ' and t[:1] not in ' ,:;' else '') + t; at = y         # (a table's words come one by one)
    if row.strip(): out.append(('T', row.strip()))
    return out


def walked(log, downs):
    """the page scrolled by its last 'downs' keys: (screens until nothing moves, the lines in order, each once, 'T words' or 'M formula')"""
    fr = frames(log)[-1 - downs:]
    n = next((k for k in range(1, len(fr)) if fr[k][1] == fr[k - 1][1]), len(fr))
    seen, out = set(), []
    for f, _ in fr[:n]:
        for l in lines(f):
            l = l[0] + ' ' + plain(l[1])
            if l not in seen: seen.add(l); out.append(l)
    return n, out
