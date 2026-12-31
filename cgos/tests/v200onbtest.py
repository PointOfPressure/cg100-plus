#!/usr/bin/env python3
"""V200ONB: the welcome tour ends with the settings, and CG100+ Help is one of them, off (docs/reports/REPORT-v200onb.md).

table     every setting (settings.h) is in the tour, or in a list here that says why not: a new one in neither fails
same      each setting changed in the tour: after a restart System shows what it shows when it is changed there, and it is not as it was
start     who sees what at the start: a new one, one from 1.0 (asked for the subjects or not), the tour of a test build seen; once each,
          never two at one start; left at once, everything is as it was
keys      in every group: BACK and LEFT are the groups again, HOME is Start; numbers open the groups when Menu Numbers is on
live      a change shows on the page itself
help      off: nowhere but its switch; on: Calculate, HOME, SHIFT TOOLS, System, the search; a list of parts
lang      the pages in six languages, light and dark: inside the screen, nothing drawn over something else
    python3 tests/v200onbtest.py [part ...] [-v]"""
import io, os, re, shutil, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
import onbcfg
import scratch           # noqa: F401
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = '../sim/build/sim'
V = '-v' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['table', 'same', 'start', 'default', 'keys', 'live', 'help', 'lang']
passed = total = 0
pool = ThreadPoolExecutor(8)


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:400]))


def sim(keys, store=None, **env):
    """(the last screen, the texts on it [(x, y, text)], all the texts)"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_TEXTW='1', SIM_SLOW='1', SIM_ONBOARD='1', SIM_ANIMDEF='1')
    e.update({k: str(v) for k, v in env.items()})
    e = {k: v for k, v in e.items() if v != 'None'}         # (None: left out)
    d = store or tempfile.mkdtemp()
    p = subprocess.run([SIM] + (keys.split() or ['PAUSE=10']), env=dict(e, SIM_STORE=d), capture_output=True, timeout=200)
    if not store: shutil.rmtree(d, True)
    log = p.stderr.decode('latin-1')
    im = np.array(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int) if p.returncode == 0 else np.zeros((216, 384, 3), int)
    at = log.rfind('\nKEY ') if keys else -1
    # (a page that draws again by itself, as Cursor's example does: the last time)
    seg = log[at + 1:] if at >= 0 else log
    return im, [(int(a), int(b), t) for a, b, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', seg, re.M)], log
def words(r): return [t.strip() for _, _, t in r[1]]
def title(r): return next((t for x, y, t in r[1] if y in (20, 24) and x < 12), '')
def same(a, b): return a[0].shape == b[0].shape and (a[0] == b[0]).all()

SI = onbcfg.settings()
def values(store):
    b = open(os.path.join(store, 'CG100P.CFG'), 'rb').read()
    v = list(b[12:92]) + list(b[96:123]) + list(b[128:160].ljust(32, b'\0'))         # (V210KEYS: the third part, once something in it was chosen)
    return {n: v[i] for i, n in enumerate(SI)}
def cfg_sum(b):
    s = 0x5a
    for x in b: s = (s * 31 + x) & 0xffffffff
    return struct.pack('<I', s)
def patch(store, **new):
    f = os.path.join(store, 'CG100P.CFG')
    b = bytearray(open(f, 'rb').read())
    for n, x in new.items():
        i = SI.index(n)
        b[12 + i if i < 80 else 96 + i - 80] = x
    b[92:96] = cfg_sum(b[:92])
    if len(b) > 96: b[124:128] = cfg_sum(b[96:124])
    open(f, 'wb').write(b)

SRC = open('../src/sysapp.c').read()
TABLE = SRC[SRC.index('static cgrow_t const cg_all[]'):SRC.index('#define CG_ALL')]
ROWS = [dict(name=m[1], page=m[2], kind=m[3], item=m[4], group=m[5], place=int(m[6] or 0)) for m in
        re.finditer(r'\{ "([^"]+)", (PG_\w+), (CK_\w+), (\w+)(?:, 0, (?:NULL|"[^"]*")|, TG\((TG_\w+), (\d+)\), (?:NULL|"[^"]*"))? \}', TABLE)]
GROUPS = ['TG_LOOK', 'TG_MOVE', 'TG_CURSOR', 'TG_READ', 'TG_EXTRA']
NAMES = ['Look', 'Movement', 'Cursor', 'Typing and Reading', 'Extras']
TOUR = [sorted((r for r in ROWS if r['group'] == g), key=lambda r: r['place']) for g in GROUPS]
LAST = 'RIGHT ' * 6                                     # the last page, Start lit
def group(g, more=''): return LAST + 'DOWN ' * (g + 1) + 'OK ' + more

# Casio's own settings: they are what the calculator had before, and its owner knows where they are
CASIO = '''ANGLE COMPLEX DISPLAY FRAC SIMPLIFY PIRT X10 OPTNUM FMTKEY TABLEGRAPH VWIN INEQ DERIV COORD GRID AXES LABEL SHOWEQ SIMUL PLOTCOL SKETCH DRAWTYPE
BACKGROUND VIEWWIN Q1Q3 SUBNAME LISTFILE SIGMA AUTOCALC EDITBOX CURSOR PAYMENT DAYS INTEREST MAXSCALE ANIM LOOP LOCUS SPEED 3DAXES BOX 3DLABEL GEO_ANGLE ANGLEUNIT
LENUNIT GEO_GRID GRIDSPACE GEO_AXES ENG CSVSEP CSVDEC CSVSUB CAPTURE LANG REGION OFFTIME DIMTIME'''.split()
MATHS = "how Calculate writes and reads answers: a new owner can't choose yet; it is in Calculate's Settings, where it matters"
KEYS = "for who goes to and fro between Casio's HOME and CG100+; without it both ways are there"
FONTS = "on the page Fonts: the tour asks for all of them at once, in its row Fonts, and names the page"
NOT = {'SI_TEXTYPE': FONTS, 'SI_SMOOTHTEXT': FONTS, 'SI_FONTBAR': FONTS, 'SI_FONTFORM': FONTS, 'SI_TYPESIZE': FONTS, 'SI_CASHOME': 'experimental: for who looks for it, not a question for a new owner', 'SI_NOTESHOME': "only a row with notes on the calculator; On, and its icon says so", 'SI_BIGINT': MATHS, 'SI_REASONS': MATHS, 'SI_EXACTLOG': MATHS, 'SI_LOWER': MATHS, 'SI_ANSFORM': MATHS, 'SI_OLDEXE': MATHS, 'SI_GIACDIGITS': MATHS,
       'SI_LEVEL': 'only there once it does something', 'SI_BATTWARN': 'a warning nobody should switch off on the first day; in Battery Settings',
       'SI_BOARD': 'My Subjects has it, on its own page of the tour', 'SI_OFFFX': 'on the page that the Power-off row opens',
       'SI_BOLDMATHS': 'for who finds the formulas in notes thin: in a note\'s TOOLS, where they are seen, and under Fonts',
       'SI_SMOOTHALL': FONTS,
       'SI_TOPBAR': "Look has its five rows; the bar as Casio's is what the first day needs", 'SI_BARHIDE': 'as Top Bar',
       'SI_TOOLHINT': 'the hint goes by itself once Working was opened from TOOLS; the row is for who wants it sooner, or back',
       'SI_TEXTSIZE': 'not a row: [+] and [-] on Fonts > Notes and Working, as on the pages it is for',
       'SI_CASHOME': 'a choice for those who have the part CAS; its app is found by search, and System > CG100+ has the row',
       'SI_SEARCHES': "no setting, and nothing reads it: its place in the file",
       'SI_SEARCHHOME': 'On, and its icon says so; the row is for who wants it gone',
       'SI_WELCOME': 'no setting: which tour was seen', 'SI_SUBJASKED': 'no setting: the subjects were asked', 'SI_CASIOTIMES': "no setting: Casio's own values, kept",
       'SI_OSSAVE': 'no setting: what is still to be saved',
       'SI_TOOLSOPEN': KEYS, 'SI_INKEY': KEYS, 'SI_OUTKEY': KEYS}
NOT.update({n: "My Subjects, the tour's own page" for n in SI if re.fullmatch(r'SI_SUBJ\d*', n)})
NOT_ROWS = {'Bold Maths': 'as SI_BOLDMATHS', **dict.fromkeys(('All', 'Menus', 'Question Pages', 'Notes and Working', 'Typing', 'Typing Size'), FONTS), 'Top Bar': 'as SI_TOPBAR', 'Hide on Scroll': 'as SI_TOPBAR', 'TOOLS Hints': 'as SI_TOOLHINT', 'Shortcut Keys': KEYS, 'TOOLS Key': KEYS, 'Extra Key': KEYS, 'Exit Key': KEYS, 'CAS (Experimental)': 'as SI_CASHOME', 'Fonts page': '', 'Notes on HOME': 'as SI_NOTESHOME', 'Search on HOME': 'as SI_SEARCHHOME', 'Backlight Level': "Casio's own row", 'Cursor': 'its three rows are, themselves', 'My Subjects': 'the tour asks it on a page of its own', 'Welcome Tour': 'it is the tour',
            'Open Help': 'a page, there once CG100+ Help is on', 'Level': 'only there once it does something', 'Style': 'on the page the Power-off row opens', 'Effect': 'on the page the Power-off row opens'}

if 'table' in PARTS:
    intour = {r['item'] for g in TOUR for r in g}
    check('table: the rows were read', len(ROWS) == TABLE.count('{ "') and len(ROWS) > 25, (len(ROWS), TABLE.count('{ "')))
    casio = {'SI_' + n for n in CASIO}
    for n in SI:
        where = [n in intour, n in casio, n in NOT]
        check('table: %s is in the tour, or it says here why not' % n, sum(where) == 1, 'in the tour, Casio\'s, not in the tour: %s. A new setting: TG(...) in cg_all (sysapp.c), or a reason in NOT, above' % where)
    check('table: no reason for a setting that is gone', not (casio | set(NOT)) - set(SI), sorted((casio | set(NOT)) - set(SI)))
    for r in ROWS:
        check('table: System\'s row %s is in the tour, or it says why not' % r['name'], (r['group'] is not None) != (r['name'] in NOT_ROWS), r)
    items = [r['item'] for g in TOUR for r in g]
    check('table: none is there twice', len(items) == len(set(items)), items)
    for g, n in zip(TOUR, NAMES):
        check('table: %s: at most five rows, places from 1 on' % n, 1 <= len(g) <= 5 and [r['place'] for r in g] == list(range(1, len(g) + 1)), g)

def change(r):
    """the keys that change row r where it is lit"""
    if r['kind'] in ('CK_TOG', 'CK_FULL'): return 'OK'
    if r['kind'] == 'CK_THEME': return 'OK RIGHT OK'
    if r['item'] == 'SI_OFFANIM': return 'OK OK DOWN OK PAUSE=3000 AC'       # (its page; then it is shown: a key ends it)
    if r['item'] == 'SI_STARTANIM': return 'OK DOWN OK PAUSE=3000 AC'
    return 'OK DOWN OK'
SYSROWS = {p: [r for r in ROWS if r['page'] == p and r['name'] not in ('Open Help', 'Level')] for p in ('PG_DISPLAY', 'PG_CG', 'PG_CURSOR')}
def system(r):
    """the keys from HOME to row r in System"""
    if r['page'] == 'PG_POWER': return 'TAN ' + 'DOWN ' * 5 + 'OK ' + 'DOWN ' * (2 if r['item'] == 'SI_POWERMODE' else 3)
    n = [q['name'] for q in SYSROWS[r['page']]].index(r['name'])
    if r['page'] == 'PG_CURSOR': return system(next(q for q in ROWS if q['name'] == 'Cursor')) + 'OK ' + 'DOWN ' * n
    return 'TAN ' + ('DOWN ' * 4 if r['page'] == 'PG_DISPLAY' else 'UP ') + 'OK ' + 'DOWN ' * n
ALLFONTS = {'SI_SMOOTHALL', 'SI_FONTBAR', 'SI_FONTFORM', 'SI_TEXTYPE'}       # (a row that sets the others: All. Notes and Working is Smooth already)
def changed_there(r): return 'OK OK DOWN OK' if r['item'] == 'CG_FONTS' else 'OK UP OK' if r['item'] == 'SI_BOOTSTART' else change(r)        # (Power Properties: On and Off in a list, opened on Off)

NOTESROW = 'BACK TAN ' + 'DOWN ' * 4 + 'OK ' + 'DOWN ' * [q['name'] for q in SYSROWS['PG_DISPLAY']].index('Fonts') + 'OK ' + 'DOWN ' * 4
if 'same' in PARTS:
    def one(a):
        g, k, r = a
        d1, d2, d3 = (tempfile.mkdtemp() for _ in range(3))
        for d in (d1, d2, d3): sim('BACK', d)                                  # (a first start, left at once)
        base = values(d3)
        patch(d1, SI_WELCOME=0)
        put = sim(group(g, 'DOWN ' * k + change(r) + ' HOME HOME'), d1, SIM_SUBJ='fresh')
        sim(system(r) + changed_there(r) + ' HOME HOME', d2)
        a, b, c = (sim(system(r), d) for d in (d1, d2, d3))
        va, vb = values(d1), values(d2)
        full = [open(d + '/CG100P.CFG', 'rb').read()[6] for d in (d1, d2, d3)]
        for d in (d1, d2, d3): shutil.rmtree(d, True)
        what = {n for n in SI if va[n] != base[n] and n not in ('SI_SUBJASKED', 'SI_WELCOME')}
        return r, same(a, b), not same(a, c) or r['item'] == 'SI_MENUANIM', what, {n for n in SI if va[n] != vb[n]} - {'SI_SUBJASKED'}, full, words(a), words(b)
    for r, eq, moved, what, off, full, wa, wb in pool.map(one, [(g, k, r) for g, rows in enumerate(TOUR) for k, r in enumerate(rows)]):
        n = r['name']
        if r['item'] == 'CG_FULL': check('same: %s: saved, and nothing else' % n, full[0] == full[1] != full[2] and not what, (full, what))
        else: check('same: %s: saved, and nothing else' % n, what == (ALLFONTS if r['item'] == 'CG_FONTS' else {r['item']}), what)
        check('same: %s: the file is as when it is changed in System' % n, not off, off)
        check('same: %s: after a restart System shows it as when it is changed there' % n, eq, (wa, wb))
        check('same: %s: which is not as it was' % n, moved, wa)
    d = tempfile.mkdtemp()
    sim(NOTESROW + ' PLUS HOME PAUSE=3000', d)
    check('same: [+] on Fonts > Notes and Working: Large, saved', values(d)['SI_TEXTSIZE'] == 2, values(d)['SI_TEXTSIZE'])
    shutil.rmtree(d, True)

STUDY, NEW, YOURS, WELCOME = 'What do you study?', 'New in CG100+ 2.0.0', 'Make it yours', 'Welcome to CG100+'
if 'start' in PARTS:
    def starts(a):
        seen, asked, key = a
        d = tempfile.mkdtemp()
        sim('BACK', d)
        patch(d, SI_WELCOME=seen, SI_SUBJASKED=asked, SI_HELP=0)
        was, got = values(d), []
        for _ in range(4):
            r = sim('', d)
            got.append(title(r) if title(r) in (STUDY, NEW, YOURS, WELCOME) else '')
            sim(key, d) if got[-1] else None
        now = values(d)
        shutil.rmtree(d, True)
        return a, got, {n for n in SI if was[n] != now[n]} - {'SI_WELCOME'}, now['SI_WELCOME']
    WANT = {(0, 0): [WELCOME], (0, 1): [WELCOME], (1, 0): [STUDY, NEW], (1, 1): [NEW], (2, 0): [NEW], (2, 1): [NEW], (3, 0): [], (3, 1): []}
    for (seen, asked, key), got, off, now in pool.map(starts, [(s, a, k) for s, a in WANT for k in ('BACK', 'HOME', 'OK')]):
        want = WANT[seen, asked]
        if want == [WELCOME] and key == 'OK': continue       # (OK goes on in the tour: onbtest)
        n = 'the tour %s seen, subjects %s, %s' % (['not', '1.0\'s', 'a test build\'s', 'this one'][seen], 'answered' if asked else 'not answered', key)
        check('start: %s: %s, then nothing more' % (n, want or 'HOME'), got == want + [''] * (4 - len(want)), got)
        check('start: %s: everything is as it was' % n, off <= ({'SI_SUBJASKED'} if STUDY in want and key == 'OK' else set()) and now == 3, (off, now))
    d = tempfile.mkdtemp()
    sim('BACK', d)
    patch(d, SI_WELCOME=1, SI_SUBJASKED=1)
    r = sim('', d)
    w = words(r)
    check('start: what is new: one page, no dots, its button says Done, BACK Skip', 'Done' in w and 'Skip' in w and 'Start' not in w and not (abs(r[0][196:204, 8:90] - [132, 130, 132]).sum(axis=2) < 12).any(), w)
    a = sim('LEFT', d)
    check('start: ... LEFT goes nowhere', title(a) == NEW, title(a))
    patch(d, SI_WELCOME=1)
    a = sim('DOWN OK DOWN OK BACK BACK', d)
    check('start: ... a group, a change, BACK, BACK: HOME, and the change is kept', title(a) == '' and open(d + '/CG100P.CFG', 'rb').read()[6] == 1, (title(a), open(d + '/CG100P.CFG', 'rb').read()[6]))
    shutil.rmtree(d, True)
    r = sim('', SIM_VANILLA=1)
    check('start: the + off: nothing of it', title(r) not in (STUDY, NEW, YOURS, WELCOME), title(r))

if 'default' in PARTS:
    # Start in CG100+ is On for a new one (Sayer, 26 Dec), where it can work; who updates keeps what they have. The start itself: v200boottest, v103powertest
    def left(keys, d=None, **env):
        """(the setting saved, the loader's file is there) after these keys"""
        t = d or tempfile.mkdtemp()
        sim(keys, t, SIM_STARTDEF=1, **env)
        r = values(t)['SI_BOOTSTART'], os.path.exists(t + '/CUSTART.BIN')
        if not d: shutil.rmtree(t, True)
        return r
    ON, OFF = (1, True), (0, False)
    SWITCH = 'DOWN DOWN DOWN DOWN OK '
    for i, r in enumerate(pool.map(lambda i: left('RIGHT ' * i + 'BACK'), range(7))): check('default: a new one, the tour left at page %d: On' % (i + 1), r == ON, r)
    check('default: ... gone through: On', left('OK ' * 7) == ON)
    check('default: ... switched Off in the tour: Off', left(group(4, SWITCH + 'HOME')) == OFF)
    for n in (1, 2): check('default: an OS or a loader that can\'t: Off, and no file (%d)' % n, left('BACK', SIM_NOSTART=n) == OFF)
    shown = [sim(group(4, 'DOWN DOWN DOWN DOWN'), SIM_STARTDEF=a) for a in (1, 'None')]
    check('default: the tour shows it On', not same(*shown) and same(shown[0], sim(group(4, SWITCH))))
    for was in (0, 1):
        for seen in (1, 2, 3):
            d = tempfile.mkdtemp()
            left('BACK', d)
            patch(d, SI_BOOTSTART=was, SI_WELCOME=seen, SI_SUBJASKED=1)
            r = left('BACK', d)
            check('default: an update, it was %s, the tour %d: as it was' % (('Off', 'On')[was], seen), r == (OFF, ON)[was], r)
            shutil.rmtree(d, True)
    for what, f in (('damaged', lambda b: b[:20] + bytes([b[20] ^ 0x55]) + b[21:]), ('cut short', lambda b: b[:40]), ('empty', lambda b: b'')):
        d = tempfile.mkdtemp()
        left('BACK', d)
        for n in ('CG100P.CFG', 'CG100P.CF2'):
            if os.path.exists(d + '/' + n): b = open(d + '/' + n, 'rb').read(); open(d + '/' + n, 'wb').write(f(b))
        r = left('BACK', d)
        check('default: the settings %s: Off, Casio\'s HOME' % what, r == OFF, r)
        for n in ('CG100P.CFG', 'CG100P.CF2'):
            if os.path.exists(d + '/' + n): os.remove(d + '/' + n)
        r = left('BACK', d)
        check('default: ... its files gone, a new one: On', r == ON, r)
        shutil.rmtree(d, True)

if 'keys' in PARTS:
    def one(a):
        g, k = a
        return a, sim(group(g, k)), sim(LAST + 'DOWN ' * (g + 1))
    for (g, k), r, was in pool.map(one, [(g, k) for g in range(5) for k in ('BACK', 'LEFT', 'DOWN BACK')]):
        check('keys: %s, %s: the groups again, the same one lit' % (NAMES[g], k), title(r) == YOURS and same(r, was), title(r))
    for g, r in enumerate(pool.map(lambda g: sim(group(g)), range(5))):
        w = words(r)
        check('keys: %s: BACK and HOME are said' % NAMES[g], title(r) == NAMES[g] and [x for x in w if x in ('BACK', 'Back', 'Start', 'HOME')] == ['BACK', 'Back', 'Start', 'HOME'], w)
    home = sim(LAST + 'OK')
    for g, r in enumerate(pool.map(lambda g: sim(group(g, 'HOME')), range(5))):
        check('keys: %s: HOME is Start' % NAMES[g], same(r, home), words(r)[:6])
    for g, r in enumerate(pool.map(lambda g: sim(LAST + str(g + 1), SIM_MENUNUM=1), range(5))):
        check('keys: Menu Numbers on: %d opens %s' % (g + 1, NAMES[g]), title(r) == NAMES[g], title(r))
    check('keys: ... off: a number does nothing', same(sim(LAST + '2'), sim(LAST)))
    check('keys: OK seven times is HOME', same(sim('OK ' * 7), home))

if 'live' in PARTS:
    HINT = slice(168, 193)
    def differ(a, b, rows=slice(0, 216), cols=slice(0, 384)): return (a[0][rows, cols] != b[0][rows, cols]).any()
    A, B = sim(group(3, 'DOWN OK BACK')), sim(group(3, 'DOWN BACK'))
    check('live: Menu Numbers: the groups have their numbers', differ(A, B, slice(48, 72), slice(8, 34)) and [x for x, y, t in A[1] if t == 'Look'][0] > [x for x, y, t in B[1] if t == 'Look'][0])
    for what, g, down, key in (('Menu Numbers', 3, 1, 'OK'), ('Fonts', 3, 2, 'OK DOWN OK'), ('Large Text', 3, 3, 'OK'), ('Colour-blind Safe', 3, 4, 'OK'), ('Graph Lines', 4, 2, 'OK DOWN OK')):
        a, b = sim(group(g, 'DOWN ' * down)), sim(group(g, 'DOWN ' * down + key))
        check('live: %s: its line is as it is set' % what, differ(a, b, HINT), what)
    sizes = [sim(NOTESROW + k) for k in (' MINUS', ' PLUS MINUS', ' PLUS')]
    check('live: Fonts > Notes and Working: [+] and [-] change the size of its line', all(differ(a, b, slice(186, 216)) for a, b in ((sizes[0], sizes[1]), (sizes[1], sizes[2]))))
    check('live: ... only on that row', not differ(sim(group(3, 'DOWN PLUS')), sim(group(3, 'DOWN'))))
    a, b = sim(group(2, 'DOWN DOWN PAUSE=1500')), sim(group(2, 'DOWN DOWN OK DOWN DOWN OK PAUSE=1500'))
    check('live: Shape: the example under the rows has it', differ(a, b, slice(126, 190)))
    a, b = sim(group(0)), sim(group(0, 'OK RIGHT OK'))
    check('live: Theme: the page has it', differ(a, b, slice(180, 190)) and title(b) == 'Look', title(b))
    a, b = sim(group(1)), sim(group(1, 'OK UP OK DOWN OK'))
    check('live: Animation Speed goes with the two it is for', 'Animation Speed' in words(a) and 'Animation Speed' not in words(b), (words(a), words(b)))

if 'help' in PARTS:
    def seen(on):
        e = dict(SIM_HELP=on, SIM_ONBOARD=None, SIM_SUBJ='maths')
        J = {'calc': 'EXE TOOLS UP', 'home': 'TOOLS', 'shift': 'EXE 1 SHIFT TOOLS', 'sys': 'TAN UP OK', 'open': 'CATALOG 9 4 SQUARE 8 DOT SIN SQUARE RPAR 4', 'help': 'CATALOG SIN SQUARE RPAR 4', 'one': 'EXE 1'}
        return dict(zip(J, pool.map(lambda k: sim(k, **e), J.values())))
    off, on = seen(0), seen(1)
    check('help: a new CG100+ has it off', same(sim('EXE TOOLS UP', SIM_ONBOARD=None, SIM_SUBJ='maths'), off['calc']))
    for k, n in (('calc', "Calculate's TOOLS"), ('home', "HOME's TOOLS")):
        check('help: off: not in ' + n, not any('Help' in t for t in words(off[k])), words(off[k]))
        check('help: on: in ' + n, 'CG100+ Help' in words(on[k]), words(on[k]))
    check('help: off: SHIFT TOOLS does nothing', same(off['shift'], off['one']), words(off['shift']))
    check('help: on: SHIFT TOOLS opens it', title(on['shift']) == 'CG100+ Help', title(on['shift']))
    check('help: off: System has the switch alone', 'CG100+ Help' in words(off['sys']) and 'Open Help' not in words(off['sys']), words(off['sys']))
    check('help: on: System has the page too', 'CG100+ Help' in words(on['sys']) and 'Open Help' in words(on['sys']), words(on['sys']))
    rows = lambda r: [t for t in words(r) if 'Search' not in t]
    check('help: off: the search finds the switch, and nothing to open', rows(off['help'])[:1] == ['CG100+ Help  System > CG100+'] and not any(t.startswith('Open Help') for r in (off['help'], off['open']) for t in words(r)), (rows(off['help']), rows(off['open'])))
    check('help: on: the search opens it', rows(on['open'])[:1] == ['Open Help  System > CG100+'], rows(on['open']))
    r = sim('CATALOG SIN SQUARE RPAR 4 OK', SIM_ONBOARD=None)
    a = sim('CATALOG SIN SQUARE RPAR 4 OK OK', SIM_ONBOARD=None)
    check('help: the switch found by the search is lit, OK: on, and the page is there at once', title(r) == 'CG100+' and 'Open Help' not in words(r) and 'Open Help' in words(a), words(a))
    d = tempfile.mkdtemp()
    sim('BACK', d)
    f = os.path.join(d, 'CG100P.CFG')
    b = bytearray(open(f, 'rb').read())
    b[123] = SI.index('SI_HELP') - 80                       # a file from before the setting: fewer values in its second part
    b[96 + SI.index('SI_HELP') - 80] = 0x31
    b[-4:] = cfg_sum(b[96:-4])
    open(f, 'wb').write(b)
    r = sim('TOOLS', d)
    check('help: an older file: off', not any('Help' in t for t in words(r)), words(r))
    shutil.rmtree(d, True)
    PARTS_OF = re.findall(r'^    "#([^"]+)",', open('../src/help.c', encoding='latin-1').read(), re.M)
    check('help: its parts were read', len(PARTS_OF) >= 12, PARTS_OF)
    H = dict(SIM_HELP=1, SIM_ONBOARD=None)
    for k, r in enumerate(pool.map(lambda k: (sim('EXE SHIFT TOOLS ' + 'DOWN ' * k, **H), sim('EXE SHIFT TOOLS ' + 'DOWN ' * k + 'OK', **H), sim('EXE SHIFT TOOLS ' + 'DOWN ' * k + 'OK BACK', **H)), range(len(PARTS_OF)))):
        check('help: %s: OK opens it, BACK is the list where it was' % PARTS_OF[k], PARTS_OF[k] in words(r[0]) and title(r[0]) == 'CG100+ Help' and words(r[1])[:1] == [PARTS_OF[k]] or PARTS_OF[k] in words(r[1])[:9] and same(r[0], r[2]), (words(r[1])[:9], title(r[2])))
    check('help: RIGHT in a part: the next one; BACK: that one is lit', same(sim('EXE SHIFT TOOLS OK RIGHT BACK', **H), sim('EXE SHIFT TOOLS DOWN', **H)))
    check('help: BACK in the list: Calculate, as it was', same(sim('EXE 1 SHIFT TOOLS BACK', **H), on['one']))
    r = sim('EXE 1 SHIFT TOOLS OK HOME', **H)
    check('help: HOME in a part: HOME', title(r) != 'CG100+ Help' and not same(r, on['one']), words(r)[:5])
    a, b = sim('EXE 1 SHIFT TOOLS', SIM_VANILLA=1, SIM_HELP=1), sim('EXE 1', SIM_VANILLA=1, SIM_HELP=1)
    check('help: the + off: nothing, on or not', same(a, b))

if 'lang' in PARTS:
    PAGES = [('the groups', LAST), ('a group lit', LAST + 'DOWN')] + [(NAMES[g], group(g, 'DOWN ' * k)) for g in range(5) for k in range(len(TOUR[g]))]
    JOBS = [(l, th, n, k) for l in ('en', 'fr', 'es', 'pt', 'it', 'nl') for th in ('Light', 'Dark') for n, k in PAGES]
    def fits(j):
        l, th, n, k = j
        im, t, log = sim(k, SIM_LANG=l, SIM_THEME=th)
        seg = log[log.rfind('\nKEY '):]
        # each text with its end (TEXTW x y right): in the screen, and no two of a row on each other
        box = [(int(a), int(b), int(c)) for a, b, c in re.findall(r'^TEXTW (-?\d+) (-?\d+) (\d+)', seg, re.M)]
        row = {}
        for x, y, r in set(box): row.setdefault(y // 12, []).append((x, r))
        if 'SI_SMOOTHTEXT' == (TOUR[3][k.count('DOWN') - 4]['item'] if n == NAMES[3] else ''):       # (its line is in other letters than TEXTW measures: by its pixels)
            row = {y: q for y, q in row.items() if y != 169 // 12}
            if (im[170:192, 380:] != im[170, 380]).any(): row[0] = [(0, 999), (1, 999)]
        over = [(y, a, b) for y, q in row.items() for a, b in zip(sorted(q), sorted(q)[1:]) if b[0] < a[1] - 1]
        return j, box and max(r for _, _, r in box) <= 384, over, box
    bad = {}
    for (l, th, n, k), inside, over, box in pool.map(fits, JOBS):
        if not inside or over: bad.setdefault((l, th), []).append((n, k.split()[7:], over[:3], max([r for _, _, r in box] or [0])))
    for l in ('en', 'fr', 'es', 'pt', 'it', 'nl'):
        for th in ('Light', 'Dark'): check('lang: %s, %s: every page and row fits' % (l, th), (l, th) not in bad, bad.get((l, th)))

print('v200onbtest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
