#!/usr/bin/env python3
"""What this version adds must still be there after a merge: a merge can drop a line without a conflict.

  every app on HOME by its letter or number, CATALOG where text is typed and nowhere else, the Science list (also when the tour was skipped),
  Question's topics, Simultaneous (Curves) with its rows, what can't be used in grey, Python's CATALOG on OS 02.00 too, the password's row, the search on HOME; and with the + off none of it

    tests/ourstest.py [-v]          SIM_BIN=path: another simulator; CG100_OS_200=path: an image of OS 02.00, for the checks on that version
"""
import os, re, subprocess, sys, tempfile
import scratch
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.abspath(os.environ.get('SIM_BIN', os.path.join(HERE, '../sim/build/sim')))
VERB = '-v' in sys.argv
CATALOG = 'Function Analysis'
# keys, extra environment, words that must be on the last page, words that must not
CASES = [
    # --- each app by its key on HOME
    ('equation', 'HOME 2', {}, ['Equation', 'Simultaneous', 'Polynomial', 'Solver'], []),
    ('distribution', 'HOME 3', {}, ['Select Distribution', 'Binomial'], []),
    ('inequality', 'HOME 6', {}, ['Numeric Inequality'], []),
    ('conics', 'HOME 8', {}, ['Conic Graphs', 'Cartesian'], []),
    ('financial', 'HOME ALPHA EXP', {}, ['Financial', 'Compound interest'], []),
    ('geometry', 'HOME ALPHA COMMA', {}, ['Geometry', 'What do you want to draw?'], []),
    ('prob-sim', 'HOME ALPHA SIN', {}, ['Probability Sim', 'Coin Toss'], []),
    ('memory', 'HOME ALPHA COS', {}, ['Main Memory', 'Bytes Free'], []),
    ('system', 'HOME ALPHA TAN', {}, ['System Manager', 'Version', 'Language'], []),
    ('question', 'HOME ALPHA 7', {}, ['Question', 'Algebra and Functions', 'Trigonometry'], []),
    ('link', 'HOME ALPHA 8', {}, ['Link', 'USB Flash', 'When plugged in'], []),
    ('science', 'HOME ALPHA 9', {}, ['Science', 'Biology', 'Chemistry', 'Physics'], []),
    ('science/biology', 'HOME ALPHA 9 OK', {}, ['Biology'], ['Chemistry']),
    ('science/chemistry', 'HOME ALPHA 9 DOWN OK', {}, ['Chemistry'], ['Biology']),
    ('science/physics', 'HOME ALPHA 9 DOWN DOWN OK', {}, ['Physics'], ['Biology']),
    # --- and Science is there whatever the welcome tour was told: skipped, or no science ticked, all three; else those ticked
    ('science/tour skipped', 'BACK HOME ALPHA 9', {'SIM_ONBOARD': '1'}, ['Science', 'Biology', 'Chemistry', 'Physics'], []),
    ('science/tour, nothing ticked', 'OK OK OK OK OK OK HOME ALPHA 9', {'SIM_ONBOARD': '1'}, ['Science', 'Biology', 'Chemistry', 'Physics'], []),
    ('science/tour, biology ticked', 'OK OK OK OK OK UP UP UP UP UP OK HOME ALPHA 9', {'SIM_ONBOARD': '1'}, ['Science', 'Biology'], ['Chemistry', 'Physics']),
    # --- CATALOG where text is typed
    ('catalog/calculate', 'HOME OK CATALOG', {}, ['Catalog', 'History (Pin', CATALOG], []),
    ('catalog/statistics', 'HOME 4 CATALOG', {}, ['Catalog', CATALOG], []),
    ('catalog/graph', 'HOME 5 CATALOG', {}, ['Catalog', CATALOG], []),
    ('catalog/recursion', 'HOME 7 CATALOG', {}, ['Catalog', 'Recursion', CATALOG], []),
    ('catalog/dyna', 'HOME ALPHA XTT CATALOG', {}, ['Catalog', CATALOG], []),
    ('catalog/spreadsheet', 'HOME ALPHA FRAC CATALOG', {}, ['Catalog', 'Spreadsheet', CATALOG], []),
    ('catalog/python', 'HOME ALPHA POW CATALOG', {}, ['Catalog', 'Built-in', 'turtle'], []),
    ('catalog/base-n', 'HOME ALPHA SQUARE CATALOG', {}, ['Catalog', 'Logic Operation'], []),
    ('catalog/home', 'HOME CATALOG', {}, ['Search:'], []),
    ('catalog/biology', 'HOME ALPHA 9 OK CATALOG', {}, ['Biology: type a name or a word'], []),
    # --- and not where there is nothing to type
    ('no-catalog/equation', 'HOME 2 CATALOG', {}, ['Simultaneous'], ['Catalog', CATALOG]),
    ('no-catalog/science', 'HOME ALPHA 9 CATALOG', {}, ['Biology'], ['Catalog', CATALOG]),
    ('no-catalog/system', 'HOME ALPHA TAN CATALOG', {}, ['System Manager'], ['Catalog', CATALOG]),
    # --- ours inside CASIO's apps
    ('simultaneous/no Any', 'HOME 2 OK UP', {}, ['Unknowns'], ['Any']),
    ('simultaneous/curves', 'HOME 2 DOWN DOWN DOWN DOWN OK', {}, ['Simultaneous Curves', 'Eq2:', 'Eq3:'], []),
    ('system/password', 'HOME ALPHA TAN' + ' DOWN' * 9, {}, ['Password/Username'], []),
    ('system/cg100+', 'HOME ALPHA TAN' + ' DOWN' * 10, {}, ['Password/Username', 'CG100+'], []),
    ('system/password-page', 'HOME ALPHA TAN' + ' DOWN' * 9 + ' OK', {}, ['Password & Username', 'None', 'Organization'], []),
    # --- the + off: CASIO's own, without a word of ours
    ('vanilla/any', 'HOME 2 OK UP', {'SIM_VANILLA': '1'}, ['Unknowns'], ['Any']),
    ('vanilla/system', 'HOME ALPHA TAN', {'SIM_VANILLA': '1'}, [], ['Password/Username', 'CG100+']),
    ('vanilla/home', 'HOME CATALOG', {'SIM_VANILLA': '1'}, [], ['Search:']),
    ('vanilla/no-question', 'HOME ALPHA 7', {'SIM_VANILLA': '1'}, [], ['Algebra and Functions']),
    ('vanilla/no-science', 'HOME ALPHA 9', {'SIM_VANILLA': '1'}, [], ['Biology']),
]


POWER = 'HOME ALPHA TAN DOWN DOWN DOWN DOWN DOWN OK UP'
# --- the same on OS 02.00, with that image (CG100_OS_200)
# --- HOME's letters: by place, L M N ... without a gap for a cell that isn't there
EACT = tempfile.mkdtemp()
open(EACT + '/EACT.g3a', 'wb').write(b'EAC' * 11000)
LKEY = dict(zip('LMNOPQRS', ('RPAR', '7', '8', '9', '4', '5', '6', 'MUL')))
OPENS = {'Question': ['Algebra and Functions'], 'Link': ['USB Flash', 'When plugged in'], 'Science': ['Biology', 'Chemistry']}
def letters(name, env, order, first='M'):
    """order: the cells from `first` on; None: a cell whose page isn't looked for here"""
    return [('letters/%s/%s' % (name, c), 'HOME ALPHA ' + LKEY[chr(ord(first) + i)], env, OPENS[c], []) for i, c in enumerate(order) if c in OPENS]
CASES += letters('no eActivity', {}, ['Question', 'Link', 'Science'])
CASES += letters('eActivity', {'SIM_STORE': EACT}, ['Question', 'Link', 'eActivity', 'Science'])
CASES += letters('no Question', {'SIM_HOMEQ': '0'}, ['Link', 'Science'])
CASES += letters('no Question, eActivity', {'SIM_HOMEQ': '0', 'SIM_STORE': EACT}, ['Link', 'eActivity', 'Science'])
OLD = {'SIM_OSVER': '02.00', 'CG100_OS': os.environ.get('CG100_OS_200', '')}
if os.path.exists(OLD['CG100_OS']):
    CASES += [('02.00 ' + n, k, dict(e, **OLD), w, x) for n, k, e, w, x in CASES if n in ('catalog/python', 'catalog/calculate')]
    CASES += letters('02.00', OLD, ['Question', 'Link', 'Science'], 'L')
    CASES += letters('02.00, eActivity', dict(OLD, SIM_STORE=EACT), ['Question', 'Link', 'eActivity', 'Science'], 'L')


def run(c):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP='os', SIM_TEXTLOG='1', **c[2])
    r = subprocess.run([SIM] + c[1].split(), env=env, capture_output=True, timeout=120)
    last = [s for s in re.split(r'^KEY .*\n', r.stderr.decode('latin-1'), flags=re.M) if 'TEXT' in s][-1:]
    return r.returncode, '\n'.join(re.findall(r'^TEXT \S+ \S+ (.*)$', ''.join(last), flags=re.M))


def grey(keys, want, **env):
    """grey ink in the list (on the lit row: light grey on its bar), Light theme"""
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_FULL='1', **env)
    out = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=120).stdout
    at = out.index(b'P6')
    w, h = map(int, out[at + 3:].split(b'\n')[0].split())
    at = out.index(b'255\n', at) + 4
    n = sum(tuple(c >> 3 for c in out[at + 3 * (y * w + x):at + 3 * (y * w + x) + 3]) in ((16, 16, 16), (24, 24, 24)) for y in range(48, h) for x in range(20, 280))
    return (n > 60) == want, '%d grey dots' % n


def again(keys, **env):
    """Off in an app that is not one of Casio's numbered ones: the next start shows it, not HOME"""
    def shot(k, store):
        return subprocess.run([SIM] + k.split(), capture_output=True, timeout=120, env=dict(
            {n: v for n, v in os.environ.items() if not n.startswith('SIM_')}, SIM_APP='os', SIM_FULL='1', SIM_STORE=store, SIM_SUBJ='maths,physics', SIM_CASHOME='1', **env)).stdout
    d, e = tempfile.mkdtemp(), tempfile.mkdtemp()
    home, there = shot('', e), shot(keys, e)
    shot(keys + ' SHIFT AC', d)
    got = shot('', d)
    return got == there != home, 'HOME' if got == home else 'the app' if got == there else 'something else'


# + on, what can't be used is grey and the same screen without the reason is not
LOOKS = [
    ('grey/link, not on this OS', lambda: grey('HOME ALPHA 8', True, SIM_USB='-1')),
    ('grey/link, no cable is no reason', lambda: grey('HOME ALPHA 8', False)),
    ('grey/start in CG100+, old loader', lambda: grey(POWER, True, SIM_NOSTART='1')),
    ('grey/start in CG100+, a good one', lambda: grey(POWER, False)),
    ('grey/reset, left to the OS', lambda: grey('HOME ALPHA TAN OK', True)),
    ('grey/reset, + off', lambda: grey('HOME ALPHA TAN OK', False, SIM_VANILLA='1')),
    ('off and on/CAS', lambda: again('LEFT OK')),
    ('off and on/a subject', lambda: again('ALPHA 9 OK')),
]

good = 0
with ThreadPoolExecutor(int(os.environ.get('SIM_JOBS', '4'))) as ex:
    for c, (rc, text) in zip(CASES, ex.map(run, CASES)):
        lost, extra = [w for w in c[3] if w not in text], [w for w in c[4] if w in text]
        ok = rc == 0 and not lost and not extra
        good += ok
        if not ok or VERB:
            print('%s %s%s' % ('ok  ' if ok else 'FAIL', c[0], '' if ok else ' rc %d missing %s, not wanted %s: %s'
                               % (rc, lost, extra, text.replace('\n', '|')[-500:])))
for name, look in LOOKS:
    ok, why = look()
    good += ok
    if not ok or VERB: print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + why))
total = len(CASES) + len(LOOKS)
print('passed %d of %d' % (good, total))
sys.exit(good != total)
