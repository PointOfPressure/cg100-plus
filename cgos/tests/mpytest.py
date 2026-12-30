#!/usr/bin/env python3
"""MPYLOAD: .mpy files in the + 's Python (cgos/mpy129/mpyload.c)
mpytest.py [-v] [word ...]        words: only the parts whose names start so. SIM_BIN: another simulator
mpytest.py --make MPY_CROSS       compiles mpytest.txt's programs again, with that mpy-cross

mpytest.txt     programs, each with what mpy-cross 1.29 made of it (base64)
1. same      a program prints the same from its .mpy as from its .py
2. errors    not an .mpy file, another version, native code, cut anywhere: an error with the file's name
3. damaged   bytes changed, put in or taken out (the same ones each time): an error or a program that runs, never a crash
4. app       File > Open lists an .mpy and runs it, a .py of its name goes first; nothing of it with the + off"""
import base64, glob, io, os, random, re, subprocess, sys
import scratch
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
TXT = 'mpytest.txt'
text = open(TXT).read()
CASES = []
for p in re.split(r'(?m)^### ', text)[1:]:
    name, rest = p.split('\n', 1)
    src, b = rest.split('\n#mpy ') if '\n#mpy ' in rest else (rest.rstrip('\n'), '')
    CASES.append((name, src, base64.b64decode(b)))
D = scratch.DIR
if sys.argv[1:2] == ['--make']:
    o = text.split('### ')[0]
    for name, src, b in CASES:
        open(D + '/s.py', 'w').write(src)
        subprocess.run([sys.argv[2], '-s', 'm.py', '-o', D + '/s.mpy', D + '/s.py'], check=True)
        o += '### %s\n%s\n#mpy %s\n' % (name, src, base64.b64encode(open(D + '/s.mpy', 'rb').read()).decode())
    open(TXT, 'w').write(o)
    sys.exit()
VERB = '-v' in sys.argv
WORDS = [w for w in sys.argv[1:] if w != '-v']
SIM = os.environ.get('SIM_BIN') or os.path.abspath('../sim/build/sim')
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if VERB or not ok: print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + str(why)[-500:]))
def part(name): return not WORDS or any(name.startswith(w) for w in WORDS)
POOL = ThreadPoolExecutor(6)
O = '../sim/build/'
EXE = D + '/py'
r = subprocess.run(['gcc', '-w', '-O1', '-DM2_HOST', '-DNDEBUG', '-I../mpy129', '-o', EXE, 'pyharness129.c'] + glob.glob(O + 'objpy129/*.o') + [O + 'objpy/formatfloat.o', '../src/inflate.c', '-lm'], capture_output=True, text=True)
check('the harness builds', r.returncode == 0, r.stderr)
count = 0
def run(files, *lines, **env):
    """the Shell's lines with these files in the storage: how it ended, what it showed (an error after a !)"""
    global count
    count += 1
    d = '%s/%d-%d' % (D, count, random.getrandbits(60))
    os.mkdir(d)
    for n, b in files.items(): open(d + '/' + n, 'wb').write(b if isinstance(b, bytes) else b.encode())
    try: r = subprocess.run([EXE, d, *lines], capture_output=True, timeout=60, env=dict(os.environ, **env), stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired: return 'still running', ''
    return r.returncode, r.stdout.decode('latin1')
GOOD = [b for n, s, b in CASES]

if part('same'):
    go = lambda f: run(f, 'from m import *', 'print("[end]")')
    for (n, s, b), py, mpy in zip(CASES, POOL.map(lambda c: go({'m.py': c[1]}), CASES), POOL.map(lambda c: go({'m.mpy': c[2]}), CASES)):
        # (the line numbers of an error are the .py's)
        check('same: ' + n, mpy == py and py[0] == 0 and py[1].endswith('[end]\n') and '!' not in mpy[1], (py, mpy))
    rc, o = run({'m.mpy': GOOD[0], 'm.py': 'print("the .py")'}, 'import m')
    check('same: the .py goes first', (rc, o) == (0, 'the .py\n'), o)

if part('errors'):
    b = GOOD[0]
    for n, f, want in (('a version before', b'M\5' + b[2:], 'm.mpy is .mpy version 5, not 6: use mpy-cross 1.29'), ('a version after', b'M\7' + b[2:], 'm.mpy is .mpy version 7, not 6: use mpy-cross 1.29'),
                       ('native code', b[:2] + bytes([b[2] | 7 << 2]) + b[3:], 'm.mpy has native code'), ('text', b'print(1)\n', 'm.mpy is not an .mpy file'), ('empty', b'', 'm.mpy is not an .mpy file'),
                       ('zeros', bytes(200), 'm.mpy is not an .mpy file'), ('the header alone', b[:4], 'm.mpy is damaged')):
        rc, o = run({'m.mpy': f}, 'import m', 'print("[end]")')
        check('errors: ' + n, rc == 0 and '!ValueError: %s\n' % want in o and o.endswith('[end]\n'), (rc, o))
    b = max(GOOD, key=len)
    bad = [(k, rc, o) for k, (rc, o) in enumerate(POOL.map(lambda k: run({'m.mpy': b[:k]}, 'import m', 'print("[end]")'), range(len(b)))) if rc or 'ValueError: m.mpy' not in o or not o.endswith('[end]\n')]
    check('errors: cut after any of its bytes', not bad, bad[:3])

if part('damaged'):
    def hurt(i):
        r = random.Random(i)
        b = bytearray(r.choice(GOOD))
        for _ in range(r.choice((1, 1, 1, 2, 4))):
            k, m = r.randrange(4, len(b)), r.random()
            if m < .4: b[k] ^= 1 << r.randrange(8)
            elif m < .7: b[k] = r.randrange(256)
            elif m < .8: del b[k:k + r.randrange(1, 4)]
            elif m < .9: b[k:k] = bytes(r.randrange(256) for _ in range(r.randrange(1, 4)))
            else: q = r.randrange(4, len(b)); b[k:k + 4], b[q:q + 4] = b[q:q + 4], b[k:k + 4]
        return bytes(b)
    N, EACH = 150, 20
    got = list(POOL.map(lambda i: run({'f%d.mpy' % j: hurt(i * EACH + j) for j in range(EACH)}, *['import f%d' % j for j in range(EACH)], PY_AC='3000'), range(N)))
    bad = [(i * EACH, rc, o[-200:]) for i, (rc, o) in enumerate(got) if rc]
    check('damaged: %d files, no crash' % (N * EACH), not bad, bad[:5])
    n = sum(o.count(' is damaged') for rc, o in got)
    check('damaged: most are seen before they run', n > N * EACH // 2, n)

if part('app'):
    import tempfile
    WRITES = next(c for c in CASES if c[0] == 'app')
    def app(files, keys, plus=True):
        """the app's keys over a storage: how it ended, the texts it drew, the files left, the screen"""
        with tempfile.TemporaryDirectory() as d:
            for n, b in files.items(): open(d + '/' + n, 'wb').write(b if isinstance(b, bytes) else b.encode())
            e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
            e.update(SIM_APP='os', SIM_STORE=d, SIM_RAD='1', SIM_TEXTLOG='1')
            if not plus: e.update(SIM_VANILLA='1', SIM_LOWER='0')
            r = subprocess.run([SIM, 'POW'] + keys.split(), capture_output=True, env=e, timeout=120)
            return r.returncode, re.findall(r'TEXT \d+ \d+ (.*)\n', r.stderr.decode('latin1')), {n: open(d + '/' + n, 'rb').read() for n in os.listdir(d) if os.path.isfile(d + '/' + n)}, r.stdout
    F = {'a.py': 'x=5\n', 'mine.mpy': WRITES[2]}
    rc, t, f, im = app(F, 'TOOLS 2 2')
    check('app: the list has it', rc == 0 and 'mine.mpy' in t and 'a.py' in t, t[-20:])
    rc, t, f, im = app(F, 'TOOLS 2 2 DOWN OK')
    check('app: chosen, it runs in the Shell', rc == 0 and f.get('out.txt') == b'ran 42', (t[-20:], f.get('out.txt')))
    check('app: its file is as it was', f.get('mine.mpy') == WRITES[2])
    rc, t, f, im = app(dict(F, **{'mine.py': 'y=1\n'}), 'TOOLS 2 2 DOWN OK')
    check('app: a .py of its name: it says so, and nothing runs', rc == 0 and 'out.txt' not in f and 'The .py file goes first:' in t, (t[-20:], sorted(f)))
    rc, t, f, im = app(dict(F, **{'module.py': 'import mine\n'}), 'NEXTTAB')
    check('app: a script imports it', rc == 0 and f.get('out.txt') == b'ran 42', t[-20:])
    rc, t, f, im = app(dict(F, **{'mine.mpy': WRITES[2][:60], 'module.py': 'try: import mine\nexcept ValueError as e: open("out.txt", "w").write(str(e))\n'}), 'NEXTTAB')
    check('app: a damaged one: the error', rc == 0 and f.get('out.txt') == b'mine.mpy is damaged', (t[-20:], f.get('out.txt')))
    rc, t, f, im = app(F, 'TOOLS 2 5 DOWN OK 1')
    check('app: Delete deletes it', rc == 0 and 'mine.mpy' not in f and 'a.py' in f, (t[-20:], sorted(f)))
    rc, t, f, im = app(F, 'TOOLS 2 2', False)
    check('app: off: the list is as before', rc == 0 and 'a.py' in t and 'mine.mpy' not in t, t[-20:])
    with_, without = (app(dict({'module.py': 'import mine\n'}, **x), 'NEXTTAB', False) for x in (F, {}))
    check('app: off: an import of it is what it was', with_[0] == 0 and with_[3] == without[3] and len(with_[3]) > 100)
print('mpytest: passed %d of %d' % (passed, total))
