#!/usr/bin/env python3
r"""V210NEWCORE: CGOS.g3a is replaced in a USB Flash session of the CG100+ that runs: on Casio's own OS 02.20 in cgemu, with the loader.

  - a whole new build: one box, then the new one runs, by itself, with Casio's HOME never on the panel; what was typed before the session is
    there, and Computer Science opens (its file is of the new build: the old core said "It's from another version of CG100+")
  - the same build copied again, and nothing copied: nothing more is said than before, Link as it was
  - cut off, one byte changed, gone: the running one goes on and says what to do
  - only a part of another build: no restart; the part's message says what helps, in all languages inside its box (the simulator)
  - with CG100+'s own pages in the session as well; how long the look at the file takes
The new build is this one with other marks, its parts with the same: what is compared is all that differs. The files are put there through the OS
while Casio's "Complete!" waits for a key, as v200usbtest.py does. PRIVATE: the flash stays out of the repo.
    python3 tests/v210newcoretest.py [-v]"""
import hashlib, os, re, struct, subprocess, sys, zlib
import numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
for d in (os.environ.get('CG_REAL_EMU'), os.path.expanduser('~/dev/casio-cg100-v200real/emu_go')):      # (its USB host: as v200usbtest)
    if d and os.path.exists(d + '/usb.go'):
        os.environ['CG_EMU_GO'] = d
        break
sys.path.insert(0, HERE)
import usbemu, partfiles, scratch
import v101emu as E
from PIL import Image
E.WORK = W = os.environ.get('CG_V210NEWCORE_WORK', os.path.join(HERE, 'out', 'v210newcore'))
V = '-v' in sys.argv
passed = total = 0                                                       # (64 in all)


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok: print('ok   ' + name if ok else 'FAIL %s %s' % (name, str(why)[:500]))


#--- the words, in the simulator
def sim(name, keys, **e):
    env = {k: v for k, v in os.environ.items() if not k.startswith('SIM_')}
    env.update(SIM_APP='os', SIM_TEXTLOG='1', **{k: str(v) for k, v in e.items()})
    r = subprocess.run(['../sim/build/sim'] + keys.split(), env=env, capture_output=True, timeout=120)
    return r.stderr.decode('latin1'), r.stdout, r.returncode


LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
LINK = 'CATALOG RPAR COS 8 LPAR EXE '
CS = 'CATALOG ' + ' '.join(LET[c] for c in 'TURING') + ' EXE'
BASEN = 'SQUARE TOOLS'                                                   # (Base-N's TOOLS are Computer Science's)
def said(o): return re.findall(r'^TEXT 72 \d+ (.*)$', o, re.M)
ex = ThreadPoolExecutor(int(os.environ.get('CG_USB_JOBS', '6')))
LANGS = ('en', 'fr', 'es', 'pt', 'it', 'nl')
fs = {}
for l in LANGS:
    for k, keys, e in (('new', LINK + 'EXE', dict(SIM_USB=1, SIM_NEWCORE=1)), ('bad', LINK + 'EXE', dict(SIM_USB=1, SIM_NEWCORE=2)), ('gone', LINK + 'EXE', dict(SIM_USB=1, SIM_NEWCORE=3)),
                       ('part', BASEN, dict(SIM_NOPART='cs=2'))):
        fs[l, k] = ex.submit(sim, l + k, keys, SIM_LANG=l, **e)
sims = {k: f.result() for k, f in fs.items()}
WORDS = {'new': ['CG100+ was updated.', 'It starts again now.'], 'bad': ["CG100+'s file is damaged", 'Repair it with Casio Unlocked'], 'gone': ["CG100+'s file is missing", 'Repair it with Casio Unlocked']}
for k, w in WORDS.items(): check('%s: its words' % k, said(sims['en', k][0])[-2:] == w, said(sims['en', k][0]))
t = ' '.join(said(sims['en', 'part'][0]))
check('a part of another build: what helps', "Computer Science is from another version of CG100+ Exit CG100+ and open it again. If this comes back, repair it with Casio Unlocked" in t, t)
for (l, k), (o, scr, rc) in sims.items():
    p = np.frombuffer(scr[-384 * 216 * 3:], 'u1').reshape(216, 384, 3)
    inside = [i for i in range(40, 216) if (p[i, 40:350] >= 248).all(1).mean() > .5]                       # the box's rows
    clear = p[inside[0]:inside[-1] + 1, 348:354] if inside else p[:0]                                      # (between the longest line and the frame)
    here, en = said(o), said(sims['en', k][0])
    check('%s, %s: in its box, whole' % (l, k), rc == 0 and len(here) >= 2 and len(clear) and (clear >= 248).mean() > .9 and len(inside) > 18 * len(here) - 6
          and (l == 'en' or not set(here) & set(en)), (here, len(inside)))
for k, n in (('new', 'EXE EXE'), ('bad', 'EXE EXE')):
    o, _, rc = sim('leave' + k, LINK + n, SIM_USB=1, SIM_NEWCORE={'new': 1, 'bad': 2}[k])
    check('%s: %s' % (k, 'left with code 3, which starts it again' if k == 'new' else 'it goes on'), rc == (3 if k == 'new' else 0), rc)

#--- on the OS
G3A = os.path.abspath(E.NORMAL)
miss = E.missing() + [p for p in (E.EMU_GO + '/usb.go', G3A) if not os.path.exists(p)]
if miss:
    print('not run: missing', *miss)
    print('v210newcoretest: passed %d of %d' % (passed, 64))
    sys.exit(1)
os.makedirs(os.path.join(W, 'shots'), exist_ok=True)
for f in os.listdir(os.path.join(W, 'shots')): os.remove(os.path.join(W, 'shots', f))
E.build()
EMU = usbemu.build(W)
def P(n): return os.path.join(W, 'shots', n + '.png')
def pic(n): return np.asarray(Image.open(P(n)).convert('RGB')).astype(int) if os.path.exists(P(n)) else np.zeros((224, 396, 3), int)


def variant(name, b):
    p = os.path.join(W, name)
    if not os.path.exists(p) or open(p, 'rb').read() != b: open(p, 'wb').write(b)
    return p
def summed(b):
    """a .g3a with its sums right (fxgxa's: every byte but the sum itself, at 0x20 and at the end)"""
    b = bytearray(b)
    b[0x20:0x24] = b[-4:] = b'\0' * 4
    b[0x20:0x24] = b[-4:] = struct.pack('>I', sum(b))
    return bytes(b)


sys.path.insert(0, '../tools')
import packcore
core = open(G3A, 'rb').read()
check('the sums of a .g3a are what the test takes them for', summed(core) == core)
def packed(b):
    """V210PACK: it is packed again, as build.sh does it"""
    b = summed(b)
    k = os.path.join(W, 'packed-%s' % hashlib.sha256(b + open('../tools/packcore.py', 'rb').read()).hexdigest()[:16])
    if not os.path.exists(k): open(k, 'wb').write(packcore.pack(b))
    return open(k, 'rb').read()
raw = packcore.unpack(core)
mark = re.search(rb'CGSET:([0-9a-f]{8})', core).group(1)
build = re.search(rb'CGBUILD:([^\0]+)', core).group(1)
NEW = variant('new.g3a', packed(raw.replace(b'CGSET:' + mark, b'CGSET:0123abcd').replace(b'CGBUILD:' + build, b'CGBUILD:' + b'N' * len(build))))
CORE_ONLY = variant('coreonly.g3a', packed(raw.replace(b'CGBUILD:' + build, b'CGBUILD:' + b'N' * len(build))))
CUT = variant('cut.g3a', open(NEW, 'rb').read()[:900000])
b = bytearray(open(NEW, 'rb').read()); b[0x7000 + 765432] ^= 0x10
FLIP = variant('flip.g3a', bytes(b))
def part(p, to):
    b = bytearray(open(p, 'rb').read())
    if b[16:24] != mark: return p
    b[16:24], b[92:96] = to, b'\0' * 4
    b[92:96] = struct.pack('>I', zlib.crc32(bytes(b[:struct.unpack('>I', b[12:16])[0]])))
    return variant(to.decode() + '_' + os.path.basename(p), bytes(b))
CSP = next(p for p, n in partfiles.of(G3A) if n == '.CGCS.CGP')
CSNEW = part(CSP, b'0123abcd')
b = bytearray(open(CSNEW, 'rb').read()); b[-200] ^= 1
CSOTHER = variant('other_CGCS.CGP', bytes(b))                           # (its code is not this build's)

S = E.installed(G3A, 'newcore', E.TOUR_START_OFF)
ELF = '../build-cg/cgos'
# (_cg_build_id at its place in RAM: its page may not have been used yet, and is in no TLB then; the loader puts the file's code under the 64 KB before 8C7F0000)
ID = '%x' % (((0x8C7F0000 - (len(raw) - 0x7000)) & ~0xFFFF) + int(usbemu.symbol(ELF, '_cg_build_id'), 16) - 0x300000)
FILLER = '802A77EA'                                                    # (v200usbtest.py: Casio's pages, whose last box waits for a key)
w = lambda keys, ms=700: ' '.join('%s wait=%d' % (k, ms) for k in keys.split()) + ' '
SUM = w('OK', 1500) + w('1 PLUS 2 EXE') + w('HOME', 1500)
CALC = w('OK', 1500)                                                   # (what the sum before the session left)
IDS = 'peek=%s:24 ' % ID
def session(n, put, first=''):
    a = 'load=%s wait=500 ' % S + SUM + first + w(LINK) + 'panel=%s cable=1 wait=700 EXE wait=5000 ' % P(n + '-link')
    z = 'seqname=%s ' % P(n + '-s')[:-4]
    if first == CASIO: z = 'cable=0 wait=3500 %s ' % put + z + 'mark=over down=EXE seq=10:10 up=EXE seq=10:800 '
    else: z += 'cable=0 mark=over seq=10:1150 '                        # (our own pages: no last box of Casio's, it goes on by itself)
    return a + z + 'panel=%s ' % P(n + '-after') + IDS
CASIO = 'poke=%s:0009 ' % FILLER
HOMEKEYS = w('HOME', 1500)
def cs(n): return w(CS, 900) + 'wait=2000 panel=%s ' % P(n + '-cs')
def put(p, n): return 'put=%s:%s' % (p, n)
jobs = {
    'same': session('same', put(G3A, 'CGOS.g3a'), CASIO) + HOMEKEYS + 'panel=%s ' % P('same-home') + CALC + 'panel=%s ' % P('same-calc') + HOMEKEYS + cs('same'),
    'nothing': session('nothing', '', CASIO),
    'new': session('new', put(CSNEW, '.CGCS.CGP') + ' ' + put(NEW, 'CGOS.g3a'), CASIO) + CALC + 'panel=%s ' % P('new-calc') + HOMEKEYS + cs('new'),
    'coreonly': session('coreonly', put(CORE_ONLY, 'CGOS.g3a'), CASIO),
    'cut': session('cut', put(CUT, 'CGOS.g3a'), CASIO) + w('EXE', 1500) + 'panel=%s ' % P('cut-9'),
    'flip': session('flip', put(FLIP, 'CGOS.g3a'), CASIO) + w('EXE', 1500) + 'panel=%s ' % P('flip-9'),
    'gone': session('gone', 'del=CGOS.g3a', CASIO) + w('EXE', 1500) + 'panel=%s ' % P('gone-9'),
    'parts': session('parts', put(CSOTHER, '.CGCS.CGP'), CASIO) + HOMEKEYS + cs('parts'),
    'own-same': session('own-same', '') + 'EXE wait=1500 panel=%s ' % P('own-same-9'),
    'own-new': session('own-new', '', 'poke=%s:58 ' % ID),              # (what runs is another build than the file: a letter of its name)
    'time': 'load=%s wait=500 ' % S + w(LINK) + 'cable=1 wait=700 EXE wait=5000 who=%s who=%s cable=0 wait=4000' % (usbemu.symbol(ELF, '_file_pages'), usbemu.symbol(ELF, '_os_status')),
    'casio': 'load=%s wait=500 os=%s' % (E.base(), P('casio')),
}
out = dict(zip(jobs, ex.map(lambda k: usbemu.drv(EMU, W, E.FLASH, jobs[k]), jobs)))
if os.environ.get('CG_USB_KEEP'): open(os.path.join(W, 'out.txt'), 'w').write('\n'.join('=== %s\n%s' % i for i in out.items()))
def ids(k):
    m = re.findall(r'^peek \w+ ((?:\w\w ?)+)', out[k], re.M)
    return bytes.fromhex(m[-1].replace(' ', '')) if m else b''
def seq(k): return sorted(f for f in os.listdir(os.path.join(W, 'shots')) if f.startswith(k + '-s-'))
def box(p, y=80): return bool((p[y:y + 4, 60:340] >= 248).all())        # (the empty strip over a box's first line; no other screen here has one)
MINE, OTHER = ('CGBUILD:' + build.decode())[:24].encode(), b'CGBUILD:' + b'N' * 16
for k in jobs: check(k + ': no fault', 'FAULT' not in out[k] and 'panic' not in out[k], out[k][-300:])
for k in ('same', 'nothing', 'own-same'):
    check(k + ': the one that ran runs on, Link is there, nothing said', ids(k) == MINE and (pic(k + ('-9' if k == 'own-same' else '-after'))[78:] == pic(k + '-link')[78:]).mean() > .99, (ids(k), k))
check('own-same: "Complete!" as ever', box(pic('own-same-after')) and (pic('own-same-after') != pic('gone-after')).any())
at = {a: [float(x) for x in re.findall(r'^who 0*%s ([\d.]+)' % usbemu.symbol(ELF, a).lstrip('0'), out['time'], re.M)] for a in ('_file_pages', '_os_status')}
look = min(at['_os_status'], default=1e9) - min(at['_file_pages'], default=0)
check('the look at the file takes under 250 ms (154 on 27 Dec), after a page that is up for a second', 0 < look < 250, look)
for k in ('new', 'coreonly', 'own-new'):
    check(k + ': the build in the storage runs', ids(k) == (MINE if k == 'own-new' else OTHER), ids(k))
    shots = [pic(f[:-4]) for f in seq(k)]
    check(k + ': the box, then HOME', any(box(p) for p in shots) and not box(pic(k + '-after')) and (pic(k + '-after')[30:] == pic('same-home')[30:]).mean() > .99, (len(shots), float((pic(k + '-after')[30:] == pic('same-home')[30:]).mean())))
    cas = pic('casio')[:216, :384] if pic('casio').shape[0] >= 216 else None
    check(k + ': Casio\'s HOME was not on the panel', cas is not None and not any((p[24:216, 6:390] == cas[24:216]).all(2).mean() > .97 for p in shots))
check('new: what was typed before is there', (pic('new-calc') != pic('same-calc')).any(2).sum() < 60 and (pic('new-calc')[30:120] < 100).all(2).sum() > 100)                       # (but the cursor, which blinks)
check('new: Computer Science opens', (pic('new-cs') == pic('same-cs')).all() and not box(pic('new-cs')), int((pic('new-cs') != pic('same-cs')).sum()))
for k in ('cut', 'flip', 'gone'):
    check(k + ': the one that ran runs on, and says so', ids(k) == MINE and box(pic(k + '-after')) and (pic(k + '-9')[78:] == pic(k + '-link')[78:]).mean() > .99, ids(k))
check('cut and one byte changed: the same words; gone: others', (pic('cut-after') == pic('flip-after')).all() and (pic('cut-after') != pic('gone-after')).any())
check('parts: no restart, Computer Science says why', ids('parts') == MINE and box(pic('parts-cs'), 61) and not box(pic('parts-after')), ids('parts'))
print('v210newcoretest: passed %d of %d' % (passed, total))
