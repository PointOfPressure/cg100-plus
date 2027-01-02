#!/usr/bin/env python3
"""critsubjectsfix: what the critic of My Subjects, Computer Science, Further Maths, Discrete, Formulae and My files found on 25 Dec
   2026, each as the keys a person presses from HOME, and what the last screen must (and must not) say. The numbers are worked out
   again in by_hand() with Python's own arithmetic.

    tests/critsubjectsfixtest.py [-v] [name...]     --png DIR: each job's last frame

   Keys: critcalcfixtest.py. The files My files shows are made here, in a folder thrown away after."""
import os, re, shutil, subprocess, sys, tempfile
import os; os.environ['SIM_ROWS'] = '1'      # the forms' rows in the engine's order, with its labels in the log (formview.c)
from concurrent.futures import ThreadPoolExecutor
import scratch
import critcalcfixtest as C
from critcalcfixtest import check, flat

STORE = tempfile.mkdtemp(prefix='csf')
SUBJ = 'maths,further=all,biology,chemistry,physics,computing'
S = lambda w: '{SHIFT CATALOG}"%s"' % w
CS, DISC, PH, BIO, MF = '{LEFT}{LEFT}{OK}', '0{UP}{OK}', '{ALPHA}5', '{ALPHA}9', '{SQRT}3'      # (by their letters: they stay when an icon comes in front)
COPY, PASTE = '{SHIFT 0}', '{SHIFT 0};{HOME}1{SHIFT DOT};'
UNDO, REDO = '{SHIFT BACK}', '{SHIFT OK}'
OHM = PH + '61'                                     # Current, V, R, Power
ACT = DISC + '31;{XTT};3;;;{FRAC};5;;;{SQRT};2;{XTT}{COMMA}{FRAC};;'      # A 3, B 5, C 2 after A,B

def files():
    def folder(n):
        d = os.path.join(STORE, n, 'My files')
        os.makedirs(d)
        return lambda f, t: open(os.path.join(d, f), 'wb').write(t.encode('cp1252'))
    a = folder('a')
    a('A empty.txt', '')
    a('Cafe.txt', 'Caf\xe9 \xa35 90\xb0')
    a('Link.txt', 'See https://www.example.org/maths/a-level/further/mechanics/elastic-strings-and-springs/worked-examples.html for more.')
    a('Long.txt', '\n'.join('Line%d' % i for i in range(1, 61)))
    a('A very long file name about the whole of mechanics and more.txt', 'x')
    m, few = folder('m'), folder('few')
    for i in range(261): m('n%03d.txt' % i, 'n')
    for i in range(20): few('n%03d.txt' % i, 'n')

def play(keys, env=None, store=None, vanilla=False):
    """(exit code, the last frame's text, the picture)"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_') or k == 'SIM_ROWS'}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_FIELDLOG='1', SIM_SLOW='1', SIM_SUBJ=SUBJ, SIM_MENUNUM='1')      # (the keys pick rows by number: a setting, off, since v200menunum)
    e.update(env or {})
    e = {k: v for k, v in e.items() if v is not None}
    if vanilla: e['SIM_VANILLA'] = '1'
    if store: e['SIM_STORE'] = os.path.join(STORE, store)
    p = subprocess.run([C.SIM] + C.keys(keys).split(), capture_output=True, timeout=300, env=e)
    raw = re.split(r'\n(?=KEY )', p.stderr.decode('latin-1'))[-1]
    t = ' | '.join(C.decode(re.sub(r'^(TEXT|MATH|FIELD) -?\d+ -?\d+ |^BNLINE ', '', m)) for m in re.findall(r'^(?:TEXT|MATH|FIELD|BNLINE|SHEET) .*$', raw, re.M))
    return p.returncode, t, p.stdout

# (name, keys, what must be there, what must not[, folder of files])
JOBS = [
    ('1 plus or minus in the working', S('complex equation') + ";'Z\xb2+2'Z+5=0;$____", ['\xe5\xbe\u221a'], []),
    ('2 no base is base 10', S('number bases') + ';45;;2;$', ['101101'], []),
    ('2 255 to 16', S('number bases') + ';255;_16;$', ['FF'], []),
    ('3 200', CS + '11200;___;', ['1100 1000', 'C8', 'does not fit'], ['200 does not fit']),
    ('3 150', CS + '11150;___;', ['1001 0110'], ['150 does not fit']),
    ('3 100: nothing beside it', CS + '11100;___;', ['0110 0100'], ['does not fit']),
    ('3 -56 as before', CS + '11-56;___;', ['1100 1000'], []),
    ('3 300 is no 8 bits', CS + '11300;___;', ['300 does not fit in 8 bits'], []),
    ('4 1011+110', CS + '121011;_110;___;', ['A + B = 10001'], ['A + B = 0001']),
    ('4 1101+1011', CS + '121101;_1011;___;', ['A + B = 11000'], ['A + B = 1000 ']),
    ('4 with Bits, the overflow', CS + '121011;_110;_4;_;', ['0001', 'verflow'], ['A + B = 10001']),
    ('5 Physics: the Clipboard', OHM + '12;4;$' + COPY, ['Clipboard', '3'], []),
    ('5 Physics: in Calculate', OHM + '12;4;$' + PASTE, ['3'], ['12']),
    ('5 Computer Science', CS + '121011;_110;___;' + PASTE, ['10001'], []),
    ('5 Further: Euclid', S('euclid') + ';252;198;$' + COPY, ['Clipboard', 'HCF=18', 'LCM=2772'], []),
    ('5 Further: in Calculate', S('euclid') + ';252;198;$' + PASTE, ['18'], ['252']),
    ('5 the base is no answer', S('number bases') + ';255;_16;$' + PASTE, ['255'], ['10']),
    ('6 Physics: DEL', OHM + '12;{UP}{DEL}' + UNDO, ['12'], []),
    ('6 Physics: 99 over it', OHM + '12;{UP}99;' + UNDO, ['12'], ['99']),
    ('6 Physics: and again', OHM + '12;{UP}99;' + UNDO + REDO, ['99'], []),
    ('6 Computer Science: DEL', CS + '11200;{UP}{DEL}' + UNDO, ['200'], []),
    ('6 Computer Science: 99', CS + '11200;{UP}99;' + UNDO, ['200'], ['99']),
    ('6 Further: DEL', S('number bases') + ';45;{UP}{DEL}' + UNDO, ['45'], []),
    ('6 Further: 99', S('number bases') + ';45;{UP}99;' + UNDO, ['45'], ['99']),
    ('6 Discrete: Clear All', DISC + '31;{XTT};3;;;{FRAC};5;;;{TOOLS}1{OK}' + UNDO, ['of 3,4'], []),
    ('8 A,B while letters are locked', ACT + '{BACK}__;', ['Minimum completion time: 7'], ['no such activity', 'comes after G']),
    ('9 the mantissa with its point', CS + '13_0.1101000;0010;;', ['3.25'], ['2 to 24']),
    ('9 a point somewhere else', CS + '13_01.101000;0010;;', ['after the first digit'], ['3.25']),
    ('10 Physics: A', PH + '{XTT}', ['Magnetic Fields'], []),
    ('10 Biology: A', BIO + '7{XTT}', ['Generations'], []),
    ('11 it asks', OHM + '12;4;{TOOLS}1', ['Clear All?', 'OK', 'Cancel'], []),
    ('11 Cancel', OHM + '12;4;{TOOLS}12', ['12', '4'], ['Clear All?']),
    ('11 Computer Science asks', CS + '11200;{TOOLS}1', ['Clear All?'], []),
    ('11 OK', CS + '11200;{TOOLS}1{OK}', ['Number'], ['200']),
    ('11 Discrete asks', DISC + '31;{XTT};3;;;{TOOLS}1', ['Clear All?'], []),
    ('12 a long address', MF + '___{OK}', ['https://www', 'worked-examples.html', 'more.'], ['~/mechanics/elastic-strings-and-springs'], 'a'),
    ('13 more files than rows', MF + '{UP}', ['more files than this list shows'], [], 'm'),
    ('13 a search says so', MF + '"zz"{EXE}', ['No file has this', 'more files than this list shows'], [], 'm'),
    ('13 20 files: nothing', MF + '{UP}', ['n019'], ['more files'], 'few'),
    ('14 Windows text', MF + '__{OK}', ['Caf\xe6', '5', '90'], ['?'], 'a'),
    ('15 back where it was', MF + '____{OK}{RIGHT}{RIGHT}{BACK}{OK}', ['Line20'], ['~Line2 |'], 'a'),
    ('15 another one at its top', MF + '____{OK}{RIGHT}{BACK}{UP}{OK}', ['See'], [], 'a'),
    ('16 an empty note', MF + '{OK}', ['This note is empty'], [], 'a'),
    ('18 Further Maths', S('further') + '{OK}', ['Further Maths', 'Complex Numbers', 'Matrices', '3D Vectors'], ['Large Data Set']),
    ('19 Delete names it', MF + '__{TOOLS}2', ['[Cafe]', 'Delete?'], [], 'a'),
    ('19 DEL asks too', MF + '__{DEL}', ['[Cafe]', 'Delete?'], [], 'a'),
    ('19 a long name', MF, ['A very long file name about the whole o\xe5\x94'], [], 'a'),
    ('20 PDFs', MF + '{TOOLS}3', ['Convert PDFs on a PC with Casio Unlocked'], [], 'a'),
    ('25 one row', DISC + '51;1;{BACK}', ['1 row, 3 columns'], ['1 rows']),
    ('26 Maclaurin', S('further maclaurin') + "{OK}{SIN}'X;_4;$", ['General term'], ['(a)', '(b)', '(c)']),
]
# 17. what the search lists first, with these subjects: the row, and the row it must be before
SEARCH = [('resistor', 'Resistors Together', 'deforce()'), ('binary', 'Binary, Denary, Hex', 'Base-N'), ('photon', 'Photons', 'My files'), ('telescope', 'Telescope', 'Further: Sum'),
          ('rate', 'Rate  Biology', 'derates()')]      # (#195: Rate is a form's whole name)
# ... and what maths has for a word stays first
STAYS = [('quotient', 'diff()'), ('gradient', 'Lines and Points'), ('mean', 'Mean, SD, quartiles'), ('force', 'Forces on a Slope'), ('acceleration', 'Constant Acceleration')]
ED = {'SIM_BOARD': '1', 'SIM_SUBJ': None}
TITLES = [('Travelling Salesperson', S('travelling') + '{OK}'), ('Objective, constraints', S('simplex') + '{OK}_;'), ('Other Boards: Decision', DISC + '7')]

class Pic:
    def __init__(self, ppm):
        h = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', ppm)
        self.w, self.h, self.b = int(h[1]), int(h[2]), ppm[h.end():]
    def at(self, x, y): return tuple(self.b[3 * (y * self.w + x):][:3])

def by_hand():
    check('bases', bin(45) == '0b101101' and '%X' % 255 == 'FF' and bin(200) == '0b11001000' and '%X' % 200 == 'C8' and bin(150) == '0b10010110' and -56 & 255 == 200)
    check('sums', bin(0b1011 + 0b110) == '0b10001' and bin(0b1101 + 0b1011) == '0b11000' and (0b1011 + 0b110) & 15 == 1)
    check('0.1101 x 2^2', int('1101', 2) / 16 * 2 ** 2 == 3.25)
    check('12 V, 4 A: 3 ohms', 12 / 4 == 3)
    from math import gcd
    check('252 and 198', gcd(252, 198) == 18 and 252 * 198 // 18 == 2772)
    check('A 3 and B 5, then C 2', max(3, 5) + 2 == 7)

if __name__ == '__main__':
    files()
    jobs = [j for j in JOBS if not C.ONLY or any(j[0].startswith(o) for o in C.ONLY)]
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 3)) as ex:
        got = list(ex.map(lambda j: play(j[1], store=j[4] if len(j) > 4 else None), jobs))
        sg, st, ti, more = [], [], [], []
        if not C.ONLY:
            sg = list(ex.map(lambda s: play(S(s[0]) + '|' * 0), SEARCH))
            st = list(ex.map(lambda s: play(S(s[0])), STAYS))
            ti = list(ex.map(lambda t: play(t[1]), TITLES))
            more = list(ex.map(lambda k: play(*k), [(S('unit circle') + '{OK}120;',), ('{SQRT}4{OK}' + '_' * 5, ED), ('{SQRT}4{OK}' + '_' * 17, ED), (CS + '71_255.255.255.0;',)]))
    for i, ((name, k, yes, no, *_), (rc, text, ppm)) in enumerate(zip(jobs, got)):
        f = flat(text)
        bad = [y for y in yes if flat(y) not in f] + ['not: ' + n for n in no if (n[1:] in text if n[0] == '~' else flat(n) in f)]
        check(name, rc == 0 and not bad, '%s in %s' % (bad, text[:900]) if bad else '')
        if C.PNG: open('%s/%02d-%s.ppm' % (C.PNG, i, re.sub(r'\W+', '-', name)), 'wb').write(ppm)
    if not C.ONLY:
        by_hand()
        for (w, row, under), (rc, text, _) in zip(SEARCH, sg):
            t = [x.strip() for x in text.split(' | ')][1:]
            first = next((i for i, x in enumerate(t) if x.startswith(row)), 99)
            check('17 ' + w, first == 0 and not any(x.startswith(under) for x in t[:first]), t[:6])
        for (w, row), (rc, text, _) in zip(STAYS, st):
            t = [x.strip() for x in text.split(' | ')][1:]
            check('17 %s: as it was' % w, bool(t) and t[0].startswith(row), t[:6])
        for (w, _), (rc, text, ppm) in zip(TITLES, ti):
            p = Pic(ppm)
            blue = [x for x in range(p.w) for y in range(24, 48) if p.at(x, y)[2] > 200 and p.at(x, y)[0] < 60]
            check('21 ' + w, w in text and bool(blue) and max(blue) < 380, (text[:200], max(blue or [0])))
        p = Pic(more[0][2])
        # the lit letter: the black box in the quadrant is whole, nothing red in it
        x0, y0 = 72 - 32 - 3, 104 - 40 - 1
        ox, oy = (p.w - 384) // 2, 0
        red = sum(p.at(x, y)[0] > 200 and p.at(x, y)[1] < 80 for x in range(x0 + 1, x0 + 13) for y in range(y0 + 1, y0 + 17))
        check('24 no line through S at 120', red == 0, red)
        # (V210SHEETS: a formula is no row of a list any more, only the link under it is lit: one black bar, as high as one line)
        p = Pic(more[1][2])
        bars, run = [], 0
        for y in range(24, p.h + 1):
            if y < p.h and p.at(p.w // 2 + 60, y) == p.at(12, y) == (0, 0, 0): run += 1
            elif run: bars.append(run); run = 0
        check('23 the lit link is one bar', len(bars) == 1 and 16 < bars[0] < 32, bars)
        check('23 e to the x ln(a)', 'xln(a)' in flat(more[2][1]), more[2][1][:300])
        p = Pic(more[3][2])
        ink = max(x for x in range(p.w - 12) for y in range(94, 116) if p.at(x, y) == (0, 0, 0))
        check('22 the whole mask', 'Mask/Bits' in more[3][1] and 350 < ink < 376, (more[3][1], ink))
        # + off: Casio's own
        for name, k in [('CATALOG on HOME is nothing', '{SHIFT CATALOG}'), ('Database has no My files', '{SQRT}')]:
            rc, text, _ = play(k, vanilla=True)
            check('+ off: ' + name, rc == 0 and 'My files' not in text and 'Search' not in text, text[:300])
    shutil.rmtree(STORE)
    print('passed %d of %d' % (C.good, C.total))
    sys.exit(C.good != C.total)
