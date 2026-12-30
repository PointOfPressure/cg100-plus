#!/usr/bin/env python3
"""CG100+: { after SHIFT 6 and } after SHIFT x, in Calculate's line, the Python Editor and Memory's text editor.
With the + off neither types anything, as on the OS. Reads the script and the text file that are saved, no frames needed.
    tests/bracetest.py
"""
import os, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
ok = n = 0
def check(name, good, why=''):
    global ok, n
    n += 1; ok += bool(good)
    if not good: print('FAIL', name, why)

def run(app, keys, files, plus):
    with tempfile.TemporaryDirectory() as d:
        for f, b in files.items(): open(os.path.join(d, f), 'wb').write(b)
        env = dict(os.environ, SIM_APP=app, SIM_STORE=d, SIM_TEXTLOG='1', SIM_LOWER='0')
        env.pop('SIM_VANILLA', None)
        if not plus: env['SIM_VANILLA'] = '1'
        r = subprocess.run([SIM] + keys.split(), env=env, capture_output=True, timeout=300)
        return r.stderr.decode('latin1'), {f: open(os.path.join(d, f), 'rb').read() for f in os.listdir(d)}, r.stdout

# Memory's editor: open the file, type, leave with Yes
for plus, want in ((True, b'{}x\n'), (False, b'x\n')):
    _, t, _ = run('memory', 'NEXTTAB OK SHIFT 6 SHIFT MUL BACK 1', {'N.TXT': b'x\n'}, plus)
    check('text editor, + %s' % ('on' if plus else 'off'), t.get('N.TXT') == want, t.get('N.TXT'))
# Calculate: the line's picture changes with the + on and stays the empty line's with it off
for plus in (True, False):
    a, b = run('calc', 'SHIFT 6 SHIFT MUL', {}, plus)[2], run('calc', '', {}, plus)[2]
    check('Calculate, + %s' % ('on' if plus else 'off'), a and (a != b) == plus)
print('passed %d of %d' % (ok, n))
