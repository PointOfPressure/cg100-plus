#!/usr/bin/env python3
"""V210PACK: the packed CGOS.g3a (cgos/stub, tools/packcore.py) in the emulated calculator, with Casio's OS 02.20 and the loaders people have:
1. every loader     it starts, and HOME is the unpacked add-in's to the pixel
2. a bad file       one bit of the stub or of a block changed, or cut off anywhere: its message, never a crash; AC goes back, and the good file
                    then starts
3. the time         from EXE to HOME's first wait for a key: at most 50 ms after the unpacked one with the emulator's own storage, and sooner with
                    a storage as slow as was measured on a calculator (18 Dec)
4. opened ahead     HOME opens Casio's apps' files while it waits (parts_ahead, src/parts.c): all of them within 1.5 s, HOME stays as it
                    is, and a key pressed in the middle of it is taken (partstest.py: with little memory)
5. no loader       (V210CUBIN) started by something that isn't one, or can't do what CG100+ needs: its page, and any key goes back. The made-up
                    ones are our own loader with a word changed: what an add-in's code sees is the same
packcoretest.py is about the file itself, on any PC. PRIVATE: the states and Casio's frames stay in out/.
    tests/packcoreemutest.py [-v]       Prints 'passed N of M'."""
import glob, os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('CG_V200ANIM_WORK', os.path.join(HERE, 'out', 'packcoreemu'))
sys.path[:0] = [HERE, os.path.join(HERE, '../tools')]
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
import emustore, packcore
import v200animemu as A
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

W, H = A.WORK, os.path.expanduser('~/dev/')
UNPACKED = os.path.join(HERE, '../build-cg/CGOS.g3a')
LOADERS = {'0.5.15': 'cg100/handoff/flash3-test/mpm-0.5.15-backup.bin', 'with flash': 'cu-loader-flash3/build/mpm.bin', '1.0.0': 'cu-loader-v1release/build/mpm.bin',
           '1.0.3': 'cu-loader-v103power/build/mpm.bin', '2.0.0': 'cu-loader-v200core/build/mpm.bin', 'gint-cu': 'cu-loader-v200gint/build/mpm.bin',
           '2.1.0': 'cu-loader-v210cubin/build/cu.bin'}
# (V210CUBIN: each loader that ever came with the installer, from its history: a folder of them, on the maintainer's PC only)
LOADERS.update((os.path.basename(p)[:6], os.path.relpath(p, H)) for p in sorted(glob.glob(H + 'cg100/v210cubin/loaders/*.bin')))
miss = A.missing() + [p for p in (UNPACKED, *(H + p for p in LOADERS.values())) if not os.path.exists(p)]
if miss:
    print('not run: missing', *miss)
    sys.exit(1)
A.build()
good, raw = open(A.E.NORMAL, 'rb').read(), open(UNPACKED, 'rb').read()
if packcore.unpack(good) != raw:
    print('not run: CGOS.g3a is not build-cg/CGOS.g3a packed: ./build.sh cgos')
    sys.exit(1)
def pic(n):
    p = os.path.join(W, n + '.png')
    return np.array(Image.open(p).convert('RGB')) if os.path.exists(p) else np.zeros((1, 1, 3), 'uint8')
def panel(n):
    p = os.path.join(W, n + '.png')
    if os.path.exists(p): os.remove(p)
    return 'panel=' + p
def same(a, b, top=0): return pic(a).shape == pic(b).shape != (1, 1, 3) and (pic(a)[top:] == pic(b)[top:]).all()
def sym(n):
    try: return '%x' % A.sym(n)
    except KeyError: return '%x' % max(v for k, v in A._sym[A.ELF].items() if k.startswith(n + '.'))
C = A.cfg('home', {'BOARD': 0, 'HOMEQ': 1})
CFG = 'put=%s:CG100P.CFG' % C
RAW = 'put=%s:CGOS.g3a' % UNPACKED
ex = ThreadPoolExecutor(int(os.environ.get('CG_PACK_JOBS', '4')))

#--- 1. the loaders
states = dict(zip(LOADERS, ex.map(lambda p: emustore.stored(A.E.NORMAL, loader=H + p), LOADERS.values())))
def start(a):
    l, how = a
    return A.drv('load=' + states[l], 'wait=1000', CFG, RAW if how == 'raw' else '', 'launch=CGOS.g3a', 'wait=2500', panel('l-%s-%s' % (l, how)), 'press=1', 'wait=1500', 'press=7', 'wait=500', 'press=EXE', 'wait=800',
                 panel('l-%s-%s-calc' % (l, how)))
jobs = [(l, h) for l in LOADERS for h in ('packed', 'raw')]
for (l, h), o in zip(jobs, ex.map(start, jobs)):
    check('loader %s, %s: starts' % (l, h), emustore.STARTED in o and 'FAULT' not in o, o[-300:])
for l in LOADERS:
    check('loader %s: HOME as unpacked' % l, same('l-%s-packed' % l, 'l-%s-raw' % l) and same('l-%s-packed' % l, 'l-1.0.0-raw', 24))
    check('loader %s: a sum as unpacked' % l, same('l-%s-packed-calc' % l, 'l-%s-raw-calc' % l) and not same('l-%s-packed-calc' % l, 'l-%s-packed' % l))

#--- 2. a bad file
HEAD, blocks = packcore.HEADER, packcore.blocks_of(good)
stub = packcore.head_of(good)[2]
def flip(at): return good[:at] + bytes([good[at] ^ 0x10]) + good[at + 1:]
def at(i, part=.5): return HEAD + blocks[i][0] + int(blocks[i][1] * part)
BAD = {'a bit of the stub': flip(HEAD + stub - 300), 'a bit of the first block': flip(at(0)), 'a bit of one in the middle': flip(at(len(blocks) // 2)), 'a bit of the last': flip(at(-1, .99)),
       'the last 64 KB gone': good[:-65536], 'half of it': good[:len(good) // 2 & ~3], 'its last page gone': good[:-4096], 'only the stub': good[:HEAD + stub],
       'zeros from the middle on': good[:len(good) // 2] + bytes(len(good) - len(good) // 2), 'a page of another file': good[:600000] + good[300000:304096] + good[604096:]}
def bad(n):
    f = os.path.join(W, 'bad-%s.g3a' % n.replace(' ', '-'))
    open(f, 'wb').write(BAD[n])
    k = 'b-' + n.replace(' ', '-')
    return A.drv('load=' + states['1.0.0'], 'wait=1000', CFG, 'put=%s:CGOS.g3a' % f, 'launch=CGOS.g3a', 'wait=1500', panel(k), 'press=AC', 'wait=2500', panel(k + '-ac'), 'home',
                 'press=HOME', 'wait=1500', 'put=%s:CGOS.g3a' % A.E.NORMAL, 'launch=CGOS.g3a', 'wait=2500', panel(k + '-again'))
def shown(lines):
    w, h, bits = packcore.picture(lines)
    p = np.zeros((224, 396), bool)
    p[(224 - h) // 2:(224 - h) // 2 + h, (396 - w) // 2:(396 - w) // 2 + w] = np.unpackbits(np.frombuffer(bits, 'uint8')).reshape(h, w).astype(bool)
    return p
def is_page(k, want):
    p = pic(k)
    return p.shape == (224, 396, 3) and ((p.min(2) > 200) == want).all() and (p[~want] == 0).all()
want = shown(packcore.MESSAGE)
for n, o in zip(BAD, ex.map(bad, BAD)):
    k = 'b-' + n.replace(' ', '-')
    check(n + ': the message, to the pixel', is_page(k, want), k)
    check(n + ': AC leaves it', 'FAULT' not in o and not same(k, k + '-ac') and pic(k + '-ac').any(), o[-300:])
    check(n + ': the good file then starts', same(k + '-again', 'l-1.0.0-packed', 24), o[-300:])

#--- 3. the time
READS = 'slow=8c7f0d50:8c7f2638'                    # (the loader's own read of the file: 1.0.0's)
def timed(a):
    how, slow = a
    o = A.drv('load=' + states['1.0.0'], 'wait=1000', CFG, RAW if how == 'raw' else '', 'slice=0.1', 'bpt=%s:3' % sym('os_key_wait'), 'bpt=%s:3' % sym('key_wait_timeout'), *([READS, 'readx=20'] if slow else []),
              'press=TOOLS', 'wait=1500', 't0', 'press=EXE', 'wait=6000')
    t = [float(x) for x in re.findall(r'^BP \w+ ([\d.]+) ', ('\n' + o)[('\n' + o).rfind('\nt0\n'):], re.M)]
    return min(t) if t else None
jobs = [(h, s) for s in (0, 1) for h in ('packed', 'raw')]
t = dict(zip(jobs, ex.map(timed, jobs)))
print('HOME waits for a key after: packed %s ms, unpacked %s; slow storage: %s, %s' % tuple(t[j] for j in jobs))
check('HOME, at most 50 ms after the unpacked one', None not in t.values() and t['packed', 0] <= t['raw', 0] + 50, t)
check('with a slow storage it is sooner', None not in t.values() and t['packed', 1] < t['raw', 1], t)

#--- 4. what HOME opens while it waits
packs = [(n, f) for f, names in re.findall(r'(CG\w+\.CGP)=(\S+)', re.search(r'\n  PARTS (.*)', open(os.path.join(HERE, '../CMakeLists.txt')).read())[1]) for n in names.split(',')]
AHEAD = [n for n, f in packs if f in ('CGCASIO.CGP', 'CGAPPS.CGP', 'CGFORMS.CGP') and n != 'fview']       # (the form view is opened with a form: src/parts.c)
DONE = ['peek=%s:4' % sym('late_%s_done' % n) for n, _ in packs]
def opened(o, i=0):
    v = [int(x.replace(' ', ''), 16) for x in re.findall(r'^peek \w+ ((?:\w\w ?)+)', o, re.M)][i * len(packs):(i + 1) * len(packs)]
    return {n for (n, _), x in zip(packs, v) if x}
def begin(*more): return A.drv('load=' + states['1.0.0'], 'wait=1000', CFG, 'press=TOOLS', 'wait=1500', 'press=EXE', *more)
# (HOME waits 0.37 s after EXE, the first block is opened 0.4 s later, the last one is open by 1.1 s)
o = begin('wait=450', panel('a-before'), *DONE, 'wait=1300', *DONE, panel('a-after'), 'heap')
check('ahead: none before HOME has waited', opened(o) == set(), opened(o))
check("ahead: all of Casio's apps and the forms' engine, and nothing else", opened(o, 1) == set(AHEAD) and 'FAULT' not in o, opened(o, 1))
check('ahead: HOME stays as it is', same('a-before', 'a-after'))
WHEN = [700, 760, 800, 840, 880, 920, 960, 1000, 1500]
def key(ms): return begin('wait=%d' % ms, 'down=1', 'wait=60', 'up=1', 'wait=2000', 'press=7', 'wait=600', panel('a-key-%d' % ms))
for ms, o in zip(WHEN, list(ex.map(key, WHEN))): check('ahead: a key after %d ms is taken' % ms, 'FAULT' not in o and same('a-key-%d' % ms, 'a-key-%d' % WHEN[-1]) and not same('a-key-%d' % ms, 'a-after'))

#--- 5. started by something that is no loader for it
def like(name, *changes):
    """our loader with words changed: (what it is, what it becomes, how often it is there)"""
    b = open(H + LOADERS['2.1.0'], 'rb').read()
    for old, new, n in changes:
        if b.count(old) != n: raise RuntimeError('%s: %s is there %d times' % (name, old.hex(), b.count(old)))
        b = b.replace(old, new)
    b = b[:0x40] + bytes(4) + b[0x44:]                                                  # (its sum: tools/sum-loader.py)
    b = b[:0x40] + struct.pack('>I', -sum(struct.unpack('>%dI' % (len(b) // 4), b)) & 0xffffffff) + b[0x44:]
    f = os.path.join(W, 'like-%s.bin' % name.replace(' ', '-'))
    if not os.path.exists(f) or open(f, 'rb').read() != b: open(f, 'wb').write(b)
    return f
SIG, CALL = b'MPM0', bytes.fromhex('410b0009')          # (jsr @r1; nop: start.S calls the add-in with it)
sig_at = open(H + LOADERS['2.1.0'], 'rb').read().index(SIG)
code = open(H + LOADERS['2.1.0'], 'rb').read()[sig_at - 64:sig_at + 4]
call = code[code.rindex(CALL):]                          # from that call to its literal: once in the loader
OTHER = {'the file is mapped where it lies': [(struct.pack('>I', 0x370000), struct.pack('>I', 0x100000), 1)],
         "as Casio's OS calls one": [(call, bytes.fromhex('410be500') + call[4:-4] + struct.pack('>I', 1), 1)],
         'another signature, a wild list': [(call, bytes.fromhex('410be5ff') + call[4:-4] + b'XYZ0', 1)],
         'the signature, no list': [(call, bytes.fromhex('410be500') + call[4:], 1)],
         'the RAM is somewhere else': [(struct.pack('>I', 0x8C200000), struct.pack('>I', 0x8C300000), 2)],
         'only part of it is mapped': [(bytes.fromhex('8837'), bytes.fromhex('8808'), 1)]}
def other(n):
    k = 'o-' + re.sub(r'\W+', '-', n)
    st = emustore.stored(A.E.NORMAL, loader=like(k, *OTHER[n]))
    return A.drv('load=' + st, 'wait=1000', 'press=TOOLS', 'wait=1500', panel(k + '-list'), 'press=HOME', 'wait=1500', 'launch=CGOS.g3a', 'wait=1500', panel(k), 'wait=3000', panel(k + '-later'),
                 'press=EXE', 'wait=1500', panel(k + '-back'), 'press=EXE', 'wait=1500', panel(k + '-again'), 'press=7', 'wait=1500', panel(k + '-back7'))
page = shown(packcore.NEEDS)
for n, o in zip(OTHER, ex.map(other, OTHER)):
    k = 'o-' + re.sub(r'\W+', '-', n)
    check(n + ': the page, to the pixel, and it stays', is_page(k, page) and same(k, k + '-later'), o[-300:])
    check(n + ': EXE leaves it, and does not start it again', 'FAULT' not in o and same(k + '-back', k + '-list'), o[-300:])
    check(n + ': once more, and 7 leaves it', is_page(k + '-again', page) and same(k + '-back7', k + '-list'), o[-300:])
print('packcoreemutest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
