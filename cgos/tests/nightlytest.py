#!/usr/bin/env python3
"""V210NIGHTLY: the search for wrong answers (nightly.py, nightly_kinds.py, .github/workflows/nightly.yml) is right itself.

1. kinds    three fixed questions of every kind: none is called wrong, one at least is found right
2. lies     the same answers with a number changed: caught. This is what a new kind has to pass
3. forms    right answers written another way pass; wrong ones that look alike don't
4. broken   a simulator that crashes, never ends or answers wrongly on some questions: each found once, the rest of the batch looked at, made
            smaller, the same with "again"; the known ones; several machines' files as one; the page
5. mended   what it found and was mended: the answers and lines as they should be
6. workflow only free machines, nothing of CASIO's, read only, actions pinned, an end to every job
    nightlytest.py [-v]
Needs SymPy (CG_VENV)."""
import contextlib, io, json, os, re, shutil, stat, sys, tempfile
import scratch
from concurrent.futures import ProcessPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '.')
import nightly as N
from nightly_kinds import KINDS
VERB = '-v' in sys.argv
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:600] if not ok else ''))


#--- 1, 2: questions, and their answers with a number changed
def up(s, k):
    """the k-th number of s, 1 more in its first figure (9: 1 less); None: it has none"""
    m = list(re.finditer(r'\d+', s))
    if k >= len(m): return None
    i = m[k].start()
    return s[:i] + ('8' if s[i] == '9' else str(int(s[i]) + 1)) + s[i + 1:]
def lies(q, a):
    if q['way'] == 'cas':
        for k in range(4):
            t = a['text'] and up(a['text'], k)
            if t: yield dict(a, text=t, rows=[])
        for k in range(4):
            t = up(a['shown'], k)
            if t: yield dict(a, shown=t, shown_plain=up(a.get('shown_plain') or '', k) or t, rows=[])
    elif q['way'] == 'eval': yield dict(a, re=a['re'] + 0.01, shown=up(a['shown'], 0) or a['shown'])
    elif q['way'] == 'value': yield dict(a, rows=[(ok, v + 0.01) for ok, v in a['rows']])
    else:
        for i, (n, s, v) in enumerate(a['ans']):
            for j in {0, max(0, len(re.findall(r'\d+', s)) - 1)}:
                t = up(s, j)
                if t: yield dict(a, ans=a['ans'][:i] + [(n, t, None)] + a['ans'][i + 1:], rows=[])
def kind(name):
    N.standin()
    ss = ['test-%d' % i for i in range(3)]
    qs = [N.question(name, s) for s in ss]
    out, caught = [], [0, 0]
    for s, (p, q), (a, end) in zip(ss, qs, N.ask([q for _, q in qs])):
        v = N.judge(name, p, q, a, end)
        out.append((v, N.typed(q), N.said(a, end)))
        if v[0] != 'ok': continue
        for l in lies(q, a):
            caught[1] += 1; caught[0] += N.judge(name, p, q, l, None)[0] == 'wrong'
            if caught[0] and caught[1] > 5: break
    return name, out, caught


def main():
    N.standin()
    # (working: its answers are lines, broken ones are in part 3)
    with ProcessPoolExecutor(int(os.environ.get('CG_QUICK_JOBS', 6))) as ex:
        for name, out, caught in ex.map(kind, KINDS):
            check(name + ': no right answer called wrong', all(o[0][0] != 'wrong' for o in out), [o for o in out if o[0][0] == 'wrong'])
            check(name + ': it can tell that one is right', any(o[0][0] == 'ok' for o in out), out)
            if name != 'working': check(name + ': a changed number is caught', caught[0], caught)

    #--- 3. by hand: (kind, the question's numbers, the answer as text, what the verdict should be)
    sq, two_x, one = ('^', 'x', 2), ('*', 2, 'x'), ('/', ('+', ('*', -1, 'x'), 4), ('+', ('*', -1, 'x'), 4))
    def said(text, shown='', rows=()): return dict(shown=shown or text or '', text=text, notes='', rows=list(rows))
    for name, p, a, want in (
            ('diff', (('*', sq, ('sin', 'x')), 1), said('x*(2*sin(x)+x*cos(x))'), 'ok'), ('diff', (('*', sq, ('sin', 'x')), 1), said('2*x*cos(x)'), 'wrong'),
            ('integral', (('*', ('sin', 'x'), ('cos', 'x')),), said('-cos(2*x)/4'), 'ok'), ('integral', (('*', ('sin', 'x'), ('cos', 'x')),), said('sin(x)^2/2'), 'ok'),
            ('integral', (('*', ('sin', 'x'), ('cos', 'x')),), said('cos(x)^2/2'), 'wrong'), ('definite', (sq, 0, 1), said('3^(-1)'), 'ok'), ('definite', (sq, 0, 1), said('0.33'), 'wrong'),
            ('inequality', (one, 'x', '<'), said('[1<x<4,x>4]'), 'ok'), ('inequality', (one, 'x', '<'), said('x>1'), 'wrong')):       # ((4-x)/(4-x) has no value at 4)
        q = KINDS[name].ask(p)
        check('%s %s: %s is %s' % (name, N.typed(q), a['text'], want), N.judge(name, p, q, a, None)[0] == want, N.judge(name, p, q, a, None))
    import nightly_kinds as nk
    for l, bad in (('E(X^(2)) = -4^(2)*(1)/(2)+(-2)^(2)*(1)/(2) = 10', True), ('E(X^(2)) = (-4)^(2)*(1)/(2)+(-2)^(2)*(1)/(2) = 10', False), ('2+3 = 5', False), ('2+3 = 6', True), ('so x = 2 or x = 3', False)):
        check('a line of Working: ' + l, bool(nk.false_line(l)) == bad, nk.false_line(l))

    #--- 4. a broken simulator
    tmp, real, known = tempfile.mkdtemp(prefix='nightly'), N.SIM, N.KNOWN
    try:
        def fake(body):
            p = tmp + '/sim'
            with open(p, 'w') as f: f.write('#!/bin/bash\n%s\nexec "%s" "$@"\n' % (body, real))
            os.chmod(p, stat.S_IRWXU); N.SIM = p
        N.HANG = 2
        seeds = ['fake-%d' % i for i in range(8)]
        typed = [N.typed(N.question('diff', s)[1]) for s in seeds]
        word = next(w for w in ('ln(', 'cos(', 'sin(', 'e^(', 'sqrt(') if 0 < sum(w in t for t in typed) < 5)
        hit = sum(word in t for t in typed)
        job = ('diff', seeds, 15, float('inf'))
        found = {}
        for what, body, fault in (('crash', 'kill -SEGV $$', 'it crashes'), ('hang', 'while :; do :; done', 'it never ends'),
                                  ('lie', '"%s" "$@" 2>&1 >/dev/null | sed "s/^    = .*/    = 7*x^5/" >&2; exit 0' % real, "not the derivative")):
            if what == 'hang': job = ('diff', [s for s, t in zip(seeds, typed) if word in t][:1] + [s for s, t in zip(seeds, typed) if word not in t][:2], 5, float('inf'))
            fake('case "$*" in *"%s"*) %s;; esac' % (word, body))
            if what == 'lie':       # (question by question: a batch with a lie in it is one that isn't by itself)
                job = ('diff', [s for s, t in zip(seeds, typed) if word in t], 15, float('inf'))
            _, n, _, fs = N.look(job)
            w = [t for s, t in zip(seeds, typed) if s in job[1] and word in t]
            check(what + ': every question that has it is found, and no other', n['wrong'] == len(w) == len(fs) and n['asked'] == len(job[1]), (n, len(w), len(fs)))
            check(what + ': what is wrong', fs and (fs[0]['fault'] == fault or what == 'lie'), fs and fs[0]['fault'])
            check(what + ': made smaller', fs and all(len(f['typed']) <= len(f['asked']) and word in f['typed'] for f in fs) and (what == 'hang' or any(len(f['typed']) < len(f['asked']) for f in fs)), [(f['asked'], f['typed']) for f in fs])
            check(what + ': a command to see it by hand', fs and all('sim/build/sim' in f['by_hand'] for f in fs))
            found[what] = fs
        out = io.StringIO()
        with contextlib.redirect_stdout(out): r = N.again(found['lie'][0]['seed'], 'diff')
        check('again: the same question, wrong again', r and 'asked:    ' + found['lie'][0]['asked'] in out.getvalue() and 'smallest:' in out.getvalue(), out.getvalue())
        N.SIM = real
        with contextlib.redirect_stdout(io.StringIO()): r = N.again(found['lie'][0]['seed'], 'diff')
        check('again: right with the real one', not r)
        # the files
        def res(part, fs): return dict(seed='s', parts=[part], minutes=1, commit='c', kinds=dict(diff=dict(asked=4, ok=4 - len(fs), wrong=len(fs), cant=0, unsure=0, secs=1.0)), why={'diff': {'cant: x': 1}}, findings=fs)
        for i, k in ((1, 'crash'), (2, 'lie'), (3, 'lie')): json.dump(res(i, found[k]), open('%s/%d.json' % (tmp, i), 'w'))
        m = N.merge([tmp + '/%d.json' % i for i in (1, 2, 3)])
        N.KNOWN = tmp + '/known.txt'
        text, new = N.page([m])
        causes = {f['cause'] for k in ('crash', 'lie') for f in found[k]}
        check('several machines: the sums', m['parts'] == [1, 2, 3] and m['kinds']['diff']['asked'] == 12 and m['why']['diff']['cant: x'] == 3, m['kinds'])
        check('the page: each cause once', set(new) == causes and all(text.count('cause:   ' + c + '\n') == 1 for c in causes) and '%d new wrong answer' % len(causes) in text, text)
        with open(N.KNOWN, 'w') as f: f.write('# a comment\n\ndiff|it_crashes|*  the made up crash\n')
        text, new = N.page([m])
        check('a known one is not new, and its reason is there', set(new) == {f['cause'] for f in found['lie']} and 'the made up crash' in text, new)
        with open(N.KNOWN, 'a') as f: f.write('diff|*  all of them\n')
        text, new = N.page([m])
        check('all known: nothing new', not new and text.startswith('## Nothing new'), text[:200])
    finally: N.SIM, N.KNOWN, N.HANG = real, known, 20; shutil.rmtree(tmp)
    with open(N.KNOWN, encoding='utf-8') as f: l = [l for l in f.read().split('\n') if l and l[0] != '#']
    check('nightly-known.txt: every line says why', all('  ' in i and i.split('|')[0] in KINDS and len(i.partition('  ')[2]) > 10 for i in l), l)
    a, b = N.question('trig', 'same-1'), N.question('trig', 'same-1')
    check('a seed gives the same question', a == b and a != N.question('trig', 'same-2'))

    #--- 5. what it found, mended
    def rows(*cmds): return N.ask([dict(way='cas', q=c) for c in cmds])
    r = rows('integrate(x^(2)ln(x),0,4)', 'integrate((x+5)e^(~3x),1,4)')[1][0]
    check('F(x) has nothing of the integral before it', r['rows'] and not any('F(x)' in l and '+1/3' in l.replace(' ', '') or re.search(r'F\(x\)=[-~]5\(x', l) for l in r['rows']), r['rows'])
    alone = rows('integrate((x+5)e^(~3x),1,4)')[0][0]
    check('... it says the same as by itself', r['rows'] == alone['rows'] and r['text'] == alone['text'], (r['rows'], alone['rows']))
    from sympy import Eq, Rational, S, simplify, symbols
    x, Y = symbols('x Y')
    for c, want in (('dsolve(sqrt(Y),0,1)', x ** 2 / 4 + x + 1), ('dsolve(2sqrt(Y),0,4)', (x + 2) ** 2), ('dsolve(2x*sqrt(Y),1,4)', (x ** 2 / 2 + Rational(3, 2)) ** 2), ('dsolve(x/Y,0,2)', None), ('dsolve(Y^(2),0,1)', 1 / (1 - x))):
        a = rows(c)[0][0]
        t = a['text'] or ''
        if want is None: ok = t.count('==') == 1
        else: ok = t.count('==') == 1 and simplify(S(t.split('==')[1], locals=dict(x=x, Y=Y)) - want) == 0
        check(c + ': the branch through the point', ok, a)
    def form(n, f, **k): return N.ask([dict(way='form', n=n, f=f, **k)])[0][0]
    a = form(127, {0: '~4,~2', 1: '((1)/(2)),((1)/(2))'})
    l = [l for l in a['rows'] if l.startswith('E(X^(2))')]
    check('E(X²) with a value below 0: (-4)²', any('(-4)^(2)' in i for i in l) and not any(nk.false_line(i) for i in a['rows']), a['rows'])
    a = form(75, {0: '#1', 1: 'sin(x)', 2: '1', 3: '4'}, rad=True)
    check('a mean value: the whole integral over b-a', any(re.search(r'\(cos\(1\)-cos\(4\)\)/3', i) for i in a['rows']) and not any(nk.false_line(i) for i in a['rows']), a['rows'])

    #--- 6. the workflow
    Y1, Y2 = (open('../../.github/workflows/' + f, encoding='utf-8').read() for f in ('nightly.yml', 'build.yml'))
    code = '\n'.join(l.split(' #')[0] for l in Y1.split('\n') if not l.strip().startswith('#'))
    uses = re.findall(r'uses: (\S+)', code)
    check('actions: pinned to a commit, the ones build.yml has', uses and all(re.fullmatch(r'actions/[\w/-]+@[0-9a-f]{40}', u) for u in uses) and {u.split('@')[1] for u in uses} <= set(re.findall(r'@([0-9a-f]{40})', Y2)), uses)
    jobs = re.split(r'\n  (?=[a-z]\w*:\n)', code.split('\njobs:')[1])[1:]
    check('only the free standard machines', set(re.findall(r'runs-on: (.*)', code)) == {'ubuntu-24.04'} and len(re.findall('runs-on:', code)) == len(jobs), jobs)
    ends = [int(m) for m in re.findall(r'timeout-minutes: (\d+)', code)]
    check('every job has an end, 25 minutes at most', len(ends) == len(jobs) and max(ends) <= 25, ends)
    check('it may read and nothing else, no secrets', re.findall(r'permissions:\n((?:  .*\n)+)', code) == ['  contents: read\n'] and 'secrets' not in code and 'token' not in code.lower().replace('persist-credentials', ''))
    check('nothing kept of who checked out', code.count('persist-credentials: false') == sum('checkout@' in u for u in uses))
    check("nothing of CASIO's", not re.search(r'CG100_OS|get-os-image|cgemu|emulator|OS image', code))
    check('only in this repository, never two at once', "github.repository == 'PointOfPressure/cg100-plus'" in code and re.search(r'concurrency:\n  group: nightly\n  cancel-in-progress: false', code))
    m = re.search(r'--minutes (\d+)', code)
    check('the search ends well before its machine is stopped', m and int(m[1]) <= 19, m and m[0])
    n = re.search(r'part: \[(.*)\]', code)
    check('16 machines', n and [int(i) for i in n[1].split(',')] == list(range(1, 17)) and '/16' in code)
    check('nothing typed by a person goes into a script unquoted', not re.search(r'run:[^\n]*\$\{\{ *(inputs|github\.event)', code) and not re.search(r'\n          [^\n]*\$\{\{ *(inputs|github\.event)[^\n]*\}\}(?=[^\n]*\n)', re.sub(r'env:\n(?:          \w+: .*\n)+', '', code)))
    print('passed %d of %d' % (passed, total))
    return passed != total


if __name__ == '__main__': sys.exit(main())
