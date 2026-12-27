#!/usr/bin/env python3
"""The tables of the science forms, key by key. In every form of Database with a table, one of its own cases is filled in, then its first, a
middle and its last value are typed wrong and put right (by DEL and typing, by typing over, with EXE and with DOWN), a row is cleared, the
table is filled to its end and typed on, and typed down its columns with DOWN; and a form without one is filled in with DOWN: each time the result must be, to the pixel, what the form
shows when it is filled in straight away. Prints 'passed N of M'."""
import glob, importlib, os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sciplay
from sciplay import formula, num, path, plain, play, sim
VERB, only = '-v' in sys.argv, [a for a in sys.argv[1:] if a != '-v']
END = ['NEXTTAB']
def values(s): return [tuple(x.strip().split('=', 1)) for x in s.split(';') if x.strip()]
def result(keys):
    p, log = sim(keys + END)
    if 'TEXT 900' not in log[log.rfind('\nKEY '):]: p, log = sim(keys + END + ['BACK'] + ['PGUP'] * 5 + ['LEFT'] * 4)    # refused: the tables must be the same
    return p.returncode, p.stdout, plain(log[log.rfind('\nKEY '):])
def cell(kind, v): return sciplay.point_letters(v) if kind == 'v' else formula(v) if kind in 'ft' else num(v)
def variants(subj, name, vals, rows):
    f = sciplay.form(name, subj)
    G = f['grid']
    kind, first = G['kind'], min(i for i, c in enumerate(G['kind']) if c != 's')
    fill = lambda t, v=vals: play(name, values(v), t, 0, subject=subj, run=False)
    whole = fill(rows)
    at = lambda r, c: ['PGUP'] * 5 + ['LEFT'] * 4 + ['RIGHT'] * c + ['DOWN'] * r           # from wherever the cursor is
    wrong = lambda c: sciplay.point_letters('AB') if kind[c] == 'v' else formula('He') if kind[c] in 'ft' else num('77')
    out, n = [], len(rows)
    for r in sorted({0, n // 2, n - 1}):
        cols = [c for c in range(first, len(rows[r])) if rows[r][c] != '']
        if not cols: continue
        for c in sorted({cols[0], cols[-1]}):
            right = cell(kind[c], rows[r][c])
            for end in ('EXE', 'DOWN'):
                if kind[c] in 'ft' and end == 'DOWN' and rows[r][c][-1:].isalpha(): continue       # (there DOWN changes the letter's case)
                bad = at(r, c) + wrong(c) + ['EXE'] + at(r, c)
                out += [('row %d col %d, DEL and retyped, %s' % (r, c, end), whole + bad + ['DEL'] + right + [end], whole),
                        ('row %d col %d, typed over, %s' % (r, c, end), whole + bad + right + [end], whole)]
    if not G['names'] and n > 2 and 's' not in kind:
        for r in (0, 1, n - 1):
            out.append(('row %d cleared' % r, whole + at(r, 0) + ['DEL'] + ['RIGHT', 'DEL'] * (len(kind) - 1), fill(rows[:r] + rows[r + 1:])))
            out.append(('row %d emptied with AC' % r, whole + at(r, 0) + sum((['RIGHT'] * (c > 0) + (['OK', 'AC', 'BACK', 'DEL'] if rows[r][c:c + 1] not in ([], ['']) else []) for c in range(len(kind))), []), fill(rows[:r] + rows[r + 1:])))
    if not G['names'] and all(v for row in rows for v in row) and all(len(row) == len(kind) for row in rows):
        t = (rows * G['rows'])[:G['rows']]
        full = fill(t, '')                      # Execute is lit: what is typed on is refused, with a word
        log = plain(sim(full + ['UP', '7'])[1])
        out.append(('full, and typed on', fill(t) + at(G['rows'] - 1, len(kind) - 1) + cell(kind[-1], t[-1][-1]) + ['EXE'] + ['7', 'BACK', '7', 'BACK'], fill(t)))
        out.append(('full, typed on with DOWN', fill(t) + at(G['rows'] - 1, len(kind) - 1) + cell(kind[-1], t[-1][-1]) + (['DOWN'] if kind[-1] in 'nx' else ['EXE']) + ['7', 'BACK', '7', 'BACK'], fill(t)))
        out.append(('full: said', None, 'The table is full' in log))
    if not G['names'] and 's' not in kind and 'f' not in kind and 't' not in kind and n < G['rows']:       # down the columns
        k = path(f)
        for c in range(len(kind)):
            if not any(len(row) > c and row[c] for row in rows): continue
            for r in range(n):
                if len(rows[r]) > c and rows[r][c]: k += at(r, c) + cell(kind[c], rows[r][c]) + ['DOWN']
        if not vals and not G['more']: out.append(('down the columns', k, whole))
    return out
forms = sciplay.load()
best = {}
for p in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sci_*_cases.py'))):
    m = importlib.import_module(os.path.basename(p)[:-3])
    for c in m.CASES:
        if 'AQA' not in sciplay.boards(c): continue
        t = c[3].get('table')
        if t and (m.SUBJECT, c[0]) in forms and not c[3].get('acc'):
            t = t if not isinstance(t, str) else [[x.strip() for x in r.split(',')] for r in t.split(';')]
            if len(t) > len(best.get((m.SUBJECT, c[0]), ('', []))[1]) and len(t) < forms[m.SUBJECT, c[0]]['grid']['rows'] + forms[m.SUBJECT, c[0]]['grid']['names']: best[m.SUBJECT, c[0]] = (c[1], t)
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
tables = [k for k, f in forms.items() if f['grid']]
for k in tables: check('%s > %s has a case with a table' % k, k in best or only)
def fields(k, c):                               # a form without a table: DOWN after each value, as EXE
    w = play(k[1], values(c), None, 0, subject=k[0], run=False)
    return k, 'DOWN after each value', ['DOWN' if x == 'EXE' else x for x in w], w
plainly = {}
for p in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sci_*_cases.py'))):
    m = importlib.import_module(os.path.basename(p)[:-3])
    for c in m.CASES:
        if 'AQA' not in sciplay.boards(c): continue
        v = [b.partition(' ')[0] for a, b in values(c[1])]
        f = forms.get((m.SUBJECT, c[0]))
        if f and not f['grid'] and not f['page'] and (m.SUBJECT, c[0]) not in plainly and not c[3].get('acc') and sum(bool(re.fullmatch(r'-?[\d.]+', x)) for x in v) > 1 and not any(re.match(r'[A-Z][a-z]?([A-Z0-9(]|$)', x) or re.search(r'\d[e^/*]|\(', x) for x in v): plainly[m.SUBJECT, c[0]] = c[1]
jobs = [(k, *v) for k, (vals, t) in best.items() if not only or only[0] in k[1] for v in variants(*k, vals, t)]
jobs += [fields(k, c) for k, c in plainly.items() if not only or only[0] in k[1]]
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '4'))) as ex:
    seen = {}
    want = {tuple(j[3]) for j in jobs if j[2]}
    for k, r in zip(want, ex.map(result, map(list, want))): seen[k] = r
    for (k, what, keys, _), got in zip(jobs, ex.map(lambda j: result(j[2]) if j[2] else None, jobs)):
        w = _ if keys is None else None
        if keys is None: check('%s: %s' % (k[1], what), w); continue
        w = seen[tuple(_)]
        check('%s: %s' % (k[1], what), got == w and not got[0], '-> %s / %s' % (got[2][:300].replace('\n', ' '), w[2][:300].replace('\n', ' ')))
print('passed %d of %d' % (passed, total))
