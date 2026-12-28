#!/usr/bin/env python3
"""V1GIAC: CG100+ with giac: its answers on the calculator (REPORT-v1giac.md). V200GIAC: giac is a file of its own beside the one CGOS.g3a
now (giacparttest.py is about the file); the frames are still those of the build that had giac in it.
1. build     CGOS.g3a has no giac and stays in what the loader copies to RAM; lib/cg100.cmake refuses a gint without
             GINT_CU_FLASH; tools/build-giac.sh makes cgos/CGGIAC.CGP; what is and isn't in it
2. emulator  CG100+ with that file (KhiCAS's giac compiled for the SH-4, not the host's), in cgemu (casio-cg100 branch
             v1giac: --file, peek=) on Sayer's OS 02.20 dump with the 15 MB storage-unlock OS and an empty storage,
             started by cu-loader flash3's mpm.bin: the novice's keys from HOME (Calculate, SHIFT CATALOG, the
             command's name, EXE, the question), the last panel equal to a reviewed frame in v1giac_ref/, and
             giac_mem (giac_fb.c, read with peek=) saying whether giac was asked
3. loader    the same with the loader that has no flash mode (cu-loader main, 0.5.15's)
Needs (else those cases FAIL): cgos/CGGIAC.CGP (tools/build-giac.sh), ~/dev/cg100/v1giac/{cgemu,flash-storage.bin}
(PRIVATE: Casio's OS; mkflash.py there), ~/dev/cu-loader-flash3/build/mpm.bin, ~/dev/cu-loader/build/mpm.bin.
  python3 tests/v1giactest.py [-v] [--record]       (--record rewrites v1giac_ref/ from this run: look at every frame)"""
import concurrent.futures, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
VERB, RECORD = '-v' in sys.argv, '--record' in sys.argv
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VG = os.path.expanduser('~/dev/cg100/v1giac')
CGEMU, FLASH = os.path.join(VG, 'cgemu'), os.path.join(VG, 'flash-storage.bin')
MPM3 = os.path.expanduser('~/dev/cu-loader-flash3/build/mpm.bin')
MPM0 = os.path.expanduser('~/dev/cg100/handoff/flash3-test/mpm-0.5.15-backup.bin')   # the loader 0.5.15 ships
sys.path.insert(0, HERE)
import partfiles
from partfiles import GIAC
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import packcore
NORMAL = os.path.join(ROOT, 'cgos', 'CGOS.g3a')
ELF = os.path.join(ROOT, 'cgos', 'build-cg', 'cgos')
GELF = os.path.join(ROOT, 'build-giac', 'giac.elf')
REF = os.path.join(HERE, 'v1giac_ref')
OUT = os.path.join(HERE, 'out', 'v1giac')
RAM_LIMIT = 0x370000        # cu-loader: over this, an image runs from flash (FLASH1)
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))

# --- 1. build -------------------------------------------------------------------------
cm = open(os.path.join(ROOT, 'lib', 'cg100.cmake')).read()
# V101TLB: every lib add-in needs GINT_CU_FLASH now (lib/codemap.c), the giac build included
check('build: cg100.cmake stops a build without GINT_CU_FLASH', 'GINT_CU_FLASH' in cm and 'lib needs gint-cu with GINT_CU_FLASH' in cm)
bg = os.path.join(ROOT, 'tools', 'build-giac.sh')
check('build: tools/build-giac.sh, executable, writes CGGIAC.CGP and leaves CGOS.g3a', os.access(bg, os.X_OK)
      and 'CGGIAC.CGP' in open(bg).read() and '.g3a' not in re.sub(r'#.*', '', open(bg).read()))
if os.path.exists(NORMAL):
    n = packcore.unpack(open(NORMAL, 'rb').read())       # (V210PACK: as it is once it has unpacked itself)
    check('build: the normal CGOS.g3a stays in what the loader copies to RAM (%d B)' % len(n), len(n) <= 0x377000)
    check('build: the normal CGOS.g3a has no giac in it', b'giac_cg' not in n and b'Xcas' not in n and b'libbf' not in n)
else:
    check('build: the normal CGOS.g3a (./build.sh cgos)', False, 'not built')
have_giac = os.path.exists(GIAC)
g = open(partfiles.GIAC_FILE, 'rb').read() if have_giac else b''
check('build: CGGIAC.CGP has giac in it, too large to unpack into RAM (%d B)' % len(g), len(g) > 3 << 20 >> 1 and b'giac_cg' not in n and b'ifactor' in g, 'tools/build-giac.sh')
check('build: CGGIAC.CGP fits the addresses it is given', 0 < len(g) - 4096 < int(re.search(r'GIAC_PART_MAX\s+(\w+)', open(os.path.join(ROOT, 'cgos', 'giac', 'giac_part.h')).read())[1].rstrip('u'), 0))
check('build: CGGIAC.CGP carries the mark that the core looks for', g[16:24] and '#define GIAC_PART_MARK "%s"' % g[16:24].decode('latin1') in re.sub(' +', ' ', open(os.path.join(ROOT, 'cgos', 'giac', 'giac_part.h')).read()))
def nm(elf):
    try: return subprocess.run([os.path.expanduser('~/dev/cg100/toolchain-v1giac/bin/sh-elf-nm'), elf], capture_output=True, text=True).stdout
    except OSError: return ''
syms, gsyms = nm(ELF), nm(GELF)
# lib/tlb (CGDoom's, GPL-2.0) is in neither
check('build: none of lib/tlb (GPL-2.0) in CG100+ or in giac\'s file', ' _giac_mem' in syms and ' _malloc' in gsyms and 'gtlb' not in syms + gsyms,
      ', '.join(l.split()[-1] for l in (syms + gsyms).splitlines() if 'gtlb' in l)[:200] or 'no ELF (tools/build-giac.sh)')

# --- 2./3. emulator -----------------------------------------------------------------------
ready = all(os.path.exists(p) for p in (CGEMU, FLASH, MPM3, MPM0)) and have_giac
MEM = next((int(l.split()[0], 16) for l in syms.splitlines() if l.endswith(' _giac_mem')), None) if ready else None

import emustore
from onbcfg import seen_cfg
SEEN = seen_cfg()
def emu(keys, name, mpm=MPM3):
    os.makedirs(OUT, exist_ok=True)
    shot = os.path.join(OUT, name + '.png')
    steps = keys.split() + ['panel=' + shot] + (['peek=0x%x:11' % MEM] if MEM else [])
    # V1ONB: the welcome tour counted as shown (tests/onbcfg.py), so a first start is HOME, as before it
    p = emustore.cgemu(steps, GIAC, [(mpm, 'mpm.bin'), (SEEN, 'CG100P.CFG')])
    mem = None
    m = re.search(r'peek 0x[0-9a-f]+:((?: [0-9a-f]{8})+)', p.stdout)
    if m: mem = [int(w, 16) for w in m.group(1).split()]
    return shot, mem, p.stdout + p.stderr

def same_png(a, b):
    try:
        from PIL import Image
    except ImportError:
        return open(a, 'rb').read() == open(b, 'rb').read()
    A, B = Image.open(a).convert('RGB'), Image.open(b).convert('RGB')
    return A.size == B.size and A.tobytes() == B.tobytes()

L = dict(A='XTT', B='FRAC', C='SQRT', D='POW', E='SQUARE', F='EXP', G='COMMA', H='SIN', I='COS', J='TAN', K='LPAR',
         L='RPAR', M='7', N='8', O='9', P='4', Q='5', R='6', S='MUL', T='DIV', U='1', V='2', W='3', X='PLUS', Y='MINUS', Z='0')
def cmd(w):                 # HOME > Calculate, SHIFT CATALOG, the command's name, EXE: the cursor is inside w(...)
    return '1 SHIFT CATALOG ' + ' '.join(L[c] for c in w) + ' EXE '
EQ = ' SHIFT LPAR '
# (name, keys, giac asked?, what the frame shows: reviewed by eye when recorded)
CASES = [
    ('int-native-x2', cmd('INTEGRATE') + 'XTT SQUARE EXE', False, 'x^3/3 + c by CG100+ itself, giac not asked'),
    ('int-sqrtx-1px', cmd('INTEGRATE') + 'FRAC SQRT XTT RIGHT DOWN 1 PLUS XTT EXE', True, '2 sqrt x - 2 tan^-1 sqrt x + c'),
    ('int-1-x4p1', cmd('INTEGRATE') + 'FRAC 1 DOWN XTT POW 4 RIGHT PLUS 1 EXE', True, 'the ln/tan^-1 form (4 terms)'),
    ('int-1-2pcos', cmd('INTEGRATE') + 'FRAC 1 DOWN 2 PLUS COS XTT EXE', True, "giac's jump-free tan^-1 form"),
    ('int-x2-ex-sinx', cmd('INTEGRATE') + 'XTT SQUARE EXP XTT RIGHT SIN XTT EXE', True, 'e^x (...) + c'),
    ('defint-sqrtx-0-1', cmd('INTEGRATE') + 'FRAC SQRT XTT RIGHT DOWN 1 PLUS XTT RIGHT COMMA XTT COMMA 0 COMMA 1 EXE wait=300', True,
     '2 - pi/2'),        # (300 ms more: in some builds the picture came just before EXE's work began)
    ('int-sinx-x-refused', cmd('INTEGRATE') + 'FRAC SIN XTT RPAR DOWN XTT EXE', True,
     "No exact integral (giac's Si(x) is not CG100+'s: turned away)"),
    # V101WORK: x^4-10x^2+1 is a quadratic in x^2 with Working of CG100+'s own now (giac not asked, the same roots);
    # giac's exact polynomial roots are checked on a quartic with no A-level method (CG100+ alone: decimals)
    ('solve-x4-10x2p1', cmd('SOLVE') + 'XTT POW 4 RIGHT MINUS 1 0 XTT SQUARE PLUS 1' + EQ + '0 EXE', False,
     '+-sqrt2 +-sqrt3, exact (CG100+: Let U = x^2), TOOLS: Working'),
    ('solve-x4-4x3', cmd('SOLVE') + 'XTT POW 4 RIGHT MINUS 4 XTT POW 3 RIGHT PLUS 2 XTT SQUARE PLUS 4 XTT MINUS 1' + EQ + '0 EXE', True,
     "1 +- sqrt(2 +- sqrt 2), giac's exact roots, not decimals"),
    ('solve-x4pxp1', cmd('SOLVE') + 'XTT POW 4 RIGHT PLUS XTT PLUS 1' + EQ + '0 EXE', True, 'No Real Roots'),
    ('limit-1px-1ox', cmd('LIMIT') + 'LPAR 1 PLUS XTT RPAR POW FRAC 1 DOWN XTT RIGHT RIGHT COMMA 0 EXE', True, 'e'),
    ('simplify-sqrt3p2sqrt2', cmd('SIMPLIFY') + 'SQRT 3 PLUS 2 SQRT 2 EXE', True, '1 + sqrt 2'),
    ('simplify-2pow', cmd('SIMPLIFY') + 'FRAC 2 POW XTT PLUS 1 RIGHT PLUS 2 POW XTT RIGHT DOWN 2 POW XTT EXE', True, '3'),
    # the giac build as the real CG100+ (inbox 17 Dec 02:00): what everyone does daily, from flash
    ('exit-first-exe', 'HOME TOOLS OK wait=3000 EXE wait=3000', False,
     "Exit CG100+, then ONE EXE in the loader's list starts it again (gint-cu v1giac: KEYSC enables back to the OS)"),
    ('kept-after-restart', cmd('SIMPLIFY') + 'SQRT 3 PLUS 2 SQRT 2 EXE HOME TOOLS OK wait=3000 EXE wait=3000 1', False,
     "Calculate's history saved from flash and read back after a restart (FLASH3 storage writes; giac_mem\n     # starts again at 0 with the new run, so 'not asked' is about the run after the restart)"),
    ('off-on', 'SHIFT AC wait=4000 ON wait=3000', False, 'SHIFT AC, ON: back at HOME as the normal build'),
    ('licence', 'TAN DOWN OK TOOLS DOWN EXE', False, 'System > Version > TOOLS > Licence: GPL-3.0 or later, giac (C) Parisse'),
    ('advanced-ifactor', 'TAN UP OK UP OK DOWN EXE HOME ' + cmd('GIAC') + ' '.join('ALPHA ' + L[c] for c in 'IFACTOR')
     + ' LPAR 2 POW 6 7 RIGHT MINUS 1 RPAR EXE wait=30000', True,
     "Level Advanced: giac's own command, giac(IFACTOR(2^67-1)) = 193707721 x 761838257287"),
]
if not ready:
    for name, *_ in CASES:
        check('emulator: ' + name, False, 'needs CGGIAC.CGP, %s, %s, %s' % (CGEMU, FLASH, MPM3))
    check('loader: 0.5.15 starts it', False, 'not ready')
else:
    # the first run installs the file and makes the save-state (about 90 s); the others resume it
    first = emu(CASES[0][1], CASES[0][0])
    check('emulator: CG100+ with giac starts (giac_mem readable at 0x%x)' % (MEM or 0),
          first[1] is not None and first[1][0] == 0x474D454D, first[2][-300:])
    res = {CASES[0][0]: first}
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        for name, r in zip([c[0] for c in CASES[1:]], ex.map(lambda c: emu(c[1], c[0]), CASES[1:])):
            res[name] = r
    os.makedirs(REF, exist_ok=True)
    for name, keys, asked, what in CASES:
        shot, mem, log = res[name]
        ref = os.path.join(REF, name + '.png')
        if RECORD and os.path.exists(shot):
            open(ref, 'wb').write(open(shot, 'rb').read())
        ok_frame = os.path.exists(shot) and os.path.exists(ref) and same_png(shot, ref)
        if not ok_frame and keys.endswith('wait=30000'):
            # V200LANG: after so long a wait which half of its blink the cursor is in turns on the build's speed: half a
            # second later the rest is the same and the cursor the other way
            shot2 = emu(keys[:-5] + '30500', name + '-blink')[0]
            ok_frame = os.path.exists(shot2) and os.path.exists(ref) and same_png(shot2, ref)
        for w in (1500, 2000, 3000, 3500):
            # V200SMOOTH, V200GIAC: the picture can come while giac still works (the emulator takes a pause for the end; the ring is there:
            # V200STOP): with time to end, and half a blink after that, one of them is the reference to the pixel
            if not ok_frame and os.path.exists(ref): ok_frame = same_png(emu(keys + ' wait=%d' % w, '%s-%d' % (name, w))[0], ref)
        calls = mem[1] if mem else -1
        check('emulator: %s: %s' % (name, what), ok_frame, 'frame differs from v1giac_ref (out/v1giac/%s.png)' % name)
        check('emulator: %s: giac %s' % (name, 'asked' if asked else 'not asked'), (calls > 0) == asked,
              'giac calls %d' % calls)
        if VERB and mem:
            print('     mem: %d held, %d at most; its pages found in %d us; last call %d ms' % (mem[2], mem[3], mem[4], mem[8]))
    # 3. V200GIAC: the loader without flash mode refused the build with giac in it; the file beside it asks nothing of the loader
    shot, mem, log = emu(CASES[1][1], 'loader-0515', MPM0)
    check('loader: cu-loader 0.5.15 (no flash mode) starts it, and giac answers', bool(mem) and mem[1] > 0
          and same_png(shot, os.path.join(REF, CASES[1][0] + '.png')), log[-300:])
# --- 3b. a cable upload can't save over the running file (lib/putrecv.c error 7; puttest has its cases) ------
rc = open(os.path.join(ROOT, 'cgos', 'src', 'rigcfg.c')).read()
rm = open(os.path.join(ROOT, 'lib', 'remote.c')).read()
check('upload: CG100+ names its own file CGOS.g3a (rigcfg.c), remote.c refuses it only in flash mode',
      'char const cg_app_file[] = "CGOS.g3a";' in rc and 'if(!cg_flash_mode() || !cg_app_file[0])' in rm
      and 'bool put_io_running(char const *name)' in rm)
check('upload: the giac build has the check linked in (_put_io_running, _cg_app_file)',
      ' _put_io_running' in syms and ' _cg_app_file' in syms, 'no ELF' if not syms else '')

# --- 4. the licence notice (sim): a giac build shows it as a second Tools item of Version, with the extras only ----
SIMG, SIM = os.path.join(HERE, '..', 'sim', 'build', 'sim-giac'), os.path.join(HERE, '..', 'sim', 'build', 'sim')
def drawn(sim, keys, **kw):
    e = dict(os.environ)
    for k in ('SIM_VANILLA', 'SIM_ADVANCED'): e.pop(k, None)
    e.update(SIM_APP='os', SIM_TEXTLOG='1', **kw)
    try:
        p = subprocess.run([sim] + keys.split(), capture_output=True, timeout=120, env=e)
    except OSError:
        return ''
    return p.stderr.decode('latin-1')
tools = 'TAN DOWN OK TOOLS'
check('licence: giac build, Version > TOOLS lists OS Update and Licence', 'Licence' in drawn(SIMG, tools) and
      'OS Update' in drawn(SIMG, tools), 'no sim-giac' if not os.path.exists(SIMG) else '')
t = drawn(SIMG, tools + ' DOWN EXE')
# V101TLB: a page of its own with where the source is (README, NOTICE.md)
check('licence: its text: free software, GPL-3.0 or later, no warranty, giac (C) Bernard Parisse, the sources',
      'CG100+ is free software: GPL-3.0 or later,' in t and 'no warranty. Source:' in t and 'giac (C) Bernard Parisse' in t
      and 'github.com/PointOfPressure/cg100-plus' in t and 'github.com/PointOfPressure/khicas-cg100' in t
      and 'github.com/PointOfPressure/gint-cu' in t and 'branch v1giac' in t, t[-300:])
check('licence: not in Casio\'s own list (SIM_VANILLA: OS Update alone)', 'Licence' not in drawn(SIMG, tools, SIM_VANILLA='1')
      and 'OS Update' in drawn(SIMG, tools, SIM_VANILLA='1'))
# V101TLB: the build without giac is GPL-3.0-or-later too (lib/tlb gone): the same notice there
check('licence: in the build without giac too (both are GPL-3.0 or later)', 'Licence' in drawn(SIM, tools)
      and 'OS Update' in drawn(SIM, tools) and 'github.com/PointOfPressure/cg100-plus' in drawn(SIM, tools + ' DOWN EXE'))

print('v1giactest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)