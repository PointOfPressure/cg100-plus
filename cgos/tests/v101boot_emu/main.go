package main

// V101FIX: the emulator driver for tests/v101boottest.py (from v1osapp's). It runs Casio's boot code and OS from a PRIVATE
// flash dump (never in this repo; the test builds this into ~/dev/cg100/v1osapp and points it at the dump),
// so the real OS's HOME, the Casio Unlocked loader and CG100+ run as on the calculator. Steps, in order:
//   boot                       a cold start of the OS from the flash (Casio's start-up, the start hook)
//   load=STATE / save=STATE    a save-state
//   put=FILE:NAME              FILE into the storage as NAME (the OS idle at HOME)
//   launch=NAME                from Casio's HOME: TOOLS, the arrows to NAME in the loader's grid, EXE
//   KEY / press=KEY            a key tap, then on until the screen is still / no settling
//   wait=MS  settle  shot=PNG  panel=PNG  peek=ADDR:N  poke=ADDR:HEX  home  bp=ADDR  bpr=ADDR:REG
//   long=SEC                   SEC seconds of calculator time, in 1 s slices (a long off)
//   seqname=P  seq=MS:N        a shot every MS for N slices, written as P-<ms>.png when the frame changed
//   down=KEY / up=KEY          a key held / let go with nothing run (hold=KEY:MS does both)
//   watch=ADDR:LEN             CPU writes to ADDR..+LEN logged with the writer and a call stack (debugging)
//   saveflash=FILE             the flash with what put wrote (for a cold boot from it)
import (
	"cg50emu"
	"fmt"
	"image"
	"image/png"
	"os"
	"strconv"
	"strings"
	"time"
)

const ips = 45_000_000

var seqName = "seq"

var watchLog = 0

func run(e *cg50emu.Emulator, d time.Duration) {
	const slice = 10 * time.Millisecond
	for ; d > 0; d -= slice {
		e.Step(int(float64(e.InstrPerSecond()) * min(d, slice).Seconds()))
		for {
			s, ok := e.Stopped()
			if !ok || s.Reason != cg50emu.StopWatchpoint {
				break
			}
			if watchLog < 200 {
				watchLog++
				fmt.Printf("watch %s pr=%08x cyc=%d\n", s, e.Registers().PR, e.Cycles())
				if watchLog <= 4 {
					for _, f := range e.CallStack(40) {
						fmt.Printf("    %08x\n", f.PC)
					}
				}
			}
			e.Continue()
			e.Step(1000)
		}
		if e.Fault() != "" {
			return
		}
	}
}

func settle(e *cg50emu.Emulator, max, quiet time.Duration) bool {
	slice := min(100*time.Millisecond, quiet)
	gen, still := e.FrameGen(), time.Duration(0)
	for t := time.Duration(0); t < max; t += slice {
		run(e, slice)
		if e.Fault() != "" {
			return false
		}
		if g := e.FrameGen(); g != gen {
			gen, still = g, 0
		} else if still += slice; still >= quiet && e.Asleep() {
			return true
		}
	}
	return false
}

func tap(e *cg50emu.Emulator, name string) {
	r, c, ok := cg50emu.CG100Key(name)
	if !ok {
		panic("key " + name)
	}
	e.InjectKey(r, c)
	run(e, 300*time.Millisecond)
	settle(e, 2*time.Second, 200*time.Millisecond)
}

func shot(e *cg50emu.Emulator, path string, full bool) {
	var img *image.RGBA
	if full {
		buf := make([]byte, cg50emu.PanelWidth*cg50emu.PanelHeight*4)
		e.FramebufferRGBA(buf)
		img = image.NewRGBA(image.Rect(0, 0, cg50emu.PanelWidth, cg50emu.PanelHeight))
		copy(img.Pix, buf)
	} else {
		buf := make([]byte, cg50emu.FbWidth*cg50emu.FbHeight*2)
		e.FramebufferRGB565(buf)
		img = image.NewRGBA(image.Rect(0, 0, cg50emu.FbWidth, cg50emu.FbHeight))
		for i := 0; i < cg50emu.FbWidth*cg50emu.FbHeight; i++ {
			p := uint16(buf[2*i])<<8 | uint16(buf[2*i+1])
			img.Pix[4*i+0] = uint8(p>>11) << 3
			img.Pix[4*i+1] = uint8(p>>5&63) << 2
			img.Pix[4*i+2] = uint8(p&31) << 3
			img.Pix[4*i+3] = 255
		}
	}
	f, _ := os.Create(path)
	png.Encode(f, img)
	f.Close()
	fmt.Println("shot", path)
}

func main() {
	flash, err := os.ReadFile(os.Args[1])
	if err != nil {
		panic(err)
	}
	var e *cg50emu.Emulator
	counts := map[uint32]*int{}
	order := []uint32{}
	pend := []func(*cg50emu.Emulator){}
	for _, s := range os.Args[2:] {
		k, v, _ := strings.Cut(s, "=")
		switch k {
		case "boot":
			e = cg50emu.NewEmulator(flash)
			e.SetInstrPerSecond(ips)
			e.SetWarmBoot()
			for _, a := range order {
				addBP(e, a, counts[a])
			}
			for _, f := range pend {
				f(e)
			}
			ok := settle(e, 30*time.Second, 1500*time.Millisecond)
			fmt.Println("boot settled", ok, "home", e.AtMainMenu())
		case "bootseq":
			// a cold start, a panel every N ms for M frames
			ns, ms, _ := strings.Cut(v, ":")
			n, _ := strconv.Atoi(ns)
			m, _ := strconv.Atoi(ms)
			e = cg50emu.NewEmulator(flash)
			e.SetInstrPerSecond(ips)
			e.SetWarmBoot()
			for _, a := range order {
				addBP(e, a, counts[a])
			}
			for _, f := range pend {
				f(e)
			}
			last := uint64(0)
			for i := 0; i < m; i++ {
				run(e, time.Duration(n)*time.Millisecond)
				if g := e.FrameGen(); g != last {
					last = g
					shot(e, fmt.Sprintf("seq-%05d.png", (i+1)*n), true)
				}
			}
		case "load":
			b, _ := os.ReadFile(v)
			e = cg50emu.NewEmulator(flash)
			if err := e.Resume(b); err != nil {
				panic(err)
			}
			e.SetInstrPerSecond(ips)
			for _, a := range order {
				addBP(e, a, counts[a])
			}
			for _, f := range pend {
				f(e)
			}
		case "saveflash":
			os.WriteFile(v, e.FlashImage(), 0o600)
			fmt.Println("flash saved", v)
		case "save":
			b, _ := e.Snapshot()
			os.WriteFile(v, b, 0o600)
		case "bp":
			a, _ := strconv.ParseUint(v, 16, 32)
			n := new(int)
			counts[uint32(a)] = n
			order = append(order, uint32(a))
			if e != nil {
				addBP(e, uint32(a), n)
			}
		case "bpr":
			as, rs, _ := strings.Cut(v, ":")
			a, _ := strconv.ParseUint(as, 16, 32)
			ri, _ := strconv.Atoi(rs)
			f := func(e *cg50emu.Emulator) {
				id := e.AddBreakpoint(uint32(a))
				e.SetBreakpointCondition(id, func(r *cg50emu.Regs) bool {
					fmt.Printf("bpr %s r%d=%08x pr=%08x\n", as, ri, r.R[ri], r.PR)
					return false
				})
			}
			pend = append(pend, f)
			if e != nil {
				f(e)
			}
		case "wait":
			ms, _ := strconv.Atoi(v)
			run(e, time.Duration(ms)*time.Millisecond)
		case "long":
			// SEC seconds of calculator time in 1 s slices (an off long enough for the OS's deep branch)
			sec, _ := strconv.Atoi(v)
			for i := 0; i < sec && e.Fault() == ""; i++ {
				e.Step(int(e.InstrPerSecond()))
			}
			fmt.Println("long", sec, "asleep", e.Asleep())
		case "settle":
			fmt.Println("settled", settle(e, 10*time.Second, 1000*time.Millisecond))
		case "shot":
			shot(e, v, false)
		case "panel":
			shot(e, v, true)
		case "put":
			src, name, _ := strings.Cut(v, ":")
			b, err := os.ReadFile(src)
			if err != nil {
				panic(err)
			}
			// (the OS's own write can fail while it is still busy with its flash, right after System saved a setting: 3,590,024
			// bytes of anything did, 4 KB more did not. Half a file would be started as if it were whole: again, a little later)
			err = e.InstallFile(name, b)
			for i := 0; i < 4 && err != nil; i++ {
				fmt.Println("put again", name, err)
				run(e, 2*time.Second)
				err = e.InstallFile(name, b)
			}
			if err != nil {
				fmt.Println("put", name, err)
			} else {
				fmt.Println("put", name, len(b))
			}
		case "ls":
			l, err := e.ListStorage(v)
			fmt.Println("ls", v, err)
			for _, f := range l {
				fmt.Printf("  %s %d %d\n", f.Name, f.Type, f.Size)
			}
		case "get":
			// NAME:FILE: a file of the storage
			name, dst, _ := strings.Cut(v, ":")
			b, err := e.ReadStorage(name)
			if err == nil {
				err = os.WriteFile(dst, b, 0o600)
			}
			fmt.Println("get", name, len(b), err)
		case "all":
			// DIR: every file of the storage, folders as folders
			var walk func(in, to string)
			walk = func(in, to string) {
				os.MkdirAll(to, 0o700)
				l, err := e.ListStorage(in + "*")
				if err != nil {
					fmt.Println("all", in, err)
				}
				for _, f := range l {
					if f.Name == "." || f.Name == ".." {
						continue
					}
					if f.Type == 0 {
						walk(in+f.Name+"\\", to+"/"+f.Name)
						continue
					}
					b, err := e.ReadStorage(in + f.Name)
					if err != nil {
						fmt.Println("all", in+f.Name, err)
					}
					os.WriteFile(to+"/"+f.Name, b, 0o600)
				}
			}
			walk("", v)
			fmt.Println("all", v)
		case "until":
			// ADDR:HEX:SEC: until the word there is that and stays so for a second, SEC at most
			p := strings.Split(v, ":")
			a, _ := strconv.ParseUint(p[0], 16, 32)
			sec, _ := strconv.Atoi(p[2])
			buf := make([]byte, 4)
			n, t := 0, 0
			for ; n < 10 && t < 10*sec && e.Fault() == ""; t++ {
				run(e, 100*time.Millisecond)
				e.ReadMemory(uint32(a), buf, false)
				if fmt.Sprintf("%x", buf) == p[1] {
					n++
				} else {
					n = 0
				}
			}
			fmt.Printf("until %s %v %d ms\n", p[0], n == 10, t*100)
		case "peek":
			as, ns, _ := strings.Cut(v, ":")
			a, _ := strconv.ParseUint(as, 16, 32)
			n, _ := strconv.Atoi(ns)
			buf := make([]byte, n)
			_, err := e.ReadMemory(uint32(a), buf, false)
			fmt.Printf("peek %s % x %v\n", as, buf, err)
		case "poke":
			as, hs, _ := strings.Cut(v, ":")
			a, _ := strconv.ParseUint(as, 16, 32)
			buf := []byte{}
			for i := 0; i+1 < len(hs); i += 2 {
				b, _ := strconv.ParseUint(hs[i:i+2], 16, 8)
				buf = append(buf, byte(b))
			}
			_, err := e.WriteMemory(uint32(a), buf, false)
			fmt.Println("poke", as, len(buf), err)
		case "seq":
			// a panel every N ms for M slices, written when the frame changes
			ns, ms, _ := strings.Cut(v, ":")
			n, _ := strconv.Atoi(ns)
			m, _ := strconv.Atoi(ms)
			last := e.FrameGen()
			for i := 0; i < m; i++ {
				run(e, time.Duration(n)*time.Millisecond)
				if g := e.FrameGen(); g != last {
					last = g
					shot(e, fmt.Sprintf("%s-%05d.png", seqName, (i+1)*n), false)
				}
			}
		case "seqname":
			seqName = v
		case "press":
			// a key tap with no settling (for seq)
			r, c, _ := cg50emu.CG100Key(v)
			e.InjectKey(r, c)
		case "launch":
			i, err := e.LoaderIndex(v)
			if err != nil || i < 0 {
				fmt.Println("launch", v, "not in the loader's list", err)
				break
			}
			for _, k := range cg50emu.LoaderKeys(i) {
				tap(e, k)
			}
			fmt.Println("launch", v, "settled", settle(e, 8*time.Second, 1500*time.Millisecond))
		case "home":
			fmt.Println("at HOME", e.AtMainMenu(), "pc", strconv.FormatUint(uint64(e.PC()), 16))
		case "watch":
			// writes to ADDR..ADDR+LEN logged with the writer (debugging)
			as, ns, _ := strings.Cut(v, ":")
			a, _ := strconv.ParseUint(as, 16, 32)
			n, _ := strconv.Atoi(ns)
			e.AddWatchpoint(cg50emu.Watchpoint{Addr: uint32(a), Len: uint32(n), Kind: cg50emu.WatchWrite, Enabled: true})
		case "down", "up":
			// a key held down / let go, nothing run (for wait/shot between)
			r, c, _ := cg50emu.CG100Key(v)
			fmt.Println(k, v, "cyc", e.Cycles())
			if k == "down" {
				e.KeyDown(r, c)
			} else {
				e.KeyUp(r, c)
			}
		case "hold":
			key, msS, _ := strings.Cut(v, ":")
			ms, _ := strconv.Atoi(msS)
			r, c, _ := cg50emu.CG100Key(key)
			e.KeyDown(r, c)
			run(e, time.Duration(ms)*time.Millisecond)
			e.KeyUp(r, c)
			run(e, 300*time.Millisecond)
		default:
			tap(e, s)
		}
		if e == nil {
			continue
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

func addBP(e *cg50emu.Emulator, a uint32, n *int) {
	id := e.AddBreakpoint(a)
	e.SetBreakpointCondition(id, func(r *cg50emu.Regs) bool { *n++; return false })
}
