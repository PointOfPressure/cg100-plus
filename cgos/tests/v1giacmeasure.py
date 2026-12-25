#!/usr/bin/env python3
"""V1GIAC: how long CG100+ takes to start under cu-loader flash3, in cgemu's calculator time (45 M instructions/s,
not the real CPU's pace: the calculator check is in DEVICE-TODO.md), without giac's file in storage and with it. From Casio's HOME: TOOLS, 3 s for the loader's grid, EXE, then a panel every 10 ms
until it stops changing; the time is the first frame equal to the last.   python3 tests/v1giacmeasure.py"""
import hashlib, os, subprocess, sys
import partfiles
HERE = os.path.dirname(os.path.abspath(__file__))
VG = os.path.expanduser('~/dev/cg100/v1giac')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
MPM3 = os.path.expanduser('~/dev/cu-loader-flash3/build/mpm.bin')
OUT = os.path.join(HERE, 'out', 'v1giacmeasure')
os.makedirs(OUT, exist_ok=True)
STEP, N = 10, 300
def measure(g3a, tag):
    steps = ['TOOLS', 'wait=3000', 'EXE'] + sum((['wait=%d' % STEP, 'panel=%s/%s-%03d.png' % (OUT, tag, i)] for i in range(N)), [])
    subprocess.run([os.path.join(VG, 'cgemu'), '-flash', os.path.join(VG, 'flash-storage.bin'), '-states', os.path.join(VG, 'states'),
                    '--os', '--raw', '--key-ms', '20', '--file', MPM3 + ':mpm.bin', *partfiles.files(g3a), '--g3a', g3a] + steps,
                   capture_output=True, text=True, timeout=1800)
    h = [hashlib.sha256(open('%s/%s-%03d.png' % (OUT, tag, i), 'rb').read()).hexdigest() for i in range(N)]
    first = next(i for i in range(N) if h[i:] == [h[-1]] * (N - i))
    return (first + 1) * STEP, len(open(g3a, 'rb').read())
for tag, g in (('normal', os.path.join(ROOT, 'cgos', 'CGOS.g3a')), ('giac', partfiles.GIAC)):
    ms, size = measure(g, tag)
    print('%-6s %9d B  HOME settled %5d ms after EXE (frame %s/%s-%03d.png)' % (tag, size, ms, OUT, tag, ms // STEP - 1))
