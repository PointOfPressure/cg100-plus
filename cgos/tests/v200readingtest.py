#!/usr/bin/env python3
"""V200READING: big letters in every subject's lists, and pages whose title goes with the text. docs/reports/REPORT-v200reading.md
    tests/v200readingtest.py [-v] [part ...]
1. lists   every list of topics, of forms and of Formulae's pages, with Menu Numbers off and on, in the OS's six languages: each row has the maths
           font (its place, and capitals 15 px high), as Casio's lists; no name ends in dots, comes near its arrow or is cut; a name longer than
           any of ours has two small lines and its neighbours stay as they are; in Full Screen and in a dark theme too
2. found   a shorter name in a list: HOME's search finds its form by that name, as by the whole one
3. read    pages that are read: the title at the top; DOWN takes it away and nothing else, the text has its rows; UP brings the very first
           screen back; no line stands cut at the top; PGDOWN's first line is the last whole one before it, PGUP the way back; the scroll bar
           reaches the end with the text; the end stays the end
4. stays   where the title is needed: forms, a table with a fixed heading, one wider than the screen; the text lists of Casio's own
5. place   HOME and back: the page is where it was
Prints 'passed N of M'."""
import scratch
import io, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM, VERB = os.path.abspath(os.environ.get('CG_SIM', '../sim/build/sim')), '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['lists', 'found', 'read', 'stays', 'place']
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8')))
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:400]))
def sim(app, keys, **e):
    """the last screen, and the texts drawn on it: [(x, y, text)]"""
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=dict(env, SIM_APP=app, SIM_TEXTLOG='1', **{k: str(v) for k, v in e.items()}))
    if p.returncode: return np.zeros((216, 384, 3), int), []
    log = p.stderr.decode('latin-1')
    im = np.array(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int)
    return im, [(int(a), int(b), t) for a, b, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', log[log.rfind('\nKEY '):], re.M) if int(a) < 900]
def par(jobs):
    """[(name, f)]: f() is (it, why)"""
    for (name, _), r in zip(jobs, pool.map(lambda j: j[1](), jobs)): check(name, *r)
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
Q = lambda words: 'HOME CATALOG ' + ' '.join(LET[c] for c in words)         # HOME's search
def ink(a, x0, y0, x1, y1):
    """where a box has another colour than its left upper corner (a row's own ground)"""
    b = a[y0:y1, x0:x1]
    return (np.abs(b - a[y0 + 1, x0]).sum(2) > 150)

# the subjects: how to get there, how many topics
SUBJ = {'biology': ('biology', 'DOWN UP', {}, 10), 'chemistry': ('chemistry', 'DOWN UP', {}, 8), 'physics': ('physics', 'DOWN UP', {}, 17),
        'gcse': ('gcse', 'DOWN UP', dict(SIM_SUBJ='maths,gcse'), 17), 'computing': ('computing', 'DOWN UP', {}, 8),
        'discrete': ('os', '0 ' + ' '.join(LET[c] for c in 'DISCRETE DECISION') + ' OK DOWN UP', {}, 7)}
FORMULAE = 'HOME SQRT DOWN DOWN DOWN EXE'
def rows_of(t, x): return [(y, s) for a, y, s in t if a == x and y >= 48]
def list_ok(app, keys, n, env, nums, w=384, h=216):
    """a list, screen after screen: what is wrong, and the names seen"""
    x, seen, bad = 36 if nums else 18, [], []
    for page in range(9):
        im, t = sim(app, keys + (' UP' * (7 * page - 6) if page else ''),       # (UP from the first row: the last)
                     **dict(env, **(dict(SIM_MENUNUM=1) if nums else {})))
        r = rows_of(t, x)
        title = [s for a, y, s in t if (a, y) == (0, 24)]
        if not title: bad.append('no title')
        for y, s in r:
            if (y - 48) % 24 or s.endswith('..'): bad.append((s, y, 'not a big row')); continue
            if y + 24 > h: continue                     # (a row cut by the screen's end)
            g = ink(im, x - 1 if nums else 2, y, w - 8, y + 24)
            c = np.nonzero(g[:, 366 - (x - 1 if nums else 2) + w - 384:].any(0))[0]
            if len(c) < 3: bad.append((s, 'no arrow'))
            first = g[:, (1 if nums else 16):(19 if nums else 34)]
            tall = np.nonzero(first.any(1))[0]
            if s[0].isupper() and (len(tall) == 0 or tall[-1] - tall[0] < 13): bad.append((s, 'small', len(tall)))
            gap = g[:, 358 - (x - 1 if nums else 2) + w - 384:366 - (x - 1 if nums else 2) + w - 384].any(0)
            free = 0
            for b in gap[::-1]:
                if b: break
                free += 1
            if free < 5: bad.append((s, 'at its arrow', free))
        seen += [s for _, s in r if s not in seen]
        if page == 0: head = r
        elif head and r and head[0][1] in [s for _, s in r]: break
    if not seen: bad.append('no big row at all')
    if n and len(seen) != n: bad.append('%d rows, not %d' % (len(seen), n))
    return not bad, bad or seen

if 'lists' in PARTS:
    J = []
    for name, (app, open_, env, n) in SUBJ.items():
        for nums in (0, 1):
            for lang in ('en', 'fr', 'es', 'pt', 'it', 'nl'):
                e = dict(env, SIM_LANG=lang) if lang != 'en' else env
                what = '%s, numbers %s, %s' % (name, 'on' if nums else 'off', lang)
                J.append(('lists: %s: the topics' % what, lambda app=app, o=open_, e=e, n=n, nums=nums: list_ok(app, o, n, e, nums)))
                J += [('lists: %s: topic %d' % (what, g + 1), lambda app=app, o=open_, e=e, g=g, nums=nums: list_ok(app, o + ' DOWN' * g + ' EXE DOWN UP', 0, e, nums)) for g in range(n)]
    for board in (0, 1):
        for nums in (0, 1):
            for lang in ('en', 'fr', 'es', 'pt', 'it', 'nl'):
                e = dict(SIM_BOARD=board) if board else {}
                if lang != 'en': e['SIM_LANG'] = lang
                J.append(('lists: Formulae, board %d, numbers %d, %s' % (board, nums, lang), lambda e=e, nums=nums, board=board: list_ok('os', FORMULAE, 7 if board else 5, e, nums)))
                if board: J += [('lists: Formulae row %d, numbers %d, %s' % (r, nums, lang), lambda e=e, nums=nums, r=r, n=n: list_ok('os', FORMULAE + ' DOWN' * r + ' EXE DOWN UP', n, e, nums)) for r, n in ((5, 4), (6, 2))]
    for app in ('biology', 'physics'):
        J.append(('lists: %s, Femboy Dark' % app, lambda app=app: list_ok(app, 'DOWN UP', SUBJ[app][3], dict(SIM_THEME='Femboy Dark'), 0)))
    par(J)
    LONG = 'Gravitational and Electric Fields, Potential'
    for nums in (0, 1):
        e = dict(SIM_MENUNUM=1) if nums else {}
        x = 36 if nums else 18
        a, ta = sim('biology', 'DOWN', **e)
        b, tb = sim('biology', 'DOWN', SIM_LONGNAME=LONG, **e)
        r = ink(b, x - 1, 72, 360, 96).any(1)
        two = ''.join('#' if v else '.' for v in r).strip('.').split('.')
        check('lists: a name longer than any: two lines in its row, numbers %d' % nums, len([s for s in two if s]) >= 2 and ink(b, x - 1, 72, 360, 96).any(0).nonzero()[0][-1] < 340 - x, two)
        check('lists: ... its neighbours as they were, numbers %d' % nums, (a[24:72, :378] == b[24:72, :378]).all() and (a[96:, :378] == b[96:, :378]).all())

if 'found' in PARTS:
    ALSO = {'Salesperson (TSP)': 'Travelling Salesperson', 'Binary, Hex': 'Binary, Denary, Hex'}          # (search's names, where they are not the title)
    letters = lambda s: re.sub('[^A-Za-z]', '', s).lower()
    def names(app, o, env, g, nums):
        """a topic's rows, and the title of the form behind each"""
        ok, l = list_ok(app, o + ' DOWN' * g + ' EXE DOWN UP', 0, env, nums)
        env = dict(env, SIM_MENUNUM=1) if nums else env
        out = []
        for i in range(len(l)):
            at = o + ' DOWN' * g + ' EXE DOWN UP' + ' DOWN' * i
            s = rows_of(sim(app, at, **env)[1], 36 if nums else 18)[min(i, 6)][1]
            _, t = sim(app, at + ' EXE', **env)
            out.append((s, next((s for x, y, s in t if y == 24 and x < 5), '')))
        return out
    L = [(n, app, o, env, g, nums) for n, (app, o, env, k) in SUBJ.items() for g in range(k) for nums in (0, 1)]
    J, forms = {}, 0
    for (n, app, o, env, g, nums), r in zip(L, pool.map(lambda a: names(*a[1:]), L)):
        for short, full in r:
            forms += 1
            if short != full: J[short, full] = (n, env)
    def found(short, full, env):
        w = ' '.join(x for x in re.sub("[^A-Z]+", ' ', short.replace("'", '').upper()).split() if len(x) > 2 and x not in ('FROM', 'OTHER', 'OVER', 'AND', 'TWO'))
        for k in range(30) if w else ():         # (a key draws the rows it changes)
            _, t = sim('os', Q(w) + ' DOWN' * k, **env)
            if any(letters(n)[:14] in letters(s) for _, _, s in t for n in (full, short, ALSO.get(short, full)) if not s.startswith('Search:')): return True, k
        if not w: return True, 'only letters'
        return False, (w, full, [s for _, _, s in t][:12])
    check('found: every form was opened', forms > 800, forms)
    par([('found: %s: "%s" finds %s' % (n, a, b), lambda a=a, b=b, e=e: found(a, b, e)) for (a, b), (n, e) in J.items()])

# pages that are read: app, keys, whether the title is in the maths font at 0, 24, the end of the text's rows
READ = {
    'Computer Science, facts': ('computing', 'DOWN UP PGDOWN PGDOWN EXE EXE', {}, 216), 'Computer Science, a result': ('computing', 'DOWN DOWN EXE EXE TOOLS EXE UP EXE', {}, 216),
    'Chemistry, a table': ('chemistry', 'DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE DOWN DOWN DOWN DOWN EXE', {}, 216),
    'Formulae, booklet': ('os', FORMULAE + ' EXE', {}, 216), 'Formulae, must know': ('os', FORMULAE + ' DOWN EXE', {}, 216), 'Formulae, GCSE': ('os', FORMULAE + ' DOWN DOWN EXE', {}, 216),
    'Formulae, Edexcel': ('os', FORMULAE + ' EXE', dict(SIM_BOARD=1), 216), 'Large Data Set': ('os', FORMULAE + ' PGDOWN EXE EXE', dict(SIM_BOARD=1), 216),
    'Statistics in Words': ('os', FORMULAE + ' PGDOWN EXE DOWN EXE', dict(SIM_BOARD=1), 216),
    'Working': ('calc', 'XTT POW 4 RIGHT MINUS 5 XTT SQUARE PLUS 4 SHIFT LPAR 0 EXE TOOLS OK', {}, 216),
    'Chemistry, Notes': ('chemistry', 'DOWN UP DOWN DOWN DOWN DOWN DOWN DOWN EXE DOWN EXE TOOLS DOWN EXE', {}, 216),
    'GCSE, Notes': ('gcse', 'DOWN UP EXE EXE TOOLS DOWN EXE', dict(SIM_SUBJ='maths,gcse'), 216),
    'Discrete, a result': ('os', '0 ' + ' '.join(LET[c] for c in 'TRAVELLING SALESPERSON') + ' OK EXE 2 OK 3 3 EXE 5 EXE 4 EXE DOWN DOWN DOWN DOWN EXE', {}, 216),
}
SEL = ('Formulae', 'Large', 'Statistics in')          # (V210SHEETS: the notes page draws them: their name is in the status bar and stays, a link is lit)
if 'read' in PARTS:
    def go(name, more, **e):
        app, k, env, end = READ[name]
        return sim(app, k + ' ' + more, **dict(env, **e))
    def title(t): return [s for x, y, s in t if y in (24, 25) and x in (0, 4)]
    def body(t, y0): return [(x, y, s) for x, y, s in t if y >= y0]
    J = []
    for name, (app, keys, env, end) in READ.items():
        sel = name.startswith(SEL)
        bar_title = {'Working': 'Working', 'Formulae, booklet': 'A-level: Booklet', 'Formulae, must know': 'A-level: Must Know', 'Formulae, GCSE': 'GCSE: Formulae',
                     'Formulae, Edexcel': 'Edexcel: Booklet'}.get(name, name if sel else None)            # (V210WORKING: the page has its name in the status bar, its text begins under it at once)
        def top(name=name, bar_title=bar_title):
            a, t = go(name, '')
            if bar_title: return any(s == bar_title and y < 23 for x, y, s in t) and not title(t) and min(y for x, y, s in t if y > 23 and x < 900) < 50, t[:4]
            first = np.nonzero((np.abs(a[45:120, 2:370] - a[45, 2]).sum(2) > 150).any(1))[0]        # (the text's first row of pixels)
            return bool(title(t)) and len(first) and first[0] < 40, (title(t), first[:1])
        def down(name=name, end=end):
            """one DOWN: the text moved up into the title's rows, the whole of it by one number"""
            a, _ = go(name, ''); b, _ = go(name, 'DOWN')
            fit = [d for d in range(16, 60) if np.abs(a[24 + d + 24:end - 30, :376] - b[48:end - 30 - d, :376]).sum() == 0]
            return len(fit) >= 1, 'no shift fits' if not fit else fit
        def back(name=name):
            a, _ = go(name, ''); b, _ = go(name, 'DOWN DOWN DOWN UP UP UP'); c, _ = go(name, 'PGDOWN PGDOWN PGDOWN PGUP PGUP PGUP PGUP PGUP PGUP')
            return (a == b).all() and (a == c).all(), ((a == b).all(), (a == c).all())
        def last(name=name):
            a, ta = go(name, 'PGDOWN ' * 40); b, _ = go(name, 'PGDOWN ' * 40 + 'DOWN DOWN'); c, _ = go(name, 'DOWN ' * 200)
            return (a == b).all() and (a == c).all(), 'the end moves'
        def bar(name=name, end=end):
            """its foot is at the page's end when the text's is, its head at the top when the title is there"""
            a, _ = go(name, ''); b, _ = go(name, 'PGDOWN ' * 40)
            h = np.nonzero(a[24:end, 382].sum(1) == 0)[0]; f = np.nonzero(b[24:end, 382].sum(1) == 0)[0]
            return len(h) and len(f) and h[0] <= 2 and f[-1] >= end - 24 - 5 and f[0] > h[0], (h[:1], h[-1:], f[:1], f[-1:])
        def whole(name=name, end=end, sel=sel):
            """at rest nothing is cut at the top: a clear row of pixels between the status bar and the text, or a line that begins there"""
            bad = []
            for n in range(1, 9):
                a, t = go(name, 'DOWN ' * n)
                ys = [y for x, y, s in t if y > 0 and y < 24 - sel and s.strip() and x < 370 and y > 5]
                if ys: bad.append((n, ys))
            return not bad, bad
        J += [('read: %s: opens with its title over it' % name, top), ('read: %s: UP and PGUP bring the first screen back' % name, back),
              ('read: %s: nothing is drawn over the top edge' % name, whole), ('read: %s: the scroll bar from end to end' % name, bar)]
        if not sel: J += [('read: %s: DOWN takes the title away' % name, down), ('read: %s: the end stays' % name, last)]
        def gone(name=name, sel=sel, bar_title=bar_title):
            n = 12 if sel else 1
            a, t = go(name, 'DOWN ' * n); b, t0 = go(name, '')
            if sel: return any(s == bar_title and y < 23 for x, y, s in t) and not title(t), t[:4]        # (it stays, above the page)
            return title(t0)[:1] != title(t)[:1] or not title(t), title(t)
        J.append(('read: %s: further down no title' % name, gone))
    def page(name, end, h):
        """PGDOWN: the last whole line is the first one now; PGUP the other way"""
        bad = []
        a, ta = go(name, '')
        for n in range(1, 4):
            b, tb = go(name, 'PGDOWN ' * n)
            la = sorted({y for x, y, s in ta if y > 24}); lb = sorted({y for x, y, s in tb if y >= 24})
            whole_ = [y for y in la if y - 2 + h <= end]
            fa = [s for x, y, s in ta if y == whole_[-1]]; fb = [s for x, y, s in tb if y == lb[0]]
            c, _ = go(name, 'PGDOWN ' * 40)
            if (b == c).all(): break
            if fa != fb: bad.append((n, fa, fb))
            ta = tb
        return not bad, bad
    J.append(('read: Chemistry, a table: a page less a line', lambda: page('Chemistry, a table', 216, 22)))
    for e, what in ((dict(SIM_FULL=1), 'Full Screen'), (dict(SIM_THEME='Femboy Dark'), 'Femboy Dark')):
        for name in ('Computer Science, facts', 'Formulae, booklet', 'Working', 'Computer Science, a result'):
            def both(name=name, e=e):
                a, _ = go(name, '', **e); b, _ = go(name, 'DOWN DOWN UP UP', **e); c, t = go(name, 'DOWN ' * 9, **e)
                return a.shape == b.shape and (a == b).all() and (a != c).any(), 'differs'
            J.append(('read: %s, %s: away and back' % (name, what), both))
    par(J)

if 'stays' in PARTS:
    def name(t): return [s for x, y, s in dict.fromkeys(t) if (y in (24, 25) and x in (0, 4)) or (y == 3 and s in ('Binomial Cumulative', 'Random Numbers'))]       # (V210SHEETS: the tables' names are in the status bar)
    def keeps(app, keys, n, **e):
        out = []
        for k in ('DOWN ' * n, 'DOWN ' * (n + 1)):
            _, t = sim(app, keys + ' ' + k, **e)
            out.append(name(t))
        _, t = sim(app, keys, **e)
        return bool(out[0]) and out[0] == out[1] == name(t), out
    par([('stays: %s' % n, lambda a=a, k=k, d=d, e=e: keeps(a, k, d, **e)) for n, a, k, d, e in (
        # V210FORMALL: a form's answers are rows, as the form's own: its name stays over them
        ('an answer (Circle: 3 Points)', 'equation', 'DOWN DOWN DOWN DOWN DOWN OK OK 1 EXE 2 EXE 3 EXE 4 EXE 7 EXE 5 EXE OK', 9, {}),
        ('an answer (Newton-Raphson)', 'equation', 'DOWN DOWN DOWN DOWN DOWN DOWN OK DOWN OK XTT SQUARE MINUS 5 EXE DOWN 2 EXE 9 EXE OK', 9, {}),
        ('an answer (Stationary Points)', 'os', 'HOME 0 OK XTT POW 3 RIGHT MINUS 3 XTT EXE DOWN DOWN OK', 9, {}),
        ('an answer (By Parts)', 'os', 'HOME 0 DOWN DOWN DOWN DOWN DOWN DOWN DOWN OK XTT SQUARE EXP XTT EXE DOWN DOWN DOWN OK', 9, {}),
        ('an answer (Chemistry, a result)', 'chemistry', 'DOWN UP EXE EXE 2 EXE 4 0 EXE NEXTTAB', 9, {}),
        ('a form (Moles)', 'chemistry', 'DOWN UP EXE EXE', 5, {}), ('a form (Computer Science)', 'computing', 'DOWN DOWN EXE EXE TOOLS EXE', 5, {}),
        ('Physical Constants', 'os', 'HOME SQRT DOWN EXE EXE', 9, {}), ('Binomial tables', 'os', FORMULAE + ' DOWN DOWN DOWN DOWN DOWN EXE EXE RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT', 4, dict(SIM_BOARD=1)),
        ('Random Numbers', 'os', FORMULAE + ' DOWN DOWN DOWN DOWN DOWN EXE DOWN DOWN DOWN EXE', 6, dict(SIM_BOARD=1)),
        ('the topics of Physics', 'physics', 'DOWN UP', 12, {}),
        ('a table wider than the screen (Sort a List)', 'computing', 'DOWN UP DOWN DOWN DOWN EXE DOWN UP EXE TOOLS EXE UP EXE', 3, dict(SIM_TEXTSIZE=2)),
        ('another (Game as Linear Prog.)', *SUBJ['discrete'][:1], SUBJ['discrete'][1] + ' DOWN DOWN DOWN DOWN EXE DOWN UP DOWN EXE TOOLS EXE UP EXE', 3, {}))])

if 'place' in PARTS:
    def again(app, keys, more, back, **e):
        a, _ = sim(app, keys + ' ' + more, **e); b, _ = sim(app, keys + ' ' + more + ' ' + back, **e)
        return (a == b).all() and a.any(), 'another place'
    par([('place: Formulae, HOME and Database again', lambda: again('os', FORMULAE + ' EXE', 'DOWN ' * 12, 'HOME SQRT')),
         ('place: Formulae, a row opened and BACK', lambda: again('os', FORMULAE + ' EXE', 'DOWN ' * 6, 'EXE BACK')),
         ('place: a list, a form and BACK', lambda: again('physics', 'DOWN UP', 'DOWN ' * 12, 'EXE BACK')),
         ('place: Computer Science\'s list, a tool and BACK', lambda: again('computing', 'DOWN UP DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE', 'DOWN ' * 9, 'EXE BACK'))])
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
