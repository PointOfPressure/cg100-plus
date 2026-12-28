#!/usr/bin/env python3
r"""V210KEYS: System > CG100+ > Shortcut Keys, in the simulator (on Casio's OS: v210keysemutest.py). docs/reports/REPORT-v210keys.md
    tests/v210keystest.py [-v]
page     its row, its three rows and what is said under them; search finds it; a loader without it: no TOOLS Key, an OS image without it: no Extra Key; the
         + off: none of it; in six languages every line ends on the screen
file     each choice kept; CUKEYS.BIN byte for byte, gone when both are as they start; the settings file is the old one until something is chosen, its first two
         blocks are whole for a version from before, a file from before is read, a damaged third block costs these three alone
exit     SHIFT HOME, ALPHA HOME leave from every app on HOME, with something typed, from TOOLS, SETTINGS, FORMAT, CATALOG and VARIABLE over it, from search, from
         a dialog, a form, a subject, a page of System; not when it is off, not with the other one, not in ALPHA's lock, not with the + off; HOME alone never
unsaved  Python, a text and a page of My files ask as ever: Yes saves and leaves, No leaves, BACK stays, and then HOME alone doesn't leave"""
import scratch
import io, os, re, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from onbcfg import settings
SIM, VERB = os.path.abspath('../sim/build/sim'), '-v' in sys.argv
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8')))
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:400]))
def sim(keys, **e):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=dict(env, SIM_APP='os', SIM_TEXTLOG='1', SIM_EXITLOG='1', **{k: str(v) for k, v in e.items()}))
    return p.stdout, p.stderr.decode('latin-1') if not p.returncode else 'rc %d' % p.returncode
def left(log): return len(re.findall(r'^EXIT$', log, re.M))
def said(log): return [l.split(' ', 3)[3] for l in log.splitlines() if l.startswith('TEXT ') and l.count(' ') > 2]
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
def Q(w): return 'CATALOG ' + ' '.join(LET[c] for c in w)
PAGE = Q('SHORTCUT KEYS') + ' EXE '
def pick(n): return 'EXE ' + 'DOWN ' * n + 'EXE '
def choose(a, b, c): return PAGE + pick(a) + 'DOWN ' + pick(b) + 'DOWN ' + pick(c)
# (the last picture alone: a page drawn before it doesn't count)
def last(keys, **e):
    a, b = said(sim(keys, **e)[1]), said(sim(' '.join(keys.split()[:-1]), **e)[1])
    return a[len(b):] or a

#--- page
rows = last(PAGE)
check('page: its rows', [r for r in rows if r.endswith(' Key') or r == 'Shortcut Keys'] == ['Shortcut Keys', 'TOOLS Key', 'Extra Key', 'Exit Key'], rows)
check('page: as it starts', rows.count('Off') == 2 and 'Add-in Menu' in rows, rows)
check('page: TOOLS: what it does', "What TOOLS opens on Casio's HOME." in rows and not any('Hold' in r for r in rows), rows)
r = last(PAGE + 'EXE DOWN EXE')
check('page: at once: how the menu is reached is said', 'Hold it down for the add-in menu.' in r and 'CG100+' in r, r)
r = last(PAGE + 'DOWN')
check('page: Extra Key: what it does', "On Casio's HOME it does what TOOLS does." in r and 'TOOLS always works too.' in r, r)
r = last(PAGE + 'DOWN DOWN')
check('page: Exit Key: what it does', "From any page straight to Casio's HOME." in r and 'Your work is saved.' in r, r)
for w in ('KEY', 'SHORTCUT', 'KEYBIND', 'TOOLS', 'EXIT', 'ADD IN MENU', 'CASIO HOME', 'HOTKEY'):
    check('search: ' + w, any(x.startswith('Shortcut Keys  System > CG100+') for x in said(sim(Q(w) + ' ' + 'DOWN ' * 12)[1])))
for w in ('CUT', 'CUTS', 'VARIABLE', 'LEAVE'): check('search: not in front of the maths: ' + w, not any('Shortcut' in x for x in said(sim(Q(w) + ' ' + 'DOWN ' * 12)[1])))
r = last(PAGE, SIM_KEYCAPS=1)
check('an OS image from before: no Extra Key', 'TOOLS Key' in r and 'Extra Key' not in r and 'Exit Key' in r, r)
r = last(PAGE, SIM_KEYCAPS=0)
check('a loader from before: Exit Key alone, and it promises no more than that', 'TOOLS Key' not in r and 'Extra Key' not in r and 'Leaves CG100+ from any page.' in r, r)
r = said(sim('TAN ' + 'DOWN ' * 12, SIM_VANILLA=1)[1])
check('the + off: no such row', not any('Shortcut' in x for x in r), r[-10:])
def wide(l):
    bad = []
    for k in ('', pick(1), 'DOWN ', 'DOWN ' + pick(1), 'DOWN DOWN ', 'DOWN DOWN ' + pick(1), 'EXE', 'DOWN EXE', 'DOWN DOWN EXE'):
        im = Image.open(io.BytesIO(sim(PAGE + k, SIM_LANG=l)[0])).convert('L')
        w, h = im.size
        a = im.crop((374, 120, 384, 170)).getextrema()
        if a[0] != a[1] and 'EXE' not in k.split()[-1:]: bad.append((k, a))
    en = set(last(PAGE)) if l != 'en' else set()
    t = last(PAGE, SIM_LANG=l)
    return l, not bad and len(t) >= 6 and 'Shortcut Keys' not in (t if l != 'en' else []), (bad, t)
for l, ok, why in pool.map(wide, ('en', 'fr', 'es', 'pt', 'it', 'nl')): check('page in ' + l, ok, why)

#--- file
SI = settings()
def csum(b, s):
    for x in b: s = (s * 31 + x) & 0xffffffff
    return struct.pack('<I', s)
def rd(st, n):
    p = os.path.join(st, n)
    return open(p, 'rb').read() if os.path.exists(p) else None
def want(a, b): return b'CUKEYS01' + b'MA'[a:a + 1] + b'0CV'[b:b + 1] + b'CGOS.g3a'.ljust(22, b'\0')
def kept(t):
    a, b, c = t
    with tempfile.TemporaryDirectory() as st:
        sim(choose(a, b, c) + 'HOME IDLE', SIM_STORE=st)
        f, k = rd(st, 'CG100P.CFG'), rd(st, 'CUKEYS.BIN')
        r = last(PAGE, SIM_STORE=st)
        v = [('Add-in Menu', 'CG100+')[a], ('Off', 'CATALOG', 'VARIABLE')[b], ('Off', 'SHIFT HOME', 'ALPHA HOME')[c]]
        ok = [k == (want(a, b) if a or b else None), all(x in r for x in v), f is not None and len(f) == (168 if a or b or c else 128)]
        sim(PAGE + 'EXE 1 DOWN EXE 1 DOWN EXE 1 HOME IDLE', SIM_STORE=st)
        ok += [rd(st, 'CUKEYS.BIN') is None, rd(st, 'CG100P.CFG')[128:160] in (b'', bytes(32)), 'Add-in Menu' in last(PAGE, SIM_STORE=st)]
        return t, all(ok), (ok, k, r)
for t, ok, why in pool.map(kept, [(a, b, c) for a in (0, 1) for b in (0, 1, 2) for c in (0, 1, 2) if a or b or c]): check('file: %d %d %d: kept, written, and gone again' % t, ok, why)
with tempfile.TemporaryDirectory() as st:
    sim(PAGE + 'DOWN DOWN EXE 2 HOME IDLE', SIM_STORE=st, SIM_KEYCAPS=0)
    check('file: a loader from before: none is written', rd(st, 'CUKEYS.BIN') is None)
    for n in os.listdir(st): os.remove(os.path.join(st, n)) if os.path.isfile(os.path.join(st, n)) else None
    sim(choose(1, 1, 1) + 'HOME IDLE', SIM_STORE=st)
    f = rd(st, 'CG100P.CFG')
    check('file: a version from before finds its two blocks whole', f[5] == 80 and csum(f[:92], 0x5a) == f[92:96] and f[123] <= 27 and csum(f[96:124], 0x5a) == f[124:128], f.hex())
    check('file: the third is what was chosen', f[128:131] == b'\1\1\1' and f[160] == len(SI) - 107 and csum(f[128:161], 0x5b) == f[164:168], f[128:].hex())
    for name, b, keep in (('from before: the three as they start', f[:128], False), ('its third block damaged: the three as they start', f[:129] + b'\7' + f[130:], False), ('whole', f, True)):
        b = bytearray(b); b[12 + SI.index('SI_THEME')] = 1; b[92:96] = csum(b[:92], 0x5a)
        for n in ('CG100P.CFG', 'CG100P.CF2'): open(os.path.join(st, n), 'wb').write(b)
        r, u = last(PAGE, SIM_STORE=st), said(sim('TAN DOWN DOWN DOWN DOWN OK', SIM_STORE=st)[1])
        check('file: ' + name + '; the rest is kept', ('SHIFT HOME' in r) == keep and ('CATALOG' in r) == keep and 'Dark' in u, (r, u[-8:]))

#--- exit
S, A, OFF = dict(SIM_OUTKEY=1), dict(SIM_OUTKEY=2), dict(SIM_OUTKEY=0)
CELLS = '1 2 3 4 5 6 7 8 9 XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR'.split()
WAYS = {}
for c in CELLS:
    WAYS['app ' + c] = c
    for k in ('1 PLUS 2', 'TOOLS', 'TOOLS EXE', 'SETTINGS', 'SETTINGS EXE', 'FORMAT', 'CATALOG', 'CATALOG EXE', 'VARIABLE', 'EXE', 'EXE EXE'): WAYS['app %s, %s' % (c, k)] = c + ' ' + k
WAYS.update({'HOME': '', 'HOME\'s TOOLS': 'TOOLS', 'recent apps': '1 HOME HOME', 'search': 'CATALOG', 'search, typed': Q('QUADRATIC'), 'found': Q('QUADRATIC') + ' EXE', 'a form': Q('PROJECTILE') + ' EXE',
             'a form, typed in': Q('PROJECTILE') + ' EXE 1 2 EXE 3', 'Chemistry': Q('CHEMISTRY') + ' EXE EXE', 'Physics': Q('PHYSICS') + ' EXE EXE', 'Computer Science': Q('COMPUTER SCIENCE') + ' EXE EXE EXE',
             'System > CG100+': Q('MENU NUMBERS') + ' EXE', 'this page': PAGE, 'its list': PAGE + 'EXE', 'the theme picker': 'TAN DOWN DOWN DOWN DOWN OK DOWN OK', 'a graph': '5 XTT SQUARE EXE NEXTTAB',
             'a graph, traced': '5 XTT SQUARE EXE NEXTTAB EXE RIGHT', 'a working': '1 1 DIV 3 EXE TOOLS 5', 'the tour': Q('WELCOME TOUR') + ' EXE', 'calculating': '1 SHIFT LPAR 9'})
def leaves(kv):
    n, k = kv
    out = [left(sim(k + ' ' + m + ' HOME 5 1 PLUS', **e)[1]) for m, e in (('SHIFT', S), ('ALPHA', A), ('SHIFT', OFF), ('', S), ('', A))]
    return n, out == [1, 1, 0, 0, 0], out
for n, ok, why in pool.map(leaves, WAYS.items()): check('exit: ' + n, ok, why)
for n, k, e in (('ALPHA HOME with SHIFT HOME chosen', '1 1 ALPHA HOME', S), ('SHIFT HOME with ALPHA HOME chosen', '1 1 SHIFT HOME', A), ('ALPHA\'s lock', '1 SHIFT ALPHA XTT HOME', A), ('SHIFT, SHIFT, HOME', '1 SHIFT SHIFT HOME', S),
                ('SHIFT, a key, HOME', '1 SHIFT SIN HOME', S), ('ALPHA, a letter, HOME', '1 ALPHA XTT HOME', A), ('the + off, SHIFT HOME', '1 1 SHIFT HOME', dict(S, SIM_VANILLA=1)), ('the + off, ALPHA HOME', '1 1 ALPHA HOME', dict(A, SIM_VANILLA=1))):
    check('exit: not by ' + n, left(sim(k + ' 5 1', **e)[1]) == 0)

#--- unsaved
def ask(keys, files, name, **e):
    with tempfile.TemporaryDirectory() as st:
        os.mkdir(st + '/My files')
        for n, b in files.items(): open(os.path.join(st, n), 'w').write(b)
        o = sim(keys, SIM_STORE=st, **dict(S, **e))[1]
        return left(o), rd(st, name), said(o)
PY = 'POW 1 PLUS 1 SHIFT HOME'
for n, k, l, b in (('Yes', ' 1', 1, True), ('No', ' 2', 1, None), ('BACK', ' BACK', 0, None), ('BACK, HOME alone', ' BACK POW HOME HOME BACK', 0, None), ('BACK, again, No', ' BACK SHIFT HOME 2', 1, None)):
    x = ask(PY + k, {}, 'module.py')
    check('unsaved: Python: ' + n, x[0] == l and 'Save this file?' in x[2] and (b is None or bool(x[1])), x[:2] + (x[2][-6:],))
for f, body in (('note.txt', 'hello\n'), ('note.md', '# Title\n= U = 5 from 0 to 10 step 1\n= V = 2*U\nlast')):
    P = Q('MY FILES') + ' EXE EXE '
    T = P + ('TOOLS 3 1 2 ' if f == 'note.txt' else 'DOWN DOWN DOWN 1 PLUS 2 EXE ')
    f = 'My files/' + f
    x = ask(P + 'SHIFT HOME', {f: body}, f, SIM_CASHOME=1)
    check('unsaved: %s, nothing changed: no question' % f, x[0] == 1 and 'Save this file?' not in x[2], x[:2] + (x[2][-8:],))
    x = ask(T + 'SHIFT HOME', {f: body}, f, SIM_CASHOME=1)
    asks = 'Save this file?' in x[2]
    check('unsaved: %s: asked, or saved by itself' % f, asks and x[0] == 0 or x[0] == 1 and x[1] != body.encode(), x[:2] + (x[2][-8:],))
    for n, k, l in ((('Yes', ' 1', 1), ('No', ' 2', 1), ('BACK, HOME alone, No', ' BACK HOME 2', 0)) if asks else ()):
        x = ask(T + 'SHIFT HOME' + k, {f: body}, f, SIM_CASHOME=1)
        check('unsaved: %s: %s' % (f, n), x[0] == l and (x[1] != body.encode()) == (n == 'Yes'), x[:2] + (x[2][-8:],))
print('v210keystest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
