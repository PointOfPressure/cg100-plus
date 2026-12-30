#!/usr/bin/env python3
"""V210PACK: CGOS.g3a packed: a stub that unpacks the image, and the image in blocks (cgos/stub/README.md).
    packcore.py pack IN.g3a OUT.g3a       the add-in as linked -> what is copied to the calculator (build.sh)
    packcore.py unpack IN.g3a OUT.g3a     and back, byte for byte (an add-in that isn't packed is copied as it is)
From Python: image(g3a) is what runs at 0x00300000, for whoever looks for something in it."""
import os, re, shutil, struct, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
STUB, HOST = os.path.join(HERE, '..', 'stub'), os.path.join(HERE, '..', '..', 'lib', 'host')
sys.path.insert(0, HOST)
from unlz import unwords
HEADER, MARK, BLOCK = 0x7000, b'CGPK', 0x10000
PRICE = int(os.environ.get('CG_PACK_PRICE', 4))
HEAD = 4                                # _head in stub.S
BASE = 0x8C7F0000                       # where the loader's copy ends (0x8C770000 with the oldest ones: the same below 64 KiB)
MARKS = rb'CGBUILD:[ -~]+', rb'CGSET:[0-9a-f]{8}', rb'CU-MYFILES \d+'        # what the rig, the installer and the suites look for in the file: once in the add-in, copied into the stub
MESSAGE = ["Can't start CG100+", '', 'The file CGOS.g3a is damaged or incomplete.', 'Copy it to the calculator again.', '', 'Press AC']
NEEDS = ['CG100+ needs Casio Unlocked', '', 'Get it at casio-unlocked.pages.dev', '', 'Press any key']          # V210CUBIN: started by something else


def word_sum(b):
    """coldlink.py's, of whole words"""
    s = 0x43472B
    for v in struct.unpack('>%dI' % (len(b) // 4), b): s = ((s << 1 | s >> 31) + v) & 0xffffffff
    return s


def signed(head, body):
    """a .g3a of this header (its name, its icons) and this image: the lengths and sums in it as fxgxa makes them"""
    h, size = bytearray(head), HEADER + len(body) + 4
    inv = lambda b: bytes(x ^ 0xff for x in b)
    h[0x0e] = (size + 0x41 & 0xff) ^ 0xff
    h[0x10:0x14] = inv(struct.pack('>I', size))
    h[0x14] = (size + 0xb8 & 0xff) ^ 0xff
    h[0x16:0x18] = inv(struct.pack('>H', sum(struct.unpack('>8H', (body + bytes(0x110))[0x100:0x110])) & 0xffff))
    h[0x2e:0x32] = struct.pack('>I', size - HEADER - 4)
    h[0x5c:0x60] = struct.pack('>I', size)
    total = struct.pack('>I', (sum(h[:0x20]) + sum(h[0x24:]) + sum(body)) & 0xffffffff)
    h[0x20:0x24] = total
    return bytes(h) + body + total


FIELDS = {0x0e, *range(0x10, 0x15), 0x16, 0x17, *range(0x20, 0x24), *range(0x2e, 0x32), *range(0x5c, 0x60)}      # (what signed() writes)


def head_of(g3a):
    """the stub's words (main.c), or None if this add-in isn't packed"""
    h = g3a[HEADER + HEAD:HEADER + HEAD + 32]
    return struct.unpack('>8I', h)[1:] if h[:4] == MARK else None


def blocks_of(g3a):
    """[(where in the image, bytes packed, sum)] of a packed one"""
    _, _, stub, _, n, _, _ = head_of(g3a)
    body = g3a[HEADER:]
    t = struct.unpack('>I', body[stub - 4:stub])[0]
    v = struct.unpack('>%dI' % (3 * n), body[t:t + 12 * n])
    return list(zip(v[::3], v[1::3], v[2::3]))


def unpack(g3a):
    """the add-in as it was linked"""
    if not head_of(g3a): return g3a
    body, out = g3a[HEADER:-4], b''
    for at, length, s in blocks_of(g3a):
        if word_sum(body[at:at + (length + 3) // 4 * 4]) != s: raise ValueError('packcore: a block is damaged')
        out = unwords(body[at:at + length], out)
    return signed(g3a[:HEADER], out)


def image(g3a): return unpack(g3a)[HEADER:-4]


def picture(message=MESSAGE):
    """message.h: these lines in lib/fonts/font_s, a bit a pixel"""
    from PIL import Image
    grid = Image.open(os.path.join(HERE, '..', '..', 'lib', 'fonts', 'font_s', 'U+0020.png')).convert('L')
    gw, gh = 11, 13
    def glyph(c):
        i = ord(c) - 32
        g = grid.crop((i % 16 * gw, i // 16 * gh, i % 16 * gw + gw, i // 16 * gh + gh)).point(lambda v: 255 if v < 128 else 0)
        b = g.getbbox()
        return g.crop((b[0], 0, b[2], gh)) if b else Image.new('L', (4, gh))
    rows = []
    for l in message:
        r, x = Image.new('L', (396, gh)), 0
        for c in l:
            g = glyph(c)
            r.paste(g, (x, 0))
            x += g.width + 1
        rows.append((r, max(x - 1, 0)))
    w, step = (max(n for _, n in rows) + 7) // 8 * 8, 18
    p = Image.new('L', (w, step * len(rows)))
    for i, (r, n) in enumerate(rows): p.paste(r.crop((0, 0, n, gh)), ((w - n) // 2, i * step)) if n else None
    return w, p.height, p.convert('1', dither=0).tobytes()


def tool(name):
    tc = os.environ.get('CG_TOOLCHAIN') or os.environ.get('CG100_TOOLCHAIN') or os.path.expanduser('~/.local/share/cg100-toolchain')
    return tc + '/bin/sh-elf-' + name if os.path.exists(tc + '/bin/sh-elf-gcc') else 'sh-elf-' + name


def stub_code(d, block):
    with open(d + '/message.h', 'w') as f:
        for name, lines in ('damaged', MESSAGE), ('needs', NEEDS):
            w, h, bits = picture(lines)
            f.write('struct picture const %s = { %d, %d, { %s } };\n' % (name, w, h, ','.join(map(str, bits))))
    cc = [tool('gcc'), '-m4-nofpu', '-mb', '-Os', '-std=gnu11', '-Wall', '-Wextra', '-Werror', '-ffreestanding', '-fno-tree-loop-distribute-patterns', '-nostdlib', '-I' + d]
    subprocess.check_call([*cc, '-fno-asynchronous-unwind-tables', '-c', STUB + '/message.c', '-o', d + '/message.o'])
    if b'R_SH_' in subprocess.check_output([tool('objdump'), '-r', d + '/message.o']): sys.exit('packcore: message.c names an address: it would not run where the add-in lies')
    subprocess.check_call([*cc, '-Wl,-T,' + STUB + '/stub.ld', '-Wl,--gc-sections', STUB + '/stub.S', STUB + '/main.c', d + '/message.o', STUB + '/unlzw.S', '-lgcc', '-o', d + '/stub.elf'])
    subprocess.check_call([tool('objcopy'), '-O', 'binary', d + '/stub.elf', d + '/stub.bin'])
    return open(d + '/stub.bin', 'rb').read()


def marks_of(raw):
    """what others look for in the file, as text: those of the add-in, and for a rig from before this the words of the
    cable's reload"""
    found = [re.findall(m, raw) for m in MARKS]
    if [len(set(f)) for f in found] != [1] * 3: sys.exit('packcore: the add-in has not each of its marks once: %s' % found)
    return b''.join(m + b'\0' for m in (*(f[0] for f in found), b'putstat restart putb putc pute'))


def symbol(elf, name):
    """a name's address in an ELF's bytes, without nm: packcoretest.py runs where there is no compiler for the calculator too"""
    at, n = struct.unpack('>I', elf[32:36])[0], struct.unpack('>H', elf[48:50])[0]
    sec = [struct.unpack('>10I', elf[at + 40 * i:at + 40 * i + 40]) for i in range(n)]
    for s in (s for s in sec if s[1] == 2):
        text = elf[sec[s[6]][4]:sec[s[6]][4] + sec[s[6]][5]]
        for o in range(s[4], s[4] + s[5], 16):
            i, v = struct.unpack('>II', elf[o:o + 8])
            if text[i:text.index(b'\0', i)] == name.encode(): return v


def pack(g3a, price=PRICE, elf=None):
    """elf: where the stub's own ELF goes"""
    raw = g3a[HEADER:-4]
    if head_of(g3a): sys.exit('packcore: this one is packed already')
    if signed(g3a[:HEADER], raw) != g3a: sys.exit("packcore: this add-in's header isn't what fxgxa writes")
    with tempfile.TemporaryDirectory() as d:
        code = stub_code(d, BLOCK)
        if elf: shutil.copyfile(d + '/stub.elf', elf)
        subprocess.check_call(['gcc', '-O2', '-w', '-o', d + '/lzwords', HOST + '/lzwords.c'])
        open(d + '/in', 'wb').write(raw)
        sizes = [int(x) for x in subprocess.check_output([d + '/lzwords', d + '/in', d + '/out', str(BLOCK), str(price)]).split()]
        z = open(d + '/out', 'rb').read()
    packed, at = [], 0
    for s in sizes:
        packed.append(z[at:at + s])
        at += s
    n, table_at = len(packed), len(code)
    marks = marks_of(raw)
    stub = (table_at + 12 * n + 4 + len(marks) + 4 + 31) // 32 * 32       # (its last word: where the table is, for unpack())
    offs = [stub]
    for p in packed: offs.append(offs[-1] + (len(p) + 3) // 4 * 4)
    body = b''.join(p + bytes(-len(p) % 4) for p in packed)
    size, was = stub + len(body) + 4, len(raw) + 4                         # (the loader copies the sum at the end too)
    # the blocks from 'late' on would be run over by what is unpacked before them, as the image ends where the file does, but for the 64 KiB steps
    file, img = (BASE - size) & ~0xffff, (BASE - was) & ~0xffff
    if img < 0x8C200000 + stub + 0x40000: sys.exit('packcore: no room to unpack it')
    late = next((i for i in range(n) if img + min((i + 1) * BLOCK, len(raw)) > file + offs[i]), n)
    if late < n and img < 0x8C200000 + stub + offs[n] - offs[late]: sys.exit('packcore: no room for the blocks that have to move')
    table = b''.join(struct.pack('>3I', o, len(p), word_sum(p + bytes(-len(p) % 4))) for o, p in zip(offs, packed)) + struct.pack('>I', offs[n])
    s = bytearray(code + table + marks)
    s += bytes(stub - len(s) - 4) + struct.pack('>I', table_at)
    s[HEAD:HEAD + 32] = MARK + struct.pack('>7I', size, was, stub, 0, n, late, BLOCK)
    s[HEAD + 16:HEAD + 20] = struct.pack('>I', sum(struct.unpack('>%dI' % (stub // 4), s)) & 0xffffffff)
    r = signed(g3a[:HEADER], bytes(s) + body)
    if unpack(r) != g3a: sys.exit('packcore: what it packed does not unpack')
    print('packcore: %s: %d bytes kept as %d: a stub of %d and %d blocks, the last %d of them moved before they are unpacked' % ('CGOS.g3a', len(g3a), len(r), stub, n, n - late))
    return r


if __name__ == '__main__':
    if len(sys.argv) != 4 or sys.argv[1] not in ('pack', 'unpack'): sys.exit(__doc__)
    b = open(sys.argv[2], 'rb').read()
    b = unpack(b) if sys.argv[1] == 'unpack' else pack(b, elf=os.path.join(os.path.dirname(sys.argv[2]), 'stub.elf'))
    with open(sys.argv[3], 'wb') as f: f.write(b)
