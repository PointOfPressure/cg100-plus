#!/usr/bin/env python3
"""V200KINBIG: whole numbers up to 2700 digits (src/bigint.c, Settings > Unlimited Integers), docs/reports/REPORT-v200kinbig.md.
    tests/v200kinbigtest.py [-v] [N] [seed]      N random lines (default 6000)
1. sums      random lines of + - x / ^ ! nCr nPr GCD LCM MOD MOD_Exp Rmdr Int/ Abs, worked out by Python's own whole numbers
             and fractions (sim --big: bigint.c as calc.c uses it)
2. long      numbers near the limit: 1000!, 2^8967, products, quotients and GCDs of 1000 digits and more; one digit past it
3. Ans       kept with every digit from line to line
4. words     what is not whole numbers is left to Casio's evaluator; AC ends a long one, and the next line is right
5. the prime factors: they multiply to the number, each is a prime
6. screens   key by key from HOME: the digits, "N digits", FORMAT and back, the page keys through all the rows, a long answer
             copied into the line, Ans after a start, the messages; nothing of it with the setting off or SIM_VANILLA=1
7. casio     GCD, LCM, Int, Frac, n! and nCr past Casio's limits: OS 02.20's own answers and words (cgemu, 23 Dec 2026)
Prints 'passed N of M'."""
import math, os, random, re, subprocess, sys, tempfile
from fractions import Fraction as F
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys, 'set_int_max_str_digits'): sys.set_int_max_str_digits(0)
SIM = os.environ.get('CG_SIM', '../sim/build/sim')
V = '-v' in sys.argv
nums = [int(a) for a in sys.argv[1:] if a.isdigit()]
N, SEED = (nums + [6000, 1])[0], (nums + [6000, 1][len(nums):])[1]
LIMIT = 10 ** 2700
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else str(why)[:300]))

ENV = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
def big(lines, **kw):
    r = subprocess.run([SIM, '--big'], input='\n'.join(lines) + '\n', capture_output=True, text=True, encoding='latin-1', env=dict(ENV, **kw))
    return [l.split(' | ')[0] for l in r.stdout.splitlines()]

#--- 1. random lines -----------------------------------------------------------------
class Bad(Exception): pass
def lit(r):
    k = r.random()
    return str(r.randint(0, 30) if k < .5 else r.randint(0, 10 ** r.randint(1, 12)) if k < .8 else r.randint(0, 10 ** r.randint(5, 40)))
def par(s, p, m): return s if p >= m else '(' + s + ')'
def gen(r, d):
    """(line, its value, how tightly it binds)"""
    if d <= 0 or r.random() < .2:
        s = lit(r)
        return s, F(int(s)), 9
    k = r.choice('+++---***//^!CPGLMRQAn(E')
    a, av, ap = gen(r, d - 1)
    if k == '^':
        n, neg = r.randint(0, 60 if d < 2 else 12), r.random() < .1
        if av == 0: raise Bad
        return '%s^(%s%d)' % (par(a, ap, 9), '~' if neg else '', n), av ** (-n if neg else n), 8
    if k == '!':
        n = r.randint(0, 200)
        return '%d!' % n, F(math.factorial(n)), 8
    if k in 'CP':
        n = r.randint(0, 400); m = r.randint(0, n)
        return '(%d`%s%d)' % (n, k, m), F(math.comb(n, m) if k == 'C' else math.perm(n, m)), 9
    if k == 'n': return '~' + par(a, ap, 9), -av, 3
    if k == 'A': return 'abs(' + a + ')', abs(av), 9
    b, bv, bp = gen(r, d - 1)
    if k in '+-': return par(a, ap, 1) + k + par(b, bp, 2), av + bv if k == '+' else av - bv, 1
    if k == '*': return par(a, ap, 2) + k + par(b, bp, 3), av * bv, 2
    if k == '(': return par(a, ap, 9) + '(' + b + ')', av * bv, 2
    if k == '/':
        if bv == 0: raise Bad
        return par(a, ap, 2) + k + par(b, bp, 3), av / bv, 2
    if av.denominator != 1 or bv.denominator != 1: raise Bad
    x, y = int(av), int(bv)
    if k == 'G': return 'GCD(%s,%s)' % (a, b), F(math.gcd(x, y)), 9
    if k == 'L': return 'LCM(%s,%s)' % (a, b), F(abs(x * y) // (math.gcd(x, y) or 1)), 9
    if y == 0: raise Bad
    if k == 'M': return 'MOD(%s,%s)' % (a, b), F(x % abs(y)), 9
    if k == 'R': return '(%s`R%s)' % (par(a, ap, 3), par(b, bp, 3)), F(x % abs(y)), 9
    if k == 'Q': return '(%s`Q%s)' % (par(a, ap, 3), par(b, bp, 3)), F(math.trunc(F(x, y))), 9
    e = r.randint(0, 10 ** r.randint(1, 30))
    return 'MOD_Exp(%s,%d,%s)' % (a, e, b), F(pow(x, e, abs(y))), 9
def sums():
    r, cs = random.Random(SEED), []
    while len(cs) < N:
        try: a, v, _ = gen(r, r.randint(1, 5))
        except Bad: continue
        if len(a) <= 240 and abs(v.numerator) < LIMIT and v.denominator < LIMIT: cs.append((a, v))
    out, long = big([a for a, v in cs]), 0
    check('sums: a line for each', len(out) == N, len(out))
    for (a, v), o in zip(cs, out):
        if o == 'LONG': long += 1; ok = True        # (a number on the way was: counted below)
        elif v.denominator == 1: ok = o == 'W %d' % v
        elif 1e-8 < abs(v) < 10 ** 99: ok = o[0] == 'F' and abs(F(float(o[2:])) - v) <= abs(v) / 10 ** 14
        else: ok = o == '-' or o[0] == 'F'
        check(a[:150], ok, 'want %s got %s' % (str(v)[:80], o[:80]))
    check('sums: "too long" is rare', long * 500 <= N, long)
sums()

#--- 2. long ones --------------------------------------------------------------------
f = math.factorial
r = random.Random(SEED + 1)
def rd(n): return r.randint(10 ** (n - 1), 10 ** n - 1)
long = [('1000!', f(1000)), ('2^(8967)', 2 ** 8967), ('10^(2699)', 10 ** 2699), ('10^(2700)-1', 10 ** 2700 - 1), ('10^(2700)', None), ('1100!', None), ('2^(8970)', None),
        ('1000!/999!', 1000), ('1000!-1000!', 0), ('(1000`C500)', math.comb(1000, 500)), ('(8000`C4000)', math.comb(8000, 4000)), ('(900`P850)', math.perm(900, 850)),
        ('GCD(1000!,3^(600))', math.gcd(f(1000), 3 ** 600)), ('LCM(900!,2^(1000))', math.lcm(f(900), 2 ** 1000)),
        ('MOD(1000!+7,10^(20))', 7), ('MOD_Exp(2,10^(300),10^(40)+1)', pow(2, 10 ** 300, 10 ** 40 + 1)), ('9^(9^(9))', None), ('~1000!', -f(1000)), ('3000000000!', None)]
for n in (300, 900, 1350):
    a, b = rd(n), rd(n)
    long += [('%d*%d' % (a, b), a * b), ('%d/%d' % (a * b, b), a), ('GCD(%d,%d)' % (a * 6, b * 6) if n < 1300 else 'GCD(%d,%d)' % (a, b), math.gcd(a * 6, b * 6) if n < 1300 else math.gcd(a, b)),
             ('%d-%d' % (a, b), a - b), ('(%d`Q%d)' % (a * b, rd(n)), None)]
    long[-1] = ('(%d`Q%d)' % (a * b, a + 1), a * b // (a + 1))
for (a, v), o in zip(long, big([a for a, v in long])):
    check('long: %s...' % a[:60], o == ('LONG' if v is None else 'W %d' % v), o[:100])
# Knuth D's rare corrections: divisors like 10^k and 10^k - 1
hard = [(10 ** a - s, 10 ** b - t) for a in range(20, 400, 27) for b in range(10, a, 31) for s in (0, 1) for t in (0, 1)]
for (a, b), o in zip(hard, big(['(%d`Q%d)' % h for h in hard])): check('divide: 10^.. by 10^..', o == 'W %d' % (a // b), (a, b))
for (a, b), o in zip(hard, big(['MOD(%d,%d)' % h for h in hard])): check('rest: 10^.. by 10^..', o == 'W %d' % (a % b), (a, b))

#--- 3. Ans --------------------------------------------------------------------------
ch, v = ['2^(200)'], [2 ** 200]
for i in range(300):
    k = r.randint(0, 5); n = rd(r.randint(1, 30))
    if v[-1] == 0 or abs(v[-1]) > 10 ** 2500: k = 5
    ch.append(['Ans*%d', 'Ans+%d', '%d-Ans', 'Ans*Ans+%d' if abs(v[-1]) < 10 ** 1000 else 'Ans-%d', 'Ans*%d/Ans', '%d'][k] % n)
    v.append([v[-1] * n, v[-1] + n, n - v[-1], v[-1] ** 2 + n if abs(v[-1]) < 10 ** 1000 else v[-1] - n, n, n][k])
for a, w, o in zip(ch, v, big(ch)): check('Ans: ' + a, o == 'W %d' % w, o[:80])
o = big(['1000!', '@sci', 'Ans/999!', '~123456789012345678', '@sci', '99999999999999', '@sci'])
check('Ans: 1000! over 999!', o[2] == 'W 1000', o[2][:50])
check('FORMAT: ten digits, rounded', o[1].startswith('4.023872601') and '1.23456789' in o[4] and re.match(r'1\D', o[6]), o)

#--- 4. what it leaves alone; AC ------------------------------------------------------
left = ['sqrt(2)', 'pi', 'sin(30)', '1..2', '2+', '', '1/0', '0^(0)', '(~3)!', '2.5!', '(3`C5)', '2^(1/2)', 'MOD(5,0)', '{1,2}', '5`>A', 'Ran#', 'GCD(1/2,3)', 'e^(2)', '2x+1=5', '5!6', 'abs(1,2)', 'GCD(4)', '((((', '2,3', 'i^(2)', '10^(~40)']
for a, o in zip(left, big(left)): check('left to the evaluator: ' + a, o == '-', o)
for n in range(1, 12):
    o = big(['1000!', '7*6'], SIM_STOPAT=str(n))
    check('AC at look %d' % n, (o[0] == 'STOP' or o[0] == 'W %d' % f(1000)) and o[1] == 'W 42', (o[0][:20], o[1][:20]))
check('AC: looked at while it works', big(['1000!'], SIM_STOPAT='1') == ['STOP'])

#--- 5. prime factors (FORMAT > Prime Factorization) -----------------------------------
def prime(n):
    if n < 2: return False
    for q in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % q == 0: return n == q
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for q in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(q, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True
def split(o):               # [(prime, power)], is the last one split
    return [tuple(int(v) for v in (x.split('^') + ['1'])[:2]) for x in o.rstrip('?').split('*')], not o.endswith('?')
pf = random.Random(7)
# (squares and products of primes just past the trial divisors, and near 2^63; primes; 100 digits and more)
NS = [2, 3, 4, 59999, 60013 ** 2, 60013 * 60017, 2 ** 61 - 1, 10 ** 18 - 1, 10 ** 18 - 11, 999999999989, 999999937 * 999999929, 999999937 ** 2, 2 ** 62 - 1, 2 ** 63 - 1, 2 ** 63 - 25, 2 ** 64,
     2147483647 ** 2, 3037000493 ** 2, 3037000493 * 2999999929, 60013 ** 3, 9 * 10 ** 18 - 1, 9 * 10 ** 18 + 1, 2 ** 67 - 1, 2 ** 89 - 1, 2 ** 200 - 1, 10 ** 17 + 3, 10 ** 30, f(100), f(450), f(1000), 3 ** 200 * 999999937, 10 ** 2699]
NS += [pf.randrange(2, 10 ** pf.randrange(2, 20)) for _ in range(300)]
whole = 0
for n, o in zip(NS, big(['@factor %d' % n for n in NS])):
    if not re.fullmatch(r'\d+(\^\d+)?(\*\d+(\^\d+)?)*\??', o): check('factors of %d' % n, False, o); continue
    fs, done = split(o)
    whole += done
    check('factors of %d: they multiply to it, rising' % n, math.prod(q ** k for q, k in fs) == n and [q for q, _ in fs] == sorted({q for q, _ in fs}), o)
    check('... each a prime, or it says so', all(prime(q) for q, _ in (fs if done else fs[:-1])) and (done or fs[-1][0] >= 2 ** 63), o)
check('... split to the end below 2^63', all(split(o)[1] for n, o in zip(NS, big(['@factor %d' % n for n in NS])) if n < 2 ** 63), whole)
check('no factors of 0, 1, -6, 2.5', big(['@factor 0', '@factor 1', '@factor ~6', '@factor 2.5', '@factor ']) == ['-'] * 5)
for n in (1, 2, 5, 20):
    o = big(['@factor %d' % (3037000493 ** 2), '7*6', '@factor 1000000014000000049'], SIM_STOPAT=str(n))
    check('factors: AC at look %d' % n, o[0] in ('STOP', '3037000493^2') and o[1] == 'W 42' and o[2] in ('STOP', '1000000007^2'), o)
check('factors: AC is looked at', big(['@factor %d' % (3037000493 ** 2)], SIM_STOPAT='1') == ['STOP'])

#--- 6. from HOME --------------------------------------------------------------------
ON = '1 SETTINGS' + ' DOWN' * 11 + ' OK BACK BACK AC '
FA = ' CATALOG 3 1 '
def run(keys, store=None, **kw):
    e = dict(ENV, SIM_APP='os', SIM_TEXTLOG='1', SIM_SLOW='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', **kw)
    if store: e['SIM_STORE'] = store
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
    t = p.stderr.decode('latin-1')
    return p.stdout, t[t.rfind('\nKEY ') + 1:] if '\nKEY ' in t else t
def shown(t, note):         # a row of the menu font
    return any(l.startswith('TEXT') and l.endswith(' ' + note) for l in t.splitlines())
def digits(t):              # the maths font's digit rows, top to bottom
    return [m.group(1) for m in re.finditer(r'^(?:MATH|FIELD) .*?([0-9]{4,})$', t, re.M)]
K = '1 0 0 0' + FA + 'EXE'
D = str(f(1000))
cases = {
    'digits': ON + K, 'decimal': ON + K + ' FORMAT', 'back': ON + K + ' FORMAT FORMAT', 'shiftexe': ON + '1 0 0 0' + FA + 'SHIFT EXE', 'divide': ON + K + ' DIV 9 9 9' + FA + 'EXE',
    'copy': ON + K + ' UP OK PLUS 1 EXE FORMAT', 'top': ON + K + ' UP' + ' PGUP' * 25, 'long': ON + '1 1 0 0' + FA + 'EXE', 'ln': ON + K + ' SHIFT EXP ALPHA FORMAT EXE',
    'gcd': ON + 'CATALOG 4 2 1 0 0 0' + FA + 'RIGHT 3 POW 5 0 0 EXE', 'fraction': ON + '2 0 0' + FA + 'DIV 1 9 8' + FA + 'DIV 7 EXE', 'off': '1 ' + K, 'small': ON + '1 PLUS 2 EXE', 'square': ON + '2 POW 6 4 EXE', 'squareoff': '1 2 POW 6 4 EXE',
    'copyoff': '1 ' * 256 + 'EXE', 'fit': '1 ' + '0 ' * 249 + '1 PLUS 2 EXE',
}
with ThreadPoolExecutor(8) as ex: R = dict(zip(cases, ex.map(run, cases.values())))
check('1000!: "2568 digits" under it', shown(R['digits'][1], '2568 digits'))
check('FORMAT and back: the same screen', R['back'][0] == R['digits'][0])
check('FORMAT: another, still "2568 digits"', R['decimal'][0] != R['digits'][0] and shown(R['decimal'][1], '2568 digits'))
check('SHIFT EXE: the decimal at once', R['shiftexe'][0] == R['decimal'][0])
PF = ' SHIFT FORMAT DOWN OK'
pk = {'1000!': ON + K + PF, 'stays': ON + K + PF + ' BACK', 'dec': ON + K + ' SHIFT FORMAT OK', '2^67-1': ON + '2 POW 6 7 RIGHT MINUS 1 EXE' + PF,
      '360': ON + '3 6 0 EXE SHIFT FORMAT UP OK', '360 small': '1 3 6 0 EXE SHIFT FORMAT UP OK', '10 digits': ON + '1 2 3 4 5 6 7 8 9 0 EXE SHIFT FORMAT UP OK',
      '10 digits, off': '1 1 2 3 4 5 6 7 8 9 0 EXE SHIFT FORMAT UP OK', '1.5': ON + '3 DIV 2 EXE SHIFT FORMAT UP OK'}
with ThreadPoolExecutor(8) as ex: P = dict(zip(pk, ex.map(run, pk.values())))
def title(t): return shown(t, 'Prime Factorization')
check('factors of 1000!: its first and last digits', title(P['1000!'][1]) and shown(P['1000!'][1], D[:8] + '...' + D[-8:] + '='), P['1000!'][1][-400:])
check('... BACK: the answer as it was', P['stays'][0] == R['digits'][0])
check('the same menu has the decimal', P['dec'][0] == R['decimal'][0])
check('factors of 2^67-1: split to the last', title(P['2^67-1'][1]) or shown(P['2^67-1'][1], 'Factors (last one not split)'), P['2^67-1'][1][-400:])
check('factors of 360, the setting on or off', title(P['360'][1]) and shown(P['360'][1], '360=') and P['360'][0] == P['360 small'][0], P['360'][1][-400:])
check('factors of 1234567890 with the setting', shown(P['10 digits'][1], '1234567890='), P['10 digits'][1][-400:])
check('... without it nothing opens, as on the OS', not shown(P['10 digits, off'][1], '1234567890='))
check('... nor for 1.5', not title(P['1.5'][1]))
check('1000! then Ans/999!: 1000', digits(R['divide'][1])[-1:] == ['1000'])
check('a copied answer + 1 is worked out whole', R['copy'][1].count('2568 digits') == 2, R['copy'][1][-300:])
check('past 2700 digits: says so', shown(R['long'][1], 'Math ERROR') and 'over 2700' in R['long'][1], R['long'][1][-300:])
check('ln(1000!): says why not', shown(R['ln'][1], 'Math ERROR') and 'Ans is 10^100 or more' in R['ln'][1], R['ln'][1][-300:])
check('GCD(1000!,3^500): all its digits', digits(R['gcd'][1])[-6:] == [(str(3 ** 498) + ' ')[-20 * k - 1:][:20] for k in range(6, 0, -1)], digits(R['gcd'][1]))
check('200!/198!/7: a decimal, no error', not shown(R['fraction'][1], 'Math ERROR'))
check('the setting off: Math ERROR, no reason', shown(R['off'][1], 'Math ERROR') and 'digits' not in R['off'][1])
check('a short answer: no digit count', 'digits' not in R['small'][1])
check('2^64: twenty digits, no digit count', 'digits' not in R['square'][1] and R['square'][0] != R['squareoff'][0])
check('a line past 255 characters: an error, not part of it', shown(R['copyoff'][1], 'Syntax ERROR') and 'The line is too long' in R['copyoff'][1], R['copyoff'][1][-300:])
check('one of 252: worked out', re.search(r'^MATH .* 3$', R['fit'][1], re.M), R['fit'][1][-300:])
# every row of it, read with the page keys: from the end to the start and back
pages = [run(ON + K + ' UP' + ' PGUP' * n) for n in range(0, 24)]
seen = {s for p in pages for s in digits(p[1])}
head = len(D) % 20 or 20
rows = [D[:head]] + [D[i:i + 20] for i in range(head, len(D), 20)]
check('page keys: every row of 1000! is shown', all(x in seen for x in rows if len(x) > 3), (len(rows), len(seen)))
bar = lambda p: p[0][15:15 + 384 * 3 * 23]
bad = [n for n, k in enumerate((' UP', ' UP UP', ' UP UP UP')) if bar(run(ON + K + k)) != bar(R['digits'])] + [n for n, p in enumerate(pages) if bar(p) != bar(R['digits'])]
check('the highlight stops at the status bar, on every page', not bad, bad)
back = run(ON + K + ' UP' + ' PGUP' * 24 + ' PGDOWN' * 24)
check('PGDOWN: back at its end', rows[-2] in digits(back[1]), digits(back[1]))
with tempfile.TemporaryDirectory() as d:
    a = run(ON + K + ' HOME IDLE', d)
    b = run('1', d); c = run('1 ALPHA FORMAT DIV 9 9 9' + FA + 'EXE', d)
    check('after a start: all the digits and their count', shown(b[1], '2568 digits') and rows[-2] in digits(b[1]), b[1][-300:])
    check('after a start: Ans has them too', 'Math ERROR' not in c[1] and digits(c[1])[-1:] == ['1000'], c[1][-300:])
with tempfile.TemporaryDirectory() as d:
    run(ON + K + ' FORMAT HOME IDLE', d)
    check('after a start: kept from its decimal form too', shown(run('1', d)[1], '2568 digits'))
    v = [run(k, SIM_VANILLA='1', SIM_RAD='1', SIM_LOWER='0') for k in ('1 ' + K, '1 2 POW 6 4 EXE')]
    check('+ off: Casio\'s screens', shown(v[0][1], 'Math ERROR') and 'digits' not in v[0][1] + v[1][1])
stop = run(ON + K, SIM_STOPAT='3')
check('AC: Break over the line, as typed', not shown(stop[1], '2568 digits') and 'ERROR' not in stop[1] and 'Break' in stop[1])

stop = [run(ON + K + ' DIV 9 9 9' + FA + 'EXE' + more, SIM_STOPAT='4:2') for more in ('', ' AC EXE')]
check('AC in the next line: Ans keeps all its digits', 'Break' in stop[0][1] and digits(stop[1][1])[-1:] == ['1000'], (stop[0][1][-200:], digits(stop[1][1])[-1:]))

#--- 7. OS 02.20's own words ----------------------------------------------------------
NUM, PROB = ' CATALOG 4 %d ', ' CATALOG 3 %d '
def d_(n): return ' '.join(str(n))
E50 = '1 0 POW 5 0 RIGHT '
os_ = [('GCD(10^10,3)', NUM % 2 + d_(10 ** 10) + ' RIGHT 3', 'Out of Domain'), ('GCD(9999999999,3)', NUM % 2 + d_(9999999999) + ' RIGHT 3', None), ('LCM(99999,100003)', NUM % 3 + d_(99999) + ' RIGHT ' + d_(100003), 'Out of Range'),
       ('GCD(3.5,2)', NUM % 2 + '3 DOT 5 RIGHT 2', 'Input value must be integer'), ('2C3', '2' + PROB % 3 + '3', 'Wrong argument size'), ('5.5C3', '5 DOT 5' + PROB % 3 + '3', 'Input value must be integer'),
       ('(-3)!', 'LPAR MINUS 3 RPAR' + PROB % 1, 'Out of Domain'), ('2.5!', '2 DOT 5' + PROB % 1, 'Input value must be integer'), ('71!', '7 1' + PROB % 1, 'Math ERROR'),
       ('GCD(71!,3)', NUM % 2 + '7 1' + PROB % 1 + 'RIGHT 3', 'Math ERROR'), ('GCD(1/0,3)', NUM % 2 + '1 DIV 0 RIGHT 3', 'Math ERROR'),
       ('Int(10^50)', NUM % 4 + E50, None), ('Frac(10^50)', NUM % 5 + E50, None)]
for name, k, want in os_:
    o = run('1 ' + k + ' EXE', SIM_VANILLA='1', SIM_RAD='1', SIM_LOWER='0')
    box = [l for l in o[1].splitlines() if l.startswith('TEXT 72 ')]
    check('+ off: %s: %s' % (name, want or 'an answer'), any(want in l for l in box) if want else not box, box)
ev = subprocess.run([SIM, '--eval'], input='Int(10^(50))\nFrac(10^(50))\nIntg(~10^(19))\n', capture_output=True, text=True, encoding='latin-1', env=ENV).stdout.splitlines()
check('Int(10^50) is 10^50, its fraction part 0', abs(float(ev[0].split('|')[1]) / 1e50 - 1) < 1e-12 and float(ev[1].split('|')[1]) == 0 and float(ev[2].split('|')[1]) == -1e19, ev)
o = run('1 ' + NUM % 3 + d_(966867161812) + ' RIGHT ' + d_(584550814147) + ' EXE')
check('LCM past 2^63 with the + on: 5.65x10^23, not a negative', 'ERROR' not in o[1] and re.search(r'5\.65182986', o[1]), o[1][-300:])
print('passed %d of %d' % (passed, total))
