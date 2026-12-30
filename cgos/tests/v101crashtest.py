#!/usr/bin/env python3
"""V101CRASH: CG100P.LOG, the calculator's error log (REPORT-v101crash.md, cgos/src/elog.c).

  1. The simulator (its CRASH key: a made-up crash; SIM_FILEFAIL: storage calls that fail): one record an event,
     one write an event, the cap, damaged logs started again, what the installer leaves (an empty file).
  2. What is never in it: what was typed, answers, names and contents of files.
  3. The other caught errors: a damaged picture, CG100P.VAR and CG100P.CFG damaged; the student's own maths
     errors are none.
  4. The crash screen (tests/v101crash_ref/; --update).
  5. The real OS in the emulator (cgemu, both calculator builds): an illegal instruction in Calculate, then RESTART
     or AC; a storage call that really fails; a full and a damaged log.
  6. The two builds: the crash handler and abort() go to CG100+'s own, the normal one stays in what the loader copies to RAM.
    python3 tests/v101crashtest.py [-v] [--update] [name-prefix]"""
import os
import re
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('CG_V101_WORK', os.path.join(HERE, 'out', 'v101crash'))    # a folder a worktree: lanes run at once
import emustore                                  # noqa: E402
import v101emu as V                              # noqa: E402
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
REF = os.path.join(HERE, 'v101crash_ref')
VERB = '-v' in sys.argv
UPDATE = '--update' in sys.argv
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]
CAP = 32768
HEAD = b'CG100P.LOG 1\n'
passed = total = 0
MY = ['CATALOG', '7', 'MINUS', 'DOT', 'EXP', 'COS', 'RPAR', 'SQUARE', 'MUL', 'EXE']      # HOME's search: MY FILES (no EACT.g3a in the store)


def case(name, ok, detail=''):
    global passed, total
    if ONLY and not any(name.startswith(o) for o in ONLY):
        return
    total += 1
    passed += bool(ok)
    if not ok or VERB:
        print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + re.sub(r'(\\n){3,}', ' ...', str(detail))[:700]))


def sim(keys, store, **env):
    e = dict(os.environ, SIM_APP='os', SIM_RAD='1', SIM_LOWER='0', SIM_TEXTLOG='1', SIM_FILELOG='1', SIM_STORE=store)
    e.pop('SIM_VANILLA', None)
    e.update({k: str(v) for k, v in env.items()})
    r = subprocess.run([SIM] + keys, env=e, capture_output=True, timeout=300)
    return r.returncode, r.stdout, r.stderr.decode('latin-1')


def read(store, name='CG100P.LOG'):
    p = os.path.join(store, name)
    return open(p, 'rb').read() if os.path.exists(p) else None


def recs(b):
    """the records of a log, or None if the file isn't in its form"""
    if b is None or not b.startswith(HEAD) or len(b) > CAP or len(b) % 4096 or re.search(rb'[^\n -~]', b):
        return None
    return [r.rstrip(b'\n') + b'\n' for r in re.split(rb'(?m)^(?=== )', b[len(HEAD):]) if r.strip()]


def writes(log):
    return re.findall(r'FILE WRITE(?: PART)? (CG100P\.LOG) ', log)


# V200REAL: the last keys (what a key types is only "key"), the memory, the open parts, the last malloc that got nothing
MORE = rb'(?:keys (?:key|[A-Z<>]+)(?:, (?:key|[A-Z<>]+))*\n)?(?:mem _\w+ [ -~]*\n)*(?:open [ -~]*\n)?(?:last refused[ -~]*\n)?'
CRASH = re.compile(
    rb'== 20\d\d-\d\d-\d\d \d\d:\d\d:\d\d crash\n'
    rb'build \S+ (normal|giac), OS 02\.20\.0000\n'
    rb'in Calculate, screen [0-9A-F]{8}\n' + MORE +
    rb'[A-Z][a-z ]+ \([0-9A-F]{3}\)\n'
    rb'PC ([0-9A-F]{8}) PR ([0-9A-F]{8}) TEA [0-9A-F]{8} SR [0-9A-F]{8} SP [0-9A-F]{8}\n'
    rb'calls((?: [0-9A-F]{8})*)\n'
    rb'((?:log \d+\.\d{3} [ -~]*\n)+)\n?$')
ERROR = re.compile(
    rb'== 20\d\d-\d\d-\d\d \d\d:\d\d:\d\d error\n'
    rb'build \S+ (normal|giac), OS 02\.20\.0000\n'
    rb'in [A-Za-z0-9&+./ -]+, screen [0-9A-F]{8}(?:, popup [ -~]+)?\n' + MORE +
    rb'([ -~]+)\n'
    rb'((?:log \d+\.\d{3} [ -~]*\n)*)\n?$')     # (no log yet when the settings are read)


def what(b):
    """each record's error line; None for a file or a record not in form"""
    r = recs(b)
    if r is None:
        return None
    m = [ERROR.match(x) for x in r]
    return [x.group(2).decode() for x in m] if all(m) else None


def old_log(size=CAP):
    rec = '== 2026-01-01 00:00:%02d error\nbuild old-%04d normal, OS 02.20.0000\nin HOME, screen 00000000\nfile write failed: -11\nlog 1.000 x\n\n'
    t, i = HEAD.decode(), 0
    while len(t) + len(rec % (0, 0)) <= size:
        t += rec % (i % 60, i)
        i += 1
    return t.ljust(size, '\n').encode(), i


def ppm(b):
    m = re.match(rb'P6\n(\d+) (\d+)\n255\n', b)
    return (int(m.group(1)), int(m.group(2)), b[m.end():]) if m else (0, 0, b'')


def frame(name, out):
    """pixels far from the kept frame"""
    from PIL import Image
    w, h, data = ppm(out)
    png = os.path.join(REF, name + '.png')
    if UPDATE and w:
        os.makedirs(REF, exist_ok=True)
        Image.frombytes('RGB', (w, h), data).save(png, optimize=True)
    if not os.path.exists(png):
        return 10 ** 6
    im = Image.open(png).convert('RGB')
    if im.size != (w, h):
        return 10 ** 6
    ref = im.tobytes()
    return sum(1 for i in range(0, len(data), 3) if sum(abs(data[i + k] - ref[i + k]) for k in range(3)) > 48)


SUM = ['OK', '1', 'PLUS', '2', 'EXE']


def sim_cases(d):
    def store(n, **files):
        s = os.path.join(d, n)
        os.makedirs(s)
        for k, b in files.items():
            open(os.path.join(s, 'CG100P.' + k), 'wb').write(b)
        return s

    s = store('clean')
    code, out, log = sim(SUM + ['IDLE', 'HOME', 'IDLE'], s)
    case('clean: nothing went wrong, no file, no write', code == 0 and read(s) is None and not writes(log), log[-300:])

    # a crash
    s = store('crash')
    code, out, log = sim(SUM + ['CRASH'], s)
    case('crash: nothing written by the crash handler', not writes(log) and read(s) is None, writes(log))
    t = [m.group(1) for m in re.finditer(r'(?m)^TEXT \d+ \d+ (.*)$', log[log.rindex('KEY CRASH'):])]
    case('crash: the screen says it, in plain words', t[0] == 'CG100+ stopped because of an error'
         and 'Saved to CG100P.LOG. Casio Unlocked sends it to us next time you plug in.' in ' '.join(t)
         and 'AC: leave CG100+' in t and 'RESTART (on the back): full restart' in t, t)
    case('crash: frame', frame('crash', out) == 0, 'differs')
    s = store('crash2')
    code, out, log = sim(SUM + ['CRASH', 'RESTART'], s)
    r = recs(read(s))
    case('crash: after RESTART one record', r is not None and len(r) == 1 and CRASH.match(r[0]), read(s))
    case('crash: one write', len(writes(log)) == 1, writes(log))
    code, out, log = sim(SUM + ['IDLE', 'HOME', 'IDLE'], s)
    case('crash: the next runs add nothing', len(recs(read(s)) or []) == 1 and not writes(log), read(s))
    code, out, log = sim(SUM + ['CRASH', 'RESTART'], s)
    r = recs(read(s))
    case('crash: a second one piles up', r is not None and len(r) == 2 and all(CRASH.match(x) for x in r), read(s))
    case('crash: added in place, a small write', re.search(r'FILE WRITE PART CG100P\.LOG \d+ (\d+)', log)
         and int(re.search(r'FILE WRITE PART CG100P\.LOG \d+ (\d+)', log).group(1)) < 1400, writes(log))

    # storage calls that fail
    s = store('fail')
    code, out, log = sim(SUM + ['IDLE', '3', 'EXE', 'IDLE', '4', 'EXE', 'IDLE'], s, SIM_FILEFAIL='write:-11')
    w = what(read(s))
    case('file error: one record for one that keeps failing', w is not None and len(w) == 1
         and re.match(r'file (write|create) failed: -11, \d+ bytes, CG100P\.VAR$', w[0]), read(s))
    case('file error: one write', len(writes(log)) == 1, writes(log))
    s = store('logfail')
    code, out, log = sim(SUM + ['CRASH', 'RESTART', 'IDLE', 'OK', '1', 'EXE', 'IDLE', '2', 'EXE', 'IDLE'], s, SIM_FILEFAIL='log:-11')
    case('file error: the log itself cannot be written: one try, no loop', code == 0 and len(writes(log)) == 1 and read(s) is None, writes(log))
    s = store('logfail2', LOG=b'')
    code, out, log = sim(SUM + ['CRASH', 'RESTART'], s)
    case('emptied by the installer: the next record starts it again', len(recs(read(s)) or []) == 1, read(s))

    # the cap
    full, n = old_log()
    s = store('full', LOG=full)
    code, out, log = sim(SUM + ['CRASH', 'RESTART'], s)
    b = read(s)
    r = recs(b)
    case('cap: never over 32 KB', b is not None and len(b) <= CAP, len(b or b''))
    case('cap: the new record is last, the newest old ones kept', r and CRASH.match(r[-1]) and b'old-%04d' % (n - 1) in r[-2], (r or [b''])[-1])
    case('cap: the oldest are gone, whole records', r and b'old-0000' not in b and n * 0.6 < len(r) < n * 0.8
         and all(x.startswith(b'== ') and x.count(b'== 20') == 1 for x in r), len(r or []))
    case('cap: one write', len(writes(log)) == 1, writes(log))
    s = store('many')
    top = 0
    for i in range(160):
        sim(SUM + ['CRASH', 'RESTART'], s)
        top = max(top, len(read(s) or b''))
    r = recs(read(s))
    case('cap: 160 crashes in a row', r and 28000 < top <= CAP and 60 < len(r) < 130 and all(CRASH.match(x) for x in r), (top, len(r or [])))

    # damaged logs
    for name, b in [('rubbish', bytes((7 * j) & 255 for j in range(5000))), ('another file', b'shopping: milk, eggs\n' * 30),
                    ('a byte flipped', HEAD + b'== 2026-01-01 00:00:00 error\nx\x93y\n'), ('cut in its first line', HEAD[:6]),
                    ('far too big', full + b'x' * 60000), ('only line ends', b'\n' * 4096), ('one byte', b'C')]:
        s = store('bad ' + name, LOG=b)
        code, out, log = sim(SUM + ['CRASH', 'RESTART'] + SUM, s)
        r = recs(read(s))
        case('damaged (%s): started again, no crash' % name, code == 0 and r is not None and len(r) == 1 and CRASH.match(r[0]), (code, read(s)))

    # what is never in it
    s = store('private')
    os.makedirs(os.path.join(s, 'My files'))
    open(os.path.join(s, 'My files', 'Zebra secret.png'), 'wb').write(b'\x89PNG\r\n\x1a\nQUOKKA' + b'\0' * 50)
    open(os.path.join(s, 'My files', 'Yak diary.txt'), 'wb').write(b'WOMBAT text')
    code, out, log = sim(MY + ['OK', 'BACK', 'DOWN', 'OK', 'BACK', 'HOME', 'IDLE'], s)
    w = what(read(s))
    case('viewer: File damaged leaves one record', w and len(w) == 1 and w[0].startswith('File damaged: '), read(s))
    case('viewer: one write', len(writes(log)) == 1, writes(log))
    code, out, log = sim(['OK', '5', '8', '0', '8', 'MUL', '9', '7', 'EXE', 'CRASH', 'RESTART'], s)
    code, out, log = sim(['OK', '5', '8', '0', '9', 'MUL', '9', '7', 'EXE', 'IDLE'], s, SIM_FILEFAIL='write:-5')
    b = read(s) or b''
    case('private: three records of it', len(recs(b) or []) == 3, b)
    case('private: no file name, no contents', not re.search(rb'(?i)zebra|secret|yak|diary|quokka|wombat', b), b)
    case('private: not what was typed, not the answer', not re.search(rb'580[89]|563376|563473|97\b', re.sub(rb'(?m)^(==|build|in|PC|calls) .*$', b'', b)), b)
    s = store('mine')
    code, out, log = sim(['OK', '1', 'DIV', '0', 'EXE', 'AC', 'PLUS', 'PLUS', 'MUL', 'EXE', 'AC', 'IDLE', 'HOME', 'IDLE'], s)
    case("the student's own maths errors are no records", code == 0 and read(s) is None and 'ERROR' in log, log[-400:])

    # CG100+'s own files damaged
    good = store('good')
    sim(SUM + ['HOME', 'IDLE'], good)
    var = read(good, 'CG100P.VAR')
    var = var[:16 + struct.unpack('<I', var[8:12])[0]]          # (V200SNAP: then zeros up to a flash block)
    for name, b, want in [('rubbish', b'garbage ' * 100, 'bad header'), ('a byte flipped', var[:-3] + bytes([var[-3] ^ 1]) + var[-2:], 'bad checksum'),
                          ('cut short', var[:len(var) // 2], 'cut short'), ('a wrong size', var[:8] + b'\xff\xff\xff\x7f' + var[12:], 'bad size')]:
        s = store('var ' + name, VAR=b)
        code, out, log = sim(SUM + ['HOME', 'IDLE'], s)
        case('CG100P.VAR damaged (%s): one record' % name, code == 0 and what(read(s)) == ['CG100P.VAR damaged: ' + want], read(s))
    cfg = os.path.join(d, 'cfgmade')
    os.makedirs(cfg)
    sim(['OK', 'SHIFT', 'SETTINGS', 'HOME', 'IDLE'], cfg)       # the angle unit, saved
    c = read(cfg, 'CG100P.CFG')
    if c:
        s = store('cfg', CFG=c[:12] + bytes([c[12] ^ 1]) + c[13:])
        code, out, log = sim(SUM + ['HOME', 'IDLE'], s)
        one = what(read(s))
        sim(SUM + ['HOME', 'IDLE'], s)
        case('CG100P.CFG damaged: one record, not one a start', one == ['CG100P.CFG damaged: factory settings'] and what(read(s)) == one, read(s))
    else:
        case('CG100P.CFG damaged: one record, not one a start', False, 'no CG100P.CFG made')


# ---------------------------------------------------------------- the real OS

def build():
    os.makedirs(V.WORK, exist_ok=True)
    os.chmod(V.WORK, 0o700)
    os.makedirs(os.path.join(V.WORK, 'shots'), exist_ok=True)
    emustore.link('v101crash_emu', os.path.join(V.WORK, 'drv'))


def emu(st, tag, *steps):
    """the log after these steps"""
    out = os.path.join('shots', tag + '.log')
    p = os.path.join(V.WORK, out)
    if os.path.exists(p):
        os.remove(p)
    say = V.drv('load=' + st, *steps, 'get=CG100P.LOG:' + out)
    return (open(p, 'rb').read() if os.path.exists(p) else None), say


def emu_cases(d):
    miss = V.missing() + [g for g in (V.NORMAL, V.GIAC) if not os.path.exists(g)]
    names = ['%s: %s' % (k, n) for k in ('normal', 'giac') for n in (
        'RESTART after a crash: one record', 'the record has the code that called', 'AC after a crash: one record',
        'a full log: the cap, the new one last', 'a damaged log: started again', 'a storage call that fails: one record',
        'RAM lost: no record, no harm')]
    if miss:
        for n in names:
            case('cgemu ' + n, False, 'missing: ' + ', '.join(miss))
        return
    build()
    full, n = old_log()
    files = {'full': full, 'bad': bytes((7 * j) & 255 for j in range(5000))}
    for k, b in files.items():
        open(os.path.join(d, k), 'wb').write(b)
    bad = ['pc=8C000001', 'wait=500']
    again = ['launch=CGOS.g3a', 'wait=3000', 'restart']
    jobs = []
    # V200GIAC: one build; the record says "giac" when giac was asked since the start: x^4-4x^3+2x^2+4x-1=0
    ask = [x for key in 'AC EXE SHIFT CATALOG MUL 9 RPAR 2 SQUARE EXE XTT POW 4 RIGHT MINUS 4 XTT POW 3 RIGHT PLUS 2 XTT SQUARE PLUS 4 XTT MINUS 1 SHIFT LPAR 0 EXE'.split() for x in (key, 'wait=700')]
    for k, g in (('normal', V.NORMAL), ('giac', V.GIAC)):
        st = V.installed(g, 'crash-' + k, V.TOUR_START_OFF)
        jobs += [
            (k, 'restart', st, [*SUM, *(ask + ['wait=2000'] if k == 'giac' else []), *bad, 'panel=shots/%s-crash.png' % k, 'restart', *again]),
            (k, 'ac', st, [*SUM, *bad, 'AC', 'wait=2000', 'EXE', 'wait=4000', 'restart']),
            (k, 'full', st, [*SUM, *bad, 'restart', 'put=%s:CG100P.LOG' % os.path.join(d, 'full'), 'wait=500', *again]),
            (k, 'bad', st, [*SUM, *bad, 'restart', 'put=%s:CG100P.LOG' % os.path.join(d, 'bad'), 'wait=500', *again]),
            (k, 'fail', st, ['failcreate=CG100P.VAR:-11', *SUM, 'wait=8000', '3', 'EXE', 'wait=8000', 'failcreate=', '4', 'EXE', 'wait=8000', 'restart']),
            (k, 'lost', st, [*SUM, *bad, 'restart=lost', *again])]
    with ThreadPoolExecutor(6) as ex:
        got = dict(((k, t), r) for (k, t, _, _), r in zip(jobs, ex.map(lambda j: emu(j[2], j[0] + '-' + j[1], *j[3]), jobs)))
    for k in ('normal', 'giac'):
        b, say = got[k, 'restart']
        r = recs(b)
        m = CRASH.match(r[0]) if r else None
        case('cgemu %s: RESTART after a crash: one record' % k, r and len(r) == 1 and m and m.group(1).decode() == k
             and m.group(2) == b'8C000001', (b, say[-300:]))
        case('cgemu %s: the record has the code that called' % k, m and len(m.group(4).split()) >= 4
             and 0x300000 <= int(m.group(3), 16) < 0xB00000, b)
        b, say = got[k, 'ac']
        r = recs(b)
        case('cgemu %s: AC after a crash: one record' % k, r and len(r) == 1 and CRASH.match(r[0]), (b, say[-300:]))
        b, say = got[k, 'full']
        r = recs(b)
        case('cgemu %s: a full log: the cap, the new one last' % k, r and len(b) <= CAP and len(r) > n * 0.6
             and b'old-0000' not in b and CRASH.match(r[-1]), (len(b or b''), say[-300:]))
        b, say = got[k, 'bad']
        r = recs(b)
        case('cgemu %s: a damaged log: started again' % k, r and len(r) == 1 and CRASH.match(r[0]), (b, say[-300:]))
        b, say = got[k, 'fail']
        w = what(b)
        case('cgemu %s: a storage call that fails: one record' % k, w and len(w) == 1
             and re.match(r'file (write|create) failed: -11, \d+ bytes, CG100P\.VAR$', w[0]), (b, say[-300:]))
        b, say = got[k, 'lost']
        case('cgemu %s: RAM lost: no record, no harm' % k, b is None, (b, say[-300:]))


def build_cases(d):
    cm = open(os.path.join(HERE, '..', 'CMakeLists.txt')).read()
    case('build: the crash handler and abort() go to CG100+', '--wrap=cu_panic_show' in cm and '--wrap=abort' in cm, '')
    n = os.path.getsize(V.NORMAL) if os.path.exists(V.NORMAL) else 0
    case('build: the normal one is in what the loader copies to RAM', 0 < n <= 0x377000, n)
    sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
    import packcore
    for k, g in (('normal', V.NORMAL), ('giac', V.GIAC)):
        b = packcore.unpack(open(g, 'rb').read()) if os.path.exists(g) else b''       # (V210PACK: as it is once it has unpacked itself)
        case('build: %s has the log' % k, b'CG100P.LOG 1\n' in b and b'Saved to CG100P.LOG.' in b, '')


with tempfile.TemporaryDirectory(prefix='v101c') as d:
    for f in (sim_cases, build_cases, emu_cases):
        sub = os.path.join(d, f.__name__)
        os.makedirs(sub)
        f(sub)
print('passed %d of %d' % (passed, total))