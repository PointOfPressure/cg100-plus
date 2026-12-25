# crithomefix: what a new owner found wrong on HOME, in search, in System and in the tour

A critic used CG100+ as somebody who just bought the calculator. This job plays each finding again on `main` with v200ux in it, mends what is still there, and
puts each in a test: `cgos/tests/crithomefixtest.py`. Keys start at HOME. Nothing here has run on a real calculator.

## In short

- **Every page of System, every row on them and every row of Link is found by its own name**, first, and OK opens it with that row lit. The test reads the names
  off the screens, so a new row that search does not know fails it.
- **Maths words keep their first answers**: 4,483 words, for three sets of subjects, compared before and after. What changed is listed below.
- The rest: 3D, tips that led nowhere, the tour, lists, the cable's question, a theme's name, Help, README, the scroll bar, letters that touched a line.
- With the + off, Casio's screens are as they were.

## Already right on main (v200ux)

Played again and not there any more; in the test all the same: the red triangle on tips (13), the tour that never ended with OK (4), TANGENT's first row (3),
Power Mode, Start in CG100+, Menu Animations and Animation Speed in System's own lists (8).

## The findings

Before is on the left in the pictures, now on the right.

### 1. Settings by their own names

POWER PROPERTIES gave Binomial Expansions, BATTERY LOG logcombine(), POWER OFF Binomial again, OS UPDATE compose(); WHEN PLUGGED IN and REMOTE nothing.

- System's pages, Battery Log, New Theme, Cursor, Style and Effect of Power-off, Licence, Supporters and Exact Maths are rows of search now; so are Link's
  OS Update and When plugged in.
- A setting's whole name typed puts it first; spaces and hyphens don't matter (POWEROFF, START UP). A page comes once its second word is begun (POWER PRO).
  DARK MODE, LIGHT MODE and NIGHT MODE are Theme, INITIALIZE ALL is Reset, UPDATE is OS Update.
- Left out, with the reason in the test: Shape alone stays the box plot's (CURSOR SHAPE is the setting), Level stays the hypothesis test's, Reset's rows
  Main Memory and Storage Memory open Memory, not the row that empties them.

![](../shots/crithomefix/search-power-properties.png)

![](../shots/crithomefix/search-new-theme.png)

The first answer changed for 27 of the words with A-level Maths, 34 with every subject, 23 with GCSE. The 61 common maths words in the test keep theirs. What changed
is a setting's own name (backlight, cursor, effect, large text, power off, start up, unlimited integers, version, update) or a note that gave way to what opens
(animation, ellipse, asymptote, draw, compute, excel, import, label, tangents; with Further Maths, six of its forms by their full names, relation, slide).
PROPERTIES, and SUPPORT with GCSE, list a System page only where there were just rows of subjects that are not taken.

### 2. 3D

3D and 3D GRAPH gave Calculate: a word with a figure in it was taken for a sum. They give 3D Graph. CG100+ gives System > CG100+.

![](../shots/crithomefix/search-3d.png)

### 3. Notes that open nothing came first

ANIMATION gave a note about sliders, TANGENTS one about the tangent of a graph, ELLIPSE one about Graph&Table. A note that only says where something is does not
lead a list any more when a row in it opens something and is called so. The two notes on histograms stay first: they are the answer.

### 4. The tour

OK seven times ends on HOME (v200ux). The page of subjects did not say how to change one while Next is lit: its foot says so now.

![](../shots/crithomefix/tour-subjects.png)

### 5. VERSION

OK opens the Version page, not System's list.

### 6. Large Text: the words changed, not the letters

Help said more than Large Text does. **Search, the Catalog and Settings do not follow it**: their longest rows don't fit in the large letters, so it is not small work.
Help says what gets bigger (the lists TOOLS opens, lists of choices, questions with OK and Cancel, where every row has room) and that the search, the Catalog and
the pages keep their letters. Colour-blind Safe has a line of its own.

### 7. README

"Turn the + off in Settings" is not possible. It says what the tour says: how to leave CG100+ and how to come back.

### 8. Lists open on the current choice

Two were left: the tour's Power Mode, and a subject's boards (OK OK there changed Edexcel to AQA). Casio's own (Country) stay as Casio's.

### 9. A cable put in inside an app

**The old way was meant**: v200kinfix asked on HOME only, for a cable that goes in while HOME is there, and its test held that. Whoever plugged in inside an app never
saw the question. It comes at the latest on HOME now, once. Not for a cable that was in at the start, one seen in Link, or one that is out again. A cable taken out and
put in again, both inside one app, is not noticed as new.

![](../shots/crithomefix/cable-on-home.png)

### 10. New Theme > Name

What is typed was added to "Custom 1". The old name is lit when the box opens and the first letter takes its place; an arrow or DEL keeps it, to change it.

![](../shots/crithomefix/theme-name.png)

### 11. The scroll bar in long lists

A list of hundreds had a bar of two dots. Casio's longest list (47 rows) has one of 13 rows, so no list goes under 13 now.

![](../shots/crithomefix/long-list.png)

### 12. Letters that touched

Next and Start in the tour stand clear of their box. Battery Log's 3 is clear of the title and its message is not on a dotted line. Its row in Battery Settings
has the arrow of a row that opens something.

![](../shots/crithomefix/battery-log.png)

![](../shots/crithomefix/battery-settings.png)

## Checked

- `crithomefixtest` (new, 227 checks): the names, 61 maths words, findings 2 to 13. On the build before, it fails.
- The simulator in light, OLED, Amber with Full Screen, and Femboy Dark: tour, theme name, Battery Log, the cable's box, search: looked at.
- `costtest`: the same keys as `main` are over their old cost, none by more than before.
- **Not checked on a real calculator**: the cable (a line is in the list of checks for one).

## Suites that changed, and why

- `v200kinfixtest`: "nor back on HOME after it" is now "at the latest on HOME after it, once" (9).
- `gcseboardtest`, `noparttest`, `v200subjtest`: their keys pick a board by its figure, as the list no longer opens on its first row (8).
- `v110filestest`: reads Help one screen further (6).
- `onbtest`: Fast is one row under Normal now (8); page 6 has "Change" where its dots were (4).
- `v200catbacktest`: with a slow storage, BACK straight after the first CATALOG since the start may take 130 ms, not 50, and every later one is checked at 50 as well (three
  checks more). The first search asks the OS once which parts there are. `main`'s build takes as long when it was left alone for 3 seconds first; its start in the
  test happened to have looked at the storage just before.
- Recorded again: `opt1_screens.txt` (561 of its screens: 539 differ only in the scroll bar, 22 in a list that has a new row, New Theme or Exact Maths, at its end; looked up
  key by key against the build before), `ux_frames/search-open` (the bar), the tour's pages in `gcseboard_frames` and `v110edexcel_frames` and the board list there (4, 8, 12),
  `onb_ref` (the last two pages, Power Mode's list, Help), `batlog_ref` (12).

## Not in this job

Rows cut at the bottom in Full Screen, the letter sizes in lists, missing key badges. LOW BATTERY and TURN OFF still list what they did: they are nobody's name.
No notes came while this ran. No other repository was touched. Nothing for Criftal's parts.
