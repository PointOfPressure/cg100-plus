#!/usr/bin/env python3
"""V110FIN: Financial (HOME badge F).
    v1fintest.py [-v] [word ...]      -v: side-by-side sheets in conform/v1fin; words: only the frames with one

1. frames  against OS 02.20, every pixel in RGB565: the scrape (ref/scrape, "Financial/...", 87 frames) and v1fin_ref/
           (the emulator's OS 02.20, cgemu --os, 22 Dec 2026; keys.json: each one's keys from HOME and its picture):
           every calculation, each Solve for, the settings that change it, the errors, typing, dates, the memorandum,
           Table, graphs, Trace, Tools, and 178 random questions (F...)
           Masked: the text cursor, the middle of Trace's pointer (they blink)
           KNOWN: where the OS itself is out in the last digit, or a rounding tie of a graph's pixel
2. maths   the answers against the formulas worked out to 50 digits here
3. keeps   the app's record over an exit; one memory for each letter; P/Y sets C/Y
4. extras  Show Working's lines (and none with the + off, or once a value changes); an IRR the OS gives up on
5. search  each calculation by its words, BACK from it; the three settings
7. cold    the deflated text is unpacked (src/coldstr.c) before main() and anything else runs, by files with
           their own text; and a build with the COLD files and popup.c reporting, started fresh and with what other apps stored
4b cards   the + 's own screens (fin_cards.inc): the numbered cards, the form, its signs, the answer, the bars
6. themes  every theme: no colour a theme does not map (SIM_THEMECHECK); Full Screen"""
import json, re, sys, numpy as np, subprocess, io, os, tempfile, shutil
import scratch
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal as Dec, getcontext
from PIL import Image
from ref_index import scrape
from conform import list_strip_mask
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = '../sim/build/sim'
clean = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
env = dict(clean, SIM_APP='os', SIM_VANILLA='1', SIM_RAD='1', SIM_LOWER='0')
words = sys.argv[1:]
sheet = '-v' in words
words = [w for w in words if w != '-v']
passed = total = 0

def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if sheet or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:300]))

#--- 1. frames ---------------------------------------------------------------------------------------
def q(im):
    a = np.asarray(im, int)
    return np.stack([a[..., 0] >> 3, a[..., 1] >> 2, a[..., 2] >> 3], axis=2)

cases = []
for x in scrape('Financial/'):
    if x['path'].startswith('Financial/'):
        cases.append((x['path'][len('Financial/'):], x['keys'], 'ref/scrape/frames/%s.png' % x['frame']))
for n, v in sorted(json.load(open('v1fin_ref/keys.json')).items()):
    cases.append(('os/' + n, v['sim'].split(), 'v1fin_ref/%s.png' % v['png']))
cases = [c for c in cases if not words or any(w in c[0] for w in words)]

def one(c):
    name, keys, ref = c
    r = subprocess.run([SIM] + keys, capture_output=True, env=env, timeout=120)
    if r.returncode or not r.stdout:
        return name, -1, 'sim failed %s %s' % (r.returncode, r.stderr[-300:])
    imb = Image.open(io.BytesIO(r.stdout)).convert('RGB')
    ima = Image.open(ref).convert('RGB').crop((0, 0, 384, 216))
    d = (q(ima) != q(imb)).any(axis=2)
    if keys[0] != 'EXP': d &= ~list_strip_mask(d)       # (Calculate's own frames, for the popup's keys: its right edge)
    if d[24:].any():                    # the text cursor: the only thing different, 2 or 3 wide and 12 or more tall
        ys, xs = np.nonzero(d[24:])
        if xs.max() - xs.min() < 3 and ys.max() - ys.min() >= 11: d[24:] = False
    n = int(d.sum())
    if n == 1:                          # the pointer's middle
        (y,), (x,) = np.nonzero(d)
        b = np.asarray(imb, int)[max(0, y - 3):y + 4, max(0, x - 3):x + 4].reshape(-1, 3)
        if ((b[:, 0] > 200) & (b[:, 1] < 60) & (b[:, 2] > 200)).sum() > 5: n = 0
    if sheet and n:
        s = Image.new('RGB', (1160, 216), (255, 0, 255))
        s.paste(ima, (0, 0)); s.paste(imb, (388, 0))
        dd = np.asarray(imb).copy(); dd[d] = (255, 128, 0)
        s.paste(Image.fromarray(dd), (776, 0))
        os.makedirs('conform/v1fin', exist_ok=True)
        s.save('conform/v1fin/' + name.replace('/', '_').replace('>', '') + '.png')
    if not n: return name, 0, ''
    ys, xs = np.nonzero(d)
    return name, n, 'x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max())

with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, cases))
for name, n, info in res:
    total += 1
    passed += n == 0
    if n: print('%-44s %d  %s' % (name, n, info))
if words:
    print('v1fintest: passed %d of %d (frames only)' % (passed, total))
    sys.exit()

#--- the simulator's texts -----------------------------------------------------------------------------
def run(keys, plus=True, **kw):
    e = dict(clean, SIM_APP='os', SIM_RAD='1', SIM_TEXTLOG='1')
    if not plus: e.update(SIM_VANILLA='1', SIM_LOWER='0')
    e.update(kw)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, env=e, timeout=300)
    return p.returncode, p.stdout, p.stderr.decode('latin1')
def last(err):
    i = max(err.rfind('\nKEY '), 0)
    return [l.split(' ', 3)[3] for l in err[i:].splitlines() if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
def T(v): return ' '.join({'-': 'MINUS', '.': 'DOT'}.get(c, c) for c in str(v))
def ask(mode, item, vals, pre=''):
    """mode's Setup, item of Solve for, the rows from the first (None: skip), Solve"""
    return ' '.join(('EXP %s %s OK DOWN %s DOWN %s PGUP OK' % (pre, 'DOWN ' * mode, 'RIGHT ' * item,
        ' '.join('DOWN' if v is None else T(v) + ' EXE' for v in vals))).split())
ROWS = [3, 7, 2, 9, 3, 3, 3, 6, 6]      # each form's rows that are typed (dates and lists too)
def cards(mode, item, vals, end='NEXTTAB'):
    """the same with the + on: its card, TOOLS > Solve for, the form's rows from the first (EXE goes on), the answer.
    A number above 0 is money got: LEFT where the form says "you pay" (PV, PMT, PRC until they are changed)"""
    ks = ['EXP', str(mode + 1), 'TOOLS', '2', str(item + 1), 'PGUP']
    for i, v in enumerate(vals):
        if v is None: ks.append('DOWN'); continue
        ks += [T(v), 'EXE']
        if mode == 1 and i in (2, 3) and float(v) > 0: ks += ['UP', 'LEFT', 'DOWN']
    return ' '.join(ks + [end])
BGN = 'SETTINGS 1 1 BACK'
def results(keys, plus=False, **kw):
    """label -> value of the rows on the last screen"""
    t = last(run(keys, plus, **kw)[2])
    return {t[i]: t[i + 2].replace(r'\x87', '-') for i in range(len(t) - 2) if t[i + 1] == '='}

#--- 2. maths ----------------------------------------------------------------------------------------
getcontext().prec = 50
def shown(v):
    """ten characters, cut, as Setup shows an amount from 0.01 up to six figures"""
    s = '%.14g' % v
    s = '%.*f' % (max(0, 14 - len(str(int(abs(v))))), v)
    s = s[:10 + (0 if '.' in s[:10] else 0)]
    return (s.rstrip('0').rstrip('.') if '.' in s else s) or '0'
def rate(I, py, cy): return (1 + Dec(I) / 100 / cy) ** (Dec(cy) / Dec(py)) - 1
def tvm(n, I, pv, pmt, fv, py, cy, item, bgn):
    i, n = rate(I, py, cy), Dec(n)
    b = (1 + i) ** -n
    a = (1 + (i if bgn else 0)) * (1 - b) / i
    pv, pmt, fv = (None if x is None else Dec(x) for x in (pv, pmt, fv))
    return -(a * pmt + b * fv) if item == 2 else -(pv + b * fv) / a if item == 3 else -(pv + a * pmt) / b
NAMES = ('n', 'I%', 'PV', 'PMT', 'FV')
import random
rnd = random.Random(1)
for k in range(24):
    item, bgn = 2 + k % 3, k % 2
    v = [rnd.randint(2, 360), rnd.choice(['3', '4.75', '7.2', '11.99']), str(rnd.randint(500, 90000)), str(-rnd.randint(20, 900)),
         str(rnd.choice([0, -5000])), rnd.choice([1, 4, 12]), rnd.choice([1, 2, 12])]
    v[item] = None
    want = float(tvm(*v, item, bgn))
    if not 0.01 <= abs(want) < 99999: continue
    got = results(ask(1, item, v, BGN if bgn else '')).get(NAMES[item], '?')
    check('compound %s %s' % (v, 'Bgn' if bgn else 'End'), got != '?' and abs(float(got) - want) <= 10.0 ** -len(got.partition('.')[2]) * 1.001, (got, want))   # one of its last digit
for k in range(8):          # a rate or a term, put back into the equation
    n, pv, pmt = rnd.randint(12, 240), rnd.randint(5000, 60000), 0
    pmt = -round(pv / n * rnd.uniform(1.1, 1.6), 2)
    got = results(ask(1, 1, [n, None, pv, pmt, 0, 12, 12])).get('I%', '?')
    back = float(tvm(n, got, None, str(pmt), 0, 12, 12, 2, 0)) if got != '?' else 0
    check('I%% of n=%d PV=%d PMT=%s' % (n, pv, pmt), abs(back - pv) < pv * 1e-7, (got, back))

#--- 3. keeps ----------------------------------------------------------------------------------------
tmp = tempfile.mkdtemp()
try:
    run(ask(1, 4, [48, '4.8', -1000, -100, None, 4]) + ' HOME PAUSE=6000', plus=False, SIM_STORE=tmp)
    r = results('EXP DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN', SIM_STORE=tmp)
    check('the record: Compound Interest, P/Y 4 and C/Y with it', r.get('P/Y') == '4' and r.get('C/Y') == '4', r)
    t = last(run('EXP', plus=False, SIM_STORE=tmp)[2])
    check('the record: the calculation and its Solve for', 'Compound Interest' in t and 'FV' in t, t)
    r = results('EXP RIGHT RIGHT', SIM_STORE=tmp)
    check('one memory for each letter: n in Amortization', r.get('n') == '48' and r.get('PV') == '-1000', r)
    t = [x.replace(r'\x87', '-') for k in ('EXP DOWN', 'EXP PGDOWN') for x in last(run(k, SIM_STORE=tmp)[2])]
    check('the record: the cards read it too', 'Compound interest' in t and '48' in t and '4 a year' in t, t)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

#--- 4. extras ---------------------------------------------------------------------------------------
def work(keys, **kw):
    rc, out, err = run(keys + ' TOOLS UP OK', **kw)
    return [l.split(' ', 1)[1] for l in err.splitlines() if l.startswith('WORK ')]
GCSE = cards(1, 4, [4, 3, -2000, 0, None, 1, 1])
W = {'compound FV': (GCSE, ['A=2251.01762', 'A=2251.02 (2 d.p.)']),
     'compound FV, PV typed without a minus': (cards(1, 4, [4, 3, 2000, 0, None, 1, 1]), ['A=2251.01762']),
     'compound PV': (cards(1, 2, [4, 3, None, 0, '2251.02', 1, 1]), ['P=2000.002115', 'P=2000.00 (2 d.p.)']),
     'compound rate': (cards(1, 1, [2, None, -1000, 0, 1210, 1, 1]), ['r=10']),
     'compound years': (cards(1, 0, [None, 10, -1000, 0, 1210, 1, 1]), ['n=2']),
     'depreciation by a percentage': (cards(1, 4, [3, -15, -8000, 0, None, 1, 1]), ['A=4913']),
     'compounded monthly': (cards(1, 4, [48, 3, -2000, 0, None, 12, 12]), ['k=12 times a year', 'A=2254.66 (2 d.p.)']),
     'a loan\'s payment': (cards(1, 3, [60, '7.5', 20000, None, 0, 12, 12]), ['PMT=-400.76 (2 d.p.)', 'Money paid out is negative.']),
     'simple interest': (cards(0, 0, [90, '4.25', 1500]), ['=15.71917808', '=15.72 (2 d.p.)']),
     'simple interest, total': (cards(0, 1, [90, '4.25', 1500]), ['Total=1515.72 (2 d.p.)']),
     'effective rate': (cards(4, 0, [12, None, '6.5']), ['EFF=6.6971852']),
     'cost': (cards(5, 0, [None, 45, 33]), ['Cost=30.15']), 'sell': (cards(5, 1, [30, None, 40]), ['Sell=50']),
     'margin': (cards(5, 2, [30, 45]), ['Margin=33.33333333']),
     'straight line': (cards(7, 0, [5, None, 12000, 2000, 1, 7]), ['Each year=2000', 'Year 1=1166.67 (2 d.p.)'])}
def flat(s): return s.replace(r'\x87', '-')
for n, (k, want) in W.items():
    got = [flat(x) for x in work(k)]
    check('Show Working: ' + n, all(w in got for w in want), (want, got))
def tools(keys, **kw): return last(run(keys + ' TOOLS', **kw)[2])
check('Show Working is in Tools', 'Show Working' in tools(GCSE), tools(GCSE))
check('... not with the + off', 'Show Working' not in tools(ask(1, 4, [4, 3, -2000, 0, None, 1, 1]), plus=False))
check('... not before an answer', 'Show Working' not in tools('EXP 2'))
check('... not once a value is changed', 'Show Working' not in tools(GCSE + ' 3 PGUP 5 EXE'))
check('... not once the Solve for is changed', 'Show Working' not in tools(GCSE + ' TOOLS 2 1'))
def shows(keys, *want, **kw):
    t = [flat(x) for x in last(run(keys, **kw)[2])]
    return all(any(w == x or w in x for x in t) for w in want), t
for n, (keys, want) in {
        'nine cards': ('EXP', ('Simple interest', 'Loan payments', 'Bonds', 'Interest on the start amount only')),
        'typing: in its row': ('EXP 2 2', ('Number of payments', 'Interest per year', 'Leave it')),
        'typing: UP, it is got': ('EXP 2 4 EXE 3 EXE 2 0 0 0 UP EXE UP', ('2000', 'you get')),
        'a date on one page': ('EXP 7 EXE 2 5 EXE 1 2 EXE', ('Day', 'Month', 'Year', 'Wed 25 Dec 2024')),
        '... taken': ('EXP 7 EXE 2 5 EXE 1 2 EXE EXE', ('Wed 25 Dec 2024', 'Second date')),
        '... that is none': ('EXP 7 EXE 3 0 EXE 2 EXE EXE', ('There is no such date',)),
        'a list by its number': ('EXP 3 DOWN 2 EXE', ('List2',)),
        '... of 27': ('EXP 3 DOWN 2 7 EXE', ('Out of Domain',)),
        '7 opens the seventh': ('EXP 7', ('First date', 'Mon 1 Jan 2024', '? Find this')),
        'DOWN goes a row down, EXE opens': ('EXP DOWN DOWN EXE', ('First date',)),
        'UP from the top: the bottom': ('EXP UP RIGHT EXE', ('Years it lasts',)),
        'the end amount is wanted at first': ('EXP 2 PGDOWN UP UP', ('End amount', '? Find this')),
        'the answer': (GCSE, ('2251.02', 'FV = 2251.01762', 'you get', '251.02', 'At 3% a year for 4 years', 'Working', 'Graph', 'Change')),
        'typed without a minus, the start amount is paid': ('EXP 2 4 EXE 3 EXE 2 0 0 0 EXE 0 EXE DOWN 1 EXE 1 EXE NEXTTAB', ('FV = 2251.01762',)),
        'LEFT: it is got': ('EXP 2 4 EXE 3 EXE 2 0 0 0 LEFT EXE 0 EXE DOWN 1 EXE 1 EXE PGUP DOWN DOWN LEFT NEXTTAB', ('FV = -2251.01762', 'you pay')),
        'VARIABLE: this row is wanted': (GCSE + ' 3 PGUP DOWN VARIABLE EXE', ('I% = 3', '3%')),
        'P/Y sets C/Y': ('EXP 2 PGDOWN UP 4 EXE', ('4 a year',)),
        'dates in words': (cards(6, 0, []) , ('Mon 1 Jan 2024', 'd2-d1 = 0')),
        'a loan': (cards(3, 0, [1, 12, 60, 7, 20000, 400, 0, 12, 12]), ('16488.77', 'After payment 12')),
        'a loan\'s interest': (cards(3, 3, [1, 12, 60, 7, 20000, 400, 0, 12, 12]), ('1288.77', 'you pay', 'From payment 1 to payment 12')),
        'the bars: the last year': (GCSE + ' 2', ('After 4 years: 2251.02', '2000', '251.02', '2185')),
        '... LEFT, the year before': (GCSE + ' 2 LEFT', ('After 3 years: 2185.45', '185.45')),
        '... the next tab, Casio\'s graph; BACK, the answer': (GCSE + ' 2 NEXTTAB BACK', ('FV = 2251.01762',)),
        '3 Change: the form': (GCSE + ' 3', ('Start amount', '2000')),
        'an error leaves the form': ('EXP 2 TOOLS 2 1 NEXTTAB', ('Fill in this row first:', 'Interest per year')),
        '... and goes': ('EXP 2 TOOLS 2 1 NEXTTAB BACK', ('Number of payments', '? Find this', '0 %'))}.items():
    ok, t = shows(keys, *want)
    check('cards: ' + n, ok, (want, t))
for n, a, b in (('0 is no card', 'EXP 0', 'EXP'), ('BACK from the form: the cards, on it', 'EXP 5 BACK', 'EXP DOWN RIGHT'), ('LEFT twice: as it was', GCSE + ' 3 PGUP DOWN DOWN LEFT LEFT', GCSE + ' 3 PGUP DOWN DOWN'),
                ('BACK leaves a number as it was', GCSE + ' 3 PGUP DOWN DOWN 7 BACK', GCSE + ' 3 PGUP DOWN DOWN')):
    check('cards: ' + n, run(a)[1] == run(b)[1])
check('cards: none with the + off', 'Simple interest' not in last(run('EXP', plus=False)[2]))
def by_hand(k, pv, pmt, i): return pv * (1 + i) ** k + sum(pmt * (1 + i) ** j for j in range(k))
ok, t = shows(cards(1, 4, [60, '4.5', -1000, -50, None, 12, 12]) + ' 2 LEFT LEFT', 'After 3 years: %.2f' % by_hand(36, 1000, 50, .045 / 12), '2800')
check('cards: the bars with payments, against the sum', ok, t)
LIST = '4 MINUS 1 0 0 EXE 4 0 EXE HOME '
IRR = LIST + ask(2, 1, [5])
ok, t = shows(LIST + cards(2, 1, [5]), 'IRR = -60')
check('IRR -60%: CG100+ finds it', ok, t)
check('... the OS gives up: Invalid Setting', 'Invalid Setting' in last(run(IRR, plus=False)[2]))
CATV = 'EXP OK DOWN DOWN CATALOG'; CATP = 'EXP 2'
check('CATALOG on a value: CG100+ opens it, the OS does nothing', run(CATP + ' CATALOG')[1] != run(CATP)[1]
      and run(CATV, plus=False)[1] == run('EXP OK DOWN DOWN', plus=False)[1])

#--- 5. search ---------------------------------------------------------------------------------------
L = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR',
         L='RPAR', M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
def typed(words):
    return ' DOT '.join(' '.join(L[c] for c in w) for w in words.upper().split())
SEARCH = 'HOME CATALOG '
ROW = {'Amortization': 'Loan Payments', 'Cost/Sell/Margin': 'Cost and Profit', 'Conversion': 'Convert Rates', 'Days Calculation': 'Days and Dates', 'Bond Calculation': 'Bonds'}
CARD = {'Compound Interest': 'Compound interest', 'Simple Interest': 'Simple interest', 'Cost/Sell/Margin': 'Cost and profit', 'Conversion': 'Convert rates',
        'Cash Flow': 'Cash flow', 'Days Calculation': 'Days and dates', 'Bond Calculation': 'Bonds'}
for w, name, title in (('compound interest', 'Compound Interest', 'Compound Interest'), ('loan', 'Amortization', None), ('mortgage', 'Compound Interest', 'Compound Interest'),
                ('depreciation', 'Depreciation', 'Depreciation'), ('simple interest', 'Simple Interest', 'Simple Interest'), ('profit', 'Cost/Sell/Margin', 'Cost/Sell/Margin'),
                ('apr', 'Conversion', 'Conversion'), ('irr', 'Cash Flow', 'Cash Flow'), ('calendar', 'Days Calculation', 'Days Calculation'),
                ('coupon', 'Bond Calculation', 'Bond Calculation'), ('financial', 'Financial', None)):
    t = last(run(SEARCH + typed(w))[2])
    check('search %s lists %s' % (w.upper(), name), any(x.split('  ')[0] == ROW.get(name, name) for x in t), t[:8])
    if title:
        t = last(run(SEARCH + typed(w) + ' EXE')[2])
        check('... EXE opens its Setup', CARD.get(title, title) in t and 'Answer' in t, t[:8])
t = last(run(SEARCH + typed('payment point') + ' EXE')[2])
check('... EXE opens Settings with the three rows', t[0] == 'Settings' and all(x in t for x in ('Payment Point', 'Number of Days/Year', 'Interest Paid')), t[:8])
a, b = run(SEARCH + typed('mortgage')), run(SEARCH + typed('mortgage') + ' EXE BACK')
check('BACK from there: the search again', a[1] == b[1], last(b[2])[:6])
t = last(run(SEARCH + typed('mortgage') + ' EXE HOME')[2])
check('HOME from there: HOME', a[1] != run(SEARCH + typed('mortgage') + ' EXE HOME')[1])
for w, row in (('payment point', 'Payment Point'), ('interest paid', 'Interest Paid'), ('number of days', 'Number of Days/Year')):
    t = last(run(SEARCH + typed(w if w != 'number of days' else 'financial days'))[2])
    check('search %s: the setting' % w.upper(), any(x.split('  ')[0] == row for x in t), t[:8])

rows = re.findall(r'^SETROW (\d+)\|([^|]*)\|([^|]*)\|(-?\d+)', run(SEARCH + 'COMMA', SIM_SETLIST='1')[2], re.M)
mine = [int(i) for i, l, w, r in rows if w == 'Financial Settings']
oth = [int(i) for i, l, w, r in rows if w not in ('Financial Settings', '3D Graph Settings') and 'LGBTQ+' not in (l, w[-6:])]     # (V110G3D, V200PRIDE: after these)
check('Settings search: its 3 rows after every other, in the 128 search holds', len(mine) == 3 and min(mine) > max(oth) and max(mine) < 128, (mine, max(oth)))
#--- 6. themes and Full Screen -------------------------------------------------------------------------
out = subprocess.run([SIM, '--palettes'], capture_output=True, text=True, env=dict(clean, SIM_APP='os')).stdout
NT = int(re.search(r'THEMES (\d+)', out).group(1))
AMT = ask(3, 0, [1, 12, 60, 7, 20000, -400, 0, 12, 12])
DEP = ask(7, 0, [5, 20, 12000, 2000, 1, 7])
BOND = 'EXP ' + 'DOWN ' * 8 + 'OK DOWN DOWN OK 6 EXE 1 EXE 2 0 2 4 EXE EXE OK 1 2 EXE 1 5 EXE 2 0 2 8 EXE EXE 1 0 0 EXE 3 EXE DOWN 4 EXE PGUP OK'
CASH = '4 MINUS 1 0 0 0 EXE 3 0 0 EXE 4 0 0 EXE 5 0 0 EXE HOME ' + ask(2, 0, [5])
SCR = {'list': 'EXP', 'name': 'EXP OK', 'solve for': 'EXP OK DOWN', 'answer': GCSE, 'typing': 'EXP OK DOWN DOWN 1 2', 'dates': 'EXP UP UP UP OK',
       'date': 'EXP UP UP UP OK DOWN DOWN OK', 'date typed': 'EXP UP UP UP OK DOWN DOWN OK 1', 'list no': 'EXP DOWN DOWN OK DOWN DOWN DOWN OK',
       'tools': GCSE + ' TOOLS', 'mode': 'EXP OK OK', 'colour': GCSE + ' TOOLS 3', 'settings': GCSE + ' SETTINGS', 'working': GCSE + ' TOOLS UP OK',
       'error': 'EXP DOWN OK DOWN OK', 'compound graph': GCSE + ' NEXTTAB', 'compound trace': GCSE + ' NEXTTAB TOOLS OK RIGHT', 'cash graph': CASH + ' NEXTTAB RIGHT',
       'amortization graph': AMT + ' NEXTTAB TOOLS OK RIGHT', 'table': DEP + ' NEXTTAB RIGHT DOWN', 'depreciation graph': DEP + ' NEXTTAB NEXTTAB TOOLS OK RIGHT',
       'bond': BOND, 'bond graph': BOND + ' NEXTTAB TOOLS OK RIGHT', 'memorandum': BOND + ' TOOLS 3', 'coupon': BOND + ' TOOLS 3 TOOLS OK'}
SCR = {n: k.replace(GCSE, ask(1, 4, [4, 3, -2000, 0, None, 1, 1])) for n, k in SCR.items() if n != 'working'}
SAVE = cards(1, 4, [60, '4.5', -1000, -50, None, 12, 12])
SCR.update({'+ cards': 'EXP DOWN RIGHT', '+ form': 'EXP 2 4 EXE', '+ wanted': 'EXP 2 UP UP UP', '+ typing': 'EXP 2 1 2', '+ loan': 'EXP 4 UP', '+ days': 'EXP 7', '+ bond': 'EXP 9', '+ list': 'EXP 3 DOWN',
            '+ date': 'EXP 7 EXE', '+ typing pay': 'EXP 2 DOWN DOWN 2 0', '+ list no': 'EXP 3 DOWN EXE', '+ answer': GCSE, '+ loan answer': cards(3, 3, [1, 12, 60, 7, 20000, 400, 0, 12, 12]),
            '+ depreciation': cards(7, 0, [5, 20, 12000, 2000, 1, 7]), '+ table': cards(7, 0, [5, 20, 12000, 2000, 1, 7]) + ' 2', '+ bars': SAVE + ' 2 LEFT', '+ graph': SAVE + ' 2 NEXTTAB',
            '+ tools': GCSE + ' TOOLS', '+ mode': GCSE + ' TOOLS 1', '+ working': GCSE + ' 1', '+ error': 'EXP 2 TOOLS 2 1 NEXTTAB', '+ settings': 'EXP 2 SETTINGS'})
def theme(a):
    t, n = a
    lg = scratch.DIR + '/v1fin_%d_%d_%s.log' % (os.getpid(), t, n.replace(' ', '_'))
    rc = run(SCR[n], n[0] == '+', SIM_THEME=str(t), SIM_THEMECHECK='1', SIM_THEMELOG=lg)[0]
    bad = open(lg).read().strip() if os.path.exists(lg) else ''
    if os.path.exists(lg): os.remove(lg)
    return t, n, rc, bad
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(theme, [(t, n) for t in range(1, NT) for n in SCR]))
for n in SCR:
    bad = [(t, rc, b[:160]) for t, m, rc, b in res if m == n and (rc or b)]
    check('themes: %s in all %d' % (n, NT - 1), not bad, bad)
for n in SCR:
    rc, out, err = run(SCR[n], n[0] == '+', SIM_FULL='1')
    im = Image.open(io.BytesIO(out)) if out else None
    check('Full Screen: %s' % n, rc == 0 and im and im.size == (396, 224), im and im.size)
#--- 7. cold -------------------------------------------------------------------------------------------
cold = re.search(r'\n  COLD (.*?) DEFLATE', open('../CMakeLists.txt').read(), re.S).group(1).split()
own = re.search(r'if\(NOT n MATCHES "\^\(([\w|]*)\)\$"\)\n *set_property\(SOURCE "\$\{f\}" APPEND PROPERTY COMPILE_OPTIONS -flto', open('../CMakeLists.txt').read())
body = open('../src/coldstr.c').read()
check('cold: the text is unpacked before main(), by files that keep their own',
      own and {'coldstr', 'inflate'} <= set(own.group(1).split('|')) and re.search(r'__attribute__\(\(constructor\)\)\n#endif\nint cold_unpack\(void\)', body), own and own.group(1))
tmp = tempfile.mkdtemp()
try:
    open(tmp + '/hook.c', 'w').write('''#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <string.h>
#define N __attribute__((no_instrument_function))
static int on = 1;
N void __cyg_profile_func_enter(void *f, void *c) {
    Dl_info i;
    if(!on || !dladdr(f, &i)) return;
    if(i.dli_sname && !strcmp(i.dli_sname, "cold_unpack")) { on = 0; fprintf(stderr, "COLD now\\n"); }
    else fprintf(stderr, "COLD %s %lx\\n", i.dli_sname ? i.dli_sname : "?", (long)((char *)f - (char *)i.dli_fbase));
}
N void __cyg_profile_func_exit(void *f, void *c) {}
''')
    def cc(f):
        return subprocess.run('gcc -w -O1 -DM2_HOST -DSIM_COST_ON -finstrument-functions -I../sim -I../src -include fxprintf.h -DSIM_WRAP_TEXT'.split()
                              + ['-c', '../src/' + f, '-o', '%s/%s.o' % (tmp, f[:-2])]).returncode
    with ThreadPoolExecutor(8) as ex: rcs = list(ex.map(cc, cold + ['popup.c', 'coldstr.c']))
    objs = [p for p in sorted(os.listdir('../sim/build/obj')) if p.endswith('.o') and p[:-2] + '.c' not in cold + ['popup.c', 'coldstr.c']]
    rc = subprocess.run(['gcc', '-w', '-rdynamic', '-Wl,--wrap=os_text', '-Wl,--wrap=m2_draw', '-Wl,--wrap=m2_draw_color', '-o', tmp + '/sim', tmp + '/hook.c']
                        + [tmp + '/' + f[:-2] + '.o' for f in cold + ['popup.c', 'coldstr.c']] + ['../sim/build/obj/' + o for o in objs]
                        + [f'../sim/build/{d}/{o}' for d in ('objpy', 'objpy129') for o in sorted(os.listdir('../sim/build/' + d))] + ['../sim/build/assets.o', '-lm', '-ldl']).returncode
    check('cold: %d files, the reporting build' % len(cold), len(cold) >= 4 and not any(rcs) and rc == 0, (rcs, rc))
    e = dict(clean, SIM_APP='os')
    early, starts = set(), 0
    for ks in ('', '1 1 PLUS 2 EXE', 'EXP OK DOWN DOWN 5 EXE', '4 OK 1 EXE', '9 OK DOWN', '7', '8 OK', 'SQRT OK 1', 'POW', '3', '2 1 EXE', '5', '6', 'XTT', 'FRAC'):
        st = tempfile.mkdtemp(dir=tmp)
        subprocess.run([SIM] + (ks + ' HOME PAUSE=6000').split(), capture_output=True, env=dict(e, SIM_STORE=st))
        err = subprocess.run([tmp + '/sim'], capture_output=True, env=dict(e, SIM_STORE=st)).stderr.decode('latin1')
        starts += 'COLD now' in err
        early |= set(re.findall(r'COLD (\S+) [0-9a-f]+', err.split('COLD now')[0]))
    check('cold: nothing in them runs before their text is unpacked', starts == 15 and not early, (starts, sorted(early)))
    err = subprocess.run([tmp + '/sim', '1', 'CATALOG'], capture_output=True, env=e).stderr.decode('latin1')
    check('cold: ... and the build does report (cold_unpack seen)', 'COLD now' in err)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print('v1fintest: passed %d of %d' % (passed, total))
