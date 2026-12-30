#!/usr/bin/env python3
"""imp2test: the forms two lines of work changed at once (AQA's papers, Edexcel's pull requests): REPORT-imp2.md.
    tests/imp2test.py [-v] [--print]
A row that lands on another row's number gives a wrong answer without a word, so every form both changed is asked with each
board, and between its questions every row it has is filled in (a row no question fills fails: a new row needs a question).
The answers are worked out here, from the question's own mathematics and Python's math alone. Also here: what the two boards
must not share (a form's values, its rows in the search, the way it is found). Prints 'passed N of M'."""
import os, re, sys
from math import *
from statistics import NormalDist
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V, PRINT = '-v' in sys.argv, '--print' in sys.argv
argv, sys.argv = sys.argv, ['x', '--only', '-']
# the forms' rows, the players and the list of types are lettertest.py's; a typed expression is edxalgebratest.py's
s = open('lettertest.py').read(); exec(s[:s.index('jobs = []')].replace('__file__', "'%s/lettertest.py'" % HERE))
s = open('edxalgebratest.py').read(); exec(s[s.index('LET = dict('):s.index('\ndef ', s.index('def decode(t):') + 5)])
V = '-v' in argv
MORE = 60
N_, B = NormalDist(), lambda n, p, k: comb(n, k) * p ** k * (1 - p) ** (n - k)
z = N_.inv_cdf
def bis(f, a, b):
    for _ in range(200):
        m = (a + b) / 2
        if (f(a) < 0) == (f(m) < 0): a = m
        else: b = m
    return a
def dg(x): return degrees(x)
g = 9.8
def cdf(n, p, k): return sum(B(n, p, i) for i in range(k + 1))
sn, cs = lambda a: sin(radians(a)), lambda a: cos(radians(a))
SEG = bis(lambda t: 12.5 * (t - sin(t)) - 3, 0.1, 3)

# (type, board, the rows, what the solution must show): a number is looked for as a value, a string as it is; a string that
# starts with ! must not be there. Rows: '' left empty, '#n' option n
Q = [
 ('STAT', 0, ['2x^{3}+Ax^{2}+Bx+5', '(1,10)', '2'], [-9, 12, '(1, 10)', '(2, 9)']),
 ('STAT', 1, ['x^{3}-12x', '', '-1', '3'], ['(2, -16)', '!(-2, 16)']),
 ('STAT', 1, ['x^{2}-Cx', '', '', '', '3'], [6]),
 ('STAT', 1, ['2x+frac{1}{2}cos(x)', '#1', '', '', '', '', '#1', '#1'], ['-0.243', '!-0.2426']),      # 2x + (1 - x^2/2)/2 = 0
 ('STAT', 1, ['x^{2}+3xln(x)', '', '', '', '', 'frac{-3ln(x)-3}{2}'], ['Shown: x as asked']),
 ('TANGENT', 0, ['x^{2}+3x', '2'], [7, 'y=7x-4']),
 ('TANGENT', 0, ['x^{2}-3x+2', '', 'Y=x+1'], ['(2, 0)', 'y=x-2']),
 ('TANGENT', 0, ['x^{2}+1', '', '', '10'], ['(3, 10)', '(-3, 10)', 'y=6x-8', 'y=-6x-8']),
 ('TANGENT', 1, ['x^{2}+3x', '2'], [7, 'y=7x-4']),
 ('TANGENT', 1, ['2x+3', '2', '10', '#1'], [7, 'y=7x-4']),
 ('AREA', 0, ['x^{2}', '#1', '2x+3'], [32 / 3]),
 ('AREA', 0, ['x^{2}+1', '', '', '1', '2'], [10 / 3]),
 ('AREA', 1, ['x^{2}+1', '', '', '', '1', '2'], [10 / 3]),
 ('AREA', 1, ['8x-x^{frac{5}{2}}', '#1', '48-12x', '8x'], [2 / 7 * 128 + 48 * 1.6 - 10 * (16 - 2.4 ** 2)]),
 ('PFRAC', 0, ['frac{5x+1}{(x-1)(x+2)}', '#1', '2', '3'], ['ln((125)÷(16))']),
 ('PFRAC', 0, ['frac{5x+1}{(x-1)(x+2)}', '#2', '', '', '4'], ['(11x)÷(4)', '(13x²)÷(8)', '(35x³)÷(16)']),
 ('PFRAC', 1, ['frac{5x+1}{(x-1)(x+2)}', '#1', '2', '3'], ['ln((125)÷(16))']),
 ('PFRAC', 1, ['frac{5x+1}{(x-1)(x+2)}', '#2', '', '', '4'], ['(11x)÷(4)', '(13x²)÷(8)', '(35x³)÷(16)']),
 ('PFRAC', 1, ['frac{C}{(x-1)(x+2)}', '#1', '2', '3', '', '5'], ['(15)÷(ln((8)÷(5)))']),
 ('BINOM', 0, ['(1+2x)^{frac{1}{2}}', '4', '0.1', '0.2', '0.3'], [1.0955, 0.1 + .5 * (.3 ** 2 - .2 ** 2) - (.3 ** 3 - .2 ** 3) / 6 + (.3 ** 4 - .2 ** 4) / 8]),
 ('BINOM', 1, ['(1+2x)^{frac{1}{2}}', '4', '0.1', '0.2', '0.3'], [1.0955, 0.1 + .5 * (.3 ** 2 - .2 ** 2) - (.3 ** 3 - .2 ** 3) / 6 + (.3 ** 4 - .2 ** 4) / 8]),
 ('BINOM', 1, ['(1+2x)^{frac{1}{2}}', '4', '', '0.2', '0.3', '6x'], [sum(6 * c * (.3 ** (k + 2) - .2 ** (k + 2)) / (k + 2) for k, c in enumerate((1, 1, -.5, .5)))]),
 ('SUBST', 0, ['2x(x^{2}+1)^{3}', 'x^{2}+1', '1', '2'], [(5 ** 4 - 2 ** 4) / 4]),
 ('SUBST', 1, ['2x(x^{2}+1)^{3}', '', 'x^{2}+1', '1', '2'], [(5 ** 4 - 2 ** 4) / 4]),
 ('SUBST', 1, ['sqrt{4-x^{2}}', '#1', '2sin(x)', '0', '1'], ['(2π+3√(3))÷(6)']),
 ('ROOT', 0, ['x^{3}-2x-5', '2', '3', '', '', '', '2', '3', '#1'], [2.1, 2.094568121, '2.09']),
 ('ROOT', 0, ['', '', '', '#1', '(2x+5)^{frac{1}{3}}', '#1', '2', '2', ''], [9 ** (1 / 3), (2 * 9 ** (1 / 3) + 5) ** (1 / 3)]),
 ('ROOT', 1, ['x^{3}-2x-5', '2', '3', '2.09', '', '', '', '2', '3', '#1'], [2.085, 2.095, 2.1, '2.09']),
 ('ROOT', 1, ['', '', '', '', '#1', '(2x+5)^{frac{1}{3}}', '#1', '2', '2', ''], [9 ** (1 / 3), (2 * 9 ** (1 / 3) + 5) ** (1 / 3)]),
 ('VECT', 0, ['1', '2', '1', '3', '1', '2', '1', '4', '5'], ['√(6)', '2√(5)', dg(acos(2 / sqrt(120)))]),
 ('VECT', 1, ['', '1', '2', '1', '3', '1', '2', '1', '4', '5', '6', '2', '3'], ['√(6)', '2√(5)', '79.48', '√(33)', 'DA=-5i-2k']),
 ('VECT', 1, ['#1', '1', '2', '2', '2', '0', '1'], ['AC=3i+2j+3k', dg(acos(13 / 3 / sqrt(22)))]),        # AB, BC
 ('IMPLICIT', 0, ['x^{2}+xY+Y^{2}=7', '1', '2', ''], [-4 / 5, '(√(21))÷(3)']),
 ('IMPLICIT', 0, ['x^{2}+xY+Y^{2}=7', '1', '2', '#1'], [-4 / 5, '!Stationary']),
 ('IMPLICIT', 1, ['x^{2}+P*xY+Q*Y^{2}=11', '1', '2', '', '', '', '4x+9Y=22'], ['p = 1', 'q = 2']),        # 1 + 2p + 4q = 11, slope -(2 + 2p)/(p + 4q) = -4/9
 ('IMPLICIT', 1, ['x^{2}+P*xY+Q*Y^{2}=11', '1', '2', '', '', '9x-4Y=1'], ['p = 1', 'q = 2']),
 ('IMPLICIT', 1, ['x^{2}+xY+Y^{2}=7', '', '2'], ['(-3, 2)', '(1, 2)', 4, -4 / 5]),
 ('IMPLICIT', 1, ['x^{2}+xY+Y^{2}=7', '1', '2', '#1', '#1'], [-4 / 5, -(7 - .5625) / 3.8125]),        # the normal y = 2 + 5(x - 1)/4 again
 ('PARAM', 0, ['x^{2}', '2x^{3}-6x', '2', ''], [4.5, '(1, -4)', '(1, 4)']),
 ('PARAM', 0, ['x^{2}', '2x^{3}-6x', '2', '#1'], [4.5, '!(1, -4)']),
 ('PARAM', 1, ['x^{2}', '2x^{3}-6x', '2'], [4.5, '(1, -4)', '(1, 4)']),
 ('PARAM', 1, ['x^{2}', '2x', '', '4', '4', '0', '5', '1', '9', '#1', '#1'], ['t = 2', 4 / 3 * 26, .5]),
 ('RFORM', 0, ['3sin(x)+4cos(x)', '', '10-(3sin(x)+4cos(x))', ''], [5, dg(atan(4 / 3)), 15]),
 ('RFORM', 0, ['3sin(x)+4cos(x)', '#3', '', '#1'], [5, '36.9']),
 ('RFORM', 1, ['3sin(x)+4cos(x)', '', 'A+3sin(x)+4cos(x)', '9'], [5, dg(atan(4 / 3)), 4]),
 ('RFORM', 1, ['3sin(x)+4cos(x)', '#3', '', '', '30x', '2', '', '#1'], [5, '36.9', '4.60', '1.23']),
 ('RFORM', 1, ['3sin(x)+4cos(x)', '', '', '', '30x', '', '2'], [(360 - 2 * dg(acos(.4))) / 30]),
 ('TRIG', 2, ['2(sin(x))^{2}+3cos(x)=3', '10', '350', '2(cos(x))^{2}-3cos(x)+1=0'], [60, 300]),
 ('SECTOR', 2, ['5', '1.2', '', '', '', '', '', ''], [6, 15, 12.5 * (1.2 - sin(1.2)), 10 * sin(.6), 16]),
 ('SECTOR', 2, ['6', 'frac{pi}{3}'], ['2π', '6π', '6π-9√(3)', '12+2π']), ('SECTOR', 2, ['5', '', '4'], [.8]), ('SECTOR', 2, ['5', '', '', '12'], [.96]), ('SECTOR', 2, ['5', '', '', '', '3'], [SEG]),
 ('SECTOR', 2, ['5', '', '', '', '', '6'], [2 * asin(.6)]), ('SECTOR', 2, ['5', '', '', '', '', '', '18', '#1'], ['1.6']),
 ('SECTOR', 1, ['3', '', '', '', '', '', '', '', '4', '5', '#1'], ['%.1f' % (3 * (2 * pi - 2 * acos(.6)) + 4 * (2 * pi - 2 * acos(.8))), '%.1f' % (6 * acos(.6) + 8 * acos(.8))]),
 ('DE', 0, ['', '', 'xY', '1', '2', '3', '5'], [2 * exp(4), sqrt(1 + 2 * log(2.5))]),
 ('DE', 0, ['#1', '', '0.5Y', '0', '3'], [.5, 3]),
 ('DE', 0, ['#1', '4', '2Y', '0', '3', '5'], [3 * exp(2.5)]),       # 4 dy/dt = 2y, y = 3 at 0
 ('DE', 1, ['', '', 'CY', '0', '2', '6', '', '', '9', '4'], [3, log(4.5) / 3, 2 * exp(12)]),
 ('DE', 1, ['#1', '4', '2Y', '0', '3', '', '', '', '', '5'], [3 * exp(2.5)]),
 ('DE', 1, ['#1', '', 'KY', '0', '2', '', '3', '7', '', '', '#1'], ['(ln((7)÷(2)))÷(3)']),
 ('RATES', 0, ['x^{3}', '', '5', '2'], [5 / 12]), ('RATES', 0, ['x^{3}', '#1', '5', '2'], [60]),
 ('RATES', 1, ['x^{3}', '', '5', '2', '#1'], ['0.417']), ('RATES', 1, ['x^{3}', '#1', '5', '2'], [60]), ('RATES', 1, ['x^{3}', '#2', '', '2'], [12]),
 ('MODEL', 2, ['', '', '', '1', '6', '3', '54', '', '', '2', '50', ''], [2, log(3), 18, log(25) / log(3)]),
 ('MODEL', 2, ['#1', '#1', '#1', '', '', '', '', '0.3', '0.7', '2', '50', ''], [10 ** .7, 10 ** .3, 10 ** 1.3, (log10(50) - .7) / .3]),
 ('MODEL', 0, ['#3', '', '', '1', '74', '3', '26', '', '', '2', '50', '21', '#1'], ['1.18', '37.3', '1.51']),        # e^-2k = 5/53
 ('MODEL', 1, ['#3', '', '', '1', '74', '3', '26', '', '', '2', '50', '21', '', ''], [log(10.6) / 2, 53 * sqrt(10.6), 21 + sqrt(5 * 53), 1 + 2 * log(53 / 29) / log(10.6)]),
 ('MODEL', 1, ['#1', '#2', '#1', '0', '3', '10', '2.79', '', '', '24', '313'], [1000, 10 ** -.021, 1000 * 10 ** -.504, (3 - log10(313)) / .021]),
 ('MODEL', 1, ['#3', '#3', '', '0', '85', '', '', '', '', '5', '40', '20', '7.5', '', '', '#1'], ['65', '56.5', '10.2']),         # k = 7.5/65
 ('MODEL', 1, ['', '', '', '1', '6', '3', '54', '', '', '', '', '', '', '5', '1.4K'], [2, log(.4) / (.4 * log(3))]),       # 2e^(kx) = 5e^(1.4kx)
 ('COND', 2, ['0.5', '0.4', '0.2'], [.7, .5, .4]), ('COND', 2, ['0.5', '0.4', '', '0.7'], [.2]), ('COND', 2, ['0.5', '0.4', '', '', '0.3'], [.12, .24]),
 ('COND', 2, ['0.5', '0.4', '', '', '', '0.3'], [.15, .375]), ('COND', 2, ['0.5', '0.4', '', '', '', '', '#1'], [.2, .7]),
 ('COND', 2, ['0.4', '', '0.2', '', '', '', '', '0.3', ''], [.5, .7]), ('COND', 2, ['', '', '0.1', '0.7', '', '', '', '', '3'], [.2, .6]),
 ('COND', 1, ['0.6', '', '', '', '', '', '', '', '', '0.5', '0.25'], [.3, .4]), ('COND', 1, ['', '', '0.2', '', '', '', '', '', '', '', '', '0.3', '0.1'], [.5, .3, .6]),
 ('NORMAL', 2, ['50', '4', '45', '52', '', '0.9'], [N_.cdf(.5) - N_.cdf(-1.25), 50 + 4 * z(.9)]), ('NORMAL', 2, ['50', '4', '', '', '#1', '0.9'], [50 - 4 * z(.9)]),
 ('NORMAL', 2, ['50', '', '', '', '', '', '55', '#1', '0.2'], [5 / z(.8)]),
 ('NORMAL', 2, ['', '', '', '', '', '', '30', '', '0.1', '32.5', '#1', '0.8', '#2'], [2.5 / (z(.9) - z(.8)), 30 + z(.9) * 2.5 / (z(.9) - z(.8))]),      # 30 = m - 1.2816 s, 32.5 = m - 0.8416 s
 ('NORMAL', 1, ['50', '4', '45', '52', '', '', '', '', '', '', '', '', '', '', '', '95'], [N_.cdf(.5) - N_.cdf(-1.25), '0.95']),
 ('NORMAL', 1, ['50', '4', '45', '52', '', '', '', '', '', '', '', '', '', '48', '55'], [(N_.cdf(.5) - N_.cdf(-.5)) / (N_.cdf(1.25) - N_.cdf(-.5))]),
 ('BDIST', 2, ['20', '0.3', '5', '6', '7', '8', '9', '2', '10', '', '', '', ''],
  [B(20, .3, 5), cdf(20, .3, 6), cdf(20, .3, 6), 1 - cdf(20, .3, 7), 1 - cdf(20, .3, 9), cdf(20, .3, 10) - cdf(20, .3, 1)]),
 ('BDIST', 2, ['', '', '', '', '', '', '', '', '', '6', '4.2'], [20, .3]), ('BDIST', 2, ['20', '0.3', '', '6', '', '', '', '', '', '', '', '5', '#1'], [cdf(20, .3, 6) ** 5]),
 ('BDIST', 1, ['20', '0.3', '', '6', '', '', '', '', '', '', '', '', '', '', '', '95'], ['0.608', '0.95']),
 ('BDIST', 1, ['20', '0.3', '5', '', '', '', '', '', '', '', '', '', '', '4', '8'], [B(20, .3, 5) / (cdf(20, .3, 8) - cdf(20, .3, 3))]),
 ('SLOPE', 0, ['30', '2', '9.81', '0.2', '20'], [(20 - 9.81 - .4 * 9.81 * cs(30)) / 2, 2 * 9.81 * cs(30)]),
 ('SLOPE', 0, ['30', '2', '', '', '20', '1'], [20 - g - 2, (20 - g - 2) / (2 * g * cs(30))]),
 ('SLOPE', 0, ['30', '', '', '0.2', '', '', '17'], [17 / g / cs(30), 3.4]), ('SLOPE', 0, ['30', '2', '', '', '', '', '', '3'], [3 / (2 * g * cs(30))]),
 ('SLOPE', 0, ['30', '2', '', '0.2', '20', '', '', '', '10'], [2 * g * cs(30) - 20 * sn(10), (20 * cs(10) - .2 * (2 * g * cs(30) - 20 * sn(10)) - g) / 2]),
 ('SLOPE', 0, ['30', '', '', '0.2', '20', '', '', '', '', '19.6'], [2, (20 - g - .4 * g * cs(30)) / 2]),
 ('SLOPE', 0, ['30', '2', '', '0.2', '', '', '', '', '', '', '#2', '#1'], ['3.20']),
 ('SLOPE', 1, ['', '30', '2', '#3', '#1', '5', '', '0.2'], ['0.703']),
 ('SLOPE', 1, ['#3', '0.75', '3', '#4', '#4', '30', '15', '', '2', '', '', '', ''], [3 * g * .8 - 30 * sn(15), 5.3378, '0.339']),
 ('SLOPE', 1, ['', '30', '', '#3', '', '', '', '0.2', '', '17'], ['2.00 kg', '3.4 N']),
 ('SLOPE', 1, ['', '30', '2', '#3', '', '', '', '', '', '', '3', '#1', '#1'], ['0.1765', '3.405']),        # (2(9.81) sin 30 - 3)/2
 ('PROJ', 0, ['20', '30', '', '', '5', '9.81', '', '', '', '', '', '', '', '', '#1'], ['2.45', '42.5', '10.1']),
 ('PROJ', 0, ['', '', '6', '8', '', '', '', '', '', '', '', '1'], [10, '6', 8 - g / 2]), ('PROJ', 0, ['20', '', '', '', '', '', '2'], [dg(asin(.49))]),
 ('PROJ', 0, ['20', '', '', '', '', '', '', '30'], [dg(asin(30 * g / 400)) / 2]), ('PROJ', 0, ['20', '', '', '', '', '', '', '', '5'], [dg(asin(sqrt(98) / 20))]),
 ('PROJ', 0, ['', '30', '', '', '5', '', '', '', '', '20'], [sqrt(302)]),
 ('PROJ', 0, ['14', '60', '', '', '1.8', '', '', '', '', '', '0.3', '1', '0.2', '3'], [2.592441003, 7 * 2.592441003, 14 * 2.592441003 / 2.392441003 ** 2, sqrt(196 - 2 * g * 1.2)]),
 ('PROJ', 1, ['20', '', '30', '', '', '5', '9.81', '', '', '', '1', '', '', '', '#1'], ['2.45', '42.5']),
 ('PROJ', 1, ['28', '', '', '', '', '', '', '40', '20'], ['θ=45°', '71.6°']), ('PROJ', 1, ['', '', '', '', '', '', '', '', '', '4', '', '80'], ['28.0', '44.4°']),
 ('PROJ', 1, ['', '', '30', '', '', '', '', '', '', '', '', '', '10'], [28]), ('PROJ', 1, ['', '', '30', '', '', '10', '', '', '', '', '', '', '', '25'], [sqrt(429)]),
 ('PROJ', 1, ['20', '#3', '0.75'], ['2.45', '39.2']), ('PROJ', 1, ['', '', '', '6', '8', '2', '', '', '', '', '1'], ['x=6 m', 'y=3.1 m', 'H=5.27']),
 ('VARACC', 0, ['#2', '6x', '4', '1', '2', '3', '4', '5', '2'], ['11i+7j', '10i+10j']), ('VARACC', 0, ['#1', 'Nx^{2}', '', '', '', '', '', '', '', '#2', '12', '2', '#1'], ['n = 3']),
 ('VARACC', 1, ['#2', '6x', '4', '1', '2', '3', '4', '5', '2'], ['11i+7j', '10i+10j']),
 ('VARACC', 1, ['#1', 'x^{2}-3x+7', '2x^{2}-3', '', '', '', '', '', '', '#2', '#2', '1', '1', '#1'], ['t=2.000', 'v=5i+5j']),
 ('FMA', 0, ['', '4', '-1', '2', '3', '1', '5', '2', '', '', '3', '4', '2'], ['7i+7j', '3.5i+3.5j', '10i+11j']), ('FMA', 0, ['', '4', '-1', '2', '3', '1', 'N', '2', '3.5', '2'], [2]),
 ('FMA', 0, ['#1', '10', '90', '5', '0', '', '', '', '', '', '', '', '', '#1'], ['11.2', '26.6']),
 ('FMA', 1, ['4', '-1', '2', '3', '1', '5', '', '', '', '2', '3', '4', '2'], ['7i+7j', '3.5i+3.5j', '10i+11j']),
 ('FMA', 1, ['N', '6', '2', '', '', '', '#2', '1', '2'], [1]),
 ('FMA', 1, ['10', '5', '', '', '', '', '', '', '', '', '', '', '', '#1'], ['11.18', '26.57']),
 ('DISC', 0, ['x^{2}-6x+K=0', '#1'], [9]), ('DISC', 0, ['x^{2}+Kx+9=0', '#4'], ['k<-6 |', '!k>6 |']), ('DISC', 0, ['x^{2}-6x+K=0', '#4'], ['0<k<9 |']),
 ('DISC', 0, ['Kx^{2}-6x+1=0', '#4'], ['0<k<9 |']), ('DISC', 0, ['x^{2}+(K-3)x+4=0', '#4'], ['k<-1 |', '!k>7 |']), ('DISC', 0, ['Kx^{2}+6x-1=0', '#4'], ['-9<k<0 |']),
 ('CROSS', 1, ['x^{2}+Kx+9=0', '', '', '0'], ['k<-6', '!k>6']),
 ('CROSS', 1, ['x^{2}-6x+K=0', '', '#1'], ['k=9']),
 ('CROSS', 1, ['x^{2}-x', 'C', '', '-1', '3'], ['-(1)÷(4)', '2']),
 ('FUNC', 0, ['x^{2}+1', '1', '3', '2x-1', '', ''], [2, 10]), ('FUNC', 0, ['frac{2x+1}{x-3}', '4', '', '', '', 'frac{3x+1}{x-2}'], ['(3x+1)÷(x-2)']),
 ('FUNC', 0, ['x^{2}+1', '', '', '2x-1', '#1'], ['2x²+1']),
 ('EFUNC', 1, ['#1', 'x^{2}+1', 'x>0', '2x-1', 'x>1', '3'], [26]), ('EFUNC', 1, ['#7', '2x+3', '', '', '', '11'], [4]),
 ('PROOF', 2, ['N^{2}+N', '', '', '', '', ''], ['Proved']), ('PROOF', 2, ['N^{2}-1', '#2', '4', '#1'], ['Proved']), ('PROOF', 2, ['N^{2}+N+1', '', '', '', '#1'], ['so the statement is false']),
 ('PROOF', 2, ['', '', '', '', '', '#1'], ['√2 is irrational']), ('PROOF', 1, ['(N+1)^{3}', '#4', '3^{N}', '', '', '', '1', '4'], ['Proved' if all((n + 1) ** 3 > 3 ** n for n in range(1, 5)) else '!']),
 ('ASSUME', 0, ['#1'], ['Rod, tow bar', 'does not bend']), ('ASSUME', 1, ['#1'], ['What a constant means']),
 ('VTGRAPH', 2, ['0,4,10', '0,8,8', '', '', '5'], ['Distance=64 m', 'v=8 m/s', 's=24 m']), ('VTGRAPH', 2, ['0,4,10', '0,C,C', '40'], ['c=5']), ('VTGRAPH', 2, ['0,4,10', '0,C,C', '', '40', '', '#1'], ['c=5.0']),
 ('EPROOF', 1, ['#4', '3x+2Y', '2x-5Y', '28'], ['No pair works, so proved'] if not any((3 * x + 2 * y) * (2 * x - 5 * y) == 28 for x in range(1, 30) for y in range(1, 30)) else ['!']),
 ('SEQ', 0, ['', '', '', '3', '7', '15'], ['p=2', 'q=1']), ('SEQ', 0, ['', '2', '', '3', '', '', '31'], ['q=1']), ('SEQ', 0, ['', '0.5', '3', '4'], [5, 6]),
 ('SEQ', 0, ['#1', '', '', '', '', '', '', 'N^{2}+2N'], ['2n+1', 3]), ('SEQ', 0, ['#3', '', '', 'K+4', 'K', '2K-15'], ['k = 12', 'k = -5']),
 ('SEQ', 1, ['', '', '', '3', '7', '15'], ['p=2', 'q=1']), ('SEQ', 1, ['', '2', '', '3', '', '', '31'], ['q=1']), ('SEQ', 1, ['', '0.5', '3', '4'], [5, 6]),
 ('SEQ', 1, ['#1', '', '', '', '', '', '', 'N^{2}+2N'], ['2n+1', 3]),
 ('TRANS', 0, ['x^{2}', '2', '3', '-6', '1', '(2,4)'], ['((8)÷(3), 9)', '18x²-72x+73']), ('TRANS', 1, ['x^{2}', '2', '3', '-6', '1', '(2,4)'], ['((8)÷(3), 9)', '18x²-72x+73']),
 ('CORR', 2, ['0.6', '20', '#1', '5', ''], ['0.3783']), ('CORR', 2, ['0.6', '', '#1', '5', '0.378'], ['0.378']),
]
def key(t, b): n = 'XS_' + t; return n + '/edx' if b and n + '/edx' in SRC else n
def path(t, b, again=False):
    return quest_keys('XS_' + t, b, again)
def rows(t, b, vals, more=('NEXTTAB',), store=''): return play(path(t, b) + fill(vals) + list(more), b, store)[0]
def shows(text, w):
    if isinstance(w, str): return (w[1:] not in text) if w[:1] == '!' else w in text
    return any(isclose(float(x), w, rel_tol=2e-4, abs_tol=1e-9) for x in re.findall(r'-?\d+\.?\d*(?:e-?\d+)?', text.replace('(-', '-'))) or \
        any(isclose(float(a) / float(b), w, rel_tol=1e-9) for a, b in re.findall(r'(-?\d+)\)÷\((\d+)', text) if float(b)) or \
        any(isclose(-float(a) / float(b), w, rel_tol=1e-9) for a, b in re.findall(r'-\((\d+)\)÷\((\d+)', text) if float(b))
asked = [(t, b, v, want) for t, bs, v, want in Q for b in ((0, 1) if bs == 2 else (bs,))]
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8'))) as ex: got = list(ex.map(lambda q: rows(*q[:3]), asked))
filled = {}
for (t, b, v, want), out in zip(asked, got):
    text = ' | '.join(out)
    miss = [w for w in want if not shows(text, w)]
    if PRINT and (V or miss): print('##', b, t, v, miss, '\n  ', text)
    check('%s %s %s' % (('aqa', 'edx')[b], t, v), not miss and not refused(out), [str(miss), text])
    filled.setdefault((t, b), set()).update(i for i, x in enumerate(v) if x)
#--- every row of each of these forms, with each board, is filled in some question
for t, b in sorted(filled):
    lab = [l for l, _ in SRC[key(t, b)]]
    if not b and 'XS_' + t in EDX: lab = lab[:-len({'COND': 'abcd', 'NORMAL': 'abc', 'BDIST': 'abc', 'PROOF': 'ab'}.get(t, 'a'))]        # (Edexcel's own rows after the shared ones)
    left = [l for i, l in enumerate(lab) if i not in filled[t, b]]
    check('%s %s: every row is asked' % (('aqa', 'edx')[b], t), not left, str(left))
for n in SRC:
    if n.endswith('/edx') and n[:-4] in SRC: check('%s: asked with both boards' % n, {(n[3:-4], 0), (n[3:-4], 1)} <= set(filled), 'a form both boards have')
#--- a Working line too long for the screen goes on in the next one, but not in the middle of a number (ln(0.3076923077)÷(-0.115384615 | 4))
cut = [(t, b, p, q) for (t, b, _, _), out in zip(asked, got) for p, q in zip(out, out[1:]) if re.search(r'\d\.\d{5,}$', p) and p.count('(') > p.count(')') and re.match(r'\d', q)]
check('no number is cut in two', not cut, str(cut))
#--- what the boards don't share
def find(w, b, n=4):
    """the first rows HOME's search lists for the words w"""
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP='os', SIM_BOARD=str(b), SIM_TEXTLOG='1')
    log = subprocess.run([SIM, 'HOME', 'CATALOG'] + word(w), env=env, capture_output=True, timeout=120).stderr.decode('latin-1')
    r = [re.match(r'TEXT (-?\d+) (-?\d+) (.*)', l) for l in log[log.rfind('\nKEY '):].split('\n')]
    return [t for _, t in sorted((int(m[2]), decode(m[3])) for m in r if m and 'Search:' not in m[3] and m[3].strip())][:n]
for w, a, e in (('venn diagram', 'Venn Diagram: Three Sets', 'Venn Diagram  Question'), ('two way table', 'Two-Way Table', 'Two-Way Table'), ('composite function', 'Function: Domain', 'Functions f and g'),
                ('discriminant', 'Discriminant', 'Range of k'), ('large data set', 'Large Data Set', 'Large Data Set  Formulae'), ('recurrence relation', 'Sequence: p and q', 'Sequence u(n+1): Find k'),
                ('proof by contradiction', 'Proof, Counter Example', 'Proof, Counter Example'), ('speed time graph', 'Velocity-Time Graph', 'Speed-Time Graph')):
    for b, want in ((0, a), (1, e)):
        r = find(w, b)
        check('%s "%s"' % (('aqa', 'edx')[b], w), any(want in x for x in r) if want else all(a not in x for x in r), str(r))
for b in (0, 1):                            # one row for one task: no name twice in Question's topics
    names = []
    for i, (n, ts) in enumerate(quest_topics(b)):
        if len(ts) < 2: continue            # (its one type opens at once: no row)
        seen = play(['HOME', 'ALPHA', '7'] + ['DOWN'] * i + ['OK'], b)[0]
        title = n.replace('Further: ', '')
        rows_ = [t for t in seen if t not in (title, 'Setup', 'Type')] + ['Complex Numbers'] * (title == 'Complex Numbers')      # (a type of that name is in it: seen has a text once)
        check('%s: %s: a row for each type' % (('aqa', 'edx')[b], n), len(rows_) == len(ts), str((len(ts), rows_)))
        names += [n.startswith('Further: ') * 'Further: ' + t for t in rows_]
    check('%s: no name twice' % ('aqa', 'edx')[b], len(names) == len(set(names)), str([t for t in names if names.count(t) > 1]))
# the board changed between two looks at a form both have in their own layout: it starts empty, so no value sits in another's row
def swap(t, b, vals):
    to = ['HOME', 'CATALOG'] + word('exam board') + ['EXE'] + (['OK'] + (['UP'] if b else ['DOWN']) + ['OK']) + ['HOME']
    return play(path(t, b) + fill(vals) + to + path(t, 1 - b, True) + ['UP', 'DOWN'], b)[0]
for t, b, vals, gone in (('SLOPE', 0, ['30', '2', '', '0.2', '20'], '20'), ('SLOPE', 1, ['', '31', '2', '#3', '#1', '5'], '31'), ('MODEL', 1, ['#3', '#6', '', '0', '85', '', '', '', '', '5', '40', '20', '7.5'], '85')):
    r = swap(t, b, vals)
    check('%s changed to the other board: %s starts empty' % (('aqa', 'edx')[b], t), gone not in r and len(r) > 3, str(r))
print('passed %d of %d' % (passed, total))
