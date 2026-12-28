#!/usr/bin/env python3
"""V200G3DBOX: 3D Graph never shows an empty box (docs/reports/REPORT-v200g3dbox.md).

On a calculator on 24 Dec 2026: a graph was drawn, back to the Function tab, another Z= typed, drawn again: the letters and the 3 and -3 of
the box, but neither its lines nor a surface. Parts of CG100+ used before had taken the memory, and the picture said nothing about it.

1. sim   those steps in the simulator, in a light and three black themes, Graph Lines Smooth and Casio, with less and less memory for a block
         (SIM_G3ROOM): the box and the surface are there, or "Memory ERROR" is, over the Function tab, and nothing in between
2. emu   the calculator build in cgemu: an equation, Solve a Question, Chemistry and Computer Science first; then the same steps, another
         app in between, a third graph. Then with next to nothing left on the heap, whatever is closed for it
    python3 tests/v200g3dboxtest.py [-v] [part ...]        CG_G3DBOX_G3A=<CGOS.g3a>: another build (what failed before)
Prints 'passed N of M'."""
import io, os, re, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['sim', 'emu']
SIM = os.environ.get('SIM', '../sim/build/sim')
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))


CONE = 'OK 1 UP OK 2 EXE MINUS 3 EXE 3 EXE 0 EXE 0 EXE EXE'
DRAW = 'NEXTTAB OK'
AGAIN = 'BACK DOWN OK 2 XTT SQUARE EXE'
THIRD = 'BACK OK 2 ALPHA MINUS SQUARE EXE'         # (the empty row after the one that was typed is lit)


def sim(keys, **kw):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_RAD='1', SIM_TEXTLOG='1', **kw)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    log = p.stderr.decode('latin1')
    return Image.open(io.BytesIO(p.stdout)).convert('RGB'), log[log.rfind('KEY '):]


def colours(im):            # a surface: what has a colour, not the page, the ink or a letter (the status and the tab bar may have one)
    r, g, b = im.crop((0, 26, im.width, 196)).split()
    return ImageChops.difference(ImageChops.lighter(ImageChops.lighter(r, g), b), ImageChops.darker(ImageChops.darker(r, g), b)).point(lambda v: 255 if v > 90 else 0)


def lines_at(im, box):      # how many pixels there are not the page's
    c = im.crop(box)
    page = max(c.getcolors(1 << 16))[1]
    return sum(n for n, x in c.getcolors(1 << 16) if max(abs(a - b) for a, b in zip(x, page)) > 60)


def there(im, ref):
    """(the surface, the box) of im, as parts of what ref has. The box: its upper edges, between the status bar and the surface, where no letter is"""
    s = colours(ref)
    x0, y0, x1, y1 = s.getbbox()
    of = (x0, 26, x1, 26 + y0)
    return colours(im).histogram()[255] / s.histogram()[255], lines_at(im, of) / max(1, lines_at(ref, of))


def whole(im, ref):
    a = there(im, ref)
    return all(.8 < x < 1.25 for x in a), ['%.2f' % x for x in a]


THEMES = {'Light': 0, 'Casio Unlocked': 2, 'OLED': 22, 'Femboy Dark': 23}
if 'sim' in PARTS:
    ROOMS = ['', '45000', '30000', '14500', '12000', '5000', '2000']
    KEYS = {'the cone': '9 %s %s' % (CONE, DRAW), 'again': '9 %s %s %s %s' % (CONE, DRAW, AGAIN, DRAW), 'turned': '9 %s %s %s %s LEFT UP' % (CONE, DRAW, AGAIN, DRAW)}
    J = [(k, t, l, r) for k in KEYS for t in THEMES for l in (0, 1) for r in ROOMS]
    with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', 8))) as pool:
        R = dict(zip(J, pool.map(lambda j: sim(KEYS[j[0]], SIM_THEME=j[1], SIM_LINES=str(j[2]), **({'SIM_G3ROOM': j[3]} if j[3] else {})), J)))
    for j in J:
        k, t, l, r = j
        im, log = R[j]
        name = 'sim: %s: %s, %s lines, blocks of %s' % (k, t, 'Casio' if l else 'Smooth', r or 'any size')
        if not r:
            s = colours(im)
            check(name, s.histogram()[255] > 2000 and lines_at(im, (s.getbbox()[0], 26, s.getbbox()[2], 26 + s.getbbox()[1])) > 30, s.getbbox())
        elif int(r) > 14000: check(name + ': the box and the surface', *whole(im, R[k, t, l, ''][0]))
        else: check(name + ': says so', 'Memory ERROR' in log and 'Execute' in log if k != 'turned' else 'Execute' in log, log[-200:])


LETTER = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def word(w): return ' '.join(LETTER[c] for c in w)


#---- emu --------------------------------------------------------------------------------------------------------
HEAP = 0x8C200000                       # gint's "_ld1", up to where the add-in's copy starts


def eat(b, keep):
    """b: that memory. The pokes that leave no free block over keep bytes: the rest of each goes to a block in use, as if apps before had taken it.
    gint's allocator: 16 lists by size at the start of the area, a word before each block (26 last, 25 in use, 24 the one before in use, the size), and in a
    free block's last 12 bytes its size, the free one before it and the one after"""
    was, b = b, bytearray(b)
    get = lambda a: struct.unpack_from('>I', b, a)[0]
    put = lambda a, v: struct.pack_into('>I', b, a, v)
    foot = lambda block: block - HEAP + 4 + (get(block - HEAP) & 0xffffff)
    at, big = 96, []
    while True:
        v = get(at)
        if not v >> 25 & 1 and v & 0xffffff > keep + 64: big.append(at)
        at += 4 + (v & 0xffffff)
        if v >> 26 & 1: break
    for at in big:
        v = get(at)
        size = v & 0xffffff
        n, end = size - keep - 4, at + 4 + size
        assert get(end - 12) == size, 'the heap is not what this test thinks'
        prev, after, now = get(end - 8), get(end - 4) & ~3, HEAP + at + 4 + n
        put(at, v & 0xf9000000 | 1 << 25 | n)
        put(at + 4 + n, v & 1 << 26 | 1 << 24 | keep)
        put(end - 12, keep)
        for i in range(0, 64, 4):
            if get(i) == HEAP + at: put(i, now)
        if prev: put(foot(prev) - 4, now | get(foot(prev) - 4) & 3)
        if after: put(foot(after) - 8, now)
    return ['poke=%x:%s' % (HEAP + i, b[i:i + 4].hex()) for i in range(0, len(b), 4) if b[i:i + 4] != was[i:i + 4]]


def emu():
    os.environ.setdefault('CG_V200ANIM_WORK', os.path.join(HERE, 'out', 'v200g3dbox'))
    import v200animemu as A
    if A.missing(): print('emu: not run, no ' + ', '.join(A.missing())); return
    A.build()
    A.E.base()
    g3a = os.environ.get('CG_G3DBOX_G3A') or A.E.NORMAL
    P = lambda keys, w=700: [x for k in keys.split() for x in ('press=' + k, 'wait=%d' % w)]
    shot = lambda n: os.path.join(A.WORK, n + '.png')
    GO = [*P(DRAW), 'wait=4000']
    # a light page and two black ones, each with both kinds of lines; the parts that are open before 3D Graph
    KINDS = [(t, l) for t in ('Light', 'Casio Unlocked', 'OLED') for l in (0, 1)]
    BEFORE = [*P('1 XTT SQUARE SHIFT LPAR 9 EXE', 1200), *P('HOME', 1200), *P('0', 1500), *P(word('TANGENT'), 500), 'wait=1000', *P('OK', 1500), *P('HOME', 1200),
              *[x for w in ('TITRATION', 'TURING') for x in ('press=CATALOG', 'wait=1500', *P(word(w), 500), 'wait=1000', *P('OK', 1500), 'panel=' + shot('before-%s'), *P('HOME', 1200))]]
    def drive(st, tag, *steps):
        for f in ('before', 'first', 'second', 'third', 'plain', 'after'):
            p = shot('%s-%s' % (f, tag))
            if os.path.exists(p): os.remove(p)
        return A.drv('load=' + st, *[s.replace('%s', tag) for s in steps])
    def picture(name, tag):
        p = shot('%s-%s' % (name, tag))
        return Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (396, 224))
    with ThreadPoolExecutor(int(os.environ.get('CG_G3DBOX_JOBS', '6'))) as pool:
        ST = dict(zip(KINDS, pool.map(lambda k: A.installed('g3b-%d-%d' % (THEMES[k[0]], k[1]), {'THEME': THEMES[k[0]], 'ANGLE': 1, 'LINES': k[1], 'HOMEQ': 1, 'MENUANIM': 2, 'full': 1}, g3a=g3a), KINDS)))
        story = lambda before: [*before, *P('9', 1200), *P(CONE), *GO, 'panel=' + shot('first-%s'), *P(AGAIN), *GO, 'panel=' + shot('second-%s'),
                                *P('HOME', 1200), *P('5', 1500), *P('HOME', 1200), *P('9', 3000), *P(THIRD), *GO, 'panel=' + shot('third-%s')]
        tag = lambda k, w: '%d-%d-%s' % (THEMES[k[0]], k[1], w)
        S = {(k, w): pool.submit(drive, ST[k], tag(k, w), *story(BEFORE if w == 'full' else [])) for k in KINDS for w in ('full', 'fresh')}
        for (k, w), r in S.items():
            o = r.result()
            if w == 'fresh': continue
            S[k, 'fresh'].result()
            for n in ('first', 'second', 'third'):
                a, ref = picture(n, tag(k, w)), picture(n, tag(k, 'fresh'))
                name = 'emu: %s, %s lines, after other apps: the %s graph' % (k[0], 'Casio' if k[1] else 'Smooth', n)
                if not colours(ref).getbbox(): check(name, False, 'nothing on a new calculator either')
                else: check(name, *whole(a, ref))
            check('emu: %s, %s lines: no fault' % (k[0], k[1]), 'FAULT' not in o, o[-300:])
        # next to nothing left: everything that could be closed for it is closed, and the rest is in use
        k = ('Light', 0)
        ready = os.path.join(A.WORK, 'ready.state')
        # (V210PARTERR: animations off, for their kept pictures are given back too: with them there is a picture even with nothing left)
        bare = A.installed('g3b-bare', {'THEME': THEMES[k[0]], 'ANGLE': 1, 'LINES': k[1], 'HOMEQ': 1, 'MENUANIM': 0, 'full': 1}, g3a=g3a)
        A.sym('main'); shut = next(v for k, v in A._sym[A.ELF].items() if k.split('.')[0] == 'shut_one')
        A.drv('load=' + bare, *P('9', 1200), *P(CONE), *GO, *P(AGAIN),
              # (V210PACK: Casio's other apps, which HOME opened ahead: they would be closed for the memory's sake, so there was never nothing left)
              *['call=%x@%x:#999' % (shut, A.sym('key_wait_timeout'))] * 14, 'save=' + ready)
        o = A.drv('load=' + ready, 'peek=%x:%d' % (HEAP, 0x5F0000))
        heap = bytes.fromhex(re.search(r'^peek \w+ ((?:[0-9a-f]{2} )+)', o, re.M).group(1))
        KEEP = [400000, 200000, 150000, 110000, 80000, 70000, 65000, 60000, 57500, 55000, 52500, 50000, 45000, 40000, 20000, 6000]
        L = {n: pool.submit(drive, ready, 'k%d' % n, *eat(heap, n), *P(DRAW), 'wait=5000', 'panel=' + shot('second-%s'), *P('AC BACK', 1000), 'panel=' + shot('after-%s')) for n in KEEP}
        ref = picture('second', tag(k, 'fresh'))
        # (the message: the simulator's own, whose words are read)
        said, log = sim('9 %s %s %s %s' % (CONE, DRAW, AGAIN, DRAW), SIM_THEME='Light', SIM_G3ROOM='2000', SIM_FULL='1')
        words = (44, 100, 200, 132)
        kinds = set()
        for n, r in L.items():
            o = r.result()
            im = picture('second', 'k%d' % n)
            ok, how = whole(im, ref)
            told = 'Memory ERROR' in log and im.crop(words).tobytes() == said.crop(words).tobytes()
            kinds.add('whole' if ok else 'told' if told else 'neither')
            check('emu: blocks of %d bytes left: the picture, or Memory ERROR' % n, (ok or told) and 'FAULT' not in o, (how, told, o[-200:]))
            check('emu: blocks of %d bytes left: CG100+ goes on' % n, len(picture('after', 'k%d' % n).getcolors(1 << 16) or []) > 3 and 'FAULT' not in o)
        check('emu: with a little a picture, with nothing the message', kinds == {'whole', 'told'}, kinds)


if 'emu' in PARTS: emu()
print('v200g3dboxtest: passed %d of %d' % (passed, total))
