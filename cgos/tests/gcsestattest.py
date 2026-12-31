#!/usr/bin/env python3
"""GCSE Maths, probability and statistics: what scitest.py does not see. The questions' words lead to the forms; a letter is refused;
the drawn box plot has its lines at the five values (June 2024 papers: aqa 2H Q16, edx 3H Q11); Statistics' histogram says when a
grouped table's classes are unequal (edx June 2022 3H Q17), and only then, and not with the + off. Prints 'passed N of M'."""
import io, os, re, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sciplay
from sciplay import LET, form, path, plain, play, sim
from PIL import Image
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
def last(log): return plain(log[log.rfind('\nKEY '):])

WORDS = {'box plot': 'Box Plot', 'quartile': 'Box Plot', 'histogram': 'Histogram', 'relative frequency': 'Relative Frequency', 'expected': 'Relative Frequency', 'theoretical': 'Relative Frequency',
    'same colour': 'Picking Counters', 'at random': 'Picking Counters', 'at least once': 'Picking Counters', 'cards': 'Pairs of Numbers', 'spinner': 'Relative Frequency', 'pie chart': 'Pie Chart',
    'crowd': 'Pie Chart', 'sample': 'Samples and Estimates', 'biased': 'Samples and Estimates', 'reliable': 'Samples and Estimates', 'estimate of the mean': 'Mean of Grouped Data', 'grouped': 'Mean of Grouped Data',
    'midpoint': 'Mean of Grouped Data', 'frequency polygon': 'Charts and Averages', 'cumulative frequency graph': 'Cumulative Frequency', 'fish': 'Capture, Recapture', 'tagged': 'Capture, Recapture',
    'venn': 'Venn Diagram', 'given that': 'Venn Diagram', 'mean': 'Averages and Range', 'best fit': 'Scatter Graphs', 'outlier': 'Scatter Graphs', 'best estimate': 'Samples and Estimates'}
for w, f in WORDS.items():
    log = sim(['CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in w.upper()], SIM_SEARCHLOG='1', SIM_BOARD='2')[1]
    m = re.search(r'\nSCIENCE@\d+\|(.*)', plain(log[log.rfind('\nSCIENCE'):]))
    check('%r leads to %s' % (w, f), m and any(x.startswith(f + '  ') for x in m.group(1).split('|')), m and m.group(1))

for n in ('Pie Chart', 'Box Plot', 'Capture, Recapture'):
    for k in (['XTT'], ['ALPHA', LET['K']]):
        l = last(sim(path(form(n, 'GCSE Maths')) + k + ['EXE'])[1])
        check('%s: a letter is refused' % n, 'not a letter' in l, l[:200])

def box(name, grid, who, y, want):
    ans, _, err, keys = play('Box Plot', [], grid, subject='GCSE Maths')
    p, log = sim(keys + ['TOOLS', 'EXE'])
    im = Image.open(io.BytesIO(p.stdout)).convert('RGB')
    red = [x for x in range(im.size[0]) if im.getpixel((x, y))[0] > 200 and im.getpixel((x, y))[2] < 90]
    blue = [x for x in range(im.size[0]) if im.getpixel((x, y))[2] > 200 and im.getpixel((x, y))[0] < 90]
    lo, hi = SCALE[name]
    at = lambda v: 62 + round((v - lo) / (hi - lo) * (376 - 62))
    check('%s: %s box at %s' % (name, who, want), len(red) == 1 and len(blue) == 4 and all(abs(a - at(v)) <= 2 for a, v in zip(sorted(blue + red), want)), (blue, red, [at(v) for v in want]))
SCALE = {'aqa24-2H-16': (2, 10), 'edx24-3H-11': (20, 80)}
def row(name, grid):                            # the heights of the boxes: where red is found
    keys = play('Box Plot', [], grid, subject='GCSE Maths')[3]
    im = Image.open(io.BytesIO(sim(keys + ['TOOLS', 'EXE'])[0].stdout)).convert('RGB')
    ys = [y for y in range(24, im.size[1]) if any(im.getpixel((x, y))[0] > 200 and im.getpixel((x, y))[2] < 90 and im.getpixel((x, y))[1] < 90 for x in range(im.size[0]))]
    out = []
    for y in ys:
        if not out or y - out[-1][-1] > 1: out.append([y])
        else: out[-1].append(y)
    return [r[len(r) // 4] for r in out]
g = [['2.4'], [''], ['6'], ['7'], ['9'], ['3']]
r = row('aqa24-2H-16', g)
check('one box is drawn', len(r) == 1, r)
if r: box('aqa24-2H-16', g, 'the', r[0], (2.4, 4, 6, 7, 9))
g = [['25', '30'], ['35', '36'], ['40', '42'], ['', '51'], ['', '74'], ['12', ''], ['37', '']]
r = row('edx24-3H-11', g)
check('two boxes are drawn', len(r) == 2, r)
if len(r) == 2: box('edx24-3H-11', g, 'first', r[0], (25, 35, 40, 47, 62)); box('edx24-3H-11', g, 'second', r[1], (30, 36, 42, 51, 74))

def numbers(l): return [k for v in l for k in ['DOT' if c == '.' else c for c in v] + ['EXE']]
def hist(xs, fs, **e):                          # Statistics: the lists, a histogram with its frequencies in List 2, drawn
    k = 'HOME DOWN EXE'.split() + numbers(xs) + ['RIGHT'] + numbers(fs) + 'NEXTTAB EXE DOWN EXE DOWN EXE EXE UP DOWN DOWN DOWN DOWN DOWN EXE DOWN DOWN EXE DOWN EXE 2 EXE BACK NEXTTAB NEXTTAB'.split()
    return sim(k, **dict(dict(SIM_BOARD='2'), **e))           # (said with Exam Board: GCSE only, gcseboardtest)
U = 'Unequal class widths?'
un = (['0', '1', '1.5', '2', '3'], ['90', '48', '22', '8', '12'])
check('edx22-3H-17: unequal classes are said', U in last(hist(*un)[1]))
a, b = hist(*un, SIM_VANILLA='1')[0].stdout, hist(['5', '15', '25', '35'], ['15', '20', '50', '25'])
check('+ off: nothing is said', len(a) > 1000 and U not in plain(hist(*un, SIM_VANILLA='1')[1]))
check('equal classes: nothing is said', U not in plain(b[1]) and b[0].returncode == 0)
check('values one by one: nothing is said', U not in plain(hist(['1', '2', '4', '9'], ['1', '1', '1', '1'])[1]))
# the keys themselves (Nov 2022 papers): five numbers go down the column, with DOWN too, and never join into one; a list of 26 values
# stays in its table, which says when it is full; GCSE's speed-time graph has a distance and no displacement
def cells(name, keys): return last(sim(path(form(name, 'GCSE Maths')) + keys, SIM_BOARD='2')[1])
def typed(v, *after): return [k for n in v for k in sciplay.num(str(n)) + list(after)]
for five in ((24, 42, 55, 60, 81), (3, 8, 12, 17, 30)):
    for k in ('DOWN', 'EXE'):
        l = cells('Box Plot', typed(five, k))
        check('Box Plot: %s goes to the row below' % k, all('TEXT 192 %d %d\n' % (y, v) in l + '\n' for y, v in zip((90, 111, 132), five[2:])), l[:300])
for a in (1, 40):
    v = range(a, a + 26)
    l = cells('Averages and Range', typed(v, 'EXE') + ['7'])
    check('26 values stay in the table', any('TEXT 7 %d %d\n' % (y, v[-1]) in l for y in range(48, 170, 21)) and 'The table is full' in l, l[:300])
    l = cells('Averages and Range', typed(v, 'EXE') + ['7', 'BACK', 'EXE'])
    check('a 27th goes into no other field', 'How many values = 26' in l and '777' not in l, l[:300])
def graph(times, speeds, *more):                # the search's Speed-Time Graph, filled in
    lst = lambda v: [k for i, n in enumerate(v) for k in ['COMMA'] * (i > 0) + sciplay.num(str(n))] + ['EXE']
    return plain(sim(['CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in 'SPEED TIME'] + ['EXE'] + lst(times) + lst(speeds) + [k for m in more for k in sciplay.num(m) + ['EXE']] + ['NEXTTAB', 'EXE'] + ['DOWN'] * 12, SIM_BOARD='2')[1])       # (EXE: its Working: V210FORMLOOK)
for t, v, d in (((0, 5, 12), (0, 8, 8), 76), ((0, 4, 10, 15), (0, 12, 12, 0), 126)):
    l = graph(t, v)
    check('speed-time graph %s: the distance %d' % (t, d), '(b) Distance = area under the graph' in l and 'Average speed=%d\xb9' % d in l.replace(' =', '='), l[-600:])
    check('speed-time graph %s: no displacement, no force' % (t,), 'isplacement' not in l and 'force' not in l and 'F=ma' not in l, l[-600:])
for t, v, d, bad in (((0, 10, 30, 45), (0, 20, 20, 0), 650, 700), ((0, 5, 12), (0, 8, 8), 76, 78)):     # a distance typed too: it must be the graph's
    check('speed-time graph: %d typed does not fit' % bad, 'The graph does not give that' in graph(t, v, str(bad)), graph(t, v, str(bad))[-300:])
    check('speed-time graph: %d typed fits' % d, 'Average speed=%d\xb9' % d in graph(t, v, str(d)).replace(' =', '='))
# a number with a letter in a shape's field: an expression in brackets' place is refused, never 2+3x as 5x
for name, vals, want in (('Circle', '2+3x', None), ('Circle', '5-2a', None), ('Circle', '3x', '9pix2'), ('Circle', '0.5a', '0.25pia2')):
    keys = play(name, [('Radius', '1')], subject='GCSE Maths', run=False); keys = keys[:-2]        # (its keys up to the field)
    ans, err = (lambda r: (r[0], r[2]))(play(name, [('Radius', want and vals or '1')], subject='GCSE Maths')) if want else ({}, last(sim(keys + sciplay.expression(vals) + ['EXE'], SIM_BOARD='2')[1]))
    check('%s: %s' % (name, vals), ans.get('Area') == want if want else 'Type a number here, not a letter' in err, (ans, err[-300:]))
l = cells('Averages and Range', typed((1, 2, 3), 'EXE') + ['RIGHT', '4', 'EXE', 'XTT', 'EXE'])
check('x as a missing frequency: leave it empty', 'Leave it empty: it is found' in l, l[-300:])
print('passed %d of %d' % (passed, total))
