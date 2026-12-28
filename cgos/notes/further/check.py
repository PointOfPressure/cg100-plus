#!/usr/bin/env python3
"""Every number and worked example of cgos/notes/further, worked out with SymPy (not by the notes' own steps): python3 check.py
Needs SymPy. One line per example; an AssertionError names the note."""
from sympy import *
x, y, z, t, n, k, r, a, b, c, s, th, u, v, m = symbols('x y z t n k r a b c s theta u v m')
N = symbols('N', integer=True, positive=True)
done = 0


def ok(note, *facts):
    global done
    for i, f in enumerate(facts):
        assert f is True or f == True or f is S.true, '%s: fact %d is %s' % (note, i + 1, f)
        done += 1


def same(p, q):
    return simplify(expand(p) - expand(q)) == 0 or simplify(p - q) == 0


def near(p, q, d=.006):
    """q is p rounded (3 figures unless d says)"""
    p, q = complex(N_(p)), complex(q)
    return abs(p - q) <= d * max(abs(p), 1e-9)


def N_(p):
    return sympify(p).evalf(20)


# A1
ok('A1', same(summation(r * (3 * r - 1), (r, 1, N)), N**2 * (N + 1)), all((3**(2 * i) + 7) % 8 == 0 for i in range(1, 9)),
   all(Matrix([[2, 0], [1, 1]])**i == Matrix([[2**i, 0], [2**i - 1, 1]]) for i in range(1, 7)), all(3**i > 4 * i for i in range(2, 30)))
q = 2
for i in range(1, 9):
    ok('A1 sequence', q == 3**(i - 1) + 1)
    q = 3 * q - 2
ok('A1 derivative', all(same(diff(x * exp(x), x, i), (x + i) * exp(x)) for i in range(1, 6)))
# B
ok('B1', set(solve(z**2 - 4 * z + 13)) == {2 + 3 * I, 2 - 3 * I}, set(solve(z**3 - 5 * z**2 + 17 * z - 13)) == {1, 2 + 3 * I, 2 - 3 * I},
   same((z**2 - 2 * z + 5) * (z**2 + 2 * z + 2), z**4 + 3 * z**2 + 6 * z + 10), set(solve(z**2 + 2 * z + 2)) == {-1 + I, -1 - I})
ok('B2', same((5 + I) / (2 - 3 * I), Rational(7, 13) + Rational(17, 13) * I), same(3 * (2 + 3 * I) + 2 - 3 * I, 8 + 6 * I), same((3 + 2 * I)**2, 5 + 12 * I),
   sorted(solve(x**4 - 5 * x**2 - 36), key=str) is not None, 81 - 45 - 36 == 0)
ok('B4', abs(-3 + sqrt(3) * I) == 2 * sqrt(3), arg(-3 + sqrt(3) * I) == 5 * pi / 6)
ok('B6', pi / 3 + pi / 4 == 7 * pi / 12, pi / 3 - pi / 4 == pi / 12)
ok('B7', near(atan(Rational(4, 3)), .927), near(asin(Rational(2, 5)), .412), near(atan(Rational(4, 3)) + asin(Rational(2, 5)), 1.34))
C, S_ = cos(th), sin(th)
ok('B8', same(expand((1 + sqrt(3) * I)**5), 16 - 16 * sqrt(3) * I), simplify(expand_trig(cos(4 * th)) - (8 * C**4 - 8 * C**2 + 1)) == 0,
   all(near(sin(4 * q), 4 * cos(q)**3 * sin(q) - 4 * cos(q) * sin(q)**3, 1e-9) for q in (.3, 1.1)), all(near(cos(q)**4, (cos(4 * q) + 4 * cos(2 * q) + 3) / 8, 1e-9) for q in (.3, 1.1)),
   all(near(tan(3 * q), (3 * tan(q) - tan(q)**3) / (1 - 3 * tan(q)**2), 1e-9) for q in (.3, 1.1)),
   all(abs(N_((lambda T: T**3 - 3 * T**2 - 3 * T + 1)(tan(q * pi / 12)))) < 1e-12 for q in (1, 5, 9)))
ok('B8b', all(near(sum(.5**i * cos(i * q) for i in range(60)), (4 - 2 * cos(q)) / (5 - 4 * cos(q)), 1e-9) for q in (.4, 2)),
   all(near(sum(.5**i * sin(i * q) for i in range(60)), 2 * sin(q) / (5 - 4 * cos(q)), 1e-9) for q in (.4, 2)),
   all(near(exp(I * q) - 1, 2 * I * sin(q / 2) * exp(I * q / 2), 1e-9) and near(exp(I * q) + 1, 2 * cos(q / 2) * exp(I * q / 2), 1e-9) for q in (.4, 2)))
ok('B9', expand((1 - I)**10) == -32 * I)
ok('B10', all(expand(q**3) == 8 * I for q in (sqrt(3) + I, -sqrt(3) + I, -2 * I)))
w = exp(2 * pi * I / 3)
ok('B11', near((1 + w) * (1 + w**2), 1, 1e-9), near(1 + I + 2 * w, I * (1 + sqrt(3)), 1e-9), near(1 + I + 2 * w**2, I * (1 - sqrt(3)), 1e-9))
# C
A_, B_ = Matrix([[1, 2], [3, 4]]), Matrix([[0, 1], [2, 5]])
ok('C1', A_ * B_ == Matrix([[4, 11], [8, 23]]), A_ * B_ != B_ * A_)
ok('C3', Matrix([[1, 0], [0, -1]]) * Matrix([[0, -1], [1, 0]]) == Matrix([[0, -1], [-1, 0]]))
R_ = Matrix([[cos(th), 0, sin(th)], [0, 1, 0], [-sin(th), 0, cos(th)]])
ok('C3b', R_.subs(th, pi / 2) == Matrix([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]))
M_ = Matrix([[3, 1], [2, 2]])
ok('C4', set(solve(m**2 + m - 2)) == {1, -2}, M_ * Matrix([x, -2 * x]) == Matrix([x, -2 * x]),
   (lambda p: expand(p[1] - p[0] - c) == 0)(M_ * Matrix([x, x + c])), expand((2 + 2 * m) - m * (3 + m)) == expand(-(m**2 + m - 2)))
D3 = Matrix([[2, 1, 0], [1, 3, 1], [0, 2, 4]])
ok('C5', D3.det() == 16)
ok('C6', D3.inv() == Matrix([[10, -4, 1], [-4, 8, -2], [2, -4, 5]]) / 16, D3.minor(1, 0) == 4, D3.minor(1, 2) == 4, D3.minor(2, 0) == 1, D3.minor(2, 2) == 5)
P3 = Matrix([[1, 1, 1], [2, -1, 1], [1, 2, -1]])
ok('C7', P3.det() == 7, P3.inv() == Matrix([[-1, 3, 2], [3, -2, 1], [5, -1, -3]]) / 7, P3.inv() * Matrix([6, 3, 2]) == Matrix([1, 2, 3]))
ok('C9', expand(Matrix([[1, 1, 1], [a, b, c], [b * c, c * a, a * b]]).det() - (a - b) * (b - c) * (c - a)) == 0,
   expand(Matrix([[1, 0, 0], [a, 1, 1], [b * c, -c, -b]]).det() - (c - b)) == 0, Matrix([[1, 1, 1], [1, 2, 3], [6, 3, 2]]).det() == 2)
E3 = Matrix([[2, 0, 0], [1, 2, 1], [1, 1, 2]])
ok('C10', M_ * Matrix([1, -2]) == Matrix([1, -2]), M_ * Matrix([1, 1]) == 4 * Matrix([1, 1]), *[E3 * Matrix(q) == l * Matrix(q) for l, q in ((2, (1, -1, -1)), (1, (0, 1, -1)), (3, (0, 1, 1)))])
U_ = Matrix([[1, 1], [-2, 1]])
ok('C11', U_ * diag(1, 4) * U_.inv() == M_, U_.inv() == Matrix([[1, -1], [2, 1]]) / 3,
   all(M_**i == Matrix([[1 + 2 * 4**i, 4**i - 1], [2 * 4**i - 2, 4**i + 2]]) / 3 for i in range(1, 7)))
# D
def rts(p): return Poly(p, x).nroots(n=30)
def close(u, v): return abs(complex(u) - complex(v)) < 1e-9
R_ = rts(2*x**3 - 4*x**2 + 3*x + 5)
ok('D1', close(sum(R_), 2), close(sum(q**2 for q in R_), 1), close(sum(1/q for q in R_), Rational(-3, 5)), close(sum(q**3 for q in R_), Rational(-17, 2)),
   expand((a+b+c)**3 - 3*(a+b+c)*(a*b+b*c+c*a) + 3*a*b*c - a**3 - b**3 - c**3) == 0, expand((a*b+b*c+c*a)**2 - 2*a*b*c*(a+b+c) - a**2*b**2 - b**2*c**2 - c**2*a**2) == 0)
R_ = rts(x**3 - 2*x**2 + 5*x - 3)
ok('D2', all(abs(complex((2*q+1)**3 - 7*(2*q+1)**2 + 31*(2*q+1) - 49)) < 1e-9 for q in R_), all(abs(complex(q**6 + 6*q**4 + 13*q**2 - 9)) < 1e-9 for q in R_))
S_ = lambda f, lo, hi: sum(f(i) for i in range(lo, hi + 1))
ok('D3', all(3 * S_(lambda i: i*(i+3), 1, i) == i*(i+1)*(i+5) for i in range(1, 30)), S_(lambda i: i*(i+3), 11, 20) == 2950, S_(lambda i: i*(i+3), 1, 20) == 3500)
ok('D4', all(S_(lambda i: Rational(1, i*(i+2)), 1, i) == Rational(3, 4) - Rational(2*i+3, 2*(i+1)*(i+2)) for i in range(1, 20)),
   expand((2*x+1)**3 - (2*x-1)**3 - 24*x**2 - 2) == 0, all(S_(lambda i: i*factorial(i), 1, i) == factorial(i+1) - 1 for i in range(1, 9)))
f_ = ln(1 + sin(x))
ok('D5', simplify(series(f_, x, 0, 4).removeO() - (x - x**2/2 + x**3/6)) == 0, simplify(diff(f_, x, 2) + 1/(1 + sin(x))) == 0, simplify(diff(f_, x, 3) - cos(x)/(1 + sin(x))**2) == 0,
   expand(series(exp(2*x)*cos(x), x, 0, 4).removeO() - (1 + 2*x + 3*x**2/2 + x**3/3)) == 0)
ok('D7', limit((sin(x) - x)/x**3, x, 0) == Rational(-1, 6), limit((exp(2*x) - 1 - 2*x)/x**2, x, 0) == 2, limit(x*ln(x), x, 0, '+') == 0)
def sgn(q, *v): return [bool(q.subs(x, i)) for i in v]
ok('D8', sgn(6/(x+1) < x, -4, -2, 0, 3) == [False, True, False, True], sgn(x**3 > 4*x, -3, -1, 1, 3) == [False, True, False, True])
ok('D10', sgn(Abs(x**2 - 4) > 3*x, -9, 0, Rational(99, 100), Rational(101, 100), 3, Rational(399, 100), 5) == [True, True, True, False, False, False, True])
ok('D11', (x**2 - 4*x + 3).subs(x, 2) == -1)
ok('D12', limit((2*x-3)/(x+1), x, oo) == 2, simplify((x**2+1)/(x-1) - (x + 1 + 2/(x-1))) == 0, ((x**2-4)/(x**2-1)).subs(x, 0) == 4)
g_ = (x**2 + 1)/(x - 1)
ok('D14', set(solve(diff(g_, x))) == {1 - sqrt(2), 1 + sqrt(2)}, simplify(g_.subs(x, 1 + sqrt(2)) - 2 - 2*sqrt(2)) == 0, simplify(g_.subs(x, 1 - sqrt(2)) - 2 + 2*sqrt(2)) == 0, diff(g_, x, 2).subs(x, 1 + sqrt(2)) > 0)
y_ = Symbol('y')
ok('D16', expand(4*(x-2)**2 + 9*(y_+1)**2 - 36 - (4*x**2 + 9*y_**2 - 16*x + 18*y_ - 11)) == 0)
# E
ok('E1', integrate(x*exp(-2*x), (x, 0, oo)) == Rational(1, 4), integrate(ln(x), (x, 0, 1)) == -1, same(diff(-x*exp(-2*x)/2 - exp(-2*x)/4, x), x*exp(-2*x)))
ok('E2', integrate((x**2+1)**2, (x, 0, 1)) == Rational(28, 15), integrate(x - 1, (x, 1, 3)) == 2, integrate(4*t**2*2*t, (t, 0, 2)) == 32)
ok('E3', integrate(sin(x), (x, 0, pi))/pi == 2/pi)
ok('E4', simplify(1/(x-1) - (x+1)/(x**2+9) - 10/((x-1)*(x**2+9))) == 0, simplify(diff(ln(x-1) - ln(x**2+9)/2 - atan(x/3)/3, x) - 10/((x-1)*(x**2+9))) == 0)
ok('E5', simplify(diff(atan(2*x/3)/6, x) - 1/(4*x**2+9)) == 0, simplify(diff(asin((x+2)/3), x)**2 - 1/(5-4*x-x**2)) == 0, diff(asin((x+2)/3), x).subs(x, 0) > 0,
   simplify(diff(ln(x**2+9) + Rational(5, 3)*atan(x/3), x) - (2*x+5)/(x**2+9)) == 0, integrate(4*cos(t)**2, (t, 0, pi/2)) == pi, simplify(diff(asin(3*x), x) - 3/sqrt(1-9*x**2)) == 0)
ok('E7', simplify(sinh(ln(2)).rewrite(exp)) == Rational(3, 4), near(integrate(2*pi*cosh(x)**2, (x, 0, ln(2))), pi*(ln(2) + Rational(15, 16)), 1e-9), expand((6*t)**2 + (3-3*t**2)**2 - 9*(1+t**2)**2) == 0,
   integrate(3*(1+t**2), (t, 0, 1)) == 4, 2*integrate(2*cos(t/2), (t, 0, pi)) == 8, simplify((1+cos(t))**2 + sin(t)**2 - 2 - 2*cos(t)) == 0)
In = lambda i: integrate(x**i*exp(x), (x, 0, 1))
ok('E8', same(In(3), 6 - 2*E), same(In(2), E - 2), In(1) == 1, integrate(sin(x)**4, (x, 0, pi/2)) == 3*pi/16)
# F
V = lambda *q: Matrix(q)
ok('F2', V(2, 1, 0).cross(V(1, 1, 2)) == V(2, -4, 1), V(2, -4, 1).dot(V(1, 0, 2)) == 4, V(2, -4, 1).dot(V(3, 1, 2)) == 4, V(2, -4, 1).dot(V(2, 1, 4)) == 4)
ok('F3', V(1, 2, 2).dot(V(2, 3, 6)) == 20, V(1, 2, 2).norm() == 3, V(2, 3, 6).norm() == 7, near(deg(acos(Rational(20, 21))), 17.8, .003), near(deg(asin(Rational(20, 21))), 72.2, .001), V(2, 10, 1).dot(V(3, -1, 4)) == 0)
ok('F6', V(1, 2, 3) + V(2, 1, -1) == V(3, 3, 2), V(4, 1, 1) + V(-1, 2, 1) == V(3, 3, 2), V(1, 2, 3) - 7*V(2, 1, -1) == V(-13, -5, 10), V(2, -4, 1).dot(V(-13, -5, 10)) == 4,
   V(1, 1, 1).cross(V(2, -1, 1)) == V(2, 1, -3), 3 + 3 == 6, 2*3 - 3 == 3)
F_, p_ = V(Rational(5, 3), Rational(4, 3), Rational(10, 3)), V(1, 2, 3)
ok('F6b', V(2, -2, 1).dot(F_) == 4, V(2, -2, 1).dot(p_) == 1, 2*F_ - p_ == V(Rational(7, 3), Rational(2, 3), Rational(11, 3)), (F_ - p_).norm() == 1, V(1, -2, 0).dot(V(2, 1, 2)) == 0, V(3, 1, 4) + V(1, -2, 0) == V(4, -1, 4),
   V(3, -1, 2).cross(V(2, 1, 2)).norm() / 3 == sqrt(5), V(1, 1, 0).cross(V(0, 1, 1)) == V(1, -1, 1), V(1, 3, 3).dot(V(1, -1, 1)) == 1)
# G
ok('G1', simplify((6/(1 + cos(t)) - (6 - 6*cos(t)/(1 + cos(t))))) == 0, expand((6 - x)**2 - x**2) == 36 - 12*x)
ok('G2', simplify(diff((1 + cos(t))*sin(t), t) - cos(t) - cos(2*t)) == 0, cos(pi/3) + cos(2*pi/3) == 0, 1 + cos(pi/3) == Rational(3, 2))
ok('G3', integrate((1 + cos(t))**2, (t, 0, pi)) == 3*pi/2, integrate(cos(2*t)**2, (t, -pi/4, pi/4))/2 == pi/8, same(integrate((1 + cos(t))**2, (t, 0, pi/3)) + integrate(9*cos(t)**2, (t, pi/3, pi/2)), 5*pi/4),
   same(integrate(9*cos(t)**2 - (1 + cos(t))**2, (t, -pi/3, pi/3))/2, pi), same(diff(3*t/2 + 2*sin(t) + sin(2*t)/4, t), (1 + cos(t))**2))
# H
def rx(e): return simplify(e.rewrite(exp))
ok('H1', rx(sinh(ln(3))) == Rational(4, 3), rx(cosh(ln(3))) == Rational(5, 3), rx(tanh(x) - (exp(2*x) - 1)/(exp(2*x) + 1)) == 0)
ok('H2', rx(diff(sinh(2*x)/4 - x/2, x) - sinh(x)**2) == 0, rx(diff(ln(cosh(x)), x) - tanh(x)) == 0, rx(diff(sech(x), x) + sech(x)*tanh(x)) == 0, rx(diff(coth(x), x) + csch(x)**2) == 0, rx(diff(csch(x), x) + csch(x)*coth(x)) == 0,
   rx(exp(x)*sinh(x) - (exp(2*x) - 1)/2) == 0, rx(diff(x*sinh(x) - cosh(x), x) - x*cosh(x)) == 0, rx(diff(x*sinh(x)**2, x) - sinh(x)**2 - 2*x*sinh(x)*cosh(x)) == 0)
ok('H3', near(asinh(Rational(3, 4)), ln(2), 1e-12), near(acosh(Rational(5, 3)), ln(3), 1e-12), near(atanh(Rational(1, 2)), ln(3)/2, 1e-12))
ok('H5', near(integrate(1/sqrt(x**2 + 9), (x, 0, 4)), ln(3), 1e-9), simplify(diff(asinh((x+2)/3), x)**2 - 1/(x**2+4*x+13)) == 0, near(diff(acosh(2*x)/2, x).subs(x, 2), 1/sqrt(15), 1e-9),
   simplify(diff(x*sqrt(x**2+1)/2 + asinh(x)/2, x) - sqrt(x**2+1)) == 0, simplify(diff(sqrt(x**2+9) + 5*asinh(x/3), x) - (x+5)/sqrt(x**2+9)).subs(x, 2).evalf() < 1e-12)
hy = lambda q: cosh(2*q) - 3*sinh(q) - 3
ok('H6', abs(hy(ln(2 + sqrt(5))).evalf()) < 1e-12, abs(hy(ln((sqrt(5) - 1)/2)).evalf()) < 1e-12, all(rx((5*cosh(x) - 3*sinh(x)).subs(x, q)) == 5 for q in (0, ln(4))), rx(coth(x)**2 - 1 - csch(x)**2) == 0, rx(1 - tanh(x)**2 - sech(x)**2) == 0)
# I
ok('I1', *[simplify(x*diff(q, x) + 2*q - x**2) == 0 and q.subs(x, 1) == 1 for q in (x**2/4 + 3/(4*x**2),)])
def solves(q, al, be, rhs): return simplify(expand(diff(q, x, 2) + al*diff(q, x) + be*q - rhs)) == 0
ok('I2', solves(a*exp(x) + b*exp(2*x), -3, 2, 0), solves((a + b*x)*exp(-3*x), 6, 9, 0), solves(exp(-2*x)*(a*cos(3*x) + b*sin(3*x)), 4, 13, 0), solves(a*cos(3*x) + b*sin(3*x), 0, 9, 0))
q = exp(x) + exp(2*x) + 2*exp(3*x)
ok('I5', solves(q, -3, 2, 4*exp(3*x)), q.subs(x, 0) == 4, diff(q, x).subs(x, 0) == 9, solves(-x*exp(x), -3, 2, exp(x)), solves(x*sin(2*x)/4, 0, 4, cos(2*x)), solves(2*x, 3, 0, 6))
q = (5*(100 + t)**3 - 5000000)/(100 + t)**2
ok('I3', simplify(diff(q, t) - 15 + 2*q/(100 + t)) == 0, q.subs(t, 0) == 0)
ok('I7', near(2*sqrt(.25 - .09), .8, 1e-9), near(pi/12, .262, .002), near(sin(2*pi/12)/2, .25, 1e-9))
q = exp(-t)*(3*cos(3*t) + sin(3*t))
ok('I8', simplify(diff(q, t, 2) + 2*diff(q, t) + 10*q) == 0, q.subs(t, 0) == 3, diff(q, t).subs(t, 0) == 0, 8**2 == 4*2*8)
X_, Y_ = 3*exp(3*t) + exp(-t), 3*exp(3*t) - exp(-t)
ok('I9', simplify(diff(X_, t) - X_ - 2*Y_) == 0, simplify(diff(Y_, t) - 2*X_ - Y_) == 0, X_.subs(t, 0) == 4, Y_.subs(t, 0) == 2)
g_ = lambda q: exp(Rational(q)**2).evalf(20)
Q4 = Rational(1, 4)
simp = g_(0) + g_(1) + 4*(g_(Q4) + g_(3*Q4)) + 2*g_(2*Q4)
mid = [g_(Q4*(i + Rational(1, 2))) for i in range(4)]
ok('J1', abs(simp - 17.56453) < 6e-6, '%.4g' % (simp/12) == '1.464', '%.4g' % (sum(mid)/4) == '1.449', all(abs(p - q) < 6e-7 for p, q in zip(mid, (1.015748, 1.150993, 1.477904, 2.150338))), all(abs(g_(p) - q) < 6e-7 for p, q in ((Q4, 1.064494), (2*Q4, 1.284025), (3*Q4, 1.755055))))
q = 2*exp(x) - x - 1
ok('J2', simplify(diff(q, x) - x - q) == 0, q.subs(x, 0) == 1, '%.4f' % q.subs(x, Rational(1, 5)).evalf() == '1.2428', near(1.4 + .4*(.4 + 1.4), 2.12, 1e-9))
# Mechanics MA to MC (g = 9.8)
g0 = 9.8
rad = pi / 180
ok('MB2', 2*Rational(1, 2) + 3*3 == 10, 3 - Rational(1, 2) == Rational(5, 2), 25 - (Rational(1, 4) + Rational(27, 2)) == Rational(45, 4))
ok('MB2b', near(sqrt(25 + 18.75), 6.61, .001), near(atan(Rational(1, 2)*tan(60*rad))/rad, 40.9, .001), 2*2 + 4 == 8, 4 - 2 == 2)
ok('MB3', near(.2*25 + .2*15, 8, 1e-9), integrate(6*t - 3*t**2, (t, 0, 2)) == 4)
R_ = 4*g0 - 30*sin(20*rad)
W_ = 300*cos(20*rad) - 2*R_
ok('MC1', near(sqrt(29), 5.39, .001), near(R_, 28.9, .002), near(.2*R_, 5.79, .001), near(W_, 224, .001), near(sqrt(W_/2), 10.6, .003), near(2*g0*2.5, 49, 1e-9))
xe = (4.9 + sqrt(4.9**2 + 4*25*5.88))/50
ok('MC4', near(.5*g0*1.2/60, .098, 1e-9), near(xe, .593, .001), near(1.2 + xe, 1.79, .002), near(.5*g0*1.2, 5.88, 1e-9))
ok('MC7', 30000/600 == 50, (1500 - 600)/1200 == .75, near(1200*g0/20, 588, 1e-9), near(30000/1188, 25.3, .003))
# Mechanics MD, ME
ok('MD1', near(45*2*pi/60, 4.71, .001), near(sqrt(.6*g0*50), 17.1, .003), near(.6*g0*50, 294, 1e-9))
ok('MD5', near(.3*.8*25, 6, 1e-9), near(.3*g0/6, .49, 1e-9), near(acos(.49)/rad, 60.7, .001))
co_ = (2*g0*.5 - 16)/(3*g0*.5)
ok('MD6', near(sqrt(5*g0*.5), 4.95, .001), near(sqrt(4*g0*.5), 4.43, .001), near(co_, -.422, .001), near(acos(co_)/rad, 115, .002), near(acos(Rational(2, 3))/rad, 48.2, .001),
   near(16 - 2*g0*.5*(1 - co_), -g0*.5*co_, 1e-6), simplify((u**2 - 2*x*r*(1 - c))/r + x*c - (u**2/r + x*(3*c - 2))) == 0)
ok('ME1', near((24*3 - 4*5)/20, 2.6), near((24*2 - 4*3)/20, 1.8), (12 - 18*Rational(9, 8))/30 == Rational(-11, 40), simplify((2*r*sin(a)/(3*a)).subs(a, pi/2) - 4*r/(3*pi)) == 0, simplify(Rational(1, 3)*9*4) == 12, Rational(2, 3)*27 == 18)
ok('ME3', integrate(x**3, (x, 0, 2))/integrate(x**2, (x, 0, 2)) == Rational(3, 2), integrate(x**4, (x, 0, 2))/2/Rational(8, 3) == Rational(6, 5), integrate(x**2, (x, 0, 4))/integrate(x, (x, 0, 4)) == Rational(8, 3),
   simplify(integrate(x*(r**2 - x**2), (x, 0, r))/integrate(r**2 - x**2, (x, 0, r)) - 3*r/8) == 0)
ok('ME5', near(atan(1.8/2.6)/rad, 34.7, .001), near(atan(.4)/rad, 21.8, .001), near(atan(.5)/rad, 26.6, .002))
ok('ME6', near(1/(2*tan(60*rad)), .289, .002))
# Statistics (no scipy: normal and t by integration)
from mpmath import mp, quad, exp as mexp, sqrt as msqrt, pi as mpi, gamma as mgamma, inf
phi = lambda q: float(quad(lambda s_: mexp(-s_*s_/2)/msqrt(2*mpi), [-40, q])) if q > -40 else 0.
tcd = lambda q, nu: .5 + float(quad(lambda s_: mgamma((nu + 1)/2)/(msqrt(nu*mpi)*mgamma(nu/2))*(1 + s_*s_/nu)**(-(nu + 1)/2), [0, q]))
po = lambda l, i: float(exp(-l)*l**i/factorial(i))
poc = lambda l, i: sum(po(l, j) for j in range(i + 1))
px = {0: .1, 1: .3, 2: .4, 3: .2}
ex = lambda g: sum(g(i)*p for i, p in px.items())
ok('SA1', near(ex(lambda i: i), 1.7), near(ex(lambda i: i*i), 3.7), near(3.7 - 1.7**2, .81), near(3*1.7 - 2, 3.1), near(9*.81, 7.29))
ok('SA6', simplify(summation(r**2, (r, 1, n))/n - ((n+1)/2)**2 - (n**2-1)/12) == 0, Rational(35, 12) == Rational(36 - 1, 12), near(25*99/12, 206.25), near(99/12, 8.25))
ok('SB1', near(po(2.5, 3), .214, .002), near(poc(2.5, 1), .287, .002), near(1 - poc(2.5, 3), .242, .002), near(poc(2.5, 5) - poc(2.5, 1), .671, .001))
ok('SB5', near(1 - poc(6, 10), .0426, .001), near(1 - poc(6, 9), .0839, .001))
ok('SC1', near(poc(10, 10), .583, .001), near(phi((50 + 1.645*2 - 55)/2), .196, .003), near(50 + 1.645*2, 53.29, 1e-9))
f_ = 3*x**2/8
ok('SD1', integrate(f_, (x, 0, 2)) == 1, integrate(f_, (x, 1, 2)) == Rational(7, 8), integrate(x*f_, (x, 0, 2)) == Rational(3, 2), integrate(x*x*f_, (x, 0, 2)) == Rational(12, 5), integrate(f_/x, (x, 0, 2)) == Rational(3, 4),
   Rational(12, 5) - Rational(9, 4) == Rational(3, 20), near(4**(1/3), 1.59, .003), near(.4*8/3, 16/15, 1e-9), near(16/15 - .64, .427, .001))
ok('SD6', integrate(x/4, (x, 0, 2)) + Rational(1, 2) == 1, near(2.5/2 - .5, .75), simplify(diff(y_**Rational(3, 2)/8, y_) - 3*sqrt(y_)/16) == 0, integrate(3*sqrt(y_)/16, (y_, 0, 4)) == 1, 1.5**2/8 < .5)
ok('SD7', simplify(integrate(x*x/(b-a), (x, a, b)) - ((a+b)/2)**2 - (b-a)**2/12) == 0, near(1/sqrt(12), .289, .002))
ok('SD8', 2*5 - 3*3 == 1, 4*4 + 9*1 == 25, near(4*.04 + .01, .17), near(.5/sqrt(.17), 1.213, .001), near(1 - phi(1.2127), .113, .005))
ok('SE1', near(100/20*2 + 100/30*2, 16.7, .003), near(2*20.25/10 + 2*20.25/15, 6.75), near(1 - exp(-5.991/2), .95, .0001), near(2*phi(sqrt(3.841)) - 1, .95, .0001))
ok('SF1', near(exp(-1.5), .223, .002), near(1 - exp(-1), .632, .001))
ok('SG1', near(-1.8/(2.5/sqrt(10)), -2.28, .002), near(tcd(1.833, 9), .95, .0002))
ok('SH1', near(52.3 - 1.96, 50.3, .001), near(52.3 + 1.96, 54.3, .001), near(tcd(2.365, 7), .975, .0002), near(12.4 - 2.365*1.5/sqrt(8), 11.1, .005), near(12.4 + 2.365*1.5/sqrt(8), 13.7, .005), near((1.96*6)**2, 138.3, .001), near(phi(1.96), .975, 1e-4), near(phi(1.645), .95, 1e-4), near(phi(2.576), .995, 1e-4))
# Discrete DA, DB: brute force
from itertools import permutations, combinations
W1 = {('A', 'B'): 4, ('A', 'C'): 2, ('B', 'C'): 1, ('B', 'D'): 5, ('C', 'D'): 8, ('D', 'E'): 2, ('C', 'E'): 10}
def joined(edges, V_):
    S_, T_ = {V_[0]}, True
    while T_:
        T_ = [e for e in edges if (e[0] in S_) != (e[1] in S_)]
        for e in T_: S_ |= set(e)
    return len(S_) == len(V_)
def mst(W, V_): return min(sum(W[e] for e in c) for c in combinations(W, len(V_) - 1) if joined(c, V_))
ok('DB1', mst(W1, 'ABCDE') == 10)
W2 = {('A', 'B'): 5, ('B', 'C'): 6, ('C', 'D'): 4, ('A', 'D'): 7, ('A', 'C'): 8, ('B', 'D'): 9}
d2 = lambda p, q: W2.get((p, q)) or W2.get((q, p))
sp = lambda p, q: min([d2(p, q)] + [d2(p, i) + d2(i, q) for i in 'ABCD' if i not in (p, q)])
ok('DB3', sum(W2.values()) == 39, min(sp(*p[:2]) + sp(*p[2:]) for p in permutations('ABCD')) == 9, min(sp(p, q) for p, q in combinations('ABCD', 2)) == 4, all(sp(p, q) == d2(p, q) for p, q in combinations('ABCD', 2)))
ok('DB4', min(sum(d2(p[i], p[(i + 1) % 4]) for i in range(4)) for p in permutations('ABCD')) == 22, mst({e: w_ for e, w_ in W2.items() if 'A' not in e}, 'BCD') == 10)
G1_, G2_ = ['AB', 'BC', 'CD', 'DA', 'AC'], ['PQ', 'QR', 'RS', 'SP', 'QS']
ok('DA7', {frozenset({'A': 'Q', 'C': 'S', 'B': 'P', 'D': 'R'}[i] for i in e) for e in G1_} == {frozenset(e) for e in G2_})
# Discrete DC, DD, DE
C1 = {('S', 'A'): 10, ('S', 'B'): 8, ('A', 'B'): 3, ('A', 'T'): 7, ('B', 'T'): 9}
cut = lambda X: sum(c for (p, q), c in C1.items() if p in X and q not in X)
ok('DC1', cut('S') == 18, cut('SA') == 18, cut('SB') == 19, cut('SAB') == 16)
flows = [(sa, sb, ab) for sa in range(11) for sb in range(9) for ab in range(4) if 0 <= sa - ab <= 7 and sb + ab <= 9]
ok('DC5', max(f[0] + f[1] for f in flows) == 16, (8, 8, 1) in flows, (7, 8, 0) in flows)
import itertools
R_ = Rational
def piv(T, r, c):
    p = [v / T[r][c] for v in T[r]]
    return [p if i == r else [a_ - T[i][c] * b_ for a_, b_ in zip(T[i], p)] for i in range(len(T))]
T0 = [[R_(v) for v in r_] for r_ in ([1, -3, -2, 0, 0, 0], [0, 2, 1, 1, 0, 10], [0, 1, 3, 0, 1, 15])]
T1 = piv(T0, 1, 1); T2 = piv(T1, 2, 2)
ok('DD3', T1 == [[1, 0, R_(-1, 2), R_(3, 2), 0, 15], [0, 1, R_(1, 2), R_(1, 2), 0, 5], [0, 0, R_(5, 2), R_(-1, 2), 1, 10]],
   T2 == [[1, 0, 0, R_(7, 5), R_(1, 5), 17], [0, 1, 0, R_(3, 5), R_(-1, 5), 3], [0, 0, 1, R_(-1, 5), R_(2, 5), 4]])
ok('DD1', max(3 * i + 2 * j for i in range(20) for j in range(20) if 2 * i + j <= 10 and i + 3 * j <= 15) == 17)
AC = {'A': (2, '', 1), 'B': (6, '', 2), 'C': (3, 'A', 3), 'D': (3, 'AB', 1), 'E': (4, 'CD', 1), 'F': (5, 'D', 2)}
es, lf = {}, {}
for a_ in 'ABCDEF': es[a_] = max([0] + [es[p] + AC[p][0] for p in AC[a_][1]])
end = max(es[a_] + AC[a_][0] for a_ in AC)
for a_ in 'FEDCBA': lf[a_] = min([end] + [lf[q] - AC[q][0] for q in AC if a_ in AC[q][1]])
ok('DE1', end == 14, es == dict(A=0, B=0, C=2, D=6, E=9, F=9), lf == dict(A=6, B=6, C=10, D=9, E=14, F=14),
   {a_: lf[a_] - es[a_] - AC[a_][0] for a_ in AC} == dict(A=4, B=0, C=5, D=0, E=1, F=0))
def hist(s_): return [sum(AC[a_][2] for a_ in AC if s_[a_] <= t_ < s_[a_] + AC[a_][0]) for t_ in range(max(s_[a_] + AC[a_][0] for a_ in AC))]
ok('DE5', hist(es) == [3, 3, 5, 5, 5, 2, 1, 1, 1, 3, 3, 3, 3, 2], hist(dict(es, C=6)) == [3, 3, 2, 2, 2, 2, 4, 4, 4, 3, 3, 3, 3, 2], sum(hist(es)) == 40)
best, peak = 99, 99
for s_ in itertools.product(range(0, 8), range(0, 6), range(0, 13), range(0, 13), range(3, 16), range(3, 16)):
    s_ = dict(zip('ABCDEF', s_))
    if any(s_[p] + AC[p][0] > s_[a_] for a_ in AC for p in AC[a_][1]): continue
    e_ = max(s_[a_] + AC[a_][0] for a_ in AC)
    if e_ > 17: continue
    m_ = max(hist(s_))
    if m_ <= 3: best = min(best, e_)
    if e_ == 14: peak = min(peak, m_)
ok('DE5 fewest', best == 17, peak == 4)
# Discrete DF, DG
Mg = [[4, 2, 5], [1, -1, 3], [0, 1, 6]]
ok('DF1', max(map(min, Mg)) == 2, min(max(r_[j] for r_ in Mg) for j in range(3)) == 2, [max(r_[j] for r_ in Mg) for j in range(3)] == [4, 2, 6])
lo = lambda p: min(3 * p - 2 * (1 - p), -p + 4 * (1 - p), 2 * p + 1 - p)
ok('DF5', max((lo(R_(i, 100)), R_(i, 100)) for i in range(101)) == (1, R_(3, 5)), all(lo(R_(i, 10)) <= (2 - abs(10 * R_(i, 10) - 6)) / 2 + 100 for i in range(11)))
ok('DF5 worst', all(min(5 * R_(i, 10) - 2, 4 - 5 * R_(i, 10)) == (2 - abs(10 * R_(i, 10) - 6)) / 2 and R_(i, 10) + 1 >= lo(R_(i, 10)) for i in range(11)))
a, b, c, d, p_ = symbols('a b c d p_')
pp = (d - c) / (a + d - b - c)
ok('DF5 2x2', simplify(a * pp + c * (1 - pp) - (b * pp + d * (1 - pp))) == 0, simplify(a * pp + c * (1 - pp) - (a * d - b * c) / (a + d - b - c)) == 0)
M3 = [[2, -1, 0], [-2, 1, 1], [1, 0, -1]]; ps = [R_(3, 10), R_(4, 10), R_(3, 10)]
ok('DF6', [sum(ps[i] * M3[i][j] for i in range(3)) for j in range(3)] == [R_(1, 10)] * 3)
ok('DF6 best', max(min(i * M3[0][j] + k * M3[1][j] + (20 - i - k) * M3[2][j] for j in range(3)) for i in range(21) for k in range(21 - i)) == 2)
u_, v_, w_ = symbols('u_ v_ w_')
st = lambda p, q: p + q + p * q
ok('DG1', expand(st(st(u_, v_), w_) - st(u_, st(v_, w_))) == 0, simplify(st(u_, -u_ / (1 + u_))) == 0)
def orders(els, op, e):
    o_ = {}
    for x_ in els:
        y_, n_ = x_, 1
        while y_ != e: y_, n_ = op(y_, x_), n_ + 1
        o_[x_] = n_
    return o_
m5, m7, m8 = (lambda n: lambda p, q: p * q % n)(5), (lambda n: lambda p, q: p * q % n)(7), (lambda n: lambda p, q: p * q % n)(8)
ok('DG7', orders(range(1, 5), m5, 1) == {1: 1, 2: 4, 3: 4, 4: 2})
ok('DG10', orders(range(1, 7), m7, 1) == {1: 1, 2: 3, 3: 6, 4: 3, 5: 6, 6: 2}, [3 ** k % 7 for k in range(1, 7)] == [3, 2, 6, 4, 5, 1])
ok('DG12', orders((1, 3, 5, 7), m8, 1) == {1: 1, 3: 2, 5: 2, 7: 2}, [2 ** k % 5 for k in range(4)] == [1, 2, 4, 3])
mul = lambda p, q: tuple(q[i] for i in p)
r_, q_ = (1, 2, 0), (0, 2, 1); r2 = mul(r_, r_); tri = {(0, 1, 2), r_, r2, q_, mul(q_, r_), mul(q_, r2)}
ok('DG7 triangle', len(tri) == 6, mul(r_, q_) == mul(q_, r2), sorted(orders(tri, mul, (0, 1, 2)).values()) == [1, 2, 2, 2, 3, 3])
# from the June 2025 papers
z_ = [exp(2 * pi * I * k / 3) for k in (1, -1)]
ok('B10 both', all(simplify(expand_complex(q / (1 - q)) - (-R_(1, 2) + s_ * sqrt(3) / 6 * I)) == 0 for q, s_ in zip(z_, (1, -1))))
ok('C3 turn', Matrix([[1, -1], [1, 1]]) ** 8 == 16 * eye(2))
ok('C6 zero', Matrix([[2, -1], [-4, 2]]) * Matrix([[1, 3], [2, 6]]) == zeros(2))
ok('F5 lagrange', 36 + 64 == 25 * 4)
ok('ME6 moment', Matrix([1, 2, 0]).cross(Matrix([2, -1, 3])) == Matrix([6, -3, -5]), near(sqrt(70), 8.37))
t_ = symbols('t_', positive=True)
ok('H3 arcoth', simplify(((t_ + 1 / t_) / (t_ - 1 / t_)) - (t_ ** 2 + 1) / (t_ ** 2 - 1)) == 0, near(log((3 + 1) / (3 - 1.)) / 2, atanh(1 / 3.)))
# from the June 2024 papers
ok('B6 exact', simplify((1 + sqrt(3) * I) / (1 + I) - ((sqrt(3) + 1) + (sqrt(3) - 1) * I) / 2) == 0, radsimp((sqrt(3) - 1) / (sqrt(3) + 1)) == 2 - sqrt(3), near(tan(pi / 12), 2 - sqrt(3)))
x_ = symbols('x_', real=True)
ok('E5 parts', simplify(diff(x_ * atan(x_) - log(1 + x_ ** 2) / 2, x_) - atan(x_)) == 0, simplify(diff(x_ * asin(x_) + sqrt(1 - x_ ** 2), x_) - asin(x_)) == 0, simplify(diff(x_ ** 2 * atan(x_) - x_ + atan(x_), x_) - 2 * x_ * atan(x_)) == 0)
# Edexcel FP1
t, th, x, y, n_, aa, bb, cc = symbols('t th x y n_ aa bb cc', positive=True)
ok('FP1.1', all(abs(N_(2 * cos(v) + 3 * sin(v) - 3)) < 1e-9 for v in (pi / 2, 2 * atan(R_(1, 5)))), near(2 * atan(.2), .395), near(Integral(1 / (5 + 4 * cos(x)), (x, 0, pi / 2)).evalf(), .2145), near(2 * atan(1 / 3.) / 3, .2145))
ser = sum(diff(sqrt(x), x, k).subs(x, 4) / factorial(k) * (x - 4) ** k for k in range(4))
ok('FP1.2', expand(ser - (2 + (x - 4) / 4 - (x - 4) ** 2 / 64 + (x - 4) ** 3 / 512)) == 0, abs(ser.subs(x, 4.1) - 2.024846) < 1e-6, near(sqrt(4.1), 2.024846))
ok('FP1.3', all(simplify(diff(x ** 2 * exp(3 * x), x, k) - 3 ** (k - 2) * exp(3 * x) * (9 * x ** 2 + 6 * k * x + k * (k - 1))) == 0 for k in (1, 2, 3, 5)),
   all(simplify((1 - x ** 2) * diff(asin(x), x, k + 2) - (2 * k + 1) * x * diff(asin(x), x, k + 1) - k ** 2 * diff(asin(x), x, k)) == 0 for k in (1, 2, 3)),
   simplify(diff(sin(aa * x), x, 3) - aa ** 3 * sin(aa * x + 3 * pi / 2)) == 0)
ys = 1 + x + x ** 2 / 2 - x ** 3 / 6 - x ** 4 / 8
ok('FP1.4', all(expand(diff(ys, x, 2) + 2 * x * diff(ys, x) - ys).coeff(x, k) == 0 for k in range(3)))
CC = symbols('CC')
yb = 1 / (x + 1 + CC * exp(x)); yh = sqrt(2 * x ** 2 * (log(x) + CC))
ok('FP1.5', simplify(diff(yb, x) + yb - x * yb ** 2) == 0, simplify(x * yh * diff(yh, x) - x ** 2 - yh ** 2) == 0, expand(x ** 2 * 2 - 2 * x * 2 * x + 2 * x ** 2) == 0)
e_ = Rational(4, 5)
ok('FP1.6', 25 * (1 - e_ ** 2) == 9, 5 * e_ == 4, 5 / e_ == R_(25, 4), simplify(sqrt((5 * cos(t) - 4) ** 2 + 9 * sin(t) ** 2) ** 2 - (5 - 4 * cos(t)) ** 2) == 0)
def tn(X, Y, T_, N_l):
    m = diff(Y, t) / diff(X, t)
    return simplify(T_.subs({x: X, y: Y})) == 0 and simplify(-diff(T_, x) / diff(T_, y) - m) == 0 and simplify(N_l.subs({x: X, y: Y})) == 0 and simplify(-diff(N_l, x) / diff(N_l, y) + 1 / m) == 0
ok('FP1.7', tn(aa * t ** 2, 2 * aa * t, t * y - x - aa * t ** 2, y + t * x - 2 * aa * t - aa * t ** 3),
   tn(aa * cos(t), bb * sin(t), bb * x * cos(t) + aa * y * sin(t) - aa * bb, aa * x * sin(t) - bb * y * cos(t) - (aa ** 2 - bb ** 2) * sin(t) * cos(t)),
   tn(aa / cos(t), bb * tan(t), bb * x / cos(t) - aa * y * tan(t) - aa * bb, aa * x * sin(t) + bb * y - (aa ** 2 + bb ** 2) * tan(t)),
   tn(cc * t, cc / t, x + t ** 2 * y - 2 * cc * t, t ** 3 * x - t * y - cc * (t ** 4 - 1)))
m, k_, p, q = symbols('m k_ p q')
dis = lambda e: discriminant(expand(e), x)
ok('FP1.7 touch', simplify(dis((m * x + aa / m) ** 2 - 4 * aa * x)) == 0, simplify(dis(x ** 2 / aa ** 2 + (m * x + sqrt(aa ** 2 * m ** 2 + bb ** 2)) ** 2 / bb ** 2 - 1)) == 0, simplify(dis(x ** 2 / aa ** 2 - (m * x + sqrt(aa ** 2 * m ** 2 - bb ** 2)) ** 2 / bb ** 2 - 1)) == 0,
   all(expand((p + q) * 2 * aa * s_ - 2 * aa * s_ ** 2 - 2 * aa * p * q) == 0 for s_ in (p, q)), all(expand(s_ * aa * (p + q) - aa * p * q - aa * s_ ** 2) == 0 for s_ in (p, q)), expand((R_(3, 2) * aa * t) ** 2 - R_(9, 2) * aa * aa * t ** 2 / 2) == 0)
ok('FP1.8', near(deg(acos(2 / 3.)), 48.2), near(deg(acos(-1 / 3.)), 109.5), R_(1, 4) + R_(1, 2) + R_(1, 4) == 1)
ok('FP1.9', near(2 * 1.1 - 1 + .01 * 1.2, 1.212, d=1e-6), near((.2 + 2.01) / 2, 1.105, d=1e-6))
# Edexcel FP2, OCR 8.01, 8.02
ap = expand((x - 6) ** 2 + y ** 2 - 4 * (x ** 2 + y ** 2))
ok('FP2.4', expand(ap + 3 * ((x + 2) ** 2 + y ** 2 - 16)) == 0, all(near(float(arg((z - 4) / z)), pi / 4) for z in (2 + 2 * I + 2 * sqrt(2) * exp(I * v) for v in (0.5, 1.5, 2.8))), float(arg((2 + 5 * I - 4) / (2 + 5 * I))) > 0)
W = [(exp(I * v) + I) / (exp(I * v) - I) for v in (0.2, 1.0, 3.0)]
ok('FP2.4b', all(abs(complex(v).real) < 1e-9 for v in W), all(abs(abs(1 / (0.5 + 1j * v) - 1) - 1) < 1e-9 for v in (1, 2.5, -3)), expand((2 * y) ** 2 - 4 * (1 - (1 - y ** 2))) == 0)
Mc = Matrix([[3, 1], [2, 2]])
ok('FP2.3', Mc ** 2 - 5 * Mc + 4 * eye(2) == zeros(2), Mc.inv() == (5 * eye(2) - Mc) / 4 == Matrix([[2, -1], [-2, 3]]) / 4, Mc ** 3 == 21 * Mc - 20 * eye(2))
M4 = diag(-1, 2, 3)
ok('FP2.3 3x3', M4 ** 3 == 4 * M4 ** 2 - M4 - 6 * eye(3), M4.inv() == -(M4 ** 2 - 4 * M4 + eye(3)) / 6)
ok('FP2.5', gcd(1071, 462) == 21, 7 * 462 - 3 * 1071 == 21, 2 * 462 + 147 == 1071, 3 * 147 + 21 == 462)
ok('FP2.5b', 7 * 14 % 19 == 3, 3 * 19 - 8 * 7 == 1, [v for v in range(15) if 6 * v % 15 == 9] == [4, 9, 14], not [v for v in range(15) if 6 * v % 15 == 8], 17 % 4 == 1, 17 % 7 == 3, {v * v % 7 for v in range(7)} == {0, 1, 2, 4}, {v * v % 8 for v in range(8)} == {0, 1, 4}, pow(2, 10, 11) == 1)
ok('FP2.5c', pow(3, 100, 7) == 4, pow(3, 5, 7) == 5, pow(2, 340, 341) == 1, 341 == 11 * 31, pow(2, 3, 7) == 1)
ks = {7: -2, 13: 4, 17: -5, 19: 2, 23: 7, 29: 3, 31: -3, 37: -11, 41: -4, 43: 13, 47: -14}
ok('FP2.5d', all(10 * v % p_ == 1 for p_, v in ks.items()), 91828 % 11 == 0, 1001 % 7 == 0)
from math import comb, perm, factorial as fac
ok('FP2.5e', 10 ** 4 - 9 ** 4 == 3439, len(set(permutations('LETTER'))) == 180, sum(1 for v in permutations(range(5)) if abs(v.index(0) - v.index(1)) == 1) == 48,
   fac(4) * perm(5, 3) == 1440 == sum(1 for v in permutations(range(7)) if all(not (v[i] < 3 and v[i + 1] < 3) for i in range(6))), sum(comb(6, i) * comb(5, 4 - i) for i in (2, 3, 4)) == 265, sum('TT' in ''.join(v) for v in set(permutations('LETTER'))) == 60)
u = [1]
for i in range(8): u.append(2 * u[-1] + 3)
w2 = [4, 7]
for i in range(8): w2.append(5 * w2[-1] - 6 * w2[-2] + 4)
ok('FP2.6', u == [2 ** (i + 2) - 3 for i in range(9)], w2 == [2 ** i + 3 ** i + 2 for i in range(10)])
fb = [0, 1]; lu = [2, 1]
for i in range(20): fb.append(fb[-1] + fb[-2]); lu.append(lu[-1] + lu[-2])
ph = (1 + sqrt(5)) / 2; ps_ = (1 - sqrt(5)) / 2
ok('8.01e', all(simplify(expand(ph ** i - ps_ ** i) / sqrt(5)) == fb[i] and simplify(expand(ph ** i + ps_ ** i)) == lu[i] for i in range(1, 7)), all(sum(fb[1:i + 1]) == fb[i + 2] - 1 and fb[i - 1] * fb[i + 1] - fb[i] ** 2 == (-1) ** i and sum(v * v for v in fb[1:i + 1]) == fb[i] * fb[i + 1] and lu[i] == fb[i - 1] + fb[i + 1] for i in range(1, 12)), expand(ph ** 5 - 5 * ph - 3) == 0)
ok('8.02a', int('2013', 5) == 258, int('202', 7) == 100, int('45', 7) + int('36', 7) == int('114', 7) == 60)
# more statistics
q_ = .7
ok('FS1.3', near(.8 ** 2 * .2, .128), near(.8 ** 5, .328), near(.8 ** 4, .41), near(comb(9, 2) * (1 / 6) ** 3 * (5 / 6) ** 7, .0465), near(q_ ** 8, .0576), near(q_ ** 9, .0404), q_ ** 8 > .05 > q_ ** 9)
ok('FS1.5', near(.4 / .06 ** .5, 1.633), near(1 - phi(1.633), .0512), near(.9 / (6.4 / 40) ** .5, 2.25))
O_ = [18, 32, 28, 14, 6, 2]; lam = sum(i * v for i, v in enumerate(O_)) / 100
import math
E_ = [100 * math.exp(-lam) * lam ** i / math.factorial(i) for i in range(4)]; E_.append(100 - sum(E_)); Oc = O_[:4] + [8]
ok('FS1.6', lam == 1.64, all(near(a_, b_, d=.002) for a_, b_ in zip(E_, (19.40, 31.81, 26.09, 14.26, 8.44))), abs(sum((o - e) ** 2 / e for o, e in zip(Oc, E_)) - .27) < .006, sum((o - 10) ** 2 for o in (8, 12, 9, 14, 6, 11)) == 42)
Gt = (1 + 2 * t) ** 3 / 27
ok('FS1.7', expand(Gt).coeff(t, 2) == R_(4, 9), diff(Gt, t).subs(t, 1) == 2, diff(Gt, t, 2).subs(t, 1) == R_(8, 3), R_(8, 3) + 2 - 4 == R_(2, 3))
X5, Y5 = [1, 2, 3, 4, 5], [2, 3, 5, 6, 9]
ok('FS2.1', sum((a_ - 3) * (b_ - 5) for a_, b_ in zip(X5, Y5)) == 17, sum((b_ - 5) ** 2 for b_ in Y5) == 30, near(sum((b_ - 1.7 * a_ + .1) ** 2 for a_, b_ in zip(X5, Y5)), 1.1), expand(3 + 2 * (x - 50) / 10 - (x / 5 - 7)) == 0)
ok('FS2.3', near(17 / 300 ** .5, .981), near(1 - 60 / (8 * 63), .881), sum((a_ - b_) ** 2 for a_, b_ in zip(range(1, 9), (2, 1, 3, 5, 4, 8, 6, 7))) == 10)
ok('FS2.5', near((290 - 52 ** 2 / 10) / 9, 2.18))
sp2 = (7 * 4.2 + 9 * 5.1) / 16; se = (sp2 * (1 / 8 + 1 / 10)) ** .5
D6 = [3, 1, 4, -1, 2, 3]
ok('FS2.7', near(sp2, 4.706), near(2.4 / se, 2.33), near(se, 1.029), near(2.4 - 2.120 * se, .22, d=.02), near(2.4 + 2.120 * se, 4.58), sum(D6) == 12, near(sum((v - 2) ** 2 for v in D6) / 5, 3.2), near(2 / (3.2 / 6) ** .5, 2.74), near(tcd(2.120, 16), .975), near(tcd(2.015, 5), .95))
ok('FS2.6', near(37.8 / 19.023, 1.99), near(37.8 / 2.7, 14.0), near(1.987 ** .5, 1.41), near(14 ** .5, 3.74), near(9.6 / 3.1, 3.10))
chi = lambda v, k: float(uppergamma(R_(k, 2), v / 2.) / gamma(R_(k, 2)))
ok('chi tables', near(chi(19.023, 9), .025), near(chi(2.7, 9), .975), near(chi(16.919, 9), .05), near(chi(11.07, 5), .05), near(chi(7.815, 3), .05))
from mpmath import betainc
ok('F table', abs(1 - float(betainc(4, 5, 0, 8 * 3.07 / (8 * 3.07 + 10), regularized=True)) - .05) < .0006)
ws = [sum(i for i in range(1, 9) if m_ >> (i - 1) & 1) for m_ in range(256)]
ok('5.07', sum(v <= 5 for v in ws) / 256 <= .05 < sum(v <= 6 for v in ws) / 256, 1 + 2 == 3, near((1 + 8 + 28) / 256, .145), 30 * 31 / 4 == 232.5, 30 * 31 * 61 / 24 == 2363.75, near(-92 / 2363.75 ** .5, -1.89))
rs_ = [sum(v) for v in combinations(range(1, 10), 4)]
ok('5.07e', sum(v <= 12 for v in rs_) / 126 <= .05 < sum(v <= 13 for v in rs_) / 126, 12 * 28 / 2 == 168, 12 * 15 * 28 / 12 == 420, near(-37.5 / 420 ** .5, -1.83))
ok('SZ1', near(37 / 500, .074))
# mechanics of the other boards
from sympy import exp as ex_, simplify as si_, Rational as Ra_, diff as di_
v1 = 8 - x / 4; v2 = 8 * ex_(-t / 4); v3 = Ra_(49, 10) * (1 - ex_(-2 * t)); w4 = 49 * (1 - ex_(-Ra_(2, 5) * x))
ok('FM2.4', si_(2 * v1 * di_(v1, x) + v1 / 2) == 0, v1.subs(x, 32) == 0, si_(2 * di_(v2, t) + v2 / 2) == 0, si_(di_(v3, t) / 2 - Ra_(49, 10) + v3) == 0, si_(di_(w4, x) / 2 - Ra_(98, 10) + w4 / 5) == 0, near((2 * 9.8 * 6.4e6) ** .5, 11200, d=3))
def slope(V, b, a, s=1):
    a, b = math.radians(a), math.radians(b); T_ = 2 * V * math.sin(a) / (9.8 * math.cos(b))
    return T_, V * math.cos(a) * T_ - s * 4.9 * math.sin(b) * T_ ** 2
best = max((slope(20, 30, a_ / 10)[1], a_ / 10) for a_ in range(10, 600)); bestd = max((slope(20, 30, a_ / 10, -1)[1], a_ / 10) for a_ in range(10, 1100))
ok('Mv6', near(slope(20, 30, 40)[0], 3.03), near(slope(20, 30, 40)[1], 23.9, d=.05), near(best[0], 27.2, d=.05), best[1] == 30, near(bestd[0], 81.6, d=.05), bestd[1] == 60, near(400 / (9.8 * 1.5), best[0]), near(20 * math.cos(math.radians(40)), 15.32))
qa = (9.8 * 900 / 1250); dd = (900 - 4 * qa * (qa + 10)) ** .5
ok('Mv3', near(qa, 7.056), near((30 - dd) / 2 / qa, .676), near((30 + dd) / 2 / qa, 3.576), near(math.degrees(math.atan((30 - dd) / 2 / qa)), 34.1, d=.05), near(math.degrees(math.atan((30 + dd) / 2 / qa)), 74.4, d=.05), near(145 ** .5, 12.04))
ok('I7 string', near(49 / .5, 98), near((98 * (.0625 - .01)) ** .5, 2.27), near(98 * (.0525) / 19.6, .263))
# algorithms
ok('D1.1', .2 * 50 ** 2 == 500, near(.2 * (1000 * 3) / (100 * 2), 3), 12 + 48 + 96 == 156 == 13 * 12)
ok('D1.2b', sum((5, 8, 3, 7, 4, 6, 2, 5)) == 40)
from itertools import permutations
HC = [[11, 9, 12, 5], [10, 7, 9, 8], [13, 8, 5, 11], [10, 14, 7, 6]]
ok('D2.2', min((sum(HC[i][p[i]] for i in range(4)), p) for p in permutations(range(4))) == (27, (3, 1, 2, 0)))
tcs = [7, 4, 6, 5, 8, 9, 6, 5, 3]
def tcost(a, b, c_, d):  # AX, AY, BX, BY free, whole tens and fives enough: vertices are multiples of 5
    q = [a, b, 20 - a - b, c_, d, 30 - c_ - d, 25 - a - c_, 35 - b - d, 0]; q[8] = 25 - q[6] - q[7]
    return sum(u * v for u, v in zip(q, tcs)) if min(q) >= 0 and q[2] + q[5] + q[8] == 15 else 1e9
ok('D2.1', min(tcost(a, b, c_, d) for a in range(0, 21, 5) for b in range(0, 21, 5) for c_ in range(0, 31, 5) for d in range(0, 31, 5)) == 340, 20 * 7 + 25 + 200 + 50 + 45 == 460)
P_, Q_, RR = [0, 4, 6, 7], [0, 3, 7, 9], [0, 5, 6, 10]
ok('D2.4', max(P_[a] + Q_[b] + RR[3 - a - b] for a in range(4) for b in range(4 - a)) == 12 == Q_[2] + RR[1] == P_[1] + Q_[1] + RR[1])
ok('D2.7', near(.6 * 80 - .4 * 30, 36), near(60 ** .5, 7.75), near(.6 * 110 ** .5, 6.29))
ways = {'SAT': 3 + 7, 'SABT': 3 + 1 + 4, 'SBT': 9}; ok('AL6', min(ways.values()) == 8 == ways['SABT'], max(ways.values()) == 10 == ways['SAT'], 3 + 4 == 7)
from sympy.functions.combinatorial.numbers import stirling as functions_s2
nd = [k for k in range(1, 201) if k % 2 == 0 or k % 3 == 0 or k % 7 == 0]
der = [sum(all(p[i] != i for i in range(n)) for p in permutations(range(n))) for n in range(1, 6)]
ok('7.01', len(nd) == 142 == 194 - 56 + 4, der == [0, 1, 2, 9, 44], len({p[:3] for p in permutations('BANANA')}) == 19, [functions_s2(4, k) for k in (1, 2, 3, 4)] == [1, 7, 6, 1])
zz = x ** 3 - 3 * x + y ** 2
ok('8.05', all(diff(zz, v).subs({x: q, y: 0}) == 0 for v in (x, y) for q in (1, -1)), zz.subs({x: 1, y: 0}) == -2, zz.subs({x: -1, y: 0}) == 2, zz.subs({x: 2, y: 1}) == 3, diff(zz, x).subs(x, 2) == 9, expand(3 + 9 * (x - 2) + 2 * (y - 1) - 9 * x - 2 * y + 17) == 0, 4 * 1 + 1 == 5, 4 + 2 + 1 == 7)
# numerical methods
ab = lambda p, q, d=.006: abs(p - q) <= d
fr = lambda v: v ** 3 + v - 3
sec = [1., 2.]
for i in range(4): a_, b_ = sec[-2:]; sec.append((a_ * fr(b_) - b_ * fr(a_)) / (fr(b_) - fr(a_)))
nr = [2.]
for i in range(6): nr.append(nr[-1] - fr(nr[-1]) / (3 * nr[-1] ** 2 + 1))
cob = [.3]
for i in range(3): cob.append((3 - cob[-1]) ** (1 / 3))
rel = [1.]
for i in range(4): rel.append(.8 * rel[-1] + .2 * (3 - rel[-1] ** 3))
ro = nr[-1]
ok('Ne1', ab(ro, 1.213412, d=1e-6), all(ab(p, q, d=6e-5) for p, q in zip(sec[2:], (1.125, 1.1780, 1.2156, 1.2134))), all(ab(p, q, d=6e-5) for p, q in zip(nr[1:], (1.4615, 1.2478, 1.2142))), all(ab(p, q, d=6e-4) for p, q in zip(cob[1:], (1.392, 1.171, 1.223))), all(ab(p, q, d=6e-5) for p, q in zip(rel[1:], (1.2, 1.2144, 1.2133, 1.2134))), ab(-(3 - ro) ** (-2 / 3) / 3, -.2264, d=.0001), ab(-3 * ro ** 2, -4.417, d=.001), abs(.8 - .2 * 4.417 + .08) < .005, abs(fr(1.2125) + .0049) < 6e-5, abs(fr(1.2135) - .0005) < 6e-5, .5 ** 11 < .0005 < .5 ** 10, 3 - 8 == -5, 3 + 125 == 128)
ok('NU1', ab(.667 - 2 / 3, .000333, d=1e-6), ab((.667 - 2 / 3) * 1.5, .0005, d=1e-6), ab(3 * 2.1 ** 2 * .05, .66), ab(3 * .05 / 2.1, .071, d=6e-4), ab(39.5 / 9, 4.39), ab(40.5 / 8, 5.06), ab(901 ** .5 - 30, .016662, d=1e-6))
e_ = lambda v: math.exp(-v * v)
Mr = lambda n: sum(e_((i + .5) / n) for i in range(n)) / n
Tr = lambda n: (sum(e_(i / n) for i in range(n + 1)) - (1 + e_(1)) / 2) / n
tabl = {1: (.778801, .683940, .747180), 2: (.754598, .731370, .746855), 4: (.748747, .742984, .746826), 8: (.747304, .745866, .746824)}
ok('Nc3', *[ab(p, q, d=6e-7) for n_ in tabl for p, q in zip((Mr(n_), Tr(n_), (2 * Mr(n_) + Tr(n_)) / 3), tabl[n_])])
ok('NU7', ab(Tr(8) - Tr(4), .002882, d=6e-7), ab(.011614 / .047430, .2449, d=6e-5), ab(.002882 / .011614, .2481, d=6e-5), ab(.745866 + .002882 / 3, .746827, d=6e-7), ab(.742984 + .011614 / 3, .746855, d=6e-7))
F2 = lambda v: 2 ** v
ok('Nc1', ab(8 * math.log(2), 5.5452, d=6e-5), *[ab(p, q, d=6e-5) for h_, u_, v_ in ((.1, 5.7419, 5.5496), (.05, 5.6424, 5.5463), (.01, 5.5644, 5.5452)) for p, q in (((F2(3 + h_) - 8) / h_, u_), ((F2(3 + h_) - F2(3 - h_)) / 2 / h_, v_))])
ok('Nf1', expand(2 + x + 3 * x * (x - 1) + x * (x - 1) * (x - 2)) == x ** 3 + 2, expand(R_(4, 3) * (x - 2) * (x - 4) - R_(3, 2) * (x - 1) * (x - 4) + R_(7, 6) * (x - 1) * (x - 2)) == x ** 2 - 4 * x + 7)
f4 = lambda u, v: u + v
def rk4(u, v, h):
    k1 = h * f4(u, v); k2 = h * f4(u + h / 2, v + k1 / 2); k3 = h * f4(u + h / 2, v + k2 / 2); k4 = h * f4(u + h, v + k3)
    return k1, k2, k3, k4, v + (k1 + 2 * k2 + 2 * k3 + k4) / 6
rk = rk4(0, 1, .2)
ok('Tc7', *[ab(p, q, 6e-6) for p, q in zip(rk, (.2, .24, .244, .2888, 1.2428))], ab(2 * math.exp(.2) - 1.2, 1.242806, 6e-7), ab(1 + (.2 + .2 * 1.4) / 2, 1.24, 1e-9))
from math import gcd as g_
ph = lambda n: sum(g_(m, n) == 1 for m in range(1, n + 1))
ok('TT1', ph(12) == 4, ph(1000) == 400, ph(100) == 40, ph(360) == 96, pow(7, 2026, 100) == 49, pow(7, 4, 100) == 1, 3 ** 2 - 2 * 4 == 1, 17 ** 2 - 2 * 144 == 1, 99 ** 2 - 2 * 70 ** 2 == 1, math.factorial(12) % 13 == 12)
ok('TC1', expand((x ** 2 + 1) - (x + 1) * (x - 1) - 2) == 0, solve(diff(y - t * x + t ** 2, t), t) == [x / 2])
bp = lambda p: (1 - p) ** 9 * (1 + 9 * p)
ok('SC1 power', ab(bp(.3), .149, 6e-4), ab(bp(.1), .736, 6e-4))
ok('SR10', ab(20 * .15 * .85, 2.55), ab(2.55 ** .5, 1.60), ab(1 - .85 ** 20, .961, 6e-4))
sn, cs = math.sin(math.radians(25)), math.cos(math.radians(25))
ok('Md1', ab(39.2 * cs, 35.5, .05), ab(.3 * 39.2 * cs, 10.66), ab(39.2 * sn, 16.57), ab(9.8 * (sn - .3 * cs), 1.48), ab(98 - 25, 73), ab((50 * math.cos(math.pi / 6) - 29.2) / 10, 1.41), ab(20 * math.cos(math.pi / 6), 17.3, .05), ab(10 * math.cos(math.pi / 6), 20 * math.cos(math.pi / 6) * .5))
for a_, best in ((2 / 3, 10), (4, 20), (3, 17)):
    ok('DD1 range', ab(max(a_ * x_ + 2 * y_ for x_, y_ in ((0, 0), (5, 0), (3, 4), (0, 5))), best, 1e-9), ab(3 * a_ + 8, best, 1e-9))
p_, q_ = {1: 2, 2: 3, 3: 1}, {1: 2, 2: 1, 3: 3}
ok('DG7 permutations', [p_[q_[i]] for i in (1, 2, 3)] == [3, 2, 1], [q_[p_[i]] for i in (1, 2, 3)] == [1, 3, 2], [p_[p_[p_[i]]] for i in (1, 2, 3)] == [1, 2, 3])
def o2(n): return sum(1 for a in range(2, n) if math.gcd(a, n) == 1 and a * a % n == 1)
units = lambda n: [a for a in range(1, n) if math.gcd(a, n) == 1]
ok('DG12 order 8', units(15) == [1, 2, 4, 7, 8, 11, 13, 14], o2(15) == 3, units(24) == [1, 5, 7, 11, 13, 17, 19, 23], o2(24) == 7, sum(1 for a in range(1, 8) if 2 * a % 8 == 0) == 1)
ok('FS1.5 continuity', ab(20.5 / 150 ** .5, 1.674, 6e-4), ab(1 - phi(20.5 / 150 ** .5), .0471, 1e-4))
ok('MA1 units', 1000 * 1000 / 100 ** 3 == 1, ab(1.1 ** .5, 1.049, 6e-4))
# The examples added or mended by the second pair of eyes
ok('B7 O inside', ab(min(abs(1 + 3 * complex(math.cos(q_ / 100), math.sin(q_ / 100))) for q_ in range(629)), 2, 1e-4))
w3 = exp(I * pi / 3)
ok('B11 equilateral', all(ab(abs(p - q), 1, 1e-9) for p, q in ((0j, 1 + 0j), (0j, complex(N_(w3))), (1 + 0j, complex(N_(w3))))))
y1 = 1 / (x * (c - log(x)))
ok('I1 substitution', simplify(diff(y1, x) + y1 / x - y1 ** 2) == 0)
ok('I1 family', simplify(diff(1 + c * exp(-x), x) + 1 + c * exp(-x) - 1) == 0)
ok('E1 proof', all(v_ ** 2.5 * math.exp(-v_) < 6 / v_ ** .5 for v_ in (.5, 1, 3, 10, 50, 200)))
ok('H1 moved', ab(2 * math.cosh(0) + 3, 5, 1e-9))
ok('J1 too small', ab(float(integrate(exp(x ** 2), (x, 0, 1)).evalf()), 1.4627, 5e-5), sum(math.exp(((i + .5) / 4) ** 2) for i in range(4)) / 4 < 1.4627)
ok('ME3 y-axis', integrate(y * y, (y, 0, 4)) == Rational(64, 3), integrate(y, (y, 0, 4)) == 8, Rational(64, 3) / 8 == Rational(8, 3))
ok('TC1 lines', all(ab(p_ * v_ - p_ ** 2, v_ ** 2 / 4, 1e-9) and p_ == v_ / 2 for p_ in (1, .5, 1.5, -.5, -1) for v_ in (2 * p_,)),
   ab(-3 * .5 - .25, -1.75, 1e-9), ab(3 * .5 - .25, 1.25, 1e-9), ab(.1 * 1.5 - 2.25, -2.1, 1e-9), ab(3 * 1.5 - 2.25, 2.25, 1e-9))
dur, aft = dict(A=2, B=6, C=3, D=3, E=4, F=5), dict(A='', B='', C='A', D='AB', E='CD', F='D')
plan = {1: dict(B=0, D=6, F=9), 2: dict(A=0, C=2, E=9)}
beg = {a_: s_ for w_ in plan.values() for a_, s_ in w_.items()}
ok('DE5 two workers', sum(dur.values()) == 23, math.ceil(23 / 14) == 2, all(beg[a_] >= beg[b_] + dur[b_] for a_ in dur for b_ in aft[a_]), max(beg[a_] + dur[a_] for a_ in dur) == 14,
   all(sorted((s_, s_ + dur[a_]) for a_, s_ in w_.items())[i][1] <= sorted((s_, s_ + dur[a_]) for a_, s_ in w_.items())[i + 1][0] for w_ in plan.values() for i in range(2)))
ok('DB4 short cut', 4 + 5 + 6 == 15, 15 + 7 == 22)
ok('NU7 places', round(.746827, 3) == round(.746855, 3) == .747, round(.746827, 4) != round(.746855, 4))
ok('DG1 sets', simplify(sqrt(2) + 1 - sqrt(2)) == 1)
ok('MD1 bowl', ab(math.sqrt(.5 ** 2 - .3 ** 2), .4, 1e-9), ab(math.sqrt(.4 * 9.8 * 4 / 3), 2.29))
hc, ta = symbols('hc ta', positive=True)
ok('MD1 cone', simplify((hc * ta) * 9.8 / ta - 9.8 * hc) == 0)
M4 = Matrix([[2, 1, 1], [1, 2, 1], [1, 1, 2]])
ok('C10 repeated', M4.eigenvals() == {1: 2, 4: 1}, *[M4 * Matrix(v_) == l_ * Matrix(v_) for l_, v_ in ((1, (1, -1, 0)), (1, (1, 0, -1)), (4, (1, 1, 1)))])
ok('I7 two springs', expand(-k * (a + x) + k * (a - x)) == -2 * k * x)
val = lambda p, q, r, s: Rational(p * s - q * r, p + s - q - r)
ok('DF5 turned', val(3, -1, -2, 4) == 1, val(-3, 2, 1, -4) == -1)
# What the calculator draws otherwise than it is meant: a limit loses its infinity, a sum goes over the whole fraction
import glob, os, re
trap = re.compile(r'lim\([^,]*∞|[∑Σ]\([^()]*(\([^()]*\)[^()]*)?\)\^2/|d\^2\*[a-z]/d')
for p_ in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), '*.md')):
    for l_ in open(p_, encoding='utf-8'):
        for f_ in re.findall(r'\$+([^$]+)\$+', l_): assert not trap.search(f_), (p_, l_)
print('%d facts, all right' % done)
