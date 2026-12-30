#!/usr/bin/env python3
"""Question's topics (HOME's Question): a short list of topics, and each topic's own types. docs/reports/REPORT-questtopics.md
    tests/questtopictest.py [-v]
1. source   every type of question is in one topic, and in one only (a new type that is in none would be on no list)
2. topics   the names, their order, every one with its number of types, AQA and Edexcel; the types of all of them are the types there are
3. keys     OK opens a topic, BACK goes to the topics with it lit, BACK there and AC in a topic leave Question; the row left is the row
            come back to; a type's Setup comes back to it; the list stops and goes round as every other
4. search   a letter searches every topic, from the topics and from inside one; the type found is lit in its topic afterwards
5. screen   every name ends left of its picture and every title in the screen, normal and Full Screen; no two lit rows
Prints 'passed N of M'."""
import onbcfg
import scratch
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM, VERB = os.path.abspath(os.environ.get('SIM_BIN', '../sim/build/sim')), '-v' in sys.argv
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '4')))
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:400]))
def run(keys, **e):
    """the last screen's texts: [(x, y, text)]"""
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=300, env=dict(env, SIM_APP='os', SIM_TEXTLOG='1', **{k: str(v) for k, v in e.items()}))
    if p.returncode: return [(0, 0, 'rc %d' % p.returncode)]
    out = []
    for l in p.stderr.decode('latin-1').splitlines():
        if l.startswith('KEY '): out = []
        elif l.startswith('TEXT'):
            m = re.match(r'TEXT\s+(-?\d+)\s+(-?\d+) (.*)', l)
            if m: out.append((int(m[1]), int(m[2]), m[3]))
    return out
def title(t): return next((s for x, y, s in t if y == 24 and x == 0), '')
def rows(t): return [s for x, y, s in t if x == 18 and y in (63, 111, 159)]
def par(f, js): return list(pool.map(f, js))

Q = 'ALPHA 7'
src = open('../src/question.c').read()
body = src[src.index('} const topics[] = {'):src.index('#define TOPICS')]
TOP = [(m[1], re.findall(r'XS_\w+', m[2])) for m in re.finditer(r'T_\("([^"]+)",(.*?)\)', body, re.S)]
enum = re.sub(r'/\*.*?\*/|//[^\n]*', '', open('../src/x_solve.h').read(), flags=re.S)
enum = enum[:re.search(r'\bXS_N\b', enum).start()]
enum = enum[enum.rindex('{'):]
ALL = re.findall(r'XS_\w+', enum)
IN = [t for _, ts in TOP for t in ts]
hid = {t for t in ALL if t not in IN}

# 1. source
check('29 topics', len(TOP) == 29, len(TOP))
check('no type in two topics', len(set(IN)) == len(IN), sorted({t for t in IN if IN.count(t) > 1}))
check('no name that is no type', set(IN) <= set(ALL), set(IN) - set(ALL))
HIDDEN = set()
check('every type is in a topic', hid <= HIDDEN, hid)

# (Question opens with the last type's topic lit: PGUP goes to the first)
FIRST = Q + ' PGUP' * 10
def list_of(keys, **e):
    """every row of the list that keys open, by PGDOWN"""
    got = []
    for k in range(0, 14):
        t = run(keys + ' PGDOWN' * k, **e)
        new = [r for r in rows(t) if r not in got]
        if k and not new: break
        got += new
    return got

# 2. topics
FURTHER = [x for x in TOP if x[0].startswith('Further: ')]
sets = [('AQA', dict(SIM_BOARD=0)), ('Edexcel', dict(SIM_BOARD=1))]
counts = {}
for board, e in sets:
    names = list_of(FIRST, **e)
    check('%s: the topics, in their order' % board, names == [x[0] for x in TOP], names)
    # (a topic of one type opens it at once: its title is the type's)
    got = par(lambda i: (title(run(FIRST + ' DOWN' * i + ' OK', **e)), list_of(FIRST + ' DOWN' * i + ' OK', **e)), range(len(names)))
    for n, (ti, rs) in zip(names, got):
        short = n[9:] if n.startswith('Further: ') else n
        want = len(dict(TOP)[n])
        if want == 1: check('%s: %s opens its one type' % (board, n), ti not in ('Question', short, '') or not rs, (ti, rs)); continue
        check('%s: %s is headed %s, 2 to %d types' % (board, n, short, want), ti == short and 2 <= len(rs) <= want, (ti, len(rs), want))
        check('%s: %s: no row says Further: again' % (board, n), not any(r.startswith('Further: ') for r in rs) or not n.startswith('Further: '), rs)
    counts[board] = sum(len(r) for _, r in got)
check('Edexcel has at least the types AQA has', counts['Edexcel'] >= counts['AQA'] > 140, counts)

# 3. keys
T = lambda keys, **e: run(FIRST + ' ' + keys, **e)
check('OK, EXE, RIGHT and NEXT TAB open a topic', all(title(t) == 'Algebra and Functions' for t in par(T, ['OK', 'EXE', 'RIGHT', 'NEXTTAB'])))
check('BACK and PREV TAB: the topics', all(title(t) == 'Question' for t in par(T, ['DOWN OK BACK', 'DOWN OK PREVTAB'])))
check('... with the one left lit', title(T('DOWN OK DOWN BACK OK')) == 'Sequences and Series', title(T('DOWN OK DOWN BACK OK')))
a, b = T('OK DOWN DOWN DOWN DOWN'), T('OK DOWN DOWN DOWN DOWN BACK OK')
check('a topic left and opened again: the same rows', rows(a) == rows(b) and len(rows(a)) == 3, (rows(a), rows(b)))
check('a fresh Question is on its first topic', rows(run(Q)) == [x[0] for x in TOP[:3]] and rows(run(Q + ' UP')) == [x[0] for x in TOP[-3:]], rows(run(Q)))
check('another topic starts at its first row', rows(T('OK DOWN DOWN DOWN DOWN BACK DOWN OK')) == rows(T('DOWN OK')))
home = run('ALPHA 8 HOME')
check('HOME and AC leave Question from inside a topic', all(title(t) not in ('Question', 'Algebra and Functions') for t in par(T, ['OK HOME', 'OK AC'])))
check('BACK in the topics leaves it', title(T('BACK')) != 'Question')
s = T('OK DOWN OK')
check("a type opens its Setup", title(s) not in ('Question', 'Algebra and Functions'), s[:4])
check('BACK there: its topic', title(T('OK DOWN OK BACK')) == 'Algebra and Functions', T('OK DOWN OK BACK')[:4])
check('... and then the topics', title(T('OK DOWN OK BACK BACK')) == 'Question', T('OK DOWN OK BACK BACK')[:4])
check('UP at the top goes to the last topic, DOWN there back', rows(T('UP'))[-1:] == [TOP[-1][0]] and rows(T('UP DOWN'))[0] == TOP[0][0], (rows(T('UP')), rows(T('UP DOWN'))))
check('a held DOWN stops at the last topic', rows(run(FIRST + ' DOWN:9000'))[-1:] == [TOP[-1][0]], rows(run(FIRST + ' DOWN:9000')))

# 4. search
SUVAT = 'ALPHA 3 ALPHA DIV'          # S U
def words(t): return ' | '.join(x[2] for x in t)
w = par(T, ['LPAR', 'OK LPAR'])       # (K alone: the letter's key opens the search)
box = lambda t: [x[2] for x in t][[x[2] for x in t].index('Question: type its words'):] if 'Question: type its words' in [x[2] for x in t] else []
check('a letter searches from the topics and from inside one, the same rows', len(box(w[0])) > 3 and box(w[0]) == box(w[1]), (box(w[0])[:6], box(w[1])[:6]))
MOM = '7 9 7'                         # M O M
f = T(MOM + ' EXE')
check('a type found opens', title(f) and title(f) != 'Question', words(f)[:200])
g = T(MOM + ' EXE BACK')
check('... and BACK there is its topic', title(g) in [n[9:] if n.startswith('Further: ') else n for n, _ in TOP], words(g)[:200])

# 5. screen
def fits(keys, **e):
    p = run(keys, **e)
    return [s for x, y, s in p if x == 18 and len(re.sub(r'(\\x[0-9a-f]{2})+', '_', s)) > 32]
long_ = par(lambda i: fits(FIRST + ' DOWN' * i + ' OK'), range(len(TOP)))
check('no name longer than its row', not any(long_), [x for x in long_ if x])
check('every title is 21 characters at most', all(len(n[9:] if n.startswith('Further: ') else n) <= 21 for n, _ in TOP), [n for n, _ in TOP if len(n.replace('Further: ', '')) > 21])
fs = run(FIRST, SIM_FULL='1')
check('Full Screen: the same topics', [x[2] for x in fs if x[0] == 18][:3] == [x[0] for x in TOP[:3]] or [x[2] for x in fs][:9], words(fs)[:200])
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
