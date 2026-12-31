# Fonts: one page that says whose letters stand where (v210fonts, for 2.1)

- **What it is:** System > Display Settings > Fonts. All, Menus, Top Bar, Question Pages, Notes and Working, Typing (Casio, Smooth or LaTeX), Typing Size (Normal or Small). It takes the place of Smooth Text, Smooth Notes and TeX Typing.
- **As new:** Casio's letters everywhere, Notes and Working smooth, as before. Settings saved by an older version carry over.
- **Smooth now means everywhere the row names:** HOME, menus, badges, tabs, tables, axes, the periodic table, equations that were pictures. What is left is listed below.
- **The cost:** with Casio's letters no key is slower. With everything smooth a key takes 1 to 9 ms more in the emulator, and every key while typing is on the panel in under 50 ms.
- **Not seen on a real calculator yet.**

![The page](../shots/v210fonts/fonts.png)

Under the rows, the lit one shows what it is about, in the letters chosen.

## Typing

![Typing](../shots/v210fonts/typing.png)

Smooth typing is Inter at the size of Casio's maths font, in Casio's cells: the cursor, line ends and column positions are the same, so nothing had to be laid out again. LaTeX is never switched on by another row: All says Mixed when it is on.

Small is for the lines and answers of Calculate and the CAS app. Graph&Table's functions, Recursion and the forms keep their size: their rows have a fixed height, and Small would only leave gaps.

## Everywhere

![Casio and Smooth](../shots/v210fonts/everywhere.png)

![Badges at 1x and 4x](../shots/v210fonts/badges.png)

**What still has Casio's letters with everything smooth:**

- Python's editor and shell, as asked.
- The + off: nothing of this shows, to the pixel.
- Drawings with letters in them: HOME's icons, the icons in the question lists, Prob Sim's spinner, dice and cards, the f(x) and n-gon icons in Geometry, "Auto" in the Pie Area swatch.
- The periodic table's cells: symbols 5 pixels high. Smooth letters can't be read at that size.

## How it is built

| way | verdict |
|---|---|
| each page says what it is (`FONT_PLACE`), one function answers "smooth or not" | **chosen**: a page that says nothing gets Menus for words and Typing for maths, so nothing is ever without a row |
| a setting looked at in each drawing call | about 200 places, and a new page would forget it |
| a second set of fonts under Casio's numbers | the top bar and a form on one screen couldn't differ |

docs/ARCHITECTURE.md, "Whose letters", says how a new page joins in. `SIM_CASIOLOG=1` makes the simulator log everything drawn in Casio's letters, badges and pictures too. That is how the gaps were found, and v210fontstest keeps looking.

## What was wrong on the way and is mended

- Fractions inside fractions sat too high in Small.
- "Rectángulo" ran over its card in Geometry, "Supprimer" over the menu in the theme's preview, and the number in the periodic table over the dot of "No.".
- [+] and [-] on the Notes row had stopped changing the size of the notes.
- The page's example for LaTeX in Normal had lost its ² to save height: it is back, with room of its own (the picture above is new). Only the example lacked it: a typed x² always had its ².
- The hint under Menus was cut at the edge in Casio's letters.
- Unit Circle and Exact Values follow Question Pages, not Notes and Working: as new they look as before.
- The search of the settings held 128 rows, two too few with the new ones: the last 3D Graph Settings were not found. It holds 144.
- With the OLED theme and every app opened twice, a Python script found 850 KB instead of its megabyte: a 13 KB table of letter edges lay in the middle of the room. It lies apart now.

## Time and memory

From the key to the picture in the emulator, in ms:

| | Casio | Smooth | Smooth, Small |
|---|---|---|---|
| typing after one sum | 7 to 15 | 9 to 17 | 8 to 16 |
| the quadratic formula three times on the page | 18 to 23 | 20 to 26 | 20 to 23 |
| Graph&Table's functions | 12 | 18 to 20 | the same |
| Equation, Num Ineq: the first page | 12 to 17 | 15 to 18 | the same |
| HOME, to another icon | 2 to 21 | 4 to 25 | the same |
| Tools in Statistics | 12 | 18 | the same |

**The 5 % rule:** it holds for Casio's letters and for LaTeX: none of costtest's keys costs over 5 % more than before this job. It does not hold for Smooth against the old Smooth Text: all keys together cost 6 % more, and a page that was one picture (Equation, Num Ineq) up to 23 % more, because its words are written now. Drawing the letters was made faster twice for this; the rest is the letters themselves.

**Memory:** 324 KB for all the letters in use, only while something is smooth; 1 MB in one piece is still free with every part installed. The core is 1.27 MB of its 2.

Merged with the formula sheets in the notes' page, Search on HOME and the animations' memory: the letters on the screen now count as in use there too, so they aren't the first to be closed for an animation.

## What was run

- v210fontstest (new): the page, a walk through every fourth route of the crash hunt with all smooth, each row alone, badges, every line of the LaTeX suite, Small, six languages (no word cut or over another), the + off.
- v210fontsemutest (new): the calculator's own build in the emulator, Normal and Small: time, picture as in the simulator, memory. 42 of 42.
- The same check for words that are cut, on 267 routes in six languages: nothing left but touching edges of a pixel or two.
- The translations of the new words are mine; no native speaker has read them.
- Nothing was run on a real calculator. Its list is in the maintainer's device notes.
