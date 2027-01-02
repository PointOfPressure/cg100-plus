"""V210PERF: what 2.1 brings, timed as v103perfemu.py times the rest: a table of ms from a key to the last change of the panel, on a calculator that has
everything on it: every part, giac, all subjects' notes, all subjects ticked. v210perftest.py checks the times (v210perftest.txt).
  v210perfemu.py [word ...] [set=still|dark|oled|rad]  the table
  v210perfemu.py prof SCREEN [KEY-NUMBER] [set=...]    where the time of that key went (v103perfemu.py's profile)
  v210perfemu.py heap [word ...] [set=...]             each screen: the least memory there was between two keys (free, or in parts that would be closed for
                                                       it), and whether a request got nothing
  v210perfemu.py opens [word ...] [set=...]            the first and the second opening of what is in each part, the start, off and on
  v210perfemu.py leak [set=...]                        200 openings, ten of each: the memory left after the third and after the tenth
Notes for whoever adds a screen: cgemu has no caches and no bus waits: the numbers compare builds."""
import glob, os, re, struct, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('CG_V200ANIM_WORK', os.path.join(HERE, 'out', 'v210perf'))
import partfiles                                        # noqa: E402
import v103perfemu as P                                 # noqa: E402
A = P.A
CG = os.path.join(HERE, '..')
P.SETS['oled'] = {'MENUANIM': 0, 'THEME': 22, 'full': 1}
P.SETS['rad'] = {'MENUANIM': 0, 'ANGLE': 1, 'full': 1}      # (the Workings: in Radian)
P.SETS['darkanim'] = {'MENUANIM': 1, 'THEME': 23, 'full': 1}
T = lambda w: ' '.join('DOT' if c == ' ' else c for c in w.upper())
FIND = lambda w: 'SHIFT CATALOG ' + T(w)
SCREENS = {
    'Notes': ('LEFT', 'EXE DOWN DOWN EXE DOWN EXE EXE PGDOWN PGDOWN DOWN DOWN PGUP BACK BACK BACK'),
    'Notes, a drawing': (FIND('simple harmonic') + ' DOWN', 'EXE PGDOWN PGDOWN PGDOWN PGUP DOWN UP TOOLS BACK BACK'),
    'Notes, formulas': (FIND('standard derivatives'), 'EXE PGDOWN PGDOWN PGDOWN DOWN PGUP BACK'),
    'Notes, in the search': ('SHIFT CATALOG', 'P E N D U L U M DOWN DOWN'),
    'Notes, a practical': (FIND('rp7'), 'EXE PGDOWN PGDOWN DOWN BACK'),
    'CAS': (FIND('cas'), 'EXE 7 PLUS XTT EXE TOOLS DOWN BACK LPAR XTT PLUS 1 RPAR SQUARE EXE CATALOG DOWN BACK'),
    'Documents': ('SQRT DOWN DOWN OK', 'OK DOWN DOWN PGDOWN PGUP OK 5 EXE TOOLS BACK BACK'),
    'Units': ('1 5', 'CATALOG BACK TOOLS BACK EXE'),
    'Units, a sum': (FIND('units'), 'EXE DOWN DOWN EXE DOWN EXE'),
    'Practise': (FIND('practise'), 'EXE DOWN DOWN EXE DOWN EXE 1 EXE DOWN EXE'),
    'Show Me': (FIND('show me'), 'EXE DOWN DOWN EXE'),
    'Slope Field': ('2 DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN', 'EXE DOWN DOWN DOWN EXE XTT EXE 0 EXE 1 EXE EXE TOOLS BACK RIGHT'),
    'GCSE form': (FIND('tagged'), 'EXE 5 EXE DOWN DOWN'),
    'GCSE sciences': (FIND('photosynthesis') + ' DOWN', 'EXE PGDOWN PGDOWN DOWN BACK'),
    'Subjects': ('', '0 HOME'),
    'Biology': (FIND('magnification'), 'EXE DOWN 5 EXE BACK'),
    'Chemistry': (FIND('titration'), 'EXE DOWN 5 EXE BACK'),
    'Physics': (FIND('stress strain'), 'EXE DOWN 5 EXE BACK'),
    'Computer Science': (FIND('turing'), 'EXE DOWN DOWN BACK'),
    'Further Maths': (FIND('eigenvalues'), 'EXE DOWN 5 EXE BACK'),
    'Further Mechanics': (FIND('second collision'), 'EXE 2 EXE 3 EXE 5 EXE NEXTTAB'),       # (five parts and the symbolic maths' tables: V210FORMLOOK)
    'numpy': ('POW', 'NEXTTAB'),
    'Off and on': ('1 PLUS 2 EXE SHIFT', 'AC ON'),
    'Working, by parts': ('1 CATALOG 2 3 XTT SQUARE SIN XTT RPAR RIGHT 0 RIGHT SHIFT 7 EXE TOOLS', '5 DOWN DOWN DOWN DOWN DOWN DOWN UP PGDOWN'),
    'Working, an identity': ('1 SIN 2 XTT RPAR DIV SIN XTT RPAR PLUS COS 2 XTT RPAR DIV COS XTT RPAR SHIFT LPAR 3', 'EXE TOOLS 5 DOWN DOWN DOWN DOWN DOWN DOWN UP PGDOWN'),
    'Working, a quadratic': ('1 XTT SQUARE MINUS 5 XTT PLUS 6 SHIFT LPAR 0 EXE TOOLS', '5 DOWN DOWN UP'),
}
# what is in each part: the keys to it from HOME, and the one that opens it
OPENS = {
    'CGMATHS: a question': (FIND('tangent'), 'EXE'), 'CGMATHS: x^2=9 in Calculate': ('1 XTT SQUARE SHIFT LPAR 9', 'EXE'), 'CGFURTH': (FIND('eigenvalues'), 'EXE'),
    'CGBIO': (FIND('magnification'), 'EXE'), 'CGCHEM': (FIND('titration'), 'EXE'), 'CGPHYS': (FIND('stress strain'), 'EXE'), 'CGCS': (FIND('turing'), 'EXE'),
    'CGDISC': (FIND('kruskal'), 'EXE'), 'CGDIFF': (FIND('epidemic'), 'EXE'), 'CGGCSE': (FIND('tagged'), 'EXE'), 'CGPRACT': (FIND('practise'), 'EXE'),
    'CGSHOW': (FIND('show me'), 'EXE'), 'CGUNITS': (FIND('units'), 'EXE'), 'CGCAS': (FIND('cas'), 'EXE'), 'CGDOCS': ('SQRT DOWN DOWN OK', 'OK'),
    'CGNOTES: a list': ('LEFT', 'EXE'), 'CGNOTES: a page': (FIND('pendulum') + ' DOWN', 'EXE'), 'CGPYTHON: the editor': ('', 'POW'), 'CGPYTHON: a script': ('POW', 'NEXTTAB'),
    'CGFONT: a page of Help': (FIND('help') + ' EXE', 'EXE'), 'CGTEST': (FIND('self'), 'EXE'), 'CGCASIO: Graph': ('', '5'), 'CGAPPS: Geometry': ('', 'COMMA'),
    'the search': ('SHIFT', 'CATALOG'),
}
SLOW = {'Working, an identity': 3000, 'numpy': 4000, 'Off and on': 3000}


def files():
    """all that isn't a part of the build: the subjects' notes, My files, a script, the subjects"""
    P.build()
    d = A.WORK + '/files'
    os.makedirs(d, exist_ok=True)
    mark = {n for _, n in partfiles.of(A.E.NORMAL)} | {'CGGIAC.CGP'}
    text = {'S.TXT': ('CGSUBJ.TXT', 'CG100+ subjects 1\nmaths=aqa\nfurther=all\nbiology\nchemistry\nphysics\ncomputing\ngcse=aqa\ngcsebio\ngcsechem\ngcsephys\n'),
            'BIG.md': ('My files\\BIG.md', ''.join('= A%d = %s\nWords about it.\n' % (i, 'A%d+1' % (i - 1) if i else '1') for i in range(100))),
            'module.py': ('module.py', 'import numpy as np\nx=np.linspace(0,10,1000)\nprint(np.sin(x).mean())\n')}
    for f, (_, t) in text.items(): open(d + '/' + f, 'w').write(t)
    notes = [(p, os.path.basename(p)) for p in sorted(glob.glob(CG + '/CGN*.CGP')) if os.path.basename(p) not in mark and not lang(p)]
    return [(d + '/' + f, n) for f, (n, _) in text.items()] + notes


def lang(p): return 'LANG' in p


def state(st):
    s = dict(P.SETS[st], CASHOME=1)
    have = A.settings()                                 # (a build from before one of them)
    return A.installed('all_' + st, {k: v for k, v in s.items() if k == 'full' or 'SI_' + k in have}, partfiles.GIAC, tuple(files()))


def settled(d):
    """ms to the last change that is the key's: what comes 0.45 s and more after the one before is the cursor's blink, or the clock"""
    b = [x for x in d['bursts']]
    last = d['last'] if len(b) < 2 else None
    for x, y in zip(b, b[1:]):
        if y - x > 450: last = x; break
    return d['last'] if last is None else last


def keys(name, s, ms=1500, every=0, which=None):
    before, meas = SCREENS[name]
    m = meas.split()
    if which is not None: before, m = before + ' ' + ' '.join(m[:which]), [m[which]]
    o = P.run(s, 'wait=3000', *[x for k in before.split() for x in P.tap(k)], 'wait=1500', every and 'prof=%d' % every,
              *[x for k in m for x in ('key=%s:70:%d' % (P.LETTERS.get(k, k), SLOW.get(name, ms)), k == 'AC' and 'wait=9000')])
    if every: return P.stacks(o)
    r = P.parse(o)
    if len(r) != len(m) or 'FAULT' in o: print(name, 'FAILED', o[-300:])
    for d, k in zip(r, m): d['key'] = k
    return r


def opens(name, s):
    """ms to the picture: the first time, the second"""
    before, k = OPENS[name]
    one = [x for b in before.split() for x in P.tap(b)] + ['wait=1500', 'key=%s:70:4000' % P.LETTERS.get(k, k)]
    o = P.run(s, 'wait=3000', *one, *P.tap('HOME'), 'wait=2500', *one)
    r = [settled(d) for d in P.parse(o)]
    if len(r) != 2 or 'FAULT' in o: print(name, 'FAILED', o[-300:])
    return r


def start(st):
    """ms from the loader's start of CGOS.g3a to HOME on the panel"""
    s = dict(P.SETS[st], CASHOME=1)
    have = A.settings()
    off = A.installed('off_' + st, {k: v for k, v in s.items() if k == 'full' or 'SI_' + k in have}, partfiles.GIAC, tuple(files()), start=False)
    f = '%x' % sym('__wrap_dupdate', 'wrap_dupdate')
    o = A.drv('load=' + off, 'slice=1', 'bpt=%s:200' % f, 't0', 'launch=CGOS.g3a', 'wait=2500')
    t = [float(x) for x in re.findall(r'^BP \w+ ([\d.]+) ', o[o.find('t0\n') + 2:], re.M)]
    return t[0] if t else 0


def sym(*names):
    A.sym('main')
    d = A._sym[A.ELF]
    for n in names:
        if n in d: return d[n]
        for k in d:
            if k.startswith(n + '.'): return d[k]
    raise KeyError(names)


def peeks(o): return [bytes.fromhex(x.replace(' ', '')) for x in re.findall(r'^peek \w+ ((?:\w\w ?)+)', o, re.M)]


_heap = {}
def heap_at(s):
    """where the big area of the heap starts"""
    if s not in _heap:
        ptrs = [q for q in struct.unpack('>8I', peeks(A.drv('load=' + s, 'peek=%x:32' % sym('arenas')))[0]) if q]
        ar = [struct.unpack('>7I', x) for x in peeks(A.drv('load=' + s, *['peek=%x:28' % q for q in ptrs]))]
        _heap[s] = max(ar, key=lambda a: a[6] - a[5] if a[6] > a[5] else 0)[5]
    return _heap[s]


def look(s):
    """driver steps: what is free, what parts and notes would give back, the last request that got nothing"""
    return ['heap=%x' % heap_at(s), 'call=%x@%x:#0xffffffff' % (sym('parts_idle'), sym('key_wait_timeout')), 'peek=%x:4' % sym('refused')]


def looked(o):
    return list(zip(*[[int(x) for x in re.findall(r, o, re.M)] for r in (r'^heap free (\d+)', r'largest (\d+) ', r'^call ok (-?\d+)')],
                    [struct.unpack('>I', x)[0] for x in peeks(o)]))


def low(name, s):
    """[(key, free, largest, could be freed, refused)] after each key"""
    before, meas = SCREENS[name]
    ks = [k for k in (before + ' ' + meas).split()]
    o = A.drv('load=' + s, 'wait=3000', *[x for i, k in enumerate(ks) for x in P.tap(k) + ['wait=%d' % (3500 if name == 'numpy' or k == 'EXE' else 300)]
                                         + (look(s) if i >= len(before.split()) and k != 'AC' else [])])
    r = looked(o)
    if 'FAULT' in o or not r: print(name, 'FAILED', o[-300:])
    return [(k,) + x for k, x in zip([k for k in meas.split() if k != 'AC'], r)]


def leak(name, s, times=int(os.environ.get("TIMES", 10))):
    """the memory there is at HOME (free, or in parts that nothing runs in) after each opening"""
    before, meas = SCREENS[name]
    ks = [k for k in before.split() + meas.split()[:3]]
    o = A.drv('load=' + s, 'wait=3000', *[x for _ in range(times) for x in [y for k in ks for y in P.tap(k, 300)] + ['wait=700'] + P.tap('HOME') + ['wait=600'] + look(s)])
    r = looked(o)
    if 'FAULT' in o or len(r) != times: print(name, 'FAILED', o[-300:])
    return [a + c for a, _, c, _ in r], max([x[3] for x in r] or [0])


def mixed(s, *first):
    """every screen, twice (first: driver steps before it): the scripts' memory each time, what was refused last; the log"""
    steps, n129 = [*first, 'wait=3000'], 'peek=%x:4' % sym('mpy129_heap_n')
    for n in [n for n in SCREENS if n != 'Off and on'] * 2:
        before, meas = SCREENS[n]
        steps += [x for k in before.split() + meas.split()[:3] if k != 'HOME' for x in P.tap(k, 300)] + ['wait=700'] + (['wait=2500', n129] if n == 'numpy' else []) + P.tap('HOME') + ['wait=600']
    o = A.drv('load=' + s, *steps, 'peek=%x:4' % sym('refused'))
    return [int.from_bytes(x, 'big') for x in peeks(o)], o


def main():
    a = sys.argv[1:]
    opt = dict(x.split('=', 1) for x in a if '=' in x)
    a = [x for x in a if '=' not in x]
    if A.missing(): sys.exit('needs: %s' % A.missing())
    s = state(opt.get('set', 'still'))
    if a and a[0] == 'prof':
        n, own, incl, pairs = keys(a[1], s, every=10, which=int(a[2]) - 1)
        print('%d samples (%.1f ms)' % (n, n / 10))
        for t, c in (('by itself', own), ('with what it calls', incl), ('by itself, and who called', pairs)):
            print(t)
            for k, v in c.most_common(int(opt.get('top', 25))): print('  %5.1f%% %7.1f ms  %s' % (100 * v / n, v / 10, k))
        return
    jobs = int(os.environ.get('SIM_JOBS', 8))
    if a and a[0] in ('heap', 'opens', 'leak'):
        what, a = a[0], a[1:]
        if what == 'opens': print('start: HOME after %.0f ms' % start(opt.get('set', 'still')))
        else: heap_at(s)
        want = [n for n in (OPENS if what == 'opens' else SCREENS) if (not a or any(w.lower() in n.lower() for w in a)) and not (what == 'leak' and n == 'Off and on')]
        with ThreadPoolExecutor(jobs) as ex:
            for n, r in zip(want, ex.map(lambda n: {'heap': low, 'opens': opens, 'leak': leak}[what](n, s), want)):
                if what == 'opens': print('  %-32s first %6.0f  again %6.0f' % (n, *r))
                elif what == 'leak': print('  %-24s %8d after the third, %8d after the last, %d refused   %s' % (n, r[0][2], r[0][-1], r[1], ' '.join(str(x) for x in r[0])))
                else:
                    k = min(r, key=lambda x: x[1] + x[3])
                    print('  %-24s least %8d (%8d of it free, %8d in one piece) after %s, %d refused' % (n, k[1] + k[3], k[1], k[2], k[0], max(x[4] for x in r)))
        return
    want = [n for n in SCREENS if not a or any(w.lower() in n.lower() for w in a)]
    with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', 8))) as ex:
        for n, r in zip(want, ex.map(lambda n: keys(n, s), want)):
            print(n)
            for d in r: print('  %-9s first %7.1f  last %7.1f  awake %7.1f  px %7d' % (d['key'], d['first'], settled(d), d['awake'], d['pixels']))


if __name__ == '__main__': main()
