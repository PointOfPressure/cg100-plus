#!/usr/bin/env python3
"""The independent check of Physics for Edexcel (9PH0) and OCR A (H556): works out what sci_physind_cases.py expects. By somebody who didn't build the
forms: nothing here is taken from CG100+'s output, from sci_phys.c's numbers or from v210phys_check.py.
    tests/v210physind_check.py              every expected value in sci_physind_cases.py against the one worked out here
    tests/v210physind_check.py --write      writes the worked-out part of sci_physind_cases.py again (between its two marks)
law(boards, form, options, rows): a law with each of its quantities as the unknown in turn. A row is key=(name on the form, value as typed with its
unit, how it follows from the others in SI units). The typed values are rounded from one true set, so each unknown must come out within 2 % of what
was typed for it: a slip in a formula here, or a wrong power of ten in a typed value, stops the script.
one(boards, form, values, {answer: (value in SI, unit, figures) or its text}, ...): a single question. More: see sci_chem_cases.py."""
import os, re, sys
from fractions import Fraction
from math import pi, sin, cos, tan, asin, acos, atan, atan2, sqrt, exp, log, log10, hypot, radians, degrees
E, O, B = 'Edexcel', 'OCR', ('Edexcel', 'OCR')
class K:                                        # both sheets have these: Edexcel's list Issue 3 (P57019RRA, November 2022) page 3 = the booklet given out with
    g, c, h, e, G, eps, kB, SB, me = 9.81, 3.00e8, 6.63e-34, 1.60e-19, 6.67e-11, 8.85e-12, 1.38e-23, 5.67e-8, 9.11e-31     # 9PH0/01 in May 2026; OCR's CST992, 2025, page 2
class KE(K): b, mp, u, kC, wien = 'Edexcel', 1.67e-27, 1.66e-27, 8.99e9, 2.898e-3       # page 3; Wien page 6. No neutron, alpha, R, NA, parsec, light year on it
class KO(K): b, mp, mn, ma, u, R, NA, ly, pc, year = 'OCR', 1.673e-27, 1.675e-27, 6.646e-27, 1.661e-27, 8.31, 6.02e23, 9.5e15, 3.1e16, 3.16e7    # pages 2, 3
S = {E: KE, O: KO}
# units, from their definitions. The board's own: u, ly, pc, year (Edexcel's sheet has none of the last three: 365.25 days, IAU's 3.0857e16 m, c x that year)
PRE = {'k': 1e3, 'M': 1e6, 'G': 1e9, 'T': 1e12, 'm': 1e-3, '\xb5': 1e-6, 'n': 1e-9, 'p': 1e-12, 'f': 1e-15, 'c': 1e-2, 'd': 1e-1}
UNIT = {'m': 1, 'g': 1e-3, 's': 1, 'N': 1, 'J': 1, 'W': 1, 'Pa': 1, 'V': 1, 'A': 1, 'ohm': 1, 'C': 1, 'F': 1, 'T': 1, 'Hz': 1, 'K': 1, 'mol': 1, 'Bq': 1, 'D': 1, 'rad': 1, 'eV': 1.60e-19, 'min': 60,
        'h': 3600, 'days': 86400, 'day': 86400, 'tonnes': 1000, '\xb0': pi / 180, 'arcsec': pi / 180 / 3600, 'e': 1.60e-19, '%': .01, 'AU': 1.5e11, 'atm': 101325, 'c': 3e8, 'mph': 1609.344 / 3600, 'rev': 2 * pi, 'p': 1, 'pounds': 100, 'per': 1}
def factor(u, b):
    own = {'u': S[b].u, 'years': 3.16e7 if b == O else 365.25 * 86400, 'ly': 9.5e15 if b == O else 9.46e15, 'pc': 3.1e16 if b == O else 3.0857e16}
    own['year'] = own['years']; own['Mpc'] = 1e6 * own['pc']; own['kpc'] = 1e3 * own['pc']
    if not u or u in ('(0 to 1)', 'turns'): return 1
    if u == 'MeV/c2': return 1e6 * K.e / K.c ** 2
    if u == 'GeV/c2': return 1e9 * K.e / K.c ** 2
    if u == 'per mm': return 1e3
    if u == 'per cm': return 1e2
    if u == 'pi rad': return pi
    if u == 'kW h': return 3.6e6
    if u in own: return own[u]
    x = 1
    for w in u.split():
        m = re.match(r'(.*?)(-?\d)?$', w); w, p = m.group(1), int(m.group(2) or 1)
        x *= (own[w] if w in own else UNIT[w] if w in UNIT else PRE[w[0]] * UNIT[w[1:]]) ** p
    return x
def si(typed, b):
    n, _, u = typed.partition(' ')
    if u == '\xb0C': return float(n) + 273
    return float(n) * factor(u, b)
def text(v, unit, sf, b):
    x = v - 273 if unit == '\xb0C' else v / factor(unit, b)
    x *= 1 + 1e-12                              # a half goes up
    return ('%.*e %s' % (sf - 1, x, unit)).strip()
BAD, OUT = [], []                                        # (form, values, want, more)
def one(boards, form, vals, want, sf=3, **more):
    for b in (boards,) if isinstance(boards, str) else boards:
        w = {}
        f = want(S[b]) if callable(want) else want
        for a, v in f.items(): w[a] = v if isinstance(v, str) else text(v[0], v[1], v[2] if len(v) > 2 else sf, b)
        m = {k: v(S[b]) if callable(v) else of(v, b) for k, v in more.items()}
        OUT.append((of(form, b), of(vals, b), w, dict(m, board=b)))
class V(dict):
    __getattr__ = dict.__getitem__
def of(x, b): return x[b] if isinstance(x, dict) and set(x) <= {E, O} else x      # a name that differs: {E: .., O: ..}
def law(boards, form, opts, sf=3, given='', near=.02, only=None, work=None, **rows):
    """each row with a function is the unknown once; only= the keys to ask for; given: values typed every time and in no equation here"""
    for b in (boards,) if isinstance(boards, str) else boards:
        form_, opts_, given_ = of(form, b), of(opts, b), of(given, b)
        rows_ = {k: (of(r[0], b),) + tuple(r[1:]) for k, r in rows.items()}
        v = V({k: si(r[1], b) for k, r in rows_.items()}); v['K'] = S[b]
        for k, r in rows_.items():
            if len(r) < 3 or (only and k not in only): continue
            x = r[2](v)
            if abs(x - v[k]) > near * abs(v[k]): BAD.append('%s %s: %s worked out as %g, typed as %g' % (b, form_, r[0], x, v[k]))
            unit = r[1].partition(' ')[2]
            need = [q for q in rows_ if q != k and (len(r) < 4 or q in r[3])]
            vals = '; '.join([t for t in (opts_, given_) if t] + ['%s=%s' % (rows_[q][0], rows_[q][1]) if q in need else '%s= %s' % (r[0], unit) for q in rows_ if (q in need or q == k and unit)])
            OUT.append((form_, vals, {r[0]: text(x, unit, sf, b)}, dict(board=b, **({'work': work} if work else {}))))
def table(boards, form, vals, rows, want, sf=3, **more): one(boards, form, vals, want, sf, table=rows, **more)
def no(boards, form, vals, **more):             # must be refused: no answer, a sentence instead
    for b in (boards,) if isinstance(boards, str) else boards: OUT.append((of(form, b), of(vals, b), None, dict({k: of(v, b) for k, v in more.items()}, board=b)))
root2 = sqrt(2)
def solve(f, a, b):                             # f=0 between a and b, by halving
    for _ in range(300):
        m = (a + b) / 2
        if (f(a) <= 0) == (f(m) <= 0): a = m
        else: b = m
    return (a + b) / 2


# ---------------------------------------------------------------- Practical skills
u = '% Uncertainty'
one(E, u, 'Value=2.45; Resolution=0.1; Its uncertainty is=half the', {'Uncertainty (\xb1)': '0.05', 'Percentage uncertainty': '2.0 %', 'Smallest it can be': '2.40', 'Largest it can be': '2.50'})     # 0.05/2.45=2.04 %
one(E, u, 'Value=12.7; Resolution=0.2', {'Uncertainty (\xb1)': '0.10', 'Percentage uncertainty': '0.79 %'}, bad='Value=12.7; Resolution=-0.2', zero='Value=0; Resolution=0.2', miss='Value=12.7')    # Edexcel starts with half
one(O, u, 'Value=12.7; Resolution=0.2', {'Uncertainty (\xb1)': '0.20', 'Percentage uncertainty': '1.6 %'}, bad='Value=12.7; Resolution=-0.2', zero='Value=0; Resolution=0.2', miss='Value=12.7')      # OCR with the whole one: 1.575
one(B, u, 'Value=183; Resolution=1; Its uncertainty is=half of it at', {'Uncertainty (\xb1)': '1.0', 'Percentage uncertainty': '0.55 %'})                                                        # two ends, half a mm each
one(B, u, 'Value=9.60; Uncertainty=0.20; Accepted=9.81', {'Percentage uncertainty': '2.1 %', 'Percentage difference': '2.14 %'})                      # 2.083; .21/9.81=2.141
one(B, u, 'Value=-5.00; Uncertainty=0.25', {'Percentage uncertainty': '5.0 %'})
one(B, u, 'Value=4.00; Percentage uncertainty=2.50', {'Uncertainty (\xb1)': '0.100'})
one(O, u, 'Value=0.560; Resolution=0.001; Its uncertainty is=the whole', {'Uncertainty (\xb1)': '0.0010', 'Percentage uncertainty': '0.18 %'})
one(E, u, 'Value=1.62; Uncertainty=0.03; Accepted=1.60', {'Smallest it can be': '1.59', 'Largest it can be': '1.65', 'Percentage difference': '1.25 %'})
mr = 'Mean of Readings'
table(E, mr, 'Resolution=1', [['64'], ['64'], ['64']], {'Mean': '64', 'Uncertainty (\xb1)': '0.5', 'Percentage uncertainty': '0.78 %'}, miss=[['64']])
table(O, mr, 'Resolution=1', [['64'], ['64'], ['64']], {'Mean': '64', 'Uncertainty (\xb1)': '1', 'Percentage uncertainty': '1.6 %'}, miss=[['64']])
table(E, mr, 'Uncertainty=half', [['66'], ['65'], ['61']], {'Mean': '64', 'Uncertainty (\xb1)': '2.5', 'Percentage uncertainty': '3.9 %'})
table(E, mr, 'Uncertainty=the furthest', [['66'], ['65'], ['61']], {'Mean': '64', 'Uncertainty (\xb1)': '3.0', 'Percentage uncertainty': '4.7 %'})
table(E, mr, 'Resolution=0.01; Uncertainty=the furthest', [['0.52'], ['0.54'], ['0.59'], ['0.55']], {'Mean': '0.55', 'Uncertainty (\xb1)': '0.040', 'Percentage uncertainty': '7.3 %'})
table(E, mr, 'Resolution=0.2', [['3.4'], ['3.4'], ['3.4'], ['3.4']], {'Mean': '3.4', 'Uncertainty (\xb1)': '0.10', 'Percentage uncertainty': '2.9 %'})
table(E, mr, 'Uncertainty=the furthest', [['-2.0'], ['-3.0'], ['-7.0']], {'Mean': '-4.0', 'Uncertainty (\xb1)': '3.0', 'Percentage uncertainty': '75 %'})
co = 'Combine Uncertainties'
table(B, co, 'The values=added; Number=0.5', [['25.4', '0.1', '', ''], ['22.6', '0.1', '', '-1']], {'Result': '1.40', 'Uncertainty (\xb1)': '0.10', 'Percentage uncertainty': '7.1 %'}, bad=[['25.4', '-0.1', '', ''], ['22.6', '0.1', '', '-1']])     # a tube's wall
table(B, co, 'The values=added; Number=2', [['3.50', '0.05', '', ''], ['1.25', '0.02', '', '']], {'Result': '9.50', 'Uncertainty (\xb1)': '0.14', 'Percentage uncertainty': '1.5 %'})
table(B, co, 'The values=added; Number=-2', [['3.50', '0.05', '', ''], ['1.25', '0.02', '', '']], {'Result': '-9.50', 'Uncertainty (\xb1)': '0.14', 'Percentage uncertainty': '1.5 %'})
table(B, co, 'The values=added; Number=0.25', [['8.00', '', '1', ''], ['4.00', '', '2', '-1']], {'Result': '1.00', 'Uncertainty (\xb1)': '0.040', 'Percentage uncertainty': '4.0 %'})
table(B, co, 'The values=added', [['100', '1', '', ''], ['40', '1', '', '-1'], ['10', '0.5', '', '-1']], {'Result': '50.0', 'Uncertainty (\xb1)': '2.5', 'Percentage uncertainty': '5.0 %'})
table(B, co, 'Number=3', [['2.00', '0.04', '', '2'], ['4.00', '0.1', '', '-1']], {'Result': '3.00', 'Percentage uncertainty': '6.5 %', 'Uncertainty (\xb1)': '0.20'})                       # 2x2+2.5; .195
g_ = 'Gradient of a Graph'
one(O, g_, 'x of point 1=0; y of point 1=1.52; x of point 2=2.00; y of point 2=0.720; Worst line\'s gradient=-0.430; Worst line\'s intercept=1.57', {'Gradient': '-0.400', "Gradient's uncertainty": '0.030', 'Percentage uncertainty': '7.50 %', 'Intercept on y': '1.52', "Intercept's uncertainty": '0.050', 'Percentage of it': '3.29 %'})
one(O, g_, 'x of point 1=1.00; y of point 1=5.00; x of point 2=6.00; y of point 2=25.0; Worst line\'s intercept=1.40', {'Gradient': '4.00', 'Intercept on y': '1.00', "Intercept's uncertainty": '0.40', 'Percentage of it': '40 %'})
one(O, g_, 'Gradient=2.50; Intercept on y=-3.00; Worst line\'s intercept=-3.60; Worst line\'s gradient=2.80', {"Intercept's uncertainty": '0.60', 'Percentage of it': '20 %', "Gradient's uncertainty": '0.30', 'Percentage uncertainty': '12 %'})
one(O, g_, 'x of point 1=2.00; y of point 1=10.0; x of point 2=12.0; y of point 2=-10.0; Worst line\'s intercept=13.0', {'Gradient': '-2.00', 'Intercept on y': '14.0', "Intercept's uncertainty": '1.0', 'Percentage of it': '7.14 %'})
one(O, g_, 'Gradient=0.800; Intercept on y=0.250; Worst line\'s intercept=0.200', {"Intercept's uncertainty": '0.050', 'Percentage of it': '20 %'})
one(B, g_, 'x of point 1=1.0; y of point 1=8.0; x of point 2=5.0; y of point 2=2.0', {'Gradient': '-1.5', 'Intercept on y': '9.5', 'Meets the x axis at': '6.3'}, bad='x of point 1=1.0; y of point 1=8.0; x of point 2=1.0; y of point 2=2.0')

gm = 'Graphs: Mechanics'
law(B, gm, 'Graph=s against', m=('Gradient', '4.88 m s-2', lambda v: v.a / 2), a=('Acceleration', '9.76 m s-2', lambda v: 2 * v.m))                 # s=at2/2
law(B, gm, 'Graph=s against', m=('Gradient', '81.5 cm s-2', lambda v: v.a / 2), a=('Acceleration', '1.63 m s-2', lambda v: 2 * v.m))
one(B, gm, 'Graph=s against; Gradient=0.810', {'Acceleration': (1.62, 'm s-2')}, bad='Graph=s against; Gradient=-4.9', zero='Graph=s against; Gradient=0', miss='Graph=s against')
law(B, gm, 'Graph=v2 against', m=('Gradient', '19.6 m s-2', lambda v: 2 * v.a), a=('Acceleration', '9.80 m s-2', lambda v: v.m / 2))                # v2=2as
law(B, gm, 'Graph=v2 against', m=('Gradient', '326 cm s-2', lambda v: 2 * v.a), a=('Acceleration', '1.63 m s-2', lambda v: v.m / 2))
one(B, gm, 'Graph=v2 against; Gradient=5.00', {'Acceleration': (2.5, 'm s-2')}, bad='Graph=v2 against; Gradient=-5')
stiff = {E: 'Stiffness k', O: 'Force constant k'}
for a, b in (('25.0 N m-1', '25.0 N m-1'), ('0.480 N mm-1', '480 N m-1'), ('3.20 N cm-1', '0.320 kN m-1')): law(B, gm, 'Graph=F against', m=('Gradient', a, lambda v: v.k), k=(stiff, b, lambda v: v.m))
for a, b in (('2.05e11 Pa', '205 GPa'), ('1.30e5 MPa', '130 GPa'), ('3.10 GPa', '3.10e9 Pa')): law(B, gm, 'Graph=stress', m=('Gradient', a, lambda v: v.k), k=('Young modulus', b, lambda v: v.m))
law(B, gm, 'Graph=T2 against l', m=('Gradient', '4.02 s2 m-1', lambda v: 4 * pi * pi / v.g), g=('g', '9.82 N kg-1', lambda v: 4 * pi * pi / v.m))
law(B, gm, 'Graph=T2 against l', m=('Gradient', '0.243 s2 cm-1', lambda v: 4 * pi * pi / v.g), g=('g', '1.62 N kg-1', lambda v: 4 * pi * pi / v.m))
one(B, gm, 'Graph=T2 against l; Gradient=10.6', {'g': (4 * pi ** 2 / 10.6, 'N kg-1')}, bad='Graph=T2 against l; Gradient=-4', zero='Graph=T2 against l; Gradient=0')
law(B, gm, 'Graph=T2 against m', m=('Gradient', '1.58 s2 kg-1', lambda v: 4 * pi * pi / v.k), k=(stiff, '25.0 N m-1', lambda v: 4 * pi * pi / v.m))
law(B, gm, 'Graph=T2 against m', m=('Gradient', '0.00132 s2 g-1', lambda v: 4 * pi * pi / v.k), k=(stiff, '0.299 N cm-1', lambda v: 4 * pi * pi / v.m))
one(B, gm, 'Graph=T2 against m; Gradient=0.658', lambda K: {of(stiff, K.b): (4 * pi ** 2 / .658, 'N m-1')})
balls = dict(m=('Gradient', '9330 m-1 s-1', lambda v: 2 * 9.81 * (v.s - v.f) / 9 / v.e), s=('Density of the balls', '7800 kg m-3', lambda v: v.f + 9 * v.e * v.m / 2 / 9.81), f=('Density of the liquid', '1260 kg m-3', lambda v: v.s - 9 * v.e * v.m / 2 / 9.81), e=('Viscosity', '1.53 Pa s', lambda v: 2 * 9.81 * (v.s - v.f) / 9 / v.m))
law(B, gm, 'Graph=v against', near=.03, **balls)
law(B, gm, 'Graph=v against', near=.03, m=('Gradient', '56.0 mm-1 s-1', balls['m'][2]), s=('Density of the balls', '2.50 g cm-3', balls['s'][2]), f=('Density of the liquid', '1.05 g cm-3', balls['f'][2], 'mse'), e=('Viscosity', '56.4 mPa s', balls['e'][2]))
one(B, gm, 'Graph=v against; Gradient=9330; Density of the balls=7800; Density of the liquid=1260; g=1.62', {'Viscosity': (2 * 1.62 * 6540 / 9 / 9330, 'Pa s')}, bad='Graph=v against; Gradient=9330; Density of the balls=900; Density of the liquid=1260', miss='Graph=v against; Gradient=9330; Density of the balls=7800')

ge = 'Graphs: Circuits'
w1 = dict(m=('Gradient', '6.80 ohm m-1', lambda v: v.r / (pi * v.d ** 2 / 4)), d=('Diameter of the wire', '0.300 mm', lambda v: sqrt(4 * v.r / v.m / pi)), r=('Resistivity', '4.81e-7 ohm m', lambda v: v.m * pi * v.d ** 2 / 4))
law(B, ge, 'Graph=R against', **w1)
law(B, ge, 'Graph=R against', m=('Gradient', '0.0865 ohm cm-1', w1['m'][2]), d=('Diameter of the wire', '0.0500 cm', w1['d'][2]), r=('Resistivity', '1.70e-6 ohm m', w1['r'][2]))
w2 = dict(m=('Gradient', '2.45 ohm m-1', lambda v: v.r / v.A), A=('or its area', '0.200 mm2', lambda v: v.r / v.m), r=('Resistivity', '4.90e-7 ohm m', lambda v: v.m * v.A))
law(B, ge, 'Graph=R against', **w2)
law(B, ge, 'Graph=R against', m=('Gradient', '1.10e-3 ohm mm-1', w2['m'][2]), A=('or its area', '1.00e-6 m2', w2['A'][2]), r=('Resistivity', '1.10e-6 ohm m', w2['r'][2]))
one(B, ge, 'Graph=V against; Gradient=-0.85; Intercept=1.52', lambda K: {'Internal resistance': (.85, 'ohm', 2), 'Emf': (1.52, 'V')}, zero='Graph=V against; Gradient=0; Intercept=0', miss='Graph=V against', bad='Graph=V against; Gradient=-0.85; Intercept=-1.52')
one(B, ge, 'Graph=V against; Gradient=-0.00230 V mA-1; Intercept=9120 mV; Emf= mV', {'Internal resistance': (2.30, 'ohm'), 'Emf': (9.12, 'mV')})
one(B, ge, 'Graph=V against; Gradient=-1.20; Internal resistance= mohm', {'Internal resistance': (1.2, 'mohm')})
one(B, ge, 'Graph=V against; Gradient=-0.500; Intercept=6.00', {'Internal resistance': (.5, 'ohm'), 'Emf': (6, 'V')})
one(B, ge, 'Graph=V against; Intercept=1.48', {'Emf': (1.48, 'V')})
one(B, ge, 'Graph=ln V; Gradient=-0.0213; Resistance=100 kohm', {'Time constant': (1 / .0213, 's'), 'Capacitance': (1 / .0213 / 1e5, '\xb5F')}, zero='Graph=ln V; Gradient=0', miss='Graph=ln V; Resistance=100', bad='Graph=ln V; Gradient=-0.02; Resistance=-5')
one(B, ge, 'Graph=ln V; Gradient=-0.0213; Capacitance=470 \xb5F', {'Resistance': (1 / .0213 / 470e-6, 'ohm')})
one(B, ge, 'Graph=ln V; Gradient=-1.25 min-1', {'Time constant': (48, 's')})
one(B, ge, 'Graph=ln V; Gradient=-0.200 ms-1; Resistance=2.20 kohm; Capacitance= nF', {'Time constant': (.005, 's'), 'Capacitance': (.005 / 2200, 'nF')})
one(B, ge, 'Graph=ln V; Gradient=-0.0500; Capacitance=1.00 mF; Resistance= kohm', {'Time constant': (20, 's'), 'Resistance': (2e4, 'kohm')})

gw = 'Graphs: Waves'
for a, b in (('32.0 m s-1', '64.0 m s-1'), ('171 Hz m', '342 m s-1'), ('55.0 Hz m', '0.110 km s-1')): law(B, gw, 'Graph=f against', m=('Gradient', a, lambda v: v.v / 2), v=('Wave speed', b, lambda v: 2 * v.m))
t1 = dict(m=('Gradient', '250 Hz2 N-1', lambda v: 1 / (4 * v.l ** 2 * v.u)), l=('Length of the string', '1.00 m', lambda v: sqrt(1 / (4 * v.m * v.u))), u=('Mass per length', '1.00e-3 kg m-1', lambda v: 1 / (4 * v.l ** 2 * v.m)))
law(B, gw, 'Graph=f2', **t1)
law(B, gw, 'Graph=f2', m=('Gradient', '1190 Hz2 N-1', t1['m'][2]), l=('Length of the string', '60.0 cm', t1['l'][2]), u=('Mass per length', '0.584 g m-1', t1['u'][2]))
sl = dict(o=('Gradient', '0.180', lambda v: v.L * v.N), N=('Lines of the grating', '300 per mm', lambda v: v.o / v.L), L=('Wavelength', '600 nm', lambda v: v.o / v.N))
law(B, gw, 'Graph=sin', **sl)
law(B, gw, 'Graph=sin', o=('Gradient', '0.0650', sl['o'][2]), N=('Lines of the grating', '1000 per cm', sl['N'][2]), L=('Wavelength', '6.50e-7 m', sl['L'][2]))
law(B, gw, 'Graph=sin', o=('Gradient', '0.316', lambda v: v.L / v.d), d=('or slit spacing d', '2.00e-6 m', lambda v: v.L / v.o), L=('Wavelength', '632 nm', lambda v: v.o * v.d))
one(B, gw, 'Graph=sin; Gradient=0.325; Lines=500', {'Wavelength': (650e-9, 'nm')}, bad='Graph=sin; Gradient=1.2; Lines=500', zero='Graph=sin; Gradient=0; Lines=500', miss='Graph=sin; Gradient=0.3')
fr = dict(p=('Gradient', '1.30e-3 m m-1', lambda v: v.L / v.a), a=('Slit separation', '0.500 mm', lambda v: v.L / v.p), L=('Wavelength', '650 nm', lambda v: v.p * v.a))
frg = {E: 'Graph=w against', O: 'Graph=x against'}
law(B, gw, frg, **fr)
law(B, gw, frg, p=('Gradient', '2.12 mm m-1', fr['p'][2]), a=('Slit separation', '0.0250 cm', fr['a'][2]), L=('Wavelength', '530 nm', fr['L'][2]))
law(B, gw, 'Graph=V against', q=('Gradient', '1.24e-6 V m', lambda v: v.h * 3e8 / 1.6e-19), h=('Planck constant h', '6.61e-34 J s', lambda v: v.q * 1.6e-19 / 3e8))
law(B, gw, 'Graph=V against', q=('Gradient', '1210 V nm', lambda v: v.h * 3e8 / 1.6e-19), h=('Planck constant h', '6.45e-34 J s', lambda v: v.q * 1.6e-19 / 3e8))
one(B, gw, 'Graph=V against; Gradient=1.18e-6', {'Planck constant h': (1.18e-6 * 1.6e-19 / 3e8, 'J s')}, bad='Graph=V against; Gradient=-1.2e-6', zero='Graph=V against; Gradient=0', miss='Graph=V against')
pe = {E: 'Graph=1/2mv2', O: 'Graph=KE(max)'}
one(B, gw, {b: pe[b] + ' against; Gradient=6.70e-34; Intercept=-2.28' for b in B}, {'Planck constant h': (6.7e-34, 'J s'), 'Work function phi': (2.28 * 1.6e-19, 'eV')}, bad={b: pe[b] + '; Gradient=-6.6e-34; Intercept=-2.28' for b in B}, miss=pe)
one(B, gw, {b: pe[b] + '; Gradient=6.55e-34; Intercept=-3.65e-19 J; Work function= J' for b in B}, {'Planck constant h': (6.55e-34, 'J s'), 'Work function phi': (3.65e-19, 'J')})
one(B, gw, {b: pe[b] + '; Gradient=6.55e-34; Intercept=-3.65e-19 J' for b in B}, {'Work function phi': (3.65e-19, 'eV')})
one(B, gw, {b: pe[b] + '; Intercept=-4.30; Work function= J' for b in B}, {'Work function phi': (4.3 * 1.6e-19, 'J')})
one(B, gw, {b: pe[b] + '; Gradient=6.90e-34' for b in B}, {'Planck constant h': (6.9e-34, 'J s')})

gn = 'Graphs: Gas and Decay'
gas = dict(m=('Gradient', '2500 Pa m3', lambda v: v.N * 1.38e-23 * v.T), T=('Temperature of the gas', '293 K', lambda v: v.m / 1.38e-23 / v.N), N=('Number of molecules', '6.18e23', lambda v: v.m / 1.38e-23 / v.T))
law(B, gn, 'Graph=p against 1/V', **gas)
law(B, gn, 'Graph=p against 1/V', m=('Gradient', '5.20 kPa cm3', gas['m'][2]), T=('Temperature of the gas', '21.0 \xb0C', gas['T'][2]), N=('Number of molecules', '1.28e18', gas['N'][2]))
law(O, gn, 'Graph=p against 1/V', m=('Gradient', '3.40 kPa m3', lambda v: v.n * 8.31 * v.T), T=('Temperature of the gas', '300 K', lambda v: v.m / 8.31 / v.n), n=('Moles', '1.36 mol', lambda v: v.m / 8.31 / v.T))
az = 'Graph=p against \xb0C'
one(B, gn, az + '; Gradient=366; Pressure at 0=1.00e5', {'Absolute zero': (-1e5 / 366 + 273, '\xb0C')}, bad=az + '; Gradient=-366; Pressure at 0=1.00e5', miss=az + '; Gradient=366', zero=az + '; Gradient=0; Pressure at 0=1.00e5')
one(B, gn, az + '; Gradient=0.352 kPa \xb0C-1; Pressure at 0=98.0 kPa', {'Absolute zero': (-98 / .352 + 273, '\xb0C')})
one(B, gn, az + '; Gradient=0.352 kPa \xb0C-1; Pressure at 0=0.967 atm', {'Absolute zero': (-.967 * 101.325 / .352 + 273, '\xb0C')})
one(B, gn, az + '; Gradient=412; Pressure at 0=1.10e5', {'Absolute zero': (-110000 / 412 + 273, '\xb0C')})
one(B, gn, az + '; Gradient=245; Pressure at 0=70.0 kPa', {'Absolute zero': (-7e4 / 245 + 273, '\xb0C')})
one(B, gn, 'Graph=ln A; Gradient=-0.0462', {'Decay constant': (.0462, 's-1'), 'Half-life': (log(2) / .0462, 's')}, zero='Graph=ln A; Gradient=0', miss='Graph=ln A')
one(B, gn, 'Graph=ln A; Gradient=-0.0250 h-1; Half-life= h', {'Half-life': (log(2) / .025 * 3600, 'h'), 'Decay constant': (.025 / 3600, 's-1')})
one(B, gn, 'Graph=ln A; Gradient=-0.0862 day-1; Half-life= days', {'Half-life': (log(2) / .0862 * 86400, 'days')})
one(B, gn, 'Graph=ln A; Gradient=-1.21e-4 year-1; Half-life= years', lambda K: {'Half-life': (log(2) / 1.21e-4 * factor('years', K.b), 'years')})
one(B, gn, 'Graph=ln A; Gradient=-0.300 min-1; Half-life= min; Decay constant= min-1', {'Half-life': (log(2) / .3 * 60, 'min'), 'Decay constant': (.3 / 60, 'min-1')})
mu = {E: 'Absorption coeff. \xb5', O: 'Attenuation coeff. \xb5'}
for grad, un, halfun in ((-52.0, 'm-1', 'mm'), (-0.462, 'cm-1', 'cm'), (-0.0610, 'mm-1', 'mm'), (-131, 'm-1', 'm'), (-1.40, 'cm-1', 'mm')):
    one(B, gn, 'Graph=ln count; Gradient=%#.3g %s; Thickness that halves it= %s' % (grad, un, halfun), lambda K: {of(mu, K.b): (-grad * factor(un, K.b), 'm-1'), 'Thickness that halves it': (log(2) / -grad / factor(un, K.b), halfun)}, **(dict(zero='Graph=ln count; Gradient=0', miss='Graph=ln count') if un == 'm-1' else {}))
for H in ('70.0', '67.4', '2.30e-18 s-1', '55.0', '500'):
    one(B, gn, 'Graph=v against; Gradient=' + H, lambda K: {'Hubble constant': (si(H if ' ' in H else H + ' km s-1 Mpc-1', K.b), 'km s-1 Mpc-1'), 'Age of the Universe': (1 / si(H if ' ' in H else H + ' km s-1 Mpc-1', K.b), 'years')}, **(dict(zero='Graph=v against; Gradient=0', miss='Graph=v against', bad='Graph=v against; Gradient=-70') if H == '70.0' else {}))
for grad, cm in (('2.97e-19', 1.99e30), ('9.90e-14', 5.98e24), ('3.11e-16', 1.90e27)): law(B, gn, 'Graph=T2 against r3', r=('Gradient', grad + ' s2 m-3', lambda v: 4 * pi ** 2 / 6.67e-11 / v.M), M=('Central mass', ('%.2e kg' % cm).replace('+', ''), lambda v: 4 * pi ** 2 / 6.67e-11 / v.r))

bu = 'Base Units'
for v, a, same in (('1st unit=N; times the 2nd=m; times the 3rd=kg; 3rd, to=-1', 'm2 s-2', None), ('1st unit=V; times the 2nd=m; 2nd, to=-1', 'kg m s-3 A-1', None), ('1st unit=Pa; times the 2nd=s', 'kg m-1 s-1', None), ('1st unit=ohm; times the 2nd=m', 'kg m3 s-3 A-2', None),
        ('1st unit=N; times the 2nd=m; 2nd, to=2; times the 3rd=kg; 3rd, to=-2', 'kg-1 m3 s-2', None), ('1st unit=ohm; times the 2nd=F', 's', 's'), ('1st unit=T; times the 2nd=A; times the 3rd=m', 'kg m s-2', 'N'), ('1st unit=J; times the 2nd=s; 2nd, to=-1', 'kg m2 s-3', 'W'),
        ('1st unit=J; times the 2nd=C; 2nd, to=-1', 'kg m2 s-3 A-1', 'V'), ('1st unit=T; times the 2nd=m; 2nd, to=2', 'kg m2 s-2 A-1', 'Wb'), ('1st unit=s; 1st, to=-1', 's-1', 'Hz'), ('1st unit=J; times the 2nd=kg; 2nd, to=-1; times the 3rd=K; 3rd, to=-1', 'm2 s-2 K-1', None),
        ('1st unit=W; times the 2nd=m; 2nd, to=-2; times the 3rd=K; 3rd, to=-4', 'kg s-3 K-4', None), ('1st unit=F; times the 2nd=m; 2nd, to=-1', 'kg-1 m-3 s4 A2', None), ('1st unit=C; times the 2nd=V; times the 3rd=J; 3rd, to=-1', 'none: it is a number', None), ('1st unit=J; times the 2nd=mol; 2nd, to=-1; times the 3rd=K; 3rd, to=-1', 'kg m2 s-2 K-1 mol-1', None)):
    one(B, bu, v, dict({'Base units': a}, **({'The same as': same} if same and len(same) and same != 's' else {})), miss='1st, to=2', bad='1st unit=N; 1st, to=2.5')

# ---------------------------------------------------------------- Waves
sw = 'Stationary Waves'
law(O, sw, 'It is=string', given='Harmonic=1', l=('Length', '0.640 m', lambda v: v.w / 2), w=('Wavelength', '1.28 m', lambda v: 2 * v.l))
law(O, sw, 'It is=string; Harmonic=3', l=('Length', '1.20 m', lambda v: 3 * v.v / 2 / v.f), f=('Frequency', '150 Hz', lambda v: 3 * v.v / 2 / v.l), v=('Wave speed', '120 m s-1', lambda v: 2 * v.l * v.f / 3))
closed = dict(l=('Length', '0.850 m', lambda v: v.v / 4 / v.f), f=('Frequency', '100 Hz', lambda v: v.v / 4 / v.l), v=('Wave speed', '340 m s-1', lambda v: 4 * v.l * v.f))
law(O, sw, 'It is=tube, one end; Harmonic=1', **closed)
law(O, sw, 'It is=tube, one end; Harmonic=5', l=('Length', '85.0 cm', lambda v: 5 * v.v / 4 / v.f), f=('Frequency', '0.500 kHz', lambda v: 5 * v.v / 4 / v.l), v=('Wave speed', '340 m s-1', lambda v: 4 * v.l * v.f / 5))
one(O, sw, 'It is=tube, one end; Harmonic=3; Length=0.600; Wave speed=340', {'Wavelength': (.8, 'm'), 'Node to next node': (.4, 'm'), 'Frequency': (425, 'Hz')}, bad='It is=tube, one end; Harmonic=2; Length=0.600; Wave speed=340', zero='Length')       # a closed tube has no even one
no(O, sw, 'It is=tube, one end; Harmonic=4; Length=0.600', bad='It is=tube, one end; Harmonic=4; Length=0.600'); no(O, sw, 'It is=string; Harmonic=1.5; Length=0.600', bad='It is=string; Harmonic=1.5; Length=0.600'); no(O, sw, 'It is=string; Harmonic=0; Length=0.600', bad='It is=string; Harmonic=0; Length=0.600')
for a, b, f in (('15.2', '48.4', 512), ('16.0', '50.0', 500), ('31.8', '98.0', 256), ('9.20', '28.9', 850), ('24.0', '74.0', 340)):       # l1+e=wave/4, l2+e=3 wave/4
    x, y = float(a) / 100, float(b) / 100
    one(O, sw, 'It is=a tube, 2; Shortest that=%s; Next that=%s; Frequency=%d' % (a, b, f), {'Wavelength': (2 * (y - x), 'm', 4 if y - x > .5 else 3), 'Wave speed': (2 * (y - x) * f, 'm s-1'), 'End correction': '%.*f cm' % (2 if x < .1 else 1, (y - 3 * x) / 2 * 100 + 1e-9)}, **(dict(bad='It is=a tube, 2; Shortest that=48.4; Next that=15.2; Frequency=512', miss='It is=a tube, 2; Shortest that=15.2; Frequency=512') if f == 512 else {}))
string = dict(l=('Length', '0.650 m', lambda v: sqrt(v.T / v.u) / 2 / v.f), f=('Frequency', '196 Hz', lambda v: sqrt(v.T / v.u) / 2 / v.l), T=('Tension', '65.0 N', lambda v: v.u * (2 * v.l * v.f) ** 2), u=('Mass per unit length', '1.00e-3 kg m-1', lambda v: v.T / (2 * v.l * v.f) ** 2))
law(O, sw, 'It is=string; Harmonic=1', **string)
law(E, 'Standing Waves', 'Harmonic=1', **dict(string, l=('Length between ends', *string['l'][1:])))
law(E, 'Standing Waves', 'Harmonic=2', l=('Length between ends', '1.50 m', lambda v: v.v / v.f), f=('Frequency', '60.0 Hz', lambda v: v.v / v.l), v=('Wave speed', '90.0 m s-1', lambda v: v.f * v.l))
one(O, sw, 'It is=string; Harmonic=2; Length=1.50; Mass hung=0.500; Mass of the string=2.40; Its whole length=2.00', {'Tension': (.5 * 9.81, 'N'), 'Mass per unit length': (.0012, 'kg m-1'), 'Wave speed': (sqrt(.5 * 9.81 / .0012), 'm s-1'), 'Frequency': (sqrt(.5 * 9.81 / .0012) / 1.5, 'Hz')})

ds = 'Double Slit'
for b, nm in ((O, ('Fringe separation',)), (E, ('Fringe spacing',))):
    F = dict(L=('Wavelength', '633 nm', lambda v: v.x * v.a / v.D), a=('Slit separation', '0.400 mm', lambda v: v.L * v.D / v.x), x=(nm[0], '3.17 mm', lambda v: v.L * v.D / v.a), D=('Slits to screen', '2.00 m', lambda v: v.x * v.a / v.L))
    law(b, ds, '', **F)
it = 'Intensity'
area = dict(P=('Power', '0.250 W', lambda v: v.I * v.A), A=('Area it falls on', '2.00e-4 m2', lambda v: v.P / v.I), I=('Intensity', '1250 W m-2', lambda v: v.P / v.A))
law(B, it, 'Find from=power', **area)
law(B, it, 'Find from=power', only='PI', P=('Power', '5.00 mW', lambda v: v.I * pi * v.d ** 2 / 4), d=('Diameter of the beam', '2.00 mm', lambda v: 2 * sqrt(v.P / pi / v.I)), I=('Intensity', '1590 W m-2', lambda v: 4 * v.P / pi / v.d ** 2))
law(B, it, 'Find from=a point', P=('Power', '60.0 W', lambda v: v.I * 4 * pi * v.r ** 2), r=('Distance', '2.50 m', lambda v: sqrt(v.P / 4 / pi / v.I)), I=('Intensity', '0.764 W m-2', lambda v: v.P / 4 / pi / v.r ** 2))
law(B, it, 'Find from=a point', P=('Power', '3.85e26 W', lambda v: v.I * 4 * pi * v.r ** 2), r=('Distance', '1.50e8 km', lambda v: sqrt(v.P / 4 / pi / v.I)), I=('Intensity', '1360 W m-2', lambda v: v.P / 4 / pi / v.r ** 2))
one(B, it, "Find from=a point; Power=100; Distance=4.00; A detector's area=1.50 cm2", {'Intensity': (100 / 64 / pi, 'W m-2'), 'Power on the detector': (100 / 64 / pi * 1.5e-4, 'W')}, zero="Distance", bad='Find from=a point; Power=100; Distance=-4', miss='Find from=a point; Power=100')
law(B, it, 'Find from=two dist', a=('Intensity (or count) 1', '800', lambda v: v.b * v.d ** 2 / v.c ** 2), c=('Distance 1', '0.200 m', lambda v: v.d * sqrt(v.b / v.a)), b=('Intensity (or count) 2', '128', lambda v: v.a * v.c ** 2 / v.d ** 2), d=('Distance 2', '0.500 m', lambda v: v.c * sqrt(v.a / v.b)))
law(B, it, 'Find from=two dist; Background=30.0', a=('Intensity (or count) 1', '830', lambda v: 30 + (v.b - 30) * v.d ** 2 / v.c ** 2), c=('Distance 1', '20.0 cm', lambda v: v.d * sqrt((v.b - 30) / (v.a - 30))), b=('Intensity (or count) 2', '230', lambda v: 30 + (v.a - 30) * v.c ** 2 / v.d ** 2), d=('Distance 2', '40.0 cm', lambda v: v.c * sqrt((v.a - 30) / (v.b - 30))))
no(B, it, 'Find from=two dist; Intensity (or count) 1=830; Distance 1=0.2; Intensity (or count) 2=20; Background=30', bad='Find from=two dist; Intensity (or count) 1=830; Distance 1=0.2; Intensity (or count) 2=20; Background=30')
law(B, it, 'Find from=two ampl', a=('Intensity (or count) 1', '12.0', lambda v: v.b * v.c ** 2 / v.d ** 2), c=('Amplitude 1', '3.00', lambda v: v.d * sqrt(v.a / v.b)), b=('Intensity (or count) 2', '1.33', lambda v: v.a * v.d ** 2 / v.c ** 2), d=('Amplitude 2', '1.00', lambda v: v.c * sqrt(v.b / v.a)))
le = 'Lens Equation'
def lens(u, f): return 1 / (1 / f - 1 / u)
for uu, ff in ((.3, .2), (.1, .15), (.5, -.25), (2, .05), (.24, .12)):
    v_ = lens(uu, ff)
    one(E, le, 'Focal length=%#.3g; Lens to object=%#.3g; Height of object=2.00 cm; Height of image= cm' % (ff, uu), {'Power (diverging: -)': (1 / ff, 'D'), 'Lens to image': (v_, 'm'), 'Magnification': (v_ / uu, ''), 'Height of image': (v_ / uu * .02, 'cm')})
law(E, le, '', only='uvf', u=('Lens to object', '0.300 m', lambda v: 1 / (1 / v.f - 1 / v.v)), v=('Lens to image', '0.600 m', lambda v: 1 / (1 / v.f - 1 / v.u)), f=('Focal length', '0.200 m', lambda v: 1 / (1 / v.u + 1 / v.v)))
law(E, le, '', u=('Lens to object', '0.150 m', lambda v: 1 / (v.P - 1 / v.v)), v=('Lens to image', '-0.300 m', lambda v: 1 / (v.P - 1 / v.u)), P=('Power (diverging: -)', '3.33 D', lambda v: 1 / v.u + 1 / v.v))      # a virtual image
no(E, le, 'Focal length=0.200; Lens to object=0.200', bad='Focal length=0.200; Lens to object=0.200', zero='Focal length=0; Lens to object=0.3')      # parallel light: no image
lc = 'Lenses in Contact'
law(E, lc, '', a=('Focal length 1', '0.200 m', lambda v: 1 / (1 / v.f - 1 / v.b)), b=('Focal length 2', '0.500 m', lambda v: 1 / (1 / v.f - 1 / v.a)), f=('Focal length together', '0.143 m', lambda v: 1 / (1 / v.a + 1 / v.b)))
one(E, lc, 'Focal length 1=0.200; Focal length 2=-0.500', {'Power together': (3, 'D'), 'Focal length together': (1 / 3, 'm')})
one(E, lc, 'Focal length 1=25.0 cm; Focal length 2=50.0 cm; Power of a 3rd lens=-2.00; Focal length together= cm', {'Power together': (4, 'D'), 'Focal length together': (.25, 'cm')}, zero='Focal length 1=0; Focal length 2=0.5')
one(E, lc, 'Focal length 1=-0.200; Focal length 2=0.400', {'Power together': (-2.5, 'D'), 'Focal length together': (-.4, 'm')})
OUT.append((lc, 'Focal length 1=0.200; Power together=8.00', {'Focal length 2': text(1 / 3, 'm', 3, E)}, dict(board=E)))
one(E, lc, 'Focal length 1=0.200; Focal length 2=-0.200', {})                                                       # they cancel: P=0, no focal length
pu = 'Pulse-Echo'
law(E, pu, '', v=('Speed of the wave', '1540 m s-1', lambda v: 2 * v.d / v.t), t=('Time there and back', '65.0 \xb5s', lambda v: 2 * v.d / v.v), d=('Distance to it', '0.0500 m', lambda v: v.v * v.t / 2))
law(E, pu, '', v=('Speed of the wave', '3.00e8 m s-1', lambda v: 2 * v.d / v.t), t=('Time there and back', '0.200 ms', lambda v: 2 * v.d / v.v), d=('Distance to it', '30.0 km', lambda v: v.v * v.t / 2))
one(E, pu, 'Speed of the wave=1500; One pulse lasts=2.00; Frequency=5.00', {'Length of the pulse': (.003, 'm'), 'Smallest gap it shows': (.0015, 'm'), 'Wavelength': (3e-4, 'mm')}, zero='Speed of the wave=0; Time there=20', bad='Speed of the wave=1500; Time there=-20', miss='Time there=20')
one(E, pu, 'Speed of the wave=340; Time there and back=12.0 ms', {'Distance to it': (2.04, 'm')})
os_ = 'Oscilloscope'
one(O, os_, 'Peak, in=2.50; Volts per=0.500; One cycle=4.00; Time base=2.00', {'Peak voltage': (1.25, 'V'), 'Peak to peak voltage': (2.5, 'V'), 'Period': (8e-3, 's'), 'Frequency': (125, 'Hz')}, bad='One cycle=-4; Time base=2', zero='One cycle=0; Time base=2', miss='One cycle=4')
one(O, os_, 'One cycle=8.00; Shift=1.00; Phase difference= \xb0', {'Phase difference': (pi / 4, '\xb0')})
one(O, os_, 'One cycle=6.00; Shift=1.50', {'Phase difference': (pi / 2, 'rad')})
law(O, os_, '', only='f', c=('One cycle, divisions', '5.00', lambda v: 1 / v.f / v.b), b=('Time base, per div', '0.100 ms', lambda v: 1 / v.f / v.c), f=('Frequency', '2.00 kHz', lambda v: 1 / v.c / v.b))
law(O, os_, '', only='V', p=('Peak, in divisions', '3.20', lambda v: v.V / v.d), d=('Volts per division', '5.00 mV', lambda v: v.V / v.p), V=('Peak voltage', '16.0 mV', lambda v: v.p * v.d))

# ---------------------------------------------------------------- Mechanics, materials
sd = 'Stopping Distance'
law(O, sd, '', u=('Speed', '30.0 m s-1', lambda v: v.t / v.r), r=('Reaction time', '0.670 s', lambda v: v.t / v.u), t=('Thinking distance', '20.1 m', lambda v: v.u * v.r))
law(O, sd, '', u=('Speed', '25.0 m s-1', lambda v: sqrt(2 * v.a * v.b)), a=('Deceleration', '6.25 m s-2', lambda v: v.u ** 2 / 2 / v.b), b=('Braking distance', '50.0 m', lambda v: v.u ** 2 / 2 / v.a))
law(O, sd, '', u=('Speed', '20.0 m s-1', lambda v: sqrt(2 * v.F * v.b / v.m)), F=('or braking force', '6000 N', lambda v: v.m * v.u ** 2 / 2 / v.b), m=('and mass', '1200 kg', lambda v: 2 * v.F * v.b / v.u ** 2), b=('Braking distance', '40.0 m', lambda v: v.m * v.u ** 2 / 2 / v.F))
one(O, sd, 'Speed=30.0 mph; Reaction time=0.700; Deceleration=7.50', (lambda u: {'Thinking distance': (u * .7, 'm'), 'Braking distance': (u * u / 15, 'm'), 'Stopping distance': (u * .7 + u * u / 15, 'm')})(30 * 1609.344 / 3600), zero='Speed=30; Reaction time=0.7; Deceleration=0', bad='Speed=30; Reaction time=0.7; Deceleration=-7', miss='Reaction time=0.7')
one(O, sd, 'Speed=108 km h-1; Reaction time=0.500; or braking force=9.00 kN; and mass=1.50 tonnes', {'Deceleration': (6, 'm s-2'), 'Thinking distance': (15, 'm'), 'Braking distance': (75, 'm'), 'Stopping distance': (90, 'm')})
one(O, sd, 'Stopping distance=75.0; Reaction time=0.600; Deceleration=8.00', {'Speed': (-4.8 + sqrt(4.8 ** 2 + 2 * 8 * 75), 'm s-1')})            # u2/16+.6u-75=0
one(O, sd, 'Stopping distance=75.0; Speed=30.0; Deceleration=10.0', {'Braking distance': (45, 'm'), 'Thinking distance': '30.0 m', 'Reaction time': (1, 's')})
no(O, sd, 'Stopping distance=40.0; Speed=30.0; Deceleration=10.0', bad='Stopping distance=40.0; Speed=30.0; Deceleration=10.0')    # it brakes for 45 m

mc = 'Momentum, Collisions'
el = 'After it they=separate; Kinetic energy=is cons'
def elastic(m, u, M, U): c = (m * u + M * U) / (m + M); return 2 * c - u, 2 * c - U       # in the centre of mass' frame each turns round
for q in ((2, 6, 1, -3), (.5, 4, 1.5, 0), (3, 5, 3, -2), (4, 1.2, 1, .2), (.1, 3, 10, -1)):
    a, b_ = elastic(*q)
    one(B, mc, el + '; Mass 1=%.3f; Velocity 1 before=%.2f; Mass 2=%.2f; Velocity 2 before=%.2f' % q, {'Velocity 1 after': (a, 'm s-1') if abs(a) > 1e-9 else '0 m s-1', 'Velocity 2 after': (b_, 'm s-1')}, **(dict(miss=el + '; Mass 1=2; Velocity 1 before=6', bad=el + '; Mass 1=-2; Velocity 1 before=6; Mass 2=1; Velocity 2 before=0') if q[0] == 2 else {}))
one(B, mc, el + '; Mass 1=200 g; Velocity 1 before=18.0 km h-1; Mass 2=0.300; Velocity 2 before=0', {'Velocity 1 after': (-1, 'm s-1'), 'Velocity 2 after': (4, 'm s-1')})
one(B, mc, 'After it they=separate; Mass 1=2.00; Velocity 1 before=3.00; Mass 2=1.00; Velocity 2 before=-1.50; Velocity 1 after=0.500', {'Velocity 2 after': (3.5, 'm s-1'), 'Kinetic energy before': (9 + 1.125, 'J'), 'Kinetic energy after': (.25 + 6.125, 'J'), 'Kinetic energy lost': (3.75, 'J'), 'Percentage lost': (3.75 / 10.125, '%')})

c2 = 'Collisions in 2D'
def after(m, u, M, U, D, w, th): # the second one's velocity from the conserved momentum: size, direction
    x = (m * u + M * U * cos(radians(D)) - m * w * cos(radians(th))) / M; y = (M * U * sin(radians(D)) - m * w * sin(radians(th))) / M
    return hypot(x, y), degrees(atan2(y, x))
def deg(d, n=3): return ('%.*f' % (max(0, n - 1 - int(log10(abs(d)))), d) + ' \xb0')
for m, u, M, U, D, w, th in ((.2, 5, .3, 0, 0, 3, 40), (1, 4, 1, 0, 0, 2, 60), (2, 3, 1.5, 0, 0, 1.2, -35), (.17, 2.5, .4, 0, 0, .8, 110), (3, 2, 2, 4, 90, 3, 50), (1.2, 6, .8, 5, 180, 2, 120)):
    q = after(m, u, M, U, D, w, th)
    one(B, c2, 'Known after it=one; Mass 1=%.3f; Speed of 1 before=%.2f; Mass 2=%.3f; Speed of 2 before=%.2f; ' % (m, u, M, U) + ('Direction of 2 before=%.1f; ' % D if U else '') + 'Speed of 1 after=%#.3g; Direction of 1 after=%.1f' % (w, th), {'Speed of 2 after': (q[0], 'm s-1'), 'Direction of 2 after': deg(q[1])},
        **(dict(miss='Known after it=one; Mass 1=0.2; Speed of 1 before=5; Mass 2=0.3', bad='Known after it=one; Mass 1=-0.2; Speed of 1 before=5; Mass 2=0.3; Speed of 1 after=3; Direction of 1 after=40') if m == .2 else {}))
for m, u, M, a, b_ in ((1, 4, 1, 30, -60), (.2, 5, .3, 40, -35), (2, 3, 1, 20, -50), (.5, 8, .7, -45, 25), (4, 1.5, 1, 10, -70)):          # sideways nothing: v1 sin a m1 = v2 sin(-b) m2
    s_ = sin(radians(a - b_))
    one(B, c2, 'Known after it=both; Mass 1=%.3f; Speed of 1 before=%.2f; Mass 2=%.3f; Speed of 2 before=0; Direction of 1 after=%.1f; Direction of 2 after=%.1f' % (m, u, M, a, b_), {'Speed of 1 after': (-u * sin(radians(b_)) / s_, 'm s-1'), 'Speed of 2 after': (m * u * sin(radians(a)) / s_ / M, 'm s-1')},
        **(dict(bad='Known after it=both; Mass 1=1; Speed of 1 before=4; Mass 2=1; Speed of 2 before=0; Direction of 1 after=30; Direction of 2 after=60') if m == 1 else {}))      # both on one side
for m, u, M, U, D in ((2, 3, 1, 4, 90), (1.5, 2, 2.5, 3, 60), (100, 15, 150, 20, -90), (.5, 6, .5, 6, 120), (1, 5, 2, 1.5, 180)):
    x, y = (m * u + M * U * cos(radians(D))) / (m + M), M * U * sin(radians(D)) / (m + M)
    one(B, c2, 'Known after it=they stick; Mass 1=%#.3g; Speed of 1 before=%.2f; Mass 2=%#.3g; Speed of 2 before=%.2f; Direction of 2 before=%.1f' % (m, u, M, U, D), {'Speed together': (hypot(x, y), 'm s-1')})
ke = 'Kinetic Energy'
law(E, ke, '', m=('Mass', '9.11e-31 kg', lambda v: v.p ** 2 / 2 / v.k), p=('Momentum', '5.40e-24 kg m s-1', lambda v: sqrt(2 * v.m * v.k)), k=('Kinetic energy', '100 eV', lambda v: v.p ** 2 / 2 / v.m))
law(E, ke, '', m=('Mass', '1200 kg', lambda v: v.p ** 2 / 2 / v.k), p=('Momentum', '30000 kg m s-1', lambda v: sqrt(2 * v.m * v.k)), k=('Kinetic energy', '375 kJ', lambda v: v.p ** 2 / 2 / v.m))
one(E, ke, 'Mass=938 MeV/c2; Speed=2.00e6', {'Kinetic energy': (938e6 * K.e / 9e16 * 2e12, 'J'), 'Momentum': (938e6 * K.e / 9e16 * 2e6, 'kg m s-1')}, zero='Mass=0; Momentum=5', bad='Mass=-2; Speed=3', miss='Mass=2')
one(E, ke, 'Mass=0.106 GeV/c2; Momentum=1.00e-20; Speed= c', {'Speed': (1e-20 / (.106e9 * K.e / 9e16), 'c')})
up = 'Upthrust, Floating'
law(B, up, 'It is=all', f=('Density of the fluid', '1000 kg m-3', lambda v: v.U / 9.81 / v.V), V=('Volume of the object', '250 cm3', lambda v: v.U / 9.81 / v.f), U=('Upthrust', '2.45 N', lambda v: v.f * v.V * 9.81))
one(B, up, "It is=all; Density of the fluid=1000; or a ball's diameter=4.00; Density of the object=7800", (lambda V_: {'Upthrust': (1000 * V_ * 9.81, 'N'), 'Its weight': (7800 * V_ * 9.81, 'N'), 'Weight it seems, under': (6800 * V_ * 9.81, 'N'), 'Resultant force, up +': (-6800 * V_ * 9.81, 'N')})(pi * .04 ** 3 / 6), zero='Density of the fluid=0; Volume=1', bad='Density of the fluid=1000; Volume=-1')
one(B, up, 'It is=all; Density of the fluid=1.20; Volume of the object=5.00; Mass of the object=2.50', {'Upthrust': (58.86, 'N'), 'Resultant force, up +': (58.86 - 24.525, 'N')})
one(B, up, 'It is=all; Density of the fluid=1000; Its weight=12.0; Weight it seems=7.50; Volume of the object= cm3', {'Upthrust': (4.5, 'N'), 'Volume of the object': (4.5 / 9810, 'cm3'), 'Density of the object': (12000 / 4.5, 'kg m-3')})
one(B, up, 'It is=all; Its weight=12.0; Weight it seems=7.90; Volume of the object=500 cm3', {'Upthrust': '4.1 N', 'Density of the fluid': (4.1 / 9.81 / 5e-4, 'kg m-3')})
one(B, up, 'It is=floating; Density of the fluid=1030; Density of the object=917', {'Part under the surface': (917 / 1030, '%')}, bad='It is=floating; Density of the fluid=1000; Density of the object=7800')
one(B, up, 'It is=floating; Density of the fluid=1000; Mass of the object=2.00; Volume of the object=5.00 dm3', {'Volume under it': (.002, 'm3'), 'Part under the surface': (.4, '%'), 'Upthrust': (19.62, 'N')})
one(B, up, 'It is=floating; Density of the fluid=1000; Part under the surface=60.0', {'Density of the object': (600, 'kg m-3')})
one(B, up, 'It is=floating; Density of the object=650; Part under the surface=81.3', {'Density of the fluid': (650 / .813, 'kg m-3')})
vs = 'Viscosity, Stokes'
law(E, vs, 'Find from=the drag', F=('Viscous drag', '1.70e-3 N', lambda v: 6 * pi * v.e * v.r * v.v), e=('Viscosity', '0.900 Pa s', lambda v: v.F / 6 / pi / v.r / v.v), r=('Radius of the ball', '2.00 mm', lambda v: v.F / 6 / pi / v.e / v.v), v=('Its speed (terminal)', '0.0500 m s-1', lambda v: v.F / 6 / pi / v.e / v.r))
fall = dict(e=('Viscosity', '1.53 Pa s', lambda v: 2 * v.r ** 2 * 9.81 * (v.s - v.f) / 9 / v.v), r=('Radius of the ball', '1.50 mm', lambda v: sqrt(9 * v.e * v.v / 2 / 9.81 / (v.s - v.f))), v=('Its speed (terminal)', '0.0210 m s-1', lambda v: 2 * v.r ** 2 * 9.81 * (v.s - v.f) / 9 / v.e), s=('Density of the ball', '7800 kg m-3', lambda v: v.f + 9 * v.e * v.v / 2 / 9.81 / v.r ** 2), f=('Density of the liquid', '1260 kg m-3', lambda v: v.s - 9 * v.e * v.v / 2 / 9.81 / v.r ** 2))
law(E, vs, 'Find from=a falling', near=.03, **fall)
law(E, vs, 'Find from=a falling', near=.03, e=('Viscosity', '56.4 mPa s', fall['e'][2]), r=('Radius of the ball', '0.0500 cm', fall['r'][2]), v=('Its speed (terminal)', '14.0 mm s-1', fall['v'][2]), s=('Density of the ball', '2.50 g cm-3', fall['s'][2]), f=('Density of the liquid', '1.05 g cm-3', fall['f'][2], 'ervs'))
one(E, vs, 'Find from=a falling; or its diameter=4.00; or distance it falls=0.400; in time=8.00; or its mass=0.262; Density of the liquid=1260', (lambda W, U_: {'Weight of the ball': (W, 'N'), 'Upthrust': (U_, 'N'), 'Viscous drag': (W - U_, 'N'), 'Viscosity': ((W - U_) / 6 / pi / .002 / .05, 'Pa s')})(2.62e-4 * 9.81, 4 / 3 * pi * 8e-9 * 1260 * 9.81))
no(E, vs, 'Find from=a falling; Radius=1.5; Its speed=0.02; Density of the ball=900; Density of the liquid=1260', bad='Find from=a falling; Radius=1.5; Its speed=0.02; Density of the ball=900; Density of the liquid=1260', zero='Find from=a falling; Radius=1.5; Its speed=0; Density of the ball=7800; Density of the liquid=1260', miss='Find from=a falling; Its speed=0.02')      # it would rise

one(B, c2, 'Known after it=they stick; Mass 1=2.00; Speed of 1 before=3.00; Mass 2=1.00; Speed of 2 before=6.00; Direction of 2 before=180', {'Speed together': '0 m s-1'})

# ---------------------------------------------------------------- Electricity
iv = 'Current, V, R, Power'
cost = lambda P_, t_, p_: P_ * t_ / 3.6e6 * p_
one(O, iv, 'Power=2.20 kW; Time=3.00 h; Price=28.0', {'Energy': (2200 * 10800, 'J'), 'Cost': (cost(2200, 10800, 28), 'pounds')}, zero='Power=0; Time=3 h; Price=28', bad='Power=2 kW; Time=3 h; Price=-28', miss='Price=28')
one(O, iv, 'Power=9.00; Time=24.0 h; Price=0.300 pounds; Cost= p', {'Cost': (cost(9, 86400, 30), 'p')})
one(O, iv, 'Voltage=230; Current=8.70; Time=15.0 min; Price=27.5; Cost= p; Energy= kW h', {'Power': (2001, 'W'), 'Energy': (2001 * 900, 'kW h'), 'Cost': (cost(2001, 900, 27.5), 'p')})
one(O, iv, 'Energy=12.5 kW h; Cost=3.25; Price= p', {'Price of 1 kW h': (26, 'p')})
one(O, iv, 'Cost=1.12; Price=28.0; Power=2.00 kW; Time= h', {'Energy': (4 * 3.6e6, 'J'), 'Time': (7200, 'h')})
dv = 'Drift Velocity'
drift = dict(I=('Current', '2.50 A', lambda v: v.A * v.n * v.v * v.q), n=('Carriers in 1 m3', '8.50e28 m-3', lambda v: v.I / v.A / v.v / v.q), A=('Cross-section area', '1.50 mm2', lambda v: v.I / v.n / v.v / v.q), v=('Drift velocity', '1.23e-4 m s-1', lambda v: v.I / v.A / v.n / v.q), q=('Charge of a carrier', '1.60e-19 C'))
law(B, dv, '', **drift)
law(B, dv, '', I=('Current', '85.0 mA', drift['I'][2]), n=('Carriers in 1 m3', '6.80e16 cm-3', drift['n'][2]), A=('Cross-section area', '0.0500 cm2', drift['A'][2]), v=('Drift velocity', '1.56 m s-1', drift['v'][2]), q=drift['q'])
one(B, dv, "Current=0.750; Carriers=8.50e28; or the wire's diameter=0.560; Drift velocity= mm s-1", {'Drift velocity': (.75 / (pi * .28e-3 ** 2 * 8.5e28 * 1.6e-19), 'mm s-1')}, zero='Current=1; Carriers=0; Cross-section=1', bad='Current=1; Carriers=-8e28; Cross-section=1', miss='Current=1; Carriers=8e28')
one(B, dv, "Current=2.00; Carriers=1.00e27; Cross-section=2.00; Charge of a carrier=2 e", {'Drift velocity': (2 / (1e27 * 2e-6 * 3.2e-19), 'm s-1')})
pw = 'Potentiometer Wire'
law(B, pw, 'Find from=a divider', s=('Supply voltage', '6.00 V', lambda v: v.o * v.w / v.l), w=('Whole length of wire', '100 cm', lambda v: v.s * v.l / v.o), l=('Length to the contact', '35.0 cm', lambda v: v.o * v.w / v.s), o=('Output voltage', '2.10 V', lambda v: v.s * v.l / v.w))
law(B, pw, 'Find from=two emfs', a=('Known emf', '1.08 V', lambda v: v.b * v.x / v.y), x=('It balances at', '52.0 cm', lambda v: v.a * v.y / v.b), b=('Other emf', '1.50 V', lambda v: v.a * v.y / v.x), y=('That balances at', '72.2 cm', lambda v: v.b * v.x / v.a))
one(B, pw, 'Find from=a divider; Supply voltage=5.00; Whole length=1.20 m; Length to the contact=450 mm; Output voltage= mV', {'Output voltage': (1.875, 'mV')}, bad='Find from=a divider; Supply voltage=5; Whole length=100; Length to the contact=120', zero='Find from=a divider; Supply voltage=5; Whole length=0; Length to the contact=20', miss='Find from=a divider; Supply voltage=5; Whole length=100')
no(B, pw, 'Find from=a divider; Supply voltage=5; Whole length=100; Output voltage=6', bad='Find from=a divider; Supply voltage=5; Whole length=100; Output voltage=6')
ei = 'EMF, Internal R'
for a, r1, b_, r2, R in ((1.5, .5, 1.4, .7, 5), (9, 1.2, 6, .8, 10), (12, .1, 2, .4, 3.5), (4.5, .9, 1.5, .3, 1.8), (3, .25, 1.5, .75, 2)):
    v = 'Emf=%#.3g; Internal resistance=%#.3g; Emf of the second=%#.3g; Resistance in it=%#.3g; External resistance=%#.3g' % (a, r1, b_, r2, R)
    i = (a + b_) / (r1 + r2 + R)
    one(B, ei, 'Cells=two, in ser; ' + v, {'Current': (i, 'A'), 'Terminal pd': (a - i * r1, 'V'), 'Terminal pd of the 2nd': (b_ - i * r2, 'V'), 'Power in R': (i * i * R, 'W')})
    i = (a - b_) / (r1 + r2 + R)
    one(B, ei, 'Cells=two, opp; ' + v, {'Current': (i, 'A'), 'Terminal pd': (a - i * r1, 'V'), 'Terminal pd of the 2nd': (b_ + i * r2, 'V'), 'Power in R': (i * i * R, 'W')})       # the weaker one is charged
    V_ = (a / r1 + b_ / r2) / (1 / r1 + 1 / r2 + 1 / R)
    i1 = (a - V_) / r1
    # with three figures typed the small differences are shown to the last place
    one(B, ei, 'Cells=two, in par; ' + v, {'Terminal pd': (V_, 'V'), 'Current in R': (V_ / R, 'A'), 'Power in R': (V_ ** 2 / R, 'W'), 'Current from the first': (i1, 'A'), 'Current from the second': ((b_ - V_) / r2, 'A')})
no(B, ei, 'Cells=two, opp; Emf=1.5; Internal=0.5; Emf of the second=-1.5; Resistance in it=0.5; External=5', bad='Cells=two, opp; Emf=1.5; Internal=-0.5; Emf of the second=1.4; Resistance in it=0.5; External=5', miss='Cells=two, opp; Emf=1.5; Internal=0.5')
one(B, ei, 'Cells=two, opp; Emf=1.50; Internal=0.500; Emf of the second=1.50; Resistance in it=0.500; External=5.00', {'Current': '0 A'})
one(B, ei, 'Cells=two, in ser; Emf=1.50; Internal=0.500; Emf of the second=1.40; Resistance in it=0.700; Current=0.500', {'External resistance': (2.9 / .5 - 1.2, 'ohm')})
ct = 'Capacitors Together'
def cap(ser, c): return 1 / sum(1 / x for x in c) if ser else sum(c)
for ser, cs, V_, un, fu in ((1, (4.7, 10, 22), 12, '\xb5F', 1e-6), (0, (4.7, 10, 22), 12, '\xb5F', 1e-6), (1, (100, 100), 5, 'nF', 1e-9), (0, (220, 330, 470, 100), 9, 'pF', 1e-12), (1, (1, 2.2, 3.3, 4.7, 6.8, 8.2, 10, 15), 100, '\xb5F', 1e-6), (0, (1.5, 2.2), 6, 'mF', 1e-3), (1, (.5, .25), 2.7, 'F', 1)):
    C_ = cap(ser, cs) * fu
    w = {'Total capacitance': (C_, un) if ser or un != '\xb5F' else '36.7 \xb5F', 'Energy stored': (.5 * C_ * V_ ** 2, 'J')}
    if ser: w['Charge on each'] = (C_ * V_, 'C')
    if un in ('pF', 'mF'): del w['Total capacitance']
    table(O, ct, 'They are in=%s; The table is in=%s; Voltage across all=%#.3g' % ('series' if ser else 'parallel', un, V_), [['%#.3g' % x] for x in cs], w, **(dict(bad=[['4.7'], ['-10']], zero=[['4.7'], ['0']], miss=[['']]) if cs[0] == 4.7 else {}))
table(O, ct, 'They are in=series; Total capacitance=2.00', [['3.00']], {}, bad=[['3.00'], ['1.50']])              # 1.5 alone gives less than 2
cd = 'Capacitor Discharge'
RC = dict(R=('Resistance', '100 kohm', lambda v: v.t / v.C / log(v.a / v.b)), C=('Capacitance', '470 \xb5F', lambda v: v.t / v.R / log(v.a / v.b)), a=('Voltage at start', '9.00 V', lambda v: v.b * exp(v.t / v.R / v.C)), t=('Time', '30.0 s', lambda v: v.R * v.C * log(v.a / v.b)), b=('Voltage then', '4.75 V', lambda v: v.a * exp(-v.t / v.R / v.C)))
law(B, cd, 'It is=disch', **RC)
law(B, cd, 'It is=charg', R=('Resistance', '2.20 kohm', lambda v: v.t / v.C / -log(1 - v.b / v.a)), C=('Capacitance', '10.0 \xb5F', lambda v: v.t / v.R / -log(1 - v.b / v.a)), a=('Supply voltage', '12.0 V', lambda v: v.b / (1 - exp(-v.t / v.R / v.C))), t=('Time', '15.0 ms', lambda v: -v.R * v.C * log(1 - v.b / v.a)), b=('Voltage then', '5.93 V', lambda v: v.a * (1 - exp(-v.t / v.R / v.C))))
one(B, cd, 'It is=disch; Resistance=100 kohm; Capacitance=470; Voltage at start=9.00; Time=30.0', {'Time constant': (47, 's'), 'Current at start': (9e-5, 'A'), 'Current then': (9e-5 * exp(-30 / 47), 'A'), 'Time to halve': (47 * log(2), 's'), 'Percentage left': (exp(-30 / 47), '%'), '% of energy left': (exp(-60 / 47), '%')}, bad='It is=disch; Resistance=100 kohm; Capacitance=470; Voltage at start=9; Voltage then=12', miss='It is=disch; Resistance=100', zero='It is=disch; Resistance=0; Capacitance=470; Voltage at start=9; Time=30')
no(B, cd, 'It is=charg; Resistance=1000; Capacitance=470; Supply voltage=9; Voltage then=9.5', bad='It is=charg; Resistance=1000; Capacitance=470; Supply voltage=9; Voltage then=9.5')

def steps(x0, k, dt, n):                        # the change in each step from what is there at its start
    r = [x0]
    for _ in range(n): r.append(r[-1] - k * r[-1] * dt)
    return r

# ---------------------------------------------------------------- Oscillations, thermal
sh = 'SHM'
for A_, T_, t_, m_ in ((.05, 1.6, .3, .2), (.12, .8, .5, .45), (.02, 2.5, 2, 1.5), (3e-3, .01, .004, .1), (.25, 4, 3.2, 2)):
    w = 2 * pi / T_
    for mid in (0, 1):
        x, v = (A_ * sin(w * t_), A_ * w * cos(w * t_)) if mid else (A_ * cos(w * t_), -A_ * w * sin(w * t_))
        sg = 3
        one(B, sh, 'It starts=%s; Amplitude=%s; Period=%s; Time t=%s; Mass=%s' % ('in the' if mid else 'at an', *['%.*f' % (max(0, 2 - int(('%e' % z).split('e')[1])), z) for z in (A_, T_, t_, m_)]),
            {'Displacement': (x, 'm'), 'Velocity at t': (v, 'm s-1'), 'Speed there': (abs(v), 'm s-1'), 'Acceleration there': (-w * w * x, 'm s-2'), 'Total energy': (.5 * m_ * (w * A_) ** 2, 'J'), 'Kinetic energy there': (.5 * m_ * v * v, 'J'), 'Potential energy': (.5 * m_ * w * w * x * x, 'J'), of(stiff, O): (m_ * w * w, 'N m-1'), 'Resultant force there': (-m_ * w * w * x, 'N')})
law(B, sh, 'It starts=at an', A=('Amplitude', '0.0800 m', lambda v: v.V / v.w), w=('Angular frequency', '6.25 rad s-1', lambda v: v.V / v.A), V=('Maximum speed', '0.500 m s-1', lambda v: v.A * v.w))
law(B, sh, 'It starts=at an', m=('Mass', '0.500 kg', lambda v: v.k / v.w ** 2), k=('Force constant k', '32.0 N m-1', lambda v: v.m * v.w ** 2), w=('Angular frequency', '8.00 rad s-1', lambda v: sqrt(v.k / v.m)))
no(B, sh, 'Amplitude=0.05; Period=2; Displacement=0.06', bad='Amplitude=0.05; Period=2; Displacement=0.06', zero='Amplitude=0.05; Period=0; Displacement=0.01', miss='Amplitude=0.05')
one(B, sh, 'It starts=in the; Amplitude=0.100; Period=2.00; Displacement=0.0500', {'Time t': (1 / 6, 's'), 'Speed there': (pi * sqrt(.0075), 'm s-1')})
one(B, sh, 'It starts=at an; Amplitude=0.100; Period=2.00; Displacement=-0.0500', {'Time t': (2 / 3, 's'), 'Acceleration there': (pi * pi * .05, 'm s-2')})
ig = 'Ideal Gas'
pvN = dict(p=('Pressure', '1.01e5 Pa', lambda v: v.N * 1.38e-23 * v.T / v.V), V=('Volume', '0.0240 m3', lambda v: v.N * 1.38e-23 * v.T / v.p), T=('Temperature', '293 K', lambda v: v.p * v.V / v.N / 1.38e-23), N=('Number of molecules', '5.99e23', lambda v: v.p * v.V / 1.38e-23 / v.T))
law(B, ig, '', **pvN)
law(B, ig, '', p=('Pressure', '250 kPa', pvN['p'][2]), V=('Volume', '3.00 dm3', pvN['V'][2]), T=('Temperature', '22.0 \xb0C', pvN['T'][2]), N=('Number of molecules', '1.84e23', pvN['N'][2]))
law(O, ig, '', p=('Pressure', '1.01e5 Pa', lambda v: v.n * 8.31 * v.T / v.V), V=('Volume', '0.0240 m3', lambda v: v.n * 8.31 * v.T / v.p), T=('Temperature', '293 K', lambda v: v.p * v.V / v.n / 8.31), n=('Moles', '0.996 mol', lambda v: v.p * v.V / 8.31 / v.T))
one(E, ig, 'Pressure=1.00e5; Volume=2.00; Temperature=300; Mass of a molecule=4.65e-26', (lambda N_: {'Number of molecules': (N_, ''), 'Mass of gas': (N_ * 4.65e-26, 'kg'), 'Density': (N_ * 4.65e-26 / 2, 'kg m-3')})(2e5 / 1.38e-23 / 300), zero='Pressure=1e5; Volume=2; Temperature=0', bad='Pressure=1e5; Volume=2; Temperature=-10', miss='Pressure=1e5; Volume=2')
one(E, ig, 'Pressure=1.00e5; Temperature=300; Mass of a molecule=28.0 u', {'Density': (1e5 * 28 * 1.66e-27 / 1.38e-23 / 300, 'kg m-3')})
no(B, ig, 'Pressure=1e5; Volume=2; Temperature=-300 \xb0C', bad='Pressure=1e5; Volume=2; Temperature=-300 \xb0C')
one(O, ig, 'Pressure=1.50e5; Volume=0.0400; Temperature=290; Molar mass=29.0 g mol-1', (lambda n_: {'Moles': (n_, 'mol'), 'Number of molecules': (n_ * 6.02e23, ''), 'Mass of gas': (n_ * .029, 'kg'), 'Density': (n_ * .029 / .04, 'kg m-3')})(6000 / 8.31 / 290))
sm = 'Speed of Molecules'
law(B, sm, '', T=('Temperature', '300 K', lambda v: v.c * v.m / 3 / 1.38e-23), m=('Mass of a molecule', '4.65e-26 kg', lambda v: 3 * 1.38e-23 * v.T / v.c), c=('Mean square speed', '2.67e5 m2 s-2', lambda v: 3 * 1.38e-23 * v.T / v.m))
law(B, sm, '', T=('Temperature', '-50.0 \xb0C', lambda v: v.c ** 2 * v.m / 3 / 1.38e-23), m=('Mass of a molecule', '32.0 u', lambda v: 3 * 1.38e-23 * v.T / v.c ** 2), c=('rms speed', '417 m s-1', lambda v: sqrt(3 * 1.38e-23 * v.T / v.m)))
law(B, sm, '', p=('Pressure', '1.00e5 Pa', lambda v: v.r * v.c / 3), r=('Density', '1.20 kg m-3', lambda v: 3 * v.p / v.c), c=('Mean square speed', '2.50e5 m2 s-2', lambda v: 3 * v.p / v.r))
one(B, sm, 'Temperature=400; Number of molecules=2.00e23', {'Mean KE of a molecule': (600 * 1.38e-23, 'J'), 'Internal energy': (600 * 2.76, 'J')}, zero='Temperature=0; Mass of a molecule=4e-26', bad='Temperature=-5; Mass of a molecule=4e-26', miss='Temperature= K')
one(B, sm, 'Pressure=1.20e5; Volume=0.0500; Number of molecules=1.50e24; Mass of a molecule=6.64e-27', {'Mean square speed': (3 * 1.2e5 * .05 / 1.5e24 / 6.64e-27, 'm2 s-2')})

# ---------------------------------------------------------------- Fields
pc = 'Point Charges'
def q3(b): return 1 / (4 * pi * 8.85e-12) if b == O else 1 / (4 * pi * 8.85e-12)
for q1, q2, r_ in ((5, -3, .04), (-2, -8, .15), (1.6, 1.6, .02), (12, 20, .5), (-40, 25, 1.2)):
    k = 1 / (4 * pi * 8.85e-12); a, b_ = q1 * 1e-9, q2 * 1e-9
    one(B, pc, 'Charge 1=%#.3g; Charge 2=%#.3g; Distance between=%#.3g' % (q1, q2, r_), {'Force': (k * a * b_ / r_ ** 2, 'N'), 'Field of charge 1': (k * a / r_ ** 2, 'V m-1'), 'Potential of charge 1': (k * a / r_, 'V'), 'Potential energy': (k * a * b_ / r_, 'J')}, **(dict(zero='Distance between', miss='Charge 1=5; Charge 2=3', bad='Charge 1=5; Charge 2=3; Distance between=-1') if r_ == .04 else {}))
one(B, pc, 'Charge 1=1 e; Charge 2=-1 e; Distance between=5.30e-11; Mass of 1=1.00; Mass of 2=5.49e-4; Potential energy= eV', lambda K: {'Force': (-1.6e-19 ** 2 / (4 * pi * 8.85e-12) / 5.3e-11 ** 2, 'N', 2), 'Potential energy': (-1.6e-19 ** 2 / (4 * pi * 8.85e-12) / 5.3e-11, 'eV', 2), 'Gravity between them': (6.67e-11 * K.u ** 2 * 5.49e-4 / 5.3e-11 ** 2, 'N'), 'Electric / gravity': (1.6e-19 ** 2 / (4 * pi * 8.85e-12) / (6.67e-11 * K.u ** 2 * 5.49e-4), '', 2)})
law(B, pc, '', near=.02, a=('Charge 1', '6.00 nC', lambda v: v.F * v.r ** 2 * 4 * pi * 8.85e-12 / v.b), b=('Charge 2', '4.00 nC', lambda v: v.F * v.r ** 2 * 4 * pi * 8.85e-12 / v.a), r=('Distance between', '0.0300 m', lambda v: sqrt(v.a * v.b / 4 / pi / 8.85e-12 / v.F)), F=('Force', '2.40e-4 N', lambda v: v.a * v.b / 4 / pi / 8.85e-12 / v.r ** 2))
part = {E: (('Electron', 9.11e-31, -1), ('Proton', 1.67e-27, 1), ('Alpha', 4 * 1.66e-27, 2)), O: (('Electron', 9.11e-31, -1), ('Proton', 1.673e-27, 1), ('Alpha', 6.646e-27, 2))}
uf, cf, db = 'Uniform Field', 'Charge in a Field', 'de Broglie Wavelength'
for b in B:
    for nm, m_, z in part[b]:
        F_ = z * 1.6e-19 * 250 / .02
        one(b, uf, 'Particle=%s; Voltage across=250; Plates apart=0.0200' % nm, {'Field strength': (12500, 'V m-1'), 'Force on it': (abs(F_), 'N'), 'Its acceleration': (abs(F_) / m_, 'm s-2'), 'Energy gained': (abs(z) * 1.6e-19 * 250, 'J'), 'Speed from rest': (sqrt(2 * abs(z) * 1.6e-19 * 250 / m_), 'm s-1')}, zero='Plates apart', bad='Particle=%s; Voltage across=250; Plates apart=-0.02' % nm, miss='Particle=%s; Plates apart=0.02' % nm)
        v_ = 2.5e6
        one(b, cf, 'Particle=%s; Speed=2.50e6; Flux density=0.120' % nm, {'Force on it': (.12 * abs(z) * 1.6e-19 * v_, 'N'), 'Radius of its circle': (m_ * v_ / .12 / abs(z) / 1.6e-19, 'm'), 'Time for one circle': (2 * pi * m_ / .12 / abs(z) / 1.6e-19, 's'), 'Cyclotron frequency': (.12 * abs(z) * 1.6e-19 / 2 / pi / m_, 'Hz'), 'Kinetic energy': (.5 * m_ * v_ ** 2, 'J')}, zero='Flux density', miss='Particle=%s' % nm, bad='Particle=%s; Speed=4e8; Flux density=0.1' % nm)
        one(b, db, 'Particle=%s; Accelerated through=150' % nm, (lambda p_: {'Kinetic energy': (abs(z) * 1.6e-19 * 150, 'J'), 'Momentum': (p_, 'kg m s-1'), 'de Broglie wavelength': (6.63e-34 / p_, 'm')})(sqrt(2 * m_ * abs(z) * 1.6e-19 * 150)), zero='Particle=%s; Speed=0' % nm, bad='Particle=%s; Speed=-5' % nm, miss='Particle=%s' % nm)
one(B, uf, 'Particle=Another; Mass=1.67e-27; Charge=1.60e-19 C; Voltage across=200; Plates apart=0.0100', {'Force on it': (3.2e-15, 'N'), 'Its acceleration': (3.2e-15 / 1.67e-27, 'm s-2'), 'Energy gained': (3.2e-17, 'J')})
one(E, cf, 'Particle=Another; Mass=1.67e-27; Charge=1; Speed=3.00e6; Flux density=0.500; Angle to the field=30.0', {'Force on it': (.5 * 1.6e-19 * 3e6 * .5, 'N', 2), 'Radius of its circle': (1.67e-27 * 3e6 * .5 / .5 / 1.6e-19, 'm', 2)})
one(E, cf, 'Particle=Electron; Speed=2.00e7; Flux density=1.50 mT; Angle to the field=60.0; Radius of its circle= cm', {'Force on it': (1.5e-3 * 1.6e-19 * 2e7 * sin(radians(60)), 'N'), 'Radius of its circle': (9.11e-31 * 2e7 * sin(radians(60)) / 1.5e-3 / 1.6e-19, 'cm')})
one(E, cf, 'Particle=Proton; Flux density=8.30; Radius of its circle=2800', {'Momentum': (8.3 * 1.6e-19 * 2800, 'kg m s-1')})      # as at the LHC: no speed can be given
one(B, db, 'Particle=Neutron; Speed=2200', lambda K: {'de Broglie wavelength': (6.63e-34 / 2200 / (1.675e-27 if K.b == O else 1.67e-27), 'm')} if K.b == O else {})
law(B, db, 'Particle=Electron', v=('Speed', '1.20e6 m s-1', lambda v: 6.63e-34 / 9.11e-31 / v.L), L=('de Broglie wavelength', '6.06e-10 m', lambda v: 6.63e-34 / 9.11e-31 / v.v))
one(B, db, 'Particle=Another; Mass=0.145; Speed=40.0', {'de Broglie wavelength': (6.63e-34 / 5.8, 'm')})
ca = 'Closest Approach'
law(B, ca, '', Z=('Protons in nucleus', '79', lambda v: v.d * v.k * 4 * pi * 8.85e-12 / 2 / 1.6e-19 ** 2), z=('Protons in it (alpha: 2)', '2'), k=('Its kinetic energy', '5.00 MeV', lambda v: v.Z * v.z * 1.6e-19 ** 2 / 4 / pi / 8.85e-12 / v.d), d=('Closest approach', '4.55e-14 m', lambda v: v.Z * v.z * 1.6e-19 ** 2 / 4 / pi / 8.85e-12 / v.k), only='kd')
for Z, z, k in ((82, 2, 7.7), (13, 2, 4.8), (29, 1, 2), (92, 2, 4.2)): one(B, ca, 'Protons in nucleus=%d; Protons in it=%d; Its kinetic energy=%#.3g' % (Z, z, k), {'Closest approach': (Z * z * 1.6e-19 ** 2 / 4 / pi / 8.85e-12 / (k * 1.6e-13), 'm')}, zero='Its kinetic energy', bad='Protons in nucleus=%d; Its kinetic energy=-5' % Z)
one(B, ca, 'Protons in nucleus=79; Its speed=1.50e7', lambda K: {'Closest approach': (79 * 2 * 1.6e-19 ** 2 / 4 / pi / 8.85e-12 / (.5 * 4 * K.u * 2.25e14), 'm')})
gr = 'Gravity: Force, g, V'
one(B, gr, 'Its mass=7.35e22; Its radius=1.74e6; Height above=0; Mass there=70.0', {'Field strength g': (6.67e-11 * 7.35e22 / 1.74e6 ** 2, 'N kg-1'), 'Potential V': (-6.67e-11 * 7.35e22 / 1.74e6, 'J kg-1'), 'Force on it': (70 * 6.67e-11 * 7.35e22 / 1.74e6 ** 2, 'N'), 'Escape velocity': (sqrt(2 * 6.67e-11 * 7.35e22 / 1.74e6), 'm s-1')}, bad='Its mass=-7e22; Distance from=2e6', zero='Its mass=0; Distance from=2e6', miss='Its mass=7e22')
law(B, gr, '', M=('Its mass', '5.98e24 kg', lambda v: v.g * v.r ** 2 / 6.67e-11), r=('Distance from centre', '6.77e6 m', lambda v: sqrt(6.67e-11 * v.M / v.g)), g=('Field strength g', '8.70 N kg-1', lambda v: 6.67e-11 * v.M / v.r ** 2))
law(B, 'Orbits, Satellites', '', M=('Its mass', '5.98e24 kg', lambda v: 4 * pi ** 2 * v.r ** 3 / 6.67e-11 / v.T ** 2), r=('Radius of the orbit', '4.22e7 m', lambda v: (6.67e-11 * v.M * v.T ** 2 / 4 / pi ** 2) ** (1 / 3)), T=('Period', '23.9 h', lambda v: 2 * pi * sqrt(v.r ** 3 / 6.67e-11 / v.M)))
law(B, 'Orbits, Satellites', '', M=('Its mass', '1.99e30 kg', lambda v: 4 * pi ** 2 * v.r ** 3 / 6.67e-11 / v.T ** 2), r=('Radius of the orbit', '1.52 AU', lambda v: (6.67e-11 * v.M * v.T ** 2 / 4 / pi ** 2) ** (1 / 3)), T=('Period', '687 days', lambda v: 2 * pi * sqrt(v.r ** 3 / 6.67e-11 / v.M)))

# ---------------------------------------------------------------- Nuclear
hd = 'Half-Life and Decay'
law(B, hd, '', a=('Amount at start', '800', lambda v: v.b * exp(v.l * v.t)), b=('Amount left', '298', lambda v: v.a * exp(-v.l * v.t)), t=('Time gone', '20.0 s', lambda v: log(v.a / v.b) / v.l), l=('Decay constant', '0.0494 s-1', lambda v: log(v.a / v.b) / v.t))
law(B, hd, '', a=('Amount at start', '5.00e6', lambda v: v.b * 2 ** (v.t / v.h)), b=('Amount left', '1.25e6', lambda v: v.a * .5 ** (v.t / v.h)), t=('Time gone', '16.0 days', lambda v: v.h * log(v.a / v.b) / log(2)), h=('Half-life', '8.00 days', lambda v: v.t * log(2) / log(v.a / v.b)))
one(B, hd, 'Percentage left=12.5; Half-life=5730 years; Time gone= years', lambda K: {'Time gone': (3 * si('5730 years', K.b), 'years'), 'Number of half-lives': (3, '')}, zero='Percentage left=50; Half-life=0', bad='Amount at start=100; Amount left=200; Time gone=5', miss='Half-life= s')
for x0, k, dt, n in ((1000, .05, 2, 3), (400, .1, 1, 5), (6.4e6, .02, 5, 4), (250, .3, .5, 6), (12, .004, 25, 2)):
    r = steps(x0, k, dt, n)
    one(B, hd, 'Amount at start=%#.4g; Decay constant=%#.3g; Worked in steps of=%#.3g; How many steps=%d' % (x0, k, dt, n), {}, work=[('%.3e' % r[-1]).replace('e+0', 'x10') if r[-1] > 1e5 else '%.4g' % r[-1]])
ac = 'Activity'
law(B, ac, '', A=('Activity', '3.70 kBq', lambda v: v.l * v.N), N=('Number of nuclei', '2.53e9', lambda v: v.A / v.l), l=('Decay constant', '1.46e-6 s-1', lambda v: v.A / v.N))
law(B, ac, '', A=('Activity', '5.00 MBq', lambda v: log(2) / v.h * v.N), N=('Number of nuclei', '3.74e11', lambda v: v.A * v.h / log(2)), h=('Half-life', '14.4 h', lambda v: log(2) * v.N / v.A))
one(E, ac, 'Mass of the isotope=2.00 \xb5g; Its nucleon number=60; Half-life=5.27 years; Energy of a decay=2.82', lambda K: (lambda N_, l: {'Number of nuclei': (N_, ''), 'Activity': (l * N_, 'Bq'), 'Decay constant': (l, 's-1'), 'Power of the source': (l * N_ * 2.82e6 * 1.6e-19, 'W')})(2e-9 / 60 / 1.66e-27, log(2) / (5.27 * 365.25 * 86400)), zero='Half-life', bad='Mass of the isotope=-2; Its nucleon number=60; Half-life=5', miss='Mass of the isotope=2')
one(O, ac, 'Mass of the isotope=2.00 \xb5g; Its molar mass=60.0; Half-life=5.27 years; Energy of a decay=2.82', lambda K: (lambda N_, l: {'Number of nuclei': (N_, ''), 'Activity': (l * N_, 'Bq'), 'Decay constant': (l, 's-1'), 'Power of the source': (l * N_ * 2.82e6 * 1.6e-19, 'W')})(2e-6 / 60 * 6.02e23, log(2) / (5.27 * 3.16e7)), zero='Half-life', bad='Mass of the isotope=-2; Its molar mass=60; Half-life=5', miss='Mass of the isotope=2')
bg = 'Background Count'
one(B, bg, 'Counts=1500; in time (all runs)=5.00 min; Background counts=240; in time=10.0 min; Count rate= min-1; Background rate= min-1; Rate less background= min-1', {'Count rate': (300 / 60, 'min-1'), 'Background rate': (24 / 60, 'min-1'), 'Rate less background': '276 min-1'}, zero='Counts=1500; in time (all runs)=0', bad='Count rate=0.2; Background rate=0.5', miss='Counts=1500')
one(B, bg, 'Count rate=12.5; Background rate=0.40', {'Rate less background': '12.1 s-1'})
be = 'Binding Energy'
def binding(K, Z, A, M, mp, mn): d = Z * mp + (A - Z) * mn - M; return d, d * 9e16
for Z, A, Mu in ((2, 4, 4.00151), (26, 56, 55.92067), (92, 235, 234.99345), (3, 7, 7.01436), (6, 12, 11.99671)):          # nuclei, in u, with the proton and the neutron typed in u: no board's data in it but u and e
    one(B, be, 'Protons Z=%d; Nucleons A=%d; The mass is of=the nucleus; Mass=%.5f; Mass of a proton=1.00728 u; Mass of a neutron=1.00867 u' % (Z, A, Mu), lambda K: (lambda d: {'Binding energy': (d * 9e16, 'MeV', 3), 'Per nucleon': (d * 9e16 / A, 'MeV', 3)})((Z * 1.00728 + (A - Z) * 1.00867 - Mu) * K.u))
one(B, be, 'Protons Z=2; Nucleons A=4; The mass is of=the nucleus; Mass=6.645e-27 kg; Mass of a proton=1.673e-27 kg; Mass of a neutron=1.675e-27 kg', lambda K: {'Mass deficit' if K.b == E else 'Mass defect': (5.1e-29, 'kg', 2), 'Binding energy': (5.1e-29 * 9e16, 'MeV'), 'Per nucleon': (5.1e-29 * 9e16 / 4, 'MeV')}, bad='Protons Z=4; Nucleons A=2; The mass is of=the nucleus; Mass=4', miss='Protons Z=2; Nucleons A=4', zero='Protons Z=2; Nucleons A=0; The mass is of=the nucleus; Mass=4')
er = 'Energy of a Reaction'
M_ = lambda K, x: x * K.u * 9e16
for rows, d in (([['R', '1', '2.01355'], ['R', '1', '3.01550'], ['P', '1', '4.00151'], ['P', '1', '1.00867']], 2.01355 + 3.0155 - 4.00151 - 1.00867),
        ([['R', '1', '234.99345'], ['R', '1', '1.00867'], ['P', '1', '140.88344'], ['P', '1', '91.90641'], ['P', '3', '1.00867']], 234.99345 - 140.88344 - 91.90641 - 2 * 1.00867),
        ([['R', '1', '225.97712'], ['P', '1', '221.97036'], ['P', '1', '4.00151']], 225.97712 - 221.97036 - 4.00151)):
    table(B, er, 'The table has=masses in u', rows, lambda K: {'Energy released': (M_(K, d), 'MeV', 3)}, **(dict(miss=[['R', '1', '2.01355']], bad=[['R', '1', '-2'], ['P', '1', '1']]) if len(rows) == 4 else {}))
table(B, er, 'The table has=masses in kg', [['R', '1', '3.9030e-25'], ['P', '1', '3.8364e-25'], ['P', '1', '6.6460e-27']], {'Energy released': (.014e-27 * 9e16, 'MeV', 3)})
table(B, er, 'The table has=binding', [['R', '1', '1786'], ['P', '1', '1170'], ['P', '1', '783']], {'Energy released': '167 MeV'})
table(B, er, 'The table has=BE per', [['R', '235', '7.60'], ['P', '141', '8.40'], ['P', '92', '8.60']], {'Energy released': '190 MeV'})      # 1184.4+791.2-1786=189.6
table(B, er, 'The table has=masses in MeV', [['R', '2', '938.3'], ['P', '1', '1875.6'], ['P', '1', '0.511']], {'Energy released': ((1876.6 - 1876.111) * 1.6e-13, 'MeV', 3)})
em = 'E=mc2'
law(B, em, '', m=('Mass that disappears', '2.50e-28 kg', lambda v: v.E / 9e16), E=('Energy released', '141 MeV', lambda v: v.m * 9e16))
law(B, em, '', m=('Mass that disappears', '0.186 u', lambda v: v.E / 9e16), E=('Energy released', '174 MeV', lambda v: v.m * 9e16))
one(B, em, 'Mass that disappears=1.00 g; in time=1.00 days; Power= GW', {'Energy released': (9e13, 'J'), 'Power': (9e13 / 86400, 'GW')}, zero='Mass that=1; in time=0', bad='Mass that=-1', miss='in time=5')
an = 'Annihilation, Pairs'
E0 = 9.11e-31 * 9e16
one(B, an, 'It is=Annih', {'Rest energy of each': (E0, 'MeV'), 'Energy of a photon': (E0, 'MeV'), 'Its frequency': (E0 / 6.63e-34, 'Hz'), 'Its wavelength': (6.63e-34 * 3e8 / E0, 'm')}, bad='It is=Annih; KE of each particle=-1')
one(B, an, 'It is=Annih; KE of each particle=0.250', {'Energy of a photon': (E0 + 4e-14, 'MeV'), 'Its wavelength': (6.63e-34 * 3e8 / (E0 + 4e-14), 'm')})
one(E, an, 'It is=Annih; Mass of each=938 MeV/c2', {'Rest energy of each': (938e6 * 1.6e-19, 'MeV'), 'Its frequency': (938e6 * 1.6e-19 / 6.63e-34, 'Hz')})
one(B, an, 'It is=Pair', {'Energy of a photon': (2 * E0, 'MeV'), 'Its wavelength': (6.63e-34 * 3e8 / 2 / E0, 'm')})
one(B, an, 'It is=Pair; Energy of a photon=3.00', {'KE of each particle': ((3e6 * 1.6e-19 - 2 * E0) / 2, 'MeV', 2)}, bad='It is=Pair; Energy of a photon=0.900')      # below 2mc2: no pair
one(B, an, 'It is=Pair; Its wavelength=5.00e-13', {'Energy of a photon': (6.63e-34 * 3e8 / 5e-13, 'MeV'), 'KE of each particle': ((6.63e-34 * 3e8 / 5e-13 - 2 * E0) / 2, 'MeV')})
for b, fm, muN, hv in ((E, 'Gamma Absorption', 'Absorption coeff. \xb5', 'Thickness that halves it'), (O, 'X-ray Attenuation', 'Attenuation coeff. \xb5', 'Half-value thickness')):
    law(b, fm, '', i=('Intensity going in', '500', lambda v: v.o * exp(v.m * v.x)), o=('Intensity coming out', '184', lambda v: v.i * exp(-v.m * v.x)), x=('Thickness', '2.00 cm', lambda v: log(v.i / v.o) / v.m), m=(muN, '50.0 m-1', lambda v: log(v.i / v.o) / v.x))
    law(b, fm, '', x=('Thickness', '12.0 mm', lambda v: -log(v.p) / v.m), m=(muN, '0.850 cm-1', lambda v: -log(v.p) / v.x), p=('Percentage through', '36.1 %', lambda v: exp(-v.m * v.x)))
    one(b, fm, hv + '=1.20 cm; Thickness=3.60 cm', {'Percentage through': (.125, '%'), 'Percentage absorbed': (.875, '%'), muN: (log(2) / .012, 'm-1')}, bad='Intensity going in=100; Intensity coming out=150; Thickness=1', zero='Intensity going in=0; Intensity coming out=10; Thickness=1', miss='Intensity going in=100')

# ---------------------------------------------------------------- Stars, medical
px = 'Parallax'
ry = 1.5e11
for p_, d_ in (('0.768', None), ('0.0100', None), ('0.130', None)):
    one(O, px, 'Parallax angle=%s; Distance of the star= pc' % p_, {'Distance of the star': (3.1e16 / float(p_), 'pc'), 'Angle in 6 months': (2 * float(p_) * pi / 648000, 'arcsec', 4 if p_ == '0.768' else 3)}, zero='Parallax angle=0', bad='Parallax angle=-0.5', miss='Distance of the star= ly')
    one(O, px, 'Parallax angle=%s; Distance of the star= ly' % p_, {'Distance of the star': (3.1e16 / float(p_), 'ly')})
one(O, px, 'Distance of the star=4.25 ly', {'Parallax angle': (3.1e16 / 4.25 / 9.5e15 * pi / 648000, 'arcsec')}); one(O, px, 'Angle in 6 months=0.0500', {'Distance of the star': (40 * 3.1e16, 'pc')})
law(E, px, '', r=("Radius of Earth's orbit", '1.50e11 m', lambda v: v.d * tan(v.p)), p=('Parallax angle', '3.72e-6 rad', lambda v: atan(v.r / v.d)), d=('Distance of the star', '4.03e16 m', lambda v: v.r / tan(v.p)))
law(E, px, '', r=("Radius of Earth's orbit", '1.50e8 km', lambda v: v.d * tan(v.p)), p=('Parallax angle', '0.130 arcsec', lambda v: atan(v.r / v.d)), d=('Distance of the star', '2.38e17 m', lambda v: v.r / tan(v.p)))
one(E, px, "Radius of Earth's orbit=1.50e11; Angle in 6 months=4.00e-6", {'Distance of the star': (7.5e16, 'm')}, zero="Radius of Earth's orbit=1.5e11; Parallax angle=0", bad="Radius of Earth's orbit=1.5e11; Parallax angle=-2e-6", miss='Distance of the star= m')
bb = {E: 'Black Body Radiation', O: 'Star: Wien and Stefan'}
wc = lambda b: '' if b == E else 'Wien constant, m K=2.90e-3'
for b, W_ in ((E, 2.898e-3), (O, 2.9e-3)):
    law(b, bb, '', given=wc(b), L=('Peak wavelength', '500 nm', lambda v: W_ / v.T), T=('Surface temperature', '5800 K', lambda v: W_ / v.L))
    law(b, bb, '', given=wc(b), L=('Peak wavelength', '0.966 \xb5m', lambda v: W_ / v.T), T=('Surface temperature', '3000 K', lambda v: W_ / v.L))
law(B, bb, '', L=('Luminosity', '3.85e26 W', lambda v: 4 * pi * v.r ** 2 * 5.67e-8 * v.T ** 4), r=('Radius', '6.96e8 m', lambda v: sqrt(v.L / 4 / pi / 5.67e-8) / v.T ** 2), T=('Surface temperature', '5780 K', lambda v: (v.L / 4 / pi / 5.67e-8 / v.r ** 2) ** .25))
law(B, bb, '', only='LT', L=('Luminosity', '1.47e27 W', lambda v: v.A * 5.67e-8 * v.T ** 4), A=('Surface area', '2.59e18 m2', lambda v: v.L / 5.67e-8 / v.T ** 4), T=('Surface temperature', '10000 K', lambda v: (v.L / 5.67e-8 / v.A) ** .25))
law(B, bb, '', L=('Luminosity', '3.85e26 W', lambda v: v.I * 4 * pi * v.d ** 2), d=('Distance from Earth', '1.50e11 m', lambda v: sqrt(v.L / 4 / pi / v.I)), I=('Intensity at Earth', '1360 W m-2', lambda v: v.L / 4 / pi / v.d ** 2))
no(B, bb, 'Radius=7e8; Surface temperature=-300 \xb0C', bad='Radius=7e8; Surface temperature=-300 \xb0C', zero='Radius=7e8; Surface temperature=0', miss='Luminosity= W')
no(O, bb, 'Peak wavelength=500', bad='Peak wavelength=500')                                                         # OCR prints no Wien constant: it must be asked for
ts = 'Two Stars Compared'
one(B, ts, 'Radius of star 1=1.40e9; Temperature of star 1=9900; Radius of star 2=6.96e8; Temperature of star 2=5800', {'Radius 1 / radius 2': (1.4e9 / 6.96e8, ''), 'Luminosity 1 / lum. 2': ((1.4e9 / 6.96e8) ** 2 * (99 / 58) ** 4, '')}, zero='Radius of star 2', miss='Radius of star 1=1e9', bad='Radius of star 1=-1; Temperature of star 1=9900; Radius of star 2=6.96e8; Temperature of star 2=5800')
one(B, ts, 'Peak wavelength of 1=290; Peak wavelength of 2=725; Temperature of star 2=4000', {'Temperature of star 1': (1e4, 'K')})
one(B, ts, 'Peak wavelength of 1=966; Peak wavelength of 2=500; Luminosity 1 / lum. 2=1200', {'Radius 1 / radius 2': (sqrt(1200) * (966 / 500) ** 2, '')})
one(B, ts, 'Luminosity 1 / lum. 2=25.0; Temperature of star 1=4000; Temperature of star 2=6000', {'Radius 1 / radius 2': (5 * 2.25, '')})
one(B, ts, 'Luminosity 1 / lum. 2=0.0100; Distance from star 2=1.00; As bright from 1 at= AU', {'As bright from 1 at': (.1 * 1.5e11, 'AU')})
hl = "Hubble's Law"
for H, d_ in (('70.0', '100'), ('67.4', '25.0'), ('72.0', '650')):
    law(B, hl, '', near=.04, v=('Speed away', '%.3g km s-1' % (float(H) * float(d_)) if float(H) * float(d_) < 1e4 else '46800 km s-1', lambda v: v.H * v.d), d=('Distance', d_ + ' Mpc', lambda v: v.v / v.H), H=('Hubble constant', H + ' km s-1 Mpc-1', lambda v: v.v / v.d))
one(B, hl, 'Hubble constant=2.20e-18 s-1; Red shift=0.0500; Distance= m', {'Distance': (.05 * 3e8 / 2.2e-18, 'm'), 'Speed away': (1.5e7, 'km s-1')}, zero='Hubble constant=0; Speed away=5', bad='Hubble constant=-70', miss='Speed away=5000')
dr, rz = 'Doppler, Red Shift', {E: 'Red shift z', O: 'Red shift'}
law(B, dr, 'Measured=wave', a=('Wavelength in the lab', '656 nm', lambda v: v.b / (1 + v.v / 3e8)), b=('Wavelength seen', '680 nm', lambda v: v.a * (1 + v.v / 3e8)), v=('Speed away', '1.10e7 m s-1', lambda v: 3e8 * (v.b - v.a) / v.a), only='b')
one(B, dr, 'Measured=wave; Wavelength in the lab=656.3; Wavelength seen=654.1', lambda K: {'Change of wavelength': '-2.2 nm', of(rz, K.b): (-2.2 / 656.3, '', 3), 'Speed away': (-2.2 / 656.3 * 3e8, 'm s-1')}, zero='Measured=wave; Wavelength in the lab=0; Wavelength seen=654', bad='Measured=wave; Wavelength in the lab=-656; Wavelength seen=654', miss='Measured=wave; Wavelength in the lab=656')      # towards us
one(B, dr, 'Measured=wave; Wavelength in the lab=500.0; Change of wavelength=25.0; Speed away= c', lambda K: {of(rz, K.b): (.05, ''), 'Speed away': (.05 * 3e8, 'c')})
one(B, dr, 'Measured=freq; Frequency sent out=1420.4 MHz; Frequency seen=1418.0 MHz', {'Speed away': (2.4 / 1420.4 * 3e8, 'm s-1')})
ur = 'Ultrasound Reflection'
def refl(a, b): return ((b - a) / (b + a)) ** 2
for a, b_ in (('1.63e6', '7.80e6'), ('429', '1.63e6'), ('1.38e6', '1.70e6'), ('3.00e6', '3.00e6'), ('7.80e6', '1.38e6')):
    f_ = refl(float(a), float(b_))
    one(O, ur, 'Impedance Z1=%s; Impedance Z2=%s' % (a, b_), {'Fraction reflected': (f_, '') if .99 > f_ > 0 else '0.999' if f_ else '0', 'Percentage reflected': (f_, '%') if .99 > f_ > 0 else '99.9 %' if f_ else '0 %'}, zero='Impedance Z1=0; Impedance Z2=0', bad='Impedance Z1=-1; Impedance Z2=1e6', miss='Impedance Z1=1e6')
one(O, ur, 'Density 1=1060; Speed of sound in 1=1540; Density 2=1900; Speed of sound in 2=4080', {'Impedance Z1': (1060 * 1540, 'kg m-2 s-1'), 'Impedance Z2': (1900 * 4080, 'kg m-2 s-1'), 'Fraction reflected': (refl(1060 * 1540, 1900 * 4080), '')})
ud = 'Ultrasound Doppler'
law(O, ud, '', near=.02, f=('Frequency sent out', '5.00 MHz', lambda v: v.d * v.c / 2 / v.v / cos(v.t)), d=('Change of frequency', '1620 Hz', lambda v: 2 * v.f * v.v * cos(v.t) / v.c), v=('Speed of the blood', '0.500 m s-1', lambda v: v.d * v.c / 2 / v.f / cos(v.t)), t=('Angle beam to flow', '60.0 \xb0', lambda v: acos(v.d * v.c / 2 / v.f / v.v)), c=('Speed of ultrasound', '1540 m s-1', lambda v: 2 * v.f * v.v * cos(v.t) / v.d))
no(O, ud, 'Frequency sent out=5; Speed of the blood=0.5; Angle=90; Change of frequency=1600; Speed of ultrasound=1540', bad='Frequency sent out=5; Speed of the blood=0.5; Change of frequency=5000; Speed of ultrasound=1540')           # a cosine over 1

# ---------------------------------------------------------------- the letters and constants that differ, angles in radians, more signs and refusals
rf = 'Refraction, Critical'
for n1, n2, i_ in ((1, 1.52, 40), (1.33, 1, 35), (1.5, 1.33, 50), (1, 2.42, 80), (1.46, 1.44, 70)):
    one(B, rf, 'Find=Refraction; n of where=%.2f; n of the other=%.2f; Angle of incidence=%.1f' % (n1, n2, i_), {'Angle of refraction': (asin(n1 * sin(radians(i_)) / n2), '\xb0')}, **(dict(bad='Find=Refraction; n of where=1; n of the other=1.5; Angle of incidence=95', miss='Find=Refraction; n of where=1.5', zero='Find=Refraction; n of where=0; n of the other=1.5; Angle of incidence=30') if n1 == 1 else {}))
one(B, rf, 'Find=Refraction; n of where=1.50; n of the other=1.00; Angle of incidence=60.0', {'The ray': 'is totally reflected', 'Critical angle': (asin(1 / 1.5), '\xb0'), 'Angle of reflection': '60.0 \xb0'})
one(B, rf, 'Find=Critical; n of where=1.52; n of the other=1.33', {'Critical angle': (asin(1.33 / 1.52), '\xb0')}, bad='Find=Critical; n of where=1.00; n of the other=1.50')
one(B, rf, 'Find=Refraction; n of where=1.00; Angle of incidence=0.700 rad; Angle of refraction=0.440 rad', {'n of the other side': (sin(.7) / sin(.44), '')})
one(O, c2, 'Known after it=one; Mass 1=0.200; Speed of 1 before=5.00; Mass 2=0.300; Speed of 1 after=3.00; Direction of 1 after=0.700 rad', (lambda q: {'Speed of 2 after': (q[0], 'm s-1')})(after(.2, 5, .3, 0, 0, 3, degrees(.7))))
one(E, ke, 'Mass=2.00; Speed=3.00; Angle to a line=120', {'Momentum': (6, 'kg m s-1'), 'Momentum along it': (-3, 'kg m s-1')})
sn = 'Ultrasound Scan'
one(O, sn, 'Speed of sound=1540; Time there and back=65.0; Frequency=3.50', {'Depth or thickness': (1540 * 65e-6 / 2, 'm'), 'Wavelength': (1540 / 3.5e6, 'mm')}, bad='Speed of sound=1540; Time there and back=-65', zero='Speed of sound=0; Time there and back=65', miss='Time there and back=65')
one(O, 'X-ray Tube', 'Tube voltage=100; Tube current=30.0', {'Greatest photon energy': (1.6e-14, 'J'), 'Greatest frequency': (1.6e-14 / 6.63e-34, 'Hz'), 'Shortest wavelength': (6.63e-34 * 3e8 / 1.6e-14, 'm'), 'Power put in': (3000, 'W')}, zero='Tube voltage=0', bad='Tube voltage=-100', miss='Tube current=30')
pp = 'Photoelectric Effect'
one(O, pp, 'Frequency of light=1.00e15; Work function=2.28', (lambda k_: {'Threshold frequency': (2.28 * 1.6e-19 / 6.63e-34, 'Hz')})(0))
one(O, pp, 'Frequency of light=5.00e14; Work function=2.28', {'Photoelectrons': 'none', 'Photon energy': (6.63e-34 * 5e14, 'J')})
dp = 'Deflected by Plates'
def plates(q, m_, u, L, V_, d): a = q * V_ / d / m_; t = L / u; return {'Sideways distance': (a * t * t / 2, 'm'), 'Angle it turns': (atan(a * t / u), '\xb0')}
one(B, dp, 'Particle=Electron; Speed going in=3.00e7; Length of plates=5.00; Voltage across=100; Plates apart=2.00', plates(1.6e-19, 9.11e-31, 3e7, .05, 100, .02), zero='Plates apart', miss='Particle=Electron; Speed going in=3e7')
one(B, dp, 'Particle=Proton; Speed going in=1.00e6; Length of plates=8.00; Voltage across=400; Plates apart=4.00', lambda K: plates(1.6e-19, K.mp, 1e6, .08, 400, .04))
one(B, dp, 'Particle=Alpha; Speed going in=1.50e6; Length of plates=10.0; Voltage across=500; Plates apart=5.00', lambda K: plates(3.2e-19, 6.646e-27 if K.b == O else 6.64e-27, 1.5e6, .1, 500, .05))
one(B, db, 'Particle=Another; Mass=1.00 u; Speed=2.00e4', lambda K: {'de Broglie wavelength': (6.63e-34 / K.u / 2e4, 'm')})
one(E, db, 'Particle=Another; Mass=938 MeV/c2; Speed=1.00e6', {'de Broglie wavelength': (6.63e-34 / (938e6 * 1.6e-19 / 9e16) / 1e6, 'm')})
# ---------------------------------------------------------------- faults found by hand, mended since
# 1.6x10^-19 on a row in e is a charge in coulombs: no charge is that part of an electron
def wrong(boards, form, vals, table=None): no(boards, form, vals, bad=table or vals, **({'table': table} if table else {}))        # refused
for f_, rest in ((uf, 'Voltage across=200; Plates apart=0.01'), (cf, 'Speed=3e6; Flux density=0.5'), (db, 'Accelerated through=100'), (dp, 'Speed going in=2e6; Length of plates=5; Voltage across=100; Plates apart=1')):
    wrong(B, f_, 'Particle=Another; Mass=1.67e-27; Charge=1.6e-19; ' + rest)
# the 3 neutrons of a fission left out; 1 nucleon before and 141 after
wrong(B, er, 'The table has=masses in u', table=[['R', '1', '235.044'], ['R', '1', '1.0087'], ['P', '1', '140.914'], ['P', '1', '91.926']])
wrong(B, er, 'The table has=BE per', table=[['R', '1', '7.6'], ['P', '141', '8.4']])
# the photon as the books give it, 0.3 % under the form's own rest energy
one(B, an, 'It is=Annih; Energy of a photon=0.512', {'Its wavelength': (6.63e-34 * 3e8 / (.512 * 1.6e-13), 'm')})
one(B, an, 'It is=Annih; Energy of a photon=0.511', {'Its frequency': (.511 * 1.6e-13 / 6.63e-34, 'Hz')})
one(B, an, 'It is=Pair; Energy of a photon=1.02', {'Its frequency': (1.02 * 1.6e-13 / 6.63e-34, 'Hz')})
one(B, sh, 'It starts=in the; Amplitude=0.0500; Period=1.60; Displacement=-0.0200', {'Time t': ((pi + asin(.4)) * 1.6 / 2 / pi, 's'), 'Speed there': (2 * pi / 1.6 * sqrt(.05 ** 2 - .02 ** 2), 'm s-1')})
one(B, mr, 'Use=Root mean', {'Root mean square': (sqrt(50 / 3), '')}, table=[['3.00'], ['4.00'], ['-5.00']], work=['(-5)^{2}'])
one(B, ts, 'Radius of star 1=2.00e9; Radius of star 2=1.00e9; Temperature of star 1=5000; Temperature of star 2=5000', {'Luminosity 1 / lum. 2': (4, '')}, work=['(r1/r2)^{2}'])
# ---------------------------------------------------------------- to five cases each
for c_, t_, cb, tb in ((5400, 300, 180, 600), (912, 120, 150, 300), (12000, 120, 360, 1200)):
    one(B, bg, 'Counts=%d; in time (all runs)=%d; Background counts=%d; in time=%d' % (c_, t_, cb, tb), {'Count rate': (c_ / t_, 's-1'), 'Background rate': (cb / tb, 's-1')})
law(B, cf, 'Particle=Proton', v=('Speed', '4.00e6 m s-1', lambda v: v.r * v.B * 1.6e-19 / v.K.mp), B=('Flux density', '0.418 T', lambda v: v.K.mp * v.v / v.r / 1.6e-19), r=('Radius of its circle', '0.100 m', lambda v: v.K.mp * v.v / v.B / 1.6e-19))
one(B, dp, 'Particle=Electron; Speed going in=2.50e7; Length of plates=4.00; Field strength=8.00e3', (lambda a, t: {'Sideways distance': (a * t * t / 2, 'm'), 'Angle it turns': (atan(a * t / 2.5e7), '\xb0')})(1.6e-19 * 8e3 / 9.11e-31, .04 / 2.5e7))
law(B, dr, 'Measured=wave', v=('Speed away', '1.50e7 m s-1', lambda v: 3e8 * v.d / v.a), a=('Wavelength in the lab', '434 nm', lambda v: v.d * 3e8 / v.v), d=('Change of wavelength', '21.7 nm', lambda v: v.a * v.v / 3e8))
law(E, ds, '', near=.02, L=('Wavelength', '530 nm', lambda v: v.x * v.a / v.D), a=('Slit separation', '0.250 mm', lambda v: v.L * v.D / v.x), x=('Fringe spacing', '3.18 mm', lambda v: v.L * v.D / v.a), D=('Slits to screen', '1.50 m', lambda v: v.x * v.a / v.L))
law(O, ds, '', near=.02, L=('Wavelength', '530 nm', lambda v: v.x * v.a / v.D), a=('Slit separation', '0.250 mm', lambda v: v.L * v.D / v.x), x=('Fringe separation', '3.18 mm', lambda v: v.L * v.D / v.a), D=('Slits to screen', '1.50 m', lambda v: v.x * v.a / v.L))
table(O, mr, 'Resolution=0.01', [['0.52'], ['0.54'], ['0.59']], {'Mean': '0.55', 'Uncertainty (\xb1)': '0.035', 'Percentage uncertainty': '6.4 %'})
table(O, mr, 'Resolution=0.5', [['0.52'], ['0.54'], ['0.59']], {'Mean': '0.55', 'Uncertainty (\xb1)': '0.50'})      # never less than the resolution
table(B, mr, 'Mean, to find one more=5.0', [['5.1'], ['5.2']], {'The other reading': '4.7'})
table(B, mr, 'Use=All but', [['5.1'], ['5.2'], ['9.0'], ['5.0']], {'Mean': '5.1', 'Uncertainty (\xb1)': '0.10'})
one(E, pp, 'Frequency of light=1.00e15; Work function=2.28', {'Maximum KE': (6.63e-19 - 2.28 * 1.6e-19, 'J'), 'Stopping potential': (6.63 / 1.6 - 2.28, 'V'), 'Maximum speed': (sqrt(2 * (6.63e-19 - 2.28 * 1.6e-19) / 9.11e-31), 'm s-1')})
one(O, pp, 'Wavelength of light=300; Work function=3.65', {'Photon energy': (6.63e-34 * 3e8 / 3e-7, 'J')})
law(O, sn, '', c=('Speed of sound', '1540 m s-1', lambda v: 2 * v.d / v.t), t=('Time there and back', '65.0 \xb5s', lambda v: 2 * v.d / v.c), d=('Depth or thickness', '0.0500 m', lambda v: v.c * v.t / 2))
law(O, 'X-ray Tube', '', V=('Tube voltage', '60.0 kV', lambda v: 6.63e-34 * 3e8 / v.L / 1.6e-19), L=('Shortest wavelength', '2.07e-11 m', lambda v: 6.63e-34 * 3e8 / v.V / 1.6e-19))
one(O, g_, "Gradient=5.00; Worst line's gradient=5.40; Intercept on y=2.00; Worst line's intercept=1.70", {"Gradient's uncertainty": '0.40', 'Percentage uncertainty': '8.00 %', "Intercept's uncertainty": '0.30', 'Percentage of it': '15 %'})
# ---------------------------------------------------------------- the forms that differ only in a name or a unit: to five as well
for x1, y1, x2, y2 in ((0, 3, 6, 0), (-2, -1, 3, 9), (.5, 12.5, 4.5, 2.5), (1, 4, 3, 10)):
    one(B, g_, 'x of point 1=%.2f; y of point 1=%.2f; x of point 2=%.2f; y of point 2=%.2f' % (x1, y1, x2, y2), (lambda m_: {'Gradient': (m_, ''), 'Intercept on y': (y1 - m_ * x1, ''), 'Meets the x axis at': (x1 - y1 / m_, '')})((y2 - y1) / (x2 - x1)))
one(B, g_, 'Gradient=2.50; Intercept on y=-3.00', {'Meets the x axis at': (1.2, '')})
one(B, gr, 'Its mass=6.42e23; Its radius=3390 km; Height above=400 km; Mass there=1200', (lambda G_, r_: {'Field strength g': (G_ / r_ ** 2, 'N kg-1'), 'Potential V': (-G_ / r_, 'J kg-1'), 'Force on it': (1200 * G_ / r_ ** 2, 'N'), 'Its potential energy': (-1200 * G_ / r_, 'J')})(6.67e-11 * 6.42e23, 3.79e6))
one(B, gr, 'Its mass=5.97e24; Its radius=6.37e6; Height above=0', {'Field strength g': (6.67e-11 * 5.97e24 / 6.37e6 ** 2, 'N kg-1'), 'Escape velocity': (sqrt(2 * 6.67e-11 * 5.97e24 / 6.37e6), 'm s-1')})
pw_ = lambda L_, W_: (lambda k_: {'Photon energy': (6.63e-34 * 3e8 / L_, 'J'), 'Maximum KE': (k_, 'J'), 'Stopping potential': (k_ / 1.6e-19, 'V'), 'Maximum speed': (sqrt(2 * k_ / 9.11e-31), 'm s-1')})(6.63e-34 * 3e8 / L_ - W_)
one(B, pp, 'Wavelength of light=250; Work function=2.28', pw_(250e-9, 2.28 * 1.6e-19))
one(B, pp, 'Wavelength of light=0.180 \xb5m; Work function=6.90e-19 J', pw_(180e-9, 6.9e-19))
one(B, pp, 'Frequency of light=1.20e15; Stopping potential=2.65; Work function= eV', {'Work function phi': (6.63e-34 * 1.2e15 - 2.65 * 1.6e-19, 'eV'), 'Maximum KE': (2.65 * 1.6e-19, 'J')})
one(B, pp, 'Threshold frequency=5.60e14; Work function= eV', {'Work function phi': (6.63e-34 * 5.6e14, 'eV')})
one(E, pp, 'Frequency of light=5.00e14; Work function=2.28', {'Photoelectrons': 'none'})
one(O, sn, 'Speed of sound=4080; Time there and back=9.80; Frequency=5.00 MHz', {'Depth or thickness': (4080 * 4.9e-6, 'm'), 'Wavelength': (4080 / 5e6, 'mm')})
for kV, mA in ((80, 12.5), (35, 200)): one(O, 'X-ray Tube', 'Tube voltage=%.1f; Tube current=%.1f' % (kV, mA), {'Greatest photon energy': (kV * 1.6e-16, 'J'), 'Shortest wavelength': (6.63e-34 * 3e8 / kV / 1.6e-16, 'm'), 'Power put in': (kV * mA, 'W')})

# ---------------------------------------------------------------- the file
def lines():
    r, last = [], None
    for i, (f, vals, want, more) in enumerate(OUT):
        if f != last: r.append('    # ' + f)
        last = f
        r.append('    ' + ascii((f, vals, want or {}, more)) + ',')
    return r
if __name__ == '__main__':
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sci_physind_cases.py')
    A, Z = '    # worked out by v210physind_check.py --write\n', '    # end of the worked-out part\n'
    s = open(here).read()
    a, z = s.index(A) + len(A), s.index(Z)
    new = '\n'.join(lines()) + '\n'
    for x in BAD: print('typed value and formula disagree:', x)
    if '--write' in sys.argv: open(here, 'w').write(s[:a] + new + s[z:])
    elif s[a:z] != new: sys.exit('sci_physind_cases.py is not what this works out')
    print('%d cases, %d answers, on %d forms' % (len(OUT), sum(len(w or {}) for _, _, w, _ in OUT), len({f for f, _, _, _ in OUT})))
    sys.exit(bool(BAD))
