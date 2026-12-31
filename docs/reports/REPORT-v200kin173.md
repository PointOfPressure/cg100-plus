# V200KIN173: parts of pull request #173 in 2.0.0

Kin1009's pull request #173 is large. This job took six things from it by hand onto today's main, looked at each claim again, and left the rest.
Pictures: `docs/shots/v200kin173/` (before and after in Light, Dark and Femboy Dark; the two new themes on 24 screens each).

(31 Dec, v210uncard: Geometry and Financial show Casio's own screens again; REPORT-v210uncard.md, with the pictures of both.)

**In short:** with the + on, Geometry has a toolbox and Financial has cards, the full-screen menus have numbers, and there are two themes, Gay and Gay Dark.
With the + off nothing changed. Geometry and Financial are a part of their own now, so the core is 129,352 bytes smaller although it does more.
**Nothing here has run on a real calculator yet**, only in the simulator and, the parts, in the emulator with the real OS; the checks for one are at the end.

## What was taken, what was not

| | taken | left, or done differently | whose |
|---|---|---|---|
| 1 Geometry | the first cards, the toolbox (`geom_box.inc`), measurements and typed numbers in a strip under the drawing (the last version) | the version with a page of its own | Kin1009's; ours: a number's disc in a cut row is clipped, one key hint |
| 2 Financial | nine cards, the form with the number typed in its row at full size, the answer page, the bars (`fin_cards.inc`) | earlier versions | Kin1009's; ours: a card opened by its number has EXE's animation, the lit card and a calculation's rows glide and scroll as lists do |
| 3 Numbers on menus | Equation, Distribution, Inequality, Database, Formulae, constants, the sciences | | Kin1009's idea and code; ours: also Computer Science, Conic Graphs, Prob Sim, and long names are fitted beside the number (`menu_fit`) |
| 4 Small faults | HOME stays behind the search after CATALOG was used in an app | three that main doesn't have, below | Kin1009's |
| 5 Tests without the frames | the idea | our own `ref_index.py`: theirs would also have passed over a missing frame that is in the repository | idea Kin1009's, code ours |
| 6 Themes | Gay as it was made; Gay Dark's extras | the heart and sparkle on popups; Gay Dark has other colours, below | Kin1009's; ours: Gay Dark's page, text, bar, lit row and accent |

Item 6 was also asked for in the inbox note of 24 Dec 11:13; it is done as written there (the names, the end of the list, saved themes keep their number).

**Not needed (checked on main as it was):** physical constants are found in HOME's search and open where the constants are; Question's list takes letters
without ALPHA; the x-th root of a one-line field has its sign (`v110keystest`, 1484 of 1484 against the OS). The first two have a test now.

**Not taken, as decided before:** the .CGU updater, the password and lock, eActivity, their System Manager, Python and eActivity packs, changes to the build
and to `noexamtest.py`, lowered baselines.

## How it is built

- **Where the new code goes.** In the core it would have cost every user RAM for two apps opened now and then. Three ways: all of it in the core; only the new
  cards in a part; both apps whole in a part. The last: the cards and the apps share their state, and the core gets smaller. `CGAPPS.CGP`, "Geometry, Financial".
  Without the file the apps say that it isn't installed, also with the + off, and Financial's rows are in no search.
- **Gay Dark.** As it came it was 22 from Midnight in our measure of how different two themes are (40 is the least), once its bar was dark enough for grey text.
  A mint accent mended that but the accent is also the graphs' Blue, and it was then too near their Green. Now: a deep green page, mint text,
  a blue accent, violet lit rows: 40.4 from the nearest theme, graph colours 35 apart, and its colour-blind-safe set made for it.
- **The numbers are the core's.** At first the code that draws a menu's number was in the apps' part too: Database and the sciences opened that file for their
  numbers and would have had none without it. `latetest` found it (its score was above the baseline all the same, so read the failed lines, not only the score).
  `partstest` looks for it on the emulated calculator now.
- **What is lit is said to the animations.** The slow suites found that the cards changed at once where Financial's old list had glided, and that a menu's number
  stood on the pixel by which a scroll knows the selector: Distribution's menu had stopped scrolling. `card_frame` names the lit card now (`anim_card`), a
  long calculation scrolls over its bar of keys, and `v200animtest` checks both. Geometry's boxes of values still change at once: the lit one is wider.
- **The typing cursor** is main's new one (v200caret) in the cards' fields, the dates and Geometry's strip too: it glides, fades and takes its shape. `v200carettest` goes to
  Geometry by the toolbox now and looks at two of Financial's fields.
- **A digit in a menu used to do nothing**, so nothing that was typed before is lost. Menus where a digit types something have no numbers.

## Checked

- **Femboy and Femboy Dark:** 22 screens each, main's build against this one: every pixel the same (screens with new numbers or cards left out).
- **+ off:** Geometry's and Financial's frames from the real OS are at their baselines (`v101geomtest` 735 of 789, `v1fintest`'s frames as before).
- **Results as before:** 144 random calculations over every Solve for of seven of Financial's nine pages, typed in the cards and typed with the + off: the same
  answer, or the same error. Cash Flow and Bonds have fixed cases in `v1fintest`. A length typed in Geometry's strip: 20 inputs, same length or same message as the + off.
- **Wrong input, BACK, AC and HOME half way:** the value stays as it was, in both apps.
- **The search fault is real:** `v200kin173test` on main's old build shows the search over a black screen.
- **Both new themes** on 24 screens each, among them GCSE, Chemistry, Biology, Physics, Computer Science, Discrete, the toolbox and the cards; text contrast on every
  screen of the theme suites.
- **Without the real OS's frames** (a copy of the repository that can't see them, with an OS image): the suites say "skipped N" and none crashes for want of a frame. What still can't
  run there needs a build, SymPy, giac, the installer, git or notes that only the maintainer has.
- **Speed:** `costtest`, 579 keys: the same 18 are over its old baseline here and on main, none more.
- **Warnings:** the build of this branch has none that main's doesn't.

## Size

| bytes | main | this |
|---|---|---|
| core `CGOS.g3a` | 1,915,756 | **1,792,400** (304,752 left of 2 MiB) |
| `CGAPPS.CGP` | | 138,956 |
| the other six parts | 2,430,928 | 2,431,032 |
| all | 4,346,684 | 4,362,388 (+15,704) |

Main is the one with v200notefind in it, which this branch has too.

## Tests

New: `v200geomboxtest` 161, `menunumtest` 147 (both Kin1009's, extended), `v200kin173test` 225. More checks in `noparttest`, `partstest`, `partsgiactest`, `latetest`,
`v1fintest`, `v110geomtest`, `v110conictest`, `v200animtest`, `v200carettest` and the theme suites. Frames of our own screens that got numbers were recorded again: with the numbers switched off the old frames
still match. No baseline went down.

Branches in other repositories: none.

## On a calculator (also in the maintainer's list)

- copy `CGOS.g3a` with `CGAPPS.CGP`: Geometry and Financial open; without `CGAPPS.CGP` they say it isn't installed
- Geometry's pointer and the drag are as quick as before with the grid and the bar of keys
- Financial: the small names on the cards can be read at arm's length
- Gay and Gay Dark on the real screen: grey text and the lit row can be read
