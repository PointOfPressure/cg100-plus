#!/usr/bin/env python3
r"""V210USBSCREENS: the pages of USB Flash and OS Update, in the simulator, which draws what the calculator puts in Casio's place
(v210usbscreensemutest.py has them on Casio's OS; the pictures there are compared with these).

  - each look (Light, Dark, a theme with a picture, Full Screen): four pages, none like another, no line at the edge or over another. The OS
    puts only the middle 384 x 216 up: what is round it is the same on the three of a session
  - each language: its own words, no English left, no line cut or at the edge
  - how it ended: Casio's words in our box, over the screen it was chosen from
  - + off: no page of ours
  - src: every word that is changed in a copy of Casio's code is one of its calls; Casio's pages stay the way out
    python3 tests/v210usbscreenstest.py [-v]"""
import os, re, subprocess, sys
import numpy as np
import scratch
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('ok   ' + name if ok else 'FAIL %s %s' % (name, str(why)[:400]))


LINK = 'CATALOG RPAR COS 8 LPAR EXE '
def run(name, keys, **e):
    """(pages, [text drawn], the last screen)"""
    own = scratch.path(name)
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP='os', SIM_USB='1', SIM_USB_OWN=own, SIM_TEXTLOG='1', **{k: str(v) for k, v in e.items()})
    r = subprocess.run(['../sim/build/sim'] + keys.split(), env=env, capture_output=True, timeout=120)
    text = re.findall(rb'^TEXT (-?\d+) (-?\d+) (.*)$', r.stderr, re.M)
    pages = list(np.fromfile(own, '<u2').reshape(-1, 224, 396)) if os.path.exists(own) else []
    return pages, [(int(x), int(y), t) for x, y, t in text], r.stdout


def lines(texts, word):
    """the pages' own lines: those under a title at row 24 that is one of the session's, two and two"""
    out = []
    for i, (x, y, t) in enumerate(texts):
        if y == 118 or (y == 140 and out): out.append((x, t))
        elif y in (168, 190) and out and x > 100: out.append((x, t))
    return out


ex = ThreadPoolExecutor(6)
LOOKS = {'Light': {}, 'Dark': {'SIM_THEME': 1}, 'theme 5': {'SIM_THEME': 5}, 'Full Screen': {'SIM_FULL': 1}, 'Full Screen, Dark': {'SIM_FULL': 1, 'SIM_THEME': 1}}
LANGS = ('en', 'fr', 'es', 'pt', 'it', 'nl')
jobs = {}
for n, e in LOOKS.items():
    for k, keys in (('flash', LINK + 'EXE'), ('upd', LINK + 'DOWN EXE')): jobs[n, k] = ex.submit(run, re.sub(r'\W', '', n + k), keys, **e)
for l in LANGS:
    for k, keys in (('flash', LINK + 'EXE'), ('upd', LINK + 'DOWN EXE')): jobs[l, k] = ex.submit(run, l + k, keys, SIM_LANG=l)
SAID = {1: 'Complete!', 2: 'Terminated!', 0x200: 'Data conversion failed.', 0x100 + 4: 'Memory ERROR', 0x100 + 10: 'Com ERROR', 0x100 + 13: 'Memory Full', 0x100 + 42: 'Storage Memory Full',
        0x100 + 58: 'USB Connect ERROR', 0x100 + 99: 'Com ERROR'}
for s in SAID: jobs['said', s] = ex.submit(run, 'said%d' % s, LINK + 'EXE', SIM_USB_SAID=s)
jobs['back'] = ex.submit(run, 'back', LINK + 'EXE EXE', SIM_USB_SAID=1)
jobs['off'] = ex.submit(run, 'off', 'CATALOG', SIM_VANILLA=1)
out = {k: f.result() for k, f in jobs.items()}


def rows(p):
    """the text's rows, from under the picture down, and how near its ink comes to the sides of the page"""
    body = p[112:212, 8:388]
    ink = body != body[0, 0]
    title = p[28:52, 385:396]                                           # (its ink ends before the page does)
    if (title != title[0]).any(): return -1, (0, 0)
    ys = np.flatnonzero(ink.any(1))
    n = 0 if not len(ys) else 1 + int((np.diff(ys) > 3).sum())
    xs = np.flatnonzero(ink.any(0))
    return n, (int(xs[0]), int(379 - xs[-1])) if len(xs) else (0, 0)


for n in list(LOOKS) + list(LANGS):
    f, u = out[n, 'flash'][0], out[n, 'upd'][0]
    p = f + u
    check('%s: three pages of USB Flash and one of OS Update, none like another' % n, len(f) == 3 and len(u) == 1 and len({x.tobytes() for x in p}) == 4, (len(f), len(u)))
    if len(p) != 4: continue
    on, saving, start = f
    a = np.ones((224, 396), bool)
    a[:216, 6:390] = False                                              # what the OS doesn't put up
    check('%s: ... the same round the middle 384 x 216, so that nothing of an earlier page stays' % n, all((x[a] == start[a]).all() for x in (on, saving)))
    if n == 'theme 5': continue                                         # (its ground may have a picture)
    r = [rows(x) for x in p]
    check('%s: ... two lines each, OS Update four, none at an edge' % n, [k for k, _ in r] == [2, 2, 2, 4] and all(min(m) >= 4 for _, m in r), r)

EN = [t for k in ('flash', 'upd') for _, t in lines(out['en', k][1], k)]
check('English: what each page says', EN == [b'It is a drive on the computer now', b'Eject it there when you are done', b'Updating the memory', b'Keep the calculator on', b'Getting the drive ready',
      b'This takes a few seconds', b'Waiting for the computer', b'Start the update there', b'OS 02.20', b'AC: cancel'], EN)
for l in LANGS[1:]:
    t = [t for k in ('flash', 'upd') for _, t in lines(out[l, k][1], k)]
    left = [x for x, y in zip(EN, t) if x == y and not x.startswith(b'OS 02')]
    check('%s: all of it in that language' % l, len(t) == len(EN) and not left, (len(t), left))

# the picture is one whole row of Link's list (assets/link_pics.png, 28 px high), plain, and nothing of the row beside it
from PIL import Image
pics = np.array(Image.open('../assets/link_pics.png').convert('RGB')).astype(int) >> [3, 2, 3]
pics = pics[..., 0] << 11 | pics[..., 1] << 5 | pics[..., 2]
for k, r, title in (('flash', 0, 'USB Flash'), ('upd', 1, 'OS Update')):
    pages = out['Light', k][0]
    if not pages: check('%s: its picture' % title, False, 'no page'); continue
    band = pages[0][54:118, 156:240]                                    # (from under the title to the words)
    ink = np.flatnonzero((band != band[0, 0]).any(1))
    at = [y for y in range(64 - 28 + 1) if (band[y:y + 28] == pics[56 * r:56 * r + 28]).all()]
    check('%s: its picture is the whole plain one of its row, nothing over or under it' % title,
          len(at) == 1 and len(ink) and at[0] <= ink[0] and ink[-1] < at[0] + 28, (at, ink.tolist()))

plain = out['Light', 'flash'][2]
for s, w in SAID.items():
    pages, t, screen = out['said', s]
    check('ended with %s: "%s" in our box' % (hex(s), w), t and t[-1][2] == w.encode() and screen != plain and len(pages) == 3, t[-1:])
check('... a key, and it is the screen it was chosen from', out['back'][2] == plain)
check('+ off: no page of ours', not out['off'][0])

# ---- src
c = open('../../lib/usbflash.c').read()
bare = re.sub(r'/\*.*?\*/', '', c, flags=re.S)
nums = [int(x, 16) for x in re.findall(r'0x[0-9A-Fa-f]+', bare[bare.index('usb_pages[] = {'):bare.index('cg_usbpages_code[]')])]
check('src: a table for each of the two OS versions: four blocks (address, length, sum), fifteen functions', len(nums) == 54, len(nums))
for k, os_ in enumerate(('02.20', '02.00')) if len(nums) == 54 else []:
    n = nums[k * 27:k * 27 + 27]
    b = [n[3 * i:3 * i + 3] for i in range(4)]
    check('src: %s: blocks and functions are in the OS\'s code, and no block is over another' % os_, all(0x80020000 <= a < a + s < 0x80400000 and a % 4 == 0 and s % 4 == 0 for a, s, _ in b)
          and all(x[0] + x[1] <= y[0] for x, y in zip(sorted(b), sorted(b)[1:])) and all(0x80020000 <= a < 0x80400000 for a in n[12:]), [hex(x) for x in n])
u = open('../src/usblink.c').read()
check('src: with + off, or where ours can\'t be, Casio\'s pages', 'if(!os_extras) return NULL;' in u and 'page == CG_PAGE_CASIO' in u and 'cg_usb_page(kind, CG_PAGE_CASIO)' in c)
check('src: an add-in without pages of its own keeps Casio\'s (lib is the SDK\'s too)', re.search(r'__attribute__\(\(weak\)\)[^;{]*cg_usb_page\(|weak[^\n]*\n?[^\n]*cg_usb_page', c) is not None)
print('v210usbscreenstest: passed %d of %d' % (passed, total))
