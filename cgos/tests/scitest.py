#!/usr/bin/env python3
"""The science forms of Database (src/sci.h), replayed key by key from HOME with sciplay.py.
    tests/scitest.py [-v] [text]       (text: only the cases whose form or paper has it)
Each subject has its cases in sci_<subject>_cases.py (sci_chem_cases.py says how they are written). For every case the answers,
as shown, and the lines asked for in the working; then the same question in other units, with a 0, with a value missing and
with an impossible one: those must show a message and no number. And every form has a case, no form is left without a refusal,
HOME's search finds each form by its name under what it found before, and + off nothing of it is there. Prints 'passed N of M'."""
import glob, importlib, os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sciplay
from sciplay import form, path, play, plain, sim, LET
VERB = '-v' in sys.argv
only = [a for a in sys.argv[1:] if a != '-v']
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
def values(s): return [tuple(x.strip().split('=', 1)) for x in s.split(';') if x.strip()]
def alike(a, b, near=0):                        # the same figure however it is written (0.0016, 1.6x10-3; near: to so many parts)
    if a is None: return False
    if a == b: return True
    x, _, u = a.partition(' '); y, _, w = b.partition(' ')
    f = lambda s: float(re.sub(r'x10(-?\d+)$', r'e\1', s))
    try: return u == w and abs(f(x) - f(y)) <= abs(f(y)) * (near or 1e-9)
    except ValueError: return False
def run(subj, form, vals, table, acc=0):
    try: return play(form, values(vals), table, acc, subject=subj)
    except ValueError as e: return {}, [], 'CASE: %s' % e, []

def one(job):
    subj, c = job
    form, vals, want, more = c[:4]
    out = []
    t = more.get('table')
    got, work, err, keys = run(subj, form, vals, t, more.get('acc', 0))
    tag = '%s%s: %s' % (more['paper'] + ' ' if 'paper' in more else '', form, vals or t)
    out.append((tag, all(alike(got.get(k), v) for k, v in want.items()), '-> %s %s' % (got, err)))
    for w in more.get('work', []): out.append((tag + ' shows ' + w, any(w in l for l in work), '-> %s' % work))
    if 'unit' in more:
        g, _, e, _ = run(subj, form, more['unit'], t)
        out.append((form + ' in other units: ' + more['unit'], all(alike(g.get(k), v, .006) for k, v in want.items()), '-> %s %s' % (g, e)))
    for kind in ('zero', 'miss', 'bad'):
        if kind not in more: continue
        m = more[kind]
        if isinstance(m, list): v, tt = vals, m
        elif '=' in m or m == '': v, tt = m, t
        else: v, tt = '; '.join('%s=0' % a if a == m else '%s=%s' % (a, b) for a, b in values(vals)), t
        g, _, e, _ = run(subj, form, v, tt)
        out.append(('%s %s: %s %s' % (form, kind, v, tt or ''), not g and e and not e.startswith(('CASE', 'exit')), '-> %s %s' % (g, e)))
    return out

forms = sciplay.load()
jobs, every, words = [], set(), []
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sci_*_cases.py'))):
    m = importlib.import_module(os.path.basename(f)[:-3])
    jobs += [(m.SUBJECT, c) for c in m.CASES]
    if getattr(m, 'OPTIONS', False): every.add(m.SUBJECT)
    words += getattr(m, 'WORDS', {}).items()
if only: jobs = [j for j in jobs if only[0] in j[1][0] or only[0] in j[1][3].get('paper', '')]
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '4'))) as ex:
    for r in ex.map(one, jobs):
        for a in r: check(*a)
    if not only:
        for (s, n), f in forms.items():
            mine = [c for q, c in jobs if q == s and c[0] == n]
            if f['page']: continue
            check('%s > %s has a case' % (s, n), mine)
            if f['grid'] or any(not x['opts'] for x in f['f']): check('%s > %s has a refusal' % (s, n), any(k in c[3] for c in mine for k in ('zero', 'miss', 'bad')))
            if s not in every: continue
            seen = {i: set() for i, x in enumerate(f['f']) if x['opts']}
            for c in mine:
                v = {}
                for a, b in values(c[1]):       # (the field that sciplay takes)
                    at = [i for i, x in enumerate(f['f']) if x['name'] == a] or [i for i, x in enumerate(f['f']) if x['name'].startswith(a)]
                    o = f['f'][at[0]]['opts']
                    if o and b[0] == '#': b = ([w for w in o if w.startswith(b[1:])] or [o[int(b[1:]) - 1]])[0]     # (the key typed on it)
                    v[at[0]] = b
                for i in seen:
                    o = f['f'][i]['opts']
                    seen[i].add(int(f['f'][i]['d']) if i not in v else ([q for q, w in enumerate(o) if w == v[i]] or [q for q, w in enumerate(o) if w.startswith(v[i])])[0])
            left = [(f['f'][i]['name'], o) for i in seen for q, o in enumerate(f['f'][i]['opts']) if q not in seen[i] and o != '(choose)']
            if seen: check('%s > %s: every option tried' % (s, n), not left, '-> %s' % left)
        # the search: a form's name's words find it; nothing it found before moves
        def search(f, w=None):
            w = w or ' '.join(re.findall(r'[A-Za-z]{2,}', f['name'].replace('D', '')))
            k = ['CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in w.upper()]
            log = sim(k, SIM_SEARCHLOG='1')[1]
            last = log[log.rfind('\nKEY '):]
            rows = [plain(m.group(3)) for m in re.finditer(r'TEXT (\d+) (\d+) (.*)', last) if m.group(1) in ('44', '67')]
            tail = re.search(r'\nSCIENCE\|(.*)', plain(log[log.rfind('\nSCIENCE'):]))
            return f, w, rows, tail.group(1).split('|') if tail else []
        for f, w, rows, tail in ex.map(search, list(forms.values())):
            check('search %r: %s' % (w, f['name']), any(r.startswith(f['name']) for r in tail), '-> %s' % tail)
            at = [i for i, r in enumerate(rows) if r in tail or any(q.split('  ')[0] == r for q in tail)]
            check('search %r: the sciences last' % w, at == list(range(len(rows) - len(at), len(rows))), '-> %s' % rows)
        for (w, n), (_, _, _, tail) in zip(words, ex.map(lambda x: search(None, x[0]), words)):
            check('search %r finds %s' % (w, n), any(r.startswith(n) for r in tail), '-> %s' % tail)
        a, b = (sim(['SQRT'] + ['DOWN'] * n, SIM_VANILLA='1')[0].stdout for n in (0, 2))
        f = forms[('Chemistry', 'Kc')]
        for k in (path(f)[:2], path(f)[:-1], path(f), path(f) + ['DOWN', '2', 'EXE']):
            check('HOME and Science again: where it was (%d keys)' % len(k), sim(k)[0].stdout == sim(k + ['HOME', 'ALPHA', '4'])[0].stdout)
        # a digit that names no choice, a point, a digit on a Side: said, or done; never ignored
        for n, down, k, ok in (('Rate Equation', 3, '5', True), ('Rate Equation', 3, 'DOT', True), ('Rate Equation', 3, '2', False), ('Titration', 3, '3', True), ('Titration', 3, '2', False), ('Rate Equation', 8, '9', True)):
            log = plain(sim(path(form(n)) + ['DOWN'] * down + [k])[1])
            check('%s: %s typed on row %d %s' % (n, k, down + 1, 'is refused' if ok else 'picks'), ('not a choice' in log[log.rfind('\nKEY '):]) == ok)
        # after the box of the x10 key: a point or another x10 is refused, any other sign leaves the box; no key is lost
        at = path(form('How Many Times'))
        for k, ok in (('5 EXP10 3 DOT 5', True), ('5 EXP10 3 EXP10 2', True), ('5 EXP10 MUL 2', True), ('5 EXP10 3 MUL 2', False), ('5 EXP10 MINUS 3 PLUS 2', False)):
            check('%s: %s' % (k, 'refused' if ok else 'typed'), ('The power is' in plain(sim(at + k.split()[:-1])[1])) == ok)
        for k, w in (('5 EXP10 3 MUL 2', '1 0 0 0 0'), ('5 EXP10 3 FRAC 2', '2 5 0 0'), ('5 EXP10 1 2 LEFT DEL MUL 2', '1 0 0 0'), ('5 EXP10 3 LEFT MUL 2', '1 0 0 0 0'), ('5 EXP10 3 MINUS 2', '4 9 9 8'), ('LPAR 5 EXP10 3 RPAR MUL 2', '1 0 0 0 0')):
            p, q = (plain(sim(at + x.split() + ['EXE', '1', 'EXE', 'NEXTTAB'])[1]) for x in (k, w))
            f = lambda s: re.findall(r'TEXT 900 \d+ (Times.*)', s[s.rfind('\nKEY '):])
            check('%s is %s' % (k, w), f(p) and f(p) == f(q), '-> %s %s' % (f(p), f(q)))
        side = path(form('Hess: Formation Data')) + ['LEFT']
        check('Hess: 2 typed on Side is Product', sim(side + ['2'])[0].stdout == sim(side + ['OK'])[0].stdout)
        check('+ off: Database has its two rows only', a == b and len(a) > 1000)
        # the tables, and every form's picture in Light and OLED has nothing past the screen's edge (sim's own clip test is v103themetest's)
        for (s, n), f in forms.items():
            if not f['page']: continue
            p, log = sim(sciplay.path(f))
            last = plain(log[log.rfind('\nKEY '):])
            check('%s > %s opens' % (s, n), p.returncode == 0 and re.search(r'\d-\d', last))
print('passed %d of %d' % (passed, total))
