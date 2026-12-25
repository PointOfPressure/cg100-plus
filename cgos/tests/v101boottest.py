#!/usr/bin/env python3
r"""V101FIX item 3 (Sayer, 18 Dec 15:12: "the boot into CG100+ doesn't actually work"): Start in CG100+ through the
real loader. On 1.0.0 the setting only took effect when the OS started cold: Casio's PowerOff keeps the OS
running in RAM (ON resumes it) unless its restart flag is set, so a power-off from Casio's HOME came back to
Casio's HOME. CG100+'s power-off hook (offhook.c, CUHOOKS.BIN mode bit 0x100) now sets the OS's restart flag
when Start in CG100+ is On, so the next ON starts the OS, its start hook, and CG100+.

cgemu (tests/v101emu.py: Casio's OS 02.20 + the 1.0.0 loader from Sayer's dump, PRIVATE), this CGOS.g3a put in
the storage and installed through the welcome tour. Each case's screen after ON is compared with the same run's
CG100+ HOME (as the tour left it) or Casio's HOME (before the off):
  - Start On (the tour's choice): off from Casio's HOME, ON: CG100+'s HOME; a long off (30 s) the same; off in
    CG100+, ON: CG100+ again
  - Start Off: off from Casio's HOME, ON: Casio's HOME
  - Start turned On in Power Properties (saved only when CG100+ is left: V101FIX item 4), then off from Casio's
    HOME: CG100+; turned On and the calculator switched off straight away in Settings (the power-off's save)
  - Power-off Effect Casio with Start On: CG100+ after ON too
  - V101GEOM3: Exit CG100+ drops a key the OS kept from a save (the loader's list started CG100+ again with it)
  - with giac's file in storage too: Start On, off from Casio's HOME: its HOME
    python3 tests/v101boottest.py [-v]"""
import os, re, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
import v101emu as E
V = '-v' in sys.argv
passed = total = 0


def check(name, ok, why=''):
    global passed, total
    total += 1
    passed += bool(ok)
    if V or not ok:
        print('%s %s %s' % ('ok  ' if ok else 'FAIL', name, why))


N = 15
miss = E.missing() + [p for p in (E.NORMAL,) if not os.path.exists(p)]
if miss:
    for i in range(N):
        check('emu: not ready', False, 'needs %s' % miss)
    print('v101boottest: passed %d of %d' % (passed, total))
    sys.exit(0)
E.build()
os.makedirs(os.path.dirname(E.shot('x')), exist_ok=True)
S = lambda n: 'shot=' + E.shot('boot-' + n)
P = lambda n: E.shot('boot-' + n)
EXIT = ['TOOLS', 'wait=500', 'EXE', 'wait=3000', 'HOME', 'wait=1500']     # CG100+ left, then Casio's HOME
OFFON = ['SHIFT', 'AC', 'wait=4000', 'ON', 'wait=6000']
on = E.installed(E.NORMAL, 'n-start-on', E.TOUR_START_ON)
off = E.installed(E.NORMAL, 'n-start-off', E.TOUR_START_OFF)
jobs = {
    'on': ['load=' + on, S('on-cg'), *EXIT, S('on-casio'), *OFFON, S('on-after')],
    'long': ['load=' + on, *EXIT, 'SHIFT', 'AC', 'wait=1000', 'long=30', 'ON', 'wait=6000', S('long-after')],
    'cg': ['load=' + on, *OFFON, S('cg-after')],
    'off': ['load=' + off, S('off-cg'), *EXIT, S('off-casio'), *OFFON, S('off-after')],
    'sys': ['load=' + off, *E.SYS_START] + ['OK', 'wait=500', '1', 'wait=500', S('sys-row'), 'HOME', 'wait=1500',
            *EXIT, *OFFON, S('sys-after')],
    'sysoff': ['load=' + off, *E.SYS_START] + ['OK', 'wait=500', '1', 'wait=300', 'SHIFT', 'AC', 'wait=4000', 'ON',
               'wait=4000', S('sysoff-resumed'), 'HOME', 'wait=1500', *EXIT, *OFFON, S('sysoff-after')],
    'casiofx': ['load=' + on, *E.SYS_THEME] + ['DOWN', 'wait=300'] * 2 + ['OK', 'wait=800', '3', 'wait=800', S('casiofx-row'),
                'HOME', 'wait=1500', *EXIT, 'SHIFT', 'AC', 'wait=6000', 'ON', 'wait=6000', S('casiofx-after')],
}
# V101GEOM3: a key pressed during one of CG100+'s saves stays "pressed" for the OS (its keyboard driver's word 02.20
# 0x8C0788C4): the loader's list took it and started CG100+ again. The moment is under 1 ms wide in cgemu, so the test
# is that CG100+ itself has the driver let go (its routine at 0x8029B1A2) on its way out.
jobs['held'] = ['load=' + on, 'TOOLS', 'wait=500', 'watch=8C0788C4:4', *EXIT[2:], S('held-casio')]
gready = os.path.exists(E.GIAC)
if gready:
    gon = E.installed(E.GIAC, 'g-start-on', E.TOUR_START_ON)
    jobs['giac'] = ['load=' + gon, S('giac-cg'), *EXIT, *OFFON, S('giac-after')]
with ThreadPoolExecutor(4) as ex:
    out = dict(zip(jobs, ex.map(lambda k: E.drv(*jobs[k]), jobs)))
cg_home, casio_home = P('on-cg'), P('off-casio')
check('emu: the tour left CG100+\'s HOME (Start On and Off alike)', E.same(P('on-cg'), P('off-cg')), E.diff(P('on-cg'), P('off-cg')))
check('emu: CG100+ left: Casio\'s HOME (Start On and Off alike)', E.same(P('on-casio'), P('off-casio')), E.diff(P('on-casio'), casio_home))
check('emu: CG100+ left: a key the OS kept from a save is dropped (CG100+ is not started again)',
      re.search(r'at 8c0788c4 = 0x0 by 8029b1de\) pr=00[3-7]', out['held']) and E.same(P('held-casio'), P('off-casio')), out['held'][-300:])
check('emu: Casio\'s HOME is not CG100+\'s', E.diff(cg_home, casio_home) > 5000, E.diff(cg_home, casio_home))
check('emu: Start On: off from Casio\'s HOME, ON: CG100+\'s HOME', E.same(P('on-after'), cg_home), E.diff(P('on-after'), cg_home))
check('emu: Start On: a long off (30 s) from Casio\'s HOME: CG100+\'s HOME', E.same(P('long-after'), cg_home), E.diff(P('long-after'), cg_home))
check('emu: Start On: off in CG100+, ON: CG100+\'s HOME again', E.same(P('cg-after'), cg_home), E.diff(P('cg-after'), cg_home))
check('emu: Start Off: off from Casio\'s HOME, ON: Casio\'s HOME', E.same(P('off-after'), casio_home), E.diff(P('off-after'), casio_home))
check('emu: Power Properties: Start in CG100+ turned On (its row redrawn at once)', E.diff(P('sys-row'), P('off-cg')) > 0)
check('emu: Start turned On in Power Properties, CG100+ left: off from Casio\'s HOME, ON: CG100+',
      E.same(P('sys-after'), cg_home), E.diff(P('sys-after'), cg_home))
check('emu: turned On and switched off at once in Settings: ON resumes Settings', E.diff(P('sysoff-resumed'), cg_home) > 0)
check('emu: ... the power-off saved it: off from Casio\'s HOME later, ON: CG100+', E.same(P('sysoff-after'), cg_home),
      E.diff(P('sysoff-after'), cg_home))
check('emu: Power-off Effect Casio, Start On: off from Casio\'s HOME, ON: CG100+', E.same(P('casiofx-after'), cg_home),
      E.diff(P('casiofx-after'), cg_home))
if gready:
    check('emu: giac build: Start On: off from Casio\'s HOME, ON: its HOME', E.same(P('giac-after'), P('giac-cg')),
          E.diff(P('giac-after'), P('giac-cg')))
else:
    check('emu: giac build: not built (tools/build-giac.sh)', False)
src = open('../hook/offhook.c').read()
check('src: offhook.c sets the OS\'s restart flag (HOOK_RESTART 0x100) for 02.20 and 02.00',
      'HOOK_RESTART' in src and '0x8C073514' in src.replace('0x8c', '0x8C') and '0x8C072034' in src.replace('0x8c', '0x8C'))
print('v101boottest: passed %d of %d' % (passed, total))
