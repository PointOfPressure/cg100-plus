"""The emulator driver of v200usbtest.py and v200screenemu.py: tests/v200usb_emu, built with a copy of the emulator that has a USB
cable, lets a file be changed under an add-in, knows OS 02.00, and has data on the USB module's pipes with a computer that reads it."""
import os, re, shutil, struct, subprocess
import v101emu as E
from onbcfg import seen_cfg
HERE = os.path.dirname(os.path.abspath(__file__))

# usbdata.go.txt's places in the emulator's own usb.go (who is there, the default pipe)
USB_PATCHES = [
    ('func (u *usbUnit) write(va, size, val uint32) {\n', 'func (u *usbUnit) write(va, size, val uint32) {\n	u.write1(va, size, val)\n	u.withdraw()\n}\n\nfunc (u *usbUnit) write1(va, size, val uint32) {\n'),
    ('	log    []string\n}', '	log    []string\n	d      usbData\n}'),
    ('		f |= 0x0400\n	}', '		f |= 0x0400\n	}\n	if u.d.brdy&u.reg(0x36) != 0 {\n		f |= 0x0100\n	}'),
    ('	switch o {\n	case 0x04: // SYSSTS', '	if v, ok := u.dataRead(o, size); ok {\n		return v\n	}\n	switch o {\n	case 0x04: // SYSSTS'),
    ('u.dvsq<<4 | 0x0080', 'u.dvsq<<4 | 0x0080 | u.d.ctsq'),
    ('				u.step = -2\n', '				u.step = -2\n				u.dataReset()\n'),
    ('	switch o {\n	case 0x14, 0x15', '	if u.dataWrite(o, size, val) {\n		return\n	}\n	switch o {\n	case 0x14, 0x15'),
    ('			u.done, u.second = true, 0\n', '			u.done, u.second = true, 0\n			u.dataReset()\n			u.stageEnd(u.bus.cpu.cycles)\n'),
    ('	u.valid = true\n	u.regs[0x60]', '	u.valid = true\n	u.stage(r.typ, r.ln)\n	u.regs[0x60]'),
    ('	n := ^uint64(0)\n	if u.step', '	n := u.dataNext()\n	if u.step'),
    ('			n := u.fifo\n', '			n := u.fifo\n			u.stageEnd(now)\n'),
    ('	if u.ints()&u.reg(0x30) != 0 && u.clocked() {', '	u.dataTick(now)\n	if u.ints()&u.reg(0x30) != 0 && u.clocked() {'),
]


def patched(path, old, new):
    s = open(path).read()
    assert old in s, (path, old)
    open(path, 'w').write(s.replace(old, new, 1))


def build(W):
    """the driver, with a copy of the emulator that has a cable and lets a file be changed under an add-in"""
    src = os.path.join(HERE, 'v200usb_emu', 'main.go')
    exe, bd, emu = os.path.join(W, 'usb'), os.path.join(W, 'usb-src'), os.path.join(W, 'emu_go')
    key = E.sha(src, os.path.join(HERE, 'v200usb_emu', 'os200.go.txt'), os.path.join(HERE, 'v200usb_emu', 'usbdata.go.txt'), os.path.join(E.EMU_GO, 'usb.go'), os.path.join(E.EMU_GO, 'memory.go'), os.path.join(E.EMU_GO, 'oscall.go'), __file__)
    kf = exe + '.key'
    if os.path.exists(exe) and os.path.exists(kf) and open(kf).read() == key:
        return exe
    for d in (bd, emu):
        shutil.rmtree(d, ignore_errors=True)
    os.makedirs(bd)
    shutil.copytree(E.EMU_GO, emu, ignore=shutil.ignore_patterns('*_test.go'))
    read = 'func (m *Memory) Read(va, size uint32) uint32 {\n'
    patched(os.path.join(emu, 'memory.go'), read, 'var Cable uint32 // the port bit "the USB cable is in"\n\n' + read
            + '\tif va == 0xA4050162 && Cable != 0 {\n\t\treturn m.mmio.Read(va, size) | Cable\n\t}\n'
            + '\tif va == 0xA4D80040 && Cable != 0 {\n\t\treturn m.mmio.Read(va, size)&^0x8000 | 0x80 // VBUS, as the USB module sees it\n\t}\n')
    write = 'func (m *Memory) Write(va, size, val uint32) {\n'
    patched(os.path.join(emu, 'memory.go'), write, 'var UsbWrite func(va, val uint32) // the USB module and what powers it\n\n' + write
            + '\tif UsbWrite != nil && (va>>12 == 0xA4D80 || va == 0xA4150014 || va == 0xA4150038 || va == 0xA40501D4) {\n\t\tUsbWrite(va, val)\n\t}\n')
    shutil.copy(os.path.join(HERE, 'v200usb_emu', 'os200.go.txt'), os.path.join(emu, 'os200.go'))
    shutil.copy(os.path.join(HERE, 'v200usb_emu', 'usbdata.go.txt'), os.path.join(emu, 'usbdata.go'))
    for old, new in USB_PATCHES:
        patched(os.path.join(emu, 'usb.go'), old, new)
    patched(os.path.join(emu, 'memory.go'), 'cg100OSs = []osAddrs{\n', 'cg100OSs = []osAddrs{\n\t\tcg100OS200,\n')
    patched(os.path.join(emu, 'oscall.go'), ' && !e.mem.mmuAt', '')     # the OS waits for a key, an add-in is mapped
    open(os.path.join(emu, 'v200usb.go'), 'w').write(r'''package cg50emu

func (e *Emulator) DeleteFile(name string) error {
	e.mu.Lock()
	defer e.mu.Unlock()
	if !e.osIdle() {
		return errNotIdle
	}
	p, err := e.syscall(sysMalloc, installBudget, 0x200)
	if err != nil {
		return err
	}
	for i, ch := range "\\\\fls0\\" + name + "\x00" {
		e.mem.W16(uint32(p)+uint32(2*i), uint32(ch))
	}
	_, err = e.syscall(sysBfileDelete, installBudget, uint32(p))
	e.syscall(sysFree, installBudget, uint32(p))
	return err
}

func (e *Emulator) PCLocked() uint32 { return e.cpu.pc }

// an OS function called while the OS waits for a key: the cable's event 0x756A posted, as its interrupt's handler does
func (e *Emulator) OSCall(fn uint32, args ...uint32) error {
	e.mu.Lock()
	defer e.mu.Unlock()
	if !e.osIdle() {
		return errNotIdle
	}
	_, err := e.callOS(fn, installBudget, args...)
	return err
}

func (e *Emulator) FlashFlip(a uint32) { e.mu.Lock(); defer e.mu.Unlock(); e.mem.flash[a] ^= 1 }
''')
    shutil.copy(src, bd)
    open(os.path.join(bd, 'go.mod'), 'w').write('module drv\n\ngo 1.26\n\nrequire cg50emu v0.0.0\n\nreplace cg50emu => %s\n' % emu)
    subprocess.run([E.GO, 'build', '-o', exe, '.'], cwd=bd, check=True)
    open(kf, 'w').write(key)
    return exe


def symbol(elf, name):
    """a symbol's address in an SH (big endian) ELF"""
    b = open(elf, 'rb').read()
    off, = struct.unpack('>I', b[32:36])
    size, num = struct.unpack('>HH', b[46:50])
    sec = [struct.unpack('>10I', b[off + i * size:off + i * size + 40]) for i in range(num)]
    for s in sec:
        if s[1] == 2:                       # SHT_SYMTAB
            text = b[sec[s[6]][4]:sec[s[6]][4] + sec[s[6]][5]]
            for i in range(s[4], s[4] + s[5], 16):
                n, v = struct.unpack('>II', b[i:i + 8])
                if text[n:n + len(name) + 1] == name.encode() + b'\0':
                    return '%08x' % v


def drv(exe, W, flash, *steps):
    # (CG_EMU_CORE=old: the emulator's quick core reads past the cable that build() puts into Memory.Read)
    p = subprocess.run([exe, flash] + [s for s in ' '.join(steps).split(' ') if s], capture_output=True, timeout=3600, cwd=W, env=dict(os.environ, CG_EMU_CORE='old'))
    return p.stdout.decode('latin1') + p.stderr.decode('latin1')


def cfg(W, full, theme):
    """CG100P.CFG after the tour, with this Full Screen and Theme"""
    b = bytearray(open(seen_cfg(), 'rb').read())
    enum = re.sub(r'/\*.*?\*/', '', open('../src/settings.h').read(), flags=re.S)
    si = re.findall(r'\bSI_\w+', enum[enum.index('SI_ANGLE'):enum.index('SI_COUNT')])
    b[6], b[12 + si.index('SI_THEME')] = full, theme
    s = 0x5a
    for x in b[:12 + b[5]]: s = (s * 31 + x) & 0xffffffff
    b[12 + b[5]:16 + b[5]] = struct.pack('>I', s)
    f = os.path.join(W, 'cfg-%d-%d.bin' % (full, theme))
    open(f, 'wb').write(b)
    return f
