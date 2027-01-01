package main

// V200SNAP: the timing driver of tests/v200snaptest.py (v103power_emu's; time is the CPU's own count, so a flash
// chip that is busy, flashms=, is counted; ops, press at a moment, storage out).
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
	"hash/fnv"
	"time"
)

// CG_IPS: a slower calculator; readx=N: while lib/files.c reads storage (ops=) the CPU is N times slower
var ips = func() uint64 {
	if n, _ := strconv.ParseUint(os.Getenv("CG_IPS"), 10, 64); n > 0 {
		return n
	}
	return 45_000_000
}()
var readx, reading, slowed = uint64(1), false, false

var seqName = "seq"

var watchLog = 0

// V103POWER: calculator time run so far (the sum of run()'s slices), the trace's zero, the slice
var clock, t0 time.Duration
var slice = 10 * time.Millisecond

func ms() float64 { return float64(clock-t0) / float64(time.Millisecond) }

func run(e *cg50emu.Emulator, d time.Duration) {
	for ; d > 0; d -= slice {
		if readx > 1 && reading != slowed {
			if slowed = reading; slowed {
				e.SetInstrPerSecond(ips / readx)
			} else {
				e.SetInstrPerSecond(ips)
			}
		}
		n := int(float64(e.InstrPerSecond()) * min(d, slice).Seconds())
		c0 := e.Cycles()
		e.Step(n)
		// (a flash command runs past the slice: that much is calculator time too)
		clock += time.Duration(float64(min(d, slice)) * float64(e.Cycles()-c0) / float64(max(n, 1)))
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

// most of the panel black: the power-off's picture, or the end of it
// (still=HASH,...: exactly one of these frames, for the dark themes)
var stills = map[uint32]bool{}

func blackish(e *cg50emu.Emulator) bool {
	buf := make([]byte, cg50emu.PanelWidth*cg50emu.PanelHeight*4)
	e.FramebufferRGBA(buf)
	if len(stills) > 0 {
		h := fnv.New32a()
		h.Write(buf)
		return stills[h.Sum32()]
	}
	n := 0
	for i := 0; i < len(buf); i += 4 {
		if int(buf[i])+int(buf[i+1])+int(buf[i+2]) < 100 {
			n++
		}
	}
	return n > len(buf)/4*6/10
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
		case "cold":
			// V103POWER: power applied (a cold start), nothing run yet; t0 is this moment
			e = cg50emu.NewEmulator(flash)
			e.SetInstrPerSecond(ips)
			e.SetWarmBoot()
			for _, a := range order {
				addBP(e, a, counts[a])
			}
			for _, f := range pend {
				f(e)
			}
			t0 = clock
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
		case "waitus":
			// V210LAND: wait in microseconds (a key at one place between two instructions of a key wait)
			us, _ := strconv.Atoi(v)
			run(e, time.Duration(us)*time.Microsecond)
		case "long":
			// SEC seconds of calculator time in 1 s slices (an off long enough for the OS's deep branch)
			sec, _ := strconv.Atoi(v)
			for i := 0; i < sec && e.Fault() == ""; i++ {
				e.Step(int(e.InstrPerSecond()))
				clock += time.Second
			}
			fmt.Println("long", sec, "asleep", e.Asleep())
		case "sliceus":
			d, _ := strconv.Atoi(v)
			slice = time.Duration(d) * time.Microsecond
		case "awake":
			// MS: how much of it the CPU was awake (looked at every 20 us), V200CARET
			d, _ := strconv.Atoi(v)
			old, on, all := slice, 0, 0
			slice = 20 * time.Microsecond
			for end := clock + time.Duration(d)*time.Millisecond; clock < end; all++ {
				run(e, slice)
				if !e.Asleep() {
					on++
				}
			}
			slice = old
			fmt.Printf("AWAKE %.3f ms of %d\n", float64(on)*float64(d)/float64(max(all, 1)), d)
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
			if err := e.InstallFile(name, b); err != nil {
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
		case "heap":
			// V200CORE: heap=START: the free bytes of a gint heap (its blocks from START on, kmalloc/arena_gint.c), and the largest free block
			a, _ := strconv.ParseUint(v, 16, 32)
			free, most, blocks := 0, 0, 0
			first := uint32(a) + 68
			if s := make([]byte, 4); true { // (its statistics are between, if it keeps some)
				e.ReadMemory(uint32(a)+64, s, false)
				if s[0] != 0 {
					first += 28
				}
			}
			for p := first; blocks < 200000; blocks++ {
				h := make([]byte, 4)
				if _, err := e.ReadMemory(p, h, false); err != nil {
					break
				}
				n := int(h[1])<<16 | int(h[2])<<8 | int(h[3])
				if h[0]&2 == 0 {
					free += n
					most = max(most, n)
				}
				if h[0]&4 != 0 {
					break
				}
				p += 4 + uint32(n)
			}
			fmt.Println("heap free", free, "largest", most, "blocks", blocks+1)
		case "heaplog":
			// V300HEAP: MALLOC:END:FREE:REALLOC:END:LEAST[:CARVE:END], gint's three functions and where the two that give something return (tests/heapmap.py
			// finds them): every request and every free, "HM ms heap size address | who called", "HF ms heap address", "HR ms heap
			// was size address"; and one of LEAST bytes and more that gets nothing: the heap's blocks as they lie then, "HB address size used" each
			p := [8]uint32{}
			for i, x := range strings.SplitN(v, ":", 8) {
				n, _ := strconv.ParseUint(x, 16, 32)
				p[i] = uint32(n)
			}
			f := func(e *cg50emu.Emulator) { heaplog(e, p) }
			pend = append(pend, f)
			if e != nil {
				f(e)
			}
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
		case "slice":
			// V103POWER: run()'s slice in ms (the trace's resolution)
			n, _ := strconv.ParseFloat(v, 64)
			slice = time.Duration(n * float64(time.Millisecond))
		case "t0":
			t0 = clock
			fmt.Println("t0")
		case "trace":
			// V103POWER: run N slices of MS ms from t0's moment; every change of what the panel shows
			// (GRAM or lit) is logged "T <ms> lit <0/1> fnv <hash>" and written as <seqname>-<ms*100>.png
			// (the whole 396x224 panel); stops early after Q ms with no change (third field, 0: never)
			parts := strings.Split(v, ":")
			n, _ := strconv.ParseFloat(parts[0], 64)
			m, _ := strconv.Atoi(parts[1])
			quiet := 0.0
			if len(parts) > 2 {
				quiet, _ = strconv.ParseFloat(parts[2], 64)
			}
			last := ^uint64(0)
			lastAt := ms()
			buf := make([]byte, cg50emu.PanelWidth*cg50emu.PanelHeight*4)
			var lastH uint32
			lastDuty := uint32(0xFFFFFFFF)
			for i := 0; i <= m; i++ {
				if i > 0 {
					run(e, time.Duration(n*float64(time.Millisecond)))
				}
				// the backlight duty the OS (and CG100+'s backlight.c) last sent the new panel (0x51),
				// from the OS's shadow word: the emulator does not model the duty, a frame sent while it
				// is 0 is not seen
				if d, err := e.Peek32(0x8C04D7CC, false); err == nil && d != lastDuty {
					lastDuty = d
					fmt.Printf("D %.2f duty %d\n", ms(), d)
				}
				if g := e.FrameGen(); g != last {
					last = g
					e.FramebufferRGBA(buf)
					h := fnv.New32a()
					h.Write(buf)
					if h.Sum32() != lastH || i == 0 {
						lastH = h.Sum32()
						lastAt = ms()
						p := fmt.Sprintf("%s-%07d.png", seqName, int(ms()*100+0.5))
						img := image.NewRGBA(image.Rect(0, 0, cg50emu.PanelWidth, cg50emu.PanelHeight))
						copy(img.Pix, buf)
						f, _ := os.Create(p)
						png.Encode(f, img)
						f.Close()
						fmt.Printf("T %.2f lit %d fnv %08x %s\n", ms(), g&1, lastH, p)
					}
				}
				if e.Fault() != "" {
					break
				}
				if quiet > 0 && ms()-lastAt >= quiet {
					break
				}
			}
			fmt.Printf("TEND %.2f asleep %v\n", ms(), e.Asleep())
		case "still":
			for _, x := range strings.Split(v, ",") {
				h, _ := strconv.ParseUint(x, 16, 32)
				stills[uint32(h)] = true
			}
		case "untilstill":
			// on, up to MS ms, until the panel shows one of still='s frames (an off's first picture)
			n, _ := strconv.Atoi(v)
			for i := 0; i < n/5 && !blackish(e); i++ {
				run(e, 5*time.Millisecond)
			}
			fmt.Println("untilstill", blackish(e))
		case "sweep":
			// FROM:TO:STEP[:KEY]: from this moment, over and over: that many ms go by, SHIFT (a 50 ms tap, let go 30 ms
			// before AC), AC down for 60 ms. "SW <offset> <ms from AC down to a mostly black panel, -1 none> flash
			// <words written meanwhile> erases <n> dark <ms> off <ms>"; KEY is pressed at 0 first (a redraw, a calculation)
			p := strings.Split(v, ":")
			from, _ := strconv.Atoi(p[0])
			to, _ := strconv.Atoi(p[1])
			step, _ := strconv.Atoi(p[2])
			whole := len(p) > 4 // FROM:TO:STEP:KEY:all: up to the panel off, not only the first change
			st, err := e.Snapshot()
			if err != nil {
				panic(err)
			}
			sr, sc, _ := cg50emu.CG100Key("SHIFT")
			ar, ac, _ := cg50emu.CG100Key("AC")
			tick := func(n int) {
				for i := 0; i < n; i++ {
					run(e, time.Millisecond)
				}
			}
			at := 0
			for off := from; off <= to; off += step {
				// from where the last one began (the emulator holds a key 100 ms at least, so the taps are apart)
				e = cg50emu.NewEmulator(flash)
				if err := e.Resume(st); err != nil {
					panic(err)
				}
				e.SetInstrPerSecond(ips)
				if at == 0 && len(p) > 3 && p[3] != "" {
					r, c, _ := cg50emu.CG100Key(p[3])
					e.InjectKey(r, c)
				}
				tick(off - at)
				at = off
				if st, err = e.Snapshot(); err != nil {
					panic(err)
				}
				e.KeyDown(sr, sc)
				tick(110)
				e.KeyUp(sr, sc)
				tick(60)
				a0, f0, e0 := clock, cg50emu.FlashPrograms, cg50emu.FlashErases
				since := func() float64 { return float64(clock-a0) / float64(time.Millisecond) }
				seen, dark, gone := -1.0, -1.0, -1.0
				var fw, fe uint64
				if blackish(e) {
					fmt.Printf("SW %d already black\n", off)
				}
				e.KeyDown(ar, ac)
				up := false
				for since() < 9000 && gone < 0 && (seen < 0 || whole) {
					tick(1)
					if !up && since() >= 110 {
						e.KeyUp(ar, ac)
						up = true
					}
					if seen < 0 && blackish(e) {
						seen, fw, fe = since(), cg50emu.FlashPrograms-f0, cg50emu.FlashErases-e0
					}
					d, _ := e.Peek32(0x8C04D7CC, false)
					if dark < 0 && d == 0 && seen >= 0 {
						dark = since()
					}
					if dark >= 0 && e.FrameGen()&1 == 0 {
						gone = since()
					}
				}
				fmt.Printf("SW %d %.1f flash %d erases %d dark %.0f off %.0f\n", off, seen, fw, fe, dark, gone)
			}
		case "onsweep":
			// FROM:TO:STEP:KEY  the calculator is off: ON goes down, KEY that many ms later (100 ms), ON up at 200 ms.
			// "ON <offset> screen <ms from ON down to the first frame lit and not black> first <its hash> key <ms from
			// KEY down to the next frame after both, -1 none> last <the hash 1.5 s later>"
			p := strings.Split(v, ":")
			from, _ := strconv.Atoi(p[0])
			to, _ := strconv.Atoi(p[1])
			step, _ := strconv.Atoi(p[2])
			st, err := e.Snapshot()
			if err != nil {
				panic(err)
			}
			or, oc, _ := cg50emu.CG100Key("ON")
			kr, kc, _ := cg50emu.CG100Key(p[3])
			hash := func() uint32 {
				buf := make([]byte, cg50emu.PanelWidth*cg50emu.PanelHeight*4)
				e.FramebufferRGBA(buf)
				h := fnv.New32a()
				h.Write(buf)
				return h.Sum32()
			}
			for off := from; off <= to; off += step {
				e = cg50emu.NewEmulator(flash)
				if err := e.Resume(st); err != nil {
					panic(err)
				}
				e.SetInstrPerSecond(ips)
				black := hash()
				a0 := clock
				since := func() float64 { return float64(clock-a0) / float64(time.Millisecond) }
				screen, answer, k0 := -1.0, -1.0, -1.0
				var first uint32
				onUp, keyUp := false, false
				e.KeyDown(or, oc)
				for since() < 1700 {
					run(e, time.Millisecond)
					if k0 < 0 && since() >= float64(off) {
						k0 = since()
						e.KeyDown(kr, kc)
					}
					if !onUp && since() >= 200 {
						e.KeyUp(or, oc)
						onUp = true
					}
					if !keyUp && k0 >= 0 && since() >= k0+100 {
						e.KeyUp(kr, kc)
						keyUp = true
					}
					h := hash()
					d, _ := e.Peek32(0x8C04D7CC, false)
					if screen < 0 && e.FrameGen()&1 == 1 && h != black && d != 0 {
						screen, first = since(), h
					}
					if screen >= 0 && answer < 0 && k0 >= 0 && h != first {
						answer = since() - k0
					}
				}
				fmt.Printf("ON %d screen %.0f first %08x key %.0f last %08x\n", off, screen, first, answer, hash())
			}
		case "bpt":
			// V103POWER: a breakpoint that logs the trace time of its first 20 hits
			// (ADDR:N logs the first N hits)
			lim := 20
			if i := strings.IndexByte(v, ':'); i > 0 {
				lim, _ = strconv.Atoi(v[i+1:])
				v = v[:i]
			}
			a, _ := strconv.ParseUint(v, 16, 32)
			f := func(e *cg50emu.Emulator) {
				id := e.AddBreakpoint(uint32(a))
				hits := 0
				e.SetBreakpointCondition(id, func(r *cg50emu.Regs) bool {
					if hits++; hits <= lim {
						fmt.Printf("BP %s %.2f r4=%08x pr=%08x\n", v, ms(), r.R[4], r.PR)
					}
					return false
				})
			}
			pend = append(pend, f)
			if e != nil {
				f(e)
			}
		case "flashms":
			// WORD:ERASE, microseconds a flash program, milliseconds a sector erase
			ws, es, _ := strings.Cut(v, ":")
			w, _ := strconv.ParseFloat(ws, 64)
			er, _ := strconv.ParseFloat(es, 64)
			cg50emu.FlashWordTime = time.Duration(w * float64(time.Microsecond))
			cg50emu.FlashEraseTime = time.Duration(er * float64(time.Millisecond))
		case "readx":
			readx, _ = strconv.ParseUint(v, 10, 64)
		case "flash":
			fmt.Printf("FLASH %.2f programs %d buffered %d erases %d\n", ms(), cg50emu.FlashPrograms, cg50emu.FlashBuffered, cg50emu.FlashErases)
		case "slow":
			// V210PACK: ENTRY:EXIT, a function that reads storage without lib/files.c (the loader's): readx= is for it too
			as, xs, _ := strings.Cut(v, ":")
			for i, x := range []string{as, xs} {
				a, _ := strconv.ParseUint(x, 16, 32)
				f := func(e *cg50emu.Emulator) {
					id := e.AddBreakpoint(uint32(a))
					e.SetBreakpointCondition(id, func(r *cg50emu.Regs) bool { reading = i == 0; return false })
				}
				pend = append(pend, f)
				if e != nil {
					f(e)
				}
			}
		case "ops":
			// ENTRY:EXIT,EXIT.. of lib/files.c's os_job: each storage call, its length and what it wrote
			as, xs, _ := strings.Cut(v, ":")
			a, _ := strconv.ParseUint(as, 16, 32)
			f := func(e *cg50emu.Emulator) {
				var at uint64
				var at0 float64
				var p0, e0 uint64
				what := ""
				id := e.AddBreakpoint(uint32(a))
				e.SetBreakpointCondition(id, func(r *cg50emu.Regs) bool {
					j := make([]byte, 420)
					e.ReadMemoryLocked(r.R[4], j)
					name := ""
					for i := 7; i < 100 && (j[2*i] != 0 || j[2*i+1] != 0); i++ {
						name += string(rune(j[2*i+1]))
					}
					w := func(o int) int {
						return int(int32(uint32(j[o])<<24 | uint32(j[o+1])<<16 | uint32(j[o+2])<<8 | uint32(j[o+3])))
					}
					at, at0, p0, e0 = e.CyclesLocked(), ms(), cg50emu.FlashPrograms, cg50emu.FlashErases
					switch w(400) { // reads and searches
					case 0, 2, 5, 6, 8, 12:
						reading = true
					}
					what = fmt.Sprintf("op %d %s size %d at %d of %d", w(400), name, w(408), w(412), w(416))
					return false
				})
				for _, x := range strings.Split(xs, ",") {
					xa, _ := strconv.ParseUint(x, 16, 32)
					id := e.AddBreakpoint(uint32(xa))
					e.SetBreakpointCondition(id, func(r *cg50emu.Regs) bool {
						reading = false
						if what != "" {
							fmt.Printf("OP %.0f %s: %.2f ms, %d words, %d erases\n", at0, what, float64(e.CyclesLocked()-at)/float64(ips)*1000,
								cg50emu.FlashPrograms-p0, cg50emu.FlashErases-e0)
							what = ""
						}
						return false
					})
				}
			}
			pend = append(pend, f)
			if e != nil {
				f(e)
			}
		case "flashaddr":
			// the programs from here on, one line a run of addresses going up (cleared: flashaddr=off)
			if v == "off" {
				cg50emu.FlashAddr = nil
				break
			}
			var at, from uint32
			var head []uint32
			cg50emu.FlashAddr = func(p, size, val uint32) {
				if p != at {
					if from != 0 {
						fmt.Printf("FA %08x +%d %x\n", from, at-from, head)
					}
					from, head = p, nil
				}
				if len(head) < 4 {
					head = append(head, val)
				}
				at = p + size
			}
		case "flashlog":
			// every MS ms for N slices, the slices in which the flash was written
			ns, cs, _ := strings.Cut(v, ":")
			n, _ := strconv.Atoi(ns)
			m, _ := strconv.Atoi(cs)
			p0, e0 := cg50emu.FlashPrograms, cg50emu.FlashErases
			for i := 0; i < m; i++ {
				a := ms()
				run(e, time.Duration(n)*time.Millisecond)
				if cg50emu.FlashPrograms != p0 || cg50emu.FlashErases != e0 {
					fmt.Printf("FL %.2f..%.2f programs %d erases %d\n", a, ms(), cg50emu.FlashPrograms-p0, cg50emu.FlashErases-e0)
					p0, e0 = cg50emu.FlashPrograms, cg50emu.FlashErases
				}
			}
		case "seqname":
			seqName = v
		case "press":
			// a key tap with no settling (for seq)
			r, c, _ := cg50emu.CG100Key(v)
			e.InjectKey(r, c)
		case "call":
			// V200CORE: call=FN@AT:STRING,STRING: the add-in's function at FN called with these texts, the next time the add-in comes to AT
			// (a function it calls while it waits for a key); prints what it returned
			as, ts, _ := strings.Cut(v, ":")
			fs, hs, _ := strings.Cut(as, "@")
			fn, _ := strconv.ParseUint(fs, 16, 32)
			at, _ := strconv.ParseUint(hs, 16, 32)
			id := e.AddBreakpoint(uint32(at))
			var was cg50emu.Regs
			state := 0
			for i := 0; i < 200000 && state < 2 && e.Fault() == ""; i++ {
				e.Step(10000)
				s, ok := e.Stopped()
				if !ok {
					continue
				}
				r := e.Registers()
				if s.Reason == cg50emu.StopBreakpoint && state == 0 {
					was = r
					sp := r.R[15] - 2048
					for k, t := range strings.Split(ts, ",") {
						a := sp + 256*uint32(k+1)
						if n, err := strconv.ParseUint(strings.TrimPrefix(t, "#"), 0, 32); err == nil && t[0] == '#' {
							a = uint32(n) // V200GIAC: #N is a number, not a text
						} else {
							e.WriteMemory(a, append([]byte(t), 0), false)
						}
						if k < 4 {
							e.SetRegister(fmt.Sprintf("r%d", 4+k), a)
						} else {
							e.WriteMemory(sp+uint32(4*(k-4)), []byte{byte(a >> 24), byte(a >> 16), byte(a >> 8), byte(a)}, false)
						}
					}
					e.SetRegister("r15", sp)
					e.SetRegister("pr", uint32(at))
					e.SetRegister("pc", uint32(fn))
					state = 1
				} else if s.Reason == cg50emu.StopBreakpoint && r.R[15] == was.R[15]-2048 {
					fmt.Println("call ok", int32(r.R[0]))
					for k := range r.R {
						e.SetRegister(fmt.Sprintf("r%d", k), was.R[k])
					}
					e.SetRegister("pr", was.PR)
					state = 2
				}
				e.Continue()
			}
			e.RemoveBreakpoint(id)
			if state < 2 {
				fmt.Println("call failed", state, e.Fault())
			}
		case "work", "acat":
			// work=KEY:MAX: from KEY's press to the first 30 ms asleep; acat=KEY:N:MAX: AC tapped N ms after KEY, from AC to asleep
			p := strings.Split(v, ":")
			r, c, _ := cg50emu.CG100Key(p[0])
			r0, c0 := r, c
			e.KeyDown(r0, c0)
			max, _ := strconv.Atoi(p[len(p)-1])
			from := 260
			if k == "acat" {
				n, _ := strconv.Atoi(p[1])
				for i := 0; i < n; i += 5 {
					run(e, 5*time.Millisecond)
					if i == 110 {
						e.KeyUp(r0, c0)
					}
				}
				r, c, _ = cg50emu.CG100Key("AC")
				e.KeyDown(r, c)
				from = 0
			}
			t, sl, changed := 0, 0, -1
			g := e.FrameGen()
			for t = 0; t < max; t += 5 {
				if k == "acat" && t == 40 || k == "work" && t == 110 {
					e.KeyUp(r, c)
				}
				run(e, 5*time.Millisecond)
				if e.Asleep() {
					sl++
				} else {
					sl = 0
				}
				if e.Fault() != "" {
					break
				}
				if h := e.FrameGen(); h != g {
					g = h
					changed = t + 5
				}
				if sl >= 6 && t >= from {
					break
				}
			}
			fmt.Printf("%s %s %d ms, last frame %d\n", strings.ToUpper(k), v, t+5-sl*5, changed)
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

// V300HEAP: heaplog='s breakpoints (none stops: they only write)
func heaplog(e *cg50emu.Emulator, p [8]uint32) {
	word := func(a uint32) uint32 {
		b := make([]byte, 4)
		if _, err := e.ReadMemoryLocked(a, b); err != nil {
			return 0
		}
		return uint32(b[0])<<24 | uint32(b[1])<<16 | uint32(b[2])<<8 | uint32(b[3])
	}
	// the return addresses on the stack: words that lie behind a jsr or a bsr
	who := func(r *cg50emu.Regs) string {
		s := fmt.Sprintf(" %x", r.PR)
		for a, n := r.R[15], 0; a < r.R[15]+1024 && n < 12; a += 4 {
			w := word(a)
			if w&1 != 0 || w < 0x1000 || w >= 0x08000000 {
				continue
			}
			op := word((w - 4) &^ 3)
			if w&2 == 0 {
				op >>= 16
			}
			if op &= 0xFFFF; op&0xF0FF == 0x400B || op&0xF000 == 0xB000 || op&0xF0FF == 0x0003 {
				s += fmt.Sprintf(" %x", w)
				n++
			}
		}
		return s
	}
	at := func(a uint32, f func(r *cg50emu.Regs)) {
		e.SetBreakpointCondition(e.AddBreakpoint(a), func(r *cg50emu.Regs) bool { f(r); return false })
	}
	var size, heap, was, want, rheap uint32
	var from string
	asked := func(r *cg50emu.Regs) { size, heap, from = r.R[4], r.R[5], who(r) }
	gave := func(r *cg50emu.Regs) {
		fmt.Printf("HM %.1f %x %d %x |%s\n", ms(), heap, size, r.R[0], from)
		if r.R[0] != 0 || size < p[5] {
			return
		}
		b := heap + 68
		if word(heap+64) != 0 {
			b += 28
		}
		for n := 0; n < 4000; n++ {
			h := word(b)
			fmt.Printf("HB %x %d %d\n", b+4, h&0xFFFFFF, h>>25&1)
			if h>>26&1 != 0 {
				break
			}
			b += 4 + h&0xFFFFFF
		}
	}
	at(p[0], asked)
	at(p[1], gave)
	if p[6] != 0 {
		at(p[6], asked)
		at(p[7], gave)
	}
	at(p[2], func(r *cg50emu.Regs) { fmt.Printf("HF %.1f %x %x\n", ms(), r.R[5], r.R[4]) })
	at(p[3], func(r *cg50emu.Regs) { was, want, rheap = r.R[4], r.R[5], r.R[6] })
	at(p[4], func(r *cg50emu.Regs) { fmt.Printf("HR %.1f %x %x %d %x\n", ms(), rheap, was, want, r.R[0]) })
}

func addBP(e *cg50emu.Emulator, a uint32, n *int) {
	id := e.AddBreakpoint(a)
	e.SetBreakpointCondition(id, func(r *cg50emu.Regs) bool { *n++; return false })
}
