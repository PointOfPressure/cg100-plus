# v210pack: CG100+ takes 1 MB less

For 2.1. 1.1 MB less for everything there is, 0.45 MB without giac and the languages. Everything but giac and the languages now fits a calculator without the 15 MB unlock, with 205 KB left; it was 247 KB too much.
HOME comes 4 to 14 ms later (0.15 s was the limit for doing it at all), and sooner than before where storage is slow.
**Nothing here has run on a real calculator**: all times are the emulated one's (45 million instructions a second, no caches, storage at its own speed unless said).

| | before | now |
|---|---|---|
| `CGOS.g3a`, the core | 2,086,072 | **1,203,708** |
| free under the core's limit of 2,097,152, for its code | 11,080 | **688,844** |
| everything but giac and languages | 4,965,152 | **4,513,880** |
| a language | 636,208 to 658,164 | **501,700 to 513,488** |
| from the start to HOME waiting for a key | 351 to 354 ms | 355 to 365 ms |
| the same, storage as slow as was measured on a calculator | 1,116 to 1,122 ms | **1,012 to 1,014 ms** |

"Before" is `main` of 27 Dec, 15:03. "Now" has the later work of `main` in it too (Shortcut Keys, the notes' formulas, Great Sage, GCSE sciences). The times compare the same build unpacked and packed;
against the core of before, which had Casio's apps in it, the first picture on slow storage comes 0.5 s sooner (1,836 to 1,314 ms).

![HOME of the unpacked core, and of the packed one](../shots/v210pack/home.png)

## 1. Storage: the core is packed

**What was wrong.** The core was the largest file and the only one that wasn't packed.

**The ways compared**, written down before building (`cgos/stub/README.md` has the table): a small program in the file that unpacks the rest; the loader unpacks; pages
unpacked at their first use; a small core that opens the rest as a part. The first was taken: nobody has to renew their loader, what runs is the same image byte for byte, and
damage is seen before anything has started.

**What changed.** `build.sh` puts a stub of 9 KB in front of the core in blocks of 64 KB, each with a sum. The stub unpacks them to where the loader would have put the unpacked
file, corrects the loader's page table, and starts it. The core can't tell.

**The format** decides the time. The parts' own format made HOME 369 ms later: too much. One made of 16-bit words, which the calculator unpacks four times as fast, is 13 % larger and
costs 14 ms at most. That is the one in use (`lib/host/lzwords.c`, `cgos/stub/unlzw.S`).

| what was asked | answer |
|---|---|
| which loaders | six start it: 0.5.15 with and without flash, 1.0.0, 1.0.3, 2.0.0, and gint-cu's |
| a copy that was cut off, a damaged file | a message, AC goes back; ten kinds of damage tried, no crash. The core is never started from one |
| update check, version | the marks are plain text in the first 16 KB, as before; `cgplus.json` and `parts.json` have the packed file's size and sum |
| icon and name | the header is the same but for its lengths and sums |

![The message](../shots/v210pack/damaged.png)

**A bug this would have made, and its fix.** After each USB Flash session CG100+ would have said that it was updated: it compared the file with what runs at the unpacked place. It looks at the
marks now (`usblink.c`).

## 2. The core: 689 KB free

**What was wrong.** 11 KB were free. All of Casio's apps were in memory all the time, open or not.

**What changed.**

- Casio's apps but Calculate, Memory and System are a part, `CGCASIO.CGP` (550 KB, six blocks). It is required: every installer sends it.
- MicroPython 1.9.4, which only runs with the + off, left `CGPYTHON.CGP` (215 to 137 KB). The calculator has no switch for the +, so its file is only made for the tests, in no installer's list.
- Tables that were there twice are there once (the elements, lent to who needs them: `elements.c`, `lent.c`); pictures of Prob Sim and of the busy sign went where they are used.
- No feature left. The core is 1,408,308 bytes unpacked. (42 KB of what it lost is the subjects' forms, `CGFORMS.CGP`, which came with `main`.)

**As fast as before.** While HOME waits and no key has come for 0.4 s, it opens the apps' blocks one by one (`parts_ahead`); all are open 0.7 s after HOME. Then an app's first opening takes as long as when it was in
the core. All 21 icons were measured, first and second opening: 2 ms more at most.

| first / second opening, ms | before | now |
|---|---|---|
| Equation | 12 / 11 | 14 / 11 |
| Statistics | 8 / 8 | 9 / 8 |
| Graph&Table | 10 / 10 | 12 / 11 |
| Conic Graphs | 50 / 50 | 51 / 50 |
| 3D Graph | 73 / 73 | 74 / 73 |
| Spreadsheet | 11 / 9 | 12 / 9 |

Whoever is quicker than that waits for the one block, 10 to 60 ms. A key pressed while a block opens is not lost (tried every 40 to 80 ms from 0.7 to 1.5 s). When memory is short the blocks are closed like any other part's.

**A crash found on the way, on `main` too.** When an app is left, its state is packed by a function called by its address. No stub counts such a call, so with little memory its part could be closed while it
ran: an illegal instruction, CG100+ stops. Financial and Geometry could do it already. Such calls go through `part_run()` now.

**A rule of the processor that was not kept, on `main` too.** After a write to the TLB's arrays the SH-4A asks for an `icbi` before the next address that goes through it. Opening and closing a part
had none (`lib/codemap.S`). The strict emulator says so now that 3D Graph is in a part (`v200g3dhwtest`); no fault was ever seen from it. One instruction.

**What takes the room now**: the 40 largest, in bytes.

| bytes | | name | bytes | | name |
|---|---|---|---|---|---|
| 21,883 | table or picture | `offhook_z` (offhook_bin.c) | 4,116 | code | `eq_poly` (eqroots.c) |
| 11,166 | table or picture | `namefont_z` (namefont.c) | 4,096 | table or picture | `tbl` |
| 10,960 | code | `evaluate` (calc.c) | 4,052 | code | `search_fill` |
| 10,188 | code | `calc_run` (calc.c) | 4,000 | code | `sn_comment` |
| 8,792 | code | `catalog_search` | 3,980 | code | `sn_dist_page` |
| 8,500 | code | `anim_frame` (menuanim.c) | 3,908 | code | `draw_screen` (calc.c) |
| 7,518 | table or picture | `conic_z` (conic_art.c) | 3,784 | code | `lgamma_r` |
| 7,112 | code | `primary` (eval.c) | 3,692 | code | `powl` |
| 7,016 | code | `memory_run` (memory.c) | 3,692 | code | `pow` |
| 6,817 | table or picture | `lz_home_sel` (packed_assets.c) | 3,448 | table or picture | `lz_ps_icons` (packed_assets.c) |
| 6,736 | table or picture | `char_map` (chars_map.h) | 3,436 | code | `v_pow` (eval.c) |
| 6,145 | table or picture | `sheets_z` (sheets_packed.c) | 3,292 | code | `fits_find` (fits.c) |
| 5,652 | code | `draw_expr` (math2d.c) | 3,174 | table or picture | `own_bits` (chars_own.h) |
| 5,496 | table or picture | `powers_ten` (powers_ten_round64.h) | 3,123 | table or picture | `names` (casnames.c) |
| 5,480 | code | `home_run` (home.c) | 3,059 | table or picture | `lz_home_u0` (packed_assets.c) |
| 4,836 | code | `draw_rows` (popup.c) | 3,024 | code | `python_run` (python.c) |
| 4,360 | code | `__kernel_rem_pio2` | 3,024 | code | `ev_line` (eval.c) |
| 4,324 | code | `fn_apply` (eval.c) | 3,008 | code | `operand` (cudb.c) |
| 4,298 | code | `squash_row` | 2,984 | code | `theme_row` |
| 4,196 | code | `theme_page_at` (sysapp.c) | 2,980 | code | `solve_n_scan` (fn_solve.c) |

The largest is what CG100+ gives the OS to run at an off; it is only read when a setting of the off changes. By file: `eval.c` and `calc.c` 63 KB each, the packed pictures 57, `cudb.c` 38, `math2d.c` 28.
Next, if it is ever needed: that one (22 KB), what `cudb.c` has left in the core, and Memory's screens. Not now: with 689 KB free they would only cost an opening.

## 3. Languages: a fifth smaller

**What was wrong.** Each 4 KB block was packed alone, so words common to all of them were in each.

**What changed.** 16 KB of common words are kept once in front of every block, and the index went from 205 to 163 KB. Tried on French, blocks only:

| shared words | none | 4 KB | 8 KB | **16 KB** | 32 KB |
|---|---|---|---|---|---|
| bytes | 453,278 | 384,935 | 366,936 | **348,824** | 333,985 |

32 KB saves 15 KB more and takes 16 KB more memory all the time, so 16. A look-up costs 0.97 to 1.00 of what it did (instructions, French and Spanish: search letters, settings, the question list).
The mark is `CGLANG_2` now: an update has to send the language too.

## Every file

| file | what | before | now |
|---|---|---|---|
| `CGOS.g3a` | the core | 2,086,072 | 1,203,708 |
| `CGFORMS.CGP` | Subject Forms | in the core | 41,872 |
| `CGPYTHON.CGP` | Python | 215,324 | 136,888 |
| `CGNUMPY.CGP` | Python: numpy | 45,176 | 45,160 |
| `CGMATHS.CGP` | A-level Maths | 1,006,132 | 990,436 |
| `CGFURTH.CGP` | Further Maths | 471,608 | 409,804 |
| `CGBIO.CGP` | Biology | 45,080 | 45,112 |
| `CGCHEM.CGP` | Chemistry | 65,896 | 67,948 |
| `CGPHYS.CGP` | Physics | 74,328 | 74,320 |
| `CGGCSE.CGP` | GCSE Maths | 229,440 | 229,480 |
| `CGCS.CGP` | Computer Science | 105,096 | 103,396 |
| `CGDISC.CGP` | Discrete | 95,196 | 93,516 |
| `CGAPPS.CGP` | Geometry, Financial | 127,508 | 127,508 |
| `CGUNITS.CGP` | Units | 21,248 | 20,984 |
| `CGDIFF.CGP` | Slope Field | 34,408 | 34,444 |
| `CGFONT.CGP` | Smooth Text | 127,140 | 127,148 |
| `CGTEST.CGP` | Self-test | 15,432 | 15,448 |
| `CGPRACT.CGP` | Practise | 30,492 | 30,424 |
| `CGSHOW.CGP` | Show Me | 19,304 | 19,292 |
| `CGDOCS.CGP` | Documents | 49,580 | 48,812 |
| `CGCAS.CGP` | CAS (experimental) | 100,692 | 97,824 |
| `CGCASIO.CGP` | Casio's apps | in the core | 550,356 |
| `CGGIAC.CGP` | giac | 3,134,688 | 3,134,688 |
| `CGLANGFR.CGP` | French | 658,164 | 513,488 |
| `CGLANGES.CGP` | Spanish | 646,760 | 506,028 |
| `CGLANGPT.CGP` | Portuguese | 644,956 | 504,744 |
| `CGLANGIT.CGP` | Italian | 641,524 | 503,916 |
| `CGLANGNL.CGP` | Dutch | 636,208 | 501,700 |

| free of 4,718,592 (a calculator without the unlock) | before | now |
|---|---|---|
| the core alone (now with `CGCASIO` and `CGFORMS`, which it needs) | 2,632,520 | 2,922,656 |
| A-level Maths and the three sciences | 1,441,084 | **1,744,840** |
| the same in French | 782,920 | 1,231,352 |
| all that is ticked by itself | 96,288 too much | **351,348** |
| everything but giac and languages | 246,560 too much | **204,712** |
| everything but giac, in French | 904,724 too much | 308,776 too much |

(Differences of the other files are mostly `main`'s own work of these days.)

So one limit stays: everything **and** a language is more than such a calculator holds; without Further Maths it fits. Everything there is, giac and five languages, is 10,178,444 (it was 11,327,452), for the 15 MB unlock.
Files of the person's own and the loader come on top.

## For installers

Send every part that `parts.json` calls required (`CGCASIO.CGP` and `CGFORMS.CGP` are new), and the language with the update. A core without `CGCASIO.CGP` says that Graph&Table isn't installed. `docs/PARTS-FORMAT.md` has it.

## How it was checked

- New: `packcoretest` (45 checks: the stub's unpacker instruction by instruction, each block's sum, what others read in the file; also on GitHub) and `packcoreemutest` (68: loaders, damage, time, opening ahead, keys during it).
- The unpacked bytes are the linked core's, every one.
- Changed, because they looked at the file where the running code is: `v200selftestemu`, `v200usbtest`, `v210usbscreensemutest`, `v200realtest`, `v210newcoretest`, `partstest`, `v103perfemu`, `v200powertest`,
  `v101crashtest`. They ask the same as before.
  `giacparttest`, `v200g3dboxtest`, `v201cachetest` fill the memory: they close the apps that HOME opened ahead first, for those give theirs back. `v103perftest`: the clock's second is not counted as a key's work when it comes
  after a key that goes on working behind its last change. `v210keysemutest` leaves out four more sectors that the OS keeps of the storage, as others are read last now.
- `v200teartest`, "pace: files, OLED full": 43 of 45 now and then, on `main` too; it depends on where the panel's scan is.

**Only a real calculator can say**: the start's time, the message and its AC, an app opened right after HOME, a USB session. They are in the list of things to try.

`lib/` changed (`codemap.S`: the barrier above, which the SDK should have too if it has that file; `lib/host/lzpack.c`, `lzwords.c`, `unlz.py`, `coldlink.py`, `cg100.cmake`, `partsjson.py`): the SDK needs them only if it is to make parts or packed add-ins. No other repository has a branch of this job.

**Release: 2.1.** HOME is at most 14 ms later in the emulator, and the apps open as fast as now.
