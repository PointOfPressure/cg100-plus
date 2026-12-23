#!/usr/bin/env python3
"""The System app's pictures (sysapp.c, SYS2), drawn here: assets/raw/sys_pics.bin, which tools/mkraw.py packs.
    python3 tools/mksyspics.py && python3 tools/mkraw.py        [--png FILE: a sheet to look at]

Colours: only the three icon families that theme.c's recolour() lets every theme replace: blue (l strong, f light),
orange (o, p), yellow (y, c), with black (k) and the page (bg). On a lit row black and the page swap, and strong and
light swap; the solid accents L, O, Y keep the strong shade and K stays black.

The file: 256 colours (big-endian RGB565; colour 0 is not drawn; 32 used: the edges' shades fall together, no
difference to the eye, and it packs to 5.6 KB, not 9), then one byte a pixel: the menu's pictures, 84 x 42
each, a row of two (normal, lit) for every item, then the pages' small ones, 48 x 24, one under the other."""
import math, os, sys
from collections import Counter
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = {'l': (0, 109, 238), 'o': (240, 84, 0), 'y': (248, 164, 24)}
Z = {'l': (156, 210, 255), 'o': (255, 195, 156), 'y': (255, 226, 156)}
LT = {'l': 'f', 'o': 'p', 'y': 'c'}
W, K = (255, 255, 255), (0, 0, 0)
COL = {0: dict(k=K, bg=W, K=K), 1: dict(k=W, bg=K, K=K)}
for q in 'loy':
    COL[0][q] = COL[1][LT[q]] = A[q]
    COL[0][LT[q]] = COL[1][q] = Z[q]
    COL[0][q.upper()] = COL[1][q.upper()] = A[q]
class C:
    def __init__(s): s.L=[]
    def vec(s,f,r):
        q=8; M=Image.new('L',(84*q,42*q)); f(ImageDraw.Draw(M),q); s.L.append((M.resize((84,42),Image.BOX),r))
    def poly(s,p,r): s.vec(lambda d,q:d.polygon([(x*q,y*q) for x,y in p],fill=255),r)
    def rr(s,x0,y0,x1,y1,rad,r): s.vec(lambda d,q:d.rounded_rectangle((x0*q,y0*q,x1*q-1,y1*q-1),rad*q,fill=255),r)
    def box(s,x0,y0,x1,y1,rad,w,edge,fill): s.rr(x0,y0,x1,y1,rad,edge); s.rr(x0+w,y0+w,x1-w,y1-w,max(rad-w,0),fill)
    def line(s,p,r,w=2.6):
        def f(d,q):
            P_=[(x*q,y*q) for x,y in p]; h=w*q/2; d.line(P_,fill=255,width=int(w*q))
            for x,y in P_: d.ellipse((x-h,y-h,x+h,y+h),fill=255)
        s.vec(f,r)
    def dot(s,x,y,rad,r,ry=None):
        ry=ry or rad; s.vec(lambda d,q:d.ellipse(((x-rad)*q,(y-ry)*q,(x+rad)*q,(y+ry)*q),fill=255),r)
    def arc(s,x,y,rad,a,b,r,w=2.6): s.line([(x+rad*math.cos(math.radians(a+(b-a)*i/90)),y+rad*math.sin(math.radians(a+(b-a)*i/90))) for i in range(91)],r,w)
    def image(s, lit, w=84, h=42):
        im = Image.new('RGB', (w, h), COL[lit]['bg'])
        for m, r in s.L: im.paste(COL[lit][r], (0, 0), m if w == 84 else m.resize((w, h), Image.LANCZOS))
        return im
X=45
def reset():
    c=C(); c.arc(X,22,12,-125,165,'l',3.2); a=math.radians(-125); ex,ey=X+12*math.cos(a),22+12*math.sin(a)
    c.poly([(ex-7.5,ey+3.5),(ex+3.5,ey-6),(ex+4.5,ey+7)],'O'); return c
def version():
    c=C(); c.dot(X,21,16,'l'); c.dot(X,21,13.4,'f'); c.rr(X-2,18,X+2,30,0,'k'); c.dot(X,13.5,2.4,'o'); return c
def language():
    c=C(); c.poly([(56,28),(66,28),(64,38)],'l'); c.box(41,13,71,32,5,2.6,'l','f')
    c.poly([(24,24),(33,24),(25,33)],'o'); c.rr(18,4,51,26,5,'bg'); c.box(19,5,50,25,5,2.6,'o','p')
    c.rr(25,11,44,13,0,'k'); c.rr(25,17,38,19,0,'k'); c.rr(56,20,66,22,0,'k'); c.rr(54,25,66,27,0,'k'); return c
def country():
    c=C(); x,y=42,23; c.dot(x,y,16,'l'); c.dot(x,y,13.4,'f')
    c.dot(x,y,7.6,'l',15); c.dot(x,y,5.4,'f',13.4); c.rr(x-1,8,x+1,38,0,'l'); c.rr(x-15,y-1,x+15,y+1,0,'l')
    px,py=57,10; c.dot(px,py,9.2,'bg'); c.poly([(px-9,py+3),(px+9,py+3),(px,py+19)],'bg')
    c.dot(px,py,7,'O'); c.poly([(px-6.6,py+2.4),(px+6.6,py+2.4),(px,py+15)],'O'); c.dot(px,py,2.6,'bg'); return c
def display():
    c=C()
    for i in range(8):
        a=math.pi*i/4; c.line([(X+14*math.cos(a),21+14*math.sin(a)),(X+17.6*math.cos(a),21+17.6*math.sin(a))],'O',2.4)
    c.dot(X,21,10.4,'O'); c.dot(X,21,8.2,'Y'); return c
def power():
    c=C(); c.arc(X,23,13,-52,232,'k',3.2); c.line([(X,6),(X,21)],'O',3.6); return c
def battery():
    c=C(); c.rr(70,16,74,26,1,'k'); c.box(18,9,70,33,3,2.4,'k','bg')
    for i,q in enumerate('OYL'): c.rr(23+14*i,14,34+14*i,28,0,q)
    return c
def csv():
    c=C(); c.box(21,6,69,36,2,2.4,'k','bg'); c.rr(23.4,8.4,66.6,15,0,'Y'); c.rr(23.4,17,36.5,33.6,0,'f')
    for y in(15,25): c.rr(23.4,y,66.6,y+2,0,'l')
    for x in(36.5,51.5): c.rr(x,8.4,x+2,33.6,0,'l')
    return c
def capture():
    c=C(); c.dot(56,12.5,4,'Y'); c.poly([(27,32),(38,17),(45,26),(51,20),(62,32)],'f'); c.line([(27,32),(38,17),(45,26),(51,20),(62,32),(27,32)],'l',2.4)
    for sx,sy,x,y in((1,1,18,5),(-1,1,72,5),(1,-1,18,37),(-1,-1,72,37)):
        c.rr(min(x,x+9*sx),min(y,y+2*sy),max(x,x+9*sx),max(y,y+2*sy),0,'k'); c.rr(min(x,x+2*sx),min(y,y+8*sy),max(x,x+2*sx),max(y,y+8*sy),0,'k')
    return c
def user():
    c=C(); c.vec(lambda d,q:d.pieslice(((X-17)*q,21*q,(X+17)*q,55*q),180,360,fill=255),'l')
    c.vec(lambda d,q:d.pieslice(((X-14.4)*q,23.6*q,(X+14.4)*q,52.4*q),180,360,fill=255),'f'); c.rr(X-18,35.4,X+18,38,0,'l'); c.rr(X-18,38,X+18,42,0,'bg')
    c.dot(X,12,9.8,'bg'); c.dot(X,12,8.4,'o'); c.dot(X,12,5.9,'p')
    return c
def cgp():
    c=C(); c.box(22,4,46,38,3,2.4,'k','bg'); c.box(26,8,42,18,0,2,'l','f')
    for y in(22,27,32):
        for i,x in enumerate((27,32.5,38)): c.rr(x,y,x+3,y+2.6,0,'Y' if i==2 else 'k')
    c.rr(61-2,12,61+2,30,0,'O'); c.rr(52,21-2,70,21+2,0,'O'); return c
ITEMS = [reset, version, language, country, display, power, battery, csv, capture, user, cgp]       # in sysapp.c's order (names[])

def c565(c): return (c[0] >> 3) << 11 | (c[1] >> 2) << 5 | c[2] >> 3
def pixels(im, bg):
    """RGB565, None for the background; never a colour theme.c maps on its own (one green step away)"""
    d = im.load()
    v = [None if d[x, y] == bg else c565(d[x, y]) for y in range(im.height) for x in range(im.width)]
    return [p ^ 0x20 if p in (0x8410, 0x7412, 0x967f, 0x001f, 0xf800, 0xffe0, 0x07ff, 0x07e0, 0xf81f) else p for p in v]

px, spx = [], []
for f in ITEMS:
    c = f()
    a, b = [c.image(i) for i in (0, 1)]
    pa, pb = pixels(a, W), pixels(b, K)
    for y in range(42): px += pa[84 * y:84 * y + 84] + pb[84 * y:84 * y + 84]
    s = c.image(0, 48, 24)
    box = s.convert('L').point(lambda v: 255 if v < 235 else 0).getbbox()
    s = s.crop((box[0], 0, box[2], 24))         # its right edge at the cell's
    t = Image.new('RGB', (48, 24), W)
    t.paste(s, (48 - s.width, 0))
    spx += pixels(t, W)
def dist(a, b):
    return sum(((a >> s & m) * k - (b >> s & m) * k) ** 2 for s, m, k in ((11, 31, 2), (5, 63, 1), (0, 31, 2)))
n = Counter(p for p in px + spx if p is not None)
use = [c for c, _ in n.most_common()]       # the commonest, then each time the one the most pixels miss the most
pal, miss = use[:1], {c: dist(c, use[0]) for c in use}
while len(pal) < min(32, len(use)):
    pal.append(max(use, key=lambda c: miss[c] * n[c] ** .7))
    miss = {c: min(miss[c], dist(c, pal[-1])) for c in use}
pal.sort(key=lambda c: -n[c])
idx = {c: 1 + (pal.index(c) if c in pal else min(range(len(pal)), key=lambda i: dist(pal[i], c))) for c in n}
data = b''.join(c.to_bytes(2, 'big') for c in ([0] + pal + [0] * 255)[:256]) + bytes(idx[p] if p is not None else 0 for p in px + spx)
open(os.path.join(ROOT, 'assets', 'raw', 'sys_pics.bin'), 'wb').write(data)
print('sys_pics: %d colours, %d kept' % (len(n), len(pal)))
if '--png' in sys.argv:
    im = Image.new('RGB', (168, 42 * len(ITEMS)))
    for i, p in enumerate(px): im.putpixel((i % 168, i // 168), ((p >> 11) << 3, (p >> 5 & 63) << 2, (p & 31) << 3) if p is not None else (W if i % 168 < 84 else K))
    im.save(sys.argv[sys.argv.index('--png') + 1])
