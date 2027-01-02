# REPORT-v300hist: History and Recent stay

A member on 2.0.2 said the Catalog and "most used things" were wiped when the calculator was closed.

## What was wrong

- The Catalog's History was written to `CG100P.CAT` only when an entry was pinned. With no pin it was never written.
- That file started with the number of Catalog items, so an update that added one would have thrown History and the pins away.
- HOME's Recent list was never saved at all. (The search's recently used tools, V210FINDIT, were already saved.)

## What it does now

- Both are records in `CG100P.VAR`, beside Calculate's history. They change in memory at a pick and are written by the saves CG100+
  already has: on a pause, at an off, on leaving. Nothing new is written at a pick, and nothing at all when nothing changed.
- Entries are kept by name (where the OS has the label, or a hash of CG100+'s own text), so a renumbered Catalog keeps them.
- `CG100P.CAT` from 2.0.x is read once, through a frozen copy of 2.0.2's numbering (`cgos/src/cat_v202.h`, about 2 KB in the Catalog's
  part), and left in place. 2.0.0 to 2.0.2 number their items the same way, and so does this build.
- System > Reset > Main Memory now empties Recent too, and leaves an empty History so the old file is not taken over again.
- A cut or damaged file or record is an empty list.

The other way was to keep `CG100P.CAT` and write it from a second leave/pause/off hook. That means a second hook list and a second file
write at every off; the VAR record needs neither.

## Checked

- `cgos/tests/v300histtest.py` (38 cases, simulator with real storage): off and on, leaving, a pause, pins and unpins, 2.0.2's file with a pin,
  eight damaged files, five damaged records, a cut VAR file, Recent, reset, nothing written when nothing changed.
- The calculator build in the emulator (a one-off run, not a suite): 2.0.2's file in storage was read with its pin; a pick, SHIFT AC and ON
  kept it; after leaving CG100+ and starting it again History and Recent were there.
  [History after a restart](../shots/v300hist/restarted.png), [Recent](../shots/v300hist/recent.png).
- Not run on a real calculator.
- The simulator now writes on "Exit CG100+" as `main.c` does (`sim.c`, only with `SIM_STORE`).

## Changed elsewhere

- A pin is no longer written the moment it is made: it goes with the next pause (1.5 s), off or leave, like a pick. `catalogtest`'s "pins
  survive a restart" now has that pause in its keys.
- HOME pressed on HOME straight after a restart used to do nothing; now it opens Recent. `tailtest` and `normgttest` began their second
  run with that key, and no longer do.
- Recent's record is made without the heap: made on it, the first app opened after a start took 3 ms longer (`v103perftest`).

## Still only in memory (not built)

From reading the code, not tried one by one:

- The Graph apps' View Window.
- Which HOME icon is lit (except across an off from an app).
- What was typed into the tools of the science subjects, Computer Science and Discrete.
- Base-N's line, and Python's shell output.
