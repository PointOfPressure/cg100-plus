#!/usr/bin/env python3
"""V210NOTESLAND: the subjects' notes come out of the ordinary build, and whoever reads parts.json is told of each with its subject.
    tests/v210notesbuildtest.py [-v]        (needs ./build.sh cgos)
1. files     a subject with notes has its file beside CGOS.g3a, with every topic of cgos/notes/ and nothing old; one without has none
2. list      parts.json: the file with its mark, its size, its subject, ticked with it, for the boards that its tools have; what draws notes always goes
3. names     without the names of the forms (a simulator that says nothing) there is no file, not one whose links are gone
Prints 'passed N of M'."""
import contextlib, hashlib, io, json, os, re, subprocess, sys, tempfile
import scratch
HERE = os.path.dirname(os.path.abspath(__file__))
CG = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(CG, 'tools'))
import notes
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, '' if ok else str(info)[:600]))
if not os.path.exists(CG + '/parts.json'): sys.exit('v210notesbuildtest: no build: ./build.sh cgos')

j = json.load(open(CG + '/parts.json'))
listed = {p['file']: p for p in j['parts']}
out = tempfile.mkdtemp()
with contextlib.redirect_stdout(io.StringIO()): notes.build(out, [notes.NOTES], False)
read = lambda p: open(p, 'rb').read() if os.path.exists(p) else b''
topics = {s: [f for f in os.listdir(os.path.join(notes.NOTES, s)) if f.endswith('.md')] if os.path.isdir(os.path.join(notes.NOTES, s)) else [] for s in notes.SUBJECTS}
UNTICKED = {'gcsebio', 'gcsechem', 'gcsephys', 'appliedscience'}  # notes-only subjects are opt-in (V210GCSENOTES)
for s, f in notes.FILES.items():
    built, p = read(CG + '/' + f), listed.get(f)
    if not topics[s]:
        check('1. %s: no notes, no file' % s, not built and not p, p)
        continue
    # (the same bytes as from the notes and the simulator as they are now)
    check('1. %s: %s is of these notes' % (s, f), built and built == read(out + '/' + f), 'not of the notes as they are now: ./build.sh cgos' if built else 'no file')
    if not p: check('2. %s: in parts.json' % s, False, sorted(listed)); continue
    check('2. %s: its mark, size and sum' % s, p['mark'] == 'CGNOTE_1' == built[16:24].decode('latin-1') and p['size'] == len(built) and p['sha256'] == hashlib.sha256(built).hexdigest(), p)
    check('2. %s: ticked with its subject' % s, p['subject'] == s and p['default'] is (s not in UNTICKED) and not p['required'] and p['needs'] == ['CGNOTES.CGP'], p)
    tools = [q for q in j['parts'] if q.get('subject') == s and q['file'] != f]
    # (the installer takes a subject's name, level and boards from the first of its files: that has to be the tools')
    if s == 'appliedscience': check('2. %s: notes-only BTEC AAQ part, no tools' % s, not tools and (p['level'], p['boards']) == ('Level 3', ['btec']), (tools, p))
    elif s in UNTICKED: check('2. %s: its only file, GCSE, for AQA' % s, not tools and (p['level'], p['boards']) == ('GCSE', ['aqa']), (tools, p))
    else: check('2. %s: level and boards as its tools, which come first' % s, tools and all((q['level'], q['boards']) == (p['level'], p['boards']) for q in tools) and j['parts'].index(tools[0]) < j['parts'].index(p), (tools, p))
check('2. what draws them always goes', listed.get('CGNOTES.CGP', {}).get('required') is True, listed.get('CGNOTES.CGP'))
info = json.load(open(CG + '/parts-info.json'))
every = {f: i for f, i in info['in_place'].items() if i['needs'] == ['CGNOTES.CGP']}
check('2. no file of notes is kept back, and only the GCSE sciences and notes-only Applied Science are left unticked', len(every) >= len(notes.FILES) and all(i.get('listed', True) for i in every.values())
      and {i['subject'] for i in every.values() if not i['default']} == UNTICKED, every)

d = tempfile.mkdtemp()
r = subprocess.run([sys.executable, CG + '/tools/notes.py', 'build', d], env=dict(os.environ, CG_SIM='/bin/true'), capture_output=True, text=True)
check('3. no names: it stops and says so', r.returncode and 'names of the forms' in r.stderr and not os.listdir(d), (r.returncode, r.stderr[-300:], os.listdir(d)))
print('v210notesbuildtest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
