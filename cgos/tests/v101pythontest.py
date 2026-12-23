#!/usr/bin/env python3
"""V110PYTHON: the Python app (HOME badge D).
    v101pythontest.py [-v] [word ...]      -v: side-by-side pictures in conform/v101python; words: only the frames that start so

1. frames    against OS 02.20, every pixel in RGB565 (pyreplay.py): v101python_ref/keys.json (the emulator's OS 02.20,
             22 Dec 2026) and the scrape's "Python/..." frames: the Editor (typing, colours, suggestions, clip, jump, limits),
             the Shell (history, long lines, input()), Catalog, Variable, Tools, files, casioplot, turtle, pyplot, HOME
2. language  what the OS's Shell answers to language.json's expressions, from the interpreter alone (pyharness.c)
3. files     what is really written: Save, Save As, New, Delete, the questions' answers
4. extras    CG100+'s own: Undo and Redo, the Editor at an error's line, deeper recursion; and none of them on the OS's
5. builds    the interpreter in every build, no word of Casio's in the source, its licence
6. search    HOME's search: the app by its words
7. themes    every theme: no colour a theme does not map (SIM_THEMECHECK); Full Screen
Not compared: a file dialog left by HOME is closed here (the OS has it open when Python comes back)"""
import io, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import pyreplay as P
words = [w for w in sys.argv[1:] if w != '-v']
VERB = '-v' in sys.argv
SHEET = 'conform/v101python' if VERB else None
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if VERB and not words or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:400]))

#--- 1. frames ---------------------------------------------------------------------------------------
for n, d, why in P.replay('v101python_ref/keys.json', 'v101python_ref', words, SHEET):
    total += 1
    passed += d == 0
    if d: print('FAIL frame %s: %d px %s' % (n, d, why))
if words:
    print('v101pythontest: passed %d of %d (frames only)' % (passed, total)); sys.exit()
def scrape(x):
    im = P.play({}, x['keys'])[0]
    a = Image.open('ref/scrape/frames/%s.png' % x['frame']).convert('RGB').crop((0, 0, 384, 216))
    return x['path'], -1 if im is None else int(P.differ(a, im).sum())
# (leave-save-...: recorded after other keys the scrape does not name; h2_, h3_ and 3. have that question)
S = [x for x in json.load(open('ref/scrape/index.json')) if x['path'].startswith('Python/') and '/leave-save' not in x['path']]
with ThreadPoolExecutor(8) as ex:
    for n, d in ex.map(scrape, S): check('scrape %s %s' % (n, d), d == 0, '%d px' % d)

#--- 2. language ---------------------------------------------------------------------------------------
LANG = json.load(open('v101python_ref/language.json'))
KNOWN = {'1j**2': "Casio's own sin is a little out: sin(pi) 1.225148e-16"}
SRC = '''def t(n):
  try:
    r=eval(n)
    print(n,"->",repr(r))
  except Exception as e:
    print(n,"!!",repr(e))
for n in N: t(n)
'''
with tempfile.TemporaryDirectory() as d:
    import glob
    exe = d + '/py'
    r = subprocess.run(['gcc', '-w', '-O1', '-DM2_HOST', '-DNDEBUG', '-I../mpy', '-o', exe, 'pyharness.c'] + glob.glob('../sim/build/objpy/*.o') + ['-lm'],
                       capture_output=True, text=True)
    check('language: the harness builds', r.returncode == 0, r.stderr[-300:])
    E = sorted(LANG)
    got = {}
    for i in range(0, len(E), 40):
        open(d + '/module.py', 'w', encoding='latin1').write('N=[' + ',\n'.join('"%s"' % e.replace('\\', '\\\\').replace('"', '\\"') for e in E[i:i + 40]) + ']\n' + SRC)
        o = subprocess.run([exe, d, 'from module import *'], capture_output=True, encoding='latin1', timeout=60).stdout
        for l in re.sub('[\t\r]', ' ', o).split('\n'):
            for e in E[i:i + 40]:
                e2 = e.replace('\\\\', '\\')
                for s in (' -> ', ' !! '):
                    for v in (e, e2):
                        if l.startswith(v + s): got.setdefault(e, l[len(v):].strip())
    for e in E:
        if e not in KNOWN: check('language: %s' % e, got.get(e) == LANG[e], 'OS %s, here %s' % (LANG[e], got.get(e)))

#--- 3. files ------------------------------------------------------------------------------------------
F = {'module.py': 'x=5\n', 'aa.py': 'q=1\n'}
def left(keys, files=F, **kw): return P.play(files, ('POW ' + keys).split(), **kw)[1]
def files(name, keys, want, **kw):
    got = left(keys, **kw)
    check('files: ' + name, got == want, got)
Y = 'ALPHA '                        # (the lowercase alpha lock off)
files('nothing typed, nothing written', 'NEXTTAB', F)
files('a missing module.py is made', 'HOME', {'module.py': ''}, files={})
files('Save', Y + '1 TOOLS 2 3', dict(F, **{'module.py': '1x=5\n'}))
files('ALPHA types uppercase then lowercase', 'ALPHA ALPHA 1 ALPHA ALPHA 1 TOOLS 2 3',
      {'module.py': 'Uu'}, files={'module.py': ''})
files('SHIFT locks the active case; ALPHA goes on to the next, for one letter',
      'ALPHA ALPHA SHIFT 1 1 ALPHA 1 1 TOOLS 2 3',
      {'module.py': 'UUu1'}, files={'module.py': ''})
files('not saved: nothing written', Y + '1', F)
files('Run asks: Yes saves', Y + '1 NEXTTAB 1', dict(F, **{'module.py': '1x=5\n'}))
files('Run asks: No does not', Y + '1 NEXTTAB 2', F)
files('Save As a new name', 'TOOLS 2 4 OK FRAC EXE', dict(F, **{'b.py': 'x=5\n'}))
files('Save As over a file: Cancel', 'TOOLS 2 4 OK XTT XTT EXE DOWN OK', F)
files('Save As over a file: OK', 'TOOLS 2 4 OK XTT XTT EXE OK', dict(F, **{'aa.py': 'x=5\n'}))
files('New', 'TOOLS 2 1 SQRT EXE', dict(F, **{'c.py': ''}))
files('New with a name that is there opens it, its text kept', 'TOOLS 2 1 XTT XTT EXE TOOLS 2 3', F)
files('Delete', 'TOOLS 2 5 1 1', {'module.py': 'x=5\n'})
files('Delete: Cancel', 'TOOLS 2 5 1 2', F)
files('Delete the open file: refused', 'TOOLS 2 5 2 OK OK', F)
files('another app from HOME: Yes saves', Y + '1 HOME 1 1', dict(F, **{'module.py': '1x=5\n'}))
files('another app from HOME: No', Y + '1 HOME 1 2', F)
files('CR LF ends are read, and written as LF', Y + '1 TOOLS 2 3', {'module.py': '1a\nb\n'}, files={'module.py': 'a\r\nb\r\n'})
check('files: a full storage: Memory ERROR, and the text is still there',
      b'Memory ERROR' in P.play(F, ('POW ' + Y + '1 TOOLS 2 3').split(), SIM_FILEFAIL='write:-11', SIM_TEXTLOG='1')[2].stderr)
check('files: ... and leaving Python then is refused (the changes are kept)',
      b'Memory ERROR' in P.play(F, ('POW ' + Y + '1 HOME 1 1').split(), SIM_FILEFAIL='write:-11', SIM_TEXTLOG='1')[2].stderr)

#--- 4. extras -----------------------------------------------------------------------------------------
PLUS = dict(SIM_VANILLA=None, SIM_LOWER=None)
files('undo', Y + '1 2 3 SHIFT BACK SHIFT BACK TOOLS 2 3', dict(F, **{'module.py': '1x=5\n'}), **PLUS)
files('undo and redo', Y + '1 2 3 SHIFT BACK SHIFT BACK SHIFT OK TOOLS 2 3', dict(F, **{'module.py': '12x=5\n'}), **PLUS)
files('undo Delete All', Y + 'AC 1 SHIFT BACK TOOLS 2 3', F, **PLUS)
files('undo a Catalog block in one step', 'CATALOG 1 POW DOWN DOWN OK SHIFT BACK TOOLS 2 3', F, **PLUS)
files('undo Cut and Paste', Y + 'SHIFT 0 RIGHT RIGHT EXE 2 SHIFT DOT SHIFT DOT SHIFT BACK SHIFT BACK SHIFT BACK TOOLS 2 3', F, **PLUS)
files('no undo on the OS: SHIFT BACK as it is there', Y + '1 2 3 SHIFT BACK TOOLS 2 3', dict(F, **{'module.py': '123x=5\n'}))
import random
rnd = random.Random(5)              # any typing undone is the file as it was, and redone is what it had become
KEYS = Y.split() + '1 2 LPAR RPAR EXE EXE LEFT RIGHT UP DOWN DEL DEL SIN EXP PLUS XTT COMMA'.split()
def fuzz(i):
    r = random.Random(i)
    k = [r.choice(KEYS[2:]) for _ in range(60)]
    base = {'module.py': 'def f(x):\n  return x\nprint(f(2))\n'}
    a = left(' '.join(Y.split() + k + ['TOOLS', '2', '3']), base, **PLUS)
    b = left(' '.join(Y.split() + k + ['SHIFT', 'BACK'] * 70 + ['TOOLS', '2', '3']), base, **PLUS)
    c = left(' '.join(Y.split() + k + ['SHIFT', 'BACK'] * 70 + ['SHIFT', 'OK'] * 70 + ['TOOLS', '2', '3']), base, **PLUS)
    return b == base and c == a, (i, a, b, c)
with ThreadPoolExecutor(8) as ex:
    for ok, why in ex.map(fuzz, range(40)): check('undo: 60 random keys %d' % why[0], ok, why)
E3 = {'module.py': 'a=1\nb=2\nc=1/0\nd=4\n'}
files('an error: BACK, and the cursor is on its line', 'NEXTTAB BACK ' + Y + '7 TOOLS 2 3', {'module.py': 'a=1\nb=2\n7c=1/0\nd=4\n'}, files=E3, **PLUS)
E4 = {'module.py': 'def f(n):\n  return 1/n\n\nf(0)\n'}
files("... in a function: on the function's line, not the call's", 'NEXTTAB BACK ' + Y + '7 TOOLS 2 3', {'module.py': 'def f(n):\n  7return 1/n\n\nf(0)\n'}, files=E4, **PLUS)
E5 = {'module.py': 'import h\n\nh.f(0)\n', 'h.py': 'def f(n):\n  return 1/n\n'}
files('... in another file: on the line of this one that called it', 'NEXTTAB BACK ' + Y + '7 TOOLS 2 3', {'module.py': 'import h\n\n7h.f(0)\n', 'h.py': E5['h.py']}, files=E5, **PLUS)
files('... none: the cursor stays', 'RIGHT NEXTTAB BACK ' + Y + '7 TOOLS 2 3', {'module.py': 'a7=1\nb=2\n'}, files={'module.py': 'a=1\nb=2\n'}, **PLUS)
files('... on the OS at the start', 'NEXTTAB BACK ' + Y + '7 TOOLS 2 3', {'module.py': '7a=1\nb=2\nc=1/0\nd=4\n'}, files=E3)

#--- 5. builds -----------------------------------------------------------------------------------------
cm = open('../CMakeLists.txt').read()
check('builds: CMakeLists has the interpreter in every build', 'mpy/py/*.c' in cm and 'CG_PYTHON' not in cm)
check('builds: build-giac.sh copies cgos/mpy', re.search(r'for d in .*mpy', open('../../tools/build-giac.sh').read())
      and re.search(r'for d in .*mpy', open('../../tools/build-codemap-test.sh').read()))
if os.path.exists('../CGOS.g3a'):
    b = open('../CGOS.g3a', 'rb').read()
    check('builds: CGOS.g3a under 3 MiB, with the interpreter', len(b) < 3 << 20 and b'pystack exhausted' in b, len(b))
if os.path.exists('../CGOS-giac.g3a'):
    check('builds: CGOS-giac.g3a has it', b'pystack exhausted' in open('../CGOS-giac.g3a', 'rb').read())
src = ''.join(open(f, encoding='latin1').read() for f in glob.glob('../src/py*.c') + glob.glob('../mpy/*.c'))
check("builds: Casio's turtle.py and pyplot.py are read from the OS, not in the source", 'def forward' not in src and 'def scatter' not in src)
check('builds: MicroPython has its licence', 'The MIT License' in open('../mpy/LICENSE').read())

#--- 6. HOME's search ------------------------------------------------------------------------------------
L = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
for w in ('PYTHON', 'PROGRAM', 'CODING'):
    im, _, r = P.play(F, ['CATALOG'] + [L[c] for c in w] + ['EXE'], SIM_TEXTLOG='1', **PLUS)
    last = r.stderr.decode('latin1')
    last = last[last.rfind('\nKEY '):]
    check('search: %s opens it' % w, 'module.py' in last, last[-300:])

#--- 7. themes and Full Screen ---------------------------------------------------------------------------
out = subprocess.run([P.SIM, '--palettes'], capture_output=True, text=True, env=dict(P.clean, SIM_APP='os')).stdout
NT = int(re.search(r'THEMES (\d+)', out).group(1))
T = {'module.py': 'import math\nclass A:\n  """doc"""\n  def f(x): # c\n    return "s"+str(4)\nprint(1/0)\n'}
G = {'module.py': 'from casioplot import *\ndraw_string(9,9,"Hi",(255,0,0),"large")\nshow_screen()\n'}
SCR = {'editor': (T, ''), 'suggestion': (T, 'XTT'), 'strip': (T, 'TOOLS 1'), 'clip': (T, 'SHIFT 0 DOWN DOWN'), 'catalog': (T, 'CATALOG 1'), 'all': (T, 'CATALOG 8'),
       'variable': (T, 'VARIABLE'), 'files': (T, 'TOOLS 2 2'), 'name': (T, 'TOOLS 2 1'), 'save?': (T, 'ALPHA 1 NEXTTAB'), 'shell': (T, 'NEXTTAB'),
       'history': (T, 'NEXTTAB UP UP'), 'drawing': (G, 'NEXTTAB')}
def theme(a):
    t, n = a
    with tempfile.NamedTemporaryFile() as lg:
        r = P.play(SCR[n][0], ('POW ' + SCR[n][1]).split(), SIM_THEME=str(t), SIM_THEMECHECK='1', SIM_THEMELOG=lg.name, **PLUS)[2]
        return t, n, r.returncode, open(lg.name).read().strip()
with ThreadPoolExecutor(8) as ex: res = list(ex.map(theme, [(t, n) for t in range(1, NT) for n in SCR]))
for n in SCR:
    bad = [(t, rc, b[:120]) for t, m, rc, b in res if m == n and (rc or b)]
    check('themes: %s in all %d' % (n, NT - 1), not bad, bad)
for n in SCR:
    im = P.play(SCR[n][0], ('POW ' + SCR[n][1]).split(), SIM_FULL='1', **PLUS)[0]
    check('Full Screen: %s' % n, im and im.size == (396, 224), im and im.size)
print('v101pythontest: passed %d of %d' % (passed, total))
