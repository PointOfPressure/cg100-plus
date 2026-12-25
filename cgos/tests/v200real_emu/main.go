package main

// V200REAL: the driver of tests/v101boot_emu with the emulator's strict mode (caches, both TLBs, misaligned access: strict.go in the
// emulator). Steps as there, and:
//   strict=1 / strict=0        the mode on (from here) or off
//   own=VBR:LO-HI,LO-HI        code running under VBR may write these physical ranges only
//   report=TEXT                what was found up to now, under that title
import (
	"cg50emu"
	"fmt"
	"image"
	"image/png"
	"math/rand"
	"os"
	"strconv"
	"strings"
	"time"
)

// CG_IPS: a slower or a faster calculator
var ips = func() uint64 {
	if n, _ := strconv.ParseUint(os.Getenv("CG_IPS"), 10, 64); n > 0 {
		return n
	}
	return 45_000_000
}()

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

// fuzz: n times CG100+ from Casio's HOME, a random while in 3D Graph and other apps, out again, Casio's own 3D Graph. FUZZ_APPS (keys
// of HOME, "9 5 8") says which; false: something was found (a fault of the CPU, a freeze, a report of the strict mode)
var fuzzQuit, fuzzPanic uint32 // cg_codemap_quit, cu_panic_show (FUZZ_QUIT, FUZZ_PANIC)

func press(e *cg50emu.Emulator, name string, down, after int) {
	r, c, ok := cg50emu.CG100Key(name)
	if !ok {
		panic("key " + name)
	}
	e.KeyDown(r, c)
	run(e, time.Duration(down)*time.Millisecond)
	e.KeyUp(r, c)
	run(e, time.Duration(after)*time.Millisecond)
}

func fuzz(e *cg50emu.Emulator, seed int64, cycles int) bool {
	hex := func(n string) uint32 { x, _ := strconv.ParseUint(os.Getenv(n), 16, 32); return uint32(x) }
	quit, panics := 0, 0
	if a := hex("FUZZ_QUIT"); a != 0 {
		addBP(e, a, &quit)
	}
	if a := hex("FUZZ_PANIC"); a != 0 {
		addBP(e, a, &panics)
	}
	rnd := rand.New(rand.NewSource(seed))
	apps := strings.Fields(os.Getenv("FUZZ_APPS"))
	if len(apps) == 0 {
		apps = strings.Fields("9 9 9 9 5 POW COMMA 4 1 8 XTT SIN FRAC 2")
	}
	turn := strings.Fields("LEFT RIGHT UP DOWN LEFT RIGHT UP DOWN PLUS MINUS PLUS MINUS OK EXE")
	any := strings.Fields("LEFT RIGHT UP DOWN PLUS MINUS OK EXE OK EXE NEXTTAB PREVTAB BACK BACK TOOLS SETTINGS FORMAT CATALOG VARIABLE " +
		"0 1 2 3 4 5 6 7 8 9 XTT SQUARE SIN COMMA LPAR RPAR DEL AC SHIFT ALPHA PGUP PGDOWN DOT EXP10 FRAC")
	keys := []string{}
	key := func(k string, down, after int) {
		keys = append(keys, k)
		press(e, k, down, after)
	}
	shotN := 0
	bad := func(why string) bool {
		rg := e.Registers()
		last := keys
		if len(last) > 60 {
			last = last[len(last)-60:]
		}
		fmt.Printf("BAD seed %d: %s\npc=%08x pr=%08x vbr=%08x sr=%08x sp=%08x asleep %v\nkeys %s\n%s", seed, why, rg.PC, rg.PR, rg.VBR, rg.SR, rg.R[15], e.Asleep(),
			strings.Join(last, " "), e.StrictReport())
		for _, f := range e.CallStack(30) {
			fmt.Printf("    %08x\n", f.PC)
		}
		shotN++
		shot(e, fmt.Sprintf("bad-%d.png", seed), true)
		if b, err := e.Snapshot(); err == nil {
			os.WriteFile(fmt.Sprintf("bad-%d.state", seed), b, 0o600)
		}
		return false
	}
	found := 0
	check := func(at string) bool {
		if f := e.Fault(); f != "" {
			return bad(at + ": FAULT " + f)
		}
		if panics > 0 {
			return bad(at + ": the crash screen")
		}
		n := 0
		for _, l := range strings.Split(e.StrictReport(), "\n") {
			if strings.HasPrefix(l, "STRICT ") && !strings.Contains(l, " stack low ") && !strings.Contains(l, "written by the others") && !strings.Contains(l, " CCR ") && !strings.Contains(l, "whole data cache") {
				n++
			}
		}
		if n > found {
			found = n
			return bad(at + ": the strict mode")
		}
		return true
	}
	for c := 0; c < cycles; c++ {
		q := quit // (the random keys may leave by themselves)
		i, err := e.LoaderIndex("CGOS.g3a")
		if err != nil || i < 0 {
			return bad(fmt.Sprint("the loader's list: ", err))
		}
		for _, k := range cg50emu.LoaderKeys(i) {
			tap(e, k)
			keys = append(keys, k)
		}
		settle(e, 8*time.Second, 1200*time.Millisecond)
		if !check("start") {
			return false
		}
		for a := 1 + rnd.Intn(3); a > 0; a-- {
			key(apps[rnd.Intn(len(apps))], 60, 300+rnd.Intn(1500))
			for n := 3 + rnd.Intn(40); n > 0; n-- {
				set := any
				if rnd.Intn(3) > 0 {
					set = turn
				}
				k := set[rnd.Intn(len(set))]
				down, after := 40+rnd.Intn(60), rnd.Intn(500)
				switch rnd.Intn(12) {
				case 0:
					down = 300 + rnd.Intn(1500) // held
				case 1:
					after = 1500 + rnd.Intn(5000) // the full picture comes
				}
				key(k, down, after)
				if e.Fault() != "" || panics > 0 {
					break
				}
			}
			if !check("in an app") {
				return false
			}
			key("AC", 60, 200)
			key("HOME", 60, 500)
			key("HOME", 60, 500)
		}
		for try := 0; try < 8 && quit == q; try++ {
			if try > 2 {
				key("AC", 60, 3000)
				for i := 0; i < 5; i++ { // popups HOME doesn't close
					key("BACK", 60, 400)
				}
				key("HOME", 60, 1500)
			}
			if try == 5 { // Casio's USB screen waits for the computer
				e.SetUSBHost(false, 0, 1)
			}
			if try&1 == 1 {
				key("ON", 60, 2500) // it may be off
			}
			key("HOME", 60, 700)
			if try&2 == 2 {
				key("HOME", 60, 700) // (HOME on HOME: "Recent", and out of it)
			}
			key("TOOLS", 60, 700)
			key("1", 60, 1500)
			if quit == q {
				key("2", 60, 1500) // "Save this file?"
			}
		}
		if quit == q {
			return bad("it does not leave: a freeze?")
		}
		settle(e, 8*time.Second, 800*time.Millisecond)
		if !check("left") {
			return false
		}
		key("HOME", 60, 1500)
		if rnd.Intn(2) == 0 { // Casio's own 3D Graph
			key("9", 60, 1500)
			for n := 3 + rnd.Intn(14); n > 0; n-- {
				key(turn[rnd.Intn(len(turn))], 60, 200+rnd.Intn(1500))
			}
			key("AC", 60, 500)
			key("HOME", 60, 1500)
		}
		settle(e, 8*time.Second, 800*time.Millisecond)
		if !check("Casio's HOME") {
			return false
		}
		if (c+1)%5 == 0 {
			fmt.Printf("seed %d: %d cycles\n", seed, c+1)
		}
	}
	fmt.Printf("ok seed %d: %d cycles, %d keys\n%s", seed, cycles, len(keys), e.StrictReport())
	return true
}

// heap: gint's biggest arena (_ld1) as it is: free bytes, the largest free block, blocks in use, and whether the chain of blocks is whole
func heap(e *cg50emu.Emulator) (free, largest, used int, whole bool) {
	const lo, hi = 0x8C200000, 0x8C7F0000 // (its end is where the add-in's copy starts, a multiple of 64 KiB)
	b := make([]byte, hi-lo)
	if _, err := e.ReadMemory(lo, b, false); err != nil {
		return
	}
	for at := 96; at+4 <= len(b); {
		v := uint32(b[at])<<24 | uint32(b[at+1])<<16 | uint32(b[at+2])<<8 | uint32(b[at+3])
		n := int(v & 0xFFFFFF)
		if n&3 != 0 {
			return
		}
		if v&(1<<25) != 0 {
			used++
		} else {
			free += n
			largest = max(largest, n)
		}
		at += 4 + n
		if v&(1<<26) != 0 {
			return free, largest, used, at&0xFFFF == 0
		}
	}
	return
}

// eat: all but keep bytes of the biggest free block of _ld1 go to a block that is in use, as if the apps before had taken them.
// gint's allocator: 16 lists by size at the start of the area, a word before each block (26 last, 25 in use, 24 the one before in use,
// the size), and in a free block's last 12 bytes its size, the free one before it and the one after
func eat(e *cg50emu.Emulator, keep uint32) string {
	const lo, hi = 0x8C200000, 0x8C7F0000 // (its end is where the add-in's copy starts, a multiple of 64 KiB)
	b := make([]byte, hi-lo)
	if _, err := e.ReadMemory(lo, b, false); err != nil {
		return err.Error()
	}
	get := func(at uint32) uint32 {
		return uint32(b[at])<<24 | uint32(b[at+1])<<16 | uint32(b[at+2])<<8 | uint32(b[at+3])
	}
	put := func(at, v uint32) {
		e.WriteMemory(lo+at, []byte{byte(v >> 24), byte(v >> 16), byte(v >> 8), byte(v)}, false)
	}
	var best, size uint32
	for at := uint32(96); at+4 <= uint32(len(b)); {
		v := get(at)
		if v&(1<<25) == 0 && v&0xFFFFFF > size {
			best, size = at, v&0xFFFFFF
		}
		if at += 4 + v&0xFFFFFF; v&(1<<26) != 0 {
			break
		}
	}
	if keep &^= 3; best == 0 || size < keep+64 {
		return fmt.Sprintf("no block over %d", keep)
	}
	v, n, end := get(best), size-keep-4, best+4+size
	if get(end-12) != size {
		return "the biggest free block is not what it says"
	}
	prev, next, now := get(end-8), get(end-4)&^3, lo+best+4+n
	put(best, v&0xF9000000|1<<25|n)
	put(best+4+n, v&(1<<26)|1<<24|keep)
	put(end-12, keep)
	for i := uint32(0); i < 64; i += 4 {
		if get(i) == lo+best {
			put(i, now)
		}
	}
	foot := func(block uint32) uint32 { return block - lo + 4 + get(block-lo)&0xFFFFFF }
	if prev != 0 {
		put(foot(prev)-4, now|get(foot(prev)-4)&3)
	}
	if next != 0 {
		put(foot(next)-8, now)
	}
	return fmt.Sprint("ok ", n)
}

// soak: CG100+ is open and stays open: n times a random app, random keys, HOME, now and then off and on. At HOME the heap is measured:
// what goes down there for good is a leak, a broken chain is memory somebody else wrote
func soak(e *cg50emu.Emulator, seed int64, n int) bool {
	rnd := rand.New(rand.NewSource(seed))
	any := strings.Fields("LEFT RIGHT UP DOWN LEFT RIGHT UP DOWN PLUS MINUS OK EXE OK EXE OK EXE NEXTTAB PREVTAB BACK BACK TOOLS SETTINGS FORMAT CATALOG VARIABLE " +
		"0 1 2 3 4 5 6 7 8 9 XTT SQUARE SIN COMMA LPAR RPAR DEL AC SHIFT ALPHA PGUP PGDOWN DOT EXP10 FRAC")
	least := 1 << 30
	quit, panics := 0, 0
	for n, p := range map[string]*int{"FUZZ_QUIT": &quit, "FUZZ_PANIC": &panics} {
		if a, _ := strconv.ParseUint(os.Getenv(n), 16, 32); a != 0 {
			addBP(e, uint32(a), p)
		}
	}
	apps := strings.Fields(os.Getenv("FUZZ_APPS"))
	for i := 0; i < n; i++ {
		keys := []string{}
		key := func(k string, down, after int) {
			if panics > 0 || quit > 0 {
				return
			}
			keys = append(keys, k)
			press(e, k, down, after)
			if panics > 0 || quit > 0 {
				run(e, time.Second)
				shot(e, fmt.Sprintf("soak-%d-crash.png", seed), true)
			}
		}
		for k := rnd.Intn(6); k > 0; k-- {
			key("DOWN", 40, 60)
		}
		for k := rnd.Intn(5); k > 0; k-- {
			key("RIGHT", 40, 60)
		}
		if len(apps) > 0 {
			key(apps[rnd.Intn(len(apps))], 60, 1500)
		} else {
			key("OK", 60, 1500)
		}
		for k := 5 + rnd.Intn(40); k > 0; k-- {
			after := rnd.Intn(400)
			if rnd.Intn(12) == 0 {
				after = 1500 + rnd.Intn(3000)
			}
			key(any[rnd.Intn(len(any))], 40+rnd.Intn(60), after)
		}
		if rnd.Intn(6) == 0 {
			key("SHIFT", 60, 400)
			key("AC", 60, 6000)
		}
		if panics == 0 && quit == 0 {
			press(e, "ON", 60, 3000) // (it may have been switched off by the random keys too)
		}
		key("AC", 60, 1500)
		for k := 0; k < 4; k++ {
			key("BACK", 60, 400)
		}
		key("HOME", 60, 900)
		key("HOME", 60, 1500)
		free, largest, used, whole := heap(e)
		fmt.Printf("soak %d %d: free %d largest %d blocks %d whole %v\n", seed, i, free, largest, used, whole)
		if f := e.Fault(); f != "" || !whole || quit > 0 || panics > 0 {
			rg := e.Registers()
			fmt.Printf("BAD soak %d: fault %q whole %v left %d crash screen %d pc %08x pr %08x vbr %08x keys %s\n", seed, f, whole, quit, panics, rg.PC, rg.PR, rg.VBR, strings.Join(keys, " "))
			for _, f := range e.CallStack(30) {
				fmt.Printf("    %08x\n", f.PC)
			}
			shot(e, fmt.Sprintf("soak-%d.png", seed), true)
			if b, err := e.Snapshot(); err == nil {
				os.WriteFile(fmt.Sprintf("soak-%d.state", seed), b, 0o600)
			}
			return false
		}
		if free < least-100000 {
			least = free
			fmt.Printf("  less than ever: %s\n", strings.Join(keys, " "))
			shot(e, fmt.Sprintf("soak-%d-%d.png", seed, i), true)
		}
	}
	return true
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
		case "strict":
			e.SetStrict(v == "1")
		case "own":
			vs, rs, _ := strings.Cut(v, ":")
			vbr, _ := strconv.ParseUint(vs, 16, 32)
			l := []uint32{}
			for _, r := range strings.FieldsFunc(rs, func(c rune) bool { return c == ',' || c == '-' }) {
				a, _ := strconv.ParseUint(r, 16, 32)
				l = append(l, uint32(a))
			}
			e.StrictOwn(uint32(vbr), l...)
		case "report":
			fmt.Printf("== %s\n%s", v, e.StrictReport())
		case "fuzz":
			ss, ns, _ := strings.Cut(v, ":")
			seed, _ := strconv.ParseInt(ss, 10, 64)
			n, _ := strconv.Atoi(ns)
			if !fuzz(e, seed, n) {
				os.Exit(3)
			}
		case "usb": // usb=0:1, a computer on the cable; usb=30:5, every fifth SETUP sent again 30 us later; usb=off
			if v == "off" {
				e.SetUSBHost(false, 0, 1)
				break
			}
			as, ns, _ := strings.Cut(v, ":")
			a, _ := strconv.ParseFloat(as, 64)
			n, _ := strconv.Atoi(ns)
			e.SetUSBHost(true, a, n)
		case "usblog":
			for _, l := range e.USBLog() {
				fmt.Println("USB", l)
			}
		case "get": // get=NAME:FILE, out of the storage
			name, out, _ := strings.Cut(v, ":")
			b, err := e.ReadStorage(name)
			fmt.Println("get", name, len(b), err)
			if err == nil || strings.Contains(err.Error(), "open -1") { // (no such file: an empty one)
				os.WriteFile(out, b, 0o600)
			}
		case "eat": // eat=BYTES: so much of the biggest free block is left
			n, _ := strconv.Atoi(v)
			s := eat(e, uint32(n))
			fmt.Println("eat", v, s)
			for i := 0; i < 20 && strings.HasPrefix(s, "ok"); i++ { // (the smaller ones too)
				if _, largest, _, _ := heap(e); largest <= n+64 {
					break
				}
				s = eat(e, uint32(n))
			}
		case "heap":
			free, largest, used, whole := heap(e)
			fmt.Printf("heap %s: free %d largest %d blocks %d whole %v\n", v, free, largest, used, whole)
		case "stack":
			for _, f := range e.CallStack(16) {
				fmt.Printf("    %08x\n", f.PC)
			}
		case "soak":
			ss, ns, _ := strings.Cut(v, ":")
			seed, _ := strconv.ParseInt(ss, 10, 64)
			n, _ := strconv.Atoi(ns)
			if !soak(e, seed, n) {
				os.Exit(3)
			}
		case "poison": // poison=ADDR of gint_free, in RAM; poison=ADDR:PATTERN (fill), else A5
			as, how, _ := strings.Cut(v, ":")
			a, _ := strconv.ParseUint(as, 16, 32)
			if how == "" {
				how = "A5"
			}
			poison(e, uint32(a), how)
			defer func() { fmt.Println("poisoned", poisoned) }()
		case "fill": // fill=LO-HI:PATTERN: memory as something before us may have left it (the emulator's is all 0 at power on)
			rs, how, _ := strings.Cut(v, ":")
			ls, hs, _ := strings.Cut(rs, "-")
			lo, _ := strconv.ParseUint(ls, 16, 32)
			hi, _ := strconv.ParseUint(hs, 16, 32)
			_, err := e.WriteMemory(uint32(lo), pattern(how, int(hi-lo)), false)
			fmt.Println("fill", v, err)
		case "regs":
			r := e.Registers()
			fmt.Printf("regs pc=%08x pr=%08x vbr=%08x sr=%08x sp=%08x\n", r.PC, r.PR, r.VBR, r.SR, r.R[15])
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
			fmt.Print(e.StrictReport())
			break
		}
	}
	for _, a := range order {
		fmt.Printf("hits %08x %d\n", a, *counts[a])
	}
}

// poison: from now on what is given back is filled with A5 (a: gint_free, r4 the block): who still reads it, or reads new memory without
// having written it, shows at once
var poisoned int // blocks filled

// pattern: n bytes: "A5", one byte again and again; "00000001", some; "rnd7", random ones, always the same for that number
func pattern(how string, n int) []byte {
	b := make([]byte, n)
	if s, ok := strings.CutPrefix(how, "rnd"); ok {
		seed, _ := strconv.ParseInt(s, 10, 64)
		rand.New(rand.NewSource(seed)).Read(b)
		return b
	}
	p := []byte{}
	for i := 0; i+1 < len(how); i += 2 {
		x, _ := strconv.ParseUint(how[i:i+2], 16, 8)
		p = append(p, byte(x))
	}
	for i := range b {
		b[i] = p[i%len(p)]
	}
	return b
}

func poison(e *cg50emu.Emulator, a uint32, how string) {
	id := e.AddBreakpoint(a)
	e.SetBreakpointCondition(id, func(r *cg50emu.Regs) bool {
		h := make([]byte, 4)
		p := r.R[4]
		if p < 0x8C200000 || p >= 0x8C7F0000 {
			return false
		}
		if _, err := e.ReadMemoryLocked(p-4, h); err != nil {
			return false
		}
		if n := int(h[1])<<16 | int(h[2])<<8 | int(h[3]); int(p)+n <= 0x8C7F0000 {
			poisoned++
			e.WriteMemoryLocked(p, pattern(how, n))
		}
		return false
	})
}

func addBP(e *cg50emu.Emulator, a uint32, n *int) {
	id := e.AddBreakpoint(a)
	e.SetBreakpointCondition(id, func(r *cg50emu.Regs) bool { *n++; return false })
}
