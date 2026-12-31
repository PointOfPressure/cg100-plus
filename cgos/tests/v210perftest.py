#!/usr/bin/env python3
"""V210PERF: what 2.1 brings stays as quick as it became, and as small, and as still (REPORT-v210perf.md). In the emulated calculator, with every part and
all subjects' notes in its storage, against v210perftest.txt:

words  the short cuts of the search and of the printer (a first or a last letter is looked at before a list of words) leave no word of the lists out
key    ms from a key to the first and to the last change of the panel, for the screens of 2.1 (v210perfemu.py): over a tenth and 3 ms more fails
heap   the least memory there is on each of them (free, or in parts that nothing runs in): 32 KB less fails, and so does any request that got nothing
leak   the same screen opened 10 times leaves the memory as it was; and after all of them, twice, a script still gets its megabyte
idle   nobody presses a key: how often the processor wakes in a second, for how long, and that no pixel is sent
os     how often Casio's OS is asked for a sum of the CAS app, the Memory page's second tab, a script that imports (3 ms and more each time)

    tests/v210perftest.py [part ...] [-v]        tests/v210perftest.py --update   (from this build; only ever better, or say why)"""
import os, re, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
TXT = 'v210perftest.txt'
V, UPDATE = '-v' in sys.argv, '--update' in sys.argv
PARTS = [a for a in sys.argv[1:] if a[0] != '-'] or ['words', 'key', 'heap', 'leak', 'idle', 'os']
if UPDATE: PARTS = ['words', 'key', 'heap', 'leak', 'idle', 'os']
SETS = ('still', 'dark', 'oled')
passed = total = 0
old = dict(l.rstrip('\n').split(' = ') for l in open(TXT) if l[0] != '#') if os.path.exists(TXT) else {}
new = {}


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok and not V else ': %s' % (why,)))


def held(name, now, worse):
    """name's numbers against the file's: worse(new, old) says what is wrong, or nothing"""
    new[name] = ' '.join('%g' % round(x, 1) for x in now)
    if UPDATE: return None
    if name not in old: return '%s: not in %s' % (name, TXT)
    was = [float(x) for x in old[name].split()]
    return '%s: %s, was %s' % (name.split(' | ')[-1], new[name], old[name]) if len(was) != len(now) or worse(now, was) else None


if 'words' in PARTS:
    c = open('../src/catalog.c', encoding='latin1').read()
    f = c[c.index('static int stem_len('):]
    f = f[:f.index('\n}\n')]
    ends, asked = set(re.findall(r'\{ \d, "\w*(\w)" \}', f)), set(re.findall(r"1u << \('(\w)' & 31\)", f))
    check('words: every ending of the search ends in a letter that is asked for', len(ends) > 5 and ends == asked, (ends, asked))
    f = c[c.index('static bool stop_word('):]
    f = f[:f.index('\n}\n')]
    check('words: the letters of the little words are taken from their list', re.search(r'i < sizeof stop / sizeof \*stop; i\+\+\) first \|= 1u << \(\*stop\[i\] & 31\)', f), f[:900])

import v210perfemu as Q                                 # noqa: E402
A, P = Q.A, Q.P
if A.missing(): print('needs: %s (the rest is not run)' % A.missing()); PARTS = []
ex = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', 8)))
if set(PARTS) & {'key', 'heap', 'leak', 'idle', 'os'}: S = {s: Q.state(s) for s in SETS}

# (leaving a document writes it: Casio's OS takes 165 to 185 ms, by where the storage's files happen to lie: a file of 1 KB or 130 KB more beside it moves it by 20)
SAVES = ('Documents', 10, 'BACK')
if 'key' in PARTS:
    jobs = [(s, n) for s in SETS for n in Q.SCREENS]
    for (s, n), r in zip(jobs, ex.map(lambda j: Q.keys(j[1], S[j[0]]), jobs)):
        bad = [held('key | %s | %s | %d %s' % (s, n, i + 1, d['key']), (d['first'], Q.settled(d)), lambda a, b, w=25 if (n, i, d['key']) == SAVES else 3: any(x > y * 1.1 and x > y + w for x, y in zip(a, b))) for i, d in enumerate(r)]
        check('key: %s, %s' % (s, n), r and not any(bad), '; '.join(x for x in bad if x))
if 'heap' in PARTS:
    names = [n for n in Q.SCREENS if n != 'Off and on']
    jobs = [(s, n) for s in ('still', 'oled') for n in names]
    Q.heap_at(S['still'])
    for (s, n), r in zip(jobs, ex.map(lambda j: Q.low(j[1], S[j[0]]), jobs)):
        least = min([x[1] + x[3] for x in r] or [0]) / 1024
        bad = held('heap | %s | %s' % (s, n), (least,), lambda a, b: a[0] < b[0] - 32)
        check('heap: %s, %s' % (s, n), r and not bad and not any(x[4] for x in r), (bad, 'refused: %s' % [x[4] for x in r]))
if 'leak' in PARTS:
    def mixed(s):
        """every screen, twice: what is refused, and the scripts' memory each time"""
        steps, n129 = ['wait=3000'], 'peek=%x:4' % Q.sym('mpy129_heap_n')
        for n in [n for n in Q.SCREENS if n != 'Off and on'] * 2:
            before, meas = Q.SCREENS[n]
            steps += [x for k in before.split() + meas.split()[:3] if k != 'HOME' for x in P.tap(k, 300)] + ['wait=700'] + (['wait=2500', n129] if n == 'numpy' else []) + P.tap('HOME') + ['wait=600']
        o = A.drv('load=' + S[s], *steps, 'peek=%x:4' % Q.sym('refused'))
        return [int.from_bytes(x, 'big') for x in Q.peeks(o)], o
    for s, (v, o) in zip(('still', 'oled'), ex.map(mixed, ('still', 'oled'))):
        check('leak: %s: a megabyte for a script after everything was open' % s, v[:-1] == [1024 * 1024] * 2 and 'FAULT' not in o, v)
        check('leak: %s: nothing refused' % s, v and v[-1] == 0, v)
    names = ['Notes, a drawing', 'CAS', 'Documents', 'Practise', 'Slope Field', 'Further Maths', 'numpy', 'Show Me']
    for n, (r, refused) in zip(names, ex.map(lambda n: Q.leak(n, S['still']), names)):
        # (what an app keeps of its history grows for a few openings: from the sixth on nothing may)
        check('leak: %s, ten times' % n, len(r) == 10 and r[-1] > r[5] - 1024 and not refused, (r, refused))
if 'idle' in PARTS:
    import v200poweremu as W
    W.build()
    # (HOME: two keys: that a key ends the sleep is learnt from one that did; the first after a loaded state may come beside a tick, and until the next it looks at the keys 63 times a second)
    J = {'HOME': 'DOWN UP', 'Calculate': '1 PLUS', 'a subject': 'LEFT EXE', 'a page of notes': Q.FIND('simple harmonic') + ' DOWN EXE PGDOWN', 'CAS': Q.FIND('cas') + ' EXE 7', 'Documents': 'SQRT DOWN DOWN OK OK',
         'Practise': Q.FIND('practise') + ' EXE', 'Slope Field': '2' + ' DOWN' * 9 + ' EXE', 'a script that is over': 'POW NEXTTAB', 'off': '1 SHIFT AC'}

    def idle(n):
        r, o = W.meter(S['still'], 'wait=1500', *[x for k in J[n].split() for x in P.tap(k)], 'wait=11000', 'meter=idle:15000', 'wait=20000', 'meter=rest:60000')
        return r, o
    for n, (r, o) in zip(J, ex.map(idle, J)):
        for k in ('idle', 'rest'):
            m = r.get(k, {})
            t = m.get('seconds', 1)
            bad = held('idle | %s, %s' % (n, k), (m.get('wakes', 1e6) / t, m.get('awake_us', 1e6) / t), lambda a, b: a[0] > b[0] + .2 or a[1] > b[1] * 1.1 + 10)
            check('idle: %s, %s' % (n, k), m and not bad and ('FAULT' not in o) and (k == 'idle' or not m.get('pixels')), (bad, m or o[-300:]))
if 'os' in PARTS:
    J = {'a second sum of the CAS app': (Q.FIND('cas') + ' EXE 7 PLUS XTT EXE LPAR XTT PLUS 1 RPAR SQUARE', 'EXE'), 'a page of notes': (Q.FIND('simple harmonic') + ' DOWN EXE', 'PGDOWN'),
         'a script that imports': ('POW', 'NEXTTAB'), 'a line in Calculate': ('1 PLUS 2', 'EXE'),
         'the storage in Memory': (P.SCREENS['Memory'][0] + ' ' + ' '.join(P.SCREENS['Memory'][1].split()[:1]), P.SCREENS['Memory'][1].split()[1])}
    at = 'peek=%x:4' % Q.sym('cg_os_runs')

    def asked(n):
        o = A.drv('load=' + S['still'], 'wait=3000', *[x for k in J[n][0].split() for x in P.tap(k)], 'wait=6000', at, *P.tap(J[n][1]), 'wait=3500', at)       # (at 4 s the look at the battery came in or not)
        return [int.from_bytes(x, 'big') for x in Q.peeks(o)], o
    for n, (v, o) in zip(J, ex.map(asked, J)):
        bad = held('os | ' + n, (v[1] - v[0] if len(v) == 2 else 1e6,), lambda a, b: a[0] > b[0])
        check('os: ' + n, len(v) == 2 and not bad and 'FAULT' not in o, (bad, v))
if UPDATE:
    with open(TXT, 'w') as f:
        f.write("# The emulated calculator with every part and all notes (v210perftest.py --update writes it). key: ms to the first and the last change of the panel;\n"
                "# heap: KB there are at the least; idle: wakes a second, microseconds awake a second; os: how often Casio's OS is asked. Only ever better, or say why.\n")
        for k, v in new.items(): f.write('%s = %s\n' % (k, v))
print('v210perftest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
