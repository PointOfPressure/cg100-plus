# v200menunum: numbers beside the rows of full-screen menus

A setting, off unless switched on. Off, the menus are as they were before the numbers came. On, the numbers are Casio's own, where Casio puts them, and go on with letters.

**To decide: the size of the names.** With the numbers off a list goes back to the letters it had before the numbers. So Chemistry's list, for one, is in large
letters again while other subjects' are in small ones. v200ux had made them all small ("One letter size in every subject's lists"). The brief for this job said the names' font
goes back too, so it did. To have them all small again, `menu_fit()` in popup.c returns `OSF_MENU` always: one line.

- **Nothing here has run on a real calculator.** It was looked at in the simulator, and Casio's own lists in the emulator.
- Tests: `menunumtest`, 608 checks (it had 147). `v200hometiletest` 127 (115): the gliding selector in lists with numbers.
- One picture went to the private channel before landing. No answer was waited for.
- No notes came in the inbox. No branch in another repository. No change in `lib/`.

![](../shots/v200menunum/menu-numbers.png)

From the left: one of Casio's lists, the menu before this job, numbers off, numbers on. Casio's lists in the pictures are drawn by the simulator, whose lists are checked against the real OS.

## 1. A switch of their own

- **Was:** with the + on every full-screen menu had numbers, and nothing turned them off. They came with pull request #173 (job v200kin173).
- **Now:** System > CG100+ > Menu Numbers, Off. A settings file from before starts Off too. HOME's search finds it by "numbers" and "menu numbers". Casio's Show Option Numbers
  is for pop-ups only, as on Casio's OS.
- Off, a digit does in a menu what it did before the numbers.
- **Checked** against a build from just before the numbers. 82 of 87 screens of Equation, Distribution, Inequality, Formulae, the constants, Conic Graphs and Prob Sim are the
  same, pixel for pixel, and so are all 22 of Biology and Computer Science. The other five are Database's own menu: its subjects have moved to HOME since, so its scroll bar
  is longer. Chemistry's and Physics's lists could not be compared that way, because the old build's search opens another screen.
- 32 recorded pictures of other suites are the ones from before the numbers again, unchanged. 11 of Database's menu were recorded again, because of that scroll bar.

## 2. Casio's badge, in Casio's place

- **Was:** the number stood tight at the left edge and close to the name, and not in the middle of its row.
- **Now:** measured from Casio's pop-up lists. The disc is 18 by 18, 12 pixels from the row's end and 6 before the text, in the middle of the row's height. Every name in a menu starts
  at the same column, also in rows without a label. A row cut by the screen's edge shows its badge cut there too.
- Colours, lit and unlit, are those of Casio's list in the same theme.
- **Checked** in every menu, in Light, Dark and Femboy Dark: the badge pixel for pixel against the one in Casio's Variable list.

![](../shots/v200menunum/light.png)
![](../shots/v200menunum/dark.png)
![](../shots/v200menunum/femboy-dark.png)

## 3. After E come F, G and on to Z

- **Was:** labels stopped at the 15th row, E. GCSE Maths has more rows than that.
- **Now:** 1 to 9, 0, then A to Z: 36 rows. A row after those has no label and the same column. ALPHA and the letter's key opens the row. A to L also work without ALPHA, as in
  Casio's long lists; M and after need it. SHIFT and a key opens nothing.
- **Pop-up lists too.** Casio's own lists of 19, 21 and 29 rows were opened in the emulator: they go on with F, G and so on, and take the same keys. CG100+'s pop-ups do now as well.
- There were four tables of these badges in the code. They held the same pictures. There is one now (badges.h).

## 4. Every menu

Equation, Distribution, Inequality, Database, Formulae, the constants, Chemistry, Physics, Biology, Computer Science, Conic Graphs and Prob Sim. Geometry's toolbox and Financial's cards keep
their numbers whatever the switch says.

## 5. Animations and themes

- The gliding selector, scrolling and a list's ends were checked with the numbers on and off, on the glides' own pictures.
- All 32 themes in three menus, numbers on and off: after a move with animations the screen is the same as without them (576 of 576).
- The walk through every app's animations passes with the numbers on too (67 of 67). That run was made once by hand; in the suites it runs with them off.
- With the + off nothing changed.

## Found on the way

- System > CG100+ has one row more, so the line that explains Advanced under the last row fell off the page. It is on the page now when that row is lit.
- Tests that typed a number in a menu now use the arrows, or switch the numbers on. Four took the newest setting for the last in the file; they look for their own now. `v101settest`
  reaches the Advanced row from the end of the page, not by counting rows. `latetest` opens the numbered menus too: 2039 checks (2035).
- Speed: `costtest` gives 22 keys over its baseline, the same 22 on main. Opening an intersection in Graph & Table measured 6% more than on main. That code is not touched here, and such keys
  move by about as much whenever the program's addresses change.

## Only on a real calculator

In the list for it: how the badges read on the real screen, digit and ALPHA letter keys, the setting after an off, and an old settings file.
