"""V200TEAR: no picture is seen half old and half new (REPORT-v200tear.md). Casio's OS, the loader and CGOS.g3a in cgemu with a panel that
is scanned (v200tearlib.py); a refresh that showed rows of two pictures counts as torn.

  torn    keys held and tapped in lists, tables, HOME, Catalog, a question, a turning 3D graph, menus: none, on panels of 50 to 70 Hz with
          a slow and a quick bus, wherever the panel says which line it is on
  line    a panel that doesn't say so (always 0, a stuck number, noise): it isn't asked again, and the keys are as quick
  pace    a held key: as many frames as before (the build of 24 Dec 2026)
  pages   what a held key leaves is, to the pixel, a page that single keys come to; without animations every picture on the way is
          one too: Light and dark, Full Screen, Large Text
    python3 tests/v200teartest.py [-v]
Prints 'passed N of M'."""
import os, re, sys
import scratch
from concurrent.futures import ThreadPoolExecutor
import v200tearlib as L

V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok and not V else str(why)[:400]))


ALL = [s for s in list(L.HOLD) + list(L.TAPS)]
SOME = ['files', 'question', 'table', 'turning', 'tap: files', 'tap: open, close']
GOOD = [p for p, v in L.PANELS.items() if v.endswith('yes')]
MUTE = [p for p in L.PANELS if p not in GOOD]
# frames (anim_frame) in 2.6 s of a held key before V200TEAR, a run: 'files' and 'home', 2 for the ones at the ends
# (V200CASIOLINK: a call counted once: 100, 90, 100, 49, 70 and 56 were the emulator's stops, two a call but for 'home')
PACE = {('files', 'Light'): 50, ('files', 'OLED full'): 45, ('files', 'Light, no animations'): 50, ('home', 'Light'): 49, ('turning', 'Light'): 35,
        ('turning', 'OLED full'): 28}
SEES = {'Light': dict(THEME=0), 'OLED full': dict(THEME=22, full=1), 'Light large': dict(THEME=0, LARGETEXT=1), 'Dark full large': dict(THEME=1, full=1, LARGETEXT=1)}
TORN = [(p, l, s) for p in GOOD for l in L.LOOKS for s in (ALL if p == '60 Hz' else SOME)]
LINE = [(p, l, s) for p in MUTE for l in ('Light',) for s in ('files', 'home')]
SCROLLED = [(l, a, s) for l in SEES for a in (0, 1) for s in L.SCROLLS]
N = len(TORN) + 2 * len(LINE) + len(PACE) + len(SCROLLED) + 1


def main():
    files = L.setup()
    for l, v in SEES.items():
        for a in (0, 1): L.LOOKS['%s %d' % (l, a)] = dict(v, MENUANIM=a)
    start = lambda j: L.started('t', j[1], L.LOOKS[j[1]], L.E.NORMAL, files, j[0])
    states = sorted({j[:2] for j in TORN + LINE} | {('60 Hz', '%s %d' % (l, a)) for l in SEES for a in (0, 1)})
    with ThreadPoolExecutor(12) as ex:
        st = dict(zip(states, ex.map(start, states)))
        tag = lambda *j: 't_' + re.sub(r'\W', '', '_'.join(map(str, j)))
        go = lambda j: L.run(st[j[:2]], *L.scenario(j[2]), L.PANELS[j[0]], .3, tag(*j), os.path.join(L.WORK, 'torn_' + tag(*j)), L.A.ELF)
        a = dict(zip(TORN + LINE, ex.map(go, TORN + LINE)))
        pages = dict(ex.map(lambda x: (x, set(L.pages(st['60 Hz', x[0] + ' 0'], x[1], L.PANELS['60 Hz']))), [(l, s) for l in SEES for s in L.SCROLLS]))
        held = list(ex.map(lambda h: L.pics(L.run(st['60 Hz', '%s %d' % h[:2]], *L.HOLD[h[2]], L.PANELS['60 Hz'], name=tag(*h))['log']), SCROLLED))
    for j in TORN:
        r = a[j]
        check('torn: %s, %s, %s' % j, not r['torn'] and r['changed'] >= 5 and r['reads'], {k: v for k, v in r.items() if k != 'log'})
    for j in LINE:
        r = a[j]
        check('line: %s, %s, %s: not asked again' % j, not r['reads'], r['reads'])
        check('line: %s, %s, %s: %d frames' % (*j, r['frames']), r['frames'] >= .95 * PACE[j[2], j[1]], r['frames'])
    # (that the meter sees tears at all)
    check('line: a panel that does not say is torn', sum(a[j]['torn'] for j in LINE) > 10)
    for (s, l), n in PACE.items():
        f = a['60 Hz', l, s]['frames']
        check('pace: %s, %s: %d frames, %d before' % (s, l, f, n), f >= .97 * n)
    for h, p in zip(SCROLLED, held):
        ok = pages[h[0], h[2]]
        check('pages: %s, animations %d, %s: %d pictures' % (*h, len(p)), len(p) >= 2 and p[-1] in ok and (h[1] or not set(p) - ok),
              (len(ok), [i for i, x in enumerate(p) if x not in ok][:8]))


miss = L.A.missing() + [p for p in (L.EMU,) if not os.path.exists(p)]
if miss:
    print('emu: not run, missing: ' + ', '.join(os.path.basename(p) for p in miss))
    for _ in range(N): check('emu: (not run)', False)
else:
    try: main()
    except Exception as x:
        import traceback
        traceback.print_exc()
        check('ran to its end', False, x)
print('passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
