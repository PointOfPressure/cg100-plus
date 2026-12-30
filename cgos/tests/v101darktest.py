#!/usr/bin/env python3
r"""V101FIX inbox (Sayer, 18 Dec 15:28-15:31, his calculator on 1.0.0): with the Dark theme CG100+'s HOME showed stray
lines that stayed after a switch back to the normal theme and after a power-off, and went away only when CG100+
was left and started again: something drawn under Dark was kept in this run's memory.

What a theme keeps between frames (theme.c): the recoloured frame buffer theme_present maps changed rows into
(kmalloc'd, written through its P2 alias), and the tag colours find_lit/frame_bars leave in VRAM for the next
present. The fix: a new frame buffer's cache lines are written back and dropped before its first P2 write
(a stale cached line written back later puts old pixels over the new frame: lines), a switch to Light
(which presents VRAM as it is) untags VRAM, and a wake marks the whole screen changed. cgemu has no cache
model, so the lines themselves don't show here; this suite holds the outcome Sayer asked for:
  - HOME after Dark (or Midnight), moving round HOME, an app and back, then Light: the same frame as HOME after
    CG100+ is left and started again (a clean full redraw) in Light
  - Dark, then SHIFT AC, ON: HOME the same as a clean start in Dark
  - no tag colours (TH_T_*) in any Light frame of those runs
both without and with giac's file in storage (partfiles.py GIAC), on the real OS and loader (tests/v101emu.py, PRIVATE flash).
    python3 tests/v101darktest.py [-v]"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
import v101emu as E
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, why))


BUILDS = [('normal', E.NORMAL), ('giac', E.GIAC)]
THEMES = [('Dark', ['RIGHT'], ['LEFT']), ('Midnight', ['DOWN', 'RIGHT'], ['UP', 'LEFT'])]   # picker keys from Light, and back
N = len(BUILDS) * len(THEMES) * 4
miss = E.missing() + [p for p in (E.NORMAL,) if not os.path.exists(p)]
if miss:
    for i in range(N): check('emu: not ready', False, 'needs %s' % miss)
    print('v101darktest: passed %d of %d' % (passed, total))
    sys.exit(0)
from PIL import Image
E.build()
SH = os.path.join(E.WORK, 'shots', 'dark')
os.makedirs(SH, exist_ok=True)
w = lambda ms: 'wait=%d' % ms
SYS_CG = ['TAN', w(1500), 'UP', w(300), 'EXE', w(1500)]
PICK = lambda keys, lead=(): [*SYS_CG, *lead, 'OK', w(800), *sum(([k, w(300)] for k in keys), []), 'OK', w(1500), 'HOME', w(1500)]
ROAM = sum(([k, w(400)] for k in ('RIGHT', 'RIGHT', 'RIGHT', 'DOWN', 'DOWN', 'PGDOWN', 'PGUP', 'LEFT', 'UP', 'UP')), []) \
    + ['1', w(1500), 'HOME', w(1500), 'PGDOWN', w(500), 'PGUP', w(500)]
REENTER = ['TOOLS', w(500), 'EXE', w(3000), 'EXE', w(4000)]     # left, then started again from the loader's Add-ins list
SAME = ['PGUP', w(500), 'TAN', w(1500), 'HOME', w(1500)]          # both runs end the same way: HOME's top, System lit, HOME
OFFON = ['SHIFT', 'AC', w(4000), 'ON', w(6000)]
TAGS = {(0, 8, 0), (0, 12, 0), (0, 16, 0), (0, 20, 0)}                      # TH_T_DIM/SEL/INK/GRID as RGB565 -> RGB


def tags(path):
    return sum(1 for p in Image.open(path).convert('RGB').getdata() if p in TAGS)


def job(a):
    build, g3a, (tn, there, back), kind = a
    st = E.installed(g3a, '%s-start-off' % build[0], E.TOUR_START_OFF)
    lead = ['DOWN', w(300)] if build == 'giac' else []              # with giac: Level is first
    pk = lambda keys: PICK(keys, lead)
    p = lambda n: os.path.join(SH, '%s-%s-%s-%s.png' % (build, tn, kind, n))
    if kind == 'light':
        E.drv('load=' + st, *pk(there), *ROAM, *pk(back), *SAME, 'shot=' + p('after'), *REENTER, *SAME, 'shot=' + p('clean'))
    else:
        E.drv('load=' + st, *pk(there), *ROAM, 'shot=' + p('themed'), *OFFON, *SAME, 'shot=' + p('after'), *REENTER, *SAME, 'shot=' + p('clean'))
    return a, p('after'), p('clean')


jobs = [(b, g, t, k) for b, g in BUILDS if os.path.exists(g) for t in THEMES for k in ('light', 'offon')]
with ThreadPoolExecutor(max_workers=4) as ex:
    res = list(ex.map(job, jobs))
for (build, g3a, (tn, _, _), kind), after, clean in res:
    what = '%s -> Light, HOME' % tn if kind == 'light' else '%s -> off -> on, HOME' % tn
    check('emu %s: %s as after a clean start' % (build, what), E.same(after, clean), '%d px differ' % E.diff(after, clean))
    if kind == 'offon':     # the theme was on: HOME before the off is not Light's
        lt = os.path.join(SH, '%s-%s-light-after.png' % (build, tn))
        th = after.replace('-after', '-themed')
        check('emu %s: %s was on before the off (HOME not as in Light)' % (build, tn), os.path.exists(th) and E.diff(th, lt) > 5000,
              '%d px from Light' % E.diff(th, lt))
    if kind == 'light':
        check('emu %s: %s: no tag colours in the Light frames' % (build, tn),
              os.path.exists(after) and tags(after) == 0 and tags(clean) == 0, '%d, %d' % (tags(after), tags(clean)))
if not os.path.exists(E.GIAC):
    for i in range(len(THEMES) * 4): check('emu giac: no cgos/.CGGIAC.CGP (tools/build-giac.sh)', False)
# the fix in the source
th, kw = open('../src/theme.c').read(), open('../src/keywait.c').read()
check('src: a new frame buffer drops its cache lines (ocbp)', 'ocbp' in th)
check('src: Light untags VRAM, a wake sends the whole frame (V200SNAP: mapped before the off)', 'theme_untag(gint_vram[i])' in th
      and 'wake_ready = !locked && theme_make_ready();' in kw and 'if(wake_ready) theme_show_ready();' in kw)
print('v101darktest: passed %d of %d' % (passed, total))
