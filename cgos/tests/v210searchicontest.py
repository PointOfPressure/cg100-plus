#!/usr/bin/env python3
"""v210searchicontest: Search as an icon on HOME (V210SEARCHICON, docs/reports/REPORT-v210searchicon.md): its place, that no other icon's letter moved,
that it is CATALOG's search, its setting, older settings files, and HOME's top bar without "[CATALOG]: Search".

    tests/v210searchicontest.py [-v]"""
import scratch
import onbcfg
import os, re, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import v210findit_words as W
SIM = '../sim/build/sim'
passed = total = 0
def check(name, ok, what=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s: %s' % ('ok' if ok else 'FAIL', name, str(what)[:400]))
def T(w): return ' '.join(W.LET[c] for c in w)
HINT = '[CATALOG]: Search'
OFF = '1'                       # SI_SEARCHHOME


class Run:
    def __init__(self, keys, **env):
        e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
        e.update({'SIM_APP': 'os', 'SIM_TEXTLOG': '1', 'SIM_SUBJ': 'maths,further,physics', 'SIM_HOMEQ': '0'})
        e.update({k: v for k, v in env.items() if v is not None})
        p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=300, env=e)
        self.rc, self.img, self.err = p.returncode, p.stdout, p.stderr.decode('latin-1')
        log = self.err[max(self.err.rfind('\nKEY '), 0):]
        self.at = [(int(x), int(y), s) for x, y, s in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', log, re.M)]
        self.text = [s for x, y, s in self.at]
    def names(self): return [s for x, y, s in self.at if y in (24 + 64 * r + 45 for r in range(3))]
def par(f, xs):
    with ThreadPoolExecutor(int(os.environ.get('CG_QUICK_JOBS', 8))) as ex: return list(ex.map(f, xs))
AT = 'RIGHT ' * 21               # from Calculate


# 1. where it is (the names CG100+ draws; Casio's are in their pictures)
for subj, want in (('maths,further,physics', ['Search', 'Maths', 'Further Maths']), ('physics,chemistry', ['Search', 'Chemistry', 'Physics']), ('further', ['Search', 'Further Maths', 'Link']),
                   ('none', ['Search', 'Link'])):
    r = Run(AT, SIM_SUBJ=subj)
    seen = re.findall(r'^TEXT -?\d+ 197 (.*)$', r.err, re.M)
    check('in front of the first subject: %s' % subj, seen[:len(want)] == want, seen[:8])
r = Run(AT + 'OK', SIM_HOMEQ='1')
check('Question on HOME: one place on', Run(AT + 'RIGHT OK', SIM_HOMEQ='1').img == Run(AT + 'RIGHT CATALOG', SIM_HOMEQ='1').img != r.img)

# 2. the letters of the others: each opens what it opened without the icon
jobs = [(k, q, s) for k in ('7', '8', '9', '4', '5', '6') for q in '01' for s in ('maths,further,physics', 'biology,chemistry')]
def letter(j):
    k, q, s = j
    a, b = (Run('ALPHA ' + k, SIM_HOMEQ=q, SIM_SUBJ=s, SIM_SEARCHHOME=o) for o in ('0', OFF))
    # (HOME, lit, is drawn first: only what opened counts)
    x, y = ([s for h, v, s in r.at if v not in (69, 133, 197)] for r in (a, b))
    return a.rc == b.rc == 0 and x == y, (x[:4], y[:4])
for j, (ok, what) in zip(jobs, par(letter, jobs)): check('ALPHA %s opens the same (Question %s, %s)' % j, ok, what)
check('... ALPHA M is Maths', 'A-level Maths' in Run('ALPHA 7').text)

# 3. what it does
for k in ('OK', 'EXE'): check('%s is CATALOG\'s search' % k, Run(AT + k).img == Run(AT + 'CATALOG').img != Run(AT).img)
check('BACK: HOME, Search lit', Run(AT + 'OK BACK').img == Run(AT).img != Run(AT + 'LEFT').img)
check('AC, HOME: the same', Run(AT + 'OK HOME').img == Run(AT).img)
check('... and opens again', Run(AT + 'OK BACK OK').img == Run(AT + 'OK').img)
for w, back in (('statistics', 'BACK BACK'), ('friction', 'BACK BACK')):
    check('%s found there, BACK twice: Search lit' % w, Run(AT + 'OK %s OK %s' % (T(w), back)).img == Run(AT).img, w)
    check('%s found there, HOME: as from CATALOG' % w, Run(AT + 'OK %s OK HOME' % T(w)).img == Run(AT + 'CATALOG %s OK HOME' % T(w)).img)

# 4. moving: it counts as a cell
n = 21 + 1 + 3 + 1               # Casio's, Search, the subjects, Link
check('all the way round', Run('RIGHT ' * n).img == Run('RIGHT LEFT').img != Run('RIGHT ' * (n - 1)).img)
check('LEFT from Maths: every pixel, the F of Further Maths too', Run(AT + 'RIGHT LEFT').img == Run(AT).img)
check('DOWN to it, UP from it', Run('RIGHT ' + 'DOWN ' * 5 + 'UP DOWN').img == Run(AT).img != Run('RIGHT ' + 'DOWN ' * 5 + 'UP').img)
check('Full Screen', Run(AT + 'OK BACK', SIM_FULL='1').img == Run(AT, SIM_FULL='1').img != Run(AT + 'RIGHT', SIM_FULL='1').img)
for c in ('int', 'us', 'pt'): check('country %s' % c, Run(AT + 'OK', SIM_COUNTRY=c).img == Run(AT + 'CATALOG', SIM_COUNTRY=c).img)

# 5. its setting: found by its name; the icon goes, the one that was lit stays lit; kept
row = Run('CATALOG ' + T('search on home'))
check('the setting is found by its name', any('Search on HOME' in t for t in row.text), row.text)
gone = Run(AT, SIM_SEARCHHOME=OFF)
check('off: no icon, Maths is there', 'Search' not in re.findall(r'^TEXT -?\d+ 197 (.*)$', gone.err, re.M) and Run(AT + 'OK', SIM_SEARCHHOME=OFF).img == Run('ALPHA 7', SIM_SEARCHHOME=OFF).img)
d = tempfile.mkdtemp()
hide = 'CATALOG %s OK OK DOWN OK BACK BACK BACK' % T('search on home')
a = Run(AT + 'RIGHT ' + hide, SIM_STORE=d)
check('switched off from the search: Maths, that was lit, still is', a.img == gone.img, a.text)
check('... after a start too', Run(AT, SIM_STORE=d).img == gone.img)
check('... and on again', Run(AT + hide.replace('OK OK DOWN OK', 'OK OK UP OK'), SIM_STORE=d).img == Run(AT + 'RIGHT').img)
check('off: CATALOG still searches', Run('CATALOG', SIM_SEARCHHOME=OFF).img == Run('CATALOG').img)

# 6. older settings files: before the icon was there; with the counter HOME's hint had
d = tempfile.mkdtemp()
Run(hide, SIM_STORE=d)
f = os.path.join(d, 'CG100P.CFG')
b = bytearray(open(f, 'rb').read())
def summed(b):
    s = 0x5b
    for x in b[128:161]: s = (s * 31 + x) & 0xffffffff
    return bytes(b[:-4]) + struct.pack('<I', s)
check('the file has its third block', len(b) == 168 and summed(b) == bytes(b), len(b))
if len(b) == 168:
    def store(b):
        d = tempfile.mkdtemp()
        open(os.path.join(d, 'CG100P.CFG'), 'wb').write(summed(b))
        return d
    check('... with the icon off', Run(AT, SIM_STORE=store(b)).img == gone.img)
    n = onbcfg.settings().index('SI_SEARCHHOME') - 107        # (its place in the block: a file from before it has n values there)
    for searches in (0, 2, 3):
        o = bytearray(b); o[128 + n - 1] = searches; o[128 + n:160] = bytes(32 - n); o[160] = n
        check('a file from before it, %d searches: the icon, no hint' % searches, Run(AT, SIM_STORE=store(o)).img == Run(AT).img)

# 7. the top bar says HOME, nothing else
for e in ({}, {'SIM_FULL': '1'}, {'SIM_STORE': tempfile.mkdtemp()}, {'SIM_LANG': 'fr'}):
    check('no hint on HOME: %s' % (sorted(e),), HINT not in Run('RIGHT', **e).err)
check('... it stays where Casio\'s Catalog and the subjects\' lists have it', HINT in Run('1 CATALOG').text and HINT in Run('ALPHA 7').text)

# 8. + off: no icon
v = {'SIM_VANILLA': '1'}
check('+ off: 21 icons', Run('RIGHT ' * 21, **v).img == Run('RIGHT LEFT', **v).img)
check('+ off: no Search', 'Search' not in Run('LEFT', **v).text)

# 9. its name, its picture
for l, w in (('en', 'Search'), ('fr', 'Chercher'), ('es', 'Buscar'), ('pt', 'Pesquisar'), ('it', 'Cerca'), ('nl', 'Zoeken')):
    r = Run(AT, SIM_LANG=l)
    check('its name: %s' % l, re.search(r'^TEXT -?\d+ 197 %s$' % w, r.err, re.M), [t for t in r.text][:6])
def tile(r):
    w = int(r.img.split(None, 3)[1]); p = r.img[-w * 216 * 3:]
    return [[tuple(p[(y * w + x) * 3:(y * w + x) * 3 + 3]) for x in range(92 + 14, 92 + 78)] for y in range(152 + 6, 152 + 42)]
def theme(t):
    lit, plain = (tile(Run(AT + k, SIM_THEME=str(t))) for k in ('', 'RIGHT'))
    lum = lambda c: .3 * c[0] + .59 * c[1] + .11 * c[2]
    return [len({c for r in p for c in r}) >= 4 and abs(lum(p[14 - 6][34 - 14]) - lum(p[1][1])) > 40 for p in (plain, lit)]
names = re.findall(r'^    PALX?\("([^"]+)"', open('../src/theme.c').read(), re.M)
for t, (a, b) in zip(names, par(theme, range(len(names)))):
    check('%s: the glass stands out from the page' % t, a)
    check('%s: ... and from the lit tile' % t, b)
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
