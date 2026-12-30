"""What every emulator suite starts from, made once for the whole PC: the emulator's drivers, Casio's HOME after a cold start, and
that HOME with the loader, CG100+ and its parts in the storage. Putting CG100+ there through the OS's own file calls is the dearest
thing the suites did (14 CPU seconds a time, dozens of times a run); each now adds its own small files to the saved state and goes on.

A saved state is the whole calculator, byte for byte: a run that goes on from it is the run that made it (the emulator's own tests,
cmd/coresame). Its name is a hash of everything that is in it: the flash, the loader, the build, the emulator's sources, the keys.
Any number of suites and worktrees can ask at once: one makes it, the others wait for it (flock) and cost nothing meanwhile.

    driver('v101boot_emu')            that driver, built: the path of the program
    home(...)                         Casio's HOME, the country set to the United Kingdom, a loader in the storage: a state for load=
    stored(g3a, ...)                  the same with a CG100+ and its parts in the storage, not started
    toured(g3a, tour, ...)            that one started, and the welcome tour gone through: CG100+'s HOME
    after(state, *steps)              the state those keys lead to
    cgemu(steps, g3a=..., ...)        a run of the cgemu program, from such a state

They hold Casio's OS: in ~/.cache/cg100-emu (CG_EMU_STORE), for this user only, never in a repository. The ones not used longest go when
there are more than 3 GB."""
import contextlib, fcntl, glob, hashlib, os, re, shutil, subprocess, time
import partfiles
HERE = os.path.dirname(os.path.abspath(__file__))
H = os.path.expanduser('~')
STORE = os.environ.get('CG_EMU_STORE', os.path.join(H, '.cache/cg100-emu'))
MOST = 3 << 30
# the emulator's sources (its block core; every driver is built from them) and the cgemu program made from the same
EMU_GO = os.environ.get('CG_EMU_GO', os.path.join(H, 'dev/cg100/casio-emu/casio-cg50-v200snap/emu_go'))
VG = os.path.join(H, 'dev/cg100/v1giac')
CGEMU = os.environ.get('CG_CGEMU', os.path.join(VG, 'cgemu'))
STORAGE15 = os.path.join(VG, 'flash-storage.bin')          # OS 02.20 with 15 MB of empty storage
FLASH = os.environ.get('CG_V101_FLASH', os.path.join(H, 'dev/cg100/v101fix/p100/flash-100.bin'))
MPM = os.environ.get('CU_MPM', os.path.join(H, 'dev/cu-loader-v1release/build/mpm.bin'))
GO = shutil.which('go') or os.path.join(H, '.local/go/bin/go')
# V200COUNTRY: a new CG100+ starts in the OS's country, International in this flash: the suites' keys are the United
# Kingdom's, so Casio's own System > Country is set to it first, and an off has the OS save it (SHIFT AC, ON)
CASIO_UK = (['LPAR', 'wait=1500'] + ['DOWN', 'wait=300'] * 3 + ['OK', 'wait=800', 'OK', 'wait=800', '3', 'wait=800', 'HOME', 'wait=1500',
             'SHIFT', 'press=AC', 'wait=8000', 'press=ON', 'wait=4000'])
_sums = {}


def sha(*parts):
    """of files (their bytes) and texts"""
    h = hashlib.sha256()
    for p in parts:
        if os.path.isfile(p):
            st = os.stat(p); k = (p, st.st_mtime_ns, st.st_size)
            if k not in _sums: _sums[k] = hashlib.sha256(open(p, 'rb').read()).digest()
            h.update(_sums[k])
        else: h.update(p.encode())
        h.update(b'\0')
    return h.hexdigest()[:32]


@contextlib.contextmanager
def only_one(name):
    """one at a time on this PC; the others sleep"""
    os.makedirs(STORE + '/locks', exist_ok=True)
    os.chmod(STORE, 0o700)
    with open('%s/locks/%s' % (STORE, name), 'w') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def once(name, make):
    """STORE/name, made by make(path to write to) if it isn't there"""
    p = os.path.join(STORE, name)
    if not os.path.exists(p):
        with only_one(name):
            if not os.path.exists(p):
                t = '%s.%d.new' % (p, os.getpid())
                try:
                    log = make(t)
                    if not os.path.exists(t): raise RuntimeError('%s was not made: %s' % (name, str(log)[-600:]))
                    os.rename(t, p)
                finally:
                    if os.path.isdir(t): shutil.rmtree(t, True)
                    elif os.path.exists(t): os.remove(t)
                room()
    os.utime(p)
    return p


def room():
    """the ones not used longest go; never one of the last two hours (a run may be about to load it)"""
    size = lambda p: sum(os.path.getsize(f) for f in glob.glob(p + '/*')) if os.path.isdir(p) else os.path.getsize(p)
    with contextlib.suppress(OSError):
        l = sorted(((os.path.getmtime(p), size(p), p) for p in glob.glob(STORE + '/*') if not p.endswith('/locks')), reverse=True)
        total = 0
        for t, n, p in l:
            total += n
            if total > MOST and time.time() - t > 7200: shutil.rmtree(p, True) if os.path.isdir(p) else os.remove(p)


def emulator(emu_go=None):
    """a hash of the emulator's sources"""
    d = emu_go or EMU_GO
    return sha(*sorted(f for f in glob.glob(d + '/**/*.go', recursive=True) if not f.endswith('_test.go')), d + '/go.mod')


def driver(folder, emu_go=None):
    """tests/<folder>/main.go, built with the emulator: the path of the program"""
    d, src = emu_go or EMU_GO, os.path.join(HERE, folder, 'main.go')

    def make(t):
        os.makedirs(t + '.src', exist_ok=True)
        try:
            shutil.copy(src, t + '.src/main.go')
            open(t + '.src/go.mod', 'w').write('module drv\n\ngo 1.26\n\nrequire cg50emu v0.0.0\n\nreplace cg50emu => %s\n' % d)
            subprocess.run([GO, 'build', '-o', t, '.'], cwd=t + '.src', check=True)
        finally: shutil.rmtree(t + '.src', True)
    return once('drv-%s-%s' % (folder, sha(src, d, emulator(d))), make)


def link(folder, where, emu_go=None):
    """the driver as the file where (a suite's own WORK/drv)"""
    p = driver(folder, emu_go)
    if not os.path.islink(where) or os.readlink(where) != p:
        with contextlib.suppress(FileNotFoundError): os.remove(where)
        with contextlib.suppress(FileExistsError): os.symlink(p, where)
    return p


def _drv(flash, *steps):
    p = subprocess.run([driver('v101boot_emu'), flash, *steps], capture_output=True, timeout=3600)
    return p.stdout.decode('latin1') + p.stderr.decode('latin1')


def _made(log, *words):
    """the driver says that each step went well, else no state is kept"""
    if not all(w in log for w in words) or 'FAULT' in log: raise RuntimeError('the calculator did not get there: %s' % log[-600:])
    return log


def _put(log):
    """a file that could not be written stays as one of nothing: no state is kept. (No room, -4, is what some suites are after)"""
    if re.search(r'^put \S+ install: (?!.* returned -4$)', log, re.M): raise RuntimeError('a file was not put there: %s' % log[-600:])
    return log


def home(loader=None, flash=None, uk=True):
    """Casio's HOME after a cold start, with that loader in the storage: a state. One called cu.bin (2.1) goes there as the installer
    puts it: under both names, since an OS image from before 2.1 only looks for mpm.bin"""
    loader, flash, k = loader or MPM, flash or FLASH, CASIO_UK if uk else []
    names = ['cu.bin', 'mpm.bin'] if os.path.basename(loader) == 'cu.bin' else ['mpm.bin']
    return once('home-%s.state' % sha(flash, loader, emulator(), ' '.join(k), *(['both names'] if names[1:] else [])),
                lambda t: _made(_drv(flash, 'boot', 'wait=1500', *k, *['put=%s:%s' % (loader, n) for n in names], 'wait=500', 'save=' + t),
                                'boot settled true', *['put %s %d\n' % (n, os.path.getsize(loader)) for n in names]))


def stored(g3a, loader=None, flash=None, uk=True, parts=True):
    """home() with that CG100+ in the storage, and its parts, as the installer leaves it: not started yet. A state"""
    b = home(loader, flash, uk)
    put = (partfiles.puts(g3a) if parts else []) + ['put=%s:CGOS.g3a' % g3a]
    return once('stored-%s.state' % sha(os.path.basename(b), g3a, *(partfiles.paths(g3a) if parts else ['no parts'])),
                lambda t: _made(_drv(flash or FLASH, 'load=' + b, *put, 'save=' + t), 'put CGOS.g3a %d\n' % os.path.getsize(g3a),
                                *(['put %s %d\n' % (n, os.path.getsize(p)) for p, n in partfiles.of(g3a)] if parts else [])))


def after(state, *steps, flash=None, say=()):
    """the state that these keys lead to from that one. A state is what differs from its flash file: flash is the one it was made with.
    say: what the driver's log has to have in it"""
    s = [x for x in steps if x]
    # (a file put there the moment a state is loaded failed at 3 sizes of 12 and stayed as a file of nothing; after 0.3 s at none, 27 Dec 2026)
    if s and s[0].startswith('put='): s.insert(0, 'wait=1000')
    files = [x[4:].rpartition(':')[0] for x in s if x.startswith('put=')]
    return once('after-%s.state' % sha(os.path.basename(state), flash or FLASH, *files, *(x if not x.startswith('put=') else x.rpartition(':')[2] for x in s)),
                lambda t: _put(_made(_drv(flash or FLASH, 'load=' + state, *s, 'save=' + t), *say)))


STARTED = 'launch CGOS.g3a settled true'


def toured(g3a, tour, loader=None, flash=None):
    """CG100+'s HOME: put in the storage, started from the loader's list, the welcome tour done with these keys"""
    return after(stored(g3a, loader, flash), 'launch=CGOS.g3a', 'wait=2000', *tour, flash=flash, say=[STARTED])


def cgemu(steps, g3a, files=(), flash=None, opts=(), timeout=3600):
    """a run of cgemu: files [(path, name)], g3a's parts and g3a ('path' or 'path:name') put in the storage in that order and g3a started (with
    '--os' in opts: not started), then the steps. What is before the steps is kept for the next run that wants the same"""
    path, flash = g3a.split(':')[0], flash or STORAGE15
    files = [*files, *partfiles.of(path)]
    args = [x for f in files for x in ('--file', '%s:%s' % f)] + ['--g3a', g3a]
    os_opt = [o for o in opts if o == '--os']
    run = lambda st, o, s: subprocess.run([CGEMU, '-flash', flash, '-states', st, *o, *s], capture_output=True, text=True, timeout=timeout)

    def cold(t):
        os.makedirs(t)
        return run(t, ['--os'], ['wait=0']).stderr

    def begin(t):
        os.makedirs(t)
        for f in glob.glob(once('cgemu-os-' + sha(CGEMU, flash), cold) + '/*-os.state'): os.link(f, os.path.join(t, os.path.basename(f)))
        p = run(t, [*os_opt, *args], ['wait=0'])
        if p.returncode or not glob.glob(t + '/*-g3a-*.state'): raise RuntimeError('%s did not start: %s' % (g3a, p.stderr[-600:]))
    return run(once('cgemu-' + sha(CGEMU, flash, *os_opt, path, g3a[len(path):], *[x for f in files for x in f]), begin), [*opts, *args], steps)
