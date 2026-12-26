#!/usr/bin/env python3
"""V200STOP: AC stops anything that takes long, the busy icon turns while it works (REPORT-v200stop.md).

1. stop   the simulator: the long work of each app, AC at its first look, a third of the way, two thirds and the last
          one: "Break" (or, in an extra after an answer, nothing), the screen Casio goes back to, what was typed still
          there, and the same work run again gives what it gives undisturbed. SHIFT AC: no message
2. ans    Calculate after a stop: Ans, the variables (the sum's own letter too), the lists and the history as before
3. casio  with + off the screens of a stop are Casio's, pixel for pixel (v200stop_ref: OS 02.20 in cgemu)
4. icon   the ring: only through busy_draw, only after WORK_SHOW_MS, gone when the work ends, in every theme
5. emu    CG100+ in cgemu, both builds: AC to the message, 100 stops and the memory, the ring's place and first moment
    python3 tests/v200stoptest.py [-v] [part ...]
Prints 'passed N of M'."""
import io, os, re, shutil, subprocess, sys, tempfile
import scratch
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['stop', 'ans', 'casio', 'emu']
SIM = os.environ.get('SIM', '../sim/build/sim')
passed = total = 0
TMP = tempfile.mkdtemp(prefix='v200stop-')
CSV = ''.join('%.9g,%.9g,%d\n' % ((i * 37 % 211) / 7, 3 + (i * 29 % 97) / 8, i * 53 % 89 + 1) for i in range(999))


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:400]))


nstore = 0


def store():
    global nstore
    nstore += 1
    d = os.path.join(TMP, 's%d' % nstore)
    os.makedirs(d)
    open(d + '/LONG.CSV', 'w').write(CSV)
    return d


def sim(keys, st=None, **kw):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_RAD='1', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_SLOW='1', SIM_WORKLOG='1')
    if st: e['SIM_STORE'] = st
    e.update({k: str(v) for k, v in kw.items()})
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=600)
    err = p.stderr.decode('latin1')
    return p.stdout, err[err.rfind('\nKEY '):], err


def texts(log): return [l.split(' ', 3)[3] for l in log.splitlines() if re.match(r'TEXT -?\d+ -?\d+ .', l)]
def maths(log): return [l.split(' ', 3)[3] for l in log.splitlines() if re.match(r'(MATH|FIELD) -?\d+ -?\d+ .', l)]
def img(out): return Image.open(io.BytesIO(out)).convert('RGB')


def works(err, nkeys):
    """the works begun after the nkeys-th key was read: {number: looks}"""
    key, late, looks = 0, [], {}
    for l in err.splitlines():
        if l.startswith('KEY '): key += 1
        elif l.startswith('WORKON ') and key >= nkeys: late.append(int(l.split()[1]))
        elif l.startswith('WORK '): looks[int(l.split()[1])] = int(l.split()[2])
    return {w: looks.get(w, 0) for w in late}


SUM = '1 CATALOG 2 4 SIN XTT RPAR RIGHT XTT RIGHT 1 RIGHT 3 0 0'
NEST = 'SIN COS SIN COS XTT RPAR RPAR RPAR RPAR'
LISTS = '4 TOOLS 6 1 OK OK '
SEQ = 'FRAC TOOLS 2 SIN ALPHA XTT RPAR EXE ALPHA XTT EXE 1 EXE 9 9 9 EXE 1 EXE DOWN '
SOLVER = '2 DOWN DOWN OK EXP XTT RIGHT SHIFT LPAR XTT SQUARE PLUS 9 EXE'
FIRST = ('Equation: Solver', 'Dynamic: the frames')
# name, keys up to the one that starts the work, that key, the keys after "Break" that run it again
CASES = [
    ('Calculate: a sum', SUM, 'EXE', 'EXE'),
    ('Calculate: an integral', '1 CATALOG 2 3 SIN XTT SQUARE RPAR RIGHT 0 RIGHT 9', 'EXE', 'EXE'),
    ('Calculate: a sum of sums', '1 CATALOG 2 4 CATALOG 2 4 XTT SQUARE RIGHT XTT RIGHT 1 RIGHT 3 0 RIGHT RIGHT XTT RIGHT 1 RIGHT 2 0', 'EXE', 'EXE'),
    ('Calculate: a power of 99 figures and more', '1 9 POW 7 0', 'EXE', 'EXE'),
    ('Calculate: solve(', '1 XTT POW 3 RIGHT MINUS 7 XTT PLUS 6 SHIFT LPAR 0', 'EXE', 'EXE'),
    ('Graph&Table: a graph', '5 %s EXE NEXTTAB' % NEST, 'EXE', 'NEXTTAB EXE'),
    ('Graph&Table: a table', '5 %s EXE DOWN DOWN' % NEST, 'EXE', 'EXE'),
    ('3D Graph: the sampling', '9 EXE 2 %s EXE DOWN EXE' % NEST, 'EXE', 'EXE EXE'),
    ('Recursion: the table', '7 SIN ALPHA 8 RPAR EXE EXE EXE', 'NEXTTAB', 'NEXTTAB'),
    ('Dynamic: the frames', 'XTT TOOLS 1 1 NEXTTAB TOOLS 1 1 EXE 3 EXE BACK 2 4 BACK UP OK', 'OK', 'OK OK'),
    ('Equation: Solver', SOLVER, 'NEXTTAB', 'NEXTTAB'),
    ('Statistics: 999 rows from a file', '4 TOOLS 6 1 OK', 'OK', 'OK'),
    ('Statistics: 1-Variable, 999 rows', LISTS + 'OK UP', 'EXE', 'EXE'),
    ('Statistics: SinReg, 999 rows', LISTS + 'OK DOWN OK UP UP OK DOWN DOWN DOWN', 'EXE', 'EXE'),
    ('Statistics: a scatter graph, 999 rows', LISTS + 'OK OK 2 UP', 'EXE', 'EXE'),
    ('Distribution: P(X=k) for 1 to 999', '3 OK OK 2 DOWN DOWN 2 EXE 5 EXE 9 9 9 EXE 0 DOT 3 EXE', 'NEXTTAB', 'NEXTTAB'),
    ('Distribution: a graph', '3 EXE DOWN DOWN 4 9 9 9 9 EXE 9 9 9 9 9 EXE DOT 5 EXE DOWN', 'EXE', 'EXE'),
    ('Spreadsheet: a sequence of 999', SEQ, 'EXE', 'EXE'),
    ('Spreadsheet: a formula in 999 cells', SEQ + 'EXE RIGHT TOOLS 1 SHIFT LPAR SIN ALPHA XTT 1 RPAR PLUS ALPHA XTT 1 EXE OK RIGHT RIGHT RIGHT RIGHT RIGHT DEL 9 9 9 EXE DOWN', 'EXE', None),
    ('Prob Sim: 999 rolls', 'SIN DOWN OK 9 9 9 EXE', 'NEXTTAB', None),
]


def stop(c):
    name, keys, go, again = c
    r = []
    nk = len((keys + ' ' + go).split())
    whole, wlog, err = sim(keys + ' ' + go, store())
    w = works(err, nk)
    if not w: return [(name + ': its loops ask', False, 'no work')]
    n = max(w, key=w.get) if name not in FIRST else min(k for k in w if w[k])       # (the longest; an extra after the answer is quiet)
    r.append((name + ': its loops ask (%d times)' % w[n], w[n] >= 2, w))
    r.append((name + ': undisturbed, no Break', 'Break' not in texts(wlog), texts(wlog)))
    for at in sorted({1, w[n] // 3 + 1, 2 * w[n] // 3 + 1, w[n]}):
        env = {'SIM_STOPAT': '%d:%d' % (at, n)}
        _, log, _ = sim(keys + ' ' + go, store(), **env)
        r.append(('%s: AC at look %d: Break' % (name, at), 'Break' in texts(log), texts(log)[-6:]))
        if again is None: continue
        out, log, _ = sim('%s %s AC %s' % (keys, go, again), store(), **env)
        r.append(('%s: ... at look %d, run again: as undisturbed' % (name, at), out == whole, texts(log)[-6:]))
    out, log, _ = sim(keys + ' ' + go, store(), SIM_STOPAT='2:%d:off' % n)
    r.append((name + ': SHIFT AC stops it too, without a message', 'Break' not in texts(log), texts(log)[-6:]))
    return r


if 'stop' in PARTS:
    with ThreadPoolExecutor(12) as pool:
        for rows in pool.map(stop, CASES):
            for n, ok, why in rows: check(n, ok, why)



#---- ans --------------------------------------------------------------------------------------------------------
if 'ans' in PARTS:
    # x from the Solver, Ans, three lists, a history; then a line typed, worked out, stopped and cleared, or only typed and cleared
    PREP = LISTS + 'HOME ' + SOLVER + ' NEXTTAB HOME 1 7 EXE 3 PLUS 5 EXE '
    LOOKS = (('the history and an empty line', ''), ('Ans', 'PLUS 1 EXE'), ('x', 'XTT EXE'), ('A', 'ALPHA XTT EXE'), ('N', 'ALPHA 8 EXE'), ('the lists', 'HOME 4'))
    def one(j):
        line, look, stopped = j
        keys = PREP + line
        if not stopped: return sim('%s AC %s' % (keys, look), store())[0]
        _, _, err = sim(keys + ' EXE', store())
        w = works(err, len(keys.split()) + 1)
        n = max(w, key=w.get)
        env = {'SIM_STOPAT': '%d:%d' % (max(2, w[n] // 2), n)}
        said = 'Break' in texts(sim(keys + ' EXE', store(), **env)[1])
        return sim('%s EXE AC AC %s' % (keys, look), store(), **env)[0], said
    LINES = (('a sum in x', SUM[2:]), ('a sum in N', 'CATALOG 2 4 SIN ALPHA 8 RPAR RIGHT ALPHA 8 RIGHT 1 RIGHT 3 0 0'),
             ('Ans + an integral', 'PLUS CATALOG 2 3 SIN XTT SQUARE RPAR RIGHT 0 RIGHT 9'))
    J = [(l, k, s) for _, l in LINES for _, k in LOOKS for s in (True, False)]
    with ThreadPoolExecutor(12) as pool: R = dict(zip(J, pool.map(one, J)))
    for name, l in LINES:
        for what, k in LOOKS:
            (a, said), b = R[l, k, True], R[l, k, False]
            check('ans: %s stopped and cleared: %s as if it was never run' % (name, what), said and a == b, said)


#---- casio ------------------------------------------------------------------------------------------------------
def bars(im):                   # (the scroll bar's columns, as in every suite: CG100+ draws none in the + off frames)
    im = im.copy()
    im.paste((0, 0, 0), (379, 24, 384, 192))
    return im.point(lambda v: v >> 3 << 3)


if 'casio' in PARTS:
    N = lambda n: ' '.join(['SIN COS'] * n) + ' XTT' + ' RPAR' * (2 * n)
    C_SUM = '1 CATALOG 2 4 XTT SQUARE RIGHT XTT RIGHT 1 RIGHT 2 0 0 0 0 EXE'
    C_INT = '1 CATALOG 2 3 SIN XTT SQUARE RPAR RIGHT 0 RIGHT 9 9 EXE'
    C_SN = '1 CATALOG 2 5 SIN XTT RPAR MINUS XTT DIV 9 EXE'
    C_G = '5 %s EXE NEXTTAB EXE' % N(4)
    C_3 = '9 EXE 2 %s PLUS ALPHA MINUS EXE DOWN EXE EXE' % N(3)
    C_D = 'XTT ALPHA XTT MUL %s EXE NEXTTAB DOWN EXE EXE' % N(3)
    C_P = 'SIN DOWN OK 9 9 9 EXE NEXTTAB'
    C_B = '3 EXE DOWN DOWN 4 9 9 9 9 EXE 9 9 9 9 9 EXE DOT 5 EXE DOWN EXE AC'
    for name, keys, at in (('sum-break', C_SUM, '50'), ('sum-after', C_SUM + ' AC 7', '50'), ('int-break', C_INT, '50'), ('int-after', C_INT + ' AC 7', '50'),
                           ('solven-break', C_SN, '20'), ('solven-after', C_SN + ' AC 7', '20'), ('graph-break', C_G, '4'), ('graph-after', C_G + ' AC', '4'),
                           ('gsolve-break', C_G + ' TOOLS 2 1', '2:4'), ('gsolve-after', C_G + ' TOOLS 2 1 AC', '2:4'), ('g3-break', C_3, '100'), ('g3-after', C_3 + ' AC', '100'),
                           ('dyna-break', C_D, '20'), ('dyna-after', C_D + ' AC', '20'), ('prob-break', C_P, '84'), ('prob-after', C_P + ' AC', '84'), ('binom-after', C_B, '2')):
        im = bars(img(sim(keys, SIM_VANILLA=1, SIM_LOWER=0, SIM_STOPAT=at)[0]))
        ref = bars(Image.open('v200stop_ref/%s.png' % name).convert('RGB'))
        d = ImageChops.difference(im, ref).convert('L')
        check('casio: %s, pixel for pixel' % name, d.getbbox() is None, (d.getbbox(), sum(d.histogram()[1:])))


#---- emu ----------------------------------------------------------------------------------------------------------
WORK = os.environ.get('CG_V200STOP_WORK', os.path.join(HERE, 'out', 'v200stop'))      # a folder a worktree: lanes run at once
SIN4 = 'SIN COS SIN COS XTT RPAR RPAR RPAR RPAR'
SUM4 = 'CATALOG 2 4 SIN XTT RPAR RIGHT XTT RIGHT 1 RIGHT 9 9 9 9'
# what is stopped, its keys, the one that starts it, AC so many ms after that
EMU = [
    ('a sum', '1 ' + SUM4, 'EXE', (300, 1000)),
    ('an integral', '1 CATALOG 2 3 SIN XTT SQUARE RPAR RIGHT 0 RIGHT 9 9', 'EXE', (400, 1500)),
    ('solve( with 71570 = x^5-2', '1 5 POW XTT MINUS 2 RIGHT SHIFT LPAR 7 1 5 7 0', 'EXE', (700, 5000)),
    ('a graph', '5 %s EXE NEXTTAB' % SIN4, 'EXE', (250,)),
    ('a 3D graph', '9 EXE 2 %s PLUS ALPHA MINUS EXE DOWN EXE' % SIN4, 'EXE', (400, 1500)),
    ('the Solver', '2 DOWN DOWN DOWN EXE SIN 2 XTT RPAR SHIFT LPAR COS XTT RPAR EXE', 'NEXTTAB', (500, 1500)),
    ('SinReg over 999 rows', LISTS + 'OK DOWN OK UP UP OK DOWN DOWN DOWN', 'EXE', (500, 6000)),
    ('a sequence of 999 cells', SEQ, 'EXE', (400, 900)),
    ('999 rolls', 'SIN DOWN OK 9 9 9 EXE', 'NEXTTAB', (700,)),
    ('999 rows from a file', '4 TOOLS 6 1 OK', 'OK', (500, 1200)),
]


def emu():
    os.environ['CG_V101_WORK'] = WORK + '/base'
    import emustore
    import v101emu as E
    from onbcfg import seen_cfg
    if E.missing(): print('emu: not run, no ' + ', '.join(E.missing())); return
    for d in (WORK, WORK + '/base'): os.makedirs(d, exist_ok=True)
    os.chmod(WORK, 0o700)
    E.build()
    emustore.link('v200snap_emu', WORK + '/drv')

    def drv(*steps):
        p = subprocess.run([WORK + '/drv', E.FLASH] + list(steps), capture_output=True, timeout=3600, cwd=WORK)
        return p.stdout.decode('latin1') + p.stderr.decode('latin1')

    def installed(name, g3a, theme, full):
        """that CG100+ at its HOME: a state"""
        d = bytearray(open(seen_cfg(), 'rb').read()[:96])
        enum = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
        si = re.findall(r'\bSI_\w+', enum[enum.index('SI_ANGLE'):enum.index('SI_COUNT')])
        d[6], d[12 + si.index('SI_THEME')], d[12 + si.index('SI_ANGLE')] = full, theme, 1
        s = 0x5a
        for x in d[:92]: s = (s * 31 + x) & 0xffffffff
        d[92:96] = s.to_bytes(4, 'big')
        c, lst, st, kf = WORK + '/%s.cfg' % name, WORK + '/LONG.CSV', WORK + '/%s.state' % name, WORK + '/%s.key' % name
        open(c, 'wb').write(d)
        open(lst, 'w').write(CSV)
        b = emustore.stored(g3a)
        key = E.sha(b, c, lst, WORK + '/drv')
        if not os.path.exists(st) or not os.path.exists(kf) or open(kf).read() != key:
            o = drv('load=' + b, 'put=%s:CG100P.CFG' % c, 'put=%s:LONG.CSV' % lst, 'launch=CGOS.g3a', 'wait=9000', 'save=' + st)
            if emustore.STARTED in o: open(kf, 'w').write(key)
            else: print('not installed: %s: %s' % (name, o[-300:]))
        return st

    # (slowly: in OLED with Full Screen a key now and then is lost when typed faster, docs/reports/REPORT-v200smooth.md, 6)
    P = lambda keys: [x for k in keys.split() for x in ('down=' + k, 'wait=80', 'up=' + k, 'wait=420')]
    with ThreadPoolExecutor(int(os.environ.get('CG_V200STOP_JOBS', '10'))) as pool:
        S = {n: pool.submit(installed, n, g, t, f) for n, g, t, f in (('normal', E.NORMAL, 0, 0), ('giac', E.GIAC, 0, 0), ('amber', E.NORMAL, 19, 0), ('oledfull', E.NORMAL, 22, 1))}
        S = {n: s.result() for n, s in S.items()}
        run = lambda st, *s: pool.submit(drv, 'load=' + S[st], 'wait=300', *s)

        # AC: the message is there at once
        J = [(st, n, at, run(st, *P(keys), 'acat=%s:%d:9000' % (go, at), 'panel=%s/%s-%s-%d.png' % (WORK, st, re.sub(r'\W', '', n), at)))
             for st in ('normal', 'giac') for n, keys, go, ats in EMU for at in ats]
        # up to 100 stops in a row: the blocks of memory that are taken
        def blocks(o): return re.findall(r'^peek \S+ ((?:[0-9a-f]{2} ?)+)', o, re.M)
        nm = lambda f: {l.split()[-1]: int(l.split()[0], 16) for l in subprocess.run(['nm', f], capture_output=True, text=True).stdout.splitlines() if len(l.split()) == 3}
        ELF = {'normal': '../build-cg/cgos', 'giac': '../build-cg/cgos'}
        M = {}
        for st in ELF:
            at = next(v for k, v in nm(ELF[st]).items() if k.startswith('_arenas') and v >> 24 == 8)       # (in RAM; LTO may add to its name)
            ptr = [int(x, 16) for x in re.findall('.{8}', blocks(drv('load=' + S[st], 'peek=%08x:32' % at))[0].replace(' ', ''))]
            heaps = ['peek=%08x:20' % (p + 36) for p in ptr if p]
            for n, keys, go, wait in (('a sum', EMU[0][1], 'EXE', 350), ('solve(', EMU[2][1], 'EXE', 900), ('a graph', EMU[3][1], 'EXE', 300)):
                again = ['down=' + go, 'wait=110', 'up=' + go, 'wait=%d' % (wait - 110), 'press=AC', 'wait=500', 'press=AC', 'wait=300'] + (P('NEXTTAB') if n == 'a graph' else [])
                M[st, n] = run(st, *P(keys), *again * 3, *heaps, 'panel=%s/%s-m0.png' % (WORK, st), *again * (100 if n == 'a sum' else 30), *heaps, 'panel=%s/%s-m1.png' % (WORK, st), *(P('1') if n == 'a graph' else []))
        # giac answers after three stops in the middle of its work as if nothing had been
        L = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR', L='RPAR', M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
        Q4 = '1 SHIFT CATALOG ' + ' '.join(L[c] for c in 'SOLVE') + ' EXE XTT POW 4 RIGHT MINUS 4 XTT POW 3 RIGHT PLUS 2 XTT SQUARE PLUS 4 XTT MINUS 1 SHIFT LPAR 0'
        G1 = run('giac', *P(Q4), 'press=EXE', 'wait=15000', 'panel=%s/giac-1.png' % WORK)
        AT = (150, 250, 350)
        G2 = run('giac', *P(Q4), *[x for at in AT for x in ('press=EXE', 'wait=%d' % at, 'press=AC', 'wait=600', 'panel=%s/giac-at%d.png' % (WORK, at), 'press=AC', 'wait=600')],
                 'press=EXE', 'wait=15000', 'panel=%s/giac-2.png' % WORK)
        # the ring
        T = {st: run(st, *P('1 ' + SUM4), 'seqname=%s/ring-%s' % (WORK, st), 't0', 'down=EXE', 'trace=5:22', 'up=EXE', 'trace=5:460', 'press=AC', 'wait=800', 'panel=%s/ring-%s-end.png' % (WORK, st)) for st in S}
        # ... beside "One Moment Please", whose bar is drawn again and again (a sphere of 25 x 25)
        SPH = '9 OK 1 DOWN DOWN OK OK 0 EXE 0 EXE 0 EXE 2 EXE EXE NEXTTAB'
        # (+ off, as Casio's: V200G3D has no pop-up for a sphere with the extras on)
        G = run('normal', 'poke=%x:00' % nm(ELF['normal'])['_os_extras'], *P(SPH), 'seqname=%s/ring-3d' % WORK, 't0', 'down=OK', 'trace=5:22', 'up=OK', 'trace=5:300')
        Q = {st: run(st, *P('1 1 PLUS 2'), 'seqname=%s/quick-%s' % (WORK, st), 't0', 'down=EXE', 'trace=5:22', 'up=EXE', 'trace=5:200') for st in S}

        for st, n, at, f in J:
            o = f.result()
            m = re.search(r'^ACAT \S+ (\d+) ms, last frame (-?\d+)', o, re.M)
            check('emu: %s: AC %d ms into %s: over within 0.2 s' % (st, at, n), m and int(m[1]) <= 200 and 'FAULT' not in o, m.group(0) if m else o[-300:])
        for (st, n), f in M.items():
            b = blocks(f.result())
            h = len(b) // 2
            live = lambda x: [int(y.replace(' ', '')[:8], 16) for y in x]
            check('emu: %s: %s stopped again and again: as many blocks of memory taken as after 3 (%s)' % (st, n, live(b[:h])), h and live(b[:h]) == live(b[h:]), (live(b[:h]), live(b[h:])))
        def px(f):                  # (the blinking cursor aside)
            im = Image.open(WORK + '/' + f).convert('RGB')
            im.paste((0, 0, 0), (0, 140, 24, 170))
            return im.tobytes()
        G1.result(), G2.result()
        check('emu: giac: stopped 3 times, then the same answer as without', px('giac-2.png') == px('giac-1.png'))
        check('emu: giac: ... each time with Break', len({px('giac-at%d.png' % at) for at in AT}) == 1 and px('giac-at150.png') != px('giac-1.png'))
        ring = Image.open('v200stop_ref/ring.png').convert('RGB')
        q9 = lambda im: im.point(lambda v: v >> 3 << 3).tobytes()
        def frames(o): return [(float(a), p) for a, p in re.findall(r'^T ([\d.]+) lit 1 fnv \w+ (\S+)', o, re.M)]
        BOX, RING = (360, 0, 396, 28), (360, 5, 390, 27)       # where it can be (Full Screen too), and Casio's place
        fr = [q9(Image.open(p).convert('RGB').crop(RING)) for t, p in frames(G.result())]
        art = [q9(ring.crop((30 * k, 0, 30 * k + 30, 22))) for k in range(4)]
        first = next((k for k, f in enumerate(fr) if f in art), len(fr))
        end = next((k for k in range(first, len(fr)) if fr[k] not in art), len(fr))       # (the picture: no ring any more)
        check('emu: a 3D graph: the ring stays while the bar grows', end - first >= 8 and not any(f in art for f in fr[end:]), (first, len(fr), [f in art for f in fr]))
        for st in S:
            fr = [(t, Image.open(p).convert('RGB')) for t, p in frames(T[st].result())]
            bare = next(im for t, im in reversed(fr) if t < 100).crop(BOX)
            on = [(t, im) for t, im in fr if im.crop(BOX).tobytes() != bare.tobytes()]
            check('emu: %s: the ring comes 100 to 250 ms after EXE' % st, on and 100 <= on[0][0] <= 260, on[0][0] if on else 'never')
            looks = [k for k, (t, im) in enumerate(on) if not k or im.crop(BOX).tobytes() != on[k - 1][1].crop(BOX).tobytes()]
            turns = [on[k][0] for k in looks]
            gaps = [b - a for a, b in zip(turns, turns[1:])]
            check('emu: %s: ... and turns once a second' % st, len(gaps) >= 2 and all(960 <= g <= 1060 for g in gaps[1:]), gaps)
            q = lambda im: im.point(lambda v: v >> 3 << 3).tobytes()
            if st in ('normal', 'giac'):
                art = [q(ring.crop((30 * k, 0, 30 * k + 30, 22))) for k in range(4)]
                check('emu: %s: ... Casio\'s four pictures, in its place' % st, all(q(on[k][1].crop(RING)) in art for k in looks), len(looks))
            rest = lambda im: (lambda x: (x.paste((0, 0, 0), BOX), x.tobytes())[1])(im.copy())
            check('emu: %s: ... and nothing else changes while it turns' % st, len({rest(im) for t, im in on}) == 1, len({rest(im) for t, im in on}))
            end = Image.open(WORK + '/ring-%s-end.png' % st).convert('RGB')
            top = (0, 0, 36, 23)                 # (under it Full Screen has the page, dimmed)
            check('emu: %s: ... gone with the work' % st, end.crop(BOX).crop(top).tobytes() == bare.crop(top).tobytes())
            qk = [Image.open(p).convert('RGB').crop(BOX).tobytes() for t, p in frames(Q[st].result())]
            check('emu: %s: 1+2: no ring' % st, qk and len(set(qk)) == 1, len(set(qk)))


if 'emu' in PARTS: emu()
print('v200stoptest: passed %d of %d' % (passed, total))
shutil.rmtree(TMP, ignore_errors=True)
