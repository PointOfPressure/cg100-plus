#!/usr/bin/env python3
"""v210findittest: finding a tool (V210FINDIT, docs/reports/REPORT-v210findit.md): the topic pages of A-level Maths and Further Maths, HOME's hint, the
search with nothing typed and with nothing found, the search from Calculate, the tour's first look at it, the words people search with.

    tests/v210findittest.py [-v] [part ...]     topics open pages hint empty calculate tour kept vanilla words keys"""
import scratch
import searchlist as SL
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import v210findit_words as W
SIM = '../sim/build/sim'
parts = [a for a in sys.argv[1:] if a != '-v']
passed = total = 0
def want(p): return not parts or p in parts
def check(name, ok, what=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s: %s' % ('ok' if ok else 'FAIL', name, str(what)[:500]))
def T(w): return ' '.join(W.LET[c] for c in w)


class Run:
    def __init__(self, keys, **env):
        e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
        e.update({'SIM_APP': 'os', 'SIM_TEXTLOG': '1', 'SIM_SUBJ': 'maths,further,physics', 'SIM_HOMEQ': '0'})
        e.update({k: v for k, v in env.items() if v is not None})
        for k in [k for k, v in env.items() if v is None]: e.pop(k, None)
        p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=300, env=e)
        self.rc, self.img, self.err = p.returncode, p.stdout, p.stderr.decode('latin-1')
        log = self.err[max(self.err.rfind('\nKEY '), 0):]
        self.at = [(int(x), int(y), s) for x, y, s in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', log, re.M)]
        self.text = [s for x, y, s in self.at]
        self.rows = [s for x, y, s in self.at if x == SL.X and y in SL.YS]        # (a search's list)
    def has(self, s): return any(s in t for t in self.text)
def par(f, xs):
    with ThreadPoolExecutor(int(os.environ.get('CG_QUICK_JOBS', 8))) as ex: return list(ex.map(f, xs))
HINT = '[CATALOG]: Search'
BOARDS = ['aqa', 'edexcel', 'ocr', 'mei', 'all']


def dump(board, lang=None):
    r = Run('ALPHA 7', SIM_SUBJ='maths=%s,further=%s' % (board, board), SIM_TOPICDUMP='1', SIM_LANG=lang)
    topics = [m.groups() for m in re.finditer(r'^TOPIC (\d)\|([^|]*)\|(-?\d+)\|(.*)\|(\d)\|(\d+)$', r.err, re.M)]
    types = {m[1]: (m[2], m[3], m[4]) for m in re.finditer(r'^TYPE (\d+)\|(\d)\|(\d)\|(.*)$', r.err, re.M)}
    return topics, types


if want('topics'):
    for (topics, types), b in zip(par(dump, BOARDS), BOARDS):
        shown = [t[2] for t in topics if t[4] == '1' and t[2] != '-1']
        listed = [t for t, (s, on, n) in types.items() if on == '1' and s in '01']
        check('%s: every type of question is in one topic' % b, len(listed) > 80 and sorted(shown) == sorted(listed), (set(listed) ^ set(shown), [t for t in set(shown) if shown.count(t) > 1]))
        check('%s: every other tool is there' % b, all(t[4] == '1' for t in topics if t[2] == '-1') and sum(t[2] == '-1' for t in topics) > 6)
        check('%s: every type has a name' % b, all(types[t][2] for t in shown))
    for (topics, _), l in zip(par(lambda l: dump('all', l), [None, 'fr', 'es', 'pt', 'it', 'nl']), 'en fr es pt it nl'.split()):
        wide = [t for t in topics if int(t[5]) > 380]
        check('%s: what a tool is for fits its line' % l, len(topics) > 180 and not wide, wide[:4])

if want('open'):
    # every tool of every topic: something of its own opens, and BACK is the list with the same row lit
    def topic(a):
        key, g = a
        r = Run('ALPHA %s %s OK' % (key, 'DOWN ' * g))
        n = 1
        first = r.img
        while n < 24 and Run('ALPHA %s %s OK %s' % (key, 'DOWN ' * g, 'DOWN ' * n)).img != first: n += 1
        return n
    tops = [('7', g) for g in range(16)] + [('8', g) for g in range(17)]
    counts = par(topic, tops)
    jobs = [(k, g, i) for (k, g), n in zip(tops, counts) for i in range(n)]
    def one(j):
        k, g, i = j
        at = 'ALPHA %s %sOK %s' % (k, 'DOWN ' * g, 'DOWN ' * i)
        a, b, c = Run(at), Run(at + ' OK'), Run(at + ' OK BACK')
        return a.rc == b.rc == c.rc == 0 and a.img != b.img and (not b.has(HINT) or b.has('Networks')) and a.img == c.img, (j, b.text[:4], a.img == c.img)
    res = par(one, jobs)
    check('the pages have their tools', len(jobs) > 110, (len(jobs), counts))
    for (ok, what), j in zip(res, jobs): check('opens, and BACK is the list: %s' % (j,), ok, what)

if want('pages'):
    r = Run('ALPHA 7')
    check('Maths: the topics of the specification', r.text[-1] == 'Prove, show that, disprove' and r.has('A-level Maths') and r.has('Proof') and r.has('Algebra') and r.has(HINT), r.text)
    check('Further Maths', Run('ALPHA 8').has('Complex Numbers'))
    check('HOME is HOME, the icon lit', Run('ALPHA 7 OK HOME').has('HOME') or Run('ALPHA 7 OK HOME').img == Run('ALPHA 7 BACK').img)
    check('... and opens it where it was', Run('ALPHA 7 DOWN OK DOWN HOME OK').img == Run('ALPHA 7 DOWN OK DOWN').img)
    check('... BACK out of it, and it opens from the top', Run('ALPHA 7 DOWN BACK OK').img == Run('ALPHA 7').img)
    check('HOME from a tool', Run('ALPHA 7 OK OK HOME').img == Run('ALPHA 7 BACK').img)
    check('the subject in the search opens the page', Run('CATALOG %s OK' % T('a level maths')).img == Run('ALPHA 7').img)
    check('CATALOG on a page searches everything', Run('ALPHA 7 CATALOG %s' % T('friction')).rows[:1] == Run('CATALOG %s' % T('friction')).rows[:1])
    check('not taken: no icon', not any(t in ('Maths', 'Further Maths') for t in Run('UP', SIM_SUBJ='physics').text))
    check('only the sciences: ALPHA M is the first of them', Run('ALPHA 7', SIM_SUBJ='physics,chemistry').img != Run('ALPHA 7').img)
    for t in ('Dark', 'OLED'):
        check('%s: the page is drawn' % t, Run('ALPHA 7', SIM_THEME=t).text == Run('ALPHA 7').text)
    check('Full Screen', Run('ALPHA 7', SIM_FULL='1').has('Prove, show that, disprove'))

if want('hint'):
    on, off = Run('RIGHT', SIM_SEARCHES='0'), Run('RIGHT', SIM_SEARCHES='3')
    check('HOME says which key searches', on.has(HINT) and not off.has(HINT) or on.img != off.img)
    pick = 'CATALOG %s OK HOME ' % T('friction')
    check('... until something was opened from there three times', Run(pick * 2 + 'LEFT', SIM_SEARCHES='0').img != Run(pick * 2 + 'LEFT', SIM_SEARCHES='3').img and
          Run(pick * 3 + 'LEFT', SIM_SEARCHES='0').img == Run(pick * 3 + 'LEFT', SIM_SEARCHES='3').img)
    d = tempfile.mkdtemp()
    Run(pick * 3, SIM_SEARCHES='0', SIM_STORE=d)
    check('... and it stays away after a start', Run('RIGHT', SIM_SEARCHES='-', SIM_STORE=d).img == off.img != on.img and Run('RIGHT', SIM_SEARCHES='-', SIM_STORE=tempfile.mkdtemp()).img == on.img)
    check('looking and leaving does not count', Run('CATALOG BACK ' * 4 + 'RIGHT', SIM_SEARCHES='0').img == on.img)
    check('a tool from its topic does not count', Run('ALPHA 7 DOWN OK OK HOME ' * 3, SIM_SEARCHES='0').img != Run('ALPHA 7 DOWN OK OK HOME ' * 3, SIM_SEARCHES='3').img)

if want('empty'):
    r = Run('CATALOG').rows
    check('nothing typed: the subjects first', r[:3] == ['A-level Maths  HOME', 'Further Maths  HOME', 'Physics  HOME'], r)
    # (a step down draws only its new row)
    seen = re.findall(r'^TEXT %d %d (.*)$' % (SL.X, SL.YS[-1]), Run('CATALOG ' + 'DOWN ' * 24).err, re.M)
    at = [next((i for i, s in enumerate(seen) if w in s), 99) for w in ('My Subjects', 'Theme', 'sum', 'modulus')]
    check('... then the settings asked for most, then the signs', at[0] < at[1] < min(at[2:]) and max(at) < 99, (at, seen))
    r = Run('CATALOG', SIM_SUBJ='none').rows
    check('nothing ticked: My Subjects is in view', any(x.startswith('My Subjects') for x in r), r)
    r = Run('ALPHA 7 DOWN OK DOWN DOWN OK HOME CATALOG').rows
    check('the tool used last leads', r[:2] == ['Discriminant: How Many Roots', 'A-level Maths  HOME'] or r[0].startswith('Discriminant'), r)
    r = Run('ALPHA 7 DOWN OK DOWN DOWN OK HOME CATALOG OK').has('Discriminant')
    check('... and opens', r)
    r = Run('CATALOG ' + T('qqzz'))
    check('nothing found: what to try', r.has('No Match') and r.has('Try one word of the question:'), r.text)
    for w in ('features', 'all tools'):
        check('%s: the subjects, whose pages are the lists' % w, Run('CATALOG ' + T(w)).rows[:2] == ['A-level Maths  HOME', 'Further Maths  HOME'])
    r = Run('CATALOG ' + T('rearrange'), SIM_SUBJ='maths,gcse').rows
    check('no row twice', len(set(r)) == len(r) and r[0].startswith('Change the Subject'), r)

if want('kept'):
    d = tempfile.mkdtemp()
    Run('ALPHA 7 DOWN OK DOWN DOWN OK HOME', SIM_STORE=d)
    r = Run('CATALOG', SIM_STORE=d).rows
    check('the tools used last are kept', r and r[0].startswith('Discriminant'), r)
    Run('CATALOG ' + T('friction') + ' OK HOME', SIM_STORE=d)
    r = Run('CATALOG', SIM_STORE=d).rows
    check('... those from the search too, the newest first', r[1].startswith('Discriminant') and not r[0].startswith(('Discriminant', 'A-level')), r)
    r = Run('CATALOG', SIM_STORE=d, SIM_SUBJ='physics').rows
    check('... only those of what is taken', r and not r[0].startswith('Discriminant'), r)

if want('calculate'):
    r = Run('OK CATALOG')
    check("CASIO's Catalog says it too", r.has(HINT) and r.has('Catalog'), r.text)
    check('... at its first list only', not Run('OK CATALOG DOWN DOWN OK').has(HINT))
    check('CATALOG again searches', Run('OK CATALOG CATALOG').img == Run('OK SHIFT CATALOG').img)
    s = 'OK CATALOG CATALOG ' + T('tangent')
    r = Run(s + ' UP').rows
    check('its last row goes on everywhere, and nothing found moves for it', r[-1] == 'Search everywhere' and 'Search everywhere' not in Run(s).rows[:1], r)
    e = s + ' UP OK'
    check("... to HOME's list for the same words", Run(e).rows == Run('CATALOG ' + T('tangent')).rows, Run(e).rows)
    check('a tool opens over it', Run(e + ' OK').has('Tangent and Normal'))
    check('BACK, BACK: the list it came from', Run(e + ' OK BACK BACK').img == Run(s + ' UP').img)
    check('... and one more: Calculate, what was typed in it kept', Run(e.replace('OK CATALOG', 'OK 1 2 PLUS CATALOG', 1) + ' OK BACK BACK BACK').img == Run('OK 1 2 PLUS').img)
    f = 'OK 1 2 PLUS CATALOG CATALOG ' + T('factor') + ' UP OK OK'
    check('a command goes in the line', Run(f).img == Run('OK 1 2 PLUS SHIFT CATALOG ' + T('factor') + ' OK').img)
    a = 'OK CATALOG CATALOG ' + T('statistics')
    a += ' UP OK'
    check('an app opens', Run(a + ' OK').img == Run('4').img, Run(a).rows)
    check('... and HOME lights it', Run(a + ' OK HOME').img == Run('4 HOME').img)
    r = Run('OK CATALOG CATALOG ' + T('qqzz')).rows
    check('nothing found there: that row alone', r == ['Search everywhere'], r)
    e = 'OK 1 SHIFT CATALOG ' + T('qqzz') + ' OK'
    check('... OK looks everywhere, and says what to try', Run(e).has('Try one word of the question:'))
    check('... AC there is Calculate, BACK the search before', Run(e + ' AC').img == Run('OK 1').img and Run(e + ' BACK').rows == r)
    check('AC closes it', Run('OK 1 CATALOG AC').img == Run('OK 1').img)

if want('tour'):
    k = dict(SIM_ONBOARD='1', SIM_SUBJ='fresh')
    r = Run('RIGHT', **k)
    check('the tour says it', r.has('try it now'), r.text)
    check('... CATALOG there is the search', Run('RIGHT CATALOG ' + T('tangent'), **k).rows[:1] == Run('CATALOG ' + T('tangent'), SIM_SUBJ='maths').rows[:1])
    check('... and BACK is the tour', Run('RIGHT CATALOG BACK', **k).img == r.img)

if want('vanilla'):
    v = dict(SIM_VANILLA='1')
    check('the + off: HOME says nothing', not Run('RIGHT', SIM_SEARCHES='0', **v).has(HINT) and Run('RIGHT', SIM_SEARCHES='0', **v).img == Run('RIGHT', SIM_SEARCHES='3', **v).img)
    check("... CASIO's Catalog neither", not Run('OK CATALOG', **v).has(HINT))
    check('... CATALOG closes it', Run('OK CATALOG CATALOG', **v).img == Run('OK', **v).img)
    check('... no icons of ours', not any(t in ('Maths', 'Further Maths') for t in Run('UP', **v).text))

if want('words'):
    n = {}
    miss = []
    for (part, who, q, w), r in W.measure(SIM):
        ok = W.right(r, w)
        n[part] = n.get(part, 0) + ok
        if not ok: miss.append(q)
    # (before: 56, 72, 22 and 18)
    for part, least in ((1, 73), (2, 72), (3, 22), (4, 19)):
        check('words, part %d: %d or more have the right row in the first three' % (part, least), n[part] >= least, (n[part], miss))

if want('keys'):
    # from HOME as it opens, by the lists alone: the topic, the tool. No more than 16 keys each
    TOOLS = [('7', 0, 0, 'Proof'), ('7', 1, 2, 'Discriminant'), ('7', 6, 0, 'Stationary Points'), ('7', 4, 0, 'Trig Equation'), ('7', 7, 0, 'Area')]
    for k, g, i, name in TOOLS:
        r = Run('ALPHA %s %sOK %sOK' % (k, 'DOWN ' * g, 'DOWN ' * i))
        check('%s in %d keys' % (name, 4 + g + i), r.has(name) and 4 + g + i <= 16, r.text[:4])

print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
