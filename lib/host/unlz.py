"""V200SIZE: unpacks what lib/host/lzpack.c packed (the format is described there), as cgos/src/unlz.S does on the calculator."""


def unlz(z, room=None, before=b''):
    """the bytes; room: how far in front of the packed bytes they are unpacked to. None if they would run into each other.
    before: what lies in front of them already, for a stream whose matches go back into it (V210PACK); it is in what comes back"""
    out, i, off = bytearray(before), 0, 0

    def more(l, most):
        nonlocal i
        if l == most:
            while z[i] == 255: l += 255; i += 1
            l += z[i]; i += 1
        return l
    while True:
        t = z[i]; i += 1
        l = more(t >> 6, 3)
        out += z[i:i + l]; i += l
        if room is not None and room + i < len(out): return None
        if i >= len(z): return bytes(out)
        c = t & 7
        if c >= 4: off = (z[i] | z[i + 1] << 8) + (c - 4 << 16) + 1; i += 2
        elif c: off = z[i] + (c - 1 << 8) + 1; i += 1
        l = more(t >> 3 & 7, 7) + (3 if c >= 4 else 2)
        if off > len(out): raise ValueError('unlz: a match before the start')
        if l <= off: out += out[len(out) - off:len(out) - off + l]
        else: out += (out[-off:] * (l // off + 1))[:l]
        if room is not None and room + i < len(out): return None


def unwords(z, before=b''):
    """V210PACK: the same for a stream of lib/host/lzwords.c, which cgos/stub/unlzw.S unpacks on the calculator"""
    out, i = bytearray(before), 0

    def word():
        nonlocal i
        i += 2
        return z[i - 2] << 8 | z[i - 1]
    while True:
        t = word()
        far, l, m, off = t >> 15, t >> 13 & 3, t >> 10 & 7, t & 1023
        if l == 3: l += word()
        out += z[i:i + 2 * l]; i += 2 * l
        if far: off = off << 16 | word()
        if m == 7:
            c = word()
            if not c:
                if i != len(z): raise ValueError('unwords: bytes behind the end')
                return bytes(out)
            m = 6 + c
        l, off = 2 * (m + 2 + far), 2 * off
        if not 0 < off <= len(out): raise ValueError('unwords: a match before the start')
        if l <= off: out += out[len(out) - off:len(out) - off + l]
        else: out += (out[-off:] * (l // off + 1))[:l]
