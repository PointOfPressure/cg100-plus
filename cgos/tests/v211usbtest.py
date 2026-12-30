#!/usr/bin/env python3
"""The first requests of a computer, to Screen Receiver's end of the USB module (lib/scrusb.c, built for the PC as it is, tests/scrusbhost):
each has to be answered whenever it comes, also in the middle of the interrupt for the one before. On a real calculator (27 Dec) every
request right after another was lost. The module here is a model after its manual, not the real one."""
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'lib')
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(LIB, 'scrusb.c')      # (an older one, to see it fail)
good = total = 0
def check(name, ok, more=''):
    global good, total
    total += 1
    good += bool(ok)
    if not ok:
        print('FAIL', name, more)

with tempfile.TemporaryDirectory() as tmp:
    # a copy of its own: beside lib/cg.h that would be the one it takes
    with open(SRC) as f, open(os.path.join(tmp, 'scrusb.c'), 'w') as g:
        g.write(f.read().replace('extern gint_driver_t drv_usb;', ''))         # (the first of the list there)
    objs = []
    for n in ('scrfast', 'scrproto'):
        objs.append(os.path.join(tmp, n + '.o'))
        subprocess.run(['gcc', '-std=gnu11', '-O1', '-c', os.path.join(LIB, n + '.c'), '-o', objs[-1]], check=True)
    exe = os.path.join(tmp, 'host')
    subprocess.run(['g++', '-std=gnu++17', '-O1', '-w', '-I', tmp, '-I', os.path.join(HERE, 'scrusbhost'), '-I', LIB,
                    os.path.join(HERE, 'scrusbhost', 'scrusbhost.cc'), *objs, '-o', exe], check=True)
    def run(mode, gap):
        return tuple(map(int, subprocess.run([exe, str(mode), str(gap)], capture_output=True, text=True, timeout=60).stdout.split()))
    for name, mode, gaps in (('right after the one before', 0, range(0, 80)), ('sent twice', 1, range(0, 120)),
                             ('given up, and the next', 2, range(0, 120))):
        for gap in gaps:
            g, l, w = run(mode, gap)
            check('%s, %d moments' % (name, gap), w == 0 and (g == 10 if mode < 2 else g + l == 10 and g >= 5), '%d answered, %d not, %d wrong' % (g, l, w))
print('v211usbtest: passed %d of %d' % (good, total))
