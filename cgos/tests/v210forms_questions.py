"""Questions as a student has them, for v210formalltest.py: (words typed on HOME, [(row, value)], {answer's name: what it is}, settings).
A row and an answer are named by how they start ("First term=": the whole name), >x is a choice, !x keys. What an answer is is worked out here, from the
formula in the specification, never copied from the calculator; a text is looked for in the answers. The numbers are those of papers (AQA and Edexcel,
June 2025 and before) or made up; no paper's text."""
from math import *
C = lambda n, r: factorial(n) // factorial(r) // factorial(n - r)
B = lambda n, p, ks: sum(C(n, k) * p ** k * (1 - p) ** (n - k) for k in ks)
Phi = lambda z: (1 + erf(z / sqrt(2))) / 2
rad = radians
g = 9.8
GCSE = dict(SIM_SUBJ='gcse', SIM_BOARD=2)
EDX = dict(SIM_BOARD=1)
x_ = lambda x: exp(x / 2) / (x - 3)
F1, F2 = (17, 0), (26 * cos(rad(140)), 26 * sin(rad(140)))       # bearings 090 and 310
q1 = (5 + sqrt(13)) / 2, (5 - sqrt(13)) / 2
NR = lambda x: x - (2 * x ** 3 - 4 * x - 3) / (6 * x * x - 4)
QUESTIONS = [
    # A-level: pure
    ('log equation', [('Equation', '5^(x-1)=20')], {'x': 1 + log(20) / log(5)}, {}),
    ('sum of an arithmetic series', [('First term=', '3'), ('Common', '-0.5'), ('Which term', '250')], {'Value of that': 3 - 249 / 2, 'Sum of the first n': 125 * (6 - 249 / 2)}, {}),
    ('sum to infinity', [('First', '300'), ('Common', '0.2')], {'Sum to inf': 300 / .8}, {}),
    ('geometric series', [('First term', '5'), ('Common ratio', '0.8')], {'Sum to inf': 25}, {}),
    ('implicit differentiation', [('Curve', 'xsqy+4y^3=8x')], {'': '2\x86(2), \x86(2)'}, {}),
    ('parametric tangent', [('x', '4(4t+1)sq'), ('y', 'e^(-4t)'), ('Value of t', '0')], {'Gradient': -4 / 32, 'Point': '(4, 1)'}, {}),
    ('newton raphson', [('Function', '2x^3-4x-3'), ('First value=', '2')], {'x\xe74': NR(NR(NR(NR(2))))}, {}),
    ('use the substitution', [('Function', 'e^(2x)/(e^x+1)'), ('Substitution', 'e^x+1')], {'': 'e^(\x90)-ln(e^(\x90)+1)'}, {}),
    ('trapezium rule strips', [('Function', 'e^(x/2)/(x-3)'), ('From', '4'), ('To', '8'), ('Strips', '5')], {'Estimate': .4 * (x_(4) + x_(8) + 2 * sum(x_(4 + .8 * k) for k in (1, 2, 3, 4)))}, {}),
    ('stationary point find p q', [('Curve', 'x^3+px^2+qx+12'), ('Point it', '-5,37'), ('Flat', '-5')], {'p': 9, 'q': 15, 'min': '(\x871, 5)'}, {}),
    ('binomial expansion terms', [('Bracket', '(2-3x)^5')], {'': '32-240\x90+720\x90'}, {}),
    ('partial fractions', [('Fraction', 'x/(2xsq+3x+1)'), ('Then', '>Integrate'), ('Integral from', '0'), ('Integral to', '4')], {'Integral': log(5) - log(9) / 2}, {}),
    ('r sin', [('Expression', '2sin(x)+5cos(x)')], {'': '\x86(29)sin(\x90+68.198'}, {}),
    ('rate of change of volume', [('Formula', '8x^3'), ('Rate given', '>dy/dt'), ('Its value', '-7'), ('At x', '4')], {'dx/dt': -7 / 384}, {}),
    ('trig equation', [('Equation', '2sin(x)sq+cos(x)=1')], {'x': '120\x9c, 240\x9c'}, {}),
    ('arc length', [('Radius', '6'), ('Angle', '1.2')], {'Arc': 7.2, 'Sector': 21.6, 'Segment': 18 * (1.2 - sin(1.2)), 'Chord': 12 * sin(.6), 'Perimeter': 19.2}, {}),
    # A-level: mechanics
    ('coefficient of friction', [('Friction', '40'), ('Normal', '125')], {'Coeff. of fr': .32}, {}),
    ('constant acceleration', [('Displacement', '225'), ('End', '30'), ('Acceleration', '2')], {'Start vel': 0, 'Time': 15}, {}),
    ('resultant force bearing', [('Given as', '>bearing'), ('Force 1, size', '17'), ('Force 1, bear', '90'), ('Force 2, size', '26'), ('Force 2, bear', '310')],
        {'Its size': hypot(F1[0] + F2[0], F2[1]), 'Bearing of the res': 450 - degrees(atan2(F2[1], F1[0] + F2[0]))}, {}),
    ('sledge up a slope', [('Slope', '20'), ('Mass', '10'), ('Friction', '15'), ('Acceleration', '0'), ('Angle of the pull', '30')], {'Pull': (98 * sin(rad(20)) + 15) / cos(rad(30))}, {}),
    ('sledge up a slope', [('Slope', '20'), ('Mass', '10'), ('Coeff', '0.2'), ('Pull', '54'), ('Angle of the pull', '30')],
        {'Acceleration': (54 * cos(rad(30)) - 98 * sin(rad(20)) - .2 * (98 * cos(rad(20)) - 27)) / 10, 'Friction': .2 * (98 * cos(rad(20)) - 27)}, {}),
    ('moments', [('Given as', '>eight'), ('Length', '2.5'), ('Beam', '400'), ('Support 1', '0'), ('Support 2', '0.6'), ('Load 1, its', '294'), ('Load 1, from', '2.3')], {'': (400 * (1.9 - 1.25) + 294 * (1.9 - 2.3)) / 1.9}, {}),
    ('variable acceleration', [('The question gives', '>v ('), ('Formula', '6tsq-4t'), ('Find it', '2'), ('Place', '0')], {'Displacement': 8, 'Velocity': 16, 'Acceleration': 20}, {}),
    ('projectile', [('Launch speed', '20'), ('Launch angle', '30')], {'Time': 20 / g, 'Horiz': 400 * sin(rad(60)) / g, 'Greatest': 100 / 2 / g}, {}),
    # A-level: statistics
    ('probability fewer than', [('Number of', '25'), ('Prob', '0.2'), ('Fewer', '6'), ('At least', '9')], {'P(X<6)': B(25, .2, range(6)), 'P(X\x12': B(25, .2, range(9, 26)), 'Mean': 5, 'Variance': 4}, {}),
    ('interquartile range normal', [('Mean', '5.7'), ('Standard', '1.2'), ('Its prob', '0.75')], {'Value': 5.7 + 1.2 * .67448975}, {}),
    ('test if the mean has reduced', [('Mean before', '5.7'), ('Standard', '1.2'), ('Significance', '5'), ('Sample size', '160'), ('Sample mean', '5.6')], {'P(': Phi(-.1 / 1.2 * sqrt(160)), '': 'Do not reject'}, {}),
    ('normal distribution', [('Mean', '0.41'), ('Standard', '0.07'), ('From', '0.3'), ('To', '0.5')], {'P(0.3<X<0.5)': Phi(.09 / .07) - Phi(-.11 / .07)}, {}),
    ('critical region binomial', [('Number in', '25'), ('Prop', '0.2'), ('Alternative', '>>'), ('Significance', '5')], {'Actual': B(25, .2, range(9, 26)), 'Critical': '9'}, {}),
    ('critical region binomial', [('Number in', '20'), ('Prop', '0.4'), ('Significance', '10')], {'Actual': B(20, .4, range(5)), 'Critical': '4'}, EDX),
    # Further Maths
    ('roots of polynomial', [('Equation', 'x^3-4xsq+2x+7=0')], {'Sum of roots': 4, 'Sum of pairs': 2, 'Product': -7}, {}),
    ('roots of polynomial', [('Equation', 'x^3-4xsq+2x+7=0'), ('Sum to find', '1/(a)+1/(b)+1/(c)')], {'': -2 / 7}, {}),
    ('roots of polynomial', [('Equation', 'x^3-4xsq+2x+7=0'), ('A root of new', '2a-1')], {'': 'w\xe5\xc3-5w\xe5\xc2-5w+57'}, {}),
    ('matrix transformation', [('Angle', '90')], {'': '[[0,\x871][1,0]]'}, {}),
    ('mean value of a function', [('What to find', '>Mean'), ('Function', 'xsq'), ('From', '0'), ('To', '3')], {'Mean value': 3}, {}),
    ('volume of revolution', [('What to find', '>about x-axis'), ('Function', 'xsq'), ('From', '0'), ('To', '2')], {'Volume': 32 * pi / 5}, {}),
    ('second order differential equation', [('Times the second', '1'), ('Times the first', '3'), ('Times y', '2'), ('Right side', '0'), ('Start: x', '0'), ('Start: y', '1'), ('Start: dy', '0')], {'Particular': '(2)\xb9(e^(x))-(1)\xb9(e^(2x))'}, {}),
    ('induction divisible', [('Expression', '8^n-1'), ('Divisible', '7')], {'': 'Proved'}, {}),
    ('maclaurin series', [('Function', 'e^(2x)'), ('Highest', '3')], {'': '1+2\x90+2\x90\xe5\xc2+(4\x90\xe5\xc3)\xb9(3)'}, {}),
    ('impulse', [('Mass', '2'), ('Velocity before', '3'), ('Velocity after', '-5')], {'Impulse': -16, 'Change in': 16}, {}),
    ('collision', [('Mass of A', '2'), ('Mass of B', '3'), ('A before', '5'), ('B before', '-1'), ('Coeff', '0.5')], {'A after': .4, 'B after': 2.6, 'Impulse': 10.8, 'Energy': 25 + 1.5 - .16 - 10.14}, {}),
    ('poisson', [('Mean', '4'), ('Exactly', '3')], {'P(X=3)': exp(-4) * 64 / 6}, {}),
    ('poisson', [('Mean', '4'), ('At least', '6')], {'P(X': 1 - exp(-4) * sum(4 ** k / factorial(k) for k in range(6))}, {}),
    ('contingency table chi squared', [('Table row 1', '20,30'), ('Table row 2', '35,15'), ('Significance', '5')], {'X': 2 * 7.5 ** 2 / 27.5 + 2 * 7.5 ** 2 / 22.5, '': 'Reject H0'}, {}),
    ('polar area', [('Equation of', '2+cos(theta)')], {'Area': 4.5 * pi}, {}),
    ('simple harmonic motion', [('Amplitude', '0.5'), ('Period', '2')], {'Angular': pi, 'Greatest sp': pi / 2, 'Greatest ac': pi * pi / 2}, {}),
    # Chemistry, Physics, Biology
    ('moles', [('Mass', '4'), ('Mr', 'NaOH')], {'Moles': .1}, {}),
    ('moles', [('Concentration', '0.1'), ('Volume of', '25')], {'Moles': .0025}, {}),
    ('ph of a weak acid', [("Acid's constant", '!1 DOT 7 EXP10 MINUS 5'), ('Concentration [', '0.1')], {'Acidity': -log10(sqrt(1.7e-6))}, {}),
    ('photoelectric', [('Wavelength', '400'), ('Work function', '2.2')], {'Maximum KE': 6.63e-34 * 3e8 / 400e-9 - 2.2 * 1.6e-19}, {}),
    ('resistivity', [('Diameter', '0.4'), ('Length', '2'), ('Resistance', '4')], {'Resistivity': 4 * pi * .0002 ** 2 / 2}, {}),
    ('magnification', [('Size of image', '30'), ('Actual size', '60')], {'Magn': 500}, {}),
    ('hardy weinberg', [('Recessive', '4')], {'Aa': 32, 'AA': 64}, {}),
    ('cell potential', [('E of right', '0.34'), ('E of left', '-0.76')], {'EMF': 1.1}, {}),
    ('water potential', [('Solute', '-700'), ('Pressure', '300')], {'Water': -400}, {}),
    ('diffraction grating', [('Lines', '300'), ('Wavelength', '590'), ('Order', '2')], {'Angle from': degrees(asin(2 * 590e-9 * 300e3))}, {}),
    # GCSE
    ('percentage increase', [('Original', '80'), ('Percentage', '15')], {'New': 92}, GCSE),
    ('reverse percentage', [('Percentage', '20'), ('New amount', '96')], {'Original': 80}, GCSE),
    ('percentage change', [('Original', '40'), ('New amount', '52')], {'Percentage': 30}, GCSE),
    ('simultaneous equations', [('Equation 1', '2x+3y=12'), ('Equation 2', 'x-y=1')], {'x': 3, 'y': 2}, GCSE),
    ('density', [('Mass', '540'), ('Volume', '200')], {'Density': 2.7}, GCSE),
    ('nth term', [('First terms', '5,8,11,14')], {'nth': '3n+2'}, GCSE),
    ('nth term', [('First terms', '3,8,15,24')], {'nth': 'n\xe5\xc2+2n'}, GCSE),
    ('cone volume', [('Radius', '3'), ('Vertical', '4')], {'Volume': 12 * pi, 'Slant': 5}, GCSE),
    ('pythagoras', [('Opposite', '5'), ('Adjacent', '12')], {'Hyp': 13}, GCSE),
    ('trigonometry angle', [('Hypotenuse', '10'), ('Opposite', '5')], {'Angle': 30}, GCSE),
    ('direct proportion', [('A value of x', '4'), ('y for that x', '20'), ('New x', '7')], {'New y': 35}, GCSE),
    ('share in a ratio', [('Ratio: 1st', '3'), ('2nd part', '5'), ('That amount', '240')], {'1st': 90, '2nd': 150}, GCSE),
    ('speed distance time', [('Distance', '150'), ('Time', '2.5')], {'Speed': 60}, GCSE),
    ('standard form', [('Number or', '0.00045')], {'Standard': '4.5'}, GCSE),
    ('quadratic formula', [('Equation', 'xsq-5x+3=0')], {'x, 1st': q1[0], 'x, 2nd': q1[1]}, GCSE),
]
