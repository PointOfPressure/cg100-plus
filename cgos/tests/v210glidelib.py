"""V210GLIDE: runs the simulator with the steps of long rows collected (v210glidetest.py, v210glideshots.py)."""
import glob, os, re, shutil, subprocess, tempfile
import scratch
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.environ.get('THEME_SIM', HERE + '/../sim/build/sim')
W, H = 396, 224


class R:
    pass


def run(keys, theme='Light', app='os', full=True, shots=True, anim=True, store=None, **env):
    """keys from HOME (or an app); a row slides in a PAUSE=. r.ev, in order: ('KEY', name, ms of the last thing sent), ('SLIDE', x, y, w,
    h, off, end, ms), ('FRAME', ms); r.shots: the panel after each SLIDE, FRAME and other step; r.at: the shot's event; r.raw: the last
    screen as drawn; r.text: what was written"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    st = store or tempfile.mkdtemp()
    e.update(SIM_APP=app, SIM_RAD='1', SIM_HOMEQ='0', SIM_STORE=st, SIM_ANIMLOG='1', SIM_TEXTLOG='1', SIM_THEME=theme)
    if anim:
        e['SIM_SELANIM'] = '1'
    if full:
        e['SIM_FULL'] = '1'
    d = tempfile.mkdtemp() if shots else None
    if d:
        e['SIM_ANIMDIR'] = d
    for k, v in env.items():
        if v is None: e.pop(k, None)
        else: e[k] = str(v)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=600, env=e)
    r = R()
    r.rc, r.err, r.raw = p.returncode, p.stderr.decode('latin-1'), px(p.stdout)
    r.ev, r.at, r.text = [], [], []
    for l in r.err.split('\n'):
        if l.startswith('KEY ') and '|' not in l:
            r.ev.append(('KEY', l[4:]))
        elif l.startswith('SLIDE '):
            r.at.append(len(r.ev))
            r.ev.append(('SLIDE',) + tuple(map(int, l.split()[1:8])))
        elif re.match(r'(ANIM|CARET|BAR) ', l):
            r.at.append(len(r.ev))
            r.ev.append((l.split()[0],))
        elif re.match(r'FRAME \d+', l):
            if 'cut' not in l:
                r.at.append(len(r.ev))
            r.ev.append(('FRAME', int(l.split()[1])))
        elif l.startswith('TEXT '):
            r.text.append(tuple(l.split(' ', 3)[1:]))
    r.shots = [px(open(f, 'rb').read()) for f in sorted(glob.glob(d + '/*.ppm'))] if d else []
    if d:
        shutil.rmtree(d, True)
    if not store:
        shutil.rmtree(st, True)
    return r


def px(ppm):
    return ppm[ppm.index(b'255\n') + 4:] if ppm else b''


def slides(r):
    return [e for e in r.ev if e[0] == 'SLIDE']


def box(p, x, y, w, h):
    return [p[3 * (W * r + x):3 * (W * r + x + w)] for r in range(y, y + h)]


def outside(a, b, x, y, w, h):
    """pixels that differ between two pictures, not counting a box"""
    n = 0
    for r in range(H):
        A, B = a[3 * W * r:3 * W * (r + 1)], b[3 * W * r:3 * W * (r + 1)]
        if A == B: continue
        for c in range(W):
            if A[3 * c:3 * c + 3] != B[3 * c:3 * c + 3] and not (y <= r < y + h and x <= c < x + w): n += 1
    return n


def par(f, jobs, n=12):
    with ThreadPoolExecutor(n) as ex:
        return list(ex.map(f, jobs))
