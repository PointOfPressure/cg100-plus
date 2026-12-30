#!/usr/bin/env python3
"""V210WRONG: the wrong answers the nightly search found on 29 December 2026 (222 of 3,393,472 questions, 62 causes) and what else was wrong for
the same reasons. Each class by itself:

0. night     the 62 causes themselves (night29dec.txt), judged as the night judges them
1. touch     a root that only touches 0: areas, trig, inequalities, sinh and cosh
2. flat      |f| = -f, |f| <= f: true on a whole stretch, or at one point
3. rounded   small numbers kept (complex powers, |z|, e^x), with + off too, as CASIO's OS has them
4. pole      an integral over a place where the function goes to infinity: "Diverges" and where, in the six languages; one that has a value has it
5. repeat    3+2sin(pi x/6) >= 5 is x = 3, 15
6. sets      Functions (form): the domain and range from everywhere, not only from between -60 and 60
6b. gone     x^2/x = 0 has no root: what cancels as it is read still has no value there
7. full      the CAS's store full: no number written as another
What is right was worked by hand (and by SymPy where it says so), not taken from CG100+.
    v210wrongtest.py [-v]        (SIM=... another build)"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '.')
os.environ.setdefault('NIGHTLY_SIM', os.environ.get('SIM', '../sim/build/sim'))
import ast
import nightly as N
from nightly_kinds import KINDS
SIM, VERB = os.environ.get('SIM', '../sim/build/sim'), '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, repr(info)[:500] if not ok else ''))
def env(**k):
    e = {a: b for a, b in os.environ.items() if not a.startswith('SIM_') or a == 'SIM_FONT'}
    e.update({a: b for a, b in k.items() if b is not None}); return e
def tidy(s):
    for a, b in ((b'\xe5\xc2', b'^2'), (b'\x90', b'x'), (b'\x87', b'-'), (b'\x99', b'-'), (b'\xb9', b'/'), (b'\xe6O', b'pi'), (b'\x85', b'pi'), (b'\x10', b'<='), (b'\x12', b'>='), (b'\x11', b'<>'), (b'\x86', b'sqrt'), (b'\xe6\x9e', b'inf')): s = s.replace(a, b)
    return s.decode('latin1')
def cas(line, deg=False, lang=None):
    """(the answer as SymPy would write it or as shown, all the text)"""
    r = subprocess.run([SIM, '--cas', line], env=env(SIM_CASTEXT='1', SIM_WORKROWS='1', SIM_WORKASCII='1', SIM_LANG=lang, **{'SIM_DEG' if deg else 'SIM_RAD': '1'}), capture_output=True, timeout=300).stderr
    t = tidy(r)
    m = re.search(r'^    = (.*)$', t, re.M)
    return re.sub(r'(?<![a-z])\((-?[\d.]+)\)', r'\1', m[1]) if m else t.split('\n')[0], t
def form(f, *rest, deg=False, n=38):
    r = subprocess.run([SIM, '--solve', str(n), '0' * 10, f, *(list(rest) + [''] * 5)[:5]], env=env(**{'SIM_DEG' if deg else 'SIM_RAD': '1'}), capture_output=True, timeout=300).stderr
    return tidy(r)

J = []
def C(name, line, want, *has, deg=False, no=(), lang=None):
    def run():
        a, t = cas(line, deg, lang)
        return name + ': ' + line, (want is None or a == want) and all(h in t for h in has) and not any(n in t for n in no), (a, t[-300:])
    J.append(run)

#--- 1. a root that only touches 0
C('sinh and cosh', 'solve(sinh(x)+cosh(x)=0)', 'No Solution')
C('sinh and cosh', 'solve(sinh(x)+cosh(x)=-2)', 'No Solution')
C('sinh and cosh', 'solve(sinh(x)-cosh(x)=4)', 'No Solution')
C('sinh and cosh', 'solve(sinh(x)+cosh(x)=3)', '[log(3)]')
for lo, hi, want in (('0', '360', '[180]'), ('180', '540', '[180,540]'), ('90', '180', '[180]')): C('cos x = -1', 'trigsolve(cos(x)=-1,x,%s,%s)' % (lo, hi), want, deg=True)
C('cos x = -1', 'trigsolve(cos(x)=-1,x,0,2pi)', '[pi]')
C('sin^2 x = 1', 'trigsolve(sin(x)^2=1,x,90,450)', '[90,270,450]', deg=True)
C('sin^2 x = 1', 'trigsolve(sin(x)^2=1,x,0,2pi)', '[((1/2)*pi),((3/2)*pi)]')
C('tan^2 3x = 0', 'trigsolve(tan(3x)^2=0,x,-pi,pi)', '[(-1*pi),((-2/3)*pi),((-1/3)*pi),0,((1/3)*pi),((2/3)*pi),pi]')
#    (twelve roots: finding them filled the store, and the last ones were 0/3)
C('tan^2 3x = 2', 'trigsolve(tan(3x)^2=2,x,0,2pi)', '[((1/3)*atan((2**(1/2)))),(((1/3)*pi)+((-1/3)*atan((2**(1/2))))),(((1/3)*pi)+((1/3)*atan((2**(1/2))))),(((2/3)*pi)+((-1/3)*atan((2**(1/2))))),(((2/3)*pi)+((1/3)*atan((2**(1/2))))),(pi+((-1/3)*atan((2**(1/2))))),(pi+((1/3)*atan((2**(1/2))))),(((4/3)*pi)+((-1/3)*atan((2**(1/2))))),(((4/3)*pi)+((1/3)*atan((2**(1/2))))),(((5/3)*pi)+((-1/3)*atan((2**(1/2))))),(((5/3)*pi)+((1/3)*atan((2**(1/2))))),((2*pi)+((-1/3)*atan((2**(1/2)))))]')
C('tan^2 2x = 5', 'trigsolve(tan(2x)^2=5,x,-pi,2pi)', '[((-1*pi)+((1/2)*atan((5**(1/2))))),(((-1/2)*pi)+((-1/2)*atan((5**(1/2))))),(((-1/2)*pi)+((1/2)*atan((5**(1/2))))),((-1/2)*atan((5**(1/2)))),((1/2)*atan((5**(1/2)))),(((1/2)*pi)+((-1/2)*atan((5**(1/2))))),(((1/2)*pi)+((1/2)*atan((5**(1/2))))),(pi+((-1/2)*atan((5**(1/2))))),(pi+((1/2)*atan((5**(1/2))))),(((3/2)*pi)+((-1/2)*atan((5**(1/2))))),(((3/2)*pi)+((1/2)*atan((5**(1/2))))),((2*pi)+((-1/2)*atan((5**(1/2)))))]')
C('sin^2 x = 0', 'trigsolve(1-cos(2x)=0,x,-pi,pi)', '[(-1*pi),0,pi]')
C('tan^2 2x = 0', 'trigsolve(tan(2x)^2=0,x,0,180)', '[0,90,180]', deg=True)
C('1+cos 2x = 0', 'trigsolve(1+cos(2x)=0,x,0,2pi)', '[((1/2)*pi),((3/2)*pi)]')
C('no crossing at a touch', 'integrate((x-1)^2,x,0,3)', '3', no=('rosses',))
C('crosses at -2, touches at 1', 'integrate((x-1)^2*(x+2),x,-3,3)', '12', 'Crosses the x-axis at x = ~2', '= ((51)/(2))')     # 12 and twice the 27/4 below
C('area with |x|', 'integrate(abs(x)-1,x,-2,2)', '0', '= 2')                                                # two triangles of 1/2 above, 1 below
C('area with x|x|', 'integrate(x*abs(x),x,-2,1)', '(-7/3)', 'Crosses the x-axis at x = 0', '| + ((1)/(3)) = 3')
C('a touch in an inequality', 'solve(sin(x)^2>0,x)', '[0<x<180,180<x<360]', deg=True)
C('a touch in an inequality', 'solve(sin(x)>=1,x)', '[x==90]', deg=True)

#--- 2. |f| and -f
for line, want in (('solve(abs(x-2)=2-x)', '[x<=2]'), ('solve(abs(x^2-4)=4-x^2)', '[-2<=x<=2]'), ('solve(abs(x)+x=0)', '[x<=0]'), ('solve(abs(x)=x+1)', '[(-1/2)]'), ('solve(abs(2x)>x)', '[x<0,x>0]'),
                   ('solve(abs((x+1)^2)<=-(x+1)^2)', '[x==-1]'), ('solve(abs(x-1)<=1-x)', '[x<=1]'), ('solve(abs(x-1)>=x-1)', 'All Real Numbers'), ('solve(abs(x-1)>x-1)', '[x<1]'),
                   ('solve(abs(x)+abs(x-1)<=1)', '[0<=x<=1]'), ('solve(abs(x)<x)', 'No Solution')): C('|f|', line, want)
# roots where several |..| meet: each part between the places where an inside is 0, by its own line
for line, want, has in (('solve(abs(-3x+1)-abs(x+4)-abs(3x)=-3x-3)', '[0,1]', ()), ('solve(abs(-x^2-4x-4)-abs(-x-2)=0)', '[-3,-2,-1]', ()), ('solve(abs(x^2-3x)+abs(x-5)+4=9)', '[0,2,4]', ()), ('solve(abs(-2x^2+2x)-(3x-2)+abs(2x+6)=8)', '[0,(1/2),(3/2)]', ()),
                        ('solve(abs(x)-abs(1-x)=x-1)', '[0,2]', ('The insides are 0 at: {0,1}', 'For 0<=x<=1: x=0', 'For x>=1: ~x+2=0')),
                        ('solve(abs(x^2-4x+3)+abs(-x)-abs(-3x+6)=0)', None, ('{-1,4-', ',3}')), ('solve(abs(x+4)-abs(3x+4)=3)', 'No Solution', ('For x<=~4: 2x-3=0', 'No root in this part'))): C('several |..|', line, want, *has, no=('Critical values',))

#--- 4. poles
for f, lo, hi, t in (('1/x^2', '-1', '1', '1/x^2 is not defined at x=0'), ('1/(x-1)', '0', '3', '1/(x-1) is not defined at x=1'), ('1/(x-1)^2', '0', '1', 'is not defined at x=1'), ('tan(x)', '0', 'pi', 'tan(x) is not defined at x=pi/2'),
                     ('1/(x^2-4x+4)', '0', '3', 'is not defined at x=2'), ('1/(3x+11)^2', '-5', '0', '1/(3x+11)^2 is not defined at x=-11/3'), ('(x^3+2x+1)/(x^2-4x+4)', '0', '3', 'at x=2'), ('1/(x^3-3x^2+3x-1)', '0', '2', 'at x=1')):
    C('diverges', 'integrate(%s,x,%s,%s)' % (f, lo, hi), 'Diverges', t)
for f, lo, hi, w in (('1/sqrt(x)', '0', '1', '2'), ('ln(x)', '0', '1', '-1'), ('1/x^(1/3)', '-1', '8', '(9/2)'), ('1/(x-1)^2', '2', '3', '(1/2)')): C('has a value', 'integrate(%s,x,%s,%s)' % (f, lo, hi), w, no=('Diverges', 'not defined'))
for l, w in (('fr', 'Diverge'), ('es', 'Diverge'), ('pt', 'Diverge'), ('it', 'Diverge'), ('nl', 'Divergeert')):
    p = os.path.join('..', 'lang', l + '.tsv'); T = dict(q.split('\t', 1) for q in open(p, encoding='utf-8').read().split('\n') if '\t' in q)
    J.append(lambda l=l, w=w, T=T: ('diverges, said in ' + l, all(T.get(k, '').count('%s') == n and (w in T[k]) == ('Diverges' in k) for k, n in (('Diverges: %s is not defined at %s', 2), ('Diverges: not defined at %s', 1), ('%s is not defined at %s', 2))), T.get('Diverges: %s is not defined at %s')))

#--- 5. inequalities that repeat, two repeats from 0
for f, want in (('3+2sin(pi*x/6)>=5', '[x==3,x==15]'), ('3+2sin(pi*x/6)<5', '[0<=x<3,3<x<15,15<x<=24]'), ('3+2sin(pi*x/6)<=5', '[0<=x<=24]'), ('3+2sin(pi*x/6)>5', 'No Solution'), ('sin(pi*x)>0', '[0<x<1,2<x<3]'),
                ('sin(pi*x)^2<=0', '[x==0,x==1,x==2,x==3,x==4]'), ('tan(pi*x)<=1', '[0<=x<=0.25,0.5<x<=1.25,1.5<x<=2.25,2.5<x<=3.25,3.5<x<=4]'), ('1/sin(pi*x)>=1', '[0<x<1,2<x<3]'), ('1/(1-cos(pi*x))>=0', '[0<x<2,2<x<4]'),
                ('cos(pi*x)>=1', '[x==0,x==2,x==4]')): C('repeats', 'solve(%s,x)' % f, want)

#--- 6. domain and range
def D(f, dom, ran, *has, no=()):
    def run():
        t = form(f)
        return 'Functions: ' + f, 'Domain: %s\n' % dom in t and 'Range: %s\n' % ran in t and all(h in t for h in has) and not any(n in t for n in no), t[:500]
    J.append(run)
D('1/(9x^2-6x+1)', 'x<>1/3', 'f(x)>0')
D('1/(x-100)', 'x<>100', 'f(x)<>0')
D('(x-100)^2+3', 'all real x', 'f(x)>=3', 'It turns at (100, 3)')
D('sqrt(x^2-10000)', 'x<=-100 or x>=100', 'f(x)>=0')
D('sqrt(5-x^2)', '-sqrt5<=x<=sqrt5', '0<=f(x)<=sqrt5')
D('sqrt(-(3x-1)^2)', 'x=1/3', 'f(x)=0')
D('ln((3x-1)^2)', 'x<>1/3', 'all real values')
D('sqrt(x)-x/100', 'x>=0', 'f(x)<=25', 'It turns at (2500, 25)')
D('x^3-300x^2', 'all real x', 'all real values', 'It turns at (0, 0)', 'It turns at (200, -4000000)')
D('x^4-0.0002x^2', 'all real x', 'f(x)>=-1E-8')
D('x^2-4x+7', 'all real x', 'f(x)>=3', 'It turns at (2, 3)')
D('1/x', 'x<>0', 'f(x)<>0')
J.append(lambda: (lambda t: ('Functions: 1/(1+sin x)', 'Range: f(x)>=0.5\n' in t, t[:400]))(form('1/(1+sin(x))')))
#--- 6b. what cancels as soon as it is read, and has no value somewhere
for line, want, has in (('solve(6/(9-x)+6/(x-9)=9-x)', 'No Solution', ('Reject x=9',)), ('solve((x^2-4)/(x-2)=4)', 'No Solution', ('Reject x=2',)), ('solve(x^2/x=0)', 'No Solution', ('Rejected (undefined): x=0',)),
                        ('solve(1/(x-2)-1/(x-2)=x-2)', 'No Solution', ('A denominator is 0 there: x-2=0',)), ('solve(e^(ln(x))=-3)', 'No Solution', ('ln of 0 or a negative there: x<=0',)), ('solve(sqrt(x)^2=-3)', 'No Solution', ()),
                        ('solve(ln(x)-ln(x)=x+3)', 'No Solution', ()), ('solve(x+1/x=1/x)', 'No Solution', ()), ('solve((x^2-x)/x=0)', '[1]', ('Exactly one solution: x=1',)), ('solve(1/(x-2)=100000000)', '[(200000001/100000000)]', ()),
                        ('solve(x^2/x>=0)', '[x>0]', ()), ('solve(e^(ln(x))<=3)', '[0<x<=3]', ()), ('solve((x-1)^3/(x-1)<=0)', 'No Solution', ()), ('solve(1/x<=1/x)', 'All Real Numbers', ('Where both sides have a value',)),
                        ('solve(sin(pi*x)^2/sin(pi*x)>=0)', '[0<x<1,2<x<3]', ()), ('solve(e^(ln(sin(pi*x)))<=1/2)', None, ('Holds: 0<x<0.1666666667', 'Holds: 0.8333333333<x<1', 'Fails: 1<x<2')),
                        ('trigsolve(sin(x)^2/sin(x)=0,x,0,2pi)', 'No Solution', ()), ('trigsolve(sin(x)cos(x)/cos(x)=1/2,x,0,2pi)', '[((1/6)*pi),((5/6)*pi)]', ()), ('statpts(x^3/x)', 'No Stationary Points', ()),
                        ('fnrange(x^2/x)', '[F0<0,F0>0]', ('Domain: x < 0 or x > 0',)), ('fnrange(e^(ln(x)))', 'F0>0', ('Domain: x > 0',))): C('cancelled', line, want, *has, no=('found numerically',))
C('several |..|', 'solve(abs(x+1)+abs(x+4)=8)', '[(-13/2),(3/2)]', 'For ~4<=x<=~1: ~5<>0', no=('~5=0',))
D('x^2/x', 'x<>0', 'f(x)<>0')
D('e^(ln(x))', 'x>0', 'f(x)>0')
D('sqrt(x)^2', 'x>=0', 'f(x)>=0')

#--- 7. the CAS's store runs full: a number is never written as another one (e^4 was written as 1), and the tangent is there
def T(f, at, *has):
    def run():
        t = form(f, at, n=1).replace('tan\xe5\xca', 'atan').replace('e\xe5\xc4', 'e^4')
        return 'Tangent: %s at x=%s' % (f, at), all(h in t for h in has) and '*1' not in t and 'ERROR' not in t, t[-900:]
    J.append(run)
T('(e^(2x))/(atan(x))', '~2', 'Tangent: Y=-(x)/(5e^4atan(2)^2)-(2x)/(e^4atan(2))-(2)/(5e^4atan(2)^2)-(5)/(e^4atan(2))\n', 'Normal: Y=')
T('(e^(5x))/(atan(x))', '~2', 'Tangent: Y=-(x)/(5e^(10)atan(2)^2)-(5x)/(e^(10)atan(2))-(2)/(5e^(10)atan(2)^2)-(11)/(e^(10)atan(2))\n', 'Normal: Y=')

if __name__ == '__main__':
    with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '4'))) as ex:
        for name, ok, info in ex.map(lambda j: j(), J): check(name, ok, info)
    #--- 0. the night's own questions
    Q = [l.rstrip('\n').split('\t') for l in open('night29dec.txt') if l[0] != '#']
    Q = [(k, ast.literal_eval(p)) for k, p in Q]
    N.standin()
    qs = [KINDS[k].ask(p) for k, p in Q]
    for (k, p), q, (a, end) in zip(Q, qs, N.ask(qs)):
        v = N.judge(k, p, q, a, end)
        check('29 December, %s: %s' % (k, N.typed(q)), v[0] == 'ok', (v, N.said(a, end)))
    #--- 3. small numbers: the same with + off, as CASIO's OS shows them (its answers read off the OS in the emulator)
    small = (('1+.00000000000001i', 1, 1e-14), ('.00000000000001i', 0, 1e-14), ('.00000000000001+i', 1e-14, 1), ('(.0000001+.0000002i)^4', -7e-28, -2.4e-27), ('(.0000001+.0000001i)^2', 0, 2e-14), ('(1+i)^2', 0, 2),
             ('e^(-30)', 9.357622968840175e-14, 0), ('(10^(-8))^2', 1e-16, 0), ('(1+i)/3*3-1-i', 0, 0), ('.0000001^2+.0000001^2i', 1e-14, 1e-14),
             ('((1+3i)/((6+6i)*(-6+2i)))^(5)', None, None), ('abs(((1+3i)/((6+6i)*(-6+2i)))^(5))', 2 ** 0.5 / 1990656, 0))
    for off in (None, '1'):
        r = subprocess.run([SIM, '--eval'], input='@rad\n@abi\n' + ''.join(q[0] + '\n' for q in small), env=env(SIM_RAD='1', SIM_VANILLA=off), capture_output=True, text=True, encoding='latin1', timeout=300).stdout.split('\n')
        for (q, re_, im), l in zip(small, r):
            m = l.split(' | ')
            if re_ is None: w = ((1 + 3j) / ((6 + 6j) * (-6 + 2j))) ** 5; re_, im = w.real, w.imag
            check('small: %s%s' % (q, ' (+ off)' if off else ''), len(m) == 3 and all(abs(float(g) - w) <= 1e-9 * abs(w) + (0 if w else 1e-17 * max(abs(re_), abs(im), 1)) for g, w in zip(m[1:], (re_, im))), l)
    check('the night asks these kinds', all(k in KINDS for k in ('poles', 'modulus', 'waves', 'domains', 'holes')))
    print('passed %d of %d' % (passed, total))
