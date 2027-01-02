#!/usr/bin/env python3
"""V300FIXES: "Can't open A-level Maths, not enough memory" was reported. In the emulated calculator at its real memory, with every part, all notes,
every Fonts row on Smooth, the dark theme and all animations: a big Python script, a photo in My files, 3D Graph and Notes, and after each of them
A-level Maths, Further Maths and their forms. No request for memory may get nothing and no message may open.

    tests/v300memtest.py [-v] [shots]"""
import os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
os.environ.setdefault('CG_V200ANIM_WORK', os.path.join(HERE, 'out', 'v300mem'))
import partfiles                                        # noqa: E402
import v210perfemu as Q                                 # noqa: E402
A, P = Q.A, Q.P
if A.missing(): print('needs: %s' % A.missing()); print('v300memtest: passed 0 of 0'); sys.exit(0)
ON = dict(MENUANIM=1, SELANIM=1, OFFANIM=1, OFFFX=0, SMOOTHALL=1, SMOOTHTEXT=1, TEXTYPE=2, FONTBAR=1, FONTFORM=1, CASHOME=1, THEME=23, full=1)
F = Q.FIND
HEAVY = [('a big script', 'POW', 'NEXTTAB'),
         ('a photo', 'SQRT DOWN DOWN OK DOWN', 'OK PLUS RIGHT MINUS'),
         ('3D Graph', '9', 'EXE 2 XTT SQUARE EXE NEXTTAB EXE'),
         ('Notes, a drawing', F('simple harmonic') + ' DOWN', 'EXE PGDOWN PGDOWN')]
FORMS = [('a CAS line', '1', 'XTT SQUARE SHIFT LPAR 9 EXE'),
         ('Tangent', F('tangent'), 'EXE'),
         ('Suvat', F('suvat'), 'EXE DOWN 0 EXE DOWN 9 EXE 2 EXE NEXTTAB'),
         ('Eigenvalues', F('eigenvalues'), 'EXE DOWN 5 EXE'),
         ('de Moivre', F('de moivre'), 'EXE EXE'),
         ('Second collision', F('second collision'), 'EXE 2 EXE 3 EXE 5 EXE NEXTTAB')]


# an app of Casio's, opened or searched from while the maths parts of forms used before still lie in the memory
APPS = [('Graph', '5', 'XTT SQUARE EXE NEXTTAB EXE TOOLS BACK'),
        ('Graph, then a form from its search', '5', 'SHIFT CATALOG S U V A T EXE'),
        ('3D Graph', '9', 'EXE 2 XTT SQUARE EXE NEXTTAB EXE'),
        ('3D Graph, then a CAS line', '9', 'SHIFT CATALOG S U V A T EXE'),
        ('Statistics, a graph', '4', '1 EXE 2 EXE 5 EXE TOOLS EXE EXE'),
        ('Conic Graphs', '8', 'EXE EXE NEXTTAB'),
        ('Distribution', '3', 'EXE DOWN EXE'),
        ('Spreadsheet', 'FRAC', '1 EXE 2 EXE TOOLS BACK')]


def photo():
    from PIL import Image
    d = A.WORK + '/files'
    os.makedirs(d, exist_ok=True)
    if not os.path.exists(d + '/PHOTO.JPG'):
        im = Image.new('RGB', (4000, 3000))
        im.paste(Image.linear_gradient('L').resize((4000, 3000)).convert('RGB'))
        im.save(d + '/PHOTO.JPG', quality=92)
    open(d + '/module.py', 'w').write('import numpy as np\nb=[bytearray(1000) for i in range(900)]\nx=np.linspace(0,10,20000)\nprint(np.sin(x).mean(),len(b))\n')
    return [(d + '/PHOTO.JPG', 'My files\\PHOTO.JPG'), (d + '/module.py', 'module.py')]


def state():
    fs = [(f, n) for f, n in Q.files() if n != 'module.py' and n != 'My files\\BIG.md']
    return A.installed('v300mem', ON, partfiles.GIAC, tuple(fs + photo()))


def pk(n): return 'peek=%x:4' % Q.sym(n)


def main():
    st = state()
    # a message of a part that would not open: can_not (parts.c), or part_why for the Calculate line
    bp = ['%x' % Q.sym(n) for n in ('can_not', 'part_why')]
    steps, marks = ['load=' + st, 'wait=3000'] + ['bpt=%s:1000' % b for b in bp], []
    i = 0
    for h, before, meas in HEAVY:
        for f, b2, m2 in FORMS:
            for name, b, m in ((h, before, meas), (f, b2, m2)):
                for n, k in enumerate((b + ' ' + m).split()):
                    slow = k in ('EXE', 'NEXTTAB', 'OK')
                    if i == int(os.environ.get('DBG', -1)) and n == int(os.environ.get('KEY', -1)): steps += ['save=' + A.WORK + '/dbg.state']
                    steps += P.tap(k, 2500 if slow else 300)
                    if name == 'a photo' and k == 'OK': steps += ['wait=9000']
                    if i == int(os.environ.get('DBG', -1)): steps += ['wait=2000', 'panel=d%d.png' % n, 'peek=%x:4' % Q.sym('refused'), 'heap=h%d' % n]
                    if name == 'a big script' and k == 'NEXTTAB': steps += ['wait=6000']
                steps += ['wait=2000', 'peek=%x:4' % Q.sym('main'), 'panel=%d.png' % i] + P.tap('HOME') + ['wait=800']
                marks.append((i, '%s, then %s' % (h, name) if name == f else '%s before %s' % (h, f)))
                i += 1
    for h, b1, m1 in (HEAVY[1],):
        for name, b, m in APPS:
            # a photo, then Further Maths' forms (the largest parts), then the app
            for before, meas in ((b1, m1), FORMS[4][1:], FORMS[5][1:], FORMS[2][1:], (b, m)):
                for k in (before + ' ' + meas).split():
                    if i == int(os.environ.get('DBG', -1)): steps += ['save=%s/dbg%d.state' % (A.WORK, len(steps))]
                    steps += P.tap(k, 2500 if k in ('EXE', 'NEXTTAB', 'OK') else 300)
                    if before == b1 and k == 'OK': steps += ['wait=9000']
                if before != b: steps += P.tap('HOME') + ['wait=800']
            steps += ['wait=2000', 'peek=%x:4' % Q.sym('main'), 'panel=%d.png' % i] + P.tap('HOME') + ['wait=800']
            marks.append((i, 'a photo, Further Maths forms, then %s' % name))
            i += 1
    o = A.drv(*steps)
    if 'DBG' in os.environ: print(*re.findall(r'^(?:BP|peek|heap).*$', o, re.M)[-400:], sep='\n'); return
    got, hit = [], 0
    for l in re.findall(r'^(?:BP|peek) .*$', o, re.M):
        if l.startswith('BP'): hit += 1
        else: got.append(hit); hit = 0
    passed = total = 0
    for (j, name), r in zip(marks, got):
        total += 1; passed += not r
        if r or '-v' in sys.argv: print('%s %s (%d.png)%s' % ('FAIL' if r else 'ok  ', name, j, ': something would not open' if r else ''))
    total += 1; ran = 'FAULT' not in o and len(got) == len(marks); passed += ran
    if not ran: print('FAIL it ran to its end', len(got), len(marks), o[-300:])
    if 'shots' in sys.argv:
        from PIL import Image
        for n in range(0, i, 16):
            sheet = Image.new('RGB', (396 * 4, 224 * 4), 'red')
            for j in range(n, min(n + 16, i)): sheet.paste(Image.open(A.WORK + '/%d.png' % j).convert('RGB').crop((0, 0, 396, 224)), ((j - n) % 4 * 396, (j - n) // 4 * 224))
            sheet.save(A.WORK + '/sheet%d.png' % (n // 16))
    print('v300memtest: passed %d of %d' % (passed, total))
    sys.exit(passed != total)


main()
