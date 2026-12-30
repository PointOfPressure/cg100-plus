# REPORT mend6: v210perftest on main

**It failed on `b096f4654` (145 of 147) and still on today's main; it passes now, 147 of 147. Only the test's record and `groups.txt` changed, nothing in CG100+.
Two recorded numbers are worse than before, on purpose: the memory left on Slope Field.**

## What failed and why

Both failures are the least memory there is on Slope Field, where a loss of more than 32 KB fails:

| Theme | before the landing | main | less |
|---|---|---|---|
| no animations | 822.5 KB | 781.4 KB | 41.1 KB |
| OLED | 484.6 KB | 443.5 KB | 41.1 KB |

The landing (v210wrong, 62 wrong answers mended) made the A-level maths part bigger. Comparing the object files of the two builds:

- 25.7 KB of code. The most is in `cas_ineq.c` (9.4 KB: exact inequalities), then `x_solve.c`, `cas_int.c` (integrals that are not defined), `cas_trig.c` and `cas.c`.
- 1.7 KB of variables, nearly all in `x_solve.c`.
- 9.6 KB of room behind the store of expressions, so that an answer can still be written when the store is full (it used to come out wrong).
- That is 37 KB. The other 4 KB I didn't trace; blocks rounded up to whole pages are the likely reason.

Slope Field shows it all because it keeps the maths part open. On the other screens the part can be closed and counts as free: they lost 9 KB at most.
No request for memory was refused, and the leak checks pass. So the change is right and the record was out of date.

## What changed

- `v210perftest.txt`: the two Slope Field lines, 781.4 and 443.5. The limit of 32 KB, every other line, the checks and the baseline (147) are as they were.
- `groups.txt`: this suite now also runs for `cas*`, `x_solve.c` and Slope Field's own `de.c` and `de_*`. None of them was listed, so the landing wasn't stopped. A change to
  the maths engine now costs about 520 CPU seconds more at its landing.

Not covered: the forms in `x_*.h` are in the same part and make it grow too, but aren't listed, because they change in many jobs. The full run still looks at them.

Checked in the emulator only; nothing here has run on a real calculator. There were no inbox notes.
