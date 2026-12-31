#!/usr/bin/env python3
"""Geometry with the + on (V210UNCARD): CASIO's app, its start screen, lists and keys, and what the + writes in the status bar.
    v200geomboxtest.py [-v]
1. start    the OS's own screen to the pixel, "Press [TOOLS]"; no number opens anything that the OS doesn't
2. steps    the status bar's next step for every drawing tool; the size at its end against the pointer's own way
3. selected what is selected and its measurement, worked out here from the points
4. measure  the measurement box: every value of a segment, a circle and a triangle against the same sums; typing, the lock
5. tools    every row of every list of TOOLS opens what it opens with the + off: the same pixels under the status bar
6. themes   every theme: readable (SIM_THEMECHECK); Full Screen
Prints 'passed N of M'."""
import io, math, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
import scratch
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if VERB or not ok: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info if not ok else ''))
def run(keys, plus=True, **kw):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP='os', SIM_TEXTLOG='1', **kw)
    if not plus: env['SIM_VANILLA'] = '1'
    p = subprocess.run([SIM] + ('COMMA ' + keys).split(), capture_output=True, timeout=120, env=env, cwd=scratch.DIR)
    return p.returncode, p.stdout, p.stderr.decode('latin-1')
def texts(keys, **kw):
    err = run(keys, **kw)[2]
    i = err.rfind('\nKEY ')
    return [l.split(' ', 3)[3].replace('\\x87', '-') for l in err[max(i, 0):].splitlines() if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
def has(name, keys, *want, no=(), **kw):
    t = texts(keys, **kw)
    check(name, all(w in t for w in want) and not any(w in t for w in no), (want, no, t))
def n(k, c): return ' '.join([k] * c)
def go(dx, dy):                 # an arrow is 3 px, 25 px a unit
    return ' '.join(x for x in (n('RIGHT' if dx > 0 else 'LEFT', abs(dx)), n('UP' if dy > 0 else 'DOWN', abs(dy))) if x)
U = 3 / 25
def num(v):
    s = '%.4f' % v
    return s.rstrip('0').rstrip('.')

def pixels(keys, plus):
    o = run(keys, plus, SIM_LOWER='0', SIM_ANIM='0', SIM_LINES='1')[1]      # (SIM_LINES: the OS's lines, not smooth ones)
    return np.asarray(Image.open(io.BytesIO(o)).convert('RGB')) if o else None
def like_os(keys, top=0):
    """the + on and off: the same from row top down"""
    a, b = pixels(keys, True), pixels(keys, False)
    return a is not None and b is not None and (a[top:] == b[top:]).all()

#--- 1. start ----------------------------------------------------------------------------------------
check('the start is the OS\'s, to the pixel', like_os(''))
has('... it says where the tools are', '', 'Press [TOOLS]', no=('What do you want to draw?', 'Triangle'))
check('TOOLS: the OS\'s list, to the pixel', like_os('TOOLS'))
has('... its first rows', 'TOOLS', 'Draw', 'Draw Special', 'Option', 'Properties', 'File')
for k in '1 2 3 4 5 6 7 8 9 0'.split() + ['OK', 'EXE', 'BACK', 'RIGHT', 'UP', 'NEXTTAB', 'PREVTAB', 'POW', 'CATALOG', 'VARIABLE', 'DEL', 'FORMAT']:
    check('%s at the start: as the OS' % k, like_os(k))
has('0: Key Help, as ever', '0', 'Key Help')

#--- 2. steps ----------------------------------------------------------------------------------------
TOOL = {'Point': '1 1', 'Segment': '1 2', 'Line': '1 3', 'Ray': '1 4', 'Vector': '1 5', 'Circle': '1 6', 'Arc': '1 7', 'Semicircle': '1 8',
        'Triangle': '2 1', 'Isosceles': '2 2', 'Rectangle': '2 3', 'Square': '2 4', 'Polygon': '2 5'}
def tool(name): return 'TOOLS ' + TOOL[name]
FIRST = {'Point': 'put it', 'Circle': 'put the center', 'Arc': 'put the center', 'Triangle': 'put a corner', 'Isosceles': 'put a corner', 'Rectangle': 'put a corner', 'Square': 'put a corner'}
for t in TOOL: has(t + ': its first step', tool(t), '%s: %s' % (t, FIRST.get(t, 'put the 1st point')))
check('... not with the + off', not any('put' in x for x in texts(tool('Segment'), plus=False)))
for t in ('Segment', 'Line', 'Ray', 'Vector', 'Semicircle', 'Polygon'):
    has(t + ': two points', tool(t) + ' OK RIGHT RIGHT RIGHT RIGHT', t + ': put the 2nd point')
for t in ('Triangle', 'Isosceles', 'Rectangle', 'Square'):
    has(t + ': two corners', tool(t) + ' OK RIGHT RIGHT RIGHT RIGHT', t + ': now the opposite corner')
has('Circle: how wide', tool('Circle') + ' OK RIGHT RIGHT RIGHT RIGHT', 'Circle: now how wide')
has('Arc: its start', tool('Arc') + ' OK ' + go(9, 0), 'Arc: put the start')
has('... its end', tool('Arc') + ' OK ' + go(9, 0) + ' OK ' + go(0, 9), 'Arc: put the end')
has('Polygon: back on the first closes it', '%s OK %s OK %s OK %s' % (tool('Polygon'), go(9, 0), go(0, 9), go(-5, 4)), 'Polygon: point 4, or back on the 1st')
def two(v):
    s = '%.2f' % v
    return s[:-3] if s.endswith('.00') else s
def size(name, keys, word, v):              # (the number alone where the word has no room)
    t = texts(keys)
    check(name, word + ' ' + v in t or v in t, (v, t))
for dx, dy in ((10, 0), (7, 5), (-12, 9), (-4, -11), (25, 0)):
    size('the size: %d right, %d up' % (dx, dy), '%s OK %s' % (tool('Segment'), go(dx, dy)), 'Length', two(math.hypot(dx, dy) * U))
size('... a radius', '%s OK %s' % (tool('Circle'), go(8, 6)), 'Radius', two(10 * U))
size('... a slope', '%s OK %s' % (tool('Line'), go(8, 6)), 'Slope', '0.75')
for t in TOOL: check(t + ': the drawing itself is the OS\'s', like_os(tool(t) + ' OK ' + go(9, 5), 24))

#--- 3. selected, 4. measure -------------------------------------------------------------------------
def seg(dx, dy): return '%s OK %s OK BACK %s OK' % (tool('Segment'), go(dx, dy), go(-dx // 2, -dy // 2))
SEG = seg(20, 10)
L = math.hypot(20, 10) * U
L8 = '%.8f' % L                             # (the OS's box has nine digits)
has('a segment chosen: its length', SEG, L8)
has('AC lets go of it', SEG + ' AC', no=(L8,))
has('the measurement box: the segment\'s length', SEG + ' VARIABLE', 'Segment AB: Length', L8, '6\\x865/5')
has('... its slope', SEG + ' VARIABLE LEFT OK RIGHT OK', 'Segment AB: Slope', '0.5')
has('... its equation', SEG + ' VARIABLE LEFT OK RIGHT RIGHT OK', 'Segment AB: Equation', 'Y=0.5X')
check('VARIABLE with nothing selected: as the OS', like_os('%s OK %s OK BACK %s VARIABLE' % (tool('Segment'), go(20, 10), go(-10, -5)), 24))
has('a length typed: the figure follows', SEG + ' VARIABLE 5 EXE', '5', no=(L8,))
has('... BACK leaves it as it was', SEG + ' VARIABLE 5 BACK', L8, no=('5',))
has('... a sum', SEG + ' VARIABLE 1 PLUS 1 DIV 2 EXE', '1.5')
LOCK = SEG + ' VARIABLE RIGHT RIGHT OK'
has('the third button: Paste, Unlock, Lock', LOCK, 'Paste', 'Unlock', 'Lock')
check('... Lock: another picture', run(LOCK + ' OK')[1] not in (run(LOCK)[1], run(SEG + ' VARIABLE RIGHT RIGHT')[1]))
check('... and Unlock: as it was', run(LOCK + ' OK OK OK')[1] == run(LOCK + ' UP OK')[1])
has('... Paste: it is on the drawing', LOCK + ' DOWN OK', 'Length:2.68')
check('a slope typed: 2', '2' in texts(SEG + ' VARIABLE LEFT OK RIGHT OK RIGHT 2 EXE') or '2' in texts(SEG + ' VARIABLE LEFT OK RIGHT OK 2 EXE'))
check('LEFT, RIGHT: as it was', run(SEG + ' VARIABLE LEFT RIGHT')[1] == run(SEG + ' VARIABLE')[1])
has('BACK shuts it', SEG + ' VARIABLE BACK BACK', no=('Segment AB: Length',))
has('TOOLS there: the OS\'s list', SEG + ' VARIABLE TOOLS', 'Tools', 'Draw')
for k in ('', ' LEFT', ' RIGHT', ' RIGHT RIGHT', ' LEFT OK', ' RIGHT OK', ' 5', ' BACK'):
    check('the box%s: the OS\'s, under the bar' % k, like_os(SEG + ' VARIABLE' + k, 24) or '6\\x865/5' in texts(SEG + ' VARIABLE' + k))        # (+: the exact form in it)
CIRC = '%s OK %s OK BACK %s OK VARIABLE' % (tool('Circle'), go(10, 0), go(0, 4))
R = 10 * U
def pick(i): return ' LEFT OK' + ' RIGHT' * i + ' OK'
has('a circle: its radius', CIRC, 'Circle: Radius', num(R))
has('... its circumference', CIRC + pick(1), 'Circle: Circumference', '%.8f' % (2 * math.pi * R - 5e-9), '12\\xe6O/5')     # (and 12 pi / 5)
has('... its area', CIRC + pick(2), 'Circle: Area', '%.8f' % (math.pi * R * R))
r = [t for t in texts(CIRC + pick(2) + ' 9 EXE' + pick(1 - 1)) if re.match(r'[\d.]+$', t)]
check('... an area typed: 9', '9' in texts(CIRC + pick(2) + ' 9 EXE'), r)
TRI = '%s OK %s OK BACK %s ALPHA VARIABLE' % (tool('Triangle'), go(25, 16), go(-25, -16))
has('a triangle: its area', TRI, 'Area', num(25 * 16 * U * U / 2))

#--- 5. tools ----------------------------------------------------------------------------------------
ROWS = {1: 8, 2: 7, 3: 7, 4: 3, 5: 4, 6: 7, 7: 6, 8: 8, 9: 6, 0: 8}
P = SEG                         # (something is selected)
jobs = [(a, b, '%s TOOLS %d %d' % (P, a, b)) for a, m in ROWS.items() for b in range(1, m + 1)]
with ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda j: like_os(j[2], 24), jobs))
for (a, b, k), ok in zip(jobs, res): check('TOOLS %d %d: what the OS opens' % (a, b), ok)
for a, m in ROWS.items():
    check('TOOLS %d: the OS\'s list, to the pixel, first and last rows' % a, like_os('TOOLS %d' % a) and like_os('TOOLS %d UP' % a))
    check('... DOWN and EXE is its row\'s number', run('TOOLS %d DOWN EXE' % a)[1] == run('TOOLS %d 2' % a)[1])
with ThreadPoolExecutor(8) as ex: diff = len(set(ex.map(lambda j: run(j[2])[1], jobs)))
check('... and not all alike', diff > 35, diff)
has('File > 3: a file name', P + ' TOOLS 5 3', 'Save to Main Memory')
has('Construct > 3: a midpoint', P + ' TOOLS 8 3', 'C')
has('Construct with nothing chosen says what is needed', '%s OK %s OK BACK TOOLS 8 1' % (tool('Segment'), go(20, 10)), 'First select a segment.')
has('Animate\'s list', P + ' TOOLS 0', 'Add Animation', 'Go (once)')
has('Regular n-gon: how many sides', 'TOOLS 2 6', 'Number of Sides')
has('View Window: the OS\'s list', 'TOOLS 6 1', 'View Window')
has('Settings has the grid', 'SETTINGS', 'Settings')
check('BACK shuts TOOLS', like_os(P + ' TOOLS BACK') and run('TOOLS BACK')[1] == run('')[1])
check('a number past the last does nothing', run('TOOLS 4 9')[1] == run('TOOLS 4')[1])

#--- 6. themes ---------------------------------------------------------------------------------------
out = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=dict(os.environ, SIM_APP='os')).stdout
NT = int(re.search(r'THEMES (\d+)', out).group(1))
names = [l[4:].split('|')[1] for l in out.splitlines() if l.startswith('PAL ')]
SCR = {'start': '', 'step': tool('Segment') + ' OK ' + go(12, 7), 'on a point': '%s OK %s OK' % (tool('Segment'), go(12, 7)), 'selected': SEG, 'measure': SEG + ' VARIABLE',
       'typing': SEG + ' VARIABLE 5', 'equation': SEG + ' VARIABLE LEFT OK RIGHT RIGHT OK', 'drag': SEG + ' XTT ' + go(3, 5), 'tools': 'TOOLS', 'draw': 'TOOLS 1 DOWN', 'construct': 'TOOLS 8', 'triangle': tool('Triangle') + ' OK ' + go(12, 7),
       'view': 'TOOLS 6', 'file': 'TOOLS 5', 'list': SEG + ' VARIABLE RIGHT RIGHT OK', 'message': SEG + ' AC TOOLS 8 1', 'zoom box': SEG + ' TOOLS 6 2 OK ' + go(8, -6), 'circle': tool('Circle') + ' OK ' + go(12, 7)}
def theme(a):
    t, k = a
    lg = os.path.join(tempfile.gettempdir(), 'geombox_%d_%d_%s.log' % (os.getpid(), t, k.replace(' ', '_')))
    rc = run(SCR[k], SIM_THEME=str(t), SIM_THEMECHECK='1', SIM_THEMELOG=lg)[0]
    bad = open(lg).read().strip() if os.path.exists(lg) else ''
    if os.path.exists(lg): os.remove(lg)
    return rc, bad
for k in SCR:
    with ThreadPoolExecutor(8) as ex: res = list(ex.map(theme, [(t, k) for t in range(1, NT)]))
    bad = [(names[t + 1], rc, b[:200]) for t, (rc, b) in enumerate(res) if rc or b]
    check('%s in every theme (%d)' % (k, NT - 1), not bad, bad[:3])
    rc, o, _ = run(SCR[k], SIM_FULL='1')
    check('%s in Full Screen' % k, rc == 0 and o)
print('v200geomboxtest: passed %d of %d' % (passed, total))
