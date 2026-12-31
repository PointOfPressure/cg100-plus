#!/usr/bin/env python3
"""V210FORMALL: every form in the one look, and somebody who has only the question (cgos/src/formview.c, docs/FORMS.md; v210formlooktest.py is
the same for mechanics alone, and closer).
    tests/v210formalltest.py [-v] [--only look,search,...]
look      every form of every engine and board, empty and filled in: no name into its value (OVER), no line shortened inside one of its parts (CUT), no row that is a bare
          letter or has no sentence (BARE), nothing outside a drawing (PIC)
search    what is typed on HOME and what comes first (v210forms_search.txt: words of questions, and names of topics)
students  questions from past papers (their numbers) played with their words alone: the search, the rows by their names, one key for the answer;
          each answer against a formula here, not against the calculator's
fixes     what was wrong once
Prints 'passed N of M'."""
import math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import scratch, sciplay
from v210forms_cases import CASES
A = sys.argv
V, ONLY = '-v' in A, A[A.index('--only') + 1].split(',') if '--only' in A else None
SIM, JOBS = os.environ.get('SIM_PROGRAM') or sciplay.SIM, int(os.environ.get('SIM_JOBS', '8'))
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print(('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else why))[:700].encode('ascii', 'backslashreplace').decode())
def par(f, xs):
    with ThreadPoolExecutor(JOBS) as ex: return list(ex.map(f, xs))
def env(**more):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update({k: str(v) for k, v in more.items()})
    return e

#--- The forms, one by one (sim/forms.inc) --------------------------------------------------
def forms(script, **more):
    text = '\n'.join('\t'.join(str(w).replace('\n', '\\n') for w in l) for l in script) + '\n'
    p = subprocess.run([SIM], input=text.encode('latin-1'), capture_output=True, timeout=600, env=env(SIM_APP='forms', SIM_TEXTLOG=1, SIM_MATHLOG=1, **more))
    return p.returncode, p.stderr.decode('latin-1')
def shown(engine, n, values, keys, **more):
    put = [('set', i, v) for i, v in sorted(values.items(), key=lambda q: (q[1][:1] != '#', q[0]))]
    return forms([('open', engine, n, 1)] + put + [('show', engine, n, keys)], **more)
def answers(t):
    """[(name, value)] of the last answer page"""
    t = t[t.rfind('\nLOOKEND'):]
    return [(l.split('\t')[4], l.split('\t')[3]) for l in t.split('\n') if l.startswith('LOOKANS\t')]
# (SIM_SUBJ says the board too: SIM_BOARD is not looked at beside it)
BOARD = {'0': 'maths,further', '1': 'maths=edexcel,further=edexcel', '2': 'gcse=aqa'}
def broken(cut):
    """a sentence shortened to the line's width: not at the end of one of its parts, or in brackets"""
    s = cut[4:].split(' << ')[0]
    return s.startswith('WORD ') or s.count('(') != s.count(')') or re.search(r'[( .](e\.g|bijv|ex|ej|es|afw|gem|st)$', s, re.I)
def look():
    walk = 'DOWN ' * 12 + 'NEXTTAB ' + 'DOWN ' * 6 + 'FORMAT'
    jobs = [(e, n, {}, b, s, l) for e in (0, 1, 2, 3) for b, s in BOARD.items()
            for n in (int(x) for x in re.findall(r'(?m)^FORM\t\d+\t(\d+)', forms([('list', e)], SIM_SUBJ=s)[1])) for l in ('', 'nl')]
    check('look: the forms are listed', len(jobs) > 1000, len(jobs))
    jobs += [(c[0], c[1], c[3], str(c[2]), BOARD[str(c[2])], '') for c in CASES if isinstance(c[3], dict) and len(c) < 5]
    def one(j):
        return shown(j[0], j[1], j[2], walk if j[2] else 'DOWN ' * 12, SIM_WIDTHS=1, SIM_SUBJ=j[4], **({'SIM_LANG': j[5]} if j[5] else {}))
    kept = {}                   # (the widths of words are kept: no two words have one key, or one gets the other's width)
    for j, (rc, t) in zip(jobs, par(one, jobs)):
        for key, word in set(re.findall(r'(?m)^WIDTH (\S+)\t(.*)', t)): kept.setdefault(key, set()).add(word)
        bad = [l for l in t.split('\n') if l[:5] == 'OVER ' and l[5:] or l[:4] == 'CUT ' and broken(l) or l[:4] == 'BARE' and not j[5] or l[:4] == 'PIC ' and int(l.split()[1]) >= 50]
        check('look: %d/%d board %s %s %s' % (j[0], j[1], j[3], j[5] or 'en', j[2]), rc == 0 and not bad, (rc, sorted(set(bad))[:5]))
    check('look: each word has its own width', len(kept) > 1000 and all(len(w) == 1 for w in kept.values()), (len(kept), [w for w in kept.values() if len(w) > 1][:5]))

#--- Somebody with a question ---------------------------------------------------------------
LT = {c: k for c, k in zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split())}
def played(keys, **e):
    p = subprocess.run([SIM] + keys.split(), env=env(SIM_APP='os', SIM_TEXTLOG=1, **e), capture_output=True, timeout=120)
    return p.stderr.decode('latin-1')
finding = lambda words: 'CATALOG ' + ' '.join('DOT' if c == ' ' else LT[c] for c in words.upper())
def found(words, **e):
    t = played(finding(words), **e).split('Search: ')[-1]
    return [re.sub(r'^TEXT \d+ \d+ ', '', l) for l in t.split('\n')[1:] if l.startswith('TEXT')][:6]
def search():
    L = [l.rstrip('\n').split('|') for l in open('v210forms_search.txt', encoding='latin-1') if '|' in l]
    for (words, want), got in zip(L, par(lambda l: found(l[0]), L)): check('search: ' + words, got and got[0].startswith(want), (want, got[:3]))

D = {'.': 'DOT', '+': 'PLUS', '-': 'MINUS', '(': 'LPAR', ')': 'RPAR', ',': 'COMMA', '/': 'DIV', '=': 'SHIFT LPAR', 'x': 'XTT'}
def typed(v):
    """5^(x-1)=20 as its keys; !: the keys themselves"""
    if v[0] == '!': return v[1:]
    o, i = [], 0
    while i < len(v):
        w = next((w for w in ('e^', '^', 'sin(', 'cos(', 'ln(', 'sq', 'theta') if v.startswith(w, i)), None)
        if w in ('e^', '^'):
            i += len(w)
            if v[i] == '(':
                k = i
                while v[i:k + 1].count('(') != v[i:k + 1].count(')'): k += 1
                g, i = v[i + 1:k], k + 1
            else: g, i = v[i], i + 1
            o += ['EXP' if w == 'e^' else 'POW', typed(g), 'RIGHT']
        elif w: o.append({'sin(': 'SIN', 'cos(': 'COS', 'ln(': 'SHIFT EXP', 'sq': 'SQUARE', 'theta': 'SHIFT 2'}[w]); i += len(w)
        else: o.append(v[i] if v[i].isdigit() else D.get(v[i]) or 'ALPHA ' + LT[v[i].upper()]); i += 1
    return ' '.join(o)
def rows(t):
    b = t[t.rfind('LOOK\t', 0, max(t.rfind('LOOKEND'), 0)):]
    return [(p[3].split('|'), int(p[2]), p[5]) for p in (l.split('\t') for l in b[:b.find('LOOKEND')].split('\n')) if p[0] == 'LOOKROW']
def last(t):
    """the last screen, a line a row"""
    d = {}
    for y, x, s in sorted({(int(m[2]), int(m[1]), m[3]) for m in re.finditer(r'(?m)^TEXT (\d+) (\d+) (.*)$', re.split(r'\nKEY [^\n]*\n', t)[-1])}):
        d.setdefault(next((k for k in d if abs(k - y) <= 3), y), []).append((x, s))
    return [' '.join(s for x, s in sorted(d[y])) for y in sorted(d)]
plain = lambda s: re.sub('[^A-Za-z0-9 ]', '', s)
def play(words, sets, **e):
    """the first thing the search finds, each value into the row of that name; the log of the answer page, or what stopped it"""
    ks, cur, more = finding(words) + ' EXE', 0, False
    for name, v in sets:
        L = rows(played(ks, **e))
        i = next((k for k, r in enumerate(L) if any(n.lower() == name[:-1].lower() if name[-1] == '=' else n.lower().startswith(name.lower()) for n in r[0])), -1)
        if i < 0: return None, 'no row "%s" in %s' % (name, [r[0] for r in L])
        if L[i][1] & 1 and not more:            # (under More)
            cur, more, ks = (m := min(k for k, r in enumerate(L) if r[1] & 1)), True, ks + ' DOWN' * (m - cur) + ' EXE'
        if i != cur:
            way, say = ' DOWN' if i > cur else ' UP', plain(L[i][2])[:24]
            for n in range(1, abs(i - cur) + 1):
                l = last(played(ks + way * n, **e))
                if say and plain(l[-1]).startswith(say): break
            ks += way * n
        cur = i
        if v[0] != '>': ks += ' ' + typed(v) + ' EXE'; cur += 1; continue
        on = lambda k: any(v[1:].lower() in l.lower() and l.lower().startswith(tuple(n.lower()[:12] for n in L[i][0])) for l in last(played(k, **e)))
        ways = [ks] + [k for n in range(12) for k in (ks + ' RIGHT' * (n + 1), ks + ' EXE' + ' DOWN' * n + ' EXE', ks + ' EXE' + ' UP' * n + ' EXE')]
        k = next((k for k in ways if on(k)), None)
        if not k: return None, 'no choice "%s" in "%s"' % (v[1:], name)
        cur += k.startswith(ks + ' EXE')
        ks = k
    t = played(ks + ' NEXTTAB', **e)
    return answers(t[t.rfind('\nKEY NEXTTAB'):] if 0 else t), last(t)
def value(s):
    """-(4)/(5), 2ln(10)/ln(5), 7.50x10^14: a number, or None"""
    s = re.sub('\xe5([\xc0-\xc9])', lambda m: '**%d' % (ord(m[1]) - 0xc0), re.sub('\xa910((?:\xe5[\xc0-\xcf])+)', lambda m: 'E' + ''.join('-' if c == '\xcc' else str(ord(c) - 0xc0) if c != '\xcb' else '' for c in m[1][1::2]), s))
    for a, b in (('\x87', '-'), ('\x99', '-'), ('\xb9', '/'), ('\xa9', '*'), ('\x86', 'sqrt'), ('\xe6\x4f', 'pi'), ('^', '**'), ('\x9c', '')): s = s.replace(a, b)
    s = re.sub(r'(?<=[\d)])(?=sqrt|ln|pi|\()', '*', s)
    try: return float(eval(s, {'sqrt': math.sqrt, 'ln': math.log, 'pi': math.pi, '__builtins__': {}}))
    except Exception: return None

from v210forms_questions import QUESTIONS
def students():
    for (words, sets, want, opts), (got, screen) in zip(QUESTIONS, par(lambda q: play(q[0], q[1], **q[3]), QUESTIONS)):
        name = 'students: %s %s' % (words, [v for n, v in sets])
        if got is None: check(name, False, screen); continue
        for what, w in want.items():
            mine = [v for n, v in got if n.startswith(what)] if what else [v for n, v in got]
            if isinstance(w, str): ok = any(w in v for v in mine)
            else: ok = any(x is not None and abs(x - w) <= 2e-3 * abs(w) + 1e-9 for x in map(value, mine))
            check('%s: %s' % (name, what or w), ok, (w, got or screen))

#--- What was wrong once --------------------------------------------------------------------
TRANSF = 'SIN XTT RPAR EXE SQRT 3 RIGHT SIN XTT RPAR MINUS 3 COS XTT RPAR PLUS 4 EXE UP TOOLS 8 '        # (ux7test.py: Graph&Table, y1 and y2)
def fixes():
    has = lambda a, w: any(w in v for n, v in a)
    at = lambda a, name: [v for n, v in a if n.startswith(name)]
    ARI = [('First term=', '3'), ('Common', '4')]
    J = [
        ('new roots: the equation is an answer that can be marked', 'roots of polynomial', [('Equation', 'x^3-4xsq+2x+7=0'), ('A root of new', '2a-1')], lambda a, s: has(a, '= 0')),
        ('R sin: the form, its maximum and where', 'r sin', [('Expression', '3sin(x)+4cos(x)')], lambda a, s: has(a, '5sin(') and has(a, 'Max=5 at')),
        ('no answer has the name of a row that is filled in', 'arithmetic series', ARI + [('Which term', '10')], lambda a, s: not at(a, 'First term') and not at(a, 'Common')),
        ('a term and a sum and no more', 'arithmetic series', ARI + [('Which term', '10')], lambda a, s: [value(v) for n, v in a] == [39, 210]),
        ('one fact too few: what to fill in, not an empty page', 'arithmetic series', [('First term=', '3')], lambda a, s: any('needed' in x or 'fill' in x or 'one more' in x for x in s)),
        ('a level in % has one sign', 'test if the mean has reduced', [('Mean before', '10'), ('Standard', '2'), ('Significance', '5'), ('Sample size', '16'), ('Sample mean', '9')], lambda a, s: has(a, 'H0') and not any('%%' in x for x in s)),
        ('trig: what is asked is not solved for what is not', 'trig equation', [('Equation', '2cos(x)=1')], lambda a, s: has(a, '60\x9c, 300\x9c')),
    ]
    for (name, words, sets, ok), (got, screen) in zip(J, par(lambda j: play(j[1], j[2]), J)): check('fixes: ' + name, got is not None and ok(got, screen), (got, screen))
    # after the answer: EXE is its Working, and there FORMAT, OK
    sheets = [
        ('a sum with only its n has a Working', 'arithmetic series', ARI + [('Which term', '10')], 'EXE', lambda l: any('Working' in x for x in l)),
        ('OK puts what is on the page in Calculate', None, None, None, None),
    ]
    for name, words, sets, keys, ok in sheets[:1]:
        i = finding(words) + ' EXE DOWN 3 EXE 4 EXE 1 0 EXE NEXTTAB ' + keys
        l = last(played(i)); check('fixes: ' + name, ok(l), l)
    # a curve typed as the question prints it, with its name
    first = lambda n, v: answers(shown(1, n, v, 'NEXTTAB', SIM_SUBJ='maths,further')[1])
    for name, n, v, i, own in (('a tangent', 1, {0: 'x^(2)+3x', 1: '2'}, 0, 'y='), ('stationary points', 0, {0: 'x^(3)-3x'}, 0, 'y='), ('an area', 2, {0: '4-x^(2)'}, 0, 'y='),
                               ('the other line of an area', 2, {0: 'x^(2)', 1: '#1', 2: 'x+2'}, 2, 'y='), ('an integral by parts', 7, {0: 'xsin(x)'}, 0, 'f(x)=')):
        want, got = first(n, v), first(n, {**v, i: own + v[i]})
        check('fixes: %s with its curve typed "%s..."' % (name, own), len(want) > 0 and got == want, (want, got))
    t = shown(0, 343, {1: '4'}, 'NEXTTAB', SIM_SUBJ='gcse=aqa')[1]
    y = {l.split(' ', 3)[3]: int(l.split()[2]) for l in t[t.rfind('\nLOOKANS'):].split('\n') if l.startswith('TEXT 7 ')}
    gap = [y.get('Total surface area in terms of \\xe6O', 0) - y.get('Volume in terms of \\xe6O', 0), y.get('Total surface area', 0) - y.get('Volume', 0)]
    check('fixes: a value that is a fraction has its bar, so its row is higher', gap[1] > 0 and gap[0] > gap[1] + 5, (gap, y))
    # the area drawn is the one typed, once both its ends are known; till then it is a sketch
    def picture(v):
        s = 'open\t1\t2\t1\n' + ''.join('set\t%d\t%s\n' % x for x in v.items()) + 'show\t1\t2\tDOWN\n'
        o = subprocess.run([SIM], input=s.encode(), capture_output=True, timeout=60, env=env(SIM_APP='forms', SIM_SUBJ='maths,further')).stdout
        p = o[o.rfind(b'P6\n'):].split(b'\n', 3)
        w, h = map(int, p[1].split())
        return b''.join(p[3][(y * w + w * 6 // 10) * 3:(y + 1) * w * 3] for y in range(h // 8, h * 3 // 4))
    a, b = (picture({0: c, 3: '0', 4: '3'}) for c in ('x^(2)', '9-x^(2)'))
    check('fixes: the area is drawn under the curve that was typed', a != b)
    a, b = (picture({0: c, 3: '0'}) for c in ('x^(2)', '9-x^(2)'))
    check('fixes: with an end missing the area is the sketch', a == b)
    # TOOLS of a form that has What Is This? too: the row after it still does what it says
    e = {k: v for k, v in env(SIM_APP='gt', SIM_TEXTLOG=1, SIM_VANILLA=0).items() if k != 'SIM_VANILLA'}
    go = lambda k: subprocess.run([SIM] + (TRANSF + k).split(), env=e, capture_output=True, timeout=60).stderr.decode('latin-1')
    l = last(go('TOOLS'))
    where = lambda w: next((k for k, x in enumerate(l) if w in x), -99)
    n = where('Swap From/To') - where('Input Descriptions') + 1
    check('fixes: Transformation has Swap From/To in TOOLS', n > 0, l)
    a, b = (last(go(k)) for k in ('NEXTTAB', 'TOOLS %d NEXTTAB' % n))
    check('fixes: Swap From/To turns it round, and the answer says when only the other way is one', a != b and any('Not Found. The other way' in x for x in b), (a, b))

PARTS = ['look', 'search', 'students', 'fixes']
for p in PARTS:
    if not ONLY or p in ONLY: globals()[p]()
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
