#!/usr/bin/env python3
"""V200SIZE: CG100+ stays as small as it is: the core and all of its files may be 1 % over what sizes.txt has, no more.
    tests/sizetest.py               the sizes by app and by file, and the check (after ./build.sh cgos)
    tests/sizetest.py --update      sizes.txt is what this build has: for growth that is meant. Say in the pull request what it is for
Prints 'passed N of M'."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import sizes
B, NOTE = os.path.join(HERE, '..', 'build-cg'), os.path.join(HERE, 'sizes.txt')
passed = total = 0


def check(name, ok, what=''):
    global passed, total
    total += 1
    passed += bool(ok)
    print('%s %-18s %s' % ('ok  ' if ok else 'FAIL', name, what))


if not os.path.exists(B + '/parts/parts.json'): sys.exit('sizetest: no build: ./build.sh cgos')
rows, size = sizes.table(B)
sizes.main_print(rows, size)
now = {'core': os.path.getsize(os.path.join(HERE, '..', 'CGOS.g3a')), 'together': 0}
now['together'] = now['core'] + sum(n for f, n in size.items() if f != 'CGOS.g3a')
if '--update' in sys.argv:
    open(NOTE, 'w').write('# bytes of the normal build: CGOS.g3a, and with its parts (tests/sizetest.py; --update writes this)\n' + ''.join('%s %d\n' % x for x in now.items()))
was = {l.split()[0]: int(l.split()[1]) for l in open(NOTE) if l.strip() and l[0] != '#'}
for k in now:
    more = now[k] - was[k]
    check(k, now[k] <= was[k] * 1.01, '%d bytes, %+d to sizes.txt, which allows %d more' % (now[k], more, was[k] // 100)
          + ('' if more <= was[k] // 100 else '. If it is meant: tests/sizetest.py --update, and say what for; a subject or an app goes in a part (docs/ARCHITECTURE.md)'))
# the table is worth something only if it adds up to the files (headers and gaps between the pieces: under 1 %)
got = sum(z for *_, z in rows)
check('the table adds up', abs(got - now['together']) < now['together'] // 100, '%d of %d' % (got, now['together']))
own = json.load(open(os.path.join(HERE, '..', 'parts.json')))
own['parts'] = [p for p in own['parts'] if 'mark' not in p]         # (V200GIAC: not giac's file, a program of its own that changes when giac does)
check('parts.json', own['core']['size'] == now['core'] and own['core']['size'] + sum(p['size'] for p in own['parts']) == now['together'], 'says the same')
print('sizetest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
