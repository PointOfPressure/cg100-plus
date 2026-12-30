#!/usr/bin/env python3
"""V200KINFIX: Memory's file explorer and text editor (src/explorer.c, src/textedit.c), with the + on (Kin1009's, as is most
of this test, pull request 149).

Every case works on a real folder (SIM_STORE) and looks at what is in it afterwards: files opened, edited, made, copied,
moved, renamed and deleted; CG100+'s own files and those that start it left as they were; a file whole after a write that
failed or a power cut at each step; random edits against a model of the text in Python.
    python3 tests/memfilestest.py [-v] [name-part]"""
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
import scratch
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.environ.get('SIM_BIN') or os.path.join(HERE, '..', 'sim', 'build', 'sim')       # (SIM_BIN: one built with ASan)
VERB = '-v' in sys.argv
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]
results = []
SAFE = ['CG100P.CFG', 'CG100P.VAR', 'CG100P.LOG', 'CG100P.THM', 'CUSTART.BIN', 'CUHOOKS.BIN', 'CUKEYS.BIN', 'cu.bin', 'mpm.bin', 'CGOS.g3a', 'CGMATHS.CGP', 'EACT.g3a']


def case(name, ok, detail=''):
    results.append(bool(ok))
    if not ok or VERB:
        print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + str(detail)[:300]))


def nat(s):
    return [(0, int(x)) if x.isdigit() else (1, x.lower()) for x in re.findall(r'\d+|\D', s)]


class Store:
    """files: {'DATA/a.txt': b'..', 'Empty/': None}"""

    def __init__(self, files):
        self.d = tempfile.mkdtemp(prefix='memf')
        for n, b in files.items():
            p = os.path.join(self.d, n)
            os.makedirs(p if b is None else os.path.dirname(p), exist_ok=True)
            if b is not None:
                open(p, 'wb').write(b)

    def go(self, name, folder=''):
        """the keys from a folder's first row to name"""
        there = [n for n in os.listdir(os.path.join(self.d, folder)) if n[0] not in '.@']        # (hidden ones off)
        there.sort(key=lambda n: (not os.path.isdir(os.path.join(self.d, folder, n)), nat(n)))
        return 'DOWN ' * there.index(name)

    def run(self, keys, **env):
        e = dict(os.environ, SIM_APP='memory', SIM_STORE=self.d, SIM_LOWER='0', SIM_TEXTLOG='1')
        for k in ('SIM_VANILLA', 'SIM_THEME', 'SIM_FULL', 'SIM_CUTAT', 'SIM_CUTIN', 'SIM_FILEFAIL'):
            e.pop(k, None)
        e.update(env)
        r = subprocess.run([SIM] + ['NEXTTAB'] + keys.split(), env=e, capture_output=True, timeout=300)
        self.log = r.stderr.decode('latin-1')
        self.frame = r.stdout
        self.rc = r.returncode
        return self

    def tree(self):
        out = {}
        for r, ds, fs in os.walk(self.d):
            rel = os.path.relpath(r, self.d)
            rel = '' if rel == '.' else rel + '/'
            for x in ds:
                out[rel + x + '/'] = None
            for f in fs:
                if not (rel == '' and f.startswith('CG100P.') and f not in self.keep):
                    out[rel + f] = open(os.path.join(r, f), 'rb').read()
        return out
    keep = ()

    def end(self):
        shutil.rmtree(self.d, ignore_errors=True)


def check(name, files, keys, want, text=None, **env):
    """want: {file: bytes, or None: gone} that change; every other file as it was. keys: text, or a function of the store"""
    s = Store(files)
    s.keep = [f for f in files if '/' not in f]
    before = s.tree()
    s.run(keys(s) if callable(keys) else keys, **env)
    after = s.tree()
    for f, b in want.items():
        if b is None and not f.endswith('/') or b == 'gone':
            before.pop(f, None)
        else:
            before[f] = b
    diff = sorted(set(k for k in set(before) | set(after) if before.get(k, 0) != after.get(k, 0)))
    ok = s.rc == 0 and not diff and (text is None or text in s.log)
    case(name, ok, 'rc %d, differ %s, text %s' % (s.rc, [(d, after.get(d, 'not there')) for d in diff], text is None or text in s.log))
    s.end()


FILES = {'NOTES.TXT': b'one two\nthree\n', 'DATA/a.csv': b'1,2\n', 'DATA/deep/x.txt': b'x', 'Empty/': None, 'zed.bin': bytes(range(256))}
T = 'TOOLS '
OPEN, NEW, FOLDER, COPY, MOVE, RENAME, DELETE, DETAIL, SORT = (T + '%d ' % i for i in range(1, 10))
PASTE = T + '1 '


def at(name, keys, folder=''):
    return lambda s: s.go(name, folder) + keys


def explorer():
    out = []
    a = lambda *x, **k: out.append((x, k))
    a('open/text', FILES, at('NOTES.TXT', 'OK'), {}, 'one two')
    a('open/tools', FILES, at('NOTES.TXT', OPEN), {}, 'one two')
    a('open/not-a-text', FILES, at('zed.bin', 'OK'), {}, 'Not a text file')
    a('open/table', FILES, 'OK DOWN OK', {}, '1,2')
    a('open/detail', FILES, at('NOTES.TXT', DETAIL), {}, 'Text File')
    a('make/folder', FILES, FOLDER + 'XTT FRAC EXE', {'AB/': None})
    a('make/folder-in-folder', FILES, 'OK ' + FOLDER + 'XTT FRAC EXE', {'DATA/AB/': None})
    a('make/folder-there-already', FILES, FOLDER + 'POW XTT DIV XTT EXE', {}, 'Already Exists')        # DATA
    a('make/file', FILES, NEW + '1 XTT FRAC EXE XTT FRAC BACK 1', {'AB.txt': b'Ab'})
    a('make/python-small-letters', FILES, NEW + '4 XTT EXE XTT FRAC BACK 1', {'A.py': b'ab'})
    a('make/not-over-another', dict(FILES, **{'ab.TXT': b'mine'}), NEW + '1 XTT FRAC EXE', {}, 'Already Exists')
    a('delete/asks', FILES, at('NOTES.TXT', DELETE), {}, 'Delete?')
    a('delete/cancel', FILES, at('NOTES.TXT', DELETE + '2'), {})
    a('delete/file', FILES, at('NOTES.TXT', DELETE + '1'), {'NOTES.TXT': None})
    a('delete/del-key', FILES, at('NOTES.TXT', 'DEL 1'), {'NOTES.TXT': None})
    a('delete/empty-folder', FILES, at('Empty', 'DEL OK'), {'Empty/': 'gone'})
    a('delete/full-folder-ok-is-cancel', FILES, 'DEL OK', {})
    a('delete/full-folder', FILES, 'DEL 2', {'DATA/': 'gone', 'DATA/deep/': 'gone', 'DATA/a.csv': None, 'DATA/deep/x.txt': None})
    a('delete/folder-with-hidden-files-is-left-whole', dict(FILES, **{'DATA/deep/.x': b'h'}), 'DEL 2', {}, "Can't delete this folder")
    a('delete/folder-with-long-name-in-it', dict(FILES, **{'DATA/deep/' + 'n' * 50 + '.txt': b'h'}), 'DEL 2', {}, "Can't delete this folder")
    a('rename/file-keeps-its-kind', FILES, at('NOTES.TXT', RENAME + 'AC XTT FRAC EXE'), {'NOTES.TXT': None, 'AB.TXT': b'one two\nthree\n'})
    a('rename/folder', FILES, at('Empty', RENAME + 'AC XTT FRAC EXE'), {'Empty/': 'gone', 'AB/': None})
    a('rename/not-over-another', dict(FILES, **{'ab.txt': b'mine'}), at('NOTES.TXT', RENAME + 'AC XTT FRAC EXE'), {}, 'Already Exists')
    a('copy/here', FILES, at('NOTES.TXT', COPY + PASTE), {'NOTES-2.TXT': FILES['NOTES.TXT']})
    a('copy/twice', dict(FILES, **{'NOTES-2.TXT': b'2'}), at('NOTES.TXT', COPY + PASTE), {'NOTES-3.TXT': FILES['NOTES.TXT']})
    big = bytes(random.Random(5).randrange(256) for _ in range(100001))
    a('copy/big-odd-size', dict(FILES, **{'big.bin': big}), at('big.bin', COPY + 'PGUP PGUP PGUP OK ' + PASTE), {'DATA/big.bin': big})
    a('copy/empty-file', dict(FILES, **{'e.txt': b''}), at('e.txt', COPY + PASTE), {'e-2.txt': b''})
    a('copy/to-folder', FILES, at('NOTES.TXT', COPY + 'PGUP PGUP PGUP OK ' + PASTE), {'DATA/NOTES.TXT': FILES['NOTES.TXT']})
    a('copy/folder', FILES, COPY + 'DOWN OK ' + PASTE,
      {'Empty/DATA/': None, 'Empty/DATA/deep/': None, 'Empty/DATA/a.csv': b'1,2\n', 'Empty/DATA/deep/x.txt': b'x'})
    a('copy/folder-into-itself', FILES, COPY + 'OK ' + PASTE, {}, "A folder can't go")
    a('copy/too-deep', dict(FILES, **{'Empty/in/': None}), COPY + 'DOWN OK OK ' + PASTE, {}, "Can't paste this folder")
    a('move/file', FILES, at('NOTES.TXT', MOVE + 'PGUP PGUP PGUP OK ' + PASTE), {'NOTES.TXT': None, 'DATA/NOTES.TXT': FILES['NOTES.TXT']})
    a('move/folder', FILES, MOVE + 'DOWN OK ' + PASTE, {'DATA/': 'gone', 'DATA/deep/': 'gone', 'DATA/a.csv': None, 'DATA/deep/x.txt': None,
      'Empty/DATA/': None, 'Empty/DATA/deep/': None, 'Empty/DATA/a.csv': b'1,2\n', 'Empty/DATA/deep/x.txt': b'x'})
    a('move/here-does-nothing', FILES, at('NOTES.TXT', MOVE + PASTE), {})
    a('move/not-written-the-original-stays', FILES, at('NOTES.TXT', MOVE + 'PGUP PGUP PGUP OK ' + PASTE), {}, 'Not pasted', SIM_FILEFAIL='write:-36')
    two = dict(FILES, **{'DATA/notes.txt': b'old'})
    a('overwrite/asks', two, at('NOTES.TXT', COPY + 'PGUP PGUP PGUP OK ' + PASTE + '2'), {}, 'Overwrite OK?')
    a('overwrite/ok', two, at('NOTES.TXT', COPY + 'PGUP PGUP PGUP OK ' + PASTE + '1'), {'DATA/notes.txt': FILES['NOTES.TXT']})
    a('overwrite/failed-the-old-stays', two, at('NOTES.TXT', COPY + 'PGUP PGUP PGUP OK ' + PASTE + '1'), {}, 'Not pasted', SIM_FILEFAIL='write:-36')
    a('long/path', {('f' * 38) + '/' + ('g' * 38) + '/' + 'a name past the end.txt': b'q'}, 'OK OK OK', {}, 'The path is too long.')
    a('long/path-not-deleted', {('f' * 38) + '/' + ('g' * 38) + '/' + 'a name past the end.txt': b'q'}, 'DEL 2', {}, "Can't delete this folder")
    a('recover/new-one-whole', {'N.TXT.cgt': b'new'}, '', {'N.TXT.cgt': None, 'N.TXT': b'new'})
    a('recover/new-one-cut', {'N.TXT': b'old', 'N.TXT.cgt': b'n'}, '', {'N.TXT.cgt': None})
    a('main-memory-tab', FILES, 'PREVTAB', {}, 'Main Memory')
    a('sort/size', FILES, SORT + '2 TOOLS TOOLS', {}, 'NOTES.TXT')
    a('plus-off/no-explorer', FILES, 'TOOLS', {}, 'Load', SIM_VANILLA='1')
    return out


def hidden():
    """Tools > Hide Hidden Files (the 10th row, key 0; on unless switched off), for names that start with a dot"""
    out = []
    a = lambda *x, **k: out.append((x, k))
    HIDE = T + '0 '
    H = {'.secret': b'sss', 'b.txt': b'b'}
    a('hidden/not-listed', H, 'DEL 1', {'b.txt': None})
    # (the lit name stays lit, so UP goes to .secret, which is listed first)
    a('hidden/listed-and-deleted', H, HIDE + 'UP DEL 1', {'.secret': None})
    a('hidden/switched-on-again', H, HIDE + HIDE + 'DEL 1', {'b.txt': None})
    a('hidden/the-lit-name-stays-lit', {'.s': b's', 'a.txt': b'a', 'b.txt': b'b'}, 'DOWN ' + HIDE + 'DEL 1', {'b.txt': None})
    a('hidden/only-hidden-ones-in-the-folder', {'.secret': b's'}, T + '3 DEL 1', {'.secret': None})        # (No Data: its third row)
    a('hidden/copy', H, HIDE + 'UP ' + COPY + PASTE, {'.secret-2': b'sss'})
    a('hidden/folder-with-one-is-deleted-once-listed', {'D/.x': b'h'}, HIDE + 'DEL 2', {'D/': 'gone', 'D/.x': None})
    return out


def kept():
    """the choice is saved: still off when Memory is opened again"""
    s = Store({'.secret': b'sss', 'b.txt': b'b'})
    s.run(T + '0')
    s.run('DEL 1')
    case('hidden/the-choice-is-kept', not os.path.exists(s.d + '/.secret') and os.path.exists(s.d + '/b.txt'), os.listdir(s.d))
    open(s.d + '/.secret', 'wb').write(b'sss')
    s.run('TOOLS ' + '0')           # (on again, in another run)
    s.run('DEL 1')
    there = os.listdir(s.d)
    case('hidden/switched-back-is-kept', '.secret' in there, there)
    s.end()


def names():
    """lib/files.c's own check of a name, which the simulator has not: ".name" passes, "." and ".." do not"""
    src = open(os.path.join(HERE, '..', '..', 'lib', 'files.c')).read()
    code = src[src.index('static bool valid_83('):src.index('static bool valid_name(')]
    cases = [('.secret', 1), ('D\\.x', 1), ('.d\\a.txt', 1), ('a.txt', 1), ('.', 0), ('..', 0), ('..\\a', 0), ('D\\..', 0)]
    c = '#include <stdbool.h>\n#include <stdint.h>\n#include <stdio.h>\n#include <string.h>\n#define FILE_NAME_MAX 40\n' + code + 'int main(void) {\n' + ''.join(
        'printf("%%d", valid_path("%s", false));\n' % n.replace('\\', '\\\\') for n, _ in cases) + 'return 0; }\n'
    d = tempfile.mkdtemp(prefix='memn')
    open(d + '/n.c', 'w').write(c)
    subprocess.run(['gcc', '-o', d + '/n', d + '/n.c'], check=True)
    got = subprocess.run([d + '/n'], capture_output=True, text=True).stdout
    case('hidden/names-lib-takes', got == ''.join(str(w) for _, w in cases), got)
    shutil.rmtree(d)


def view():
    """OK on a Main Memory entry (memview.c): what it holds, read only. CG100P.VAR as vars.c writes it (little endian here)"""
    def rec(tag, idx, data):
        return struct.pack('<BBI', tag, idx, len(data)) + data

    def lst(n, vals):
        return rec(2, n, struct.pack('<H18s', len(vals), b'') + struct.pack('<%dd' % len(vals), *vals))
    cols, rows = 6, 9
    body = (rec(1, 0, struct.pack('<ddBB', 3.25, 0.0, 0, 0)) + lst(0, [7.5 + i for i in range(20)]) + lst(2, [9])
            + rec(4, 0, struct.pack('<HH%dd' % (rows * cols), rows, cols, *[100 * r + c for r in range(rows) for c in range(cols)])))
    var = b'CGVR' + struct.pack('<HHII', 1, 16, len(body), zlib.adler32(body)) + body
    # (the rows: ALPHA MEM, LISTFILE, MAT_VCT, SETUP)
    def look(name, keys, want, absent=(), app='memory', **env):
        d = tempfile.mkdtemp(prefix='memv')
        open(d + '/CG100P.VAR', 'wb').write(var)
        e = dict(os.environ, SIM_APP=app, SIM_STORE=d, SIM_TEXTLOG='1')
        for k in ('SIM_VANILLA', 'SIM_THEME', 'SIM_FULL'):
            e.pop(k, None)
        e.update(env)
        r = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
        page = r.stderr.decode('latin-1').split('KEY ')[-1]        # (what the last key drew)
        shown = [t.split(' ', 3)[-1].rstrip() for t in page.split('\n') if t.startswith('TEXT ')]
        ok = r.returncode == 0 and all(w in shown for w in want) and not any(a in shown for a in absent)
        case('view/' + name, ok, shown)
        kept = open(d + '/CG100P.VAR', 'rb').read()
        case('view/' + name + '/nothing-written', kept == var)
        shutil.rmtree(d)
    look('alpha', 'OK', ['ALPHA MEM', 'A', '3.25'])
    look('list', 'DOWN OK OK', ['LIST 1', '7.5', '13.5'], ['14.5'])
    look('list-scrolled', 'DOWN OK OK PGDOWN', ['14.5', '20.5'], ['7.5'])
    look('list-file', 'DOWN OK DOWN DOWN OK', ['LISTFILE 1', 'LIST 1', '20', 'LIST 3'])
    look('matrix', 'DOWN DOWN OK OK', ['MAT A', '503', '1', '4'], ['504'])
    look('matrix-right', 'DOWN DOWN OK OK RIGHT RIGHT RIGHT', ['505', '6'], ['501'])
    look('setup', 'DOWN DOWN DOWN OK', ['SETUP', 'Angle', 'Complex Mode'])
    look('back', 'DOWN OK OK BACK', ['Main Memory', 'LIST 1'])
    d = tempfile.mkdtemp(prefix='memv')             # (Calculate's history is the SYSTEM entry)
    e = dict(os.environ, SIM_APP='calc', SIM_STORE=d, SIM_TEXTLOG='1')
    e.pop('SIM_VANILLA', None)
    subprocess.run([SIM, '1', 'PLUS', '2', 'EXE', 'HOME'], env=e, capture_output=True, timeout=300)
    r = subprocess.run([SIM, 'UP', 'OK'], env=dict(e, SIM_APP='memory'), capture_output=True, timeout=300)
    page = r.stderr.decode('latin-1').split('KEY ')[-1]
    case('view/history', ' SYSTEM' in page and ' 1+2' in page and re.search(r'TEXT \d+ \d+ 3\n', page), page)
    shutil.rmtree(d)
    look('plus-off', 'DOWN DOWN DOWN OK', ['Main Memory'], ['Angle'], SIM_VANILLA='1')


def protected():
    out = []
    files = dict({f: f.encode() * 3 for f in SAFE}, **{'other.txt': b'o', 'DATA/CUSTART.BIN': b'copy', 'DATA/x.txt': b'x'})
    del files['CG100P.VAR'], files['CG100P.CFG']        # (the app writes those itself)
    for f in files:
        if f not in SAFE:
            continue
        for what, keys in (('delete', DELETE + '1 OK'), ('del-key', 'DEL 1 OK'), ('rename', RENAME + 'AC XTT EXE'), 
                           ('open', 'OK XTT BACK 1'), ('move', MOVE + 'PGUP PGUP PGUP PGUP OK ' + PASTE)):
            # (nothing is held after a refused Move, so there "1" opens DATA's first file: it is left at once)
            out.append((('protected/%s/%s' % (f, what), files, at(f, keys), {}, 'Protected file'), {}))
    paste = lambda s: 'OK ' + s.go('CUSTART.BIN', 'DATA') + COPY + 'BACK ' + PASTE + '1'
    out.append((('protected/not-overwritten', files, paste, {}, 'Protected file'), {}))
    gone = {k: v for k, v in files.items() if k != 'CUSTART.BIN'}
    out.append((('protected/not-made-by-paste', gone, paste, {}, 'Protected file'), {}))
    out.append((('protected/not-in-a-folder', files, lambda s: 'OK ' + s.go('CUSTART.BIN', 'DATA') + 'DEL 1', {'DATA/CUSTART.BIN': None}), {}))
    out.append((('protected/draft-of-one', {'CUHOOKS.BIN': b'hook', 'CG100P.DFT': b'CGD1\0CUHOOKS.BIN\0changed'}, '1 BACK 1',
                 {'CG100P.DFT': None}), {}))
    return out


def editor():
    out = []
    N = {'N.TXT': b'one two\nthree\n'}
    a = lambda *x, **k: out.append((x, k))
    a('edit/type-save', N, 'OK XTT FRAC ' + T + '1', {'N.TXT': b'Abone two\nthree\n'}, 'Complete!')
    a('edit/yes', N, 'OK XTT BACK 1', {'N.TXT': b'Aone two\nthree\n'})
    a('edit/no', N, 'OK XTT BACK 2', {})
    a('edit/cancel-stays', N, 'OK XTT BACK 3 FRAC BACK 1', {'N.TXT': b'Abone two\nthree\n'})
    a('edit/home-asks', N, 'OK XTT HOME 1', {'N.TXT': b'Aone two\nthree\n'})
    a('edit/home-cancel-stays', N, 'OK XTT HOME 3 FRAC BACK 1', {'N.TXT': b'Abone two\nthree\n'})
    a('edit/home-from-tools', N, 'OK XTT TOOLS HOME 1', {'N.TXT': b'Aone two\nthree\n'})
    a('edit/numbers', N, 'OK ALPHA 1 DOT 2 MUL XTT BACK 1', {'N.TXT': b'1.2*xone two\nthree\n'})
    a('edit/space-line', N, 'OK XTT DOT FRAC EXE BACK 1', {'N.TXT': b'A b\none two\nthree\n'})
    a('edit/del', N, 'OK RIGHT RIGHT DEL BACK 1', {'N.TXT': b'oe two\nthree\n'})
    a('edit/undo', N, 'OK XTT FRAC SHIFT BACK BACK 1', {'N.TXT': b'Aone two\nthree\n'})
    a('edit/undo-redo', N, 'OK XTT FRAC SHIFT BACK SHIFT OK BACK 1', {'N.TXT': b'Abone two\nthree\n'})
    a('edit/cut-paste', N, 'OK SHIFT 0 RIGHT RIGHT RIGHT RIGHT DEL SHIFT RIGHT SHIFT DOT BACK 1', {'N.TXT': b'twoone \nthree\n'})
    a('edit/copy-paste', N, 'OK SHIFT 0 RIGHT RIGHT RIGHT OK SHIFT DOT BACK 1', {'N.TXT': b'oneone two\nthree\n'})
    a('edit/sign', N, 'OK CATALOG RIGHT OK BACK 1', {'N.TXT': b',one two\nthree\n'})
    a('edit/pi-is-utf8', N, 'OK SHIFT 7 BACK 1', {'N.TXT': 'π'.encode() + N['N.TXT']})
    a('edit/pc-line-ends', {'N.TXT': b'a\r\nb\r\n'}, 'OK EXE XTT BACK 1', {'N.TXT': b'\r\nAa\r\nb\r\n'})
    a('edit/mixed-line-ends-kept', {'N.TXT': b'a\r\nb\nc'}, 'OK XTT BACK 1', {'N.TXT': b'Aa\r\nb\nc'})
    a('edit/mark-kept', {'N.TXT': b'\xef\xbb\xbfa'}, 'OK XTT BACK 1', {'N.TXT': b'\xef\xbb\xbfAa'})
    a('edit/other-letters-kept', {'N.TXT': 'é漢😀'.encode() + b'\xff\xfe'}, 'OK RIGHT RIGHT RIGHT XTT BACK 1',
      {'N.TXT': 'é漢😀'.encode() + b'a\xff\xfe'})
    a('edit/whole-letter-deleted', {'N.TXT': 'é漢😀x'.encode()}, 'OK RIGHT RIGHT RIGHT DEL DEL BACK 1', {'N.TXT': 'éx'.encode()})
    a('edit/not-saved-the-old-stays', N, 'OK XTT BACK 1', {}, 'Not saved', SIM_FILEFAIL='write:-36')
    a('edit/nothing-changed-nothing-written', N, 'OK DOWN BACK', {})
    full = b'x' * 65536
    a('edit/full', {'N.TXT': full}, 'OK XTT', {}, 'The text is full')
    a('edit/too-long', {'N.TXT': full + b'x'}, 'OK', {}, 'Too long to open here')
    a('edit/python', {'m.py': b'def f():\n  pass\n'}, 'OK XTT BACK 1', {'m.py': b'adef f():\n  pass\n'})
    a('edit/find-none', N, 'OK ' + T + '6 TAN MINUS 9 EXE', {}, 'Not found')
    a('edit/find', N, 'OK ' + T + '6 DIV SIN EXE XTT BACK 1', {'N.TXT': b'one two\nAthree\n'})
    return out


def drafts():
    """what is not saved when the calculator goes off is asked about, and the file is as it was till then"""
    s = Store({'N.TXT': b'text'})
    s.run('OK XTT FRAC SHIFT AC')
    d = os.path.join(s.d, 'CG100P.DFT')
    got = open(d, 'rb').read() if os.path.exists(d) else None
    case('draft/kept-at-off', got == b'CGD1\0N.TXT\0Abtext' and open(s.d + '/N.TXT', 'rb').read() == b'text', got)
    if got:
        s.run('')
        case('draft/asked', 'Text not saved' in s.log and os.path.exists(d), s.log[-200:])
        s.run('BACK')
        case('draft/back-keeps-it', os.path.exists(d))
        s.run('1 BACK 3 BACK 1')
        case('draft/open-and-save', open(s.d + '/N.TXT', 'rb').read() == b'Abtext' and not os.path.exists(d))
        open(d, 'wb').write(got)
        s.run('2')
        case('draft/discard', not os.path.exists(d) and open(s.d + '/N.TXT', 'rb').read() == b'Abtext')
        open(d, 'wb').write(got[:7])
        s.run('')
        case('draft/damaged-is-dropped', s.rc == 0 and not os.path.exists(d))
    s.end()


def cuts():
    """the power goes at the n-th write, delete or rename of a save, and Memory opens again: the old text or the new"""
    old, new = b'old text\n', b'Aold text\n'
    seen = set()
    for n in range(1, 8):
        s = Store({'N.TXT': old})
        s.run('OK XTT BACK 1', SIM_CUTAT=str(n), SIM_CUTIN='N.TXT')
        s.run('')
        t = s.tree()
        case('cut/%d' % n, list(t) == ['N.TXT'] and t['N.TXT'] in (old, new), t)
        seen.add(t.get('N.TXT'))
        s.end()
    case('cut/both-seen', seen == {old, new}, seen)
    src = b'z' * 5000
    for n in range(1, 8):
        s = Store({'N.TXT': src, 'DATA/': None})
        s.run('DOWN ' + MOVE + 'PGUP OK ' + PASTE, SIM_CUTAT=str(n), SIM_CUTIN='')
        t = s.tree()
        case('cut/move-%d' % n, src in (t.get('N.TXT'), t.get('DATA/N.TXT')), {k: v and len(v) for k, v in t.items()})
        s.end()


def fuzz(seed):
    """random keys, and the same done to a Python string; then the rows after the edits as after a fresh opening"""
    r = random.Random(seed)
    words = ['a', 'to', 'vector', 'π', 'é', '漢', 'incomprehensibilities', '...', '\n', '\n\n', 'x' * 70]
    text = ' '.join(r.choice(words) for _ in range(r.randrange(0, 160)))
    t, cur, keys, hist = list(text), 0, ['OK', 'VARIABLE', 'VARIABLE'], []
    letters = dict(XTT='a', FRAC='b', SIN='h', TAN='j', PLUS='x', DOT=' ', EXE='\n')
    letters['7'] = 'm'
    for _ in range(r.randrange(20, 90)):
        k = r.random()
        if k < .5:
            c = r.choice(list(letters))
            hist.append((t[:], cur))
            t.insert(cur, letters[c]); cur += 1; keys.append(c)
        elif k < .7:
            keys.append('DEL')
            if cur:
                hist.append((t[:], cur))
                cur -= 1; del t[cur]
        elif k < .8:
            n = r.randrange(1, 9)
            keys += ['RIGHT'] * n; cur = min(len(t), cur + n)
        elif k < .87:
            n = r.randrange(1, 9)
            keys += ['LEFT'] * n; cur = max(0, cur - n)
        elif k < .91:
            keys += ['TOOLS', '9']; cur = len(t)
        elif k < .94:
            keys += ['TOOLS', '8']; cur = 0
        elif k < .97 and hist:
            t, cur = hist.pop(); keys += ['SHIFT', 'BACK']
            hist = []               # (one step: where the cursor is after more is the editor's own)
            keys += ['TOOLS', '8']; cur = 0
        elif len(t) - cur > 3:
            hist.append((t[:], cur))
            keys += ['SHIFT', '0', 'RIGHT', 'RIGHT', 'RIGHT', 'DEL', 'SHIFT', 'DOT']; cur += 3
            hist = []
    s = Store({'N.TXT': text.encode()})
    s.run(' '.join(keys + ['TOOLS', '1', 'BACK', 'TOOLS', '9', 'VARIABLE', 'UP', 'UP', 'UP']))
    got = open(s.d + '/N.TXT', 'rb').read()
    a = s.frame
    ok = got == ''.join(t).encode() and s.rc == 0
    s.run('OK VARIABLE VARIABLE TOOLS 9 VARIABLE UP UP UP')
    same = a == s.frame
    s.end()
    return seed, ok, same, got, ''.join(t)


def as_casio():
    """names as short as Casio's: the list is Casio's own (the + off), pixel for pixel; a lit row, a folder, an empty one"""
    s = Store({'Formulae.txt': b'x' * 123, 'data.csv': b'1', 'Notes/B.TXT': b'2', 'Empty/': None})
    for name, keys in (('root', ''), ('lit', 'DOWN DOWN DOWN'), ('folder', 'DOWN OK'), ('empty', 'OK'), ('back', 'DOWN OK BACK')):
        a = s.run(keys).frame
        case('as-casio/' + name, a == s.run(keys, SIM_VANILLA='1').frame)
    s.end()


def held():
    """V200HOLD's rules here too: a held key stops at the end, a fresh press goes round, PAGE DOWN goes on while held"""
    s = Store({'F%02d.TXT' % i: b'x\n' * 300 for i in range(1, 31)})
    last = s.run('UP').frame
    case('held/list-down-stops', s.run('DOWN:9000').frame == last)
    case('held/list-page-goes-on', s.run('PGDOWN:9000').frame == last and s.run('PGDOWN').frame != last)
    case('held/list-round-again', s.run('DOWN:9000 DOWN').frame == s.run('').frame)
    end = s.run('OK SHIFT DOWN').frame
    one = s.run('OK PGDOWN').frame
    case('held/editor-page-goes-on', s.run('OK PGDOWN:15000').frame == end != one)
    s.end()


def main():
    todo = [(check, x, k) for x, k in explorer() + hidden() + protected() + editor()] + [(kept, (), {}), (names, (), {}), (drafts, (), {}), (cuts, (), {}), (as_casio, (), {}), (held, (), {}), (view, (), {})]
    if ONLY:
        todo = [t for t in todo if any(o in (t[1][0] if t[1] else t[0].__name__) for o in ONLY)]
    with ThreadPoolExecutor(6) as ex:
        for f in [ex.submit(f, *x, **k) for f, x, k in todo]:
            f.result()
        if not ONLY or 'fuzz' in ONLY:
            for seed, ok, same, got, want in ex.map(fuzz, range(60)):
                case('fuzz/%d/the-text' % seed, ok, '%r, not %r' % (got, want))
                case('fuzz/%d/the-rows' % seed, same)
    print('memfilestest: passed %d of %d' % (sum(results), len(results)))
    sys.exit(0 if all(results) else 1)


main()