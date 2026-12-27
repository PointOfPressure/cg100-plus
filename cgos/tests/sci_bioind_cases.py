"""A second set of cases for A-level Biology at Edexcel and OCR A (sci_chem_cases.py says how they are written), by somebody who did not write the forms:
every value is worked out by v210bioind_check.py from the definitions, never from CG100+. MENDED in a comment: it was wrong when this was played first."""
SUBJECT = 'Biology'
CASES = [
 # --- Calibration Line
 ('Calibration Line', 'Conc. at point 1=0; Reading at point 1=0.020; Conc. at point 2=10.0; Reading at point 2=0.820; Reading of the sample=0.500', {'Conc. of the sample': '6.0 mol dm-3'},
  dict(board=['Edexcel', 'OCR'], miss='Conc. at point 1=0; Reading at point 1=0.020; Conc. at point 2=10.0; Reading of the sample=0.500', bad='Conc. at point 1=4.0; Reading at point 1=0.020; Conc. at point 2=4.0; Reading at point 2=0.820; Reading of the sample=0.500', zero='Conc. at point 1=2.0; Reading at point 1=0.40; Conc. at point 2=6.0; Reading at point 2=0.80; Reading of the sample=0.10')),      # 6.00; the zero: the line gives -1.0
 ('Calibration Line', 'Concentrations in=%; Conc. at point 1=2.0; Reading at point 1=88.0; Conc. at point 2=8.0; Reading at point 2=31.0; Reading of the sample=50.0', {'Conc. of the sample': '6.0 %'},
  dict(board=['Edexcel', 'OCR'], bad='Concentrations in=%; Conc. at point 1=2.0; Reading at point 1=0.300; Conc. at point 2=8.0; Reading at point 2=0.300; Reading of the sample=0.300')),      # transmission: the line falls
 ('Calibration Line', 'Concentrations in=g; Conc. at point 1=1.00; Reading at point 1=0.150; Conc. at point 2=5.00; Reading at point 2=0.750; Conc. of the sample=3.50', {'Reading of the sample': '0.525'},
  dict(board=['Edexcel', 'OCR'])),
 ('Calibration Line', 'Concentrations in=units; Conc. at point 1=2.00; Reading at point 1=0.200; Conc. at point 2=8.00; Reading of the sample=0.450; Conc. of the sample=5.00', {'Reading at point 2': '0.700'},
  dict(board=['Edexcel', 'OCR'])),      # the second reading
 ('Calibration Line', 'Concentrations in=mol; Conc. at point 1=0.20; Reading at point 1=0.12; Conc. at point 2=1.40; Reading at point 2=0.96; Reading of the sample=0.12', {'Conc. of the sample': '0.20 mol dm-3'},
  dict(board=['Edexcel', 'OCR'])),      # the first point itself: 0.20
 ('Calibration Line', 'Concentrations in=cells; Conc. at point 1=1.00e6; Reading at point 1=0.105; Conc. at point 2=5.00e6; Reading at point 2=0.505; Reading of the sample=0.655', {'Conc. of the sample': '6500000 per cm3'},
  dict(board=['Edexcel', 'OCR'], work=['outside the two points'])),
 # --- Vitamin C, DCPIP
 ('Vitamin C, DCPIP', 'Standard: conc.=1.00; Standard: volume=1.50; Juice: volume=3.20; Volume of the drink=250', {'Juice: conc.': '0.469 mg cm-3', 'Vitamin C in it': '117 mg'},
  dict(board='Edexcel', zero='Juice: volume', miss='Standard: conc.=1.00; Standard: volume=1.50', bad='Standard: conc.=1.00; Standard: volume=1.50; Juice: volume=-3.20; Volume of the drink=250', unit='Standard: conc.=0.100 %; Standard: volume=1.50; Juice: volume=3.20; Volume of the drink=0.250 dm3')),
 ('Vitamin C, DCPIP', 'Standard: conc.=2.00; Standard: volume=1.20; Juice: conc.=0.800', {'Juice: volume used': '3.00 cm3'},
  dict(board='Edexcel')),      # 2.00x1.20/0.800
 ('Vitamin C, DCPIP', 'Standard: volume=1.25; Juice: volume=2.50; Juice: conc.=0.440', {'Standard: conc.': '0.880 mg cm-3'},
  dict(board='Edexcel')),
 ('Vitamin C, DCPIP', 'Standard: conc.=1.60; Juice: volume=4.10; Juice: conc.=0.380', {'Standard: volume used': '0.974 cm3'},
  dict(board='Edexcel')),
 ('Vitamin C, DCPIP', 'Standard: conc.=500 µg cm-3; Standard: volume=2.00; Juice: volume=0.800; Juice: conc.=? %; Volume of the drink=0.330 dm3; Vitamin C in it=? g', {'Juice: conc.': '0.125 %', 'Vitamin C in it': '0.413 g'},
  dict(board='Edexcel')),      # 1.25 mg cm-3=0.125 %; 412.5 mg
 ('Vitamin C, DCPIP', 'Standard: conc.=1.00; Standard: volume=1.00; Juice: volume=2.50; Vitamin C in it=60.0', {'Juice: conc.': '0.400 mg cm-3', 'Volume of the drink': '150 cm3'},
  dict(board='Edexcel')),      # 150 cm3 of it
 # --- Temperature, Q10
 ('Temperature, Q10', 'Rate at the lower T=9.50; Rate at the higher T=21.4', {'Q10': '2.25'},
  dict(board=['Edexcel', 'OCR'], zero='Rate at the lower T', miss='Rate at the lower T=9.50', bad='Rate at the lower T=9.50; Rate at the higher T=-21.4', work=['10 °C apart'])),
 ('Temperature, Q10', 'Rate at the lower T=2.40; Lower temperature=15; Rate at the higher T=5.10; Higher temperature=20', {'Q10': '4.52'},
  dict(board=['Edexcel', 'OCR'], zero='Rate at the lower T=2.4; Lower temperature=20; Rate at the higher T=5.1; Higher temperature=20', miss='Rate at the lower T=2.4; Lower temperature=20; Rate at the higher T=5.1', bad='Rate at the lower T=2.4; Lower temperature=30; Rate at the higher T=5.1; Higher temperature=20')),      # (5.10/2.40)^2
 ('Temperature, Q10', 'Rate at the lower T=3.20; Q10=1.90', {'Rate at the higher T': '6.08'},
  dict(board=['Edexcel', 'OCR'])),
 ('Temperature, Q10', 'Rate at the higher T=0.0480; Q10=2.10', {'Rate at the lower T': '0.0229'},
  dict(board=['Edexcel', 'OCR'])),
 ('Temperature, Q10', 'Rate at the lower T=8.00; Lower temperature=35; Rate at the higher T=2.00; Higher temperature=55', {'Q10': '0.500'},
  dict(board=['Edexcel', 'OCR'], miss='Rate at the lower T=2.4; Higher temperature=20; Rate at the higher T=5.1')),      # past the optimum: 0.25^(1/2)
 ('Temperature, Q10', 'Rate at the lower T=2.00; Lower temperature=20; Rate at the higher T=6.00; Q10=2.00', {'Higher temperature': '35.8 °C'},
  dict(board=['Edexcel', 'OCR'])),      # 20+10ln3/ln2
 ('Temperature, Q10', 'Rate at the lower T=2.00; Higher temperature=40; Rate at the higher T=8.00; Q10=2.00', {'Lower temperature': '20.0 °C'},
  dict(board=['Edexcel', 'OCR'])),      # two steps of 10 below 40
 ('Temperature, Q10', 'Lower temperature=12; Higher temperature=27; Rate at the higher T=0.900; Q10=2.50', {'Rate at the lower T': '0.228'},
  dict(board=['Edexcel', 'OCR'])),
 # --- Rf Value
 ('Rf Value', 'Moved by solute=4.35; Moved by solvent=7.50', {'Rf': '0.580'},
  dict(board=['Edexcel', 'OCR'], zero='Moved by solvent', miss='Moved by solute=4.35', bad='Moved by solute=7.60; Moved by solvent=7.50', unit='Moved by solute=43.5 mm; Moved by solvent=0.0750 m')),
 ('Rf Value', 'Moved by solvent=82.0 mm; Rf=0.410; Moved by solute=? mm', {'Moved by solute': '33.6 mm'},
  dict(board=['Edexcel', 'OCR'])),
 ('Rf Value', 'Moved by solute=31.0 mm; Rf=0.620', {'Moved by solvent': '5.00 cm'},
  dict(board=['Edexcel', 'OCR'], bad='Moved by solute=3.1; Rf=1.2', zero='Moved by solute=3.1; Rf=0')),
 ('Rf Value', 'Moved by solute=12.0 mm; Moved by solvent=9.60 cm', {'Rf': '0.125'},
  dict(board=['Edexcel', 'OCR'])),
 ('Rf Value', 'Moved by solute=6.60; Moved by solvent=6.60', {'Rf': '1.00'},
  dict(board=['Edexcel', 'OCR'])),      # with the front: 1.00
 # --- Magnification
 ('Magnification', 'Size of image=36.0; Size of real object=24.0', {'Magnification': '1500'},
  dict(board=['Edexcel', 'OCR'], zero='Size of real object', miss='Size of image=36.0', bad='Size of image=-36.0; Size of real object=24.0', unit='Size of image=3.60 cm; Size of real object=0.0240 mm')),
 ('Magnification', 'Size of image=52.0; Magnification=8000', {'Size of real object': '6.50 µm'},
  dict(board=['Edexcel', 'OCR'])),
 ('Magnification', 'Size of real object=850 nm; Magnification=20000', {'Size of image': '17.0 mm'},
  dict(board=['Edexcel', 'OCR'])),      # 17 mm
 # --- Mitotic Index
 ('Mitotic Index', 'Cells in mitosis=36; Total cells seen=480; Length of cell cycle=24.0', {'Mitotic index': '7.50 %', 'Time in the stage': '1.80 h'},
  dict(board=['Edexcel', 'OCR'], zero='Total cells seen', miss='Cells in mitosis=36', bad='Cells in mitosis=490; Total cells seen=480; Length of cell cycle=24.0')),      # 7.50 %; 1.80 h
 ('Mitotic Index', 'Cells in mitosis=27; Total cells seen=360; Mitotic index=? (0 to 1)', {'Mitotic index': '0.0750 (0 to 1)'},
  dict(board=['Edexcel', 'OCR'])),
 ('Mitotic Index', 'Total cells seen=640; Mitotic index=12.5', {'Cells in mitosis': '80'},
  dict(board=['Edexcel', 'OCR'])),      # 80 cells
 ('Mitotic Index', 'Cells in mitosis=45; Mitotic index=0.180 (0 to 1)', {'Total cells seen': '250'},
  dict(board=['Edexcel', 'OCR'], bad='Cells in mitosis=45; Mitotic index=180', zero='Cells in mitosis=45; Mitotic index=0')),      # 250
 ('Mitotic Index', 'Cells in mitosis=30; Total cells seen=400; Time in the stage=90 min', {'Mitotic index': '7.50 %', 'Length of cell cycle': '20.0 h'},
  dict(board=['Edexcel', 'OCR'])),      # 1.5 h/0.075
 ('Mitotic Index', 'Mitotic index=5.00; Length of cell cycle=16.0; Time in the stage=? min', {'Time in the stage': '48.0 min'},
  dict(board=['Edexcel', 'OCR'])),      # 48 min
 ('Mitotic Index', 'Cells in mitosis=0; Total cells seen=200', {'Mitotic index': '0 %'},
  dict(board=['Edexcel', 'OCR'])),      # none is 0 %
 # --- Counting Cells
 ('Counting Cells', 'Cells or colonies=62.0; or square: its side=0.2; Depth of the square=0.1; Dilution factor=1000', {'Cells in original': '1.6e10 per cm3'},
  dict(board=['Edexcel', 'OCR'], miss='Cells or colonies=62.0; or square: its side=0.2; Dilution factor=1000', zero='Depth of the square')),      # 62/0.004 mm3=15500 mm-3, x1000 (dilution) x1000 (mm3 in a cm3)
 ('Counting Cells', 'Cells or colonies=18.0; or square: its side=1; Depth of the square=0.1; Dilution factor=10; Cells in original=? per mm3', {'Cells in original': '1800 per mm3'},
  dict(board=['Edexcel', 'OCR'])),      # 18/0.1x10
 ('Counting Cells', 'Cells or colonies=9.50; or square: its side=0.05; Depth of the square=100 µm; Dilution factor=1', {'Cells in original': '3.8e7 per cm3'},
  dict(board=['Edexcel', 'OCR'])),      # 9.5/2.5x10-4 mm3
 ('Counting Cells', 'Cells or colonies=74; Volume counted=0.10; Dilution factor=1e4; Cells in original=? CFU cm-3', {'Cells in original': '7400000 CFU cm-3'},
  dict(board='OCR')),      # 740x10^4
 ('Counting Cells', 'Cells or colonies=132; Volume counted=0.25; Dilution factor=1e6; Cells in original=? PFU cm-3; Whole volume=20.0', {'Cells in original': '5.3e8 PFU cm-3', 'Cells in all of it': '1.1e10'},
  dict(board='OCR')),
 ('Counting Cells', 'or square: its side=0.2; Depth of the square=0.1; Dilution factor=100; Cells in original=5.00e8', {'Cells or colonies': '20.0'},
  dict(board=['Edexcel', 'OCR'])),      # 20 in a square
 ('Counting Cells', 'Cells or colonies=25.0; or square: its side=0.2; Depth of the square=0.1; Dilution factor=; Cells in original=6.25e8', {'Dilution factor': '100'},
  dict(board=['Edexcel', 'OCR'], bad='Cells or colonies=-25; or square: its side=0.2; Depth of the square=0.1; Dilution factor=; Cells in original=6.25e8')),      # the dilution, 100
 # --- Water Potential
 ('Water Potential', 'Osmotic potential=-750; Turgor pressure P=420', {'Water potential psi': '-330 kPa'},
  dict(board='Edexcel', bad='Osmotic potential=750; Turgor pressure P=420', miss='Osmotic potential=-750', unit='Osmotic potential=-0.750 MPa; Turgor pressure P=420')),
 ('Water Potential', 'Water potential=0; Osmotic potential=-640', {'Turgor pressure P': '640 kPa'},
  dict(board='Edexcel', bad='Water potential=100; Osmotic potential=-640; Turgor pressure P=50')),      # fully turgid
 ('Water Potential', 'Water potential=-350; Turgor pressure P=280; Osmotic potential=? MPa', {'Osmotic potential pi': '-0.630 MPa'},
  dict(board='Edexcel')),
 ('Water Potential', 'Osmotic potential=-120; Turgor pressure P=-1100', {'Water potential psi': '-1220 kPa'},
  dict(board='Edexcel')),      # tension in a xylem
 ('Water Potential', 'Osmotic potential=-300; Turgor pressure P=450', {'Water potential psi': '150 kPa'},
  dict(board='Edexcel', work=['Over 0'])),      # under pressure: over 0, asked about
 ('Water Potential', 'Osmotic potential=-500; Turgor pressure P=0; psi of the other side=-700', {'Water potential psi': '-500 kPa'},
  dict(board='Edexcel')),      # plasmolysed
 ('Water Potential', 'Solute potential=-900; Pressure potential=350', {'Water potential psi': '-550 kPa'},
  dict(board='OCR', bad='Solute potential=-300; Pressure potential=450')),
 ('Water Potential', 'Water potential=-1.20 MPa; Pressure potential=300', {'Solute potential psis': '-1500 kPa'},
  dict(board='OCR')),
 # --- Tensile Strength
 ('Tensile Strength', 'Mass that breaks it=420; Diameter of a fibre=0.300', {'Force that breaks it': '4.12 N', 'Area of one fibre': '0.0707 mm2', 'Tensile strength': '58.3 MPa'},
  dict(board='Edexcel', zero='Diameter of a fibre', miss='Fibres side by side=2', bad='Mass that breaks it=-420; Diameter of a fibre=0.300', unit='Mass that breaks it=0.420 kg; Diameter of a fibre=300 µm')),      # 4.12 N on 0.0707 mm2
 ('Tensile Strength', 'Force that breaks it=6.50; Diameter of a fibre=0.450; Tensile strength=? N m-2', {'Mass that breaks it': '663 g', 'Area of one fibre': '0.159 mm2', 'Tensile strength': '4.09e7 N m-2'},
  dict(board='Edexcel')),
 ('Tensile Strength', 'Force that breaks it=12.0; Fibres side by side=4; Area of one fibre=0.0500', {'Mass that breaks it': '1220 g', 'Diameter of a fibre': '0.252 mm', 'Tensile strength': '60.0 MPa'},
  dict(board='Edexcel', bad='Force that breaks it=12.0; Fibres side by side=2.5; Area of one fibre=0.0500')),      # 12/(4x0.05)
 ('Tensile Strength', 'Force that breaks it=3.00; Tensile strength=60.0; Diameter of a fibre=? µm', {'Mass that breaks it': '306 g', 'Area of one fibre': '0.0500 mm2', 'Diameter of a fibre': '252 µm'},
  dict(board='Edexcel')),      # 0.05 mm2, 252 um
 ('Tensile Strength', 'Tensile strength=45.0; Area of one fibre=0.200; Fibres side by side=2; Mass that breaks it=? kg', {'Diameter of a fibre': '0.505 mm', 'Force that breaks it': '18.0 N', 'Mass that breaks it': '1.83 kg'},
  dict(board='Edexcel')),      # 18 N
 ('Tensile Strength', 'Mass that breaks it=1.25 kg; Area of one fibre=2.50e-7 m2; Tensile strength=? N mm-2', {'Force that breaks it': '12.3 N', 'Diameter of a fibre': '0.564 mm', 'Tensile strength': '49.1 N mm-2'},
  dict(board='Edexcel')),
 # --- Fick's Law
 ("Fick's Law", 'Surface area=80.0; Conc. difference=0.300; Thickness=2.00', {'Rate of diffusion': '12.0'},
  dict(board='Edexcel', zero='Thickness', miss='Surface area=80.0; Thickness=2.00', bad='Surface area=80.0; Conc. difference=-0.300; Thickness=2.00')),
 ("Fick's Law", 'Conc. difference=0.500; Thickness=4.00; Diffusion constant=0.200; Rate of diffusion=1.50', {'Surface area': '60.0'},
  dict(board='Edexcel')),
 ("Fick's Law", 'Surface area=60.0; Thickness=1.50; Rate of diffusion=24.0', {'Conc. difference': '0.600'},
  dict(board='Edexcel')),
 ("Fick's Law", 'Surface area=60.0; Conc. difference=0.450; Diffusion constant=2.00; Rate of diffusion=18.0', {'Thickness': '3.00'},
  dict(board='Edexcel')),
 ("Fick's Law", 'Surface area=50.0; Conc. difference=0.400; Thickness=2.50; Diffusion constant=; Rate of diffusion=32.0', {'Diffusion constant': '4.00'},
  dict(board='Edexcel')),      # the constant itself: 4.00
 ("Fick's Law", 'Work out=how; Area: times=3; Difference: times=0.5; Thickness: times=0.25', {'Rate: times': '6.0'},
  dict(board='Edexcel', zero='Thickness: times', miss='Work out=how', bad='Work out=how; Area: times=3; Difference: times=0.5; Thickness: times=0.25; Rate: times=4')),
 ("Fick's Law", 'Work out=how; Thickness: times=0.5', {'Rate: times': '2.0'},
  dict(board='Edexcel', work=['taken as unchanged'], bad='Work out=how; Thickness: times=-0.5')),
 ("Fick's Law", 'Work out=how; Area: times=2; Difference: times=1; Rate: times=5.00', {'Thickness: times': '0.400'},
  dict(board='Edexcel')),      # the thickness: 0.4
 ("Fick's Law", 'Work out=how; Difference: times=1.5; Thickness: times=2; Rate: times=3.00', {'Area: times': '4.0'},
  dict(board='Edexcel')),
 # --- BMI, Waist-to-Hip
 ('BMI, Waist-to-Hip', 'Body mass=72.5; Height=1.64', {'Body mass index, BMI': '27.0 kg m-2'},
  dict(board='Edexcel', zero='Height', miss='Body mass=72.5', bad='Body mass=-72.5; Height=1.64', unit='Body mass=72500 g; Height=164 cm')),
 ('BMI, Waist-to-Hip', 'Height=1.80; Body mass index, BMI=22.0', {'Body mass': '71.3 kg'},
  dict(board='Edexcel')),
 ('BMI, Waist-to-Hip', 'Body mass=58.0; Body mass index, BMI=20.5; Height=? cm', {'Height': '168 cm'},
  dict(board='Edexcel')),
 ('BMI, Waist-to-Hip', 'Waist=79.0; Hip=98.0', {'Waist-to-hip ratio': '0.806'},
  dict(board='Edexcel', zero='Hip', miss='Hip=98.0', bad='Waist=-79; Hip=98')),
 ('BMI, Waist-to-Hip', 'Hip=1.02 m; Waist-to-hip ratio=0.900; Waist=? cm', {'Waist': '91.8 cm'},
  dict(board='Edexcel')),
 ('BMI, Waist-to-Hip', 'Body mass=64.0; Height=172 cm; Waist=750 mm; Hip=94.0', {'Body mass index, BMI': '21.6 kg m-2', 'Waist-to-hip ratio': '0.798'},
  dict(board='Edexcel')),      # both halves
 # --- Minute Ventilation
 ('Minute Ventilation', 'Time of one breath=4.00; Tidal volume=0.450', {'Breathing rate': '15.0 min-1', 'Minute ventilation': '6.75 dm3 min-1'},
  dict(board='Edexcel', zero='Time of one breath', miss='Tidal volume=0.450', bad='Time of one breath=-4; Tidal volume=0.45', unit='Time of one breath=4000 ms; Tidal volume=450 cm3')),
 ('Minute Ventilation', 'Breathing rate=16.0; Minute ventilation=8.00; Tidal volume=? cm3', {'Time of one breath': '3.75 s', 'Tidal volume': '500 cm3'},
  dict(board='Edexcel')),
 # --- Ventilation Rate
 ('Ventilation Rate', 'Breathing rate=14.0; Tidal volume=520 cm3; Ventilation rate=? dm3 min-1', {'Time of one breath': '4.29 s', 'Ventilation rate': '7.28 dm3 min-1'},
  dict(board='OCR', zero='Breathing rate', miss='Tidal volume=520 cm3', bad='Breathing rate=14.0; Tidal volume=-520 cm3; Ventilation rate=? dm3 min-1')),
 ('Ventilation Rate', 'Tidal volume=0.400; Ventilation rate=9.60', {'Breathing rate': '24.0 min-1', 'Time of one breath': '2.50 s'},
  dict(board='OCR')),
 # --- Index of Diversity
 ('Index of Diversity', '', {'Index of diversity': '3.18', 'Species richness': '5'},
  dict(board='Edexcel', miss=[['24'], ['']], zero=[['1'], ['1'], ['1']], bad=[['4'], ['-2']], table=[['24'], ['13'], ['7'], ['1'], ['5']])),      # 50x49/772; all 1: over nothing
 ('Index of Diversity', 'Formula=D=1', {'Index of diversity': '0.672', 'Species richness': '5'},
  dict(board='Edexcel', table=[['24'], ['13'], ['7'], ['1'], ['5']])),
 ('Index of Diversity', '', {'Index of diversity': '2.02', 'Species richness': '2'},
  dict(board='Edexcel', table=[['12'], ['0'], ['8']])),      # 0: not a species there
 ('Index of Diversity', 'The question gives=N; All organisms, N=80; Sn(n-1)=1264', {'Index of diversity': '5.00'},
  dict(board='Edexcel', bad='The question gives=N; All organisms, N=80; Sn(n-1)=-1', miss='The question gives=N; All organisms, N=80', zero='The question gives=N; All organisms, N=80; Sn(n-1)=0')),
 ('Index of Diversity', '', {'Index of diversity': '20.1', 'Species richness': '26'},
  dict(board='Edexcel', table=[['3'], ['14'], ['15'], ['92'], ['65'], ['35'], ['89'], ['79'], ['32'], ['38'], ['46'], ['26'], ['43'], ['38'], ['32'], ['79'], ['50'], ['28'], ['84'], ['19'], ['71'], ['69'], ['39'], ['93'], ['75'], ['10']])),      # a full table
 ('Index of Diversity', '', {'Index of diversity': '1.07', 'Species richness': '2'},
  dict(board='Edexcel', bad=[['30']], table=[['30'], ['1']])),      # 30x31/(30x29); one species only is refused
 # --- Simpson's Index
 ("Simpson's Index", '', {"Simpson's Index, D": '0.672', 'Species richness': '5'},
  dict(board='OCR', miss=[['']], zero=[['0'], ['0']], bad=[['4'], ['-2']], table=[['24'], ['13'], ['7'], ['1'], ['5']])),      # 1-820/2500
 ("Simpson's Index", 'Formula=D=N', {"Simpson's Index, D": '3.18', 'Species richness': '5'},
  dict(board='OCR', table=[['24'], ['13'], ['7'], ['1'], ['5']])),
 ("Simpson's Index", '', {"Simpson's Index, D": '0.750', 'Species richness': '4'},
  dict(board='OCR', table=[['1'], ['1'], ['1'], ['1']])),      # 1-4/16
 ("Simpson's Index", '', {"Simpson's Index, D": '0.00990', 'Species richness': '2'},
  dict(board='OCR', bad=[['200']], table=[['200'], ['1']])),      # nearly one species: 0.00990
 ("Simpson's Index", '', {"Simpson's Index, D": '0.540', 'Species richness': '3'},
  dict(board='OCR', table=[['6'], ['0'], ['3'], ['1']])),
 # --- Genetic Diversity
 ('Genetic Diversity', 'Polymorphic gene loci=14; All gene loci=52', {'Genetic diversity': '0.269'},
  dict(board='OCR', zero='All gene loci', miss='Polymorphic gene loci=14', bad='Polymorphic gene loci=60; All gene loci=52')),
 ('Genetic Diversity', 'Polymorphic gene loci=9; All gene loci=45; Genetic diversity=? %', {'Genetic diversity': '20.0 %'},
  dict(board='OCR')),
 ('Genetic Diversity', 'All gene loci=40; Genetic diversity=0.300', {'Polymorphic gene loci': '12'},
  dict(board='OCR', bad='All gene loci=40; Genetic diversity=1.3')),
 ('Genetic Diversity', 'Polymorphic gene loci=12; Genetic diversity=24 %', {'All gene loci': '50'},
  dict(board='OCR')),
 ('Genetic Diversity', 'Polymorphic gene loci=0; All gene loci=33', {'Genetic diversity': '0'},
  dict(board='OCR')),
 # --- Heterozygosity Index
 ('Heterozygosity Index', 'Heterozygotes=57; Individuals in all=152', {'Heterozygosity index': '0.375'},
  dict(board='Edexcel', zero='Individuals in all', miss='Individuals in all=152', bad='Heterozygotes=157; Individuals in all=152')),
 ('Heterozygosity Index', 'Heterozygotes=33; Individuals in all=120; Heterozygosity index=? %', {'Heterozygosity index': '27.5 %'},
  dict(board='Edexcel')),
 ('Heterozygosity Index', 'Individuals in all=250; Heterozygosity index=0.360', {'Heterozygotes': '90'},
  dict(board='Edexcel', bad='Individuals in all=20; Heterozygosity index=0.360; Heterozygotes=-3')),
 ('Heterozygosity Index', 'Heterozygotes=21; Heterozygosity index=0.140', {'Individuals in all': '150'},
  dict(board='Edexcel')),
 ('Heterozygosity Index', 'Heterozygotes=80; Individuals in all=80', {'Heterozygosity index': '1.00'},
  dict(board='Edexcel')),      # all: 1
 # --- Mean and SD
 ('Mean and SD', '', {'Mean': '12.44', 'Standard deviation': '0.559', 'Median': '12.40', 'Range': '1.30'},
  dict(board=['Edexcel', 'OCR'], table=[['12.4'], ['11.8'], ['13.1'], ['12.0'], ['12.9']])),
 ('Mean and SD', '', {'Mean': '7.0', 'Standard deviation': '2.28', 'Median': '7.0', 'Range': '6.0'},
  dict(board=['Edexcel', 'OCR'], table=[['5'], ['9'], ['7'], ['7'], ['4'], ['10']])),
 ('Mean and SD', 'Frequencies=in', {'Mean': '4.7', 'Standard deviation': '0.885', 'Median': '5.0', 'Range': '3.0'},
  dict(board=['Edexcel', 'OCR'], table=[['3', '2'], ['4', '5'], ['5', '9'], ['6', '3']])),
 ('Mean and SD', '', {'Mean': '0.538', 'Standard deviation': '0.0585', 'Median': '0.535', 'Range': '0.140'},
  dict(board=['Edexcel', 'OCR'], table=[['0.52'], ['0.47'], ['0.61'], ['0.55']])),
 ('Mean and SD', '', {'Mean': '0.50', 'Standard deviation': '2.35', 'Median': '0.75', 'Range': '5.50'},
  dict(board=['Edexcel', 'OCR'], table=[['-2.5'], ['1.5'], ['0.0'], ['3.0']])),
 # --- Trophic Efficiency
 ('Trophic Efficiency', 'Energy available=21500; Energy transferred=1900', {'Energy lost': '19600 kJ', 'Efficiency': '8.84 %'},
  dict(board='Edexcel', zero='Energy available', miss='Energy available=21500', bad='Energy available=1500; Energy transferred=1870')),
 ('Trophic Efficiency', 'Values are=biomass; Biomass intake=4.80 kg; Biomass transferred=624', {'Biomass lost': '4180 g', 'Efficiency': '13.0 %'},
  dict(board='Edexcel')),
 ('Trophic Efficiency', 'Energy available=900; Efficiency=11.0', {'Energy transferred': '99.0 kJ', 'Energy lost': '801 kJ'},
  dict(board='Edexcel')),
 ('Trophic Efficiency', 'Energy transferred=84.0; Efficiency=0.120 (0 to 1)', {'Energy available': '700 kJ', 'Energy lost': '616 kJ'},
  dict(board='Edexcel')),
 ('Trophic Efficiency', 'Energy available=60.0 MJ; Energy lost=54000', {'Energy transferred': '6000 kJ', 'Efficiency': '10.0 %'},
  dict(board='Edexcel')),      # 6 MJ of 60
 ('Trophic Efficiency', 'Energy lost=450; Efficiency=10.0', {'Energy available': '500 kJ', 'Energy transferred': '50.0 kJ'},
  dict(board='Edexcel')),      # 450/0.9
 # --- Transfer Efficiency
 ('Transfer Efficiency', 'Biomass intake=350; Biomass transferred=42.0', {'Biomass lost': '308 g', 'Efficiency': '12.0 %'},
  dict(board='OCR', zero='Biomass intake', miss='Biomass transferred=42.0', bad='Biomass intake=35; Biomass transferred=42.0')),
 ('Transfer Efficiency', 'Values are=energy; Energy available=7.20 MJ; Energy transferred=640', {'Energy lost': '6560 kJ', 'Efficiency': '8.89 %'},
  dict(board='OCR')),
 ('Transfer Efficiency', 'Biomass transferred=1.50 kg; Efficiency=8.00', {'Biomass intake': '18800 g', 'Biomass lost': '17300 g'},
  dict(board='OCR')),
 ('Transfer Efficiency', 'Biomass intake=2.40 tonnes; Efficiency=9.50; Biomass transferred=? kg; Biomass lost=? kg', {'Biomass transferred': '228 kg', 'Biomass lost': '2170 kg'},
  dict(board='OCR')),
 ('Transfer Efficiency', 'Biomass lost=880; Efficiency=12.0', {'Biomass intake': '1000 g', 'Biomass transferred': '120 g'},
  dict(board='OCR')),      # 880/0.88
 # --- Respiratory Quotient
 ('Respiratory Quotient', 'CO2 produced=14.0; O2 consumed=20.0', {'RQ': '0.700'},
  dict(board=['Edexcel', 'OCR'], zero='O2 consumed', miss='CO2 produced=14.0', bad='CO2 produced=-14.0; O2 consumed=20.0')),
 ('Respiratory Quotient', 'O2 consumed=145; RQ=0.703', {'CO2 produced': '102'},
  dict(board=['Edexcel', 'OCR'])),
 # --- Linked Genes
 ('Linked Genes', 'Parent 2=ab and ab', {'Phenotype A-B-': '50.0 %', 'Phenotype aabb': '50.0 %'},
  dict(board=['Edexcel', 'OCR'])),      # 1:1
 ('Linked Genes', 'Parent 2=AB and ab', {'Phenotype A-B-': '75.0 %', 'Phenotype aabb': '25.0 %'},
  dict(board=['Edexcel', 'OCR'])),      # 3:1
 ('Linked Genes', 'Parent 1=Ab and aB; Parent 2=Ab and aB', {'Phenotype A-B-': '50.0 %', 'Phenotype A-bb': '25.0 %', 'Phenotype aaB-': '25.0 %'},
  dict(board=['Edexcel', 'OCR'])),      # 1:2:1, no aabb
 ('Linked Genes', 'Parent 1=AB and ab; Parent 2=ab and ab; Recombinants counted=38; All the offspring=250', {'Phenotype A-B-': '42.4 %', 'Phenotype A-bb': '7.60 %', 'Phenotype aaB-': '7.60 %', 'Phenotype aabb': '42.4 %', 'Recombinants, %': '15.2 %'},
  dict(board=['Edexcel', 'OCR'], miss='Parent 2=ab and ab; Recombinants counted=38', bad='Parent 1=AB and ab; Parent 2=ab and ab; Recombinants counted=138; All the offspring=250', zero='Parent 2=ab and ab; Recombinants counted=3; All the offspring=0')),      # 15.2 %
 ('Linked Genes', 'Parent 1=Ab and aB; Parent 2=ab and ab; Recombinants, %=12.0', {'Phenotype A-B-': '6.00 %', 'Phenotype A-bb': '44.0 %', 'Phenotype aaB-': '44.0 %', 'Phenotype aabb': '6.00 %'},
  dict(board=['Edexcel', 'OCR'], bad='Parent 1=Ab and aB; Parent 2=ab and ab; Recombinants, %=60')),
 ('Linked Genes', 'Parent 2=AB and ab; Recombinants, %=20.0', {'Phenotype A-B-': '66.0 %', 'Phenotype A-bb': '9.00 %', 'Phenotype aaB-': '9.00 %', 'Phenotype aabb': '16.0 %'},
  dict(board=['Edexcel', 'OCR'])),      # two heterozygotes: aabb 0.4x0.4
 ('Linked Genes', 'Parent 1=AB and ab; Parent 2=Ab and aB; Recombinants, %=0.100 (0 to 1)', {'Phenotype A-B-': '52.3 %', 'Phenotype A-bb': '22.8 %', 'Phenotype aaB-': '22.8 %', 'Phenotype aabb': '2.25 %'},
  dict(board=['Edexcel', 'OCR'])),      # aabb 0.45x0.05
 ('Linked Genes', 'Parent 1=AB and Ab; Parent 2=ab and ab; Recombinants, %=30.0', {'Phenotype A-B-': '50.0 %', 'Phenotype A-bb': '50.0 %'},
  dict(board=['Edexcel', 'OCR'])),      # only one gene differs: crossing over changes nothing
 ('Linked Genes', 'Parent 1=aB and ab; Parent 2=Ab and ab', {'Phenotype A-B-': '25.0 %', 'Phenotype A-bb': '25.0 %', 'Phenotype aaB-': '25.0 %', 'Phenotype aabb': '25.0 %'},
  dict(board=['Edexcel', 'OCR'])),      # 1:1:1:1
 ('Linked Genes', 'Parent 1=AB and AB; Parent 2=ab and ab', {'Phenotype A-B-': '100 %'},
  dict(board=['Edexcel', 'OCR'])),
 # --- Lincoln Index
 ('Lincoln Index', 'First sample=48; Second sample=65; Marked in it=13', {'Population size': '240'},
  dict(board='Edexcel', zero='Marked in it', miss='First sample=48; Second sample=65', bad='First sample=48; Second sample=65; Marked in it=66')),
 ('Lincoln Index', 'First sample=37; Second sample=52; Marked in it=11', {'Population size': '175'},
  dict(board='Edexcel')),      # 174.9
 ('Lincoln Index', 'First sample=80; Second sample=60; Population size=400', {'Marked in it, R': '12'},
  dict(board='Edexcel')),
 ('Lincoln Index', 'Second sample=45; Marked in it=9; Population size=350', {'First sample, S1': '70'},
  dict(board='Edexcel')),
 ('Lincoln Index', 'First sample=30; Marked in it=6; Population size=200', {'Second sample, S2': '40'},
  dict(board='Edexcel', bad='First sample=30; Marked in it=2.5; Population size=200; Second sample=20')),
 # --- Mark and Recapture
 ('Mark and Recapture', 'Marked, first=120; Caught, second=84; Marked in the second=16', {'Population size': '630'},
  dict(board='OCR', bad='Marked, first=12; Caught, second=84; Marked in the second=16', zero='Marked in the second', miss='Marked, first=120; Caught, second=84')),
 ('Mark and Recapture', 'Marked, first=25; Caught, second=25; Marked in the second=25', {'Population size': '25'},
  dict(board='OCR')),      # all of them marked
 # --- Population Growth
 ('Population Growth', 'Number at the start=250; Time for 1 division=30; Time=6', {'Number of divisions': '12.00', 'Number at the end': '1024000'},
  dict(board=['Edexcel', 'OCR'], miss='Number at the start=250; Time=6', bad='Number at the start=-250; Time for 1 division=30; Time=6; Number of divisions=3', zero='Number at the start=0; Number of divisions=3')),      # 250x2^12
 ('Population Growth', 'Number of divisions=8; Number at the end=1.28e6', {'Number at the start': '5000'},
  dict(board=['Edexcel', 'OCR'])),      # 5000
 # --- Growth Rate Constant
 ('Growth Rate Constant', 'Number at the start=1.50e3; Number at the end=9.60e4; Time between=3.00', {'Growth rate constant': '2.00 h-1', 'Generation time': '0.500 h'},
  dict(board='Edexcel', zero='Number at the start', miss='Number at the start=1.50e3; Number at the end=9.60e4', bad='Number at the start=-1500; Number at the end=9.60e4; Time between=3.00')),      # 6 doublings in 3 h, with 0.301
 ('Growth Rate Constant', 'Values are=already; log10 at the start=4.12; log10 at the end=5.47; Time between=9.00', {'Growth rate constant': '0.498 h-1', 'Generation time': '2.01 h'},
  dict(board='Edexcel', zero='Values are=already; log10 at the start=4.12; log10 at the end=5.47; Time between=0')),
 ('Growth Rate Constant', 'Number at the start=0.0500; Growth rate constant=1.50; Time between=2.00', {'Number at the end': '0.400', 'Generation time': '0.667 h'},
  dict(board='Edexcel')),      # absorbance: 0.05x10^(0.903)
 ('Growth Rate Constant', 'Values are=already; log10 at the start=3.00; Growth rate constant=0.800; Time between=5.00', {'log10 at the end': '4.20', 'Generation time': '1.25 h'},
  dict(board='Edexcel')),
 ('Growth Rate Constant', 'Number at the start=500; Number at the end=64000; Growth rate constant=3.50', {'Time between': '2.00 h', 'Generation time': '0.286 h'},
  dict(board='Edexcel')),
 ('Growth Rate Constant', 'Number at the start=8.00e6; Number at the end=2.00e6; Time between=4.00', {'Growth rate constant': '-0.500 h-1'},
  dict(board='Edexcel', work=['no generation time'])),      # dying: k below 0
 ('Growth Rate Constant', 'Number at the end=6.40e5; Time counted in=days; Growth rate constant=0.500; Time between=10.0', {'Number at the start': '20000', 'Generation time': '2.00 days'},
  dict(board='Edexcel')),
 # --- Percentage
 ('Percentage', 'Part=16; Whole=640', {'Percentage': '2.50 %', 'which is 1 in': '40.0'},
  dict(board='Edexcel', zero='Whole', miss='Part=16', bad='Part=-16; Whole=640')),
 ('Percentage', 'Part=16; Whole=640', {'Percentage': '2.50 %'},
  dict(board='OCR', zero='Whole', miss='Part=16', bad='Part=-16; Whole=640')),
 ('Percentage', 'Part=7; Whole=2400', {'Percentage': '0.292 %', 'which is 1 in': '343'},
  dict(board='Edexcel')),      # 1 in 343
 ('Percentage', 'Whole=850; Percentage=12.0', {'Part': '102', 'which is 1 in': '8.33'},
  dict(board='Edexcel')),
 ('Percentage', 'Whole=850; Percentage=12.0', {'Part': '102'},
  dict(board='OCR')),
 ('Percentage', 'Part=45; Percentage=0.300 (0 to 1)', {'Whole': '150', 'which is 1 in': '3.33'},
  dict(board='Edexcel')),
 ('Percentage', 'Part=45; Percentage=0.300 (0 to 1)', {'Whole': '150'},
  dict(board='OCR')),
 ('Percentage', 'Part=3.15; Whole=4.20', {'Percentage': '75.0 %', 'which is 1 in': '1.33'},
  dict(board='Edexcel')),      # a yield
 ('Percentage', 'Part=3.15; Whole=4.20', {'Percentage': '75.0 %'},
  dict(board='OCR')),      # a yield
 # --- Histogram: Density
 ('Histogram: Density', 'Class: from=10; Class: to=25; Frequency=36', {'Class width': '15.0', 'Frequency density': '2.40'},
  dict(board=['Edexcel', 'OCR'], zero='Class: from=10; Class: to=10; Frequency=36', miss='Frequency=36', bad='Class: from=25; Class: to=10; Frequency=36')),
 ('Histogram: Density', 'Class width=0.5; Frequency=14', {'Frequency density': '28.0'},
  dict(board=['Edexcel', 'OCR'])),
 ('Histogram: Density', 'Class: from=-5; Class: to=15; Frequency density=2.40', {'Class width': '20.0', 'Frequency': '48.0'},
  dict(board=['Edexcel', 'OCR'])),
 ('Histogram: Density', 'Class: from=30; Frequency=18; Frequency density=1.20', {'Class width': '15.0', 'Class: to': '45.0'},
  dict(board=['Edexcel', 'OCR'])),      # 15 wide: to 45
 ('Histogram: Density', 'Class: to=60; Class width=20; Frequency=0', {'Class: from': '40.0', 'Frequency density': '0'},
  dict(board=['Edexcel', 'OCR'])),      # an empty class
 ('Histogram: Density', 'Class: to=60; Class width=20; Frequency=9', {'Class: from': '40.0', 'Frequency density': '0.450'},
  dict(board=['Edexcel', 'OCR'])),
 # --- Percentage Error
 ('Percentage Error', 'Uncertainty each time=0.05; Value measured=12.4', {'Percentage error': '0.40 %'},
  dict(board=['Edexcel', 'OCR'], zero='Value measured', miss='Value measured=12.4', bad='Uncertainty each time=-0.05; Value measured=12.4')),
 ('Percentage Error', 'Uncertainty each time=0.05; Number of readings=2; Value measured=21.35', {'Percentage error': '0.47 %'},
  dict(board=['Edexcel', 'OCR'], bad='Uncertainty each time=0.05; Number of readings=1.5; Value measured=21.35')),      # a burette, start and end
 ('Percentage Error', 'Number of readings=2; Value measured=8.00; Percentage error=2.50', {'Uncertainty each time': '0.100'},
  dict(board=['Edexcel', 'OCR'])),
 ('Percentage Error', 'Uncertainty each time=0.50; Percentage error=4.0', {'Value measured': '13'},
  dict(board=['Edexcel', 'OCR'])),
 ('Percentage Error', 'Uncertainty each time=0.010; Value measured=0.85', {'Percentage error': '1.2 %'},
  dict(board=['Edexcel', 'OCR'])),
 # --- Chi-Squared Test
 ('Chi-Squared Test', 'Significance level=0.1', {'Chi-squared': '4.097', 'Degrees of freedom': '1', 'Critical value': '2.706', 'P': '0.0430', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', miss=[['20', '1'], ['', '3']], zero=[['0', '1'], ['0', '1']], bad=[['20.5', '1'], ['30', '1']], table=[['152', '3'], ['68', '1']])),
 ('Chi-Squared Test', 'Significance level=0.05', {'Chi-squared': '0.4700', 'Degrees of freedom': '3', 'Critical value': '7.815', 'P': '0.925', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', table=[['315', '9'], ['108', '3'], ['101', '3'], ['32', '1']])),
 ('Chi-Squared Test', 'Significance level=0.01', {'Chi-squared': '8.600', 'Degrees of freedom': '2', 'Critical value': '9.210', 'P': '0.0136', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', table=[['58', '1'], ['31', '1'], ['41', '1']])),
 ('Chi-Squared Test', 'Significance level=10 % (P=0.1)', {'Chi-squared': '4.097', 'Degrees of freedom': '1', 'Critical value': '2.706', 'P': '0.0430', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', miss=[['20', '1'], ['', '3']], zero=[['0', '1'], ['0', '1']], bad=[['20.5', '1'], ['30', '1']], table=[['152', '3'], ['68', '1']])),
 ('Chi-Squared Test', 'Significance level=5 % (P=0.05)', {'Chi-squared': '0.4700', 'Degrees of freedom': '3', 'Critical value': '7.815', 'P': '0.925', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', table=[['315', '9'], ['108', '3'], ['101', '3'], ['32', '1']])),
 ('Chi-Squared Test', 'Significance level=2.5 % (P=0.025)', {'Chi-squared': '8.600', 'Degrees of freedom': '2', 'Critical value': '7.378', 'P': '0.0136', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', table=[['58', '1'], ['31', '1'], ['41', '1']])),
 ('Chi-Squared Test', 'Significance level=1 % (P=0.01)', {'Chi-squared': '2.700', 'Degrees of freedom': '2', 'Critical value': '9.210', 'P': '0.259', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', table=[['20', '1'], ['34', '2'], ['26', '1']])),
 ('Chi-Squared Test', 'Significance level=0.5 % (P=0.005)', {'Chi-squared': '10.79', 'Degrees of freedom': '3', 'Critical value': '12.84', 'P': '0.0129', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', table=[['84', '9'], ['44', '3'], ['36', '3'], ['4', '1']])),
 ('Chi-Squared Test', 'Second column=none', {'Chi-squared': '29.78', 'Degrees of freedom': '4', 'Critical value': '9.488', 'P': 'less than 0.0001', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', bad=[['-5'], ['32']], miss=[['5']], table=[['9'], ['37'], ['21'], ['12'], ['11']])),
 ('Chi-Squared Test', 'Second column=expected', {'Chi-squared': '1.106', 'Degrees of freedom': '2', 'Critical value': '5.991', 'P': '0.575', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', bad=[['44', '40.5'], ['38', '53.2']], zero=[['44', '44'], ['38', '0']], table=[['44', '40.5'], ['38', '43.2'], ['18', '16.3']])),
 ('Chi-Squared Test', 'Second column=none; Critical value given=3.84', {'Chi-squared': '4.000', 'Degrees of freedom': '1', 'Critical value': '3.84', 'P': '0.0455', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', table=[['60'], ['40']])),      # 4.00 against a printed value
 ('Chi-Squared Test', 'Second column=none; Critical value given=4.00', {'Chi-squared': '4.000', 'Degrees of freedom': '1', 'Critical value': '4', 'P': '0.0455', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', table=[['60'], ['40']])),      # equal: significant
 ('Chi-Squared Test', '', {'Chi-squared': '0', 'Degrees of freedom': '1', 'Critical value': '3.841', 'P': '1.00', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', table=[['75', '3'], ['25', '1']])),      # exactly as expected: 0
 ('Chi-Squared Test', 'Second column=none', {'Chi-squared': '29.78', 'Degrees of freedom': '4', 'Critical value': '9.488', 'P': 'less than 0.0001', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', bad=[['-5'], ['32']], miss=[['5']], table=[['9'], ['37'], ['21'], ['12'], ['11']])),
 ('Chi-Squared Test', 'Second column=expected', {'Chi-squared': '1.106', 'Degrees of freedom': '2', 'Critical value': '5.991', 'P': '0.575', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', bad=[['44', '40.5'], ['38', '53.2']], zero=[['44', '44'], ['38', '0']], table=[['44', '40.5'], ['38', '43.2'], ['18', '16.3']])),
 ('Chi-Squared Test', 'Second column=none; Critical value given=3.84', {'Chi-squared': '4.000', 'Degrees of freedom': '1', 'Critical value': '3.84', 'P': '0.0455', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', table=[['60'], ['40']])),      # 4.00 against a printed value
 ('Chi-Squared Test', 'Second column=none; Critical value given=4.00', {'Chi-squared': '4.000', 'Degrees of freedom': '1', 'Critical value': '4', 'P': '0.0455', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', table=[['60'], ['40']])),      # equal: significant
 ('Chi-Squared Test', '', {'Chi-squared': '0', 'Degrees of freedom': '1', 'Critical value': '3.841', 'P': '1.00', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', table=[['75', '3'], ['25', '1']])),      # exactly as expected: 0
 # --- t-Test, Unpaired
 ('t-Test, Unpaired', 'Significance level=0.1', {'t': '4.710', 'Degrees of freedom': '9', 'Critical value': '1.833', 'P': '0.00110', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', miss=[['23.1', '19.8'], ['25.4', '']], bad=[['5', '3'], ['5', '4'], ['5', '6']], table=[['23.1', '19.8'], ['25.4', '21.0'], ['22.7', '20.3'], ['26.0', '18.9'], ['24.2', '22.4'], ['', '20.7']])),
 ('t-Test, Unpaired', 'Significance level=0.05', {'t': '1.951', 'Degrees of freedom': '10', 'Critical value': '2.228', 'P': '0.0796', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', table=[['5.2', '4.1'], ['6.1', '5.0'], ['4.8', '5.6'], ['5.9', '4.4'], ['6.6', '4.9'], ['5.0', '5.3']])),
 ('t-Test, Unpaired', 'Significance level=0.01', {'t': '3.505', 'Degrees of freedom': '11', 'Critical value': '3.106', 'P': '0.00492', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', table=[['102', '98'], ['110', '97'], ['99', '104'], ['108', '95'], ['105', '99'], ['111', '93'], ['104', '']])),
 ('t-Test, Unpaired', 'Significance level=10 % (P=0.1)', {'t': '4.710', 'Degrees of freedom': '9', 'Critical value': '1.833', 'P': '0.00110', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', miss=[['23.1', '19.8'], ['25.4', '']], bad=[['5', '3'], ['5', '4'], ['5', '6']], table=[['23.1', '19.8'], ['25.4', '21.0'], ['22.7', '20.3'], ['26.0', '18.9'], ['24.2', '22.4'], ['', '20.7']])),
 ('t-Test, Unpaired', 'Significance level=5 % (P=0.05)', {'t': '1.951', 'Degrees of freedom': '10', 'Critical value': '2.228', 'P': '0.0796', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', table=[['5.2', '4.1'], ['6.1', '5.0'], ['4.8', '5.6'], ['5.9', '4.4'], ['6.6', '4.9'], ['5.0', '5.3']])),
 ('t-Test, Unpaired', 'Significance level=2 % (P=0.02)', {'t': '3.505', 'Degrees of freedom': '11', 'Critical value': '2.718', 'P': '0.00492', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', table=[['102', '98'], ['110', '97'], ['99', '104'], ['108', '95'], ['105', '99'], ['111', '93'], ['104', '']])),
 ('t-Test, Unpaired', 'Significance level=1 % (P=0.01)', {'t': '3.987', 'Degrees of freedom': '6', 'Critical value': '3.707', 'P': '0.00723', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', table=[['0.31', '0.42'], ['0.35', '0.47'], ['0.29', '0.40'], ['0.38', '0.44']])),
 ('t-Test, Unpaired', 'Data=means; Mean 1=47.3; SD 1=5.20; Number in 1=10; Mean 2=42.6; SD 2=4.85; Number in 2=12', {'t': '2.176', 'Degrees of freedom': '20', 'Critical value': '2.086', 'P': '0.0417', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', miss='Data=means; Mean 1=47.3; SD 1=5.20; Number in 1=10', bad='Data=means; Mean 1=47.3; SD 1=5.20; Number in 1=1; Mean 2=42.6; SD 2=4.85; Number in 2=12')),
 ('t-Test, Unpaired', '', {'t': '0', 'Degrees of freedom': '4', 'Critical value': '2.776', 'P': '1.00', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', table=[['4.0', '3.0'], ['6.0', '7.0'], ['5.0', '5.0']])),      # equal means: t=0
 ('t-Test, Unpaired', '', {'t': '0.9211', 'Degrees of freedom': '50', 'Critical value': '2.009', 'P': '0.361', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', table=[['30.0', '29.6'], ['31.5', '39.5'], ['36.5', '36.0'], ['30.1', '31.5'], ['28.1', '27.6'], ['23.5', '23.7'], ['34.1', '32.6'], ['33.9', '25.7'], ['31.0', '32.8'], ['32.6', '31.7'], ['33.7', '37.9'], ['35.3', '22.4'], ['25.1', '40.1'], ['40.3', '35.5'], ['28.6', '39.0'], ['30.9', '34.1'], ['35.4', '33.3'], ['23.2', '29.6'], ['32.5', '28.8'], ['31.5', '30.3'], ['32.2', '30.4'], ['33.7', '31.2'], ['25.7', '35.6'], ['31.5', '33.7'], ['23.9', '30.8'], ['33.9', '34.4']])),      # 26 rows: 50 degrees of freedom
 ('t-Test, Unpaired', 'Critical value given=2.26', {'t': '4.710', 'Degrees of freedom': '9', 'Critical value': '2.26', 'P': '0.00110', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', table=[['23.1', '19.8'], ['25.4', '21.0'], ['22.7', '20.3'], ['26.0', '18.9'], ['24.2', '22.4'], ['', '20.7']])),
 ('t-Test, Unpaired', 'Data=means; Mean A=47.3; SD A=5.20; Number in A=10; Mean B=42.6; SD B=4.85; Number in B=12', {'t': '2.176', 'Degrees of freedom': '20', 'Critical value': '2.086', 'P': '0.0417', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', miss='Data=means; Mean A=47.3; SD A=5.20; Number in A=10', bad='Data=means; Mean A=47.3; SD A=5.20; Number in A=1; Mean B=42.6; SD B=4.85; Number in B=12')),
 ('t-Test, Unpaired', '', {'t': '0', 'Degrees of freedom': '4', 'Critical value': '2.776', 'P': '1.00', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', table=[['4.0', '3.0'], ['6.0', '7.0'], ['5.0', '5.0']])),      # equal means: t=0
 ('t-Test, Unpaired', '', {'t': '0.9211', 'Degrees of freedom': '50', 'Critical value': '2.009', 'P': '0.361', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', table=[['30.0', '29.6'], ['31.5', '39.5'], ['36.5', '36.0'], ['30.1', '31.5'], ['28.1', '27.6'], ['23.5', '23.7'], ['34.1', '32.6'], ['33.9', '25.7'], ['31.0', '32.8'], ['32.6', '31.7'], ['33.7', '37.9'], ['35.3', '22.4'], ['25.1', '40.1'], ['40.3', '35.5'], ['28.6', '39.0'], ['30.9', '34.1'], ['35.4', '33.3'], ['23.2', '29.6'], ['32.5', '28.8'], ['31.5', '30.3'], ['32.2', '30.4'], ['33.7', '31.2'], ['25.7', '35.6'], ['31.5', '33.7'], ['23.9', '30.8'], ['33.9', '34.4']])),      # 26 rows: 50 degrees of freedom
 ('t-Test, Unpaired', 'Critical value given=2.26', {'t': '4.710', 'Degrees of freedom': '9', 'Critical value': '2.26', 'P': '0.00110', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', table=[['23.1', '19.8'], ['25.4', '21.0'], ['22.7', '20.3'], ['26.0', '18.9'], ['24.2', '22.4'], ['', '20.7']])),
 # --- t-Test, Paired
 ('t-Test, Paired', 'Significance level=0.1', {'t': '2.928', 'Degrees of freedom': '5', 'Critical value': '2.015', 'P': '0.0327', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', miss=[['71', '78'], ['80', '']], bad=[['1', '2'], ['3', '4'], ['5', '6']], zero=[['71', '78']], table=[['71', '78'], ['80', '84'], ['66', '65'], ['75', '81'], ['90', '97'], ['84', '85']])),
 ('t-Test, Paired', 'Significance level=0.05', {'t': '3.070', 'Degrees of freedom': '4', 'Critical value': '2.776', 'P': '0.0373', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', table=[['12.1', '11.4'], ['10.8', '10.9'], ['13.5', '12.2'], ['11.9', '11.0'], ['12.6', '11.9']])),
 ('t-Test, Paired', 'Significance level=0.01', {'t': '4.606', 'Degrees of freedom': '7', 'Critical value': '3.499', 'P': '0.00247', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', table=[['3.2', '3.9'], ['4.1', '4.4'], ['2.8', '3.6'], ['3.7', '3.6'], ['3.9', '4.5'], ['4.4', '5.1'], ['3.0', '3.3'], ['3.5', '4.2']])),
 ('t-Test, Paired', 'Significance level=10 % (P=0.1)', {'t': '2.928', 'Degrees of freedom': '5', 'Critical value': '2.015', 'P': '0.0327', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', miss=[['71', '78'], ['80', '']], bad=[['1', '2'], ['3', '4'], ['5', '6']], zero=[['71', '78']], table=[['71', '78'], ['80', '84'], ['66', '65'], ['75', '81'], ['90', '97'], ['84', '85']])),
 ('t-Test, Paired', 'Significance level=5 % (P=0.05)', {'t': '3.070', 'Degrees of freedom': '4', 'Critical value': '2.776', 'P': '0.0373', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', table=[['12.1', '11.4'], ['10.8', '10.9'], ['13.5', '12.2'], ['11.9', '11.0'], ['12.6', '11.9']])),
 ('t-Test, Paired', 'Significance level=2 % (P=0.02)', {'t': '4.606', 'Degrees of freedom': '7', 'Critical value': '2.998', 'P': '0.00247', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', table=[['3.2', '3.9'], ['4.1', '4.4'], ['2.8', '3.6'], ['3.7', '3.6'], ['3.9', '4.5'], ['4.4', '5.1'], ['3.0', '3.3'], ['3.5', '4.2']])),
 ('t-Test, Paired', 'Significance level=1 % (P=0.01)', {'t': '4.824', 'Degrees of freedom': '6', 'Critical value': '3.707', 'P': '0.00293', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', table=[['140', '131'], ['152', '150'], ['138', '129'], ['147', '139'], ['160', '148'], ['155', '149'], ['149', '147']])),
 ('t-Test, Paired', '', {'t': '0', 'Degrees of freedom': '3', 'Critical value': '3.182', 'P': '1.00', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', table=[['10', '12'], ['12', '10'], ['11', '14'], ['14', '11']])),      # mean of the differences 0: t=0
 ('t-Test, Paired', '', {'t': '0.3387', 'Degrees of freedom': '25', 'Critical value': '2.060', 'P': '0.738', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', table=[['70', '61'], ['75', '93'], ['53', '56'], ['84', '58'], ['73', '89'], ['53', '84'], ['63', '54'], ['55', '79'], ['76', '56'], ['65', '57'], ['85', '79'], ['53', '88'], ['57', '66'], ['90', '92'], ['87', '55'], ['86', '89'], ['75', '55'], ['64', '54'], ['85', '60'], ['68', '78'], ['59', '86'], ['57', '88'], ['69', '87'], ['61', '58'], ['87', '88'], ['90', '64']])),      # 26 rows
 ('t-Test, Paired', 'Critical value given=2.57', {'t': '2.928', 'Degrees of freedom': '5', 'Critical value': '2.57', 'P': '0.0327', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', table=[['71', '78'], ['80', '84'], ['66', '65'], ['75', '81'], ['90', '97'], ['84', '85']])),
 ('t-Test, Paired', '', {'t': '0', 'Degrees of freedom': '3', 'Critical value': '3.182', 'P': '1.00', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', table=[['10', '12'], ['12', '10'], ['11', '14'], ['14', '11']])),      # mean of the differences 0: t=0
 ('t-Test, Paired', '', {'t': '0.3387', 'Degrees of freedom': '25', 'Critical value': '2.060', 'P': '0.738', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', table=[['70', '61'], ['75', '93'], ['53', '56'], ['84', '58'], ['73', '89'], ['53', '84'], ['63', '54'], ['55', '79'], ['76', '56'], ['65', '57'], ['85', '79'], ['53', '88'], ['57', '66'], ['90', '92'], ['87', '55'], ['86', '89'], ['75', '55'], ['64', '54'], ['85', '60'], ['68', '78'], ['59', '86'], ['57', '88'], ['69', '87'], ['61', '58'], ['87', '88'], ['90', '64']])),      # 26 rows
 ('t-Test, Paired', 'Critical value given=2.57', {'t': '2.928', 'Degrees of freedom': '5', 'Critical value': '2.57', 'P': '0.0327', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', table=[['71', '78'], ['80', '84'], ['66', '65'], ['75', '81'], ['90', '97'], ['84', '85']])),
 # --- Correlation, r
 ('Correlation, r', 'Significance level=0.1', {'r': '0.9604', 'Degrees of freedom': '3', 'Critical value': '0.8054', 'P': '0.00940', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', miss=[['1', '2'], ['2', '']], bad=[['1', '2'], ['1', '3'], ['1', '5'], ['1', '6'], ['1', '8']], table=[['1.0', '2.3'], ['2.0', '2.9'], ['3.0', '4.1'], ['4.0', '4.0'], ['5.0', '5.6']])),
 ('Correlation, r', 'Significance level=0.05', {'r': '-0.9312', 'Degrees of freedom': '4', 'Critical value': '0.8114', 'P': '0.00694', 'Correlation': 'negative', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', table=[['10', '55'], ['14', '49'], ['19', '50'], ['23', '41'], ['30', '38'], ['34', '39']])),
 ('Correlation, r', 'Significance level=0.01', {'r': '0.5573', 'Degrees of freedom': '6', 'Critical value': '0.8343', 'P': '0.151', 'Correlation': 'positive', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', table=[['2.1', '7'], ['3.3', '9'], ['4.0', '6'], ['5.2', '11'], ['6.1', '8'], ['7.7', '10'], ['8.0', '13'], ['9.4', '9']])),
 ('Correlation, r', '', {'r': '1.000', 'Degrees of freedom': '2', 'Critical value': '0.9500', 'P': 'less than 0.0001', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', table=[['1', '-1'], ['2', '1'], ['3', '3'], ['4', '5']])),      # a perfect line: r=1
 ('Correlation, r', '', {'r': '0', 'Degrees of freedom': '3', 'Critical value': '0.8783', 'P': '1.00', 'Correlation': 'none', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', table=[['1', '4'], ['2', '1'], ['3', '0'], ['4', '1'], ['5', '4']])),      # a parabola: r=0
 ('Correlation, r', 'Critical value given=0.950', {'r': '0.9604', 'Degrees of freedom': '3', 'Critical value': '0.95', 'P': '0.00940', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', table=[['1.0', '2.3'], ['2.0', '2.9'], ['3.0', '4.1'], ['4.0', '4.0'], ['5.0', '5.6']])),
 # --- Spearman's Rank
 ("Spearman's Rank", 'Significance level=0.1', {'rs': '0.9048', 'Number of pairs': '8', 'Critical value': '0.6429', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', miss=[['1', '2'], ['2', '3'], ['3', '']], bad=[['1', '2'], ['1', '3'], ['1', '5'], ['1', '6'], ['1', '8']], zero=[['1', '2'], ['2', '4'], ['3', '1']], table=[['12', '30'], ['15', '41'], ['9', '28'], ['20', '39'], ['17', '44'], ['11', '25'], ['24', '50'], ['14', '33']])),
 ("Spearman's Rank", 'Significance level=0.05', {'rs': '0.8394', 'Number of pairs': '10', 'Critical value': '0.6485', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', table=[['4.2', '31'], ['3.6', '27'], ['5.1', '40'], ['4.2', '35'], ['2.9', '27'], ['6.0', '38'], ['5.5', '44'], ['3.1', '22'], ['4.8', '27'], ['2.4', '25']])),
 ("Spearman's Rank", 'Significance level=0.01', {'rs': '-0.9000', 'Number of pairs': '9', 'Critical value': '0.8333', 'Correlation': 'negative', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', table=[['3', '40'], ['5', '38'], ['5', '36'], ['8', '30'], ['9', '30'], ['9', '27'], ['12', '25'], ['14', '29'], ['15', '20']])),
 ("Spearman's Rank", 'Significance level=10 % (P=0.1)', {'rs': '0.9048', 'Number of pairs': '8', 'Critical value': '0.6429', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', miss=[['1', '2'], ['2', '3'], ['3', '']], bad=[['1', '2'], ['1', '3'], ['1', '5'], ['1', '6'], ['1', '8']], zero=[['1', '2'], ['2', '4'], ['3', '1']], table=[['12', '30'], ['15', '41'], ['9', '28'], ['20', '39'], ['17', '44'], ['11', '25'], ['24', '50'], ['14', '33']])),
 ("Spearman's Rank", 'Significance level=5 % (P=0.05)', {'rs': '0.8394', 'Number of pairs': '10', 'Critical value': '0.6485', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', table=[['4.2', '31'], ['3.6', '27'], ['5.1', '40'], ['4.2', '35'], ['2.9', '27'], ['6.0', '38'], ['5.5', '44'], ['3.1', '22'], ['4.8', '27'], ['2.4', '25']])),
 ("Spearman's Rank", 'Significance level=2 % (P=0.02)', {'rs': '-0.9000', 'Number of pairs': '9', 'Critical value': '0.7833', 'Correlation': 'negative', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', table=[['3', '40'], ['5', '38'], ['5', '36'], ['8', '30'], ['9', '30'], ['9', '27'], ['12', '25'], ['14', '29'], ['15', '20']])),
 ("Spearman's Rank", 'Significance level=1 % (P=0.01)', {'rs': '0.8482', 'Number of pairs': '7', 'Critical value': '0.9286', 'Correlation': 'positive', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', table=[['310', '57'], ['285', '44'], ['340', '71'], ['355', '44'], ['240', '30'], ['215', '12'], ['220', '19']])),
 ("Spearman's Rank", 'Significance level=10', {'rs': '1.000', 'Number of pairs': '4', 'Critical value': '1.000', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', bad=[['1', '2'], ['2', '4'], ['3', '7']], table=[['1', '2'], ['2', '4'], ['3', '7'], ['4', '9']])),      # 4 pairs in the same order: 1, just enough at 10 %
 ("Spearman's Rank", '', {'rs': '-1.000', 'Number of pairs': '5', 'Critical value': '1.000', 'Correlation': 'negative', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board=['Edexcel', 'OCR'], table=[['1', '9'], ['2', '8'], ['3', '5'], ['4', '3'], ['5', '1']])),      # 5 pairs, exactly the other way: -1
 ("Spearman's Rank", '', {'rs': '0.8286', 'Number of pairs': '6', 'Critical value': '0.8857', 'Correlation': 'positive', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board=['Edexcel', 'OCR'], table=[['1', '2'], ['2', '1'], ['3', '4'], ['4', '3'], ['5', '6'], ['6', '5']])),      # 0.8286, under 0.8857
 ("Spearman's Rank", '', {'rs': '0.8857', 'Number of pairs': '6', 'Critical value': '0.8857', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board=['Edexcel', 'OCR'], table=[['1', '2'], ['2', '1'], ['3', '4'], ['4', '3'], ['5', '5'], ['6', '6']])),      # 0.8857, equal to it: significant
 ("Spearman's Rank", '', {'rs': '0.5000', 'Number of pairs': '7', 'Critical value': '0.7857', 'Correlation': 'positive', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board=['Edexcel', 'OCR'], table=[['1', '5'], ['2', '3'], ['3', '2'], ['4', '1'], ['5', '4'], ['6', '6'], ['7', '7']])),
 ("Spearman's Rank", '', {'rs': '-0.6475', 'Number of pairs': '26', 'Critical value': '0.3901', 'Correlation': 'negative', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board=['Edexcel', 'OCR'], table=[['8', '19'], ['18', '5'], ['12', '30'], ['20', '16'], ['21', '19'], ['3', '20'], ['1', '30'], ['27', '16'], ['9', '18'], ['8', '7'], ['23', '16'], ['18', '27'], ['18', '16'], ['13', '21'], ['28', '5'], ['8', '21'], ['5', '28'], ['30', '17'], ['13', '24'], ['1', '22'], ['25', '3'], ['6', '25'], ['19', '2'], ['10', '25'], ['1', '27'], ['28', '9']])),      # 26 rows, many ties
 ("Spearman's Rank", 'Critical value given=0.62', {'rs': '0.8394', 'Number of pairs': '10', 'Critical value': '0.62', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board=['Edexcel', 'OCR'], table=[['4.2', '31'], ['3.6', '27'], ['5.1', '40'], ['4.2', '35'], ['2.9', '27'], ['6.0', '38'], ['5.5', '44'], ['3.1', '22'], ['4.8', '27'], ['2.4', '25']])),
 ("Spearman's Rank", 'Critical value given=0.900', {'rs': '0.9048', 'Number of pairs': '8', 'Critical value': '0.9', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board=['Edexcel', 'OCR'], bad='Critical value given=5.99', table=[['12', '30'], ['15', '41'], ['9', '28'], ['20', '39'], ['17', '44'], ['11', '25'], ['24', '50'], ['14', '33']])),      # MENDED: a critical value over 1 is not refused
 # --- Critical Values
 ('Critical Values', 'Degrees of freedom=1; Significance level=0.1', {'Critical value': '2.706'},
  dict(board='Edexcel')),
 ('Critical Values', 'Degrees of freedom=3; Significance level=0.05', {'Critical value': '7.815'},
  dict(board='Edexcel')),
 ('Critical Values', 'Degrees of freedom=12; Significance level=0.01', {'Critical value': '26.22'},
  dict(board='Edexcel')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=1; Your value=-2.10; Significance level=0.1', {'Critical value': '6.314', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=7; Your value=-2.10; Significance level=0.05', {'Critical value': '2.365', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=18; Your value=-2.10; Significance level=0.01', {'Critical value': '2.878', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel')),
 ('Critical Values', 'Test=Spearman; Number of pairs=5; Significance level=0.1', {'Critical value': '0.9000'},
  dict(board='Edexcel')),
 ('Critical Values', 'Test=Spearman; Number of pairs=45; Significance level=0.05', {'Critical value': '0.2945'},
  dict(board='Edexcel')),
 ('Critical Values', 'Test=Spearman; Number of pairs=46; Significance level=0.01', {'Critical value': '0.3781'},
  dict(board='Edexcel')),
 ('Critical Values', 'Test=Spearman; Number of pairs=45; Your value=0.296', {'Critical value': '0.2945', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', bad='Test=Spearman; Number of pairs=61; Your value=0.296', miss='Test=Spearman')),      # between 0.2945 and the 0.2974 that OCR prints
 ('Critical Values', 'Test=Spearman; Number of pairs=44; Your value=-0.2977', {'Critical value': '0.2978', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', bad='Test=Spearman; Number of pairs=44; Your value=1.2')),
 ('Critical Values', 'Degrees of freedom=4; Your value=9.48', {'Critical value': '9.488', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', bad='Degrees of freedom=4; Your value=-1', miss='Your value=9.48', zero='Degrees of freedom=0')),
 ('Critical Values', 'Degrees of freedom=1; Significance level=10 % (P=0.1)', {'Critical value': '2.706'},
  dict(board='OCR')),
 ('Critical Values', 'Degrees of freedom=3; Significance level=5 % (P=0.05)', {'Critical value': '7.815'},
  dict(board='OCR')),
 ('Critical Values', 'Degrees of freedom=12; Significance level=2.5 % (P=0.025)', {'Critical value': '23.34'},
  dict(board='OCR')),
 ('Critical Values', 'Degrees of freedom=20; Significance level=1 % (P=0.01)', {'Critical value': '37.57'},
  dict(board='OCR')),
 ('Critical Values', 'Degrees of freedom=30; Significance level=0.5 % (P=0.005)', {'Critical value': '53.67'},
  dict(board='OCR')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=1; Your value=-2.10; Significance level=10 % (P=0.1)', {'Critical value': '6.314', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=7; Your value=-2.10; Significance level=5 % (P=0.05)', {'Critical value': '2.365', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=18; Your value=-2.10; Significance level=2 % (P=0.02)', {'Critical value': '2.552', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR')),
 ('Critical Values', 'Test=t-test; Degrees of freedom=20; Your value=-2.10; Significance level=1 % (P=0.01)', {'Critical value': '2.845', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR')),
 ('Critical Values', 'Test=Spearman; Number of pairs=5; Significance level=10 % (P=0.1)', {'Critical value': '0.9000'},
  dict(board='OCR')),
 ('Critical Values', 'Test=Spearman; Number of pairs=45; Significance level=5 % (P=0.05)', {'Critical value': '0.2945'},
  dict(board='OCR')),
 ('Critical Values', 'Test=Spearman; Number of pairs=46; Significance level=2 % (P=0.02)', {'Critical value': '0.3433'},
  dict(board='OCR')),
 ('Critical Values', 'Test=Spearman; Number of pairs=60; Significance level=1 % (P=0.01)', {'Critical value': '0.3314'},
  dict(board='OCR')),
 ('Critical Values', 'Test=Spearman; Number of pairs=45; Your value=0.296', {'Critical value': '0.2945', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', bad='Test=Spearman; Number of pairs=61; Your value=0.296', miss='Test=Spearman')),      # between 0.2945 and the 0.2974 that OCR prints
 ('Critical Values', 'Test=Spearman; Number of pairs=44; Your value=-0.2977', {'Critical value': '0.2978', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', bad='Test=Spearman; Number of pairs=44; Your value=1.2')),
 ('Critical Values', 'Degrees of freedom=4; Your value=9.48', {'Critical value': '9.488', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', bad='Degrees of freedom=4; Your value=-1', miss='Your value=9.48', zero='Degrees of freedom=0')),
 ('Critical Values', 'Test=Correlation; Number of pairs=12; Your value=-0.6', {'Critical value': '0.5760', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', bad='Test=Correlation; Number of pairs=2; Your value=-0.6')),
 # --- What P Means
 ('What P Means', 'P is=equal; this value=0.032; Compare with=0.05', {'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', bad='P is=equal; this value=5; Compare with=0.05', miss='')),
 ('What P Means', 'P is=equal; this value=0.032; Compare with=0.01', {'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', bad='P is=less; this value=0.05; Compare with=0.01')),
 ('What P Means', 'P is=less; this value=0.05; Compare with=0.05', {'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', bad='P is=more; this value=0.01; Compare with=0.05')),
 ('What P Means', 'P is=more; this value=0.05; Compare with=0.05', {'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel')),
 ('What P Means', 'P is=less; this value=0.001; Compare with=0.01', {'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel')),
 ('What P Means', 'P is=equal; this value=0.032; Compare with=5 % (P=0.05)', {'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', bad='P is=equal; this value=5; Compare with=5 % (P=0.05)', miss='')),
 ('What P Means', 'P is=equal; this value=0.032; Compare with=1 % (P=0.01)', {'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', bad='P is=less; this value=0.05; Compare with=1 % (P=0.01)')),
 ('What P Means', 'P is=less; this value=0.05; Compare with=5 % (P=0.05)', {'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR', bad='P is=more; this value=0.01; Compare with=5 % (P=0.05)')),
 ('What P Means', 'P is=more; this value=0.05; Compare with=5 % (P=0.05)', {'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR')),
 ('What P Means', 'P is=less; this value=0.001; Compare with=1 % (P=0.01)', {'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='OCR')),
 ('What P Means', 'P is=equal; this value=0.05; Compare with=0.05', {'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel')),      # MENDED: the course's guide, page 37: at 0.05 or more the null hypothesis is accepted
 # --- Osmosis: % Change
 ('Osmosis: % Change', '', {'% change at 0': '12 %', '% change at 0.2': '5.9 %', '% change at 0.4': '-3.1 %', '% change at 0.6': '-8.9 %', 'No change at': '0.33 mol dm-3'},
  dict(board=['Edexcel', 'OCR'], table=[['0', '5.0', '5.6'], ['0.2', '5.1', '5.4'], ['0.4', '4.9', '4.75'], ['0.6', '5.05', '4.6']])),
 ('Osmosis: % Change', '', {'% change at 0': '12 %', '% change at 0.3': '0 %', '% change at 0.6': '-12 %', 'No change at': '0.30 mol dm-3'},
  dict(board=['Edexcel', 'OCR'], table=[['0', '50', '56'], ['0.3', '50', '50'], ['0.6', '50', '44']])),      # one of the points is 0
 ('Osmosis: % Change', 'Concentrations in=%', {'% change at 0': '-12 %', '% change at 0.3': '1.0 %', '% change at 0.6': '12 %', 'No change at': '0.28 %'},
  dict(board=['Edexcel', 'OCR'], table=[['0', '50', '44'], ['0.3', '50', '50.5'], ['0.6', '50', '56']])),      # from less to more
 ('Osmosis: % Change', '', {'% change at 0': '12 %', '% change at 0.3': '6.0 %', '% change at 0.6': '2.0 %'},
  dict(board=['Edexcel', 'OCR'], bad=[['0', '50', '56'], ['0.3', '0', '50']], table=[['0', '50', '56'], ['0.3', '50', '53'], ['0.6', '50', '51']])),      # never 0: no such point
 ('Osmosis: % Change', '', {'% change at 0': '12 %', '% change at 0.3': '-4.0 %', '% change at 0.4': '4.0 %', '% change at 0.6': '-12 %'},
  dict(board=['Edexcel', 'OCR'], table=[['0', '50', '56'], ['0.3', '50', '48'], ['0.4', '50', '52'], ['0.6', '50', '44']])),      # 0 three times: no single point
 # --- Do SD Bars Overlap?
 ('Do SD Bars Overlap?', 'The question gives=1 SD, bars of 2 SD; Mean of A=20; SD or 2 SD of A=1.5; Mean of B=26; SD or 2 SD of B=1.6', {'The bars': 'overlap', 'A': '17 to 23', 'B': '22.8 to 29.2'},
  dict(board='Edexcel')),      # 17 to 23, 22.8 to 29.2
 ('Do SD Bars Overlap?', 'The question gives=2 SD; Mean of A=20; SD or 2 SD of A=1.5; Mean of B=26; SD or 2 SD of B=1.6', {'The bars': 'do not overlap', 'A': '18.5 to 21.5', 'B': '24.4 to 27.6'},
  dict(board='Edexcel')),
 ('Do SD Bars Overlap?', 'The question gives=1 SD, bars of 2 SD; Mean of A=20; SD or 2 SD of A=1; Mean of B=24; SD or 2 SD of B=1', {'The bars': 'overlap', 'A': '18 to 22', 'B': '22 to 26'},
  dict(board='Edexcel')),      # they touch
 ('Do SD Bars Overlap?', 'The question gives=2 SD; Mean of A=26; SD or 2 SD of A=1; Mean of B=21; SD or 2 SD of B=1', {'The bars': 'do not overlap', 'A': '25 to 27', 'B': '20 to 22'},
  dict(board='Edexcel')),      # B under A
 ('Do SD Bars Overlap?', 'The question gives=1 SD, bars of 1; Mean of A=-2; SD or 2 SD of A=0.5; Mean of B=1; SD or 2 SD of B=2.5', {'The bars': 'overlap', 'A': '-2.5 to -1.5', 'B': '-1.5 to 3.5'},
  dict(board='Edexcel', bad='The question gives=1 SD, bars of 1; Mean of A=-2; SD or 2 SD of A=-1; Mean of B=1; SD or 2 SD of B=2.5')),
 ('Do SD Bars Overlap?', 'The question gives=1 SD, bars of 2 SD; Mean of A=20; SD, 2 SD or SE of A=1.5; Mean of B=26; SD, 2 SD or SE of B=1.6', {'The bars': 'overlap', 'A': '17 to 23', 'B': '22.8 to 29.2'},
  dict(board='OCR')),      # 17 to 23, 22.8 to 29.2
 ('Do SD Bars Overlap?', 'The question gives=2 SD; Mean of A=20; SD, 2 SD or SE of A=1.5; Mean of B=26; SD, 2 SD or SE of B=1.6', {'The bars': 'do not overlap', 'A': '18.5 to 21.5', 'B': '24.4 to 27.6'},
  dict(board='OCR')),
 ('Do SD Bars Overlap?', 'The question gives=1 SD, bars of 2 SD; Mean of A=20; SD, 2 SD or SE of A=1; Mean of B=24; SD, 2 SD or SE of B=1', {'The bars': 'overlap', 'A': '18 to 22', 'B': '22 to 26'},
  dict(board='OCR')),      # they touch
 ('Do SD Bars Overlap?', 'The question gives=2 SD; Mean of A=26; SD, 2 SD or SE of A=1; Mean of B=21; SD, 2 SD or SE of B=1', {'The bars': 'do not overlap', 'A': '25 to 27', 'B': '20 to 22'},
  dict(board='OCR')),      # B under A
 ('Do SD Bars Overlap?', 'The question gives=1 SD or SE; Mean of A=-2; SD, 2 SD or SE of A=0.5; Mean of B=1; SD, 2 SD or SE of B=2.5', {'The bars': 'overlap', 'A': '-2.5 to -1.5', 'B': '-1.5 to 3.5'},
  dict(board='OCR', bad='The question gives=1 SD or SE; Mean of A=-2; SD, 2 SD or SE of A=-1; Mean of B=1; SD, 2 SD or SE of B=2.5')),
 # --- Which Test?
 ('Which Test?', 'The data are=numbers in cat; Categories or n=4', {'Statistical test': 'Chi-squared', 'Degrees of freedom': '3'},
  dict(board=['Edexcel', 'OCR'], bad='The data are=numbers in cat; Categories or n=1')),
 ('Which Test?', 'The data are=2 measured; Number of pairs=9', {'Statistical test': 'Correlation coefficient (rs)'},
  dict(board=['Edexcel', 'OCR'])),
 ('Which Test?', 'The data are=measurements; The groups are=different; Values in all=17', {'Statistical test': "Student's t-test (unpaired)", 'Degrees of freedom': '15'},
  dict(board=['Edexcel', 'OCR'], bad='The data are=measurements; The groups are=different; Values in all=2')),
 ('Which Test?', 'The data are=measurements; The groups are=the same; Number of pairs=8', {'Statistical test': "Student's t-test (paired)", 'Degrees of freedom': '7'},
  dict(board=['Edexcel', 'OCR'])),      # 8 pairs
 ('Which Test?', 'The data are=numbers in cat', {'Statistical test': 'Chi-squared'},
  dict(board=['Edexcel', 'OCR'])),
 # --- Mark and Recapture
 ('Mark and Recapture', 'Marked, first=60; Caught, second=45; Population size=300', {'Marked in the second': '9.00'},
  dict(board='OCR', bad='Marked, first=60; Caught, second=45; Population size=20')),
 ('Mark and Recapture', 'Caught, second=50; Marked in the second=8; Population size=250', {'Marked, first sample': '40.0'},
  dict(board='OCR', zero='Marked in the second')),
 ('Mark and Recapture', 'Marked, first=33; Caught, second=41; Marked in the second=7', {'Population size': '193'},
  dict(board='OCR', bad='Marked, first=33; Caught, second=41; Marked in the second=42')),      # 193.3: 193 animals
 # --- Minute Ventilation
 ('Minute Ventilation', 'Breathing rate=12.5; Tidal volume=0.480', {'Time of one breath': '4.80 s', 'Minute ventilation': '6.00 dm3 min-1'},
  dict(board='Edexcel', bad='Breathing rate=12.5; Tidal volume=-0.480')),
 ('Minute Ventilation', 'Tidal volume=600 cm3; Minute ventilation=9.00', {'Breathing rate': '15.0 min-1', 'Time of one breath': '4.00 s'},
  dict(board='Edexcel')),
 ('Minute Ventilation', 'Time of one breath=5.00; Minute ventilation=6.60; Tidal volume=? cm3', {'Breathing rate': '12.0 min-1', 'Tidal volume': '550 cm3'},
  dict(board='Edexcel')),
 # --- Ventilation Rate
 ('Ventilation Rate', 'Breathing rate=12.5; Tidal volume=0.480', {'Time of one breath': '4.80 s', 'Ventilation rate': '6.00 dm3 min-1'},
  dict(board='OCR', bad='Breathing rate=12.5; Tidal volume=-0.480')),
 ('Ventilation Rate', 'Time of one breath=5.00; Ventilation rate=6.60; Tidal volume=? cm3', {'Breathing rate': '12.0 min-1', 'Tidal volume': '550 cm3'},
  dict(board='OCR')),
 ('Ventilation Rate', 'Time of one breath=2.40; Tidal volume=1.35', {'Breathing rate': '25.0 min-1', 'Ventilation rate': '33.8 dm3 min-1'},
  dict(board='OCR', zero='Time of one breath')),      # MENDED (small): shows 33.75, four figures from three
 # --- Counting Cells
 ('Counting Cells', 'Cells or colonies=50; Volume counted=0.10; Dilution factor=1000', {'Cells in original': '500000 per cm3'},
  dict(board=['Edexcel', 'OCR'], bad='Cells or colonies=50; Volume counted=0.10; Dilution factor=0.001')),      # MENDED: 0.001 (the dilution, not its factor) gives 0.50 per cm3, fewer than on the plate; it must be refused or doubted
 # --- Linked Genes
 ('Linked Genes', 'Parent 1=AB and ab; Parent 2=ab and ab; Recombinants counted=20; All the offspring=160', {'Phenotype A-B-': '43.8 %', 'Phenotype A-bb': '6.25 %', 'Phenotype aaB-': '6.25 %', 'Phenotype aabb': '43.8 %', 'Recombinants, %': '12.5 %'},
  dict(board=['Edexcel', 'OCR'], bad='Parent 1=AB and ab; Parent 2=ab and ab; Recombinants counted=100; All the offspring=160')),      # more than half: refused
 # --- Correlation, r
 ('Correlation, r', 'Critical value given=0.878', {'r': '0.9604', 'Degrees of freedom': '3', 'Critical value': '0.878', 'P': '0.00940', 'Correlation': 'positive', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel', bad='Critical value given=5.99', table=[['1.0', '2.3'], ['2.0', '2.9'], ['3.0', '4.1'], ['4.0', '4.0'], ['5.0', '5.6']])),      # MENDED: a critical r over 1 is not refused
 # --- t-Test, Unpaired
 ('t-Test, Unpaired', '', {'t': '0', 'Degrees of freedom': '6', 'Critical value': '2.447', 'P': '1.00', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board=['Edexcel', 'OCR'], lacks=['Size of the effect'], work=['/{0.91287}=0'], table=[['4.0', '3.0'], ['6.0', '7.0'], ['5.0', '5.0'], ['5.0', '5.0']])),      # MENDED: equal means: the working divides by ?, not by the square root of 0.6667/4+2.6667/4
 # --- Chi-Squared Test
 ('Chi-Squared Test', 'Second column=none; Critical value given=3.841', {'Chi-squared': '4.000', 'Degrees of freedom': '1', 'Critical value': '3.841', 'P': '0.0455', 'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board=['Edexcel', 'OCR'], table=[['60'], ['40']])),
 ('Chi-Squared Test', 'Second column=none; Critical value given=6.63', {'Critical value': '6.63', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', work=['Check your critical value: 3.841 at 0.05'], table=[['60'], ['40']])),      # MENDED: 6.63 is the value of another level: it said P>0.05 beside its own P=0.0455, with no doubt
 ('Chi-Squared Test', 'Second column=none; Critical value given=6.63', {'Critical value': '6.63', 'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='OCR', work=['Check your critical value: 3.841 at 5 %'], table=[['60'], ['40']])),
 ('t-Test, Unpaired', 'Data=means and SDs; Mean A=10; SD A=2; Number in A=8; Mean B=12.5; SD B=2; Number in B=8; Critical value given=2.98', {'t': '2.500', 'Critical value': '2.98', 'Result': 'not significant'},
  dict(board='OCR', work=['Check your critical value: 2.145 at 5 %'])),      # 2.5/sqrt(4/8+4/8); 14 degrees of freedom: 2.145, 2.977 at 1 %
 ('t-Test, Paired', 'Critical value given=4.60', {'t': '3.207', 'Critical value': '4.6', 'Result': 'not significant'},
  dict(board=['Edexcel', 'OCR'], work=['Check your critical value: 2.776'], table=[['4', '5'], ['7', '9'], ['6', '7'], ['5', '7'], ['8', '8']])),      # d=1, 2, 1, 2, 0: mean 1.2, SD 0.8367; 4 degrees of freedom: 2.776, 4.604 at 0.01
 ('Correlation, r', 'Critical value given=0.959', {'Critical value': '0.959', 'Result': 'not significant'},
  dict(board='Edexcel', work=['Check your critical value: 0.8783 at 0.05'], table=[['1', '2'], ['2', '4'], ['3', '5'], ['4', '5'], ['5', '8']])),
 # --- Linked Genes
 ('Linked Genes', 'Parent 1=Ab and aB; Parent 2=ab and ab; Recombinants counted=38; All the offspring=250', {'Phenotype A-B-': '7.60 %', 'Phenotype A-bb': '42.4 %', 'Phenotype aaB-': '42.4 %', 'Phenotype aabb': '7.60 %', 'Recombinants, %': '15.2 %'},
  dict(board=['Edexcel', 'OCR'])),
 ('Linked Genes', 'Parent 1=AB and ab; Parent 2=AB and ab; Recombinants counted=38; All the offspring=250', {'Recombinants, %': '15.2 %'},
  dict(board=['Edexcel', 'OCR'], work=['needs a test cross'])),      # MENDED: counted among the offspring of two AaBb parents, recombinants/all is not the crossing over; it says so now
 ('Linked Genes', 'Recombinants counted=30; All the offspring=200', {'Recombinants, %': '15 %', 'Phenotype A-B-': '42.5 %', 'Phenotype A-bb': '7.50 %', 'Phenotype aaB-': '7.50 %', 'Phenotype aabb': '42.5 %'},
  dict(board=['Edexcel', 'OCR'])),
 # --- Water Potential
 ('Water Potential', 'Water potential=-420; Pressure potential=260', {'Solute potential psis': '-680 kPa'},
  dict(board='OCR')),
 ('Water Potential', 'Water potential=0; Solute potential=-0.850 MPa; Pressure potential=? MPa', {'Pressure potential psip': '0.850 MPa'},
  dict(board='OCR')),
 ('Water Potential', 'Solute potential=-640; Pressure potential=0', {'Water potential psi': '-640 kPa'},
  dict(board='OCR')),      # plasmolysed
 # --- Respiratory Quotient
 ('Respiratory Quotient', 'CO2 produced=0.480; RQ=0.800', {'O2 consumed': '0.600'},
  dict(board=['Edexcel', 'OCR'])),
 ('Respiratory Quotient', 'CO2 produced=36.0; O2 consumed=30.0', {'RQ': '1.20'},
  dict(board=['Edexcel', 'OCR'])),      # over 1: some without oxygen
 ('Respiratory Quotient', 'CO2 produced=102; O2 consumed=145', {'RQ': '0.703'},
  dict(board=['Edexcel', 'OCR'])),      # tripalmitin
 # --- Population Growth
 ('Population Growth', 'Number at the start=40; Number at the end=10240', {'Number of divisions': '8.00'},
  dict(board=['Edexcel', 'OCR'])),      # 8 divisions
 ('Population Growth', 'Number at the start=500; Time for 1 division=20; Number of divisions=9; Time=? min', {'Time': '180 min', 'Number at the end': '256000'},
  dict(board=['Edexcel', 'OCR'])),
 ('Population Growth', 'Number of divisions=6; Time=3; Number at the end=19200', {'Time for 1 division': '30.0 min', 'Number at the start': '300'},
  dict(board=['Edexcel', 'OCR'])),      # 300 at first, 30 min each
 # --- Percentage
 ('Percentage', 'Part=9; Whole=72; Percentage=? (0 to 1)', {'Percentage': '0.125 (0 to 1)'},
  dict(board='OCR')),
 # --- Magnification
 ('Magnification', 'Size of image=4.50 cm; Size of real object=0.300 mm', {'Magnification': '150'},
  dict(board=['Edexcel', 'OCR'])),
 ('Magnification', 'Size of image=30.0; Magnification=40000; Size of real object=? nm', {'Size of real object': '750 nm'},
  dict(board=['Edexcel', 'OCR'])),
 # --- after the check: what F1 to F11 of it changed
 ('What P Means', 'P is=equal; this value=0.05; Compare with=0.05; It is about a=correlation', {'Result': 'not significant', 'Null hypothesis': 'accept'},
  dict(board='Edexcel', work=['which is equal to 0.05', 'not less than a 0.05 probability'], lacks=['more than', 'greater than'])),
 ('What P Means', 'P is=less; this value=0.05; Compare with=0.05', {'Result': 'significant', 'Null hypothesis': 'reject'},
  dict(board='Edexcel')),      # P<0.05 itself
 ('Do SD Bars Overlap?', 'The question gives=1 SD or SE; Mean of A=31.0; SD, 2 SD or SE of A=1.2; Mean of B=33.6; SD, 2 SD or SE of B=1.3', {'The bars': 'do not overlap', 'A': '29.8 to 32.2', 'B': '32.3 to 34.9'},
  dict(board='OCR', work=['but are only 1 SE', 'could still be due to chance'], lacks=['likely to be significant'])),      # 2.6/sqrt(1.2^2+1.3^2)=1.47: P is about 0.15
 ('Do SD Bars Overlap?', 'The question gives=2 SD; Mean of A=31.0; SD, 2 SD or SE of A=1.2; Mean of B=33.6; SD, 2 SD or SE of B=1.3', {'The bars': 'do not overlap'},
  dict(board='OCR', work=['likely to be significant'], lacks=['1 SE'])),
 ('t-Test, Unpaired', 'Data=means and SDs; Mean 1=14.0; SD 1=3; Number in 1=9; Mean 2=15.0; SD 2=3; Number in 2=9', {'t': '0.7071', 'Result': 'not significant'},
  dict(board='Edexcel', lacks=['Size of the effect'])),      # 1/sqrt(2)
 ('t-Test, Unpaired', 'Data=means and SDs; Mean 1=14.0; SD 1=3; Number in 1=9; Mean 2=19.0; SD 2=3; Number in 2=9', {'t': '3.536', 'Result': 'significant'},
  dict(board='Edexcel', work=['the mean of group 2 is 5 greater'])),
 ('t-Test, Paired', '', {'t': '0.7746', 'Result': 'not significant'},
  dict(board='Edexcel', lacks=['Size of the effect'], table=[['4', '6'], ['7', '6'], ['5', '6'], ['8', '8']])),      # d=2, -1, 1, 0: mean 0.5, SD 1.291: t=0.7746
 ('Which Test?', 'The data are=measurements; The groups are=the same; Number of pairs=11', {'Statistical test': "Student's t-test (paired)", 'Degrees of freedom': '10'},
  dict(board=['Edexcel', 'OCR'])),
]
