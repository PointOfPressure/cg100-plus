#!/usr/bin/env python3
"""GREATSAGE: the theme Great Sage by Wukong (greatsage.c; the name ends in his two characters).
1. palette   number 42; a dark blue page, a red lit row, gold text; its icons gold, red and blue; all text at 4.5;
2. picture   behind HOME alone: under its icons and names, dark enough for them by night, by day and in the blaze; nowhere on another screen;
3. scenes    HOME left alone: the smoke, his eyes, the wind and the cloud, then nothing more until a key; none with the animations off, and a key
             ends one at once with the same HOME as without; the secret keys, and again;
4. start-up  its own choice, only in this theme: it plays, ends in HOME, a key stops it; choosing the theme sets it where there was none;
5. picker    the last of the dark themes, kept, there after a restart.
    tests/greatsagetest.py [-v]
Prints 'passed N of M'."""
import colorsys, io, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.environ.get('CG_SIM') or HERE + '/../sim/build/sim'
NAME = r'Great Sage by \xe8\x80\xe8\x81'
NIGHT, DAY = '850168800', '850118400'
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:300] if not ok else ''))
def run(keys, **env):
    """the frame, what the simulator wrote, the texts of the last key's screen"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', **{'SIM_THEME': '42', 'SIM_RTC': NIGHT, **env})
    e = {k: v for k, v in e.items() if v is not None}
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=e)
    log = p.stderr.decode('latin-1')
    im = np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int) if p.returncode == 0 else np.zeros((216, 384, 3), int)
    last = re.split(r'(?:^|\n)KEY ', log)[-1]
    return im, log, [l.split(' ', 3)[3] for l in last.split('\n') if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
def par(jobs):
    with ThreadPoolExecutor(4) as ex: return list(ex.map(lambda j: run(j[0], **j[1]), jobs))
def rgb(c): return np.array([(c >> 11) << 3, (c >> 5 & 63) << 2, (c & 31) << 3])
def lum(v):
    v = np.asarray(v, float) / 255
    v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    return .2126 * v[..., 0] + .7152 * v[..., 1] + .0722 * v[..., 2]
def cr(a, b):
    a, b = lum(a), lum(b)
    return (np.maximum(a, b) + .05) / (np.minimum(a, b) + .05)
def hsv(c): h, s, v = colorsys.rgb_to_hsv(*(rgb(c) / 255)); return h * 360, s, v

#--- 1. the palette
PAL = {}
for l in subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=dict(os.environ, SIM_APP='os')).stdout.splitlines():
    if l.startswith('PAL '):
        i, name, rest = l[4:].split('|')
        PAL[name] = {k: int(v, 16) for k, v in (x.split('=') for x in rest.split())}
check('number 42 (a saved one stays)', list(PAL).index(NAME) == 42)
P = PAL[NAME]
for k, lo, hi, what in (('bg', 215, 240, 'dark blue'), ('bar', 215, 240, 'dark blue'), ('sel', 345, 365, 'red'), ('ink', 35, 50, 'gold'), ('accent', 215, 235, 'blue'),
                        ('ic1', 35, 50, 'gold'), ('ic2', 0, 12, 'red'), ('ic3', 215, 235, 'blue')):
    h, s, v = hsv(P[k])
    check('%s is %s' % (k, what), lo <= h <= hi or lo <= h + 360 <= hi, (h, s, v))
check('the page is dark', lum(rgb(P['bg'])) < .01)
for a, b in (('ink', 'bg'), ('sel_ink', 'sel'), ('accent', 'bg'), ('muted', 'bg'), ('ink', 'hi'), ('bar_ink', 'bar')):
    check('%s on %s at 4.5' % (a, b), cr(rgb(P[a]), rgb(P[b])) >= 4.5, cr(rgb(P[a]), rgb(P[b])))

#--- 2. the picture
CODE = 'UP UP DOWN DOWN LEFT RIGHT LEFT RIGHT'
BG = rgb(P['bg'])
for full in ({}, {'SIM_FULL': '1'}):
    F = ', Full Screen' if full else ''
    res = par([(k, dict(env, SIM_FBPLAIN=pl, **full)) for k, env in (('RIGHT', {}), ('RIGHT', {'SIM_RTC': DAY}), (CODE, {})) for pl in (None, '1')])
    pics = []
    for i, light in enumerate(('night', 'day', 'the blaze')):
        a, b = res[2 * i][0], res[2 * i + 1][0]
        page = (b == BG).all(2)
        page[:23] = False
        pics.append(a[page])
        check('%s%s: a picture where the page is empty' % (light, F), (a[page] != BG).any(1).mean() > .5, (a[page] != BG).any(1).mean())
        c = cr(a[page], rgb(P['ink']))
        check('%s%s: HOME\'s names can be read on 97 %% of it at 4.5' % (light, F), (c >= 4.5).mean() > .97, (c >= 4.5).mean())
        ink = (b == rgb(P['ink'])).all(2)
        check('%s%s: the names and icons are over it' % (light, F), (a[ink] == b[ink]).all())
    check('night, day and the blaze are three pictures' + F, all((pics[i].shape != pics[j].shape) or (pics[i] != pics[j]).any(1).mean() > .3 for i, j in ((0, 1), (0, 2), (1, 2))))
for name, keys in (('Calculate', 'OK 1 PLUS 2'), ('System', 'TAN'), ('Graph', '5 XTT SQUARE MINUS 2 EXE SIN XTT EXE NEXTTAB EXE')):
    (a, *_), (b, *_) = par([(keys, {}), (keys, {'SIM_FBPLAIN': '1'})])
    check(name + ': no picture', (a[24:] != b[24:]).any(2).mean() < .02, (a[24:] != b[24:]).any(2).mean())

#--- 3. the scenes
ON = {'SIM_ANIMDEF': '1', 'SIM_ANIMLOG': '1'}
frames = lambda log: len(re.findall(r'^FRAME \d+$', log, re.M))
w = par([('RIGHT PAUSE=%d' % ms, ON) for ms in (100, 3000, 6000, 12000, 25000)] + [('RIGHT PAUSE=12000', {'SIM_ANIMLOG': '1'}), ('RIGHT', {'SIM_ANIMLOG': '1'})])
n = [frames(x[1]) for x in w]
check('HOME left alone: his eyes, the wind, the cloud', n[0] < n[1] < n[2] < n[3], n)
check('... and then nothing more', n[3] == n[4], n)
check('... with HOME as it was', (w[0][0] == w[4][0]).all())
check('none with the animations off', n[5] == n[6], n)
w = par([('RIGHT PAUSE=%d DOWN' % ms, ON) for ms in (100, 2550, 4000, 7500)])
check('a key ends a scene: the next screen is as without it', all((x[0] == w[0][0]).all() for x in w[1:]))
w = par([('OK HOME PAUSE=%d' % ms, ON) for ms in (100, 900, 1500)] + [('OK HOME', {}), ('RIGHT LEFT', {})])
check('an app opened: a hair, smoke, and one of him more', (w[0][0] != w[1][0]).any() and (w[1][0] != w[2][0]).any() and (w[2][0] == w[3][0]).all() and (w[3][0] != w[4][0]).any())
for k in ('RIGHT', 'DOWN', 'RIGHT DOWN', 'OK HOME DOWN', 'OK HOME RIGHT'):      # (his eyes move with it, and a hair may be new)
    a, b = par([(k, dict(ON, SIM_ANIMMS='10')), (k, {})])
    glide = len(re.findall(r'^ANIM sel ', re.split(r'(?:^|\n)KEY ', a[1])[-1], re.M))
    check('%s: the lit tile glides, and the screen is as without animations' % k, glide >= 5 and (a[0] == b[0]).all(), (glide, int((a[0] != b[0]).any(2).sum())))
w = par([(CODE + ' PAUSE=300', ON), (CODE + ' PAUSE=1500', ON), (CODE, {}), (CODE + ' ' + CODE, {}), ('RIGHT LEFT', {})])
check('the secret keys: the light goes over the picture', (w[0][0] != w[1][0]).any() and (w[1][0] == w[2][0]).all())
check('... and again: as before', (w[3][0] == w[4][0]).all())

#--- 4. the start
def start(keys='IDLE RIGHT', **env):
    im, log, _ = run(keys, SIM_POWERON='1', SIM_FRAMELOG='1', SIM_BOOTLOG='1', **env)
    return im, len(re.findall('start-anim', log)), log
home = run('IDLE RIGHT', SIM_POWERON='1')[0]
S = [start(SIM_STARTANIM='5', SIM_RTC=str(int(NIGHT) + s)) for s in (0, 3)]
check('Great Sage: it plays', 60 < S[0][1] < 110, S[0][1])
check('... and ends in HOME', (S[0][0] == home).all())
check('one start in four has more to it', S[1][1] > S[0][1] + 20, (S[0][1], S[1][1]))
x = start('!RIGHT', SIM_STARTANIM='5')
check('a key ends it, and does what it does', 'START cancelled' in x[2] and (x[0] == run('RIGHT')[0]).all())
check('in another theme: none', start(SIM_STARTANIM='5', SIM_THEME='1')[1] == 0)
check('Your Screen: none', start(SIM_STARTANIM='0')[1] == 0)
GO = 'TAN DOWN DOWN DOWN DOWN OK'
PICK = GO + ' DOWN OK UP UP UP UP'
for was, then, other in (('0', 'Great Sage', 'Your Screen'), ('2', 'Fade', 'Fade')):
    with tempfile.TemporaryDirectory() as st:
        t = run(PICK + ' OK', SIM_THEME='0', SIM_STARTANIM=was, SIM_STORE=st)[2]
        check('chosen where Start-up was %s: it is %s' % (other, then), t[t.index('Start-up') + 1] == then, t)
        t = run(GO + ' DOWN OK UP OK', SIM_THEME=None, SIM_STORE=st)[2]
        check('... and in another theme %s' % other, NAME not in t and t[t.index('Start-up') + 1] == other, t)

#--- 5. the picker
with tempfile.TemporaryDirectory() as st:
    t = run(PICK, SIM_THEME='0', SIM_STORE=st)[2]
    check('the last of the dark themes, over LGBTQ+', NAME in t and t[t.index(NAME) + 1] == 'LGBTQ+', t)
    t = run(PICK + ' OK', SIM_THEME='0', SIM_STORE=st)[2]
    check('OK: Display Settings has its name', NAME in t, t)
    check('a restart starts in it', (run('RIGHT', SIM_THEME=None, SIM_STORE=st)[0] == run('RIGHT')[0]).all())
#--- 6. the finished picture is kept (greatsage.c, kept): each frame is what it would be with every row made again
CODES = 'UP UP DOWN DOWN LEFT RIGHT LEFT RIGHT'
WAYS = ['RIGHT RIGHT DOWN DOWN DOWN UP PGDOWN PGUP', ' '.join(['OK HOME PAUSE=1500 RIGHT'] * 5), CODES + ' PAUSE=9000 ' + CODES + ' PAUSE=9000 LEFT',
        'OK HOME PAUSE=900 LEFT PAUSE=3000 OK HOME PAUSE=12000 DOWN', 'OK TOOLS BACK HOME CATALOG DOWN BACK HOME RIGHT']
with tempfile.TemporaryDirectory() as d:
    jobs = [(k, dict(m, SIM_RTC=h, SIM_PANELCHECK='%s/%d%d%d' % (d, i, j, n)))
            for i, k in enumerate(WAYS) for j, m in enumerate(({}, ON, dict(ON, SIM_FULL='1'))) for n, h in enumerate((NIGHT, DAY))]
    par(jobs)
    for i, k in enumerate(WAYS):
        bad = [open(e['SIM_PANELCHECK']).readline()[:200] for q, e in jobs if q == k and os.path.exists(e['SIM_PANELCHECK'])]
        check('the kept picture is never an old one: %s' % k[:40], not bad, bad[:2])
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
