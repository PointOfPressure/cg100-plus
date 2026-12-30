#!/usr/bin/env python3
"""LOCK: the power-on password (lock.c, lockui.c, exam.h; System > Password & Username).

  core    the hashes against the published values (FIPS 180-4, RFC 7914 and the usual
          PBKDF2-SHA256 set), the file, a write that fails, the Exam Mode record
          (lockcheck.c, on the host)
  screens in the simulator, on files kept from run to run (SIM_STORE), so that a run is a
          restart: made, asked at a start and after ON, wrong tries and waits, the
          recovery code, changed, deleted, damaged copies, an edited name, the cable's link
          and the emergency exit, the extras off, the Memory app, Exam Mode, no lock at all

    tests/locktest.py           (sim/build.sh and CG100_OS first)
"""
import os
import re
import shutil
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
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': ' + str(detail)[-600:]), flush=True)


class Run:
    """one start: .steps the text drawn after each key ([0]: before the first), .ppm the last screen"""
    def __init__(self, store, keys, app='os', **env):
        e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
        e.update(SIM_APP=app, SIM_STORE=store, SIM_TEXTLOG='1', SIM_LINKLOG='1', SIM_CALC_ID='A1B2C3D4', **env)
        r = subprocess.run([SIM] + keys.split(), env=e, capture_output=True, timeout=120)
        self.err, self.ppm, self.rc = r.stderr.decode(errors='replace'), r.stdout, r.returncode
        self.steps = re.split(r'^KEY .*\n', self.err, flags=re.M)

    def last(self):
        """what the last screen drawn says"""
        for s in reversed(self.steps):
            if 'TEXT' in s:
                return s
        return ''

    def open(self):
        """past the lock (or never asked)"""
        return self.rc == 0 and (re.findall('CHORD (.)', self.err) or ['1'])[-1] == '1'

    def has(self, *words):
        return self.rc == 0 and all(w in self.last() for w in words)


PAGE = CASIO = 'DOWN ' * 9 + 'OK '    # System's last row: Password & Username, or User Name with the extras off
CODE = r'TEXT \d+ \d+ (\d{4})-(\d{4})-(\d{4})'


def make(store, pw='1 2 3 4 5 6', kind='2', names=''):
    r = Run(store, PAGE + names + 'OK %s %s %s OK OK' % (kind, pw, pw), app='sys')
    m = re.search(CODE, r.err)
    return r, ' '.join(''.join(m.groups())) if m else ''


def core():
    with tempfile.TemporaryDirectory() as d:
        exe = os.path.join(d, 'lockcheck')
        subprocess.run(['gcc', '-O1', '-Wall', '-Wextra', '-fsanitize=address,undefined', '-DM2_HOST', '-I../sim', '-I../src',
                        '-o', exe, 'lockcheck.c', '../src/lock.c'], cwd=HERE, check=True)
        r = subprocess.run([exe], capture_output=True, text=True)
    got = dict(x.split(' ', 1) for x in r.stdout.splitlines())
    want = {
        'sha-empty': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
        'sha-abc': 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad',
        'sha-448': '248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1',
        'sha-million': 'cdc76e5c9914fb9281a1c7e284d73e67f1809a48a497200e046d39ccc7112cd0',
        'pbkdf2-1': '120fb6cffcf8b32c43e7225256c4f837a86548c92ccc35480805987cb70be17b',
        'pbkdf2-4096': 'c5e478d59288c841aa530db6845c4c8d962893a001ce4e11a4963873aa98134a',
        'pbkdf2-long': '348c89dbcbd32b2f32d814b8116e84cf2b17347ebc1800181c4e2a1fb8dd53e1',
        'none': '0', 'waits': '0 0 0 0 30 60 300 900 900 900',
    }
    names = ('create exists wrong right code-same-key code-not-password not-in-the-files two-copies change old-code-kept '
             'new-code names failed-write after-failed remove pass-none pass-once pass-damaged exam-record').split()
    want.update({n: '1' for n in names})
    for n, w in want.items():
        case('core/' + n, got.get(n) == w, got.get(n))
    os_img = os.environ.get('CG100_OS', os.path.join(HERE, '..', 'sim', 'os-2.20.bin'))
    if os.path.exists(os_img) and open(os_img, 'rb').read()[0x20020:0x2002A] == b'02.20.0000':
        with tempfile.TemporaryDirectory() as d:
            exe = os.path.join(d, 'lockhook')
            subprocess.run(['gcc', '-w', '-O1', '-DHOOK_HOST', '-DM2_HOST', '-I../src', '-o', exe, '../hook/offhook.c',
                            'lockhook.c', '-lm'], cwd=HERE, check=True)
            run = lambda a: subprocess.run([exe, os_img, '0x0220'] + a.split(), capture_output=True, text=True).stdout.split()
            case('hook/restart-to-home', run('0 0x102') == ['1', '1', 'ffffffff', '8c073514'], run('0 0x102'))
            case('hook/exam-mode-no-restart', run('1 0x102')[1:3] == ['0', '00000001'], run('1 0x102'))
            case('hook/start-off', run('0 2')[1:3] == ['0', '00000001'], run('0 2'))
            case('hook/another-poweroff', run('0 0x102 0x306F90')[1:3] == ['0', '00000001'])
            case('hook/another-getter', run('0 0x102 0x306BDC')[1:3] == ['1', '00000001'])
    else:
        print('skip hook: CG100_OS is not a 02.20 image')
    case('core/clean', r.returncode == 0 and not r.stderr, r.stderr)


def screens(base):
    def fresh(name, src=None):
        p = os.path.join(base, name)
        shutil.copytree(src, p) if src else os.mkdir(p)
        return p

    # --- no password: as before
    s = fresh('none')
    r = Run(s, '')
    case('none/home', r.rc == 0 and 'Locked' not in r.err and 'LINK open' in r.err, r.err)
    r = Run(s, 'SHIFT AC ON')
    case('none/off-on', r.rc == 0 and 'Locked' not in r.err and 'POWER ON' in r.err, r.err)
    case('none/no-files', not [f for f in os.listdir(s) if f.startswith('CG100P.L')], os.listdir(s))

    # --- making one
    s = fresh('lock')
    r = Run(s, PAGE + 'OK', app='sys')
    case('make/kinds', r.has('Create Password', '4 digits', '6 digits', '8 digits', 'Custom (letters and digits)'), r.last())
    r = Run(s, PAGE + 'OK 2 1 2 3 4 5 6 1 2 3 4 5 7', app='sys')
    case('make/not-the-same', r.has('They were not the same. Try again.') and not os.path.exists(s + '/CG100P.LCK'), r.last())
    r = Run(s, PAGE + 'OK 2 1 2 3 BACK', app='sys')
    case('make/back', r.has('Password & Username', 'None'), r.last())
    r = Run(s, PAGE + 'OK 4 ALPHA ALPHA 1 2 3 EXE', app='sys')
    case('make/custom-too-short', r.has('At least 4 letters or digits'), r.last())
    r, code = make(s, names='DOWN MUL ALPHA XTT 7 DOWN SQRT DOWN ')
    case('make/done', r.has('Password & Username', 'On', 'Sam', ' c\n') and len(code) == 23, r.last())
    case('make/pages', 'I wrote it down' in r.err and 'Start in CG100+ is now on' in r.err, r.err)
    f = {n: open(os.path.join(s, n), 'rb').read() for n in ('CG100P.LCK', 'CG100P.LC2')}
    case('make/files', f['CG100P.LCK'] == f['CG100P.LC2'] and len(f['CG100P.LCK']) == 256 and b'123456' not in f['CG100P.LCK'])
    start = open(s + '/CUSTART.BIN', 'rb').read()
    case('make/starts-in-cg100', start[:16] == b'CUSTART1CGOS.g3a', start)
    r2 = fresh('twice')
    _, code2 = make(r2)
    case('make/code-is-new', code2 and code2 != code, code2)

    # --- at a start (each run is one)
    def lock(keys, name=None, src=s, **env):
        return Run(fresh(name, src) if name else src, keys, **env)
    r = lock('', 'st0', SIM_POWERON='1')
    case('start/asks', r.has('Locked', 'Sam', 'Enter password', 'ID: A1B2C3D4', 'TOOLS: Forgot?') and 'LINK open' not in r.err
         and 'CHORD 0' in r.err and 'CHORD 1' not in r.err, r.err)
    r = lock('', 'pass1', SIM_LOCKPASS='1')
    case('pass/from-eactivity', 'Locked' not in r.err and r.open() and 'LINK open' in r.err, r.err)
    r = lock('SHIFT AC ON', 'pass2', SIM_LOCKPASS='1')
    case('pass/asked-after-an-off', r.has('Locked', 'Enter password'), r.err)
    # the loader's "started at power-on" is still set when eActivity ends: that is no reason to ask
    r = lock('', 'pass3', SIM_LOCKPASS='1', SIM_POWERON='1')
    case('pass/after-a-power-on-too', 'Locked' not in r.err and r.open(), r.err)
    r = lock('PAUSE=5000 1', 'usb1', SIM_USB_AT='1000')
    case('start/no-usb-box', 'Locked' in r.err and 'Select Connection Mode' not in r.err, r.err)
    r = lock('1 2 3 4 5 6 PAUSE=5000 DOWN', 'usb2', SIM_USB_AT='1000')
    # (once open it is HOME's own, as Casio's HOME has it: V200KINFIX. Never before)
    before, _, after = r.err.partition('CHORD 1')
    case('start/usb-box-only-once-open', r.open() and 'Select Connection Mode' in after and 'Select Connection Mode' not in before, r.err)
    r = lock('1 2 3 4 5 6', 'st1')
    case('start/opens', 'Checking...' in r.err and r.open() and 'LINK open' in r.err
         and 'CHORD 1' in r.err, r.last())
    r = lock('1 2 3 4 5 7', 'st2')
    case('start/wrong', r.has('Locked', 'Wrong password. 4 tries left.'), r.last())
    for keys in ('HOME', 'BACK', 'OK', 'EXE', 'SETTINGS', 'CATALOG', 'SHIFT 0', 'SHIFT HOME', 'VARIABLE', 'SHIFT EXP10', 'ALPHA',
                 'AC', 'DEL', '1 2 3 HOME', 'SHIFT 0 1', 'TOOLS BACK', 'TOOLS HOME', 'ON', 'UP DOWN LEFT RIGHT'):
        r = lock(keys, 'way ' + keys)
        case('start/no-way-round/' + keys.replace(' ', '-'), r.has('Locked') and 'LINK open' not in r.err, r.last())
    r = lock('1 2 DEL 2 3 4 5 AC 1 2 3 4 5 6', 'st3')
    case('start/del-ac', r.open(), r.last())
    r = lock('SHIFT 1 2 3 4 5 6', 'st4')
    case('start/shift-does-not-matter', r.open(), r.last())

    # --- OFF and ON
    un = '1 2 3 4 5 6 '
    r = lock(un + '1 1 PLUS 2 SHIFT AC', 'off0')
    case('off/link-closed-first', r.err.rfind('LINK closed') > r.err.rfind('LINK open') and r.err.rfind('LINK closed') < r.err.rfind('POWER OFF'), r.err)
    r = lock(un + '1 1 PLUS 2 SHIFT AC ON', 'off1')
    case('off/asks', r.has('Locked', 'Enter password') and 'LINK open' not in r.err.split('POWER ON')[-1], r.last())
    r = lock(un + '1 1 PLUS 2 SHIFT AC ON ' + un + 'EXE', 'off2')
    q = lock(un + '1 1 PLUS 2 EXE', 'off3')
    case('off/same-work-back', r.ppm == q.ppm and r.rc == 0 and 'LINK open' in r.err.split('POWER ON')[-1], r.last())
    # the app's own SHIFT is off again: the next key is itself (7 would be SHIFT 7, pi) and the arrow is gone
    r, q = lock(un + '1 1 PLUS 2 SHIFT AC ON ' + un, 'offs1'), lock(un + '1 1 PLUS 2', 'offs2')
    case('off/no-shift-arrow-in-an-app', r.open() and r.ppm == q.ppm, 'Calculate after unlocking differs')
    r, q = lock(un + '1 1 PLUS SHIFT AC ON ' + un + '7 EXE', 'offs3'), lock(un + '1 1 PLUS 7 EXE', 'offs4')
    case('off/next-key-is-not-shifted', r.open() and r.ppm == q.ppm, r.last())
    r, q = lock(un + 'SHIFT AC ON ' + un, 'off8'), lock(un, 'off9')
    case('off/no-shift-arrow-left', r.open() and r.ppm == q.ppm, 'HOME after unlocking differs')
    r = lock(un + '1 1 PLUS 2 SHIFT AC ON 1 2 SHIFT AC ON ' + un, 'off4')
    case('off/twice', r.open(), r.last())
    r = lock(un + '1 1 PLUS 2 PAUSE=700000 ON', 'off5')
    case('off/auto', r.has('Locked') and 'POWER OFF' in r.err, r.err)
    # Auto Power Off's own times (powertime.c): 1 Min., and an off put back while a computer talks over the cable
    one = un + 'TAN DOWN DOWN DOWN DOWN DOWN OK OK 1 HOME 1 1 PLUS 2 '
    r = lock(one + 'PAUSE=60000 ON', 'off10')
    case('off/auto-1-min', r.has('Locked', 'Enter password') and r.err.count('POWER OFF') == 1, r.last())
    r = lock(one + 'PAUSE=60000 ON 6 5 4 3 2 1', 'off11')
    case('off/auto-1-min-wrong-password', r.has('Locked') and not r.open(), r.last())
    r, q = lock(one + 'PAUSE=60000 ON ' + un + 'EXE', 'off12'), lock(one + 'EXE', 'off13')
    case('off/auto-1-min-same-work-back', r.open() and r.ppm == q.ppm, r.last())
    r = lock(one + 'PAUSE=200000 ON', 'off14', SIM_LINKBUSY='150000', SIM_PAUSELOG='1')
    m = re.search(r'POWER OFF at (\d+)', r.err)
    case('off/auto-put-back-by-a-computer', r.has('Locked', 'Enter password') and m and 150000 <= int(m[1]) <= 151000, (m and m[1], r.last()))
    r = lock(un + 'TAN DOWN DOWN DOWN DOWN DOWN OK OK 1 SHIFT AC ON PAUSE=61000', 'off15')
    case('off/auto-1-min-at-the-lock-screen', not r.open() and r.err.count('POWER OFF') == 2, r.err[-300:])
    r = lock('', src=base + '/off10', SIM_POWERON='1')         # (the same store after CG100+ was left or the OS restarted)
    case('off/auto-1-min-then-a-start', r.has('Locked', 'Enter password'), r.last())
    r = lock('PAUSE=61000', 'off6')
    case('off/lock-screen-turns-off', 'POWER OFF' in r.err, r.err)
    r = lock('1 2 SHIFT AC ON', 'off7')
    case('off/at-lock-screen', r.has('Locked'), r.last())
    for eff, name in ((1, 'cg100'), (2, 'casio'), (0, 'off')):
        d = fresh('frame%d' % eff, s)
        fr = os.path.join(base, 'frames%d' % eff)
        os.mkdir(fr)
        if eff != 1:
            Run(d, 'DOWN ' * 4 + 'OK DOWN DOWN DOWN OK DOWN%s OK' % (' DOWN' if eff == 0 else ''), app='sys')
        r = Run(d, un + '1 1 PLUS 2 SHIFT AC ON', SIM_FRAMELOG='1', SIM_FRAMEDIR=fr)
        names = sorted(os.listdir(fr))
        k = [i for i, n in enumerate(names) if 'os-off' in n][-1]
        after = [n.split('-', 1)[1][:-4] for n in names[k + 1:]]
        case('off/first-thing-drawn/' + name, r.has('Locked') and after[-1] == 'cg-wake', (after, r.last()))
        wake = open(os.path.join(fr, names[-1]), 'rb').read()
        t = Run(fresh('shot%d' % eff, s), '')
        case('off/wake-is-the-lock/' + name, len(set(wake[15:])) > 8 and r.ppm == t.ppm, 'the lock screens differ')
        if eff != 2:        # the OS puts its own copy of the screen back at ON: black, not the work
            p = [n for n in names[k:] if 'os-putdisp' in n]
            case('off/nothing-of-the-work/' + name, p and not any(open(os.path.join(fr, p[0]), 'rb').read()[15:]), p)
    r = lock('1 2 3 4 5 6 1 1 PLUS 2 SHIFT AC ON', 'res0')
    r = lock('SHIFT AC', src=base + '/res0')           # off at the lock screen after a restart
    r = lock(un, src=base + '/res0')
    n = fresh('res1')
    Run(n, '1 1 PLUS 2 SHIFT AC ON')
    Run(n, 'SHIFT AC')
    q = Run(n, '')
    case('off/opens-the-same-app', r.open() and r.ppm == q.ppm, r.last())

    # --- too many wrong ones
    bad = '1 1 1 1 1 1 '
    r = lock(bad * 5, 'w5')
    case('wait/after-5', r.has('Too many wrong passwords', 'Wait 0:30'), r.last())
    r = lock(un, src=base + '/w5')
    case('wait/restart-does-not-clear', r.has('Wait 0:30'), r.last())
    r = lock('PAUSE=10000', src=base + '/w5')
    case('wait/counts-down', r.has('Wait 0:20'), r.last())
    r = lock('PAUSE=31000 ' + bad, 'w6', src=base + '/w5')
    case('wait/then-a-minute', r.has('Wait 1:00'), r.last())
    r = lock('TOOLS 1 2 3', 'w7', src=base + '/w5')
    case('wait/code-waits-too', r.has('Recovery Code', 'Too many wrong passwords'), r.last())
    r = lock('PAUSE=31000 ' + un, src=base + '/w5')
    case('wait/right-after-it', r.open(), r.last())
    r = lock(bad * 4, src=base + '/w5')
    case('wait/count-back-to-0', r.has('Wrong password. 1 try left.'), r.last())

    # --- the recovery code
    r = lock('TOOLS', 'c0')
    case('code/page', r.has('Recovery Code', 'Type the 12 digits from your paper', 'Then you choose a new password.'), r.last())
    r = lock('TOOLS ' + ' '.join('000000000000'), 'c1')
    case('code/wrong', r.has('Wrong code. 4 tries left.'), r.last())
    r = lock('TOOLS ' + code + ' 1 9 8 7 6 9 8 7 6 OK', 'c2')
    case('code/new-password', r.rc == 0 and 'Password changed' in r.err and 'Locked' not in r.last(), r.err)
    r = lock('9 8 7 6', src=base + '/c2')
    case('code/new-one-opens', r.open(), r.last())
    r = lock('TOOLS ' + code + ' BACK', 'c3')
    case('code/back-keeps-the-old', r.open(), r.last())
    r = lock(un, src=base + '/c3')
    case('code/old-one-opens', r.open(), r.last())

    # --- the page with a password
    r = lock(PAGE + 'DOWN XTT', 'p0', app='sys')
    case('page/names-ask-first', r.has('Enter password'), r.last())
    r = lock(PAGE + 'DOWN XTT BACK BACK', src=base + '/p0', app='sys')
    r = lock(PAGE + 'DOWN XTT ' + un + 'XTT BACK', src=base + '/p0', app='sys')
    r = lock('', src=base + '/p0')
    case('page/name-changed', r.has('SamA') and 'changed outside' not in r.err, r.last())
    r = lock(PAGE + 'OK 1 ' + un + '1 4 3 2 1 4 3 2 1 OK', 'p1', app='sys')
    r = lock('4 3 2 1', src=base + '/p1')
    case('page/change', r.open(), r.last())
    r = lock(PAGE + 'OK 2 ' + un, 'p2', app='sys')
    m = re.search(CODE, r.err)
    r = lock('TOOLS ' + code, 'p2b', src=base + '/p2')
    q = lock('TOOLS ' + (' '.join(''.join(m.groups())) if m else '') + ' BACK', src=base + '/p2')
    case('page/new-code', m and 'Wrong code' in r.last() and q.open(), r.last())
    r = lock(PAGE + 'OK 3 ' + un, 'p3', app='sys')
    case('page/delete-asks', r.has('Delete the password?', 'Delete', 'Cancel') or 'Delete' in r.last(), r.last())
    r = lock(PAGE + 'OK 3 ' + un + '2', 'p4', app='sys')
    case('page/delete-cancel', os.path.exists(base + '/p4/CG100P.LCK'))
    r = lock(PAGE + 'OK 3 ' + un + '1 OK', 'p5', app='sys')
    case('page/delete', r.has('None', 'Sam') and not [f for f in os.listdir(base + '/p5') if f.startswith('CG100P.L')], r.last())
    r = lock('', src=base + '/p5')
    case('page/deleted-does-not-ask', 'Locked' not in r.err and r.rc == 0, r.last())
    r = lock(PAGE + 'OK 1 SHIFT AC ON ' + un + un, 'p6', app='sys')
    case('page/off-at-its-question', r.open(), r.last())
    d = fresh('custom')
    make(d, pw='XTT ALPHA FRAC ALPHA 1 2 DOT EXE', kind='4')        # aB12
    r = lock('XTT ALPHA FRAC ALPHA 1 2 EXE', 'cu1', src=d)
    case('custom/opens', r.open(), r.last())
    r = lock('XTT FRAC ALPHA ALPHA 1 2 EXE', 'cu2', src=d)
    case('custom/case-counts', r.has('Wrong password'), r.last())
    r = lock('XTT ALPHA FRAC', 'cu3', src=d)
    case('custom/stars', r.has('**', 'ALPHA: ABC') and 'aB' not in r.last(), r.last())

    # --- the files
    def edit(name, *changes):
        d = fresh(name, s)
        for file, at, b in changes:
            p = os.path.join(d, file)
            x = bytearray(open(p, 'rb').read())
            x[at:at + len(b)] = b
            open(p, 'wb').write(x)
        return d
    for file in ('CG100P.LCK', 'CG100P.LC2'):
        d = edit('dam ' + file, (file, 40, b'\0\1\2\3'))
        r = Run(d, un)
        case('file/one-copy-damaged/' + file, 'Locked' in r.err and r.open() and 'damaged' not in r.err, r.last())
        d = fresh('gone ' + file, s)
        os.remove(os.path.join(d, file))
        r = Run(d, '')
        case('file/one-copy-gone/' + file, r.has('Locked'), r.last())
    d = edit('dam both', ('CG100P.LCK', 40, b'\0\1\2\3'), ('CG100P.LC2', 40, b'\0\1\2\3'))
    r = Run(d, '')
    case('file/both-damaged', r.has('damaged, so the lock is'), r.last())
    r = Run(d, '')
    case('file/said-once', 'damaged' not in r.err and 'Locked' not in r.err, r.last())
    import hashlib
    x = bytearray(f['CG100P.LCK'])
    x[176:176 + 20] = b'Thief'.ljust(20, b'\0')
    x[254:256] = hashlib.sha256(bytes(x[:254])).digest()[:2]
    d = edit('thief', ('CG100P.LCK', 0, bytes(x)), ('CG100P.LC2', 0, bytes(x)))
    r = Run(d, un)
    case('file/edited-name-is-said', r.has('The username was changed', 'outside CG100+.'), r.last())

    # --- Exam Mode, the extras off, the start setting
    r = lock('', 'ex0', SIM_INEXAM='1', SIM_POWERON='1')
    case('exam/steps-aside', 'LEAVE exam mode' in r.err and 'Locked' not in r.err, r.err)
    r = lock('SHIFT AC ON', 'ex1', SIM_INEXAM='1')
    case('exam/on-does-not-ask', 'Locked' not in r.err and r.rc == 0, r.err)
    r = lock('', 'va0', SIM_VANILLA='1')
    case('extras-off/asks', r.has('Locked'), r.last())
    r = lock(un, src=base + '/va0', SIM_VANILLA='1')
    case('extras-off/start-stays-on', os.path.exists(base + '/va0/CUSTART.BIN'))
    r = lock(CASIO + 'XTT', 'va1', app='sys', SIM_VANILLA='1')
    case('extras-off/names-ask', r.has('Enter password'), r.last())
    r = lock(CASIO, 'va2', app='sys', SIM_VANILLA='1')
    case('extras-off/casios-page', r.has('User Name', 'Organization', 'Sam'), r.last())
    r = lock(un + '1 1 PLUS 2 SHIFT AC ON', 'va3', SIM_VANILLA='1')
    case('extras-off/on-asks', r.has('Locked'), r.last())
    r = lock('DOWN ' * 5 + 'OK ' + 'DOWN ' * 3 + 'OK 2', 'cg0', app='sys')
    case('start-setting/stays-on', r.has('The password needs this.'), r.last())
    # --- the hooks' file: every off outside CG100+ restarts the OS, with Casio's own off (its lists are kept)
    for van in ({}, {'SIM_VANILLA': '1'}):
        d = fresh('hk%d' % len(van), s)
        r = Run(d, un, SIM_OSHOOK='3', **van)
        x = open(d + '/CUHOOKS.BIN', 'rb').read()
        case('hooks-file/' + ('extras-off' if van else 'casios-off'), x[:8] == b'CUHF\0\1\0\2' and x[88:92] == b'\0\0\1\2', x[:92])
    r = lock(PAGE + 'OK 3 ' + un + '1 OK', 'hk9', app='sys', SIM_OSHOOK='3')
    x = open(base + '/hk9/CUHOOKS.BIN', 'rb').read()
    case('hooks-file/after-deleting', x[88:92] == b'\0\0\1\1', x[:92])
    # --- the Memory app leaves the two files alone
    names = sorted(f for f in os.listdir(s))
    for f, stays in (('CG100P.LCK', True), ('CG100P.LC2', True), ('CUSTART.BIN', True), ('CG100P.CFG', False)):
        r = lock('NEXTTAB ' + 'DOWN ' * names.index(f) + 'TOOLS 4 1', 'mem ' + f, app='memory', SIM_VANILLA='1')
        case('memory/extras-off/' + f, r.rc == 0 and os.path.exists(os.path.join(base, 'mem ' + f, f)) == stays, r.last())
        # with the + on it is explorer.c's list, which leaves every file of CG100+'s own alone (memfilestest.py)
        r = lock('NEXTTAB ' + 'DOWN ' * sorted(names, key=str.lower).index(f) + 'TOOLS 7', 'memx ' + f, app='memory')
        case('memory/' + f, r.rc == 0 and os.path.exists(os.path.join(base, 'memx ' + f, f))
             and (r.has('Delete the password in', 'System first.') if stays else r.has('Protected file')), r.last())
    # --- the last screen kept for a start at ON (keepscr.c; not in the simulator): never with a password
    kw = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../src/keywait.c')).read()
    case('off/no-picture-kept', kw.count('keep_screen(') == 1 and '!lock_exists()) keep_screen(' in kw
         and 'os_hw_wake = locked ? lock_wake :' in kw and 'wake_ready = !locked && ' in kw, 'keywait.c')
    # --- a test build's way out (LOCK_TEST_BUILD) is not in this one
    r = lock('TOOLS 2', 'tb0')
    case('no-way-out/at-a-start', 'LEAVE picked' not in r.err and 'Casio HOME' not in r.err and r.has('Recovery Code'), r.err)
    r = lock(un + 'SHIFT AC ON TOOLS', 'tb1')
    case('no-way-out/after-on', r.has('Recovery Code') and 'Casio HOME' not in r.err, r.last())


def main():
    if '--core' not in sys.argv:
        with tempfile.TemporaryDirectory() as base:
            screens(base)
    core()
    print('locktest: passed %d of %d' % (passed, total))
    sys.exit(passed != total)


main()
