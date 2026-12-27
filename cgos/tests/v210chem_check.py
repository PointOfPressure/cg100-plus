#!/usr/bin/env python3
"""Where the expected values of Chemistry's Edexcel and OCR A cases (sci_chem_cases.py, those with board=) come from.
Each case is worked out here from the definition, with Python's floats (or SymPy where an equation has to be solved), the data sheets'
constants typed in from the documents, never from what CG100+ says. The figures of an answer are given by hand: those of the least
exact value of the question.
    tests/v210chem_check.py        compares: every such case is here and has these answers
    tests/v210chem_check.py -w     writes them (tests/sci_chem_cases.py has them between its two marks)"""
import sys
from math import exp, log, log10, sqrt
E, O, B = 'Edexcel', 'OCR', ['Edexcel', 'OCR']
R, P = 'R', 'P'
W = []
def sf(v, n, unit=''):
    """v to n figures, as text; n=-2: 2 decimal places. From data with 2 figures it is 3 all the same: these boards take a mark for too few, not for too many"""
    if n == 2: n = 3
    if n < 0: t = '%.*f' % (-n, v)
    elif v == 0: t = '0'
    else:
        e = int(('%.*e' % (n - 1, v)).split('e')[1])
        t = '%.*f' % (max(n - 1 - e, 0), round(v, n - 1 - e)) if -3 <= e < 7 else '%.*fx10%d' % (n - 1, float(('%.*e' % (n - 1, v)).split('e')[0]), e)
    return t + (' ' + unit if unit else '')
def case(board, form, vals, want, **more): W.append((form, vals, want, dict(more, board=board)))
# the data sheets: Edexcel's Data Booklet (issue 2) p1 and p6, OCR's Data Sheet for Chemistry A (2020) p2 and p4
NA, VM, SHC = 6.02e23, 24.0, 4.18
RG = {E: 8.31, O: 8.314}
Ar = dict(H=1.0, C=12.0, N=14.0, O=16.0, F=19.0, Na=23.0, Mg=24.3, Al=27.0, S=32.1, Cl=35.5, K=39.1, Ca=40.1, Fe=55.8, Cu=63.5, Zn=65.4, Br=79.9, Mo=95.9, Ag=107.9, I=126.9)
def M(**n): return sum(Ar[k] * v for k, v in n.items())

#--- Amounts ---------------------------------------------------------------------------------------------------------
case(E, 'Moles', 'Moles=0.0250', {'Number of particles': sf(.0250 * NA, 3)}, zero='Moles')
case(O, 'Moles', 'Mass=1.38; Mr=Na', {'Moles': sf(1.38 / 23, 3, 'mol'), 'Number of particles': sf(1.38 / 23 * NA, 3)}, work=['NA'], unit='Mass=0.00138 kg; Mr=Na', miss='Mr=Na')
case(O, 'Moles', 'Number of p=3.01e21', {'Moles': sf(3.01e21 / NA, 3, 'mol')}, bad='Number of p=-3')
case(E, 'Moles', 'Number of p=9.03e22; Mr=CO2', {'Moles': sf(9.03e22 / NA, 3, 'mol'), 'Mass': sf(9.03e22 / NA * M(C=1, O=2), 3, 'g')})
case(B, 'Moles', 'Mass=5.00; Mr=(NH4)2MoO4', {'Moles': sf(5 / M(N=2, H=8, Mo=1, O=4), 3, 'mol')})
case(O, 'Ideal Gas pV=nRT', 'Pressure=100 kPa; Volume=2.50 dm3; Temp=298 K', {'Moles of gas': sf(1e5 * 2.5e-3 / 8.314 / 298, 3, 'mol')}, work=['8.314'], unit='Pressure=100000 Pa; Volume=0.00250 m3; Temp=25 \u00b0C', zero='Temp')
case(O, 'Ideal Gas pV=nRT', 'Volume=1.00 dm3; Temp=300 K; Moles=0.0500', {'Pressure': sf(.05 * 8.314 * 300 / 1e-3 / 1000, 3, 'kPa')}, miss='Volume=1.00 dm3; Temp=300 K')
case(O, 'Ideal Gas pV=nRT', 'Pressure=101 kPa; Temp=350 K; Moles=0.120', {'Volume of gas': sf(.12 * 8.314 * 350 / 101e3 * 1000, 3, 'dm3')}, bad='Pressure=-101 kPa; Temp=350 K; Moles=0.120')
case(O, 'Ideal Gas pV=nRT', 'Pressure=120 kPa; Volume=0.850 dm3; Moles=0.0400', {'Temperature': sf(120e3 * .85e-3 / .04 / 8.314, 3, 'K')})
case(O, 'Ideal Gas pV=nRT', 'Pressure=100 kPa; Volume=85.0 cm3; Temp=371 K; Mass=0.215', {'Moles of gas': sf(1e5 * 85e-6 / 8.314 / 371, 3, 'mol'), 'Mr of gas': sf(.215 * 8.314 * 371 / 1e5 / 85e-6, 3)})
case(E, 'Mr from a Formula', 'Formula=Ce(SO4)2', {'Mr': sf(140 + 2 * (32.1 + 64), 4)}, miss='')        # Ce 140 on this sheet, 140.1 on AQA's
case(O, 'Mr from a Formula', 'Formula=UF6', {'Mr': sf(238.1 + 6 * 19, 4)})
case(O, 'Mr from a Formula', 'Formula=GdCl3', {'Mr': sf(157.2 + 3 * 35.5, 4)})
case(E, 'Mr from a Formula', 'Formula=Nd2O3', {'Mr': sf(2 * 144 + 48, 4)})
case(E, 'Mr from a Formula', 'Formula=TmBr3', {'Mr': sf(169 + 3 * 79.9, 4)})
g = 'Another=Yes; Gas in=1; Other in=2; '
n = .276 / M(Na=1, H=1, C=1, O=3)
case(O, 'Gas Volume (24 dm3)', g + 'Mass of other=0.276 g; Mr of other=NaHCO3', {'Volume of gas': sf(n / 2 * VM, 3, 'dm3'), 'Moles of gas': sf(n / 2, 3, 'mol')}, zero='Gas in', miss=g + 'Mr of other=NaHCO3')
case(E, 'Gas Volume (24 dm3)', 'Another=Yes; Gas in=3; Other in=2; Moles of other=0.0200', {'Volume of gas': sf(.03 * VM, 3, 'dm3')}, bad='Another=Yes; Gas in=-3; Other in=2; Moles of other=0.0200')
case(E, 'Gas Volume (24 dm3)', 'Volume of gas=480 cm3; Another=Yes; Gas in=1; Other in=1; Mr of other=Mg', {'Mass of other': sf(.48 / VM * 24.3, 3, 'g')}, unit='Volume of gas=0.480 dm3; Another=Yes; Gas in=1; Other in=1; Mr of other=Mg')
case(O, 'Gas Volume (24 dm3)', 'Volume of gas=360 cm3; Another=Yes; Gas in=3; Other in=2; Mass of other=0.270 g', {'Mr of other': sf(.27 / (.36 / VM * 2 / 3), 3)})
case(B, 'Gas Volume (24 dm3)', 'Volume of gas=1.20 dm3; Mr of gas=CO2', {'Moles of gas': sf(1.2 / VM, 3, 'mol'), 'Mass of gas': sf(1.2 / VM * 44, 3, 'g')})
# its figures: those of the moles, no 0 more (the unit is behind the number in these lines)
case(E, 'Gas Volume (24 dm3)', 'Moles of gas=0.0150', {'Volume of gas': sf(.015 * VM, 3, 'dm3')}, work=['=0.36=0.360 dm3'])
case(O, 'Gas Volume (24 dm3)', 'Moles of gas=2.5', {'Volume of gas': sf(2.5 * VM, 2, 'dm3')}, work=['=60=60.0 dm3'])
case(B, 'Gas Volume (24 dm3)', 'Mass of gas=6.40; Mr of gas=O2', {'Moles of gas': sf(.2, 3, 'mol'), 'Volume of gas': sf(.2 * VM, 3, 'dm3')}, work=['=4.8=4.80 dm3'], unit='Mass of gas=0.00640 kg; Mr of gas=O2')
# Precise Mr both ways (Edexcel 19.1), with the Ar a question can print: H 1.0078, 1.00783, 1.00794
PA = lambda c, h, n, o, H=1.00783, N=14.0031, O=15.9949: '%.4f' % (12 * c + H * h + N * n + O * o)
g, h8 = 'Precise Mr', '; Precise Ar of H=1.0078'
case(E, g, 'or a formula=C3H6O2', {'Precise Mr': PA(3, 6, 0, 2)}, work=['3x12+6x1.00783+2x15.9949'], miss='', bad='or a formula=C2H5Cl')
case(E, g, 'or a formula=CH3(CH2)4CH3' + h8, {'Precise Mr': PA(6, 14, 0, 0, 1.0078)}, bad='or a formula=C6H14; Precise Mr=86.1096')
case(E, g, 'or a formula=CO(NH2)2; Precise Ar of H=1.00794; Precise Ar of N=14.0067', {'Precise Mr': PA(1, 4, 2, 1, 1.00794, 14.0067)}, miss='or a formula=CO(NH2)2; Precise Ar of N=')
case(E, g, 'or a formula=HNO3' + h8 + '; Precise Ar of O=15.995', {'Precise Mr': PA(0, 1, 1, 3, 1.0078, O=15.995)}, bad='or a formula=NH4Cl')
case(E, g, 'or a formula=H2O', {'Precise Mr': PA(0, 2, 0, 1)}, zero='or a formula')
case(E, g, 'Precise Mr=' + PA(4, 8, 0, 2, 1.0078) + h8, {'Molecular formula': 'C4H8O2'}, zero='Precise Mr')
case(E, g, 'Precise Mr=' + PA(4, 8, 0, 2, 1.0078), {'Molecular formula': 'C4H8O2'}, bad='Precise Mr=88')
case(E, g, 'Precise Mr=' + PA(3, 8, 0, 1), {'Molecular formula': 'C3H8O'}, work=['=%s' % PA(3, 8, 0, 1)])
case(E, g, 'Precise Mr=' + PA(3, 7, 1, 2, 1.00794), {'Molecular formula': 'C3H7NO2'})
case(E, g, 'Precise Mr=' + PA(7, 6, 0, 2) + '; Precise Ar of N=', {'Molecular formula': 'C7H6O2'})
case(O, 'Atom Economy', 'Mr of desired=CaO; Product in=1; Mr of other product 1=CO2; 1 in=1', {'Atom economy': sf(100 * M(Ca=1, O=1) / M(Ca=1, C=1, O=3), 3, '%')}, work=['sum of Mr of products'], miss='Mr of desired=CaO; Product in=1; Mr of other product 1=CO2')
case(E, 'Atom Economy', 'Mr of desired=Fe; Product in=2; Mr of other product 1=CO2; 1 in=3', {'Atom economy': sf(100 * 111.6 / (111.6 + 132), 3, '%')}, zero='Product in')
case(E, 'Atom Economy', 'Mr of desired=C2H5Br; Product in=1', {'Atom economy': '100 %'}, work=['No other product'], bad='Mr of desired=-5; Product in=1')
case(O, 'Atom Economy', 'Mr of desired=TiCl4; Product in=1; Mr of other product 1=CO; 1 in=2', {'Atom economy': sf(100 * (47.9 + 142) / (47.9 + 142 + 56), 3, '%')})
case(B, 'Atom Economy', 'Mr of desired=N2H4; Product in=1; Mr of other product 1=NaCl; 1 in=1; Mr of other product 2=H2O; 2 in=1', {'Atom economy': sf(100 * 32 / (32 + 58.5 + 18), 3, '%')})
T = lambda *t: [['', '', x] for x in t]
case(O, 'Mean Titre', '', {'Mean titre': sf((24.10 + 24.32) / 2, -2, 'cm3')}, table=T('24.10', '24.32', '24.80'), work=['the two closest', '0.22'], miss=T('24.10'), bad=T('24.10', '24.35', '24.60'))
case(O, 'Mean Titre', '', {'Mean titre': sf((19.60 + 19.40) / 2, -2, 'cm3')}, table=[['20.10', '0.50', ''], ['40.05', '20.10', ''], ['19.40', '0.00', '']], work=['the two closest'])
case(O, 'Mean Titre', '', {'Mean titre': sf((25.40 + 25.60) / 2, -2, 'cm3')}, table=T('26.30', '25.40', '25.60', '25.95'))
case(O, 'Mean Titre', '', {'Mean titre': sf((22.45 + 22.50) / 2 + 1e-9, -2, 'cm3')}, table=T('22.90', '22.45', '22.50'), work=['Concordant titres'])
case(O, 'Mean Titre', '', {'Mean titre': sf((18.85 + 18.99) / 2, -2, 'cm3')}, table=T('18.85', '18.99'))
case(E, 'Mean Titre', '', {'Mean titre': sf((24.10 + 24.20) / 2, -2, 'cm3')}, table=T('24.10', '24.20', '24.80'), bad=T('24.10', '24.32', '24.80'))
u = 'Uncertainty each=0.5; Number=2; Value measured=6.5; '
case(E, '% Uncertainty', 'Result=52.3; Accepted=57.1', {'Percentage error': sf(100 * 4.8 / 57.1, 3, '%')}, zero='Accepted', miss='Accepted=57.1')
case(O, '% Uncertainty', u + 'Result=52.3; Accepted=57.1', {'Percentage error': sf(100 * 4.8 / 57.1, 2, '%'), 'Percentage uncertainty': sf(100 / 6.5, 2, '%')}, work=['within the uncertainty'], bad='Result=52.3; Accepted=-57.1')
case(O, '% Uncertainty', u + 'Result=40.0; Accepted=57.1', {'Percentage error': sf(100 * 17.1 / 57.1, 2, '%')}, work=['more than the uncertainty'])
case(E, '% Uncertainty', 'Value measured=337; Accepted=334', {'Percentage error': sf(100 * 3 / 334, 3, '%')})
case(B, '% Uncertainty', 'Uncertainty each=0.05; Number=2; Value measured=24.60; 2nd one=0.06; 2nd value=25.0; Result=0.1023; Accepted=0.1000', {'Percentage error': sf(2.3, 2, '%'), 'Total % uncertainty': sf(10 / 24.6 + 6 / 25, 2, '%')}, work=['more than the uncertainty'])
case(E, 'Molecular Formula', 'Empirical=CH2O; Mr=180', {'Molecular formula': 'C6H12O6'}, miss='Mr=180')
case(O, 'Molecular Formula', 'Empirical=C2H5; Mr=58.0', {'Molecular formula': 'C4H10'}, bad='Empirical=C2H5; Mr=70')

#--- Atoms: sub-shells by the building-up order 1s 2s 2p 3s 3p 4s 3d 4p; Cr and Cu 4s1; ions lose 4s first ------------------
case(O, 'Protons and Electrons', 'or symbol=Fe^3+; Mass number=56', {'Protons': '26', 'Neutrons': '30', 'Electrons': '23', 'Configuration': '1s2 2s2 2p6 3s2 3p6 3d5'}, work=['before 3d'], miss='Mass number=56')
case(E, 'Protons and Electrons', 'Atomic=24', {'Configuration': '1s2 2s2 2p6 3s2 3p6 3d5 4s1'}, bad='or symbol=H^2+')
case(E, 'Protons and Electrons', 'or symbol=Cu', {'Protons': '29', 'Configuration': '1s2 2s2 2p6 3s2 3p6 3d10 4s1'}, bad='or symbol=Cu; Atomic=29')
case(O, 'Protons and Electrons', 'or symbol=Cu^2+', {'Electrons': '27', 'Configuration': '1s2 2s2 2p6 3s2 3p6 3d9'})
case(O, 'Protons and Electrons', 'Atomic=35; Charge=-1', {'Electrons': '36', 'Configuration': '1s2 2s2 2p6 3s2 3p6 3d10 4s2 4p6'}, zero='Atomic')
case(B, 'Protons and Electrons', 'or symbol=NH4^+', {'Protons': '11', 'Electrons': '10'}, work=['7+1x4=11'])
case(B, 'Protons and Electrons', 'or symbol=SO4^2-; Mass number=96', {'Protons': '48', 'Neutrons': '48', 'Electrons': '50'}, work=['total of all the atoms'])
case(E, 'Protons and Electrons', 'or symbol=Ga^3+', {'Electrons': '28', 'Configuration': '1s2 2s2 2p6 3s2 3p6 3d10'})
case(O, 'Protons and Electrons', 'or symbol=P', {'Configuration': '1s2 2s2 2p6 3s2 3p3'})
case(E, 'Protons and Electrons', 'or symbol=Ag', {'Protons': '47', 'Electrons': '47'}, work=['up to krypton'])

#--- Energetics --------------------------------------------------------------------------------------------------------------
q = .05 * SHC * 6.2
case(E, 'Calorimetry Q=mc\u0394T'.replace('\u0394', 'D'), 'Mass heated=50.0; Change=6.2; Moles that=0.0250', {'Heat gained': sf(q, 2, 'kJ'), 'Enthalpy change': sf(-q / .025, 2, 'kJ mol-1')}, work=['Q='], zero='Moles that')
case(O, 'Hess: Any Cycle', '', {'DH of the reaction': '-74.8 kJ mol-1'}, table=[[R, '1', '-393.5'], [R, '2', '-285.8'], [P, '1', '-890.3']], miss=[[R, '1', ''], [R, '2', '-285.8'], [P, '1', '-890.3']])
case(E, 'Hess: Any Cycle', 'DH of the reaction=-74.8', {'Its enthalpy change': sf((-74.8 + 393.5 - 890.3) / 2, 4, 'kJ mol-1')}, table=[[R, '1', '-393.5'], [R, '2', ''], [P, '1', '-890.3']], bad=[[R, '1', '-393.5'], [R, '2', ''], [P, '1', '']])
case(E, 'Hess: Any Cycle', '', {'DH of the reaction': '178.4 kJ mol-1'}, table=[[R, '1', '-17.6'], [P, '1', '-196.0']], zero=[[R, '0', '-17.6'], [P, '1', '-196.0']])
case(O, 'Hess: Any Cycle', 'DH of the reaction=-114.0', {'Its enthalpy change': sf((-55.5 * 2 + 45.0 + 114.0) / 2, 2, 'kJ mol-1')}, table=[[R, '2', '-55.5'], [R, '1', '45.0'], [P, '2', '']])
case(B, 'Hess: Any Cycle', '', {'DH of the reaction': '-847.6 kJ mol-1'}, table=[[R, '2', '-834.9'], [P, '1', '-822.2']])
S = [[R, '1', '186.2'], [R, '2', '205.0'], [P, '1', '213.6'], [P, '2', '69.9']]
case(E, 'Entropy Change', '', {'DSsystem': '-242.8 J K-1 mol-1'}, table=S, work=['DSsystem=sum S'], miss=S[:1] + [[P, '1', '']] + [[P, '2', '']])
case(E, 'Gibbs Free Energy', 'Enthalpy=178; Entropy=161; Temp=298 K', {'Gibbs change DG': sf(178 - 298 * .161, 3, 'kJ mol-1')}, work=['TxDSsystem', 'is positive: not feasible'], miss='Enthalpy=178; Temp=298 K')
case(O, 'Gibbs Free Energy', 'Find=T; Enthalpy=178; Entropy=161', {'Temperature': sf(178 / .161, 3, 'K')}, work=['Feasible above'], bad='Find=T; Enthalpy=178; Entropy=-161')
case(O, 'Gibbs Free Energy', 'Enthalpy=-92.0; Entropy=-199; Temp=298 K', {'Free energy DG': sf(-92 + 298 * .199, 3, 'kJ mol-1')}, work=['is negative: feasible'])
G = [[R, '1', '-1206.9', '92.9'], [P, '1', '-635.1', '39.7'], [P, '1', '-393.5', '213.6']]
case(E, 'Gibbs from a Table', 'Temp=298 K', {'DG': sf(178.3 - .298 * 160.4, 4, 'kJ mol-1'), 'DH': '178.3 kJ mol-1', 'DSsystem': '160.4 J K-1 mol-1'}, table=G, work=['DH-TDSsystem'], miss=G[:1] + [[P, '1', '-635.1', '']])
case(O, 'Gibbs from a Table', 'Temp=1200 K', {'DG': sf(178.3 - 1.2 * 160.4, 3, 'kJ mol-1'), 'DS': '160.4 J K-1 mol-1'}, table=G, work=['is negative: feasible'], bad='or DH=100; Temp=1200 K')
g = (40 - 118) / 500.
case(E, 'DG Against T Graph', 'T at point 1=300 K; DG at point 1=118; T at point 2=800 K; DG at point 2=40.0', {'DH (the intercept)': sf(118 - 300 * g, 3, 'kJ mol-1'), 'DSsystem (-gradient)': sf(-g * 1000, 3, 'J K-1 mol-1')}, miss='T at point 1=300 K; DG at point 1=118')
case(E, 'Born-Haber Cycle', 'DH of form=-411; Atomisation of metal=107; 1st ion=496; Metal ions=1; Atomisation non=122; 1st el=-349; Non-metal=1', {'Lattice energy': sf(-411 - 107 - 496 - 122 + 349, 3, 'kJ mol-1')}, bad='DH of form=-411; Atomisation of metal=107; 1st ion=496; Metal ions=1; Atomisation non=122; Non-metal=1; Lattice energy=787')
case(O, 'Born-Haber Cycle', 'Lattice enthalpy=-2526; Atomisation of metal=148; 1st ion=738; 2nd ion=1451; Metal ions=1; Atomisation non=122; 1st el=-349; Non-metal=2', {'DH of formation': sf(148 + 738 + 1451 + 2 * (122 - 349) - 2526, 3, 'kJ mol-1')}, miss='Lattice enthalpy=-2526; Atomisation of metal=148')
h = 'Hydration, +=-406; + ions=1; Hydration, -=-364; - ions=1'
case(O, 'Enthalpy of Solution', 'Lattice enthalpy=-787; ' + h, {'DH of solution': sf(787 - 406 - 364, 2, 'kJ mol-1')}, work=['DLEH'], bad='Lattice enthalpy=787; ' + h)
case(E, 'Enthalpy of Solution', 'DH of sol=4; ' + h, {'Lattice energy': sf(-406 - 364 - 4, 3, 'kJ mol-1')}, miss='DH of sol=4')

#--- Kinetics --------------------------------------------------------------------------------------------------------------------
r = 'Rate=2.40e-4; Concentration of A=0.100; Order for A=2; Concentration of B=0.200; Order for B=1'
case(O, 'Rate Equation', r, {'Rate constant k': sf(2.4e-4 / .002, 3, 'dm6 mol-2 s-1')}, zero='Rate')
case(E, 'Rate Equation', 'Rate=2.40e-4; Concentration of A=0.100; Concentration of B=0.200; Order for B=1', {'Rate constant k': sf(2.4e-4 / .02, 3, 'dm3 mol-1 s-1')}, miss='Rate=2.40e-4; Order for B=1')
case(B, 'Rate Equation', 'Rate=2.40e-4; Order for A=0', {'Rate constant k': sf(2.4e-4, 3, 'mol dm-3 s-1')})
case(B, 'Rate Equation', 'Rate=2.40e-4; Concentration of A=0.100', {'Rate constant k': sf(2.4e-3, 3, 's-1')})
case(B, 'Rate Equation', 'Rate constant=0.0450; Concentration of A=0.200; Order for A=2; Concentration of B=0.300; Order for B=1', {'Rate': sf(.045 * .04 * .3, 3, 'mol dm-3 s-1')})
o = [['0.10', '0.10', '', '2.0e-4'], ['0.20', '0.10', '', '4.0e-4'], ['0.10', '0.20', '', '8.0e-4']]
case(B, 'Orders from Rates', '', {'Order for A': '1', 'Order for B': '2', 'Rate constant k': sf(2e-4 / .001, 2, 'dm6 mol-2 s-1')}, table=o, miss=o[:1])
k = 2.5e13 * exp(-95000 / 8.314 / 310)
case(O, 'Arrhenius Equation', 'Pre-exp=2.50e13 s-1; Activation=95.0; Temp=310 K', {'Rate constant k': sf(k, 3, 's-1')}, zero='Temp')
case(O, 'Arrhenius Equation', 'Rate constant=1.20e-3 s-1; Activation=80.0; Temp=300 K', {'Pre-exp. A': sf(1.2e-3 * exp(80000 / 8.314 / 300), 3, 's-1')}, miss='Activation=80.0; Temp=300 K')
case(O, 'Arrhenius Equation', 'Rate constant=1.20e-3 s-1; Pre-exp=5.00e10 s-1; Temp=300 K', {'Activation energy': sf(-8.314 * 300 * log(1.2e-3 / 5e10) / 1000, 3, 'kJ mol-1')}, bad='Rate constant=-1.20e-3 s-1; Pre-exp=5.00e10 s-1; Temp=300 K')
case(O, 'Arrhenius: Two k', 'k at temperature 1=1.50e-3; Temperature 1=300 K; k at temperature 2=6.00e-3; Temperature 2=320 K', {'Activation energy Ea': sf(8.314 * log(4) / (1 / 300 - 1 / 320) / 1000, 3, 'kJ mol-1')}, zero='Temperature 1')
case(O, 'ln k Graph: Gradient', 'Gradient (=-12500; Intercept=29.5', {'Activation energy Ea': sf(12500 * 8.314 / 1000, 3, 'kJ mol-1'), 'Pre-exp. A': sf(exp(29.5), 3, 's-1')}, bad='Gradient (=12500')
case(E, 'Arrhenius Equation', 'Rate constant=0.0125 dm3 mol-1 s-1; Constant A=4.00e9 dm3 mol-1 s-1; Temp=320 K', {'Activation energy': sf(-8.31 * 320 * log(.0125 / 4e9) / 1000, 3, 'kJ mol-1')}, zero='Temp')
case(E, 'ln k Graph: Gradient', 'The graph is=Use two; 1/T at point 1=0.00300; ln k at point 1=-2.10; 1/T at point 2=0.00340; ln k at point 2=-7.30', {'Activation energy Ea': sf(5.2 / 4e-4 * 8.31 / 1000, 3, 'kJ mol-1'), 'Intercept (ln A)': sf(-2.1 + 13000 * .003, 3)}, miss='The graph is=Use two; 1/T at point 1=0.00300; ln k at point 1=-2.10')
def fit(pts):                                   # least squares, from the definition
    n, sx, sy = len(pts), sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    m = sum((x - sx) * (y - sy) for x, y in pts) / sum((x - sx) ** 2 for x, _ in pts)
    return m, sy - m * sx
t = [(20, 120), (30, 62), (40, 33.5), (50, 18.9)]
m, _ = fit([(1 / (a + 273), -log(b)) for a, b in t])
TB = [[str(a), str(b)] for a, b in t]
case(E, 'ln k Graph: Data', 'Second=time; Temperatures in=\u00b0C', {'Activation energy Ea': sf(-m * 8.31 / 1000, 3, 'kJ mol-1'), 'Gradient': sf(m, 3, 'K')}, table=TB, work=['ln(1/t)', '20+273=293'], miss=TB[:1], bad=[['-300', '5'], ['20', '6']])
case(O, 'ln k Graph: Data', 'Second=time; Temperatures in=\u00b0C', {'Activation energy Ea': sf(-m * 8.314 / 1000, 3, 'kJ mol-1')}, table=TB)
m, _ = fit([(1 / a, log(b)) for a, b in ((298, 1.1e-4), (308, 2.3e-4), (318, 4.6e-4))])
case(O, 'ln k Graph: Data', 'Second=rate', {'Activation energy Ea': sf(-m * 8.314 / 1000, 3, 'kJ mol-1')}, table=[['298', '1.1e-4'], ['308', '2.3e-4'], ['318', '4.6e-4']], work=['ln(rate)', "A can't be found"], zero=[['298', '0'], ['308', '2.3e-4']])
case(E, 'ln k Graph: Data', 'Second=rate', {'Activation energy Ea': sf(-m * 8.31 / 1000, 3, 'kJ mol-1')}, table=[['298', '1.1e-4'], ['308', '2.3e-4'], ['318', '4.6e-4']], bad=[['298', '4.6e-4'], ['308', '2.3e-4']])
m, c = fit([(1 / a, b) for a, b in ((300, -8.10), (320, -6.35), (340, -4.80))])
case(B, 'ln k Graph: Data', 'Second=ln k', {'Gradient': sf(m, 3, 'K')}, table=[['300', '-8.10'], ['320', '-6.35'], ['340', '-4.80']])
g = 'Time at point 1=0; Value at point 1=0; Time at point 2=40; Value at point 2=26'
case(E, 'Rate from a Graph', 'What is=a vol; ' + g, {'Rate': sf(.65, 2, 'cm3 s-1')}, miss='What is=a vol; Time at point 1=0', unit='What is=a vol; Time at point 1=0 min; Value at point 1=0; Time at point 2=0.666667 min; Value at point 2=26')
case(O, 'Rate from a Graph', 'Time at point 1=0; Value at point 1=0.80; Time at point 2=40; Value at point 2=0.20', {'Gradient of tangent': sf(-.6 / 40, 2, 'mol dm-3 s-1'), 'Rate': sf(.6 / 40, 2, 'mol dm-3 s-1')}, bad='Time at point 1=40; Value at point 1=0.80; Time at point 2=40; Value at point 2=0.20')
case(O, 'Rate from a Graph', 'What is=a mass; Time at point 1=0 min; Value at point 1=126.40; Time at point 2=2 min; Value at point 2=125.20; Rate= min-1'.replace('; Rate= min-1', ''), {'Rate': sf(1.2 / 120, 2, 'g s-1')})
case(B, 'Rate from a Graph', 'What is=something; Time at point 1=10; Value at point 1=5.0; Time at point 2=30; Value at point 2=9.0', {'Rate': sf(.2, 2, 's-1')}, work=["the value's, per second"])

#--- Equilibria ----------------------------------------------------------------------------------------------------------------------
K3 = [['1', '', '0.400'], ['3', '', '0.300'], ['2', '', '0.240'], ['', '', ''], ['', '', '']]
kc = .12 ** 2 / (.2 * .15 ** 3)
case(O, 'Kc', 'Volume=2.00', {'Kc': sf(kc, 3, 'dm6 mol-2')}, table=K3, miss=K3[:1] + K3[3:] * 2)
case(E, 'Kc', 'Volume=2.00', {'Kc': sf(.1 / (.05 * .1), 2, 'dm3 mol-1')}, table=[['1', '', '0.10'], ['1', '', '0.20'], ['1', '', '0.20'], ['', '', ''], ['', '', '']], zero=[['1', '', '0'], ['1', '', '0.20'], ['1', '', '0.20'], ['', '', ''], ['', '', '']])
f = [.4 / .94 * 5, .3 / .94 * 5, .24 / .94 * 5]
case(E, 'Kp', 'Total pressure=5.00', {'Partial pressure of A': sf(f[0], 3, 'atm'), 'Kp': sf(f[2] ** 2 / f[0] / f[1] ** 3, 3, 'atm-2')}, table=K3, work=['p(A)'], miss=K3[:1] + K3[3:] * 2)
f = [x * 40 for x in f]
case(O, 'Kp', 'Total pressure=200', {'Partial pressure of B': sf(f[1], 3, 'kPa'), 'Kp': sf(f[2] ** 2 / f[0] / f[1] ** 3, 3, 'kPa-2')}, table=K3, work=['p(B)'], zero=[['1', '', '0']] + K3[1:])
case(E, 'Kp', 'The table=partial; Kp=0.0200', {'Partial pressure of C': sf(sqrt(.02 * .4 * .3 ** 3), 3, 'atm')}, table=K3[:2] + [['2', '', '']] + K3[3:])
# solids alone on one side (they are not in K: their number is 0)
N3 = ['', '', '']
S = lambda *r: [['0', '', ''], N3] + [list(x) for x in r]
case(E, 'Kp', 'Total pressure=1.60', {'Partial pressure of C': sf(.8, 3, 'atm'), 'Partial pressure of D': sf(.8, 3, 'atm'), 'Kp': sf(.64, 3, 'atm2')}, table=S(['1', '', '0.250'], ['1', '', '0.250']), work=['p(C)'], bad=S(['1', '', '-0.250'], ['1', '', '0.250']))
case(E, 'Kp', 'The table=partial; Kp=0.250', {'Partial pressure of C': sf(sqrt(.25), 3, 'atm'), 'Partial pressure of D': sf(sqrt(.25), 3, 'atm')}, table=S(['1', '0', ''], ['1', '0', '']))
case(E, 'Kp', 'The table=partial', {'Kp': sf(1 / .4 ** 2, 3, 'atm-2')}, table=[['2', '', '0.400'], N3, ['0', '', '']], work=['Kp={1}/{'], zero=[['2', '', '0'], N3, ['0', '', '']])
case(O, 'Kp', 'The table=partial', {'Kp': sf(41.5, 3, 'kPa')}, table=S(['1', '', '41.5']), miss=S(['1', '', '']))
case(O, 'Kp', 'Total pressure=90.0', {'Partial pressure of C': sf(60, 3, 'kPa'), 'Partial pressure of D': sf(30, 3, 'kPa'), 'Kp': sf(60 ** 2 * 30, 3, 'kPa3')}, table=S(['2', '', '0.400'], ['1', '', '0.200']))
case(O, 'Kc', 'The table is in=mol dm', {'Kc': sf(1 / (.05 * .02), 3, 'dm6 mol-2')}, table=[['1', '', '0.0500'], ['1', '', '0.0200'], ['0', '', '']], work=['Kc={1}/{[A][B]}'], miss=[['1', '', '0.0500'], ['1', '', ''], ['0', '', '']])
case(B, 'Kc', 'Volume=0.500', {'Kc': sf((.03 / .5) * (.06 / .5) ** 2, 3, 'mol3 dm-9')}, table=S(['1', '', '0.0300'], ['2', '', '0.0600']), work=['Kc=[C][D]'], unit='Volume=500 cm3')
case(E, 'Kc', 'The table is in=mol dm; Kc=0.0900', {'Concentration of D': sf(.09 / .36, 3, 'mol dm-3')}, table=S(['1', '', '0.360'], ['1', '', '']))
case(O, 'Kc', 'The table is in=mol dm; Kc=400', {'Concentration of A': sf(1 / sqrt(400), 3, 'mol dm-3')}, table=[['2', '', ''], N3, ['0', '', '']])
case(E, 'K of Another Equation', 'K given=0.020; Its unit=atm; to the power=-2; The new=reversed; with its=1', {'New K': '50.0 atm2'}, zero='with its')
case(O, 'K of Another Equation', 'K given=0.020; Its unit=mol; to the power=1; The new=reversed; with its=1', {'New K': '50.0 dm3 mol-1'}, miss='Its unit=mol')
case(E, 'K of Another Equation', 'K given=6.25; Its unit=atm; to the power=-1; The new=the same; with its=2', {'New K': '39.1 atm-2'})
case(O, 'K of Another Equation', 'K given=6.25; Its unit=mol; to the power=-2; The new=the same; with its=0.5', {'New K': '2.50 dm3 mol-1'})
case(B, 'K of Another Equation', 'K given=8.0; Its unit=kPa; to the power=-2; The new=reversed; with its=0.5', {'New K': sf(8 ** -.5, 2, 'kPa')})

#--- Acids and bases -------------------------------------------------------------------------------------------------------------------
KW = 10 ** -13.26
case(E, 'pH and [H+]', 'pKw=13.26; [OH-]=0.100', {'pH': sf(-log10(KW / .1), -2), '[H+]': sf(KW / .1, 3, 'mol dm-3')}, bad='pKw=13.26; Kw=5.5e-14; [OH-]=0.100')
case(E, 'pH and [H+]', 'Kw=5.48e-14', {'pKw': sf(-log10(5.48e-14), -2)}, miss='')
case(E, 'pH and [H+]', 'pKw=14.00; pH=11.40', {'[OH-]': sf(1e-14 / 10 ** -11.4, 4, 'mol dm-3')}, zero='[OH-]=0')
case(E, 'pH of a Strong Base', 'Concentration=0.100; pKw=13.26', {'pH': sf(-log10(KW / .1), -2)}, zero='Concentration')
case(E, 'pH of a Strong Base', 'Concentration=0.0500; OH-=2; pKw=14.17', {'pH': sf(14.17 + log10(.1), -2)}, miss='pKw=14.17')
case(E, 'Kw of Pure Water', 'pH=6.63', {'Kw': sf(10 ** -13.26, 3, 'mol2 dm-6'), 'pKw': '13.26'}, miss='')
case(E, 'Kw of Pure Water', 'pKw=13.02', {'pH': '6.51', 'Kw': sf(10 ** -13.02, 3, 'mol2 dm-6')})
def ha(K, c): return (-K + sqrt(K * K + 4 * K * c)) / 2          # without the approximation: x2 + K x - K c = 0
def weak(b, K, c, s, n, **more):
    x, y = sqrt(K * c), ha(K, c)
    w = [sf(-log10(y), -2), '%.2g %%' % (100 * y / c)] if sf(-log10(x), -2) != sf(-log10(y), -2) else []
    case(b, 'Weak Acid: Ka, pH', s, {'pH': sf(-log10(x), -2), '[H+]': sf(x, n, 'mol dm-3')}, work=w, **more)
weak(O, 6.3e-3, .1, 'Ka=6.3e-3; Concentration=0.100', 2, zero='Ka')
weak(E, 1.74e-5, .1, 'Ka=1.74e-5; Concentration=0.100', 3, miss='Concentration=0.100')
weak(E, 10 ** -3.17, .0500, 'pKa=3.17; Concentration=0.0500', 3, bad='pKa=3.17; Concentration=-0.0500')
weak(O, 1.3e-5, 2.0, 'Ka=1.3e-5; Concentration=2.0', 2)
weak(B, 4.0e-2, .2, 'Ka=0.040; Concentration=0.20', 2)
H = 10 ** -1.6
case(O, 'Weak Acid: Ka, pH', 'pH=1.60; Concentration=0.100', {'Ka': sf(H * H / .1, 3, 'mol dm-3'), 'pKa': sf(-log10(H * H / .1), -2)}, work=[sf(H * H / (.1 - H), 3), '25 %'], bad='pH=0.50; Concentration=0.100')
H = 10 ** -2.88
case(E, 'Weak Acid: Ka, pH', 'pH=2.88; Ka=1.74e-5', {'Concentration [HA]': sf(H * H / 1.74e-5, 3, 'mol dm-3')})
r = 1.74e-5 / 1e-5
case(O, 'Buffer', 'Ka=1.74e-5; pH=5.00', {'[A-]/[HA]': sf(r, 3)}, miss='Total volume=500 cm3')
case(E, 'Buffer', 'pKa=4.76; pH=4.30', {'[A-]/[HA]': sf(10 ** (4.30 - 4.76), 3)})
case(O, 'Buffer', 'Ka=1.74e-5; pH=5.00; Total volume=500 cm3', {'Volume of acid': sf(500 / (1 + r), 3, 'cm3'), 'Volume of salt solution': sf(500 * r / (1 + r), 3, 'cm3')}, work=['the same concentration'], bad='Ka=1.74e-5; pH=5.00; Total volume=500 cm3; Conc. of salt=0.50')
v = 500 / (1 + r * .2 / .5)                     # V(acid) + V(salt) = 500, c V the moles
case(E, 'Buffer', 'Ka=1.74e-5; pH=5.00; Total volume=500 cm3; Conc. of weak=0.200; Conc. of salt=0.500', {'Volume of acid': sf(v, 3, 'cm3'), 'Volume of salt solution': sf(500 - v, 3, 'cm3')}, zero='Total volume')
case(B, 'Buffer', 'Ka=1.74e-5; pH=5.00; Conc. of weak=0.200', {'Conc. of salt': sf(.2 * r, 3, 'mol dm-3')})
def titr(w, a, v, b, K=None):                   # the pH by the charge balance: [H+] + [Na+] = [OH-] + [A-]
    lo, hi = 0., 14.
    for _ in range(80):
        p = (lo + hi) / 2
        h, V = 10 ** -p, v + w
        q = h + b * w / V - 1e-14 / h - a * v / V * (K / (K + h) if K else 1)
        lo, hi = (p, hi) if q > 0 else (lo, p)
    return p
def steep(*a): return 'pH %.1f to %.1f' % (titr(a[1] * a[0] / a[2] * .98, *a), titr(a[1] * a[0] / a[2] * 1.02, *a))
c = 'Conc. of acid=0.100; Volume of acid=25.0 cm3; Conc. of base=0.100'
case(E, 'Titration Curve', 'Acid in=Weak; Ka=1.74e-5; ' + c, {'Volume at equivalence': '25.0 cm3', 'pH at half-equivalence': '4.76'}, work=[steep(.1, 25, .1, 1.74e-5), 'phenol red, phenolphthalein'], miss='Acid in=Weak; ' + c)
case(O, 'Titration Curve', 'Acid in=Weak; Ka=1.74e-5; ' + c + '; Indicator=3.2; to pH=4.4', {'The indicator': "doesn't suit"}, bad=c + '; Indicator=8.2')
case(O, 'Titration Curve', c + '; Indicator=8.2; to pH=10.0', {'The indicator': 'suits'}, work=[steep(.1, 25, .1)], zero='Conc. of base')
case(E, 'Titration Curve', c + '; Indicator=1.2; to pH=2.8', {'The indicator': "doesn't suit"})
case(O, 'Titration Curve', 'Base in=Weak; ' + c, {'pH at the start': '1.00'}, work=['Methyl orange suits, phenolphthalein doesn'])
case(B, 'Titration Curve', 'Acid in=Weak; Ka=1.74e-5; Base in=Weak; ' + c + '; Indicator=6.0; to pH=7.6', {'The indicator': "doesn't suit"}, work=['no steep part'])

#--- Cells, oxidation numbers, analysis ---------------------------------------------------------------------------------------------------
case(E, 'Standard Emf', 'E of right=0.34; E of left=-0.76', {'Standard emf': '1.10 V'}, work=['E(cell)=E(right)-E(left)', 'DStotal is positive'], miss='E of right=0.34')
case(O, 'Cell Potential', 'E of +=0.34; E of -=-0.76', {'Standard cell potential': '1.10 V'}, work=['E(cell)=E(+)-E(-)'], miss='E of +=0.34')
case(O, 'Cell Potential', 'Standard cell=0.46; E of +=0.80', {'E of - electrode': '0.34 V'}, bad='Standard cell=0.46; E of +=0.80; E of -=0.34')
hc = [['Zn^2+', 'Zn', '-0.76'], ['Cu^2+', 'Cu', '0.34']]
case(O, 'Cell from Half-Cells', '', {'Standard cell potential': '1.10 V', 'Oxidised, at the -': 'Zn', 'Reduced, at the +': 'Cu2+'}, table=hc, work=['Overall: Cu2+ + Zn -> Cu + Zn2+'], miss=hc[:1])
case(E, 'Cell from Half-Cells', '', {'Standard emf': '1.10 V'}, table=hc, work=['Cell diagram: Zn(s)|Zn2+(aq)||Cu2+(aq)|Cu(s)'], miss=hc[:1])
case(O, 'Oxidation Number', 'Formula=SO3', {'Oxidation number of S': '+6', 'Oxidation number of O': '-2'}, work=['the charge, 0'], miss='')
case(E, 'Oxidation Number', 'Formula=Cr2O7^2-', {'Oxidation number of Cr': '+6'})
case(B, 'Oxidation Number', 'Formula=Cr(NH3)6^3+', {'Oxidation number of Cr': '+3'})
case(O, 'Calibration Curve', 'Conc. at point 1=0; Reading at point 1=0; Conc. at point 2=0.500; Reading at point 2=42.0; Reading, sample=30.0', {'Conc. of the sample': sf(30 / 84., 3, 'mol dm-3')}, bad='Conc. at point 1=0; Reading at point 1=5; Conc. at point 2=0.500; Reading at point 2=5; Reading, sample=30.0')

#--- Tools that AQA doesn't have ------------------------------------------------------------------------------------------------------
# the order from what is left against time: points of c = c0 e^-kt (order 1), c0 - kt (0), 1/(1/c0 + kt) (2), rounded to 4 figures as a question prints them
def pts(f, *t): return [[sf(x, 9).rstrip('0').rstrip('.') if x else '0', sf(f(x), 4) if f(x) > 0 else '0'] for x in t]
g = 'Conc.-Time Graph'
case(E, g, '', {'Order': '1', 'Half-life': '100 s', 'Rate constant k': sf(log(2) / 100, 3, 's-1')}, table=pts(lambda t: .8 * .5 ** (t / 100), 0, 100, 200, 300), work=['From 0.8 to 0.4: 100-0=100 s', 'the same: order 1'], miss=pts(lambda t: .8 * .5 ** (t / 100), 0, 100), bad=[['0', '0.1'], ['100', '0.2'], ['200', '0.4']])
case(O, g, 'Times are in=min', {'Order': '1', 'Half-life': sf(log(2) / .0462, 3, 'min'), 'Rate constant k': '0.0462 min-1'}, table=pts(lambda t: 1.2 * exp(-.0462 * t), 0, 10, 20, 30, 45, 60), work=[sf(.0462 / 60, 3)], bad=[['0', '1.2'], ['10', '0.76'], ['5', '0.95']])
case(O, g, 'The values are=volumes; Value at the end=60.0', {'Order': '1', 'Half-life': '50.0 s'}, table=[['0', '0'], ['50', '30.0'], ['100', '45.0'], ['150', '52.5']], work=['100 s: still to go 15'], zero=[['0', '0'], ['50', '0'], ['100', '0']])
case(E, g, 'The values are=masses; Value at the end=150.00', {'Order': '1', 'Half-life': '40.0 s'}, table=[['0', '152.40'], ['40', '151.20'], ['80', '150.60'], ['120', '150.30']], bad=[['0', '152.40'], ['40', '151.20'], ['80', '149.00']])
case(O, g, '', {'Order': '0', 'Rate constant k': '0.00500 mol dm-3 s-1'}, table=pts(lambda t: .5 - .005 * t, 0, 20, 40, 60, 80, 100), work=['a straight line: order 0'], miss=[['0', '0.5'], ['20', '']])
case(E, g, 'The values are=volumes; Value at the end=48.0; Times are in=min', {'Order': '0', 'Rate': '6.00 cm3 min-1'}, table=[['0', '0'], ['2', '12.0'], ['4', '24.0'], ['6', '36.0'], ['8', '48.0']])
case(E, g, '', {'Order': '2', 'Rate constant k': '0.0400 dm3 mol-1 s-1'}, table=pts(lambda t: 1 / (2 + .04 * t), 0, 50, 100, 150, 250, 350), work=['twice the one before'], bad=[['0', '1'], ['100', '0.9'], ['200', '0.3']])
case(O, g, 'The values are=something', {'Order': '2'}, table=[['0', '40'], ['10', '20'], ['30', '10'], ['70', '5']], work=['k can only be found from concentrations'], bad=[['0', '1.00'], ['100', '0.95'], ['200', '0.90']])
g = 'Rate-Conc. Graph'
case(O, g, '', {'Order': '1', 'Rate constant k': '0.00250 s-1'}, table=[['0', '0'], ['0.10', '2.5e-4'], ['0.20', '5.0e-4'], ['0.40', '1.0e-3']], work=['through the origin: order 1'], miss=[['0.10', '2.5e-4'], ['0.20', '5.0e-4']], zero=[['0.1', '0'], ['0.2', '0'], ['0.4', '0']])
case(E, g, '', {'Order': '2', 'Rate constant k': '0.0300 dm3 mol-1 s-1'}, table=[['0.10', '3.0e-4'], ['0.20', '1.2e-3'], ['0.30', '2.7e-3'], ['0.50', '7.5e-3']], work=['order 2'], bad=[['0.10', '3.0e-4'], ['0.20', '2.0e-4'], ['0.30', '9.0e-4']])
case(E, g, 'Rates are in=mol dm-3 min-1', {'Order': '0', 'Rate constant k': '0.0120 mol dm-3 min-1'}, table=[['0.10', '0.0120'], ['0.20', '0.0121'], ['0.40', '0.0119']], work=['level line'], bad=[['0.200', '1.0e-3'], ['0.204', '1.02e-3'], ['0.208', '1.04e-3']])
c, r = (.05, .1, .15, .2, .25), (1.03e-4, 1.98e-4, 3.04e-4, 3.95e-4, 5.02e-4)          # not quite on its line
case(O, g, '', {'Order': '1', 'Rate constant k': sf(sum(a * b for a, b in zip(c, r)) / sum(a * a for a in c), 3, 's-1')}, table=[[sf(a, 3), sf(b, 3).replace('x10', 'e')] for a, b in zip(c, r)], bad=[['0.10', '-2.5e-4'], ['0.20', '5.0e-4'], ['0.40', '1.0e-3']])
case(B, g, 'Rates are in=something', {'Order': '1'}, table=[['0.10', '0.0125'], ['0.20', '0.0250'], ['0.30', '0.0375']], work=['k can only be found'])
case(B, g, 'Rates are in=mol dm-3 min-1', {'Order': '1', 'Rate constant k': '0.125 min-1'}, table=[['0.10', '0.0125'], ['0.20', '0.0250'], ['0.30', '0.0375']])
g = 'Half-Life and k'
case(O, g, 'Half-life=120', {'Rate constant k': sf(log(2) / 120, 3, 's-1')}, zero='Half-life', unit='Half-life=2.00 min')
case(E, g, 'Rate constant=0.0125 min-1', {'Half-life': sf(log(2) / .0125 * 60, 3, 's')}, bad='Rate constant=-0.0125 min-1')
case(O, g, 'Half-life=8.00 min; Time=24.0 min; At the start=0.640', {'Number of half-lives': '3.00', 'Left': '0.0800', 'Rate constant k': sf(log(2) / 480, 3, 's-1')})
case(E, g, 'At the start=100; Left=6.25; Time=600', {'Half-life': '150 s', 'Number of half-lives': '4.00'}, bad='At the start=6.25; Left=100; Time=600')
case(B, g, 'Number of half-lives=5.00; Left=0.0150', {'At the start': '0.480'}, miss='Left=0.0150')
case(B, g, 'Half-life=30.0; At the start=0.900; Time=100', {'Left': sf(.9 * .5 ** (100 / 30), 3)})
g = 'Total Entropy'
case(E, g, 'DSsystem=-199; Enthalpy=-92.0; Temp=298', {'DSsurroundings': sf(92000 / 298, 3, 'J K-1 mol-1'), 'DStotal': sf(92000 / 298 - 199, 3, 'J K-1 mol-1')}, work=['is positive: feasible', '-92000'], unit='DSsystem=-0.199 kJ K-1 mol-1; Enthalpy=-92000 J mol-1; Temp=298', miss='DSsystem=-199', zero='Temp')
case(E, g, 'DSsystem=161; Enthalpy=178', {'T where DStotal is 0': sf(178000 / 161, 3, 'K')}, work=['Feasible above'], bad='DSsystem=161; Enthalpy=-178')
case(E, g, 'DSsystem=-120; Enthalpy=-54.0', {'T where DStotal is 0': '450 K'}, work=['Feasible below'], bad='DSsystem=-120; Enthalpy=54.0')
case(E, g, 'DStotal=110; DSsystem=-199; Temp=298', {'Enthalpy change DH': sf(-309 * .298, 3, 'kJ mol-1'), 'DSsurroundings': '309 J K-1 mol-1'})
case(E, g, 'DSsurroundings=-150; Enthalpy=52.5', {'Temperature': '350 K'}, bad='DSsurroundings=150; Enthalpy=52.5')
case(E, g, 'DStotal=-35.0; Enthalpy=60.0; Temp=400', {'DSsystem': sf(-35 + 150, 3, 'J K-1 mol-1')}, work=['is negative: not feasible'])
g = 'DG and K'
case(E, g, 'Gibbs=-33.0; Temp=298', {'ln K': sf(33000 / 8.31 / 298, 3), 'Equilibrium constant K': sf(exp(33000 / 8.31 / 298), 3)}, work=['the products are favoured'], unit='Gibbs=-33000 J mol-1; Temp=25.0 \u00b0C', miss='Gibbs=-33.0')
case(E, g, 'Equilibrium=0.0120; Temp=500', {'Gibbs change DG': sf(-8.31 * 500 * log(.012) / 1000, 3, 'kJ mol-1')}, work=['the reactants are favoured'], zero='Equilibrium', bad='Equilibrium=-2; Temp=500')
case(E, g, 'Gibbs=-15.0; Equilibrium=250', {'Temperature': sf(15000 / 8.31 / log(250), 3, 'K')}, bad='Gibbs=15.0; Equilibrium=250')
case(E, g, 'ln K=6.20; Temp=700', {'Gibbs change DG': sf(-8.31 * 700 * 6.2 / 1000, 3, 'kJ mol-1'), 'Equilibrium constant K': sf(exp(6.2), 3)})
case(E, g, 'Gibbs=0; Temp=450', {'Equilibrium constant K': '1.00'}, work=['K is 1'])
# the two lines at the mixing: 20.0+0.1 t and 36.0-0.5 t at 3, and so on
g = 'Temp.-Time Graph'
case(O, g, 'Time of mixing=3', {'DT at the mixing': sf(34.5 - 20.3, 3, '\u00b0C'), 'Temp. before, by its line': '20.3 \u00b0C', 'Temp. after, by its line': '34.5 \u00b0C'}, table=[['0', '20.0'], ['1', '20.1'], ['2', '20.2'], ['4', '30.0'], ['5', '33.5'], ['6', '33.0'], ['7', '32.5'], ['8', '32.0']], work=['through 5 to 8'], miss=[['0', '20.0'], ['4', '30.0'], ['5', '33.5'], ['6', '33.0']], bad=[['0', '20.0'], ['1', '20.1'], ['4', '30.0'], ['5', '33.5']])
case(E, g, 'Time of mixing=4', {'DT at the mixing': '12.0 \u00b0C'}, table=[['1', '19.0'], ['2', '19.0'], ['3', '19.0'], ['5', '26.1'], ['6', '29.0'], ['7', '29.1'], ['8', '29.0'], ['9', '28.5'], ['10', '28.0']], work=['through 8 to 10'], bad=[['1', '19.0'], ['3', '19.0'], ['2', '19.0'], ['5', '26.1'], ['6', '24.0'], ['7', '23.0']])
case(O, g, 'Time of mixing=2', {'DT at the mixing': '-8.80 \u00b0C'}, table=[['0', '20.0'], ['1', '20.0'], ['3', '14.0'], ['4', '12.0'], ['5', '12.4'], ['6', '12.8'], ['7', '13.2']], work=['through 4 to 7'])
case(E, g, 'Time of mixing=2.5', {'DT at the mixing': sf(62 - .8 * 2.5 - 22, 3, '\u00b0C')}, table=[['0.5', '22.0'], ['1.5', '22.0'], ['2.5', '22.0'], ['3.5', '59.2'], ['4.5', '58.4'], ['5.5', '57.6']])
case(O, g, 'Time of mixing=3', {'DT at the mixing': '6.00 \u00b0C'}, table=[['0', '21.0'], ['1', '21.0'], ['2', '21.0'], ['3', ''], ['4', '27.0'], ['5', '27.0'], ['6', '27.0']], miss=[['0', '21.0'], ['1', '21.0'], ['', '22.0']])
g = 'NMR Peak Areas'
case(E, g, '', {'Peak 1': '3 H, quartet', 'Peak 2': '2 H, triplet', 'Peak 3': '3 H, singlet'}, table=[['12.1', '3'], ['8.0', '2'], ['12.0', '0']], work=['The simplest ratio', 'n+1'], zero=[['0', '1'], ['4', '2']])
case(O, g, 'H in the=10', {'Peak 1': '3 H, triplet', 'Peak 2': '2 H, sextet', 'Peak 3': '2 H', 'Peak 4': '3 H'}, table=[['31', '2'], ['20', '5'], ['21', ''], ['30', '']], bad=[['31', '2'], ['31', '2'], ['31', '']])
case(O, g, '', {'Peak 1': '6 H, doublet', 'Peak 2': '1 H, septet'}, table=[['5.9', '1'], ['1.0', '6']], bad=[['1.0', '1.5'], ['2.0', '1']])
case(E, g, '', {'Peak 1': '9 H', 'Peak 2': '1 H'}, table=[['45', ''], ['5', '']], bad=[['-4', ''], ['5', '']])
case(E, g, 'H in the=6', {'Peak 1': '6 H, singlet'}, table=[['18', '0']], miss=[['', '3']])
case(O, g, '', {'Peak 1': '1 H, 10 peaks', 'Peak 2': '1 H, quintet'}, table=[['7', '9'], ['7.1', '4']], bad=[['1.0', ''], ['1.4', ''], ['1.9', '']])
g = 'Gas Chromatogram'
case(O, g, '', {'Peak 1': '60.0 %', 'Peak 2': '15.0 %', 'Peak 3': '25.0 %'}, table=[['24.0'], ['6.0'], ['10.0']], bad=[['24.0'], ['-6.0'], ['10.0']])
a = (152, 48.5, 310, 22.4)
case(O, g, '', {'Peak %d' % (i + 1): sf(100 * x / sum(a), 3, '%') for i, x in enumerate(a)}, table=[[str(x)] for x in a], work=['Total area=152+48.5+310+22.4=532.9'], zero=[['0'], ['0']])
case(O, g, '', {'Peak 1': '100 %'}, table=[['7.5']])
case(O, g, '', {'Peak 1': '0 %', 'Peak 2': '100 %'}, table=[['0'], ['3.0']])
case(O, g, '', {'Peak %d' % (i + 1): sf(100 * x / 21., 3, '%') for i, x in enumerate((1, 2, 3, 4, 5, 6))}, table=[[str(x)] for x in (1, 2, 3, 4, 5, 6)])
g = 'Formula from Ions'
def mr(**n): return '%.1f' % M(**n)
case(E, g, 'Positive=Al^3+; Negative=SO4^2-', {'Formula': 'Al2(SO4)3', 'Mr': mr(Al=2, S=3, O=12)}, work=['2x(+3)+3x(-2)=0'], miss='Positive=Al^3+')
case(O, g, 'Positive=Fe; Oxidation number=3; Negative=OH', {'Formula': 'Fe(OH)3', 'Mr': mr(Fe=1, O=3, H=3)}, work=['OH is taken as -1'], miss='Positive=Fe; Negative=OH', bad='Positive=Fe^2+; Oxidation number=3; Negative=OH')
case(O, g, 'Positive=NH4; Negative=CO3', {'Formula': '(NH4)2CO3', 'Mr': mr(N=2, H=8, C=1, O=3)}, bad='Positive=Cl^-; Negative=CO3')
case(E, g, 'Positive=Mg; Negative=N', {'Formula': 'Mg3N2', 'Mr': mr(Mg=3, N=2)}, bad='Positive=Mg; Negative=Ca')
case(B, g, 'Positive=Cu; Oxidation number=1; Negative=O', {'Formula': 'Cu2O', 'Mr': mr(Cu=2, O=1)}, zero='Oxidation number')
case(B, g, 'Positive=Ca; Negative=O', {'Formula': 'CaO', 'Mr': mr(Ca=1, O=1)})
case(B, g, 'Positive=Zn; Negative=NO3', {'Formula': 'Zn(NO3)2', 'Mr': mr(Zn=1, N=2, O=6)}, bad='Positive=Zn; Oxidation number=9; Negative=NO3')
case(B, g, 'Positive=Ca^2+; Negative=PO4^3-', {'Formula': 'Ca3(PO4)2', 'Mr': '%.1f' % (3 * 40.1 + 2 * 31 + 8 * 16)})
g = 'Ionisation Energies'                       # measured energies: the group is the periodic table's
def ie(b, el, group, *e, **more): case(b, g, '', {'Electrons in outer shell': str(group), 'Group': str(group) if group < 3 else '%d (%d of 18)' % (group % 8, group + 10)}, table=[[str(x)] for x in e], **more)
ie(E, 'Na', 1, 496, 4562, 6910, 9543, miss=[['496']])
ie(O, 'Mg', 2, 738, 1451, 7733, 10543, 13630, work=['7733}/{1451}=5.33 times', 'jump is after 2'], bad=[['738'], ['1451'], ['1400']])
ie(E, 'Al', 3, 578, 1817, 2745, 11577, 14842, 18379, 23326, 27465, 31853, 38473, 42647, 201266, work=['another jump is after 11', '5.30'], bad=[['579'], ['1979'], ['2963'], ['6180']])
ie(O, 'Si', 4, 787, 1577, 3232, 4356, 16091, 19805, zero=[['0'], ['1577'], ['3232']])
ie(O, 'P', 5, 1012, 1907, 2914, 4964, 6274, 21267, 25431, miss=[['1012'], ['1907'], ['2914'], ['4964'], ['6274']])
ie(E, 'S', 6, 1000, 2252, 3357, 4556, 7004, 8496, 27107, 31719)
ie(B, 'Cl', 7, 1251, 2298, 3822, 5159, 6542, 9362, 11018, 33604)
ie(B, 'Ar', 8, 1521, 2666, 3931, 5771, 7238, 8781, 11995, 13842, 40760)
g = 'Mass Spectrum of X2'
def x2(vals, iso, tab, **more):
    s, h = sum(iso.values()), {}
    for a, p in iso.items():
        for b, q in iso.items(): h[a + b] = h.get(a + b, 0) + p * q / s / s         # (both orders are in this sum)
    case(E, g, vals, {'Peak at m/z %d' % m: sf(100 * h[m] + 1e-9, 3, '%') for m in sorted(h)}, table=tab, **more)
x2('', {35: 75, 37: 25}, [['35', '75'], ['37', '25']], work=['35+37=72: 2x0.75x0.25=0.375', '9.00 : 6.00 : 1.00'], bad=[['35', '75'], ['37', '35']])
x2('Abundances=a ratio', {35: 3, 37: 1}, [['35', '3'], ['37', '1']], miss=[['35', '3'], ['37', '']], zero=[['35', '0'], ['37', '0']])
x2('', {79: 50.7, 81: 49.3}, [['79', '50.7'], ['81', '']], work=['100-50.7=49.3'], bad=[['79', '50.7'], ['79', '49.3']])
x2('', {24: 79, 25: 10, 26: 11}, [['24', '79.0'], ['25', '10.0'], ['26', '11.0']], work=['their heights are added'], bad=[['24', '79.0'], ['25', '-10.0'], ['26', '31.0']])
x2('', {19: 100}, [['19', '100']], miss=[['', '100']])
#--- (the new tools' cases go above this line)
#--- what the independent check found (December 2026): where [H+]=Ka[HA]/[A-] is no longer good, refusals, units --------
def exact(K, ha, a, v):
    """pH from the charge balance: ha mol of weak acid and a mol of its salt in v dm3, halved until it fits"""
    lo, hi = 0., 14.
    for _ in range(200):
        p = (lo + hi) / 2
        h = 10 ** -p
        if h + a / v > (ha + a) / v * K / (K + h) + 1e-14 / h: lo = p
        else: hi = p
    return lo
usual = lambda K, ha, a: -log10(K * ha / a)
K, ha = 3.98e-3, .150 * .0200                   # 1.50, then 12.5 (half-way) cm3 of 0.120 added to 20.0 cm3 of 0.150
near, start = exact(K, ha / 2, ha / 2, .0325), exact(K, ha, 0, .0200)
assert usual(K, ha - 1.8e-4, 1.8e-4) < exact(K, ha - 1.8e-4, 1.8e-4, .0215) - .2 and abs(near - usual(K, 1, 1)) < .2      # the first is too far off, the second not
a, g = 'Acid=Weak; Conc. of acid=0.150; Volume of acid=20.0; Ka=3.98e-3; Conc. of base=0.120', 'Titration Curve'
case(B, g, a + '; Volume added=1.50', {'pH': sf(exact(K, ha - 1.8e-4, 1.8e-4, .0215), -2)}, work=["isn't small beside"])
case(B, g, a + '; Volume added=12.5', {'pH': sf(usual(K, 1, 1), -2)}, work=['Without the approximation pH=%.2f' % near, 'A poor approximation'])
case(B, g, a, {'Volume at equivalence': sf(ha / .120 * 1000, 3, 'cm3'), 'pH at the start': sf(-log10(sqrt(K * .150)), -2), 'pH at half-equivalence': sf(-log10(K), -2)},
     work=['Without the approximation pH=%.2f' % start, 'Without the approximation pH=%.2f' % near])
a, g = 'Ka=3.98e-3; Conc. of weak acid=0.150; Volume of acid=20.0; Conc. of alkali=0.120; Its volume=', 'Buffer'
case(B, g, a + '1.50', {'pH': sf(exact(K, ha - 1.8e-4, 1.8e-4, .0215), -2)})
case(B, g, a + '12.5', {'pH': sf(usual(K, 1, 1), -2)}, work=['Without the approximation pH=%.2f' % near], bad='Ka=3.98e-3; pH=1.80; Conc. of weak acid=0.0200; Conc. of salt=0.0200; Total volume=100')
h = 10 ** -6.70                                 # [A-] is [H+] less what the water gives
case(B, 'Weak Acid: Ka, pH', 'pH=6.70; Concentration=0.00200', {'Ka': sf(h * (h - 1e-14 / h) / .00200, 3, 'mol dm-3')}, bad='pH=7.60; Concentration=0.0300')
case(E, 'Arrhenius Equation', 'Rate constant k=4.10e-4 dm3 mol-1 s-1; Activation=71.5; Temperature=320', {'Constant A': sf(4.10e-4 * exp(71500 / 8.31 / 320), 3, 'dm3 mol-1 s-1')})
case(O, 'Arrhenius Equation', 'Pre-exp. A=6.20e8 dm3 mol-1 s-1; Activation=71.5; Temperature=320', {'Rate constant k': sf(6.20e8 * exp(-71500 / 8.314 / 320), 3, 'dm3 mol-1 s-1')})
a = 'k at temperature 1=3.20e-4; Temperature 1=300; k at temperature 2=1.50e-3; Temperature 2=318'
case(O, 'Arrhenius: Two k', a, {'Activation energy Ea': sf(8.314 * log(1.50e-3 / 3.20e-4) / (1 / 300 - 1 / 318) / 1000, 3, 'kJ mol-1')}, bad=a + '; Activation=95.0')
case(O, 'Mean Titre', '', {'Mean titre': sf((22.40 + 22.50) / 2, 4, 'cm3')}, table=[['', '', '22.40'], ['', '', '22.50']], bad=[['22.75', '0.25', '22.80'], ['', '', '22.50']])
case(B, 'Protons and Electrons', 'or symbol=PbI2', {'Protons': str(82 + 2 * 53)}, bad='Atomic=119')         # (more than 118 in a formula is right)
g = 'Ionisation Energies'
ie(B, 'B', 3, 801, 2427, 3660, 25026, bad=[['801'], [''], ['3660'], ['25026']], miss=[[''], ['2427'], ['3660'], ['25026']])
case(B, '% Uncertainty', 'Value measured=18.20; Accepted=18.72', {'Percentage error': sf(100 * (18.72 - 18.20) / 18.72, 4, '%')}, work=['{difference}/{accepted value}', '{18.72-18.2}/{18.72}'])

#--- What two papers sat with the tools had no tool or no row for ------------------------------------------------------
# a fuel: the energy per gram is -DcH/Mr, per dm3 that times the density
g, etoh, a = 'Energy from a Fuel', M(C=2, H=6, O=1), 'Mr of the fuel=C2H5OH; Enthalpy of combustion=-1367'
case(B, g, a + '; Density=0.789', {'Energy per gram': sf(1367 / etoh, 4, 'kJ g-1'), 'Energy per dm3': sf(1367 / etoh * 789, 3, 'kJ dm-3')}, miss='Mr of the fuel=C2H5OH',
     bad='Mr of the fuel=C2H5OH; Enthalpy of combustion=1367; Density=0.789', unit=a + '; Density=789 kg m-3', zero='Density')
case(B, g, a + '; Density=0.789; Energy per dm3=? MJ dm-3', {'Energy per dm3': sf(1367 / etoh * .789, 3, 'MJ dm-3')})
n = 25.0 / M(C=8, H=18)
case(B, g, 'Mass of fuel=25.0; Mr of the fuel=C8H18; Enthalpy of combustion=-5470', {'Moles of fuel': sf(n, 3, 'mol'), 'Energy released': sf(n * 5470, 3, 'kJ'), 'Energy per gram': sf(n * 5470 / 25, 3, 'kJ g-1')}, zero='Mass of fuel')
case(B, g, 'Mass of fuel=0.750; Mr of the fuel=C3H7OH; Energy released=25.2', {'Enthalpy of combustion': sf(-25.2 / (.750 / M(C=3, H=8, O=1)), 3, 'kJ mol-1'), 'Energy per gram': sf(25.2 / .750, 3, 'kJ g-1')}, work=['=-2016'])
n = 5000 / 726
case(B, g, 'Energy released=5.00 MJ; Mr of the fuel=CH3OH; Density=0.792; Enthalpy of combustion=-726', {'Mass of fuel': sf(n * M(C=1, H=4, O=1), 3, 'g'), 'Volume of fuel': sf(n * M(C=1, H=4, O=1) / .792, 3, 'cm3'), 'Moles of fuel': sf(n, 3, 'mol')})
case(B, g, 'Energy per gram=55.6; Enthalpy of combustion=-890', {'Mr of the fuel': sf(890 / 55.6, 3)})
case(B, g, 'Energy per dm3=27.6 MJ dm-3; Energy per gram=29.7', {'Density of fuel': sf(27600 / 29.7 / 1000, 3, 'g cm-3')})
case(B, g, 'Moles of fuel=1.00; Volume of fuel=24.0 dm3; Enthalpy of combustion=-890', {'Energy released': sf(890, 3, 'kJ'), 'Energy per dm3': sf(890 / 24, 3, 'kJ dm-3')})       # a gas
case(B, g, 'Volume of fuel=1.50 dm3; Energy per dm3=33.7 MJ dm-3', {'Energy released': sf(1.50 * 33700, 3, 'kJ')})
# a polymer: n of each monomer, a molecule lost at each of the x n-1 links
def chain(n, monomers, lost=18.0): return n * sum(monomers) - (len(monomers) * n - 1) * lost
def longest(P, monomers, lost=18.0): return max(n for n in range(1, 9999) if chain(n, monomers, lost) <= P + 1e-6)
g, gly = 'Mr of a Polymer', M(N=1, H=5, C=2, O=2)
hd, ad = M(N=2, H=16, C=6), M(C=6, H=10, O=4)
case(B, g, 'It is made by=addition; Mr of the monomer=C2H4; Repeat units=500', {'Mr of the polymer': '%.0f' % (500 * M(C=2, H=4))}, miss='It is made by=addition; Mr of the monomer=C2H4', zero='Repeat units', bad='Mr of the monomer=C2H4; Repeat units=500; Mr of the polymer=14000')
case(B, g, 'It is made by=addition; Mr of the monomer=C3H6; Mr of the polymer=1.20e5', {'Repeat units n': '%.0f' % (1.2e5 / M(C=3, H=6))}, work=['=2857.1'], bad='It is made by=addition; Mr of the monomer=C3H6; Mr of the polymer=30')
case(B, g, 'It is made by=addition; Repeat units=1000; Mr of the polymer=62500', {'Mr of the monomer': '62.5'})
c = 'It is made by=condensation; '
case(B, g, c + 'Mr of the monomer=NH2CH2COOH; Repeat units=50', {'Mr of the polymer': '%.0f' % chain(50, [gly]), 'Molecules lost': '49'}, work=['n-1=49', '50x75-49x18=2868'], zero='Repeat units')
case(B, g, c + 'Mr of the monomer=75.0; Mr of the polymer=5718', {'Repeat units n': '%d' % longest(5718, [75]), 'Molecules lost': '99'}, work=['={5700}/{57}=100'], bad=c + 'Mr of the monomer=17; Mr of the polymer=5718')
case(B, g, c + 'Repeat units=80; Mr of the polymer=9058', {'Mr of the monomer': '%.1f' % ((9058 + 79 * 18) / 80)})
case(B, g, c + 'Mr of the monomer=NH2CH2COOH; Mr of the polymer=1000', {'Repeat units n': '17'}, work=['n is 17.23'])        # 982/57
c = 'It is made by=condensation of 2; '
case(B, g, c + 'Mr of the monomer=H2N(CH2)6NH2; Mr of 2nd=HOOC(CH2)4COOH; Repeat units=100', {'Mr of the polymer': '%.0f' % chain(100, [hd, ad]), 'Molecules lost': '199'}, work=['2n-1=199'], miss=c + 'Mr of the monomer=116; Repeat units=100')
case(B, g, c + 'Mr of the monomer=116; Mr of 2nd=146; Mr of the polymer=45218', {'Repeat units n': '%d' % longest(45218, [116, 146]), 'Molecules lost': '399'}, work=['=226'])
case(B, g, c + 'Mr of the monomer=116; Mr of 2nd=183; Mr of molecule lost=HCl; Repeat units=20', {'Mr of the polymer': '%.1f' % chain(20, [116, 183], M(H=1, Cl=1)), 'Molecules lost': '39'})
case(B, g, c + 'Mr of the monomer=116; Repeat units=30; Mr of the polymer=6798', {'Mr of 2nd monomer': '%.1f' % ((6798 + 59 * 18) / 30 - 116)}, bad=c + 'Mr of the monomer=1160; Repeat units=30; Mr of the polymer=6798')
# a complex: every a and b tried, the nearest first; the Mr to half of its last figure, 0.3 for the Ar
Ar.update(Cr=52.0, Co=58.9, Ni=58.7)
def fits(Mr, metal, one, two=(None, 0), bonds=None, each=(1, 1), rest=('', 0), half=.05):
    f = []
    for a in range(1, 13):
        for b in range(1, 13) if two[0] else [0]:
            k, m = a * each[0] + b * each[1], Ar[metal] + a * one[1] + b * two[1] + rest[1]
            if (k == bonds if bonds else k <= 12) and abs(m - Mr) <= half + .3: f.append((abs(m - Mr), metal + ''.join(q + (str(c) if c > 1 else '') for q, c in ((one[0], a), (two[0], b)) if c) + rest[0]))
    return {('Formula %d' % i if i > 1 else 'Formula'): t for i, (_, t) in enumerate(sorted(f), 1)}
nh3, h2o, cl, g, a = ('(NH3)', M(N=1, H=3)), ('(H2O)', 18), ('Cl', Ar['Cl']), 'Formula of a Complex', 'Mr of all of it='
case(B, g, a + '191; Metal=Cr; Ligand 1=NH3; Ligand 2=Cl; Coordination=6', fits(191, 'Cr', nh3, cl, 6, half=.5), work=['=191'], miss=a + '191; Metal=Cr', bad=a + '300; Metal=Cr; Ligand 1=NH3; Ligand 2=Cl; Coordination=6', zero='Mr of all of it')
case(B, g, 'or its mass=0.4485; and its moles=2.50e-3; Metal=Co; Ligand 1=NH3; Ligand 2=Cl; Coordination=6', {'Mr': sf(.4485 / 2.5e-3, 3), **fits(.4485 / 2.5e-3, 'Co', nh3, cl, 6, half=1)})
case(B, g, a + '249.9; Metal=Co; Ligand 1=H2NCH2CH2NH2; Ligand 2=Cl^-; Coordination=6; Bonds from ligand 1=2', fits(249.9, 'Co', ('(H2NCH2CH2NH2)', M(C=2, H=8, N=2)), cl, 6, (2, 1)))
case(B, g, a + '263.6; Metal=Cu; Ligand 1=NH3; Ligand 2=H2O; Rest=SO4; Coordination=6', fits(263.6, 'Cu', nh3, h2o, 6, rest=('SO4', M(S=1, O=4))))
case(B, g, a + '170.7; Metal=Ni; Ligand 1=CO', fits(170.7, 'Ni', ('(CO)', 28)), work=['up to 12 bonds'], bad=a + '50; Metal=Ni; Ligand 1=CO')
case(B, g, a + '168.4; Metal=Cu; Ligand 1=H2O; Ligand 2=NH3; Coordination=6', fits(168.4, 'Cu', h2o, nh3, 6), work=['3x18'], bad=a + '168; Metal=63.5; Ligand 1=H2O; Ligand 2=NH3; Coordination=6')
case(B, g, a + '168; Metal=Cu; Ligand 1=H2O; Ligand 2=NH3; Coordination=6', fits(167.999, 'Cu', h2o, nh3, 6, half=.5), work=['2 formulas fit'])       # 167.5 and 168.5
# tablets
n = .100 * .02250 * 250 / 25.0
case(B, 'Titration', 'Conc. in burette=0.100; Titre=22.50; Burette in=1; Sample in=1; Volume of sample=25.0; Made up to=250; Mr of the substance=C9H8O4; Tablets=8', {'Mass of the substance': sf(n * M(C=9, H=8, O=4), 3, 'g'), 'Mass in one tablet': sf(n * M(C=9, H=8, O=4) / 8 * 1000, 3, 'mg')}, zero='Tablets')
case(B, 'Titration', 'Conc. in burette=0.0200; Titre=18.40; Burette in=1; Sample in=5; Mr of the substance=Fe; Tablets=2; Mass in one tablet=? g', {'Mass in one tablet': sf(.0200 * .01840 * 5 * Ar['Fe'] / 2, 3, 'g')})
case(B, 'Titration', 'Conc. in burette=0.100; Burette in=1; Sample in=2; Mr of the substance=100.1; Tablets=1; Mass in one tablet=500', {'Titre': sf(.500 / 100.1 / 2 / .100 * 1000, 3, 'cm3')})
a = 'The graph is=Use two; 1/T at point 1=3.10e-3; ln k at point 1=-4.20; 1/T at point 2=%s; ln k at point 2=-6.40'
case(B, 'ln k Graph: Gradient', a % '3.30e-3', {'Gradient': sf((-6.40 + 4.20) / (3.30e-3 - 3.10e-3), 3, 'K')}, bad=a % '3.10e-3')
a = 'Reacting Mass, Yield'
case(B, a, 'Mass of reactant=4.86; Mr of reactant=Mg; Reactant in=2; Product in=1', {'Moles of reactant': sf(4.86 / Ar['Mg'], 3, 'mol'), 'Moles of product': sf(4.86 / Ar['Mg'] / 2, 3, 'mol')}, zero='Mass of reactant')
n = 10.6 / M(Na=2, C=1, O=3)
case(B, a, 'Mass of reactant=10.6; Mr of reactant=Na2CO3; Reactant in=1; Product in=2; Mr of product=NaCl', {'Moles of product': sf(2 * n, 3, 'mol'), 'Mass of product': sf(2 * n * M(Na=1, Cl=1), 3, 'g')})
for b, g in (E, 'Calorimetry Q=mcDT'), (O, 'Calorimetry q=mcDT'): case(b, g, 'Mass heated=50.0; Change=6.70; or volume of sol=25.0; and its conc=1.00', {'Heat gained': sf(50 * SHC * 6.70 / 1000, 3, 'kJ'), 'Enthalpy change': sf(-50 * SHC * 6.70 / 1000 / .0250, 3, 'kJ mol-1')}, work=['Neutralisation: choose water formed'], zero='and its conc')
# a fraction in the equation, the unit to the power 1/2; one value for the reaction; a sum's decimals; a gradient's unit
case(B, 'Kp', 'Pressures=atm; The table=partial', {'Kp': sf(90 / (12 * sqrt(26)), 3, 'atm-1/2')}, table=[['1', '', '12.0'], ['1/2', '', '26.0'], ['1', '', '90.0']], work=['as typed'])
case(B, 'Kc', 'Volume=5.00', {'Kc': sf(.8 / 5 / (sqrt((2 - .4) / 5) * ((3 - 1.2) / 5) ** 1.5), 3, 'dm3 mol-1')}, table=[['1/2', '2.00', ''], ['3/2', '3.00', ''], ['1', '0', '0.800']])
case(B, 'Kc', 'The table is in=mol dm', {'Kc': sf(.1 / (.4 * sqrt(.05)), 3, 'dm3/2 mol-1/2')}, table=[['1', '', '0.400'], ['1/2', '', '0.0500'], ['1', '', '0.100']])
case(B, 'Gibbs from a Table', 'or DH=91.6; Temperature=298', {'DG': '%.1f kJ mol-1' % (91.6 - 298 * (345.8 - 130.7) / 1000)}, table=[[R, '1', '', '130.7'], [P, '1', '', '345.8']])
case(B, 'Relative Atomic Mass', 'Abundances=Percent; Relative atomic mass=55.91', {'Abundance': '%.2f %%' % (100 - 5.85 - 91.75 - .28)}, table=[['54', '5.85'], ['56', '91.75'], ['57', ''], ['58', '0.28']])
case(B, 'Rate from a Graph', 'What is=something; Time at point 1=1.50 min; Value at point 1=0.640; Time at point 2=9.50 min; Value at point 2=0.160; Rate=? min-1', {'Gradient of tangent': sf((.160 - .640) / 8, 3, 'min-1'), 'Rate': sf(.480 / 8, 3, 'min-1')})

#--- 3 figures at least, in the forms whose rows are AQA's ------------------------------------------------------------
n = 95000 * 1.2e-3 / RG[E] / 290
case(E, 'Ideal Gas pV=nRT', 'Pressure=95; Volume=1.2; Temperature=290', {'Moles of gas': sf(n, 2, 'mol')}, zero='Temperature', bad='Pressure=95; Volume=-1.2; Temperature=290')
case(E, 'Ideal Gas pV=nRT', 'Pressure=110; Moles of gas=0.040; Temperature=20 \u00b0C', {'Volume of gas': sf(.040 * RG[E] * 293 / 110000 * 1000, 2, 'dm3')}, miss='Pressure=110; Moles of gas=0.040')
g, na = 'Empirical Formula', M(Na=2, C=1, O=3)
x = (1.7 / 18) / (1.0 / na)
case(B, g, '', {'x in salt.xH2O': sf(x, 2), 'Formula': 'Na2CO3.10H2O'}, table=[['Na2CO3', '1.0'], ['H2O', '1.7']])
case(B, g, '', {'Empirical formula': 'CH2O'}, table=[['C', '40.0'], ['H', '6.7'], ['O', '53.3']], bad=[['C', '40.0'], ['H', '-6.7'], ['O', '53.3']])
g = 'Overall Yield'
case(B, g, 'Yield of step 1=65; Yield of step 2=40', {'Overall yield': sf(.65 * .40 * 100, 2, '%')}, bad='Yield of step 1=165; Yield of step 2=40')
case(B, g, 'Yield of step 1=65; Yield of step 2=40; Yield of step 3=85', {'Overall yield': sf(.65 * .40 * .85 * 100, 2, '%')}, zero='Yield of step 2')
case(B, g, 'Yield of step 1=75; Overall=33', {'Yield of step 2': sf(33 / .75, 2, '%')}, bad='Yield of step 1=30; Overall=45')
# sums: whole numbers in the table, and still 3 figures
case(B, 'Hess: Formation Data', '', {'DH of the reaction': sf(-242 - 111 + 394, 2, 'kJ mol-1')}, table=[[R, '1', '-394'], [R, '1', '0'], [P, '1', '-111'], [P, '1', '-242']], miss=[[R, '1', '-394'], [P, '1', '']])
case(B, 'Hess: Formation Data', 'DH=-41', {'DfH': sf(-41 + (-111 - 242), 3, 'kJ mol-1')}, table=[[R, '1', '-111'], [R, '1', '-242'], [P, '1', '']])
case(B, 'Hess: Combustion Data', '', {'DH of the reaction': sf(-1411 - 286 + 1561, 3, 'kJ mol-1')}, table=[[R, '1', '-1411'], [R, '1', '-286'], [P, '1', '-1561']], bad=[[R, '1', ''], [R, '1', ''], [P, '1', '-1561']])
case(B, 'Hess: Combustion Data', '', {'DH of the reaction': sf(-394 - 2 * 286 + 890 + 0, 2, 'kJ mol-1')}, table=[[R, '1', '-394'], [R, '2', '-286'], [P, '1', '-890']])
case(B, 'Hess: Same Products', '', {'DH of the reaction': sf(-84 + 71, 2, 'kJ mol-1')}, table=[[R, '1', '-84'], [P, '1', '-71']], miss=[[R, '1', ''], [P, '1', '']])
case(B, 'Hess: Same Products', 'DH=8.5', {'Its enthalpy change': sf(-62.0 - 8.5, 3, 'kJ mol-1')}, table=[[R, '1', '-62.0'], [P, '1', '']])
case(B, 'Rf Value', 'Distance of the spot=2.7; Distance of solvent=7.5', {'Rf': sf(2.7 / 7.5, 2)}, bad='Distance of the spot=8.7; Distance of solvent=7.5', zero='Distance of the spot')
case(B, 'Rf Value', 'Rf=0.62; Distance of solvent=9.0', {'Distance of the spot': sf(.62 * 9.0, 2, 'cm')})
case(O, 'Kw of Pure Water', 'Kw=5.5e-14', {'pH': sf(-log10(sqrt(5.5e-14)), -2), '[H+] (=[OH-])': sf(sqrt(5.5e-14), 2, 'mol dm-3')}, zero='Kw')
case(O, 'Kw of Pure Water', 'pH=6.70', {'Kw': sf(10 ** -13.40, 3, 'mol2 dm-6')})

def key(c): return c[0], c[1], str(c[3].get('table')), str(c[3]['board'])
if __name__ == '__main__':
    lines = [' (%r, %r, %r, dict(%s)),' % (f, v, w, ', '.join('%s=%r' % x for x in d.items() if x[1] != [])) for f, v, w, d in W]
    if '-w' in sys.argv: print('\n'.join(lines)); sys.exit()
    from sci_chem_cases import CASES
    have = {key(c): c for c in CASES if 'board' in c[3]}
    mine = {key(c): c for c in W}
    bad = [k for k in have if k not in mine] + [k for k in mine if k not in have or have[k][2] != mine[k][2]]
    for k in bad: print('NOT THE SAME:', k, 'cases:', have.get(k, ['', '', None])[2], 'worked out:', mine.get(k, ['', '', None])[2])
    print('passed %d of %d' % (len(set(have) | set(mine)) - len(set(bad)), len(set(have) | set(mine))))
