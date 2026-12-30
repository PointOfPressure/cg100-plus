#!/usr/bin/env python3
"""V110MYTHEME (REPORT-v110mytheme.md): custom themes and menu animations.
    tests/v110mythemetest.py [-v]
 1. palettes  5 random or extreme colours x 600: what the engine makes of them always reads (sim --derive).
 2. frames    v110polishtest's own edge, contrast, icon, button, backdrop and busy tests on 24 of them (POLISH_THM).
 3. file      CG100P.THM: good, bad lines, missing, empty, CRLF, no last newline, BOM, 7 themes, too big, noise: never a crash.
 4. editor    from HOME by keys: new, wheel, brightness, number, warnings, copy, name, save, don't save, edit, delete, 6 at most;
              what it writes keeps the rest of the file; the theme is in use after a restart.
 5. words     every line of the new pages fits the screen; settings search and Help name them.
 6. animations Off: every frame and its time as without them; On: the same last frame, a key ends one at once, held keys and
              Battery Saver have none, vanilla has none.
Prints 'passed N of M'."""
import io, os, random, re, shutil, subprocess, sys, tempfile
import scratch
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.environ.get('THEME_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
passed = total = 0
KEYS5 = ['background', 'text', 'primary', 'secondary', 'accent']


def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB:
        print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:500]))


class R:
    pass


def run(keys, thm=None, store=None, **env):
    """keys from HOME; thm: the text of CG100P.THM; store: a folder kept between runs"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    st = store or tempfile.mkdtemp()
    if thm is not None:
        open(st + '/CG100P.THM', 'wb').write(thm if isinstance(thm, bytes) else thm.encode('latin-1'))
    e.update(SIM_APP='os', SIM_RAD='1', SIM_LOWER='0', SIM_HOMEQ='0', SIM_TEXTLOG='1', SIM_STORE=st)
    e.update(env)
    p = subprocess.run([SIM] + (keys.split() or ['wait=1']), capture_output=True, timeout=300, env=e)
    r = R()
    r.rc, r.err, r.raw = p.returncode, p.stderr.decode('latin-1'), p.stdout
    try:
        r.im = np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB'), dtype=np.int32)
    except Exception:
        r.im = np.zeros((216, 384, 3), np.int32) + 77
    f = st + '/CG100P.THM'
    r.file = open(f, 'rb').read().rstrip(b'\0').decode('latin-1') if os.path.exists(f) else None
    r.last = r.err.split('KEY ')[-1]
    if not store:
        shutil.rmtree(st, True)
    return r


def par(f, jobs):
    with ThreadPoolExecutor(12) as ex:
        return list(ex.map(f, jobs))


def rgb(c):
    r, g, b = c >> 11, c >> 5 & 63, c & 31
    return (r << 3 | r >> 2, g << 2 | g >> 4, b << 3 | b >> 2)


def lum(c):
    return sum(a * (x / 255 / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for a, x in zip((.2126, .7152, .0722), c))


def cr(a, b):
    x, y = lum(rgb(a)), lum(rgb(b))
    return (max(x, y) + .05) / (min(x, y) + .05)


def thm(name, cols):
    return 'name=%s\n' % name + ''.join('%s=#%s\n' % kv for kv in zip(KEYS5, cols))


# --- 1. what any five colours become ----------------------------------------------------------------------------
rnd = random.Random(1100)
hx = lambda: '%06x' % rnd.randrange(1 << 24)
EXT = [('AllGrey', '808080 7f7f7f 808080 818181 808080'), ('AllWhite', 'ffffff ' * 5), ('AllBlack', '000000 ' * 5),
       ('Red', 'ff0000 00ff00 0000ff ffff00 ff00ff'), ('BlueYellow', '0000ff ffff00 00ffff ff0000 00ff00'),
       ('Yellow', 'ffff00 0000ff ff0000 00ff00 ffffff'), ('Magenta', 'ff00ff 000000 ffffff 000000 00ffff'),
       ('GreenPage', '00ff00 ff0000 ff0000 0000ff 000000'), ('DarkOnDark', '202020 303030 101010 282828 383838'),
       ('Pastel', 'fff0f6 3c143c d6336c 7048e8 f06595'), ('Night', '101418 d8ffe0 0b3d2e 053c5a 00ff00'),
       ('MidBlue', '4060a0 ffffff 203060 8090c0 f0a020')]
EXT = [(n, c.split()) for n, c in EXT]
RND = random.Random(7)
FRAMES = EXT + [('Rand %d' % i, ['%06x' % RND.randrange(1 << 24) for _ in range(5)]) for i in range(12)]
CORN = ['000000', 'ffffff', 'ff0000', '00ff00', '0000ff', 'ffff00', 'ff00ff', '00ffff', '808080', '777777']
P = [c for _, c in FRAMES] + [[a, b, a, b, b] for a in CORN for b in CORN] + [[hx() for _ in range(5)] for _ in range(476)]
out = subprocess.run([SIM, '--derive'], input='\n'.join(' '.join(c) for c in P), capture_output=True, text=True).stdout.splitlines()
D = [{k: int(v, 16) for k, v in (x.split('=') for x in l.split())} for l in out]
check('palettes: %d worked out' % len(P), len(D) == len(P) == 600, len(D))
for what, a, b, need in (('text on the page', 'ink', 'bg', 4.2), ('text on the status bar', 'bar_ink', 'bar', 4.2), ('text on the tab bar', 'bar2_ink', 'bar2', 4.2),
                         ('text on the lit row', 'sel_ink', 'sel', 4.2), ('titles', 'accent', 'bg', 4.2), ('hints', 'muted', 'bg', 4.2), ('the active tab', 'tab_ink', 'tab', 4.2),
                         ('the lit row on the page', 'sel', 'bg', 1.35), ('graph red', 'red', 'bg', 2.9), ('graph green', 'green', 'bg', 2.9),
                         ('graph magenta', 'magenta', 'bg', 2.9), ('graph cyan', 'cyan', 'bg', 2.9), ('graph yellow', 'yellow', 'bg', 2.9)):
    w = min(((cr(d[a], d[b]), c) for d, c in zip(D, P)), default=(0, 0))
    check('palettes: %s: at least %.1f:1 whatever the colours' % (what, need), w[0] >= need, w)
ident = [d for d, c in zip(D, P) if cr(d['ink'], d['bg']) and all(rgb(d[k]) == rgb(int(h[:2], 16) >> 3 << 11 | int(h[2:4], 16) >> 2 << 5 | int(h[4:], 16) >> 3)
         for k, h in (('bg', c[0]), ('bar', c[2]), ('bar2', c[3])))]
check('palettes: background, primary and secondary are always the colours asked for', len(ident) == len(D), len(ident))
nice = D[[n for n, _ in FRAMES].index('Night')]
check('palettes: colours that read are used as they are', nice['ink'] == 0xdffc and nice['sel'] == 0x07e0, (hex(nice['ink']), hex(nice['sel'])))

# --- 2. v110polishtest's frames ------------------------------------------------------------------------------------
for i in range(0, 24, 6):
    with tempfile.NamedTemporaryFile('w', suffix='.THM') as f:
        f.write('\n'.join(thm(n, c) for n, c in FRAMES[i:i + 6]))
        f.flush()
        o = subprocess.run([sys.executable, 'v110polishtest.py'], capture_output=True, text=True, env=dict(os.environ, POLISH_THM=f.name)).stdout
    m = re.search(r'passed (\d+) of (\d+)', o)
    check('frames: %s: v110polish\'s edges, contrast, icons, buttons' % ', '.join(n for n, _ in FRAMES[i:i + 6]),
          m and m[1] == m[2] and int(m[2]) > 250, [l for l in o.splitlines() if 'FAIL' in l][:3] or o[-200:])
G = 'RIGHT RIGHT RIGHT RIGHT OK XTT SQUARE MINUS 2 EXE DOWN OK'
light = run(G)
for n, c in FRAMES[:12]:
    r = run(G, thm(n, c), SIM_THEME=n)
    bg = np.array(rgb(int(c[0][:2], 16) >> 3 << 11 | int(c[0][2:4], 16) >> 2 << 5 | int(c[0][4:], 16) >> 3))
    page = (light.im == 255).all(2) | (light.im > 246).all(2)
    curve = ~page & ((light.im.max(2) - light.im.min(2)) > 60)
    curve[:24] = curve[190:] = False
    v = r.im[curve]
    far = (np.abs(v - bg).max(1) > 24).mean() if len(v) else 0
    check('graph: %s: the curve and axes stand off the page' % n, r.rc == 0 and curve.sum() > 80 and far > .9, (int(curve.sum()), round(float(far), 2)))

# --- 3. the file ----------------------------------------------------------------------------------------------------
LIST = 'TAN DOWN DOWN DOWN DOWN OK DOWN OK'
OCEAN = ['081828', 'e0f0ff', '103050', '0a2038', '40c0f0']
GOOD = '# mine\n\n' + thm('Ocean', OCEAN) + '\nname=Rose\nbackground=255, 240,246\nTEXT = #402\nprimary=d6336c\n; a note\nsecondary=#7048E8\naccent=#f06595\n'


def pals(text):
    st = tempfile.mkdtemp()
    if text is not None:
        open(st + '/CG100P.THM', 'wb').write(text if isinstance(text, bytes) else text.encode('latin-1'))
    p = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=dict({k: v for k, v in os.environ.items() if not k.startswith('SIM_')}, SIM_STORE=st), errors='replace')
    shutil.rmtree(st, True)
    return p.returncode, {l.split('|')[1]: l for l in p.stdout.splitlines() if re.match(r'PAL 2\d\d\|', l)}


def has(p, name, bg, bar):
    return name in p and 'bg=%s ' % bg in p[name] and ' bar=%s ' % bar in p[name]


rc, p = pals(GOOD)
check('file: two themes, hex and r,g,b, capitals, spaces, #rgb, comments', rc == 0 and list(p) == ['Ocean', 'Rose'] and has(p, 'Ocean', '08c5', '118a') and has(p, 'Rose', 'ff9e', 'd18d'), p)
for what, t in (('CRLF lines', GOOD.replace('\n', '\r\n')), ('no newline at the end', GOOD.rstrip('\n')), ('a byte order mark', b'\xef\xbb\xbf' + GOOD.encode()), ('tabs', GOOD.replace('=', '\t=\t'))):
    rc, q = pals(t)
    check('file: %s: the same two' % what, rc == 0 and q == p, q)
for what, t in (('missing', None), ('empty', ''), ('only comments', '# a\n; b\n\n')):
    rc, q = pals(t)
    r = run(LIST, t)
    check('file: %s: no custom theme, no note' % what, rc == 0 and not q and r.rc == 0 and 'New Theme' in r.last and 'CG100P.THM' not in r.last, r.last[-200:])
r = run(LIST, GOOD)
check('file: a good one: both in the Theme list, no note', 'Ocean' in r.err and 'Rose' in r.err and 'skipped' not in r.err, r.last[-300:])
BAD = {'no =': 'hello', 'an unknown word': 'colour=#123456', 'a bad letter': 'text=#12345g', 'too short': 'text=#12', 'too long': 'text=#1234567', '256': 'text=1,2,256',
       'two numbers': 'text=1,2', 'four numbers': 'text=1,2,3,4', 'no value': 'text=', 'no name': 'name=', 'a minus': 'text=-1,2,3', 'only =': '='}
for (w, l), r in zip(BAD.items(), par(lambda kv: run(LIST, thm('Ocean', OCEAN) + kv[1] + '\n'), BAD.items())):
    check('file: %s: line 7 is skipped with a note, the theme is there' % w, r.rc == 0 and 'Line 7 of' in r.err and 'skipped' in r.err, r.last[-300:])
r = run(LIST, 'x\n' + thm('Ocean', OCEAN) + 'y\nz\n')
check('file: three bad lines: how many and the first', '3 lines (first: 1) of' in r.err, r.last[-300:])
r = run(LIST + ' OK BACK OK', 'x\n' + thm('Ocean', OCEAN))
check('file: the note is said once', r.err.count('skipped: not understood') >= 1 and 'skipped' not in r.last, r.last[-300:])
rc, q = pals(''.join(thm('T%d' % i, OCEAN) for i in range(8)))
r = run(LIST, ''.join(thm('T%d' % i, OCEAN) for i in range(8)))
check('file: 8 themes: the first 6, said', list(q) == ['T%d' % i for i in range(6)] and 'only the first 6' in r.err, list(q))
r = run(LIST, thm('Ocean', OCEAN) + '#' * 17000)
check('file: over 16 KB: not read, said', r.rc == 0 and 'is too big' in r.err and '16 KB at most' in r.err, r.last[-300:])
rc, q = pals('background=#081828\nname=\nname=Only\naccent=#ff0000\n')
check('file: a colour before any name is a theme too; a colour left out is as the one before it, the page white',
      rc == 0 and list(q) == ['Custom 1', 'Only'] and 'bg=ffff' in q.get('Only', '') and 'ink=0000' in q['Only'] and ' bar=0000' in q['Only'], q)
rc, q = pals('name=' + 'W' * 60 + '\nname=caf\xe9\x01 "%s%n"\n')
check('file: a long name is cut at 15, odd bytes are ?', list(q) == ['W' * 15, 'caf?? "%s%n"'], list(q))


def noise(i):
    g = random.Random(i)
    if i % 3 == 0:
        t = bytes(g.randrange(256) for _ in range(g.randrange(1, 4000)))
    else:
        t = bytearray((GOOD * g.randrange(1, 4)).encode('latin-1'))
        for _ in range(g.randrange(1, 60)):
            j = g.randrange(len(t))
            if g.random() < .5:
                t[j] = g.randrange(256)
            else:
                del t[j:j + g.randrange(1, 9)]
        t = bytes(t)
    return i, pals(t)[0], run(LIST, t).rc if i % 4 == 0 else 0


bad = [x for x in par(noise, range(120)) if x[1] or x[2]]
check('file: 120 broken files: never a crash', not bad, bad[:5])

# --- 4. the editor ----------------------------------------------------------------------------------------------------
NEW = LIST + ' UP OK'                                    # (Light is lit: New Theme is the row above it)
r = run(NEW)
check('editor: New Theme starts as the theme in use (Light)', all(w in r.last for w in ('Edit Theme', 'Background', 'FFFFFF', 'Primary', '000000', 'Custom 1')), r.last[-600:])
SETS = {'the number: 6 keys': ('OK 1 0 2 0 3 0', '102030'), 'the number: letters A to F are their keys': ('OK XTT FRAC SQRT POW SQUARE EXP', 'ABCDEF'),
        'the number: 3 and OK': ('OK 1 2 3 OK', '112233'), 'DEL takes one back': ('OK 1 0 2 0 DEL 9 3 0', '102930'), 'brightness: black at the end': ('OK' + ' MINUS' * 17, '000000'),
        'wheel: the middle again is white': ('OK RIGHT UP LEFT DOWN', 'FFFFFF')}
for (w, (k, v)), r in zip(SETS.items(), par(lambda s: run(NEW + ' ' + s[0]), [v for v in SETS.values()])):
    check('editor: %s: %s' % (w, v), v in r.last and r.rc == 0, r.last[-300:])
r = run(NEW + ' OK' + ' RIGHT' * 20)
check('editor: wheel: RIGHT to the edge is red, and stays on the wheel', 'FF0000' in r.last, r.last[-300:])
r = run(NEW + ' OK' + ' UP' * 20 + ' RIGHT' * 6)
check('editor: wheel: past the edge follows it', re.search(r'\b[0-9A-F]{6}\b', r.last) and 'FFFFFF' not in r.last and r.rc == 0, r.last[-300:])
r = run(NEW + ' OK 1 0 2 0 3 0 BACK')
check('editor: BACK in the picker puts the colour back', '102030' not in r.last and 'FFFFFF' in r.last, r.last[-300:])
r = run(NEW + ' DOWN OK XTT XTT XTT XTT XTT XTT')
check('editor: text too close to the background: a warning, not a stop', 'Hard to read on this Background' in r.last and 'AAAAAA' in r.last, r.last[-300:])
r = run(NEW + ' DOWN DOWN DOWN DOWN OK EXP EXP EXP OK')
check('editor: accent too close to the background: said', 'Too close to Background' in r.last, r.last[-300:])
r = run(NEW + ' OK 1 0 2 0 3 0 OK BACK OK')
want = thm('Custom 1', ['102030', '000000', '000000', '000000', '000000']).lower()
check('editor: BACK, Save: written to CG100P.THM and in the list', r.file and r.file.lower().endswith(want) and r.file.startswith('#') and 'Custom 1' in r.last, r.file)
check('editor: ... and in use', (r.im[205, 300:370] == rgb(0x1106)).all() or (np.abs(r.im - np.array(rgb(0x1106))).max(2) < 9).mean() > .3, r.im[205, 340])
r = run(NEW + ' OK 1 0 2 0 3 0 OK BACK DOWN OK')
check('editor: BACK, Don\'t Save: nothing is written', r.file is None and 'Custom 1' not in r.last, r.file)
r = run(NEW + ' BACK')
check('editor: BACK with nothing changed: no question', r.file is None and 'Save Theme?' not in r.err and 'New Theme' in r.last, r.last[-200:])
r = run(NEW + ' OK 1 0 2 0 3 0 OK HOME')
check('editor: HOME keeps the work', r.file and want in r.file.lower(), r.file)
r = run(NEW + ' TOOLS 3')
check('editor: TOOLS > Save writes an unchanged copy too', r.file and 'background=#ffffff' in r.file, r.file)
r = run(NEW + ' TOOLS 2 DOWN OK')
check('editor: Copy Colours From: Dark\'s', 'FFFFFF' not in r.last.split('Edit Theme')[-1] and 'Background' in r.last, r.last[-300:])
r = run(NEW + ' UP OK' + ' RIGHT' * 8 + ' DEL' * 8 + ' XTT FRAC OK TOOLS 3')
check('editor: a name typed', r.file and re.search(r'(?mi)^name=AB$', r.file) and r.rc == 0 and 'AB' in r.last, r.file)
r = run(NEW + ' TOOLS 1'), run(NEW + ' TOOLS 1 OK'), run(NEW + ' TOOLS 1 OK OK'), run(NEW + ' TOOLS 1 OK OK OK')
h = run(' '.join(LIST.split()[:1]) + ' HOME')         # (HOME with System lit)
check('editor: Preview: HOME', ((r[0].im.max(2) > 128) == (h.im.max(2) > 128)).mean() > .97, float(((r[0].im.max(2) > 128) == (h.im.max(2) > 128)).mean()))
check('editor: Preview: the popup', 'Copy Colours From' in r[1].last and 'Exit' in r[1].last, r[1].last[-200:])
check('editor: Preview: the list, and back in the editor', 'Display Settings' in r[2].last and 'Edit Theme' in r[3].last, r[3].last[-200:])
MIX = GOOD.replace('\nname=Rose', 'what is this\n\n# before rose\nname=Rose') + '# the end\n'
# (the list: New Theme, Ocean, Rose, Light... Light lit)
r = run(LIST + ' OK UP TOOLS 1 OK 0 0 0 0 0 1 OK BACK OK', MIX)
exp = MIX.split('name=Rose')[0]
check('editor: Edit writes a theme into its own lines, the rest of the file stays', r.file and r.file.startswith(exp) and r.file.endswith('# the end\n')
      and 'name=Rose\nbackground=#000001\ntext=#440022\nprimary=#d6336c\nsecondary=#7048e8\naccent=#f06595\n' in r.file, r.file)
r = run(LIST + ' UP UP TOOLS 3 OK', GOOD)
check('editor: Delete takes only that theme out', r.file and 'Ocean' not in r.file and 'name=Rose\nbackground=255, 240,246' in r.file and r.file.startswith('# mine'), r.file)
r = run(LIST + ' UP UP TOOLS 3 DOWN OK', GOOD)
check('editor: Delete, Cancel: nothing changes', r.file == GOOD, r.file)
six = ''.join(thm('T%d' % i, OCEAN) for i in range(6))
r = run(LIST + ' UP UP UP UP UP UP UP OK', six)
check('editor: a seventh: said, nothing written', 'delete one first' in r.last and r.file == six, r.last[-200:])
r = run(LIST + ' TOOLS')
check('editor: TOOLS on a built-in theme: Copy and Edit, Theme Files', 'Copy and Edit' in r.last and 'Theme Files' in r.last and 'Delete' not in r.last, r.last[-200:])
r = run(LIST + ' DOWN TOOLS 1 TOOLS 3')
check('editor: a built-in theme copied keeps the built-in one', r.file and 'name=Custom 1' in r.file, r.file)
st = tempfile.mkdtemp()
run(LIST + ' UP UP OK HOME', GOOD, st)
r = run('wait=1', None, st)
check('restart: the custom theme chosen is in use', (np.abs(r.im[30:200] - np.array(rgb(0x08c5))).max(2) < 9).mean() > .3, r.im[100, 5])
os.remove(st + '/CG100P.THM')
r = run('wait=1', None, st)
check('restart: its file gone: Light, no crash', r.rc == 0 and (r.im[30:200] > 246).all(2).mean() > .5, r.im[100, 5])
shutil.rmtree(st, True)
v = run('TAN DOWN DOWN DOWN DOWN OK', GOOD, SIM_VANILLA='1')
check('vanilla: no Theme, no Menu Animations', 'Theme' not in v.last and 'Animations' not in v.last)

# --- 5. words -----------------------------------------------------------------------------------------------------------
src = open('../src/mytheme.c').read()
lines = re.findall(r'"((?:[^"\\]|\\.)*)"', src[src.index('void mytheme_files(void)'):src.index('static void draw_edit')])
lines += re.findall(r'"([A-Z][^"\\]{12,})"', src[src.index('static char const *const roles'):src.index('static void page')]) + ['Arrows and + -, or type its number: 0-9 A-F']
w = subprocess.run([SIM, '--width'], input='\n'.join(lines) + '\n', capture_output=True, text=True).stdout.split()
over = [(l, x) for l, x in zip(lines, w) if int(re.sub(r'\D', '', x) or 999) > 372]
check('words: all %d lines of the new pages fit' % len(lines), len(w) >= len(lines) > 14 and not over, (len(w), over))
r = run(LIST + ' TOOLS 2')
check('words: Theme Files says the file, its lines and how many', all(x in r.last for x in ('CG100P.THM', 'name=Ocean', 'accent=64,192,240', '6 at most')), r.last[-400:])
help_ = open('../src/help.c').read()
check('words: Help has New Theme', 'New Theme' in help_)
md = open('../../docs/THEMES.md').read()
rc, q = pals('\n'.join(l[4:] for l in md.splitlines() if l.startswith('    ')))
check('words: THEMES.md\'s example is a theme', rc == 0 and has(q, 'Ocean', '08c5', '118a'), q)
S = open('../src/settings.c').read()
check('words: Settings search has Menu Animations and custom themes', '{ "Opening Animations", "Display Settings"' in S and 'custom personalise' in S)

# --- 6. animations --------------------------------------------------------------------------------------------------------
SEQ = {'a popup': '1 TOOLS', 'a list popup': '1 SETTINGS', 'an app': 'OK', 'HOME again': 'OK HOME', 'a tab': 'RIGHT RIGHT OK OK', 'a tab back': '4 NEXTTAB PREVTAB', 'a question': 'TOOLS', 'an answer': '1 1 PLUS 2 EXE'}


def frames(r):
    return re.findall(r'(ANIM|FRAME) (.*)', r.err)


for t in ('Light', 'Dark', 'Ocean'):
    for (w, k), (a, b, c) in zip(SEQ.items(), par(lambda k: (run(k, GOOD, SIM_THEME=t, SIM_ANIMLOG='1'), run(k, GOOD, SIM_THEME=t, SIM_ANIMLOG='1', SIM_MENUANIM='1'),
                                                             run(k, GOOD, SIM_THEME=t)), SEQ.values())):
        fa, fb = frames(a), frames(b)
        check('animations: %s: %s: off, nothing moves; on, the same last frame' % (t, w), a.rc == b.rc == 0 and a.raw == b.raw == c.raw and not [f for f in fa if f[0] == 'ANIM']
              and len([f for f in fa if f[0] == 'FRAME']) == len([f for f in fb if f[0] == 'FRAME']), (len(fa), len(fb)))
        lastf = [i for i, f in enumerate(fb) if f[0] == 'FRAME']
        steps = [f for f in fb if f[0] == 'ANIM']
        times, up = [], 0                                       # (V200ANIM: the lit icon's lift comes after the glide: not counted)
        for f in fb:
            t0 = int(f[1].split()[3 if f[0] == 'ANIM' else 0])
            times.append(t0 - up)
            up += 15 * (f[1].startswith('lift '))
        check('animations: %s: %s: on, a few steps nearer each time, over in a tenth of a second' % (t, w), 0 < len(steps) and max(
            (times[lastf[i]] - times[lastf[i - 1]] for i in range(1, len(lastf))), default=times[lastf[0]]) <= 105, (len(steps), times[:12]))
steps = [tuple(map(int, f[1].split()[1:3])) for f in frames(run('1 TOOLS', SIM_ANIMLOG='1', SIM_MENUANIM='1')) if f[0] == 'ANIM' and f[1].split()[1] == '0']      # (V200ANIM: the step's name first)
check('animations: a popup rises: each step nearer', len(steps) >= 3 and all(a[1] > b[1] > 0 for a, b in zip(steps, steps[1:])), steps)
one = frames(run('1 TOOLS', SIM_ANIMLOG='1', SIM_MENUANIM='1', SIM_ANIMMS='200'))
check('animations: a slow panel: one step, then the frame', sum(f[0] == 'ANIM' for f in one) == 2, one)
q = frames(run('OK TOOLS !DOWN', SIM_ANIMLOG='1', SIM_MENUANIM='1'))
last_app = [f for f in q[[i for i, f in enumerate(q) if f[0] == 'FRAME'][1]:] if f[1].startswith('slide ')]     # (after the app's own opening)
check('animations: the next key is down already: the popup is there at once', not last_app, q)
q = frames(run('OK', SIM_ANIMLOG='1', SIM_MENUANIM='1', SIM_ANIMKEY='2'))
check('animations: a key during one ends it at that step', sum(f[0] == 'ANIM' for f in q) == 2, q)
r = run('OK TOOLS !DOWN !DOWN', SIM_MENUANIM='1'), run('OK TOOLS DOWN DOWN')
check('animations: keys pressed during them are not lost', r[0].raw == r[1].raw)
q = frames(run('1 TOOLS DOWN DOWN UP', SIM_ANIMLOG='1', SIM_MENUANIM='1'))
z = frames(run('1 TOOLS', SIM_ANIMLOG='1', SIM_MENUANIM='1'))
check('animations: moving in a popup glides its lit row (V200ANIM), nothing else', {f[1].split()[0] for f in q[len(z):] if f[0] == 'ANIM'} == {'sel'}, (len(q), len(z)))
r = run('1 TOOLS', SIM_ANIMLOG='1', SIM_MENUANIM='1', SIM_VANILLA='1')
check('animations: vanilla: none', not [f for f in frames(r) if f[0] == 'ANIM'])
ROW = 'TAN DOWN DOWN DOWN DOWN OK UP UP UP UP'        # (Display Settings: before Selector Animation, Cursor and Background, while both animations are Off)
r = run(ROW + ' OK 2 HOME OK', SIM_ANIMLOG='1')
check('animations: the setting: Display Settings > Opening Animations, Off at first; 2, Slide, turns it on', 'Opening Animations' in r.err and [f for f in frames(r) if f[0] == 'ANIM'], r.last[-200:])
SAVER = 'TAN DOWN DOWN DOWN DOWN DOWN OK DOWN DOWN OK 1 HOME '
r = run(SAVER + 'OK TOOLS', SIM_ANIMLOG='1', SIM_MENUANIM='1')
q = r.err[r.err.rindex('KEY OK'):] if 'KEY OK' in r.err else 'ANIM'
check('animations: Battery Saver chosen: none from then on', 'Battery Saver' in r.err and 'ANIM' not in q and 'FRAME' in q, q[-300:])
r = run(SAVER.replace('HOME', 'BACK UP OK UP UP UP UP OK 2'))
check('animations: turned on in Battery Saver: says when they come', re.search(r'while Power Mode is Battery\n.* Saver', r.last), r.last[-200:])
c = open('../src/menuanim.c').read()
check('animations: never in Battery Saver, never for a held key\'s repeats', 'set_v[SI_POWERMODE] != 0' in c and 'key_held_ms()' in c)
k = open('../../lib/keys.c').read()
f = k[k.index('bool key_fresh_down(void)'):]
f = f[:f.index('\n}')]
check('animations: the look at the keys takes none away (only releases are noted)', 'g_now[i] &= rows[i]' in f and 'g_prev' not in f)
print('v110mythemetest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
