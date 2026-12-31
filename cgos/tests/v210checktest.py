#!/usr/bin/env python3
"""V210CHECK: Check My Working (src/chk.c): does line 2 follow from line 1? Follows, Doesn't follow or Can't tell.

    tests/v210checktest.py [-v]

1. v210check_pairs.txt: pairs of lines, half of them wrong the ways students go wrong. Not one wrong verdict; how many "Can't tell"; the slip
   it names is the one that was made. (v210check_truth.py works the file's verdicts out apart from the program.)
2. lines it can't be sure about, or that mustn't get a verdict;
3. the screens, from HOME by the words a student types and from Calculate's TOOLS; nothing of it with the + off;
4. several lines, a page of My files: the first wrong one is marked, what squaring added may be left out, the pairs of 1. again, its menus.
Keys: v200aqamathstest.py's compact ones (; EXE, _ DOWN, | UP, > RIGHT, = is =, # TOOLS, $ the next tab, ' ALPHA)."""
import os, re, shutil, subprocess, sys, tempfile
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from concurrent.futures import ThreadPoolExecutor
import scratch                              # (its temporary folders go when it ends)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
src = open('v200aqamathstest.py').read()
exec(src[src.index('LET = dict'):src.index('def run(')])
SIM = os.environ.get('SIM', '../sim/build/sim')
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
def judge(rows):
    """[line 1, line 2, step, from, to, unit] each -> (verdict, slip, [what it says])"""
    text = ''.join('|'.join((r + [''] * 6)[:6][:2] + [r[2] if len(r) > 2 and r[2] else '0'] + (r + [''] * 6)[3:6]) + '\n' for r in rows)
    p = subprocess.run([SIM, '--check'], input=text.encode(), capture_output=True, timeout=300)
    out = []
    for l in p.stdout.decode('latin-1').split('\n')[:-1]:
        head, *said = l.split('|')
        v, s = head.split()
        out.append((int(v), int(s), [s_.encode('latin-1') for s_ in said]))
    return out
SLIPS = ['', 'lost', 'pm', 'noc', 'sign', 'flip', 'added', 'round']

# 1. the pairs
want = [l.rstrip('\n').split('|') for l in open('v210check_pairs.txt') if l.strip() and l[0] != '#']
got = judge([w[1:7] for w in want])
check('every pair has a verdict', len(got) == len(want) and len(want) >= 400, f'{len(got)} of {len(want)}')
nwrong = cant = misnamed = 0
for w, (v, s, said) in zip(want, got):
    text = '|'.join(w[1:]), v, SLIPS[s], said
    if v == 2: cant += 1; print("CAN'T TELL", *text); continue
    if (v == 1) != (w[0] == 'N') or (w[0] == 'A') != (SLIPS[s] == 'added'): nwrong += 1; print('WRONG', *text)
    if w[0] == 'N' and (w[7] if len(w) > 7 else '') != SLIPS[s]: misnamed += 1; print('SLIP', *text)
print(f"{len(want)} pairs, {sum(w[0] == 'N' for w in want)} of them wrong: {nwrong} wrong verdicts, {cant} times Can't tell, {misnamed} slips misnamed")
check('no wrong verdict', nwrong == 0)
check("Can't tell: none of these", cant == 0)
check('the slip is the one that was made', misnamed == 0)

# 2. (lines, the verdict, what it says)
CASES = [
    (['x^2=-6', 'x^2=-7'], 2, b"Neither line has a real solution"),
    (['sin(x)=((1)/(2))', 'x=30,x=150', '', '', '', 'deg'], 0, b'Same solutions from 0 to 360'),
    (['sin(x)=((1)/(2))', 'x=30', '', '', '', 'deg'], 2, b"Give the question's range"),
    (['x+1', 'x=2'], 2, b'Line 1 is an expression'),
    (['x+', 'x'], 2, b"Line 1 can't be read here"),
    (['Ans+1', 'x'], 2, b"Line 1 can't be read here"),
    (['x=3', 'x=x'], 0, b'always true'),
    (['x=x', 'x=3'], 1, b"Line 1 is always true, line 2 isn't"),
    (['ln(x^2)', '2ln(x)'], 0, b'The same wherever line 2 has a value'),
    (['e^x+1=1', 'x=0'], 1, b"x=0 doesn't fit line 1"),
    (['x^2=5x', 'x=5'], 1, b'Divided by x, but x can be 0'),
    (['(x-2)(x+1)=3(x-2)', 'x+1=3'], 0, b'Same solutions'),
    (['(x-2)(x+1)=4(x-2)', 'x+1=4'], 1, b'Divided by x\x872, but x\x872 can be 0'),
    (['3x^2', 'x^3', '2'], 1, b'No +c'),
    (['3x^2', 'x^3+C', '2'], 0, b'Line 2 differentiated is line 1'),
    (['x^2', '2x', '1'], 0, b'It is the derivative for every x'),
    (['integrate(x,x)', 'x', '1'], 2, b'Line 1 is an integral already'),
    (['x^2+8x+10', '=(x+4)^2-6'], 0, b'The same for every x'),
    (['Y=x^2+1', '=x^2+2'], 1, b'At x=2'),
    (['x=1,x=2,x=3,x=4,x=5,x=6,x=7,x=8,x=9,x=10,x=11,x=12,x=13,x=14,x=15,x=16,x=17,x=18', 'x=1'], 2, b"can't be read here"),
    (['x^40-1=0', 'x=1,x=-1'], 0, b'Same solutions'),
    (['x^2>4x', '3x>12'], 1, b'fits only line 1'),
    (['V=IR', 'I=((V)/(R))'], None, b''),            # (i is the imaginary unit: whatever it says, it says something)
    (['(' * 90 + 'x' + ')' * 90, 'x'], 2, b"can't be read here"),
    (['x' * 400, 'x'], 2, b''),
]
for (r, v, says), (gv, gs, said) in zip(CASES, judge([c[0] for c in CASES])):
    check('%s -> %s' % (r[0][:40], r[1][:40]), (v is None or gv == v) and says in b'|'.join(said), (gv, said))

# 3. the screens
def run(k, vanilla=False):
    e = {a: b for a, b in os.environ.items() if not a.startswith('SIM_') or a == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_SLOW='1')
    if vanilla: e['SIM_VANILLA'] = '1'
    p = subprocess.run([SIM] + keys(k.replace('.', '{DOT}')).split(), capture_output=True, timeout=240, env=e)
    part = re.split(r'\n(?=KEY )', p.stderr.decode('latin-1'))[-1]
    return p.returncode, ' | '.join(decode(m) for m in re.findall(r'^(?:TEXT|MATH|FIELD) -?\d+ -?\d+ (.*)$', part, re.M))
flat = lambda s: re.sub(r'\s+', '', s)
OPEN = '{CATALOG}"CHECK MY WORKING";'
UP3 = '#|||'                                 # Calculate's TOOLS, from the bottom: Show That, R Form, this
SCREENS = [
    ('the form', OPEN, ['Check My Working', 'Line 1:', 'Line 2:', 'Line 2 is:', 'The next line'], ['From=']),
    ('a lost root', OPEN + 'x²=5x;x=5;$', ["Doesn't follow", 'x=0 is lost: it fits only line 1', 'Divided by x, but x can be 0'], []),
    ('a forgotten minus', OPEN + 'x²=9;x=3;$', ["Doesn't follow", 'x=-3 is lost', 'Both signs are needed'], []),
    ('it follows', OPEN + 'x²=5x;x²-5x=0;$', ['Follows', 'Same solutions'], ["Doesn't"]),
    ('two expressions', OPEN + '(x+3)²;x²+9;$', ["Doesn't follow", 'At x=2 line 1 gives 25', 'and line 2 gives 13'], []),
    ('squaring', OPEN + 'x-2=1;(x-2)²=1;$', ['Follows', 'x=1 is added: it fits only line 2', 'Try each answer in line 1 at the end'], []),
    ('a derivative', OPEN + 'x²;2x;>_;$', ['Follows', 'It is the derivative for every x'], []),
    ('an integral with no +c', OPEN + '2x;x²;>__;$', ["Doesn't follow", 'No +c'], []),
    ('sin: the range has rows', OPEN + 'sx)=0.5;x=30;', ['Range in the question', 'From=', 'To='], []),
    ('sin: without the range', OPEN + 'sx)=0.5;x=30;$', ["Can't tell", "Give the question's range"], []),
    ('sin: with it', OPEN + 'sx)=0.5;x=30;;0;360;$', ["Doesn't follow", 'x=150° is lost'], []),
    ('an inequality', OPEN + "3-x{CATALOG UP EXE UP EXE DOWN DOWN DOWN DOWN DOWN EXE}1;x{CATALOG UP EXE UP EXE DOWN DOWN DOWN DOWN DOWN EXE}2;$", ["Doesn't follow", 'Turn the sign round'], []),
    ('letters found, as Identity Check did', OPEN + "x²+8x+10;(x+'A)²+'B;$", ['An identity when', 'a=4', 'b=-6'], ["Doesn't"]),
    ('nothing typed', OPEN + '$', ['Type what the question gives'], []),
    ('TOOLS has it', '1' + UP3, ['Check My Working', 'Show That', 'R Form'], []),
    ('TOOLS: the last two lines are in it', '1x²=5x;x=5' + UP3 + ';', ['Line 1:', 'x²=5x', 'x=5'], ['?']),
    ('TOOLS: and one EXE checks them', '1x²=5x;x=5' + UP3 + ';;', ["Doesn't follow", 'x=0 is lost'], []),
    ('TOOLS: both calculated', '1x²=5x;x=5;' + UP3 + ';;', ["Doesn't follow", 'x=0 is lost'], []),
    ('TOOLS: one line: the other is to type', '1(x+3)²' + UP3 + ';', ['(x+3)²', '?'], []),
    ('TOOLS: a sum and an equation are no two lines', '12x+1;x=5' + UP3 + ';', ['x=5', '?'], ['2x+1']),
]
for q in ('check my working', 'check working', 'does this follow', 'identity check', 'where is my mistake', 'verify', 'is my working correct'):
    SCREENS.append(('words: ' + q, '{CATALOG}"%s"' % q.upper(), ['Check My Working'], []))
with ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda s: run(s[1]), SCREENS))
for (name, k, has, hasnt), (rc, t) in zip(SCREENS, res):
    f = flat(t)
    check(name, rc == 0 and all(flat(h) in f for h in has) and not any(flat(h) in f for h in hasnt), (rc, t[-400:]))
rc, t = run('1x²#', vanilla=True)
check('+ off: not in TOOLS', rc == 0 and 'Check' not in t, t[-200:])

# 4. several lines: a page of My files that checks its lines (= check; docs/documents.md)
TMP = tempfile.mkdtemp()
def page(text, *changes):
    """{line (from 1): (mark, what it says)} of the page; of each state after a change (line, text), what is different"""
    f = os.path.join(TMP, 'p.md')
    open(f, 'w', encoding='utf-8').write(text)
    p = subprocess.run([SIM, '--doc', f, *[str(x) for c in changes for x in c]], capture_output=True, timeout=300)
    out = []
    for body in re.split(r'^worked out .*\n', p.stdout.decode('latin-1').replace('\x87', '-'), flags=re.M)[1:]:
        out.append({int(m[1]): (m[2], m[3]) for m in re.finditer(r'^(\d+) step \S* (-|follows|after|cant|not|first)(?!\S)(.*)$', body, re.M)})
    return out if changes else out[0]
marks = lambda d: ' '.join(d[i][0] for i in sorted(d))
SQ_ = '= sqrt(x+7)=x-5\n= x+7=(x-5)^2\n'
PAGES = [       # (name, the lines, their marks, {line: what it says})
    ('all right', '= 2x+3=11\n= 2x=8\n= x=4', '- follows follows', {}),
    ('the first wrong one, the ones after it', '= 2x+3=11\n= 2x=14\n= x=7\n= x=8', '- first after not', {3: 'x=4 is lost: it fits only the line above'}),
    ('a heading: a new question', '= 2x=8\n= x=5\n## b\n= 3x=9\n= x=4', '- first - first', {}),
    ('words between two lines are only words', '= 2x=8\nHalf of each side\n\n= x=4', '- follows', {}),
    ('a letter with a value is a letter all the same', '= x=3\n= x+1=4\n= x=3', '- follows follows', {}),
    ('what squaring added may be left out', SQ_ + '= x=2,x=9\n= x=9\n= x=9', '- follows follows follows follows', {3: 'x=2 is added', 5: 'Right to leave out what was added'}),
    ('... at once too', SQ_ + '= x=9', '- follows follows', {4: 'Right to leave out'}),
    ('... not the right one', SQ_ + '= x=2,x=9\n= x=2', '- follows follows first', {5: 'x=9 is lost'}),
    ('... still there at the end: said', SQ_ + '= x=2,x=9', '- follows follows', {4: 'try each answer'}),
    ('... an answer lost elsewhere is no such thing', SQ_ + '= x=9\n# b\n= x^2=81\n= x=9', '- follows follows - first', {7: 'x=-9 is lost'}),
    ('or, as it is written', '= x^2=5x\n= x=0 or x=5', '- follows', {}),
    ('sin: the range of the line above', '= 2sin(x)=1 from 0 to 360\n= sin(x)=0.5\n= x=30,x=150', '- follows follows', {}),
    ('sin: an answer lost', '= 2sin(x)=1 from 0 to 360\n= sin(x)=0.5\n= x=30', '- follows first', {4: 'x=150'}),
    ('sin: no range', '= 2sin(x)=1\n= x=30', '- cant', {3: 'From, To'}),
    ('radians', '= radians\n= 2sin(x)=1 from 0 to 2pi\n= x=pi/6,x=5pi/6', '- follows', {}),
    ('a derivative, its derivative', '= y=x^3-4x\n= derivative: 3x^2-4\n= derivative: 6x', '- follows follows', {}),
    ('an integral with no +c', '= 6x\n= integral: 3x^2\n= integral: x^3', '- first first'.replace('first first', 'first not'), {3: 'No +c'}),
    ('a sign', '= 3-(x-2)\n= 3-x-2', '- first', {3: 'A sign'}),
    ('an inequality turned the wrong way', '= -2x<6\n= x<-3', '- first', {3: 'Turn the sign round'}),
    ('a line that is not read: the next one has no verdict', '= x=2)(\n= x=2\n= x=2', 'cant follows', {3: "The line above can't be read"}),
    ('a derivative of nothing', '= derivative: 2x', 'cant', {2: 'no line above'}),
]
for name, text, want_, says in PAGES:
    d = page('= check\n' + text + '\n')
    check('page: ' + name, marks(d) == want_ and all(s in d.get(i, ('', ''))[1] for i, s in says.items()), d)
d = page('= check\n= 2x=8\n= x=5\n= x=5\n', (3, '= x=4'), (4, '= x=4'), (1, '= letters'), (1, '= check'))
check('page: a line changed: it and the next', marks(d[1]) == 'follows first' and marks(d[2]) == 'follows', d)
check('page: another kind of page and back', not d[3] and marks(d[4]) == '- follows follows', d)
d = page('= x^2=9\n= derivative: 2x\n')
check('page: only where = check says so', not d, d)
# the pairs again, on pages: the same verdicts (those whose text a file can have)
same = other = 0
for unit in ('deg', ''):
    use = [(w, g) for w, g in zip(want, got) if (w[6] if len(w) > 6 else '') == unit and not w[2].startswith('=')]
    text = '= check\n' + '= radians\n' * (not unit)
    at = []
    for w, g in use:
        st, lo, hi = (w[3:6] + [''] * 3)[:3]
        text += '# q\n= %s%s\n= %s%s\n' % (w[1], ' from %s to %s' % (lo, hi) if lo else '', ['', 'derivative: ', 'integral: '][int(st or 0)], w[2])
        at.append(text.count('\n'))
    d = page(text)
    for (w, g), i in zip(use, at):
        if i not in d or "can't be read" in d[i][1]: continue
        ok = {'follows': 0, 'first': 1, 'cant': 2}.get(d[i][0]) == g[0]
        same += ok
        other += not ok
        if not ok: print('OTHER ON A PAGE', w, g, d[i])
print('%d pairs on a page too' % (same + other))
check('page: the pairs have the same verdicts', same > 380 and not other, (same, other))

def on_page(k, text=None, **more):
    """keys from HOME with one file in My files: (code, what the last screen says, the files after)"""
    d = tempfile.mkdtemp(dir=TMP)
    os.mkdir(d + '/My files')
    if text is not None: open(d + '/My files/A.md', 'w').write(text)
    e = {a: b for a, b in os.environ.items() if not a.startswith('SIM_') or a == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_SLOW='1', SIM_CASHOME='1', SIM_STORE=d, **more)
    p = subprocess.run([SIM] + k.split(), capture_output=True, timeout=240, env=e)
    part = re.split(r'\n(?=KEY )', p.stderr.decode('latin-1'))[-1]
    return p.returncode, flat(' | '.join(decode(m) for m in re.findall(r'^(?:TEXT|MATH|FIELD) -?\d+ -?\d+ (.*)$', part, re.M))), {n: open(d + '/My files/' + n).read() for n in os.listdir(d + '/My files')}
MANY = keys('{CATALOG}"CHECK MANY"').strip() + ' '
T3 = keys('2x+3=11;2x=14;x=7;') + ' '
FILE = 'SQRT DOWN DOWN OK OK '                 # HOME > Database > My files, its one file
Q1 = '= check\n= 2sin(x)=1\n= x=30,x=150\n'
UI = [      # (name, keys, file, on the screen, not on it, in a file afterwards)
    ('found by its words', MANY, None, ['Check Many Lines', 'My Files'], [], ''),
    ('a new one: what to do', MANY + 'EXE EXE', None, ['WORKING', 'Checks each line with the one above', 'Type your first line, then EXE'], [], '= check'),
    ('typed: the first wrong line', MANY + 'EXE EXE ' + T3, None, ["Doesn't follow", 'x=4 is lost: it fits only the line above', 'Follows, from a wrong line', 'The first wrong line is marked'], [], ''),
    ('... kept', MANY + 'EXE EXE ' + T3 + 'BACK BACK', None, [], [], '= check\n= 2x + 3 = 11\n= 2x = 14\n= x = 7'),
    ('mended: all of it follows', MANY + 'EXE EXE ' + T3 + 'BACK UP OK DEL DEL 8 EXE DOWN OK DEL 4 EXE', None, ['Every line follows'], ["Doesn't"], ''),
    ('New Document has it', 'SQRT DOWN DOWN OK TOOLS 4 UP', '= 1', ['Check My Working'], [], ''),
    ('Insert', FILE + 'TOOLS 1', Q1, ['Next Line', 'Derivative', 'Integral', 'New Question'], ['Equation'], ''),
    ('a new question', FILE + 'DOWN DOWN TOOLS 1 4 1 EXE BACK BACK', Q1, [], [], '## Question 2\n= 1'),
    ('From, To', FILE + 'DOWN TOOLS 3 EXE EXE', Q1, ['0 to 360', 'Every line follows'], ["Can't tell"], ''),
    ('... in the file', FILE + 'DOWN TOOLS 3 EXE EXE BACK', Q1, [], [], '= 2sin(x) = 1 from 0 to 360\n'),
    ('This Line Is', FILE + 'DOWN DOWN TOOLS 2 2 BACK', '= check\n= y=x^2\n= 2x\n', [], [], '= derivative: 2x\n'),
    ('Page: the third kind', FILE + 'TOOLS UP OK 3', '= x^2=4\n= x=2\n', ["Doesn't follow", 'Both signs are needed'], [], ''),
    ('Page: and back', FILE + 'TOOLS UP OK 1 BACK', Q1, [], [], '= 2sin(x)=1\n= x=30,x=150\n'),
    ('without A-level Maths: said', FILE, Q1, ['CGMATHS.CGP', "Can't tell"], ['Doesn'], ''),
]
def ui(u): return on_page(u[1], u[2], **({'SIM_NOPART': 'check'} if 'without' in u[0] else {}))
with ThreadPoolExecutor(8) as ex: res = list(ex.map(ui, UI))
for (name, k, text, has, hasnt, kept), (rc, t, files) in zip(UI, res):
    check('page: ' + name, rc == 0 and all(flat(h) in t for h in has) and not any(flat(h) in t for h in hasnt) and (not kept or any(kept in f for f in files.values())), (rc, t[-400:], files))
# with CAS (Experimental) off, as it is at first, no search has the page's row, however it is typed; with it on both have it
def rows(k, **more):
    e = {a: b for a, b in os.environ.items() if not a.startswith('SIM_') or a == 'SIM_ROWS'}
    p = subprocess.run([SIM] + keys(k).split(), capture_output=True, timeout=240, env=dict(e, SIM_APP='os', SIM_TEXTLOG='1', SIM_SLOW='1', **more))
    return p.stderr.decode('latin-1')
for where in ('', '1'):
    for q in ('M', 'MANY', 'CHECK', 'CHECK MANY', 'CHECK MANY LINES', 'LINES'):
        k = where + '{SHIFT CATALOG}"%s"' % q
        check('search %s%s: no page with CAS off' % (where, q), 'Check Many' not in rows(k))
    check('search %s: the page with CAS on' % where, 'Check Many' in rows(where + '{SHIFT CATALOG}"CHECK MANY"', SIM_CASHOME='1'))
shutil.rmtree(TMP)
print('v210checktest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
