#!/usr/bin/env python3
"""v300histtest (V300HIST, docs/reports/REPORT-v300hist.md): the Catalog's History with its pins, and HOME's Recent, are still there after an off,
after CG100+ was left and after an update. The simulator with a real storage folder (SIM_STORE): each run is CG100+ started again.
    python3 tests/v300histtest.py [-v]"""
import os
import re
import scratch
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
passed = total = 0


def case(name, ok, detail=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or '-v' in sys.argv:
        print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + str(detail)[:600]))


def sim(keys, d, app='calc', **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP=app, SIM_STORE=d, SIM_TEXTLOG='1', SIM_FILELOG='1', SIM_HOMEQ='0', **env)
    p = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=120)
    err = p.stderr.decode('latin-1')
    log = err[max(err.rfind('\nKEY '), 0):]
    at = [(int(x), int(y), s) for x, y, s in re.findall(r'^TEXT (-?\d+) (-?\d+) (.*)$', log, re.M)]
    return p.returncode, at, err


def folder(copy=None):
    d = tempfile.mkdtemp(prefix='hist-')
    if copy:
        shutil.rmtree(d)
        shutil.copytree(copy, d)
    return d


def writes(err):
    return re.findall(r'^FILE (?:CREATE|WRITE|WRITE AT|WRITE PART) (CG100P\.(?:VAR|VA2|CAT))', err, re.M)


ROW = 85                                    # History's names; the pin mark is left of them
PINNED = r'\xe6\xea'
DIFF = r'd/d\x90(,)'
PICK_DIFF = 'CATALOG DOWN OK OK AC'          # Function Analysis, 1st Derivative
PICK_INT = 'CATALOG DOWN OK DOWN DOWN OK AC'        # ... Integration
SHOW = 'CATALOG OK'                          # History


def history(d, app='calc', **env):
    """(rc, the names as listed, how many pins), on a copy: looking changes nothing"""
    t = folder(d)
    rc, at, _ = sim('AC ' + SHOW, t, app, **env)
    shutil.rmtree(t)
    listed = any(s.startswith('History') and x > 100 for x, y, s in at)
    return rc, [s for x, y, s in at if x == ROW] if listed else [], sum(s == PINNED for x, y, s in at if x < ROW) if listed else 0


# ---- kept --------------------------------------------------------------------------------------------------------
both = None
# (IDLE: the save on a pause, as keywait.c's)
for how, leave in (('an off', 'SHIFT AC'), ('leaving the app', 'HOME'), ('leaving CG100+', 'HOME TOOLS OK'), ('a pause', 'IDLE')):
    d = folder()
    sim('%s %s %s' % (PICK_DIFF, PICK_INT, leave), d)
    rc, names, pins = history(d)
    case('two picks, %s: there at the next start, the newest first' % how, rc == 0 and len(names) == 2 and names[1] == DIFF and pins == 0, (rc, names, pins))
    if how == 'an off':
        both = d
        want = names

rc, _, err = sim(PICK_DIFF + ' ' + PICK_INT, folder())
case('no write at a pick', rc == 0 and not writes(err), writes(err))
rc, _, err = sim('%s %s HOME' % (PICK_DIFF, PICK_INT), folder())
one = writes(err)
rc, _, err = sim('HOME', folder())
case('... leaving writes it with the rest, once, no file of its own', one and 'CG100P.CAT' not in one and len(one) <= 4, one)

# settle the store, then nothing new: nothing written
d = folder(both)
sim('AC SHIFT AC', d)
rc, _, err = sim('AC ' + SHOW + ' BACK BACK HOME SHIFT AC', d)
first = writes(err)
rc, _, err = sim('AC ' + SHOW + ' BACK BACK HOME SHIFT AC', d)
case('looked at, nothing picked: nothing written', rc == 0 and not writes(err), (first, writes(err)))

# ---- pins --------------------------------------------------------------------------------------------------------
d = folder(both)
sim('AC %s DOWN TOOLS SHIFT AC' % SHOW, d)
rc, names, pins = history(d)
case('a pin, off and on: pinned, first', names == want[::-1] and pins == 1, (names, pins))
sim('%s HOME' % PICK_INT, d)
rc, names, pins = history(d)
case('a pick goes after the pinned one', names == want[::-1] and pins == 1, (names, pins))
sim('AC %s TOOLS SHIFT AC' % SHOW, d)
rc, names, pins = history(d)
case('unpinned: kept so, in its place', names == want[::-1] and pins == 0, (names, pins))
rc, names, pins = history(both, SIM_VANILLA='1')
case('with the + off too', rc == 0 and names == want, names)

# ---- 2.0.2's file ------------------------------------------------------------------------------------------------
# CG100P.CAT as v2.0.2's simulator wrote it (d/dx and ! picked, d/dx pinned)
OLD = bytes.fromhex('e201 70ca 0200 3280 5601'.replace(' ', '')).ljust(28, b'\0')


def old_store(data):
    d = folder()
    open(os.path.join(d, 'CG100P.CAT'), 'wb').write(data)
    return d


d = old_store(OLD)
rc, names, pins = history(d)
case('2.0.2\'s file: its two, the pin', rc == 0 and names == [DIFF, '!'] and pins == 1, (rc, names, pins))
rc, _, err = sim('AC %s BACK BACK SHIFT AC' % SHOW, d)
case('... taken over, the old file left as it was', 'CG100P.CAT' not in writes(err) and open(os.path.join(d, 'CG100P.CAT'), 'rb').read() == OLD, writes(err))
os.remove(os.path.join(d, 'CG100P.CAT'))
rc, names, pins = history(d)
case('... and there without it', names == [DIFF, '!'] and pins == 1, (names, pins))
d = old_store(OLD)
sim('%s HOME' % PICK_INT, d)
rc, names, pins = history(d)
case('... a pick first thing adds to it', len(names) == 3 and names[0] == DIFF and names[2] == '!' and pins == 1, (names, pins))

for what, data in (('empty', b''), ('cut short', OLD[:9]), ('one byte short', OLD[:27]), ('too long', OLD + b'\0' * 4),
                   ('another magic', b'\1' + OLD[1:]), ('too many entries', OLD[:4] + struct.pack('<H', 200) + OLD[6:]),
                   ('an item there is none of', OLD[:8] + struct.pack('<H', 999) + OLD[10:]), ('noise', bytes(range(100, 128)))):
    rc, names, pins = history(old_store(data))
    case('2.0.2\'s file, %s: an empty History, no crash' % what, rc == 0 and names == [], (rc, names))


# ---- the record in CG100P.VAR damaged ------------------------------------------------------------------------------
def patched(src, change):
    """a copy with the History record's bytes changed, the file's sum made right again"""
    d = folder(src)
    for n in ('CG100P.VAR', 'CG100P.VA2'):
        p = os.path.join(d, n)
        if not os.path.exists(p):
            continue
        b = bytearray(open(p, 'rb').read())
        order = '<' if struct.unpack_from('<H', b, 6)[0] < 256 else '>'
        head, size = struct.unpack_from(order + 'H', b, 6)[0], struct.unpack_from(order + 'I', b, 8)[0]
        at = bytes(b).find(b'\x19' + struct.pack(order + 'I', 12) + b'\x01\x02', head)        # app 25's record, two entries
        if at >= 0:
            change(b, at + 5)
        struct.pack_into(order + 'I', b, 12, zlib.adler32(bytes(b[head:head + size])))
        open(p, 'wb').write(b)
    return d


def put(i, v):
    def f(b, at):
        b[at + i] = v
    return f


case('the record is where this test looks for it', history(patched(both, put(0, 1)))[1] == want)
for what, change in (('another version', put(0, 9)), ('more entries than it has', put(1, 9)), ('fewer', put(1, 1)), ('too many', put(1, 200))):
    rc, names, pins = history(patched(both, change))
    case('the record, %s: empty, no crash' % what, rc == 0 and names == [], (rc, names))
rc, names, pins = history(patched(both, put(2, 0x7f)))
case('an item that is gone: the others stay', rc == 0 and names == want[1:], (rc, names))
d = folder(both)
for n in ('CG100P.VAR', 'CG100P.VA2'):
    p = os.path.join(d, n)
    if os.path.exists(p):
        os.truncate(p, 40)
rc, names, pins = history(d)
case('the file cut in half: empty, no crash', rc == 0 and names == [], (rc, names))

# ---- HOME's Recent -------------------------------------------------------------------------------------------------


def recent(d):
    t = folder(d)
    rc, at, _ = sim('HOME', t, 'os')
    shutil.rmtree(t)
    s = [s for x, y, s in at]
    return rc, [w for w in s[s.index('Recent') + 1:] if w in ('Calculate', 'Equation', 'Statistics')] if 'Recent' in s else []


d = folder()
rc, at, _ = sim('2 HOME 1 HOME HOME', d, 'os')
s = [s for x, y, s in at]
now = [w for w in s[s.index('Recent') + 1:] if w in ('Calculate', 'Equation', 'Statistics')] if 'Recent' in s else []
case('Recent: the two opened', now == ['Calculate', 'Equation'], now)
for how, leave in (('an off', 'SHIFT AC'), ('leaving CG100+', 'TOOLS OK'), ('a pause', 'IDLE')):
    d = folder()
    sim('2 HOME 1 HOME %s' % leave, d, 'os')
    got = recent(d)[1]
    case('Recent, %s: there at the next start' % how, got == ['Calculate', 'Equation'], got)
sim('2 HOME SHIFT AC', d, 'os')
got = recent(d)[1]
case('... the next one opened goes in front', got == ['Equation', 'Calculate'], got)

# ---- Reset > Main Memory: both go, and 2.0.2's file does not come back ------------------------------------------------
d = old_store(OLD)
sim('%s HOME' % PICK_INT, d)
rc, _, err = sim('OK DOWN OK OK', d, 'sys')
case('Main Memory is reset', rc == 0 and 'Reset!' in err)
rc, names, pins = history(d)
case('... History is empty, the old file not taken over again', names == [], names)
d = folder()
sim('2 HOME 1 HOME SHIFT AC', d, 'os')
sim('OK DOWN OK OK HOME', d, 'sys')
got = recent(d)[1]
case('... and Recent has none of before', 'Equation' not in got, got)

print('passed %d of %d' % (passed, total))
sys.exit(passed != total)
