#!/usr/bin/env python3
"""V210PRACT: AQA's required practicals, 12 pages each in Chemistry, Physics and Biology (cgos/notes/*/RP*.md).
    tests/v210practicaltest.py [-v]
1. pages     every one of the 36 is there with its number, its group and the words it is found by; it says how to be safe; its links lead somewhere
2. list      the twelve of a subject stand together, in the order of their numbers
3. search    from HOME: its number (RP7, RP 7, required practical 7) and what it is about find the page before the other practicals, "practical" and "required practical" only practicals
4. science   what was wrong once (docs/reports/REPORT-v210pract.md) stays right
5. lines     a line of a note begins with no space and no comma after a bold word, in all three sizes of letters
Prints 'passed N of M'."""
import scratch
import os
for k in [k for k in os.environ if k.startswith('SIM_') and k != 'SIM_JOBS']: del os.environ[k]          # (run.sh's: Casio's letters, the + off)
import contextlib, glob, io, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import notes
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:900]))
pool = ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '8')))
SUBJECTS = ('chemistry', 'physics', 'biology')
#    what each is about, as somebody types it: the page has to be the first that is found
WORDS = {'chemistry': ['standard solution', 'polystyrene cup', 'disappearing cross', 'limewater', 'cyclohexene', 'tollens', 'iodine clock', 'salt bridge', 'ph meter', 'recrystallisation', 'aqueous metal ions', 'ninhydrin'],
         'physics': ['vibration generator', 'double slit experiment', 'electromagnet trapdoor', 'reference wire', 'resistivity experiment', 'lost volts', 'fiducial marker', 'charles law experiment', 'data logger capacitor', 'top pan balance', 'search coil', 'inverse square law experiment'],
         'biology': ['amylase starch iodine', 'root tip squash', 'potato cylinders', 'beetroot', 'dissection', 'aseptic', 'leaf pigments', 'dcpip', 'methylene blue', 'woodlice', 'mock urine', 'quadrat']}

#--- 1. The pages
page = {}
for s in SUBJECTS:
    for n in range(1, 13):
        f = glob.glob('%s/%s/RP%d-*.md' % (notes.NOTES, s, n))
        t = open(f[0], encoding='utf-8').read() if len(f) == 1 else ''
        page[s, n] = t
        head = t.split('\n# ')[0]
        check('1. %s RP%d' % (s, n), re.search(r'^ref: RP%d$' % n, head, re.M) and re.search('^group: Required practicals$', head, re.M) and re.search(r'^find: required practical %d, RP%d, practicals, \w' % (n, n), head, re.M), (f, head))
goggles = [k for k, t in page.items() if not re.search('^## .*(Safety|safety|Ethics)', t, re.M)]
check('1. every page has its safety', not goggles, goggles)
refs = {s: {r for f in glob.glob('%s/%s/*.md' % (notes.NOTES, s)) for r in notes.Note(f).ref.values()} for s in SUBJECTS}
dead = [(k, l) for k, t in page.items() for l in re.findall(r'\]\(note:([^)#/]+)', t) if l not in refs[k[0]]]
check('1. no link to a note that is not there', not dead, dead)
# (V210NOTESLAND: from the topic it is about to the practical, and from there to a topic)
links = {s: {r for f in glob.glob('%s/%s/*.md' % (notes.NOTES, s)) if not os.path.basename(f).startswith('RP') for r in re.findall(r'\]\(note:(RP\d+)', open(f, encoding='utf-8').read())} for s in SUBJECTS}
lost = [(s, n) for s, n in page if 'RP%d' % n not in links[s]]
check('1. every practical is linked from a topic', not lost, lost)
alone = [k for k, t in page.items() if not re.search(r'\]\(note:\d', t)]
check('1. every practical links to its topic', not alone, alone)

#--- 2, 3. The calculator's files, the list, the search
LET = dict(zip('abcdefghijklmnopqrstuvwxyz ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0 DOT'.split()))
def T(w):                                   # letters are what the search types; ALPHA for a number and back
    return ' '.join('ALPHA %s ALPHA' % ' '.join(p) if p.isdigit() else ' '.join(LET[c] for c in p) for p in re.findall(r'\d+|\D+', w))
out = tempfile.mkdtemp()
with contextlib.redirect_stdout(io.StringIO()): notes.build(out, [notes.NOTES], False)
class Run:
    def __init__(self, app, keys, subject):
        r = subprocess.run([notes.SIM] + keys.split(), env=dict(os.environ, SIM_APP=app, SIM_FULL='1', SIM_TEXTLOG='1', SIM_ROWLOG='1', SIM_NOTES=out, SIM_SUBJ='maths=aqa,' + subject), capture_output=True, timeout=120)
        log = r.stderr.decode('latin-1')
        last = log[max(log.rfind('\nKEY '), 0):]
        self.down = [t for _, _, t in sorted((int(y), int(x), t) for x, y, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', last, re.M))]
        found = log[log.rfind('\nFOUND ') + 1:] if '\nFOUND ' in log else ''
        self.names = [x.split('|')[1] for x in re.findall(r'^TOPICNOTE (.*)$', found, re.M)]
def many(l): return list(pool.map(lambda a: Run(*a), l))
title = {k: re.search('^# (.*)$', t, re.M)[1] if t else '' for k, t in page.items()}
want = lambda s, n: 'RP%d %s' % (n, title[s, n])
for s in SUBJECTS:
    ways = ['OK'] + ['OK' + ' UP' * k + ' OK' for k in range(1, 30)]   # (one of its last groups; a subject with one group shows that at once)
    ends = next((w for w, r in zip(ways, many([(s, w, s) for w in ways])) if 'RP1' in r.down and 'RP2' in r.down), 'OK')
    r = many([(s, ends, s), (s, ends + ' UP', s), (s, ends + ' UP OK', s)])
    seen = [t for t in r[0].down + r[1].down if t in [title[s, n] for n in range(1, 13)]]
    order = [title[s, n] for n in range(1, 13)]
    check('2. %s: they begin with RP1, in order' % s, r[0].down.index(order[0]) < r[0].down.index(order[1]) < r[0].down.index(order[2]) if set(order[:3]) <= set(r[0].down) else False, r[0].down)
    check('2. %s: all twelve, in order' % s, list(dict.fromkeys(seen)) == [t for t in order if t in seen] and order[-1] in r[1].down and len(set(seen)) >= 10, (seen, r[1].down))
    check('2. %s: the last is RP12' % s, any(t.startswith('RP12') for t in r[2].down), r[2].down[:4])
    asked = [('practical', None), ('required practical', None), ('practicals', None)] + [(q % n, n) for n in range(1, 13) for q in ('rp%d', 'required practical %d')] + [('rp 7', 7), ('practical 7', 7)] + [(w, n + 1) for n, w in enumerate(WORDS[s])]
    for (q, n), r in zip(asked, many([('os', 'CATALOG ' + T(q), s) for q, _ in asked])):
        mine = [x for x in r.names if re.match(r'RP\d+ ', x)]          # (a topic with more about it may stand before it; a number is the page's alone)
        if n: check('3. %s: %s' % (s, q), (r.names if q[-1].isdigit() else mine)[:1] == [want(s, n)], r.names)
        else: check('3. %s: %s' % (s, q), len(mine) >= 3 and len(r.names) - len(mine) <= 1, r.names)

#--- 4. The science
def has(s, n, *what): return all(re.search(w, page[s, n], re.S) for w in what)
def hasnt(s, n, *what): return not any(re.search(w, page[s, n], re.S) for w in what)
for name, ok in (('strings: l ends at the bridge', has('physics', 1, 'generator to the \\*\\*bridge') and hasnt('physics', 1, 'from the bridge to the pulley')),
        ('Young modulus: the reference wire hangs beside the test wire', has('physics', 4, '## Two hanging wires.*reference wire')),
        ("Charles's law: the water cools", has('physics', 8, 'water \\*\\*cools') and hasnt('physics', 8, 'Heat slowly')),
        ('capacitor: both equations', has('physics', 9, 'V_0\\*?e\\^', '1-e\\^')), ('fringes: 10 have 9 spacings', has('physics', 2, '10 bright fringes have 9')),
        ('enthalpy: the mass of the water or solution', has('chemistry', 2, 'water or solution')), ('rate and temperature: the activation energy', has('chemistry', 3, 'E_a')),
        ('ions: no sulfuric acid before barium chloride', has('chemistry', 4, 'H₂SO₄ before barium chloride')), ('cell: 1.10 V', has('chemistry', 8, '0\\.34-\\(-0\\.76\\)', '1\\.10')),
        ('root tip: the last 1 to 2 mm', has('biology', 2, '1 to 2 mm') and hasnt('biology', 2, '5 mm')), ('methylene blue: oxygen turns it blue again', has('biology', 9, 'oxygen turns the dye blue') and hasnt('biology', 9, '## With oxygen')),
        ('DCPIP: blue to colourless', has('biology', 8, 'blue to colourless')), ('plates: 25 °C', has('biology', 6, '25 °C'))):
    check('4. ' + name, ok)

#--- 5. The lines: every place where a line can end, by a word that grows
def starts(body, size):
    f = os.path.join(tempfile.mkdtemp(), 't.txt')
    open(f, 'w', encoding='utf-8').write(body)
    log = notes.sim(f, 't', '0', {'SIM_TEXTLOG': '1', 'SIM_TEXTSIZE': size}).stderr.decode('latin-1')
    rows = {}
    for x, y, t in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', log, re.M):
        if int(y) >= 10 and t.strip(): rows.setdefault(int(y), []).append((int(x), t))
    return [min(r) for _, r in sorted(rows.items())]
for size, name in enumerate(('small', 'normal', 'large')):
    bodies = ['i' * k + ' some words that fill a line of it **with bold**%s and go on behind it for a while' % c for k in range(1, 60, 2) for c in ('', ',')]
    got = list(pool.map(lambda b: starts(b, str(size)), bodies))
    bad = [(b, g) for b, g in zip(bodies, got) if len(g) < 2 or len({x for x, _ in g}) > 1 or any(t[0] in ' ,' for _, t in g)]
    check('5. %s letters: no line begins with a space or a comma' % name, not bad, bad[:2])
print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
