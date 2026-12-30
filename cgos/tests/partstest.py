#!/usr/bin/env python3
"""V200CORE: the parts that are files of their own (src/parts.h, docs/ARCHITECTURE.md), on the calculator build in cgemu
with Casio's OS and the loader that came out with 1.0.0: opened from storage, and what happens with a file that is not
there, from another build, damaged, cut off, or replaced while its part is open; with several parts open, and with no memory left.
    tests/partstest.py [-v] [giac]       giac: with giac's file in storage too (giacparttest.py is about that one)
Prints 'passed N of M'."""
import json, os, re, struct, sys, zlib
GIAC = 'giac' in sys.argv[1:]
os.environ['CG_V200ANIM_WORK'] = os.path.join(os.environ.get('CG_V200ANIM_WORK') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'), 'partsgiac' if GIAC else 'partsemu')      # (the two run at once)
from concurrent.futures import ThreadPoolExecutor
import partfiles
import v200animemu as A
VERB = '-v' in sys.argv
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info if not ok or VERB else ''))

CG = os.path.join(A.HERE, '..')
DIR, G3A, ELF = CG, A.E.GIAC if GIAC else A.E.NORMAL, A.ELF
need = [p for p in A.missing() + [G3A, ELF, DIR + '/parts.json'] if not os.path.exists(p)]
if need:
    print('needs: %s' % need)
    sys.exit(1)
A.build()
def sym(n):
    try: return A.sym(n, ELF)
    except KeyError: return min((not k.startswith(n + '.lto_priv'), v) for k, v in A._sym[ELF].items() if k.startswith(n + '.'))[1]      # (link-time optimised: name.lto_priv.0, before a function's own static name.2)
FILE = {'casio': '.CGCASIO.CGP', 'py194': '.CGPY194.CGP', 'python': '.CGPYTHON.CGP', 'numpy': '.CGNUMPY.CGP', 'maths': '.CGMATHS.CGP', 'further': '.CGFURTH.CGP', 'sciences': '.CGCHEM.CGP', 'forms': '.CGFORMS.CGP', 'biology': '.CGBIO.CGP', 'physics': '.CGPHYS.CGP', 'gcse': '.CGGCSE.CGP', 'cs': '.CGCS.CGP', 'disc': '.CGDISC.CGP', 'diff': '.CGDIFF.CGP', 'apps': '.CGAPPS.CGP', 'test': '.CGTEST.CGP', 'practise': '.CGPRACT.CGP', 'docs': '.CGDOCS.CGP', 'cas': '.CGCAS.CGP', 'show': '.CGSHOW.CGP', 'units': '.CGUNITS.CGP', 'econ': '.CGECON.CGP'}
UNLISTED = [f for f, i in json.load(open(os.path.join(CG, 'parts-info.json')))['parts'].items() if not i.get('listed', True)]     # being made: no installer is told of it
def setting(n):                         # its number in set_v (settings.h's list, in order)
    import onbcfg
    return onbcfg.settings().index(n)
data = lambda f: open(os.path.join(DIR, f), 'rb').read()

#--- the files as the format says (docs/ARCHITECTURE.md)
j = json.load(open(DIR + '/parts.json'))
core = open(G3A, 'rb').read()
if not GIAC: check('the core is under what every loader copies to RAM', len(core) - 0x7000 <= 0x370000, len(core))
check('the core has the mark once', set(re.findall(rb'CGSET:([0-9a-f]{8})', core)) == {j['set'].encode()})
check('every part has its file', sorted([p['file'] for p in j['parts']] + UNLISTED) == sorted(f for f in os.listdir(DIR) if f.endswith('.CGP')))
# as in part_list, the files that no installer is told of too: [(pack, file)]
packs = [(n, f) for f, names in re.findall(r'(CG\w+\.CGP)=(\S+)', re.search(r'\n  PARTS (.*)', open(CG + '/CMakeLists.txt').read())[1]) for n in names.split(',')]
for p in j['parts']:
    b = data(p['file'])
    size, head = struct.unpack('>II', b[8:16])
    n = struct.unpack('>H', b[64:66])[0]
    check('%s: header' % p['file'], b[:8] == b'CGPARTS\x01' and size == len(b) == p['size'] and head == 96 + 32 * n and b[16:24].decode() == p.get('mark', j['set']))
    check('%s: sums' % p['file'], struct.unpack('>I', b[92:96])[0] == zlib.crc32(b[:92] + b'\0' * 4 + b[96:head]) and struct.unpack('>I', b[68:72])[0] == zlib.crc32(b[head:]))
    for i in range(n):
        at, zlen, ln, crc, _ = struct.unpack('>5I', b[96 + 32 * i + 12:96 + 32 * i + 32])
        check('%s: part %d' % (p['file'], i), at + zlen <= len(b) and zlib.crc32(b[at:at + zlen]) == crc and at % 4 == 0)

#--- on the emulated calculator
LET = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'XTT FRAC SQRT POW SQUARE EXP COMMA SIN COS TAN LPAR RPAR 7 8 9 4 5 6 MUL DIV 1 2 3 PLUS MINUS 0'.split()))
word = lambda w: ['press=CATALOG', 'wait=900'] + [x for c in w for x in ('press=' + LET[c], 'wait=900')]
# how each file is opened from HOME, and a pack that is open then
CASON = ['poke=%x:01' % (sym('set_v') + setting('SI_CASHOME'))]        # CAS (Experimental) and its documents are off by default
OPEN = {'casio': ['press=2', 'wait=2500'],
        'python': ['press=POW', 'wait=2500', 'press=NEXTTAB', 'wait=4500'],
        'numpy': ['press=POW', 'wait=2500', 'press=NEXTTAB', 'wait=4500'],       # (with the script that imports it, below)
        'maths': word('TANGENT') + ['press=OK', 'wait=3500'],
        'sciences': word('TITRATION') + ['press=OK', 'wait=2500'],
        'forms': word('TITRATION') + ['press=OK', 'wait=2500'],       # (what draws them: a file of its own)
        'further': word('EIGENV') + ['press=OK', 'wait=3500'],
        'biology': word('MITOTIC') + ['press=OK', 'wait=2500'],
        'physics': word('PHOTON') + ['press=DOWN', 'wait=600', 'press=OK', 'wait=2500'],
        'gcse': ['poke=%x:02' % (sym('set_v') + setting('SI_SUBJ') + 6)] + word('TAGGED') + ['press=OK', 'wait=2500'],       # (GCSE Maths is taken, with AQA)
        'cs': word('TURING') + ['press=OK', 'wait=2500'],
        'disc': word('KRUSKAL') + ['press=OK', 'wait=2500'],
        'diff': word('EPIDEMIC') + ['press=OK', 'wait=2500'],
        'apps': ['press=COMMA', 'wait=2500'],
        'show': word('INTEGRAL') + ['press=DOWN', 'wait=600', 'press=OK', 'wait=2500'],
        'test': word('SELF') + ['press=OK', 'wait=2500'],
        'practise': word('PRACT') + ['press=OK', 'wait=2500'],
        'docs': CASON + [x for k in 'CATALOG 7 MINUS OK TOOLS 4'.split() for x in ('press=' + k, 'wait=1500')],
        'cas': CASON + word('CAS') + ['press=OK', 'wait=2500'],
        'units': ['press=1', 'wait=1500', 'press=SHIFT', 'wait=600', 'press=VARIABLE', 'wait=1500'],
        'econ': word('ECON') + ['press=OK', 'wait=2500']}
PACK = {'casio': 'prob', 'python': 'pyplus', 'numpy': 'numpy', 'maths': 'solve', 'further': 'furth', 'sciences': 'chem', 'forms': 'sci', 'biology': 'bio', 'physics': 'phys', 'gcse': 'gcse', 'cs': 'cs', 'disc': 'disc', 'diff': 'diff', 'apps': 'apps', 'test': 'test', 'practise': 'pract', 'docs': 'docs', 'cas': 'casapp', 'show': 'show', 'units': 'units', 'econ': 'econ'}
DONE = ['peek=%x:4' % sym('late_%s_done' % n) for n, _ in packs]
WHYS = ['peek=%x:%d' % (sym('part_failed'), len(packs))]
def peeks(o): return [int(x.replace(' ', ''), 16) for x in re.findall(r'^peek \w+ ((?:\w\w ?)+)', o, re.M)]
def calls(o):                           # when a watched function was called (the emulator can stop twice at one call, a slice of 1 ms apart)
    t = sorted({float(t) for t in re.findall(r'^BP \w+ ([\d.]+) ', o, re.M)})
    return [x for i, x in enumerate(t) if not i or x - t[i - 1] > 1.5]
AHEAD = {n for n, f in packs if f in ('CGCASIO.CGP', 'CGAPPS.CGP', 'CGFORMS.CGP')}      # HOME opens these while it waits for a key (parts_ahead; packcoreemutest.py is about it)
def opened(v): return {n for (n, _), x in zip(packs, v) if x} - AHEAD
def why(v, n): return v >> 8 * (len(packs) - 1 - [p for p, _ in packs].index(n)) & 255
# (how the test knows that a script ran, and ran right: 'right' ends in an error if the sum is wrong, 'wrong' if it is right)
SCRIPTS = {k: os.path.join(A.WORK, 'job_%s.py' % k) for k in ('right', 'wrong')}
NUMPY = os.path.join(A.WORK, 'job_numpy.py')
open(NUMPY, 'w').write('import numpy as np\nprint(np.arange(9).sum())\ninput()\n')          # (it waits: the part is held until the script ends)
for k, f in SCRIPTS.items(): open(f, 'w').write('n=0\nfor i in range(300): n+=i*i\nprint(n)\nif n%s8955050: 1/0\n' % ('!=' if k == 'right' else '=='))
def other(good):
    b = bytearray(good)
    b[16:24] = b'00000000'
    b[92:96] = b'\0' * 4
    head = struct.unpack('>I', b[12:16])[0]
    for i in range(struct.unpack('>H', b[64:66])[0]): b[struct.unpack('>I', b[96 + 32 * i + 12:96 + 32 * i + 16])[0] + 100] ^= 1       # (its code is not this build's)
    b[92:96] = struct.pack('>I', zlib.crc32(bytes(b[:head])))
    return bytes(b)
def damaged(good):
    b = bytearray(good)
    for i in range(struct.unpack('>H', b[64:66])[0]):
        at, zlen = struct.unpack('>II', b[96 + 32 * i + 12:96 + 32 * i + 20])
        b[at + zlen // 2] ^= 0x10
    return bytes(b)
MAKE = {'there': lambda g: g, 'missing': None, 'other': other, 'damaged': damaged, 'short': lambda g: g[:len(g) // 4], 'empty': lambda g: b'\0' * 40}
WHY = {'there': 0, 'missing': 1, 'other': 2, 'damaged': 3, 'short': 3, 'empty': 3}
def variant(name, f):
    p = os.path.join(A.WORK, '%s_%s' % (name, f))
    b = MAKE[name](data(f))
    if not os.path.exists(p) or open(p, 'rb').read() != b: open(p, 'wb').write(b)
    return p
def state(files=True, started=True):
    """CG100+'s HOME with every part installed, or with none; started=False: the OS's menu, CG100+ not started yet"""
    return A.installed('p_%d_%d' % (files, started), {}, g3a=G3A, files=((SCRIPTS['right'], 'module.py'),) + ((partfiles.GIAC_FILE, '.CGGIAC.CGP'),) * GIAC + (tuple((variant('there', f), f) for f in FILE.values()) if files else ()), start=started, parts=False)
START = ['launch=CGOS.g3a', 'wait=2500']
def with_(name, which, more=()):
    """the driver's steps to CG100+'s HOME with every part installed, but which's file as name says (more: and these files)"""
    if name == 'there' and not more: return ['load=' + state()]
    put = [] if name == 'there' else [(variant(name, FILE[which]), FILE[which])] if name != 'missing' else [(variant('there', f), f) for w, f in FILE.items() if w != which]
    return ['load=' + state(name != 'missing', False), 'wait=1000'] + ['put=%s:%s' % p for p in put + list(more)] + START

def run_python(name, plus, script='right'):
    shot = os.path.join(A.WORK, 's_%s_%d_%s.png' % (name, plus, script))
    o = A.drv(*with_(name, 'python' if plus else 'py194', [(SCRIPTS[script], 'module.py')] if script != 'right' else []), 'poke=%x:%s' % (sym('os_extras'), '01' if plus else '00'),
              *OPEN['python'], *DONE, 'peek=%x:1' % sym('mpy_ok'), *WHYS, 'shot=' + shot)
    return peeks(o), o
def run_other(name, which):
    o = A.drv(*with_(name, which, [(NUMPY, 'module.py')] if which == 'numpy' else ()), *OPEN[which], *DONE, *WHYS, 'shot=%s/s_%s_%s.png' % (A.WORK, name, which))
    return peeks(o), o
for a in ((), (False,), (True, False), (False, False)): state(*a)
names = ['there', 'missing', 'other', 'damaged'] + ([] if GIAC else ['short', 'empty'])
jobs = [('py', n, p, 'right') for n in names for p in ((1,) if GIAC and n != 'there' else (1, 0))] + [('py', 'there', p, 'wrong') for p in (1, 0)]
jobs += [('of', n, w) for n in names for w in ('casio', 'numpy', 'maths', 'further', 'sciences', 'forms', 'biology', 'physics', 'gcse', 'cs', 'disc', 'diff', 'apps', 'test', 'practise', 'docs', 'cas', 'show', 'units', 'econ') if n != 'missing']
ex = ThreadPoolExecutor(int(os.environ.get('CG_PARTS_JOBS', '4')))
for job, (v, o) in zip(jobs, ex.map(lambda a: (run_python if a[0] == 'py' else run_other)(*a[1:]), jobs)):
    kind, name, arg, *script = job
    n = len(packs)
    if kind == 'py':
        pack, w = 'pyplus' if arg else 'python', '%s, %s' % (name, '1.29' if arg else '1.9.4')
        if len(v) < n + 2: check(w + ': ran', False, o[-300:]); continue
        if script == ['wrong']: check(w + ': the sum is right (2)', v[n] == 0, v); continue
        if name == 'there': check(w + ': the sum is right (1)', v[n] == 1, v)
    else:
        pack, w = PACK[arg], '%s, %s' % (name, FILE[arg])
        if len(v) < n + 1: check(w + ': ran', False, o[-300:]); continue
    check(w + ': no crash', 'FAULT' not in o, o[-400:])
    check(w + (': opened' if not WHY[name] else ': not opened'), (pack in {n for (n, _), x in zip(packs, v) if x}) == (not WHY[name]), v)
    check(w + ': why', why(v[-1], pack) == WHY[name], v)

#--- a file that isn't there: no row of it in the search, and no message; storage is asked when an app is opened or the search, not at each key
rows = '%x' % sym('part_seen')
fr = ['%x' % sym(n) for n in ('file_read_part', 'file_find')]
o = A.drv('load=' + state(False), 'slice=1', *['bpt=%s:50' % f for f in fr], 't0', 'press=CATALOG', 'wait=900', 'peek=%s:%d' % (rows, len(packs)), *word('TITR')[2:], *DONE, 'shot=%s/s_none.png' % A.WORK)
v = peeks(o)
hits = calls(o)
check('nothing installed: the search has looked once', v[:1] == [int('02' * len(packs), 16)] and len(hits) == 1 and hits[0] < 900, (v, hits))
check('nothing installed: nothing opened', not any(v[1:]) and 'FAULT' not in o, v)
o = A.drv('load=' + state(), 'slice=1', *['bpt=%s:50' % f for f in fr], 't0', *word('TITR'), *DONE)
check('all installed: the search opens no part, and HOME had looked for its icons', len(peeks(o)) == len(packs) and not opened(peeks(o)) and not calls(o), o[-300:])
o = A.drv(*with_('missing', 'python'), 'press=POW', 'wait=2500', 'press=NEXTTAB', 'wait=2000', 'press=OK', 'wait=1000', 'slice=1', *['bpt=%s:50' % f for f in fr], 't0',
          *[x for k in '1234' for x in ('press=' + k, 'wait=500')])
check('missing: no file calls at a key', 't0' in o and not calls(o), o[-300:])

#--- the numbers on the full-screen menus are the core's: Database and Distribution don't open Geometry and Financial's file (V200KIN173)
o = A.drv('load=' + state(), 'press=SQRT', 'wait=2500', 'press=HOME', 'wait=1500', 'press=3', 'wait=1500', *DONE)
check('a menu with numbers opens nothing of the subjects', len(peeks(o)) == len(packs) and not opened(peeks(o)) and 'FAULT' not in o, o[-300:])

#--- Calculate: a plain sum opens nothing and reads nothing; an equation opens the symbolic maths once; without it, one message and the sum before stands
keys = lambda s: [x for k in s.split() for x in ('press=' + k, 'wait=400')]
SUM, EQ = keys('1 PLUS 2 EXE') + ['wait=1500'], keys('XTT SQUARE SHIFT LPAR 9 EXE') + ['wait=3500']
reads = ['slice=1', *['bpt=%s:50' % f for f in fr], 't0']
o = A.drv('load=' + state(), 'press=OK', 'wait=2500', *reads, *SUM, *DONE)
check('a plain sum opens nothing, reads nothing', not opened(peeks(o)) and 't0' in o and not calls(o), o[-300:])
o = A.drv('load=' + state(), 'press=OK', 'wait=2500', *EQ, *DONE, *reads, *EQ, *DONE, 'peek=%x:4' % sym('cas_ans_len'), 'shot=%s/s_calc.png' % A.WORK)
v = peeks(o)
check('an equation in Calculate opens the symbolic maths only', len(v) == 2 * n + 1 and opened(v[:n]) == {'cas'} == opened(v[n:2 * n]) and 'FAULT' not in o, (v, o[-300:]))
check('... has a symbolic Ans, and the second reads nothing', 0 < v[-1] < 4096 and not calls(o), (v, o[-300:]))
o = A.drv('load=' + state(False), 'press=OK', 'wait=2500', *SUM, *EQ, 'press=BACK', 'wait=600', *DONE, 'peek=%x:4' % sym('cas_ans_len'), 'shot=%s/s_calc_none.png' % A.WORK)
v = peeks(o)
check('... and without its file nothing is opened, Ans stays the number', len(v) == n + 1 and not opened(v[:n]) and v[-1] == 0xffffffff and 'FAULT' not in o, (v, o[-300:]))

o = A.drv(*with_('missing', 'maths'), 'poke=%x:01' % (sym('set_v') + setting('SI_HOMEQ')), 'press=HOME', 'wait=1500', 'press=BACK', 'wait=600', 'bpt=%x:9' % sym('can_not'), 't0', 'press=0', 'wait=1500', *DONE, 'shot=%s/s_question_none.png' % A.WORK,
          'press=BACK', 'wait=600', *SUM, *DONE)
check('Question without its file: said once, and CG100+ goes on', len(calls(o)) == 1 and len(peeks(o)) == 2 * n and not opened(peeks(o)[:n]) and 'FAULT' not in o, o[-300:])

#--- its file is replaced by another build's, taken away or put there while CG100+ runs (its own file functions do it: a script may not touch these files)
def swapped(name, which, before, after):
    """before: keys; then which's file becomes name's; after: keys. The file is put there under another name and renamed by a call of file_rename"""
    f = FILE[which]
    path = [(variant('there', f), 'OTHER.TMP')] if name == 'comes' else [(variant(name, f), 'OTHER.TMP')] if name != 'missing' else []
    calls = ([] if name == 'comes' else ['call=%x@%x:%s' % (sym('file_delete'), sym('key_wait_timeout'), f)]) + (['call=%x@%x:OTHER.TMP,%s' % (sym('file_rename'), sym('key_wait_timeout'), f)] if path else [])
    return A.drv(*with_('missing' if name == 'comes' else 'there', which, path), *before, *DONE, *calls, *after, *DONE, *WHYS, 'shot=%s/s_swap_%s_%s.png' % (A.WORK, name, which))
line = [x for k in ('1', 'PLUS', '2', 'EXE') for x in ('press=' + k, 'wait=300')] + ['wait=2500']
for name in ('missing', 'other'):
    o = swapped(name, 'python', OPEN['python'], line)
    v = peeks(o)
    check('its file %s while it is open: it goes on' % name, len(v) == 2 * n + 1 and 'pyplus' in opened(v[:n]) and 'pyplus' in opened(v[n:]) and 'FAULT' not in o and o.count('call ok') == (1 if name == 'missing' else 2), (v, o[-300:]))
    o = swapped(name, 'python', [], OPEN['python'])
    v = peeks(o)
    check('its file %s before it is opened: said' % name, len(v) == 2 * n + 1 and not opened(v[n:]) and why(v[-1], 'pyplus') == WHY[name] and 'FAULT' not in o, (v, o[-300:]))
o = swapped('comes', 'sciences', word('TITR') + ['press=BACK', 'wait=900'], OPEN['sciences'])
v = peeks(o)
check('a file that comes while CG100+ runs is found', len(v) == 2 * n + 1 and 'chem' in opened(v[n:]) and 'FAULT' not in o, (v, o[-300:]))

#--- the core's own file is taken away while it runs (as when the loader got it over the cable, with no file at all), or has another name
if not GIAC:
    o = A.drv('load=' + state(), 'call=%x@%x:CGOS.g3a' % (sym('file_delete'), sym('key_wait_timeout')), 'ls', *OPEN['sciences'], *DONE)
    check("the core's file is gone while it runs: parts open", 'call ok 0' in o and 'chem' in opened(peeks(o)) and 'FAULT' not in o, o[-300:])
    o = A.drv('load=' + state(True, False), 'wait=1000', 'put=%s:PLUS.g3a' % G3A, 'launch=PLUS.g3a', 'wait=2500', *OPEN['sciences'], *DONE)
    check('the core under another name: parts open', 'launch PLUS.g3a settled true' in o and 'chem' in opened(peeks(o)) and 'FAULT' not in o, o[-300:])

#--- several at once, one after the other from HOME; storage is written in between (the settings, the script), what is open still runs
every = [x for w in ('maths', 'python', 'sciences', 'maths') for x in OPEN[w] + DONE + ['shot=%s/s_all_%s.png' % (A.WORK, w), 'press=HOME', 'wait=1500']]
o = A.drv('load=' + state(), *every)
v, n = peeks(o), len(packs)
got = [opened(v[i:i + n]) for i in range(0, len(v), n)]
# (V210PARTERR: Python's, the longest unused, may go when the search opens: trim, parts.c)
check('two files open at once', len(got) == 4 and {'solve', 'chem'} <= got[2] and 'pyplus' in got[1] and 'FAULT' not in o, (got, o[-300:]))
check('one after the other: each opens, closing what it needs the memory of', len(got) == 4 and 'solve' in got[0] and 'pyplus' in got[1] and 'solve' in got[3], got)

#--- no memory: what is open and not in use is closed; too little even then is said, and all goes on once there is memory again
o = A.drv('load=' + state(), 'peek=%x:32' % sym('arenas'))
ptrs = struct.unpack('>8I', bytes.fromhex(re.search(r'^peek \w+ ((?:\w\w ?)+)', o, re.M).group(1).replace(' ', '')))
ptrs = [p for p in ptrs if p]
o = A.drv('load=' + state(), *['peek=%x:20' % p for p in ptrs])
arenas = [struct.unpack('>5I', bytes.fromhex(x.replace(' ', ''))) for x in re.findall(r'^peek \w+ ((?:\w\w ?)+)', o, re.M)]
def const(a, n):
    """n bytes at a in the build's own file. (V210SIGNS: not from the emulated calculator: a constant's page is only to be read there while the processor
    has it in its table, a TLB miss gives zeros, and which page a name is in changes with every build)"""
    b = open(ELF, 'rb').read()
    at, size, rows = struct.unpack('>I', b[28:32])[0], *struct.unpack('>HH', b[42:46])
    for i in range(rows):
        kind, off, va, _, filled = struct.unpack('>5I', b[at + size * i:at + size * i + 20])
        if kind == 1 and va <= a and a + n <= va + filled: return b[off + a - va:off + a - va + n]
    return b''
ld1 = [p for p, a in zip(ptrs, arenas) if const(a[4], 5) == b'_ld1\0']
check('the heap that parts use', len(ld1) == 1, (ptrs, [const(a[4], 5) for a in arenas]))
if ld1:
    was = arenas[ptrs.index(ld1[0])][0]
    none = struct.unpack('>I', bytes.fromhex(re.search(r'^peek \w+ ((?:\w\w ?)+)', A.drv('load=' + state(), 'peek=%x:4' % sym('kmalloc_arena_osheap')), re.M).group(1).replace(' ', '')))[0]
    # (V210PERF: parts.c asks gint's own function too, past the area's: mem_plain, memroom.c. Both say no, then both are as they were)
    gint = struct.unpack('>I', bytes.fromhex(re.search(r'^peek \w+ ((?:\w\w ?)+)', A.drv('load=' + state(), 'peek=%x:4' % sym('heap_malloc')), re.M).group(1).replace(' ', '')))[0]
    check('no memory: the function that is replaced is the one in use', gint not in (0, none, was), (gint, none, was))
    full = ['poke=%x:%08x' % (ld1[0], none), 'poke=%x:%08x' % (sym('heap_malloc'), none)]
    free = ['poke=%x:%08x' % (ld1[0], was), 'poke=%x:%08x' % (sym('heap_malloc'), gint)]
    home = ['press=HOME', 'wait=1500']
    o = A.drv('load=' + state(), *OPEN['sciences'], *DONE, *home, *full, 'bpt=%x:9' % sym('can_not'), *OPEN['maths'], *DONE, 'shot=%s/s_full.png' % A.WORK,
              *free, 'press=BACK', 'wait=900', *home, *OPEN['maths'], *DONE, 'shot=%s/s_free.png' % A.WORK, *home, *OPEN['sciences'], *DONE, 'shot=%s/s_again.png' % A.WORK)
    v = peeks(o)
    check('no memory: no crash', 'FAULT' not in o and len(v) == 4 * n, (v, o[-300:]))
    if len(v) == 4 * n:
        check('no memory: the one not in use was closed first', 'chem' in opened(v[:n]) and not opened(v[n:2 * n]), v)
        check('no memory: said, once', len(calls(o)) == 1, v)
        check('memory again: it opens', 'solve' in opened(v[2 * n:3 * n]), v)
        check('memory again: the one that was closed opens too', 'chem' in opened(v[3 * n:]), v)
#--- V210PARTERR: one block of A-level Maths' file is damaged or cut off (the symbolic maths, its last): what asks for it says that A-level Maths is
#    damaged and what to do, once, and nothing after it ("Memory ERROR" was said, for a stub's 0); CG100P.LOG says which block and why. The rest of the file works
import v200aqafmtest as Q30              # (words and lines as keys)
def block(b, name):
    for i in range(struct.unpack('>H', b[64:66])[0]):
        r = b[96 + 32 * i:128 + 32 * i]
        if r[:12].rstrip(b'\0').decode() == name: return struct.unpack('>II', r[12:20])
MATHS = data('.CGMATHS.CGP')
AT, ZLEN = block(MATHS, 'cas')
cut = {'damaged': MATHS[:AT + ZLEN // 2] + bytes([MATHS[AT + ZLEN // 2] ^ 0x10]) + MATHS[AT + ZLEN // 2 + 1:], 'cut in it': MATHS[:AT + 1000], 'cut before it': MATHS[:AT - 1000], 'whole': MATHS}
REASON = {'damaged': rb'damaged: sum [0-9A-F]{8}, not [0-9A-F]{8}', 'cut in it': rb'damaged: cut short, \d+ of %d bytes' % ZLEN, 'cut before it': rb'damaged: cut short, 0 of %d bytes' % ZLEN}
press = lambda s, w=700: [x for k in s.split() for x in ('press=' + k, 'wait=%d' % w)]
SAID = '%x' % sym('os_message_wait')     # every message waits there
MOIVRE = press('CATALOG ' + Q30.WORD('de moivre') + ' EXE ' + Q30.keys('s5x);'))
ASK = {"de Moivre, sin 5x": (MOIVRE, press('NEXTTAB') + ['wait=3000']), 'an equation in Calculate': (press('1'), EQ),
       'a tangent': (press('CATALOG ' + Q30.WORD('tangent') + ' EXE ' + Q30.keys('x²;1;')), press('NEXTTAB') + ['wait=3000'])}
def with_block(how, ask, again=True):
    f = os.path.join(A.WORK, 'cas_%s.CGP' % how.replace(' ', '_'))
    if not os.path.exists(f) or open(f, 'rb').read() != cut[how]: open(f, 'wb').write(cut[how])
    before, act = ASK[ask]
    shot = os.path.join(A.WORK, 's_cas_%s_%s' % (how.replace(' ', '_'), re.sub(r'\W', '', ask)))
    ok = press('OK') + ['wait=1500']
    return A.drv('load=' + state(True, False), 'wait=1000', 'put=%s:.CGMATHS.CGP' % f, *START, 'press=HOME', 'wait=1500', *before, 'slice=1', 'bpt=%s:20' % SAID, 't0', *act, 'panel=%s_1.png' % shot, *DONE, *WHYS,
                 'peek=8C7FE00C:3000', *ok, 'panel=%s_2.png' % shot, *(act if again else []), 'wait=500', 'panel=%s_3.png' % shot)
jobs = [(h, a) for h in cut for a in ASK]
n = len(packs)
for (how, ask), o in zip(jobs, ex.map(lambda j: with_block(*j), jobs)):
    raw = [bytes.fromhex(x.replace(' ', '')) for x in re.findall(r'^peek \w+ ((?:\w\w ?)+)', o, re.M)]
    if len(raw) != n + 2: check('%s, %s: ran' % (how, ask), False, o[-300:]); continue
    v, log, said = [int.from_bytes(x, 'big') for x in raw[:n + 1]], raw[-1], calls(o)
    if how == 'whole': check('A-level Maths whole, %s: no message, no record of a part' % ask, not said and b'part CG' not in log and 'cas' in opened(v[:n]) and 'FAULT' not in o, (said, o[-300:])); continue
    check('its symbolic maths %s, %s: damaged, not "not installed", no crash' % (how, ask), why(v[n], 'cas') == 3 and 'FAULT' not in o, (v, o[-300:]))
    if ask.startswith('an eq'): check('... one reason, asked twice', len(said) == 2, said)       # (error_popup's, with a reason under it)
    else: check('... one message, and one more when it is asked again, not when the first is gone', len(said) == 2 and said[1] - said[0] > 5000, said)
    check('... CG100P.LOG: the file, the block, why', len(re.findall(rb'^part \.CGMATHS\.CGP, block cas: %s$' % REASON[how], log, re.M)) == 1 and b'emory for sym' not in log and b'Memory ERROR' not in log, log[:900])

#    A form of Further Maths needs three parts at once, 2 MB: opened, and the right screens, where there is little memory or none of it in one piece: a dark
#    theme with Menu Animations (the screen's kept pictures are given back), after Computer Science and Discrete, after a script (its megabyte is given back)
from concurrent.futures import ThreadPoolExecutor
import partfiles
SCRIPT = os.path.join(A.WORK, 'module.py')
open(SCRIPT, 'w').write('print(3000)\n')
FILES = ((SCRIPT, 'module.py'),) + tuple(partfiles.of(A.E.NORMAL))
def mem_state(name, vals, files=FILES): return A.installed('mem_' + name, vals, files=files, parts=False)
OLED = dict(A.THEMES)['OLED']
damaged = os.path.join(A.WORK, 'cas_damaged.CGP')
bad = tuple((damaged if n == '.CGMATHS.CGP' else p, n) for p, n in FILES)
MEM = {'quiet': mem_state('quiet', dict(THEME=OLED, MENUANIM=0)), 'dark': mem_state('dark', dict(THEME=OLED, MENUANIM=1)), 'light': mem_state('light', {}),
       'full': mem_state('full', dict(THEME=dict(A.THEMES)['Femboy Dark'], MENUANIM=1, full=1)), 'bad': mem_state('bad', dict(THEME=OLED, MENUANIM=1), bad)}
# MEMKEEP: with a picture of one's own behind every screen (Background), 177 KB more
PICTURE = os.path.join(A.WORK, 'back.BGP')
def bgp():
    px = [(i * 37 + (i // 396) * 911) & 0xffff for i in range(396 * 224)]
    a, b = 1, 0
    for v in px: a = (a + v) & 0xffffffff; b = (b + a) & 0xffffffff
    return struct.pack('>III52s', 0x43474250, a ^ (b << 7) & 0xffffffff, 1, b'x.png') + struct.pack('>%dH' % len(px), *px)
open(PICTURE, 'wb').write(bgp())
MEM['picture'] = mem_state('picture', dict(THEME=OLED, MENUANIM=1, BACKPIC=1), FILES + ((PICTURE, 'CG100P.BGP'),))
slow = lambda s: press(s, 1300)
FIND = lambda w: 'HOME CATALOG ' + Q30.WORD(w) + ' EXE'
back = {}                               # the picture's memory at the end, 0: none
def little(job):
    name, before = job
    shot = os.path.join(A.WORK, 's_mem_%s_%d' % (name, bool(before)))
    o = A.drv('load=' + MEM[name], *slow(before), 'wait=4000', *press(FIND('de moivre') + ' ' + Q30.keys('s5x);')), 'bpt=%s:20' % SAID, 't0', *press('NEXTTAB'), 'wait=4000', 'panel=%s_1.png' % shot,
              *DONE, *WHYS, 'peek=8C7FE00C:3000', *press('PREVTAB'), 'wait=1500', 'press=CATALOG', 'wait=2500', 'panel=%s_2.png' % shot, *press('BACK'), 'wait=2000', 'panel=%s_3.png' % shot,
              *(slow('HOME POW 1 PLUS 1 EXE') if 'POW' in before else []), 'wait=2000', 'panel=%s_4.png' % shot, *(slow('HOME') if name == 'picture' else []), 'peek=%x:4' % sym('back_px'))
    raw = [bytes.fromhex(x.replace(' ', '')) for x in re.findall(r'^peek \w+ ((?:\w\w ?)+)', o, re.M)]
    back[job] = int.from_bytes(raw.pop(), 'big')
    return o, [int.from_bytes(x, 'big') for x in raw[:n + 1]], raw[-1], [open(shot + '_%d.png' % i, 'rb').read() for i in (1, 2, 3, 4)]
def shell_rows(png):                     # the Shell's rows with something on them: two of its name, the script's two, "* SHELL Initialized *", the line, its answer, the prompt
    import io
    from PIL import Image
    p = Image.open(io.BytesIO(png)).convert('L').crop((6, 28, 380, 196))
    ink = [min(p.crop((0, y, p.width, y + 1)).tobytes()) < 200 for y in range(p.height)]
    return sum(ink[y] and not ink[y - 1] for y in range(1, len(ink))) + ink[0]
CS = FIND('turing') + ' ' + FIND('kruskal')
JOBS = [('quiet', ''), ('dark', ''), ('dark', CS), ('light', ''), ('light', 'HOME POW NEXTTAB'), ('dark', 'HOME POW NEXTTAB'), ('full', ''), ('picture', ''), ('picture', CS), ('picture', 'HOME POW NEXTTAB'), ('bad', '')]
with ThreadPoolExecutor(8) as ex8: LITTLE = dict(zip(JOBS, ex8.map(little, JOBS)))
for job in JOBS[:-1]:
    o, v, log, s = LITTLE[job]
    label = 'memory, %s%s' % (job[0], ', after Python' if 'POW' in job[1] else ', after two subjects' if job[1] else '')
    like = LITTLE[('light' if job[0] == 'light' else 'quiet', '')]
    check(label + ': de Moivre opens the three it needs, no message, no crash', {'solve', 'furth', 'cas'} <= set(opened(v[:n])) and not calls(o) and b'no memory' not in log and 'FAULT' not in o, (opened(v[:n]), calls(o), log[:600], o[-200:]))
    upto = 2 if 'POW' in job[1] else 3          # (HOME behind the search: scrolled to Python there)
    same = [a == b for a, b in zip(s[:upto], like[3])]
    if job[0] == 'picture': check(label + ': HOME has the picture again', back[job], back)
    elif job[0] != 'full': check(label + ': the answer, the form again and the search over HOME as where there is memory enough', all(same), same)
check('memory, after Python: its Shell starts anew at the next line, and there is an answer', LITTLE[('light', 'HOME POW NEXTTAB')][3][3] != LITTLE[('light', 'HOME POW NEXTTAB')][3][2] and shell_rows(LITTLE[('light', 'HOME POW NEXTTAB')][3][3]) == 8, shell_rows(LITTLE[('light', 'HOME POW NEXTTAB')][3][3]))
o, v, log, s = LITTLE[('bad', '')]
check('memory, dark, the symbolic maths damaged: that is said, once, not the memory', why(v[n], 'cas') == 3 and len(calls(o)) == 1 and b'block cas: damaged: sum' in log and 'FAULT' not in o, (v, calls(o), log[:600]))

#--- My Subjects (V200SUBJ): the installer's answers, put beside the parts, are taken over at the next start, saved, and deleted once they are;
#    and what HOME reads for it shows no busy ring on the status bar
from PIL import Image
ring = lambda p: sum(min(x) > 200 for x in Image.open(p).convert('RGB').crop((354, 1, 384, 22)).getdata())        # (its white dots: the bar is Casio's black, or a tint)
ANS = os.path.join(A.WORK, 'CGSUBJ.TXT')
open(ANS, 'w', newline='').write('CG100+ subjects 1\r\nmaths=edexcel\r\nphysics\r\nastronomy=aqa\r\n')
SHOT = '%s/s_subj_%%d.png' % A.WORK
taken = 'peek=%x:7' % (sym('set_v') + setting('SI_SUBJ'))
o = A.drv('load=' + state(True, False), 'wait=1000', 'put=%s:CGSUBJ.TXT' % ANS, *START, 'panel=' + SHOT % 1, taken, 'wait=9000', 'panel=' + SHOT % 2,
          'press=HOME', 'wait=300', 'press=TOOLS', 'wait=500', 'press=OK', 'wait=3000', 'press=EXE', 'wait=3000', taken,       # (left, and started again from the loader's list)
          'call=%x@%x:CGSUBJ.TXT' % (sym('file_size'), sym('key_wait_timeout')), 'press=DOWN', 'wait=600')
v = peeks(o)
check("the installer's answers: Edexcel and Physics, nothing else", v[:1] == [0x03010101020101], (['%x' % x for x in v], o[-300:]))
check('... still so after the next start', v[1:] == v[:1] and 'FAULT' not in o, (['%x' % x for x in v], o[-300:]))
check('... and the file is gone', re.search(r'call ok -\d', o), o[-600:])
check('no busy ring on HOME after a start', not ring(SHOT % 1) and not ring(SHOT % 2), (ring(SHOT % 1), ring(SHOT % 2)))
if VERB: print('pictures in', A.WORK)
print('passed %d of %d' % (passed, total))
