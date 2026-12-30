#!/usr/bin/env python3
"""v201homekeystest: HOME's letters go on after L in CG100+'s own cells (V201HOMEKEYS): their badges, ALPHA and the letter opens
one, everything else as it was; and the CAS switch stays Off when CAS isn't on the calculator, saying so."""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
from concurrent.futures import ThreadPoolExecutor
from sciplay import LET
SIM = HERE + '/../sim/build/sim'
W, H = 396, 224
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:400] if not ok else ''))
def run(keys, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_FULL='1', SIM_TEXTLOG='1', SIM_HOMEQ='1', SIM_SUBJ='maths,biology,chemistry,physics,computing,gcse', SIM_CASHOME='1')
    e.update({k: str(v) for k, v in env.items()})
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=e)
    last = re.split(r'(?:^|\n)KEY ', p.stderr.decode('latin-1'))[-1]
    return p.returncode, p.stdout[-W * H * 3:], [l.split(' ', 3)[3] for l in last.split('\n') if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
def many(jobs):
    with ThreadPoolExecutor(8) as ex: return list(ex.map(lambda a: run(a[0], **a[1]), jobs))

# the cells after L, in their order, and what opens each: M on by place, no letter left out for one that isn't there (eActivity isn't, here)
CELLS = [('7', 'Question'), ('8', 'Link'), ('9', 'Science'), ('4', 'Comp Science'), ('5', 'GCSE Maths'), ('6', 'CAS')]
# (LEFT from Calculate is CAS, the last cell)
by_key = many([('ALPHA ' + k, {}) for k, _ in CELLS])
by_ok = many([('LEFT ' * (len(CELLS) - i) + 'OK', {}) for i in range(len(CELLS))])
for (k, name), a, b in zip(CELLS, by_key, by_ok):
    check('ALPHA %s opens %s, as OK on it does' % (k, name), a[0] == b[0] == 0 and a[1] == b[1], (a[2][:4], b[2][:4]))
check('they are different screens', len({a[1] for a in by_key}) == len(CELLS))

home, off = run(''), run('LEFT')
plain = many([(k, {}) for k in ('7', 'MUL', 'XTT', 'RPAR')])
check('7 alone is place 7, as before', plain[0][1] != by_key[0][1] and plain[0][1] == run('RIGHT RIGHT RIGHT RIGHT RIGHT RIGHT OK')[1])
check('a letter key that opens nothing alone still does not', plain[1][1] == home[1])
check('ALPHA A opens what A does', run('ALPHA XTT')[1] == plain[2][1] and plain[2][1] != home[1])
check('a letter no cell has: HOME stays', run('ALPHA PLUS')[1] == home[1] and run('ALPHA 0')[1] == home[1] and run('ALPHA MUL')[1] == home[1])
check('... and the key after it is itself again', run('ALPHA PLUS 7')[1] == plain[0][1])
check('ALPHA ALPHA 7: ALPHA is off again', run('ALPHA ALPHA 7')[1] == plain[0][1])
check('ALPHA and an arrow: the arrow', run('ALPHA RIGHT')[1] == run('RIGHT')[1])
check('no Question on HOME: the letters close up', [run('ALPHA ' + k, SIM_HOMEQ=0)[1] for k, _ in CELLS[:-2]] == [a[1] for a in by_key[1:-1]])       # (CAS's says that nothing can be saved here, over HOME)
check('fewer subjects: the letters close up', run('ALPHA 4', SIM_SUBJ='maths,gcse')[1] == by_key[4][1])
check('no CAS on HOME: R opens nothing', run('ALPHA 6', SIM_CASHOME=0)[1] == home[1])
check('with + off nothing of it', run('ALPHA 7', SIM_VANILLA=1)[1] == run('SHIFT 7', SIM_VANILLA=1)[1] or run('ALPHA 7', SIM_VANILLA=1)[1] != by_key[0][1])

# the badges: all different, white on black and black on white in the lit cell
GREY = b'\x80\x80\x80'
def badges(img):
    """black boxes of 12 x 13 with cut corners, found by their left and right edges: {(x, y): letter pixels}"""
    px = lambda x, y: img[3 * (W * y + x):3 * (W * y + x) + 3]
    o = {}
    for y in range(24, H - 13):
        for x in range(1, W - 12):
            k = px(x, y + 5)                # (grey: an app that can't be opened)
            if k not in (b'\0\0\0', GREY): continue
            if all(px(x, y + r) == k == px(x + 11, y + r) for r in range(3, 10)) and px(x, y) != k != px(x + 11, y + 12) and all(px(x + i, y) == k for i in range(2, 9)):
                o[x, y] = ''.join('.' if px(x + 2 + i, y + 2 + r) == k else '#' for r in range(9) for i in range(7))
    return o
b = badges(off[1])
check('HOME\'s last page: a badge on every cell but the lit one, all different', len(b) == 10 and len(set(b.values())) == 10, (len(b), sorted(b)))
check('an E-CON5 badge (L) stands where Casio\'s is, and ours in line with it', len({y for x, y in b}) == 3 and len({x for x, y in b}) == 4, sorted(b))

#--- the CAS switch
find = lambda w: 'CATALOG ' + ' '.join('DOT' if c == ' ' else LET[c] for c in w)
on, no = run(find('EXPERIMENTAL') + ' EXE EXE HOME HOME', SIM_CASHOME=0), run(find('EXPERIMENTAL') + ' EXE EXE', SIM_CASHOME=0, SIM_NOPART='casapp')
said = run(find('EXPERIMENTAL') + ' EXE EXE EXE', SIM_CASHOME=0, SIM_NOPART='casapp')
page = run(find('EXPERIMENTAL') + ' EXE', SIM_CASHOME=0)
check('the switch\'s page', any('CAS (Experimental)' in t for t in page[2]), page[2])
check('CAS isn\'t installed: the switch says so', "Can't open CAS" in ' '.join(no[2]) and "It isn't installed" in no[2], no[2])
check('... and it stays Off', said[1] == run(find('EXPERIMENTAL') + ' EXE', SIM_CASHOME=0, SIM_NOPART='casapp')[1], said[2])
check('CAS is there: it goes On', run(find('EXPERIMENTAL') + ' EXE EXE', SIM_CASHOME=0)[1] not in (page[1], no[1]))
print('passed %d of %d' % (passed, total)); sys.exit(passed != total)
