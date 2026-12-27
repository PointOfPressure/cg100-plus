#!/usr/bin/env python3
"""A second pair of eyes on A-level Biology for Edexcel and OCR A: works out every expected value of sci_bioind_cases.py from the definitions, and
(--sweep) plays every critical value of both boards' tables and compares it with SciPy or a count of the orders. Written without a look at the forms'
results, nor at v210bio_check.py.
    tests/v210bioind_check.py            the cases' values
    tests/v210bioind_check.py --sweep    Critical Values, each level and degree of freedom that the boards' tables have, in the simulator (minutes)
    tests/v210bioind_check.py --mend     tables where a wrong number is typed, then put right: the same result as typed right at once; and rows by raw keys
Sources: the formulas are those of the specifications (H420 section 5d and modules 2 to 6; 9BI0 and 9BN0) and of the boards' maths handbooks;
chi-squared, t and r from scipy.stats; Spearman's null distribution counted (subsets of the ranks), up to 12 pairs here, 13 to 18 once in C (COUNTED); beyond that Edgeworth's
series as in Best and Roberts (1975), which 10^9 random orders for each n from 19 to 60 confirmed to 0.0005."""
import itertools, math, os, re, sys
from functools import lru_cache
import numpy as np
from scipy import stats
import sympy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ---- units: what one of it is in the base units below (m, m2, m3, kg, s, N, Pa, J, g dm-3)
L = dict(m=1, cm=1e-2, mm=1e-3, km=1e3, nm=1e-9); L['\xb5m'] = 1e-6
A2 = {k + '2': v * v for k, v in L.items()}
V3 = dict(cm3=1e-6, dm3=1e-3, mm3=1e-9)
M = dict(kg=1, g=1e-3, mg=1e-6, ng=1e-12, tonnes=1e3); M['\xb5g'] = 1e-9
T = dict(s=1, ms=1e-3, min=60, h=3600, days=86400, weeks=604800, years=365 * 86400)
C = {'g dm-3': 1, 'mg dm-3': 1e-3, 'ppm': 1e-3, '%': 10, 'mg cm-3': 1, '\xb5g cm-3': 1e-3, '\xb5g dm-3': 1e-6}      # (kg m-3; 1 % is 1 g in 100 cm3)
PC = {'%': .01, '(0 to 1)': 1, '': 1}
P = {'kPa': 1e3, 'MPa': 1e6, 'N m-2': 1, 'N mm-2': 1e6}
NONE = {'': 1}

# ---- the forms that are equations: letter -> (row, its units, the unit it starts in[, 'exact']), and what is 0
def rows(**k): return k
VENT = lambda out: (rows(T=('Time of one breath', T, 's'), f=('Breathing rate', {'min-1': 1 / 60}, 'min-1'), V=('Tidal volume', V3, 'dm3'),
                         P=(out, {k + ' min-1': v / 60 for k, v in V3.items()}, 'dm3 min-1')), ['f*T-1', 'P-V*f'])
MRR = lambda *n: (rows(M=(n[0], NONE, '', 'exact'), C=(n[1], NONE, '', 'exact'), R=(n[2], NONE, '', 'exact'), N=('Population size', NONE, '', 'exact')), ['N*R-M*C'])
FORMS = {
 'Vitamin C, DCPIP': (rows(c=('Standard: conc.', C, 'mg cm-3'), v=('Standard: volume used', V3, 'cm3'), w=('Juice: volume used', V3, 'cm3'),
    k=('Juice: conc.', C, 'mg cm-3'), V=('Volume of the drink', V3, 'cm3'), m=('Vitamin C in it', M, 'mg')), ['k*w-c*v', 'm-k*V']),
 'Rf Value': (rows(s=('Moved by solute', L, 'cm'), f=('Moved by solvent', L, 'cm'), R=('Rf', NONE, '')), ['R*f-s']),
 'Magnification': (rows(I=('Size of image', L, 'mm'), A=('Size of real object', L, '\xb5m'), G=('Magnification', NONE, '')), ['G*A-I']),
 'Mitotic Index': (rows(m=('Cells in mitosis', NONE, '', 'exact'), t=('Total cells seen', NONE, '', 'exact'), J=('Mitotic index', PC, '%'),
    c=('Length of cell cycle', T, 'h'), s=('Time in the stage', T, 'h')), ['J*t-m', 's-J*c']),
 'Tensile Strength': (rows(M=('Mass that breaks it', M, 'g'), F=('Force that breaks it', {'N': 1}, 'N'), n=('Fibres side by side', NONE, '', 'exact', 1),
    d=('Diameter of a fibre', L, 'mm'), A=('Area of one fibre', A2, 'mm2'), s=('Tensile strength', P, 'MPa')), ['F-M*9.81', 'A-pi*d**2/4', 's*n*A-F']),
 'BMI, Waist-to-Hip': (rows(m=('Body mass', M, 'kg'), h=('Height', L, 'm'), B=('Body mass index, BMI', {'kg m-2': 1}, 'kg m-2'), w=('Waist', L, 'cm'), q=('Hip', L, 'cm'),
    R=('Waist-to-hip ratio', NONE, '')), ['B*h**2-m', 'R*q-w']),
 'Heterozygosity Index': (rows(a=('Heterozygotes', NONE, '', 'exact'), b=('Individuals in all', NONE, '', 'exact'), H=('Heterozygosity index', PC, '')), ['H*b-a']),
 'Genetic Diversity': (rows(a=('Polymorphic gene loci', NONE, '', 'exact'), b=('All gene loci', NONE, '', 'exact'), H=('Genetic diversity', PC, '')), ['H*b-a']),
 'Lincoln Index': MRR('First sample, S1', 'Second sample, S2', 'Marked in it, R'),
 'Mark and Recapture': MRR('Marked, first sample', 'Caught, second sample', 'Marked in the second'),
 'Minute Ventilation': VENT('Minute ventilation'), 'Ventilation Rate': VENT('Ventilation rate'),
 'Respiratory Quotient': (rows(C=('CO2 produced', NONE, ''), O=('O2 consumed', NONE, ''), R=('RQ', NONE, '')), ['R*O-C']),
 'Histogram: Density': (rows(a=('Class: from', NONE, '', 'exact'), b=('Class: to', NONE, '', 'exact'), w=('Class width', NONE, '', 'exact'), f=('Frequency', NONE, '', 'exact'),
    d=('Frequency density', NONE, '')), ['w-(b-a)', 'd*w-f']),
 'Percentage Error': (rows(u=('Uncertainty each time', NONE, ''), n=('Number of readings', NONE, '', 'exact', 1), x=('Value measured', NONE, ''), P=('Percentage error', PC, '%')), ['P*x-n*u']),
 'Population Growth': (rows(A=('Number at the start', NONE, ''), g=('Time for 1 division', T, 'min', 'exact'), t=('Time', T, 'h', 'exact'), n=('Number of divisions', NONE, '', 'exact'),
    N=('Number at the end', NONE, '')), ['n*g-t', 'N-A*2**n']),
 'Percentage': (rows(a=('Part', NONE, '', 'exact'), b=('Whole', NONE, '', 'exact'), P=('Percentage', PC, '%')), ['P*b-a']),
}
def solve(known, eqs, names):
    """the unknowns, one equation after the other"""
    x = {s: sympy.Symbol(s, real=True) for s in names}
    known = {k: float(v) for k, v in known.items()}
    going = True
    while going:
        going = False
        for e in eqs:
            f = sympy.sympify(e, locals=x)
            left = [s for s in names if x[s] in f.free_symbols and s not in known]
            if len(left) == 1:
                f = f.subs({x[k]: v for k, v in known.items()})
                r = [complex(q) for q in sympy.solve(f, x[left[0]])]
                r = [q.real for q in r if abs(q.imag) < 1e-12]
                if len(r) != 1: r = [q for q in r if q > 0]        # (a diameter from its square)
                known[left[0]] = r[0]
                going = True
    return known
def pairs(s): return [tuple(x.strip().split('=', 1)) for x in s.split(';') if x.strip()]
def num(s): return float(sympy.sympify(s.replace('e', 'E'))) if re.search(r'[-+*/]', s.lstrip('-').replace('e-', '')) else float(s)
def equations(form, vals):
    f, eqs = FORMS[form]
    known, unit = {k: r[4] for k, r in f.items() if len(r) > 4}, {k: r[2] for k, r in f.items()}
    typed = set()
    for a, b in pairs(vals):
        k = [k for k, r in f.items() if r[0] == a] or [k for k, r in f.items() if r[0].startswith(a)]
        if not k: continue                      # (a choice)
        b, _, u = b.partition(' ')
        if u: unit[k[0]] = u
        if b not in '?': known[k[0]] = num(b) * f[k[0]][1][unit[k[0]]]; typed.add(k[0])
        elif b == '': known.pop(k[0], 0); typed.discard(k[0])
    sol = solve(known, eqs, list(f))
    return {f[k][0]: (v / f[k][1][unit[k]], unit[k]) for k, v in sol.items() if k not in typed}

# ---- those with something of their own
def opt(vals, name, d=None):
    for a, b in pairs(vals):
        if name.startswith(a): d = b
    return d
def val(vals, name, d=None):
    b = opt(vals, name)
    return d if b is None or b == '' or b[0] == '?' else float(b.split()[0])
def calibration(vals, t, board):
    r = {k: val(vals, n) for k, n in dict(a='Conc. at point 1', y='Reading at point 1', b='Conc. at point 2', z='Reading at point 2', A='Reading of the sample', c='Conc. of the sample').items()}
    x = {k: sympy.Symbol(k) for k in r}
    f = (x['A'] - x['y']) * (x['b'] - x['a']) - (x['c'] - x['a']) * (x['z'] - x['y'])
    left = [k for k in r if r[k] is None]
    s = sympy.solve(f.subs({x[k]: v for k, v in r.items() if v is not None}), x[left[0]])
    u = {'mol': 'mol dm-3', 'g': 'g dm-3', '%': '%', 'cells': 'per cm3', 'units': ''}[opt(vals, 'Concentrations in', 'mol')]
    n = dict(A='Reading of the sample', c='Conc. of the sample', y='Reading at point 1', z='Reading at point 2', a='Conc. at point 1', b='Conc. at point 2')[left[0]]
    return {n: (float(s[0]), u if left[0] in 'cab' else '')}
def q10(vals, t, board):
    r, R, a, b, q = (val(vals, n) for n in ('Rate at the lower T', 'Rate at the higher T', 'Lower temperature', 'Higher temperature', 'Q10'))
    step = b - a if a is not None and b is not None else 10
    if q is None: return {'Q10': ((R / r) ** (10 / step), '')}
    if R is None: return {'Rate at the higher T': (r * q ** (step / 10), '')}
    if r is None: return {'Rate at the lower T': (R / q ** (step / 10), '')}
    step = 10 * math.log(R / r) / math.log(q)       # q^(step/10)=R/r
    return {'Higher temperature': (a + step, '\xb0C')} if b is None else {'Lower temperature': (b - step, '\xb0C')}
def counting(vals, t, board):
    n, v, a, h, D, W = (opt(vals, x) for x in ('Cells or colonies', 'Volume counted', 'or square: its side', 'Depth of the square', 'Dilution factor', 'Whole volume'))
    q = lambda s, u, d: float(s.split(' ')[0]) * u[s.partition(' ')[2] or d]
    vol = q(v, V3, 'cm3') if v else q(a, L, 'mm') ** 2 * q(h, L, 'mm')                   # m3
    N = opt(vals, 'Cells in original', '?')
    u = N.partition(' ')[2] or 'per cm3'
    per = {'per cm3': 1e-6, 'CFU cm-3': 1e-6, 'PFU cm-3': 1e-6, 'per mm3': 1e-9, 'per dm3': 1e-3}[u]
    if N[0] != '?':
        c = float(N.split(' ')[0]) / per
        if n is None: return {'Cells or colonies': (c * vol / float(D or 1), '')}
        return {'Dilution factor': (c * vol / float(n), '')}
    c = float(n) * float(D or 1) / vol                          # in 1 m3
    return {'Cells in original': (c * per, u), **({'Cells in all of it': (c * q(W, V3, 'cm3'), '')} if W else {})}
def water(vals, t, board):
    o, tu = ('Osmotic potential', 'Turgor pressure P') if board == 'Edexcel' else ('Solute potential', 'Pressure potential')
    q = {k: opt(vals, n) for k, n in (('w', 'Water potential psi'), ('s', o + ' pi'), ('p', tu + ' psip'))}
    n = dict(w='Water potential psi', s=o + (' pi' if board == 'Edexcel' else ' psis'), p=tu + ('' if board == 'Edexcel' else ' psip'))
    unit = {k: (v or '').partition(' ')[2] or 'kPa' for k, v in q.items()}
    x = {k: float(v.split()[0]) * P[unit[k]] for k, v in q.items() if v and v[0] != '?'}
    left = [k for k in 'wsp' if k not in x][0]
    r = x['s'] + x['p'] if left == 'w' else x['w'] - x['p' if left == 's' else 's']
    return {n[left]: (r / P[unit[left]], unit[left])}
def fick(vals, t, board):
    if (opt(vals, 'Work out') or 'the')[:3] == 'how':
        a, c, x, f = (val(vals, n) for n in ('Area: times', 'Difference: times', 'Thickness: times', 'Rate: times'))
        if f is None: return {'Rate: times': ((a or 1) * (c or 1) / (x or 1), '')}
        if a is None: return {'Area: times': (f * x / c, '')}
        if c is None: return {'Difference: times': (f * x / a, '')}
        return {'Thickness: times': (a * c / f, '')}
    a, c, x, r, k = (val(vals, n) for n in ('Surface area', 'Conc. difference', 'Thickness', 'Rate of diffusion', 'Diffusion constant'))
    if opt(vals, 'Diffusion constant') == '': return {'Diffusion constant': (r * x / (a * c), '')}
    k = k or 1
    if r is None: return {'Rate of diffusion': (k * a * c / x, '')}
    if a is None: return {'Surface area': (r * x / (k * c), '')}
    if c is None: return {'Conc. difference': (r * x / (k * a), '')}
    return {'Thickness': (k * a * c / r, '')}
def diversity(vals, t, board):
    name = 'Index of diversity' if board == 'Edexcel' else "Simpson's Index, D"
    first = (opt(vals, 'Formula') or ('D=N' if board == 'Edexcel' else 'D=1'))[:3] == 'D=N'
    if val(vals, 'All organisms, N'): n = val(vals, 'All organisms, N'); return {name: (n * (n - 1) / val(vals, 'Sn(n-1)'), '')}
    n = [float(r[0]) for r in t]
    N = sum(n)
    return {name: (N * (N - 1) / sum(x * (x - 1) for x in n) if first else 1 - sum((x / N) ** 2 for x in n), ''), 'Species richness': (sum(x > 0 for x in n), '')}
def mean_sd(vals, t, board):
    x = [float(r[0]) for r in t for _ in range(int(r[1]) if len(r) > 1 else 1)]
    return {'Mean': (np.mean(x), ''), 'Standard deviation': (np.std(x, ddof=1), ''), 'Median': (np.median(x), ''), 'Range': (max(x) - min(x), '')}
def efficiency(vals, t, board):
    bio = (opt(vals, 'Values are') or ('biomass' if board == 'OCR' else 'energy')) == 'biomass'
    U = dict(g=1, kg=1e3, tonnes=1e6) if bio else dict(kJ=1e3, J=1, MJ=1e6)
    n = ('Biomass intake', 'Biomass transferred', 'Biomass lost') if bio else ('Energy available', 'Energy transferred', 'Energy lost')
    q = [opt(vals, x) for x in n]
    u = [(x or '').partition(' ')[2] or ('g' if bio else 'kJ') for x in q]
    a, b, l = (float(x.split()[0]) * U[y] if x and x[0] != '?' else None for x, y in zip(q, u))
    e = val(vals, 'Efficiency')
    if e is not None and 'to 1' not in opt(vals, 'Efficiency'): e /= 100
    k = [x is not None for x in (a, b, l)]
    if a is None: a = b / e if k[1] and e is not None else b + l if k[1] else l / (1 - e)
    if b is None: b = a - l if l is not None else a * e
    r = {n[0]: (a / U[u[0]], u[0]), n[1]: (b / U[u[1]], u[1]), n[2]: ((a - b) / U[u[2]], u[2])}
    if e is None: r['Efficiency'] = (b / a * 100, '%')
    return {x: v for (x, v), y in zip(r.items(), k + [False]) if not y}
def linked(vals, t, board):
    """every pair of gametes, with the crossing over between the two genes"""
    R, n = val(vals, 'Recombinants counted'), val(vals, 'All the offspring')
    r = val(vals, 'Recombinants, %')
    if r is not None and 'to 1' not in opt(vals, 'Recombinants, %'): r /= 100
    if r is None: r = R / n if R is not None else 0
    out = {'A-B-': 0, 'A-bb': 0, 'aaB-': 0, 'aabb': 0}
    g = []
    for p in (opt(vals, 'Parent 1') or 'AB and ab', opt(vals, 'Parent 2') or 'ab and ab'):
        c, d = p.split(' and ')
        w = {}
        for h, q in ((c, (1 - r) / 2), (d, (1 - r) / 2), (c[0] + d[1], r / 2), (d[0] + c[1], r / 2)): w[h] = w.get(h, 0) + q
        g.append(w)
    for x, q in g[0].items():
        for y, s in g[1].items(): out[('A-' if 'A' in x[0] + y[0] else 'aa') + ('B-' if 'B' in x[1] + y[1] else 'bb')] += q * s
    a = {'Phenotype ' + k: (100 * v, '%') for k, v in out.items() if v > 0}
    if R is not None: a['Recombinants, %'] = (100 * r, '%')
    return a
def kgrow(vals, t, board):
    u = opt(vals, 'Time counted in') or 'hours'
    s = {'hours': 'h', 'minutes': 'min', 'days': 'days', 'weeks': 'weeks', 'years': 'years'}[u]
    ku = {'h': 'h-1', 'min': 'min-1', 'days': 'day-1', 'weeks': 'week-1', 'years': 'year-1'}[s]
    logs = (opt(vals, 'Values are') or 'n')[0] == 'a'
    a, b = ((val(vals, 'log10 at the start'), val(vals, 'log10 at the end')) if logs else [None if q is None else math.log10(q) for q in (val(vals, 'Number at the start'), val(vals, 'Number at the end'))])
    dt, k, g = val(vals, 'Time between'), val(vals, 'Growth rate constant'), opt(vals, 'Generation time')
    gu = (g or '').partition(' ')[2] or s
    out = {}
    if g and g[0] != '?': k = T[s] / (float(g.split()[0]) * T[gu]); out['Growth rate constant'] = (k, ku)
    n = ('log10 at the start', 'log10 at the end') if logs else ('Number at the start', 'Number at the end')
    w = (lambda q: (q, '')) if logs else (lambda q: (10 ** q, ''))
    if a is not None and b is not None and dt: k = (b - a) / (.301 * dt); out['Growth rate constant'] = (k, ku)
    elif a is not None and b is not None: out['Time between'] = ((b - a) / (.301 * k), s)
    elif a is not None: out[n[1]] = w(a + .301 * k * dt)
    elif b is not None: out[n[0]] = w(b - .301 * k * dt)
    if k > 0 and not (g and g[0] != '?'): out['Generation time'] = (T[s] / k / T[gu], gu)
    return out

# ---- the tests
def level(vals, board):
    """0.05, or as OCR writes it 5 % (P=0.05)"""
    o = opt(vals, 'Significance level') or opt(vals, 'Compare with')
    return .05 if not o else float(o.split()[0]) / (100 if board == 'OCR' else 1)
def said(stat, crit): return {'Result': 'significant' if abs(stat) >= crit * (1 - 1e-9) else 'not significant', 'Null hypothesis': 'reject' if abs(stat) >= crit * (1 - 1e-9) else 'accept'}
def p_of(p): return {'P': (p, '')} if p >= 1e-4 else {'P': 'less than 0.0001'}
def crit_chi(df, a): return stats.chi2.isf(a, df)
def crit_t(df, a): return stats.t.isf(a / 2, df)
def crit_r(df, a): t = crit_t(df, a); return t / math.sqrt(df + t * t)
@lru_cache(None)
def rs_count(n):
    """{sum of i times its partner: how many orders of 1..n}, by the ranks used so far"""
    f = {0: np.array([1], dtype=object)}
    for k in range(1, n + 1):
        g = {}
        for m, w in f.items():
            for j in range(n):
                if m >> j & 1: continue
                q = np.concatenate([np.zeros(k * (j + 1), dtype=object), w])
                o = g.get(m | 1 << j)
                if o is None: g[m | 1 << j] = q
                else:
                    if len(o) < len(q): o, q = q, o
                    o[:len(q)] += q; g[m | 1 << j] = o
        f = g
    return f[(1 << n) - 1]
def rs_tail(n, S):
    """P(rs as far from 0 or farther, either way), S the sum of D2 of the positive side"""
    top = n * (n + 1) * (2 * n + 1) // 6                # the sum of i times i: D2 adds up to 2(top - sum)
    if n <= 12:
        w = rs_count(n)
        return min(1, 2 * float(sum(w[top - S // 2:])) / math.factorial(n))
    b = 1 / n                                           # Best and Roberts' series, S rounded up to the next even one
    x = (6 * (S + 1) * b / (n * n - 1) - 1) * math.sqrt(1 / b - 1)      # (with the correction for its steps of 2)
    x = abs(x); y = x * x
    u = x * b * (.2274 + b * (.2531 + .1745 * b) + y * (-.0758 + b * (.1033 + .3932 * b) - y * b * (.0879 + .0151 * b - y * (.0072 - .0831 * b + y * b * (.0131 - 4.6e-4 * y)))))
    return 2 * (u / math.exp(y / 2) + stats.norm.sf(x))
# the smallest significant rs at 0.1, 0.05, 0.02, 0.01 (all n! orders counted by a C program)
COUNTED = {13: (.48352, .56044, .64835, .70330), 14: (.46374, .53846, .62637, .67912), 15: (.44643, .52143, .60357, .65357),
           16: (.42941, .50294, .58235, .63529), 17: (.41422, .48775, .56618, .61765), 18: (.40144, .47162, .55005, .59959)}
@lru_cache(None)
def crit_rs(n, a):
    """the smallest rs that is significant (two-tailed); None: no order is"""
    if n in COUNTED and a in (.1, .05, .02, .01):
        r, k = COUNTED[n][(.1, .05, .02, .01).index(a)], n * (n * n - 1)
        return 1 - 6 * 2 * round((1 - r) * k / 12) / k
    top = n * (n * n - 1) // 3
    best = None
    for S in range(0, top // 2, 2):
        if rs_tail(n, S) > a * (1 + 1e-12): break
        best = S
    return None if best is None else 1 - 6 * best / (n * (n * n - 1))
def given(vals, c): return val(vals, 'Critical value given') or c
def chi(vals, t, board):
    how = opt(vals, 'Second column') or 'a ratio'
    O = np.array([float(r[0]) for r in t])
    e = np.ones(len(t)) if how[0] == 'n' else np.array([float(r[1]) for r in t])
    if how[0] != 'e': e = e / e.sum() * O.sum()
    s = float(((O - e) ** 2 / e).sum())
    df = len(t) - 1
    c = given(vals, crit_chi(df, level(vals, board)))
    return {'Chi-squared': (s, ''), 'Degrees of freedom': (df, ''), 'Critical value': (c, ''), **p_of(stats.chi2.sf(s, df)), **said(s, c)}
def columns(t): return [[float(r[k]) for r in t if len(r) > k and r[k] != ''] for k in (0, 1)]
def tu(vals, t, board):
    g = 'AB' if board == 'OCR' else '12'
    if (opt(vals, 'Data') or 't')[0] == 'm': q = [[val(vals, w % x) for w in ('Mean %s', 'SD %s', 'Number in %s')] for x in g]
    else: q = [[np.mean(x), np.std(x, ddof=1), len(x)] for x in columns(t)]
    (m, s, n), (M, S, N) = q
    r, df = abs(m - M) / math.sqrt(s * s / n + S * S / N), n + N - 2
    c = given(vals, crit_t(df, level(vals, board)))
    return {'t': (r, ''), 'Degrees of freedom': (df, ''), 'Critical value': (c, ''), **p_of(2 * stats.t.sf(r, df)), **said(r, c)}
def tp(vals, t, board):
    x, y = map(np.array, columns(t))
    r = abs(stats.ttest_rel(x, y).statistic)
    c = given(vals, crit_t(len(x) - 1, level(vals, board)))
    return {'t': (r, ''), 'Degrees of freedom': (len(x) - 1, ''), 'Critical value': (c, ''), **p_of(2 * stats.t.sf(r, len(x) - 1)), **said(r, c)}
def sign(r): return {'Correlation': 'positive' if r > 0 else 'negative' if r < 0 else 'none'}
def cor(vals, t, board):
    x, y = columns(t)
    r, p = stats.pearsonr(x, y)
    c = given(vals, crit_r(len(x) - 2, level(vals, board)))
    return {'r': (r, ''), 'Degrees of freedom': (len(x) - 2, ''), 'Critical value': (c, ''), **p_of(p), **sign(r), **said(r, c)}
def rank_sum(t):
    x, y = columns(t)
    return float(((stats.rankdata(x) - stats.rankdata(y)) ** 2).sum())
def spear(vals, t, board):
    n = len(t)
    r = 1 - 6 * rank_sum(t) / (n * (n * n - 1))
    c = given(vals, None) or crit_rs(n, level(vals, board))
    return {'rs': (r, ''), 'Number of pairs': (n, ''), 'Critical value': (c, ''), **sign(r), **said(r, c)}
def critical(vals, t, board):
    w, a = opt(vals, 'Test') or 'Chi', level(vals, board)
    c = crit_chi(val(vals, 'Degrees of freedom'), a) if w[0] == 'C' and w[1] == 'h' else crit_t(val(vals, 'Degrees of freedom'), a) if w[0] == 't' else \
        crit_r(val(vals, 'Number of pairs') - 2, a) if w[0] == 'C' else crit_rs(int(val(vals, 'Number of pairs')), a)
    s = val(vals, 'Your value')
    return {'Critical value': (c, ''), **(said(s, c) if s is not None else {})}
def pval(vals, t, board):
    """below the level: significant. Exactly on it: Pearson's guide (page 37) accepts the null hypothesis when P is the level or more"""
    p, a, w = val(vals, 'this value'), level(vals, board), (opt(vals, 'P is') or 'equal')[0]
    sig = p <= a if w == 'l' else False if w == 'm' else p < a
    return {'Result': 'significant' if sig else 'not significant', 'Null hypothesis': 'reject' if sig else 'accept'}
def percent(vals, t, board):
    r = equations('Percentage', vals)
    a = val(vals, 'Part') or r['Part'][0]
    b = val(vals, 'Whole') or r['Whole'][0]
    return {**r, **({'which is 1 in': (b / a, '')} if board == 'Edexcel' else {})}
def osmosis(vals, t, board):
    """a straight line between the two solutions either side of no change; nothing if there are more, or none"""
    q = [(float(c), (float(b) - float(a)) / float(a) * 100) for c, a, b in t]
    z = [c + (d - c) * p / (p - r) for (c, p), (d, r) in zip(q, q[1:]) if p * r < 0] + [c for c, p in q if p == 0]
    u = {'mol': 'mol dm-3', 'g': 'g dm-3', '%': '%', 'cells': 'per cm3', 'units': ''}[opt(vals, 'Concentrations in', 'mol')]
    sorted_ = all(c < d for (c, _), (d, _) in zip(q, q[1:]))
    return {**{'%% change at %s' % c[0].rstrip('0').rstrip('.') if '.' in c[0] else '%% change at %s' % c[0]: (p, '%') for c, (_, p) in zip(t, q)}, **({'No change at': (z[0], u)} if len(z) == 1 and sorted_ else {})}
def bars(vals, t, board):
    """bars from mean-k to mean+k; k is twice the SD if 1 SD is given and the bars have 2"""
    s = 'SD, 2 SD or SE of %s' if board == 'OCR' else 'SD or 2 SD of %s'
    k = 2 if 'bars of 2' in opt(vals, 'The question gives') else 1
    e = [(val(vals, 'Mean of ' + g) - k * val(vals, s % g), val(vals, 'Mean of ' + g) + k * val(vals, s % g)) for g in 'AB']
    return {'The bars': 'overlap' if max(x[0] for x in e) <= min(x[1] for x in e) else 'do not overlap', **{g: '%s to %s' % tuple('%.10g' % v for v in x) for g, x in zip('AB', e)}}
def which(vals, t, board):
    """n values in two groups: n-2; n pairs: n-1; n categories: n-1; ranks have none"""
    d, g = opt(vals, 'The data are'), opt(vals, 'The groups are') or ''
    n = val(vals, 'Categories or n') or val(vals, 'Values in all') or val(vals, 'Number of pairs')
    test, less = {'n': ('Chi-squared', 1), '2': ('Correlation coefficient (rs)', None), 'm': ("Student's t-test (%spaired)" % ('un' if g[:1] == 'd' else ''), 2 if g[:1] == 'd' else 1)}[d[0]]
    return {'Statistical test': test, **({'Degrees of freedom': (n - less, '')} if n and less else {})}
OWN = {'Calibration Line': calibration, 'Temperature, Q10': q10, 'Counting Cells': counting, 'Water Potential': water, "Fick's Law": fick, 'Index of Diversity': diversity, "Simpson's Index": diversity,
       'Mean and SD': mean_sd, 'Trophic Efficiency': efficiency, 'Transfer Efficiency': efficiency, 'Linked Genes': linked, 'Growth Rate Constant': kgrow, 'Chi-Squared Test': chi, 't-Test, Unpaired': tu,
       't-Test, Paired': tp, 'Correlation, r': cor, "Spearman's Rank": spear, 'Critical Values': critical, 'What P Means': pval, 'Percentage': percent,
       'Osmosis: % Change': osmosis, 'Do SD Bars Overlap?': bars, 'Which Test?': which}
def work_out(form, vals, table, board):
    return OWN[form](vals, table, board) if form in OWN else equations(form, vals)

# ---- the three ways to run it
def near(want, w):
    """the value as written is the one worked out, rounded to its places"""
    if isinstance(w, str): return want == w
    t, _, u = want.partition(' ')
    m, _, e = t.partition('e')
    last = 10.0 ** (int(e or 0) - len(m.partition('.')[2]))
    if '.' not in m and len(m.lstrip('-')) > 2: last *= 10 ** (len(m) - len(m.rstrip('0')))        # (18800: to the hundreds)
    return u == w[1] and abs(float(t) - w[0]) <= last * .5000001 + 1e-9 * abs(w[0])
def cases():
    from sci_bioind_cases import CASES
    bad = n = 0
    for form, vals, want, more in CASES:
        b = more['board']
        for board in [b] if isinstance(b, str) else b:
            w = work_out(form, vals, more.get('table'), board)
            for k, v in want.items():
                if form == 'Osmosis: % Change' and k not in w: print('?', k, list(w))
                n += 1
                if k not in w or not near(v, w[k]): bad += 1; print('DIFFERS', board, form, vals, k, v, w.get(k))
    print('%d values, %d differ' % (n, bad))
    return bad
def side_by_side(jobs):
    from concurrent.futures import ThreadPoolExecutor
    import sciplay
    def f(j):
        try: return sciplay.play(j[1], j[2], None, subject='Biology', board=j[0])
        except Exception as e: return {}, [], repr(e), []
    with ThreadPoolExecutor(int(os.environ.get('JOBS', 4))) as ex: return list(ex.map(f, jobs))
LEVELS = {'Edexcel': ['0.1', '0.05', '0.01'], 'OCR': ['10 % (P=0.1)', '5 % (P=0.05)', '2.5 % (P=0.025)', '2 % (P=0.02)', '1 % (P=0.01)', '0.5 % (P=0.005)']}
def sweep():
    """all rows of the boards' tables (OCR: chi-squared 1 to 30, 35, 40, 50, 100; t 1 to 15, 20, 30, 50, 100; both rs; r at Edexcel)"""
    jobs, want = [], []
    for board, lev in LEVELS.items():
        for l in lev:
            a = float(l.split()[0]) / (100 if board == 'OCR' else 1)
            for test, name, ns, f in (('Chi', 'Degrees of freedom', [*range(1, 31), 35, 40, 50, 100], crit_chi), ('t-test', 'Degrees of freedom', [*range(1, 31), 40, 50, 60, 100, 120], crit_t),
                                      ('Spearman', 'Number of pairs', range(4 if board == 'OCR' else 5, 61), crit_rs), ('Correlation', 'Number of pairs', range(3, 61), lambda n, a: crit_r(n - 2, a))):
                if test == 'Correlation' and board == 'OCR': continue
                for n in ns:
                    jobs.append((board, 'Critical Values', [('Test', test)] * (test != 'Chi') + [(name, str(n)), ('Significance level', l)]))
                    want.append((test, n, a, f(n, a) if test != 'Spearman' or a in (.1, .05, .02, .01) else None))
    bad = close = none = 0
    for j, (test, n, a, w), (ans, _, err, _) in zip(jobs, want, side_by_side(jobs)):
        g = ans.get('Critical value')
        if w is None or g is None:
            none += 1
            if (w is None) != (g is None) or not err: bad += 1; print('DIFFERS', j[0], test, n, a, 'says', g, err, 'worked out', w)
            continue
        if near(g, (w, '')): continue
        if test == 'Spearman' and n > 18 and abs(float(g) - w) < 6e-4: close += 1; print('  beside the series:', j[0], n, a, g, '%.5f' % w)
        else: bad += 1; print('DIFFERS', j[0], test, n, a, 'says', g, 'worked out', w)
    print('%d critical values, %d refused as they should be, %d of rs up to 0.0006 beside the series, %d differ' % (len(jobs), none, close, bad))
    return bad
def mend():
    """a wrong number in the table, then back to its cell and the right one; and the rows whose units are chosen at run time"""
    import sciplay
    T1 = [['23.1', '19.8'], ['25.4', '21.0'], ['22.7', '20.3'], ['26.0', '18.9']]
    T2 = [['315', '9'], ['108', '3'], ['101', '3'], ['32', '1']]
    T3 = [['12', '30'], ['15', '41'], ['9', '28'], ['20', '39'], ['17', '44'], ['11', '25']]
    T4 = [['24'], ['13'], ['7'], ['5']]
    T5 = [['0', '5.0', '5.6'], ['0.2', '5.1', '5.4'], ['0.4', '4.9', '4.75']]
    bad = n = 0
    def result(keys, board):
        return sciplay.play(form, (), None, subject='Biology', start=keys, board=board)[:3]
    for form, t, who in (('Chi-Squared Test', T2, LEVELS), ('t-Test, Unpaired', T1, LEVELS), ('t-Test, Paired', T1, LEVELS), ('Correlation, r', T3, ['Edexcel']), ("Spearman's Rank", T3, LEVELS),
                         ('Index of Diversity', T4, ['Edexcel']), ("Simpson's Index", T4, ['OCR']), ('Mean and SD', T4, LEVELS), ('Osmosis: % Change', T5, LEVELS)):
        for board in who:
            right = sciplay.play(form, (), t, subject='Biology', board=board)[:3]
            for i in range(len(t)):
                for j in range(len(t[0])):
                    for how in ('typed over', 'deleted first', 'far off'):
                        w = [list(r) for r in t]
                        w[i][j] = '7' if how == 'typed over' else '61' if how == 'deleted first' else '9999'
                        keys = sciplay.play(form, (), w, subject='Biology', board=board, run=False)
                        keys = keys + (['NEXTTAB', 'BACK'] if how == 'far off' else []) + ['UP'] * (len(t) - i) + ['RIGHT'] * j + (['DEL'] if how == 'deleted first' else []) + sciplay.num(t[i][j]) + ['EXE']
                        got = result(keys, board)
                        n += 1
                        if got[0] != right[0] or got[1] != right[1] or not got[0]: bad += 1; print('DIFFERS', board, form, 'row', i + 1, 'column', j + 1, how, got[0] or got[2], 'instead of', right[0])
    form = 'Growth Rate Constant'
    for vals, more, want in (([('Growth rate constant', '2.40')], (1, None), ('Generation time', 25, 'min')), ([], (1, '40'), ('Growth rate constant', 1.5, 'h-1')), ([], (0, '0.8'), ('Growth rate constant', 1.25, 'h-1')),
                             ([('Number at the start', '2.00e4'), ('Number at the end', '8.00e5'), ('Time counted in', 'minutes'), ('Time between', '180')], (1, None),
                              ('Generation time', .301 * 180 / math.log10(40) / 60, 'h'))):
        keys = sciplay.play(form, vals + [('Generation time', '')], None, subject='Biology', board='Edexcel', run=False) + ['RIGHT'] * more[0] + (sciplay.num(more[1]) + ['EXE'] if more[1] else [])
        got = result(keys, 'Edexcel')
        n += 1
        if not near(got[0].get(want[0], '0'), want[1:]): bad += 1; print('DIFFERS', form, vals, more, got[0] or got[2], want)
    print('%d played, %d differ' % (n, bad))
    return bad
if __name__ == '__main__': sys.exit(1 if {'--sweep': sweep, '--mend': mend}.get(sys.argv[1] if len(sys.argv) > 1 else '', cases)() else 0)
