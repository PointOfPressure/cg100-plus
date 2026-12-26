#!/usr/bin/env python3
"""V110GEOM: Geometry's fixes outside its own frames (v101geomtest has those).
    v110geomtest.py [-v]
1. search  HOME's search: GEOMETRY GRID lists Geometry's Grid and Grid Space settings and EXE opens Geometry's
           Settings; GRID alone lists none of Geometry's (its settings rows answer GEOMETRY + their own words
           only, after every other setting, so no novice's list moves: opt1test); REFLECTION and CONSTRUCTION
           list the Geometry app; Settings search lists Geometry's rows after System's (no other row's id moves).
2. themes  the measurement box (its tab, value bar, palette, lock) in every theme: no crash, and the simulator's
           readability check (SIM_THEMECHECK) finds nothing: the box is the drawing's page, not a tab bar, and
           its black part a black page (theme_no_tabbar, theme_black_page).
3. help    Key Help: the OS's own glyphs (the variable x 0x90, theta E6 47, times A9), "1 OK" where the OS
           has it, no "Deg" in the status bar: the frame is the OS's (cgemu) to 2 px.
4. source  the figure read at start goes through the heap (no 16 KB static: the giac build's 512 KiB, v1hwtest);
           Geometry's two zlib pictures are unpacked when it opens, not at start (v103powertest's ON times).
Prints 'passed N of M'."""
import io, json, os, re, subprocess, sys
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
    if VERB or not ok: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

def run(keys, **kw):
    env = dict(os.environ)
    for k in list(env):
        if k.startswith('SIM_'): env.pop(k)
    env.update(SIM_APP='os', SIM_TEXTLOG='1')
    env.update(kw)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=env, cwd=scratch.DIR)
    return p.returncode, p.stdout, p.stderr.decode('latin-1')

def last_texts(err):
    i = err.rfind('\nKEY ')
    return [l.split(' ', 3)[3] for l in err[i if i >= 0 else 0:].splitlines() if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]

L = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR',
         L='RPAR', M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
def typed(words):
    return ' DOT '.join(' '.join(L[c] for c in w) for w in words.upper().split())
SEARCH = 'HOME CATALOG '          # HOME's own search (v110search: letters with no ALPHA)

#--- 1. search ---------------------------------------------------------------------------------------
rc, _, err = run(SEARCH + typed('geometry grid'))
t = last_texts(err)
check('search GEOMETRY GRID: Grid and Grid Space, Geometry Settings', 'Grid  Geometry Settings' in t and 'Grid Space  Geometry Settings' in t, t[:6])
check('... under the Geometry app (its whole name typed: first)', t[1:2] == ['Geometry'], t[:4])
rc, _, err = run(SEARCH + typed('geometry grid') + ' DOWN EXE')
t = last_texts(err)
check('... Grid, EXE: Geometry\'s Settings (Angle, Length Unit, Grid ...)', 'Settings' in t and 'Grid' in t and 'Length Unit' in t, t[:8])
rc, _, err = run(SEARCH + typed('grid'))
t = last_texts(err)
check('search GRID: none of Geometry\'s settings (only with GEOMETRY typed)', t and not any('Geometry Settings' in x for x in t), t[:6])
rc, _, err = run(SEARCH + typed('geometry axes'))
t = last_texts(err)
check('search GEOMETRY AXES: Axes, Geometry Settings', 'Axes  Geometry Settings' in t, t[:6])
for w in ('reflection', 'construction', 'perpendicular'):
    rc, _, err = run(SEARCH + typed(w))
    i = err.find('Search: ' + w.upper())
    t = [l.split(' ', 3)[3] for l in err[i:].splitlines() if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
    rc2, _, err2 = run(SEARCH + typed(w) + ' ' + ' '.join(['DOWN'] * 12))
    t2 = last_texts(err2)
    check('search %s: the Geometry app listed' % w.upper(), any(x.startswith('Geometry') for x in t + t2), (t + t2)[:12])
rc, _, err = run(SEARCH + 'COMMA', SIM_SETLIST='1')     # (listed once search counts the settings)
rows = re.findall(r'^SETROW (\d+)\|([^|]*)\|([^|]*)\|', err, re.M)
geo = [int(i) for i, l, w in rows if w == 'Geometry Settings']
other = [int(i) for i, l, w in rows if w not in ('Geometry Settings', 'Conic Graphs Settings', 'Dyna Graph Settings', 'Financial Settings', '3D Graph Settings') and 'LGBTQ+' not in (l, w[-6:])]     # (V110CONIC, V110DYNA, V110FIN, V200PRIDE: theirs come after these)
check('Settings search: Geometry\'s rows (%d) after every other (%d)' % (len(geo), len(other)),
      len(geo) >= 5 and other and min(geo) > max(other), (geo, max(other) if other else None))

#--- 2. themes ---------------------------------------------------------------------------------------
kj = json.load(open('v101geom_ref/keys.json'))
out = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=dict(os.environ, SIM_APP='os')).stdout
NT = int(re.search(r'THEMES (\d+)', out).group(1))
names = [l[4:].split('|')[1] for l in out.splitlines() if l.startswith('PAL ')]
SCR = ['mb_ang2', 'pk_ang2', 'sc_tri_box', 'mb_kinds', 'mb_type', 'mb_lock', 'mb_poly', 'f1',
       # V101GEOM2: TOOLS > Animate (Edit Animations, its Times dialog and TOOLS, the table and its menus, the box's ^
       # menu, Go in its run, Store in List Memory)
       'anim_an_edit', 'anim_ed_5', 'anim_ed_anim_tools', 'anim_dt', 'anim_dt_tools2', 'anim_mb_r_anim', 'anim_go_s10',
       'anim_st_list', 'anim_tr']
def one(a):
    t, n = a
    lg = scratch.DIR + '/v110geom_%d_%s.log' % (t, n)
    if os.path.exists(lg): os.remove(lg)
    rc, _, _ = run(kj[n]['sim'], SIM_THEME=str(t), SIM_THEMECHECK='1', SIM_THEMELOG=lg, SIM_VANILLA='1')     # (the + has its own screens: v200geomboxtest)
    bad = open(lg).read().strip() if os.path.exists(lg) else ''
    if os.path.exists(lg): os.remove(lg)
    return t, n, rc, bad
with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(one, [(t, n) for t in range(1, NT) for n in SCR]))
for t in range(1, NT):
    bad = [(n, rc, b[:160]) for tt, n, rc, b in res if tt == t and (rc or b)]
    check('theme %s: the measurement box and Animate screens run and read (%d)' % (names[t], len(SCR)), not bad, bad[:2])
# V101GEOM3: Expression, Attached Angle, File > Open / Save As / Delete, the locks, the exact value (root, pi) in
# the box, Memory's GEOM group
SAVED = kj['g3_f_s3']['sim']
kj['mem_geom'] = {'sim': SAVED + ' HOME COS UP'}
kj['mem_geom_ok'] = {'sim': SAVED + ' HOME COS UP OK'}
kj['mem_geom_tools'] = {'sim': SAVED + ' HOME COS UP OK TOOLS'}
SCR3 = ['g3_ex_1', 'g3_ex_exe', 'g3_ex_two', 'g3_aa_0', 'g3_aa_ok', 'g3_aa_box', 'g3_nf_open', 'g3_lb_seg', 'g3_ps_len',
        'g3_ps_rad', 'g3_ps_slope', 'g3_k4_b1', 'g3_k4_b4', 'g3_l_both', 'g3_f_o1', 'g3_f_o2', 'g3_f_o5', 'g3_f_s1', 'g3_f_s2',
        'g3_f_x1', 'g3_f_d3', 'g3_f_d4', 'g3_f_d5', 'g3_op4', 'mem_geom', 'mem_geom_ok', 'mem_geom_tools']
with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(one, [(t, n) for t in range(1, NT) for n in SCR3]))
for t in range(1, NT):
    bad = [(n, rc, b[:160]) for tt, n, rc, b in res if tt == t and (rc or b)]
    check('theme %s: Expression, Attached Angle, File, locks, Memory GEOM run and read (%d)' % (names[t], len(SCR3)), not bad, bad[:2])
def full(n):
    rc, o, _ = run(kj[n]['sim'], SIM_FULL='1', SIM_VANILLA='1')
    return n, rc, len(o)
with ThreadPoolExecutor(16) as ex:
    fres = list(ex.map(full, SCR))
bad = [(n, rc) for n, rc, ln in fres if rc or not ln]
check('Full Screen: the measurement box and Animate screens run (%d)' % len(SCR), not bad, bad[:3])
with ThreadPoolExecutor(16) as ex:
    fres = list(ex.map(full, SCR3))
bad = [(n, rc) for n, rc, ln in fres if rc or not ln]
check('Full Screen: Expression, Attached Angle, File, locks, Memory GEOM run (%d)' % len(SCR3), not bad, bad[:3])

#--- 3. Key Help -------------------------------------------------------------------------------------
def frame(keys, **kw):
    rc, o, _ = run(keys, SIM_VANILLA='1', SIM_RAD='1', **kw)
    a = np.asarray(Image.open(io.BytesIO(o)).convert('RGB'), int)[:216, :384]
    return np.stack([a[..., 0] >> 3, a[..., 1] >> 2, a[..., 2] >> 3], axis=2)
for n in ('help0', 'help1', 'help6'):
    r = np.asarray(Image.open('v101geom_ref/%s.png' % n).convert('RGB'), int)
    r = np.stack([r[..., 0] >> 3, r[..., 1] >> 2, r[..., 2] >> 3], axis=2)
    d = int((frame(kj[n]['sim']) != r).any(axis=2).sum())
    check('Key Help %s: the OS\'s frame to 2 px (glyphs, 1 OK, no Deg)' % n, d <= 2, '%d px' % d)

#--- 4. source ---------------------------------------------------------------------------------------
g = open('../src/geom.c').read()
check('source: no static figure in geom_unpack (the heap: malloc(sizeof *F))', 'static gfig_t F' not in g and 'gfig_t *F = malloc(sizeof *F)' in g)
mp = open('../tools/mkpacked.py').read()
pa = open('../src/packed_assets.c').read()
check('source: Geometry\'s pictures are lazy (mkpacked LAZY, assets_unpack skips them, geom_run unpacks)',
      "LAZY = {'geom_icons', 'geom_kinds'}" in mp and 'int assets_unpack_lazy(void)' in pa and '#define NLAZY 2' in pa
      and pa.rfind('&img_geom_icons') > pa.rfind('&img_ps_icons') and 'assets_unpack_lazy();' in g)
print('v110geomtest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
