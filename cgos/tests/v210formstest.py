#!/usr/bin/env python3
"""v210formstest: every form of every engine through src/formio.h (docs/FORMS.md), REPORT-v210forms.md.
    tests/v210formstest.py [-v] [--only sci,...] [--sim PATH] [--log FILE]
A form filled in through the interface has to give what the same values typed on its screen give: the same answers, the same lines of
Working, the same words when it refuses. sci: every case of the subjects' tests (sci_*_cases.py) at its exam board, and what each of them does with a 0, a
value missing and an impossible one, typed key by key from HOME (sciplay.py) and through the interface.
others: every form of the other three engines (v210forms_cases.py) with the same values in its own screen: that screen's result, read as it
is shown, against the one a new form gives, the words of a refusal against those drawn, and the student's values after it as before.
usual: values in the usual range for the 60 maths types (x_usual.c), from many seeds: each is solved, and some are compared with the screen.
--log FILE: only reads what FORMIO_LOG=FILE (sim/forms.inc) wrote while other suites ran: every form they filled in with keys is compared the
same way (FORMIO_LOG=$PWD/out/forms.txt tests/run.sh imp2test lettertest formtest; tests/v210formstest.py --log out/forms.txt).
Prints 'passed N of M'."""
import glob, importlib, math, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
A = sys.argv[1:]
V = '-v' in A
if '--sim' in A: os.environ['COST_SIM'] = os.path.abspath(A[A.index('--sim') + 1])
os.environ.pop('FORMIO_LOG', None)          # (set for a whole run of suites: not for this one's own)
import scratch, sciplay
from sciplay import plain
SIM = sciplay.SIM
ONLY = A[A.index('--only') + 1].split(',') if '--only' in A else None
JOBS = int(os.environ.get('SIM_JOBS', '4'))
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print(('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else why))[:900])

esc = lambda s: s.replace('\n', '\\n').replace('\t', '\\t')
def forms(script, **env):
    """the lines that sim/forms.inc prints for a script (a list of tuples)"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='forms', **env)
    text = '\n'.join('\t'.join(esc(str(w)) for w in l) for l in script) + '\n'
    p = subprocess.run([SIM], input=text.encode('latin-1'), capture_output=True, timeout=600, env=e, cwd=scratch.DIR)
    out = p.stderr.decode('latin-1').split('\n')
    if p.returncode: out.append('EXIT\t%d' % p.returncode)
    return out
def results(lines):
    """name of each question ('echo' lines "@name"): dict(ans, lines, err, set: what was refused)"""
    res, r = {}, None
    for l in lines:
        t = l.split('\t')
        if l.startswith('@'): r = res[l[1:]] = dict(ans=[], lines=[], err='', refused=[], fields=[], solved=None, log=[])
        elif r is None: continue
        elif t[0] == 'ANS': r['ans'].append(t[2:])
        elif t[0] == 'LINE': r['lines'].append((int(t[2]), t[3]))
        elif t[0] == 'FIELD': r['fields'].append(t[1:])
        elif t[0] == 'SOLVE': r['solved'] = t[1] == '1'
        elif t[0] == 'ERR':
            if t[5] == 'solve': r['err'] = ' '.join(x for x in t[1:4] if x)
            else: r['refused'].append((t[5], ' '.join(x for x in t[1:4] if x)))
        elif t[0] == 'EXIT': r['err'] = l
        else: r['log'].append(l)
    return res
def bare(s):
    """a line without what the two logs write differently: brackets, fraction bars, raised marks, spaces"""
    return re.sub(r'[{}()^/\xb9\xbb\s]|sqrt|\x86', '', plain(s))

# ---------------------------------------------------------------- the subjects' forms (sci.c)
def ascii_of(v):
    """sciplay's expression() as formio's text"""
    v = re.sub(r'sin\(|cos\(|tan\(|(?<=\d)e(?=-?\d)|[a-wyz]', lambda m: m.group(0) if len(m.group(0)) > 1 or re.match(r'\de-?\d', v[max(m.start() - 1, 0):]) else m.group(0).upper(), v)     # (a letter is ALPHA's capital)
    v = re.sub(r'#(\d)\{', r'root(\1,{', v)
    out, i, ends = '', 0, []
    while i < len(v):
        c = v[i]
        if v.startswith('#{', i): out += 'sqrt('; ends.append(')'); i += 2; continue
        if v.startswith('^{', i): out += '^('; ends.append(')'); i += 2; continue
        if v.startswith(',{', i) and out.rfind('root(') >= 0: out += ','; ends.append(')'); i += 2; continue
        if c == '{': out += '('; ends.append(')')
        elif c == '}': out += ends.pop()
        elif c == '^': out += '^(' + v[i + 1] + ')'; i += 1
        else: out += {'\u03c0': 'pi', '\u2264': '<=', '\u2265': '>='}.get(c, c)
        i += 1
    return re.sub(r'(?<=\d)e(?=-?\d)', 'E', out)
def number_of(v): return re.sub(r'(?<=[\d.])e\+?(?=-?\d)', 'E', v).replace('/', '\xb9').replace('\u03c0', 'pi')

def sci_script(n, f, values, grid, acc, how=0):
    """the calls for one of scitest's cases, its fields found as sciplay.play finds them"""
    s = [('open', 0, n, how)]
    base = 1 if f['grid'] else 0
    opt, let = [int(x['d']) if x['opts'] else 0 for x in f['f']], []
    at = lambda i: base + sum(not x['flags'] & sciplay.HIDE for x in f['f'][:i])
    G = f['grid']
    if G and G['more'] and any(v == f['f'][0]['opts'][1] or f['f'][0]['opts'][1].startswith(v) for _, v in values): s.append(('set', at(0), '#1')); opt[0] = 1
    if grid is not None and G:
        side, now, rows = 'R', 0, []
        for row in grid:
            row = list(row)
            if 's' in G['kind']:
                if row[0] != side: now ^= 1
                side = row[0]
                row[0] = '#%d' % now
            rows.append('\t'.join(c if c[:1] == '#' or G['kind'][i] in 'ftv' else number_of(c) for i, c in enumerate(row)))
        s.append(('set', 0, '\n'.join(rows)))
    on = lambda x: x['when'] < 0 or on(f['f'][x['when']]) and x['on'] >> opt[x['when']] & 1       # (as sciplay's)
    show = lambda: [i for i, x in enumerate(f['f']) if not x['flags'] & sciplay.HIDE and on(x) and (not x['flags'] & sciplay.LETTER or x['on'] < len(let))]
    called = lambda i: f['f'][i]['name'].replace('%c', let[f['f'][i]['on']]) if f['f'][i]['flags'] & sciplay.LETTER else f['f'][i]['name']
    for name, v in values:
        c = [i for i in show() if called(i) == name] or [i for i in show() if called(i).startswith(name)]
        i, x = c[0], f['f'][c[0]]
        if x['opts']:
            o = ([q for q, t in enumerate(x['opts']) if t.startswith(v[1:])] or [int(v[1:]) - 1]) if v[0] == '#' else [q for q, t in enumerate(x['opts']) if t == v] or [q for q, t in enumerate(x['opts']) if t.startswith(v)]
            s.append(('set', at(i), '#%d' % o[0]))
            opt[i] = o[0]
            continue
        if x['flags'] & (sciplay.EXPR | sciplay.ALG):
            if v: s.append(('set', at(i), ascii_of(v)))
            if x['flags'] & sciplay.EXPR: let = sciplay.letters(v)
            continue
        v, _, u = v.partition(' ')
        if u and len(x['units']) > 1: s.append(('unit', at(i), x['units_raw'][x['units'].index(u)]))
        if v == '?': continue
        s.append(('set', at(i), number_of(v) if re.match(r'[-+.\d(]', v) and not (x['flags'] & sciplay.MR and v[0] == '(') else v))
    if acc: s.append(('set', base + sum(not x['flags'] & sciplay.HIDE for x in f['f']), '#%d' % acc))
    return s

def sciplay_forms(board='AQA'):
    """the board's forms by their number, which is the same at every board"""
    F = list(sciplay.load(board).values())
    log = sciplay.sim(sciplay.HOME['Chemistry'], board, SIM_SCIDUMP='1')[1]        # (the units as the calculator has them)
    raw = [[u for u in l.split('\t')[8].split('|')] for l in log.split('\n') if l.startswith('SCIF\t')]
    for f in F:
        for x in f['f']: x['units_raw'] = raw.pop(0)
    return {f['id']: f for f in F}
def sciplay_ids(board): return [f['id'] for f in sciplay.load(board).values()]
split = lambda s: [tuple(x.strip().split('=', 1)) for x in s.split(';') if x.strip()]
def first_cases(F):
    number, seen = {(f['subject'], f['name']): n for n, f in F.items()}, set()
    for p in sorted(glob.glob(HERE + '/sci_*_cases.py')):
        m = importlib.import_module(os.path.basename(p)[:-3])
        for form, vals, want, more in (c[:4] for c in m.CASES if 'AQA' in sciplay.boards(c)):
            n = number[(m.SUBJECT, form)]
            if n not in seen: yield n, F[n], split(vals), more.get('table')
            seen.add(n)
def sci():
    for board in ('AQA', 'Edexcel', 'OCR'): sci_at(board)
def sci_at(board):
    """the cases that are for this exam board (scitest.py)"""
    F, sci_ = sciplay_forms(board), 'sci' if board == 'AQA' else 'sci, ' + board
    names = {int(t[2]): plain(t[3]) for t in (l.split('\t') for l in forms([('list', 0)], **sciplay.board_env(board))) if t[0] == 'FORM'}
    check(sci_ + ': every form is listed, by its name', names == {n: f['name'] for n, f in F.items() if not f['page']}, set(names.values()) ^ {f['name'] for f in F.values() if not f['page']})
    # a form that the board doesn't list, or a page: no title, and it can't be opened (Practise and a note ask by number)
    not_here = [n for n in range(max(max(sciplay_ids(b)) for b in ('AQA', 'Edexcel', 'OCR')) + 1) if n not in names]
    got = [l for l in forms([w for n in not_here for how in (0, 1) for w in (('echo', '@%d %d' % (n, how)), ('open', 0, n, how), ('solve',), ('dump',), ('close',))], **sciplay.board_env(board))]
    bad = [l for l in got if l.startswith(('FIELD\t', 'ANS\t', 'EXIT\t'))]
    check(sci_ + ': no other form opens', not_here and not bad, bad[:3])
    number = {(f['subject'], f['name']): n for n, f in F.items()}
    jobs = []
    for p in sorted(glob.glob(HERE + '/sci_*_cases.py')):
        m = importlib.import_module(os.path.basename(p)[:-3])
        for form, vals, want, more in (c[:4] for c in m.CASES if board in sciplay.boards(c)):
            n, t = number[(m.SUBJECT, form)], more.get('table')
            jobs.append((n, vals, t, more.get('acc', 0)))
            if 'unit' in more: jobs.append((n, more['unit'], t, 0))
            for kind in ('zero', 'miss', 'bad'):
                k = more.get(kind)
                if k is None: continue
                if isinstance(k, list): jobs.append((n, vals, k, 0))
                elif '=' in k or k == '': jobs.append((n, k, t, 0))
                else: jobs.append((n, '; '.join('%s=0' % a if a == k else '%s=%s' % (a, b) for a, b in split(vals)), t, 0))
    jobs = [j for j in jobs if not j[2] or any(c for r in j[2] for c in r)]          # (an empty table: play() counts a row that isn't there)
    done = {n for n, *_ in jobs}
    if board == 'AQA':
        for n in names: check('sci: %s is tried' % names[n], n in done)
    script = {'0': [], '2': []}
    for q, (n, vals, t, acc) in enumerate(jobs):
        gcse = F[n]['subject'] == 'GCSE Maths'
        script['2' if gcse else '0'] += [('echo', '@%d' % q)] + sci_script(n, F[n], split(vals), t, acc) + [('solve',), ('dump',), ('close',)]
    got = {}
    for b, s in script.items(): got.update(results(forms(s, **(dict(SIM_BOARD=b) if board == 'AQA' else sciplay.board_env(board)))))
    def typed(j):
        n, vals, t, acc = j
        return sciplay.play(F[n]['name'], split(vals), t, acc, subject=F[n]['subject'], board=board)
    with ThreadPoolExecutor(JOBS) as ex:
        for q, (j, (ans, work, err, _)) in enumerate(zip(jobs, ex.map(typed, jobs))):
            g = got.get(str(q)) or dict(ans=[], lines=[], err='no result', refused=[])
            tag = sci_ + ' %s: %s %s' % (F[j[0]]['name'], j[1], j[2] or '')
            mine = {plain(a[0]): bare(a[1] + a[2]) for a in g['ans']}
            grey = work[len(g['lines']):]           # (beside an answer: its value before rounding, which play() finds as drawn)
            check(tag, mine == {a: bare(v) for a, v in ans.items()} and [bare(l) for _, l in g['lines']] == [bare(w) for w in work[:len(g['lines'])]] and all(re.fullmatch(r'\(-?\d.*\)|\(.*\)', w) for w in grey)
                  and bare(g['err']) == ('' if ans else bare(err)), '-> %s, on the screen %s' % (g, (ans, work, err)))

# ---------------------------------------------------------------- the other three engines
def compared(log):
    """the blocks of a FORMIO_LOG file: (tag, what differs or '', was it solved on the screen, the block)"""
    res = []
    for b in re.split(r'^@\t', log, flags=re.M)[1:]:
        m = re.match(r'(\d+)\t(\d+)\t([^\t]*)\t(.*)\nHERE\n(.*?)^NEW\n(.*?)^AFTER\t(\w+)', b, re.M | re.S)
        tag = '%s/%s %s' % (m.group(1), m.group(2), plain(m.group(3)))
        here = [l for l in m.group(5).split('\n') if l and l[:4] != 'GET\t']
        new = [l for l in m.group(6).split('\n') if l]
        keys, why = m.group(4).split(), ''
        while keys and keys[-1] in ('DOWN', 'UP', 'BLINK'): keys.pop()
        refused = [l for l in new if l[:4] == 'ERR\t']
        if m.group(7) != 'same': why = 'the form on the screen is not as it was'
        elif here: why = '' if here == new else 'here %s, new %s' % ([l for l in here if l not in new][:3], [l for l in new if l not in here][:3])
        elif keys[-1:] == ['NEXTTAB']: why = '' if refused and any(l.endswith('\tseen') for l in new) else 'nothing on the screen, new: %s' % new[:3]     # (its message was drawn)
        elif any(l.startswith(('REFUSED', 'NOT OPENED')) for l in new): why = str(new[:3])
        res.append((tag, why, bool(here), b))
    return res

def on_screen(cases):
    """each case put into the student's own form, which is opened and solved with keys: compared()'s first block, and what was refused"""
    def one(c):
        engine, n, board, values, graphs = c        # (values: or the calls that put them in)
        with tempfile.NamedTemporaryFile(dir=scratch.DIR, suffix='.log') as f:
            s = [('graph', i, g) for i, g in enumerate(graphs)] + [('open', engine, n, 1)] + (put(values) if isinstance(values, dict) else values) + [('show', engine, n, 'UP EXE' if engine == 3 else 'NEXTTAB')]
            out = forms(s, SIM_BOARD=str(board), FORMIO_LOG=f.name)
            r = compared(open(f.name, encoding='latin-1', newline='\n').read())
        return (r or [('%d/%d' % (engine, n), 'no result', False, '')])[0], [l for l in out if l[:4] in ('ERR\t', 'EXIT')]
    with ThreadPoolExecutor(JOBS) as ex: return list(ex.map(one, cases))
def put(values): return [('set', i, v) for i, v in sorted(values.items(), key=lambda q: (q[1][:1] != '#', q[0]))]       # (choices first)

def usual_sci():
    """the subjects' forms: each one's first case, its numbers drawn again from the usual ranges (sci.h's lo, hi), six times"""
    import random
    F = sciplay_forms()
    rnd, cases = random.Random(7), []
    for n, f, values, t in first_cases(F):
        board = 2 if f['subject'] == 'GCSE Maths' else 0
        s = sci_script(n, f, values, t, 0, 1)[1:]
        ranges = {}
        for l in forms([('open', 0, n, 0)] + s + [('fields',)], SIM_BOARD=str(board)):
            w = l.split('\t')
            if w[0] == 'FIELD' and w[6] not in ('nan', '-nan'): ranges[int(w[1])] = float(w[6]), float(w[7])
        for _ in range(6):
            new = []
            for c in s:
                if c[0] == 'set' and c[1] in ranges and re.fullmatch(r'-?[\d.]+(E-?\d+)?', c[2]):
                    lo, hi = ranges[c[1]]
                    c = ('set', c[1], ('%.3g' % (lo * (hi / lo) ** rnd.random() if lo > 0 and hi / lo > 50 else lo + (hi - lo) * rnd.random())).replace('e+', 'E').replace('e', 'E'))
                new.append(c)
            if new != s: cases.append((0, n, board, new, []))
    done = on_screen(cases)
    for c, ((tag, why, ok, _), refused) in zip(cases, done): check('usual %s: %s' % (tag, c[3]), not why and not refused, why or refused)
    check('usual: most of the subjects\' draws have an answer', sum(r[0][2] for r in done) > len(done) * 0.6, '%d of %d' % (sum(r[0][2] for r in done), len(done)))

TEXTS = {'2x^(2)-3x': '2x^(2)-3x', '(x+1)/(2)': '((x+1)/(2))', '2x^2': '2x^(2)', 'x^-1': 'x^(-1)', '1.5E-3': '(1.5*10^(~3))', 'pi/2': '((pi)/(2))', 'root(3,8)': 'root(3,8)', 'logb(2,8)': 'logb(2,8)',
         'e^(2x)': 'e^(2x)', 'x<=3': 'x<=3', '2sin(3x)+1': '2sin(3x)+1', 'asinh(2)': 'sinh^(-1)(2)', '5\xe6\xf4\xe6\xf5\xe5\xc3-2': '(5*10^(3))-2', '2x)': '2x)', '/2': '/2', '2+': '2+',
         'max(1,2)': '?', 'arcsin(x)': '?', '(x': '?', 'sin(x': '?', 'x^': '?', '2@': '?'}        # (?: no expression: never a wrong guess)
def others():
    got = [l[6:] for l in forms([('parse', t) for t in TEXTS]) if l.startswith('PARSE\t')]
    for (t, want), g in zip(TEXTS.items(), got): check('others: the text %s' % t, g == want, g)
    check('others: every text was read', len(got) == len(TEXTS))
    from v210forms_cases import CASES
    cases = [c if len(c) > 4 else c + ([],) for c in CASES]
    names = {}
    for b in ('0', '1'):
        for l in forms([('list', e) for e in (1, 2, 3)], SIM_BOARD=b):
            t = l.split('\t')
            if t[0] == 'FORM': names.setdefault((int(t[1]), int(t[2])), plain(t[3]))
    check('others: forms are listed', len(names) > 300, len(names))
    have = {c[:2] for c in cases}
    for k in names: check('others: %d/%d %s is tried' % (k + (names[k],)), k in have, 'v210forms_cases.py has no line for it')
    for n, t in ((0, 'Constant Acceleration'), (15, 'Triangle')):       # (one entry for each job: they are Solve a Question's)
        check('others: the Formula Solver lists no %s' % t, (2, n) not in names and any(v.startswith(t) for k, v in names.items() if k[0] == 1))
        check('others: nor is it opened', any(l.startswith('ERR') and l.endswith('open') for l in forms([('open', 2, n, 0)])), forms([('open', 2, n, 0)])[:4])
    check('others: no line for a form that is not listed', have <= set(names), have - set(names))
    solved = set()
    for c, ((tag, why, ok, _), refused) in zip(cases, on_screen(cases)):
        check('others %s: %s' % (tag, c[3]), not why and not refused and ok, why or refused or 'not solved')
        if ok: solved.add(c[:2])

def usual():
    usual_sci()
    types = list(range(55)) + [256, 260, 261, 262, 263]
    seeds = range(24)
    out = results(forms([l for n in types for s in seeds for l in (('echo', '@%d/%d' % (n, s)), ('open', 1, n, 0), ('fill', s), ('fields',), ('dump',), ('close',))]))
    again = results(forms([l for n in types for l in (('echo', '@%d' % n), ('open', 1, n, 0), ('fill', 7), ('fields',), ('dump',), ('close',))]))
    cases = []
    for n in types:
        ranged = 0
        for s in seeds:
            r = out['%d/%d' % (n, s)]
            outside = []
            for i, kind, name, unit, flags, lo, hi, size, hint, value, *_ in r['fields']:
                try: lo, hi, v = float(lo), float(hi), float(value)
                except ValueError: continue
                if math.isnan(lo): continue
                ranged += 1
                if not lo - 1e-9 <= v <= hi + 1e-9: outside.append((name, value, lo, hi))
            check('usual %d, seed %d: solved, in range' % (n, s), not r['refused'] and (r['ans'] or r['lines']) and not outside, (r['refused'], outside))
            if s < 6: cases.append((1, n, 0, {int(f[0]): f[9] for f in r['fields'] if f[9] and int(f[1]) != 6} | {int(f[0]): '#%d' % f[10].split('|').index(f[9]) for f in r['fields'] if int(f[1]) == 6}, []))
        check('usual %d: the same seed, the same values' % n, again[str(n)]['fields'] == out['%d/7' % n]['fields'] and again[str(n)]['ans'] == out['%d/7' % n]['ans'])
        check('usual %d: the seeds differ' % n, len({str(out['%d/%d' % (n, s)]['fields']) for s in seeds}) > 3)
    edx = results(forms([l for n in types for s in range(6) for l in (('echo', '@%d/%d' % (n, s)), ('open', 1, n, 0), ('fill', s), ('fields',), ('dump',), ('close',))], SIM_BOARD='1'))
    for k, r in edx.items():        # (a type with a form of its own on Edexcel's board has none there, and says so without filling anything in)
        check('usual on Edexcel %s: solved, or none known' % k, (r['ans'] or r['lines']) and not r['refused'] or r['refused'] in ([('fill', '')], [('open', ''), ('fill', '')]) and not any(f[4][1] == 'n' and f[9] for f in r['fields']), r['refused'])
    check('usual on Edexcel: most types have them', sum(bool(r['ans'] or r['lines']) for r in edx.values()) > 180)
    cases = [c for i, c in enumerate(cases) if c not in cases[:i]]
    for c, ((tag, why, ok, _), refused) in zip(cases, on_screen(cases)): check('usual %s: %s' % (tag, c[3]), not why and not refused and ok, why or refused or 'not solved')

if '--log' in A:
    for tag, why, ok, b in compared(open(A[A.index('--log') + 1], encoding='latin-1', newline='\n').read()): check(tag, not why, why)
    ONLY = ['-']
for name, f in (('sci', sci), ('others', others), ('usual', usual)):
    if not ONLY or name in ONLY: f()
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
