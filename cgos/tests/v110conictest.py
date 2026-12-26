#!/usr/bin/env python3
"""V110CONIC: Conic Graphs outside its own frames (v101conictest has those).
    v110conictest.py [-v]
1. home    the HOME cell opens the app, not "Coming in a future update"; apps.c has no stub for it
2. search  HOME's search: CONIC, PARABOLA, HYPERBOLA, ELLIPSE list Conic Graphs; CONIC GRID lists its Grid setting
           and EXE opens Conic Graphs' Settings; GRID alone lists none of its rows; its rows come after every other
3. themes  the lists, Setup, the View Window, the graph, a Graph Solve point and Modify in every theme: no crash,
           and the simulator's readability check (SIM_THEMECHECK) finds nothing
4. full    Full Screen: every tab and the graph run, extras on and off, and the graph uses the wider panel
5. store   the form, its values, the line colour and the View Window are there after CG100+ was closed
6. extras  + on: a polar Directrix is the line's own equation and the Asymptotes' slope the true one; + off: Casio's
7. maths   Graph Solve's numbers for each kind against the definition (focus, vertex, eccentricity, latus rectum)
8. bad     values out of a form's condition: "Invalid Setting", never a graph; Modify keeps the last good value
Prints 'passed N of M'."""
import io, json, os, re, shutil, subprocess, sys, tempfile
import scratch
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
VERB = '-v' in sys.argv
passed = total = 0

def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if VERB or not ok: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:400]))

def run(keys, **kw):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_RAD='1')
    env.update(kw)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=180, env=env, cwd=scratch.DIR)
    return p.returncode, p.stdout, p.stderr.decode('latin-1')

def last_texts(err):
    i = err.rfind('\nKEY ')
    return [l.split(' ', 3)[3] for l in err[i if i >= 0 else 0:].splitlines() if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]

L = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR',
         L='RPAR', M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
def typed(words):
    return ' DOT '.join(' '.join(L[c] for c in w) for w in words.upper().split())
SEARCH = 'HOME CATALOG '
def form(t, k, vals):
    """the keys from HOME to form k of type t with its values typed"""
    out = ['8'] + ['DOWN'] * t + ['OK'] + ['DOWN'] * k + ['OK']
    for v in vals:
        out += [{'-': 'MINUS', '.': 'DOT'}.get(c, c) for c in v] + ['EXE']
    return ' '.join(out)
GRAPH = ' EXE 1 '

#--- 1. home -----------------------------------------------------------------------------------------
for kw in ({}, {'SIM_VANILLA': '1'}):
    rc, _, err = run('8', **kw)
    t = last_texts(err)
    check('HOME 8 opens Conic Graphs %s' % kw, rc == 0 and 'Conic Graphs' in t and 'Cartesian' in t and not any('Coming' in x for x in t), t)
check('apps.c: no stub for conic_run', not re.search(r'(LATER|STUB)\(conic_run', open('../src/apps.c').read()))

#--- 2. search ---------------------------------------------------------------------------------------
for w in ('conic', 'parabola', 'hyperbola', 'ellipse', 'directrix'):
    rc, _, err = run(SEARCH + typed(w)); rc2, _, err2 = run(SEARCH + typed(w) + ' DOWN' * 12)
    t = last_texts(err) + last_texts(err2)
    check('search %s lists Conic Graphs' % w.upper(), any(x == 'Conic Graphs' for x in t), t[:14])
rc, _, err = run(SEARCH + typed('conic') + ' EXE')
check('search CONIC, EXE opens the app', 'Cartesian' in last_texts(err), last_texts(err)[:8])
rc, _, err = run(SEARCH + typed('conic grid'))
t = last_texts(err)
check('search CONIC GRID: Grid, Conic Graphs Settings', any('Grid' in x and 'Conic Graphs Settings' in x for x in t), t[:8])
rc, _, err = run(SEARCH + typed('conic grid') + ' DOWN EXE')
t = last_texts(err)
check('... EXE: Settings at Grid', 'Settings' in t and 'Grid' in t, t[:8])
rc, _, err = run(SEARCH + typed('grid'))
t = last_texts(err)
check('search GRID: none of its rows', t and not any('Conic Graphs Settings' in x for x in t), t[:8])
rc, _, err = run(SEARCH + 'COMMA', SIM_SETLIST='1')
rows = re.findall(r'^SETROW (\d+)\|([^|]*)\|([^|]*)\|(-?\d+)', err, re.M)
con = [int(i) for i, l, w, r in rows if w == 'Conic Graphs Settings']
oth = [int(i) for i, l, w, r in rows if w not in ('Conic Graphs Settings', 'Dyna Graph Settings', 'Financial Settings', '3D Graph Settings') and 'LGBTQ+' not in (l, w[-6:])]     # (V110DYNA, V110FIN, V200PRIDE: after these)
check('Settings search: its %d rows after every other' % len(con), len(con) == 9 and min(con) > max(oth), con)

#--- 3. themes ---------------------------------------------------------------------------------------
out = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=dict(os.environ, SIM_APP='os')).stdout
NT = int(re.search(r'THEMES (\d+)', out).group(1))
names = [l[4:].split('|')[1] for l in out.splitlines() if l.startswith('PAL ')]
P0 = form(0, 0, ['1', '2', '3']); HY = form(0, 7, ['2', '1', '0', '0'])
SCR = {'types': '8', 'cartesian': '8 OK DOWN', 'polar': '8 DOWN OK', 'param': '8 DOWN DOWN OK DOWN', 'setup': P0, 'lit': P0 + ' UP',
       'tools': P0 + ' TOOLS', 'colours': P0 + ' TOOLS 2', 'vwin': P0 + ' EXE', 'graph': P0 + GRAPH, 'focus': P0 + GRAPH + 'TOOLS 2 1 OK',
       'trace': P0 + GRAPH + 'TOOLS 3', 'modify': P0 + GRAPH + 'TOOLS 4 RIGHT', 'asym': HY + GRAPH + 'TOOLS 2 4', 'typing': P0 + ' UP 1 2'}
def one(a):
    t, n = a
    lg = scratch.DIR + '/v110conic_%d_%d_%s.log' % (os.getpid(), t, n)
    rc, _, _ = run(SCR[n], SIM_THEME=str(t), SIM_THEMECHECK='1', SIM_THEMELOG=lg)
    bad = open(lg).read().strip() if os.path.exists(lg) else ''
    if os.path.exists(lg): os.remove(lg)
    return t, n, rc, bad
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, [(t, n) for t in range(1, NT) for n in SCR]))
for t in range(1, NT):
    bad = [(n, rc, b[:160]) for tt, n, rc, b in res if tt == t and (rc or b)]
    check('theme %s: %d screens run and read' % (names[t], len(SCR)), not bad, bad[:4])

# a lit curve is a dither of three light blues: one theme colour for it, no dots (0x967f is also Casio's fill blue)
def lit_dots(t):
    def im(**kw): return np.array(Image.open(io.BytesIO(run('8 OK DOWN', **kw)[1])).convert('RGB')).astype(int)[97:142, 305:376]
    a, b = im(), im(SIM_THEME=str(t))
    p = b[(a[..., 2] > 200) & (a[..., 0] > 130) & (a[..., 0] < 170)]
    return names[t], len(p), int((p.max(0) - p.min(0)).max()) if len(p) else 999
with ThreadPoolExecutor(8) as ex: dots = list(ex.map(lit_dots, range(1, NT)))
check('themes: the lit row\'s curve is one colour in each (no dots)', all(n > 100 and d <= 24 for _, n, d in dots), [x for x in dots if x[2] > 24 or x[1] <= 100])
# the apps' pictures are unpacked after HOME's first frame, or before an app or the tour that opens without it
mk, hm, mn, ob = (open('../' + f).read() for f in ('tools/mkpacked.py', 'src/home.c', 'src/main.c', 'src/onboard.c'))
pa = open('../src/packed_assets.c').read()
rest = pa[:pa.index('#define NPACKED')].count('{ &img_') and [m for m in re.findall(r'\{ &img_(\w+), lz_', pa)]
cut = len(rest) - sum(int(re.search(r'#define %s (\d+)' % n, pa).group(1)) for n in ('NLAZY', 'NONE', 'NREST'))
check('start: only LZ pictures and HOME\'s first screen are unpacked before HOME (home_u0, u1, lit, solve zlib)',
      {'home_u0', 'home_u1', 'home_lit', 'home_solve'} <= set(rest[:cut]) and {'home_u2', 'home_sel'} <= set(rest[cut:]) and 'stat_tabs' in rest[cut:], rest[:cut])
loop = hm[hm.index('static int home_pick(void)'):]        # (V110PYTHON: home_run calls it)
check('start: ... the rest once HOME is drawn, before its first key; before a resumed app; before the tour; before cells 17-22',
      loop.index('else draw();') < loop.index('assets_unpack_rest();') < loop.index('key_wait();') and 'if(i >= 16) assets_unpack_rest();' in hm
      and mn.index('if(resume >= 0) assets_unpack_rest();') < mn.index('home_run()') and ob.rindex('assets_unpack_rest();') < ob.rindex(' run();'))

#--- 4. Full Screen ----------------------------------------------------------------------------------
for n, k in SCR.items():
    for kw in ({}, {'SIM_VANILLA': '1'}):
        rc, o, err = run(k, SIM_FULL='1', **kw)
        a = np.asarray(Image.open(io.BytesIO(o)).convert('RGB')) if o else np.zeros((1, 1, 3))
        check('full screen %s %s' % (n, kw), rc == 0 and a.shape[1] >= 384 and len(np.unique(a.reshape(-1, 3), axis=0)) > 1, (rc, a.shape))
rc, o, _ = run(P0 + GRAPH + 'DOWN UP', SIM_FULL='1')
a = np.asarray(Image.open(io.BytesIO(o)).convert('RGB')).astype(int)
blue = (a[..., 2] > 200) & (a[..., 0] < 60) & (a[..., 1] < 60)
check('full screen: the curve runs to the panel\'s last columns', a.shape[1] > 384 and blue[:, -4:].any(), a.shape)

#--- 5. storage --------------------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as d:
    k = form(0, 6, ['3', '2', '1', '-1']) + ' TOOLS 2 3 BACK TOOLS 1 1 3 BACK HOME PAUSE=6000'
    rc, _, _ = run(k, SIM_STORE=d)
    rc2, o, err = run('8', SIM_STORE=d)
    t = ' '.join(last_texts(err))
    check('stored: back in Setup with its values', rc == rc2 == 0 and 'A=' in t and re.search(r'A= *3', t) and re.search(r'B= *2', t) and re.search(r'H= *1', t) and re.search(r'K= *\S+1', t), t)
    a = np.asarray(Image.open(io.BytesIO(o)).convert('RGB')).astype(int)
    red = ((a[..., 0] > 200) & (a[..., 1] < 60) & (a[..., 2] < 60)).sum()
    check('stored: the line colour (a red box)', red > 100, red)
    rc, _, err = run('8 TOOLS 1', SIM_STORE=d)
    rc, _, err0 = run(form(0, 6, ['3', '2', '1', '-1']) + ' TOOLS 1 1 3 TOOLS')
    want = run(form(0, 6, ['3', '2', '1', '-1']) + ' TOOLS 1 1 3')[2]
    num = lambda e: [x for x in last_texts(e)[last_texts(e).index('View Window'):] if re.search(r'[0-9]$', x)] if 'View Window' in last_texts(e) else []
    check('stored: the View Window', num(err) and num(err) == num(want), (num(err), num(want)))
    for f in os.listdir(d):
        p = os.path.join(d, f)
        if os.path.isfile(p) and f.upper().endswith('.VAR'):
            b = bytearray(open(p, 'rb').read())
            for i in range(len(b) // 2, len(b)): b[i] ^= 0x5a
            open(p, 'wb').write(bytes(b))
    rc, _, err = run('8 OK OK', SIM_STORE=d)
    check('a damaged record: the app still opens', rc == 0 and last_texts(err), rc)

#--- 6. extras ---------------------------------------------------------------------------------------
def gs(t, k, vals, item, **kw):
    rc, _, err = run(form(t, k, vals) + GRAPH + 'TOOLS 2 %d' % item, **kw)
    return last_texts(err)
t = gs(1, 0, ['2'], 2); u = gs(1, 0, ['2'], 2, SIM_VANILLA='1')
check('polar Directrix, + on: X=-2', any(x == 'X=\\x872' for x in t), t)
check('polar Directrix, + off: Casio\'s text (=P)', any(x.endswith('=P') for x in u), u)
t = gs(1, 11, ['2', '1'], 4); u = gs(1, 11, ['2', '1'], 4, SIM_VANILLA='1')
check('polar Asymptotes, + on: the slope 1.732', any('SLOPE' in x and '1.732' in x for x in t), t)
check('polar Asymptotes, + off: Casio\'s 1.047', any('SLOPE' in x and '1.047' in x for x in u), u)

#--- 7. maths ----------------------------------------------------------------------------------------
V = dict(SIM_VANILLA='1')
def has(ts, *want): return all(w in ts for w in want)
M = '\\x87'
for what, a, want in (
    ('X=(Y-2)^2/4+3: focus (4,2)', (0, 0, ['.25', '2', '3'], 1), ('X=4', 'Y=2')),
    ('... directrix X=2', (0, 0, ['.25', '2', '3'], 2), ('X=2',)),
    ('... latus rectum 4', (0, 0, ['.25', '2', '3'], 5), ('L=4',)),
    ('... eccentricity 1', (0, 0, ['.25', '2', '3'], 6), ('e=1',)),
    ('Y=X^2-2X-3: vertex (1,-4)', (0, 3, ['1', '-2', '-3'], 3), ('X=1', 'Y=' + M + '4')),
    ('... x-intercept -1 first', (0, 3, ['1', '-2', '-3'], 7), ('X=' + M + '1', 'Y=0')),
    ('... y-intercept -3', (0, 3, ['1', '-2', '-3'], 8), ('X=0', 'Y=' + M + '3')),
    ('circle X2+Y2-2X-4Y-4=0: centre (1,2)', (0, 5, ['1', '-2', '-4', '-4'], 1), ('X=1', 'Y=2')),
    ('... radius 3', (0, 5, ['1', '-2', '-4', '-4'], 2), ('r=3',)),
    ('ellipse 5,4: focus (3,0)', (0, 6, ['5', '4', '0', '0'], 1), ('X=3', 'Y=0')),
    ('... eccentricity 0.6', (0, 6, ['5', '4', '0', '0'], 4), ('e=0.6',)),
    ('hyperbola 3,4: focus (5,0)', (0, 7, ['3', '4', '0', '0'], 1), ('X=5', 'Y=0')),
    ('hyperbola up 3,4: focus (0,5)', (0, 8, ['3', '4', '0', '0'], 1), ('X=0', 'Y=5')),
    ('parametric circle 1,2,3: radius 3', (2, 2, ['1', '2', '3'], 2), ('r=3',))):
    t = gs(*a, **V)
    check('Graph Solve ' + what, has(t, *want), t)

#--- 8. bad values -----------------------------------------------------------------------------------
for what, k in (('A=0', form(0, 0, ['0', '1', '1'])), ('R=-1', form(0, 4, ['0', '0', '-1'])), ('E=1 in an ellipse', form(1, 7, ['1', '2'])),
                ('E=0.5 in a hyperbola', form(1, 11, ['.5', '2'])), ('no real circle', form(0, 5, ['1', '0', '0', '4']))):
    for go in (' EXE', ' NEXTTAB'):
        t = last_texts(run(k + go)[2])
        check('%s,%s: Invalid Setting' % (what, go), 'Invalid Setting' in t, t)
rc, _, err = run(form(0, 0, ['1', '0', '0']) + GRAPH + 'TOOLS 4 LEFT')
check('Modify to A=0: Invalid Setting', 'Invalid Setting' in last_texts(err), last_texts(err))
rc, _, err = run(form(0, 0, ['1', '0', '0']) + GRAPH + 'TOOLS 4 LEFT BACK')
check('... and A stays 1', '=1' in last_texts(err), last_texts(err))
print('v110conictest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
