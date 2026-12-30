#!/usr/bin/env python3
"""The suites as anybody can run them: from a public checkout alone, without CASIO's OS image, the emulator or any private file. GitHub does
it for every pull request and every push to main (.github/workflows/build.yml). The simulator draws with a stand-in for the image
(sim/standin.py), so a check against a real screen can't pass there. public.txt has, for each suite, how many checks pass that way and what
the others need: those are "skipped", never "passed".
    public.py run [suite...]          these (none: all) in a copy of this checkout, with an empty home folder, so that nothing private helps:
                                      out-public/results.json, and the report. tests/run.sh --public does the same
        --plan FILE K                 the K-th part of that plan                        --out FILE    the results go there
        --checking                    those that are in no part of it (CHECKING)
        --in-place [--root DIR]       here (or in that checkout), not in a copy: on GitHub's machines there is nothing private
    public.py plan N FILE [RESULTS]   shares the suites out into N parts that take about as long: by the seconds in those results, of an earlier
                                      run on the same kind of machine; without them by public.txt's
    public.py report FILE... [--base FILE]    what a person reads (Markdown); --base: the results of the commit before, for the suites that got
                                      worse. Exit 1 if this change made a suite worse (--main: if any is)
                                      --some: these are not all the suites, and need not be
    public.py worse FILE...           the names of the suites that are below public.txt
    public.py join FILE... --out FILE the parts' results in one file, what the next change is compared with. Exit 1, and no file, if a suite has none
    public.py update FILE... [-- suite...]    writes the results into public.txt
    public.py touched [BASE]          the suites whose own test files changed and every quick one (QUICK CPU seconds): says which GitHub will be red for, and
                                      what public.txt should have. Exit 1 if there is one that is worse
        --landing                     in under two minutes on a PC with 24 threads: nothing longer than LONG, and none is started after LAST seconds"""
import glob, json, os, re, shutil, signal, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import groups, score
LIST = HERE + '/public.txt'
NEEDS = {'image': 'the OS image', 'emulator': 'the emulator with the OS in it', 'giac': 'giac', 'counter': "the processor's instruction counter",
         'loader': "the loader's own files", 'installer': 'the installer', 'history': 'the whole history', 'private': 'other files that are not public'}


def recorded(path=LIST):
    """{suite: (pass here, don't, seconds, [what those need])}"""
    r = {}
    for l in open(path):
        k = l.split('#')[0].split()
        if k:
            v = (int(k[1]), int(k[2]), int(k[3]), k[4:])
            if k[0] not in r or v[0] > r[k[0]][0]: r[k[0]] = v          # (twice after a merge, .gitattributes: the higher one)
    return r


def full():
    return {k[0]: int(k[2]) for k in map(str.split, open(HERE + '/baseline.txt')) if len(k) == 3}


def write(r):
    head = ''.join(l for l in open(LIST) if l.startswith('#')) if os.path.exists(LIST) else ''
    with open(LIST, 'w') as f: f.write(head + ''.join('%s %d %d %d %s\n' % (n, *r[n][:3], ' '.join(r[n][3])) for n in sorted(r)).replace(' \n', '\n'))


# those that need the simulator that checks its memory (crashhunt.py): it takes as long to build as everything else together, so on GitHub a machine of its
# own builds it and runs them, beside the others, which don't wait for it
CHECKING = ('v1smalltest', 'v200crashtest')


# touched(): a suite is quick up to so many CPU seconds (public.txt); at a landing none is longer than that, and none starts later than that
QUICK, LONG, LAST = 10, 60, 45


def theirs():
    """the suites that can check something without the image"""
    rec = recorded()
    return [n for n in full() if n not in rec or rec[n][0]]


def plan(names, n, took=None):
    """n parts, [[suite]]: the longest suites first, each to the part that has least to do. took: {suite: CPU seconds} on the machines it is for;
    a suite that is not in it counts as public.txt says, as much slower or faster as the others were"""
    rec, took = recorded(), {s: t for s, t in (took or {}).items() if t}
    both = [s for s in took if s in rec and rec[s][2]]
    pace = sum(took[s] for s in both) / sum(rec[s][2] for s in both) if both else 1
    secs = {s: took.get(s) or rec.get(s, (0, 0, 30))[2] * pace for s in names}
    parts = [[0, []] for _ in range(n)]
    for s in sorted(names, key=lambda s: (-secs[s], s)):
        p = min(parts, key=lambda p: p[0])
        p[0] += secs[s] + 1; p[1].append(s)
    return [p[1] for p in parts]


# ---- running
def copy(to):
    """this checkout as a public one: git's files (and new ones), what was built from them, no history, nothing beside it"""
    files = subprocess.run(['git', '-C', ROOT, 'ls-files', '-co', '--exclude-standard', '-z'], capture_output=True, check=True).stdout.decode().split('\0')
    for f in files:
        a, b = os.path.join(ROOT, f), os.path.join(to, f)
        if f and os.path.isfile(a): os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(a, b)
    git = ['git', '-C', to, '-c', 'user.name=t', '-c', 'user.email=t', '-c', 'gc.auto=0']
    subprocess.run(git + ['init', '-q'], check=True)
    subprocess.run(git + ['add', '-A'], check=True)
    subprocess.run(git + ['commit', '-qm', 'copy'], check=True)
    for p in ['sim/build', 'CGOS.g3a', 'parts.json'] + [os.path.relpath(p, ROOT + '/cgos') for p in glob.glob(ROOT + '/cgos/.CG*.CGP')]:
        a, b = ROOT + '/cgos/' + p, to + '/cgos/' + p
        if os.path.isdir(a): shutil.copytree(a, b, symlinks=True, ignore=shutil.ignore_patterns('sim-giac', 'giac_host.o', 'objg'))      # (GitHub has no giac)
        elif os.path.exists(a): shutil.copy2(a, b)
    if os.path.isdir(ROOT + '/cgos/sim/build-hunt'): shutil.copytree(ROOT + '/cgos/sim/build-hunt', to + '/cgos/sim/build-hunt', ignore=shutil.ignore_patterns('obj*', 'lock'))     # (crashhunt.py: made again if it is an old one)
    if os.path.isdir(ROOT + '/cgos/build-cg'):
        shutil.copytree(ROOT + '/cgos/build-cg', to + '/cgos/build-cg', ignore=lambda d, n: {'lto', 'CMakeFiles'} & set(n))


def python_path():
    """SymPy, if this python has none but the PC does (PYTHONPATH, CG_VENV)"""
    p = subprocess.run([sys.executable, '-c', 'import os, sympy; print(os.path.dirname(os.path.dirname(sympy.__file__)))'], capture_output=True, text=True)
    if p.returncode == 0: return p.stdout.strip() if p.stdout.strip() in os.environ.get('PYTHONPATH', '').split(':') else ''
    d = glob.glob(os.path.join(os.environ.get('CG_VENV', os.path.expanduser('~/dev/cg100/venv')), 'lib/python3*/site-packages/sympy'))
    return os.path.dirname(d[0]) if d else ''


def suites_in(tests, names, tmp):
    """runs them in that tests folder; {suite: what came out}"""
    env = {k: v for k, v in os.environ.items() if not k.startswith(('CG', 'SIM_', 'GIT_', 'SCORE_', 'PYTHON')) or k in ('CG_SLOT', 'CG_CPU', 'CG_CPUS', 'CG_SUITES', 'CG_CACHE', 'CG_NO_CCACHE')}
    for d in ('home', 't'): os.makedirs(tmp + '/' + d, exist_ok=True)
    # the settings run.sh gives the suites, from there: what passes there and not here is then the image's doing, not a setting's (V210GHRED)
    env.update(re.findall(r'^export (SIM_\w+)=(\S+)', open(tests + '/run.sh').read(), re.M))
    out = tests + '/out-public'
    for d in (out, tests + '/out'): os.makedirs(d, exist_ok=True)       # (out/, as run.sh makes it: suites compile into it)
    env.update(HOME=tmp + '/home', TMPDIR=tmp + '/t', SCORE_OUT='out-public', HOST_NO_COUNTER='1', PYTHONPATH=python_path(),
               CG100_OS=os.path.join(tests, '../sim/build/standin.bin'), SUITE_TIMEOUT=os.environ.get('SUITE_TIMEOUT', '1500'),
               CG_QUICK_JOBS=os.environ.get('CG_QUICK_JOBS') or str(os.cpu_count()))
    subprocess.run([sys.executable, HERE + '/../sim/standin.py', env['CG100_OS']], check=True)        # (the base's checkout may not have it yet)
    if not os.path.lexists(tests + '/sim'): os.symlink('../sim/build', tests + '/sim')
    here = [n for n in names if os.path.exists('%s/%s.py' % (tests, n))]
    if here:
        p = subprocess.Popen([sys.executable, HERE + '/runsuites.py'] + here, cwd=tests, env=env)
        try: p.wait()
        except BaseException: p.terminate(); p.wait(); raise                # (stopped: it stops its suites and deletes what they had)
        if p.returncode: sys.exit('runsuites.py: exit %d' % p.returncode)
    cpu = {l.split()[0]: int(l.split()[1]) for l in open(out + '/cpu.txt')} if here else {}
    res = {}
    for n in [n for n in here if n in cpu]:                              # (SUITE_LAST_START: some may not have been started)
        text = open('%s/%s.txt' % (out, n), encoding='utf-8', errors='replace').read()
        m = score.found(n, text)
        said = [l[:300] for l in text.splitlines() if l.strip() and not re.match(r'(ok|PASS|skipped \d+:)( |$)', l) and not re.search(r'\bok$', l) and not score.found(n, l)]
        res[n] = {'passed': m and m[0], 'total': m and m[1], 'secs': cpu.get(n, 0), 'said': said[:600] if m else said[-30:]}
        if os.path.exists('%s/%s.left' % (out, n)): res[n]['left'] = open('%s/%s.left' % (out, n)).read().split()[:5]
    return res


def verdict(n, r, rec):
    """worse, better, same, new (not in public.txt yet)"""
    if r['passed'] is None or r.get('left'): return 'worse'
    if n not in rec: return 'new'
    p, no = rec[n][:2]
    if r['passed'] < p or r['total'] - r['passed'] > no: return 'worse'
    return 'same' if (r['passed'], r['total'] - r['passed']) == (p, no) else 'better'


def run(a):
    here, root, out = '--in-place' in a, ROOT, HERE + '/out-public/results.json'
    a = [x for x in a if x != '--in-place']
    for k in ('--root', '--out'):
        if k in a:
            i = a.index(k); v = a[i + 1]; del a[i:i + 2]
            if k == '--root': root = os.path.abspath(v)
            else: out = os.path.abspath(v)
    rec = recorded()
    names = a or theirs()
    if a == ['--checking']: names = list(CHECKING)
    if '--plan' in a:
        i = a.index('--plan')
        with open(a[i + 1]) as f: names = json.load(f)[int(a[i + 2]) - 1]
    tmp = tempfile.mkdtemp(prefix='cg100-public-')
    try:
        if not here:
            subprocess.run([ROOT + '/cgos/sim/build.sh'], check=True)
            root = tmp + '/cg100-plus'; os.makedirs(root); copy(root)
        res = suites_in(root + '/cgos/tests', names, tmp)
        again = [n for n in res if verdict(n, res[n], rec) == 'worse']
        if 0 < len(again) <= 12:                                        # (as run.sh: a busy machine makes a suite run out of time)
            for n, r in suites_in(root + '/cgos/tests', again, tmp).items():
                if verdict(n, r, rec) != 'worse': r['second'] = True
                res[n] = r
        if root == ROOT or not here: res = {**res, **{n: {'passed': None, 'total': None, 'secs': 0, 'said': ['no such suite']} for n in names if n not in res and not os.path.exists('%s/%s.py' % (HERE, n))}}
    finally: shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w') as f: json.dump(res, f, indent=1)
    return res


# ---- what a person reads
def load(files):
    r = {}
    for f in files: r.update(json.load(open(f)))
    return r


def told(n, now, was):
    """the lines of a suite that got worse which the commit before did not say, each with what that said about the same check"""
    name = lambda l: re.split(r'\s{2,}|: | \(|\d+ */', re.sub(r'^(FAIL|wrong|WRONG)\s*', '', l.strip()))[0][:60]
    apart = lambda l: re.sub(r'\d+ (px|pixels)\b', '', l)                 # (how many pixels is not news)
    known = set(map(apart, was['said'])) if was else ()
    old = {name(l): l for l in was['said']} if was else {}
    rows = []
    for l in now['said']:
        if apart(l) in known: continue
        rows.append('now:    ' + l.strip())
        if name(l) in old: rows.append('before: ' + old[name(l)].strip())
    return rows


def report(files, base=None, main=False, whole=True):
    """(the text, whether this change is to blame for something, [suite, its first new line]). Its first three lines are what somebody new here reads:
    what is wrong, where it shows, what to do"""
    rec, res, was, tot = recorded(), load(files), load([base]) if base else {}, full()
    missing = [n for n in theirs() if n not in res] if whole else []
    kind = {n: verdict(n, r, rec) for n, r in res.items()}
    worse = [n for n in res if kind[n] == 'worse']
    count = lambda p, no: '%d pass, %d fail' % (p, no)
    show = lambda r: 'stopped before its end' if r['passed'] is None else count(r['passed'], r['total'] - r['passed'])
    def at_fault(n):                                                    # no better before this change: not its fault
        r, w = res[n], was.get(n)
        if not w: return True
        if w['passed'] is None: return False
        return r['passed'] is None or bool(r.get('left')) > bool(w.get('left')) or r['passed'] < w['passed'] or r['total'] - r['passed'] > w['total'] - w['passed']
    mine, old = [n for n in worse if at_fault(n)], [n for n in worse if not at_fault(n)]
    bad = bool(mine or missing or (main and old))
    some = lambda x: ', '.join(x[:4]) + (' and %d more' % (len(x) - 4) if len(x) > 4 else '')
    news = {n: told(n, res[n], was.get(n) if n in mine else None) for n in worse}      # (of an old one everything is said again)
    def first(n):
        """the line that says it best: a check that fails; of a suite that stopped, its last"""
        now = [x[8:] for x in news[n] if x.startswith('now:')]
        fails = [x for x in now if re.match('FAIL|wrong', x, re.I)]
        if res[n].get('left') and not fails: return 'it left files in its temporary folder: ' + ', '.join(res[n]['left'])
        said = (fails or now[-1:] or ['fewer checks pass than before (%s), and it names none' % show(res[n])])[0]
        return re.sub(r'^(FAIL|wrong)\s+', '', said.replace('`', "'"), flags=re.I)
    again = lambda x: '`cgos/tests/run.sh --public %s`' % ' '.join(x[:4])
    if mine:
        o = ['## Red: %s got worse' % some(mine), '**What:** `%s`' % first(mine[0])[:200],
             '**What to do:** %s shows it on your PC. Mend it and push again. Is the new behaviour the right one? Then change the check, and say so in the pull request.' % again(mine)]
    elif missing:
        o = ['## Red: not every suite ran', '**What:** one of GitHub\'s machines stopped before %s %s run. Nothing is known to be wrong with this change.' % (some(missing), 'was' if len(missing) == 1 else 'were'),
             '**What to do:** "Re-run failed jobs", at the top right.']
    elif old:
        o = ['## %s: this change made nothing worse' % ('Still red' if main else 'Green'), '**What:** %s %s red before it already: `%s`' % (some(old), 'was' if len(old) == 1 else 'were', first(old[0])[:200]),
             '**What to do:** ' + ('main stays red until that is mended: %s shows it.' % again(old) if main else 'nothing. It is mended on main.')]
    else: o = ['## Green: every suite is as it should be']
    o = [x for l in o for x in (l, '')]
    ran = {n: r for n, r in res.items() if r['passed'] is not None}
    skip = {n: max(0, tot.get(n, ran[n]['total'] if n in ran else 0) - (ran[n]['passed'] if n in ran else 0)) for n in (list(tot) if whole else list(res)) if n not in worse}
    if missing and mine: o += ['**Did not run**, one of the machines stopped: ' + some(missing), '']
    def block(n):
        rows = news[n]
        o.extend(['### ' + n, '', 'Now %s. Before this change: %s.%s' % (show(res[n]), show(was[n]) if n in was else 'not known', ' Should be: %d pass%s.' % (rec[n][0], ', %d can\'t without the OS image' % rec[n][1] if rec[n][1] else '') if n in rec else ''), ''])
        if res[n].get('left'): o.extend(['It left files in its temporary folder: `%s` (`import scratch`, tests/scratch.py)' % ', '.join(res[n]['left']), ''])
        if rows: o.extend(['````'] + [x.replace('````', "''''")[:240] for x in rows[:20]] + (['... %d more lines' % (len(rows) - 20)] if len(rows) > 20 else []) + ['````', ''])
    for n in mine: block(n)
    if old and (mine or missing): o += ['**Not this change\'s fault**, below their numbers before it as well: ' + ', '.join('%s (%s)' % (n, show(res[n])) for n in old), '']
    new, better, second = [n for n in res if kind[n] == 'new'], [n for n in res if kind[n] == 'better'], [n for n in res if res[n].get('second')]
    if new: o += ['**Not in tests/public.txt yet:** ' + ', '.join('%s (%s)' % (n, show(res[n])) for n in new) + '. Look at those that fail, then `cgos/tests/run.sh --public --update %s`.' % ' '.join(new), '']
    if better: o += ['**Better than tests/public.txt:** ' + ', '.join('%s (%s)' % (n, show(res[n])) for n in better) + '. `cgos/tests/run.sh --public --update %s` records it.' % ' '.join(better), '']
    if second: o += ['Passed only at the second try: ' + ', '.join(second), '']
    o += ['%d checks in %d suites passed. **%d were skipped**: they need %s, which is not public; the maintainer\'s PC runs those.'
          % (sum(r['passed'] for r in ran.values()), len(ran), sum(skip.values()), NEEDS['image'] + ' or more'), '']
    if whole:
        why = lambda n: ', '.join(NEEDS.get(x, x) for x in (rec[n][3] if n in rec else [])) or '-'
        o += ['<details><summary>Every suite: what ran, what was skipped and why</summary>', '', '| suite | passed here | skipped | they need |', '|---|---|---|---|']
        o += ['| %s | %s | %s | %s |' % (n, ran[n]['passed'] if n in ran else 0, skip[n] or '', why(n) if skip[n] else '') for n in sorted(skip)] + ['', '</details>']
    return '\n'.join(o) + '\n', bad, [(n, first(n)) for n in mine]


def update(files, only):
    rec, res = recorded() if os.path.exists(LIST) else {}, load(files)
    for n in only or res:
        r = res[n]
        no = r['total'] - r['passed'] if r['passed'] is not None else 0
        need = rec[n][3] if n in rec else ['image'] if no or r['passed'] is None else []
        rec[n] = (r['passed'] or 0, no, r['secs'], need if no or not r['passed'] or need and full().get(n, 0) > r['total'] else [])
    write({n: v for n, v in rec.items() if n in full()})


def touched(b, landing=False):
    """for tests/run.sh --touched and a landing: what GitHub will say about the suites whose own files changed, and about the quick ones, whatever changed: a
    new row in a menu breaks suites that nobody edited. How many are worse"""
    b = b or groups.base()
    own = [f[len(groups.T):].split('/')[0] for f in (groups.changed(b) or [] if b else []) if f.startswith(groups.T)]
    rec = recorded()
    edited = lambda n: n + '.py' in own or any(x in groups.text(n) and not x.endswith('.py') for x in own if x.startswith(n[:-4]))
    secs = lambda n: rec[n][2] if n in rec else 0
    names = [n for n in theirs() if n not in CHECKING and (secs(n) <= QUICK or edited(n) and not (landing and secs(n) > LONG))]
    names.sort(key=lambda n: (not edited(n), secs(n)))                   # (what there is no time for: the longer ones that nobody edited)
    if landing: os.environ['SUITE_LAST_START'] = str(LAST)
    res = run(names)
    said = {n: verdict(n, res[n], rec) for n in res}
    said = {n: v for n, v in said.items() if v == 'worse' or v != 'same' and edited(n)}      # (a few pass more on this PC than there: it has more)
    for n in said:
        print('%s %s: %s of %s without the OS image (public.txt: %s)' % ('GITHUB WILL BE RED for' if said[n] == 'worse' else said[n] + ':', n, res[n]['passed'], res[n]['total'], '%d, %d don\'t' % rec[n][:2] if n in rec else 'not there'))
        if said[n] == 'worse': print('\n'.join('    ' + x[:240] for x in res[n]['said'][:8]))
    if len(res) < len(names): print('no time for %d of %d suites: GitHub runs them' % (len(names) - len(res), len(names)))
    if set(said.values()) - {'worse'}: print('If that is right: tests/run.sh --public --update %s, and commit public.txt' % ' '.join(n for n in said if said[n] != 'worse'))
    return list(said.values()).count('worse')


def cli(k, a):
    if k == 'run':
        up = '--update' in a
        a = [x for x in a if x != '--update']
        out = os.path.abspath(a[a.index('--out') + 1]) if '--out' in a else HERE + '/out-public/results.json'
        whole = all(x.startswith('--') or a[i - 1] in ('--out', '--root') for i, x in enumerate(a)) and not {'--plan', '--checking'} & set(a)
        res = run(a)
        if up: update([out], list(res))
        text, bad, _ = report([out], whole=whole)
        print(text)
        return bad and '--in-place' not in a
    if k == 'plan':
        took = {}
        if len(a) > 2 and os.path.exists(a[2]): took = {n: r['secs'] for n, r in load(a[2:]).items()}
        with open(a[1], 'w') as f: json.dump(plan([n for n in theirs() if n not in CHECKING], int(a[0]), took), f)
        print('%s parts by %s' % (a[0], 'the seconds of an earlier run here' if took else "public.txt's seconds"))
        return 0
    if k == 'join':
        i = a.index('--out'); out = a[i + 1]; del a[i:i + 2]
        res = load(a)
        left = [n for n in theirs() if n not in res]
        if left: print('not every suite ran: ' + ' '.join(left)); return 1
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, 'w') as f: json.dump(res, f)
        return 0
    if k in ('report', 'worse'):
        base = main = None
        whole = '--some' not in a
        a = [x for x in a if x != '--some']
        if '--main' in a: a.remove('--main'); main = True
        if '--base' in a: i = a.index('--base'); base = a[i + 1]; del a[i:i + 2]
        if k == 'worse':
            rec, res = recorded(), load(a)
            print(' '.join(n for n in res if verdict(n, res[n], rec) == 'worse')); return 0
        text, bad, mine = report(a, base, main, whole)
        print(text)
        # (what a test says is anybody's text: one line, and nothing GitHub reads as a command)
        for n, said in mine if os.environ.get('GITHUB_ACTIONS') else []: print('::error title=%s got worse::%s' % (n, said[:300].replace('%', '%25').replace('\r', ' ').replace('\n', ' ')), file=sys.stderr)
        return bad
    if k == 'update':
        i = a.index('--') if '--' in a else len(a)
        return update(a[:i], a[i + 1:])
    if k == 'touched':
        landing = '--landing' in a
        a = [x for x in a if x != '--landing']
        return touched(a[0] if a else None, landing) > 0
    print(__doc__); return 2


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda s, f: sys.exit(143))
    sys.exit(int(cli((sys.argv[1:2] or [''])[0], sys.argv[2:]) or 0))
