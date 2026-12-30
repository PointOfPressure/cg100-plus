"""V103PERF: how long a key takes on the emulated calculator (Casio's OS 02.20, the loader, CGOS.g3a and its parts), and where the time
goes. v103perftest.py checks them (v103perftest.txt); docs/reports/REPORT-v103perf.md has them before and after.
  v103perfemu.py [word ...] [set=still|anim|dark]     a table: ms from the press to the first change of the panel, to the last, to the end of the work
  v103perfemu.py prof SCREEN [KEY-NUMBER]             the functions the time of that key went to: by themselves, and with what they call
  OLD=folder: another build (its CGOS.g3a, parts, and ELF as 'elf')
cgemu runs 45 million instructions a second with no caches or bus waits: the numbers compare builds and screens, they are no real times."""
import bisect, os, re, subprocess, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('CG_V200ANIM_WORK', os.path.join(HERE, 'out', 'v103perf'))
import emustore                                         # noqa: E402
import v200animemu as A                                 # noqa: E402

SETS = {'still': {'MENUANIM': 0, 'CARET': 0, 'CARETBLINK': 0}, 'anim': {'MENUANIM': 1}, 'dark': {'MENUANIM': 0, 'THEME': 23, 'full': 1},
        'quest': {'MENUANIM': 0, 'CARET': 0, 'CARETBLINK': 0, 'HOMEQ': 1}}
F3 = 'XTT SQUARE MINUS 2 XTT MINUS 3 EXE SIN XTT RPAR EXE 2 XTT PLUS 1 EXE'
FAM = ('XTT SQUARE COMMA SHIFT 4 0 COMMA 2 SHIFT 5 EXE ALPHA XTT XTT SQUARE COMMA SHIFT 4 ALPHA XTT SHIFT LPAR 1 COMMA 2 COMMA 3 SHIFT 5 EXE')
NUMS = ' '.join('%d EXE' % k for k in (1, 2, 3, 4, 5, 6, 7, 8))
# name: the keys before (from HOME), the keys measured
SCREENS = {
    'HOME': ('RIGHT', 'RIGHT DOWN LEFT UP PGDOWN PGUP TOOLS BACK'),
    'HOME search': ('SHIFT CATALOG', 'Q U A D DOWN DOWN BACK'),
    'Calculate typing': ('1 1 PLUS 2 EXE', '1 PLUS 2 FRAC 3 RIGHT LEFT DEL EXE UP UP DOWN DOWN SQRT'),
    'Calculate history': ('3 FRAC 4 RIGHT PLUS 5 EXE SQRT 8 EXE 2 POW 1 0 EXE 7 MUL 8 EXE', 'UP UP UP UP DOWN DOWN 1 2 EXE'),
    'Calculate menus': ('1 PLUS 2 EXE', 'TOOLS DOWN DOWN BACK SETTINGS DOWN DOWN DOWN OK BACK BACK FORMAT BACK CATALOG DOWN DOWN BACK VARIABLE DOWN BACK'),
    'Graph list': ('5 ' + F3, 'UP UP DOWN TOOLS DOWN BACK SETTINGS BACK 1'),
    'Graph': ('5 ' + F3 + ' NEXTTAB', 'EXE RIGHT LEFT UP PLUS MINUS TOOLS DOWN BACK'),
    'Trace': ('5 ' + F3 + ' NEXTTAB EXE TOOLS', '3 RIGHT RIGHT RIGHT LEFT DOWN RIGHT RIGHT UP DOWN OK BACK'),
    'Trace, family': ('5 ' + FAM + ' NEXTTAB EXE TOOLS', '3 RIGHT RIGHT DOWN DOWN DOWN LEFT UP'),
    'Graph Solve': ('5 ' + F3 + ' NEXTTAB EXE TOOLS 2', '1 OK RIGHT BACK TOOLS 2 4 OK OK RIGHT BACK'),
    'View Window': ('5 ' + F3 + ' NEXTTAB DOWN', 'OK DOWN DOWN ALPHA ALPHA 5 EXE BACK'),
    'Table': ('5 ' + F3 + ' NEXTTAB EXE NEXTTAB', 'DOWN DOWN DOWN DOWN RIGHT LEFT UP TOOLS BACK'),
    'Equation': ('2', 'DOWN DOWN UP OK DOWN BACK 1 2 1 EXE 3 EXE 2 EXE EXE BACK'),
    'Trig Solve': ('2 DOWN DOWN DOWN EXE SIN 2 XTT RPAR SHIFT LPAR COS XTT RPAR EXE', 'NEXTTAB TOOLS BACK PREVTAB'),
    'Distribution': ('3', 'DOWN UP OK DOWN 5 EXE BACK'),
    'Statistics': ('4 ' + NUMS, 'UP UP UP UP DOWN RIGHT LEFT TOOLS DOWN BACK SETTINGS DOWN BACK 9 EXE'),
    'Spreadsheet': ('FRAC', 'DOWN DOWN RIGHT 1 2 EXE UP LEFT TOOLS BACK'),
    'Geometry': ('COMMA', 'RIGHT LEFT 1'),
    'Financial': ('EXP', 'RIGHT DOWN OK DOWN'),
    'Prob Sim': ('SIN', 'DOWN DOWN OK EXE'),
    'System': ('TAN', 'DOWN DOWN DOWN UP OK DOWN BACK'),
    'Database': ('SQRT', 'DOWN DOWN UP OK BACK DOWN OK DOWN DOWN BACK'),
    'Periodic Table': ('SQRT OK', 'RIGHT RIGHT DOWN OK BACK PLUS'),
    'Formulae': ('SQRT DOWN DOWN DOWN OK', 'OK DOWN PGDOWN OK DOWN BACK'),
    'Notes': ('3 OK TOOLS', '2 DOWN DOWN UP PGDOWN PLUS BACK'),
    'Sliders': ('5 ALPHA XTT LPAR XTT PLUS ALPHA SQRT RPAR SQUARE PLUS ALPHA POW EXE NEXTTAB OK TOOLS', '4 RIGHT RIGHT LEFT DOWN RIGHT 2 EXE BACK'),
    'Circle': ('5 XTT SQUARE PLUS ALPHA MINUS SQUARE SHIFT LPAR 9 EXE NEXTTAB', 'OK RIGHT UP PLUS'),
    'Question list': ('', '0 DOWN DOWN PGDOWN T A OK BACK BACK 0'),
    'Question solver': ('SHIFT CATALOG S U V A T', 'EXE DOWN 0 EXE DOWN 9 EXE 2 EXE NEXTTAB DOWN DOWN PGDOWN PREVTAB'),
    'Question solver, stats': ('SHIFT CATALOG H Y P O T H E S I S', 'EXE DOWN DOWN DOWN UP'),
    'Must Know': ('SHIFT CATALOG L E A R N', 'EXE DOWN DOWN PGDOWN UP'),
    'CG100+ settings': ('TAN UP', 'OK DOWN OK OK DOWN DOWN'),
    'My files': ('CATALOG 7 MINUS', 'OK DOWN DOWN UP UP'),
    'My files, table': ('CATALOG 7 MINUS OK', 'OK DOWN DOWN RIGHT PGDOWN BACK'),
    'My files, text': ('CATALOG 7 MINUS OK DOWN', 'OK DOWN DOWN PGDOWN PLUS BACK'),
    'My files, picture': ('CATALOG 7 MINUS OK DOWN DOWN', 'OK PLUS RIGHT RIGHT MINUS BACK'),
    'Undo': ('1 1 2 3 PLUS 4', 'AC SHIFT BACK'),
    'Conic Graphs': ('8 EXE', 'DOWN DOWN OK'),
    'Memory': ('COS', 'DOWN NEXTTAB PREVTAB'),
    'Apps, one': ('', '1 HOME 2 HOME 3 HOME 4 HOME 5 HOME 6 HOME 7 HOME 8 HOME 1 HOME 2 HOME 5 HOME'),
    'Apps, two': ('', '9 HOME XTT HOME FRAC HOME SQRT HOME POW HOME SQUARE HOME EXP HOME COMMA HOME SIN HOME COS HOME TAN HOME POW HOME'),
    'Recursion': ('7', 'DOWN DOWN UP TOOLS BACK SETTINGS BACK'),
}


# the biggest lists, and what is held in them: the keys before (from HOME), the keys held. After a / it starts from HOME again: where the
# cursor is after RIGHT was held hangs on whether one more repeat fits in, and DEL costs 11 ms a step from the line's end, 18 from its middle
HELD = {
    'HOME': ('', 'RIGHT DOWN'),
    'Catalog': ('1 1 CATALOG', 'DOWN UP PGDOWN'),
    'HOME search': ('SHIFT CATALOG S', 'DOWN UP PGDOWN'),
    'Settings': ('1 SETTINGS', 'DOWN UP'),
    'System': ('TAN', 'DOWN UP'),
    'Language': ('TAN DOWN DOWN OK', 'DOWN UP'),
    'Database': ('SQRT', 'DOWN UP PGDOWN'),
    'Periodic Table': ('SQRT OK', 'DOWN RIGHT'),
    'Constants': ('SQRT DOWN OK DOWN DOWN OK', 'DOWN UP PGDOWN'),
    'Formulae, booklet': ('SQRT DOWN DOWN DOWN OK OK', 'DOWN UP PGDOWN'),
    'Python Catalog': ('POW CATALOG', 'DOWN UP PGDOWN'),
    'Financial': ('EXP', 'DOWN RIGHT'),
    'Geometry': ('COMMA', 'RIGHT LEFT'),
    'Prob Sim': ('SIN', 'DOWN UP'),
    'My files, table': ('CATALOG 7 MINUS OK OK', 'DOWN UP RIGHT PGDOWN'),
    'My files, text': ('CATALOG 7 MINUS OK DOWN OK', 'DOWN UP PGDOWN'),
    'Must Know': ('SHIFT CATALOG L E A R N EXE', 'DOWN UP PGDOWN'),
    'Sliders': ('5 ALPHA XTT LPAR XTT PLUS ALPHA SQRT RPAR SQUARE PLUS ALPHA POW EXE NEXTTAB OK TOOLS 4', 'RIGHT LEFT'),
    'Conic Graphs': ('8 EXE', 'DOWN UP'),
    'Spreadsheet': ('FRAC', 'DOWN RIGHT UP'),
    'Statistics': ('4 ' + NUMS, 'DOWN UP RIGHT'),
    'Notes': ('3 OK TOOLS 2 PLUS', 'DOWN UP PGDOWN'),
    'Table': ('5 ' + F3 + ' NEXTTAB EXE NEXTTAB', 'DOWN UP'),
    'Graph': ('5 ' + F3 + ' NEXTTAB EXE', 'RIGHT'),
    'Trace': ('5 ' + F3 + ' NEXTTAB EXE TOOLS 3', 'RIGHT LEFT'),
    'Calculate history': ('1 ' + '1 FRAC 7 EXE 2 SQUARE EXE ' * 20, 'UP DOWN'),
    'Calculate cursor': ('1 1 2 3 4 5 6 PLUS SIN 3 0 RPAR PLUS SQRT 2 RIGHT MUL 9 8 7 6 5 4 3 2 1 PLUS 1 2 3 4 5 6 7 8 9', 'LEFT RIGHT / DEL'),
}


def build():
    A.build()
    emustore.link('v103perf_emu', A.WORK + '/perf')


def samples():
    """files for My files: a text, a table and a picture, the same ones each time"""
    from PIL import Image
    d = A.WORK + '/samples'
    if not os.path.exists(d + '/P.PNG'):
        os.makedirs(d, exist_ok=True)
        open(d + '/N.TXT', 'w').write(''.join('%d. A line of notes that is longer than the screen is wide, so it goes over to the next.\n\n' % i for i in range(1, 400)))
        open(d + '/D.CSV', 'w').write('Name,Height,Mass,Age,Score\n' + ''.join('P%d,%d,%.1f,%d,%d\n' % (i, 140 + i * 7 % 50, 40 + i * 13 % 47 + .5, 11 + i % 8, i * 37 % 101) for i in range(1, 500)))
        im = Image.new('RGB', (900, 640))
        im.putdata([(x * 255 // 900, y * 255 // 640, (x ^ y) & 255) for y in range(640) for x in range(900)])
        im.save(d + '/P.PNG')
    return [(d + '/' + a, 'My files\\' + b) for a, b in (('N.TXT', 'NOTES.TXT'), ('D.CSV', 'DATA.CSV'), ('P.PNG', 'PIC.PNG'))]


def state(name, g3a=None, screen=''):
    if screen == 'Question list' and name == 'still': name = 'quest'       # (0 on HOME opens it with that setting only)
    files = 'files' in screen or screen == 'Database'                         # (an empty calculator makes the folder there: a write to the flash, 40-60 ms)
    return A.installed(TAG + name + ('-files' if files else ''), SETS[name], g3a, samples() if files else ())


TAG = ''


def run(st, *steps):
    p = subprocess.run([A.WORK + '/perf', A.E.FLASH, 'load=' + st, *[s for s in steps if s]], capture_output=True, timeout=1800, cwd=A.WORK)
    return p.stdout.decode('latin1') + p.stderr.decode('latin1')


LETTERS = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))


def tap(k, gap=430):
    return ['down=' + LETTERS.get(k, k), 'wait=70', 'up=' + LETTERS.get(k, k), 'wait=%d' % gap]


def parse(o):
    r = []
    for l in re.findall(r'^KEY (.*)', o, re.M):
        f = l.split()
        d = {'key': f[0], 'notes': []}
        for x in f[1:]:
            k, v = x.split('=', 1)
            if k == 'bursts': d[k] = [float(b) for b in v.split(',') if b]
            elif k in ('first', 'last', 'busy', 'awake', 'pixels'): d[k] = float(v)
            else: d['notes'].append((k, float(v)))
        r.append(d)
    return r


def keys(name, st='still', g3a=None, ms=1200):
    """[{key, first, last, busy, awake ...}] for the keys of that screen"""
    before, meas = SCREENS[name]
    o = run(state(st, g3a, name), 'wait=300', *[x for k in before.split() for x in tap(k)], 'wait=1500',
            *['key=%s:70:%d' % (LETTERS.get(k, k), ms) for k in meas.split()])
    r = parse(o)
    if len(r) != len(meas.split()) or 'FAULT' in o: print(name, 'FAILED', o[-300:])
    for d, k in zip(r, meas.split()): d['key'] = k
    return r


def held(name, st='still', g3a=None, ms=2500):
    """[{key, n, mean, worst, after, awake}]: a key held for ms: the steps shown, ms between them (once it repeats), how long after the
    release the last one came, ms of work a step"""
    before, meas = HELD[name]
    return [x for m in meas.split(' / ') for x in held_from(name, before, m, st, g3a, ms)]


def held_from(name, before, meas, st, g3a, ms):
    r = []
    s0 = state(st, g3a, name)
    t = '%s/%sheld-%s-%s-%s' % (A.WORK, TAG, re.sub(r'\W', '', name), meas.split()[0], st)
    o = run(s0, 'wait=300', *[x for k in before.split() for x in tap(k)], 'wait=1500', 'panel=%s-0.png' % t,
            *[x for i, k in enumerate(meas.split()) for x in ('key=%s:%d:%d' % (LETTERS.get(k, k), ms, ms + 900), 'panel=%s-%d.png' % (t, i + 1))])
    if 'FAULT' in o: print(name, 'FAILED', o[-300:])
    for k, d in zip(meas.split(), parse(o)):
        b = [x for x in d['bursts'] if x < ms + 250]
        g = [y - x for x, y in zip(b, b[1:]) if x > 700]            # (before that: the wait for the first repeat)
        r.append({'key': k, 'n': len(b), 'mean': sum(g) / len(g) if g else 0, 'worst': max(g) if g else 0, 'after': b[-1] - ms if b else 0,
                  'awake': d['awake'] / max(1, len(b))})
    return r


def panels(name, st='still', g3a=None, ms=1200):
    """the panel after each of that screen's keys, as pictures' pixels"""
    from PIL import Image
    before, meas = SCREENS[name]
    t = '%s/%s%s-%s' % (A.WORK, TAG, re.sub(r'\W', '', name), st)
    o = run(state(st, g3a, name), 'wait=300', *[x for k in before.split() for x in tap(k)], 'wait=1500',
            *[x for i, k in enumerate(meas.split()) for x in tap(k, ms) + ['panel=%s-%d.png' % (t, i)]])
    if 'FAULT' in o: print(name, 'FAILED', o[-300:])
    return [Image.open('%s-%d.png' % (t, i)).convert('RGB').tobytes() for i in range(len(meas.split()))]


def symbols():
    s = []
    for l in subprocess.run([A.NM, '-n', A.ELF], capture_output=True, text=True).stdout.split('\n'):
        p = l.split()
        if len(p) == 3 and p[1] in 'tTwW': s.append((int(p[0], 16), p[2].lstrip('_')))
    for l in open(A.ELF + '.map', errors='replace') if os.path.exists(A.ELF + '.map') else ():     # (the parts' are in the map only)
        m = re.match(r' +0x(00[6-9a-e][0-9a-f]{5}) +(\w[\w.]*)$', l)
        if m: s.append((int(m[1], 16), m[2].lstrip('_')))
    return sorted(s)


def profile(name, which, st='still', every=10, g3a=None, ms=1200):
    """(samples, by themselves, with what they call, callers: Counters by function) of one key"""
    before, meas = SCREENS[name]
    m = meas.split()
    o = run(state(st, g3a, name), 'wait=300', *[x for k in before.split() + m[:which] for x in tap(k)], 'wait=1500', 'prof=%d' % every,
            'key=%s:70:%d' % (LETTERS.get(m[which], m[which]), ms))
    return stacks(o)


def stacks(o):
    s = symbols()
    ad = [a for a, _ in s]

    def fn(a):
        if a >= 0x80000000: return 'OS'
        i = bisect.bisect_right(ad, a) - 1
        return s[i][1].split('.')[0] if i >= 0 and a - ad[i] < 65536 else '%x' % a
    own, incl, n, pairs = Counter(), Counter(), 0, Counter()
    for c, st in re.findall(r'^PROF (\d+) (.*)', o, re.M):
        c, f = int(c), [fn(int(x, 16)) for x in st.split()]
        n += c
        own[f[0]] += c
        for x in set(f): incl[x] += c
        if len(f) > 1: pairs[f[0] + ' < ' + f[1]] += c
    return n, own, incl, pairs


SLOW3 = 'SIN 9 0 XTT RPAR POW 3 RIGHT EXE COS 9 0 XTT SQUARE RPAR EXE XTT SIN 9 9 XTT RPAR EXE'


def bar_gone():
    """Trace goes to the next curve, its key points take long and none is at the cursor: the panel then, and with no loading bar at all"""
    from PIL import Image
    r = []
    for no in (0, 1):
        f = '%s/bar-%d.png' % (A.WORK, no)
        o = run(state('still'), 'wait=300', 'poke=%x:%02x' % (A.sym('work_no_bar'), no), *[x for k in ('5 ' + SLOW3 + ' NEXTTAB EXE TOOLS 3 RIGHT').split() for x in tap(k)],
                'wait=3000', *tap('DOWN'), 'wait=900', 'panel=' + f[:-4] + '-on.png', 'wait=4000', 'panel=' + f)
        if 'FAULT' in o: return False, False
        r += [Image.open(f[:-4] + '-on.png').convert('RGB').tobytes(), Image.open(f).convert('RGB').tobytes()]
    return r[0] != r[2], r[1] == r[3]


TIMES = os.path.join(HERE, 'v103perftest.txt')
DARKKEYS = ['Calculate menus', 'Statistics', 'Graph']              # (... and of SCREENS: a popup darkens what is behind it)
DARK = ['HOME', 'Graph', 'Periodic Table', 'Statistics']         # (of HELD: a theme's own cost)


def measured():
    """{line's name: [ms ...]}: a screen's keys (first change, last change, end of the work), a held key (between two steps, work a step)"""
    for s in ('still', 'dark'): state(s)
    state('still', screen='files')
    state('still', screen='Question list')
    r = {}
    with ThreadPoolExecutor(8) as ex:
        a = [('%s | %s' % ('key', s), ex.submit(keys, s)) for s in SCREENS] + [('%s | %s' % ('dark key', s), ex.submit(keys, s, 'dark')) for s in DARKKEYS]
        b = [('%s | %s' % (t, s), ex.submit(held, s, t)) for t, l in (('still', HELD), ('dark', DARK)) for s in l]
        for n, f in a:
            for i, d in enumerate(f.result()):              # (without the cursor's blinks, every half second after the key)
                sent = d['bursts'] or [d['first']]
                last = [x for x, y in zip(sent, [-1e9] + sent) if not 485 < x - y < 515][-1]
                blink = d['busy'] > last + 400 and ((d['busy'] - last + 15) % 500 < 30 or 995 < d['busy'] < 1010 or d['awake'] < last + 6)       # (the clock's second: 5 ms awake, whenever it comes)
                # (V210PACK: the same second after a key whose work goes on behind its last change: awake all in all, less those 5 ms)
                far = not blink and d['busy'] > last + 400 and d['awake'] < last + 60
                r['%s | %d %s' % (n, i + 1, d['key'])] = [d['first'], last, last if blink else max(last, d['awake'] - 5) if far else d['busy']]
        for n, f in b:
            for d in f.result(): r['%s | held %s' % (n, d['key'])] = [d['mean'], d['awake']]
    return r


# what reads the storage as it opens (Python's list of files): where they lie, and so the length of CGOS.g3a, is 20 ms of it
# (Memory's second tab is the list of the storage itself: 4 ms a file, and V210PACK has two more, 124 ms for 115 with the same storage)
FLASH = {'key | Apps, two | 9 POW', 'key | Memory | 2 NEXTTAB'}


def compare(update):
    """v103perftest: (name, ok, why) for each screen: no key's time over a tenth (and 3 ms) above v103perftest.txt"""
    if A.missing(): return [('emu: needs %s' % A.missing(), False, 'not here')]
    build()
    new = measured()
    if update:
        with open(TIMES, 'w') as f:
            f.write('# ms in the emulated calculator (v103perfemu.py): a key: first change of the panel, last change, end of the work;\n'
                    '# a held key: from one step to the next, work a step. Written by  v103perftest.py --update  Only ever quicker, or say why.\n')
            for k, v in new.items(): f.write('%s = %s\n' % (k, ' '.join('%.1f' % x for x in v)))
    old = {k: [float(x) for x in v.split()] for k, v in (l.rstrip('\n').split(' = ') for l in open(TIMES) if l[0] != '#')}
    r = {}
    for k, v in old.items():
        s = ' | '.join(k.split(' | ')[:2])
        r.setdefault(s, [])
        if k not in new: r[s].append('%s: not measured' % k)
        # (a graph that is quick enough is drawn once, not roughly first: its first change is later, and its last long before the last there was)
        elif not (k[:3] == 'key' and new[k][1] < v[1] * .75 and new[k][0] < v[1] * .75) and any(n > o * 1.1 and n > o + (30 if k in FLASH else 3) for n, o in zip(new[k], v)):
            r[s].append('%s: %s ms, was %s' % (k.split(' | ')[2], '/'.join('%.0f' % x for x in new[k]), '/'.join('%.0f' % x for x in v)))
    return [('emu: ' + s, not bad, '; '.join(bad)) for s, bad in r.items()]


def main():
    global TAG
    a = sys.argv[1:]
    opt = dict(x.split('=', 1) for x in a if '=' in x)
    a = [x for x in a if '=' not in x]
    if A.missing(): sys.exit('needs: %s' % A.missing())
    g3a = None
    if 'OLD' in opt:
        A.ELF, TAG = opt['OLD'] + '/elf', 'old_'
        A.sym.__defaults__ = (A.ELF,)
        g3a = opt['OLD'] + '/CGOS.g3a'
    st = opt.get('set', 'still')
    build()
    state(st, g3a)
    if a and a[0] == 'prof':
        n, own, incl, pairs = profile(a[1], int(a[2]) - 1 if len(a) > 2 else 0, st, g3a=g3a)
        print('%d samples (%.1f ms)' % (n, n / 10))
        for t, c in (('by itself', own), ('with what it calls', incl), ('by itself, and who called', pairs)):
            print(t)
            for k, v in c.most_common(int(opt.get('top', 25))): print('  %5.1f%% %7.1f ms  %s' % (100 * v / n, v / 10, k))
        return
    if a and a[0] == 'cmp':                             # OLD's panel after each key against this build's: the same pixels?
        want, bad, old = [s for s in SCREENS if not a[1:] or any(w.lower() in s.lower() for w in a[1:])], 0, {}
        with ThreadPoolExecutor(10) as ex:
            old = dict(zip(want, ex.map(lambda s: panels(s, st, g3a), want)))
            TAG = ''
            state(st)
            for s, new in zip(want, ex.map(lambda s: panels(s, st), want)):
                for i, k in enumerate(SCREENS[s][1].split()):
                    n = sum(old[s][i][p:p + 3] != new[i][p:p + 3] for p in range(0, len(new[i]), 3)) if old[s][i] != new[i] else 0
                    if n: print('  %s, key %d (%s): %d pixels differ' % (s, i + 1, k, n))
                    bad += n > 0
        return print('cmp: %d screens, %d keys, %d differ' % (len(want), sum(len(SCREENS[s][1].split()) for s in want), bad))
    if a and a[0] == 'held':
        want = [s for s in HELD if not a[1:] or any(w.lower() in s.lower() for w in a[1:])]
        with ThreadPoolExecutor(10) as ex:
            for s, r in zip(want, ex.map(lambda s: held(s, st, g3a), want)):
                print(s)
                for d in r: print('  %-9s %3d steps  every %6.1f ms, worst %6.1f  last %6.1f after release  work a step %6.1f ms' % (d['key'], d['n'], d['mean'], d['worst'], d['after'], d['awake']))
        return
    want = [s for s in SCREENS if not a or any(w.lower() in s.lower() for w in a)]
    with ThreadPoolExecutor(10) as ex:
        for s, r in zip(want, ex.map(lambda s: keys(s, st, g3a), want)):
            print(s)
            for d in r: print('  %-9s first %7.1f  last %7.1f  busy %7.1f  awake %7.1f  px %7d  in %d' % (d['key'], d['first'], d['last'], d['busy'], d['awake'], d['pixels'], len(d['bursts'])))


if __name__ == '__main__': main()
