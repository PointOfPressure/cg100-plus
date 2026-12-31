#!/usr/bin/env python3
"""v200carettest: the smooth typing cursor (V200CARET, docs/reports/REPORT-v200caret.md) and Start-up's choices.

    tests/v200carettest.py [part ...]     lines looks keys jumps blink same pages file startup themes

Every line there is to type in is played twice: with Casio's cursor and a rest after each key (Fade's step where the cursor is gone:
the screen without a cursor), and with the smooth one. On each step the panel may differ from the first only in the cursor's box
at that step, and the last step is the frame Casio's cursor has."""
import os, re, struct, subprocess, sys, tempfile, shutil
import scratch
import numpy as np
from v200caretlib import run, carets, par, W, H
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SRC = '../src/'
THEMES = ['Light'] + [n for n in re.findall(r'^\s+PALX?\("([^"]+)"', open(SRC + 'theme.c').read(), re.M) if n != 'Light']
SHAPES, BLINKS = ['Casio', 'Thin', 'Block', 'Outline', 'Underline'], ['Casio', 'Fade', 'Pulse', 'Solid']
parts = sys.argv[1:]
passed = total = 0
def want(p): return not parts or p in parts
def check(name, ok, what=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok: print('FAIL %s: %s' % (name, str(what)[:600]))

def join(k): return k if isinstance(k, str) else ' '.join(k)
def geo(name):
    import json
    return join(json.load(open('v101geom_ref/keys.json'))[name]['sim'])

# name: (the way there, the keys looked at, app)
LINES = {
    'Calculate': ('OK', '1 2 PLUS 3 MUL 4 LEFT LEFT DEL 5 RIGHT 6'),
    'a fraction': ('OK', '1 PLUS FRAC 2 3 DOWN 4 RIGHT PLUS 5 LEFT LEFT LEFT UP LEFT'),
    'a power': ('OK', '2 POW 3 RIGHT PLUS XTT SQUARE LEFT LEFT DEL'),
    'a root': ('OK', 'SQRT 2 PLUS 3 RIGHT LEFT LEFT DEL'),
    'a fraction in a power': ('OK', '3 POW FRAC 1 DOWN 2 RIGHT RIGHT 4 LEFT LEFT LEFT'),
    'a bracket': ('OK', 'LPAR 1 PLUS 2 RPAR SQUARE LEFT LEFT LEFT LEFT'),
    'a table cell': ('4', '1 2 3 LEFT LEFT 5 RIGHT DEL'),
    'a form': ('2 DOWN OK OK', '1 2 LEFT 3 RIGHT DEL'),
    'search': ('CATALOG', '5 1 SQUARE MUL DIV DEL DEL'),
}
LINES['the Python editor'] = ('PY', 'XTT 1 2 LEFT LEFT 3 RIGHT DEL')
# (V200KIN173: the frames' ways there, by the toolbox: Casio's Draw > n is its number, Animate > n is the third page's 8)
def box(way): return way.replace('TOOLS 1 ', 'TOOLS ').replace('TOOLS 0 1', 'TOOLS NEXTTAB NEXTTAB 8 1', 1).replace('TOOLS 0 ', 'TOOLS 8 ')
LINES['Geometry, Edit Animations'] = (box(geo('anim_ed_t0typ')).rsplit(' ', 1)[0], '5 2 LEFT 3 RIGHT DEL')
LINES['Geometry, the measurement box'] = (box(geo('mb_type')).rsplit(' ', 1)[0], '5 2 LEFT 3 RIGHT DEL')
LINES['Financial, a row'] = ('EXP 2', '1 2 LEFT 3 RIGHT DEL')
LINES['Financial, a date'] = ('EXP 7 EXE', '1 2 DEL RIGHT 3')


def play(name, keys=None, rest=False, **kw):
    way, k = LINES[name]
    way, k = join(way), join(keys or k)
    st = None
    if way == 'PY':
        import pyreplay
        st = tempfile.mkdtemp()
        open(st + '/module.py', 'w').write('abc=1\n\n')
        way = ' '.join(pyreplay.simkeys([]))
    w = way.split()
    if rest: k = 'PAUSE=900 ' + ' '.join(x + ' PAUSE=900' for x in k.split())      # (the first: where it is before them)
    r = run(' '.join(w) + ' ' + k, store=st, **kw)
    r.way = len(w)
    if st: shutil.rmtree(st, True)
    return r


def im(b): return np.frombuffer(b, np.uint8).reshape(H, W, 3)
def bbox(d):
    ys, xs = np.nonzero(d)
    return (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(ys) else None
def out(d, *boxes):
    d = d.copy()
    for x, y, w, h in boxes: d[max(0, y):y + h, max(0, x):x + w] = False
    return d


def sweep(name, side=0, **kw):
    """(what is wrong, moves, steps, pixels sent)"""
    n = len(join(LINES[name][1]).split())
    ref = play(name, rest=True, **dict(kw, caret=0, blink=1))
    r = play(name, **dict(kw, caret=2, blink=0))
    if r.rc or ref.rc: return ['rc %s %s %s' % (r.rc, ref.rc, r.err[-200:])], 0, 0, 0
    if len(r.shots) != len(r.ev) or len(ref.shots) != len(ref.ev): return ['shots %d for %d' % (len(r.shots), len(r.ev))], 0, 0, 0
    clean, whole, box = {}, {}, {}
    for e, s in zip(ref.ev, ref.shots):
        j = (e[0] - ref.way + 1) // 2 - 1                 # (-1: before the first key)
        if e[0] < ref.way - 1: continue
        if e[1] == 'FRAME': whole[j] = im(s)
        if e[1] == 'CARET' and e[6] == 0: clean[j], box[j] = im(s), e[2:6]
    bad, moves, steps, sent, last = [], set(), 0, [], None
    prev = None
    for e, s in zip(r.ev, r.shots):
        j = e[0] - r.way
        if j < 0 or j >= n: continue
        if j not in clean: bad.append('key %d: no cursor there' % j); continue
        s = im(s)
        if e[1] == 'CARET':
            moves.add(j); steps += 1; sent.append(e[8])
            x, y, w, h = e[2:6]
            d = out((s != clean[j]).any(axis=2), (x - side, y - side, w + 2 * side, h + 2 * side))
            if d.any(): bad.append('key %d, step at %s: also %s' % (j, e[2:6], bbox(d)))
        elif e[1] == 'FRAME':
            b = [box[j]] + ([box[j - 1]] if j - 1 in box else [])
            d = out((s != clean[j]).any(axis=2), *[(x - side, y - side, w + 2 * side, h + 2 * side) for x, y, w, h in b])
            if d.any(): bad.append('key %d, its frame: also %s' % (j, bbox(d)))
        last = (j, s)
        end = [q for q in r.ev if q[0] == e[0]][-1]
        if end is e:
            d = (s != whole[j]).any(axis=2)
            if d.any(): bad.append('key %d: at rest it differs in %s' % (j, bbox(d)))
    return bad, len(moves), steps, sent


if want('lines'):
    J = list(LINES)
    for name, (bad, moves, steps, sent) in zip(J, par(sweep, J)):
        check('%s: no pixel left on any step, at rest the frame it is without' % name, not bad, bad[:3])
        check('%s: it glides (%d keys, %d steps, %.0f pixels each)' % (name, moves, steps, np.mean(sent) if sent else 0), moves >= 3 and max(sent or [9999]) < 2500, (moves, steps, sent[:20]))
        print('%-32s %2d keys glide, %3d steps, %4.0f pixels a step' % (name, moves, steps, np.mean(sent) if sent else 0))


if want('looks'):
    # every shape in every line; every theme with a line and a shape of its own; Full Screen off
    J = [(n, s, 'Light', True) for n in LINES for s in range(1, 5)]
    J += [(n, i % 5, th, True) for i, th in enumerate(THEMES) for n in ('a fraction', 'a table cell')]
    J += [('Calculate', 0, th, True) for th in THEMES if 'Femboy' in th] + [(n, s, 'Amber', False) for n in ('a fraction', 'a form', 'search', 'the Python editor') for s in (0, 2)]
    res = par(lambda j: sweep(j[0], side=3 if 'Femboy' in j[2] or j[2] not in ('Light', 'Amber') else 0, shape=j[1], theme=j[2], full=j[3]), J)
    for (n, s, th, full), (bad, moves, steps, sent) in zip(J, res):
        check('%s, %s, %s%s: every step clean' % (n, SHAPES[s], th, '' if full else ', Full Screen off'), not bad and moves >= 3, (moves, bad[:3]))

frames = lambda r: [int(x) for x in re.findall(r'^FRAME (\d+)', r.err, re.M)]
if want('keys'):
    # each key down before the wait for it begins: the same frames at the same times, the same line; no step is drawn
    for n in ('Calculate', 'a fraction', 'a power', 'a table cell', 'a form', 'search', 'the Python editor'):
        ks = ' '.join('!' + k for k in LINES[n][1].split())
        a, b = play(n, ks, caret=0), play(n, ks, caret=2, blink=1)
        check('%s, keys as fast as they come: the same frames and times' % n, a.rc == b.rc == 0 and a.raw == b.raw and frames(a) == frames(b) and a.shots[-1] == b.shots[-1],
              (a.rc, b.rc, frames(a)[-4:], frames(b)[-4:]))
        check('%s: no step while a key waits' % n, len([e for e in carets(b) if e[0] >= b.way and e[0] < b.way + len(ks.split()) - 1]) == 0, carets(b))
    # a key in the middle of a glide, after its first, second and third step
    for n in ('Calculate', 'a fraction', 'a form', 'search'):
        a = play(n, caret=0)
        for k in (1, 2, 3):
            b = play(n, caret=2, SIM_ANIMKEY=k)
            check('%s, a key after step %d: the same line' % (n, k), b.rc == 0 and a.raw == b.raw, b.rc)
    # held keys: repeats never later than without
    def held(r, i):
        """the held keys' frames, ms after the first of each"""
        o = []
        for s in r.err.split('\nKEY ')[i:]:
            t = [int(x) for x in re.findall(r'^FRAME (\d+)', s, re.M)]
            o.append([x - t[0] for x in t])
        return o
    long = ' '.join('1 2 3 4 5 6 7 8 9'.split() * 3)
    for keys in ('DEL:2000', 'LEFT:1500', 'LEFT:900 RIGHT:900'):
        for n in ('Calculate', 'a form'):
            for draw in ('0', '12', '45'):
                a = play(n, long + ' ' + keys, caret=0, SIM_DRAWMS=draw)
                b = play(n, long + ' ' + keys, caret=2, blink=1, SIM_DRAWMS=draw)
                check('%s, %s held, %s ms a frame: the same line, frames and times' % (n, keys, draw), a.rc == b.rc == 0 and a.raw == b.raw and held(a, a.way + 28) == held(b, b.way + 28)
                      and sum(map(len, held(a, a.way + 28))) > 12 and a.err.count('LATE') == b.err.count('LATE') and a.shots[-1] == b.shots[-1], (a.rc, b.rc, a.err.count('LATE'), b.err.count('LATE'), held(a, a.way + 28), held(b, b.way + 28)))
    # V201HOLD: between a held key's repeats it goes at one speed (18 px in 50 ms), and never falls behind; the first two are the press
    for keys, draw in (('9:1200', '12'), ('9:1200', '25'), ('9 ' * 16 + 'DEL:1100', '25'), ('9 ' * 20 + 'LEFT:1100', '12')):
        c = [(e[7], e[2]) for e in carets(play('Calculate', keys, caret=2, SIM_DRAWMS=draw)) if e[7]]
        c = [x for x in c if x[0] >= c[-1][0] - 550][:-2]
        off = [round(abs(x - a) - 18 * (t - s) / 50, 1) for (s, a), (t, x) in zip(c, c[1:])]
        check('%s, %s ms a frame: an even speed' % (keys[-8:], draw), len(off) >= 8 and max(map(abs, off)) <= 2.5, off)
    r = play('Calculate', '1 2 PLUS 3 EXE', caret=2)
    c = [e for e in carets(r) if e[0] == r.way + 4]
    check('EXE: it glides to the new line', len(c) >= 3 and all(a[2] > b[2] and a[3] < b[3] for a, b in zip(c, c[1:])) and c[-1][2] == 0, c)
    b = play('Calculate', long + ' LEFT:1500', caret=2)
    check('held LEFT: it glides between the repeats', len(carets(b)) > 20, len(carets(b)))

if want('jumps'):
    for what, n, keys in (('LEFT at the start: to the end', 'Calculate', '1 2 LEFT LEFT LEFT'), ('RIGHT at the end: to the start', 'Calculate', '1 2 3 RIGHT'),
                          ('AC', 'Calculate', '1 2 3 4 AC'), ('a table\'s next cell', 'a table cell', '1 2 EXE'),
                          ('a form\'s next field', 'a form', '1 2 EXE'), ('TOOLS, a popup over it', 'Calculate', '1 2 TOOLS'), ('HOME', 'Calculate', '1 2 HOME')):
        r = play(n, keys, caret=2)
        last = r.way + len(keys.split()) - 1
        check('%s: no glide' % what, r.rc == 0 and not [e for e in carets(r) if e[0] == last] and [e for e in carets(r) if e[0] == last - 1 or e[0] == last - 2], r.ev[-6:])
    r = run('OK', caret=2)
    check('a screen\'s first frame: no glide', r.rc == 0 and not carets(r), r.ev)
    # a line wider than the screen scrolls
    r, o = [play('Calculate', ' '.join('1 2 3 4 5 6 7 8 9 0'.split() * 4) + ' LEFT' * 34, caret=c) for c in (2, 0)]
    check('a line that scrolls: the same frame, no crash', r.rc == 0 and r.raw == o.raw and r.shots[-1] == o.shots[-1], r.rc)
    # CLIP (a selection), INS and a bracket's partner: at rest the frame Casio's cursor has, and no pixel left
    for what, keys in (('CLIP', '1 2 3 4 SHIFT 8 LEFT LEFT RIGHT'), ('INS', '1 2 3 LEFT LEFT SHIFT DEL FRAC 4'), ('brackets', 'LPAR LPAR 1 RPAR RPAR LEFT LEFT LEFT RIGHT')):
        for s in range(5):
            r, o = [play('Calculate', keys, caret=c, shape=s, theme=th) for c, th in ((2, 'OLED'), (0, 'OLED'))]
            check('%s, %s: at rest as without' % (what, SHAPES[s]), r.rc == 0 and r.raw == o.raw and r.shots[-1] == o.shots[-1])

if want('blink'):
    for th in ('Light', 'Amber', 'Femboy Dark'):
        for bl in (1, 2):
            r = play('Calculate', '1 2 PAUSE=2100', caret=0, blink=bl, theme=th)
            c = [(e[7], e[6]) for e in carets(r)]
            at, lv = [a - c[0][0] for a, _ in c], [b for _, b in c]
            low = [6, 4, 2, 0] if bl == 1 else [7, 6, 5, 4, 3, 2]
            up = [2, 4, 6, 8] if bl == 1 else [3, 4, 5, 6, 7, 8]
            n = len(low)
            check('%s, %s: out and in again' % (BLINKS[bl], th), lv[:2 * n] == low + up, lv)
            check('%s, %s: half a second each (%s)' % (BLINKS[bl], th, at[:2 * n + 1]), len(at) > 2 * n and at[n] == 500 and at[2 * n] == 1000, at)
            f = play('Calculate', '1 2 PAUSE=300', caret=0, blink=0, theme=th)
            whole = [s for e, s in zip(r.ev, r.shots) if e[1] == 'CARET' and e[6] == 8]
            check('%s, %s: back it is the cursor it was' % (BLINKS[bl], th), whole and all(s == f.shots[-1] for s in whole))
    r = play('Calculate', '1 2 PAUSE=5000', caret=2, blink=3)
    check('Solid: nothing is sent once it is there', r.rc == 0 and carets(r) and carets(r)[-1][0] < r.way + 2, r.ev[-3:])
    a, b = [play('Calculate', '1 2 PAUSE=%d 3' % ms, caret=0, blink=1) for ms in (620, 40)]
    check('a key while it is half gone: the same line', a.rc == 0 and a.raw == b.raw and a.shots[-1] == b.shots[-1])

if want('same'):
    # Off and Casio's looks; the + off; the real OS's screens: what they were
    for n in LINES:
        v = play(n, SIM_CARET=None, SIM_BLINK=None, SIM_SHAPE=None)
        o = play(n, caret=0, blink=0, shape=0)
        check('%s: Off is the cursor there was' % n, v.rc == o.rc == 0 and v.shots == o.shots and v.ev == o.ev and not carets(o))
    for n in ('Calculate', 'a fraction', 'a table cell'):
        v = play(n, caret=0, SIM_VANILLA=1)
        o = play(n, rest=True, caret=3, blink=1, shape=2, SIM_VANILLA=1)
        check('%s: with SIM_VANILLA the settings change nothing' % n, v.rc == o.rc == 0 and not carets(o) and v.raw == play(n, caret=3, blink=1, shape=2, SIM_VANILLA=1).raw)
    r = run('OK 1 PLUS FRAC 2 DOWN 3 RIGHT 4', caret=2, blink=0, SIM_MENUANIM=1)
    typed = [e for e in r.ev if e[1] == 'ANIM' and e[0] > 0]
    check('typing: the cursor\'s steps, none of the text\'s', not typed and len(carets(r)) > 10, typed)

# --- the settings -----------------------------------------------------------------------------------------------
enum = re.sub(r'/\*.*?\*/', '', open(SRC + 'settings.h').read(), flags=re.S)
SI = re.findall(r'\bSI_\w+', enum[enum.index('SI_ANGLE'):enum.index('SI_COUNT')])
SV = dict(SIM_CARET=None, SIM_BLINK=None, SIM_SHAPE=None, SIM_ANIMDEF=1)      # (as saved, or a new CG100+'s)
DISP = 'TAN DOWN DOWN DOWN DOWN OK '
CURSOR = DISP + 'UP OK '
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
def rows(r): return [l.split(' ', 3)[3] for l in r.err.split('KEY ')[-1].split('\n') if l.startswith('TEXT ')]
def csum(b):
    s = 0x5a
    for x in b: s = (s * 31 + x) & 0xffffffff
    return struct.pack('<I', s)
def cfg(st):
    """the saved settings by name, the file"""
    d = open(st + '/CG100P.CFG', 'rb').read()
    v = d[12:12 + d[5]] + (d[96:96 + d[123]] if len(d) == 128 else b'')
    return dict(zip(SI, v)), d
def put(st, d): open(st + '/CG100P.CFG', 'wb').write(d)
def new():
    """a folder with a new CG100+'s settings saved"""
    st = tempfile.mkdtemp()
    run('OK SETTINGS UP UP UP UP OK HOME IDLE', store=st, **SV)
    if not os.path.exists(st + '/CG100P.CFG'): run(CURSOR + 'OK DOWN OK HOME ' + CURSOR + 'OK UP OK HOME IDLE', store=st, **SV)
    return st

if want('pages'):
    r = run(CURSOR, **SV)
    t = rows(r)
    check('Display Settings > Cursor: its three rows, a new CG100+\'s values', all(x in t for x in ('Cursor', 'Smooth Cursor', 'Medium', 'Blink', 'Fade', 'Shape', 'Casio')), t)
    check('... Smooth Cursor\'s list', [x for x in rows(run(CURSOR + 'OK', **SV)) if x in ('Off', 'Slow', 'Medium', 'Fast')][-4:] == ['Off', 'Slow', 'Medium', 'Fast'])
    t = rows(run(CURSOR + 'DOWN OK', **SV))
    check('... Blink\'s, which one costs least', [x for x in t if x in ('Casio', 'Fade', 'Pulse', 'Solid (least power)')][-4:] == ['Casio', 'Fade', 'Pulse', 'Solid (least power)'], t)
    t = rows(run(CURSOR + 'DOWN DOWN OK', **SV))
    check('... Shape\'s', [x for x in t if x in SHAPES][-5:] == SHAPES, t)
    st = new()
    v0, d0 = cfg(st)
    check('the file: 80 values where they were, the rest after them (12 are kept for My Subjects, then Key Repeat, Selector Animation, whether they were asked for, Menu Numbers, Smooth Text, Text Size, CG100+ Help, CAS, Notes on HOME)', len(d0) == 128 and d0[5] == 80 and d0[123] == SI.index('SI_SUBJ') + 21 - 80 and csum(d0[:92]) == d0[92:96], (len(d0), d0[5], d0[123:124]))
    for what, keys, si, val in (('Smooth Cursor: Fast', 'OK DOWN OK', 'SI_CARET', 3), ('Smooth Cursor: Off', 'OK UP UP OK', 'SI_CARET', 0), ('Blink: Solid', 'DOWN OK DOWN DOWN OK', 'SI_CARETBLINK', 3),
                                ('Shape: Underline', 'DOWN DOWN OK UP OK', 'SI_CARETSHAPE', 4)):
        s2 = tempfile.mkdtemp()
        put(s2, d0)
        run(CURSOR + keys + ' BACK IDLE', store=s2, **SV)
        v, _ = cfg(s2)
        ch = {k: x for k, x in v.items() if x != v0[k] and k != 'SI_WELCOME'}
        check('%s is saved, and nothing else changes' % what, ch == {si: val}, ch)
    # the live line: it types, glides and blinks by itself, then only blinks; a key is taken at once
    r = run(CURSOR + 'PAUSE=9000', **SV)
    c = [e for e in carets(r) if e[0] == len(CURSOR.split())]
    check('the live line glides and fades', len([e for e in c if e[6] == 8]) > 15 and [e for e in c if e[6] == 0], len(c))
    r = run(CURSOR + 'PAUSE=90000', shots=False, **SV)
    n = r.err.split('KEY PAUSE')[-1].count('\nFRAME ')
    check('... after four rounds it only blinks (%d frames in 90 s)' % n, 40 < n < 90, n)
    r = run(CURSOR + 'PAUSE=5000 DOWN OK', **SV)
    check('... a key on the way: the page goes on', 'Solid (least power)' in rows(r), rows(r))
    t = rows(run(DISP, SIM_VANILLA=1))
    check('with SIM_VANILLA: no Cursor', 'Cursor' not in t, t)
    for q in ('CURSOR', 'CARET', 'SMOOTH', 'TYPING'):
        t = rows(run('CATALOG ' + ' '.join(LET[c] for c in q) + (' DOWN' * 5 if q == 'TYPING' else ''), **SV))      # (V210TEXIN: TeX Typing has the word in its name: one row further down)
        check('search "%s"' % q.lower(), any('Smooth Cursor' in x for x in t), t)
    r = run('CATALOG ' + ' '.join(LET[c] for c in 'SMOOTH') + ' DOWN DOWN OK', **SV)       # (V210FORMLOOK: Smooth Text and Smooth Notes are first)
    check('... OK opens it', 'Smooth Cursor' in rows(r) or 'Medium' in rows(r), rows(r))
    # Battery Saver: no glide, Casio's blink, but Solid stays
    s2 = tempfile.mkdtemp()
    d = bytearray(d0[:92]); d[12 + SI.index('SI_POWERMODE')] = 0
    for bl, want_steps in ((1, 0), (3, 0)):
        more = bytearray(d0[96:124]); more[SI.index('SI_CARETBLINK') - 80] = bl
        put(s2, bytes(d) + csum(d) + bytes(more) + csum(more))
        r = run('OK 1 2 3 LEFT PAUSE=1200', store=s2, **SV)
        check('Battery Saver, %s: no step of ours' % BLINKS[bl], r.rc == 0 and len(carets(r)) == want_steps, r.ev[-5:])

if want('file'):
    st = new()
    v0, d0 = cfg(st)
    GLIDE = 'OK 1 2 3 LEFT IDLE'
    def start(d, keys=GLIDE):
        s2 = tempfile.mkdtemp()
        put(s2, d)
        env = dict(SV, SIM_THEME=None)          # (the file's own theme)
        r = run(keys, store=s2, **env)
        # a change, so that all of it is written again: what is there then is what was read
        run(CURSOR + 'DOWN DOWN OK DOWN OK HOME IDLE', store=s2, **env)
        v, d = cfg(s2)
        return r, (v, d) if v['SI_CARETSHAPE'] == 1 and len(d) == 128 else ({k: None for k in SI}, d)
    first = bytearray(d0[:92]); first[12 + SI.index('SI_THEME')] = 19
    first = bytes(first) + csum(first)
    r, (v, d) = start(first)
    check('a file of 80 values, from before this: they stay, the cursor is a new one\'s', r.rc == 0 and v['SI_THEME'] == 19 and len(carets(r)) > 2 and
          all(v[k] == x for k, x in v0.items() if SI.index(k) < 80 and k not in ('SI_THEME', 'SI_WELCOME')), v)
    more = bytearray(d0[96:124]); more[SI.index('SI_CARET') - 80] = 0
    r, (v, d) = start(first + bytes(more) + csum(more))
    check('Off, saved: Off', r.rc == 0 and not carets(r) and v['SI_CARET'] == 0 and v['SI_THEME'] == 19, v)
    for what, tail in (('cut short', (bytes(more) + csum(more))[:20]), ('damaged', bytes(more[:5]) + b'\x77' + bytes(more[6:]) + csum(more)), ('with a count too big', bytes(more[:27]) + b'\xff' + csum(more[:27] + b'\xff'))):
        r, (v, d) = start(first + tail)
        check('the second part %s: the first 80 stay' % what, r.rc == 0 and v['SI_THEME'] == 19, v)
    # V200STOP's files, before this: one count for both parts, the second one's last byte 0
    d = bytearray(first); d[5] = 81; more = bytearray(28); more[0] = 1
    r, (v, d) = start(bytes(d[:92]) + csum(d[:92]) + bytes(more) + csum(more))
    check('a file with 81 in its count: all 81 are read, the cursor is a new one\'s', r.rc == 0 and v['SI_THEME'] == 19 and v['SI_OLDEXE'] == 1 and v['SI_CARET'] == 2 and d[5] == 80, (v, d[5]))
    # an older build: it reads 96 bytes, wants its own checksum and at most 80 values
    check('an older build can read the file: the first 96 bytes are its own', d0[5] <= 80 and csum(d0[:92]) == d0[92:96])

# --- Start-up and Power-off -------------------------------------------------------------------------------------
if want('startup'):
    import v200animlib as A
    START, OFF = DISP + 'DOWN DOWN DOWN DOWN ', DISP + 'DOWN DOWN DOWN OK '
    t = rows(run(START + 'OK', SIM_STARTANIM=0))
    own = [x for x in t if x in ('Your Screen (no animation)', 'CG100+', 'Fade', 'CRT', 'Your Own File')]
    check('Start-up Animation: Your Screen first, no "None"', own[-5:] == ['Your Screen (no animation)', 'CG100+', 'Fade', 'CRT', 'Your Own File'] and 'None' not in t and 'Your Own' not in t, t)
    t = rows(run(OFF + 'OK'))
    check('Power-off Style: Your Own File', 'Your Own File' in t and 'Your Own' not in t, t)
    check('a new CG100+: Your Screen', 'Your Screen' in rows(run(START, **SV)), rows(run(START, **SV)))
    for name, base, f, si in (('Start-up', START + 'OK UP', 'STARTUP.CGA', 'SI_STARTANIM'), ('Power-off', OFF + 'OK UP UP UP', 'POWEROFF.CGA', 'SI_OFFANIM')):
        st = new()
        v0, _ = cfg(st)
        r = run(base + ' OK', store=st, **SV)
        t = ' '.join(rows(r))
        check('%s, Your Own File without one: what it needs, where it goes' % name, r.rc == 0 and f in t and 'My files' in t, t)
        run(base + ' OK BACK HOME IDLE', store=st, **SV)
        v, _ = cfg(st)
        check('... nothing has changed', v[si] == v0[si], (v[si], v0[si]))
        pic = tempfile.mkdtemp()
        from PIL import Image
        Image.new('RGB', (60, 40), (200, 40, 40)).save(pic + '/a.png')
        q = subprocess.run([sys.executable, '../tools/mkanim.py', pic + '/a.png', pic + '/' + f], capture_output=True, text=True)
        os.makedirs(st + '/My files', exist_ok=True)
        if q.returncode == 0: shutil.copy(pic + '/' + f, st + '/My files/' + f)
        r = run(base + ' OK BACK HOME IDLE', store=st, **SV)
        v, _ = cfg(st)
        check('... with the file: chosen, under its number', q.returncode == 0 and r.rc == 0 and v[si] == {'Start-up': 4, 'Power-off': 7}[name], (v[si], q.stderr[-200:]))
    t = ' '.join(rows(run(START + 'OK UP OK', **SV)))
    check('... Your Screen needs none', 'Your Screen' in t, t)
    for q in ('LAST SCREEN', 'NONE', 'OFF', 'RESUME'):
        r = run('CATALOG ' + ' '.join(LET[c] for c in q), SIM_SEARCHLOG=1, **SV)
        t = rows(r)
        check('search "%s": Start-up' % q.lower(), any('Start-up' in x for x in t), t)
print('passed %d of %d' % (passed, total))
