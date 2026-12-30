#!/usr/bin/env python3
"""Screen Receiver for our own program: the calculator's side (lib/scrfast.c, built for the PC with the sanitizers, tests/fasthost) and the
computer's (tools/screenview_pc.py) against each other, and against the pieces read slowly here by their description.
Not here: the USB itself, the window, how fast a calculator is."""
import os, random, struct, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import screenview_pc as pc

W, H, N = pc.W, pc.H, pc.PIXELS
good = total = 0
def check(name, ok, more=''):
    global good, total
    total += 1
    good += bool(ok)
    if not ok:
        print('FAIL', name, more)

tmp = tempfile.TemporaryDirectory()
host = os.path.join(tmp.name, 'fasthost')
subprocess.run(['gcc', '-std=gnu11', '-O1', '-g', '-Wall', '-Wextra', '-Werror', '-fsanitize=address,undefined', '-fno-sanitize-recover=undefined',
                os.path.join(HERE, 'fasthost', 'fasthost.c'), os.path.join(ROOT, 'lib', 'scrfast.c'), os.path.join(ROOT, 'lib', 'scrproto.c'),
                '-o', host], check=True)


class Calc:
    def __init__(self):
        self.p = subprocess.Popen([host], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    def do(self, b, n=0):
        self.p.stdin.write(b)
        self.p.stdin.flush()
        r = self.p.stdout.read(n) if n else b''
        assert len(r) == n, 'the calculator\'s side ended: %s' % self.p.poll()
        return r
    def draw(self, pic): self.do(b'P' + pic.astype('>u2').tobytes())
    def steps(self, n=200): self.do(bytes([ord('S'), n]))
    def say(self, m): self.do(b'M' + struct.pack('>H', len(m)) + m)
    def read(self):
        n = struct.unpack('>I', self.do(b'R', 4))[0]
        return self.p.stdout.read(n) if n else b''
    def state(self): return dict(zip(('watched', 'ready', 'late', 'busy', 'waiting'), self.do(b'Q', 5)))
    def end(self):
        self.p.stdin.close()
        return self.p.wait()


def slowly(old, data):
    """the pieces by their description, a pixel at a time"""
    w, pic, i, at = [int(v) for v in np.frombuffer(data, '>u2')], [int(v) for v in old], 0, 0
    while i < len(w):
        v = w[i]; i += 1
        if v == 0xc000: continue
        if v == 0xc001:
            x, y, cw, ch, sx, sy = w[i:i + 6]; i += 6
            was = list(pic)
            for r in range(ch):
                for c in range(cw): pic[(y + r) * W + x + c] = was[(sy + r) * W + sx + c]
            continue
        n = (v & 0x3fff) + 1
        if v >> 14 == 0: pic[at:at + n] = w[i:i + n]; i += n
        elif v >> 14 == 1: pic[at:at + n] = [w[i]] * n; i += 1
        else: assert v >> 14 == 2
        at += n
        assert at <= N
    return np.array(pic, np.uint16)


rng = np.random.default_rng(7)
def flat(c): return np.full(N, c, np.uint16)
def noise(): return rng.integers(0, 65536, N, np.uint16)
def text(seed, lines=60):
    """black on white, words of a kind"""
    r = np.random.default_rng(seed)
    p = np.full((lines * 16, W), 0xffff, np.uint16)
    for l in range(lines):
        for x in range(10, 10 + int(r.integers(80, 330)), 9):
            p[l * 16 + 3:l * 16 + 13, x:x + 7] = np.where(r.random((10, 7)) < 0.4, 0, 0xffff)
    return p
def with_bar(p, y, top=20):
    """a list under a title, its scroll bar at the right"""
    s = np.full((H, W), 0xffff, np.uint16)
    s[:top] = 0x7bef
    s[top:] = p[y:y + H - top]
    s[top:, W - 6:] = 0xc618
    s[top + y // 8:top + y // 8 + 30, W - 6:] = 0
    return s.reshape(-1)


def drain(c, v, answer=True):
    """the computer reads all that waits -> bytes, moves, the last answers"""
    n, moves, ans = 0, 0, []
    while m := c.read():
        n += len(m)
        assert len(m) % 512 and len(m) < 16384, len(m)
        a = v.feed(m)
        if m[28:32] == b'area' and b'\xc0\x01' in m[48:50]: moves += 1
        if a:
            ans.append(a)
            if answer: c.say(a)
    return n, moves, ans

def follow(c, v):
    n = moves = 0
    for _ in range(60):
        c.steps(20)
        a, b, _x = drain(c, v)
        n, moves = n + a, moves + b
        s = c.state()
        if not s['busy'] and not s['waiting']: break
    return n, moves

def same(v, pic): return v.shown is not None and np.array_equal(v.shown, pic)
HELLO = pc.message('cgview')

# --- the computer's reading of pieces, against the slow one
t0, a = text(1), noise()
c, v = Calc(), pc.View()
c.draw(flat(0xffff)); c.steps()
check('nobody there: nothing said', c.read() == b'' and not c.state()['watched'])
c.say(HELLO)
m = c.read()
check('hello: "info" at once, 396 x 224', m[28:32] == b'info' and struct.unpack('<HHHH', m[44:]) == (396, 224, 0, 0), m)
v.feed(m)
n, _ = follow(c, v)
check('a white screen: whole, small', same(v, flat(0xffff)) and n < 1000, n)
c.steps()
check('nothing drawn: nothing sent, asleep', c.read() == b'' and not c.state()['busy'])
c.draw(flat(0xffff)); c.steps()
check('drawn the same again: nothing sent', c.read() == b'' and not c.state()['busy'])

one = flat(0xffff); one[0] = 3
last = flat(0xffff); last[-1] = 3
stripes = np.where(np.arange(N) % 2, 0xffff, 0).astype(np.uint16)
fours = (np.arange(N) // 4 * 77 & 0xffff).astype(np.uint16)
half = noise(); half[:N // 2] = 0
pairs = [('noise', a), ('noise again', noise()), ('the first pixel', one), ('the last pixel', last), ('stripes', stripes), ('fours', fours), ('half', half),
         ('text', with_bar(t0, 0)), ('white', flat(0xffff))]
for p in (0.002, 0.05, 0.3, 0.7):
    pairs.append(('mixed %g' % p, np.where(rng.random(N) < p, noise(), pairs[-1][1]).astype(np.uint16)))
old = v.shown.copy()
for name, pic in pairs:
    c.draw(pic)
    mine, sizes = old, []
    for _ in range(60):
        c.steps(3)
        while m := c.read():
            mine = slowly(mine, m[48:]); sizes.append(len(m))
            if r := v.feed(m): c.say(r)
        if not c.state()['busy']: break
    check('%s: the computer has it, to the pixel' % name, same(v, pic) and np.array_equal(mine, pic))
    check('%s: messages under 16 KB, never whole packets' % name, sizes and max(sizes) < 16384 and all(s % 512 for s in sizes), sizes)
    check('%s: at most 2%% above plain' % name, sum(sizes) < 2 * N * 1.02 + 200, sum(sizes))
    old = pic

# --- a list that scrolls
for dy in (16, -16, 1, 5, 64, -3):
    y = 200
    c.draw(with_bar(t0, y)); follow(c, v)
    c.draw(with_bar(t0, y + dy)); n, moves = follow(c, v)
    check('a list scrolls by %d: moved, right' % dy, same(v, with_bar(t0, y + dy)) and moves == 1, moves)
    check('... and only what is new sent', n < 3000 + abs(dy) * 800, n)

# --- pictures drawn while others go out: never half, never old at the end
c.draw(with_bar(t0, 0)); follow(c, v)
pics = [with_bar(text(i), 0) for i in range(12)]
shown = []
for i, p in enumerate(pics):
    c.draw(p); c.steps(9 + i)
    while m := c.read():
        if r := v.feed(m): shown.append(v.shown); c.say(r)
follow(c, v)
check('drawn quickly: each picture shown was one of them, whole', all(any(np.array_equal(s, p) for p in pics) for s in shown) and shown, len(shown))
check('... the last is the screen', same(v, pics[-1]))

# --- a computer that is slow to answer: two on the way, no more, then the newest
left = []
for i in range(10):
    c.draw(noise() & 3 if i % 2 else with_bar(t0, i)); c.steps()
    for _ in range(40):
        n, _m, ans = drain(c, v, answer=False)
        left += ans
        c.steps()
        if not n: break
s = c.state()
check('no answers: two pictures on the way, and no more', len(left) == 2 and not s['ready'], len(left))
c.do(b'T')
check('... for a second: said to be late', c.state()['late'] == 1)
for r in left: c.say(r)
follow(c, v)
check('... answered: goes on, nothing left over', v.shown is not None and not c.state()['late'] and not c.state()['busy'])
newest = with_bar(t0, 77); c.draw(newest); follow(c, v)
check('... and follows', same(v, newest))
c.say(pc.message('got', struct.pack('>H', 9999))); c.say(pc.message('got', b'\0')); c.say(b''); c.say(b'x' * 512); c.say(pc.message('gone', b'\0\0'))
c.draw(pics[2]); follow(c, v)
check('answers that are nonsense: nothing happens', same(v, pics[2]))

# --- the program opened again in the middle of a picture
for k in range(1, 26, 2):
    c.draw(noise()); c.steps(k)
    for _ in range(k % 3): v.feed(c.read())
    v2 = pc.View(); c.say(HELLO)
    follow(c, v2)
    p = with_bar(text(90 + k), 8); c.draw(p); follow(c, v2)
    check('a new program after %d steps: a whole picture, and it follows' % k, same(v2, p) and v2.pictures >= 2, v2.pictures)
    v = v2

# --- the cable out in the middle, and in again
for k in range(1, 26, 3):
    p = noise(); c.draw(p); c.steps(k); v.feed(c.read()); c.do(b'C')
    check('cable out after %d: quiet' % k, not c.state()['watched'] and c.state()['waiting'] == 0 and c.read() == b'')
    c.steps(); v.lost(); c.say(HELLO); follow(c, v)
    check('... in again: the screen as it is', same(v, p))
c.say(pc.message('bye')); c.draw(a); c.steps()
check('"bye": nothing more is sent', c.read() == b'' and not c.state()['watched'])

# --- random: anything in any order
bad = []
for seed in range(40):
    r = random.Random(seed)
    c2, v, pic, owed = Calc(), pc.View(), flat(0), []
    c2.draw(pic)
    was = [pic]
    for _ in range(r.randrange(40, 120)):
        w = r.randrange(12)
        if w < 3:
            k = r.randrange(5)
            pic = pic.copy()
            if k == 0: pic[r.randrange(N):] = r.randrange(65536)
            elif k == 1: pic = with_bar(t0, r.randrange(700))
            elif k == 2: pic = np.roll(pic, W * r.randrange(-40, 40))
            elif k == 3: i = r.randrange(N - 5000); pic[i:i + 5000] = noise()[:5000]
            else: pic = noise()
            c2.draw(pic); was.append(pic)
        elif w < 6: c2.steps(r.randrange(30))
        elif w < 9:
            if m := c2.read():
                if x := v.feed(m):
                    owed.append(x)
                    if not any(np.array_equal(v.shown, q) for q in was): bad.append((seed, 'half'))
        elif w < 11:
            if owed: c2.say(owed.pop(0))
        elif r.random() < 0.5: c2.say(HELLO); owed = []
        else: c2.do(b'C'); v.lost(); owed = []
    v.lost(); c2.say(HELLO); follow(c2, v)
    if not same(v, pic): bad.append((seed, 'end'))
    if c2.end(): bad.append((seed, 'exit'))
check('40 random orders: every picture whole, the last one the screen', not bad, bad[:4])

# --- on the bus: the numbers gint's own link has, so that Windows asks once
d = lambda t, i: (lambda n: c.p.stdout.read(n))(c.do(bytes([ord('D'), t, i]), 1)[0])
dev, cfg, name = d(1, 0), d(2, 0), d(3, 2)
check('bus: 07cf:6102, ff/77/0, two bulk ends of 512', dev[8:12] == bytes([0xcf, 7, 2, 0x61]) and tuple(cfg[14:17]) == (0xff, 0x77, 0) and cfg[13] == 2
      and all(cfg[i:i + 2] == b'\x07\x05' and cfg[i + 3] == 2 and cfg[i + 4] | cfg[i + 5] << 8 == 512 for i in (18, 25)), (dev, cfg))
check('bus: called fx-CG100 CG100+ Screen', name[2:].decode('utf-16le') == 'fx-CG100 CG100+ Screen' and name[0] == len(name), name)
check('no sanitizer said anything', c.end() == 0)

# --- the computer's side: what is not a picture
v = pc.View(); v.feed(pc.message('info', struct.pack('<HHHH', 396, 224, 0, 0)))
for name, data in (('odd', b'\0'), ('too many', b'\xbf\xff' * 6), ('pixels missing', b'\0\5\1\1'), ('a move outside', struct.pack('>7H', 0xc001, 0, 220, 396, 9, 0, 0)), ('unknown', b'\xc0\x09'), ('cut', b'\x40\0')):
    v.greeted = True
    r = v.feed(pc.message('area', struct.pack('>HH', 1, 3) + data))
    check('broken pieces (%s): not shown, asks anew' % name, r == b'' and not v.greeted and v.shown is None)
check('the rest of a message: nothing', v.feed(b'\1' * 700) == b'' and v.feed(b'') == b'')

# --- the thread that talks to the cable: found late, gone, found again
class Fake:
    calls = 0
    def __init__(self, which):
        Fake.calls += 1
        if Fake.calls in (1, 3): raise SystemExit('No calculator found.')
        self.c, self.n = Calc(), 0
        self.c.draw(pics[Fake.calls])
    def write(self, b): self.c.say(b)
    def read(self):
        self.n += 1
        self.c.steps(5)
        if Fake.calls == 2 and self.n > 40: raise OSError('gone')
        return self.c.read()
    def close(self): self.c.end()
import time
t = pc.Cable(None, Fake); t.start()
end = time.monotonic() + 60
while time.monotonic() < end and not same(t.view, pics[4]): time.sleep(0.05)
check('the cable: waits for it, comes back after it was out', same(t.view, pics[4]) and Fake.calls == 4, Fake.calls)
t.end()
check('... and ends', not t.is_alive())
print('v210viewtest: passed %d of %d' % (good, total))
sys.exit(good != total)
