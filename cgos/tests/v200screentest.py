#!/usr/bin/env python3
r"""V200CASIOLINK: Screen Receiver, the computer's side. lib/scrproto.c built for the host (tests/scrhost) and asked by a computer written
here from the public descriptions of USB's bulk only drives and from what Casio's own OS sends (v200screenemu.py asks it), not from our own
code: every block is taken apart again.
  - who is on the cable: descriptors, the drive without a medium that an ordinary computer finds, its answers to any command
  - the stream: "who is there" and its answer, the picture's header, sizes and check sum, every pixel
  - after the first whole picture only rectangles, where something has changed, and what the computer has put together is the screen
  - a big change that goes on in Casio's 8 colours, all of them again once it is still; how fast that is for Casio's own program, by its times
  - a computer that never answers, reads in odd pieces, stops in the middle, comes back, is plugged in again; 60 random ones
ui: Link's row and the box in the simulator: start, stop, the cable out, Full Screen waits and comes back, the words
src: one owner of the cable; ours is stopped before every other use of it, and at power off
    python3 tests/v200screentest.py [-v]"""
import multiprocessing, os, random, re, subprocess, sys, tempfile
import scratch
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, str(why)[:400]))


tmp = tempfile.mkdtemp()
exe = os.path.join(tmp, 'scrhost')
r = subprocess.run(['gcc', '-O1', '-g', '-Wall', '-Wextra', '-fsanitize=address,undefined', '-o', exe, 'scrhost/scrhost.c', '../../lib/scrproto.c'],
                   capture_output=True, text=True)
check('host: builds, no warnings', r.returncode == 0 and not r.stderr, r.stderr[-600:])
W, H = 384, 216
PIXELS = W * H * 2


class Calc:
    def __init__(self):
        self.p = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.tag = 0

    def ask(self, t):
        self.p.stdin.write(t + '\n')
        self.p.stdin.flush()
        return self.p.stdout.readline().strip()

    def end(self):
        self.p.stdin.close()
        return self.p.wait()

    # ---- the drive: one command, as a computer's driver sends it. (data, status, bytes left over)
    def cmd(self, cdb, n=0, give=None):
        self.tag += 1
        cbw = b'USBC' + self.tag.to_bytes(4, 'little') + (len(give) if give is not None else n).to_bytes(4, 'little') \
            + bytes([0 if give is not None else 0x80, 0, len(cdb)]) + bytes(cdb).ljust(16, b'\0')
        a = self.ask('c ' + cbw.hex()).split()
        assert a[0] == ('OUT' if give is not None else 'IN'), a
        got = b''
        if give is not None:
            if give: self.ask('o ' + give.hex())
        elif n:
            got = bytes.fromhex(self.ask('i'))
            assert len(got) <= n, 'more than was asked for'
        s = bytes.fromhex(self.ask('s'))
        assert s[:4] == b'USBS' and int.from_bytes(s[4:8], 'little') == self.tag, s
        return got, s[12], int.from_bytes(s[8:12], 'little')

    # ---- Casio's three
    def status(self):
        d, st, _ = self.cmd([0xC0] + [0] * 15, 16)
        assert st == 0 and d[0] == 0xD0, d
        return int.from_bytes(d[4:8], 'big'), int.from_bytes(d[8:12], 'big')

    def read(self, n):
        d, st, left = self.cmd([0xC1, 0, 0, 0] + list(n.to_bytes(4, 'big')) + [0] * 8, n)
        assert st == 0 and left == n - len(d)
        return d

    def write(self, d): return self.cmd([0xC2, 0, 0, 0] + list(len(d).to_bytes(4, 'big')) + [0] * 8, give=d)

    def w(self): return [int(x) for x in self.ask('w').split()]
    def ms(self, n): self.ask('t %d' % n)
    def picture(self, n, row=-1): self.ask('p %d %d' % (n, row))
    def rect(self, x, y, w, h, n): self.ask('r %d %d %d %d %d' % (x, y, w, h, n))
    def scroll(self, n): self.ask('l %d' % n)
    def screen(self): return bytes.fromhex(self.ask('f'))


def digits(b): return b'%02X' % (-sum(b) & 0xFF)


def pixels(n, rows=None):
    """what scrhost's p N -1 drew, the high byte first"""
    o = bytearray()
    for y in range(H):
        k = (rows or {}).get(y, n)
        for x in range(W):
            o += ((k * 40503 + (y * 211 + x * 7) * k) & 0xFFFF).to_bytes(2, 'big')
    return bytes(o)


def eight(p):
    """65536 colours as Casio's program shows them in 8: each colour's top bit"""
    o = bytearray(len(p))
    for i in range(0, len(p), 2): o[i:i + 2] = ((0xF800 if p[i] & 0x80 else 0) | (0x07E0 if p[i] & 4 else 0) | (0x001F if p[i + 1] & 0x10 else 0)).to_bytes(2, 'big')
    return bytes(o)


NIBBLE = [((0xF800 if n & 8 else 0) | (0x07E0 if n & 4 else 0) | (0x001F if n & 2 else 0)).to_bytes(2, 'big') for n in range(16)]
BYTE = [NIBBLE[b >> 4] + NIBBLE[b & 15] for b in range(256)]


class Receiver:
    """a computer's program: polls, reads what waits in pieces of its own size, answers the question, puts pictures together: whole ones, and
    rectangles into the last one, in whose colours they are. pics: its picture after each packet; packets: (kind, 8 colours, x, y, w, h, bytes)"""
    def __init__(self, c, answer=b'02001', piece=lambda: 4096):
        self.c, self.answer, self.piece = c, answer, piece
        self.buf, self.pics, self.checks, self.bad, self.most = b'', [], 0, [], 0
        self.packets, self.few, self.pic = [], False, None

    def poll(self):
        n, room = self.c.status()
        self.most = max(self.most, n)
        if n: self.buf += self.c.read(min(n, self.piece()))
        self.parse()
        return n

    def parse(self):
        while self.buf:
            if self.buf[0] == 0x16:
                if len(self.buf) < 8: return
                p, self.buf = self.buf[:8], self.buf[8:]
                if p[6:] != digits(p[1:6]): self.bad.append(('check', p))
                self.checks += 1
                if self.answer: self.c.write(b'\x06' + self.answer + digits(self.answer))
            elif self.buf[0] == 0x0B:
                if len(self.buf) < 30: return
                kind = self.buf[1:6]
                head = 26 if kind == b'TYPZ2' else 30
                h = self.buf[:head]
                f = [int(h[i:i + 4], 16) for i in range(14, head - (head == 26) * 4, 4)]
                n = int(h[6:14], 16)
                if kind == b'TYPZ2':
                    x, y, hh, ww = 0, 0, f[0], f[1]
                    few = h[22:] == b'1RC3'
                    ok = (ww, hh) == (W, H) and h[22:] in (b'1RC2', b'1RC3')
                else:
                    x, y, ww, hh = f
                    few = self.few
                    ok = kind == b'TYPB1' and self.pic is not None and ww and hh and x + ww <= W and y + hh <= H and not (ww | x) & 1
                if not ok or n != (ww * hh // 2 if few else ww * hh * 2):
                    self.bad.append(('head', h))
                    self.buf = b''
                    return
                if len(self.buf) < head + n + 2: return
                p, self.buf = self.buf[:head + n + 2], self.buf[head + n + 2:]
                if p[-2:] != digits(p[1:-2]): self.bad.append(('sum', p[-2:], digits(p[1:-2])))
                d = p[head:-2]
                if few: d = b''.join(BYTE[b] for b in d)
                if head == 26: self.pic = bytearray(d)
                else:
                    for r in range(hh): self.pic[2 * ((y + r) * W + x):2 * ((y + r) * W + x + ww)] = d[2 * ww * r:2 * ww * (r + 1)]
                self.few = few
                self.packets.append((kind, few, x, y, ww, hh, len(p)))
                self.pics.append(bytes(self.pic))
            else:
                self.bad.append(('stray', self.buf[:16]))
                self.buf = self.buf[1:]

    def go(self, ms, step=16):
        for _ in range(0, ms, step):
            while self.poll(): pass
            self.c.ms(step)


# ---- who is on the cable
c = Calc()
dev = bytes.fromhex(c.ask('d 1 0 1'))
check('usb: Casio\'s vendor and product, USB 2, one configuration', len(dev) == dev[0] == 18 and dev[1:8] == bytes([1, 0, 2, 0, 0, 0, 64])
      and dev[8:12] == bytes([0xCF, 0x07, 0x02, 0x61]) and dev[17] == 1, dev.hex())
for fast, size in ((1, 512), (0, 64)):
    d = bytes.fromhex(c.ask('d 2 0 %d' % fast))
    e = d[18:]
    check('usb: a drive (bulk only, SCSI), end points 0x01 and 0x82 of %d' % size, len(d) == int.from_bytes(d[2:4], 'little') == 32 and d[9:18] == bytes([9, 4, 0, 0, 2, 8, 6, 0x50, 0])
          and [(e[i + 2], e[i + 3], int.from_bytes(e[i + 4:i + 6], 'little')) for i in (0, 7)] == [(0x01, 2, size), (0x82, 2, size)], d.hex())
    o = bytes.fromhex(c.ask('d 7 0 %d' % fast))
    check('usb: ... and what it would be at the other speed', o[1] == 7 and int.from_bytes(o[22:24], 'little') == 576 - size, o.hex())
s = [bytes.fromhex(c.ask('d 3 %d 1' % n)) for n in range(4)]
check('usb: its texts', s[0] == b'\x04\x03\x09\x04' and all(x[0] == len(x) <= 62 and x[1] == 3 for x in s[1:3]) and 'Screen Receiver' in s[2][2:].decode('utf-16-le') and not s[3], s)
check('usb: no such descriptor: none', not c.ask('d 4 0 1') and not c.ask('d 1 1 1') and not c.ask('d 15 0 1'))

# ---- the drive an ordinary computer finds
c.ask('u')
d, st, _ = c.cmd([0x12, 0, 0, 0, 36, 0], 36)
check('drive: INQUIRY: a removable drive of Casio\'s', st == 0 and len(d) == 36 and d[0] == 0 and d[1] == 0x80 and d[8:13] == b'CASIO' and d[16:26] == b'ColorGraph' and d[32:] == b'1.00', d)
check('drive: a shorter INQUIRY is cut', len(c.cmd([0x12, 0, 0, 0, 5, 0], 5)[0]) == 5)
d, st, left = c.cmd([0x12, 0, 0, 0, 255, 0], 255)
check('drive: a longer one says what is left', len(d) == 36 and left == 219, left)
check('drive: not ready', c.cmd([0] * 6)[1] == 1)
d, st, _ = c.cmd([3, 0, 0, 0, 18, 0], 18)
check('drive: ... because there is no medium', st == 0 and d[0] == 0x70 and d[2] == 2 and d[12] == 0x3A and len(d) == 18, d.hex())
d, st, left = c.cmd([0x25] + [0] * 9, 8)
check('drive: no size', st == 1 and d == bytes(8) and left == 8)
d, st, _ = c.cmd([0x28] + [0] * 7 + [8, 0], 4096)
check('drive: no blocks: the whole length in zeros, failed', st == 1 and d == bytes(4096))
check('drive: a write is taken and failed', c.cmd([0x2A] + [0] * 7 + [1, 0], give=bytes(512))[1:] == (1, 512))
check('drive: nothing refused is taken for the stream', c.w()[0] == 8 and c.w()[1] == 1, c.w())
d, st, _ = c.cmd([0x9E] + [0] * 15, 32)
check('drive: a command it has not: failed', st == 1)
check('drive: ... and says so', c.cmd([3, 0, 0, 0, 18, 0], 18)[0][12] == 0x20 and c.cmd([3, 0, 0, 0, 18, 0], 18)[0][12] == 0x3A)
check('drive: mode pages, format capacities, eject and lock: answered', all(c.cmd(b, n)[1] == 0 for b, n in (([0x1A, 0, 0x3F, 0, 192, 0], 192), ([0x5A] + [0] * 9, 192), ([0x23] + [0] * 9, 252), ([0x1B] + [0] * 5, 0), ([0x1E] + [0] * 5, 0))))
check('drive: not a command', c.ask('c ' + b'USBX'.ljust(31, b'\0').hex()) == 'BAD' and c.ask('c ' + b'USBC'.ljust(20, b'\0').hex()) == 'BAD' and c.ask('c ' + (b'USBC' + bytes(8) + b'\x80\x01\x06' + bytes(16)).hex()) == 'BAD')
bad = []
for op in range(256):
    for n in (0, 8, 36, 512, 65536):
        if op in (0xC0, 0xC1, 0xC2): continue
        d, st, left = c.cmd([op] + [0] * 3 + [min(n, 255)] + [0] * 5, n)
        if len(d) + left != n and st == 0 or st > 1: bad.append((op, n, len(d), st, left))
check('drive: all 256 commands, in five lengths: an answer to each, the count right', not bad, bad[:4])
check('drive: Casio\'s read as a write, and its write as a read, do no harm', c.cmd([0xC1] + [0] * 15, give=b'abc')[1] == 1 and c.cmd([0xC2] + [0] * 15, 64)[1] == 1 and c.w()[0] == 8)
check('host: no fault (address, undefined)', c.end() == 0)

# ---- the stream
c = Calc()
c.picture(3)
c.ms(500)
check('stream: nothing before a computer has set it up', c.w()[0] == 0 and c.w()[4] == 0, c.w())
c.ask('u')
check('stream: then "who is there" waits: 8 bytes, room for 4096', c.status() == (8, 4096), c.status())
q = c.read(8)
check('stream: 0x16, CAL00, its check sum', q == b'\x16CAL00D0' and digits(q[1:6]) == q[6:], q)
c.ms(1000)
check('stream: no picture before the answer', c.status()[0] == 0)
c.write(b'\x0602001' + b'FF')
c.ms(500)
check('stream: an answer with a wrong check sum is none', c.status()[0] == 0 and c.w()[1] == 1, c.w())
c.write(b'\x06' + b'02001' + digits(b'02001'))
c.ms(32)
check('stream: answered: the picture at once, 4096 bytes at a time', c.status()[0] == 4096 and c.w()[0] == 26 + PIXELS + 2 and c.w()[5] == 1, c.w())
R = Receiver(c)
while not R.pics: R.poll()
check('stream: all of its pixels, header and check sum right', R.pics[0] == pixels(3) and not R.bad, R.bad)
check('stream: never more than 4096 waiting', R.most == 4096)
n0 = len(R.pics)
R.go(5000)
check('stream: nothing changed: nothing more, in 5 s', len(R.pics) == n0 and c.w()[5] == 1, c.w())
c.picture(3)
R.go(500)
check('stream: the same drawn again: looked at, not sent', len(R.pics) == n0 and c.w()[4] == 2, c.w())
c.picture(77, 100)
R.go(500)
check('stream: one row changed: it and the seven with it, no more', len(R.pics) == n0 + 1 and R.pics[-1] == pixels(3, {100: 77}) and not R.bad and R.packets[-1][:6] == (b'TYPB1', False, 0, 96, W, 8), (R.bad, R.packets[-1]))
c.rect(200, 50, 3, 5, 9)
n0 = len(R.pics)
R.go(100)
check('stream: a small thing: one block of 4096 is enough', len(R.pics) == n0 + 1 and R.pics[-1] == c.screen() and R.packets[-1][6] <= 4096, R.packets[-1])
c.rect(0, 0, 8, 8, 4); c.rect(376, 208, 8, 8, 5)
n0 = len(R.pics)
R.go(100)
check('stream: two small things far apart: a small packet each', len(R.pics) == n0 + 2 and R.pics[-1] == c.screen() and max(p[6] for p in R.packets[-2:]) <= 4096, R.packets[-2:])
c.rect(0, 80, 8, 24, 4); c.rect(376, 80, 8, 24, 5)
n0 = len(R.pics)
R.go(100)
check('stream: ... beside each other: the same', len(R.pics) == n0 + 2 and R.pics[-1] == c.screen() and max(p[6] for p in R.packets[-2:]) <= 4096, R.packets[-2:])
c.picture(5, 0); c.ms(16); c.read(4096); c.picture(9, 0); c.ms(300)
n1 = c.w()[5]
R.buf = b''
c.ms(100)
check('stream: a change while a rectangle is on its way is made behind it, a third one waits', c.w()[5] == n1, c.w())
c.end()

c = Calc(); c.ask('u'); c.picture(4)
R = Receiver(c)
while c.w()[0] < PIXELS: R.poll(); c.ms(16)
for _ in range(5): R.poll()
c.picture(8); c.ms(100)
for _ in range(400): R.poll()
check('stream: a change while the whole picture is on its way: that one is whole and as it was', len(R.pics) == 1 and R.pics[0] == pixels(4) and not R.bad, (len(R.pics), R.bad))
R.go(1000)
check('stream: ... and then the change', R.pics[-1] == pixels(8) and not R.bad, R.bad)
c.end()


def casio(change, ms=3000, quiet=0):
    """Casio's own program: 6 ms for each look and each block of 4096, a look more before each packet (measured, REPORT-screenreceiver-smooth.md).
    change(c, k) draws something every 16 ms. (packets, times, pictures wrong, all of them right at the end)"""
    c = Calc(); c.ask('u'); R = Receiver(c); R.go(400)
    n0, at, t, k, wrong = len(R.pics), 0, [], 0, 0
    left = 0
    while at < ms + quiet:
        if at < ms: change(c, k); k += 1
        c.ms(16)
        at += 16
        left += 16
        while left >= 6:
            was = len(R.pics)
            n = R.poll()
            left -= 6
            if len(R.pics) > was:
                t += [at] * (len(R.pics) - was)
                left -= 12
    out = R.packets[n0:], t, R.bad, R.pics[-1] == c.screen(), R.few
    c.end()
    return out


pk, t, bad, right, few = casio(lambda c, k: c.rect(8 * (k % 40), 40, 12, 16, k + 1), quiet=400)
check('speed: typing, something small every 16 ms: 30 a second or more, in all colours', len(t) >= 90 and not bad and right and not any(p[1] for p in pk), (len(t), bad, right))
pk, t, bad, right, few = casio(lambda c, k: c.scroll(8), quiet=800)
moving = [x for x in t if 1000 <= x < 3000]
first = next(i for i, p in enumerate(pk) if p[1])
check('speed: all of it moves: 8 colours, 10 whole ones a second or more', len(moving) >= 20 and not bad and t[first] < 1000 and all(p[1] for p in pk[first:-1]), (len(moving), bad, pk[:6]))
check('speed: ... once it is still: the whole picture in all its colours', right and not few and pk[-1][:2] == (b'TYPZ2', False), (right, few, pk[-1]))
pk, t, bad, right, few = casio(lambda c, k: c.picture(k + 1) if k % 60 == 0 else None, quiet=400)
check('speed: a new screen now and then stays in all colours', not any(p[1] for p in pk) and right and not bad, (pk[:6], right, bad))
pk, t, bad, right, few = casio(lambda c, k: (c.rect(0, 0, 384, 40, k + 1), c.rect(100, 200, 8, 8, k + 1)))
check('speed: something below a thing that never stops gets its turn', sum(p[3] <= 200 < p[3] + p[5] for p in pk) >= 10 and not bad, (len(pk), bad))

c = Calc(); c.ask('u'); R = Receiver(c); R.go(400)
for k in range(1, 60): c.picture(k); R.go(16)
check('8 colours: each its top bit', R.few and any(R.pics[-1] == eight(pixels(k)) for k in range(50, 60)) and not R.bad, (R.few, R.bad))
c.ms(300)
R.go(600)
check('8 colours: ... and the last one is what is on the screen, in all colours', R.pics[-1] == pixels(59) and not R.few)
c.end()

c = Calc(); c.ask('u'); c.picture(4)
R = Receiver(c, answer=None)
R.go(17000)
check('answers: none: asked again every 5.5 s, no picture (as Casio\'s own)', R.checks == 4 and not R.pics and not R.bad, (R.checks, len(R.pics)))
R.answer = b'02001'
R.go(6000)
check('answers: ... until there is one', len(R.pics) == 1 and R.pics[0] == pixels(4) and not R.bad, (len(R.pics), R.bad))
c.end()
c = Calc(); c.ask('u'); c.picture(4)
R = Receiver(c, answer=b'CAL00')
R.go(200)
check('answers: the question sent back (cg100-screen does): the same', len(R.pics) == 1 and not R.bad)
c.end()

c = Calc(); c.ask('u'); c.picture(4)
R = Receiver(c)
for _ in range(12): R.poll(); c.ms(16)
have = len(R.buf)
c.ms(2500)
mid = c.w()
check('stops: in the middle of a picture, for 2.5 s: it waits', 0 < have < PIXELS and mid[0] > 0 and not mid[3], (have, mid))
c.ms(1000)
check('stops: ... for 3 s: given up, nothing kept', c.w()[0] == 0 and c.w()[3] == 1, c.w())
c.picture(6); c.ms(60000)
check('stops: a minute of nobody: no more pictures are made', c.w()[4] == mid[4], c.w())
R2 = Receiver(c)
R2.go(300)
check('stops: a new program: asked again, then the picture as it is now', R2.checks == 1 and len(R2.pics) == 1 and R2.pics[0] == pixels(6) and not R2.bad, (R2.checks, R2.bad))
c.ms(4000)
R2.answer, n0 = None, len(R2.pics)
R2.go(900)
check('stops: the same program after a pause, which takes no notice of the question: no picture for a second', R2.checks == 2 and len(R2.pics) == n0)
R2.go(500)
check('stops: ... then it goes on', len(R2.pics) == n0 + 1 and R2.pics[-1] == pixels(6) and not R2.bad)
c.ask('g'); c.ms(1000)
check('plug: a computer that is gone: nothing waits', c.w()[:2] == [0, 0], c.w())
c.ask('u')
R3 = Receiver(c); R3.go(300)
check('plug: in again: from the beginning', R3.checks == 1 and R3.pics == [pixels(6)] and not R3.bad)
check('host: no fault (address, undefined)', c.end() == 0)

def one(seed):
    rnd = random.Random(seed)
    c = Calc(); c.ask('u')
    R = Receiver(c, answer=rnd.choice([b'02001', b'CAL00', b'02003', b'02000']), piece=lambda: rnd.choice([4096, 4096, 512, 1000, 1, 37, 2048, 3000]))
    k = 1
    for _ in range(rnd.randrange(4, 14)):
        w = rnd.randrange(9)
        if w < 3: k = rnd.randrange(1, 60000); c.picture(k)
        elif w == 3:
            for _ in range(rnd.randrange(1, 400)): R.poll(); c.ms(rnd.choice([0, 0, 16]))
        elif w == 4: c.ms(rnd.randrange(1, 2500))
        elif w == 7:
            for _ in range(rnd.randrange(1, 60)): c.scroll(rnd.randrange(1, 40)); R.poll(); c.ms(16)
        elif w == 8:
            for _ in range(rnd.randrange(1, 60)):
                x, y = rnd.randrange(W), rnd.randrange(H)
                c.rect(x, y, rnd.randrange(1, W - x + 1), rnd.randrange(1, H - y + 1), rnd.randrange(1, 60000)); R.poll(); c.ms(rnd.choice([0, 16, 32]))
        elif w == 5:            # its driver looks at the drive in between
            c.cmd([0] * 6); c.cmd([3, 0, 0, 0, 18, 0], 18); c.cmd([0x25] + [0] * 9, 8)
        else:
            c.ms(rnd.randrange(3100, 9000))     # closed: what it had half read is lost
            R = Receiver(c, answer=R.answer, piece=R.piece)
    c.picture(rnd.randrange(1, 60000))
    c.ms(3200)
    R.buf = b''
    R.piece = lambda: 4096
    for _ in range(4): R.go(1600)
    return seed, not (R.bad or not R.pics or R.pics[-1] != c.screen() or c.end()), len(R.pics), R.bad[:2]


with ProcessPoolExecutor(8, mp_context=multiprocessing.get_context('fork')) as ex:     # (macOS starts new ones otherwise)
    res = list(ex.map(one, range(60)))
bad, sent = [x for x in res if not x[1]], sum(x[2] for x in res)
check('random: 60 computers with a mind of their own: every picture whole, the last one is the screen (%d pictures)' % sent, not bad, bad[:3])

# ---- ui: the simulator (no USB module in it: that something is on, and why it ended, is said in its log)
SIM = os.path.abspath(os.environ.get('COST_SIM', '../sim/build/sim'))


def run(keys, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    e.update(SIM_APP='os', SIM_TEXTLOG='1', SIM_COUNTRY='uk', **env)
    p = subprocess.run([SIM] + keys.split(), capture_output=True, timeout=120, env=e, cwd='../sim')
    return p.stdout, p.stderr.decode('latin-1')


def texts(log): return re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', log[log.rfind('KEY '):], re.M)
def said(log): return re.findall(r'^USB(?:SCREEN (.*)|(FLASH|UPDATE))', log, re.M)
def ons(log): return [a or b for a, b in said(log)]


IN = dict(SIM_USB='1')


def middle(ppm):
    """the simulator gives all 396 x 224 with SIM_FULL, else Casio's 384 x 216 of it"""
    m = re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s', ppm)
    w, h, p = int(m.group(1)), int(m.group(2)), ppm[m.end():]
    x, y = (w - W) // 2, (h - H) // 2
    return b''.join(p[3 * (w * r + x):3 * (w * r + x + W)] for r in range(y, y + H))


END = 'Screen Receiver ended: '
ROWS = ['USB Flash', 'Copy files to and from a computer', 'OS Update', "Install CASIO's OS from a computer", 'Screen Receiver (Beta)', 'Share a screen with a computer', 'When plugged in',
        'What a cable does on HOME', 'Ask']
home, home_full = run('')[0], run('', SIM_FULL='1')[0]
o, log = run('PAUSE=9000', SIM_USB_AT='3000')
t = texts(log)
check('ui: the cable goes in: the box has Casio\'s three', [w for w in t if w in ('USB Flash', 'OS Update', 'Screen Receiver')][-3:] == ['USB Flash', 'OS Update', 'Screen Receiver'], t)
o, log = run('PAUSE=9000 3 1', SIM_USB_AT='3000')
check('ui: ... 3: on, and said where to stop it', ons(log) == ['on'] and {'Screen Receiver is on', 'Stop it in Link'} <= set(texts(log)), (ons(log), texts(log)))
o, log = run('PAUSE=9000 3 1 BACK', SIM_USB_AT='3000')
check('ui: ... HOME as it was', ons(log) == ['on'] and o == home, ons(log))
o, log = run('ALPHA 8', **IN)
check('ui: Link has it, called Beta', 'Screen Receiver (Beta)' in texts(log) and not ons(log), texts(log))
for how in ('3 1', 'DOWN DOWN OK OK', 'DOWN DOWN EXE 1'):
    o, log = run('ALPHA 8 ' + how, **IN)
    t = texts(log)
    check('ui: ... %s: on; it waits for the computer; its row stops it' % how, ons(log) == ['on'] and t[1] == 'Screen Receiver: waiting' and 'Stop Screen Receiver' in t, (ons(log), t))
check('ui: ... a computer reads it: said', texts(run('ALPHA 8 3 1', SIM_USB='2')[1])[1] == 'Screen Receiver: connected')
o, log = run('ALPHA 8 3 1 3', **IN)
check('ui: ... Stop: off, and Link as it was', ons(log) == ['on', END + 'Stop'] and o == run('ALPHA 8 DOWN DOWN', **IN)[0], ons(log))
o, log = run('ALPHA 8 3 1 3 3 1', **IN)
check('ui: ... and on again', ons(log) == ['on', END + 'Stop', 'on'], ons(log))
o, log = run('ALPHA 8 3 1')
check('ui: no cable: asked for, nothing on', not ons(log) and 'Plug in the USB cable' in texts(log), texts(log))
o, log = run('ALPHA 8 3 1 PAUSE=9000', SIM_USB_AT='4000')
check('ui: ... and on as the cable goes in', ons(log) == ['on'], ons(log))
check('ui: ... BACK stops waiting', not ons(run('ALPHA 8 3 1 BACK PAUSE=9000', SIM_USB_AT='6000')[1]))
o, log = run('ALPHA 8 3 1 PAUSE=9000', SIM_USB_AT='1,6000')
check('ui: the cable out: ended, Link says so', ons(log) == ['on', 'the cable is out'] and texts(log)[-10:] == ['Not connected'] + ROWS and 'Plugged in' not in texts(log), (ons(log), texts(log)))
o, log = run('ALPHA 8 3 1 HOME 1 1 PLUS 2 EXE HOME 5 HOME TAN HOME', **IN)
check('ui: apps opened and left, a sum: still on', ons(log) == ['on'], ons(log))
o, log = run('ALPHA 8 3 1 HOME PAUSE=9000', **IN)
check('ui: HOME asks nothing while it is on', 'Select Connection Mode' not in log)
for k, w in (('1', 'FLASH'), ('2', 'UPDATE')):
    o, log = run('ALPHA 8 3 1 ' + k, **IN)
    check('ui: %s of Casio\'s: ours ended before it' % w, ons(log) == ['on', "for Casio's screen", w], ons(log))
o, log = run('ALPHA 8 3', SIM_USB='-1')
check('ui: an OS that is not known: said, nothing on', not ons(log) and 'Not on this OS version' in texts(log), texts(log))
o, log = run('ALPHA 8 2', SIM_USB='-1')
check('ui: ... OS Update there: said the same way, not "leave CG100+"', not ons(log) and 'Not on this OS version' in texts(log), texts(log))
check('ui: Full Screen, off on this calculator: nothing changes', run('ALPHA 8 3 1 HOME', **IN)[0] == run('ALPHA 8 HOME', **IN)[0])
check('ui: Full Screen, on: waits as long as it is on (the picture is 384 x 216)', middle(home) != middle(home_full) and middle(run('ALPHA 8 3 1 HOME 1', SIM_FULL='1', **IN)[0]) == middle(run('ALPHA 8 HOME 1', **IN)[0]))
check('ui: ... Stop: back', run('ALPHA 8 3 1 3 HOME', SIM_FULL='1', **IN)[0] == run('ALPHA 8 HOME', SIM_FULL='1', **IN)[0])
check('ui: ... the cable out: back', run('ALPHA 8 3 1 HOME PAUSE=9000 1 HOME', SIM_FULL='1', SIM_USB_AT='1,6000')[0] == run('ALPHA 8 HOME 1 HOME', SIM_FULL='1')[0])
with tempfile.TemporaryDirectory() as store:
    run('ALPHA 8 3 1 4 2 HOME', SIM_FULL='1', SIM_STORE=store, **IN)
    cfg = open(store + '/CG100P.CFG', 'rb').read()
    check('ui: ... and what is saved meanwhile says on (a battery change does not turn it off)', cfg[6] == 1, cfg[:12].hex())

# ---- ui: the choice, CASIO's program on the computer or ours
o, log = run('ALPHA 8 3', **IN)
t = texts(log)
check('choice: Screen Receiver asks which program, or the other way, numbered, and starts nothing yet', not ons(log) and t[-4:] == ['Screen Receiver', 'Official software', 'Our software (faster)', 'Receive PC screen'], (ons(log), t))
t = texts(run('ALPHA 8', **IN)[1])          # (HOME may draw a few of its names first, as it scrolls to Link)
check('link: four rows, each with what it is for; Screen Receiver is one of them', t[-2 - len(ROWS):] == ['Link', 'Plugged in'] + ROWS, t)
check('link: 5 is no row', run('ALPHA 8 5', **IN)[0] == run('ALPHA 8', **IN)[0])
for how in ('3', 'UP OK', 'DOWN DOWN EXE'):
    o, log = run('ALPHA 8 3 ' + how, **IN)
    check('choice: %s: Receive, and nothing of ours goes out' % how, not ons(log) and 'Waiting for the computer' in texts(log), (ons(log), texts(log)))
check('choice: ... BACK: Link, that row lit; HOME: HOME', run('ALPHA 8 3 3 BACK', **IN)[0] == run('ALPHA 8 DOWN DOWN', **IN)[0] and run('ALPHA 8 3 3 HOME', **IN)[0] == run('ALPHA 8 HOME', **IN)[0])
for how in ('2', 'DOWN OK', 'DOWN EXE'):
    o, log = run('ALPHA 8 3 ' + how, **IN)
    check('choice: %s: ours; Link shows it and stops it' % how, ons(log) == ['on, ours'] and texts(log)[1] == 'Screen Receiver: waiting' and 'Stop Screen Receiver' in texts(log), (ons(log), texts(log)))
o, log = run('ALPHA 8 3 2 3', **IN)
check('choice: ... Stop: off', ons(log) == ['on, ours', END + 'Stop'], ons(log))
o, log = run('ALPHA 8 3 BACK', **IN)
check('choice: BACK: nothing starts, Link as it was', not ons(log) and o == run('ALPHA 8 DOWN DOWN', **IN)[0], ons(log))
o, log = run('PAUSE=9000 3 2', SIM_USB_AT='3000')
check('choice: in the box of a cable that goes in too, without Receive', ons(log) == ['on, ours'] and 'Receive PC screen' not in log, ons(log))
o, log = run('ALPHA 8 3 2 PAUSE=9000', SIM_USB_AT='4000')
check('choice: no cable yet: ours as it goes in', ons(log) == ['on, ours'], ons(log))
check('choice: ours has all 396 x 224: Full Screen stays', middle(run('ALPHA 8 3 2 HOME 1', SIM_FULL='1', **IN)[0]) == middle(run('ALPHA 8 HOME 1', SIM_FULL='1', **IN)[0]))
o, log = run('PAUSE=9000 3', SIM_USB_AT='3000', SIM_VANILLA='1')
check('choice: + off: neither the box nor the choice, nothing on', not ons(log) and not [w for w in re.findall(r'^TEXT -?\d+ -?\d+ (.*)$', log, re.M) if 'software' in w or 'Screen Receiver' in w], (ons(log), texts(log)))

# ---- src: one owner


def code(f): return re.sub(r'/\*.*?\*/', '', open(f).read(), flags=re.S)


ALL = {f: code(d + f) for d in ('../../lib/', '../src/') for f in sorted(os.listdir(d)) if f.endswith('.c')}
who = lambda call: [f for f, s in ALL.items() if re.search(r'(?<!\w)' + call + r'\(', s) and f != 'scrusb.c']
check('src: only the cable\'s owner has either end of the module', who('scr_usb_open') == who('scr_usb_close') == who('usb_open') == who('usb_close') == ['cable.c'], (who('scr_usb_open'), who('usb_open')))
c = ALL['cable.c']
f = lambda name: c[re.search(r'^[^\n;]*\b%s\([^;\n]*\)\n\{' % name, c, re.M).end():].split('\n}\n')[0]
s = f('cg_screen_start')
check('src: begun only without Casio\'s session and the OS, our link closed before', 'g_casio || g_hold' in s and s.index('link_close(') < s.index('gap()') < s.index('scr_usb_open('))
s = f('cg_cable_casio')
check('src: ended before Casio\'s, with the pause between', s.index('cg_screen_stop(') < s.index('gap()') < s.index('g_casio = on'))
s = f('cg_os_run')
check('src: quiet for every call of the OS', s.index('scr_usb_hold(true)') < s.index('gint_world_switch(') < s.index('scr_usb_hold(false)'))
check('src: ended when CG100+ leaves, and before the calculator goes off', 'cg_screen_stop(' in f('cg_remote_stop') and 'cg_screen_stop(' in ALL['power.c'])
check('src: no wait in the interrupt without an end', not re.search(r'\bwhile\(|for\(;;', re.sub(r'#define UNTIL.*', '', ALL['scrusb.c'])))
print('v200screentest: passed %d of %d' % (passed, total))
