#!/usr/bin/env python3
# V1PWR: offhook.bin -> offhook_bin.c (the payload as bytes, its header checked)
#   mkbin.py offhook.bin offhook.elf NM
import struct
import subprocess
import sys
import zlib

b = open(sys.argv[1], 'rb').read()
syms = {}
for line in subprocess.check_output([sys.argv[3], sys.argv[2]], text=True).splitlines():
    p = line.split()
    if len(p) == 3:
        syms[p[2]] = int(p[0], 16)
magic, layout, mode, entry, need = struct.unpack('>4sIIII', b[:20])
assert magic == b'CUPO' and layout == 1 and mode == 1, 'header'
assert syms['_hook_start'] == 0x8C000000 + entry, 'entry'
assert syms['___bss_end'] == 0x8C000000 + need, 'bss'
assert syms['_hook_mode'] == 0x8C000008, 'mode word'
assert len(b) % 4 == 0 and need >= len(b)
z = zlib.compress(b, 9)
out = ['/* V1PWR: the OS hook\'s power-off payload (cgos/hook: offhook.c, boot.c\'s',
       '   picture), built by hook/build.sh: do not edit. %d bytes, %d with its bss. */' % (len(b), need),
       '#include <stdint.h>',
       '#include "oshook.h"',
       '',
       'uint32_t const offhook_len = %d;' % len(b),
       'uint32_t const offhook_need = %d;      /* bytes from 0x8C000000, bss included */' % need,
       'uint32_t const offhook_entry = %d;     /* hook_start */' % entry,
       'uint32_t const offhook_owner = %d;     /* hook_owner: the User Name, filled in */' % (syms['_hook_owner'] - 0x8C000000),
       'uint32_t const offhook_look = %d;     /* hook_look: V210OFF: the colour, filled in */' % (syms['_hook_look'] - 0x8C000000),
       'uint32_t const offhook_sum = 0x%08x;' % (zlib.crc32(b) & 0xffffffff),
       '/* V110FIXES: a zlib stream (inflate.c), only read when the file is written */',
       'uint32_t const offhook_zlen = %d;' % len(z),
       'uint8_t const offhook_z[%d] = {' % len(z)]
b = z
for i in range(0, len(b), 16):
    out.append('    ' + ' '.join('0x%02x,' % x for x in b[i:i + 16]))
out.append('};')
print('\n'.join(out))
