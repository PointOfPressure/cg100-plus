#!/usr/bin/env python3
"""V210ANIMMEM: a switch that is on works, always (docs/reports/REPORT-v210animmem.md). Selector Animation stopped and the power-off went black at once,
both still switched on: an off took all the memory there was, the animations' own frame too, and that came back only at HOME; and with less than three
frames to be had the tube did not play. In the emulated calculator, at its real memory, with every part, all notes, Smooth Text, Smooth Notes, TeX
Typing and all animations on, four walks of about ten minutes of keys through every app, forms, notes, Python and typed fractions. On every screen:

kept   the animations have their frame a moment after the last key, whatever memory the screen took
off    SHIFT AC plays the tube, with two frames or more to draw it in
on     ON brings back the same picture, pixel by pixel, and the frame is kept at once
glide  the arrows that glided before the off glide after it, from the first one on
and once a walk: at HOME nothing is counted as running in a part, no request for memory got nothing, and an off leaves a script's memory alone

    tests/v210animmemtest.py [walk ...] [-v]"""
import os, re, struct, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
os.environ.setdefault('CG_V200ANIM_WORK', os.path.join(HERE, 'out', 'v210animmem'))
import partfiles                                        # noqa: E402
import v210perfemu as Q                                 # noqa: E402
A, P = Q.A, Q.P
V = '-v' in sys.argv
if A.missing(): print('needs: %s' % A.missing()); print('v210animmemtest: passed 0 of 0'); sys.exit(0)
ON = dict(MENUANIM=1, SELANIM=1, OFFANIM=1, OFFFX=0, SMOOTHALL=1, SMOOTHTEXT=1, TEXTYPE=1, CASHOME=1, full=1)
THEMES = {'dark': 23, 'oled': 22, 'light': 0}
ALL = dict(P.SCREENS, **Q.SCREENS)
OWN = {'Typed fractions': ('1', '1 FRAC 2 RIGHT PLUS SQRT 3 RIGHT PLUS 5 FRAC 7 RIGHT EXE XTT FRAC 4 EXE'), 'Suvat': (Q.FIND('suvat'), 'EXE DOWN 5 EXE 9 EXE'),
       'Slope Field, menus': (Q.SCREENS['Slope Field'][0], 'EXE DOWN DOWN DOWN EXE XTT EXE 0 EXE 1 EXE EXE TOOLS BACK TOOLS BACK')}
ALL.update(OWN)
SKIP = ('Off and on', 'Apps, one', 'Apps, two', 'Subjects', 'Undo', 'My files, picture', 'Question list')      # (an off of its own; no screen; one setting's)
names = [n for n in ALL if n not in SKIP]
# (every walk starts with what fills the memory, then a quarter of the screens each, in another order)
HEAVY = ['Typed fractions', 'Further Maths', 'Notes, a drawing', 'Slope Field, menus', 'numpy']
WALKS = {'dark 1': HEAVY + names[0::4], 'dark 2': HEAVY[::-1] + names[1::4], 'oled': HEAVY + names[2::4][::-1], 'light': HEAVY[::-1] + names[3::4]}
GLIDES = {'HOME', 'Equation', 'Distribution', 'System', 'Database', 'Suvat', 'Further Maths', 'Biology', 'Chemistry', 'Physics', 'Financial', 'GCSE form'}
SLIDES = {'Notes, a practical'}                         # (a long row that slides is somewhere else each time)
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': %s' % (why,)))


def state(w):
    return A.installed('animmem_' + w.split()[0], dict(ON, THEME=THEMES[w.split()[0]]), partfiles.GIAC, tuple(Q.files()))


def pk(n, size=4): return 'peek=%x:%d' % (n if isinstance(n, int) else Q.sym(n), size)


A.sym('main')
D = A._sym[A.ELF]
def near(name, by):
    """menuanim.c's of the variables called so: the one beside its 'gave'"""
    return min((v for k, v in D.items() if k == name or k.startswith(name + '.')), key=lambda v: abs(v - by))
GAVE = min((v for k, v in D.items() if k.startswith('gave')), default=0)
WAS, WAS_OK = near('was', GAVE), near('was_ok', GAVE)
LATE = sorted((v, k[5:-5]) for k, v in D.items() if k.startswith('late_') and k.endswith('_done'))
COUNTED = [(v, k) for (v, k), (n, _) in zip(LATE, LATE[1:] + [(LATE[-1][0] + 8, '')]) if n - v >= 8]
STEP = '%x' % A.sym('anim_step')


def walk(w, *first, tag=''):
    """(first: driver steps before it; tag: for its pictures)"""
    st, tag = state(w), w.replace(' ', '') + tag
    steps = ['load=' + st, *first, 'wait=3000', 'bpt=%s:1000000' % STEP]
    for i, n in enumerate(WALKS[w]):
        before, meas = ALL[n]
        for k in (before + ' ' + meas).split(): steps += P.tap(k, 1500 if k in ('EXE', 'NEXTTAB') else 300)
        steps += ['wait=%d' % (4000 if n == 'numpy' else 1500), pk(WAS)]
        # (once down and up first: the arrows before the off and after it start from the same place)
        steps += P.tap('DOWN', 500) + P.tap('UP', 500) + ['wait=400', pk(WAS)]
        steps += P.tap('DOWN', 500) + P.tap('UP', 500) + ['wait=400', pk('gave' if 'gave' in D else GAVE, 1), pk('mpy129_heap'), 'panel=%s-%d-a.png' % (tag, i)]
        steps += P.tap('SHIFT') + P.tap('AC', 9000) + [pk('off_had', 1)] + P.tap('ON', 600) + [pk(WAS_OK, 1), pk('mpy129_heap'), 'wait=600', 'panel=%s-%d-b.png' % (tag, i)]
        steps += P.tap('DOWN', 500) + P.tap('UP', 500) + ['wait=400', pk(WAS)] + P.tap('HOME') + ['wait=500'] + (P.tap('HOME') if n in ('My files, text',) else [])
    steps += P.tap('HOME') + ['wait=1500'] + [pk(v + 4) for v, _ in COUNTED] + [pk('refused')]
    return A.drv(*steps)


def same(a, b):
    """how many pixels differ, below the status bar (its battery and clock are read anew at ON)"""
    from PIL import Image, ImageChops
    x, y = (Image.open(A.WORK + '/' + f).convert('RGB').crop((0, 24, 396, 224)) for f in (a, b))
    return sum(1 for p in ImageChops.difference(x, y).getdata() if p != (0, 0, 0))


def judge(w, o, tag=''):
    tag = w.replace(' ', '') + tag
    ev = re.findall(r'^(?:(BP) %s|peek \w+ ((?:\w\w ?)+))' % STEP, o, re.M)
    seg, cur = [], 0                    # [(steps before it, the value)]
    for b, p in ev:
        if b: cur += 1
        else: seg.append((cur, int(p.replace(' ', ''), 16))); cur = 0
    check('%s: it ran to its end' % w, 'FAULT' not in o and len(seg) == 8 * len(WALKS[w]) + len(COUNTED) + 1, (len(seg), o[-200:]))
    if len(seg) != 8 * len(WALKS[w]) + len(COUNTED) + 1: return
    for i, n in enumerate(WALKS[w]):
        s = seg[8 * i:8 * i + 8]
        (_, kept), _, (glid, _), (_, py), (_, had), (_, ok), (_, py2), (again, still) = s
        t = '%s, %d %s: ' % (w, i + 1, n)
        check(t + 'kept', kept and still, 'before the off %x, after it %x' % (kept, still))
        check(t + 'off', had >= 2, '%d frames' % had)
        d = same('%s-%d-a.png' % (tag, i), '%s-%d-b.png' % (tag, i))
        check(t + 'on', ok and (d <= 120 or n in SLIDES), 'kept at ON: %d, %d pixels differ' % (ok, d))         # (120: a cursor that blinks)
        check(t + 'glide', (again > 0) >= (glid > 0) and (glid > 0 or n not in GLIDES), '%d steps before the off, %d after' % (glid, again))
        if n == 'numpy': check(t + 'a script keeps its memory', py and py == py2, (py, py2))
    rest = [v for _, v in seg[8 * len(WALKS[w]):]]
    check('%s: at HOME nothing runs in a part' % w, not any(rest[:-1]), [k for (_, k), v in zip(COUNTED, rest) if v])
    check('%s: no request got nothing' % w, not rest[-1], rest[-1])


if __name__ == '__main__':
    want = [w for w in WALKS if not [a for a in sys.argv[1:] if a[0] != '-'] or any(a in w for a in sys.argv[1:])]
    for w in want: state(w)
    with ThreadPoolExecutor(4) as ex:
        for w, o in zip(want, ex.map(walk, want)): judge(w, o)
    print('v210animmemtest: passed %d of %d' % (passed, total))
    sys.exit(passed != total)
