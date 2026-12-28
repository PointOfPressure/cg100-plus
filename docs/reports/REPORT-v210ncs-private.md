# v210ncs-private: the notes for A-level Computer Science (AQA 7517)

For 2.1. 97 notes in `cgos/notes/computing/`: every point of the specification (version 1.6, 31 July 2023), both papers, the project, and two general pages (command words;
how Paper 1 works). They are text in the format of `docs/NOTES.md`; no code was changed. This branch is not merged by the chain: the job v210ccs checks every line first.

**Packed: 148 KB** (CGNCS.CGP, 148,332 bytes: 253 KB of text in 103 KB, the search's index in 45 KB). 97 topics, 418 sections, 80 drawings. `v210notes` had expected 135 KB.

Pictures: [the search and the note it opens](../shots/v210ncs-private/search.png), [assembly language](../shots/v210ncs-private/assembly.png), [SQL](../shots/v210ncs-private/sql.png),
[regular expressions](../shots/v210ncs-private/regular-expressions.png), [fetch-execute, Amber](../shots/v210ncs-private/fetch-execute-amber.png),
[Dijkstra, OLED](../shots/v210ncs-private/dijkstra-oled.png), [answers covered](../shots/v210ncs-private/covered.png).

## A better path

**A fault in the drawing code, found and not mended here** (this job changes only notes): a stray line can run across a page, from the screen's top left corner, when a drawing is cut off by the
screen's edge. `ln_to8` in `cgos/src/lines.c`: a point that lies *exactly* on the edge of the drawing area, reached from outside, never sets the pen, so the next line begins at the corner. It needs
one line before the last `if`: `else if(in1 && !in0) { flush(); pen(x, y); }`. In a throwaway copy of the simulator the line was gone:
[before and after](../shots/v210ncs-private/stray-line-before-after.png) (note 4.1.2.3, its fifth screen). Graphs draw with the same code, so it could show there too; I have not seen it there. It is in v210notes' inbox.

## What was made

| Asked | What is there | How it was checked |
|---|---|---|
| The map first | 135 points, each with what a student must know and what CG100+ has; all ticked. Which small point is in which note is written at its end | against the specification |
| Every topic in order | The short answer first, then the detail, definitions, methods with a worked example, usual mistakes, links to the forms and to other notes, the words students type | each note read twice: when written, and all 97 again at the end. The second reading changed four sentences |
| Pseudo-code, assembly language | AQA's pseudo-code in the algorithms; six assembly programs | all six run in an interpreter of AQA's instructions written for this |
| Algorithms stepped through | Searches, sorts, traversals, Dijkstra, stack, circular queue, hash table, Reverse Polish, FSM, Turing machine, stack frames: a drawing with LEFT and RIGHT | every state worked out by a script; Dijkstra also by trying all paths |
| Numbers | bases, two's complement, floating point, errors, file sizes, check digits, subnets, ciphers, bit rates | scripts |
| Boolean algebra, adders | identities, De Morgan, three simplifications, both adders, flip-flop | all inputs tried |
| SQL | SELECT over several tables, INNER JOIN, INSERT, UPDATE, DELETE, CREATE TABLE | run in SQLite; the overlap of two periods with six cases |
| Functional programming | types, partial application, composition, map, filter, fold, lists | scripts |

## Three past papers, question by question

June 2025 papers 1 and 2, June 2022 paper 2: **120 question parts**. I judged each one by reading the notes beside the mark scheme, so these are my counts, not a program's.

| | Parts |
|---|---|
| Depend on that year's Skeleton Program: the notes can only give the method (0.2) | 11 |
| The other parts | 109 |
| of these, complete at the first reading | 96 |
| with a gap | 13 |
| gaps left after filling | 0 known |

What was missing, for example: how many passes a bubble sort needs at most, why MIDI files are small, the closest floating point value to a number that doesn't fit, what a composite
key makes impossible, why recursive Fibonacci is slow, the purpose of a piece of assembly code, INNER JOIN, the hardware of thin clients. The papers were used to fill the
gaps, so "0 left" says nothing about the next paper. That needs a paper nobody has looked at.

## Does the search find them?

A question's words typed into HOME's search in the simulator:

| Words from | Right note first | In the first two | Not found |
|---|---|---|---|
| the three papers above (109 searches), before the `find:` lines were improved | 88 as counted by the script; some of its expected notes were wrong | | |
| the same, after | 105 | 109 | 0 |
| **June 2024, both papers (59), not used for tuning** | **51** | **53** | **5** |
| the same, after those were mended | 57 | 58 | 0 (one is fourth) |
| 99 single terms, about ten of them misspelt | 96 | 97 | 2: one typed with a digit that the test can't type ("3NF"), one asked for the wrong note |

The line in bold is the fair one: about nine in ten.

## Checks

- `cgos/tools/notes.py check cgos/notes/computing`: nothing wrong in 97 notes, no link that leads nowhere. 38 notes have a warning that their short answer is longer than about one screen
  (1.4 to 2.8). I left them: most open with a table that is the answer.
- Every drawing was looked at in the Light theme, two in Amber and OLED, one page covered. **Not looked at**: other themes, every page as a whole.
- One calculator build: 0 errors, CGOS.g3a 2,028,232 bytes. It prints 53 compiler warnings; this branch changes no code.
- **Not run**: the suites, the emulator, a real calculator (the brief asks for content only).

## What isn't certain

Seven points are in a private list for the job that checks: commitment ordering (the specification only names it), which way round a laser printer's charge works, constant speed of optical
disks, the range of client ports, Paper 1's advised times, the 2025 change to data protection law, DIV and MOD of negative numbers (left out).

## Notes from others

There was no inbox for this job. Two notes were sent to v210notes (code blocks, bars over an expression, arrows, form names with brackets): all are in its format now. Two more are there since today:
the stray line above, and that a definition in a search row shows its "::".

Other repositories: none touched. For Criftal: nothing.
