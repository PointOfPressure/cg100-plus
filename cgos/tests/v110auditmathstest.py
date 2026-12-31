#!/usr/bin/env python3
"""V110AUDITMATHS (22 Dec): what the last look over Calculate, Equation, Distribution, Statistics, Spreadsheet, Prob Sim,
Financial, Python, Base-N, Database and the Question forms found. "(OS)": as measured on OS 02.20 in cgemu.

1. question    Implicit Curve: with no stationary points dy/dx, the tangent and the normal are still given (it was only
               "Can't find..."); x,THETA,T types t where a form is in t; Forces on a Slope: From rest finds the way it moves
2. circle      the angle takes SHIFT 7 (pi: it was a 7); a short decimal is not run into the angles after it
3. calculate   2 before 3/4 is 2(3/4) on EXE (OS); Delete Line on the empty line keeps the last calculation; page keys (OS)
4. one line    3^2 5 on a one-line field is an error, not 3^25 (OS); 1/2 is typed as 1_|2 in cells and forms (OS); after an
               error the cursor is where the reading stopped (OS)
5. equation    AC asks "Delete All?" (OS); infinitely many solutions are written out (OS); LEFT on the first cell goes back
6. statistics  the Catalog, View Window, Edit on an empty row (OS)
7. sheet       DEL on a column's letter leaves its cells (OS), its own Tools (OS); Fill starts with the cell (OS); Range ERROR
   search      MOMENTS lists the question above the magnetic moments; PRIME lists factor()
8. the rest    menus close on the key that opened them (OS); Dimension shows the size it has (OS); Weight typed straight in
               (OS); Prob Sim's RIGHT (OS); small probabilities with a one-digit exponent (OS)
    python3 tests/v110auditmathstest.py [-v]          (SIM=... another build)"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
SIM = os.path.abspath(os.environ.get('SIM', '../sim/build/sim'))
passed = total = 0
OFF = dict(SIM_VANILLA='1', SIM_RAD='1', SIM_LOWER='0')         # the + off


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:300]))


class Scr:
    """The last screen: its big and small text (t), its maths (m), both (all) and its pixels"""
    def __init__(self, keys, **kw):
        e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
        e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_PANEL='1')
        e.update(kw)
        p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=300)
        err = p.stderr.decode('latin1')
        i = err.rfind('\nKEY ')
        log = err[i:] if i >= 0 else err
        self.px = p.stdout
        self.t = re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', log, re.M)
        self.m = re.findall(r'^(?:MATH|FIELD) -?\d+ -?\d+ (.*)$', log, re.M)
        self.all = self.t + self.m
        self.at = {t: (int(x), int(y)) for x, y, t in re.findall(r'^(?:TEXT|MATH|FIELD) (-?\d+) (-?\d+) (.*)$', log, re.M)}
        self.log = log
    def has(self, *w): return all(any(x in t for t in self.all) for x in w)


LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
Y = 'ALPHA MINUS '
def Q(n): return '0 ' + ('DOWN ' * n if n >= 0 else 'UP ' * (1 - n)) + 'OK '        # the n-th Question (from the end: the last row, Discrete, is not counted)
FUR = 129         # (the types after Connected Particles: V110MATHS2's 12, V110MATHS3's 6, then the Further types: V110FMPURE, V110FMSTATS, V110FMMECH)
CIRCLE = 'SQRT DOWN DOWN DOWN OK DOWN DOWN DOWN OK '
MAT = '1 NEXTTAB NEXTTAB OK OK '

#--- 1. the Question forms ----------------------------------------------------------------------
# x^2-3xy+y^2=1 at (3,1): 2x-3y-3xy'+2yy'=0, y'=(3y-2x)/(2y-3x)=3/7; y'=0 on y=2x/3, where -5x^2/9=1: none
IMP = Q(11) + 'XTT SQUARE MINUS 3 XTT ' + Y + 'PLUS ' + Y + 'SQUARE SHIFT LPAR 1 EXE '
s = Scr(IMP + '3 EXE 1 EXE NEXTTAB')
check('implicit: no stationary points: dy/dx and the gradient at the point', s.has('dy/dx', '(3)\\xb9(7)'), s.all)
check('implicit: ... and the tangent there', s.has('y=(3\\x90)\\xb9(7)-(2)\\xb9(7)'), s.m)
s = Scr(IMP + 'NEXTTAB')
check('implicit: no point asked: "No stationary points"', s.has('No stationary points'), s.all)
s = Scr(IMP + '3 EXE 1 EXE NEXTTAB UP EXE ' + 'DOWN ' * 40)
check('implicit: ... and the Working says why', s.has('No real roots: no stationary point here') or s.has('no stationary points'), s.all)
# (x+y)^2=4 is two lines, y'=-1 everywhere
s = Scr(Q(11) + 'XTT SQUARE PLUS 2 XTT ' + Y + 'PLUS ' + Y + 'SQUARE SHIFT LPAR 4 EXE MINUS 3 EXE 1 EXE NEXTTAB')
check('implicit: a pair of lines: gradient -1, its tangent, none stationary', s.has('Gradient', 'y=\\x87\\x90-2', 'No stationary points'), s.all)
# x^2+xy+y^2=7: y'=0 where y=-2x: 3x^2=7
s = Scr(Q(11) + 'XTT SQUARE PLUS XTT ' + Y + 'PLUS ' + Y + 'SQUARE SHIFT LPAR 7 EXE NEXTTAB')
check('implicit: where there are some they are given as before', s.has('Point') and not s.has('none'), s.all)
# x=t^2, y=2t at t=1: 1/t, (1,2), y=x+1
s = Scr(Q(12) + 'XTT SQUARE EXE 2 XTT EXE 1 EXE NEXTTAB')
check('parametric: x,THETA,T types t', s.has('(1)\\xb9(t)', '(1, 2)', 'y=\\x90+1'), s.all)
s = Scr(Q(12) + 'XTT SQUARE EXE 2 XTT')
check('parametric: ... seen while typing', s.has('2T') or s.has('2t'), s.m)
s = Scr(Q(11) + 'XTT')
check('implicit: x,THETA,T is still x', s.has('\\x90') and not s.has('T'), s.m)
# s=t^3-2t at t=2: 4, 10, 12
s = Scr(Q(-3 - FUR) + 'EXE EXE XTT POW 3 RIGHT MINUS 2 XTT EXE EXE EXE EXE EXE EXE EXE 2 EXE NEXTTAB', SIM_ROWS='1')
check('variable acceleration: s in t with the key: v=3t^2-2, a=12 at t=2', s.has('3t', '6t', '10', '12'), s.all)
s = Scr(Q(-6 - FUR) + 'DOWN ' * 10, SIM_ROWS='1')
check('slope: From rest is one of the ways it moves, and the first', s.has('From rest'), s.t)

#--- 2. the unit circle -------------------------------------------------------------------------
s = Scr(CIRCLE + 'TOOLS 2 SHIFT 7 DIV 3 EXE')
w = Scr(CIRCLE + 'TOOLS 2 RIGHT RIGHT')
check('circle: SHIFT 7 / 3 in radians is 60 degrees', s.px == w.px)
s = Scr(CIRCLE + 'SHIFT 7')
check('circle: SHIFT 7 opens the angle with pi', s.m and '7' not in s.m[-1], s.m)
def dark(keys, x0, y0, x1, y1):
    out = Scr(keys).px
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', out)
    w, d = int(m.group(1)), out[m.end():]
    return sum(d[3 * (w * y + x)] < 128 for y in range(y0, y1) for x in range(x0, x1))
check('circle: 31 degrees: the angles under 0.515, not run into it (0.51531)', dark(CIRCLE + '3 1 EXE', 265, 50, 378, 62) == 0
      or dark(CIRCLE + '3 1 EXE', 246, 50, 264, 62) == 0)       # (Inter is narrower: beside it, with a gap)
check('circle: 30 degrees: beside 1/2, as before', dark(CIRCLE + '3 0 EXE', 265, 50, 378, 75) > 0)

#--- 3. Calculate -------------------------------------------------------------------------------
s = Scr('1 FRAC 3 DOWN 4 UP LEFT LEFT 2 EXE')
check('calculate: 2 before 3/4: 2(3/4) in the history, 3/2', s.has('2((3)\\xb9(4))', '(3)\\xb9(2)'), s.m)
s = Scr('1 1 PLUS 1 EXE TOOLS 2 OK')
check('calculate: Delete Line on the empty line: 1+1 is still there', s.has('1+1'), s.m)
ten = '1 ' + ' '.join('%d EXE' % i for i in range(1, 8))
check('calculate: PGUP goes up a page', Scr(ten + ' PGUP').px != Scr(ten).px)

#--- 4. one line --------------------------------------------------------------------------------
FIN = 'EXP OK DOWN DOWN '
s = Scr(FIN + '3 SQUARE 5 EXE')
check('one line: 3 squared 5: Syntax ERROR', s.has('Syntax ERROR'), s.all)
for n, k in (('Statistics', '4 '), ('Spreadsheet', 'FRAC '), ('Financial', FIN)):
    s = Scr(k + '1 FRAC 2')
    check('one line: %s: 1 FRAC 2 on the line' % n, s.has('1\\xbb2'), s.m)
s = Scr('4 1 DIV 0 EXE BACK 4')
check('one line: Statistics: after 1/0 the cursor is before the 0', s.has('1\\xb940'), s.m)
s = Scr(FIN + '1 DIV 0 EXE BACK 4')
check('one line: Financial: the same', s.has('1\\xb940'), s.m)

#--- 5. Equation --------------------------------------------------------------------------------
s = Scr('2 OK 1 EXE AC')
check('equation: AC: Delete All? with OK and Cancel', s.has('Delete All?', 'OK', 'Cancel'), s.t)
a, b = Scr('2 OK OK 5 EXE AC BACK'), Scr('2 OK OK 5 EXE')
check('equation: ... BACK: the 5 is still there', a.px == b.px)
s = Scr('2 OK OK 1 EXE 1 EXE 2 EXE 2 EXE 2 EXE 4 EXE NEXTTAB')
check('equation: x+y=2, 2x+2y=4: Infinitely Many Solutions, X=2-Y, Y=Y', s.has('Infinitely', 'Many Solutions', 'X=2-Y', 'Y=Y'), s.all)
check('equation: ... in capitals with Lowercase Letters on too, as on the editor',
      s.px == Scr('2 OK OK 1 EXE 1 EXE 2 EXE 2 EXE 2 EXE 4 EXE NEXTTAB', SIM_LOWER='0').px)
s = Scr('2 OK OK 1 EXE 2 EXE 3 EXE 2 EXE 4 EXE 5 EXE NEXTTAB')
check('equation: none: No Solution on the Result tab', s.has('No Solution') and s.at['No Solution'][0] == 0, s.at)

MJ = lambda s: ''.join(s.m).replace('\\x87', '-').replace('\x87', '-').replace('−', '-')
s = Scr('2 DOWN OK OK 1 EXE 3 EXE 1 EXE NEXTTAB DOWN')
check('equation: x²+3x+1: the second root is (-3-√5)/2, its signs on top, as the OS', MJ(s).find('-3-') >= 0 and '3+' not in MJ(s), s.m)
DEC = '2 OK OK 1 DOT 5 EXE 2 EXE 7 EXE 1 EXE 3 EXE 2 DOT 2 5 EXE NEXTTAB'
a, b = Scr(DEC), Scr(DEC + ' FORMAT')
check('equation: 1.5x+2y=7, x+3y=2.25: 6.6 first', '6.6' in MJ(a) and '33' not in MJ(a), a.m)
check('equation: ... FORMAT: 33/5', '33' in MJ(b), b.m)
check('equation: PGDOWN: the last coefficient, PGUP the first', Scr('2 OK OK PGDOWN').px == Scr('2 OK OK DOWN RIGHT RIGHT').px and
      Scr('2 OK OK PGDOWN PGUP').px == Scr('2 OK OK').px)

#--- 6. Statistics ------------------------------------------------------------------------------
s = Scr('4 5 CATALOG 3 1')
check('statistics: CATALOG, Probability, x! after a 5: 5! (it typed 531)', s.has('5!'), s.m)
s = Scr('3 OK OK DOWN DOWN 5 EXE 2 0 EXE DOT 0 5 EXE NEXTTAB', **OFF)
check("distribution: + off: no numbers on a discrete graph's crowded axis (OS)", '0.5' not in s.t, s.t)
s = Scr('4 TOOLS 2')
check('statistics: Tools > Edit on an empty row: nothing', not s.has('0'), s.m)
s = Scr('4 1 EXE 2 EXE TOOLS 5')
check('statistics: View Window opens', s.has('View Window', 'Pre-set Windows'), s.t)

a = Scr('4 1 EXE 2 EXE UP UP UP SHIFT LPAR 5 EXE SHIFT BACK')
check('statistics: Undo after a SUB name takes back the name, not the value typed before it', a.has('1', '2') and not a.has('=5') and
      a.px == Scr('4 1 EXE 2 EXE UP UP UP').px, a.all)

check('statistics: How Many Lists? takes digits only', Scr('4 TOOLS 1 1 SHIFT 7').px == Scr('4 TOOLS 1 1').px)
check("distribution: Tail: PGDOWN is the last row", Scr('3 OK OK PGDOWN').px == Scr('3 OK OK UP').px)

#--- 7. Spreadsheet -----------------------------------------------------------------------------
s = Scr('FRAC 1 EXE UP UP DEL')
check("sheet: DEL on column A's letter: A1 is still 1", re.search(r'^CELL A1 1', s.log, re.M), s.log[-300:])
s = Scr('FRAC 1 EXE UP UP TOOLS')
check('sheet: its Tools: Copy, Cut, Edit, Delete, Insert, no Fill', s.has('Delete', 'Insert') and not s.has('Fill'), s.t)
s = Scr('FRAC 7 EXE UP TOOLS OK OK')
check('sheet: Fill starts with what the cell holds', s.has('7'), s.m)
s = Scr('FRAC TOOLS OK OK DOWN OK 5 EXE')
check('sheet: 5A1:A1 is a Range ERROR', s.has('Range ERROR'), s.t)

check('sheet: BACK on a whole row: still the row', Scr('FRAC DOWN LEFT BACK').px == Scr('FRAC DOWN LEFT').px)

#--- 7b. HOME's search ---------------------------------------------------------------------------
def first(w):
    t = Scr('CATALOG ' + ' '.join('DOT' if c == ' ' else LET[c] for c in w)).t
    return t[t.index('Search: ' + w) + 1]
check('search: MOMENTS, MOMENT: the question above four magnetic moments', [first(w)[:7] for w in ('MOMENTS', 'MOMENT')] == ['Moments'] * 2,
      [first(w) for w in ('MOMENTS', 'MOMENT')])
check('search: PRIME: factor() first', first('PRIME').startswith('factor()'), first('PRIME'))

#--- 8. the rest --------------------------------------------------------------------------------
app = Scr('1')
check('menus: SETTINGS closes Settings from a list inside it', Scr('1 SETTINGS OK SETTINGS').px == app.px)
check('menus: AC does too', Scr('1 SETTINGS OK AC').px == app.px)
check("menus: TOOLS closes Financial's Tools > Graph Color", not Scr('EXP OK TOOLS 3 TOOLS').has('Tools'))
s = Scr(MAT)
check('matrix: m: shows the 1 it has', s.has('1') and '1' in s.m, s.m)
s = Scr(MAT + '0 EXE')
check('matrix: m=0 is not taken', not any(l == '0' for l in s.t), s.t)
s = Scr('SQRT OK OK 5')
check('periodic table: Weight: a digit types it', s.has('Weight :', '5') and not s.has('1.008'), s.t)
s = Scr('SIN OK RIGHT')
check('prob sim: RIGHT opens the number of trials', s.has('Number of Trials'), s.t)

s = Scr('SQRT OK OK 5 DOT DOT 2 EXE OK 1')
check('periodic table: 5..2 is a Syntax ERROR, then the cursor where the reading stopped', '5.1.2' in MJ(s) + ''.join(s.t), s.all)
BACKIN = [('SQRT DOWN OK DOWN OK DOWN', 'SQRT', 'the constant'), ('SQRT OK DOWN RIGHT OK', 'SQRT', 'the element'),
          ('SQRT DOWN DOWN DOWN OK DOWN OK DOWN DOWN DOWN', 'SQRT', 'the formula'), ('SQUARE 1 2 EXE', 'SQUARE', "Base-N's line")]
for k, app, what in BACKIN:
    check('HOME, Calculate, HOME and back: %s is where it was' % what, Scr('%s HOME 1 HOME %s' % (k, app)).px == Scr(k).px)
a = 'SQRT DOWN OK DOWN OK DOWN HOME '
check('... + off: after HOME alone, as the OS; after another app from the start', Scr(a + 'SQRT', **OFF).px == Scr(a[:-6], **OFF).px and
      Scr(a + '1 HOME SQRT', **OFF).px == Scr('SQRT', **OFF).px)
check('... the periodic table opened again is on H', Scr('SQRT OK DOWN RIGHT BACK OK').px == Scr('SQRT OK').px)

print('v110auditmathstest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
