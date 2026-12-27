#!/usr/bin/env python3
"""A-level Biology at Edexcel and OCR A: the cases with board= in sci_bio_cases.py, worked out again without CG100+.
Each answer comes from the definition here (SciPy for t, chi-squared and their critical values, every order of the ranks counted for Spearman's) and
must round to the figures the case has. Then the stored table of Spearman's critical values in src/sci_bio.c: against the count for n = 4 to 18 and the
series of AS 89 (Best and Roberts 1975) from 19 to 60, and that series against the count where both can be had. Needs numpy and scipy.
    tests/v210bio_check.py [-v]      prints 'passed N of M'"""
import functools, math, os, re, sys
import numpy as np
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sci_bio_cases as B

# what a unit is in: mm, mm2, cm3, g, s, kPa, J, g dm-3, N
U = {'': 1, 'm': 1e3, 'cm': 10, 'mm': 1, '\xb5m': 1e-3, 'nm': 1e-6, 'mm2': 1, 'cm2': 100, '\xb5m2': 1e-6, 'mm3': 1e-3, 'cm3': 1, 'dm3': 1e3, 'mg': 1e-3, 'g': 1, 'kg': 1e3, '\xb5g': 1e-6,
     'tonnes': 1e6, 's': 1, 'min': 60, 'h': 3600, 'days': 86400, 'weeks': 604800, 'years': 31536000, 'h-1': 1 / 3600, 'min-1': 1 / 60, 'day-1': 1 / 86400, 'week-1': 1 / 604800, 'year-1': 1 / 31536000,
     'kPa': 1, 'MPa': 1e3, 'N m-2': 1e-3, 'N mm-2': 1e3, 'J': 1, 'kJ': 1e3, 'MJ': 1e6, 'g dm-3': 1, 'mg dm-3': 1e-3, 'ppm': 1e-3, 'mg cm-3': 1, '\xb5g cm-3': 1e-3, 'N': 1, 'kg m-2': 1, ': 1': 1,
     'cm3 min-1': 1 / 60, 'dm3 min-1': 1e3 / 60, '%': 0.01, '(0 to 1)': 1, 'per cm3': 1, 'CFU cm-3': 1, 'PFU cm-3': 1, 'per mm3': 1e3, 'per dm3': 1e-3, 'mol dm-3': 1, 'N kg-1': 1, '\xb0C': 1}
FULL = {'Time', 'Waist', 'Frequency', 'Percentage', 'Body mass', 'Height'}       # names that others begin with
def expr(s): return float(eval(s.replace('^', '**'), {'__builtins__': {}}))
class Case:
    """a case's rows: c('name of the row', its unit when the case has none) is the number in the units above, None: not given"""
    def __init__(self, vals, more, board):
        self.v = [tuple(x.strip().split('=', 1)) for x in vals.split(';') if x.strip()]
        self.t, self.board, self.edx = more.get('table') or [], board, board == 'Edexcel'
    def text(self, name, no=None):
        for k, v in self.v:
            if k == name or name.startswith(k) and k not in FULL: return v
        return no
    def __call__(self, name, unit=''):
        v = self.text(name)
        if not v or v[0] == '?': return None        # ('? g': the unknown, in grams)
        n, _, u = v.partition(' ')
        return expr(n) * U[u or unit]
    def col(self, i): return [expr(r[i]) for r in self.t if len(r) > i and r[i] != '']
    def level(self, name='Significance level'):         # both boards' forms start at 0.05
        v = self.text(name, '0.05' if self.edx else '5 %')
        return float(v.split()[0]) / 100 if '%' in v else float(v)
def solve(f, *v):
    """v[0] = f(v[1], v[2] ...): the one that is None, by halving on a log scale; the others as they are"""
    v = list(v)
    if v[0] is None and None not in v[1:]: v[0] = f(*v[1:])
    elif v.count(None) == 1:
        i = v.index(None)
        def g(x):
            try: return f(*[x if k == i else y for k, y in enumerate(v)][1:])
            except OverflowError: return math.inf
        lo, hi = 1e-15, 1e15
        up = g(2) > g(1)
        for _ in range(400):
            m = math.sqrt(lo * hi)
            if (g(m) > v[0]) == up: hi = m
            else: lo = m
        v[i] = math.sqrt(lo * hi)
    return v

CALC = {}
def form(*names): return lambda f: [CALC.__setitem__(n, f) for n in names] and f
def relation(names, units, f): return lambda c: dict(zip(names, solve(f, *(c(n, u) for n, u in zip(names, units)))))
over = lambda a, b: a / b
form('Rf Value')(relation(('Rf', 'Moved by solute', 'Moved by solvent'), ('', 'cm', 'cm'), over))
form('Respiratory Quotient')(relation(('RQ', 'CO2 produced', 'O2 consumed'), ('',) * 3, over))
form('Lincoln Index')(relation(('Population size', 'First sample, S1', 'Second sample, S2', 'Marked in it, R'), ('',) * 4, lambda a, b, r: a * b / r))
form('Heterozygosity Index')(relation(('Heterozygosity index', 'Heterozygotes', 'Individuals in all'), ('',) * 3, over))
form('Genetic Diversity')(relation(('Genetic diversity', 'Polymorphic gene loci', 'All gene loci'), ('',) * 3, over))

@form('Temperature, Q10')
def q10(c):
    r, R, t, T, Q = c('Rate at the lower T'), c('Rate at the higher T'), c('Lower temperature'), c('Higher temperature'), c('Q10')
    d = 10 if t is None and T is None else None if None in (t, T) else T - t
    R, r, Q, d = solve(lambda r, Q, d: r * Q ** (d / 10), R, r, Q, d)
    return {'Q10': Q, 'Rate at the lower T': r, 'Rate at the higher T': R, 'Lower temperature': None if T is None else T - d, 'Higher temperature': None if t is None else t + d}
def conc(c): return .01 if c.text('Concentrations in', '').startswith('%') else 1      # (a % is a number of its own there)
@form('Calibration Line')
def calib(c):
    a, y, b, z, A, x = (c(n) for n in ('Conc. at point 1', 'Reading at point 1', 'Conc. at point 2', 'Reading at point 2', 'Reading of the sample', 'Conc. of the sample'))
    G = (z - y) / (b - a)
    if x is None: x = a + (A - y) / G
    return {'Conc. of the sample': x * conc(c), 'Reading of the sample': y + G * (x - a), 'Gradient of the line': G}
@form('Vitamin C, DCPIP')
def vitc(c):
    n = 'Juice: conc.', 'Standard: conc.', 'Standard: volume used', 'Juice: volume used'
    pc = lambda x: 1000 if (c.text(x) or '').endswith('%') else 1       # (g in 100 cm3: 1 % is 10 mg cm-3)
    r = dict(zip(n, solve(lambda s, v, w: s * v / w, *(c(x, u) and c(x, u) * pc(x) for x, u in zip(n, ('mg cm-3', 'mg cm-3', 'cm3', 'cm3'))))))
    m = solve(lambda C, V: C * V / 1000, c('Vitamin C in it', 'mg'), r[n[0]], c('Volume of the drink', 'cm3'))
    return dict(r, **{'Vitamin C in it': m[0], 'Volume of the drink': m[2]})
@form('Magnification')
def mag(c):
    M, I, A = solve(over, c('Magnification'), c('Size of image', 'mm'), c('Size of real object', '\xb5m'))
    u = c('Uncertainty, ruler', 'mm')
    return {'Magnification': M, 'Size of image': I, 'Size of real object': A, 'Uncertainty, size \xb1': None if u is None else u / M}
@form('Scale Bar')
def bar(c):
    M, b, l = solve(over, c('Magnification'), c('Scale bar, measured', 'mm'), c('Scale bar, its label', '\xb5m'))
    _, I, A = solve(over, M, c('Size of image', 'mm'), c('Size of real object', '\xb5m'))
    return {'Magnification': M, 'Scale bar, measured': b, 'Scale bar, its label': l, 'Size of image': I, 'Size of real object': A}
@form('Eyepiece Graticule')
def eye(c):
    s, n = c('One stage division', 'mm'), c('Object, in eyepiece')
    e = c('Stage divisions') * (.01 if s is None else s) / c('Same, in eyepiece')
    return {'One eyepiece division': e, 'Size of real object': None if n is None else n * e}
@form('Mitotic Index')
def mit(c):
    I, L, s = c('Mitotic index', '%'), c('Length of cell cycle', 'h'), c('Time in the stage', 'h')
    if I is None and s is not None and L is not None: I = s / L
    I, m, t = solve(over, I, c('Cells in mitosis'), c('Total cells seen'))
    s, _, L = solve(lambda i, l: i * l, s, I, L)
    return {'Mitotic index': I, 'Cells in mitosis': m, 'Total cells seen': t, 'Time in the stage': s, 'Length of cell cycle': L}
@form('Counting Cells')
def count(c):
    v, a, W = c('Volume counted', 'cm3'), c('or square: its side', 'mm'), c('Whole volume', 'cm3')
    if a is not None: v = a * a * c('Depth of the square', 'mm') / 1000
    N, n, v = solve(lambda n, v: n * (c('Dilution factor') or 1) / v, c('Cells in original', 'per cm3'), c('Cells or colonies'), v)
    return {'Volume counted': v, 'Cells in original': N, 'Cells or colonies': n, 'Cells in all of it': None if W is None else N * W}
@form('Water Potential')
def water(c):
    w, s, p, b = c('Water potential psi', 'kPa'), c('Osmotic potential pi', 'kPa'), c('Turgor pressure P', 'kPa'), c('psi of the other side', 'kPa')
    if w is None: w = s + p
    elif s is None and p is not None: s = w - p
    elif p is None and s is not None: p = w - s
    return {'Water potential psi': w, 'Osmotic potential pi': s, 'Turgor pressure P': p, 'Water moves': None if b is None else 'no net movement' if abs(w - b) < 1e-9 else 'to the other side' if w > b else 'in from the other side'}
@form('Osmosis: % Change')
def osmosis(c):
    r, p = {}, []
    for x, a, b in c.t:
        y = 100 * (expr(b) - expr(a)) / expr(a)
        r['% change' + (' at %g' % expr(x) if x else '')] = y / 100
        if x: p.append((expr(x), y))
    for (x, y), (X, Y) in zip(p, p[1:]):
        if y * Y < 0: r['No change at'] = (x + (X - x) * y / (y - Y)) * conc(c)
    return r
@form('Tensile Strength')
def fibre(c):
    pi, g, n = c('pi') or 3.14159, c('Gravity g') or 9.81, c('Fibres side by side') or 1
    F = solve(lambda m: m / 1000 * g, c('Force that breaks it', 'N'), c('Mass that breaks it', 'g'))[0]
    A = solve(lambda d: pi * d * d / 4, c('Area of one fibre', 'mm2'), c('Diameter of a fibre', 'mm'))[0]
    s, F, A = solve(lambda F, A: F / (n * A) * 1e3, c('Tensile strength', 'MPa'), F, A)         # (kPa)
    return {'Force that breaks it': F, 'Mass that breaks it': F / g * 1000, 'Area of one fibre': A, 'Diameter of a fibre': 2 * math.sqrt(A / pi), 'Tensile strength': s}
@form("Fick's Law")
def fick(c):
    if c.text('Work out', '').startswith('how'):
        n = 'Rate: times', 'Area: times', 'Difference: times', 'Thickness: times'
        v = [c(x) for x in n]
        if v[0] is None: v[1:] = [x or 1 for x in v[1:]]
        return dict(zip(n, solve(lambda a, d, x: a * d / x, *v)))
    n = 'Rate of diffusion', 'Surface area', 'Conc. difference', 'Thickness'
    return dict(zip(n, solve(lambda A, d, x: (c('Diffusion constant') or 1) * A * d / x, *(c(x) for x in n))))
@form('BMI, Waist-to-Hip')
def bmi(c):
    n, k = ('Body mass index, BMI', 'Body mass', 'Height'), ('Waist-to-hip ratio', 'Waist', 'Hip')
    r = dict(zip(n, solve(lambda m, h: m / 1e3 / (h / 1e3) ** 2, c(n[0]), c(n[1], 'kg'), c(n[2], 'm'))))
    return dict(r, **dict(zip(k, solve(over, c(k[0]), c(k[1], 'cm'), c(k[2], 'cm')))))
@form('Minute Ventilation', 'Ventilation Rate')
def vent(c):
    n, t = 'Minute ventilation' if c.edx else 'Ventilation rate', c('Time of one breath', 's')
    p, v, b = solve(lambda v, b: v * b, c(n, 'dm3 min-1'), c('Tidal volume', 'dm3'), c('Breathing rate', 'min-1') if t is None else 1 / t)
    return {'Breathing rate': b, 'Tidal volume': v, n: p}
@form('Index of Diversity', "Simpson's Index")
def simpson(c):
    n = 'Index of diversity' if c.edx else "Simpson's Index, D"
    if c.text('The question gives', '').startswith('N'): N = c('All organisms, N'); return {n: N * (N - 1) / c('Sn(n-1)')}
    v = c.col(0)
    N = sum(v)
    first = c.text('Formula', 'D=N' if c.edx else 'D=1').startswith('D=N')
    return {n: N * (N - 1) / sum(x * (x - 1) for x in v) if first else 1 - sum((x / N) ** 2 for x in v), 'Species richness': sum(x > 0 for x in v)}
@form('Mean and SD')
def mean(c):
    v = c.col(0)
    if c.text('Frequencies'): v = [x for x, f in zip(v, c.col(1)) for _ in range(int(f))]
    return {'Mean': np.mean(v), 'Standard deviation': np.std(v, ddof=1), 'Median': np.median(v), 'Range': max(v) - min(v)}
@form('Do SD Bars Overlap?')
def bars(c):
    k = 2 if c.text('The question gives', '').startswith('1 SD, bars of 2') else 1
    m, s, M, S = c('Mean of A'), c('SD or 2 SD of A'), c('Mean of B'), c('SD or 2 SD of B')
    return {'The bars': 'overlap' if m - k * s <= M + k * S and M - k * S <= m + k * s else 'do not overlap'}
@form('Trophic Efficiency', 'Transfer Efficiency')
def eff(c):
    bio = c.text('Values are', 'energy' if c.edx else 'biomass') == 'biomass'
    n, u = (('Biomass intake', 'Biomass transferred', 'Biomass lost'), 'g') if bio else (('Energy available', 'Energy transferred', 'Energy lost'), 'kJ')
    (a, b, l), e = (c(x, u) for x in n), c('Efficiency', '%')
    if a is None: a = b + l if None not in (b, l) else b / e if b is not None else l / (1 - e)
    if b is None: b = a - l if l is not None else a * e
    return dict(zip(n, (a, b, a - b)), Efficiency=b / a)
@form('Population Growth')
def growth(c):
    g, t, n, A, N, f, W = c('Time for 1 division', 'min'), c('Time', 'h'), c('Number of divisions'), c('Number at the start'), c('Number at the end'), c('1st division takes', 'min'), c('Volume of them all', 'mm3')
    if n is None: n = math.log2(N / A) if N is not None else t / g if f is None else (t - f) / g + 1
    N, A, n = solve(lambda A, n: A * 2 ** n, N, A, n)
    return {'Number of divisions': n, 'Number at the end': N, 'Number at the start': A, 'Whole ones, at least': str(math.ceil(n - 1e-9)), 'Mean volume of one': None if W is None else W / N}
@form('Growth Rate Constant')
def kgrow(c):                                           # k = (log10 Nt - log10 N0)/(0.301 t), T = 1/k
    u = {'hours': 'h', 'minutes': 'min', 'days': 'days', 'weeks': 'weeks', 'years': 'years'}[c.text('Time counted in', 'hours')]
    if c.text('Values are', '').startswith('already'): a, b = c('log10 at the start'), c('log10 at the end')
    else: a, b = (x and math.log10(x) for x in (c('Number at the start'), c('Number at the end')))
    t, k, T = c('Time between', u), c('Growth rate constant'), c('Generation time', u)
    if k is not None: k /= U[u]
    if k is None and T is not None: k = 1 / T
    if t is None and a is None and b is None: return {'Growth rate constant': k, 'Generation time': 1 / k}
    if k is None: k = (b - a) / (.301 * t)
    elif b is None: b = a + .301 * k * t
    elif a is None: a = b - .301 * k * t
    else: t = (b - a) / (.301 * k)
    return {'log10 at the start': a, 'log10 at the end': b, 'Number at the start': 10 ** a, 'Number at the end': 10 ** b, 'Time between': t, 'Growth rate constant': k, 'Generation time': 1 / k if k > 0 else None}
@form('Percentage')
def percent(c):
    P, a, b = solve(over, c('Percentage', '%'), c('Part'), c('Whole'))
    return {'Part': a, 'Whole': b, 'Percentage': P, 'which is 1 in': b / a if a else None}
form('Percentage Error')(lambda c: dict(zip(('Percentage error', 'Uncertainty each time', 'Value measured'),
    solve(lambda u, x: (c('Number of readings') or 1) * u / x, c('Percentage error', '%'), c('Uncertainty each time'), c('Value measured')))))
@form('Histogram: Density')
def density(c):
    a, b, w = c('Class: from'), c('Class: to'), c('Class width')
    d, f, w = solve(over, c('Frequency density'), c('Frequency'), b - a if None not in (a, b) else w)
    return {'Class width': w, 'Frequency': f, 'Frequency density': d}
@form('Genetic Cross')
def cross(c):                                           # one gene: every gamete of one parent with every gamete of the other
    n = {}
    for x in c.text('Parent 1, gene A', 'Aa'):
        for y in c.text('Parent 2, gene A', 'Aa'): g = ''.join(sorted(x + y)); n[g] = n.get(g, 0) + 1
    k = [n.get(g, 0) for g in ('AA', 'Aa', 'aa')]
    if not c.text('Alleles', 'one').startswith('neither'): k = [k[0] + k[1], k[2]]
    d = functools.reduce(math.gcd, k)
    return {'Phenotype ratio': ' : '.join('%d' % (x // d) for x in k if x)}
@form('Linked Genes')
def linked(c):
    R, T, r = c('Recombinants counted'), c('All the offspring'), c('Recombinants, %', '%')
    if r is None: r = R / T if R is not None and T else 0
    G = []
    for i in (1, 2):
        x, y = c.text('Parent %d' % i, 'AB and ab').split(' and ')
        g = {}
        for s, w in ((x, 1 - r), (y, 1 - r), (x[0] + y[1], r), (y[0] + x[1], r)): g[s] = g.get(s, 0) + w / 2
        G.append(g)
    o = dict.fromkeys(('A-B-', 'A-bb', 'aaB-', 'aabb'), 0)
    for x, w in G[0].items():
        for y, z in G[1].items(): o[('A-' if 'A' in x + y else 'aa') + ('B-' if 'B' in x + y else 'bb')] += w * z
    n = [round(v * 4) for v in o.values()]
    d = functools.reduce(math.gcd, n) or 1
    return dict({'Phenotype ' + k: v for k, v in o.items() if v}, **{'Recombinants, %': r, 'Phenotype ratio': None if r else ' : '.join('%d' % (x // d) for x in n if x)})

#--- tests
def end(c, stat, crit, **more):
    crit = c('Critical value given') or crit
    sig = abs(stat) >= crit - 1e-9
    return dict({k.replace('_', ' '): v for k, v in more.items()}, **{'Critical value': crit, 'Result': 'significant' if sig else 'not significant', 'Null hypothesis': 'reject' if sig else 'accept'})
def t_crit(df, a): return stats.t.ppf(1 - a / 2, df)
@form('Chi-Squared Test')
def chi(c):
    o, how = c.col(0), c.text('Second column', 'a ratio')
    e = [1] * len(o) if how.startswith('none') else c.col(1)
    x, p = stats.chisquare(o, [y * sum(o) / sum(e) for y in e])
    return end(c, x, stats.chi2.ppf(1 - c.level(), len(o) - 1), Degrees_of_freedom=len(o) - 1, P=p, **{'Chi-squared': x})
@form('t-Test, Unpaired')
def unpaired(c):
    if c.text('Data', '').startswith('means'): (m, s, n), (M, S, N) = ([c('%s %s' % (x, g)) for x in ('Mean', 'SD', 'Number in')] for g in ('12' if c.edx else 'AB'))
    else: (m, s, n), (M, S, N) = ((np.mean(v), np.std(v, ddof=1), len(v)) for v in (c.col(0), c.col(1)))
    t, df = abs(m - M) / math.sqrt(s * s / n + S * S / N), n + N - 2
    return end(c, t, t_crit(df, c.level()), t=t, P=2 * stats.t.sf(t, df), Degrees_of_freedom=df)
@form('t-Test, Paired')
def paired(c):
    r, df = stats.ttest_rel(c.col(1), c.col(0)), len(c.col(0)) - 1
    return end(c, r.statistic, t_crit(df, c.level()), t=abs(r.statistic), P=r.pvalue, Degrees_of_freedom=df)
def r_crit(df, a): t = t_crit(df, a); return t / math.sqrt(df + t * t)
@form('Correlation, r')
def pearson(c):
    r, df = stats.pearsonr(c.col(0), c.col(1)), len(c.col(0)) - 2
    return end(c, r.statistic, r_crit(df, c.level()), r=r.statistic, P=r.pvalue, Degrees_of_freedom=df)
@functools.lru_cache(None)
def rank_counts(n):
    """of the n! orders of the ranks, how many have each sum of d squared (its half: the sum is even): subset by subset of the ranks given out.
    The counts for a subset are one long number, 64 bits for each sum"""
    layer = {0: 1}
    for k in range(n):
        nxt = {}
        for s, a in layer.items():
            for j in range(n):
                if not s >> j & 1: nxt[s | 1 << j] = nxt.get(s | 1 << j, 0) + (a << 64 * (k - j) ** 2)
        layer = nxt
    a = layer[(1 << n) - 1]
    return [a >> 128 * h & (1 << 64) - 1 for h in range(n * (n * n - 1) // 6 + 1)]
def rs_exact(n, a):
    """the least rs with a two-tailed probability of a or less; None: there is none"""
    s, t = 0, a / 2 * math.factorial(n) * (1 + 1e-12)
    for h, m in enumerate(rank_counts(n)):
        s += m
        if s > t: return 1 - 12 * (h - 1) / (n ** 3 - n) if h else None
def tail(S, n):
    """P(sum of d squared <= S), S even: the series of AS 89"""
    b = 1 / n
    x = (6 * (n * (n * n - 1) / 3 - S - 1) * b / (n * n - 1) - 1) * math.sqrt(n - 1)
    y = x * x
    u = x * b * (.2274 + b * (.2531 + .1745 * b) + y * (-.0758 + b * (.1033 + .3932 * b) - y * b * (.0879 + .0151 * b - y * (.0072 - .0831 * b + y * b * (.0131 - 4.6e-4 * y)))))
    return u / math.exp(y / 2) + stats.norm.sf(x)
def rs_series(n, a):
    lo, hi = 0, (n ** 3 - n) // 12                      # (halves of the sum: at hi rs is 0)
    while hi - lo > 1: m = (lo + hi) // 2; lo, hi = (m, hi) if tail(2 * m, n) <= a / 2 else (lo, m)
    return 1 - 12 * lo / (n ** 3 - n)
EXACT = 18
@functools.lru_cache(None)
def rs_table(n, a):
    x = rs_exact(n, a) if n <= EXACT else rs_series(n, a)
    return None if x is None else round(x, 4)
@form("Spearman's Rank")
def spearman(c):
    a, b = (stats.rankdata([-v for v in c.col(i)]) for i in (0, 1))     # (the highest is 1)
    n = len(a)
    r = 1 - 6 * sum((a - b) ** 2) / (n ** 3 - n)
    return end(c, round(r, 4), rs_table(n, c.level()) or 9, rs=r, Correlation='positive' if r > 0 else 'negative' if r < 0 else 'none', Number_of_pairs=n)
@form('Critical Values')
def critical(c):
    t, a, d, n, s = c.text('Test', 'Chi'), c.level(), c('Degrees of freedom'), c('Number of pairs'), c('Your value')
    k = stats.chi2.ppf(1 - a, d) if t.startswith('Chi') else t_crit(d, a) if t.startswith('t') else rs_table(int(n), a) if t.startswith('Sp') else r_crit(n - 2, a)
    return {'Critical value': k} if s is None else end(c, s, k)
@form('What P Means')
def p_means(c):
    p, a, w = c('this value'), c.level('Compare with'), c.text('P is', 'equal')
    sig = p <= a and not w.startswith('more')
    return {'Result': 'significant' if sig else 'not significant', 'Null hypothesis': 'reject' if sig else 'accept'}
@form('Which Test?')
def which(c):
    d, same = c.text('The data are'), c.text('The groups are', '').startswith('the same')
    if d.startswith('numbers'): k = c('Categories or n'); return {'Statistical test': 'Chi-squared', 'Degrees of freedom': None if k is None else k - 1}
    if d.startswith('2'): return {'Statistical test': 'Correlation coefficient (rs)'}
    n = c('Values in all')
    return {'Statistical test': "Student's t-test (%spaired)" % ('' if same else 'un'), 'Degrees of freedom': None if n is None else n - (1 if same else 2)}

def num(s): return float(re.sub(r'x10(-?\d+)$', r'e\1', s))
def half(s):                                            # half of one in the last figure that is shown
    e = re.search(r'(?:x10|e)([-+]?\d+)$', s)
    return .5000001 * 10 ** ((int(e[1]) if e else 0) - len(re.match(r'-?\d*\.?(\d*)', s)[1]))
def agrees(want, x):
    if x is None: return False
    if isinstance(x, str): return want == x
    n, _, u = want.partition(' ')
    try: return abs(num(n) * U[u] - x) <= half(n) * U[u] + 1e-12 * abs(x)
    except (ValueError, KeyError): return False

def main():
    verb = '-v' in sys.argv
    passed = total = n = 0
    def check(what, ok, info=''):
        nonlocal passed, total
        total += 1; passed += bool(ok)
        if verb or not ok: print('%-4s %s %s' % ('ok' if ok else 'FAIL', what, info))
    for form, vals, want, more in (c[:4] for c in B.CASES):
        b = more.get('board', 'AQA')
        for board in [b] if isinstance(b, str) else b:
            if board == 'AQA': continue
            n += 1
            if form not in CALC: check('%s: %s' % (board, form), False, 'is not worked out here'); continue
            got = CALC[form](Case(vals, more, board))
            for k, w in want.items(): check('%s: %s: %s %s: %s' % (board, form, vals, more.get('table') or '', k), agrees(w, got.get(k)), '-> %s, not %s' % (got.get(k), w))
    src = open(os.path.join(HERE, '../src/sci_bio.c'), encoding='latin-1').read()
    t = [[int(x) / 1e4 for x in r.split(',')] for r in re.findall(r'\{ ([\d, ]+) \}', src[src.index('rs_crit[57][4]'):src.index('rs_001[11]')])]
    check('Spearman: 57 rows', len(t) == 57)
    for i, r in enumerate(t):
        for a, v in zip((.1, .05, .02, .01), r):
            x = rs_table(i + 4, a) or 0                 # (the series is one step of the sum off in 5 of the values at 0.02 and 0.01: OCR's stay)
            check('Spearman: n = %d at %g' % (i + 4, a), abs(v - x) < (6e-5 if i + 4 <= EXACT or a >= .05 else 7e-4), '-> %s, not %s' % (x, v))
    for m in range(9, EXACT + 1):
        for a in (.1, .05): check('Spearman: the series for n = %d at %g' % (m, a), abs(rs_series(m, a) - rs_exact(m, a)) <= 12.1 / (m ** 3 - m), '-> %s, %s' % (rs_series(m, a), rs_exact(m, a)))
    print('%d cases of the boards' % n)
    print('passed %d of %d' % (passed, total))
if __name__ == '__main__': main()
