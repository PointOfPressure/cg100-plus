#!/usr/bin/env python3
"""Mechanics: what a hunt for wrong answers found (docs/reports/REPORT-edx-fix7.md). Each case is a question's keys from
HOME on the board named, its answers by hand; then every form with a value it has no use for: used, refused or named."""
import os, re, sys
from said import Said
os.environ['SIM_ROWS'] = '1'     # the rows in the engine's order, each answer in full (cgos/src/formview.c)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
exec(open('oct21stattest.py', encoding='utf-8').read().split('NORM, BIN, DATA')[0])      # its keys, rows and ask
SIM = os.environ.get('SIMBIN', SIM)
typed0 = typed
def typed(s): return [k for q in re.split('(X)', s) for k in (['ALPHA', 'PLUS'] if q == 'X' else typed0(q))]
flat = lambda s: s.replace('| ', '').replace('  ', ' ')
def both(ks, b):
    r, w = run(ks, b), run(ks + ['TOOLS', 'EXE'], b)
    return flat(' | '.join(r['texts'])), flat(' | '.join(w['work'] or r['work']))
# name, {board: keys}, in the answers, in the Working, in neither
CASES = [
    ('R=-3i+4j: the angle from -i', {
        0: 'HOME CATALOG 6 SQUARE MUL 1 RPAR DIV XTT 8 DIV EXE OK OK DOWN MINUS 3 EXE 4 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE'
     }, ['53.13', 'above -i', '126.8698976° from i'], [], ['126.8698976° above']),
    ('tow bar with friction (30-0.1x8x9.8)/8', {
        1: 'HOME CATALOG 4 1 RPAR RPAR SQUARE MINUS EXE OK DOWN DOWN OK DOWN 5 EXE 3 EXE DOWN DOWN 0 DOT 1 EXE 3 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE',
        0: 'HOME CATALOG 4 1 RPAR RPAR SQUARE MINUS EXE OK DOWN DOWN OK DOWN 5 EXE 3 EXE DOWN DOWN 0 DOT 1 EXE 3 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE'
     }, ['a=2.77', 'T=11.25|T=11.3'], ['Friction F=μR'], []),
    ('table with a resistance (29.4-4)/8, 5a+4', {
        1: 'HOME CATALOG 4 1 RPAR RPAR SQUARE MINUS EXE OK DOWN OK DOWN 5 EXE 3 EXE DOWN DOWN DOWN DOWN 4 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE',
        0: 'HOME CATALOG 4 1 RPAR RPAR SQUARE MINUS EXE OK DOWN OK DOWN 5 EXE 3 EXE DOWN DOWN DOWN DOWN 4 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE'
     }, ['a=3.175|a=3.18', 'T=19.'], ['T-4=5a'], []),
    ('slope with a resistance (34.3-4)/11, 6(9.8-a)', {
        1: 'HOME CATALOG 4 1 RPAR RPAR SQUARE MINUS EXE OK DOWN DOWN DOWN OK DOWN 5 EXE 6 EXE DOWN DOWN DOWN DOWN 4 EXE DOWN OK OK DOWN DOWN 3 0 EXE DOWN DOWN DOWN DOWN EXE',
        0: 'HOME CATALOG 4 1 RPAR RPAR SQUARE MINUS EXE OK DOWN DOWN DOWN OK DOWN 5 EXE 6 EXE DOWN DOWN DOWN DOWN 4 EXE DOWN OK OK DOWN DOWN 3 0 EXE DOWN DOWN EXE'
     }, ['a=2.75', 'T=42.'], ['sin 30°-4=5a'], []),
    ('car and trailer up 5 degrees: 1.1-g sin 5', {
        1: 'HOME CATALOG 4 1 RPAR RPAR SQUARE MINUS EXE OK DOWN DOWN OK DOWN 1 2 0 0 EXE 8 0 0 EXE DOWN DOWN DOWN 3 0 0 0 EXE 5 0 0 EXE 3 0 0 EXE DOWN DOWN 5 EXE DOWN DOWN DOWN DOWN EXE',
        0: 'HOME CATALOG 4 1 RPAR RPAR SQUARE MINUS EXE OK DOWN DOWN OK DOWN 1 2 0 0 EXE 8 0 0 EXE DOWN DOWN DOWN 3 0 0 0 EXE 5 0 0 EXE 3 0 0 EXE DOWN DOWN 5 EXE DOWN DOWN EXE'
     }, ['a=0.24', 'T=1180'], ['Up the hill'], ['a=1.1']),
    ('mass M, mu=0.2, 30 degrees: slides down', {
        0: 'HOME CATALOG EXP 9 6 SQRT SQUARE MUL DOT 9 8 DOT XTT DOT MUL RPAR 9 4 SQUARE EXE 3 0 EXE ALPHA 7 EXE DOWN 0 DOT 2 EXE 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE'
     }, ['a=-0.32679g'], [], ['0.67321g']),
    ('mass M, mu=0.8: rests, F=mg sin 30', {
        0: 'HOME CATALOG EXP 9 6 SQRT SQUARE MUL DOT 9 8 DOT XTT DOT MUL RPAR 9 4 SQUARE EXE 3 0 EXE ALPHA 7 EXE DOWN 0 DOT 8 EXE 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE'
     }, ['At rest: a=0', 'F= (gm)÷(2)'], [], ['1.19']),
    ('beam: place X with R1=150: 3x196... x=2.3867', {
        1: 'HOME CATALOG 7 9 7 SQUARE 8 DIV MUL EXE OK OK DOWN 6 EXE 2 0 EXE ALPHA PLUS EXE 1 EXE DOWN DOWN DOWN DOWN 1 5 0 EXE DOWN DOWN DOWN EXE',
        0: 'HOME CATALOG 7 9 7 SQUARE 8 DIV MUL EXE OK OK DOWN 6 EXE 2 0 EXE ALPHA PLUS EXE 1 EXE DOWN DOWN DOWN DOWN 1 5 0 EXE DOWN DOWN DOWN EXE'
     }, ['x=2.3', 'R₂=46'], ['+150×(X-5)=0'], []),
    ('m1 moves Down chosen, goes up: (39.2-24.5-4.243)/9', {
        1: 'HOME CATALOG 4 1 RPAR RPAR SQUARE MINUS EXE OK DOWN DOWN DOWN OK DOWN 5 EXE 4 EXE DOWN DOWN 0 DOT 1 EXE DOWN DOWN DOWN OK OK DOWN DOWN 3 0 EXE DOWN DOWN OK DOWN DOWN OK DOWN DOWN EXE'
     }, ['But m₁ goes up', 'a=1.16', 'T=34.6'], [], ['At rest']),
    ('beam: a mass below 0', {
        1: 'HOME CATALOG 7 9 7 SQUARE 8 DIV MUL EXE OK OK DOWN 6 EXE 2 0 EXE 1 EXE 1 EXE ALPHA PLUS EXE 0 EXE DOWN DOWN 0 EXE DOWN DOWN DOWN EXE',
        0: 'HOME CATALOG 7 9 7 SQUARE 8 DIV MUL EXE OK OK DOWN 6 EXE 2 0 EXE 1 EXE 1 EXE ALPHA PLUS EXE 0 EXE DOWN DOWN 0 EXE DOWN DOWN DOWN EXE'
     }, ['A mass comes out below 0'], [], ['-78.4']),
    ('projectile at t=5, down at 2x10/9.8', {
        1: 'HOME CATALOG 4 6 9 TAN SQUARE SQRT DIV COS RPAR SQUARE EXE 2 0 EXE OK OK DOWN 3 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN 5 EXE DOWN DOWN DOWN DOWN EXE',
        0: 'HOME CATALOG 4 6 9 TAN SQUARE SQRT DIV COS RPAR SQUARE EXE 2 0 EXE 3 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN 5 EXE DOWN DOWN DOWN EXE'
     }, ['Landed: t=2.04'], [], []),
    ('projectile 0.015 m under the point', {
        1: 'HOME CATALOG 4 6 9 TAN SQUARE SQRT DIV COS RPAR SQUARE EXE 2 0 EXE OK OK DOWN 3 0 EXE DOWN DOWN DOWN DOWN 1 5 EXE 5 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE'
     }, ['So it passes just below the point'], [], ['passes through']),
    ('slope: P below 0', {
        1: 'HOME CATALOG EXP 9 6 SQRT SQUARE MUL DOT 9 8 DOT XTT DOT MUL RPAR 9 4 SQUARE EXE OK OK DOWN 3 0 EXE 5 EXE OK DOWN DOWN DOWN DOWN DOWN OK DOWN OK DOWN OK DOWN DOWN DOWN 0 DOT 8 EXE DOWN DOWN DOWN DOWN DOWN EXE'
     }, ['P comes out below 0'], [], ['-9.45']),
    ('forces at a point: F3=-5/cos 30... opposite', {
        1: 'HOME CATALOG DIV 6 COS XTT 8 COMMA RPAR SQUARE DOT 9 EXP DOT EXP 9 6 SQRT SQUARE MUL EXE 5 EXE 0 EXE DOWN 6 0 EXE DOWN 3 0 EXE DOWN DOWN DOWN EXE',
        0: 'HOME CATALOG DIV 6 COS XTT 8 COMMA RPAR SQUARE DOT 9 EXP DOT EXP 9 6 SQRT SQUARE MUL EXE 5 EXE 0 EXE DOWN 6 0 EXE DOWN 3 0 EXE DOWN DOWN DOWN EXE'
     }, ['F3=-8.66', '(the opposite way)'], [], []),
    ('beam: a load off it', {
        1: 'HOME CATALOG 7 9 7 SQUARE 8 DIV MUL EXE OK OK DOWN 6 EXE 2 0 EXE 1 EXE 1 EXE 3 0 EXE 8 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE',
        0: 'HOME CATALOG 7 9 7 SQUARE 8 DIV MUL EXE OK OK DOWN 6 EXE 2 0 EXE 1 EXE 1 EXE 3 0 EXE 8 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE'
     }, ['It is off the beam'], [], ['122.5']),
    ('rod: a weight past its end', {
        1: 'HOME CATALOG SIN COS 8 COMMA SQUARE DOWN DOWN EXE OK DOWN OK DOWN 3 0 EXE 4 EXE 2 0 0 EXE 6 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE',
        0: 'HOME CATALOG SIN COS 8 COMMA SQUARE EXE OK DOWN OK DOWN 3 0 EXE 4 EXE 2 0 0 EXE 6 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE'
     }, ['That is past the end of the rod'], [], ['260 N']),
    ('m=2, a=i+j, forces 5i+5j: one more force', {
        0: 'HOME CATALOG 6 SQUARE MUL 1 RPAR DIV XTT 8 DIV EXE OK OK DOWN 3 EXE 4 EXE 2 EXE 1 EXE DOWN DOWN 2 EXE 1 EXE 1 EXE DOWN DOWN DOWN DOWN EXE'
     }, ['Another force=-3i-3j N'], [], []),
    ('i and j: a later velocity that does not fit', {
        1: 'HOME CATALOG 7 9 DIV COS 9 8 DOT 3 COS DIV SIN DOWN EXE DOWN 2 ALPHA COS MINUS 3 ALPHA TAN EXE ALPHA COS EXE 4 EXE DOWN 6 ALPHA COS PLUS 5 ALPHA TAN EXE EXE',
        0: 'HOME CATALOG 7 9 DIV COS 9 8 DOT 3 COS DIV SIN DOWN EXE DOWN 2 ALPHA COS MINUS 3 ALPHA TAN EXE ALPHA COS EXE 4 EXE DOWN 6 ALPHA COS PLUS 5 ALPHA TAN EXE EXE'
     }, ["The others don't lead to this"], [], []),
    ('graph 0,4,8 at 0,8,8 is 48 m, not 100', {
        1: 'HOME CATALOG 2 SQUARE RPAR 9 SQRT COS DIV MINUS DOT DIV COS 7 SQUARE DOWN DOWN EXE 0 COMMA 4 COMMA 8 EXE 0 COMMA 8 COMMA 8 EXE 1 0 0 EXE DOWN DOWN DOWN EXE',
        0: 'HOME CATALOG 2 SQUARE RPAR 9 SQRT COS DIV MINUS DOT DIV COS 7 SQUARE DOWN DOWN EXE 0 COMMA 4 COMMA 8 EXE 0 COMMA 8 COMMA 8 EXE 1 0 0 EXE DOWN DOWN DOWN EXE'
     }, ['Distance=100 typed', 'values give 48'], [], []),
    ('s=ut+at²/2 with a letter keeps its ×', {
        1: 'HOME CATALOG SQRT 9 8 MUL DIV XTT 8 DIV DOT XTT SQRT SQRT SQUARE RPAR SQUARE 6 XTT DIV COS 9 8 EXE 2 0 EXE ALPHA PLUS EXE DOWN 3 EXE 2 EXE DOWN EXE',
        0: 'HOME CATALOG SQRT 9 8 MUL DIV XTT 8 DIV DOT XTT SQRT SQRT SQUARE RPAR SQUARE 6 XTT DIV COS 9 8 EXE 2 0 EXE ALPHA PLUS EXE DOWN 3 EXE 2 EXE DOWN EXE'
     }, ['x=7', 'v=13'], ['20=X×2+3×2²÷2'], ['32²']),
    ('flat ground', {
        0: 'HOME CATALOG EXP 9 6 SQRT SQUARE MUL DOT 9 8 DOT XTT DOT MUL RPAR 9 4 SQUARE EXE 0 EXE 5 EXE DOWN 0 DOT 2 EXE 2 0 EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN EXE'
     }, ['a=2.04'], ['It moves: friction acts against it'], ['up the slope:']),
    ('beam M, load 2M: 8Mg/4, 3Mg-R1', {
        1: 'HOME CATALOG 7 9 7 SQUARE 8 DIV MUL EXE OK OK DOWN 6 EXE ALPHA 7 EXE 1 EXE 1 EXE 2 ALPHA 7 EXE 2 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE',
        0: 'HOME CATALOG 7 9 7 SQUARE 8 DIV MUL EXE OK OK DOWN 6 EXE ALPHA 7 EXE 1 EXE 1 EXE 2 ALPHA 7 EXE 2 EXE DOWN DOWN DOWN DOWN DOWN DOWN EXE'
     }, ['R₁ = (98m)÷(5)', 'R₂ = (49m)÷(5)'], [], ["don't balance"]),
    ('5 sin 2t to t=3: 5+2.5(1+cos 6)', {
        0: 'HOME CATALOG 2 XTT 6 COS XTT FRAC RPAR SQUARE DOT XTT SQRT SQRT SQUARE RPAR SQUARE 6 XTT DIV COS 9 8 EXE OK DOWN OK DOWN 5 SIN 2 ALPHA DIV RPAR EXE DOWN DOWN DOWN DOWN 0 EXE DOWN 3 EXE DOWN DOWN DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN'
     }, ['Distance=9.90'], ['t = (π)÷(2)'], []),
    ('6 sin(πt/4) to t=6: 72/π', {
        0: 'HOME CATALOG 2 XTT 6 COS XTT FRAC RPAR SQUARE DOT XTT SQRT SQRT SQUARE RPAR SQUARE 6 XTT DIV COS 9 8 EXE OK DOWN OK DOWN 6 SIN SHIFT 7 ALPHA DIV DIV 4 RPAR EXE DOWN DOWN DOWN DOWN 0 EXE DOWN 6 EXE DOWN DOWN DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN'
     }, ['Distance=22.9'], ['t = 4'], []),
    ('t-3√t to t=16: 13.5+13.5', {
        0: 'HOME CATALOG 2 XTT 6 COS XTT FRAC RPAR SQUARE DOT XTT SQRT SQRT SQUARE RPAR SQUARE 6 XTT DIV COS 9 8 EXE OK DOWN OK DOWN ALPHA DIV MINUS 3 SQRT ALPHA DIV RIGHT EXE DOWN DOWN DOWN DOWN 0 EXE DOWN 1 6 EXE DOWN DOWN DOWN DOWN EXE DOWN DOWN DOWN DOWN DOWN DOWN DOWN DOWN'
     }, ['Distance=27'], ['t = 9'], []),
    ('1+sin t: at rest once, where v only touches 0', {
        0: 'HOME CATALOG 2 XTT 6 COS XTT FRAC RPAR SQUARE DOT XTT SQRT SQRT SQUARE RPAR SQUARE 6 XTT DIV COS 9 8 EXE OK DOWN OK DOWN 1 PLUS SIN ALPHA DIV RPAR EXE DOWN DOWN DOWN DOWN 0 EXE DOWN 6 EXE DOWN DOWN DOWN DOWN EXE'
     }, [], ['t = (3π)÷(2)', 'From t=4.71239 to 6'], []),
    ('1/(t-1) breaks off at t=1', {
        0: 'HOME CATALOG 2 XTT 6 COS XTT FRAC RPAR SQUARE DOT XTT SQRT SQRT SQUARE RPAR SQUARE 6 XTT DIV COS 9 8 EXE OK DOWN OK DOWN 1 DIV LPAR ALPHA DIV MINUS 1 RPAR EXE DOWN DOWN DOWN DOWN 0 EXE DOWN 3 EXE DOWN DOWN DOWN DOWN EXE DOWN DOWN'
     }, ['no distance found'], [], ['Distance=']),
    ('s at a time is the displacement', {
        1: 'HOME CATALOG 2 XTT 6 COS XTT FRAC RPAR SQUARE DOT XTT SQRT SQRT SQUARE RPAR SQUARE 6 XTT DIV COS 9 8 EXE OK DOWN OK DOWN 3 ALPHA DIV SQUARE MINUS 1 2 ALPHA DIV PLUS 9 EXE DOWN DOWN DOWN DOWN 0 EXE DOWN 4 EXE DOWN DOWN DOWN DOWN DOWN EXE DOWN DOWN'
     }, ['(displacement)'], [], []),
    ('solver: friction holds it, 2g sin 10', {
        0: 'HOME CATALOG EXP 9 6 7 1 RPAR XTT DOT MUL 9 RPAR 2 SQUARE 6 EXE EXE DOWN DOWN DOWN EXE 1 0 EXE 2 EXE DOWN 0 DOT 8 EXE 0 EXE DOWN DOWN DOWN DOWN DOWN EXE',
        1: 'HOME CATALOG EXP 9 6 7 1 RPAR XTT DOT MUL 9 RPAR 2 SQUARE 6 EXE EXE DOWN DOWN DOWN EXE 1 0 EXE 2 EXE DOWN 0 DOT 8 EXE 0 EXE DOWN DOWN DOWN DOWN DOWN EXE'
     }, ['at rest: a=0', 'F=3.404'], [], []),
    ('solver: P=5 below friction 9.8', {
        0: 'HOME CATALOG EXP 9 6 7 1 RPAR XTT DOT MUL 9 RPAR 2 SQUARE 6 EXE EXE DOWN DOWN EXE 0 EXE 2 EXE DOWN 0 DOT 5 EXE 5 EXE DOWN DOWN DOWN DOWN DOWN EXE',
        1: 'HOME CATALOG EXP 9 6 7 1 RPAR XTT DOT MUL 9 RPAR 2 SQUARE 6 EXE EXE DOWN DOWN EXE 0 EXE 2 EXE DOWN 0 DOT 5 EXE 5 EXE DOWN DOWN DOWN DOWN DOWN EXE'
     }, ['at rest: a=0', 'F=5 N'], [], []),
    ('free body: friction drawn the wrong way', {
        0: 'HOME CATALOG EXP 6 SQUARE SQUARE DOT FRAC 9 POW MINUS EXE EXE EXE 0 EXE 0 EXE DOWN EXE EXE EXE 2 ALPHA COMMA EXE EXE DOWN DOWN EXE EXE ALPHA 6 EXE DOWN DOWN DOWN EXE 3 0 EXE EXE DOWN EXE EXE EXE DOWN EXE DOWN DOWN DOWN DOWN EXE 3 0 EXE EXE DOWN DOWN DOWN DOWN DOWN EXE 3 0 EXE EXE DOWN DOWN DOWN EXE NEXTTAB',
        1: 'HOME CATALOG EXP 6 SQUARE SQUARE DOT FRAC 9 POW MINUS EXE EXE EXE 0 EXE 0 EXE DOWN EXE EXE EXE 2 ALPHA COMMA EXE EXE DOWN DOWN EXE EXE ALPHA 6 EXE DOWN DOWN DOWN EXE 3 0 EXE EXE DOWN EXE EXE EXE DOWN EXE DOWN DOWN DOWN DOWN EXE 3 0 EXE EXE DOWN DOWN DOWN DOWN DOWN EXE 3 0 EXE EXE DOWN DOWN DOWN EXE NEXTTAB'
     }, ['=0.57735', '(friction acts the'], [], ['-0.57735']),
    ('rod on a peg that tips up', {
        1: 'HOME CATALOG EXP 1 6 DIV SIN SQUARE 6 DOT 6 9 POW DOT 4 SQUARE COMMA DOT 9 6 DOWN DOWN EXE EXE EXE 3 0 EXE 4 EXE 5 0 EXE DOWN 6 0 EXE 4 EXE DOWN DOWN 2 EXE DOWN DOWN DOWN NEXTTAB',
        0: 'HOME CATALOG EXP 1 6 DIV SIN SQUARE 6 DOT 6 9 POW DOT 4 SQUARE COMMA DOT 9 6 EXE EXE EXE 3 0 EXE 4 EXE 5 0 EXE DOWN 6 0 EXE 4 EXE DOWN DOWN 2 EXE DOWN DOWN DOWN NEXTTAB'
     }, ['It tips up'], [], ['-17.5', '-4.2']),
    ('speed √32: only t=2', {
        1: 'HOME CATALOG EXP 1 6 DIV SIN SQUARE 6 DOT 7 9 DIV COS 9 8 DOT 3 COS DIV SIN DOT 2 SQUARE SQRT DIV 9 6 MUL EXE EXE DOWN EXE 2 ALPHA DIV EXE ALPHA DIV SQUARE EXE DOWN DOWN LPAR 0 COMMA 0 RPAR EXE DOWN DOWN SQRT 3 2 RIGHT EXE DOWN DOWN DOWN DOWN DOWN NEXTTAB',
        0: 'HOME CATALOG EXP 1 6 DIV SIN SQUARE 6 DOT 7 9 DIV COS 9 8 DOT 3 COS DIV SIN DOT 2 SQUARE SQRT DIV 9 6 MUL EXE EXE DOWN EXE 2 ALPHA DIV EXE ALPHA DIV SQUARE EXE DOWN DOWN LPAR 0 COMMA 0 RPAR EXE DOWN DOWN SQRT 3 2 RIGHT EXE DOWN DOWN DOWN DOWN DOWN NEXTTAB'
     }, ['t=2 s'], [], ['2√(2)']),
    ('ladder: a weight of 20g', {
        1: 'HOME CATALOG RPAR XTT POW POW SQUARE 6 EXE EXE EXE EXE EXE 6 0 EXE 8 EXE DOWN 2 0 ALPHA COMMA EXE DOWN DOWN DOWN DOWN DOWN NEXTTAB'
     }, ['S=56.6'], [], ['ERROR']),
]
CON, FMA, MOM = ('pulley', 'Connected Particles', 14), ('resultant', 'Forces as Vectors', 14), ('moments', 'Moments', 13)
SL, PRO = ('forces on a slope', 'Forces on a Slope', 12), ('projectile', 'Projectile', 15)
def q(name, form, vals, a, w=(), x=(), more=(), boards=(1, 0)):
    """the same question on each board; more: the two rows only Edexcel has"""
    CASES.append((name, {b: ask(*form, vals, more if b else (), b) for b in boards}, a, w, x))
A0 = (0,)
q('R=-3i-4j', FMA, (0, '-3', '-4'), ['53.13', 'below -i', '126.8698976° from i'], x=['126.8698976° below'], boards=A0)
q('R=3i-4j', FMA, (0, '3', '-4'), ['53.13', 'below i'], boards=A0)
q('R=-5i', FMA, (0, '-5'), ['Along -i'], x=['180'], boards=A0)
q('R=4j', FMA, (0, N, '4'), ['Along j'], boards=A0)
# by hand: 2x9.8/8; 2x3x5x9.8/8
q('both hang, mu typed', CON, (0, '5', '3', N, N, '0.2'), ['Not used: μ', 'a=2.45', 'T=36.'], more=(N, N))
# by hand: (49-29.4-2-3)/8
q('both hang, resistances', CON, (0, '5', '3', N, N, N, N, '2', '3'), ['a=1.8'], x=['Not used'], more=(N, N))
q('table, a driving force typed', CON, (1, '5', '3', N, N, N, '60'), ['Not used: Driving force', 'a=3.675|a=3.68'], more=(N, N))
# by hand: 3000-800=(1200+m)0.5, T=300+3200x0.5
q('trailer: its mass from a', CON, (2, '1200', N, '0.5', N, N, '3000', '500', '300'), ['m₂=3200', 'T=1900'], more=(N, N))
# by hand: 0.8<tan 30 is false, so at rest; mg/2 pull: P=mg sin 30, no friction
q('mass M, P=2mg up: (2-0.5-0.2cos 30)g', SL, ('30', 'm', N, '0.2', '2mg'), ['a=1.3268g'], boards=A0)
q('moving, P empty, mu typed: let go', SL, ('30', 'm', N, '0.2'), ['a=-0.32679g'], x=['P=gm'], boards=A0)
q('beam: a letter place for the load', MOM, (0, '6', '20', '1', '1', '30', '8'), ['It is off the beam'])
q('projectile, U and the angle beside Up', PRO, ('20', '30', N, '15', N, N, N, N, N, N, N, '1'), ['Not used: Up', 'R=35.3'], boards=A0)
q('projectile, only the angle beside Up', PRO, (N, '30', N, '15', N, N, N, N, N, N, N, '1'), ['needed: speed across'], boards=A0)
GRAPH, IJ = ('velocity time', 'Velocity-Time Graph', 6), ('motion with', 'Motion with Vectors', 6)
q('graph: 48 m typed and right', GRAPH, ('0,4,8', '0,8,8', '48'), ['Distance=48'], x=['ERROR'])
q('a start and a velocity typed as (1,2), (3,4)', IJ, ('(1,2)', '(3,4)', N, '2'), ['r=7i+10j'], x=['Not used'])
VAR = ('variable acceleration', 'Variable Acceleration', 14)
q('variable acceleration: a start time alone', VAR, (1, '3x²-4x', N, '1'), ['Not used: Start t'], boards=(1,))
LAD = ('ladder', 'Ladder', 11)
q('ladder: a load below 0', LAD, (0, 0, '60', '4', N, '100', N, '-700', '2'), ['0 or more'], x=['S='], boards=(1,))
q('ladder: a place without a load', LAD, (0, 0, '60', '4', N, '100', N, N, '1'), ['Not used:', 'S=28.9'], boards=(1,))
JOBS = [(n, b, ks if isinstance(ks, list) else ks.split(), a, w, x) for n, by, a, w, x in CASES for b, ks in by.items()]
with ThreadPoolExecutor(4) as pool: GOT = list(pool.map(lambda j: both(j[2], j[1]), JOBS))
for (n, b, ks, a, w, x), (ga, gw) in zip(JOBS, GOT):
    a = [s.split('|')[b] if '|' in s else s for s in a]                    # (AQA's digits|Edexcel's 3 s.f.: a half goes up)
    n = '%s, %s' % (n, 'Edexcel' if b else 'AQA')
    why = [s for s in a if s not in Said(ga) and s.replace('=', '= ') not in ga] + [s for s in w if s not in Said(gw)] + ['not: ' + s for s in x if s in ga + gw]
    check(n, not why, '%s | %s | %s' % (why, ga[:300], gw[:200]))
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
