#!/usr/bin/env python3
"""V210SIGNS: signs and code on the pages that are read look like the letters beside them. docs/reports/REPORT-v210signs.md
    tests/v210signstest.py [-v] [part ...]
1. all      the letters were made from mkchars.py as it is now (a character added there moves the codes behind it); every character of a note, of Help and of
            the subjects' texts has a smooth letter, in each size and weight; the pictures of ⇐ ↦ on a page are smooth
2. weight   a sign's strokes are as thick as the letters': between + and l, give or take a fifth; dots no smaller than a full stop; the middle of = ∪ ∩ ∈ ... is that of +
3. code     every letter nine pixels wide, none of 0O 1lI| the same; every character of a note's code has one; a page is as high as with CASIO's; every line fits
4. off      without the file, and with Smooth Notes off: CASIO's letters, no grey; the Python app never has ours
5. licence  JetBrains Mono's is in the repository, the credits name it
SIGNS_SRC=folder: other readfont_*.h. Prints 'passed N of M'."""
import scratch
import glob, io, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.abspath('../../tools'))
import mkreadfont
SIM, VERB = os.path.abspath(os.environ.get('CG_SIM', '../sim/build/sim')), '-v' in sys.argv
SRC = os.environ.get('SIGNS_SRC', '../src')
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['all', 'weight', 'code', 'off', 'licence']
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8')))
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:600]))

CHARS = mkreadfont.characters()                 # CASIO's code -> the character
CODE_OF = {}
for c, x in sorted(CHARS.items(), reverse=True): CODE_OF[x] = c
CODE_OF.update({chr(c): c for c in range(33, 127) if CHARS.get(c) == chr(c)})         # (V210FONTS: CASIO's prefixes and hexadecimal figures are letters too)
PAGE = {0: 0, 0xe5: 1, 0xe6: 2, 0xe8: 3, 0x7f: 4, 0xe7: 5}
class Font:
    def __init__(self, name):
        p = '%s/readfont_%s.h' % (SRC, name)
        self.t = open(p).read() if os.path.exists(p) else ''
        head = self.t[:self.t.find('static rf_glyph_t')]
        self.index = [list(map(int, r.split(','))) for r in re.findall(r'^    \{ ([\d,]+) \},', head, re.M)] or [[0] * 256] * 5
        self.mark = (re.findall(r'/\* characters (\w+) \*/', self.t) or [''])[0]
        self.set = {}
        for w in ('regular', 'bold'):
            m = re.search(r'rf_%s\[\d+\] = \{(.*?)\};.*?rf_%s_px\[\d+\] = \{(.*?)\};' % (w, w), self.t, re.S)
            if m: self.set[w] = [tuple(map(int, g.split(','))) for g in re.findall(r'\{([-\d,]+)\}', m[1])], list(map(int, re.findall(r'\d+', m[2])))
    def has(self, code): return (code >> 8) in PAGE and PAGE[code >> 8] < len(self.index) and self.index[PAGE[code >> 8]][code & 255]
    def glyph(self, w, ch):
        """the letter's ink, 0 to 1, its left, top (from the base line) and step"""
        g, px = self.set[w]
        at, x, y, gw, gh, adv = g[self.has(CODE_OF[ch]) - 1]
        n = (gw + 1) // 2
        b = np.array(px[2 * at:2 * at + n * gh], int).reshape(gh, n)
        a = np.stack([b >> 4, b & 15], 2).reshape(gh, -1)[:, :gw]
        return a / 15., x, y, adv
FONT = {n: Font(n) for n in ('small', 'normal', 'large', 'code')}
READ = ('small', 'normal', 'large')
NOTES = {f: open(f, encoding='utf-8').read() for f in sorted(glob.glob('../notes/**/*.md', recursive=True)) if '/build/' not in f}
def code_blocks(t): return re.findall(r'^```code\n(.*?)^```', t, re.S | re.M)
def page(text, scroll=0, **e):
    f = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8')
    f.write(text); f.close()
    env = dict({k: v for k, v in os.environ.items() if not k.startswith('SIM_')}, SIM_APP='note', SIM_NOTE=f.name, SIM_NOTETITLE='t', SIM_NOTESHOT=str(scroll), SIM_FULL='1', **{k: str(v) for k, v in e.items()})
    r = subprocess.run([SIM], env=env, capture_output=True, timeout=120)
    os.unlink(f.name)
    return (np.array(Image.open(io.BytesIO(r.stdout)).convert('RGB')).astype(int) if r.stdout[:2] == b'P6' else np.zeros((224, 396, 3), int)), r.stderr.decode('utf-8', 'replace')
def greys(a, x0=0): return len(np.unique(a[24:222, x0:376].reshape(-1, 3), axis=0))

if 'all' in PARTS:
    for n in READ + ('code',):
        f = FONT[n]
        now = {c: x for c, x in CHARS.items() if f.has(c)}
        check('all: %s was made from mkchars.py as it is: tools/mkreadfont.py' % n, f.mark and f.mark == mkreadfont.mark(now), (f.mark, mkreadfont.mark(now)))
    import importlib.util
    spec = importlib.util.spec_from_file_location('mkchars_', '../../tools/mkchars.py'); mk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mk)
    def codes(ch):                              # as cudb_text gives them
        c = mk.M.get(ord(ch), ord(ch))
        if isinstance(c, int): return [c]
        out, i = [], 0
        while i < len(c):
            two = c[i] in (0x7f, 0xe5, 0xe6, 0xe7, 0xe8)
            out.append(c[i] << 8 | c[i + 1] if two else c[i]); i += 1 + two
        return out
    used = {}
    for f, t in NOTES.items():
        for ch in set(t): used.setdefault(ch, f)
    used = {ch: f for ch, f in used.items() if ch > ' ' and not (0x300 <= ord(ch) < 0x370)}
    # our own English, in CASIO's codes: Help, the subjects, Computer Science, Discrete, Statistics in Words
    ours = {}
    for f in sorted(sum((glob.glob('../src/' + g) for g in ('help.c', 'sci*.c', 'sci*.inc', 'cs*.c', 'dm*.c', 'x_statnotes.c')), [])):
        for q in re.findall(r'"((?:[^"\\\n]|\\.)*)"', open(f, encoding='latin-1').read()):
            b = re.sub(r'\\x([0-9a-fA-F]{2})', lambda m: chr(int(m[1], 16)), q).encode('latin-1', 'replace')
            i = 0
            while i < len(b):
                two = b[i] in (0x7f, 0xe5, 0xe6, 0xe7, 0xe8) and i + 1 < len(b)
                # (A7: a mark in GCSE's own maths, no letter; BB: the key in Computer Science's hint, which is always CASIO's)
                if (two or b[i] > 0x7f) and b[i] not in (0xa7, 0xbb): ours.setdefault(b[i] << 8 | b[i + 1] if two else b[i], os.path.basename(f))
                i += 1 + two
    for n in READ:
        gone = {ch: f for ch, f in used.items() if any(not FONT[n].has(c) for c in codes(ch))}
        check('all: %s: every character of %d notes is smooth' % (n, len(NOTES)), len(used) > 100 and not gone, gone)
        gone = {hex(c): f for c, f in ours.items() if not FONT[n].has(c)}
        check('all: %s: ... and of Help and the subjects' % n, len(ours) > 20 and not gone, gone)
        gone = ''.join(sorted(x for c, x in CHARS.items() if not FONT[n].has(c)))
        check('all: %s: only four hands and a theme\'s name have none' % n, gone == ''.join(sorted('☜☞☝☟悟空')), gone)
    for s in '⇐↦':
        for z in range(3):
            a = page(s + '\n', SIM_TEXTSIZE=z)[0]
            check('all: %s on a page, size %d: smooth' % (s, z), greys(a) > 4, greys(a))

def cut(g, at, across=False):
    """the thickness of the strokes met going down (across: along) a line through a sign: at: where, 0 to 1"""
    a = g.T if across else g
    v = a[:, min(a.shape[1] - 1, int(at * a.shape[1]))]
    runs, sum_ = [], 0
    for q in list(v) + [0]:
        if q > .07: sum_ += q
        elif sum_: runs.append(sum_); sum_ = 0
    return runs
# where to cut, how many strokes there are
LEVEL = {'=': (.5, 2), '−': (.5, 1), '≡': (.5, 3), '∈': (.75, 3), '⊂': (.75, 2), '⊃': (.25, 2), '⊆': (.75, 3), '⇒': (.3, 2), '⇐': (.7, 2), '⇔': (.5, 2), '≤': (.35, None), '≥': (.65, None), '⊥': (.1, 1), '∃': (.4, 3)}
UPRIGHT = {'∪': (.3, 2), '∩': (.7, 2), '⊥': (.3, 1), '∥': (.5, 2)}
if 'weight' in PARTS:
    for n in READ:
        for w in ('regular', 'bold'):
            F = FONT[n]
            plus, l = cut(F.glyph(w, '+')[0], .15)[0], max(cut(F.glyph(w, 'H')[0], .3, True))
            lo, hi = plus * .85, l * 1.15
            for part, across in ((LEVEL, False), (UPRIGHT, True)):
                for s, (at, k) in part.items():
                    r = cut(F.glyph(w, s)[0], at, across)
                    if k is None: r = r[-1:]     # (the bar under it)
                    check('weight: %s, %s: %s %s' % (n, w, s, 'upright' if across else 'level'), len(r) == (k or 1) and all(lo <= q <= hi for q in r), (np.round(r, 2), round(lo, 2), round(hi, 2)))
            stop = F.glyph(w, '.')[0].sum()
            for s in '∴∵': check('weight: %s, %s: %s: dots no smaller than a full stop' % (n, w, s), F.glyph(w, s)[0].sum() >= 3 * stop * .95, (F.glyph(w, s)[0].sum() / 3, stop))
            mid = lambda s: (lambda g: g[2] + g[0].shape[0] / 2.)(F.glyph(w, s))
            off = {s: mid(s) - mid('+') for s in '=≡∈⊂∪∩⇒⇐⇔∴∵∅≈'}
            check('weight: %s, %s: on the same middle as +' % (n, w), all(abs(v) <= 1 for v in off.values()), off)

C = FONT['code']
if 'code' in PARTS:
    steps = {g[5] for g in C.set['regular'][0]} if C.set else None
    check('code: all letters are nine wide', steps == {9}, steps)
    check('code: ... and none reaches into the next', C.set and all(g[1] >= -1 and g[1] + g[3] <= 10 for g in C.set['regular'][0]))
    if C.set:
        for t in ('0O', '1lI|', '5S', '8B', '2Z', "\'`", '({[', '<≤', '>≥', '=≠', '-_'):
            pic = [C.glyph('regular', x) for x in t]
            d = [np.abs(np.pad(a[0], ((a[2] + 20, 30 - a[2] - a[0].shape[0]), (a[1] + 2, 12 - a[1] - a[0].shape[1]))) - np.pad(b[0], ((b[2] + 20, 30 - b[2] - b[0].shape[0]), (b[1] + 2, 12 - b[1] - b[0].shape[1])))).sum()
                 for i, a in enumerate(pic) for b in pic[:i]]
            check('code: %s are not alike' % t, min(d) > 4, d)
    lines = [(f, l) for f, t in NOTES.items() for b in code_blocks(t) for l in b.split('\n')]
    gone = {ch for _, l in lines for ch in l if not C.has(CODE_OF.get(ch, 0xffff))}
    check('code: every character of the notes\' %d lines has a letter' % len(lines), len(lines) > 200 and not gone, gone)
    def whole(f):
        text = '\n\n'.join('```code\n' + b + '```' for b in code_blocks(NOTES[f])) + '\n'
        a, b = (re.findall(r'^NOTE .*|^NFIG .*', page(text, -1, **e)[1], re.M) for e in ({}, dict(SIM_NOPART='rfc')))
        return a == b and a and not any(q.startswith('NFIG') for q in a), (a, b)
    have = [f for f in NOTES if code_blocks(NOTES[f])]
    bad = {f: r[1] for f, r in zip(have, pool.map(whole, have)) if not r[0]}
    check('code: in all %d notes that have some it fits, and is as high as in CASIO\'s letters' % len(have), len(have) > 20 and not bad, bad)

PROG = '```code\nx ← 0\nWHILE x ≤ 10 AND "a" ≠ _b[1]\n  OUTPUT x\n```\n'
if 'off' in PARTS:
    on, no, off = page(PROG)[0], page(PROG, SIM_NOPART='rfc')[0], page(PROG, SIM_SMOOTHTEXT=0)[0]
    check('off: code is smooth', greys(on) > 8, greys(on))
    check('off: without the file CASIO\'s', greys(no) <= 4, greys(no))
    check('off: Smooth Notes off is the same', (no == off).all())
    for z in (0, 2): check('off: code has one size (Text Size %d)' % z, (page(PROG, SIM_TEXTSIZE=z)[0][30:] == on[30:]).all())
    def app(keys, **e):
        env = dict({k: v for k, v in os.environ.items() if not k.startswith('SIM_')}, SIM_APP='os', SIM_STORE=tempfile.mkdtemp(), **e)
        return subprocess.run([SIM] + keys.split(), env=env, capture_output=True, timeout=120).stdout
    for name, keys in (('the shell', 'POW NEXTTAB 2 POW 1 0 EXE'), ('the files', 'POW')):
        a, b = app(keys, SIM_SMOOTHTEXT='1'), app(keys, SIM_SMOOTHTEXT='0')
        check('off: Python, %s: CASIO\'s letters' % name, a[:2] == b'P6' and a == b)

if 'licence' in PARTS:
    p = '../../docs/licences/JetBrainsMono-OFL.txt'
    lic = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
    check('licence: it is here', 'JetBrains Mono Project Authors' in lic and 'SIL OPEN FONT LICENSE' in lic and 'PERMISSION & CONDITIONS' in lic)
    for f, words in (('../../NOTICE.md', 'docs/licences/JetBrainsMono-OFL.txt'), ('../../README.md', 'JetBrains Mono'), ('../src/sysapp.c', 'JetBrains Mono, (C) its authors, SIL OFL 1.1'), ('../src/readfont_code.h', 'SIL Open Font License')):
        check('licence: %s names it' % f[6:], words in open(f, encoding='utf-8').read())
print('v210signstest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
