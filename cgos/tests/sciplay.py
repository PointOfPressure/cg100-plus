#!/usr/bin/env python3
"""Plays Database's science forms (src/sci.h) key by key from HOME, from the words on the form. For scitest.py, and by hand:
    tests/sciplay.py Titration "Conc. in burette=0.100" "Titre=24.5" "Volume of sample=25.0 cm3"
    tests/sciplay.py "Empirical Formula" "[C,40.0;H,6.7;O,53.3]"         (a table: rows ; cells , sides R or P)
    tests/sciplay.py -l [NAME]                                               lists the forms, or one's fields
A field is named by its first letters; its value may have a unit (typed as on the form: mol dm-3), a formula, or an option's
first letters; empty clears it. -s 3 sets Accuracy's 3rd choice, -o FILE a picture of the result."""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.environ.get('COST_SIM', HERE + '/../sim/build/sim')
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
HIDE, MR = 1 << 10, 1 << 7
ELS = set('H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am'.split())
USUAL = 'Cu Si Ni Pb Sn Bi In Nb Sb Yb Ac Pu'.split()

def plain(s):
    """the text of the calculator's codes"""
    s = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), s)
    s = re.sub('\xe5([\xc0-\xc9])', lambda g: chr(ord(g.group(1)) - 0xc0 + 48), s)
    s = re.sub('\xe5([\xd0-\xd9])', lambda g: chr(ord(g.group(1)) - 0xd0 + 48), s)
    for a, b in (('\xe5\xcb', '+'), ('\xe5\xcc', '-'), ('\xe5\x43', 'D'), ('\xe6\x43', 'd'), ('\xe6\x91', '->'), ('\xe6\xb2', '#'), ('\xe6\x4b', '\xb5'), ('\xe5\xbe', '\xb1'), ('\xe6\x4f', 'pi'), ('\xe6\x57', 'psi'), ('\xe6\x56', 'chi'), ('\xe5\x51', 'S'), ('\xa9', 'x'), ('\x87', '-'), ('\x9c', '\xb0')): s = s.replace(a, b)
    return s

def sim(keys, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', **env)
    p = subprocess.run([SIM] + keys, capture_output=True, timeout=120, env=e, cwd='/tmp')
    return p, p.stderr.decode('latin-1')

FORMS = {}
def load():
    if FORMS: return FORMS
    f = None
    names = []
    for l in sim('ALPHA 4 OK'.split(), SIM_SCIDUMP='1')[1].split('\n'):
        t = l.split('\t')
        if t[0] == 'SCI':
            if t[1] not in names: names.append(t[1])
            f = dict(subject=t[1], si=names.index(t[1]), g=int(t[2]), j=int(t[3]), name=plain(t[4]), keys=t[5], page=t[6] == '1', grid=None, f=[])
            FORMS[(t[1], f['name'])] = f
        elif t[0] == 'SCIG': f['grid'] = dict(rows=int(t[1]), kind=t[2], names=t[3] == '1', sides=t[4].split('|'), more=len(t) > 5 and t[5] != '-')
        elif t[0] == 'SCIF': f['f'].append(dict(name=plain(t[1]), flags=int(t[2]), when=int(t[3]), on=int(t[4]), d=float(t[5]), unit=int(t[6]), opts=[plain(o) for o in t[7].split('|')] if t[7] else None, units=[plain(u) for u in t[8].split('|')] if t[8] else []))
    return FORMS

def form(name, subject=None):
    c = [f for (s, n), f in load().items() if n == name and subject in (None, s)]
    if not c: sys.exit('no form called %r' % name)
    return c[0]

def path(f): return 'ALPHA 4'.split() + ['DOWN'] * f['si'] + ['OK'] + ['DOWN'] * f['g'] + ['OK'] + ['DOWN'] * f['j'] + ['OK']
def num(s): return [{'-': 'MINUS', '.': 'DOT', 'e': 'EXP10', '/': 'DIV', '*': 'MUL', '+': 'PLUS', '(': 'LPAR', ')': 'RPAR', '^': 'POW'}.get(c, c) for c in s.lower()]
def auto(s, c):                                 # sci_auto_case's rule: what the key alone gives
    p = s[-1:]
    if p.isupper():
        two = p + c.lower()
        return c.lower() if two in ELS and (c not in ELS or p not in ELS or two in USUAL) else c
    return 'e' if c == 'E' and (not s or p == '+') else c
def formula(s):
    k = []
    for i, c in enumerate(s):
        if c.isalpha():
            C = c.upper()
            if C in 'DKLMNOPQRUVWXYZ': k.append('ALPHA')
            k.append(LET[C])
            if auto(s[:i], C) != c: k.append('UP')
        else: k.append({'(': 'LPAR', ')': 'RPAR', '.': 'DOT', '^': 'POW', '+': 'PLUS', '-': 'MINUS'}.get(c, c))
    return k
numeric = lambda s: re.match(r'[-+.\d(]', s) is not None
FREE = object()

def play(name, values=(), grid=None, acc=0, subject=None, run=True, start=None, **env):
    """the form's result: ({answer: 'value unit'}, [working], error text, keys)"""
    f = form(name, subject)
    keys = list(start) if start is not None else path(f)
    opt = [int(x['d']) for x in f['f']]
    line, gr = 0, 0
    if f['grid']:
        G = f['grid']
        kind, side, gr = G['kind'], 'R', G['rows'] if G['names'] else 1
        if G['more']:                           # (the form's one choice shows the last column)
            if any(v == f['f'][0]['opts'][1] or f['f'][0]['opts'][1].startswith(v) for _, v in values): keys += ['DOWN', 'RIGHT', 'UP']; opt[0] = 1
            else: kind = kind[:-1]
        first = min([i for i, c in enumerate(kind) if c != 's'])
        r = 0
        for row in grid or []:
            if 's' in kind:
                if row[0] != side: keys += ['LEFT'] * first + ['OK'] + ['RIGHT'] * first
                side = row[0]
                row = row[1:]
            at, any_ = first, False
            for v in row:
                if v == '':
                    if at < len(kind) - 1: keys += ['RIGHT']; at += 1
                    elif any_ or G['names']: keys += ['EXE']; at = 99
                    continue
                keys += (formula(v) if kind[at] in 'ft' else num(v)) + ['EXE']
                any_ = True
                at = at + 1 if at < len(kind) - 1 else 99
            while at != 99:
                keys += ['EXE'] if at == len(kind) - 1 else ['RIGHT']
                at = at + 1 if at < len(kind) - 1 else 99
            r += 1
            if not G['names']: gr = min(G['rows'], r + 1)
        line = r if r < gr else gr              # (past the last row: the first field)
    show = lambda: [i for i, x in enumerate(f['f']) if not x['flags'] & HIDE and (x['when'] < 0 or x['on'] >> opt[x['when']] & 1)]
    def go(to):
        nonlocal line
        keys.extend(['DOWN'] * (to - line) if to > line else ['UP'] * (line - to))
        line = to
    for n, v in values:
        c = [i for i in show() if f['f'][i]['name'] == n] or [i for i in show() if f['f'][i]['name'].startswith(n)]
        if not c: raise ValueError('%s has no field %r (%s)' % (name, n, [f['f'][i]['name'] for i in show()]))
        i, x = c[0], f['f'][c[0]]
        go(gr + show().index(i))
        if x['opts']:
            if v[0] == '#':                         # '#2': the key 2 typed on the row
                o = [q for q, t in enumerate(x['opts']) if t.startswith(v[1:])] or [int(v[1:]) - 1]
                keys += num(v[1:])
                opt[i] = o[0]
                continue
            o = [q for q, t in enumerate(x['opts']) if t == v] or [q for q, t in enumerate(x['opts']) if t.startswith(v)]
            if not o: raise ValueError('%s: no option %r in %r' % (n, v, x['opts']))
            keys += ['RIGHT'] * ((o[0] - opt[i]) % len(x['opts']))
            opt[i] = o[0]
            continue
        v, _, u = v.partition(' ')
        if u:
            if u not in x['units']: raise ValueError('%s: no unit %r in %r' % (n, u, x['units']))
            if len(x['units']) > 1: keys += ['RIGHT'] * ((x['units'].index(u) - x['unit']) % len(x['units']))
        if v == '': keys += ['DEL']; continue
        if v == '?': continue
        keys += (num(v) if numeric(v) and not (x['flags'] & MR and v[0] == '(') else formula(v)) + ['EXE']
        line += 1
    if acc: go(gr + len(show())); keys += ['RIGHT'] * acc
    if not run: return keys
    keys.append('NEXTTAB')
    p, log = sim(keys, **env)
    if p.returncode: return {}, [], 'exit %d' % p.returncode, keys
    last = plain(log[log.rfind('\nKEY '):])
    ans, work, err = {}, [], []
    for l in last.split('\n'):
        m = re.match(r'TEXT 900 (\d+) (.*)', l)
        if m and m.group(2).startswith('| '): work.append(m.group(2)[2:])
        elif m: a, _, b = m.group(2).partition(' = '); ans[a] = b.strip()
        else:
            m = re.match(r'TEXT 72 \d+ (.*)', l)
            if m: err.append(m.group(1))
    play.png = p.stdout
    return ans, work, ' '.join(err), keys

if __name__ == '__main__':
    a, acc, out, env = sys.argv[1:], 0, None, {}
    if not a: sys.exit(__doc__)
    if a[0] == '-l':
        for (s, n), f in load().items():
            if len(a) > 1 and n != a[1]: continue
            print('%s > %s' % (s, n))
            if len(a) > 1:
                print('  table', f['grid'])
                for x in f['f']: print('  %-26s %s' % (x['name'], ' | '.join(x['opts'] or x['units'])))
        sys.exit()
    while a[0] in ('-s', '-o', '-t'):
        if a[0] == '-s': acc = int(a[1])
        elif a[0] == '-t': env['SIM_THEME'] = a[1]
        else: out = a[1]
        a = a[2:]
    grid = None
    vals = []
    for t in a[1:]:
        if t.startswith('['): grid = [[c.strip() for c in r.split(',')] for r in t.strip('[]').split(';')]
        else: vals.append(tuple(t.split('=', 1)))
    ans, work, err, keys = play(a[0], vals, grid, acc, **env)
    print(' '.join(keys))
    for k, v in ans.items(): print('  %s = %s' % (k, v))
    for l in work: print('    ' + l)
    if err: print('  ! ' + err)
    if out:
        from PIL import Image
        import io
        im = Image.open(io.BytesIO(play.png)); im.save(out)
