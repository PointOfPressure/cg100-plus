#!/usr/bin/env python3
"""V210FORMLOOK: the forms in their own look (cgos/src/formview.c, fpic.c; docs/FORMS.md): all of Mechanics in Solve a Question and in the
Formula Solver.
    tests/v210formlooktest.py [-v] [--only look,rows,...]
look   every form, empty, filled in, with long numbers and with minus ones, in six languages and in both letter settings: the simulator says what
       isn't right (CUT: the line over the tabs had to be shortened, OVER: a row's name runs into its value, PIC: a label left out or ink outside
       the drawing's room)
rows   each row has words of its own, a sentence, and every field of the engine is there; each form says what it is, when, and one example
taken  what an empty row is taken as, what is never assumed, directions in words, what is still needed, [DEL] on what to find
tools  What Is This? in lists and forms; BACK out of Tools in every form there is
langs  an answer has the same row, number and place in every language
same   an answer is the engine's own whatever row the cursor is on; 200 openings leave nothing behind
Prints 'passed N of M'."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import scratch, sciplay
A = sys.argv
V, ONLY = '-v' in A, A[A.index('--only') + 1].split(',') if '--only' in A else None
SIM, JOBS = sciplay.SIM, int(os.environ.get('SIM_JOBS', '8'))
passed = total = 0
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print(('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else why))[:700])
def par(f, xs):
    with ThreadPoolExecutor(JOBS) as ex: return list(ex.map(f, xs))
clean = lambda t: re.sub(r'/\*.*?\*/', '', t, flags=re.S)
TYPES = [t.strip() for t in clean(open('../src/x_solve.h').read()).split('enum { XS_STAT')[1].split('}')[0].split(',')]
TYPES = ['XS_STAT'] + [t for t in TYPES if t]
LOOKS = open('../src/x_look.c').read() + open('../src/x_flook.c').read()
MOVED = sorted({TYPES.index(t) for t in re.findall(r'case (XS_\w+):', LOOKS)})
FORMULA = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 17, 18, 19, 20, 21, 22, 23]        # (x_xlook.c: the Formula Solver's forms for mechanics)
LANGS = ['', 'fr', 'es', 'pt', 'it', 'nl']

def env(**more):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update({k: str(v) for k, v in more.items()})
    return e
def forms(script, **more):
    """sim/forms.inc: a form opened as somebody has it, filled in, and then keys"""
    text = '\n'.join('\t'.join(str(w).replace('\n', '\\n') for w in l) for l in script) + '\n'
    p = subprocess.run([SIM], input=text.encode('latin-1'), capture_output=True, timeout=600, env=env(SIM_APP='forms', SIM_TEXTLOG=1, SIM_MATHLOG=1, **more))
    return p.returncode, p.stderr.decode('latin-1')
def shown(engine, n, values, keys, **more):
    put = [('set', i, v) for i, v in sorted(values.items(), key=lambda q: (q[1][:1] != '#', q[0]))]
    return forms([('open', engine, n, 1)] + put + [('show', engine, n, keys)], **more)

from v210forms_cases import CASES
MINE = [c for c in CASES if (c[0] == 1 and c[1] in MOVED or c[0] == 2 and c[1] in FORMULA) and c[2] == 0 and isinstance(c[3], dict) and len(c) < 5]
number = lambda v: re.fullmatch(r'-?\d+(\.\d+)?', v)

def look():
    walk = 'DOWN ' * 16 + 'NEXTTAB ' + 'DOWN ' * 8 + 'FORMAT EXE'
    kinds = [('filled in', lambda v: v), ('long', lambda v: {i: x if x[:1] == '#' or not number(x) else '%.4f' % (float(x) + (.3719 if abs(float(x)) < 1000 else 0)) for i, x in v.items()}),
             ('minus', lambda v: {i: '-' + x if number(x) and x[0] != '-' and x != '0' else x for i, x in v.items()})]
    first = {}
    for c in MINE: first.setdefault(c[:2], c)
    jobs = [(c[0], c[1], {}, 'empty', l, s) for c in first.values() for l in LANGS for s in (0, 1)]
    jobs += [(c[0], c[1], f(c[3]), k, '', s) for c in MINE for k, f in kinds for s in (0, 1)]
    jobs += [(c[0], c[1], c[3], 'filled in', l, s) for c in MINE for l in LANGS[1:] for s in (0, 1)]
    def one(j):
        e = {'SIM_LANG': j[4]} if j[4] else {}
        return shown(j[0], j[1], j[2], walk, SIM_SMOOTHALL=j[5], **e)
    for j, (rc, t) in zip(jobs, par(one, jobs)):
        bad = [l for l in t.split('\n') if l[:5] == 'OVER ' and l[5:] or l[:4] == 'CUT ' and l[4:11] != 'Under 1' or l[:4] == 'PIC ' and int(l.split()[1]) >= 50]
        check('look: %d/%d %s, %s%s: %s' % (j[0], j[1], j[3], j[4] or 'en', ', Smooth Text' * j[5], j[2]), rc == 0 and not bad, (rc, sorted(set(bad))[:6]))

def last(t):
    """the last screen: one line of text a row, its words from left to right"""
    f, rows = re.split(r'(?m)^(?=TEXT 4 25 )', t)[-1], {}
    for m in re.finditer(r'(?m)^TEXT (\d+) (\d+) (.*)$', f):
        k = next((q for q in rows if abs(q - int(m[2])) <= 3), int(m[2]))
        rows.setdefault(k, []).append((int(m[1]), m[3]))
    return [' '.join(s for x, s in sorted(r)) for y, r in sorted(rows.items())]

def rows():
    of = {}
    for e, l in ((1, MOVED), (2, FORMULA)):
        for n in l:
            for how in ((0, 2) if (e, n) == (1, TYPES.index('XS_VTGRAPH')) else (0,)): of[e, n, how] = None
    outs = par(lambda k: forms([('open', k[0], k[1], k[2] if k[2] else 1), ('show', k[0], k[1], 'DOWN')], **({'SIM_SUBJ': 'gcse=aqa'} if k[2] else {})), list(of))
    for k, (rc, t) in zip(of, outs):
        name = 'rows: %d/%d' % k[:2] + (' GCSE' if k[2] else '')
        head = re.search(r'(?m)^LOOK\t(.*)\t(.*)\t(.*)\t(.*)$', t)
        r = [l.split('\t') for l in re.findall(r'(?m)^LOOKROW\t(.*)$', t)]
        nf = re.search(r'(?m)^LOOKEND\t(\d+)', t)
        check(name + ' has its look', bool(head and r and nf), (rc, t[-200:]))
        if not (head and r and nf): continue
        check(name + ': what it is, when, one example', all(len(x) > 15 for x in head.groups()[1:]), head.groups())
        check(name + ': every field once', sorted(int(x[0]) for x in r) == list(range(int(nf[1]))) or sorted(set(range(int(nf[1]))) - {int(x[0]) for x in r}) == HEADS.get(k[:2], []) and len({x[0] for x in r}) == len(r), (nf[1], sorted(int(x[0]) for x in r)))
        for f, flags, words, sym, says in (x[:5] for x in r):
            for w in words.split('|'): '|' in words and not w or check(name + ' row %s: words, not a letter' % f, len(re.sub(r'[^A-Za-z]', '', w)) >= 4 or w in WORDS, w)
            check(name + ' row %s: a sentence' % f, len(says) > 5 and says != words, says)
            check(name + ' row %s: no key everybody knows, no full stop at the end' % f, not re.search(r'\bEXE\b|\bOK\b|\bDOWN\b', says) and not says.endswith('.'), says)
HEADS = {}
WORDS = {'Mass', 'Time', 'Pull', 'From', 'To', 'Add'}

S = lambda n: TYPES.index('XS_' + n)
def taken():
    """what is asked, typed as the question gives it; then what the answer says (worked out by hand here: g=9.8)"""
    import math
    s, c, g = .5, math.sqrt(3) / 2, 9.8
    n3 = lambda v: ('%.3g' % v) if v < 1000 else str(int(float('%.3g' % v)))
    T = [
     ('30 degrees, 5 kg: smooth', S('SLOPE'), {0: '30', 1: '5'}, ['Taken as smooth', 'Acceleration a 4.9 m/s.* down', 'Normal reaction R ' + n3(5 * g * c)], []),
     ('no mass needed', S('SLOPE'), {0: '30'}, ['Taken as smooth', 'Acceleration a 4.9 m/s.* down'], ['needed']),
     ('sliding down at 2: friction found', S('SLOPE'), {0: '30', 1: '5', 5: '-2'}, ['Coeff. of friction .* ' + n3((g * s - 2) / (g * c))], ['Taken as smooth']),
     ('speeds up the slope with no pull: no mu', S('SLOPE'), {0: '30', 1: '5', 5: '2'}, ["With no pull it can't speed up"], ['Show Working']),
     ('no angle: flat, and it says so', S('SLOPE'), {3: '0.6', 4: '600', 5: '0'}, ['Taken as flat ground', 'Normal reaction R 1000 N'], []),
     ('a beam with nothing on it is not light', S('MOMENTS'), {1: '7', 3: '1.4', 4: '2'}, ['Still needed'], ['Show Working']),
     ('its mass from a reaction', S('MOMENTS'), {1: '7', 3: '1.4', 4: '2', 9: '4*9.8'}, ["Beam's mass M 9.6"], ['Taken']),
     ('with a load it is light', S('MOMENTS'), {1: '7', 3: '1.4', 4: '2', 5: '10', 6: '3'}, ['Taken as a light beam', 'Reaction at support 1 .* ' + n3(98 * 2 / 3.6)], []),
     ('a pulley with two hanging: nothing to be smooth', S('CONNECT'), {0: '#0', 1: '3', 2: '2'}, ['Acceleration a 1.96', 'Tension T 23.5'], ['Taken']),
     ('two of five', S('SUVAT'), {0: '10', 1: '2'}, ['Still needed: one more value'], ['Show Working']),
     ('five that do not agree', S('SUVAT'), {0: '10', 1: '2', 2: '3', 3: '100'}, ["These don't fit together"], ['Show Working']),
     ('the letter first', S('FMA'), {1: '1.6', 2: '-5', 3: 'k', 4: '5k', 8: '3.2', 9: '12'}, ['k 8.8', 'Mass m 3.25'], []),
    ]
    outs = par(lambda j: shown(1, j[1], j[2], 'NEXTTAB'), T)
    for j, (rc, t) in zip(T, outs):
        l = last(t); a = '\n'.join(l)
        check('taken: ' + j[0], rc == 0 and all(re.search(w, a) for w in j[3]) and not any(re.search(w, a) for w in j[4]), l)
    l = last(shown(1, S('FMA'), T[-1][2], 'NEXTTAB')[1])
    check('taken: what was typed as a letter is the first answer', l[1].startswith('k 8.8'), l)
    # rows that a letter brings, and the direction in words, changed with LEFT and RIGHT
    a, b = ('\n'.join(re.findall(r'(?m)^TEXT \d+ \d+ (.*)$', shown(1, S('VARACC'), {0: '#2', 1: f}, 'DOWN ' * 9)[1])) for f in ('3kt^2-2kt+1', '3t^2-2t+1'))
    check('taken: a letter in the formula brings "Also given"', 'Its value' in a and 'Its value' not in b, '')
    for keys, want in (('DOWN DOWN DOWN DOWN DOWN 2 EXE', 'up'), ('DOWN DOWN DOWN DOWN DOWN 2 EXE UP RIGHT', 'down'), ('DOWN DOWN DOWN DOWN DOWN 2 EXE UP LEFT', 'down'), ('DOWN DOWN DOWN DOWN DOWN 2 EXE UP RIGHT RIGHT', 'up')):
        l = [x for x in last(shown(1, S('SLOPE'), {0: '30', 1: '5'}, keys)[1]) if x.startswith('Acceleration')]
        check('taken: a direction in words: ' + keys, l and re.search(r'\b2 m/s\S* %s' % want, l[0]), l)
    # the Working says what was taken
    t = shown(1, S('SLOPE'), {0: '30', 1: '5'}, 'NEXTTAB EXE')[1]
    check('taken: the Working says it too', 'Taken as smooth' in t.split('KEY EXE')[-1], t[-300:])
    # the answer from any row with one key, and what was typed is still there after
    for k in range(0, 12, 3):
        l = last(shown(1, S('SLOPE'), {0: '30', 1: '5'}, 'DOWN ' * k + 'NEXTTAB')[1])
        check('taken: answer from row %d' % k, any('4.9' in x for x in l), l)
    l = last(shown(1, S('SLOPE'), {0: '30', 1: '5'}, 'NEXTTAB BACK')[1])
    check('taken: back with the values', any(x.startswith('Mass m') and '5' in x for x in l), l)

def tools():
    """BACK out of TOOLS, and each thing in it, in every form there is (it once crashed in the forms that have no look yet)"""
    EDX = range(S('NAPPROX'), len(TYPES))       # (these are on Edexcel's board alone)
    jobs = [(e, n, b) for b in ('0', '1') for e in (1, 2) for n in (int(x) for x in re.findall(r'(?m)^FORM\t\d+\t(\d+)', forms([('list', e)], SIM_BOARD=b)[1])) if b == '1' or e == 2 or n not in EDX]
    check('tools: the forms are listed', len(jobs) > 300, len(jobs))
    walk = 'TOOLS BACK DOWN TOOLS EXE BACK BACK TOOLS DOWN EXE BACK'
    for j, (rc, t) in zip(jobs, par(lambda j: forms([('open', j[0], j[1], 0), ('fill', 1), ('show', j[0], j[1], walk)], SIM_BOARD=j[2]), jobs)):
        check('tools: %d/%d board %s' % j, rc == 0, (rc, t[-200:]))
    mine = [(1, n) for n in MOVED] + [(2, n) for n in FORMULA]
    # with nothing typed only a form that says so (.speaks) is tried: no other would have had an answer
    for more in ({'SIM_BOARD': 0}, {'SIM_BOARD': 1}, {'SIM_SUBJ': 'gcse=aqa'}):
        for j, (rc, t) in zip(mine, par(lambda j: forms([('open', j[0], j[1], 1), ('show', j[0], j[1], 'DOWN')], SIM_TRYEMPTY=1, **more), mine)):
            check('empty: %d/%d %s has nothing to say' % (*j, more), rc == 0 and 'EMPTY 0' not in t, (rc, t[-200:]))
    for j, (rc, t) in zip(mine, par(lambda j: shown(j[0], j[1], {}, 'TOOLS DOWN EXE'), mine)):
        after = t.split('KEY EXE')[-1]
        what = re.search(r'(?m)^LOOK\t[^\t]*\t(\S+ \S+)', t)
        check('tools: %d/%d: What Is This? in TOOLS' % j, what and what[1] in after, after[-300:])
    for j, (rc, t) in zip(mine, par(lambda j: shown(j[0], j[1], {}, 'DOWN DOWN TOOLS EXE'), mine)):
        r = [l.split('\t') for l in re.findall(r'(?m)^LOOKROW\t(.*)$', t)]
        after = t.split('KEY EXE')[-1]
        check('tools: %d/%d: Input Descriptions has the rows' % j, sum((x[2].split('|')[0].split() or ['?'])[0] in after for x in r) >= min(3, len(r)), after[-300:])

def same():
    """the answers are the engine's own; and 200 openings leave nothing behind"""
    mine = [c for c in MINE if c[0] == 1]
    outs = par(lambda c: (shown(1, c[1], c[3], 'NEXTTAB FORMAT', SIM_ROWS=1), forms([('open', 1, c[1], 0)] + [('set', i, v) for i, v in sorted(c[3].items(), key=lambda q: (q[1][:1] != '#', q[0]))] + [('solve',), ('dump',)])), mine)
    num = lambda t: re.findall(r'\d+\.\d+|\d+', t.replace('\\x87', '-'))
    for c, (a, b) in zip(mine, outs):
        want = [l.split('\t') for l in re.findall(r'(?m)^ANS\t(.*)$', b[1])]
        want = [w for w in want if len(w) > 4 and w[1] and w[4] not in ('nan', '-nan') and '.' in w[4]]
        got = '\n'.join(re.findall(r'(?m)^TEXT 4 \d+ (.*)$', a[1]))
        there = [float(x) for x in re.findall(r'\d+\.\d+|\d+', got)]
        miss = [w for w in want if not any(abs(abs(float(w[4])) - x) <= 1e-6 * max(1, x) for x in there)]
        check('same: 1/%d %s' % (c[1], c[3]), a[0] == b[0] == 0 and not miss, (miss[:3], got[-300:]))
    # a key while it is worked out what the form will find: nothing half made is kept, the answer is the same
    c = next(c for c in MINE if c[1] == S('SLOPE'))
    whole = last(shown(1, c[1], c[3], 'DOWN NEXTTAB')[1])
    for at in (1, 2, 5, 9, 20, 40, 80, 160):
        rc, t = shown(1, c[1], c[3], 'DOWN NEXTTAB', SIM_STOPAT='%d:1' % at)
        check('same: stopped at look %d' % at, rc == 0 and last(t) == whole, (rc, last(t)))
    l = last(shown(1, c[1], c[3], 'DOWN NEXTTAB', SIM_STOPAT='5:2')[1])
    check('same: AC while the answer is worked out: Break, over the form as it was', 'Break' in l and 'Slope angle' in '\n'.join(l), l)
    for n in (S('SLOPE'), S('CONNECT'), S('VARACC'), MOVED[-1]):
        c = next(c for c in MINE if c[:2] == (1, n))
        once = [('open', 1, n, 1)] + [('set', i, v) for i, v in sorted(c[3].items(), key=lambda q: (q[1][:1] != '#', q[0]))] + [('show', 1, n, 'NEXTTAB BACK BACK'), ('close',)]
        m = [int(x) for x in re.findall(r'(?m)^USED\t(\d+)', forms(once * 120 + [('used',)] + once * 200 + [('used',)])[1])]
        check('same: 200 openings of 1/%d leave nothing' % n, len(m) == 2 and m[1] - m[0] < 2000, m)

def engines():
    """what a student's questions broke in the engines (values worked out by hand; g=9.8)"""
    # two discs, one velocity after: momentum as a whole, 2(3i+j)+(-i+2j)=2(2i+0.5j)+v
    l = last(shown(1, S('MOBL'), {0: '2', 1: '1', 3: '(3,1)', 4: '(-1,2)', 5: '(2,0.5)'}, 'NEXTTAB')[1])
    a = '\n'.join(l).replace('\\x7fP', 'i')
    check('engines: both parts of a velocity change', 'Velocity of B after i+3j' in a and 'Impulse on A -2i-j' in a and 'Size of the impulse 2.24' in a, l)
    # an elastic string let go up a rough slope: 20 J = (mg sin 30+0.2 mg cos 30)d
    l = last(shown(1, S('MSPR'), {0: '40', 1: '1', 2: '2', 3: '1', 6: '#4', 12: '30', 18: '0.2'}, 'NEXTTAB')[1])
    a = '\n'.join(l)
    check('engines: a spring up a rough slope', 'Slides 1.52 m' in a and 'Speed when slack 2.61' in a, l)
    # the question's own words, from HOME: the form is in the first three rows
    LT = {"A": "XTT", "B": "FRAC", "C": "SQRT", "D": "POW", "E": "SQUARE", "F": "EXP", "G": "COMMA", "H": "SIN", "I": "COS", "J": "TAN", "K": "LPAR", "L": "RPAR", "M": "7", "N": "8", "O": "9", "P": "4", "Q": "5", "R": "6", "S": "MUL", "T": "DIV", "U": "1", "V": "2", "W": "3", "X": "PLUS", "Y": "MINUS", "Z": "0"}
    for words, want in (('ball released from rest', 'Constant Acceleration'), ('stone falls from rest', 'Constant Acceleration'), ('hits the ground', 'Constant Acceleration'), ('car accelerates', 'Constant Acceleration'), ('greatest height', 'Projectile'), ('platform on two supports', 'Moments')):
        keys = 'SHIFT CATALOG ' + ' '.join('DOT' if c == ' ' else LT[c] for c in words.upper())
        p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=60, env=env(SIM_APP='os', SIM_HOMEQ=0, SIM_SUBJ='maths,further', SIM_TEXTLOG=1))
        l = re.findall(r'(?m)^TEXT \d+ \d+ (.*)$', p.stderr.decode('latin-1'))[-14:]
        check('engines: search "%s"' % words, any(want in x for x in l), l)

def fonts():
    """one set of letters a screen: Casio's set close (its own pop-up as it is), or with Smooth Text all smooth"""
    first = {}
    for c in MINE: first.setdefault(c[:2], c)
    walk = 'DOWN DOWN TOOLS EXE BACK TOOLS DOWN EXE BACK NEXTTAB DOWN'
    for s, own in ((0, {'16', '20'}), (1, {'32', '36'})):
        for c, (rc, t) in zip(first.values(), par(lambda c: shown(c[0], c[1], c[3], walk, SIM_SMOOTHALL=s, SIM_FONTLOG=1), first.values())):
            f = re.findall(r'(?m)^FONT (\d+)\n(?:TEXT|MATH) \d+ \d+ (.*)$', t)
            odd = [x for x in f if x[0] not in own and not (s == 0 and x[0] == '0' and x[1] in ('Tools', 'Input Descriptions', 'What Is This?', 'Show Me', 'Practise', 'Assumptions')) and x[1] not in ('Explain, Mechanics', 'Working')]      # (a list of its own; the page Working, which Assumptions opens at once)
            check('fonts: %d/%d%s' % (c[0], c[1], ', Smooth Text' * s), rc == 0 and len(f) > 30 and not odd, odd[:5])

def langs():
    """an answer has the same row, number and place in every language (the engine's labels are put into the language before the look sees them;
    "Speed after" and "Velocity after" are one word in Spanish)"""
    jobs = [(c, l) for c in MINE for l in LANGS]
    def one(j):
        t = shown(j[0][0], j[0][1], j[0][3], 'NEXTTAB', **({'SIM_LANG': j[1]} if j[1] else {}))[1]
        return [(f, m, '' if f == '-2' else re.findall(r'\d+\.?\d*', v)) for f, m, v in re.findall(r'(?m)^LOOKANS\t(-?\d+)\t(\d)\t([^\t]*)\t.*$', t)]
    outs = {(str(c), l): r for (c, l), r in zip(jobs, par(one, jobs))}
    for c, l in jobs:
        a, b = outs[str(c), ''], outs[str(c), l]
        if l: check('langs: %d/%d %s: the same answers: %s' % (c[0], c[1], l, c[3]), a == b, [x for x in zip(a, b) if x[0] != x[1]][:3])

PARTS = ['look', 'rows', 'taken', 'tools', 'same', 'engines', 'fonts', 'langs']
for p in PARTS:
    if (not ONLY or p in ONLY) and p in globals(): globals()[p]()
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
