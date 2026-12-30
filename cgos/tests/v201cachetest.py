#!/usr/bin/env python3
"""v201cachetest: memory that CG100+ writes at a second address has the same bit 12 at both (V201CACHE, lib/codemap.h, CG_PLACE). The OS's
cache flush loses what was written to any other, and no emulator shows it: cgemu has no caches. So the page table itself is read here, on the
calculator build in cgemu: at HOME, after a sum of CAS's with giac, and with other parts opened after that."""
import collections, os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ['CG_V200ANIM_WORK'] = os.path.join(os.environ.get('CG_V200ANIM_WORK') or os.path.join(HERE, 'out'), 'cacheemu')
import partfiles
import v200animemu as A
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1; passed += bool(ok)
    if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
need = A.missing() + [p for p in (partfiles.GIAC_FILE,) if not os.path.exists(p)]
if need: print('needs: %s' % need); sys.exit(1)
A.build()
BASE, WORK = 0x300000, A.WORK
def sym(n):
    try: return A.sym(n)
    except KeyError: return next(v for k, v in A._sym[A.ELF].items() if k.startswith(n + '.'))
def peek(o, a): return bytes.fromhex(re.search(r'^peek %x ((?:\w\w ?)+)' % a, o, re.M)[1].replace(' ', ''))
def table(st):
    o = A.drv('load=' + st, 'peek=%x:4' % sym('g_table'), 'peek=%x:4' % sym('g_pages'))
    t, n = (struct.unpack('>I', peek(o, sym(x)))[0] for x in ('g_table', 'g_pages'))
    o = A.drv('load=' + st, *['peek=%x:1024' % (t + i) for i in range(0, n * 4, 1024)])
    b = b''.join(peek(o, t + i) for i in range(0, n * 4, 1024))
    return struct.unpack('>%dI' % (len(b) // 4), b)[:n]
def places(st):
    """(pages of RAM mapped at a second address, those of them whose bit 12 differs)"""
    T = table(st)
    empty = collections.Counter(T).most_common(1)[0][0] & 0x1FFFFC00       # (the page every address without memory shows: only read)
    ram = [(BASE + (i << 12), p & 0x1FFFFC00) for i, p in enumerate(T) if p & 0x1FFFFC00 >= 0x0C000000 and p & 0x1FFFFC00 != empty]
    return len(ram), ['%x at %x' % x for x in ram if (x[0] ^ x[1]) & 0x1000]
keys = lambda s, w=900: [x for k in s.split() for x in ('press=' + k, 'wait=%d' % w)]
home = A.installed('cache', {'CASHOME': 1}, files=((partfiles.GIAC_FILE, '.CGGIAC.CGP'),))
at = [('HOME', '')] + [('CAS, 9 x 9', 'LEFT LEFT OK 9 MUL 9 EXE'), ('... and again', '9 MUL 9 EXE'), ('... then Python', 'HOME XTT'), ]
# V210PACK: HOME opens Casio's apps ahead, which giac's memory closes again: closed here first, so that the pages after it are the maths' and giac's
A.drv('load=' + home, *['call=%x@%x:#999' % (sym('shut_one'), sym('key_wait_timeout'))] * 14, 'wait=300', 'save=%s/s0.state' % WORK)
home = '%s/s0.state' % WORK
st, was = home, 0
for i, (name, k) in enumerate(at):
    if k:
        to = '%s/s%d.state' % (WORK, i)
        o = A.drv('load=' + st, *keys(k, 1500), 'wait=2500', 'save=' + to)
        check('%s: no fault' % name, 'FAULT' not in o, o[-200:])
        st = to
    n, bad = places(st)
    check('%s: %d pages, every one where the flush finds it' % (name, n), n > 40 and not bad, bad[:6])
    if name == 'CAS, 9 x 9': check('CAS and giac have memory of their own now', n > was, (was, n))
    was = n
print('v201cachetest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
