#!/usr/bin/env python3
"""Screen Receiver (Receive): the computer's screen on the calculator. The calculator's own message code (src/recvproto.c, built for the PC
with the sanitizers, tests/recvhost) against the real PC program (tools/screenrecv_pc.py), through a pipe instead of the cable.
Not here: the USB itself, the panel, how fast a calculator is (screenrecv_pc.py --speed says that on a real one)."""
import argparse, os, struct, subprocess, sys, tempfile, threading, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import screenrecv_pc as pc
import scratch                  # (what it makes is deleted when it ends)

good = total = 0
def check(name, ok, more=''):
    global good, total
    total += 1
    good += bool(ok)
    if not ok:
        print('FAIL', name, more)

tmp = tempfile.TemporaryDirectory()
host = os.path.join(tmp.name, 'recvhost')
subprocess.run(['gcc', '-std=gnu11', '-O1', '-g', '-Wall', '-Wextra', '-Werror', '-Wno-attributes', '-fsanitize=address,undefined',
                '-fno-sanitize-recover=undefined', os.path.join(HERE, 'recvhost', 'recvhost.c'),
                os.path.join(ROOT, 'cgos', 'src', 'recvproto.c'), '-o', host], check=True)

class Pipe:
    def __init__(self, slow=0):
        self.panel = os.path.join(tmp.name, 'panel%d' % id(self))
        self.p = subprocess.Popen([host, self.panel, str(slow)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.sizes = []
    def write(self, data):
        self.sizes.append(len(data))
        self.p.stdin.write(data)
        self.p.stdin.flush()
    def read(self):
        got = os.read(self.p.stdout.fileno(), 16384)
        if not got:
            raise OSError('ended')
        return got
    def close(self):
        pass
    def end(self):
        self.p.stdin.close()
        err = self.p.stderr.read().decode()
        return self.p.wait(), err
    def shown(self):
        l.send('speed', b'1')               # answered after the panel was written
        l.wait_for('speedr')
        return np.fromfile(self.panel, '>u2')

rng = np.random.default_rng(5)
def noise(n=pc.PIXELS): return rng.integers(0, 65536, n, np.uint16).astype('>u2')
def flat(c): return np.full(pc.PIXELS, c, '>u2')

def third(a, b):
    part = lambda s, m: (2 * (a >> s & m) + (b >> s & m)) // 3 << s
    return part(11, 31) | part(5, 63) | part(0, 31)
def decode(data, old, blocks=False):
    """The pieces again, written from the description in recvproto.h, slowly"""
    w, out, i, at = np.frombuffer(data, '>u2'), old.copy().reshape(pc.H, pc.W), 0, 0
    flat_out = out.reshape(-1)
    while i < len(w):
        if w[i] == 0xc001:
            x, y, cw, ch, sx, sy = (int(v) for v in w[i + 1:i + 7])
            out[y:y + ch, x:x + cw] = out[sy:sy + ch, sx:sx + cw].copy()
            i += 7
            continue
        what, n = int(w[i]) >> 14, (int(w[i]) & 0x3fff) + 1
        i += 1
        if blocks and what < 2:
            for b in range(at, at + n):
                a = int(w[i])
                if what: pixels = [a] * 16; i += 1
                else:
                    e, bits = int(w[i + 1]), int(w[i + 2]) << 16 | int(w[i + 3])
                    pixels = [(a, third(a, e), third(e, a), e)[bits >> (30 - 2 * k) & 3] for k in range(16)]
                    i += 4
                out[b // 99 * 4:b // 99 * 4 + 4, b % 99 * 4:b % 99 * 4 + 4] = np.array(pixels).reshape(4, 4)
        elif what == 0: flat_out[at:at + n] = w[i:i + n]; i += n
        elif what == 1: flat_out[at:at + n] = w[i]; i += 1
        if what < 3: at += n
    assert at <= (5544 if blocks else pc.PIXELS)
    return flat_out

# --- the PC's pieces, read back by the description
pairs = [('noise', noise(), noise()), ('flat', flat(5), flat(7)), ('first pixel', flat(5), flat(5)), ('last pixel', flat(5), flat(5))]
pairs[2][2][0] = 9
pairs[3][2][-1] = 9
for p in (0.001, 0.02, 0.3, 0.5, 0.9):
    a = noise() & 3
    b = np.where(rng.random(pc.PIXELS) < p, noise() & 3, a).astype('>u2')
    pairs.append(('mixed %g' % p, a, b))
for name, first, rest in pc.speed_scenes():
    pairs.append((name, first, rest[0]))
for name, a, b in pairs:
    check('pieces %s' % name, (decode(pc.encode(b, a), a) == b).all())
    check('pieces %s, whole' % name, (decode(pc.encode(b), flat(1)) == b).all())
check('nothing changed', pc.encode(flat(3), flat(3)) == b'')
check('one colour is small', len(pc.encode(flat(3))) < 32)
check('noise is not much more than its pixels', len(pc.encode(noise())) < 2 * pc.PIXELS + 32)

# --- to the calculator's code and onto the panel
c = Pipe(); l = pc.Link(c)
flags = l.hello()
check('info', flags == 15, flags)
def send(n, new, old):
    l.send('area', pc.area(n, new, old))
    back = l.wait_for('ready')
    return struct.unpack('>HHII', back)[:2] if back else None
check('the waiting page asks for the picture again', send(1, flat(1), None) == (1, 1))
check('changes alone are not enough then', send(2, flat(2), flat(1)) == (2, 1))
check('a whole one is', send(3, flat(2), None) == (3, 0))
old = flat(2)
for name, a, b in pairs:
    check('panel: %s before' % name, send(4, a, old) == (4, 0) and (c.shown() == a).all())
    check('panel: %s' % name, send(5, b, a) == (5, 0) and (c.shown() == b).all())
    old = b
# --- blocks: what the program thinks they give, the description, and the calculator's code: the same
every = np.ones(5544, bool)
def dist(a, b):
    c = lambda p: np.stack([(p >> 11) * 8., (p >> 5 & 63) * 4., (p & 31) * 8.], -1)
    return ((c(a.astype(int)) - c(b.astype(int))) ** 2).mean()
y, x = np.mgrid[0:pc.H, 0:pc.W]
smooth = ((x * 31 // 395) << 11 | (y * 63 // 223) << 5 | (x + y) * 31 // 618).astype('>u2').reshape(-1)
two = np.where(rng.random(pc.PIXELS) < 0.5, 0x1234, 0xfedc).astype('>u2')
for name, p, most in (('noise', noise(), 9000), ('smooth', smooth, 40), ('two colours', two, 0), ('flat', flat(0xabcd), 0), ('text', pc.speed_scenes()[2][1], 0)):
    pieces, got = pc.encode_blocks(p, every)
    got = pc.from_blocks(got)
    check('blocks %s: the description' % name, (decode(pieces, flat(1), True) == got).all())
    check('blocks %s: near enough' % name, dist(got, p) <= most, dist(got, p))
    check('blocks %s: size' % name, len(pieces) <= 5544 * 10)
    l.send('area', pc.packet(5, 5, pieces))
    check('blocks %s: panel' % name, struct.unpack('>HH', l.wait_for('ready')[:4]) == (5, 0) and (c.shown() == got).all())
    which = rng.random(5544) < 0.3
    q = noise()
    pieces, part = pc.encode_blocks(q, which)
    want = pc.in_blocks(got).copy()
    want[which] = part
    want = pc.from_blocks(want)
    l.send('area', pc.packet(5, 4, pieces))
    check('some blocks over %s: panel' % name, l.wait_for('ready')[2:4] == b'\0\0' and (c.shown() == want).all())
    check('some blocks over %s: the description' % name, (decode(pieces, got, True) == want).all())
# --- moves: each way, over themselves, cut anywhere between two chunks
old = want
for x0, y0, cw, ch, sx, sy in ((0, 0, 396, 220, 0, 4), (0, 7, 396, 217, 0, 0), (50, 60, 200, 100, 50, 61), (3, 3, 100, 50, 5, 3), (5, 3, 100, 50, 3, 3), (395, 223, 1, 1, 0, 0)):
    for lead in (0, 2041, 2045):
        pieces = np.full(lead, 0xc000, '>u2').tobytes() + struct.pack('>7H', 0xc001, x0, y0, cw, ch, sx, sy)
        want = decode(pieces, old)
        l.send('area', pc.packet(5, 0, pieces))
        check('move %s' % ((x0, y0, cw, ch, sx, sy, lead),), l.wait_for('ready')[2:4] == b'\0\0' and (c.shown() == want).all())
        old = want
for name, flags, words in (('move out of it', 0, (0xc001, 1, 0, 396, 1, 0, 0)), ('move from outside', 0, (0xc001, 0, 0, 1, 4, 0, 221)),
                           ('move of nothing', 0, (0xc001, 0, 0, 0, 4, 0, 0)), ('move cut off', 0, (0xc001, 0, 0, 4)),
                           ('too many blocks', 4, (0x4000 | 5000, 1, 0x4000 | 543, 1)), ('block cut off', 4, (0, 1, 2)), ('not all blocks', 5, (0x4000, 7))):
    l.send('area', pc.packet(6, flags, struct.pack('>%dH' % len(words), *words)))
    check('nonsense, %s: again' % name, l.wait_for('ready')[:4] == b'\0\6\0\1')
    check('nonsense, %s: whole mends it' % name, send(7, old, None) == (7, 0) and (c.shown() == old).all())
# --- what scrolled is found
page = noise(396 * 300).reshape(300, 396)
side = noise().reshape(224, 396)
def view(at, x0=0, x1=396, y0=0, y1=224):
    p = side.copy()
    p[y0:y1, x0:x1] = page[at + y0:at + y1, x0:x1]
    return p.reshape(-1).astype('>u2')
check('scrolled down', pc.find_move(view(9), view(0)) == (0, 0, 396, 215, 9))
check('scrolled up', pc.find_move(view(0), view(30)) == (0, 30, 396, 194, 0))
check('a part scrolled', pc.find_move(view(7, 120, 390, 20, 210), view(0, 120, 390, 20, 210)) == (120, 20, 270, 183, 27))
check('nothing scrolled', pc.find_move(noise(), noise()) is None and pc.find_move(flat(1), flat(1)) is None)
# --- the program's own choice: any budget, on the panel what it thinks, and right in the end
for most in (3000, 20000, 200000):
    s = pc.Sender(l, 15)
    biggest = 0
    for name, first, rest in pc.speed_scenes() + [('a page', view(0), [view(6 * i, 100, 396, 24, 224) for i in range(1, 9)])]:
        for p in [first] + rest[:8]:
            s.most = most
            before = len(c.sizes)
            s.send(p)
            while s.waiting: s.answers(1)
            biggest = max([biggest] + c.sizes[before:])
            if not (c.shown() == s.there).all() or not (s.meant == p).all(): check('streamed %s %d' % (name, most), False)
        time.sleep(pc.STILL + 0.01)
        while s.put_right():
            s.most = most
            while s.waiting: s.answers(1)
        check('streamed %s %d: right in the end' % (name, most), (c.shown() == p).all() and (s.there == p).all())
    check('streamed %d: size' % most, biggest < max(most, 5544 * 10) + 100, biggest)
old = p
# nonsense: answered, never followed
for name, data in (('too long', struct.pack('>HHHH', 6, 1, 0x7fff, 5) * 1 + struct.pack('>HH', 0x7fff, 5) * 8), ('cut off', struct.pack('>HHHH', 6, 0, 0x00ff, 5)),
                   ('odd', struct.pack('>HHHHB', 6, 0, 0x4000, 5, 1)), ('not whole', struct.pack('>HHHH', 6, 1, 0x4000, 5))):
    l.send('area', data)
    back = l.wait_for('ready')
    check('nonsense, %s: again' % name, back and struct.unpack('>HHII', back)[:2] == (6, 1), back)
    check('nonsense, %s: whole mends it' % name, send(7, old, None) == (7, 0) and (c.shown() == old).all())
l.send('area', b'\0')
l.send('other', bytes(777))
check('a message of others in between', send(8, flat(9), old) == (8, 0) and (c.shown() == 9).all())
l.send('speed', bytes(100000))
back = l.wait_for('speedr')
check('speed', back and struct.unpack('>II', back)[0] == 100000)
new = noise()
l.send('frame', new.tobytes())
check('the first version\'s picture', (c.shown() == new).all())
check('no message fills its last packet', all(s % 512 for s in c.sizes), [s for s in c.sizes if not s % 512])
for n in range(200, 260):                   # whatever the length
    check('packet', (pc.HEAD.size + len(pc.area(0, np.concatenate([noise(n), flat(0)[n:]]), flat(0)))) % 512)
l.on = False
l.send('bye')
code, err = c.end()
check('the end, nothing wrong seen by the sanitizers', code == 0, err[-600:])

# --- the Mac's fast capture, without a screen: a made-up program in its place
import tempfile
from types import SimpleNamespace
def fake(body):
    f = tempfile.NamedTemporaryFile('w', suffix='.py', delete=False)
    f.write('#!%s\nimport os, sys, time\n%s' % (sys.executable, body))
    f.close()
    os.chmod(f.name, 0o755)
    return f.name
ARGS = SimpleNamespace(monitor=1, fps=60, scale='fit', mss=False, shots=False)
name = fake('assert sys.argv[1:] == ["1", "60", "fit"]\n'
            'for i in range(5): os.write(1, bytes([i, 7]) * %d); time.sleep(.02)\nsys.stderr.write("over now")' % pc.PIXELS)
newest, stop, began = pc.Newest(), threading.Event(), []
again, pc.start_pictures = pc.start_pictures, lambda *a: began.append(a)
save, sys.stdout = sys.stdout, open(os.devnull, 'w')
pc.take_stream(newest, ARGS, stop, pc.MacStream(ARGS, name))
sys.stdout, pc.start_pictures = save, again
check('fast capture: all pictures come', newest.taken == 5, newest.taken)
check('fast capture: the last one is right', (newest.get(0) == 0x0407).all())
check('fast capture: it ends, the slower way goes on', len(began) == 1 and began[0][3] is False)
stop.set()
s = pc.MacStream(ARGS, name)
for i in range(5): s()
try: s(); why = ''
except OSError as e: why = str(e)
check('fast capture: says why it ended', why == 'over now', why)
s.close()
os.unlink(name)
grab = sys.platform == 'darwin' and pc.MacStream.program()
if grab:                                    # what it makes of 700 x 440 pixels: 350 x 220 in the middle
    import subprocess
    a = np.frombuffer(subprocess.run([grab, '--test'], capture_output=True, timeout=60).stdout, '>u2').reshape(pc.H, pc.W)
    y, x = np.mgrid[0:220, 0:350]
    red, green = x * 255 // 349, y
    want = (red >> 3) << 11 | (green >> 2) << 5 | 128 >> 3
    check('fast capture: made small', (a[2:222, 23:373] == want).all(), int((a[2:222, 23:373] != want).sum()))
    a = a.copy(); a[2:222, 23:373] = 0
    check('fast capture: black around it', not a.any())

# --- the program's own loop: a slow calculator gets fewer pictures, the last one is right, nothing piles up
class Args: fps = 60
c = Pipe(3000); l = pc.Link(c)
flags = l.hello()
newest, most = pc.Newest(), [0]
class Watch(pc.Sender):
    def send(self, pic):
        super().send(pic)
        most[0] = max(most[0], len(self.waiting))
pc_sender, pc.Sender = pc.Sender, Watch
pics = [noise() for _ in range(40)] + [flat(0x1234)]
def feed():
    for p in pics:
        newest.put(p)
        time.sleep(0.02)
    time.sleep(1.5)
    l.came.put(('srecv_stop', b''))
threading.Thread(target=feed, daemon=True).start()
sys.stdout.flush()
save, sys.stdout = sys.stdout, open(os.devnull, 'w')
pc.stream(l, flags, Args, newest)
sys.stdout = save
pc.Sender = pc_sender
check('slow: the last picture is there', (c.shown() == 0x1234).all())
check('slow: some were left out', len([s for s in c.sizes if s > 30000]) < len(pics), len(c.sizes))
check('slow: never more than two on the way', most[0] == 2, most)
check('quiet: a sign of life', c.sizes[-2] == pc.HEAD.size + 4, c.sizes[-3:])
l.on = False
l.send('bye')
check('slow: the end', c.end()[0] == 0)

# --- BACK on the calculator
c = Pipe(-1); l = pc.Link(c)
s = pc.Sender(l, l.hello())
s.answers(2)
check('BACK there ends it here', s.over == 'The calculator ended it.', s.over)
l.on = False

# --- --speed
c = Pipe(); l = pc.Link(c)
save, sys.stdout = sys.stdout, open(os.devnull, 'w')
text = pc.speed(l, l.hello())
sys.stdout = save
check('--speed: a line for each', text.count('KB/s on the calculator') == 3 and all(text.count(n) == 2 for n, _, _ in pc.speed_scenes()), text)
l.on = False
l.send('bye')
check('--speed: the end', c.end()[0] == 0)

# --- pictures: shape and colours
from PIL import Image
img = Image.new('RGB', (1920, 1200), (255, 0, 0))
for scale, corner in (('fit', 0), ('fill', 0xf800), ('stretch', 0xf800)):
    p = pc.to_rgb565(np.asarray(pc.shrink(img, scale))).reshape(pc.H, pc.W)
    check('scale %s' % scale, p[0, 0] == corner and p[112, 198] == 0xf800, hex(p[0, 0]))
check('colours', [int(v) for v in pc.to_rgb565(np.array([[[0, 255, 0], [0, 0, 255], [8, 4, 8]]], np.uint8))] == [0x07e0, 0x1f, 0x0821])

print('v210recvtest: passed %d of %d' % (good, total))
sys.exit(good != total)
