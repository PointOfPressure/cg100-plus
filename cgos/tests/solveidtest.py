#!/usr/bin/env python3
"""SOLVEID (23 Dec): an equation that is true for every x says so. solve(3(x+2)=3x+6) said "No Solution" and
solve((x+1)^2=x^2+2x+1) listed 24 decimals. Keys from HOME on every board: Calculate (solve(, trigsolve(, an equation with
EXE alone), Trig Solve, Trig Equation, Tangent and Normal, a graph's Equation row, Casio's Solver with + on; with + off
the Solver is as it was. What is true was worked by hand.

    python3 tests/solveidtest.py [-v]          (SIM=... another build)"""
import functools, sys
from said import Said
from concurrent.futures import ThreadPoolExecutor
from wronganstest import SIM, form, keys, play, texts, LET, os, subprocess
V = '-v' in sys.argv
BOARDS = (0, 1, 2) if '[BOARD_GCSE]' in open('../src/board.c', encoding='utf-8').read() else (0, 1)
C = []
def add(name, run, want, no=()): C.append((name, run, want, no))
def shown(log, key='EXE'): return ' | '.join(dict.fromkeys(texts(log[log.rfind('\nKEY ' + key):])))
def tidy(s): return s.replace('| ^2 ', '^2')

@functools.lru_cache(None)
def row(word, ks):
    log = play(list(ks), 2, True)
    return next(i for i, t in enumerate(t for t in texts(log[log.rfind('\nKEY '):]) if 'Search:' not in t) if t.startswith(word + '('))
def calc(line, board, deg=True, word='solve', env={}):
    """word( found by HOME's search, its argument typed, EXE; then its Working"""
    ks = ['HOME', 'CATALOG'] + [LET[c] for c in word.upper()] if word else ['HOME', '1']
    if word: ks += ['DOWN'] * (row(word, tuple(ks)) if board == 2 else 0) + ['EXE']       # (GCSE's own forms are listed first)
    ks += keys(line)
    return shown(play(ks + ['EXE'], board, deg, env)) + ' || ' + shown(play(ks + ['EXE', 'TOOLS', 'EXE'], board, deg, env))

NOT = ['No Solution', 'Math ERROR', '{', 'EXIT']
for b in BOARDS:
    n = ' (board %d)' % b
    for line in ('3(x+2)=3x+6', '(x+1)^2=x^2+2x+1', '(x+1)^{3}=x^{3}+3x^2+3x+1', 'x=x', 'x-x', '0x=0', 'sin(x)^2+cos(x)^2=1', '2(ax+b)=2ax+2b,x',
                 'x^2-9=(x-3)(x+3)', '4^{x}=2^{2x}', 'sin(2x)=2sin(x)cos(x)'):
        add('solve(%s): every x' % line + n, lambda line=line, b=b: calc(line, b), ['True for every x'], NOT)
    add('the letter is named: y' + n, lambda b=b: calc('2(y+1)=2y+2', b), ['True for every Y'], NOT)
    add('a gap is said: 1/x=1/x' + n, lambda b=b: calc('frac{1}{x}=frac{1}{x}', b), ['True for every x', 'Where both sides have a value'], NOT)
    add('sqrt(x^2)=x: not for every x' + n, lambda b=b: calc('sqrt{x^2}=x', b), ['True for a range of x'], ['No Solution', 'True for every', 'EXIT'])
    add('sqrt((x-3)^2)=x-3' + n, lambda b=b: calc('sqrt{(x-3)^2}=x-3', b), ['True for a range of x'], ['No Solution', 'True for every', 'EXIT'])
    add('2x+a=2x+b: only about a and b' + n, lambda b=b: calc('2x+a=2x+b,x', b), ['cancels out'], ['No Solution', 'EXIT'])
    for line in ('3(x+2)=3x+7', 'x+1=x', '0x=5', '(x+1)^2=x^2+2x+2'):
        add('solve(%s): none' % line + n, lambda line=line, b=b: calc(line, b), ['No Solution'], ['True for'])
    for line, want in (('3(x+2)=2x+6', '{0}'), ('(x+1)^2=x^2+4x+1', '{0}'), ('x^2=9', '-3'), ('ax=bx,x', '{0}'), ('cos(x)=0.5', '60')):
        add('solve(%s): as before' % line + n, lambda line=line, b=b: calc(line, b), [want], ['True for', 'No Solution', 'ERROR'])
    add('an equation with EXE alone' + n, lambda b=b: calc('3(x+2)=3x+6', b, word=''), ['True for every x'], NOT)
    if b < 2:
        add('Trig Solve' + n, lambda b=b: form('Trig Equation', 'trig solve', ['sin(x)^2+cos(x)^2=1'], b, True), ['True for every x', 'Both sides are 1'], ['24', 'No Solution'])
        add('Trig Equation' + n, lambda b=b: form('Trig Equation', 'trig equation', ['3(x+2)=3x+6'], b, True), ['True for every x'], ['No Solution'])
    s = ['HOME', '2', 'DOWN', 'DOWN', 'EXE'] + keys('3(x+2)=3x+6') + ['EXE', 'NEXTTAB']
    add('Solver, + on' + n, lambda b=b, s=s: shown(play(s, b, False), 'NEXTTAB'), ['Lft=', 'Rgt=', 'True for every x, not only this one'])
    add('Solver, + off: as Casio' + n, lambda b=b, s=s: shown(play(s, b, False, {'SIM_VANILLA': '1'}), 'NEXTTAB'), ['Solver | Eq: | x | = | 0 | Lft= | 6 | Rgt='], ['every', 'TOOLS'])
    s2 = ['HOME', '2', 'DOWN', 'DOWN', 'EXE'] + keys('3(x+2)=2x+8') + ['EXE', 'NEXTTAB']
    add('Solver: one root says no more' + n, lambda b=b, s=s2: shown(play(s, b, False), 'NEXTTAB'), ['Lft=', '| 2'], ['every'])
for b in BOARDS:
    g = ['HOME', 'CATALOG'] + [LET[c] for c in 'GRAPH'] + ['EXE'] + keys('x^2-9=(x-3)(x+3)') + ['EXE', 'UP', 'TOOLS', 'UP', 'EXE']
    add("a graph's Equation row: TOOLS, Solve (board %d)" % b, lambda b=b, g=g: shown(play(g, b, False)), ['Working: solve', '| True for every x'], NOT)
if 2 in BOARDS:         # the first row that SOLVE finds with GCSE is that board's own form
    for line, want, no in (('3(x+2)=3x+6', 'True for every x', NOT), ('(x+1)^2=x^2+2x+1', 'True for every x', NOT[:2]), ('3(x+2)=3x+7', 'none', ['True for'])):
        add('GCSE Maths, Solve an Equation: %s' % line, lambda line=line: shown(play(['HOME', 'CATALOG'] + [LET[c] for c in 'SOLVE'] + ['EXE'] + keys(line) + ['EXE', 'NEXTTAB'], 2, True), 'NEXTTAB'), ['Solutions', want], no)
add('Tangent with the line\'s own gradient', lambda: form('Tangent and Normal', 'tangent', ['3x+1', '', '3'], 0), ['this gradient everywhere'], ['never'])
add('Tangent: a gradient it never has', lambda: form('Tangent and Normal', 'tangent', ['3x+1', '', '4'], 0), ['The curve never has this'], ['everywhere'])

def cas(line, board):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_BOARD=str(board), SIM_REASON='1')
    return subprocess.run([SIM, '--cas', line], env=e, capture_output=True, timeout=300).stderr.decode('latin1')
for b in BOARDS:
    for line, want in (('solve(3(x+2)<3x+7)', 'All Real Numbers'), ('solve(3(x+2)>3x+7)', 'No Solution'), ('solve((x+1)^(2)>=x^(2)+2x+1)', 'All Real Numbers'),
                       ('solve((x+1)^(2)>x^(2)+2x+1)', 'No Solution'), ('solve(1/x<=1/x)', 'Where both sides'), ('solve(1<3)', 'Always True'), ('solve(3<1)', 'No Solution'),
                       ('simult(x+Y=3,2x+2Y=6)', 'Infinitely Many'), ('simult(x+Y=3,2x+2Y=7)', 'No Solution'), ('solve(ln(e^(x))=x)', 'True for every'),
                       ('trigsolve(sin(2x)=2sin(x)cos(x),x,0,360)', 'True for every')):
        add('%s (board %d)' % (line, b), lambda line=line, b=b: cas(line, b), [want], ['ERROR'])

if __name__ == '__main__':
    passed = 0
    with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '4'))) as ex: got = list(ex.map(lambda c: tidy(c[1]()), C))
    for (name, _, want, no), g in zip(C, got):
        miss = [w for w in want if w not in Said(g)] + ['NOT ' + w for w in no if w in g]
        passed += not miss
        if V or miss: print('ok  ' if not miss else 'FAIL', name, miss, g[:700] if miss else '')
    print('passed %d of %d' % (passed, len(C)))
