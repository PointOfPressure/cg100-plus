# v210cg50: fx-CG50 add-ins on the fx-CG100

## Stage 1: is it possible? Yes, for both kinds, at full speed

Written before anything was built. What stage 2 confirmed or corrected is further down.

An fx-CG50 add-in is SH-4A code for the same chip (SH7305), linked at the same two addresses. Its instructions run on the fx-CG100 as they are. What
differs is a short list of addresses it reaches out to. 160 different add-ins were collected (GitHub, Cemetech) and scanned without running them: 67 made with
gint, 93 with libfxcg or Casio's own SDK. **All 160 reach the OS through one constant, 0x80020070**, loaded from the literal pool beside the code. Nothing is hidden, computed or packed.

### What an add-in expects, and what is there

| | fx-CG50 | fx-CG100, OS 02.00 and 02.20 | so |
|---|---|---|---|
| file | g3a, code from 0x7000 | the same | loads as it is |
| code | 0x00300000, mapped by the OS, up to 2 MB | the same address, mapped by our loader | as it is |
| its RAM | 0x08100000, 512 KB | the same address, 512 KB at 0x8C160000 | as it is |
| stack | 512 KB, at 0x8C0F0000 up; gint takes 350 KB of it as a heap (62 of 67) | those addresses are the OS's own data | a block of free RAM, constant changed |
| Casio's heap | about 128 KB | there, by address | ours or the OS's |
| OS calls | `jmp 0x80020070` with a number in r0, table of about 8000 | **zeros at that address, no table, no numbers** | the numbers have to be answered by us |
| OS picture | 384 x 216 RGB565 at 0xAC000000 | the same | as it is |
| display chip | R61524: registers 0x200 to 0x213 | **MIPI DCS commands (0x2A, 0x2B, 0x2C)**, same port 0xB4000000, same select bit | translated |
| key scan | 0xA44B0000, six words | same unit, **other keys in other places** | translated |
| interrupts, timers, clock, DMA, RTC | SH7305 | SH7305 | as they are |
| overclocking registers | Ptune and copies of it | same registers, other start values, other memory timing | writes not let through |
| 3-pin serial port | yes | none | "nothing connected" |
| Casio's functions | all numbers | about 30 known by address in both versions: files, memory, timers, GetKey, small text, battery | the rest is ours to write |

No number "moved": the table is gone as a whole. What survives is the functions behind it, and gint's CG100 table and our loader know those that matter for safety
(files) and look (Casio's fonts).

### The two kinds

- **gint** (Lephenixnoir's; most of what is written today): brings its own drivers. It uses the OS for files, memory and little else: 30 numbers, the
  same 30 in every one. It talks to the display and the keys itself, always with the same constants (0xB4000000, 0xA405013C, 0xA44B0000: 63 of 67). Its handler for a missing page asks
  OS call 12, so whoever answers that call is asked about every address the add-in may not touch. Good prospects: nearly all.
- **libfxcg** (most of what was written until about 2022): uses the OS for everything, text and pictures too. 93 add-ins use a long list between them, but the 40 commonest numbers are
  files, memory, keys, text, status bar. With 100 of them answered 49 of 93 have all they name, with 130 it is 66; what is linked in is often never called. Good prospects for
  games and tools; each needs its drawing calls to look right.
- **Casio's own** (Geometry, Physium, Prob Sim, Picture Plot, 3D Graph): 113 to 413 numbers, most without a public name. No. The fx-CG100 has most of these built in.

### The ways that were compared

| | A: a translation layer at the old address | **B: the add-in's constants changed as it is loaded, forbidden pages caught by the MMU** | C: a virtual machine |
|---|---|---|---|
| how | put a table where 0x80020070 is | the gate's address becomes ours; a port's address loses its top bit (0xB4... becomes 0x54...), which the MMU translates and we answer | every instruction is interpreted |
| OS calls | yes, but it is flash: a changed OS image, a new flash for everybody | yes | yes |
| gint's display and keys | **no**: they are not calls | yes | yes |
| speed | full | **full**; one trap for each command to the display, none for pixels | 30 to 60 times slower: no games |
| what a bad add-in can do | as today | caught where it touches a watched port, a missing page or bad code | fully held |
| reaches, of what isn't Casio's | about half | **about nine in ten** (estimate) | the same, unusably slow |

**B.** The trick that makes it small: the SH-4A ignores the top three bits of a physical address, so 0x54000000 is the same place as 0xB4000000 with one difference: the MMU is asked first. Pixels go through a
mapped page at full speed; when the add-in selects a display register the page is taken away and the command is translated.

### Where it goes

| | in the loader (mpm.bin) | in CG100+ | **a file of its own** |
|---|---|---|---|
| people with an old loader or without CG100+ | nothing | nothing | **can start it as any add-in** |
| risk for what runs today | every start | the core grows | **none: opened only for such an add-in** |
| room | 16 KB left under CG100+'s kept screen | | its own |

So: `CG50.g3a`, an add-in like any other. Started by itself it lists the fx-CG50 add-ins. The loader gets one small change: it sees that a file is an fx-CG50 add-in and hands it to CG50.g3a.

### What it can't do

An endless loop in a gint add-in that never looks at the keys needs the RESTART button, as on the fx-CG50. An add-in that writes to flash by itself, past the OS, can't be held by the MMU (no such add-in was found).
Casio's own add-ins, 3-pin accessories (ESP32 bridges, link cables) and overclocking don't come along.
