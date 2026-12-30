package cg50emu

// The menu under the Casio Unlocked loader, in a CG100 emulator. run.sh lays
// this file over the emulator's folder (go test -overlay); nothing is written there.
// Unlike the emulator's own MPM tests, TOOLS goes through the real hook code of the
// Casio Unlocked OS 02.00 image.

import (
	"bytes"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

const cuLog = uint32(0x8C600000)

func cuImage(t *testing.T) []byte {
	img := hybridImage(t)
	osimg, err := os.ReadFile(os.Getenv("CU_OS"))
	if err != nil {
		t.Skip(err)
	}
	if string(osimg[0x20020:0x2002a]) != "02.00.0000" {
		t.Fatalf("CU_OS is not OS 02.00.0000")
	}
	copy(img[0x33F690:0x33F69C], osimg[0x33F690:0x33F69C])
	copy(img[0xB00000:0xB02000], osimg[0xB00000:0xB02000])
	// the emulator's boot area has no product ID, and gint takes a blank one for Casio's PC emulator
	copy(img[0x1FFD0:0x1FFD8], "CG100EMU")
	if !bytes.Equal(img[0x33F690:0x33F69C], []byte{0xd2, 1, 0x42, 0x2b, 0, 9, 0, 9, 0xa0, 0xb0, 0, 0}) {
		t.Fatalf("no Casio Unlocked hook: % x", img[0x33F690:0x33F69C])
	}
	return img
}

// TestCUBase boots to HOME once and saves the machine, so the other tests start there.
func TestCUBase(t *testing.T) {
	snap := os.Getenv("CU_SNAP")
	e := NewEmulator(cuImage(t))
	c := e.cpu
	c.pc = 0x80000000
	e.mem.Write(0xFD801A2C, 4, 0xCA02)
	e.mem.Write(0xFD801A30, 4, 1)
	e.mem.Write(cg100BackupBootFlags, 4, cg100BootFlagPowerOn)
	e.mem.Write(0xA4050162, 1, 0x02)
	c.hleHooks = map[uint32]func() bool{
		0x80005194: func() bool {
			if c.r[9] == 0 {
				c.r[9] = 0xA0020080
			}
			return false
		},
		0xA0020134: func() bool { c.r[0] = 1; c.pc = c.pr; return true },
	}
	for i := 0; i < 340; i++ {
		e.Step(500_000)
		if f := e.Fault(); f != "" {
			t.Fatalf("boot: %s", f)
		}
	}
	w := &agentAWiz{t: t, e: e, c: c}
	press := func(k [2]uint32) { e.InjectKey(k[0], k[1]); w.settle(40_000_000, 400_000_000) }
	for _, k := range [][2]uint32{{2, 1}, {6, 2}, {1, 8}} {
		press(k)
	}
	e.InjectKey(1, 11)
	w.settle(60_000_000, 2_000_000_000)
	for _, k := range [][2]uint32{{2, 1}, {2, 1}, {3, 9}, {2, 1}, {3, 9}, {2, 1}, {2, 1}, {2, 1}, {3, 9}, {2, 1}} {
		press(k)
	}
	w.settle(60_000_000, 600_000_000)
	if !e.atMainMenuCG100() {
		t.Fatalf("not at HOME")
	}
	b, err := e.Snapshot()
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(snap, b, 0o644); err != nil {
		t.Fatal(err)
	}
}

func cuHome(t *testing.T, mpm string, addins ...string) (*Emulator, *agentAWiz) {
	b, err := os.ReadFile(os.Getenv("CU_SNAP"))
	if err != nil {
		t.Fatal(err)
	}
	e := NewEmulator(cuImage(t))
	if err := e.Resume(b); err != nil {
		t.Fatal(err)
	}
	if v := e.mem.R32(0x8001FFD0); v != 0x43473130 {
		t.Fatalf("product ID reads %08x", v)
	}
	w := &agentAWiz{t: t, e: e, c: e.cpu}
	w.settle(20_000_000, 200_000_000)
	for i, p := range append([]string{mpm}, addins...) {
		d, err := os.ReadFile(p)
		if err != nil {
			t.Fatal(err)
		}
		name := filepath.Base(p)
		if i == 0 {
			name = "mpm.bin"
		}
		if err := cuInstall(t, e, name, d); err != nil {
			t.Fatalf("%s: %v", name, err)
		}
	}
	return e, w
}

// cuSym: a variable of the built loader, from run.sh's nm list
func cuSym(t *testing.T, bin, name string) uint32 {
	b, err := os.ReadFile(filepath.Join(os.Getenv("CU_OUT"), bin+".sym"))
	if err != nil {
		t.Fatal(err)
	}
	for _, l := range strings.Split(string(b), "\n") {
		var a uint32
		var k, n string
		if fmt.Sscanf(l, "%x %s %s", &a, &k, &n); n == "_"+name {
			return a
		}
	}
	t.Fatalf("no %s in %s.sym", name, bin)
	return 0
}

// What follows the menu up to the note for SYSTEM.g3a must be free. cuFill marks that memory
// when mpm.bin starts; cuTouched then tells whether anything else writes there.
const cuFreeLo, cuFreeHi = uint32(0x8C7F6800), uint32(0x8C7FFE00)

func cuFill(e *Emulator) {
	for a := cuFreeLo; a < cuFreeHi; a += 4 {
		e.mem.W32(a, 0xA5A5A5A5)
	}
}

func cuTouched(t *testing.T, e *Emulator) {
	for a := cuFreeLo; a < cuFreeHi; a += 4 {
		if v := e.mem.R32(a); v != 0xA5A5A5A5 {
			t.Fatalf("something wrote %08x to %08x, memory the menu wants", v, a)
		}
	}
	t.Logf("%08x-%08x untouched", cuFreeLo, cuFreeHi)
}

func cuRuns(e *Emulator) []uint32 {
	n := e.mem.R32(cuLog)
	if n > 16 {
		return []uint32{0xBAD, n}
	}
	ids := []uint32{}
	for i := uint32(1); i <= n; i++ {
		ids = append(ids, e.mem.R32(cuLog+4*i))
	}
	return ids
}

func cuSame(a []uint32, b ...uint32) bool {
	if len(a) != len(b) {
		return false
	}
	for i := range a {
		if a[i] != b[i] {
			return false
		}
	}
	return true
}

// next: the key that moves from the first add-in to the second
func cuLaunch(t *testing.T, bin, mpm string, next [2]uint32) {
	tag := bin
	t.Parallel()
	out := os.Getenv("CU_OUT")
	e, w := cuHome(t, mpm, filepath.Join(out, "MARKA.g3a"), filepath.Join(out, "MARKB.g3a"))
	e.mem.W32(cuLog, 0)
	entry := false
	e.cpu.hleHooks = map[uint32]func() bool{0x8C7F0000 + 0x3c: func() bool { entry = true; cuFill(e); return false }}
	// matrix positions: TOOLS 1,7  EXE 2,1  DOWN 3,7  UP 3,9  RIGHT 2,8 (2,7 opens the USB dialog)
	press := func(r, c uint32, what string) {
		e.InjectKey(r, c)
		w.settle(60_000_000, 900_000_000)
		savePNG(e, filepath.Join(out, tag+"-"+what+".png"))
		if f := e.Fault(); f != "" {
			t.Fatalf("%s: %s", what, f)
		}
	}
	press(1, 7, "1-tools")
	if !entry {
		t.Fatalf("the hook did not start mpm.bin")
	}
	if n := e.mem.R32(cuSym(t, bin, "addin_count")); n != 2 {
		t.Fatalf("the loader lists %d add-ins, want 2", n)
	}
	press(2, 1, "2-exe-first")
	if r := cuRuns(e); !cuSame(r, 1, 2, 1) {
		t.Fatalf("EXE on add-in 0 ran %v, want [1 2 1] (exit code 0x41 starts add-in 1, then back)", r)
	}
	press(next[0], next[1], "3-next")
	press(2, 1, "4-exe-second")
	if r := cuRuns(e); !cuSame(r, 1, 2, 1, 2) {
		t.Fatalf("EXE on add-in 1: log %v, want [1 2 1 2]", r)
	}
	press(1, 7, "5-leave")
	for i := 0; i < 10 && !e.atMainMenuCG100(); i++ {
		w.settle(60_000_000, 600_000_000)
	}
	if !e.atMainMenuCG100() {
		t.Fatalf("TOOLS in the menu did not go back to HOME")
	}
	cuTouched(t, e)
	t.Logf("%s: runs %v, back at HOME, no fault", tag, cuRuns(e))
}

func TestCURunLoader(t *testing.T) { cuLaunch(t, "loader", os.Getenv("CU_MPM"), [2]uint32{2, 8}) }
func TestCURunMenu(t *testing.T)   { cuLaunch(t, "mpm", os.Getenv("CU_MENU"), [2]uint32{2, 8}) }

// A real gint add-in (CU_ADDIN) started from the menu: it must draw its own screen without a fault.
func TestCURealAddin(t *testing.T) {
	p := os.Getenv("CU_ADDIN")
	if p == "" {
		t.Skip("CU_ADDIN not set")
	}
	out := os.Getenv("CU_OUT")
	bin := os.Getenv("CU_MENU")
	if os.Getenv("CU_PLAIN") != "" { // the unchanged loader, for comparison
		bin, out = os.Getenv("CU_MPM"), filepath.Join(out, "plain")
		os.MkdirAll(out, 0o755)
	}
	e, w := cuHome(t, bin, p)
	ran, sysErr, errAt, errPC := false, false, uint32(0), uint32(0)
	osVBR := e.cpu.vbr
	bad := func() bool {
		if code := e.mem.R32(0xFF000024); ran && code != 0x160 {
			t.Logf("OS exception %03x, address %08x, pc %08x pr %08x sp %08x", code, e.mem.R32(0xFF00000C), e.cpu.spc, e.cpu.pr, e.cpu.r[15])
			sysErr, errAt, errPC = true, e.mem.R32(0xFF00000C), e.cpu.spc
		}
		return false
	}
	e.cpu.hleHooks = map[uint32]func() bool{0x00300000: func() bool {
		ran = true
		// the code in RAM must be the file's: the emulator's storage can't be trusted with big files
		d, _ := os.ReadFile(p)
		d = d[0x7000:]
		at, diff := (uint32(0x8C7F0000)-uint32(len(d)))&0xFFFF0000, 0
		for i := range d {
			if byte(e.mem.R8(at+uint32(i))) != d[i] {
				if diff++; diff < 6 {
					t.Logf("code differs at %#x", i)
				}
			}
		}
		t.Logf("%d of %d bytes differ from the file", diff, len(d))
		return false
	},
		osVBR + 0x100: bad, osVBR + 0x400: bad,
		0x8C7F003C: func() bool { cuFill(e); return false }}
	e.InjectKey(1, 7)
	w.settle(60_000_000, 900_000_000)
	before := fbHash(e)
	e.InjectKey(2, 1)
	w.settle(120_000_000, 1_500_000_000)
	savePNG(e, filepath.Join(out, "real-"+filepath.Base(p)+".png"))
	if !ran {
		t.Fatalf("the add-in's first instruction never ran")
	}
	if sysErr {
		t.Fatalf("the OS shows System ERROR: address %08x, pc %08x", errAt, errPC)
	}
	if e.Fault() != "" || fbHash(e) == before {
		t.Fatalf("no new screen (fault %q)", e.Fault())
	}
	cuTouched(t, e)
}

// matrix positions: lib/cg.h's K_xy is row 7-y, column x
var cuKey = map[string][2]uint32{"TOOLS": {1, 7}, "EXE": {2, 1}, "UP": {3, 9}, "DOWN": {3, 7}, "LEFT": {4, 8},
	"RIGHT": {2, 8}, "BACK": {5, 8}, "HOME": {5, 9}, "SETTINGS": {6, 8}, "VARS": {4, 7}, "CATALOG": {2, 7}}

type cuScreen struct {
	t   *testing.T
	e   *Emulator
	w   *agentAWiz
	tag string
	n   int
	ask int // how often the OS's GetKey was called
}

func cuStart(t *testing.T, tag string, files ...string) *cuScreen {
	t.Parallel()
	out := os.Getenv("CU_OUT")
	for i := range files {
		files[i] = filepath.Join(out, files[i])
	}
	e, w := cuHome(t, os.Getenv("CU_MENU"), files...)
	e.mem.W32(cuLog, 0)
	s := &cuScreen{t: t, e: e, w: w, tag: tag}
	e.cpu.hleHooks = map[uint32]func() bool{
		0x8C7F003C: func() bool { cuFill(e); return false },
		0x801D2BBA: func() bool { // the OS's GetKey, asked by the menu
			if e.cpu.pr>>16 == 0x8C7F {
				s.ask++
			}
			return false
		},
	}
	return s
}

// press sends keys and keeps a picture of the screen after the last one
func (s *cuScreen) press(shot string, keys ...string) {
	s.t.Helper()
	for _, k := range keys {
		p, ok := cuKey[k]
		if !ok {
			s.t.Fatalf("no key %s", k)
		}
		// an add-in may run in between (SYSTEM.g3a): go on once a key is asked for again
		ask := s.ask
		s.e.InjectKey(p[0], p[1])
		// (and the menu throws away keys that come before that)
		for i := 0; i < 12 && (i == 0 || s.ask == ask); i++ {
			s.w.settle(20_000_000, 600_000_000)
		}
		if f := s.e.Fault(); f != "" {
			s.t.Fatalf("%s %s: %s", shot, k, f)
		}
	}
	if shot != "" {
		s.n++
		savePNG(s.e, filepath.Join(os.Getenv("CU_OUT"), fmt.Sprintf("ui-%s-%d-%s.png", s.tag, s.n, shot)))
	}
}

func (s *cuScreen) runs(want ...uint32) {
	s.t.Helper()
	if r := cuRuns(s.e); !cuSame(r, want...) {
		s.t.Fatalf("ran %v, want %v", r, want)
	}
}

// saved: SYSTEM.g3a took the last order and wrote the file
func (s *cuScreen) saved() {
	s.t.Helper()
	if rc := int32(s.e.mem.R32(0x8C7FFE08)); rc != 0 {
		s.t.Fatalf("SYSTEM.g3a: rc %d, order %08x, cfg %08x %08x", rc, s.e.mem.R32(0x8C7FFE00), s.e.mem.R32(0x8C7FFE0C), s.e.mem.R32(0x8C7FFE10))
	}
}

func (s *cuScreen) leave(key string) {
	s.t.Helper()
	s.press("home", key)
	for i := 0; i < 10 && !s.e.atMainMenuCG100(); i++ {
		s.w.settle(60_000_000, 600_000_000)
	}
	if !s.e.atMainMenuCG100() {
		s.t.Fatalf("%s did not go back to HOME", key)
	}
	cuTouched(s.t, s.e)
}

// Settings, saved by SYSTEM.g3a: still there after leaving and opening the menu again.
// SYSTEM.g3a comes between the two add-ins in storage, and is not shown.
func TestCUUISettings(t *testing.T) {
	s := cuStart(t, "set", "MARKA.g3a", "SYSTEM.g3a", "MARKB.g3a")
	s.press("grid", "TOOLS")
	if n := s.e.mem.R32(cuSym(t, "mpm", "addin_count")); n != 3 {
		t.Fatalf("the loader lists %d add-ins, want 3", n)
	}
	s.press("info", "VARS")
	s.press("settings", "BACK", "SETTINGS")
	s.press("dark", "EXE")
	s.saved()
	s.press("list", "DOWN", "EXE")
	s.saved()
	s.press("shortcut", "DOWN", "EXE", "EXE")
	s.press("darklist", "BACK")
	s.leave("BACK")
	s.press("again", "TOOLS")
	s.runs()
	s.press("catalog", "CATALOG")
	s.runs(2)
	s.press("second", "DOWN", "EXE")
	s.runs(2, 2)
	s.press("darkinfo", "VARS")
	s.press("gridagain", "BACK", "SETTINGS", "DOWN", "EXE", "BACK")
	s.leave("HOME")
}

func TestCUUINoHelper(t *testing.T) {
	s := cuStart(t, "nohelp", "MARKA.g3a")
	s.press("missing", "TOOLS", "SETTINGS", "EXE")
	s.press("back", "BACK")
	s.press("about", "UP", "UP", "EXE")
	s.press("restart", "BACK", "DOWN", "EXE")
	s.press("no", "RIGHT", "EXE")
	s.press("", "BACK")
	s.leave("TOOLS")
}

// Select Connection Mode opens the OS's own dialog. Closing it needs USB hardware the emulator lacks.
func TestCUUIUsb(t *testing.T) {
	s := cuStart(t, "usb", "MARKA.g3a")
	s.press("mode", "TOOLS", "SETTINGS", "DOWN", "DOWN", "DOWN", "EXE")
}

func TestCUUINone(t *testing.T) {
	s := cuStart(t, "none")
	s.press("empty", "TOOLS")
	s.press("keys", "UP", "DOWN", "LEFT", "RIGHT", "EXE", "CATALOG")
	s.press("info", "VARS")
	s.press("", "BACK")
	s.leave("BACK")
}

// 14 add-ins: two pages. One has no name in its header; one is marked unreadable; a failed start is shown.
func TestCUUIMany(t *testing.T) {
	f := []string{}
	for i := 1; i <= 14; i++ {
		f = append(f, fmt.Sprintf("APP%02d.g3a", i))
	}
	s := cuStart(t, "many", f...)
	s.press("page1", "TOOLS")
	s.press("page2", "DOWN", "DOWN", "DOWN")
	s.press("wrap", "RIGHT", "RIGHT")
	s.press("last", "LEFT")
	s.press("run", "EXE")
	s.runs(14)
	// what the loader leaves after a failed start, and after a header it could not read
	rec := s.e.mem.R32(cuSym(t, "mpm", "addins") + 4*12)
	s.e.mem.W32(rec+4, uint32(0xFFFFFFF6))
	for i, c := range []byte("App 13\x00") {
		s.e.mem.W8(cuSym(t, "mpm", "fail_name")+uint32(i), uint32(c))
	}
	s.e.mem.W32(cuSym(t, "mpm", "fail_code"), uint32(0xFFFFFC17))
	s.e.mem.W32(cuSym(t, "mpm", "fail_set"), 1)
	box := false
	s.e.cpu.hleHooks[0x8029A33C] = func() bool { box = true; return false } // the OS's message box
	s.press("toobig", "LEFT")
	if !box || s.e.mem.R32(cuSym(t, "mpm", "fail_set")) != 0 {
		t.Fatalf("no box for the failed start")
	}
	s.press("unreadable", "EXE")
	s.leave("BACK")
}

// Receive add-in via USB, AC held: back in SETTINGS, the menu still runs add-ins.
func TestCUUIUsbCancel(t *testing.T) {
	s := cuStart(t, "cancel", "MARKA.g3a")
	s.e.cpu.hleHooks[0x8023EDAC] = func() bool { return cuRet(s.e, 5) } // USB_Open: no cable yet
	s.press("settings", "TOOLS", "SETTINGS", "DOWN", "DOWN", "DOWN", "DOWN")
	s.e.InjectKey(cuKey["EXE"][0], cuKey["EXE"][1])
	s.w.run(200_000_000)
	savePNG(s.e, filepath.Join(os.Getenv("CU_OUT"), "ui-cancel-2-waiting.png"))
	s.e.KeyDown(0, 0)
	s.w.run(200_000_000)
	s.e.KeyUp(0, 0)
	s.w.settle(60_000_000, 900_000_000)
	s.press("back", "BACK")
	s.runs()
	s.press("run", "EXE")
	s.runs(1)
	s.leave("BACK")
}

func cuRet(e *Emulator, v uint32) bool { e.cpu.r[0] = v; e.cpu.pc = e.cpu.pr; return true }

// The OS's USB calls answer as if a computer had sent Mark B: the loader must run it and come back.
func TestCUUIUsbReceive(t *testing.T) {
	s := cuStart(t, "receive", "MARKA.g3a")
	b, err := os.ReadFile(filepath.Join(os.Getenv("CU_OUT"), "MARKB.bin"))
	if err != nil {
		t.Fatal(err)
	}
	n := len(b)
	b = append([]byte{byte(n >> 24), byte(n >> 16), byte(n >> 8), byte(n)}, b...)
	e, h := s.e, s.e.cpu.hleHooks
	closed := 0
	h[0x8023EDAC] = func() bool { return cuRet(e, 0) }              // USB_Open
	h[0x8034DA66] = func() bool { return cuRet(e, 0) }              // USB_ClearRX
	h[0x8034D9D2] = func() bool { return cuRet(e, 0) }              // USB_Write
	h[0x8034DA3E] = func() bool { return cuRet(e, uint32(len(b))) } // USB_PollRX
	h[0x8034DDD2] = func() bool { closed++; return cuRet(e, 0) }    // USB_ForceClose
	h[0x8034DA12] = func() bool {                                   // USB_Read(buf, size, short *count)
		k := min(int(e.cpu.r[5]), len(b))
		for i := 0; i < k; i++ {
			e.mem.W8(e.cpu.r[4]+uint32(i), uint32(b[i]))
		}
		b = b[k:]
		e.mem.W16(e.cpu.r[6], uint32(k))
		return cuRet(e, 0)
	}
	s.press("after", "TOOLS", "SETTINGS", "DOWN", "DOWN", "DOWN", "DOWN", "EXE")
	if len(b) != 0 || closed == 0 {
		t.Fatalf("%d bytes not taken, closed %d times", len(b), closed)
	}
	s.runs(2)
	s.press("", "BACK")
	s.leave("BACK")
}

// Restart > Yes jumps to the calculator's reset address.
func TestCUUIRestart(t *testing.T) {
	s := cuStart(t, "reset", "MARKA.g3a")
	hit := false
	s.e.cpu.hleHooks[0xA0000000] = func() bool { hit = true; return false }
	s.press("ask", "TOOLS", "SETTINGS", "UP", "EXE")
	if hit {
		t.Fatalf("reset before Yes")
	}
	s.e.InjectKey(cuKey["EXE"][0], cuKey["EXE"][1])
	for i := 0; i < 400 && !hit; i++ {
		s.e.Step(1_000_000)
	}
	if !hit {
		t.Fatalf("no reset")
	}
}

// In the emulator a write now and then returns 0 although
// storage has room, so seek back and write that piece again.
func cuInstall(t *testing.T, e *Emulator, name string, d []byte) error {
	const path, size, buf = uint32(0x8C500000), uint32(0x8C500100), uint32(0x8C500200)
	e.mu.Lock()
	defer e.mu.Unlock()
	for i := 0; i < 60 && !e.cpu.sleeping; i++ {
		e.stepLocked(1_000_000)
	}
	if !e.osIdle() {
		return fmt.Errorf("OS not idle")
	}
	for i, c := range append([]byte(`\\fls0\`+name), 0) {
		e.mem.W16(path+uint32(2*i), uint32(c))
	}
	e.mem.W32(size, uint32(len(d)))
	e.callOS(0x80333EF0, 2_000_000_000, path, 1, size)
	h, err := e.callOS(0x803338D0, 2_000_000_000, path, 2)
	if err != nil || int32(h) < 0 {
		return fmt.Errorf("open %d %v", int32(h), err)
	}
	defer e.callOS(0x80333A4E, 2_000_000_000, h)
	again := 0
	for off := 0; off < len(d); {
		n := min(0x1000, len(d)-off)
		for i := 0; i < n; i++ {
			e.mem.W8(buf+uint32(i), uint32(d[off+i]))
		}
		wr, err := e.callOS(0x80333F9E, 4_000_000_000, h, buf, uint32(n))
		if err == nil && int(int32(wr)) == n {
			off += n
			continue
		}
		if again++; again > 200 {
			return fmt.Errorf("write at %#x: %d %v", off, int32(wr), err)
		}
		if r, err := e.callOS(0x80333C6C, 2_000_000_000, h, uint32(off)); err != nil || int32(r) < 0 {
			return fmt.Errorf("seek to %#x: %d %v", off, int32(r), err)
		}
	}
	t.Logf("%s: %d bytes, %d writes repeated", name, len(d), again)
	return nil
}
