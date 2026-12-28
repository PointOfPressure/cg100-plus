"""V200ANIM: runs the simulator with animations and collects their steps (v200animtest.py, v200animsheets.py)."""
import os, re, shutil, subprocess, tempfile, glob
import scratch
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.environ.get('THEME_SIM', HERE + '/../sim/build/sim')
STYLES = ['Off', 'Slide', 'Fade', 'Zoom', 'Push', 'CRT']


class R:
    pass


def run(keys, style=1, theme='Light', full=True, shots=False, store=None, files=None, **env):
    """keys from HOME. r.steps: per key a list of (what, dx, dy, ms, pixels sent); r.pics: per key its panels (P6 bytes)"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    st = store or tempfile.mkdtemp()
    for n, b in (files or {}).items():
        os.makedirs(os.path.dirname(st + '/' + n), exist_ok=True)
        open(st + '/' + n, 'wb').write(b)
    e.update(SIM_APP='os', SIM_RAD='1', SIM_HOMEQ='0', SIM_STORE=st, SIM_ANIMLOG='1', SIM_TEXTLOG='1', SIM_THEME=theme, SIM_HELP='1')
    if style:
        e['SIM_MENUANIM'] = str(style)
    if full:
        e['SIM_FULL'] = '1'
    d = None
    if shots:
        d = tempfile.mkdtemp()
        e['SIM_ANIMDIR'] = d
    e.update({k: v for k, v in env.items() if v is not None})
    p = subprocess.run([SIM] + (keys.split() or ['wait=1']), capture_output=True, timeout=300, env=e)
    r = R()
    r.rc, r.err, r.raw = p.returncode, p.stderr.decode('latin-1'), p.stdout
    r.steps, r.frames, r.cuts, r.pics, r.keys = [[]], [0], [0], [[]], ['']
    r.sent = [[]]
    r.once = [False]                    # per key: a frame came at once on purpose (V200HOMETILE: a list's other end)
    n = 0
    for line in r.err.split('\n'):
        if line.startswith('KEY ') and '|' not in line:
            r.steps.append([]); r.frames.append(0); r.cuts.append(0); r.pics.append([]); r.keys.append(line[4:]); r.once.append(False)
        m = re.match(r'ANIM (\S+) (-?\d+) (-?\d+) (\d+) (\d+)', line)
        if m:
            r.steps[-1].append((m[1],) + tuple(map(int, m.groups()[1:])))
            r.pics[-1].append(n); n += 1
        elif line.startswith('JUMP ') and line.endswith(' 1'):
            r.once[-1] = True
        elif line.startswith('FRAME ') and re.match(r'FRAME \d+( cut)?$', line):
            r.frames[-1] += 1
            if line.endswith('cut'):
                r.cuts[-1] += 1
            else:
                r.pics[-1].append(n); n += 1
    r.shots = [open(f, 'rb').read() for f in sorted(glob.glob(d + '/*.ppm'), key=lambda f: int(os.path.basename(f)[:-4]))] if d else []
    if d:
        shutil.rmtree(d, True)
    if not store:
        shutil.rmtree(st, True)
    return r


OFF_STYLES = ['Off', 'CG100+', 'Casio', 'Your Screen', '(Theme, gone)', '(Minimal, gone)', 'Name', 'Your Own File']     # (V210OFF)
EFFECTS = ['CRT', 'Fade']
STARTS = ['Your Screen', 'CG100+', 'Fade', 'CRT', 'Your Own File']


def owner(name='Alex Morgan', org=''):
    """the simulator's User Name file"""
    return {'CG100P.USR': casio(name).ljust(20, b'\0') + casio(org).ljust(20, b'\0')}


ACCENTS = ' ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏ ÑÒÓÔÕÖØÙÚÛÜ'        # Casio's page E5, the small ones E6 (tools/langlist.py)


def casio(s):
    """a text in Casio's codes"""
    b = b''
    for c in s:
        if c == 'ß': b += b'\xe6\x1f'
        elif c != ' ' and c in ACCENTS: b += bytes([0xe5, ACCENTS.index(c)])
        elif ord(c) > 127: b += bytes([0xe6, ACCENTS.index(c.upper())])
        else: b += c.encode()
    return b


def frames(keys, theme='Light', style=1, effect=0, start=0, files=None, **env):
    """the frames the simulator shows of an off or a start: [(what, P6 bytes)], its stderr"""
    d = tempfile.mkdtemp()
    fs = dict(owner() if style == 6 else {}, **(files or {}))
    r = run(keys, 0, theme, files=fs, SIM_FRAMEDIR=d, SIM_OFFSTYLE=str(style), SIM_OFFFX=str(effect), SIM_STARTANIM=str(start),
            SIM_BOOTLOG='1', **env)
    out = [(os.path.basename(f)[4:-4], open(f, 'rb').read()) for f in sorted(glob.glob(d + '/*.ppm'))]
    shutil.rmtree(d, True)
    return out, r


def par(f, jobs, n=16):
    with ThreadPoolExecutor(n) as ex:
        return list(ex.map(f, jobs))
