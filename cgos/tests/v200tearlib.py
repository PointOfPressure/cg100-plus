"""V200TEAR: CG100+ in cgemu with a panel that is scanned (casio-cg50, branch v200tear, emu_go/panelscan.go): lines are read out of the
panel's memory at the refresh rate while the program writes to it, a DMA takes its time, a CPU write waits for the bus. A refresh that
showed rows of two pictures counts as torn.

What the real panel's numbers are is not known, so there are several PANELS, slow and quick ones, and some that don't say which line
they are on (command 0x45).

    python3 tests/v200tearlib.py [--base FOLDER] [scenario ...]      the table for a build (FOLDER: CGOS.g3a, its parts, build-cg/cgos)"""
import os, re, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.setdefault('CG_V200ANIM_WORK', os.environ.get('CG_V200TEAR_WORK', os.path.join(HERE, 'out', 'v200tear')))
import emustore                                         # noqa: E402
import v200animemu as A                                 # noqa: E402
import v101emu as E                                     # noqa: E402
EMU = os.environ.get('CG_TEAR_EMU', os.path.expanduser('~/dev/cg100/casio-emu/casio-cg50-v200tear/emu_go'))
# HZ:LINES:TOP:DMA ms a frame:ns a CPU write:0x45
PANELS = {'60 Hz': '60:240:8:9:85:yes', '60 Hz, slow bus': '60:240:8:13:120:yes', '60 Hz, quick bus': '60:232:4:6:68:yes',
          '70 Hz': '70:236:6:9:85:yes', '50 Hz': '50:260:20:9:85:yes',
          'no line': '60:240:8:9:85:zero', 'a stuck line': '60:240:8:9:85:stuck', 'noise for a line': '60:240:8:9:85:noise'}
NOTE = '\n\n'.join('%d. ' % i + 'The sum of the angles in a triangle is 180 degrees, so the third one is what is left of it. ' * (1 + i % 3) for i in range(1, 15)).encode()
MINE = [('My files\\' + n, b) for n, b in [('Note %02d.txt' % i, b'%d\n' % i) for i in range(1, 15)] + [('A long note.txt', NOTE), ('A table.csv', b''.join(b'%d,%d,%d\n' % (i, i * i, i ** 3) for i in range(40)))]]
FILES = [('file%02d' % i, b'%d\n' % i * (40 * i)) for i in range(1, 25)]
QUEST = ['CATALOG', '5', '1', 'SQUARE', 'MUL', 'DIV', 'COS', '9', '8', 'EXE']
MY = ['SQRT', 'DOWN', 'DOWN', 'OK']
SPHERE = '9 OK 1 DOWN DOWN OK OK 0 EXE 0 EXE 0 EXE 2 EXE EXE NEXTTAB EXE'.split()
# name: keys from HOME, the key held, for how long
HOLD = {'files': (['COS', 'NEXTTAB'], 'DOWN', 2600), 'files, UP': (['COS', 'NEXTTAB', 'UP'], 'UP', 2600),
        'settings': (['1', 'SETTINGS'], 'DOWN', 2600), 'catalog': (['1', 'CATALOG', 'UP', 'OK'], 'DOWN', 2600),
        'question': (QUEST, 'DOWN', 2600), 'home': ([], 'RIGHT', 2600), 'home, DOWN': ([], 'DOWN', 1500),
        'table': (['4'] + [x for i in range(1, 10) for x in (str(i), 'EXE')], 'UP', 2000),
        'my files': (MY, 'DOWN', 2600), 'a note': (MY + ['OK'], 'DOWN', 2600), 'a table file': (MY + ['DOWN', 'OK'], 'DOWN', 2600),
        'turning': (SPHERE, 'RIGHT', 2600), 'pages': (QUEST, 'PGDOWN', 2600)}
# single keys, one after another
TAPS = {'tap: files': (['COS', 'NEXTTAB'], ['DOWN'] * 10), 'tap: home': ([], ['RIGHT', 'RIGHT', 'DOWN', 'DOWN', 'DOWN', 'LEFT', 'UP']),
        'tap: open, close': ([], ['1', 'TOOLS', 'BACK', 'SETTINGS', 'BACK', 'HOME', '5', 'HOME'])}


def setup():
    os.makedirs(WORK, exist_ok=True)
    os.chmod(WORK, 0o700)
    emustore.link('v200tear_emu', os.path.join(WORK, 'drv'), EMU)
    files = []
    for n, b in [(n + '.txt', b) for n, b in FILES] + MINE:
        p = os.path.join(WORK, re.sub(r'\W', '', n[:-4]) + n[-4:])
        if not os.path.exists(p) or open(p, 'rb').read() != b: open(p, 'wb').write(b)
        files.append((p, n))
    return files


def run(state, keys, held, ms, panel, phase=0.0, name='x', shots=None, elf=None):
    """a key held (held a list: tapped one after another): the driver's numbers"""
    pre = [x for k in keys for x in ('press=' + k, 'wait=700')]
    how = [x for k in held for x in ('press=' + k, 'wait=450')] if isinstance(held, list) else ['down=' + held, 'wait=%d' % ms, 'up=' + held, 'wait=400']
    bp = ['bpt=%x:900' % A.sym('anim_frame', elf)] if elf else []
    o = A.drv('load=' + state, 'scan=%s:%g' % (panel, phase), *pre, 'wait=300', 'scanned=before', *bp, 't0', *how, 'scanned=held' + (':' + shots if shots else ''),
              'scan=off', 'wait=100', 'panel=%s.png' % name)
    m = re.findall(r'scanned held (.*)', o)
    if not m: raise RuntimeError(o[-500:])
    d = {k: int(v) for k, v in re.findall(r'(\w+) (\d+)', m[0])}
    d['frames'] = len(re.findall(r'^BP ', o[o.rfind('\nt0'):], re.M))
    d['log'] = o
    return d


LOOKS = {'Light': dict(THEME=0, MENUANIM=1), 'OLED full': dict(THEME=22, full=1, MENUANIM=1), 'Light, no animations': dict(THEME=0, MENUANIM=0)}
# the lists, tables and texts that scroll: what a held key leaves on the panel is compared with single keys
SCROLLS = ['files', 'files, UP', 'my files', 'a note', 'a table file', 'settings', 'catalog', 'question', 'home', 'home, DOWN', 'table', 'pages']


def pics(o, name='held'):
    return re.findall(r'^pic %s (\w+)' % name, o, re.M)


def pages(state, s, panel, n=110, shots=None):
    """the pictures of a scenario's key pressed n times, one at a time and everything still in between: the pages a list has"""
    keys, key, _ = HOLD[s]
    o = A.drv('load=' + state, 'scan=%s:0' % panel, *[x for k in keys for x in ('press=' + k, 'wait=700')], 'wait=300', 'pics=' + shots if shots else '', 'scanned=before',
              *[x for i in range(n) for x in ('press=' + key, 'wait=120')], 'scanned=held')
    return pics(o, 'before')[-1:] + pics(o)


def started(tag, look, vals, g3a, files, panel):
    """CG100+'s HOME, started on that panel (it looks at it once, in its first key wait): a state"""
    off = A.installed('%s_%s_off' % (tag, re.sub(r'\W', '', look)), vals, g3a, files, start=False)
    st = os.path.join(WORK, re.sub(r'\W', '', '%s_%s_%s' % (tag, look, panel)) + '.state')
    key = E.sha(off, WORK + '/drv')
    if not os.path.exists(st) or not os.path.exists(st + '.key') or open(st + '.key').read() != key:
        o = A.drv('load=' + off, 'scan=%s:0' % PANELS[panel], 'launch=CGOS.g3a', 'wait=2500', 'scan=off', 'save=' + st)
        if emustore.STARTED not in o: raise RuntimeError(o[-400:])
        open(st + '.key', 'w').write(key)
    return st


def scenario(s):
    if s in HOLD: return HOLD[s]
    k, t = TAPS[s]
    return k, t, 0


if __name__ == '__main__':
    a = sys.argv[1:]
    base = a.pop(a.index('--base') + 1) if '--base' in a else None
    if base: a.remove('--base')
    g3a, elf = (os.path.join(base, 'CGOS.g3a'), os.path.join(base, 'build-cg/cgos')) if base else (E.NORMAL, A.ELF)
    pan = a.pop(a.index('--panel') + 1).split('/') if '--panel' in a else ['60 Hz']
    if '--panel' in a: a.remove('--panel')
    files, tag = setup(), 'base' if base else 'new'
    looks = LOOKS
    with ThreadPoolExecutor(8) as ex: st = dict(zip([(p, l) for p in pan for l in looks], ex.map(lambda x: started(tag, x[1], looks[x[1]], g3a, files, x[0]), [(p, l) for p in pan for l in looks])))
    names = a or list(HOLD) + list(TAPS)
    jobs = [(p, l, s, ph) for p in pan for l in looks for s in names for ph in (0.0, 0.5)]
    with ThreadPoolExecutor(8) as ex:
        R = list(ex.map(lambda j: run(st[j[:2]], *scenario(j[2]), PANELS[j[0]], j[3], '%s_%s' % (tag, re.sub(r'\W', '', ''.join(map(str, j)))), WORK + '/torn_%s_%s' % (tag, re.sub(r'\W', '', ''.join(map(str, j)))), elf), jobs))
    print('%-18s %-22s %-18s %8s %6s %6s %6s %6s %6s %6s' % ('panel', 'look', 'what', 'changed', 'torn', 'pics', 'seen', 'sends', 'reads', 'frames'))
    for i in range(0, len(jobs), 2):
        x, y = R[i], R[i + 1]
        print('%-18s %-22s %-18s %8d %6d %6d %6d %6d %6d %6d' % (*jobs[i][:3], *[x[k] + y[k] for k in ('changed', 'torn', 'pictures', 'seen', 'sends', 'reads', 'frames')]))
