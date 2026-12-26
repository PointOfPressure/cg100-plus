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

## What was built (stages 2 and 3)

**Most fx-CG50 add-ins run: of the 48 most downloaded on Cemetech, 41 run, 2 run with a fault, 2 don't, 3 wait for data files that weren't tried**. Doom plays. All of it was seen in the emulator with OS 02.20 only; nothing has been on a real
calculator. This is for 2.1 (note of 25 Dec): it stays on this branch until 2.0.0 is cut.

| item | what was wrong or missing | what there is now | checked |
|---|---|---|---|
| the layer | no fx-CG50 add-in started | `cg50/`: `CG50.g3a`, 60 KB, separate from CG100+; how it works: [CG50-ADDINS.md](../CG50-ADDINS.md) | `v210cg50test.py`, 70 checks, with an add-in of our own; 287 files of other people's |
| the loader | "can't be opened" | it recognises such a file, hands it to `CG50.g3a`, says *Made for fx-CG50* under VARIABLE; without `CG50.g3a` it says what is missing | the loader's own 8 test groups, and in the emulator |
| getting out | an add-in that never looks at HOME kept the calculator | HOME opens *Go on / Keys / Exit* from an endless loop, inside a call, or while it draws | endless loop, busy in the OS, 60 real add-ins |
| keys | no F1 to F6 on this calculator | the top row stands in; the sheet comes up at the first start and under HOME > Keys; 2 swaps the row, remembered for each add-in | every key of the test add-in; the choice after a new start |
| files | an old add-in could change any file | its own files freely; others only after a question; add-ins, CG100+'s and the loader's never | question, refusal, both remembered |
| what is missing | | *needs something that this calculator hasn't got (call ...)*: go on without, or exit | unknown call, wrong address, flash command: message, then Casio's HOME as before |
| DMA | it goes past the memory protection | a transfer over the OS's memory or the layer isn't started | a transfer at the layer: not done |

CG100+'s core, HOME and Calculate are not touched: no byte of `cgos/src` changed. HOME hasn't listed other add-ins since an earlier decision, so they start from the loader's list, like the others.
The new screens are Casio's black, blue and white like the loader's list. They run without CG100+, so its themes don't reach them and there are no Amber, Femboy Dark or OLED pictures.

Pictures: [the first start](../shots/v210cg50/key-sheet.png), [keys swapped](../shots/v210cg50/keys-swapped.png), [HOME](../shots/v210cg50/home-menu.png), [a file that isn't its own](../shots/v210cg50/file-question.png),
[one that is never changed](../shots/v210cg50/file-refused.png), [a missing function](../shots/v210cg50/missing-call.png), [stopped](../shots/v210cg50/stopped.png), [its own list](../shots/v210cg50/list.png),
[the loader's list](../shots/v210cg50/loader-list.png), [details](../shots/v210cg50/loader-details.png), [CG50.g3a missing](../shots/v210cg50/no-addins.png). They show our own test add-in only; other people's stay out of the repository.

## The add-ins that were tried

Most downloaded on Cemetech first, then others. *Runs*: its screens are right, keys work, HOME gets out. Each had a short try (a few keys), not a whole game.

| add-in | author | verdict | why, or what was seen |
|---|---|---|---|
| [Flappy Bird](https://www.cemetech.net/downloads/files/1041/x1041) | Lancelot | runs | |
| [Prizoop](https://www.cemetech.net/downloads/files/1569/x1569) (Game Boy Color) | tswilliamson | runs, no game tried | its file menu; no .gb here |
| [Tetrizm](https://www.cemetech.net/downloads/files/659/x659) | KermMartian | runs | |
| [Snake 1.02](https://www.cemetech.net/downloads/files/885/x885), [Chess](https://www.cemetech.net/downloads/files/933/x933), [15-game](https://www.cemetech.net/downloads/files/844/x844), [Othello](https://www.cemetech.net/downloads/files/763/x763) | balping | run | |
| [Space Invaders](https://www.cemetech.net/downloads/files/925/x925) | Pragma1001 | runs | |
| [CGDoom, fx-CG50 build](https://github.com/msbrickle/fx-CG50-games) | Lephenixnoir, after MPoupe | **runs** | title, menu, walking in the first level, with a 3.3 MB shareware WAD |
| [CGDoom, first version](https://www.cemetech.net/downloads/files/755/x755) | MPoupe | doesn't | written for the fx-CG10's own OS memory; stopped with a message |
| [Gravity Duck](https://www.cemetech.net/downloads/files/732/x732) | PierrotLL | runs | |
| [PacMan](https://www.cemetech.net/downloads/files/2011/x2163) | not named there | runs | |
| [Cookie Clicker](https://www.cemetech.net/downloads/files/1127/x3369), [Zombie Chase](https://www.cemetech.net/downloads/files/891/x3157), [Flappy Bird](https://www.cemetech.net/downloads/files/1102/x1102), [Catylizm](https://www.cemetech.net/downloads/files/1224/x1224) | Spenceboy98 | run | |
| [Image viewer](https://www.cemetech.net/downloads/files/1153/x1153), [Utilities](https://www.cemetech.net/downloads/files/934/x934), [Eigenmath](https://www.cemetech.net/downloads/files/1144/x1144) | gbl08ma | run | viewer: no picture tried |
| [Pokemon+](https://www.cemetech.net/downloads/files/1502/x1502) | amazonka | runs with a fault | asks for call 1E6A, goes on without |
| [Tic-Tac-Toe](https://www.cemetech.net/downloads/files/838/x838), [Connect Four](https://www.cemetech.net/downloads/files/868/x868) | krazylegodrummer56 | run | |
| [PONG](https://www.cemetech.net/downloads/files/701/x701), [Raptor](https://www.cemetech.net/downloads/files/690/x690), [PrizmCity](https://www.cemetech.net/downloads/files/671/x671), [Rainbow Dash Attack](https://www.cemetech.net/downloads/files/721/x721) | Ashbad | run | the last one overwrote the layer until the end of its loop was moved too |
| [Minesweeper](https://www.cemetech.net/downloads/files/576/x576), [2.0](https://www.cemetech.net/downloads/files/684/x684), [PrizmLife](https://www.cemetech.net/downloads/files/579/x579), [Periodic Table](https://www.cemetech.net/downloads/files/650/x650) | merthsoft | run | |
| [Minesweeper 2019](https://www.cemetech.net/downloads/files/1836/x1836) | Firefluid | runs | |
| [Snake](https://www.cemetech.net/downloads/files/1688/x1688) | Firefluid | runs with a fault | stops with a message at the top wall: it reads memory before its own |
| [TicTacToe](https://www.cemetech.net/downloads/files/1771/x1771) | Firefluid | doesn't | an empty screen, reason not found; HOME gets out |
| [NESizm](https://www.cemetech.net/downloads/files/1950/x2055) | tswilliamson | runs, no game tried | its menu; no .nes here |
| [2048](https://www.cemetech.net/downloads/files/1808/x1808), [2048 for 10/20/50](https://www.cemetech.net/downloads/files/1912/x1912) | wjtje | run | |
| [Obliterate](https://www.cemetech.net/downloads/files/591/x591), [Graph3DP](https://www.cemetech.net/downloads/files/727/x727) | KermMartian | run | |
| [3D Checkers](https://www.cemetech.net/downloads/files/739/x739) | AHelper | runs | |
| [Bomberman](https://www.cemetech.net/downloads/files/1804/x1804) | maxwrlr | runs | |
| [PRIZM racing](https://www.cemetech.net/downloads/files/2319/x2749) | duartec | runs | one player; the other one needs the cable |
| [Blackjack](https://www.cemetech.net/downloads/files/2341/x3289) | QuietRiot | runs | |
| [Snake](https://www.cemetech.net/downloads/files/2313/x2684) | THE-REAL-JERE639 | runs | |
| [G-CLOCK](https://www.cemetech.net/downloads/files/1359/x1359) | amazonka | runs | another, older build of it stops with a message |
| [PrizmWordle](https://www.cemetech.net/downloads/files/2233/x2570) | rickymat8 | runs | |
| [Oiram](https://www.cemetech.net/downloads/files/2017/x2070), [Open Jazz](https://www.cemetech.net/downloads/files/1085/x2358), [PJumpingCube](https://www.cemetech.net/downloads/files/786/x786) | not named there, ProgrammerNerd, AHelper | not known | they start and ask for their data files, which weren't tried |
| [CG50tiles](https://www.cemetech.net/downloads/files/2766/x3638) (a Scrabble) | scratching_claws | runs | its settings page |
| [Bench](https://github.com/sarang-cmd/bench), [Raymarcher](https://github.com/Hecmac/Raymarcher-fx-CG50), [BlockBlast](https://github.com/varunaditya-plus/cg50-blockblast), [DASM](https://github.com/hexbinoct/cg50-dasm), [diffeq](https://github.com/omegalpha210/fx-cg50-diffeq), [TI68k](https://github.com/fxprgm/ti68k-cg50) | the names in the links | run | TI68k: its file list only |
| [KhiCAS, fx-CG50 build](https://github.com/lucavalli/casio-fx-CG50-content) | B. Parisse | runs | |
| [BloonsCG](https://github.com/varunaditya-plus/cg50-bloonscg) | varunaditya-plus | doesn't | needs 3.4 MB in one piece where this calculator has its code |
| [Photocasio](https://github.com/Linux0Hat/photocasio) | Linux0Hat | not known | uses instructions the emulator lacks |
| [mini Zelda](https://github.com/RH-Henry/mini-zelda-like-casio-graph-90e) | RH-Henry | doesn't | stops with a message |
| Geometry, Physium, Prob Sim, Picture Plot, 3D Graph | Casio | don't | need functions without a public name; built in here |

Of all 287 files collected (many are versions of one another), 234 started and were left with HOME in the last run over everything. The mends after it (HOME, half addresses) were checked on 69 files,
the popular ones and those that had failed: 63 are all right, the rest are in the table.

## C.Basic (note of 25 Dec)

Yes, there is an fx-CG100 edition: "CG/CW 1.51 build 2" of 30 June 2026, [C.Basic releases](https://git.planet-casio.com/CalcLoverHK/C.Basic/releases), by CalcLoverHK after Sentaro21, **GPL-2.0**. Nothing is bundled.
Our loader lists and starts it, but with OS 02.20 in the emulator **the calculator restarted into Casio's first-start screen (Language)**. Its notes say it is made for OS 02.00. So: don't tell people to use it on 02.20 until its author says
so, and don't try it on a calculator with anything on it. The fx-CG50 edition stops with a message in our layer.

## What a release needs

- `CG50.g3a` (`./build.sh cg50`) and the new loader (branch below). With an old loader, *CG50 add-ins* in its list has a list of its own. The installer and the release scripts are **not** changed.
- A try on a real calculator first; the list is in DEVICE-TODO under `v210cg50`.

## What can still go wrong

- An add-in can write past its screen memory at an address the memory protection doesn't see. Rainbow Dash Attack did, and stopped the emulated calculator until its loop was mended. Another one with such a mistake can make the
  calculator restart. Any add-in for this calculator can do the same.
- Overclocking does nothing here, link cables aren't there, sound isn't either.
- Speed and tearing are only known from the emulator.

## Also mended: two suites that `main` had broken

`partstest` (and with it `partsgiactest`) and `giacparttest` gave no score on `main` either: the compiler names gint's heap table differently now and puts other data behind it. They look for it in RAM and
read its eight entries, not sixteen.

## Branches in other repositories

- cu-loader: `v210cg50` (not pushed; it is based on the state of 25 Dec).

## For Criftal

Nothing here touches a report of theirs.
