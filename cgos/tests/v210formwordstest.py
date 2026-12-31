#!/usr/bin/env python3
"""V210FORMWORDS: the words of the forms outside mechanics (cgos/src/lk_*.c; docs/FORMS.md).
    tests/v210formwordstest.py [-v] [--words]    --words: prints every look as it is
Each type a lk_*.c names: it has a look; every row of the form once, and none it hasn't; no name that is a bare letter; what it is, when,
one example; and, walking down every row in six languages, no name runs into its value and no sentence is cut (the simulator's fonts).
Prints 'passed N of M'."""
import glob, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import sciplay
V, WORDS = '-v' in sys.argv, '--words' in sys.argv
LANGS = ['', 'fr', 'es', 'pt', 'it', 'nl']
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print(('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else why))[:600])
clean = lambda t: re.sub(r'/\*.*?\*/', '', t, flags=re.S)
TYPES = ['XS_STAT'] + [t.strip() for t in clean(open('../src/x_solve.h').read()).split('enum { XS_STAT')[1].split('}')[0].split(',') if t.strip()]
MINE = [(1, n) for n in sorted({TYPES.index(t) for f in glob.glob('../src/lk_*.c') for t in re.findall(r'case (XS_\w+):', open(f).read())})]
MINE += [(2, int(n)) for n in re.findall(r'case (\d+):', open('../src/lk_form.c').read())]    # Formula Solver
def forms(script, **more):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='forms', SIM_TEXTLOG='1', SIM_SUBJ='maths,further', **{k: str(v) for k, v in more.items()})
    p = subprocess.run([sciplay.SIM], input=('\n'.join('\t'.join(map(str, l)) for l in script) + '\n').encode('latin-1'), capture_output=True, timeout=300, env=e)
    return p.returncode, p.stderr.decode('latin-1')
def one(j):
    e, n = j
    walk = 'DOWN ' * 24
    out = {l: forms([('open', e, n, 1), ('fields',), ('show', e, n, walk)], **({'SIM_LANG': l} if l else {})) for l in LANGS}
    return j, out
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8'))) as ex: results = list(ex.map(one, MINE))
for (engine, n), out in results:
    rc, t = out['']
    name = 'type %d %s' % (n, TYPES[n]) if engine == 1 else 'formula %d' % n
    head = re.search(r'(?m)^LOOK\t(.*)\t(.*)\t(.*)\t(.*)$', t)
    rows = [l.split('\t') for l in re.findall(r'(?m)^LOOKROW\t(.*)$', t)]
    nf = re.search(r'(?m)^LOOKEND\t(\d+)', t)
    check(name + ' has its look', head and rows and nf, (rc, t[-200:]))
    if not (head and rows and nf): continue
    if WORDS:
        print(name, head[1], '|', head[2], '|', head[3], '|', head[4])
        for r in rows: print('   ', ' | '.join(r))
    check(name + ': what it is, when, one example', all(len(x) > 12 for x in head.groups()[1:]), head.groups())
    fields = len(re.findall(r'(?m)^FIELD\t', t))
    ids = [int(r[0]) for r in rows]
    if engine == 2: fields = int(nf[1])      # (the Formula Solver lists its z too, which is only ever an answer)
    check(name + ': every row of the form, once', len(set(ids)) == len(ids) == fields and all(i < int(nf[1]) for i in ids), (ids, fields, nf[1]))
    for r in rows:
        f, flags, words, sym, says = r[:5]
        check(name + ' row %s: words, not a letter' % f, len(re.sub(r'[^A-Za-z]', '', words)) >= 2, words)
        check(name + ' row %s: a sentence' % f, len(says) > 3 and says != words, says)
    for l, (rc, t) in out.items():
        bad = sorted({x for x in t.split('\n') if x[:5] == 'OVER ' and x[5:] or x[:4] == 'CUT '})
        check(name + ' fits, ' + (l or 'en'), rc == 0 and not bad, (rc, bad[:5]))
# filled in, and its answer: the forms' questions of v210forms_cases.py
from v210forms_cases import CASES
def filled(j):
    c, l = j
    script = [('open', 1, c[1], 1)] + [('set', i, v) for i, v in sorted(c[3].items(), key=lambda q: (q[1][:1] != '#', q[0]))] + [('show', 1, c[1], 'DOWN ' * 24 + 'NEXTTAB')]
    return c, l, forms(script, **({'SIM_LANG': l} if l else {}))
jobs = [(c, l) for c in CASES if c[0] == 1 and (1, c[1]) in MINE and c[2] == 0 and len(c) < 5 for l in LANGS]
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8'))) as ex: outs = list(ex.map(filled, jobs))
for c, l, (rc, t) in outs:
    bad = sorted({x for x in t.split('\n') if x[:5] == 'OVER ' and x[5:] or x[:4] == 'CUT ' and x[4:11] != 'Under 1' and not l})
    check('filled: type %d %s, %s %s' % (c[1], TYPES[c[1]], l or 'en', c[3]), rc == 0 and not bad, (rc, bad[:4]))
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
