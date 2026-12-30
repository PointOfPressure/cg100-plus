#!/usr/bin/env python3
"""V1HW: hardware unlocks for 1.0.0 (REPORT-v1hw.md).
1. os        facts read from both stock OS images (02.20 model 876, 02.00 model 875) and both Casio Unlocked
             images (cu-loader v1hw build/): the caches (CCR setters and which one the start-up calls), the OS's
             full cache flush (same bytes, same address, hash gint-cu checks) and that only PowerOff names it, the
             OS's per-app scratch RAM (0x8C1E0000-0x8C4F0000, cleared by the OS) and the cold-boot clear, and that
             no OS code names RAM above 0x8C4F0000
2. source    cu-loader v1hw (the old map kept, the page table's tail a second area in flash mode), gint-cu v1hw
             (flush after storage writes in flash mode, the 16 KiB stack reserve, the user RAM moved to 1 MiB by an
             add-in linked past 512 KiB, the link limit, _ld1.._ld4 named, VRAM cached
             on the fx-CG100 with the DMA driver keeping it coherent), CG100+ (all arenas counted,
             build-giac.sh on build.sh's toolchain, theme.c's cache drops only for a P2 VRAM)
3. emulator  cgemu (Casio's OS 02.20 + storage unlock, Sayer's dump, PRIVATE): CG100+ with giac's file with cu-loader v1hw
             and with flash3's loader (same frames, same memory), daily screens (off/on,
             exit and restart, history saved from flash: the storage writes that now flush), the normal build
             (RAM mode) under both loaders, the OS's scratch while an add-in runs, and HwBig/HwBigF (600 KiB static,
             RAM and flash mode) under both loaders: user RAM moved to 1 MiB, the old 512 KiB an area, the stack outside
Needs: cgos/.CGGIAC.CGP (tools/build-giac.sh), cgos/CGOS.g3a, hwbig/HwBig{,F}.g3a (CG_ROM_MIB=8 CG_TOOLCHAIN=~/dev/cg100/toolchain-v1hw
./build.sh hwbig), ~/dev/cu-loader-v1hw/build/{mpm.bin,os-2.*-cu-*.bin} (tests/run-all.sh there),
~/dev/cu-loader-flash3/build/mpm.bin, ~/dev/cg100/v1giac/{cgemu,flash-storage.bin}.
  python3 tests/v1hwtest.py [-v] [--record]"""
import concurrent.futures, os, re, struct, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
VERB, RECORD = '-v' in sys.argv, '--record' in sys.argv
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
HOME = os.path.expanduser('~')
LDR = os.path.join(HOME, 'dev', 'cu-loader-v1hw')
GCU = os.path.join(HOME, 'dev', 'gint-cu-v1hw')
TESTDATA = os.path.join(HOME, 'dev', 'cu-loader', 'testdata', 'os')
IMAGES = {'02.20 stock': os.path.join(TESTDATA, 'os-2.20-stock-876.bin'),
          '02.00 stock': os.path.join(TESTDATA, 'os-2.00-stock-875.bin'),
          '02.20 cu v1hw': os.path.join(LDR, 'build', 'os-2.20-cu-876.bin'),
          '02.00 cu v1hw': os.path.join(LDR, 'build', 'os-2.00-cu-875.bin')}
VG = os.path.join(HOME, 'dev', 'cg100', 'v1giac')
CGEMU, FLASH = os.path.join(VG, 'cgemu'), os.path.join(VG, 'flash-storage.bin')
MPM_HW = os.path.join(LDR, 'build', 'mpm.bin')
MPM_F3 = os.path.join(HOME, 'dev', 'cu-loader-flash3', 'build', 'mpm.bin')
sys.path.insert(0, HERE)
from partfiles import GIAC              # V200GIAC: the normal build with giac's file in storage
NORMAL = os.path.join(ROOT, 'cgos', 'CGOS.g3a')
BIG = os.path.join(ROOT, 'hwbig', 'HwBig.g3a')
BIGF = os.path.join(ROOT, 'hwbig', 'HwBigF.g3a')
BIG_ELF = os.path.join(ROOT, 'hwbig', 'build-cg', 'hwbig')
ELF = os.path.join(ROOT, 'cgos', 'build-cg', 'cgos')
NM = os.path.join(os.environ.get('CG_TOOLCHAIN') or os.environ.get('CG100_TOOLCHAIN') or os.path.join(HOME, '.local', 'share', 'cg100-toolchain'), 'bin', 'sh-elf-nm')
REF = os.path.join(HERE, 'v1hw_ref')
GREF = os.path.join(HERE, 'v1giac_ref')
OUT = os.path.join(HERE, 'out', 'v1hw')
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
def read(p):
    try: return open(p).read()
    except OSError: return ''

# --- 1. the OS's own bytes ----------------------------------------------------------------------
def fnv(h, b):
    for x in b: h = ((h ^ x) * 0x01000193) & 0xFFFFFFFF
    return h
def u16(img, a): return struct.unpack_from('>H', img, a - 0x80000000)[0]
def u32(img, a): return struct.unpack_from('>I', img, a - 0x80000000)[0]
def lits(img, value, lo=0x20000, hi=0x400000):
    """pcs of mov.l @(disp,pc) in [lo,hi) that load the word value"""
    out = []
    for off in range(lo, hi, 2):
        w = struct.unpack_from('>H', img, off)[0]
        if w >> 12 != 0xD: continue
        a = ((off + 4) & ~3) + (w & 0xFF) * 4
        if a + 4 <= len(img) and struct.unpack_from('>I', img, a)[0] == value:
            out.append(0x80000000 + off)
    return out
def words(img, value):
    b, out, i = struct.pack('>I', value), [], 0
    i = img.find(b)
    while i != -1:
        if i % 4 == 0: out.append(0x80000000 + i)
        i = img.find(b, i + 1)
    return out
POWEROFF = {'02.20': (0x80306F50, 0x4D0), '02.00': (0x802A2428, 0x4AC)}
FLUSH_HASH = 0x56573EC4
for label, path in IMAGES.items():
    try:
        img = open(path, 'rb').read()
    except OSError:
        check('os %s: image' % label, False, path)
        continue
    ver = img[0x20020:0x2002A].decode('latin-1')
    check('os %s: version %s' % (label, ver), ver == label[:5] + '.0000')
    # the cache setters: 0x80020434 CCR = 0x103 (write-through), 0x80020446 CCR = 0x105 (copy-back), 0x80020458 |= 0x808
    ok = (u16(img, 0x80020434) >> 8 == 0xD1 and u32(img, 0x800206A8) == 0xFF00001C and u16(img, 0x800205CC) == 0x0103
          and u16(img, 0x800205CE) == 0x0105 and u16(img, 0x800205D0) == 0x0808)
    check('os %s: CCR setters: 0xA0020434 writes 0x103 (write-through), 0xA0020446 0x105 (copy-back), 0x808 = ICI|OCI' % label, ok)
    # the start-up calls the copy-back one: the routine that clears YRAM (0xE5017000) and IL RAM (0xE5200000)
    starts = [p for p in lits(img, 0xA0020446) if any(0 < p - q < 0x60 for q in lits(img, 0xE5200000))]
    check('os %s: start-up (after clearing X/Y/IL RAM) sets CCR 0x105: both caches on, copy-back, P1 and U0' % label,
          len(starts) == 1, 'at %s' % [hex(p) for p in starts])
    # the full flush: purge (0x80020474) + ICI|OCI (0x800204EA), hashed as gint-cu does
    h = 0x811C9DC5
    for a, n in ((0x80020474, 0x94), (0x800205D0, 2), (0x800206A8, 4)):
        h = fnv(h, img[a - 0x80000000:a - 0x80000000 + n])
    check('os %s: full cache flush 0x800204EA: FNV-1a 0x%08X (gint-cu cu_cache_flush checks it)' % (label, h), h == FLUSH_HASH)
    po, pn = POWEROFF[label[:5]]
    refs = words(img, 0xA00204EA)
    check('os %s: only PowerOff names the full flush (no storage write flushes the caches)' % label,
          len(refs) == 1 and po <= refs[0] < po + pn + 0x400 and not words(img, 0xA0020508) and not words(img, 0xA00205D2),
          [hex(r) for r in refs])
    # the per-app scratch: a routine sets the bump pointer to 0x8C1E0000 and clears 0xC4000 words (to 0x8C4F0000)
    clr = [p for p in lits(img, 0x8C1E0000) if lits(img, 0x000C4000, p - 0x80000020, p - 0x7FFFFFE0)]
    check('os %s: the OS clears 0x8C1E0000-0x8C4F0000 itself at each app start (its apps\' scratch: the running app holds its bottom)' % label,
          len(clr) == 2 and clr[1] - clr[0] < 0x20 and lits(img, 0x8C4F0000) and lits(img, 0x8C240000), [hex(p) for p in clr])
    # nothing in OS code names RAM from 0x8C4F0000 to the loader's 0x8C800000 (16-aligned literals, P1 and P2)
    high = [v for v in (0x8C4F0000, 0x8C500000, 0x8C600000, 0x8C700000, 0x8C7E0000, 0x8C7F0000, 0xAC700000, 0xAC7F0000)
            for _ in lits(img, v)]
    check('os %s: no OS code names RAM at 0x8C4F0000 or above (the loader, its table, the add-in code)' % label,
          high == [0x8C4F0000], [hex(v) for v in high])
    check('os %s: cold boot clears 0x8C000000-0x8C160000 (OS data, its stack): never handed out' % label,
          len(lits(img, 0x8C160000)) == 2)

# --- 2. the sources ---------------------------------------------------------------------------
lc = read(os.path.join(LDR, 'src', 'launch.c'))
check('loader: the user RAM and first free area as before (8 x 64 KiB at 0x8C160000, free RAM from 0x8C200000)',
      lc.count('tlb_write(55 + i, 0x08100000u + i * 0x10000u,') == 2 and 'PTEL_1M' not in lc
      and 'info[2] = 0x10; info[3] = 0x8C200000;' in lc and 'info_ram(2, 0x8C200000u, FTABLE)' in lc)
check('loader: flash mode adds the page table\'s unused tail as a second area, before tag 0x12',
      -1 < lc.find('info_ram(n, (FTABLE + pages * 4 + 31) & ~31u, LOADER_BASE)') < lc.find('info[n++] = 0x12;'))
hl = read(os.path.join(LDR, 'host', 'launch.c'))
check('loader: host test pins the lists (RAM mode as before, flash mode with the tail)',
      'info[7] == ((0x8C7E0000 + pages * 4 + 31) & ~31u)' in hl and 'info[2] == 0x10 && info[3] == 0x8C200000' in hl
      and '0x8C300000' not in hl)
sy = read(os.path.join(GCU, 'src', 'kernel', 'syscalls.S'))
check('gint-cu: a storage write in flash mode returns through cu_cache_flush, cu_fscall\'s r0 kept',
      re.search(r'\.viafs:.*?jsr\t@r1.*?mov\.l\tr0, @-r15\s+mov\.l\t\.cu_cflush, r1\s+jsr\t@r1.*?mov\.l\t@r15\+, r0', sy, re.S)
      is not None and '.long\t_cu_cache_flush' in sy)
cc = read(os.path.join(GCU, 'src', 'cu', 'cache.c'))
check('gint-cu: cu_cache_flush hashes the routine (0x%08X), runs it at 0xA00204EA with IMASK 15' % FLUSH_HASH,
      'ok = (h == 0x%08Xu);' % FLUSH_HASH in cc and '0xA00204EAu' in cc and 'sr | 0x000000F0' in cc)
kc = read(os.path.join(GCU, 'src', 'kernel', 'kernel.c'))
check('gint-cu: fx-CG100 with the stack outside user RAM: _uram to its end, no canary; areas named _ld1.._ld4',
      'uram_end = hi;' in kc and 'gint_stack_top = NULL;' in kc and 'count++;' in kc)
st = read(os.path.join(GCU, 'src', 'kernel', 'start.c'))
sb = st[st.find('int start('):]
check('gint-cu: start() first, reading no variable: euram not mapped -> uram_move, else -1',
      'static bool uram_covers(void)' in st and 'utlb_translate' in st
      and -1 < sb.find('if(!uram_covers() && !uram_move(load_type, load_info))\n\t\treturn -1;') < sb.find('rc = start2(')
      and st.find('regcpy(ldata, sdata, rdata);') < st.find('int start('))
check('gint-cu: uram_move only under the loader\'s own map (MPM0, 8 x 64 KiB at 0x0C160000, free RAM from 0x8C200000, euram <= 1 MiB)',
      'load_type != 0x4d504d30' in st and 'URAM_OLD + i * 0x10000 || sz != 0x10000' in st
      and 'lo != (0x80000000 | URAM_NEW) || hi < lo + 0x110000' in st and 'gint_linker_value(euram) > URAM_VA + 0x100000' in st)
check('gint-cu: the UTLB change runs through P2, 256-aligned, entry 55, PTEH/MMUCR put back',
      '__attribute__((noinline, aligned(256), section(".text.cu_uram")))' in st and '(0xa0000000 | pa)' in st
      and '(55u << 10)' in st and '*pteh = h;' in st and '*mmucr = m;' in st)
kk = read(os.path.join(GCU, 'src', 'kernel', 'kernel.c'))
check('gint-cu: kinit, user RAM moved: the first area starts 1 MiB on, the old 512 KiB is an area',
      'if(moved && first) load_arena_start += 0x100000;' in kk and 'arena->start = (void *)0x8c160000;' in kk
      and 'arena->end = (void *)0x8c1e0000;' in kk)
dm = read(os.path.join(GCU, 'src', 'dma', 'dma.c'))
sd = dm[dm.find('static int dma_setup('):]
check('gint-cu: dma_setup writes back P1 sources (ocbwb), purges P1 destinations (ocbp), synco, before the channel starts',
      'ocbwb @%0' in dm and 'ocbp @%0' in dm
      and -1 < sd.find('dma_cache_range(src, src_mode') < sd.find('dma_cache_range(dst, dst_mode') < sd.find('"synco"') < sd.find('ch->CHCR.DE = 0;'))
dv = read(os.path.join(GCU, 'src', 'render-cg', 'dvram.c'))
check('gint-cu: VRAM is P1 (cached) on the fx-CG100 only, P2 elsewhere (both buffers)',
      "gint[HWCALC] == HWCALC_FXCG100 ? 0x80000000 : 0xa0000000" in dv and dv.count('| dvram_segment();') == 2)
th = read(os.path.join(HERE, '..', 'src', 'theme.c'))
check('CG100+: theme.c drops cache lines only for a P2 VRAM (a P1 one is read as it is)',
      'if((ad >> 29) == 5) {' in th)
check('gint-cu: link limit 1019k (1 MiB minus the VBR\'s 5 KiB)', 'l = 1019k' in read(os.path.join(GCU, 'fxcg50.ld.c')))
sc = read(os.path.join(ROOT, 'lib', 'sys.c'))
check('CG100+: cg_ram_free counts _uram and _ld1.._ld3', '{ "_uram", "_ld1", "_ld2", "_ld3" }' in sc)
check('CG100+: tools/build-giac.sh is on build.sh\'s toolchain, which calls it', 'CG_TOOLCHAIN=$TC CG_GIAC_OPTIONAL=0 ../tools/build-giac.sh' in read(os.path.join(ROOT, 'build.sh'))
      and '.local/share/cg100-toolchain' in read(os.path.join(ROOT, 'tools', 'build-giac.sh')))
try:
    syms = subprocess.run([NM, ELF], capture_output=True, text=True).stdout
except OSError:
    syms = ''
check('CG100+ links cu_cache_flush (gint-cu v1hw)', ' _cu_cache_flush' in syms, 'no ELF' if not syms else '')
m = re.search(r'^([0-9a-f]+) B _euram$', syms, re.M)
eur = int(m.group(1), 16) if m else 0
# (V110POLISH: with room for what gint puts after it at the start, its heap's root and the loader's areas: with 32 bytes left
#  CG100+ did not start at all)
check('CG100+: its static RAM (0x%x) fits the loader\'s 512 KiB (no move), 512 B to spare' % eur, 0 < eur <= 0x08180000 - 512)
try:
    bsyms = subprocess.run([NM, '-S', BIG_ELF], capture_output=True, text=True).stdout
except OSError:
    bsyms = ''
m = re.search(r'^([0-9a-f]+) ([0-9a-f]+) t _uram_remap$', bsyms, re.M)
check('HwBig: uram_remap is 256-aligned and under 256 bytes (one 4 KiB page, run through P2)',
      m is not None and int(m.group(1), 16) % 256 == 0 and int(m.group(2), 16) < 256, m.group(0) if m else 'no symbol')
m = re.search(r'^([0-9a-f]+) B _euram$', bsyms, re.M)
check('HwBig: linked past 512 KiB (it needs the move)', m is not None and 0x08180000 < int(m.group(1), 16) <= 0x08200000)


# --- 3. the emulator ---------------------------------------------------------------------------------
MEM = None
for l in syms.splitlines():
    if l.endswith(' _giac_mem'): MEM = int(l.split()[0], 16)
ready = all(os.path.exists(p) for p in (CGEMU, FLASH, MPM_HW, MPM_F3, GIAC, NORMAL, BIG, BIGF)) and MEM
import emustore
from onbcfg import seen_cfg
SEEN = seen_cfg()
def emu(name, keys, mpm, g3a, peek=True):
    os.makedirs(OUT, exist_ok=True)
    shot = os.path.join(OUT, name + '.png')
    g = g3a + (':' + os.path.basename(g3a) if g3a in (BIG, BIGF) else '')
    steps = keys.split() + ['panel=' + shot] + (['peek=0x%x:14' % MEM] if peek else [])
    # V1ONB: CG100+'s welcome tour counted as shown (tests/onbcfg.py): HwBig ignores the file
    p = emustore.cgemu(steps, g, [(mpm, 'mpm.bin'), (SEEN, 'CG100P.CFG')])
    mem = None
    mm = re.search(r'peek 0x[0-9a-f]+:((?: [0-9a-f]{8})+)', p.stdout)
    if mm: mem = [int(w, 16) for w in mm.group(1).split()]
    return shot, mem, p.stdout + p.stderr
def same_png(a, b):
    try:
        from PIL import Image
    except ImportError:
        return open(a, 'rb').read() == open(b, 'rb').read()
    if not (os.path.exists(a) and os.path.exists(b)): return False
    A, B = Image.open(a).convert('RGB'), Image.open(b).convert('RGB')
    return A.size == B.size and A.tobytes() == B.tobytes()
L = dict(A='XTT', B='FRAC', C='SQRT', E='SQUARE', G='COMMA', I='COS', R='6', T='DIV', N='8', O='9', P='4', M='7',
         D='POW', F='EXP', H='SIN', J='TAN', K='LPAR', L='RPAR', Q='5', S='MUL', U='1', V='2', W='3', X='PLUS',
         Y='MINUS', Z='0')
def cmd(w): return '1 SHIFT CATALOG ' + ' '.join(L[c] for c in w) + ' EXE '
INT = cmd('INTEGRATE') + 'FRAC SQRT XTT RIGHT DOWN 1 PLUS XTT EXE'
# (name, keys, loader, file, reference frame, what)
FIRST = [
    ('giac-int-hw', INT, MPM_HW, GIAC, os.path.join(GREF, 'int-sqrtx-1px.png'), 'giac\'s answer, cu-loader v1hw'),
    ('giac-int-f3', INT, MPM_F3, GIAC, os.path.join(GREF, 'int-sqrtx-1px.png'), 'the same with flash3\'s loader (before)'),
    ('normal-calc-hw', '1 1 PLUS 2 EXE', MPM_HW, NORMAL, None, 'normal build (RAM mode), cu-loader v1hw'),
    ('normal-calc-f3', '1 1 PLUS 2 EXE', MPM_F3, NORMAL, None, 'normal build (RAM mode), flash3\'s loader'),
    ('hwbig-hw', 'wait=500', MPM_HW, BIG, os.path.join(REF, 'hwbig-hw.png'),
     'HwBig (RAM mode): 600 KiB static OK, user RAM 1024 KiB, the old 512 KiB an area, the stack outside'),
    ('hwbigf-hw', 'wait=1500', MPM_HW, BIGF, os.path.join(REF, 'hwbigf-hw.png'),
     'HwBigF (flash mode): the same, and the page table\'s tail an area'),
    ('hwbigf-f3', 'wait=1500', MPM_F3, BIGF, os.path.join(REF, 'hwbigf-f3.png'), 'HwBigF under flash3\'s loader: moved too'),
    ('hwbig-f3', 'wait=500', MPM_F3, BIG, os.path.join(REF, 'hwbig-f3.png'),
     'HwBig under flash3\'s loader (the same map): moved too, the same frame as v1hw\'s'),
]
THEN = [
    ('giac-kept-hw', cmd('SIMPLIFY') + 'SQRT 3 PLUS 2 SQRT 2 EXE HOME TOOLS OK wait=3000 EXE wait=3000 1', MPM_HW, GIAC,
     os.path.join(GREF, 'kept-after-restart.png'), 'history saved from flash (storage writes, each now flushing) and back'),
    ('giac-offon-hw', 'SHIFT AC wait=4000 ON wait=3000', MPM_HW, GIAC, os.path.join(GREF, 'off-on.png'),
     'daily: SHIFT AC, ON: HOME as before'),
    ('giac-exit-hw', 'HOME TOOLS OK wait=3000 EXE wait=3000', MPM_HW, GIAC, os.path.join(GREF, 'exit-first-exe.png'),
     'daily: Exit CG100+, one EXE starts it again'),
    ('scratch-big-hw', 'wait=500 peek=0x8c0a19ac:1', MPM_HW, BIG, None, ''),
    ('scratch-giac-hw', INT + ' peek=0x8c0a19ac:1', MPM_HW, GIAC, None, ''),
]
if not ready:
    for c in FIRST + THEN:
        check('emulator: ' + c[0], False, 'not ready (see Needs)')
else:
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        res = dict(zip([c[0] for c in FIRST], ex.map(lambda c: emu(c[0], c[1], c[2], c[3], c[3] == GIAC), FIRST)))
        res.update(zip([c[0] for c in THEN], ex.map(lambda c: emu(c[0], c[1], c[2], c[3], c[3] == GIAC and c[4] is not None), THEN)))
    os.makedirs(REF, exist_ok=True)
    for name, keys, mpm, g3a, ref, what in FIRST + THEN:
        shot, mem, log = res[name]
        if ref is None: continue
        if RECORD and ref.startswith(REF) and os.path.exists(shot):
            open(ref, 'wb').write(open(shot, 'rb').read())
        check('emulator: %s: %s' % (name, what), same_png(shot, ref), '%s' % shot)
    check('emulator: HwBig: the same frame under both loaders', same_png(res['hwbig-hw'][0], res['hwbig-f3'][0]))
    check('emulator: normal build: the same frame under both loaders', same_png(res['normal-calc-hw'][0], res['normal-calc-f3'][0])
          and os.path.getsize(res['normal-calc-hw'][0]) > 2000)
    # the OS's per-app scratch (bump pointer [0x8C0A19AC], from 0x8C1E0000) while an add-in runs: in use (the
    # old user RAM, an area after a move, stops at 0x8C1E0000), and below 0x8C200000 (free RAM, the moved page)
    for nm in ('scratch-big-hw', 'scratch-giac-hw'):
        ms = re.search(r'peek 0x8c0a19ac: ([0-9a-f]{8})', res[nm][2])
        bp = int(ms.group(1), 16) if ms else 0
        check('emulator: %s: the OS holds 0x8C1E0000-0x%08X: above the old user RAM, below the free RAM' % (nm, bp),
              0x8C1E0000 < bp < 0x8C200000, res[nm][2][-300:] if not ms else '')
    hw, f3 = res['giac-int-hw'][1], res['giac-int-f3'][1]
    if hw and f3:
        # (V200GIAC: giac_run.c's words; what each loader leaves as areas is on HwBigF's screen)
        check('emulator: giac asked, started and its file looked through once under both loaders', hw[1] == f3[1] == hw[10] == f3[10] == hw[11] == f3[11] == 1, (hw, f3))
        check('emulator: its file is found where it lies under both', hw[12] > 0 < f3[12] and hw[4] > 0 < f3[4], (hw, f3))
        check('emulator: giac holds %d B with v1hw, %d B with flash3' % (hw[2], f3[2]), 0 < hw[2] == f3[2] < 1 << 20)
        check('emulator: nothing thrown out', hw[7] == f3[7] == 0, (hw, f3))
        if VERB: print('     v1hw: %s\n     flash3: %s' % (hw, f3))
    else:
        check('emulator: giac_mem read under both loaders', False, (res['giac-int-hw'][2] + res['giac-int-f3'][2])[-400:])

print('v1hwtest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)
