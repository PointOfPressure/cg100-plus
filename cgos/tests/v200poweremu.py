"""V200POWER: what a waiting screen costs, in cgemu (Casio's OS 02.20, the loader, CGOS.g3a and its parts): wake-ups, time awake,
pixels sent, storage calls, battery readings, looks at the cable. v200powertest.py holds the result.
  v200poweremu.py [SCREEN...] [SECONDS=n] [KEEP=folder]      a table of the build there is
cgemu runs 45 million instructions a second with no caches or bus waits and can't measure current: the numbers compare builds."""
import os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('CG_V200ANIM_WORK', os.path.join(HERE, 'out', 'v200power'))
import v200animemu as A                                 # noqa: E402

NAMES = {'steps': 'os_idle_step', 'battery': 'cg_battery_level', 'cable': 'cg_usb_cable', 'files': 'gint_world_switch', 'waits': 'cu_wait_ms', 'box': 'popup_ask'}


def build():
    A.build()
    bd = os.path.join(A.WORK, 'meter-src')
    os.makedirs(bd, exist_ok=True)
    src, emu = open(HERE + '/v200power_emu/main.go').read(), os.path.join(A.WORK, 'emu_go')
    mod = 'module meter\n\ngo 1.26\n\nrequire cg50emu v0.0.0\n\nreplace cg50emu => %s\n// %s\n' % (emu, os.stat(A.E.EMU_GO + '/memory.go').st_mtime_ns)
    old = lambda f: open(os.path.join(bd, f)).read() if os.path.exists(os.path.join(bd, f)) else None
    if old('main.go') != src or old('go.mod') != mod or not os.path.exists(A.WORK + '/meter'):
        # a copy of the emulator that has a cable: the port bit the OS and CG100+ read (as v200usbtest.py's), and the USB module's own VBSTS
        shutil.rmtree(emu, ignore_errors=True)
        shutil.copytree(A.E.EMU_GO, emu, ignore=shutil.ignore_patterns('*_test.go'))
        read = 'func (m *Memory) Read(va, size uint32) uint32 {\n'
        m = open(emu + '/memory.go').read()
        assert read in m
        open(emu + '/memory.go', 'w').write(m.replace(read, 'var Cable uint32\n\n' + read + '\tif va == 0xA4050162 && Cable != 0 {\n\t\treturn m.mmio.Read(va, size) | Cable\n\t}\n'
                                                      + '\tif va == 0xA4D80040 && Cable != 0 {\n\t\treturn m.mmio.Read(va, size) | 0x80\n\t}\n', 1))
        open(os.path.join(bd, 'main.go'), 'w').write(src)
        open(os.path.join(bd, 'go.mod'), 'w').write(mod)
        subprocess.run([A.E.GO, 'build', '-o', A.WORK + '/meter', '.'], cwd=bd, check=True)


def meter(st, *steps, counts=True):
    c = ['count=%s:%x' % (n, A.sym(s)) for n, s in NAMES.items()] if counts else []
    p = subprocess.run([A.WORK + '/meter', A.E.FLASH, 'load=' + st, *c, *[s for s in steps if s]], capture_output=True, timeout=1800, cwd=A.WORK,
                       env=dict(os.environ, CG_EMU_CORE='old') if 'cable=1' in steps else None)      # (the quick core reads past the cable)
    o = p.stdout.decode('latin1') + p.stderr.decode('latin1')
    r = {}
    for l in re.findall(r'^METER (.*)', o, re.M):
        f = l.split()
        r[f[0]] = {k: float(v) for k, v in (x.split('=') for x in f[1:])}
    return r, o


def keys(*ks, gap=700):
    return [x for k in ks for x in ((k,) if '=' in k else ('press=' + k, 'wait=%d' % gap))]


# scripts for the Python app: they wait for a key, for the time, for a line; the last works
SCRIPTS = {
    'getkey': 'from casioplot import *\nset_pixel(5,5,(0,0,0))\nshow_screen()\nwhile getkey(): pass\nwhile not getkey(): pass\nprint("key")\n',
    'sleep': 'import time\nwhile True: time.sleep(5)\n',
    'input': 'a=input("a?")\nprint(a)\n',
    'work': 'import time\nt=time.ticks_ms()\nwhile time.ticks_ms()-t<45000: pass\nprint("done")\n',
}
DYNA = keys('XTT', 'ALPHA', 'XTT', 'XTT', 'EXE', 'DOWN', 'EXE', 'DOWN', 'EXE', 'EXE')
GEOM = keys('COMMA', 'TOOLS', '1', '1', 'OK', 'BACK')
PY = keys('POW', 'NEXTTAB')
IDLE = ['wait=11000', 'meter=idle:60000']
# name: (state, steps). The meters: idle (nobody presses a key; the save of what was typed is over), rest (after minutes), and what is named
SCREENS = {
    'HOME, no key yet': ('plain', IDLE),
    'HOME': ('plain', keys('DOWN') + IDLE),
    'Calculate, cursor': ('plain', keys('1', '1', 'PLUS', '2') + ['wait=11000', 'meter=idle:15000', 'wait=50000', 'meter=rest:120000']),
    'Calculate, Fade': ('fade', keys('1', '1', 'PLUS', '2') + ['wait=11000', 'meter=idle:15000', 'wait=50000', 'meter=rest:60000']),
    'Calculate, Pulse': ('pulse', keys('1', '1', 'PLUS', '2') + ['wait=11000', 'meter=idle:15000', 'wait=50000', 'meter=rest:60000']),
    'Statistics': ('plain', keys('4') + IDLE),
    'Tools list': ('plain', keys('1', 'TOOLS') + IDLE),
    'Graph': ('plain', keys('5', 'XTT', 'SQUARE', 'EXE', 'NEXTTAB', 'EXE') + IDLE),
    'Spreadsheet': ('plain', keys('FRAC') + IDLE),
    'Database': ('plain', keys('SQRT') + IDLE),
    '3D Graph': ('plain', keys('9') + IDLE),
    'Search': ('plain', keys('SHIFT', 'CATALOG') + IDLE),
    'Geometry, point lit': ('plain', GEOM + ['wait=11000', 'meter=idle:15000', 'wait=50000', 'meter=rest:120000']),
    'Dyna Graph turning': ('plain', DYNA + ['wait=8000', 'meter=idle:15000', 'wait=30000', 'meter=rest:60000']),
    'Python editor': ('plain', keys('POW') + IDLE),
    'Python input()': ('py_input', PY + ['wait=8000', 'meter=idle:15000', 'wait=50000', 'meter=rest:60000']),
    'Python getkey()': ('py_getkey', PY + ['wait=8000', 'meter=idle:15000', 'wait=30000', 'meter=rest:20000']),
    'Python sleep()': ('py_sleep', PY + ['wait=8000', 'meter=idle:15000', 'wait=30000', 'meter=rest:20000']),
    'menu slides in': ('anim', keys('1', '1') + ['wait=9000', 'press=TOOLS', 'meter=idle:400']),
    'bar glides': ('anim', keys('DOWN') + ['wait=9000', 'press=RIGHT', 'meter=idle:300']),
    'off': ('plain', ['press=SHIFT', 'wait=700', 'press=AC', 'wait=9000', 'meter=idle:60000']),
    'Calculate, cable in': ('plain', keys('1', '1', 'PLUS', '2') + ['cable=1', 'wait=11000', 'meter=idle:15000', 'wait=50000', 'meter=rest:60000']),
    'off, cable in': ('plain', keys('1') + ['press=SHIFT', 'wait=700', 'press=AC', 'wait=9000', 'cable=1', 'wait=2000', 'meter=idle:30000']),
    # V103PERF: screens that came after the job, or were not looked at
    'Memory': ('plain', keys('COS') + IDLE),
    'Physics': ('plain', keys('PGDOWN', 'PGDOWN', 'OK') + IDLE),
    'Periodic Table': ('plain', keys('SQRT', 'OK') + IDLE),
    'Unit Circle': ('plain', keys('SQRT', 'DOWN', 'DOWN', 'DOWN', 'OK', 'DOWN', 'DOWN', 'DOWN', 'OK') + IDLE),
    'Formulae': ('plain', keys('SQRT', 'DOWN', 'DOWN', 'DOWN', 'OK', 'OK') + IDLE),
    'GCSE formulae': ('plain', keys('SQRT', 'DOWN', 'DOWN', 'DOWN', 'OK', 'DOWN', 'DOWN', 'OK') + IDLE),
    'Trace': ('plain', keys('5', 'XTT', 'SQUARE', 'EXE', 'NEXTTAB', 'EXE', 'TOOLS', '3') + IDLE),
    'My files': ('plain', keys('CATALOG', '7', 'MINUS', 'OK') + IDLE),
    'Financial': ('plain', keys('EXP') + IDLE),
    'System': ('plain', keys('TAN') + IDLE),
    'Prob Sim': ('plain', keys('SIN') + IDLE),
    'Equation': ('plain', keys('2') + IDLE),
    'Python Catalog': ('plain', keys('POW', 'CATALOG') + IDLE),
    'Base-N': ('plain', keys('SQUARE') + IDLE),
    "Casio's HOME": ('casio', IDLE),
    "Casio's Calculate": ('casio', keys('1', '1', 'PLUS', '2') + IDLE),
    "Casio's Calculate, cable": ('casio', keys('1', '1', 'PLUS', '2') + ['cable=1'] + IDLE),
    "Casio's off": ('casio', ['press=SHIFT', 'wait=700', 'press=AC', 'wait=9000', 'meter=idle:60000']),
}


def state(n, g3a=None):
    if n == 'casio': return A.E.base()
    if n[:3] == 'py_':
        f = '%s/%s.py' % (A.WORK, n)
        open(f, 'w').write(SCRIPTS[n[3:]])
        return A.installed(TAG + n, {}, g3a, files=((f, 'module.py'),))
    return A.installed(TAG + n, {'anim': {'MENUANIM': 1}, 'fade': {'CARET': 2, 'CARETBLINK': 1}, 'pulse': {'CARET': 2, 'CARETBLINK': 2}}.get(n, {'CARET': 0, 'CARETBLINK': 0}), g3a)


TAG = ''


def measure(want=None, g3a=None, keep=None, workers=8):
    """{screen: {meter: its counts}}; keep: a folder for each one's last screen"""
    for n in dict.fromkeys(SCREENS[w][0] for w in want or SCREENS): state(n, g3a)

    def one(n):
        s, steps = SCREENS[n]
        r, o = meter(state(s, g3a), *steps, 'peek=8c04d7cc:4', keep and 'panel=%s/%s.png' % (keep, re.sub(r'\W+', '_', n)), counts=s != 'casio')
        if not r or 'FAULT' in o: print(n, 'FAILED', o[-400:])
        return n, r
    return dict(ThreadPoolExecutor(workers).map(one, want or SCREENS))


def main():
    global TAG
    a = sys.argv[1:]
    opt = dict(x.split('=', 1) for x in a if '=' in x)
    if A.missing(): sys.exit('needs: %s' % A.missing())
    if 'OLD' in opt:                    # a folder with another build: its CGOS.g3a, parts and ELF (elf)
        A.ELF, TAG = opt['OLD'] + '/elf', 'old_'
        A.sym.__defaults__ = (A.ELF,)
    build()
    print('%-22s %-5s %8s %9s %9s %9s %8s %7s %7s' % ('a second of', '', 'wakes', 'awake us', 'longest', 'pixels', 'battery', 'cable', 'files'))
    for n, r in measure([x for x in a if '=' not in x], opt['OLD'] + '/CGOS.g3a' if 'OLD' in opt else None, opt.get('KEEP')).items():
        for k, m in r.items():
            s = m['seconds']
            print('%-22s %-5s %8.2f %9.1f %9.0f %9.0f %8.3f %7.2f %7.3f' % (n, k, m['wakes'] / s, m['awake_us'] / s, m['longest_us'], m['pixels'] / s,
                  m.get('battery', 0) / s, m.get('cable', 0) / s, m.get('files', 0) / s))


if __name__ == '__main__': main()
