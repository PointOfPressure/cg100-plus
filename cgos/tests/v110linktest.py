#!/usr/bin/env python3
r"""V110FIXES (Sayer, 21 Dec: "my entire calc is frozen", a dimmed picture, SHIFT AC dead, USB not answering; his
computer's log: the link dropped and came back 28 times that day, the freeze at one of those). lib/cable.c, lib/remote.c
and lib/remotefs.c built for the host on a computer that enumerates (tests/linkhost): the clock simulated, an hour at a time.
  - the OS never runs with the USB module powered: not while a host still asks who this is, at any moment of it
  - a link nobody talks to does not cycle: next to a computer it opens once and stays; with pauses, 8 times an hour
  - one in use is back within half a second of every save; a cable put in again: at once; no cable: never opened
  - a host that stops reading in the middle of a message: given up after 2 s, and the close does not wait for ever
V200CABLE, one owner of the cable (docs/ARCHITECTURE.md):
  - no pull-up that nobody answers: gint puts the module's registers back after every OS call, and the last link's were there
  - a computer sees nothing before it was asked for; never two owners; gone for 100 ms before it is back
  - a computer that is slow, resets or gives up, in 400 random orders of cable, keys, saves, sessions, the setting, restarts
src: Casio's OS is entered in one place, lib/cable.c's cg_os_run().
tool: cgos/tools/cg100-remote's ls, get, rm and log against the same build; its screenshot is the panel's rows.
    python3 tests/v110linktest.py [-v]"""
import importlib.machinery, importlib.util, os, re, shutil, struct, subprocess, sys, tempfile
import scratch
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, why))


tmp = tempfile.mkdtemp()
exe = os.path.join(tmp, 'linkhost')
r = subprocess.run(['gcc', '-O1', '-g', '-w', '-fsanitize=address,undefined', '-Ilinkhost', '-I../sim', '-I../../lib', '-o', exe,
                    'linkhost/linkhost.c', '../../lib/cable.c', '../../lib/remote.c', '../../lib/remotefs.c', '../../lib/scrproto.c', '../../lib/scrfast.c'], capture_output=True, text=True)
check('host: builds', r.returncode == 0, r.stderr[-600:])
# ... and with V200CABLE's cure taken out: what the tests below must see
cured = open('../../lib/cable.c').read()
ill = os.path.join(tmp, 'ill.c')
cures = ('        SH7305_USB.SYSCFG.DPRPU = 0;\n', '        SH7305_USB.SYSCFG.USBE = 0;\n', '    SH7305_USB.SYSCFG.word = 0;\n')
check('src: the pull-up goes off before usb_close(), and after every call of the OS', all(cured.count(c) == 1 for c in cures))
open(ill, 'w').write(cured.replace(cures[0], '').replace(cures[1], '').replace(cures[2], ''))
r = subprocess.run(['gcc', '-O1', '-w', '-Ilinkhost', '-I../../lib', '-I../sim', '-o', exe + '-ill', 'linkhost/linkhost.c', ill,
                    '../../lib/remote.c', '../../lib/remotefs.c', '../../lib/scrproto.c', '../../lib/scrfast.c'], capture_output=True, text=True)
check('host: ... builds without the cure', r.returncode == 0, r.stderr[-600:])


def run(s, exe=exe):
    p = subprocess.run([exe] + s.split(), capture_output=True, text=True, timeout=300)
    t = p.stdout.split()
    return {a: int(b) for a, b in zip(t[::2], t[1::2])} if p.returncode == 0 else {}


R = {s: run(s) for s in ('lying', 'work', 'pauses', 'enum', 'nocable', 'charger', 'used', 'replug', 'cut')}
g = lambda s, k: R[s].get(k, -1)
for s, what in (('lying', 'an hour next to a computer'), ('work', 'an hour of keys and saves'), ('pauses', 'keys, saves and pauses'),
                ('enum', 'a save and a battery reading at every moment of an enumeration'), ('used', 'a host talking'),
                ('charger', 'a charger'), ('cut', 'a cut-off message')):
    check('host: %s: the OS never runs with the module on, no close hangs' % what, g(s, 'bad') == 0 and g(s, 'hang') == 0, R[s])
check('host: an hour next to a computer, no keys: one opening, and it stays up', g('lying', 'opens') == 1 and g('lying', 'up') == 1, R['lying'])
check('host: an hour of work with a save every 30 s: the computer sees it once', g('work', 'host') <= 2, R['work'])
check('host: 12 pauses of 5 minutes in an hour: at most 9 openings (V200CABLE: the first soon after the first save)', 1 <= g('pauses', 'opens') <= 9, R['pauses'])
check('host: no cable: the module is never powered', g('nocable', 'opens') == 0, R['nocable'])
check('host: a charger: at most 13 looks an hour', 1 <= g('charger', 'opens') <= 13, R['charger'])
check('host: a link in use is back within 500 ms of every save', g('used', 'opens') >= 59 and 0 < g('used', 'gap') <= 500, R['used'])
check('host: the cable put in again: open within 2.5 s', g('replug', 'again') == 1 and g('replug', 'up') == 1, R['replug'])
check('host: a host that stops reading: given up after 2 s', 2000 <= g('cut', 'took') <= 2100, R['cut'])

# ---- V200CABLE: one owner
CABLE = ['asked', 'slow', 'resets', 'giveup', 'session'] + ['random %d' % i for i in range(1, 401)]
with ThreadPoolExecutor(8) as ex:
    R.update(zip(CABLE, ex.map(run, CABLE)))
    I = dict(zip(CABLE[:5] + ['work'], ex.map(lambda s: run(s, exe + '-ill'), CABLE[:5] + ['work'])))
quiet = lambda s: all(g(s, k) == 0 for k in ('bad', 'hang', 'ghosts', 'quick', 'unasked', 'two'))
old = ('lying', 'work', 'pauses', 'enum', 'nocable', 'charger', 'used', 'replug')
check('cable: no device that nobody answers, in all of the above', all(g(s, 'ghosts') == 0 and g(s, 'quick') == 0 for s in old), [s for s in old if g(s, 'ghosts') or g(s, 'quick')])
check('cable: ... which the same hour shows without the cure (the fault of 24 Dec)', I['work'].get('ghosts', 0) > 100, I['work'])
check('cable: not asked for (the default): an hour with a cable, keys and saves: a computer sees nothing', quiet('asked') and g('asked', 'opens') == 0, R['asked'])
check('cable: a computer that needs 9 s for it: not cut off by us before a save', quiet('slow') and 1 <= g('slow', 'host') == g('slow', 'opens'), R['slow'])
check('cable: a computer that resets it on the way: one opening, and it is up in the end', quiet('resets') and g('resets', 'opens') == 1 and g('resets', 'up') == 1, R['resets'])
check('cable: a computer that gave up: no storm of tries', quiet('giveup') and g('giveup', 'opens') <= 13, R['giveup'])
check('cable: after USB Flash our link waits: nothing for 10 s, back later', quiet('session') and g('session', 'soon') == 0 and g('session', 'up') == 1, R['session'])
rs = CABLE[5:]
bad = [(s, R[s]) for s in rs if not quiet(s)]
check('cable: 400 random orders of 400 things: no freeze, no hang, no ghost, never two owners, never back within 100 ms', not bad, bad[:3])
bad = [(s, R[s]) for s in rs if g(s, 'up') != g(s, 'wanted')]
check('cable: ... and at the end of each the cable put in again: up if Remote is on, nothing if not', not bad, bad[:3])
check('cable: ... with and without Remote, and opened often enough to mean something', 50 < sum(g(s, 'wanted') for s in rs) < 350 and sum(g(s, 'opens') for s in rs) > 2000)
# ---- V200CASIOLINK: Screen Receiver's session has the cable
SCREEN = ['screen', 'screen 1', 'ours', 'ours 1', 'screenlazy', 'screenflash'] + ['mixed %d' % i for i in range(1, 401)]
with ThreadPoolExecutor(8) as ex:
    R.update(zip(SCREEN, ex.map(run, SCREEN)))
s = R['screen']
check('screen: ten minutes of keys and saves: one device all the time, the picture follows', quiet('screen') and s.get('started') == s.get('shown') == s.get('checks') == s.get('screens') == 1 and s.get('pics', 0) > 400, s)
check('screen: the cable out: ended within 1.1 s; no start without one; not back by itself', s.get('ended', 9999) <= 1100 and s.get('without') == 0 and s.get('on') == 0 == s.get('opens'), s)
check('screen: ... with Remote on: our link closed for it, and up again when it has ended', quiet('screen 1') and g('screen 1', 'opens') == 2 and g('screen 1', 'up') == 1 and g('screen 1', 'on') == 0, R['screen 1'])
s = R['ours']
check('ours: ten minutes for our own program: the same, one device, the picture follows', quiet('ours') and s.get('started') == s.get('shown') == s.get('screens') == 1 and s.get('ours', 0) > 400, s)
check('ours: the cable out: ended within 1.1 s; not back by itself', s.get('ended', 9999) <= 1100 and s.get('without') == 0 and s.get('on') == 0 == s.get('opens'), s)
check('ours: ... with Remote on: our link closed for it, and up again after', quiet('ours 1') and g('ours 1', 'opens') == 2 and g('ours 1', 'up') == 1 and g('ours 1', 'on') == 0, R['ours 1'])
s = R['screenlazy']
check('screen: nothing changes for ten minutes: one picture, and the key wait sleeps', quiet('screenlazy') and s.get('first') == 1 and s.get('busy') == 0, s)
check('screen: the program closed for a minute: no pictures, asleep; opened again: a new one', s.get('then') == 1 == s.get('state') and s.get('busy2') == 0 and s.get('pics') == 2, s)
check('screen: USB Flash ends it, and none starts beside it', quiet('screenflash') and g('screenflash', 'refused') == 1 and g('screenflash', 'on') == 0, R['screenflash'])
ms = SCREEN[6:]
bad = [(s, R[s]) for s in ms if not quiet(s) or g(s, 'on') or g(s, 'up') != g(s, 'wanted')]
check('screen: 400 more random orders, with it: one owner, ended with the cable, our link up after it if Remote is on', not bad, bad[:3])
check('screen: ... begun often, with pictures', sum(g(s, 'screens') for s in ms) > 4000 and sum(g(s, 'pics') for s in ms) > 4000, (sum(g(s, 'screens') for s in ms), sum(g(s, 'pics') for s in ms)))
n = subprocess.run([exe, 'notes'], capture_output=True, text=True).stdout
check('cable: what happened, for cg100-remote log: in order, a hundred saves in two lines', n.startswith('1 1\n') and re.search(
    r'link opened\n.*a computer answered\n.*the OS has work \(100 times\)\n.*link opened \(100 times\)\n.*for Casio\'s screen\n.*Casio: USB Flash\n.*USB Flash ended\n$', n), n)

# ---- src
bad = []
n = 0
for d in ('../../lib', '../src'):
    for f in sorted(os.listdir(d)):
        if not f.endswith('.c'):
            continue
        s = open(os.path.join(d, f)).read()
        s = re.sub(r'/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), s, flags=re.S)
        for m in re.finditer(r'gint_world_switch\s*\(', s):
            n += 1
            if 'CG_CODEMAP_TEST' in s[max(0, m.start() - 900):m.start()]:
                continue        # (a test build's own)
            fn = s.rfind('\n{', 0, m.start())
            body = s[fn:m.start()]
            if not (f == 'cable.c' and 'cg_remote_hold();' in body and 'int cg_os_run(' in s[max(0, fn - 60):fn + 1]):
                bad.append('%s:%d' % (f, s.count('\n', 0, m.start()) + 1))
check('src: the OS is entered in one place, which holds the link closed (%d in all)' % n, n >= 1 and not bad, bad)
src = open('../../lib/files.c').read() + open('../../lib/battery.c').read() + open('../../lib/power.c').read()
check('src: files, battery and power go through it', src.count('cg_os_run(GINT_CALL(') >= 5, src.count('cg_os_run(GINT_CALL('))
check('src: none of them asks usb_is_open()', 'usb_is_open()) return' not in src and '= usb_is_open()' not in src)
check('src: the screenshot is the theme\'s row', 'cg_remote_row' in open('../src/theme.c').read())

# ---- tool
sys.dont_write_bytecode = True
ld = importlib.machinery.SourceFileLoader('cg100_remote', '../tools/cg100-remote')
mod = importlib.util.module_from_spec(importlib.util.spec_from_loader('cg100_remote', ld))
ld.exec_module(mod)
store = os.path.join(tmp, 'store')
os.makedirs(os.path.join(store, 'Capt'))
big = bytes((i * 7 + (i >> 8)) & 255 for i in range(300001))
open(os.path.join(store, 'BIG.BIN'), 'wb').write(big)
open(os.path.join(store, 'EMPTY.TXT'), 'wb').close()
open(os.path.join(store, 'CG100P.LOG'), 'w').write('CG100+ error log\nstopped in: the USB link\n')
open(os.path.join(store, 'Capt', 'Capt01.bmp'), 'wb').write(b'BM12')


class Fake(mod.Link):
    """the tool's Link with the cable replaced by linkhost's pipe"""

    def __init__(self):
        self.p = subprocess.Popen([exe, 'pipe', store], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.q, self.reopened = [], 0

    def where(self):
        return None

    def reopen(self, old, timeout_s=30):
        self.reopened += self.last == 'reopened'

    def send(self, mtype, payload=b''):
        self.p.stdin.write('cg %s %s\n' % (mtype, payload.hex()))
        self.p.stdin.flush()
        while True:
            l = self.p.stdout.readline().strip()
            if l in ('reopened', 'same', ''):
                self.last = l
                return
            self.q.append(bytes.fromhex(l))

    def read_message(self, timeout_ms=4000):
        b = self.q.pop(0)
        return b[12:28].rstrip(b'\0').decode(), b[28:44].rstrip(b'\0').decode(), b[44:]


L = Fake()
check('tool: ls', sorted(L.ls('')) == ['- Capt', '0 EMPTY.TXT', '300001 BIG.BIN', '42 CG100P.LOG'], sorted(L.ls('')))
check('tool: ... of a folder', L.ls('Capt') == ['4 Capt01.bmp'], L.ls('Capt'))
check('tool: ... that is not there: an error', isinstance(L.ls('Nope'), int))
L.reopened = 0
check('tool: get: 300001 bytes in 3 parts, the link closed for each and back', L.get('BIG.BIN') == big and L.reopened == 3, L.reopened)
check('tool: ... a file in a folder, an empty one', L.get('Capt\\Capt01.bmp') == b'BM12' and L.get('EMPTY.TXT') == b'')
check('tool: ... one that is not there: an error', isinstance(L.get('NO.TXT'), int))
check('tool: rm removes it', L.fs('rm EMPTY.TXT') == ((0, 0), b'') and not os.path.exists(os.path.join(store, 'EMPTY.TXT')))
check('tool: ... and says when there is none', isinstance(L.fs('rm EMPTY.TXT'), int))
t = L.log()
check('tool: log: the error log, then the battery log', 'stopped in: the USB link' in t and 'Battery log:\n(none)' in t, t)
check('tool: ... and who had the cable', re.search(r'USB cable \(since CG100\+ started\):\n\d+\.\d s ago: ', t), t)
L.send('shot')
app, typ, data = L.read_message()
w, h, fmt = struct.unpack('<III', data[:12])
check('tool: shot: 396 x 224, every row through cg_remote_row', (typ, len(data)) == ('image', 12 + 396 * 224 * 2), (typ, len(data)))
L.p.stdin.close()
check('tool: nothing ran with the module on', L.p.wait() == 0)
h = subprocess.run([sys.executable, '../tools/cg100-remote', '--help'], capture_output=True, text=True).stdout
check('tool: --help has ls, get, rm and log', all('cg100-remote ' + k in h for k in ('ls', 'get=', 'rm=', 'log')))
shutil.rmtree(tmp)
print('v110linktest: passed %d of %d' % (passed, total))
