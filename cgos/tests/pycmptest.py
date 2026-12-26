#!/usr/bin/env python3
"""PY129: old scripts do not notice MicroPython 1.29. pycmptest.py [-v] [word ...]   words: only scripts with them in the name
pycmp_scripts.txt's scripts, and v101python_ref's (what was run on the emulated OS), on Casio's 1.9.4 (pyharness.c) and on
the + 's 1.29 (pyharness129.c): every character printed, errors and their lines too. "| new": an error on 1.9.4 that works
on 1.29. "| line": a bad line named by 1.9.4 as the one after it (3 for a colon missing in 2); 1.29 names the line itself.
(sorted() of what is equal: 1.29 keeps its order, as Python's, 1.9.4 does not: no program here has any; py129lib.txt does)
The expressions of v101python_ref/language.json: 1.29 answers what OS 02.20 answered.
The pictures of casioplot, turtle and pyplot are in py129test.py."""
import glob, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
WORDS = [w for w in sys.argv[1:] if w != '-v']
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if VERB or not ok: print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else '\n' + str(why)[:1500]))
S = {}
for part in re.split(r'(?m)^### ', open('pycmp_scripts.txt', encoding='latin1').read())[1:]:
    name, text = part.split('\n', 1)
    assert name not in S, name
    S[name] = text
seen = set()
for k, v in sorted(json.load(open('v101python_ref/keys.json')).items()):
    for n, t in sorted(v.get('files', {}).items()):
        # (with its other files; the ones that draw or wait are for the app)
        if n == 'module.py' and t.strip() and t not in seen and not re.search(r'casioplot|turtle|pyplot|input|while (1|True)|open\(|randint|random\(', t):
            seen.add(t)
            S['OS frame %s' % k] = (v['files'], t)
D = tempfile.TemporaryDirectory()
O = '../sim/build/'
def build(out, src, inc, objs):
    r = subprocess.run(['gcc', '-w', '-O1', '-DM2_HOST', '-DNDEBUG', '-I' + inc, '-o', D.name + '/' + out, src] + objs + ['-lm'], capture_output=True, text=True)
    check('the harness %s builds' % out, r.returncode == 0, r.stderr[-600:])
build('old', 'pyharness.c', '../mpy', glob.glob(O + 'objpy/*.o'))
build('new', 'pyharness129.c', '../mpy129', glob.glob(O + 'objpy129/*.o') + [O + 'objpy/formatfloat.o', '../src/inflate.c'])
def run(exe, text, files={}, stack='4096'):
    with tempfile.TemporaryDirectory(dir=D.name) as d:
        for n, t in dict(files, **{'module.py': text}).items(): open(os.path.join(d, n), 'w', encoding='latin1', newline='').write(t)
        r = subprocess.run([D.name + '/' + exe, d, 'from module import *', 'print("[end]")'], capture_output=True, timeout=60, stdin=subprocess.DEVNULL)
        return r.returncode, r.stdout.decode('latin1')

# the comparison compares: what is printed is there, and one letter or one digit less is seen
for exe in ('old', 'new'):
    check('%s: its output is caught' % exe, run(exe, 'print("abc",1/3)\n1/0') == (0, 'abc 0.3333333333333333\n!File "module.py", line 2, in <module>\n!ZeroDivisionError: division by zero\n[end]\n'), run(exe, 'print("abc",1/3)\n1/0'))
check('two outputs that differ are seen', run('old', 'print(0.1)') != run('new', 'print(0.2)'))
LINE = {'OS frame ecol_0', 'OS frame er2_0', 'OS frame vt_11_a'}      # (as "| line")
def both(kv):
    f, t = kv[1] if isinstance(kv[1], tuple) else ({}, kv[1])
    return kv[0], run('old', t, f), run('new', t, f)
todo = [kv for kv in S.items() if all(w in kv[0] for w in WORDS)]
with ThreadPoolExecutor(8) as ex:
    for name, a, b in ex.map(both, todo):
        ends = a[0] == b[0] == 0 and a[1].endswith('[end]\n') and b[1].endswith('[end]\n')
        if name.endswith('| new'): check(name, ends and re.search('(?m)^!', a[1]) and not re.search('(?m)^!', b[1]), '1.9.4: %s\n1.29:  %s' % (a, b))
        elif name.endswith('| line') or name in LINE:
            less = re.sub(r'(?m)^(!File "module.py", line )(\d+)$', lambda m: m[1] + str(int(m[2]) - 1), a[1])
            check(name, ends and a[1] != b[1] == less, '1.9.4: %s\n1.29:  %s' % (a[1], b[1]))
        else: check(name, ends and a == b, '1.9.4: %s\n1.29:  %s' % (a[1], b[1]))
if not WORDS: check('150 scripts and more', len(todo) >= 150, len(todo))

#--- the expressions OS 02.20 answered -------------------------------------------------------------------
# (what 1.29 can do and the OS cannot, or does better; and Casio's own sin, as in v101pythontest.py)
MORE = {'"a,b".partition(",")', '"a\\nb".splitlines()', '"abc".center(9)', '"abc".encode()', '1_0', '1_000', 'complex("1+2j")', 'pow(2,10,7)', 'round(1234,-2)', '1j**2'}
if not WORDS:
    LANG = json.load(open('v101python_ref/language.json'))
    SRC = '''def t(n):
  try:
    r=eval(n)
    print(n,"->",repr(r))
  except Exception as e:
    print(n,"!!",repr(e))
for n in N: t(n)
'''
    E = sorted(LANG)
    got = {}
    for i in range(0, len(E), 40):
        part = E[i:i + 40]
        o = run('new', 'N=[' + ',\n'.join('"%s"' % e.replace('\\', '\\\\').replace('"', '\\"') for e in part) + ']\n' + SRC)[1]
        for l in re.sub('[\t\r]', ' ', o).split('\n'):
            for e in part:
                for v in (e, e.replace('\\\\', '\\')):
                    for s in (' -> ', ' !! '):
                        if l.startswith(v + s): got.setdefault(e, l[len(v):].strip())
    for e in E:
        if e in MORE: check('OS: %s: more than the OS has' % e, got.get(e) and got[e] != LANG[e] and (e == '1j**2' or got[e].startswith('->')), got.get(e))
        else: check('OS: ' + e, got.get(e) == LANG[e], 'OS %s\n1.29 %s' % (LANG[e], got.get(e)))
print('pycmptest: passed %d of %d' % (passed, total))
