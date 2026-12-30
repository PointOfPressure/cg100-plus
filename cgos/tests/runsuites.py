#!/usr/bin/env python3
"""Runs suites side by side, for run.sh: runsuites.py [-j N] QUICK... -- SLOW...
All in one queue, those that took longest last time first: as many at a time as the PC has threads (CG_QUICK_JOBS), of them at most
CG_HEAVY_JOBS (8) of the slow ones (long runs of the emulated calculator, which starve each other when all go together). The slow ones
used to wait until the last quick one was over, four at a time: ten minutes of sixteen, the PC did next to nothing.
Output of each: out/<suite>.txt. out/cpu.txt gets a line for each: suite, CPU seconds (its own and those of
everything it started), seconds by the clock. Each has a temporary folder of its own, TMPDIR, deleted after it; what it left in
there itself is written to out/<suite>.left and score.py fails it for that (tests/scratch.py is how a suite leaves nothing). CG_TESTED_DIR/suites.json remembers
the seconds by the clock for the next run's order. SUITE_LAST_START: after so many seconds no other suite is started (public.py)"""
import atexit, ctypes, json, os, runpy, shlex, shutil, signal, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
try: import cgcache
except ImportError: cgcache = None              # (tests/groupstest.py runs this file in a repository of its own)
OUT = os.environ.get('SCORE_OUT', 'out')
LIMIT = float(os.environ.get('SUITE_TIMEOUT') or 5400)
lock, cost = threading.Lock(), {}
going = set()                   # the suites that run now (their process groups)
TOP = None                      # this run's temporary folder, with one for each suite in it


def patient():
    """a suite's own limits for a run ("the simulator hangs") are seconds by the clock, meant for a PC that is free: on a full one they
    count as many times longer as it is full (CG_PATIENCE: that many times), or runs that only waited for their turn are failures"""
    def wrap(f):
        def g(self, *a, timeout=None, **k):
            full = float(os.environ.get('CG_PATIENCE') or 4 * os.getloadavg()[0] / os.cpu_count())
            return f(self, *a, timeout=timeout and timeout * max(1, full), **k)
        return g
    P = subprocess.Popen
    P.communicate, P.wait = wrap(P.communicate), wrap(P.wait)


def one(n):
    have = []           # (all runs on this computer together: tools/cgcache.py. The suite's own place among the CPUs, too)
    if cgcache and not cgcache.inside():
        have.append(cgcache.slot('suite', cgcache.suites()))
        if cgcache.cpus() > 1: have += cgcache.cpu()
    try: run(n)
    finally:
        for f in have:
            if f is not None: os.close(f)


def compilers():
    """what a suite compiles for itself goes through ccache: gcc and cc are tools/cc's from here on"""
    if not cgcache or os.environ.get('CG_NO_CCACHE') or not shutil.which('ccache'): return
    top = os.path.dirname(os.path.dirname(os.getcwd()))
    for l in shlex.split(cgcache.env()):
        if '=' in l: os.environ.__setitem__(*l.split('=', 1))
    os.environ.update(CCACHE_NOHASHDIR='1', CCACHE_BASEDIR=top, PATH=os.path.join(os.path.dirname(os.path.realpath(cgcache.__file__)), 'cc') + ':' + os.environ['PATH'])


def run(n):
    t0, tmp, note = time.time(), os.path.join(TOP, n), '%s/%s.left' % (OUT, n)
    os.makedirs(tmp, exist_ok=True)
    if os.path.exists(note): os.remove(note)
    with open('%s/%s.txt' % (OUT, n), 'wb') as f:
        p = subprocess.Popen([sys.executable, os.path.abspath(__file__), '--suite', n + '.py'], stdout=f, stderr=subprocess.STDOUT, start_new_session=True,
                             env={**{k: v for k, v in os.environ.items() if k != 'SCORE_OUT'}, 'TMPDIR': tmp, 'CG_SLOT': '1'})
        with lock: going.add(p.pid)
        late = threading.Timer(LIMIT, lambda: os.killpg(p.pid, signal.SIGTERM))
        late.start()
        _, st, ru = os.wait4(p.pid, 0)
        late.cancel()
        with lock: going.discard(p.pid)
        p.returncode = rc = os.waitstatus_to_exitcode(st)
        if rc: f.write(b'exit %d\n' % (124 if rc == -signal.SIGTERM else rc))
    left = sorted(os.listdir(tmp))
    if left:
        with open(note, 'w') as f: f.write('\n'.join(left) + '\n')
    shutil.rmtree(tmp, ignore_errors=True)
    with lock: cost[n] = (ru.ru_utime + ru.ru_stime, time.time() - t0)


def stopped(sig, frame):
    """the suites are in sessions of their own: they are told too, and what they had is deleted"""
    for p in list(going):
        try: os.killpg(p, signal.SIGTERM)
        except OSError: pass
    time.sleep(1)
    shutil.rmtree(TOP, ignore_errors=True)
    os._exit(128 + sig)


def main(a):
    global TOP
    compilers()
    TOP = tempfile.mkdtemp(prefix='cg100-run-')
    atexit.register(shutil.rmtree, TOP, True)
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP): signal.signal(s, stopped)
    if sys.platform == 'linux': ctypes.CDLL(None).prctl(1, signal.SIGTERM)       # (whoever started this is stopped or killed: so is this)
    jobs = int(os.environ.get('CG_HEAVY_JOBS') or 8)
    if a[:1] == ['-j']: jobs, a = int(a[1]), a[2:]
    k = a.index('--') if '--' in a else len(a)
    seen = (os.environ.get('CG_TESTED_DIR') or OUT) + '/suites.json'
    try: last = json.load(open(seen))
    except (OSError, ValueError): last = {}
    slow = set(a[k + 1:])
    todo = sorted(a[:k] + a[k + 1:], key=lambda n: -last.get(n, 1e9))        # (one that never ran: first)
    free, busy = threading.Condition(), [0]
    end = time.time() + float(os.environ.get('SUITE_LAST_START') or 1e9)

    def take():
        """the next suite: the longest that may start now"""
        with free:
            while todo and time.time() < end:
                n = next((n for n in todo if n not in slow or busy[0] < jobs), None)
                if n:
                    todo.remove(n)
                    busy[0] += n in slow
                    return n
                free.wait()

    def work(_):
        while (n := take()):
            try: one(n)
            finally:
                with free:
                    busy[0] -= n in slow
                    free.notify_all()
    n = int(os.environ.get('CG_QUICK_JOBS') or os.cpu_count())
    with ThreadPoolExecutor(n) as ex: list(ex.map(work, range(n)))
    with open(OUT + '/cpu.txt', 'w') as f:
        for n, (c, t) in sorted(cost.items(), key=lambda x: -x[1][0]): f.write('%s %.0f %.0f\n' % (n, c, t))
    try:
        with open(seen + '.%d' % os.getpid(), 'w') as f: json.dump({**last, **{n: round(t, 1) for n, (c, t) in cost.items()}}, f)
        os.replace(seen + '.%d' % os.getpid(), seen)
    except OSError: pass                                          # (only the order of the next run)


if __name__ == '__main__':
    if sys.argv[1:2] == ['--suite']:
        sys.argv = sys.argv[2:]
        sys.path[0] = os.path.dirname(os.path.abspath(sys.argv[0]))
        patient()
        if cgcache: cgcache.gate()
        runpy.run_path(sys.argv[0], run_name='__main__')
    else: main(sys.argv[1:])
