#!/usr/bin/env python3
"""V210GHFAST: what GitHub says about a change comes fast and is right.
  score      a check that fails is seen although the suite got new ones that pass (score.py)
  plan       the parts have every suite once, about as much each, by the seconds measured there if there are any (public.py)
  page       its first three lines say what is wrong, where, and what to do, for each way a run can end
  join       what is kept of a push is whole, or it is not kept
  landing    what a landing asks before it pushes: the suites' settings are the same here and there, the quick ones run whatever changed, in time (V210GHRED)
  build      ci-build.sh says in one line why something does not build
  rules      the workflow keeps to AGENTS.md: free machines, read only, actions pinned to a commit, an end for every job
    tests/v210ghfasttest.py [-v]"""
import scratch
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(HERE + '/../..')
sys.path.insert(0, HERE)
import public as P
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or '-v' in sys.argv: print('ok  ' if ok else 'FAIL', name, '' if ok else str(info)[:600])


T = tempfile.mkdtemp()
def put(name, text):
    p = os.path.join(T, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w') as f: f.write(text)
    return p


# ---- score
def score(said, base='a 5 5\n'):
    put('s/baseline.txt', base); put('s/out/a.txt', said)
    p = subprocess.run([sys.executable, HERE + '/score.py', 'a'], cwd=T + '/s', env={k: v for k, v in os.environ.items() if k != 'SCORE_OUT'}, capture_output=True, text=True)
    return p.returncode, p.stdout
for what, said, base, bad in (('as it was', 'passed 5 of 5', 'a 5 5\n', 0), ('more, all pass', 'passed 9 of 9', 'a 5 5\n', 0), ('more, and one fails', 'passed 8 of 9', 'a 5 5\n', 1), ('one fails', 'passed 4 of 5', 'a 5 5\n', 1),
                              ('one that may fail does', 'passed 6 of 7', 'a 4 5\n', 0), ('two do, one may', 'passed 6 of 8', 'a 4 5\n', 1), ('fewer checks', 'passed 4 of 4', 'a 5 5\n', 1),
                              ('skipped ones', 'skipped 3: no frames\npassed 2 of 2', 'a 5 5\n', 0), ('skipped ones, and one fails', 'skipped 3: no frames\npassed 1 of 2', 'a 5 5\n', 1)):
    r, out = score(said, base)
    check('score: %s: %s' % (what, 'FAIL' if bad else 'fine'), r == bad and ('FAIL' in out) == bool(bad), out)

# ---- plan
wf = open(ROOT + '/.github/workflows/build.yml').read()
N = int(re.search(r'public\.py plan (\d+)', wf)[1])
names = [n for n in P.theirs() if n not in P.CHECKING]
rec = P.recorded()
parts = P.plan(names, N)
check('plan: every suite once', sorted(sum(parts, [])) == sorted(names) and len(parts) == N)
load = [sum(rec.get(s, (0, 0, 30))[2] for s in p) for p in parts]
longest = max(rec[s][2] for s in names if s in rec)
check('plan: no part is a tenth longer than the shortest, or it is one suite', max(load) <= max(1.1 * min(load) + 5, longest), load)
check('plan: no suite is so long that it alone sets the time (split it, or make it cheaper)', longest <= 1.5 * sum(load) / N, (longest, sum(load) / N))
took = {n: 10 for n in names[:-1]}
took[names[0]] = 400
p2 = P.plan(names, 4, took)
check('plan: by the seconds of an earlier run, a new suite too', [names[0]] == next(p for p in p2 if names[0] in p)[:1] and sorted(sum(p2, [])) == sorted(names), [len(p) for p in p2])
check('plan: those of the checking simulator are named, and are suites', all(n in P.full() for n in P.CHECKING) and '--checking' in wf)
r = subprocess.run([sys.executable, HERE + '/public.py', 'plan', str(N), T + '/plan.json', T + '/none.json'], capture_output=True, text=True)
check('plan: without an earlier run', r.returncode == 0 and json.load(open(T + '/plan.json')) == parts, r)

# ---- page
some = [n for n in P.theirs() if n in rec][:3]
def res(**bad):
    r = {n: {'passed': rec[n][0], 'total': rec[n][0] + rec[n][1], 'secs': 1, 'said': []} for n in P.theirs() if n in rec}
    for i, v in bad.items(): r[some[int(i[1:])]].update(v)
    return r
def page(now, before=None, main=False):
    a = put('now.json', json.dumps(now)); b = before and put('before.json', json.dumps(before))
    text, bad, mine = P.report([a], b, main)
    return [l for l in text.split('\n') if l][:3], bad, mine, text
less = dict(passed=rec[some[0]][0] - 1, said=['FAIL the roots of x^2-1: 2, want 1', 'FAIL another', 'exit 1'])
l, bad, mine, text = page(res())
check('page: all well', l[0].startswith('## Green') and not bad and not mine, l)
l, bad, mine, text = page(res(_0=less), res())
check('page: a suite got worse: which', l[0] == '## Red: %s got worse' % some[0] and bad, l)
check('page: ... what it says', l[1] == '**What:** `the roots of x^2-1: 2, want 1`', l)
check('page: ... what to do, with the command', l[2].startswith('**What to do:**') and 'run.sh --public %s' % some[0] in l[2], l)
check('page: ... before and now', 'Before this change: %d pass' % rec[some[0]][0] in text and 'Now %d pass' % (rec[some[0]][0] - 1) in text, text[:900])
l, bad, mine, text = page(res(_0=less))
check('page: nothing known of the commit before: said so, and red', bad and 'Before this change: not known' in text, l)
l, bad, mine, text = page(res(_0=less), res(_0=less))
check('page: red before already, a pull request: green, and it says what was', not bad and l[0].startswith('## Green') and some[0] in l[1] and 'the roots' in l[1] and 'nothing' in l[2], l)
l, bad, mine, text = page(res(_0=less), res(_0=less), True)
check('page: ... on main: still red', bad and not mine and l[0].startswith('## Still red') and 'run.sh --public' in l[2], l)
l, bad, mine, text = page(res(_0=less, _1=less | dict(passed=0)), res(_0=less))
check('page: one old, one new: the new one first, the old one apart', bad and l[0] == '## Red: %s got worse' % some[1] and "Not this change's fault" in text, l)
now = res(); del now[some[2]]
l, bad, mine, text = page(now, res())
check('page: a machine stopped: run it again', bad and not mine and 'not every suite ran' in l[0] and some[2] in l[1] and 'Re-run' in l[2], l)
l, bad, mine, text = page(res(_0=dict(passed=None, total=None, said=['Traceback', 'ValueError: 3'])), res())
check('page: a suite that died: its last line', bad and l[1] == '**What:** `ValueError: 3`', l)
l, bad, mine, text = page(res(_0=dict(left=['x.tmp'])), res())
check('page: a suite that left a file: which', bad and 'x.tmp' in l[1], l)
l, bad, mine, text = page(res(_0=dict(passed=rec[some[0]][0] - 1, said=['FAIL a `b` c' * 90])), res())
check('page: the three lines stay lines', all(len(x) < 420 for x in l) and l[1].count('`') == 2, l)
os.environ['GITHUB_ACTIONS'] = 'true'
put('now.json', json.dumps(res(_0=dict(passed=0, said=['FAIL 50% of\n::add-mask::x']))))
e = io.StringIO()
with contextlib.redirect_stderr(e), contextlib.redirect_stdout(io.StringIO()): bad = P.cli('report', [T + '/now.json'])
check('page: the note beside the job: one line, no command of the test\'s in it', bad and e.getvalue() == '::error title=%s got worse::50%%25 of ::add-mask::x\n' % some[0], repr(e.getvalue()))

# ---- join
now = res(); a = put('r1.json', json.dumps(dict(list(now.items())[:50]))); b = put('r2.json', json.dumps(dict(list(now.items())[50:])))
def join(*f): return subprocess.run([sys.executable, HERE + '/public.py', 'join', *f, '--out', T + '/k/results.json'], capture_output=True, text=True).returncode
check('join: a part is missing: nothing is kept', join(a) == 1 and not os.path.exists(T + '/k/results.json'))
new = [n for n in P.theirs() if n not in rec]
if new: put('r3.json', json.dumps({n: dict(passed=1, total=1, secs=1, said=[]) for n in new}))
check('join: all of them', join(a, b, *([T + '/r3.json'] if new else [])) == 0 and set(json.load(open(T + '/k/results.json'))) >= set(now))

# ---- landing
put('q/run.sh', 'export SIM_VANILLA=1   # x\nexport SIM_LINES=1        # y\nexport SIM_NEW=7\n'); put('q/public.txt', '')
class Stop(Exception): pass
def seen(tests):
    """the environment public.py gives the suites in that folder"""
    got = {}
    def popen(cmd, env=None, **k): got.update(env); raise Stop
    keep = P.subprocess.Popen, P.subprocess.run
    P.subprocess.Popen, P.subprocess.run = popen, lambda *a, **k: subprocess.CompletedProcess(a, 0, '', '')
    os.environ['SIM_SMOOTHTEXT'] = '9'
    put('q/zz.py', '')
    try: P.suites_in(tests, ['zz' if tests.endswith('/q') else 'v210ghfasttest'], T + '/own')
    except Stop: pass
    finally: P.subprocess.Popen, P.subprocess.run = keep; del os.environ['SIM_SMOOTHTEXT']
    return {k: v for k, v in got.items() if k.startswith('SIM_')}
check('landing: the suites get run.sh\'s settings there too, a new one as well', seen(T + '/q') == {'SIM_VANILLA': '1', 'SIM_LINES': '1', 'SIM_NEW': '7'}, seen(T + '/q'))
said = dict(re.findall(r'^export (SIM_\w+)=(\S+)', open(HERE + '/run.sh').read(), re.M))
check('landing: ... those of the real one', len(said) >= 4 and seen(HERE) == said, (seen(HERE), said))      # (casiofont: no Smooth Text to turn off here)
def landing(changed, bad=(), landing=True):
    """(which suites it runs, how many are worse, what it says) when these files changed and these suites get worse"""
    ran = []
    def run(names):
        ran.extend(names)
        return {n: dict(passed=rec[n][0] - (n in bad), total=sum(rec[n][:2]), secs=1, said=['FAIL the row']) if n in rec else dict(passed=1, total=1, secs=1, said=[]) for n in names}
    keep = P.run, P.groups.changed
    P.run, P.groups.changed = run, lambda b: changed
    o = io.StringIO()
    try:
        with contextlib.redirect_stdout(o): n = P.touched('x', landing)
    finally: P.run, P.groups.changed = keep; os.environ.pop('SUITE_LAST_START', None)
    return ran, n, o.getvalue()
two = ['v110filestest', 'v110mergetest']
ran, n, o = landing(['cgos/src/sysapp.c'], two)
check('landing: a row more in a menu breaks suites that nobody edited: they run, and it says so', set(two) <= set(ran) and n == 2 and all('GITHUB WILL BE RED for ' + s in o for s in two) and 'the row' in o, (n, o))
check('landing: all well: nothing is said', landing(['cgos/src/sysapp.c'])[1:] == (0, ''), landing(['cgos/src/sysapp.c'])[1:])
big = max((n for n in P.theirs() if n in rec), key=lambda n: rec[n][2])
mid = next(n for n in P.theirs() if n in rec and P.QUICK < rec[n][2] <= P.LONG and n not in P.CHECKING)
check('landing: an edited suite runs first; the longest is GitHub\'s, but a job hears about it', landing(['cgos/tests/%s.py' % mid])[0][0] == mid and big not in landing(['cgos/tests/%s.py' % big])[0]
      and big in landing(['cgos/tests/%s.py' % big], landing=False)[0])
check('landing: what always runs is a minute of this PC\'s time', sum(rec[n][2] for n in landing([])[0] if n in rec) < 24 * 60 and len(landing([])[0]) > 100, sum(rec[n][2] for n in landing([])[0] if n in rec))
for n in 'abc': put('r/%s.py' % n, 'import time; time.sleep(1.2); print("passed 1 of 1")')
os.makedirs(T + '/r/out', exist_ok=True)
r = subprocess.run([sys.executable, HERE + '/runsuites.py', 'a', 'b', 'c'], cwd=T + '/r', env=dict({k: v for k, v in os.environ.items() if k not in ('SCORE_OUT', 'CG_TESTED_DIR')}, CG_QUICK_JOBS='1', SUITE_LAST_START='0.6'))
check('landing: no suite is started when the time is over, the one that runs ends', r.returncode == 0 and [l.split()[0] for l in open(T + '/r/out/cpu.txt')] == ['a'], open(T + '/r/out/cpu.txt').read())
part = put('part.json', json.dumps({some[0]: res()[some[0]]}))
with contextlib.redirect_stdout(io.StringIO()): whole, few = P.cli('report', [part]), P.cli('report', [part, '--some'])
check('landing: a page of some suites does not miss the others', whole and not few, (whole, few))

# ---- build
def build(sim='exit 0', cg='echo x > cgos/CGOS.g3a', src='printf("%d", 1);'):
    shutil.rmtree(T + '/b', True)
    for n, s in (('b/cgos/sim/build.sh', sim), ('b/build.sh', 'cd "$(dirname "$0")"; ' + cg)): os.chmod(put(n, '#!/bin/sh\n%s\n' % s), 0o755)
    put('b/cgos/src/a.c', src + '\n'); put('b/lib/a.h', '\n'); put('b/tools/x', '')
    shutil.copy(ROOT + '/tools/ci-build.sh', T + '/b/tools/ci-build.sh')
    p = subprocess.run([T + '/b/tools/ci-build.sh'], env=dict(os.environ, GITHUB_OUTPUT=T + '/b/said'), capture_output=True, text=True)
    return p.returncode, open(T + '/b/said').read() if os.path.exists(T + '/b/said') else ''
check('build: both build', build() == (0, ''), build())
for what, a, want in (('the simulator', dict(sim='echo making; echo "../src/a.c:3:5: error: expected x" >&2; echo "2 errors generated"; exit 1'), 'said=the simulator: ../src/a.c:3:5: error: expected x\n'),
                      ('the add-in', dict(cg='echo "a.c:9: undefined reference to foo"; exit 2'), 'said=the add-in: a.c:9: undefined reference to foo\n'),
                      ('over 2 MiB', dict(cg='truncate -s 2097153 cgos/CGOS.g3a'), 'over 2 MiB'), ('at 2 MiB', dict(cg='truncate -s 2097152 cgos/CGOS.g3a'), None),
                      ('a star in printf', dict(src='snprintf(b, 9, "%.*s", n, s);'), 'a star in printf')):
    r, said = build(**a)
    check('build: %s: said in one line' % what, r == 0 and not said if want is None else r == 1 and want in said and said.count('\n') == 1, (r, said))

# ---- rules
code = '\n'.join(re.sub(r'(^|\s)#.*', '', l) for l in wf.split('\n'))
uses = re.findall(r'uses: (\S+)', code)
check('rules: every action is pinned to a commit', uses and all(re.fullmatch(r'actions/[\w/-]+@[0-9a-f]{40}', u) for u in uses), uses)
jobs = re.split(r'\n  (?=[\w-]+:\n)', code[code.index('\njobs:'):])[1:]
check('rules: free machines only, and an end for each job', len(jobs) == 4 and all(re.search(r'runs-on: ubuntu-24\.04\n', j) and re.search(r'timeout-minutes: \d\d\n', j) for j in jobs), len(jobs))
check('rules: read only, no secrets, nothing that gives a fork more', re.findall(r'permissions:\n((?: +.*\n)+)', code) == ['  contents: read\n'] and 'secrets' not in code and 'pull_request_target' not in code and 'token' not in code)
check('rules: nothing of CASIO\'s is named', not re.search(r'CG100_OS|os-image|os-2|states|emustore|cgemu|get-os', code))
check('rules: a newer push stops the older run in a pull request, on main never', "cancel-in-progress: ${{ github.event_name == 'pull_request' }}" in code and 'github.event.pull_request.number || github.sha' in code)
check('rules: only main keeps results and compiled files for others', all("github.event_name == 'push'" in s for s in re.split(r'\n      - ', code) if 'cache/save@' in s))
req = open(ROOT + '/tools/ci-python.txt').read()
check('rules: every Python package has its number and its checksum', all(re.fullmatch(r'\w+==[\d.]+ --hash=sha256:[0-9a-f]{64}', l) for l in req.split('\n') if l and l[0] != '#'))
print('v210ghfasttest: passed %d of %d' % (passed, total))
