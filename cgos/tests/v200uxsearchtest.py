#!/usr/bin/env python3
"""V200UX: a search never says "No Match" on the way to a word it knows (docs/reports/REPORT-v200ux.md).

Every beginning, from two letters, of every word of every row there is (SIM_ROWLOG, catalog.c search_log: screens, commands,
settings, HOME's rows, Solve a Question's types, constants, elements, the subjects' forms), typed a letter at a time:
  1. two letters or more: something is listed
  2. three letters or more: that row is in the list, or among the ones behind "Other subjects"
from HOME, from Calculate (SHIFT CATALOG) and in Solve a Question's own list, for the subjects of three students.
  3. words of our own that found nothing: TOU, WEL, WELC, ONB, ONBO, SUV, SUVA, LAD, LADD, EXIT; and a word nobody has still finds nothing
    python3 tests/v200uxsearchtest.py [-v]"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
SIM = os.environ.get('COST_SIM', HERE + '/../sim/build/sim')
VERB = '-v' in sys.argv
LET = dict(zip('abcdefghijklmnopqrstuvwxyz', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
MOST = 72                       # catalog.c BEGIN_SCI: so many of the subjects' forms are added, no more
SCI0, HROW0 = 0xB000, 0xC000
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:900] if not ok else ''))
def run(keys, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_ROWLOG='1', SIM_CASHOME='1', **env)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=300, env=e)
    if p.returncode: print('sim ended with', p.returncode, keys[:80], env)
    return p.stderr.decode('latin-1')
def lists(log):
    """{what was typed: (the rows shown, those behind Other subjects)}"""
    out = {}
    for m in re.finditer(r'FOUND ([^|\n]*)\|([0-9 ]*)\nOTHERS ([0-9 ]*)', log):
        out[m.group(1)] = (set(map(int, m.group(2).split())), set(map(int, m.group(3).split())))
    return out
pool = ThreadPoolExecutor(int(os.environ.get('CG_QUICK_JOBS', 8)))

def sweep(name, start, env, kinds, first=''):      # first: keys that open the list from a page of pictures (Question)
    rows = {}
    for m in re.finditer(r'ROW (\d+)\|([^\n]*)', run(start + first, **env)):
        i = int(m.group(1))
        if kinds(i): rows.setdefault(i, set()).update(w.lower() for w in re.findall(r'(?<![A-Za-z0-9\x80-\xff])[A-Za-z]{2,}(?![A-Za-z0-9\x80-\xff])', m.group(2).split('  ')[0] + ' ' + m.group(2).split('|', 1)[1]))
    words = sorted({w for s in rows.values() for w in s})
    # a word is typed after what it has in common with the one before is left standing
    parts = [words[k:k + 60] for k in range(0, len(words), 60)]
    def typed(part):
        keys, was = [], ''
        for w in part:
            k = len(os.path.commonprefix([was, w]))
            keys += ['DEL'] * (len(was) - k) + [LET[c] for c in w[k:]]
            was = w
        return lists(run(start + ' ' + ' '.join(keys), **env))
    got = {}
    for g in pool.map(typed, parts): got.update(g)
    none, miss = {}, {}
    for i, ws in rows.items():
        for w in ws:
            for n in range(2, len(w) + 1):
                p = w[:n]
                shown, others = got.get(p, (set(), set()))
                if not shown: none.setdefault(p, w)
                whole = got.get(w, (set(), set()))
                if (p, w) in (('parallel', 'parallelogram'), ('series', 'seriesx'), ('sign', 'significance')): continue      # (that word is another one's: catalog.c hide[])
                if n > 2 and i not in shown and i not in others and (i in whole[0] or i in whole[1]):       # (a row kept out of a word's list on purpose, catalog.c hide[], is out of its beginnings' too)
                    if sum(SCI0 <= x < HROW0 for x in shown | others) >= MOST // 3: continue        # (so many forms are listed that the rest is left out)
                    miss.setdefault((i, w), p)
    check('%s: %d rows, %d words: every beginning of two letters lists something' % (name, len(rows), len(words)), rows and not none, sorted(none.items())[:40])
    check('%s: every beginning of three lists the word\'s own row' % name, rows and not miss, (len(miss), sorted((p, w, hex(i)) for (i, w), p in miss.items())[:40]))

ALL = 'maths,further=all,biology,chemistry,physics,computing,gcse'
sweep('HOME, A-level Maths', 'CATALOG', {'SIM_SUBJ': 'maths'}, lambda i: True)
sweep('HOME, every subject', 'CATALOG', {'SIM_SUBJ': ALL}, lambda i: True)
sweep('HOME, GCSE', 'CATALOG', {'SIM_SUBJ': 'gcse'}, lambda i: SCI0 <= i < HROW0)
sweep('Calculate', 'HOME 1 SHIFT CATALOG', {'SIM_SUBJ': 'maths'}, lambda i: i < 0xB000 or i >= 0xE000)
sweep('Solve a Question', '0', {'SIM_SUBJ': 'maths', 'SIM_HOMEQ': '1'}, lambda i: 0xD000 <= i < 0xE000, ' ' + LET['a'])
for w in 'tou wel welc onb onbo suv suva lad ladd exit'.split():
    check('HOME: ' + w.upper(), lists(run('CATALOG ' + ' '.join(LET[c] for c in w)))[w][0])
check('HOME: QZXV has no match', not lists(run('CATALOG ' + ' '.join(LET[c] for c in 'qzxv')))['qzxv'][0])
print('passed %d of %d' % (passed, total))
