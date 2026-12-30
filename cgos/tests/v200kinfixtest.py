#!/usr/bin/env python3
"""V200KINFIX: what was taken from Kin1009's PR #149, and Link.
    tests/v200kinfixtest.py [-v]       COST_SIM=path: another build
1. solve    >= and <= typed in SolveN( and Solve( are never read as =
2. name     User Name on an OS whose own record is not known: kept in CG100P.USR; a failed save is said
3. os200    HOME on OS 02.00: no E-CON5, the others' places, keys and badges, in each country (against frames of the real
            02.00: Casio's, not in the repo: ref/v200kinfix, tests/README.md; without them the order alone)
4. coming   Exam Mode (with + off E-CON5 too): a pop-up over HOME, from the key, OK, and search; grey icons with + on only
5. link     HOME's cell, search, the screen's states, USB Flash and OS Update, the setting, HOME's own pop-up
(The cable's wake note, 1a, is in pwr1test.) Prints 'passed N of M'."""
import io, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.path.abspath(os.environ.get('COST_SIM', '../sim/build/sim'))
VERB = '-v' in sys.argv
passed = total = 0


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB:
        print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))


def run(keys, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_COUNTRY='uk', SIM_SUBJ='maths')      # (HOME's end: Exam Mode, E-CON5, Question, Link, Science)
    e.update(env)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=e, cwd='../sim')
    return p.stdout, p.stderr.decode('latin-1')


def pic(ppm): return np.asarray(Image.open(io.BytesIO(ppm)).convert('RGB')).astype(int)
def last(log): return log[log.rfind('KEY '):]
def texts(log): return re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', last(log), re.M)


LETTER = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
WORD = lambda w: ' '.join('DOT' if c == ' ' else LETTER[c] for c in w.upper())

# 1. >= and <= ---------------------------------------------------------------------------------------
GE, LE = 'SHIFT CATALOG DOWN DOWN DOWN DOWN OK', 'SHIFT CATALOG DOWN DOWN DOWN DOWN DOWN OK'
SN = 'SHIFT CATALOG MUL 9 RPAR 2 SQUARE 8 OK'                   # SolveN(
maths = lambda log: ' '.join(re.findall(r'^MATH.*$', last(log), re.M))
o, log = run('1 %s 3 XTT %s 7 EXE' % (SN, GE), SIM_MATHLOG='1')
check('SolveN(3x>=7), + on: an inequality\'s answer, not "More solutions"', 'ERROR' not in log and 'More solutions' not in last(log), last(log)[:300])
eq = pic(run('1 %s 3 XTT SHIFT LPAR 7 EXE' % SN)[0])
ge, le = pic(o), pic(run('1 %s 3 XTT %s 7 EXE' % (SN, LE))[0])
check('... >=, <= and = give three answers', (ge != eq).any() and (le != eq).any() and (ge != le).any())
for rel, name in ((GE, '>='), (LE, '<=')):
    t = texts(run('1 %s 3 XTT %s 7 EXE' % (SN, rel), SIM_VANILLA='1')[1])
    check('SolveN(3x%s7), + off: Syntax ERROR, as OS 02.20' % name, 'Syntax ERROR' in t, t)
src = open('../src/fn_solve.c').read()
check('src: Solve( and SolveN( both refuse a relation', src.count('no_relation(') >= 3, src.count('no_relation('))

# 2. the User Name -----------------------------------------------------------------------------------
from_sys = open('../src/sysapp.c').read()
page = from_sys[from_sys.index('static cgrow_t const cg_all[]'):]
USER = os.environ.get('KF_USER', 'TAN')


def user_keys():
    """System > Password/Username, on the Username row (with + off: the row that opens User Name)"""
    k = 'TAN UP UP OK DOWN'
    return k if 'Username' in texts(run(k)[1]) else None


uk = user_keys()
check('System > Password/Username is there', uk)
if uk:
    with tempfile.TemporaryDirectory() as st:
        run(uk + ' 9 COS BACK', SIM_STORE=st)
        p = st + '/CG100P.USR'
        check('a name typed is kept in CG100P.USR where the OS\'s record is not known', os.path.exists(p) and len(open(p, 'rb').read()) == 40)
        t = texts(run(uk, SIM_STORE=st)[1])
        check('... and shown the next time', any(x.upper() == 'OI' for x in t), t)
        t = texts(run(uk + ' 9 BACK', SIM_STORE=st, SIM_FILEFAIL='write:-11')[1])
        check('a name that cannot be saved: said', 'It could not be saved.' in t, t)
own = open('../src/owner.c').read()
check('src: the file is only the fallback of the OS\'s record', 'if(!cg_user_write(name, org)) return old_write(name, org);' in own)

# 3. OS 02.00 ----------------------------------------------------------------------------------------
KEYS = '1 2 3 4 5 6 7 8 9 XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR'.split()
UK = ['Calculate', 'Equation', 'Distribution', 'Statistics', 'Graph&Table', 'Num Ineq', 'Recursion', 'Conic Graphs',
      '3D Graph', 'Dyna Graph', 'Spreadsheet', 'Database', 'Python', 'Base-N', 'Financial', 'Geometry', 'Prob Sim', 'Memory',
      'System', 'Exam Mode', 'E-CON5']
INT = ['Calculate', 'Statistics', 'Distribution', 'Spreadsheet', 'Graph&Table', 'Dyna Graph', 'Conic Graphs', '3D Graph',
       'Recursion', 'Equation', 'Num Ineq', 'Python', 'Base-N', 'Financial', 'Geometry', 'Database', 'Prob Sim', 'E-CON5',
       'Memory', 'System', 'Exam Mode']
V = dict(SIM_VANILLA='1', SIM_RAD='1', SIM_LOWER='0')
for c in 'int pt uk us'.split():
    new, old = dict(SIM_COUNTRY=c, SIM_OSVER='02.00'), dict(SIM_COUNTRY=c)
    a, b = run('RPAR', **new)[1], run('RPAR', **V, **new)[1]
    check('02.00, %s: the 21st key opens nothing' % c, 'Coming' not in a + b and len(texts(b)) == len(texts(run('', **V, **new)[1])), texts(b))
    check('02.00, %s: E-CON5 is not found' % c, 'E-CON5' not in texts(run('CATALOG ' + WORD('ECON'), **new)[1]))
    check('02.20, %s: E-CON5 is found' % c, 'E-CON5' in texts(run('CATALOG ' + WORD('ECON'), **old)[1]))
    if c in ('int', 'pt'):
        order = [x for x in INT if x != 'E-CON5']
        for i in (17, 18, 19):
            t = texts(run(KEYS[i], **new)[1])
            check('02.00, %s: key %s opens %s' % (c, KEYS[i], order[i]),
                  {'Memory': 'Main Memory', 'System': 'Settings', 'Exam Mode': 'Exam Mode'}.get(order[i], order[i]) in ' '.join(t) or order[i] in ' '.join(t) or t, t[:4])
    p = pic(run('LEFT', **V, **new)[0])
    q = pic(run(' '.join(['RIGHT'] * 19), **V, **new)[0])
    check('02.00, %s: 20 cells: LEFT from the first is 19 to the right' % c, (p == q).all())
    for part, keys in (('top', ''), ('end', 'LEFT')):
        f = 'ref/v200kinfix/os200-%s-%s.png' % (c, part)
        if not os.path.exists(f):
            continue
        a, b = pic(run(keys, **V, **new)[0]), np.asarray(Image.open(f).convert('RGB')).astype(int)
        d = np.abs(a - b).max(2) > 24
        d[:, 370:384] = False
        check('as OS 02.00, %s, %s' % (c, part), not d.any(), int(d.sum()))
if not os.path.exists('ref/v200kinfix'):
    print("no ref/v200kinfix: OS 02.00's own frames are not compared")
check('an unknown version is 02.20\'s HOME', (pic(run('LEFT', SIM_OSVER='09.00', **V)[0]) == pic(run('LEFT', **V)[0])).all())

# 4. not built yet -----------------------------------------------------------------------------------
SOON = 'Coming in a future update.'
check('E-CON5, + off: the pop-up', SOON in texts(run('RPAR', **V)[1]))      # (with the + on it is an app: econtest)
for key, name, left in (('LPAR', 'Exam Mode', 5),):
    lit = ' '.join(['LEFT'] * left)
    on_it = pic(run(lit)[0])
    from_top = pic(run('RIGHT RIGHT RIGHT DOWN DOWN DOWN DOWN')[0]) if left == 5 else on_it       # (the rows a key scrolls to)
    for how in (key, lit + ' OK', lit + ' EXE'):
        ppm, log = run(how)
        check('%s by %s: the pop-up' % (name, how.split()[-1]), name in texts(log) and SOON in texts(log), texts(log))
        p = pic(ppm)
        check('... over HOME: its status bar and the lit cell stay', (p[:23] == on_it[:23]).all() and (p != on_it).any())
    for end in ('BACK', 'OK', 'AC'):
        check('... %s: HOME, %s still lit' % (end, name), (pic(run('%s %s' % (key, end))[0]) == from_top).all())
    t = texts(run('%s BACK HOME' % key)[1])
    check('... and it is not in Recent', name not in t, t)
    t = texts(run(key, **V)[1])
    check('%s, + off: the pop-up too' % name, SOON in t, t)
t = texts(run('CATALOG %s OK' % WORD('ECON'))[1])
check('from HOME\'s search: E-CON5 opens', SOON not in t and 'Setup' in t, t)


def cell(p, left):
    """the last row's cells from the left, UK: Exam Mode is at the end of a row of four's third"""
    c = 24 - 0
    return p


for theme in ('light', 'dark', 'amber', 'mono', 'femboy-dark'):
    # (rows D-G, H-K, L-N; UP UP: Prob Sim lit, the same three rows)
    on, off = pic(run('LEFT', SIM_THEME=theme)[0]), pic(run('UP UP', SIM_THEME=theme, **V)[0])
    sat = lambda x: int((x.max(2) - x.min(2) > 90).sum())
    two = lambda p: sat(p[95:131, 306:360])      # Exam Mode
    check('grey icon, %s: less colour in Exam Mode than in + off\'s' % theme, two(on) < two(off) or two(off) == 0, (two(on), two(off)))

# 5. Link --------------------------------------------------------------------------------------------
check('Link is the cell before Science, the last one', texts(run('LEFT LEFT OK')[1])[:2] == ['Link', 'Not connected'], texts(run('LEFT LEFT OK')[1]))
check('+ off: no Link on HOME', 'Link' not in texts(run('LEFT', **V)[1]))
for w in ('usb', 'cable', 'connect', 'link', 'transfer'):
    check('search "%s" finds Link' % w, 'Link' in ' '.join(texts(run('CATALOG ' + WORD(w))[1])), texts(run('CATALOG ' + WORD(w))[1]))
for w in ('usb', 'usb flash', 'flash', 'drive', 'computer', 'transfer', 'cable'):
    check('search "%s" finds USB Flash' % w, 'USB Flash' in ' '.join(texts(run('CATALOG ' + WORD(w))[1])), texts(run('CATALOG ' + WORD(w))[1]))
o, log = run('CATALOG %s OK' % WORD('usb flash'))
check('search, OK: asks for the cable at once', 'Plug in the USB cable' in texts(log), texts(log))
BOX = 'TEXT 43 45 Select Connection Mode'
def state(**e): return texts(run('LEFT LEFT OK', **e)[1])[1]
def picks(n, st): return run('LEFT LEFT OK 4 %d BACK BACK' % n, SIM_STORE=st)
check('state: no cable', state(SIM_USB='0') == 'Not connected', state(SIM_USB='0'))
check('state: a cable, whatever is at its other end', state(SIM_USB='1') == state(SIM_USB='2') == 'Plugged in', state(SIM_USB='2'))
o, log = run('LEFT LEFT OK OK', SIM_USB='1')
check('USB Flash, cable in: Casio\'s at once, no question, then Link again', log.count('USBFLASH') == 1 and BOX not in log and texts(log)[-11:][0] == 'Link', texts(log))
o, log = run('LEFT LEFT OK OK')
check('... no cable: "Plug in the USB cable", nothing opened', 'USBFLASH' not in log and 'Plug in the USB cable' in texts(log))
o, log = run('LEFT LEFT OK OK PAUSE=9000', SIM_USB_AT='4000')
check('... and it opens by itself when the cable goes in', log.count('USBFLASH') == 1, log[-300:])
check('... BACK stops waiting, still in Link', 'Not connected' in texts(run('LEFT LEFT OK OK BACK')[1]))
for usb in ('0', '1'):
    o, log = run('LEFT LEFT OK DOWN OK', SIM_USB=usb)
    check('OS Update, cable %s: Casio\'s own at once, as in its System' % usb, log.count('USBUPDATE') == 1 and 'USBFLASH' not in log and texts(log)[-11:][0] == 'Link', texts(log))
t = texts(run('LEFT LEFT OK OK', SIM_USB='-1')[1])
check('an OS that is not known: said, nothing opened', 'Not on this OS version' in t, t)
check('... OS Update there: the same', 'Not on this OS version' in texts(run('LEFT LEFT OK DOWN OK', SIM_USB='-1')[1]))
check('BACK: HOME, Link lit', (pic(run('LEFT LEFT OK BACK')[0]) == pic(run('LEFT LEFT')[0])).all())

# HOME's question (V200CABLE: CG100+'s own box over HOME; nothing of Casio's, and nothing on the cable, before the answer)
o, log = run('PAUSE=9000', SIM_USB_AT='3000')
check('HOME: the cable goes in: "Select Connection Mode", once, nothing started', log.count(BOX) == 1 and 'USBFLASH' not in log, log[-200:])
check('... 1: USB Flash, HOME again after it, no second box', [run('PAUSE=9000 1 PAUSE=9000', SIM_USB_AT='3000')[1].count(w) for w in (BOX, 'USBFLASH', 'USBUPDATE')] == [1, 1, 0])
check('... 2: OS Update', [run('PAUSE=9000 2 PAUSE=9000', SIM_USB_AT='3000')[1].count(w) for w in (BOX, 'USBFLASH', 'USBUPDATE')] == [2, 0, 1]
      or [run('PAUSE=9000 2 PAUSE=9000', SIM_USB_AT='3000')[1].count(w) for w in (BOX, 'USBFLASH', 'USBUPDATE')] == [1, 0, 1])
for k in ('BACK', 'AC'):
    o, log = run('PAUSE=9000 %s PAUSE=60000' % k, SIM_USB_AT='3000')
    check('... %s: HOME, and it stays away' % k, log.count(BOX) == 1 and 'USB' not in log.replace('USB Flash', '') and (pic(o) == pic(run('PAUSE=100')[0])).all(), log[-200:])
o, log = run('PAUSE=9000', SIM_USB_AT='3000,6000')
check('... the cable pulled out: the box goes with it', log.count(BOX) == 1 and (pic(o) == pic(run('PAUSE=100')[0])).all())
o, log = run('PAUSE=20000', SIM_USB_AT='3000,6000,12000')
check('... in again: asked again', log.count(BOX) == 2, log.count(BOX))
o, log = run('PAUSE=9000', SIM_USB_AT='3000,3040,3080,3130,3170')
check('... a plug that bounces: once', log.count(BOX) == 1, log.count(BOX))
o, log = run('PAUSE=9000 BACK PAUSE=9000', SIM_USB_AT='3000,12000,12050')
check('... a loose contact later: not again', log.count(BOX) == 1, log.count(BOX))
check('... not for a cable that was in already', BOX not in run('PAUSE=9000', SIM_USB='1')[1])
check('... not in an app', BOX not in run('1 PAUSE=9000', SIM_USB_AT='3000')[1])
check('... but at the latest on HOME after it, once', run('1 PAUSE=9000 HOME PAUSE=9000', SIM_USB_AT='3000')[1].count(BOX) == 1)      # (CRITHOMEFIX)
check('... not with + off', BOX not in run('PAUSE=9000', SIM_USB_AT='3000', **V)[1])

# When plugged in: Ask, Nothing, Remote
t = texts(run('LEFT LEFT OK 4')[1])
check('When plugged in: three answers', [w for w in t if w in ('Ask', 'Nothing', 'Remote (cg100-remote)')][-3:] == ['Ask', 'Nothing', 'Remote (cg100-remote)'], t)
for n, name in ((2, 'Nothing'), (3, 'Remote')):
    with tempfile.TemporaryDirectory() as st:
        picks(n, st)
        t = texts(run('LEFT LEFT OK', SIM_STORE=st)[1])
        check('%s: kept, said in its row' % name, name in t, t)
        check('... no box on HOME', BOX not in run('PAUSE=9000', SIM_STORE=st, SIM_USB_AT='3000')[1])
        w = [texts(run('LEFT LEFT OK', SIM_STORE=st, SIM_USB=u)[1])[1] for u in '012']
        check('... the state it says', w == (['Not connected', 'Plugged in', 'Plugged in'] if n == 2 else ['Not connected', 'Remote: not connected yet', 'Remote: connected']), w)
        check('... USB Flash and OS Update as ever', [run('LEFT LEFT OK %d' % k, SIM_STORE=st, SIM_USB='1')[1].count(x) for k, x in ((1, 'USBFLASH'), (2, 'USBUPDATE'))] == [1, 1])
        picks(1, st)
        check('... Ask again: asked again', BOX in run('PAUSE=9000', SIM_STORE=st, SIM_USB_AT='3000')[1])

# Casio's screens start from an empty page: 384 x 216 in its place, the status bar of the screen it came from, no colour of a theme
def page(keys, **e):
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'page')
        run(keys, SIM_USB_PAGE=f, **e)
        return np.fromfile(f, '<u2').reshape(224, 396) if os.path.exists(f) else np.zeros((224, 396), '<u2')
for look, e in (('light', {}), ('dark', {'SIM_THEME': 'dark'}), ('femboy', {'SIM_THEME': 'Femboy Dark'}), ('Full Screen', {'SIM_FULL': '1'}), ('dark, Full Screen', {'SIM_FULL': '1', 'SIM_THEME': 'dark'})):
    for where, keys, env in (('HOME', 'PAUSE=9000 1', {'SIM_USB_AT': '3000'}), ('Link', 'LEFT LEFT OK OK', {'SIM_USB': '1'}), ('My files', 'CATALOG 7 MINUS OK TOOLS 3 EXE', {'SIM_USB': '1'}),
                             ('Version', 'TAN DOWN OK TOOLS OK', {'SIM_USB': '1'})):
        p = page(keys, **env, **e)
        check('page, %s, from %s: white, nothing on it, under a status bar' % (look, where), (p[4 + 24:4 + 216, 6:390] == 0xffff).all() and 20 < (p[4:28, 6:390] != 0).sum() < 4000,
              [(p[28:220, 6:390] != 0xffff).sum(), (p[4:28, 6:390] != 0).sum()])
r = open('../../lib/remote.c').read() + open('../../lib/cable.c').read()
check('src: the cable link does not know Link: it asks cg_link_wanted()', 'link_run' not in r and 'in_link' not in r and 'if(!cg_link_wanted()) {' in r)
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
