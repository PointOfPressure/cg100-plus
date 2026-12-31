#!/usr/bin/env python3
"""v210find: "What can I do with this?". Something is typed in Calculate, TOOLS: the rows that fit it are first, under its own heading.

    tests/v210findtest.py [-v] [typed...]

1. ROWS: what is typed, and the rows a teacher would offer for it, in their order (written by hand before they were compared);
2. every row is run: it ends without an error, and its answer is right (numbers put in: the same value, the slope, a root);
3. what the rows must not do: take a long time, change the usual rows, lose the line, show up with the + off.
Keys: v200aqamathstest.py's compact ones (; EXE, _ DOWN, > RIGHT, / a fraction, ' ALPHA), and {LT} {GT} {LB} {RB} {I} [ ]."""
import cmath, math, os, re, subprocess, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
src = open('v200aqamathstest.py').read()
exec(src[src.index('LET = dict'):src.index('def run(')])
SIM = os.environ.get('SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]
SYM = 'CATALOG UP EXE UP EXE'
NAMED = {}
for a, b in {'LT': SYM + ' DOWN' * 5 + ' EXE', 'GT': SYM + ' DOWN' * 6 + ' EXE', 'LB': 'CATALOG UP OK UP OK 3', 'RB': 'CATALOG UP OK UP OK 4', 'I': 'SHIFT 9'}.items(): NAMED[a] = b
K['['], K[']'] = 'SHIFT 4', 'SHIFT 5'
NAME = {'Fa': 'Factorise', 'Ex': 'Expand', 'S0': 'Solve = 0', 'So': 'Solve', 'Tr': 'Trig Equation: From, To', 'Cs': 'Complete the Square', 'Di': 'Differentiate', 'In': 'Integrate', 'Sp': 'Stationary Points', 'Pf': 'Partial Fractions', 'Si': 'Simplify', 'Rf': 'R Form', 'Bi': 'Binomial Expansion', 'Lo': 'Combine Logs', 'Ra': 'Rationalise', 'Sy': 'Solve for y', 'Im': 'dy/dx', 'Ci': 'Centre and Radius', 'Dr': 'Draw', 'Pr': 'Prime Factors', 'De': 'Decimal', 'Xf': 'Exact Form', 'Mi': 'Mixed Number', 'Sf': 'Standard Form', 'dt': 'Determinant', 'iv': 'Inverse', 'tp': 'Transpose', 'mg': 'Magnitude', 'uv': 'Unit Vector', 'me': 'Mean', 'sd': 'Standard Deviation', 'md': 'Median', 'su': 'Sum', 'mo': 'Modulus', 'ar': 'Argument', 'co': 'Conjugate', 'wk': 'Show Working'}
WORDS = {v: k for k, v in NAME.items()}
# (typed, the rows; ';' at the end: it is an answer, TOOLS with the line empty; abi: Complex Mode a+bi)
ROWS = [
    ("2x+3", 'S0 Di In Dr'),
    ("3x-12", 'Fa S0 Di In Dr'),
    ("5-x", 'S0 Di In Dr'),
    ("x", 'Di In Dr'),
    ("x²", 'Di In Dr'),
    ("5x^3", 'Di In Dr'),
    ("x²-5x", 'Fa S0 Cs Di Dr'),
    ("x²-9", 'Fa S0 Di In Dr'),
    ("4x²-9", 'Fa S0 Di In Dr'),
    ("x²-5x+6", 'Fa S0 Cs Di Dr'),
    ("2x²+5x-3", 'Fa S0 Cs Di Dr'),
    ("6x²+x-2", 'Fa S0 Cs Di Dr'),
    ("x²+4x+4", 'Fa S0 Cs Di Dr'),
    ("-x²+4x-3", 'Fa S0 Cs Di Dr'),
    ("x²+x+1", 'Cs Di In Dr'),
    ("x²-4x+1", 'S0 Cs Di In Dr'),
    ("x²-2", 'S0 Di In Dr'),
    ("x²+4", 'Di In Dr'),
    ("0.5x²-2x", 'Fa S0 Cs Di Dr'),
    ("(x-2)(x-3)", 'Ex S0 Di In Dr'),
    ("(x+4)²", 'Ex S0 Di In Dr'),
    ("2(x+3)", 'Ex S0 Di In Dr'),
    ("x(x-1)(x+2)", 'Ex S0 Di Sp Dr'),
    ("5(x+2)-3(x-1)", 'Ex S0 Di In Dr'),
    ("(2+3x)^5", 'Ex S0 Di In Dr'),
    ("(1+x)^-2", 'Bi Di In Dr'),
    ("√1+x", 'Bi Di In Dr'),
    ("(1-2x)^/1_2", 'Bi Di In Dr'),
    ("x^3>-6x²+11x-6", 'Fa S0 Di Sp Dr'),
    ("x^3>-3x+2", 'Fa S0 Di Sp Dr'),
    ("x^3>-12x", 'Fa S0 Di Sp Dr'),
    ("x^4>-5x²+4", 'Fa S0 Di Sp Dr'),
    ("2x^3>-9x²+12x", 'Fa S0 Di Sp Dr'),
    ("x^4>+x²+1", 'Di Sp In Dr'),
    ("/x_x+1", 'S0 Di In Dr'),
    ("/3x+5_(x+1)(x+2)", 'Pf S0 Di In Dr'),
    ("/1_x²-1", 'Pf Di In Dr'),
    ("/1_x(x+1)", 'Pf Di In Dr'),
    ("/x²-4_x-2", 'Si Di In Dr'),
    ("/x+3_x²-9", 'Si Di In Dr'),
    ("/1_x", 'Di In Dr'),
    ("/1_x²", 'Di In Dr'),
    ("/5_x²+4", 'Di In Dr'),
    ("/2_x+1>+/1_x+2", 'Si S0 Di In Dr'),
    ("/x²+1_x", 'Di In Dr'),
    ("sx)", 'S0 Di In Dr'),
    ("s2x)", 'S0 Di In Dr'),
    ("3sx)+4cx)", 'Rf S0 Di In Dr'),
    ("3cx)-4sx)", 'Rf S0 Di In Dr'),
    ("sx)²", 'S0 Di In Dr'),
    ("xsx)", 'S0 Di In Dr'),
    ("tx)", 'S0 Di In Dr'),
    ("1-c2x)", 'S0 Di In Dr'),
    ("3sθ)+4cθ)", 'Rf S0 Di In Dr'),
    ("ex", 'Di In Dr'),
    ("e2x>-3", 'S0 Di In Dr'),
    ("xe-x", 'Di In Dr'),
    ("/ex_x", 'Di Dr'),
    ("lx)", 'S0 Di In Dr'),
    ("lx)-1", 'S0 Di In Dr'),
    ("xlx)", 'S0 Di In Sp Dr'),
    ("2lx)+l3)", 'Lo S0 Di In Dr'),
    ("lx+1)+lx-2)", 'Lo S0 Di In Dr'),
    ("√x", 'S0 Di In Dr'),
    ("x√x", 'S0 Di In Dr'),
    ("'T²-4'T", 'Fa S0 Cs Di Dr'),
    ("2'A+1", 'S0 Di In Dr'),
    ("2θ²-θ", 'Fa S0 Cs Di Dr'),
    ("x²-5x+6=0", 'So Fa Cs Dr'),
    ("x²-9=0", 'So Fa Dr'),
    ("x²=9", 'So Dr'),
    ("2x+3=11", 'So Dr'),
    ("3x-1=x+7", 'So Dr'),
    ("x²-4x+1=0", 'So Cs Dr'),
    ("x^3>=8", 'So Dr'),
    ("(x-1)(x+3)=0", 'So Ex Dr'),
    ('/4x+3_(x-1)²>', 'Pf S0 Di In Dr'),
    ('/3_(x-1)²>', 'Di In Dr'),
    ("sx)=0.5", 'So Tr Dr'),
    ("2cx)²=1", 'So Tr Dr'),
    ("sθ)=0.5", 'So Tr Dr'),
    ("tx)=1", 'So Tr Dr'),
    ("ex>=5", 'So Dr'),
    ("lx)=2", 'So Dr'),
    ("2^x>=20", 'So Dr'),
    ("'T²-5'T+6=0", 'So Fa Cs Dr'),
    ("x²+1=0", 'So Dr'),
    ("'Y=x²-5x+6", 'Fa S0 Cs Di Dr'),
    ("'Y=2x+1", 'S0 Di In Dr'),
    ("x²+'Y²=25", 'Ci Im Dr'),
    ("x²+'Y²-6x+4'Y-12=0", 'Ci Im Dr'),
    ("(x-3)²+('Y+1)²=16", 'Ci Im Dr'),
    ("x+2'Y=5", 'Sy Dr'),
    ("x²+x'Y+'Y²=7", 'Im Sy Dr'),
    ("2x+3{GT}7", 'So Dr'),
    ("x²-5x+6{LT}0", 'So Dr'),
    ("'Y{LT}2x+1", 'Dr'),
    ("360", 'Pr'),
    ("7", ''),
    ("100", 'Pr'),
    ("1.5", ''),
    ("3+4", ''),
    ("π", ''),
    ("/1_3+√2>>", 'Ra De'),
    ("/6_√3>>", 'Ra De'),
    ("√12", 'De'),
    ("/12_18", 'De'),
    ("'A+'B", ''),
    ("[[1,2][3,4]]", 'dt iv tp'),
    ("[[1,2][2,4]]", 'dt tp'),
    ("[[2,0,1][1,3,2][1,1,2]]", 'dt iv tp'),
    ("[[1,2,3][4,5,6]]", 'tp'),
    ("[[3,4]]", 'mg uv'),
    ("(1,2,2)", 'mg'),
    ("{LB}3,5,8,12{RB}", 'me sd md su'),
    ("{LB}2,x{RB}", ''),
    ("3+4{I}", 'mo ar co'),
    ("(2+{I})²", 'mo ar co'),
    ("360;", 'Pr'),
    ("x²=9;", 'wk'),
    ("12:18;", 'Xf'),
    ("√12;", 'De'),
    ("8:3;", 'Xf'),
    ("123456;", 'Pr Sf'),
    ("0.00012;", 'Sf'),
    ("7;", ''),
    ("s60);", 'De'),
    ("[[1,2][3,4]];", 'dt iv tp'),
    ("abi:3+4{I};", 'mo ar co'),
    ("π;", 'De'),
]

def play(k, vanilla=False, **more):
    """the last frame's texts, the last but one's, the return code"""
    e = {a: b for a, b in os.environ.items() if not a.startswith('SIM_') or a == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_SLOW='1', SIM_SUBJ='maths', **more)
    if vanilla: e['SIM_VANILLA'] = '1'
    if k.startswith('abi:'): k = k[4:]; e['SIM_ABI'] = '1'
    k = re.sub(r'\{(LT|GT|LB|RB|I)\}', lambda m: '{' + NAMED[m.group(1)] + '}', k)
    p = subprocess.run([SIM, '1'] + keys(k).split(), capture_output=True, timeout=300, env=e)
    f = [[decode(m) for m in re.findall(r'^(?:TEXT|MATH|FIELD) -?\d+ -?\d+ (.*)$', r, re.M)] for r in re.split(r'\n(?=KEY )', p.stderr.decode('latin-1'))]
    return p.returncode, f[-1], f[-2] if len(f) > 1 else [], p.stdout

total = good = 0
def check(name, ok, info=''):
    global total, good
    total += 1
    good += bool(ok)
    if VERB or not ok: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

def ink(ppm):
    """how many dots of the first graph's blue"""
    from PIL import Image
    import io
    im = Image.open(io.BytesIO(ppm)).convert('RGB')
    return sum(n for n, c in im.getcolors(1 << 16) if c[2] > 180 and c[0] < 60 and c[1] < 60)

def rows(k, **more):
    """the rows above the usual ones"""
    rc, t, _, _ = play(k + '#', **more)
    if rc: return ['rc %d' % rc]
    if 'm×n' in t: t = t[:t.index('m×n')]          # (five rows fill the popup: then it is further down)
    return [] if 'Tools' in t else [WORDS[x] for x in t if x in WORDS]
BAD = re.compile("ERROR|Can't|can't|No exact|No Working|No Solution|full")

def python(t, degrees=False):
    """a text of the screen as a function of its letter: 3x²÷(x+1), e^(2x), 2sin(θ), ln((x))"""
    t = re.sub('[A-Z]', 'x', t.split('+C')[0]).replace('θ', 'x').replace('sec(', 'Z(').replace('ln(', 'L(').replace('sin(', 'S(').replace('cos(', 'O(').replace('π', 'P').replace('\xe6\xfc\xe6\xfd', '*10^')
    t = re.sub(r'tan(\xe5\xca)?\(', lambda m: 'A(' if m.group(1) else 'T(', t).replace('√(', 'R(')
    t = re.sub(r'(?<![A-Z])[a-z]', lambda m: m.group() if m.group() in 'xe' else 'x', t)
    t = t.replace('²', '^2').replace('³', '^3')
    t = re.sub(r'(?:\xe5[\xc0-\xc9])+', lambda m: '^' + ''.join(str(ord(c) - 0xc0) for c in m.group()[1::2]), t)
    t = re.sub(r'(?<=[0-9x)eP])(?=[xe(A-Z])|(?<=[)xeP])(?=[0-9])', '*', t)
    t = t.replace('÷', '/').replace('^', '**')
    d = math.pi / 180 if degrees else 1
    env = {'Z': lambda v: 1 / cmath.cos(v * d), 'S': lambda v: cmath.sin(v * d), 'O': lambda v: cmath.cos(v * d), 'T': lambda v: cmath.tan(v * d), 'A': lambda v: cmath.atan(v) / d,
           'R': cmath.sqrt, 'P': math.pi, 'e': math.e, '__builtins__': {}}
    code = compile(t, t, 'eval')
    return lambda x: eval(code, dict(env, x=x, L=lambda v: cmath.log(abs(v) if abs(complex(v).imag) < 1e-12 else v)))

AT = [0.37, 1.61, 2.83, 4.7]
def right(r, t):
    """the answer on the last frame, by numbers put in: the same value, or the slope of one is the other. None: nothing to check here"""
    if r not in ('Fa', 'Ex', 'Cs', 'Pf', 'Si', 'Rf', 'Lo', 'Bi', 'Di', 'In', 'S0', 'Ra'): return None
    i = max(k for k, s in enumerate(t) if re.match(r'(factor|expand|compsq|partfrac|simplify|rform|logcombine|binomial|diff|integrate|solve|rationalise)\(', s))
    asked, ans = t[i][t[i].index('(') + 1:-1], ''
    for s in t[i + 1:]:
        if not s or s.startswith(('TOOLS', 'd/d')) or s.startswith('+'): 
            if s.startswith('+') and 'complex' not in s: ans += s; continue
            break
        ans += s
    deg = r in ('S0', 'Rf')
    if r == 'Bi':                                       # the first terms: near 0
        f, g = python(asked.split(',')[0]), python(ans.strip('{}').split(',')[0])
        return abs(f(.001) - g(.001)) < 1e-8
    if r == 'S0':
        f = python(asked.split('=')[0], True)
        return all(abs(f(python(z, True)(0))) < 1e-6 for z in ans.strip('{}').split(','))
    f, g = python(asked, deg), python(ans, deg)
    slope = lambda h, x: (h(x + 1e-5) - h(x - 1e-5)) / 2e-5
    a, b = {'Di': (lambda x: slope(f, x), g), 'In': (f, lambda x: slope(g, x))}.get(r, (f, g))
    return all(abs(a(x) - b(x)) < 1e-4 * (1 + abs(a(x))) for x in AT)

if __name__ == '__main__':
    jobs = [r for r in ROWS if not ONLY or r[0] in ONLY]
    ex = ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 3))
    got = list(ex.map(lambda r: rows(r[0]), jobs))
    for (k, want), g in zip(jobs, got): check('rows of ' + k, g == want.split(), '%s, not %s' % (' '.join(g), want))
    each = [(k, i, r) for (k, _), g in zip(jobs, got) for i, r in enumerate(g) if r in NAME]
    for (k, i, r), (rc, t, _, _) in zip(each, ex.map(lambda j: play(j[0] + '#' + '_' * j[1] + ';'), each)):
        check('%s, %s' % (k, NAME[r]), rc == 0 and not BAD.search(' '.join(t)), t[-6:])
        try: ok = right(r, t)
        except Exception as x: ok, t = False, [repr(x)] + t
        if ok is not None: check('%s, %s: right' % (k, NAME[r]), ok, t[-7:] if ok is False else '')
    if not ONLY:
        play1 = lambda k, **e: play(k, **e)[1]
        Q = 'x²-5x+6'
        # the usual rows: their number keys, one key up from the first new row is their last one, and their own title
        check('1 is still m×n', play1(Q + '#1') == play1('2x#1') or 'Dimension m×n' in play1(Q + '#1'), play1(Q + '#1')[-6:])
        check('UP from the first: the last row', play1(Q + '#|')[-1:] == ['Show That'] and 'Tools' in play1(Q + '#|'), play1(Q + '#|'))
        check('DOWN to the usual ones: Tools', 'Tools' not in play1(Q + '#____') and 'Tools' in play1(Q + '#_____'))
        check('an empty line without an answer: the usual rows', 'Tools' in play1('#') and rows('') == [])
        # + off: Casio's own popup
        for k in (Q, '360', '360;', 'x²=9;', '[[1,2][3,4]]', '√12;'):
            t = play(k + '#', vanilla=True)[1]
            check('+ off: no rows for ' + k, not [x for x in t if x in WORDS and x != 'Tools'] and 'Tools' in t, t)
        # another line half typed stays when a row of an answer above is run
        t = play1('360;12+|#;~')
        check('the line half typed is still there', '12+' in t, t)
        t = play1('9sx)²+s2x)=8#_;0;2{SHIFT 7};;;')
        check('Trig Equation from TOOLS: the cursor is on From, the range typed at once', any('1.107148718' in x for x in t), t)
        # Draw: into Graph&Table, alone switched on, the same row the second time, a curve that is seen
        t = play1(Q + '#____;{PREVTAB}')
        check('Draw: the function is in the list', 'x²-5x+6' in t, t)
        t = play1(Q + '#____;{HOME}1{AC}' + Q + '#____;{PREVTAB}')
        check('Draw twice: one row', t.count('x²-5x+6') == 1, t)
        for k, d in (('sx)', 3), ('x²-4x-12', 4), ('2x+3=11', 1), ("x²+'Y²=25", 2), ("x²+'Y²=400", 2), ('3x+100', 3), ('/1_x(x+1)', 3)):
            seen = ink(play(k + '#' + '_' * d + ';')[3])
            check('Draw %s: seen on the graph' % k, seen > 180, seen)
        # One entry for each job: the search from HOME lists it once, and Equation's row and the Formula Solver's are the same form
        S = '{HOME}{CATALOG}'
        def listed(q): return [x.split('  ')[0] for x in play1(S + '"%s"' % q)[1:]]
        for q, name in (('area', 'Area Between'), ('area between', 'Area Between'), ('shaded region', 'Area Between'), ('trig', 'Trig Equation'),
                        ('solve sin', 'Trig Equation'), ('trig equation', 'Trig Equation'), ('trigsolve', 'Trig Equation'),
                        ('differential equation', 'Differential Equation'), ('separate variables', 'Differential Equation'),
                        ('suvat', 'Constant Acceleration'), ('constant acceleration', 'Constant Acceleration')):
            t = listed(q)
            check('search %s: %s, once' % (q, name), t.count(name) == 1 and not {'Trig Solve', 'Area'} & set(t), t)
        for k, name, field in (('{HOME}2___;', 'Trig Equation', 'Show it is:'), ('{HOME}2||;', 'Area Between', 'Line:'),
                               ('{HOME}2#11', 'Constant Acceleration', 'Start velocity'), ('{HOME}2#33', 'Triangle', 'C=')):
            t = play1(k)
            check('%s: the form of Solve a Question' % name, name in t and field in t, t)
        # what the old forms could do: the flat line through the curve, one end empty, ln 4 kept, roots in radians as numbers, every value given
        A, T = S + '"area";', S + '"trig";'
        for k, want in ((A + 'tx{SQUARE}~', 'Area Between'), (A + 't{SQUARE}x;;__;{MINUS}{SHIFT 7}/4>;{SHIFT 7}/4>;;__', 'Line: y=tan²('), (A + 'x;;__;0;1;;', 'Not one height at From and To'),
                        (A + 'x;;__;;;;', 'Still needed: from x'), (A + 'x²;;_;x+2;_2;;__', 'So From =-1'), (A + 'ex>;;_;6-ex/2>>;0;l4);;', '6ln(4)-5'),
                        (A + '(2x-8)lx;;;1;4;;', '32ln(2)-(33)÷(2)'), (T + '5cx)=2;0;2{SHIFT 7};;;', '5.123905826'), (T + '2sx)=1;0;2{SHIFT 7};;;', '(5π)÷(6)'),
                        ('{HOME}2#11;20;0;_9.8;;{NEXTTAB}#;', 'u=20, v=0, t=9'), ('{HOME}2#33;5;6;_50;{NEXTTAB}#;', 'b=5, c=6, B=50°')):
            t = play1(k)
            check('%s: %s' % (k.replace(S, ''), want), any(want in x for x in t), t)
        check('Through curve: EXE goes past Line y=', '0' == (lambda t: t[t.index('From=') + 1])(play1(A + 'x;;__;0;')), '')
    print('passed %d of %d' % (good, total))
    sys.exit(good != total)
