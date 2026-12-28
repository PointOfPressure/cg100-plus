#!/usr/bin/env python3
"""CRITPYTHONFIX: Python and Memory after the critique (REPORT-critpythonfix.md), in the simulator, from HOME with a novice's keys.

1. shell    EXE on an empty prompt is a new prompt, no error; a line of spaces too
2. catalog  sys, struct and os in Python's CATALOG have their words, and each of them is one the interpreter has
3. rename   a long name kept as it is, and with a letter added
4. memory   Main Memory's TOOLS has only what works, Copy and Move say how to go on; + off: Casio's menu, no such line
5. looks    a long name stays inside Delete's box, and makes only itself small; the text editor's star and its small a
    critpythonfixtest.py [-v] [part ...]"""
import io, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import scratch
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
V = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['shell', 'catalog', 'rename', 'memory', 'looks']
SIM = os.environ.get('SIM_BIN') or os.path.abspath('../sim/build/sim')
passed = total = 0
LONG = 'averyveryverylongfilenamethatgoeson.txt'
FILES = {LONG: b'hello', 'BIG.BIN': b'x' * 1234567, 'b.txt': b'abc'}


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:400]))


def run(keys, files={}, **env):
    """(the last screen's words [(x, y, text)], its picture, the storage's names)"""
    with tempfile.TemporaryDirectory(prefix='critpyf') as d:
        for n, b in files.items(): open(os.path.join(d, n), 'wb').write(b)
        e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
        e.update(SIM_APP='os', SIM_STORE=d, SIM_RAD='1', SIM_TEXTLOG='1', SIM_LOWER='0', **env)
        r = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=120)
        log = r.stderr.decode('latin1')
        log = log[log.rfind('\nKEY '):]
        w = [(int(a), int(b), c) for a, b, c in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', log, re.M)]
        return w, np.asarray(Image.open(io.BytesIO(r.stdout)).convert('L')).astype(int), sorted(n for n in os.listdir(d) if not n.startswith(('CG100P', '@')))


def say(w): return ' | '.join(t for _, _, t in w)


def shell():
    w, _, _ = run('POW NEXTTAB OK')
    check('shell: EXE on an empty prompt: no error', 'Error' not in say(w), say(w))
    at = run('POW NEXTTAB')[1][:, 0:28] < 128
    y = max(i for i in range(185) if at[i].any() and i > 27)      # (the last prompt's lowest row)
    p = at[y - 11:y + 1]
    n = lambda k: sum((q[i:i + 12] == p).all() for q in [run(k)[1][:, 0:28] < 128] for i in range(27, 185))
    got = [n(k) for k in ('POW NEXTTAB', 'POW NEXTTAB OK', 'POW NEXTTAB OK OK')]
    check('shell: one prompt more each time', p.any() and got == [got[0], got[0] + 1, got[0] + 2], got)


def catalog():
    """every word of the three lists, read by going down them"""
    def words(up):
        got = []
        for d in range(12):
            w, _, _ = run('POW NEXTTAB CATALOG ' + ('UP ' * up or 'DOWN ' * -up) + 'OK ' + 'DOWN ' * d)
            got += [t.strip() for x, y, t in w if y > 60]
        return set(got)
    for name, up, want in (('sys', None, ('exit()', 'maxsize', 'path', 'version', 'import sys')), ('struct', None, ('pack(,)', 'unpack(,)', 'calcsize()', 'import struct')),
                           ('os', None, ('path.exists()', 'listdir()', 'remove()'))):
        if up is None:
            for up in [*range(1, 8), *range(-14, -4)]:      # (where it is: groups are added at the end)
                if 'import ' + name in words(up): break
        got = words(up)
        for t in want: check('catalog: %s has %s' % (name, t), t in got, sorted(got))


def rename():
    check('rename: OK with nothing typed changes nothing', LONG in run('COS NEXTTAB TOOLS 6 EXE', FILES)[2])
    n = run('COS NEXTTAB TOOLS 6 RIGHT DEL 1 EXE', FILES)[2]
    check('rename: another first letter, the rest of the name whole', [x for x in n if x[1:] == LONG[1:] and x != LONG] and LONG not in n, n)
    n = run('COS NEXTTAB DOWN TOOLS 6 1 EXE', FILES)[2]
    check('rename: a short name', LONG in n and [x for x in n if x[1:] == 'b.txt'], n)


def memory():
    t = lambda k, **e: say(run(k, FILES, **e)[0])
    w = t('COS TOOLS')
    check("memory: Main Memory's TOOLS: Delete, no Backup, no Save As", 'Delete' in w and 'Backup' not in w and 'Save As' not in w, w)
    w = t('COS TOOLS', SIM_VANILLA='1')
    check("memory: + off: Casio's three", all(x in w for x in ('Backup', 'Save As', 'Delete')), w)
    for k, n in (('4', 'Copy'), ('5', 'Move')):
        w = t('COS NEXTTAB TOOLS ' + k)
        check('memory: %s says how to go on' % n, '[TOOLS]:Paste Here' in w and n in w, w)
    w = t('COS NEXTTAB TOOLS 4 BACK')
    check('memory: the line goes with the copy', 'Paste Here' not in w, w)
    check('memory: no such line before', 'Paste Here' not in t('COS NEXTTAB'))


def looks():
    w, p, _ = run('COS NEXTTAB TOOLS 7', FILES)
    check('looks: Delete: the name ends before the box does', any(t.startswith('averyvery') and t.endswith('\\xe5\\x94') for _, _, t in w), say(w))
    check('looks: Delete: nothing at the edge of the box beside it', (p[66:94, 342:352] > 200).all())
    a = run('COS NEXTTAB DOWN', {'BIG.BIN': b'x', 'b.txt': b'abc'})[1]      # (b.txt first, not lit)
    b = run('COS NEXTTAB', FILES)[1]                                        # (b.txt second, not lit)
    ink = lambda im, y: int((im[y - 26:y - 3, 38:190] < 128).sum())
    check('looks: the list: b.txt is as big beside a long name as without', ink(a, 74) == ink(b, 98) and ink(a, 74) > 0, (ink(a, 74), ink(b, 98)))
    star = lambda k: any(t.startswith('*') for _, _, t in run('COS NEXTTAB DOWN OK ' + k, FILES)[0])
    check('looks: the editor: a change has the star', star('1'))
    check('looks: ... Undo takes it away', not star('1 SHIFT BACK'))
    check('looks: ... two changes, two Undos', not star('1 RIGHT 2 SHIFT BACK SHIFT BACK'))
    check('looks: ... one Undo of two leaves it', star('1 RIGHT 2 SHIFT BACK'))
    check('looks: ... Redo brings it back', star('1 SHIFT BACK SHIFT OK'))
    icon = lambda k: run('COS NEXTTAB DOWN OK ' + k, FILES)[1][0:22, 18:40]
    A, a = icon(''), icon('1')
    check('looks: the editor: a capital comes: A; small letters come: a', (A != a).any())
    check('looks: ... ABC (VARIABLE): A, after a letter too', (icon('VARIABLE 1') == A).all())


with ThreadPoolExecutor(5) as ex:
    for r in [ex.submit({'shell': shell, 'catalog': catalog, 'rename': rename, 'memory': memory, 'looks': looks}[p]) for p in PARTS]: r.result()
print('critpythonfixtest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
