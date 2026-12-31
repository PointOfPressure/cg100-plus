# One look for what isn't a form (v210lookall, for 2.1)

**What you see now**

1. Casio's screens are Casio's: letters, sizes, rows and places as on OS 02.20 with the + on; what CG100+ adds is added in the screen's own style.
2. On the Formula Solver's lists TOOLS has What Is This? for the lit row, as the subjects' lists and the forms have; EXE there opens it.
3. A new look for the search (and a "Text" page in the welcome tour) is built but switched off until you say yes: [before | after, all themes](../shots/v210lookall/daily.png).

**What is still weak**

- The science lists (Physics, Chemistry, Biology) and Computer Science's have no What Is This? yet: they have no texts to show.
- Nothing was run on a real calculator. One line for it is in the maintainer's device notes.
- The translations of the new words are mine; no native speaker has read them.
- "After" for HOME and power-off is "before": HOME is Casio's screen and stays so, power-off has no words.

## What this job did not have to do

Most of the brief had been done by the branches this one is built on: the forms' look and Casio's letters set close (v210formlook, [close.png](../shots/v210formlook/close.png)), a switch of fonts per place (v210fonts, merged here as the note of 31 Dec said; it replaces the two switches of the brief). Financial's and Geometry's tiles are v210uncard's, which is not in main yet, so they are left to it.

## Every kind of screen

[screens.png](../shots/v210lookall/screens.png) (taken before this job's changes).

| screen | whose | verdict |
|---|---|---|
| HOME, Settings, System, pop-ups, CATALOG, TOOLS | Casio's | left; + rows only |
| Equation, Distribution, Statistics, Table, Graph, Recursion, Conic, 3D, Dyna, Spreadsheet, Num Ineq, Base-N, Python, Prob Sim, Memory, errors, questions | Casio's | the same pixels with the + on and off, or the same words in the same places |
| Database: Periodic Table, Constants | Casio's | left |
| Financial, Geometry | Casio's | v210uncard |
| search, Question's list, subjects' and topics' lists, Formula Solver's lists, Formulae, My files, tour | ours | Casio's frame and lists; no line under any list |
| forms | ours | v210formlook / v210formall |

**Kept different from Casio on its own screens, for you to decide:** CATALOG's title stands further left, for "[CATALOG]: Search" beside it; added rows (Show Working, Series Sum, Induction, Computer Science's tools in Base-N's TOOLS, My files and Formulae in Database) and the scroll bars they bring; TOOLS in Equation opens the Formula Solver; graphs are drawn with thinner lines; the Question icon moves HOME's icons on by one.

## Item by item

| | was | now | checked by |
|---|---|---|---|
| Formula Solver's lists | TOOLS did nothing | What Is This? for all 24 rows; five forms and Free Body had no text and have one, in six languages | v210lookalltest `what` |
| a long What Is This? (Oblique Impact) | the end of the example was drawn below the pop-up | such a text is set closer in a taller pop-up | `what`: nothing runs out, six languages; all 150 pop-ups swept |
| the CAS app's command list | "OK: type it" under every command | only "FORMAT: type the example" (not guessable); nothing under a row that has no example | `hints` |
| Casio's screens | not checked as a whole | a test: 35 screens to the pixel, 8 more word for word | `casio` |
| search (off) | "A-level Maths  HOME" in one black line | name in Casio's letters set close, where it is grey at the right | pictures; `daily` checks it is off |
| tour "Text" page (off) | no such page | two small live forms, Casio (as it starts) and Smooth; UP, DOWN pick for all of CG100+ | pictures |

To switch the new look on: `#define NEW_DAILY 1` in `cgos/src/os.h`. Then the tour is 8 pages, so the suites that walk it need one more OK.

Cost: no drawing that happens at a key was changed with `NEW_DAILY` 0; the only new work is when TOOLS is pressed.

Notes from the inbox acted on: both (30 Dec: forms' drawing left to v210formall, Financial and Geometry to v210uncard; 31 Dec: fonts per place, from v210fonts).

## Checks

- New: `v210lookalltest` (376): the same Casio screens pixel for pixel and word for word with the + on and off on the routes above, "What Is This?" on every formula row in six languages, the hints, and the daily screens left as they were.
- Cost: with `NEW_DAILY` 0 no drawing on a key's way changed.
- Builds: cgos, giac, codemap-test and hwbig.
- Suites: `tests/run.sh --touched` on the committed tree, which run.sh notes by itself.
- Not run on a real calculator.
