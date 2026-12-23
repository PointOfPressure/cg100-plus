#!/usr/bin/env python3
r"""V101FIX item 2 (Sayer, 18 Dec 15:07: "a lot of these scrollable options have this weird indent on the right"):
one width for every list. On every list screen, + on and + off (SIM_VANILLA: Sayer's rule wins over Casio's look
here) and in Full Screen:
  - a screen list's lit bar runs to the frame's right edge (x 383) when no scrollbar is shown; with one, the bar
    stops at x 379, a column of page at x 380, and the scrollbar's 3 px thumb is flush on the edge (x 381-383);
  - a popup's lit bar ends at x 351, or 347 beside its own scrollbar (os.h POP_BAR_END);
  - HOME's thumb is the lists' (x 381-383), no longer Casio's 4 px one at x 374-377.
The bars and thumbs are found in the frame's pixels (a lit bar: a row black from the list's left for 200 px or
more; a thumb: x 381-383 black outside the lit rows, x 380 not).
    python3 tests/v101listtest.py [-v]"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = '../sim/build/sim'
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, why))


CASES = [
    ("home", {"SIM_APP":"os"}, ""),
    ("home-scrolled", {"SIM_APP":"os"}, "DOWN DOWN DOWN DOWN DOWN"),
    ("sys-manager", {"SIM_APP":"sys"}, ""),
    ("sys-manager-end", {"SIM_APP":"sys"}, "DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN UP UP UP"),
    ("sys-cg100", {"SIM_APP":"sys"}, "DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE"),
    ("sys-display", {"SIM_APP":"sys"}, "EXE"),
    ("db-menu", {"SIM_APP":"db"}, ""),
    ("db-myfiles-lit", {"SIM_APP":"db"}, "DOWN"),
    ("db-const", {"SIM_APP":"db"}, "DOWN EXE"),
    ("memory", {"SIM_APP":"memory"}, ""),
    ("equation-types", {"SIM_APP":"equation"}, ""),
    ("dist-select", {"SIM_APP":"dist"}, ""),
    ("gt-funcs", {"SIM_APP":"gt"}, ""),
    ("recur", {"SIM_APP":"recur"}, ""),
    ("calc-settings-popup", {"SIM_APP":"calc"}, "SETTINGS"),
    ("calc-catalog", {"SIM_APP":"calc"}, "CATALOG"),
    ("calc-tools", {"SIM_APP":"calc"}, "TOOLS"),
    ("calc-variable", {"SIM_APP":"calc"}, "VARIABLE"),
    ("tour-choices", {"SIM_APP":"os","SIM_ONBOARD":"1"}, "EXE EXE EXE EXE EXE EXE UP"),
]
# + on: the constants are in the Catalog (Sci Constants, the row over All), not in Database
PLUS = {'db-const': ({'SIM_APP': 'calc'}, 'CATALOG UP UP EXE EXE'),
        'memory': ({'SIM_APP': 'memory'}, 'NEXTTAB')}       # (it opens on Storage Memory: explorer.c)
# ... and Database is the Periodic Table alone (My files is eActivity on HOME): it has no list with + on
NO_LIST = {'db-menu', 'db-myfiles-lit'}
FULL = {'home', 'home-scrolled', 'sys-cg100', 'db-const', 'db-myfiles-lit', 'calc-catalog'}


def frame(env, keys):
    e = dict(os.environ, SIM_RAD='1')
    for k in ('SIM_VANILLA', 'SIM_FULL', 'SIM_THEME', 'SIM_ONBOARD', 'SIM_STORE', 'SIM_LOWER'):
        e.pop(k, None)
    e.update(env)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=120)
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', p.stdout)
    if not m:
        return None
    w, h = int(m.group(1)), int(m.group(2))
    d = p.stdout[m.end():]
    return w, h, d


def dark(f, x, y):
    w, h, d = f
    i = 3 * (y * w + x)
    return d[i] + d[i + 1] + d[i + 2] < 120


def bands(f, xs, cover=0):
    """the rows of lit bars: 10 or more rows in a row black at each of xs (and at least cover of the row black)"""
    w, h, d = f
    rows = [y for y in range(24, h - 24) if all(dark(f, x, y) for x in xs)
            and (not cover or sum(dark(f, x, y) for x in range(0, w, 2)) >= cover * w / 2)]
    out, run = set(), []
    for y in rows + [-9]:
        if run and y == run[-1] + 1:
            run.append(y)
            continue
        if len(run) >= 10:
            out.update(run)
        run = [y]
    return out


def end_at(f, y, right):
    """a lit row's right end: the last black pixel from right, past a thumb (3 black, 1 page) at the edge"""
    x = right
    if dark(f, x, y) and dark(f, x - 1, y) and dark(f, x - 2, y) and not dark(f, x - 3, y):
        x -= 3
    while x > 0 and not dark(f, x, y):
        x -= 1
    return x


def thumb(f, rows, right, y0=24, y1=None):
    """a 3 px thumb at right-2..right with page at right-3, in a row outside the lit ones or beside one"""
    w, h, d = f
    y1 = y1 or h - 24
    for y in range(y0, y1):
        if all(dark(f, x, y) for x in (right - 2, right - 1, right)) and not dark(f, right - 3, y):
            return True
    return False


def measure(f):
    w, h, d = f
    off = (w - 384) // 2 if w != 384 else 0
    right = w - 1
    full = bands(f, (0, 1), 0.5)
    if full:
        ends = sorted(end_at(f, y, right) for y in full)
        return 'list', ends[len(ends) // 2], thumb(f, full, right), right
    pop = bands(f, (off + 32, off + 346))
    if pop:
        ends = sorted(end_at(f, y, off + 351) for y in pop)
        return 'popup', ends[len(ends) // 2] - off, thumb(f, pop, off + 351, 55, 190), off + 351
    return None, None, thumb(f, set(), right), right


jobs = []
for name, env, keys in CASES:
    for mode in ('on', 'vanilla'):
        if mode == 'vanilla' and name == 'tour-choices':
            continue                                    # (the tour is CG100+'s own: never with + off)
        if mode == 'on' and name in NO_LIST:
            continue
        e, k = dict(env), keys
        if mode == 'on' and name in PLUS:
            e, k = dict(PLUS[name][0]), PLUS[name][1]
        if mode == 'vanilla':
            e['SIM_VANILLA'] = '1'
        jobs.append(('%s/%s' % (name, mode), e, k))
    if name in FULL and name not in NO_LIST:
        env, keys = PLUS.get(name, (env, keys))
        jobs.append(('%s/full' % name, dict(env, SIM_FULL='1'), keys))
with ThreadPoolExecutor(8) as ex:
    res = dict(zip([j[0] for j in jobs], ex.map(lambda j: frame(j[1], j[2]), jobs)))

for n, e, keys in jobs:
    f = res[n]
    if f is None:
        check(n + ': a frame', False)
        continue
    off = (f[0] - 384) // 2 if f[0] != 384 else 0
    if n.startswith('home'):
        right = f[0] - 1
        sb = thumb(f, set(), right)
        check('%s: HOME thumb flush right (x %d-%d), none at Casio\'s x 374-377' % (n, right - 2, right),
              sb and not any(dark(f, right - 8, y) for y in range(30, 180)), 'thumb %s' % sb)
        continue
    kind, end, sb, right = measure(f)
    if kind is None:
        check('%s: a lit bar' % n, False, 'none found')
        continue
    if kind == 'popup':
        check('%s: popup bar to x %d (%s scrollbar)' % (n, end, 'its' if sb else 'no'), end == (347 if sb else 351),
              'end %d thumb %s' % (end, sb))
        continue
    check('%s: lit bar to x %d (%s scrollbar)' % (n, end, 'a flush' if sb else 'no'), end == (right - 4 if sb else right),
          'end %d right %d thumb %s' % (end, right, sb))

# + on: Database opens the Periodic Table at once, as HOME's C does, windowed and Full Screen; DOWN moves in it
db = {'SIM_APP': 'db'}
home_c = frame({'SIM_APP': 'os'}, 'SQRT')
check('db/on: Database is the Periodic Table, as from HOME', frame(db, '') is not None and frame(db, '') == home_c)
check('db/on: not the list + off shows', frame(db, '') != frame(dict(db, SIM_VANILLA='1'), ''))
check('db/full: the Periodic Table too', frame(dict(db, SIM_FULL='1'), '') == frame({'SIM_APP': 'os', 'SIM_FULL': '1'}, 'SQRT'))

# the source: one rule, in os.h, used by the lists
src = open('../src/os.h').read()
check('src: os.h list_end() and LIST_SB_X (the rule in one place)', 'list_end' in src and 'LIST_SB_X' in src and 'POP_BAR_END' in src)
n_use = sum(open(os.path.join('../src', f)).read().count('list_end(') for f in os.listdir('../src') if f.endswith('.c'))
check('src: the lists use list_end() (%d places)' % n_use, n_use >= 30, n_use)
print('v101listtest: passed %d of %d' % (passed, total))
