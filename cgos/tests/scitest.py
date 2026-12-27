#!/usr/bin/env python3
"""The science forms of Database (src/sci.h), replayed key by key from HOME with sciplay.py.
    tests/scitest.py [-v] [text]       (text: only the cases whose form or paper has it)
Each subject has its cases in sci_<subject>_cases.py (sci_chem_cases.py says how they are written). For every case the answers,
as shown, and the lines asked for in the working; then the same question in other units, with a 0, with a value missing and
with an impossible one: those must show a message and no number. And every form has a case, no form is left without a refusal,
HOME's search finds each form by its name under what it found before, and + off nothing of it is there. Prints 'passed N of M'.
A case with board='OCR' (or a list) is for that exam board, its names are the board's (src/sci.h, HOW TO ADD A BOARD); without: AQA. For each
board that a subject offers (boards() below) there is a case for every form it has otherwise than AQA, and AQA's cases again for the others.
    tests/scitest.py -b Chemistry       those checks alone, for a subject whose boards subject.c doesn't offer yet"""
import glob, importlib, os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sciplay
from sciplay import form, path, play, plain, sim, HOME, LET
VERB = '-v' in sys.argv
WANT = sys.argv[sys.argv.index('-b') + 1] if '-b' in sys.argv else ''
only = [a for a in sys.argv[1:] if a not in ('-v', '-b', WANT)]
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
    half = lambda s: .51 * 10 ** (int((re.search(r'(?:x10|e)([-+]?\d+)$', s) or [0, 0])[1]) - len((re.match(r'-?\d*\.?(\d*)', s))[1]))
    try: return u == w and abs(f(x) - f(y)) <= (max(abs(f(y)) * near, half(y)) if near else abs(f(y)) * 1e-9)
    except ValueError: return False
def run(subj, form, vals, table, acc=0, board='AQA'):
    if (subj, form) not in sciplay.load(board): return {}, [], 'CASE: no form %r at %s' % (form, board), []
    try: return play(form, values(vals), table, acc, subject=subj, board=board)
    except ValueError as e: return {}, [], 'CASE: %s' % e, []

def one(job):
    subj, c, board = job
    form, vals, want, more = c[:4]
    out = []
    t = more.get('table')
    got, work, err, keys = run(subj, form, vals, t, more.get('acc', 0), board)
    tag = '%s%s: %s' % (more['paper'] + ' ' if 'paper' in more else '', form if board == 'AQA' else board + ' ' + form, vals or t)
    out.append((tag, all(alike(got.get(k), v) for k, v in want.items()), '-> %s %s' % (got, err)))
    for w in more.get('work', []): out.append((tag + ' shows ' + w, any(w in l for l in work), '-> %s' % work))
    if got and not any('Check the' in w for w in more.get('work', [])): out.append((tag + ': nothing to check', not any(l.startswith(('Check the unit', 'Check the value:')) for l in work), '-> %s' % work))
    if 'unit' in more:
        g, _, e, _ = run(subj, form, more['unit'], t, 0, board)
        out.append((form + ' in other units: ' + more['unit'], all(alike(g.get(k), v, .006) for k, v in want.items()), '-> %s %s' % (g, e)))
    for kind in ('zero', 'miss', 'bad'):
        if kind not in more: continue
        m = more[kind]
        if isinstance(m, list): v, tt = vals, m
        elif '=' in m or m == '': v, tt = m, t
        else: v, tt = '; '.join('%s=0' % a if a == m else '%s=%s' % (a, b) for a, b in values(vals)), t
        g, _, e, _ = run(subj, form, v, tt, 0, board)
        out.append(('%s %s: %s %s' % (form, kind, v, tt or ''), not g and e and not e.startswith(('CASE', 'exit')), '-> %s %s' % (g, e)))
    return out

forms = sciplay.load()
jobs, every, words, terms, other_words = [], set(), [], [], {}
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sci_*_cases.py'))):
    m = importlib.import_module(os.path.basename(f)[:-3])
    jobs += [(m.SUBJECT, c, b) for c in m.CASES for b in sciplay.boards(c)]
    for b, w in getattr(m, 'BOARD_WORDS', {}).items(): other_words.setdefault((m.SUBJECT, b), {}).update(w)
    if getattr(m, 'OPTIONS', False): every.add(m.SUBJECT)
    words += [(w, n, m.SUBJECT) for w, n in getattr(m, 'WORDS', {}).items()]
    terms += [(w.strip(), n) for n, t in (x.rsplit(': ', 1) for x in getattr(m, 'TERMS', '').split('\n') if x) for w in t.split(',')]
if WANT: jobs = [j for j in jobs if j[0] == WANT and j[2] != 'AQA']
if only: jobs = [j for j in jobs if only[0] in j[1][0] or only[0] in j[1][3].get('paper', '')]

def tried(f, mine):                             # the options that cases use: {row: {option}}, and those that none does
    seen = {i: set() for i, x in enumerate(f['f']) if x['opts'] and not x['flags'] & sciplay.HIDE}      # (hidden: another board's)
    for c in mine:
        v = {}
        for a, b in values(c[1]):       # (the field that sciplay takes)
            at = [i for i, x in enumerate(f['f']) if x['name'] == a] or [i for i, x in enumerate(f['f']) if x['name'].startswith(a)]
            if not at: continue                 # (no such field here: the case itself says so)
            o = f['f'][at[0]]['opts']
            if o and b[0] == '#': b = ([w for w in o if w.startswith(b[1:])] or [o[int(b[1:]) - 1]])[0]     # (the key typed on it)
            v[at[0]] = b
        for i in seen:
            o = f['f'][i]['opts']
            seen[i].add(int(f['f'][i]['d']) if i not in v else ([q for q, w in enumerate(o) if w == v[i]] or [q for q, w in enumerate(o) if w.startswith(v[i])] or [-1])[0])
    left = [(f['f'][i]['name'], o) for i in seen for q, o in enumerate(f['f'][i]['opts']) if q not in seen[i] and o != '(choose)']
    return seen, left
def rows_of(f):                                 # what a form asks and works with; its title, topic, words, note may differ without a case
    return f['f'], f['eq'], f['grid'], f['lines']
def typed(name): return ' '.join(re.findall(r'[A-Za-z]{2,}', name.replace('D', '')))
def found(w, board, start=()):                  # the texts on the screen after a search, HOME's or (start) the subject's own
    log = sim(list(start) + ['CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in w.upper()], board, SIM_SEARCHLOG='1')[1]
    tail = re.search(r'\nSCIENCE@\d+\|(.*)', plain(log[log.rfind('\nSCIENCE'):])) if not start else None
    return [plain(t) for t in re.findall(r'TEXT \d+ \d+ (.*)', log[log.rfind('\nKEY '):])], tail.group(1).split('|') if tail else []
def at_board(ex, subj, board):
    aqa, sheet = {f['id']: f for (s, _), f in forms.items() if s == subj}, sciplay.SHEET
    mine = [f for (s, _), f in sciplay.load(board).items() if s == subj]
    has = {f['id'] for f in mine}
    tag = '%s, %s: ' % (subj, board)
    check(tag + 'its rows name fields, units, options and constants that are there', not sheet[board][subj]['bad'], '-> %s' % sheet[board][subj]['bad'])
    check(tag + 'its topics have names', all(n and len(l or n) <= 21 for n, l in sheet[board][subj]['topics']), '-> %s' % sheet[board][subj]['topics'])
    again = []
    for f in mine:
        a, name = aqa.get(f['id']), tag + f['name']
        cases = [c for s, c, b in jobs if s == subj and b == board and c[0] == f['name']]
        check(name + ': title and row fit', len(f['name']) <= 21 and len(f['list'] or f['name']) <= 18, '-> %r, %r' % (f['name'], f['list']))
        if a:
            check(name + ': another name, another short one', a['name'] == f['name'] or not a['list'] or f['list'] in ('', f['name']) or a['list'] != f['list'], '-> %r %r' % (f['name'], f['list']))
            n = [[len(x['opts'] or '') for x in q['f']] for q in (a, f)]
            check(name + ': as many choices as AQA, or each one tried', n[0] == n[1] or cases and not tried(f, cases)[1], '-> %s, not tried %s' % (n, tried(f, cases)[1]))
        if f['page'] or cases: continue
        same = a and rows_of(a) == rows_of(f)
        check(name + ' has a case, or is as AQA has it', same)
        if same: again += [(f, a, c) for s, c, b in jobs_aqa if s == subj and c[0] == a['name']]
    # a form that is AQA's row for row answers as there: if a constant or a line of its calc is the board's own, it needs a case
    def twice(x):
        f, a, c = x
        t, acc = c[3].get('table'), c[3].get('acc', 0)
        old = play(a['name'], values(c[1]), t, acc, subject=subj)[:3]
        return x, old, play(f['name'], values(c[1]), t, acc, subject=subj, board=board)[:3]
    for (f, a, c), old, new in ex.map(twice, again): check('%s%s: as at AQA, or a case of its own: %s' % (tag, f['name'], c[1] or c[3].get('table')), old == new, '-> %s / %s' % (new, old))
    for f, p in zip(mine, ex.map(lambda f: sim(path(f), board), mine)):
        last = plain(p[1][p[1].rfind('\nKEY '):])
        check(tag + f['name'] + ' opens', p[0].returncode == 0 and f['name'] in last, '-> %s' % last[:200])
    fit = [l for l in sim(['EXE'], board, SIM_FITALL='1')[1].split('\n') if l.startswith('FIT row')]
    check(tag + 'no name is cut in a list', not fit, '-> %s' % fit)
    # found by the board's names; what the board hasn't got is in no search
    home = sciplay.HOME[subj]
    for f, (_, tail), (own, _) in zip(mine, ex.map(lambda f: found(typed(f['name']), board), mine), ex.map(lambda f: found(typed(f['name']), board, home), mine)):
        check('%ssearch %r' % (tag, typed(f['name'])), any(r.startswith(f['name']) for r in tail), '-> %s' % tail)
        check('%sits own search %r' % (tag, typed(f['name'])), any(r.startswith((f['name'], f['list'] or f['name'])) for r in own), '-> %s' % own)
    names = {f['name'] for f in sciplay.load(board).values()}
    gone = [(a, board, 'not at ' + board) for i, a in aqa.items() if i not in has and a['name'] not in names]
    gone += [(f, 'AQA', 'not at AQA') for f in mine if f['id'] not in aqa and f['name'] not in {n for _, n in forms}]
    for start in ([], home):
        for (a, b, why), (own, tail) in zip(gone, ex.map(lambda g: found(typed(g[0]['name']), g[1], start), gone)):
            check('%s%s: %r is not found%s' % (tag, why, a['name'], ' in the subject' if start else ''), not any(r.startswith(a['name'] + '  ') and (start or r.endswith(tuple(HOME))) or start and r == a['name'] for r in own + tail), '-> %s' % (own + tail))
    w = other_words.get((subj, board), {})
    for (w, n), (_, tail) in zip(w.items(), ex.map(lambda w: found(w, board), w)): check('%ssearch %r finds %s' % (tag, w, n), any(r.startswith(n) for r in tail), '-> %s' % tail)

jobs_aqa = [(m.SUBJECT, c, 'AQA') for m in [importlib.import_module(os.path.basename(f)[:-3]) for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sci_*_cases.py')))] for c in m.CASES if 'AQA' in sciplay.boards(c)]
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '4'))) as ex:
    for r in ex.map(one, jobs):
        for a in r: check(*a)
    if not only:
        for b in ('Edexcel', 'OCR'):
            offered = re.findall(r'\nSCIS\t(.*?)\t\d+\t(.*)', sim(sciplay.HOME['Chemistry'], b, SIM_NEWBOARDS='0', SIM_SCIDUMP='1')[1])
            for s, now in offered:
                if s == WANT or not WANT and now == b: at_board(ex, s, b)
    if WANT: print('passed %d of %d' % (passed, total)); sys.exit()
    if not only:
        for (s, n), f in forms.items():
            mine = [c for q, c, b in jobs if q == s and c[0] == n and b == 'AQA']
            if f['page']: continue
            check('%s > %s has a case' % (s, n), mine)
            if f['grid'] or any(not x['opts'] for x in f['f']): check('%s > %s has a refusal' % (s, n), any(k in c[3] for c in mine for k in ('zero', 'miss', 'bad')))
            if s not in every: continue
            seen, left = tried(f, mine)
            if seen: check('%s > %s: every option tried' % (s, n), not left, '-> %s' % left)
        # the search: a form's name's words find it; nothing it found before moves
        def search(f, w=None, s=None):        # (GCSE Maths' forms: found with Exam Board: GCSE only)
            w = w or ' '.join(re.findall(r'[A-Za-z]{2,}', f['name'].replace('D', '')))
            k = ['CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in w.upper()]
            log = sim(k, SIM_SEARCHLOG='1', SIM_BOARD='2' if (s or f and f['subject']) == 'GCSE Maths' else '0')[1]
            last = log[log.rfind('\nKEY '):]
            rows = [plain(m.group(3)) for m in re.finditer(r'TEXT (\d+) (\d+) (.*)', last) if m.group(1) in ('44', '67')]
            tail = re.search(r'\nSCIENCE@\d+\|(.*)', plain(log[log.rfind('\nSCIENCE'):]))
            return f, w, rows, tail.group(1).split('|') if tail else []
        for f, w, rows, tail in ex.map(search, list(forms.values())):
            check('search %r: %s' % (w, f['name']), any(r.startswith(f['name']) for r in tail), '-> %s' % tail)
            at = [i for i, r in enumerate(rows) if r in tail or any(q.split('  ')[0] == r for q in tail)]
            if f['subject'] == 'GCSE Maths':      # (that board's own forms are over the other rows: catalog.c home_sci)
                rows = [r for r in rows if not r.startswith('Search: ')]
                check('search %r: GCSE Maths first' % w, any(rows[0] in (q, q.replace('  GCSE Maths', '  GCSE'), q.split('  ')[0]) for q in tail), '-> %s' % rows)
                continue
            check('search %r: the sciences together' % w, at == list(range(at[0], at[-1] + 1)) if at else True, '-> %s' % rows)
        for (w, n, _), (_, _, _, tail) in zip(words, ex.map(lambda x: search(None, x[0], x[2]), words)):
            check('search %r finds %s' % (w, n), any(r.startswith(n) for r in tail), '-> %s' % tail)
        for (w, n), (_, _, _, tail) in zip(terms, ex.map(lambda x: search(None, x[0]), terms)):
            check('search %r: %s in the first three' % (w, n), any(r.startswith(n) for r in tail[:3]), '-> %s' % tail[:4])
        # where the first science row is, with AQA and with Edexcel: in the first five, or right under maths rows that have every word (SCIWHOLE), or
        # under those that Edexcel's own table puts first.
        # Too low? Put the term's words side by side in its form's key words. (P VALUE: the sciences' search leaves single letters out)
        def place(x):
            log = sim(['CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in x[0].upper()], SIM_SEARCHLOG='1', SIM_BOARD=x[1])[1]
            m = re.findall(r'\nSCIWHOLE (\d+) (\d+)\nSCIENCE@(\d+)\|', log)
            return x, [int(n) for n in m[-1]] if m else [0, 0, 999]
        for (w, b), (whole, edx, at) in ex.map(place, [(w, b) for b in '01' for w in sorted({w for w in [w for w, _ in terms] + [w for w, _, s in words if s != 'GCSE Maths']}) if re.fullmatch('[A-Za-z ]+', w) and w != 'p value']):
            check('search %r with %s: the sciences in sight' % (w, ('AQA', 'Edexcel')[int(b)]), at < 5 or at <= max(whole + 1, edx), '-> under %d rows; with every word %d, Edexcel\'s %d' % (at, whole, edx))
        a, b = (sim(['SQRT'] + ['DOWN'] * n, SIM_VANILLA='1')[0].stdout for n in (0, 2))
        f = forms[('Chemistry', 'Kc')]
        for k in (path(f)[:5], path(f)[:-1], path(f), path(f) + ['DOWN', '2', 'EXE']):
            check('HOME and its icon again: where it was (%d keys)' % len(k), sim(k)[0].stdout == sim(k + ['HOME', 'OK'])[0].stdout)
        # a digit that names no choice, a point, a digit on a Side: said, or done; never ignored
        for n, down, k, ok in (('Rate Equation', 3, '5', True), ('Rate Equation', 3, 'DOT', True), ('Rate Equation', 3, '2', False), ('Titration', 3, '3', True), ('Titration', 3, '2', False), ('EMF, Internal R', 0, '2', True), ('Springs: Hooke\'s Law', 0, '3', True), ('Uniform Field', 0, '1', True), ('Rate Equation', 9, '9', True)):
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
        # the sciences not installed (V200CORE: a file of their own; SIM_NOPART): no search and no menu has them, and nothing else changes
        look = lambda k, **e: [plain(m) for m in (lambda s: re.findall(r'TEXT 44 \d+ (.*)', s[s.rfind('\nKEY '):]))(sim(k, **e)[1])]
        word = lambda w: ['CATALOG'] + [LET[c] for c in w]
        off = dict(SIM_NOPART='bio,chem,phys')
        with_, without = look(word('TITRATION')), look(word('TITRATION'), **off)
        check('not installed: the search has none of their forms', len(with_) > 1 and not any('Chemistry' in r or 'Biology' in r or 'Physics' in r for r in without), '-> %s' % without)
        check('not installed: the maths is found as before', look(word('NORMAL'), **off) == look(word('NORMAL')))
        rows = lambda **e: [plain(m) for m in re.findall(r'TEXT \d+ \d+ (.*)', sim(['UP'], **e)[1])]
        check('not installed: HOME has no icon for them', any('Physics' in r for r in rows()) and not any(s in r for r in rows(**off) for s in ('Chemistry', 'Biology', 'Physics')), '-> %s' % rows(**off))
        check('not installed: its other rows open as before', sim(['SQRT', 'OK'], **off)[0].stdout == sim(['SQRT', 'OK'])[0].stdout)
        for w in ('KC', 'WORK FUNCTION'):
            r = look(word(w.replace(' ', '')) if ' ' not in w else ['CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in w], **off)
            check('not installed: %s finds none of them' % w, not any(s in x for x in r for s in ('Chemistry', 'Biology', 'Physics')), '-> %s' % r)
        side = path(form('Hess: Formation Data')) + ['LEFT']
        check('Hess: 2 typed on Side is Product', sim(side + ['2'])[0].stdout == sim(side + ['OK'])[0].stdout)
        check('+ off: Database has its two rows only', a == b and len(a) > 1000)
        # what a number was taken as, when it could be the wrong kind: above the first answer, with no scroll
        for n, v, w, q in (('Hardy-Weinberg', 'Dominant=36', 'taken as: dominant', 'Recessive feature'), ('Genetic Cross', 'Second gene=yes', 'neither gene hides', 'Phenotype ratio'), ('Allele Frequencies', 'Number with AA=50; Number with Aa=10; Number with aa=40', 'The counts', 'Allele A'), ('Cardiac Output', 'Time of one beat=800', 'Check the unit', 'Heart rate')):
            log = plain(sim(sciplay.play(n, values(v), run=False) + ['NEXTTAB'])[1])
            at = [(int(m.group(2)), m.group(3)) for m in re.finditer(r'TEXT (\d+) (\d+) (.*)', log[log.rfind('\nKEY '):]) if m.group(1) != '900']
            y = [min([k for k, t in at if x in t] or [999]) for x in (w, q)]
            check('%s: %r above the answers' % (n, w), y[0] < y[1] < 999, '-> %s %s' % (y, at))
        # OK on an empty row for a formula or a number: the next key says which, as when it is typed at once
        pic = lambda k: sim(k)[0].stdout
        mrs = [i for i, x in enumerate(form('Moles')['f']) if x['flags'] & sciplay.MR][0]
        row = path(form('Moles')) + ['DOWN'] * mrs
        for w, k in (('H2O', sciplay.formula('H2O')), ('(NH4)2SO4', sciplay.formula('(NH4)2SO4')), ('18.0', sciplay.num('18.0')), ('2x18', sciplay.num('2*18')), ('a square root', ['SHIFT', 'SQUARE', '9'])):
            check('Moles: %s typed after OK' % w, pic(row + ['OK'] + k + ['EXE']) == pic(row + k + ['EXE']) != pic(row + ['EXE']))
        for k in (['EXE'], ['OK'], ['BACK']): check('Moles: OK, then %s, on an empty row' % k[0], pic(row + ['OK'] + k) == pic(row + (['DOWN'] if k != ['BACK'] else [])))
        # + and - after a formula in a table are its charge
        half = path(form('Cell from Half-Cells'))
        for w, k in (('Fe^3+', 'Fe3+'), ('Fe^2+', 'Fe2+'), ('Ag^+', 'Ag+'), ('O^2-', 'O2-'), ('SO4^2-', 'SO42-'), ('Cr2O7^2-', 'Cr2O72-'), ('MnO4^-', 'MnO4-'), ('I3^-', 'I3-'), ('Cl^-', 'Cl-'), ('NH4^+', 'NH4+')):
            check('%s typed as %s' % (w, k), pic(half + sciplay.formula(k) + ['EXE']) == pic(half + sciplay.formula(w) + ['EXE']))
        # a wrong number in the table put right: the answer is the right one's alone
        tb = lambda n: [['1', '', '12.0'], [n, '', '26.0'], ['1', '', '90.0']]
        kp = [sciplay.play('Kp', values('The table=partial'), tb(n), 0, subject='Chemistry', run=False) for n in ('1/2', '0.37')]
        fix = kp[1] + ['NEXTTAB', 'OK'] + ['UP'] * 4 + ['LEFT', 'LEFT', 'DEL', '1', 'DIV', '2', 'EXE', 'NEXTTAB']
        r = [plain(x[x.rfind('\nKEY '):]) for x in (sim(kp[0] + ['NEXTTAB'])[1], sim(fix)[1])]
        check('Kp: 0.37 put right to 1/2', 'Kp = 1.47 kPa-1/2' in r[0] and 'Kp = 1.47 kPa-1/2' in r[1], '-> %s' % r[1][:600])
        # the tables, and every form's picture in Light and OLED has nothing past the screen's edge (sim's own clip test is v103themetest's)
        for (s, n), f in forms.items():
            if not f['page']: continue
            p, log = sim(sciplay.path(f))
            last = plain(log[log.rfind('\nKEY '):])
            check('%s > %s opens' % (s, n), p.returncode == 0 and len(re.findall(r'TEXT ', last)) > 5)
print('passed %d of %d' % (passed, total))
