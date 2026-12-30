#!/usr/bin/env python3
"""mkg3a.py CODE NAME OUT: code behind the parts of a g3a header the loader reads"""
import sys
code = open(sys.argv[1], 'rb').read()
h = bytearray(0x7000)
h[0x40:0x40 + len(sys.argv[2])] = sys.argv[2].encode()
h[0x60:0x65] = b'@TEST'
h[0x130:0x13a] = b'01.00.0000'
h[0x13c:0x14a] = b'2026.1220.1200'
for y in range(64):                     # both icons: a frame
    for x in range(92):
        c = 0xffff if 3 < x < 88 and 3 < y < 60 else 0x3a5f
        for base in (0x1000, 0x4000):
            at = base + 2 * (92 * y + x)
            h[at:at + 2] = c.to_bytes(2, 'big')
out = bytes(h) + code
open(sys.argv[3], 'wb').write(out + bytes(-len(out) % 4 + 4))
