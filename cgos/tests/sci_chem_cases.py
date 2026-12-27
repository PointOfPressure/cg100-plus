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
 # Edexcel 9CH0 and OCR A H432: worked out in v210chem_check.py (-w writes them)
 ('Moles', 'Moles=0.0250', {'Number of particles': '1.51x1022'}, dict(zero='Moles', board='Edexcel')),
 ('Moles', 'Mass=1.38; Mr=Na', {'Moles': '0.0600 mol', 'Number of particles': '3.61x1022'}, dict(work=['NA'], unit='Mass=0.00138 kg; Mr=Na', miss='Mr=Na', board='OCR')),
 ('Moles', 'Number of p=3.01e21', {'Moles': '0.00500 mol'}, dict(bad='Number of p=-3', board='OCR')),
 ('Moles', 'Number of p=9.03e22; Mr=CO2', {'Moles': '0.150 mol', 'Mass': '6.60 g'}, dict(board='Edexcel')),
 ('Moles', 'Mass=5.00; Mr=(NH4)2MoO4', {'Moles': '0.0255 mol'}, dict(board=['Edexcel', 'OCR'])),
 ('Ideal Gas pV=nRT', 'Pressure=100 kPa; Volume=2.50 dm3; Temp=298 K', {'Moles of gas': '0.101 mol'}, dict(work=['8.314'], unit='Pressure=100000 Pa; Volume=0.00250 m3; Temp=25 °C', zero='Temp', board='OCR')),
 ('Ideal Gas pV=nRT', 'Volume=1.00 dm3; Temp=300 K; Moles=0.0500', {'Pressure': '125 kPa'}, dict(miss='Volume=1.00 dm3; Temp=300 K', board='OCR')),
 ('Ideal Gas pV=nRT', 'Pressure=101 kPa; Temp=350 K; Moles=0.120', {'Volume of gas': '3.46 dm3'}, dict(bad='Pressure=-101 kPa; Temp=350 K; Moles=0.120', board='OCR')),
 ('Ideal Gas pV=nRT', 'Pressure=120 kPa; Volume=0.850 dm3; Moles=0.0400', {'Temperature': '307 K'}, dict(board='OCR')),
 ('Ideal Gas pV=nRT', 'Pressure=100 kPa; Volume=85.0 cm3; Temp=371 K; Mass=0.215', {'Moles of gas': '0.00276 mol', 'Mr of gas': '78.0'}, dict(board='OCR')),
 ('Mr from a Formula', 'Formula=Ce(SO4)2', {'Mr': '332.2'}, dict(miss='', board='Edexcel')),
 ('Mr from a Formula', 'Formula=UF6', {'Mr': '352.1'}, dict(board='OCR')),
 ('Mr from a Formula', 'Formula=GdCl3', {'Mr': '263.7'}, dict(board='OCR')),
 ('Mr from a Formula', 'Formula=Nd2O3', {'Mr': '336.0'}, dict(board='Edexcel')),
 ('Mr from a Formula', 'Formula=TmBr3', {'Mr': '408.7'}, dict(board='Edexcel')),
 ('Gas Volume (24 dm3)', 'Another=Yes; Gas in=1; Other in=2; Mass of other=0.276 g; Mr of other=NaHCO3', {'Volume of gas': '0.0394 dm3', 'Moles of gas': '0.00164 mol'}, dict(zero='Gas in', miss='Another=Yes; Gas in=1; Other in=2; Mr of other=NaHCO3', board='OCR')),
 ('Gas Volume (24 dm3)', 'Another=Yes; Gas in=3; Other in=2; Moles of other=0.0200', {'Volume of gas': '0.720 dm3'}, dict(bad='Another=Yes; Gas in=-3; Other in=2; Moles of other=0.0200', board='Edexcel')),
 ('Gas Volume (24 dm3)', 'Volume of gas=480 cm3; Another=Yes; Gas in=1; Other in=1; Mr of other=Mg', {'Mass of other': '0.486 g'}, dict(unit='Volume of gas=0.480 dm3; Another=Yes; Gas in=1; Other in=1; Mr of other=Mg', board='Edexcel')),
 ('Gas Volume (24 dm3)', 'Volume of gas=360 cm3; Another=Yes; Gas in=3; Other in=2; Mass of other=0.270 g', {'Mr of other': '27.0'}, dict(board='OCR')),
 ('Gas Volume (24 dm3)', 'Volume of gas=1.20 dm3; Mr of gas=CO2', {'Moles of gas': '0.0500 mol', 'Mass of gas': '2.20 g'}, dict(board=['Edexcel', 'OCR'])),
 ('Gas Volume (24 dm3)', 'Moles of gas=0.0150', {'Volume of gas': '0.360 dm3'}, dict(work=['=0.36=0.360 dm3'], board='Edexcel')),
 ('Gas Volume (24 dm3)', 'Moles of gas=2.5', {'Volume of gas': '60.0 dm3'}, dict(work=['=60=60.0 dm3'], board='OCR')),
 ('Gas Volume (24 dm3)', 'Mass of gas=6.40; Mr of gas=O2', {'Moles of gas': '0.200 mol', 'Volume of gas': '4.80 dm3'}, dict(work=['=4.8=4.80 dm3'], unit='Mass of gas=0.00640 kg; Mr of gas=O2', board=['Edexcel', 'OCR'])),
 ('Precise Mr', 'or a formula=C3H6O2', {'Precise Mr': '74.0368'}, dict(work=['3x12+6x1.00783+2x15.9949'], miss='', bad='or a formula=C2H5Cl', board='Edexcel')),
 ('Precise Mr', 'or a formula=CH3(CH2)4CH3; Precise Ar of H=1.0078', {'Precise Mr': '86.1092'}, dict(bad='or a formula=C6H14; Precise Mr=86.1096', board='Edexcel')),
 ('Precise Mr', 'or a formula=CO(NH2)2; Precise Ar of H=1.00794; Precise Ar of N=14.0067', {'Precise Mr': '60.0401'}, dict(miss='or a formula=CO(NH2)2; Precise Ar of N=', board='Edexcel')),
 ('Precise Mr', 'or a formula=HNO3; Precise Ar of H=1.0078; Precise Ar of O=15.995', {'Precise Mr': '62.9959'}, dict(bad='or a formula=NH4Cl', board='Edexcel')),
 ('Precise Mr', 'or a formula=H2O', {'Precise Mr': '18.0106'}, dict(zero='or a formula', board='Edexcel')),
 ('Precise Mr', 'Precise Mr=88.0522; Precise Ar of H=1.0078', {'Molecular formula': 'C4H8O2'}, dict(zero='Precise Mr', board='Edexcel')),
 ('Precise Mr', 'Precise Mr=88.0522', {'Molecular formula': 'C4H8O2'}, dict(bad='Precise Mr=88', board='Edexcel')),
 ('Precise Mr', 'Precise Mr=60.0575', {'Molecular formula': 'C3H8O'}, dict(work=['=60.0575'], board='Edexcel')),
 ('Precise Mr', 'Precise Mr=89.0485', {'Molecular formula': 'C3H7NO2'}, dict(board='Edexcel')),
 ('Precise Mr', 'Precise Mr=122.0368; Precise Ar of N=', {'Molecular formula': 'C7H6O2'}, dict(board='Edexcel')),
 ('Atom Economy', 'Mr of desired=CaO; Product in=1; Mr of other product 1=CO2; 1 in=1', {'Atom economy': '56.0 %'}, dict(work=['sum of Mr of products'], miss='Mr of desired=CaO; Product in=1; Mr of other product 1=CO2', board='OCR')),
 ('Atom Economy', 'Mr of desired=Fe; Product in=2; Mr of other product 1=CO2; 1 in=3', {'Atom economy': '45.8 %'}, dict(zero='Product in', board='Edexcel')),
 ('Atom Economy', 'Mr of desired=C2H5Br; Product in=1', {'Atom economy': '100 %'}, dict(work=['No other product'], bad='Mr of desired=-5; Product in=1', board='Edexcel')),
 ('Atom Economy', 'Mr of desired=TiCl4; Product in=1; Mr of other product 1=CO; 1 in=2', {'Atom economy': '77.2 %'}, dict(board='OCR')),
 ('Atom Economy', 'Mr of desired=N2H4; Product in=1; Mr of other product 1=NaCl; 1 in=1; Mr of other product 2=H2O; 2 in=1', {'Atom economy': '29.5 %'}, dict(board=['Edexcel', 'OCR'])),
 ('Mean Titre', '', {'Mean titre': '24.21 cm3'}, dict(table=[['', '', '24.10'], ['', '', '24.32'], ['', '', '24.80']], work=['the two closest', '0.22'], miss=[['', '', '24.10']], bad=[['', '', '24.10'], ['', '', '24.35'], ['', '', '24.60']], board='OCR')),
 ('Mean Titre', '', {'Mean titre': '19.50 cm3'}, dict(table=[['20.10', '0.50', ''], ['40.05', '20.10', ''], ['19.40', '0.00', '']], work=['the two closest'], board='OCR')),
 ('Mean Titre', '', {'Mean titre': '25.50 cm3'}, dict(table=[['', '', '26.30'], ['', '', '25.40'], ['', '', '25.60'], ['', '', '25.95']], board='OCR')),
 ('Mean Titre', '', {'Mean titre': '22.48 cm3'}, dict(table=[['', '', '22.90'], ['', '', '22.45'], ['', '', '22.50']], work=['Concordant titres'], board='OCR')),
 ('Mean Titre', '', {'Mean titre': '18.92 cm3'}, dict(table=[['', '', '18.85'], ['', '', '18.99']], board='OCR')),
 ('Mean Titre', '', {'Mean titre': '24.15 cm3'}, dict(table=[['', '', '24.10'], ['', '', '24.20'], ['', '', '24.80']], bad=[['', '', '24.10'], ['', '', '24.32'], ['', '', '24.80']], board='Edexcel')),
 ('% Uncertainty', 'Result=52.3; Accepted=57.1', {'Percentage error': '8.41 %'}, dict(zero='Accepted', miss='Accepted=57.1', board='Edexcel')),
 ('% Uncertainty', 'Uncertainty each=0.5; Number=2; Value measured=6.5; Result=52.3; Accepted=57.1', {'Percentage error': '8.41 %', 'Percentage uncertainty': '15.4 %'}, dict(work=['within the uncertainty'], bad='Result=52.3; Accepted=-57.1', board='OCR')),
 ('% Uncertainty', 'Uncertainty each=0.5; Number=2; Value measured=6.5; Result=40.0; Accepted=57.1', {'Percentage error': '29.9 %'}, dict(work=['more than the uncertainty'], board='OCR')),
 ('% Uncertainty', 'Value measured=337; Accepted=334', {'Percentage error': '0.898 %'}, dict(board='Edexcel')),
 ('% Uncertainty', 'Uncertainty each=0.05; Number=2; Value measured=24.60; 2nd one=0.06; 2nd value=25.0; Result=0.1023; Accepted=0.1000', {'Percentage error': '2.30 %', 'Total % uncertainty': '0.647 %'}, dict(work=['more than the uncertainty'], board=['Edexcel', 'OCR'])),
 ('Molecular Formula', 'Empirical=CH2O; Mr=180', {'Molecular formula': 'C6H12O6'}, dict(miss='Mr=180', board='Edexcel')),
 ('Molecular Formula', 'Empirical=C2H5; Mr=58.0', {'Molecular formula': 'C4H10'}, dict(bad='Empirical=C2H5; Mr=70', board='OCR')),
 ('Protons and Electrons', 'or symbol=Fe^3+; Mass number=56', {'Protons': '26', 'Neutrons': '30', 'Electrons': '23', 'Configuration': '1s2 2s2 2p6 3s2 3p6 3d5'}, dict(work=['before 3d'], miss='Mass number=56', board='OCR')),
 ('Protons and Electrons', 'Atomic=24', {'Configuration': '1s2 2s2 2p6 3s2 3p6 3d5 4s1'}, dict(bad='or symbol=H^2+', board='Edexcel')),
 ('Protons and Electrons', 'or symbol=Cu', {'Protons': '29', 'Configuration': '1s2 2s2 2p6 3s2 3p6 3d10 4s1'}, dict(bad='or symbol=Cu; Atomic=29', board='Edexcel')),
 ('Protons and Electrons', 'or symbol=Cu^2+', {'Electrons': '27', 'Configuration': '1s2 2s2 2p6 3s2 3p6 3d9'}, dict(board='OCR')),
 ('Protons and Electrons', 'Atomic=35; Charge=-1', {'Electrons': '36', 'Configuration': '1s2 2s2 2p6 3s2 3p6 3d10 4s2 4p6'}, dict(zero='Atomic', board='OCR')),
 ('Protons and Electrons', 'or symbol=NH4^+', {'Protons': '11', 'Electrons': '10'}, dict(work=['7+1x4=11'], board=['Edexcel', 'OCR'])),
 ('Protons and Electrons', 'or symbol=SO4^2-; Mass number=96', {'Protons': '48', 'Neutrons': '48', 'Electrons': '50'}, dict(work=['total of all the atoms'], board=['Edexcel', 'OCR'])),
 ('Protons and Electrons', 'or symbol=Ga^3+', {'Electrons': '28', 'Configuration': '1s2 2s2 2p6 3s2 3p6 3d10'}, dict(board='Edexcel')),
 ('Protons and Electrons', 'or symbol=P', {'Configuration': '1s2 2s2 2p6 3s2 3p3'}, dict(board='OCR')),
 ('Protons and Electrons', 'or symbol=Ag', {'Protons': '47', 'Electrons': '47'}, dict(work=['up to krypton'], board='Edexcel')),
 ('Calorimetry Q=mcDT', 'Mass heated=50.0; Change=6.2; Moles that=0.0250', {'Heat gained': '1.30 kJ', 'Enthalpy change': '-51.8 kJ mol-1'}, dict(work=['Q='], zero='Moles that', board='Edexcel')),
 ('Hess: Any Cycle', '', {'DH of the reaction': '-74.8 kJ mol-1'}, dict(table=[['R', '1', '-393.5'], ['R', '2', '-285.8'], ['P', '1', '-890.3']], miss=[['R', '1', ''], ['R', '2', '-285.8'], ['P', '1', '-890.3']], board='OCR')),
 ('Hess: Any Cycle', 'DH of the reaction=-74.8', {'Its enthalpy change': '-285.8 kJ mol-1'}, dict(table=[['R', '1', '-393.5'], ['R', '2', ''], ['P', '1', '-890.3']], bad=[['R', '1', '-393.5'], ['R', '2', ''], ['P', '1', '']], board='Edexcel')),
 ('Hess: Any Cycle', '', {'DH of the reaction': '178.4 kJ mol-1'}, dict(table=[['R', '1', '-17.6'], ['P', '1', '-196.0']], zero=[['R', '0', '-17.6'], ['P', '1', '-196.0']], board='Edexcel')),
 ('Hess: Any Cycle', 'DH of the reaction=-114.0', {'Its enthalpy change': '24.0 kJ mol-1'}, dict(table=[['R', '2', '-55.5'], ['R', '1', '45.0'], ['P', '2', '']], board='OCR')),
 ('Hess: Any Cycle', '', {'DH of the reaction': '-847.6 kJ mol-1'}, dict(table=[['R', '2', '-834.9'], ['P', '1', '-822.2']], board=['Edexcel', 'OCR'])),
 ('Entropy Change', '', {'DSsystem': '-242.8 J K-1 mol-1'}, dict(table=[['R', '1', '186.2'], ['R', '2', '205.0'], ['P', '1', '213.6'], ['P', '2', '69.9']], work=['DSsystem=sum S'], miss=[['R', '1', '186.2'], ['P', '1', ''], ['P', '2', '']], board='Edexcel')),
 ('Gibbs Free Energy', 'Enthalpy=178; Entropy=161; Temp=298 K', {'Gibbs change DG': '130 kJ mol-1'}, dict(work=['TxDSsystem', 'is positive: not feasible'], miss='Enthalpy=178; Temp=298 K', board='Edexcel')),
 ('Gibbs Free Energy', 'Find=T; Enthalpy=178; Entropy=161', {'Temperature': '1110 K'}, dict(work=['Feasible above'], bad='Find=T; Enthalpy=178; Entropy=-161', board='OCR')),
 ('Gibbs Free Energy', 'Enthalpy=-92.0; Entropy=-199; Temp=298 K', {'Free energy DG': '-32.7 kJ mol-1'}, dict(work=['is negative: feasible'], board='OCR')),
 ('Gibbs from a Table', 'Temp=298 K', {'DG': '130.5 kJ mol-1', 'DH': '178.3 kJ mol-1', 'DSsystem': '160.4 J K-1 mol-1'}, dict(table=[['R', '1', '-1206.9', '92.9'], ['P', '1', '-635.1', '39.7'], ['P', '1', '-393.5', '213.6']], work=['DH-TDSsystem'], miss=[['R', '1', '-1206.9', '92.9'], ['P', '1', '-635.1', '']], board='Edexcel')),
 ('Gibbs from a Table', 'Temp=1200 K', {'DG': '-14.2 kJ mol-1', 'DS': '160.4 J K-1 mol-1'}, dict(table=[['R', '1', '-1206.9', '92.9'], ['P', '1', '-635.1', '39.7'], ['P', '1', '-393.5', '213.6']], work=['is negative: feasible'], bad='or DH=100; Temp=1200 K', board='OCR')),
 ('DG Against T Graph', 'T at point 1=300 K; DG at point 1=118; T at point 2=800 K; DG at point 2=40.0', {'DH (the intercept)': '165 kJ mol-1', 'DSsystem (-gradient)': '156 J K-1 mol-1'}, dict(miss='T at point 1=300 K; DG at point 1=118', board='Edexcel')),
 ('Born-Haber Cycle', 'DH of form=-411; Atomisation of metal=107; 1st ion=496; Metal ions=1; Atomisation non=122; 1st el=-349; Non-metal=1', {'Lattice energy': '-787 kJ mol-1'}, dict(bad='DH of form=-411; Atomisation of metal=107; 1st ion=496; Metal ions=1; Atomisation non=122; Non-metal=1; Lattice energy=787', board='Edexcel')),
 ('Born-Haber Cycle', 'Lattice enthalpy=-2526; Atomisation of metal=148; 1st ion=738; 2nd ion=1451; Metal ions=1; Atomisation non=122; 1st el=-349; Non-metal=2', {'DH of formation': '-643 kJ mol-1'}, dict(miss='Lattice enthalpy=-2526; Atomisation of metal=148', board='OCR')),
 ('Enthalpy of Solution', 'Lattice enthalpy=-787; Hydration, +=-406; + ions=1; Hydration, -=-364; - ions=1', {'DH of solution': '17.0 kJ mol-1'}, dict(work=['DLEH'], bad='Lattice enthalpy=787; Hydration, +=-406; + ions=1; Hydration, -=-364; - ions=1', board='OCR')),
 ('Enthalpy of Solution', 'DH of sol=4; Hydration, +=-406; + ions=1; Hydration, -=-364; - ions=1', {'Lattice energy': '-774 kJ mol-1'}, dict(miss='DH of sol=4', board='Edexcel')),
 ('Rate Equation', 'Rate=2.40e-4; Concentration of A=0.100; Order for A=2; Concentration of B=0.200; Order for B=1', {'Rate constant k': '0.120 dm6 mol-2 s-1'}, dict(zero='Rate', board='OCR')),
 ('Rate Equation', 'Rate=2.40e-4; Concentration of A=0.100; Concentration of B=0.200; Order for B=1', {'Rate constant k': '0.0120 dm3 mol-1 s-1'}, dict(miss='Rate=2.40e-4; Order for B=1', board='Edexcel')),
 ('Rate Equation', 'Rate=2.40e-4; Order for A=0', {'Rate constant k': '2.40x10-4 mol dm-3 s-1'}, dict(board=['Edexcel', 'OCR'])),
 ('Rate Equation', 'Rate=2.40e-4; Concentration of A=0.100', {'Rate constant k': '0.00240 s-1'}, dict(board=['Edexcel', 'OCR'])),
 ('Rate Equation', 'Rate constant=0.0450; Concentration of A=0.200; Order for A=2; Concentration of B=0.300; Order for B=1', {'Rate': '5.40x10-4 mol dm-3 s-1'}, dict(board=['Edexcel', 'OCR'])),
 ('Orders from Rates', '', {'Order for A': '1', 'Order for B': '2', 'Rate constant k': '0.200 dm6 mol-2 s-1'}, dict(table=[['0.10', '0.10', '', '2.0e-4'], ['0.20', '0.10', '', '4.0e-4'], ['0.10', '0.20', '', '8.0e-4']], miss=[['0.10', '0.10', '', '2.0e-4']], board=['Edexcel', 'OCR'])),
 ('Arrhenius Equation', 'Pre-exp=2.50e13 s-1; Activation=95.0; Temp=310 K', {'Rate constant k': '0.00245 s-1'}, dict(zero='Temp', board='OCR')),
 ('Arrhenius Equation', 'Rate constant=1.20e-3 s-1; Activation=80.0; Temp=300 K', {'Pre-exp. A': '1.02x1011 s-1'}, dict(miss='Activation=80.0; Temp=300 K', board='OCR')),
 ('Arrhenius Equation', 'Rate constant=1.20e-3 s-1; Pre-exp=5.00e10 s-1; Temp=300 K', {'Activation energy': '78.2 kJ mol-1'}, dict(bad='Rate constant=-1.20e-3 s-1; Pre-exp=5.00e10 s-1; Temp=300 K', board='OCR')),
 ('Arrhenius: Two k', 'k at temperature 1=1.50e-3; Temperature 1=300 K; k at temperature 2=6.00e-3; Temperature 2=320 K', {'Activation energy Ea': '55.3 kJ mol-1'}, dict(zero='Temperature 1', board='OCR')),
 ('ln k Graph: Gradient', 'Gradient (=-12500; Intercept=29.5', {'Activation energy Ea': '104 kJ mol-1', 'Pre-exp. A': '6.48x1012 s-1'}, dict(bad='Gradient (=12500', board='OCR')),
 ('Arrhenius Equation', 'Rate constant=0.0125 dm3 mol-1 s-1; Constant A=4.00e9 dm3 mol-1 s-1; Temp=320 K', {'Activation energy': '70.4 kJ mol-1'}, dict(zero='Temp', board='Edexcel')),
 ('ln k Graph: Gradient', 'The graph is=Use two; 1/T at point 1=0.00300; ln k at point 1=-2.10; 1/T at point 2=0.00340; ln k at point 2=-7.30', {'Activation energy Ea': '108 kJ mol-1', 'Intercept (ln A)': '36.9'}, dict(miss='The graph is=Use two; 1/T at point 1=0.00300; ln k at point 1=-2.10', board='Edexcel')),
 ('ln k Graph: Data', 'Second=time; Temperatures in=°C', {'Activation energy Ea': '48.5 kJ mol-1', 'Gradient': '-5830 K'}, dict(table=[['20', '120'], ['30', '62'], ['40', '33.5'], ['50', '18.9']], work=['ln(1/t)', '20+273=293'], miss=[['20', '120']], bad=[['-300', '5'], ['20', '6']], board='Edexcel')),
 ('ln k Graph: Data', 'Second=time; Temperatures in=°C', {'Activation energy Ea': '48.5 kJ mol-1'}, dict(table=[['20', '120'], ['30', '62'], ['40', '33.5'], ['50', '18.9']], board='OCR')),
 ('ln k Graph: Data', 'Second=rate', {'Activation energy Ea': '56.4 kJ mol-1'}, dict(table=[['298', '1.1e-4'], ['308', '2.3e-4'], ['318', '4.6e-4']], work=['ln(rate)', "A can't be found"], zero=[['298', '0'], ['308', '2.3e-4']], board='OCR')),
 ('ln k Graph: Data', 'Second=rate', {'Activation energy Ea': '56.3 kJ mol-1'}, dict(table=[['298', '1.1e-4'], ['308', '2.3e-4'], ['318', '4.6e-4']], bad=[['298', '4.6e-4'], ['308', '2.3e-4']], board='Edexcel')),
 ('ln k Graph: Data', 'Second=ln k', {'Gradient': '-8410 K'}, dict(table=[['300', '-8.10'], ['320', '-6.35'], ['340', '-4.80']], board=['Edexcel', 'OCR'])),
 ('Rate from a Graph', 'What is=a vol; Time at point 1=0; Value at point 1=0; Time at point 2=40; Value at point 2=26', {'Rate': '0.650 cm3 s-1'}, dict(miss='What is=a vol; Time at point 1=0', unit='What is=a vol; Time at point 1=0 min; Value at point 1=0; Time at point 2=0.666667 min; Value at point 2=26', board='Edexcel')),
 ('Rate from a Graph', 'Time at point 1=0; Value at point 1=0.80; Time at point 2=40; Value at point 2=0.20', {'Gradient of tangent': '-0.0150 mol dm-3 s-1', 'Rate': '0.0150 mol dm-3 s-1'}, dict(bad='Time at point 1=40; Value at point 1=0.80; Time at point 2=40; Value at point 2=0.20', board='OCR')),
 ('Rate from a Graph', 'What is=a mass; Time at point 1=0 min; Value at point 1=126.40; Time at point 2=2 min; Value at point 2=125.20', {'Rate': '0.0100 g s-1'}, dict(board='OCR')),
 ('Rate from a Graph', 'What is=something; Time at point 1=10; Value at point 1=5.0; Time at point 2=30; Value at point 2=9.0', {'Rate': '0.200 s-1'}, dict(work=["the value's, per second"], board=['Edexcel', 'OCR'])),
 ('Kc', 'Volume=2.00', {'Kc': '21.3 dm6 mol-2'}, dict(table=[['1', '', '0.400'], ['3', '', '0.300'], ['2', '', '0.240'], ['', '', ''], ['', '', '']], miss=[['1', '', '0.400'], ['', '', ''], ['', '', ''], ['', '', ''], ['', '', '']], board='OCR')),
 ('Kc', 'Volume=2.00', {'Kc': '20.0 dm3 mol-1'}, dict(table=[['1', '', '0.10'], ['1', '', '0.20'], ['1', '', '0.20'], ['', '', ''], ['', '', '']], zero=[['1', '', '0'], ['1', '', '0.20'], ['1', '', '0.20'], ['', '', ''], ['', '', '']], board='Edexcel')),
 ('Kp', 'Total pressure=5.00', {'Partial pressure of A': '2.13 atm', 'Kp': '0.189 atm-2'}, dict(table=[['1', '', '0.400'], ['3', '', '0.300'], ['2', '', '0.240'], ['', '', ''], ['', '', '']], work=['p(A)'], miss=[['1', '', '0.400'], ['', '', ''], ['', '', ''], ['', '', ''], ['', '', '']], board='Edexcel')),
 ('Kp', 'Total pressure=200', {'Partial pressure of B': '63.8 kPa', 'Kp': '1.18x10-4 kPa-2'}, dict(table=[['1', '', '0.400'], ['3', '', '0.300'], ['2', '', '0.240'], ['', '', ''], ['', '', '']], work=['p(B)'], zero=[['1', '', '0'], ['3', '', '0.300'], ['2', '', '0.240'], ['', '', ''], ['', '', '']], board='OCR')),
 ('Kp', 'The table=partial; Kp=0.0200', {'Partial pressure of C': '0.0147 atm'}, dict(table=[['1', '', '0.400'], ['3', '', '0.300'], ['2', '', ''], ['', '', ''], ['', '', '']], board='Edexcel')),
 ('Kp', 'Total pressure=1.60', {'Partial pressure of C': '0.800 atm', 'Partial pressure of D': '0.800 atm', 'Kp': '0.640 atm2'}, dict(table=[['0', '', ''], ['', '', ''], ['1', '', '0.250'], ['1', '', '0.250']], work=['p(C)'], bad=[['0', '', ''], ['', '', ''], ['1', '', '-0.250'], ['1', '', '0.250']], board='Edexcel')),
 ('Kp', 'The table=partial; Kp=0.250', {'Partial pressure of C': '0.500 atm', 'Partial pressure of D': '0.500 atm'}, dict(table=[['0', '', ''], ['', '', ''], ['1', '0', ''], ['1', '0', '']], board='Edexcel')),
 ('Kp', 'The table=partial', {'Kp': '6.25 atm-2'}, dict(table=[['2', '', '0.400'], ['', '', ''], ['0', '', '']], work=['Kp={1}/{'], zero=[['2', '', '0'], ['', '', ''], ['0', '', '']], board='Edexcel')),
 ('Kp', 'The table=partial', {'Kp': '41.5 kPa'}, dict(table=[['0', '', ''], ['', '', ''], ['1', '', '41.5']], miss=[['0', '', ''], ['', '', ''], ['1', '', '']], board='OCR')),
 ('Kp', 'Total pressure=90.0', {'Partial pressure of C': '60.0 kPa', 'Partial pressure of D': '30.0 kPa', 'Kp': '108000 kPa3'}, dict(table=[['0', '', ''], ['', '', ''], ['2', '', '0.400'], ['1', '', '0.200']], board='OCR')),
 ('Kc', 'The table is in=mol dm', {'Kc': '1000 dm6 mol-2'}, dict(table=[['1', '', '0.0500'], ['1', '', '0.0200'], ['0', '', '']], work=['Kc={1}/{[A][B]}'], miss=[['1', '', '0.0500'], ['1', '', ''], ['0', '', '']], board='OCR')),
 ('Kc', 'Volume=0.500', {'Kc': '8.64x10-4 mol3 dm-9'}, dict(table=[['0', '', ''], ['', '', ''], ['1', '', '0.0300'], ['2', '', '0.0600']], work=['Kc=[C][D]'], unit='Volume=500 cm3', board=['Edexcel', 'OCR'])),
 ('Kc', 'The table is in=mol dm; Kc=0.0900', {'Concentration of D': '0.250 mol dm-3'}, dict(table=[['0', '', ''], ['', '', ''], ['1', '', '0.360'], ['1', '', '']], board='Edexcel')),
 ('Kc', 'The table is in=mol dm; Kc=400', {'Concentration of A': '0.0500 mol dm-3'}, dict(table=[['2', '', ''], ['', '', ''], ['0', '', '']], board='OCR')),
 ('K of Another Equation', 'K given=0.020; Its unit=atm; to the power=-2; The new=reversed; with its=1', {'New K': '50.0 atm2'}, dict(zero='with its', board='Edexcel')),
 ('K of Another Equation', 'K given=0.020; Its unit=mol; to the power=1; The new=reversed; with its=1', {'New K': '50.0 dm3 mol-1'}, dict(miss='Its unit=mol', board='OCR')),
 ('K of Another Equation', 'K given=6.25; Its unit=atm; to the power=-1; The new=the same; with its=2', {'New K': '39.1 atm-2'}, dict(board='Edexcel')),
 ('K of Another Equation', 'K given=6.25; Its unit=mol; to the power=-2; The new=the same; with its=0.5', {'New K': '2.50 dm3 mol-1'}, dict(board='OCR')),
 ('K of Another Equation', 'K given=8.0; Its unit=kPa; to the power=-2; The new=reversed; with its=0.5', {'New K': '0.354 kPa'}, dict(board=['Edexcel', 'OCR'])),
 ('pH and [H+]', 'pKw=13.26; [OH-]=0.100', {'pH': '12.26', '[H+]': '5.50x10-13 mol dm-3'}, dict(bad='pKw=13.26; Kw=5.5e-14; [OH-]=0.100', board='Edexcel')),
 ('pH and [H+]', 'Kw=5.48e-14', {'pKw': '13.26'}, dict(miss='', board='Edexcel')),
 ('pH and [H+]', 'pKw=14.00; pH=11.40', {'[OH-]': '0.002512 mol dm-3'}, dict(zero='[OH-]=0', board='Edexcel')),
 ('pH of a Strong Base', 'Concentration=0.100; pKw=13.26', {'pH': '12.26'}, dict(zero='Concentration', board='Edexcel')),
 ('pH of a Strong Base', 'Concentration=0.0500; OH-=2; pKw=14.17', {'pH': '13.17'}, dict(miss='pKw=14.17', board='Edexcel')),
 ('Kw of Pure Water', 'pH=6.63', {'Kw': '5.50x10-14 mol2 dm-6', 'pKw': '13.26'}, dict(miss='', board='Edexcel')),
 ('Kw of Pure Water', 'pKw=13.02', {'pH': '6.51', 'Kw': '9.55x10-14 mol2 dm-6'}, dict(board='Edexcel')),
 ('Weak Acid: Ka, pH', 'Ka=6.3e-3; Concentration=0.100', {'pH': '1.60', '[H+]': '0.0251 mol dm-3'}, dict(work=['1.65', '22 %'], zero='Ka', board='OCR')),
 ('Weak Acid: Ka, pH', 'Ka=1.74e-5; Concentration=0.100', {'pH': '2.88', '[H+]': '0.00132 mol dm-3'}, dict(miss='Concentration=0.100', board='Edexcel')),
 ('Weak Acid: Ka, pH', 'pKa=3.17; Concentration=0.0500', {'pH': '2.24', '[H+]': '0.00581 mol dm-3'}, dict(work=['2.26', '11 %'], bad='pKa=3.17; Concentration=-0.0500', board='Edexcel')),
 ('Weak Acid: Ka, pH', 'Ka=1.3e-5; Concentration=2.0', {'pH': '2.29', '[H+]': '0.00510 mol dm-3'}, dict(board='OCR')),
 ('Weak Acid: Ka, pH', 'Ka=0.040; Concentration=0.20', {'pH': '1.05', '[H+]': '0.0894 mol dm-3'}, dict(work=['1.14', '36 %'], board=['Edexcel', 'OCR'])),
 ('Weak Acid: Ka, pH', 'pH=1.60; Concentration=0.100', {'Ka': '0.00631 mol dm-3', 'pKa': '2.20'}, dict(work=['0.00843', '25 %'], bad='pH=0.50; Concentration=0.100', board='OCR')),
 ('Weak Acid: Ka, pH', 'pH=2.88; Ka=1.74e-5', {'Concentration [HA]': '0.0999 mol dm-3'}, dict(board='Edexcel')),
 ('Buffer', 'Ka=1.74e-5; pH=5.00', {'[A-]/[HA]': '1.74'}, dict(miss='Total volume=500 cm3', board='OCR')),
 ('Buffer', 'pKa=4.76; pH=4.30', {'[A-]/[HA]': '0.347'}, dict(board='Edexcel')),
 ('Buffer', 'Ka=1.74e-5; pH=5.00; Total volume=500 cm3', {'Volume of acid': '182 cm3', 'Volume of salt solution': '318 cm3'}, dict(work=['the same concentration'], bad='Ka=1.74e-5; pH=5.00; Total volume=500 cm3; Conc. of salt=0.50', board='OCR')),
 ('Buffer', 'Ka=1.74e-5; pH=5.00; Total volume=500 cm3; Conc. of weak=0.200; Conc. of salt=0.500', {'Volume of acid': '295 cm3', 'Volume of salt solution': '205 cm3'}, dict(zero='Total volume', board='Edexcel')),
 ('Buffer', 'Ka=1.74e-5; pH=5.00; Conc. of weak=0.200', {'Conc. of salt': '0.348 mol dm-3'}, dict(board=['Edexcel', 'OCR'])),
 ('Titration Curve', 'Acid in=Weak; Ka=1.74e-5; Conc. of acid=0.100; Volume of acid=25.0 cm3; Conc. of base=0.100', {'Volume at equivalence': '25.0 cm3', 'pH at half-equivalence': '4.76'}, dict(work=['pH 6.4 to 11.0', 'phenol red, phenolphthalein'], miss='Acid in=Weak; Conc. of acid=0.100; Volume of acid=25.0 cm3; Conc. of base=0.100', board='Edexcel')),
 ('Titration Curve', 'Acid in=Weak; Ka=1.74e-5; Conc. of acid=0.100; Volume of acid=25.0 cm3; Conc. of base=0.100; Indicator=3.2; to pH=4.4', {'The indicator': "doesn't suit"}, dict(bad='Conc. of acid=0.100; Volume of acid=25.0 cm3; Conc. of base=0.100; Indicator=8.2', board='OCR')),
 ('Titration Curve', 'Conc. of acid=0.100; Volume of acid=25.0 cm3; Conc. of base=0.100; Indicator=8.2; to pH=10.0', {'The indicator': 'suits'}, dict(work=['pH 3.0 to 11.0'], zero='Conc. of base', board='OCR')),
 ('Titration Curve', 'Conc. of acid=0.100; Volume of acid=25.0 cm3; Conc. of base=0.100; Indicator=1.2; to pH=2.8', {'The indicator': "doesn't suit"}, dict(board='Edexcel')),
 ('Titration Curve', 'Base in=Weak; Conc. of acid=0.100; Volume of acid=25.0 cm3; Conc. of base=0.100', {'pH at the start': '1.00'}, dict(work=['Methyl orange suits, phenolphthalein doesn'], board='OCR')),
 ('Titration Curve', 'Acid in=Weak; Ka=1.74e-5; Base in=Weak; Conc. of acid=0.100; Volume of acid=25.0 cm3; Conc. of base=0.100; Indicator=6.0; to pH=7.6', {'The indicator': "doesn't suit"}, dict(work=['no steep part'], board=['Edexcel', 'OCR'])),
 ('Standard Emf', 'E of right=0.34; E of left=-0.76', {'Standard emf': '1.10 V'}, dict(work=['E(cell)=E(right)-E(left)', 'DStotal is positive'], miss='E of right=0.34', board='Edexcel')),
 ('Cell Potential', 'E of +=0.34; E of -=-0.76', {'Standard cell potential': '1.10 V'}, dict(work=['E(cell)=E(+)-E(-)'], miss='E of +=0.34', board='OCR')),
 ('Cell Potential', 'Standard cell=0.46; E of +=0.80', {'E of - electrode': '0.34 V'}, dict(bad='Standard cell=0.46; E of +=0.80; E of -=0.34', board='OCR')),
 ('Cell from Half-Cells', '', {'Standard cell potential': '1.10 V', 'Oxidised, at the -': 'Zn', 'Reduced, at the +': 'Cu2+'}, dict(table=[['Zn^2+', 'Zn', '-0.76'], ['Cu^2+', 'Cu', '0.34']], work=['Overall: Cu2+ + Zn -> Cu + Zn2+'], miss=[['Zn^2+', 'Zn', '-0.76']], board='OCR')),
 ('Cell from Half-Cells', '', {'Standard emf': '1.10 V'}, dict(table=[['Zn^2+', 'Zn', '-0.76'], ['Cu^2+', 'Cu', '0.34']], work=['Cell diagram: Zn(s)|Zn2+(aq)||Cu2+(aq)|Cu(s)'], miss=[['Zn^2+', 'Zn', '-0.76']], board='Edexcel')),
 ('Oxidation Number', 'Formula=SO3', {'Oxidation number of S': '+6', 'Oxidation number of O': '-2'}, dict(work=['the charge, 0'], miss='', board='OCR')),
 ('Oxidation Number', 'Formula=Cr2O7^2-', {'Oxidation number of Cr': '+6'}, dict(board='Edexcel')),
 ('Oxidation Number', 'Formula=Cr(NH3)6^3+', {'Oxidation number of Cr': '+3'}, dict(board=['Edexcel', 'OCR'])),
 ('Calibration Curve', 'Conc. at point 1=0; Reading at point 1=0; Conc. at point 2=0.500; Reading at point 2=42.0; Reading, sample=30.0', {'Conc. of the sample': '0.357 mol dm-3'}, dict(bad='Conc. at point 1=0; Reading at point 1=5; Conc. at point 2=0.500; Reading at point 2=5; Reading, sample=30.0', board='OCR')),
 ('Conc.-Time Graph', '', {'Order': '1', 'Half-life': '100 s', 'Rate constant k': '0.00693 s-1'}, dict(table=[['0', '0.8000'], ['100', '0.4000'], ['200', '0.2000'], ['300', '0.1000']], work=['From 0.8 to 0.4: 100-0=100 s', 'the same: order 1'], miss=[['0', '0.8000'], ['100', '0.4000']], bad=[['0', '0.1'], ['100', '0.2'], ['200', '0.4']], board='Edexcel')),
 ('Conc.-Time Graph', 'Times are in=min', {'Order': '1', 'Half-life': '15.0 min', 'Rate constant k': '0.0462 min-1'}, dict(table=[['0', '1.200'], ['10', '0.7560'], ['20', '0.4763'], ['30', '0.3001'], ['45', '0.1501'], ['60', '0.07504']], work=['7.70x10-4'], bad=[['0', '1.2'], ['10', '0.76'], ['5', '0.95']], board='OCR')),
 ('Conc.-Time Graph', 'The values are=volumes; Value at the end=60.0', {'Order': '1', 'Half-life': '50.0 s'}, dict(table=[['0', '0'], ['50', '30.0'], ['100', '45.0'], ['150', '52.5']], work=['100 s: still to go 15'], zero=[['0', '0'], ['50', '0'], ['100', '0']], board='OCR')),
 ('Conc.-Time Graph', 'The values are=masses; Value at the end=150.00', {'Order': '1', 'Half-life': '40.0 s'}, dict(table=[['0', '152.40'], ['40', '151.20'], ['80', '150.60'], ['120', '150.30']], bad=[['0', '152.40'], ['40', '151.20'], ['80', '149.00']], board='Edexcel')),
 ('Conc.-Time Graph', '', {'Order': '0', 'Rate constant k': '0.00500 mol dm-3 s-1'}, dict(table=[['0', '0.5000'], ['20', '0.4000'], ['40', '0.3000'], ['60', '0.2000'], ['80', '0.1000'], ['100', '0']], work=['a straight line: order 0'], miss=[['0', '0.5'], ['20', '']], board='OCR')),
 ('Conc.-Time Graph', 'The values are=volumes; Value at the end=48.0; Times are in=min', {'Order': '0', 'Rate': '6.00 cm3 min-1'}, dict(table=[['0', '0'], ['2', '12.0'], ['4', '24.0'], ['6', '36.0'], ['8', '48.0']], board='Edexcel')),
 ('Conc.-Time Graph', '', {'Order': '2', 'Rate constant k': '0.0400 dm3 mol-1 s-1'}, dict(table=[['0', '0.5000'], ['50', '0.2500'], ['100', '0.1667'], ['150', '0.1250'], ['250', '0.08333'], ['350', '0.06250']], work=['twice the one before'], bad=[['0', '1'], ['100', '0.9'], ['200', '0.3']], board='Edexcel')),
 ('Conc.-Time Graph', 'The values are=something', {'Order': '2'}, dict(table=[['0', '40'], ['10', '20'], ['30', '10'], ['70', '5']], work=['k can only be found from concentrations'], bad=[['0', '1.00'], ['100', '0.95'], ['200', '0.90']], board='OCR')),
 ('Rate-Conc. Graph', '', {'Order': '1', 'Rate constant k': '0.00250 s-1'}, dict(table=[['0', '0'], ['0.10', '2.5e-4'], ['0.20', '5.0e-4'], ['0.40', '1.0e-3']], work=['through the origin: order 1'], miss=[['0.10', '2.5e-4'], ['0.20', '5.0e-4']], zero=[['0.1', '0'], ['0.2', '0'], ['0.4', '0']], board='OCR')),
 ('Rate-Conc. Graph', '', {'Order': '2', 'Rate constant k': '0.0300 dm3 mol-1 s-1'}, dict(table=[['0.10', '3.0e-4'], ['0.20', '1.2e-3'], ['0.30', '2.7e-3'], ['0.50', '7.5e-3']], work=['order 2'], bad=[['0.10', '3.0e-4'], ['0.20', '2.0e-4'], ['0.30', '9.0e-4']], board='Edexcel')),
 ('Rate-Conc. Graph', 'Rates are in=mol dm-3 min-1', {'Order': '0', 'Rate constant k': '0.0120 mol dm-3 min-1'}, dict(table=[['0.10', '0.0120'], ['0.20', '0.0121'], ['0.40', '0.0119']], work=['level line'], bad=[['0.200', '1.0e-3'], ['0.204', '1.02e-3'], ['0.208', '1.04e-3']], board='Edexcel')),
 ('Rate-Conc. Graph', '', {'Order': '1', 'Rate constant k': '0.00200 s-1'}, dict(table=[['0.0500', '1.03e-4'], ['0.100', '1.98e-4'], ['0.150', '3.04e-4'], ['0.200', '3.95e-4'], ['0.250', '5.02e-4']], bad=[['0.10', '-2.5e-4'], ['0.20', '5.0e-4'], ['0.40', '1.0e-3']], board='OCR')),
 ('Rate-Conc. Graph', 'Rates are in=something', {'Order': '1'}, dict(table=[['0.10', '0.0125'], ['0.20', '0.0250'], ['0.30', '0.0375']], work=['k can only be found'], board=['Edexcel', 'OCR'])),
 ('Rate-Conc. Graph', 'Rates are in=mol dm-3 min-1', {'Order': '1', 'Rate constant k': '0.125 min-1'}, dict(table=[['0.10', '0.0125'], ['0.20', '0.0250'], ['0.30', '0.0375']], board=['Edexcel', 'OCR'])),
 ('Half-Life and k', 'Half-life=120', {'Rate constant k': '0.00578 s-1'}, dict(zero='Half-life', unit='Half-life=2.00 min', board='OCR')),
 ('Half-Life and k', 'Rate constant=0.0125 min-1', {'Half-life': '3330 s'}, dict(bad='Rate constant=-0.0125 min-1', board='Edexcel')),
 ('Half-Life and k', 'Half-life=8.00 min; Time=24.0 min; At the start=0.640', {'Number of half-lives': '3.00', 'Left': '0.0800', 'Rate constant k': '0.00144 s-1'}, dict(board='OCR')),
 ('Half-Life and k', 'At the start=100; Left=6.25; Time=600', {'Half-life': '150 s', 'Number of half-lives': '4.00'}, dict(bad='At the start=6.25; Left=100; Time=600', board='Edexcel')),
 ('Half-Life and k', 'Number of half-lives=5.00; Left=0.0150', {'At the start': '0.480'}, dict(miss='Left=0.0150', board=['Edexcel', 'OCR'])),
 ('Half-Life and k', 'Half-life=30.0; At the start=0.900; Time=100', {'Left': '0.0893'}, dict(board=['Edexcel', 'OCR'])),
 ('Total Entropy', 'DSsystem=-199; Enthalpy=-92.0; Temp=298', {'DSsurroundings': '309 J K-1 mol-1', 'DStotal': '110 J K-1 mol-1'}, dict(work=['is positive: feasible', '-92000'], unit='DSsystem=-0.199 kJ K-1 mol-1; Enthalpy=-92000 J mol-1; Temp=298', miss='DSsystem=-199', zero='Temp', board='Edexcel')),
 ('Total Entropy', 'DSsystem=161; Enthalpy=178', {'T where DStotal is 0': '1110 K'}, dict(work=['Feasible above'], bad='DSsystem=161; Enthalpy=-178', board='Edexcel')),
 ('Total Entropy', 'DSsystem=-120; Enthalpy=-54.0', {'T where DStotal is 0': '450 K'}, dict(work=['Feasible below'], bad='DSsystem=-120; Enthalpy=54.0', board='Edexcel')),
 ('Total Entropy', 'DStotal=110; DSsystem=-199; Temp=298', {'Enthalpy change DH': '-92.1 kJ mol-1', 'DSsurroundings': '309 J K-1 mol-1'}, dict(board='Edexcel')),
 ('Total Entropy', 'DSsurroundings=-150; Enthalpy=52.5', {'Temperature': '350 K'}, dict(bad='DSsurroundings=150; Enthalpy=52.5', board='Edexcel')),
 ('Total Entropy', 'DStotal=-35.0; Enthalpy=60.0; Temp=400', {'DSsystem': '115 J K-1 mol-1'}, dict(work=['is negative: not feasible'], board='Edexcel')),
 ('DG and K', 'Gibbs=-33.0; Temp=298', {'ln K': '13.3', 'Equilibrium constant K': '613000'}, dict(work=['the products are favoured'], unit='Gibbs=-33000 J mol-1; Temp=25.0 °C', miss='Gibbs=-33.0', board='Edexcel')),
 ('DG and K', 'Equilibrium=0.0120; Temp=500', {'Gibbs change DG': '18.4 kJ mol-1'}, dict(work=['the reactants are favoured'], zero='Equilibrium', bad='Equilibrium=-2; Temp=500', board='Edexcel')),
 ('DG and K', 'Gibbs=-15.0; Equilibrium=250', {'Temperature': '327 K'}, dict(bad='Gibbs=15.0; Equilibrium=250', board='Edexcel')),
 ('DG and K', 'ln K=6.20; Temp=700', {'Gibbs change DG': '-36.1 kJ mol-1', 'Equilibrium constant K': '493'}, dict(board='Edexcel')),
 ('DG and K', 'Gibbs=0; Temp=450', {'Equilibrium constant K': '1.00'}, dict(work=['K is 1'], board='Edexcel')),
 ('Temp.-Time Graph', 'Time of mixing=3', {'DT at the mixing': '14.2 °C', 'Temp. before, by its line': '20.3 °C', 'Temp. after, by its line': '34.5 °C'}, dict(table=[['0', '20.0'], ['1', '20.1'], ['2', '20.2'], ['4', '30.0'], ['5', '33.5'], ['6', '33.0'], ['7', '32.5'], ['8', '32.0']], work=['through 5 to 8'], miss=[['0', '20.0'], ['4', '30.0'], ['5', '33.5'], ['6', '33.0']], bad=[['0', '20.0'], ['1', '20.1'], ['4', '30.0'], ['5', '33.5']], board='OCR')),
 ('Temp.-Time Graph', 'Time of mixing=4', {'DT at the mixing': '12.0 °C'}, dict(table=[['1', '19.0'], ['2', '19.0'], ['3', '19.0'], ['5', '26.1'], ['6', '29.0'], ['7', '29.1'], ['8', '29.0'], ['9', '28.5'], ['10', '28.0']], work=['through 8 to 10'], bad=[['1', '19.0'], ['3', '19.0'], ['2', '19.0'], ['5', '26.1'], ['6', '24.0'], ['7', '23.0']], board='Edexcel')),
 ('Temp.-Time Graph', 'Time of mixing=2', {'DT at the mixing': '-8.80 °C'}, dict(table=[['0', '20.0'], ['1', '20.0'], ['3', '14.0'], ['4', '12.0'], ['5', '12.4'], ['6', '12.8'], ['7', '13.2']], work=['through 4 to 7'], board='OCR')),
 ('Temp.-Time Graph', 'Time of mixing=2.5', {'DT at the mixing': '38.0 °C'}, dict(table=[['0.5', '22.0'], ['1.5', '22.0'], ['2.5', '22.0'], ['3.5', '59.2'], ['4.5', '58.4'], ['5.5', '57.6']], board='Edexcel')),
 ('Temp.-Time Graph', 'Time of mixing=3', {'DT at the mixing': '6.00 °C'}, dict(table=[['0', '21.0'], ['1', '21.0'], ['2', '21.0'], ['3', ''], ['4', '27.0'], ['5', '27.0'], ['6', '27.0']], miss=[['0', '21.0'], ['1', '21.0'], ['', '22.0']], board='OCR')),
 ('NMR Peak Areas', '', {'Peak 1': '3 H, quartet', 'Peak 2': '2 H, triplet', 'Peak 3': '3 H, singlet'}, dict(table=[['12.1', '3'], ['8.0', '2'], ['12.0', '0']], work=['The simplest ratio', 'n+1'], zero=[['0', '1'], ['4', '2']], board='Edexcel')),
 ('NMR Peak Areas', 'H in the=10', {'Peak 1': '3 H, triplet', 'Peak 2': '2 H, sextet', 'Peak 3': '2 H', 'Peak 4': '3 H'}, dict(table=[['31', '2'], ['20', '5'], ['21', ''], ['30', '']], bad=[['31', '2'], ['31', '2'], ['31', '']], board='OCR')),
 ('NMR Peak Areas', '', {'Peak 1': '6 H, doublet', 'Peak 2': '1 H, septet'}, dict(table=[['5.9', '1'], ['1.0', '6']], bad=[['1.0', '1.5'], ['2.0', '1']], board='OCR')),
 ('NMR Peak Areas', '', {'Peak 1': '9 H', 'Peak 2': '1 H'}, dict(table=[['45', ''], ['5', '']], bad=[['-4', ''], ['5', '']], board='Edexcel')),
 ('NMR Peak Areas', 'H in the=6', {'Peak 1': '6 H, singlet'}, dict(table=[['18', '0']], miss=[['', '3']], board='Edexcel')),
 ('NMR Peak Areas', '', {'Peak 1': '1 H, 10 peaks', 'Peak 2': '1 H, quintet'}, dict(table=[['7', '9'], ['7.1', '4']], bad=[['1.0', ''], ['1.4', ''], ['1.9', '']], board='OCR')),
 ('Gas Chromatogram', '', {'Peak 1': '60.0 %', 'Peak 2': '15.0 %', 'Peak 3': '25.0 %'}, dict(table=[['24.0'], ['6.0'], ['10.0']], bad=[['24.0'], ['-6.0'], ['10.0']], board='OCR')),
 ('Gas Chromatogram', '', {'Peak 1': '28.5 %', 'Peak 2': '9.10 %', 'Peak 3': '58.2 %', 'Peak 4': '4.20 %'}, dict(table=[['152'], ['48.5'], ['310'], ['22.4']], work=['Total area=152+48.5+310+22.4=532.9'], zero=[['0'], ['0']], board='OCR')),
 ('Gas Chromatogram', '', {'Peak 1': '100 %'}, dict(table=[['7.5']], board='OCR')),
 ('Gas Chromatogram', '', {'Peak 1': '0 %', 'Peak 2': '100 %'}, dict(table=[['0'], ['3.0']], board='OCR')),
 ('Gas Chromatogram', '', {'Peak 1': '4.76 %', 'Peak 2': '9.52 %', 'Peak 3': '14.3 %', 'Peak 4': '19.0 %', 'Peak 5': '23.8 %', 'Peak 6': '28.6 %'}, dict(table=[['1'], ['2'], ['3'], ['4'], ['5'], ['6']], board='OCR')),
 ('Formula from Ions', 'Positive=Al^3+; Negative=SO4^2-', {'Formula': 'Al2(SO4)3', 'Mr': '342.3'}, dict(work=['2x(+3)+3x(-2)=0'], miss='Positive=Al^3+', board='Edexcel')),
 ('Formula from Ions', 'Positive=Fe; Oxidation number=3; Negative=OH', {'Formula': 'Fe(OH)3', 'Mr': '106.8'}, dict(work=['OH is taken as -1'], miss='Positive=Fe; Negative=OH', bad='Positive=Fe^2+; Oxidation number=3; Negative=OH', board='OCR')),
 ('Formula from Ions', 'Positive=NH4; Negative=CO3', {'Formula': '(NH4)2CO3', 'Mr': '96.0'}, dict(bad='Positive=Cl^-; Negative=CO3', board='OCR')),
 ('Formula from Ions', 'Positive=Mg; Negative=N', {'Formula': 'Mg3N2', 'Mr': '100.9'}, dict(bad='Positive=Mg; Negative=Ca', board='Edexcel')),
 ('Formula from Ions', 'Positive=Cu; Oxidation number=1; Negative=O', {'Formula': 'Cu2O', 'Mr': '143.0'}, dict(zero='Oxidation number', board=['Edexcel', 'OCR'])),
 ('Formula from Ions', 'Positive=Ca; Negative=O', {'Formula': 'CaO', 'Mr': '56.1'}, dict(board=['Edexcel', 'OCR'])),
 ('Formula from Ions', 'Positive=Zn; Negative=NO3', {'Formula': 'Zn(NO3)2', 'Mr': '189.4'}, dict(bad='Positive=Zn; Oxidation number=9; Negative=NO3', board=['Edexcel', 'OCR'])),
 ('Formula from Ions', 'Positive=Ca^2+; Negative=PO4^3-', {'Formula': 'Ca3(PO4)2', 'Mr': '310.3'}, dict(board=['Edexcel', 'OCR'])),
 ('Ionisation Energies', '', {'Electrons in outer shell': '1', 'Group': '1'}, dict(table=[['496'], ['4562'], ['6910'], ['9543']], miss=[['496']], board='Edexcel')),
 ('Ionisation Energies', '', {'Electrons in outer shell': '2', 'Group': '2'}, dict(table=[['738'], ['1451'], ['7733'], ['10543'], ['13630']], work=['7733}/{1451}=5.33 times', 'jump is after 2'], bad=[['738'], ['1451'], ['1400']], board='OCR')),
 ('Ionisation Energies', '', {'Electrons in outer shell': '3', 'Group': '3 (13 of 18)'}, dict(table=[['578'], ['1817'], ['2745'], ['11577'], ['14842'], ['18379'], ['23326'], ['27465'], ['31853'], ['38473'], ['42647'], ['201266']], work=['another jump is after 11', '5.30'], bad=[['579'], ['1979'], ['2963'], ['6180']], board='Edexcel')),
 ('Ionisation Energies', '', {'Electrons in outer shell': '4', 'Group': '4 (14 of 18)'}, dict(table=[['787'], ['1577'], ['3232'], ['4356'], ['16091'], ['19805']], zero=[['0'], ['1577'], ['3232']], board='OCR')),
 ('Ionisation Energies', '', {'Electrons in outer shell': '5', 'Group': '5 (15 of 18)'}, dict(table=[['1012'], ['1907'], ['2914'], ['4964'], ['6274'], ['21267'], ['25431']], miss=[['1012'], ['1907'], ['2914'], ['4964'], ['6274']], board='OCR')),
 ('Ionisation Energies', '', {'Electrons in outer shell': '6', 'Group': '6 (16 of 18)'}, dict(table=[['1000'], ['2252'], ['3357'], ['4556'], ['7004'], ['8496'], ['27107'], ['31719']], board='Edexcel')),
 ('Ionisation Energies', '', {'Electrons in outer shell': '7', 'Group': '7 (17 of 18)'}, dict(table=[['1251'], ['2298'], ['3822'], ['5159'], ['6542'], ['9362'], ['11018'], ['33604']], board=['Edexcel', 'OCR'])),
 ('Ionisation Energies', '', {'Electrons in outer shell': '8', 'Group': '0 (18 of 18)'}, dict(table=[['1521'], ['2666'], ['3931'], ['5771'], ['7238'], ['8781'], ['11995'], ['13842'], ['40760']], board=['Edexcel', 'OCR'])),
 ('Mass Spectrum of X2', '', {'Peak at m/z 70': '56.3 %', 'Peak at m/z 72': '37.5 %', 'Peak at m/z 74': '6.25 %'}, dict(table=[['35', '75'], ['37', '25']], work=['35+37=72: 2x0.75x0.25=0.375', '9.00 : 6.00 : 1.00'], bad=[['35', '75'], ['37', '35']], board='Edexcel')),
 ('Mass Spectrum of X2', 'Abundances=a ratio', {'Peak at m/z 70': '56.3 %', 'Peak at m/z 72': '37.5 %', 'Peak at m/z 74': '6.25 %'}, dict(table=[['35', '3'], ['37', '1']], miss=[['35', '3'], ['37', '']], zero=[['35', '0'], ['37', '0']], board='Edexcel')),
 ('Mass Spectrum of X2', '', {'Peak at m/z 158': '25.7 %', 'Peak at m/z 160': '50.0 %', 'Peak at m/z 162': '24.3 %'}, dict(table=[['79', '50.7'], ['81', '']], work=['100-50.7=49.3'], bad=[['79', '50.7'], ['79', '49.3']], board='Edexcel')),
 ('Mass Spectrum of X2', '', {'Peak at m/z 48': '62.4 %', 'Peak at m/z 49': '15.8 %', 'Peak at m/z 50': '18.4 %', 'Peak at m/z 51': '2.20 %', 'Peak at m/z 52': '1.21 %'}, dict(table=[['24', '79.0'], ['25', '10.0'], ['26', '11.0']], work=['their heights are added'], bad=[['24', '79.0'], ['25', '-10.0'], ['26', '31.0']], board='Edexcel')),
 ('Mass Spectrum of X2', '', {'Peak at m/z 38': '100 %'}, dict(table=[['19', '100']], miss=[['', '100']], board='Edexcel')),
 ('Titration Curve', 'Acid=Weak; Conc. of acid=0.150; Volume of acid=20.0; Ka=3.98e-3; Conc. of base=0.120; Volume added=1.50', {'pH': '1.76'}, dict(work=["isn't small beside"], board=['Edexcel', 'OCR'])),
 ('Titration Curve', 'Acid=Weak; Conc. of acid=0.150; Volume of acid=20.0; Ka=3.98e-3; Conc. of base=0.120; Volume added=12.5', {'pH': '2.40'}, dict(work=['Without the approximation pH=2.46', 'A poor approximation'], board=['Edexcel', 'OCR'])),
 ('Titration Curve', 'Acid=Weak; Conc. of acid=0.150; Volume of acid=20.0; Ka=3.98e-3; Conc. of base=0.120', {'Volume at equivalence': '25.0 cm3', 'pH at the start': '1.61', 'pH at half-equivalence': '2.40'}, dict(work=['Without the approximation pH=1.65', 'Without the approximation pH=2.46'], board=['Edexcel', 'OCR'])),
 ('Buffer', 'Ka=3.98e-3; Conc. of weak acid=0.150; Volume of acid=20.0; Conc. of alkali=0.120; Its volume=1.50', {'pH': '1.76'}, dict(board=['Edexcel', 'OCR'])),
 ('Buffer', 'Ka=3.98e-3; Conc. of weak acid=0.150; Volume of acid=20.0; Conc. of alkali=0.120; Its volume=12.5', {'pH': '2.40'}, dict(work=['Without the approximation pH=2.46'], bad='Ka=3.98e-3; pH=1.80; Conc. of weak acid=0.0200; Conc. of salt=0.0200; Total volume=100', board=['Edexcel', 'OCR'])),
 ('Weak Acid: Ka, pH', 'pH=6.70; Concentration=0.00200', {'Ka': '1.49x10-11 mol dm-3'}, dict(bad='pH=7.60; Concentration=0.0300', board=['Edexcel', 'OCR'])),
 ('Arrhenius Equation', 'Rate constant k=4.10e-4 dm3 mol-1 s-1; Activation=71.5; Temperature=320', {'Constant A': '1.95x108 dm3 mol-1 s-1'}, dict(board='Edexcel')),
 ('Arrhenius Equation', 'Pre-exp. A=6.20e8 dm3 mol-1 s-1; Activation=71.5; Temperature=320', {'Rate constant k': '0.00132 dm3 mol-1 s-1'}, dict(board='OCR')),
 ('Arrhenius: Two k', 'k at temperature 1=3.20e-4; Temperature 1=300; k at temperature 2=1.50e-3; Temperature 2=318', {'Activation energy Ea': '68.1 kJ mol-1'}, dict(bad='k at temperature 1=3.20e-4; Temperature 1=300; k at temperature 2=1.50e-3; Temperature 2=318; Activation=95.0', board='OCR')),
 ('Mean Titre', '', {'Mean titre': '22.45 cm3'}, dict(table=[['', '', '22.40'], ['', '', '22.50']], bad=[['22.75', '0.25', '22.80'], ['', '', '22.50']], board='OCR')),
 ('Protons and Electrons', 'or symbol=PbI2', {'Protons': '188'}, dict(bad='Atomic=119', board=['Edexcel', 'OCR'])),
 ('Ionisation Energies', '', {'Electrons in outer shell': '3', 'Group': '3 (13 of 18)'}, dict(table=[['801'], ['2427'], ['3660'], ['25026']], bad=[['801'], [''], ['3660'], ['25026']], miss=[[''], ['2427'], ['3660'], ['25026']], board=['Edexcel', 'OCR'])),
 ('% Uncertainty', 'Value measured=18.20; Accepted=18.72', {'Percentage error': '2.778 %'}, dict(work=['{difference}/{accepted value}', '{18.72-18.2}/{18.72}'], board=['Edexcel', 'OCR'])),
 ('Energy from a Fuel', 'Mr of the fuel=C2H5OH; Enthalpy of combustion=-1367; Density=0.789', {'Energy per gram': '29.72 kJ g-1', 'Energy per dm3': '23400 kJ dm-3'}, dict(miss='Mr of the fuel=C2H5OH', bad='Mr of the fuel=C2H5OH; Enthalpy of combustion=1367; Density=0.789', unit='Mr of the fuel=C2H5OH; Enthalpy of combustion=-1367; Density=789 kg m-3', zero='Density', board=['Edexcel', 'OCR'])),
 ('Energy from a Fuel', 'Mr of the fuel=C2H5OH; Enthalpy of combustion=-1367; Density=0.789; Energy per dm3=? MJ dm-3', {'Energy per dm3': '23.4 MJ dm-3'}, dict(board=['Edexcel', 'OCR'])),
 ('Energy from a Fuel', 'Mass of fuel=25.0; Mr of the fuel=C8H18; Enthalpy of combustion=-5470', {'Moles of fuel': '0.219 mol', 'Energy released': '1200 kJ', 'Energy per gram': '48.0 kJ g-1'}, dict(zero='Mass of fuel', board=['Edexcel', 'OCR'])),
 ('Energy from a Fuel', 'Mass of fuel=0.750; Mr of the fuel=C3H7OH; Energy released=25.2', {'Enthalpy of combustion': '-2020 kJ mol-1', 'Energy per gram': '33.6 kJ g-1'}, dict(work=['=-2016'], board=['Edexcel', 'OCR'])),
 ('Energy from a Fuel', 'Energy released=5.00 MJ; Mr of the fuel=CH3OH; Density=0.792; Enthalpy of combustion=-726', {'Mass of fuel': '220 g', 'Volume of fuel': '278 cm3', 'Moles of fuel': '6.89 mol'}, dict(board=['Edexcel', 'OCR'])),
 ('Energy from a Fuel', 'Energy per gram=55.6; Enthalpy of combustion=-890', {'Mr of the fuel': '16.0'}, dict(board=['Edexcel', 'OCR'])),
 ('Energy from a Fuel', 'Energy per dm3=27.6 MJ dm-3; Energy per gram=29.7', {'Density of fuel': '0.929 g cm-3'}, dict(board=['Edexcel', 'OCR'])),
 ('Energy from a Fuel', 'Moles of fuel=1.00; Volume of fuel=24.0 dm3; Enthalpy of combustion=-890', {'Energy released': '890 kJ', 'Energy per dm3': '37.1 kJ dm-3'}, dict(board=['Edexcel', 'OCR'])),
 ('Energy from a Fuel', 'Volume of fuel=1.50 dm3; Energy per dm3=33.7 MJ dm-3', {'Energy released': '50600 kJ'}, dict(board=['Edexcel', 'OCR'])),
 ('Mr of a Polymer', 'It is made by=addition; Mr of the monomer=C2H4; Repeat units=500', {'Mr of the polymer': '14000'}, dict(miss='It is made by=addition; Mr of the monomer=C2H4', zero='Repeat units', bad='Mr of the monomer=C2H4; Repeat units=500; Mr of the polymer=14000', board=['Edexcel', 'OCR'])),
 ('Mr of a Polymer', 'It is made by=addition; Mr of the monomer=C3H6; Mr of the polymer=1.20e5', {'Repeat units n': '2857'}, dict(work=['=2857.1'], bad='It is made by=addition; Mr of the monomer=C3H6; Mr of the polymer=30', board=['Edexcel', 'OCR'])),
 ('Mr of a Polymer', 'It is made by=addition; Repeat units=1000; Mr of the polymer=62500', {'Mr of the monomer': '62.5'}, dict(board=['Edexcel', 'OCR'])),
 ('Mr of a Polymer', 'It is made by=condensation; Mr of the monomer=NH2CH2COOH; Repeat units=50', {'Mr of the polymer': '2868', 'Molecules lost': '49'}, dict(work=['n-1=49', '50x75-49x18=2868'], zero='Repeat units', board=['Edexcel', 'OCR'])),
 ('Mr of a Polymer', 'It is made by=condensation; Mr of the monomer=75.0; Mr of the polymer=5718', {'Repeat units n': '100', 'Molecules lost': '99'}, dict(work=['={5700}/{57}=100'], bad='It is made by=condensation; Mr of the monomer=17; Mr of the polymer=5718', board=['Edexcel', 'OCR'])),
 ('Mr of a Polymer', 'It is made by=condensation; Repeat units=80; Mr of the polymer=9058', {'Mr of the monomer': '131.0'}, dict(board=['Edexcel', 'OCR'])),
 ('Mr of a Polymer', 'It is made by=condensation; Mr of the monomer=NH2CH2COOH; Mr of the polymer=1000', {'Repeat units n': '17'}, dict(work=['n is 17.23'], board=['Edexcel', 'OCR'])),
 ('Mr of a Polymer', 'It is made by=condensation of 2; Mr of the monomer=H2N(CH2)6NH2; Mr of 2nd=HOOC(CH2)4COOH; Repeat units=100', {'Mr of the polymer': '22618', 'Molecules lost': '199'}, dict(work=['2n-1=199'], miss='It is made by=condensation of 2; Mr of the monomer=116; Repeat units=100', board=['Edexcel', 'OCR'])),
 ('Mr of a Polymer', 'It is made by=condensation of 2; Mr of the monomer=116; Mr of 2nd=146; Mr of the polymer=45218', {'Repeat units n': '200', 'Molecules lost': '399'}, dict(work=['=226'], board=['Edexcel', 'OCR'])),
 ('Mr of a Polymer', 'It is made by=condensation of 2; Mr of the monomer=116; Mr of 2nd=183; Mr of molecule lost=HCl; Repeat units=20', {'Mr of the polymer': '4556.5', 'Molecules lost': '39'}, dict(board=['Edexcel', 'OCR'])),
 ('Mr of a Polymer', 'It is made by=condensation of 2; Mr of the monomer=116; Repeat units=30; Mr of the polymer=6798', {'Mr of 2nd monomer': '146.0'}, dict(bad='It is made by=condensation of 2; Mr of the monomer=1160; Repeat units=30; Mr of the polymer=6798', board=['Edexcel', 'OCR'])),
 ('Formula of a Complex', 'Mr of all of it=191; Metal=Cr; Ligand 1=NH3; Ligand 2=Cl; Coordination=6', {'Formula': 'Cr(NH3)4Cl2'}, dict(work=['=191'], miss='Mr of all of it=191; Metal=Cr', bad='Mr of all of it=300; Metal=Cr; Ligand 1=NH3; Ligand 2=Cl; Coordination=6', zero='Mr of all of it', board=['Edexcel', 'OCR'])),
 ('Formula of a Complex', 'or its mass=0.4485; and its moles=2.50e-3; Metal=Co; Ligand 1=NH3; Ligand 2=Cl; Coordination=6', {'Mr': '179', 'Formula': 'Co(NH3)5Cl'}, dict(board=['Edexcel', 'OCR'])),
 ('Formula of a Complex', 'Mr of all of it=249.9; Metal=Co; Ligand 1=H2NCH2CH2NH2; Ligand 2=Cl^-; Coordination=6; Bonds from ligand 1=2', {'Formula': 'Co(H2NCH2CH2NH2)2Cl2'}, dict(board=['Edexcel', 'OCR'])),
 ('Formula of a Complex', 'Mr of all of it=263.6; Metal=Cu; Ligand 1=NH3; Ligand 2=H2O; Rest=SO4; Coordination=6', {'Formula': 'Cu(NH3)4(H2O)2SO4'}, dict(board=['Edexcel', 'OCR'])),
 ('Formula of a Complex', 'Mr of all of it=170.7; Metal=Ni; Ligand 1=CO', {'Formula': 'Ni(CO)4'}, dict(work=['up to 12 bonds'], bad='Mr of all of it=50; Metal=Ni; Ligand 1=CO', board=['Edexcel', 'OCR'])),
 ('Formula of a Complex', 'Mr of all of it=168.4; Metal=Cu; Ligand 1=H2O; Ligand 2=NH3; Coordination=6', {'Formula': 'Cu(H2O)3(NH3)3'}, dict(work=['3x18'], bad='Mr of all of it=168; Metal=63.5; Ligand 1=H2O; Ligand 2=NH3; Coordination=6', board=['Edexcel', 'OCR'])),
 ('Formula of a Complex', 'Mr of all of it=168; Metal=Cu; Ligand 1=H2O; Ligand 2=NH3; Coordination=6', {'Formula': 'Cu(H2O)2(NH3)4', 'Formula 2': 'Cu(H2O)3(NH3)3'}, dict(work=['2 formulas fit'], board=['Edexcel', 'OCR'])),
 ('Titration', 'Conc. in burette=0.100; Titre=22.50; Burette in=1; Sample in=1; Volume of sample=25.0; Made up to=250; Mr of the substance=C9H8O4; Tablets=8', {'Mass of the substance': '4.05 g', 'Mass in one tablet': '506 mg'}, dict(zero='Tablets', board=['Edexcel', 'OCR'])),
 ('Titration', 'Conc. in burette=0.0200; Titre=18.40; Burette in=1; Sample in=5; Mr of the substance=Fe; Tablets=2; Mass in one tablet=? g', {'Mass in one tablet': '0.0513 g'}, dict(board=['Edexcel', 'OCR'])),
 ('Titration', 'Conc. in burette=0.100; Burette in=1; Sample in=2; Mr of the substance=100.1; Tablets=1; Mass in one tablet=500', {'Titre': '25.0 cm3'}, dict(board=['Edexcel', 'OCR'])),
 ('ln k Graph: Gradient', 'The graph is=Use two; 1/T at point 1=3.10e-3; ln k at point 1=-4.20; 1/T at point 2=3.30e-3; ln k at point 2=-6.40', {'Gradient': '-11000 K'}, dict(bad='The graph is=Use two; 1/T at point 1=3.10e-3; ln k at point 1=-4.20; 1/T at point 2=3.10e-3; ln k at point 2=-6.40', board=['Edexcel', 'OCR'])),
 ('Reacting Mass, Yield', 'Mass of reactant=4.86; Mr of reactant=Mg; Reactant in=2; Product in=1', {'Moles of reactant': '0.200 mol', 'Moles of product': '0.100 mol'}, dict(zero='Mass of reactant', board=['Edexcel', 'OCR'])),
 ('Reacting Mass, Yield', 'Mass of reactant=10.6; Mr of reactant=Na2CO3; Reactant in=1; Product in=2; Mr of product=NaCl', {'Moles of product': '0.200 mol', 'Mass of product': '11.7 g'}, dict(board=['Edexcel', 'OCR'])),
 ('Calorimetry Q=mcDT', 'Mass heated=50.0; Change=6.70; or volume of sol=25.0; and its conc=1.00', {'Heat gained': '1.40 kJ', 'Enthalpy change': '-56.0 kJ mol-1'}, dict(work=['Neutralisation: choose water formed'], zero='and its conc', board='Edexcel')),
 ('Calorimetry q=mcDT', 'Mass heated=50.0; Change=6.70; or volume of sol=25.0; and its conc=1.00', {'Heat gained': '1.40 kJ', 'Enthalpy change': '-56.0 kJ mol-1'}, dict(work=['Neutralisation: choose water formed'], zero='and its conc', board='OCR')),
 ('Kp', 'Pressures=atm; The table=partial', {'Kp': '1.47 atm-1/2'}, dict(table=[['1', '', '12.0'], ['1/2', '', '26.0'], ['1', '', '90.0']], work=['as typed'], board=['Edexcel', 'OCR'])),
 ('Kc', 'Volume=5.00', {'Kc': '1.31 dm3 mol-1'}, dict(table=[['1/2', '2.00', ''], ['3/2', '3.00', ''], ['1', '0', '0.800']], board=['Edexcel', 'OCR'])),
 ('Kc', 'The table is in=mol dm', {'Kc': '1.12 dm3/2 mol-1/2'}, dict(table=[['1', '', '0.400'], ['1/2', '', '0.0500'], ['1', '', '0.100']], board=['Edexcel', 'OCR'])),
 ('Gibbs from a Table', 'or DH=91.6; Temperature=298', {'DG': '27.5 kJ mol-1'}, dict(table=[['R', '1', '', '130.7'], ['P', '1', '', '345.8']], board=['Edexcel', 'OCR'])),
 ('Relative Atomic Mass', 'Abundances=Percent; Relative atomic mass=55.91', {'Abundance': '2.12 %'}, dict(table=[['54', '5.85'], ['56', '91.75'], ['57', ''], ['58', '0.28']], board=['Edexcel', 'OCR'])),
 ('Rate from a Graph', 'What is=something; Time at point 1=1.50 min; Value at point 1=0.640; Time at point 2=9.50 min; Value at point 2=0.160; Rate=? min-1', {'Gradient of tangent': '-0.0600 min-1', 'Rate': '0.0600 min-1'}, dict(board=['Edexcel', 'OCR'])),
 ('Ideal Gas pV=nRT', 'Pressure=95; Volume=1.2; Temperature=290', {'Moles of gas': '0.0473 mol'}, dict(zero='Temperature', bad='Pressure=95; Volume=-1.2; Temperature=290', board='Edexcel')),
 ('Ideal Gas pV=nRT', 'Pressure=110; Moles of gas=0.040; Temperature=20 °C', {'Volume of gas': '0.885 dm3'}, dict(miss='Pressure=110; Moles of gas=0.040', board='Edexcel')),
 ('Empirical Formula', '', {'x in salt.xH2O': '10.0', 'Formula': 'Na2CO3.10H2O'}, dict(table=[['Na2CO3', '1.0'], ['H2O', '1.7']], board=['Edexcel', 'OCR'])),
 ('Empirical Formula', '', {'Empirical formula': 'CH2O'}, dict(table=[['C', '40.0'], ['H', '6.7'], ['O', '53.3']], bad=[['C', '40.0'], ['H', '-6.7'], ['O', '53.3']], board=['Edexcel', 'OCR'])),
 ('Overall Yield', 'Yield of step 1=65; Yield of step 2=40', {'Overall yield': '26.0 %'}, dict(bad='Yield of step 1=165; Yield of step 2=40', board=['Edexcel', 'OCR'])),
 ('Overall Yield', 'Yield of step 1=65; Yield of step 2=40; Yield of step 3=85', {'Overall yield': '22.1 %'}, dict(zero='Yield of step 2', board=['Edexcel', 'OCR'])),
 ('Overall Yield', 'Yield of step 1=75; Overall=33', {'Yield of step 2': '44.0 %'}, dict(bad='Yield of step 1=30; Overall=45', board=['Edexcel', 'OCR'])),
 ('Hess: Formation Data', '', {'DH of the reaction': '41.0 kJ mol-1'}, dict(table=[['R', '1', '-394'], ['R', '1', '0'], ['P', '1', '-111'], ['P', '1', '-242']], miss=[['R', '1', '-394'], ['P', '1', '']], board=['Edexcel', 'OCR'])),
 ('Hess: Formation Data', 'DH=-41', {'DfH': '-394 kJ mol-1'}, dict(table=[['R', '1', '-111'], ['R', '1', '-242'], ['P', '1', '']], board=['Edexcel', 'OCR'])),
 ('Hess: Combustion Data', '', {'DH of the reaction': '-136 kJ mol-1'}, dict(table=[['R', '1', '-1411'], ['R', '1', '-286'], ['P', '1', '-1561']], bad=[['R', '1', ''], ['R', '1', ''], ['P', '1', '-1561']], board=['Edexcel', 'OCR'])),
 ('Hess: Combustion Data', '', {'DH of the reaction': '-76.0 kJ mol-1'}, dict(table=[['R', '1', '-394'], ['R', '2', '-286'], ['P', '1', '-890']], board=['Edexcel', 'OCR'])),
 ('Hess: Same Products', '', {'DH of the reaction': '-13.0 kJ mol-1'}, dict(table=[['R', '1', '-84'], ['P', '1', '-71']], miss=[['R', '1', ''], ['P', '1', '']], board=['Edexcel', 'OCR'])),
 ('Hess: Same Products', 'DH=8.5', {'Its enthalpy change': '-70.5 kJ mol-1'}, dict(table=[['R', '1', '-62.0'], ['P', '1', '']], board=['Edexcel', 'OCR'])),
 ('Rf Value', 'Distance of the spot=2.7; Distance of solvent=7.5', {'Rf': '0.360'}, dict(bad='Distance of the spot=8.7; Distance of solvent=7.5', zero='Distance of the spot', board=['Edexcel', 'OCR'])),
 ('Rf Value', 'Rf=0.62; Distance of solvent=9.0', {'Distance of the spot': '5.58 cm'}, dict(board=['Edexcel', 'OCR'])),
 ('Kw of Pure Water', 'Kw=5.5e-14', {'pH': '6.63', '[H+] (=[OH-])': '2.35x10-7 mol dm-3'}, dict(zero='Kw', board='OCR')),
 ('Kw of Pure Water', 'pH=6.70', {'Kw': '3.98x10-14 mol2 dm-6'}, dict(board='OCR')),
 # (the end of those)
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
# ... and the words of the other boards' questions: each finds this tool there
_BOTH = {'half life': 'Half-Life', 'half lives': 'Half-Life', 'concentration time graph': 'Conc.-Time', 'continuous monitoring': 'Conc.-Time', 'rate concentration graph': 'Rate-Conc.',
 'clock': 'ln k Graph: Data', 'order of reaction': 'Orders from', 'rate constant': 'Rate Equation', 'ln k': 'ln k Graph: Gradient', 'pre exponential': 'Arrhenius Eq', 'cooling curve': 'Temp.-Time',
 'extrapolate': 'Temp.-Time', 'enthalpy of neutralisation': 'Calorimetry', 'peak area': 'NMR Peak', 'integration': 'NMR Peak', 'splitting': 'NMR Peak', 'ionic formula': 'Formula from Ions',
 'successive ionisation': 'Ionisation', 'oxidation number': 'Oxidation Number', 'oxidation state': 'Oxidation Number', 'rtp': 'Gas Volume', 'atom economy': 'Atom Economy',
 'percentage error': '% Uncertainty', 'kw': 'Kw of', 'indicator': 'Titration Curve', 'electron configuration': 'Protons',
 'elemental analysis': 'Empirical', 'polymer': 'Mr of a Polymer', 'condensation polymer': 'Mr of a Polymer', 'addition polymer': 'Mr of a Polymer', 'monomer': 'Mr of a Polymer',
 'ligand': 'Formula of a Complex', 'coordination number': 'Formula of a Complex', 'fuel': 'Energy from', 'energy density': 'Energy from', 'fuel cell': 'Cell from', 'moles produced': 'Reacting Mass',
 'prepare solution': 'Moles', 'minimum temperature': 'Gibbs'}
BOARD_WORDS = {'Edexcel': {**_BOTH, 'total entropy': 'Total Entropy', 'surroundings': 'Total Entropy', 'feasible': 'Gibbs', 'lattice energy': 'Born-Haber', 'emf': 'Standard Emf', 'electrode potential': 'Standard Emf',
 'diatomic': 'Mass Spec', 'mass spectrum': 'Mass Spec', 'pkw': 'Kw of', 'equilibrium': 'DG and K'},
 'OCR': {**_BOTH, 'lattice enthalpy': 'Born-Haber', 'cell potential': 'Cell Potential', 'electrode potential': 'Cell Potential', 'gas chromatography': 'Gas Chrom', 'retention time': 'Gas Chrom',
 'peak area': 'NMR Peak', 'calibration': 'Calibration', 'colorimeter': 'Calibration'}}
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
