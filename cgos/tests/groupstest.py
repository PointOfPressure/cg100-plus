#!/usr/bin/env python3
"""Which suites a change gets (groups.txt, groups.py) and that run.sh keeps to it.

  1. the list    every suite that uses the emulator is in groups.txt; no path in it has gone stale
  2. the choice  made-up changes in a small copy of the repository: docs, maths, calculator-only code, lib/, a slow suite's own subject, its
                 test files, a file nobody knows
  3. run.sh      with stand-in suites: --touched runs what it should, a failure is FAIL, a tree that passed is not run twice, a missing
                 build stops it; two full runs at once: the second waits, asleep, and then has nothing left to do
    python3 tests/groupstest.py [-v]"""
import os, re, shutil, subprocess, sys, tempfile, time
import scratch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import groups as G
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('ok  ' if ok else 'FAIL', name, '' if ok else info)


# ---- 1. the list
files = [f for f in G.git('ls-files', '-co', '--exclude-standard').split('\n') if f]
known = G.suites()
emulated = [s for s in known if re.search(r"^\s*(?:import|from) (?:emustore|v101emu|v200animemu)\b|\bcgemu\b.*[-]states|emu[_]go", G.text(s), re.M)]
check('every suite that uses the emulator is a slow one', set(emulated) <= set(G.SLOW), set(emulated) - set(G.SLOW))
check('every slow suite is in baseline.txt', set(G.SLOW) <= set(known), set(G.SLOW) - set(known))
check('there are quick ones left', len(known) - len(G.SLOW) > 100, len(known))
for k, v in G.R.items():
    if k == 'macros': continue
    old = [p for p in v if not G.fnmatch.filter(files, p.lstrip('+'))]
    check('%s: its paths are there' % k, not old, old)
check('every slow suite has its file', not [s for s in G.SLOW if not G.text(s)])
names = [f for f in files if re.match(r'cgos/tests/[^/]+\.(py|sh)$', f) and f[11:] not in ('groupstest.py', 'scratch.py')]
bad = [f for f in names if re.search(r"""(?<![\w.~}])/tmp/|['"]/tmp|['"]/dev/shm['"]""", '\n'.join(l.split('#')[0] for l in open(G.ROOT + '/' + f, encoding='utf-8')))]
check('no test names /tmp or /dev/shm itself: import scratch', not bad, bad)
bad = [f for f in names if re.search(r'mkdtemp|mkstemp|NamedTemporary', G.text(f[11:-3])) and not re.search(r'^\s*import scratch\b', G.text(f[11:-3]), re.M) and f[11:] not in ('runsuites.py', 'public.py')]
check('whoever makes temporary files has them deleted: import scratch', not bad, bad)

# ---- 2. the choice
T = tempfile.mkdtemp(prefix='groupstest-')
env = {k: v for k, v in os.environ.items() if not k.startswith(('CG_', 'GIT_'))}
env.update(HOME=T, GIT_AUTHOR_NAME='t', GIT_COMMITTER_NAME='t', GIT_AUTHOR_EMAIL='t', GIT_COMMITTER_EMAIL='t')


def sh(cwd, *a, **e): return subprocess.run(a, cwd=cwd, env=dict(env, **e), capture_output=True, text=True)


def put(root, name, text):
    p = os.path.join(root, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w') as f: f.write(text)


def repo(name, more):
    """a small repository with this folder's tests in it"""
    r = os.path.join(T, name)
    os.makedirs(r + '/cgos/tests')
    for f in os.listdir(HERE):
        if f.endswith(('.py', '.txt', '.sh')) and os.path.isfile(HERE + '/' + f): shutil.copy(HERE + '/' + f, r + '/cgos/tests')
    for f, t in more.items(): put(r, f, t)
    sh(r, 'git', 'init', '-q', '-b', 'main')
    save(r)
    sh(r, 'git', 'checkout', '-q', '-b', 'job')
    return r


def save(r): sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'x')


SRC = 'int f(void)\n{\n    return 1;\n}\n#ifndef M2_HOST\nint g(void) { return 2; }\n#endif\n#ifdef M2_HOST\nint h(void) { return 3; }\n#else\nint h(void) { return 4; }\n#endif\n'
r = repo('a', {'cgos/src/calc.c': SRC, 'cgos/src/theme.c': SRC, 'cgos/src/keywait.c': SRC, 'lib/keys.c': SRC, 'docs/a.md': 'a', 'cgos/CMakeLists.txt': 'a', 'strange.txt': 'a',
               'cgos/src/packed_assets.c': 'a', 'cgos/assets/a.png': 'a', 'cgos/tests/v1hw_ref/a.png': 'a', 'cgos/tests/calc_ref/a.png': 'a', 'cgos/sim/sim.c': 'a'})
FULL, FEW = set(G.SLOW), {'latetest'}          # (which goes with every source file)


def picks(*changes, commit=True):
    """the slow suites for these [(file, text)]; everything as it was afterwards"""
    for f, t in changes:
        if t is None: os.remove(os.path.join(r, f))
        else: put(r, f, t)
    if commit: save(r)
    p = sh(r + '/cgos/tests', sys.executable, 'groups.py', 'pick')
    q, s = p.stdout.split('--') if '--' in p.stdout else ('', p.stderr)
    sh(r, 'git', 'reset', '-q', '--hard', 'main'); sh(r, 'git', 'clean', '-fdq')
    return set(s.split()), set(q.split())


quick = {s for s in known if s not in G.SLOW}
got, q = picks()
check('nothing changed: the quick ones', not got and q == quick, (got, q ^ quick))
got, q = picks(('docs/a.md', 'b'))
check('a report: no more than that', not got and q == quick, got)
got = picks(('cgos/sim/sim.c', 'b'))[0]
check('the simulator: no emulator suite', got == FEW, got)
got = picks(('cgos/src/calc.c', SRC.replace('return 1', 'return 10')))[0]
check('maths the simulator compiles too: no slow one', got == FEW, got)
got = picks(('cgos/src/calc.c', SRC.replace('return 3', 'return 30')))[0]
check('code only the simulator has: no slow one', got == FEW, got)
got = picks(('cgos/src/calc.c', SRC.replace('return 2', 'return 20')))[0]
check('code only the calculator has (#ifndef M2_HOST): all', got == FULL, FULL - got)
got = picks(('cgos/src/calc.c', SRC.replace('return 4', 'return 40')))[0]
check('... or after #ifdef M2_HOST, #else: all', got == FULL, FULL - got)
got = picks(('cgos/src/calc.c', SRC.replace('#ifndef M2_HOST', '#if 1')))[0]
check('... or the #if itself: all', got == FULL, FULL - got)
for f in ('lib/keys.c', 'cgos/CMakeLists.txt', 'strange.txt'):
    got = picks((f, 'b'))[0]
    check('%s: all' % f, got == FULL, FULL - got)
got = picks(('new.xyz', 'b'))[0]
check('a new file nobody knows: all', got == FULL, FULL - got)
got = picks(('new.xyz', 'b'), commit=False)[0]
check('... not committed either', got == FULL, FULL - got)
got = picks(('strange.txt', None))[0]
check('... or gone: all', got == FULL, FULL - got)
got = picks(('cgos/src/theme.c', SRC.replace('return 1', 'return 10')))[0]
want = {s for s in G.SLOW if 'cgos/src/theme.*' in G.R[s]} | FEW
check('a slow suite\'s own subject: that suite', got == want and len(want) > len(FEW), got ^ want)
got = picks(('cgos/src/theme.c', SRC.replace('return 1', 'return 10')), ('cgos/src/calc.c', SRC.replace('return 1', 'return 10')), ('docs/a.md', 'b'))[0]
check('... with others beside it: the same', got == want, got ^ want)
got = picks(('cgos/tests/v1hw_ref/a.png', 'b'))[0]
check('the frames a slow suite compares with: that suite', got == {'v1hwtest'}, got)
got = picks(('cgos/tests/calc_ref/a.png', 'b'))[0]
check('... a quick one\'s: no slow one', not got, got)
got = picks(('cgos/tests/v1hwtest.py', open(HERE + '/v1hwtest.py').read() + '\n'))[0]
check('a slow suite\'s own file: that suite', got == {'v1hwtest'}, got)
got = picks(('cgos/tests/emustore.py', open(HERE + '/emustore.py').read() + '\n'))[0]
check('what the emulator suites share: all of those', got >= {'v101boottest', 'v103powertest', 'v200animtest', 'v1hwtest', 'v101tlbtest'}, got)
p = sh(r + '/cgos/tests', sys.executable, 'groups.py', 'pick', 'nosuchcommit')
check('nothing to compare with: every suite', set(p.stdout.split()) - {'--'} == set(known), p.stdout[-200:] + p.stderr[-200:])

# ---- 3. run.sh
ONE = 'import os, time\ntime.sleep(float(os.environ.get("NAP_%s", 0)))\nprint("passed %%d of 2" %% (1 if os.path.exists("%s.bad") else 2))\nif os.path.exists("%s.once"): os.rename("%s.once", "%s.did"); print("passed 1 of 2")\n'
stub = {'cgos/tests/%s.py' % n: ONE % ((n,) * 5) for n in ('aquick', 'bquick', 'aslow', 'bslow')}
stub.update({'cgos/tests/baseline.txt': ''.join('%s 2 2\n' % n for n in ('aquick', 'bquick', 'aslow', 'bslow')), 'cgos/sim/build.sh': '#!/bin/sh\n',
             'cgos/tests/groups.txt': 'all: lib/*\nnone: docs/*\nmacros: M2_HOST\naslow: cgos/src/a.c\nbslow: cgos/src/b.c\n',
             'cgos/src/a.c': 'int a;\n', 'cgos/src/b.c': 'int b;\n', 'cgos/src/c.c': 'int c;\n', 'docs/a.md': 'a', '.gitignore': '*.g3a\n*.CGP\nbuild-giac/\n*.bad\n*.once\n*.did\ncgos/tests/out\ncgos/tests/ref\ncgos/tests/sim\n__pycache__\n'})
r = repo('b', stub)
os.chmod(r + '/cgos/sim/build.sh', 0o755)
os.chmod(r + '/cgos/tests/run.sh', 0o755)
save(r)
sh(r, 'git', 'branch', '-f', 'main')
NOTES = T + '/notes'
run = lambda *a, **e: sh(r + '/cgos/tests', './run.sh', *a, **dict(dict(CG_TESTED_DIR=NOTES, CG_FULL_LOCK=T + '/full', CG_WAIT_LOG=T + '/log'), **e))
ran = lambda p: set(re.findall(r'^(\w+)\s+\d of \d', p.stdout, re.M))
last = lambda p: (p.stdout.strip().split('\n') or [''])[-1]
tree = lambda: sh(r, 'git', 'rev-parse', 'HEAD^{tree}').stdout.strip()


def builds():
    c = sh(r, 'git', 'rev-parse', '--short=9', 'HEAD').stdout.strip()
    put(r, 'cgos/.CGGIAC.CGP', 'x'); put(r, 'build-giac/of', c + '\n')
    for f in ('cgos/CGOS', 'cgos/CGOS-cmtest', 'hwbig/HwBig', 'hwbig/HwBigF'): put(r, f + '.g3a', 'xx CGBUILD:main-%s-1224-0900\0' % c)


p = run()
check('run.sh: without the builds a full run stops at once', p.returncode == 1 and last(p) == 'FAIL' and 'build.sh cgos' in p.stdout and not ran(p), p.stdout[-300:])
builds()
# after a release's tag git describe, and so the build's id, says v2.0.0-1-g<commit>; at the tag itself only v2.0.0
which = lambda i: [put(r, f + '.g3a', 'xx CGBUILD:main-%s-1224-0900\0' % i) for f in ('cgos/CGOS', 'cgos/CGOS-cmtest', 'hwbig/HwBig', 'hwbig/HwBigF')] and sh(r + '/cgos/tests', sys.executable, 'tested.py', 'builds')
sh(r, 'git', 'tag', 'v2.0.0')
old = sh(r, 'git', 'rev-parse', '--short=7', 'HEAD').stdout.strip()
p = which('v2.0.0')
check('a build of the tagged commit is of this code', p.returncode == 0 and not p.stdout, p.stdout + p.stderr)
put(r, 'cgos/src/a.c', 'int a2;\n'); save(r); builds()
p = which('v2.0.0-1-g' + sh(r, 'git', 'rev-parse', '--short=7', 'HEAD').stdout.strip())
check('... one of a commit after the tag too', p.returncode == 0 and not p.stdout, p.stdout + p.stderr)
for n, i in (('the tag, when the code has changed since', 'v2.0.0'), ('an older commit after a tag', 'v2.0.0-1-g' + old), ('uncommitted changes after a tag', 'v2.0.0-1-g' + old + '-dirty')):
    p = which(i)
    check('... not one of ' + n, p.returncode == 1 and p.stdout.count('not of this code') == 4, p.stdout + p.stderr)
builds()
p = run('--touched')
check('--touched: the quick ones and the slow one of what changed', p.returncode == 0 and ran(p) == {'aquick', 'bquick', 'aslow'} and last(p) == 'ALL AT BASELINE', p.stdout + p.stderr)
check('... no full pass is noted', not os.path.exists(NOTES + '/' + tree()))
p = run('--touched')
check('... the same again is not run', p.returncode == 0 and not ran(p) and last(p) == 'ALL AT BASELINE', p.stdout + p.stderr)
put(r, 'cgos/src/b.c', 'int b2;\n'); put(r, 'cgos/src/a.c', 'int a;\n'); save(r); builds()
put(r, 'cgos/tests/bslow.bad', '')
p = run('--touched')
check('... a failure is FAIL', p.returncode == 1 and 'bslow' in ran(p) and 'aslow' not in ran(p) and last(p) == 'FAIL', p.stdout + p.stderr)
check('... after a second try', 'once more by themselves: bslow\n' in p.stdout and 'only at the second' not in p.stdout, p.stdout + p.stderr)
p = run('--touched', CG_ONCE='1')
check('... or without one, for a caller that does it', p.returncode == 1 and 'once more' not in p.stdout and last(p) == 'FAIL', p.stdout + p.stderr)
os.remove(r + '/cgos/tests/bslow.bad')
put(r, 'cgos/tests/bquick.once', '')
p = run('--touched', CG_ANYWAY='1')
check('a suite that fails once and passes by itself: passed, and said', p.returncode == 0 and 'only at the second try: bquick\n' in p.stdout and last(p) == 'ALL AT BASELINE'
      and 'second try: bquick' in open(NOTES + '/runs.log').read() and 'passed 1 of 2' in open(r + '/cgos/tests/out/bquick-first.log').read(), p.stdout + p.stderr)
put(r, 'cgos/tests/cquick.py', 'import subprocess\ntry: subprocess.run(["sleep", "1"], timeout=.2); print("passed 2 of 2")\nexcept subprocess.TimeoutExpired: print("passed 1 of 2")\n')
one, two = run('cquick', CG_PATIENCE='50'), run('cquick', CG_PATIENCE='1')
check('a full PC: a run inside a suite may take longer', 'cquick     2 of 2' in one.stdout, one.stdout + one.stderr)
check('... a free one: its limit is its limit', 'cquick     1 of 2' in two.stdout, two.stdout + two.stderr)
os.remove(r + '/cgos/tests/cquick.py')
p = run('aslow')
check('named ones: only those', p.returncode == 0 and ran(p) == {'aslow'}, p.stdout + p.stderr)
start = lambda **e: subprocess.Popen(['./run.sh'], cwd=r + '/cgos/tests', env=dict(env, CG_TESTED_DIR=NOTES, CG_FULL_LOCK=T + '/full', CG_WAIT_LOG=T + '/log', **e), stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True, start_new_session=True)
one = start(NAP_bslow='4')
for _ in range(100):
    if os.path.exists(T + '/full.who'): break
    time.sleep(.1)
two = start(NAP_bslow='4')
o2, o1 = two.communicate(timeout=60)[0], one.communicate(timeout=60)[0]
check('two full runs: the first passes and is noted', one.returncode == 0 and 'full run: 4 suites' in o1 and os.path.exists(NOTES + '/' + tree()), o1)
check('... the second says that it waits', 'waiting: a full run is going on' in o2 and 'waiting: a full run is going on' in open(T + '/log').read(), o2)
check('... and has nothing left to do then', two.returncode == 0 and 'passed meanwhile' in o2 and 'aquick' not in o2, o2)
put(r, 'cgos/src/c.c', 'int c3;\n'); save(r); builds()
one = start(NAP_bslow='30')
time.sleep(1.5)
os.killpg(one.pid, 9); one.wait()
p = run()
check('a full run that was killed leaves no lock', p.returncode == 0 and 'waiting' not in p.stdout and ran(p) == {'aquick', 'bquick', 'aslow', 'bslow'}, p.stdout + p.stderr)
p = run('--touched', 'nosuchcommit')
check('--touched with nothing to compare with: a full run', p.returncode == 0 and ('already' in p.stdout or 'full run' in p.stdout), p.stdout + p.stderr)
shutil.rmtree(T, ignore_errors=True)
print('groupstest: passed %d of %d' % (passed, total))
