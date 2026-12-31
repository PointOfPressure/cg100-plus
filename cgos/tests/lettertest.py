#!/usr/bin/env python3
"""lettertest: a letter typed where a CG100+ tool wants a number (src/letters.h), REPORT-letter-guard.md.
    tests/lettertest.py [-v] [--update] [--sim PATH] [--list]
Every setup form of x_eqx.c with number fields (read out of its source: a form or a field with no case here fails), both
boards, the keys replayed from HOME. FORMS gives each form a sensible question; then each number field in turn gets
  0        a number: the screen the old silent reading gave (only to compare with)
  K        never stored: refused with the reason, or carried (k is on the screen); never the screen of 0
  K        stored, the question's own value: "K=... (stored)" over the screen that the number itself gives, or carried
and the question itself, without letters, is the control: its screens are lettertest_expected.txt, recorded with
origin/main's simulator (--update --sim MAIN/cgos/sim/build/sim), so they are what they were before.
Edexcel's own forms (eforms, NAME/edx below: src/x_mech.c, src/x_alg.c) were recorded with the build that brought them.
Prints 'passed N of M'."""
import hashlib, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
A = sys.argv[1:]
V, UPDATE, LIST = '-v' in A, '--update' in A, '--list' in A
SIM = os.path.abspath(A[A.index('--sim') + 1]) if '--sim' in A else os.path.abspath('../sim/build/sim')
ONLY = A[A.index('--only') + 1].split(',') if '--only' in A else None
OS_IMG = os.environ.get('CG100_OS', '')
passed = total = 0
bad = []
def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok: bad.append(name)
    if V or not ok: print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ' / '.join(why)[:300] if isinstance(why, (list, tuple)) else why))

LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
def word(w): return ['DOT' if c == ' ' else LET[c] for c in w.upper()]
def tok(s):
    """an expression as keys: capitals and k, t, y are ALPHA letters, x the x key, ^{..} the power template"""
    out, i = [], 0
    names = {'sin(': 'SIN', 'cos(': 'COS', 'tan(': 'TAN', 'ln(': 'SHIFT EXP', 'pi': 'SHIFT 7', 'θ': 'SHIFT 2'}
    while i < len(s):
        for n in names:
            if s.startswith(n, i): out += names[n].split(); i += len(n); break
        else:
            c = s[i]
            if c == '^':
                j = s.index('}', i); out += ['POW'] + tok(s[i + 2:j]) + ['RIGHT']; i = j
            elif c == 'x': out.append('XTT')
            elif c == '=': out += ['SHIFT', 'LPAR']
            elif c.isalpha(): out += ['ALPHA', LET[c.upper()]]
            else: out.append({'+': 'PLUS', '-': 'MINUS', '*': 'MUL', '/': 'DIV', '(': 'LPAR', ')': 'RPAR', '.': 'DOT', ',': 'COMMA'}.get(c, c))
            i += 1
    return out

# Where each form is. S: Solve a Question's list (its number comes from x_solve.h's order)
def search(w, down=0): return ['HOME', 'CATALOG'] + word(w) + ['DOWN'] * down + ['EXE']
def K(s): return s.split()
CALC = K('HOME EXE')
LP = CALC + K('AC NEXTTAB TOOLS DOWN DOWN DOWN EXE')
EQ = search('equation')
POLY = EQ + K('DOWN EXE DOWN EXE 1 EXE MINUS 2 EXE MINUS 5 EXE 6 EXE TOOLS')
DE = EQ + K('UP EXE')
FD = DE + K('EXE TOOLS DOWN EXE')
DIST = search('distribution')
TI = CALC + K('TOOLS DOWN DOWN DOWN DOWN DOWN EXE')
TE = CALC + K('TOOLS DOWN DOWN DOWN DOWN DOWN DOWN EXE')
TC = CALC + K('SETTINGS 2 2 BACK TOOLS UP EXE')
REC = search('recursion')
GT = search('graph')
PAR = GT + K('UP EXE EXE 3 DOWN XTT SQUARE EXE 2 XTT EXE UP')
D = lambda n: ['DOWN'] * n + ['EXE']

# form: (the way to it, questions). A question: the fields after each other (headings and given rows left out), '' = left
# as it is; '#n' = option n of a choice. The first question is the control; every number field that is filled in some
# question is tried there with a letter.
FORMS = {
 'X_CIRCLE3': (EQ + K('DOWN DOWN DOWN DOWN DOWN EXE EXE'), [['1', '2', '3', '4', '5', '1']]),
 'X_SIGN': (search('sign change'), [['x^{3}-2x-5', '2', '3']]),
 'X_NEWTON': (search('newton'), [['x^{3}-2x-5', '', '2', '3']]),
 'X_FIXED': (search('fixed point'), [['(2x+5)^{1/3}', '', '2', '3']]),
 'X_TRAP': (search('trapezium'), [['x^{2}+1', '', '1', '3', '', '4'], ['x^{2}+1', '', '1', '3', '5', '']]),
 'X_VANGLE': (LP + D(0), [['1', '2', '2', '3', '-1', '4']]),
 'X_VMEET': (LP + D(1), [['1', '2', '3', '1', '1', '2', '2', '5', '1', '1', '-1', '3']]),
 'X_VPLANE': (LP + D(2), [['1', '2', '1', '2', '1', '3', '4', '1', '1']]),
 'X_VDIST': (LP + D(3), [['1', '2', '3', '2', '1', '1', '1', '1', '2']]),
 'X_VTRI': (LP + D(4), [['1', '2', '1', '3', '1', '2', '1', '4', '5']]),
 'X_VMAG': (LP + D(5), [['1', '2', '2', '15']]),
 'X_VAB': (LP + D(6), [['1', '2', '1', '7', '10', '4']]),
 'X_VDIV': (LP + D(7), [['1', '2', '1', '7', '10', '4', '1', '3']]),
 'X_VPAR': (LP + D(8), [['2', 'K', '4', '6', '-9', '12']]),
 'X_VPGRAM': (LP + D(9), [['1', '1', '1', '4', '2', '1', '6', '5', '3']]),
 'X_DIVA': (POLY + K('DOWN DOWN EXE') + D(0), [['2']]),
 'X_DIVL': (POLY + K('DOWN DOWN EXE') + D(1), [['2', '1']]),
 'X_DIVQ': (POLY + K('DOWN DOWN EXE') + D(2), [['1', '2', '3']]),
 'X_FACTOR': (POLY + K('DOWN DOWN DOWN EXE'), [['3']]),
 'X_RPK': (POLY + K('UP EXE') + D(0), [['2']]),
 'X_RPPLUS': (POLY + K('UP EXE') + D(1), [['2']]),
 'X_DE1': (DE + D(0), [['xY', '1', '2']]),
 'X_DE2': (DE + D(1), [['1', '-3', '2', 'x', '1', '2']]),
 'X_DESYS': (DE + D(2), [['x+2Y', '3x+2Y', '1', '2']]),
 'X_FPROP': (FD + D(0), [['N', '', 'N', '', '100', '5']]),
 'X_DTABLE': (DIST + K('UP UP EXE 1 EXE 2 EXE 3 EXE') , None),
 'X_CPDF': (DIST + K('UP EXE'), [['x/4', '1', '3']]),
 'X_LEASTN': (DIST + K('EXE TOOLS DOWN DOWN DOWN DOWN EXE'), [['0.2', '0.95']]),
 'X_RTH': (DIST + K('EXE TOOLS DOWN DOWN DOWN DOWN DOWN EXE'), [['3', '7', '0.4']]),
 'X_ISUB': (TI + D(0), [['2x(x^{2}+1)^{3}', 'x^{2}+1', '1', '2']]),
 'X_IPARTS': (TI + D(1), [['x*sin(x)', '', '1', '2']]),
 'X_IFORM': (TI + D(2), [['x^{2}', '1', '2', '']]),
 'X_IMEAN': (TI + D(3), [['x^{2}', '1', '2', '2.5']]),
 'X_IRMS': (TI + D(4), [['x^{2}', '1', '2', '3']]),
 'X_BINOM': (TE + D(0), [['(1+2x)^{5}', '4', ''], ['(1+2x)^{5}', '', '3']]),
 'X_MACL': (TE + D(1), [['sin(3x)', '4']]),
 'X_KNOWN': (TE + D(3), [['ln(1+2x)', '4', '0.02']]),
 'X_VERIFY': (CALC + K('TOOLS UP UP UP EXE'), [['2sin(x)=1', 'x=30,x=150', '', '0', '360']]),
 'X_RFORM': (CALC + K('TOOLS UP UP EXE'), [['3', '4', '']]),
 'X_CIS': (TC + D(0), [['(1/2)^{K}cos(Kx)', '1', '4']]),
 'X_CISBIN': (TC + D(1), [['cos(Kx)', '5']]),
 'X_SUMS': (REC + K('TOOLS 2'), [['R^{2}', '2', '10']]),
 'X_LINMOD': (search('statistics') + K('NEXTTAB TOOLS 2'), [['', '1', '3', '2', '12']]),
 'X_RANGE': (GT + K('XTT SQUARE MINUS 4 XTT EXE NEXTTAB OK TOOLS 2 9'), [['', '1', '5']]),
 'X_PCART': (PAR + K('TOOLS 7'), [['', '', '1', '2']]),
 'X_PAREA': (PAR + K('TOOLS 8'), [['', '', '1', '2']]),
 'X_PDIFF': (PAR + K('TOOLS 9'), [['', '', '2']]),
 # Solve a Question
 'XS_TANGENT': ('S', [['x^{2}+3x', '2'], ['x^{2}+1', '', '', '10']]),
 'XS_AREA': ('S', [['x^{2}+1', '', '', '1', '2'], ['x^{2}+1', '', '', '1', '3'], ['x^{2}', '#1', 'x+2', '0', '2'], ['x^{2}+1', '#2', '', '-1', '1'], ['x^{2}', '#1', '4', '', '']]),
 'XS_TRIG': ('S', [['2sin(x)=1', '10', '350', ''], ['cos(2x)=0.5', '0', '360', ''], ['tan(x)=1', '-90', '270', ''], ['sin(x)=0.25', '0', '180', ''], ['3cos(x)=2', '0', '720', '']]),
 'XS_PFRAC': ('S', [['(5x+1)/((x-1)(x+2))', '#1', '2', '3', ''], ['(5x+1)/((x-1)(x+2))', '#2', '', '', '4']]),
 'XS_BINOM': ('S', [['(1+3x)^{3}', '4', '0.1', '0.2', '0.3']]),
 'XS_COEF': ('S', [['(1-5x)^{7}', '3+2x', '2', ''], ['(1-5x)^{7}', '3+n*x', '2', '1477']]),
 'XS_PARTS': ('S', [['x*sin(x)', '', '1', '2']]),
 'XS_SUBST': ('S', [['2x(x^{2}+1)^{3}', 'x^{2}+1', '1', '2']]),
 'XS_ROOT': ('S', [['x^{3}-2x-5', '2', '3', '', '', '', '2', '3', '']]),
 'XS_VECT': ('S', [['1', '2', '1', '3', '1', '2', '1', '4', '5']]),
 'XS_IMPLICIT': ('S', [['x^{2}+y^{2}=25', '3', '4', '']]),
 'XS_PARAM': ('S', [['x^{2}', '2x', '2', '']]),
 'XS_TRIANGLE': ('S', [['5', '6', '7'], ['', '', '7', '40', '60'], ['5', '6', '', '', '', '50'], ['5', '6', '', '', '', '', '12']]),
 'XS_SECTOR': ('S', [['5', '1.2'], ['5', '', '4'], ['5', '', '', '12'], ['5', '', '', '', '3'], ['5', '', '', '', '', '6'], ['5', '', '', '', '', '', '18']]),
 'XS_DE': ('S', [['', '', 'xy', '1', '2'], ['', '', 'y', '0', '2', '3', '5']]),
 'XS_RATES': ('S', [['x^{3}', '', '5', '2']]),
 'XS_MODEL': ('S', [['', '', '', '1', '6', '3', '54', '', '', '2', '50', ''], ['', '#1', '', '', '', '', '', '0.3', '0.7', '2', '50', ''], ['#3', '', '', '1', '26', '3', '74', '', '', '2', '50', '21']]),
 'XS_OPT': ('S', [['', '40', '', '']]),
 'XS_CIRCLE': ('S', [['', '(3,-2)', '5', '', '', '', '', '']]),
 'XS_CHORD': ('S', [['x^{2}-3x', '2']]),
 'XS_PERR': ('S', [['3.2', '3.5', '']]),
 'XS_SEQ': ('S', [['', '', '', '3', '7', '15', ''], ['', '2', '3', '5', '', '', ''], ['', '2', '3', '5', '', '', '61']]),
 'XS_BTEST': ('S', [['20', '0.3', '', '5', '2']]),
 'XS_NTEST': ('S', [['50', '4', '', '5', '16', '52'], ['50', '4', '', '5', '16', '', '832']]),
 'XS_COND': ('S', [['0.5', '0.4', '0.2'], ['0.5', '0.4', '', '0.7'], ['0.5', '0.4', '', '', '0.3'], ['0.5', '0.4', '', '', '', '0.3'], ['', '', '0.2', '', '', '', '', '0.3', '2']]),
 'XS_NORMAL': ('S', [['50', '4', '45', '52', '', '0.9'], ['50', '', '', '', '', '', '55', '', '0.8', ''], ['', '', '', '', '', '', '52', '', '0.7', '60', '', '0.95']]),
 'XS_BDIST': ('S', [['20', '0.3', '5', '6', '7', '8', '9', '2', '8', ''], ['', '', '5', '', '', '', '', '', '', '6', '4.2'], ['20', '0.3', '', '6', '', '', '', '', '', '', '', '3']]),
 'XS_FRED': ('S', [['cos(x)^{n}', '0', 'pi/2', '4']]),
 'XS_FSIMP': ('S', [['', 'x^{2}+1', '0', '2', '4', '', ''], ['', 'x^{2}+1', '0', '2', '', '5', '']]),
 'XS_FEUL': ('S', [['', 'x+y', '1', '2', '0.1', '1.2'], ['#2', 'x+y', '1', '2', '0.1', '1.2', '3'], ['#2', 'x+y', '1', '2', '0.1', '1.2', '', '2.3']]),
 'XS_FREC': ('S', [['V=3U+4', '0', '2', '', '5', '100']]),
 'XS_FHCF': ('S', [['252', '105', '42']]),
 'XS_FMOD': ('S', [['7x=3', '11'], ['x=2', '3', 'x=3', '5', 'x=2', '7']]),
 'XS_FPOW': ('S', [['7', '100', '13']]),
 'XS_FBASE': ('S', [['1011', '2', '8']]),
 'XS_FDIV': ('S', [['5328', '9']]),
 'XS_FCNT': ('S', [['#4', '12', '5', '', '7,5', '2,3']]),
 'XS_FTAY': ('S', [['ln(x)', '1', '3', '1.1']]),
 'XS_FDSR': ('S', [['x*D-2Y', '', '0', '1', '2', '4', '']]),
 'XS_FLBN': ('S', [['x^{5}', 'x^{2}', '3']]),
 'XS_FCH': ('S', [['2,1', '1,3', '', '4']]),
 'XS_NITR': ('S', [['', 'x^{3}-x-2', '1', '2', '4', '', '3'], ['#5', 'cos(x)', '0.5', '', '4', '0.6', '']]),
 'XS_NSEQ': ('S', [['1.5,1.3,1.21,1.17,1.15', '0.5']]),
 'XS_NQUA': ('S', [['1/(1+x)', '1', '2', '1', '3']]),
 'XS_NDIF': ('S', [['', 'ln(x)', '2', '0.1', '3']]),
 'XS_NPOL': ('S', [['', '0,1,2,3', '1,3,7,13', '1.5', '2']]),
 'XS_NERR': ('S', [['#1', 'pi', '', '3', '4'], ['#2', '', '', '', '', 'x^{3}', '2.5', '0.05']]),
 'XS_FRSS': ('S', [['10', '4.2', '7.5', '33.6', '88', '-52.4', '', '', '', '5'], ['', '', '', '', '60', '', '', '20'], ['', '', '', '', '60', '', '', '', '0.8']]),
 'XS_SPGF': ('S', [['#1', '', '5', '0.3', '', '2', '3', '']]),
 'XS_SVAR': ('S', [['', '', '6', '0.09', '0.05', '', '', '', '', '5', '95'], ['#1', '', '8', '2', '', '', '11', '5', '', '5', '95']]),
 'XS_STWO': ('S', [['', '', '5', '13', '2.5', '', '4', '10.5', '1.7', '1', '', '5', '95']]),
 'XS_SRANK': ('S', [['', '12,15,18,20', '14,19,22,25,30', '', '', '', '', '', '5'], ['', '', '', '', '14', '4', '5', '', '5'], ['#1', '3,5,-2,6,7', '', '1', '', '', '', '', '5']]),
 'XS_FPTEST': ('S', [['', '5', '#1', '5', '9', '', '', '8'], ['#2', '50', '#1', '5', '52', '16', '8', '53'], ['', '5', '#2', '5', '', '', '', '8', '#3', '1', '11'], ['#2', '50', '#1', '5', '', '', '6', '52', '', '', '', '0.1']]),
 'XS_FEXPO': ('S', [['0.5', '', '', '2', '3', '1', '2', '', '0.5'], ['', '4', '', '', '6', '', '', '2', ''], ['', '', '4', '1']]),
 'XS_CORR': ('S', [['0.6', '20', '', '5', ''], ['0.6', '', '', '5', '0.378']]),
 'XS_SUVAT': ('S', [['', '3', '', '2', '4'], ['20', '3', '7', '', '']]),
 'XS_SLOPE': ('S', [['30', '2', '9.8', '0.2'], ['30', '2', '', '', '20', '1'], ['30', '', '', '0.2', '', '', '17'], ['30', '2', '', '', '', '', '', '3'], ['30', '2', '', '0.2', '20', '', '', '', '10'], ['30', '', '', '0.2', '', '', '', '', '', '20']]),
 'XS_MOMENTS': ('S', [['', '6', '100', '1', '1', '50', '2', '30', '5'], ['', '6', '', '1', '1', '', '', '', '', '40'], ['', '6', '', '1', '1', '', '', '', '', '', '40']]),
 'XS_PROJ': ('S', [['20', '30', '', '', '5', '9.8'], ['', '', '6', '8', '2'], ['20', '', '', '', '', '', '2'], ['20', '', '', '', '', '', '', '30'], ['20', '', '', '', '', '', '', '', '5'], ['', '30', '', '', '', '', '', '', '', '20'], ['20', '30', '', '', '', '', '', '', '', '', '2', '1', '0.5', '3']]),
 'XS_VARACC': ('S', [['#2', 'x^{3}-2x', 'x^{2}', '1', '2', '3', '4', '5', '2', ''], ['#1', 'C*x^{2}', '', '', '', '', '', '', '', '', '12', '2']]),
 'XS_FMA': ('S', [['', '4', '-1', '2', '3', '1', '5', '2', '', '', '1', '2', '3'], ['', '4', '-1', '2', '3', '', '', '', '3', '1']]),
 'XS_CONNECT': ('S', [['#1', '3', '5', '', '', '0.2'], ['#2', '3', '5', '', '', '', '40', '2', '3'], ['', '3', 'M', '2'], ['', '3', 'M', '', '20'], ['#2', '3', '5', '', '', '', '40', '2', '3', '', '20', '', '4'], ['#3', '3', '5', '', '', '0.2', '', '', '', '', '', '30']]),
 'XS_NAPPROX': ('S', [['100', '0.4', '', '45', '']]),
 # AQA's paper 2 (x_paper2.h)
 'XS_STAT': ('S', [['x^{2}-C*x', '', '3'], ['x^{3}+a*x', '', '2']]),
 'XS_VTGRAPH': ('S', [['0,4,10', '0,8,8', '', '', '5'], ['0,4,10', '0,C,C', '40'], ['0,4,10', '0,C,C', '', '40']]),
 'XS_VTGRAPH/edx': ('S', [['0,4,10', '0,8,8', '', '', '5'], ['0,4,10', '0,C,C', '40'], ['0,4,10', '0,C,C', '', '40']]),
 'XS_FUNC': ('S', [['x^{2}', '1', '3', '', '', '']]),
 'XS_INTGIVEN': ('S', [['1', '3', '5', '3', '7', '2', '1', '7', '2', '1']]),
 'XS_VMOVE': ('S', [['(1,2)', '(3,4)', '', '2']]),
 'XS_STRINGS': ('S', [['', '30', '60', '', '2'], ['#2', '3', '4', '2', '', '20']]),
 'XS_TRANS': ('S', [['x^{2}', '2', '3', '4', '5', '']]),
 # AQA's paper 3 (x_paper3.h) and Further Maths (x_further.h, x_further2.h, x_fstats.h)
 'XS_P3PICK': ('S', [['6,4', '2', '', '1']]),
 'XS_P3VENN': ('S', [['', '', '20', '15', '12', '5', '4', '3', '2', '10'], ['', '', '20', '15', '12', '5', '4', '3', '2', '', '47']]),
 'XS_P3DATA': ('S', [['', '', '10', '50', '290', '', '', '', '#3', '4', '5', '7', '6', '2'], ['', '', '10', '50', '', '40'], ['', '', '', '', '', '', '5', '2', '#1']]),
 'XS_P3MODEL': ('S', [['Y=20+80*2^{-KT}', '3', '30', '', '', '5', '25', '5', '1'], ['Y=K*T+C', '2', '11', '4', '17']]),
 'XS_FPGON': ('S', [['6', '2', '']]),
 'XS_FPOLAR': ('S', [['1+cos(θ)', '0', '1']]),
 'XS_FINDDIV': ('S', [['8^{N}-3^{N}', '5']]),
 'XS_FINDSEQ': ('S', [['1', '3U+2', '2*3^{N-1}-1']]),
 'XS_FSUM': ('S', [['R^{2}', '2', ''], ['1/(R*(R+1))', '1', '', '0.9']]),
 'XS_FCIS': ('S', [['(1/2)^{R}cos(Rθ)', '0', '']]),
 'XS_FMAC': ('S', [['(1+x)^{1/2}', '3', '0.1', ''], ['(1+x)^{1/2}', '3', '', '1.1']]),
 'XS_FDE': ('S', [['', '1', '-3', '2', '', '0', '1', '2', '', '1']]),
 'XS_FSYS': ('S', [['x+2Y', '3x+2Y', '1', '2', '1']]),
 'XS_FINT': ('S', [['', 'x^{2}', '1', '2', ''], ['', 'C*x^{2}', '0', '3', '9']]),
 'XS_FCI': ('S', [['', '', '10', '50', '4', '', '', '', '#1', '95', '', '52'], ['', '', '10', '', '', '500', '25400', '', '#1'], ['', '', '10', '50', '', '', '', '', '', '', '3', '52'],
    ['', '', '10', '', '', '', '', '', '#1', '95', '', '', '48', '52'], ['', '', '10', '50', '4', '', '', '#1', '#1', '95', '', '', '', '', '2']]),
 'XS_FMEAN': ('S', [['', '', '10', '50', '4', '', '', '48', '#1', '5', '#1'], ['', '', '10', '', '', '500', '25400', '48', '#1', '5', '#1'], ['1.2,3.4,2.2,5.1,4.4,2.9', '', '', '', '', '', '', '3', '#2', '5', '', '0.2']]),
 'XS_FCHI': ('S', [['12,11', '20,30', '', '', '', '', '5']]),
 'XS_FGOF': ('S', [['12,30,8', '#1', '1,2,1', '', '', '', '', '5'], ['12,30,8', '#3', '', '0', '2', '0.4', '#1', '5']]),
 'XS_FREG': ('S', [['10', '50', '60', '300', '400', '330', '', '', '4', '7', '', '', '5']]),
 'XS_FEST': ('S', [['Y=2x+3', '0.9', '', '5', '1', '10'], ['Y=2x+3', '', '0.9', '5', '1', '10']]),
 'XS_FSPEAR': ('S', [['', '', '0.6', '10', '', '5']]),
 'XS_FLIN': ('S', [['', '', '3.1,0.03', '10', '2,0.1', '3', '2,0.2', '2', '1,0.1', '4', '', '40', '45', '', '5'], ['', '', '3.1,0.03', '10', '', '', '', '', '', '', '', '', '', '0.9'], ['', '', 'B(6,0.4)', '', 'B(4,0.4)', '', '', '', '', '', '', '', '', '', '', '5']]),
 'XS_FUNIF': ('S', [['', '0', '6', '1', '4', '2', '', '3', '2', '4', '', '', '3', '1', '1'], ['', '0', '6', '', '', '', '2', '30', '5', '7']]),
 'XS_FPDF': ('S', [['', '(4-x)/8', '0', '4', '', '', '', '', '', '1.17']]),
 'XS_FDRV': ('S', [['0,1,2', '0.2,0.5,0.3', '', '', '2', '', '1', '2'], ['1,2,3,4', '0.1,0.2,0.3,0.4', '', '', '', '', '3', '4', '2']]),
 'XS_FPOIS': ('S', [['3', '', '', '', '2', '1', '4', '5', '6', '2', '1', '2', '7'], ['', '1.5', '', '', '', '', '4'], ['', '', '100', '0.02', '', '', '3']]),
 'XS_FGEO': ('S', [['0.3', '2', '5', '4', '6', '3'], ['', '1', '2', '', '', '', '0.21', '#1']]),
 'XS_FGROUP': ('S', [['', '10', '0.2', '', '3', '5', '', '2']]),
 'XS_FSIM': ('S', [['37', '100']]),
 'XS_PROOF': ('S', [['N^{2}+N', '', '', '', '', '']]),
 # Edexcel's statistics (x_eqx_stats.h)
 'XS_VENN': ('S', [['12', '8', '', '5', '', '', '', '15', '40', '', '', '', '', '', '#8'], ['p', '0.3', '', '0.1', '', '', '', 'q', '', '', '#7', '0.25', '#1', '0.4', '']]),
 'XS_TABLE': ('S', [['30', '20', '50', '10', '40', '20', '5', '15', '40', '20', '10', '30', '']]),
 'XS_BOTH': ('S', [['20', '3', '18', '25', '100', '8', '90', '110', '']]),
 'XS_PROFIT': ('S', [['50', '2', '46', '53', '', '', '1', '120', '90', '3', '4', '5', '70', '1000', ''], ['', '', '', '', '0.1', '0.2', '2', '5', '4', '', '', '', '3', '', '']]),
 'XS_JOINT': ('S', [['1', '2', '3', '4', '5', '6', 'k/x', '3', '0.1']]),
 'XS_HIST': ('S', [['1', '2', '5', '3', '10', '1', '20', '2', '25', '1', '30', '2', '35', '80', '', '3', '12'], ['10', '18', '15', '12', '25'] + [''] * 9 + ['#2', '', '', '2', '6']]),
 'XS_HCURVE': ('S', [['k*x(6-x)', '1', '5', '60', '10', '20', '40', '']]),
 # Edexcel's own forms (eforms[], src/x_mech.c)
 'XS_VECT/edx': ('S', [['', '1', '2', '1', '3', '1', '2', '1', '4', '5', '6', '2', '3'], ['#1', '1', '2', '1', '3', '1', '2']]),
 'XS_SLOPE/edx': ('S', [['', '30', '2', '#3', '#1', '5', '', '0.2'], ['', '20', '3', '#4', '#4', '30', '15', '', '4'], ['', '30', '', '#3', '', '', '', '0.2', '', '17'], ['', '30', '2', '#3', '', '', '', '', '', '', '3']]),
 'XS_PROJ/edx': ('S', [['20', '', '30', '', '', '5', '9.8', '', '', '', '1'], ['', '', '', '6', '8', '2'], ['28', '', '', '', '', '', '', '40', '20'], ['', '', '', '', '', '', '', '', '', '4', '', '80'], ['', '', '30', '', '', '', '', '', '', '', '', '', '10'], ['', '', '30', '', '', '10', '', '', '', '', '', '', '', '25']]),
 'XS_VARACC/edx': ('S', [['#2', 'x^{2}', 'x', '1', '2', '3', '4', '5', '2'], ['#1', 'x^{2}-3x+7', '2x^{2}-3', '', '', '', '', '', '', '#2', '#2', '1', '1']]),
 'XS_FMA/edx': ('S', [['4', '-1', '2', '3', '1', '5', '', '', '', '2', '1', '2', '3'], ['1', '27', '', '', '', '', '#1', '1', '27']]),
 'XS_LADDER/edx': ('S', [['', '', '60', '4', '', '200', '2', '100', '3'], ['#1', '', '60', '4', '3', '200'], ['', '', '60', '6', '', '200', '', '800', '', '0.3']]),
 'XS_STAGES/edx': ('S', [['2', '4', '10', '', '14', '', '', '6', '', '', '', '200'], ['2', '4', '', '2', '5', '', '0', '3', '', '-1'], ['0', '4', '10', '', '14', '12', '', '6', '3', '', '24']]),
 'XS_VLINE/edx': ('S', [['1', '2', '1', '3', '8', '1', '7', '1', '1', '-1', '2', '0']]),
 # Edexcel's algebra (eforms[], src/x_alg.c)
 'XS_EFUNC/edx': ('S', [['', 'x^{2}+1', '', '', '', '3'], ['#7', '(x+1)/2', '', '', '', '3']]),
 'XS_FIT/edx': ('S', [['', 'Y=A*x+B', '(1,5)', '(3,9)', '', '', '', '4', '12', '']]),
 'XS_CROSS/edx': ('S', [['Y=x^{2}-x', 'Y=C', '', '-1', '3']]),
 'XS_TERMS/edx': ('S', [['', 'C', 'C+2', 'C+6', '2', '']]),
 'XS_RECUR/edx': ('S', [['2', 'C*U+3', '#1', '9', '', '']]),
 'XS_ELOGS/edx': ('S', [['10', 'x', '', '100*x^{3}', '2.76', '3', '9']]),
 'XS_EPROOF/edx': ('S', [['#4', '3x+2Y', '2x-5Y', '28'], ['#6', 'x^{2}', 'x+2', '2']]),
 # Edexcel's calculus (eforms[], src/x_ecalc.inc)
 'XS_STAT/edx': ('S', [['x^{3}-12x', '', '-3', '3', '', '', '', ''], ['x^{2}-C*x', '', '', '', '3', '', '', '']]),
 'XS_TANGENT/edx': ('S', [['x^{2}+3x', '2', '', ''], ['2x+3', '2', '10', '#1']]),
 'XS_AREA/edx': ('S', [['x^{2}+1', '', '', '', '1', '2']]),
 'XS_PFRAC/edx': ('S', [['(5x+1)/((x-1)(x+2))', '#1', '2', '3', '', ''], ['(5x+1)/((x-1)(x+2))', '#2', '', '', '4', ''], ['C/((x-1)(x+2))', '#1', '2', '3', '', '5']]),
 'XS_PARAM/edx': ('S', [['x^{2}', '2x', '2', '', '', '', '', '', '', '', ''], ['x^{2}', '2x', '', '4', '4', '0', '5', '1', '9', '', '#1']]),
 'XS_BINOM/edx': ('S', [['(1+3x)^{3}', '4', '0.1', '0.2', '0.3', '']]),
 'XS_SUBST/edx': ('S', [['2x(x^{2}+1)^{3}', '', 'x^{2}+1', '1', '2']]),
 'XS_ROOT/edx': ('S', [['x^{3}-2x-5', '2', '3', '2.09', '', '', '', '2', '3', '']]),
 'XS_MODEL/edx': ('S', [['', '', '', '1', '6', '3', '54', '', '', '2', '50', '', '', '', '', ''], ['', '', '', '1', '6', '3', '54', '', '', '', '', '', '', '5', '1.4K', ''], ['', '#1', '', '', '', '', '', '0.3', '0.7', '2', '50', '', '', '', '', ''], ['#3', '', '', '1', '26', '3', '74', '', '', '2', '50', '21', '', '', '', ''],
    ['#1', '#2', '#1', '0', '3', '10', '2.79', '', '', '24', '313', '', '', '', '', ''], ['#3', '#3', '', '0', '85', '', '', '', '', '5', '40', '20', '7.5', '', '', '']]),
 'XS_DE/edx': ('S', [['', '3', '12-6y', '0', '5', '', '', '', '', '', ''], ['', '', 'xy', '1', '2', '', '', '', '', '', ''], ['', '', 'C*y', '0', '2', '6', '', '', '9', '4', ''], ['', '', 'C*y', '0', '2', '', '3', '7', '', '', '']]),
 'XS_IMPLICIT/edx': ('S', [['x^{2}+y^{2}=25', '3', '4', '', ''], ['x^{2}+C*y^{2}=25', '3', '4', '', '', '', '3x+4y=25'], ['x^{2}+C*y^{2}=25', '3', '4', '', '', '4x-3y=0', '']]),
 'XS_SECTOR/edx': ('S', [['5', '1.2'], ['5', '', '4'], ['5', '', '', '12'], ['5', '', '', '', '3'], ['5', '', '', '', '', '6'], ['5', '', '', '', '', '', '18'], ['5', '1.2', '', '', '', '', '', '4']]),
 'XS_RFORM/edx': ('S', [['3sin(x)+4cos(x)', '', '', '', '30x', '2', ''], ['3sin(x)+4cos(x)', '', 'A+3sin(x)+4cos(x)', '9', '', '', ''], ['3sin(x)+4cos(x)', '', '2+3sin(x)+4cos(x)', '', '', '', '1']]),
 'XS_RATES/edx': ('S', [['x^{3}', '', '5', '2', '']]),
 'XS_WAVE/edx': ('S', [['', '8', '3', '30', '20', '', '', '', '', '', '4', ''], ['', '', '', '', '', '12', '4', '8', '', '12', '4', '']]),
}
# Edexcel's own rows under a form both boards have (x_eqx.c's more[]): asked with Edexcel only
EDX = {
 'XS_COND': [['0.6', '', '', '', '', '', '', '', '', '0.5', '0.25'], ['', '', '0.2', '', '', '', '', '', '', '', '', '0.3', '0.1'], ['', '', '0.2', '', '', '', '', '0.4', '', '', '', '0.3']],
 'XS_NORMAL': [['50', '4', '45', '52', '', '0.9', '', '', '', '', '', '', '', '46', '54', '95']],
 'XS_BDIST': [['20', '0.3', '', '6'] + [''] * 11 + ['95'], ['20', '0.3', '', '6'] + [''] * 9 + ['3', '9', '95']],
 'XS_P3DATA': [['', '4,10,16,5'] + [''] * 12 + ['0,10,20,30,50', '90']],
 'XS_FDRV': [['1,2,3', '0.2,0.5,0.3'] + [''] * 8 + ['4']],
 'XS_PROOF': [['(N+1)^{3}', '#4', '3^{N}', '', '', '', '1', '4']],
}
# number fields that no question here fills, and why
NOT = {
 'X_AREA': "V210FIND: Solve a Question's Area Between (XS_AREA) is the one form",
 'X_TRIG': "V210FIND: Solve a Question's Trig Equation (XS_TRIG) is the one form",
 'X_BTERM': 'One Term: no menu opens it (Binomial does its job)',
}

def forms(src):
    """x_eqx.c's forms: name, its fields (label, kind) without headings and given rows"""
    s = open(src, encoding='latin-1').read()
    st = open(os.path.join(os.path.dirname(src), 'x_eqx_stats.h'), encoding='latin-1').read()
    for name in ('TROW', 'BAR'):                # its two macros with arguments, written out: name("1", 0, ...)
        body = re.search(r'#define %s\(n[^)]*\) ((?:.*\\\n)*.*)\n' % name, st)
        st = st.replace(body[0], '')
        st = re.sub(r'\b%s\(("\d"), [^)]*?\)(?=,)' % name, lambda m: body[1].replace('\\\n', '').replace('" n "', m[1].strip('"')), st)
    s = s.replace('\n#include "x_eqx_stats.h"\n', '\n' + st)
    macro = {m[1]: m[3] for m in re.finditer(r'#define (VECO?|FX|PXY|LIMITS|ACCROW|PT|STAGE|YGIVEN|SMPL)(\([^)]*\))? ((?:.*\\\n)*.*)\n', s)}
    more = re.findall(r'\bX\((XS_\w+), (more_\w+)', s)      # (MORES, a #define)
    assert more
    s = re.sub(r'(?m)^#define (?:.*\\\n)*.*\n', '', s)
    one = r'\{ ((?:"(?:[^"\\]|\\.)*"|[A-Z0-9]+| )+), (F_\w+), D_\w+'
    out = {}
    for tab in ('forms', 'sforms', 'eforms'):
        i = s.index('static form_t const %s[' % tab)
        part = re.split(r'\n    \[(XS?_\w+)\] = \{ ', re.sub(r'/\*.*?\*/', '', s[i:s.index('\n};', i)], flags=re.S))
        for n, b in zip(part[1::2], part[2::2]):
            if 'field_t const[]){' not in b: continue       # XS_DISCR: a way to its topics, no form
            f = []
            for m in re.finditer(r'\b(VECO?)\(|\b(FX|PXY|LIMITS|ACCROW|PT|STAGE|YGIVEN|SMPL)\b|' + one, b[b.index('field_t const[]){') + 17:]):
                if m[1]: f += [('x=', 'F_NUM'), ('y=', 'F_NUM'), ('z=', 'F_NUM')]
                elif m[2]: f += re.findall(one, macro[m[2]])
                else: f.append((m[3], m[4]))
            out[n + '/edx' * (tab == 'eforms')] = [(l.replace('" "', '').strip('" '), k) for l, k in f if k not in ('F_HEAD', 'F_GIVEN')]
    s = s.replace(', AIM }', ', { "Aim %=", F_NUM, D_NONE }')
    for n, t in more:
        i = s.index('static field_t const %s[]' % t)
        out[n] += [(l.replace('" "', '').strip('" '), k) for l, k in re.findall(one, s[i:s.index('};', i)])]
    return out
SRC = forms('../src/x_eqx.c')
TYPES = re.findall(r'XS_\w+', re.sub(r'/\*.*?\*/', '', re.search(r'enum \{ XS_STAT.*?\};', open('../src/x_solve.h').read(), re.S)[0], flags=re.S))[:-1]
EDX_ONLY = TYPES[TYPES.index('XS_NAPPROX'):]
HID = ('XS_P3LDS', 'XS_FUNC', 'XS_DISC', 'XS_SHAPE')         # xs_hidden(): not in Edexcel's list
NUMBER = ('F_NUM', 'F_ANGLE', 'F_WHOLE')

REP = {b'\xe5\xc2': '²', b'\xe5\xc3': '³', b'\x87': '-', b'\xe6\x4b': 'μ', b'\xe6\x47': 'θ', b'\x9c': '°'}
def decode(t):
    b = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), t).encode('latin-1', 'replace')
    for k in REP: b = b.replace(k, REP[k].encode())
    return b.decode('utf-8', 'replace')
MORE = 10        # DOWNs after the answer: every row of it is read
def play(keys, board, store='', vanilla=False, work=False):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    env.update(SIM_APP='os', SIM_BOARD=str(board), SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_ALLROWS='1', SIM_ROWS='1')      # (ALLROWS: DOWN stops at the rows a choice makes idle too: fill() counts them)
    if OS_IMG: env['CG100_OS'] = OS_IMG          # not set: the simulator's own path (an empty one stops it)
    if store: env['SIM_VARS'] = store
    if vanilla: env['SIM_VANILLA'] = '1'
    try: r = subprocess.run([SIM] + keys + ['DOWN'] * MORE + (['EXE'] + ['DOWN'] * MORE) * work, env=env, capture_output=True, timeout=120)
    except subprocess.TimeoutExpired: return ['HUNG'], ''
    log = r.stderr.decode('latin-1').split('\n')
    at = [j for j, l in enumerate(log) if l.startswith('KEY ')] + [len(log)]
    seen = []
    first = len(at) - 2 - MORE - (1 + MORE) * work      # (work: EXE on the answers, the Working of a form in the new look)
    for q in range(first, len(at) - 1):
        here = set()
        for l in log[at[q] + 1:at[q + 1]]:
            m = re.match(r'(TEXT|MATH) (-?\d+) (-?\d+) (.*)', l)
            if m and m[4].strip(): here.add((int(m[3]), int(m[2]), decode(m[4])))
        seen += [t for t in sorted(here) if t[2] not in {x[2] for x in seen}]
        if q == first and refused([t for _, _, t in seen]): break
    if r.returncode: seen.append((0, 0, 'EXIT %d' % r.returncode))
    return [t for _, _, t in seen], hashlib.md5(r.stdout).hexdigest()[:16]

def fill(vals):
    out = []
    for v in vals:
        if not v: out.append('DOWN')
        elif v[0] == '#': out += ['OK'] + ['DOWN'] * int(v[1:]) + ['OK', 'DOWN']
        else: out += tok(v) + ['EXE']
    return out
WHY = 'Type a number here, not a letter'
def refused(s): return any(re.search(r'ERROR|Missing Value|Too Many|Can.t|No Solution|Not enough|No solution', t) for t in s)
def carried(s, L): return any(re.search(r'(?<![A-Za-z])g?%s(?![A-Za-z])' % L, t, re.I) for t in s[1:])

LETTER = {'X_CIS': 'M', 'X_CISBIN': 'M', 'X_VPAR': 'M', 'X_FPROP': 'M', 'XS_P3MODEL': 'M'}
def way(n, b=0):
    w, i = FORMS[n][0], TYPES.index(n.split('/')[0]) if FORMS[n][0] == 'S' else 0
    if b: i -= sum(t in HID for t in TYPES[:i])
    return ['HOME', 'CATALOG'] + word('question') + ['EXE'] + ['DOWN'] * i + ['EXE'] if w == 'S' else w
VIEW = set(re.findall(r'case (XS_\w+):', open('../src/x_look.c').read() + open('../src/x_flook.c').read()))       # the forms in the new look (formview.c)
OLD = {'XS_%s/edx' % t for t in ('SLOPE', 'PROJ', 'VARACC', 'FMA', 'LADDER')}       # (Edexcel's own rows of these: as they were)
jobs = []       # (name, form, question, field, keys, board, store)
for n, (w, qs) in FORMS.items():
    if ONLY and n not in ONLY or not qs: continue
    done = set()
    for q, vals in enumerate(qs + EDX.get(n, [])):
        nm = SRC[n]
        for b in ((1,) if n in EDX_ONLY or '/edx' in n or q >= len(qs) else (0,) if n + '/edx' in SRC or n in HID else (0, 1)):
            jobs.append((n, q, -1, 'ask', way(n, b) + fill(vals) + ['NEXTTAB'], b, ''))
            for i, v in enumerate(vals):
                if not v or nm[i][1] not in NUMBER or (q and i in done and not LIST): continue
                L = LETTER.get(n, 'K')
                if not re.fullmatch(r'-?[\d.]+', v): continue
                for kind, x, st in (('zero', '0', ''), ('none', L, ''), ('kept', L, '%s=%s' % (L, v))):
                    jobs.append((n, q, i, kind, way(n, b) + fill(vals[:i] + [x] + vals[i + 1:]) + ['NEXTTAB'], b, st))
        done |= {i for i, v in enumerate(vals) if v and nm[i][1] in NUMBER}
    for i, (l, k) in enumerate(SRC[n]):
        if k in NUMBER and i not in done and (n, l) not in NOT: check('%s: %s has a case' % (n, l), False, 'no question fills it')
for n, f in SRC.items():
    if not ONLY and any(k in NUMBER for _, k in f) and n not in FORMS and n not in NOT: check('%s has a case' % n, False, 'a form with number fields')
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8'))) as ex: got = dict(zip([(j[0], j[1], j[2], j[3], j[5]) for j in jobs], ex.map(lambda j: play(j[4], j[5], j[6], work=j[0].split('/')[0] in VIEW and j[0] not in OLD), jobs)))
for n, q, i, kind, keys, b, st in jobs:
    s = got[n, q, i, kind, b][0]
    lab = '%s %s%s' % ('edx' if b else 'aqa', n, ' q%d' % q if q else '')
    if kind == 'ask': check(lab + ' the question itself', not refused(s), s); 
    if kind not in ('none', 'kept'): continue
    lab += ' ' + SRC[n][i][0] + (' K not stored' if kind == 'none' else ' ' + st)
    ask, zero = got[n, q, -1, 'ask', b][0], got[n, q, i, 'zero', b][0]
    L = LETTER.get(n, 'K')
    if not any(WHY in t for t in s) and any(re.search(r'\?(?!:)', t) and not any(t in x for x in ask) for t in s): r = 'WRONG: ?'
    elif refused(s): r = 'says why' if any(WHY in t for t in s) else 'refused: ' + ' / '.join(t for t in s if t not in ask)[-90:]
    elif kind == 'kept' and any('stored)' in t for t in s):
        all_, of = re.sub(r'\s', '', ''.join(ask)), lambda t: re.sub(r'\s', '', t) in all_ or any(len(l) > 2 - ('=' in l) and re.sub(r'\s', '', t).lower().startswith(re.sub(r'\s', '', l).lower()) for l, _ in SRC[n])       # (a letter is narrower than its number: the line of what was typed breaks elsewhere, or has one more of its rows)
        rest = [t for t in s if 'stored)' not in t]
        r = 'shown' if all(of(t) or re.search(r'(?i)\b%s(?![a-z])|%s[x\ufffd]' % (L, L), t) for t in rest) else 'SHOWN, OTHER ANSWER %s' % [t for t in rest if not of(t)][:4]
    elif carried(s, L): r = 'carried'
    elif kind == 'none' and s == zero: r = 'WRONG: as 0'
    elif kind == 'kept' and s == ask: r = 'WRONG: silent'
    else: r = 'WRONG?'
    if LIST: print('%-60s %s' % (lab, r + (' ' + ' | '.join(s)[:200] if '?' in r or 'OTHER' in r else '')))
    check(lab, not r.isupper() and 'WRONG' not in r and 'OTHER' not in r, r + ': ' + ' | '.join(s)[:200])
# Not a setup form's field: typed commands, FMin, the curve's own letter, popups. (name, keys, stored, on the screen, not on it)
NO = 'not the letter K'
EXTRA = [
 ('integrate(Kx,0,2)', search('integrate') + tok('k*x,0,2') + ['EXE'], '', r'K', r'undefined'),
 ('integrate(1/x,0,2)', search('integrate') + tok('1') + ['FRAC'] + tok('x') + ['RIGHT'] + tok(',0,2') + ['EXE'], '', r'', r'letter'),
 ('Newton of x^2-K', way('X_NEWTON') + tok('x^{2}-k') + K('EXE DOWN 1 EXE 3 EXE NEXTTAB'), '', NO, r'x.*=\s*1$'),
 ('Iteration of x/2+K', way('X_FIXED') + tok('x*0.5+k') + K('EXE DOWN 1 EXE 3 EXE NEXTTAB'), '', NO, r'no value'),
 ('Sign change of x^2-K', way('X_SIGN') + tok('x^{2}-k') + K('EXE 1 EXE 3 EXE NEXTTAB'), '', NO, r'no value'),
 ('2sin(x)=K', way('XS_TRIG') + tok('2sin(x)=k') + K('EXE 0 EXE 3 6 0 EXE NEXTTAB'), '', NO, r'No Solution'),
 ('x=Kt^2 at a t', way('XS_PARAM') + fill(['k*t^{2}'] + FORMS['XS_PARAM'][1][0][1:]) + ['NEXTTAB'], '', NO, r'No point'),
 ('FMin with a letter', search('fmin') + tok('k+140cos(30x)-480sin(30x)') + K('RIGHT 0 RIGHT 1 2 EXE'), '', r'K=0 \(nothing stored\)', None),
 ('FMin with a stored letter', search('fmin') + tok('k+140cos(30x)-480sin(30x)') + K('RIGHT 0 RIGHT 1 2 EXE'), 'K=510', r'K=510 \(stored\)', None),
 ('Unit Circle, the angle', search('unit circle') + K('3 AC ALPHA LPAR EXE'), '', WHY, None),
 ('Unit Circle, a stored angle', search('unit circle') + K('3 AC ALPHA LPAR EXE'), 'K=60', r'60°=', WHY),
 ('Sampling, On the list', K('HOME 4 TOOLS UP OK OK ALPHA LPAR EXE'), '', WHY, None),
 ('Sampling, a stored number', K('HOME 4 TOOLS UP OK OK ALPHA LPAR EXE 2 EXE'), 'K=60', r'N=60, n=2', WHY),
 ('FMin without one', search('fmin') + tok('140cos(30x)-480sin(30x)') + K('RIGHT 0 RIGHT 1 2 EXE'), '', r'500', r'stored\)'),
]
if not ONLY:
    for nm, keys, st, want, never in EXTRA:
        for b in (0, 1):
            s = play(keys, b, st)[0]
            check('%s %s' % ('edx' if b else 'aqa', nm), any(re.search(want, t) for t in s) and not (never and any(re.search(never, t) for t in s)), s)
# What must be as it was: the questions without letters, and CASIO's own screens (Calculate, Distribution) with
# stored and unstored letters, the + off (SIM_VANILLA) and Calculate with it on
KEEP = [('%s %s q%d' % ('edx' if j[5] else 'aqa', j[0], j[1]), got[j[0], j[1], j[2], j[3], j[5]][1]) for j in jobs if j[3] == 'ask']
if not ONLY:
    own = [('Calculate K+1', CALC + tok('k+1') + ['EXE'], ''), ('Calculate K+1 stored', CALC + tok('k+1') + ['EXE'], 'K=5'), ('Calculate AX stored', CALC + tok('a*x+2') + ['EXE'], 'A=3,X=4')]
    casio = own
    for st in ('', 'K=5'): own.append(('Binomial CD, x=K' + (' stored' if st else ''), K('HOME RIGHT RIGHT RIGHT EXE EXE DOWN DOWN ALPHA LPAR EXE 1 0 EXE DOT 5 EXE EXE'), st))
    for b in (0, 1):
        for van, l in ((False, own), (True, casio)):
            for nm, keys, st in l: KEEP.append(('%s %s%s' % ('edx' if b else 'aqa', nm, ', + off' if van else ''), play(keys, b, st, van)[1]))
EXP = 'lettertest_expected.txt'
if UPDATE:
    with open(EXP, 'w', newline='\n') as f:
        f.write("# lettertest.py's controls: each question without a letter and CASIO's own screens, the md5 of the frames\n# (AQA: the same as commit 36690517's simulator shows; Edexcel: this build's, checked against 9522766b's and 36690517's;\n# V210WORKING: every question again, its method typeset: each number of the answer and the method is on both)\n")
        for k, h in KEEP: f.write('%s | %s\n' % (h, k))
else:
    exp = dict(reversed(l.rstrip('\n').split(' | ')) for l in open(EXP) if l[0] != '#')
    for k, h in KEEP: check(k + ': as it was', exp.get(k) == h, 'the screens differ from the recorded ones')
print('passed %d of %d' % (passed, total))
