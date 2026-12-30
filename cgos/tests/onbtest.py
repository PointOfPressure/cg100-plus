#!/usr/bin/env python3
r"""V1ONB: CG100+'s welcome tour (REPORT-v1onb.md, src/onboard.c).

Sayer, 17 Dec 22:38: "we should prolly have an onboarding screen". Seven pages (V110EDEXCEL: the exam board), shown once, the first
time CG100+ starts after it is installed or updated (SI_WELCOME in CG100P.CFG), never with the extras
off; opened again from the Help page (OK) and from search. Every other suite starts at HOME: the
simulator counts the tour as shown unless SIM_ONBOARD=1 (then it keeps what was saved).

1. first     a first start (no CG100P.CFG) opens the tour on page 1; a CG100P.CFG from before the tour
             (fewer values, or the old 12-byte CG12) shows it too; one with the flag set does not
2. pages     the seven titles in order (RIGHT, OK and EXE go on, LEFT back, LEFT on page 1 stays); the
             page dots light the page shown; every row ends inside the screen (normal and Full
             Screen); the giac rows only in a giac build (sim-giac when run.sh built it)
2b. six      with CGSUBJ.TXT, the installer's answers: six pages, their dots, LEFT and RIGHT, never the question (V200ONEASK)
3. skip      BACK on every page and HOME leave for HOME, the same frame as a start without the tour;
             OK on every page ends on HOME too (the last page's Start is lit first)
4. once      the flag is saved when the tour is left any way; the next start goes straight to HOME
5. choices   the last page, the settings in groups: Power Mode (popup, saved), Start in CG100+ (switch, saved, the
             loader's CUSTART.BIN written), Theme (the picker, saved), Full Screen; the rest is in v200onbtest.py
6. reopen    HOME's TOOLS and System > CG100+ open the tour, and it leaves them as they were; Help is a setting, off; search on HOME and in Calculate: welcome, tour, getting started... list
             "Welcome Tour" first and OK opens it; questions' words never list it
7. vanilla   the extras off: never shown (the frame is vanilla HOME's), no Help, no search row
8. frames    every page and the Help page against tests/onb_ref/ (--update writes them)
9. emulator the calculator builds in cgemu on Casio's OS: the first start's tour and last page pixel for pixel as the
             simulator's; Exit CG100+ and start again: HOME (the flag read back); the giac build's page 3
    python3 tests/onbtest.py [-v] [--update] [--previews]   --previews: PNGs in docs/shots/v1onb/"""
import os, re, sys, struct, subprocess, tempfile, shutil, io
import emustore, partfiles
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
SIM = '../sim/build/sim'
SIMG = '../sim/build/sim-giac'
V = '-v' in sys.argv
UPDATE = '--update' in sys.argv
PREVIEWS = '--previews' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))


def sim(keys, app='os', extra=None, binary=SIM):
    env = dict(os.environ, SIM_APP=app, SIM_RAD='1', SIM_TEXTLOG='1', SIM_TEXTW='1', SIM_SLOW='1')
    for k in ('SIM_VANILLA', 'SIM_STORE', 'SIM_THEME', 'SIM_FULL', 'SIM_PANEL', 'SIM_FRAMEDIR', 'SIM_CLOCKLOG',
              'SIM_PAUSELOG', 'SIM_BATT', 'SIM_OSHOOK', 'SIM_LOWER', 'SIM_ADVANCED', 'SIM_SEARCHLOG', 'SIM_ONBOARD', 'SIM_FULLDEF', 'SIM_LINES', 'SIM_SMOOTHTEXT'):
        env.pop(k, None)
    env.update(extra or {})
    p = subprocess.run([binary] + keys.split(), env=env, capture_output=True, timeout=300)
    return p.stdout, p.stderr.decode('latin1')


def last(err):
    i = err.rfind('\nKEY ')
    return err[i:] if i >= 0 else err


def texts(err):
    return [(int(a), int(b), c) for a, b, c in (l.split(' ', 3)[1:] for l in last(err).splitlines()
            if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4)]


def words(err):
    return [s for _, _, s in texts(err)]


def rights(err):
    return [int(l.split()[3]) for l in last(err).splitlines() if l.startswith('TEXTW ')]


def ppm(out):
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', out)
    return (int(m.group(1)), int(m.group(2)), out[m.end():]) if m else (0, 0, b'')


def pixel(out, x, y):
    w, h, d = ppm(out)
    i = 3 * (w * y + x)
    return tuple(d[i:i + 3]) if 0 <= x < w and 0 <= y < h else None


def same_frame(path, out):
    """a reference PNG and a simulator frame: every pixel"""
    from PIL import Image
    w, h, d = ppm(out)
    im = Image.open(path).convert('RGB')
    return im.size == (w, h) and im.tobytes() == d


def png(out, path):
    from PIL import Image
    w, h, d = ppm(out)
    Image.frombytes('RGB', (w, h), d).save(path)


AK = ['XTT', 'FRAC', 'SQRT', 'POW', 'SQUARE', 'EXP', 'COMMA', 'SIN', 'COS', 'TAN', 'LPAR', 'RPAR', '7', '8', '9', '4', '5',
      '6', 'MUL', 'DIV', '1', '2', '3', 'PLUS', 'MINUS', '0']


def word(s):
    ws = re.findall(r'[a-z]+', s.lower())
    return ' DOT '.join(' '.join(AK[ord(c) - 97] for c in w) for w in ws)


_enum = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
SI = re.findall(r'\bSI_\w+', _enum[_enum.index('SI_ANGLE'):_enum.index('SI_COUNT\n')])
WEL, PM, BS, TH = SI.index('SI_WELCOME'), SI.index('SI_POWERMODE'), SI.index('SI_BOOTSTART'), SI.index('SI_THEME')
HQ = SI.index('SI_HOMEQ')     # V102: Question on HOME, the 5th choice, On unless switched off
VERSION = int(re.search(r'#define ONB_VERSION (\d+)', open('../src/onboard.h').read()).group(1))


def file_of(st, name):
    f = os.path.join(st, name)
    return open(f, 'rb').read() if os.path.exists(f) else None


def make_cfg(base, values, count=None):
    """a CG100P.CFG as settings.c writes it (set2test's make_cfg)"""
    b = bytearray(base)
    for k, v in values.items():
        b[12 + k] = v
    if count is not None:
        b[5] = count
    s = 0x5a
    for x in b[:92]:
        s = (s * 31 + x) & 0xffffffff
    b[92:96] = struct.pack('<I', s)
    return bytes(b)


def fresh(keys, cfg=None, extra=None, app='os', binary=SIM):
    """a start with the tour not yet shown (SIM_ONBOARD=1) in a store of its own; (frame, log, CFG after)"""
    with tempfile.TemporaryDirectory() as st:
        if cfg is not None:
            open(os.path.join(st, 'CG100P.CFG'), 'wb').write(cfg)
        out, err = sim(keys, app, dict(extra or {}, SIM_STORE=st, SIM_ONBOARD='1'), binary)
        return out, err, file_of(st, 'CG100P.CFG'), file_of(st, 'CUSTART.BIN')


TITLES = ['Welcome to CG100+', 'Keys that matter', 'Solve a Question', 'Also new in 2.0.0', "Casio's own screens",
          'What do you study?', 'Make it yours']        # V200SUBJ: the subjects and their boards, a page of its own (v200subjtest.py)
TO = [' '.join(['RIGHT'] * i) for i in range(7)]
TOO = ' '.join(['OK'] * 6)                                         # OK alone to the last page (V200UX: Next is lit first on the subjects' page)
NEW = {'SIM_SUBJ': 'fresh'}                                        # ... as somebody who leaves the subjects as they are: A-level Maths, no icons
HOME_FRAME = sim('', extra=dict(NEW, SIM_HOMEQ='0'))[0]            # HOME at start, the tour counted as shown (as every suite)
HOME_ON = sim('', extra=NEW)[0]
HOME_END = sim('UP', extra=dict(NEW, SIM_HOMEQ='0'))[0]            # ... its last row, which shows if Question is there
HOME_END_ON = sim('UP', extra=NEW)[0]
VHOME = sim('', extra={'SIM_VANILLA': '1'})[0]
W_SCREEN = 384


def title_of(err):
    """the tour's page shown last (its blue title; y 24, or 20 in Full Screen), None when none"""
    t = [s for x, y, s in texts(err) if s in TITLES and y in (20, 24)]
    return t[-1] if t else None


# 1. first ------------------------------------------------------------------------------------
out, err, cfg, _ = fresh('')
check('first: a first start opens the tour, page 1', title_of(err) == TITLES[0], title_of(err))
check('first: the tour is over HOME (nothing of HOME drawn first)', out != HOME_FRAME)
out, err, cfg_after, _ = fresh('BACK')
check('first: the flag is saved (BACK)', cfg_after is not None and cfg_after[12 + WEL] == VERSION,
      cfg_after and cfg_after[12 + WEL])
base = cfg_after
old = make_cfg(base, {WEL: 0}, count=WEL)            # a file from before the tour: its values stop before SI_WELCOME
_, err, c2, _ = fresh('', old)
check('first: a CG100P.CFG from an older CG100+ shows it', title_of(err) == TITLES[0], title_of(err))
_, err, c3, _ = fresh('', make_cfg(base, {WEL: 1, PM: 2}, count=WEL))
check('first: ... whatever its last byte held (not read past its count)', title_of(err) == TITLES[0])
_, err, c4, _ = fresh('BACK', old)
check('first: an update keeps the older file\'s settings', c4 is not None and c4[12 + PM] == old[12 + PM] and c4[12 + WEL] == VERSION)
cg12 = struct.pack('<I', 0x43473132) + bytes([0, 0, 0, 0, 0, 0, 0, 0])
_, err, _, _ = fresh('', cg12)
check('first: an old CG12 file shows it', title_of(err) == TITLES[0], title_of(err))
o5, err, _, _ = fresh('', make_cfg(base, {WEL: VERSION}))
check('first: a file with the flag set does not', o5 == HOME_FRAME and title_of(err) is None, title_of(err))
o6, err = sim('', extra=dict(NEW, SIM_HOMEQ='0'))
check('first: the other suites\' start (no SIM_ONBOARD): HOME', title_of(err) is None and o6 == HOME_FRAME)

# 2. pages -----------------------------------------------------------------------------------
frames = {}
for i in range(7):
    for how, keys in (('RIGHT', TO[i]), ('OK', TOO if i == 6 else TO[i].replace('RIGHT', 'OK')), ('EXE', (TOO if i == 6 else TO[i]).replace('RIGHT', 'EXE').replace('OK', 'EXE'))):
        if how != 'RIGHT' and i == 0:
            continue
        out, err, _, _ = fresh(keys)
        check('pages: %s x%d shows page %d, %s' % (how, i, i + 1, TITLES[i]), title_of(err) == TITLES[i], title_of(err))
        if how == 'RIGHT':
            frames[i] = (out, err)
            r = rights(err)
            check('pages: page %d: every row ends inside the screen' % (i + 1), r and max(r) <= W_SCREEN - 4, max(r or [0]))
            # the dots: 7 of them, 12 px a step, centred, the page shown a blue pill 14 wide (onboard.c)
            x0 = 8 if i >= 5 else (W_SCREEN - (7 * 12 + 8)) // 2     # V110FIXES: the last two pages: on the left, Next and Start are in the middle
            xs = [x0 + 12 * k + (8 if k > i else 0) for k in range(7)]
            px = [pixel(out, xs[k] + (6 if k == i else 2), 194 + 6 + 2) for k in range(7)]
            blue = [p is not None and p[2] > 200 and p[0] < 60 for p in px]
            if i == 5: check('pages: page 6, Next lit: how to change a subject is where the dots were (CRITHOMEFIX)', not any(blue) and [w.strip() for w in words(err)][-2:] == ['UP', 'Change'], (px, words(err)))
            else: check('pages: page %d: its dot lit, the others grey' % (i + 1), blue == [k == i for k in range(7)], px)
for i in range(1, 7):
    _, err, _, _ = fresh(TO[i] + ' LEFT')
    check('pages: LEFT on page %d goes to page %d' % (i + 1, i), title_of(err) == TITLES[i - 1], title_of(err))
_, err, _, _ = fresh('LEFT')
check('pages: LEFT on page 1 stays', title_of(err) == TITLES[0])
_, err, _, _ = fresh(TO[6] + ' RIGHT')
check('pages: RIGHT on the last page stays', title_of(err) == TITLES[6])
for i in range(7):
    out, err, _, _ = fresh(TO[i], extra={'SIM_FULL': '1'})
    w = ppm(out)[0]
    r = rights(err)
    check('pages: Full Screen page %d: its title, rows inside' % (i + 1), title_of(err) == TITLES[i] and r and max(r) <= w - 4, (title_of(err), max(r or [0]), w))
check('pages: no giac rows without giac', not any('giac' in s for s in words(frames[2][1])))
check('pages: page 2 names the keys that matter', all(any(k == s for s in words(frames[1][1]))
      for k in ('HOME', 'CATALOG', 'SHIFT', 'ALPHA', 'TOOLS', 'FORMAT')))
check("pages: page 5 says how to leave CG100+ for Casio's screens", any('Leave CG100+' in s for s in words(frames[4][1]))
      and any('Plain Casio' in s for s in words(frames[4][1])))
if os.path.exists(SIMG):
    _, eg, _, _ = fresh(TO[2], binary=SIMG)
    check('pages: a giac build says what giac does', any('giac' in s for s in words(eg)), words(eg))
    r = rights(eg)
    check('pages: a giac build: its rows inside', r and max(r) <= W_SCREEN - 4, max(r or [0]))

# 2b. six pages: "What do you study?" was answered in the installer (V200ONEASK) -------------------
ANSWERS = b'CG100+ subjects 1\r\nmaths=edexcel\r\n'


def told(keys, extra=None):
    with tempfile.TemporaryDirectory() as st:
        open(os.path.join(st, 'CGSUBJ.TXT'), 'wb').write(ANSWERS)
        out, err = sim(keys, 'os', dict(extra or {}, SIM_STORE=st, SIM_ONBOARD='1'))
        return out, err, file_of(st, 'CG100P.CFG')


SIX = [t for t in TITLES if t != 'What do you study?']
for how in ('RIGHT', 'OK', 'EXE'):
    got = [title_of(told(' '.join([how] * i))[1]) for i in range(6)]
    check('six: %s goes through six pages' % how, got == SIX, got)
for i in range(6):
    out, err, _ = told(' '.join(['RIGHT'] * i))
    x0, y = 8 if i == 5 else (W_SCREEN - (6 * 12 + 8)) // 2, 194 + 6 + 2
    xs = [x0 + 12 * k + (8 if k > i else 0) for k in range(7)]
    px = [pixel(out, xs[k] + (6 if k == i else 2), y) for k in range(6)]
    blue = [q is not None and q[2] > 200 and q[0] < 60 for q in px]
    grey = [q is not None and q[0] == q[2] and 100 < q[0] < 160 for q in px]
    end = pixel(out, xs[6] + 2, y)
    check('six: page %d: six dots, its own lit' % (i + 1), blue == [k == i for k in range(6)] and grey == [k != i for k in range(6)] and end is not None and min(end) >= 248, (px, end))
got = [title_of(told(' '.join(['RIGHT'] * 5 + ['LEFT'] * i))[1]) for i in range(7)]
check('six: LEFT goes back through them, and stays on page 1', got == SIX[::-1] + SIX[:1], got)
out, err, cfg = told('OK OK OK OK OK OK')
check('six: OK on every page ends on HOME', out == HOME_FRAME and cfg and cfg[12 + WEL] == VERSION, title_of(err))
check('six: nothing of the question is drawn on the way', 'What do you study?' not in err)

# 3. skip ------------------------------------------------------------------------------------
for i in range(7):
    out, err, cfg, _ = fresh((TO[i] + ' BACK').strip())
    check('skip: BACK on page %d: HOME' % (i + 1), out == HOME_FRAME and cfg and cfg[12 + WEL] == VERSION)
    out, err, cfg, _ = fresh((TO[i] + ' HOME').strip())
    check('skip: HOME on page %d: HOME' % (i + 1), out == HOME_FRAME and cfg and cfg[12 + WEL] == VERSION)
out, err, cfg, _ = fresh(TOO + ' OK')
check('skip: OK on every page ends on HOME (Start lit first)', out == HOME_FRAME and cfg and cfg[12 + WEL] == VERSION)
out, err, cfg, _ = fresh((TOO + ' OK').replace('OK', 'EXE'))
check('skip: EXE the same', out == HOME_FRAME)
out, err, _, _ = fresh('BACK 1')
check('skip: HOME works after it (1 opens Calculate)', out != HOME_FRAME and title_of(err) is None)

# 4. once ------------------------------------------------------------------------------------
for how in ('BACK', 'HOME', TOO + ' OK', TO[3] + ' BACK'):
    with tempfile.TemporaryDirectory() as st:
        e = {'SIM_STORE': st, 'SIM_ONBOARD': '1'}
        _, e1 = sim(how, extra=e)
        o2, e2 = sim('', extra=e)
        o3, e3 = sim('', extra=e)
        check('once: left with %s, the next two starts go straight to HOME' % how,
              'Welcome to CG100+' in e1 and o2 == HOME_FRAME and o3 == HOME_FRAME and title_of(e2) is None)

# 5. choices: the last page: the settings in five groups (V200ONB; tests/v200onbtest.py goes through all of them) -------------
def group(n, more=''):
    return (TO[6] + ' DOWN' * n + ' OK ' + more).strip()


GROUPS = ['Look', 'Movement', 'Cursor', 'Typing and Reading', 'Extras']
_, err, _, _ = fresh(TO[6])
t = words(err)
check('choices: the five groups and Start', all(k in t for k in GROUPS + ['Start']), t)
check('choices: Start lit first, and one line says that it can wait', any('now or in System' in s for s in t), t)
out, err, cfg, _ = fresh(TO[6] + ' OK')
check('choices: Question on HOME is On unless switched off (HOME has the cell)', out == HOME_ON and (cfg is None or cfg[12 + HQ] == 1), cfg and cfg[12 + HQ])
_, err, _, _ = fresh(TO[6] + ' DOWN')
check('choices: DOWN from Start goes round to Look, and says what is in it', any(s.startswith('Theme, Full Screen') for s in words(err)), words(err))
out, err, cfg, _ = fresh(group(5, 'OK HOME UP'))
check('choices: Question on HOME OK: Off, saved, HOME is without the cell', cfg and cfg[12 + HQ] == 0 and out == HOME_END and out != HOME_END_ON, cfg and cfg[12 + HQ])
out, err, cfg, _ = fresh(group(5, 'OK OK HOME'))
check('choices: ... OK again: On', cfg and cfg[12 + HQ] == 1 and out == HOME_ON)
out, err, cfg, _ = fresh(group(5, 'DOWN DOWN DOWN OK'))
check('choices: OK on Power Mode opens its choices', 'Power Mode:' in words(err) and 'Fast' in words(err), words(err))
out, err, cfg, _ = fresh(group(5, 'DOWN DOWN DOWN OK DOWN OK'))       # (the list opens on Normal: CRITHOMEFIX)
check('choices: Fast picked: saved', cfg and cfg[12 + PM] == 2, cfg and cfg[12 + PM])
check('choices: ... shown on the page', 'Fast' in words(err), words(err))
out, err, cfg, _ = fresh(group(5, 'DOWN DOWN DOWN OK BACK'))
check('choices: BACK in the Power Mode popup: the group, Normal kept', 'Extras' in words(err) and (cfg is None or cfg[12 + PM] == 1))
out, err, cfg, cs = fresh(group(5, 'UP OK'))
check('choices: Start in CG100+ OK: On, saved, the start file written', cfg and cfg[12 + BS] == 1 and cs is not None and cs.startswith(b'CUSTART1'), (cfg and cfg[12 + BS], cs))
out, err, cfg, cs = fresh(group(5, 'UP OK OK'))
check('choices: ... OK again: Off, no file', cfg and cfg[12 + BS] == 0 and cs is None)
out, err, cfg, _ = fresh(group(1, 'OK'))
check('choices: OK on Theme opens the picker', title_of(err) != TITLES[6] and 'Theme' in words(err), words(err))
out, err, cfg, _ = fresh(group(1, 'OK RIGHT OK'))
check('choices: a theme picked: saved, back in the group', cfg and cfg[12 + TH] != 0 and 'Look' in words(err), (cfg and cfg[12 + TH], words(err)))
out, err, cfg, _ = fresh(group(1, 'OK BACK BACK'))
check('choices: BACK in the picker, BACK: the groups, Light kept', (cfg is None or cfg[12 + TH] == 0) and title_of(err) == TITLES[6])
out, err, cfg, _ = fresh(group(1, 'OK HOME'))
check('choices: HOME in the picker: HOME, the flag saved', out == HOME_FRAME and cfg and cfg[12 + WEL] == VERSION)

# every row of every group, in Casio's frame and in Full Screen: what it is stands under it (the cursor's have their example there), all inside
SHOWN = {1: ['Theme', 'Full Screen', 'Power-off', 'Start-up', 'Behind Menus'], 2: ['Opening Animations', 'Selector Animation', 'Animation Speed'],
         3: ['Smooth Cursor', 'Blink', 'Shape'], 4: ['Key Repeat', 'Menu Numbers', 'Text Size', 'Large Text', 'Colour-blind Safe'],
         5: ['Question on HOME', 'CG100+ Help', 'Graph Lines', 'Power Mode', 'Start in CG100+']}
for n, names in SHOWN.items():
    for k, name in enumerate(names):
        for full in ('', '1'):
            _, err, _, _ = fresh(group(n, 'DOWN ' * k), extra=dict({'SIM_ANIMDEF': '1'}, **({'SIM_FULL': full} if full else {})))
            r, ts = rights(err), texts(err)
            hint = [s for x, y, s in ts if 165 <= y <= 180 and x < 60]
            check('choices: %s, %s%s: its line, inside the screen, over the keys' % (GROUPS[n - 1], name, ' (Full Screen)' if full else ''),
                  name in words(err) and (n == 3 or len(hint) == 1) and r and max(r) <= (392 if full else W_SCREEN - 4) and any(s.strip() == 'Start' for s in words(err)), (hint, max(r or [0]), words(err)))

# V110FIXES (Sayer, 21 Dec): Full Screen is a choice, On for a new setup (no CG100P.CFG), an existing file's value kept
FD = {'SIM_FULLDEF': '1'}
FHOME = sim('', extra=dict(NEW, SIM_HOMEQ='0', SIM_FULL='1'))[0]
out, err, cfg, _ = fresh(group(1), extra=FD)
check('full: a new setup starts in Full Screen, the row under Theme', [w for w in words(err) if w in ('Theme', 'Full Screen')] == ['Theme', 'Full Screen'], words(err))
out, err, cfg, _ = fresh(TO[6] + ' OK', extra=dict(FD, SIM_PANEL='1'))
check('full: Start keeps it On: saved, HOME in Full Screen', cfg and cfg[6] == 1 and out == FHOME, cfg and cfg[6])
out, err, cfg, _ = fresh(group(1, 'DOWN OK HOME'), extra=dict(FD, SIM_PANEL='1'))
check('full: OK on it: Off, saved, HOME in Casio\'s frame', cfg and cfg[6] == 0 and out == sim('', extra=dict(NEW, SIM_HOMEQ='0', SIM_PANEL='1'))[0], cfg and cfg[6])
_, _, cfg2, _ = fresh(group(1, 'DOWN OK OK HOME'), extra=FD)
check('full: OK twice: On', cfg2 and cfg2[6] == 1, cfg2 and cfg2[6])
off_cfg = cfg
out, err, cfg, _ = fresh('', cfg=off_cfg, extra=dict(FD, SIM_PANEL='1'))
check('full: an existing CG100P.CFG with it Off stays Off (no tour again)', title_of(err) is None and out == sim('', extra=dict(NEW, SIM_HOMEQ='0', SIM_PANEL='1'))[0])
out, err, cfg, _ = fresh('', cfg=cfg2, extra={'SIM_PANEL': '1'})
check('full: an existing CG100P.CFG with it On stays On', title_of(err) is None and out == FHOME)
o2, e2 = sim('TAN DOWN DOWN DOWN DOWN OK DOWN DOWN', extra=dict(FD, SIM_HOMEQ='0'))
check('full: the same setting is in System > Display Settings', 'Full Screen' in words(e2))

# 6. reopen ----------------------------------------------------------------------------------
_, err = sim('TOOLS 3')
check("reopen: HOME's TOOLS, 3: the tour", title_of(err) == TITLES[0], title_of(err))
_, err = sim('TOOLS 3 RIGHT RIGHT')
check('reopen: ... its pages', title_of(err) == TITLES[2])
CGP = 'TAN UP OK '                      # System > CG100+
_, err = sim(CGP + 'UP UP UP UP UP OK')
check('reopen: System > CG100+ > Welcome Tour', title_of(err) == TITLES[0], title_of(err))
o1, _ = sim(CGP + 'UP UP UP UP UP')
o2, err = sim(CGP + 'UP UP UP UP UP OK ' + TOO + ' DOWN DOWN OK BACK BACK')
check('reopen: ... a group opened in it, BACK, BACK: that page as it was, the same row lit', o1 == o2 and 'CG100+' in words(err), words(err))
o2, _ = sim(CGP + 'UP UP UP UP UP OK ' + TOO + ' OK')
check('reopen: ... Start: the same', o1 == o2)
# V200ONB: Help is a setting, off: no page, no row, and the tour doesn't speak of it (tests/v200onbtest.py has the rest)
o1, err = sim('SHIFT TOOLS', 'calc')
o2, _ = sim('', 'calc')
check('reopen: Help is off: SHIFT TOOLS does nothing in Calculate', o1 == o2, words(err))
_, err = sim('SHIFT TOOLS', 'calc', {'SIM_HELP': '1'})
check('reopen: ... on: its list, without the tour in it', 'CG100+ Help' in words(err) and 'Typing' in words(err) and not any('tour' in s for s in words(err)), words(err))
_, err, _, _ = fresh(TO[1])
check('reopen: the page of keys has no Help in it', not any('Help' in s for s in words(err)), words(err))
_, err, _, _ = fresh(TO[1], extra={'SIM_HELP': '1'})
check('reopen: ... but with Help on', any('Help' in s for s in words(err)), words(err))
for q in ('welcome', 'tour', 'getting started', 'getting', 'introduction', 'tutorial', 'guide'):
    _, err = sim('CATALOG ' + word(q))
    rows = [s for x, y, s in texts(err) if x == 44 and y > 70]       # (the list; HOME's cells are under it)
    check('reopen: search "%s" lists Welcome Tour first' % q, rows[:1] == ['Welcome Tour  System > CG100+'], rows[:4])
    _, err = sim('CATALOG ' + word(q) + ' OK')
    check('reopen: ... OK opens the tour', title_of(err) == TITLES[0], title_of(err))
# V110SEARCH: what HOME's search opens comes back to its list on BACK; BACK there is HOME
o, err = sim('CATALOG ' + word('welcome') + ' OK BACK', extra={'SIM_HOMEQ': '0'})
check('reopen: BACK from the tour opened in search: the search again', o == sim('CATALOG ' + word('welcome'), extra={'SIM_HOMEQ': '0'})[0])
o, err = sim('CATALOG ' + word('welcome') + ' OK BACK BACK', extra={'SIM_HOMEQ': '0'})
check('reopen: ... BACK again: HOME', o == sim('', extra={'SIM_HOMEQ': '0'})[0])
_, err = sim('SHIFT CATALOG ' + word('welcome'), 'calc')
check('reopen: Calculate\'s search lists it', any(s.startswith('Welcome Tour') for s in words(err)), words(err))
for q in ('tangent', 'solve', 'area', 'stationary points', 'normal distribution', 'differentiate', 'exam', 'theme', 'power',
          'new', 'newton', 'help', 'start', 'starting value'):
    _, err = sim('CATALOG ' + word(q))
    check('reopen: search "%s" does not list it' % q, 'Welcome Tour' not in words(err))

# 7. vanilla ---------------------------------------------------------------------------------
out, err, cfg, _ = fresh('', extra={'SIM_VANILLA': '1'})
check('vanilla: a first start is vanilla HOME, no tour', out == VHOME and title_of(err) is None)
check('vanilla: nothing saved for it', cfg is None or cfg[12 + WEL] == 0)
o1, _ = sim('1 SHIFT TOOLS OK', extra={'SIM_VANILLA': '1'})
o2, _ = sim('1 OK', extra={'SIM_VANILLA': '1'})
check('vanilla: no Help, so no tour (SHIFT TOOLS does nothing)', o1 == o2)
o1, err = sim('CATALOG ' + word('welcome'), extra={'SIM_VANILLA': '1'})
check('vanilla: no search on HOME, no row', 'Welcome Tour' not in words(err))

check('src: main.c shows the tour at start', 'onb_first_start();' in open('../src/main.c').read())

# 9. frames ----------------------------------------------------------------------------------
REF = 'onb_ref'
os.makedirs(REF, exist_ok=True)
shots = [('page%d' % (i + 1), TO[i], 'os', {'SIM_ONBOARD': '1'}) for i in range(7)]
shots += [('page7-look', TO[6] + ' DOWN OK', 'os', {'SIM_ONBOARD': '1'}),
          ('page1-fullscreen', '', 'os', {'SIM_ONBOARD': '1', 'SIM_FULL': '1'}),
          ('page2-dark', TO[1], 'os', {'SIM_ONBOARD': '1', 'SIM_THEME': 'dark'}),
          ('help-first', 'SHIFT TOOLS', 'calc', {'SIM_HELP': '1'}),
          ('search-welcome', 'CATALOG ' + word('welcome'), 'os', {})]
shots += [('six-page%d' % i, TO[i - 1], 'os', {'SIM_ONBOARD': '1', 'told': '1'}) for i in (1, 5, 6)]
shots += [('six-page5-fullscreen', TO[4], 'os', {'SIM_ONBOARD': '1', 'SIM_FULL': '1', 'told': '1'})]
for name, keys, app, extra in shots:
    with tempfile.TemporaryDirectory() as st:
        if extra.pop('told', None): open(os.path.join(st, 'CGSUBJ.TXT'), 'wb').write(ANSWERS)
        out, _ = sim(keys, app, dict(extra, SIM_STORE=st))
    f = os.path.join(REF, name + '.png')
    if UPDATE:
        png(out, f)
    check('frames: %s' % name, os.path.exists(f) and same_frame(f, out))
    if PREVIEWS:
        d = os.path.join(ROOT, 'docs', 'shots', 'v1onb')
        os.makedirs(d, exist_ok=True)
        png(out, os.path.join(d, name + '.png'))
if PREVIEWS and os.path.exists(SIMG):
    with tempfile.TemporaryDirectory() as st:
        out, _ = sim(TO[2], 'os', {'SIM_ONBOARD': '1', 'SIM_STORE': st}, SIMG)
    png(out, os.path.join(ROOT, 'docs', 'shots', 'v1onb', 'page3-giac-build.png'))


# 10. emulator -------------------------------------------------------------------------------
# the calculator builds themselves (SH-4) in cgemu on Casio's OS 02.20 (Sayer's dump, PRIVATE: nothing of it is
# committed), from an empty storage as a new user's: the first start shows the tour pixel for pixel as the simulator
# does; BACK, Exit CG100+ (HOME's TOOLS, 1), EXE on CG100+ in the Add-ins list starts it again: it reads the flag back
# from storage (big-endian, its own checksum) and goes straight to HOME. Needs what v1hwtest needs (else FAIL).
from concurrent.futures import ThreadPoolExecutor
VG = os.path.expanduser('~/dev/cg100/v1giac')
CGEMU, FLASH = os.path.join(VG, 'cgemu'), os.path.join(VG, 'flash-storage.bin')
MPM = os.path.expanduser('~/dev/cu-loader-v1hw/build/mpm.bin')
NORMAL, GIACB = os.path.join(ROOT, 'cgos', 'CGOS.g3a'), partfiles.GIAC
EOUT = os.path.join(HERE, 'out', 'onb')


def emu(name, keys, g3a, more=()):
    os.makedirs(EOUT, exist_ok=True)
    shot = os.path.join(EOUT, name + '.png')
    if os.path.exists(shot):
        os.remove(shot)
    emustore.cgemu(keys.split() + ['panel=' + shot], g3a, [(MPM, 'mpm.bin')] + list(more))
    return shot


def same_as_sim(shot, out):
    """the emulator's panel (396 x 224, the screen at 6, 4) against a simulator frame, every pixel (RGB565)"""
    from PIL import Image
    if not os.path.exists(shot) or not out:
        return False, 'no frame'
    w, h, d = ppm(out)
    e = Image.open(shot).convert('RGB')
    if (w, h) != e.size: e = e.crop((6, 4, 6 + w, 4 + h))
    q = lambda b: bytes(x >> 3 if i % 3 != 1 else x >> 2 for i, x in enumerate(b))
    a, b = q(e.tobytes()), q(Image.frombytes('RGB', (w, h), d).tobytes())
    n = sum(1 for i in range(0, len(a), 3) if a[i:i + 3] != b[i:i + 3])
    return n == 0, '%d pixels differ' % n


ready = all(os.path.exists(p) for p in (CGEMU, FLASH, MPM, NORMAL))
EMU = [('first', 'wait=1500', NORMAL), ('last', 'wait=1500 ' + TO[6], NORMAL),
       ('group', 'wait=1500 ' + group(5, 'DOWN DOWN'), NORMAL),
       ('again', 'wait=1500 BACK wait=1500 TOOLS wait=1500 1 wait=3000 EXE wait=4000', NORMAL),
       ('giac-page3', 'wait=1500 ' + TO[2], GIACB)]
if ready:
    os.makedirs(EOUT, exist_ok=True)
    ANSF = os.path.join(EOUT, 'CGSUBJ.TXT')
    open(ANSF, 'wb').write(ANSWERS)
    EMU += [('told-last', 'wait=1500 ' + TO[5], NORMAL, [(ANSF, 'CGSUBJ.TXT')]),
            ('told-again', 'wait=1500 BACK wait=6000 TOOLS wait=1500 1 wait=3000 EXE wait=4000 TOOLS wait=900 DOWN DOWN OK wait=1500 ' + TO[5], NORMAL, [(ANSF, 'CGSUBJ.TXT')])]
    with ThreadPoolExecutor(4) as ex:
        got = dict(zip([n for n, *_ in EMU], ex.map(lambda c: emu(*c), EMU)))
    FS = {'SIM_ONBOARD': '1', 'SIM_FULLDEF': '1', 'SIM_PANEL': '1'}       # V110FIXES: a new setup is in Full Screen
    sim1 = sim('', extra=FS)[0]
    ok, why = same_as_sim(got['first'], sim1)
    check('emulator: the calculator build\'s first start: the tour, as the simulator\'s page 1', ok, why)
    six = told(TO[5], {'SIM_FULLDEF': '1', 'SIM_PANEL': '1'})[0]
    ok, why = same_as_sim(got['told-last'], six)
    check('emulator: CGSUBJ.TXT there at the first start: the sixth page is the last, as the simulator\'s', ok, why)
    ok, why = same_as_sim(got['told-again'], six)
    check('emulator: ... started again, the tour from HOME\'s TOOLS: six pages still', ok, why)
    ok, why = same_as_sim(got['last'], sim(TO[6], extra=FS)[0])
    check('emulator: the last page, as the simulator\'s', ok, why)
    ok, why = same_as_sim(got['group'], sim(group(5, 'DOWN DOWN'), extra=FS)[0])
    check('emulator: a group of its settings, with the example of Graph Lines, as the simulator\'s', ok, why)
    # (V200COUNTRY: a new CG100+ takes the OS's country: International in this flash)
    ok, why = same_as_sim(got['again'], sim('', extra=dict(NEW, SIM_HOMEQ='0', SIM_FULL='1', SIM_COUNTRY='int'))[0])
    check('emulator: BACK, Exit CG100+, started again: HOME (the flag read back from storage)', ok, why)
    if os.path.exists(GIACB) and os.path.exists(SIMG):
        ok, why = same_as_sim(got['giac-page3'], sim(TO[2], extra=FS, binary=SIMG)[0])
        check('emulator: the giac build\'s page 3 (its giac rows), as sim-giac\'s', ok, why)
    else:
        check('emulator: the giac build\'s page 3', False, 'needs cgos/CGGIAC.CGP (tools/build-giac.sh) and sim-giac')
else:
    for n, *_ in EMU:
        check('emulator: %s' % n, False, 'needs %s' % ', '.join(p for p in (CGEMU, FLASH, MPM, NORMAL) if not os.path.exists(p)))

print('onbtest: passed %d of %d' % (passed, total))
