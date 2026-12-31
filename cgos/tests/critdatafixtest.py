#!/usr/bin/env python3
"""critdatafix: what the critic of Statistics, Distribution, the tests, Financial and Recursion found on 25 Dec 2026, each as the keys a
   person presses from HOME, and what the last screens must (and must not) say. The numbers are worked out again by themselves in
   by_hand(): exact fractions, no code of CG100+'s.

    tests/critdatafixtest.py [-v] [name...]     --png DIR: each job's last frame

   Keys and the way a job is played: critcalcfixtest.py."""
import re, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F
from math import comb, erf, exp, log, sqrt
import critcalcfixtest as C
from critcalcfixtest import check, flat, play

S = lambda w: '{SHIFT CATALOG}"%s"' % w
WORK3 = '{EXP}_{OK}_>>>>_3;5;-1000;0;_1;1;{PGUP}{OK}'          # (Financial > Compound Interest, Solve for FV)
SUM = '7{TOOLS}2'
def rec(a, b, u): return '7%s{CATALOG}12%s;%s;${TOOLS}{UP}{OK}' % (a, '+%s' % b if b else '', u)
LISTS = '4' + ';'.join('111222333') + ';>' + ''.join(v + ';' for v in '10 12 11 15 17 16 20 22 21'.split()) + '$'
TWO = '4' + ';'.join('11112222') + ';>' + ';'.join('11221122') + ';>' + ''.join(v + ';' for v in '10 12 14 15 17 16 30 32'.split()) + '$'
ANOVA = '{OK}3_{OK}5'
BIN = S('hypothesis') + ';'
SBIN = S('binomial test') + ';'
GOF = '418;22;20;>20;20;20;{HOME}' + S('goodness of fit') + ';___2;$'
DESC = '{TOOLS}{OK}'
MATHS = {}
NO1 = 'No evidence for'
# (name, keys, DOWNs, what must be there, what must not)
JOBS = [
    # 1. half a penny goes up, everywhere
    ('1 the answer, in words', WORK3 + '{TOOLS}5', 0, ['1157.63', 'FV|=|1157.625', '157.63'], ['1157.62|']),
    ('1 its Working', WORK3 + '{TOOLS}4', 9, ['1157.63'], ['1157.62|']),
    ('1 year by year', WORK3 + '{TOOLS}6', 0, ['After 3 years: 1157.63', '157.63'], []),
    ('1 simple interest', '{EXP}{OK}__73;5;12.5;{PGUP}{OK}{TOOLS}5', 0, ['0.13', '0.125'], ['0.12|']),
    ('1 its Working', '{EXP}{OK}__73;5;12.5;{PGUP}{OK}{TOOLS}4', 9, ['0.13'], ['0.12|']),
    ('1 not a half: as it was', '{EXP}_{OK}_>>>>_4;3;-2000;0;_1;1;{PGUP}{OK}{TOOLS}5', 0, ['2251.02', '251.02'], []),
    # 2. Series Sum, with x
    ('2 x²', SUM + 'x²;1;10;$', 0, ['385'], ['x³']),
    ('2 3x+1', SUM + '3x+1;1;20;$', 0, ['650'], []),
    ('2 1/x: no standard result in it', SUM + '1/x;1;5;$', 8, ['137'], ['Standard results']),
    ('2 a number alone', SUM + '5;1;5;$', 0, ['25'], []),
    ('2 two letters', SUM + "'Rx;1;20;$", 0, ['not r and x'], ['210x']),
    # 3. the limit of a slow sequence
    ('3 0.999u+1 from 0', rec('0.999', '1', '0'), 0, ['1000', 'onverge'], ['Divergent', 'diverge']),
    ('3 0.999u+2 from 500', rec('0.999', '2', '500'), 0, ['2000', 'onverge'], ['Divergent', 'diverge']),
    ('3 0.999u from 100', rec('0.999', '', '100'), 0, ['onverge'], ['Divergent', 'diverge']),
    ('3 0.999u+1 from 2000', rec('0.999', '1', '2000'), 0, ['1000', 'onverge'], ['Divergent', 'diverge']),
    ('3 0.98u+1', rec('0.98', '1', '0'), 0, ['50', 'onverge'], ['Divergent', 'diverge']),
    ('3 0.99u+1', rec('0.99', '1', '0'), 0, ['100', 'onverge'], ['Divergent', 'diverge']),
    ('3 2u+1', rec('2', '1', '1'), 0, ['iverge'], ['Convergent', 'converge']),
    ('3 u+3', rec('1', '3', '0'), 0, ['iverge'], ['Convergent', 'converge']),
    ('3 1.001u', rec('1.001', '', '1'), 0, ['iverge'], ['Convergent', 'converge']),
    ('3 -1.5u', rec('-1.5', '', '1'), 0, ['iverge'], ['Convergent', 'converge']),
    # 4. no distribution
    ('4 a probability under 0', '3________;1;-0.5;2;1.5;$', 0, ['A probability is from 0 to 1'], ['E(X)']),
    ('4 a total that is not 1', '3________;1;0.5;2;0.6;$', 0, ['Not a distribution: P adds to 1.1'], []),
    ('4 a total of 1', '3________;1;0.5;2;0.5;$', 0, ['E(X)=(3)÷(2)'], ['Not a']),
    ('4 an area that is not 1', '3_________;x;0;1;$', 0, ['Not a pdf: its area is 0.5, not 1'], []),
    # 5. Input Descriptions, each form its own rows
    ('5 1-Variable', '47;8;$' + DESC, 0, ['1Var XList: the list with the values'], []),
    ('5 the rest, by DOWN', '47;8;$' + DESC, 4, ['1Var Freq: 1, or the list that says'], []),
    ('5 1-Sample Z', '47;8;${OK}3' + DESC, 24, ['the mean before, in', "the population's standard", 'List: the list with the sample', 'Level: the significance level'], []),
    ('5 Binomial Test', SBIN + DESC, 16, ['p: the proportion before', 'x: how many in the sample have it', '0.05 for 5%'], []),
    ('5 Distribution, as before', '3_;' + DESC, 0, ['OK'], []),
    # 6. ANOVA to its end
    ('6 the table first', LISTS + ANOVA + '$', 0, ['75', 'DOWN: conclusion'], []),
    ('6 the conclusion', LISTS + ANOVA + '$', 14, ['means all equal', 'not all are equal', 'p=5.6896', '<0.05', 'Reject H', 'at the 5% level to', 'means are not all'], ['Do not reject']),
    ('6 UP: the table again', LISTS + ANOVA + '$___|||', 0, ['75', 'DOWN: conclusion'], []),
    ('6 two factors', TWO + ANOVA + '_{OK}2{TOOLS}{OK}', 24, ['Factor B: the list', 'Dependnt: the list with the values'], []),
    ('6 two factors, the conclusion', TWO + ANOVA + '_{OK}2___{OK}3;$', 45, ['Factor A:', 'Factor B:', 'A and B together:', 'an interaction', 'A and B interact'], []),
    # 7. a level of 0.5%
    ('7 0.5%', BIN + '20;0.3;_0.5;1;$', 0, ['P(X≤1)=0.0076373', 'Do not reject'], []),
    ('7 5%', BIN + '20;0.3;_5;1;$', 0, ['Reject H0'], ['Do not', 'is 5%']),
    ('7 0.05: what it is taken for is said', BIN + '20;0.3;_0.05;1;$', 0, ['Level 0.05 is 5%', 'Reject H0'], ['Do not']),
    # 9. on to the empty row
    ('9 Convert Rates', '{EXP}____{OK}__12;_5;{PGUP}{OK}', 0, ['Advertised rate', '5.1161897'], ['EFF | = | 0 ']),
    ('9 Cost and Profit', '{EXP}_____{OK}___10;20;{PGUP}{OK}', 0, ['Cst | = | 8'], []),
    ('9 a loan without its payment', '{EXP}___{OK}__1;12;240;6;100000;{PGUP}{OK}', 0, ['Fill in this row first:', 'Regular payment'], ['106167']),
    ('9 0 typed is 0', '{EXP}___{OK}__1;12;240;6;100000;{PGUP}{OK}{BACK}{PGUP}{OK}{TOOLS}4', 0, ['106167.78'], ['Fill in']),
    ('9 a payment of 0 is never asked for', '{EXP}_{OK}_>>>>_|{OK}', 0, ['Fill in this row first:', 'Number of payments'], []),
    # 11. day, month, year
    ('11 a date in words, the day first', '{EXP}______{OK}___{OK}12;25;2024;;{PGUP}{OK}{TOOLS}4', 0, ['Wed 25 Dec 2024', 'Second date'], []),
    ('11 no such date', '{EXP}______{OK}__{OK}2;30;2024;;', 0, ['Invalid Setting'], []),
    # 12, 13, 16. Statistics' own tests
    ('12 not enough evidence', '45;6;7;$' + '{OK}3____6;1;$', 14, ['Insufficient evidence', 'at the 5% level to'], [NO1]),
    ('12 chi squared: a sentence too', GOF, 9, ['p=0.81873075>0.05', 'Do not reject', 'Insufficient evidence', 'at the 5% level to', 'suggest'], [NO1]),
    ('12 enough', '45;6;7;$' + '{OK}3____0;1;$', 14, ['Sufficient evidence', 'at the 5% level to'], ['Evidence for H1']),
    ('13 Level 5', SBIN + '_0.3;1;20;5;$', 0, ['Level: under 1, 0.05 for 5%'], ['Argument']),
    ('13 x over n', SBIN + '_0.3;25;20;0.05;$', 0, ['x: a whole number from 0 to n'], ['Argument']),
    ('13 p over 1', SBIN + '_3;2;20;0.05;$', 0, ['p: from 0 to 1'], ['Argument']),
    ('13 n not whole', SBIN + '_0.3;2;20.5;0.05;$', 0, ['n: a whole number, 1 to 2000'], ['Argument']),
    ('13 its row is lit after', SBIN + '_0.3;1;20;5;$;0.05;$', 0, ['P(X≤1)'], ['ERROR']),
    ('16 one form for small numbers', SBIN + '_0.3;1;20;0.05;$', 0, ['P(X≤1)=7.6373'], ['E-', '0.0076']),
    # 14. the sum sign
    ('14 the sum sign is there', '3________;1;0.5;2;0.5;$', 4, ['\xe5\x51'], ['\xe5\x9b']),
    # 15. H0 and H1 in line
    ('15 H1 under H0', BIN + '20;0.3;_5;1;$', 0, ['(a) H0: p=0.3', 'H1: p<0.3'], ['(a) H1']),
]
# 8. what the search lists first, with A-level Maths alone: the row, and the first place it may have
SEARCH = [('anova', 'ANOVA', 2), ('z score', '1-Sample Z Test', 3), ('p value', '1-Sample Z Test', 5), ('confidence interval', '1-Sample Z Interval', 3),
    ('goodness of fit', '² Goodness of Fit', 1), ('chi squared', '² Goodness of Fit', 1), ('loan payments', 'Loan Payments', 1), ('convert rates', 'Convert Rates', 1)]
FORM_FIRST = ['critical region', 'expected value', 'inverse normal']

def by_hand():
    """the numbers above, from the definitions"""
    pence = lambda v: Decimal(v.numerator) / Decimal(v.denominator)
    up = lambda v: str(pence(v).quantize(Decimal('0.01'), ROUND_HALF_UP))
    check('1000 at 5% for 3 years', 1000 * F(21, 20) ** 3 == F('1157.625') and up(1000 * F(21, 20) ** 3) == '1157.63')
    check('12.50 at 5% for 73 days', up(F('12.5') * F(5, 100) * F(73, 365)) == '0.13')
    check('sums', sum(r * r for r in range(1, 11)) == 385 and sum(3 * r + 1 for r in range(1, 21)) == 650 and sum(F(1, r) for r in range(1, 6)) == F(137, 60))
    for a, b, l in (('0.999', 1, 1000), ('0.999', 2, 2000), ('0.98', 1, 50), ('0.99', 1, 100)): check('limit of %su+%d' % (a, b), b / (1 - F(a)) == l)
    p = float(sum(comb(20, i) * F(3, 10) ** i * F(7, 10) ** (20 - i) for i in range(2)))
    check('P(X<=1), B(20, 0.3)', abs(p - 0.0076373) < 5e-8 and 0.005 < p < 0.05)
    g = [(10, 12, 11), (15, 17, 16), (20, 22, 21)]
    m = [F(sum(x), 3) for x in g]; M = sum(m) / 3
    f = (3 * sum((x - M) ** 2 for x in m) / 2) / (sum((v - m[i]) ** 2 for i in range(3) for v in g[i]) / F(6))
    # F with 2 and d degrees of freedom: P(F > f) = (1 + 2f/d)^(-d/2)
    check('ANOVA: F = 75, p', f == 75 and abs((1 + 2 * 75 / 6) ** -3 - 5.6896e-5) < 5e-10)
    check('the loan with no payment', up(100000 * (1 + F(6, 1200)) ** 12) == '106167.78')
    check('mean 6 of 5, 6, 7: z = 0', 2 * (1 - (1 + erf(0)) / 2) > 0.05)
    check('... against 0: z = 6 root 3', 2 * (1 - (1 + erf(6 * sqrt(3) / sqrt(2))) / 2) < 0.05)
    check('18, 22, 20 against 20: 0.4, under 5.991 (-2 ln 0.05)', F(4 + 4, 20) == F('0.4') and F('0.4') < -2 * log(0.05) < 6 and abs(exp(-0.2) - 0.81873075) < 1e-8)
    check('cost of 20% margin on 10', 10 * (1 - F(20, 100)) == 8)

if __name__ == '__main__':
    jobs = [j for j in JOBS if not C.ONLY or any(j[0].startswith(o) for o in C.ONLY)]
    with ThreadPoolExecutor(max(2, (C.os.cpu_count() or 4) // 3)) as ex:
        got = list(ex.map(lambda j: play(j[1], j[2]), jobs))
        sg = list(ex.map(lambda w: play(S(w)), [s[0] for s in SEARCH] + FORM_FIRST)) if not C.ONLY else []
    for i, ((name, k, d, yes, no), (rc, text, raw, ppm)) in enumerate(zip(jobs, got)):
        f = flat(text)
        bad = [y for y in yes if flat(y) not in f] + ['not: ' + n for n in no if (flat(n) if n[-1] != '|' else n) in (f if n[-1] != '|' else re.sub(' ', '', text) + '|')]
        check(name, rc == 0 and not bad, '%s in %s' % (bad, text[:900]) if bad else '')
        if C.PNG: open('%s/%02d-%s.ppm' % (C.PNG, i, re.sub(r'\W+', '-', name)), 'wb').write(ppm)
    if not C.ONLY:
        by_hand()
        for (w, row, at), (rc, text, _, _) in zip(SEARCH, sg):
            t = [x.strip() for x in text.split(' | ')]
            print(w, t[:9]) if C.VERB else None
            check('8 ' + w, any(row in x for x in t[1:at + 2]), t[:9])
        for w, (rc, text, _, _) in zip(FORM_FIRST, sg[len(SEARCH):]):
            t = [x.strip() for x in text.split(' | ')]
            print(w, t[:9]) if C.VERB else None
            check('8 %s: no typed command first' % w, len(t) > 2 and not re.match(r'[a-z]\w*\(', t[1]), t[:9])     # (Casio's own InvNormCD() is said in full in the large panel)
        # + off: Casio's own
        for name, k, yes, no in [('ANOVA is its table alone', LISTS + ANOVA + '$_____', ['75'], ['conclusion', 'Reject']),
                                 ('Input Descriptions as it was', '47;8;$' + DESC, [], ['the list with the values']),
                                 ('a date: Casio\'s dialog', '{EXP}______{OK}__{OK}', ['Month', 'Day'], ['First date'])]:
            rc, text, _, _ = play(k, vanilla=True)
            f = flat(text)
            check('+ off: ' + name, rc == 0 and all(flat(y) in f for y in yes) and not any(flat(n) in f for n in no), text)
    print('passed %d of %d' % (C.good, C.total))
    sys.exit(C.good != C.total)
