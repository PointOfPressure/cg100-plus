#!/usr/bin/env python3
"""V210NUMPY: numpy (and scipy's optimize and integrate) in the + 's Python (cgos/numpy).
    v210numpytest.py [-v] [word ...]       words: only the parts whose names start so. SIM_BIN: another simulator
    v210numpytest.py --record PYTHON       v210numpy/real*.txt again, from a Python with the real numpy and scipy

1. cases      v210numpy/cases.txt, an expression a line: what is printed, against the real numpy's (recorded: 2.5.5, scipy 1.18.1), character
              for character; a number's 16th figure may differ, and v210numpy/known.txt has those that differ on purpose, as they are here
2. programs   v210numpy/programs.txt: whole scripts, the same way
3. words      CATALOG's words (mpy129/npwords.c): each is in the module, and each example runs
4. safe       AC in long work, too much memory, all memory given back, the part not installed
5. app        CATALOG's list on the screen, an example put in the script, Casio's pyplot with arrays draws what it draws with lists;
              nothing of it with the + off or without its part
6. build      a part of its own, that only the interpreter calls"""
import glob, io, json, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D = 'v210numpy/'
BLOCK = lambda t: [b.split('\n', 1) for b in ('\n' + t).split('\n>>> ')[1:]]
def programs(): return [p.split('\n', 1) for p in re.split(r'(?m)^### ', open(D + 'programs.txt').read())[1:]]
if '--record' in sys.argv:
    py = sys.argv[sys.argv.index('--record') + 1]
    run = lambda *a, **k: subprocess.run([py, *a], capture_output=True, text=True, cwd=D, **k)
    r = run('run.py')
    open(D + 'real.txt', 'w').write(r.stdout)
    out = ''
    for n, t in programs():
        p = run('-c', t)
        if p.returncode: sys.exit(n + p.stderr)
        out += '>>> %s\n%s' % (n, p.stdout)
    open(D + 'realprograms.txt', 'w').write(out)
    sys.exit()
KNOWN = '--known' in sys.argv          # (known.txt again: look at every line of its diff)
VERB = '-v' in sys.argv
WORDS = [w for w in sys.argv[1:] if w[0] != '-']
SIM = os.environ.get('SIM_BIN') or os.path.abspath('../sim/build/sim')
O = os.path.dirname(SIM) + '/'
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if VERB or not ok: print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + str(why)[:500]))
def part(name): return not WORDS or any(name.startswith(w) for w in WORDS)
TMP = tempfile.TemporaryDirectory()
EXE = TMP.name + '/h'
r = subprocess.run(['gcc', '-w', '-O1', '-DM2_HOST', '-DNDEBUG', '-I../mpy129', '-o', EXE, 'pyharness129.c'] + glob.glob(O + 'objpy129/*.o') + [O + 'objpy/formatfloat.o', '../src/inflate.c', '-lm'], capture_output=True, text=True)
if r.returncode: sys.exit('v210numpytest: %s' % r.stderr[:2000])
def lines(*l, dir=D, **env):
    """what the interpreter prints for these lines of the Shell"""
    p = subprocess.run([EXE, dir, *l], capture_output=True, env=dict(os.environ, **env), timeout=300)
    return p.stdout.decode('latin1') + ('' if not p.returncode else '\nrc %d' % p.returncode), p.stderr.decode('latin1')
def script(t, *more, **env):
    with tempfile.TemporaryDirectory() as d:
        open(d + '/s.py', 'w').write(t)
        return lines('import s', *more, dir=d, **env)[0]
NUM = re.compile(r'[-+]?\d+\.?\d*(?:e[-+]\d+)?')
def alike(a, b):
    """the same text, and the numbers in it to 15 figures"""
    a, b = a.rstrip(), b.rstrip()
    if a == b: return True
    p, q = NUM.findall(a), NUM.findall(b)
    return NUM.sub('#', a) == NUM.sub('#', b) and len(p) == len(q) and all(abs(float(u) - float(v)) <= 1e-14 * max(abs(float(u)), 1e-3) for u, v in zip(p, q))

if part('cases'):
    want, got, known = BLOCK(open(D + 'real.txt').read()), dict(BLOCK(lines('import run')[0])), dict(BLOCK(open(D + 'known.txt').read()) if os.path.exists(D + 'known.txt') else [])
    cases = [l.strip() for l in open(D + 'cases.txt') if l.strip() and l[0] != '#']
    check('cases: real.txt has every case', [w[0] for w in want] == cases, 'record it again')
    if KNOWN:
        open(D + 'known.txt', 'w').write(''.join('>>> %s\n%s\n' % (n, got.get(n, '').rstrip()) for n, t in want if not alike(t, got.get(n, 'nothing'))))
        sys.exit()
    for n, t in want:
        g = got.get(n, 'nothing')
        check('cases: ' + n, alike(t, g) or (n in known and alike(known[n], g)), 'here %r, numpy %r' % (g.rstrip(), t.rstrip()))
    check('cases: known.txt has no more than differ', all(n in got and not alike(dict(want)[n], got[n]) for n in known), [n for n in known if alike(dict(want).get(n, ''), got.get(n, ''))])
if part('programs'):
    real = dict(BLOCK(open(D + 'realprograms.txt').read()))
    for n, t in programs():
        g = script(t)
        check('programs: ' + n, alike(real[n], g), 'here %s, numpy %s' % (g, real[n]))
SRC = open('../mpy129/npwords.c').read()
NPW = [tuple(json.loads('[' + r + ']')) for r in re.findall(r'^    \{ (".*") \},$', SRC, re.M)]
if part('words'):
    check('words: found', len(NPW) > 80, len(NPW))
    names = [w for w, _, _ in NPW if ' ' not in w]
    t = 'import numpy as np\nbad = []\n'
    for w in names:
        n = w.split('(')[0]
        t += ('if not hasattr(np.arange(3), %r): bad.append(%r)\n' % (n[1:], w)) if n[0] == '.' else 'try: %s\nexcept Exception: bad.append(%r)\n' % (n, w)
    g = script(t + 'print("bad", bad)\n')
    check('words: each is there', g == 'bad []\n', g)
    first = 'import numpy as np\nfrom numpy import *\nx = np.arange(1.0, 9)\ny = x * x\na = np.array([1, 2, 3, 4])\nb = a * 2\nA = np.array([[4.0, 1], [1, 3]])\nt = np.linspace(0, 1, 5)\nf = lambda x: (x - 1) ** 2 * np.exp(-x ** 2)\n'
    for w, l, e in NPW:
        g = script(first + ('b = np.array([1, 2])\n' if 'A, b' in e else 'a = A\n' if 'axis=' in e or 'trace' in e else '') + e + '\nprint("ran")\n')
        check('words: the example of %s' % w, g.endswith('ran\n') and '!' not in g, (e, g))
    check('words: they fit', all(len(l) <= 26 and len(e) <= 38 for _, l, e in NPW), [n for n, l, e in NPW if len(l) > 26 or len(e) > 38])
if part('safe'):
    np_ = 'import numpy as np'
    for n, l in {'a product': 'a=np.ones((150,150))@np.ones((150,150))', 'an inverse': 'a=np.linalg.inv(np.random.rand(90,90))', 'a fit': 'while 1: a=np.polyfit(np.arange(900),np.random.rand(900),9)', 'a loop in a loop': 'while 1: a=np.arange(100)',
                 'a sum': 'for i in range(1000): a=np.arange(50000).sum()', 'sorting': 'for i in range(1000): a=np.sort(np.random.rand(3000))', 'printing': 'for i in range(1000): a=str(np.arange(900))'}.items():
        g = lines(np_, *l.split('\n'), 'print(1+1)', PY_AC='6')[0]
        check('safe: AC stops ' + n, 'KeyboardInterrupt' in g, g)
    g = lines(np_, 'a=np.zeros(10**7)', 'a=np.zeros((10**6,10**6))', 'print(np.ones(3))')[0]
    check('safe: too much memory is a MemoryError, and it goes on', g.count('!MemoryError') == 2 and g.endswith('[1. 1. 1.]\n'), g)
    g = lines(np_, 'for i in range(300): a=np.zeros(20000)+i', 'print(a[0])')[0]
    check('safe: what is no longer used is there again', g == '299.0\n', g)
    g = lines(np_, 'a=np.zeros(20000)', 'b=np.linalg.inv(np.eye(20))', PY_LOOP='5')[1]
    check('safe: all memory is given back', g.split()[1:] == ['0'] * 4, g)
    g = lines('import scipy')[0] + lines(np_, 'np.linalg.eig', 'np.fft')[0]
    check('safe: what is not there says so in the usual words', g.count('ImportError: no module named') == 1 and g.count('AttributeError') == 2, g)
    g = lines(np_, 'from numpy import *', 'print(2)', PY_NONUMPY='1')[0]
    check('safe: not installed: an ImportError that says so', g.count("(CGNUMPY.CGP): It isn't installed") == 2 and g.endswith('2\n'), g)
    g = lines('import statistics', 'print(statistics.mean([1,2]), 1<2.5, [1]+[2], round(2.567,1))', '(5).foo', PY_NONUMPY='1')[0]
    check('safe: without it all is as it was', g == '1.5 True [1, 2] 2.6\n!AttributeError: \'int\' object has no attribute \'foo\'\n', g)
if part('app'):
    def app(script, keys, **env):
        with tempfile.TemporaryDirectory() as d:
            open(d + '/module.py', 'w').write(script)
            e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
            e.update(SIM_APP='os', SIM_STORE=d, SIM_RAD='1', SIM_TEXTLOG='1')
            e.update(env)
            r = subprocess.run([SIM, 'POW'] + keys.split(), capture_output=True, env=e, timeout=120)
            return r.returncode, r.stderr.decode('latin1'), Image.open(io.BytesIO(r.stdout)).convert('RGB') if r.stdout else None, open(d + '/module.py').read(), open(d + '/out.txt').read() if os.path.exists(d + '/out.txt') else ''
    ten = 'CATALOG' + ' DOWN' * 8
    rc, log = app('', ten + ' OK' + ' DOWN' * len(NPW))[:2]
    seen = set(re.findall(r'TEXT 6\d \d+ (\S.*)\n', log))
    label = lambda w: w if ' ' in w or w[0] == '.' else w.split('(')[0].split('.')[-1] + w[len(w.split('(')[0]):]
    check('app: CATALOG has every word', all(label(w) in seen for w, _, _ in NPW), [w for w, _, _ in NPW if label(w) not in seen][:9] or log[-300:])
    check('app: ... and what they are', sum(l in log for _, l, _ in NPW) > len(NPW) - 6, [l for _, l, _ in NPW if l not in log])
    pick = ten + ' OK' + ' DOWN' * 5
    save = ' TOOLS 2 3'
    for n, k, s, want in (('a word', ' OK', '', 'np.arange(,)'), ('its example', ' TOOLS OK', '', 'np.arange(0, 1, 0.1)'), ('BACK from the example, then the word', ' TOOLS BACK OK', '', 'np.arange(,)'),
                          ('AC in the example', ' TOOLS AC', 'x=1', 'x=1'), ('a file with numpy\'s names', ' OK', 'from numpy import *\n', 'arange(,)from numpy import *')):
        g = app(s, pick + k + save)[3]
        check('app: %s goes into the script' % n if 'AC' not in n else 'app: AC there closes all of it', g.strip() == want.strip(), g)
    for n, env in (('the + off', dict(SIM_VANILLA='1', SIM_LOWER='0')), ('no part', dict(SIM_NOPART='numpy'))):
        log = app('', 'CATALOG' + ' DOWN' * 30, **env)[1]
        check('app: %s: not in the list' % n, 'math' in log and not re.search(r'TEXT \d+ \d+ numpy\n', log), log[-300:])
    g = app('try:\n  import numpy\nexcept ImportError as e: open("out.txt","w").write(str(e))\n', 'NEXTTAB', SIM_NOPART='numpy')[4]
    check('app: no part: the error says why', g == "numpy (CGNUMPY.CGP): It isn't installed", g)
    P = 'import matplotlib.pyplot as plt\n%s\nx=[i/4 for i in range(-8,13)]\ny=[v*v-1 for v in x]\nx=%s\ny=%s\n%s\nplt.show()\n'
    for n, c in {'plot': 'plt.plot(x,y)', 'plot of one': 'plt.plot(y)', 'plot in a colour': 'plt.plot(x,y,"r")', 'scatter': 'plt.scatter(x,y)', 'plot and scatter': 'plt.plot(x,y)\nplt.scatter(x,y)', 'bar': 'plt.bar(x,y)', 'hist': 'plt.hist(y)',
                 'with an axis': 'plt.axis([-3,3,-2,9])\nplt.plot(x,y)'}.items():
        a, b = app(P % ('', 'x', 'y', c), 'NEXTTAB'), app(P % ('import numpy as np', 'np.array(x)', 'np.array(y)', c), 'NEXTTAB')
        check('app: pyplot, %s: arrays as lists' % n, a[2] and b[2] and len(set(a[2].getdata())) > 2 and np.array_equal(np.asarray(a[2]), np.asarray(b[2])), b[1][-300:])
if part('numworks'):                    # kandinsky and ion: what NumWorks' own source and manual say they do (the shades, the numbers of the keys)
    for e, want in {'color(255,255,255)': '(248, 252, 248)', 'color("red")': '(248, 0, 0)', 'color("g")': '(80, 192, 0)', 'color("#1080ff")': '(16, 128, 248)', 'color("0.5")': '(120, 124, 120)', 'color((9,9,9))': '(8, 8, 8)',
                    'color([1.5,300,20])': '(0, 44, 16)', 'get_pixel(0,0)': '(248, 252, 248)', 'get_pixel(400,0)': '(0, 0, 0)', 'color(5)': '!TypeError: Int are not colors', 'color(1,2)': '!TypeError: color takes 1 or 3 arguments', 'color("#123")': '!ValueError:', 'color("mauve")': '!ValueError:',
                    'color((1,2))': '!TypeError: Color needs 3 components', 'fill_rect(5,5,-3,-3,"r"),get_pixel(3,3),get_pixel(5,5)': 'None (248, 0, 0) (248, 252, 248)', 'fill_rect(-9,-9,999,999,"b"),get_pixel(319,221)': 'None (0, 0, 248)', 'set_pixel(-1,0,"r"),set_pixel(0,999,"r")': 'None None',
                    'fill_rect(10**6,0,10**6,5,"r")': 'None', 'draw_string("x\\ny",-400,-400)': 'None'}.items():
        g = lines('from kandinsky import *', 'print(%s)' % e)[0]
        check('numworks: ' + e, g.startswith(want) and (want[0] == '!' or g == want + '\n'), g)
    KEYS = dict(LEFT=0, UP=1, DOWN=2, RIGHT=3, OK=4, BACK=5, HOME=6, ONOFF=8, SHIFT=12, ALPHA=13, XNT=14, VAR=15, TOOLBOX=16, BACKSPACE=17, EXP=18, LN=19, LOG=20, IMAGINARY=21, COMMA=22, POWER=23, SINE=24, COSINE=25, TANGENT=26, PI=27, SQRT=28, SQUARE=29,
                SEVEN=30, EIGHT=31, NINE=32, LEFTPARENTHESIS=33, RIGHTPARENTHESIS=34, FOUR=36, FIVE=37, SIX=38, MULTIPLICATION=39, DIVISION=40, ONE=42, TWO=43, THREE=44, PLUS=45, MINUS=46, ZERO=48, DOT=49, EE=50, ANS=51, EXE=52)
    g = lines('import ion', 'print(all([getattr(ion,"KEY_"+k)==v for k,v in %r.items()]), ion.keydown(0), ion.keydown(99), ion.keydown(-1))' % KEYS)[0]
    check('numworks: the keys have their numbers', g == 'True False False False\n', g)
    g = lines('import time', 'a=time.monotonic()', 'time.sleep(1)', 'print(1<=time.monotonic()-a<1.2)')[0]
    check('numworks: time.monotonic()', g == 'True\n', g)
    GAME = "from kandinsky import *\nfrom ion import *\nfrom time import sleep\nfill_rect(0,0,320,222,color(16,32,64))\nx=100\nfor i in range(9):\n  if keydown(KEY_RIGHT): x+=20\n  if keydown(KEY_LEFT): x-=50\n  sleep(0.01)\nfill_rect(x,200,30,10,'red')\ndraw_string('HI',0,40,'yellow','k')\nopen('out.txt','w').write(str(x))\n%s"
    rc, log, im, _, out = app(GAME % '', 'NEXTTAB') if 'app' in globals() else (0, '', None, '', '')
    red = lambda im: int(((np.asarray(im)[:, :, 0] > 180) & (np.asarray(im)[:, :, 1] < 80)).sum())
    if im:
        a = np.asarray(im)              # (the frame is 6 and 4 into the panel, NumWorks' screen 38 and 1)
        px = lambda x, y: tuple(a[y + 1 - 4, x + 38 - 6] & [0xf8, 0xfc, 0xf8])
        check('numworks: its screen, in the middle, all round it black', px(160, 100) == (16, 32, 64) and px(110, 205) == (248, 0, 0) and px(99, 205) == (16, 32, 64) and not a[:, :30].any() and not a[:, -30:].any(), [px(160, 100), px(110, 205)])
        cell = {px(x, y) for x in range(20) for y in range(40, 58)}
        check('numworks: letters on their paper, 10 by 18 each', cell == {(248, 252, 0), (0, 0, 0)} and px(20, 45) == px(160, 100) == px(5, 58) == px(5, 39), cell)
        check('numworks: a theme leaves its colours', np.array_equal(np.asarray(app(GAME % '', 'NEXTTAB', SIM_THEME='Femboy Dark')[2])[:, 2:], a[:, 2:]), '')
        k = app(GAME.replace('for i in range(9)', 'while x < 140').replace('  sleep(0.01)\n', '') % '', 'NEXTTAB RIGHT RIGHT RIGHT RIGHT')
        check('numworks: keydown()', k[4] == '140', (k[4], k[1][-200:]))
        k = app(GAME % '1/0\n', 'NEXTTAB')
        check('numworks: an error brings the Shell back', red(k[2]) > 300 and tuple(np.asarray(k[2])[100, 200]) != (16, 32, 64), red(k[2]))
        k = app(GAME % '', 'NEXTTAB BACK')
        check('numworks: BACK, and the Shell is there', tuple(np.asarray(k[2])[100, 200]) != (16, 32, 64), '')
        k = app('from kandinsky import *\nfill_rect(0,0,320,222,(0,0,96))\n', 'NEXTTAB')
        check('numworks: what is drawn last is shown too', tuple(np.asarray(k[2])[100, 200])[:2] == (0, 0) and np.asarray(k[2])[100, 200][2] > 80, np.asarray(k[2])[100, 200])
        k = app('import kandinsky\n', 'NEXTTAB', SIM_VANILLA='1', SIM_LOWER='0')
        check('numworks: not with the + off', red(k[2]) > 300, red(k[2]))
if part('build'):
    cm, info = open('../CMakeLists.txt').read(), json.load(open('../parts-info.json'))['parts']
    check('build: a part of its own', '.CGNUMPY.CGP=numpy' in cm and 'PART_INSIDE numpy=pyplus' in cm and info['.CGNUMPY.CGP']['needs'] == ['.CGPYTHON.CGP'])
    check('build: no variables that start with a value', not any(int(l.split()[1]) for f in glob.glob(O + 'objpy129/numpy_*.o') for l in subprocess.run(['size', '-A', f], capture_output=True, text=True).stdout.split('\n') if re.match(r'\.data\s', l)))
    check('build: no * in a printf', not re.search(r'"[^"\n]*%[-0-9]*\.?\*[^"\n]*"', ''.join(open(f).read() for f in glob.glob('../numpy/*.c'))))
print('v210numpytest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
