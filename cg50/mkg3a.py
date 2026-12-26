#!/usr/bin/env python3
"""The .g3a file around the layer's code: CASIO's header, two pictures for the menu, the code, the length again.

Usage: mkg3a.py layer.bin CG50.g3a [NAME]"""
import os
import struct
import sys

from PIL import Image, ImageDraw


def icon(selected):
    """92 x 64: a small fx-CG50, its screen and its six keys, in plain shapes"""
    im = Image.new('RGB', (92 * 4, 64 * 4), (255, 255, 255))
    d = ImageDraw.Draw(im)

    def r(x0, y0, x1, y1, c, rad=2):
        d.rounded_rectangle([x0 * 4, y0 * 4, x1 * 4, y1 * 4], rad * 4, fill=c)
    body, screen = ((0, 86, 170), (190, 224, 255)) if selected else ((72, 84, 100), (214, 224, 232))
    r(24, 4, 68, 60, body, 5)
    r(28, 9, 64, 32, screen, 2)
    d.line([(30 * 4, 27 * 4), (38 * 4, 18 * 4), (46 * 4, 25 * 4), (54 * 4, 13 * 4), (62 * 4, 20 * 4)], fill=body, width=6)
    for i in range(6):
        r(28.5 + 6 * i, 36, 32.5 + 6 * i, 39, (255, 196, 0) if selected else (255, 255, 255), 1)
    for y in range(3):
        for x in range(5):
            r(29 + 7.2 * x, 43 + 5 * y, 33.6 + 7.2 * x, 46 + 5 * y, screen, 1)
    im = im.resize((92, 64), Image.LANCZOS)
    out = bytearray()
    for p in im.getdata():
        out += struct.pack('>H', (p[0] >> 3) << 11 | (p[1] >> 2) << 5 | p[2] >> 3)
    return bytes(out)


def main():
    code = open(sys.argv[1], 'rb').read()
    code += bytes(-len(code) % 4)
    if len(code) > 0x10000:
        sys.exit('the layer is over 64 KiB: it would not lie where it is linked')
    size = 0x7000 + len(code) + 4
    h = bytearray(0x7000)
    h[0:16] = b'\xAA\xAC\xBD\xAF\x90\x88\x9A\x8D\xD3\xFF\xFE\xFF\xFE\xFF\0\xFE'
    h[0x0E] = ~(size + 0x41) & 0xFF
    h[0x14] = ~(size + 0xB8) & 0xFF
    struct.pack_into('>I', h, 0x10, ~size & 0xFFFFFFFF)
    h[0x24] = h[0x25] = 1
    struct.pack_into('>I', h, 0x30, len(code))
    struct.pack_into('>I', h, 0x5C, size)
    name = (sys.argv[3] if len(sys.argv) > 3 else 'CG50 add-ins').encode()
    leaf = os.path.basename(sys.argv[2]).encode()
    h[0x40:0x40 + len(name)] = name
    for i in range(8):
        h[0x6B + 24 * i:0x6B + 24 * i + len(name)] = name
    h[0x60:0x6B] = (b'@' + leaf[:-4]).ljust(11, b'\0')
    h[0x130:0x13A] = b'01.00.0000'
    h[0x13C:0x14A] = b'2026.1225.1200'
    fname = b'/' + leaf
    h[0xEBC:0xEBC + len(fname)] = fname
    h[0x1000:0x1000 + 92 * 64 * 2] = icon(False)
    h[0x4000:0x4000 + 92 * 64 * 2] = icon(True)
    body = bytes(h) + code
    total = (sum(body[:0x20]) + sum(body[0x24:])) & 0xFFFFFFFF
    body = body[:0x20] + struct.pack('>I', total) + body[0x24:]
    open(sys.argv[2], 'wb').write(body + struct.pack('>I', total))
    print(sys.argv[2], len(body) + 4)


main()
