# CG100+ tests

    cgos/tests/run.sh --touched  build the simulator from this working copy, run what your change needs, compare with baseline.txt
    cgos/tests/run.sh stattest   one suite
    cgos/tests/run.sh            every suite (about ten minutes of a whole PC; one at a time: a second one waits)
    python3 cgos/tests/stattest.py -v word    one suite, with side-by-side sheets in tests/conform/

- The simulator is `cgos/sim` (sim.c + build.sh): it compiles every `cgos/src/*.c` except main.c, home.c and
  packed_assets.c for the PC and replays key names. `SIM_APP=<name>` picks the app (names in `src/apps.c`),
  `SIM_FULL=1` Full Screen, `SIM_PANEL=1` whole panel, `SIM_STORE=<dir>` real file storage, `SIM_X`.
- Reference: the real OS frames, `~/dev/cg100/emu/ref/scrape` (index.json + frames/), linked as tests/ref.
- A new app: add `src/<app>.c` defining its run function (see `src/apps.h`; the weak stub goes away by itself),
  copy disttest.py to <app>test.py, add a line to baseline.txt (`score.py --update <app>test`).
- baseline.txt only ever goes up. A suite below its baseline = do not merge. A check that fails is FAIL also when the suite got new ones that pass.
- vartest.py: the shared variable store (src/vars.c): the VARIABLE menu's filled rows against screens from the real OS
  (tests/varref/), save and reload through SIM_STORE, and damaged files. Also the apps on the store: Statistics,
  Graph&Table, Equation and Calculate's screens against real-OS frames, "stored in one app, read in another" and
  "close and reopen keeps it".
- Maths harnesses: eqroots_test.py (and later evaltest, castest ...): values, not pixels.
- The suites run with SIM_VANILLA=1 (set by run.sh): CG100+'s own menu items (os_extras in os.h) are hidden so vanilla
  screens match the real frames exactly. Anything CG100+ adds to a Casio menu must be skipped when !os_extras, and gets
  its own test without SIM_VANILLA.
- trigtest.py: trig equations in an interval vs reviewed answers (trigtest_expected.txt; --update after checking by hand).
- simulttest.py: simultaneous equations vs reviewed answers (simulttest_expected.txt).
- simanytest.py: Equation > Simultaneous (Any), 2 to 6 equations of any kind: 322 systems with answers from scipy or made round a
  known point (simanytest_cases.txt), then the screen from HOME, AC, and the linear ones against Casio's own.
- ineqtest.py: inequalities vs reviewed answers (ineqtest_expected.txt; --update after checking by hand).
- inttest.py (SymPy): every integral in inttest_cases.txt must integrate and differentiate back.
- castest.py (needs SymPy: ~/dev/cg100/venv/bin/python tests/castest.py): the symbolic core against SymPy.
- sizetest.py: what takes the space, by app; fails when the build is over 1 % larger than sizes.txt. Growth that is meant: `sizetest.py --update`.
- unlztest.py: the parts' unpacker (src/unlz.S) as built, run instruction by instruction on everything its format has.
- v210memtest.py: the same for CG100+'s own memcpy, memset and memcmp (src/mem.S): every length to 80 at every alignment, against Python's.
- packcoretest.py (V210PACK): the packed CGOS.g3a (cgos/stub): its unpacker the same way, the file against the add-in as it was linked, what a changed bit
  does, the marks and lengths that other programs read. Ten seconds.

## Which suites run when (V200BATCH)

- Quick suites (about 200) replay keys in the simulator. `--touched` runs all of them, whatever changed.
- Slow suites, the ones named in `groups.txt`, run Casio's OS in the emulator, or another long job. `--touched` runs those that a
  change could show in: `groups.txt` has each one's paths and the rules (`lib/`, the builds and the start count for all of them, and so
  does a file nobody knows). `python3 cgos/tests/groups.py why` says what your change asks for, and why.
- Everything runs on a commit of `main` once for a few landed changes. What that finds is mended by a change of its own; a
  release is only ever made from a commit that passed everything.
- A new suite that uses the emulator gets a line in `groups.txt` with the paths it guards (groupstest.py fails without). A landed
  change that broke a suite it did not pick: add that path there.
- What passed on a committed tree, with every build made from it, is noted (`tested.py`) and not run on the same tree again.
- emustore.py keeps what the emulator suites start from: Casio's HOME, that with a build and its parts in the storage, that build's
  HOME after the tour. Each is made once, by the first suite that asks, under a hash of all that is in it. Start a new suite from
  `emustore.stored()` or `toured()`; a suite's own first steps can be kept with `after()`. The states hold Casio's OS: they stay in
  `~/.cache/cg100-emu`, never in a repository.
- `tests/out/cpu.txt`: the CPU seconds of each suite in the last run.

## Without the OS image (V200CI)

    cgos/tests/run.sh --public [suite ...]            every suite as far as it goes in a public checkout; what GitHub runs
    cgos/tests/run.sh --public --update suite ...     and writes their numbers into public.txt

- `cgos/sim/standin.py` makes a file shaped like the OS image out of this repository: our own fonts where Casio's would be, the Catalog's names, nothing
  else. Screens look different with it, so what is compared with a real frame can't pass; values, words, rows found and keys can.
- `public.txt`: for each suite how many checks pass that way, how many don't, its CPU seconds and what the rest needs (the OS image, the emulator, giac,
  the processor's instruction counter ...). Fewer passing or more failing is "worse". A suite with 0 passing isn't started.
- `public.py` copies the checkout to a temporary folder and gives the suites an empty home, so nothing private on your PC helps a check to pass.
  The suites get the same settings there as from run.sh (its `export SIM_` lines), so what fails only there fails for want of the image.
- `run.sh --touched` ends with the same for the quick suites (up to 10 CPU seconds) and those whose own files changed. "GITHUB WILL BE RED for" one: mend it before you
  push; it also says if public.txt needs another number. On the maintainer's PC a landing asks this too (`public.py touched --landing`, about a minute) and refuses what is worse than `main`.
- On GitHub (`.github/workflows/build.yml`): one job builds, 14 run the suites, shared out by how long they took on `main` last time (`public.py plan`), one builds the
  simulator that checks its memory and runs the two suites that use it (`public.py` CHECKING), `result` writes the summary. What every suite said on each push to
  `main` is kept in GitHub's cache: a suite that is worse is compared with that, and what was no better there is not the change's fault. Only when nothing is kept of
  the commit before is that built and run too (minutes more).
- A check that no theme, form or screen can pass there says so itself ("skipped N: ...", `ref_index.skip`) rather than fail once more for each new one.
- A suite that opens a private file should go on without it: a check that fails, not a Python error, or none of its other checks count.

## Every night: wrong answers (V210NIGHTLY)

    cgos/tests/nightly.py run --minutes 5             questions from today's seed, in the simulator, checked by SymPy and mpmath; exit 1: a new wrong answer
    cgos/tests/nightly.py again SEED KIND             one of them once more: what is typed, what CG100+ says, what is right, the smallest question like it
    cgos/tests/nightly.py show findings.json          a night's file as a page

- On GitHub (`.github/workflows/nightly.yml`, 02:40 UTC): 16 machines, 18 minutes each. Red: open the run, its page has each new wrong answer once, smallest
  form first, with the command to see it here; `findings.json` is there for 14 days. Three nights a week for one state of main, more only after a change.
- A wrong value, a root missing or too many, a line of Working that isn't true, a crash, over 20 seconds. "Math ERROR" is only counted.
- `nightly-known.txt`: known ones, each with a reason. Mend rather than add.
- `nightly_kinds.py` has the kinds of question. **A new form or command with an answer of its own needs a kind there**: how to make one, what is typed, what is
  right by SymPy or mpmath, never by CG100+. When the checker can't tell it says so (`Unsure`); a right answer called wrong costs more than a miss.
- `v210wrongtest.py`: the 62 causes the search found on 29 December 2026 (`night29dec.txt`) and the rest of each class: roots that only touch, |f| against its own -f, small numbers, poles ("Diverges"), inequalities that repeat, domain and range.
- `nightlytest.py`: the search itself: right answers pass, the same with a changed number are caught in every kind, a simulator that crashes, hangs or lies, the
  workflow's rules, and what was mended.

## Temporary files (V200CI)

- `import scratch` in a suite: everything it makes with tempfile (or as `scratch.DIR + '/name'`) is in one folder, deleted when it ends, also after an
  error or a kill. No test names `/tmp` (groupstest looks).
- runsuites.py gives each suite a TMPDIR of its own and deletes it. A suite that left something there itself FAILS.
- `out/` keeps the texts of the last run; the emulator suites' work folders in it (1.4 GB) are deleted after a `--touched` or full run (`CG_KEEP=1`: kept).

## printf on the calculator (BC1)

- The calculator's libc (fxlibc) has no `*` width or precision in printf (`"%.*s"`, `"%0*d"`): it skips the star and takes
  the count as the next argument, so `"%.*s"` prints whatever is in memory at address <count>. Never use a star: cut strings
  with memcpy. The simulator's snprintf/sprintf refuse it the same way (`sim/fxprintf.h`: the text becomes `F@FFGF!$R~tGf`
  and a `SIM:` line goes to stderr), so it shows in the screen suites.
- titletest.py: the titles of popups two and three levels deep in Graph&Table, Calculate (Catalog, Settings, Matrix),
  Equation, Formula Solver, Statistics, Distribution and Recursion, read from what is drawn (`SIM_TEXTLOG=1`: every os_text
  string on stderr), and no starred printf format in src/ or lib/.

- v200langtest.py (V200LANG): the languages. Every case in the private references `ref/v200lang/cases.txt` ("fr|keys")
  is replayed with `SIM_LANG=fr` and compared with the real OS's frame in that language; then the user's own text (never
  translated), sentences with numbers, search with and without accents, and `tools/langpack.py --check`: a text in the sources that has no
  translation in `lang/xx.tsv` and is not in `lang/same.txt` (stays English in every language) FAILS it.
  `SIM_LANG=en|fr|es|it|pt|nl`: CG100+ in that language; `SIM_OSLANG=..`: the language the OS is in;
  `SIM_LANGMISS=file`: every text drawn with no translation is added to the file.

- v200langtexttest.py (V200LANGTEXT): CG100+'s own words in the five languages (`lang/xx.tsv`): nothing cut on any form or search row, no text over
  another on every third route of `crashhunt_routes.txt` (half in Full Screen), no English sentence left there, the numbers in all patterns, the
  characters, the conclusions word for word, search words, the exam's sheets in English with a line that says so. `ROUTES=1`: every route.
- v210unitstest.py (V210UNITS): units in Calculate. Every factor against scipy.constants and pint (`v210units_ref/factors.txt`), + off against the
  OS's own (`casio.txt`), 300 random sums worked out a second time in Python, written cases (`cases.txt`: line, answer, reason), exam questions by keys.
  `sim --units "5[km/h]*20[min]" ...` works out lines without keys. v210unitsemutest.py: the same screens on the calculator's build, in the emulator.
- v200aqamathstest.py (V200AQAMATHS): 30 everyday A-level questions from HOME by the keys a student presses, each with its answer and
  its key count (KEYS in the table: a change that needs more keys fails); then that job's fixes. Prints the keys of all 30.
- v200aqafmtest.py (V200AQAFM): Further Maths for AQA 7367. 30 typical questions from HOME with their key counts (a change that needs
  more keys fails), a question of each method that is new or was wrong, no raw template codes on any screen, A-level first in the
  search, + off. `v200aqafm_check.py` (a venv with SymPy and mpmath) works the same answers out apart from the program.
- v200fmoptstest.py (V200FMOPTS): the Further options of OCR, OCR MEI and Edexcel: 97 questions, one or more of each new kind, with
  answers; every board's word for a topic finds it, A-level first, + off. `v200fmopts_check.py` (SymPy) works the answers out apart.
- v200paperstest.py (V200PAPERS): a sentence typed as a question prints it finds its tool in the first three rows, from HOME and in
  Solve a Question; sentences in the suite's own words.
- v110keystest.py (V110KEYS): keys and screens against the OS, as one table. Each line of `v110keys_ref/keys.txt` is a frame's
  number, keys from HOME (+ off, Radian) and the rule (a line of the user's guide list) or group it checks; the last screen
  must be that frame, pixel for pixel, the blinking cursor aside. A new case is one line and the OS's frame.
- v210codespacetest.py (V210CODESPACE): the Codespace's settings (`.devcontainer/`) and the simulator's page (`sim/page.py`): every key on it, the same
  picture as the simulator's, what it says when something is wrong.
- v200teartest.py (V200TEAR): no picture seen half old and half new: cgemu with a screen that is refreshed line by line (the branch
  v200tearlib.py names; CG_TEAR_EMU), on five kinds of screen and three that don't say their line; a held key's pace; what it leaves
  against single keys. `v200tearlib.py [--base FOLDER] [--panel '60 Hz/70 Hz'] [scenario]` prints the table for a build
- v200snaptest.py (V200SNAP): switching off and on. The power cut in every storage call of a save (simulator, SIM_CUT); the
  timing record and the kept screen on the PC; SHIFT AC and ON at many moments in cgemu, whose flash takes time (the branch
  its docstring names; CG_EMU_GO)
- v210workingtest.py (V210WORK): the sums of v210working_table.txt (GCSE and A-level, everyday ones) and the lines a teacher wants for each, in order;
  v210whytest.py: which "Why?" a line gets, that none gets another's, that each text fits and can be drawn; v210matrixtest.py: Rref(, Ref(, Det( and
  a matrix's inverse from the screen, each row operation done again in fractions; v210worksweep.py [seed]: 675 random sums, every line against the
  one before it, by the calculator's own verify( ) and by SymPy. v210shots.py DIR makes the report's pictures
- v210workinglines.py (V210WORKING): the 225 sums of v210working_sums.txt over every method: each line against the one before in numbers, the last against the answer,
  none of the untidy forms, no command name; v210workviewtest.py: the page they are on: DOWN to the end and back at each text size, nothing cut at the foot, the languages'
  words, a full heap. `said.py`: what a row says whatever its layout, for every suite that reads a Working from the screen ("TEXT 900 1000+n")
- v210usbscreenstest.py (V210USBSCREENS): the pages of USB Flash and OS Update in the simulator: each look, all six languages, the box at the end, + off
- v210usbscreensemutest.py (V210USBSCREENS): the same pages on Casio's OS, 02.20 and 02.00: every picture on the panel from the choice to our screen is
  one of them, to the pixel; the cable out at any moment, held keys, a low battery, a full storage; an unknown byte: Casio's pages. `v200usbtest.py`
  keeps CG100+ on Casio's pages by such a byte (FILLER), so that the way out stays tested
- v210cg50test.py (V210CG50): an fx-CG50 add-in of our own (cg50/test/t50.c) in the emulator, started by the loader through the layer (cg50/):
  calls, keys, files that aren't its own, what goes wrong, HOME out of an endless loop. It builds cg50/ itself; the loader has to be one that
  knows such add-ins (`CU_MPM50`)
- resetalltest.py (RESETALL): System > Reset with CG100+ on: a settings file with every setting changed is a new CG100+'s after Settings and after Initialize All, but for
  the subjects, the language, the country and the brightness; a setting added to settings.h is in it by itself
- v210notestest.py (V210NOTES): the subjects' notes (docs/NOTES.md): each subject's folder through tools/notes.py, the page with every kind of drawing, what the
  check has to find, the page's keys; the calculator's files, their lists, links and search, damaged files. When only cgos/notes/ changed, `run.sh --touched` runs this one, v210practicaltest.py and v210gcsenotestest.py, nothing else
- v210findittest.py (V210FINDIT): finding a tool: the topic pages of A-level Maths and Further Maths (every type of question in one topic on every board, every tool opens and BACK
  is its list, lines that fit in six languages), HOME's hint and when it goes, the search with nothing typed or found, Search everywhere from Calculate, the tour's try, the + off, and 188
  words people search with or a specification has (`v210findit_words.txt`: the tool in the first three rows)
- v210bigsearchtest.py (V210BIGSEARCH): the large panel (src/popup_panel.h pop_large): which lists have it and which keep Casio's, the same box whatever is typed, its outline in every theme,
  no word past its row in six languages, how many names are cut, what the opening and an arrow cost. Where the search's rows are on the screen: searchlist.py, for every suite that reads them
- v210sheetstest.py (V210SHEETS): Database > Formulae's sheets (cgos/sheets/): every line against the text checked against the boards' documents, each sheet's pages (nothing
  cut or skipped, no condition without its formula), the screens they open and back, HOME and back, Contents, search, themes and languages. `--text`: the text alone, in a second.
  sheetpage.py reads such a page off the screen, for this suite and the others that look at the sheets
- v210practicaltest.py (V210PRACT): the 36 required practicals (cgos/notes/*/RP*.md): all there, listed together, found by number and by what they are about, what was wrong
  once in their science, and that no line of a note begins with a space or a comma
- v210ocrmathstest.py (V210OCRMATHS): OCR and OCR MEI for A-level Maths: choosing them, their formulae pages against the printed ones, rounding, MEI's
  standard deviation against Python's, no other board's words, the notes' numbers and headings
- v210gcsenotestest.py (V210GCSENOTES): how the notes of the GCSE sciences are written: a cross is a mistake and no advice, no "!" and capitals for emphasis, tables as wide as
  their heads, no word wider than its box, practicals with their own specification's number, what is on the equation sheet; drawings that were wrong once; the search on HOME
- v210textest.py (V210TEX): maths in TeX's letters on the pages that are read: every form of docs/NOTES.md and every formula of the notes, TeX's spaces, sizes and the base
  line, Bold Maths, contrast in every theme, off and without its part Casio's letters, the font's licence. `SIM_TEXLOG=1` prints what `tex.c` set and how large
- v210texintest.py (V210TEXIN): Fonts > Typing: LaTeX, the line that is typed set by `tex.c`: 117 lines with it off and on (the same linear text, the same answers), the cursor
  at every place of each, DEL back to the empty line, the dot for ×, the switch, the apps that have it and those that stay Casio's. `SIM_TEXTYPE=1` turns it on,
  `SIM_PLACELOG=1` prints the cursor's box and its line's. v210texinemutest.py: the calculator build in the emulator: each key in 50 ms, the simulator's picture, memory
- v210fontstest.py (V210FONTS): System > Display Settings > Fonts: the page (All, Mixed, what is kept, an older file, search, the tour), a walk through every app with all smooth in
  which nothing but arrows may be in Casio's letters (`STEP=1`: all 1287 routes), each row alone, the round badges, 117 typed lines in smooth letters in Casio's cells, Typing Size, the + off.
  `SIM_FONTS=111120` sets the rows from Menus on (Typing: 1 LaTeX, 2 Smooth); `SIM_CASIOLOG=1` prints whatever is drawn in Casio's letters and whose place it is, `=2` what is smooth too, with a +
- v210signstest.py (V210SIGNS): signs and code on the pages that are read: the letters were made from mkchars.py as it is now, every character of the notes, Help and the
  subjects has one, a sign's strokes are as thick as a letter's and on the middle of +, code is nine pixels a letter and as high as before, off, licence. It reads
  `cgos/src/readfont_*.h`; after a change in tools/mkchars.py run tools/mkreadfont.py twice (its first lines say how)
- v210notesemutest.py (V210NOTES): the notes on the calculator build in the emulator: the same pages as in the simulator, times (a page of twelve formulas, thin and Bold Maths), HOME and its search with the files and without
- v210castest.py (V210CAS): CAS pages. 270 sums over all menus against SymPy and mpmath at random points (its path is found in the venv), sums that have no answer,
  the same in another order and without giac, every menu row and example, every line of a Working worked out again, the screens key by key
- v210casemutest.py (V210CAS): the same page in the emulator: times, giac's memory and stack, AC in the middle, without giac's file
- v200crashtest.py (V200CRASH): every crash the crash hunt found, once more on the memory-checked simulator (`sim/build-hunt`,
  built by the suite: gcc's address and undefined-behaviour checks), and what the screen says now on the ordinary one.
- crashhunt.py (not in run.sh): the hunt itself, one command, about 25 minutes: `python3 cgos/tests/crashhunt.py`. The tour of
  every app (crashhunt_routes.txt), then random keys that keep what reaches new code (--minutes), maths commands and Solve a
  Question entries with changed contents (--commands), damaged save files (--files). A finding is cut to its fewest keys and
  written to out/crashhunt/findings.md; exit code 1. `--keys "SIM_APP=gt | 1 EXE"` runs one list, whole report. The same --seed
  gives the same keys to each lane. Don't rebuild the simulator while it runs.
- v200realtest.py (V200REAL): what stopped CG100+ on a real calculator on 24 Dec 2026, in the emulator: memory that runs short, a loop that
  never ends (cgos/src/stall.c: the message after 20 s, AC, the record), a computer on the cable that sends a request twice. Needs the
  emulator's USB host (the branch its docstring names; CG_REAL_EMU). A minute. `CG_REAL_G3A=..` runs it on another build
- v200keyreptest.py (V200CATBACK): a key that types, held, goes on typing: every key, every kind of field, SHIFT and ALPHA, one undo, what must not
  repeat, + off, the setting and its file. v200catbacktest.py: the calculator's build in the emulator: BACK at every 10 ms after CATALOG in each
  animation style, HOME, AC and the next letter while the search works, every pop-up, a storage 20 times as slow, rolled and held keys. A minute
- v200stoptest.py (V200STOP): long work of every app stopped with AC at several looks (simulator, SIM_STOPAT), the answer after it,
  "Break" against the OS's frames (v200stop_ref); in cgemu with both builds the time from AC, the busy ring's moment, place and
  turning, memory after many stops. About 10 minutes; `v200stoptest.py stop ans casio` is the simulator's part, a minute
- v200g3dtest.py (V200G3D): 3D Graph: a formula read once for a grid against the evaluator (`sim --grid`), the quick picture against the full one
  (`SIM_G3QUICK=0..3`: with every point to the fewest; `e` after it: with the edges); in cgemu the first picture, held turning, the
  bar, AC, memory. A minute on an idle PC; `v200g3dtest.py grid same` is the simulator's part
- v200g3dboxtest.py (V200G3DBOX): 3D Graph with little memory: draw, back, another Z=, draw. The box and the surface are there or "Memory ERROR" is, never
  an empty box: in the simulator (`SIM_G3ROOM=BYTES`: no block over that), in cgemu after apps that leave their parts open and with the heap eaten up.
  A minute and a half; `v200g3dboxtest.py sim` is the simulator's part, `CG_G3DBOX_G3A=` tries another build
- v200g3dhwtest.py (V200G3DHW): a graph is there again however 3D Graph was left and opened: ways out and back in the simulator, those ways in cgemu with
  memory full of a pattern before the start, freed blocks full of it and the caches on, then 48 walks of random keys at random paces on slower and
  faster calculators. Half a minute. `--walk FROM TO` walks on with other seeds: the first thing to try when something is seen "only on the real
  calculator" (a minute for 300). The driver's steps for it (v200real_emu): `fill=LO-HI:PATTERN`, `poison=ADDR:PATTERN`, `CG_IPS=` instructions a second
- v200selftest.py, v200selftestemu.py (V200SELFTEST): the calculator's own test (docs/ARCHITECTURE.md, "The self-test"). The first, in the simulator (half a
  minute): every check has its screens and the same ones on somebody else's calculator, no file is touched, the page, search, the kept picture. The second
  runs the real thing in the emulator, 100 s of calculator time a run: all as expected; AC at 30 places, batteries out, a cable, no room, and the user's files byte
  for byte the same; a build with two faults in it, which it has to name; OS 02.00; a part missing. `v200selftestemu.py fault` runs one part of it
- packcoreemutest.py (V210PACK): the packed CGOS.g3a in the emulator with Casio's OS: every loader there has been starts it and HOME is the unpacked one's to the pixel; six
  made-up ways of starting it that can't work each get the page "CG100+ needs Casio Unlocked" and any key leaves it (V210CUBIN); ten damaged or cut
  off files, each with its message, AC, and the good one after it; how much later HOME comes; Casio's apps opened while HOME waits, and keys in the middle of that
- v210newcoretest.py (V210NEWCORE): CGOS.g3a replaced while CG100+ runs, in a USB Flash session on Casio's OS: a new build starts by itself, the same one says nothing, a cut off,
  damaged or missing one is said and not started, a part of another build alone; the words in all six languages (the simulator)
- v210keystest.py (V210KEYS): System > CG100+ > Shortcut Keys in the simulator: the page in six languages, CUKEYS.BIN and the settings file, SHIFT HOME and ALPHA HOME out of
  every app, popup and dialog, the questions for unsaved work. v210keysemutest.py: the same on Casio's OS in the emulator, with the loader and the OS image that know the keys (CU_KEYS,
  ~/dev/cu-loader-v210cubin built): each way in, each way out, 24 rounds, damaged files, older loaders and images.
- v210landtest.py (V210LAND): in a theme, the tab bars and the lit rows of the five languages, on the screens of crashhunt's routes: Casio's own colours say what is
  one bar, one tab, one row (LAND_SIM=another build's simulator)
- v210showtest.py, v210showemu.py (V210SHOW): Show Me (docs/LESSONS.md). The first, in the simulator (ten seconds): every lesson gets to its answer, in other
  countries, French, Full Screen and a theme; the words that find it; pause, steps, speed, Your Turn and its hints; the user's files. The second on the
  emulated calculator (a minute): every lesson's last screen is the simulator's, AC at 12 places, batteries out, a cable, the files byte for byte the same
- v200countrytest.py (V200COUNTRY): System > Country. Every case in the private references `ref/v200country/cases.txt`
  ("us|keys": HOME, the Catalog and its lists, the Country page and switching) is compared with the real OS's frame in
  that country (skipped without them); then the setting (an older CG100P.CFG stays on United Kingdom, a new one takes the
  OS's country), CG100+'s own cells, Recent and search in each, and, with v101emu.py's private files, a new install and a
  restart in the emulator. `SIM_COUNTRY=int|pt|uk|us`: CG100+ and the OS in that country; `SIM_OSCOUNTRY=..`: the OS only
  (`none`: an OS that is not known). Without them the simulator is on United Kingdom, as every other suite was recorded.
  The emulator suites set Casio's own Country to United Kingdom first (`v101emu.CASIO_UK`): their flash is International.
- v200animalltest.py (V200ANIMALL): every change of the screen that a key makes is animated. It plays the routes of
  `crashhunt_routes.txt`; a frame that changes more than a line at once fails, unless `ALLOWED` in it says why it may.
  `-v walk` lists every one. A new screen needs a route there and nothing else
- v200edgestest.py (V200EDGES): a row that only partly fits on a scrolled page is drawn cut, not left white. Every page of
  `v200edges_pages.txt` is scrolled to its end and back in four modes; `v200edgescan.py name -d folder` shows one page's gaps. A new
  page with a list gets a line there. `v200edges_vanilla.txt` is what the pages show with the + off
- v200cstest.py (V200CS): Computer Science (AQA 7517). Every tool against an independent Python version on random cases (seed as
  the first argument), its mistakes and sizes, and the keys of each topic's typical question from HOME
- v200carettest.py (V200CARET): the smooth typing cursor. Every line there is to type in, in every shape and theme: on each step the panel may
  differ from the screen without a cursor only in the cursor's box. Keys at full speed, held and in the middle of a glide, the jumps, the
  blinks, the Cursor page, old and damaged settings files, Start-up's and Power-off's lists. `SIM_CARET`, `SIM_BLINK`, `SIM_SHAPE`: the
  settings' numbers (Off and Casio's if not given). v200caretemutest.py: time per key and time awake in cgemu; v200caretsheets.py: the pictures
- v200disctest.py (V200DISC): Discrete (AQA 7367/3D) and the other boards' Decision. Every algorithm against another way written in the test, on
  random cases (`DISC_SEED=n` for others), every simplex tableau against the one before it, wrong input, the keys of each topic's typical
  question from HOME, the searches. Words after its name run those parts only (`v200disctest.py simplex games`)
- v110fmstatstest.py (V110FMSTATS): Further Maths statistics as a student types it, from HOME: the parts of OCR MEI Y422 June
  2023, 2024 and 2025 and Y432 June 2024 with the mark scheme's answers and method lines, the words that find each type (and
  A-level words that must list A-level rows first), wrong input, + off. `v110fmstats_check.py` works the same answers out
  with SymPy and mpmath.

## Speed (P1)

The calculator is slow and the simulator is not, so speed is measured as cost, not felt.

    python3 cgos/tests/costtest.py            cost of every key of 28 fixed key sequences (menus of every app, the graph,
                                              Trace, G-Solve, Pan, Zoom, tables, lists, HOME); FAILS when a key costs more
                                              than 15% (and 30000) over tests/costtest_baseline.txt
    python3 cgos/tests/costtest.py gt-tools   only the sequences with that word in their name
    python3 cgos/tests/costtest.py --update   write the baseline again (only after looking at the table: it should only go down)
    python3 cgos/tests/costtest.py --check    every prefix of every sequence drawn twice, normally and with SIM_SLOW=1
                                              (= everything drawn again on every key, as before P1): the frames must be the same
    python3 cgos/tests/costtest.py --fuzz 300 300 random key sequences in each of 18 starting screens, compared the same way
                                              (FUZZ_SEED=word: other sequences; SIM_FULL=1: Full Screen; COST_SIM=path: another
                                              build of the simulator, such as one made with -fsanitize=address)
    cgos/tests/slowcheck.sh                   every frame of every screen suite, normally and with SIM_SLOW=1: must be the same
    cgos/tests/keytest.sh                     src/keywait.c against lib/keys.c on a made-up keyboard

- costtest.py is a suite of run.sh since V103PERF. A key it calls SLOWER does more work than it did: find out what for. When
  the work is wanted (a new row, a new page), `--update` and say so in the report; never to make it quiet.
- v103perftest.py (V103PERF): the same question for the calculator's own build, in the emulator: ms from a key to the finished
  picture on 29 screens and the pace of a held key in 22 lists against `v103perftest.txt` (over a tenth worse fails;
  `--update` writes it), and that the quick ways of drawing icons, writing numbers and working out a graph's points give
  exactly what the plain ways give. `v103perfemu.py prof "Trace" 1` says where a key's time goes, `cmp` compares every
  picture with another build's.
- v210perftest.py (V210PERF): the same for what 2.1 brings (notes, CAS, documents, units, Practise, Show Me, numpy), with every part and all subjects'
  notes in the storage, and more than time: the least memory on each screen, ten openings that leave it as it was, a megabyte for a script after
  everything was open, how often the processor wakes when nobody presses a key, how often Casio's OS is asked. `v210perfemu.py` prints the tables
  (`prof`, `heap`, `opens`, `leak`).
- v210animmemtest.py (V210ANIMMEM): a switch that is on works, after hours of use too. Four walks in the emulated calculator (dark twice, OLED, Light; Smooth Text and all
  animations on, every part and all notes) through every app, forms, notes, numpy and typed fractions, with SHIFT AC and ON on each screen: the animations' picture is kept, the
  next arrow glides if it did before the off, the off has frames for its CRT, ON shows the same screen. At the end nothing counts as running at HOME, and no request for memory got nothing.
- v300histtest.py (V300HIST): the Catalog's History with its pins and HOME's Recent after an off, after leaving and from 2.0.2's file; a
  damaged or cut file or record is an empty list; nothing new, nothing written.
- v300heaptest.py (V300HEAP): a script's megabyte and the animations' pictures don't depend on where things lie: v210perftest's "every screen, twice" (OLED) and
  v210animmemtest's walk (Light), each after blocks of eight sizes, 1 to 32 KB, that never go. When one fails, `heapmap.py mixed oled pad=BYTES` (or `walk light`)
  writes down every request and free and shows the heap when a large one got nothing: which blocks are in use and who asked for them.
- `SIM_PANELSUM=<file>`: the simulator writes a number for each frame the panel gets, the top bar mixed in: two builds that drew the same say the same.
- The counter: `SIM_COST=1 sim/build/sim KEYS > out.ppm` prints on stderr, per key,
  `COST key instructions pixels-through-gint changed-pixels glyphs measured evals images frames copied-pixels`.
  Instructions are this PC's (perf counter): not the calculator's, but a key that takes 20 times fewer here takes far fewer
  there. costtest's cost = instructions + copied pixels. If perf is not allowed (kernel.perf_event_paranoid > 2) the
  instruction count is 0 and costtest is of no use.
- `SIM_APP=home` runs the HOME screen (src/home.c is in the simulator build now).
- homesearchtest.py (G3, extras only): CATALOG on HOME (SHIFT CATALOG too) opens Calculate's search over HOME; each
  kind of pick from HOME (command, form, form answer, "say where" row, BACK) against the same pick from Calculate,
  read with SIM_TEXTLOG / SIM_MATHLOG and frame against frame; with SIM_VANILLA=1 CATALOG does nothing on HOME.
- `SIM_SLOW=1`: no kept pictures, every key draws everything. `SIM_HASHLOG=file`: a line per run with the keys and a
  number made from the last frame (slowcheck.sh).
- Before changing a popup, a menu loop or the graph: run costtest (no SLOWER), costtest --check, costtest --fuzz 300 and
  slowcheck.sh as well as run.sh. A new menu gets a sequence in costtest.py's SEQ and its line in the baseline.
- The rules the fast paths rely on (os.h, popup.c, gt_graph.c):
  a popup's panel is white inside and covers everything its key loop draws; a popup_art hook draws only inside its own row
  (else set popup_art_whole); the screen behind a popup does not change while the popup is open, except the SHIFT/ALPHA mark
  (popup_input looks at keypad_mod); everything draw_graph's picture depends on is in graph_key().

## Explore's jobs on the Graph tab (EZ2; Explore itself, G3's src/gt_clear.c, is gone)

    python3 cgos/tests/cleartest.py [word]    28 checks (run.sh runs this): each of Explore's 23 old views is now a check
                                              of the route that does the job: Tools without Explore; a held arrow's pan
                                              (quick frames, then the exact one) ends on the frame the same number of presses
                                              gives; + and - zoom; Graph Solve's exact points; TOOLS > Show Working on a
                                              Graph Solve result (Explore's FORMAT Working); Trace; + off stays Casio's

- Simulator: a key written `RIGHT:1500` is RIGHT held 1.5 s (the press, then OS 02.20's repeats at 500 ms and every
  50 ms, cursor keys only; key_held_ms() says how long at each; let go, the next key_wait_timeout times out once);
  `RIGHT:1500+` at the end of a script is still held there. `SIM_DEG=1` degrees; `SIM_VARS=A=2,B=0.5` letters' values.
- The quick frame relies on y_curve's samples being every third column from CX0 and a pan step a multiple of 36:
  the columns still on the screen keep their values. Change either: cleartest's pan checks must still say ok.

## Command tokens (TOK1)

CG100+'s own commands (every row of Catalog > Algebra and Catalog > Calculus: expand(, solve(, statpts( ...) are one token
each, like the OS's sin( and GCD(: the Catalog item itself is the token (CAT_TOK_FN + item, catalog.c), so there is one
table (catalog_data.h, from tools/mkcatalog.py's ALGEBRA) and a new command needs nothing more than its row there. A pick
types name() with the cursor inside, as the OS's Catalog does for its own functions. The letter form (expand( as
separate characters, as builds before TOK1 typed it) gives the same text to the evaluator and still works.

    python3 cgos/tests/toktest.py            every command: picked whole, LEFT/RIGHT cross it in one step, DEL takes it whole;
                                             a sample typed and answered against tok_frames/ (Calculate and Graph&Table);
                                             the letter form through sim --cas (toktest_expected.txt)
    python3 cgos/tests/toktest.py --update   write the frames and answers again (look at them first)
    python3 cgos/tests/uxtest.py             UX1: the hint bar for every command and argument, arguments typed as (x,y) / [ ] / Vct A /
                                             side by side, Argument ERROR texts (uxtest_expected.txt), the SHIFT CATALOG search; frames in ux_frames/
    python3 cgos/tests/uxtest.py --update    write the frames and texts again (look at them first)
    python3 cgos/tests/searchtest.py         G3a: Paper 3's words (correlation, mutually exclusive, normal, quartile, sampling,
                                             significance ...) typed from HOME find their row first, its fact or route, and the
                                             route's screen; words drawn (SIM_TEXTLOG), no frames

## UX2

    python3 cgos/tests/ux2test.py            the fraction / mixed / nth-root keys, AC's "Delete All?" and the history's edit, re-run and
                                             copy against 68 real-OS frames (ux2_ref/, index.json = frame, keys; extras off); the
                                             extras' screens (EXE solves, Graph Solve exact row, Help, Equation type) against ux2_frames/
    python3 cgos/tests/ux2test.py --update   write ux2_frames/ again (look at them first); ux2_ref/ is never written

- AC on an empty line with history asks "Delete All?" (as the OS does): a key script that used AC to empty the history
  presses `AC OK`.
- `1 FRAC 2` types ½ (the value before the key is the numerator); the old order `FRAC 1 DOWN 2` still works.

## CQ1: the CAS on ordinary A-level questions

    ~/dev/cg100/venv/bin/python3 cgos/tests/cqtest.py            367 commands through sim --cas (so through cas_line, as Calculate runs
                                             them): what the screen shows, the answer in SymPy syntax and the Working, against
                                             cqtest_expected.txt; and every answer checked by value against SymPy (roots by sign
                                             changes, inequalities at 4000 points, derivatives and integrals at random points,
                                             definite integrals against Simpson's rule). Without SymPy (python3, as run.sh runs
                                             it) only the golden comparison runs.
    ~/dev/cg100/venv/bin/python3 cgos/tests/cqtest.py --update   write the golden file again; refused while SymPy calls an answer wrong
    ~/dev/cg100/venv/bin/python3 cgos/tests/cqsweep.py [file] [-v]   the sweep alone: WRONG / REFUSED / UNCHECKED lines and a count
                                             (cqsweep_cases.txt, 298 inputs; -v prints every answer to read the forms)

- A case line is a command as typed (`INF` = the infinity glyph 7F 53; `deg: ` in front = Degrees).
- `SIM_CASTEXT=1 sim/build/sim --cas "cmd(...)"` prints the answer in SymPy syntax on stderr as `    = text` (after the
  line the screen shows, before the Working lines of SIM_WORK=1).
- solve( with the unknown inside sin/cos/tan (and no other letter) is trigsolve( over one turn from 0 in the angle unit;
  cas_solve itself is unchanged (principal value), because the Formula Solver and the K2 tools rely on it.

## HIST1: Calculate's history

- calctest.py also replays `tests/hist1_ref/` (index.json: path, frame, keys; 97 frames taken from the real OS on 1 Dec 2026):
  Prime Factorization, the cursor after an error (a 9 typed after BACK shows where it is), automatic Ans, SHIFT + cursor
  keys, BACK on the input line, bracket colours. Groups `hist1-*` in its output; `python3 calctest.py hist1` runs them alone
  with the value tests (two key sequences that must end on the same screen: re-running dependent lines and so on).
- vartest.py: the history record of CG100P.VAR (tag 7): saved on leaving, shown again after a fresh start, edited and run
  again after it, a matrix answer worked out again, damaged records (7 named ones and 200 mangled: no crash).
- The history is in the file now: a key script that restarts with a store and presses AC first meets "Delete All?".
- A frame from the emulator can miss the blinking cursor: take two, 500 ms apart (`shot=a.png wait=500 shot=b.png`).

## LST1: lists in Calculate

    python3 cgos/tests/listtest.py [N] [seed] [-v]   values through sim --eval (every function of Catalog > Statistics, N random
                                             list expressions against Python, SolveN's list against numpy's roots), 43 real-OS
                                             frames (list_ref/, index.json = frame, what, keys, allowed pixels) and the shared
                                             store (a list stored in Calculate is in Statistics' List Editor, and the reverse)

- The frames were taken with the emulator in the US region (Catalog > Statistics is key 8 there); index.json holds the
  simulator's UK keys (CATALOG, 12 DOWN, OK). A negative allowance compares by shape, up to that many rows up or down.
- In sim --eval a list is typed as the Catalog types it: `{1,2,3}`, `List1` or `List 1`, `ListAns`, `List1[2]`, `?List1`
  (the delta), `StdDev_?(`, `Variance_?^2(`, `List>Mat(`, `Mat>List(`. An answer of more than 20 elements prints as
  `List Result`: read it with `ListAns[k]`, `Dim(ListAns)` or `Sum(`.
- fntest's SolveN / FMin / FMax cases and the counted random functions now answer lists: fntest reads the first element.

## UX3: wrong answers and honest errors

- cqtest runs `sim --cas` with SIM_REASON=1: an ERROR line in cqtest_expected.txt carries its reason. A case line may start
  with `abi: ` (Complex Mode a+bi, `SIM_ABI=1`): its roots are checked by SymPy (each makes lhs-rhs 0, one per degree).
- `sim --cas` prints `    note: ...` for the line Calculate shows under a result ("+2 complex roots (Complex Mode: a+bi)").
- cqsweep's root check makes a scanned root exact (nsimplify with pi) and drops it where the equation has no value
  (sin 360 deg is 0: cosec 360 is not a root); a scanned stationary point must survive Newton (e^-35 is not a root).
- ux2_ref/ux3-shiftexe.png: the real OS (emulator, 1 Dec 2026) shows 0 for SHIFT EXE on `5^(x-2)=71570`; only the result
  row is compared (the typed line's spacing after the exponent is 1 px apart, math2d).


## SAVE1: what a student typed is kept

- CG100P.VAR is version 2: every number little-endian (a calculator file and a simulator file are the same); version 1
  files (main before SAVE1, this machine's order) still load. New records: T_APP (8, one per app: Equation, its Solver,
  Recursion, Distribution, Num Ineq, Statistics and its test forms, the Formula Solver, Free Body; packed with vars.h's
  vp_* / vr_*), T_EXACT (9, the exact form of a stored list, matrix or vector) and T_SYMANS (10, a symbolic Ans).
- Saved when an app is left (main.c), and on the calculator after 1.5 s without a key following a burst of keys
  (keywait.c, calculator only); a save writes the file only if its checksum moved. In the simulator the key `IDLE` is
  that pause.
- An app now opens where it was left (tab, cell, values), as the real OS does: a key script that uses SIM_STORE meets the
  state of the last run in that store. Use a fresh folder per script.
- vartest.py: "kept:" (each app typed, left, started again: the same screen pixel for pixel), exact values, main's file
  (save1_main.var), saving on a pause and not without a change, damaged state records, the file cut at every 64th byte,
  200 mangled files. `vartest.py --asan` builds a simulator with -fsanitize=address,undefined for the damaged-file runs
  (or SAN_SIM=path). save1_ref/: the real OS's frames of an app left and opened again.


## STW1: statistics sentences (extras only)

    python3 cgos/tests/notestest.py [word] [-v]   every list of src/x_statnotes.c (Distribution > Tools > Conditions, a test's
                                             Results > Tools > Assumptions, calculation Results > Tools > Comment, List Editor >
                                             Tools > Sampling, Hypothesis Test form > Tools > Which Test?) read as text with
                                             SIM_TEXTLOG=1 (the Working viewer's WORKQ / WORK rows and its title) against
                                             notestest_expected.txt; and each new Tools row: there with the extras, gone with
                                             SIM_VANILLA=1
    python3 cgos/tests/notestest.py --update     write the golden file again (check each new line against its mark scheme first)

- A case with a 'pre' part runs Statistics first in the same SIM_STORE folder, then `IDLE` (the pause that saves), so
  Distribution's Conditions sees Statistics' last data (fn_stat.c's variables).
- RanInt# in the simulator starts from the same seed every run, so the random lists are repeatable.

## Further mechanics: Solve a Question's "Further: ..." mechanics types

    python3 cgos/tests/v110fmmechtest.py [word]    the keys of parts of real MEI mechanics papers (Y421, Y431), typed from
                                             HOME, against the mark scheme's answers and lines; the search words that find
                                             each type; A-level first where both match; messages for values that can't be;
                                             nothing of it with SIM_VANILLA=1
    <venv with sympy>/python cgos/tests/v110fmmech_check.py   the same answers worked out again with SymPy

### v200kin173 (from pull request #173, by Kin1009)

- `v200geomboxtest.py`: Geometry with the + on (V210UNCARD: Casio's own screens): the start and every list of TOOLS against the + off, pixel by pixel; the step and the size in the status bar; the measurements against sums made here. `v101geomtest.py` has the OS's frames, + off.
- `v210uncardtest.py`: Financial with the + on: its grey words cover nothing of Casio's, in six languages; Year by Year and the examples against sums made here; a forgotten row, LEFT; no tile left.
- `menunumtest.py`: a number on a full-screen menu opens its row; past the last row, with Show Option Numbers off, with the + off.
- `v200fonttest.py`: Fonts > Notes and Working: the pages that are read in three sizes, [+] [-] and TOOLS, the place kept, every theme's edges, off and without its file;
- `v200onbtest.py`: the end of the welcome tour and CG100+ Help: every setting is in the tour or in its list of why not (a new one in neither fails); what the tour changes is what System shows; who sees which page at the start.
  that menus, lists, forms and results have the same pixels with it on and off. The other suites have it off (run.sh, SIM_SMOOTHTEXT=0).
- `v200kin173test.py`: HOME behind its search; constants from the search; Question's letters; a number has EXE's animation; every calculation of
  Financial against the + off and against its Answer in Words (144 random ones); what can be typed there and in Geometry's measurement box, wrong input, BACK and AC half way.
- `v200syruptest.py`: the theme Syrup (its colours, bars and the drip, chosen and saved) and Version > TOOLS > Contributors (every name and what they did, scrolling, + off).
- `greatsagetest.py`: the theme Great Sage by Wukong (its colours, the picture behind HOME and what can be read on it, its scenes and that they end, its own start-up, the picker).
- `ref_index.py`: the scraped frames for a suite. Where they can't be, the suite says "skipped N: ..." and score.py counts those neither way; where
  they belong (`ref/`, `CG_REF` or the maintainer's folder is there) a missing frame is a failure.

### v200eqfast

- `v200eqfasttest.py`: Equation rows, 150 pictures the same dot by dot as before they were made quick (`v200eqfast_ref.txt`); an arrow's quick picture
  settles to the exact one; the loading bar on a heavy graph of each kind (never backwards, full at the end), never on a quick one.
- `v200eqfastemutest.py`: the same on the emulated calculator: milliseconds for a drawing, an arrow, a held arrow; the bar, a key and AC half way, what the
  bar costs. Words after its name run those parts only (`v200eqfastemutest.py heavy stop`).
- `v200subjsearchtest.py`: the search inside a subject (CATALOG in its lists and pages): 20 words each of `v200subjsearch_words.py`, a word that only a
  note has, nothing found, the way back, the hint and TOOLS, notes in HOME's search, what a letter costs.
- `v210formstest.py`: every form of every engine through `src/formio.h` (docs/FORMS.md) against its screen: answers, lines of Working, the words of a
  refusal, the student's values untouched. The questions of the maths, Formula Solver, Computer Science and Discrete forms are in
  `v210forms_cases.py`: **a new form needs a line there**. Usual values (`x_usual.c`) with many seeds. `--log FILE` reads what
  `FORMIO_LOG=FILE tests/run.sh lettertest ...` wrote: any suite that fills in forms, compared the same way.
- `v210numpytest.py`: numpy for the + 's Python (V210NUMPY): 631 lines (`v210numpy/cases.txt`) and 11 programs give the text the real numpy gives
  (`real.txt`, `realprograms.txt`: recorded with `--record PYTHON`, a Python that has numpy), but for the lines of `known.txt`, each looked at;
  CATALOG's words and their examples, AC, memory, no part installed, pyplot with arrays the same dot by dot as with lists. And kandinsky and ion, NumWorks' two modules.
- `v210numpyemutest.py`: the same lines on the emulated calculator, how long a 50 by 50 system and a plot of 1000 points take, AC, 100,000 numbers, a game's pace on kandinsky's screen.
- `v210practest.py`: Practise (docs/PRACTISE.md): maths questions against SymPy from their words alone (v210pract_maths.py); every way of every science question from 40 seeds against a formula of the test's own that sees only what the question
  shows (`v210pract_sci.py`: **a new question needs one there**), the judge, the screens. `v210pract_read.py` reads what `SIM_APP=practise SIM_SEEDS=n` prints.
