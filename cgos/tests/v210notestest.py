#!/usr/bin/env python3
"""V210NOTES: the subjects' notes (docs/NOTES.md, cgos/notes/). The only suite that a change to a note needs.
    tests/v210notestest.py [-v]
1. subjects  tools/notes.py check for each subject's folder: heads, boards, characters, maths, drawings, links. One check a subject, however many notes
2. example   the page with every kind of drawing: nothing wrong in it, every step differs from the one before, the answers can be covered
3. wrong     what the check has to find, one mistake at a time
4. keys      the page itself: the drawing takes the keys, a link says where it goes, Contents goes there
5. files     tools/notes.py build: the lists of a subject in its board's order, topics, links and the way back
6. search    a question's words, other forms of them, slips and numbers find the topic, in HOME's search and in the subject's
7. damaged   a file that is cut or changed gives a message
Prints 'passed N of M'."""
import scratch
import os
for k in [k for k in os.environ if k.startswith('SIM_') and k != 'SIM_JOBS']: del os.environ[k]          # (run.sh's: Casio's letters, the + off)
import re, subprocess, sys, tempfile, io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import notes
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:1500]))

class Args: board = theme = None; cover = False; no_picture = True; out = tempfile.mkdtemp()
def one(path): return notes.check(path, Args)
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8')))
notes.names()

for s in notes.SUBJECTS:
    d = os.path.join(notes.NOTES, s)
    files = sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith('.md')) if os.path.isdir(d) else []
    out = list(pool.map(one, files))
    refs = [(b, r) for f in files for b, r in notes.Note(f).ref.items()]
    twice = {r for r in refs if refs.count(r) > 1 and not r[1].startswith('0')}
    check('1. ' + s, all(ok for _, ok in out) and not twice, '\n'.join(t for t, ok in out if not ok) + (' the same number twice: %s' % twice if twice else ''))

EX = os.path.join(notes.NOTES, 'example.md')
text, ok = one(EX)
check('2. example', ok, text)
n = notes.Note(EX)
page = os.path.join(Args.out, 'example.txt')
open(page, 'w', encoding='utf-8').write(n.text('aqa')[0])
def shot(s, **e): return notes.sim(page, 'Example', s, e).stdout
blocks = [l.split() for l in notes.sim(page, 'Example', '-1').stderr.decode().split('\n') if l.startswith('BLOCK')]
same = [(b[1], k) for b in blocks for k in range(1, int(b[7])) if shot('%s %s %d' % (b[3], b[1], k)) == shot('%s %s %d' % (b[3], b[1], k - 1))]
check('2. every step shows something', sum(int(b[7]) > 1 for b in blocks) >= 2 and not same, same)
check('2. covered', shot('0') != shot('0', SIM_NOTECOVER='1') and len(shot('0')) > 1000)

HEAD = 'ref: 1\ngroup: g\nfind: x\n\n# T\n\n'
def wrong(body, head=HEAD):
    p = os.path.join(tempfile.mkdtemp(), 'maths')
    os.mkdir(p)
    open(p + '/t.md', 'w', encoding='utf-8').write(head + body + '\n')
    t, ok = one(p + '/t.md')
    return '' if ok else t
FIG = '```fig 60\n%s\n```'
for name, body, says in (
        ('a word the drawing doesn\'t know', FIG % 'cricle 1 2 3', 'line 7: not known'), ('a sum it can\'t work out', FIG % 'dot 3*Q( 5', "can't work out"),
        ('a text outside', FIG % 'text 350 20 "far too long for this"', 'outside the drawing'), ('no such node', FIG % 'node A 9 9\nedge A B', 'no such node'),
        ('a drawing left open', '```fig 60\nline 1 1 2 2', 'without its closing'), ('maths', '$a=($', "maths can't be read"), ('wide maths', '$' + '+'.join('abcdefgh' * 6) + '$', 'wider than the page'),
        ('maths outside $', 'the mean x\u0304', 'without its bar'),
        ('a table too wide', '| Wonderfully | Extraordinarily | Characteristics | Thermodynamics | Electromagnetic |\n| a | b | c | d | e |', 'a table wider than the page'),
        ('a seventh column', '| a | b | c | d | e | f | g |\n| 1 | 2 | 3 | 4 | 5 | 6 | 7 |', 'up to 6 columns'), ('maths in a cell', '| a | b |\n| of $x$ | c |', 'a cell that is one formula'), ('a long line of code', '```code\n' + 'x' * 45 + '\n```', 'over 39'),
        ('a character', 'one \u4e2d two', 'no character'), ('a raised capital', 'x\u1d3a', 'no character'), ('a line too long', FIG % ('curve' + ' 9 9' * 80), 'the line is too long'), ('too many points', FIG % ('curve' + ' 9 9' * 66), 'only 64 points'), ('a form', '[x](form:SHMM)', 'there is "SHM"'), ('a form\'s row', '[x](form:SHM;Amplitud=1)', 'has no row'),
        ('a kind of link', '[x](web:SHM)', 'a link goes to'), ('a link in a line', 'see [x](form:SHM) now', 'line of its own'), ('a board', '@ wjec\na', 'no board'), ('bold', 'a **b c', 'odd number')):
    t = wrong(body)
    check('3. ' + name, says in t, t or 'nothing found')
check('3. nothing wrong', not wrong('All is well. $a=F/m$'), wrong('All is well. $a=F/m$'))
for good in ('[[1,2],[3,4]][[x],[y]]', 'det([[a,b],[c,d]])=ad-bc', 'bar(A·B)=bar(A)+bar(B)', 'ẍ=-ω^2x', 'x\u0304=5', 'u_(n+1)=2u_n', 'P(A|B)', "f'(x)", 'lim(h→0,f(h))', 'vec(r)=vec(a)', '$ẍ+4x=0$', '(4-2cos(θ))/(5-4cos(θ))', '(1, 2)', 'A⊕B'):
    t = wrong('$%s$' % good)
    check('3. maths ' + good, not t, t)
check('3. 64 points', not wrong(FIG % ('curve' + ' 100.5 20.5' * 64 + ' blue dash')), wrong(FIG % ('curve' + ' 100.5 20.5' * 64 + ' blue dash')))
#    V210NSEARCH: a formula is drawn as it is written: { } is what stands over, under or in something
def drawn(l): return subprocess.run([notes.SIM, '--cudb-math'], input='\n'.join(l + ['']).encode(), capture_output=True, timeout=60).stdout.decode().split('\n')
SUM, INT = 'sum', 'int'                 # (V210TYPESET: a sign and its ends are one thing: int{0}{1})
DRAWN = [('det(M-λI)=0', 'det(M-<e64a>I)=0'), ('det(kM)', 'det(kM)'), ('det([[a,b],[c,d]])=ad-bc', 'det{grid{{a}{b}{c}{d}}}=ad-bc'),
         ('∑(O-E)^2/E', SUM + 'frac{(O-E)^{2}}{E}'), ('∑((O-E)^2/E)', SUM + '(frac{(O-E)^{2}}{E})'), ('6∑d^2/(n(n^2-1))', '6' + SUM + 'frac{d^{2}}{n(n^{2}-1)}'),
         ('(∑x)/n', 'frac{%sx}{n}' % SUM), ('∑fx/∑f', 'frac{%sfx}{%sf}' % (SUM, SUM)), ('∑_(i=1)^n x_i/n', SUM + '{i=1}{n}frac{x_{i}}{n}'),
         ('∫1/x*dx', INT + 'frac{1}{x}dx'), ('∫_0^1 x/2*dx', INT + '{0}{1}frac{x}{2}dx'), ('∫y*dx/dt*dt', INT + 'yfrac{dx}{dt}dt'),
         ('d^2*y/dx^2+4y=0', 'frac{d^{2}y}{dx^{2}}+4y=0'), ('(d^2*y)/dx^2', 'frac{d^{2}y}{dx^{2}}'), ('d^2y/dx^2', 'frac{d^{2}y}{dx^{2}}'), ('m*d^2*x/dt^2', 'mfrac{d^{2}x}{dt^{2}}'),
         ('πd^2*h/4', '<e64f>d^{2}frac{h}{4}'), ('lim(t→∞,f(t))', 'lim{t<e691><7f53>}f(t)'),
         ('int(f,u,0,2)', 'int{0}{2}fdu'), ('int(x^2,0,1)', 'int{0}{1}x^{2}dx'), ('int(1/u,u)', 'intfrac{1}{u}du'), ('int(2-u,u,0,2)', 'int{0}{2}(2-u)du'), ('int((1-u)^2,u,0,2)', 'int{0}{2}(1-u)^{2}du'),
         ('∫_(-1)^(π/2) sin(θ)*dθ', 'int{-1}{frac{<e64f>}{2}}sin(<e647>)d<e647>'), ('∫^b_a f*dt', 'int{a}{b}fdt'), ('sum(r^2,r,1,n)', 'sum{r=1}{n}r^{2}'), ('sum(2r+1,r,0,5)', 'sum{r=0}{5}(2r+1)'), ('∏_(k=1)^n k', 'prod{k=1}{n}k'),
         ('[x^3/3]_0^2=8/3', 'ends{frac{x^{3}}{3}}{0}{2}=frac{8}{3}'), ('[H]^2', '[H]^{2}'), ('2π√(l/g)', '2<e64f>sqrt{frac{l}{g}}'), ('√a*√2', 'sqrt{a}sqrt{2}'), ('(√x)/2', 'frac{sqrt{x}}{2}'), ('√|a|', '<86>|a|'), ('col(1,-2,3)', 'col{grid{{1}{-2}{3}}}'), ('col([[a,b],[c,d]])', 'col{grid{{a}{b}{c}{d}}}'),
         ('f(x)=cases([[x^2,x<0],[1,x>=0]])', 'f(x)=cases{grid{{x^{2}}{x<0}{1}{x<12>0}}}'), ('x"if"y', 'xify'), ('[x]_', '?'), ('∫_', '?'), ('cases(x)', '?'), ('col()', '?'), ('"open', '?')]
for (f, want), got in zip(DRAWN, drawn([f for f, _ in DRAWN])):
    check('3. drawn as written: ' + f, got.split('\t')[0] == want, got)
#    V210TYPESET: the page of a note. '=' is two bars, 17 wide in TeX's large letters (V210TEX), 14 in Casio's: where they stand on the picture
def grey(p): return Image.open(io.BytesIO(p)).convert('L')
def equals(im, wide=17):
    px, w, h = im.load(), im.width, im.height
    ink = lambda x, y: 0 <= x < w and y < h and px[x, y] < 128
    bar = lambda x, y: all(ink(x + i, y) for i in range(wide)) and not ink(x - 1, y) and not ink(x + wide, y)
    return [(y, x) for y in range(26, h - 7) for x in range(w - 20) if bar(x, y) and not ink(x + 5, y - 1) and any(bar(x, y + d) for d in (4, 5, 6)) and not any(ink(x + 5, y + 3 + k) for k in (0,))]
def page(body, scroll='0'):
    p = os.path.join(tempfile.mkdtemp(), 't.txt')
    open(p, 'w', encoding='utf-8').write(body)
    e = notes.sim(p, 't', '-1').stderr.decode('utf-8', 'replace')
    return [tuple(map(int, m)) for m in re.findall(r'^PAGE (\d+) to (\d+)', e, re.M)], lambda s, **k: grey(notes.sim(p, 't', str(s), k).stdout), e
STEPS = '$$y+1=(x-1)^2+2$$\n$$=x^2-2x+3$$\n1. Words between two steps\n$$=3$$\n'
_, shot_at, _ = page(STEPS)
xs = [x for _, x in equals(shot_at(0))]
check('3. steps: three = signs in one column', len(xs) == 3 and len(set(xs)) == 1, xs)
xs = [x for _, x in equals(shot_at(0, SIM_SMOOTHTEXT='0'), 14)]
check("3. steps: ... in Casio's letters too", len(xs) == 3 and len(set(xs)) == 1, xs)
_, shot_at, _ = page(STEPS.replace('1. Words', '## Words'))
xs = [x for _, x in equals(shot_at(0))]
check('3. steps: a heading ends the column', len(xs) == 3 and xs[0] == xs[1] != xs[2], xs)
#    V210TMATHS: a formula between ** looks as it does without them, and "Cover the Answers" covers it: grey, with nothing of the formula left
STARS = 'So **$x=1/2$**, then\n**$$=x^2+1/y$$**\nand\n**$$a=b/c$$** learn\n$$z=3$$\n'
_, with_stars, _ = page(STARS)
_, plain, _ = page(STARS.replace('*', ''))
check('3. a formula between ** looks the same', with_stars(0).tobytes() == plain(0).tobytes())
hid = with_stars(0, SIM_NOTECOVER='1')
ink = lambda im, y0, y1: sum(im.getpixel((x, y)) < 60 for x in range(30, 330) for y in range(y0, y1))
grey_at = lambda im: [y for y in range(24, 220) if sum(110 < im.getpixel((x, y)) < 215 for x in range(30, 330)) > 40]
rows = grey_at(hid)
check('3. and is covered', plain(0, SIM_NOTECOVER='1').tobytes() == plain(0).tobytes() and len([y for y in rows if y - 1 not in rows]) == 3 and 0 < ink(hid, 24, 220) < ink(plain(0), 24, 220) / 2, (rows, ink(hid, 24, 220), ink(plain(0), 24, 220)))
LONG = '$$∫e^x*sin(x)*dx=e^x*sin(x)-∫e^x*cos(x)*dx=e^x*sin(x)-e^x*cos(x)-∫e^x*sin(x)*dx$$'
check('3. a step too wide goes on in the next row', not wrong(LONG), wrong(LONG))
check('3. one that has no = or + is reported', 'wider than the page' in wrong('$$' + 'abcdefgh' * 8 + '$$'))
#    a page turn: nothing is cut. A formula of every height, tables and code, so that each kind comes to stand at both edges: the first row under the title is empty
#    (or a table's own line), and what is left out at the bottom is what the next page begins with
MIX = ''.join('Line %d of words\n%s$$x_%d=%s$$\n' % (i, 'And one more\n' * (i % 3), i, '1/(1+1/x)' if i % 2 else 'sqrt(a/b)+∫_0^1 x*dx') for i in range(12)) + '| a | b |\n' + ''.join('| %d | $1/%d$ |\n' % (i, i + 1) for i in range(14)) + 'The end\n'
for name, more in (('', {}), (', without Full Screen', {'SIM_FULL': None})):
    p = os.path.join(tempfile.mkdtemp(), 't.txt')
    open(p, 'w', encoding='utf-8').write(MIX)
    e = notes.sim(p, 't', '-1', more).stderr.decode('utf-8', 'replace')
    P = [tuple(map(int, m)) for m in re.findall(r'^PAGE (\d+) to (\d+)', e, re.M)]
    view = int(re.search(r'view (\d+)', e)[1])
    pics = list(pool.map(lambda s: grey(notes.sim(p, 't', str(s[0]), more).stdout), P))
    row = lambda im, y: sum(im.getpixel((x, 23 + y)) < 128 for x in range(2, 370))
    cut = [(s, row(im, 0)) for (s, _), im in zip(P, pics) if 0 < row(im, 0) < 300]
    low = [(s, y) for (s, end), im in zip(P[:-1], pics) for y in range(end - s + 1, view) if row(im, y)]
    check('3. pages: nothing is cut at the top' + name, len(P) > 8 and not cut, (P, cut))
    check('3. pages: nothing is begun at the bottom' + name, len(P) > 8 and not low, (P, low[:5]))
    check('3. pages: each begins where the one before ends' + name, all(0 <= b[0] - a[1] <= 12 for a, b in zip(P[:-2], P[1:])) and P[-1][0] < P[-2][1] + 1, P)
#    maths in a line stands on the words' base line: the feet of x in $x$ and of the word before it
_, shot_at, _ = page('mmm $xxx$')
im = shot_at(0)
feet = lambda a, b: max(y for y in range(24, 44) for x in range(a, b) if im.getpixel((x, y)) < 128)
cols = [x for x in range(4, 200) if any(im.getpixel((x, y)) < 128 for y in range(24, 44))]
gap = max(range(1, len(cols)), key=lambda i: cols[i] - cols[i - 1])
check('3. on the words\' base line, a word\'s space before it', feet(4, cols[gap - 1] + 1) == feet(cols[gap], cols[-1] + 1) and 4 <= cols[gap] - cols[gap - 1] <= 9, (cols[gap - 1], cols[gap]))
#    typed-out maths: a WARNING with the line's number
for l in ('∫ 2u/(1 + u) du', 'so √x is', 'v = ½e²ˣ', '½mv²', 'F/m is a', 'dy/dx = 0', '(x + 1)/(x − 2)', '= 2x = 4y = 1', 'eˣ', 'x⁻¹', '| a | T/(4l²) |', '3. 2x = 4, so x = y = 2', 'y = 3 − 5 = −2, not y = 3', '$E_k$ = eV = 2a + 1 = b'):
    check('3. typed out: ' + l, notes.typed_maths(l), l)
for l in ('x = 3 and y = −2', 'm = 1 or m = −2', '12 m/s and 5 km/h', 'and/or', '27/12/2026', 't / s', 'g/cm³', 'H₂SO₄, SO₄²⁻, Na⁺', '3.0 m s⁻¹', '10⁻³', 'x² + 3x − 4', '$a/b$ and $√x$', 'the m/z value', '2C + ½O₂', 'I/O', '[SHM](form:SHM)', 'find: dy/dx = √x',
          'x = a, no gradient, and y = b', 's(0) = 0, s(1) = 4, s(3) = 0', 'y = f(x) and y = g(x) cross once', '$V_1$ = 0.40 V, $V_2$ = 0.30 V'):
    check('3. not typed out: ' + l, not notes.typed_maths(l), notes.typed_maths(l))
#    a formula that can be read, but as another one: what follows a fraction goes under its line, |a/b| comes apart, 5*6 has no sign
for l in ('$a/b "and" r$', '$1/(a+b)^2 "for" x$', '$2/3x$', '$1/2(x+1)$', '$$|a/b|<1$$', '$1/2*6*5$', '| $2/3x$ | b |',
          '$"crosses at "1/c$', '$m=lim_(x→∞) y/x$', '$"so "(a+b)/2$', '$root(3-x,3)$', '$a=[H]/[A]", "b$'):
    check('3. drawn as another: ' + l, notes.drawn_oddly(l), l)
for l in ('$a/b*"and"*r$', '$2/3*x$', '$1/2*(x+1)$', '$1/(2x)$', '$dy/dx$', '$abs(a/b)<1$', '$|x|<4/3$', '$|2x-3|=x$', '$ln|x|/2$', '$1/2×6×5$', '$P(A|B)=(P(A∩B))/(P(B))$', 'a/2b and 5*6', '| $ln\\|x\\|$ | $1/x$ |',
          '$"crosses at "*1/c$', '$lim_(x→∞) (y/x)$', '$"arctan"(t/3)$', '$"mean"/n$', '$root(3,3-x)$', '$root(n,r)$', '$a=[H]/[A]*", "*b$'):
    check('3. not drawn as another: ' + l, not notes.drawn_oddly(l), notes.drawn_oddly(l))
p = os.path.join(tempfile.mkdtemp(), 'maths')
os.mkdir(p)
open(p + '/t.md', 'w', encoding='utf-8').write(HEAD + 'All well.\nThen dy/dx is it.\n')
r3, ok = one(p + '/t.md')
check('3. ... with its line, and only a WARNING', ok and 'WARNING line 8: maths typed out: dy/dx' in r3, r3)
#    a sign that the small letters have no picture for stood there as nothing (the infinity under lim)
SIGNS = 'αβγδεθλμνπρστφχψωΓΔΘΛΣΦΨΩ∞∂∇∑∏∫√±×÷·≤≥≠≈≡∈∉∩∪⊂⊕→←⇒⇌↔∴°′½¼¾²³⁻¹₀₁₂'
none = [c for c, got in zip(SIGNS, drawn(['a' + c + 'b^(' + c + ')' for c in SIGNS])) if '\t' in got]
check('3. every sign has its picture, small too', not none, none)
#    a table: as wide as its words, not as the ** round them; what is too wide is in smaller letters, then in more lines, and all of its columns are there
def block(body, **e):
    p = os.path.join(tempfile.mkdtemp(), 't.txt')
    open(p, 'w', encoding='utf-8').write(body)
    return int(re.search(r'^BLOCK .* h (\d+)', notes.sim(p, 't', '-1', e).stderr.decode('utf-8', 'replace'), re.M)[1]), notes.sim(p, 't', '0', dict(e, SIM_TEXTLOG='1')).stderr.decode('latin-1')
B = '| Against time | Gradient | Area |\n|---|---|---|\n| displacement | velocity | nothing useful |\n| velocity | acceleration | displacement |\n'
check('3. a table with bold words is no higher', block(B)[0] == block(re.sub('(velocity|acceleration)', r'**\1**', B))[0], (block(B)[0], block(re.sub('(velocity|acceleration)', r'**\1**', B))[0]))
W5 = ['Wonderfully', 'Extraordinarily', 'Characteristics', 'Thermodynamics', 'Electromagnetic']
check('3. a table alone is no empty note', 'empty' not in block(B)[1], block(B)[1])
for size in '012':
    l = [(int(x), int(y), t) for x, y, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', block('| %s |\n| a | b | c | d | e |\n' % ' | '.join(W5), SIM_TEXTSIZE=size)[1], re.M)]
    cols = sorted({x for x, y, t in l if t in list('abcde')})
    got = [''.join(t for _, t in sorted((y, t) for x, y, t in l if x == c and t not in list('abcde'))) for c in cols]
    check('3. a table too wide has all its words, size ' + size, got == W5 and cols[-1] < 340, (cols, got))
p = os.path.join(tempfile.mkdtemp(), 'maths')
os.mkdir(p)
open(p + '/t.md', 'w').write(HEAD + '$1/16[[1,2],[3,4]]$\n')
check('3. a matrix under a line is a warning', "WARNING a matrix under a fraction's line" in one(p + '/t.md')[0] and one(p + '/t.md')[1], one(p + '/t.md')[0])
check('3. words with bars', not wrong('|x| = 2\n|z − a| = r'))
check('3. the head', 'no ref' in wrong('a', 'group: g\n\n# T\n') and 'only ref:' in wrong('a', 'ref: 1\ngroup: g\nhello\n\n# T\n'))
p = os.path.join(tempfile.mkdtemp(), 'maths')
os.mkdir(p)
open(p + '/t.md', 'w').write('ref: aqa A1, edexcel 2.3\ngroup: g\n\n# T\n\nall\n@ edexcel\n## Only there\nfind: q\n@ all\nend\n')
t = notes.Note(p + '/t.md')
check('3. boards', t.ref == {'aqa': 'A1', 'edexcel': '2.3'} and t.text('aqa')[0] == 'all\nend\n' and t.text('edexcel')[0] == 'all\n## Only there\nend\n', (t.ref, t.text('aqa'), t.text('edexcel')))

def keys(body, k):
    f = os.path.join(tempfile.mkdtemp(), 't.txt')
    open(f, 'w', encoding='utf-8').write(body)
    r = subprocess.run([notes.SIM, *k.split()], env=dict(os.environ, SIM_APP='note', SIM_NOTE=f, SIM_FULL='1'), capture_output=True, timeout=60)
    return r.stdout, r.stderr.decode('utf-8', 'replace')
STEPS = 'Words\n```fig 60\nline 5 5 9 9\nstep 2\ncircle 50 30 9\nstep 3\nbox 80 9 20 20\n```\n[Go](form:SHM)\n## One\n' + 'text\n' * 30 + '## Two\nend\n' + 'more\n' * 30
a, b, c, d = [keys(STEPS, k)[0] for k in ('DOWN', 'DOWN RIGHT', 'DOWN RIGHT RIGHT', 'DOWN RIGHT RIGHT LEFT')]
check('4. x^2/2! is over 2!', keys('$x^2/2!*y+n!/(r!(n-r)!)$', 'UP')[0] == keys('$(x^2)/(2!)*y+(n!)/(r!(n-r)!)$', 'UP')[0] != keys('$x^2/2*y$', 'UP')[0])
check('4. z* at an end keeps its star, 2*x has none', keys('$z*=x$', 'UP')[0] == keys('$z*  =x$', 'UP')[0] != keys('$z=x$', 'UP')[0] and keys('$2*x$', 'UP')[0] == keys('$2x$', 'UP')[0])
check('4. steps by keys', a != b != c and b == d)
check('4. a link', 'LEFT form:SHM' in keys(STEPS, 'DOWN DOWN EXE')[1], keys(STEPS, 'DOWN DOWN EXE')[1])
check('4. contents', keys(STEPS, 'TOOLS EXE 2')[0] == keys(STEPS, 'TOOLS EXE DOWN EXE')[0] != keys(STEPS, 'TOOLS EXE 1')[0])

BOX = '```fig 60\nbox 20 10 40 30 fill:blue\ncircle 120 30 15 fill:red\narrow 160 30 220 30\n```\n'
f = os.path.join(tempfile.mkdtemp(), 't.txt')
open(f, 'w').write(BOX)
a, b = [Image.open(io.BytesIO(subprocess.run([notes.SIM], env=dict(os.environ, SIM_APP='note', SIM_NOTE=f, **e), capture_output=True, timeout=60).stdout)).convert('RGB').crop((8, 28, 300, 88)) for e in ({}, {'SIM_FULL': '1'})]
#    a side of a box that lies exactly on the edge of what is drawn, at some place of the page: the next side began in the page's corner
f = os.path.join(tempfile.mkdtemp(), 't.txt')
open(f, 'w').write('x\n\n' * 12 + '```fig 100\nline 200 90 200 50 300 50\n```\n')
def left(y):
    im = Image.open(io.BytesIO(subprocess.run([notes.SIM], env=dict(os.environ, SIM_APP='note', SIM_NOTE=f, SIM_FULL='1', SIM_NOTESHOT=str(y)), capture_output=True, timeout=60).stdout)).convert('RGB')
    return len(im.crop((40, 25, 190, 220)).getcolors(9999))
stray = [y for y, n in zip(range(130, 170), pool.map(left, range(130, 170))) if n > 1]
check('4. no line from the corner', not stray, stray)
check('4. without Full Screen: outlines on their fills', a.tobytes() == b.tobytes() and len(a.getcolors(9999)) > 3)

#--- 5. The calculator's files, the lists and the links, with notes of its own
import contextlib, re, shutil
LET = dict(zip('abcdefghijklmnopqrstuvwxyz ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
def T(w): return ' '.join(LET[c] for c in w)
def put(d, name, text):
    os.makedirs(os.path.dirname(d + '/' + name), exist_ok=True)
    open(d + '/' + name, 'w', encoding='utf-8').write(text)
src, out = tempfile.mkdtemp(), tempfile.mkdtemp()
put(src, 'physics/a.md', 'ref: 3.6.1.3\ngroup: Further mechanics\nfind: oscillation restoring force\n\n# Simple Harmonic Motion\n\nThe acceleration goes with the displacement and against it.\n\n'
    '## The period\nfind: how long does one swing take, pendulum\nIt does not depend on the amplitude.\n\n[Its form](form:SHM;Period=2)\n[Not there yet](practise:SHM)\n[No such note](note:9.9)\n[Forced](note:3.6.1.4#Resonance)\n[Maths](note:maths/D1#Whole numbers)\n')
put(src, 'physics/b.md', 'ref: 3.6.1.4\ngroup: Further mechanics\n\n# Forced Vibrations\n\nA driver gives energy to the system.\n\n## Resonance\nfind: glass shatters\nThe amplitude is greatest.\n')
put(src, 'physics/c.md', 'ref: 3.6.1.10\ngroup: Further mechanics\n\n# The Tenth\n\nBehind the ninth of them.\n')
put(src, 'physics/d.md', 'ref: 3.2.1.1\ngroup: Particles\nfind: quark lepton hadron\n\n# Atoms Inside\n\nProtons and neutrons are in the nucleus.\n')
put(src, 'maths/a.md', 'ref: aqa D1, edexcel 4.1\ngroup: aqa D: Sequences and series, edexcel 4 Sequences\nfind: expansion ascending powers\n\n# Binomial Expansion\n\nMultiply the bracket out in one go.\n'
    '@ edexcel\n## Only for Edexcel\nfind: zebra\nThis is theirs.\n@ all\n## Whole numbers\nThe powers add up to n.\n\n[Its question](solve:Binomial Expansion)\n')
put(src, 'maths/b.md', 'ref: edexcel 9.9\ngroup: Numerical\nboards: edexcel\n\n# Trapezium Extra\n\nOnly one board has this topic here.\n')
put(src, 'computing/a.md', 'ref: 4.1.1.15\ngroup: Programming\n\n# Stack Frames\n\nA subroutine has its own.\n')
put(src, 'computing/b.md', 'ref: 4.2.3.1\ngroup: Data structures\n\n# Stacks\n\n**Stack** :: the last one in is the first out.\n')
put(src, 'computing/c.md', 'ref: 4.3.3.1\ngroup: Algorithms\n\n# Reverse Polish\n\n**A stack** holds the values.\n')
put(src, 'maths/c.md', 'ref: aqa O1, edexcel 5.1\ngroup: Statistics\nfind: critical region, p-value, ln\n\n# Hypothesis Tests\n\nCompare the p value with the level.\n')
put(src, 'maths/d.md', 'ref: aqa D9, edexcel 5.2\ngroup: Statistics\nfind: show that, fully justify\n\n# Values and Justifying\n\nEvery value has its reason.\n')
kinds = [n for n in notes.names()['solve'] if 'inomial' in n]
if kinds: put(src, 'maths/a.md', open(src + '/maths/a.md', encoding='utf-8').read().replace('solve:Binomial Expansion', 'solve:' + kinds[0]))
with contextlib.redirect_stdout(io.StringIO()): notes.build(out, [src], False)
files = sorted(os.listdir(out))
check('5. a file a subject', files == ['CGNCS.CGP', 'CGNMATHS.CGP', 'CGNPHYS.CGP'], files)
raw = open(out + '/CGNPHYS.CGP', 'rb').read()
check('5. its head', raw[:8] == b'CGPARTS\1' and raw[16:24] == b'CGNOTE_1' and int.from_bytes(raw[8:12], 'big') == len(raw))


class Run:
    def __init__(self, app, keys, where=None, **env):
        e = dict(os.environ, SIM_APP=app, SIM_FULL='1', SIM_TEXTLOG='1', SIM_ROWLOG='1', **{**({'SIM_NOTES': where or out} if where != 'none' else {}), **env})
        r = subprocess.run([notes.SIM] + keys.split(), env=e, capture_output=True, timeout=120)
        log = r.stderr.decode('latin-1')
        self.png, self.rc = r.stdout, r.returncode
        last = log[max(log.rfind('\nKEY '), 0):]
        self.text = [t for _, _, t in sorted((int(y), int(x), t) for y, x, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', last, re.M))]
        self.all = ' | '.join(self.text)
        self.down = [t for _, _, t in sorted((int(y), int(x), t) for x, y, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', last, re.M))]     # (from the top row down)
        found = log[log.rfind('\nFOUND ') + 1:]
        self.rows = [tuple(x.split('|')) for x in re.findall(r'^TOPICNOTE (.*)$', found, re.M)] if '\nFOUND ' in log else []
        self.names = [r[1] for r in self.rows]
P, M = 'physics', {'SIM_SUBJ': 'maths=aqa,physics'}
E = {'SIM_SUBJ': 'maths=edexcel,physics'}
def many(l): return list(pool.map(lambda a: Run(a[0], a[1], *a[3:], **(a[2] if len(a) > 2 else M)), l))
r = many([(P, ''), (P, '', M, 'none'), (P, 'OK'), (P, 'OK DOWN OK'), (P, 'OK DOWN OK OK'), (P, 'OK DOWN OK OK BACK'), (P, 'OK DOWN OK OK BACK BACK BACK'), (P, 'DOWN OK')])
check('5. Notes leads the list', 'Notes' in r[0].all and 'Notes' not in r[1].all, r[0].all)
check('5. the groups in order', r[2].all.find('Particles') >= 0 and r[2].all.find('Particles') < r[2].all.find('Further mechanics'), r[2].all)
check('5. 3.6.1.10 is behind 3.6.1.4', 0 <= r[3].all.find('Forced Vibrations') < r[3].all.find('The Tenth'), r[3].all)
check('5. a topic opens', '3.6.1.3 Simple Harmonic Motion' in r[4].all, r[4].all)
check('5. BACK is its list', r[5].png == r[3].png)
check('5. BACK twice more is the subject', r[6].png == r[0].png)
check('5. the rows below are the forms\'', r[7].text and r[7].all == Run(P, 'OK', 'none', **M).all, r[7].all)
#    the links: the two that lead nowhere are not shown, so the third is the maths note (the first is lit as the page opens)
D = 'OK DOWN OK OK '
r = many([(P, D + 'OK'), (P, D + 'OK BACK'), (P, D + 'DOWN OK'), (P, D + 'DOWN OK BACK BACK'), (P, D + 'DOWN DOWN OK'), (P, D + 'DOWN DOWN DOWN OK'), (P, D + 'CATALOG'), (P, D + 'CATALOG BACK'), (P, D)])
check('5. a link to a form', 'SHM' in r[0].all and 'Amplitude' in r[0].all, r[0].all)
check('5. BACK from it is the note', '3.6.1.3 Simple' in r[1].all, r[1].all)
check('5. a link to a note', '3.6.1.4 Forced' in r[2].all, r[2].all)
check('5. BACK from there, BACK: the list', r[3].png == Run(P, 'OK DOWN OK', **M).png)
check('5. a link to another subject\'s note', 'D1 Binomial' in r[4].all and 'D1 Binomial' in r[5].all, r[4].all)
check('5. CATALOG is their search, BACK the page', 'Physics' in r[6].all and r[7].png == r[8].png, r[6].all)
#    boards
r = many([('os', 'CATALOG %s OK OK' % T('maths notes'), M), ('os', 'CATALOG %s OK OK' % T('maths notes'), E), ('os', 'CATALOG ' + T('zebra'), M), ('os', 'CATALOG ' + T('zebra'), E),
          ('os', 'CATALOG %s OK' % T('zebra'), E), ('os', 'CATALOG ' + T('quark'), {'SIM_SUBJ': 'maths=aqa'}), ('os', 'CATALOG ' + T('quark'), M)])
check('5. AQA has its number and nothing of Edexcel\'s', 'D1' in r[0].all and 'Trapezium' not in r[0].all, r[0].all)
check('5. Edexcel has its own', '4.1' in r[1].all and 'Trapezium' not in r[1].all and 'D1' not in r[1].all, r[1].all)
check('5. a section of one board', not [n for n in r[2].names if 'Binomial' in n] and any('Binomial' in n for n in r[3].names), (r[2].rows, r[3].rows))
check('5. opens at that section', '4.1 Binomial' in r[4].all, r[4].all)
check('5. only subjects taken', not r[5].rows and r[6].names == ['3.2.1.1 Atoms Inside'], (r[5].rows, r[6].rows))

#--- 6. The search: the question's words, other forms, slips, numbers of the specification
SHM = '3.6.1.3 Simple Harmonic Motion'
Q = [('simple harmonic', SHM), ('oscillations', SHM), ('oscilation', SHM), ('explain how long one swing takes', SHM), ('restoring force', SHM), ('nuclei', '3.2.1.1 Atoms Inside'), ('neutron', '3.2.1.1 Atoms Inside'),
     ('why does glass shatter', '3.6.1.4 Forced Vibrations'), ('resonance', '3.6.1.4 Forced Vibrations'), ('ascending powers', 'D1 Binomial Expansion'),
     ('p value', 'O1 Hypothesis Tests'), ('is resonance', '3.6.1.4 Forced Vibrations'), ('ln', 'O1 Hypothesis Tests'), ('fully justify', 'D9 Values and Justifying'), ('what is the p value of each', 'O1 Hypothesis Tests')]
for (q, want), r in zip(Q, many([('os', 'CATALOG ' + T(q)) for q, _ in Q])):
    check('6. ' + q, r.names[:1] == [want], r.rows)
src_c = open(os.path.join(HERE, '..', 'src', 'notes.c'), encoding='utf-8').read().split('bool notes_asks', 1)[1].split('char t[36]', 1)[0]
asks = set(' '.join(re.findall('"([^"]*)"', src_c)).split())
check('6. a word that no index has is none that the search needs', not notes.STOP - asks, notes.STOP - asks)
r = many([(P, 'OK CATALOG'), (P, 'OK CATALOG ALPHA 3 DOT 6'), (P, 'OK CATALOG ' + T('zzzz')), (P, 'CATALOG ' + T('pendulum')), (P, 'OK CATALOG ' + T('swing') + ' OK'), (P, 'OK CATALOG ' + T('swing') + ' OK BACK'), (P, 'OK CATALOG ' + T('swing')), ('os', 'CATALOG ' + T('notes'))])
r9 = Run('os', 'CATALOG ' + T('stack'), SIM_SUBJ='maths=aqa,computing')
check('6. a definition has a colon in the search', ': the last one in' in r9.all and '::' not in r9.all, r9.all)
check('6. nothing typed: all of them', len(r[0].rows) == 4, r[0].rows)
check('6. a number of the specification', len(r[1].rows) == 3 and all(n.startswith('3.6') for n in r[1].names), r[1].rows)
check('6. nothing found', not r[2].rows and 'Search everywhere' in r[2].all, r[2].all)
check('6. in the subject\'s own search', r[3].names[:1] == [SHM] and r[3].rows[0][2] == 'The period', r[3].rows)
check('6. it opens, BACK is the list', SHM in r[4].all and r[5].png == r[6].png, r[4].all)
check('6. the word notes', r[7].names == ['all', 'all'] and 'A-level Maths: Notes' in r[7].all, r[7].all)
#    a topic that is named so stands before one that has the word in its title too, and is in the first screen of the list
r = Run('os', 'CATALOG ' + T('stack'), SIM_SUBJ='maths=aqa,computing')
check('6. stack: Stacks, Stack Frames, Reverse Polish', [n.split(' ', 1)[1] for n in r.names] == ['Stacks', 'Stack Frames', 'Reverse Polish'] and 'Stacks' in r.all, (r.rows, r.all))
#    V210NSEARCH: a note opens at the section whose heading or find: line has the words, also when the note's own find: line or its title has them; and a
#    note with all the words of a question stands over a tool with one of them, not over a tool with all of them
src2, out2 = tempfile.mkdtemp(), tempfile.mkdtemp()
put(src2, 'physics/a.md', "ref: 9.1\ngroup: Limits\nfind: halting problem, osborn, trapezium, coulomb law, undecidable\nfind: solve trig equations\n\n# Computable Things\n\nWhat a machine can do.\n\n" + 'And a line.\n' * 12 +
    "## Tractable\nThe halting problem is not.\n## The halting problem\nNo program can say it of all programs.\n## Osborn's rule\nfind: sign of sinh squared\nChange the sign.\n## In numbers\n" + 'A line.\n' * 20)
with contextlib.redirect_stdout(io.StringIO()): notes.build(out2, [src2], False)
AT = [('halting problem', 'The halting problem'), ('what is the halting problem', 'The halting problem'), ('computable halting', 'The halting problem'), ('osborns rule', "Osborn's rule"),
      ('sinh squared', "Osborn's rule"), ('tractable', 'Tractable'), ('computable things', 'What a machine can do.'), ('undecidable', 'What a machine can do.')]
for (q, want), r, s in zip(AT, many([('os', 'CATALOG ' + T(q), M, out2) for q, _ in AT]), many([(P, 'CATALOG ' + T(q), M, out2) for q, _ in AT])):
    check('6. at its section: ' + q, r.rows[:1] and s.rows[:1] and r.rows[0][2] == s.rows[0][2] == want, (r.rows, s.rows))
r = Run('os', 'CATALOG ' + T('halting problem') + ' OK', out2, **M)
check('6. it opens there', 'The halting problem' in ' '.join(' '.join(r.down).split()) and 'machine ' not in r.down, r.down)
def order(r, *names): return [min([i for i, t in enumerate(r.down) if t.startswith(n)] or [99]) for n in names]
r = many([('os', 'CATALOG ' + T(q), M, out2) for q in ('osborns rule', 'trapezium rule', 'coulombs law', 'solve trig equations')])
a, b = order(r[0], 'Computable', 'Trapezium Rule')
check('6. a note with all the words is over a tool with one', a < b, r[0].all)
a, b = order(r[1], 'Computable', 'Trapezium Rule')
check('6. a tool with all the words is over the note', b < a < 99, r[1].all)
a, b, c = order(r[2], 'Computable', 'Point Charges', 'logcombine')
check('6. also one that stood under a tool with one word', b < a < 99 and a < c, r[2].all)
a, b = order(r[3], 'Computable', 'Trig Equation')
check('6. a tool with most of the words stays', b < a < 99, r[3].all)
#    from the form to its topic
r = many([(P, 'CATALOG ' + T('shm') + ' OK TOOLS'), (P, 'CATALOG ' + T('shm') + ' OK TOOLS', M, 'none')])
check('6. a form knows its topic', 'Topic Notes' in r[0].all and 'Topic Notes' not in r[1].all, (r[0].all, r[1].all))

#--- 7. A file that is not right: a message, never a stop
bad = tempfile.mkdtemp()
z = int.from_bytes(raw[132:136], 'big')
for name, at, k in (('index', 160 + z // 2, 'OK'), ('text', len(raw) - 9, 'OK OK OK'), ('head', 134, 'OK'), ('mark', 18, 'OK')):
    shutil.copytree(out, bad + '/' + name)
    b = bytearray(raw)
    b[at] ^= 0x41
    open(bad + '/' + name + '/CGNPHYS.CGP', 'wb').write(b)
    r = Run(P, k, bad + '/' + name, **M)
    check('7. damaged: ' + name, r.rc == 0 and "Can't open" in r.all, (r.rc, r.all))
open(bad + '/index/CGNPHYS.CGP', 'wb').write(raw[:len(raw) // 2])
r = Run(P, 'OK DOWN OK OK', bad + '/index', **M)
check('7. cut off', r.rc == 0 and r.png[:2] == b'P6', r.rc)
check('7. damaged: HOME\'s search goes on', Run('os', 'CATALOG ' + T('quark'), bad + '/mark', **M).rc == 0)
# v210circles: the subject's lists have the circled numbers of every other list, and the board's own letter isn't in front of a name
r = many([('os', 'LEFT OK OK', dict(M, SIM_MENUNUM=n)) for n in '10'])
i = [Image.open(io.BytesIO(x.png)).convert('RGB') for x in r]
check('7. circles: a group\'s name without the board\'s letter', 'Sequences and series' in r[0].text and 'D: ' not in r[0].all, r[0].all)
disc = [[x.crop((9, y, 33, y + 22)).tobytes() for y in (49, 73)] for x in i]
check('7. circles: 1 and 2 in front of the rows, only with Menu Numbers', disc[0][0] != disc[1][0] and disc[0][1] != disc[1][1] and disc[0][0] != disc[0][1])

#--- 8. HOME's icon: the last one, only with notes and while its setting is On; no other icon is anywhere else because of it
def names(r): return [t for t in r.text if t in ('Notes', 'Link', 'E-CON5', 'Physics', 'HOME', 'System')]
none, S = {'SIM_NOTES': '/nowhere'}, 'CATALOG ' + T('notes on home')
r = many([('os', 'LEFT', M), ('os', 'LEFT', {**M, **none}), ('os', 'LEFT', {**M, 'SIM_NOTESHOME': '0'}), ('os', 'LEFT LEFT', M), ('os', 'LEFT', {**M, 'SIM_VANILLA': '1'}), ('os', 'LEFT', {**M, **none, 'SIM_VANILLA': '1'}),
          ('os', 'RIGHT', M), ('os', 'RIGHT', {**M, **none}), ('os', 'LEFT', {'SIM_SUBJ': 'chemistry'}),
          ('os', 'LEFT LEFT', {**M, 'SIM_HOMEQ': '0'}), ('os', 'LEFT', {**M, **none, 'SIM_HOMEQ': '0'})])      # (without Question: 25 cells and Notes, in Link's row)
def pic(r): return Image.open(io.BytesIO(r.png)).convert('RGB')
check('8. it is there', 'Notes' in names(r[0]), r[0].all)
check('8. not without notes, not when it is Off, not without notes of a subject taken', not any('Notes' in names(r[i]) for i in (1, 2, 8)) and r[1].png == r[2].png, [r[i].all for i in (1, 2, 8)])
check('8. with the + off it is nowhere', r[4].png == r[5].png and 'Notes' not in names(r[4]), r[4].all)
check('8. the last one, and the others are where they were', pic(r[9]).crop((0, 24, 380, 152)).tobytes() == pic(r[10]).crop((0, 24, 380, 152)).tobytes() and pic(r[9]).crop((0, 152, 92, 216)).tobytes() == pic(r[10]).crop((0, 152, 92, 216)).tobytes() and names(r[6]) == names(r[7]), (r[3].all, r[1].all))
r = many([('os', 'LEFT OK', M), ('os', 'LEFT OK DOWN OK', M), ('os', 'LEFT OK DOWN OK BACK BACK', M), ('os', 'LEFT', M), ('os', 'LEFT OK DOWN OK HOME', M), ('os', 'LEFT OK', {'SIM_SUBJ': 'physics'}), (P, 'OK', {'SIM_SUBJ': 'physics'}),
          ('os', 'LEFT OK BACK LEFT RIGHT', M)])
check('8. the subjects that have notes', [t for t in r[0].text if t != 'Notes'][:2] == ['A-level Maths', 'Physics'], r[0].all)
check('8. a subject is its topics', 'Physics: Notes' in r[1].all and 'Particles' in r[1].all, r[1].all)
check('8. BACK and HOME: it is lit on HOME', r[2].png == r[3].png == r[4].png == r[7].png, (r[2].all, r[4].all))
check('8. one subject: its topics at once', r[5].png == r[6].png, r[5].all)
r = many([('os', S, M), ('os', S, {**M, **none}), ('os', S + ' OK', M), ('os', S + ' OK OK HOME', M), ('os', 'TAN UP OK UP', {**M, **none})])
check('8. its setting is found by its name, first', 'Notes on HOME' in r[0].all and r[0].text.index([t for t in r[0].text if 'Notes on HOME' in t][0]) <= 1 and 'Notes on HOME' not in r[1].all, (r[0].all, r[1].all))
check('8. its row in System, only with notes', 'Notes on HOME' in r[2].all and 'Notes on HOME' not in r[4].all, (r[2].all, r[4].all))
check('8. Off there: it is gone', 'Notes' not in names(r[3]), r[3].all)
store = tempfile.mkdtemp()
a = Run('os', 'LEFT OK DOWN OK SHIFT AC', SIM_STORE=store, **M)
b = Run('os', '', SIM_STORE=store, **M)
check('8. off in it: it opens again', 'A-level Maths' in b.all and 'Physics' in b.all and 'HOME' not in names(b), (a.all, b.all))
print('passed %d of %d' % (passed, total))
