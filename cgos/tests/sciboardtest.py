#!/usr/bin/env python3
"""The science forms by exam board (src/sci.h, HOW TO ADD A BOARD): each kind of line that a board can have, on forms that exist only in the
simulator (sim/scitrial.h, SIM_SCITRIAL=1: in Chemistry's place), so what a course has to see is known here and stays the same whatever the real
subjects have. Lists, titles, search words, notes, rows, units, starting values, constants, Ar, figures, equations, lines of working, tables, pages,
both searches, and a board changed in My Subjects while CG100+ runs. The real forms at their boards: scitest.py. Prints 'passed N of M'."""
import os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scratch, sciplay
from sciplay import HOME, LET, load, path, plain, play, sim
sciplay.EXTRA = {'SIM_SCITRIAL': '1'}
VERB = '-v' in sys.argv
CHEM, BOARDS = HOME['Chemistry'], ('AQA', 'Edexcel', 'OCR')
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
def same(name, got, want): check(name, got == want, '-> %r, not %r' % (got, want))
def last(keys, board='AQA', **env):
    p, log = sim(keys, board, **env)
    return ['exit %d' % p.returncode] if p.returncode else [plain(t) for t in re.findall(r'TEXT \d+ \d+ (.*)', log[log.rfind('\nKEY '):])]
def word(w): return ['CATALOG'] + ['DOT' if c == ' ' else LET[c] for c in w.upper()]

# the lists, as the forms' own rows say and as they are drawn: (topic, its forms)
LISTS = {'AQA': [('First T.', ['Trial W', 'Only AQA', 'Trial Gas']), ("AQA's Topic", ['AQA Alone']), ('Last Topic', ['Trial Table', 'Trial Grid', 'Trial Units', 'Trial Set', 'Trial All'])],
         'Edexcel': [('First T.', ['Trial W', 'Trial Gas', 'Not at AQA']), ('Last Topic', ['Trial Table', 'Trial Grid', 'Trial Units', 'Trial Set', 'Trial All'])],
         'OCR': [("OCR's T.", ['OCR W', 'Trial Gas', 'Not at AQA']), ('Last Topic', ['Trial Table', 'Trial Grid', 'Trial Units', 'Trial Set', 'Trial All'])]}
at = {b: {n: f for (s, n), f in load(b).items() if s == 'Chemistry'} for b in BOARDS}
for b in BOARDS:
    same(b + ': its topics', [l or n for n, l in sciplay.SHEET[b]['Chemistry']['topics']], [t for t, _ in LISTS[b]])
    same(b + ': no line without a field', sciplay.SHEET[b]['Chemistry']['bad'], [])
    for g, (t, names) in enumerate(LISTS[b]):
        mine = [(n, f['list'] or n) for n, f in at[b].items() if f['g'] == g]
        same('%s: the forms of %s' % (b, t), [l for _, l in mine], names)
        rows = last(CHEM + ['DOWN'] * g + ['OK'], b)              # (the short name is for a name that is too long)
        same('%s: %s drawn' % (b, t), rows[2:], [n if len(n) < 18 else l for n, l in mine])
same("a form's number is the same at every board", len({f['id'] for b in BOARDS for n, f in at[b].items() if n in ('Trial Weight', 'Weight of a Body, OCR')}), 1)
check('... and no two have one', all(len({f['id'] for f in at[b].values()}) == len(at[b]) for b in BOARDS))
W = {'AQA': 'Trial Weight', 'Edexcel': 'Trial Weight', 'OCR': 'Weight of a Body, OCR'}
KEYS = {'AQA': 'zebra mass', 'Edexcel': 'zebra mass walrus', 'OCR': 'zebra mass yellow walrus'}
NOTE = {'AQA': "Everybody's giraffe.|Second.", 'Edexcel': "Everybody's giraffe.|Second.", 'OCR': "OCR's hippo."}
ROWS = {'AQA': ['Mass', 'g', 'Weight', 'Kind', 'Extra'], 'Edexcel': ['Mass m', 'g', 'Weight', 'How many bodies', 'Total weight', 'Kind', 'Extra'],
        'OCR': ['Mass of the body', 'Field strength', 'Weight', 'Kind', 'Extra']}
UNITS = {'AQA': (['g', 'u', 'lb'], 0), 'Edexcel': (['g', 'u', 'MeV', 'lb'], 2), 'OCR': (['g', 'u', 'pound'], 0)}
for b in BOARDS:
    f, u = at[b][W[b]], at[b]['Trial Units']['f']
    same(b + ': search words', f['keys'], KEYS[b])
    same(b + ': note', f['note'], NOTE[b])
    same(b + ': rows', [x['name'] for x in f['f'] if not x['flags'] & sciplay.HIDE], ROWS[b])
    same(b + ': title', last(path(f), b)[0], W[b])
    drawn = last(path(f), b)
    check(b + ': its rows drawn', all(r in drawn for r in ROWS[b][:4]), '-> %s' % drawn)
    same(b + ': options and the one it starts on', [(x['opts'], x['d']) for x in f['f'] if x['opts']], [(['small', 'large'] if b == 'OCR' else ['light', 'heavy'], b != 'AQA')])
    same(b + ': the unit it starts on', f['f'][0]['units'][f['f'][0]['unit']], 'g' if b == 'OCR' else 'kg')
    same(b + ': a constant in a row', f['f'][1]['d'], 9.81 if b == 'OCR' else 10)
    same(b + ': a flag turned over', bool(f['f'][-1]['flags'] & 512), b == 'Edexcel')
    same(b + ': units', (u[0]['units'], u[0]['unit']), UNITS[b])
    same(b + ": a table's rows", at[b]['Trial Grid']['grid']['rows'], {'AQA': 3, 'Edexcel': 5, 'OCR': 26}[b])
    check(b + ": a table's head", (("OCR's y") in last(path(at[b]['Trial Grid']), b)) == (b == 'OCR'))
    page = last(path(at[b]['Trial Table']), b)
    same(b + ': a page', page[1:], {'AQA': ['Bonds', 'C-H', '2900', 'O-H', '3300'], 'Edexcel': ['Bonds', 'C-H', '2900', 'C=O', '1700'], 'OCR': ["OCR's bonds", 'C-H', '2900', 'C=O', '1710']}[b])

# answers and working. By hand: 2 mol at 24 or 24.5 dm3; 2 kg x 10, 0.002 kg x 9.81; 2 u of 100 or 200 g and 3 g
PLAY = [
    ('AQA', 'Trial Gas', 'Amount=2', {'Volume': '48 dm3', 'g': '10.0', 'Ar of chlorine': '35.5'}, ["AQA's check", "Words: nobody, , AQA's hen", "Everybody's line", 'V=nxmolar']),
    ('Edexcel', 'Trial Gas', 'Amount=2', {'Volume': '49.00 dm3', 'g': '10.0', "Edexcel's chlorine": '36.0'}, ["Words: nobody, Edexcel's dog, a duck", 'The line of two', 'V=nxmolar']),
    ('OCR', 'Trial Gas', 'Amount=2.0', {'Volume': '48 dm3', "OCR's g": '9.81', 'Ar of chlorine': '36.0', 'Ar of copper': '64.0'}, ["Words: OCR's cat, , a cow", "OCR's line: 2.00", 'The line of two', 'The other method', 'V=molar volumexn']),
    ('AQA', 'Trial Weight', 'Mass=2', {'Weight': '20'}, ['g used: 10']),
    ('Edexcel', 'Trial Weight', 'Mass m=2; How many=3', {'Weight': '20', 'Total weight': '60'}, ["Edexcel's g: 10"]),
    ('OCR', 'Weight of a Body, OCR', 'Mass of the body=2.00', {'Weight': '0.0196'}, ['M=2', 'W=Mxg']),
    ('AQA', 'Trial Units', 'A mass=2 u; Another=3 g', {'Both': '203 g'}, []), ('Edexcel', 'Trial Units', 'A mass=2 u; Another=3 g', {'Both': '403 g'}, []),
    ('Edexcel', 'Trial Units', 'A mass=2 MeV; Another=30 g', {'Both': '630 g'}, []), ('OCR', 'Trial Units', 'A mass=2 pound; Another=30 g', {'Both': '930 g'}, []),
    ('AQA', 'Trial Gas', 'Amount=2000', {}, 'Too much'), ('Edexcel', 'Trial Gas', 'Amount=2000', {}, "Too much Edexcel's reason"), ('OCR', 'Trial Gas', 'Amount=2000', {}, 'Too much for OCR')]
def value(s): return float(s.split()[0])
for b, n, v, want, work in PLAY:
    got, lines, err, _ = play(n, [tuple(x.split('=', 1)) for x in v.split('; ')], subject='Chemistry', board=b)
    if isinstance(work, str): same('%s: %s, %s refused' % (b, n, v), (got, err), ({}, work)); continue
    # (Trial Units rounds as the data: the value is read from the working then)
    if n == 'Trial Units': check('%s: %s, %s' % (b, n, v), any(str(int(value(want['Both']))) in l for l in lines), '-> %s %s' % (got, lines)); continue
    same('%s: %s, %s' % (b, n, v), got, want)
    check('%s: %s, its working' % (b, n), all(any(w in l for l in lines) for w in work), '-> %s' % lines)
    others = {w for q, m, _, _, k in PLAY if m == n and q != b and isinstance(k, list) for w in k} - set(work)
    check('%s: %s, no other board\'s' % (b, n), not any(w in l for l in lines for w in others), '-> %s' % lines)
same("figures: a whole number is 3 of them where the sheet's line says so", [play('Trial Gas', [('Volume', '13')], subject='Chemistry', board=b)[0].get('Amount') for b in ('AQA', 'OCR')], ['0.54 mol', '0.542 mol'])
got, lines, _, _ = play('Trial Set', [('Its power', '3'), ('How many', '2.00')], subject='Chemistry')
check('sci_set on a row with a value of its own: the working writes the new one', got == {'Product': '2000'} and any('=2.00x1000' in l for l in lines) and not any('used' in l for l in lines), '-> %s %s' % (got, lines))
got, lines, _, _ = play('Trial Set', [('Constant', '5'), ('How many', '2.00')], subject='Chemistry')
check('... and without it the typed one', float(got.get('Product', 0)) == 10 and any('=2.00x5' in l for l in lines) and 'w used: 5' in lines, '-> %s %s' % (got, lines))
edx = lambda *v: play('Trial Set', v, subject='Chemistry', board='Edexcel')
row = last(path(at['Edexcel']['Trial Set']), 'Edexcel')
check("a constant that isn't on the board's sheet: its row starts empty", not any('nan' in t.lower() or re.fullmatch('2(\\.0*)?', t) for t in row), '-> %s' % row)
check('... nothing is worked out without it', not edx(('How many', '2.00'))[0] and edx(('How many', '2.00'))[2], '-> %s' % (edx(('How many', '2.00')),))
check('... and it is with it', float(edx(('Constant', '5'), ('How many', '2.00'))[0].get('Product', 0)) == 10, '-> %s' % (edx(('Constant', '5'), ('How many', '2.00')),))
ten = [[str(i), '1'] for i in range(1, 11)]
same('a table of 10 rows where it has 26', play('Trial Grid', (), ten, subject='Chemistry', board='OCR')[0], {'Lines': '10', 'Sum of x': '55'})
same('... and of 5 where it has 5', play('Trial Grid', (), ten[:5], subject='Chemistry', board='Edexcel')[0], {'Rows': '5', 'Sum of x': '15'})

# the searches, HOME's and the subject's own: what the board has, by its names, words, notes and pages, and nothing else
FIND = [('zebra quokka', {'AQA': 'Only AQA'}), ('zebra octopus', {'Edexcel': 'Not at AQA', 'OCR': 'Not at AQA'}), ('yellow', {'OCR': 'Weight of a Body, OCR'}), ('walrus', {'Edexcel': 'Trial Weight', 'OCR': 'Weight of a Body, OCR'}),
        ('giraffe', {'AQA': 'Trial Weight', 'Edexcel': 'Trial Weight'}), ('hippo', {'OCR': 'Weight of a Body, OCR'}), ('lemur', {'AQA': 'Only AQA'}), ('trial gas', {b: 'Trial Gas' for b in BOARDS}), ('aqa alone', {'AQA': 'AQA Alone'})]
NAMES = {n for b in BOARDS for n in at[b]}
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '4'))) as ex:
    jobs = [(w, want, b, s) for w, want in FIND for b in BOARDS for s in ([], CHEM)]
    for (w, want, b, s), rows in zip(jobs, ex.map(lambda j: last(j[3] + word(j[0]), j[2]), jobs)):
        hit = [n for n in NAMES if any(r == n or r.startswith(n + '  ') for r in rows)]
        check('%s: %s %r' % (b, 'its own search' if s else 'search', w), want[b] in hit if b in want else not set(hit) & set(want.values()), '-> %s' % rows)
        other = [n for n in hit if n not in at[b]]
        check('%s: %r finds no other board\'s form' % (b, w), not other, '-> %s' % other)

    # the board is changed in My Subjects: n rows down in the list of boards (AQA, Edexcel, OCR) from the one it has
    def to(n): return ['HOME'] + word('subjects') + ['OK'] + ['DOWN'] * 3 + ['OK'] + ['DOWN' if n > 0 else 'UP'] * abs(n) + ['OK', 'HOME']
    NEW = dict(SIM_NEWBOARDS='1', SIM_SUBJ='maths,further=all,biology,chemistry=aqa,physics,computing')
    back = ['UP'] * 9 + ['PGUP'] * 3
    gas = path(at['AQA']['Trial Gas'])
    a = last(gas + ['7', 'EXE', 'HOME', 'OK'], **NEW)
    check('typed, HOME and back: still there', '7' in a and '24' in a, '-> %s' % a)
    edx, ocr = (last(gas + ['7', 'EXE'] + to(n) + ['OK'], **NEW) for n in (1, 2))
    check('another board: the subject starts at its topics', 'Last Topic' in edx and "AQA's Topic" not in edx and "OCR's Topic" in ocr, '-> %s / %s' % (edx, ocr))
    b = last(gas + ['7', 'EXE'] + to(1) + ['OK', 'OK', 'DOWN', 'OK'], **NEW)
    check('... its form starts afresh, with its own values', b[0] == 'Trial Gas' and '7' not in b and '24.5' in b, '-> %s' % b)
    b = last(gas + ['7', 'EXE'] + to(1) + ['OK', 'OK', 'DOWN', 'OK'] + to(-1) + ['OK', 'OK', 'DOWN', 'DOWN', 'OK'], **NEW)
    check('... and back at AQA', b[0] == 'Trial Gas' and '7' not in b and '24' in b, '-> %s' % b)
    # a table of 5 rows typed at one board has 26 at the next: its memory is new
    grid = ['OK', 'DOWN', 'OK', 'DOWN', 'OK']
    k = play('Trial Grid', (), ten[:5], subject='Chemistry', start=path(at['AQA']['Trial Grid']) + to(1) + grid, board='Edexcel', **NEW)
    same('a table filled in at a board with 5 rows', k[0], {'Rows': '5', 'Sum of x': '15'})
    k = play('Trial Grid', (), ten, subject='Chemistry', start=k[3] + to(1) + grid, board='OCR', **NEW)
    same('... then with 10 rows where it has 26', (k[0], k[2]), ({'Lines': '10', 'Sum of x': '55'}, ''))
    for w, n, there in (('zebra octopus', 'Not at AQA', 1), ('zebra quokka', 'Only AQA', 0)):
        a, b = last(word(w), **NEW), last(word(w) + ['HOME'] + to(2) + word(w), **NEW)
        hit = [any(r.startswith(n) for r in x) for x in (a, b)]
        same('%r searched before and after the change' % w, hit, [not there, bool(there)])
    for s, n in ((CHEM, 'its topics'), (CHEM + ['OK'], 'a list'), (gas + ['7', 'EXE', 'NEXTTAB'], 'a result')):
        k = s + word('subjects') + ['OK', 'OK']                                                    # Search everywhere, My Subjects
        a = last(k, **NEW)
        if 'My Subjects' not in a[:1]: k = s + word('subjects') + ['OK']; a = last(k, **NEW)
        k += ['DOWN'] * 3 + ['OK', 'DOWN', 'DOWN', 'OK']
        b, c = last(k, **NEW), last(k + ['BACK'] * 8 + ['HOME', 'OK'], **NEW)
        check('My Subjects from %s: changed there' % n, a[:1] == ['My Subjects'] and 'OCR' in b, '-> %s / %s' % (a, b))
        check('... BACK, and the subject is the new board\'s', "OCR's Topic" in c, '-> %s' % c)
        d = {len(x) and x[0] for x in ex.map(lambda i: last(k + ['BACK'] * i, **NEW), range(1, 8))}
        check('... nothing of the old one on the way', not d & {'Trial Gas', 'First T.'} and not any(str(x).startswith('exit') for x in d), '-> %s' % d)

# TOOLS after BACK from another form that the search opened: it is the first form's again (Photons is in Practise, Moments isn't)
own = path(load()[('Physics', 'Photons')])
a, b = last(own + ['TOOLS']), last(own + ['TOOLS', 'UP', 'OK'] + word('moments')[1:] + ['OK'])
c = last(own + ['TOOLS', 'UP', 'OK'] + word('moments')[1:] + ['OK', 'BACK', 'BACK', 'TOOLS'])
check('TOOLS after another form', 'Practise' in a and b[0] == 'Moments' and c == a, '-> %s / %s / %s' % (a, b[:3], c))

# The real forms from here on. Practise and the notes know a form by AQA's name: where a board calls it something else its TOOLS have the same
# rows, the question has the board's name over it, and a note's link opens it. Notes made for AQA only: the other boards have none
import contextlib, io, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import notes, langpack
sciplay.EXTRA = {}
sciplay.LOADED.clear()
real = {b: {f['id']: f for f in load(b).values()} for b in BOARDS}
new = [(b, i) for b in BOARDS[1:] for i in real[b] if i in real['AQA'] and real[b][i]['name'] != real['AQA'][i]['name']]
new = [(b, i) for b, i in new if not real[b][i]['page']]
check('there are such forms', len(new) >= 5, '-> %s' % new)
KEY = {'Chemistry': 'chemistry', 'Biology': 'biology', 'Physics': 'physics'}
def noted(boards):
    """the notes' files, one topic a subject with a link to each of those forms, as tools/notes.py makes them when the subjects have these boards"""
    src, out = tempfile.mkdtemp(), tempfile.mkdtemp()
    had = dict(notes.SUBJECTS)
    for s, k in KEY.items():
        ids = sorted({i for b, i in new if real[b][i]['subject'] == s})
        if not ids: continue
        notes.SUBJECTS[k] = boards
        os.makedirs(src + '/' + k)
        names = {plain(n.decode('latin-1')): t for (kind, t), n in notes.raw_names().items() if kind == 'form'}
        with open(src + '/' + k + '/a.md', 'w', encoding='utf-8') as f:
            f.write('ref: 1.1\ngroup: One\nfind: quokka\n\n# All the Links\n\n' + ''.join('[Go %d](form:%s)\n' % (i, names[real['AQA'][i]['name']]) for i in ids))
        LINKS[s] = ids
    with contextlib.redirect_stdout(io.StringIO()): notes.build(out, [src], False)
    notes.SUBJECTS.update(had)
    return out
LINKS = {}
three, one = noted(['aqa', 'edexcel', 'ocr']), noted(['aqa'])
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '4'))) as ex:
    def at_home(s): return ['LEFT'] + HOME[s]                 # (with notes: HOME has their icon behind the subjects', and a subject the row Notes, its first)
    def tools(b, i, **e): f = real[b][i]; return last((at_home(f['subject']) + ['DOWN'] + path(f)[len(HOME[f['subject']]):] if len(e) > 1 else path(f)) + ['TOOLS'], b, **e)
    def tried(j):
        b, i = j
        f = real[b][i]
        t = [tools('AQA', i), tools(b, i), tools(b, i, SIM_NOTES=three, SIM_NOTESBOARDS='1'), tools(b, i, SIM_NOTES=one)]
        ask = last(path(f) + ['TOOLS'] + ['DOWN'] * (len(t[1]) and [r for r in t[1] if r in ('Notes', 'Clear All', 'Practise', 'Search')].index('Practise')) + ['OK'], b) if 'Practise' in t[1] else None
        link = last(at_home(f['subject']) + ['OK', 'OK'] + ['DOWN'] * LINKS[f['subject']].index(i) + ['OK'], b, SIM_NOTES=three, SIM_NOTESBOARDS='1')
        return t, ask, link
    for (b, i), (t, ask, link) in zip(new, ex.map(tried, new)):
        n, a = real[b][i]['name'], real['AQA'][i]['name']
        same('%s: %s (%s): Practise as at AQA' % (b, n, a), 'Practise' in t[1], 'Practise' in t[0])
        if ask: check('... the question has the board\'s name', any(n in r for r in ask) and not any(a in r for r in ask), '-> %s' % ask)
        check('... Topic Notes, and not from notes that this board has none of', 'Topic Notes' in t[2] and 'Topic Notes' not in t[1] + t[3], '-> %s' % t[1:])
        check('... a link to it in a note opens it', link[:1] == [n], '-> %s' % link)
    # notes made for AQA only (today's all are): another board has no row Notes and finds none of them; an empty list opened AQA's first topic
    for s in sorted(LINKS):
        for b in BOARDS[1:]:
            a, c = last(HOME[s], b), last(HOME[s], b, SIM_NOTES=one)
            check('%s, %s: AQA\'s notes are not in its list' % (b, s), a == c and a[0] == s and 'Notes' not in a, '-> %s' % c)
            a = last(HOME[s] + word('quokka'), b, SIM_NOTES=one)
            check('... nor in its search', not any('All the Links' in r or r.startswith('exit') for r in a), '-> %s' % a)
            a = [last(word('quokka') + k, b, SIM_NOTES=one) for k in ([], ['OK'])]
            check('... no search has them', not any('All the Links' in r or r.startswith(('Go ', 'exit')) for x in a for r in x), '-> %s' % a)
        a = last(word('quokka') + ['OK'], 'AQA', SIM_NOTES=one)
        check('... at AQA they are there', any('All the Links' in r for r in a), '-> %s' % a)

# Practise's questions are written for AQA's rows (src/practise_sci.inc): at another board each way of each form that it offers has to give a question, and
# the answer that the formula of v210pract_sci.py gives; a form that they don't fit says NOT_ASKED (sci.h). Atom economy is over the products there
import subprocess, v210pract_read as rd, v210pract_sci as facts
OTHER = {'Atom Economy': lambda n: 100 * n[0] * n[1] / sum(a * b for a, b in zip(n[::2], n[1::2]))}
for b in BOARDS[1:]:
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='practise', SIM_SEEDS='12', SIM_NEWBOARDS='1', SIM_SUBJ='biology=%s,chemistry=%s,physics=%s' % ((b.lower(),) * 3))
    asked, bad = set(), []
    for q in rd.read(subprocess.run([sciplay.SIM], input=b'', capture_output=True, env=e, timeout=300).stdout):
        if q.subject not in KEY or q.fail and str(q.why).startswith('-1'): continue             # (-1: not offered)
        asked.add(q.name)
        if q.fail: bad.append((q.name, q.way, q.why)); continue
        nums = [(rd.number(v), u) for _, _, v, u in q.rows if rd.number(v) is not None]
        try: want = OTHER[q.name]([n for n, _ in nums]) if q.name in OTHER else facts.right(q.subject[0], q.name, q.way, nums, [v for _, _, v, _ in q.rows if rd.number(v) is None], q.unit)
        except Exception as x: want = repr(x)
        if not isinstance(want, (int, float)) or abs(want - q.value) > (.02 if 'L' in q.kind else 1e-6) * abs(want): bad.append((q.name, q.way, q.rows, q.find, q.value, want))      # (constants of the board: 2 %)
    check('%s: Practise asks what the forms there can answer' % b, len(asked) > 100 and not bad, '%d forms -> %s' % (len(asked), sorted({x[0] for x in bad}) + bad[:2]))
print('passed %d of %d' % (passed, total))
