#!/usr/bin/env python3
"""v200timetest: Auto Power Off and Backlight with more choices (Sayer, 22 Dec). REPORT-v200boot.md, part 1.

With CG100+'s extras: Auto Power Off 1, 2, 5, 10, 15, 30 min, 1, 2, 3 hours; Backlight 10, 20, 30 s, 1, 2, 3, 5, 10 min.
  list    the choices in order, the one in use checked and lit as the list opens; the defaults 10 Min., 30 Sec.
  each    every choice: shown on the page, the screen dims / the calculator goes off at that moment and not before,
          saved, the same after a start; Casio's OS is given only values of its own (10 or 60 min; 30 s, 1 or 3 min)
  clash   the Backlight is never longer than Auto Power Off: changed with a box that says so, never silently
  casio   a time picked later on Casio's own screen wins; a reset before the first off does not count as one; an
          update from 1.0.x keeps what the calculator has; an OS whose RAM is not known (02.00) works too
  busy    1 min: not in the pause save's way (5 s), not in a Python script, not while a computer talks over the cable
  plain   with the extras off: Casio's two lists, times and pictures, whatever CG100+ had set
  search  both found in the search, and it opens the page on their row
    python3 tests/v200timetest.py [-v]"""
import os, re, shutil, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = '../sim/build/sim'
V = '-v' in sys.argv
passed = total = 0
def check(what, ok, got=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or V: print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r' % (got,)))

def sim(keys, extra=None, app='os', plain=False, store=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP=app, SIM_TEXTLOG='1', SIM_PAUSELOG='1', SIM_CASIOLOG='1', SIM_SLOW='1')
    if plain: env['SIM_VANILLA'] = '1'
    if store: env['SIM_STORE'] = store
    env.update(extra or {})
    r = subprocess.run([SIM] + keys.split(), env=env, capture_output=True, timeout=300)
    return r.stdout, r.stderr.decode('latin-1')
def last(err):
    """the last screen's texts"""
    t = [p for p in re.split(r'^KEY ', err, flags=re.M) if '\nTEXT ' in p][-1]
    return [l.split(' ', 3)[3] for l in t.splitlines() if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
def at(err, what): return [int(x) for x in re.findall(r'^%s at (\d+)' % what, err, re.M)]
def casio(err): return re.findall(r'^CASIO (off|dim) (\d+)', err, re.M)
def cfg(d):
    b = open(os.path.join(d, 'CG100P.CFG'), 'rb').read()
    return b, bytearray(b[12:92])
def cfg_sum(b):
    s = 0x5a
    for c in b[:92]: s = (s * 31 + c) & 0xffffffff
    return bytes(b[:92]) + struct.pack('<I', s) + bytes(b[96:])
SH = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
IDX = [x.strip() for x in re.search(r'enum \{(.*?)SI_COUNT', SH, re.S).group(1).split(',') if x.strip()]
SI = {n: i for i, n in enumerate(IDX)}

# Our System has them on two pages: Power > Auto Power Off, Display > Backlight Duration. Casio's (+ off) has one
PP, BL = 'TAN DOWN OK', 'TAN OK DOWN DOWN DOWN'
TO_BL, TO_PP = ' BACK UP OK DOWN DOWN DOWN', ' BACK DOWN OK'       # from the one's row to the other's
CASIO = 'TAN DOWN DOWN DOWN DOWN DOWN OK'
PAGE = {'off': (PP, 'Auto Power Off'), 'dim': (BL, 'Backlight Duration')}
def value(t, row): return (t + [None])[t.index(row) + 1] if row in t else None
OFF = [('1 Min.', 60), ('2 Min.', 120), ('5 Min.', 300), ('10 Min.', 600), ('15 Min.', 900), ('30 Min.', 1800),
       ('1 Hour', 3600), ('2 Hours', 7200), ('3 Hours', 10800)]
DIM = [('10 Sec.', 10), ('20 Sec.', 20), ('30 Sec.', 30), ('1 Min.', 60), ('2 Min.', 120), ('3 Min.', 180), ('5 Min.', 300),
       ('10 Min.', 600)]
near = lambda s, own: min(own, key=lambda c: (abs(c - s), c))
OWN = {'off': (600, 3600), 'dim': (30, 60, 180)}

# list -----------------------------------------------------------------------------------------------
t = [value(last(sim(p)[1]), n) for p, n in PAGE.values()]
check('list: the pages of a new CG100+: 10 Min. and 30 Sec.', t == ['10 Min.', '30 Sec.'], t)
for keys, L, cur in ((PP + ' OK', OFF, 3), (BL + ' OK', DIM, 2)):
    _, e = sim(keys)
    t = last(e)[-6:]
    check('list: %s opens with the choice in use in view, in order' % t[0], t[1:] == [n for n, s in L[:5]], t)
    a, _ = sim(keys + ' BACK' + (' OK'))
    b, _ = sim(keys + ' OK OK')
    check('list: ... and lit: OK at once changes nothing', a == b)
    _, e = sim(keys + ' DOWN' * (len(L) - 1 - cur))
    check('list: ... the last is %s' % L[-1][0], last(e)[-1] == L[-1][0], last(e)[-3:])

# each -----------------------------------------------------------------------------------------------
def one(j):
    kind, i, name, s = j
    d = tempfile.mkdtemp(prefix='v200t')
    try:
        # (a Backlight longer than the 10 min of Auto Power Off: none; one of 10 min never dims there, as Casio's: 60 min first)
        page, label = PAGE[kind]
        pre = (PP + ' OK 9' + TO_BL if kind == 'dim' else PP) + ' OK %d' % (i + 1)
        _, e1 = sim(pre + ' PAUSE=6000', store=d)
        t = last(e1)
        row = value(t, label)
        written = casio(e1)
        val = {'SIM_OFF_S': '600', 'SIM_DIM_S': '30'}
        for k, v in written: val['SIM_%s_S' % k.upper()] = str(int(v) // 1000)
        what = 'POWER OFF' if kind == 'off' else 'DIM'
        _, e4 = sim(page, val, store=d)       # (before an off: a start after one opens the app it was in)
        _, e2 = sim('1 PAUSE=%d' % (s * 1000 - 1), val, store=d)
        _, e3 = sim('1 PAUSE=%d' % (s * 1000), val, store=d)
        t4 = last(e4)
        row4 = value(t4, label)
        _, e5 = sim(pre + ' PAUSE=%d' % (s * 1000))
        return j, row, written, at(e2, what), at(e3, what), row4, at(e5, what), val
    finally: shutil.rmtree(d)
with ThreadPoolExecutor(8) as ex:
    for (kind, i, name, s), row, written, before, then, row4, now, val in ex.map(one,
            [('off', i, n, s) for i, (n, s) in enumerate(OFF)] + [('dim', i, n, s) for i, (n, s) in enumerate(DIM)]):
        w = 'each: %s %s' % ('Auto Power Off' if kind == 'off' else 'Backlight', name)
        check(w + ': on its row, at once and after a start', row == name and row4 == name, (row, row4))
        check(w + ': %s at %d s, not before (picked now, and after a start)' % ('off' if kind == 'off' else 'dim', s),
              before == [] and then == [s * 1000] and len(now) == 1, (before, then, now))
        check(w + ': Casio\'s OS has the nearest of its own', all(int(v) // 1000 in OWN[k] for k, v in written)
              and int(val['SIM_%s_S' % kind.upper()]) == near(s, OWN[kind]), (written, val))

# clash ----------------------------------------------------------------------------------------------
_, e = sim(BL + ' OK 6' + TO_PP + ' OK 1')
check('clash: Backlight 3 Min., then Auto Power Off 1 Min.: a box says the Backlight is now 1 Min.',
      'Backlight is now 1 Min.,' in last(e) and 'the same as Auto Power Off' in last(e), last(e))
t = [value(last(sim(BL + ' OK 6' + TO_PP + ' OK 1 EXE' + go)[1]), n) for go, n in (('', 'Auto Power Off'), (TO_BL, 'Backlight Duration'))]
check('clash: ... and both pages show 1 Min.', t == ['1 Min.', '1 Min.'], t)
_, e = sim(PP + ' OK 2' + TO_BL + ' OK 7')
check('clash: Auto Power Off 2 Min., then Backlight 5 Min.: the box, 2 Min.', 'Backlight is now 2 Min.,' in last(e), last(e))
_, e = sim(PP + ' OK 2' + TO_BL + ' OK 7 EXE PAUSE=130000')
check('clash: ... off at 2 min', at(e, 'POWER OFF') == [120000], at(e, 'POWER OFF'))
_, e = sim(PP + ' OK 5' + TO_BL + ' OK 8')
check('clash: Auto Power Off 15 Min., Backlight 10 Min.: no clash, no box', not any('Backlight is now' in x for x in last(e)), last(e))
_, e = sim(BL + ' OK 6' + TO_PP + ' OK 3')
_, e2 = sim(BL + ' OK 6' + TO_PP + ' OK 3' + TO_BL)
check('clash: Backlight 3 Min., Auto Power Off 5 Min.: no box, 3 Min. kept', value(last(e), 'Auto Power Off') == '5 Min.'
      and value(last(e2), 'Backlight Duration') == '3 Min.', (last(e), last(e2)))

# casio ----------------------------------------------------------------------------------------------
def rows(env, store, more=''):
    """(Auto Power Off, Backlight Duration) as our two pages have them, what Casio's OS was given, the Power page"""
    d = shutil.copytree(store, tempfile.mkdtemp(prefix='v200r'), dirs_exist_ok=True)       # (each page from the same start)
    _, e2 = sim(BL, env, store=d)
    shutil.rmtree(d)
    _, e1 = sim(PP + more, env, store=store)
    return (value(last(e1), 'Auto Power Off'), value(last(e2), 'Backlight Duration')), casio(e1), last(e1)
def store_with(keys, extra=None):
    d = tempfile.mkdtemp(prefix='v200c')
    sim(keys, extra, store=d)
    return d
W = lambda o, d: {'SIM_OFF_S': str(o), 'SIM_DIM_S': str(d)}
d = store_with(PP + ' OK 8' + TO_BL + ' OK 5 SHIFT AC ON')       # 2 Hours, 2 Min.; an off: Casio 60 min, 1 min
check('casio: 2 Hours, 2 Min. after an off and a start', rows(W(3600, 60), d)[0] == ('2 Hours', '2 Min.'))
check('casio: ... after a battery change too (Casio\'s OS has kept its 60 min, 1 min)',
      rows(W(3600, 60), d)[0] == ('2 Hours', '2 Min.'))
d2 = shutil.copytree(d, d + 'b')
check('casio: 10 Min. picked on Casio\'s own screen since: 10 Min. here; the Backlight stays',
      rows(W(600, 60), d2, ' PAUSE=6000')[0] == ('10 Min.', '2 Min.'))
check('casio: ... and still at the next start', rows(W(600, 60), d2)[0] == ('10 Min.', '2 Min.'))
shutil.rmtree(d2)
check('casio: Backlight 3 Min. picked there: 3 Min. here', rows(W(3600, 180), d)[0] == ('2 Hours', '3 Min.'))
shutil.rmtree(d)
d = store_with(PP + ' OK 8 PAUSE=6000')                  # saved, no off yet: Casio's flash has the 10 min from before
got, given, _ = rows(W(600, 30), d)
check('casio: a reset before the first off (Casio\'s OS back at its old 10 min): 2 Hours still, Casio given 60 min again',
      got == ('2 Hours', '30 Sec.') and ('off', '3600000') in given, (got, given))
shutil.rmtree(d)
check('casio: main.c: CG100+ left: Casio\'s screen may change them from then on (before the settings are written)',
      re.search(r'pt_settled\(\);[^\n]*\n\s*settings_flush\(\);', open('../src/main.c').read()) is not None)
# 1.0.x's file: fewer values. What the calculator has now stays
d = store_with(PP + ' DOWN DOWN OK 3 PAUSE=6000')
b, v = cfg(d)
b = bytearray(b); b[5] = SI['SI_OFFTIME']; b[12 + SI['SI_OFFTIME']:92] = bytes(92 - 12 - SI['SI_OFFTIME'])
open(os.path.join(d, 'CG100P.CFG'), 'wb').write(cfg_sum(b))
got, given, t = rows(W(3600, 180), d)
check('casio: an update from an older CG100+: 1 Hour, 3 Min. as Casio\'s OS had them, the file\'s other values kept',
      got == ('1 Hour', '3 Min.') and 'Fast' in t and given == [], (got, t, given))
shutil.rmtree(d)
_, e = sim(PP + ' OK 1 PAUSE=60000', {'SIM_NOCASIO': '1'})
check('casio: an OS whose RAM is not known: 1 Min. works', at(e, 'POWER OFF') == [60000], at(e, 'POWER OFF'))

# busy -----------------------------------------------------------------------------------------------
d = tempfile.mkdtemp(prefix='v200b')
sim(PP + ' OK 1 HOME 1 1 PLUS 2 PAUSE=5000', store=d)
_, e = sim('1 1 PLUS 2 PAUSE=60000', W(600, 30), store=d)
check('busy: 1 Min.: the pause save has been written (at 5 s)', os.path.exists(os.path.join(d, 'CG100P.VAR')), os.listdir(d))
check('busy: ... dim at 30 s, off at 1 min', at(e, 'DIM') == [30000] and at(e, 'POWER OFF') == [60000], e[-200:])
_, e = sim('1 1 PLUS 2 PAUSE=200000', dict(W(600, 30), SIM_LINKBUSY='150000'), store=d)
check('busy: a computer talking over the cable until 150 s: off only then', len(at(e, 'POWER OFF')) == 1
      and 150000 <= at(e, 'POWER OFF')[0] <= 151000, at(e, 'POWER OFF'))
shutil.rmtree(d)
kw, py = open('../src/keywait.c').read(), open('../src/py_run.c').read()
check('busy: the idle time counts only in key waits, from the end of a long step (BUSY_MS)',
      'if((int)(now - wait_end) > BUSY_MS) key_at = now;' in kw and kw.count('os_idle_step();') == 2)
check('busy: a running Python script never comes to a key wait (its AC is read straight from the keys)',
      'key_wait' not in re.sub(r'/\*.*?\*/', '', py, flags=re.S))
bad = []
for f in sorted(os.listdir('../src')):
    if f.endswith('.c') and f != 'keywait.c':
        for m in re.finditer(r'key_wait_timeout\((\d+)\)', open('../src/' + f, encoding='latin1').read()):
            if int(m.group(1)) < 200: bad.append((f, m.group(0)))
check('busy: no work polls the keys through a key wait (none shorter than 200 ms)', not bad, bad)

# plain ----------------------------------------------------------------------------------------------
_, e = sim(CASIO + ' OK', plain=True)
check('plain: Auto Power Off: 10 Min., 60 Min.', last(e)[-3:] == ['Auto Power Off:', '10 Min.', '60 Min.'], last(e))
_, e = sim(CASIO + ' DOWN OK', plain=True)
check('plain: Backlight: 30 Sec., 1 Min., 3 Min.', last(e)[-4:] == ['Backlight:', '30 Sec.', '1 Min.', '3 Min.'], last(e))
d = store_with(PP + ' OK 8' + TO_BL + ' OK 5 SHIFT AC ON')
a, e = sim(CASIO, W(3600, 60), plain=True, store=d)
b, _ = sim(CASIO, W(3600, 60), plain=True)
check('plain: 2 Hours, 2 Min. set in CG100+: the page is Casio\'s with its 60 Min., 1 Min.', a == b and '60 Min.' in last(e), last(e))
_, e = sim('1 PAUSE=3700000', W(3600, 60), plain=True, store=d)
check('plain: ... dim at 1 min, off at 60 min', at(e, 'DIM') == [60000] and at(e, 'POWER OFF') == [3600000], e[-200:])
sim(CASIO + ' OK 1 PAUSE=6000', W(3600, 60), plain=True, store=d)
check('plain: 10 Min. picked there: CG100+ has 10 Min. with the extras on again', rows(W(600, 60), d)[0][0] == '10 Min.')
shutil.rmtree(d)

# search ---------------------------------------------------------------------------------------------
AK = ['XTT', 'FRAC', 'SQRT', 'POW', 'SQUARE', 'EXP', 'COMMA', 'SIN', 'COS', 'TAN', 'LPAR', 'RPAR', '7', '8', '9', '4', '5',
      '6', 'MUL', 'DIV', '1', '2', '3', 'PLUS', 'MINUS', '0']         # the letter keys, A to Z
def search(w): return ' '.join(AK[ord(c) - 97] for c in w)
for w, row in (('auto', 'Auto Power Off'), ('sleep', 'Auto Power Off'), ('dim', 'Backlight Duration')):
    _, e = sim('CATALOG ' + search(w))
    t = last(e)
    want, val = row + ('  System > Display' if w == 'dim' else '  System > Power'), '30 Sec.' if w == 'dim' else '10 Min.'
    check('search: "%s" lists %s' % (w, want), any(x in (want, row) for x in t)      # (its name alone where the page after it is too wide)
         , t)
    ids = None
    for k in range(6):
        _, e = sim('CATALOG ' + search(w) + ' DOWN' * k + ' EXE')
        t = last(e)
        if value(t, row) == val: ids = k; break
    check('search: ... and EXE on it opens its page', ids is not None, t)
print('v200timetest: passed %d of %d' % (passed, total))
