#!/usr/bin/env python3
"""v200holdtest: keys held down in lists, and lists that draw only what changed (V200HOLD, docs/reports/REPORT-v200hold.md).

1. lib/keys.c on the host (v200holdkeys.c): a page key repeats only where the program asks for it, 400 ms after the
   press and then every 150 ms; none queued when it is let go; one press with the extras off.
2. The simulator: the screens where PAGE UP / PAGE DOWN and + / - repeat, and those where they stay one press; a held
   key stops at the end of a list, a fresh press goes round; with the + off everything as before.
3. Random walks through the lists, in Light, a dark theme, another language and Large Text: each frame is the one that
   drawing everything again gives (SIM_SLOW=1), and nothing outside the rows sent to the panel changed.
4. What a step costs (instructions on this PC).

    tests/v200holdtest.py [word ...]       the checks whose name has a word
"""
import os, random, subprocess, sys, tempfile
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
import scratch
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
words = sys.argv[1:]
passed = total = 0
def check(name, ok, what):
    global passed, total
    if words and not any(w in name for w in words): return
    total += 1
    passed += bool(ok)
    print('%s %-24s %s' % ('ok  ' if ok else 'FAIL', name, what))

# 1. lib/keys.c ----------------------------------------------------------------------------------------
exe = tempfile.mktemp(prefix='v200holdkeys_')
r = subprocess.run(['gcc', '-O1', '-w', '-DKEYS_HOST', '-I', '../../lib', '-I', '../sim', '-o', exe,
                    '../../lib/keys.c', 'v200holdkeys.c'], capture_output=True, text=True)
ev = {}
if r.returncode == 0:
    for l in subprocess.run([exe], capture_output=True, text=True).stdout.splitlines()[1:]:
        p = l.split()
        ev[p[0]] = [tuple(int(v) for v in s.split(':')) for s in p[1:]]
    os.unlink(exe)
check('keys-build', r.returncode == 0, 'v200holdkeys.c builds with lib/keys.c ' + r.stderr[:200])
at = lambda n: [e[0] for e in ev.get(n, [])]
gaps = lambda n: [b - a for a, b in zip(at(n), at(n)[1:])]
check('keys-off', len(at('off')) == 1, 'extras off: PAGE DOWN held 3 s: %d press' % len(at('off')))
g = gaps('page')
check('keys-first', g and 400 <= g[0] <= 416, 'the first repeat 400 ms after the press (+ one scan): %s' % g[:1])
check('keys-pace', len(g) > 14 and all(134 <= x <= 166 for x in g[1:]) and abs(sum(g[1:]) / len(g[1:]) - 150) < 2, 'then every 150 ms: %s' % g[1:6])
check('keys-count', len(at('page')) in (18, 19), 'held 3 s: %d pages (1 + 1 + 2600 / 150 = 19)' % len(at('page')))
check('keys-notasked', len(at('notasked')) == 1, 'not asked for: %d press' % len(at('notasked')))
check('keys-end', len(at('end')) == 6, 'five moves, then the end: %d keys in 3 s' % len(at('end')))
s = at('slow')
check('keys-slow', len(s) > 6 and max(s) <= 3100 and all(x >= 220 for x in gaps('slow')), 'a page that takes 220 ms: none after it is let go (the last at %s of 3100), no burst: %s' % (max(s or [0]), gaps('slow')[:4]))
check('keys-again', len([t for t in at('again') if t >= 900]) == 1, 'let go and pressed again: a new press: %s' % at('again'))
o = ev.get('other', [])
check('keys-other', o and o[-1][0] < 1100 and len([e for e in o if e[0] >= 1000]) == 1, 'another key ends the hold: %s' % [e[0] for e in o])
d, f = gaps('down'), gaps('offdown')
check('keys-arrows', d and 500 <= d[0] <= 516 and min(d) >= 16 and len(d) > len(f) > 45, 'DOWN as before: 500 ms, 50 ms, and faster with the extras: %d and %d in 3 s' % (len(d), len(f)))
l = ev.get('left', [])
check('keys-left', len(l) > 20 and l[0][1] == 500 and all(0 < e[1] <= 50 and e[2] == max(0, e[1] - 10) and 0 <= n[0] - (e[0] + e[1]) < 17 for e, n in zip(l[1:], l[2:])) and at('gone') == [-1],
      'ms until the next repeat: 500 after the press, then until the next key; -1 once it is let go: %s, %s' % (l[:3], at('gone')))

# 2. the simulator --------------------------------------------------------------------------------------
def run(app, keys, env=None, vanilla=False):
    e = dict(os.environ, SIM_APP=app, SIM_RAD='1', SIM_LOWER='0')
    for k in ('SIM_VANILLA', 'SIM_COST', 'SIM_TEXTLOG', 'SIM_SLOW', 'SIM_THEME', 'SIM_LANG', 'SIM_STORE'): e.pop(k, None)
    if vanilla: e['SIM_VANILLA'] = '1'
    if env: e.update(env)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True)
    return p.stdout, p.stderr.decode('latin-1').splitlines(), p.returncode
N = lambda k, n: ' '.join([k] * n)
repeats = lambda log: [int(l.split()[2]) for l in log if l.startswith('KEY (repeat')]
QUEST = 'CATALOG 5 1 SQUARE MUL DIV COS 9 8'
HIST = ' '.join('%d PLUS 1 EXE' % i for i in (1, 2, 3, 4, 5, 6, 7, 8, 9)) + ' ' + ' '.join('%d MUL 2 EXE' % i for i in (1, 2, 3, 4, 5, 6, 7, 8, 9))
F = 'XTT SQUARE MINUS 2 XTT MINUS 3 EXE'
GO = [  # name, app, keys before, key
    ('question', 'os', QUEST + ' EXE', 'PGDOWN'), ('question-up', 'os', QUEST + ' EXE UP', 'PGUP'),
    ('home-search', 'os', 'CATALOG', 'PGDOWN'), ('home', 'os', '', 'PGDOWN'),
    ('calc-search', 'calc', 'SHIFT CATALOG', 'PGDOWN'), ('catalog-all', 'calc', 'CATALOG UP OK', 'PGDOWN'),
    ('settings', 'calc', 'SETTINGS', 'PGDOWN'), ('history', 'calc', HIST, 'PGUP'),
    ('graph-in', 'gt', F + ' NEXTTAB OK', 'PLUS'), ('graph-out', 'gt', F + ' NEXTTAB OK', 'MINUS'),
]
def pages(ms): return 1 if ms < 400 else 2 + (ms - 400) // 150
for name, app, pre, key in GO:
    ms = 560 if name in ('home', 'settings', 'catalog-all') else 860
    a, log, rc = run(app, pre + ' %s:%d' % (key, ms), {'SIM_TEXTLOG': '1'})
    b = run(app, pre + ' ' + N(key, pages(ms)))[0]
    c = run(app, pre + ' ' + key)[0]
    rep = repeats(log)
    check('repeat-' + name, rc == 0 and a == b and a != c and rep and rep[0] == 400 and all(y - x == 150 for x, y in zip(rep, rep[1:])),
          '%s held %d ms = %d presses: repeats at %s' % (key, ms, pages(ms), rep))
    a, log, rc = run(app, pre + ' %s:3000' % key, {'SIM_TEXTLOG': '1'}, vanilla=True)
    if app != 'os' or name == 'home':
        b = run(app, pre + ' ' + key, vanilla=True)[0]
        check('off-' + name, rc == 0 and a == b and not repeats(log), 'the + off: %s held 3 s is one press' % key)
STAY = [
    ('graph-full', 'gt', F + ' NEXTTAB OK', 'PGDOWN'), ('graph-back', 'gt', F + ' NEXTTAB OK PGDOWN', 'PGUP'),
    ('recur-editor', 'recur', '', 'PGDOWN'), ('equation-cells', 'equation', 'OK OK', 'PGDOWN'),
    ('digit', 'calc', '', '1'), ('ok', 'calc', 'SETTINGS', 'OK'), ('back', 'calc', 'SETTINGS OK', 'BACK'), ('exe', 'calc', '1 PLUS 1', 'EXE'),
    ('plus-typed', 'calc', '1', 'PLUS'), ('minus-typed', 'calc', '1', 'MINUS'), ('letter', 'os', 'CATALOG', '5'), ('tools', 'calc', '', 'TOOLS'),
]
for name, app, pre, key in STAY:
    a, log, rc = run(app, pre + ' %s:3000' % key, {'SIM_TEXTLOG': '1', 'SIM_KEYREP': '0'})      # (V200CATBACK: a key that types: v200keyreptest)
    b = run(app, pre + ' ' + key)[0]
    check('stays-' + name, rc == 0 and a == b and not repeats(log), '%s held 3 s: one press' % key)
ENDS = [('question', 'os', QUEST + ' EXE'), ('catalog-all', 'calc', 'CATALOG UP OK'), ('settings', 'calc', 'SETTINGS'), ('home-search', 'os', 'CATALOG'),
        ('science-topics', 'os', 'LEFT LEFT LEFT LEFT OK'), ('science-form', 'os', 'LEFT LEFT LEFT LEFT OK OK OK')]
for name, app, pre in ENDS:
    last = run(app, pre + ' UP')[0]            # (a fresh press goes round: the last row)
    first = run(app, pre + ' UP DOWN')[0]
    ms = 60000
    check('end-down-' + name, run(app, pre + ' DOWN:%d' % ms)[0] == last, 'DOWN held stops at the last row')
    check('end-page-' + name, run(app, pre + ' PGDOWN:%d' % ms)[0] == last, 'PAGE DOWN held stops there too')
    check('end-up-' + name, run(app, pre + ' UP UP:%d' % ms)[0] == first, 'UP held stops at the first row')
    check('end-round-' + name, run(app, pre + ' DOWN:%d DOWN' % ms)[0] == first != last, 'pressed again there: round to the first')
a = run('calc', 'CATALOG UP OK DOWN:3000', vanilla=True)[0]
check('off-down-round', a == run('calc', 'CATALOG UP OK ' + N('DOWN', 52), vanilla=True)[0], 'the + off: a held DOWN goes round as before (52 presses in 3 s)')

# 3. random walks: each frame as drawing everything again gives it --------------------------------------
LISTS = [
    ('question', 'os', QUEST + ' EXE', '5 1 SQUARE DEL DEL DEL'), ('home-search', 'os', 'CATALOG', 'DIV COS 9 DEL DEL SHIFT ALPHA'),
    ('calc-search', 'calc', 'SHIFT CATALOG', 'DIV COS DEL DEL'), ('catalog', 'calc', 'CATALOG', 'OK BACK TOOLS'),
    ('catalog-all', 'calc', 'CATALOG UP OK', 'OK BACK BACK UP OK'), ('settings', 'calc', 'SETTINGS', ''), ('tools', 'calc', 'TOOLS', ''),
    ('science-search', 'os', 'CATALOG 7 XTT MUL MUL', 'DEL MUL DEL DEL MUL MUL'),       # MASS: the sciences' rows under the others
    ('subject-search', 'computing', 'CATALOG POW XTT DIV XTT', 'DEL XTT DEL DEL DIV XTT'),       # DATA: rows two places high (V200SUBJSEARCH)
]
LOOKS = [('light', {}), ('dark', {'SIM_THEME': 'dark'}), ('french', {'SIM_LANG': 'fr'}), ('dark-spanish', {'SIM_THEME': 'dark', 'SIM_LANG': 'es'}), ('large', {'SIM_LARGE': '1'}), ('femboy', {'SIM_THEME': 'Femboy Dark'})]
def walk(a):
    (name, app, pre, extra), (look, env), seed = a
    rnd = random.Random('%s %s %d' % (name, look, seed))
    keys = []
    extra = extra.split()
    while len(keys) < 60:
        if extra and rnd.random() < .12:
            if name.startswith('catalog'):
                k = rnd.choice(extra)
                keys += ['BACK', 'CATALOG'] if k == 'BACK' else [k] if k == 'TOOLS' else []
            else: keys.append(rnd.choice(extra))
        else: keys += [rnd.choice(['DOWN'] * 4 + ['UP'] * 3 + ['PGDOWN'] * 2 + ['PGUP'])] * rnd.choice([1, 1, 2, 5])
    keys = pre + ' ' + ' '.join(keys)
    fd, chk = tempfile.mkstemp(prefix='v200hold_'); os.close(fd)
    e = dict(env, SIM_COST='1', SIM_ROWCHECK='1')
    if 'SIM_THEME' in env: e['SIM_PANELCHECK'] = chk
    pa, la, ra = run(app, keys, e)
    pb, lb, rb = run(app, keys, dict(env, SIM_COST='1', SIM_SLOW='1'))
    bad = open(chk).read(); os.unlink(chk)
    ha = [l.split()[1::11] for l in la if l.startswith('COST ')]
    hb = [l.split()[1::11] for l in lb if l.startswith('COST ')]
    missed = [l for l in la if l.startswith('ROWS MISSED')]
    diff = next((i for i, (x, y) in enumerate(zip(ha, hb)) if x != y), None)
    ok = ra == rb == 0 and pa == pb and ha == hb and len(ha) > 50 and not missed and not bad
    return ('walk-%s-%s-%d' % (name, look, seed), ok, '%d frames the same as drawn whole%s' % (len(ha), '' if ok else
            ': first difference at key %s, %s, panel %r: %s' % (diff, missed[:1], bad[:120], keys)))
jobs = [(l, k, s) for l in LISTS for k in LOOKS for s in (1, 2)]
with ThreadPoolExecutor(8) as ex:
    for w in ex.map(walk, jobs): check(*w)

# 4. costs ------------------------------------------------------------------------------------------------
STEP, SCROLL, NEW = 150000, 250000, 85000
# (V210BIGSEARCH: the large panel's page is six rows, not five, each an eighth wider: a page costs a quarter more at most, and a step in it no more than before)
large = lambda name: 1.25 if name in ('question', 'home-search', 'calc-search') else 1
for name, app, pre in [('question', 'os', QUEST + ' EXE'), ('home-search', 'os', 'CATALOG'), ('calc-search', 'calc', 'SHIFT CATALOG'),
                       ('catalog', 'calc', 'CATALOG'), ('catalog-all', 'calc', 'CATALOG UP OK')]:
    for look, env in LOOKS[:5]:
        # in a language a row's words are unpacked the first time they are on show (V200LANGTEXT): that pass may cost NEW more,
        # the same keys again 10,000 (its words are longer)
        n, walk_, lang = len(pre.split()) + 1, ' DOWN DOWN DOWN DOWN DOWN DOWN DOWN PGDOWN PGDOWN PGUP PGUP', 'SIM_LANG' in env
        c = [int(l.split()[2]) for l in run(app, pre + walk_ * (1 + lang) + ' HOME', dict(env, SIM_COST='1'))[1] if l.startswith('COST ')][n:n + 11 * (1 + lang)]
        most = int((SCROLL + (NEW if lang else 0)) * large(name))
        # (V210FINDIT: HOME's search begins with rows of words, long in French and Spanish, where Casio's signs were: still under what the first pass may cost)
        again = int((SCROLL + (45000 if name == 'home-search' else 10000)) * large(name))
        check('cost-%s-%s' % (name, look), len(c) == 11 * (1 + lang) and 0 < max(c[:4]) <= STEP and max(c[4:11]) <= most and (not lang or max(c[11:]) <= again),
              'inside the window %d (at most %d), scrolling %d (at most %d), again %d' % (max(c[:4] or [0]), STEP, max(c[4:11] or [0]), most, max(c[11:] or [0])))

# ... and what a theme's own colours cost on top (SIM_COST leaves them out): 1,400,000 and 1,900,000 before
for look, env in LOOKS:
    if 'SIM_THEME' not in env: continue
    c = [int(l.split()[1]) for l in run('os', QUEST + ' EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN PGDOWN PGDOWN', dict(env, SIM_PANELCOST='1'))[1] if l.startswith('PANEL ')][-9:]
    check('cost-theme-%s' % look, len(c) == 9 and 0 < max(c[:4]) <= 800000 and max(c[4:]) <= 1125000,
          'inside the window %d (at most 800000), scrolling %d (at most 1125000: six rows)' % (max(c[:4] or [0]), max(c[4:] or [0])))

print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
