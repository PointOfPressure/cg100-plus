#!/usr/bin/env python3
"""Do the calls in the built add-in go where a function starts? (The linker's -relax, tried on 23 Dec 2026, sent some a few bytes past it:
the add-in built, and crashed at its start.) Run it after any change to how the code is linked: lib/coldlink.py, the LATE_CODE packs,
the toolchain, the linker's options.
    ./build.sh cgos; tests/latecalltest.py [ADD-IN.packs]      (build-cg/cgos.packs: the add-in with the code of all its packs)
Not in run.sh: that one doesn't need the calculator's build. The other half, that nothing outside a pack holds the address of a
function in it, needs the object files: lib/coldlink.py checks it at every link.
A wrong call it names may be a constant that only looks like one: see what objdump -d has at that address.
Prints 'passed N of M'."""
import bisect, os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
elf = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '../build-cg/cgos.packs')
if not os.path.exists(elf): sys.exit('latecalltest: no %s: ./build.sh cgos first' % elf)
passed = total = 0
packs = []
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok: print('FAIL', name, info)
# the add-in's bytes and functions
f = open(elf, 'rb').read()
shoff, shnum, shstr = struct.unpack_from('>I', f, 32)[0], *struct.unpack_from('>2H', f, 48)
sh = [struct.unpack_from('>10I', f, shoff + 40 * i) for i in range(shnum)]
text = lambda s, o: f[s[4] + o:f.index(b'\0', s[4] + o)].decode()
names = [text(sh[shstr], s[0]) for s in sh]
starts, where = {}, {}
for s in sh:
    if s[1] != 2: continue                                              # (the symbol table)
    for o in range(s[4], s[4] + s[5], 16):
        n, at, size, info, _, x = struct.unpack_from('>3I2BH', f, o)
        if x and x < shnum and sh[x][2] & 4 and at % 2 == 0 and info & 15 in (0, 2):      # in a section with code: functions, and the names in assembler files
            starts.setdefault(x, {})[at] = text(sh[s[6]], n)
            if info & 15 == 2: where.setdefault(x, []).append(at)
known = {a for v in starts.values() for a in v}
code = [(sh[x][3], sh[x][3] + sh[x][5]) for x in starts]

OWN = ('___udivsi3', '___movmem', '___movstr')
GONE = {a for v in starts.values() for a, n in v.items() if re.sub('^__p[tl]', '', n) in ('_nlr_jump', '_abort', '_exit')}       # (they never return: constants may lie right behind)

def calls(x):
    """the calls of a section's functions, following the instructions from each function's first (constants lie between them,
    and right behind a call that never returns: what an instruction loads as a constant is no call)"""
    base, end, off = sh[x][3], sh[x][3] + sh[x][5], sh[x][4]
    first = max([base] + [a for a, n in starts[x].items() if re.fullmatch('_late_\\w+_code', n)])      # (a pack's variables come before its code)
    op = lambda a: struct.unpack_from('>H', f, off + a - base)[0]
    seen, todo, found, table = set(), sorted(where.get(x, [])), [], set()
    while todo:
        a, reg, last = todo.pop(), {}, 0                                 # reg: registers with a constant from the function's table
        while first <= a < end and (a not in seen or last):
            seen.add(a)
            o, d = op(a), last
            h = o >> 12
            n = o >> 8 & 15
            gone = o & 0xF0FF == 0x400B and reg.get(n) in GONE
            if h == 0xB: found.append((a, a + 4 + ((o & 0xFFF ^ 0x800) - 0x800) * 2))                    # bsr
            elif o & 0xF0FF == 0x400B:                                                                  # jsr @Rn
                if n in reg: found.append((a, reg[n]))
                reg = {r: v for r, v in reg.items() if r > 7}
            if h == 0xA: todo.append(a + 4 + ((o & 0xFFF ^ 0x800) - 0x800) * 2)                          # bra
            if o >> 8 in (0x89, 0x8B, 0x8D, 0x8F): todo.append(a + 4 + ((o & 0xFF ^ 0x80) - 0x80) * 2)   # bt, bf
            if h == 0xD:                                                                                # mov.l @(d,PC),Rn
                p = (a & ~3) + 4 + (o & 0xFF) * 4
                table.update((p, p + 2))
                if p + 4 <= end: reg[n] = struct.unpack_from('>I', f, off + p - base)[0]
            elif h == 9: table.add(a + 4 + (o & 0xFF) * 2); reg.pop(n, None)                             # mov.w @(d,PC),Rn
            elif h in (1, 2, 3, 4, 8, 0xB) or o >> 8 == 0xC7: pass
            elif h in (5, 6, 7, 0xE, 0): reg.pop(n, None)
            if d: break                                                 # (the delay slot of the end has been read)
            last = 1 if gone or h == 0xA or o == 0x000B or o == 0x002B or o & 0xF0FF in (0x402B, 0x0023) else 0  # bra, rts, rte, jmp, braf
            a += 2
    # (nor is half of a function's address, in a table whose loads weren't come by: what is behind a switch is not followed)
    whole = lambda a: struct.unpack_from('>I', f, off + (a & ~3) - base)[0]
    return [c for c in found if c[0] not in table and whole(c[0]) not in known]

loaded = [(s[3], s[3] + s[5]) for s in sh if s[3]]
def in_table(x, a):
    """a "call" that is the low half of an address, with an address before it and one behind it: a switch's table, not code
    (three in a row; as instructions their first halves would be mov.w and mul.l on R0, which no compiler writes)"""
    p = a & ~3
    if a == p or p - 4 < sh[x][3] or p + 8 > sh[x][3] + sh[x][5]: return False
    return all(any(lo <= v < hi for lo, hi in loaded) for v in struct.unpack_from('>3I', f, sh[x][4] + p - 4 - sh[x][3]))

for x in sorted(where):
    n, wrong, at = [0, 0], [], sorted(starts[x])
    base, end = sh[x][3], sh[x][3] + sh[x][5]
    for a, to in calls(x):
        if not any(lo <= to < hi for lo, hi in code): continue          # (the OS's functions)
        mine = lambda q: starts[x][at[bisect.bisect_right(at, q) - 1]]
        ok = to in known or base <= to < end and (mine(to) == mine(a) or mine(a) in OWN)      # (OWN: assembler that calls labels of its own, under more names)
        if not ok and in_table(x, a): continue
        n[not ok] += 1
        if not ok: wrong.append('%x in %s calls %x in %s' % (a, mine(a), to, mine(to) if base <= to < end else '?'))
    if n == [0, 0]: continue
    print('%s: %d calls to the start of a function, %d elsewhere' % (names[x], *n))
    check(names[x] + ': every call goes to the start of a function', not wrong, wrong[:8])
    packs.append(names[x])
check('the main code and the packs have been looked at', '.text' in packs and any(n.startswith('.late_') for n in packs), packs)
print('latecalltest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
