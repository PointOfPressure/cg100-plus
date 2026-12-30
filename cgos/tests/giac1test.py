#!/usr/bin/env python3
"""GIAC1: giac behind CG100+'s CAS (src/giac_fb.c, REPORT-giac1.md), through ../sim/build/sim-giac: CG100+ with the
host's giac (libgiac-dev) in place of the calculator's (khicas-cg100's giaccore). build.sh makes it with SIM_GIAC.
1. student   where CG100+'s integrate gives up, giac's antiderivative, checked by CG100+ (differentiated back);
             a definite integral's value checked against a numerical one; the Working only with a jump-free F
   solve     a polynomial (number coefficients, degree 3+) CG100+ answers in decimals or not at all: giac's
             real roots, each making it 0, all different, as many as Sturm's sequence counts; none: No Real Roots
   limit     where CG100+ finds no limit: giac's finite exact value, f's values 10^-1..10^-10 from the point
             (both sides where defined; out to 10^10 for infinity) within 1e-5 of it, two in a row
   simplify  where CG100+'s answer is untidy: giac's form with at most 2/3 of its nodes, equal at 8 points;
             never for sin(a number) outside Radian, typed logs or an equation
2. checks    giac's answer is turned away (the old message stays) when it is wrong (SIM_GIAC_FAKE), has a
             function CG100+ hasn't got (erf, Si), a decimal for an exact question, or a jump between the limits
3. same      whatever CG100+ answers itself is answered as before (sim and sim-giac print the same, giac not asked)
4. advanced  giac(...) only in the Advanced tube: giac's commands, CG100+'s letters, 2D answers, giac's digits
5. catalog   giac() is found by the Catalog's search in Advanced only"""
import os, subprocess, sys
from said import Said
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM, SIMG = '../sim/build/sim', '../sim/build/sim-giac'
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

if not os.path.exists(SIMG):
    print('giac1test: no %s (cgos/sim/build.sh with SIM_GIAC=<khicas-cg100 build/light/giaccore> and libgiac-dev)' % SIMG)
    print('passed 0 of 1')
    sys.exit(1)

def env(**kw):
    e = dict(os.environ)
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_DEG', 'SIM_APP', 'SIM_ADVANCED', 'SIM_GIAC_FAKE'): e.pop(k, None)
    e['SIM_RAD'] = '1'
    e.update(kw)
    return e

def cas(cmd, sim=SIMG, **kw):
    p = subprocess.run([sim, '--cas', cmd.encode('latin-1')], capture_output=True, timeout=120,
                       env=env(SIM_WORK='1', SIM_REASON='1', SIM_CASTEXT='1', SIM_GIACLOG='1', **kw))
    return p.stderr.decode('latin-1')

def answer(out):
    return '\n'.join(l for l in out.splitlines() if not l.startswith('GIAC'))

# 1. Student: answers giac adds (CG100+ alone: "No exact integral")
STUDENT = [  # (name, command, words in the answer, words not in it)
    ('x/(Ax+B): the one gap of 433k checks', 'integrate(x/(A*x+B),x)',
     ['= (((-1)*(A**(-2))*B*log(Abs((B+(A*x)))))+((A**(-1))*x))'], ['ERROR']),
    ('1/(x^4+1): ln and atan', 'integrate(1/(x^(4)+1),x)', ['atan(', 'log(', '(2**(1/2))'], ['ERROR']),
    ('GIAC2 1/(x^4+1) tidied: atan(sqrt2 x - 1) and atan(sqrt2 x + 1), not giac\'s atan((x-sqrt2/2)/(sqrt2/2))',
     'integrate(1/(x^(4)+1),x)', ['atan(((-1)+((2**(1/2))*x)))', 'atan((1+((2**(1/2))*x)))'], ['ERROR']),
    ('x^2 e^x sin x', 'integrate(x^(2)*e^(x)*sin(x),x)', ['= ((E**x)*('], ['ERROR']),
    ('sqrt(x)/(1+x)', 'integrate(sqrt(x)/(1+x),x)', ['= (((-2)*atan((x**(1/2))))+(2*(x**(1/2))))'], ['ERROR']),
    ('1/(2+cos x) (too long for the text line: the 2D answer)', 'integrate(1/(2+cos(x)),x)', ['tan\xe5\xca(', ')+C'], ['ERROR']),
    ('definite 0..2pi of 1/(2+cos x) = 2pi/sqrt 3, Working', 'integrate(1/(2+cos(x)),x,0,2*pi)',
     ['= ((2/3)*(3**(1/2))*pi)', 'Put the limits in', '= ((2/3)*(3**(1/2))*pi)'], ['ERROR']),
    ('definite 0..1 of sqrt(x)/(1+x) = 2-pi/2 (tanh-sinh check)', 'integrate(sqrt(x)/(1+x),x,0,1)',
     ['= (2+((-1/2)*pi))', 'Put the limits in', '= (2+((-1/2)*pi))'], ['ERROR']),
    ('definite 0..1 of 1/(x^4+1): the value; no Working (giac\'s F too long to read)', 'integrate(1/(x^(4)+1),x,0,1)',
     ['= (((1/8)*(2**(1/2))*pi)+'], ['ERROR', 'F(x)=', 'Put the limits in']),
    ('a letter as a limit: F(K)-F(1) with giac\'s F', 'integrate(sqrt(x)/(1+x),x,1,K)',
     ['Put the limits in', 'K'], ['ERROR']),
]
for name, cmd, yes, no in STUDENT:
    o = answer(cas(cmd))
    check('student: ' + name, all(w in Said(o) for w in yes) and not any(w in o for w in no), repr(o[:300]))

# 2. CG100+'s checks turn giac's answer away: the message without giac stays
NOGIAC = 'No exact integral. A decimal:'
CHECKS = [  # (name, command, SIM_GIAC_FAKE or None, the words expected)
    ('a wrong antiderivative', 'integrate(x/(A*x+B),x)', 'x/cg_A', NOGIAC),
    ('off by a factor', 'integrate(x/(A*x+B),x)', '2*(x/cg_A-cg_B/cg_A^2*ln(abs(x*cg_A+cg_B)))', NOGIAC),
    ('a decimal for an exact question', 'integrate(x/(A*x+B),x)', '0.5*x/cg_A-cg_B/cg_A^2*ln(abs(x*cg_A+cg_B))', NOGIAC),
    ('a function CG100+ hasn\'t got (Si)', 'integrate(sin(x)/x,x)', None, NOGIAC),
    ('erf (giac\'s answer to e^(x^2))', 'integrate(e^(x^(2)),x)', None, NOGIAC),
    ('a name CG100+ didn\'t send', 'integrate(x/(A*x+B),x)', 'x/a', NOGIAC),
    ('unevaluated (no closed form)', 'integrate(ln(x)/(1+x^(2)),x,0,1)', None, 'No exact integral found'),
    ('a definite value off by a little', 'integrate(1/(2+cos(x)),x,0,1)', '0.6', 'No exact integral found'),
    ('a jump: F(2pi)-F(0)=0 is not the area', 'integrate(1/(2+cos(x)),x,0,2*pi)',
     '2/sqrt(3)*atan(tan(x/2)/sqrt(3))', 'No exact integral found'),
]
for name, cmd, fake, want in CHECKS:
    kw = {'SIM_GIAC_FAKE': fake} if fake else {}
    o = answer(cas(cmd, **kw))
    check('checks: ' + name, want in o and 'Math ERROR' in o, repr(o[:200]))
# the jump: giac's true value with a jumping F: the value, but no F(b)-F(a) Working
o = cas('integrate(1/(2+cos(x)),x,0,2*pi)')
check('checks: F with a jump is never in the Working', 'Put the limits in' not in o or '(0+\xe6O)' in o, repr(o[:200]))

# 3. what CG100+ answers itself: the same with giac, and giac not asked
SAME = ['integrate(x^(2),x)', 'integrate(x*atan(x),x)', 'integrate(1/(x^(3)+1),x)', 'integrate(sin(x)^(5),x)',
        'integrate(x^(3)/(x^(2)+1)^(2),x,0,1)', 'integrate(1/(1/0),x)', 'solve(x^(2)=4)', 'factor(x^(4)-1)',
        'integrate(abs(x-1)*e^(x),x,0,3)', 'diff(x^(x),x)', 'integrate(e^(x^(2)),x)']
for cmd in SAME:
    a, b = cas(cmd, SIM), cas(cmd)
    asked = [l for l in b.splitlines() if l.startswith('GIAC ')]
    same = a.strip() == answer(b).strip()
    check('same: ' + cmd, same and (not asked or 'ERROR' in a), '%r / %r' % (a[:120], answer(b)[:120]))
# Degree: the same answers (calculus is radians)
o = answer(cas('integrate(x/(A*x+B),x)', SIM_DEG='1'))
check('student: in Degree too', 'log(Abs((B+(A*x))))' in o, repr(o[:120]))

# 1b. Student solve: a polynomial CG100+ answers in decimals (or not at all): giac's exact roots, checked
SOLVE = [  # (name, command, words in the answer, words not in it)
    ('x^4-10x^2+1: +-sqrt2+-sqrt3 (CG100+: decimals)', 'solve(x^(4)-10x^(2)+1=0)',
     ['= [(((-1)*(2**(1/2)))+((-1)*(3**(1/2)))),((2**(1/2))+((-1)*(3**(1/2)))),(((-1)*(2**(1/2)))+(3**(1/2))),((2**(1/2))+(3**(1/2)))]'], ['.', 'ERROR']),
    ('x^4-4x^3+2x^2+4x-1: 1+-sqrt(2+-sqrt2)', 'solve(x^(4)-4x^(3)+2x^(2)+4x-1=0)',
     ['(1+((2+(2**(1/2)))**(1/2)))', '(1+((-1)*((2+(2**(1/2)))**(1/2))))'], ['.', 'ERROR']),
    ('x^6-5x^4+5x^2-1: +-1 and (+-sqrt2+-sqrt6)/2, in order', 'solve(x^(6)-5x^(4)+5x^(2)-1=0)',
     ['(-1),', ',1,'], ['.', 'ERROR']),
    ('x^4+x+1: No Real Roots (CG100+ alone: No Solution)', 'solve(x^(4)+x+1=0)', ['No Real Roots', '+4 complex roots'], ['No Solution']),
    ('x^4+x+1 typed as an expression', 'solve(x^(4)+x+1)', ['No Real Roots'], ['No Solution']),
    # GIAC2: three real roots that giac gives only as rootof: the trig form where the angle is a simple multiple of pi
    ('GIAC2 x^3-3x+1: 2cos(8pi/9), 2cos(4pi/9), 2cos(2pi/9), in order', 'solve(x^(3)-3x+1=0)',
     ['= [(2*cos(((8/9)*pi))),(2*cos(((4/9)*pi))),(2*cos(((2/9)*pi)))]'], ['.', 'ERROR']),
    ('GIAC2 8x^3-6x-1 (cos 3t = 1/2): cos(7pi/9), cos(5pi/9), cos(pi/9)', 'solve(8x^(3)-6x-1=0)',
     ['= [cos(((7/9)*pi)),cos(((5/9)*pi)),cos(((1/9)*pi))]'], ['.', 'ERROR']),
    ('GIAC2 x^3-3x^2+3 (shifted by 1): 1+2cos(...)', 'solve(x^(3)-3x^(2)+3=0)',
     ['(1+(2*cos(((8/9)*pi))))', '(1+(2*cos(((2/9)*pi))))'], ['.', 'ERROR']),
    # GIAC2: letters in the coefficients (CG100+ alone: Math ERROR), checked at 8 sets of values for the letters
    ('GIAC2 x^4-5Ax^2+4A^2: -2sqrtA, -sqrtA, sqrtA, 2sqrtA', 'solve(x^(4)-5A*x^(2)+4A^(2)=0,x)',
     ['= [((-2)*(A**(1/2))),((-1)*(A**(1/2))),(A**(1/2)),(2*(A**(1/2)))]'], ['ERROR']),
    ('GIAC2 x^3-Ax^2-x+A: 1, -1, A (giac\'s order: A\'s place depends on A)', 'solve(x^(3)-A*x^(2)-x+A=0,x)',
     ['= [1,(-1),A]'], ['ERROR']),
    ('GIAC2 x^4-A: -A^(1/4), A^(1/4)', 'solve(x^(4)-A=0,x)', ['= [((-1)*(A**(1/4))),(A**(1/4))]'], ['ERROR']),
    ('GIAC2 x^3-(A+B)x^2+ABx: 0, B, A', 'solve(x^(3)-(A+B)x^(2)+A*B*x=0,x)', ['= [0,B,A]'], ['ERROR']),
    ('GIAC2 Ax^3+x: 0 and +-sqrt(-A)/A, in order (real for A < 0)', 'solve(A*x^(3)+x=0,x)',
     ['= [((A**(-1))*(((-1)*A)**(1/2))),0,((-1)*(A**(-1))*(((-1)*A)**(1/2)))]'], ['ERROR']),
]
for name, cmd, yes, no in SOLVE:
    o = answer(cas(cmd))
    check('solve: ' + name, all(w in Said(o) for w in yes) and not any(w in o for w in no), repr(o[:300]))
# the checks: giac's roots turned away, CG100+'s own answer stays (as sim without giac prints it)
SOLVE_CHECKS = [  # (name, command, SIM_GIAC_FAKE or None)
    ('a root that is not one', 'solve(x^(4)-10x^(2)+1=0)', 'list[-sqrt(2)-sqrt(3),sqrt(2)-sqrt(3),-sqrt(2)+sqrt(3),1]'),
    ('a root left out (3 of 4)', 'solve(x^(4)-10x^(2)+1=0)', 'list[-sqrt(2)-sqrt(3),sqrt(2)-sqrt(3),-sqrt(2)+sqrt(3)]'),
    ('one root twice', 'solve(x^(4)-10x^(2)+1=0)', 'list[-sqrt(2)-sqrt(3),sqrt(2)+sqrt(3),-sqrt(2)+sqrt(3),sqrt(2)+sqrt(3)]'),
    ('none, where Sturm counts 4', 'solve(x^(4)-10x^(2)+1=0)', '[]'),
    ('an extra root where there is none', 'solve(x^(4)+x+1=0)', 'list[1]'),
    ('a complex root', 'solve(x^(4)-10x^(2)+1=0)', 'list[-sqrt(2)-sqrt(3),sqrt(2)-sqrt(3),-sqrt(2)+sqrt(3),i]'),
    ('decimals (giac\'s quintic)', 'solve(x^(5)-x-1=0)', None),
    ('rootof (giac\'s cubic) and no simple angle: decimals', 'solve(x^(3)-4x+1=0)', None),
    ('a repeated factor: Sturm can\'t count in doubles', 'solve((x^(2)-2)^(2)*(x^(3)+x+1)=0)', None),
    ('GIAC2 letters: a root that is not one', 'solve(x^(4)-5A*x^(2)+4A^(2)=0,x)', 'list[-sqrt(cg_A),sqrt(cg_A),-2*sqrt(cg_A),3*sqrt(cg_A)]'),
    ('GIAC2 letters: a root left out', 'solve(x^(4)-5A*x^(2)+4A^(2)=0,x)', 'list[-sqrt(cg_A),sqrt(cg_A),2*sqrt(cg_A)]'),
    ('GIAC2 letters: a decimal', 'solve(x^(4)-5A*x^(2)+4A^(2)=0,x)', 'list[-sqrt(cg_A),sqrt(cg_A),-2.0*sqrt(cg_A),2*sqrt(cg_A)]'),
    ('GIAC2 letters: a repeated root everywhere (x-A)^2(x+2A): Sturm can\'t count', 'solve(x^(3)-3A^(2)*x+2A^(3)=0,x)', None),
]
for name, cmd, fake in SOLVE_CHECKS:
    kw = {'SIM_GIAC_FAKE': fake} if fake else {}
    a, b = cas(cmd, SIM), answer(cas(cmd, **kw))
    check('solve checks: ' + name, a.strip() == b.strip(), '%r / %r' % (a[:120], b[:120]))
# GIAC2: the trig form in Radian only (CG100+'s values are in radians): in Degree the decimals stay
a, b = cas('solve(x^(3)-3x+1=0)', SIM, SIM_DEG='1'), answer(cas('solve(x^(3)-3x+1=0)', SIM_DEG='1'))
check('solve checks: GIAC2 x^3-3x+1 in Degree: decimals, as without giac', a.strip() == b.strip() and 'cos' not in b, '%r / %r' % (a[:120], b[:120]))
# not asked: CG100+'s exact answers, Complex Mode, letters in the coefficients
for cmd, kw in (('solve(x^(3)-15x-4=0)', {}), ('solve(x^(4)-2=0)', {}), ('solve(x^(4)-10x^(2)+1=0)', {'SIM_ABI': '1'}),
                ('solve(A*x^(2)+B*x+C=0,x)', {})):     # GIAC2: letters go to giac only where CG100+ can't solve
    a, b = cas(cmd, SIM, **kw), cas(cmd, **kw)
    asked = [l for l in b.splitlines() if l.startswith('GIAC ')]
    check('solve same: %s %s' % (cmd, ' '.join(kw)), a.strip() == answer(b).strip() and not asked, '%r / %r' % (a[:120], answer(b)[:120]))

# 1c. Student limit: where CG100+ says "No limit found", giac's value, checked against f's values close to the point
LIMIT = [  # (name, command, the answer)
    ('(1+x)^(1/x) at 0 = e', 'limit((1+x)^(1/x),0)', '= E'),
    ('(1+x)^(1/x), x, 0 = e', 'limit((1+x)^(1/x),x,0)', '= E'),
    ('(1+1/x)^x at oo = e', 'limit((1+1/x)^(x),oo)', '= E'),
    ('(1+2/x)^x at oo = e^2', 'limit((1+2/x)^(x),oo)', '= (E**2)'),
    ('(1+1/x)^(2x) at oo = e^2', 'limit((1+1/x)^(2x),oo)', '= (E**2)'),
    ('(1-1/x)^x at -oo = 1/e', 'limit((1-1/x)^(x),~oo)', '= (E**(-1))'),
    ('x(sqrt(x^2+1)-x) at oo = 1/2', 'limit(x(sqrt(x^(2)+1)-x),oo)', '= (1/2)'),
    ('(1+sin x)^(1/x) at 0 = e', 'limit((1+sin(x))^(1/x),0)', '= E'),
]
for name, cmd, want in LIMIT:
    o = answer(cas(cmd))
    check('limit: ' + name, want in o and 'ERROR' not in o, repr(o[:200]))
LIMIT_CHECKS = [  # (name, command, SIM_GIAC_FAKE or None): CG100+'s own message stays
    ('a wrong value', 'limit((1+x)^(1/x),0)', 'exp(2)'),
    ('close but wrong (2.8e-4 off)', 'limit((1+x)^(1/x),0)', '2718/1000'),
    ('a decimal', 'limit((1+x)^(1/x),0)', '2.718281828459045'),
    ('infinity', 'limit((1+1/x)^(x),oo)', 'inf'),
    ('one side only: |x|/x at 0 is not 1', 'limit(abs(x)/x,0)', '1'),
    ('giac: the two sides differ (|x|/x)', 'limit(abs(x)/x,0)', None),
    ('giac: bounded_function (sin(1/x) at 0)', 'limit(sin(1/x),0)', None),
]
for name, cmd, fake in LIMIT_CHECKS:
    kw = {'SIM_GIAC_FAKE': fake} if fake else {}
    a, b = cas(cmd, SIM), answer(cas(cmd, **kw))
    check('limit checks: ' + name, a.strip() == b.strip() and 'No limit found' in b, '%r / %r' % (a[:120], b[:120]))
for cmd in ('limit((e^(x)-1-x)/x^(2),0)', 'limit(atan(x),oo)', 'limit(1/x,0)', 'limit(x^(x),0)', 'limit((3^(x)-2^(x))/x,0)'):
    a, b = cas(cmd, SIM), cas(cmd)
    asked = [l for l in b.splitlines() if l.startswith('GIAC ')]
    check('limit same: ' + cmd, a.strip() == answer(b).strip() and not asked, '%r / %r' % (a[:120], answer(b)[:120]))

# 1d. Student simplify: giac's form where CG100+'s answer is untidy (much longer), checked equal at 8 points
SIMP = [  # (name, command, the answer)
    ('sin/(1+cos)+(1+cos)/sin = 2/sin x', 'simplify(sin(x)/(1+cos(x))+(1+cos(x))/sin(x))', '= (2*(sin(x)**(-1)))'),
    ('(1-cos 2x)/sin 2x = tan x', 'simplify((1-cos(2x))/sin(2x))', '= tan(x)'),
    ('sqrt(3+2sqrt2) = 1+sqrt2', 'simplify(sqrt(3+2sqrt(2)))', '= (1+(2**(1/2)))'),
    ('(2^(x+1)+2^x)/2^x = 3', 'simplify((2^(x+1)+2^(x))/2^(x))', '= 3'),
    ('cos/(1-sin) - tan = 1/cos x', 'simplify(cos(x)/(1-sin(x))-tan(x))', '= (cos(x)**(-1))'),
    ('sqrt(x^2+2x+1) = |x+1|', 'simplify(sqrt(x^(2)+2x+1))', '= Abs((1+x))'),
]
for name, cmd, want in SIMP:
    for unit in ('SIM_RAD', 'SIM_DEG'):
        o = answer(cas(cmd, **{unit: '1'}))
        check('simplify: %s (%s)' % (name, unit[4:].lower()), want in o and 'ERROR' not in o, repr(o[:200]))
SIMP_CHECKS = [  # (name, command, SIM_GIAC_FAKE or None, environment): CG100+'s own answer stays (as sim prints it)
    ('a short wrong form', 'simplify((1-cos(2x))/sin(2x))', 'tan(2*x)', {}),
    ('a short form with a decimal', 'simplify((1-cos(2x))/sin(2x))', '1.0*tan(x)', {}),
    ('a short form with a name CG100+ didn\'t send', 'simplify((1-cos(2x))/sin(2x))', 'tan(y)', {}),
    ('giac\'s form longer (cos^4-sin^4)', 'simplify(cos(x)^(4)-sin(x)^(4))', None, {}),
    ('giac\'s form no shorter ((x^3-1)/(x-1))', 'simplify((x^(3)-1)/(x-1))', None, {}),
]
for name, cmd, fake, kw in SIMP_CHECKS:
    kw = dict(kw)
    if fake: kw['SIM_GIAC_FAKE'] = fake
    a, b = cas(cmd, SIM, **{k: v for k, v in kw.items() if k != 'SIM_GIAC_FAKE'}), answer(cas(cmd, **kw))
    check('simplify checks: ' + name, a.strip() == b.strip(), '%r / %r' % (a[:120], b[:120]))
for cmd, kw in (('simplify(sin(30)+cos(60))', {'SIM_DEG': '1', 'SIM_GIAC_FAKE': '7'}), ('simplify(log(8)/log(2))', {'SIM_GIAC_FAKE': '7'}),
                ('simplify(x^(2)=4)', {'SIM_GIAC_FAKE': '7'}), ('simplify(2x)', {'SIM_GIAC_FAKE': '7'})):
    a, b = cas(cmd, SIM, **{k: v for k, v in kw.items() if k != 'SIM_GIAC_FAKE'}), cas(cmd, **kw)
    asked = [l for l in b.splitlines() if l.startswith('GIAC ')]
    check('simplify not asked: %s %s' % (cmd, ' '.join(k for k in kw if k != 'SIM_GIAC_FAKE')), a.strip() == answer(b).strip() and not asked, '%r / %r' % (a[:120], answer(b)[:120]))

# 4. Advanced: giac(...)
ADV = [  # (command, words in the answer)
    ('giac(IFACTOR(2^(67)-1))', ['193707721\xa9761838257287']),
    ('giac(IFACTOR(12))', ['2^2\xa93']),
    ('giac(EVALF(pi,50))', ['3.1415926535897932384626433832795028841971693993751']),
    ('giac(FACTOR(x^(4)-1))', ['= (((-1)+x)*(1+x)*(1+(x**2)))']),
    ('giac(SOLVE(x^(2)=2,x))', ['= [((-1)*(2**(1/2))),(2**(1/2))]']),
    ('giac(DET([[A,B][C,D]]))', ['= ((A*D)+((-1)*B*C))']),
    ('giac(LAPLACE(sin(x),x,S))', ['= ((1+(S**2))**(-1))']),
    ('giac(2AB+~A)', ['= (((-1)*A)+(2*A*B))']),
    ('giac(1/3+1/6)', ['= (1/2)']),
    ('giac(INTEGRATE(x/(A*x+B),x))', ['log(Abs((B+(A*x))))']),
]
for cmd, yes in ADV:
    o = answer(cas(cmd, SIM_ADVANCED='1'))
    check('advanced: ' + cmd, all(w in Said(o) for w in yes) and 'ERROR' not in o, repr(o[:200]))
o = answer(cas('giac(IFACTOR(12))'))
check('student: giac() is refused, with where Advanced is', 'Argument ERROR' in o and 'System > CG100+ > Level' in o, repr(o[:120]))
o = answer(cas('giac(IFACTOR(12))', SIM))
check('without giac: giac() is refused (Student)', 'Argument ERROR' in o, repr(o[:120]))
o = answer(cas('giac(IFACTOR(12))', SIM, SIM_ADVANCED='1'))
check('without giac: says so', "giac isn't installed" in o, repr(o[:120]))
o = answer(cas('giac(DET(1,2,3))', SIM_ADVANCED='1'))
check('advanced: giac\'s error is a Math ERROR with giac\'s words', 'Math ERROR' in o and 'giac:' in o, repr(o[:160]))

# 5. Catalog: the search finds giac() only in Advanced
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def drawn(keys, **kw):
    p = subprocess.run([SIMG] + keys.split(), capture_output=True, timeout=60, env=env(SIM_TEXTLOG='1', **kw))
    err = p.stderr.decode('latin-1').splitlines()
    last = max([i for i, l in enumerate(err) if l.startswith('KEY ')] + [0])
    return '\n'.join(l.split(' ', 3)[3] for l in err[last + 1:] if len(l.split(' ', 3)) == 4)
srch = 'HOME 1 SHIFT CATALOG ' + ' '.join(LET[c] for c in 'GIAC')
check('catalog: Student\'s search has no giac()', 'giac()' not in drawn(srch), '')
check('catalog: Advanced\'s search finds giac()', 'giac()' in drawn(srch, SIM_ADVANCED='1'), repr(drawn(srch, SIM_ADVANCED='1')[:200]))

def drawn_sim(sim, keys, **kw):
    p = subprocess.run([sim] + keys.split(), capture_output=True, timeout=60, env=env(SIM_TEXTLOG='1', **kw))
    return p.stderr.decode('latin-1')
check('catalog: without giac in the build, Advanced\'s search has no giac()', 'giac()' not in drawn_sim(SIM, srch, SIM_ADVANCED='1'), '')
# the Level setting says what Advanced adds only when giac is in the build (SET2's line under Level)
sysp = 'TAN UP OK UP'            # (Level, the last row that can be lit: the line under it is on the page then)
check('level: with giac, "Advanced adds: giac commands" under Level', 'Advanced adds: giac commands' in drawn_sim(SIMG, sysp, SIM_APP='os'), '')
check('level: without giac, no such line (System > CG100+ as before)', 'Advanced adds' not in drawn_sim(SIM, sysp, SIM_APP='os'), '')

# 6. GIAC2: Calculate's Settings > giac Digits: the digits of giac(...)'s decimals; the row only in Advanced with giac
o = answer(cas('giac(1/7.0)', SIM_ADVANCED='1'))
check('digits: 12 by default (giac\'s own)', '0.142857142857' in o and '0.1428571428571' not in o, repr(o[:80]))
o = answer(cas('giac(1/7.0)', SIM_ADVANCED='1', SIM_GIACDIGITS='2'))
check('digits: 30', '0.' + '142857' * 5 in o and '0.' + '142857' * 5 + '1' not in o, repr(o[:80]))
o = answer(cas('giac(1/7.0)', SIM_ADVANCED='1', SIM_GIACDIGITS='4'))
check('digits: 100 (the last rounded)', '0.' + '142857' * 16 + '1429' in o, repr(o[:120]))
digp = '1 SETTINGS UP'         # V110FIXES: the last row of Calculate's Settings
check('digits: the row in Advanced with giac', 'giac Digits' in drawn_sim(SIMG, digp, SIM_APP='os', SIM_ADVANCED='1'), '')
check('digits: no row in Student (giac build)', 'giac Digits' not in drawn_sim(SIMG, digp, SIM_APP='os'), '')
check('digits: no row without giac (Advanced)', 'giac Digits' not in drawn_sim(SIM, digp, SIM_APP='os', SIM_ADVANCED='1'), '')

# 7. V1IMP: sim/giac_cg.h (so sim-giac builds with only libgiac-dev) is giaccore's interface, word for word
import re as _re
def decls(t):
    t = _re.sub(r'/\*.*?\*/', ' ', t.replace('\r', ''), flags=_re.S)
    return ' '.join(t.split())
ours = open(os.path.join(HERE, '..', 'sim', 'giac_cg.h')).read()
used = sorted(set(_re.findall(r'\b(giac_cg_\w+)\s*\(', ''.join(open(os.path.join(HERE, '..', *f)).read() for f in (('src', 'giac_run.c'), ('giac', 'part.c'))))))
check('header: every giac_cg_ call in giac_run.c and giac/part.c is declared in sim/giac_cg.h', used and all(_re.search(r'\b%s\s*\(' % f, decls(ours)) for f in used), used)
theirs = None
for d in [os.environ.get('SIM_GIAC', ''), os.path.expanduser('~/dev/khicas-cg100/build/light/giaccore'), os.path.expanduser('~/dev/khicas-flash/giaccore')]:
    if d and os.path.exists(os.path.join(d, 'giac_cg.h')) and os.path.abspath(d) != os.path.abspath(os.path.join(HERE, '..', 'sim')):
        theirs = open(os.path.join(d, 'giac_cg.h')).read(); break
if theirs is None:   # khicas-cg100's giaccore commit, when this clone has it
    p = subprocess.run(['git', 'cat-file', '-p', '2040ca82:giaccore/giac_cg.h'], capture_output=True, text=True)
    theirs = p.stdout if p.returncode == 0 else None
check('header: the same declarations as khicas-cg100\'s giaccore/giac_cg.h%s' % ('' if theirs else ' (none here to compare)'),
      theirs is None or decls(ours) == decls(theirs), (decls(ours)[:120], decls(theirs or '')[:120]))

print('passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
