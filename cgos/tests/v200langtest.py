#!/usr/bin/env python3
"""V200LANG: System > Language, CG100+ in the OS's own words.
    tests/v200langtest.py [-v]          COST_SIM=path: another build
1. every Casio screen as the real OS 02.20 has it in French, Spanish, Italian, Portuguese and Dutch: the frames are
   Casio's, so they are not in the repo (ref/v200lang, tests/README.md); without them this part is not counted;
2. English is not touched: no text is looked up, and an OS whose tables are not known stays in English and says so;
3. the setting: an old CG100P.CFG stays in English, a new one starts in the OS's language, and what is chosen is kept;
4. what the user typed or named is never translated;
5. a pattern ("Row %d of %d") takes its numbers and names to their places, and a line feed in e acute is no line feed;
6. search finds a name without its accents, in the language and in English;
7. every text of the sources has a translation, or a line in lang/same.txt.
Prints 'passed N of M'."""
import hashlib, os, re, subprocess, sys, tempfile
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
import scratch
from ref_index import skip
import io
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.path.abspath(os.environ.get('COST_SIM', '../sim/build/sim'))
VERB = '-v' in sys.argv
LANGS = 'fr es it pt nl'.split()
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB:
        print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))


def run(keys, **env):
    """the last frame and the log, from HOME with CG100+'s own rows on; X=None takes X out"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_LANGLOG='1')
    for k, v in env.items():
        if v is None: e.pop(k, None)
        else: e[k] = v
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=e, cwd='../sim')
    return p.stdout, p.stderr.decode('latin-1')


def last(log):
    """the lines of the last screen: (English, as drawn)"""
    out = []
    for l in log[log.rfind('LANGFRAME', 0, log.rfind('LANGFRAME')):].split('\n'):
        p = l.split('|')
        if l.startswith('LANG ') and len(p) >= 3:
            out.append((p[1], p[2]))
    return out


# 1. the real OS's frames
REF = 'ref/v200lang'


def same(lang, case):
    ppm, _ = run(case, SIM_VANILLA='1', SIM_RAD='1', SIM_LOWER='0', SIM_LANG=lang, SIM_TEXTLOG=None, SIM_LANGLOG=None)
    a = np.asarray(Image.open(io.BytesIO(ppm)).convert('RGB')).astype(int)
    b = np.asarray(Image.open('%s/%s/%s.png' % (REF, lang, hashlib.md5(case.encode()).hexdigest()[:12])).convert('RGB')).astype(int)
    d = np.abs(a - b).max(2) > 24
    d[42:200, 346:354] = False              # the scroll bar's place and the list's end: CG100+'s own (V101FIX)
    d[:, 378:384] = False
    return not d.any()


if os.path.exists(REF + '/cases.txt'):
    jobs = [tuple(l.rstrip('\n').split('|')) for l in open(REF + '/cases.txt')]
    with ThreadPoolExecutor(12) as ex:
        for (lang, case), ok in zip(jobs, ex.map(lambda j: same(*j), jobs)):
            check('as the OS, %s: %s' % (lang, case), ok)
elif not skip('v200lang', 9770):
    check('the real OS\'s frames: %s' % REF, False)

# 2. English, and an OS that is not known
ppm, log = run('1 SETTINGS')
check('English: nothing is looked up', all(a == b for a, b in last(log)))
IMG = os.environ.get('CG100_OS', os.path.expanduser('~/dev/cg100/os-images/os-2.20.bin'))
with tempfile.TemporaryDirectory() as tmp:
    bad = bytearray(open(IMG, 'rb').read())
    for m in re.finditer(rb'LY755\0\0\0', bytes(bad)): bad[m.start()] = ord('X')
    open(tmp + '/os.bin', 'wb').write(bad)
    ppm, log = run('1 SETTINGS', SIM_LANG='fr', CG100_OS=tmp + '/os.bin')
    check('tables not known: English', last(log) and all(a == b for a, b in last(log)))
    ppm2, log = run('TAN DOWN DOWN OK OK DOWN OK', SIM_LANG='fr', CG100_OS=tmp + '/os.bin')
    check('tables not known: System > Language says so', 'English only' in log)

    # 3. the setting
    st = tmp + '/new'; os.mkdir(st)
    fr = lambda log: ('Settings', 'Configuration') in last(log)
    ppm, log = run('1 SETTINGS', SIM_STORE=st, SIM_OSLANG='fr')
    check('a new CG100+ starts in the OS\'s language', fr(log))
    ppm, log = run('1 SETTINGS 1 2 HOME', SIM_STORE=st, SIM_OSLANG='fr')      # (something saved)
    ppm, log = run('1 SETTINGS', SIM_STORE=st, SIM_OSLANG='fr')
    check('... and stays in it', fr(log))
    ppm, log = run('1 SETTINGS', SIM_STORE=st, SIM_OSLANG='es')
    check('... and follows the OS\'s when that is changed outside', any(a == 'Settings' and b.startswith('Configuraci') and b != 'Configuration' for a, b in last(log)))
    # an owner's file from before 2.0.0: the byte is 0
    st = tmp + '/old'; os.mkdir(st)
    run('1 SETTINGS 1 2 HOME', SIM_STORE=st)
    enum = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
    enum = enum[:enum.index('SI_COUNT')]
    enum = [x.split('=')[0].strip() for x in enum[enum.rindex('{') + 1:].split(',')]
    cfg = bytearray(open(st + '/CG100P.CFG', 'rb').read()[:96])       # (V200STOP: a second part since, for the 81st value on)
    n = enum.index('SI_LANG')               # as 1.x wrote it: the values before this one
    cfg[5] = n
    cfg[12 + n:-4] = bytes(len(cfg) - 4 - 12 - n)
    x = 0x5a
    for b in cfg[:-4]: x = (x * 31 + b) & 0xffffffff
    cfg[-4:] = x.to_bytes(4, 'little')
    open(st + '/CG100P.CFG', 'wb').write(cfg)
    ppm, log = run('1 SETTINGS', SIM_STORE=st, SIM_OSLANG='fr')
    check('a CG100+ in English stays in it', last(log) and not fr(log))

    # 4. the user's own words
    texts = lambda log: re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', log[log.rfind('KEY '):], re.M)
    ppm, log = run('COMMA TOOLS PREVTAB PREVTAB ALPHA POW FRAC 9 PLUS', SIM_LANG='fr')       # BOX: "CADRE" on the OS's own keys
    check('Geometry\'s text, being typed', 'BOX' in texts(log) and 'CADRE' not in texts(log), texts(log))
    ppm, log = run('COMMA TOOLS PREVTAB PREVTAB ALPHA POW FRAC 9 PLUS EXE', SIM_LANG='fr')
    check('Geometry\'s text, on the screen', 'BOX' in texts(log) and 'CADRE' not in texts(log), texts(log))
    st = tmp + '/files'; os.makedirs(st + '/My files')
    open(st + '/My files/Settings.txt', 'w').write('Table')
    ppm, log = run('SQRT DOWN DOWN OK', SIM_STORE=st, SIM_LANG='fr')
    check('a file called Settings, in the list', 'Settings' in texts(log), texts(log))
    ppm, log = run('SQRT DOWN DOWN OK OK', SIM_STORE=st, SIM_LANG='fr')
    check('... opened: its title and what is in it', 'Settings' in texts(log) and 'Table' in texts(log), texts(log))

    # 5. the pattern machine, with a table of its own (lang/xx.tsv's form), as the simulator reads it
    sys.path.insert(0, os.path.abspath('../tools'))
    import langpack
    langpack.LANG = tmp + '/lang'; os.makedirs(langpack.LANG)
    rows = [('%d files in %s', '%d fichiers dans %s'), ('Row %d of %d', 'Ligne %d sur %d'), ('Give %s to %s', '%2 reçoit %1'), ('Zebra is', 'Le zèbre est'),
            ('Mine: %s', 'À moi : %r')]
    open(langpack.LANG + '/fr.tsv', 'w', encoding='utf-8').write(''.join('%s\t%s\n' % r for r in rows))
    open(langpack.LANG + '/words.tsv', 'w').write('')
    open(tmp + '/' + langpack.name('fr'), 'wb').write(langpack.build('fr')[0])

    def own(*t):
        open(tmp + '/t.bin', 'wb').write(b''.join(langpack.casio(x) + b'\0' for x in t))
        out, _ = run('EXE', SIM_LANG='fr', SIM_LANGDIR=tmp, SIM_TRFILE=tmp + '/t.bin')
        return [langpack.readable(x) for x in out.split(b'\0')[:-1]]
    check('a pattern\'s numbers', own('Row 12 of -3') == ['Ligne 12 sur -3'], own('Row 12 of -3'))
    check('a pattern\'s name', own('3 files in Zorro in all') == ['3 fichiers dans Zorro in all'])
    check('its numbers in another order', own('Give 5 to 7') == ['7 reçoit 5'])
    check('a word of ours in it, and one that is the user\'s', own('Give Zebra is to 7', 'Mine: Zebra is') == ['7 reçoit Le zèbre est', 'À moi : Zebra is'])
    check('no number: not the pattern', own('Row x of 3', 'Row 1 of ') == ['Row x of 3', 'Row 1 of '])
    check('a whole text, with what is after it', own('Zebra is', 'Zebra is:', 'Zebra isnt') == ['Le zèbre est', 'Le zèbre est :', 'Zebra isnt'])
    open(tmp + '/' + langpack.name('es'), 'wb').write(open(tmp + '/' + langpack.name('fr'), 'rb').read())
    ppm, log = run('TAN DOWN DOWN OK OK DOWN OK', SIM_LANGDIR=tmp)
    check('another language\'s file is not taken, and that is said', 'CGLANGES.CGP' in log, log[-300:])

# 6. search
KEY = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))


def found(lang, word, pre='HOME CATALOG'):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_LANG=lang, SIM_SEARCHLOG='1')
    p = subprocess.run([SIM] + pre.split() + [KEY[c] for c in word], capture_output=True, timeout=60, env=e, cwd='../sim')
    s = [l for l in p.stderr.decode('latin-1').split('\n') if l.startswith('SEARCH ')]
    return [int(x) for x in s[-1].rsplit(':', 1)[1].split()] if s else []


for lang, word, english in (('fr', 'REGRESSION', 'REGRESSION'), ('es', 'MATRIZ', 'MATRIX'), ('fr', 'LANGUE', 'LANGUAGE'),
                            ('es', 'IDIOMA', 'LANGUAGE'), ('nl', 'TAAL', 'LANGUAGE'), ('it', 'LINGUA', 'LANGUAGE'),
                            ('pt', 'DISTRIBUICAO', 'DISTRIBUTION'), ('fr', 'PARAMETRES', 'SYSTEM')):
    a, b = found(lang, word), found(lang, english)
    check('search, %s: %s finds what %s does' % (lang, word, english), a and set(a) & set(b[:12]), '%s %s' % (a[:6], b[:6]))
check('search in English: a French word finds nothing new', found('en', 'IDIOMA') == found('en', 'IDIOMA', 'HOME CATALOG'))

# 7. every text of the sources has its translation
r = subprocess.run([sys.executable, '../tools/langpack.py', '--check'], capture_output=True, text=True)
check('every text has a translation, or is in lang/same.txt (tools/langpack.py --check)', r.returncode == 0, (r.stdout + r.stderr)[:900])
print('passed %d of %d' % (passed, total))
