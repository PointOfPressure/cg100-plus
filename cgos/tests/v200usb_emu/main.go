package main

// V200KINFIX: the emulator driver of tests/v200usbtest.py: Casio's OS from a PRIVATE flash dump (never in this repo),
// CG100+ started by the Casio Unlocked loader, and a USB cable: the port bit the OS and CG100+ read. The emulator has no
// computer that reads or writes files, so what one does in a session is done through the OS while its pop-up waits. Steps, in order:
//   boot  load=STATE  save=STATE  wait=MS  KEY  hold=KEY:MS  down=KEY  up=KEY
//   put=FILE:NAME  del=NAME    a file written / deleted, also while the OS's own screen is over an add-in
//   flip=FILE:OFF              one bit of the storage changed in place, where FILE's 4 KiB at OFF are
//   launch=NAME                from Casio's HOME, the loader's list
//   cable=0|1
//   bp=ADDR                    counted; printed at the end as "hits ADDR N"
//   os=PNG  own=PNG:ADDR       the OS's screen buffer; the add-in's (ADDR: its gint_vram)
//   panel=PNG                  what the display shows, all 396 x 224 of it
//   seqname=P  seq=MS:N        the panel every MS for N times, as P-<number>.png when it changed
//   usb=US:N  usb=off  usblog  a cable with a computer that asks who this is, as Linux does (every N-th question sent again US microseconds
//                              later; 0: never); what it saw. It does not read the drive
//   pc=MODE  pcshot=PNG  pclog  pctimes   with usb=: a computer that uses the drive, the picture it has, what it says (usbdata.go.txt)
//   oswrites=TEXT  now=TEXT    writes to the USB module by the OS's code since the last time; the time
//   mark=TEXT                  printed in its place among "usb attached at MS" and "usb detached at MS" (a pull-up on the bus)
//   event=HEX                  a key event posted to Casio's own HOME (756A: the cable went in), OS 02.20
//   poke=ADDR:HEX  peek=ADDR:N bytes of the calculator's memory, the OS's code too (a function that would wait for a computer)
import (
	"bytes"
	"cg50emu"
	"fmt"
	"image"
	"image/png"
	"os"
	"strconv"
	"strings"
	"time"
)

var seqName, seqN = "seq", 0

func run(e *cg50emu.Emulator, d time.Duration) { e.Step(int(float64(e.InstrPerSecond()) * d.Seconds())) }

func settle(e *cg50emu.Emulator, max, quiet time.Duration) {
	gen, still := e.FrameGen(), time.Duration(0)
	for t := time.Duration(0); t < max && e.Fault() == ""; t += 100 * time.Millisecond {
		run(e, 100*time.Millisecond)
		if g := e.FrameGen(); g != gen {
			gen, still = g, 0
		} else if still += 100 * time.Millisecond; still >= quiet && e.Asleep() {
			return
		}
	}
}

func key(e *cg50emu.Emulator, name string, d time.Duration) {
	r, c, ok := cg50emu.CG100Key(name)
	if !ok {
		panic("key " + name)
	}
	e.KeyDown(r, c)
	run(e, d)
	e.KeyUp(r, c)
	run(e, 300*time.Millisecond)
	settle(e, 2*time.Second, 200*time.Millisecond)
}

func picture(e *cg50emu.Emulator, path string, at uint32, w, h int) {
	buf := make([]byte, w*h*2)
	e.ReadMemory(at, buf, false)
	im := image.NewRGBA(image.Rect(0, 0, w, h))
	for i := 0; i < w*h; i++ {
		p := uint32(buf[2*i])<<8 | uint32(buf[2*i+1])
		r, g, b := p>>11, p>>5&63, p&31
		im.Pix[4*i], im.Pix[4*i+1], im.Pix[4*i+2], im.Pix[4*i+3] = uint8(r<<3|r>>2), uint8(g<<2|g>>4), uint8(b<<3|b>>2), 255
	}
	f, _ := os.Create(path)
	png.Encode(f, im)
	f.Close()
}

func panel(e *cg50emu.Emulator, path string) {
	im := image.NewRGBA(image.Rect(0, 0, 396, 224))
	e.FramebufferRGBA(im.Pix)
	f, _ := os.Create(path)
	png.Encode(f, im)
	f.Close()
}

// what a computer sees of the USB module: "attached" while its clock runs and its pull-up is on (SYSCFG: SCKE, DPRPU, USBE), "answers"
// while its interrupt is on as well (INTC IPRF 15-12 is read when it changes). modlog=1 prints every change with the time in ms
var modlog bool
var attached, everAttached bool
var osWrites int
var osWriteAt uint32

func watchModule(e *cg50emu.Emulator) {
	syscfg, clk, mstp, up := uint32(0), uint32(0x100), uint32(1<<20), uint32(0)
	cg50emu.UsbWrite = func(va, v uint32) {
		if pc := e.PCLocked(); pc >= 0x80000000 {
			if osWrites++; osWrites == 1 {
				osWriteAt = pc
			}
		}
		switch va {
		case 0xA4D80000:
			syscfg = v
		case 0xA4150014:
			clk = v
		case 0xA4150038:
			mstp = v
		case 0xA40501D4:
			up = v
		default:
			if modlog {
				fmt.Printf("%9.1f w %02x %04x pc %08x\n", float64(e.CyclesLocked())/float64(ips)*1000, va&0xfff, v, e.PCLocked())
			}
			return
		}
		on := clk&0x100 == 0 && mstp&(1<<20) == 0 && up != 0
		now := on && syscfg&0x411 == 0x411
		if modlog {
			fmt.Printf("%9.1f ms module %-5v syscfg %04x pull-up %v pc %08x\n", float64(e.CyclesLocked())/float64(ips)*1000, on, syscfg, now, e.PCLocked())
		}
		if now != attached {
			attached = now
			everAttached = everAttached || now
			fmt.Printf("usb %s at %.0f\n", map[bool]string{true: "attached", false: "detached"}[now], float64(e.CyclesLocked())/float64(ips)*1000)
		}
	}
}

const ips = 45_000_000

func must(b []byte, err error) []byte {
	if err != nil {
		panic(err)
	}
	return b
}

func main() {
	e := cg50emu.NewEmulator(must(os.ReadFile(os.Args[1])))
	e.SetInstrPerSecond(ips)
	counts, order := map[uint32]*int{}, []uint32{}
	watchModule(e)
	hex := func(s string) uint32 {
		a, err := strconv.ParseUint(s, 16, 32)
		if err != nil {
			panic(err)
		}
		return uint32(a)
	}
	for _, s := range os.Args[2:] {
		k, v, arg := strings.Cut(s, "=")
		a, b, _ := strings.Cut(v, ":")
		n, _ := strconv.Atoi(b)
		switch {
		case k == "boot":
			e.SetWarmBoot()
			settle(e, 30*time.Second, 1500*time.Millisecond)
		case k == "load":
			if err := e.Resume(must(os.ReadFile(v))); err != nil {
				panic(err)
			}
		case k == "save":
			st, _ := e.Snapshot()
			os.WriteFile(v, st, 0o600)
		case k == "wait":
			ms, _ := strconv.Atoi(v)
			run(e, time.Duration(ms)*time.Millisecond)
		case k == "hold":
			key(e, a, time.Duration(n)*time.Millisecond)
		case k == "put":
			if err := e.InstallFile(b, must(os.ReadFile(a))); err != nil {
				fmt.Println("put", b, err)
			}
		case k == "del":
			if err := e.DeleteFile(v); err != nil {
				fmt.Println("del", v, err)
			}
		case k == "flip":
			at := bytes.Index(e.FlashImage(), must(os.ReadFile(a))[n:n+4096])
			if at < 0 {
				fmt.Println("flip: not found")
			} else {
				e.FlashFlip(uint32(at) + 0x100)
			}
		case k == "launch":
			i, err := e.LoaderIndex(v)
			if err != nil || i < 0 {
				fmt.Println("launch", v, "not in the loader's list", err)
				break
			}
			for _, x := range cg50emu.LoaderKeys(i) {
				key(e, x, 100*time.Millisecond)
			}
			settle(e, 8*time.Second, 1500*time.Millisecond)
		case k == "cable":
			cg50emu.Cable = 0
			if v == "1" {
				cg50emu.Cable = 2
			}
		case k == "bp":
			c := new(int)
			counts[hex(v)] = c
			order = append(order, hex(v))
			id := e.AddBreakpoint(hex(v))
			e.SetBreakpointCondition(id, func(*cg50emu.Regs) bool { *c++; return false })
		case k == "os":
			picture(e, v, 0xAC000000, 384, 216)
		case k == "own":
			at, err := e.Peek32(hex(b), false)
			if err != nil {
				fmt.Println("own", err) // no add-in there
				break
			}
			picture(e, a, at, 396, 224)
		case k == "panel":
			panel(e, v)
		case k == "seqname":
			seqName, seqN = v, 0
		case k == "seq":
			ms, _ := strconv.Atoi(a)
			last := uint64(0)
			for i := 0; i < n && e.Fault() == ""; i++ {
				run(e, time.Duration(ms)*time.Millisecond)
				if g := e.FrameGen(); g != last {
					last = g
					panel(e, fmt.Sprintf("%s-%03d.png", seqName, seqN))
					seqN++
				}
			}
		case k == "down" || k == "up":
			r, c, ok := cg50emu.CG100Key(v)
			if !ok {
				panic("key " + v)
			}
			if k == "down" {
				e.KeyDown(r, c)
			} else {
				e.KeyUp(r, c)
			}
		case k == "usb": // usb=0:1  usb=30:5  usb=off
			if v == "off" {
				e.SetUSBHost(false, 0, 1)
			} else {
				us, _ := strconv.ParseFloat(a, 64)
				e.SetUSBHost(true, us, n)
			}
		case k == "usblog":
			for _, l := range e.USBLog() {
				fmt.Println("USB", l)
			}
		case k == "pc": // pc=MODE: what the computer does with the drive (usbdata.go.txt): drive screen mean requests off on slow reset
			e.USBMode(v)
		case k == "pcshot": // the last picture it got
			if p := e.USBData().Pic; len(p) == 384*216*2 {
				im := image.NewRGBA(image.Rect(0, 0, 384, 216))
				for i := 0; i < 384*216; i++ {
					c := uint32(p[2*i])<<8 | uint32(p[2*i+1])
					r, g, b := c>>11, c>>5&63, c&31
					im.Pix[4*i], im.Pix[4*i+1], im.Pix[4*i+2], im.Pix[4*i+3] = uint8(r<<3|r>>2), uint8(g<<2|g>>4), uint8(b<<3|b>>2), 255
				}
				f, _ := os.Create(v)
				png.Encode(f, im)
				f.Close()
			}
		case k == "pclog":
			d := e.USBData()
			for _, l := range d.Log {
				fmt.Println("PC", l)
			}
			fmt.Printf("pc cmds %d pics %d checks %d errors %d lost %d moved %d\n", d.Cmds, d.Pics, d.Checks, d.Errors, d.Lost, d.Moved)
		case k == "pctimes":
			for _, t := range e.USBData().Times {
				fmt.Printf("pic %.1f\n", t)
			}
		case k == "oswrites": // of the USB module, by code that is not an add-in's, since the last time asked
			fmt.Printf("oswrites %s %d first %08x\n", v, osWrites, osWriteAt)
			osWrites, osWriteAt = 0, 0
		case k == "untilcmd": // the computer has given N commands (5 s at most)
			for i, c := 0, 0; i < 5*ips/500; i++ {
				if c, _ = strconv.Atoi(v); e.USBData().Cmds >= c {
					break
				}
				e.Step(500)
			}
		case k == "trace": // N steps, each program counter into a file
			f, _ := os.Create(a)
			for i := 0; i < n; i++ {
				e.Step(1)
				fmt.Fprintf(f, "%08x\n", e.PCLocked())
			}
			f.Close()
		case k == "chg": // chg=TEXT:MS  when the panel changed first and last in this time, to 0.1 ms
			t0, g, first, last, times := e.CyclesLocked(), e.FrameGen(), 0.0, 0.0, 0
			for e.CyclesLocked()-t0 < uint64(n)*ips/1000 {
				e.Step(ips / 10000)
				if x := e.FrameGen(); x != g {
					g, last = x, float64(e.CyclesLocked()-t0)/ips*1000
					times++
					if first == 0 {
						first = last
					}
				}
			}
			fmt.Printf("chg %s first %.1f last %.1f n %d\n", a, first, last, times)
		case k == "now":
			fmt.Printf("now %s %.1f\n", v, float64(e.CyclesLocked())/float64(ips)*1000)
		case k == "mark":
			fmt.Println("mark", v)
		case k == "modlog":
			modlog = v == "1"
		case k == "event":
			if err := e.OSCall(0x8022D5E6, hex(v), 0); err != nil {
				fmt.Println("event", err)
			}
		case k == "poke":
			var p []byte
			fmt.Sscanf(b, "%x", &p)
			if _, err := e.WriteMemory(hex(a), p, false); err != nil {
				fmt.Println("poke", err)
			}
		case k == "peek":
			p := make([]byte, n)
			e.ReadMemory(hex(a), p, false)
			fmt.Printf("peek %s %x\n", a, p)
		case !arg:
			key(e, s, 100*time.Millisecond)
		default:
			panic(s)
		}
		if f := e.Fault(); f != "" {
			fmt.Println("FAULT", f)
			break
		}
	}
	for _, a := range order {
		fmt.Printf("hits %08x %d\n", a, *counts[a])
	}
}
