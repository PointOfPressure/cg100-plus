#!/usr/bin/env python3
"""V200ANIM: the animations of CG100+ 2.0.0 (REPORT-v200anim.md): Opening Animations' styles and the gliding selector, Power-off's
styles and effects, Start-up Animation, animations from a file.

 menus   every style and place ends on the very frame it has with animations Off, in every theme, Full Screen or not; is
         ended by a key, which then does its job; sends no more than its budget and lasts no longer than its time
 none    Off, the + off, SIM_VANILLA, Battery Saver and typing: no step at all
 hold    (REPORT-v200glide.md) a held arrow: the selector and the list go on in even steps, over before the next repeat is due, as many
         rows as with animations Off; let go it stops on the row it is going to, slowing down; the last frame is the one without
 saved   a new CG100+ and one from before the setting have Slide, a saved Off stays; the other settings stay as they are
 off     each style and effect: it ends in black, a key ends it, the right one is shown when a choice can't be
 start   each start: out of black, under 700 ms, ends on the first screen, a key ends it and is kept
 files   an animation of one's own from tools/mkanim.py; 300 broken ones: refused, never a crash or a stuck off
 hook    CUHOOKS.BIN's payload (hook/offhook.c on this PC): the same pictures and frames as in CG100+
 found   HOME's search finds every page of it
 emu     Casio's OS 02.20 in cgemu: steps a second, SHIFT AC to the first picture and to black, ON with a start

Prints 'passed N of M'."""
import math, io, random, re, struct, sys, partfiles
import scratch
from v200animlib import *
from onbcfg import settings
os.chdir(HERE)
VERB = '-v' in sys.argv
ONLY = [a for a in sys.argv[1:] if a[0] != '-']
passed = total = 0
SRC = HERE + '/../src/'
BLACK = b'\0' * (396 * 224 * 3)


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB:
        print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:500]))


def want(part):
    return not ONLY or part in ONLY


def px(ppm):
    """a P6 file's pixels"""
    return ppm[ppm.index(b'255\n') + 4:]


THEMES = ['Light'] + [n for n in re.findall(r'^\s+PALX?\("([^"]+)"', open(SRC + 'theme.c').read(), re.M) if n != 'Light']
if len(THEMES) < 20: THEMES = ['Light', 'Dark', 'Amber', 'OLED', 'Femboy Dark']

# --- menus -----------------------------------------------------------------------------------------------------
# keys from HOME: the step each last key makes (Slide's names), '' none
PLACES = [
    ('HOME: the next icon', 'RIGHT', 'sel'), ('HOME: the row below', 'DOWN', 'sel'), ('HOME: scrolled', 'DOWN DOWN DOWN', 'scroll'),
    ('HOME: the last icon of a row, to the next row', 'RIGHT RIGHT RIGHT RIGHT', ''), ('an app opened', '2', 'slide'),
    ('an app left', 'OK 1 PLUS 2 EXE HOME', 'slide'), ('the next tab', '4 NEXTTAB', 'slide'), ('the tab before', '4 NEXTTAB PREVTAB', 'slide'),
    ('a list', '7 DOWN', 'sel'), ('a list, up', '7 DOWN DOWN UP', 'sel'), ('a list from its end to its start', '9 DOWN DOWN', ''),
    ('a settings page', 'OK SETTINGS', 'slide'), ('a settings row, up from the first', 'OK SETTINGS UP', ''), ('a settings row', 'OK SETTINGS UP UP', 'sel'),
    ('a switch', 'OK SETTINGS UP UP UP UP OK', 'switch'), ('Catalog', 'OK CATALOG', 'slide'), ('TOOLS', 'OK 1 PLUS 2 EXE TOOLS', 'slide'),
    ('a menu row', 'TOOLS DOWN', 'sel'), ('a menu closed', 'TOOLS DOWN BACK', 'slide'), ('an answer', 'OK 1 PLUS 2 EXE', 'settle'),
    ('an error', 'OK 1 DIV 0 EXE', 'shake slide'), ('a form field', '2 DOWN OK 1 EXE 2 EXE', 'sel'), ('a table cell, up', '4 1 EXE 2 EXE UP', 'sel'), ('a table cell, across', '4 RIGHT', 'sel'), ('a page back', '6 DOWN DOWN OK DOWN RIGHT BACK', 'slide'),
    ('Theme', 'TAN DOWN DOWN DOWN DOWN OK DOWN OK DOWN', 'fade')]
LIMIT = 396 * 224


def menu(job):
    keys, style, th, kw = job
    return job, run(keys, style, th, **kw), run(keys, 0, th, **kw)


if want('menus'):
    jobs = [(k, s, 'Amber', {}) for _, k, _ in PLACES for s in range(1, 6)]
    R1 = par(menu, jobs)
    for s in range(1, 6):
        rs = [(j, a, b) for j, a, b in R1 if j[1] == s]
        bad = [j[0] for j, a, b in rs if a.rc or b.rc or a.raw != b.raw]
        check('%s: %d places end on the very frame they have without' % (STYLES[s], len(rs)), not bad, bad)
    for (what, keys, step), (_, a, b) in zip(PLACES, [R1[i] for i in range(0, len(R1), 5)]):
        names = {x[0] for x in a.steps[-1]}
        check('%s: %s' % (what, step or 'at once'), names and names <= set(step.split()) if step else not names and a.once[-1], names)     # (V200HOMETILE: '')
    # one place, five styles: each its own frames
    for keys in ('2', 'TOOLS'):
        shots = [run(keys, s, 'Amber', shots=True) for s in range(1, 6)]
        mids = [r.shots[r.pics[-1][len(r.steps[-1]) // 2]] for r in shots]
        check('%s: five styles, five different ways' % keys, len(set(mids)) == 5)
    # no longer than its time, no more than its budget
    for sp, most in ((0, 60), (1, 100), (2, 200)):
        rs = par(lambda j: run(j[1], j[0], 'Amber', SIM_ANIMSPEED=str(sp), SIM_ANIMMS='8'), [(s, k) for s in range(1, 6) for _, k, st in PLACES if st in ('slide', 'sel', 'scroll')])
        t = max(x[3] - st[0][3] + 8 for r in rs for st in r.steps if st for x in st[-1:])
        check('%s: a change is over in %d ms (%d at most)' % (['Fast', 'Normal', 'Relaxed'][sp], t, most + 90), t <= most + 90, t)
    # (a glide's box may be wide: what a step sends beside what changes)
    sent = [(x[4], j[0]) for j, a, b in R1 for st in a.steps for x in st]
    check('a step sends the panel and a quarter more at most (%d pixels the most)' % max(sent)[0], max(sent)[0] <= LIMIT * 5 // 4, max(sent))
    sel = [(x[4], j[0]) for j, a, b in R1 for st in a.steps for x in st if x[0] == 'sel']
    check('a gliding selector sends less than a third of the panel (%d)' % max(sel)[0], max(sel)[0] <= LIMIT // 3, max(sel))
    # a key ends it at any step, and does its job
    jobs = [(k + ' ' + nx, s, 'Amber', dict(SIM_ANIMKEY=str(n))) for k, nx in (('2', 'DOWN'), ('RIGHT', 'DOWN'), ('TOOLS', 'DOWN'), ('DOWN DOWN DOWN DOWN', 'OK'),
            ('7', 'OK'), ('OK 1 DIV 0 EXE', 'BACK'), ('OK 1 PLUS 2 EXE', 'TOOLS')) for s in range(1, 6) for n in (0, 1, 3)]
    R2 = par(menu, jobs)
    bad = [(j[0], j[1], j[3]) for j, a, b in R2 if a.rc or a.raw != b.raw]
    check('a key during it: the same screen as without animations (%d)' % len(jobs), not bad, bad[:4])
    bad = [(j[0], j[1], [len(x) for x in a.steps]) for j, a, b in R2 if j[3]['SIM_ANIMKEY'] == '1' and max(len(x) for x in a.steps) > 2]
    check('... and it ends at that step', not bad, bad[:4])
    r = par(menu, [('!RIGHT !RIGHT !DOWN !OK', s, 'Amber', {}) for s in range(1, 6)])
    check('OK while the selector is on its way opens the icon it goes to', all(a.raw == b.raw for _, a, b in r))
    # every theme, not Full Screen too
    jobs = [('2 DOWN OK 1 EXE BACK HOME DOWN DOWN DOWN TOOLS DOWN BACK', 1 + i % 5, th, {}) for i, th in enumerate(THEMES)]
    jobs += [('OK 1 PLUS 2 EXE UP DOWN TOOLS DOWN BACK SETTINGS DOWN UP UP', 1 + i % 5, th, {}) for i, th in enumerate(THEMES)]
    bad = [(j[2], j[1]) for j, a, b in par(menu, jobs) if a.rc or a.raw != b.raw]
    check('%d themes: the same last frame' % len(THEMES), not bad, bad)

    def notfull(s):
        a, b = (run('2 DOWN OK BACK HOME RIGHT DOWN TOOLS DOWN BACK', st, 'OLED', full=False) for st in (s, 0))
        return a.rc == 0 and a.raw == b.raw and sum(map(len, a.steps)) > 10
    check('Full Screen off: the same last frame', all(par(notfull, range(1, 6))))
    # halfway colours come from the two screens: between them in every channel, for a fade
    r = run('2', 2, 'OLED', shots=True)
    f = [px(r.shots[i]) for i in r.pics[-1]]
    a, b = px(run('RIGHT', 2, 'OLED', shots=True).shots[-1]), f[-1]
    bad = sum(1 for g in f[:-1] for i in range(0, len(g), 97) if not min(a[i], b[i]) - 9 <= g[i] <= max(a[i], b[i]) + 9)
    check('Fade, OLED: every colour halfway lies between the two screens', bad == 0, bad)

# (settings)
SI = settings()


# --- Sayer, 23 Dec: notches in HOME's sliding tile, and lists that glided a piece of a row's picture instead of scrolling
def tile_holes(keys, theme):
    """mid-glide pictures where the selector's own top row (or, going down, its left side) is broken by the page"""
    r = run(keys, 1, theme, shots=True, SIM_ANIMMS='10')
    n, bad = 0, 0
    for (w, dx, dy, _, _), i in zip(r.steps[-1], r.pics[-1]):
        if w not in ('sel', 'scroll') or (w == 'sel' and not dx and not dy): continue
        d = px(r.shots[i])
        at = lambda x, y: d[3 * (396 * y + x):3 * (396 * y + x) + 3]
        n += 1
        rows = []
        for y in range(28, 222):
            xs = [x for x in range(6, 386) if at(x, y) == LIT[theme]]
            if len(xs) >= 40: rows.append((y, xs[0], xs[-1], [x for x in range(xs[0], xs[-1] + 1) if at(x, y) == PAGE[theme]]))
        if len(rows) < 30: bad += 1; continue
        edge = rows[:3] + rows[-3:]                # nothing of the icons is in them
        if theme != 'Amber' or keys[-4:] != 'DOWN':      # (Amber's lit icons are in the page's colour and cross the tile's edge going down)
            bad += any(len(h) for _, _, _, h in edge)
        bad += rows[-1][0] - rows[0][0] + 1 != 38 and w == 'sel'
    return n, bad


if want('menus'):
    LIT, PAGE = {}, {}
    for th in ('OLED', 'Amber', 'Femboy Dark'):
        r = run('RIGHT LEFT', 1, th, shots=True)
        d = px(r.shots[r.pics[-1][-1]])
        LIT[th], PAGE[th] = d[3 * (396 * 50 + 14):3 * (396 * 50 + 14) + 3], d[3 * (396 * 50 + 4):3 * (396 * 50 + 4) + 3]
    J = [(k, th) for k in ('RIGHT', 'RIGHT RIGHT LEFT', 'RIGHT RIGHT RIGHT DOWN', 'DOWN UP') for th in LIT]
    R3 = par(lambda j: tile_holes(*j), J)
    check('HOME: the sliding tile is whole, its own height, no notch (%d pictures)' % sum(n for n, _ in R3), all(n >= 4 and not b for n, b in R3), [(j, r) for j, r in zip(J, R3) if r[0] < 4 or r[1]])
    def early(j):
        """pixels of the two tiles lit outside the moving box (Sayer: "the frame being built around the icons first")"""
        th, k, bx, by = j
        q = run('RIGHT RIGHT RIGHT', 1, th, shots=True)
        base, r, out, n = px(q.shots[q.pics[-1][-1]]), run(k, 1, th, shots=True, SIM_ANIMMS='10'), 0, 0
        for (w, dx, dy, _, _), i in zip(r.steps[-1], r.pics[-1]):
            if w != 'sel': continue
            d, n, x0, y0 = px(r.shots[i]), n + 1, bx + dx, by + dy
            for tx, ty in ((6, 29), (bx, by)):
                for y in range(ty, ty + 38):
                    for a, b in ((tx, tx + 80),) if not y0 <= y <= y0 + 37 else ((tx, min(tx + 80, x0)), (max(tx, x0 + 80), tx + 80)):
                        if a < b: out += d[3 * (396 * y + a):3 * (396 * y + b)] != base[3 * (396 * y + a):3 * (396 * y + b)]
        return n, out
    J = [(th, k, x, y) for th in THEMES for k, x, y in (('RIGHT', 102, 29), ('DOWN', 6, 97))]
    R6 = par(early, J)
    check('HOME, %d themes: nothing of the next tile is lit before the selector is there' % len(THEMES), all(n >= 5 and not o for n, o in R6), [(j[:2], r) for j, r in zip(J, R6) if r[0] < 5 or r[1]][:6])
    def pill(j):
        """a row's selector on its way to the round button: broken by the button's outline or its corners? """
        th, keys = j
        r = run(keys, 1, th, shots=True, SIM_ANIMMS='10')
        at = lambda d, x, y: d[3 * (396 * y + x):3 * (396 * y + x) + 3]
        if keys[-4:] == 'DOWN':
            last, w = px(r.shots[r.pics[-1][-1]]), r.steps[-1]
        else:                                   # (up from it: the button is where the key before ended)
            last, w = px(r.shots[r.pics[-2][-1]]), r.steps[-1]
        c = LIT[th]
        ys = [y for y in range(80, 200) if sum(at(last, x, y) == c for x in range(270, 392)) > 60]
        y0, x0 = ys[0], min(x for x in range(200, 392) if at(last, x, ys[len(ys) // 2]) == c)
        n = bad = 0
        for (what, dx, dy, _, _), i in zip(w, r.pics[-1]):
            d = px(r.shots[i])
            rows = [y for y in range(y0 - 30, y0 + 24) if sum(at(d, x, y) == c for x in range(200, 392)) > 60]
            if what != 'sel' or not rows: continue
            n += 1
            for y in rows[1:-1]:
                l = next(x for x in range(0, 392) if at(d, x, y) == c)
                # (the row's own words are in it still: "Power of x=" ends under it)
                if l > 140: bad += sum(at(d, x, y) != c for x in range(l, x0 + 9)) > (20 if keys.startswith(BINOM) else 0)
        return n, bad
    BINOM = '1 SHIFT CATALOG SQUARE PLUS 4 XTT 8 MUL COS 9 8 EXE LPAR 2 PLUS 3 XTT RPAR POW 5 RIGHT EXE'
    J = [(th, k) for th in ('Amber', 'OLED', 'Femboy Dark') for k in ('5 XTT SQUARE EXE DOWN', '5 XTT SQUARE EXE DOWN UP',
         BINOM + ' DOWN DOWN', '3 OK' + ' DOWN' * 6)]
    R7 = par(pill, J)
    check('a row to a round button and back: the selector changes shape, nothing of the button breaks it', all(n >= 5 and not b for n, b in R7), list(zip(J, R7)))
    # a form's rows and its Execute: the lit button stands a pixel off the unlit one, or the rows scroll as it is reached
    FORMS = [BINOM, '3 OK', '3 DOWN OK', '2 DOWN DOWN OK XTT SHIFT LPAR 2 EXE', '7', '3 OK TOOLS 5', '3 OK TOOLS 4', '9 1',
             '4 NEXTTAB', 'XTT', '2 TOOLS 1 OK', '2 DOWN DOWN DOWN DOWN DOWN DOWN EXE EXE', 'SIN OK']
    # (V200TEAR: a step a refresh, not two: the first one seen has come further)
    def form(j):
        k, full = j
        r = run(k + ' DOWN' * 9 + ' UP' * 10, 1, 'Light', full)
        s = r.steps[len(k.split()) + 1:]
        there = sum(bool(x) and x[0][0] == 'sel' and x[0][1] <= -150 and len(x) >= 4 for x in s[:9])
        back = sum(bool(x) and x[0][0] == 'sel' and x[0][1] >= 150 and len(x) >= 4 for x in s[9:])
        return there, back, sum(not x and not o for x, o in zip(s, r.once[len(k.split()) + 1:]))      # (V200HOMETILE: round the form's end at once)
    J = [(k, f) for k in FORMS for f in (0, 1)]
    R8 = par(form, J)
    check('%d forms: the selector changes shape to Execute and back' % len(FORMS), all(a and b and n <= 3 for a, b, n in R8), [(j, r) for j, r in zip(J, R8) if not (r[0] and r[1] and r[2] <= 3)])
    LISTS = ['1 CATALOG', '5 CATALOG', '7 CATALOG', 'POW CATALOG', 'CATALOG', '1 SETTINGS', '1 TOOLS', '2 1', '3', 'EXP SETTINGS']
    def odd(k):
        r = run(k + ' DOWN' * 16 + ' UP' * 18, 1)
        s = [x[0] if x else ('nothing', 0) for x in r.steps[len(k.split()) + 1:]]
        return r.rc, [(i, x[:2]) for i, x in enumerate(s) if x[0] == 'sel' and x[1]], sum(x[0] == 'scroll' for x in s)
    R4 = par(odd, LISTS)
    check('%d lists, down and up: rows glide or scroll, nothing goes sideways' % len(LISTS), all(rc == 0 and not o and n >= 4 for rc, o, n in R4), list(zip(LISTS, R4)))
    # Financial's cards and a calculation's rows, Geometry's: the lit card glides, the rows scroll and the bar of keys stays
    def cards(j):
        k, n, want = j
        r = run(k, 1, shots=True)
        end = [px(r.shots[i])[3 * 396 * 206:] for i in r.pics[-1]]
        return r.rc, [x[0][0] if x else '' for x in r.steps[-n:]], len(set(end[1:])) if want[-1] == 'scroll' else 1
    J = [('EXP RIGHT RIGHT RIGHT DOWN LEFT UP', 6, ['sel', 'sel', '', 'sel', '', 'sel']), ('EXP 2' + ' DOWN' * 5, 5, ['sel'] * 4 + ['scroll']),
         ('EXP 2' + ' DOWN' * 6 + ' UP' * 5, 5, ['sel'] * 4 + ['scroll']), ('EXP 7 EXE RIGHT RIGHT LEFT', 3, ['sel'] * 3), ('COMMA RIGHT LEFT', 2, ['sel'] * 2),
         ('COMMA TOOLS RIGHT DOWN', 2, ['sel'] * 2)]
    RC = par(cards, J)
    check('the lit card glides as HOME\'s tile does, a long calculation scrolls over its bar', all(rc == 0 and s == j[2] and b == 1 for j, (rc, s, b) in zip(J, RC)), list(zip([j[0] for j in J], RC)))
    def line(k):
        """the line under a list's title is there in every step of a scroll"""
        r = run(k, 1, shots=True, SIM_ANIMMS='10')
        end = px(r.shots[r.pics[-1][-1]])
        row = lambda d, y: d[3 * (396 * y + 44):3 * (396 * y + 340)]
        y = next(y for y in range(50, 80) if 100 < row(end, y).count(bytes(3)) and row(end, y) == row(px(r.shots[r.pics[-2][-1]]), y))
        p = [px(r.shots[i]) for i in r.pics[-1]]
        return len(p) >= 5 and all(row(d, y) == row(end, y) for d in p)
    R5 = par(line, ['1 CATALOG' + ' DOWN' * 5, '5 CATALOG' + ' DOWN' * 6, '1 SETTINGS' + ' DOWN' * 6])
    check("a list scrolls: the line under its title stays", all(R5), R5)


def cfgfile(st):
    d = open(st + '/CG100P.CFG', 'rb').read()
    return dict(zip(SI, (d[12:92] + d[96:])[:80 + d[123]] if len(d) == 128 else d[12:12 + d[5]])), d        # V200STOP: past the 80th they come after the sum


def second(d, n):
    """the file with n values in its second part"""
    b = d[96:123][:n].ljust(27, b'\0') + bytes([n])
    s = 0x5a
    for x in b: s = (s * 31 + x) & 0xffffffff
    return bytes(d[:96]) + b + struct.pack('<I', s)


def resum(d):
    s = 0x5a
    for x in d[:92]: s = (s * 31 + x) & 0xffffffff
    return bytes(d[:92]) + struct.pack('<I', s) + bytes(d[96:])


_cfg = []


def saver(**vals):
    """a settings file: Battery Saver, and vals"""
    if not _cfg:
        st = tempfile.mkdtemp()
        run('OK SETTINGS UP UP UP UP OK HOME IDLE', 0, store=st)
        _cfg.append(cfgfile(st)[1])
    d = bytearray(_cfg[0])
    for k, v in dict(dict(SI_POWERMODE=0), **vals).items(): d[12 + SI.index(k)] = v
    return {'CG100P.CFG': resum(d)}


# --- none ------------------------------------------------------------------------------------------------------
if want('none'):
    T = 'RIGHT DOWN 2 DOWN OK 1 EXE BACK HOME OK 1 PLUS 2 EXE TOOLS DOWN BACK'
    n = lambda r: sum(map(len, r.steps))
    on = run(T, 1)
    check('(these keys do make steps)', n(on) > 20, n(on))
    check('Off: no step', n(run(T, 0)) == 0)
    check('SIM_VANILLA: no step', n(run(T, 1, SIM_VANILLA='1')) == 0)
    st = tempfile.mkdtemp()
    a = run(T, 1, store=st, SIM_VANILLA='1'); b = run(T, 0, SIM_VANILLA='1')
    check('SIM_VANILLA: the same frame', a.raw == b.raw)
    typed = run('OK 1 2 3 PLUS 4 5 DEL DEL LEFT LEFT 7', 1)
    check('typing, DEL and the cursor in Calculate: no step after the app has opened', not any(typed.steps[2:]), [len(x) for x in typed.steps])
    typed = run('OK FRAC 1 DOWN 2 RIGHT SQRT 3', 2)
    check('... in fractions and roots', not any(typed.steps[2:]), [len(x) for x in typed.steps])
    check('held: Off, SIM_VANILLA, Battery Saver: no step', not any(n(r) for r in (run('RIGHT:1500', 0), run('RIGHT:1500', 1, SIM_VANILLA='1'),
          run('RIGHT:1500', 0, files=saver(SI_MENUANIM=1)))))
    check('Battery Saver: no step', n(run(T, 0, files=saver(SI_MENUANIM=1))) == 0 and n(run(T, 0, files=saver(SI_MENUANIM=1, SI_POWERMODE=1))) > 20)

# --- hold ------------------------------------------------------------------------------------------------------
# (the simulator's clock: 5 ms to draw a frame, 9000 pixels a ms to the panel: near cgemu's in Light)
QUEST = 'CATALOG 5 1 SQUARE MUL DIV COS 9 8 EXE '
CELLS9 = '4 ' + ' '.join('%d EXE' % i for i in range(1, 10)) + ' '
HOLDS = [('a short list', '7 ', 'DOWN'), ('Catalog', '1 CATALOG UP OK ', 'DOWN'), ('the Question list', QUEST, 'DOWN'), ('HOME', '', 'RIGHT'),
         ('a form', '2 DOWN OK ', 'DOWN'), ('a table', CELLS9, 'UP')]
CLK = dict(SIM_DRAWMS='5', SIM_PUTPX='9000')
if want('hold'):
    reps = lambda r: [k for k in r.keys if k.startswith('(repeat')]
    held = lambda r: [(k, s) for k, s in zip(r.keys, r.steps) if k.startswith('(repeat') and s]
    late = lambda r: sum(l.startswith('LATE') for l in r.err.split('\n'))
    def both(j):
        return run(j[0], j[1], **dict(CLK, **j[2])), run(j[0], 0, **dict(CLK, **j[2]))
    long = par(both, [(p + k + ':2600', 1, {}) for _, p, k in HOLDS])
    for (what, p, k), (a, b) in zip(HOLDS, long):
        check('held, %s: the last frame is the one without' % what, a.rc == b.rc == 0 and a.raw == b.raw)
        check('held, %s: %d repeats, each when it is without, and %d of them glide' % (what, len(reps(b)), len(held(a))),
              reps(a) == reps(b) and len(reps(b)) > 40 and late(a) <= 2 and len(held(a)) >= (1 if what in ('a short list', 'a form') else 6), (late(a), len(reps(a)), len(held(a))))
    def even(r):
        """the rows on the way (not the first, where it still learns what a step costs, nor the last, which slows down)"""
        bad, n = [], 0
        for k, s in held(r)[2:-1]:
            d = [max(abs(x[1]), abs(x[2])) for x in s]
            t = [x[3] for x in s]
            dd, dt = [a - b for a, b in zip(d, d[1:])], [b - a for a, b in zip(t, t[1:])]
            n += 1
            if len(s) < 2 or d[-1] or max(dd) - min(dd) > 1 or max(dt) - min(dt) > 2: bad.append((k, s))
        return n, bad
    # (one row at a time in HOME: at the end of a row of icons it jumps)
    for what, i in (('Catalog', 1), ('the Question list', 2), ('HOME', 3)):
        n, bad = even(long[i][0])
        check('held, %s: even steps on %d rows, each ending on its row' % (what, n), n >= 8 and not bad, bad[:2])
    s = held(long[2][0])
    # (Question's topics end before the hold does: the quick repeats are read from a longer list, the search's)
    slow, fast = [len(x) for k, x in s if 600 < int(k.split()[1]) < 1200], [len(x) for k, x in held(run('CATALOG COS DOWN:2600', 1, **CLK)) if int(k.split()[1]) > 2520][:-1]
    # (HOME's last icon is Link since V200KINFIX and the hold gets there: only the late ones with a step still to come)
    before = lambda r: r.err[:r.err.rfind('ANIM hold')].count('\nLATE')
    # (at the end of a list nothing comes after: only there may the next repeat, which moves nothing, wait for the slowing down)
    check('held: no repeat late but at a list\'s end', late(long[1][0]) <= 2 and before(long[2][0]) == before(long[3][0]) == 0, [(late(a), before(a)) for a, b in long])
    # (V200TEAR: 50 ms are three refreshes of the panel; the fourth step was sent and never seen whole)
    check('held, the Question list: %d steps a row at 50 ms, %d at 30 ms' % (min(slow or [0]), min(fast or [0])), slow and fast and min(slow) >= 3 and min(fast) >= 2, (slow, fast))
    # let go anywhere between two repeats: no row more, and it slows down on its way to the row
    J = [(p + '%s:%d' % (k, ms), 1, {}) for _, p, k in HOLDS[2:4] for ms in range(850, 900, 6)]
    R1 = par(both, J)
    bad = [j[0] for j, (a, b) in zip(J, R1) if a.raw != b.raw or reps(a) != reps(b)]
    check('let go at any moment: the row it is without (%d)' % len(J), not bad, bad)
    def slows(r):
        s = held(r)[-1][1]
        d = [max(abs(x[1]), abs(x[2])) for x in s]
        dd = [a - b for a, b in zip(d, d[1:])]
        return d[-1] == 0 and s[-1][3] - s[0][3] <= 110 and dd[-1] <= max(dd) // 2
    got = [slows(a) for (a, b) in R1[:4]]
    check('... slowing down, on it in 110 ms', all(got), [held(a)[-1] for a, b in R1[:2]])
    a = run('7 DOWN:3000', 1, **CLK)
    s = held(a)[-1][1]
    d = [abs(x[2]) for x in s]
    check('the last row of a list: it slows down on its way there', len(d) >= 5 and d[-1] == 0 and d[0] - d[1] > 2 * (d[-3] - d[-2]), d)
    # every style, theme, Full Screen or not, slow and quick drawing: the last frame, the repeats, and all of the panel sent
    rnd = random.Random(23)
    PRE = [p for _, p, _ in HOLDS] + ['1 SETTINGS ', '3 ', '5 ', '6 ', '8 ', '9 ', 'EXP ', 'COS ', 'POW ', 'TAN ', '1 TOOLS ', 'CATALOG ', '5 XTT SQUARE EXE NEXTTAB ', '2 1 ']
    J = [(rnd.choice(PRE) + '%s:%d' % (rnd.choice(['DOWN', 'DOWN', 'UP', 'RIGHT', 'LEFT']), rnd.randrange(560, 2700)), rnd.randrange(1, 6),
          dict(SIM_THEME=rnd.choice(THEMES), SIM_FULL=rnd.choice(['1', None]), SIM_DRAWMS=rnd.choice('0 5 12 25'.split()), SIM_PUTPX=rnd.choice(['0', '4000', '9000']))) for _ in range(160)]
    R2 = par(both, J)
    bad = [j for j, (a, b) in zip(J, R2) if a.rc or b.rc or a.raw != b.raw or reps(a) != reps(b)]
    check('%d holds anywhere, any style and theme: the last frame and the repeats as without' % len(J), not bad and sum(len(held(a)) for a, b in R2) > 400, bad[:3])
    bad = [j for j, (a, b) in zip(J, R2) if 'FRAME MISSED' in a.err]
    n = sum(a.err.count(' done') for a, b in R2)
    check('... after the last step the panel shows the frame, every pixel (%d rows)' % n, n > 400 and not bad, bad[:3])
    a, b = both((QUEST + 'DOWN:2600', 1, dict(SIM_DRAWMS='45')))
    check('a screen slow to draw: no later than without (%d late)' % late(b), a.raw == b.raw and reps(a) == reps(b) and late(a) == late(b) > 5 and len(held(a)) < 8, (late(a), late(b), len(held(a))))
    R3 = par(both, [(p + k + ':1500', 1, dict(SIM_ANIMKEY=str(n))) for _, p, k in HOLDS for n in (1, 2, 3)])
    check('another key goes down on the way: the same frame', all(a.rc == 0 and a.raw == b.raw for a, b in R3))
    a = run(QUEST + 'PGDOWN:1500', 1, **CLK)
    check('a held page key: no step after the first press', len(reps(a)) > 5 and not held(a), held(a)[:1])

# --- saved -----------------------------------------------------------------------------------------------------
DISP = 'TAN DOWN DOWN DOWN DOWN OK '            # System > Display Settings
if want('saved'):
    r = run('RIGHT', 0, SIM_ANIMDEF='1')
    check('a new CG100+: Slide', len(r.steps[1]) > 0)
    st = tempfile.mkdtemp()
    run(DISP + 'OK DOWN OK IDLE', 0, store=st)
    if not os.path.exists(st + '/CG100P.CFG'): run('OK SETTINGS UP UP UP UP OK HOME IDLE', 0, store=st)
    v0, d0 = cfgfile(st)
    i = SI.index('SI_MENUANIM')
    # (V200HOMETILE: the files of before Selector Animation: their second part ends before it)
    for what, count, val, want_on in (('a file from before Menu Animations: Slide', i, 0, True), ('a saved Off stays Off', d0[5], 0, False),
                                      ('a saved On is Slide', d0[5], 1, True)):
        d = bytearray(second(d0, SI.index('SI_SELANIM') - 80)); d[5] = count; d[12 + i] = val
        for j in range(12 + count, 92): d[j] = 0
        s2 = tempfile.mkdtemp()
        open(s2 + '/CG100P.CFG', 'wb').write(resum(d))
        r = run('RIGHT', 0, store=s2, SIM_ANIMDEF='1')
        check(what, (len(r.steps[1]) > 0) == want_on, [len(x) for x in r.steps])
    # picking on the pages changes its own value and nothing else
    PICK = {'SI_OFFANIM': '4 DOWN OK OK'}
    def pick(what, keys, si, val, **env):
        s2 = tempfile.mkdtemp()
        open(s2 + '/CG100P.CFG', 'wb').write(d0)
        r = run(keys + ' BACK IDLE', 0, store=s2, **env)
        v, _ = cfgfile(s2)
        ch = {k: x for k, x in v.items() if x != v0[k] and k not in ('SI_WELCOME',)}
        check('%s: saved, and nothing else changes' % what, r.rc == 0 and ch == {si: val}, (ch, r.err[-200:]))
        return r
    rows = lambda r: [l.split(' ', 3)[3] for l in r.err.split('KEY ')[-1].split('\n') if l.startswith('TEXT ')]
    def down_to(name):
        """how many DOWNs from Display Settings' first row to name"""
        for n in range(20):
            r = run(DISP + 'DOWN ' * n + 'OK', 0)
            t = rows(r)
            if name + ':' in t or t[:1] == [name]: return n
        return -1
    na, no, ns = down_to('Opening Animations'), down_to('Power-off'), down_to('Start-up Animation')
    check('Display Settings has the pages', min(na, no, ns) > 0, (na, no, ns))
    pick('Opening Animations: Zoom', DISP + 'DOWN ' * na + 'OK DOWN DOWN DOWN OK', 'SI_MENUANIM', 3)
    pick('Power-off, Style: Your Screen', DISP + 'DOWN ' * no + 'OK OK DOWN OK OK', 'SI_OFFANIM', 3)
    pick('Power-off, Effect: Fade', DISP + 'DOWN ' * no + 'OK DOWN OK DOWN OK OK', 'SI_OFFFX', 1)
    pick('Start-up Animation: Fade', DISP + 'DOWN ' * ns + 'OK DOWN DOWN OK', 'SI_STARTANIM', 2)
    r = run(DISP + 'DOWN ' * no + 'OK OK', 0)
    check('Style without a User Name: no Name, no empty row', rows(r)[-5:] == ['CG100+', 'Your Screen', 'Your Own File', 'Casio', 'Off'], rows(r))
    r = run(DISP + 'DOWN ' * no + 'OK OK', 0, files=owner())
    check('... with one: Name', rows(r)[-5:] == ['CG100+', 'Your Screen', 'Name', 'Your Own File', 'Casio'], rows(r))
    r = run(DISP + 'DOWN ' * no + 'OK DOWN OK', 0, SIM_OFFSTYLE='5')
    check('Effect: CRT and Fade; a style from before reads CG100+', rows(r)[-2:] == ['CRT', 'Fade'] and 'CG100+' in rows(r), rows(r))
    r = run(DISP + 'DOWN ' * na, 0)
    check('both Off: no Animation Speed row', 'Animation Speed' not in rows(r) and 'Opening Animations' in rows(r), rows(r))
    r = run(DISP + 'DOWN ' * (na + 2), 1)
    check('... on: the row', 'Animation Speed' in rows(r), rows(r))
    r = run('TAN DOWN DOWN DOWN DOWN OK', 0, SIM_VANILLA='1')
    check('SIM_VANILLA: none of it', not any('nimation' in x or 'Power-off' == x for x in rows(r)), rows(r))

# --- a file of one's own (off, files, hook)
TMP = tempfile.mkdtemp()


def gif(path, w=120, h=80, n=12, ms=50):
    from PIL import Image, ImageDraw
    fr = []
    for i in range(n):
        im = Image.new('RGB', (w, h), (0, 0, 30)); d = ImageDraw.Draw(im)
        d.ellipse((w // 2 - 3 * i - 3, h // 2 - 3 * i - 3, w // 2 + 3 * i + 3, h // 2 + 3 * i + 3), fill=(250, 140 + 5 * i, 40))
        fr.append(im)
    fr[0].save(path, save_all=True, append_images=fr[1:], duration=ms)
    return fr


def mk(*a):
    return subprocess.run([sys.executable, HERE + '/../tools/mkanim.py', *a], capture_output=True, text=True, cwd=TMP)


if want('files') or want('hook') or want('emu') or want('off'):
    pics = gif(TMP + '/a.gif')
    p1, p2 = mk('a.gif', 'POWEROFF.CGA'), mk('a.gif', 'STARTUP.CGA')
    OWN = open(TMP + '/POWEROFF.CGA', 'rb').read() if p1.returncode == 0 else b''
    MY = {'My files/POWEROFF.CGA': OWN, 'My files/STARTUP.CGA': OWN}
    from PIL import Image
    im = Image.new('RGB', (396, 224))
    im.putdata([(int(127 + 120 * math.sin(x / 61 + y / 90)), int(127 + 120 * math.sin(y / 37 + 1)), int(127 + 120 * math.cos((x - y) / 80))) for y in range(224) for x in range(396)])
    im.save(TMP + '/photo.png')
    os.mkdir(TMP + '/ph')
    subprocess.run([sys.executable, HERE + '/../tools/mkanim.py', TMP + '/photo.png', TMP + '/ph/POWEROFF.CGA'], check=True, stdout=subprocess.DEVNULL)
    PHOTO = open(TMP + '/ph/POWEROFF.CGA', 'rb').read()
# --- off -------------------------------------------------------------------------------------------------------
OFFK = 'OK 1 PLUS 2 SHIFT AC'
CUR = 60                    # pixels the cursor may differ in


# V210OFF: Sayer, 27 Dec: CG100+ with CRT "is the only good one" and Fade "is fine": both to the pixel as they were in 2.0.0 (sha1 of
# every frame, made with the build before the change)
AS_IT_WAS = {(1, 0, 'Light', None): '50 a826ce5ee161f2bc',
             (1, 1, 'Light', None): '28 53184cf3e06e9070'}      # (without a name: its letters are the image's own)


def sha(fr):
    import hashlib
    h = hashlib.sha1()
    for w, b in fr:
        if w.startswith('off-'): h.update(px(b))
    return '%d %s' % (len([1 for w, _ in fr if w.startswith('off-')]), h.hexdigest()[:16])


def light(p):
    return sum(p[::53]) / (len(p[::53]) * 255)


def rows_of(p):
    """each row's light"""
    return [sum(p[y * 1188:(y + 1) * 1188]) / 1188 for y in range(224)]


def named(name, th='Amber', org='', fx=0):
    return [px(b) for w, b in frames('SHIFT AC', th, 6, fx, files=owner(name, org))[0] if w.startswith('off-')]


def ink(p, test, y0=0, y1=224):
    """the columns with such a pixel"""
    return [x for x in range(396) if any(test(*p[(y * 396 + x) * 3:(y * 396 + x) * 3 + 3]) for y in range(y0, y1))]


WHITE = lambda r, g, b: min(r, g, b) > 150
TINT = {'Amber': (255, 165, 16), 'OLED': (0, 206, 255), 'Light': (0, 117, 255), 'Femboy Dark': (255, 52, 156)}
if want('off'):
    pairs = [(s, f) for s in (1, 3, 6, 7) for f in range(2)]
    own = {}
    def offs(job):
        style, fx, th = job
        return job, frames(OFFK, th, style, fx, files=MY if style == 7 else None)[0]
    for th in ('Amber', 'Femboy Dark', 'Light', 'OLED'):
        rs = par(offs, [(s, f, th) for s, f in pairs])
        bad = []
        for j, fr in rs:
            anim = [px(b) for w, b in fr if w.startswith('off-')]
            own[j] = anim
            if len(anim) < 10 or anim[-1] != BLACK or len({hash(a) for a in anim}) < 8: bad.append(j)
        check('%s: %d pairs of style and effect move and end in black' % (th, len(pairs)), not bad, bad)
        if th == 'Amber':
            first = {j[0]: px(fr[0][1]) for j, fr in rs}
            check('four styles, four different pictures', len(set(first.values())) == 4)
            n = {j: len(own[j]) * 16 for j, _ in rs if j[0] != 7}
            check('none longer than CG100+ with CRT (%d ms; the most %d)' % (n[(1, 0, th)], max(n.values())), max(n.values()) <= n[(1, 0, th)], n)
            check('Your Screen is the quickest', max(v for k, v in n.items() if k[0] == 3) < n[(1, 0, th)], n)
        # the beam: every picture's is the theme's colour, CG100+'s own is red, and all end the same way
        c = TINT[th]
        for s in (3, 6, 7):
            a, ref = own[(s, 0, th)], own[(1, 0, th)]
            line = a[-26]
            # (the line's glow, two rows above its core)
            q = line[(108 * 396 + 198) * 3:(108 * 396 + 198) * 3 + 3]
            top = max(q) or 1
            check('%s, %s with CRT: the line is in the theme\'s colour' % (th, OFF_STYLES[s]), max(q) > 40 and all(abs(q[i] * 255 // top - c[i]) < 48 for i in range(3)), (tuple(q), c))
            lit = lambda p: [x for x in range(396) if max(p[(112 * 396 + x) * 3:(112 * 396 + x) * 3 + 3]) > 200]
            check('... and closes as CG100+\'s does, picture by picture', all(abs(len(lit(a[-k])) - len(lit(ref[-k]))) <= 2 for k in range(20, 29)),
                  [(len(lit(a[-k])), len(lit(ref[-k]))) for k in range(20, 29)])
    for (s, f, th, nm), was in AS_IT_WAS.items():
        now = sha(frames(OFFK, th, s, f, files=owner(nm) if nm else None)[0])
        check('CG100+ with %s, %s%s: every frame as in 2.0.0' % (EFFECTS[f], th, ', a name' if nm else ''), now == was, now)
    # a light page: it must not flash, and never go through white again
    l = [light(p) for p in own[(3, 0, 'Light')]]
    check('Light, Your Screen: never brighter than the screen was, darker with each picture', all(b <= a + .004 for a, b in zip(l, l[1:12])), [round(x, 3) for x in l[:14]])
    # a dark one gets brighter for its size
    moves = lambda fr: fr[next(i for i in range(len(fr)) if fr[i] != fr[0]):]       # (from the first picture that moved)
    band = [max(rows_of(p)) for p in moves(own[(3, 0, 'Amber')])]
    check('Amber, Your Screen: its rows get brighter as they close', max(band[3:8]) > 1.5 * band[0], [round(x) for x in band[:14]])
    # its ends are soft: from dark to its light over some rows, not at once
    for th in ('Amber', 'Light', 'Femboy Dark', 'OLED'):
        worst = 0
        for p in moves(own[(3, 0, th)])[2:7]:
            r = rows_of(p)
            y = next(i for i in range(224) if r[i] > .02 * max(r))
            worst = max(worst, max(r[y:y + 3]) / max(r))
        check('%s, Your Screen: no hard line at its upper end (%.2f of its light in the first rows)' % (th, worst), worst < .5)
    # a photo: more colours than there is a list for
    photo = [px(b) for w, b in frames(OFFK, 'Amber', 7, 0, files={'My files/POWEROFF.CGA': PHOTO})[0] if w.startswith('off-')]
    q = moves(photo)
    check('a photo closes as the others: %d pictures, then the same line and dot' % len(q), photo[-1] == BLACK and q[-26:] == own[(7, 0, 'Amber')][-26:], len(q))
    edge = [max(abs(a - b) for a, b in zip(r, r[1:])) / max(r) for r in map(rows_of, q[2:6])]
    check('... its ends are soft too: %.2f of its light from a row to the next' % max(edge), max(edge) < .35, edge)
    fr = [(w, b) for w, b in offs((3, 1, 'OLED'))[1]]
    l = [sum(px(b)[::50]) for w, b in fr if w.startswith('off-')]
    check('Fade never gets brighter again', all(b <= a * 1.02 for a, b in zip(l, l[1:])), l)
    # dark themes: grey stays grey, brown brown: green never leads by more than a step of the panel
    worst = max((g - max(r, b) for p in own[(3, 1, 'Amber')] for r, g, b in zip(*[iter(p[:396 * 3 * 80:1])] * 3)), default=0)
    check('Fade in Amber: no green tint in its dark sky (%d)' % worst, worst <= 8, worst)
    LOGO = own[(1, 0, 'Amber')]
    for what, usr in (('without a name', bytes(40)), ('a name of spaces', b'   '.ljust(40, b'\0'))):
        check('Name %s: CG100+\'s own, every picture' % what, [px(b) for w, b in frames(OFFK, 'Amber', 6, 0, files={'CG100P.USR': usr})[0] if w.startswith('off-')] == LOGO)
    # settings saved with what is gone (V210OFF): the good one instead
    for s, f in ((4, 0), (5, 0), (1, 2), (1, 3), (1, 4), (1, 5), (4, 5)):
        r = [px(b) for w, b in frames(OFFK, 'Amber', s, f)[0] if w.startswith('off-')]
        check('a style %d and effect %d from before: CG100+ with CRT' % (s, f), r == LOGO, len(r))
    # ... and read from a settings file as 2.0.0 wrote it: the page says what is shown, one more start and it is still so
    def oldfile(job):
        s, f = job
        st = tempfile.mkdtemp()
        for n, b in saver(SI_POWERMODE=1, SI_OFFANIM=s, SI_OFFFX=f).items(): open(st + '/' + n, 'wb').write(b)
        said = []
        for k in ('TAN DOWN DOWN DOWN DOWN OK DOWN DOWN DOWN OK', 'TAN DOWN DOWN DOWN DOWN OK DOWN DOWN DOWN OK DOWN OK'):
            t = [l.split(' ', 3)[3] for l in run(k, 0, store=st).err.split('KEY ')[-1].split('\n') if l.startswith('TEXT ') and l.count(' ') > 2]
            said.append(t)
        shutil.rmtree(st)
        return said
    old = [(s, f) for s in (1, 3, 4, 5) for f in range(6)]
    for (s, f), (page, lst) in zip(old, par(oldfile, old)):
        want_s, want_f = 'Your Screen' if s == 3 else 'CG100+', 'Fade' if f == 1 else 'CRT'
        said = [page[page.index(x) + 1] if x in page[:-1] else None for x in ('Style', 'Effect')]
        check('a settings file with style %d and effect %d: %s, %s' % (s, f, want_s, want_f), said == [want_s, want_f] and not {'Shutter', 'Dissolve', 'Glitch', 'Rings', ''} & set(lst), (page, lst))
    f = frames(OFFK, 'Amber', 2, 0)[0]
    check('Casio: none of ours', not [w for w, _ in f if w in ('off-crt', 'off-still')], [w for w, _ in f])
    f = frames(OFFK, 'Amber', 0, 0)[0]
    check('Off: black at once', len([w for w, _ in f if w.startswith('off-')]) == 1 and px([b for w, b in f if w == 'off-black'][0]) == BLACK, [w for w, _ in f])

    def back(job):
        s, f = job
        a = run(OFFK + ' !ON 7 EXE', 0, 'Amber', SIM_OFFSTYLE=str(s), SIM_OFFFX=str(f), SIM_BOOTLOG='1', files=dict(MY, **owner()))
        b = run('OK 1 PLUS 2 7 EXE', 0, 'Amber')
        return 'OFF cancelled' in a.err and a.rc == 0 and a.raw == b.raw
    ok = par(back, pairs)
    check('ON during each: the calculation as it was, and typing goes on', all(ok), [p for p, o in zip(pairs, ok) if not o])
    # names
    amber = lambda r, g, b: r > 180 and b < 60
    for nm, org in (('Bartholomew Wolfe-X', 'Sixth Form College 1'), ('WMWMWMWM MWMWMW', ''), ('iiiiiiiiiiiiiiiiiii', ''), ('Æsa WWWWWWWWWWW', 'WWWWWWWWWWWWWWWWWWW'), ('Zoë Müller', '')):
        p = named(nm, org=org)[0]
        col = ink(p, lambda r, g, b: WHITE(r, g, b) or amber(r, g, b))
        check('Name "%s": it fits, a margin each side (%s to %s)' % (nm, min(col or [0]), max(col or [0])), col and min(col) >= 20 and max(col) <= 376)
    p = named('A')[0]
    check('one letter: the big one alone, in the middle', not ink(p, WHITE) and abs(sum(ink(p, amber)[i] for i in (0, -1)) / 2 - 197.5) <= 2, ink(p, amber)[:3])
    p, q = named('Élodie')[0], named('Elodie')[0]
    top = lambda p: min(y for y in range(224) if ink(p, amber, y, y + 1))
    check('an accent on the big letter: above where the letter begins (Casio\'s capitals are lower under one)', top(p) < top(q) and top(p) > 40, (top(p), top(q)))
    check('... and in the name', len({hash(named(n)[0]) for n in ('Zoe', 'Zoë', 'Zoé', 'Zoè', 'Zoê')}) == 5)
    p = named('12345')[0]
    check('a name of digits: the first one big', ink(p, amber) and ink(p, WHITE))
    p = named('*** !')[0]
    check('a name of signs: itself in the glow, no big letter', ink(p, WHITE) and not ink(p, amber, 0, 60) and abs((ink(p, WHITE)[0] + ink(p, WHITE)[-1]) / 2 - 197.5) <= 6)
    p, q = named('WWWMWWW WWWMWWWWMWW')[0], named('WWWMWWW')[0]
    check('the longest name in Casio\'s letters is whole, smaller', ink(p, WHITE)[-1] - ink(p, WHITE)[0] > 1.5 * (ink(q, WHITE)[-1] - ink(q, WHITE)[0]) and ink(p, amber))
    check('a second line is drawn too, greyer', named('Alex', org='School')[0] != named('Alex')[0])
    p = named('Alex Morgan', th='OLED')
    reds = [max(x[::3]) for x in p]     # (OLED's colour has none: what is white)
    check('Name: it takes the theme\'s colour as it closes, then glows white', reds[15] < 200 <= reds[0] and reds[19] > 240 and p[-1] == BLACK, reds[:24])

    # old settings files: one value from before must not cost the others (it did: the whole file was refused)
    def oldfile(j):
        s, f = j
        st = tempfile.mkdtemp()
        r = run('OK SETTINGS DOWN UP HOME IDLE', 0, store=st, files=saver(SI_POWERMODE=1, SI_OFFANIM=s, SI_OFFFX=f, SI_MENUANIM=3))
        r = run('SHIFT AC', 0, 'Amber', store=st, SIM_FRAMEDIR=st)
        c, _ = cfgfile(st)
        shutil.rmtree(st, True)
        return c['SI_MENUANIM'] == 3, (c['SI_OFFANIM'], c['SI_OFFFX'])
    J = [(s, f) for s in range(1, 8) for f in range(6)]
    R9 = par(oldfile, J)
    check('%d old settings files: the other settings stay' % len(J), all(a for a, _ in R9), [j for j, r in zip(J, R9) if not r[0]])

# --- start -----------------------------------------------------------------------------------------------------
if want('start'):
    for th in ('Amber', 'Light'):
        for s in range(1, 4):
            f, r = frames('IDLE RIGHT', th, 1, 0, s, SIM_POWERON='1')
            a = [px(b) for w, b in f if w == 'start-anim']
            k, _ = frames('IDLE RIGHT', th, 1, 0, 0, SIM_POWERON='1')
            check('%s, %s: out of black, %d ms, moving' % (STARTS[s], th, 16 * len(a)), 10 < len(a) and 16 * len(a) < (900 if s == 1 else 400) and a[0] == BLACK and len({hash(x) for x in a}) > 8, len(a))
            if s != 2:      # (V210OFF: the tube backwards: a dot, a line, then the picture opens from the middle)
                lit = [[y for y, v in enumerate(rows_of(x)) if v > 1] for x in a]
                high = [y[-1] - y[0] + 1 if y else 0 for y in lit]
                check('... a tube coming on: never smaller again, from the middle (%s)' % high[:24:3], all(b >= q for q, b in zip(high[12:22], high[13:]))
                      and 0 < high[4] < 80 and high[12] < 50 and high[22] > 100 and all(abs(y[0] + y[-1] - 223) < 30 for y in lit[2:22] if y), high)
                core = lambda p: sum(max(p[(112 * 396 + x) * 3:(112 * 396 + x) * 3 + 3]) > 200 for x in range(396))
                n = [core(x) for x in a[5:16]]
                check('... its line grows from the dot to the panel\'s width', n[0] < 20 and n[-1] == 396 and all(q < b or b == 396 for q, b in zip(n, n[1:])), n)
            check('... and HOME as it is without', r.raw == frames('IDLE RIGHT', th, 1, 0, 0, SIM_POWERON='1')[1].raw)
    a = [px(b) for w, b in frames('IDLE RIGHT', 'Amber', 1, 0, 1, SIM_POWERON='1')[0] if w == 'start-anim']
    logo = px(frames('SHIFT AC', 'Amber', 1, 0)[0][0][1])
    check('CG100+: the mark stands as it is at the off, some 200 ms', 10 <= sum(x == logo for x in a) <= 14, sum(x == logo for x in a))
    f, r = frames('IDLE RIGHT', 'Amber', 1, 0, 0, SIM_POWERON='1')
    check('None (as it starts): none', not [w for w, _ in f if w == 'start-anim'])
    f, r = frames('IDLE RIGHT', 'Amber', 1, 0, 1)
    check('CG100+ opened from the OS: none', not [w for w, _ in f if w == 'start-anim'])
    f, r = frames('RIGHT', 'Amber', 1, 0, 1, SIM_POWERON='1')
    check('a key at once: none of it, and the key is HOME\'s', 'START cancelled at 0 ms' in r.err and r.raw == run('RIGHT', 0, 'Amber').raw)
    f, r = frames('OK 1 SHIFT AC ON', 'Amber', 1, 0, 3)
    check('ON after an off: it plays, then the screen', len([1 for w, _ in f if w == 'start-anim']) > 10 and r.raw == run('OK 1 SHIFT AC ON', 0, 'Amber').raw)
    f, r = frames('IDLE RIGHT', 'Amber', 1, 0, 1, SIM_POWERON='1', files=saver())
    check('Battery Saver: none', not [w for w, _ in f if w == 'start-anim'])
    f, r = frames('IDLE RIGHT', 'Amber', 1, 0, 1, SIM_POWERON='1', SIM_VANILLA='1')
    check('SIM_VANILLA: none', not [w for w, _ in f if w == 'start-anim'])

# --- files -----------------------------------------------------------------------------------------------------
if want('files'):
    check('mkanim.py: a GIF', p1.returncode == p2.returncode == 0 and OWN[:4] == b'CGAN', p1.stderr)
    f, r = frames(OFFK, 'Amber', 7, 0, files=MY)
    a = [px(b) for w, b in f if w.startswith('off-')]
    im = pics[-1]
    at = lambda b, x, y: tuple(b[(y * 396 + x) * 3:(y * 396 + x) * 3 + 3])
    big = 600 // 16 - 1                 # (its twelfth and last)
    c = im.getpixel((60, 40))
    check('off: its frames in the middle, then CRT to black', all(abs(p - q) <= 8 for p, q in zip(at(a[big], 198, 112), c)) and at(a[big], 100, 112) == (0, 0, 0)
          and a[-1] == BLACK and len({hash(x) for x in a}) > 20, (at(a[big], 198, 112), c))
    f, r = frames('IDLE RIGHT', 'Amber', 1, 0, 4, files=MY, SIM_POWERON='1')
    check('start: its frames, then HOME', len({hash(b) for w, b in f if w == 'start-anim'}) > 10 and r.raw == run('RIGHT', 0, 'Amber').raw)
    a, b = (px(frames(OFFK, 'Amber', 7, 0, files={n: OWN})[0][-8][1]) for n in ('My files/POWEROFF.CGA', 'POWEROFF.CGA'))
    check('beside the My files folder: found too', a == b)
    os.mkdir(TMP + '/d')
    for i, q in enumerate(pics): q.save(TMP + '/d/%02d.png' % i)
    q = mk('d', 'POWEROFF.CGA', '--fps', '20')
    check('mkanim.py: a folder of PNGs gives the same', q.returncode == 0 and open(TMP + '/POWEROFF.CGA', 'rb').read()[20:] == OWN[20:], q.stderr)
    pics[-1].resize((1200, 600)).save(TMP + '/big.png')
    q = mk('big.png', 'POWEROFF.CGA')
    d = open(TMP + '/POWEROFF.CGA', 'rb').read()
    check('mkanim.py: a picture too big for the screen is made to fit', q.returncode == 0 and struct.unpack('>HH', d[6:10]) == (396, 198), q.stderr)
    gif(TMP + '/long.gif', n=60, ms=100)
    q = mk('long.gif', 'POWEROFF.CGA')
    d = open(TMP + '/POWEROFF.CGA', 'rb').read()
    fr, per = struct.unpack('>HH', d[10:14])
    check('mkanim.py: 6 seconds: the first 2, and it says so', fr * per <= 2000 and 'first 2 seconds' in q.stdout, (fr, per, q.stdout))
    from PIL import Image
    rnd = random.Random(5)
    for i in range(6): Image.frombytes('RGB', (396, 224), rnd.randbytes(396 * 224 * 3)).save(TMP + '/d/%02d.png' % i)
    os.system('rm -f %s/d/0[6-9].png %s/d/1*.png' % (TMP, TMP))
    q = mk('d', 'POWEROFF.CGA')
    check('mkanim.py: too big: says what to do', q.returncode != 0 and '400 KB' in q.stderr, q.stderr)
    # broken files: refused where it is chosen, and CG100+'s own plays
    rnd = random.Random(2)
    bad = [b'', b'C', OWN[:19], OWN[:20], OWN[:-1], OWN + b'x', b'JUNK' + OWN[4:], OWN[:4] + b'\x09' + OWN[5:]]
    for i in range(6, 20): bad.append(OWN[:i] + b'\xff' + OWN[i + 1:])
    while len(bad) < 300:
        d = bytearray(OWN)
        k = rnd.randrange(3)
        if k == 0: d = d[:rnd.randrange(len(d))]
        elif k == 1: d[20 + rnd.randrange(8)] = rnd.randrange(256)
        else:
            for _ in range(rnd.randrange(1, 40)): d[rnd.randrange(20, len(d))] = rnd.randrange(256)
        bad.append(bytes(d))

    def broken(d):
        a = run(OFFK + ' ON 7 EXE', 0, 'Amber', files={'My files/POWEROFF.CGA': d, 'My files/STARTUP.CGA': d}, SIM_OFFSTYLE='7', SIM_STARTANIM='4', SIM_BOOTLOG='1')
        return a.rc, a.raw
    good = run('OK 1 PLUS 2 7 EXE', 0, 'Amber').raw
    rs = par(broken, bad)
    check('%d broken files: off and on again, and the calculation goes on' % len(bad), all(r == (0, good) for r in rs), [i for i, r in enumerate(rs) if r != (0, good)][:10])
    ours = [b for _, b in frames(OFFK, 'Amber', 1, 0)[0]]
    ok = par(lambda d: [b for _, b in frames(OFFK, 'Amber', 7, 0, files={'My files/POWEROFF.CGA': d})[0]] == ours, bad[:8])
    check('a cut or wrong file: CG100+\'s own power-off, every frame', all(ok), ok)
    for n in range(1, 14):
        t = [l.split(' ', 3)[3] for l in run(DISP + 'DOWN ' * n + 'OK', 0).err.split('KEY ')[-1].split('\n') if l.startswith('TEXT ')]
        if t[0] == 'Power-off': break

    def choose(d):
        return run(DISP + 'DOWN ' * n + 'OK OK UP UP UP OK', 0, files={'My files/POWEROFF.CGA': d} if d is not None else {}).err.split('KEY ')[-1]
    for what, d, says in (('none there', None, 'Copy your animation'), ('cut short', OWN[:-5], 'File damaged'), ('500 KB', OWN + bytes(500000), 'File too big'),
                          ('3 seconds', OWN[:12] + struct.pack('>H', 250) + OWN[14:], 'Longer than 2 seconds')):
        t = choose(d)
        check('Your Own chosen, %s: "%s"' % (what, says), says in t, t[-300:])

# --- hook ------------------------------------------------------------------------------------------------------
if want('hook'):
    HK = TMP + '/hk'
    p = subprocess.run(['cc', '-O2', '-Wall', '-Wno-unused-function', '-o', HK, 'v1pwrhook.c', '../src/fxdraw.c'], capture_output=True, text=True)
    check('the payload builds here (HOOK_HOST)', p.returncode == 0, p.stderr[-300:])
    LEN = int(re.search(r'offhook_len = (\d+)', open(SRC + 'offhook_bin.c').read()).group(1))
    LOOK = int(re.search(r'offhook_look = (\d+)', open(SRC + 'offhook_bin.c').read()).group(1))
    NEED = int(re.search(r'offhook_need = (\d+)', open(SRC + 'offhook_bin.c').read()).group(1))

    def p565(b):
        d = px(b)
        return b''.join(struct.pack('<H', (d[k] >> 3) << 11 | (d[k + 1] >> 2) << 5 | d[k + 2] >> 3) for k in range(0, len(d), 3))

    def hook(job):
        th, style, fx, files = job
        d = tempfile.mkdtemp(dir=TMP)
        os.mkdir(d + '/f')
        r = run('OK 1 PAUSE=3000 SHIFT AC', 0, th, store=d, files=dict(owner() if style == 6 else {}, **(files or {})), SIM_OSHOOK='3', SIM_OFFSTYLE=str(style),
                SIM_OFFFX=str(fx), SIM_FRAMEDIR=d + '/f')
        if not os.path.exists(d + '/CUHOOKS.BIN'): return None
        b = open(d + '/CUHOOKS.BIN', 'rb').read()
        off, size, _, _, s = struct.unpack('>5I', b[20:40])
        h = 0x811C9DC5
        for x in b[off:off + size]: h = (h ^ x) * 0x01000193 & 0xffffffff
        mode, = struct.unpack('>I', b[off + 8:off + 12])
        open(d + '/st', 'wb').write(b[off + LEN:off + size])
        fr = [x for x in sorted(glob.glob(d + '/f/*off-*.ppm'))]
        fr = [open(x, 'rb').read() for x in fr]
        look = b[off + LOOK:off + LOOK + 24]
        a = [HK, hex(mode), '100', '0', d + '/out', d + '/st' if size > LEN else '']
        if style == 3: open(d + '/scr', 'wb').write(p565(fr[0])); a.append(d + '/scr')
        q = subprocess.run(a, capture_output=True, text=True, env=dict(os.environ, HOOK_LOOK=look.hex()))
        raw, n = open(d + '/out', 'rb').read(), 396 * 224 * 2 + 4
        H = [(struct.unpack('<i', raw[i:i + 4])[0], raw[i + 4:i + n]) for i in range(0, len(raw), n)]
        return dict(look=look, sum=h == s and off + size == len(b), mode=mode, still=size - LEN, H=H, fr=fr, rc=q.returncode)
    jobs = [('Amber', 1, 1, None), ('Amber', 6, 0, None), ('Femboy Dark', 6, 0, None), ('Light', 6, 0, None), ('OLED', 6, 1, None), ('Amber', 6, 0, owner('Zoë Müller', 'School')),
            ('Amber', 7, 1, MY), ('Femboy Dark', 7, 0, MY), ('Amber', 3, 0, None), ('Light', 3, 0, None), ('Amber', 3, 1, None)]
    CRTS = int(re.search(r'CRT_STILL (\d+)', subprocess.run([HK], capture_output=True, text=True).stdout).group(1))
    for j, x in zip(jobs, par(hook, jobs)):
        name = '%s, %s, %s' % (OFF_STYLES[j[1]], EFFECTS[j[2]], j[0])
        if not x or x['rc'] or not x['H']:
            check(name, False, x and x['rc']); continue
        H = x['H']
        ok = x['sum'] and H[-1][1] == bytes(396 * 224 * 2) and len(H) > 10
        if j[1] != 3:
            fr = x['fr'][-len(H) + 1:]
            # (the picture and what the tube takes: all of it before the area's end)
            box = struct.unpack('<8h', x['look'][8:24]) if j[1] == 6 and not j[2] else (0,) * 8
            pixels = sum(max(0, box[i + 2] - box[i]) * max(0, box[i + 3] - box[i + 1]) for i in (0, 4))
            room = 0x28800 - NEED - x['still'] - 9 * 792 - CRTS - pixels * 4 - 128
            ok = ok and x['still'] > 0 and room >= 0
            same = [k for k in range(1, len(H)) if H[k][1] != p565(fr[k - 1])]
            check('%s: CG100+\'s picture and all its %d frames, black at the end (%d bytes, %d left of the area)' % (name, len(H), x['still'], room), ok and not same and
                  (j[1] == 7 or H[0][1] == p565(x['fr'][0])), (x['sum'], x['still'], len(H), len(x['fr']), room, same[:6]))
        else:
            check('%s: only drawn over what is there, black at the end' % name, ok and x['still'] == 0 and x['mode'] & 255 == 4, (x['mode'], len(H)))
    x = hook(('Amber', 1, 0, None))
    check('CG100+ with CRT (as it starts): the file as it was, no picture in it', x and x['mode'] & 255 == 1 and x['still'] == 0)
    st = tempfile.mkdtemp(dir=TMP)
    r1 = run('OK IDLE', 0, 'Amber', store=st, SIM_OSHOOK='3', SIM_OFFSTYLE='6', files=owner(), SIM_FILELOG='1')
    r2 = run('OK IDLE', 0, 'Amber', store=st, SIM_OSHOOK='3', SIM_OFFSTYLE='6', files=owner(), SIM_FILELOG='1')
    r3 = run('OK IDLE', 0, 'OLED', store=st, SIM_OSHOOK='3', SIM_OFFSTYLE='6', files=owner(), SIM_FILELOG='1')
    w = ['CUHOOKS' in r.err for r in (r1, r2, r3)]
    check('written once, not again at the next start, again in another theme', w == [True, False, True], w)

# --- nomem -----------------------------------------------------------------------------------------------------
# V210OFF: no memory: each allocation of 4 KB and more is refused once, alone and with all after it. It goes off and comes back all the same
if want('nomem'):
    open(TMP + '/nm.c', 'w').write(r'''
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
extern void *__libc_malloc(size_t), *__libc_calloc(size_t, size_t);
static int n, from = -1, upto, on;
static int no(size_t s)
{
    if(s < 4096) return 0;
    char const *e = on++ ? NULL : getenv("NM_FROM");
    if(e) sscanf(e, "%d:%d", &from, &upto);
    int i = n++;
    return from >= 0 && i >= from && i < upto;
}
void *malloc(size_t s) { return no(s) ? NULL : __libc_malloc(s); }
void *calloc(size_t a, size_t b) { return no(a * b) ? NULL : __libc_calloc(a, b); }
__attribute__((destructor)) static void end(void) { char b[40]; int k = snprintf(b, 40, "\nNM %d\n", n); if(write(2, b, k)) {} }
''')
    subprocess.run(['gcc', '-shared', '-fPIC', '-O1', '-o', TMP + '/nm.so', TMP + '/nm.c'], check=True)
    def short(keys, s, f, su, refuse=None, **env):
        r = run(keys, 0, 'Amber', files=owner(), SIM_OFFSTYLE=str(s), SIM_OFFFX=str(f), SIM_STARTANIM=str(su), SIM_BOOTLOG='1', LD_PRELOAD=TMP + '/nm.so', NM_FROM=refuse, **env)
        r.took = int((re.findall(r'^NM (\d+)', r.err, re.M) or [0])[-1])
        return r
    typed, homeraw = run('OK 1 PLUS 2 7 EXE', 0, 'Amber').raw, run('RIGHT', 0, 'Amber').raw
    for s, f in [(s, f) for s in (1, 3, 6) for f in (0, 1)]:
        a, b = short('OK 1 PLUS 2', s, f, 0).took, short('OK 1 PLUS 2 SHIFT AC ON 7 EXE', s, f, 0).took
        J = ['%d:%d' % (i, j) for i in range(a, b) for j in (i + 1, 9999)]
        bad = [(j, r.rc) for j, r in zip(J, par(lambda j: short('OK 1 PLUS 2 SHIFT AC ON 7 EXE', s, f, 0, j), J)) if r.rc or r.raw != typed]
        check('no memory at SHIFT AC, %s, %s: %d ways' % (OFF_STYLES[s], EFFECTS[f], len(J)), len(J) >= 8 and not bad, bad)
    for su in (1, 2, 3):
        J = ['%d:%d' % (i, j) for i in range(short('IDLE RIGHT', 1, 0, su, SIM_POWERON='1').took) for j in (i + 1, 9999)]
        bad = [(j, r.rc) for j, r in zip(J, par(lambda j: short('IDLE RIGHT', 1, 0, su, j, SIM_POWERON='1'), J)) if r.rc or r.raw != homeraw]
        check('no memory at ON, %s: %d ways' % (['', 'CG100+', 'Fade', 'CRT'][su], len(J)), len(J) >= 8 and not bad, bad)

# --- found -----------------------------------------------------------------------------------------------------
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
if want('found'):
    for q, name in (('ANIMATION', 'Opening Animations'), ('TRANSITION', 'Opening Animations'), ('EFFECT', 'Power-off'), ('MOTION', 'Opening Animations'), ('POWER OFF', 'Power-off'),
                    ('STARTUP', 'Start-up'), ('ANIMATION SPEED', 'Animation Speed')):
        r = run('CATALOG ' + ' '.join(LET[c] for c in q), 0)
        FOUND = r.err.split('KEY ')[-1]
        check('search "%s": %s' % (q.lower(), name), name in FOUND, (r.rc, FOUND[-300:]))

# --- emu -------------------------------------------------------------------------------------------------------
if want('emu'):
    import v200animemu as A
    lost = A.missing()
    if lost: check('emu: not ready', False, lost)
    else:
        from PIL import Image
        A.build()
        gaps = lambda t: [b - a for a, b in zip(t, t[1:])]
        def menus(s):
            st = A.installed('t_m%d' % s, dict(MENUANIM=s, THEME=19))
            return [A.anim(st, *x) for x in (([], '2'), (['7'], 'DOWN'), ([], 'RIGHT'))]
        for s, rs in zip(range(1, 6), par(menus, range(1, 6))):
            for (steps, ends, o), what, most in zip(rs, ('an app opened', 'a list\'s next row', 'HOME\'s next icon'), (33.4, 16.7, 16.7)):
                t = [x[1] for x in steps]
                g = gaps(t)
                check('emu: %s, %s: %d steps, %.1f ms apart at most (%.1f allowed)' % (STYLES[s], what, len(t), max(g or [0]), most), len(t) >= 3 and max(g) <= most, steps or o[-300:])

        # V200GLIDE: rows in a 3 s hold, animations On and Off, without and with giac's file
        T = lambda *k: [x for q in k for x in ('press=' + q, 'wait=900')]
        HK = [('a short list', T('7'), 'DOWN'), ('Catalog', T('1', 'CATALOG', 'UP', 'OK'), 'DOWN'),
              ('the Question list', [x for q in QUEST.split() for x in ('press=' + q, 'wait=1200')], 'DOWN'), ('HOME', [], 'RIGHT'),
              ('a form', T('2', 'DOWN', 'OK'), 'DOWN'), ('a table', T(*CELLS9.split()), 'UP')]
        BUILDS = [('', A.E.NORMAL, A.ELF), (', giac', A.E.GIAC, A.ELF)]     # (V200GIAC: the same build, giac's file in storage)
        def pace(j):
            (_, g3a, elf), (_, pre, k), on = j
            if not os.path.exists(g3a) or not os.path.exists(elf): return [], [], [], 'no ' + g3a
            f, s, o = A.hold(A.installed('t_h%d%s' % (on, 'g' if g3a == A.E.GIAC else ''), dict(MENUANIM=on, THEME=0), g3a), pre, k, 3000, elf)
            one = lambda t: [x for i, x in enumerate(t) if not i or x - t[i - 1] > 2]       # (a page of flash not yet mapped: the same call twice)
            f = one(f)
            # (3025: the key goes up at 3000, and the frame that was being drawn then is still sent)
            return [t for t in f if t <= 3025], [t for t in f if t > 3025], s, o[-200:]
        for bld in BUILDS:
            par(lambda on: pace((bld, HK[3], on)), (0, 1))
        J = [(b, h, on) for b in BUILDS for h in HK for on in (0, 1)]
        R4 = par(pace, J)
        for i in range(0, len(J), 2):
            (b0, _, _, e0), (b1, more, s, e1) = R4[i], R4[i + 1]
            check('emu%s: %s, held 3 s: %d frames, %d without animations; %d steps; none after it is let go' % (J[i][0][0], J[i][1][0], len(b1), len(b0), len(s)),
                  len(b0) > 20 and abs(len(b1) - len(b0)) <= max(1, .02 * len(b0)) and len(s) >= 5 and not more, (b1[-4:], more, e0, e1))

        TR = lambda o: [(float(a), int(b)) for a, b in re.findall(r'^T ([\d.]+) lit (\d) fnv \w+', ('\n' + o)[('\n' + o).rfind('\nt0\n'):], re.M)]
        SUM = ['press=1', 'wait=300', 'press=EXE', 'wait=8000', 'press=SHIFT', 'wait=400']
        # The two files saved meanwhile are the same size every time, but Casio's file system now and then writes 1 to 4 blocks of its own
        # records with them (5 ms each): one build is dark after 773 to 801 ms by what else is on the storage (v200aqamaths, measured on
        # main too: 780 to 804). So a time over the limit is taken again with one small file more there: slower code fails both
        put = []
        for n, b in dict(owner(), **{'POWEROFF.CGA': MY['My files/POWEROFF.CGA']}).items():
            open(TMP + '/' + n, 'wb').write(b); put.append((TMP + '/' + n, n))
        def longest(j): return 2300 if j[0] == 7 else 1250 if j[3] else 1000 if j[1] == 0 else 800      # (one's own file: its own time; an app's place to save)
        def off(j):
            s, f, th, keys = j
            for files in ((), ((A.__file__, 'X0.TXT'),)):
                st = A.installed('t_o%d%d%d%s' % (s, f, th, 'x' * len(files)), dict(OFFANIM=s, OFFFX=f, THEME=th), files=[*put, *files])
                go = SUM if not keys else [x for k in keys.split() if k != 'HOME' for x in ('press=' + k, 'wait=2500')] + SUM[-2:]
                t = TR(A.drv('load=' + st, *go, 'slice=1', 't0', 'down=AC', 'trace=1:2600'))
                if t and t[-1][0] <= longest(j): break
            return t
        # V210OFF: every style with both effects; and CRT over the screens that have the most in them. Of what moves no picture is late
        # (Your Screen's Fade was once, in 2.0.0, and is as it was)
        J = [(1, 0, 19, ''), (1, 0, 0, ''), (1, 1, 19, ''), (3, 0, 19, ''), (3, 0, 0, ''), (3, 0, 22, ''), (3, 1, 19, ''), (6, 0, 19, ''), (6, 0, 23, ''), (6, 1, 0, ''),
             (7, 0, 19, ''), (7, 1, 19, ''), (3, 0, 19, 'HOME'), (3, 0, 0, 'HOME'), (3, 0, 23, 'HOME'), (3, 0, 0, 'SETTINGS'), (3, 0, 23, 'CATALOG'), (3, 0, 0, '5 XTT EXE EXE')]
        for j, t in zip(J, par(off, J, 6)):
            g = gaps([x[0] for x in t[1:]])[1:-2]         # (then the black, and the light off)
            if j[0] == 7: g = g[-(34 if j[1] == 0 else 14):]     # (after the file's own)
            even = 33.4 if j[:2] == (3, 1) else 17.5
            check('emu: SHIFT AC, %s, %s, theme %d%s: the first picture after %.0f ms, dark after %.0f, %.0f ms apart at most' % (OFF_STYLES[j[0]], EFFECTS[j[1]], j[2],
                  ', on ' + j[3] if j[3] else '', t[0][0] if t else -1, t[-1][0] if t else -1, max(g or [0])),
                  t and t[0][0] <= 20 and t[-1][0] <= longest(j) and t[-1][1] == 0 and len(g) > 10 and max(g) <= even, (t[:3], t[-3:], g))
        # a photo has the most to draw (70 ms a frame): it stands until its closing can go through without a stop
        st = A.installed('t_photo', dict(OFFANIM=7, OFFFX=0, THEME=0), files=[(TMP + '/ph/POWEROFF.CGA', 'POWEROFF.CGA')])
        t = TR(A.drv('load=' + st, *SUM, 'slice=1', 't0', 'down=AC', 'trace=1:2600'))
        g = gaps([x[0] for x in t[1:]])[1:-2]
        check('emu: a photo: it stands for %.0f ms, then closes, %.0f ms apart at most' % (t[2][0] if len(t) > 2 else -1, max(g or [0])),
              len(g) > 30 and max(g) <= 17.5 and t[2][0] <= 800 and t[-1][1] == 0, (t[:3], g))
        def white(p):
            q = list(Image.open(p).convert('RGB').resize((60, 40)).getdata())
            return sum(min(a) > 235 for a in q) / len(q)
        def start(j):
            s, key = j
            st, tag = A.installed('t_s%d' % s, dict(STARTANIM=s, THEME=19)), 't_s%d%d' % (s, key)
            for f in glob.glob('%s/%s-*' % (A.WORK, tag)): os.remove(f)
            o = A.drv('load=' + st, *SUM, 'down=AC', 'wait=110', 'up=AC', 'wait=6000', 'slice=1', 'seqname=%s/%s' % (A.WORK, tag), 't0', 'down=ON', 'trace=4:25', 'up=ON',
                      *(['down=7', 'trace=4:60', 'up=7'] if key else []), 'trace=4:250')
            return TR(o), max([white(p) for p in glob.glob('%s/%s-*' % (A.WORK, tag))] or [1])
        J = [(1, 0), (2, 0), (3, 0), (1, 1), (3, 1)]
        for j, (t, w) in zip(J, par(start, J)):
            lit = [x[0] for x in t if x[1]] or [9999]
            # (with a key: after it only the 7 it typed and the cursor)
            check('emu: ON, %s%s: light after %.0f ms, the last change at %.0f, no white' % (['', 'CG100+', 'Fade', 'CRT'][j[0]], ', a key' if j[1] else '', lit[0], t[-1][0] if t else -1),
                  t and lit[0] <= 200 and w < .2 and (len([x for x in t if x[0] > 260]) <= 8 if j[1] else t[-1][0] <= 1000), (t[:3], t[-3:], w))
shutil.rmtree(TMP, True)
print('passed %d of %d' % (passed, total))
