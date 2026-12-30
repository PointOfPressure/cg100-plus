#!/usr/bin/env python3
"""EACT1: eActivity (src/eact.c, src/g4e.c) in the simulator: pages typed, saved and read back with
tools/g4e.py; strips keep the person's own work apart; the power going at every write; full storage;
damaged files; every theme and Full Screen draw. Run it after sim/build.sh, with CG100_OS set.
EACT_ASAN=<a sim built with -fsanitize=address,undefined>: the fuzz test too."""
import scratch
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
for v in ('SIM_VANILLA', 'SIM_RAD', 'SIM_LOWER', 'SIM_LINES'): os.environ.pop(v, None)      # (run.sh's: eActivity is the extras')
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
G4E = os.path.join(HERE, '..', 'tools', 'g4e.py')
KEYS = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
KEYS[' '] = 'DOT'
ok = bad = 0


def check(name, good, what=''):
    global ok, bad
    ok, bad = ok + good, bad + (not good)
    if not good:
        print('FAIL %s: %s' % (name, what))


def K(*a):
    """'~words' is typed with the letters lock on, the rest are keys"""
    out = []
    for s in a:
        out += [KEYS[c.upper()] for c in s[1:]] if s[:1] == '~' else s.split()
    return out


def run(st, *a, app='eact', sim=SIM, **env):
    r = subprocess.run([sim] + K(*a), env=dict(os.environ, SIM_STORE=st, SIM_APP=app, SIM_TEXTLOG='1', SIM_FILELOG='1', **env),
                       capture_output=True, timeout=100)
    check('exit', r.returncode == 0 or r.returncode == 9 and 'SIM_CUTAT' in env, '%s: %d %s' % (' '.join(a)[:80], r.returncode, r.stderr.decode('latin-1')[-600:] if r.returncode else ''))
    return r


def show(st, name):
    r = subprocess.run([sys.executable, G4E, 'show', os.path.join(st, 'EACT', name + '.G4E')], capture_output=True)
    return r.stdout.decode().split('\n')[:-1] if not r.returncode else ['ERR ' + r.stderr.decode()]


def new():
    return tempfile.mkdtemp(prefix='eact')


# EACT3: TOOLS and a number: 5 Calculate, 6 Graph (it asks for y1= at once: BACK), 8 Statistics, B Notes
GRAPH = 'TOOLS 6 BACK '
NOTES = 'TOOLS ALPHA FRAC '
PAGE = ('EXE', '~Test', 'EXE')


def t_text():
    st = new()
    run(st, *PAGE, '~Hello there', 'EXE', '~second line', 'UP SHIFT UP IDLE')
    check('text', show(st, 'TEST') == ['title: Test', 'Hello there', 'Second line'], show(st, 'TEST'))
    # EXE splits, DEL joins, a heading, a bullet, a colour
    run(st, 'EXE SHIFT UP RIGHT RIGHT RIGHT RIGHT RIGHT EXE IDLE')
    check('split', show(st, 'TEST')[1:4] == ['Hello', ' there', 'Second line'], show(st, 'TEST'))
    run(st, 'EXE SHIFT UP DOWN DEL IDLE')
    check('join', show(st, 'TEST')[1:] == ['Hello there', 'Second line'], show(st, 'TEST'))
    run(st, 'EXE SHIFT UP FORMAT DOWN EXE DOWN FORMAT DOWN DOWN EXE IDLE')
    check('styles', show(st, 'TEST')[1:] == ['# Hello there', '- Second line'], show(st, 'TEST'))
    # off and on again: SHIFT is dropped, the letters stay locked
    run(st, 'EXE SHIFT DOWN', '~a', 'SHIFT AC ON', '~b', 'IDLE')
    check('off', show(st, 'TEST')[-1] == '- Second lineab', show(st, 'TEST'))
    # a fraction takes the number before it only
    run(st, 'EXE SHIFT DOWN EXE', '~x is', 'DOT ALPHA 1 2 FRAC 5 RIGHT SQUARE IDLE')
    check('maths', show(st, 'TEST')[-1] == '- X is (12)/(5)^(2)', show(st, 'TEST'))
    shutil.rmtree(st)


def t_calc():
    st = new()
    run(st, *PAGE, 'NEXTTAB 2 PLUS 3 EXE ALPHA FORMAT MUL 4 EXE 1 FRAC 3 EXE IDLE')
    want = ['title: Test', '= 2+3', '    -> 5', '= Ans*4', '    -> 20', '= (1)/(3)', '    -> (1)/(3)', '= ']
    check('calc', show(st, 'TEST') == want, show(st, 'TEST'))
    # the first changed and EXE: all after it follow, down to a Stop
    run(st, 'EXE SHIFT UP RIGHT RIGHT RIGHT DEL 7 EXE IDLE')
    s = show(st, 'TEST')
    check('follow', '    -> 36' in s, s)
    # FORMAT after a reload works the line out again
    run(st, 'EXE SHIFT DOWN UP FORMAT IDLE')
    check('format', '    -> 0.3333333333' in show(st, 'TEST'), show(st, 'TEST'))
    # an error stays under its line and is not an answer
    run(st, 'EXE SHIFT DOWN 1 DIV 0 EXE IDLE')
    s = show(st, 'TEST')
    check('error', s[-2:] == ['= 1/0', '    (Math ERROR)'], s)
    # Stop: the line under it is not worked out
    st2 = new()
    run(st2, *PAGE, 'NEXTTAB 1 PLUS 1 EXE TOOLS 4 DOWN NEXTTAB 3 PLUS 3 SHIFT UP EXE IDLE')
    check('stop', show(st2, 'TEST') == ['title: Test', '= 1+1', '    -> 2', '---', '= 3+3'], show(st2, 'TEST'))
    # a value stored in a calculation is the shared A
    r = run(st2, 'EXE SHIFT DOWN DEL DEL DEL 9 XTT IDLE')
    shutil.rmtree(st); shutil.rmtree(st2)


def screen(r):
    """the last screen's text"""
    return r.stderr.decode('latin-1')


def t_strips():
    st = new()
    # the person's own work first
    run(st, '8 TIMES IDLE'.replace('TIMES ', ''), 'EXE IDLE', app='calc')
    run(st, '4 EXE 4 EXE IDLE', app='stat')
    run(st, 'XTT PLUS 9 EXE IDLE', app='gt')
    own = subprocess.run([SIM], env=dict(os.environ, SIM_STORE=st, SIM_APP='gt'), capture_output=True).stdout
    var = open(os.path.join(st, 'CG100P.VAR'), 'rb').read()
    run(st, *PAGE, 'TOOLS 5 EXE 6 MUL 7 EXE HOME DOWN', 'TOOLS 8 EXE 1 EXE 2 EXE 3 EXE HOME DOWN',
        GRAPH + 'EXE EXE XTT SQUARE EXE NEXTTAB EXE HOME DOWN IDLE')
    s = show(st, 'TEST')
    check('strips', [x.split(',')[0] for x in s[1:4]] == ['[Calculate: Calculate', '[Statistics: Statistics', '[Graph&Table: Graph&Table'], s)
    check('own', subprocess.run([SIM], env=dict(os.environ, SIM_STORE=st, SIM_APP='gt'), capture_output=True).stdout == own, 'the own y1 changed')
    now = open(os.path.join(st, 'CG100P.VAR'), 'rb').read()
    a, b = run(st, app='stat', SIM_MATHLOG='1'), run(st, 'EXE SHIFT UP DOWN EXE', SIM_MATHLOG='1')
    check('own lists', a.stdout != b.stdout, 'the strip shows the own lists')
    check('var', abs(len(now) - len(var)) < 64, 'CG100P.VAR grew: %d %d' % (len(var), len(now)))
    # power gone inside a strip (after a pause): its work is in the page, the own work is as it was
    run(st, 'EXE SHIFT UP DOWN EXE 5 EXE 5 EXE IDLE')
    s2 = show(st, 'TEST')
    check('pause in a strip', s2[2] != s[2], s2)
    check('own after', subprocess.run([SIM], env=dict(os.environ, SIM_STORE=st, SIM_APP='gt'), capture_output=True).stdout == own, 'own y1')
    # a strip opened twice shows the same
    x = run(st, 'EXE SHIFT DOWN UP EXE').stdout
    y = run(st, 'EXE SHIFT DOWN UP EXE HOME EXE').stdout
    check('again', x == y, 'a strip opened again is not the same')
    # Notes: a page in the page, HOME comes back
    run(st, 'EXE SHIFT DOWN', NOTES + 'EXE', '~inner words', 'HOME DOWN', '~outer', 'IDLE')
    s = show(st, 'TEST')
    check('notes', '    Inner words' in s and s[-1] == 'Outer', s)
    run(st, 'EXE SHIFT DOWN UP EXE EXE', '~more', 'IDLE')
    check('notes pause', '    More' in show(st, 'TEST') or '    more' in show(st, 'TEST'), show(st, 'TEST'))
    shutil.rmtree(st)


def t_lines():
    st = new()
    LINE = 'TOOLS NEXTTAB '            # (a text line: 1 Text Style, 2 Copy, 3 Cut, then Paste when there is one, Delete...)
    run(st, *PAGE, '~one', 'EXE', '~two', 'EXE', '~three', 'IDLE')
    run(st, 'EXE SHIFT UP', LINE + '3 SHIFT DOWN', LINE + '4 IDLE')          # cut, paste at the end
    check('cut', show(st, 'TEST')[1:] == ['Two', 'Three', 'One'], show(st, 'TEST'))
    run(st, 'EXE SHIFT UP', LINE + '5 IDLE')
    check('move', show(st, 'TEST')[1:] == ['Three', 'Two', 'One'], show(st, 'TEST'))
    run(st, 'EXE SHIFT UP', LINE + '7', '~note', 'EXE DOWN', LINE + '4 IDLE')
    check('memo, delete', show(st, 'TEST')[1:] == ['Three', '> Note', 'One'], show(st, 'TEST'))
    # the list: duplicate, rename, delete
    run(st, 'TOOLS DOWN DOWN DOWN EXE EXE')
    check('duplicate', sorted(os.listdir(st + '/EACT')) == ['TEST.G4E', 'TEST2.G4E'], os.listdir(st + '/EACT'))
    run(st, 'TOOLS DOWN DOWN EXE AC', '~zeta', 'EXE')
    check('rename', show(st, 'TEST')[0] == 'title: Zeta', show(st, 'TEST'))
    run(st, 'DEL EXE')
    check('delete', len(os.listdir(st + '/EACT')) == 1, os.listdir(st + '/EACT'))
    shutil.rmtree(st)


def t_cut():
    """the power goes at each write, delete or rename of a save: the page is the old one or the new one"""
    st = new()
    run(st, *PAGE, '~old words', 'IDLE')
    old, new_ = ['title: Test', 'Old words'], ['title: Test', 'Old words and new']
    seen = set()
    for n in range(1, 6):
        s2 = new()
        shutil.copytree(st, s2, dirs_exist_ok=True)
        run(s2, 'EXE', '~ and new', 'IDLE', SIM_CUTAT=str(n), SIM_CUTIN="EACT")
        r = run(s2, 'EXE')                              # the next start puts it right
        s = show(s2, 'TEST')
        check('cut %d' % n, s in (old, new_), s)
        check('cut %d files' % n, os.listdir(s2 + '/EACT') == ['TEST.G4E'], os.listdir(s2 + '/EACT'))
        seen.add(tuple(s))
        shutil.rmtree(s2)
    check('cut both', len(seen) == 2, seen)
    # full storage: the old page stays, it is said, and the page can still be left
    s2 = new()
    shutil.copytree(st, s2, dirs_exist_ok=True)
    r = run(s2, 'EXE', '~ and new', 'IDLE', SIM_ROOM='40')
    check('full said', b'Not saved' in r.stderr, '')
    check('full kept', show(s2, 'TEST') == old and os.listdir(s2 + '/EACT') == ['TEST.G4E'], show(s2, 'TEST'))
    r = run(s2, 'EXE', '~ and new', 'BACK EXE EXE', SIM_ROOM='40')
    check('full stay', b'Leave' in r.stderr, '')
    r = run(s2, 'EXE', '~ and new', 'BACK EXE DOWN EXE', SIM_ROOM='40')
    check('full left', show(s2, 'TEST') == old, show(s2, 'TEST'))
    shutil.rmtree(s2); shutil.rmtree(st)


def t_damage():
    st = new()
    run(st, *PAGE, '~first', 'EXE', '~second', 'EXE', '~third', 'IDLE')
    p = st + '/EACT/TEST.G4E'
    b = bytearray(open(p, 'rb').read())
    open(p, 'wb').write(b[:-12])                         # cut short
    r = run(st, 'EXE EXE IDLE')
    check('damaged said', b'damaged' in r.stderr, '')
    check('salvaged', show(st, 'TEST2')[1:3] == ['First', 'Second'], show(st, 'TEST2'))
    check('damaged kept', open(p, 'rb').read() == b[:-12], 'the damaged file was changed')
    for name, d in (('EMPTY', b''), ('JUNK', os.urandom(500)), ('NEWER', bytes(b[:5]) + b'\x09' + bytes(b[6:]))):
        open('%s/EACT/%s.G4E' % (st, name), 'wb').write(d)
    for i in range(6):
        run(st, 'UP ' + 'DOWN ' * i + 'EXE EXE BACK BACK')
    # a chunk of a later version is kept
    import struct, zlib
    body = bytes(b[32:]) + struct.pack('>BBHI', 77, 3, 0, 5) + b'hello\0\0\0'
    h = bytearray(b[:32])
    h[8:16] = struct.pack('>II', len(body), zlib.crc32(body))
    st2 = new()
    os.mkdir(st2 + '/EACT')
    open(st2 + '/EACT/TEST.G4E', 'wb').write(bytes(h) + body)
    run(st2, 'EXE SHIFT UP', '~x', 'IDLE')
    s = show(st2, 'TEST')
    check('unknown kept', s[-1] == '[unknown chunk 77, 5 bytes]' and s[1] == 'XFirst', s)
    shutil.rmtree(st); shutil.rmtree(st2)


def t_looks():
    st = new()
    run(st, 'XTT SQUARE EXE NEXTTAB EXE SHIFT EXP10 PAUSE=2500', app='gt')
    check('capture', os.path.exists(st + '/Capt/Capt01.bmp'), '')
    run(st, *PAGE, '~heading', 'FORMAT DOWN EXE EXE', '~words', 'EXE TOOLS 3 EXE DOWN', GRAPH + 'NEXTTAB 1 FRAC 2 EXE IDLE')
    s = show(st, 'TEST')
    check('picture', '[picture 384 x 216]' in s, s)
    log = os.path.join(st, 'theme.log')
    for th in ('dark', 'midnight', 'sepia', 'mono', 'femboy', '1', '2', '3', '4', '5', '6', '7', '8'):
        for full in ({}, {'SIM_FULL': '1'}):
            for keys in ('', 'EXE SHIFT UP', 'EXE SHIFT DOWN', 'EXE SHIFT DOWN UP', 'EXE TOOLS', 'EXE TOOLS NEXTTAB', 'EXE SHIFT UP CATALOG', 'EXE SHIFT DOWN UP UP'):
                run(st, keys, SIM_THEME=th, SIM_THEMECHECK='1', SIM_THEMELOG=log, **full) if th.isdigit() or not full else None
    t = open(log).read() if os.path.exists(log) else ''
    check('themes', not t, t[:800])
    shutil.rmtree(st)


def t_files():
    """pictures from the My files folder (PNG, JPEG, BMP as a computer saves them), big ones made to fit the screen;
    a broken one is said and adds nothing"""
    import numpy as np
    from PIL import Image
    y, x = np.mgrid[0:300, 0:800]
    im = Image.fromarray(np.stack([x * 255 // 799, y * 255 // 299, (x // 50 + y // 50) % 2 * 255], 2).astype(np.uint8))
    for name, size in (('a.png', '384 x 144'), ('b.jpg', '384 x 144'), ('c.bmp', '384 x 144'), ('small.png', '40 x 30')):
        st = new()
        os.mkdir(st + '/My files')
        (im.resize((40, 30)) if name == 'small.png' else im).save(st + '/My files/' + name)
        run(st, *PAGE, 'TOOLS 3 EXE IDLE')
        s = show(st, 'TEST')
        w = int(s[1].split()[1]) if len(s) > 1 and s[1].startswith('[picture') else 0
        check('file ' + name, w == (40 if name == 'small.png' else 396) or '[picture %s]' % size in s, s)
        shutil.rmtree(st)
    st = new()
    os.mkdir(st + '/My files')
    open(st + '/My files/bad.png', 'wb').write(b'\x89PNG\r\n\x1a\n' + b'\0' * 60)
    t = run(st, *PAGE, 'TOOLS 3 EXE IDLE').stderr.decode('latin-1')
    check('bad file', "Can't use this picture" in t and not any('picture' in x for x in show(st, 'TEST')), t[-300:])
    shutil.rmtree(st)


def t_undo():
    """SHIFT BACK and SHIFT OK in the page's lines: a run of letters is one step, a fraction another"""
    st = new()
    run(st, *PAGE, '~words', 'SHIFT BACK IDLE')
    check('undo text', not any('ords' in x for x in show(st, 'TEST')), show(st, 'TEST'))
    run(st, 'EXE SHIFT DOWN', '~more', 'SHIFT BACK SHIFT OK IDLE')
    check('redo text', 'More' in show(st, 'TEST'), show(st, 'TEST'))
    run(st, 'EXE SHIFT DOWN', 'ALPHA ALPHA 1 2 FRAC 5 SHIFT BACK SHIFT BACK IDLE')
    check('undo fraction', '(' not in show(st, 'TEST')[-1], show(st, 'TEST'))
    shutil.rmtree(st)


def t_apart():
    """HOME in a strip is the page's again, from inside a menu too; Undo in a strip does not reach another strip"""
    st = new()
    run(st, *PAGE, 'TOOLS 8 EXE 1 EXE 2 EXE TOOLS HOME DOWN', '~after', 'IDLE')
    s = show(st, 'TEST')
    check('home', s[1].startswith('[Statistics') and s[-1] == 'After', s)
    run(st, 'EXE SHIFT DOWN EXE', 'TOOLS 8 EXE SHIFT BACK SHIFT BACK HOME IDLE')
    s2 = show(st, 'TEST')
    check('undo', s2[1] == s[1] and s2[-1].split(',')[1:] != s[1].split(',')[1:], s2)
    shutil.rmtree(st)


def t_addin():
    """EACT2: HOME's cell opens EACT.g3a (the sim runs the loader's part), HOME comes back with it lit; off in it
    comes back into it once; without the file there is no cell, and HOME's search still opens My Files"""
    st = new()
    run(st, 'HOME', app='os')                       # (the welcome tour's own first start)
    t = run(st, 'ALPHA 9', app='os').stderr.decode('latin-1')
    check('no cell', 'eActivity' not in t and 'New Page' not in t and 'My Files' not in t, t[-300:])
    for n in ('AAA.g3a', 'EACT.g3a', 'ZZZ.g3a'):
        open(os.path.join(st, n), 'wb').write(n[:3].encode() * 11000)
    t = run(st, 'ALPHA 9', *PAGE, '~hi', 'EXE HOME', app='os').stderr.decode('latin-1')
    check('opened', show(st, 'TEST')[:2] == ['title: Test', 'Hi'] and 'not in storage' not in t, t[-300:])
    a = run(st, 'ALPHA 9 HOME', app='os').stdout
    b = run(st, '', app='os').stdout                # (a new start: what eActivity left in the file)
    check('back lit', a == b, 'HOME after eActivity is not the next start\'s')
    c = run(st, 'RIGHT SHIFT AC IDLE', app='os').stdout          # (V200SNAP: a pause alone does not write it)
    d = run(st, '', app='os').stdout
    check('once', d != a and d != c, 'the cell is lit again a start later')
    run(st, 'ALPHA 9 SHIFT AC', app='os')
    t = run(st, '', app='os').stderr.decode('latin-1')
    check('resume', 'New Page' in t, t[-300:])
    os.remove(os.path.join(st, 'EACT.g3a'))
    run(st, 'HOME', app='os')
    t = run(st, 'ALPHA 9', app='os').stderr.decode('latin-1')
    check('gone', 'eActivity' not in t and 'New Page' not in t, t[-300:])
    t = run(st, 'CATALOG 7 MINUS OK', app='os').stderr.decode('latin-1')
    check('my files', 'My Files' in t, t[-300:])
    shutil.rmtree(st)


def t_fuzz():
    asan = os.environ.get('EACT_ASAN')
    if not asan:
        return
    st = new()
    run(st, 'XTT EXE NEXTTAB EXE SHIFT EXP10 PAUSE=2500', app='gt')
    run(st, *PAGE, '~words', 'EXE ALPHA 1 FRAC 2 RIGHT EXE TOOLS 3 EXE DOWN', GRAPH + 'EXE EXE XTT EXE HOME DOWN',
        NOTES + 'EXE', '~in', 'HOME DOWN NEXTTAB 1 FRAC 2 EXE CATALOG EXE EXE IDLE')
    r = subprocess.run([asan, '--g4e-fuzz', '7', '4000', st + '/EACT/TEST.G4E'], capture_output=True, env=dict(os.environ, ASAN_OPTIONS='detect_leaks=0'))
    check('fuzz', r.returncode == 0 and not r.stderr, (r.stdout + r.stderr).decode('latin-1')[-900:])
    shutil.rmtree(st)


def t_lang():
    """System > Language: CG100+'s words in French, what the person typed never (a title, a line, a memo or a strip called as
    one of CASIO's own words: Tools is Outils, Line is Ligne)"""
    words = b'Langdata.l0' in open(os.environ['CG100_OS'], 'rb').read()     # (the stand-in for CASIO's OS has no other language)
    st = new()
    def texts(*a, **env):
        t = run(st, *a, SIM_LANG='fr', **env).stderr.decode('latin-1').split('\nKEY ')[-1]
        return [l.split(' ', 3)[3] for l in t.split('\n') if l.startswith('TEXT ')]
    run(st, 'EXE', '~Tools', 'EXE', '~Line', 'EXE', 'TOOLS 5 EXE HOME', 'TOOLS NEXTTAB 2' + ' DEL' * 9, '~Line', 'EXE IDLE', SIM_LANG='fr')
    check('lang: saved', show(st, 'TOOLS')[:2] == ['title: Tools', 'Line'], show(st, 'TOOLS'))
    check('lang: the strip is saved', '[Calculate: Line' in '\n'.join(show(st, 'TOOLS')), show(st, 'TOOLS'))
    t = texts('')
    check('lang: a title in the list', 'Tools' in t and 'Outils' not in t, t)
    t = texts('EXE SHIFT UP')
    check('lang: title, line and strip on the page', 'Tools' in t and 'Outils' not in t and t.count('Line') >= 2 and 'Ligne' not in t and ('Ajouter' in t or not words), t)
    t = texts('EXE SHIFT UP TOOLS')
    check('lang: the menu over it is in French', (('Ajouter' in t and 'Ligne' in t) or not words) and 'Tools' in t, t)
    t = texts('TOOLS DOWN DOWN EXE')
    check('lang: the title being changed', 'Tools' in t and 'Outils' not in t, t)
    for l, w in (('fr', 'Nouveau'), ('nl', 'Nieuw')):       # (the card is narrow: the short word, not the long one cut off)
        t = run(st, 'BACK', SIM_LANG=l).stderr.decode('latin-1').split('\nKEY ')[0]
        check('lang: New Page card, ' + l, (w in t and 'New Page' not in t) or not words, t)
    run(st, 'EXE SHIFT UP TOOLS NEXTTAB 7', '~Line', 'EXE IDLE', SIM_LANG='fr')
    check('lang: the memo is saved', any(l.startswith('  > Line') or l == '> Line' or l.strip() == '> Line' for l in show(st, 'TOOLS')), show(st, 'TOOLS'))
    a, b = texts('EXE SHIFT UP'), texts('EXE SHIFT UP TOOLS NEXTTAB NEXTTAB 3')
    check('lang: the list of memos', b.count('Line') > a.count('Line') and 'Ligne' not in b, b)
    shutil.rmtree(st)


def t_cards():
    """EACT3: what is in a strip is on its card, read from the page's own data; its keys change the page, never the person's own work"""
    st = new()
    run(st, 'XTT PLUS 9 EXE IDLE', app='gt')
    run(st, '4 EXE 4 EXE IDLE', app='stat')
    own = [subprocess.run([SIM], env=dict(os.environ, SIM_STORE=st, SIM_APP=a), capture_output=True).stdout for a in ('gt', 'stat')]
    def last(*a, **env):
        r = run(st, *a, **env)
        return r, [l.split(' ', 3)[3] for l in r.stderr.decode('latin-1').split('\nKEY ')[-1].split('\n') if l.startswith('TEXT ')]
    # a graph typed on the page, traced: y = x^2 at the first places right of 0
    run(st, *PAGE, 'TOOLS 6 XTT SQUARE EXE IDLE')
    check('graph saved', show(st, 'TEST')[1].startswith('[Graph&Table'), show(st, 'TEST'))
    plain, t = last('EXE')
    r, t = last('EXE RIGHT RIGHT RIGHT')
    m = [x for x in t if x.startswith('\\x90=')]       # (the letter x)
    check('trace', len(m) > 0 and abs(float(m[0].split()[0].split('=')[1]) ** 2 - float(m[0].split()[1].split('=')[1])) < 1e-6, t)
    check('trace drawn', r.stdout != plain.stdout, '')
    # its table; the choice is in the file
    run(st, 'EXE NEXTTAB IDLE')
    r, t = last('EXE')
    check('table kept', 'y1' in t and '9' in t, t)
    # FORMAT: another formula; + and - and back: the same picture
    run(st, 'EXE NEXTTAB FORMAT AC 3 XTT EXE IDLE')
    a, b, c = last('EXE')[0].stdout, last('EXE PLUS')[0].stdout, last('EXE PLUS MINUS')[0].stdout
    check('y= changed', a != plain.stdout, '')
    check('zoom', b != a and c == a, 'zoom in and out is not the same window')
    # lists: a card of the lists, then a bar graph of them traced
    st2 = st
    run(st, 'EXE TOOLS 8 EXE 3 EXE 7 EXE 5 EXE HOME IDLE')
    r, t = last('EXE')
    check('lists', 'List1' in t and '7' in t, t)
    r, t = last('EXE FORMAT 1 RIGHT RIGHT')
    check('bar', any('= 7' in x or '=7' in x for x in t), t)
    now = [subprocess.run([SIM], env=dict(os.environ, SIM_STORE=st, SIM_APP=a), capture_output=True).stdout for a in ('gt', 'stat')]
    check('own work', now == own, 'the own graph or lists changed')
    # the list's numbers: 1 New Page, 2 this page; a letter key looks for a title
    r, t = last('2')
    check('number opens', 'Test' in t and 'New Page' not in t, t)
    r, t = last('ALPHA 1')
    check('letter finds', 'Search' in t, t)
    # recursion: its terms, un+1 = 2 un + 1 from 0
    st = new()
    run(st, *PAGE, 'TOOLS 0 EXE EXE 2 MUL CATALOG 1 2 PLUS 1 EXE NEXTTAB HOME IDLE')
    r, t = last('EXE')
    check('terms', all(x in t for x in ('0', '1', '3', '7')), t)
    shutil.rmtree(st); shutil.rmtree(st2)


def t_stop():
    """AC (SIM_STOPAT: at the n-th look) stops a graph card, a calculation or a big picture; the page stays, with nothing half done on it"""
    def last(r): return [l.split(' ', 3)[3] for l in r.stderr.decode('latin-1').split('\nKEY ')[-1].split('\n') if l.startswith('TEXT ')]
    st = new()
    run(st, *PAGE, 'TOOLS 6 XTT SQUARE EXE IDLE')
    whole = run(st, 'EXE')
    for at in ('1', '100', '380:1', '5:1:off'):
        r = run(st, 'EXE', SIM_STOPAT=at)
        t = last(r)
        check('card stopped at ' + at, 'Break' in t and 'Trace' not in t and t[-1] == 'Test' and r.stdout != whole.stdout, t[-8:])
        # the page takes keys as before, and its graph is there the next time
        run(st, 'EXE DOWN', '~abc', 'IDLE', SIM_STOPAT=at)
        s = show(st, 'TEST')
        check('typed after it', s[1].startswith('[Graph&Table') and s[-1].lower() == 'abc', s)
        run(st, 'EXE DOWN DEL DEL DEL DEL IDLE')
    check('whole again', 'Trace' in last(run(st, 'EXE')), '')
    # a calculation: Break under it, no answer, those after it not worked out; EXE again: the answer
    st2 = new()
    run(st2, *PAGE, 'NEXTTAB 2 PLUS 3 EXE IDLE', SIM_STOPAT='1')
    s = show(st2, 'TEST')
    check('calculation', s[:3] == ['title: Test', '= 2+3', '    (Break)'], s)
    run(st2, 'EXE SHIFT UP EXE IDLE')
    s = show(st2, 'TEST')
    check('calculation again', s[:3] == ['title: Test', '= 2+3', '    -> 5'], s)
    # a big picture: none added, nothing said
    from PIL import Image
    st3 = new()
    os.mkdir(st3 + '/My files')
    Image.effect_noise((800, 600), 60).convert('RGB').save(st3 + '/My files/b.jpg')
    for at, there in (('1', False), ('8', False), ('100000', True)):
        r = run(st3, *PAGE, 'TOOLS 3 EXE IDLE', SIM_STOPAT=at)
        f = sorted(os.listdir(st3 + '/EACT'))
        s = show(st3, f[-1][:-4])
        check('picture stopped at ' + at, any('[picture' in x for x in s) == there and "Can't use" not in screen(r), s)
        shutil.rmtree(st3 + '/EACT')
    for d in (st, st2, st3): shutil.rmtree(d)


tests = [t_cards, t_stop, t_lang, t_text, t_calc, t_strips, t_lines, t_cut, t_damage, t_looks, t_files, t_undo, t_apart, t_addin, t_fuzz]
pick = [t for t in tests if not sys.argv[1:] or t.__name__[2:] in sys.argv[1:]]
with ThreadPoolExecutor(4) as ex:
    for f in [ex.submit(t) for t in pick]:
        f.result()
print('eacttest: passed %d of %d' % (ok, ok + bad))
sys.exit(bad > 0)
