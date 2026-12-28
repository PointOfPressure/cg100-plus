#!/usr/bin/env python3
"""Does the Casio Unlocked loader copy CGOS.g3a to RAM? Its rule (cu-loader, src/launch.c): the file without its header (G3A_HEADER) is
at most CODE_MAX bytes. A larger file runs from flash, or an older loader says "It's too big".
On 23 Dec 2026, in the emulated calculator, a file of 3,633,152 bytes started and one of 3,633,153 was refused.
That file is CG100+'s core. Its own limit is lower, on purpose (V200CORE, docs/ARCHITECTURE.md): CORE, 2 MiB. ROM_K, CI and the documents have to
say the same.
    tests/loadertest.py [ADD-IN.g3a]        CU_LOADER=a cu-loader checkout (../../../cu-loader, ~/dev/cu-loader): its numbers are compared too
Prints 'passed N of M'."""
import os, re, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import packcore
g3a = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None
os.chdir(os.path.dirname(os.path.abspath(__file__)))
g3a = g3a or '../CGOS.g3a'
G3A_HEADER, CODE_MAX = 0x7000, 0x370000
MOST = G3A_HEADER + CODE_MAX
CORE = 2 << 20
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok: print('FAIL', name, info)
read = lambda p: open(p, encoding='utf-8').read()
copied = lambda size: size - G3A_HEADER <= CODE_MAX              # (launch.c: size -= G3A_HEADER; if(size > CODE_MAX) from flash)
check('the most is 3,633,152 bytes', copied(MOST) and not copied(MOST + 1) and MOST == 3633152 == 3548 << 10, MOST)
if os.path.exists(g3a):
    b = open(g3a, 'rb').read()
    check('CGOS.g3a: the loader copies it to RAM', copied(len(b)), '%d bytes, %d too many' % (len(b), len(b) - MOST))
    check('CGOS.g3a: header, image, 4 bytes of checksum', struct.unpack('>I', b[0x2e:0x32])[0] + G3A_HEADER + 4 == len(b) and b[-4:] == b[0x20:0x24], len(b))
    check('CGOS.g3a: under the core\'s own limit', len(b) <= CORE, '%d bytes, %d too many: docs/ARCHITECTURE.md, "how to add one"' % (len(b), len(b) - CORE))
    # V210PACK: what it is once it has unpacked itself lies where a file of that size would (cgos/stub): the same limits
    w = packcore.unpack(b)
    check('unpacked: the loader would copy it to RAM', copied(len(w)), len(w))
    check('unpacked: under the core\'s own limit', len(w) <= CORE, '%d bytes, %d too many: docs/ARCHITECTURE.md, "how to add one"' % (len(w), len(w) - CORE))
    print('CGOS.g3a: %d bytes, %d unpacked, %d left of the core\'s limit' % (len(b), len(w), CORE - len(w)))
else: print('no CGOS.g3a: ./build.sh cgos')
# V200BATCH: any file can fill the static RAM (v1hwtest looks too, but it is a slow suite: groups.txt)
def symbol(elf, name):
    b = open(elf, 'rb').read()
    at, n = struct.unpack('>I', b[32:36])[0], struct.unpack('>H', b[48:50])[0]
    sec = [struct.unpack('>10I', b[at + 40 * i:at + 40 * i + 40]) for i in range(n)]
    for s in sec:
        if s[1] != 2: continue                    # (the symbols; s[6]: their names' section)
        text = b[sec[s[6]][4]:sec[s[6]][4] + sec[s[6]][5]]
        i = text.find(b'\0' + name.encode() + b'\0') + 1
        for o in range(s[4], s[4] + s[5], 16):
            if i and struct.unpack('>I', b[o:o + 4])[0] == i: return struct.unpack('>I', b[o + 4:o + 8])[0]
    return 0
elf = '../build-cg/cgos'
if os.path.exists(elf):
    end = symbol(elf, '_euram')
    check('CGOS.g3a: its static RAM fits the 512 KiB, 512 B to spare', 0x08100000 < end <= 0x08180000 - 512, hex(end))
    print('CGOS.g3a: %d bytes of static RAM left' % (0x08180000 - end))
else: print('no CGOS.g3a: ./build.sh cgos')
check('ROM_K: the linker allows no larger image', re.findall(r'ROM_K (\d+)', read('../CMakeLists.txt')) == [str(CORE - G3A_HEADER >> 10)])
check('CI looks for the same number', re.findall(r'-le (\d+) \]', read('../../tools/ci-build.sh')) == [str(CORE)])
for f in ('../../AGENTS.md', '../../docs/DEVELOPING.md'): check(f[6:] + ' says it', '2,097,152' in read(f) and '3548 KiB' not in read(f))
src = next((d + '/src/' for d in (os.environ.get('CU_LOADER', ''), '../../../cu-loader', os.path.expanduser('~/dev/cu-loader')) if d and os.path.exists(d + '/src/loader.h')), None)
if src:
    n = {k: int(v, 16) for k, v in re.findall(r'#define (G3A_HEADER|CODE_MAX)\s+(0x\w+)', read(src + 'loader.h'))}
    c = re.sub(r'/\*.*?\*/', '', read(src + 'launch.c'), flags=re.S)
    if n == dict(G3A_HEADER=G3A_HEADER, CODE_MAX=CODE_MAX) and re.search(r'size -= G3A_HEADER;\s*if \(size > CODE_MAX\)', c): print("cu-loader's own numbers and rule: the same")
    else: check("cu-loader's own numbers and rule", False, n)        # (counted only then: not every PC has it)
else: print('no cu-loader next to this checkout: its numbers were not compared')
print('loadertest: passed %d of %d' % (passed, total))
sys.exit(passed != total)
