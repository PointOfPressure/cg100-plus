#!/usr/bin/env python3
"""V210DOC: live documents (docs/documents.md, REPORT-v210doc.md).

  1. formulas made at random are written as text and read again, nothing lost; lines of junk do no harm;
  2. what a line needs: names above first, else below, circles, no value, more than one; only what depends on a change is worked out
     again; 40 random documents against the same rules worked out here;
  3. every kind of line; the examples' answers, reckoned here;
  4. the page: typing, sliders, Undo, headings, links, pictures, text, a graph over the screen; what is not touched stays byte for byte;
  5. the file: over a pause, power-off, a power cut at any write, full storage, damaged files, 200 lines.
    python3 tests/v210doctest.py"""
import math, os, random, re, shutil, struct, subprocess, sys, tempfile, time, zlib
import scratch
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
MY = 'CATALOG 7 MINUS OK '                               # HOME's search > My files
passed = failed = 0


def check(name, ok, what=''):
    global passed, failed
    if ok: passed += 1
    else: failed += 1
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ': ' + str(what)[:600]))


def env(**more):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e['SIM_CASHOME'] = '1'                  # CAS (Experimental) is off by default: on here
    e.update({k: str(v) for k, v in more.items()})
    return e


def cli(*a):
    return subprocess.run([SIM, *a], env=env(), capture_output=True, timeout=300)


TMP = tempfile.mkdtemp()


def doc(text, *changes):
    """the lines' answers (from 1), and after each change (line, text) the lines whose answer is another"""
    f = os.path.join(TMP, 'd.md')
    open(f, 'w', encoding='utf-8').write(text)
    out = cli('--doc', f, *[str(x) for c in changes for x in c]).stdout.decode('utf-8', 'replace')
    parts = re.split(r'^worked out (-?\d+)\n', out, flags=re.M)[1:]
    res = []
    for n, body in zip(parts[::2], parts[1::2]):
        d = {}
        for l in body.splitlines():
            m = re.match(r'(\d+) (\w+) (\S*) ?(.*)$', l)
            if m: d[int(m[1])] = m[4].strip()
        d['n'] = int(n)
        res.append(d)
    return res if changes else res[0]


def store(**files):
    d = tempfile.mkdtemp(dir=TMP)
    os.mkdir(os.path.join(d, 'My files'))
    for n, t in files.items(): open(os.path.join(d, 'My files', n.replace('_md', '.md').replace('_txt', '.txt')), 'wb').write(t if isinstance(t, bytes) else t.encode())
    return d


def run(keys, d, **more):
    """keys with the store d: (exit code, frame, [text drawn after each key])"""
    p = subprocess.run([SIM] + keys.split(), env=env(SIM_APP='os', SIM_STORE=d, SIM_TEXTLOG=1, SIM_MATHLOG=1, **more), capture_output=True, timeout=300)
    screens = [[]]
    for l in p.stderr.decode('latin-1').splitlines():
        if l.startswith('KEY '): screens.append([])
        else: screens[-1].append(l)
    return p.returncode, p.stdout, ['\n'.join(s) for s in screens]


def back(d, name='A.md'):
    try: return open(os.path.join(d, 'My files', name), 'rb').read()
    except OSError: return None


# ---- 1. text and back
for seed in (1, 2, 3):
    p = cli('--docfuzz', str(seed), '4000')
    check('formulas %d: nothing is lost as text' % seed, p.stdout.decode('latin-1').strip().endswith('lost 0 of 4000'), p.stdout[-300:])
for seed in (1, 2, 3, 4):
    p = cli('--docjunk', str(seed), '1500')
    check('junk %d: no crash' % seed, p.returncode == 0, p.stderr[-300:])

# ---- 2. who needs whom
r = doc('= V = U+A*T\n= U = 5\n= A = 2\n= T = 3\n= W = V*2\n')
check('a name from below', r[1] == '| 11' and r[5] == '| 22', r)
r = doc('= N = 3\n= N = N+1\n= N = N*2\n= N\n')
check('the nearest one above', (r[2], r[3], r[4]) == ('| 4', '| 8', '| 8'), r)
r = doc('= P = Q+1\n= Q = R+1\n= R = P+1\n= S = P\n= T = 7\n')
check('a circle is said, all of it', all('Circular' in r[i] for i in (1, 2, 3)) and 'p needs q needs r needs p' in r[1].lower(), r)
check('... what needs it says so', 'no answer yet' in r[4] and r[5] == '| 7', r)
r = doc('= P = P+1\n')
check('a line that needs itself', 'Circular' in r[1] or 'no value' in r[1], r)
r = doc('= P = Q+1\n= Q = P+1\n', (2, '= Q = 4'), (2, '= Q = P'))
check('a circle opened and closed again', r[1][1] == '| 5' and 'Circular' in r[2][1], r)
check('no value', "m has no value here" in doc('= 2M\n')[1].lower())
r = doc('= solve x^2=9\n= x+1\n= solve y+1=3\n= y*5\n')
check('two answers are no value, one is', 'more than one value' in r[2] and r[4] == '| 10', r)
r = doc('= U = 5\n= A = 2\n= B = A*3\n= V = U*2\n= W = V+B\n= Z = B\n', (1, '= U = 6'), (2, '= A = 2.0'), (1, '= U = 6'))
check('only what depends on it again', r[1]['n'] == 3 and 3 not in r[1] and 6 not in r[1] and r[1][5] == '| 18', r)
r = doc('= f(x) = x^2+K\n= K = 1\n= f(3)\n= f(f(1))\n= sum(f(k),k,1,3)\n= int(f(x),0,3)\n= g(t) = f(t)-t\n= g(4)\n')
check('functions, in functions, sums and integrals', (r[3], r[4], r[5], r[6], r[8]) == ('| 10', '| 5', '| 17', '| 12', '| 13'), r)
r = doc('= Ans+1\n= {D000}+1\n')
check('Ans with nothing above it and app values are refused', '!' in r[1] and '!' in r[2], r)
r = doc('= 2+3\nwords\n= graph x\n= Ans^2\n= 1/3 to 2 dp\n= Ans*3\n')
check('Ans is the answer above, unrounded', [r[i].split('| ')[-1] for i in (4, 5, 6)] == ['25', '0.33', '1'], r)
r = doc('= solve sin(x)=0.5\n= solve sin(x)=0.5 from 0 to 720\n= solve cos(x)=0.5 from 0-180 to 180\n= solve sin(x)=0 from 0 to 3600\n')
roots = lambda s: [float(x) for x in re.findall(r'\| (-?[\d.]+)', s)]
check('an equation with sin: one turn, said; between two numbers every root', roots(r[1]) == [30, 150] and '(From 0 to 360)' in r[1] and roots(r[2]) == [30, 150, 390, 510] and sorted(roots(r[3])) == [-60, 60], r)
check('... more roots than go on the page: said', roots(r[4]) == [180.0 * k for k in range(8)] and r[4].endswith('...'), r)

#--- a CAS page: letters stay letters. The right answers were worked out by hand; they are compared in numbers, at places of the letters
def value(t, v):
    out, was = '', ''
    for w in re.findall(r'sqrt|asin|sin|cos|ln|pi|[\d.]+|[a-zA-Z]|\*\*|\S', t.replace('^', '**')):
        if re.match(r'[\w(]', w) and re.match(r'[\w)]', was) and was not in ('sqrt', 'asin', 'sin', 'cos', 'ln'): out += '*'
        out += w
        was = w
    return eval(out, dict(v, sqrt=math.sqrt, sin=math.sin, cos=math.cos, ln=math.log, pi=math.pi, asin=math.asin))
CAS = [('2*A+A+x', '3*A+x'), ('(A+B)^2-A^2', '2*A*B+B**2'), ('sqrt(2)+sqrt(8)', '3*sqrt(2)'), ('diff(x^3*A,x)', '3*A*x**2'), ('expand((x+B)^3)', '(x+B)**3'),
       ('diff(sin(x)*x,x)', 'sin(x)+x*cos(x)'), ('(x^2-B^2)/(x-B)', 'x+B'), ('sum(K,K,1,N)', 'N*(N+1)/2'), ('1/x+1/A', '(x+A)/(x*A)'), ('int(x^2,0,A)', 'A**3/3')]
r = doc('= letters\n' + ''.join('= %s\n' % a for a, _ in CAS))
rnd = random.Random(5)
for i, (a, want) in enumerate(CAS):
    got, ok = r[i + 2].split('| ')[-1], '| ' in r[i + 2]
    try: ok = ok and all(abs(value(got, v) - value(want, v)) < 1e-9 * (1 + abs(value(want, v))) for v in [dict(A=rnd.uniform(1, 3), B=rnd.uniform(4, 6), N=rnd.randint(2, 9), x=rnd.uniform(.2, .9)) for _ in range(4)])
    except Exception as e: ok, got = False, '%s: %s' % (got, e)
    check('CAS page: %s' % a, ok, got)
ans = lambda s: s.split('| ', 1)[-1]
r = doc('= letters\n= A = 3*B\n= A+B\n= f(x) = x^2+A\n= f(T)\n= A = 1\n= A+B\n= f(2)\n= x = 5\n= diff(x^2,x)\n= x+1\n= g(2)\n= V1+1\n')
check('... names given a value above are put in, nothing from below', ans(r[3]) == '4B' and ans(r[5]) == 'T^2 + 3B' and ans(r[7]) == 'B + 1' and ans(r[8]) == '3B + 4', r)
check("... a command's letter stays one though it has a value", ans(r[10]) == '2x' and ans(r[11]) == '6', r)
check('... g( and v1 without a value: said, never a product', 'g(' in r[12] and '!' in r[12] and 'v1 has no value here' in r[13], r)
r = doc('= letters\n= solve x^2=C\n= solve A*x+B*x=7\n= solve x^2=0-1\n= solve sin(x)=1/2\n= solve sin(x)=1/2 from 0 to 4pi\n= x^2>4\n= graph x+C\n= P = x^2\n= table P from 0 to 2 step 1\n= if C>1: a | b\n= x+1\n')
check('... equations with letters', ans(r[2]) == 'sqrt(C) | -sqrt(C)' and ans(r[3]) == '7/(A+B)' and 'No solution' in r[4], r)
check('... in radians, one turn said, between two numbers all', '(pi)/6 | (5pi)/6' in r[5] and '(From 0' in r[5] and '(17pi)/6' in r[6] and '(From' not in r[6], r)
check('... an inequality is solved', 'x < -2' in r[7] and 'x > 2' in r[7], r)
check('... a graph, a table, an if need numbers', 'c has no value here' in r[8] and r[10].endswith('0 0 1 1 2 4') and 'c has no value here' in r[11], r)
check('... x is not taken by an equation above', ans(r[12]) == 'x + 1', r)
r = doc('= A = 3\n= A+1\n= x^2>4\n= assume x>0\n')
check('an ordinary page: numbers as ever', ans(r[2]) == '4' and 'x has no value' in r[3] and 'Only where letters' in r[4], r)
r = doc('= letters\n= A = 2\n= A+B\n= B = A\n= B^2\n= K+1\n', (2, '= A = 5'), (1, 'words'))
check('... a new value: what needs it again, the rest left alone', ans(r[1][3]) == 'B + 5' and ans(r[1][5]) == '25' and 6 not in r[1], r)
check('... the switch taken out: numbers again', 'k has no value' in r[2][6] and ans(r[2][3]) == '10', r)


def model(lines):
    """the rules once more: name -> nearest above, else first below; None: circle or what needs one"""
    val, on = {}, set()

    def of(i):
        if i in val: return val[i]
        if i in on: raise RecursionError
        on.add(i)
        s = 0
        for t in lines[i][1]:
            if isinstance(t, tuple):
                k, name = t
                c = [j for j in range(i) if lines[j][0] == name][-1:] or [j for j in range(i + 1, len(lines)) if lines[j][0] == name][:1]
                if not c: raise KeyError
                s += k * of(c[0])
            else: s += t
        on.discard(i)
        val[i] = s
        return s
    out = []
    for i in range(len(lines)):
        try: out.append(of(i))
        except (RecursionError, KeyError): out.append(None); on.clear()
    return out


rnd = random.Random(5)
wrong = 0
for t in range(40):
    names = [c + (str(rnd.randrange(3)) if rnd.random() < .4 else '') for c in rnd.sample('ABCDFGHJKLMNPQRSTUVW', 12)]
    L = [(rnd.choice(names), [rnd.randrange(-9, 10)] + [(rnd.randrange(1, 4), rnd.choice(names)) for _ in range(rnd.choice([0, 0, 1, 1, 2]))]) for _ in range(30)]
    text = ''.join('= %s = %d%s\n' % (n, e[0], ''.join('+%d*%s' % x for x in e[1:])) for n, e in L)
    r, want = doc(text), model(L)
    for i, v in enumerate(want):
        got = r.get(i + 1, '')
        if (got != '| %d' % v) if v is not None else ('!' not in got): wrong += 1; last = (text, i + 1, got, v)
check('40 random documents, 1200 lines', not wrong, wrong and last)

# ---- 3. each kind of line
r = doc('= 1/3\n= 1/3 as decimal\n= 2/3 to 3 sf\n= 9.996 to 3 sf\n= 0.000123456 to 2 sf\n= 2.5 to 0 dp\n= 1234567 to 3 sf\n= sqrt(8)\n= 0.1+0.2=0.3\n= sin(30)\n= -3^2\n= 5 nCr 2\n')
check('answers', [r[i] for i in range(1, 13)] == ['| 1/3', '| 0.3333333333', '| 0.667', '| 10.0', '| 0.00012', '| 3', '| 1230000', '| 2sqrt(2)', '| 1', '| 0.5', '| -9', '| 10'], r)
r = doc('= radians\n= sin(pi/6)\n')
check('radians', r[2] == '| 1/2', r)
r = doc('= A = 3\n= solve x^2 = A^2\n= solve V^2 = 16+2*A*S for S\n= V = 10\n= solve 2*sin(y) = 1 for y from 0 to 360\n= solve x^2 = -1\n= solve x = 1 for q+1\n')
check('equations', r[2] == '| -3 | 3' and r[3] == '| 14' and r[5] == '| 30 | 150' and 'No solution' in r[6] and 'one letter' in r[7], r)
r = doc('= table x^2, 2x from 0 to 3 step 1.5\n= graph 1/x from -5 to 5\n= table x from 0 to 1000 step 1\n= graph x from 5 to 0\n= table x from 0 to 1 step 0\n')
check('a table', r[1] == '0 0 0 1.5 2.25 3 3 9 6', r)
check('graph and table limits', all('!' in r[i] for i in (3, 4, 5)) and '-5..5' in r[2], r)
r = doc('= P = 0.03\n= if P < 0.05: Reject | Keep\n= if P: x\n= P < 0.02\n', (1, '= P = 0.06'))
check('if', 'Reject' in r[0][2] and '!' in r[0][3] and 'Keep' in r[1][2] and r[0][4] == '| 0', r)

src = open(os.path.join(HERE, '..', 'src', 'doc.c'), encoding='utf-8').read()


def example(name):
    body = src.split('static char const %s[] =' % name, 1)[1].split(';\n', 1)[0]
    return ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', body)).replace('\\n', '\n')


def answers(name):
    t = example(name).split('\n')
    r = doc('\n'.join(t))
    return {l: r[i + 1] for i, l in enumerate(t) if i + 1 in r}


a = answers('suvat')
get = lambda a, start: next((v for l, v in a.items() if l.startswith(start)), None)
u, acc, t = 5, 2, 4
check('example: motion', get(a, '= V =') == '| %d' % (u + acc * t) and get(a, '= S =') == '| %d' % (u * t + acc * t * t / 2) and get(a, '= V^2') == '| 1', a)
z = get(a, '= solve').split('|')
check('... when 100 m', len(z) == 2 and 'sqrt(17)' in z[1] or abs(float(eval(z[1].replace('sqrt', 'math.sqrt'))) - (-u + math.sqrt(u * u + 2 * acc * 100)) / acc) < 1e-9, z)
a = answers('test')
p = sum(math.comb(20, k) for k in range(15, 21)) / 2 ** 20
check('example: hypothesis test', get(a, '= Q') == '| %.4f' % p and 'Reject H0' in get(a, '= if') and 'Do not' not in get(a, '= if'), a)
a = answers('titration')
T = (23.45 + 23.55) / 2; n = 0.1 * T / 1000
check('example: titration', [get(a, s) for s in ('= T', '= N', '= M', '= K')] == ['| %.2f' % T, '| %.5f' % n, '| %.5f' % (2 * n), '| %.3f' % (2 * n / 0.025)], a)

# ---- 4. the page
A = '# Title\nSome *odd*   text  \n= U = 5 from 0 to 10 step 1\n= V = 2*U\n\n## Next\n[go](B.md) x\n= graph V*x from 0 to 5\n![pic](P.png)\nlast'
B = '# Bee\n[back](A.md#Next) and [here](#Low)\n' + 'line\n' * 30 + '## Low\n= 1+1\n'


def png(w=8, h=8):
    raw = b''.join(b'\0' + b'\xff\0\0' * w for _ in range(h))
    ch = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b'')


def fresh(a=A, b=B):
    d = store(A_md=a, B_md=b)
    open(os.path.join(d, 'My files', 'P.png'), 'wb').write(png())
    return d


d = fresh()
c, f, s = run(MY + 'OK PGDOWN PGDOWN PGUP BACK BACK', d)
check('looked at, not changed: the same bytes', c == 0 and back(d) == A.encode(), back(d))
for eol, bom in (('\r\n', b''), ('\n', b'\xef\xbb\xbf'), ('\r\n', b'\xef\xbb\xbf')):
    d = store(A_md=bom + A.replace('\n', eol).encode())
    run(MY + 'OK DOWN DOWN RIGHT BACK BACK', d)
    want = bom + A.replace('= U = 5 ', '= u=6 ').replace('\n', eol).encode()
    got = back(d)
    check('a slider moved, only its line is another (%r, %d)' % (eol, len(bom)), re.sub(rb'= [Uu] ?= ?6 ', b'= u=6 ', got) == want, got)
d = fresh()
c, f, s = run(MY + 'OK DOWN DOWN RIGHT RIGHT RIGHT SHIFT BACK BACK BACK', d)
check('a slider moved far is one Undo', re.search(rb'= U = 5 from', back(d)), back(d))
c, f, s = run(MY + 'OK DOWN DOWN RIGHT RIGHT', d)
check('... and what depends on it follows', re.search(r'MATH .*14', s[-1]) or '14' in s[-1], s[-1][-500:])
d = fresh()
run(MY + 'OK DOWN DOWN DOWN 1 PLUS 2 EXE 4 MUL 5 EXE BACK BACK BACK', d)
check('typed lines go in under each other', b'\n= V = 2*U\n= 1 + 2\n= 4*5\n\n## Next' in back(d), back(d))
d = fresh()
run(MY + 'OK DOWN DOWN 7 EXE DOWN BACK BACK', d)
check('a digit on a number changes it', re.search(rb'= [uU] = 7 from 0 to 10 step 1\n', back(d)), back(d))
d = fresh()
run(MY + 'OK DOWN DOWN DOWN DEL OK BACK BACK', d)
check('a line deleted', b'V = 2' not in back(d) and back(d).count(b'\n') == A.count('\n') - 1, back(d))
run(MY + 'OK DOWN DOWN DOWN DEL OK SHIFT BACK SHIFT OK SHIFT BACK BACK BACK', fresh())
d = fresh()
run(MY + 'OK DOWN DOWN DOWN DEL OK SHIFT BACK BACK BACK', d)
check('... and Undo puts it back', back(d) == A.encode(), back(d))
d = fresh()
c, f, s = run(MY + 'OK DOWN DOWN DOWN DOWN DOWN OK', d)
check('OK follows a link', 'Bee' in s[-1], s[-1])
c, f, s = run(MY + 'OK DOWN DOWN DOWN DOWN DOWN OK BACK', d)
check('BACK comes back from it, to the same line', 'Next' in s[-1] and 'Bee' not in s[-1], s[-1])
c, f, s = run(MY + 'DOWN OK DOWN OK DOWN OK', d)
check('a link to a heading', '1+1' in s[-1] or 'Low' in s[-1], s[-1])
c, f, s = run(MY + 'OK DOWN DOWN DOWN DOWN DOWN DOWN DOWN', d)
check('a picture', b'\xff\0\0' * 6 in f or 'P.png' not in s[-1], s[-1])
c, f, s = run(MY + 'OK DOWN DOWN DOWN DOWN DOWN DOWN OK BACK BACK BACK', d)
check('a graph over the screen and back', c == 0 and back(d) == A.encode(), s[-1])
d = fresh()
run(MY + 'OK DOWN EXE EXE XTT BACK BACK BACK', d)
check('words in the text editor', b'text  \nA\n= U = 5' in back(d) or b'\nA\n' in back(d) or b'\na\n' in back(d), back(d))
d = store(A_md='just words\n')
c, f, s = run(MY + 'OK TOOLS', d)
check('a plain note offers Edit', 'Edit' in s[-1], s[-1])
run(MY + 'OK TOOLS DOWN DOWN EXE 1 PLUS 1 EXE BACK BACK BACK', d)
check('... and becomes a document', b'just words\n= 1 + 1' in back(d), back(d))
d = store(A_md='y = (x+1)^2\n= x^2+2x+1\n= (x+1)(x+1)\n')
c, f, s = run(MY + 'OK', d)
check("a note's own working, an = under an =, stays a note", 'no value' not in s[-1] and 'x^2+2x+1' in s[-1], s[-1])
d = store(A_txt='x\n')
run(MY + 'OK TOOLS DOWN DOWN EXE XTT BACK OK BACK', d)
check('a .txt opens the text editor', back(d, 'A.txt') != b'x\n', back(d, 'A.txt'))
d = store()
for i, name in ((2, 'MOTION'), (3, 'HYPOTHESIS TEST'), (4, 'TITRATION')):
    c, f, s = run(MY + 'TOOLS 4 %d EXE BACK BACK' % i, d)
    check('example made: ' + name, c == 0 and back(d, name + '.md') == example(('suvat', 'test', 'titration')[i - 2]).encode(), back(d, name + '.md'))
d = store(A_md='x')
run('OK 1 PLUS 2 EXE TOOLS ' + 'DOWN ' * 8 + 'EXE EXE', d)
check('Copy to Document', back(d) == b'x\n= 1 + 2\n', back(d))
c, f, s = run(MY + 'TOOLS', store(A_md='x'), SIM_NOPART='docs')
check('without its part: not offered', 'New Document' not in s[-1] and 'Search' in s[-1], s[-1])
c, f, s = run(MY + 'OK', store(A_md='= 1+1\n'), SIM_NOPART='docs')
check('... and a document is text', c == 0 and '1+1' in s[-1] and 'MATH' not in s[-1], s[-1])

# ---- 5. the file
d = fresh()
c, f, s = run(MY + 'OK DOWN DOWN DOWN 1 PLUS 2 SHIFT AC', d)
check('off with a line half typed: it is there', b'= 1 + 2' in back(d), back(d))
d = fresh()
run(MY + 'OK DOWN DOWN RIGHT HOME', d)
check('HOME saves', re.search(rb'= [Uu] = 6', back(d)), back(d))
bad, kinds = [], set()
new = re.compile(rb'= [Uu] = 6 from')
for cut in range(1, 9):
    d = fresh()
    run(MY + 'OK DOWN DOWN RIGHT BACK BACK', d, SIM_CUT=cut, SIM_CUTIN='My files')
    run(MY + 'BACK', d)                     # (the next start: My files puts back what is whole)
    got = back(d)
    if got is None or not (got == A.encode() or (new.search(got) and got.endswith(b'last'))): bad.append((cut, got and got[:60]))
    kinds.add(got == A.encode())
    if any(x.endswith('.cgt') for x in os.listdir(os.path.join(d, 'My files'))): bad.append((cut, 'left over'))
check('the power cut at any write: the old document or the new one', not bad and len(kinds) == 2, (bad, kinds))
d = fresh()
c, f, s = run(MY + 'OK DOWN DOWN RIGHT BACK', d, SIM_FILEFAIL='write:-36')
check('storage full: said, and asked', back(d) == A.encode() and 'Not saved' in s[-1], s[-1])
rnd = random.Random(9)
bad = []
for i in range(40):
    b = bytearray((A + '\n' + B).encode())
    for _ in range(rnd.randrange(1, 30)): b[rnd.randrange(len(b))] = rnd.randrange(256)
    d = store(A_md=bytes(b[:rnd.randrange(1, len(b))]))
    c, f, s = run(MY + 'OK DOWN DOWN PGDOWN TOOLS BACK PGDOWN PGDOWN BACK BACK', d)
    if c: bad.append((i, c))
check('40 damaged files: no crash', not bad, bad)
big = ''.join('= A%d = %s\nWords about it.\n' % (i, 'A%d+1' % (i - 1) if i else '1') for i in range(100)) + '= graph x from 0 to 1\n' * 5
r = doc(big, (1, '= A0 = 5'))
check('200 lines, each needing the one before', r[0][199] == '| 100' and r[1][199] == '| 104' and r[1]['n'] == 100, (r[0].get(199), r[1]))
m = int(re.search(r'memory (\d+)', cli('--doc', os.path.join(TMP, 'd.md')).stderr.decode())[1])
check('... in 300 KB of memory (on this PC, its addresses twice as long)', m < 300000, m)
d = store(A_md=big)
c, f, s = run(MY + 'OK DOWN UP 5 EXE PGDOWN BACK BACK', d)
check('... on the page', c == 0 and back(d).startswith(b'= A0 = 5\n') or back(d).startswith(b'= a0 = 5\n'), (c, back(d)[:40]))
shutil.rmtree(TMP, ignore_errors=True)
print('v210doctest: passed %d of %d' % (passed, passed + failed))
sys.exit(failed != 0)
