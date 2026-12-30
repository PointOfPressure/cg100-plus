#!/usr/bin/env python3
"""RESETALL (Sayer, 28 Dec 2026): System > Reset with CG100+ on. A CG100P.CFG in which every setting there is has another value than a new
CG100+'s; Reset > Settings, and Initialize All, and the file is a new CG100+'s again, but for what is no setting (the subjects, the
language, the country, the tour seen, the brightness). Cancel changes nothing. With CG100+ off: only Casio's settings, as the OS.
    python3 tests/resetalltest.py [-v]"""
import os
import re
import scratch
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim')
passed = total = 0


def case(name, ok, detail=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or '-v' in sys.argv:
        print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + str(detail)[:600]))


# the settings' names in the order of settings.h: a new one is tested by itself
text = open(os.path.join(HERE, '..', 'src', 'settings.h')).read()
enum = re.search(r'enum \{\s*(?:/\*.*?\*/\s*)?SI_ANGLE.*?SI_COUNT', text, re.S)
body = re.sub(r'/\*.*?\*/', '', enum[0], flags=re.S)
body = re.sub(r'^\s*#.*$', '', body, flags=re.M)
names = []
for w in re.findall(r'SI_\w+(?:\s*=\s*[^,]+)?', body):
    n = w.split('=')[0].strip()
    if n == 'SI_SUBJ_LAST':
        names += ['SI_SUBJ+%d' % i for i in range(1, 12)]
    elif n != 'SI_COUNT':
        names.append(n)
KEPT = {'SI_WELCOME', 'SI_BOARD', 'SI_LANG', 'SI_REGION', 'SI_SUBJASKED', 'SI_CASIOTIMES'} | {n for n in names if n.startswith('SI_SUBJ')} - {'SI_SUBNAME'}


def read(d):
    b = open(os.path.join(d, 'CG100P.CFG'), 'rb').read()
    full, light, grid = b[6], b[7], struct.unpack_from('<i', b, 8)[0]
    v = b[12:92] + b[96:123]
    if len(b) > 128:
        v += b[128:160]
    return dict(zip(names, v + bytes(200))), full, light, grid


def total_of(b, s):
    for x in b:
        s = (s * 31 + x) & 0xffffffff
    return s


def write(d, v, full, light, grid):
    v = [v[n] for n in names]
    one = struct.pack('<IBBBBi', 0x43473133, 1, 80, full, light, grid) + bytes(v[:80])
    more = bytes(v[80:107]).ljust(27, b'\0') + bytes([min(len(v), 107) - 80])
    last = bytes(v[107:]).ljust(32, b'\0') + bytes([max(0, len(v) - 107)])
    b = one + struct.pack('<I', total_of(one, 0x5a)) + more + struct.pack('<I', total_of(more, 0x5a))
    b += last + b'\0\0\0' + struct.pack('<I', total_of(last, 0x5b))
    open(os.path.join(d, 'CG100P.CFG'), 'wb').write(b)


def sim(keys, d, app='sys', **more):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    p = subprocess.run([SIM] + keys.split(), env=dict(e, SIM_APP=app, SIM_STORE=d, SIM_TEXTLOG='1', SIM_MATHLOG='1', SIM_HOMEQ='0', SIM_ANIMDEF='1', SIM_FULLDEF='1', **more), capture_output=True, timeout=120)
    return p.stdout, p.stderr.decode('latin-1')


def folder():
    return tempfile.mkdtemp(prefix='resetall-')


# a new CG100+'s file: a setting there and back, so that it is written
new = folder()
RESET = 'OK '                   # System's first row
sim(RESET + 'OK OK OK', new)
case('a new CG100+ has a file after Reset', os.path.exists(new + '/CG100P.CFG'))
fresh, ffull, flight, fgrid = read(new)
case('the names are those of the file', len(names) > 107 and fresh['SI_POWERMODE'] == 1 and fresh['SI_SMOOTHTEXT'] == 1 and fresh['SI_CARET'] == 2, (len(names), fresh))

# every value there is, changed: one a setting certainly has
changed = {n: (0 if v else 1) for n, v in fresh.items()}
changed.update(SI_SUBJASKED=1, SI_WELCOME=fresh['SI_WELCOME'], SI_LANG=0, SI_REGION=2, SI_OSSAVE=2, SI_CASIOTIMES=0x80 | 0x40 | 1,     # (powertime.c: ours not saved by the OS yet)
               SI_OFFTIME=7, SI_DIMTIME=6,
               SI_OFFANIM=3, SI_THEME=2)
for n in names:
    if n.startswith('SI_SUBJ') and n not in ('SI_SUBJASKED', 'SI_SUBNAME'):
        changed[n] = 1
changed['SI_SUBJ'] = 3


def after(keys, **more):
    d = folder()
    write(d, changed, 0, 20, 250)
    out, err = sim(keys, d, **more)
    r = read(d)
    shutil.rmtree(d)
    return r, out, err


(v, full, light, grid), _, _ = after(RESET + 'OK DOWN OK BACK BACK')
case('Cancel: every setting as it was', all(v[n] == changed[n] for n in names if n not in ('SI_CASIOTIMES', 'SI_WELCOME', 'SI_HOMEQ')) and (full, light, grid) == (0, 20, 250),
     [(n, changed[n], v[n]) for n in names if v[n] != changed[n]])
for what, keys in (('Settings', 'OK OK OK'), ('Initialize All', 'DOWN DOWN DOWN DOWN OK OK OK')):
    (v, full, light, grid), out, err = after(RESET + keys)
    for n in names:
        if n in KEPT:
            if n != 'SI_CASIOTIMES':
                case('%s: %s stays' % (what, n), v[n] == changed[n], (changed[n], v[n]))
        elif n in ('SI_OFFTIME', 'SI_DIMTIME'):
            case('%s: %s is 10 minutes, 30 seconds' % (what, n), v[n] == (4 if n == 'SI_OFFTIME' else 3), v[n])
        else:
            case('%s: %s as new' % (what, n), v[n] == fresh[n], (changed[n], v[n], fresh[n]))
    case('%s: Full Screen as new, the brightness stays, Grid Space as new' % what, (full, light, grid) == (ffull, 20, fgrid), (full, light, grid))
    case('%s: "Reset!"' % what, 'Reset!' in err)
    case('%s: %s' % (what, 'says the files are there' if what != 'Settings' else 'one line'), ('Your files are still there.' in err) == (what != 'Settings'))
    # what is on the screen at once is a new one's, in its theme
    a, b = after(RESET + keys + ' BACK')[1], None
    d = folder()
    b = sim(RESET + keys + ' BACK', d)[0]
    case('%s: the screen at once as a new one\'s' % what, a == b)

# the memory: Initialize All empties it, Settings doesn't
for what, keys, kept in (('Settings', 'OK OK', True), ('Initialize All', 'DOWN DOWN DOWN DOWN OK OK', False)):
    err = sim('1 7 SHIFT XTT ALPHA XTT EXE HOME TAN OK %s OK HOME 1 ALPHA XTT EXE' % keys, folder(), app='os')[1]
    lines = err.split('\n')
    k = max(i for i, l in enumerate(lines) if l.startswith('KEY '))
    last = [l for l in lines[k + 1:] if l.startswith('MATH ')]
    case('%s: A is %s after it' % (what, '7 still' if kept else '0'), any(l.endswith(' 7' if kept else ' 0') for l in last), last)

# CG100+ off: Casio's own
(v, full, light, grid), _, err = after(RESET + 'OK OK OK', SIM_VANILLA='1')
case('CG100+ off: Casio\'s settings are reset', v['SI_DERIV'] == fresh['SI_DERIV'] and v['SI_COORD'] == fresh['SI_COORD'] and grid == fgrid)
case('CG100+ off: CG100+\'s stay', all(v[n] == changed[n] for n in ('SI_THEME', 'SI_CARET', 'SI_KEYREP', 'SI_CAPTURE')) and full == 0,
     [(n, v[n]) for n in ('SI_THEME', 'SI_CARET', 'SI_KEYREP', 'SI_CAPTURE')])
print('resetalltest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
