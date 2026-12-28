#!/usr/bin/env python3
"""V200CRASH: what the crash hunt (crashhunt.py, docs/reports/REPORT-v200crash.md) found, each key list once more: on the
memory-checked simulator (sim/build-hunt, built here), where a write past a list, a read of memory never set and a number too
big for its place are reported although the ordinary simulator goes on; and what the screen says now on the ordinary one.

Prints 'passed N of M'."""
import glob, os, random, re, shutil, subprocess, sys, tempfile, time
import scratch
import crashhunt as C
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.environ.get('CRASH_SIM', HERE + '/../sim/build/sim')
C.SIM = os.environ.get('CRASH_HUNTSIM', C.SIM)       # (other builds, to see the cases fail on older code)
VERB = '-v' in sys.argv
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:700]))


def clean(name, env, keys, limit=120):
    rc, err, _ = C.run(env, keys.split() if isinstance(keys, str) else keys, limit)
    f = C.findings(rc, err)
    check(name + ': nothing reported', not f, list(f))
    return err


def sim(env, keys, limit=60):
    """the ordinary simulator: return code or 'hang', stderr, seconds"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(env)
    t = time.time()
    try: p = subprocess.run([SIM] + (keys.split() if isinstance(keys, str) else keys), env=e, capture_output=True, timeout=limit)
    except subprocess.TimeoutExpired: return 'hang', '', limit
    return p.returncode, p.stderr.decode('latin1'), time.time() - t


if '--no-build' not in sys.argv: C.build()
os.makedirs(C.STORES, exist_ok=True)

#--- the checking simulator does check: a storage call that fails is no crash, a clean run is clean --------------------
clean('1 + 2', dict(SIM_APP='os'), 'OK 1 PLUS 2 EXE')

#--- nested powers: each level measured the ones in it again, twice: eleven froze ----------------------------------------
for n, what in ((12, 'twelve'), (16, 'sixteen')):
    rc, _, t = sim(dict(SIM_APP='os'), 'OK ' + 'EXP ' * n + '2' + ' SQUARE RIGHT' * n)
    check('e to the power of e squared, %s deep: drawn at once' % what, rc == 0 and t < 20, (rc, t))

#--- a series of a product that has a sum in it ---------------------------------------------------------------------------
for s in ('series((1+x^2)*sin(x),x,3)', 'series(x*(2+3x)*e^x,x,4)', 'series((1+x)/(1-x),x,3)',
          'series((4+sin(5x)-3cos(2x))/(1+2tan(x)),x,1)'):
    clean(s, {}, ['--cas', s])

#--- Chemistry, Mean Titre: two titres of a hundred digits (the sum's text was added to past its end) ------------------------
import sciplay                                                                                      # noqa: E402
sciplay.load()
keys = sciplay.play('Mean Titre', (), [['', '', '1' + '0' * 25], ['', '', '1' + '0' * 25], ['', '', '1' + '0' * 25], ['', '', '1' + '0' * 25], ['', '', '1' + '0' * 25]], subject='Chemistry')[3]
clean('titres of 26 digits, five of them', dict(SIM_APP='os'), keys)

#--- Base-N: a 1 in the 23rd place and further ----------------------------------------------------------------------------
clean('floating point, a mantissa of 24 bits', dict(SIM_APP='basen', SIM_BNTOOL='2;0;100000000000000000000001;0001;;8;4'), 'SQUARE')
clean('fixed point, 32 bits after the point', dict(SIM_APP='basen', SIM_BNTOOL='3;0;0.0000000000000000000000000000001;8;4;0'), 'SQUARE')

#--- Financial: an amount 1e12 times the other ------------------------------------------------------------------------------
clean('a graph with a huge amount', dict(SIM_APP='os'), 'EXP DOWN OK DOWN RIGHT RIGHT RIGHT RIGHT DOWN 2 0 1 EXE 2 1 EXE 4 9 1 6 6 EXE '
      '2 9 9 9 DOT 2 3 EXE DOWN 1 EXE 1 2 EXE PGUP OK PGDOWN PGDOWN NEXTTAB TOOLS OK RIGHT RIGHT')

#--- Power Off: every style and effect -------------------------------------------------------------------------------------
for style, fx in ((1, 0), (1, 1), (3, 0), (3, 1), (4, 2), (5, 5)):      # (V210OFF: 4, 5 and effects 2 to 5 are only in old settings files)
    clean('power-off style %d, effect %d' % (style, fx), dict(SIM_APP='os', SIM_FULL='1', SIM_BOOTLOG='1', SIM_ANIMLOG='1', SIM_HOMEQ='0', SIM_OFFFX=str(fx),
          SIM_OFFSTYLE=str(style), SIM_STARTANIM='0'), 'OK 1 PLUS 2 SHIFT AC')

#--- Matrix: the entries kept for Undo ---------------------------------------------------------------------------------------
clean('a list sorted, then undone', dict(SIM_APP='stat'), 'NEXTTAB PGUP PGUP OK 3 PGUP PGUP DOWN OK 3 2 DOWN OK UP OK 2 EXE 3 EXE EXE 9 EXE '
      '1 8 EXE 5 EXE 3 EXE 1 3 EXE 1 2 EXE BACK NEXTTAB TOOLS 2')

#--- typing that is not finished: solve(1/ crashed ----------------------------------------------------------------------------
for s in ('solve(1/', 'solve(1/()', 'diff(1/', 'factor(1/', 'limit(1/,x,0)', 'integrate(1/(),x)', 'solve(1/=2,x)'):
    clean(s, {}, ['--cas', s])
    rc, err, _ = sim({}, ['--cas', s])
    check(s + ': Syntax ERROR', rc == 0 and 'Syntax ERROR' in err, (rc, err[-200:]))
rc, err, _ = sim({}, ['--cas', 'solve(1/(x-1)=2,x)'])
check('solve(1/(x-1)=2,x) still has its answer', rc == 0 and 'ERROR' not in err, (rc, err[-200:]))
rc, err, _ = sim({}, ['--cas', 'diff(1/0,x)'])
check('1/0 typed in full is still a Math ERROR', 'Math ERROR' in err, err[-200:])

#--- TOOLS on the table beside a graph, its points drawn: eleven rows ---------------------------------------------------------
KEYS = '1 EXE SETTINGS 2 BACK PREVTAB EXE TOOLS 1 TOOLS'
clean('TOOLS on the split table', dict(SIM_APP='gt'), KEYS)
KEYS2 = KEYS + ' UP'
rc, err, _ = sim(dict(SIM_APP='gt', SIM_TEXTLOG='1'), KEYS2)
check('... and it opens', rc == 0 and 'Graph Points (Joined)' in err, (rc, err[-300:]))

#--- one solution's surds in another form, then solved again: one of them was freed twice --------------------------------------------
clean('Equation: a solution in surds, HOME, solved again', dict(SIM_APP='equation'), 'DOWN DOWN DOWN DOWN EXE XTT SQUARE ALPHA MINUS PLUS 4 ALPHA '
      'MINUS POW 3 RIGHT SHIFT LPAR 8 XTT EXE ALPHA MINUS SHIFT LPAR 4 DIV XTT EXE NEXTTAB HOME EXE NEXTTAB')

#--- Matrix Answer > TOOLS > With Letters: a 27th of 26; and sixteen long cells ----------------------------------------------------------
clean('With Letters on the Answer', dict(SIM_APP='calc'), 'NEXTTAB NEXTTAB UP OK 2 EXE 2 EXE EXE TOOLS UP EXE')

#--- the trapezium rule's line with the values put in: 72 letters, and it went on ---------------------------------------------------------
for s in ('trap(e^(-x^2)/10,0,2,8)', 'trap(-e^(-x^2)/10,0,2,8)', 'trap(sin(x)/100,0,1,8)',
          'trap({1.234567,2.345678,3.456789,4.567891,5.678912,6.789123,7.891234,8.912345,9.123456,9.234567,9.345678},0,1,10)'):
    clean(s, {}, ['--cas', s])
    rc, err, _ = sim({}, ['--cas', s])
    check(s + ': answered', rc == 0 and 'ERROR' not in err and len(err) > 2, (rc, err[-200:]))

#--- maths commands with huge numbers, wrong letters, a wide range (crashhunt.py's stage of commands) ----------------------------------------
for s, what in (('trigsolve(9sin(x)^(2)-6sin(x)+cos(x)^(2)=0,x,0,1234567.891)', 'more roots than its memory holds'),
                ('trigsolve(tan(x)=-1,x,0,99999999999)', 'every turn counted: a freeze'), ('trigsolve(cos(1*10^(30)x)=cos(99999999999))', 'the same'),
                ('transf(1/x,41/(ln(x)))', 'a common factor of 0'), ('fnrange(60/(999999991/x+2/(x+1))', 'a decimal read as a fraction'),
                ('intsub(2x(x^(2)-1/x)^(3),U=x(2)-1,0,2)', 'a polynomial with nothing left'), ('transf(x^(-7/9),1*10^(30)(x)^(3))', 'the lowest number there is'),
                ('statpts((x-1)^(2)(x+x^(-20)))', 'a sum too big'), ('factor(2x^(3)-6x^(99999999999)-48x+160)', 'a power too big')):
    clean('%s (%s)' % (s, what), {}, ['--cas', s])
rc, err, t = sim({}, ['--cas', 'trigsolve(tan(x)=-1,x,0,99999999999)'])
check('tan x = -1 up to 99999999999: ends', rc == 0 and t < 30, (rc, t))
rc, err, _ = sim({}, ['--cas', 'trigsolve(tan(x)=-1,x,0,360)'])
check('tan x = -1 up to 360: 135 and 315', rc == 0 and '135' in err and '315' in err, err[-200:])
def xs(name):                               # a type's number in Solve a Question (x_solve.h): new types move it
    t = re.sub(r'/\*.*?\*/', '', open(os.path.join(HERE, '..', 'src', 'x_solve.h')).read(), flags=re.S)
    return str(re.findall(r'\bXS_\w+', t[t.index('enum'):]).index(name))
clean('Motion with vectors: k parts, parallel to a direction', {}, ['--solve', xs('XS_MVEC'), '0' * 16, 'm*g', 'e', 'sin(2*x)', '3', '10^(-20)', '', '9.8', '8', 'sin(2*x)', '6,2',
      '45', '', '1', '0.5'])

#--- Geometry: a damaged file, its points far outside the screen ----------------------------------------------------------------
T = tempfile.mkdtemp(prefix='v200crash_')
V = dict(SIM_APP='os', SIM_VANILLA='1', SIM_RAD='1')
AB = 'TOOLS 1 2 OK ' + 'RIGHT ' * 10 + 'DOWN ' * 5 + 'OK BACK ' + 'LEFT ' * 5 + 'UP ' * 3 + 'OK'
try:
    s = T + '/a'
    os.makedirs(s)
    for k in ('COMMA %s BACK AC HOME SHIFT AC' % AB, 'COMMA TOOLS 5 3 FRAC EXE HOME SHIFT AC', 'COMMA TOOLS 5 1 OK HOME SHIFT AC',
              'COS UP OK TOOLS 2 EXE EXE', 'COS UP OK TOOLS 2 EXE FRAC EXE'): sim(dict(V, SIM_STORE=s), k)
    g = glob.glob(s + '/*.g4m')          # (System > Memory's own file of it, as in v101geom3test.py)
    check('a drawing saved as a file', bool(g), os.listdir(s))
    d = open(g[0], 'rb').read() if g else b''
    rnd = random.Random(5)
    for i in range(8, 24):
        x = bytearray(d)
        for _ in range(1 + i % 6): x[0x4c + 0x97 + rnd.randrange(max(1, len(d) - 0x4c - 0x97))] = rnd.randrange(256)
        if i % 2: continue               # (every second one: each takes the checking simulator two runs)
        b = '%s/bad%d' % (T, i)
        os.makedirs(b)
        open(b + '/Q.g4m', 'wb').write(x)
        sim(dict(V, SIM_STORE=b), 'COS NEXTTAB TOOLS 1 BACK HOME SHIFT AC')
        clean('damaged drawing %d' % i, dict(V, SIM_STORE=b), 'COMMA TOOLS 5 2 1 OK')
finally: shutil.rmtree(T, True)
#--- Graph&Table: a deleted function's row still pointed at its line (V200REAL) ----------------------------------------------------
clean('View Window after a function was deleted', dict(SIM_APP='gt'), 'XTT SQUARE EXE UP DEL EXE UP OK 2')
rc, err, _ = sim(dict(SIM_APP='os', SIM_TEXTLOG='1'), '5 XTT SQUARE EXE UP DEL EXE HOME 2 DOWN DOWN EXE TOOLS 1')
check('Solver > Recall after a function was deleted', rc == 0 and ' Recall' in err.split('KEY 1')[-1], (rc, err[-300:]))
#--- HOME's search: a note's line cut to the room it has wrote its last byte past the line (V103PERF) -------------------------
for keys in ('CATALOG FRAC COS XTT', 'CATALOG FRAC COS XTT DOWN DOWN DOWN DOWN PGDOWN'):
    clean('a long line of a note found: ' + keys, dict(SIM_APP='os'), keys)

print('passed %d of %d' % (passed, total))
