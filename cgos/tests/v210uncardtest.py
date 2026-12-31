#!/usr/bin/env python3
"""V210UNCARD: Financial and Geometry on CASIO's own screens again (v1fintest and v200geomboxtest have their keys and frames).
    v210uncardtest.py [-v]
1. over     the + 's grey words never cover a pixel of CASIO's: every calculation, first and last rows, lit and not, in six languages
2. words    each of them is in the language asked for: beside the rows, What Is This?, Input Descriptions, Answer in Words, Year by Year
3. sums     Year by Year, bar by bar, and the examples of What Is This? against sums done here
4. forgot   a forgotten row is named once for each calculation; the same key again takes it as 0; the + off never says it
5. LEFT     turns paid into got on the rows with money, and nothing else
6. gone     no tile is left in the source; a list that scrolls leaves its tabs where they are
Prints 'passed N of M'."""
import io, os, re, subprocess, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import scratch
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = HERE + '/../sim/build/sim'
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:400] if not ok else ''))
def run(keys, **kw):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_RAD='1', SIM_TEXTLOG='1', SIM_LOWER='0', SIM_ANIM='0', SIM_LINES='1', **kw)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=e, cwd=scratch.DIR)
    log = p.stderr.decode('latin-1')
    t = [l.split(' ', 3)[3].replace(r'\x87', '-') for l in log[max(log.rfind('\nKEY '), 0):].splitlines() if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
    return (np.asarray(Image.open(io.BytesIO(p.stdout)).convert('RGB')).astype(int) if p.returncode == 0 else None), t
def par(f, jobs):
    with ThreadPoolExecutor(8) as ex: return list(ex.map(f, jobs))
T = lambda v: ' '.join({'-': 'MINUS', '.': 'DOT'}.get(c, c) for c in str(v))
def ask(mode, item, vals): return ' '.join(('EXP %s OK DOWN %s DOWN %s PGUP OK' % ('DOWN ' * mode, 'RIGHT ' * item, ' '.join('DOWN' if v is None else T(v) + ' EXE' for v in vals))).split())
def form(mode): return ' '.join(['EXP'] + ['DOWN'] * mode + ['OK'])
LANGS = ['', 'fr', 'es', 'pt', 'it', 'nl']
NAMES = ('Simple Interest', 'Compound Interest', 'Cash Flow', 'Amortization', 'Conversion', 'Cost/Sell/Margin', 'Days Calculation', 'Depreciation', 'Bond Calculation')
SRC = open(HERE + '/../src/fin_words.inc').read()
LONG = ask(1, 4, [360, '4.75', '-98765.43', '-1234.56', None, 12, 12])
BIG = ask(1, 2, [30, 12, None, '-123456789', '987654321', 1, 1])

#--- 1. over -----------------------------------------------------------------------------------------
def clear(j):
    lang, k = j
    a, b = run(k, SIM_LANG=lang or 'en')[0], run(k, SIM_LANG=lang or 'en', SIM_VANILLA='1')[0]
    if a is None or b is None: return False, 'no picture'
    d = (a != b).any(axis=2)
    page = b[60, 390]                                   # (beside the rows: the page's colour)
    ink = d & (abs(b - page).sum(axis=2) > 60)         # CASIO's ink that isn't as it was
    ys, xs = np.nonzero(ink)
    lit = [y for y in set(ys) if (abs(b[y, 2:380] - page).sum(axis=1) > 60).mean() > 0.6]          # (the lit row is all ink: there the words are white on it)
    left = [(int(x), int(y)) for x, y in zip(xs, ys) if y not in lit]
    white = [(int(x), int(y)) for x, y in zip(xs, ys) if y in lit and abs(a[y, x] - b[y, x]).sum() < 60]
    lost = int((d & (abs(b - page).sum(axis=2) <= 60))[[y for y in lit]].sum()) if lit else 0      # (white letters of CASIO's on it that went)
    return not left and not lost, (left[:4], lost, white[:2])
WHERE = ['EXP', 'EXP DOWN DOWN', 'EXP UP', 'EXP DOWN DOWN DOWN'] + [form(m) for m in range(9)] + [form(m) + ' UP UP' for m in range(9)] + [LONG, BIG, form(1) + ' DOWN DOWN DOWN DOWN 5 EXE UP', form(3) + ' DOWN DOWN DOWN DOWN DOWN DOWN']
jobs = [(l, k) for l in LANGS for k in WHERE]
for (l, k), (ok, info) in zip(jobs, par(clear, jobs)): check('nothing of CASIO\'s is covered: %s, %s' % (l or 'en', k[-60:]), ok, info)

#--- 2. words ----------------------------------------------------------------------------------------
def tsv(l): return dict(x.rstrip('\n').split('\t')[:2] for x in open(HERE + '/../lang/%s.tsv' % l, encoding='utf-8') if '\t' in x)
MINE = set(re.findall(r'"([A-Z][^"\\]{3,})"', SRC))          # every text of ours in it
SAME = {l: {a for a, b in tsv(l).items() if a == b} for l in LANGS[1:]}
def english(l, t): return [x for x in t if x.split(':')[0] in MINE and x.split(':')[0] not in SAME[l] | set(NAMES)]
GCSE = ask(1, 4, [4, 3, -2000, 0, None, 1, 1])
SEE = ['EXP', 'EXP UP'] + [form(m) for m in range(9)] + [form(m) + ' UP UP' for m in range(9)] + ['EXP ' + 'DOWN ' * m + 'TOOLS 1' for m in range(9)] + [GCSE + ' TOOLS 5', GCSE + ' TOOLS 6', GCSE + ' TOOLS 7', GCSE + ' TOOLS 8', GCSE + ' TOOLS',
       ask(6, 0, []) + ' TOOLS 4', ask(7, 0, [5, 20, 12000, 2000, 2, 7]) + ' TOOLS 5', ask(3, 3, [1, 12, 60, 7, 20000, -400, 0, 12, 12]) + ' TOOLS 4', form(1) + ' DOWN OK']
for l in LANGS[1:]:
    for k, (im, t) in zip(SEE, par(lambda k: run(k, SIM_LANG=l), SEE)): check('%s, %s: no English word of ours' % (l, k[-40:]), im is not None and t and not english(l, t), english(l, t))
check('... and in English they are there', sum(bool(set(run(k)[1]) & MINE) for k in SEE[:20]) == 20)
GEO = ['COMMA TOOLS %s' % k for k in ('1 1', '1 2', '1 2 OK RIGHT', '1 6', '1 6 OK RIGHT', '1 7 OK RIGHT', '2 1', '2 1 OK RIGHT', '2 5', '6 2', '6 3', '6 4')]
en = {k: set(run(k)[1]) for k in GEO}
for l in LANGS[1:]:
    for k, (im, t) in zip(GEO, par(lambda k: run(k, SIM_LANG=l), GEO)):
        said = [x for x in en[k] if ':' in x]
        check('%s, %s: the step in the status bar' % (l, k), im is not None and said and not set(said) & set(t) and any(':' in x or 'x' for x in t), (said, t))

#--- 3. sums -----------------------------------------------------------------------------------------
def grown(k, pv, pmt, i): return pv * (1 + i) ** k + sum(pmt * (1 + i) ** j for j in range(k))
for n, rate, pv, pmt, py in ((60, 4.5, 1000, 50, 12), (4, 3, 2000, 0, 1), (20, 6, 0, 75, 4), (36, 9.9, 500, 20, 12), (8, 5, 1200, 100, 1)):
    k = ask(1, 4, [n, rate, -pv, -pmt, None, py, py]) + ' TOOLS 6'
    years = n // py
    for back in range(0, min(years, 3) + 1):
        t = run(k + ' LEFT' * back)[1]
        y = years - back
        want = grown(y * py, pv, pmt, rate / 100 / py)
        m = re.match(r'After (\d+) years?: ([\d.]+)', t[0]) if t else None
        check('year by year: %s, after %d years' % ((n, rate, pv, pmt, py), y), m and int(m.group(1)) == y and abs(float(m.group(2)) - want) <= 0.00501, (want, t[:6]))
        paid = pv + pmt * y * py
        check('... paid in, interest', any(x == '%g' % paid for x in t) and any(re.match(r'[\d.]+$', x) and abs(float(x) - (want - paid)) <= 0.00501 for x in t), (paid, want - paid, t[:6]))
def value(k, name): t = run(k)[1]; return next((t[i + 2] for i in range(4, len(t) - 2) if t[i] == name and t[i + 1] == '='), '?')
irr = (0.6 + (0.36 + 2.4) ** 0.5) / 2 - 1                # -100, 60, 60
b12 = 20000 * (1 + .07 / 12) ** 12 - 400 * ((1 + .07 / 12) ** 12 - 1) / (.07 / 12)
for k, name, want, said in ((ask(0, 0, [90, '4.25', 1500]), 'SI', -1500 * .0425 * 90 / 365, 'SI is 15.72'), (GCSE, 'FV', 2000 * 1.03 ** 4, 'FV is 2251.02'),
                            ('4 MINUS 1 0 0 EXE 6 0 EXE 6 0 EXE HOME ' + ask(2, 1, [5]), 'IRR', irr * 100, 'IRR is 13.07%'), (ask(3, 0, [1, 12, 60, 7, 20000, -400, 0, 12, 12]), 'BAL', b12, 'PM2=12 finds what is left after 12 payments'),
                            (ask(4, 0, [12, None, '6.5']), 'EFF', ((1 + .065 / 12) ** 12 - 1) * 100, 'EFF is 6.70'), (ask(5, 2, [30, 45]), 'Mrg', 100 * 15 / 45, 'Mrg is 33.3'),
                            (ask(7, 0, [5, 20, 12000, 2000, 1, 12]), 'SL1', 2000, 'SL says it loses 2000 a year')):
    got = value(k, name)
    check('the example "%s"' % said, said in SRC and got != '?' and abs(float(got) - want) < 1e-5 * max(1, abs(want)), (got, want))

#--- 4. forgot, 5. LEFT ------------------------------------------------------------------------------
SAY = 'Fill in this row first:'
for m, item, row in ((0, 0, 'n  Number of days'), (1, 1, 'n  Number of payments'), (3, 0, 'PM1  From payment'), (4, 0, 'n  Times a year'), (5, 0, 'Sel'), (7, 0, 'n  Years it lasts'), (8, 0, 'RDV')):
    k = ask(m, item, [])
    k = k.replace('DOWN PGUP OK', 'OK')
    t = run(k)[1]
    check('%s: the forgotten row is named' % NAMES[m], SAY in t and any(x.startswith(row) for x in t), t[-4:])
    check('... once: the message goes and the row is lit', SAY not in run(k + ' BACK')[1])
    check('... not with the + off', SAY not in run(k, SIM_VANILLA='1')[1])
k = ask(0, 0, [90, None, 1500])
check('the same key again takes it as 0', SAY in run(k)[1] and SAY not in run(k + ' BACK PGUP OK')[1], run(k + ' BACK PGUP OK')[1][-6:])
check('a date needs nothing', SAY not in run(ask(6, 0, []))[1])
for i, name, turns in ((2, 'n', 0), (3, 'I%', 0), (4, 'PV', 1), (5, 'PMT', 1), (6, 'FV', 1)):
    k = form(1) + ' DOWN' * i + ' 2 5 EXE UP'
    a, b, c = value(k, name), value(k + ' LEFT', name), value(k + ' LEFT LEFT', name)
    check('LEFT on %s: %s' % (name, 'the other way, and back' if turns else 'nothing'), a == c == '25' and b == ('-25' if turns else '25'), (a, b, c))
    check('... with the + off it does nothing', value(k + ' LEFT', name) == '25' and True if not turns else (lambda t: '-25' not in t)(run(k + ' LEFT', SIM_VANILLA='1')[1]))

#--- 6. gone -----------------------------------------------------------------------------------------
S = HERE + '/../src/'
for f in ('cards.c', 'cards.h', 'fin_cards.inc', 'geom_box.inc'): check('%s is gone' % f, not os.path.exists(S + f))
left = [f for f in os.listdir(S) if f.endswith(('.c', '.h', '.inc')) and re.search(r'cards\.h|card_key|card_number|anim_card|geom_box|fin_cards|What do you want to draw', open(S + f, encoding='latin-1').read())]
check('no source file knows of them', not left, left)
import v200animlib as L
for k in ('EXP' + ' DOWN' * 6, 'EXP' + ' DOWN' * 7, 'EXP DOWN OK' + ' DOWN' * 7, 'EXP' + ' DOWN' * 8 + ' UP' * 6):
    r = L.run(k, 1, shots=True)
    P = [np.frombuffer(r.shots[i][-396 * 224 * 3:], np.uint8).reshape(224, 396, 3) for i in r.pics[-1]]
    check('%d keys: the tabs stand still in every step of the scroll' % len(k.split()), len(P) >= 3 and all((p[201:] == P[-1][201:]).all() for p in P), len(P))
print('v210uncardtest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
