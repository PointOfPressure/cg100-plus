#!/usr/bin/env python3
"""v210glidetest: a row whose text is cut shows all of it when it is lit: it slides (V210GLIDE, src/slide.c, docs/reports/REPORT-v210glide.md).

    tests/v210glidetest.py [-v] [part ...]     time strip fit key held title still vanilla search languages themes places one

The panel is looked at after each step (SIM_ANIMDIR). A step may change the row's own strip and nothing else, and it is the step before,
two pixels to the left: that every step is so says that the whole line goes past, in the row's colours. The topics and their long names are
made here (notes.py), a name one pixel too wide too."""
import scratch
import contextlib, io, os, re, sys, tempfile
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from v210glidelib import run, slides, par, W, H
sys.path.insert(0, '../tools')
import notes
parts = [a for a in sys.argv[1:] if a != '-v']
passed = total = 0
def want(p): return not parts or p in parts
def check(name, ok, what=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s: %s' % ('ok' if ok else 'FAIL', name, str(what)[:600]))

LET = dict(zip('abcdefghijklmnopqrstuvwxyz ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
def T(w): return ' '.join(LET[c] for c in w)
SRC = '../src/'
THEMES = ['Light'] + [n for n in re.findall(r'^\s+PALX?\("([^"]+)"', open(SRC + 'theme.c').read(), re.M) if n != 'Light']


def pack(names):
    """a folder with a physics file of these topics, 3.1.1 on"""
    src, out = tempfile.mkdtemp(), tempfile.mkdtemp()
    os.mkdir(src + '/physics')
    for i, (t, body) in enumerate(names):
        open('%s/physics/%02d.md' % (src, i), 'w', encoding='utf-8').write('ref: 3.1.%d\ngroup: All\nfind: q%d\n\n# %s\n\n%s\n' % (i + 1, i, t, body))
    with contextlib.redirect_stdout(io.StringIO()): notes.build(out, [src], False)
    return out
LONG = 'Forced Vibrations, Resonance and the Effects of Damping on Both'
WORDS = 'The amplitude is greatest when the driving frequency equals the natural frequency of it.'
D = pack([('Circular Motion', 'It turns.'), (LONG, WORDS), ('Simple Harmonic Motion', 'It swings.')] + [('%s, part %d' % (LONG, k), 'More.') for k in range(4, 9)])
N = dict(SIM_NOTES=D, SIM_SUBJ='maths=aqa,physics', SIM_NUMS='0')
def topics(keys, d=D, **kw): return run('OK ' + keys, app='physics', **dict(N, SIM_NOTES=d, **kw))
def shots(r): return [(r.ev[a], s) for a, s in zip(r.at, r.shots)]
def strip(r):
    """what is wrong with the pictures of the first round: '' nothing"""
    l = shots(r)
    first = next((i for i, (e, _) in enumerate(l) if e[0] == 'SLIDE'), 0)
    if not first: return 'nothing slides'
    rest, before, boxes = l[first - 1][1], None, {}
    im = lambda b: np.frombuffer(b, np.uint8).reshape(H, W, 3)
    for e, s in l[first:]:
        if e[0] != 'SLIDE': return 'then %s' % (e,)
        boxes[e[1:5]] = True
        if len(boxes) > 1: break
        x, y, w, h, off = e[1:6]
        d = (im(rest) != im(s)).any(axis=2)
        d[y:y + h, x:x + w] = False
        if d.any(): return 'outside its strip at %s' % (e,)
        if off < 0: return '' if s == rest else 'not as it was at the end'
        if before and 0 < off - before[0] < 40:
            d = off - before[0]
            if (im(s)[y:y + h, x:x + w - d] != im(before[1])[y:y + h, x + d:x + w]).any(): return 'not the same line %d further at %s' % (d, e)
        before = off, s
    return ''

if want('time') or want('strip'):
    r = topics('DOWN PAUSE=15000')
    s = slides(r)
    t0 = [e for e in r.ev if e[0] == 'FRAME'][-1][1]
    end = s[0][6] if s else 0
    go = [e for e in s if e[7] <= t0 + 400 + 16 * end / 2 + 40]
    check('time: 0.4 s, then it goes', s and 390 <= s[0][7] - t0 <= 420, s[:1])
    check('time: 2 pixels a step', [e[5] for e in go][:len(go) - 1] == list(range(2, 2 * len(go), 2))[:len(go) - 1] and go[-1][5] == end, [e[5] for e in go][:9])
    check('time: a step every 16 ms', {b[7] - a[7] for a, b in zip(go, go[1:])} == {16}, {b[7] - a[7] for a, b in zip(go, go[1:])})
    back = [e for e in s if e[5] < 0]
    ends = [e for e in s if e[5] == end]
    check('time: three times', len(back) == 3 == len(ends) and s[-1][5] == -1, (len(back), len(ends)))
    check('time: a second at the end, back at once', all(b[7] - a[7] == 1000 for a, b in zip(ends, back)), (ends, back))
    check('time: then it rests', len(s) == 3 * len(go) + 3, len(s))
    check('strip', not strip(r), strip(r))

if want('fit') or want('search'):
    def widths(names):
        l = topics('PAUSE=1', pack([(n, 'x') for n in names]), SIM_TEXTW='1').err
        return dict(zip(names, [int(b) - int(a) for a, b in re.findall(r'^TEXT -?\d+ -?\d+ (?:%s)\nTEXTW (-?\d+) -?\d+ (-?\d+)' % '|'.join(map(re.escape, names)), l, re.M)]))
    base = widths(['Mm', 'Mmm', 'Mi', 'Mii', 'Ml', 'Mll', 'Mt', 'Mtt'])
    one = {c: base['M' + c + c] - base['M' + c] for c in 'milt'}
    M = base['Mi'] - one['i']
    room = slides(topics('DOWN PAUSE=600'))[0][3]
    def exact(w):
        for a in range(60):
            for b in range(20):
                for c in range(20):
                    if M + a * one['m'] + b * one['i'] + c * one['t'] == w: return 'M' + 'm' * a + 'i' * b + 't' * c
if want('fit'):
    names = ['Wide', exact(room), exact(room + 1)]
    d = pack([(n, 'x') for n in names])
    a, b = topics('DOWN PAUSE=3000', d), topics('DOWN DOWN PAUSE=3000', d)
    check('fit: %d pixels in %d: nothing moves' % (room, room), names[1] and not slides(a) and any(names[1] in t[2] for t in a.text), slides(a)[:2])
    check('fit: %d in %d: it slides, by one pixel' % (room + 1, room), slides(b) and slides(b)[0][5:7] == (1, 1), slides(b)[:2])
    check('fit: a short row never', not slides(topics('PAUSE=4000')))

if want('key'):
    for name, at in (('on its way', 900), ('at its end', 4000), ('before it goes', 300)):
        r, q = topics('DOWN PAUSE=%d DOWN' % at), topics('DOWN DOWN')
        l = shots(r)
        k = [i for i, e in enumerate(r.ev) if e == ('KEY', 'DOWN')][-1]
        after = [(e, s) for a, (e, s) in zip(r.at, l) if a > k]
        rest = [s for a, (e, s) in zip(r.at, l) if a < k and e[0] != 'SLIDE'][-1]
        if at > 400: check('key %s: the row as it was first, then the key' % name, after and after[0][0][:1] == ('SLIDE',) and after[0][0][5] == -1 and after[0][1] == rest and all(e[0] != 'SLIDE' for e, _ in after[1:]), [e for e, _ in after][:4])
        check('key %s: the screen as without' % name, r.raw == q.raw and r.shots[-1] == q.shots[-1])
    r = topics('DOWN PAUSE=900 SHIFT PAUSE=1200')
    check('key: SHIFT too, then it begins again', [e[5] for e in slides(r) if e[5] < 0] == [-1] and slides(r)[-1][5] > 40, [e[5] for e in slides(r)][-3:])

if want('held'):
    r = topics('DOWN DOWN DOWN:1500 PAUSE=1500')
    k = r.ev.index(('KEY', 'PAUSE=1500')) if ('KEY', 'PAUSE=1500') in r.ev else 0
    check('held: nothing slides while DOWN repeats', k and all(e[0] != 'SLIDE' for e in r.ev[:k]) and slides(r), [e for e in r.ev[:k] if e[0] == 'SLIDE'][:3])
    f = [e[1] for e in r.ev if e[0] == 'FRAME']
    q = [e[1] for e in topics('DOWN DOWN DOWN:1500 PAUSE=1500', pack([('Topic %d' % k, 'x') for k in range(8)])).ev if e[0] == 'FRAME']
    check('held: as many frames at the same moments as in a list of short names', f == q and len(f) > 6, (f[-4:], q[-4:]))

if want('title'):
    r = topics('DOWN OK PAUSE=9000')
    s = slides(r)
    check('title: slides once when the page opens', s and s[0][2] < 20 and [e[5] for e in s].count(-1) == 1 and s[-1][5] == -1 and max(e[5] for e in s) == s[0][6], (s[:1], s[-1:]))
    check('title: its strip', not strip(r), strip(r))
    check('title: a short one never', not slides(topics('OK PAUSE=5000')))
    r = topics('DOWN OK PAUSE=700 DOWN PAUSE=4000')
    check('title: not again after a key', slides(r)[-1][5] == -1 and len(slides(r)) < 30, slides(r)[-2:])
    r = topics('DOWN OK PAUSE=700 BACK OK PAUSE=700')
    check('title: again when the page is opened again', [e[5] for e in slides(r)].count(2) == 2, [e[5] for e in slides(r)])

if want('still'):
    r = topics('DOWN PAUSE=20000', anim=False)
    s = slides(r)
    e = [x[5] for x in s]
    check('still: animations off: in jumps, a second each', e[:3] == [min(s[0][3] - 40, s[0][6]), s[0][6], -1] or e[:2] == [s[0][6], -1], e)
    check('still: a second between them', all(b[7] - a[7] == 1000 for a, b in zip(s, s[1:])) , [x[7] for x in s])
    check('still: three times', e.count(-1) == 3 and e[-1] == -1, e)
    check('still: its strip', not strip(r), strip(r))
    check('still: the title too', [x[5] for x in slides(topics('DOWN OK PAUSE=9000', anim=False))].count(-1) == 1)

if want('vanilla'):
    # VARIABLE > Function with one too long for its row, Casio's own (the + off) and with the +
    st = tempfile.mkdtemp()
    run('XTT SQUARE ' + 'PLUS 1 ' * 40 + 'EXE HOME', app='gt', store=st, shots=False)
    K = '1 AC VARIABLE DOWN OK PAUSE=9000'
    a, b = run(K, app='calc', store=st, SIM_VANILLA='1'), run(K, app='calc', store=st)
    dots = lambda r: [t for t in r.text if '\\xe5\\x94' in t[2]]
    check('vanilla: the row is cut and nothing slides', dots(a) and not slides(a), (len(dots(a)), len(slides(a))))
    check('vanilla: with the + it does', dots(b) and slides(b) and max(e[5] for e in slides(b)) == slides(b)[0][6], slides(b)[:2])

if want('search'):
    r = run('SHIFT CATALOG ' + T('natural frequency') + ' DOWN PAUSE=40000', **N)
    ys = sorted({e[2] for e in slides(r)})
    check('search: the name and the line of text under it', len(ys) == 2 and [[e[5] for e in slides(r) if e[2] == y].count(-1) for y in ys] == [3, 1], ys)
    # one at a time (Sayer, 27 Dec): the name to its end and back, then the line, then the name again
    way, out = [], None
    for e in slides(r):
        if e[5] > 0 and out is None: out = e[2]; way.append(e[2])
        if e[2] != out: way.append('two')
        if e[5] <= 0: out = None
    check('search: one line on its way at a time, in turns', 'two' not in way and way == [ys[0], ys[-1]] * (len(way) // 2) + [ys[0]] * (len(way) % 2) and len(way) > 3, way)
    line = [e for e in slides(r) if ys and e[2] == ys[-1]]
    again = [b[5] for a, b in zip(line, line[1:]) if a[5] == a[6]]          # (0, 0, -1)
    check('search: the line goes on from the words found, the next time from its beginning', line and line[0][5] > 100 and again == [0, 0, -1], (line[:1], again))
    check('search: at the end the screen as it was', r.shots[-1] == [s for e, s in shots(r) if e[0] != 'SLIDE'][-1])
    wide = [e for e in slides(run('SHIFT CATALOG ' + T('forced vibrations') + ' PAUSE=600', **N)) if e[3] > 200][0][3]     # (no name of ours is a few pixels too long in the large panel: a topic of that width)
    r = run('SHIFT CATALOG ' + T('natural frequency') + ' DOWN PAUSE=2500', **dict(N, SIM_NOTES=pack([(exact(wide + 3), WORDS)])))
    check('search: a name three pixels too long', slides(r) and slides(r)[0][5:7] == (2, 3) and any(t[2][:2] == 'Mm' and t[2].endswith('t\\xe5\\x94') for t in r.text), ([t for t in r.text][-6:], slides(r)[:1]))
    check('search: ... its strip', not strip(r), strip(r))

if want('languages'):
    for lang in ('fr', 'es', 'pt', 'it', 'nl', 'de'):
        r = topics('DOWN PAUSE=6000', SIM_LANG=lang, SIM_LANGDIR=os.path.abspath('../sim/build'))
        check('languages: ' + lang, not strip(r), strip(r))

if want('themes'):
    def look(j):
        th, full = j
        return th, full, strip(topics('DOWN PAUSE=1300', theme=th, full=full)), strip(run('SHIFT CATALOG ' + T('natural frequency') + ' DOWN PAUSE=1000', theme=th, full=full, **N))
    for th, full, a, b in par(look, [(t, f) for t in THEMES for f in (True, False)]):
        check('themes: %s%s' % (th, ', Full Screen' if full else ''), not a and not b, (a, b))

if want('places'):
    # My files, a page of it, Memory's explorer, a file's own page there
    st = tempfile.mkdtemp()
    long = 'WWWWWW MMMMMM WWWWWW MMMMMM WWWWWW M'
    os.makedirs(st + '/My files')
    open(st + '/My files/%s.txt' % long, 'w').write('A line of words that is far too long for the list of files, about eigenvectors and what they are for in the end.\n' * 3)
    MY = 'SQRT DOWN DOWN OK '
    X = 'NEXTTAB '
    for name, app, keys in (('My files', 'os', MY + 'PAUSE=5000'), ('My files, a page', 'os', MY + 'OK PAUSE=6000'), ('My files, a line of it', 'os', MY + T('eigen') + ' OK PAUSE=9000'),
                            ("Memory's files", 'memory', X + 'OK PAUSE=4000')):
        r = run(keys, app=app, store=st)
        check('places: ' + name, not strip(r), (strip(r), [t[2] for t in r.text][-6:]))

if want('one'):
    # ONE function cuts: nobody else takes characters off until a text fits
    bad = []
    for f in sorted(os.listdir(SRC)):
        if not f.endswith('.c') or f in ('osfont.c', 'slide.c'): continue
        s = open(SRC + f, encoding='utf-8').read()
        if re.search(r'\bcut_to\(|\bfitted\(|\bput_cut\(', s): bad.append(f)
    check('one: the old cutting functions are gone', not bad, bad)

print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
