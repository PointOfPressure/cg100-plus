#!/usr/bin/env python3
"""Every GCSE Maths form as it opens, its Notes, and every page: nothing drawn has a raw code (the bytes 1 to 4 that stand for fractions,
roots and powers and came out as letters, y=x"u3p") or a ^, and no two texts of a page's row run into each other. CARDS=folder saves the pictures. Prints 'passed N of M'."""
import io, os, re, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sciplay as s
from PIL import Image
OUT, ONLY = os.environ.get('CARDS'), sys.argv[1:]
def texts(err, last=False):
    f = re.split(r'(?:^|\n)KEY ', err)
    return [l.split(' ', 3)[3] for x in (f[-1:] if last else f) for l in x.split('\n') if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
def one(a):
    n, f = a
    p0, bad, menu = s.path(f), [], []
    runs = [('page%d' % i, p0 + ['PGDOWN'] * i) for i in range(4)] if f['page'] else [('form', p0), ('end', p0 + ['UP'])]
    if not f['page']:
        menu = [re.sub(r'^\d ?', '', t) for t in texts(s.sim(p0 + ['TOOLS'])[1], True)]
        at = [t for t in menu if t in ('Notes', 'Graph', 'Clear All')]
        if 'Notes' in menu: runs += [('note%d' % i, p0 + ['TOOLS'] + ['DOWN'] * (at.index('Notes') if at else 0) + ['EXE'] + ['PGDOWN'] * i) for i in range(3)]
    was = None
    for what, keys in runs:
        p, err = s.sim(keys, SIM_TEXTW='1', **({'SIM_THEME': os.environ['T']} if os.environ.get('T') else {}))
        if p.returncode: bad.append((what, 'stopped'))
        t = texts(err)
        bad += [(what, x) for x in t if re.search(r'\\x0[1-4]|\^', x) and not re.fullmatch(r'\(.*\)', x)]        # (in brackets: the engine's own table, in the log only)
        w = [tuple(map(int, l.split()[1:])) for l in re.split(r'(?:^|\n)KEY ', err)[-1].split('\n') if l.startswith('TEXTW ')]
        if what[:4] == 'page': bad += [(what, 'overlap', a, b) for a in w for b in w if a[1] == b[1] and a[0] < b[0] < a[2]]
        if OUT and p.stdout != was: Image.open(io.BytesIO(p.stdout)).save('%s/%03d_%s.png' % (OUT, n, what))
        was = p.stdout
    return f['name'], bad
todo = [(n, f) for n, f in enumerate(f for (sub, _), f in s.load().items() if sub == 'GCSE Maths') if not ONLY or f['name'] in ONLY]
ok = 0
with ThreadPoolExecutor(6) as ex:
    for name, bad in ex.map(one, todo):
        ok += not bad
        if bad: print('FAIL', name, bad[:3])
print('passed %d of %d' % (ok, len(todo)))
