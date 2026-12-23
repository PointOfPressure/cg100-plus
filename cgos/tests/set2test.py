#!/usr/bin/env python3
"""SET2: settings you can find, and the Student / Advanced tube (REPORT-set2.md, SETTINGS-AUDIT.md).

1. route   every CG100+ setting from HOME by its new place: TAN (System), UP (the System Manager's last row,
           CG100+), OK, then DOWN to the row; OK does what the row says (a switch flips and is saved, a choice
           opens Casio's list popup, Theme opens the picker)
2. search  every setting search can list, typed by its name from HOME (CATALOG): the row is listed, and EXE on it
           opens the same page as the manual route (System's pages: the same frame) or the app's Settings list
           with that row lit (the same rows and values as the app's own SETTINGS key)
3. old     a CG100P.CFG written by main (tests/set2_main.cfg: Dark, Full Screen, Fast, Start in CG100+ on, Boot
           Screen off, Lowercase off, Unlimited Integers, Error Reasons, Exact ln and e on, set by main's old
           routes) loads unchanged: the page shows them, and a save keeps every old value (Level: Student)
4. level   Level: Student / Advanced both ways (saved, shown); Advanced changes no screen of opt1test's corpus
           (225 runs from HOME) but the Level row's own value; cg_advanced() is the extras and the setting; only
           settings, System and advanced.c know SI_LEVEL; the line saying what Advanced adds shows only when it
           adds something (SIM_ADVTEST)
5. casio   System (SYS2: CG100+'s look, one kind of list) keeps Casio's items, their order and every text of
           Casio's pages; its last row is CG100+; nothing of it with the extras off
6. size    CGOS.g3a under 3 MiB (when built)
    python3 tests/set2test.py [-v] [--previews]      --previews: the PNGs in ~/dev/cg100/spec/set2/"""
import os, re, sys, struct, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('SET2_SIM', '../sim/build/sim')
V = '-v' in sys.argv
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %-44s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))

AK = ['XTT', 'FRAC', 'SQRT', 'POW', 'SQUARE', 'EXP', 'COMMA', 'SIN', 'COS', 'TAN', 'LPAR', 'RPAR', '7', '8', '9', '4', '5',
      '6', 'MUL', 'DIV', '1', '2', '3', 'PLUS', 'MINUS', '0']
def word(s):
    """a name as search takes it: its letters, a space (DOT) between words"""
    ws = re.findall(r'[a-z]+', s.lower())
    return ' DOT '.join(' '.join(AK[ord(c) - 97] for c in w) for w in ws)

def run(keys, store=None, cfg=None, **kw):
    e = dict(os.environ, SIM_APP='os', SIM_TEXTLOG='1', SIM_SLOW='1')
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_LOWER', 'SIM_THEME', 'SIM_STORE', 'SIM_FULL', 'SIM_ADVTEST', 'SIM_SEARCHLOG'):
        e.pop(k, None)
    e.update({k: str(v) for k, v in kw.items()})
    tmp = None
    if store is None and cfg is not None:
        tmp = store = tempfile.mkdtemp(prefix='set2')
    if store is not None:
        e['SIM_STORE'] = store
        if cfg is not None: open(os.path.join(store, 'CG100P.CFG'), 'wb').write(cfg)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    if tmp: shutil.rmtree(tmp, ignore_errors=True)
    return p.returncode, p.stdout, p.stderr.decode('latin1')

def last(err):
    i = err.rfind('\nKEY ')
    return err[i:] if i >= 0 else err
def texts(err):
    return [(int(a), int(b), c) for a, b, c in (l.split(' ', 3)[1:] for l in last(err).splitlines()
            if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4)]
def ppm(out):
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', out)
    return (int(m.group(1)), int(m.group(2)), out[m.end():]) if m else (0, 0, b'')
def pixel(out, x, y):
    w, h, d = ppm(out)
    i = 3 * (w * y + x)
    return tuple(d[i:i + 3]) if 0 <= x < w and 0 <= y < h else None
def logged(s):    # as the sim's TEXT log writes a string: bytes outside 0x20-0x7e as \xHH
    return ''.join(c if 0x20 <= ord(c) < 0x7f else '\\x%02x' % ord(c) for c in s)
def lit(out, err, label):
    """the row named label is lit: Casio's black bar just left of its name"""
    label = logged(label)
    t = [(x, y) for x, y, s in texts(err) if s == label or s.split('  ')[0] == label]
    return bool(t) and pixel(out, t[-1][0] - 3, t[-1][1] + 8) == (0, 0, 0)

src = open('../src/settings.h').read()
_enum = re.sub(r'/\*.*?\*/', '', src, flags=re.S)
SI = re.findall(r'\bSI_\w+', _enum[_enum.index('SI_ANGLE'):re.search(r'\bSI_COUNT\b', _enum).start()])     # (not SI_COUNTRY)
def si(name): return SI.index(name)
def cfg_of(store):
    f = os.path.join(store, 'CG100P.CFG')
    return open(f, 'rb').read() if os.path.exists(f) else None
def make_cfg(values, full=0, count=None):
    """a CG100P.CFG as settings.c writes it: values {SI_NAME: v} over the factory ones read from a fresh save"""
    base = bytearray(FRESH)
    for k, v in values.items(): base[12 + si(k)] = v
    if count is not None: base[5] = count
    base[6] = full
    s = 0x5a
    for b in base[:92]: s = (s * 31 + b) & 0xffffffff
    base[92:96] = struct.pack('<I', s)
    return bytes(base)

# a factory CG100P.CFG (the Level popup opened and left as it was makes no file: Student picked twice does)
st = tempfile.mkdtemp(prefix='set2f')
run('TAN UP OK OK DOWN OK OK OK', store=st, SIM_ADVTEST=1)    # (Level shows only when it adds something)
FRESH = cfg_of(st)
shutil.rmtree(st)
check('a CG100P.CFG is written (%d bytes, count %d = SI_COUNT %d)' % (len(FRESH or b''), (FRESH or b'??????')[5], len(SI)),
      FRESH and len(FRESH) == 96 and FRESH[5] == len(SI))

#--- 1. route ---------------------------------------------------------------------------------------------------
# SYS3: one tree with Casio's settings, two levels at most; the CG100+ item is only there with the Advanced tube's rows
CG = 'TAN UP OK'
MENU = ['Display', 'Power', 'Battery', 'Language', 'Country', 'Capture Format', 'CSV Format', 'Password & Username', 'Version', 'Reset']
def at(menu, k=None): return 'TAN' + ' DOWN' * MENU.index(menu) + ('' if k is None else ' OK' + ' DOWN' * k)
PAGES = {'Display': ['Theme', 'Full Screen', 'Backlight Level', 'Backlight Duration', 'Large Text', 'Colour-blind Safe',
                     'Question on HOME', 'Menu Animations'],
         'Power': ['Auto Power Off', 'Power-off Effect', 'Power Mode', 'Start in CG100+'],
         'Battery': ['Battery Type', 'Battery Warning', 'Battery Log'],
         'CSV Format': ['Separator', 'Decimal Separator', 'Import Sub Name'],
         'Password & Username': ['Password', 'Username', 'Organization', 'ID'],
         'Version': ['OS', 'CG100+', 'OS Update', 'Licence'],
         'Reset': ['Settings', 'Main Memory', 'Storage Memory', 'Main&Storage', 'Initialize All']}
ROWS = [('Theme', 'SI_THEME', 'theme', at('Display', 0)), ('Full Screen', None, 'full', at('Display', 1)),
        ('Power-off Effect', 'SI_OFFANIM', 'list', at('Power', 1)), ('Power Mode', 'SI_POWERMODE', 'list', at('Power', 2)),
        ('Start in CG100+', 'SI_BOOTSTART', 'tog', at('Power', 3)), ('Battery Warning', 'SI_BATTWARN', 'tog', at('Battery', 1)),
        ('Large Text', 'SI_LARGETEXT', 'tog', at('Display', 4)), ('Colour-blind Safe', 'SI_GRAPHCOL', 'tog', at('Display', 5)),
        ('Question on HOME', 'SI_HOMEQ', 'tog', at('Display', 6)), ('Menu Animations', 'SI_MENUANIM', 'tog', at('Display', 7))]
names = []
for k in range(len(MENU)):
    c = [s for x, y, s in texts(run('TAN' + ' DOWN' * k)[2]) if x == 18]
    names += [s for s in c if s not in names]
check('tree: System is %s' % ', '.join(MENU), names == MENU, names)
rc, out, err = run('TAN UP')
check('tree: UP from the top lights Reset, the last row', lit(out, err, 'Reset'), texts(err)[-2:])
for page, rows in PAGES.items():
    got = []
    for more in ('', ' UP') if len(rows) > 6 else ('',):       # (a page that scrolls: its top, then its end)
        rc, out, err = run(at(page, 0) + more)
        t = texts(err)
        k = max(i for i, x in enumerate(t) if x == (0, t[0][1], page)) if (0, t[0][1], page) in t else 0
        got += [s for x, y, s in t[k:] if x == 18 and s not in got and not s.startswith(('(C)', 'ALPHA key'))]
    check('tree: %s: %s' % (page, ', '.join(rows)), got == rows, got)
for name, first in (('Language', 'English'), ('Country', 'International'), ('Capture Format', 'Memory')):
    rc, out, err = run(at(name))
    check('tree: %s shows its value in the menu' % name, lit(out, err, name) and any(x > 180 for x, y, s in texts(err) if s in ('English', 'United Kingdom', 'Memory')))
    rc, out, err = run(at(name) + ' OK')
    t = [s for x, y, s in texts(err)]
    check('tree: %s: OK opens its choices over the menu' % name, name + ':' in t and first in t[t.index(name + ':'):], t[-6:])
    rc, out2, err = run(at(name) + ' OK BACK')
    check('tree: %s: BACK is the menu again' % name, out2 == run(at(name))[1])
for name, keys in (('Country', 'DOWN DOWN DOWN OK'), ('Capture Format', '2')):
    st = tempfile.mkdtemp(prefix='set2m')
    run(at(name) + ' OK ' + keys, store=st)
    # (the country is the OS's own setting: the next start reads it there)
    os.environ['SIM_OSCOUNTRY'] = 'us' if name == 'Country' else 'uk'
    rc, out, err = run(at(name).replace('TAN', 'COS', 1) if name == 'Country' else at(name), store=st)      # (System's key there)
    del os.environ['SIM_OSCOUNTRY']
    shutil.rmtree(st)
    check('tree: %s picked in the menu: kept' % name, ('United States' if name == 'Country' else 'Bitmap') in [s for x, y, s in texts(err)], texts(err)[-3:])
for name, keys, want in (('Backlight Duration', at('Display', 3) + ' OK 2', '20 Sec.'), ('Auto Power Off', at('Power', 0) + ' OK 2', '2 Min.')):
    rc, out, err = run(keys)
    check('tree: %s: 2 picks %s' % (name, want), lit(out, err, name) and want in [s for x, y, s in texts(err)][-9:], texts(err)[-9:])
rc, out, err = run(at('Battery', 0) + ' OK 2 1')
check('tree: Battery Type: Ni-MH after Casio\'s warning', 'Ni-MH' in [s for x, y, s in texts(err)][-6:], texts(err)[-6:])
rc, out, err = run(at('Display', 2) + ' OK RIGHT BACK')
check('tree: Backlight Level: its page, and BACK to Display with the new level', lit(out, err, 'Backlight Level') and any(re.fullmatch(r'\d+ of \d+', s) for x, y, s in texts(err)))
a, b = run(at('Power', 2) + ' HOME TAN')[1], run(at('Power', 2))[1]
check('tree: a page left with HOME opens again as it was', a == b)
for osv, want in (('02.20.0000', '02.20.0202'), ('02.00.0000', '02.00')):
    t = [s for x, y, s in texts(run(at('Version', 0), SIM_OSVER=osv)[2])]
    check('tree: Version on OS %s: %s, and CG100+\'s' % (osv[:5], want), want in t and any(re.match(r'\d+\.\d+\.\d+, ', s) for s in t), t[-8:])
# (Backlight Level's place in the OS is known for 02.20 only: elsewhere a choice would change nothing. The two times are
# CG100+'s own, powertime.c)
for page, rows in (('Display', ['Theme', 'Full Screen', 'Backlight Duration', 'Large Text', 'Colour-blind Safe', 'Question on HOME']), ('Power', ['Auto Power Off', 'Power-off Effect', 'Power Mode', 'Start in CG100+'])):
    got = [s for x, y, s in texts(run(at(page, 0), SIM_OSVER='02.00.0000')[2]) if x == 18 and s in sum(PAGES.values(), [])][-len(rows):]
    check('tree: OS 02.00: %s is %s' % (page, ', '.join(rows)), got == rows, got)
sl = [l.split('|')[1] for l in run('CATALOG ' + word('a'), SIM_SETLIST=1, SIM_OSVER='02.00.0000')[2].splitlines() if l.startswith('SETROW ')]
check('tree: OS 02.00: search leaves Backlight Level out, and only it', 'Backlight Level' not in sl
      and {'Backlight Duration', 'Auto Power Off', 'Theme', 'Power Mode', 'Battery Type', 'Decimal Separator', 'Reset'} <= set(sl), sl)
ids = [int(l.split(' ', 1)[1].split('|')[0]) for l in run('CATALOG ' + word('a'), SIM_SETLIST=1, SIM_OSVER='02.00.0000')[2].splitlines()
       if l.startswith('SETROW ') and l.split('|')[1] == 'Power Mode']
hits = [l for l in run('CATALOG ' + word('power mode'), SIM_SEARCHLOG=1, SIM_OSVER='02.00.0000')[2].splitlines() if l.startswith('SEARCH ')]
hits = [int(x) for x in hits[-1].rsplit(':', 1)[1].split()]
rc, out, err = run('CATALOG ' + word('power mode') + ' DOWN' * (hits.index(0xE000 + ids[0]) if 0xE000 + ids[0] in hits else 99) + ' EXE', SIM_OSVER='02.00.0000')
check('tree: OS 02.00: search opens the right row', lit(out, err, 'Power Mode'), texts(err)[-6:])
U = at('Password & Username', 1)
for keys, want in ((' MUL ALPHA XTT 7 ALPHA 2 4 6 8', 'Sam2468'), (' ALPHA XTT DOT FRAC ALPHA 7 DOT 5', 'a b7.5'),
                   (' ALPHA ALPHA ALPHA XTT', 'A'), (' DOWN ALPHA FRAC ALPHA 2', 'b2')):
    t = [s for x, y, s in texts(run(U + keys)[2])]
    check('names: %s types %s' % (keys.strip(), want), want in t, t[-9:])
st = tempfile.mkdtemp(prefix='set2n')
run(U + ' MUL ALPHA XTT 7 ALPHA 1 DOWN ALPHA XTT BACK', store=st)
t = [s for x, y, s in texts(run(U, store=st)[2])]
shutil.rmtree(st)
check('names: kept after leaving (Sam1 and A)', 'Sam1' in t and 'A' in t, t[-9:])
rc, out, err = run('TAN UP', SIM_ADVTEST=1)
check('tree: the CG100+ item (Level) only when Advanced adds something', lit(out, err, 'CG100+'))
def route_one(k):
    name, item, kind, keys = ROWS[k]
    st = tempfile.mkdtemp(prefix='set2r')
    rc, out, err = run(keys, store=st)
    on_row = lit(out, err, name)
    rc2, out2, err2 = run(keys + ' OK', store=st)
    after = cfg_of(st)
    shutil.rmtree(st)
    t2 = [s for x, y, s in texts(err2)]
    if kind == 'tog': did = after is not None and after[12 + si(item)] == (0 if FRESH[12 + si(item)] else 1)
    elif kind == 'full': did = after is not None and after[6] == 1
    elif kind == 'theme': did = 'New Theme' in t2 and 'Sunset' in t2
    else: did = (name + ':') in t2
    return name, keys, on_row, did, t2[-4:]
with ThreadPoolExecutor(8) as ex:
    for name, keys, on_row, did, t2 in ex.map(route_one, range(len(ROWS))):
        check('route: %s (%s)' % (name, keys), on_row, 'not lit')
        check('route: %s: OK does it' % name, did, t2)
for name, item, kind, keys in ROWS:
    if kind == 'tog':
        st = tempfile.mkdtemp(prefix='set2t')
        run(keys + ' OK OK', store=st)
        c = cfg_of(st)
        shutil.rmtree(st)
        check('route: %s: OK twice is as it was (saved)' % name, c and c[12 + si(item)] == FRESH[12 + si(item)])
# the moved rows are gone from their old places
for what, keys, gone in (('Power', at('Power', 3), ('Backlight', 'Boot Screen:')),
                         ('Battery', at('Battery', 2), ('Power Mode',)),
                         ('CG100+ (in Calculate\'s Settings now)', CG, ('Lowercase Letters', 'Answer Form', 'Unlimited Integers', 'Error Reasons', 'Exact ln and e'))):
    rc, out, err = run(keys, **({'SIM_ADVTEST': 1} if keys == CG else {}))
    t = ' | '.join(s for x, y, s in texts(err))
    check('route: %s no longer has %s' % (what, ', '.join(gone)), rc == 0 and t and not any(g in t for g in gone), t[-200:])

#--- 2. search --------------------------------------------------------------------------------------------------
rc, out, err = run('CATALOG ' + word('a'), SIM_SETLIST=1)
SETROWS = [l.split(' ', 1)[1].split('|') for l in err.splitlines() if l.startswith('SETROW ')]
check('search: settings_search lists %d settings' % len(SETROWS), len(SETROWS) >= 45, len(SETROWS))
# (settings.h's SA_ order)
SA = {n: k for k, n in enumerate(('Calculate', 'Equation', 'Distribution', 'Statistics', 'Graph&Table', 'Num Ineq', 'Recursion', 'Conic Graphs',
                                  '3D Graph', 'Dyna Graph', 'Spreadsheet', 'Financial', 'Geometry', 'Prob Sim'))}
SYSROUTE = {m: at(m, None if m in ('Language', 'Country', 'Capture Format') else 0) for m in MENU}
for m in ('Display', 'Power', 'Battery', 'CSV Format'): SYSROUTE.update({name: at(m, k) for k, name in enumerate(PAGES[m])})
POS = {}
# (upstream lists Geometry's, Conic Graphs', 3D Graph's, Dyna Graph's and Financial's rows only when little else is found, or by the app's name)
LATER = [r for r in SETROWS if r[2].replace(' Settings', '') in ('Geometry', 'Conic Graphs', '3D Graph', 'Dyna Graph', 'Financial')]
def search_one(row):
    i, label, where, at = int(row[0]), row[1], row[2], int(row[3])
    q = word(label)
    rc, out, err = run('CATALOG ' + q, SIM_SEARCHLOG=1)
    s = [l for l in err.splitlines() if l.startswith('SEARCH ')]
    ids = [int(x) for x in s[-1].rsplit(':', 1)[1].split()] if s else []
    if 0xE000 + i not in ids: return i, label, where, None, False, 'not listed for "%s"' % q
    p = ids.index(0xE000 + i)
    rc, out, err = run('CATALOG ' + q + ' DOWN' * p + ' EXE')
    if where.endswith(' Settings') and where[:-len(' Settings')] in SA:
        app = where[:-len(' Settings')]
        # the app's own SETTINGS key, DOWN to the row: the same list, scrolled the same, the same values
        # (settingstest's SIM_SETTINGS hook: that app's list from Calculate's SETTINGS key)
        rc2, out2, err2 = run('1 SETTINGS' + ' DOWN' * at, SIM_SETTINGS=SA[app])
        def pop(e):
            t = texts(e)
            k = max([j for j, (x, y, s) in enumerate(t) if s == 'Settings'] + [0])
            return t[k:]
        ok = lit(out, err, label) and pop(err) == pop(err2)
        return i, label, where, p, ok, 'not lit or not that list: %s / %s' % (pop(err)[:3], pop(err2)[:3])
    rc2, out2, err2 = run(SYSROUTE[label])
    return i, label, where, p, rc == 0 and out == out2, 'not the page the route opens'
with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(search_one, [r for r in SETROWS if r not in LATER]))
for i, label, where, p, ok, why in res:
    POS[(label, where)] = p
    check('search: "%s" (%s) row %s, EXE opens it' % (label, where, p if p is None else p + 1), ok, why)
check('search: every CG100+ setting is on the first two pages (10 rows) for its name',
      all(min([99] + [p for (l, w), p in POS.items() if l == n and p is not None]) < 10 for n, _, _, _ in ROWS), POS)
check('search: every setting of System is listed', all(n in [l for l, w in POS] for n in SYSROUTE if n not in ('Display', 'Power', 'Battery', 'CSV Format')), [n for n in SYSROUTE if n not in [l for l, w in POS]])
# from Calculate too (SHIFT CATALOG), coming back to Calculate after
rc, out, err = run('1 SHIFT CATALOG ' + word('grid') + ' EXE BACK')
check('search: from Calculate, a setting\'s list closes back to Calculate', rc == 0 and out == run('1')[1])
rc, out, err = run('1 SHIFT CATALOG ' + word('theme') + ' EXE BACK')
rc2, out2, err2 = run('1')
check('search: from Calculate, System > Display and BACK: Calculate again', rc == 0 and out == out2)
rc, out, err = run('CATALOG ' + word('theme') + ' EXE HOME')
rc2, out2, err2 = run('')
check('search: HOME on a page opened by search is HOME', rc == 0 and out == out2)
# a setup field's search (commands only) lists no setting
rc, out, err = run('1 SHIFT CATALOG ' + word('theme'), SIM_SEARCHLOG=1)
s = [l for l in err.splitlines() if l.startswith('SEARCH ')]
check('search: settings are listed after every other row', s and all(
    (lambda ids: ids == sorted(ids, key=lambda x: 0xE000 <= x < 0xF000))([int(x) for x in l.rsplit(':', 1)[1].split()]) for l in s))

#--- 3. old -----------------------------------------------------------------------------------------------------
OLD = open('set2_main.cfg', 'rb').read()
check('old: the fixture is main\'s (CG13, count %d: no Level)' % OLD[5], OLD[:4] == b'31GC' and OLD[5] == si('SI_LEVEL'))
want = {'SI_THEME': 1, 'SI_BOOTSTART': 1, 'SI_POWERMODE': 2, 'SI_LOWER': 0, 'SI_OFFANIM': 0, 'SI_BIGINT': 1, 'SI_REASONS': 1, 'SI_EXACTLOG': 1}
check('old: it holds what main\'s routes set', OLD[6] == 1 and all(OLD[12 + si(k)] == v for k, v in want.items()),
      {k: OLD[12 + si(k)] for k in want})
st = tempfile.mkdtemp(prefix='set2o')
rc, out, err = run(at('Display', 0), store=st, cfg=OLD)
t = [s for x, y, s in texts(err)]
check('old: System > Display shows Dark', 'Dark' in t, t)
rc, out, err = run(at('Power', 2), store=st)
check('old: ... and Power Mode Fast', 'Fast' in [s for x, y, s in texts(err)])
run(CG + ' OK DOWN OK OK OK', store=st, SIM_ADVTEST=1)        # Level: Advanced, then Student again: saved twice
c = cfg_of(st)
check('old: saved again, every old value kept (and Full Screen), Level Student',
      c and c[12:12 + OLD[5]] == OLD[12:12 + OLD[5]] and c[6] == 1 and c[12 + si('SI_LEVEL')] == 0 and c[5] == len(SI),
      [(SI[j], OLD[12 + j], c[12 + j]) for j in range(OLD[5]) if c and c[12 + j] != OLD[12 + j]][:5])
# each moved switch shows as it was saved: its frame is the frame of the same page with it set by the new route
def frame_of(keys, cfg):
    return run(keys, cfg=cfg)[1]
for name, item, kind, keys in ROWS:
    if kind != 'tog': continue
    old_v = OLD[12 + si(item)]
    mine = make_cfg({item: old_v}, full=0)
    a = frame_of(keys, make_cfg({kk: OLD[12 + si(kk)] for kk in want if kk != 'SI_THEME'}, full=0, count=si('SI_LEVEL')))
    b = frame_of(keys, make_cfg({kk: OLD[12 + si(kk)] for kk in want if kk != 'SI_THEME'}, full=0))
    check('old: %s shows %s from a file without Level' % (name, 'On' if old_v else 'Off'), a and a == b)
shutil.rmtree(st)
rc, out, err = run('1 ' + ' '.join(['ALPHA', 'XTT']), cfg=OLD)
check('old: Lowercase Letters off is still off (ALPHA A is A)', any(s == 'A' or s.startswith('A') for x, y, s in texts(err)) or 'SHOWN' not in last(err))

#--- 4. level ---------------------------------------------------------------------------------------------------
st = tempfile.mkdtemp(prefix='set2l')
rc, out, err = run(CG + ' OK', store=st, SIM_ADVTEST=1)
t = [s for x, y, s in texts(err)]
check('level: OK on Level: Casio\'s popup "Level:" Student, Advanced, Student checked', t[-3:] == ['Level:', 'Student', 'Advanced'], t[-4:])
rc, out, err = run(CG + ' OK DOWN OK', store=st, SIM_ADVTEST=1)
c = cfg_of(st)
check('level: Advanced picked: saved (1) and shown', c and c[12 + si('SI_LEVEL')] == 1 and 'Advanced' in [s for x, y, s in texts(err)])
ADV = c
rc, out, err = run(CG + ' OK OK', store=st, SIM_ADVTEST=1)
c = cfg_of(st)
check('level: Student picked again: saved (0) and shown', c and c[12 + si('SI_LEVEL')] == 0 and 'Student' in [s for x, y, s in texts(err)])
STU = c
shutil.rmtree(st)
check('level: the two files differ only in Level', ADV and STU and [j for j in range(96) if ADV[j] != STU[j] and j < 92] == [12 + si('SI_LEVEL')])
rc, out, err = run(CG, SIM_ADVTEST=1)
t = [s for x, y, s in texts(err)]
check('level: with something to add, a line under Level says what', 'Advanced adds: Test entry' in t and t.index('Advanced adds: Test entry') == t.index('Student') + 1, t[:6])
rc, out, err = run(CG)
check('level: with nothing to add (today), no Level row and no line', not any(s == 'Level' or s.startswith('Advanced adds') for s in [s for x, y, s in texts(err)]))
# Advanced changes nothing: opt1test's corpus, the same screens key by key with Level Student and Advanced
pb = open('perfbench.py').read().split('\nSIM = ')[0]
ns = {'__file__': os.path.abspath('perfbench.py')}
exec(compile(pb, 'perfbench.py', 'exec'), ns)
seqs = [(s[0], s[2] + ' ' + s[3]) for s in ns['SEQ']]
for l in open('opt1_corpus.txt'):
    n, k = l.rstrip('\n').split(' ', 1)
    seqs.append((n, k))
def hashes(keys, cfg):
    st = tempfile.mkdtemp(prefix='set2h')
    open(os.path.join(st, 'CG100P.CFG'), 'wb').write(cfg)
    e = dict(os.environ, SIM_APP='os', SIM_COST='1', SIM_STORE=st)
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_LOWER', 'SIM_SLOW', 'SIM_TEXTLOG', 'SIM_THEME', 'SIM_FULL'): e.pop(k, None)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=600)
    shutil.rmtree(st, ignore_errors=True)
    return [l.split()[12] for l in p.stderr.decode('latin1').splitlines() if l.startswith('COST ') and len(l.split()) > 12]
def same(seq):
    n, keys = seq
    a, b = hashes(keys.strip(), STU), hashes(keys.strip(), ADV)
    bad = [i for i in range(max(len(a), len(b))) if i >= len(a) or i >= len(b) or a[i] != b[i]]
    if bad and n == 'theme':     # (its route shows the Level row: those screens may differ by its value alone)
        bad = [i for i in bad if 'Level' not in [s for x, y, s in texts(run(' '.join(keys.split()[:i - (len(a) - len(keys.split()))  + 1]), cfg=ADV)[2])]]
    return n, len(a), bad
with ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) // 2)) as ex:
    rs = list(ex.map(same, seqs))
for n, k, bad in rs:
    check('level: Advanced = Student: %s (%d screens)' % (n, k), k > 0 and not bad, bad[:5])
csrc = open('../src/advanced.c').read()
check('level: cg_advanced() is the extras and Level Advanced', re.search(r'return os_extras && set_v\[SI_LEVEL\] == 1;', csrc) is not None)
users = sorted(f for f in os.listdir('../src') if f.endswith(('.c', '.h')) and 'SI_LEVEL' in open('../src/' + f, encoding='latin1').read())
check('level: only settings, System and advanced.c know SI_LEVEL (no Student screen reads it)', users == ['advanced.c', 'settings.c', 'settings.h', 'sysapp.c'], users)
check('level: only giac() asks cg_advanced() (the command, and its row in CATALOG)',
      sorted(f for f in os.listdir('../src') if f.endswith('.c') and f != 'advanced.c' and 'cg_advanced()' in open('../src/' + f, encoding='latin1').read())
      == ['cas_cmd.c', 'catalog.c'])

#--- 5. casio ---------------------------------------------------------------------------------------------------
# SYS2: System has CG100+'s own look with the extras on (SYS3: and its own tree), but every value and row of Casio's is there
OLDMENU = {'Reset', 'Version', 'Language', 'Country', 'Display Settings', 'Power Properties', 'Battery Settings', 'CSV Format', 'Capture Format', 'User Name'}
RENAMED = {'Display Settings', 'Power Properties', 'Battery Settings', 'Backlight', 'Language', 'Country', 'Capture Format', 'System Manager'}
for what, keys, old in (('Display', at('Display', 0), [4]), ('Power', at('Power', 0), [5]), ('Battery', at('Battery', 0), [6]), ('Language', at('Language'), [2]),
                        ('Country', at('Country'), [3]), ('CSV Format', at('CSV Format', 0), [7]), ('Capture Format', at('Capture Format'), [8]),
                        ('Version', at('Version', 0), [1]), ('Reset', at('Reset', 0), [0])):
    a = [s for x, y, s in texts(run(keys)[2])] + ([s for x, y, s in texts(run(at('Display', 0))[2])] if what == 'Power' else [])
    b = [s for k in old for x, y, s in texts(run('TAN' + ' DOWN' * k + ' OK', SIM_VANILLA=1)[2])]
    b = [s for s in b if s.rstrip(':') not in RENAMED and s not in OLDMENU]
    miss = [t for t in b if t not in a and t.rstrip(':') not in a]
    check('casio: %s with CG100+ on has every text of the plain OS\'s page' % what, a and b and not miss, (miss, a))
    c = texts(run(keys)[2])
    check('casio: %s: the title at the left, rows from x 18' % what, c and c[0][0] == 0 and any(x == 18 for x, y, s in c[1:]), c[:3])
rc, out, err = run('TAN UP', SIM_VANILLA=1)
check('casio: with the extras off, no CG100+ row (UP is User Name)', lit(out, err, 'User Name') and 'CG100+' not in [s for x, y, s in texts(err)])

#--- 6. size ----------------------------------------------------------------------------------------------------
g3a = '../CGOS.g3a'
if os.path.exists(g3a):
    check('size: CGOS.g3a %d bytes, under 3 MiB' % os.path.getsize(g3a), os.path.getsize(g3a) < 3 * 1024 * 1024)

#--- previews ---------------------------------------------------------------------------------------------------
if '--previews' in sys.argv:
    from PIL import Image
    import io
    out_dir = os.path.expanduser('~/dev/cg100/spec/set2')
    os.makedirs(out_dir, exist_ok=True)
    shots = [('01-system-manager-top', 'TAN'), ('02-system-manager-end', 'TAN UP'),
             ('07-power-mode-popup', at('Power', 2) + ' OK'), ('08-theme-picker', at('Display', 0) + ' OK'),
             ('09-display', at('Display', 0)), ('10-power', at('Power', 0)), ('11-battery', at('Battery', 0)), ('12-calculate-settings', '1 SETTINGS UP'),
             ('13-search-theme', 'CATALOG ' + word('theme')), ('14-search-level', 'CATALOG ' + word('level')),
             ('15-search-decimal-places', 'CATALOG ' + word('decimal places')), ('16-search-grid-opened', 'CATALOG ' + word('grid') + ' EXE')]
    for theme in ('light', 'dark'):
        for name, keys in shots:
            rc, out, err = run(keys, SIM_THEME=theme) if theme == 'dark' else run(keys)
            if out: Image.open(io.BytesIO(out)).convert('RGB').save(os.path.join(out_dir, '%s-%s.png' % (name, theme)))
    print('previews: %d PNGs in %s' % (2 * len(shots), out_dir))

print('set2test: passed %d of %d' % (passed, total))
