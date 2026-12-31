#!/usr/bin/env python3
"""V210WORKING: the page a Working is on (workview.c), from the screen: SHOWN of v210workviewtest.txt's Workings at each text size and with Casio's letters.
  pages    DOWN to the end and UP again: every row was on a page, no maths is cut at the foot, the answer is on the last page, UP ends where it began
  words    a row is in one language: "x=2 of x=3" in Dutch, not "van"; a word of one letter is a word; no command name on the page
  letters  units, formulas and names upright, no line that ends in "cos", a part's only step without a number
  moved    a page that scrolls is moved, not drawn again: dot for dot the page as it is when it is drawn whole (SIM_MOVECHECK)
  memory   a heap with no room for it: "Not enough memory", and Calculate goes on
    tests/v210workviewtest.py [-v] [word ...]"""
import os, re, subprocess, sys
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SIM = os.environ.get('SIM', '../sim/build/sim')
VERB, ONLY = '-v' in sys.argv, [a for a in sys.argv[1:] if a[0] != '-']
OPEN = ' EXE TOOLS 5'
SUMS = {
    'by parts': 'CATALOG 2 3 XTT SQUARE SIN XTT RPAR RIGHT 0 RIGHT SHIFT 7' + OPEN,
    'a quadratic': 'XTT SQUARE MINUS 5 XTT PLUS 6 SHIFT LPAR 0' + OPEN,
    'an identity': 'SIN 2 XTT RPAR DIV SIN XTT RPAR PLUS COS 2 XTT RPAR DIV COS XTT RPAR SHIFT LPAR 3' + OPEN,
    'surds': 'XTT SQUARE MINUS 5 XTT PLUS 1 SHIFT LPAR 0' + OPEN,
    'a trig equation': '2 SIN XTT RPAR SQUARE PLUS 3 COS XTT RPAR SHIFT LPAR 3' + OPEN,
}
SIZES = {'small': {'SIM_TEXTSIZE': '0'}, 'normal': {}, 'large': {'SIM_TEXTSIZE': '2'}, 'Casio': {'SIM_SMOOTHTEXT': '0'}}
LOOKS = dict(SIZES, dark={'SIM_THEME': '2'})
COMMAND = re.compile(r'\b(integrate|diff|solve|trigsolve|expand|factor|simplify)\(')
FAIL_C = """#include <stdlib.h>
#include <string.h>
#include <stdio.h>
extern void *__libc_malloc(size_t);
void *malloc(size_t s) { return s > 40000 && s < 60000 ? 0 : __libc_malloc(s); }
"""

def run(keys, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(dict(dict(SIM_APP='calc', SIM_RAD='1', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_LOWER='1'), **env))
    for k in [k for k, v in e.items() if k.startswith('SIM_') and not v]: del e[k]
    return subprocess.run([SIM] + keys.split(), env=e, capture_output=True)
def pages(p):
    """after each key: ([(kind, x, y, text) as drawn], [the rows whole])"""
    out = []
    for l in p.stderr.decode('latin1').split('\n'):
        if l.startswith('KEY '): out.append(([], [])); continue
        m = re.match(r'(TEXT|MATH) (-?\d+) (-?\d+) (.*)', l)
        if not m or not out: continue
        if m[1] == 'TEXT' and m[2] == '900': out[-1][1].append(m[4])
        else: out[-1][0].append((m[1], int(m[2]), int(m[3]), m[4]))
    return out
def body(page): return [(k, x, y, t) for k, x, y, t in page[0] if y > 20 and t]
def dark_foot(p):
    """the page's last line of dots, without the bar at the right and the sign for more: is there anything on it?"""
    d = p.stdout[p.stdout.index(b'P6'):]
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', d)
    w, h = int(m[1]), int(m[2])
    at = lambda x, y: d[m.end() + 3 * (y * w + x):][:3]
    ground = at(395 - 20, 100)
    y = 23 + 0 and 0 or h - 1
    return any(sum(abs(a - b) for a, b in zip(at(x, y), ground)) > 200 for x in range(10, 355))

def paged(name, size):
    keys, bad, n = SUMS[name], [], 14
    env = SIZES[size]
    p = run(keys + ' DOWN' * n + ' UP' * n, **env)
    pg = pages(p)
    if p.returncode or len(pg) < 2 * n + 1: return ['the simulator: %d' % p.returncode]
    pg = pg[-2 * n - 1:]
    first, last = body(pg[0]), body(pg[n])
    if not first or not pg[0][1]: return ['no page']
    if body(pg[n - 1]) != last: bad.append('%d DOWN are not the end' % n)
    if body(pg[-1]) != first: bad.append('UP does not end where DOWN began')
    flat = lambda t: re.sub(r'[ :,]', '', t)
    seen = {t for q in pg[:n + 1] for _, _, _, t in body(q)}
    want = [r for r in pg[0][1]]
    text = ''.join(sorted(flat(t) for t in seen))
    for r in want:                          # (its parts are lines of their own: each of them was on some page)
        parts = [flat(x) for x in re.split(r': |, | or ', r) if flat(x)]
        for x in parts:
            if x not in text and not any(flat(t) and flat(t) in x for t in seen): bad.append('never on a page: ' + x)
    if COMMAND.search(' '.join(want)): bad.append('a command: ' + COMMAND.search(' '.join(want))[0])
    if any(a == b for a, b in zip(pg[0:n], pg[1:n + 1]) if body(a) != last): bad.append('a DOWN that does nothing')
    for k in range(0, n + 1):
        q = body(pg[k])
        if q and q[-1][0] == 'MATH' and q[-1][3]:
            if dark_foot(run(keys + ' DOWN' * k, **env)): bad.append('page %d: maths cut at the foot: %s' % (k, q[-1][3]))
        if q == last: break
    return bad

WORDS = [   # keys, language, what has to be there, what must not
    ('a quadratic', 'nl', ['x=2 of x=3', 'Ontbind'], [' van x']), ('a quadratic', 'fr', ['x=2 ou x=3'], [' or ', ' of ']),
    ('a quadratic', 'es', ['x=2 o x=3'], [' or ']), ('a quadratic', 'it', ['x=2 o x=3'], [' or ']), ('a quadratic', 'pt', ['x=2 ou x=3'], [' or ']),
    ('by parts', 'fr', ['Par parties', 'Encore par parties'], ['By parts']), ('by parts', 'nl', ['Partieel'], ['By parts']), ('by parts', 'es', ['Por partes'], ['By parts']),
    ('by parts', 'it', ['Per parti'], ['By parts']), ('by parts', 'pt', ['Por partes'], ['By parts']),
    ('an identity', 'nl', ['Dus cos', 'min deze'], ['So cos', ' van cos']), ('an identity', 'fr', ['Donc cos'], ['So cos']), ('an identity', 'es', ['que cos'], ['So cos']),
]
def words(name, lang, want, never):
    p = run(SUMS[name] + ' DOWN' * 12, SIM_LANG=lang)
    t = '\n'.join(x.replace('\\x90', 'x') for q in pages(p) for x in q[1] + [b[3] for b in body(q)])
    return ['not there: ' + w for w in want if w not in t] + ['there: ' + w for w in never if w in t]
def one_letter():
    """Spanish "o" is drawn as a word, by the letters of the words: with the row's "o" italic it is maths, and "x = 2 o x = 3" is one line of it"""
    p = pages(run(SUMS['a quadratic'], SIM_LANG='es'))[-1]
    return [] if any(k == 'TEXT' and ' o ' in t for k, _, _, t in body(p)) else ['"o" is a letter of the maths']
LETTERS = [     # app, keys, drawn as words (whole runs), rows that have to be there, what no row may be
    ('os', 'units', 'LEFT LEFT LEFT OK' + ' DOWN' * 16 + ' OK DOWN DOWN DOWN DOWN OK DOWN 4 DOT 5 0 EXE DOWN 1 DOT 0 0 EXE NEXTTAB UP EXE', [' kHz ', ' Hz'], ['=2\\xa94500=9000 Hz =9.00 kHz'], []),
    ('os', 'chemistry', 'CATALOG 4 6 XTT SQRT DIV COS MUL SQUARE EXE DOWN DOWN EXE DOWN EXE 0 DOT 8 1 8 EXE DOWN EXE', ['Mr of CO\xe5\xd2 ', ' mol'], [], []),
    ('os', 'one line', 'HOME CATALOG COMMA SQUARE 9 7 SQUARE DIV 6 COS SQRT DOT MUL SQUARE 5 1 SQUARE 8 SQRT SQUARE EXE DOWN DOWN 1 0 0 EXE 0 DOT 9 EXE EXE 2 0 EXE NEXTTAB', [], ['First past 20: n=17'], []),
    ('os', 'cos 2x stays', 'HOME CATALOG 5 1 SQUARE MUL DIV COS 9 8 EXE 6 DOT MUL COS 8 EXE 3 SIN 2 XTT PLUS 3 0 RPAR MINUS 4 COS 2 XTT PLUS 3 0 RPAR EXE EXE EXE' + ' DOWN' * 7 + ' NEXTTAB TOOLS EXE',
     ['(a) '], ['+R sin\\xe6@ cos(2\\x90+30)'], [' cos', ' sin']),
    ('os', 'a part with one step, cm', 'HOME CATALOG SIN COS MUL DIV 9 COMMA 6 XTT 7 EXE 0 EXE 4 EXE 5 EXE 2 EXE 1 5 EXE' + ' DOWN' * 12 + ' 2 DOT 5 EXE 8 EXE EXE TOOLS EXE', ['Total', '(b) The bars in cm'], ['Total'], []),
    ('os', 'integrating factor', '2' + ' DOWN' * 9 + ' EXE DOWN DOWN DOWN EXE XTT MINUS ALPHA MINUS EXE 0 EXE 1 EXE EXE TOOLS 3', ['Linear', ' with '],
     ['(dy)\\xb9(dx)+Py=Q with P=1', 'Integrating factor e^(\\xe6\\xbbPdx)=e^(\\x90)'], []),
    ('os', 'two equations', '2' + ' DOWN' * 9 + ' EXE DOWN DOWN DOWN EXE TOOLS EXE' + ' DOWN' * 8 + ' EXE NEXTTAB TOOLS 6', ['Exact Solution'], ["x''=px'+qy'"], ['{x=']),
]
def letters(app, name, keys, up, rows, never):
    """units, formulas and names are upright, a row stays in one piece where it can"""
    p = run(keys, SIM_APP=app, SIM_UPLOG='1', SIM_RAD='1' if '2 DOWN' in keys[:6] else '', SIM_SUBJ='maths,physics,chemistry' if name == 'chemistry' else '', SIM_PRSEED='3',
            SIM_ALLROWS='1' if 'cm' in name else '', SIM_BOARD='1' if keys[:4] == 'HOME' else '')
    err = p.stderr.decode('latin1')
    ups = [l[3:] for l in err[err.rfind('\nKEY '):].split('\n') if l.startswith('UP ')]
    got = [t for _, _, _, t in body(pages(p)[-1])]
    return ['not upright: %r in %r' % (w, ups) for w in up if w not in ups] + ['no row: ' + w for w in rows if w not in got] + ['a row: ' + g for g in got for w in never if g.endswith(w) or g.startswith(w)]
LISTS = [      # app, keys, the row, what the CAS writes for an app as (a, b): two answers, not a point
    ('equation', 'UP EXE DOWN EXE 1 EXE MINUS 3 EXE 2 EXE XTT EXE 0 EXE 1 EXE NEXTTAB TOOLS EXE', '', 'Roots m=1, 2'),
    ('gt', 'XTT SQUARE PLUS 5 EXE SQRT XTT RIGHT EXE UP UP TOOLS UP UP EXE NEXTTAB TOOLS EXE', '', '\\x90=\\x86(y-5) or \\x90=\\x87\\x86(y-5)'),
    ('gt', 'XTT SQUARE PLUS 5 EXE SQRT XTT RIGHT EXE UP UP TOOLS UP UP EXE NEXTTAB TOOLS EXE', 'fr', '\\x90=\\x86(y-5) ou \\x90=\\x87\\x86(y-5)'),
    ('gt', 'XTT SQUARE PLUS 5 EXE SQRT XTT RIGHT EXE UP UP TOOLS UP UP EXE NEXTTAB TOOLS EXE', 'nl', '\\x90=\\x86(y-5) of \\x90=\\x87\\x86(y-5)'),
]
def listed(app, keys, lang, row):
    got = [re.sub(' (?=\\\\x90)|(?<=\\)) ', '', t) for _, _, _, t in body(pages(run(keys, SIM_APP=app, SIM_LANG=lang))[-1])]
    return [] if re.sub(' (?=\\\\x90)|(?<=\\)) ', '', row) in got else ['no row %r in %r' % (row, got)]
TYPED = [     # typed, rows that have to be there, what no row may have in it
    ('diff(x^x,x)', ['ln(y)=', '(1)\\xb9(y)', 'Make it the subject'], ['Standard']),
    ('diff(x^sin(x),x)', ['ln(y)=', '(1)\\xb9(y)', 'Make it the subject'], ['Standard']),
    ('integrate(tan(x),x)', ['=ln(sec(x))+c'], ['ln((']),
    ('binomial((1+3x)^(1/2),4)', ['Up to power 4'], [', 4', ',4']),
    ('integrate(1/(1+e^x),x)', ['Put u=0', 'Put u=-1'], ['Put x=']),
    ('solve(abs(2x-1)=5,x)', ['\n(2x-1)=5'], ['abs(', 'Abs(']),
]
def typed(sum_, rows, never):
    """the sum typed as a command: its method, and none of the command's own way of writing"""
    p = run('EXE TOOLS 5' + ' DOWN' * 12, SIM_TYPED=sum_)
    t = '\n'.join(dict.fromkeys(x for q in pages(p)[-13:] for x in q[1] + [b[3] for b in body(q)])).replace('\\x90', 'x').replace('\\x87', '-').replace('\\x99', '-')
    return ['no row: %s in %s' % (w, t) for w in rows if w not in t] + ['there: ' + w for w in never if w in t]
NAMES = ('Put in', 'By parts', 'By parts again', 'Integrate', 'Put the limits in', 'Simplify', 'Factorise')
def no_name_alone(sum_):
    """the last line of a page isn't a step's name without anything under it"""
    p = pages(run('EXE TOOLS 5' + ' DOWN' * 12, SIM_TYPED=sum_))
    return ['alone at the foot: ' + q[-1][3] for q in map(body, p[-13:]) if q and q[-1][0] == 'TEXT' and q[-1][3] in NAMES and q[-1][2] < 206]
def moved(name, look):
    """what by_moving() leaves on the screen, against the same page drawn from nothing"""
    p = run(SUMS[name] + ' DOWN' * 9 + ' UP DOWN UP UP' + ' UP' * 9 + ' PGDOWN PGDOWN PGUP PLUS DOWN DOWN MINUS DOWN UP UP', SIM_MOVECHECK='1', **LOOKS[look])
    m = re.findall(r'^MOVED (.*)', p.stderr.decode('latin1'), re.M)
    return ['the simulator: %d' % p.returncode] if p.returncode else ['nothing moved'] if not m else [x for x in m if 'WRONG' in x]
def memory():
    d = 'out/v210workview'
    os.makedirs(d, exist_ok=True)
    open(d + '/full.c', 'w').write(FAIL_C)
    if subprocess.run(['gcc', '-shared', '-fPIC', '-o', d + '/full.so', d + '/full.c']).returncode: return ['no compiler']
    so = os.path.abspath(d + '/full.so')
    p, q = run(SUMS['by parts'], LD_PRELOAD=so), run(SUMS['by parts'] + ' EXE EXE 1 PLUS 1 EXE', LD_PRELOAD=so)
    last = [t for _, _, _, t in pages(p)[-1][0]]
    return [w for w, ok in (('no message', 'Not enough memory' in last), ('stopped', not p.returncode and not q.returncode), ('Calculate does not go on', ' 2' in q.stderr.decode('latin1')[-400:])) if not ok]

def main():
    jobs = [('pages: %s, %s' % (n, s), paged, (n, s)) for n in SUMS for s in SIZES] + [('moved: %s, %s' % (n, s), moved, (n, s)) for n in SUMS for s in LOOKS if n != 'a quadratic' or s == 'large'] + [('words: %s, %s' % (w[0], w[1]), words, w) for w in WORDS] + \
           [('letters: ' + w[1], letters, w) for w in LETTERS] + [('typed: ' + w[0], typed, w) for w in TYPED] + [('name alone: ' + w, no_name_alone, (w,)) for w in ('diff(x^2/(x+1),x)', 'diff(x^2*sin(x),x)', 'integrate(x^2*sin(x),x,0,pi)')] + [('list: ' + w[3] + w[2], listed, w) for w in LISTS] + [('words: one letter', one_letter, ()), ('memory: no room', memory, ())]
    jobs = [j for j in jobs if not ONLY or any(w in j[0] for w in ONLY)]
    good = 0
    with ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda j: j[1](*j[2]), jobs))
    for (n, _, _), bad in zip(jobs, res):
        good += not bad
        if bad or VERB: print(('FAIL ' if bad else 'ok   ') + n)
        for b in dict.fromkeys(bad): print('       ' + b)
    print('passed %d of %d' % (good, len(jobs)))
    return good != len(jobs)
if __name__ == '__main__': sys.exit(main())
