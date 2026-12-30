#!/usr/bin/env python3
"""The bar of tabs in a theme: the lit tab is one colour from end to end and the rest is the bar's, whatever the words on it. Vietnamese has
letters with a mark on a mark ("Số ẩn") that reach higher than any English one: they cut the lit tab in two; Conic Graphs' bar and
E-CON5's were taken for a part of the page, so that the other tab looked lit.
The same page in Light says where the tab is (white) and the bar (black); in Dark each of the two is to have its one colour, those of a
page known to be right. Also: Simultaneous Curves takes six equations in Vietnamese.
    tests/tabcolourtest.py [-v]          THEME_SIM=path: another build          Prints 'passed N of M'."""
import scratch
import io, os, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.environ.get('THEME_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

def run(app, keys, theme, lang, **more):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP=app, SIM_STORE=scratch.tempfile.mkdtemp(), SIM_PANEL='1', SIM_THEME=theme, **more)
    if lang != 'en': env['SIM_LANG'] = lang
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=env)
    return p, Image.open(io.BytesIO(p.stdout)).convert('RGB') if p.stdout else None

# the frame is 384 x 216 from 6, 4; the bar its last 23 rows. The tab: the longest white run of the bar's second row
Y0, Y1, X0, X1 = 4 + 193, 4 + 215, 6, 389
def tab_of(im):
    best = run_ = 0
    for x in range(X0, X1 + 1):
        run_ = run_ + 1 if min(im.getpixel((x, Y0 + 1))) > 230 else 0
        if run_ > best: best, end = run_, x
    return end - best + 1, end
def colours(light, dark):
    """how often each colour of Dark is where Light has the tab's white, and where it has the bar's black outside the tab"""
    a, b = tab_of(light)
    tab, bar = {}, {}
    for y in range(Y0 + 1, Y1 - 3):
        for x in range(X0, X1 + 1):
            c, d = light.getpixel((x, y)), dark.getpixel((x, y))
            if a + 14 <= x <= b - 14 and min(c) > 230: tab[d] = tab.get(d, 0) + 1
            elif not a - 14 <= x <= b + 14 and max(c) == 0: bar[d] = bar.get(d, 0) + 1
    return tab, bar

ref = [run('equation', '', t, 'en')[1] for t in ('Light', 'Dark')]
tab, bar = colours(*ref)
check('a page known to be right: two colours, not the same', len(tab) == len(bar) == 1 and tab.keys() != bar.keys(), (tab, bar))
TAB, BAR = max(tab, key=tab.get), max(bar, key=bar.get)

SIMULT = 'HOME 2 DOWN DOWN DOWN DOWN OK'
PAGES = [('Equation, type', 'equation', ''), ('Equation, unknowns', 'equation', 'OK'), ('Equation, editor', 'equation', 'OK OK'),
         ('Simultaneous Curves', 'os', SIMULT), ('Conic Graphs, type', 'os', '8'), ('Conic Graphs, equation', 'os', '8 OK'),
         ('Conic Graphs, setup', 'os', '8 OK EXE'), ('Graph&Table', 'gt', ''), ('Statistics', 'stat', ''), ('Recursion', 'recur', ''),
         ('E-CON5, Preparation', 'econ', 'PAUSE=600'), ('E-CON5, Analysis', 'econ', 'PAUSE=600 NEXTTAB'),
         ('E-CON5, Measurement Method', 'econ', 'PAUSE=600 OK 1')]
for name, app, keys in PAGES:
    for lang in ('en', 'vi'):
        ims = [run(app, keys, t, lang, SIM_ECON='1.65')[1] for t in ('Light', 'Dark')]
        if not all(ims): check('%s (%s): a picture' % (name, lang), False); continue
        tab, bar = colours(*ims)
        check('%s (%s): the lit tab' % (name, lang), set(tab) == {TAB}, tab)
        check('%s (%s): the bar beside it' % (name, lang), set(bar) == {BAR}, bar)

log = run('os', SIMULT + ''.join(' %d EXE' % i for i in range(1, 7)), 'Dark', 'vi', SIM_TEXTLOG='1', SIM_MATHLOG='1')[0].stderr.decode('latin-1')
check('Simultaneous Curves in Vietnamese: Eq6 comes', 'Eq6:' in log)
print('passed %d of %d' % (passed, total))
