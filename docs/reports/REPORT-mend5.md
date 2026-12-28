# REPORT mend5: v210glideemutest on main

**It failed on `5eefbaba2` (17 of 18) and still on today's main; it passes now, 20 of 20. Only the test changed, nothing in CG100+. The landing (search finds GCSE Maths' tools)
did nothing wrong.**

## What failed and why

"Light, held: 24 frames both ways, none more than 8 ms later": DOWN is held in a list of long names and in one of short names, and the frames were compared by
their number. On the way down the long names are at most 2.2 ms behind, as ever. At the last row the selector slows down onto it, in steps of about 22 ms, and
after that the list is only drawn again as it stands, while DOWN is still held. That last glide has four steps or five, depending on less than a millisecond:

| Build | the last row's frame, long names | steps | frames, short and long |
|---|---|---|---|
| before the landing | 1364.8 ms | 4 | 24 and 24 |
| main | 1365.2 ms | 5 | 24 and 22 |
| main with the old catalog.c | 1365 ms | 5 | 24 and 22 |

The last line shows that it isn't the search's code: today's main without it fails too. The 0.4 ms comes from where the code lies. A step more, and frame 20 of one list
was compared with another frame of the other: "71.8 ms late", with nothing moving on the screen.

## What the test does now

- Every frame up to the last row, 19 of them, is compared as before, with the same limit of 8 ms.
- New, in both themes: the last row is reached both ways, and its glide is at most a step longer with long names (31 ms; it is 25 ms on main).
- It passes on main and on the commit before the landing. Baseline 18 to 20.
- Not looked at any more: how many times the list is drawn again while DOWN is held at its end.

## Why the landing wasn't stopped

It changed only `catalog.c`, which this suite doesn't use. Listing it would not have helped with the next file that moves the code, so it isn't listed. `groups.txt` now has
`menuanim.*` (the held selector's glide) and `popup.c` (the list itself) for this suite: a real change to what it measures was not picked before.

Checked in the emulator only; nothing here has run on a real calculator. There were no inbox notes.
