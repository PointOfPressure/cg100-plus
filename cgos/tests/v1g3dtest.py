#!/usr/bin/env python3
"""V110G3D: 3D Graph (HOME badge 9).
    v1g3dtest.py [-v] [word ...]      -v: side-by-side sheets in conform/v1g3d; words: only the frames with one

1. frames  against OS 02.20, every pixel in RGB565: the scrape (ref/scrape, "3D Graph/...", 52 frames) and v1g3d_ref/
           (the emulator's OS 02.20, cgemu --os, 21 and 22 Dec 2026; keys.json: each one's keys from HOME and its picture):
           the Function tab, Type, the templates' lists and forms, typing and its errors, Tools, Settings, View Window, the
           empty graph (box, axes, numbers, letters) turned, zoomed and at other windows, Trace, cross sections, Graph
           Solve's words, Sketch. Masked: the text cursor
2. drawn   graphs with a surface: ours is smooth where Casio's is made of flat pieces, so "max" pixels may differ (keys.json)
3. smooth  a sphere's outline is a circle within 1 px, turned and zoomed; no holes in a sphere, a plane, a saddle, a cylinder
4. turning  there and back is the same picture to the pixel
5. speed   the calculator's build in the emulator (cgemu): draw and turn no slower than Casio's own times there
6. keeps   the record over an exit; Undo; Intersection in exact fractions (CG100+)
7. search  HOME's search: the app, its templates (they open at their form), its settings (last of all)
8. themes  every theme: no colour a theme does not map (SIM_THEMECHECK), the page the theme's; Full Screen"""
import json, re, sys, numpy as np, subprocess, io, os, tempfile, shutil
import scratch
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from ref_index import scrape
import partfiles
import emustore
from conform import cursor_mask, list_strip_mask
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = '../sim/build/sim'
clean = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
env = dict(clean, SIM_APP='os', SIM_VANILLA='1', SIM_RAD='1', SIM_LOWER='0')
words = sys.argv[1:]
sheet = '-v' in words
words = [w for w in words if w != '-v']
passed = total = 0

def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if sheet or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:300]))

#--- 1, 2. frames ------------------------------------------------------------------------------------
def q(im):
    a = np.asarray(im, int)
    return np.stack([a[..., 0] >> 3, a[..., 1] >> 2, a[..., 2] >> 3], axis=2)

cases = []
for x in scrape('3D Graph/'):
    if x['path'].startswith('3D Graph/'):
        cases.append((x['path'][len('3D Graph/'):], x['keys'], 'ref/scrape/frames/%s.png' % x['frame'], 0))
for n, v in sorted(json.load(open('v1g3d_ref/keys.json')).items()):
    cases.append(('os/' + n, v['keys'].split(), 'v1g3d_ref/%s.png' % v['png'], v.get('max', 0)))
cases = [c for c in cases if not words or any(w in c[0] for w in words)]

def one(c):
    name, keys, ref, most = c
    r = subprocess.run([SIM] + keys, capture_output=True, env=env, timeout=120)
    if r.returncode or not r.stdout:
        return name, -1, 'sim failed %s %s' % (r.returncode, r.stderr[-300:])
    imb = Image.open(io.BytesIO(r.stdout)).convert('RGB')
    ima = Image.open(ref).convert('RGB').crop((0, 0, 384, 216))
    d = (q(ima) != q(imb)).any(axis=2)
    d &= ~list_strip_mask(d)
    if d.any():
        ka, kb = ((np.asarray(i) < 8).all(axis=2) for i in (ima, imb))
        m = cursor_mask(ka) | cursor_mask(kb)
        m[:25] = m[193:] = False
        d &= ~m
    n = int(d.sum())
    if sheet and n > most:
        s = Image.new('RGB', (1160, 216), (255, 0, 255))
        s.paste(ima, (0, 0)); s.paste(imb, (388, 0))
        dd = np.asarray(imb).copy(); dd[d] = (255, 128, 0)
        s.paste(Image.fromarray(dd), (776, 0))
        os.makedirs('conform/v1g3d', exist_ok=True)
        s.save('conform/v1g3d/' + name.replace('/', '_').replace('>', '') + '.png')
    if n <= most: return name, 0, ''
    ys, xs = np.nonzero(d)
    return name, n, 'x %d-%d y %d-%d (max %d)' % (xs.min(), xs.max(), ys.min(), ys.max(), most)

with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, cases))
for name, n, info in res:
    total += 1
    passed += n == 0
    if n: print('%-44s %d  %s' % (name, n, info))
if words:
    print('v1g3dtest: passed %d of %d (frames only)' % (passed, total))
    sys.exit()

#--- 3. smooth ---------------------------------------------------------------------------------------
def run(keys, plus=True, **kw):
    e = dict(clean, SIM_APP='os', SIM_RAD='1', SIM_TEXTLOG='1')
    if not plus: e.update(SIM_VANILLA='1', SIM_LOWER='0')
    e.update(kw)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, env=e, timeout=300)
    return p.returncode, p.stdout, p.stderr.decode('latin1')
def last(err):
    i = max(err.rfind('\nKEY '), 0)
    return [l.split(' ', 3)[3] for l in err[i:].splitlines() if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
def pic(keys, **kw):
    out = run(keys, plus=False, **kw)[1]
    return np.asarray(Image.open(io.BytesIO(out)).convert('RGB'), int)
BARE = '9 SETTINGS 3 4 5 BACK '                     # no axes, no box, no letters: the surface alone
GO = 'NEXTTAB OK OK '
SPHERE = 'OK 1 DOWN DOWN OK OK 0 EXE 0 EXE 0 EXE %s EXE EXE '
def surface(a):
    m = (a < 240).any(axis=2)
    m[:24] = False; m[212:] = False
    return m
def inside(m):
    """page pixels with the surface on both sides of them in their row and their column"""
    l = np.maximum.accumulate(m, axis=1) & np.maximum.accumulate(m[:, ::-1], axis=1)[:, ::-1]
    u = np.maximum.accumulate(m, axis=0) & np.maximum.accumulate(m[::-1], axis=0)[::-1]
    return int((l & u & ~m).sum())
for name, r, keys in (('as it opens', '2', ''), ('turned', '2', 'LEFT LEFT LEFT '), ('from above', '2', 'UP UP UP UP UP '), ('small', '1', ''),
                      ('zoomed in', '2', 'PLUS PLUS PLUS '), ('zoomed out', '2', 'MINUS MINUS MINUS ')):
    m = surface(pic(BARE + SPHERE % r + GO + keys))
    ys = np.nonzero(m.any(axis=1))[0]
    xs = np.nonzero(m.any(axis=0))[0]
    pts = [(x, y) for y in ys for x in (m[y].argmax(), 383 - m[y][::-1].argmax())] + [(x, y) for x in xs for y in (m[:, x].argmax(), 215 - m[:, x][::-1].argmax())]
    p = np.array(pts, float)
    A = np.c_[2 * p, np.ones(len(p))]
    cx, cy, c = np.linalg.lstsq(A, (p ** 2).sum(axis=1), rcond=None)[0]
    R = (c + cx * cx + cy * cy) ** .5
    off = np.abs(np.hypot(p[:, 0] - cx, p[:, 1] - cy) - R).max()
    check('a sphere %s: a circle within 1 px, no hole' % name, len(p) > 40 and off <= 1.0 and inside(m) == 0, (round(R, 2), round(off, 2), inside(m)))
CYL = 'OK 1 DOWN DOWN DOWN OK 2 EXE MINUS 2 EXE 2 EXE 0 EXE 0 EXE EXE '
PLANE = 'OK 1 DOWN OK OK %s EXE EXE '
for name, k in (('Z=1', 'OK 2 1 EXE '), ('X+Y+Z=0', PLANE % '1 EXE 1 EXE 1 EXE 0'), ('X+2Y+3Z=1', PLANE % '1 EXE 2 EXE 3 EXE MINUS 1'), ('Z=-X/2', 'OK 2 MINUS XTT DIV 2 EXE '),
                ('a cylinder', CYL)):
    for t in ('', 'LEFT LEFT ', 'UP LEFT LEFT LEFT LEFT LEFT '):
        m = surface(pic(BARE + k + GO + t))
        check('%s %s: no hole, no crack' % (name, t or 'as it opens'), m.sum() > 1500 and inside(m) == 0, (int(m.sum()), inside(m)))

#--- 4. turning ---------------------------------------------------------------------------------------
SADDLE = 'OK 2 XTT SQUARE MINUS ALPHA MINUS SQUARE EXE '
for name, k in (('a sphere', SPHERE % '2'), ('a saddle', SADDLE)):
    a = pic('9 ' + k + GO)
    check('%s: turned there and back is the same picture' % name, all((pic('9 ' + k + GO + t) == a).all() for t in ('LEFT RIGHT', 'UP DOWN', 'LEFT UP RIGHT DOWN')))
    check('%s: turned is another' % name, (pic('9 ' + k + GO + 'LEFT') != a).any())

#--- 5. speed: Casio's in the emulator (raw keys): a sphere drawn 4,560 ms, turned 260; Z=X²-Y² 2,840 and 340 ----
VG = os.path.expanduser('~/dev/cg100/v1giac')
def ms(key, step, n, setup):
    """from the key to the last change of the frame under the status bar"""
    if not os.path.exists(emustore.CGEMU): return 99997
    from onbcfg import seen_cfg
    d = tempfile.mkdtemp()
    try:
        st = []
        for k in setup.split(): st += [k] if k.startswith('wait=') else [k, 'wait=300']
        st += ['shot=%s/s.png' % d, key]
        for i in range(n): st += ['shot=%s/%d.png' % (d, i), 'wait=%d' % step]
        p = emustore.cgemu(st, '../CGOS.g3a', [(os.path.expanduser('~/dev/cu-loader-flash3/build/mpm.bin'), 'mpm.bin'), (seen_cfg(SI_LINES=1), 'CG100P.CFG')],
                           opts=['--raw', '--key-ms', '20'])
        if p.returncode: return 99999
        f = [Image.open('%s/%s.png' % (d, i)).convert('RGB').crop((0, 24, 384, 216)).tobytes() for i in ['s'] + list(range(n))]
        ch = [i for i in range(n) if f[i + 1] != f[i]]
        return 20 + ch[-1] * step if ch and ch[-1] < n - 2 else 99998
    finally:
        shutil.rmtree(d, ignore_errors=True)
jobs = [('a sphere drawn', 'OK', 100, 60, '9 ' + SPHERE % '2' + 'NEXTTAB', 4560), ('a sphere turned', 'LEFT', 20, 30, '9 ' + SPHERE % '2' + 'NEXTTAB OK wait=6000 OK', 260),
        ('Z=X²-Y² drawn', 'OK', 100, 40, '9 ' + SADDLE + 'NEXTTAB', 2840), ('Z=X²-Y² turned', 'LEFT', 20, 30, '9 ' + SADDLE + 'NEXTTAB OK wait=6000 OK', 340)]
with ThreadPoolExecutor(4) as ex:
    for (name, _, _, _, _, casio), t in zip(jobs, ex.map(lambda j: ms(*j[1:5]), jobs)):
        check('speed: %s in %d ms (Casio %d)' % (name, t, casio), t <= casio, t)

#--- 6. keeps ------------------------------------------------------------------------------------------
tmp = tempfile.mkdtemp()
try:
    run('9 ' + SPHERE % '2' + SADDLE.replace('OK 2', 'DOWN OK 2') + 'UP UP UP OK 3 4 EXE HOME PAUSE=6000', SIM_STORE=tmp)
    rc, out, err = run('9', SIM_STORE=tmp); t = last(err)
    check('the record: the sphere and Z=', any('Sphere' in x for x in t) and any(x == '2' for x in t), t)
    rc, out, err = run('9 NEXTTAB OK', SIM_STORE=tmp)
    check('the record: it draws', rc == 0 and len(set(out)) > 3)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
empty = run('9')[1]
a = run('9 ' + SPHERE % '2')[1]
check('Delete empties the row, Undo brings it back', run('9 ' + SPHERE % '2' + 'DEL OK')[1] == empty and run('9 ' + SPHERE % '2' + 'DEL OK SHIFT BACK')[1] == a,
      last(run('9 ' + SPHERE % '2' + 'DEL OK SHIFT BACK')[2]))

THREE = ('9 ' + PLANE % '1 EXE 2 EXE 3 EXE MINUS 1' + 'DOWN ' + PLANE % '3 EXE MINUS 1 EXE 2 EXE MINUS 2'
         + 'DOWN OK 1 OK OK 1 EXE 0 EXE 0 EXE 2 EXE 3 EXE 4 EXE EXE ' + GO + 'TOOLS 2 2 ')
t = last(run(THREE)[2]); v = last(run(THREE, plus=False)[2])
check('CG100+: two planes meet at exact fractions, the OS at decimals', any(x.startswith('X=5/7') for x in t) and any(x.startswith('X=0.7142') for x in v), (t, v))
t = last(run(THREE + 'PGUP PGUP')[2])
check('CG100+: a plane and a line: 9/11, -3/11, -4/11', any(x == 'X=9/11' for x in t) and any(x.endswith('3/11') for x in t), t)

#--- 7. search -----------------------------------------------------------------------------------------
L = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR',
         L='RPAR', M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
def typed(w):
    return ' DOT '.join(' '.join(L[c] for c in x) for x in w.upper().split())
SEARCH = 'HOME CATALOG '
for w in ('three dimensional', 'surface', 'dimensional'):
    t = last(run(SEARCH + typed(w))[2])
    check('search %s lists 3D Graph' % w.upper(), any(x == '3D Graph' for x in t), t[:8])
for w, title in (('sphere', 'Select Sphere Type'), ('cylinder', 'Cylinder'), ('cone', 'Cone'), ('plane', 'Select Plane Type')):
    t = last(run(SEARCH + typed(w))[2])
    n = [x for x in t if not x.startswith('Search')]
    i = next((i for i, x in enumerate(n) if x.startswith('3D ' + w.capitalize())), -1)
    check('search %s lists its template' % w.upper(), i >= 0, n)
    t = last(run(SEARCH + typed(w) + ' DOWN' * max(i, 0) + ' EXE')[2])
    check('... EXE opens it', any(title in x for x in t), t[:6])
t = last(run(SEARCH + typed('dimensional box'))[2])
check('search DIMENSIONAL BOX: Box, 3D Graph Settings', any('Box' in x and '3D Graph Settings' in x for x in t), t[:8])
rows = re.findall(r'^SETROW (\d+)\|([^|]*)\|([^|]*)\|(-?\d+)', run(SEARCH + 'COMMA', SIM_SETLIST='1')[2], re.M)
g3 = [int(i) for i, l, w, r in rows if w == '3D Graph Settings']
oth = [int(i) for i, l, w, r in rows if w != '3D Graph Settings' and 'LGBTQ+' not in (l, w[-6:])]     # (V200PRIDE: the themes by name after these)
check('Settings search: its 5 rows after every other, in the 128 search holds', len(g3) == 5 and min(g3) > max(oth) and max(g3) < 128, g3)

#--- 8. themes and Full Screen ----------------------------------------------------------------------------
out = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=dict(clean, SIM_APP='os')).stdout
NT = int(re.search(r'THEMES (\d+)', out).group(1))
BG = {int(i): int(b, 16) for i, b in re.findall(r'^PAL (\d+)\|[^|]*\|bg=([0-9a-f]{4})', out, re.M)}
TWO = '9 ' + SPHERE % '2' + 'DOWN ' + PLANE % '1 EXE 1 EXE 1 EXE 0'
LINES = '9 OK 1 OK DOWN OK 1 EXE 0 EXE 0 EXE 0 EXE 0 EXE 1 EXE EXE DOWN ' + PLANE % '1 EXE 1 EXE 1 EXE 0'
SCR = {'empty': '9', 'rows': TWO, 'type': '9 OK', 'templates': '9 OK 1', 'lines': '9 OK 1 OK', 'planes': '9 OK 1 DOWN OK', 'line form': '9 OK 1 OK OK 1',
       'plane form': '9 OK 1 DOWN OK DOWN OK 1 EXE', 'invalid': '9 OK 1 OK OK EXE', 'cylinder': '9 OK 1 UP UP OK', 'typing a radius': '9 OK 1 UP UP OK 2',
       'tools': TWO + 'TOOLS', 'colours': TWO + 'TOOLS 3', 'typing': '9 OK 2 XTT SQUARE MINUS', 'view window': TWO + 'NEXTTAB', 'settings': '9 SETTINGS',
       'graph': TWO + 'NEXTTAB OK', 'no tabs': TWO + GO, 'graph tools': TWO + 'NEXTTAB OK TOOLS', 'trace': TWO + 'NEXTTAB OK TOOLS 3',
       'section': TWO + 'NEXTTAB OK TOOLS 2 1 1', 'its value': TWO + 'NEXTTAB OK TOOLS 2 1 1 1', 'intersect': LINES + 'NEXTTAB OK TOOLS 2 2',
       'relation': LINES + 'NEXTTAB OK TOOLS 2 3', 'sketch': TWO + 'NEXTTAB OK TOOLS 6'}
def theme(a):
    t, n = a
    lg = scratch.DIR + '/v1g3d_%d_%d_%s.log' % (os.getpid(), t, n.replace(' ', '_'))
    rc = run(SCR[n], SIM_THEME=str(t), SIM_THEMECHECK='1', SIM_THEMELOG=lg)[0]
    bad = open(lg).read().strip() if os.path.exists(lg) else ''
    if os.path.exists(lg): os.remove(lg)
    return t, n, rc, bad
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(theme, [(t, n) for t in range(1, NT) for n in SCR]))
for n in SCR:
    bad = [(t, rc, b[:120]) for t, m, rc, b in res if m == n and (rc or b)]
    check('themes: %s in all %d' % (n, NT - 1), not bad, bad)
def panel(a):
    t, n = a
    im = np.asarray(Image.open(io.BytesIO(run(SCR[n], SIM_THEME=str(t), SIM_PANEL='1')[1])).convert('RGB'), int)
    return t, n, im
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(panel, [(t, n) for t in range(1, NT) for n in ('graph', 'trace', 'templates')]))
def rgb(c): return (c >> 11, c >> 5 & 63, c & 31)
bad = []
for t, n, im in res:
    if n == 'templates': continue
    p = im[60:180, 12:60] if n == 'graph' else im[60:120, 12:60]
    got = {(r >> 3, g >> 2, b >> 3) for r, g, b in p.reshape(-1, 3)}
    if got != {rgb(BG[t])}: bad.append((t, n, sorted(got)[:3]))
check("themes: the graph is on the theme's page, black ones too", not bad, bad[:4])
bad = []
for t, n, im in res:
    if n == 'graph' and len({tuple(x) for x in im[200:212, 365:371].reshape(-1, 3)}) > 1 and t not in (12, 23, *range(29, 43)): bad.append(t)
check('themes: the arrow after the lit Graph tab has no ghost (not Femboy, Gay, Syrup, the flags, Great Sage: their bar has a gradient or a pattern)', not bad, bad)
bad = []
for t, n, im in res:
    if n == 'templates':
        c = {(r >> 3, g >> 2, b >> 3) for r, g, b in im[106:146, 294:364].reshape(-1, 3)}
        if not {(0, 0, 31), (0, 63, 31)} <= c: bad.append((t, sorted(c)))
check("themes: a template's picture keeps its mesh (two blues)", not bad, bad[:3])
for n in SCR:
    rc, out, err = run(SCR[n], SIM_FULL='1')
    im = Image.open(io.BytesIO(out)) if out else None
    check('Full Screen: %s' % n, rc == 0 and im and im.size == (396, 224), im and im.size)
print('v1g3dtest: passed %d of %d' % (passed, total))
