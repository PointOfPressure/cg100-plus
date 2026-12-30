#!/usr/bin/env python3
"""V210PACK: the packed CGOS.g3a (cgos/stub/README.md), on the PC: the stub's unpacker (cgos/stub/unlzw.S), the machine code run here instruction by
instruction, on every kind of token its format has, with each count around where one more word says it, and on every block of this build; what
cgos/tools/packcore.py keeps of the add-in (its name, its icons, the marks that the installer, the rig and the suites look for); that a damaged one
is seen; the message's size. On the emulated calculator: packcoreemutest.py. Prints 'passed N of M'."""
import os, random, re, struct, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..', 'tools'), os.path.join(HERE, '..', '..', 'lib', 'host')]
import scratch                                                  # noqa: F401
import packcore
from unlz import unwords
CG = os.path.join(HERE, '..')
OUT, Z, STACK, CODE = 0x00000000, 0x20000000, 0x40000000, 0x8C200000
M32 = 0xffffffff
s8 = lambda x: x - 256 if x & 128 else x
s32 = lambda x: x - (1 << 32) if x & 0x80000000 else x


def run(code, entry, before, z, room):
    """unlzw(where before ends, z), the bytes from 0 to room may be written: (the bytes unpacked, instructions)"""
    mem = bytearray(before) + bytes(b'\xa5' * (room - len(before)))
    words = struct.unpack('>%dH' % (len(code) // 2), code[:len(code) & ~1])
    r = [0x33330000 + i for i in range(16)]
    r[4], r[5], r[15] = len(before), Z, STACK
    keep = r[8:15]
    stack, t, pc, steps, slot = {}, 0, (entry - CODE) // 2, 0, None

    def w16(a):
        if Z <= a <= Z + len(z) - 2: v = z[a - Z] << 8 | z[a - Z + 1]
        elif 0 <= a <= room - 2: v = mem[a] << 8 | mem[a + 1]
        else: raise IndexError('reads at %#x' % a)
        return (v - 65536 if v & 32768 else v) & M32

    def put(a, v):
        if not len(before) <= a <= room - 2 or a & 1: raise IndexError('writes at %d of %d' % (a, room))
        mem[a], mem[a + 1] = v >> 8 & 255, v & 255
    while True:
        w = words[pc]
        steps += 1
        a, b, i = w >> 8 & 15, w >> 4 & 15, w & 255
        top, low = w >> 12, w & 15
        goto = None
        if top == 6:
            if low == 5: r[a] = w16(r[b]); r[b] += 2
            elif low == 3: r[a] = r[b]
            elif low == 13: r[a] = r[b] & 65535
            elif low == 11: r[a] = -r[b] & M32
            elif low == 6:
                at = r[b]
                r[a] = stack[at] if at in stack else struct.unpack('>I', code[at - CODE:at - CODE + 4])[0]
                if a != b: r[b] = at + 4
            else: raise ValueError('%04x' % w)
        elif top == 2:
            if low == 1: put(r[a], r[b])
            elif low == 9: r[a] &= r[b]
            elif low == 11: r[a] |= r[b]
            elif low == 8: t = r[a] & r[b] == 0
            elif low == 6: r[a] -= 4; stack[r[a]] = r[b]
            else: raise ValueError('%04x' % w)
        elif top == 8 and a == 1: put(r[b] + 2 * low & M32, r[0])
        elif top == 8 and a in (9, 11, 13, 15):
            if t == (a in (9, 13)):
                if a > 11: goto = pc + 2 + s8(i)
                else: pc += 2 + s8(i); continue
            elif a > 11: goto = pc + 2
        elif top == 3 and low == 12: r[a] = r[a] + r[b] & M32
        elif top == 3 and low == 8: r[a] = r[a] - r[b] & M32
        elif top == 7: r[a] = r[a] + s8(i) & M32
        elif top == 14: r[a] = s8(i) & M32
        elif top == 12 and a == 9: r[0] &= i
        elif top == 12 and a == 7: r[0] = CODE + (2 * pc + 4 & ~3) + 4 * i
        elif top == 13: at = (2 * pc + 4 & ~3) + 4 * i; r[a] = struct.unpack('>I', code[at:at + 4])[0]
        elif top == 4:
            if low == 13: n = s32(r[b]); r[a] = r[a] << n & M32 if n >= 0 else r[a] >> (-n & 31)
            elif i == 0x2b: goto = (r[a] - CODE) // 2
            elif i == 0x28: r[a] = r[a] << 16 & M32
            elif i == 0x08: r[a] = r[a] << 2 & M32
            elif i == 0x09: r[a] >>= 2
            elif i == 0x01: t = r[a] & 1; r[a] >>= 1
            elif i == 0x10: r[a] = r[a] - 1 & M32; t = r[a] == 0
            else: raise ValueError('%04x' % w)
        elif top == 10: d = w & 4095; goto = pc + 2 + (d - 4096 if d & 2048 else d)
        elif top == 0 and i == 0x23: goto = pc + 2 + (s32(r[a]) >> 1)
        elif w == 0x000b: goto = 'back'
        elif w != 9: raise ValueError('%04x' % w)
        if slot is not None:
            if slot == 'back':
                if r[8:15] != keep or r[15] != STACK: raise ValueError('registers')
                return bytes(mem[len(before):r[0]]), steps
            pc, slot = slot, None
        else: pc, slot = pc + 1, goto


def token(literals, far_or_near, match):
    """a token and what follows it, as lzwords.c writes them; match None: the end. (literals: bytes, distance in words, words)"""
    n, d = len(literals) // 2, far_or_near
    far = match is not None and d > 1023
    least = 3 if far else 2
    m = 7 if match is None or match >= least + 7 else match - least
    w = struct.pack('>H', far << 15 | min(n, 3) << 13 | m << 10 | (0 if match is None else d >> 16 if far else d))
    if n >= 3: w += struct.pack('>H', n - 3)
    w += literals
    if far: w += struct.pack('>H', d & 65535)
    if m == 7: w += struct.pack('>H', 0 if match is None else match - least - 6)
    return w


def block(job):
    code, entry, before, z, raw = job
    try: got, steps = run(code, entry, before, z, len(before) + len(raw))
    except (IndexError, ValueError, KeyError) as e: return str(e), 0
    return '' if got == raw else 'other bytes', steps


def main():
    passed = total = 0

    def check(name, ok, info=''):
        nonlocal passed, total
        total += 1
        passed += bool(ok)
        if not ok or '-v' in sys.argv: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
    made, linked = CG + '/CGOS.g3a', CG + '/build-cg/CGOS.g3a'
    if not os.path.exists(made) or not os.path.exists(linked): sys.exit('packcoretest: no build: ./build.sh cgos')
    g, raw = open(made, 'rb').read(), open(linked, 'rb').read()
    if not os.path.exists(CG + '/build-cg/stub.elf'): sys.exit('packcoretest: no build with the packed core: ./build.sh cgos')
    code, entry = g[packcore.HEADER:], packcore.symbol(open(CG + '/build-cg/stub.elf', 'rb').read(), '_unlzw')
    code = code[:struct.unpack('>I', code[packcore.head_of(g)[2] - 4:packcore.head_of(g)[2]])[0]] if packcore.head_of(g) else b''         # (up to its table)

    # every kind of token: near and far, 0 to 3 and more literals, each length around where a word more says it
    rnd = random.Random(210)
    before = bytes(rnd.randrange(256) for _ in range(0x48000))
    counts = [0, 1, 2, 3, 4, 7, 10, 11, 12, 18, 19, 20, 300]
    for what, dist, lens in (('near', (1, 2, 3, 7, 8, 9, 1022, 1023), (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 16, 17, 18, 25, 700)),
                             ('far', (1024, 1025, 65535, 65536, 65537, 0x23fff), (3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 17, 18, 19, 26, 900))):
        for n in counts:
            z = b''.join(token(bytes(rnd.randrange(256) for _ in range(2 * n)), o, m) for o in dist for m in lens) + token(b'', 0, None)
            want = unwords(z, before)[len(before):]
            why, steps = block((code, entry, before, z, want))
            size = 2 * len(dist) * (len(lens) * n + sum(lens))
            check('%s matches after %d literals' % (what, n), not why and len(want) == size, (why, len(want), size))
    long = token(before[:2 * 65538], 5, 65535) + token(b'', 0, None)
    want = unwords(long, before)[len(before):]
    check('the longest counts', not block((code, entry, before, long, want))[0] and len(want) == 2 * (65538 + 65535), len(want))

    # this build: each of its blocks by the machine code, and what packcore.py says of it
    h = packcore.head_of(g)
    check('CGOS.g3a is packed', h)
    image, was = packcore.image(g), raw[packcore.HEADER:-4]
    check('it unpacks to the add-in as it was linked', image == was and packcore.unpack(g) == raw, (len(image), len(was)))
    table = packcore.blocks_of(g)
    body = g[packcore.HEADER:]
    B = packcore.BLOCK
    jobs = [(code, entry, was[:i * B], body[at:at + n], was[i * B:(i + 1) * B]) for i, (at, n, s) in enumerate(table)]
    with ProcessPoolExecutor(8) as ex: res = list(ex.map(block, jobs))
    check('every block by the calculator\'s code', not any(why for why, _ in res), [(i, why) for i, (why, _) in enumerate(res) if why][:3])
    each = sum(s for _, s in res) / max(1, len(was))
    check('... in no more than 2.2 instructions a byte', 0 < each <= 2.2, '%.2f' % each)
    bad = 0
    for i, (at, n, s) in enumerate(table):
        b = bytearray(g)
        b[packcore.HEADER + at + (n // 2 & ~1)] ^= 0x10
        try: packcore.unpack(bytes(b))
        except ValueError: bad += 1
    check('one bit of any block is seen', bad == len(table) > 10, (bad, len(table)))
    try: packcore.pack(g)
    except SystemExit as e: check('a packed one is not packed again', 'already' in str(e), e)
    else: check('a packed one is not packed again', False)

    # what others read in the file
    H = packcore.HEADER
    differ = [i for i in range(H) if g[i] != raw[i]]
    check('the header: only its lengths and sums are others', differ and set(differ) <= packcore.FIELDS, [hex(i) for i in differ if i not in packcore.FIELDS][:8])
    check('its length is the file\'s', packcore.signed(g[:H], g[H:-4]) == g)
    for m in packcore.MARKS:
        a, b = re.findall(m, g), re.findall(m, raw)
        # (the first is what everybody reads; the packed bytes may have the beginning of the add-in's own once more, far behind it)
        check('%s: the first is the add-in\'s' % m.decode().split(':')[0].split(' ')[0], a and len(set(b)) == 1 and a[0] == b[0], (a, b))
        check('... in its first 16 KB, where usblink.c looks', re.search(m, g).start() < H + 16384 - 64)
    check('the words of the cable\'s reload', all(w in g for w in (b'putstat', b'restart', b'putb', b'putc', b'pute')))
    check('it is a third smaller at least', len(g) < 0.9 * len(raw), (len(g), len(raw)))
    for what, lines in ('the message', packcore.MESSAGE), ('"CG100+ needs Casio Unlocked"', packcore.NEEDS):
        w, ht, bits = packcore.picture(lines)
        check(what + ' fits the screen', w <= 384 and w % 8 == 0 and ht <= 200 and len(bits) == w // 8 * ht and any(bits), (w, ht))
        # (gint's r61524 and the calculator read it as it lies there: a bit a pixel)
        check('... and is in the stub', struct.pack('>HH', w, ht) + bytes(bits) in code, w)
    check('the stub is under 12 KB', h[2] <= 12 * 1024, h[2])
    print('packcoretest: passed %d of %d' % (passed, total))


if __name__ == '__main__': main()
