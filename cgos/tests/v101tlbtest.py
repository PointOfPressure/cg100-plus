#!/usr/bin/env python3
"""V101TLB: the normal CG100+ without lib/tlb (CGDoom's, GPL-2.0 only), REPORT-v101tlb.md.
lib/tlb kept the add-in's code pages mapped while the OS ran (snapshot, pinning below MMUCR.URB, repair after every
world switch). lib/codemap.c and codemap.S do it now: a page table of the RAM copy that gint-cu's TLB-miss handler
maps from in gint's world, and an exception table of our own that the OS world runs under (a miss on the add-in's
pages mapped from the same table, everything else on to the OS); at exit the loader's map and the OS's own table back.
1. source    lib/tlb gone and nothing names it; cg100.cmake refuses a gint without GINT_CU_FLASH; build.sh defaults to
             toolchain-v1hw; sys.c sets codemap up before the clock and the link and undoes it in its destructor
2. builds    the normal CGOS.g3a links codemap and none of lib/tlb, in what the loader copies to RAM, its static RAM in the loader's 512 KiB;
             the blob's vectors at +0x100/+0x400/+0x600; giac's file has none of lib/tlb either
3. emulator  cgemu (casio-cg100 v1giac) on Sayer's OS 02.20: the normal build started by the 1.0.0 loader (cu-loader
             v1release), in RAM or from flash as its size says, on the 15 MB storage OS and on the 4.7 MB dump; with older loaders; the test build
             (tools/build-codemap-test.sh: in RAM, without the second Python) that drops every code TLB entry before each OS call, so the OS world has to
             take misses on CG100+'s pages; the OS's exception table back after Exit CG100+
4. licence   System > Version > TOOLS > Licence in both builds (sim): GPL-3.0 or later, the three source repositories
Needs (else those cases FAIL): cgos/CGOS.g3a (./build.sh cgos), cgos/.CGGIAC.CGP (tools/build-giac.sh),
cgos/CGOS-cmtest.g3a (tools/build-codemap-test.sh), ~/dev/cg100/v1giac/{cgemu,flash-storage.bin},
~/dev/cg100/casio-emu/dump/flash_full.bin (PRIVATE), the cu-loader builds named below.
  python3 tests/v101tlbtest.py [-v] [--record]       (--record rewrites v101tlb_ref/ from this run: look at every frame)"""
import concurrent.futures, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
VERB, RECORD = '-v' in sys.argv, '--record' in sys.argv
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
HOME = os.path.expanduser('~')
VG = os.path.join(HOME, 'dev', 'cg100', 'v1giac')
CGEMU, F15 = os.path.join(VG, 'cgemu'), os.path.join(VG, 'flash-storage.bin')
F47 = os.path.join(HOME, 'dev', 'cg100', 'casio-emu', 'dump', 'flash_full.bin')     # Sayer's calculator, 9 Dec: 4.7 MB storage
MPM = {'v1release (1.0.0)': os.path.join(HOME, 'dev', 'cu-loader-v1release', 'build', 'mpm.bin'),
       'v1osapp': os.path.join(HOME, 'dev', 'cu-loader-v1osapp', 'build', 'mpm.bin'),
       'v1hw': os.path.join(HOME, 'dev', 'cu-loader-v1hw', 'build', 'mpm.bin'),
       'flash3': os.path.join(HOME, 'dev', 'cu-loader-flash3', 'build', 'mpm.bin')}
REL = MPM['v1release (1.0.0)']
sys.path.insert(0, HERE)
from partfiles import GIAC             # the normal build with giac's file in storage
NORMAL, CMT = (os.path.join(ROOT, 'cgos', n) for n in ('CGOS.g3a', 'CGOS-cmtest.g3a'))
RAM_MAX = 0x7000 + 0x370000           # the loader copies 0x370000 bytes of code to RAM; the file has 0x7000 of header and icons before it
IN_RAM = os.path.exists(NORMAL) and os.path.getsize(NORMAL) <= RAM_MAX     # (what follows also knows a larger one, from flash)
ELF = os.path.join(ROOT, 'cgos', 'build-cg', 'cgos')
GELF = os.path.join(ROOT, 'build-giac', 'giac.elf')
CELF = os.path.join(ROOT, 'build-cmtest', 'cgos', 'build-cg', 'cgos')
TC = os.environ.get('CG_TOOLCHAIN') or os.environ.get('CG100_TOOLCHAIN') or os.path.join(HOME, '.local', 'share', 'cg100-toolchain')
NM = os.path.join(TC, 'bin', 'sh-elf-nm')
REF, OUT = os.path.join(HERE, 'v101tlb_ref'), os.path.join(HERE, 'out', 'v101tlb')
OS_VBR = 0x80020F00         # OS 02.20's own exception table
passed = total = 0
def check(name, ok, info=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if not ok or VERB: print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, info))
def read(*p):
    try: return open(os.path.join(ROOT, *p), errors='replace').read()
    except OSError: return ''
def code_only(s):
    return re.sub(r'/\*.*?\*/|//[^\n]*', '', s, flags=re.S)
def syms(elf):
    try: return subprocess.run([NM, elf], capture_output=True, text=True).stdout
    except OSError: return ''
def sym(s, name):
    m = re.search(r'^([0-9a-f]+) \w _%s$' % re.escape(name), s, re.M)
    return int(m.group(1), 16) if m else None

# --- 1. source ---------------------------------------------------------------------------------------
check('source: lib/tlb is gone', not os.path.exists(os.path.join(ROOT, 'lib', 'tlb')))
names = []
for d in ('lib', os.path.join('cgos', 'src'), os.path.join('cgos', 'hook')):
    for dp, dn, fn in os.walk(os.path.join(ROOT, d)):
        dn[:] = [x for x in dn if x != 'build-cg' and x != 'build']
        for f in fn:
            if f.endswith(('.c', '.h', '.S', '.cmake', '.txt')):
                if re.search(r'gtlb|tlb/tlb\.h', code_only(open(os.path.join(dp, f), errors='replace').read())):
                    names.append(os.path.join(dp, f))
check('source: no lib or cgos code names lib/tlb (gtlb_*, tlb/tlb.h)', not names, ' '.join(names)[:300])
gpl2 = [f for f in os.listdir(os.path.join(ROOT, 'lib')) if f.endswith(('.c', '.h', '.S'))
        and re.search(r'GPL-2\.0|GPL v2|version 2 of the License', read('lib', f))]
check('source: no lib file says GPL-2.0', not gpl2, ' '.join(gpl2))
# (the loader maps a build of up to 0x370000 bytes with 64 KiB entries: quitting must put every one of them back)
cap = re.search(r'if\(n64 > (\d+)\) n64 = (\d+);', read('lib', 'codemap.c'))
check('source: quitting maps all of the largest build the loader copies again (0x370000 bytes of code)',
      bool(cap) and cap.group(1) == cap.group(2) and int(cap.group(1)) * 0x10000 == 0x370000, cap and cap.group(0))
cm = read('lib', 'cg100.cmake')
check('source: cg100.cmake builds lib/*.c and lib/*.S, no tlb folder', '"${CG_LIB_DIR}/*.S"' in cm and '/tlb/' not in cm)
check('source: cg100.cmake refuses a gint without GINT_CU_FLASH, for every add-in',
      'lib needs gint-cu with GINT_CU_FLASH' in cm and cm.index('lib needs gint-cu') < cm.index('function(cg100_addin)'))
bs = read('build.sh')
check('source: build.sh defaults to get-toolchain.sh\'s folder, and names no folder of one machine (nor does build-giac.sh)',
      'TC=${CG_TOOLCHAIN:-${CG100_TOOLCHAIN:-$HOME/.local/share/cg100-toolchain}}' in bs
      and not re.search(r'(HOME|~)/dev/', bs + read('tools', 'build-giac.sh')))
cu = os.path.join(TC, 'share', 'fxsdk', 'sysroot', 'sh3eb-elf', 'include', 'gint', 'cu.h')
check('source: the toolchain\'s gint has GINT_CU_FLASH', os.path.exists(cu) and '#define GINT_CU_FLASH' in open(cu).read())
sy = code_only(read('lib', 'sys.c'))
i_cm, i_clk, i_rem = sy.find('cg_codemap_init(safe, cg_image_size());'), sy.find('clock_start(TICK_MS);'), sy.find('cg_remote_start();')
check('source: sys.c sets codemap up at start, before the clock and the USB link', 0 < i_cm < i_clk < i_rem)
dt = sy[sy.find('__attribute__((destructor))'):]
check('source: sys.c\'s destructor (every way out, abort() too) undoes it', 'cg_codemap_quit();' in dt[:400])
cc = code_only(read('lib', 'codemap.c'))
check('source: codemap does nothing when the loader runs the add-in from flash (it maps the pages itself)',
      re.search(r'if\(gint_cu_flash_pages\) \{[^}]*return true;\s*\}', cc) and cc.index('if(gint_cu_flash_pages) {') < cc.index('code_phys(image_size)'))
check('source: a safe start (DEL) keeps the OS\'s own exception table, the table still in gint\'s world',
      'if(safe || !s)' in cc and cc.index('gint_cu_flash_pages = (uint32_t)pages;') < cc.index('if(safe || !s)'))
ch = code_only(read('lib', 'cg.h'))
check('source: cg_flash_mode() means "from flash" (the table\'s first page below RAM), not "a table"',
      '< 0x0C000000u' in ch and 'gint_cu_flash_table' in ch)
for f, what in (('files.c', 'file calls'), ('power.c', 'power-off'), ('battery.c', 'battery reads')):
    s = code_only(read('lib', f))
    check('source: %s: %s are one world switch with nothing to repair after' % (f, what),
          'cg_os_run(' in s and 'gtlb' not in s and 'tlb/' not in s)

# --- 2. builds ---------------------------------------------------------------------------------------
s = syms(ELF)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import packcore
n = packcore.unpack(open(NORMAL, 'rb').read()) if os.path.exists(NORMAL) else b''       # (V210PACK: as it is once it has unpacked itself)
check('build: the normal CGOS.g3a is in what the loader copies to RAM (%d B of %d)' % (len(n), RAM_MAX), 0 < len(n) <= RAM_MAX, 'not built' if not n else '')
check('build: the test build is one the loader copies to RAM', os.path.exists(CMT) and 0 < os.path.getsize(CMT) <= RAM_MAX, 'tools/build-codemap-test.sh')
check('build: it links codemap', all(sym(s, x) for x in ('cg_codemap_init', 'cg_codemap_quit', 'cg_codemap_blob')),
      'no ELF' if not s else '')
check('build: it has none of lib/tlb', s != '' and not re.search(r' _gtlb|_cgd_tlb', s))
eur = sym(s, 'euram')
check('build: its static RAM ends at 0x%x, inside the loader\'s 512 KiB user RAM' % (eur or 0), eur and eur <= 0x08180000)
blob, end = sym(s, 'cg_codemap_blob'), sym(s, 'cg_codemap_blob_end')
check('build: the exception table is 2 KiB (0x100, 0x400, 0x600, leave at 0x640, data at 0x7C0)',
      blob is not None and end is not None and end - blob == 0x800)
if blob is not None and n:
    off = blob - 0x00300000 + 0x7000           # the image is at 0x00300000, after the 0x7000-byte header
    b = n[off:off + 0x800]
    check('build: its vectors start with stc vbr (0x100, 0x600) and the miss handler (0x400)',
          b[0x100:0x102] == b'\x00\x22' and b[0x600:0x602] == b'\x00\x22' and b[0x400:0x402] == b'\x07\x22', b[0x100:0x102].hex())
else:
    check('build: its vectors start with stc vbr (0x100, 0x600) and the miss handler (0x400)', False, 'no build')
gs = syms(GELF)
check('build: giac\'s file has none of lib/tlb', ' _malloc' in gs and not re.search(r' _gtlb|_cgd_tlb', gs),
      'no ELF (tools/build-giac.sh)' if not gs else '')

# --- 3. emulator -------------------------------------------------------------------------------------
import emustore
from onbcfg import seen_cfg
SEEN = seen_cfg()
def emu(name, keys, g3a=NORMAL, mpm=REL, flash=F15):
    os.makedirs(OUT, exist_ok=True)
    shot = os.path.join(OUT, name + '.png')
    if os.path.exists(shot): os.remove(shot)
    # (the start is made once and kept under a hash of all that is in it, the TLB saved with it; the rest runs every time)
    p = emustore.cgemu(keys.split() + ['panel=' + shot], g3a, [(mpm, 'mpm.bin'), (SEEN, 'CG100P.CFG')], flash)
    peeks = [[int(w, 16) for w in m.split()] for m in re.findall(r'peek 0x[0-9a-f]+:((?: [0-9a-f]{8})+)', p.stdout)]
    return shot, peeks, p.stdout + p.stderr
def emu_os(name, keys, g3a=NORMAL):
    os.makedirs(OUT, exist_ok=True)
    shot = os.path.join(OUT, name + '.png')
    if os.path.exists(shot): os.remove(shot)
    p = emustore.cgemu(keys.split() + ['panel=' + shot], g3a, [(REL, 'mpm.bin'), (SEEN, 'CG100P.CFG')], F15, ['--os', '--raw', '--key-ms', '20'])
    peeks = [[int(w, 16) for w in m.split()] for m in re.findall(r'peek 0x[0-9a-f]+:((?: [0-9a-f]{8})+)', p.stdout)]
    return shot, peeks, p.stdout + p.stderr
# V110MERGE: every emulator run that needs nothing from another starts at once (the suite went past run.sh's 900 s
# under load when 8 of its 18 runs went one after another): stage 1 below, then the runs that need a peek from it.
EX = concurrent.futures.ThreadPoolExecutor(16)
def same_png(a, b):
    try:
        from PIL import Image
    except ImportError:
        return open(a, 'rb').read() == open(b, 'rb').read()
    if not (os.path.exists(a) and os.path.exists(b)): return False
    A, B = Image.open(a).convert('RGB'), Image.open(b).convert('RGB')
    return A.size == B.size and A.tobytes() == B.tobytes()
def ref(shot, name):
    r = os.path.join(REF, name + '.png')
    if RECORD and os.path.exists(shot):
        os.makedirs(REF, exist_ok=True)
        subprocess.run(['cp', shot, r])
    return same_png(shot, r)

cs = syms(CELF)
need = [CGEMU, F15, F47, NORMAL, CMT] + list(MPM.values())
ready = all(os.path.exists(p) for p in need) and s and cs
def addrs(st):
    a = sym(st, 'g_os_side')
    return a
CALC = 'wait=1500 1 1 PLUS 2 EXE'
RESTART = CALC + ' HOME TOOLS OK wait=3000 EXE wait=3000 1'
OFFON = CALC + ' SHIFT AC wait=4000 ON wait=3000'
st = sym(s, 'g_os_side')
EXIT_OS = None
if st and os.path.exists(NORMAL):
    p1 = 0x8C160000 + ((st & ~3) - 0x08100000)          # user RAM through P1: the TLB has changed after the exit
    EXIT_OS = EX.submit(emu_os, 'exit-os', 'TOOLS wait=3000 EXE wait=3000 1 1 PLUS 2 EXE wait=500 HOME TOOLS wait=500 OK '
                        'wait=3000 peek=0x%x:1' % p1)
if not ready:
    for i in range(16):
        check('emulator: case %d' % (i + 1), False, 'not ready (see Needs): ' + ' '.join(p for p in need if not os.path.exists(p)))
else:
    st, cst = sym(s, 'g_os_side'), sym(cs, 'g_os_side')
    # g_os_side (bool, then padding), g_blob, g_pages are laid out together (lib/codemap.c's statics)
    order = sorted((sym(s, k), k) for k in ('g_os_side', 'g_blob', 'g_pages'))
    corder = sorted((sym(cs, k), k) for k in ('g_os_side', 'g_blob', 'g_pages'))
    def state(peek, order):
        base = order[0][0] & ~3
        d = {}
        for a, k in order:
            w = peek[(a - base) // 4]
            d[k] = (w >> (8 * (3 - (a - base) % 4))) & 0xFF if k == 'g_os_side' else w
        return d
    def vars_peek(order):
        base = order[0][0] & ~3
        return 'peek=0x%x:%d' % (base, (order[-1][0] - base) // 4 + 1)
    CASES = [
        ('rel-15', CALC + ' ' + vars_peek(order), NORMAL, REL, F15),
        ('rel-47', CALC + ' ' + vars_peek(order), NORMAL, REL, F47),
        ('rel-15-restart', RESTART + ' ' + vars_peek(order), NORMAL, REL, F15),
        ('rel-15-offon', OFFON + ' ' + vars_peek(order), NORMAL, REL, F15),
        ('v1osapp', CALC, NORMAL, MPM['v1osapp'], F15),
        ('v1hw', CALC, NORMAL, MPM['v1hw'], F15),
        ('flash3', CALC, NORMAL, MPM['flash3'], F15),
        ('cm-15-restart', RESTART + ' ' + vars_peek(corder), CMT, REL, F15),
        ('cm-47-restart', RESTART + ' ' + vars_peek(corder), CMT, REL, F47),
        ('cm-15-offon', OFFON + ' ' + vars_peek(corder), CMT, REL, F15),
    ]
    fut = {c[0]: EX.submit(emu, *c) for c in CASES}
    wos = sym(cs, 'gint_world_os')
    fut['cm-exit-a'] = EX.submit(emu, 'cm-exit-a', CALC + ' peek=0x%x:1' % wos, CMT, REL, F15)
    if os.path.exists(GIAC): fut['giac'] = EX.submit(emu, 'giac', 'wait=3000 1 1 PLUS 2 EXE ' + vars_peek(order), GIAC, REL, F15)
    res = {c[0]: fut[c[0]].result() for c in CASES}
    # stage 2: the test build's data words (the same run again, peeking the table's data: the emulator is deterministic)
    # and gint's OS-world buffer of cm-exit-a's run
    dfut = {}
    for name in ('cm-15-restart', 'cm-47-restart', 'cm-15-offon'):
        shot, peeks, out = res[name]
        d = state(peeks[-1], corder) if peeks else {}
        if d.get('g_os_side') == 1 and d.get('g_blob'):
            keys = (RESTART if 'restart' in name else OFFON) + ' peek=0x%x:5' % (d['g_blob'] + 0x7C0)
            dfut[name] = EX.submit(emu, name + '-d', keys, CMT, REL, F47 if '47' in name else F15)
    ea = fut['cm-exit-a'].result()
    wb = ea[1][-1][0] if ea[1] else 0
    bfut = EX.submit(emu, 'cm-exit-b', CALC + ' peek=0x%x:1' % wb, CMT, REL, F15) if wb else None
    def blobdata(name, order, extra):
        """the exception table's data words of that run: a second, identical run that peeks them"""
        shot, peeks, out = res[name]
        if not peeks: return None
        d = state(peeks[-1], order)
        if not d.get('g_blob'): return None
        return d
    # the normal build, the 1.0.0 loader. In RAM the OS world runs under codemap.S; from flash the loader maps the pages and codemap stays out
    def mode_ok(d):
        if not IN_RAM: return d == {'g_os_side': 0, 'g_blob': 0, 'g_pages': 0}
        return d.get('g_os_side') == 1 and d.get('g_blob', 0) & 0xE0000000 == 0xA0000000 and 896 < d.get('g_pages', 0) <= 0xD00    # 4 KiB pages from 0x300000: the image's place (0x380000 bytes), the LATE text's after it, then the parts', which end before giac's 0x1000000
    how = 'the OS world runs under codemap.S' if IN_RAM else 'it runs from flash, codemap stays out of it'
    for name, what in (('rel-15', '15 MB storage OS'), ('rel-47', '4.7 MB storage (Sayer\'s 9 Dec dump)')):
        shot, peeks, out = res[name]
        d = state(peeks[-1], order) if peeks else {}
        check('emulator: %s, 1.0.0 loader: CG100+ starts, 1+2 = 3, and %s (%s)' % (what, how, d),
              mode_ok(d) and (ref(shot, 'calc') if name == 'rel-15' else os.path.exists(shot)), out[-300:])
    shot, peeks, out = res['rel-15-restart']
    check('emulator: Exit CG100+, one EXE starts it again, the history saved and read back (file calls; %s)' % how,
          ref(shot, 'calc') and peeks and mode_ok(state(peeks[-1], order)), out[-300:])
    shot, peeks, out = res['rel-15-offon']
    check('emulator: SHIFT AC, ON: back where it was (the OS\'s power-off; %s)' % how,
          ref(shot, 'calc') and peeks and mode_ok(state(peeks[-1], order)), out[-300:])
    for name in ('v1osapp', 'v1hw', 'flash3'):
        shot, peeks, out = res[name]
        check('emulator: an older loader (cu-loader %s) starts the same file and 1+2 = 3' % name, ref(shot, 'calc'), out[-300:])
    # the test build: every code TLB entry dropped before each OS call
    for name, what in (('cm-15-restart', '15 MB, restart'), ('cm-47-restart', '4.7 MB, restart'), ('cm-15-offon', '15 MB, off/on')):
        shot, peeks, out = res[name]
        d = state(peeks[-1], corder) if peeks else {}
        ok = d.get('g_os_side') == 1 and d.get('g_blob')
        mis = None
        if ok:
            s2, p2, o2 = dfut[name].result() if name in dfut else (None, [], '')
            if p2:
                osvbr, table, pages, urc, mis = p2[-1]
                ok = ok and osvbr == OS_VBR and pages == d['g_pages'] and table & 0xE0000000 == 0x80000000
        check('emulator: test build (%s): the OS world took TLB misses on CG100+\'s pages and codemap.S mapped them (%s), '
              'and CG100+ went on' % (what, mis), ok and mis and mis > 0
              and (os.path.exists(shot) if '47' in name else ref(shot, 'calc')), out[-300:])
    # the OS's own exception table back after Exit CG100+: gint's saved OS-world CPU state (the world buffer is P1)
    shot, peeks, out = ea
    ok = False
    if bfut:
        shot, peeks, out = bfut.result()
        cpu = peeks[-1][0] if peeks else 0         # gint_drivers[0] is the CPU driver: its cpu_state_t {SR, VBR, ...}
        if cpu:
            shot, peeks, out = emu('cm-exit-c', CALC + ' peek=0x%x:2 HOME TOOLS OK wait=3000 peek=0x%x:2' % (cpu, cpu), CMT, REL, F15)
            if len(peeks) == 2:
                running, after = peeks[0][1], peeks[1][1]
                ok = running & 0xE0000000 == 0xA0000000 and after == OS_VBR
                out = 'running %08x, after %08x' % (running, after)
    check('emulator: the OS world\'s VBR is codemap.S\'s while CG100+ runs and the OS\'s own (0x%08X) after Exit' % OS_VBR,
          ok and ref(shot, 'exit-list'), out[-300:])
    # V200GIAC: giac's file is there and nothing has asked it: the page table is as without it
    if 'giac' in fut:
        shot, peeks, out = fut['giac'].result()
        d, w = state(peeks[-1], order) if peeks else {}, state(res['rel-15'][1][-1], order) if res['rel-15'][1] else {}
        check('emulator: with giac\'s file in storage codemap is as without it (%s)' % d,
              d.get('g_os_side') == 1 and d.get('g_blob') and d.get('g_pages') == w.get('g_pages') and ref(shot, 'giac-calc'), out[-300:])
    else:
        check('emulator: with giac\'s file in storage codemap is as without it', False, 'no cgos/CGGIAC.CGP')

# Exit CG100+ from Casio's own HOME (TOOLS, the loader, CG100+, then HOME TOOLS OK), keys at the pace of a person
# (--raw: the key is up 20 ms later whatever runs): the Add-ins list stays. Without V101FIX's key wait in main.c CG100+
# saved on the way out while OK was still down, the OS kept it as a press and the list started CG100+ again (g_os_side
# 1): lib/tlb's slower start of that save had hidden it here.
if EXIT_OS:
    shot, peeks, out = EXIT_OS.result()
    side = (peeks[-1][0] >> (8 * (3 - (st & 3)))) & 0xFF if peeks else None
    check('emulator: Exit CG100+ with OK tapped as a person does: the Add-ins list stays, CG100+ does not start again '
          '(g_os_side %s)' % side, side == 0 and ref(shot, 'exit-os-list'), out[-300:])
else:
    check('emulator: Exit CG100+ with OK tapped: the Add-ins list stays', False, 'no ELF or no CGOS.g3a')

# --- 4. licence (sim) ------------------------------------------------------------------------------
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
LINES = ['CG100+ is free software: GPL-3.0 or later,', 'no warranty. Source:', 'github.com/PointOfPressure/cg100-plus',
         '(lib/: LGPL-3.0 or later)', 'giac (C) Bernard Parisse, GPL-3.0 or later,', 'and gint-cu, both on branch v1giac:',
         'github.com/PointOfPressure/khicas-cg100', 'github.com/PointOfPressure/gint-cu']
for sim, which in ((SIM, 'the normal build'), (SIMG, 'the giac build')):
    t = drawn(sim, 'TAN DOWN OK TOOLS DOWN EXE')
    got = [l for l in LINES if ('TEXT' in t and l in t)]
    check('licence: %s: System > Version > TOOLS > Licence says the licence and where all of the source is' % which,
          len(got) == len(LINES), 'missing: ' + '; '.join(l for l in LINES if l not in got) if os.path.exists(sim) else 'no ' + sim)
    check('licence: %s: BACK goes back to Version' % which, 'TEXT 0 24 Version' in drawn(sim, 'TAN DOWN OK TOOLS DOWN EXE BACK').split('KEY BACK')[-1])
# every line inside the screen: the sim's own width measure (SIM_TEXTLOG gives x; the frame shows the right edge)
try:
    from PIL import Image
    e = dict(os.environ); e.pop('SIM_VANILLA', None); e.update(SIM_APP='os')
    os.makedirs(OUT, exist_ok=True)
    ppm = os.path.join(OUT, 'licence.ppm')
    with open(ppm, 'wb') as f:
        subprocess.run([SIM, 'TAN', 'DOWN', 'OK', 'TOOLS', 'DOWN', 'EXE'], stdout=f, stderr=subprocess.DEVNULL, env=e, timeout=120)
    im = Image.open(ppm).convert('RGB')
    png = os.path.join(OUT, 'licence.png')
    im.save(png)
    edge = [im.getpixel((im.width - 1 - dx, y)) for dx in range(4) for y in range(40, im.height - 10)]
    check('licence: no line runs into the right edge (the last 4 columns blank)', all(p == edge[0] for p in edge))
    check('licence: the page as reviewed (v101tlb_ref/licence.png)', ref(png, 'licence'))
except ImportError:
    check('licence: no line runs into the right edge', False, 'no PIL')
    check('licence: the page as reviewed', False, 'no PIL')
check('licence: not in Casio\'s own list (SIM_VANILLA: OS Update alone)',
      'Licence' not in drawn(SIM, 'TAN DOWN OK TOOLS', SIM_VANILLA='1') and 'OS Update' in drawn(SIM, 'TAN DOWN OK TOOLS', SIM_VANILLA='1'))

print('v101tlbtest: passed %d of %d' % (passed, total))
sys.exit(0 if passed == total else 1)