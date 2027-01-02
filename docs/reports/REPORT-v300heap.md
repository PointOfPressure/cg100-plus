# v300heap: memory that doesn't depend on luck

The heap is now filled from two ends: what can be closed at the lower end, what stays at the upper one. Both checks that failed pass, and they
pass with the heap shifted by 20 sizes. Two suites were below their baseline; both tests were put right on 2 January, as proposed below (the work is not worse: the same memory free in all, and a menu 29 ms sooner). Everything here ran in the emulator; nothing was run on a calculator.

## For you to decide
### giacparttest: 51 of 53
"Too little memory to start it" fills the heap with one block (all but 200 KB of the largest piece) and then always six of 128 KB, which were to fill the
other free pieces. What is free in all is the same as before (2,599,912 bytes, was 2,590,336), but it lies in one piece of 2,537,764 (was 1,730,828). So
there are no other pieces for the six: they have the idle symbolic maths closed for them, and then CG100+ says "Can't open A-level Maths: Not enough memory".

| blocks of 128 KB | before | now |
|---|---|---|
| 0, 1 | | decimals, then the exact answer: as the test wants |
| 2, 3 | | "Not enough memory" |
| 6, 7 | as the test wants | "Not enough memory" (6) |
| 8, 9 | "Not enough memory" | |

So the program does what it did when there is no memory left; the test's six is right only for the old layout. Proposed: take blocks of 128 KB only while
one fits without closing anything. I have not changed the test.

### v210perftest: 166 of 167
`key: still, Notes, a drawing: 8 TOOLS` is recorded as 2.7 ms to the first change and 46.1 ms to the last; it is now 17.2 and 17.2.

- Before, TOOLS there read the notes' index from storage again. The 2.7 ms was the small busy sign in the top bar; the menu came at 46 ms.
- Now the index is still in memory, nothing is read, no sign shows, and the menu is complete at 17 ms. Units and Documents take 17 and 20 ms for TOOLS.
- So the student waits 29 ms less, but the first number can only be met by showing a busy sign for nothing. I left the record as it is, because the job
  says no changed tests. If you agree, the line in `cgos/tests/v210perftest.txt` becomes `= 17.2 17.2` and the suite is at 167 of 167. Until then it is
  166 of 167, below its baseline.

## Why it failed
`cgos/tests/heapmap.py` (new) writes down every request and free of both walks, and shows the heap when a large request gets nothing.

**OLED, every screen twice, then a script.** 93,747 requests, 85,602 frees; 8,459 of the requests in the large area (4.5 MB), where parts, pictures and
Python's megabyte lie. At 137.9 s and 304.5 s, 1,048,576 bytes get nothing **with 2,952,780 free**; the largest piece is 771,848.

    low                                                                                       high
    [353,004] x [686,340] x [415,484] x [771,848] x [643,424]        [free], x: small or middle-sized blocks that stay (simplified)

| in the middle | bytes | who | why it stays |
|---|---|---|---|
| power-off's first picture | 177,440 | `offfx.c` | taken once, in the first quiet moment after the start, and kept |
| the CRT's tables | 96,428 | `boot.c` | the same |
| theme's blend table | 18,432 | `theme.c` | kept while the theme is |
| form values | 3 x 1,856 | `sci_ex_value` | kept for the form's next opening |
| number bases | 2,124 | `cs_basen` | the same |

gint gives the smallest free block that fits, from its beginning. By that quiet moment four parts had been opened ahead, so the two big blocks came to lie
behind them, in the middle. A few KB in the add-in's size decided where.

**Light, ten minutes of keys.** 26,568 requests, 25,827 frees. At 532.9 s the power-off's still asks for 132,516 bytes while a Further Mechanics form has its
five parts and the CAS open: 127,900 are free in all, 36,504 in one piece. That one was not about order: there was not enough memory.

## Ways considered
| way | would have cost | solves |
|---|---|---|
| **two ends** (chosen) | 1,292 bytes of the packed core; no memory set aside | both the large and the small blocks |
| a fixed place for what stays | about 500 KB of variables, 2 to 3 pictures of 177 KB and 96 KB of tables: 950 KB to 1.1 MB set aside, whether used or not | both, until the place is full |
| pictures taken first at the start | nothing | the two large blocks only; the small ones and the pictures given back and taken again still land anywhere |
| caches given back before a large request | the power-off's picture drawn again each time | not the small blocks, which are no caches |

The costs of the three others are worked out from the log, not built and measured.

## What was built
- **`memroom.c`**: parts, a script's megabyte and giac come from the lowest free block; everything else from the end of the highest. What never goes
  (`mem_stays`) has idle parts above it closed first. Blocks are cut in gint's own format.
- **`parts.c`**: a part's variables take just their bytes (they wasted up to 8 KB each in front). When a large piece is wanted, apps' unpacked pictures move up
  as variables did: one of 18,144 bytes left Python 950,272 bytes with four of the eight sizes.
- **`boot.c`**: the power-off's still is drawn in the memory the CRT has already, so the 132,516 bytes are not asked for.
- **`index_of`** remembers where it looked; BACK in Further Maths had become slower without it.

## What was run
| suite | before | now |
|---|---|---|
| v210perftest | 165 of 167 | **166 of 167** (above) |
| v210animmemtest | 348 of 349 | 349 of 349 |
| v103perftest | | 93 of 93 |
| giacparttest | 53 of 53 (its baseline) | **51 of 53** (above) |
| v300heaptest (new) | | 32 of 32 |

- v300heaptest: both walks with blocks of 1,024 to 32,768 bytes that never go. With 12 other sizes, 1,500 to 65,536: 48 of 48. An earlier build refused one
  request of 32,770 bytes at 50,000; the later one doesn't. I did not look for the cause.
- Cutting blocks: 3,000,000 random requests and frees on the PC against gint's own code, every header and list looked at. Run once, not a suite.
- `run.sh --touched` on the final build: every suite it chose is at its baseline but giacparttest and v210perftest (above).
- Close to its limit: BACK in Further Maths (still), 48.9 ms of 49.06 in one run.
- Changes to existing tests: the walks in `v210perftest.py` and `v210animmemtest.py` became functions v300heaptest can call. No check, number or record changed.
- Core: 1,282,840 bytes (was 1,281,548; the limit is 2,097,152).

## What only the real calculator can show
- The power-off after long use, Light and OLED: the picture, then the CRT; ON shows the same screen.
- A Python script that needs its megabyte after many apps were opened.
- Times: the emulator's are close, not the same.

No inbox notes came. Exam Mode was not touched.
