"""V200POWER: what a waiting screen costs must not grow (v200poweremu.py: the calculator build in cgemu). COST has the result
of the job, a second: wake-ups, microseconds awake, pixels sent; a tenth more fails. Then what the backlight, Auto Power Off,
pictures that move and scripts do while nobody presses a key.
  v200powertest.py [-v]        when a cost falls for good, put the new number in COST; never a higher one without its reason in a report"""
import os, re, sys
from concurrent.futures import ThreadPoolExecutor
import v200poweremu as P
A = P.A
VERBOSE = '-v' in sys.argv
COST = {
    # (V200GINT: 4167 at the job, +123 with V200TEAR, +264 with V200REAL's watchdog, +62 both together with V200SUBJ, +9 with their gint: 7 us a tick,
    # and only until the first key: REPORT-v200gint.md)
    ('HOME, no key yet', 'idle'): (62.6, 4629, 0),
    ('HOME', 'idle'): (1.1, 477, 0),               # (Link's pop-up: HOME looks for the cable every second)
    ('Calculate, cursor', 'idle'): (2.1, 1064, 132),
    ('Calculate, cursor', 'rest'): (1.0, 123, 0),
    ('Calculate, Fade', 'idle'): (8.1, 2426, 528),
    ('Calculate, Fade', 'rest'): (1.0, 123, 0),
    ('Calculate, Pulse', 'idle'): (12.1, 3342, 792),
    ('Calculate, Pulse', 'rest'): (1.0, 123, 0),
    ('Statistics', 'idle'): (1.0, 369, 0),
    ('Tools list', 'idle'): (1.0, 368, 0),
    ('Graph', 'idle'): (1.0, 369, 0),
    ('Spreadsheet', 'idle'): (1.0, 370, 0),
    ('Database', 'idle'): (1.0, 369, 0),
    ('3D Graph', 'idle'): (1.0, 369, 0),
    ('Search', 'idle'): (1.0, 369, 0),
    ('Geometry, point lit', 'idle'): (1.1, 851, 225),     # (v200kin173: a whole ring blinks, 15 x 15)
    ('Geometry, point lit', 'rest'): (1.0, 122, 0),
    ('Dyna Graph turning', 'idle'): (5.7, 33367, 86010),
    ('Dyna Graph turning', 'rest'): (1.0, 124, 0),
    ('Python editor', 'idle'): (1.3, 508, 20),
    ('Python input()', 'idle'): (2.1, 759, 64),
    ('Python input()', 'rest'): (1.0, 122, 0),
    ('Python getkey()', 'idle'): (159.9, 18034, 3404),
    ('Python getkey()', 'rest'): (159.1, 15421, 0),
    ('Python sleep()', 'idle'): (82.1, 6274, 3450),
    ('Python sleep()', 'rest'): (82.2, 3571, 0),
    # (V200TEAR: a step a refresh, its rows whole and by the DMA, in step with the panel: more pixels for the bar, which are sent asleep, and
    # a nap before some; awake for a quarter less than before: 195863 and 135347)
    # (V200CATBACK: a key is looked for at every tick for 0.2 s after one, 12 short wakes a press: 8 of them are in these: 72.5 and 166.7 before)
    # (V103PERF: a step is drawn a third sooner, so it naps until the panel's refresh before steps that used to be late for it: 5 more short
    # naps in 0.4 s, as many pixels, awake 96528 and not 144483 us. 88, 147353, 1156485 and 178, 98500, 733920 before)
    ('menu slides in', 'idle'): (107.5, 96528, 1002045),
    ('bar glides', 'idle'): (150, 73373, 559680),
    # (V103PERF: what came after the job, or was not looked at)
    **{(s, 'idle'): (1.03, 375, 0) for s in ('Memory', 'Physics', 'Periodic Table', 'Unit Circle', 'Formulae', 'GCSE formulae', 'Trace', 'My files',
                                            'Financial', 'System', 'Prob Sim', 'Equation', 'Python Catalog')},
    ('Base-N', 'idle'): (1.35, 538, 41),            # (its field's cursor)
    ('Calculate, cable in', 'idle'): (5.6, 1288, 132),
    ('Calculate, cable in', 'rest'): (4.1, 330, 0),
    ('off', 'idle'): (2.0, 254, 0),
    ('off, cable in', 'idle'): (2.0, 250, 0),
}
ok = n = 0


def check(name, good, info=''):
    global ok, n
    n += 1
    ok += bool(good)
    if not good or VERBOSE: print('%s %s %s' % ('ok  ' if good else 'FAIL', name, info))


if A.missing():
    print('needs: %s' % A.missing())
    print('v200powertest: passed 0 of 1')
    sys.exit(1)
P.build()
shots = os.path.join(A.WORK, 'powershots')
os.makedirs(shots, exist_ok=True)
pic = lambda f: 'panel=%s/%s.png' % (shots, f)
same = lambda a, b: A.E.same('%s/%s.png' % (shots, a), '%s/%s.png' % (shots, b))
cost = P.measure([s for s in P.SCREENS if s[:5] != 'Casio'])
for (screen, k), limit in COST.items():
    m = cost[screen].get(k)
    if not m: check('%s, %s' % (screen, k), False, 'not measured'); continue
    for what, most, extra in zip(('wakes', 'awake_us', 'pixels'), limit, (0.2, 40, 20)):
        v = m[what] / m['seconds']
        check('%s, %s: %s' % (screen, k, what), v <= most * 1.1 + extra, '%.1f a second, %.1f at the job' % (v, most))

LIGHT, DIM, PICK = 0xd2, 0x0a, 'peek=8c04d7cc:4'     # the panel's own brightness, as the OS and lib/backlight.c send it
plain, work, sleep = P.state('plain'), P.state('py_work'), P.state('py_sleep')
key = P.state('py_getkey')
minute = A.installed('off1', {'OFFTIME': 1, 'CASIOTIMES': 0x80}, files=((A.WORK + '/py_getkey.py', 'module.py'),))
# a long sum in Calculate, and what waits for the user: apps, a question, menus, errors: the backlight dims after 30 s, off after a minute
SUM = P.keys('1', 'SHIFT', 'CATALOG', 'OK', 'SIN', 'XTT', 'RPAR', 'RIGHT', 'XTT', 'RIGHT', '1', 'RIGHT', '9', '9', '9', '9', '9')
WAITS = {
    'Equation': ('2',), 'Distribution': ('3',), 'Statistics': ('4',), 'Graph&Table': ('5',), 'Num Ineq': ('6',), 'Recursion': ('7',),
    'Conic Graphs': ('8',), '3D Graph': ('9',), 'Dyna Graph': ('XTT',), 'Geometry': ('COMMA',), 'Memory': ('COS',), 'Prob Sim': ('SIN',),
    'System': ('TAN',), 'a graph': ('5', 'XTT', 'SQUARE', 'EXE', 'NEXTTAB', 'EXE'), 'Math ERROR': ('1', '1', 'DIV', '0', 'EXE'),
    'Syntax ERROR': ('1', '1', 'PLUS', 'EXE'), 'the Tools list': ('1', 'TOOLS'), 'Exit CG100+?': ('TOOLS',),
    'Search': ('SHIFT', 'CATALOG'), 'Delete All?': ('5', 'XTT', 'EXE', 'AC', 'DEL'),
}
VANILLA = 'poke=%x:00' % A.sym('os_extras')
J = {
    'work': (work, P.PY + ['wait=20000', PICK, 'wait=15000', PICK, 'wait=20000', PICK]),
    'work, a key': (work, P.PY + ['wait=35000', PICK, 'press=1', 'wait=300', PICK]),
    'getkey': (key, P.PY + ['wait=6000', 'press=1', 'wait=900', 'meter=after:3000', 'press=BACK', 'wait=700', pic('getkey')]),        # (the script's end is drawn until 750 ms after the key)
    'getkey, AC': (key, P.PY + ['wait=6000', 'meter=before:3000', 'press=AC', 'wait=1500', 'meter=after:3000']),
    'sleep, AC': (sleep, P.PY + ['wait=6000', 'press=AC', 'wait=700', 'meter=after:3000']),
    'script off': (minute, P.PY + ['wait=45000', PICK, 'wait=35000', 'meter=off:5000', PICK, 'press=ON', 'wait=3000', PICK, 'meter=on:3000',
                                   'press=1', 'wait=1500', 'meter=after:3000', 'press=BACK', 'wait=700', pic('scriptoff')]),
    'dyna': (plain, P.DYNA + ['wait=40000', PICK, 'meter=dimmed:5000', 'press=1', 'wait=500', PICK, 'meter=lit:5000']),
    'dyna, + off': (plain, P.DYNA + [VANILLA, 'wait=40000', PICK, 'meter=dimmed:5000']),
    'cursor': (plain, P.keys('1', '1', 'PLUS') + ['press=2', 'wait=150', pic('cur1'), 'wait=40000', PICK, 'meter=dimmed:5000', pic('cur2'), 'press=3', 'wait=300', PICK]),
    'held': (plain, P.keys('1', '1') + ['down=SHIFT', 'wait=40000', PICK, 'up=SHIFT', 'wait=36000', PICK]),       # (V202DIM: SHIFT does not repeat)
    'cursor, + off': (plain, P.keys('1', '1', 'PLUS', '2') + [VANILLA, 'wait=40000', PICK, 'meter=dimmed:5000']),
    'geometry': (plain, P.GEOM + ['wait=8700', pic('g1'), 'meter=blink:1000', pic('g2'), 'wait=1000', pic('g3'), 'wait=1000', pic('g4'),
                                  'press=RIGHT', 'wait=600', 'press=LEFT', 'wait=600', pic('g5')]),
}
J['sum'] = (plain, SUM + ['press=EXE', 'wait=5000', PICK, 'wait=32000', PICK, 'meter=work:3000', pic('sum'), 'press=1', 'wait=300', PICK, 'meter=lit:3000',
                  'press=AC', 'wait=1500', PICK, 'meter=after:3000'])
for w, ks in WAITS.items(): J['waits: ' + w] = (minute, P.keys(*ks) + ['wait=36000', PICK, 'wait=32000', PICK, 'press=ON', 'wait=2500', PICK])
J['cable'] = (plain, P.keys('DOWN') + ['wait=40000', PICK, 'cable=1', 'meter=in:6000'])
for c in ('fade', 'pulse'):
    J[c] = (P.state(c), P.keys('1', '1', 'PLUS') + ['press=2', 'wait=250', pic(c + '1'), 'wait=40000', PICK, 'meter=dimmed:5000', pic(c + '2'), 'press=3', 'wait=300', PICK, 'meter=lit:3000'])
R, B = {}, {}
for name, (r, o) in zip(J, ThreadPoolExecutor(8).map(lambda j: P.meter(j[0], *j[1]), J.values())):
    R[name] = r
    B[name] = [int(x.replace(' ', ''), 16) for x in re.findall(r'^peek 8c04d7cc ((?:\w\w ){4})', o, re.M)]
    if 'FAULT' in o: print(name, o[-300:])
# (12: the ticks looked at after the save, V200CATBACK)
idle = lambda m: (m['wakes'] - 12) / m['seconds'] < 3 and m['awake_us'] / m['seconds'] < 3000
check('a long script: lit, dimmed after 30 s, lit with the answer', B['work'] == [LIGHT, DIM, LIGHT], B['work'])
check('a key lights it again while the script works', B['work, a key'] == [DIM, LIGHT], B['work, a key'])
check('getkey() that sleeps sees a key: the script ends', idle(R['getkey']['after']), R['getkey'])
check('... and AC', not idle(R['getkey, AC']['before']) and idle(R['getkey, AC']['after']), R['getkey, AC'])
check('AC ends sleep()', idle(R['sleep, AC']['after']), R['sleep, AC'])
check('a script that waits for a key: dimmed, off, lit at ON', B['script off'] == [DIM, 0, LIGHT], B['script off'])
check("... off as Casio's off", R['script off']['off']['wakes'] <= 11 and R['script off']['off']['awake_us'] < 1500, R['script off']['off'])
check('... at ON the script goes on', not idle(R['script off']['on']), R['script off']['on'])
check('... and takes its key as without the off', idle(R['script off']['after']) and same('getkey', 'scriptoff'))
check('Dyna Graph stands still on a dimmed screen', B['dyna'] == [DIM, LIGHT] and R['dyna']['dimmed']['pixels'] == 0, (B['dyna'], R['dyna']))
check('... and goes on at a key', R['dyna']['lit']['pixels'] > 88704, R['dyna']['lit'])
check('with the + off it turns on, dimmed', B['dyna, + off'] == [DIM] and R['dyna, + off']['dimmed']['pixels'] > 88704, (B['dyna, + off'], R['dyna, + off']))
check('a key held down keeps the light on; let go, it dims after 30 s', B['held'] == [LIGHT, DIM], B['held'])
check('the cursor stays shown on a dimmed screen', B['cursor'] == [DIM, LIGHT] and R['cursor']['dimmed']['pixels'] == 0 and same('cur1', 'cur2'), B['cursor'])
for c in ('fade', 'pulse'):
    check('a cursor with %s: whole and still on a dimmed screen, goes on at a key' % c, B[c] == [DIM, LIGHT] and R[c]['dimmed']['pixels'] == 0 and R[c]['lit']['pixels'] > 0
          and same(c + '1', c + '2'), (B[c], R[c]))
check("with the + off it blinks on, as Casio's", B['cursor, + off'] == [DIM] and R['cursor, + off']['dimmed']['pixels'] > 0, R['cursor, + off'])
check('Geometry: the point blinks, a second each', not same('g1', 'g2') and same('g1', 'g3') and same('g2', 'g4'))
check('... only its own box is sent', 0 < R['geometry']['blink']['pixels'] < 2000, R['geometry']['blink'])
check('... and a key draws the screen as it was', same('g5', 'g1') or same('g5', 'g2'))
check('a long sum: lit, dimmed while it works, lit at a key', B['sum'][:3] == [LIGHT, DIM, LIGHT] and R['sum']['work']['awake_us'] > 2900000, (B['sum'], R['sum']))
check('... the ring stands still while dimmed and turns again after the key', R['sum']['work']['pixels'] == 0 and R['sum']['lit']['pixels'] > 0, R['sum'])
check('... and AC ends it', idle(R['sum']['after']), R['sum']['after'])
# (one call can count twice, as the function lies: the emulator stops again at the same instruction, v200animemu.hits. One picture was sent)
check('HOME, dimmed: the cable going in still opens the box', B['cable'] == [DIM] and 1 <= R['cable']['in']['box'] <= 2 and R['cable']['in']['pixels'] == 88704, (B['cable'], R['cable']))
for w in WAITS: check('%s waits: dimmed, off, lit at ON' % w, B['waits: ' + w] == [DIM, 0, LIGHT], B['waits: ' + w])
print('v200powertest: passed %d of %d' % (ok, n))
sys.exit(ok != n)
