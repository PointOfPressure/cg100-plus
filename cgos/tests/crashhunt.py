#!/usr/bin/env python3
"""V200CRASH: the crash hunt. Not in run.sh: it needs its own build of the simulator (AddressSanitizer,
UndefinedBehaviorSanitizer and a record of the code each run reached), which it makes itself.

    tests/crashhunt.py                    the tour, 5 minutes of random keys, 2 of damaged save files (--files)
    tests/crashhunt.py --minutes 60 --jobs 8 --seed 7
    tests/crashhunt.py --no-tour | --no-build | --keys "SIM_APP=stat SIM_FULL=1 | HOME 4 OK"

The tour: every line of crashhunt_routes.txt ("SIM_X=1 ... | KEY KEY ..."), which together reach nearly all the
code any test's keys reach, each as it is, in other settings (Full Screen, a theme, the + off, a language, large text)
and broken off (HOME, AC, BACK in the middle; the animations played). Then random keys: a route cut short, joined to
another or with keys put in, changed or taken out; what reaches new code is kept and built on. Then what a route saved is damaged
(cut short, zeroed, bytes changed) and a route runs on it. The seed is fixed: the same
seed starts the same runs (which run finds new code first depends on the PC).

A finding is a memory error, undefined behaviour, a crash, or a run that does not end; each place in the source is told
once, with its keys cut down to the fewest that still show it. Exit code 1 when there is any. Results: out/crashhunt/.

What this cannot show, as a PC is not a calculator: too deep a stack, byte order, reads from odd
addresses that the compiler does not see, too little memory, and the time things take."""
import scratch
import argparse, array, fcntl, hashlib, json, os, random, re, shutil, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SIMDIR = os.path.join(HERE, '..', 'sim')
HUNT = os.environ.get('CRASH_BUILD', 'build-hunt')
SIM = os.path.join(SIMDIR, HUNT, 'sim')
ROUTES = os.path.join(HERE, 'crashhunt_routes.txt')
COMMANDS = os.path.join(HERE, 'crashhunt_commands.txt')
OS_IMAGE = os.environ.get('CG100_OS', os.path.expanduser('~/dev/cg100/os-images/os-2.20.bin'))
FLAGS = ['-fsanitize=address,undefined', '-fno-omit-frame-pointer', '-fsanitize-coverage=trace-pc']
APPS = ['calc', 'equation', 'dist', 'stat', 'gt', 'numineq', 'recur', 'conic', 'g3d', 'dyna', 'sheet', 'db', 'python',
        'basen', 'fin', 'geom', 'probsim', 'memory', 'sys', 'econ', 'os']
KEYS = ('HOME PREVTAB UP NEXTTAB PGUP SETTINGS BACK LEFT OK RIGHT PGDOWN SHIFT ALPHA VARIABLE DOWN CATALOG TOOLS XTT FRAC '
        'SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 DEL 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT EXP10 FORMAT EXE AC').split()
MANY = 'UP DOWN LEFT RIGHT OK EXE 1 2 3 4 5 6 7 8 9 0 TOOLS NEXTTAB'.split()
WEIGHT = [1 if k in ('HOME', 'AC') else 6 if k in MANY else 3 for k in KEYS]
# settings a run can start with
SETTINGS = [('SIM_FULL', '1'), ('SIM_VANILLA', '1'), ('SIM_LARGE', '1'), ('SIM_GRAPHCOL', '1'), ('SIM_ADVANCED', '1'),
            ('SIM_INDEX', '1'), ('SIM_ABI', '1'), ('SIM_DEG', '1'), ('SIM_BOARD', '1'), ('SIM_LOWER', '0'), ('SIM_HOMEQ', '0')]
STORES = scratch.memory()


def sources():
    """one number for all that the simulator is made from, and how"""
    h = hashlib.sha256(' '.join(FLAGS).encode())
    for d in ('sim', 'src', 'mpy', 'mpy129', 'numpy', 'assets', 'lang', 'tools'):
        for p, sub, names in os.walk(os.path.join(SIMDIR, '..', d)):
            sub[:] = sorted(x for x in sub if not x.startswith(('build', '__pycache__')))
            for n in sorted(names):
                with open(os.path.join(p, n), 'rb') as f: h.update(('%s/%s %d ' % (os.path.relpath(p, SIMDIR), n, os.fstat(f.fileno()).st_size)).encode() + f.read())
    return h.hexdigest()


def build():
    """the simulator that checks its memory. Two suites use it (v200crashtest, v1smalltest): made once, whoever comes first, and not again
    while the sources are the same (GitHub's machines get it made)"""
    os.makedirs(os.path.dirname(SIM), exist_ok=True)
    with open(os.path.join(SIMDIR, HUNT, 'lock'), 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        made, now = os.path.join(SIMDIR, HUNT, 'made-from.txt'), sources()
        if os.path.exists(SIM) and os.path.exists(made) and open(made).read() == now: return
        if os.path.exists(made): os.remove(made)
        make()
        with open(made, 'w') as f: f.write(now)


def make():
    cov = os.path.join(SIMDIR, HUNT, 'crashcov.o')
    subprocess.run(['gcc', '-O2', '-c', os.path.join(SIMDIR, 'crashcov.c'), '-o', cov], check=True)
    subprocess.run([os.path.join(SIMDIR, 'build.sh')] + FLAGS, check=True,
                   env=dict(os.environ, SIM_OUT=HUNT, SIM_LINK=HUNT + '/crashcov.o ' + ' '.join('-Wl,--wrap=' + f for f in ('malloc', 'calloc', 'realloc', 'free')), SIM_GIAC=''))


def run(env, keys, limit=40, cov=False, keep=None):
    """(return code or 'hang', stderr, places reached); keep: a folder for what the run left in the storage"""
    me = os.path.join(STORES, '%d-%d' % (threading.get_ident(), random.getrandbits(40)))
    os.makedirs(me + '/s')
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(env)
    seed = env.get('SIM_STORE')                 # a folder of tests/crashhunt_stores to start from, copied
    if seed and os.path.isdir(seed): shutil.copytree(seed, me + '/s', dirs_exist_ok=True)
    if seed != 'none': e['SIM_STORE'] = me + '/s'
    else: e.pop('SIM_STORE')
    e.update(CG100_OS=OS_IMAGE, ASAN_OPTIONS='detect_leaks=0:detect_stack_use_after_return=1:allocator_may_return_null=1',
             UBSAN_OPTIONS='print_stacktrace=1')
    if cov: e['SIM_COVOUT'] = me + '/cov'
    try:
        with open(me + '/err', 'wb') as f:
            try: rc = subprocess.run(['nice', SIM] + keys, env=e, stdout=subprocess.DEVNULL, stderr=f, stdin=subprocess.DEVNULL, timeout=limit).returncode
            except subprocess.TimeoutExpired: rc = 'hang'
        err = open(me + '/err', 'rb').read(400000).decode('latin1')
        places = array.array('I')
        if cov and os.path.exists(me + '/cov'): places.frombytes(open(me + '/cov', 'rb').read())
        return rc, err, places
    finally:
        if keep and seed != 'none': shutil.copytree(me + '/s', keep, dirs_exist_ok=True)
        shutil.rmtree(me, ignore_errors=True)


def findings(rc, err):
    """{(kind, where): report}: every distinct place in one run"""
    out = {}
    if rc == 'hang': return {('does not end', ''): err[-1500:]}
    for m in re.finditer(r'^(\S*?)([\w.]+\.[ch]):(\d+):\d+: runtime error: ([^\n]*)', err, re.M):
        what = re.sub(r'0x[0-9a-f]+|-?\d[\d.e+]*', 'N', m.group(4))[:70]
        out[('ub: ' + what, m.group(2) + ':' + m.group(3))] = err[m.start():m.start() + 1800]
    m = re.search(r'ERROR: AddressSanitizer:? ([\w-]+)', err)
    if m:
        where = '?'
        for mm in re.finditer(r'^\s+#\d+ 0x\w+ in (\S+) \S*?([\w.]+\.[ch]):(\d+)', err[m.start():], re.M):
            if mm.group(2) != 'sim.c' and not mm.group(2).startswith(('asan', 'sanitizer')): where = mm.group(2) + ':' + mm.group(3); break
        # (Python's nlr.c compares places on the stack, which the checks' own stack puts in another order)
        if not (m.group(1) == 'stack-use-after-return' and where.startswith('nlr.c')): out[('memory: ' + m.group(1), where)] = err[m.start():m.start() + 4000]
    elif rc not in (0, 2) and rc is not None: out[('exit %s' % rc, '')] = err[-1500:]
    m = re.search(r'SIM: a text already longer.*', err)
    if m: out = {('a text past its end', m.group(0)[50:]): err[-800:]}
    if "SIM: '*' in a printf" in err: out[('printf with *', '')] = err[-800:]
    return out


def shrink(env, keys, want, limit=40):
    """the fewest settings and keys that still show it"""
    env, keys = dict(env), list(keys)
    ok = lambda e, k: want in findings(*run(e, k, limit)[:2])
    end = time.time() + 240
    if not ok(env, keys): return env, keys, False
    for k in list(env):
        if k != 'SIM_APP' and ok({a: b for a, b in env.items() if a != k}, keys): del env[k]
    n = max(1, len(keys) // 2)
    while n and time.time() < end:
        i = 0
        while i < len(keys) and time.time() < end:
            t = keys[:i] + keys[i + n:]
            if ok(env, t): keys = t
            else: i += n
        n //= 2
    return env, keys, True


def read_routes():
    out = []
    for l in open(ROUTES):
        if '|' not in l or l[0] == '#': continue
        e, k = l.rstrip('\n').split(' | ', 1)
        out.append((dict(x.split('=', 1) for x in e.split()), k.split()))
    return out


def line(env, keys): return ' '.join('%s=%s' % kv for kv in env.items()) + ' | ' + ' '.join(keys)


class Hunt:
    def __init__(self, a):
        self.a, self.lock, self.seen, self.known, self.runs, self.found = a, threading.Lock(), set(), [], 0, {}
        self.out = os.path.join(HERE, 'out', 'crashhunt'); os.makedirs(self.out, exist_ok=True)
        self.t0 = time.time()

    def try_(self, env, keys, cov=True, how=''):
        rc, err, places = run(env, keys, cov=cov)
        if rc == 'hang':
            rc, err, _ = run(env, keys, limit=150)      # (a busy PC, or a long sum: only a run that never ends counts)
        with self.lock:
            self.runs += 1
            new = len(set(places) - self.seen) if cov else 0
            if new:
                self.seen.update(places); self.known.append((env, keys))
                if how: open(os.path.join(self.out, 'new.txt'), 'a').write(line(env, keys) + '\n')
        for f, rep in findings(rc, err).items():
            with self.lock:
                if f in self.found: self.found[f]['times'] += 1; continue
                self.found[f] = {'times': 1, 'report': rep, 'line': line(env, keys), 'short': False}
            e, k, again = shrink(env, keys, f, 150 if rc == 'hang' else 40)
            with self.lock:
                self.found[f].update(line=line(e, k), short=again)
                self.write()
                print('FOUND %s @ %s\n      %s%s' % (f[0], f[1], line(e, k)[:600], '' if again else '   (not every time)'), flush=True)
        return new

    def write(self):
        with open(os.path.join(self.out, 'findings.md'), 'w') as w:
            for (kind, where), r in self.found.items():
                w.write('## %s @ %s (%d times)\n\n%s\n\n%s\n\n' % (kind, where, r['times'], r['line'], r['report']))

    def tour(self, routes):
        r = random.Random(self.a.seed)
        jobs = []
        for env, keys in routes:
            jobs.append((env, keys))
            extra = dict(env)
            for k, v in r.sample(SETTINGS, 3): extra[k] = v
            extra['SIM_THEME'] = str(r.randrange(1, 14))
            if r.random() < .5: extra['SIM_LANG'] = r.choice(['fr', 'es', 'pt', 'it', 'nl'])
            jobs.append((extra, keys))
            if len(keys) > 2:
                cut = r.randrange(1, len(keys))
                stop = r.choice([['HOME'], ['AC'], ['BACK'], ['!AC'], ['PAUSE=%d' % r.choice([30, 300, 3000])], ['SHIFT', 'AC', 'ON'], ['SETTINGS'], ['SHIFT', 'HOME']])
                jobs.append((dict(env, SIM_MENUANIM=str(r.randrange(1, 8))), keys[:cut] + stop + keys[cut:]))
        print('tour: %d routes, %d runs' % (len(routes), len(jobs)), flush=True)
        with ThreadPoolExecutor(self.a.jobs) as ex: list(ex.map(lambda j: self.try_(*j), jobs))

    def change(self, r):
        """one random run"""
        if not self.known or r.random() < .08:
            return {'SIM_APP': r.choice(APPS)}, r.choices(KEYS, WEIGHT, k=r.choice([10, 30, 80, 200]))
        with self.lock: env, keys = self.known[int(len(self.known) * r.random() ** .7)] if r.random() < .5 else r.choice(self.known)
        env, keys = dict(env), list(keys)
        if r.random() < .3: k, v = r.choice(SETTINGS); env[k] = v
        if r.random() < .1: env['SIM_THEME'] = str(r.randrange(0, 18))
        if r.random() < .07: env['SIM_LANG'] = r.choice(['fr', 'es', 'pt', 'it', 'nl'])
        if r.random() < .07: env['SIM_MENUANIM'] = str(r.randrange(0, 9)); env['SIM_ANIMSPEED'] = str(r.randrange(0, 4))
        if r.random() < .1: env.pop('SIM_VANILLA', None)
        for _ in range(r.choice([1, 1, 2, 3, 5])):
            at, what = r.randrange(len(keys) + 1), r.random()
            if what < .25: keys = keys[:at] + r.choices(KEYS, WEIGHT, k=r.choice([1, 2, 5, 15, 40]))
            elif what < .5: keys[at:at] = r.choices(KEYS, WEIGHT, k=r.choice([1, 1, 2, 4, 8]))
            elif what < .6: del keys[at:at + r.choice([1, 1, 2, 5])]
            elif what < .7: keys[at:at] = keys[max(0, at - r.randrange(1, 12)):at] * r.choice([1, 2, 5, 25])
            elif what < .8:
                keys[at:at] = r.choice([['HOME'], ['AC'], ['SHIFT', 'AC', 'ON'], ['PAUSE=100'], ['PAUSE=700'], ['PAUSE=5000'], ['!AC'], ['!EXE'], ['!HOME'],
                                        ['PAUSE=700000', 'ON'], ['DOWN:1500'], ['UP:1500'], ['RIGHT:1500'], ['DEL:1500'], ['IDLE'], ['BLINK'],
                                        ['SHIFT', 'SETTINGS'], ['SHIFT', 'CATALOG'], ['SHIFT', '7'], ['SHIFT', '8'], ['SHIFT', '9'], ['TRIAL=1']])
            elif what < .9:
                with self.lock: other = r.choice([k for e, k in r.choices(self.known, k=30) if e.get('SIM_APP') == env.get('SIM_APP')] or [keys])
                keys = keys[:at] + other[r.randrange(len(other) + 1):]
            elif keys: keys[min(at, len(keys) - 1)] = r.choices(KEYS, WEIGHT)[0]
        # (the simulator's RESTART leaves an app from anywhere with its memory as it was; the calculator's starts it all again)
        return env, [k for k in keys if k != 'RESTART'][:400]

    def damaged(self, r):
        """what a route saved, damaged, and a route on it: a file cut short, zeroed, 0xff (erased flash) or with bytes changed"""
        with self.lock: env, keys = r.choice(self.known); env2, keys2 = r.choice(self.known)
        if r.random() < .6: env2, keys2 = env, keys
        store = os.path.join(self.out, 'stores', '%d-%d' % (os.getpid(), r.getrandbits(40)))
        rc, err, _ = run(env, keys + ['IDLE', 'HOME', 'PAUSE=3000'], keep=store)
        files = sorted(os.path.join(d, f) for d, _, fs in os.walk(store) for f in fs)
        if rc == 'hang' or not files: shutil.rmtree(store, ignore_errors=True); return
        for f in r.sample(files, min(len(files), r.choice([1, 1, 2]))):
            b = bytearray(open(f, 'rb').read())
            if not b: continue
            how, at = r.random(), r.randrange(len(b))
            if how < .2: b = b[:at]
            elif how < .3: b[at:] = bytes(len(b) - at)
            elif how < .4: b[at:] = b'\xff' * (len(b) - at)
            elif how < .5: b[at:at] = bytes(r.randrange(256) for _ in range(r.randrange(1, 40)))
            else:
                for _ in range(r.choice([1, 1, 3, 10, 50])): b[min(len(b) - 1, int(len(b) * r.random() ** r.choice([1, 4])))] = r.choice([0, 1, 0x7f, 0x80, 0xff, r.randrange(256)])
            open(f, 'wb').write(b)
        before = len(self.found)
        self.try_(dict(env2, SIM_STORE=store), keys2, cov=False)
        if len(self.found) == before: shutil.rmtree(store, ignore_errors=True)     # (else the finding's line names it)

    def commands(self, minutes):
        """maths commands (crashhunt_commands.txt), changed, and Solve a Question entries, 20 a run"""
        seeds = [l.rstrip('\n').split('\t') for l in open(COMMANDS, encoding='utf-8') if l[0] != '#']
        kinds = {'cas': [s[1:] for s in seeds]}
        NUM = ['0', '1', '-1', '2', '1/3', '-7/9', '0.1', '-0.0000123456', '1234567.891', '99999999999', '1*10^(30)', '10^(-20)', 'sqrt(2)', 'pi', 'e',
               'x', 'k', 'n', 'x^(2)', '(x+1)^(7)', 'sin(x)', '1/x', 'ln(x)', 'e^(-x^(2))', '', '(', '1/', 'Ans', '1/0', '{1,2,3}', '(' * 20 + 'x' + ')' * 20]
        FORM = ['2*t^(2)-3*t', '3*x+2', 'k*x^(2)', 'm*g', '3*i+4*j', '2*i-j+5*k', 'x^(3)-4*x+1', 'e^(2*x)', 'sin(2*x)', 'a*t+b', '6*m', '2*u/3', 'x^(2)+y^(2)=25', 'y=2*x+1']
        TYPES = len(set(re.findall(r'\bXS_\w+', open(os.path.join(HERE, '..', 'src', 'x_solve.h')).read().split('XS_N }')[0])))
        def cas(r):
            s = r.choice(kinds['cas'])[0]
            for _ in range(r.choice([1, 1, 2, 3])):
                n, w = [m.span() for m in re.finditer(r'\d+(?:\.\d+)?|\b[a-zA-Z]\b', s)], r.random()
                if w < .55 and n: a, b = r.choice(n); s = s[:a] + r.choice(NUM) + s[b:]
                elif w < .7:                                    # a list made longer: its parts again
                    p = [m.start() for m in re.finditer(',', s)]
                    if len(p) > 1: a, b = sorted(r.sample(p, 2)); s = s[:a] + s[a:b] * r.choice([2, 3, 8]) + s[b:]
                elif w < .8: t = r.choice(kinds['cas'])[0]; s = s[:r.randrange(len(s) + 1)] + t[r.randrange(len(t) + 1):]
                elif w < .9: a = r.randrange(len(s) + 1); s = s[:a] + s[a + r.choice([1, 1, 2, 5]):]
                else: s = s[:r.randrange(len(s) + 1)]
            return [s[:255] or '1']
        def solve(r):
            """a question's type, its choices, up to 14 fields: mostly plain numbers, or it only says what is wrong"""
            def one():
                w = r.random()
                if w < .45: return str(r.choice([1, 2, 3, 4, 5, 6, 8, 9.8, 10, 12, 20, 0.5, 0.25, 30, 45, 60, -1, -3, 100]))
                if w < .55: return ''
                if w < .7: return r.choice(FORM)
                if w < .8: return ','.join(str(r.randrange(-9, 30)) for _ in range(r.choice([2, 3, 3, 6, 15])))
                if w < .87: return '(%d,%d),(%d,%d),(%d,%d)' % tuple(r.randrange(-5, 9) for _ in range(6))
                return r.choice(NUM)
            return [str(r.randrange(TYPES)), ''.join(r.choice('0001122345') for _ in range(16))] + [one() for _ in range(14)]
        end = time.time() + 60 * minutes
        def args(k, L): return ['--' + k] + ([x for s in L for x in s] if k == 'cas' else sum((s + ['--'] for s in L), [])[:-1])
        def lane(i):
            r = random.Random('%s commands %d' % (self.a.seed, i))
            while time.time() < end:
                k = r.choice(['cas', 'solve'])
                L = [(cas if k == 'cas' else solve)(r) for _ in range(20)]
                env = {'SIM_WORK': '1', 'SIM_ADVANCED': '1'} if r.random() < .5 else {'SIM_WORK': '1', 'SIM_WORKROWS': '1'}
                rc, err, _ = run(env, args(k, L), 60)
                with self.lock: self.runs += 1
                if findings(rc, err):
                    for s in L: self.try_(env, args(k, [s]), cov=False)       # (which one it was)
        t = [threading.Thread(target=lane, args=(i,)) for i in range(self.a.jobs)]
        for x in t: x.start()
        for x in t: x.join()

    def rand(self, minutes, files=False):
        end, n = time.time() + 60 * minutes, [0]
        def lane(i):
            r = random.Random('%s-%s%d' % (self.a.seed, 'f' if files else '', i))
            while time.time() < end:
                if files: self.damaged(r)
                else: self.try_(*self.change(r), how='r')
        def say():
            while time.time() < end:
                time.sleep(60); print('%5.1f min: %d runs, %d places in the code, %d routes, %d findings' % (
                    (time.time() - self.t0) / 60, self.runs, len(self.seen), len(self.known), len(self.found)), flush=True)
        threading.Thread(target=say, daemon=True).start()
        with ThreadPoolExecutor(self.a.jobs) as ex: list(ex.map(lane, range(self.a.jobs)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--minutes', type=float, default=5); p.add_argument('--jobs', type=int, default=8)
    p.add_argument('--files', type=float, default=2, help='minutes of damaged save files')
    p.add_argument('--commands', type=float, default=2, help='minutes of maths commands and questions typed in one go')
    p.add_argument('--seed', default='200'); p.add_argument('--no-build', action='store_true'); p.add_argument('--no-tour', action='store_true')
    p.add_argument('--keys', help='one run: "SIM_APP=stat | HOME 4 OK": its findings, whole'); p.add_argument('--shrink', action='store_true')
    p.add_argument('--build', action='store_true', help='make the simulator for it and stop')
    a = p.parse_args()
    if not a.no_build: build()
    if a.build: return 0
    try:
        if a.keys:
            e, k = a.keys.split('|', 1) if '|' in a.keys else ('SIM_APP=os', a.keys)
            env, keys = dict(x.split('=', 1) for x in e.split()), k.split()
            rc, err, _ = run(env, keys, 150)
            f = findings(rc, err)
            for (kind, where), rep in f.items():
                print('## %s @ %s\n%s' % (kind, where, rep))
                if a.shrink: print('SHORT', line(*shrink(env, keys, (kind, where), 150)[:2]))
            print('%d findings (exit %s)' % (len(f), rc))
            return 1 if f else 0
        h = Hunt(a)
        routes = read_routes()
        if a.no_tour: h.known = routes
        else: h.tour(routes)
        if a.minutes: h.rand(a.minutes)
        if a.commands: h.commands(a.commands)
        if a.files: print('damaged files', flush=True); h.rand(a.files, True)
        h.write()
        print('%d runs in %.0f min, %d places in the code reached: %d findings%s' % (h.runs, (time.time() - h.t0) / 60, len(h.seen), len(h.found),
              ', in ' + os.path.join(h.out, 'findings.md') if h.found else ''))
        return 1 if h.found else 0
    finally:
        shutil.rmtree(STORES, ignore_errors=True)


if __name__ == '__main__': sys.exit(main())
