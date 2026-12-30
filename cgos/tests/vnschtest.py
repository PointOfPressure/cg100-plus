#!/usr/bin/env python3
"""Vietnamese mode (src/vnsch.c, cgos/vn/*.txt), played from HOME in the simulator:
  1. the packed text is what cgos/vn gives, and every page fits the reading screen's lines
  2. Science and Maths open the school pages, every grade and subject, and the English screens are the last row
  3. the Periodic Table: whole masses but chlorine's, and the valency; with the language English neither
    python3 tests/vnschtest.py [-v]"""
import os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path[:0] = [HERE + '/../tools', HERE + '/../../lib/host']
import langpack, mkvn
SIM = HERE + '/../sim/build/sim'
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, str(info)[:600] if not ok else ''))
def run(keys, lang='vi', **more):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    with tempfile.TemporaryDirectory() as d:
        e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_LANG=lang, SIM_STORE=d, **more)
        p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=200, env=e, cwd=HERE + '/..')
    log = re.sub(r'\\x([0-9a-f]{2})', lambda g: chr(int(g.group(1), 16)), p.stderr.decode('latin-1'))
    last = re.split(r'(?:^|\n)KEY ', log)[-1]
    return p.returncode, [l.split(' ', 3)[3] for l in last.split('\n') if l.startswith('TEXT ') and len(l.split(' ', 3)) == 4]
def vi(s): return langpack.casio(s).decode('latin-1')

check('vnsch_data.h is what tools/mkvn.py gives', open('../src/vnsch_data.h').read() == mkvn.build())
for name in ('science.txt', 'maths.txt'):
    for grade, subs in mkvn.read(name):
        for sub, pages in subs:
            for page, lines in pages:
                # (a line of the screen holds 30 letters at the very least; 40 lines are kept)
                check('%s %s %s: fits' % (grade, sub, page), sum(len(l) // 30 + 1 for l in lines) <= 40 and lines, len(lines))

SCI, MATHS, TABLE = 'ALPHA 9', 'ALPHA 5', 'ALPHA SQRT'
# (without the OS image, the stand-in has no Vietnamese: the screens can't be played)
if 'Science' in run(SCI)[1]:
    print('the screens need the OS image')
    print('passed %d of %d' % (passed, total))
    sys.exit(passed != total)
for cell, title in ((SCI, 'Khoa học'), (MATHS, 'Toán')):
    rc, t = run(cell)
    check(title + ': its grades', not rc and vi(title) in t and all(vi('Lớp %d' % g) in t for g in (9, 10, 11, 12)), t)
for g, (grade, subs) in enumerate(mkvn.read('science.txt')):
    for s, (sub, pages) in enumerate(subs):
        rc, t = run(' '.join([SCI] + ['DOWN'] * g + ['OK'] + ['DOWN'] * s + ['OK', 'OK']))
        check('%s %s: the first page' % (grade, sub), not rc and vi(pages[0][0]) in t, t)
for g, (grade, subs) in enumerate(mkvn.read('maths.txt')):
    rc, t = run(' '.join([MATHS] + ['DOWN'] * g + ['OK', 'OK']))
    check('%s maths: the first page' % grade, not rc and vi(subs[0][1][0][0]) in t, t)
rc, t = run(SCI + ' DOWN DOWN DOWN DOWN OK')
check("Science's last row: the A-level sciences", not rc and vi('Vật lí') in t or vi('Sinh học') in t, t)

# the part's file not there: it says which, then shows the English sciences
rc, t = run(SCI, SIM_NOPART='vn')
check('without .CGVN.CGP: Science says it is not installed', not rc and any(vi('Khoa học VN') in x for x in t) and vi('Lớp 9') not in t, t)
rc, t = run(SCI + ' BACK', SIM_NOPART='vn')
check('... then the English sciences', not rc and vi('Vật lí') in t and vi('Lớp 9') not in t, t)

for keys, want in (('RIGHT RIGHT OK', ('7', 'I')), ('DOWN RIGHT OK', ('9', 'II'))):
    rc, t = run(TABLE + ' ' + keys)
    check('Periodic Table %s: the mass %s and valency %s' % (keys, *want),
          not rc and any(x.endswith(':' + want[0]) for x in t) and vi('Hóa trị ' + want[1]) in t, t)
    rc, t = run(TABLE + ' ' + keys, lang='en')
    check('Periodic Table %s in English: as before' % keys, not rc and not any(vi('Hóa trị') in x for x in t), t)

print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
