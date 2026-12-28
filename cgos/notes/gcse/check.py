#!/usr/bin/env python3
"""Every number and worked example of cgos/notes/gcse, worked out with SymPy (not by the notes' own steps): python3 check.py
Needs SymPy. An AssertionError names the note."""
from math import pi as PI, sin as msin, cos as mcos, tan as mtan, asin, acos, atan, radians, degrees, sqrt as msqrt, comb, gcd, lcm, floor
from sympy import *
from fractions import Fraction as Fr
x, y, n, k, a, b, c, m, p, t, r, h, d = symbols('x y n k a b c m p t r h d')
done = 0


def ok(note, *facts):
    global done
    for i, f in enumerate(facts):
        assert f is True or f == True, '%s: fact %d is %s' % (note, i + 1, f)
        done += 1


def same(u, v):
    return simplify(expand(sympify(u) - sympify(v))) == 0


def near(u, v, d=None):
    """v is u rounded to the figures it is written with (a string), or within d"""
    if d is not None:
        return abs(float(u) - float(v)) <= d
    s = str(v)
    places = len(s.split('.')[1]) if '.' in s else 0
    return abs(float(u) - float(s)) <= .5 * 10 ** -places * 1.0001


def sf(u, n):
    return float('%.*g' % (n, float(u)))


sind = lambda q: msin(radians(q))
cosd = lambda q: mcos(radians(q))
tand = lambda q: mtan(radians(q))

ok('N1-order',
   sorted([.35, 3/8, .305, .34]) == [.305, .34, .35, .375],
   [q for q in range(-9, 9) if -3 < q <= 2] == [-2, -1, 0, 1, 2],
   )
ok('N2-fractions',
   Fr(11,4)-Fr(11,6) == Fr(11,12),
   Fr(6,5)/Fr(3,10) == 4,
   Fr(17,5) == 3+Fr(2,5),
   Fr(3,5)*Fr(2,3) == Fr(2,5),
   Fr(45,120) == Fr(3,8),
   Fr(1,2)+Fr(1,3) != Fr(2,5),
   )
ok('N2b-decimals-money',
   near(3.6*.24, 0.864, 1e-9),
   near(8.4/.35, 24, 1e-9),
   47*23 == 1081,
   near(4.7*.23, 1.081, 1e-9),
   near(1081/.23, 4700, 1e-6),
   near(.2*(23000-12000), 2200, 1e-6),
   200*3*1.5/(200*.9) == 5,
   )
ok('N3-order-of-operations',
   20-2*3**2 == 2,
   (7+sqrt(49))/2 == 7,
   9**2+7 == 88 and (-9)**2+7 == 88,
   1/Fr(2,5) == Fr(5,2),
   )
ok('N4-primes-hcf-lcm',
   factorint(60) == {2:2,3:1,5:1},
   factorint(72) == {2:3,3:2},
   gcd(60,72) == 12,
   lcm(60,72) == 360,
   12*360 == 60*72,
   lcm(8,12) == 24,
   60*15 == 30**2,
   )
ok('N5-listing-product-rule',
   4*6*3 == 72,
   10*9*8 == 720,
   len([1 for i in range(1,6) for j in range(1,6) for q in range(1,6) if len({i,j,q})==3 and q%2==0]) == 24,
   comb(10,2) == 45,
   4*6+6*3 == 42,
   )
ok('N6-powers-roots',
   [i**2 for i in range(11,16)] == [121,144,169,196,225],
   [2**i for i in range(1,9)] == [2,4,8,16,32,64,128,256],
   [3**i for i in range(1,6)] == [3,9,27,81,243],
   [5**i for i in range(1,5)] == [5,25,125,625],
   abs(sqrt(70)-8.4) < 0.05,
   near(8.4**2, 70.56, 1e-9),
   )
ok('N7-index-laws',
   Rational(16)**Rational(-3,4) == Rational(1,8),
   Rational(8,27)**Rational(-2,3) == Rational(9,4),
   same(3*a**2*b*5*a*b**3, 15*a**3*b**4),
   same((2*x**3)**4, 16*x**12),
   4**4*2**3 == 2**11,
   )
ok('N8-surds',
   sqrt(72) == 6*sqrt(2),
   sqrt(12)+sqrt(27) == 5*sqrt(3),
   2*sqrt(3)*5*sqrt(6) == 30*sqrt(2),
   same((4+sqrt(3))**2, 19+8*sqrt(3)),
   same(6/sqrt(3), 2*sqrt(3)),
   radsimp(10/(4-sqrt(6))) == 4+sqrt(6),
   sqrt(50) == 5*sqrt(2),
   )
ok('N9-standard-form',
   near(4.7e4, 47000, 0),
   near(6.2e-3, .0062, 1e-12),
   near(6e5*4e-2, 2.4e4, 1e-6),
   near(3e4/6e7, 5e-4, 1e-12),
   near(5.2e4+3e3, 5.5e4, 0),
   (2*10**3)**4 == 16*10**12,
   )
ok('N10-recurring-decimals',
   Fr(36,99) == Fr(4,11),
   Fr(25,90) == Fr(5,18),
   near(5/18, .2777777, 1e-6),
   near(2/11, .181818, 1e-6),
   Fr(45,1000) == Fr(9,200),
   factorint(40) == {2:3,5:1},
   )
ok('N12-fraction-percentage-of',
   Fr(3,5)*80 == 48,
   near(.35*80, 28, 1e-9),
   near(.175*240, 42, 1e-9),
   Fr(3,8)*56 == 21,
   near(.4*45, 18, 1e-9),
   near(.6*.25, .15, 1e-9),
   )
ok('N13-units',
   72000/3600 == 20,
   near(.4*60, 24, 1e-9),
   100**3 == 1000000,
   100**3/1000 == 1000,
   )
ok('N14-estimating',
   40*5/.5 == 400,
   near(sqrt(120), 11, .05),
   )
ok('N15-rounding-error-interval',
   sf(.04076,2) == .041,
   sf(38472,2) == 38000,
   near(5.996, '6.00'),
   near(130/48, '2.7'),
   [q for q in range(5000,5400) if 5150<=q<5250][0::99] == [5150,5249],
   floor(Fr(5250+50,100))*100 == 5300,
   )
ok('N16-bounds',
   near(245/31.5, '7.78'),
   near(3.6418,'3.6') and near(3.6473,'3.6'),
   near(3.6418,'3.64') and near(3.6473,'3.65'),
   6*85 == 510,
   )
ok('A1-notation',
   same(7*x**2-3*x+2-4*x**2-5*x, 3*x**2-8*x+2),
   )
ok('A2-substitution',
   2*(-3)**2-(-3)*5 == 33,
   64+2*3*6 == 100,
   [2*q**2+6*q for q in (2,-5)] == [20,20],
   )
ok('A4-expand-brackets',
   same((x+3)*(x-5), x**2-2*x-15),
   same(5*(2*x-3)-2*(x-4), 8*x-7),
   same((2*x-1)*(x+3)*(x-4), 2*x**3-3*x**2-23*x+12),
   same((x+3)*(x-4), x**2-x-12),
   )
ok('A4b-factorise',
   same(6*x*y*(2*x-3*y), 12*x**2*y-18*x*y**2),
   same((x-5)*(x+3), x**2-2*x-15),
   same((3*x-1)*(2*x+3), 6*x**2+7*x-3),
   same((2*x+5*y)*(2*x-5*y), 4*x**2-25*y**2),
   101**2-99**2 == 400,
   )
ok('A4c-algebraic-fractions',
   same((x**2-9)/(x**2+5*x+6), (x-3)/(x+2)),
   same(3/(x+1)-2/(x-4), (x-14)/((x+1)*(x-4))),
   same((x**2-4)/(6*x)/((x+2)/(3*x**2)), x*(x-2)/2),
   [near(q, w) for q, w in zip(sorted(solve(6/x+4/(x+1)-4, x), key=float), ('-0.686','2.19'))] == [True, True],
   simplify((n+2)/(n**2+5*n+6) - 1/(n+3)) == 0,
   Fr(1,4)+Fr(1,5) == Fr(9,20),
   )
ok('A5-change-the-subject',
   solve(Eq(y,(3*x+1)/(x-2)),x)[0].equals((2*y+1)/(y-3)),
   same((2*sqrt(m/k))**2*k/4, m),
   )
ok('A6-proof',
   same((2*n+1)**2-(2*n-1)**2, 8*n),
   same((x+3)**2+2, x**2+6*x+11),
   10**2+10+11 == 121,
   same(3*(x+4)+4*x, 7*x+12),
   all(x_+2*msqrt(x_)+1 == (msqrt(x_)+1)**2 for x_ in (1,4,9,25,81)),
   )
ok('A7-functions',
   same(3*(x**2+1)-2, 3*x**2+1),
   same((3*x-2)**2+1, 9*x**2-12*x+5),
   3*(2**2+1)-2 == 13,
   (3+5)/2 == 4 and 2*4-5 == 3,
   solve(Eq(3*x-2,(x+2)/3),x) == [1],
   )
ok('A9-straight-lines',
   Fr(13-1,6-2) == 3,
   3*2-5 == 1 and 3*6-5 == 13,
   same(solve(3*x+2*y-8,y)[0], 4-Rational(3,2)*x),
   )
ok('A9b-parallel-perpendicular',
   Fr(3,4)*Fr(-4,3) == -1,
   Fr(-4,3)*6+9 == 1,
   Fr(3*6,4)-5 != 1,
   Fr(10-2,5-1) == 2,
   Fr(-1,2)*3+Fr(15,2) == 6,
   )
ok('A11-quadratic-graphs',
   same((x-3)**2-4, x**2-6*x+5),
   solve(x**2-6*x+5) == [1,5],
   same(2*(x+3)**2-11, 2*x**2+12*x+7),
   solve(x**2-7*x+6) == [1,6],
   same((x**2-6*x+5)-(x**2-7*x+6), x-1),
   )
ok('A12-graph-shapes',
   5*3**2 == 45,
   (0-1)*(0+2)*(0-3) == 6,
   (-2)**3-3*(-2) == -2,
   )
ok('A12b-trig-graphs',
   near(sind(150), .5, 1e-9) and near(cosd(240), -.5, 1e-9),
   near(tand(200), tand(20), 1e-9),
   )
ok('A13-moving-graphs',
   same((x**2+3*x).subs(x,-x), x**2-3*x),
   near(sind(20+90), cosd(20), 1e-9),
   )
ok('A14-real-life-graphs',
   (10+4)*12/2 == 84,
   near(80/5.5, '14.5'),
   Fr(12,4) == 3 and Fr(-12,2) == -6,
   )
ok('A15-gradient-area-curve',
   Fr(1,2)*2*7+Fr(1,2)*17*2+Fr(1,2)*21*2 == 45,
   near(.33*9+.5, 3.47, 1e-9),
   near(3.47-2*.33*3*(3-1.1), 0, .35),
   near(.33*25+.5, 8.75, 1e-9),
   )
ok('A16-circle-equation',
   3**2+4**2 == 25,
   Fr(-3,4)*3+Fr(25,4) == 4,
   4**2+5**2 == 41,
   near(-.75*-.3+6.25, 6.475, 1e-9) and near(-.75*7.5+6.25, .625, 1e-9),
   Fr(5-1,5-2) == Fr(4,3),
   5+Fr(3,4)*5 == Fr(35,4),
   3*5+4*5-35 == 0,
   )
ok('A17-linear-equations',
   solve(Eq(5*(x-2),2*x+11)) == [7],
   solve(Eq((x+5)/3,2*x-5)) == [4],
   solve(Eq((2*x-1)/3+(x+2)/4,5)) == [Rational(58,11)],
   solve(Eq(12/(x-1),3)) == [5],
   )
ok('A18-quadratic-equations',
   sorted(solve(x**2-2*x-15)) == [-3,5],
   sorted(solve(2*x**2+5*x-3)) == [-3,Rational(1,2)],
   [near(q,w) for q,w in zip(sorted(solve(3*x**2-5*x-4),key=float),('-0.59','2.26'))] == [True,True],
   same((x+4)**2-13, x**2+8*x+3),
   )
ok('A19-simultaneous',
   solve([3*x+2*y-4,5*x-3*y-13]) == {x:2,y:-1},
   sorted(solve([y-x-1,x**2+y**2-13],[x,y])) == [(-3,-2),(2,3)],
   solve([2*a+3*c-31,a+4*c-28]) == {a:8,c:5},
   near(sqrt(13)*12, 43, .5),
   )
ok('A20-iteration',
   near(17**(1/3), '2.5713'),
   near((4*17**(1/3)+5)**(1/3), '2.4817'),
   near((4*(4*17**(1/3)+5)**(1/3)+5)**(1/3), '2.4622'),
   near(nsolve(x**3-4*x-5,2.4), '2.46'),
   2.455**3-4*2.455-5 < 0 < 2.465**3-4*2.465-5,
   near(1.05*500-20, 505, 1e-9) and near(1.05*505-20, 510.25, 1e-9),
   200*1.5+50 == 350,
   1.5*350+50 == 575,
   )
ok('A21-forming-equations',
   solve(x+(x+3)+2*(x+3)-41) == [8],
   sorted(solve(x**2+3*x-40)) == [-8,5],
   )
ok('A22-inequalities',
   [q for q in range(-9,9) if -3 <= 2*q+1 < 9] == [-2,-1,0,1,2,3],
   sorted(solve(x**2-x-12)) == [-3,4],
   7-2*0 < 15 and not 7-2*(-5) < 15,
   [q/4 for q in range(-40,41) if (q/4)**2-16>0 and (q/4)**2-4*q/4-12<0] == [q/4 for q in range(17,24)],
   )
ok('A22b-regions',
   sorted((i,j) for i in range(-9,9) for j in range(-9,9) if i >= 1 and j < 4 and j >= i+1) == [(1,2),(1,3),(2,3)],
   )
ok('A23-linear-sequences',
   [3*i+2 for i in (1,2,3,4)] == [5,8,11,14],
   3*50+2 == 152,
   3*31+2 == 95 and 3*166+2 == 500 and 3*167+2 == 503,
   [24-4*i for i in (1,2,3)] == [20,16,12],
   near(98/3,'32.67'),
   )
ok('A24-special-sequences',
   3*sqrt(5)*sqrt(5) == 15 and 15*sqrt(5)*sqrt(5) == 75,
   solve([a+b-7,3*a+5*b-29]) == {a:3,b:4},
   same(n*(n+1)/2+(n+1)*(n+2)/2, (n+1)**2),
   [i*(i+1)//2 for i in range(1,6)] == [1,3,6,10,15],
   )
ok('A25-quadratic-sequences',
   [2*i*i+i+2 for i in (1,2,3,4)] == [5,12,23,38],
   sorted(solve(n**2+3*n-130)) == [-13,10],
   )
ok('R2-scales-maps',
   near(6.4*25000/100000, 1.6, 1e-9),
   500000/2 == 250000,
   .5**2*8 == 2,
   )
ok('R4-ratio',
   60/5*3 == 36,
   42/7 == 6 and near(42/5, 8.4, 1e-9) and 42/3 == 14,
   Fr(1,2)/Fr(1,3) == Fr(3,2),
   8/5 == 1.6,
   )
ok('R5-harder-ratio',
   Fr(8,12) == Fr(2,3) and Fr(12,15) == Fr(4,5),
   solve(Eq((2*x+9)/(5*x),Rational(7,10))) == [6],
   Fr(1,3)*Fr(3,4) == Fr(1,4),
   solve(4*(x+1)-3*(x+5)) == [11],
   264/(2*9+3*5) == 8,
   6*9*15 == 810,
   )
ok('R7-recipes-best-buy',
   300/12*20 == 500,
   260/4 == 65 and near(465/7.5, 62, 1e-9),
   min(900/200,12/3)*10 == 40,
   near(80*1.15, 92, 1e-9) and near(46/1.15, 40, 1e-9),
   )
ok('R9-percentages',
   near(80*1.15, 92, 1e-9),
   near(35/250*100, 14, 1e-9),
   near(18/40*100, 45, 1e-9),
   near(1.2*.9, 1.08, 1e-9) and near(1.1**2, 1.21, 1e-9),
   near(600*.03*4, 72, 1e-9),
   )
ok('R9b-reverse-percentages',
   near(68/.8, 85, 1e-9),
   near(68*1.2, 81.6, 1e-9),
   near(264/.88, 300, 1e-9),
   )
ok('R10-proportion',
   45/9*16 == 80,
   12/3 == 4,
   near(1/1.25**2, .64, 1e-9),
   6*4/8 == 3,
   18/9 == 2,
   2*6**2 == 72,
   near(72/2**2, 18, 1e-9),
   )
ok('R11-compound-units',
   (60+60)/(60/40+60/60) == 48,
   (200*8+300*3)/500 == 5,
   near(240/(.5*.4), 1200, 1e-6),
   1+Fr(20,60) == Fr(4,3),
   )
ok('R16-growth-decay',
   near(2000*1.025**3, '2153.78'),
   near(12000*.82**4, '5425.46'),
   near(5000*1.06**2, 5618, 1e-6),
   near(500*1.04**4, '584.93') and near(500*1.04**5, '608.33'),
   )
ok('G3-angles',
   (180-40)/2 == 70,
   solve(2*x+10+3*x-5-180) == [35],
   )
ok('G3b-polygons',
   360/(180-162) == 20,
   360/(180/9) == 18,
   [((i-2)*180, (i-2)*180/i) for i in (5,6,8,10)] == [(540,108),(720,120),(1080,135),(1440,144)],
   360-90-120 == 150,
   )
ok('G7-transformations',
   (lambda R,p: (R*Matrix(p)).tolist())(Matrix([[0,1],[-1,0]]),[1,1]) == [[1],[-1]],
   Matrix([[0,1],[-1,0]])*Matrix([3,1]) == Matrix([1,-3]),
   Matrix([[0,1],[-1,0]])*Matrix([1,2]) == Matrix([2,-1]),
   [(i-5,j-3) for i,j in ((1,1),(3,1),(1,2))] == [(-4,-2),(-2,-2),(-4,-1)],
   )
ok('G7b-enlargement',
   (1-2*3, 2-2*1) == (-5,0),
   )
ok('G10-circle-theorems',
   90-28 == 62,
   )
ok('G10b-circle-theorem-proofs',
   same(180-2*(90-x), 2*x),
   )
ok('G11-coordinate-geometry',
   ((1+7)/2,(2+10)/2) == (4,6),
   sqrt((7-1)**2+(10-2)**2) == 10,
   (1+Fr(2,5)*10, 2+Fr(2,5)*5) == (5,4),
   (3+2*2, 4+2*3) == (7,10),
   (1+6-4, 1+5-2) == (3,4),
   )
ok('G12-solids-plans',
   [(i+2)-3*i+2*i for i in (3,4,5)] == [2,2,2],
   5-9+6 == 2 and 5-8+5 == 2 and 4-6+4 == 2 and 6-12+8 == 2,
   )
ok('G15-bearings',
   near(40*cosd(65), '16.9') and near(40*sind(65), '36.3'),
   near(degrees(atan(7/4)), '60.3'),
   )
ok('G16-area-prisms',
   near(90*pi,'283') and near(78*pi,'245'),
   Fr(1,2)*15*6 == 45,
   150/6 == 25,
   2*(8*5+5*4+8*4) == 184,
   184+4*9 == 220,
   184+6*9-2*9 == 220,
   )
ok('G17-circles',
   near(10*pi,'31.4') and near(25*pi,'78.5'),
   near(6*pi+12,'30.8'),
   near(sqrt(60/pi),'4.37'),
   near(100-25*pi,'21.5'),
   near(.7*PI,'2.199') and near(500/(.7*PI),'227.4'),
   )
ok('G17b-cones-spheres-pyramids',
   sqrt(5**2+12**2) == 13 and Fr(1,3)*25*12 == 100 and 5*13 == 65,
   Fr(1,3)*36*10-Fr(1,3)*9*5 == 105,
   near(105*pi,'330'),
   Fr(4,3)*27 == 36 and Fr(1,3)*36*3 == 36,
   )
ok('G18-arcs-sectors',
   Fr(80,360)*18 == 4 and Fr(80,360)*81 == 18,
   near(4*pi,'12.6') and near(18*pi,'56.5') and near(4*pi+18,'30.6'),
   near(10/(16*PI)*360,'71.6'),
   near(3*sqrt(10),'9.49'),
   near(6*PI,'18.850') and near(18*sind(60),'15.588') and near(6*PI-18*sind(60),'3.26'),
   12*Fr(150,360) == 5,
   pi*8*2/4 == 4*pi,
   pi*64/4 == 16*pi,
   simplify(Rational(1,3)*pi*36 - Rational(1,2)*36*sin(2*pi/3) - (12*pi-9*sqrt(3))) == 0,
   near(24*PI-18*msqrt(3), '44.2'),
   near(2*36*acos(.5)-6/2*msqrt(4*36-36), 24*PI-18*msqrt(3), 1e-9),
   )
ok('G19-similar-shapes',
   10*Fr(9,5) == 18,
   Fr(250,54) == Fr(5,3)**3 and 36*Fr(25,9) == 100,
   )
ok('G20-pythagoras',
   5**2+12**2 == 13**2 and 6**2+8**2 == 10**2 and 7**2+24**2 == 25**2,
   sqrt(169-25)*10/2 == 60,
   sorted(solve(x**2+(x+1)**2-25)) == [-4,3],
   same(pi*(a/2)**2/2, pi*a**2/8),
   )
ok('G20b-trigonometry',
   near(12*sind(35),'6.88'),
   near(8/cosd(35),'9.77'),
   near(degrees(atan(5/7)),'35.5'),
   )
ok('G20c-3d-trig',
   near(sqrt(61),'7.81'),
   near(degrees(atan(3/msqrt(52))),'22.6'),
   near(sqrt(119),'10.9'),
   near(degrees(acos(msqrt(50)/13)),'57.0'),
   )
ok('G21-exact-trig',
   sin(pi/3) == sqrt(3)/2 and tan(pi/6) == sqrt(3)/3 and sin(pi/4) == sqrt(2)/2,
   10*sin(pi/3) == 5*sqrt(3),
   Rational(1,2)*16*sin(pi/3) == 4*sqrt(3),
   6*sin(pi/6)+2*tan(pi/4) == 5,
   )
ok('G22-sine-cosine-rule',
   near(9*sind(75)/sind(40),'13.5'),
   near(12*sind(40)/9,'0.857') and near(degrees(asin(12*sind(40)/9)),'59.0'),
   near(149-140*cosd(50),'59.0') and near(sqrt(149-140*cosd(50)),'7.68'),
   near((25+49-81)/70,-.1,1e-9) and near(degrees(acos(-.1)),'95.7'),
   .5*8*11*.5 == 22,
   )
ok('G25-vectors',
   Matrix([3,1])+2*Matrix([-1,4]) == Matrix([1,9]),
   same(a+Rational(2,3)*(b-a), a/3+2*b/3),
   solve([2*p+t-7, p-t-2]) == {p:3,t:1},
   [2-5, 4-10] == [-1.5*2, -1.5*4],
   )
ok('G25b-vector-proof',
   same(a+(b-a)/3, (2*a+b)/3),
   solve([2*k/3-m/2, k/3-1+m],[k,m]) == {k:Rational(3,5), m:Rational(4,5)},
   )
ok('P1-frequency-trees',
   35+15 == 50 and 18+12 == 30 and 35+18 == 53 and 15+12 == 27,
   Fr(35,80) == Fr(7,16),
   )
ok('P2-relative-frequency',
   near(.35*200, 70, 1e-9) and Fr(18,50) == Fr(36,100),
   Fr(7+33+26,20+100+80) == Fr(33,100),
   600/6 == 100,
   )
ok('P4-probability-basics',
   (1-Fr(3,10))/3 == Fr(7,30),
   near(.65/4*3, .4875, 1e-9),
   sum(1 for i in range(1,7) for j in range(1,7) if i+j==7) == 6 and sum(1 for i in range(1,7) for j in range(1,7) if i+j>9) == 6,
   near(12/.15, 80, 1e-9),
   )
ok('P6-venn-diagrams',
   22-9 == 13 and 17-9 == 8 and 40-(13+9+8) == 10,
   )
ok('P8-tree-diagrams',
   Fr(5,8)*Fr(3,7)*2 == Fr(15,28),
   1-Fr(3,8)*Fr(2,7) == Fr(25,28),
   Fr(20+15+15+6,56) == 1,
   sorted(solve(n**2-n-90)) == [-9,10] and Fr(6,10)*Fr(5,9) == Fr(1,3),
   near(.6*.2+.4*.8, .44, 1e-9),
   Fr(sum((i+j+l)%2==0 for i in range(1,8) for j in range(i+1,8) for l in range(j+1,8)), comb(7,3)) == Fr(19,35),
   Fr(114,210) == Fr(19,35),
   )
ok('P9-conditional',
   Fr(12,40) == Fr(3,10) and Fr(12,27) == Fr(4,9),
   Fr(12,19) == Fr(3*4,3*4+7*1),
   near(12/19,'0.632'),
   )
ok('S1-sampling',
   12*1100/80 == 165,
   240*50/400 == 30,
   60*50/8 == 375,
   )
ok('S2-charts',
   360/60*14 == 84 and 150/6 == 25,
   1260/84 == 15,
   )
ok('S3-histograms',
   (8/10, 12/5, 18/15) == (.8, 2.4, 1.2),
   near(10+11/2.4,'14.6'),
   8/20 == .4,
   )
ok('S3b-cumulative-frequency',
   [6,6+20,6+20+34,6+20+34+16,80] == [6,26,60,76,80],
   60-35.5 == 24.5,
   )
ok('S4-averages',
   9*6-8*5 == 14,
   (12*60+18*70)/30 == 66,
   (0*5+1*8+2*4+3*3)/20 == 1.25,
   sorted([0]*5+[1]*8+[2]*4+[3]*3)[9:11] == [1,1],
   )
ok('S4b-grouped-mean',
   (6*5+14*15+20*30)/40 == 21,
   5+9+12+4 == 30 and 5+9 < 15 and 5+9+12 >= 16,
   )
ok('S4c-box-plots-compare',
   34-18 == 16,
   (12/4, 12/2, 3*12/4) == (3,6,9),
   )
# added when the notes were checked by somebody else (v210cgcse)
ok('checked again',
   len([q for q in range(100, 1000)]) == 9*10*10,
   same((3*n+2)*(n+1), 3*n**2+5*n+2),
   [4*q-2 for q in (2, 5)] == [6, 18],
   near(sind(330), -.5, 1e-9) and near(sind(210), -.5, 1e-9),
   120/(60/40+60/60) == 48,
   round(8.3499, 1) == 8.3,
   solveset(x**2-x-12 < 0, x, S.Reals) == Interval.open(-3, 4),
   )
print('%d facts right' % done)
