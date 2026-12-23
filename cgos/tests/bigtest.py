#!/usr/bin/env python3
"""Unlimited Integers (bigint.c) against Python's own whole numbers and fractions.
   tests/bigtest.py [-v] [seed]          only part 5 needs the OS image
1. Random lines: + - x / ^ !, brackets, side-by-side products, GCD, LCM, MOD, MOD_Exp, Rmdr, Int/, nPr, nCr,
   Abs, Int, Intg, Frac and roots, with numbers of 1 to 300 digits, by Casio's priorities.
2. Ans and the memories carry every digit; a memory given another value does not keep the old one.
3. What must give up: decimals with no end, 1/0, roots that do not come out, over 2700 digits.
4. Prime factors: the product is the number and each factor is a prime.
5. In Calculate (SIM_MATHLOG; with the OS image, CG100_OS): the answer's digits, Ans and FORMAT; with the setting
   or the + off, Casio's answers.
Prints 'passed N of M'."""
import math, os, random, subprocess, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
if hasattr(sys, 'set_int_max_str_digits'): sys.set_int_max_str_digits(20000)
SIM = os.environ.get('BIG_SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
R = random.Random(int(next((a for a in sys.argv[1:] if a.isdigit()), 1)))
good = total = 0
def check(name, got, want):
    global good, total
    total += 1; good += got == want
    if VERB or got != want: print('ok  ' if got == want else 'FAIL', name[:150], '' if got == want else f'\n     got {str(got)[:200]}\n    want {str(want)[:200]}')

def sim(lines):
    r = subprocess.run([SIM, '--big'], input='\n'.join(lines) + '\n', capture_output=True, text=True, encoding='latin-1', timeout=600)
    return r.stdout.split('\n')[:len(lines)]

class Bad(Exception): pass
def big():
    k = R.choice([1, 1, 2, 3, 9, 10, 18, 19, 27, 40, 90, 300])
    v = R.randrange(10 ** (k - 1), 10 ** k)
    return R.choice([v, v, v, 10 ** k, 10 ** k - 1, 2 ** (3 * k)])
def whole(v):
    if v.denominator != 1: raise Bad
    return int(v)
def node(depth):
    """(text, value) of one bracketed or single value"""
    if depth == 0 or R.random() < .2:
        v = big()
        return str(v), F(v)
    k = R.randrange(16)
    a, x = expr(depth - 1)
    if k < 4: return f'({a})', x
    if k == 4: n = R.randrange(0, 60); return f'{n}!', F(math.factorial(n))
    if k == 5: return f'abs({a})', abs(x)
    if k == 6: return f'Int({a})', F(math.trunc(x))
    if k == 7: return f'Intg({a})', F(math.floor(x))
    if k == 8: return f'Frac({a})', x - math.trunc(x)
    if k == 9:
        n, e = R.randrange(1, 10 ** 9), R.randrange(1, 12)
        return (f'sqrt({n ** (2 * e)})', F(n ** e)) if R.random() < .5 else (f'root({e},({n}^{e})/(7^{e}))', F(n, 7))
    if k == 10:
        e = R.randrange(0, 9)
        if x.numerator.bit_length() > 900 or x.denominator.bit_length() > 900: raise Bad
        if x == 0 and e == 0: raise Bad
        return f'({a})^({e})', x ** e
    if k == 11: n = R.randrange(0, 400); r = R.randrange(0, n + 1); return f'({n}`C{r})', F(math.comb(n, r))
    if k == 12: n = R.randrange(0, 90); r = R.randrange(0, n + 1); return f'({n}`P{r})', F(math.perm(n, r))
    x, y, a, b = big(), big(), 0, 0
    if R.random() < .3: x = -x
    if R.random() < .3: g = big(); x *= g; y *= g
    sx = str(x).replace('-', '~')
    if k == 13: return f'GCD({sx},{y})', F(math.gcd(x, y))
    if k == 14: return f'LCM({sx},{y})', F(math.lcm(x, y))
    if R.random() < .5: return f'MOD({sx},{y})', F(x % y)
    e, m = big() % 10 ** 30, big() + 1
    return f'MOD_Exp({sx},{e},{m})', F(pow(x, e, m))
def expr(depth):
    def lvl9():
        t, v = node(depth)
        if R.random() < .12:                    # side by side: tighter than x and /
            b, w = expr(0)
            t, v = f'{t}({b})', v * w
        return t, v
    def term():
        t, v = lvl9()
        while R.random() < .5:
            b, w = lvl9()
            op = R.choice('**//RQ')
            if op == '*': v *= w
            elif w == 0: raise Bad
            elif op == '/': v = v / w
            else:
                x, y = whole(v), whole(w)
                v = F(x - abs(y) * (x // abs(y))) if op == 'R' else F(math.trunc(F(x, y)))
            t += (op if op in '*/' else '`' + op) + b
        return t, v
    t, v = term()
    if R.random() < .2: t, v = '~' + t, None
    if v is None:
        # the sign belongs to the first value only: worked out as 0 - ... when nothing but x and / follows
        if '`' in t or '(' in t[1:2]: raise Bad
        t = '0-' + t[1:]
        v = -val(t[2:])
    while R.random() < .45:
        b, w = term()
        op = R.choice('+-')
        t += op + b
        v = v + w if op == '+' else v - w
    return t, v
def val(t): raise Bad

lines, want = [], []
while len(lines) < 4000:
    try: t, v = expr(R.randrange(0, 4))
    except Bad: continue
    if len(str(v.numerator)) > 900 or len(str(v.denominator)) > 900 or len(t) > 4000: continue
    lines.append(t); want.append(v)
for t, v, g in zip(lines, want, sim(lines)):
    w = str(v.numerator) + ('' if v.denominator == 1 else f'/{v.denominator}')
    check(t, g.split(' ')[0], w)
    try: d, s = float(g.split(' ')[1]), g.split(' ')[2]
    except IndexError: continue
    l = len(str(abs(v.numerator))) - len(str(v.denominator))
    if abs(l) < 290:
        check('the double of ' + t, abs(d - float(v)) <= 1e-13 * abs(float(v)), True)
        if v: check('ten digits of ' + t, abs(F(s.replace('E', 'e')) / v - 1) <= F(51, 10 ** 11), True)

a, b = 3 ** 400 + 7, 7 ** 155
out = sim(['3^400+7', 'Ans*2', '7^155`>A', 'A^2-Ans', '3`>A', 'A+1', '1/3`>x', 'x*3^300', '2^200`>theta', 'thetaA', '5A', '2^100`>r', 'r/2^98',
           '1000!', 'Ans/999!', '2^8960', '2^8971', '3001!', '10^2699', '10^2700', '10^2699*10'])
for i, w in enumerate([a, 2 * a, b, b * b - b, 3, 4, '1/3', 3 ** 299, 2 ** 200, 3 * 2 ** 200, 15, 2 ** 100, 4,
                       math.factorial(1000), 1000, 2 ** 8960, 'LONG', 'LONG', 10 ** 2699, 'LONG', 'LONG']):
    check(f'Ans and memories, line {i + 1}', out[i].split(' ')[0], str(w))
NO = ['1/0', '5`R0', 'GCD(1/2,3)', 'sqrt(2)', 'sqrt(~4)', '0^0', 'pi*2', 'sin(1)', '2e', '3`C5', '(1/2)!', '(0-3)!', '2)', '3+', 'B`>Q1',
      'List 1', 'integ(x,0,1)', '2i', 'FCD(1,2,3,4)', '1,2', 'root(0,5)', '2^(1/2)', '[[1]]', 'Ran(', '']
for t, g in zip(NO, sim(NO)): check('gives up: ' + t, g, 'NONE')
YES = [('6/2(1+2)', '1'), ('~2^2', '-4'), ('2^(~2)', '1/4'), ('2^3^2', '512'), ('~17`Q3', '-5'), ('~17`R3', '1'), ('1.5*10^(30)', str(15 * 10 ** 29)),
       ('0.1+0.2-0.3', '0'), ('10^(20)+1-10^(20)', '1'), ('8^(2/3)', '4'), ('root(3,~8)', '-2'), ('mixed(2,1,3)*3^50', str(7 * 3 ** 49)),
       ('(5', '5'), ('3!!', '720'), ('2(3)(4)', '24'), ('100`C50', str(math.comb(100, 50))), ('(2^64', str(2 ** 64)), ('0!', '1')]
for (t, w), g in zip(YES, sim([y[0] for y in YES])): check(t, g.split(' ')[0], w)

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
N = [2, 3, 4, 59999, 60013 ** 2, 60013 * 60017, 2 ** 61 - 1, 10 ** 18 - 1, 10 ** 18 - 11, 999999999989, 999999937 * 999999929, 2 ** 64, 2 ** 89 - 1,
     math.factorial(100), 2 ** 200 - 1, 10 ** 30, math.factorial(450), 999999937 ** 2, 3 ** 200 * 999999937, (2 ** 31 - 1) ** 2, 10 ** 17 + 3, 2 ** 67 - 1]
N += [R.randrange(2, 10 ** R.randrange(2, 19)) for _ in range(300)]
for n, g in zip(N, sim([f'@factor {n}' for n in N])):
    rest = g.endswith('?')
    fs = [tuple(map(int, (q + '^1').split('^')[:2])) for q in g.rstrip('?').split('*')]
    check(f'the factors of {n}', math.prod(q ** k for q, k in fs) == n and [q for q, _ in fs] == sorted({q for q, _ in fs})
          and all(prime(q) for q, _ in fs[:-1]) and prime(fs[-1][0]) != rest and not (rest and n < 10 ** 18), True)
check('no factors of 1', sim(['@factor 1', '@factor 0', '@factor ~6']), ['NONE'] * 3)

def calc(keys, **env):
    """the last answer on the screen: its rows, joined"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_MATHLOG='1', **env)
    r = subprocess.run([SIM] + ('1 ' + keys).split(), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=e, timeout=60)
    rows = [l.split(' ', 3)[3] for l in r.stderr.decode('latin-1').split('\n') if l.startswith('MATH ')]
    while rows and not rows[-1].strip(): rows.pop()
    out = ''
    while rows and rows[-1].isdigit():
        out = rows.pop() + out
        if len(rows[-1:] and rows[-1]) != 20 and len(out) % 20: break
    return out
if os.path.exists(os.environ.get('CG100_OS', '')):
    P200 = '2 POW 2 0 0 EXE'
    FR = '1 DIV 3 POW 4 0 RIGHT EXE MUL 3 POW 4 1 RIGHT PLUS 1 0 POW 2 0 RIGHT EXE'
    for name, keys, w in [
            ('2^200', P200, str(2 ** 200)), ('Ans+1', P200 + ' PLUS 1 EXE', str(2 ** 200 + 1)),
            ('Ans+1 past 10^100', '2 POW 4 0 0 EXE PLUS 1 EXE', str(2 ** 400 + 1)),
            ('FORMAT twice', P200 + ' FORMAT FORMAT', str(2 ** 200)),
            ('10^20+1-10^20', '1 0 POW 2 0 RIGHT PLUS 1 MINUS 1 0 POW 2 0 EXE', '1'),
            ('1+1', '1 PLUS 1 EXE', '2'),
            # Ans and a memory are read as they were before the line (the evaluator has stored its answer by then)
            ('5, then Ans x 2', '5 EXE MUL 2 EXE', '10'), ('3, then Ans x Ans', '3 EXE MUL ALPHA FORMAT EXE', '9'),
            ('Ans x 2 + 1 after 2^200', P200 + ' MUL 2 PLUS 1 EXE', str(2 ** 201 + 1)),
            ('... and EXE again', P200 + ' MUL 2 PLUS 1 EXE EXE', str(2 ** 202 + 3)),
            ('Ans - 1 after 2^64', '2 POW 6 4 EXE MINUS 1 EXE', str(2 ** 64 - 1)),
            ('1/3^40, x 3^41 + 10^20', FR, str(10 ** 20 + 3)), ('... run again from there', FR + ' UP UP LEFT PLUS 0 EXE', str(10 ** 20 + 3))]:
        check('Calculate: ' + name, calc(keys, SIM_BIGINT='1'), w)
    check('Calculate: 2^200 with the setting off', calc(P200), '')
    check('Calculate: 2^200 with the + off', calc(P200, SIM_BIGINT='1', SIM_VANILLA='1'), '')
else: print('(part 5 not run: no OS image)')
print(f'passed {good} of {total}')
