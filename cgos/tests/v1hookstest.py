#!/usr/bin/env python3
r"""V1HOOKS: more OS hooks for 1.0.0 (REPORT-v1hooks.md).

Sayer, 17 Dec: "other OS hooks other than power-off; as many that are useful". Built: the start
hook (cu-loader branch v1hooks, table id 2: a cold start of the OS opens CG100+ when Start in
CG100+ is On, no key needed) and Battery Warning (System > CG100+: CG100+'s own low-battery
warning can be switched off).

1. setting System > CG100+ > Battery Warning: on the page under Power, after Start in CG100+; On for
           a fresh CG100+ and for a CG100P.CFG from before it; OK flips it, saved; search finds it
           ("battery", "low battery", "warning") and EXE opens the page with it lit
2. warn    On: the low-battery warning as bat2test has it; Off: none (no hold, no box), the dead
           battery's off (PowerOff(0)) still there
3. file    \\fls0\CUHOOKS.BIN with the start entry (SIM_OSHOOK=3, the v1hooks image): Start in
           CG100+ On adds id 2 (after id 1), Casio with Start On is id 2 alone, both off no file;
           SIM_OSHOOK=1 (the v1pwr image: no id 2): never an id 2; the extras off: no file; the
           right file is not written again; CUSTART.BIN (the loader's) still written
4. os      the files CG100+ wrote, read by the Casio Unlocked OS 02.20 and 02.00 images' own hook
           code (cu-loader v1hooks, tests/sh4.py, check-hooks.py's stand-ins): the start hook
           posts its key for every file with id 2 and nothing for the others; the power-off hook
           still runs the payload from the two-entry file and the stock off for id 2 alone
5. src     the wiring: Start in CG100+'s switch syncs the hook file; batt.c asks the setting
    python3 tests/v1hookstest.py [-v] [--previews]   --previews: PNGs in docs/shots/v1hooks/"""
import os, re, sys, glob, struct, subprocess, tempfile, shutil, importlib.util, zlib
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
SIM = '../sim/build/sim'
V = '-v' in sys.argv
PREVIEWS = '--previews' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))


def fnv1a(b):
    h = 0x811C9DC5
    for x in b:
        h = ((h ^ x) * 0x01000193) & 0xFFFFFFFF
    return h


def sim(keys, app='os', extra=None):
    env = dict(os.environ, SIM_APP=app, SIM_RAD='1', SIM_TEXTLOG='1', SIM_FRAMELOG='1', SIM_SLOW='1')
    for k in ('SIM_VANILLA', 'SIM_STORE', 'SIM_THEME', 'SIM_FULL', 'SIM_PANEL', 'SIM_FRAMEDIR', 'SIM_CLOCKLOG',
              'SIM_PAUSELOG', 'SIM_BATT', 'SIM_OSHOOK', 'SIM_LOWER', 'SIM_ADVANCED', 'SIM_SEARCHLOG', 'SIM_HOLDSHOT'):
        env.pop(k, None)
    env.update(extra or {})
    p = subprocess.run([SIM] + keys.split(), env=env, capture_output=True, timeout=300)
    return p.stdout, p.stderr.decode('latin1')


def last(err):
    i = err.rfind('\nKEY ')
    return err[i:] if i >= 0 else err


def texts(err):
    return [(int(a), int(b), c) for a, b, c in (l.split(' ', 3)[1:] for l in last(err).splitlines()
            if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4)]


def ppm(out):
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', out)
    return (int(m.group(1)), int(m.group(2)), out[m.end():]) if m else (0, 0, b'')


def pixel(out, x, y):
    w, h, d = ppm(out)
    i = 3 * (w * y + x)
    return tuple(d[i:i + 3]) if 0 <= x < w and 0 <= y < h else None


def lit(out, err, label):
    """the row named label is lit: Casio's black bar just left of its name (set2test's test)"""
    t = [(x, y) for x, y, s in texts(err) if s == label]
    return bool(t) and pixel(out, t[-1][0] - 3, t[-1][1] + 8) == (0, 0, 0)


AK = ['XTT', 'FRAC', 'SQRT', 'POW', 'SQUARE', 'EXP', 'COMMA', 'SIN', 'COS', 'TAN', 'LPAR', 'RPAR', '7', '8', '9', '4', '5',
      '6', 'MUL', 'DIV', '1', '2', '3', 'PLUS', 'MINUS', '0']


def word(s):
    ws = re.findall(r'[a-z]+', s.lower())
    return ' DOT '.join(' '.join(AK[ord(c) - 97] for c in w) for w in ws)


_enum = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
SI = re.findall(r'\bSI_\w+', _enum[_enum.index('SI_ANGLE'):_enum.index('SI_COUNT\n')])
BW, BS, OA = SI.index('SI_BATTWARN'), SI.index('SI_BOOTSTART'), SI.index('SI_OFFANIM')


def cfg_of(st):
    f = os.path.join(st, 'CG100P.CFG')
    return open(f, 'rb').read() if os.path.exists(f) else None


def file_of(st, name):
    f = os.path.join(st, name)
    return open(f, 'rb').read() if os.path.exists(f) else None


def make_cfg(base, values, count=None):
    """a CG100P.CFG as settings.c writes it (set2test's make_cfg)"""
    b = bytearray(base)
    for k, v in values.items():
        b[12 + k] = v
    if count is not None:
        b[5] = count
    s = 0x5a
    for x in b[:92]:
        s = (s * 31 + x) & 0xffffffff
    b[92:96] = struct.pack('<I', s)
    return bytes(b)


# V110FIXES: each on Casio's own page (all were in System > CG100+)
CG = 'TAN DOWN DOWN DOWN DOWN DOWN DOWN OK' # HOME: System, Battery Settings
PAGE_BW = CG + ' UP'                        # the type, Battery Log, Battery Warning
PAGE_START = 'TAN DOWN DOWN DOWN DOWN DOWN OK UP'    # Power Properties: its last row, a list popup (On, Off)
PAGE_PFX = 'TAN DOWN DOWN DOWN DOWN OK DOWN DOWN DOWN' # Display Settings: Power-off (OK: its page, Style lit)

# 1. setting ----------------------------------------------------------------------------------
jobs = {
    'row': (PAGE_BW, 'os', {}),
    'start': (PAGE_START, 'os', {}),
    'search': ('CATALOG ' + word('battery'), 'os', {'SIM_SEARCHLOG': '1'}),
    'search2': ('CATALOG ' + word('low battery'), 'os', {'SIM_SEARCHLOG': '1'}),
    'search3': ('CATALOG ' + word('warning'), 'os', {'SIM_SEARCHLOG': '1'}),
    'vanilla': (CG, 'os', {'SIM_VANILLA': '1'}),
}
with ThreadPoolExecutor(8) as ex:
    res = dict(zip(jobs, ex.map(lambda j: sim(*j), jobs.values())))
out, err = res['row']
t = texts(err)
names = [s for x, y, s in t if x < 300]
check('setting: Battery Settings has Battery Warning, right after Battery Log',
      'Battery Warning' in names and 'Battery Log' in names
      and names.index('Battery Warning') == names.index('Battery Log') + 1, names)
check('setting: HOME, TAN, DOWN x6, OK, UP lights it', lit(out, err, 'Battery Warning'))
check('setting: ... and Start in CG100+ is the last row of Power Properties', lit(*res['start'], 'Start in CG100+:'))
row = [(x, y) for x, y, s in t if s == 'Battery Warning']
check('setting: the label ends before the switch (15 letters; a switch row fits 18)', row and len('Battery Warning') <= 18, row)
check('setting: hidden with the extras off (Casio\'s one row)', 'Battery Warning' not in res['vanilla'][1])
with tempfile.TemporaryDirectory() as st:
    sim(PAGE_BW, extra={'SIM_STORE': st})
    check('setting: On for a fresh CG100+ (nothing written by looking)', cfg_of(st) is None)
    sim(PAGE_BW + ' OK', extra={'SIM_STORE': st})
    c1 = cfg_of(st)
    check('setting: OK switches it Off, saved in CG100P.CFG (slot %d = 0)' % BW, c1 and c1[12 + BW] == 0, c1 and c1[12 + BW])
    # V1ONB: SI_WELCOME (the welcome tour's flag, not a row) was appended after it: the slot is still the one
    # straight after giac Digits, and the file holds every slot (an older file, count short of it, loads as On below)
    check('setting: ... the slot is the one after giac Digits, in the file (older files load as On)',
          c1 and c1[5] == min(len(SI), 80) and BW == SI.index('SI_GIACDIGITS') + 1, (c1 and c1[5], BW, len(SI)))
    sim(PAGE_BW + ' OK', extra={'SIM_STORE': st})
    c2 = cfg_of(st)
    check('setting: OK again: On again (1)', c2 and c2[12 + BW] == 1)
    OFF_CFG = make_cfg(c2, {BW: 0})
    OLD_CFG = make_cfg(c2, {BW: 0}, count=BW)        # a file from before the setting: count stops short of it
with tempfile.TemporaryDirectory() as st:
    open(os.path.join(st, 'CG100P.CFG'), 'wb').write(OLD_CFG)
    sim(PAGE_BW + ' OK', extra={'SIM_STORE': st})
    c3 = cfg_of(st)
    check('setting: a CG100P.CFG from before it loads as On (OK then switches it Off)', c3 and c3[12 + BW] == 0, c3 and c3[12 + BW])
for k, w in (('search', 'battery'), ('search2', 'low battery'), ('search3', 'warning')):
    s = [l for l in res[k][1].splitlines() if l.startswith('SEARCH ')]
    ids = [int(x) for x in s[-1].rsplit(':', 1)[1].split()] if s else []
    rows = [l.split(' ', 1)[1].split('|') for l in sim('CATALOG ' + word('a'), extra={'SIM_SETLIST': '1'})[1].splitlines()
            if l.startswith('SETROW ')] if k == 'search' else rows
    me = [int(r[0]) for r in rows if r[1] == 'Battery Warning']
    p = ids.index(0xE000 + me[0]) if me and 0xE000 + me[0] in ids else None
    check('search: "%s" lists Battery Warning (row %s)' % (w, None if p is None else p + 1), p is not None and p < 10, ids[:12])
    if k == 'search' and p is not None:
        o2, e2 = sim('CATALOG ' + word(w) + ' DOWN' * p + ' EXE')
        check('search: EXE on it opens Battery Settings with Battery Warning lit, as the route does',
              lit(o2, e2, 'Battery Warning') and o2 == res['row'][0])

# 2. warn -------------------------------------------------------------------------------------
def store_run(keys, cfg, app='os', extra=None):
    with tempfile.TemporaryDirectory() as st:
        if cfg:
            open(os.path.join(st, 'CG100P.CFG'), 'wb').write(cfg)
        return sim(keys, app, dict(extra or {}, SIM_STORE=st))


jobs = {
    'on': ('PAUSE=10500', None, 'os', {'SIM_BATT': '3,17'}),
    'off': ('PAUSE=10500', OFF_CFG, 'os', {'SIM_BATT': '3,17'}),
    'off40': ('PAUSE=40000', OFF_CFG, 'os', {'SIM_BATT': '3,17,17,17'}),
    'offcalc': ('1 PLUS 2 PAUSE=10500', OFF_CFG, 'calc', {'SIM_BATT': '3,17'}),
    'plaincalc': ('1 PLUS 2 PAUSE=10500', OFF_CFG, 'calc', {'SIM_BATT': '3,3'}),
    'dead': ('1 PLUS 2 EXE PAUSE=10500', OFF_CFG, 'calc', {'SIM_BATT': '3,18'}),
}
with ThreadPoolExecutor(8) as ex:
    res = dict(zip(jobs, ex.map(lambda j: store_run(*j), jobs.values())))
warn = ('TEXT 157 45 Warning', 'TEXT 43 76 Low Batteries!', 'TEXT 43 94 Please Replace')
check('warn: On (the default): low (17) read: "Low Batteries!" / "Please Replace", held 3 s',
      all(s in res['on'][1] for s in warn) and 'HOLD 3000' in res['on'][1])
check('warn: Off: no warning, no hold', 'Low Batteries' not in res['off'][1] and 'HOLD' not in res['off'][1])
check('warn: Off: none at 20, 30, 40 s either', 'Low Batteries' not in res['off40'][1] and 'HOLD' not in res['off40'][1])
check('warn: Off: the screen is the app\'s, as with no low reading but the icon',
      'Low Batteries' not in res['offcalc'][1] and texts(res['offcalc'][1]) == texts(res['plaincalc'][1]))
check('warn: Off: a dead battery (18) still switches off (PowerOff(0))',
      'PowerOff(0)' in res['dead'][1], re.findall(r'^(?:OS P|POWER|OFF).*', res['dead'][1], re.M)[:3])

# 3. file -------------------------------------------------------------------------------------
src = open('../src/offhook_bin.c').read()
payload = zlib.decompress(bytes(int(x, 16) for x in re.findall(r'0x([0-9a-f]{2}),', src[src.index('offhook_z['):])))


def made_of(mode):
    """V110FIXES: the entry's word at +24 (oshook.c made_of, no User Name)"""
    return ((int(re.search(r'offhook_sum = 0x([0-9a-f]+);', src).group(1), 16) ^ mode) * 0x01000193 ^ len(payload)) & 0xffffffff


pentry = int(re.search(r'offhook_entry = (\d+);', src).group(1))


def want_file(mode, start):
    """CUHOOKS.BIN as oshook.c should write it: mode None no power-off entry"""
    n = (mode is not None) + bool(start)
    head = b'CUHF' + struct.pack('>HHII', 1, n, 0, 0)
    ents, body = b'', b''
    if mode is not None:
        p = bytearray(payload)
        p[8:12] = struct.pack('>I', mode)
        ents += struct.pack('>HHIIIIII4x', 1, 0, 16 + 32 * n, len(p), 0x8C000000, 0x8C000000 + pentry, fnv1a(p), made_of(mode))
        body = bytes(p)
    if start:
        ents += struct.pack('>H30x', 2)
    return head + ents + body


HF = 'CUHOOKS.BIN'
FILES = {}
with tempfile.TemporaryDirectory() as st:
    hk = {'SIM_STORE': st, 'SIM_OSHOOK': '3', 'SIM_CLOCKLOG': '1'}     # CLOCKLOG: the FILE lines
    _, e = sim('AC', 'os', hk)
    f = file_of(st, HF)
    check('file: v1hooks image, fresh CG100+ (Start Off): the power-off entry alone, as v1pwr wrote it', f == want_file(1, False), f and len(f))
    _, e = sim(PAGE_START + ' OK 1', 'os', hk)
    f = file_of(st, HF)
    FILES['both'] = f
    # V101FIX: with Start On the power-off entry is always there, its mode | 0x100: the payload makes the next ON
    # restart the OS (offhook.c restart_on_on), so the start hook runs after a short off from Casio's HOME too
    check('file: Start in CG100+ On: id 1 (mode 1 | 0x100, V101FIX) then id 2 (%d bytes: 16 + 2 x 32 + the payload at 80)' % len(f or b''),
          f == want_file(0x101, True) and 'FILE WRITE CUHOOKS.BIN' in e, f and f[:8])
    check('file: ... and the loader\'s CUSTART.BIN, as before', file_of(st, 'CUSTART.BIN') == b'CUSTART1CGOS.g3a' + bytes(16))
    _, e = sim('AC', 'os', hk)
    check('file: the next start, the file right: not written again', 'FILE WRITE CUHOOKS' not in e and 'FILE DELETE CUHOOKS' not in e)
    _, e = sim(PAGE_PFX + ' OK OK 4', 'os', hk)
    f = file_of(st, HF)
    FILES['start'] = f
    check('file: Power-off Effect Casio, Start On: id 1 (mode 2 | 0x100: the OS\'s own off, then the restart; V101FIX) and id 2',
          f == want_file(0x102, True), f and f[:16])
    _, e = sim('AC', 'os', hk)
    check('file: ... the next start: not written again', 'FILE WRITE CUHOOKS' not in e and 'FILE DELETE CUHOOKS' not in e)
    _, e = sim(PAGE_PFX + ' OK OK 5', 'os', hk)
    check('file: Off (black) with Start On: mode 0 | 0x100 (V101FIX) and id 2', file_of(st, HF) == want_file(0x100, True))
    _, e = sim(PAGE_PFX + ' OK OK 4', 'os', hk)
    _, e = sim(PAGE_START + ' OK 2', 'os', hk)
    check('file: Casio and Start Off: deleted (the OS\'s own off and start)', file_of(st, HF) is None and 'FILE DELETE CUHOOKS.BIN' in e)
    _, e = sim(PAGE_START + ' OK 1', 'os', hk)
    check('file: Start On again (Casio): id 1 mode 2 | 0x100 and id 2 again (V101FIX)', file_of(st, HF) == want_file(0x102, True))
    _, e = sim('AC', 'os', dict(hk, SIM_VANILLA='1'))
    check('file: the extras off (Casio\'s own screens): deleted', file_of(st, HF) is None)
with tempfile.TemporaryDirectory() as st:
    hk = {'SIM_STORE': st, 'SIM_OSHOOK': '1', 'SIM_CLOCKLOG': '1'}
    _, e = sim(PAGE_START + ' OK 1', 'os', hk)
    FILES['pwr'] = f = file_of(st, HF)
    check('file: v1pwr image (no id 2 in its table), Start On: no id 2, the v1pwr file exactly', f == want_file(1, False), f and f[:8])
    _, e = sim(PAGE_PFX + ' OK OK 4', 'os', hk)
    check('file: ... Casio: deleted, Start On or not', file_of(st, HF) is None)
with tempfile.TemporaryDirectory() as st:
    _, e = sim(PAGE_START + ' OK 1', 'os', {'SIM_STORE': st, 'SIM_CLOCKLOG': '1'})
    check('file: a stock image (no table): never written, Start On or not', file_of(st, HF) is None and 'CUHOOKS' not in e)

# 4. os ---------------------------------------------------------------------------------------
def find_loader():
    for d in [os.path.expanduser('~/dev/cu-loader-v1hooks')] + sorted(glob.glob(os.path.expanduser('~/dev/cu-loader*'))):
        ch = os.path.join(d, 'tests', 'check-hooks.py')
        if os.path.exists(ch) and 'class StartRun' in open(ch).read() and \
                all(os.path.exists(os.path.join(d, 'build', n)) for n in ('os-2.20-cu-876.bin', 'os-2.00-cu-875.bin')):
            return d
    return None


LD = find_loader()
if LD and all(FILES.get(k) for k in ('both', 'start', 'pwr')):
    spec = importlib.util.spec_from_file_location('check_hooks', os.path.join(LD, 'tests', 'check-hooks.py'))
    ch = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ch)
    for v in ch.VERSIONS:
        img = open(os.path.join(LD, v[1]), 'rb').read()
        for key, lab, posted in (('both', 'id 1 + id 2', True), ('start', 'id 2 alone', True), ('pwr', 'id 1 alone (Start Off)', False)):
            run = ch.StartRun(v, img, files={ch.FILE: FILES[key]})
            try:
                p = run.go()
            except ch.Stop as e:
                p = ['stopped: %s' % e]
            posts = [x for x in run.calls if x[0] == 'post']
            check('os %s: start hook, CG100+\'s file with %s: %s' % (v[0], lab, 'the key 0x75F7 posted once' if posted else 'nothing posted'),
                  not p and posts == ([('post', ch.EVENT, 0)] if posted else []), (p, posts))
        run = ch.StartRun(v, img, value=2, files={ch.FILE: FILES['both']})
        p = run.go()
        check('os %s: ... HOME from an app (longjmp 2) with that file: nothing' % v[0],
              not p and not [x for x in run.calls if x[0] == 'post'], p)
        run = ch.Run(v, img, files={ch.FILE: FILES['both']})
        run.cpu.flash_exam = False
        run.go(0x8C000000 + pentry)
        p = ch.problems(run, 0)
        check('os %s: power-off hook, the two-entry file: CG100+\'s payload called (mode 1 | 0x100, V101FIX), then PowerOff(0), all put back' % v[0],
              not p and ('payload',) in run.calls and run.ctx and run.payload_seen[8:12] == b'\0\0\1\1', p)
        # V101FIX: the payload itself (real=True: its code run on this OS image). With 0x100 it sets the one byte
        # PowerOff reads to take its deep branch, so the next ON restarts the OS and the start hook (id 2) runs:
        # Start in CG100+ then works after a short off from Casio's HOME too. Nothing else outside its areas.
        byte = {'02.20': 0x8C073514, '02.00': 0x8C072034}[v[0]]
        allowed = lambda a: (0x8C000000 <= a < 0x8C000000 + ch.VRAM_LEN or ch.SP - 0x400 <= a < ch.SP
                             or ch.VRAM <= a < ch.VRAM + ch.VRAM_LEN or any(b <= a < b + s for b, s in ch.SCRATCH)
                             or a == run.lv_applied)
        APP_OPEN = 0xFD801A34
        for mode, lab, exam in ((0x102, 'Casio + Start', False), (0x102, 'Casio + Start in Exam Mode', True), (0x101, 'CG100+ picture + Start', False), (0x100, 'Off (black) + Start', False),
                          (2, 'Casio, Start Off', False), (1, 'CG100+ picture, Start Off', False)):
            run = ch.Run(v, img, files={ch.FILE: want_file(mode, mode >= 0x100)}, real=True, exam=exam)
            run.cpu.flash_exam = False
            here = run.cpu.map(APP_OPEN, 4)         # LOCK: the app the OS has open; -1 (HOME) with the restart, else as it was
            here[:] = b'\0\0\0\5'
            try:
                run.go()
            except ch.Stop:
                pass                    # (modes 0/1 go on to draw: the harness has no display; the byte is set before)
            want = [byte] if mode & 0x100 and not exam else []
            other = sorted({a for a, n in run.cpu.writes if not allowed(a) and not APP_OPEN <= a < APP_OPEN + 4})
            casio = (mode & 0xff) == 2
            check('os %s: the payload run, %s (mode 0x%X): %s%s' % (v[0], lab, mode,
                  'the OS\'s restart byte 0x%08X set to 1, the open app to HOME and nothing else' % byte if want else 'no byte of the OS\'s written',
                  ', then the OS\'s own off (PowerOff(1))' if casio else ''),
                  other == want and here == (b'\xff' * 4 if want else b'\0\0\0\5') and (not want or run.cpu.get(byte, 1) == b'\1')
                  and (not casio or (run.off and run.off['r4'] == 1)), ([hex(a) for a in other], run.off and run.off['r4']))
        # ... and on an OS image that is not the one it knows (one byte of PowerOff changed), it writes nothing
        bad = bytearray(img)
        po = {'02.20': 0x80306F50, '02.00': 0x802A2428}[v[0]] - 0x80000000 + 0x40
        bad[po] ^= 0x01
        run = ch.Run(v, bytes(bad), files={ch.FILE: want_file(0x102, True)}, real=True)
        run.cpu.flash_exam = False
        try:
            run.go()
        except ch.Stop:
            pass
        other = sorted({a for a, n in run.cpu.writes if not allowed(a)})
        check('os %s: ... PowerOff not the one it knows (a byte changed): the byte left alone, the OS\'s own off' % v[0],
              other == [] and run.off and run.off['r4'] == 1, ([hex(a) for a in other], run.off and run.off['r4']))
        run = ch.Run(v, img, files={ch.FILE: FILES['start']})
        run.cpu.flash_exam = False
        run.go(0x8C000000 + pentry)
        p = ch.problems(run, 0)
        check('os %s: power-off hook, Casio + Start On: the payload called (mode 2 | 0x100, V101FIX: was id 2 alone, no payload)' % v[0],
              ('payload',) in run.calls and run.payload_seen[8:12] == b'\0\0\1\2', p)
else:
    print('v1hookstest: no cu-loader v1hooks (tests/check-hooks.py with StartRun, build/ images): os not run')
    for _ in range(12):
        check('os: (cu-loader v1hooks not here)', False)

# 5. src --------------------------------------------------------------------------------------
sysc = open('../src/sysapp.c').read()
batc = open('../src/batt.c').read()
ohc = open('../src/oshook.c').read()
# V101FIX: the switch redraws at once; CUSTART.BIN and the hook file are written by settings_flush (the idle pause,
# power-off, leaving CG100+), CUSTART.BIN first
check('src: Start in CG100+\'s switch: the files later (V101FIX), CUSTART.BIN and then the hook file',
      re.search(r'set_v\[SI_BOOTSTART\] = p == 0;\s*settings_files_later\(\);', sysc) is not None
      and re.search(r'hook_due = true; settings_start_sync\(\);.*?oshook_begin\(\);', open('../src/settings.c').read(), re.S) is not None)
check('src: batt.c warns only with Battery Warning On (and the extras)',
      re.search(r'if\(low && !warned && os_extras && set_v\[SI_BATTWARN\] == 1\)', batc) is not None)
check('src: oshook.c writes id 2 only when the image\'s table has it (bit 1 << 2) and Start in CG100+ is On with the extras, or a password set (LOCK)',
      'bool start = (ids & 4) && settings_start_on();' in ohc and
      'return lock_exists() || (set_v[SI_BOOTSTART] == 1 && os_extras);' in open('../src/settings.c').read())

# previews ------------------------------------------------------------------------------------
if PREVIEWS:
    from PIL import Image
    d = os.path.join(ROOT, 'docs', 'shots', 'v1hooks')
    os.makedirs(d, exist_ok=True)
    for theme in ('light', 'dark'):
        out, _ = sim(PAGE_BW, 'os', {'SIM_THEME': theme})
        w, h, px = ppm(out)
        Image.frombytes('RGB', (w, h), px).resize((w * 2, h * 2), Image.NEAREST).save(
            os.path.join(d, 'settings-battery-warning-%s.png' % theme))
    print('previews in', d)

print('v1hookstest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
