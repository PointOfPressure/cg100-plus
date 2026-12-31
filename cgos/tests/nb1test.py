#!/usr/bin/env python3
"""NB1: the night runs' crashes (10 Dec) and Calculate against CASIO's OS 02.20.    tests/nb1test.py [-v]
Crashes (sanitizer build, night/SUMMARY.md): Graph&Table > TOOLS > Linear Equation, a lone x then OK (popup_message
called its NULL 'behind': a jump to 0); Equation > Arithmetic Series in Dark (name_w(-1), cs[-1]); the power-off
picture in Full Screen (boot.c read before gx[]). Here: the run ends normally and the screen is the right one.
Calculate (each answer measured in cgemu --os, Casio's real OS, 11 Dec): SHIFT EXE on the empty line after an
answer repeats the last calculation as a decimal; sin^-1/cos^-1 outside -1..1 is Non-Real ERROR; an answer keeps
its root form only as a\\/b/c with a < 100, b < 1000, c < 100 and two terms at most (else a decimal); roots after
the rational term, in decreasing order; a x10 number is in brackets inside fractions and roots too; after the
Syntax ERROR of a long x10 exponent the cursor is where the OS puts it; MINUS first in a x10 exponent is its sign.
Reads what the simulator draws (SIM_TEXTLOG, SIM_MATHLOG). Prints 'passed N of M'."""
import os; os.environ['SIM_ROWS'] = '1'      # the engine's rows in their order (formview.c)
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = '../sim/build/sim'
VERB = '-v' in sys.argv
passed = total = 0

def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

def run(keys, app='calc', vanilla=True, **kw):
    e = dict(os.environ)
    for k in ('SIM_VANILLA', 'SIM_RAD', 'SIM_DEG', 'SIM_APP', 'SIM_THEME', 'SIM_FULL'): e.pop(k, None)
    e.update(SIM_RAD='1', SIM_LOWER='0', SIM_APP=app, SIM_TEXTLOG='1', SIM_MATHLOG='1')
    if vanilla: e['SIM_VANILLA'] = '1'
    e.update(kw)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=60, env=e)
    err = p.stderr.decode('latin-1').splitlines()
    last = max([i for i, l in enumerate(err) if l.startswith('KEY ')] + [-1])
    shown = []
    for l in err[last + 1:]:
        f = l.split(' ', 3)
        if len(f) == 4 and f[0] in ('MATH', 'TEXT'):
            s = ''.join(ch if ' ' <= ch < '\x7f' else '\\x%02x' % ord(ch) for ch in f[3])
            shown.append((f[0], int(f[1]), s))
    return p.returncode, shown

def answers(shown):
    """the answers drawn (the maths right of the left edge), top to bottom"""
    return [s for k, x, s in shown if k == 'MATH' and x > 0 and s]

def lines(shown):
    """the calculation lines drawn at the left edge"""
    return [s for k, x, s in shown if k == 'MATH' and x < 0 and s]

def texts(shown):
    return [s for k, x, s in shown if k == 'TEXT']

R = '\\x86'             # the root sign in the maths log
X10 = '\\xe6\\xf4\\xe6\\xf5'   # x10 as typed

# --- the crashes -----------------------------------------------------------------------------------
rc, sh = run('TOOLS 2 EXE MUL OK', app='gt')
check('crash gt Linear Equation: lone x, OK', rc == 0 and 'Syntax ERROR' in texts(sh), 'exit %d %s' % (rc, texts(sh)[-3:]))
rc, sh = run('TOOLS 2 EXE MUL OK EXE', app='gt')
check('crash gt Linear Equation: the popup closes, entry goes on', rc == 0, 'exit %d' % rc)
rc, sh = run('TOOLS 3 EXE', app='equation', vanilla=False, SIM_THEME='Dark')
check('crash Equation Arithmetic Series (Dark): runs', rc == 0, 'exit %d' % rc)
check('crash Equation Arithmetic Series (Dark): First terms= row', any('First terms=' in s for k, x, s in sh), str(sh[:4]))
rc, sh = run('TOOLS 3 EXE', app='equation', vanilla=False)
check('crash Equation Arithmetic Series (Light): runs', rc == 0, 'exit %d' % rc)
rc, sh = run('SHIFT AC', app='calc', SIM_FULL='1')
check('crash power-off picture in Full Screen: runs', rc == 0, 'exit %d' % rc)

rc, sh = run('EXE RIGHT RPAR 6 LPAR SHIFT FRAC 9 FRAC DIV FRAC FRAC DIV FRAC LPAR 1 PLUS FRAC TAN FRAC 0 PLUS 0 PLUS FRAC', app='equation')
check('crash Equation editor, tall fraction nest (calc.c marker): runs', rc == 0, 'exit %d' % rc)
rc, sh = run('UP CATALOG 2 EXE OK RIGHT UP OK DOWN TAN EXE VARIABLE DOWN OK', app='gt', vanilla=False, SIM_FULL='1')
check('crash Graph&Table VARIABLE with an Equation row (varmenu fn_name): runs', rc == 0, 'exit %d' % rc)

rc, sh = run('4 EXE PREVTAB RIGHT TOOLS 1 UP UP EXE RIGHT BACK 9 ALPHA COMMA EXE 3 0 SQUARE POW 6 OK LEFT TOOLS', app='gt', vanilla=False, SIM_FULL='1', SIM_THEME='Dark')
check('fuzz: Graph&Table, a Table Range of huge size (row count no longer negative): runs', rc == 0, 'exit %d' % rc)
rc, sh = run('EXE RIGHT 7 EXP10 CATALOG 2 0 1 RIGHT 4 RIGHT 3 1 0 6 0 1 1 DOWN UP 7 3 4 2 9 2 9 5 3 9 8 5 7 UP DOWN 5 2 EXE', app='equation')
check('fuzz: Equation, exact parts at -2^63 (gcd64): runs', rc == 0, 'exit %d' % rc)

rc, sh = run('0 EXE NEXTTAB TOOLS 6 POW AC EXP', app='recur', SIM_FULL='1')
check('night 2: Recursion > TOOLS > Store in List: a power, AC, a key (use after free): runs', rc == 0, 'exit %d' % rc)
rc, sh = run('4 EXE UP TOOLS 3 5 BACK 0 FRAC FRAC FRAC FRAC OK 7 EXE EXP OK', app='gt', vanilla=False, SIM_THEME='Dark')
check('night 2: Graph&Table, a styled row scrolled above the screen (style_mark): runs', rc == 0, 'exit %d' % rc)

# --- SHIFT EXE after an answer -----------------------------------------------------------------------
rc, sh = run('1 PLUS 2 EXE SHIFT EXE')
check('SHIFT EXE after 1+2: the line again', lines(sh) == ['1+2', '1+2'], str(lines(sh)))
check('SHIFT EXE after 1+2: 3 twice', answers(sh) == ['3', '3'], str(answers(sh)))
rc, sh = run('SQRT 8 RIGHT EXE SHIFT EXE')
check('SHIFT EXE after root 8: exact, then the decimal', answers(sh) == ['2' + R + '(2)', '2.828427125'], str(answers(sh)))
rc, sh = run('SQRT 8 RIGHT EXE SHIFT EXE SHIFT EXE')
check('SHIFT EXE twice: two decimals', answers(sh)[-2:] == ['2.828427125', '2.828427125'], str(answers(sh)))
rc, sh = run('SQRT 8 RIGHT EXE SHIFT EXE EXE')
check('SHIFT EXE then EXE: the decimal, then exact again', answers(sh)[-2:] == ['2.828427125', '2' + R + '(2)'], str(answers(sh)))
rc, sh = run('FRAC 1 DOWN 3 RIGHT EXE SHIFT EXE')
check('SHIFT EXE after 1/3: 0.3333333333', answers(sh)[-1:] == ['0.3333333333'], str(answers(sh)))
rc, sh = run('SHIFT EXE')
check('SHIFT EXE on an empty history: nothing', rc == 0 and not answers(sh) and 'Syntax ERROR' not in texts(sh), str(sh))

# --- Non-Real ERROR -------------------------------------------------------------------------------------
for name, keys in (('sin^-1 3', 'SHIFT SIN 3 EXE'), ('cos^-1 3', 'SHIFT COS 3 EXE'), ('sin^-1 -2', 'SHIFT SIN MINUS 2 EXE')):
    rc, sh = run(keys)
    check('%s: Non-Real ERROR' % name, 'Non-Real ERROR' in texts(sh) and 'Math ERROR' not in texts(sh), str(texts(sh)))
rc, sh = run('SHIFT SIN 1 EXE')
check('sin^-1 1 still answers', answers(sh) and 'ERROR' not in ' '.join(texts(sh)), str(answers(sh)))

# --- the root form's limits and order ------------------------------------------------------------------
for name, keys, want in (
        ('root 4215: decimal', 'SQRT 4 2 1 5 RIGHT EXE', '64.92303135'),
        ('root 1001: decimal', 'SQRT 1 0 0 1 RIGHT EXE', '31.63858404'),
        ('2 root 1001: decimal', '2 SQRT 1 0 0 1 RIGHT EXE', '63.2771680'),
        ('root 20000 (100 root 2): decimal', 'SQRT 2 0 0 0 0 RIGHT EXE', '141.4213562'),
        ('root 2 / 100: decimal', 'FRAC SQRT 2 RIGHT DOWN 1 0 0 RIGHT EXE', '0.01414213562'),
        ('2+root5-root3 (three terms): decimal', 'SQRT 5 RIGHT MINUS SQRT 3 RIGHT PLUS 2 EXE', '2.50401717'),
        ('root2+root3+root5: decimal', 'SQRT 2 RIGHT PLUS SQRT 3 RIGHT PLUS SQRT 5 RIGHT EXE', '5.382332347'),
        ('root 999: 3 root 111', 'SQRT 9 9 9 RIGHT EXE', '3' + R + '(111)'),
        ('root 19602: 99 root 2', 'SQRT 1 9 6 0 2 RIGHT EXE', '99' + R + '(2)'),
        ('root 2000: 20 root 5', 'SQRT 2 0 0 0 RIGHT EXE', '20' + R + '(5)'),
        ('root2+root3: root3+root2', 'SQRT 2 RIGHT PLUS SQRT 3 RIGHT EXE', R + '(3)+' + R + '(2)'),
        ('root2+1: 1+root2', 'SQRT 2 RIGHT PLUS 1 EXE', '1+' + R + '(2)')):
    rc, sh = run(keys)
    a = answers(sh)
    check(name, bool(a) and a[-1].startswith(want), str(a))
rc, sh = run('FRAC SQRT 2 RIGHT DOWN 9 9 RIGHT EXE')
check('root 2 / 99: stays exact', bool(answers(sh)) and R + '(2)' in answers(sh)[-1] and '99' in answers(sh)[-1], str(answers(sh)))
rc, sh = run('SETTINGS 1 1 BACK SIN 7 5 RPAR EXE')
check('sin 75 deg: (root6+root2)/4', bool(answers(sh)) and (R + '(6)+' + R + '(2)') in answers(sh)[-1], str(answers(sh)))
rc, sh = run('SETTINGS 1 1 BACK COS 1 5 RPAR EXE')
check('cos 15 deg: (root6+root2)/4', bool(answers(sh)) and (R + '(6)+' + R + '(2)') in answers(sh)[-1], str(answers(sh)))
rc, sh = run('FRAC 1 DOWN 3 RIGHT PLUS SQRT 2 RIGHT EXE')
check('1/3+root2: (1+3root2)/3', bool(answers(sh)) and ('1+3' + R + '(2)') in answers(sh)[-1], str(answers(sh)))

# --- x10 numbers --------------------------------------------------------------------------------------
rc, sh = run('FRAC 3 DOWN 2 EXP10 1 RIGHT EXE')
check('3/(2x10^1): brackets in the fraction', any('(2' + X10 in s for s in lines(sh)), str(lines(sh)))
check('3/(2x10^1) = 3/20', bool(answers(sh)) and '3' in answers(sh)[-1] and '20' in answers(sh)[-1], str(answers(sh)))
rc, sh = run('SQRT 5 EXP10 2 RIGHT EXE')
check('root(5x10^2): brackets in the root', any('(5' + X10 in s for s in lines(sh)), str(lines(sh)))
rc, sh = run('2 EXP10 3 EXE')
check('2x10^3: brackets at the top as before', any(s.startswith('(2' + X10) for s in lines(sh)), str(lines(sh)))
rc, sh = run('EXP10 7 3 3 EXE FORMAT 1')
check('EXP10 733, error, 1: (1x10^733)', any(s.startswith('(1' + X10) for s in lines(sh)), str(lines(sh)))
rc, sh = run('2 EXP10 7 3 3 EXE FORMAT 9')
check('2 EXP10 733, error, 9: exponent 7393', any('^(7393)' in s for s in lines(sh)), str(lines(sh)))
rc, sh = run('1 PLUS 2 EXP10 7 3 3 EXE FORMAT 9')
check('1+2 EXP10 733, error, 9: exponent 7393', any('^(7393)' in s for s in lines(sh)), str(lines(sh)))
rc, sh = run('FRAC 1 DOWN 2 EXP10 1 2 3 RIGHT EXE FORMAT 9')
check('1/(2x10^123): Syntax ERROR, cursor in the exponent', any('^(1293)' in s for s in lines(sh)), str(lines(sh)))
rc, sh = run('2 EXP10 MINUS 3 EXE')
check('2 EXP10 MINUS 3: the sign in the exponent', any('^(-3)' in s for s in lines(sh)), str(lines(sh)))
check('2 EXP10 MINUS 3: not 2000', bool(answers(sh)) and answers(sh)[-1] != '2000' and '\\xe5\\xc0' in answers(sh)[-1], str(answers(sh)))
rc, sh = run('1 DOT 5 EXP10 MINUS 1 2 EXE')
check('1.5 EXP10 MINUS 12: the sign in the exponent', any('^(-12)' in s for s in lines(sh)), str(lines(sh)))
rc, sh = run('2 EXP10 3 MINUS 1 EXE')
check('MINUS later in the exponent: ignored (as the OS)', any('^(31)' in s for s in lines(sh)), str(lines(sh)))

# --- NB1-WRAP: the cursor wraps round at the outer ends of the line (OS 02.20, measured) ---------------------
for name, keys, want in (('RIGHT at the end goes to the start', '1 2 RIGHT 3 EXE', '312'),
                         ('LEFT at the start goes to the end', '1 2 LEFT LEFT LEFT 3 EXE', '123'),
                         ('in a history line too', '1 2 EXE UP UP RIGHT RIGHT RIGHT 3 EXE', '123'),
                         ('RIGHT out of a fraction is not a wrap', 'FRAC 1 2 RIGHT 4 EXE', '3'),
                         ('RIGHT RIGHT after a fraction: 3(1/2)', 'FRAC 1 DOWN 2 RIGHT RIGHT 3 EXE', '\\xbb3\\xbc2'),
                         ('an empty line: RIGHT does nothing', 'RIGHT 5 EXE', '5')):
    rc, sh = run(keys)
    a = answers(sh)
    check('wrap: ' + name, bool(a) and (a[-1] == want or (want.startswith('\\') and '3' in a[-1] and '2' in a[-1])), str(a))

print('nb1test passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
