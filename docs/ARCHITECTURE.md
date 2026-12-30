# How CG100+ is put together

CG100+ is a **core** and **parts**. The core (`CGOS.g3a`) is what everyone needs all the time: HOME, Calculate, graphs, input,
drawing, search, settings. A part is a subject or an app that is opened now and then. Parts are files of their own beside the core
(`CG*.CGP`). They stay in storage until they are opened, and take no RAM until then.

| file | what | needs |
|---|---|---|
| `CGOS.g3a` | the core; packed, it unpacks itself ("The core is packed", below) | `CGCASIO.CGP`: always sent |
| `CGCASIO.CGP` | Casio's apps but Calculate, Memory and System: Graph&Table, Dyna Graph, Statistics, Distribution, Recursion, Equation, Num Ineq, Spreadsheet, Database with My files, Prob Sim, 3D Graph, Conic Graphs, in six packs | |
| `CGMATHS.CGP` | A-level Maths: the symbolic maths (exact answers, equations, the Working), Solve a Question, the formula forms, Check My Working (`chk.c`) | |
| `CGPYTHON.CGP` | Python: MicroPython 1.29 | |
| `CGPY194.CGP` | Casio's MicroPython 1.9.4, which is Python with the + off. Only the tests have it off, so no installer is told of it (`"listed": false`) | |
| `CGNUMPY.CGP` | numpy for scripts of the + 's Python (1.29): opened by their `import numpy`, held until the script ends | `CGPYTHON.CGP` |
| `CGFURTH.CGP` | Further Maths' question types in Solve a Question | `CGMATHS.CGP` |
| `CGFORMS.CGP` | The engine of the subjects' forms: what lists, draws and solves those of the next four (`sci.c`, `sci_io.inc`, `sci_mr.c`; their names, key words and numbers, which searches ask for, are in the core: `sci_core.c`). In every installation | |
| `CGBIO.CGP`, `CGCHEM.CGP`, `CGPHYS.CGP` | Biology, Chemistry, Physics: their forms | `CGFORMS.CGP` |
| `CGGCSE.CGP` | GCSE Maths: its question types | `CGMATHS.CGP`, `CGFORMS.CGP` |
| `CGCS.CGP` | Computer Science (AQA 7517), and Base-N's TOOLS | |
| `CGDISC.CGP` | Discrete (AQA Further Maths 7367, and what Edexcel's and OCR's Decision ask beyond it) in Solve a Question | `CGCS.CGP` |
| `CGAPPS.CGP` | The Geometry and Financial apps | |
| `CGDOCS.CGP` | Documents: notes of My files with lines that are worked out (docs/documents.md), and the lists of Display Settings > Background and Picture Level (`backpick.c`) | equations, CAS pages and pages that check working: `CGMATHS.CGP` |
| `CGCAS.CGP` | CAS: what works a line out with giac, the menus by task, all commands, Working for matrices and Laplace (`cw_*.c`, docs/documents.md) | the app's screen is Calculate's (`calc.c`, `cas_on`); a CAS page is `CGDOCS.CGP`; fallback `CGMATHS.CGP`; exact answers beyond Calculate's: `CGGIAC.CGP` |
| `CGDIFF.CGP` | Slope Field, Phase Plane: differential equations drawn (`de*.c`), from Equation and the search | `CGMATHS.CGP` |
| `CGUNITS.CGP` | Units in Calculate: their arithmetic, lists, conversions (`units.c`; the letters' and Ans's units and what a line needs to know of them are `unit.c`, in the core) | |
| `CGNOTES.CGP` | What draws, lists and searches the subjects' notes (docs/NOTES.md). In every installation: `"required": true` | |
| `CGNMATHS.CGP`, `CGNFURTH.CGP`, `CGNBIO.CGP`, `CGNCHEM.CGP`, `CGNPHYS.CGP`, `CGNCS.CGP`, `CGNGCSE.CGP`, `CGNGBIO.CGP`, `CGNGCHEM.CGP`, `CGNGPHYS.CGP` | A subject's notes; no code in them. `./build.sh cgos` makes one of each folder of `cgos/notes/` that has topics (`tools/notes-files.py`; docs/NOTES.md, "The files"), and an installer sends it with its subject | `CGNOTES.CGP` |
| `.CGVN.CGP` | Vietnam's school science and maths, grades 9 to 12, while the language is Tiếng Việt (`vnsch.c`; the text: `cgos/vn/*.txt`, packed by `tools/mkvn.py`) | |
| `.CGECON.CGP` | The E-CON5 app: sensors on an ESP32-C3 on the 3-pin port (docs/ECON5.md) | |
| `CGTEST.CGP` | System > Version > TOOLS > Self-test (what every start needs of it is in the core: `strun.c`) | |
| `CGSHOW.CGP` | Show Me: the lessons and what plays them (docs/LESSONS.md; what every start needs of it is in the core: `strun.c`) | |
| `CGPRACT.CGP` | Practise: questions with new numbers each time, a verdict on the answer, the Working (docs/PRACTISE.md) | what it asks about: the sciences' parts, `CGMATHS.CGP` |
| `CGGIAC.CGP` | giac: exact answers for what CG100+'s own maths can't do. 3 MB, so only with the 15 MB storage unlock | `CGMATHS.CGP` |
| `CGLANGFR.CGP`, `CGLANGES.CGP`, `CGLANGPT.CGP`, `CGLANGIT.CGP`, `CGLANGNL.CGP`, `CGLANGVI.CGP` | CG100+'s own words in one language; no code in them ("Languages", below) | |

**Names.** On the calculator a part is `.CGMATHS.CGP`, with a dot, so Memory's Hide Hidden Files hides it; the tables here leave the dot
out. Every file CG100+ reads this way (parts, languages, notes, giac, eActivity's `.CGEACT.CGP`) may still have its old name without the dot:
`part_path` (`parts.c`) takes, of the two, the one with the right mark at 0x10, else whichever is there. On a computer these files are hidden too,
and a shell's `*.CGP` does not match them.

**When a file is missing** (+ on), what needs it is grey: HOME's cells of Casio's apps (`CGCASIO.CGP`), Python, Financial, Geometry, Question and CAS, the rows of
the Tools menus and of Equation and Distribution that open Question's solver, and Background in System > CG100+. Pressing one says why. Subject
cells, searches and the Catalog leave it out. HOME looks for the files again after Memory and after a computer.

There is **one build**. People differ only in which parts are on their calculator (below), and in the subjects they take. giac is a part too, but
not made like the others: "giac", below.

**The list of subjects** (`cgos/src/subject.h`, one table in `subject.c`) is the only place that knows them: name, level, the exam boards that have something of
their own in it, its part, its icon, what opens it, the words that find it. The installer asks "What do you study?" (CGSUBJ.TXT; the welcome has the page only when nobody asked: `SI_SUBJASKED`), and System > CG100+ > My Subjects tick them;
HOME's icons, the searches and every place that asks for a board (`cgos/src/board.h`) read them there. A part on the calculator is what *can* be used,
a tick is what somebody *wants* to see: what isn't ticked is in no list, and at the end of a search under "Other subjects".

**The self-test** (`selftest.c`; its checks: `selftest_checks.inc`, a name and the keys each, `@` where a screen is compared). Every check is a fresh start of
CG100+ whose files are all in memory. The build works out what each screen should be with its own simulator (`tools/selftest-sums.py`), so a changed
screen needs nothing done. A new app gets a check: `tests/v200selftest.py` counts the parts. Look at a check's screens with
`SIM_SELFTEST=number SIM_STDIR=folder cgos/sim/build/sim` (`SIM_SELFTEST=list`: all of them).

**Show Me** (`showme.c`, `showme.h`) is a fresh start of the same kind: a mark in RAM says which lesson, what is open is saved as SHIFT AC saves it, and the
lesson's CG100+ has all its files in memory, so nothing of the student's can change. The next start opens what was open. The lessons are text files in
`cgos/lessons/` (docs/LESSONS.md); every build plays all of them and stops if one doesn't get to its answer.
`SIM_SHOW=number[,turn] cgos/sim/build/sim PLAY` plays one (`PLAY=3 EXE LEFT`: three keys, then the student's).

## Languages

The language is the OS's own setting. Every text goes through `os_text()`, which asks `lang.c` for its translation: Casio's own word from the
OS's tables in flash if there is one, else CG100+'s from `CGLANGxx.CGP` (`lang_own.c`), else the English. In English nothing is looked up.

Vietnamese is the one language the OS has not: it is chosen in System > Language only (`LANG_VI`, past `LANG_OS_COUNT`), nothing is written to the
OS's setting, and every word comes from `CGLANGVI.CGP`: CASIO's menus, settings and messages, and all the subjects' own pages (25,000 lines).
`langpack.py --check` does not ask for a new text in it. Its letters are bytes E9 80 up (`tools/vichars.py`, `tools/mkchars.py`): the
calculator's own plain letter with marks of ours drawn over it at run time (`osfont.c`, `vi_rows`; in formulas `os_vi_rows` from `math2d.c`).
The two 11-row fonts have no room, so there they are plain letters.

One English word is often two in Vietnamese (`Degree` of an angle, of a polynomial). Two kinds of line in `vi.tsv` say which:
- `Degree (@equation)`: what the word is in that app or subject only (`sense()` in `lang_own.c` has the names: calc, equation, stat ... physics,
  computing, gcse; `@set`, `@cat` and `@home` for Settings, the CATALOG and HOME). The plain line is what it is everywhere else.
- `(element 26)`: the two lines of an element in the Periodic Table, for a language CASIO's table has no names in.
School words follow the 2018 textbooks: element names in English spelling, `hệ số góc`, `vectơ`, `căn bậc hai`. Physical keys keep their names.

The sources are `cgos/lang/`: `fr.tsv` ... (a line: the English text, a tab, the translation), `extra.txt` (English texts that are put together from
pieces, so `tools/langlist.py` can't see them in the code), `same.txt` (texts that stay as they are in every language), `words.tsv` (what people type in a
search) and `GLOSSARY.md` (one word per idea and language: keep to it). `tools/langpack.py` packs them; the build does that by itself.
`first.txt` is the names a search asks for at every letter: packed side by side, so that one unpacked block has many of them.

A new English text needs a line in each of the five files, or in `same.txt`: `tools/langpack.py --check` lists what is missing, and
`tests/v200langtest.py` fails until it is there. Until then it shows in English.
- Write whole sentences with `%s` and `%d` in them, not pieces: "The %s is %s" can be put in another order, "The " + word + " is " can't.
- Casio's table is asked first. Where its word means something else on CG100+'s own screens ("Period" is a full stop there), add the word to `our_sense()` in lang.c and a line `Period (ours)`.
- A name in a subject's list has 18 letters of room. Where a translation is longer, add a line `Name (list)` with a short form.
- `LANG_RAW("x")` around a text that is the same in every language; `os_text_raw()` draws without looking anything up.
- Never split a translated text at `'\n'` or `'\t'` with `strchr()`: Casio's é is E6 0A and its è E6 09. `lang_break()` finds a real line end.
- The exam's own sheets (the booklet, Must Know, the Large Data Set) stay in English, with a line that says so.
- A text is looked up whole, then wrapped. A piece of a sentence is in no table, so code that cuts the English first shows English in every language
  (the sciences' notes did). A pattern's `%s` never runs over a line's end.
- In Computer Science a table's cell with no `%` in it is a word of ours and is translated; what comes through a `%` is the student's.

`tests/v200langtexttest.py` draws the screens in the six languages (`ONLY=vi`: one of them): nothing cut, nothing left in English, the numbers of the
English. To see what is left on any keys: `SIM_LANG=vi SIM_LANGMISS=file` writes each text drawn that has no translation.

## Vietnamese mode

With the language set to Tiếng Việt (`vn_mode()`, `lang.h`): HOME's Science and Maths ("Toán", GCSE Maths's cell) open Vietnam's school pages of grades 9 to 12
(`.CGVN.CGP`), with the English exam's screens in the last row of the grades; the Periodic Table gives the school book's atomic masses (whole, chlorine 35.5) and each
element's valency; Computer Science is "Tin học HSG" (its title only, so far). The pages are text in `cgos/vn/*.txt`: after a change run `tools/mkvn.py` and commit
`src/vnsch_data.h` too (`tests/vnschtest.py` checks that). They are read on the sciences' reading screen, in Casio's letters. Searches don't look in them.

## Adding a subject or a big app: how to add one

It goes in a part, not in the core. What it costs everyone is its names and key words in the core (GCSE Maths: 31 KB for 250 KB, Computer Science: 5 KB for 109 KB).

1. Its source files are its own (`cgos/src/sci_gcse.c` is an example). What the rest of CG100+ calls of it is ordinary functions.
2. `cgos/CMakeLists.txt`: a pack in `LATE` (`gcse=src/sci_gcse.c.obj`), and a file in `PARTS` (`CGGCSE.CGP=gcse`). A file may have several packs;
   each is opened by itself. The build finds every call into it and makes its stub.
3. `cgos/parts-info.json`: its title and one line for people, what it needs, whether it is there by default.
4. Lists and searches show it while it is closed: `PART_KEEP(table) = {...}` beside the table, `PART_KEPT(table)` where the list is made
   (`cgos/src/parts.h`). The build copies the texts into the core, so there is no second list to look after.
   Words inside its notes and pages, for the subject's own search and HOME's: a second table with `.raw = 2`, kept in the core as one packed
   block, and `PART_TEXTS(table, &len)`, which unpacks it to the heap while a search is on screen (`cgos/src/notefind.c`; 27 KB for 64 KB now).
5. It may not be installed. Rows of it: only if `PART_THERE(name)`. An app of its own: `if(!PART_READY(name, behind)) return;` says why it
   can't be opened. An extra to something else (an exact form beside a decimal): `PART_QUIET(name)`, and nothing is said.
6. A school subject: its row in the list of subjects, `cgos/src/subject.h` says how. My Subjects, HOME and the searches follow.
   One with notes and no tools (GCSE Biology) is a row there and nothing else: no part, no icon of its own; about 300 bytes of the core each.
   `subject`, `level` and `boards` in parts-info.json are what the installer asks by (docs/PARTS-FORMAT.md): the same names as in the table.
7. `tests/latetest.py` (no pointer into it is left outside), `tests/partstest.py` (its files on the emulated calculator),
   `tests/noparttest.py` (CG100+ without it): add its case to the last two. A subject: `tests/v200subjtest.py` too.

**What may not go in a part:** what runs at every key or frame, what runs from an interrupt, and what is needed to show an error. Nothing
outside a part may keep a pointer to its code or constants: `latetest.py` looks for those. File calls are the core's, with the core's buffers.

**The limit.** The build stops when the core is over 2 MiB (`ROM_K`), and prints core, parts and all of it. That is well under what the
loader copies to RAM (3,633,152 bytes), on purpose: what the core takes, the heap loses, and Python, the pictures and the parts live there.
A part has no limit but the storage. If the core is at its limit, something in it belongs in a part.

## Which parts belong together

A part may call another one's functions; then it needs that file. One that is only ever used from inside another (numpy, from the interpreter of
Python 1.29) is named in `CMakeLists.txt` as `PART_INSIDE numpy=pyplus`: it uses that one's functions, constants and variables directly, with no
stub in the core for each, and anybody else who calls it is an error when the add-in is linked. The core opens it, once, and holds it (`PART_HOLD`)
until the script ends.

| | calls | without it |
|---|---|---|
| Solve a Question, formula forms | the symbolic maths, each other | in one file for that reason |
| Further Maths | Solve a Question's helpers | its types are in no list |
| Python 1.29 | the core only | |
| The engine of the subjects' forms | the core only: notes and Practise by way of `sci_core.c`, or all that Practise calls would stay in memory with it | the next two rows count as not there |
| Chemistry, Biology, Physics | the forms' engine | My Subjects names the file that is missing |
| Computer Science | the core only | Base-N's TOOLS says so |
| GCSE Maths | the symbolic maths, the forms' engine | My Subjects says that it isn't installed |
| Discrete | Computer Science's screens (`cs_run_for`: it hands over its topics for the length of the call) | no Further: Discrete |
| Slope Field | the symbolic maths (it reads the equations and solves the exact ones) | no row for it in Equation's Differential Equation, none in the search |
| Geometry, Financial | the core only | the app says so; its rows are in no search |
| Prob Sim | the core only | the app says so |
| E-CON5 | the core only | the app says so |

An AQA A-level student needs the core and A-level Maths. Further Maths, the sciences, Computer Science, GCSE and Python are choices. **The default is all of them:**
nobody loses what CG100+ 1.0 had. Edexcel's A-level Maths shares its code with AQA's (one solver, one table), so it isn't a file of its own.
Discrete is a file of its own, not a piece of Further Maths': it needs Computer Science's file for its screens, which Further Maths doesn't.

**A part that isn't installed is not an error.** Its rows are in no list, menu or search. What needs it all the same says one plain line
(“Can't open Python / It isn't installed”). A subject can be ticked without its part: My Subjects says that it isn't installed, HOME has no icon for it, and the tick
stays. Copy the file to the calculator and it is there the next time its list is opened: nothing to switch on.

## The core is packed

What `build.sh` puts in `cgos/CGOS.g3a` is a stub of 9 KB and the linked core in blocks of 64 KB, packed (V210PACK; `cgos/stub/README.md`: the ways that were compared, the
format, what the stub does). The loader copies it to RAM like any add-in; the stub unpacks the core to where the loader would have put it and starts it, so the
core can't tell, and no loader needs renewing. HOME comes 14 ms later in the emulated calculator, and sooner than before where storage is slow: there is 0.85 MB less to
read. A file that was cut off or damaged is never started: the stub says so, and AC goes back.

The core as it was linked is `cgos/build-cg/CGOS.g3a`: the limits below are about that one, and its addresses are the ones in the ELF. `cgos/tools/packcore.py` packs and unpacks.
`CGBUILD:` and `CGSET:` are plain text in the first 16 KB behind the header; a second copy may be further on, so take the first.

## How a part gets into memory

Addresses are free, RAM is not. The add-in has a page table (lib/codemap.c, one word for each 4 KiB) that both the add-in's and the OS side's miss
handlers read. So **every part has addresses of its own**, from 0x00680000 up (giac's file: 0x01000000), and memory only while it is open. Two parts can
be open at once and call each other, for no part ever lies where another one is linked to.

1. Code outside a part calls one of its functions. What it reaches is a stub in the core (lib/coldlink.py makes one for each function of a part that
   anything else names). Open: the stub counts the call, jumps, and counts it back on return; a call from part to part is a jump alone.
2. Not open: one block of the heap, one read of the file, its bytes' sum compared with the one **the core was linked with**, unpacked (`cgos/src/unlz.S`), data
   cache written back, instruction cache dropped. Then the jump.
3. It stays open. When memory runs short, parts that no call is in are closed, the one not used longest first. A part that another open one
   is being called from stays too. What has to be in one piece is looked for first (`make_hole`): the stretch of the heap that is free but for idle parts and
   subjects' indexes, those not used longest; only what lies in it is closed. The indexes of the subjects' notes stay as the parts do, and go like them. After them go the kept screen behind popups, the animations' two pictures (no steps until HOME) and the scripts'
   memory that Python left at HOME (`shut_one`; its Shell starts anew). And as a form holds what it calls, an app or a search that opens closes the
   longest unused parts first if a form of Further Maths, which needs three at once, would find too little (`trim`).
   No block that long, but enough in all: the part gets several, for only its addresses have to follow one another (`scatter`; lib/cg100.cmake
   leaves a page of addresses free behind each part, for the end of the packed bytes).
   **What lies where** (V210PERF): the largest parts and all variables of parts from the heap's end down, the rest from its beginning up, so that what is
   free stays together. What is small (12 KB and less), and a picture unpacked for good (`mem_keep`), lies in gint's first area, of which the start leaves 128 KB (`memroom.c`): spread between the
   parts, 24 KB of it had left Python 736 KB of its megabyte with two free. If there is still no room in one piece, the variables of parts that lie in the way
   are moved up (`tidy`): code reads them at their own addresses only, so it is a copy and a new entry in the page table. The text of the script in the
  Editor moves with them (`parts_room_`): it is taken before the megabyte, and lay in the middle of the only room for one.
4. A part that can't be opened is remembered: its stubs answer 0 (no rows, not found, false) without a look at storage, until its app is opened again.
   The part's message is the only one: `part_told` keeps back what a caller makes of that 0 until the next key wait. CG100P.LOG says which file and
   block it was, and why.

A part's variables have addresses behind its code. They get memory from the heap at its first opening, set to 0, and keep it: they have their values while the
part is closed. (The core's own are in static RAM, which has 512 KiB for the add-in and gint together. The few variables of a part that something else names are
there too: lib/coldlink.py finds them.)

**Casio's apps are opened ahead** (`parts_ahead`): while HOME waits and no key has come for 0.4 s, it opens a block of `CGCASIO.CGP` or `CGAPPS.CGP` at a time, each once after a start, as long
as 1 MB of the heap stays free in one piece. All are open 0.7 s after HOME, so an app opens as fast as when it was in the core. Whoever chooses one sooner waits for its
block (10 to 60 ms). They are closed like any other when memory runs short. The engine of the subjects' forms (`CGFORMS.CGP`) is opened with them.

**A function of a part that the core calls by its address** (an app's state is packed when it is left: `vars_app_hook`) goes through `part_run()`: no stub counts such a call, and the
part could be closed under it.

File calls hand control to the OS, so a part is read once, when it is opened, never at a key or a frame. A plain sum in Calculate
opens nothing; the first equation opens the symbolic maths.

## When core and parts don't fit

The core and its parts carry the same mark (8 hex digits, made from the code of all parts), and the core knows each part's length and sum. A file from another
build, a damaged or a cut-off one is never run: “A-level Maths is from another version of CG100+”, with what helps, or “A-level Maths is damaged / Repair it with Casio Unlocked”, and CG100+ goes on. This also covers a file that
is replaced, moved or deleted while CG100+ runs (a cable, the Memory app): what is open goes on, and what is opened next is checked.

**The core itself replaced in a USB Flash session** (`core_look`, `cgos/src/usblink.c`): what runs is a copy in RAM and doesn't change. So after each session CG100+ looks at
`CGOS.g3a` where it lies in flash: its size and the sum of all its bytes against its header (0.15 s in the emulator), then the mark and the build's name against its own.
The same: nothing. Whole and another build: “CG100+ was updated. It starts again now.”, and out with code 3, at which the loader starts the file anew without Casio's HOME; nothing
is written after the session. The name is compared too, as the mark is the parts' and a build may differ in the core only. Cut off, damaged or gone: it stays in the
one that runs and says so. Files that come over CG100+'s own link need none of this: every upload ends in a restart (`put_end`, lib/remote.c).

An update copies the parts first and the core last. Cable out in between: the old core still starts and says that the new parts are of another version.
By hand: copy all the files, in any order. The file format is in `lib/coldlink.py` (`write_parts`); the installer reads `parts.json`, which the build writes.

## The loader

Nothing new is asked of it. The core is under its limit, so every loader that starts CG100+ 1.0 copies it to RAM as before. giac's file runs from flash,
but that is CG100+'s own doing: the loader doesn't know of it, and one without a flash mode (0.5.15) does as well.

## The ways that were compared

CG100+ had grown to 3,577,108 bytes of the 3,604,480 the loader copies, and every new subject meant squeezing bytes out of the others. Most of that RAM held things that were not in use.

| | A: one file, only its start copied | B: parts run in place from flash | **C: parts in files of their own** | D: all from flash, hot code in RAM | E: larger limit (1 MiB pages) |
|---|---|---|---|---|---|
| RAM all the time | as C | as C | **the core** | least | all, and growing |
| storage | as C | more: not packed | the core and the parts chosen | about 5 MB: not packed | all, and growing |
| opening the largest part | as C | a page table, about 270 file calls | read and unpacked once | nothing | nothing |
| asks of the loader | a new one, or it all runs from flash | nothing new | **nothing** | nothing new | a new one |
| after every write to storage | nothing | the page table again: the OS moves files | nothing | the page table again | nothing |
| people choose subjects | no | if in files | **yes** | no | no |
| goes wrong when | the file is replaced while it runs | as A, and at every write | core and parts of different builds: checked | every key slower | the heap is eaten |

For giac B was the only one left: 3 MB of code is too large to unpack into RAM. The next section says how the OS's moving of files was dealt with.

Deflate or LZ4: Python 1.29 (178 KB) opened in 185 ms from 118 KB of deflate and in 59 ms from 136 KB of LZ4, in the emulator. So LZ4.

Since v200size a format of its own, LZ4's idea made for parts (`lib/host/lzpack.c` describes it): matches reach 256 KB back, a near one is a byte shorter, one at the
distance before needs no distance. The parts are 7 % smaller by it, and its unpacker is in assembler, so they open faster than with LZ4 as well. As much again comes from
the compiler: code whose registers and order are not shuffled (`-fno-rename-registers -fno-schedule-insns2`) is as long as before and packs better. A new part's files want those
two flags in `cgos/CMakeLists.txt`; not what draws while a key is held.

`cgos/tools/sizes.py` prints what takes the space, by app or by file, for any build. `cgos/tests/sizetest.py` fails when CG100+ grows by more than 1 %; growth that is meant is
recorded with `--update`.

## giac

giac (Bernard Parisse's, 3 MB of code) is asked when CG100+'s own symbolic maths has no exact answer. Its file is used where it lies in flash. Until 24 Dec 2026 it
was linked into a second build of CG100+, for calculators with the 15 MB storage. Columns "giac build" below are that one.

**It is a program of its own**, not a piece of the core's link: `cgos/giac/part.c` with giac's library and its own C library, linked at 0x01000000 by
`cgos/giac/giac.ld`. The two meet in one small header, `cgos/giac/giac_part.h`: a table of functions on each side (start, eval, halt; memory, clock, timer), and a
mark in the file, `GIACRUN1`, that changes when the header does. So the core is the same bytes whether giac's library was there or not, a core built by GitHub works with
a file built elsewhere, and an update of CG100+ needn't send 3 MB again.
In this tree `./build.sh cgos` leaves the file out, also when giac's library is there; `CG_WITH_GIAC=1 ./build.sh cgos` builds it (docs/DEVELOPING.md).

**Its pages are mapped for one call and no longer.** The OS moves files whenever storage is written, also by itself, and running a page that has moved would run
whatever lies there now. There are too many writers to keep a list of (Python, the variables, My Files, the cable), so there is none. Before each sum
`src/giac_run.c` asks the OS where each 4 KiB of the file is, puts that in the page table, runs giac, and takes the pages out again. While giac runs nothing writes:
it has no file calls. That costs 47 ms, and giac's sums take 100 ms to some seconds. The list is asked for again only when the OS has run since
(`cg_os_runs`, counted in `lib/cable.c` at the one place that enters it): a sum of the CAS app is six calls to giac.

**Checks.** The header (length, mark, its CRC) at every use. The whole image, 58 ms, before a file's first use, and again when the header is another, after a cable
session, and when CG100+'s own file calls touched it. Nothing of it is read at the start.

**Its memory** is the heap's: 176 KB of variables and blocks from 128 KB up, 300 KB for every sum tried. It is given back when parts are closed for want of
memory. If giac runs out itself, it is thrown out, all of it is freed, and the sum gets CG100+'s own answer.

**Without it** (no file, another mark, damaged, no memory) CG100+ answers as it does by itself, and says nothing at the sum. System > Version, TOOLS, Exact Maths
says whether it is there, and why not.

| | in the core's link, as the other parts | a second build, as before | unpacked into RAM | **a program of its own, in place** |
|---|---|---|---|---|
| builds to make, test and offer | one | two | one | **one** |
| the core with and without giac's library | two different files | two | two | **the same** |
| an update of CG100+ sends giac again | yes | yes | yes | **only if giac changed** |
| memory | 300 KB while it is used | 176 KB of it all the time | 3.3 MB, all there is | **300 KB while it is used** |
| after a write to storage | the pages again | the add-in's own code may have moved | nothing | **the pages again: at every use** |

Tests: `tests/giacparttest.py` (the file moved by us and by the OS, damaged, swapped, deleted between two sums; memory; AC), `tests/v1giactest.py` and `tests/giac1test.py`
(the answers), `tests/v200usbtest.py` (a cable session between two sums).

## Numbers

In the emulated calculator (45 million instructions a second), before (CG100+ with everything in one file, no GCSE) and now. "First" is the first opening after
a start: the part is read from storage and unpacked. "Again" is the next one. The real calculator's times for reading storage can differ.

| | before | now | giac build before | giac build now |
|---|---|---|---|---|
| `CGOS.g3a` | 3,623,780 | **1,827,312** | 7,497,796 | 5,000,520 |
| parts, all five | | 2,063,936 | | 2,064,096 |
| bytes copied to RAM | 3,595,108 | **1,798,640** | 0 (from flash) | 0 (from flash) |
| HOME after a start | 795 ms | 714 ms | 763 ms | 749 ms |
| free heap at HOME | 830,976 | **3,288,528** | 4,962,792 | 5,051,964 |

| first / again, in ms; free heap then | before | now | giac build before | giac build now |
|---|---|---|---|---|
| Solve a Question | 67 / 67; 778,612 | 379 / 68; 2,051,784 | 66 / 67; 4,910,428 | 443 / 68; 3,815,216 |
| one of its types | 11 / 11; 820,172 | 11 / 11; 2,093,340 | 11 / 11; 4,951,984 | 11 / 11; 3,856,772 |
| x²=9 in Calculate | 70 / 67; 600,524 | 207 / 66; 2,549,972 | 70 / 67; 4,732,232 | 271 / 66; 4,313,436 |
| a Python script | none: it failed for want of memory; 39,928 | 102 / 52; 1,919,772 | 234 / 238; 3,778,416 | 294 / 180; 3,683,208 |
| a Chemistry form | 143 / 143; 805,224 | 76 / 11; 3,006,076 | 11 / 11; 4,900,904 | 140 / 11; 4,769,512 |
| a GCSE type | not in it | 133 / 10; 2,764,412 | not in it | 196 / 10; 4,527,848 |
| a Computer Science form | 13 / 18; 808,440 (number tools only) | 56 / 8; 3,087,728 | 8 / 8; 4,901,992 | 119 / 8; 4,851,164 |

Storage, in bytes (`parts.json` of a build has them): A-level Maths 1,288,080, GCSE Maths 249,056, Python 221,412, Sciences 196,912, Computer Science
108,476. The core with A-level Maths, what an AQA A-level student needs, is 3,115,392; everything is 3,891,248.

With everything v200join brought and main had by then (24 Dec 2026, Discrete and every board's Further options too): the core 1,901,712 (195,440 left), A-level
Maths 1,545,596, all six parts 2,431,076; HOME after a start 672 ms, free heap there 3,202,356; Solve a Question 539 / 75 ms, as the Further Maths types made its
part 258 KB bigger; the rest within 5 ms of the table.

With Geometry and Financial in a part of their own, and their new cards: the core is about 130 KB smaller again.

After v200size (same day, same code): all of it 4,011,296 bytes, was 4,363,308: the core 1,793,600, the seven parts 2,217,696 (A-level Maths 1,281,172). First openings: Solve a
Question 455 ms (534), x²=9 188 (209), a Python script 100 (107), a Chemistry form 63 (76), a GCSE type 107 (133), a Computer Science form 51 (56). The next ones as before.

With giac as a part too (measured before v200size): the core 1,795,972 (301,180 left), all parts but giac 2,580,276, giac's file 3,134,688, everything 7,510,936. HOME after a start and the free
heap there are the same with and without giac's file: 667 ms, 3,334,580.

With the subjects as files of their own (v200subj, 24 Dec 2026): the core 1,833,076, ten parts 2,294,780, all of it 4,127,856. A-level Maths alone (core, CGMATHS) is
2,715,824; Further Maths adds 471,672 (and Discrete 94,360), a science 45 to 74 KB. Cutting Further Maths off costs 72 KB when both are there (their packed bytes can't refer to
each other), and no code twice. Solve a Question opens in 299 ms the first time (454 with Further Maths in it) and leaves 2,340,796 bytes free (1,626,868); the first Further Maths type
opens its own file, 177 ms (11). A Chemistry form 45 (63). HOME after a start 720 ms (718), the rest within 10 ms.

`tests/partsmeasure.py` makes these numbers.

# The USB cable: one owner

`lib/cable.c` says who has the cable. Nothing else powers the USB module, and nothing else enters Casio's OS (`cg_os_run()` is the one door).

| state | the module | who may change it |
|---|---|---|
| **out** | off | the cable goes in |
| **in**: plugged in, nobody has it | off: a computer sees nothing | the person chooses; or our link, if the setting says so |
| **link**: CG100+'s own link (`cg100-remote`, the rig) | on, its interrupt answered | the cable goes out, an OS call, a session, the setting |
| **Casio**: one of Casio's sessions: USB Flash, OS Update | Casio's code has it, inside one `cg_os_run()` | the session ends |
| **screen**: Screen Receiver, ours | on with our own driver, its interrupt answered, quiet during an OS call | Stop in Link, the cable goes out, a session of Casio's, power off, leaving |

The rules:

1. **Nothing is attached before a choice.** On HOME the cable opens CG100+'s own Select Connection Mode. Link > When plugged in has the three answers: Ask
   (the default), Nothing, Remote. Remote is our link, on every screen, and then no box opens: never two owners.
2. **The pull-up is on only while somebody answers.** gint's `gint_world_switch()` powers the USB module when it comes back from the OS and puts its registers
   back as they were, and `usb_close()` leaves the pull-up bit set in them. So after the link had been open once, every file call and every battery reading
   (one in 10 s) plugged in a device that nobody answered. Now the bit is cleared before `usb_close()`, `cg_os_run()` checks it after every call,
   and the module's clock goes off at the next key wait.
3. **The link opens only from a key wait**, never while CG100+ starts, restarts, saves or leaves; at least 100 ms after it was closed, so that a computer sees it go.
4. **A session's pages are CG100+'s, its work is Casio's.** (V210USBSCREENS) Casio's code draws as it goes. `own_make()` in `lib/usbflash.c` copies whole blocks of that code
   to RAM (four for USB Flash, two for OS Update), and in the copies only the addresses of calls are others: what drew goes to `lib/usbpages.S`, which does nothing, puts a
   finished page up with the OS's own push, or notes what Casio would have said. All that talks to the computer or writes the storage is called where it is. The pages are
   made before the session (`cg_usb_page()`, in `cgos/src/usblink.c`): no code of ours runs from flash while a computer may write it. Every block, and the one OS function
   called by a new address, is checked by its bytes first. A byte that isn't known, no memory, + off, an add-in without `cg_usb_page()`: Casio's own pages, as before: an
   empty page is put up exactly where Casio draws (384 x 216 from the panel's first row), in Casio's colours, and Casio's code goes on from it. What stays Casio's always:
   the page once a computer writes the OS.
5. Every opening, closing, session and change of the cable is noted in RAM with its time: `cg100-remote log` prints it.

A session is `cg_usb_session(kind)` (`lib/usbflash.h`); a new kind is a line in its table and a row in `cgos/src/usblink.c`.

## Screen Receiver

The computer shows the calculator's screen while it is used. Casio's sessions run inside one call of the OS, with Casio's screens; this one goes on beside CG100+.

**Why it is not Casio's own code.** Two ways were looked at before anything was written:

| | (a) the OS's own session, kept going from calls of the OS | **(b) our own end of the cable, saying the same** |
|---|---|---|
| whose picture | Casio's: the OS sends its own screen buffer when its own drawing calls are used | CG100+'s, with its theme, as the panel has it |
| who answers the computer | the OS's interrupt, which does not run while an add-in does: a computer gives up after some seconds without an answer | our interrupt, always |
| OS versions | addresses of about ten more functions and variables for each | none: no OS code in it |
| what can go wrong | two owners of one module, in turns | something we say that Casio's program does not expect |

(b), and what was open there, whether we say it as Casio does, is asked of Casio's OS itself: `tests/v200screenemu.py` puts the same computer on both.

**What is said.** To the computer the calculator is a USB drive with no medium in it (bulk only, SCSI; Casio's vendor and product). Three vendor commands carry a stream of
bytes each way: 0xC0 how much waits (never more than 4096) and how much may come, 0xC1 read, 0xC2 write. In the stream:

1. The calculator asks who is there: `16 "CAL00"` and a check sum. The computer answers `06`, five characters (its version, 02001 say), a check sum. Without an answer
   there is never a picture; it is asked again every 5.5 s.
2. A whole picture is `0B "TYPZ2"`, the length of the pixels in eight hexadecimal digits, height 00D8, width 0180, `"1RC2"` (RGB565, the high byte first),
   165,888 bytes, a check sum. Every check sum is two hexadecimal digits of minus the sum of all bytes after the first.
3. A rectangle of it is `0B "TYPB1"`, which has where it is too. Only the first picture is whole; from then on what changed goes out, in rectangles.
4. `"1RC3"` instead of `"1RC2"` is Casio's 8 colours, 4 bits a pixel. A big change that comes soon after another (a list that moves, a game) goes out so, and the
   whole picture in all its colours once it has been still for 300 ms.

**What limits it** is Casio's program: about 6 ms for each 4096 bytes and 12 ms for each packet, whatever the cable does. A whole picture is 258 ms in all colours and
79 ms in 8. So fewer bytes and few packets are what makes it smooth: rectangles are joined where that is cheaper, and one is made while the last one goes out.

An answer that starts with 01 (an old program) makes Casio's OS send another kind of picture, four greys; ours sends the one above to everybody.

**The parts.** `lib/scrproto.c` is what is said, without any hardware: it runs on a PC (`tests/v200screentest.py`). `lib/scrusb.c` is the USB module. `lib/cable.c` decides
when, and makes the picture. `cgos/src/usblink.c` has the box and Link.

**The rules:**

1. **The picture is made in the key wait**, 8 rows at a time with a look at the keys between, from the rows the panel gets (`cg_remote_row()`), once the screen has
   changed. What is new is known by tiles of 16 x 8. Code that draws and never waits for a key (a script, an animation) is looked at ten times a second.
2. **What goes out is not changed** until the computer has all of it: the first picture has its own buffer, rectangles have two, in turns.
3. **The interrupt never waits without an end**, and refuses what it does not know. gint's own USB driver is not used: it says it is somebody else, leaves the drive's
   requests without an answer, and starts again after every OS call.
4. **An OS call leaves the module alone** (`GINT_DRV_SHARED`) and its interrupts are off meanwhile: the computer is told "not now" by the module itself and asks again.
   Saves are not held back, and the computer sees one device all the time.
5. **A program that is closed** is noticed after 3 s without a command. Then no pictures are made and the key wait sleeps. The next command begins from the beginning.
6. **Full Screen waits** (`set_full_waits`): 384 x 216 is what Casio's program is known to take, so CG100+ is drawn in that size meanwhile. The saved setting is not touched.

### Our own program

Screen Receiver asks which program is on the computer: **1 Official software** is all of the above, **2 Our software (faster)** is `tools/screenview_pc.py` (3, in Link only, is the other way: the next section). It is the
same owner of the cable (**screen**) and the same module, but another device: the numbers of our own link, and its messages.

`lib/scrfast.c` is what is said, without any hardware, and `scrfast.h` lists it; `tests/v210viewtest.py` puts it and the computer's program on one wire. `scrusb.c` sends
it, `cable.c` calls it in the key wait.

1. **The calculator sends when it has something**: nobody asks for each 4096 bytes. A message is up to 16 KB and one is made while the last one goes out.
2. **Only what changed goes**, pixel for pixel, never fewer colours: the pieces of Screen Receiver (Receive). Rows that moved are found by a number for each row, and moved
   on the computer.
3. **At most two pictures are on their way**, each answered with "got". What is drawn meanwhile is in the next.
4. **All 396 x 224**: Full Screen does not wait.

## Screen Receiver (Receive)

The other way: the computer's screen on the calculator, Link > Screen Receiver > 3 Receive PC screen. Not Casio's: the computer runs `tools/screenrecv_pc.py`. It uses our own
link (**link** in the table above, opened for as long as the screen is there), so there is no new owner of the cable.

`cgos/src/recvproto.c` is the messages, without hardware, and `recvproto.h` lists them; `tests/v210recvtest.py` puts it and the computer's program on one wire.
`cgos/src/screenrecv.c` is the screen and the panel. `lib/remote.c` gives it a message it does not know itself (`cg_remote_other()`, weak).

1. **Only what changed is sent**: pixels, a repeated pixel, or "stays as it is". What scrolled is moved on the calculator. When a lot
   moves it goes as blocks of 4 x 4 pixels with four colours, and is put right once it is still. Only the rows of the panel that were touched are drawn.
2. **At most two pictures are on their way**, each answered with "ready", and the next is always the newest: a slow moment costs pictures, never delay.
3. **What went wrong is said**: a picture that made no sense, or that came before the screen was open, is answered with "again", and a whole one follows.
4. **BACK is looked at while a picture is read**, so it ends at any time.

`tools/screenrecv_pc.py --speed` measures the cable and the calculator. On a Mac `tools/screengrab_mac.swift` takes the pictures (macOS 13 and newer), built by the program the first time.

## The ways that were compared

| | **A: nothing before the choice; our link by a setting** | B: our link waits until HOME's box is answered | C: as it was, never closed during an enumeration |
|---|---|---|---|
| a computer sees before the choice | **nothing** | nothing on HOME, our link everywhere else | our link, always |
| owners at once | **one** | one on HOME | two: the box closes the link under the computer |
| `cg100-remote`, the rig | set Remote once, then as before | as before, after 2 s on HOME | as before |
| Casio Unlocked (the installer) | only ever looked for the link to say "leave CG100+ first": not needed any more | the same | keeps saying it |
| a student with a cable | the calculator charges quietly | a device their computer has no driver for | the same |

The link is a developer's tool: the installer sends nothing over it. So it is what has to be asked for, not USB Flash.
