#!/usr/bin/env python3
"""V300HEAP: who takes memory, when, and how the heap lies. The two long walks (v210perftest's "every screen, twice", v210animmemtest's) in the
emulated calculator with every request and every free written down (v200snap_emu's heaplog=), and what was there when a large one got nothing.

    tests/heapmap.py mixed still|oled [pad=BYTES]       v210perftest's
    tests/heapmap.py walk light|oled|'dark 1'|'dark 2' [pad=BYTES]   v210animmemtest's
    tests/heapmap.py read LOG                           a log again (each run leaves one: out/heapmap/NAME.log)
  least=BYTES  the requests that got nothing and are shown (131072)     all: each of them, not only those nobody got in the end
pad: a block of so many bytes that is never given back, taken before the walk (v300heaptest.py)"""
import bisect, os, re, subprocess, sys
from collections import Counter, OrderedDict
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', 'heapmap')
# what only passes a request on
THROUGH = {'malloc', 'kmalloc', 'krealloc', 'realloc', 'calloc', 'gint_malloc', 'gint_realloc', 'room_malloc', 'room_realloc', 'first_malloc', 'from', 'part_malloc', 'mem_plain',
           'mem_idle', 'mem_keep', 'ask', 'mem_low', 'mem_like', 'mem_goes', 'mem_stays', 'room', 'room_or_none', 'at_end', 'far_up', 'parts_alloc', 'entry_free', 'parts_make_room', '__malloc', '__realloc', 'elsewhere', 'kmalloc.part'}



def points(least):
    """heaplog='s addresses: the three functions, and the one rts of the two that give something"""
    import struct
    import v210perfemu as Q
    b = open(Q.A.ELF, 'rb').read()
    sh, n = struct.unpack('>I', b[32:36])[0], struct.unpack('>H', b[48:50])[0]
    text = next(t for t in (struct.unpack('>10I', b[sh + 40 * i:sh + 40 * i + 40]) for i in range(n)) if t[3] <= Q.sym('gint_malloc') < t[3] + t[5])
    def end(f):
        a = Q.sym(f)
        return next(a + i for i in range(0, 1024, 2) if b[text[4] + a - text[3] + i:][:2] == b'\0\x0b')
    return 'heaplog=' + ':'.join('%x' % a for a in (Q.sym('gint_malloc'), end('gint_malloc'), Q.sym('gint_free'), Q.sym('gint_realloc'), end('gint_realloc'), least) + ((Q.sym('carve'), end('carve')) if 'carve' in Q.A._sym[Q.A.ELF] else ()))


def pads(n):
    """driver steps: blocks of n bytes that never go, in the big area as low and as high as there is room, and if it is a small one in the first area too"""
    import v210perfemu as Q
    at = Q.sym('key_wait_timeout')
    return ['wait=1500'] + ['call=%x@%x:#%d' % (Q.sym(f), at, n) for f in ('mem_low', 'mem_plain') + (('malloc',) if n <= 12288 else ())] if n else []


def padded(o):
    """where they were put, from the driver's output (0: nowhere)"""
    return [int(x) & 0xffffffff for x in re.findall(r'^call ok (-?\d+)', o, re.M)]


def names():
    import v103perfemu as P
    s = P.symbols()
    ad = [a for a, _ in s]
    def fn(a):
        i = bisect.bisect_right(ad, a) - 1
        return re.sub(r'\.(lto_priv|constprop|isra|part|cold)\b.*|\.\d+$', '', s[i][1].lstrip('_')) if i >= 0 and a - ad[i] < 65536 else '%x' % a
    return fn


def read(log, least=131072, every=False):
    fn = names()
    live, hist, k = {}, [], 0                       # address: (ms, size, who)
    L = [l.split() for l in open(log, encoding='latin1') if re.match(r'H[MFRB] ', l)]
    heaps = Counter(l[2] for l in L if l[0] == 'HM')
    def owner(stack):
        f = [fn(int(a, 16)) for a in stack]
        while len(f) > 1 and f[0] in THROUGH: f.pop(0)
        return ' < '.join(OrderedDict.fromkeys(f[:5]))
    print('%d requests, %d frees; of each area: %s' % (sum(l[0] == 'HM' for l in L), sum(l[0] == 'HF' for l in L), dict(heaps)))
    lens, got = Counter(), Counter()
    i = 0
    while i < len(L):
        l = L[i]
        if l[0] == 'HM':
            size, at = int(l[3]), int(l[4], 16)
            if at: live[at] = (float(l[1]), size, l[6:]); lens[size >= 32768] += 1
            j = i + 1
            while j < len(L) and L[j][0] == 'HB': j += 1
            if not at and size >= least and j > i + 1 and (every or fn(int(l[6], 16)) == 'room_malloc' and not any(fn(int(a, 16)) == 'ask' for a in l[7:9])):      # (who asks for a picture that is only nice to have asks with mem_plain)
                # (was it given later, by a part that was closed? the same size within the next requests)
                n, later = j, False
                for _ in range(400):
                    if n >= len(L): break
                    if L[n][0] == 'HM' and int(L[n][3]) == size and int(L[n][4], 16): later = True; break
                    n += 1
                if every or not later:
                    print('\n%.1f s: %d bytes for %s: %s' % (float(l[1]) / 1000, size, owner(l[6:]), 'nothing at first' if later else 'NOTHING'))
                    show(L[i + 1:j], live, owner, float(l[1]))
            i = j
            continue
        if l[0] == 'HF': live.pop(int(l[3], 16), None)
        elif int(l[5], 16) and l[3] != l[5]: live.setdefault(int(l[5], 16), (float(l[1]), int(l[4]), ['0']))
        elif int(l[5], 16) and int(l[5], 16) in live: a = int(l[5], 16); live[a] = (live[a][0], int(l[4]), live[a][2])
        i += 1
    return live


def show(blocks, live, owner, now):
    small = [0, 0]
    def flush():
        if small[0]: print('            %8d in %d small ones' % (small[1], small[0])); small[:] = [0, 0]
    free = most = 0
    for _, a, n, used in blocks:
        a, n = int(a, 16), int(n)
        if used == '0': free += n; most = max(most, n)
        if n < 1024: small[0] += 1; small[1] += n; continue
        flush()
        t, _, who = live.get(a, (None, 0, None))
        print('   %08x %8d %s' % (a, n, '-' if used == '0' else '%7.1f s old  %s' % ((now - t) / 1000, owner(who)) if t is not None else 'from before'))
    flush()
    print('   %d free, %d of it in one piece' % (free, most))


def main():
    a = [x for x in sys.argv[1:] if '=' not in x]
    opt = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x)
    least = int(opt.get('least', 131072))
    if a[0] == 'read': read(a[1], least, 'all' in a); return
    os.makedirs(OUT, exist_ok=True)
    pad = int(opt.get('pad', 0))
    log = '%s/%s-%s-%d.log' % (OUT, a[0], a[1].replace(' ', ''), pad)
    if a[0] == 'start':                             # what the start takes: an installed CG100+ launched
        import v210perfemu as Q, partfiles
        s = Q.A.installed('heapmap_off', dict(Q.P.SETS[a[1]], CASHOME=1), partfiles.GIAC, tuple(Q.files()), start=False)
        o = Q.A.drv('load=' + s, points(1 << 30), 'launch=CGOS.g3a', 'wait=3000')
    elif a[0] == 'mixed':
        import v210perfemu as Q
        v, o = Q.mixed(Q.state(a[1]), *pads(pad), points(least))
        print('a script had', v[:-1], 'refused', v[-1])
    else:
        import v210animmemtest as W
        o = W.walk(a[1], *pads(pad), points(least), tag='heapmap')
        W.judge(a[1], o, 'heapmap')
        print('passed %d of %d' % (W.passed, W.total))
    open(log, 'w', encoding='latin1').write(o)
    print(log)
    live = read(log, least, 'all' in a)
    if a[0] == 'start':
        fn = names()
        for p, (t, n, who) in sorted(live.items()):
            if n >= 1024: print('   %08x %8d %s' % (p, n, ' < '.join(fn(int(x, 16)) for x in who[:7])))


if __name__ == '__main__': main()
