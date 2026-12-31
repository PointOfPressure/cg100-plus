#!/usr/bin/env python3
"""v200animalltest: every change of the screen that a key makes moves, in every app (V200ANIMALL, docs/reports/REPORT-v200animall.md).

    tests/v200animalltest.py [part ...]     ways styles still walk      (-v: every jump the walk found, also the allowed ones)

walk plays the routes of crashhunt_routes.txt (they reach nearly all of the code) with animations on. The simulator writes JUMP for a
frame that changed the panel at once, without a step. One that is more than a line of text is a fault, unless it is in ALLOWED: a
screen that jumps on purpose goes there, with its reason. A new app needs nothing but its routes."""
import collections, os, subprocess, sys, tempfile
import scratch
from v200animlib import run, par, SIM, HERE, STYLES
os.chdir(HERE)
argv = [a for a in sys.argv[1:] if a != '-v']
VERBOSE = '-v' in sys.argv
passed = total = 0
ROWS = 60               # menuanim.c's own: what changes fewer rows is a field's new value, a mark, a cursor


def want(p): return not argv or p in argv


def check(name, ok, what=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok:
        print('FAIL %s: %s' % (name, str(what)[:700]))


APPS = ['HOME, questions', 'Calculate', 'Equation', 'Distribution', 'Statistics', 'Graph & Table', 'Inequality', 'Recursion', 'Conic Graphs', '3D Graph',
        'Dynamic Graph', 'Spreadsheet', 'Database', 'Python', 'Base-N', 'Financial', 'Geometry', 'Prob Sim', 'Memory', 'System']      # os_cur_app + 1
MOVES = 'UP DOWN LEFT RIGHT PGUP PGDOWN OK EXE BACK NEXTTAB PREVTAB'.split()
NOT_TYPING = 'OK EXE BACK HOME TOOLS CATALOG VARIABLE FORMAT SETTINGS NEXTTAB PREVTAB PGUP PGDOWN'.split()
J = collections.namedtuple('J', 'x0 y0 x1 y1 rows pixels app held typed graph once')
F = collections.namedtuple('F', 'key before last_shift texts jump anims path pic')

# what may change at once, and why
ALLOWED = [
    ('the first frame', 'the simulator starts in an app: there is no screen before it', lambda f: not f.key),
    ('typing', 'letters and digits: the text must be there with the key, also the list a search finds with each letter',
     lambda f: (f.jump.typed and f.key not in NOT_TYPING) or (f.texts and f.texts[0].startswith(('Search', 'Question')))),
    ('a held key', 'a repeat comes before a step could end (V200GLIDE moves the selector and lists, nothing else)', lambda f: f.jump.held),
    ('a list\'s other end', 'the new page, whole, at once: a mix melted one row\'s icon into another\'s (v200hometiletest)', lambda f: f.jump.once and f.key in MOVES),
    ('graph windows', 'zoom, trace and scroll move the picture themselves, as Casio has it', lambda f: f.jump.graph),
    ('HOME\'s shortcut', 'the app comes at once, with its own slide: not its tile first', lambda f: f.jump.app < 0 and f.key not in MOVES and (not f.texts or ' ' not in f.path)),     # (some languages write names on tiles)
    ('off and on', 'the off and start animations are others (v200animtest)', lambda f: f.key == 'ON' or f.key.startswith('PAUSE=') or (f.key == 'AC' and f.last_shift)),
    ('Geometry\'s drawing', 'the tool\'s own picture under the pointer', lambda f: f.jump.app == 15 and f.key in ('ALPHA', 'AC')),
    ('by itself', 'Prob Sim once it runs, and what a script prints in the shell after the tab came', lambda f: f.jump.app in (12, 16) and f.key == 'NEXTTAB'),
    ('undo and redo', 'an edit, like typing', lambda f: f.last_shift and f.key in ('BACK', 'OK')),
    ('a form\'s drawing', 'the value typed is in the drawing beside the rows, and what the form will find is said once it is worked out: no row moved', lambda f: f.pic and f.key == 'EXE'),
    ('DEL and AC', 'an edit, like typing', lambda f: f.key in ('DEL', 'AC')),
    ('on the way to HOME', 'the page behind a popup, there for one frame: HOME slides in after it', lambda f: f.key == 'HOME'),
    ('Full Screen', 'the whole panel has another size: there is no last frame to come from', lambda f: f.jump.app == 18 and f.key == 'OK' and f.jump.x0 == 0 and f.jump.x1 == 395),
]


def frames(err):
    """every frame of a run that changed the panel, with the key it came after"""
    out, key, before, path, texts, jump, anims, pic = [], '', '', [], [], None, [], False
    for l in err.split('\n'):
        if l.startswith('KEY ') and '|' not in l:
            before, key = key, l[4:]
            path.append(key)
        elif l.startswith('PIC '): pic = True             # (V210FORMLOOK: fpic.c: a drawing beside a form's rows)
        elif l.startswith('TEXT '):
            texts.append(l.split(' ', 3)[-1])
        elif l.startswith('ANIM '):
            anims.append(l.split()[1])
        elif l.startswith('JUMP '):
            jump = J(*map(int, l.split()[1:]))
        elif l.startswith('FRAME ') and 'MISSED' not in l:
            if jump or anims:
                out.append(F(key, before, before == 'SHIFT', texts, jump, anims, ' '.join(path), pic))
            texts, jump, anims, pic = [], None, [], False
    return out


def kinds(keys, style=1, **env):
    """what moved after each key: a list of sets, 'JUMP' for a big one that did not"""
    n = len(keys.split())
    out = [set() for _ in range(n + 1)]
    for f in frames(run(keys, style, SIM_ANIMLOG='1', **env).err):
        k = len(f.path.split())
        out[k].update(f.anims)
        if f.jump and f.jump.rows > ROWS and not f.jump.typed: out[k].add('JUMP')
    return out


PERIODIC = 'SHIFT CATALOG 4 SQUARE 6 COS'       # HOME's search: PERI
WAYS = [        # (what, keys, what the last key's frame does)
    ('Periodic Table from Database', 'SQRT OK', 'slide'),
    ('... and back', 'SQRT OK BACK', 'slide'),
    ('Periodic Table from HOME\'s search', PERIODIC + ' OK', 'slide'),
    ('... and back', PERIODIC + ' OK BACK', 'slide'),
    ('an element from the table', 'SQRT OK OK', 'slide'),
    ('Help from Calculate', 'OK SHIFT TOOLS', None),
    ('... a part of it', 'OK SHIFT TOOLS OK', None),
    ('... its next page', 'OK SHIFT TOOLS OK RIGHT', None),
    ('Settings by its key', '2 SHIFT SETTINGS', None),
    ('a menu\'s number', 'OK CATALOG 4', None),    ('TOOLS over an app', '4 TOOLS', 'slide'),
    ('System from HOME by its letter', 'TAN', 'slide'),
]
if want('ways'):
    for (what, keys, kind), k in zip(WAYS, par(lambda w: kinds(w[1]), WAYS)):
        check('%s moves (%s)' % (what, keys), k[-1] - {'JUMP'} and (not kind or kind in k[-1]), k[-1])

if want('styles'):
    jobs = [(keys, s) for keys in ('SQRT OK', PERIODIC + ' OK', 'OK SHIFT TOOLS OK RIGHT') for s in range(1, len(STYLES))]
    base = {k: run(k, 0).raw for k in {j[0] for j in jobs}}
    for (keys, s), r in zip(jobs, par(lambda j: run(j[0], j[1]), jobs)):
        check('%s, %s: steps, and the same screen at the end as without' % (keys, STYLES[s]), r.steps[-1] and r.raw == base[keys], len(r.steps[-1]))
    for what, env in (('Off', dict(style=0)), ('+ off', dict(style=1, SIM_VANILLA='1'))):
        r = run('SQRT OK BACK OK OK', **env)
        check('%s: no step, no word of a jump' % what, 'ANIM ' not in r.err and 'JUMP ' not in r.err and r.rc == 0)

STILL = [       # these keys must not have a step
    ('typing in Calculate', 'OK', '1 2 PLUS 3 LEFT LEFT 4 DEL RIGHT AC'),
    ('a fraction in Calculate', 'OK', 'FRAC 1 DOWN 2 RIGHT PLUS 5 LEFT LEFT UP'),
    ('typing in HOME\'s search', 'SHIFT CATALOG', '4 SQUARE 6 COS'),
    ('typing in a table', '4', '1 2 3 LEFT DEL'),
]
if want('still'):
    for (what, way, keys), k in zip(STILL, par(lambda w: kinds(w[1] + ' ' + w[2]), STILL)):
        n = len(way.split()) + 1
        check('%s: nothing moves' % what, not any(x - {'JUMP'} for x in k[n:]), k[n:])


def routes():
    seen = set()
    for l in open('crashhunt_routes.txt'):
        if ' | ' not in l or l[0] == '#': continue
        e, k = l.rstrip('\n').split(' | ', 1)
        e = dict(x.split('=', 1) for x in e.split())
        for b in ('SIM_VANILLA', 'SIM_MENUANIM', 'SIM_ANIMLOG', 'SIM_KPLOG', 'SIM_COST', 'SIM_STORE', 'SIM_BUSYSHOT'): e.pop(b, None)
        t = (tuple(sorted(e.items())), k)
        if t not in seen:
            seen.add(t)
            yield e, k.split()


def walk(j):
    env = {a: b for a, b in os.environ.items() if not a.startswith('SIM_')}
    with tempfile.TemporaryDirectory() as st:
        env.update(SIM_TEXTLOG='1', SIM_MENUANIM='1', SIM_ANIMLOG='1', SIM_STORE=st)
        env.update(j[0])
        try: err = subprocess.run(['nice', SIM] + j[1], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=300).stderr
        except subprocess.TimeoutExpired: return None
    app, n, big = -1, collections.Counter(), []
    for f in frames(err.decode('latin-1')):
        if f.jump: app = f.jump.app
        if f.jump and f.jump.rows > ROWS: big.append(f)
        elif f.anims: n[f.anims[0]] += 1
    return n, big


if want('walk'):
    js = list(routes())
    rs = par(walk, js)
    check('every route ran to its end', None not in rs, [' '.join(j[1])[-200:] for j, r in zip(js, rs) if r is None])
    moved, why, bad = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    for (env, _), r in zip(js, rs):
        if not r: continue
        moved.update(r[0])
        for f in r[1]:
            a = next((name for name, _, ok in ALLOWED if ok(f)), None)
            if a: why[a] += 1
            else: bad[f.jump.app].append((env, f))
            if VERBOSE: print(a or 'NOT ALLOWED', f.jump, f.path[-120:])
    print('%d routes; moved: %s; at once: %s' % (len(js), dict(moved), dict(why)))
    # (the walk reaches what it did: 20,000 changes moved when this was written)
    check('the walk goes far enough', sum(moved.values()) > 15000 and moved['slide'] > 6000 and moved['sel'] > 5000, moved)
    for i, name in enumerate(APPS):
        b = bad[i - 1]
        check('%s: no change of the screen jumps' % name, not b, ['%d: ' % len(b)] + ['%s SIM %s (rows %d..%d, %s)' % (' '.join('%s=%s' % x for x in e.items()), f.path[-160:], f.jump.y0, f.jump.y1, f.texts[:1]) for e, f in b[:3]])
    for name, _, _ in ALLOWED:
        check('the exception "%s" is still one' % name, why[name], 'nothing needs it: take it out')

print('passed %d of %d' % (passed, total))
