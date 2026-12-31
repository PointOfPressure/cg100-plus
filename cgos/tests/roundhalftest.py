#!/usr/bin/env python3
"""EDXFIX9: a half goes up (away from 0) wherever a value is rounded for a reader: 11.25 is 11.3 and 2.675 is 2.68.
tests/roundhalftest.py
A table of halves, 2 to 5 s.f. and 1 to 5 d.p., both signs, through the add-in's own functions (cut from its source) against
decimal arithmetic; then keys from HOME.  Prints 'passed N of M'."""
import os, re, subprocess, sys, tempfile
from decimal import Decimal as D, ROUND_HALF_UP
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('COST_SIM', '../sim/build/sim')
SRC = os.environ.get('HALF_SRC', '../src')
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok: print('FAIL %s %s' % (name, str(why)[:400]))
def cut(f, head):
    s = open(os.path.join(SRC, f), encoding='latin-1').read()
    i = s.find('\n' + head)
    return s[i + 1:s.index('\n}\n', i) + 3] if i >= 0 else ''
C = '''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#define HALF_UP (1 + 1e-13)
static struct { int edx, sf3; } bd;     /* (AQA: the other boards' 3 s.f. leaves a whole number as it is) */
#define board() (&bd)
int xs_acc;
#define num xsi_num
#define P10 24
''' + cut('eval.c', 'static double p10(') + cut('eval.c', 'static int e10(') + cut('eval.c', 'void ev_num_text(') + cut('x_solve.c', 'void xsi_num(') + cut('x_solve.c', 'static bool acc_exact(') + cut('x_solve.c', 'void fmt_acc(') + \
(cut('cas.c', 'double c_sf(') or 'double c_sf(double v, int sf) { return v; }\n') + '''
#define S_X "x"
static char const *sci_n(double v, int n) { return "?"; }
static bool ge_exact(double v) { return false; }
''' + cut('sci_gcse_num.inc', 'static char const *g_num(') + cut('sci_gcse_geo.inc', 'static char const *gn(') + '''
int main(void)
{
    char k; int n; double v; char o[64];
    while(scanf(" %c %d %lf", &k, &n, &v) == 3) {
        if(k == 'a') xs_acc = n, fmt_acc(v, o, sizeof o);
        else if(k == 'x') xsi_num(v, n, o, sizeof o);
        else if(k == 'g') snprintf(o, sizeof o, "%s", gn(v));
        else if(k == 's') snprintf(o, sizeof o, "%s", g_num(v, true));
        else if(k == 'w') ev_num_text(v, n, '-', o, sizeof o);
        else snprintf(o, sizeof o, "%.17g", c_sf(v, n));
        puts(o);
    }
}
'''
def sf(d, n): return d.quantize(D(1).scaleb(d.adjusted() - n + 1), ROUND_HALF_UP)
def plain(d): return format(d, 'f')
ask, want = [], []
def add(k, n, v, w): ask.append('%s %d %s' % (k, n, v)); want.append((k, n, v, w))
ACC = {2: 9, 3: 1, 4: 2, 5: 3}
for n in (2, 3, 4, 5):
    lead = {2: range(10, 100), 3: range(100, 1000, 7), 4: range(1000, 10000, 83), 5: range(10000, 100000, 877)}[n]
    for m in list(lead) + [10 ** n - 1]:
        for e in range(-n - 1, 3):
            for s in (1, -1):
                v = D(s * (10 * m + 5)).scaleb(e - 1)               # n figures and a 5
                w = sf(v, n)
                if w.adjusted() > v.adjusted(): w = sf(w, n)       # 9.995: 10.0
                add('a', ACC[n], v, plain(w))
                for k in 'xwr': add(k, n, v, w)
for n in range(1, 6):
    for m in list(range(0, 400, 3)) + [999, 9999, 26754, 100449]:
        for s in (1, -1):
            v = D(s * (10 * m + 5)).scaleb(-n - 1)
            add('a', 3 + n, v, plain(v.quantize(D(1).scaleb(-n), ROUND_HALF_UP)))
for m in list(range(100000, 1000000, 7919)) + [999999]:              # GCSE: 6 figures, 1 decimal from 100000, a statistic's 2
    for s in (1, -1):
        for e in range(-5, 0):
            v = D(s * (10 * m + 5)).scaleb(e - 1)
            add('g', 6, v, sf(v, 6))
        v = D(s * (10 * m + 5))
        add('g', 0, v.scaleb(-2), v.scaleb(-2).quantize(D('0.1'), ROUND_HALF_UP)) if abs(v) >= 10 ** 7 else 0
        add('s', 0, v.scaleb(-3), v.scaleb(-3).quantize(D('0.01'), ROUND_HALF_UP))
with tempfile.TemporaryDirectory() as t:
    open(t + '/h.c', 'w', encoding='latin-1').write(C)
    r = subprocess.run(['gcc', '-w', '-O1', '-o', t + '/h', t + '/h.c', '-lm'], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[:2000])
    got = subprocess.run([t + '/h'], input='\n'.join(ask).encode(), capture_output=True).stdout.decode('latin-1').replace('\x87', '-').split('\n')
for (k, n, v, w), g in zip(want, got):
    if k == 'a': ok = g == w or n > 3 and n != 9 and D(w) == 0
    else: ok = abs(D(g) - w) <= abs(w) * D('1e-14')
    check('%s %d of %s' % (k, n, v), ok, 'gives %s, not %s' % (g, w))

#--- From HOME (by hand: T=30x3/8=11.25, whatever the friction; 8+3.25 and -8-3.25)
def screen(ks, board, **env):
    e = dict(os.environ, SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_BOARD=str(board), **env)
    for k in ('SIM_VANILLA', 'SIM_STORE', 'SIM_RAD', 'SIM_LOWER', 'SIM_THEME', 'SIM_FULL', 'SIM_ONBOARD'): e.pop(k, None)
    return subprocess.run([SIM] + ks.split(), capture_output=True, timeout=300, env=e).stderr.decode('latin-1').split('KEY ')[-1].replace('\\x87', '-').replace('\x87', '-')
TOW = 'HOME CATALOG 4 1 RPAR RPAR SQUARE MINUS EXE OK DOWN DOWN OK DOWN 5 EXE 3 EXE DOWN DOWN 0 DOT 1 EXE 3 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE'
r = screen(TOW, 1, SIM_ROWS='1')
check('tow bar with friction, T=11.25', re.search(r'TEXT \d+ \d+ 11.3\b', r), re.findall(r'(?:TEXT|MATH) .*', r))
for ks, a in (('HOME CATALOG 5 1 SQUARE MUL DIV COS 9 8 EXE MUL COS 8 SQUARE DOT 9 6 EXE EXE EXE 8 EXE 3 DOT 2 5 EXE 3 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN NEXTTAB', ('Greatest 11.3', 'Least 4.75')), ('HOME CATALOG 5 1 SQUARE MUL DIV COS 9 8 EXE MUL COS 8 SQUARE DOT 9 6 EXE EXE EXE MINUS 8 EXE 3 DOT 2 5 EXE 3 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN NEXTTAB', ('Greatest -4.75', 'Least -11.3'))):
    r = screen(ks, 1)
    check('8+3.25, -8-3.25: ' + a[0], all(x in r for x in a), re.findall(r'(?:TEXT|MATH) .*', r))
print('passed %d of %d' % (passed, total))
