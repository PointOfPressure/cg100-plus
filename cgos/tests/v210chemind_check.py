#!/usr/bin/env python3
"""The independent check of Chemistry for Edexcel (9CH0) and OCR A (H432): where the expected values of sci_chemind_cases.py come from.
Every number is worked out here from the definition, in plain Python, with the boards' constants typed from their own data sheets; nothing is read from the
program, from v210chem_check.py or from sci_chem_cases.py.
    v210chemind_check.py            works everything out again and compares it with sci_chemind_cases.py: 'passed N of M'
    v210chemind_check.py --write    writes sci_chemind_cases.py
    v210chemind_check.py --play     needs the simulator: the program's Ar values against the periodic tables below, and tables in which a wrong value was
                                    typed, then corrected, against the same table typed right
A value is (number, figures, unit): figures 3 is 3 significant figures, '.2' two decimal places. They are those of the value typed with the fewest."""
import math, os, re, sys
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__))
CASEFILE = HERE + '/sci_chemind_cases.py'

# ---- the data sheets
# Edexcel: Data Booklet for 9CH0, issue 2, summer 2017 (qualifications.pearson.com): p1 constants, p6 periodic table (whole numbers from Ce on)
# OCR: Data Sheet for Chemistry A, H032/H432, 2020, CST263 (ocr.org.uk): p2 constants, p4 periodic table (blank: no value printed)
Z = ('H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La '
     'Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am').split()
FIRST = ('1.0 4.0 6.9 9.0 10.8 12.0 14.0 16.0 19.0 20.2 23.0 24.3 27.0 28.1 31.0 32.1 35.5 39.9 39.1 40.1 45.0 47.9 50.9 52.0 54.9 55.8 58.9 58.7 63.5 65.4 69.7 72.6 74.9 79.0 79.9 83.8 '
         '85.5 87.6 88.9 91.2 92.9 95.9')               # (H to Mo: the two sheets print the same)
MID = '101.1 102.9 106.4 107.9 112.4 114.8 118.7 121.8 127.6 126.9 131.3 132.9 137.3 138.9'        # (Ru to La: the same)
HEAVY = '178.5 180.9 183.8 186.2 190.2 192.2 195.1 197.0 200.6 204.4 207.2 209.0'                  # (Hf to Bi: the same)
AR = {'Edexcel': (FIRST + ' 98 ' + MID + ' 140 141 144 147 150 152 157 159 163 165 167 169 173 175 ' + HEAVY + ' 209 210 222 223 226 227 232 231 238 237 242 243').split(),
      'OCR': (FIRST + ' - ' + MID + ' 140.1 140.9 144.2 144.9 150.4 152.0 157.2 158.9 162.5 164.9 167.3 168.9 173.0 175.0 ' + HEAVY + ' - - - - - - 232.0 - 238.1 - - -').split()}
AR = {b: {z: float(a) for z, a in zip(Z, v) if a != '-'} for b, v in AR.items()}
assert all(len(v) > 80 for v in AR.values()) and AR['OCR']['U'] == 238.1 and AR['Edexcel']['Am'] == 243 and AR['OCR']['Lu'] == 175
class B:
    def __init__(s, name, R): s.name, s.R, s.ar = name, R, AR[name]
    def mr(s, f):                       # brackets, a number behind, .5H2O
        t = 0
        for part in f.split('^')[0].split('.'):
            k = re.match(r'\d+', part)
            stack = [0]
            for a, n, o, c, m in re.findall(r'([A-Z][a-z]?)(\d*)|(\()|(\))(\d*)', part[k.end():] if k else part):
                if o: stack.append(0)
                elif c: x = stack.pop(); stack[-1] += x * int(m or 1)
                else: stack[-1] += s.ar[a] * int(n or 1)
            t += stack[0] * (int(k.group()) if k else 1)
        return t
E, O = B('Edexcel', 8.31), B('OCR', 8.314)
L, VM, KW, C_WATER = 6.02e23, 24.0, 1.00e-14, 4.18      # the same on both (4.18: Edexcel's specification, OCR's sheet)
log, ln, exp, sqrt = math.log10, math.log, math.exp, math.sqrt

# ---- writing a value as a student does
def fig(x, n):
    d = Decimal(repr(x * (1 + 1e-14)))
    if x == 0: return '0'
    q = Decimal(1).scaleb(-int(n[1:])) if isinstance(n, str) else Decimal(1).scaleb(d.adjusted() - n + 1)
    r = d.quantize(q, ROUND_HALF_UP)
    if not isinstance(n, str) and r.adjusted() > d.adjusted(): r = r.quantize(Decimal(1).scaleb(r.adjusted() - n + 1))
    a = r.adjusted()
    if isinstance(n, str) or -4 <= a < 5: return format(r, 'f')
    m = format(r.scaleb(-a), 'f')
    return '%sx10%d' % (m, a)
# (a value from data with 2 figures is shown with 3: these boards take a mark for too few figures, not for too many)
def shown(v): return v if isinstance(v, str) else (fig(v[0], 3 if v[1] == 2 else v[1]) + ' ' + (v[2] if len(v) > 2 else '')).strip()

LIST = []
def c(boards, form, vals, want, **more):
    """boards: E, O or EO; form and rows may be a pair (Edexcel's name, OCR's); want: board -> {answer: value}"""
    for i, b in enumerate((E, O)):
        if 'EO'[i] not in boards: continue
        pick = lambda x: x[i] if isinstance(x, tuple) else x
        m = {k: v for k, v in ((k, pick(v)) for k, v in more.items()) if v is not None}
        LIST.append((pick(form), pick(vals), {pick(k): shown(v) for k, v in want(b).items()}, dict(m, board=b.name)))
def note(s): LIST.append(s)
def fit(x, y):                          # least squares by the normal equations, through the means
    mx, my = sum(x) / len(x), sum(y) / len(y)
    m = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
    return m, my - m * mx
def solve(f, lo, hi):                   # by halving
    a = f(lo) > 0
    for _ in range(300):
        q = (lo + hi) / 2
        if (f(q) > 0) == a: lo = q
        else: hi = q
    return (lo + hi) / 2
T = lambda s: [r.split(',') for r in s.split(';')]       # a table: rows ; cells ,

# ==== Amount of substance ====================================================================================
note('Moles: the Avogadro constant is 6.02x10^23 on both sheets, Ar of Mo, U and Gd are the sheet\'s own')
c('EO', 'Moles', 'Mass=3.55; Mr=Na2MoO4', lambda b: {'Moles': (3.55 / b.mr('Na2MoO4'), 3, 'mol'), 'Number of particles': (3.55 / b.mr('Na2MoO4') * L, 3)}, zero='Mass', miss='Mr=Na2MoO4')
c('EO', 'Moles', 'Number of particles=4.515e23', lambda b: {'Moles': (4.515e23 / L, 4, 'mol')}, zero='Number of particles')
c('EO', 'Moles', 'Mass=8.50; Mr=UO2', lambda b: {'Moles': (8.50 / b.mr('UO2'), 3, 'mol')}, work=('=270', '270.1'), unit='Mass=0.00850 kg; Mr=UO2')
c('EO', 'Moles', 'Mass=2.50 tonnes; Mr=CaCO3', lambda b: {'Moles': (2.50e6 / 100.1, 3, 'mol')})
c('EO', 'Moles', 'Mass=1.71; Mr=Al2(SO4)3; Volume of solution=250; Such ions=3', lambda b: {'Conc. of the ion': (3 * 1.71 / 342.3 / .250, 3, 'mol dm-3')})
c('EO', 'Moles', 'Mass=36.0 mg; Mr=H2O', lambda b: {'Number of particles': (.0360 / 18.0 * L, 3)})
c('EO', 'Moles', 'Moles=0.0250; Mass=2.40', lambda b: {'Mr (or a formula)': (2.40 / .0250, 3)})
c('EO', 'Mr from a Formula', 'Formula=Gd2(SO4)3', lambda b: {'Mr': (b.mr('Gd2(SO4)3'), '.1')})
c('EO', 'Mr from a Formula', 'Formula=(NH4)6Mo7O24.4H2O', lambda b: {'Mr': (b.mr('(NH4)6Mo7O24.4H2O'), '.1')})
c('EO', 'Mr from a Formula', 'Formula=UO2(NO3)2.6H2O', lambda b: {'Mr': (b.mr('UO2(NO3)2.6H2O'), '.1')})
c('EO', 'Mr from a Formula', 'Formula=Nd2O3', lambda b: {'Mr': (b.mr('Nd2O3'), '.1')})
c('EO', 'Mr from a Formula', 'Formula=CuSO4.5H2O', lambda b: {'Mr': (b.mr('CuSO4.5H2O'), '.1')})
note('Gas Volume: 24 dm3 for 1 mol; the other substance through the equation')
c('EO', 'Gas Volume (24 dm3)', 'Another=Yes; Gas in=1; Other in=1; Mass of other=1.25; Mr of other=CaCO3', lambda b: {'Volume of gas': (1.25 / 100.1 * VM, 3, 'dm3')},
  zero='Mass of other', miss='Another=Yes; Mass of other=1.25; Mr of other=CaCO3', unit='Another=Yes; Gas in=1; Other in=1; Mass of other=0.00125 kg; Mr of other=CaCO3')
c('EO', 'Gas Volume (24 dm3)', 'Another=Yes; Gas in=3; Other in=2; Mass of other=0.540; Mr of other=Al', lambda b: {'Volume of gas': (.540 / 27.0 * 3 / 2 * VM, 3, 'dm3')})
c('EO', 'Gas Volume (24 dm3)', 'Volume of gas=480 cm3; Another=Yes; Gas in=1; Other in=2; Mr of other=H2O2', lambda b: {'Mass of other': (.480 / VM * 2 * 34.0, 3, 'g')}, zero='Volume of gas')
c('EO', 'Gas Volume (24 dm3)', 'Volume of gas=144 cm3; Another=Yes; Gas in=1; Other in=1; Mass of other=0.146', lambda b: {'Mr of other': (.146 / (.144 / VM), 3)})
c('EO', 'Gas Volume (24 dm3)', 'Volume of gas=99.0 cm3; Moles of gas=0.00415; Volume of 1 mol=', lambda b: {'Volume of 1 mol': (.0990 / .00415, 3, 'dm3 mol-1')})
c('EO', 'Gas Volume (24 dm3)', 'Volume of gas=1.20 dm3; Mr of gas=CO2', lambda b: {'Mass of gas': (1.20 / VM * 44.0, 3, 'g')})
c('EO', 'Gas Volume (24 dm3)', 'Another=Yes; Gas in=5; Other in=4; Moles of other=0.0600; Mr of gas=O2', lambda b: {'Volume of gas': (.0600 * 5 / 4 * VM, 3, 'dm3'), 'Mass of gas': (.0600 * 5 / 4 * 32.0, 3, 'g')})
note('Molecular Formula')
for a, q, n in (('CH2O', '180', 'C6H12O6'), ('C2H5', '58', 'C4H10'), ('CH2', '84', 'C6H12'), ('CH2Br', '188', 'C2H4Br2'), ('HO', '34', 'H2O2'), ('P2O5', '284', 'P4O10')):
    assert abs(E.mr(n) - float(q)) < .6 and abs(E.mr(n) / E.mr(a) - round(E.mr(n) / E.mr(a))) < 1e-9
    c('EO', 'Molecular Formula', 'Empirical=%s; Mr, or m/z=%s' % (a, q), lambda b: {'Molecular formula': n}, bad='Empirical=CH2O; Mr, or m/z=100' if a == 'CH2O' else None, zero='Mr, or m/z' if a == 'CH2' else None, miss='Empirical=HO' if a == 'HO' else None)
note('Atom Economy: over all the products')
c('EO', 'Atom Economy', 'Mr of desired=Fe; Product in=2; Mr of other product 1=CO2; 1 in=3', lambda b: {'Atom economy': (100 * 2 * 55.8 / (2 * 55.8 + 3 * 44.0), 3, '%')}, zero='Mr of desired', miss='Mr of desired=Fe; Mr of other product 1=CO2; 1 in=3',
  bad='Mr of other product 1=CO2; 1 in=3')
c('EO', 'Atom Economy', 'Mr of desired=C2H5OH; Product in=2; Mr of other product 1=CO2; 1 in=2', lambda b: {'Atom economy': (100 * 92.0 / 180.0, 3, '%')}, unit='Mr of desired=46.0; Product in=2; Mr of other product 1=44.0; 1 in=2')
c('EO', 'Atom Economy', 'Mr of desired=C2H5Br; Product in=1', lambda b: {'Atom economy': (100, 3, '%')})
c('EO', 'Atom Economy', 'Mr of desired=Ti; Product in=1; Mr of other product 1=MgCl2; 1 in=2', lambda b: {'Atom economy': (100 * 47.9 / (47.9 + 2 * 95.3), 3, '%')}, miss='Mr of desired=Ti; Product in=1; Mr of other product 1=MgCl2')
c('EO', 'Atom Economy', 'Mr of desired=O2; Product in=1; Mr of other product 1=K2MnO4; 1 in=1; Mr of other product 2=MnO2; 2 in=1', lambda b: {'Atom economy': (100 * 32.0 / (32.0 + 197.1 + 86.9), 3, '%')})
c('EO', 'Atom Economy', 'Mr of desired=C6H5NO2; Product in=1; Mr of other product 1=H2O; 1 in=1; Mr of other product 2=H2SO4; 2 in=1; Mr of other product 3=N2O; 3 in=2',
  lambda b: {'Atom economy': (100 * 123.0 / (123.0 + 18.0 + 98.1 + 2 * 44.0), 3, '%')}, miss='Mr of desired=C6H5NO2; Product in=1; Mr of other product 3=N2O')
note('Formula from Ions: the lowest whole numbers for which the charges add up to 0')
def salt(p, a, q, b, brp=False, brq=False):
    n = next(n for n in range(1, 9) if n * a % b == 0); k = n * a // b
    w = lambda f, n, br: ('(%s)%d' % (f, n) if br else '%s%d' % (f, n)) if n > 1 else f
    return w(p, n, brp) + w(q, k, brq)
def ions(vals, args, **more): c('EO', 'Formula from Ions', vals, lambda b: {'Formula': salt(*args), 'Mr': (b.mr(salt(*args)), '.1')}, **more)
ions('Positive=Al^3+; Negative=SO4^2-', ('Al', 3, 'SO4', 2, 0, 1), miss='Positive=Al^3+', bad='Positive=Al^3+; Negative=NH4^+')
ions('Positive=NH4; Negative=SO4', ('NH4', 1, 'SO4', 2, 1, 1), miss='Negative=SO4')
ions('Positive=Fe; Oxidation=3; Negative=OH', ('Fe', 3, 'OH', 1, 0, 1), miss='Positive=Fe; Negative=OH', bad='Positive=Fe^2+; Oxidation=3; Negative=OH')
ions('Positive=Ca^2+; Negative=PO4^3-', ('Ca', 2, 'PO4', 3, 0, 1), bad='Positive=Cl^-; Negative=PO4^3-')
ions('Positive=Mg; Negative=O', ('Mg', 2, 'O', 2))
ions('Positive=Cu; Oxidation=1; Negative=O', ('Cu', 1, 'O', 2), zero='Oxidation')
ions('Positive=Pb; Oxidation=4; Negative=O', ('Pb', 4, 'O', 2), bad='Positive=Pb; Oxidation=9; Negative=O')
ions('Positive=Al; Negative=N^3-', ('Al', 3, 'N', 3))
ions('Positive=Hg2^2+; Negative=Cl', ('Hg2', 2, 'Cl', 1))
ions('Positive=Hg2^2+; Negative=PO4', ('Hg2', 2, 'PO4', 3, 1, 1))
ions('Positive=Ca; Negative=CH3COO', ('Ca', 2, 'CH3COO', 1, 0, 1))
ions('Positive=Fe^3+; Negative=C2O4', ('Fe', 3, 'C2O4', 2, 0, 1), bad='Positive=Fe^3+; Negative=C2O5')
ions('Positive=Na; Negative=O2^2-', ('Na', 1, 'O2', 2))
ions('Positive=H; Negative=PO4', ('H', 1, 'PO4', 3))
ions('Positive=Mg; Negative=HCO3', ('Mg', 2, 'HCO3', 1, 0, 1), bad='Positive=Ar; Negative=HCO3')
ions('Positive=K; Negative=Cr2O7', ('K', 1, 'Cr2O7', 2), bad='Positive=K; Negative=Na')
note('% Uncertainty with an accepted value: 100 x the distance from the accepted value / the accepted value')
c('EO', '% Uncertainty', 'Result found=4.05; Accepted=4.18', lambda b: {'Percentage error': (100 * .13 / 4.18, 3, '%')}, zero='Accepted', miss='Accepted=4.18')
c('EO', '% Uncertainty', 'Value measured=10.4; Accepted=10.0', lambda b: {'Percentage error': (4.0, 3, '%')}, zero='Value measured')
c('EO', '% Uncertainty', 'Uncertainty each=0.050; Number of readings=2; Value measured=24.50; Accepted=25.00', lambda b: {'Percentage error': (2.0, 2, '%'), 'Percentage uncertainty': (100 * 2 * .050 / 24.50, 2, '%')}, work=['more than the uncertainty'])
c('EO', '% Uncertainty', 'Uncertainty each=0.50; Number of readings=2; Value measured=6.50; Accepted=6.90', lambda b: {'Percentage error': (100 * .40 / 6.90, 2, '%'), 'Percentage uncertainty': (100 * 1.00 / 6.50, 2, '%')}, work=['within the uncertainty'])
c('EO', '% Uncertainty', 'Percentage uncertainty=1.50; 2nd %=2.25; Result found=52.0; Accepted=57.1', lambda b: {'Percentage error': (100 * 5.1 / 57.1, 3, '%'), 'Total % uncertainty': (3.75, 3, '%'), 'Uncertainty in result': (3.75 / 100 * 52.0, 3)}, work=['more than the uncertainty'])
c('EO', '% Uncertainty', 'Result found=7.35; Accepted=7.35', lambda b: {'Percentage error': (0, 3, '%')})
note('OCR: the mean of the concordant titres, or of the two closest')
c('O', 'Mean Titre', '', lambda b: {'Mean titre': ((24.35 + 24.55) / 2, '.2', 'cm3')}, table=T(',,24.35;,,24.90;,,24.55'), work=['the two closest are used'], miss=T(',,24.35'), bad=T(',,24.00;,,24.30;,,24.60'))
c('O', 'Mean Titre', '', lambda b: {'Mean titre': ((23.15 + 23.35) / 2, '.2', 'cm3')}, table=T('23.95,0.10,;24.15,1.00,;47.30,23.95,'), work=['two closest'])       # 23.85, 23.15, 23.35
c('O', 'Mean Titre', '', lambda b: {'Mean titre': ((21.10 + 21.20 + 21.15) / 3, '.2', 'cm3')}, table=T(',,21.60;,,21.10;,,21.20;,,21.15'))
c('O', 'Mean Titre', '', lambda b: {'Mean titre': ((18.40 + 18.50) / 2, '.2', 'cm3')}, table=T(',,18.40;,,18.50;,,19.00;,,19.15'), bad=T('10.00,24.00,;,,24.10'))
c('O', 'Mean Titre', '', lambda b: {'Mean titre': ((25.00 + 25.15) / 2, '.2', 'cm3')}, table=T(',,25.00;,,25.15'), work=['two closest'], bad=T(',,-25.00;,,25.15'))
note('OCR: R is 8.314')
c('O', 'Ideal Gas pV=nRT', 'Pressure=100; Temperature=298; Moles of gas=0.05000; Volume of gas=? cm3', lambda b: {'Volume of gas': (.05 * b.R * 298 / 1e5 * 1e6, 3, 'cm3')}, zero='Pressure', miss='Pressure=100; Temperature=298')
c('O', 'Ideal Gas pV=nRT', 'Pressure=100.0; Temperature=350.0; Volume of gas=2.0000 dm3', lambda b: {'Moles of gas': (1e5 * 2e-3 / b.R / 350, 4, 'mol')})
c('O', 'Ideal Gas pV=nRT', 'Pressure=101; Volume of gas=74.0 cm3; Temperature=100 \xb0C; Mass of gas=0.175', lambda b: {'Mr of gas': (.175 / (101e3 * 74e-6 / b.R / 373), 3)}, unit='Pressure=101000 Pa; Volume of gas=0.0740 dm3; Temperature=373 K; Mass of gas=175 mg')
c('O', 'Ideal Gas pV=nRT', 'Pressure=1.50 atm; Volume of gas=3.00 dm3; Moles of gas=0.200', lambda b: {'Temperature': (1.50 * 101325 * 3e-3 / .2 / b.R, 3, 'K')})
c('O', 'Ideal Gas pV=nRT', 'Temperature=1000.0; Volume of gas=1.000 m3; Moles of gas=1.000', lambda b: {'Pressure': (b.R, 4, 'kPa')})
c('O', 'Ideal Gas pV=nRT', 'Pressure=100; Temperature=298; Another=Yes; Gas in=1; Other in=2; Mass of other=0.345; Mr of other=Na', lambda b: {'Volume of gas': (.345 / 23.0 / 2 * b.R * 298 / 1e5 * 1e3, 3, 'dm3')})

# ==== Atomic structure =======================================================================================
note('Protons and Electrons: the sub-shells are filled 1s 2s 2p 3s 3p 4s 3d 4p; Cr and Cu keep one 4s electron; a d-block ion loses 4s first')
def shells(z, e):
    full = dict(zip('1s 2s 2p 3s 3p 3d 4s 4p'.split(), (2, 2, 6, 2, 6, 10, 2, 6)))
    n, left = dict.fromkeys(full, 0), min(z, e)
    if e >= z:                          # an atom, and what a negative ion adds goes on in the same order
        left = e
        for s in '1s 2s 2p 3s 3p 4s 3d 4p'.split(): n[s] = min(left, full[s]); left -= n[s]
        if z in (24, 29) and e == z: n['4s'] -= 1; n['3d'] += 1
    else:
        n = {s: v for s, v in shells(z, z)}
        gone = z - e
        for s in ('4p', '4s', '3d', '3p', '3s', '2p', '2s', '1s'): x = min(gone, n.get(s, 0)); n[s] = n.get(s, 0) - x; gone -= x
    return [(s, n[s]) for s in full if n.get(s)]
def config(z, e): return ' '.join('%s%d' % x for x in shells(z, e))
def ion(vals, z, e, a=0, conf=True, **more):
    c('EO', 'Protons and Electrons', vals, lambda b: dict({'Protons': str(z), 'Electrons': str(e)}, **dict({'Neutrons': str(a - z)} if a else {}, **{'Configuration': config(z, e)} if conf else {})), **more)
assert config(26, 23) == '1s2 2s2 2p6 3s2 3p6 3d5' and config(24, 24) == '1s2 2s2 2p6 3s2 3p6 3d5 4s1' and config(35, 36).endswith('3d10 4s2 4p6')
ion('or symbol=Fe^3+; Mass number=56', 26, 23, 56, bad='or symbol=Fe^3+; Mass number=20', miss='Mass number=56')
ion('or symbol=Cr', 24, 24, bad='Atomic=24; or symbol=Cr')
ion('or symbol=Cu^+; Mass number=65', 29, 28, 65)
ion('or symbol=Cu^2+', 29, 27)
ion('Atomic=35; Mass number=81; Charge=-1', 35, 36, 81)
ion('or symbol=NH4^+; Mass number=18', 11, 10, 18, conf=False)
ion('or symbol=SO4^2-', 48, 50, conf=False, bad='or symbol=SO4^2-; Charge=2')
ion('or symbol=H^+; Mass number=1', 1, 0, 1, conf=False, bad='Atomic=1; Charge=2')
ion('Atomic=1; Charge=-1', 1, 2)
ion('Atomic=31; Mass number=69; Charge=3', 31, 28, 69)
ion('Atomic=22; Charge=2', 22, 20)
ion('or symbol=As', 33, 33, zero='Atomic=0')
ion('or symbol=Pb^2+; Mass number=208', 82, 80, 208, conf=False)
ion('or symbol=Se^2-', 34, 36)
ion('Atomic=21; Charge=1', 21, 20)
note('Ionisation Energies (first 5 to 12 of the element, kJ mol-1, NIST): the group is that of the element')
def energies(s, k, **more):
    c('EO', 'Ionisation Energies', '', lambda b: {'Electrons in outer shell': str(k), 'Group': str(k) if k < 3 else '%d (%d of 18)' % (k % 8, k + 10)}, table=[[x] for x in s.split()], **more)
energies('496 4562 6910 9543 13354 16613 20117 25496 28932 141362', 1, miss=[['496']], bad=[['496'], ['4562'], ['4000']])      # Na
energies('738 1451 7733 10543 13630', 2, zero=[['738'], ['0'], ['7733']])                       # Mg
energies('578 1817 2745 11577 14842 18379', 3, bad=[['578'], ['-1817'], ['2745']])              # Al
energies('787 1577 3232 4356 16091 19805', 4)                                                   # Si
energies('1012 1907 2914 4964 6274 21267 25431', 5)                                             # P
energies('1000 2252 3357 4556 7004 8496 27107 31719', 6)                                        # S
energies('1251 2298 3822 5159 6542 9362 11018 33604 38600', 7)                                  # Cl
energies('2081 3952 6122 9371 12177 15238 19999 23070 115380', 8)                               # Ne
energies('801 2427 3660 25026 32827', 3)                                                        # B: the 2nd is 3 times the 1st, the 4th 6.8 times the 3rd
energies('1314 3388 5301 7469 10990 13327 71330 84078', 6, bad=[['762'], ['1562'], ['2957'], ['5290'], ['7240']])      # O; Fe: no jump tells a group
note('Edexcel: the peaks of X2: each pair of isotopes, the chance of one times that of the other, twice if they differ')
def x2(iso, sf, **more):
    tot = sum(a for _, a in iso); p = {}
    for m, a in iso:
        for n, h in iso: p[m + n] = p.get(m + n, 0) + a / tot * h / tot
    return lambda b: {'Peak at m/z %g' % m: (100 * h, sf, '%') for m, h in p.items() if h}
c('E', 'Mass Spectrum of X2', '', x2([(35, 75.0), (37, 25.0)], 3), table=T('35,75.0;37,25.0'), miss=T('35,'), bad=T('35,75.0;37,35.0'), zero=T('35,0;37,0'))
c('E', 'Mass Spectrum of X2', '', x2([(79, 50.7), (81, 49.3)], 3), table=T('79,50.7;81,'), bad=T('79,50.7;79,49.3'))
c('E', 'Mass Spectrum of X2', 'Abundances=a ratio', x2([(35, 3), (37, 1)], 3), table=T('35,3;37,1'), miss=T('35,3;37,'))
c('E', 'Mass Spectrum of X2', '', x2([(24, 79.0), (25, 10.0), (26, 11.0)], 3), table=T('24,79.0;25,10.0;26,11.0'), bad=T('24,79.0;25,-10.0;26,31.0'))       # 24+26 and 25+25 are both 50
c('E', 'Mass Spectrum of X2', '', x2([(127, 100)], 3), table=T('127,100'))
c('E', 'Mass Spectrum of X2', '', x2([(16, 60.0), (18, 40.0)], 3), table=T('18,40.0;16,60.0'))           # typed the heavy one first
c('E', 'Mass Spectrum of X2', 'Abundances=a ratio', x2([(10, 1), (11, 4)], 3), table=T('10,1;11,4'))
note('Edexcel: Precise Mr of a formula, and back')
for f, vals in (('C3H6O2', ''), ('C2H5NO2', ''), ('C6H14N2O2', ''), ('CH4N2O', ''), ('C9H8O4', '')):
    n = {a: int(k or 1) for a, k in re.findall(r'([CHNO])(\d*)', f)}
    m = n.get('C', 0) * 12 + n.get('H', 0) * 1.0078 + n.get('N', 0) * 14.0031 + n.get('O', 0) * 15.9949
    c('E', 'Precise Mr', 'or a formula=%s; Precise Ar of H=1.0078' % f, lambda b: {'Precise Mr': (m, '.4')}, bad='or a formula=C2H5Cl; Precise Ar of H=1.0078' if f == 'C3H6O2' else None, miss='or a formula=%s; Precise Ar of C=' % f if f == 'C9H8O4' else None)
    # the closest formula of all with C, H, N and O: searched here, with the rule that H is 2C+2+N at most and H+N even
    near = sorted((abs(C * 12 + H * 1.0078 + N * 14.0031 + Q * 15.9949 - m), C, H, N, Q) for C in range(1, 30) for N in range(7) for Q in range(13) for H in range(2 * C + 3 + N) if (H + N) % 2 == 0)
    assert near[0][1:] == tuple(n.get(a, 0) for a in 'CHNO')
    c('E', 'Precise Mr', 'Precise Mr=%.4f; Precise Ar of H=1.0078' % m, lambda b: {'Molecular formula': f}, bad='Precise Mr=74; Precise Ar of H=1.0078' if f == 'C3H6O2' else None, zero='Precise Mr' if f == 'CH4N2O' else None)

# ==== Energetics =============================================================================================
kJ, JK = 'kJ mol-1', 'J K-1 mol-1'
note('Calorimetry: Q=mc x the rise; the enthalpy change is -Q/n')
c('E', 'Calorimetry Q=mcDT', 'Mass heated=100.0; Temperature at start=20.0; Temperature at end=45.5; Mass that reacted=0.575; Mr of it=C2H5OH', lambda b: {'Heat gained': (.1 * 4.18 * 25.5, 3, 'kJ'), 'Enthalpy change': (-.1 * 4.18 * 25.5 / (.575 / 46.0), 3, kJ)},
  zero='Mass heated', miss='Mass heated=100.0; Temperature at start=20.0')
c('E', 'Calorimetry Q=mcDT', 'or its volume=50.0; Temperature at start=21.4; Temperature at end=16.9; Moles that reacted=0.0200', lambda b: {'Heat gained': (-.05 * 4.18 * 4.5, 3, 'kJ'), 'Enthalpy change': (.05 * 4.18 * 4.5 / .02, 3, kJ)})
c('E', 'Calorimetry Q=mcDT', 'Mass heated=50.0; Change=-3.50; Mass that reacted=2.50; Mr of it=NH4NO3', lambda b: {'Enthalpy change': (.05 * 4.18 * 3.5 / (2.5 / 80.0), 3, kJ)})
c('E', 'Calorimetry Q=mcDT', 'Mass heated=150; Heat gained=12.0', lambda b: {'Change (a fall is -)': (12.0e3 / 150 / 4.18, 3, 'K')})
c('E', 'Calorimetry Q=mcDT', 'or its volume=60.0; Temperature at start=19.0; Temperature at end=25.5; or volume of solution=30.0; and its concentration=1.00; DH is for=water; Water from=1', lambda b: {'Enthalpy change': (-.06 * 4.18 * 6.5 / .03, 3, kJ)})
note('Hess round any cycle: along the arrow +, against it the sign turns (R: the first side, Along; P: Against)')
c('EO', 'Hess: Any Cycle', '', lambda b: {'DH of the reaction': (-393.5 + 283.0, '.1', kJ)}, table=T('R,1,-393.5;P,1,-283.0'), miss=T('R,1,;P,1,'), bad=T('R,1,-393.5;P,-1,-283.0'))
c('EO', 'Hess: Any Cycle', 'DH of the reaction=-74.8', lambda b: {'Its enthalpy change': (-393.5 - 2 * 285.8 + 74.8, '.1', kJ)}, table=T('R,1,-393.5;R,2,-285.8;P,1,'))
c('EO', 'Hess: Any Cycle', 'DH of the reaction=50', lambda b: {'Its enthalpy change': ((50 + 3 * 30) / 2, 3, kJ)}, table=T('R,2,;P,3,30'), bad=T('R,2,10;P,3,30'))
c('EO', 'Hess: Any Cycle', '', lambda b: {'DH of the reaction': (89 + 2 * 419 + 112 - 344 - 670 - 25 + 10 - 3 * 7 + 6, 3, kJ)}, table=T('R,1,89;R,2,419;R,1,112;R,1,-344;R,1,-670;R,1,-25;R,1,10;P,3,7;P,1,-6'))
c('EO', 'Hess: Any Cycle', '', lambda b: {'DH of the reaction': (0, 3, kJ)}, table=T('R,1,-120;P,1,-120'))
c('EO', 'Hess: Any Cycle', '', lambda b: {'DH of the reaction': (.5 * 436 - 1.5 * 242.0, '.0', kJ)}, table=T('R,0.5,436;P,1.5,242.0'), zero=T('R,0,436;P,1.5,242.0'))
note('Born-Haber, formation of the lattice only: DfH = the metal\'s + the non-metal\'s + the lattice')
LE = ('Lattice energy', 'Lattice enthalpy')
c('EO', 'Born-Haber Cycle', 'DH of formation=-411; Atomisation of metal=107; 1st ion=496; Metal ions=1; Atomisation non-metal=122; 1st electron=-349; Non-metal ions=1', lambda b: {LE: (-411 - 107 - 496 - 122 + 349, '.0', kJ)},
  miss='DH of formation=-411; Atomisation of metal=107', zero='Metal ions')
c('EO', 'Born-Haber Cycle', 'DH of formation=-641; Atomisation of metal=148; 1st ion=738; 2nd ion=1451; Metal ions=1; or bond diss=242; 1st electron=-349; Non-metal ions=2', lambda b: {LE: (-641 - 148 - 738 - 1451 - 242 + 2 * 349, '.0', kJ)})
c('EO', 'Born-Haber Cycle', 'DH of formation=-602; Atomisation of metal=148; 1st ion=738; 2nd ion=1451; Metal ions=1; Atomisation non-metal=249; 1st electron=-141; 2nd electron=798; Non-metal ions=1',
  lambda b: {LE: (-602 - 148 - 738 - 1451 - 249 + 141 - 798, '.0', kJ)})
c('EO', 'Born-Haber Cycle', ('DH of formation=-394; Atomisation of metal=89; 1st ion=419; Metal ions=1; Atomisation non-metal=112; Non-metal ions=1; Lattice energy=-670', 'DH of formation=-394; Atomisation of metal=89; 1st ion=419; Metal ions=1; Atomisation non-metal=112; Non-metal ions=1; Lattice enthalpy=-670'),
  lambda b: {'1st electron affinity': (-394 - 89 - 419 - 112 + 670, '.0', kJ)}, bad=('DH of formation=-394; Atomisation of metal=89; 1st ion=419; Metal ions=1; Atomisation non-metal=112; Non-metal ions=1; Lattice energy=670', 'DH of formation=-394; Atomisation of metal=89; 1st ion=419; Metal ions=1; Atomisation non-metal=112; Non-metal ions=1; Lattice enthalpy=670'))
c('EO', 'Born-Haber Cycle', 'DH of formation=-1676; Atomisation of metal=330; 1st ion=578; 2nd ion=1817; 3rd ion=2745; Metal ions=2; Atomisation non-metal=249; 1st electron=-141; 2nd electron=798; Non-metal ions=3',
  lambda b: {LE: (-1676 - 2 * (330 + 578 + 1817 + 2745) - 3 * (249 - 141 + 798), '.0', kJ)})
c('EO', 'Born-Haber Cycle', ('Atomisation of metal=107; 1st ion=496; Metal ions=1; Atomisation non-metal=79; 1st electron=-328; Non-metal ions=1; Lattice energy=-918', 'Atomisation of metal=107; 1st ion=496; Metal ions=1; Atomisation non-metal=79; 1st electron=-328; Non-metal ions=1; Lattice enthalpy=-918'),
  lambda b: {'DH of formation': (107 + 496 + 79 - 328 - 918, '.0', kJ)})
note('Enthalpy of Solution: the lattice comes apart (minus the lattice energy), then the ions are hydrated')
def soln(v, want, **more): c('EO', 'Enthalpy of Solution', tuple(v.replace('LATT', x) for x in LE), want, **more)
soln('LATT=-787; Hydration, +=-406; + ions=1; Hydration, -=-363; - ions=1', lambda b: {'DH of solution': (787 - 406 - 363, '.0', kJ)}, zero='+ ions', miss='+ ions=1; - ions=1')
soln('LATT=-2258; Hydration, +=-1650; + ions=1; Hydration, -=-364; - ions=2', lambda b: {'DH of solution': (2258 - 1650 - 2 * 364, '.0', kJ)}, bad='Hydration, +=1650; + ions=1; Hydration, -=-364; - ions=2')
soln('DH of solution=-155; Hydration, +=-1920; + ions=1; Hydration, -=-364; - ions=2', lambda b: {LE: (-1920 - 728 + 155, '.0', kJ)})
soln('DH of solution=17; LATT=-701; Hydration, +=-322; + ions=1; - ions=1', lambda b: {'Hydration, - ion': (17 - 701 + 322, '.0', kJ)}, bad='DH of solution=-1700; + ions=1; - ions=1; Hydration, +=-322; Hydration, -=-335')
soln('DH of solution=-2.0; LATT=-2150; Hydration, -=-1004; - ions=1; + ions=2', lambda b: {'Hydration, + ion': ((-2.0 - 2150 + 1004) / 2, '.0', kJ)})
note('Entropy, Gibbs')
SYS = ('DSsystem', 'DS')
c('E', 'Entropy Change', '', lambda b: {'DSsystem': (2 * 192.8 - 191.6 - 3 * 130.6, '.1', JK)}, table=T('R,1,191.6;R,3,130.6;P,2,192.8'), miss=T('R,1,191.6;R,3,;P,2,'), bad=T('R,1,-191.6;P,2,192.8'))
c('E', 'Entropy Change', '', lambda b: {'DSsystem': (39.7 + 213.6 - 92.9, '.1', JK)}, table=T('R,1,92.9;P,1,39.7;P,1,213.6'))
c('E', 'Entropy Change', 'DSsystem=-88.8', lambda b: {'Entropy S': ((-88.8 + 2 * 130.6 + 205.0) / 2, '.1', JK)}, table=T('R,2,130.6;R,1,205.0;P,2,'))
c('E', 'Entropy Change', '', lambda b: {'DSsystem': (26.9 - 32.7 - .5 * 205.0, '.1', JK)}, table=T('R,1,32.7;R,0.5,205.0;P,1,26.9'))
c('E', 'Entropy Change', 'DSsystem=24.8', lambda b: {'Entropy S': (2 * 186.8 - 24.8 - 130.6, '.1', JK)}, table=T('R,1,130.6;R,1,;P,2,186.8'), bad='DSsystem=900')
GS = ('Entropy DSsystem', 'Entropy change DS'); GG = ('Gibbs change DG', 'Free energy DG')
def gibbs(v, want, **more): c('EO', 'Gibbs Free Energy', tuple(v.replace('SS', a).replace('GG', g) for a, g in zip(GS, GG)), want, **{k: tuple(m.replace('SS', a).replace('GG', g) for a, g in zip(GS, GG)) if k in ('miss', 'bad', 'unit') else m for k, m in more.items()})
gibbs('Enthalpy=178; SS=161; Temperature=298', lambda b: {GG: (178 - 298 * .161, 3, kJ)}, work=['is positive: not feasible'], zero='Temperature', miss='Enthalpy=178; SS=161', unit='Enthalpy=178000 J mol-1; SS=0.161 kJ K-1 mol-1; Temperature=25 \xb0C')
gibbs('Find=T; Enthalpy=178; SS=161', lambda b: {'Temperature': (178 / .161, 3, 'K')}, work=['Feasible above'], bad='Find=T; Enthalpy=-100; SS=50', miss='Find=T; Enthalpy=178')
gibbs('Find=T; Enthalpy=-92.2; SS=-198.8', lambda b: {'Temperature': (92.2 / .1988, 3, 'K')}, work=['Feasible below'], bad='Find=T; Enthalpy=100; SS=-50')
gibbs('GG=-33.0; SS=-199; Temperature=298', lambda b: {'Enthalpy change DH': (-33.0 - 298 * .199, 3, kJ)})
gibbs('GG=-818; Enthalpy=-890; Temperature=298', lambda b: {GS: ((-890 + 818) / 298 * 1000, 3, JK)}, work=['is negative: feasible'])
gibbs('Enthalpy=100; SS=200; Temperature=500', lambda b: {GG: (0, 3, kJ)}, work=['becomes feasible'])
gibbs('Enthalpy=-55.8; SS=0; Temperature=310', lambda b: {GG: (-55.8, 3, kJ)}, bad='Find=T; Enthalpy=-55.8; SS=0')
c('EO', 'Gibbs from a Table', 'Temperature=298', lambda b: {'DG': (-2 * 45.9 + .298 * 197.8, '.1', kJ), 'DH': (-91.8, '.1', kJ), SYS: (2 * 192.8 - 191.6 - 3 * 130.6, '.1', JK)}, table=T('R,1,0.0,191.6;R,3,0.0,130.6;P,2,-45.9,192.8'), miss=T('R,1,0.0,;P,2,-45.9,192.8'), zero='Temperature=0')
c('EO', 'Gibbs from a Table', 'Temperature=1200', lambda b: {'DG': (-635.1 - 393.5 + 1206.9 - 1.2 * (39.7 + 213.6 - 92.9), '.1', kJ)}, table=T('R,1,-1206.9,92.9;P,1,-635.1,39.7;P,1,-393.5,213.6'), work=['is negative: feasible'])
c('EO', 'Gibbs from a Table', 'or DH=-484; Temperature=500', lambda b: {'DG': (-484 + .5 * 88.8, '.0', kJ), SYS: (2 * 188.7 - 2 * 130.6 - 205.0, '.1', JK)}, table=T('R,2,,130.6;R,1,,205.0;P,2,,188.7'))
c('EO', 'Gibbs from a Table', 'Temperature=800', lambda b: {'DG': (-110.5 + 241.8 - .8 * (197.6 + 130.6 - 188.7 - 5.7), '.1', kJ)}, table=T('R,1,0.0,5.7;R,1,-241.8,188.7;P,1,-110.5,197.6;P,1,0.0,130.6'), work=['is positive: not feasible'])
c('EO', 'Gibbs from a Table', '', lambda b: {'DH': (-277.6 - 52.4 + 241.8, '.1', kJ), SYS: (160.7 - 219.3 - 188.7, '.1', JK)}, table=T('R,1,52.4,219.3;R,1,-241.8,188.7;P,1,-277.6,160.7'))
note('Edexcel: Total Entropy: DSsurroundings=-DH/T in J; DStotal=DSsystem+DSsurroundings')
c('E', 'Total Entropy', 'DSsystem=161; Enthalpy=178; Temperature=298', lambda b: {'DSsurroundings': (-178e3 / 298, 3, JK), 'DStotal': (161 - 178e3 / 298, 3, JK)}, work=['negative: not feasible'], zero='Temperature', miss='Enthalpy=178', unit='DSsystem=0.161 kJ K-1 mol-1; Enthalpy=178000 J mol-1; Temperature=25 \xb0C')
c('E', 'Total Entropy', 'DSsystem=161; Enthalpy=178', lambda b: {'T where DStotal is 0': (178e3 / 161, 3, 'K')}, work=['Feasible above'], bad='DSsystem=-161; Enthalpy=178')
c('E', 'Total Entropy', 'DSsystem=-198.8; Enthalpy=-92.20', lambda b: {'T where DStotal is 0': (92200 / 198.8, 4, 'K')}, work=['Feasible below'], bad='DSsystem=50; Enthalpy=-92.2')
c('E', 'Total Entropy', 'DStotal=110; DSsystem=-199; Temperature=298', lambda b: {'Enthalpy change DH': (-298 * 309 / 1000, 3, kJ), 'DSsurroundings': (309, 3, JK)}, work=['positive: feasible'])
c('E', 'Total Entropy', 'DSsurroundings=250; Enthalpy=-125', lambda b: {'Temperature': (125e3 / 250, 3, 'K')}, bad='DSsurroundings=250; Enthalpy=125')
c('E', 'Total Entropy', 'DStotal=-436; DSsurroundings=-597', lambda b: {'DSsystem': (161, 3, JK)})
c('E', 'Total Entropy', 'DSsystem=200; Enthalpy=100; Temperature=500', lambda b: {'DStotal': (0, 3, JK), 'DSsurroundings': (-200, 3, JK)}, work=['0: just feasible'])
note('Edexcel: DG=-RT ln K, R=8.31')
c('E', 'DG and K', 'Gibbs change DG=-32.9; Temperature=298', lambda b: {'ln K': (32900 / 8.31 / 298, 3), 'Equilibrium constant K': (exp(32900 / 8.31 / 298), 3)}, work=['products are favoured'], zero='Temperature', miss='Temperature=298', unit='Gibbs change DG=-32900 J mol-1; Temperature=25 \xb0C')
c('E', 'DG and K', 'Equilibrium constant K=1.80e-5; Temperature=298', lambda b: {'Gibbs change DG': (-8.31 * 298 * ln(1.80e-5) / 1000, 3, kJ), 'ln K': (ln(1.80e-5), 3)}, work=['reactants are favoured'], zero='Equilibrium constant K')
c('E', 'DG and K', 'Equilibrium constant K=1; Temperature=350', lambda b: {'Gibbs change DG': (0, 3, kJ)}, work=['K is 1'])
c('E', 'DG and K', 'Gibbs change DG=-10.0; Equilibrium constant K=11.0', lambda b: {'Temperature': (10000 / 8.31 / ln(11), 3, 'K')}, bad='Gibbs change DG=10.0; Equilibrium constant K=11.0')
c('E', 'DG and K', 'ln K=4.50; Temperature=500', lambda b: {'Gibbs change DG': (-8.31 * 500 * 4.5 / 1000, 3, kJ), 'Equilibrium constant K': (exp(4.5), 3)})
c('E', 'DG and K', 'Gibbs change DG=0; Temperature=298', lambda b: {'Equilibrium constant K': (1, 3)})
note('Edexcel: DG against T: the gradient is -DSsystem, the intercept DH')
GL = 'T at point 1=%s; DG at point 1=%s; T at point 2=%s; DG at point 2=%s'
c('E', 'DG Against T Graph', GL % (300, '129.7', 700, '65.3'), lambda b: {'DSsystem (-gradient)': (161, 3, JK), 'DH (the intercept)': (129.7 + 300 * .161, 3, kJ)}, miss='T at point 1=300; DG at point 1=129.7', bad=GL % (300, '129.7', 300, '65.3'))
c('E', 'DG Against T Graph', GL % (300, '-33.0', 500, '6.80'), lambda b: {'DSsystem (-gradient)': (-199, 3, JK), 'DH (the intercept)': (-33.0 - 300 * .199, 3, kJ)})
c('E', 'DG Against T Graph', 'DSsystem (-gradient)=161; DH (the intercept)=178; T at point 1=400', lambda b: {'DG at point 1': (178 - 400 * .161, 3, kJ)})
c('E', 'DG Against T Graph', GL % (400, '12.0', 600, '12.0'), lambda b: {'DSsystem (-gradient)': (0, 3, JK), 'DH (the intercept)': (12.0, 3, kJ)})
c('E', 'DG Against T Graph', GL % ('0 \xb0C', '40.0', '100 \xb0C', '30.0'), lambda b: {'DSsystem (-gradient)': (100, 3, JK), 'DH (the intercept)': (40.0 + 27.3, 3, kJ)})
note('Temperature-time graph: a line through the points before, one through the cooling after, both taken to the mixing')
def tt(rows, m, want, **more): c('EO', 'Temp.-Time Graph', 'Time of mixing=%s' % m, want, table=T(rows), **more)
def ends(before, after, m):             # what the two lines are at m
    a, b = fit(*zip(*before)); p, q = fit(*zip(*after)); return a * m + b, p * m + q
TB, TA, TD = 'Temp. before, by its line', 'Temp. after, by its line', 'DT at the mixing'
def tw(before, after, m, dp='.1'):
    x, y = ends(before, after, m); return lambda b: {TD: (y - x, 3 if abs(y - x) < 10 else dp, '\xb0C'), TB: (x, dp, '\xb0C'), TA: (y, dp, '\xb0C')}
tt('0,20.0;1,20.0;2,20.0;4,28.0;5,27.5;6,27.0;7,26.5', '3', tw([(0, 20), (1, 20), (2, 20)], [(4, 28), (5, 27.5), (6, 27), (7, 26.5)], 3), miss=T('0,20.0;4,28.0;5,27.5;6,27.0'), bad=T('0,20.0;2,20.0;1,20.0;4,28.0;5,27.5'))
tt('0,18.2;1,18.4;2,18.6;4,24.0;5,30.1;6,29.8;7,29.5;8,29.2', '3', tw([(0, 18.2), (1, 18.4), (2, 18.6)], [(5, 30.1), (6, 29.8), (7, 29.5), (8, 29.2)], 3))             # still rising at 4
tt('0,21.0;60,21.0;120,21.0;210,14.0;240,14.4;270,14.8;300,15.2', '180', tw([(0, 21), (60, 21), (120, 21)], [(210, 14), (240, 14.4), (270, 14.8), (300, 15.2)], 180))      # it cools
tt('0.5,19.5;1,19.6;1.5,19.5;2,19.6;3,33.1;3.5,32.8;4,32.4;4.5,32.1;5,31.7', '2.5', tw([(.5, 19.5), (1, 19.6), (1.5, 19.5), (2, 19.6)], [(3, 33.1), (3.5, 32.8), (4, 32.4), (4.5, 32.1), (5, 31.7)], 2.5))
tt('0,22.0;1,22.0;2,22.0;3,22.0;4,;5,40.0;6,39.0;7,38.0;8,37.0', '4', tw([(0, 22), (1, 22), (2, 22), (3, 22)], [(5, 40), (6, 39), (7, 38), (8, 37)], 4), bad=T('0,22.0;1,22.0;5,30.0;6,34.0;7,38.0'))      # no temperature at the mixing itself

# ==== Kinetics ===============================================================================================
note('Rate from a Graph: the size of the gradient, in the unit of what is plotted')
RG = 'What is plotted=%s; Time at point 1=%s; Value at point 1=%s; Time at point 2=%s; Value at point 2=%s'
c('EO', 'Rate from a Graph', RG % ('a conc', '10.0', '0.800', '50.0', '0.600'), lambda b: {'Rate': (.2 / 40, 3, 'mol dm-3 s-1'), 'Gradient of tangent': (-.2 / 40, 3, 'mol dm-3 s-1')}, bad=RG % ('a conc', '10.0', '0.800', '10.0', '0.600'), miss='Time at point 1=10.0; Value at point 1=0.800')
c('EO', 'Rate from a Graph', RG % ('a volume', '0', '0', '80.0', '56.0'), lambda b: {'Rate': (.7, 3, 'cm3 s-1')})
c('EO', 'Rate from a Graph', RG % ('a mass', '0', '152.40', '120', '151.20'), lambda b: {'Rate': (.01, 3, 'g s-1')})
c('EO', 'Rate from a Graph', RG % ('something', '20.0', '1.50', '60.0', '0.300'), lambda b: {'Rate': (.03, 3, 's-1')})
c('EO', 'Rate from a Graph', RG % ('a volume', '1.00 min', '12.0', '3.00 min', '60.0'), lambda b: {'Rate': (48 / 120, 3, 'cm3 s-1')})
c('EO', 'Rate from a Graph', RG % ('a conc', '30.0', '0.250', '90.0', '0.250'), lambda b: {'Rate': (0, 3, 'mol dm-3 s-1')})
note('Conc.-Time Graph: order 0 a straight line, 1 equal half-lives, k=ln 2/half-life, 2 a straight line of 1/c')
def ct(rows, vals, want, **more): c('EO', 'Conc.-Time Graph', vals, want, table=T(rows), **more)
CU = {0: 'mol dm-3 ', 1: '', 2: 'dm3 mol-1 '}
ct('0,1.00;50,0.500;100,0.250;150,0.125', '', lambda b: {'Order': '1', 'Half-life': (50, 3, 's'), 'Rate constant k': (ln(2) / 50, 3, 's-1')}, miss=T('0,1.00;50,0.500'), bad=T('0,0.100;50,0.500;100,0.900'))
ct('0,0.900;10,0.700;20,0.500;30,0.300;40,0.100', '', lambda b: {'Order': '0', 'Rate constant k': (.02, 3, 'mol dm-3 s-1')}, bad=T('0,0.900;20,0.700;10,0.500'))
ct('0,1.000;10,0.500;30,0.250;70,0.125', '', lambda b: {'Order': '2', 'Rate constant k': (.1, 3, 'dm3 mol-1 s-1')})
ct('0,0.800;2,0.566;4,0.400;6,0.283;8,0.200', 'Times=min', lambda b: {'Order': '1', 'Half-life': (4, 3, 'min'), 'Rate constant k': (ln(2) / 4, 3, 'min-1')}, bad=T('0,0.800;2,-0.566;4,0.400'))
ct('0,0;30,30.0;60,45.0;90,52.5;120,56.25', 'The values=volumes; Value at the end=60.0', lambda b: {'Order': '1', 'Half-life': (30, 3, 's'), 'Rate constant k': (ln(2) / 30, 3, 's-1')}, bad='The values=volumes; Value at the end=50.0', miss='The values=volumes')
ct('0,25.0;1,20.0;2,15.0;3,10.0', 'Times=h; The values=masses', lambda b: {'Order': '0', 'Rate': (5, 3, 'g h-1')}, bad=T('0,250.0;1,240.0;2,230.0;3,220.0'))       # (a fall of 12 % shows no order)
EX = [(0, .05), (5, .0452), (10, .0409), (15, .037), (20, .0335), (25, .0303)]                # 0.05e^-0.02t, no half-life reached: the line of ln c
KX = -fit([t for t, _ in EX], [ln(x) for _, x in EX])[0]
ct(';'.join('%g,%.4f' % x for x in EX), '', lambda b: {'Order': '1', 'Half-life': (ln(2) / KX, 3, 's'), 'Rate constant k': (KX, 3, 's-1')}, bad=T('0,0.0500;5,0.0490;10,0.0480'))
note('Rate-Conc. Graph: rate=k, k[A] or k[A]2')
def rc(rows, vals, want, **more): c('EO', 'Rate-Conc. Graph', vals, want, table=T(rows), **more)
rc('0.100,2.40e-3;0.200,4.80e-3;0.400,9.60e-3', '', lambda b: {'Order': '1', 'Rate constant k': (.024, 3, 's-1')}, miss=T('0.100,2.40e-3;0.200,4.80e-3'), bad=T('0.100,-2.40e-3;0.200,4.80e-3;0.400,9.60e-3'))
rc('0.100,3.00e-4;0.200,1.20e-3;0.300,2.70e-3;0.400,4.80e-3', '', lambda b: {'Order': '2', 'Rate constant k': (.03, 3, 'dm3 mol-1 s-1')}, zero=T('0.100,0;0.200,0;0.300,0'))
rc('0.100,5.50e-5;0.250,5.50e-5;0.500,5.50e-5', '', lambda b: {'Order': '0', 'Rate constant k': (5.5e-5, 3, 'mol dm-3 s-1')})
rc('0,0;0.0500,0.0125;0.150,0.0375;0.200,0.0500', 'Rates=mol dm-3 min-1', lambda b: {'Order': '1', 'Rate constant k': (.25, 3, 'min-1')})
rc('1.00,0.0100;2.00,0.0400;3.00,0.0900', 'Rates=something', lambda b: {'Order': '2'}, bad=T('1.00,0.0100;2.00,0.0800;3.00,0.270'))          # (order 3 is none of the three)
rc('0.0200,1.60e-6;0.0600,1.44e-5;0.0800,2.56e-5', 'Rates=mol dm-3 min-1', lambda b: {'Order': '2', 'Rate constant k': (4e-3, 3, 'dm3 mol-1 min-1')}, bad=T('0.100,1.00e-3;0.102,1.02e-3;0.104,1.04e-3'))
note('Half-Life and k')
c('EO', 'Half-Life and k', 'Half-life=120', lambda b: {'Rate constant k': (ln(2) / 120, 3, 's-1')}, zero='Half-life', miss='', unit='Half-life=2.00 min')
c('EO', 'Half-Life and k', 'Rate constant k=4.80e-4', lambda b: {'Half-life': (ln(2) / 4.8e-4, 3, 's')}, zero='Rate constant k')
c('EO', 'Half-Life and k', 'Half-life=25.0; Time=100; At the start=0.800', lambda b: {'Left': (.05, 3), 'Number of half-lives': (4, 3)}, bad='Half-life=25.0; Time=-100; At the start=0.800')
c('EO', 'Half-Life and k', 'At the start=0.640; Left=0.0800; Time=45.0 min', lambda b: {'Half-life': (45 * 60 / 3, 3, 's'), 'Rate constant k': (ln(2) / 900, 3, 's-1')}, bad='At the start=0.0800; Left=0.640; Time=45.0 min')
c('EO', 'Half-Life and k', 'Rate constant k=0.0150; At the start=2.00; Left=0.300', lambda b: {'Time': (ln(2 / .3) / .015, 3, 's')})
c('EO', 'Half-Life and k', 'Half-life=25.0; Time=0; At the start=0.800', lambda b: {'Left': (.8, 3)})
c('EO', 'Half-Life and k', 'Number of half-lives=2.50; Left=10.0', lambda b: {'At the start': (10 * 2 ** 2.5, 3)})
note('Arrhenius: k=A e^(-Ea/RT); R is 8.31 (Edexcel), 8.314 (OCR). Four figures, so that R shows')
AN = ('Constant A', 'Pre-exp. A')
def arr(v, want, **more): c('EO', 'Arrhenius Equation', tuple(v.replace('AA', a) for a in AN), want, **{k: tuple(m.replace('AA', a) for a in AN) if k in ('miss', 'bad', 'unit') else m for k, m in more.items()})
arr('AA=1.200e10 s-1; Activation energy=55.00; Temperature=298.0', lambda b: {'Rate constant k': (1.2e10 * exp(-55000 / b.R / 298), 4, 's-1')}, zero='Temperature', miss='AA=1.200e10 s-1; Temperature=298.0', unit='AA=1.200e10 s-1; Activation energy=55000 J mol-1; Temperature=25.0 \xb0C')
arr('Rate constant k=2.500e-3 dm3 mol-1 s-1; Activation energy=84.20; Temperature=350.0', lambda b: {AN: (2.5e-3 * exp(84200 / b.R / 350), 4, 'dm3 mol-1 s-1')}, zero='Rate constant k')
arr('Rate constant k=4.200e-4 s-1; AA=3.500e13 s-1; Temperature=320.0', lambda b: {'Activation energy': (b.R * 320 * ln(3.5e13 / 4.2e-4) / 1000, 4, kJ)}, bad='Rate constant k=4.200e14 s-1; AA=3.500e13 s-1; Temperature=320.0')
arr('Rate constant k=1.000e-2 s-1; AA=8.000e11 s-1; Activation energy=92.50', lambda b: {'Temperature': (92500 / b.R / ln(8e11 / 1e-2), 4, 'K')})
arr('or ln k=-6.250; or ln A=24.80; Temperature=310.0', lambda b: {'Activation energy': (b.R * 310 * 31.05 / 1000, 4, kJ)})
arr('Rate constant k=1.50e-2 dm6 mol-2 s-1; Activation energy=50.0; Temperature=300', lambda b: {AN: (1.5e-2 * exp(50000 / b.R / 300), 3, 'dm6 mol-2 s-1')})
c('O', 'Arrhenius: Two k', 'k at temperature 1=1.550e-5; Temperature 1=303.0; k at temperature 2=1.700e-4; Temperature 2=333.0', lambda b: {'Activation energy Ea': (b.R * ln(1.7e-4 / 1.55e-5) / (1 / 303 - 1 / 333) / 1000, 4, kJ)}, zero='k at temperature 1', miss='k at temperature 1=1.550e-5', bad='k at temperature 1=1.550e-5; Temperature 1=303.0; k at temperature 2=1.700e-4; Temperature 2=303.0')
c('O', 'Arrhenius: Two k', 'k at temperature 1=2.000e-3; Temperature 1=298.0; Temperature 2=308.0; Activation energy Ea=52.00', lambda b: {'k at temperature 2': (2e-3 * exp(-52000 / b.R * (1 / 308 - 1 / 298)), 4)})
c('O', 'Arrhenius: Two k', 'k at temperature 1=2.000e-3; Temperature 1=298.0; k at temperature 2=1.000e-2; Activation energy Ea=75.00', lambda b: {'Temperature 2': (1 / (1 / 298 - b.R * ln(5) / 75000), 4, 'K')})
c('O', 'Arrhenius: Two k', 'k at temperature 1=0.0120; Temperature 1=25 \xb0C; k at temperature 2=0.0960; Temperature 2=55 \xb0C', lambda b: {'Activation energy Ea': (b.R * ln(8) / (1 / 298 - 1 / 328) / 1000, 3, kJ)})
c('O', 'Arrhenius: Two k', 'k at temperature 2=5.000; Temperature 2=400.0; Temperature 1=350.0; Activation energy Ea=80.00', lambda b: {'k at temperature 1': (5 * exp(-80000 / b.R * (1 / 350 - 1 / 400)), 4)}, bad='k at temperature 1=0.0960; Temperature 1=298; k at temperature 2=0.0120; Temperature 2=328')
note('ln k against 1/T: the gradient is -Ea/R, the intercept ln A')
c('EO', 'ln k Graph: Gradient', 'Gradient (- sign)=-6542; Intercept=22.50', lambda b: {'Activation energy Ea': (6542 * b.R / 1000, 4, kJ), AN: (exp(22.5), 4, 's-1')}, bad='Gradient (- sign)=6542', miss='Intercept=')
TWO = 'The graph is=Use; 1/T at point 1=%s; ln k at point 1=%s; 1/T at point 2=%s; ln k at point 2=%s'
c('EO', 'ln k Graph: Gradient', TWO % ('3.000e-3', '-2.500', '3.400e-3', '-6.100'), lambda b: {'Activation energy Ea': (9000 * b.R / 1000, 4, kJ), 'Intercept (ln A)': (-2.5 + 27, 4)}, bad=TWO % ('3.000e-3', '-2.500', '3.000e-3', '-6.100'))
c('EO', 'ln k Graph: Gradient', 'Activation energy Ea=120.0', lambda b: {'Gradient (- sign)': (-120000 / b.R, 4, 'K')})
c('EO', 'ln k Graph: Gradient', 'Gradient (- sign)=-1.080e4', lambda b: {'Activation energy Ea': (10800 * b.R / 1000, 4, kJ)})
c('EO', 'ln k Graph: Gradient', TWO % ('2.80e-3', '-3.10', '3.20e-3', '-5.90'), lambda b: {'Activation energy Ea': (7000 * b.R / 1000, 3, kJ), 'Intercept (ln A)': (-3.1 + 19.6, 3)}, bad=TWO % ('2.80e-3', '-5.90', '3.20e-3', '-3.10'))
def lnk(rows, vals, y, cel=0, **more):
    p = [tuple(map(float, r)) for r in T(rows)]
    m, q = fit([1 / (t + 273 * cel) for t, _ in p], [y(k) for _, k in p])
    a = y is ln or y(1) == 1
    c('EO', 'ln k Graph: Data', vals, lambda b: {'Activation energy Ea': (-m * b.R / 1000, 3, kJ), 'Gradient': (m, 3, 'K')} | ({AN: (exp(q), 2, '(as k)')} if a else {}), table=T(rows), **more)
lnk('300,1.00e-3;310,2.10e-3;320,4.20e-3;330,8.00e-3', '', ln, miss=T('300,1.00e-3'), bad=T('300,8.00e-3;310,4.00e-3;320,2.00e-3'))
lnk('25,1.50e-4;35,4.20e-4;45,1.10e-3;55,2.80e-3', 'Second column=rate; Temperatures=\xb0C', lambda k: ln(k) if k != 1 else 0, 1, zero=T('25,0;35,4.20e-4'))
lnk('20,185;30,96;40,52;50,29', 'Second column=time; Temperatures=\xb0C', lambda k: -ln(k), 1, bad='Second column=rate; Temperatures=\xb0C')
lnk('500,-9.20;550,-6.90;600,-5.00;650,-3.40', 'Second column=ln k', lambda k: k)
lnk('290,240;300,121;310,64.0', 'Second column=time', lambda k: -ln(k), bad=T('290,64.0;300,121;310,240'))
note('Rate Equation and Orders: the unit of k has its positive power first')
c('EO', 'Rate Equation', 'Rate=3.60e-3; Concentration of A=0.200; Order for B=2; Concentration of B=0.300', lambda b: {'Rate constant k': (3.6e-3 / .2 / .09, 3, 'dm6 mol-2 s-1')}, zero='Rate', miss='Rate=3.60e-3')
c('EO', 'Rate Equation', 'Rate=4.50e-4; Concentration of A=0.150', lambda b: {'Rate constant k': (3e-3, 3, 's-1')})
c('EO', 'Rate Equation', 'Rate=6.00e-5; Concentration of A=0.0200; Order for A=2', lambda b: {'Rate constant k': (.15, 3, 'dm3 mol-1 s-1')})
c('EO', 'Rate Equation', 'Rate=5.00e-6; Concentration of A=0.0200; Order for A=0', lambda b: {'Rate constant k': (5e-6, 3, 'mol dm-3 s-1')})
c('EO', 'Rate Equation', 'Rate=8.00e-3; Concentration of A=0.100; Order for A=2; Concentration of B=0.200; Order for B=1; Concentration of C=0.500; Order for C=1', lambda b: {'Rate constant k': (8, 3, 'dm9 mol-3 s-1')})
c('EO', 'Orders from Rates', '', lambda b: {'Order for A': '1', 'Order for B': '1', 'Rate constant k': (2e-3 / .1 / .1, 3, 'dm3 mol-1 s-1')}, table=T('0.100,0.100,,2.00e-3;0.200,0.100,,4.00e-3;0.100,0.300,,6.00e-3'))
c('EO', 'Orders from Rates', '', lambda b: {'Order for A': '2', 'Order for B': '0', 'Rate constant k': (.3, 3, 'dm3 mol-1 s-1')}, table=T('0.100,0.100,,3.00e-3;0.200,0.100,,1.20e-2;0.100,0.300,,3.00e-3'))

# ==== Equilibria =============================================================================================
note('Kc and Kp: the unit has its positive power first; a solid counts with Number 0')
c('EO', 'Kc', 'Volume=2.00', lambda b: {'Kc': (.4 ** 2 / (.1 * .3 ** 3) * 4, 3, 'dm6 mol-2')}, table=T('1,,0.100;3,,0.300;2,,0.400;,,;,,'), work=['[C]2'], zero='Volume', miss='')
c('EO', 'Kc', 'Volume=0.500', lambda b: {'Kc': (.3 / (.2 * .2) * .5, 3, 'dm3 mol-1'), 'C at equilibrium': (.3, 3, 'mol'), 'B at equilibrium': (.2, 3, 'mol')}, table=T('1,0.500,0.200;1,0.500,;1,0,;,,;,,'))
c('EO', 'Kc', 'The table is in=mol dm-3', lambda b: {'Kc': (.05 ** 2 / .4, 3, 'mol dm-3')}, table=T('1,,0.400;,,;1,,0.0500;1,,0.0500;,,'))
c('EO', 'Kc', 'The table is in=mol dm-3', lambda b: {'Kc': (.25, 3, 'mol dm-3')}, table=T('0,,;,,;1,,0.250;,,;,,'), bad=T('0,,;,,;0,,;,,;,,'))      # a solid gives one ion or gas: Kc=[C]
c('EO', 'Kc', 'The table is in=mol dm-3', lambda b: {'Kc': (1 / (.2 * .1 ** 2), 3, 'dm9 mol-3')}, table=T('1,,0.200;2,,0.100;0,,;,,;,,'))                   # the product is a solid
KP = 'The table is in=partial; Pressures are in=%s'
c('EO', 'Kp', KP % 'atm', lambda b: {'Kp': (.8 ** 2 / (.5 ** 2 * .4), 3, 'atm-1')}, table=T('2,,0.500;1,,0.400;2,,0.800;,,;,,'), work=['p(C)'], zero=T('2,,0;1,,0.400;2,,0.800;,,;,,'))
c('EO', 'Kp', 'Pressures are in=atm; Total pressure=20.0', lambda b: {'Kp': ((.2 * 20) ** 2 / ((.2 * 20) * (.6 * 20) ** 3), 3, 'atm-2'), 'Partial pressure of B': (12, 3, 'atm')}, table=T('1,,0.200;3,,0.600;2,,0.200;,,;,,'), zero='Pressures are in=atm; Total pressure=0')
c('EO', 'Kp', KP % 'kPa', lambda b: {'Kp': (21.5, 3, 'kPa')}, table=T('0,,;,,;0,,;1,,21.5;,,'))              # a carbonate: Kp=p(gas)
c('EO', 'Kp', KP % 'atm', lambda b: {'Kp': (3.2 ** 2 / 1.6, 2, 'atm')}, table=T('1,,1.60;0,,;2,,3.20;,,;,,'))   # C(s)+CO2 = 2CO
c('EO', 'Kp', KP % 'kPa' + '; Kp=0.0250', lambda b: {'Partial pressure of C': (sqrt(.025 * 40 * 90), 3, 'kPa')}, table=T('1,,40.0;1,,90.0;2,,;,,;,,'))
c('EO', 'Kp', KP % 'atm', lambda b: {'Kp': (1 / .125, 3, 'atm-1')}, table=T('1,,0.125;0,,;0,,;,,;,,'))
KA = 'K given=%s; Its unit=%s; to the power=%s; The new equation=%s; with its numbers=%s'
c('EO', 'K of Another Equation', KA % ('6.40e-3', 'atm', '-2', 'reversed', '1'), lambda b: {'New K': (1 / 6.4e-3, 3, 'atm2')}, zero='K given', miss='Its unit=atm')
c('EO', 'K of Another Equation', KA % ('0.0400', 'atm', '2', 'the same', '0.5'), lambda b: {'New K': (.2, 3, 'atm')})
c('EO', 'K of Another Equation', KA % ('3.00', 'mol dm-3', '-1', 'the same', '2'), lambda b: {'New K': (9, 3, 'dm6 mol-2')})
c('EO', 'K of Another Equation', KA % ('50.0', 'mol dm-3', '1', 'reversed', '1'), lambda b: {'New K': (.02, 3, 'dm3 mol-1')})
c('EO', 'K of Another Equation', 'K given=54.0; The new equation=reversed; with its numbers=0.5', lambda b: {'New K': (54 ** -.5, 3)}, zero='with its numbers')
c('EO', 'K of Another Equation', KA % ('2.50', 'kPa', '1', 'reversed', '3'), lambda b: {'New K': (2.5 ** -3, 3, 'kPa-3')})

# ==== Redox ==================================================================================================
note('Cell potential')
CE = ('Standard Emf', 'Cell Potential'); CR = ('E of right electrode', 'E of + electrode'); CL = ('E of left electrode', 'E of - electrode'); CN = ('Standard emf', 'Standard cell potential')
def cell(v, want, **more):
    p = lambda s: tuple(s.replace('RR', r).replace('LL', l).replace('CC', n) for r, l, n in zip(CR, CL, CN))
    c('EO', CE, p(v), want, **{k: p(m) if isinstance(m, str) else m for k, m in more.items()})
cell('RR=0.34; LL=-0.76', lambda b: {CN: (1.10, '.2', 'V')}, work=['feasible this way round'], miss='RR=0.34', unit='RR=340 mV; LL=-760 mV')
cell('RR=-0.76; LL=0.80', lambda b: {CN: (-1.56, '.2', 'V')}, work=['not feasible'])
cell('CC=0.46; RR=0.80', lambda b: {CL: (.34, '.2', 'V')}, bad='CC=0.46')
cell('CC=1.51; LL=-0.74', lambda b: {CR: (.77, '.2', 'V')})
cell('RR=0.77; LL=0.77', lambda b: {CN: (0, '.2', 'V')}, work=['not feasible'])
def half(rows, e, ox, rd, **more): c('EO', 'Cell from Half-Cells', '', lambda b: {CN: (e, '.2', 'V'), 'Oxidised, at the -': ox, 'Reduced, at the +': rd}, table=T(rows), **more)
half('Cu^2+,Cu,0.34;Zn^2+,Zn,-0.76', 1.10, 'Zn', 'Cu2+', miss=T('Cu^2+,Cu,0.34;Zn^2+,Zn,'), work=['Cu2+ + Zn -> Cu + Zn2+'])
half('Fe^3+,Fe^2+,0.77;MnO4^-,Mn^2+,1.51', .74, 'Fe2+', 'MnO4-', work=['MnO4- + 8H+ + 5Fe2+ -> Mn2+ + 4H2O + 5Fe3+'])
half('Cr2O7^2-,Cr^3+,1.33;O2,H2O2,0.68', .65, 'H2O2', 'Cr2O72-', work=['Cr2O72- + 8H+ + 3H2O2 -> 2Cr3+ + 7H2O + 3O2'])
half('Cl2,Cl^-,1.36;Br2,Br^-,1.09', .27, 'Br-', 'Cl2', work=['Cl2 + 2Br- -> 2Cl- + Br2'])
half('Cu^2+,Cu^+,0.15;Cu^+,Cu,0.52', .37, 'Cu+', 'Cu+', work=['2Cu+ -> Cu + Cu2+'])
note('Oxidation Number: the total is the charge')
def oxn(f, want, **more): c('EO', 'Oxidation Number', 'Formula=' + f, lambda b: {'Oxidation number of ' + k: '%+g' % v if v else '0' for k, v in want.items()}, **more)
oxn('Cr2O7^2-', {'Cr': (2 * 7 - 2) / 2, 'O': -2})
oxn('H2O2', {'H': 1, 'O': -1}, miss='')
oxn('KMnO4', {'K': 1, 'Mn': 8 - 1, 'O': -2})
oxn('NaH', {'Na': 1, 'H': -1})
oxn('ClO3^-', {'Cl': 6 - 1, 'O': -2})
oxn('OF2', {'O': 2, 'F': -1})
oxn('S2O3^2-', {'S': (6 - 2) / 2, 'O': -2})
oxn('H3PO4', {'H': 1, 'P': 8 - 3, 'O': -2})
oxn('VO2^+', {'V': 1 + 4, 'O': -2})
oxn('Fe(CN)6^4-', {'Fe': -4 + 6}, bad='Formula=NH4NO3')
oxn('Cl2', {'Cl': 0})

# ==== Acids and bases ========================================================================================
MD = 'mol dm-3'
note('Edexcel: pKw=-log Kw')
c('E', 'pH and [H+]', 'Kw=5.48e-14', lambda b: {'pKw': (-log(5.48e-14), '.2')}, zero='Kw', bad='Kw=5.48e-14; pKw=13.26')
c('E', 'pH and [H+]', 'pH=11.40; pKw=13.26', lambda b: {'[OH-]': (10 ** (11.40 - 13.26), 4, MD), '[H+]': (10 ** -11.4, 4, MD)})
c('E', 'pH and [H+]', '[OH-]=0.0250; pKw=14.17', lambda b: {'pH': (14.17 + log(.025), '.2')}, zero='[OH-]')
c('E', 'pH and [H+]', '[H+]=3.20e-4', lambda b: {'pH': (-log(3.2e-4), '.2'), '[OH-]': (1e-14 / 3.2e-4, 3, MD)}, miss='pKw=13.26', unit='[H+]=0.320 mmol dm-3')
c('E', 'pH and [H+]', 'pKw=14.00; pH=7.00', lambda b: {'[OH-]': (1e-7, 3, MD)})
c('E', 'pH of a Strong Base', 'Concentration of base=0.0500; OH- per base=2; pKw=13.40', lambda b: {'pH': (13.40 + log(.1), '.2')}, zero='Concentration of base', bad='Concentration of base=0.0500; Kw=3.98e-14; pKw=13.40')
c('E', 'pH of a Strong Base', 'Concentration of base=0.200; pKw=14.00', lambda b: {'pH': (14 + log(.2), '.2')})
c('E', 'pH of a Strong Base', 'Conc. before=0.400; Volume before=25.0; Total volume=250; pKw=13.63', lambda b: {'pH': (13.63 + log(.04), '.2')}, bad='Concentration of base=1.00e-8; pKw=14.00')
c('E', 'pH of a Strong Base', 'pH=12.60; pKw=13.80', lambda b: {'Concentration of base': (10 ** (12.60 - 13.80), 3, MD)})
c('E', 'pH of a Strong Base', 'Concentration of base=0.150; Kw=2.92e-14', lambda b: {'pH': (-log(2.92e-14 / .15), '.2')}, miss='pKw=13.80')
c('E', 'Kw of Pure Water', 'pKw=13.26', lambda b: {'pH': (6.63, '.2'), 'Kw': (10 ** -13.26, 4, 'mol2 dm-6')}, miss='')
c('E', 'Kw of Pure Water', 'pH=6.80', lambda b: {'pKw': (13.60, '.2'), 'Kw': (10 ** -13.6, 3, 'mol2 dm-6')})
c('E', 'Kw of Pure Water', 'Kw=1.00e-14', lambda b: {'pH': (7, '.2'), 'pKw': (14, '.2')}, zero='Kw')
c('E', 'Kw of Pure Water', '[H+]=2.40e-7', lambda b: {'Kw': (2.4e-7 ** 2, 3, 'mol2 dm-6'), 'pKw': (-2 * log(2.4e-7), '.2')})
c('E', 'Kw of Pure Water', 'pKw=12.26; pH=6.13', lambda b: {'[H+] (=[OH-])': (10 ** -6.13, 3, MD)}, bad='pKw=13.26; pH=7.00')
note('Weak Acid: both courses take [H+]=root(Ka x c); the exact value from x2+Ka x-Ka c=0 is said beside it')
root = lambda k, a: (-k + sqrt(k * k + 4 * k * a)) / 2
WA = 'Weak Acid: Ka, pH'
c('EO', WA, 'Ka=1.74e-5; Concentration=0.100', lambda b: {'pH': (-log(sqrt(1.74e-6)), '.2')}, zero='Ka', miss='Concentration=0.100', unit='Ka=0.0174 mmol dm-3; Concentration=100 mmol dm-3')
c('EO', WA, 'Ka=6.30e-3; Concentration=0.100', lambda b: {'pH': (-log(sqrt(6.3e-4)), '.2')}, work=['Without the approximation pH=' + fig(-log(root(6.3e-3, .1)), '.2'), fig(100 * root(6.3e-3, .1) / .1, 2) + ' %'])
c('EO', WA, 'pKa=3.20; Concentration=0.0100', lambda b: {'pH': (-log(sqrt(10 ** -3.2 * .01)), '.2')}, work=['Without the approximation pH=' + fig(-log(root(10 ** -3.2, .01)), '.2')])
c('EO', WA, 'pH=2.72; Concentration=0.200', lambda b: {'Ka': (10 ** -5.44 / .2, 3, MD), 'pKa': (5.44 + log(.2), '.2')}, bad='pH=0.50; Concentration=0.200')
c('EO', WA, 'pH=2.00; Concentration=0.0500', lambda b: {'Ka': (1e-4 / .05, 3, MD)}, work=['Without the approximation Ka=' + fig(1e-4 / .04, 3), '20 %'])
c('EO', WA, 'pH=3.10; Ka=6.46e-5', lambda b: {'Concentration [HA]': (10 ** -6.2 / 6.46e-5, 3, MD)}, work=['Without the approximation [HA]=' + fig(10 ** -6.2 / 6.46e-5 + 10 ** -3.1, 3)])
c('EO', WA, 'Ka=1.74e-5; Mass of acid=1.50; Mr of acid=CH3COOH; Volume of solution=250', lambda b: {'pH': (-log(sqrt(1.74e-5 * 1.5 / 60 / .25)), '.2')}, bad='Ka=1.74e-5; Concentration=1.00e-9')
c('EO', WA, 'Ka=1.35e-4; Conc. before=0.500; Volume before=10.0; Total volume=100', lambda b: {'pH': (-log(sqrt(1.35e-4 * .05)), '.2')})
c('EO', WA, 'Ka=0.0500; Concentration=0.0100', lambda b: {'pH': (-log(root(.05, .01)), '.2')})     # (the approximation says [H+] is 0.0224, more than the acid there is)
note('Buffer: [A-]/[HA]=Ka/[H+]; with a total volume the two volumes add up to it')
c('EO', 'Buffer', 'Ka=1.74e-5; pH=5.00', lambda b: {'[A-]/[HA]': (1.74, 3)}, zero='Ka', miss='Total volume=100')
c('EO', 'Buffer', 'pKa=4.76; pH=4.46', lambda b: {'[A-]/[HA]': (10 ** (4.46 - 4.76), 3)})
c('EO', 'Buffer', 'Ka=1.74e-5; pH=5.00; Total volume=100', lambda b: {'Volume of acid': (100 / 2.74, 3, 'cm3'), 'Volume of salt solution': (174 / 2.74, 3, 'cm3')}, work=['the same concentration'], zero='Total volume', miss='Ka=1.74e-5; Total volume=100')
c('EO', 'Buffer', 'Ka=1.35e-5; pH=4.70; Conc. of weak acid=0.200; Conc. of salt=0.500; Total volume=500', lambda b: (lambda r: {'Volume of acid': (500 * .5 / (.5 + .2 * r), 3, 'cm3'), 'Volume of salt solution': (500 * .2 * r / (.5 + .2 * r), 3, 'cm3')})(1.35e-5 / 10 ** -4.7),
  miss='Ka=1.35e-5; pH=4.70; Conc. of weak acid=0.200; Total volume=500')
c('EO', 'Buffer', 'pKa=6.40; pH=7.40; Total volume=1.00 dm3', lambda b: {'Volume of acid': (1 / 11, 3, 'dm3'), 'Volume of salt solution': (10 / 11, 3, 'dm3')})
c('EO', 'Buffer', 'Ka=1.74e-5; Conc. of weak acid=0.200; Volume of acid=50.0; Conc. of salt=0.100; Volume of salt=50.0', lambda b: {'pH': (-log(1.74e-5 * 2), '.2')}, bad='Ka=1.74e-5; pH=5.00; Volume of acid=50.0; Total volume=100')
c('EO', 'Buffer', 'Ka=1.74e-5; Moles of weak acid=0.0500; Conc. of alkali=0.500; Its volume=40.0', lambda b: {'pH': (-log(1.74e-5 * .03 / .02), '.2')}, bad='Ka=1.74e-5; Moles of weak acid=0.0100; Conc. of alkali=0.500; Its volume=40.0')
note('Titration Curve: the pH from the balance of all the charges; an indicator suits if its whole range is on the steep part')
def cpH(ca, va, cb, vb, ka=None, kb=None, na=1, nb=1):       # charges: H + base's ions = OH + acid's ions
    V = va + vb
    def f(p):
        h = 10 ** -p; o = 1e-14 / h
        a = na * ca * va / V * (ka / (ka + h) if ka else 1)
        q = nb * cb * vb / V * (kb / (kb + o) if kb else 1)
        return h + q - o - a
    return solve(f, -1, 15)
TC = 'Acid=%s; Conc. of acid=%s; Volume of acid=%s; %sBase=%s; Conc. of base=%s'
SA, WK, WB = TC % ('Strong', '0.100', '25.0', '', 'Strong', '0.100'), TC % ('Weak', '0.100', '25.0', 'Ka=1.74e-5; ', 'Strong', '0.125'), TC % ('Strong', '0.100', '25.0', '', 'Weak', '0.100')
c('EO', 'Titration Curve', SA + '; Indicator=6.0; to pH=7.6', lambda b: {'The indicator': 'suits', 'Volume at equivalence': (25, 3, 'cm3'), 'pH at the start': (1, '.2')}, miss=SA + '; Indicator=6.0', bad=SA + '; Indicator=7.6; to pH=6.0', zero='Conc. of acid')
c('EO', 'Titration Curve', WK + '; Indicator=8.2; to pH=10.0', lambda b: {'The indicator': 'suits', 'Volume at equivalence': (20, 3, 'cm3'), 'pH at half-equivalence': (-log(1.74e-5), '.2')}, zero='Ka')
c('EO', 'Titration Curve', WK + '; Indicator=3.2; to pH=4.4', lambda b: {'The indicator': 'doesn\'t suit'})
c('EO', 'Titration Curve', WB + '; Indicator=3.2; to pH=4.4', lambda b: {'The indicator': 'suits'})
c('EO', 'Titration Curve', WB + '; Indicator=8.2; to pH=10.0', lambda b: {'The indicator': 'doesn\'t suit'})
c('EO', 'Titration Curve', WK.replace('Base=Strong', 'Base=Weak') + '; Indicator=6.0; to pH=7.6', lambda b: {'The indicator': 'doesn\'t suit'}, work=['no steep part'])
c('EO', 'Titration Curve', WK + '; Volume added=12.0', lambda b: {'pH': (cpH(.1, 25, .125, 12, 1.74e-5), '.2')}, bad=WK + '; Volume added=20.0')      # (all acid gone, only its salt: said, not worked out)
c('EO', 'Titration Curve', SA + '; Volume added=24.95', lambda b: {'pH': (cpH(.1, 25, .1, 24.95), '.2')})
c('EO', 'Titration Curve', SA + '; Volume added=30.0', lambda b: {'pH': (cpH(.1, 25, .1, 30), '.2')})
c('E', 'Titration Curve', SA, lambda b: {'Volume at equivalence': (25, 3, 'cm3')}, work=['bromothymol blue', 'phenolphthalein', 'phenol red'])
c('O', 'Titration Curve', WK, lambda b: {'pH at half-equivalence': (-log(1.74e-5), '.2')}, work=['Phenolphthalein suits, methyl orange doesn\'t'])

# ==== Analysis ===============================================================================================
note('NMR Peak Areas: whole numbers of H in the ratio of the areas; n H next door make n+1 peaks')
def nmr(rows, vals, hs, peaks, **more): c('EO', 'NMR Peak Areas', vals, lambda b: {'Peak %d' % (i + 1): '%d H%s' % (h, ', ' + p if p else '') for i, (h, p) in enumerate(zip(hs, peaks))}, table=T(rows), **more)
nmr('24.0,3;16.0,2', '', (3, 2), ('quartet', 'triplet'), miss=T(',3'), bad=T('24.0,3;-16.0,2'), zero=T('24.0,3;0,2'))
nmr('10.0,;15.0,;15.0,', 'H in the molecule=8', (2, 3, 3), ('', '', ''), bad='H in the molecule=7')
nmr('9.0,0;1.0,0', '', (9, 1), ('singlet', 'singlet'))
nmr('6.1,1;0.98,6;2.9,0', 'H in the molecule=10', (6, 1, 3), ('doublet', 'septet', 'singlet'), bad=T('6.1,1.5;0.98,6;2.9,0'))
nmr('1.5,2;1.0,5;1.0,2;1.5,0', '', (3, 2, 2, 3), ('triplet', 'sextet', 'triplet', 'singlet'))
nmr('30,2;20,3;30,0', '', (3, 2, 3), ('triplet', 'quartet', 'singlet'))
note('OCR: Gas Chromatogram: each area over their total')
def gc(a, **more):
    v = [float(x) for x in a.split()]
    c('O', 'Gas Chromatogram', '', lambda b: {'Peak %d' % (i + 1): (100 * x / sum(v), 3, '%') for i, x in enumerate(v)}, table=[[x] for x in a.split()], **more)
gc('12.4 30.1 7.5', zero=[['0'], ['0']], miss=[['']], bad=[['12.4'], ['-30.1']])
gc('150 50'); gc('8.25'); gc('0 25.0 75.0'); gc('1.00 1.00 1.00'); gc('2310 145 38.0 12.0 5.00 490')
note('OCR: Calibration Curve: the straight line through two of its points')
CC = 'Conc. at point 1=%s; Reading at point 1=%s; Conc. at point 2=%s; Reading at point 2=%s; '
c('O', 'Calibration Curve', CC % ('0', '0', '0.0100', '0.640') + 'Reading, sample=0.416', lambda b: {'Conc. of the sample': (.0065, 3, MD)}, bad=CC % ('0.0100', '0', '0.0100', '0.640') + 'Reading, sample=0.416', miss='Reading, sample=0.416')
c('O', 'Calibration Curve', CC % ('0.0200', '0.120', '0.0800', '0.480') + 'Reading, sample=0.300', lambda b: {'Conc. of the sample': (.05, 3, MD)}, bad=CC % ('0.0200', '0.120', '0.0800', '0.120') + 'Reading, sample=0.300')
c('O', 'Calibration Curve', CC % ('0.100', '15.0', '0.500', '95.0') + 'Conc. of the sample=0.300', lambda b: {'Reading, sample': (55, 3)})
c('O', 'Calibration Curve', CC % ('0', '0.050', '2.00 mmol dm-3', '0.850') + 'Reading, sample=0.450; Conc. of the sample=? mmol dm-3', lambda b: {'Conc. of the sample': (1, 3, 'mmol dm-3')})
c('O', 'Calibration Curve', CC % ('0.0100', '0.800', '0.0500', '0.200') + 'Reading, sample=0.350', lambda b: {'Conc. of the sample': (.04, 3, MD)})
c('O', 'Calibration Curve', CC % ('0.0100', '0.200', '0.0400', '0.800') + 'Reading, sample=1.00', lambda b: {'Conc. of the sample': (.05, 3, MD)}, work=['outside the two points'])

# ---- added after the awkward input was tried: more orders, and what the rows above did not show
OR = 'Orders from Rates'
c('EO', OR, '', lambda b: {'Order for A': '1', 'Order for B': '2', 'Rate constant k': (4.8e-3 / (.2 * .1 ** 2), 3, 'dm6 mol-2 s-1')}, table=T('0.200,0.100,,4.80e-3;0.400,0.100,,9.60e-3;0.200,0.300,,4.32e-2'))
c('EO', OR, '', lambda b: {'Order for A': '2', 'Order for B': '1', 'Rate constant k': (1.5e-4 / (.01 ** 2 * .02), 3, 'dm6 mol-2 s-1')}, table=T('0.0100,0.0200,,1.50e-4;0.0300,0.0200,,1.35e-3;0.0300,0.0400,,2.70e-3'))      # the 3rd against the 2nd
c('EO', OR, '', lambda b: {'Order for A': '1', 'Order for B': '0', 'Order for C': '1', 'Rate constant k': (2e-5 / (.1 * .1), 3, 'dm3 mol-1 s-1')}, table=T('0.100,0.100,0.100,2.00e-5;0.200,0.100,0.100,4.00e-5;0.100,0.200,0.100,2.00e-5;0.100,0.100,0.300,6.00e-5'), bad=T('0.100,0.100,,2.00e-5;0.100,0.100,,4.00e-5'))
note('Titration Curve and Buffer: pH from the charge balance, solved by halving; [H+]=Ka[HA]/[A-] is only good while [H+] is small beside [A-]')
STEEP = 'Acid=Weak; Conc. of acid=0.100; Volume of acid=25.0; Ka=6.30e-3; Base=Strong; Conc. of base=0.100'
c('EO', 'Titration Curve', STEEP + '; Volume added=12.0', lambda b: {'pH': (-log(6.3e-3 * 13 / 12), '.2')})                        # the simple formula, as the course works it out (exactly: 2.30)
c('EO', 'Titration Curve', STEEP + '; Volume added=1.00', lambda b: {'pH': (cpH(.1, 25, .1, 1, 6.3e-3), '.2')})
c('EO', 'Titration Curve', WK + '; Volume added=0.100', lambda b: {'pH': (cpH(.1, 25, .125, .1, 1.74e-5), '.2')})
c('EO', 'Buffer', 'Ka=6.30e-3; Conc. of weak acid=0.100; Volume of acid=25.0; Conc. of alkali=0.100; Its volume=1.00', lambda b: {'pH': (cpH(.1, 25, .1, 1, 6.3e-3), '.2')})
c('EO', 'Titration Curve', 'Acid=Weak; Conc. of acid=0.100; Volume of acid=25.0; Ka=1.7e-5; Base=Strong; Conc. of base=0.102', lambda b: {'Volume at equivalence': (2.5 / .102, 3, 'cm3')})
c('EO', 'Titration Curve', 'Acid=Strong; Conc. of acid=0.100; Volume of acid=24.6; Base=Strong; Conc. of base=0.100; Indicator=6.0; to pH=7.6', lambda b: {'Volume at equivalence': (24.6, 3, 'cm3'), 'The indicator': 'suits'})
arr('Rate constant k=3.000e-3 dm3 mol-1 s-1; AA=? dm3 mol-1 s-1; Activation energy=84.20; Temperature=350.0', lambda b: {AN: (3e-3 * exp(84200 / b.R / 350), 4, 'dm3 mol-1 s-1')}, work=['x1010 dm3 mol-1 s-1'])
c('O', 'Mean Titre', '', lambda b: {'Mean titre': ((24.25 + 24.30) / 2, '.2', 'cm3')}, table=T('24.35,0.10,24.25;,,24.30'), bad=T('24.35,0.10,24.90;,,24.30'))
c('EO', WA, 'pH=3.40; Concentration=0.0500', lambda b: {'Ka': (10 ** -6.8 / .05, 3, MD)}, bad='pH=8.00; Concentration=0.0500')
c('EO', WA, 'Ka=1.74e-5; Conc. before=0.400; Volume before=25.0; Total volume=250', lambda b: {'pH': (-log(math.sqrt(1.74e-5 * .04)), '.2')}, bad='Ka=1.74e-5; Conc. before=0.400; Volume before=250; Total volume=25.0')
c('EO', 'pH of a Strong Base', 'Conc. before=0.400; Volume before=25.0; Total volume=100', lambda b: {'pH': (13, '.2')}, bad='Conc. before=0.400; Volume before=250; Total volume=25.0')
c('EO', 'Rate from a Graph', RG % ('a conc', '0', '0.300', '100', '0.200'), lambda b: {'Rate': (.001, 3, 'mol dm-3 s-1')}, bad=RG % ('a conc', '0', '-0.100', '100', '0.200'))
c('EO', 'Protons and Electrons', 'Atomic=92; Mass number=238', lambda b: {'Protons': '92', 'Neutrons': '146', 'Electrons': '92'}, bad='Atomic=130')

# ==== writing, comparing, playing ============================================================================
HEAD = '''"""The independent check's cases of Chemistry at Edexcel and OCR A, for scitest.py (written as sci_chem_cases.py says).
Every expected value is worked out in v210chemind_check.py, from the definition and the boards' own data sheets, before CG100+ was asked:
'v210chemind_check.py' compares them again. Not from the forms, not from sci_chem_cases.py.
A case marked WAS A FAULT failed at the check: the value was the right one and stayed, the form was mended (December 2026)."""
SUBJECT = 'Chemistry'
CASES = [
'''
# the text over a case that failed because of CG100+, before the mend: (form, start of the rows typed, or of the table) -> what is wrong
FAULTS = [
    ('Arrhenius Equation', 'Rate constant k=2.500e-3 dm3', "A has the unit of k; it is given in s-1"),
    ('Arrhenius Equation', 'Rate constant k=1.50e-2 dm6', "A has the unit of k; it is given in s-1"),
    ('Arrhenius Equation', 'Rate constant k=3.000e-3 dm3', "the answer has the unit chosen for A, the last line of the working says s-1"),
    ('Titration Curve', 'Acid=Strong; Conc. of acid=0.100; Volume of acid=24.6', "the volume is rounded to 25 cm3, by the 2 figures of the indicator's pH range, which is not in it"),
    ('Titration Curve', STEEP + '; Volume added=1.00', "pH 0.82, below the pH before any alkali (1.65): [H+] is not small beside [A-] (to refuse would be right too)"),
    ('Titration Curve', WK + '; Volume added=0.100', "pH 2.46, below the pH before any alkali (2.88): the same (to refuse would be right too)"),
    ('Buffer', 'Ka=6.30e-3; Conc. of weak acid=0.100', "pH 0.82, more acid than a strong acid of this concentration: the same (to refuse would be right too)"),
    ('Titration Curve', 'Acid=Weak; Conc. of acid=0.100; Volume of acid=25.0; Ka=1.7e-5; Base=Strong; Conc. of base=0.102', "the volume is rounded to 25 cm3, by the 2 figures of Ka, which is not in it"),
    ('Gibbs Free Energy', 'Enthalpy=-55.8; Entropy', "-56: the 0 typed for the entropy change takes a figure away"),
    ('Mean Titre', T('24.35,0.10,24.25'), "bad: the readings say 24.25, the titre typed 24.90; the readings are left out and nothing is said"),
    ('Weak Acid: Ka, pH', 'pH=3.40', "bad: an acid's solution can't have pH 8"),
    ('Weak Acid: Ka, pH', 'Ka=1.74e-5; Conc. before=0.400', "bad: the total volume after dilution is less than the volume before"),
    ('pH of a Strong Base', 'Conc. before=0.400; Volume before=25.0; Total volume=100', "bad: the total volume after dilution is less than the volume before"),
    ('Rate from a Graph', RG % ('a conc', '0', '0.300', '100', '0.200'), "bad: a concentration can't be negative"),
    ('Protons and Electrons', 'Atomic=92', "bad: there is no element 130"),
]
def fault(l): return next((t for f, v, t in FAULTS if f == l[0] and (l[1].startswith(v) if isinstance(v, str) else l[3].get('table', [])[:1] == v)), None)
def dump(l): return ' (%s, %s, %s, %s),' % (repr(l[0]), repr(l[1]), repr(l[2]), 'dict(%s)' % ', '.join('%s=%r' % x for x in l[3].items()))
def write():
    with open(CASEFILE, 'w') as f:
        f.write(HEAD)
        for l in LIST:
            if isinstance(l, str): f.write(' # %s\n' % l); continue
            w = fault(l)
            if w: f.write(' # WAS A FAULT: %s\n' % w)
            f.write(dump(l) + '\n')
        f.write(']\n')
def compare():
    sys.path.insert(0, HERE)
    import sci_chemind_cases as s
    mine = [l for l in LIST if not isinstance(l, str)]
    ok = sum(tuple(a) == tuple(b) for a, b in zip(mine, s.CASES))
    for a, b in zip(mine, s.CASES):
        if tuple(a) != tuple(b): print('differs: %s\n    %s' % (a, b))
    print('passed %d of %d' % (ok, max(len(mine), len(s.CASES))))
def played():
    """what a case can't say: the program's Ar values, and a table with a wrong value typed, then put right, gives what the table typed right gives"""
    sys.path.insert(0, HERE)
    import sciplay
    from concurrent.futures import ThreadPoolExecutor
    for b in (E, O): sciplay.load(b.name)
    def screen(keys, board):            # the texts of the last screen
        p, log = sciplay.sim(keys, board)
        return p.returncode, [l for l in sciplay.plain(log[log.rfind('\nKEY '):]).split('\n') if l.startswith('TEXT')]
    def ar(j):
        b, z = j
        got = sciplay.play('Mr from a Formula', [('Formula', z)], subject='Chemistry', board=b.name)[0].get('Mr', '')
        return None if got and abs(float(got) - b.ar[z]) < 1e-9 else 'Ar of %s at %s: %s, the sheet has %s' % (z, b.name, got, b.ar[z])
    def mended(l):                      # each way of putting it right, for the first and for a later number of the table
        form, vals, _, m = l
        rows = [tuple(x.strip().split('=', 1)) for x in vals.split(';') if x.strip()]
        keys = sciplay.play(form, rows, m['table'], subject='Chemistry', board=m['board'], run=False)
        right = screen(keys + ['NEXTTAB'], m['board'])
        G = sciplay.form(form, 'Chemistry', m['board'])['grid']
        first = min(i for i, k in enumerate(G['kind']) if k != 's')
        cells = [(r, k) for r, row in enumerate(m['table']) for k, v in enumerate(row) if k >= first and re.match(r'[-\d.]', v)]
        out, seen = [], []
        for r, k in {cells[0], cells[len(cells) // 2], cells[-1]}:
            v = sciplay.num(m['table'][r][k])
            back = ['PGUP'] * 9 + ['LEFT'] * 5 + ['DOWN'] * r + ['RIGHT'] * k
            for wrong in (['7', '7', 'EXE'], ['DEL']):                # another number over it, the result looked at, and typed again; or the cell emptied and typed again
                w = screen(keys + back + wrong + ['NEXTTAB'], m['board'])
                seen.append(w[1] != right[1])
                got = screen(keys + back + wrong + (['NEXTTAB', 'PREVTAB'] + back if 'EXE' in wrong else []) + v + ['EXE', 'NEXTTAB'], m['board'])
                if got != right: out.append('%s at %s, %s %s: row %d, column %d put right (%s): %s' % (form, m['board'], vals, m['table'], r + 1, k + 1, ' '.join(wrong), got))
        if not any(seen): out.append('%s at %s, %s %s: no change of the table changed the result' % (form, m['board'], vals, m['table']))
        return out
    tables = [l for l in LIST if not isinstance(l, str) and 'table' in l[3]]
    with ThreadPoolExecutor(4) as ex:
        a = list(ex.map(ar, [(b, z) for b in (E, O) for z in b.ar]))
        t = list(ex.map(mended, tables))
    for x in a: x and print(x)
    for x in t:
        for y in x: print(y[:600])
    print('passed %d of %d: Ar of an element, as the periodic table has it' % (a.count(None), len(a)))
    print('passed %d of %d: a table put right in 3 of its cells, 2 ways each' % (t.count([]), len(t)))
if __name__ == '__main__': write() if '--write' in sys.argv else played() if '--play' in sys.argv else compare()
