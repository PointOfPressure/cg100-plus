"""Chemistry's cases for scitest.py. One tuple a case:
    (form, values, what must be in the result {answer: 'as shown'}, more)
values: 'Field=value unit; ...' with a field's first letters; more: table=, work=[lines the working must have], zero=/miss=/bad=
(a field, or a whole other list of values) that must give a message and no number, unit=(values in other units: same answer).
Expected values are from mark schemes or worked by hand (the arithmetic is beside them), never from the forms."""
SUBJECT = 'Chemistry'
OPTIONS = True
R, P = 'R', 'P'
CASES = [
 # forms that had few cases: the values are from scipy, or from a sum outside the form (hunt of December)
 ('Hess: Same Products', '', {'DH of the reaction': '-229.0 kJ mol-1'}, dict(table=[['R', '2', '-145.0'], ['R', '1', '-130.0'], ['P', '1', '-191.0']])),
 ('Hess: Same Products', '', {'DH of the reaction': '9.4 kJ mol-1'}, dict(table=[['R', '1', '-105.0'], ['R', '1', '-28.6'], ['P', '1', '-143.0']])),
 ('Hess: Same Products', '', {'DH of the reaction': '-75.8 kJ mol-1'}, dict(table=[['R', '2', '-14.3'], ['R', '1', '-55.1'], ['P', '1', '-7.89']])),
 ('Hess: Same Products', '', {'DH of the reaction': '-52.0 kJ mol-1'}, dict(table=[['R', '1', '-10.1'], ['R', '1', '-82.0'], ['P', '1', '-40.1']])),
 ('Hess: Same Products', '', {'DH of the reaction': '34.5 kJ mol-1'}, dict(table=[['R', '2', '5.26'], ['R', '1', '-109.0'], ['P', '1', '-133.0']])),
 ('Mole Fraction', 'Total pressure=223.0', {'Mole fraction of A': '0.287', 'Mole fraction of B': '0.699', 'Mole fraction of C': '0.0144', 'Partial pressure of A': '63.9 kPa', 'Partial pressure of B': '156 kPa', 'Partial pressure of C': '3.21 kPa'}, dict(table=[['2.03', '', ''], ['4.95', '', ''], ['0.102', '', '']])),
 ('Mole Fraction', 'Total pressure=439.0', {'Mole fraction of A': '0.379', 'Mole fraction of B': '0.233', 'Mole fraction of C': '0.388', 'Partial pressure of A': '166 kPa', 'Partial pressure of B': '102 kPa', 'Partial pressure of C': '170 kPa'}, dict(table=[['4.88', '', ''], ['3.0', '', ''], ['4.99', '', '']])),
 ('Mole Fraction', 'Total pressure=58.8', {'Mole fraction of A': '0.113', 'Mole fraction of B': '0.550', 'Mole fraction of C': '0.337', 'Partial pressure of A': '6.63 kPa', 'Partial pressure of B': '32.4 kPa', 'Partial pressure of C': '19.8 kPa'}, dict(table=[['1.02', '', ''], ['4.98', '', ''], ['3.05', '', '']])),
 ('Mole Fraction', 'Total pressure=310.0', {'Mole fraction of A': '0.0905', 'Mole fraction of B': '0.242', 'Mole fraction of C': '0.668', 'Partial pressure of A': '28.0 kPa', 'Partial pressure of B': '74.9 kPa', 'Partial pressure of C': '207 kPa'}, dict(table=[['0.306', '', ''], ['0.817', '', ''], ['2.26', '', '']])),
 ('Mole Fraction', 'Total pressure=54.3', {'Mole fraction of A': '0.334', 'Mole fraction of B': '0.451', 'Mole fraction of C': '0.215', 'Partial pressure of A': '18.1 kPa', 'Partial pressure of B': '24.5 kPa', 'Partial pressure of C': '11.7 kPa'}, dict(table=[['3.09', '', ''], ['4.17', '', ''], ['1.99', '', '']])),
 ('ln k Graph: Data', '', {'Activation energy Ea': '102 kJ mol-1'}, dict(table=[['300', '3.881e-09'], ['310', '1.453e-08'], ['320', '5.006e-08']])),
 ('ln k Graph: Data', '', {'Activation energy Ea': '55.5 kJ mol-1'}, dict(table=[['300', '4.871e+00'], ['310', '9.989e+00'], ['320', '1.958e+01'], ['330', '3.686e+01']])),
 ('ln k Graph: Data', '', {'Activation energy Ea': '95.0 kJ mol-1'}, dict(table=[['300', '9.085e-07'], ['310', '3.106e-06'], ['320', '9.833e-06']])),
 ('ln k Graph: Data', '', {'Activation energy Ea': '68.4 kJ mol-1'}, dict(table=[['300', '7.529e-02'], ['310', '1.824e-01'], ['320', '4.183e-01'], ['330', '9.120e-01']])),
 ('ln k Graph: Data', '', {'Activation energy Ea': '48.4 kJ mol-1'}, dict(table=[['300', '2.706e+02'], ['310', '5.062e+02'], ['320', '9.106e+02']])),
 ('K of Another Equation', 'K given=2.5; Its unit=none; The new=the same; with its=3', {'New K': '16'}, {}),
 ('K of Another Equation', 'K given=0.36; Its unit=none; The new=the same; with its=0.5', {'New K': '0.60'}, {}),
 ('K of Another Equation', 'K given=7200; Its unit=none; The new=rev; with its=1', {'New K': '1.39x10-4'}, {}),
 ('K of Another Equation', 'K given=4.41; Its unit=none; The new=rev; with its=0.5', {'New K': '0.476'}, {}),
 ('K of Another Equation', 'K given=0.125; Its unit=none; The new=rev; with its=2', {'New K': '64.0'}, {}),
 ('Reacting Gas Volumes', 'Not a gas=none', {'Volume of A left': '22.7 cm3', 'Volume of B left': '0 cm3', 'Volume of C formed': '24.7 cm3', 'Volume of D formed': '33.0 cm3', 'Total gas after': '80.3 cm3'}, dict(table=[['1', '30.9'], ['5', '41.2'], ['3', ''], ['4', '']])),
 ('Reacting Gas Volumes', 'Not a gas=none', {'Volume of A left': '0 cm3', 'Volume of B left': '57.7 cm3', 'Volume of C formed': '53.1 cm3', 'Total gas after': '111 cm3'}, dict(table=[['2', '53.1'], ['1', '84.2'], ['2', '']])),
 ('Reacting Gas Volumes', 'Not a gas=none', {'Volume of A left': '0 cm3', 'Volume of B left': '32.3 cm3', 'Volume of C formed': '35.4 cm3', 'Total gas after': '67.7 cm3'}, dict(table=[['1', '17.7'], ['3', '85.4'], ['2', '']])),
 ('Reacting Gas Volumes', 'Not a gas=none', {'Volume of A left': '0 cm3', 'Volume of B left': '73.9 cm3', 'Volume of C formed': '17.0 cm3', 'Volume of D formed': '25.5 cm3', 'Total gas after': '116 cm3'}, dict(table=[['4', '17.0'], ['5', '95.1'], ['4', ''], ['6', '']])),
 ('Reacting Gas Volumes', 'Not a gas=none', {'Volume of A left': '0 cm3', 'Volume of B left': '54.8 cm3', 'Volume of C formed': '40.1 cm3', 'Volume of D formed': '80.2 cm3', 'Total gas after': '175 cm3'}, dict(table=[['1', '40.1'], ['2', '135.0'], ['1', ''], ['2', '']])),
 ('Kc', 'Table in terms=x mol of B', {'A at equilibrium': 'x/2-0.5 mol', 'B at equilibrium': 'x mol', 'C at equilibrium': '1.5-x/2 mol'}, dict(table=[['1', '1', ''], ['2', '3', ''], ['1', '0', ''], ['', '', ''], ['', '', '']])),
 ('Kc', 'Table in terms=x mol of B', {'A at equilibrium': '1+2x/3 mol', 'B at equilibrium': 'x mol', 'C at equilibrium': '1-x/3 mol', 'D at equilibrium': '0.5-x/3 mol'}, dict(table=[['2', '2.0', ''], ['3', '1.5', ''], ['1', '0.5', ''], ['1', '0', ''], ['', '', '']])),
 ('Kc', 'Table in terms=x mol of B', {'A at equilibrium': '0.4+x mol', 'B at equilibrium': 'x mol', 'C at equilibrium': '0.8-2x mol'}, dict(table=[['1', '0.8', ''], ['1', '0.4', ''], ['2', '0', ''], ['', '', ''], ['', '', '']])),
 ('Kc', 'Table in terms=x mol of B', {'A at equilibrium': '3x-2 mol', 'B at equilibrium': 'x mol', 'D at equilibrium': '4-2x mol'}, dict(table=[['3', '4', ''], ['1', '2', ''], ['', '', ''], ['2', '0', ''], ['', '', '']])),
 ('Kc', 'Table in terms=x mol of B', {'A at equilibrium': 'x/4-0.25 mol', 'B at equilibrium': 'x mol', 'C at equilibrium': '1.25-x/4 mol', 'D at equilibrium': '2.5-x/2 mol'}, dict(table=[['1', '1', ''], ['4', '5', ''], ['1', '0', ''], ['2', '0', ''], ['', '', '']])),
 ('Kc', 'Table in terms=x mol of D', {'A at equilibrium': '1.6-2x mol', 'C at equilibrium': 'x mol', 'D at equilibrium': 'x mol'}, dict(table=[['2', '1.6', ''], ['', '', ''], ['1', '0', ''], ['1', '0', ''], ['', '', '']])),
 ('Kc', 'Table in terms=x mol of D', {'A at equilibrium': '1-x/2 mol', 'B at equilibrium': '2-x/2 mol', 'C at equilibrium': 'x/2 mol', 'D at equilibrium': 'x mol'}, dict(table=[['1', '1', ''], ['1', '2', ''], ['1', '0', ''], ['2', '0', ''], ['', '', '']])),
 ('Kc', 'Table in terms=x mol of D', {'A at equilibrium': '2.1-x mol', 'B at equilibrium': '2.2-2x mol', 'C at equilibrium': '3x-0.3 mol', 'D at equilibrium': 'x mol'}, dict(table=[['1', '2', ''], ['2', '2', ''], ['3', '0', ''], ['1', '0.1', ''], ['', '', '']])),
 ('Kc', 'Table in terms=x mol of D', {'A at equilibrium': '1-2x mol', 'B at equilibrium': '1-x/2 mol', 'C at equilibrium': 'x mol', 'D at equilibrium': 'x mol'}, dict(table=[['4', '1', ''], ['1', '1', ''], ['2', '0', ''], ['2', '0', ''], ['', '', '']])),
 ('Kc', 'Table in terms=x mol of D', {'A at equilibrium': '1.2-x/3 mol', 'C at equilibrium': 'x/3 mol', 'D at equilibrium': 'x mol'}, dict(table=[['1', '1.2', ''], ['', '', ''], ['1', '0', ''], ['3', '0', ''], ['', '', '']])),
 ('Kc', 'Table in terms=x mol of E', {'A at equilibrium': '1-x mol', 'C at equilibrium': '3x mol', 'E at equilibrium': 'x mol'}, dict(table=[['1', '1', ''], ['', '', ''], ['3', '0', ''], ['', '', ''], ['1', '0', '']])),
 ('Kc', 'Table in terms=x mol of E', {'A at equilibrium': '1-2x mol', 'B at equilibrium': '1-x mol', 'C at equilibrium': 'x mol', 'E at equilibrium': 'x mol'}, dict(table=[['2', '1', ''], ['1', '1', ''], ['1', '0', ''], ['', '', ''], ['1', '0', '']])),
 ('Kc', 'Table in terms=x mol of E', {'A at equilibrium': '2-x/2 mol', 'B at equilibrium': '3-x/2 mol', 'C at equilibrium': 'x/2 mol', 'D at equilibrium': 'x/2 mol', 'E at equilibrium': 'x mol'}, dict(table=[['1', '2', ''], ['1', '3', ''], ['1', '0', ''], ['1', '0', ''], ['2', '0', '']])),
 ('Kc', 'Table in terms=x mol of E', {'A at equilibrium': '2.1-3x mol', 'C at equilibrium': 'x-0.2 mol', 'D at equilibrium': 'x-0.2 mol', 'E at equilibrium': 'x mol'}, dict(table=[['3', '1.5', ''], ['', '', ''], ['1', '0', ''], ['1', '0', ''], ['1', '0.2', '']])),
 ('Kc', 'Table in terms=x mol of E', {'A at equilibrium': '1-x/3 mol', 'B at equilibrium': '1-2x/3 mol', 'C at equilibrium': '2x/3 mol', 'D at equilibrium': 'x/3 mol', 'E at equilibrium': 'x mol'}, dict(table=[['1', '1', ''], ['2', '1', ''], ['2', '0', ''], ['1', '0', ''], ['3', '0', '']])),
 ('Kp', 'Table in terms=x mol of B', {'A at equilibrium': 'x/2-0.5 mol', 'B at equilibrium': 'x mol', 'C at equilibrium': '1.5-x/2 mol'}, dict(table=[['1', '1', ''], ['2', '3', ''], ['1', '0', ''], ['', '', ''], ['', '', '']])),
 ('Kp', 'Table in terms=x mol of B', {'A at equilibrium': '1+2x/3 mol', 'B at equilibrium': 'x mol', 'C at equilibrium': '1-x/3 mol', 'D at equilibrium': '0.5-x/3 mol'}, dict(table=[['2', '2.0', ''], ['3', '1.5', ''], ['1', '0.5', ''], ['1', '0', ''], ['', '', '']])),
 ('Kp', 'Table in terms=x mol of B', {'A at equilibrium': '0.4+x mol', 'B at equilibrium': 'x mol', 'C at equilibrium': '0.8-2x mol'}, dict(table=[['1', '0.8', ''], ['1', '0.4', ''], ['2', '0', ''], ['', '', ''], ['', '', '']])),
 ('Kp', 'Table in terms=x mol of B', {'A at equilibrium': '3x-2 mol', 'B at equilibrium': 'x mol', 'D at equilibrium': '4-2x mol'}, dict(table=[['3', '4', ''], ['1', '2', ''], ['', '', ''], ['2', '0', ''], ['', '', '']])),
 ('Kp', 'Table in terms=x mol of B', {'A at equilibrium': 'x/4-0.25 mol', 'B at equilibrium': 'x mol', 'C at equilibrium': '1.25-x/4 mol', 'D at equilibrium': '2.5-x/2 mol'}, dict(table=[['1', '1', ''], ['4', '5', ''], ['1', '0', ''], ['2', '0', ''], ['', '', '']])),
 ('Kp', 'Table in terms=x mol of D', {'A at equilibrium': '1.6-2x mol', 'C at equilibrium': 'x mol', 'D at equilibrium': 'x mol'}, dict(table=[['2', '1.6', ''], ['', '', ''], ['1', '0', ''], ['1', '0', ''], ['', '', '']])),
 ('Kp', 'Table in terms=x mol of D', {'A at equilibrium': '1-x/2 mol', 'B at equilibrium': '2-x/2 mol', 'C at equilibrium': 'x/2 mol', 'D at equilibrium': 'x mol'}, dict(table=[['1', '1', ''], ['1', '2', ''], ['1', '0', ''], ['2', '0', ''], ['', '', '']])),
 ('Kp', 'Table in terms=x mol of D', {'A at equilibrium': '2.1-x mol', 'B at equilibrium': '2.2-2x mol', 'C at equilibrium': '3x-0.3 mol', 'D at equilibrium': 'x mol'}, dict(table=[['1', '2', ''], ['2', '2', ''], ['3', '0', ''], ['1', '0.1', ''], ['', '', '']])),
 ('Kp', 'Table in terms=x mol of D', {'A at equilibrium': '1-2x mol', 'B at equilibrium': '1-x/2 mol', 'C at equilibrium': 'x mol', 'D at equilibrium': 'x mol'}, dict(table=[['4', '1', ''], ['1', '1', ''], ['2', '0', ''], ['2', '0', ''], ['', '', '']])),
 ('Kp', 'Table in terms=x mol of D', {'A at equilibrium': '1.2-x/3 mol', 'C at equilibrium': 'x/3 mol', 'D at equilibrium': 'x mol'}, dict(table=[['1', '1.2', ''], ['', '', ''], ['1', '0', ''], ['3', '0', ''], ['', '', '']])),
 ('Kp', 'Table in terms=x mol of E', {'A at equilibrium': '1-x mol', 'C at equilibrium': '3x mol', 'E at equilibrium': 'x mol'}, dict(table=[['1', '1', ''], ['', '', ''], ['3', '0', ''], ['', '', ''], ['1', '0', '']])),
 ('Kp', 'Table in terms=x mol of E', {'A at equilibrium': '1-2x mol', 'B at equilibrium': '1-x mol', 'C at equilibrium': 'x mol', 'E at equilibrium': 'x mol'}, dict(table=[['2', '1', ''], ['1', '1', ''], ['1', '0', ''], ['', '', ''], ['1', '0', '']])),
 ('Kp', 'Table in terms=x mol of E', {'A at equilibrium': '2-x/2 mol', 'B at equilibrium': '3-x/2 mol', 'C at equilibrium': 'x/2 mol', 'D at equilibrium': 'x/2 mol', 'E at equilibrium': 'x mol'}, dict(table=[['1', '2', ''], ['1', '3', ''], ['1', '0', ''], ['1', '0', ''], ['2', '0', '']])),
 ('Kp', 'Table in terms=x mol of E', {'A at equilibrium': '2.1-3x mol', 'C at equilibrium': 'x-0.2 mol', 'D at equilibrium': 'x-0.2 mol', 'E at equilibrium': 'x mol'}, dict(table=[['3', '1.5', ''], ['', '', ''], ['1', '0', ''], ['1', '0', ''], ['1', '0.2', '']])),
 ('Kp', 'Table in terms=x mol of E', {'A at equilibrium': '1-x/3 mol', 'B at equilibrium': '1-2x/3 mol', 'C at equilibrium': '2x/3 mol', 'D at equilibrium': 'x/3 mol', 'E at equilibrium': 'x mol'}, dict(table=[['1', '1', ''], ['2', '1', ''], ['2', '0', ''], ['1', '0', ''], ['3', '0', '']])),
 # --- Amount of Substance
 ('Moles', 'Mass=5.30; Mr=Na2CO3; Volume of solution=250', {'Moles': '0.0500 mol', 'Concentration': '0.200 mol dm-3', 'Conc. in g dm-3': '21.2 g dm-3'},     # 5.30/106.0
  dict(unit='Mass=5300 mg; Mr=106.0; Volume of solution=0.250 dm3', zero='Mass', miss='Mass=5.30', bad='Mass=-5.30; Mr=106')),
 ('Moles', 'Number of particles=3.01e23; Mr=O2', {'Moles': '0.500 mol', 'Mass': '16.0 g'}, {}),
 ('Reacting Mass, Yield', 'Mass of reactant=10.0; Mr of reactant=CaCO3; Reactant in=1; Product in=1; Mr of product=CaO; Mass of product=4.20',
  {'Percentage yield': '74.9 %'}, dict(work=['5.6'], unit='Mass of reactant=0.0100 kg; Mr of reactant=CaCO3; Reactant in=1; Product in=1; Mr of product=CaO; Mass of product=4200 mg',
   zero='Mass of reactant', miss='Mass of reactant=10.0; Reactant in=1; Product in=1', bad='Mass of reactant=10.0; Mr of reactant=CaCO3; Reactant in=1; Product in=1; Mr of product=CaO; Mass of product=9.00')),      # 10/100.1*56.1=5.604; 4.20/5.604
 ('Limiting Reactant', 'Mass of A=28.0; Mr of A=N2; A in=1; Mass of B=3.00; Mr of B=H2; B in=3; Product in=2; Mr of product=NH3',
  {'In excess': 'A', 'Mass of product': '17.0 g'}, dict(unit='Mass of A=0.0280 kg; Mr of A=N2; A in=1; Moles of B=1.50; B in=3; Product in=2; Mr of product=17.0', zero='Mass of A', miss='Mass of A=28.0; Mr of A=N2; A in=1; B in=1; Product in=1')),
 ('Titration', 'Conc. in burette=0.100; Titre=24.50; Burette in=1; Sample in equation=1; Volume of sample=25.0', {'Conc. of sample': '0.0980 mol dm-3'},
  dict(unit='Conc. in burette=100 mmol dm-3; Titre=0.02450 dm3; Burette in=1; Sample in equation=1; Volume of sample=0.0250 dm3', zero='Titre', miss='Titre=24.50; Burette in=1; Sample in equation=1')),
 ('Titration', 'Conc. in burette=0.100; Titre=20.0; Equations=Two; Burette in equation=2; Link (=1; Link in the=1; Sample in the=1; Volume of sample=25.0; Made up to=250; Volume diluted=10.0',
  {'Conc. before dilution': '1.00 mol dm-3'}, dict(work=['Moles of link'])),        # 2.00e-3/2*10/0.0100
 ('Mean Titre', '', {'Mean titre': '25.15 cm3'}, dict(table=[['25.80', '0.20', ''], ['25.20', '0.10', ''], ['', '', '25.20']], zero=[['0', '0', ''], ['25.1', '0', '']], miss=[['25.80', '0.20', '']], bad=[['', '', '25.00'], ['', '', '26.00']])),
 ('Dilution', 'Conc. before=2.00; Volume before=10.0; Total volume=250', {'Conc. after': '0.0800 mol dm-3', 'Water added': '240 cm3'},
  dict(unit='Conc. before=2000 mmol dm-3; Volume before=0.0100 dm3; Total volume=250', zero='Volume before', miss='Conc. before=2.00', bad='Conc. before=2.00; Volume before=300; Total volume=250')),
 ('Ideal Gas pV=nRT', 'Pressure=100; Temperature=25 \xb0C; Moles of gas=0.0500', {'Volume of gas': '1.24 dm3'},         # 0.05*8.31*298/1e5 = 1.238e-3
  dict(unit='Pressure=100000 Pa; Temperature=298 K; Moles of gas=0.0500', zero='Pressure', miss='Pressure=100; Temperature=298', bad='Pressure=100; Temperature=-300; Moles of gas=0.0500')),
 ('Ideal Gas pV=nRT', 'Pressure=101; Volume of gas=85.0 cm3; Temperature=373 K; Mass of gas=0.200', {'Mr of gas': '72.2'}, {}),   # n=101000*85e-6/(8.31*373)=2.7697e-3
 ('Gas Volume (24 dm3)', 'Volume of gas=6.00; Mr of gas=CO2', {'Moles of gas': '0.250 mol', 'Mass of gas': '11.0 g'},
  dict(unit='Volume of gas=6000 cm3; Mr of gas=44.0', zero='Volume of gas', miss='Mr of gas=CO2')),
 ('Empirical Formula', 'Mr=180', {'Empirical formula': 'CH2O', 'Molecular formula': 'C6H12O6'},
  dict(table=[['C', '40.0'], ['H', '6.7'], ['O', '']], zero=[['C', '0'], ['H', '6.7']], miss=[['C', '40.0']], bad=[['C', '80'], ['H', '30'], ['O', '']])),
 ('Empirical Formula', '', {'Empirical formula': 'Fe2O3'}, dict(table=[['Fe', '11.16'], ['O', '4.80']])),             # .2 : .3
 ('Empirical Formula', '', {'x in salt.xH2O': '5.0', 'Formula': 'CuSO4.5H2O'}, dict(table=[['CuSO4', '1.60'], ['H2O', '0.90']])),      # .0500/.01003
 ('Molecular Formula', 'Empirical=CH2O; Mr, or=61; The value=m/z of MH', {'Molecular formula': 'C2H4O2'}, dict(zero='Mr, or', miss='Mr, or=61', bad='Empirical=CH2O; Mr, or=100')),
 ('Mr from a Formula', 'Formula=CuSO4.5H2O', {'Mr': '249.6', '% of Cu by mass': '25.4 %'}, dict(miss='', bad='Formula=0')),           # 63.5+32.1+64.0+90.0
 ('Atom Economy', 'Mr of the product=Fe; Product in=2; Mr of reactant 1=Fe2O3; 1 in=1; Mr of reactant 2=CO; 2 in=3', {'Atom economy': '45.8 %'},      # 111.6/243.6
  dict(zero='Mr of the product', miss='Mr of the product=Fe; Product in=1; 1 in=1', bad='Mr of the product=300; Product in=1; Mr of reactant 1=Fe2O3; 1 in=1')),
 ('Balance an Equation', '', {'MnO4-': '1', 'H+': '8', 'Fe2+': '5', 'Mn2+': '1', 'H2O': '4', 'Fe3+': '5'},
  dict(table=[[R, 'MnO4^-'], [R, 'H^+'], [R, 'Fe^2+'], [P, 'Mn^2+'], [P, 'H2O'], [P, 'Fe^3+']], miss=[[R, 'H2'], [R, 'O2']], bad=[[R, 'H2'], [P, 'O2']])),
 ('Balance an Equation', '', {'C3H8': '1', 'O2': '5', 'CO2': '3', 'H2O': '4'}, dict(table=[[R, 'C3H8'], [R, 'O2'], [P, 'CO2'], [P, 'H2O']])),
 ('Balance an Equation', '', {'Cr2O72-': '1', 'H+': '14', 'e-': '6', 'Cr3+': '2', 'H2O': '7'}, dict(table=[[R, 'Cr2O7^2-'], [R, 'H^+'], [R, 'e'], [P, 'Cr^3+'], [P, 'H2O']])),
 ('% Uncertainty', 'Uncertainty each time=0.05; Value measured=25.0', {'Percentage uncertainty': '0.20 %'}, dict(zero='Value measured', miss='Value measured=25.0')),
 # --- Atomic Structure
 ('Relative Atomic Mass', '', {'Relative atomic mass': '24.3'}, dict(table=[['24', '78.6'], ['25', '10.1'], ['26', '11.3']], zero=[['24', '0'], ['25', '0']], miss=[['24', '78.6']], bad=[['24', '-3'], ['25', '10']])),     # 24.327
 ('Relative Atomic Mass', 'Relative atomic mass=35.5; Abundances=Percent', {'Abundance of 35': '75 %', 'Abundance of 37': '25 %'}, dict(table=[['35', ''], ['37', '']])),
 ('Relative Atomic Mass', 'Relative atomic mass=10.8', {'Relative isotopic mass': '11'}, dict(table=[['10', '20'], ['', '80']])),       # (1080-200)/80
 ('Time of Flight', 'Mr=24.0; Kinetic energy=1.00e-16; Length=1.50', {'Time of flight': '2.12x10-5 s'},      # m=24/6.022e26=3.9854e-26; v=sqrt(2E/m)=70840
  dict(unit='Mr=24.0; Kinetic energy=1.00e-16; Length=150 cm', zero='Kinetic energy', miss='Length=1.50')),
 ('Protons and Electrons', 'Atomic=20; Mass number=40; Charge=2', {'Protons': '20', 'Neutrons': '20', 'Electrons': '18'}, dict(zero='Atomic', miss='Mass number=40', bad='Atomic=20; Mass number=10')),
 ('Precise Mr', 'Precise Mr=60.0216', {'Molecular formula': 'C2H4O2'}, dict(zero='Precise Mr', miss='', bad='Precise Mr=60.02')),           # 24+4*1.00794+31.9898
 # --- Energetics
 ('Calorimetry q=mcDT', 'Mass heated=50.0; Change=13.0; Mass that=0.460; Mr=C2H5OH', {'Heat gained': '2.72 kJ', 'Enthalpy change': '-272 kJ mol-1'},       # 50*4.18*13=2717 J; /0.0100
  dict(unit='Mass heated=0.0500 kg; Temperature at start=20.0; Temperature at end=33.0; Mass that=0.460; Mr=46.0', zero='Mass heated', miss='Mass heated=50.0')),
 ('Calorimetry q=mcDT', 'What=A cal; Heat capacity=5.40; Change=3.00; Moles=0.00500', {'Heat gained': '16.2 kJ', 'Enthalpy change': '-3240 kJ mol-1'}, {}),
 ('Hess: Formation Data', '', {'DH of the reaction': '-891 kJ mol-1'}, dict(table=[[R, '1', '-75'], [R, '2', '0'], [P, '1', '-394'], [P, '2', '-286']], miss=[[R, '1', ''], [P, '1', '-394']], bad=[[R, '-1', '-75'], [P, '1', '-394']], zero=[[R, '0', '-75'], [P, '1', '-394']])),
 ('Hess: Combustion Data', '', {'DH of the reaction': '-76 kJ mol-1'}, dict(table=[[R, '1', '-394'], [R, '2', '-286'], [P, '1', '-890']], miss=[[R, '1', ''], [P, '1', '-394']])),
 ('Hess: Formation Data', 'DH=-891', {'DfH': '-75 kJ mol-1'}, dict(table=[[R, '1', ''], [P, '1', '-394'], [P, '2', '-286']])),
 ('Bond Enthalpies', '', {'DH of the reaction': '-184 kJ mol-1'}, dict(table=[[R, '1', '436'], [R, '1', '242'], [P, '2', '431']], miss=[[R, '1', ''], [P, '2', '431']], bad=[[R, '1', '-436'], [P, '2', '431']])),
 ('Bond Enthalpies', 'DH=-184', {'Bond enthalpy': '431 kJ mol-1'}, dict(table=[[R, '1', '436'], [R, '1', '242'], [P, '2', '']])),
 ('Born-Haber Cycle', 'DH of formation=-411; Atomisation of metal=107; 1st ion=496; Metal ions=1; Atomisation non=121; 1st elec=-349; Non-metal ions=1', {'Lattice enthalpy': '-786 kJ mol-1'}, dict(miss='DH of formation=-411; Metal ions=1; Non-metal ions=1')),
 ('Born-Haber Cycle', 'DH of formation=-641; Atomisation of metal=150; 1st ion=736; 2nd ion=1450; Metal ions=1; Atomisation non=121; 1st elec=-364; Non-metal ions=2; Lattice enthalpy of=diss', {'Lattice enthalpy': '2491 kJ mol-1'}, {}),
 ('Enthalpy of Solution', 'Lattice enthalpy of=diss; Lattice enthalpy=790; Hydration, + ion=-406; + ions=1; Hydration, - ion=-364; - ions=1', {'DH of solution': '20 kJ mol-1'}, dict(miss='Lattice enthalpy=790; + ions=1; - ions=1')),
 ('Entropy Change', '', {'DS of the reaction': '-199 J K-1 mol-1'}, dict(table=[[R, '1', '192'], [R, '3', '131'], [P, '2', '193']], miss=[[R, '1', '192'], [P, '2', '']], bad=[[R, '1', '-192'], [P, '2', '193']])),
 ('Gibbs Free Energy', 'Enthalpy change=178; Entropy change=161; Temperature=298', {'Gibbs change DG': '130 kJ mol-1'}, dict(unit='Enthalpy change=178000 J mol-1; Entropy change=0.161 kJ K-1 mol-1; Temperature=25 \xb0C', miss='Enthalpy change=178', zero='Temperature')),      # 178-47.98
 ('Gibbs Free Energy', 'Find=T where; Enthalpy change=178; Entropy change=161', {'Temperature': '1110 K'}, dict(bad='Find=T where; Enthalpy change=178; Entropy change=-161')),       # 1105.6
 ('Gibbs from a Table', 'Temperature=298', {'DG': '130 kJ mol-1', 'DH': '178 kJ mol-1', 'DS': '161 J K-1 mol-1'}, dict(table=[[R, '1', '-1207', '93'], [P, '1', '-635', '40'], [P, '1', '-394', '214']], miss=[[R, '1', '-1207', '93'], [P, '1', '-635', '']])),
 ('DG Against T Graph', 'T at point 1=300; DG at point 1=130; T at point 2=700; DG at point 2=66', {'DH (the intercept)': '178 kJ mol-1', 'DS (minus gradient)': '160 J K-1 mol-1'}, dict(miss='T at point 1=300; DG at point 1=130', bad='T at point 1=300; DG at point 1=130; T at point 2=300; DG at point 2=66')),
 # --- Kinetics
 ('Rate Equation', 'Rate=3.60e-3; Concentration of A=0.200; Order for B=2; Concentration of B=0.300', {'Rate constant k': '0.200 mol-2 dm6 s-1'}, dict(unit='Rate=3.60e-3; Concentration of A=200 mmol dm-3; Order for B=2; Concentration of B=0.300', zero='Rate', miss='Rate=3.60e-3')),
 ('Rate Equation', 'Rate=3.60e-3; Rate constant=0.200; Concentration of A=0.200; Order for B=2', {'Concentration of B': '0.300 mol dm-3'}, {}),
 ('Orders from Rates', '', {'Order for A': '1', 'Order for B': '2', 'Rate constant k': '0.20 mol-2 dm6 s-1', 'Rate in experiment 4': '1.6x10-3 mol dm-3 s-1'},
  dict(table=[['0.10', '0.10', '', '2.0e-4'], ['0.20', '0.10', '', '4.0e-4'], ['0.10', '0.20', '', '8.0e-4'], ['0.20', '0.20', '', '']], zero=[['0', '0.1', '', '2e-4'], ['0.2', '0.1', '', '4e-4']], miss=[['0.10', '0.10', '', '2.0e-4'], ['0.20', '0.10', '', '4.0e-4']], bad=[['0.10', '', '', '2.0e-4'], ['0.20', '', '', '1.0e-4']])),
 ('Rate from a Graph', 'Time at point 1=0; Value at point 1=0.80; Time at point 2=40; Value at point 2=0.20', {'Gradient of tangent': '-0.015 s-1', 'Rate': '0.015 s-1'}, dict(miss='Time at point 1=0; Value at point 1=0.80', bad='Time at point 1=40; Value at point 1=0.80; Time at point 2=40; Value at point 2=0.20')),
 ('Arrhenius Equation', 'Arrhenius=1.00e13; Activation=90.0; Temperature=300', {'Rate constant k': '2.10x10-3 s-1'}, dict(unit='Arrhenius=1.00e13; Activation=90000 J mol-1; Temperature=27 \xb0C', zero='Arrhenius', miss='Arrhenius=1.00e13')),      # e^-36.101=2.0966e-16
 ('Arrhenius: Two k', 'k at temperature 1=1.00e-3; Temperature 1=300; k at temperature 2=4.00e-3; Temperature 2=320', {'Activation energy Ea': '55.3 kJ mol-1'}, dict(zero='k at temperature 1', miss='k at temperature 1=1.00e-3', bad='k at temperature 1=1.00e-3; Temperature 1=300; k at temperature 2=4.00e-3; Temperature 2=300')),   # 8.31*ln4/(1/300-1/320)
 ('ln k Graph: Gradient', 'Gradient=-12000; Intercept=30.0', {'Activation energy Ea': '99.7 kJ mol-1', 'Arrhenius constant A': '1.07x1013 s-1'}, dict(miss='', bad='Gradient=12000')),       # 12000*8.31=99720; e^30=1.0686e13
 ('ln k Graph: Data', '', {'Activation energy Ea': '55.3 kJ mol-1'}, dict(table=[['300', '1.00e-3'], ['320', '4.00e-3']], miss=[['300', '1.00e-3']], zero=[['300', '0'], ['320', '4e-3']], bad=[['300', '4e-3'], ['320', '1e-3']])),
 # --- Equilibria
 ('Kc', 'Volume=2.00', {'Kc': '0.429'}, dict(table=[['1', '2.00', ''], ['1', '3.00', ''], ['2', '', '1.20']], unit='Volume=2000 cm3', miss=[['1', '2.00', ''], ['1', '3.00', '']], bad=[['1', '0.50', ''], ['1', '3.00', ''], ['2', '', '1.20']])),    # .6^2/(.7*1.2)
 ('Kc', 'Volume=2.00; Kc=4.00', {'Moles of D': '3.00 mol'}, dict(table=[['1', '', '1.00'], ['1', '', '1.50'], ['1', '', '2.00'], ['1', '', '']])),       # 4*1*1.5/2
 ('Kc', 'Volume=1.00; Kc=4.00', {'Concentration of C': '0.667 mol dm-3'}, dict(table=[['1', '1.00', ''], ['1', '1.00', ''], ['1', '', ''], ['1', '', '']])),       # x/(1-x)=2
 ('Kp', 'Total pressure=150', {'Partial pressure of A': '50.0 kPa', 'Kp': '200 kPa'}, dict(table=[['1', '', '0.500'], ['', '', ''], ['2', '', '1.00']], miss=[['1', '', '0.500']])),        # 100^2/50
 ('Kp', 'Total pressure=150', {'Kp': '200 kPa'}, dict(table=[['1', '1.00', '0.500'], ['', '', ''], ['2', '', '']])),
 ('K of Another Equation', 'K given=4.00e4; Its unit=Pa; The new=rev; with its numbers=0.5', {'New K': '5.00x10-3 Pa-1/2'}, dict(zero='K given', miss='')),
 # --- Acids and Bases
 ('pH and [H+]', 'pH=2.00', {'[H+]': '0.0100 mol dm-3', '[OH-]': '1.00x10-12 mol dm-3'}, dict(miss='')),
 ('pH of a Strong Acid', 'Concentration of acid=0.0500; H+ per acid=2', {'pH': '1.00'}, dict(unit='Concentration of acid=50.0 mmol dm-3; H+ per acid=2', zero='Concentration of acid', miss='')),
 ('pH of a Strong Acid', 'Conc. before=2.00; Volume before=10.0; Total=250', {'Concentration of acid': '0.0800 mol dm-3', 'pH': '1.10'}, {}),
 ('pH of a Strong Base', 'Concentration of base=0.0500', {'pH': '12.70'}, dict(zero='Concentration of base', miss='')),       # 1e-14/0.05=2e-13
 ('Kw of Pure Water', 'Kw=2.92e-14', {'pH': '6.77'}, dict(zero='Kw', miss='')),
 ('Weak Acid: Ka, pH', 'Ka=1.74e-5; Concentration [HA]=0.100', {'pH': '2.88'}, dict(zero='Ka', miss='Concentration [HA]=0.100', unit='pKa=4.75945; Concentration [HA]=100 mmol dm-3')),      # sqrt(1.74e-6)=1.319e-3
 ('Weak Acid: Ka, pH', 'Concentration [HA]=0.150; pH=2.80', {'Ka': '1.67x10-5 mol dm-3'}, {}),         # (1.585e-3)^2/.150
 ('Weak Acid: Ka, pH', 'Ka=1.0e-2; Concentration [HA]=0.0500', {'pH': '1.75'}, {}),         # H2+0.01H-0.0005=0: 0.01791, -log 1.747
 ('Buffer', 'Ka=1.74e-5; Conc. of weak acid=0.200; Volume of acid=50.0; Conc. of salt=0.100; Volume of salt=50.0', {'pH': '4.46'}, dict(zero='Ka', miss='Conc. of weak acid=0.200')),
 ('Buffer', 'Ka=1.74e-5; Moles of weak acid=0.0500; Conc. of alkali=0.500; Its volume=40.0', {'pH': '4.58'}, dict(bad='Ka=1.74e-5; Moles of weak acid=0.0100; Conc. of alkali=0.500; Its volume=40.0')),       # .03/.02
 ('Buffer', 'Ka=1.74e-5; Moles of weak acid=0.100; Mr of salt=82.0; pH=5.00', {'Mass of salt': '14.3 g'}, {}),       # .1*1.74*82
 ('Strong Acid + Base', 'Conc. of strong acid=0.100; Volume of acid=25.0; Conc. of strong base=0.100; Volume of base=20.0', {'pH': '1.95'}, dict(zero='Conc. of strong acid', miss='Conc. of strong acid=0.100')),      # 5e-4/.045
 ('Strong Acid + Base', 'Conc. of strong acid=0.100; Volume of acid=20.0; Conc. of strong base=0.100; Volume of base=25.0', {'pH': '12.05'}, {}),
 ('Titration Curve', 'Acid=Weak; Conc. of acid=0.100; Volume of acid=25.0; Ka=1.74e-5; Conc. of base=0.125', {'Volume at equivalence': '20.0 cm3', 'pH at half-equivalence': '4.76', 'pH at the start': '2.88'}, dict(zero='Conc. of acid', miss='Acid=Weak; Conc. of acid=0.100')),
 # --- Redox and Cells
 ('Cell EMF', 'E of right=0.34; E of left=-0.76', {'EMF of the cell': '1.10 V'}, dict(miss='E of right=0.34')),
 ('Oxidation State', 'Formula=KMnO4', {'Oxidation state of Mn': '+7', 'Oxidation state of K': '+1', 'Oxidation state of O': '-2'}, dict(miss='')),
 ('Oxidation State', 'Formula=Cr2O7^2-', {'Oxidation state of Cr': '+6'}, {}),
 ('Oxidation State', 'Formula=H2O2', {'Oxidation state of O': '-1'}, {}),
 # --- Analysis
 ('Colour: DE=hf', 'Wavelength=500', {'Energy change DE': '3.98x10-19 J', 'Frequency': '6.00x1014 s-1'}, dict(unit='Wavelength=5.00e-7 m', zero='Wavelength', miss='')),
 ('Rf Value', 'Distance of the spot=3.2; Distance of solvent=8.0', {'Rf': '0.40'}, dict(unit='Distance of the spot=32 mm; Distance of solvent=8.0', zero='Distance of solvent', miss='Distance of the spot=3.2', bad='Distance of the spot=9.0; Distance of solvent=8.0')),
 # --- found by a fresh check on Jun21, Jun23 and Jun24: answers that were wrong with nothing said
 ('Rate Equation', 'Rate=1.00; Concentration of A=0.20; Order for A=#2; Concentration of B=0.10; Order for B=#1', {'Rate constant k': '250 mol-2 dm6 s-1'}, dict(work=['Orders used: rate=k[A]2[B]'])),      # 1/(0.04*0.1)
 ('Rate Equation', 'Rate=1.00; Concentration of A=0.20; Concentration of B=0.10', {'Rate constant k': '5.0 s-1'}, dict(work=['[B] is not used: its order is 0'])),
 ('Rate Equation', 'Rate constant k=250; Concentration of A=0.30; Order for A=2; Concentration of B=0.06; Order for B=1', {'Rate': '1.35 mol dm-3 s-1'}, {}),      # 250*0.09*0.06
 ('Titration', 'Conc. in burette=0.100; Titre=20.0; Equations=#2; Burette in equation=2; Link (=1; Link in the=1; Sample in the=1; Volume of sample=25.0', {'Conc. of sample': '0.0400 mol dm-3'}, {}),
 ('Relative Atomic Mass', 'Abundances are=Percentages', {'Relative atomic mass': '87.7'}, dict(table=[['86', '9.9'], ['87', '7.0'], ['88', '83.0']], work=['add up to 99.9'], bad=[['86', '1'], ['87', '2'], ['88', '82']], zero=[['86', '6'], ['87', '12'], ['88', '80']])),    # 8764.4/99.9
 ('Relative Atomic Mass', 'Abundances are=Percentages', {'Relative atomic mass': '88.0'}, dict(table=[['87', '20'], ['88', '56'], ['89', '23']], work=['add up to 99'])),
 ('Relative Atomic Mass', 'Abundances are=Percentages; Relative atomic mass=63.6', {'Relative isotopic mass': '65'}, dict(table=[['63', '70'], ['', '30']], bad=[['63', '70'], ['', '20']])),
 ('Empirical Formula', '', {}, dict(table=[['H', '5.15'], ['F', '24.72'], ['C', '37.08']], work=['Total 66.95: taken as masses'])),
 ('% Uncertainty', 'Uncertainty each time=0.05; Number of readings=2; Value measured=25.0', {'Percentage uncertainty': '0.40 %'}, dict(work=['Readings counted: 2'])),
 ('% Uncertainty', 'Uncertainty each time=0.05; Value measured=25.0', {'Percentage uncertainty': '0.20 %'}, dict(work=['Readings counted: 1'])),
 ('Titration', 'Conc. in burette=0.100; Titre=24.50; Burette in equation=1; Sample in equation=2; Volume of sample=25.0', {'Conc. of sample': '0.196 mol dm-3'}, dict(miss='Conc. in burette=0.100; Titre=24.50; Volume of sample=25.0', bad='Conc. in burette=0.100; Titre=24.50; Burette in equation=1; Volume of sample=25.0')),
 ('Titration', 'Conc. in burette=0.100; Titre=24.50', {'Moles from burette': '0.00245 mol'}, {}),
 ('Reacting Mass, Yield', 'Mass of reactant=2.80; Mr of reactant=N2; Reactant in=1; Product in=2; Mr of product=NH3', {'Mass of product': '3.40 g'}, dict(miss='Mass of reactant=2.80; Mr of reactant=N2; Mr of product=NH3', bad='Mass of reactant=2.80; Mr of reactant=N2; Reactant in=1; Mr of product=NH3; Mass of product=2.00')),
 ('Limiting Reactant', 'Moles of A=0.100; A in=1; Moles of B=0.200; B in=3; Product in=2', {'In excess': 'A', 'Moles of product': '0.133 mol'}, dict(miss='Moles of A=0.100; Moles of B=0.200')),
 ('Limiting Reactant', 'Mass of A=2.80; Mr of A=N2; Moles of A=0.100; A in=1; Moles of B=0.200; B in=3; Product in=2', {'In excess': 'A'}, dict(bad='Mass of A=2.80; Mr of A=N2; Moles of A=0.500; A in=1; Moles of B=0.200; B in=3; Product in=2')),
 ('Atom Economy', 'Mr of the product=NH3; Product in=2; Mr of reactant 1=N2; 1 in=1; Mr of reactant 2=H2; 2 in=3', {'Atom economy': '100 %'}, dict(miss='Mr of the product=NH3; Mr of reactant 1=N2; Mr of reactant 2=H2')),
 ('Ideal Gas pV=nRT', 'Pressure=100; Temperature=298; Another=Yes; Gas in=3; Other in=2; Moles of other=0.100', {'Moles of gas': '0.150 mol', 'Volume of gas': '3.71 dm3'}, dict(miss='Pressure=100; Temperature=298; Another=Yes; Moles of other=0.100')),      # 0.15*8.31*298/1e5
 ('Calorimetry q=mcDT', 'What is heated=The substance; Heat gained=240; Mass that reacted=103; Mr of it=18.0', {'Enthalpy change': '41.9 kJ mol-1'}, dict(work=['endothermic'])),        # 240/5.722
 ('Calorimetry q=mcDT', 'What is heated=The substance; Heat gained=240; Mass that reacted=103; Mr of it=18.0', {'Enthalpy change': '41.9 kJ mol-1'}, {}),
 ('Calorimetry q=mcDT', 'Heat gained=240; Mass that reacted=103; Mr of it=18.0', {'Enthalpy change': '-41.9 kJ mol-1'}, dict(work=['The water warms: exothermic'])),
 ('Enthalpy of Solution', 'Lattice enthalpy of=dissociation; Lattice enthalpy=2493; Hydration, +=-1920; + ions=1; Hydration, -=-364; - ions=2', {'DH of solution': '-155 kJ mol-1'},
  dict(bad='Lattice enthalpy of=dissociation; Lattice enthalpy=-2493; Hydration, +=-1920; + ions=1; Hydration, -=-364; - ions=2', miss='Lattice enthalpy=2237; Hydration, +=-1650; + ions=1; Hydration, -=-364; - ions=2')),
 ('Enthalpy of Solution', 'Lattice enthalpy=-2237; Hydration, +=-1650; + ions=1; Hydration, -=-364; - ions=2', {'DH of solution': '-141 kJ mol-1'},
  dict(bad='Lattice enthalpy=-2237; Hydration, +=1650; + ions=1; Hydration, -=-364; - ions=2', miss='Lattice enthalpy=-2237; Hydration, +=-1650; Hydration, -=-364')),
 ('Born-Haber Cycle', 'DH of formation=-411; Atomisation of metal=107; 1st ion=496; Metal ions=1; Atomisation non-metal=122; 1st elec=-349; Non-metal ions=1', {'Lattice enthalpy': '-787 kJ mol-1'},
  dict(bad='DH of formation=-411; Atomisation of metal=107; 1st ion=-496; Metal ions=1; Atomisation non-metal=122; 1st elec=-349; Non-metal ions=1', miss='DH of formation=-411; Atomisation of metal=107; 1st ion=496; Atomisation non-metal=122; 1st elec=-349')),
 ('Time of Flight', 'Kinetic energy=7.02e-20; Length=95.0; Time=9.47e-4', {}, dict(work=['Check the unit: Length of tube=95.0 m'])),
 ('Arrhenius Equation', 'Rate constant k=2.48e8; Arrhenius constant A=1.00e12; Activation energy Ea=34500', {}, dict(work=['Check the unit: Activation energy Ea=34500 kJ mol-1', 'Check the unit: Activation energy Ea=34500 kJ mol-1. Is it in J mol-1?'])),
 ('Colour: DE=hf', 'Wavelength=800e-9', {}, dict(work=['Check the unit: Wavelength'])),
 ('Kw of Pure Water', 'Kw=1e14', {}, dict(work=['Check the unit: Kw', 'Check the value: pH'])),
 ('pH of a Strong Acid', 'Concentration of acid=0.100', {'pH': '1.00'}, dict(work=['H+ from each acid: 1'])),
 ('Kc', 'Volume=1', {'Kc': '4.0 mol-1 dm3'}, dict(table=[['', '', '0.50'], ['', '', '0.50'], ['', '', '1.0']], work=['An empty Number counts as 1'])),
 # --- a whole Mr is 28.0, not a count or two figures; halving keeps the figures
 ('Moles', 'Mass=5.3; Mr=CO', {'Moles': '0.19 mol'}, dict(unit='Mass=5.3; Mr=28')),               # 0.18929
 ('Moles', 'Mass=5.30; Mr=CO', {'Moles': '0.189 mol'}, dict(unit='Mass=5.30; Mr=28')),
 ('Moles', 'Mass=2.60; Mr=N2', {'Moles': '0.0929 mol'}, {}),                                        # 0.092857
 ('Titration', 'Conc. in burette=0.10; Titre=12.0; Burette in equation=2; Sample in equation=1; Volume of sample=25.0', {'Conc. of sample': '0.024 mol dm-3'}, dict(work=['6x10-4 mol'])),
 # --- what the forms must not answer: values half given, water's own ions, states the rules don't fix
 ('Titration', 'Conc. in burette=0.100; Titre=20.0; Burette in=1; Sample in equation=1; Volume of sample=25.0; Made up to=250; Volume diluted=10.0', {'Conc. before dilution': '2.00 mol dm-3'}, dict(miss='Conc. in burette=0.100; Titre=20.0; Burette in=1; Sample in equation=1; Volume of sample=25.0; Volume diluted=10.0')),
 ('Buffer', 'Ka=1.74e-5; Moles of weak acid=0.100; Mass of salt=8.20; Mr of salt=82.0', {'pH': '4.76'}, dict(miss='Ka=1.74e-5; Moles of weak acid=0.100; Mass of salt=8.20', bad='Ka=1.74e-5; Moles of weak acid=0.100; Conc. of alkali=0.1')),
 ('pH of a Strong Acid', 'Concentration of acid=1.00e-5', {'pH': '5.00'}, dict(bad='Concentration of acid=1.00e-8')),
 ('pH of a Strong Base', 'Concentration of base=1.00e-5', {'pH': '9.00'}, dict(bad='Concentration of base=1.00e-8')),
 ('Weak Acid: Ka, pH', 'Ka=1.3e-10; Concentration [HA]=0.10', {'pH': '5.44'}, dict(bad='Ka=1.3e-10; Concentration [HA]=1e-4')),       # 3.61e-6
 ('Oxidation State', 'Formula=S2O3^2-', {'Oxidation state of S': '+2'}, dict(bad='Formula=NH4NO3', miss='Formula=NaBH4')),
 ('Oxidation State', 'Formula=NH4^+', {'Oxidation state of N': '-3'}, dict(bad='Formula=HCN')),
 ('Empirical Formula', '', {'x in salt.xH2O': '6.9', 'Formula': 'MgSO4.7H2O'}, dict(table=[['MgSO4', '2.41'], ['H2O', '2.48']])),        # .0200 : .1378
 ('Ideal Gas pV=nRT', 'Pressure=100; Temperature=25; Moles of gas=0.0500', {}, dict(work=['Check the unit: 25 K'])),
 # --- AQA 7405 papers (jun19, jun20, jun22), typed from the question's own values; the mark scheme's answers
 ('Born-Haber Cycle', 'DH of formation=-337; Atomisation of metal=79; 1st ion=376; Metal ions=1; 1st elec=-314; Non-metal ions=1; Lattice enthalpy=-585', {'Atomisation non-metal': '107 kJ mol-1'}, dict(paper='Jun19 P1 1.2', marks=2)),
 ('Gibbs from a Table', 'or DH=337; Temperature=298', {'DG': '334 kJ mol-1', 'DS': '11 J K-1 mol-1'}, dict(paper='Jun19 P1 1.4', marks=5, table=[[R, '1', '', '130'], [P, '1', '', '82.8'], [P, '0.5', '', '117']])),
 ('Time of Flight', 'Kinetic energy=2.09e-15; Time=1.23e-5; Length=1.50', {'Mr (mass) of the ion': '169'}, dict(paper='Jun19 P1 2.3', marks=5)),
 ('Titration', 'Conc. in burette=0.0800; Titre=9.00; Equations=Two; Burette in equation=2; Link (=1; Link in the=1; Sample in the other=2; Volume of sample=25.0; Made up to=250; Mr=Cu; Mass of whole=985 mg', {'Percentage by mass': '46.4 %'}, dict(paper='Jun19 P1 6.1', marks=6)),
 ('Ideal Gas pV=nRT', 'Pressure=100; Volume=? cm3; Temperature=185 \xb0C; Mass of gas=5.00; Mr of gas=I2', {'Volume of gas': '750 cm3'}, dict(paper='Jun19 P1 6.6', marks=4)),
 ('Reacting Mass, Yield', 'Mass of reactant=6.08; Mr of reactant=SO2; Reactant in=2; Product in=1; Mr of product=O2', {'Mass of product': '1.52 g'}, dict(paper='Jun19 P1 7.1', marks=2)),
 ('Kp', 'Pressures=Pa; Kp=7.62e5', {'Mole fraction of A': '0.151', 'Mole fraction of C': '0.566', 'Mole fraction of D': '0.283', 'Total pressure': '191000 Pa'}, dict(paper='Jun19 P1 7.2', marks=4, table=[['2', '', '0.320'], ['', '', ''], ['2', '', '1.20'], ['1', '', '0.600']])),
 ('K of Another Equation', 'K given=3.94e4; Its unit=Pa; with its numbers=0.5', {'New K': '198 Pa1/2'}, dict(paper='Jun19 P1 7.4', marks=2)),
 ('Kw of Pure Water', 'pH=6.67', {'Kw': '4.57x10-14 mol2 dm-6'}, dict(paper='Jun19 P1 9.1', marks=4)),
 ('Weak Acid: Ka, pH', 'pKa=4.9', {'Ka': '1.3x10-5 mol dm-3'}, dict(paper='Jun19 P1 9.2', marks=3)),
 ('Buffer', 'Ka=1.41e-5; Conc. of weak=0.500; Volume of acid=100; Moles of salt=0.0136; Moles OH=3.00e-4', {'pH': '4.30'}, dict(paper='Jun19 P1 9.4', marks=6)),
 ('Reacting Mass, Yield', 'Mass of reactant=14.4; Mr of reactant=100.0; Reactant in=1; Product in=1; Mr of product=82.0; Volume of product=4.15; Density of product=0.810', {'Percentage yield': '28.5 %'}, dict(paper='Jun19 P2 2.4', marks=5)),
 ('Empirical Formula', '', {'Empirical formula': 'C5H8'}, dict(paper='Jun19 P2 3.1', marks=3, table=[['C', '88.2'], ['H', '']])),
 ('Rate Equation', 'Rate=1.20e-3; Concentration of A=1.00e-2; Order for A=2; Concentration of B=2.45e-2; Order for B=2', {'Rate constant k': '2.00x104 mol-3 dm9 s-1'}, dict(paper='Jun19 P2 4.3', marks=3)),
 ('Arrhenius Equation', 'Rate constant=3.46e-8; Activation=96.2; Temperature=25 \xb0C', {'Arrhenius constant A': '2.57x109 s-1'}, dict(paper='Jun19 P2 5', marks=4)),
 ('Reacting Mass, Yield', 'Mass of reactant=? kg; Mr of reactant=110.0; Reactant in=1; Product in=1; Mr of product=151.0; Mass of product=250 kg', {'Mass of reactant': '182 kg'}, dict(paper='Jun19 P2 8.7', marks=3)),
 ('Titration', 'Conc. in burette=0.109; Titre=21.60; Burette in equation=2; Sample in equation=1; Volume of sample=25.0; Made up to=250; Mr=118', {'Mass of the substance': '1.39 g'}, dict(paper='Jun19 P2 10.2', marks=4)),
 ('Weak Acid: Ka, pH', 'Mass of acid=605 mg; Mr of acid=NaHSO4; Volume of solution=100; pH=1.72', {'Ka': '1.16x10-2 mol dm-3'}, dict(paper='Jun19 P3 2.4', marks=6)),
 ('Rate Equation', 'Rate=0.800; Rate constant k=8.00; Concentration of A=0.600; Order for B=2', {'Concentration of B': '0.408 mol dm-3'}, dict(paper='Jun19 P3 10', marks=1)),        # k = 0.400/(0.200*0.500^2)
 ('Mean Titre', '', {'Mean titre': '22.65 cm3'}, dict(paper='Jun19 P3 5.2', marks=1, table=[['22.90', '0.00', ''], ['45.60', '22.90', ''], ['22.60', '0.00', '']])),
 ('% Uncertainty', 'Uncertainty each time=0.005; Number of readings=2; Value measured=0.680', {'Percentage uncertainty': '1.5 %'}, dict(paper='Jun19 P3 5.6', marks=1)),
 ('Titration', 'Conc. in burette=0.100; Titre=33.50; Equations=Two; Burette in equation=2; Link (=1; Link in the=1; Sample in the=1; Volume of sample=25.0; Made up to=100; Volume diluted=10.0; Mr of the substance=NaClO; Density of original=1.20', {'Percentage by mass': '4.16 %'}, dict(paper='Jun20 P1 8.1', marks=7)),
 ('Born-Haber Cycle', 'DH of formation=-828; Atomisation of metal=164; 1st ion=548; 2nd ion=1060; Metal ions=1; Atomisation non=121; Non-metal ions=2; Lattice enthalpy=-2112', {'1st electron affinity': '-365 kJ mol-1'}, dict(paper='Jun20 P1 1.1', marks=3)),
 ('Enthalpy of Solution', 'DH of solution=-110; Lattice enthalpy=-2176; Hydration, + ion=-1650; + ions=1; - ions in=2', {'Hydration, - ion': '-318 kJ mol-1'}, dict(paper='Jun20 P1 1.5', marks=3)),
 ('Relative Atomic Mass', 'Relative atomic mass=52.1; Abundances=Percent', {'Abundance of 50': '1.3 %', 'Abundance of 53': '12.6 %'}, dict(paper='Jun20 P1 2.2', marks=4, table=[['50', ''], ['52', '86.1'], ['53', '']])),
 ('Time of Flight', 'Mr=53; Kinetic energy=1.102e-13; Length=1.25', {'Time of flight': '7.9x10-7 s'}, dict(paper='Jun20 P1 2.5', marks=5)),
 ('Weak Acid: Ka, pH', 'Ka=1.35e-5; Conc. before=0.500; Volume before=25.0; Total=100.0', {'pH': '2.89'}, dict(paper='Jun20 P1 4.3', marks=4)),
 ('Buffer', 'Ka=1.35e-5; Conc. of weak=0.250; Volume of acid=500; Mr of salt=C2H5COONa; pH=4.50', {'Mass of salt': '5.12 g'}, dict(paper='Jun20 P1 4.4', marks=6)),
 ('Kp', 'Total pressure=1.04e4', {'Partial pressure of B': '5310 kPa'}, dict(paper='Jun20 P1 6.2', marks=4, table=[['1', '0.230', '0.120'], ['2', '0.460', ''], ['1', '', '']])),
 ('Gibbs from a Table', 'Temperature=890', {'DG': '111 kJ mol-1'}, dict(paper='Jun20 P1 10.1', marks=6, table=[[R, '1', '-394', '214'], [R, '3', '0', '131'], [P, '1', '-201', '238'], [P, '1', '-242', '189']])),
 ('Rate Equation', 'Rate=0.0250; Rate constant=21.3; Concentration of A=0.0155; Order for B=2', {'Concentration of B': '0.275 mol dm-3'}, dict(paper='Jun20 P2 1.5', marks=3)),
 ('Limiting Reactant', 'Mass of A=6.01; Mr of A=138.0; A in=1; or volume of B=10.5; Density of B=1.08; Mr of B=102.0; B in=1; Product in=1; Mr of product=180.0; Percentage yield=84.1', {'In excess': 'B', 'Mass of product': '6.59 g'}, dict(paper='Jun20 P2 4.5', marks=5)),
 ('Kc', '', {'A at equilibrium': '0.235 mol', 'B at equilibrium': '0.220 mol'}, dict(paper='Jun20 P2 9.1', marks=2, table=[['1', '0.25', ''], ['2', '0.25', ''], ['1', '', '0.015']])),
 ('Kc', 'Volume=350 cm3', {'Kc': '0.13 mol-2 dm6'}, dict(paper='Jun20 P2 9.2', marks=4, table=[['1', '', '0.30'], ['2', '', '0.25'], ['1', '', '0.020']])),
 ('Kc', 'Volume=50.0 cm3; Kc=37.0', {'Concentration of C': '1.17 mol dm-3'}, dict(paper='Jun20 P2 9.4', marks=5, table=[['1', '0.0600', ''], ['', '', ''], ['1', '', '']])),
 ('Colour: DE=hf', 'Wavelength=490', {'Energy change DE': '4.06x10-19 J'}, dict(paper='Jun20 P3 3.2', marks=3)),
 ('Moles', 'Mass=? mg; Mr=Fe; Concentration=4.66e-3; Volume of solution=250', {'Mass': '65.0 mg'}, dict(paper='Jun20 P3 3.4', marks=2)),
 ('ln k Graph: Data', '', {'Activation energy Ea': '109 kJ mol-1'}, dict(paper='Jun20 P3 4.6', marks=5, table=[['293', '1.97e-8'], ['303', '8.61e-8'], ['313', '3.43e-7'], ['318', '6.63e-7'], ['323', '1.26e-6']])),
 ('Calorimetry q=mcDT', 'What=A cal; Change=12.4; Mass that=2.00; Mr=86.0; Enthalpy change=-4154', {'Heat capacity': '7.79 kJ K-1'}, dict(paper='Jun20 P3 5.1', marks=2)),
 ('Calorimetry q=mcDT', 'What=A cal; Heat capacity=7.79; Change=12.2; Mass that=2.00; Mr=114.0', {'Enthalpy change': '-5420 kJ mol-1'}, dict(paper='Jun20 P3 5.2', marks=3)),
 ('% Uncertainty', 'Uncertainty each time=0.1; Number of readings=2; Value measured=12.2', {'Percentage uncertainty': '1.6 %'}, dict(paper='Jun20 P3 5.4', marks=1)),
 ('Kp', 'Total pressure=250', {'A at equilibrium': '0.320 mol', 'Partial pressure of A': '74.8 kPa'}, dict(paper='Jun22 P1 1.3', marks=4, table=[['1', '0.430', ''], ['2', '0.860', ''], ['1', '', '0.110']])),
 ('Kp', 'The table=partial; Kp=1.15e-6', {'Partial pressure of B': '195 kPa'}, dict(paper='Jun22 P1 1.5', marks=3, table=[['1', '', '125'], ['2', '', ''], ['1', '', '5.45']])),
 ('K of Another Equation', 'K given=1.15e-6; Its unit=kPa; to the power=-2; The new=rev', {'New K': '870000 kPa2'}, dict(paper='Jun22 P1 1.6', marks=2)),
 ('Relative Atomic Mass', 'Relative atomic mass=186.3', {'Relative isotopic mass': '187'}, dict(paper='Jun22 P1 2.2', marks=2, table=[['185', '10'], ['', '17']])),
 ('Time of Flight', 'Mr=185; Kinetic energy=1.153e-13; Length=1.450', {'Time of flight': '1.67x10-6 s'}, dict(paper='Jun22 P1 2.4', marks=5)),
 ('Titration', 'Conc. in burette=0.0200; Titre=35.85; Burette in equation=2; Sample in equation=5; Volume of sample=25.0; Made up to=100; Volume diluted=5.00', {'Conc. before dilution': '1.43 mol dm-3'}, dict(paper='Jun22 P1 3.1', marks=6)),
 ('Ideal Gas pV=nRT', 'Pressure=100; Volume=185 cm3; Temperature=298; Another=Yes; Gas in=1; Other in=2', {'Moles of other': '0.0149 mol'}, dict(paper='Jun22 P1 3.4', marks=5)),
 ('Bond Enthalpies', 'DH=-789', {'Bond enthalpy': '146 kJ mol-1'}, dict(paper='Jun22 P1 3.5', marks=5, table=[[R, '4', '388'], [R, '1', '163'], [R, '2', ''], [R, '4', '463'], [P, '1', '944'], [P, '8', '463']])),
 ('Weak Acid: Ka, pH', 'Ka=1.74e-5; Concentration [HA]=0.150', {'pH': '2.79'}, dict(paper='Jun22 P1 4.1', marks=3)),
 ('pH of a Strong Base', 'Concentration of base=0.0100; OH- per=2; Kw=2.93e-15', {'pH': '12.83'}, dict(paper='Jun22 P1 4.2', marks=3)),
 ('Buffer', 'Ka=1.74e-5; Conc. of weak=1.00; Volume of acid=500; Mass of alkali=2.00; Mr of alkali=NaOH', {'pH': '3.81'}, dict(paper='Jun22 P1 4.5', marks=5)),
 ('Colour: DE=hf', 'Energy change=3.98e-19', {'Frequency': '6.00x1014 s-1'}, dict(paper='Jun22 P1 7.2', marks=1)),
 ('Cell EMF', 'E of left=-0.83; EMF=1.23', {'E of right electrode': '0.40 V'}, dict(paper='Jun22 P1 8.4', marks=1)),
 ('Rate Equation', 'Rate=1.45e-4; Concentration of A=4.35; Order for B=1; Concentration of B=0.825', {'Rate constant k': '4.04x10-5 mol-1 dm3 s-1'}, dict(paper='Jun22 P2 1.2', marks=3)),
 ('Rate Equation', 'Rate constant=4.04e-5; Concentration of A=2.175; Order for B=1; Concentration of B=0.4125', {'Rate': '3.62x10-5 mol dm-3 s-1'}, dict(paper='Jun22 P2 1.3', marks=1)),
 ('Arrhenius: Two k', 'k at temperature 1=1.55e-5; Temperature 1=303; k at temperature 2=1.70e-4; Temperature 2=333', {'Activation energy Ea': '66.9 kJ mol-1'}, dict(paper='Jun22 P2 1.7', marks=5)),
 ('Kc', 'Volume=23.2', {'C at equilibrium': '0.865 mol', 'D at equilibrium': '1.73 mol', 'Kc': '1.53 mol dm-3'}, dict(paper='Jun22 P2 2.1, 2.3', marks=5, table=[['2', '2.00', '0.270'], ['', '', ''], ['1', '', ''], ['2', '', '']])),
 ('Reacting Mass, Yield', 'Mr of reactant=C6H12; Volume of liquid=11.0; Density of liquid=0.678; Reactant in=1; Product in=1; Mr of product=C6H14O; Percentage yield=31.0', {'Mass of product': '2.81 g'}, dict(paper='Jun22 P2 5.6', marks=4)),
 ('Titration', 'Moles from=7.5e-4; Burette in equation=5; Sample in equation=1; Volume of sample=25.0; Made up to=250; Mr=880; Percentage=85', {'Mass of whole sample': '1.6 g'}, dict(paper='Jun22 P2 9.2', marks=5)),
 ('Molecular Formula', 'Empirical=C5H10O; Mr, or=345; The value=m/z of MH', {'Molecular formula': 'C20H40O4'}, dict(paper='Jun22 P2 9.5', marks=2)),
 ('Enthalpy of Solution', 'DH of solution=26; Lattice enthalpy of=diss; Hydration, + ion=-307; + ions=1; Hydration, - ion=-314; - ions=1', {'Lattice enthalpy': '647 kJ mol-1'}, dict(paper='Jun22 P3 1.2', marks=3)),
 ('Calorimetry q=mcDT', 'or its volume=25.0; Temperature at start=20.2; Temperature at end=12.2; Mass that=4.00; Mr=NH4NO3', {'Enthalpy change': '16.7 kJ mol-1'}, dict(paper='Jun22 P3 1.3', marks=3)),
 ('% Uncertainty', 'Uncertainty each time=0.1; Number of readings=2; Value measured=8.0', {'Percentage uncertainty': '2.5 %'}, dict(paper='Jun22 P3 1.4', marks=1)),
 ('Gibbs from a Table', 'or DH=26; Temperature=298', {'DG': '-6.2 kJ mol-1', 'DS': '108 J K-1 mol-1'}, dict(paper='Jun22 P3 1.7', marks=4, table=[[R, '1', '', '151'], [P, '1', '', '113'], [P, '1', '', '146']])),
 ('Gibbs Free Energy', 'Find=T where; Enthalpy change=123; Entropy change=144', {'Temperature': '854 K'}, dict(paper='Jun22 P3 1.8', marks=2)),
 ('Empirical Formula', '', {'Empirical formula': 'NH28AlS2O20'}, dict(paper='Jun22 P3 2', marks=2, table=[['N', '3.09'], ['H', '6.18'], ['Al', '5.96'], ['S', '14.16'], ['O', '70.61']])),
 # --- The second round (June 2021, 2023, 2024 and others by hand)
 ('Back Titration', 'Mass added=0.421; Mr of what=KOH; Conc. in burette=0.100; Titre=15.65; Burette in=1; Added one=1; Added, with=3; Sample in that=1; Mr of the substance=638.0; Mass of the sample=1.450',
  {'Percentage by mass': '87.1 %'}, dict(paper='Jun21 P2 1.3', marks=6, work=['Moles left over', 'Moles that reacted'], unit='Mass added=421 mg; Mr of what=56.1; Conc. in burette=100 mmol dm-3; Titre=0.01565 dm3; Burette in=1; Added one=1; Added, with=3; Sample in that=1; Mr of the substance=638.0; Mass of the sample=1450 mg',
   zero='Titre', miss='Mass added=0.421; Mr of what=KOH; Conc. in burette=0.100; Titre=15.65; Mr of the substance=638.0; Mass of the sample=1.450',
   bad='Mass added=0.421; Mr of what=KOH; Conc. in burette=0.100; Titre=95.65; Burette in=1; Added one=1; Added, with=3; Sample in that=1; Mr of the substance=638.0; Mass of the sample=1.450')),
 ('Back Titration', 'or its conc=0.0100; and its vol=50.0; Conc. in burette=0.0105; Titre=18.00; Burette in=1; Added one=1; Added, with=1; Sample in that=1; Such ions=2; Volume of sample=25.0; from a flask=250; Mass of the sample=1.036; Mr without=342.3',
  {'Mr of the substance': '666', 'x in .xH2O': '18'}, dict(paper='Jun23 P1 7.8', marks=7, miss='or its conc=0.0100; and its vol=50.0; Conc. in burette=0.0105; Titre=18.00; Burette in=1; Added one=1; Added, with=1; Sample in that=1; Volume of sample=25.0; Mass of the sample=1.036')),
 ('Back Titration', 'or its conc=1.00; and its vol=50.0; Conc. in burette=0.100; Titre=26.50; Burette in=1; Added one=1; Volume titrated=25.0; out of a flask=250; Added, with=2; Sample in that=1; Mr of the substance=CaCO3; Mass of the sample=1.25',
  {'Percentage by mass': '94.1 %'}, dict(miss='or its conc=1.00; and its vol=50.0; Conc. in burette=0.100; Titre=26.50; Burette in=1; Added one=1; Volume titrated=25.0; Added, with=2; Sample in that=1; Mr of the substance=CaCO3; Mass of the sample=1.25',
   bad='or its conc=1.00; and its vol=50.0; Conc. in burette=0.100; Titre=26.50; Burette in=1; Added one=1; Volume titrated=250; out of a flask=25.0; Added, with=2; Sample in that=1; Mr of the substance=CaCO3; Mass of the sample=1.25')),   # .0500-.0265=.0235; /2*100.1=1.1762; /1.25
 ('Back Titration', 'Moles added=0.0400; Conc. in burette=0.500; Titre=20.0; Burette in=1; Added one=2; Added, with=2; Sample in that=1', {'Moles of the sample': '0.0100 mol'}, {}),      # left .0200, reacted .0200
 ('Reacting Gas Volumes', 'Not a gas=D; % of B=21', {'Volume of A left': '0 cm3', 'Volume of B left': '154 cm3', 'Volume of C formed': '80.0 cm3', 'Total gas after': '1300 cm3'},
  dict(paper='Jun24 P2 3.4', marks=4, table=[['1', '20'], ['6.5', '1350'], ['4', ''], ['5', '']], work=['130'], zero=[['1', '0'], ['6.5', '1350'], ['4', ''], ['5', '']], miss=[['1', ''], ['6.5', ''], ['4', ''], ['5', '']], bad=[['1', '20'], ['6.5', '-5'], ['4', ''], ['5', '']])),
 ('Reacting Gas Volumes', 'Not a gas=D', {'Volume of A left': '0 cm3', 'Volume of B left': '400 cm3', 'Volume of C formed': '1800 cm3', 'Total gas after': '2200 cm3'},
  dict(paper='Jun23 P2 7.4', marks=2, table=[['1', '600'], ['4', '2800'], ['3', ''], ['3', '']], miss='')),
 ('Reacting Gas Volumes', 'Not a gas=none', {'Volume of A left': '10.0 cm3', 'Volume of B left': '0 cm3', 'Volume of C formed': '60.0 cm3', 'Total gas after': '70.0 cm3'},
  dict(table=[['1', '40'], ['3', '90'], ['2', '']], bad=[['1', '40'], ['3', '90'], ['2', '60']])),       # N2+3H2: 30 of the 40 used
 ('Reacting Gas Volumes', 'Volumes are in=dm; Not a gas=C; % of B=21', {'Volume of B needed': '2.00 dm3', 'Gas needed for B': '9.52 dm3', 'Total gas after': '7.52 dm3'}, dict(table=[['2', '4.00'], ['1', ''], ['2', '']])),     # 2H2+O2: 2.00/0.21
 ('Reacting Gas Volumes', 'Volumes are in=m; Not a gas=E', {'Volume of A needed': '1.00 m3', 'Volume of B needed': '3.00 m3', 'Volume of D formed': '1.00 m3', 'Total gas after': '3.00 m3'}, dict(table=[['1', ''], ['3', ''], ['2', '2.00'], ['1', ''], ['1', '']])),
 ('CxHy from Gas Volumes', 'Volume of CxHy=20.0; Oxygen at the start=150; Gas after=110; Oxygen left=50', {'x (C atoms)': '3', 'y (H atoms)': '8', 'Formula': 'C3H8'},        # CO2 60, O2 used 100: 5=3+y/4
  dict(unit='Volume of CxHy=0.0200 dm3; Oxygen at the start=150; Fall in total=60.0; Oxygen left=50', zero='Volume of CxHy', miss='Volume of CxHy=20.0', bad='Volume of CxHy=20.0; Oxygen at the start=150; Gas after=110; Oxygen left=170')),
 ('CxHy from Gas Volumes', 'Volume of CxHy=10; Oxygen used=60; CO2 formed=40', {'Formula': 'C4H8'}, dict(bad='Volume of CxHy=10; Oxygen used=55; CO2 formed=43')),
 ('Combustion Analysis', 'It contains=C, H and O; or moles burned=6.56e-4; or moles of CO2=2.62e-3; or moles of H2O=2.62e-3; Mr of=88.0', {'Molecular formula': 'C4H8O2'},
  dict(paper='Jun24 P2 7', marks=4, zero='or moles burned', miss='It contains=C, H and O; or moles of CO2=2.62e-3; or moles of H2O=2.62e-3; Mr of=88.0', bad='It contains=C, H and O; or moles burned=6.56e-4; or moles of CO2=2.62e-3; or moles of H2O=2.62e-3; Mr of=40.0')),
 ('Combustion Analysis', 'It contains=C, H and O; Mass burned=1.00; Mass of CO2=1.91; Mass of H2O=1.17; Mr of=46.0', {'Empirical formula': 'C2H6O', 'Molecular formula': 'C2H6O'},      # C .5209, H .130, O .349: .0434:.130:.0218
  dict(work=['Mass of O'], unit='It contains=C, H and O; Mass burned=1000 mg; Mass of CO2=1910 mg; Mass of H2O=1.17; Mr of=46.0', miss='Mass burned=1.00; Mass of CO2=1.91; Mass of H2O=1.17', bad='It contains=C and H; Mass burned=1.00; Mass of CO2=1.91; Mass of H2O=1.17')),
 ('Combustion Analysis', 'It contains=C and H; Mass burned=0.290; Mass of CO2=0.880; Mass of H2O=0.450; Mr of=58.0', {'Empirical formula': 'C2H5', 'Molecular formula': 'C4H10'}, dict(bad='It contains=C, H and O; Mass burned=0.290; Mass of CO2=0.880; Mass of H2O=0.450')),      # .0200 : .0500
 ('n or M in a Formula', 'The formula is=another; Mr of all=638.0; The rest=C9H14O6; Number of=3', {'n': '10'}, dict(paper='Jun21 P2 1.2', marks=3, zero='Mr of all', miss='The formula is=another; Mr of all=638.0', bad='The formula is=another; Mr of all=645.0; The rest=C9H14O6; Number of=3')),
 ('n or M in a Formula', 'The formula is=with a metal; or its mass=0.832; and its moles=0.0056174; The rest=(NO3)2; Atoms of M=1', {'Mr': '148', 'Ar of M': '24.1', 'Nearest metal': 'Mg (24.3)'},
  dict(paper='Jun24 P1 9.4', marks=6, miss='The formula is=with a metal; or its mass=0.832; and its moles=0.0056174; The rest=(NO3)2', bad='The formula is=with a metal; Mr of all=100; The rest=(NO3)2; Atoms of M=1')),      # n(gas)=.014052*2/5=.0056209 by the paper's own rounding 148.0
 ('n or M in a Formula', 'The formula is=with a metal; Mr of all=138.2; The rest=CO3; Atoms of M=2', {'Ar of M': '39.1', 'Nearest metal': 'K (39.1)'}, {}),
 ('n or M in a Formula', 'The formula is=a salt; Mr of all=286; The rest=Na2CO3', {'n': '10'}, dict(work=['Na2CO3'], miss='The formula is=a salt; The rest=Na2CO3', bad='The formula is=a salt; Mr of all=100; The rest=Na2CO3')),
 ('n or M in a Formula', 'The formula is=CnH2n+2; Mr of all=142', {'n': '10', 'Formula': 'C10H22'}, dict(bad='The formula is=CnH2n+2; Mr of all=150')),
 ('n or M in a Formula', 'The formula is=CnH2n (; Mr of all=56.0', {'n': '4', 'Formula': 'C4H8'}, {}),
 ('n or M in a Formula', 'The formula is=CnH2n+1OH; Mr of all=74.0', {'n': '4', 'Formula': 'C4H9OH'}, {}),
 ('n or M in a Formula', 'The formula is=CnH2n+1COOH; Mr of all=60.0', {'n': '1', 'Formula': 'CH3COOH'}, {}),
 ('Overall Yield', 'Yield of step 1=50; Yield of step 2=30', {'Overall yield': '15 %'}, dict(paper='Jun24 P3 8', marks=1, zero='Yield of step 1', miss='Yield of step 1=50', bad='Yield of step 1=50; Yield of step 2=130')),
 ('Overall Yield', 'Yield of step 1=0.5 (0 to 1); Yield of step 2=0.3 (0 to 1)', {'Overall yield': '15 %'}, {}),
 ('Overall Yield', 'Yield of step 1=80; Yield of step 3=50; Overall=20', {'Yield of step 2': '50 %'}, dict(bad='Yield of step 1=80; Yield of step 3=50; Overall=90')),
 ('Mole Fraction', '', {'Mole fraction of A': '0.0164', 'Mole fraction of B': '0.984'}, dict(paper='Jun21 P3 9', marks=1, table=[['', '1.0', '100.0'], ['', '30.0', '50.0']], zero=[['', '0', '100.0'], ['', '30.0', '50.0']], miss=[['', '1.0', '100.0'], ['', '30.0', '']], bad=[['', '1.0', '100.0'], ['', '-30', '50.0']])),
 ('Mole Fraction', '', {'Mole fraction of A': '0.133', 'Mole fraction of B': '0.867'}, dict(paper='Jun23 P3 28', marks=1, table=[['1', '', ''], ['6.5', '', '']], miss=[['1', '', '']])),
 ('Mole Fraction', 'Total pressure=200', {'Mole fraction of A': '0.667', 'Mole fraction of B': '0.333', 'Partial pressure of A': '133 kPa', 'Partial pressure of B': '66.7 kPa'}, dict(table=[['', '2.00', 'H2'], ['', '16.0', 'O2']])),
 ('% Uncertainty', 'Uncertainty each time=0.001; Value measured=0.146; Result found=89', {'Percentage uncertainty': '0.68 %', 'Uncertainty in result': '0.61'}, dict(miss='Uncertainty each time=0.001; Result found=89')),        # .6849 %, .6096
 ('% Uncertainty', "Uncertainty each time=0.05; Value measured=25.0; 2nd one's unc=0.15; 2nd value=24.50", {'Percentage uncertainty': '0.20 %', '2nd % uncertainty': '0.61 %', 'Total % uncertainty': '0.81 %'}, dict(paper='Jun23 P1 6.6', marks=1, miss="Uncertainty each time=0.05; Value measured=25.0; 2nd one's unc=0.15")),
 ('Relative Atomic Mass', 'Relative atomic mass=47.8', {'Abundance of 46': '8.0 %', 'Abundance of 47': '8.0 %', 'Abundance of 48': '80.0 %', 'Abundance of 49': '4.0 %'},
  dict(paper='Jun21 P1 2.3', marks=3, table=[['46', '2'], ['47', '2'], ['48', ''], ['49', '1']], miss='', bad='Relative atomic mass=49.5')),
 ('Relative Atomic Mass', 'Abundances=Percent', {'Abundance of 86': '6.0 %', 'Abundance of 87': '12.0 %', 'Relative atomic mass': '87.8'},
  dict(paper='Jun23 P1 9.4', marks=3, table=[['86', '', '1'], ['87', '', '2'], ['88', '82', '']], miss=[['86', '', '1'], ['87', '', ''], ['88', '82', '']], bad=[['86', '', '1'], ['87', '10', '2'], ['88', '82', '']], zero=[['86', '', '0'], ['87', '', '2'], ['88', '82', '']])),
 ('Relative Atomic Mass', 'Relative atomic mass=63.6; Abundances=Percent', {'Abundance': '31.0 %'}, dict(table=[['63', '69'], ['65', '']], bad='Relative atomic mass=60; Abundances=Percent')),
 ('Calorimetry q=mcDT', 'What=The sub; Power=2.4 kW; Time it is on=100; Mass that=103; Mr of it=H2O', {'Heat gained': '240 kJ', 'Enthalpy change': '42 kJ mol-1'},
  dict(paper='Jun23 P3 5.1', marks=3, unit='What=The sub; Power=2400 W; Time it is on=100; Moles that=5.722', zero='Time it is on', miss='What=The sub; Power=2.4 kW', work=['41.94'], bad='Power=2.4 kW; Time it is on=100; Mass that=103; Mr of it=H2O')),
 ('Calorimetry q=mcDT', 'Power=50.0; Time it is on=5.00 min; Mass heated=200', {'Heat gained': '15.0 kJ', 'Change (a fall is -)': '17.9 K'}, {}),       # 50*300; /(200*4.18)
 ('Bond Enthalpies', "Another step=-83", {'DH of the reaction': '163 kJ mol-1'}, dict(paper='Jun21 P2 4.1', marks=3, table=[[R, '6', '715'], [R, '6', '218'], [P, '3', '348'], [P, '3', '612'], [P, '6', '412']], work=['+(-83)'])),
 ('Bond Enthalpies', "DH=163; Another step=-83", {'Bond enthalpy': '348 kJ mol-1'}, dict(table=[[R, '6', '715'], [R, '6', '218'], [P, '3', ''], [P, '3', '612'], [P, '6', '412']])),
 ('Kc', 'Volume=45.0 cm3', {'A at the start': '0.0375 mol', 'B at the start': '0.0390 mol', 'Kc': '1.81 mol dm-3'}, dict(paper='Jun24 P2 2.1', marks=1, table=[['2', '', '0.0145'], ['1', '', '0.0275'], ['1', '0', '0.0115'], ['3', '', '0.0345']], bad=[['2', '', '0.0145'], ['1', '0.0390', '0.0275'], ['1', '0', '0.0215'], ['3', '', '0.0345']])),
 ('Kc', 'Table in terms=x mol of C', {'A at equilibrium': '1-x/2 mol', 'B at equilibrium': '1-x mol', 'C at equilibrium': 'x mol', 'D at equilibrium': 'x/2 mol'},
  dict(paper='Jun21 P2 5.1', marks=3, table=[['1', '1', ''], ['2', '1', ''], ['2', '0', ''], ['1', '0', '']], miss=[['1', '1', ''], ['2', '', ''], ['2', '', '']], bad=[['1', '1', '0.5'], ['2', '1', ''], ['2', '', '']])),
 ('Kc', 'Table in terms=x is', {'A at equilibrium': '0.5-x mol', 'B at equilibrium': '0.8-3x mol', 'C at equilibrium': '0.1+2x mol'}, dict(table=[['1', '0.5', ''], ['3', '0.8', ''], ['2', '0.1', '']])),
 ('Kp', 'Table in terms=x mol of A', {'A at equilibrium': 'x mol', 'C at equilibrium': '4-2x mol'}, dict(table=[['1', '2', ''], ['', '', ''], ['2', '', '']], work=['Total=4-x'])),
 ('Kp', 'Table in terms=x mol of B', {'A at equilibrium': '0.5+x/2 mol', 'B at equilibrium': 'x mol', 'C at equilibrium': '1-x mol'}, dict(table=[['1', '1', ''], ['2', '1', ''], ['2', '', '']])),
 ('Kp', 'Table in terms=x mol of D', {'A at equilibrium': '2-x mol', 'C at equilibrium': '2x mol', 'D at equilibrium': 'x mol'}, dict(table=[['1', '2', ''], ['', '', ''], ['2', '', ''], ['1', '', '']])),
 ('Kc', 'Table in terms=x mol of E', {'A at equilibrium': '1-x mol', 'C at equilibrium': 'x mol', 'E at equilibrium': 'x mol'}, dict(table=[['1', '1', ''], ['', '', ''], ['1', '', ''], ['', '', ''], ['1', '', '']])),
 ('Cell from Half-Cells', '', {'EMF of the cell': '0.78 V', 'Oxidised, at the -': 'Fe', 'Reduced, at the +': 'VO2+'},
  dict(paper='Jun24 P1 6.3', marks=3, table=[['Fe^2+', 'Fe', '-0.44'], ['VO^2+', 'V^3+', '0.34']], work=['Cell: Fe(s)|Fe2+(aq)||VO2+(aq),H+(aq),V3+(aq)|Pt(s)', 'At the - electrode: Fe -> Fe2+ + 2e-', 'VO2+ + 2H+ + e- -> V3+ + H2O', 'Overall: 2VO2+ + 4H+ + Fe -> 2V3+ + 2H2O + Fe2+'],
   miss=[['Fe^2+', 'Fe', ''], ['VO^2+', 'V^3+', '0.34']], bad=[['Fe', 'Fe^2+', '-0.44'], ['VO^2+', 'V^3+', '0.34']])),
 ('Cell from Half-Cells', '', {'EMF of the cell': '1.23 V', 'Oxidised, at the -': 'H2', 'Reduced, at the +': 'O2'},
  dict(table=[['O2', 'H2O', '1.23'], ['H^+', 'H2', '0']], work=['Cell: Pt(s)|H2(g)|H+(aq)||O2(g)|H+(aq),H2O(l)|Pt(s)', 'At the - electrode: H2 -> 2H+ + 2e-', 'O2 + 4H+ + 4e- -> 2H2O', 'Overall: O2 + 2H2 -> 2H2O'], bad=[['O2', 'H2O', '1.23'], ['H^+', 'H2', '1.23']])),
 ('Cell from Half-Cells', '', {'EMF of the cell': '0.56 V', 'Oxidised, at the -': 'Fe2+', 'Reduced, at the +': 'Cr2O72-'},
  dict(table=[['Cr2O7^2-', 'Cr^3+', '1.33'], ['Fe^3+', 'Fe^2+', '0.77']], work=['Pt(s)|Fe2+(aq),Fe3+(aq)||', 'Cr2O72- + 14H+ + 6e- -> 2Cr3+ + 7H2O', 'Overall: Cr2O72- + 14H+ + 6Fe2+ -> 2Cr3+ + 7H2O + 6Fe3+'])),
 ('Cell from Half-Cells', '', {'EMF of the cell': '1.23 V'}, dict(table=[['O2', 'OH^-', '0.40'], ['H2O', 'H2', '-0.83']], work=['Cell: Pt(s)|H2(g)|OH-(aq),H2O(l)||O2(g)|H2O(l),OH-(aq)|Pt(s)', 'O2 + 4e- + 2H2O -> 4OH-', 'At the - electrode: H2 + 2OH- -> 2H2O + 2e-', 'Overall: O2 + 2H2 -> 2H2O'])),
 ('Cell from Half-Cells', '', {'EMF of the cell': '1.29 V', 'Oxidised, at the -': 'Cd'}, dict(table=[['NiO(OH)', 'Ni(OH)2', '0.48'], ['Cd(OH)2', 'Cd', '-0.81']],
  work=['Cd + 2OH- -> Cd(OH)2 + 2e-', 'Overall: 2NiO(OH) + 2H2O + Cd -> 2Ni(OH)2 + Cd(OH)2'])),
 ('Cell from Half-Cells', '', {'EMF of the cell': '1.24 V', 'Oxidised, at the -': 'C6H12O6', 'Reduced, at the +': 'O2'}, dict(paper='Jun20 P1 11.4', marks=2, table=[['CO2', 'C6H12O6', '-0.01'], ['O2', 'H2O', '1.23']],
  work=['Cell: Pt(s)|C6H12O6(aq),H+(aq)|CO2(g)||O2(g)|H+(aq),H2O(l)|Pt(s)', 'C6H12O6 + 6H2O -> 6CO2 + 24H+ + 24e-'])),      # (its E values are not given: made up)
 ('Oxidation State', 'Formula=Cr(NH3)6^3+', {'Oxidation state of Cr': '+3'}, dict(paper='Jun23 P1 1.4', marks=1, work=['NH3 is neutral'])),
 ('Oxidation State', 'Formula=PtCl2(NH3)2', {'Oxidation state of Pt': '+2'}, dict(bad='Formula=CCl2(NH3)2')),
 ('Oxidation State', 'Formula=NH4VO3', {'Oxidation state of V': '+5'}, dict(bad='Formula=AgClO3')),
 ('Oxidation State', 'Formula=CrO2Cl2', {'Oxidation state of Cr': '+6'}, dict(bad='Formula=Cu(OCl)2')),
 ('Oxidation State', 'Formula=CuSCN', {'Oxidation state of Cu': '+1'}, dict(bad='Formula=Cu(ClO)2')),
 ('Oxidation State', 'Formula=Fe(CN)6^4-', {'Oxidation state of Fe': '+2'}, {}),
 ('Oxidation State', 'Formula=Co(H2O)4Cl2^+', {'Oxidation state of Co': '+3'}, {}),
 ('Oxidation State', 'Formula=(NH4)2Fe(SO4)2.6H2O', {'Oxidation state of Fe': '+2'}, {}),
 ('Oxidation State', 'Formula=Fe(C2O4)3^3-', {'Oxidation state of Fe': '+3'}, {}),
 ('Oxidation State', 'Formula=Ni(CO)4', {'Oxidation state of Ni': '0'}, {}),
 ('Conc. from Absorbance', 'Conc. at point 1=0; Absorbance at point 1=0; Conc. at point 2=0.400; Absorbance at point 2=0.800; Absorbance, sample=0.500', {'Conc. of the sample': '0.250 mol dm-3'},
  dict(unit='Conc. at point 1=0; Absorbance at point 1=0; Conc. at point 2=400 mmol dm-3; Absorbance at point 2=0.800; Absorbance, sample=0.500', miss='Conc. at point 1=0; Absorbance at point 1=0', bad='Conc. at point 1=0.4; Absorbance at point 1=0; Conc. at point 2=0.400; Absorbance at point 2=0.800; Absorbance, sample=0.500')),
 ('Kw of Pure Water', 'pH=6.77', {'Kw': '2.88x10-14 mol2 dm-6'}, dict(work=['Kw=[H+][OH-]', 'neutral'])),       # 10^-13.54
 ('Combustion Analysis', 'It contains=C, H and O; Mass burned=1.50; Mass of CO2=1.89; Mass of H2O=0.643', {'Empirical formula': 'C3H5O4'}, dict(paper='Jun20 P2 8.1', marks=5, work=['0.913'])),
 ('n or M in a Formula', 'The formula is=a salt; Mr of all=210.0; The rest=C6H8O7', {'n': '1'}, dict(paper='Jun20 P2 8.2', marks=2)),
 ('% Uncertainty', 'Uncertainty each time=0.15; Value measured=33.50', {'Percentage uncertainty': '0.45 %'}, dict(paper='Jun20 P1 8.2', marks=1)),
 ('Oxidation State', 'Formula=Co(NH3)5ClCl2', {'Oxidation state of Co': '+3'}, dict(paper='Jun20 P3 19', marks=1)),
 ('Ideal Gas pV=nRT', 'Pressure=100; Volume=348 cm3; Temperature=298; Another=Yes; Gas in=5; Other in=2; Mass of other=0.832', {'Mr of other': '148'}, dict(paper='Jun24 P1 9.4', marks=6)),
 ('Moles', 'Moles=0.0375; Volume of solution=25.0', {'Concentration': '1.50 mol dm-3'}, dict(paper='Jun24 P2 2.1', marks=1)),
 ('Kw of Pure Water', 'Kw=5.48e-14', {'pH': '6.63'}, dict(paper='Jun21 P1 6.3', marks=4, work=['neutral'])),       # sqrt = 2.34e-7
 ('Limiting Reactant', 'Mass of A=0.600; Mr of A=Mg(OH)2; A in=1; Moles of B=0.0100; B in=2', {'In excess': 'A'}, dict(paper='Jun23 P3 6.1', marks=2, miss='Mass of A=0.600; Mr of A=Mg(OH)2; A in=1; Moles of B=0.0100; B in=2; Mr of product=95.3')),
 ('Stability of Benzene', 'DH of cyclohexene=-120; Double=3; DH of benzene=-208', {'Expected DH': '-360 kJ mol-1', 'More stable by': '152 kJ mol-1'}, dict(miss='DH of cyclohexene=-120; DH of benzene=-208', bad='DH of cyclohexene=120; Double=3; DH of benzene=-208', zero='DH of benzene')),
 ('% Uncertainty', 'Uncertainty each time=0.001; Value measured=0.146; Result found=75', {'Uncertainty in result': '0.51'}, dict(paper='Jun23 P2 7.3', marks=2)),
 ('Kw of Pure Water', 'Kw=2.92e-14', {'pH': '6.77'}, dict(paper='Jun24 P1 7.1', marks=3, work=['Kw=[H+][OH-]'])),
 # --- every option of every choice
 ('Molecular Formula', 'Empirical=CH2O; Mr, or=60; The value=Mr', {'Molecular formula': 'C2H4O2'}, {}),
 ('Rate Equation', 'Rate constant=2.0; Order for A=0; Concentration of B=0.10; Order for B=1; Concentration of C=0.20; Order for C=2', {'Rate': '0.0080 mol dm-3 s-1'}, {}),     # 2*0.1*0.04
 ('Rate Equation', 'Rate constant=2.0; Order for A=0; Concentration of B=0.10; Order for B=1; Concentration of C=0.20; Order for C=1', {'Rate': '0.040 mol dm-3 s-1'}, {}),
 ('ln k Graph: Gradient', 'The graph is=Use; 1/T at point 1=0.00300; ln k at point 1=-5.00; 1/T at point 2=0.00330; ln k at point 2=-8.00', {'Activation energy Ea': '83.1 kJ mol-1'}, {}),       # -3/0.0003
 ('ln k Graph: Data', 'Second=ln k', {'Activation energy Ea': '55.3 kJ mol-1'}, dict(table=[['300', '-6.908'], ['320', '-5.521']])),
 ('Kc', 'The table is in=mol dm', {'Kc': '0.80 mol dm-3'}, dict(table=[['1', '', '0.20'], ['', '', ''], ['2', '', '0.40']])),
 ('Kc', 'Table in terms=x mol of A', {'A at equilibrium': 'x mol', 'C at equilibrium': '2-2x mol'}, dict(table=[['1', '1', ''], ['', '', ''], ['2', '', '']])),
 ('Kc', 'Table in terms=x mol of B', {'A at equilibrium': '1+x mol', 'B at equilibrium': 'x mol', 'C at equilibrium': '2-x mol'}, dict(table=[['1', '3', ''], ['1', '2', ''], ['1', '', '']])),
 ('Kc', 'Table in terms=x mol of D', {'A at equilibrium': '1.6-2x mol', 'C at equilibrium': 'x-0.2 mol', 'D at equilibrium': 'x mol'}, dict(table=[['2', '1.2', ''], ['', '', ''], ['1', '', ''], ['1', '0.2', '']])),
 ('Kp', 'The table=partial; Pressures are in=MPa', {'Kp': '0.80 MPa'}, dict(table=[['1', '', '0.20'], ['', '', ''], ['2', '', '0.40']])),
 ('Kp', 'The table=partial; Pressures are in=atm', {'Kp': '0.80 atm'}, dict(table=[['1', '', '0.20'], ['', '', ''], ['2', '', '0.40']])),
 ('Kp', 'Table in terms=x is', {'A at equilibrium': '1-2x mol', 'C at equilibrium': '3x mol'}, dict(table=[['2', '1', ''], ['', '', ''], ['3', '', '']])),
 ('Kp', 'Table in terms=x mol of C', {'A at equilibrium': '1-2x/3 mol', 'C at equilibrium': 'x mol'}, dict(table=[['2', '1', ''], ['', '', ''], ['3', '', '']])),
 ('Kp', 'Table in terms=x mol of E', {'A at equilibrium': '1-x mol', 'C at equilibrium': '3x mol', 'E at equilibrium': 'x mol'}, dict(table=[['1', '1', ''], ['', '', ''], ['3', '', ''], ['', '', ''], ['1', '', '']])),
 ('K of Another Equation', 'K given=4.0; Its unit=none; The new=rev', {'New K': '0.25'}, {}),
 ('K of Another Equation', 'K given=4.0; Its unit=mol dm; with its=2', {'New K': '16 mol2 dm-6'}, {}),
 ('Titration Curve', 'Acid=Strong; Conc. of acid=0.100; Volume of acid=25.0; Conc. of base=0.100; Volume added=20.0', {'pH': '1.95'}, {}),       # 5.0e-4/0.0450
 ('Titration Curve', 'Acid=Strong; Conc. of acid=0.100; Volume of acid=25.0; Base=Weak; Conc. of base=0.100', {'Volume at equivalence': '25.0 cm3', 'pH at the start': '1.00'}, {}),
 # --- The third round: a number typed in the box next to the right one (June 2017 and 2018), each with two others worked by hand
 ('Born-Haber Cycle', 'DH of formation=-602; Atomisation of metal=150; 1st ion=736; 2nd ion=1450; Metal ions=1; or bond=496; 1st elec=-142; 2nd elec=844; Non-metal ions=1', {'Lattice enthalpy': '-3888 kJ mol-1'}, dict(paper='Jun18 P1 1.2', marks=3, work=['of formation. Dissociation'])),       # 248 for an atom
 ('Born-Haber Cycle', 'DH of formation=-602; Atomisation of metal=150; 1st ion=736; 2nd ion=1450; Metal ions=1; Atomisation non=496; 1st elec=-142; 2nd elec=844; Non-metal ions=1', {'Lattice enthalpy': '-4136 kJ mol-1'}, dict(work=['Atomisation 496: taken for 1 atom'])),
 ('Born-Haber Cycle', 'DH of formation=-416; Atomisation of metal=109; 1st ion=494; Metal ions=2; or bond=498; 1st elec=-142; 2nd elec=844; Non-metal ions=1', {'Lattice enthalpy': '-2573 kJ mol-1'}, {}),      # -416-(2*603+249+702)
 ('Born-Haber Cycle', 'DH of formation=-411; Atomisation of metal=107; 1st ion=496; Metal ions=1; or bond=242; 1st elec=-349; Non-metal ions=1', {'Lattice enthalpy': '-786 kJ mol-1'}, {}),
 ('Born-Haber Cycle', 'DH of formation=-641; Atomisation of metal=150; 1st ion=736; Metal ions=1; Atomisation non=121; 1st elec=-364; Non-metal ions=2', {'Lattice enthalpy': '-1041 kJ mol-1'}, dict(work=["The charges don't balance"])),     # (no 2nd ionisation)
 ('Calorimetry q=mcDT', 'or its volume=100; Specific=4.2; Change=3.2; or volume of sol=25; and its conc=0.80; DH is for=water; Water from=2', {'Enthalpy change': '-34 kJ mol-1'}, dict(paper='Jun18 P3 4.5', marks=5, acc=0, work=['For 1 mol of water formed', '33.6'])),
 ('Calorimetry q=mcDT', 'Mass heated=50.0; Change=6.50; Moles that=0.0250; DH is for=water; Water from=1', {'Enthalpy change': '-54.3 kJ mol-1'}, dict(miss='Mass heated=50.0; Change=6.50; Moles that=0.0250; DH is for=water')),      # 1.3585/0.0250
 ('Calorimetry q=mcDT', 'Mass heated=100; Change=4.00; Moles that=0.0100; DH is for=water; Water from=3', {'Enthalpy change': '-55.7 kJ mol-1'}, {}),       # 1.672/0.0300
 ('Calorimetry q=mcDT', 'What=A cal; Heat capacity=0.500; Change=2.00; Moles that=0.0100; DH is for=water; Water from=2', {'Enthalpy change': '-50.0 kJ mol-1'}, {}),
 ('Calorimetry q=mcDT', 'Mass heated=25.0; Change=6.50; or volume of sol=25.0; and its conc=1.00', {'Enthalpy change': '-27.2 kJ mol-1'}, dict(work=['two solutions mixed count together', 'not of water formed'])),
 ('Titration', 'Conc. in burette=0.0200; Titre=26.50; Equations=One, less; Burette in=2; Sample in equation=5; Moles of the other=5.225e-4; Volume of sample=25.0; Made up to=250; Mr=Na2C2O4; Mass of whole=1.90', {'Percentage by mass': '56.6 %'}, dict(paper='Jun17 P1 11.1', marks=8)),
 ('Titration', 'Conc. in burette=0.0200; Titre=26.50; Burette in=2; Sample in equation=5; Volume of sample=25.0; Made up to=250; Mr=Na2C2O4; Mass of whole=1.90', {'Percentage by mass': '93.4 %'}, dict(work=['nothing else in it reacts'])),
 ('Titration', 'Conc. in burette=0.100; Titre=20.0; Equations=One, less; Burette in=1; Sample in equation=1; Moles of the other=5.00e-4; Volume of sample=25.0', {'Conc. of sample': '0.0600 mol dm-3'}, dict(miss='Conc. in burette=0.100; Titre=20.0; Equations=One, less; Burette in=1; Sample in equation=1; Volume of sample=25.0', bad='Conc. in burette=0.100; Titre=20.0; Equations=One, less; Burette in=1; Sample in equation=1; Moles of the other=5.00e-3; Volume of sample=25.0')),
 ('Titration', 'Conc. in burette=0.0100; Titre=30.0; Equations=One, less; Burette in=1; Sample in equation=5; Moles of the other=5.00e-4; Volume of sample=25.0', {'Conc. of sample': '0.0400 mol dm-3'}, {}),
 ('Arrhenius Equation', 'Rate constant=0.028; or ln A=16.9; Temperature=25 \xb0C', {'Activation energy Ea': '51 kJ mol-1'}, dict(paper='Jun17 P2 3.2', marks=4)),        # (16.9+3.576)*8.31*298
 ('Arrhenius Equation', 'Rate constant=0.028; Arrhenius constant A=16.9; Temperature=25 \xb0C', {'Activation energy Ea': '16 kJ mol-1'}, dict(work=['Check the unit: Arrhenius constant A=16.9'])),
 ('Arrhenius Equation', 'or ln k=-6.00; or ln A=24.0; Temperature=300', {'Activation energy Ea': '74.8 kJ mol-1'}, {}),     # 30*8.31*300
 ('Arrhenius Equation', 'or ln A=30.0; Activation=80.0; Temperature=320', {'Rate constant k': '0.919 s-1'}, {}),     # e^(30-30.084)
 ('Hess: Same Products', '', {'DH of the reaction': '-116 kJ mol-1'}, dict(paper='Jun17 P3 1.2', marks=2, table=[['R', '1', '-155'], ['P', '1', '-39']], work=['to the same products'], miss=[['R', '1', '-155'], ['P', '1', '']])),
 ('Hess: Same Products', '', {'DH of the reaction': '-77.4 kJ mol-1'}, dict(table=[['R', '1', '-66.1'], ['P', '1', '11.3']])),
 ('Hess: Same Products', 'DH of=-77.4', {'Its enthalpy change': '11.3 kJ mol-1'}, dict(table=[['R', '1', '-66.1'], ['P', '1', '']])),
 ('Hess: Formation Data', '', {'DH of the reaction': '116 kJ mol-1'}, dict(table=[['R', '1', '-155'], ['P', '1', '-39']], work=['enthalpies of formation'])),
 ('Moles', 'Mass=1.08; Mr=278.2; Volume of solution=100; Such ions=2', {'Conc. of the ion': '0.0776 mol dm-3'}, dict(paper='Jun17 P3 26', marks=1)),
 ('Moles', 'Mass=1.08; Mr=278.2; Volume of solution=100', {'Concentration': '0.0388 mol dm-3'}, dict(work=['Of the whole formula'])),
 ('Moles', 'Mass=5.30; Mr=Na2CO3; Volume of solution=250; Such ions=2', {'Conc. of the ion': '0.400 mol dm-3', 'Moles of the ion': '0.100 mol'}, {}),
 ('Moles', 'Moles=0.0200; Such ions=3', {'Moles of the ion': '0.0600 mol'}, {}),
 ('Ideal Gas pV=nRT', 'Pressure=101; Volume=? cm3; Temperature=25 \xb0C; Another=Yes; Gas in=1; Other in=2; Mass of other=250 mg; Mr of other=Na', {'Volume of gas': '133 cm3'}, dict(paper='Jun18 P1 8.2', marks=6)),
 ('Ideal Gas pV=nRT', 'Pressure=101; Volume=? cm3; Temperature=25 \xb0C; Another=Yes; Gas in=1; Other in=1; Mass of other=250 mg; Mr of other=Na', {'Volume of gas': '267 cm3'}, dict(work=['Taken as 1 : 1'])),
 ('Reacting Mass, Yield', 'Moles of reactant=0.100; Reactant in=1; Product in=1; Mr of product=44.0', {'Mass of product': '4.40 g'}, dict(work=['Taken as 1 : 1', '100 % is taken'])),
 # --- what was taken without a word
 ('Titration Curve', 'Acid=Strong; Conc. of acid=0.0500; Volume of acid=25.0; H+ per=2; Conc. of base=0.100; Volume added=25.0', {'pH': '7.00'}, {}),      # H2SO4
 ('Titration Curve', 'Acid=Strong; Conc. of acid=0.0500; Volume of acid=25.0; Conc. of base=0.100; Volume added=25.0', {'pH': '12.40'}, dict(work=['H+ from each acid: 1', 'Kw taken'])),
 ('Titration Curve', 'Acid=Strong; Conc. of acid=0.100; Volume of acid=20.0; H+ per=2; Conc. of base=0.200', {'Volume at equivalence': '20.0 cm3', 'pH at the start': '0.70'}, {}),
 ('Titration Curve', 'Acid=Strong; Conc. of acid=0.100; Volume of acid=25.0; Conc. of base=0.0500; OH- per=2', {'Volume at equivalence': '25.0 cm3'}, {}),
 ('Gas Volume (24 dm3)', 'Volume=480', {'Moles of gas': '20.0 mol'}, dict(work=['Check the unit: Volume of gas=480 dm3'])),
 ('Molecular Formula', 'Empirical=CH2O; Mr, or=181', {'Molecular formula': 'C6H12O6'}, dict(work=['6.03 is taken as 6'])),
 ('Buffer', 'Ka=1.74e-5; Conc. of salt=0.136; pH=3.87', {'Conc. of weak acid': '1.05 mol dm-3'}, dict(paper='Jun17 P1 2.1', marks=3, acc=2, work=['No volumes'])),
 ('Buffer', 'pKa=4.76; Conc. of weak acid=0.200; Conc. of salt=0.100', {'pH': '4.46'}, {}),       # 4.76-log 2
 ('Buffer', 'pKa=4.76; Conc. of weak acid=0.100; Conc. of salt=0.300', {'pH': '5.24'}, {}),
 # --- rows added to forms
 ('Mole Fraction', 'Total pressure=150; Mole fraction of A=0.80', {'Partial pressure of A': '120 kPa', 'Partial pressure of B': '7.50 kPa', 'Partial pressure of C': '22.5 kPa'}, dict(paper='Jun18 P1 2.1', marks=3, table=[['', '', ''], ['1', '', ''], ['3', '', '']], bad=[['2', '', ''], ['1', '', '']])),
 ('Mole Fraction', 'Total pressure=200; Mole fraction of A=0.40', {'Mole fraction of B': '0.400', 'Partial pressure of B': '80.0 kPa', 'Partial pressure of C': '40.0 kPa'}, dict(table=[['', '', ''], ['2', '', ''], ['1', '', '']])),
 ('Mole Fraction', 'Mole fraction of A=0.25', {'Mole fraction of B': '0.750'}, dict(table=[['', '', ''], ['1', '', '']])),
 ('Rate Equation', 'Concentration of A=0.50; Order for A=2; New rate=1.7', {'New concentration of A': '0.65 mol dm-3'}, dict(paper='Jun17 P2 2.3', marks=2)),
 ('Rate Equation', 'Concentration of A=0.100; Order for A=1; New rate=0.250', {'New concentration of A': '0.0250 mol dm-3'}, dict(bad='Concentration of A=0.100; Order for A=0; New rate=0.250')),
 ('Rate Equation', 'Concentration of A=0.200; Order for A=2; New rate=4.00', {'New concentration of A': '0.400 mol dm-3'}, dict(miss='Order for A=2; New rate=4.00')),
 ('Calorimetry q=mcDT', 'or its volume=0.025; Change=6.0', {}, dict(work=['Check the unit: or its volume=0.025 cm3. Is it in dm3'])),
 ('Arrhenius Equation', 'Rate constant k=1.20e5; Arrhenius constant A=3.00e11; Activation energy Ea=52000', {}, dict(work=['Check the unit: Activation', 'Is it in J mol-1?'])),
 # --- 2.1, wrong answers and refusals mended. True masses for the precise Mr: 1H 1.00782503, 12C 12, 14N 14.0030740, 16O 15.9949146 (AME tables), added up
 # by a script of their own. Figures: "work" has the unit behind the number, so that a 0 too many fails (an answer is compared as a number)
 ('Gas Volume (24 dm3)', 'Moles of gas=0.0100', {'Volume of gas': '0.240 dm3'}, dict(work=['=0.24=0.240 dm3'], zero='Moles of gas', miss='Mr of gas=44.0', bad='Moles=-0.0100')),
 ('Gas Volume (24 dm3)', 'Moles of gas=1.25', {'Volume of gas': '30.0 dm3'}, dict(work=['=30=30.0 dm3'])),
 ('Gas Volume (24 dm3)', 'Moles of gas=1.5', {'Volume of gas': '36 dm3'}, dict(work=['=1.5x24=36 dm3'])),
 ('Gas Volume (24 dm3)', 'Moles of gas=0.55', {'Volume of gas': '13 dm3'}, dict(work=['=13.2=13 dm3', '(13.2)'])),       # two figures given
 ('Gas Volume (24 dm3)', 'Mass of gas=8.80; Mr of gas=CO2', {'Moles of gas': '0.200 mol', 'Volume of gas': '4.80 dm3'}, dict(work=['=4.8=4.80 dm3'], unit='Mass of gas=0.00880 kg; Mr of gas=44.0')),
 ('Gas Volume (24 dm3)', 'Moles of gas=0.0500; Volume of 1 mol=24.5', {'Volume of gas': '1.23 dm3'}, dict(work=['=1.225=1.23 dm3'])),
 ('Gas Volume (24 dm3)', 'Volume of gas=480 cm3', {'Moles of gas': '0.0200 mol'}, dict(work=['=0.0200 mol'])),
 ('Moles', 'Moles=0.0250; Such ions=6', {'Moles of the ion': '0.150 mol'}, dict(work=['=0.15=0.150 mol'])),
 ('Reacting Mass, Yield', 'Moles of reactant=0.0250; Reactant in=1; Product in=6; Mr of product=CO2', {'Mass of product': '6.60 g'}, dict(work=['=6.6=6.60 g'])),
 ('Precise Mr', 'Precise Mr=74.0368', {'Molecular formula': 'C3H6O2'}, dict(work=['=74.0368'], zero='Precise Mr', miss='', bad='Precise Mr=-74.0368')),
 ('Precise Mr', 'Precise Mr=74.0368; Precise Ar of H=1.0078', {'Molecular formula': 'C3H6O2'}, {}),        # six H, each 0.000025 out
 ('Precise Mr', 'Precise Mr=74.0374; Precise Ar of H=1.00794', {'Molecular formula': 'C3H6O2'}, {}),       # 36+6.04764+31.9898
 ('Precise Mr', 'Precise Mr=74.037', {'Molecular formula': 'C3H6O2'}, {}),
 ('Precise Mr', 'Precise Mr=142.1722', {'Molecular formula': 'C10H22'}, {}),
 ('Precise Mr', 'Precise Mr=123.0320', {'Molecular formula': 'C6H5NO2'}, {}),
 ('Precise Mr', 'Precise Mr=151.0633; Precise Ar of H=1.0078; Precise Ar of N=14.003; Precise Ar of O=15.995', {'Molecular formula': 'C8H9NO2'}, {}),
 ('Precise Mr', 'Precise Mr=180.0423', {'Molecular formula': 'C9H8O4'}, {}),
 ('Precise Mr', 'Precise Mr=342.1186; Precise Ar of H=1.00794', {'Molecular formula': 'C12H22O11'}, {}),       # 144+22.17468+175.9439; eleven O
 ('Precise Mr', 'Precise Mr=43.9898', {'Molecular formula': 'CO2'}, {}),
 ('Precise Mr', 'Precise Mr=28.0061', {'Molecular formula': 'N2'}, dict(bad='Precise Mr=63.9619')),       # (sulfur dioxide)
 ('Precise Mr', 'Precise Mr=27.9949', {'Molecular formula': 'CO'}, dict(bad='Precise Mr=64.0080')),       # (chloroethane)
 ('Precise Mr', 'Precise Mr=17.0265', {'Molecular formula': 'NH3'}, dict(bad='Precise Mr=33.9877')),      # (hydrogen sulfide)
 ('Precise Mr', 'Precise Mr=62.9956', {'Molecular formula': 'HNO3'}, dict(bad='Precise Mr=78.0236')),     # (a chloropropane)
 ('Precise Mr', 'Precise Mr=60.0216; Precise Ar of O=15.9949', {'Molecular formula': 'C2H4O2'}, dict(work=['H=1.00794 here'])),
 ('Precise Mr', 'Precise Mr=164.0698', {}, dict(work=['Only C, H, N and O tried', 'More than one fits', 'C7H8N4O: ', 'C6H12O5: '])),        # 84+8.0626+56.0123+15.9949; 72+12.09528+79.9745
 ('Precise Mr', 'Precise Mr=164.0698; Precise Ar of N=', {'Molecular formula': 'C6H12O5'}, {}),      # (an empty row: without N)
 ('Precise Mr', 'Precise Mr=142.1716', {'Molecular formula': 'C10H22'}, dict(work=['H=1.0078 here'], bad='Precise Mr=74.0369')),        # 120+22.1716; C3H6O2 is 74.0368
 ('Precise Mr', 'Precise Mr=74.0366; Precise Ar of H=1.0078', {'Molecular formula': 'C3H6O2'}, dict(work=['Only C, H, N and O tried'], bad='Precise Mr=76.0347')),     # 36+6.0468+31.9898; (propanethiol, C3H8S)
 ('Precise Mr', 'Precise Mr=88.0524; Precise Ar of H=1.008; Precise Ar of O=15.995', {'Molecular formula': 'C4H8O2'}, dict(bad='Precise Mr=88.0532')),       # the true mass, Ar with 3 places
 ('Kp', 'The table=partial', {'Kp': '23.0 kPa'}, dict(table=[['0', '', ''], ['', '', ''], ['1', '', '23.0']], work=['Kp=(pC)', '=23=23 kPa'], miss=[['', '', ''], ['', '', ''], ['1', '', '23.0']])),
 ('Kp', 'Total pressure=60.0', {'Partial pressure of C': '30.0 kPa', 'Kp': '900 kPa2'}, dict(table=[['0', '', ''], ['', '', ''], ['1', '', '0.300'], ['1', '', '0.300']], bad=[['0', '', ''], ['', '', ''], ['1', '', '-0.300'], ['1', '', '0.300']])),
 ('Kp', 'Total pressure=9.00', {'Partial pressure of C': '6.00 kPa', 'Partial pressure of D': '3.00 kPa', 'Kp': '108 kPa3'}, dict(table=[['0', '', ''], ['', '', ''], ['2', '', '0.200'], ['1', '', '0.100']])),       # 36*3
 ('Kp', 'The table=partial; Pressures=Pa; Kp=3600', {'Partial pressure of C': '60.0 Pa', 'Partial pressure of D': '60.0 Pa'}, dict(table=[['0', '', ''], ['', '', ''], ['1', '0', ''], ['1', '0', '']], work=['Let x be the change in pressure (Pa)'])),
 ('Kp', 'The table=partial; Kp=0.0500', {'Partial pressure of A': '20.0 kPa'}, dict(table=[['1', '30.0', ''], ['', '', ''], ['0', '', '']], work=['={1}/{(30-x)}=0.05'])),       # 1/20
 ('Kc', 'The table is in=mol dm', {'Kc': '2500 mol-2 dm6'}, dict(table=[['2', '', '0.0200'], ['', '', ''], ['0', '', '']], work=['Kc={1}/{[A]2}'], zero=[['2', '', '0'], ['', '', ''], ['0', '', '']], miss=[['2', '', '0.0200'], ['', '', ''], ['', '', '']], bad=[['0', '', ''], ['', '', ''], ['0', '', '']])),
 ('Kc', 'Volume=0.250', {'Kc': '0.0400 mol2 dm-6'}, dict(table=[['0', '', ''], ['', '', ''], ['1', '', '0.0500'], ['1', '', '0.0500']], work=['Kc=[C][D]'], unit='Volume=250 cm3')),       # .2^2
 ('Kc', 'Kc=0.0400', {'Volume': '0.250 dm3'}, dict(table=[['0', '', ''], ['', '', ''], ['1', '', '0.0500'], ['1', '', '0.0500']])),
 ('Kc', 'The table is in=mol dm; Kc=0.0400', {'Concentration of D': '0.160 mol dm-3'}, dict(table=[['0', '', ''], ['0', '', ''], ['1', '', '0.250'], ['1', '', '']])),
 ('Oxidation State', 'Formula=CH2O', {'Oxidation state of C': '0'}, dict(work=['The total is the charge, 0', 'C=0-(0)=0'])),
 ('Oxidation State', 'Formula=H2SO4', {'Oxidation state of S': '+6'}, dict(work=['S=0-(-6)=+6'])),
 # faults an independent check found (December): the pH values are from the balance of all the charges, solved by bisection in Python
 ('Titration Curve', 'Acid=Weak; Conc. of acid=0.150; Volume of acid=20.0; Ka=3.98e-3; Conc. of base=0.120; Volume added=1.50', {'pH': '1.76'}, dict(work=["isn't small beside"])),       # Ka[HA]/[A-] says 0.98, lower than before any alkali
 ('Titration Curve', 'Acid=Weak; Conc. of acid=0.150; Volume of acid=20.0; Ka=3.98e-3; Conc. of base=0.120', {'Volume at equivalence': '25.0 cm3', 'pH at the start': '1.65', 'pH at half-equivalence': '2.46'}, dict(work=['pH=pKa=2.4', "isn't small beside"])),
 ('Titration Curve', 'Acid=Weak; Conc. of acid=0.0800; Volume of acid=20.0; Ka=1.34e-5; Conc. of base=0.110; Volume added=0.100', {'pH': '3.10'}, dict(work=["isn't small beside"])),
 ('Titration Curve', 'Acid=Weak; Conc. of acid=0.0800; Volume of acid=20.0; Ka=1.34e-5; Conc. of base=0.110; Volume added=8.00', {'pH': '4.96'}, {}),       # half-way the usual equation holds
 ('Titration Curve', 'Acid=Weak; Conc. of acid=0.0800; Volume of acid=20.0; Ka=1.34e-5; Conc. of base=0.110; Volume added=14.546', {'pH': '8.83'}, dict(work=['charges in balance'])),
 ('Titration Curve', 'Acid=Weak; Conc. of acid=0.0800; Volume of acid=20.0; Ka=1.34e-5; Conc. of base=0.110; Volume added=14.545', {'pH': '8.72'}, dict(work=['charges in balance'])),
 ('Titration Curve', 'Acid=Strong; Conc. of acid=0.0500; Volume of acid=20.0; Conc. of base=0.0500; Volume added=20.0001', {'pH': '7.26'}, dict(work=["water's own"])),
 ('Titration Curve', 'Acid=Weak; Conc. of acid=0.080; Volume of acid=20.0; Ka=1.3e-5; Conc. of base=0.0621', {'Volume at equivalence': '26 cm3'}, {}),       # 25.76: the 2 figures of 0.080
 ('Titration Curve', 'Acid=Weak; Conc. of acid=0.0800; Volume of acid=20.0; Ka=1.3e-5; Conc. of base=0.0621', {'Volume at equivalence': '25.8 cm3'}, {}),       # Ka's 2 figures have no part in it
 ('Buffer', 'Ka=3.98e-3; Conc. of weak acid=0.150; Volume of acid=20.0; Conc. of alkali=0.120; Its volume=1.50', {'pH': '1.76'}, dict(work=["isn't small beside"], bad='Ka=3.98e-3; Moles of weak acid=0.00300; Moles of salt=1.80e-4')),
 ('Buffer', 'Ka=3.98e-3; Conc. of weak acid=0.0100; Conc. of salt=0.0100; Volume of acid=50.0; Volume of salt=50.0', {'pH': '2.74'}, {}),       # .00500 each: H2+.00898H-1.99e-5=0
 ('Weak Acid: Ka, pH', 'pH=6.70; Concentration=0.00200', {'Ka': '1.49x10-11 mol dm-3'}, dict(work=["Less the water's own"], bad='pH=7.60; Concentration=0.0300')),       # H 2.00e-7, A- 1.49e-7
 ('Weak Acid: Ka, pH', 'Ka=1.34e-5; Conc. before=0.300; Volume before=50.0; Total volume=250', {'pH': '3.05'}, dict(bad='Ka=1.34e-5; Conc. before=0.300; Volume before=250; Total volume=50.0')),       # .06
 ('pH of a Strong Acid', 'Conc. before=0.300; Volume before=50.0; Total volume=250', {'pH': '1.22'}, dict(bad='Conc. before=0.300; Volume before=250; Total volume=50.0')),
 ('pH of a Strong Base', 'Conc. before=0.300; Volume before=50.0; Total volume=250', {'pH': '12.78'}, dict(bad='Conc. before=0.300; Volume before=250; Total volume=50.0')),
 ('Arrhenius Equation', 'Rate constant k=4.10e-4 mol-1 dm3 s-1; Activation=71.5; Temperature=320', {'Arrhenius constant A': '1.95x108 mol-1 dm3 s-1'}, {}),
 ('Arrhenius Equation', 'Arrhenius=6.20e8 mol-1 dm3 s-1; Activation=71.5; Temperature=320', {'Rate constant k': '0.00130 mol-1 dm3 s-1'}, dict(work=['mol-1 dm3 s-1'])),
 ('Arrhenius Equation', 'Rate constant k=4.10e-4 mol-1 dm3 s-1; Arrhenius=1.95e8; Temperature=320', {'Activation energy Ea': '71.5 kJ mol-1'}, dict(work=['Give k and A the same unit'])),
 ('Arrhenius: Two k', 'k at temperature 1=3.20e-4; Temperature 1=300; k at temperature 2=1.50e-3; Temperature 2=318', {'Activation energy Ea': '68.0 kJ mol-1'}, dict(bad='k at temperature 1=3.20e-4; Temperature 1=300; k at temperature 2=1.50e-3; Temperature 2=318; Activation=95.0')),
 ('Gibbs Free Energy', 'Enthalpy=-73.4; Entropy=0; Temperature=295', {'Gibbs change DG': '-73.4 kJ mol-1'}, {}),       # 295 x 0 takes no figure from DH
 ('Rate from a Graph', 'Time at point 1=0; Value at point 1=0.450; Time at point 2=60.0; Value at point 2=0.150', {'Rate': '0.00500 s-1'}, dict(bad='Time at point 1=0; Value at point 1=0.450; Time at point 2=60.0; Value at point 2=-0.150')),
 ('Protons and Electrons', 'Atomic=118', {'Protons': '118'}, dict(bad='Atomic=119')),
 ('Mean Titre', '', {'Mean titre': '22.45 cm3'}, dict(table=[['', '', '22.40'], ['', '', '22.50']])),
 ('ln k Graph: Data', 'Second=ln k', {'Activation energy Ea': '91.9 kJ mol-1'}, dict(table=[['400', '-9.00'], ['440', '-6.40'], ['480', '-4.40']])),
 # a fraction as the equation's number: SO2 + 1/2 O2 = SO3 has its own K, in units to the power 1/2
 ('Kp', 'The table=partial', {'Kp': '1.47 kPa-1/2'}, dict(table=[['1', '', '12.0'], ['1/2', '', '26.0'], ['1', '', '90.0']], work=['Kp={(pC)}/{(pA)x(pB)^{1/2}}'], miss=[['1', '', '12.0'], ['1/2', '', ''], ['1', '', '']],
  bad=[['1', '', '12.0'], ['0.37', '', '26.0'], ['1', '', '90.0']], zero=[['1', '', '0'], ['1/2', '', '26.0'], ['1', '', '90.0']])),       # 90/(12 x 5.099)
 ('Kp', 'The table=partial; Kp=1.47', {'Partial pressure of B': '26.0 kPa'}, dict(table=[['1', '', '12.0'], ['0.5', '', ''], ['1', '', '90.0']], bad=[['1', '', '12.0'], ['-1/2', '', ''], ['1', '', '90.0']])),
 ('Kc', 'Volume=5.00', {'A at equilibrium': '1.60 mol', 'B at equilibrium': '1.80 mol', 'Kc': '1.31 mol-1 dm3'}, dict(table=[['1/2', '2.00', ''], ['3/2', '3.00', ''], ['1', '0', '0.800']], unit='Volume=5000 cm3')),       # 0.16/(0.32^0.5 x 0.36^1.5)
 ('Kc', 'The table is in=mol dm', {'Kc': '6.71'}, dict(table=[['1/2', '', '0.0400'], ['1/2', '', '0.0500'], ['1', '', '0.300']])),       # no unit: 0.3/(0.2 x 0.2236)
 ('Kc', 'The table is in=mol dm; Kc=0.100', {'Concentration of A': '0.772 mol dm-3', 'Concentration of C': '0.228 mol dm-3', 'Concentration of D': '0.114 mol dm-3'}, dict(table=[['1', '1.00', ''], ['', '', ''], ['1', '0', ''], ['1/2', '0', '']], work=['Solve: x=0.2283599'])),
 ('Kp', 'Kp=8.00', {'Total pressure': '162 kPa'}, dict(table=[['1', '', '0.600'], ['', '', ''], ['1', '', '0.800'], ['1/2', '', '0.400']], bad='Kp=-8.00')),       # q=(0.8/0.6)x(0.4/1.8)^0.5=0.6285, (8/q)^2
 ('Kc', 'Kc=0.500', {'Volume': '2.84 dm3'}, dict(table=[['1', '', '0.600'], ['', '', ''], ['1', '', '0.800'], ['1/2', '', '0.400']])),
 ('Kp', 'Total pressure=120', {'C at equilibrium': '0.600 mol', 'D at equilibrium': '0.300 mol', 'Kp': '1.70 kPa1/2'}, dict(table=[['2/2', '2.00', '1.40'], ['', '', ''], ['1', '0', ''], ['0.5', '0', '']])),
 ('Kp', 'Pressures=atm; The table=partial', {'Kp': '1.67 atm2/3'}, dict(table=[['1/3', '', '0.0270'], ['', '', ''], ['1', '', '0.500']])),       # 0.5/0.3
 ('Kc', 'Table in terms=x mol of A', {'A at equilibrium': 'x mol', 'B at equilibrium': 'x/2-0.5 mol', 'C at equilibrium': '2-x mol'}, dict(table=[['1', '2', ''], ['1/2', '0.5', ''], ['1', '0', '']])),
 ('Kc', 'Table in terms=x is the change', {'A at equilibrium': '2-x mol', 'B at equilibrium': '1-x/2 mol', 'C at equilibrium': 'x mol'}, dict(table=[['1', '2', ''], ['1/2', '1', ''], ['1', '0', '']])),
 ('Kc', 'The table is in=mol dm; Kc=400', {'Concentration of C': '0.200 mol dm-3'}, dict(table=[['4', '', '0.100'], ['', '', ''], ['2', '', '']], work=['(C)2=0.14x400'])),       # a power of 4 is written as one
 # DH typed on its own row, not in the table: DG to the places that it and T x DS have
 ('Gibbs from a Table', 'or DH=91.6; Temperature=298', {'DG': '27.5 kJ mol-1', 'DS': '215.1 J K-1 mol-1'}, dict(table=[[R, '1', '', '130.7'], [P, '1', '', '345.8']])),       # 91.6-64.10
 ('Gibbs from a Table', 'or DH=-46.1; Temperature=350', {'DG': '-11.6 kJ mol-1', 'DS': '-98.7 J K-1 mol-1'}, dict(table=[[R, '0.5', '', '191.6'], [R, '1.5', '', '130.6'], [P, '1', '', '193.0']], miss=[[R, '1', '', '191.6'], [P, '1', '', '']])),       # 34.545-46.1
 ('Gibbs from a Table', 'or DH=178.3; Temperature=900', {'DG': '34 kJ mol-1'}, dict(table=[[R, '1', '', '92.9'], [P, '1', '', '39.7'], [P, '1', '', '213.8']], zero='Temperature')),       # 178.3-145
 ('Gibbs from a Table', 'or DH=92; Temperature=298', {'DG': '28 kJ mol-1'}, dict(table=[[R, '1', '', '130.7'], [P, '1', '', '345.8']])),
 ('Hess: Formation Data', 'DH=-92.4', {'DfH': '-46.2 kJ mol-1'}, dict(table=[[R, '1', '0'], [R, '3', '0'], [P, '2', '']])),
 ('Hess: Formation Data', 'DH=-571.6', {'DfH': '-285.8 kJ mol-1'}, dict(table=[[R, '2', '0'], [R, '1', '0'], [P, '2', '']], unit='DH=-571600 J mol-1')),
 ('Hess: Formation Data', 'DH=-1250.0', {'DfH': '-625.0 kJ mol-1'}, dict(table=[[R, '2', '0'], [P, '2', '']])),
 # a sum keeps its decimals, however small an abundance is
 ('Relative Atomic Mass', 'Abundances=Percent; Relative atomic mass=55.91', {'Abundance': '2.12 %'}, dict(table=[['54', '5.85'], ['56', '91.75'], ['57', ''], ['58', '0.28']], bad='Abundances=Percent; Relative atomic mass=60.2')),
 ('Relative Atomic Mass', 'Abundances=Percent', {'Relative atomic mass': '195.12'}, dict(table=[['189.96', '0.02'], ['193.96', '32.97'], ['194.96', '33.83'], ['195.96', '25.24'], ['197.97', '7.94']], work=['/100'])),       # 195.1207
 ('Relative Atomic Mass', '', {'Relative atomic mass': '39.13'}, dict(table=[['39', '93.26'], ['40', '0.01'], ['41', '6.73']])),       # 39.1347
 ('Relative Atomic Mass', '', {'Relative atomic mass': '63.5'}, dict(table=[['62.9', '69.15'], ['64.9', '30.85']])),       # masses to 1 place: 63.517
 ('Relative Atomic Mass', '', {'Relative atomic mass': '20.2'}, dict(table=[['20', '453.2'], ['21', '1.4'], ['22', '46.3']])),       # heights: 20.188
 ('Relative Atomic Mass', '', {'Relative atomic mass': '7.0'}, dict(table=[['6', '0.02'], ['7', '1.98']])),       # 1 part in 100: 6.99
 # the tangent's gradient has a unit, the one picked for the rate
 ('Rate from a Graph', 'Time at point 1=1.50 min; Value at point 1=0.640; Time at point 2=9.50 min; Value at point 2=0.160; Rate=? min-1', {'Gradient of tangent': '-0.0600 min-1', 'Rate': '0.0600 min-1'}, dict(work=["per minute"])),
 ('Rate from a Graph', 'Time at point 1=1.50 min; Value at point 1=0.640; Time at point 2=9.50 min; Value at point 2=0.160', {'Gradient of tangent': '-0.00100 s-1', 'Rate': '0.00100 s-1'}, dict(work=["per second"])),
 ('Rate from a Graph', 'Time at point 1=0; Value at point 1=0.10; Time at point 2=2.0 min; Value at point 2=0.46; Rate=? min-1', {'Gradient of tangent': '0.18 min-1', 'Rate': '0.18 min-1'}, {}),
 ('Rate from a Graph', 'Time at point 1=0; Value at point 1=12.0; Value at point 2=48.0; Gradient of tangent=3.00', {'Time at point 2': '12.0 s', 'Rate': '3.00 s-1'}, {}),
 ('Rate from a Graph', 'Time at point 1=0; Value at point 1=5.0; Time at point 2=30; Value at point 2=5.0', {'Rate': '0 s-1'}, {}),
]
WORDS = {'vaporisation': 'Calorimetry', 'solubility': 'Moles', 'heater': 'Calorimetry', 'hydrolysed': 'Back Titration', 'anhydrous': 'n or M', 'back titration': 'Back Titration', 'excess': 'Back Titration', 'gas volumes': 'Reacting Gas',
 'combustion analysis': 'Combustion Analysis', 'hydrocarbon': 'CxHy', 'mole fraction': 'Mole Fraction', 'overall yield': 'Overall Yield', 'cell representation': 'Cell from', 'ligand': 'Oxidation State', 'atomisation': 'Bond Enthalpies', 'isotopes': 'Relative Atomic Mass',
 'colorimeter': 'Conc. from', 'mean titre': 'Mean Titre', 'relative atomic mass': 'Relative Atomic', 'limiting reagent': 'Limiting', 'percentage by mass': 'Mr from', 'equilibrium constant': 'Kc', 'rate constant': 'Rate Equation', 'minimum temperature': 'Gibbs', 'ph': 'pH',
 'ph of water': 'Kw', 'standard electrode potential': 'Cell EMF', 'mean bond enthalpy': 'Bond', 'enthalpies of formation': 'Hess', 'relative molecular mass': 'Mr from', 'gradient': 'Rate from', 'ionic product': 'Kw', 'mass number': 'Protons'}
# the specification's calculation terms: each is among the first three science rows of HOME's search
TERMS = '''Moles: mole, amount of substance, avogadro constant, concentration, number of particles, solubility, moles of ions, number of atoms, number of molecules, molar mass, mass of solute, mol dm
Reacting Mass, Yield: percentage yield, reacting mass, theoretical yield, mass of product, theoretical mass, stoichiometry, yield
Limiting Reactant: limiting reactant, limiting reagent, excess reagent, in excess
Titration: titration, titre, burette, pipette, volumetric flask, redox titration, manganate, thiosulfate, iodine, purity, percentage purity, second titration, neutralisation, potassium manganate, standard solution, iron tablets
Back Titration: back titration, aspirin, unreacted acid, excess acid, hydrolysed, saponification
Mean Titre: mean titre, concordant, concordant titres, average titre, rough titration
Dilution: dilution, dilute solution, water added
Ideal Gas pV=nRT: ideal gas, ideal gas equation, gas constant, volatile liquid, gas syringe
Gas Volume: molar gas volume, gas volume
Reacting Gas Volumes: reacting gas volumes, volume of oxygen, gas left
CxHy from Gas Volumes: hydrocarbon formula, hydrocarbon
Combustion Analysis: combustion analysis, complete combustion
Empirical Formula: empirical formula, water of crystallisation, percentage composition, percentage by mass composition, hydrated salt, simplest ratio
Molecular Formula: molecular formula, molecular ion, molecular ion peak
n or M in a Formula: identify metal, homologous series, alkane, alkene
Mr from a Formula: relative molecular mass, relative formula mass, mr
Overall Yield: overall yield, multi step synthesis, synthesis
Mole Fraction: mole fraction, partial pressure of a gas, mixture of gases
Atom Economy: atom economy, desired product
Balance an Equation: balance, balance equation, half equation, ionic equation, redox equation
% Uncertainty: percentage uncertainty, uncertainty, apparatus error, percentage error
Relative Atomic Mass: relative atomic mass, isotope abundance, isotopic abundance, isotopes, relative abundance
Time of Flight: time of flight, tof, mass spectrometer, kinetic energy of ion, flight tube
Protons and Electrons: protons, neutrons, electrons, mass number, atomic number
Precise Mr: precise mr, high resolution mass spectrometry
Calorimetry: calorimetry, specific heat capacity, heat change, temperature change, enthalpy of combustion, enthalpy of neutralisation, calorimeter, heat capacity, spirit burner, molar enthalpy change
Hess: hess, hess law, enthalpy of formation, enthalpy change, standard enthalpy, standard enthalpy of formation, enthalpy cycle, heat of reaction
Bond Enthalpies: bond enthalpy, mean bond enthalpy, bond energy, bonds broken
Stability of Benzene: benzene, hydrogenation, delocalisation, cyclohexene, kekule
Born-Haber Cycle: born haber, lattice enthalpy, lattice formation, lattice dissociation, electron affinity, ionisation energy, atomisation, enthalpy of atomisation, bond dissociation, lattice enthalpy of formation, second electron affinity
Enthalpy of Solution: enthalpy of solution, enthalpy of hydration, hydration, dissolving
Entropy Change: entropy, entropy change, standard entropy
Gibbs Free Energy: gibbs, free energy, feasible, feasibility, gibbs free energy, temperature at which feasible, spontaneous
Rate Equation: rate equation, rate constant, units of k, overall order, order of reaction, new concentration
Orders from Rates: orders, initial rates, order with respect, initial rate method, deduce order
Rate from a Graph: rate from graph, tangent, initial rate of reaction, concentration time graph
Arrhenius: arrhenius, activation energy, arrhenius constant, pre exponential factor
Kc: kc, equilibrium constant, equilibrium mixture, equilibrium, equilibrium moles, homogeneous equilibrium
Kp: kp, partial pressure, total pressure
K of Another Equation: reverse equation, reversed reaction
pH and : ph, hydrogen ion concentration, h concentration
pH of a Strong Acid: strong acid, diprotic acid, ph of hydrochloric acid, ph of sulfuric acid
pH of a Strong Base: strong base, strong alkali, ph of sodium hydroxide, barium hydroxide
Kw of Pure Water: kw, ionic product, ionic product of water, pure water, neutral
Weak Acid: weak acid, ka, pka, acid dissociation constant, ethanoic acid
Buffer: buffer, buffer solution, acidic buffer, ph of buffer
Strong Acid + Base: mixing acid and base, excess alkali, ph of mixture
Titration Curve: titration curve, ph curve, indicator, equivalence point, half equivalence, end point
Cell EMF: emf, standard electrode potential, electrode potential, electrochemical cell, cell potential
Cell from Half-Cells: cell representation, half cell, oxidising agent, reducing agent, conventional representation, fuel cell
Oxidation State: oxidation state, oxidation number, complex ion, ligand
Colour: energy of light absorbed, d electron transition, visible light, wavelength absorbed
Conc. from Absorbance: colorimeter, colorimetry, absorbance, calibration curve, calibration graph
Rf Value: rf value, chromatography, tlc, thin layer chromatography, solvent front, retention
ln k Graph: arrhenius plot, ln k, ln a'''
