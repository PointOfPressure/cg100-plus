#!/usr/bin/env python3
"""Physics for Edexcel (9PH0) and OCR A (H556): cases with each value worked out here from its definition, by other arithmetic than the program's
where that is possible (an equation solved by bisection, both sides of a collision added up), never from the program's own output.
sci_phys_cases.py takes CASES from here for scitest.py.
    tests/v210phys_check.py             prints them, a line a case
w(board, form, values, {answer: (value, figures, unit) or its text}, ...): the rest is scitest.py's (unit, zero, miss, bad, work, table).
The questions and numbers are our own; the constants are those of each board's sheet, below."""
from math import pi, sin, cos, tan, asin, atan, atan2, acos, sqrt, exp, log, log10, hypot, radians as R, degrees as D
E, O, B = 'Edexcel', 'OCR', ['Edexcel', 'OCR']
h, c, e, G, eps, g, k, SB, me = 6.63e-34, 3e8, 1.6e-19, 6.67e-11, 8.85e-12, 9.81, 1.38e-23, 5.67e-8, 9.11e-31      # on both sheets
# Edexcel's list of data (P57019RRA, 2022), pages 2 to 6: a proton, u, the Coulomb law constant, Wien. (No neutron, no R, no NA. An alpha: 4 u)
EDX = dict(mp=1.67e-27, u=1.66e-27, k=8.99e9, wien=2.898e-3, ma=4*1.66e-27)
# OCR's booklet (CST992, 2025), pages 2 and 3
OCR = dict(mp=1.673e-27, mn=1.675e-27, ma=6.646e-27, u=1.661e-27, R=8.31, NA=6.02e23, pc=3.1e16, ly=9.5e15, yr=3.16e7)
CASES = []
def w(board, form, vals, want, **more):
    def text(x):
        if isinstance(x, str): return x
        v, sf, *u = x
        v *= 1 + 1e-12                                   # (a half goes up, as at school)
        return ('%.*e %s' % (sf - 1, v, u[0] if u else '')).strip()
    CASES.append((form, vals, {a: text(b) for a, b in want.items()}, dict(more, board=board)))
def root(f, a, b):                                      # f(x)=0 between a and b, by halving
    for _ in range(200):
        m = (a + b) / 2
        if (f(a) > 0) == (f(m) > 0): a = m
        else: b = m
    return a
U, P, DG = 'Uncertainty (\xb1)', 'Percentage uncertainty', '\xb0'

# --- Practical skills. One reading: Edexcel half the resolution, OCR the whole one unless it is a scale read between its marks
f = '% Uncertainty'
w(E, f, 'Value=2.40; Resolution=0.02', {U: (.01, 1), P: (100*.01/2.4, 2, '%'), 'Smallest it can be': (2.39, 3), 'Largest it can be': (2.41, 3)}, zero='Value', miss='Value=2.40', bad='Value=2.4; Resolution=-0.02', work=['repeatable'])
w(E, f, 'Value=64; Resolution=1; Its uncertainty=the whole', {U: (1, 1), P: (100/64, 2, '%')})
w(E, f, 'Value=152; Resolution=1; Its uncertainty=half of it', {U: (1, 1), P: (100/152, 2, '%')})
w(E, f, 'Value=9.6; Uncertainty=0.3; Accepted=9.81', {P: (100*.3/9.6, 2, '%'), 'Percentage difference': (100*.21/9.81, 2, '%')}, work=['is in the range', 'an accurate result'])
w(E, f, 'Value=9.1; Uncertainty=0.2; Accepted=9.81', {'Percentage difference': (100*.71/9.81, 2, '%')}, work=['is not in the range', 'not an accurate result'])
w(E, f, 'Value=50.0; Percentage uncertainty=4.0', {U: (2, 2), 'Smallest it can be': (48, 2), 'Largest it can be': (52, 2)})
w(E, f, 'Value=1.5; Resolution=0.5', {U: (.25, 2), P: (100*.25/1.5, 2, '%')}, work=['not a precise'])
w(O, f, 'Value=2.40; Resolution=0.02', {U: (.02, 1), P: (100*.02/2.4, 2, '%')}, zero='Value', miss='Value=2.40', bad='Value=2.4; Resolution=-0.02')
w(O, f, 'Value=36.0; Resolution=0.5; Its uncertainty=half the', {U: (.25, 2), P: (100*.25/36, 2, '%')})
w(O, f, 'Value=250; Resolution=1; Its uncertainty=half of it', {U: (1, 1), P: (.4, 1, '%')})
w(O, f, 'Value=9.6; Uncertainty=0.3; Accepted=9.81', {P: (100*.3/9.6, 2, '%'), 'Percentage difference': (100*.21/9.81, 2, '%')}, work=['they agree'])
w(O, f, 'Value=1.20; Percentage uncertainty=5.0', {U: (.06, 2)})
f = 'Mean of Readings'
w(E, f, 'Resolution=1', {'Mean': '64', U: (.5, 1), P: (100*.5/64, 2, '%')}, table=[['64'], ['64'], ['64']], miss=[['64']], work=['half the resolution'])
w(E, f, '', {'Mean': '64', U: (2.5, 2), P: (100*2.5/64, 2, '%')}, table=[['66'], ['65'], ['61']])
w(E, f, 'Uncertainty=the furthest', {'Mean': '64', U: (3, 1), P: (100*3/64, 2, '%')}, table=[['66'], ['65'], ['61']], work=['furthest from the mean'])
w(E, f, 'Uncertainty=the furthest; Resolution=0.01', {'Mean': '0.42', U: (.02, 1)}, table=[['0.40'], ['0.42'], ['0.43'], ['0.43']])
w(E, f, 'Resolution=0.1', {'Mean': '12.3', U: (.05, 1), P: (100*.05/12.3, 2, '%')}, table=[['12.3'], ['12.3']])
w(E, f, 'Use=All but', {'Mean': '3.21', U: (.01, 1)}, table=[['3.20'], ['3.21'], ['3.22'], ['3.90'], ['3.21']])
w(E, f, 'Use=Root', {'Root mean square': (sqrt((9 + 16 + 25)/3), 3)}, table=[['3.00'], ['4.00'], ['5.00']])
f = 'Combine Uncertainties'
w(B, f, 'The values=added; Number=0.5', {'Result': '1.4', U: '0.1', P: (100*.1/1.4, 2, '%')}, table=[['25.4', '0.1', '', ''], ['22.6', '0.1', '', '-1']], work=['Times 0.5'], miss=[['', '0.1', '', '']], bad=[['5', '-1', '', '']])
w(B, f, 'The values=added', {'Result': '15.0', U: '0.3', P: '2 %'}, table=[['20.0', '0.1', '', ''], ['5.0', '0.2', '', '-1']])
w(B, f, 'The values=added; Number=2', {'Result': '48.0', U: '0.6'}, table=[['12.0', '0.1', '', ''], ['12.0', '0.2', '', '']])
w(B, f, 'The values=added; Number=-1', {'Result': '-3.0', U: '0.2'}, table=[['4.0', '0.1', '', ''], ['1.0', '0.1', '', '-1']])
w(B, f, 'The values=added; Number=0.25', {'Result': '2.50', U: '0.01'}, table=[['10.00', '0.04', '', '']])
w(B, f, 'Number=0.785398', {P: (2*100*.02/1.5 + 100*.1/8, 3, '%')}, table=[['1.50', '0.02', '', '2'], ['8.0', '0.1', '', '']], zero=[['0', '1', '', '']])
f = 'Gradient of a Graph'
w(E, f, 'x of point 1=1.0; y of point 1=2.0; x of point 2=5.0; y of point 2=14.0', {'Gradient': '3.0', 'Intercept on y': '-1.0'}, miss='x of point 1=1', bad='x of point 1=1; y of point 1=2; x of point 2=1; y of point 2=4')
w(O, f, "Gradient=-0.40; Intercept on y=1.52; Worst line's intercept=1.47", {"Intercept's uncertainty": (.05, 3), 'Percentage of it': (100*.05/1.52, 3, '%')})
w(O, f, "x of point 1=0; y of point 1=4.0; x of point 2=10.0; y of point 2=9.0; Worst line's gradient=0.56; Worst line's intercept=3.7", {'Gradient': '0.50', 'Intercept on y': '4.0', "Gradient's uncertainty": (.06, 1), "Intercept's uncertainty": (.3, 1), 'Percentage of it': (7.5, 2, '%')}, miss='x of point 1=1', bad='x of point 1=1; y of point 1=2; x of point 2=1; y of point 2=4')
w(O, f, "Gradient=2.0; Intercept on y=-0.80; Worst line's intercept=-0.90", {"Intercept's uncertainty": (.1, 1), 'Percentage of it': (12.5, 2, '%')})
w(O, f, "Gradient=2.0; Intercept on y=6.0; Intercept's uncertainty=0.3", {'Percentage of it': (5, 2, '%')})
w(O, f, "x of point 1=2.0; y of point 1=5.0; x of point 2=6.0; y of point 2=3.0; Worst line's intercept=6.6", {'Gradient': '-0.50', 'Intercept on y': '6.0', "Intercept's uncertainty": (.6, 1), 'Percentage of it': (10, 2, '%')})

# What a gradient stands for: y=mx+c beside the law, one graph a case or more
f = 'Graphs: Mechanics'
w(B, f, 'Gradient=4.90', {'Acceleration': (2*4.9, 3, 'm s-2')}, unit='Gradient=490 cm s-2', zero='Gradient', miss='', bad='Gradient=-4.9')
w(B, f, 'Acceleration=9.81', {'Gradient': (9.81/2, 3, 'm s-2')})
w(B, f, 'Graph=v2; Gradient=3.6', {'Acceleration': (3.6/2, 2, 'm s-2')}, unit='Graph=v2; Gradient=360 cm s-2')
w(B, f, 'Graph=v2; Gradient=19.4', {'Acceleration': (19.4/2, 3, 'm s-2')})
for b, n in ((E, 'Stiffness k'), (O, 'Force constant k')):
    w(b, f, 'Graph=F against; Gradient=0.245 N cm-1', {n: (.245/.01, 3, 'N m-1')}, unit='Graph=F against; Gradient=24.5')
    w(b, f, 'Graph=T2 against m; Gradient=1.62', {n: ((2*pi)**2/1.62, 3, 'N m-1')}, unit='Graph=T2 against m; Gradient=0.00162 s2 g-1', zero='Graph=T2 against m; Gradient=0')
    w(b, f, 'Graph=T2 against m; %s=25.0' % n, {'Gradient': ((2*pi)**2/25, 3, 's2 kg-1')})
w(B, f, 'Graph=stress; Gradient=118 GPa', {'Young modulus': (118e9, 3, 'Pa')}, unit='Graph=stress; Gradient=1.18e11 Pa')
w(B, f, 'Graph=T2 against l; Gradient=4.02', {'g': ((2*pi)**2/4.02, 3, 'N kg-1')}, unit='Graph=T2 against l; Gradient=0.0402 s2 cm-1', bad='Graph=T2 against l; Gradient=-4')
w(B, f, 'Graph=T2 against l; g=9.81', {'Gradient': ((2*pi)**2/9.81, 3, 's2 m-1')})
w(B, f, 'Graph=v against r2; Gradient=1.45e4; Density of the balls=7800; Density of the liquid=1260', {'Viscosity': (2*9.81*(7800 - 1260)/(9*1.45e4), 3, 'Pa s')}, unit='Graph=v against r2; Gradient=14.5 mm-1 s-1; Density of the balls=7.8 g cm-3; Density of the liquid=1.26 g cm-3', miss='Graph=v against r2; Gradient=1.45e4', bad='Graph=v against r2; Gradient=1.45e4; Density of the balls=1000; Density of the liquid=1260')
f = 'Graphs: Circuits'
w(B, f, 'Gradient=8.75; Diameter=0.272', {'Resistivity': (8.75*pi*(.136e-3)**2, 3, 'ohm m')}, unit='Gradient=0.0875 ohm cm-1; Diameter=2.72e-4 m', zero='Gradient', miss='Gradient=8.75', bad='Gradient=-8.75; Diameter=0.272')
w(B, f, 'Gradient=2.0; or its area=0.24', {'Resistivity': (2*.24e-6, 2, 'ohm m')})
w(B, f, 'Resistivity=4.9e-7; or its area=0.070', {'Gradient': (4.9e-7/7e-8, 2, 'ohm m-1')})
w(B, f, 'Graph=V; Gradient=-0.80; Intercept=1.52', {'Internal resistance': (.8, 2, 'ohm'), 'Emf': (1.52, 3, 'V')}, unit='Graph=V; Gradient=-8.0e-4 V mA-1; Intercept=1520 mV')
w(B, f, 'Graph=V; Gradient=-2.5', {'Internal resistance': (2.5, 2, 'ohm')}, miss='Graph=V')
w(B, f, 'Graph=ln V; Gradient=-0.0455; Resistance=100 kohm', {'Time constant': (1/.0455, 3, 's'), 'Capacitance': (1e6/(.0455*1e5), 3, '\xb5F')}, unit='Graph=ln V; Gradient=-4.55e-5 ms-1; Resistance=1.00e5', zero='Graph=ln V; Gradient=0')
w(B, f, 'Graph=ln V; Gradient=-0.200; Capacitance=470', {'Time constant': (5, 3, 's'), 'Resistance': (5/470e-6, 3, 'ohm')})
w(B, f, 'Graph=ln V; Resistance=2.2 kohm; Capacitance=1000', {'Time constant': (2.2, 2, 's')})
f = 'Graphs: Waves'
w(B, f, 'Gradient=62.0', {'Wave speed': (124, 3, 'm s-1')}, unit='Gradient=62.0 Hz m', zero='Gradient', miss='', bad='Gradient=-62')
w(B, f, 'Graph=f2; Gradient=245; Length=0.800', {'Mass per length': (1/(4*.8**2*245), 3, 'kg m-1')}, unit='Graph=f2; Gradient=245; Length=80.0 cm', miss='Graph=f2; Gradient=245')
w(B, f, 'Graph=f2; Mass per=2.00e-3; Length=1.25', {'Gradient': (1/(4*1.25**2*2e-3), 3, 'Hz2 N-1')})
w(B, f, 'Graph=sin; Gradient=0.195; Lines=300', {'Wavelength': (.195*1e-3/300*1e9, 3, 'nm')}, unit='Graph=sin; Gradient=0.195; or slit=3.33333e-6 m', zero='Graph=sin; Gradient=0; Lines=300', bad='Graph=sin; Gradient=1.2; Lines=300')
w(B, f, 'Graph=sin; Wavelength=650; or slit=2.00e-6', {'Gradient': (650e-9/2e-6, 3)})
for b, s in ((E, 'w'), (O, 'x')):
    w(b, f, 'Graph=%s against D; Gradient=2.50e-3; Slit separation=0.250' % s, {'Wavelength': (2.5e-3*.25e-3*1e9, 3, 'nm')}, unit='Graph=%s against D; Gradient=2.50 mm m-1; Slit separation=2.50e-4 m' % s)
    w(b, f, 'Graph=%s against D; Wavelength=589; Slit separation=0.500' % s, {'Gradient': (589e-9/.5e-3, 3, 'm m-1')})
w(B, f, 'Graph=V; Gradient=1.24e-6', {'Planck constant h': (1.24e-6*e/c, 3, 'J s')}, unit='Graph=V; Gradient=1240 V nm')
w(B, f, 'Graph=V; Gradient=1.18e-6', {'Planck constant h': (1.18e-6*e/c, 3, 'J s')})
kf = {E: '1/2mv2', O: 'KE'}
for b in (E, O):
    w(b, f, 'Graph=%s; Gradient=6.70e-34; Intercept=-2.28' % kf[b], {'Planck constant h': (6.7e-34, 3, 'J s'), 'Work function phi': (2.28, 3, 'eV')}, unit='Graph=%s; Gradient=6.70e-34; Intercept=-3.648e-19 J' % kf[b])
f = 'Graphs: Gas and Decay'
w(E, f, 'Gradient=2.02; Temperature=293', {'Number of molecules': (2.02/(k*293), 3)}, unit='Gradient=0.00202 kPa m3; Temperature=19.85 \xb0C', zero='Gradient', miss='Temperature=293', bad='Gradient=-2; Temperature=293')
w(O, f, 'Gradient=2.02; Temperature=293', {'Number of molecules': (2.02/(k*293), 3), 'Moles': (2.02/(8.31*293), 3, 'mol')}, unit='Gradient=0.00202 kPa m3; Temperature=293', zero='Gradient', miss='Temperature=293', bad='Gradient=-2; Temperature=293')
w(B, f, 'Gradient=150; Number of molecules=3.6e22', {'Temperature of the gas': (150/(k*3.6e22), 2, 'K')})
w(B, f, 'Graph=p against \xb0C; Gradient=370; Pressure at 0=1.01e5', {'Absolute zero': (-1.01e5/370, 3, '\xb0C')}, unit='Graph=p against \xb0C; Gradient=0.370 kPa \xb0C-1; Pressure at 0=101 kPa')
w(B, f, 'Graph=p against \xb0C; Gradient=0.345 kPa \xb0C-1; Pressure at 0=93.0 kPa', {'Absolute zero': (-93/.345, 3, '\xb0C')}, zero='Graph=p against \xb0C; Gradient=0; Pressure at 0=93 kPa')
w(B, f, 'Graph=ln A; Gradient=-0.0150', {'Decay constant': (.015, 3, 's-1'), 'Half-life': (log(2)/.015, 3, 's')}, zero='Graph=ln A; Gradient=0')
w(B, f, 'Graph=ln A; Half-life=8.0 h', {'Decay constant': (log(2)/28800, 2, 's-1')})
for b, n in ((E, 'Absorption'), (O, 'Attenuation')):
    w(b, f, 'Graph=ln count; Gradient=-52.0', {n + ' coeff. \xb5': (52, 3, 'm-1'), 'Thickness that halves it': (log(2)/52, 3, 'm')}, unit='Graph=ln count; Gradient=-0.520 cm-1')
    w(b, f, 'Graph=ln count; Thickness that=0.0120', {n + ' coeff. \xb5': (log(2)/.012, 3, 'm-1')})
w(B, f, 'Graph=T2; Gradient=2.97e-19', {'Central mass': (4*pi**2/(G*2.97e-19), 3, 'kg')}, zero='Graph=T2; Gradient=0')
w(B, f, 'Graph=T2; Central mass=5.97e24', {'Gradient': (4*pi**2/(G*5.97e24), 3, 's2 m-3')})
f = 'Base Units'
w(B, f, '1st unit=V', {'Base units': 'kg m2 s-3 A-1', 'The same as': 'V'}, miss='')
w(B, f, '1st unit=N; times the 2nd=m; 2nd, to the power=-2', {'Base units': 'kg m-1 s-2', 'The same as': 'Pa'}, bad='1st, to the power=2')
w(B, f, '1st unit=N; times the 2nd=m; 2nd=2; times the 3rd=kg; 3rd=-2', {'Base units': 'kg-1 m3 s-2'}, work=['N='])       # G
w(B, f, '1st unit=J; times the 2nd=s', {'Base units': 'kg m2 s-1'})                       # h
w(B, f, '1st unit=J; times the 2nd=K; 2nd, to the power=-1; times the 3rd=mol; 3rd, to the power=-1', {'Base units': 'kg m2 s-2 K-1 mol-1'})
w(B, f, '1st unit=ohm; times the 2nd=F', {'Base units': 's'})                             # RC
w(B, f, '1st unit=Pa; times the 2nd=s; times the 3rd=m; times the 4th=m; 4th, to the power=1; times the 5th=N; 5th, to the power=-1', {'Base units': 's'})
w(B, f, '1st unit=F; times the 2nd=m; 2nd, to the power=-1', {'Base units': 'kg-1 m-3 s4 A2'})      # eps0
w(B, f, '1st unit=N; times the 2nd=N; 2nd, to the power=-1', {'Base units': 'none: it is a number'})

# --- Quantum physics
f = 'de Broglie Wavelength'
mp = EDX['mp']
w(E, f, 'Particle=Proton; Speed=8.00e5', {'de Broglie wavelength': (h/(mp*8e5), 3, 'm'), 'Momentum': (mp*8e5, 3, 'kg m s-1')}, unit='Particle=Proton; Speed=800 km s-1', zero='Particle=Proton; Speed=0', miss='Particle=Proton')
w(E, f, 'Particle=Neutron; Mass of the neutron=1.675e-27; de Broglie=0.100 nm', {'Speed': (h/1.675e-27/1e-10, 3, 'm s-1')}, bad='Particle=Neutron; Mass of the neutron=1.675e-27; Speed=5e8', miss='Particle=Neutron; Speed=2000')
w(E, f, 'Particle=Alpha; Accelerated=1000', {'Kinetic energy': (2*e*1000, 3, 'J'), 'Speed': (sqrt(4*e*1000/EDX['ma']), 3, 'm s-1')})
w(E, f, 'Particle=Another; Mass=0.050; Speed=20', {'de Broglie wavelength': (h, 2, 'm')})
w(E, f, 'Accelerated=2500', {'de Broglie wavelength': (h/sqrt(2*me*e*2500), 3, 'm')}, unit='Accelerated=2.50 kV')

# --- Waves
f = 'Stationary Waves'                                  # OCR: its tubes
w(O, f, 'It is=tube; Length=0.170; Wave speed=340', {'Wavelength': (.68, 3, 'm'), 'Frequency': (500, 3, 'Hz')}, unit='It is=tube; Length=17.0 cm; Wave speed=0.340 km s-1', zero='It is=tube; Length=0; Wave speed=340', miss='It is=tube; Wave speed=340', bad='It is=tube; Harmonic=2; Length=0.17')
w(O, f, 'It is=tube; Harmonic=3; Length=0.170; Wave speed=340', {'Frequency': (1500, 3, 'Hz'), 'Node to next node': (.34/3, 3, 'm')})
w(O, f, 'It is=tube; Harmonic=5; Frequency=850; Wave speed=340', {'Length': (5*.4/4, 3, 'm')})
w(O, f, 'It is=tube; Length=0.320; Frequency=265', {'Wave speed': (4*.32*265, 3, 'm s-1')})
w(O, f, 'It is=a tube; Shortest=16.0 cm; Next=49.5 cm; Frequency=512', {'Wavelength': (.67, 3, 'm'), 'Wave speed': (512*.67, 3, 'm s-1'), 'End correction': ((49.5 - 48)/2, 2, 'cm')}, unit='It is=a tube; Shortest=0.160 m; Next=0.495 m; Frequency=0.512 kHz', miss='It is=a tube; Shortest=0.16', bad='It is=a tube; Shortest=0.5; Next=0.2; Frequency=512', zero='It is=a tube; Shortest=0; Next=0.5')
w(O, f, 'It is=a tube; Shortest=19.0; Next=59.0; Wave speed=336', {'Wavelength': (.8, 3, 'm'), 'Frequency': (420, 3, 'Hz'), 'End correction': (1, 2, 'cm')})
w(O, f, 'It is=a tube; Shortest=25.0; Frequency=330; Wave speed=343', {'Next that resonates': (25 + 34300/660, 3, 'cm')})
w(O, f, 'Harmonic=2; Length=0.80; Mass hung=0.50; Mass per=1.6 g m-1', {'Wavelength': '0.80 m', 'Tension': (.5*g, 2, 'N'), 'Frequency': (sqrt(.5*g/1.6e-3)/.8, 2, 'Hz')}, unit='Harmonic=2; Length=80 cm; Mass hung=500 g; Mass per=0.0016 kg m-1', zero='Length', miss='Mass of the string=1')
w(O, f, 'Harmonic=3; Length=0.60; Frequency=450', {'Wavelength': '0.40 m', 'Wave speed': '180 m s-1', 'Node to next node': '0.20 m'})
w(O, f, 'Length=0.650; Frequency=110; Mass per=6.0e-3', {'Tension': (6e-3*(1.3*110)**2, 2, 'N')})
f = 'Double Slit'
w(O, f, 'Wavelength=633; Slit separation=0.250; Slits to screen=2.40', {'Fringe separation': (633e-9*2.4/.25e-3*1e3, 3, 'mm')}, unit='Wavelength=6.33e-7 m; Slit separation=2.50e-4 m; Slits to screen=240 cm', zero='Wavelength', miss='Slits to screen=2', bad='Wavelength=633; Slits to screen=2.4; Fringe=-1')
w(O, f, 'Wavelength=520; Slits to screen=1.50; Width of some=35.0; How many=10', {'Fringe separation': (3.5, 3, 'mm'), 'Slit separation': (520e-9*1.5/3.5e-3*1e3, 3, 'mm')})
w(O, f, 'Slit separation=0.40; Slits to screen=1.8; Fringe=2.9', {'Wavelength': (.4e-3*2.9e-3/1.8*1e9, 2, 'nm')})
w(O, f, 'Slit separation=0.500; Wavelength=589; Fringe=2.36', {'Slits to screen': (.5e-3*2.36e-3/589e-9, 3, 'm')})
w(O, f, 'Slit separation=30.0 mm; Wavelength=2.80 cm; Slits to screen=0.500', {'Fringe separation': (28*500/30, 3, 'mm')})
f = 'Intensity'
w(B, f, 'Power=5.0 mW; Diameter=2.0 mm', {'Intensity': (5e-3/(pi*1e-6), 2, 'W m-2')}, unit='Power=0.0050; Diameter=0.20 cm', zero='Power', miss='Power=5 mW', bad='Power=-5; Diameter=2')
w(B, f, 'Intensity=1360; Area=2.50', {'Power': (3400, 3, 'W')})
w(B, f, 'Intensity=800; Power=120', {'Area it falls on': (.15, 3, 'm2')})
w(B, f, 'Find=a point; Power=60.0; Distance=2.50', {'Intensity': (60/(4*pi*6.25), 3, 'W m-2')}, unit='Find=a point; Power=60.0; Distance=250 cm', zero='Find=a point; Power=0; Distance=2.5', miss='Find=a point; Power=60')
w(B, f, "Find=a point; Power=60.0; Distance=2.50; A detector's=1.50e-4", {'Power on the detector': (60*1.5e-4/(4*pi*6.25), 3, 'W')})
w(B, f, 'Find=a point; Intensity=0.200; Power=25.0', {'Distance': (sqrt(25/(.8*pi)), 3, 'm')})
w(B, f, 'Find=two dist; Intensity=840; Distance 1=0.200; Distance 2=0.350', {'Intensity (or count) 2': (840*(20/35)**2, 3)}, miss='Find=two dist; Distance 1=0.2', bad='Find=two dist; Intensity=20; Distance 1=0.2; Distance 2=0.3; Background=30')
w(B, f, 'Find=two dist; Intensity=530; Distance 1=0.100; Distance 2=0.200; Background=30', {'Intensity (or count) 2': (155, 3)})
w(B, f, 'Find=two amp; Intensity=2.0; Amplitude 1=1.0; Amplitude 2=3.0', {'Intensity (or count) 2': (18, 2)}, zero='Find=two amp; Intensity=2; Amplitude 1=0; Amplitude 2=3')
w(B, f, 'Find=two amp; Intensity (or count) 1=9.0; Intensity (or count) 2=4.0; Amplitude 1=6.0', {'Amplitude 2': (4, 2)})
f = 'Lens Equation'
w(E, f, 'Focal length=0.150; Lens to object=0.400', {'Power (diverging: -)': (1/.15, 3, 'D'), 'Lens to image': (.15*.4/.25, 3, 'm'), 'Magnification': (.24/.4, 3)}, unit='Focal length=15.0 cm; Lens to object=40.0 cm', zero='Lens to object=0; Focal length=0.15', miss='Height of object=0.15')
w(E, f, 'Power=10.0; Lens to image=0.500', {'Lens to object': (.125, 3, 'm')})
w(E, f, 'Lens to object=0.300; Lens to image=0.600; Height of object=0.0200', {'Focal length': (.2, 3, 'm'), 'Magnification': (2, 3), 'Height of image': (.04, 3, 'm')})
w(E, f, 'Power=-4.00; Lens to object=0.500', {'Focal length': (-.25, 3, 'm'), 'Lens to image': (-1/6, 3, 'm')})
w(E, f, 'Focal length=0.200; Lens to object=0.100', {'Lens to image': (-.2, 3, 'm')})
f = 'Pulse-Echo'
w(E, f, 'Speed of the wave=1540; Time there=65 \xb5s', {'Distance to it': (1540*65e-6/2, 2, 'm')}, unit='Speed of the wave=1.54 km s-1; Time there=0.065 ms', zero='Time there', miss='Speed of the wave=1540', bad='Speed of the wave=1540; Time there=-65 \xb5s')
w(E, f, 'Speed of the wave=1540; One pulse=3.0 \xb5s', {'Length of the pulse': (4.62e-3, 2, 'm'), 'Smallest gap it shows': (2.31e-3, 2, 'm')})
w(E, f, 'Speed of the wave=3.00e8; Distance=4500', {'Time there and back': (30, 3, '\xb5s')})
w(E, f, 'Speed of the wave=1500; Frequency=40.0 kHz', {'Wavelength': (1.5e6/4e4, 3, 'mm')})
w(E, f, 'Time there=0.80 s; Distance=600', {'Speed of the wave': (1500, 2, 'm s-1')})
w(E, f, 'Speed of the wave=1480; Smallest gap=1.0 mm', {'One pulse lasts': (2e3/1480, 2, '\xb5s')})
f = 'Lenses in Contact'
w(E, f, 'Focal length 1=0.20; Focal length 2=0.50', {'Power together': (7, 2, 'D'), 'Focal length together': (1/7, 2, 'm')}, unit='Focal length 1=20 cm; Focal length 2=50 cm', zero='Focal length 1=0; Focal length 2=0.5', miss='')
w(E, f, 'Focal length 1=0.20; Focal length 2=-0.50', {'Power together': (3, 2, 'D'), 'Focal length together': (1/3, 2, 'm')})
w(E, f, 'Focal length together=0.100; Focal length 1=0.250', {'Focal length 2': (1/6, 3, 'm')})
w(E, f, 'Power together=2.50; Focal length 1=0.250', {'Focal length 2': (-1/1.5, 3, 'm')})
w(E, f, 'Focal length 1=0.500; Focal length 2=0.250; Power of a 3rd=1.50', {'Power together': (7.5, 3, 'D'), 'Focal length together': (1/7.5, 3, 'm')})
f = 'Oscilloscope'
w(O, f, 'Peak, in=2.4; Volts per=0.50; One cycle=5.0; Time base=2.0 ms', {'Peak voltage': (1.2, 2, 'V'), 'Peak to peak voltage': (2.4, 2, 'V'), 'Period': (.01, 2, 's'), 'Frequency': (100, 2, 'Hz')}, zero='Peak, in=0; Volts per=0.5; One cycle=0; Time base=2 ms', miss='Peak, in=2', bad='Peak, in=-2; Volts per=1')
w(O, f, 'One cycle=8.0; Shift=1.0; Phase= \xb0', {'Phase difference': (45, 2, DG)})
w(O, f, 'One cycle=4.0; Time base=0.50 ms', {'Period': (2e-3, 2, 's'), 'Frequency': (500, 2, 'Hz')}, unit='One cycle=4.0; Time base=500 \xb5s')
w(O, f, 'Frequency=250', {'Period': (4e-3, 3, 's')})
w(O, f, 'Peak voltage=6.0; Peak, in=3.0', {'Volts per division': (2, 2, 'V')})

# --- Mechanics and materials
f = 'Momentum, Collisions'
def elastic(m, u, M, U): V = 2*(m*u + M*U)/(m + M); return V - u, V - U       # (seen from the centre of mass each just turns round)
v, V = elastic(.3, 2, .1, 0)
w(B, f, 'Kinetic energy=is cons; Mass 1=0.30; Velocity 1 before=2.0; Mass 2=0.10; Velocity 2 before=0', {'Velocity 1 after': (v, 2, 'm s-1'), 'Velocity 2 after': (V, 2, 'm s-1')}, unit='Kinetic energy=is cons; Mass 1=300 g; Velocity 1 before=2.0; Mass 2=100 g; Velocity 2 before=0', miss='Kinetic energy=is cons; Mass 1=0.3; Mass 2=0.1', bad='Kinetic energy=is cons; Mass 1=-0.3; Velocity 1 before=2; Mass 2=0.1; Velocity 2 before=0')
v, V = elastic(2, 3, 3, -4)
w(B, f, 'Kinetic energy=is cons; Mass 1=2.00; Velocity 1 before=3.00; Mass 2=3.00; Velocity 2 before=-4.00', {'Velocity 1 after': (v, 3, 'm s-1'), 'Velocity 2 after': (V, 3, 'm s-1')})
v, V = elastic(1.5, 4, 1.5, 0)
w(B, f, 'Kinetic energy=is cons; Mass 1=1.50; Velocity 1 before=4.00; Mass 2=1.50; Velocity 2 before=0', {'Velocity 2 after': (V, 3, 'm s-1')})
w(B, f, 'Mass 1=0.50; Velocity 1 before=6.0; Mass 2=1.5; Velocity 2 before=0; Velocity 1 after=-1.5', {'Velocity 2 after': (3.75/1.5, 2, 'm s-1'), 'Kinetic energy before': (9, 2, 'J')})
w(B, f, 'After it=move; Mass 1=1200; Velocity 1 before=15.0; Mass 2=1800; Velocity 2 before=0', {'Velocity after': (6, 3, 'm s-1'), 'Kinetic energy lost': (600*225 - 1500*36, 3, 'J'), 'Percentage lost': (60, 3, '%')})
f = 'Collisions in 2D'
def left(m, u, M, U, d, v, a):                          # one velocity after: the other is what is missing of each component
    x, y = (m*u + M*U*cos(R(d)) - m*v*cos(R(a)))/M, (M*U*sin(R(d)) - m*v*sin(R(a)))/M
    return hypot(x, y), D(atan2(y, x))
x = left(.2, 5, .3, 0, 0, 3, 40)
w(B, f, 'Mass 1=0.200; Speed of 1 before=5.00; Mass 2=0.300; Speed of 1 after=3.00; Direction of 1 after=40.0', {'Speed of 2 after': (x[0], 3, 'm s-1'), 'Direction of 2 after': (x[1], 3, DG), 'Kinetic energy before': (2.5, 3, 'J'), 'Kinetic energy after': (.1*9 + .15*x[0]**2, 3, 'J')}, unit='Mass 1=200 g; Speed of 1 before=5.00; Mass 2=300 g; Speed of 1 after=3.00; Direction of 1 after=0.698132 rad', zero='Mass 1', miss='Mass 1=0.2; Speed of 1 before=5; Mass 2=0.3; Speed of 1 after=3', bad='Mass 1=-0.2; Speed of 1 before=5; Mass 2=0.3; Speed of 1 after=3; Direction of 1 after=40')
x = left(1.5, 4, 2, 3, 90, 2, -20)
w(B, f, 'Mass 1=1.50; Speed of 1 before=4.00; Mass 2=2.00; Speed of 2 before=3.00; Direction of 2 before=90.0; Speed of 1 after=2.00; Direction of 1 after=-20.0', {'Speed of 2 after': (x[0], 3, 'm s-1'), 'Direction of 2 after': (x[1], 3, DG)})
def both(m, u, M, a, b):                                # both directions, 2 at rest: across the line nothing, so v:V is known; then along it
    q = -m*sin(R(a))/(M*sin(R(b))); v = m*u/(m*cos(R(a)) + M*q*cos(R(b)))
    return v, q*v
x = both(1, 6, 1, 30, -60)
w(B, f, 'Known=both; Mass 1=1.00; Speed of 1 before=6.00; Mass 2=1.00; Direction of 1 after=30.0; Direction of 2 after=-60.0', {'Speed of 1 after': (x[0], 3, 'm s-1'), 'Speed of 2 after': (x[1], 3, 'm s-1')}, work=['elastic'], bad='Known=both; Mass 1=1; Speed of 1 before=6; Mass 2=1; Direction of 1 after=30; Direction of 2 after=60')
x = both(.16, 2.4, .2, 25, -50)
w(B, f, 'Known=both; Mass 1=0.160; Speed of 1 before=2.40; Mass 2=0.200; Direction of 1 after=25.0; Direction of 2 after=-50.0', {'Speed of 1 after': (x[0], 3, 'm s-1'), 'Speed of 2 after': (x[1], 3, 'm s-1')}, miss='Known=both; Mass 1=1; Speed of 1 before=6; Mass 2=1; Direction of 1 after=30')
w(B, f, 'Known=they; Mass 1=900; Speed of 1 before=20.0; Mass 2=1200; Speed of 2 before=15.0; Direction of 2 before=90', {'Speed together': (sqrt(2)*18000/2100, 3, 'm s-1'), 'Direction': (45, 3, DG), 'Kinetic energy before': (450*400 + 600*225, 3, 'J'), 'Kinetic energy after': (18000**2/2100, 3, 'J')}, work=['inelastic'], zero='Known=they; Mass 1=1; Speed of 1 before=0; Mass 2=1')
w(B, f, 'Known=they; Mass 1=2.0; Speed of 1 before=3.0; Mass 2=1.0; Speed of 2 before=6.0; Direction of 2 before=60', {'Speed together': (hypot(9, 6*sin(R(60)))/3, 2, 'm s-1'), 'Direction': (D(atan2(6*sin(R(60)), 9)), 2, DG)})
f = 'Stopping Distance'
w(O, f, 'Speed=20.0; Reaction=0.70; Deceleration=6.0', {'Thinking distance': (14, 2, 'm'), 'Braking distance': (400/12, 2, 'm'), 'Stopping distance': (14 + 400/12, 2, 'm')}, unit='Speed=72.0 km h-1; Reaction=700 ms; Deceleration=6.0', zero='Speed', miss='Speed=20', bad='Speed=20; Reaction=0.7; Deceleration=-6')
w(O, f, 'Speed=31.0; Reaction=0.65; or braking=6500; and mass=1200', {'Deceleration': (6500/1200, 3, 'm s-2'), 'Stopping distance': (31*.65 + 1200*31**2/13000, 2, 'm')})
w(O, f, 'Reaction=0.80; Deceleration=7.0; Stopping=60.0', {'Speed': (root(lambda u: .8*u + u*u/14 - 60, 0, 100), 2, 'm s-1')})
w(O, f, 'Speed=25.0; Braking distance=50.0', {'Deceleration': (6.25, 3, 'm s-2')})
w(O, f, 'Speed=15.0; Thinking distance=9.0; Braking distance=19.0', {'Reaction time': (.6, 2, 's'), 'Stopping distance': (28, 2, 'm')})
w(O, f, 'Speed=30.0; Reaction=0.50; Stopping distance=75.0', {'Braking distance': (60, 2, 'm'), 'Deceleration': (7.5, 2, 'm s-2')})
f = 'Kinetic Energy'
w(E, f, 'Mass=9.11e-31; Momentum=2.0e-24', {'Kinetic energy': (4e-48/(2*me), 2, 'J')}, zero='Mass=0; Momentum=2e-24', miss='Momentum=2e-24', bad='Mass=-1; Momentum=2', work=['p'])
w(E, f, 'Mass=0.160; Kinetic energy=72.0', {'Momentum': (sqrt(2*.16*72), 3, 'kg m s-1'), 'Speed': (30, 3, 'm s-1')})
w(E, f, 'Kinetic energy=50.0; Momentum=20.0', {'Mass': (4, 3, 'kg')})
w(E, f, 'Mass=2.50; Speed=4.00', {'Kinetic energy': (20, 3, 'J'), 'Momentum': (10, 3, 'kg m s-1')}, unit='Mass=2500 g; Speed=14.4 km h-1')
w(E, f, 'Mass=0.200; Speed=6.00; Angle to a line=60.0', {'Momentum along it': (.6, 3, 'kg m s-1')})
f = 'Upthrust, Floating'
w(B, f, 'Density of the fluid=1000; Volume=2.0e-3; Mass=1.5', {'Upthrust': (2*g, 2, 'N'), 'Its weight': (1.5*g, 2, 'N'), 'Resultant force, up +': (.5*g, 2, 'N'), 'Density of the object': (750, 2, 'kg m-3')}, unit='Density of the fluid=1.000 g cm-3; Volume=2000 cm3; Mass=1500 g', zero='Volume', miss='Density of the fluid=1000', bad='Density of the fluid=-1000; Volume=2e-3', work=['it rises'])
w(B, f, 'Density of the fluid=1000; Its weight=12.0; Weight it seems=7.50', {'Upthrust': (4.5, 3, 'N'), 'Volume of the object': (4.5/9810, 3, 'm3'), 'Density of the object': (12/4.5*1000, 3, 'kg m-3')}, work=['it sinks'])
w(B, f, 'Density of the fluid=1000; Volume=5.00e-4; Density of the object=2700', {'Its weight': (1.35*g, 3, 'N'), 'Upthrust': (.5*g, 3, 'N'), 'Weight it seems, under': (.85*g, 3, 'N'), 'Resultant force, up +': (-.85*g, 3, 'N')})
w(B, f, "Density of the fluid=1.20; or a ball's=0.300 m; Mass=0.0100", {'Upthrust': (1.2*g*pi*.027/6, 3, 'N'), 'Resultant force, up +': (g*(1.2*pi*.027/6 - .01), 3, 'N')})
w(B, f, 'It is=floating; Density of the fluid=1025; Density of the object=917; Volume=40.0', {'Part under the surface': (91700/1025, 3, '%'), 'Volume under it': (917*40/1025, 3, 'm3')}, bad='It is=floating; Density of the fluid=1000; Density of the object=2700', miss='It is=floating; Density of the object=700')
w(B, f, 'It is=floating; Density of the fluid=1000; Part under=65.0', {'Density of the object': (650, 3, 'kg m-3')})
w(B, f, 'It is=floating; Density of the fluid=1030; Mass=2.00e6', {'Volume under it': (2e6/1030, 3, 'm3'), 'Upthrust': (2e6*g, 3, 'N')})
f = 'Viscosity, Stokes'
w(E, f, 'Radius=1.50; Its speed=0.040; Viscosity=0.90', {'Viscous drag': (6*pi*.9*1.5e-3*.04, 2, 'N')}, unit='Radius=0.150 cm; Its speed=4.0 cm s-1; Viscosity=900 mPa s', zero='Radius', miss='Viscosity=1.5', bad='Radius=-1.5; Its speed=0.04; Viscosity=0.9')
def stokes(d, S, F, v): r = d/2; W = 4/3*pi*r**3*g; return (W*S - W*F)/(6*pi*r*v)       # weight-upthrust=drag
w(E, f, 'Find from=a falling; or its diameter=3.00; Density of the ball=7800; Density of the liquid=1260; or distance=0.500; in time=12.0', {'Viscosity': (stokes(3e-3, 7800, 1260, .5/12), 3, 'Pa s'), 'Its speed (terminal)': (.5/12, 3, 'm s-1')}, unit='Find from=a falling; or its diameter=0.300 cm; Density of the ball=7.800 g cm-3; Density of the liquid=1.260 g cm-3; or distance=50.0 cm; in time=12.0', miss='Find from=a falling; Its speed=1.5', bad='Find from=a falling; Radius=1.5; Density of the ball=900; Density of the liquid=1260; Its speed=0.04', work=['upthrust'])
w(E, f, 'Find from=a falling; Radius=1.00; Density of the ball=2500; Density of the liquid=900; Viscosity=0.400', {'Its speed (terminal)': (2*.4*0 + 2e-6*1600*g/(9*.4), 3, 'm s-1')})
w(E, f, 'Find from=a falling; Weight=6.0e-3; Upthrust=1.0e-3; Radius=2.5; Its speed=0.080', {'Viscous drag': (5e-3, 2, 'N'), 'Viscosity': (5e-3/(6*pi*2.5e-3*.08), 2, 'Pa s')})
w(E, f, 'Viscous drag=2.4e-3; Radius=2.0; Viscosity=1.4', {'Its speed (terminal)': (2.4e-3/(6*pi*1.4*2e-3), 2, 'm s-1')})
f = 'Young Modulus'
w(O, f, 'Force (load)=600; Ultimate=400 MPa; Safety=2.0', {'Cross-section area': (3e-6, 3, 'm2'), 'Stress': (2e8, 3, 'Pa')})
w(O, f, 'Diameter=0.500; Length at first=2.00; Extension=1.80; Force (load)=35.0', {'Stress': (35/(pi*.0625e-6), 3, 'Pa'), 'Strain': (9e-4, 3), 'Young modulus': (35/(pi*.0625e-6)/9e-4, 3, 'Pa')}, unit='Diameter=5.00e-4 m; Length at first=200 cm; Extension=1.80e-3 m; Force (load)=35.0', zero='Diameter', miss='Extension=1', bad='Diameter=-0.5; Force (load)=35')
f = "Springs: Hooke's Law"
w(O, f, 'Mass hung=0.500; Length at first=0.200; Length stretched=0.350', {'Extension': (.15, 3, 'm'), 'Force constant k': (.5*g/.15, 3, 'N m-1'), 'Energy stored': (.5*g*.075, 3, 'J')}, unit='Mass hung=500 g; Length at first=20.0 cm; Length stretched=35.0 cm', zero='Mass hung', miss='Extension=0.1', bad='Force=5; Extension=-0.1')
w(O, f, 'Springs=equal, in series; Force constant of=30.0; Force (load)=6.00', {'Extension': (.4, 3, 'm'), 'Force constant k': (15, 3, 'N m-1')})
w(O, f, 'Springs=equal, in parallel; How many=3; Force constant of=30.0; Force (load)=9.00', {'Extension': (.1, 3, 'm'), 'Force constant k': (90, 3, 'N m-1'), 'Energy stored': (.45, 3, 'J')})
w(O, f, 'Force=10.0; Force constant k=200', {'Extension': (.05, 3, 'm'), 'Energy stored': (.25, 3, 'J')})
w(O, f, 'Energy stored=0.36; Extension=0.120', {'Force constant k': (50, 2, 'N m-1'), 'Force (load)': (6, 2, 'N')})

# --- Electricity
f = 'Drift Velocity'
w(B, f, 'Current=2.5; Carriers=8.5e28; or the wire=1.2', {'Cross-section area': (pi*.36, 2, 'mm2'), 'Drift velocity': (2.5/(8.5e28*e*pi*.36e-6), 2, 'm s-1')}, unit='Current=2500 mA; Carriers=8.5e22 cm-3; or the wire=0.0012 m', zero='Current', miss='Current=2.5', bad='Current=-2.5; Carriers=8.5e28; Cross=1')
w(B, f, 'Carriers=8.0e28; Cross=0.50; Drift=1.5e-4', {'Current': (8e28*e*.5e-6*1.5e-4, 2, 'A')})
w(B, f, 'Current=0.0200; Cross=2.00; Drift=12.5', {'Carriers in 1 m3': (.02/(e*2e-6*12.5), 3, 'm-3')})
w(B, f, 'Current=1.2; Carriers=6.0e28; Drift=2.0e-4', {'Cross-section area': (1.2/(6e28*e*2e-4)*1e6, 2, 'mm2')})
w(B, f, 'Current=0.50; Carriers=1.0e25; Cross=4.0; Charge=3.2e-19', {'Drift velocity': (.5/(1e25*3.2e-19*4e-6), 2, 'm s-1')})
f = 'Potentiometer Wire'
w(B, f, 'Supply=2.0; Whole=1.00; Length to=0.35', {'Output voltage': (.7, 2, 'V')}, unit='Supply=2000 mV; Whole=100 cm; Length to=35 cm', zero='Whole', miss='Supply=2', bad='Supply=2; Whole=1; Length to=1.2')
w(B, f, 'Supply=6.00; Whole=80.0; Output=1.50', {'Length to the contact': (20, 3, 'cm')})
w(B, f, 'Whole=1.200; Length to=0.450; Output=0.900', {'Supply voltage': (2.4, 3, 'V')})
w(B, f, 'Find from=two; Known emf=1.50; It balances=0.450; That balances=0.360', {'Other emf': (1.2, 3, 'V')}, unit='Find from=two; Known emf=1500 mV; It balances=45.0 cm; That balances=36.0 cm', miss='Find from=two; Known=1.5', zero='Find from=two; Known=1.5; It balances=0; That balances=0.3')
w(B, f, 'Find from=two; Known emf=1.02; It balances=34.0; Other emf=1.44', {'That balances at': (48, 3, 'cm')})
f = 'EMF, Internal R'
w(B, f, 'Emf=1.5; Internal=0.50; External=2.5', {'Current': (.5, 2, 'A'), 'Terminal pd': (1.25, 2, 'V'), 'Lost volts': (.25, 2, 'V'), 'Power in R': (.625, 2, 'W')}, unit='Emf=1500 mV; Internal=0.50; External=0.0025 kohm', zero='Emf', miss='Emf=1.5', bad='Emf=-1.5; Internal=0.5; External=2')
w(B, f, 'Emf=9.0; Terminal=8.4; Current=0.40', {'Internal resistance': (1.5, 2, 'ohm'), 'External resistance': (21, 2, 'ohm')})
w(B, f, 'Cells=equal, in series; How many=4; Emf of each=1.50; Resistance in each=0.250; External=5.00', {'Emf': (6, 3, 'V'), 'Current': (1, 3, 'A')})
w(B, f, 'Cells=equal, in parallel; How many=2; Emf of each=1.50; Resistance in each=0.400; External=0.550', {'Internal resistance': (.2, 3, 'ohm'), 'Current': (2, 3, 'A')})
w(B, f, 'Cells=two, in series; Emf=6.0; Internal=1.0; Emf of the second=3.0; Resistance in it=2.0; External=6.0', {'Current': (1, 2, 'A'), 'Terminal pd': (5, 2, 'V'), 'Terminal pd of the 2nd': (1, 2, 'V'), 'Power in R': (6, 2, 'W')}, miss='Cells=two, in series; Emf=6; Internal=1; External=6', zero='Cells=two, in series; Emf=0; Internal=1; Emf of the second=3; Resistance in it=2; External=6', bad='Cells=two, in series; Emf=6; Internal=-1; Emf of the second=3; Resistance in it=2; External=6')
w(B, f, 'Cells=two, in series; Emf=4.50; Internal=0.500; Emf of the second=1.50; Resistance in it=0.700; Current=0.800', {'External resistance': (6/.8 - 1.2, 3, 'ohm')})
w(B, f, 'Cells=two, opposed; Emf=12.0; Internal=0.500; Emf of the second=9.00; Resistance in it=1.00; External=4.50', {'Current': (.5, 3, 'A'), 'Terminal pd': (11.75, 3, 'V'), 'Terminal pd of the 2nd': (9.5, 3, 'V')}, bad='Cells=two, opposed; Emf=3; Internal=0.5; Emf of the second=9; Resistance in it=1; External=4', work=['charged'])
w(B, f, 'Cells=two, opposed; Emf=14.4; Internal=0.200; Emf of the second=12.0; Resistance in it=0.100; Current=1.50', {'External resistance': (1.3, 3, 'ohm')})
def side(E1, r1, E2, r2, Rx):                           # Kirchhoff: V that makes the currents add up
    V = root(lambda V: (E1 - V)/r1 + (E2 - V)/r2 - V/Rx, -100, 100); return V, (E1 - V)/r1, (E2 - V)/r2, V/Rx
x = side(12, 1, 9, 2, 6)
w(B, f, 'Cells=two, in par; Emf=12.0; Internal=1.00; Emf of the second=9.00; Resistance in it=2.00; External=6.00', {'Terminal pd': (x[0], 3, 'V'), 'Current from the first': (x[1], 3, 'A'), 'Current from the second': (x[2], 3, 'A'), 'Current in R': (x[3], 3, 'A')}, bad='Cells=two, in par; Emf=12; Internal=0; Emf of the second=9; Resistance in it=2; External=6', miss='Cells=two, in par; Emf=12; Internal=1; External=6')
x = side(6, .5, 1.5, .5, 10)
w(B, f, 'Cells=two, in par; Emf=6.00; Internal=0.500; Emf of the second=1.50; Resistance in it=0.500; External=10.0', {'Terminal pd': (x[0], 3, 'V'), 'Current from the first': (x[1], 3, 'A'), 'Current from the second': (x[2], 3, 'A')}, work=['charges it'])
f = 'Current, V, R, Power'
w(O, f, 'Power=2.0 kW; Time=3.0 h; Price=27; Energy= kW h', {'Energy': (6, 2, 'kW h'), 'Cost': (1.62, 3, 'pounds')} )
w(O, f, 'Energy=5.0 kW h; Cost=1.40', {'Price of 1 kW h': (28, 2, 'p')})
w(O, f, 'Energy=3.6e6; Price=30', {'Cost': (.3, 3, 'pounds')})
w(O, f, 'Voltage=230; Current=10.0; Time=1.00 h; Price=25.0', {'Resistance': (23, 3, 'ohm'), 'Power': (2300, 3, 'W'), 'Cost': (.575, 3, 'pounds')}, zero='Voltage=0; Current=0; Resistance=0', miss='Price=25', bad='Voltage=-12; Power=-3; Current=2; Resistance=1')
w(O, f, 'Power=60; Price=20; Cost=0.36', {'Time': (.36/.2/.06*3600, 2, 's')})
f = 'Capacitors Together'
w(O, f, '', {'Total capacitance': (1/(1/2 + 1/3 + 1/6), 2, '\xb5F')}, table=[['2.0'], ['3.0'], ['6.0']], miss=[['2.0']], zero=[['0'], ['3']], bad=[['-2'], ['3']])
w(O, f, 'They are in=parallel; Voltage=12.0', {'Total capacitance': (30, 3, '\xb5F'), 'Total charge': (3.6e-4, 3, 'C'), 'Energy stored': (15e-6*144, 3, 'J')}, table=[['10.0'], ['20.0']])
w(O, f, 'Voltage=9.0', {'Total capacitance': (2, 2, '\xb5F'), 'Charge on each': (18e-6, 2, 'C'), 'Energy stored': (81e-6, 2, 'J')}, table=[['3.0'], ['6.0']], work=['=6 V', '=3 V'])
w(O, f, 'Total=2.0', {'The other capacitor': (6, 2, '\xb5F')}, table=[['3.0']], bad='Total=5')
w(O, f, 'They are in=parallel; The table is in=nF; Total=470 nF', {'The other capacitor': (250, 3, 'nF')}, table=[['220']], bad='They are in=parallel; The table is in=nF; Total=100 nF')
w(O, f, 'The table is in=pF; Voltage=100', {'Total capacitance': (50, 3, 'pF'), 'Charge on each': (5e-9, 3, 'C')}, table=[['100'], ['100']])
w(O, f, 'The table is in=mF', {'Total capacitance': (1.2, 2, 'mF')}, table=[['2.0'], ['3.0']])
w(O, f, 'The table is in=F; They are in=parallel', {'Total capacitance': (3.5, 2, 'F')}, table=[['1.0'], ['2.5']])
f = 'Capacitor Discharge'
w(B, f, 'Resistance=100 kohm; Capacitance=100; Voltage at start=12.0; Time=5.00', {'Time constant': (10, 3, 's'), 'Voltage then': (12*exp(-.5), 3, 'V'), 'Percentage left': (100*exp(-.5), 3, '%'), 'Time to halve': (10*log(2), 3, 's')}, unit='Resistance=1.00e5; Capacitance=1.00e-4 F; Voltage at start=12.0; Time=5000 ms', zero='Resistance', miss='Resistance=100', bad='Voltage at start=5; Voltage then=9; Time=2')
def steps(x, r, n):
    for _ in range(n): x -= r*x
    return x
w(B, f, 'Resistance=100 kohm; Capacitance=100; Voltage at start=12.0; Worked=1.0; How many=5', {'After the steps': (steps(12, .1, 5), 3, 'V'), 'Exact, at that time': (12*exp(-.5), 3, 'V')}, miss='Resistance=100 kohm; Capacitance=100; Voltage at start=12.0; Worked=1.0', bad='Resistance=100 kohm; Capacitance=100; Voltage at start=12.0; Worked=20; How many=3')
w(B, f, 'Time constant=20.0; Charge at start=6.0e-4; Worked=2.0; How many=4', {'After the steps': (steps(6e-4, .1, 4), 3, 'C'), 'Exact, at that time': (6e-4*exp(-.4), 3, 'C')})
w(B, f, 'Resistance=47 kohm; Capacitance=220; Voltage at start=6.0; Worked=0.50; How many=1', {'After the steps': (steps(6, .5/(47e3*220e-6), 1), 3, 'V')})
w(B, f, 'It is=charging; Resistance=10.0 kohm; Capacitance=470; Supply=9.00; Time=3.00', {'Voltage then': (9*(1 - exp(-3/4.7)), 3, 'V')})
w(B, f, 'Voltage at start=10.0; Voltage then=4.0; Time=12', {'Time constant': (12/log(2.5), 2, 's')})

# --- Fields
f = 'Charge in a Field'
w(E, f, 'Speed=2.0e6; Flux density=0.30; Angle to=40', {'Force on it': (.3*e*2e6*sin(R(40)), 2, 'N')}, unit='Speed=2000 km s-1; Flux density=300 mT; Angle to=0.698132 rad', zero='Flux density', miss='Particle=Another', bad='Speed=4e8; Flux density=0.3')
w(E, f, 'Particle=Proton; Speed=3.00e6; Flux density=0.500', {'Force on it': (.5*e*3e6, 3, 'N'), 'Radius of its circle': (EDX['mp']*3e6/(.5*e), 3, 'm'), 'Momentum': (EDX['mp']*3e6, 3, 'kg m s-1')})
w(E, f, 'Flux density=0.40; Radius=0.12', {'Momentum': (.4*e*.12, 2, 'kg m s-1')}, work=['faster than light'])
w(E, f, 'Particle=Proton; Momentum=2.0e-20; Flux density=0.80', {'Radius of its circle': (2e-20/(.8*e), 2, 'm')})
w(E, f, 'Particle=Proton; Momentum=1.0e-18; Radius=4.5', {'Flux density': (1e-18/(e*4.5), 2, 'T')})
w(E, f, 'Particle=Another; Mass=3.32e-26 kg; Charge=1.6e-19 C; Accelerated=2000; Flux density=0.250', {'Speed': (sqrt(4000*e/3.32e-26), 2, 'm s-1'), 'Radius of its circle': (sqrt(4000*3.32e-26/e)/.25, 2, 'm')})
w(E, f, 'Particle=Alpha; Flux density=1.20; Radius=0.300', {'Momentum': (1.2*2*e*.3, 3, 'kg m s-1'), 'Speed': (1.2*2*e*.3/EDX['ma'], 3, 'm s-1')})
w(O, f, 'Particle=Alpha; Flux density=0.500; Radius=0.400; Kinetic= MeV', {'Speed': (.5*2*e*.4/OCR['ma'], 3, 'm s-1'), 'Kinetic energy': ((.4*e)**2/(2*OCR['ma'])/1.6e-13, 3, 'MeV')}, zero='Particle=Alpha; Flux density=0; Radius=0.4')
w(O, f, 'Particle=Proton; Speed=3.00e6; Flux density=0.500', {'Force on it': (.5*e*3e6, 3, 'N'), 'Radius of its circle': (OCR['mp']*3e6/(.5*e), 3, 'm')}, miss='Particle=Another', bad='Speed=4e8; Flux density=0.3')
for b, mp in ((E, EDX['mp']), (O, OCR['mp'])):
    w(b, 'Uniform Field', 'Particle=Proton; Field=1000', {'Force on it': (1000*e, 3, 'N'), 'Its acceleration': (1000*e/mp, 3, 'm s-2')})
    y = 5e4*e/mp*(.1/1e6)**2/2
    w(b, 'Deflected by Plates', 'Particle=Proton; Speed=1.00e6; Length=10.0; Field=5.00e4', {'Sideways distance': (y, 3, 'm'), 'Angle it turns': (D(atan(5e4*e/mp*1e-7/1e6)), 3, DG)})
ke = EDX['k']
f = 'Point Charges'
w(E, f, 'Charge 1=52; Charge 2=52; Distance=0.080', {'Force': (ke*52e-9**2/.08**2, 2, 'N'), 'Field of charge 1': (ke*52e-9/.08**2, 2, 'V m-1'), 'Potential of charge 1': (ke*52e-9/.08, 2, 'V')}, unit='Charge 1=0.052 \xb5C; Charge 2=5.2e-8 C; Distance=8.0 cm', zero='Distance', miss='Charge 1=5', bad='Charge 1=5; Charge 2=3; Distance=-1')
w(E, f, 'Charge 1=-2.00; Charge 2=5.00; Distance=0.100', {'Force': (-ke*1e-17/.01, 3, 'N'), 'Potential energy': (-ke*1e-17/.1, 3, 'J')}, work=['k'])
w(E, f, 'Charge 1=1 e; Charge 2=1 e; Distance=5.30e-11', {'Force': (ke*(e/5.3e-11)**2, 2, 'N')})
w(E, f, 'Force=1.80e-3; Charge 1=20.0; Charge 2=40.0', {'Distance between': (sqrt(ke*8e-16/1.8e-3), 3, 'm')})
w(E, f, 'Potential of charge 1=450; Distance=0.250', {'Charge 1': (450*.25/ke*1e9, 3, 'nC')})
f = 'Capacitor: Q, V, E'
w(E, f, 'Capacitance=10; Energy=4.5 mJ', {'Voltage': (30, 2, 'V'), 'Charge': (3e-4, 2, 'C')}, unit='Capacitance=1.0e-5 F; Energy=0.0045', zero='Capacitance', miss='Capacitance=10', bad='Capacitance=-10; Voltage=3')
w(E, f, 'Capacitance=0.40; Voltage=4.0; charges=1.25e-4', {'Charge': (1.6e-6, 2, 'C'), 'Energy stored': (3.2e-6, 2, 'J'), 'Constant current': (.0128, 2, 'A')})
w(E, f, 'Charge=2.4e-3; Energy=0.144', {'Voltage': (120, 2, 'V'), 'Capacitance': (20, 2, '\xb5F')})
w(E, f, 'Charge=6.0e-4; Voltage=12', {'Capacitance': (50, 2, '\xb5F'), 'Energy stored': (3.6e-3, 2, 'J')})
w(E, f, 'Constant=10 \xb5A; charges=100 ms; Voltage=5.0 kV; Capacitance= F', {'Capacitance': (2e-10, 2, 'F')})

# --- Gravity (no planet of its own: the question's mass and radius)
f = 'Gravity: Force, g, V'
M, Re = 5.97e24, 6.37e6
w(B, f, 'Its mass=5.97e24; Its radius=6370 km; Height=0', {'Field strength g': (G*M/Re**2, 3, 'N kg-1'), 'Potential V': (-G*M/Re, 3, 'J kg-1'), 'Escape velocity': (sqrt(2*G*M/Re), 3, 'm s-1')}, unit='Its mass=5.97e24; Its radius=6.37e6 m; Height=0 m', zero='Its radius=0; Its mass=6e24; Height=0', miss='Its radius=6370', bad='Its mass=-6e24; Its radius=6370; Height=0')
w(B, f, 'Its mass=1.99e30; Distance from=1.50e11; Mass there=5.97e24', {'Force on it': (G*1.99e30*M/2.25e22, 3, 'N')})
w(B, f, 'Its mass=6.42e23; Its radius=3390 km; Height=400 km', {'Field strength g': (G*6.42e23/3.79e6**2, 3, 'N kg-1')})
w(B, f, 'Field strength g=9.81; Distance from=6.37e6', {'Its mass': (9.81*Re**2/G, 3, 'kg')})
w(B, f, 'Potential V=-2.0e7; Its mass=5.97e24', {'Distance from centre': (G*M/2e7, 2, 'm')})
f = 'Orbits, Satellites'
r = (G*M*86400**2/(4*pi**2))**(1/3)
w(B, f, 'Its mass=5.97e24; Its radius=6370 km; Period=24.0 h; Height= km', {'Radius of the orbit': (r, 3, 'm'), 'Height above surface': ((r - Re)/1e3, 3, 'km'), 'Speed': (2*pi*r/86400, 3, 'm s-1')}, unit='Its mass=5.97e24; Its radius=6.37e6 m; Period=86400 s; Height= km', zero='Its mass=0; Period=24 h', miss='Its mass=6e24', bad='Its mass=-1; Period=24 h')
w(B, f, 'Its mass=1.99e30; Radius of the orbit=1.50e11; Period= s', {'Period': (2*pi*sqrt(1.5e11**3/(G*1.99e30)), 3, 's'), 'Speed': (sqrt(G*1.99e30/1.5e11), 3, 'm s-1')})
w(B, f, 'Its mass=5.97e24; Its radius=6370 km; Height=600 km; Mass in orbit=850', {'Speed': (sqrt(G*M/6.97e6), 3, 'm s-1'), 'Its total energy': (-G*M*850/(2*6.97e6), 3, 'J')})
w(B, f, 'Radius of the orbit=4.22e8; Period=1.53e5 s', {'Its mass': (4*pi**2*4.22e8**3/(G*1.53e5**2), 3, 'kg')})
w(B, f, 'Its mass=6.42e23; Speed=3400', {'Radius of the orbit': (G*6.42e23/3400**2, 3, 'm')})

# --- Oscillations and gases
f = 'SHM'
W, A, t = 2*pi/1.6, .05, .3
w(B, f, 'Amplitude=0.050; Period=1.6; Time t=0.30; Mass=0.20', {'Displacement': (A*cos(W*t), 2, 'm'), 'Velocity at t': (-A*W*sin(W*t), 2, 'm s-1'), 'Acceleration there': (-A*W*W*cos(W*t), 2, 'm s-2'), 'Force constant k': (.2*W*W, 2, 'N m-1'), 'Resultant force there': (-.2*W*W*A*cos(W*t), 2, 'N')}, unit='Amplitude=5.0 cm; Period=1600 ms; Time t=300 ms; Mass=200 g', zero='Period', miss='Amplitude=0.05', bad='Amplitude=0.05; Displacement=0.08; Period=1')
w(B, f, 'It starts=in the; Amplitude=0.050; Period=1.6; Time t=0.30', {'Displacement': (A*sin(W*t), 2, 'm'), 'Velocity at t': (A*W*cos(W*t), 2, 'm s-1'), 'Acceleration there': (-A*W*W*sin(W*t), 2, 'm s-2')})
w(B, f, 'It starts=in the; Amplitude=0.120; Frequency=2.50; Time t=0.250', {'Displacement': (.12*sin(5*pi*.25), 3, 'm'), 'Velocity at t': (.12*5*pi*cos(5*pi*.25), 3, 'm s-1')})
w(B, f, 'Amplitude=0.040; Angular=12; Displacement=0.025', {'Speed there': (12*sqrt(.04**2 - .025**2), 2, 'm s-1'), 'Maximum speed': (.48, 2, 'm s-1'), 'Maximum acceleration': (5.76, 2, 'm s-2')})
w(B, f, 'Force constant k=80.0; Mass=0.500; Amplitude=0.100', {'Angular frequency': (sqrt(160), 3, 'rad s-1'), 'Total energy': (.4, 3, 'J')})
w(B, f, 'Amplitude=0.20; Period=4.0; Time t=1.5', {'Displacement': (.2*cos(.75*pi), 2, 'm'), 'Velocity at t': (-.1*pi*sin(.75*pi), 2, 'm s-1')})
w(O, 'Pendulum and Spring', 'It is=a mass; Mass=0.90; Force constant=80', {'Period': (2*pi*sqrt(.9/80), 2, 's')}, unit='It is=a mass; Mass=900 g; Force constant=0.80 N cm-1')
w(O, 'Pendulum and Spring', 'Length=0.800', {'Period': (2*pi*sqrt(.8/g), 3, 's')}, zero='Length', miss='', bad='Length=-1')
w(O, 'Pendulum and Spring', 'It is=a mass; Mass=0.250; Period=0.700', {'Force constant k': (.25*(2*pi/.7)**2, 3, 'N m-1')})
f = 'Ideal Gas'
w(E, f, 'Pressure=1.2e5 Pa; Volume=0.030; Temperature=310', {'Number of molecules': (3600/(k*310), 2)}, unit='Pressure=120 kPa; Volume=30000 cm3; Temperature=37 \xb0C', zero='Temperature', miss='Pressure=1.2e5', bad='Pressure=1e5; Volume=0.03; Temperature=-10')
w(E, f, 'Number of=2.41e24; Volume=0.0500; Temperature=290', {'Pressure': (2.41e24*k*290/.05, 3, 'Pa')})
w(E, f, 'Number of=6.0e23; Pressure=1.0e5 Pa; Temperature=300', {'Volume': (.6*k*300*1e24/1e5, 2, 'm3')})
w(E, f, 'Pressure=2.00e5 Pa; Volume=0.0400; Number of=1.80e24', {'Temperature': (8000/(k*1.8e24), 3, 'K')})
w(E, f, 'Pressure=1.01e5 Pa; Volume=0.0240; Temperature=293; Mass of a molecule=4.65e-26', {'Mass of gas': (1.01e5*.024/(k*293)*4.65e-26, 3, 'kg'), 'Density': (1.01e5/(k*293)*4.65e-26, 3, 'kg m-3')})
n = 1.01e5*.024/(8.31*293)
w(O, f, 'Pressure=1.01e5 Pa; Volume=0.0240; Temperature=293; Molar=28.0 g mol-1', {'Moles': (n, 3, 'mol'), 'Number of molecules': (1.01e5*.024/(k*293), 3), 'Mass of gas': (.028*n, 3, 'kg')}, unit='Pressure=101 kPa; Volume=0.0240; Temperature=293; Molar=0.0280', zero='Temperature', miss='Pressure=1.2e5', bad='Pressure=1e5; Volume=0.03; Temperature=-10')
w(O, f, 'Moles=2.00; Volume=0.0500; Temperature=290', {'Pressure': (2*8.31*290/.05, 3, 'Pa')})
w(O, f, 'Pressure=3.00e5 Pa; Volume=0.0100; Temperature=300; Then p=2.00e5 Pa', {'Moles let in or out': (1000/(8.31*300), 3, 'mol')})
w(O, f, 'Number of=6.0e23; Pressure=1.0e5 Pa; Temperature=300', {'Volume': (.6*k*300*1e24/1e5, 2, 'm3')})
w(O, f, 'Pressure=2.00e5 Pa; Volume=0.0400; Moles=3.00', {'Temperature': (8000/(8.31*3), 3, 'K')})
f = 'Speed of Molecules'
m = 5.3e-26
w(B, f, 'Temperature=300; Mass of a molecule=5.3e-26', {'Mean square speed': (900*k/m, 2, 'm2 s-2'), 'rms speed': (sqrt(900*k/m), 2, 'm s-1'), 'Mean KE of a molecule': (450*k, 3, 'J')}, unit='Temperature=26.85 \xb0C; Mass of a molecule=5.3e-26', zero='Temperature', miss='Volume=300', bad='Temperature=-5; Mass of a molecule=5e-26')
w(B, f, 'Mean square speed=2.50e5; Mass of a molecule=4.65e-26', {'Temperature': (4.65e-26*2.5e5/(3*k), 3, 'K'), 'rms speed': (500, 3, 'm s-1')})
w(B, f, 'Number of=3.0e23; Mass of a molecule=5.3e-26; Mean square speed=2.1e5; Volume=0.010', {'Pressure': (3e23*m*2.1e5/.03, 2, 'Pa')})
w(B, f, 'Density=1.25; rms=490', {'Pressure': (1.25*490**2/3, 3, 'Pa')})
w(B, f, 'Mean KE=6.21e-21', {'Temperature': (6.21e-21/(1.5*k), 3, 'K')})
w(O, f, 'Temperature=310; Molar=0.040', {'rms speed': (sqrt(3*8.31*310/.04), 2, 'm s-1')})

# --- Nuclear and particle physics
f = 'Half-Life and Decay'
w(B, f, 'Amount at start=800; Half-life=6.0; Time gone=18', {'Amount left': (100, 2), 'Decay constant': (log(2)/6, 2, 's-1'), 'Number of half-lives': (3, 2)}, zero='Half-life', miss='Amount at start=800', bad='Amount at start=100; Amount left=300; Half-life=5')
w(B, f, 'Amount at start=1000; Decay constant=0.10; Worked=1.0; How many=3', {'After the steps': (steps(1000, .1, 3), 3), 'Exact, at that time': (1000*exp(-.3), 3)}, miss='Amount at start=1000; Decay constant=0.10; Worked=1.0', bad='Amount at start=1000; Decay constant=0.10; Worked=12; How many=3')
w(B, f, 'Amount at start=5.0e6; Half-life=30; Worked=5.0; How many=6', {'After the steps': (steps(5e6, 5*log(2)/30, 6), 3), 'Exact, at that time': (2.5e6, 3)})
w(B, f, 'Amount at start=640; Decay constant=0.250; Worked=0.40; How many=1', {'After the steps': (576, 3)})
w(B, f, 'Amount at start=200; Decay constant=0.050; Worked=2.0; How many=12', {'After the steps': (steps(200, .1, 12), 3)}, bad='Amount at start=200; Decay constant=0.050; Worked=2.0; How many=13', zero='Amount at start=200; Decay constant=0.050; Worked=0; How many=2')
f = 'Activity'
l = log(2)/(5.27*365.25*86400)
N = 1e-9/(60*EDX['u'])
w(E, f, 'Mass of the isotope=1.0 \xb5g; Its nucleon=60', {'Number of nuclei': (N, 2)}, unit='Mass of the isotope=1.0e-6 g; Its nucleon=60', zero='Mass of the isotope', miss='Its nucleon=60', bad='Mass of the isotope=-1; Its nucleon=60')
w(E, f, 'Mass of the isotope=1.0 \xb5g; Its nucleon=60; Decay constant=4.17e-9', {'Activity': (N*4.17e-9, 2, 'Bq')})
w(E, f, 'Activity=3.70e10; Decay constant=1.37e-11; Its nucleon=226', {'Number of nuclei': (3.7e10/1.37e-11, 3), 'Mass of the isotope': (3.7e10/1.37e-11*226*1.66e-24, 3, 'g')})
w(E, f, 'Number of=4.0e15; Half-life=8.0 h', {'Decay constant': (log(2)/28800, 2, 's-1'), 'Activity': (4e15*log(2)/28800, 2, 'Bq')})
w(E, f, 'Activity=2.0e12; Energy=5.0 MeV', {'Power of the source': (1.6, 2, 'W')})
w(O, f, 'Mass of the isotope=2.00 g; Its molar=60.0; Decay constant=4.17e-9', {'Number of nuclei': (6.02e23/30, 3), 'Activity': (6.02e23/30*4.17e-9, 3, 'Bq')}, zero='Mass of the isotope', miss='Its molar=60', bad='Mass of the isotope=-1; Its molar=60')
w(O, f, 'Mass of the isotope=2.00 g; Its molar=60.0; Half-life=5.27 years', {'Activity': (6.02e23/30*log(2)/(5.27*OCR['yr']), 3, 'Bq')})
w(O, f, 'Activity=2.0e12; Energy=5.0 MeV', {'Power of the source': (1.6, 2, 'W')})
w(O, f, 'Activity=3.70e10; Decay constant=1.37e-11; Its molar=226', {'Mass of the isotope': (3.7e10/1.37e-11/6.02e23*226, 3, 'g')})
w(O, f, 'Number of=4.0e15; Half-life=8.0 h', {'Activity': (4e15*log(2)/28800, 2, 'Bq')})
f = 'Background Count'
w(B, f, 'Count rate=8.60; Background rate=0.40', {'Rate less background': (8.2, 2, 's-1')}, miss='Background rate=0.4', bad='Count rate=0.3; Background rate=0.4')
w(B, f, 'Counts=1830; in time (=60.0; Background rate=0.500', {'Count rate': (30.5, 3, 's-1'), 'Rate less background': (30, 3, 's-1')})
f = 'Binding Energy'
def bind(Z, A, M, mp, mn, el=0): m = Z*(mp + el) + (A - Z)*mn - M; return m, m*c*c, m*c*c/1.6e-13, m*c*c/1.6e-13/A
x = bind(2, 4, 6.646e-27, OCR['mp'], OCR['mn'])
w(O, f, 'Protons=2; Nucleons=4; The mass is of=the nucleus; Mass=6.646e-27 kg', {'Mass defect': (x[0], 2, 'kg'), 'Binding energy': (x[2], 3, 'MeV'), 'Per nucleon': (x[3], 3, 'MeV')}, miss='Protons=2; Nucleons=4; Mass=6.6e-27 kg', bad='Protons=5; Nucleons=4; The mass is of=the nucleus; Mass=6.6e-27 kg', zero='Protons=2; Nucleons=0; The mass is of=the nucleus; Mass=6.6e-27 kg')
x = bind(26, 56, 9.2882e-26, OCR['mp'], OCR['mn'], me)
w(O, f, 'Protons=26; Nucleons=56; The mass is of=the whole; Mass=9.2882e-26 kg', {'Mass defect': (x[0], 3, 'kg'), 'Per nucleon': (x[3], 3, 'MeV')})
x = bind(6, 12, 12*1.661e-27 - 6*me, OCR['mp'], OCR['mn'])
w(O, f, 'Protons=6; Nucleons=12; The mass is of=the nucleus; Mass=1.99265e-26 kg', {'Binding energy': (x[2], 3, 'MeV')})
w(O, f, 'Nucleons=56; Per nucleon=8.79', {'Binding energy': (56*8.79, 4, 'MeV')})
w(O, f, 'Mass defect=3.0e-28 kg; Nucleons=20', {'Binding energy': (27e-12/1.6e-13, 2, 'MeV'), 'Per nucleon': (27e-12/1.6e-13/20, 2, 'MeV')})
x = bind(2, 4, 4.0015, 1.0073, 1.0087)
w(E, f, 'Protons=2; Nucleons=4; The mass is of=the nucleus; Mass=4.0015 u; Mass of a proton=1.0073 u; Mass of a neutron=1.0087 u', {'Mass deficit': (x[0]*1.66e-27, 3, 'kg'), 'Binding energy': (x[0]*1.66e-27*9e16/1.6e-13, 3, 'MeV')}, miss='Protons=2; Nucleons=4; The mass is of=the nucleus; Mass=6.6e-27 kg', bad='Protons=5; Nucleons=4; The mass is of=the nucleus; Mass=6.6e-27 kg; Mass of a proton=1.67e-27 kg; Mass of a neutron=1.675e-27 kg', zero='Protons=2; Nucleons=0; The mass is of=the nucleus; Mass=6.6e-27 kg; Mass of a proton=1.67e-27 kg; Mass of a neutron=1.675e-27 kg')
x = bind(2, 4, 6.64e-27, 1.67e-27, 1.675e-27)
w(E, f, 'Protons=2; Nucleons=4; The mass is of=the nucleus; Mass=6.64e-27 kg; Mass of a proton=1.67e-27 kg; Mass of a neutron=1.675e-27 kg', {'Mass deficit': (x[0], 3, 'kg'), 'Binding energy': (x[2], 3, 'MeV')})
x = bind(8, 16, 2.65602e-26, 1.6726e-27, 1.6749e-27, 9.11e-31)
w(E, f, 'Protons=8; Nucleons=16; The mass is of=the whole; Mass=2.65602e-26 kg; Mass of a proton=1.6726e-27 kg; Mass of a neutron=1.6749e-27 kg', {'Binding energy': (x[2], 3, 'MeV'), 'Per nucleon': (x[3], 3, 'MeV')})
w(E, f, 'Nucleons=56; Per nucleon=8.79', {'Binding energy': (56*8.79, 4, 'MeV')})
w(E, f, 'Mass deficit=3.0e-28 kg; Nucleons=20', {'Binding energy': (27e-12/1.6e-13, 2, 'MeV')})
f = 'Energy of a Reaction'
mev = {E: EDX['u']*9e16/1.6e-13, O: OCR['u']*9e16/1.6e-13}
for b in (E, O):
    w(b, f, '', {'Energy released': (.0189*mev[b], 3, 'MeV')}, table=[['R', '', '2.0136'], ['R', '', '3.0155'], ['P', '', '4.0015'], ['P', '', '1.0087']], miss=[['R', '', '2.0136']], bad=[['R', '', '-2'], ['P', '', '1']])
    w(b, f, 'The table=masses in kg', {'Energy released': (3e-29*9e16/1.6e-13, 3, 'MeV')}, table=[['R', '', '6.680e-27'], ['P', '', '6.650e-27']])
    w(b, f, 'The table=binding', {'Energy released': (28.3 - 2*2.22, 3, 'MeV')}, table=[['R', '2', '2.22'], ['P', '', '28.3']])
    w(b, f, 'The table=BE per', {'Energy released': (141*8.4 + 92*8.7 - 235*7.6, 3, 'MeV')}, table=[['R', '235', '7.6'], ['P', '141', '8.4'], ['P', '92', '8.7']])
    w(b, f, 'The table=masses in MeV', {'Energy released': (938.3 + 939.6 - 1875.6, 2, 'MeV')}, table=[['R', '', '938.3'], ['R', '', '939.6'], ['P', '', '1875.6']])
    w(b, f, '', {'Energy needed': (.0013*mev[b], 3, 'MeV')}, table=[['R', '', '18.0057'], ['P', '', '18.0070']])
f = 'Nuclide After Decays'
w(B, f, 'Nucleons=232; Protons=90; Alphas=6; Beta minus=4', {'Nucleons A': '208', 'Protons Z': '82'}, miss='Nucleons=232', bad='Nucleons=2; Protons=1; Alphas=3', zero='Nucleons=0; Protons=0; Alphas=1')
w(B, f, 'Nucleons=238; Protons=92; Nucleons A at end=206; Protons Z at end=82', {'Alphas emitted': '8', 'Beta minus emitted': '6'})
w(B, f, 'Nucleons=22; Protons=11; Beta plus=1', {'Nucleons A': '22', 'Protons Z': '10'})
w(B, f, 'Nucleons=87; Protons=35; Neutrons=1', {'Nucleons A': '86', 'Protons Z': '35'})
w(B, f, 'Nucleons=210; Protons=84; Alphas=1', {'Nucleons A': '206', 'Protons Z': '82'})
f = 'Annihilation, Pairs'
w(B, f, '', {'Energy of a photon': (me*9e16/1.6e-13, 3, 'MeV'), 'Its frequency': (me*9e16/h, 3, 'Hz'), 'Its wavelength': (h/(me*c), 3, 'm')}, miss='Mass of=', bad='Mass of=-1')
w(B, f, 'Mass of=1.67e-27', {'Energy of a photon': (1.67e-27*9e16/1.6e-13, 3, 'MeV')}, zero='Mass of=0')
w(B, f, 'It is=Pair', {'Energy of a photon': (2*me*9e16/1.6e-13, 3, 'MeV'), 'Its frequency': (2*me*9e16/h, 3, 'Hz')})
w(B, f, 'It is=Pair; Mass of=1.88e-28', {'Energy of a photon': (2*1.88e-28*9e16/1.6e-13, 3, 'MeV')})
w(B, f, 'KE of=0.200', {'Energy of a photon': (me*9e16/1.6e-13 + .2, 3, 'MeV')})
for b, f, half in ((E, 'Gamma Absorption', 'Thickness that halves it'), (O, 'X-ray Attenuation', 'Half-value thickness')):
    co = {E: 'Absorption', O: 'Attenuation'}[b]
    w(b, f, 'Intensity going=500; Thickness=0.0200; %s=60.0' % co, {'Intensity coming out': (500*exp(-1.2), 3), 'Percentage through': (100*exp(-1.2), 3, '%'), half: (log(2)/60, 3, 'm')}, unit='Intensity going=500; Thickness=2.00 cm; %s=0.600 cm-1' % co, miss='Thickness=0.02', bad='Intensity going=500; Thickness=-1; %s=60' % co, zero='%s=0; Thickness=0' % co)
    w(b, f, 'Percentage through=25.0; Thickness=0.0300', {co + ' coeff. \xb5': (log(4)/.03, 3, 'm-1'), half: (.015, 3, 'm')})
    w(b, f, '%s=0.0120; Thickness=0.0480' % half, {'Percentage through': (6.25, 3, '%')})
    w(b, f, 'Intensity going=900; Intensity coming=300; %s=45.0' % co, {'Thickness': (log(3)/45, 3, 'm')})
    w(b, f, 'Intensity coming=120; Percentage absorbed=80.0', {'Intensity going in': (600, 3)})
w(O, 'Nuclear Radius', 'Nucleons A=56; r0=1.25', {'Its radius': (1.25*56**(1/3), 3, 'fm')}, zero='Nucleons A', miss='Nucleons A=5', bad='Nucleons A=-5')
w(O, 'Nuclear Radius', 'Nucleons A=27; Its radius=3.60; Nucleons, another=216', {'r0': (1.2, 3, 'fm'), 'Radius of that one': (7.2, 3, 'fm')})
w(O, 'Nuclear Radius', 'Its radius=6.0; r0=1.2', {'Nucleons A': (125, 2)})

# --- Space
f = 'Parallax'
w(E, f, "Radius of Earth=1.50e11; Parallax angle=4.0e-6 rad", {'Distance of the star': (1.5e11/tan(4e-6), 2, 'm'), 'Angle in 6 months': '8.0e-6 rad'}, zero='Radius of Earth=1.5e11; Parallax=0', miss='Radius of Earth=1.5e11', bad='Radius of Earth=1.5e11; Parallax=-1')
w(E, f, "Radius of Earth=1.50e11; Angle in 6=2.00e-6 rad", {'Distance of the star': (1.5e17, 3, 'm')})
w(E, f, "Radius of Earth=1.50e11; Distance=4.0e16 m", {'Parallax angle': (atan(1.5e11/4e16), 2, 'rad')})
w(E, f, "Distance=9.0e16 m; Parallax angle=1.7e-6 rad", {"Radius of Earth's orbit": (9e16*1.7e-6, 2, 'm')})
w(E, f, "Radius of Earth=1.50e11; Parallax angle=2.10e-4 \xb0", {'Distance of the star': (1.5e11/tan(R(2.1e-4)), 3, 'm')})
wn = EDX['wien']
f = 'Black Body Radiation'
w(E, f, 'Peak=415', {'Surface temperature': (wn/415e-9, 3, 'K')}, unit='Peak=4.15e-7 m', zero='Peak', miss='', bad='Peak=-415')
w(E, f, 'Surface temp=5800; Radius=6.96e8', {'Peak wavelength': (wn/5800*1e9, 3, 'nm'), 'Luminosity': (4*pi*6.96e8**2*SB*5800**4, 3, 'W')})
w(E, f, 'Luminosity=3.8e26; Surface temp=5800', {'Radius': (sqrt(3.8e26/(4*pi*SB*5800**4)), 2, 'm')})
w(E, f, 'Luminosity=3.8e26; Distance=1.5e11 m', {'Intensity at Earth': (3.8e26/(4*pi*2.25e22), 2, 'W m-2')})
w(E, f, 'Luminosity=60.0; Surface area=3.20e-5', {'Surface temperature': ((60/(SB*3.2e-5))**.25, 3, 'K')})
f = 'Star: Wien and Stefan'
w(O, f, 'Surface temp=5800; Radius=6.96e8', {'Luminosity': (4*pi*6.96e8**2*SB*5800**4, 3, 'W')}, zero='Surface temp', miss='Surface temp=5800', bad='Surface temp=-5; Radius=7e8')
w(O, f, 'Peak=415; Wien=2.90e-3', {'Surface temperature': (2.9e-3/415e-9, 3, 'K')}, miss='Peak=415')
w(O, f, 'Peak=500; Surface temp=5800', {'Wien constant, m K': (2.9e-3, 3)})
w(O, f, 'Luminosity=3.8e26; Surface temp=5800', {'Radius': (sqrt(3.8e26/(4*pi*SB*5800**4)), 2, 'm')})
w(O, f, 'Luminosity=3.8e26; Distance=1.5e11 m', {'Intensity at Earth': (3.8e26/(4*pi*2.25e22), 2, 'W m-2')})
f = 'Two Stars Compared'
w(B, f, 'Temperature of star 1=5800; Peak wavelength of 1=500; Peak wavelength of 2=290', {'Temperature of star 2': (5800*500/290, 3, 'K')}, unit='Temperature of star 1=5800; Peak wavelength of 1=5.00e-7 m; Peak wavelength of 2=0.290 \xb5m', zero='Temperature of star 1=5800; Peak wavelength of 1=500; Peak wavelength of 2=0', miss='Peak wavelength of 1=500', bad='Temperature of star 1=-5800; Peak wavelength of 1=500; Peak wavelength of 2=290')
w(B, f, 'Radius 1=3.00; Temperature of star 1=10000; Temperature of star 2=5800', {'Luminosity 1 / lum. 2': (9*(1e4/5800)**4, 3)})
w(B, f, 'Temperature of star 1=4000; Temperature of star 2=6000; Peak wavelength of 2=483', {'Peak wavelength of 1': (724.5, 3, 'nm')})
w(B, f, 'Luminosity 1=400; Temperature of star 1=3500; Temperature of star 2=7000', {'Radius 1 / radius 2': (80, 3)})
w(B, f, 'Radius of star 1=1.4e9; Radius of star 2=7.0e8; Peak wavelength of 1=600; Peak wavelength of 2=300', {'Luminosity 1 / lum. 2': (4/16, 2)})
f = 'Doppler, Red Shift'
z = 6.6/656.3
w(O, f, 'Wavelength in=656.3; Wavelength seen=662.9', {'Change of wavelength': '6.6 nm', 'Red shift': (z, 3), 'Speed away': (z*3e8, 3, 'm s-1')}, unit='Wavelength in=6.563e-7 m; Wavelength seen=6.629e-7 m', zero='Wavelength in', miss='Wavelength in=656', bad='Wavelength in=-656; Wavelength seen=662')
f = "Hubble's Law"
w(E, f, 'Speed away=1500; Hubble=70.0', {'Distance': (1500/70, 3, 'Mpc')}, miss='Speed away=1500', zero='Speed away=1500; Hubble=0', bad='Speed away=-1500; Hubble=70')
w(E, f, 'Red shift=0.0500; Distance=210', {'Speed away': (15000, 3, 'km s-1'), 'Hubble constant': (15000/210, 3, 'km s-1 Mpc-1')})
w(E, f, 'Hubble=2.30e-18 s-1; Distance=4.0e24 m', {'Speed away': (9200, 2, 'km s-1')})
w(E, f, 'Hubble=68.0', {'Age of the Universe': (1/(68/3.086e19)/(365.25*86400), 3, 'years')})
w(E, f, 'Speed away=6000; Distance=2.70e24 m', {'Hubble constant': (6e6/2.7e24*3.086e19, 3, 'km s-1 Mpc-1')})
H = 70e3/(1e6*OCR['pc'])
w(O, f, 'Hubble=70.0', {'Age of the Universe': (1/H/OCR['yr'], 3, 'years')}, miss='Distance=100', zero='Speed away=1500; Hubble=0', bad='Speed away=-1500; Hubble=70')
w(O, f, 'Speed away=1500; Hubble=70.0', {'Distance': (1500/70, 3, 'Mpc')})
w(O, f, 'Red shift=0.0500; Hubble=2.20e-18 s-1; Distance= m', {'Speed away': (15000, 3, 'km s-1'), 'Distance': (1.5e7/2.2e-18, 3, 'm')})
w(O, f, 'Distance=100; Hubble=68.0', {'Speed away': (6800, 3, 'km s-1')})
w(O, f, 'Speed away=6000; Distance=2.70e24 m; Hubble= s-1', {'Hubble constant': (6e6/2.7e24, 3, 's-1')})
f = 'Black Hole'
w(O, f, 'Mass=3.0e31', {'Event horizon radius': (2*G*3e31/9e16, 2, 'm')}, zero='Mass', miss='', bad='Mass=-3')
w(O, f, 'Event horizon=9.0e3', {'Mass': (9e3*9e16/(2*G), 2, 'kg')})

# --- Medical imaging (OCR)
f = 'Ultrasound Reflection'
Z1, Z2 = 1.38e6, 1.70e6
w(O, f, 'Impedance Z1=1.38e6; Impedance Z2=1.70e6', {'Fraction reflected': (((Z2 - Z1)/(Z1 + Z2))**2, 3), 'Percentage reflected': (100*((Z2 - Z1)/(Z1 + Z2))**2, 3, '%')}, zero='Impedance Z1=0; Impedance Z2=0', miss='Impedance Z1=1.4e6', bad='Impedance Z1=-1; Impedance Z2=2')
w(O, f, 'Density 1=1.30; Speed of sound in 1=340; Density 2=1060; Speed of sound in 2=1550', {'Fraction reflected': (((1060*1550 - 442)/(1060*1550 + 442))**2, 3)})
w(O, f, 'Density 1=1060; Speed of sound in 1=1550', {'Impedance Z1': (1060*1550, 3, 'kg m-2 s-1')})
w(O, f, 'Impedance Z1=1.65e6; Density 1=1050', {'Speed of sound in 1': (1.65e6/1050, 3, 'm s-1')})
w(O, f, 'Impedance Z1=1.6e6; Impedance Z2=1.6e6', {'Percentage transmitted': (100, 2, '%')})
f = 'Ultrasound Doppler'
w(O, f, 'Frequency sent=5.0; Speed of the blood=0.30; Angle=60; Speed of ultra=1570', {'Change of frequency': (5e6*(2*.3*.5/1570), 2, 'Hz')}, unit='Frequency sent=5000 kHz; Speed of the blood=30 cm s-1; Angle=1.047198 rad; Speed of ultra=1.57 km s-1', zero='Frequency sent', miss='Frequency sent=5', bad='Frequency sent=5; Speed of the blood=0.3; Angle=90; Speed of ultra=1570')
w(O, f, 'Frequency sent=8.00; Change=1.20 kHz; Angle=35.0; Speed of ultra=1540', {'Speed of the blood': (1200*1540/(16e6*cos(R(35))), 3, 'm s-1')})
w(O, f, 'Frequency sent=6.0; Change=1800; Speed of the blood=0.40; Speed of ultra=1600', {'Angle beam to flow': (D(acos(1800*1600/(12e6*.4))), 2, DG)})
w(O, f, 'Change=900; Speed of the blood=0.25; Angle=45; Speed of ultra=1550', {'Frequency sent out': (900*1550/(.5*cos(R(45)))/1e6, 2, 'MHz')})
w(O, f, 'Frequency sent=4.0; Speed of the blood=0.50; Angle=0; Speed of ultra=1500', {'Change of frequency': (4e6/1500, 2, 'Hz')})

if __name__ == '__main__':
    for f, v, want, more in CASES: print(more['board'], '|', f, '|', v or more.get('table'), '|', want)
    print(len(CASES), 'cases')
