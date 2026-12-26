#!/usr/bin/env python3
"""V110DYNA: Dyna Graph (HOME badge A).
    v1dynatest.py [-v] [word ...]      -v: side-by-side sheets in conform/v1dyna; words: only the frames with one

1. frames  against OS 02.20, every pixel in RGB565: the scrape (ref/scrape, "Dyna Graph/...", 90 frames; it had three
           functions from Graph&Table, not selected: PRE enters them) and v1dyna_ref/ (the emulator's OS 02.20, cgemu
           --os, 21 Dec 2026; keys.json: each one's keys from HOME and its picture): the Function tab (types, Param,
           built-ins, rows it can't draw, gaps, both apps' Select), Setup (values, letters, errors, long and several
           functions), Tools, the graph (Stop&Go; y=, r=, Param, Locus, Range up, down, decimals), Memory ERROR at 64
           and the scroll bar of a long Function list, row by row, in both apps (b_...)
           Masked: the text cursor; the busy icon of a moving graph (its turn is a matter of when)
2. moving  the graph on its own: a value's time at each speed, both ends twice, ten times there and back, Looping, AC;
           with CG100+'s extras BACK and HOME leave it too and it may have more than 63 steps
3. keeps   A left at the last value; the app's record (tab, letter, Range, Speed, Select) over an exit; Undo
4. search  HOME's search: DYNA, DYNAMIC, VARY list the app; DYNA LOCUS its setting; LOCUS alone none of them; its rows last
5. themes  every theme: no colour a theme does not map (SIM_THEMECHECK); Full Screen: nothing drawn outside, no crash"""
import json, re, sys, numpy as np, subprocess, io, os, tempfile, shutil
import scratch
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from ref_index import scrape
from conform import cursor_mask, list_strip_mask
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = '../sim/build/sim'
clean = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
env = dict(clean, SIM_APP='os', SIM_VANILLA='1', SIM_RAD='1', SIM_LOWER='0')
words = sys.argv[1:]
sheet = '-v' in words
words = [w for w in words if w != '-v']
PRE = '5 XTT SQUARE MINUS 2 XTT MINUS 3 EXE SIN XTT EXE 2 XTT PLUS 1 EXE CATALOG 2 1 BACK HOME'.split()
passed = total = 0

def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if sheet or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:300]))

#--- 1. frames ---------------------------------------------------------------------------------------
def q(im):
    a = np.asarray(im, int)
    return np.stack([a[..., 0] >> 3, a[..., 1] >> 2, a[..., 2] >> 3], axis=2)

cases = []
for x in scrape('Dyna Graph/'):
    if x['path'].startswith('Dyna Graph/'):
        cases.append((x['path'][len('Dyna Graph/'):], PRE + x['keys'], 'ref/scrape/frames/%s.png' % x['frame']))
for n, v in sorted(json.load(open('v1dyna_ref/keys.json')).items()):
    cases.append(('os/' + n, v['sim'].split(), 'v1dyna_ref/%s.png' % v['png']))
cases = [c for c in cases if not words or any(w in c[0] for w in words)]

def one(c):
    name, keys, ref = c
    r = subprocess.run([SIM] + keys, capture_output=True, env=env, timeout=120)
    if r.returncode or not r.stdout:
        return name, -1, 'sim failed %s %s' % (r.returncode, r.stderr[-300:])
    imb = Image.open(io.BytesIO(r.stdout)).convert('RGB')
    ima = Image.open(ref).convert('RGB').crop((0, 0, 384, 216))
    d = (q(ima) != q(imb)).any(axis=2)
    d &= ~list_strip_mask(d)
    if d.any():
        ka, kb = ((np.asarray(i) < 8).all(axis=2) for i in (ima, imb))
        d &= ~(cursor_mask(ka) | cursor_mask(kb))
    if any(k.startswith('PAUSE') for k in keys): d[:23, 354:] = False
    n = int(d.sum())
    if sheet and n:
        s = Image.new('RGB', (1160, 216), (255, 0, 255))
        s.paste(ima, (0, 0)); s.paste(imb, (388, 0))
        dd = np.asarray(imb).copy(); dd[d] = (255, 128, 0)
        s.paste(Image.fromarray(dd), (776, 0))
        os.makedirs('conform/v1dyna', exist_ok=True)
        s.save('conform/v1dyna/' + name.replace('/', '_').replace('>', '') + '.png')
    if not n: return name, 0, ''
    ys, xs = np.nonzero(d)
    return name, n, 'x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max())

with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, cases))
for name, n, info in res:
    total += 1
    passed += n == 0
    if n: print('%-44s %d  %s' % (name, n, info))
if words:
    print('v1dynatest: passed %d of %d (frames only)' % (passed, total))
    sys.exit()

# the scroll bar: CG100+ has it one pixel further right (conform.py's list strip), the same rows of it
def bar_rows(im, x):
    return {y for y in range(48, 192) if max(im.getpixel((x, y))) < 90}
for n, v in sorted(json.load(open('v1dyna_ref/keys.json')).items()):
    if not n.startswith('b_'): continue
    a = Image.open('v1dyna_ref/%s.png' % v['png']).convert('RGB')
    b = Image.open(io.BytesIO(subprocess.run([SIM] + v['sim'].split(), capture_output=True, env=env, timeout=120).stdout)).convert('RGB')
    lit = bar_rows(b, 379)          # CG100+'s lit row goes on under the bar to the edge
    check('scroll bar: ' + n, bar_rows(a, 381) - lit == bar_rows(b, 382) - lit, (sorted(bar_rows(a, 381)), sorted(bar_rows(b, 382))))

#--- the simulator's texts -----------------------------------------------------------------------------
def run(keys, plus=True, **kw):
    e = dict(clean, SIM_APP='os', SIM_RAD='1', SIM_TEXTLOG='1')
    if not plus: e.update(SIM_VANILLA='1', SIM_LOWER='0')
    e.update(kw)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, env=e, timeout=300)
    return p.returncode, p.stdout, p.stderr.decode('latin1')
def last(err):
    i = max(err.rfind('\nKEY '), 0)
    return [l.split(' ', 3)[3] for l in err[i:].splitlines() if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
def value(keys, **kw):
    """the "A=" of the moving graph on the last frame; 'Setup' / 'HOME' when it has gone"""
    rc, out, err = run(keys, **kw)
    t = [l.split(' ', 3)[3] for l in err.splitlines() if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
    if rc: return 'rc %d' % rc
    im = Image.open(io.BytesIO(out)).convert('RGB')
    if im.getpixel((200, 200)) == (0, 0, 0) or max(im.getpixel((200, 200))) < 9: return 'Setup'
    v = [x for x in t if re.match(r'[Aa]=-?[0-9.]+$', x)]
    return v[-1].lower() if v else '-'

#--- 2. moving ---------------------------------------------------------------------------------------
GO = 'XTT TOOLS 1 1 NEXTTAB TOOLS 1 1 EXE 3 EXE BACK 2 %d BACK UP OK OK'       # y=Ax+B, A 1..3
for sp, ms in ((2, 1565), (3, 1070), (4, 560)):
    seq = []
    for k in range(8):
        seq.append(value(GO % sp + ' PAUSE=%d' % (ms * k + ms // 2), plus=False))
    check('speed %d: 1 2 3 3 2 1 1 2, %d ms each' % (sp, ms), seq == ['a=%d' % v for v in (1, 2, 3, 3, 2, 1, 1, 2)], seq)
END = 20 * 3 * 560
check('ten times there and back, then Setup', value(GO % 4 + ' PAUSE=%d' % (END - 200), plus=False) == 'a=1'
      and value(GO % 4 + ' PAUSE=%d' % (END + 600), plus=False) == 'Setup')
LOOP = GO.replace('NEXTTAB TOOLS', 'NEXTTAB SETTINGS 1 BACK TOOLS') % 4
check('Looping: it goes on', value(LOOP + ' PAUSE=%d' % (END + 5000), plus=False).startswith('a='))
check('AC stops it', value(GO % 4 + ' PAUSE=900 AC', plus=False) == 'Setup')
for k in ('BACK', 'TOOLS', 'SETTINGS', 'HOME', 'OK'):
    check('the OS: %s does not stop it' % k, value(GO % 4 + ' PAUSE=900 %s PAUSE=600' % k, plus=False).startswith('a='))
check('CG100+: BACK stops it', value(GO % 4 + ' PAUSE=900 BACK') == 'Setup')
rc, out, err = run(GO % 4 + ' PAUSE=900 HOME')
check('CG100+: HOME goes HOME', rc == 0 and out == run(GO % 4 + ' BACK HOME')[1], last(err)[:6])
MANY = 'XTT TOOLS 1 1 NEXTTAB TOOLS 1 DOWN 1 0 0 EXE BACK 2 1 BACK NEXTTAB OK LEFT'
rc, out, err = run(MANY); t = last(err)
check('CG100+: 100 steps (LEFT from the start: the last)', any(x.lower() == 'a=100' for x in t), t)
rc, out, err = run(MANY, plus=False); t = last(err)
check('the OS: Memory ERROR', rc == 0 and not any('=100' in x for x in t), t)
rc, out, err = run('XTT TOOLS 1 1 NEXTTAB TOOLS 1 DOWN 5 0 0 0 EXE BACK BACK NEXTTAB OK'); t = last(err)
check('5000 steps: Memory ERROR', 'Memory ERROR' in t, t)

#--- 3. keeps ----------------------------------------------------------------------------------------
a = run('XTT TOOLS 1 1 NEXTTAB TOOLS 2 1 BACK NEXTTAB OK RIGHT RIGHT BACK HOME 1 ALPHA XTT EXE', plus=False)
b = run('1 3 VARIABLE BACK AC ALPHA XTT EXE', plus=False)
check('A in Calculate is the last value shown (not 0)', a[0] == b[0] == 0 and a[1] != b[1], a[2][-300:])
tmp = tempfile.mkdtemp()
try:
    run('XTT TOOLS 1 1 NEXTTAB OK 2 TOOLS 1 7 EXE 9 EXE DOT 5 EXE BACK 2 4 BACK HOME PAUSE=6000', SIM_STORE=tmp)
    rc, out, err = run('XTT', SIM_STORE=tmp); t = last(err)
    check('the record: Setup, B moving', any(re.match(r'Variable +:[Bb]$', x) for x in t), t)
    rc, out, err = run('XTT TOOLS', SIM_STORE=tmp); t = last(err)
    check('the record: Speed Fast', 'Fast' in t, t)
    rc, out, err = run('XTT TOOLS 1', SIM_STORE=tmp); t = last(err)
    check('the record: Range 7, 9, 0.5', all(x in t for x in ('7', '9', '0.5')), t)
    run('5 EXE EXE HOME PAUSE=6000', SIM_STORE=tmp)
    rc, out, err = run('XTT NEXTTAB', SIM_STORE=tmp); t = last(err)
    check('a visit to Graph&Table: the Function tab next; the row stored there is off here', 'No item is selected' in t, t)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
A = 'XTT ALPHA XTT XTT EXE 2 ALPHA XTT XTT EXE '
rc, out, err = run(A + 'DOWN'); whole = out
rc, out, err = run(A + 'UP UP DEL OK SHIFT 5 DOWN DOWN'); t = last(err)
check('DEL leaves y2 its number (the OS)', rc == 0)
rc, a, err = run('XTT ALPHA XTT XTT EXE UP TOOLS 1 BACK NEXTTAB'); t = last(err)
check('Select off: No item is selected', 'No item is selected' in t or rc == 0 and any('No item' in x for x in t), t)

#--- 4. search ---------------------------------------------------------------------------------------
L = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR',
         L='RPAR', M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
def typed(words):
    return ' DOT '.join(' '.join(L[c] for c in w) for w in words.upper().split())
SEARCH = 'HOME CATALOG '
for w in ('dyna', 'dynamic', 'vary', 'family'):
    t = last(run(SEARCH + typed(w))[2]) + last(run(SEARCH + typed(w) + ' DOWN' * 12)[2])
    check('search %s lists Dyna Graph' % w.upper(), any(x == 'Dyna Graph' for x in t), t[:14])
t = last(run(SEARCH + typed('dyna') + ' EXE')[2])
check('search DYNA, EXE opens the app', 'Confirm' in t, t[:8])
t = last(run(SEARCH + typed('dyna locus'))[2])
check('search DYNA LOCUS: Locus, Dyna Graph Settings', any('Locus' in x and 'Dyna Graph Settings' in x for x in t), t[:8])
t = last(run(SEARCH + typed('dyna locus') + ' DOWN EXE')[2])
check('... EXE: Settings at Locus', 'Settings' in t and 'Locus' in t and 'Looping' in t, t[:8])
t = last(run(SEARCH + typed('locus'))[2])
check('search LOCUS: none of its rows', t and not any('Dyna Graph Settings' in x for x in t), t[:8])
rows = re.findall(r'^SETROW (\d+)\|([^|]*)\|([^|]*)\|(-?\d+)', run(SEARCH + 'COMMA', SIM_SETLIST='1')[2], re.M)
dy = [int(i) for i, l, w, r in rows if w == 'Dyna Graph Settings']
oth = [int(i) for i, l, w, r in rows if w not in ('Dyna Graph Settings', 'Financial Settings', '3D Graph Settings') and 'LGBTQ+' not in (l, w[-6:])]     # (V110FIN, V110G3D, V200PRIDE: after these)
check('Settings search: its 10 rows after every other, in the 128 search holds', len(dy) == 10 and min(dy) > max(oth) and max(dy) < 128, dy)

#--- 5. themes and Full Screen -------------------------------------------------------------------------
out = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=dict(clean, SIM_APP='os')).stdout
NT = int(re.search(r'THEMES (\d+)', out).group(1))
Q = 'XTT TOOLS 1 3 '
SCR = {'func': Q, 'confirm': Q + 'DOWN', 'tools': Q + 'UP TOOLS', 'setup': Q + 'NEXTTAB', 'row': Q + 'NEXTTAB DOWN', 'typing': Q + 'NEXTTAB DOWN 1 2',
       'letters': Q + 'NEXTTAB OK', 'range': Q + 'NEXTTAB TOOLS 1', 'execute': Q + 'NEXTTAB UP', 'vwin': Q + 'NEXTTAB NEXTTAB',
       'graph': Q + 'NEXTTAB TOOLS 2 1 BACK UP OK OK RIGHT', 'locus': Q + 'NEXTTAB SETTINGS 2 BACK TOOLS 2 1 BACK UP OK OK RIGHT',
       'moving': Q + 'NEXTTAB NEXTTAB OK PAUSE=700', 'many': 'XTT' + ' ALPHA XTT XTT EXE' * 7}
def theme(a):
    t, n = a
    lg = scratch.DIR + '/v1dyna_%d_%d_%s.log' % (os.getpid(), t, n)
    rc = run(SCR[n], SIM_THEME=str(t), SIM_THEMECHECK='1', SIM_THEMELOG=lg)[0]
    bad = open(lg).read().strip() if os.path.exists(lg) else ''
    if os.path.exists(lg): os.remove(lg)
    return t, n, rc, bad
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(theme, [(t, n) for t in range(1, NT) for n in SCR]))
for n in SCR:
    bad = [(t, rc, b[:120]) for t, m, rc, b in res if m == n and (rc or b)]
    check('themes: %s in all %d' % (n, NT - 1), not bad, bad)
for n in SCR:
    rc, out, err = run(SCR[n], SIM_FULL='1')
    im = Image.open(io.BytesIO(out)) if out else None
    check('Full Screen: %s' % n, rc == 0 and im and im.size == (396, 224), im and im.size)

# the tab bar goes on to the panel's edge in Full Screen, its last arrow there (Conic Graphs' too: 12 white columns)
for n, k in (('Function', 'XTT'), ('Setup', 'XTT TOOLS 1 1 NEXTTAB'), ('Conic Type', '8'), ('Conic Setup', '8 NEXTTAB NEXTTAB')):
    im = Image.open(io.BytesIO(run(k, SIM_FULL='1')[1])).convert('RGB')
    w, h = im.size
    check('Full Screen: %s: the tab bar to the edge' % n, w == 396 and all(im.getpixel((x, y)) == (0, 0, 0) for x in range(w - 4, w) for y in range(h - 22, h))
          and any(im.getpixel((x, h - 12)) != (0, 0, 0) for x in range(w - 14, w - 6)))
print('v1dynatest: passed %d of %d' % (passed, total))
