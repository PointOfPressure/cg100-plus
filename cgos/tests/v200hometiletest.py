#!/usr/bin/env python3
"""V200HOMETILE: every step of the lit tile's and the lit row's way, pixel by pixel (REPORT-v200hometile.md).

The pictures are the panel's, put together by the calculator's own code (src/animstep.c). In each one a pixel outside the selector is the
page's, and one inside it is the selector's colour or the lit picture of the tile or row that is there. Anything else is a fault: a line left
beside the tile, a piece of another one, a mix of two icons.

 home    every arrow from every tile, at every ms; two shapes of the screen, three speeds, every theme; a key pressed in the middle of
         a glide; a held arrow; no memory for a step's picture; HOME scrolling; no bounce: the tile never passes where it goes
 lists   the same in lists, popups, settings, cards
 ends    from the last row to the first and back, the next screenful: the new page is there at once, whole; tapped, cut short, held
 set     Opening Animations and Selector Animation, all four ways; the settings files of before; Battery Saver; HOME's search
    tests/v200hometiletest.py [-v] [part ...]        THEME_SIM: another simulator
Prints 'passed N of M'."""
import os, pickle, re, struct, sys, tempfile, traceback
os.environ['OPENBLAS_NUM_THREADS'] = '1'      # (no threads here: par() forks)
import numpy as np
import scratch
import v200animlib as L
from onbcfg import settings
from v200animlib import HERE
os.chdir(HERE)
VERB = '-v' in sys.argv
ONLY = [a for a in sys.argv[1:] if a[0] != '-']
passed = total = 0
ROUND = 13                      # menuanim.c's: the selector's corners change shape in these rows and columns
SRC = HERE + '/../src/'
THEMES = ['Light'] + [n for n in re.findall(r'^\s+PALX?\("([^"]+)"', open(SRC + 'theme.c').read(), re.M) if n != 'Light']
def run(keys, style=1, theme='Light', *a, L_run=L.run, **k):
    """(GREATSAGE: without the picture behind HOME: his eyes follow the tile. With it: greatsagetest.py)"""
    return L_run(keys, style, theme, *a, **dict({'SIM_FBPLAIN': '1'} if str(theme).startswith('Great Sage') else {}, **k))
L.run = run


def par(f, jobs):
    """in processes of their own: the pictures are looked at in Python. By hand: multiprocessing's pool has threads, and a fork beside the
    threads of the last pool now and then left one waiting for ever"""
    r, w = os.pipe()                        # (which job is next: whoever is free takes it)
    os.write(w, b''.join(struct.pack('<H', i) for i in range(len(jobs))))
    os.close(w)
    sys.stdout.flush()
    kids, out = [], {}
    with tempfile.TemporaryDirectory() as d:
        for n in range(min(len(jobs), 16, os.cpu_count() or 4)):
            pid = os.fork()
            if not pid:
                ok = 1
                try:
                    mine = {}
                    while i := os.read(r, 2):
                        i, = struct.unpack('<H', i)
                        mine[i] = f(jobs[i])
                    with open('%s/%d' % (d, n), 'wb') as o: pickle.dump(mine, o)
                    ok = 0
                except BaseException: traceback.print_exc()
                finally: os._exit(ok)
            kids.append(pid)
        os.close(r)
        bad = [k for k in [os.waitpid(k, 0) for k in kids] if k[1]]
        if bad: raise SystemExit('a process of the check ended with an error')
        for n in range(len(kids)): out.update(pickle.load(open('%s/%d' % (d, n), 'rb')))
    return [out[i] for i in range(len(jobs))]


def want(p): return not ONLY or p in ONLY


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:600]))


def im(b):
    a = np.frombuffer(b[b.index(b'255\n') + 4:], np.uint8).reshape(224, 396, 3).astype(np.uint32)
    return a[..., 0] << 16 | a[..., 1] << 8 | a[..., 2]


def groups(r):
    """what the panel showed: [(key, [(what, dx, dy, picture)], how it ended: '', 'cut', 'done', its last picture)]"""
    out, key, st, n = [], '', [], 0
    for l in r.err.split('\n'):
        if l.startswith('KEY ') and '|' not in l: key = l[4:]
        m = re.match(r'ANIM (\S+) (-?\d+) (-?\d+)', l)
        if m:
            st.append((m[1], int(m[2]), int(m[3]), n)); n += 1
        m = re.match(r'FRAME \d+( cut| done)?$', l)
        if m:
            how = (m[1] or '').strip()
            last = st[-1][3] if how == 'cut' else n
            if how != 'cut': n += 1
            out.append((key, st, how, last)); st = []
    return out


class Page:
    """a screen whose selector goes from place to place: walk, the keys that light each of them in turn"""
    def __init__(s, pre, walk, theme='Light', full=True, tile=False, end=224, edge=False, **env):
        """end: only the rows above it (a tab bar, a line of text under the cards); edge: the lit one has a frame in other colours"""
        end = min(end + (0 if full else 4), 224)
        s.pre, s.theme, s.full, s.tile, s.end, s.edge, s.env = pre, theme, full, tile, end, edge, dict(env)
        at_once = dict(env, SIM_ANIMKEY='0')     # (Display Settings has a row more while they are on)
        r = L.run(pre + ' ' + ' '.join(walk), 1, theme, full, shots=True, **at_once)
        g = groups(r)
        T = [im(r.shots[g[-len(walk) - 1][3]])] + [im(r.shots[x[3]]) for x in g[-len(walk):]]
        s.lit = [t for i, t in enumerate(T) if not any((t == q).all() for q in T[:i])]
        n = len(s.lit)
        S = np.stack(s.lit)
        ys = np.where((S != S[0]).any((0, 2)))[0]
        s.page = np.where(np.arange(224)[:, None] < ys.mean(), S[-1], S[0])     # (as many have it as not, the line between two of four rows: the far one's)
        for t in S:                             # what most of them have
            s.page = np.where((S == t).sum(0) * 2 > n, t, s.page)
        s.box = []
        s.bar = 24 if full else 28              # (the status bar's stars, the battery)
        for t in s.lit:
            d = t != s.page
            d[:s.bar] = False; d[end:] = False; d[:, 386:] = False
            ys, xs = np.where(d)
            s.box.append((xs.min(), ys.min(), xs.max(), ys.max()))
        s.share = n > 1 and s.box[0][3] == s.box[1][1]      # (a popup's rows: the line between two is in both)
        x0, y0, x1, y1 = s.box[0]
        v, c = np.unique(s.lit[0][y0:y1 + 1, x0:x1 + 1][s.lit[0][y0:y1 + 1, x0:x1 + 1] != s.page[y0:y1 + 1, x0:x1 + 1]], return_counts=True)
        s.fill = v[c.argmax()]
        # every place as it looks lit, in one picture
        s.shape, s.all = None, np.full((224, 396), 1 << 30, np.uint32)
        for t, (a, b, c, d) in zip(s.lit, s.box): s.all[b:d + 1, a:c + 1] = t[b:d + 1, a:c + 1]
        if tile:                                # its corner, exactly
            h = y1 - y0
            s.shape = [next(k for k in range(20) if s.lit[0][y0 + min(e, h - e), x0 + k] == s.fill) if min(e, h - e) < 4 else 0 for e in range(h + 1)]

    def which(s, pic):
        return next((i for i, t in enumerate(s.lit) if (t[s.bar:s.end, :386] == pic[s.bar:s.end, :386]).all()), None)

    def ins(s, w, h):
        """the selector's own pixels: 1 surely, 2 maybe (its corners, where their shape isn't known)"""
        m = np.ones((h, w), np.uint8)
        if s.shape:
            for e, k in enumerate(s.shape[:h]): m[e, :k] = 0; m[e, w - k:] = 0
        else:
            r = min(ROUND, h // 2)
            for a in (slice(0, r), slice(h - r, h)): m[a, :ROUND] = 2; m[a, w - ROUND:] = 2
            if s.share: m[0] = m[-1] = 2
            if s.edge: m[:2] = m[-2:] = 2; m[:, :2] = m[:, -2:] = 2
        return m

    def wrong(s, pic, to, dx, dy):
        """pixels that belong to nothing, the selector dx, dy from the place to"""
        X0, Y0, X1, Y1 = s.box[to]
        sel = np.zeros((224, 396), np.uint8)
        sel[Y0 + dy:Y1 + dy + 1, X0 + dx:X1 + dx + 1] = s.ins(X1 - X0 + 1, Y1 - Y0 + 1)
        if not dx and not dy: return (pic != s.lit[to]) & (np.arange(224)[:, None] >= s.bar) & (np.arange(224)[:, None] < s.end) & (np.arange(396) < 386)
        inside = (pic == s.fill) | (pic == s.all)
        out = pic == s.page
        some = inside | out
        if s.edge: some |= np.isin(pic, s.lit[to][Y0:Y1 + 1, [X0, X0 + 1]]) | np.isin(pic, s.page[Y0:Y1 + 1, [X0, X0 + 1]])
        ok = np.where(sel == 1, inside, np.where(sel == 2, some, out))
        ok[:s.bar] = True; ok[s.end:] = True
        ok[:, 386:] = True                      # (the scroll bar)
        return ~ok

    def go(s, keys, names=('sel', 'hold'), **env):
        """the keys with animations: (steps looked at, faults, pictures at the end of a key that are none of the page's, how far past its place)"""
        e = dict(s.env, **env)
        r = L.run(s.pre + ' ' + keys, 1, s.theme, s.full, shots=True, **e)
        q = L.run(s.pre + ' ' + keys, 1, s.theme, s.full, shots=True, **dict(e, SIM_ANIMKEY='0'))
        n0 = len(s.pre.split())
        # (each frame's target: the same frame without animations)
        A, B = [x for x in groups(r) if x], groups(q)
        A, B = A[-(len(B) - n0 - 1):] if n0 or len(A) == len(B) else A[1:], B[n0 + 1:]
        while n0 and B and B[0][0] != keys.split()[0]: A, B = A[1:], B[1:]       # (what opened it can take more than one)
        n, bad, far = 0, [], 0
        if r.rc or q.rc or len(A) != len(B): return 0, ['%d frames, %d without' % (len(A), len(B))], 0
        for (key, st, how, last), (_, _, _, end) in zip(A, B):
            t = im(q.shots[end])
            to = s.which(t)
            if how != 'cut' and (im(r.shots[last]) != t)[s.bar:].any(): bad.append((key, 'its last picture'))
            if to is None:
                if st: bad.append((key, 'a page not known', st[0][:3]))
                continue
            ways = [(x[1], x[2]) for x in st]
            for a, b in zip(ways, ways[1:]):
                for u, v in zip(a, b): far = max(far, abs(v) - abs(u), -u * v)       # (never away from its place, never past it)
            for what, dx, dy, p in st:
                n += 1
                if what not in names: bad.append((key, what)); continue
                w = s.wrong(im(r.shots[p]), to, dx, dy)
                if w.any():
                    y, x = np.where(w)
                    bad.append((key, what, dx, dy, 'x %d-%d y %d-%d' % (x.min(), x.max(), y.min(), y.max()), int(w.sum())))
        return n, bad, far


WALK = ('RIGHT ' * 11).split()
# every arrow between two of the twelve tiles, both ways
SNAKE = 'RIGHT RIGHT RIGHT DOWN LEFT LEFT LEFT DOWN RIGHT RIGHT RIGHT UP LEFT DOWN LEFT UP LEFT UP RIGHT DOWN DOWN LEFT UP UP RIGHT RIGHT DOWN DOWN RIGHT UP UP LEFT LEFT LEFT'
MIX = 'RIGHT DOWN LEFT UP RIGHT RIGHT DOWN DOWN LEFT UP UP LEFT DOWN RIGHT DOWN LEFT UP RIGHT UP DOWN'


def report(what, rs, least, info):
    """rs: (steps, faults, past) of each run"""
    n = sum(r[0] for r in rs)
    check('%s: %d steps, every pixel in its place' % (what, n), n >= least and not any(r[1] for r in rs), [(i, r[1][:2]) for i, r in zip(info, rs) if r[1]][:4] or n)
    check('... and never past where it goes, never back', all(r[2] <= 0 for r in rs), [(i, r[2]) for i, r in zip(info, rs) if r[2] > 0][:4])


if want('home'):
    P = dict(par(lambda j: (j, Page('', WALK, j[0], j[1], tile=True)), [(t, f) for t in THEMES for f in (True, False)]))
    check('HOME: twelve tiles, one size, in %d themes' % len(THEMES), all(len(p.lit) == 12 and len({(b[2] - b[0], b[3] - b[1]) for b in p.box}) == 1 for p in P.values()))
    two = ('Light', 'Femboy Dark')
    half = SNAKE.split()
    J = [(t, f, k, dict(SIM_ANIMMS='1')) for t, f in (('Light', True), ('Femboy Dark', False)) for k in (' '.join(half[:17]), ' '.join(half[:17]) + ' ' + ' '.join(half[17:]))[1:]]
    report('HOME, all arrows at every ms', par(lambda j: P[j[0], j[1]].go(j[2], **j[3]), J), 2500, [j[:2] for j in J])
    J = [(t, f, SNAKE, dict(SIM_ANIMSPEED=s, SIM_ANIMMS=m)) for t in two for f in (True, False) for s in '012' for m in ('7', '16')]
    report('HOME, Fast, Normal and Relaxed', par(lambda j: P[j[0], j[1]].go(j[2], **j[3]), J), 2500, J)
    J = [(t, i % 2 == 0, MIX, dict(SIM_ANIMMS='16')) for i, t in enumerate(THEMES)]
    report('HOME, %d themes' % len(THEMES), par(lambda j: P[j[0], j[1]].go(j[2], **j[3]), J), 1500, J)
    # a key in the middle of each glide: after it the next one starts where the panel has the tile
    J = [(t, f, MIX, dict(SIM_ANIMMS=str(m), SIM_ANIMKEY=str(c))) for t in two for f in (True, False) for m, c in ((16, 1), (16, 2), (16, 3), (5, 1), (3, 9), (11, 4))]
    J += [(t, i % 2 == 1, MIX, dict(SIM_ANIMMS='16', SIM_ANIMKEY=str(1 + i % 3))) for i, t in enumerate(THEMES)]
    report('HOME, a key in the middle of each glide', par(lambda j: P[j[0], j[1]].go(j[2], **j[3]), J), 2000, J)
    J = [(t, f, MIX, dict(SIM_ANIMMS='16', SIM_NOSTEP='1', SIM_ANIMKEY=c)) for t in two for f in (True, False) for c in (None, '2')]
    report('HOME, no memory for a step\'s picture', par(lambda j: P[j[0], j[1]].go(j[2], **j[3]), J), 300, J)
    J = [(t, f, k, dict(SIM_DRAWMS=d, SIM_PUTPX='9000')) for t in two for f in (True, False) for k in ('RIGHT:640', 'RIGHT:560 LEFT:600', 'DOWN:500 UP:520', 'RIGHT:560 DOWN:300') for d in ('2', '12')]
    report('HOME, a held arrow', par(lambda j: P[j[0], j[1]].go(j[2], **j[3]), J), 150, J)
    r = L.run(SNAKE + ' DOWN DOWN DOWN', 1, 'Light')
    check('HOME: it glides and stops: no step but the glide\'s and the scroll\'s', {x[0] for s in r.steps for x in s} == {'sel', 'scroll'}, {x[0] for s in r.steps for x in s})
    r = L.run(SNAKE, 1, 'Femboy Dark', SIM_VANILLA='1')
    check('the + off: no step', not any(r.steps))

    def scrolls(j):
        """HOME scrolls: a row of the picture is the new page's or the old one's, moved by the step; the tile stays"""
        th, full = j
        r = L.run('DOWN DOWN DOWN UP UP UP', 1, th, full, shots=True, SIM_ANIMMS='4')
        q = L.run('DOWN DOWN RIGHT DOWN LEFT UP UP RIGHT UP LEFT', 0, th, full, shots=True)
        g, Q = groups(r), [im(q.shots[x[3]]) for x in groups(q)]
        bar, end, n, bad = 24 if full else 28, 224 if full else 220, 0, 0
        for (key, st, how, last), a, b in ((g[3], (Q[2], Q[3]), (Q[5], Q[4])), (g[6], (Q[7], Q[8]), (Q[10], Q[9]))):
            box = np.where((a[0] != a[1])[bar:, :100])
            y0, y1, x0, x1 = box[0].min() + bar, box[0].max() + bar, box[1].min(), box[1].max()
            old, new = a[1].copy(), b[1].copy()
            old[:, 100:300] = a[0][:, 100:300]; new[:, 100:300] = b[0][:, 100:300]          # (the two pages with no tile lit)
            u, v = (a[0], b[0]) if key == 'UP' else (b[0], a[0])
            c, back = a[0][y0 + 2, (x0 + x1) // 2], new[bar + 6, 2]
            swap = [np.where(z == c, back, np.where(z == back, c, z)) for z in (b[0], a[0])]
            pitch = next((k for k in range(55, 80) if (u[bar:end - k, 200:290] == v[bar + k:end, 200:290]).all()), 0)
            for what, dx, dy, p in st:
                pic, n = im(r.shots[p]), n + 1
                m = np.zeros((224, 396), bool)
                m[y0 - 1:y1 + 2, x0 - 1:x1 + 2] = True
                pages = []
                # (the tile that comes, seen only as the lit one: its colours the other way round, its corners the page's)
                for f, by in ((new, dy), (old, dy - (pitch if dy > 0 else -pitch)), (swap[0], dy), (swap[1], dy - (pitch if dy > 0 else -pitch))):
                    z = np.full((224, 396), 1 << 30, np.uint32)
                    for y in range(bar, end):
                        if bar <= y - by < end: z[y] = f[y - by]
                    pages.append(z)
                ok = (pic == pages[0]) | (pic == pages[1]) | (pic == pages[2]) | (pic == pages[3]) | m | (pic == new[bar + 6, 2])
                ok[:bar] = True; ok[end:] = True; ok[:, 380:] = True
                bad += int((~ok).sum())
        return n, bad
    J = [(t, f) for t in two for f in (True, False)]
    R = par(scrolls, J)
    check('HOME scrolls: the rows move whole (%d steps)' % sum(n for n, _ in R), all(n >= 20 and not b for n, b in R), list(zip(J, R)))

# --- lists, popups, cards: the same code
DISP = 'TAN DOWN DOWN DOWN DOWN OK'
PHYS = 'ALPHA 9 UP OK'              # HOME > Science > Physics (up: a DOWN on the way would be taken for the walk's first)
RECENT = '2 HOME 3 HOME 4 HOME 7 HOME HOME'
# (what, keys to it, how many of its rows, there, back, what else)
LISTS = [('Equation', '2', 2, 'DOWN', 'UP', dict(end=192)), ('Distribution', '3', 2, 'DOWN', 'UP', dict(end=192)), ('Science', 'ALPHA 9', 2, 'DOWN', 'UP', {}), ('System', 'TAN', 6, 'DOWN', 'UP', {}),
         ('Display Settings', DISP, 6, 'DOWN', 'UP', {}), ('SETTINGS', '1 SETTINGS', 4, 'DOWN', 'UP', {}), ('CATALOG', '1 CATALOG', 4, 'DOWN', 'UP', {}), ('TOOLS', '1 1 PLUS 2 EXE TOOLS', 4, 'DOWN', 'UP', {}),
         ('Physics', PHYS, 4, 'DOWN', 'UP', {}), ('HOME\'s Recent', RECENT, 3, 'DOWN', 'UP', {}), ('Financial\'s cards', 'EXP', 2, 'RIGHT', 'LEFT', dict(end=172, edge=True)),
         # (V200MENUNUM: the same with Menu Numbers on)
         ('Equation, numbers', '2', 2, 'DOWN', 'UP', dict(end=192, SIM_MENUNUM='1')), ('Science, numbers', 'ALPHA 9', 2, 'DOWN', 'UP', dict(SIM_MENUNUM='1')),
         ('Physics, numbers', PHYS, 4, 'DOWN', 'UP', dict(SIM_MENUNUM='1')), ('Conic Graphs, numbers', '8', 2, 'DOWN', 'UP', dict(end=192, SIM_MENUNUM='1'))]
if want('lists'):
    def lists(j):
        (what, pre, n, a, b, more), th, full, env = j
        p = Page(pre, [a] * n, th, full, **more)
        keys = ' '.join([a] * n + [b] * n + [a, a, b, a, b, b])
        return (*p.go(keys, **env), len(p.lit))
    J = [(l, t, f, e) for l in LISTS for t, f in (('Light', True), ('Femboy Dark', False)) for e in (dict(SIM_ANIMMS='5'), dict(SIM_ANIMMS='16', SIM_ANIMKEY='1'), dict(SIM_ANIMMS='16', SIM_ANIMKEY='2'))]
    R = par(lists, J)
    for l in LISTS:
        k = [i for i, j in enumerate(J) if j[0] is l]
        report(l[0], [R[i] for i in k], 200, [J[i][1:] for i in k])

    def tab(j):
        """the lit tab: left and right of it the tabs as they are unlit, in it as they are lit, and no piece of the arrow between them"""
        th, full, env = j
        r = L.run('4 1 EXE 2 EXE 4 EXE NEXTTAB NEXTTAB PREVTAB', 0, th, full, shots=True, SIM_SELANIM='1', SIM_ANIMMS='5', **env)
        g, t = groups(r)[-3:], 201 if full else 197
        A, B = im(r.shots[g[0][3]]), im(r.shots[g[1][3]])               # the left one lit, the right one
        X, Y, fill, n, bad = np.arange(396), np.arange(224)[:, None], A[t + 1, 106], 0, []
        for key, st, how, last in g[1:]:
            for what, dx, dy, p in st:
                n, pic = n + 1, im(r.shots[p])
                lit = np.where((pic[t + 1] == fill) & (X > 33) & (X < 350))[0]
                a, b = lit.min(), lit.max()
                ins = np.where(X < 190, A, B)
                out = np.where(X < 190, B, A)
                arrow = (X > 183) & (X < 200)
                ok = np.where((X >= a) & (X <= b), np.where(arrow, pic == fill, pic == ins), (pic == out) | arrow & ((pic == A) | (pic == B)))
                ok |= (X < 34) | (X > 349) | (Y < t) | (Y >= t + 22)
                if what != 'tab' or len(lit) != lit.max() - lit.min() + 1 or not ok.all(): bad.append((key, what, dx, int((~ok).sum()), len(lit), a, b))
                if (pic[24:t - 2] != im(r.shots[last])[24:t - 2]).any() and how != 'cut': bad.append((key, dx, 'its page is not there'))
        return n, bad
    R = par(tab, [(t, f, e) for t in ('Light', 'Femboy Dark') for f in (True, False) for e in ({}, dict(SIM_ANIMKEY='2'))])
    check('the lit tab, Opening Animations Off: %d steps' % sum(n for n, _ in R), all(n >= 4 and not b for n, b in R), [r for r in R if r[1] or r[0] < 4][:3])

if want('ends'):
    # (what, keys to it, how many rows, does it fit its page)
    ENDS = [('HOME', '', 'DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN'), ('Equation', '2', 'UP DOWN UP UP DOWN DOWN'), ('Distribution', '3', 'UP DOWN UP UP DOWN DOWN'), ('Science', 'ALPHA 9', 'UP DOWN UP UP DOWN DOWN'),
            ('System', 'TAN', 'UP DOWN UP UP DOWN DOWN'), ('Display Settings', DISP, 'UP DOWN UP UP DOWN DOWN PGDOWN PGDOWN PGUP'), ('SETTINGS', '1 SETTINGS', 'UP DOWN UP UP DOWN DOWN PGDOWN PGUP'),
            ('CATALOG', '1 CATALOG', 'UP DOWN UP UP DOWN DOWN PGDOWN PGDOWN PGUP'), ('TOOLS', '1 1 PLUS 2 EXE TOOLS', 'UP DOWN UP UP DOWN DOWN'), ('Physics', PHYS, 'UP DOWN UP UP DOWN DOWN'),
            ('HOME\'s Recent', RECENT, 'UP DOWN UP UP DOWN DOWN'), ('Question', '0', 'UP DOWN UP UP DOWN DOWN PGDOWN PGUP'), ('Start-up\'s popup', DISP + ' DOWN DOWN DOWN DOWN OK', 'UP DOWN UP UP DOWN DOWN'),
            ('Equation, numbers', '2', 'UP DOWN UP UP DOWN DOWN'), ('Distribution, numbers', '3', 'UP DOWN UP UP DOWN DOWN'), ('Science, numbers', 'ALPHA 9', 'UP DOWN UP UP DOWN DOWN'), ('Physics, numbers', PHYS, 'UP DOWN UP UP DOWN DOWN')]
    numbers = lambda what: dict(SIM_MENUNUM='1') if what.endswith(', numbers') else {}      # (V200MENUNUM)

    def ends(j):
        """each key's pictures: whole ones, or steps of a row's glide or a scroll by one row, never a mix"""
        (what, pre, keys), th, full, env = j
        e = dict(SIM_HOMEQ='1', **numbers(what), **env)
        r, q = L.run(pre + ' ' + keys, 1, th, full, shots=True, **e), L.run(pre + ' ' + keys, 1, th, full, shots=True, **dict(e, SIM_ANIMKEY='0'))
        n = len(keys.split())
        g, h = groups(r)[-n:], groups(q)[-n:]
        return r.rc or q.rc, {x[0] for k in g for x in k[1]}, [len(k[1]) for k in g], all(a[2] == 'cut' or r.shots[a[3]] == q.shots[b[3]] for a, b in zip(g, h)), sum(r.once[-n:])
    J = [(l, t, f, e) for l in ENDS for t, f in (('Light', True), ('Femboy Dark', False)) for e in ({}, dict(SIM_ANIMKEY='1'))]
    R = par(ends, J)
    for l in ENDS:
        rs = [(j[1:], r) for j, r in zip(J, R) if j[0] is l]
        check('%s, from one end to the other: at once, whole; no mix of two pages' % l[0], all(not r[0] and r[1] <= {'sel', 'scroll'} and r[3] and r[4] >= (1 if l[0] == 'HOME' else 2) for _, r in rs), rs[:3])

    def held(j):
        (what, pre, _), k = j
        r, q = (L.run('%s %s:2600' % (pre, k), 1, 'Femboy Dark', SIM_DRAWMS='3', SIM_PUTPX='9000', **numbers(what), **e) for e in ({}, dict(SIM_ANIMKEY='0')))
        return r.rc, {x[0] for s in r.steps for x in s} - {'slide', 'settle'}, r.raw == q.raw
    J = [(l, k) for l in ENDS for k in ('DOWN', 'UP')]
    R = par(held, J)
    check('... held: the selector and the rows, nothing else (%d)' % len(J), all(not a and b <= {'sel', 'scroll', 'hold', 'rows'} and c for a, b, c in R), [(j[0][0], j[1], r) for j, r in zip(J, R) if r[0] or not r[2] or not r[1] <= {'sel', 'scroll', 'hold', 'rows'}][:4])
    src = open(SRC + 'menuanim.c').read()
    check('a short fade is for no arrow and no page key', src.index('else if(arrow(k)) { anim_at_once = true; return false; }') < src.index('return melt(f);'))

if want('set'):
    WAYS = [('HOME', 'RIGHT', {'sel'}, set()), ('a list', '7 DOWN', {'sel'}, set()), ('a list that scrolls', '1 CATALOG DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN', {'scroll'}, set()), ('a popup opened', '1 1 PLUS 2 EXE TOOLS', set(), {'slide'}),
            ('a popup\'s row', '1 1 PLUS 2 EXE TOOLS DOWN', {'sel'}, set()), ('an app', '2', set(), {'slide'}), ('a tab', '4 1 EXE 2 EXE 4 EXE NEXTTAB NEXTTAB', {'tab'}, {'slide'}), ('a switch', '1 SETTINGS UP UP UP UP OK', {'switch'}, set()),
            ('an answer', '1 1 PLUS 2 EXE', set(), {'settle'}), ('back', '7 HOME', set(), {'slide'})]
    J = [(k, o, s, f) for _, k, _, _ in WAYS for o in (0, 1) for s in (0, 1) for f in (True, False)]
    R = dict(zip(((k, o, s, f) for k, o, s, f in J), par(lambda j: L.run(j[0], j[1], 'Femboy Dark', j[3], SIM_SELANIM=str(j[2])), J)))
    for what, k, sel, opens in WAYS:
        for o in (0, 1):
            for s in (0, 1):
                got = [{x[0] for x in R[k, o, s, f].steps[-1]} for f in (True, False)]
                exp = opens if o and opens else sel if s else set()
                check('%s, Opening %s, Selector %s: %s' % (what, 'Slide' if o else 'Off', 'On' if s else 'Off', ' '.join(exp) or 'at once'), all(g == exp for g in got) and all(R[k, o, s, f].raw == R[k, 0, 0, f].raw for f in (True, False)), got)
    for o in (0, 1):
        for s in (0, 1):
            r = L.run('1 CATALOG UP OK DOWN:1500', o, 'Light', SIM_SELANIM=str(s), SIM_DRAWMS='5', SIM_PUTPX='9000')
            n = sum(x[0] in ('hold', 'rows') for t in r.steps for x in t)
            check('a held arrow, Opening %d, Selector %d: %s' % (o, s, 'it glides' if s else 'no step'), (n > 20) == bool(s) and (s or not n), n)

    SI = settings()

    def csum(b):
        s = 0x5a
        for x in b: s = (s * 31 + x) & 0xffffffff
        return struct.pack('<I', s)
    st = tempfile.mkdtemp()
    ROW = DISP + ' UP UP UP'                    # (Selector Animation, with both Off: Cursor and Background follow)
    r = L.run(ROW + ' OK IDLE', 0, store=st)
    d0 = open(st + '/CG100P.CFG', 'rb').read()
    n = SI.index('SI_SELANIM') + 1 - 80         # (the values up to it: a file of the version it came with)
    check('switched on: it is in the file, whose second part has every value past the 80th', len(d0) == 128 and d0[123] == min(len(SI), 107) - 80 and d0[96 + n - 1] == 1 and d0[12 + SI.index('SI_MENUANIM')] == 0, (len(d0), n))

    def start(menu, more, sel=None, **env):
        """a start with a file: Menu Animations menu, more values in its second part"""
        d = bytearray(d0); d[12 + SI.index('SI_MENUANIM')] = menu
        for k, v in env.items(): d[12 + SI.index(k)] = v
        if sel is not None: d[96 + n - 1] = sel
        d[92:96] = csum(d[:92])
        t = bytes(d[96:123][:more]).ljust(27, b'\0') + bytes([more])
        s = tempfile.mkdtemp()
        open(s + '/CG100P.CFG', 'wb').write(bytes(d[:96]) + t + csum(t))
        r = L.run('RIGHT 2', 0, store=s, SIM_ANIMDEF='1')
        return bool(r.steps[1]), {x[0] for x in r.steps[2]}
    for what, a, exp in (('from before, Off: both Off', (0, n - 1), (False, set())), ('from before, Slide: Slide and On', (1, n - 1), (True, {'slide'})), ('from before, Fade: Fade and On', (2, n - 1), (True, {'fade'})),
                         ('from long before (one part): the same', (0, 0), (False, set())), ('Off and On', (0, n, 1), (True, set())), ('Slide and Off', (1, n, 0), (False, {'slide'}))):
        got = start(*a)
        check('a settings file %s' % what, got == exp, got)
    check('Battery Saver: neither', start(1, n, 1, SI_POWERMODE=0) == (False, set()))
    T = lambda r: [l.split(' ', 3)[3] for l in r.err.split('KEY ')[-1].split('\n') if l.startswith('TEXT ')]
    t = T(L.run('TAN DOWN DOWN DOWN DOWN DOWN OK DOWN DOWN OK 1 BACK UP OK UP UP UP OK', 0))
    check('switched on in Battery Saver: it says so', 'Battery Saver' in ' '.join(t) and any('Selector' in x for x in t), t)
    for o, s in ((0, 0), (0, 1), (1, 0), (1, 1)):
        t = T(L.run(DISP + ' UP', o, SIM_SELANIM=str(s)))
        check('Display Settings, %d %d: Animation Speed %s' % (o, s, 'shown' if o or s else 'not shown'), ('Animation Speed' in t) == bool(o or s) and 'Opening Animations' in t and 'Selector Animation' in t, t)
    KEYS = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
    for w in ('MENU ANIMATIONS', 'ANIMATIONS', 'OPENING ANIMATIONS', 'SELECTOR ANIMATION'):
        t = T(L.run('CATALOG ' + ' '.join(KEYS[c] for c in w), 0))
        both = [any(x.startswith(y) for x in t) for y in ('Opening Animations', 'Selector Animation')]
        check('HOME\'s search, "%s"' % w.lower(), all(both) if 'MENU' in w or w == 'ANIMATIONS' else both[w[0] == 'S'], t)

print('passed %d of %d' % (passed, total))
