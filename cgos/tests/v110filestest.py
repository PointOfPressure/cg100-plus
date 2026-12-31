#!/usr/bin/env python3
"""V110FILES: My files both ways, and easier to see (REPORT-v110files.md).

  * Tables saved as CSV land in My files: Graph&Table's Table (TOOLS > CSV > Save As, new; x and every column under
    a heading row), Statistics' lists (the OS's Save As, My files lit first); the file's bytes are checked;
  * + off (SIM_VANILLA=1): the Table's Tools has no CSV, Statistics' Save list lights ROOT as the OS does;
  * My files opens them: a file with no heading row (as the OS writes lists) keeps its first row and gets A, B
    headings; a ; file with decimal commas splits on ; and reads 2,5 as 2.5 (Send to List); a heading row stays;
  * the installer's fromcalc (copies new and changed tables from the calculator, src/fromcalc.rs) on the sim's own
    storage: what it copies, once (skipped when no installer binary is built: $CU_INSTALLER, else
    ~/dev/cg100/bin/casio-unlocked-files, ~/dev/cg100-installer-v110files/target/{release,debug}/casio-unlocked);
  * System > CG100+ > Colour-blind Safe: every theme's set (cb_cols.h) keeps each pair of graph colours (and the
    ink and accent) at least 12 apart (CIEDE2000) for normal, protan, deutan and tritan eyes, each 2.5:1 on its
    page; the standard sets are checked to be worse (why the option exists); a graph drawn with it uses those
    colours in Light and in a theme, none of Casio's; + off draws Casio's whatever the setting;
  * Large Text: the TOOLS lists' rows 3 px higher in the larger letters when every row fits, unchanged when one
    does not (Graph&Table's Tools) and with + off; the setting rows on System > CG100+, kept in CG100P.CFG;
  * found: search CSV, COLOUR, LARGE; Help's lines; My files' empty page says where tables come from.
    python3 tests/v110filestest.py"""
import os, re, shutil, subprocess, sys, tempfile
import scratch
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import cvd                  # noqa: E402
import cbpalette            # noqa: E402
passed = failed = 0
def check(name, ok, what=''):
    global passed, failed
    if ok: passed += 1
    else: failed += 1
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok or not what else ': ' + str(what)[:300]))

def run(keys, app='os', env=None, vanilla=False):
    e = dict(os.environ, SIM_APP=app, SIM_TEXTLOG='1')
    for k in ('SIM_VANILLA', 'SIM_LOWER', 'SIM_THEME', 'SIM_FULL', 'SIM_STORE', 'SIM_GRAPHCOL', 'SIM_LARGE', 'SIM_SLOW', 'SIM_SMOOTHTEXT'):
        e.pop(k, None)      # run.sh sets SIM_VANILLA=1, SIM_LOWER=0 and SIM_SMOOTHTEXT=0: this suite checks CG100+ as it starts
    if vanilla: e['SIM_VANILLA'] = '1'
    if env: e.update({k: str(v) for k, v in env.items()})
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True)
    return p.stdout, p.stderr.decode('latin-1').splitlines()
def unesc(s): return re.sub(r'\\x([0-9a-f]{2})', lambda m: chr(int(m.group(1), 16)), s)
def last(log):
    k = max([i for i, l in enumerate(log) if l.startswith('KEY ')] + [0])
    out = []
    for l in log[k:]:
        p = l.split(' ', 3)
        if p[0] == 'TEXT' and len(p) > 3: out.append((int(p[1]), int(p[2]), unesc(p[3])))
    return out
def texts(log): return [t for x, y, t in last(log)]
def at(log, t): return [(x, y) for x, y, s in last(log) if s == t]
def pixels(ppm):
    """the frame's colours as RGB565"""
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', ppm)
    w, h = int(m.group(1)), int(m.group(2))
    d = ppm[m.end():m.end() + 3 * w * h]
    return [((d[i] >> 3) << 11) | ((d[i + 1] >> 2) << 5) | (d[i + 2] >> 3) for i in range(0, len(d), 3)]

def store():
    d = tempfile.mkdtemp(prefix='v110files-')
    return d
def myfile(d, name):
    p = os.path.join(d, 'My files', name)
    return open(p, 'rb').read() if os.path.exists(p) else None

# --- My files both ways ------------------------------------------------------------------------------
TABLE = 'XTT SQUARE EXE DOWN DOWN OK'           # Graph&Table: y1=x^2, Display Table
d = store()
_, log = run(TABLE + ' TOOLS UP OK OK', app='gt', env={'SIM_STORE': d})
check('Table: TOOLS > CSV > Save As opens the Save list, My files lit', 'My files' in texts(log), texts(log))
_, log = run(TABLE + ' TOOLS UP OK OK OK OK EXE', app='gt', env={'SIM_STORE': d})
want = b'"X","Y1"\r\n1,1\r\n2,4\r\n3,9\r\n4,16\r\n5,25\r\n'
check('Table: My files/TABLE.csv is x and y1 under a heading row (CRLF)', myfile(d, 'TABLE.csv') == want, myfile(d, 'TABLE.csv'))
check('Table: Complete!', 'Complete!' in texts(log), texts(log))
_, log = run(TABLE + ' TOOLS UP', app='gt', vanilla=True)
check('+ off: the Table\'s Tools has no CSV row', 'CSV' not in texts(log), texts(log))
shutil.rmtree(d)

d = store()
STAT = '1 EXE 2 EXE TOOLS 6 2'
_, log = run(STAT, app='stat', env={'SIM_STORE': d})
lit = [t for t in texts(log) if t in ('ROOT', 'My files')]
check('Statistics: Save As lists ROOT and My files', lit == ['ROOT', 'My files'], texts(log))
_, log = run(STAT + ' OK OK EXE', app='stat', env={'SIM_STORE': d})
check('Statistics: the list saved in My files/FILE1.csv', myfile(d, 'FILE1.csv') == b'1\r\n2\r\n', myfile(d, 'FILE1.csv'))
shutil.rmtree(d)
d = store()
run(STAT + ' OK OK EXE', app='stat', env={'SIM_STORE': d}, vanilla=True)
check('+ off: Statistics\' Save list lights ROOT (the OS\'s): FILE1.csv at the top', os.path.exists(os.path.join(d, 'FILE1.csv')) and myfile(d, 'FILE1.csv') is None,
      os.listdir(d))
shutil.rmtree(d)

MY = 'SQRT DOWN DOWN OK'
def viewer(name, data, more=''):
    d = store()
    os.makedirs(os.path.join(d, 'My files'))
    open(os.path.join(d, 'My files', name), 'wb').write(data)
    r = run(MY + ' OK' + more, env={'SIM_STORE': d})
    shutil.rmtree(d)
    return r
_, log = viewer('FILE1.csv', b'1,2\r\n3,4\r\n')
t = texts(log)
check('viewer: a file with no heading row: headings A, B and its first row kept', 'A' in t and 'B' in t and '1' in t and '3' in t, t)
_, log = viewer('SEMI.csv', b'1;2,5\r\n3;4,25\r\n')
t = texts(log)
check('viewer: a ; file with decimal commas: two columns, 2,5 a cell of its own', '2,5' in t and '1' in t and not any('1;' in s for s in t), t)
_, log = viewer('TABLE.csv', want)
t = texts(log)
check('viewer: a heading row stays the headings (X, Y1), not a row', 'X' in t and 'Y1' in t and 'A' not in t, t)
_, log = viewer('SEMI.csv', b'1;2,5\r\n3;4,25\r\n', ' TOOLS OK OK')
check('viewer: Send to List takes the ; file (Complete!)', 'Complete!' in texts(log), texts(log))

# the installer's side: tables saved on the calculator copied to the computer
def installer():
    for p in (os.environ.get('CU_INSTALLER', ''),
              os.path.expanduser('~/dev/cg100/bin/casio-unlocked-files'),     # a kept copy: build folders get cleared
              os.path.expanduser('~/dev/cg100-installer-v110files/target/release/casio-unlocked'),
              os.path.expanduser('~/dev/cg100-installer-v110files/target/debug/casio-unlocked')):
        if p and os.path.exists(p): return p
    return None
INS = installer()
if INS:
    d = store()
    run(TABLE + ' TOOLS UP OK OK OK OK EXE', app='gt', env={'SIM_STORE': d})
    run(STAT + ' OK OK EXE', app='stat', env={'SIM_STORE': d})
    out = tempfile.mkdtemp(prefix='v110files-pc-')
    r = subprocess.run([INS, 'fromcalc', d, out], capture_output=True, text=True)
    got = sorted(os.listdir(out))
    check('installer: fromcalc copies My files\' tables from the calculator\'s storage', 'TABLE.csv' in got and 'FILE1.csv' in got, (got, r.stdout, r.stderr))
    check('installer: the copy is the calculator\'s bytes', open(os.path.join(out, 'TABLE.csv'), 'rb').read() == want)
    before = {f: os.stat(os.path.join(out, f)).st_mtime_ns for f in got}
    r2 = subprocess.run([INS, 'fromcalc', d, out], capture_output=True, text=True)
    after = {f: os.stat(os.path.join(out, f)).st_mtime_ns for f in os.listdir(out)}
    check('installer: a second run copies nothing again (no file written, none added)', before == after, (before, after, r2.stdout))
    shutil.rmtree(d); shutil.rmtree(out)
else:
    print('SKIP installer: no casio-unlocked binary built (CU_INSTALLER)')

# --- Colour-blind Safe ---------------------------------------------------------------------------------
hdr = open(os.path.join(HERE, '..', 'src', 'cb_cols.h')).read()
cb = [[int(x, 16) for x in re.findall(r'C8\(0x([0-9A-Fa-f]{6})\)', l)] for l in hdr.splitlines() if 'C8(' in l]
pals = cbpalette.palettes()
rgb = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255)
check('cb_cols.h: a set for every theme', len(cb) == len(pals) and all(len(r) == 5 for r in cb), (len(cb), len(pals)))
worst, std_worst, bad = 99, 99, []
for p, row in zip(pals, cb):
    s = cbpalette.score([p['ink'], p['accent']] + [rgb(v) for v in row], p['bg'])
    o = cbpalette.score([p['ink'], p['accent']] + [p[k] for k in cbpalette.SLOTS], p['bg'])
    worst, std_worst = min(worst, s), min(std_worst, o)
    if s < 12 or s <= o: bad.append((p['name'], round(s, 1), round(o, 1)))
    if not all(cvd.contrast(cbpalette.q565(rgb(v)), cbpalette.q565(p['bg'])) >= 2.5 for v in row): bad.append((p['name'], 'contrast'))
check('Colour-blind Safe: every theme\'s graph colours >= 12 apart for all four visions, 2.5:1 on the page, '
      'better than the standard set', not bad, bad)
check('the standard sets are not (closest pair < 5 for some eye): why the option exists', std_worst < 5, std_worst)

GRAPH = 'XTT EXE XTT SQUARE EXE XTT POW 3 RIGHT EXE MINUS XTT EXE MINUS XTT SQUARE EXE DOWN OK OK'
casio = {0xf800, 0x07e0, 0xf81f}
def graph(env, vanilla=False):
    f, _ = run(GRAPH, app='gt', env=env, vanilla=vanilla)
    return pixels(f)
def to565(v): return cvd.to565(rgb(v))
std = graph({})
light = graph({'SIM_GRAPHCOL': 1})
check('Light, standard: Casio\'s red and green lines', sum(c in casio for c in std) > 200)
check('Light, Colour-blind Safe: none of Casio\'s red, green, magenta', not any(c in casio for c in light))
check('Light, Colour-blind Safe: the red, green and magenta lines in Light\'s set',
      all(sum(c == to565(cb[0][k]) for c in light) > 100 for k in (0, 1, 2)), [sum(c == to565(cb[0][k]) for c in light) for k in range(5)])
names = [p['name'] for p in pals]
for th in ('Dark', 'Solarized Light', 'Amber'):
    i = names.index(th)
    g = graph({'SIM_GRAPHCOL': 1, 'SIM_THEME': th})
    check('%s, Colour-blind Safe: the lines in its own set' % th, all(sum(c == to565(cb[i][k]) for c in g) > 100 for k in (0, 1, 2)),
          [sum(c == to565(cb[i][k]) for c in g) for k in range(5)])
check('+ off: Casio\'s colours whatever the setting (the same frame)', graph({'SIM_GRAPHCOL': 1}, True) == graph({}, True))
f, _ = run('XTT EXE XTT SQUARE EXE XTT POW 3 RIGHT EXE', app='gt', env={'SIM_GRAPHCOL': 1})
px = pixels(f)
check('Colour-blind Safe: the function list\'s boxes in the same colours (y2 red, y3 green: not Casio\'s cut pictures)',
      sum(c == to565(cb[0][0]) for c in px) > 50 and sum(c == to565(cb[0][1]) for c in px) > 50 and not any(c in casio for c in px),
      [sum(c == to565(cb[0][k]) for c in px) for k in range(2)])

# --- Large Text ----------------------------------------------------------------------------------------
_, a = run('TOOLS', app='calc')
_, b = run('TOOLS', app='calc', env={'SIM_LARGE': 1})
ya, yb = at(a, 'Delete Line'), at(b, 'Delete Line')
check('Large Text: Calculate\'s Tools rows 3 px higher (the larger letters)', ya and yb and yb[0][1] == ya[0][1] - 3, (ya, yb))
fa, _ = run('TOOLS', app='calc')
fb, _ = run('TOOLS', app='calc', env={'SIM_LARGE': 1})
check('Large Text: the list looks different', fa != fb)
_, a = run('TOOLS', app='gt')
_, b = run('TOOLS', app='gt', env={'SIM_LARGE': 1})
check('Large Text: a list where one row would not fit (Graph&Table\'s Tools) is unchanged', last(a) == last(b), (last(a), last(b)))
fa, _ = run('TOOLS', app='calc', vanilla=True)
fb, _ = run('TOOLS', app='calc', env={'SIM_LARGE': 1}, vanilla=True)
check('+ off: Large Text changes nothing', fa == fb)
ASK = '5 XTT EXE AC DEL'                # (HOME's Exit CG100+? until V200UX: with the + on that is a list now)
_, a = run(ASK)
_, b = run(ASK, env={'SIM_LARGE': 1})
check('Large Text: a question\'s choices too (Delete All?: Cancel 3 px higher)',
      at(a, 'Cancel') and at(b, 'Cancel') and at(b, 'Cancel')[0][1] == at(a, 'Cancel')[0][1] - 3, (at(a, 'Cancel'), at(b, 'Cancel')))
_, a = run('TAN DOWN DOWN DOWN DOWN OK DOWN DOWN DOWN OK OK')
_, b = run('TAN DOWN DOWN DOWN DOWN OK DOWN DOWN DOWN OK OK', env={'SIM_LARGE': 1})
check('Large Text: a choice popup too (Power-off Style: Your Own File 3 px higher)',
      at(a, 'Your Own File') and at(b, 'Your Own File') and at(b, 'Your Own File')[0][1] == at(a, 'Your Own File')[0][1] - 3, (at(a, 'Your Own File'), at(b, 'Your Own File')))

PAGE = 'TAN DOWN DOWN DOWN DOWN OK DOWN'          # V110FIXES: System > Display Settings, Theme lit; then Large Text, Smooth Text (V210FORMLOOK), Smooth Notes (V200FONT), Bold Maths (V210TEX), Colour-blind Safe
_, log = run(PAGE + ' DOWN' * 8)
t = texts(log)
check('Display Settings: Large Text and Colour-blind Safe together, after Power-off and Start-up',
      t[t.index('Start-up') + 2:][:5] == ['Large Text', 'Smooth Text', 'Smooth Notes', 'Bold Maths', 'Colour-blind Safe'], t)
# (V210GHRED: Bold Maths is only there with Smooth Notes on. Both ways, whatever the suites are run with)
t = texts(run(PAGE + ' DOWN' * 7, env={'SIM_SMOOTHTEXT': 0})[1])
check('... with Smooth Notes off there is no Bold Maths between them', t[t.index('Start-up') + 2:][:4] == ['Large Text', 'Smooth Text', 'Smooth Notes', 'Colour-blind Safe'], t)
d = store()
run(PAGE + ' DOWN' * 8 + ' OK', env={'SIM_STORE': d})
g = graph({'SIM_STORE': d})
check('Colour-blind Safe: OK turns it on, kept in CG100P.CFG (the next start draws Light\'s set)',
      sum(c == to565(cb[0][0]) for c in g) > 100 and not any(c in casio for c in g))
run(PAGE + ' DOWN DOWN DOWN DOWN OK', env={'SIM_STORE': d})
_, log = run('TOOLS', app='calc', env={'SIM_STORE': d})
check('Large Text: OK turns it on, kept for the next start', at(log, 'Delete Line') == yb, (at(log, 'Delete Line'), yb))
shutil.rmtree(d)

# --- found ---------------------------------------------------------------------------------------------
_, log = run('SHIFT CATALOG SQRT MUL 2', app='calc')
check('search CSV: Save as CSV and Open a CSV first', texts(log)[1:3] == ['Save as CSV  My files', 'Open a CSV  My files'], texts(log))
_, log = run('SHIFT CATALOG SQRT MUL 2 EXE', app='calc')
check('search CSV, EXE: says where (TOOLS > CSV > Save As > My files)', 'TOOLS > CSV > Save As > My files' in texts(log), texts(log))
_, log = run('SHIFT CATALOG SQRT 9 RPAR 9 1 6', app='calc')
check('search COLOUR: Colour-blind Safe first', texts(log)[1:2] == ['Colour-blind Safe  Display Settings'], texts(log))
_, log = run('SHIFT CATALOG RPAR XTT 6 COMMA SQUARE', app='calc')
check('search LARGE: Large Text', any(s.startswith('Large Text') for s in texts(log)), texts(log))
_, log = run('SHIFT CATALOG SQRT 9 RPAR 9 1 6 EXE', app='calc')
check('search COLOUR, EXE: Display Settings with Colour-blind Safe', 'Colour-blind Safe' in texts(log) and 'Display Settings' in texts(log), texts(log))
allhelp = []
for k in range(0, 10):          # each part of Help (RIGHT: the next part), and some screens down
    for d_ in (0, 6, 12, 18, 24):
        _, lg = run('SHIFT TOOLS OK' + ' RIGHT' * k + ' DOWN' * d_, app='calc', env={'SIM_HELP': 1})
        allhelp += texts(lg)
h = ' '.join(allhelp)
check('Help: Large Text and Colour-blind Safe', 'Large Text' in h and 'Colour-blind Safe' in h, '')
check('Help: tables to a computer', 'CSV > Save As puts the table in My files' in h.replace('\n', ' ') or 'Tables to a computer' in h, '')
d = store()
_, log = run(MY, env={'SIM_STORE': d})
check('My files, empty: says tables saved in an app come here', 'Tables saved in an app come here too.' in texts(log), texts(log))
shutil.rmtree(d)

print('v110filestest: passed %d of %d' % (passed, passed + failed))
