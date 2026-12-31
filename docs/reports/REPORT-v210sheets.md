# REPORT v210sheets: the formula sheets are drawn as the notes are

**What was there:** the new maths letters on the old page: a giant wide title inside the page, everything squashed to fit, fractions at half size.
nCr stood as plain text, S∞ on the line, and a formula or its condition broke wherever the row ended.
**Now** every sheet of every board is drawn by the page that draws the subjects' notes: the title in the top bar, blue headings, large centred formulas, the condition on its own line under them.

Checked in the simulator only. Nothing here has run on a real calculator, and how long the page's part takes to load was not measured. **Not merged: the pictures want a look first.**

![old and new](../shots/v210sheets/oldnew.png)

Every screen: [AQA's Booklet](../shots/v210sheets/aqa-booklet.png), [Must Know](../shots/v210sheets/aqa-must-know.png), [GCSE: Formulae](../shots/v210sheets/aqa-gcse.png),
[Edexcel's Booklet](../shots/v210sheets/edexcel-booklet.png); [themes, Casio's letters and tables](../shots/v210sheets/looks.png).

## A better path

A sheet now lays out its first screens, draws them, and does the rest until a key comes. The subjects' notes still lay out everything before the first picture. They are drawn by the same code and could
open the same way; that is a small job of its own, not done here.

A page holds less than before, as formulas have their full size. AQA's Booklet is 76 steps of DOWN from top to end. TOOLS > Contents and HOME's search are the short ways to a formula.

## What changed

- **One renderer.** The sheets' own drawing is gone from `dblearn.c`; `notepage.c` and `cudb.c` draw them. Unit Circle and Exact Values are as they were. The statistical tables keep what they do, their title moved to the top bar.
- **Maths as written.** n over r, with nCr named once; real subscripts; a small ∞; h→0 under lim. A long formula continues on a second line before a + or −, never inside a term.
- **Links.** What a row opened is now a link at the end of its part, with the screen's name. UP and DOWN reach it, OK opens it, BACK returns to the same place.
- **Search** from HOME opens the sheet at the formula that was found, and its row says the formula in plain letters.
- **HOME** from Large Data Set and Statistics in Words comes back to that page. It went to the list before.

## Nothing is lost

`v210sheetstest.py` compares every line with the text that had been checked against the boards' documents, part by part. What is meant to be different (nCr, S∞, lim, table headings) stands in the test with its reason.
It also walks every sheet in both kinds of letters, opens each link and comes back, and looks at the notice in the five other languages.

## Where the text lives

It is written as the notes are, in `cgos/sheets/*.md`, and `tools/mksheets.py` packs it into the core. The files of the subjects' notes are optional and HOME's search reads the sheets, so they can't depend on one.
Edexcel's three printed tables are not searched, so they moved out of the core to the part that shows them.
No formula is taken from the notes instead: a sheet has the board's own words, a note explains.

| | main | here |
|---|---|---|
| the text, packed, in the core | 6,571 B | 6,017 B |
| CGOS.g3a | 1,260,384 B | 1,260,920 B |

## Speed

Million instructions in the simulator until the first screen is there:

| | Smooth, before | Smooth, now | Casio's letters, before | Casio's letters, now |
|---|---|---|---|---|
| AQA's Booklet | 3.35 | 3.03 | 2.42 | 2.42 |
| Must Know | 3.08 | 1.78 | 2.41 | 1.62 |
| GCSE: Formulae | 2.36 | 2.03 | 2.20 | 2.11 |
| Edexcel's Booklet | 4.36 | 3.66 | 3.00 | 2.98 |
| Large Data Set | 3.17 | 1.34 | 3.30 | 1.31 |

- **One step down** costs 1 to 20 % less on average. Two exceptions, both in Casio's letters: Must Know costs 11 % more on average and 24 % more for its dearest step; GCSE's dearest step costs 11 % more.
- **After the first screen** the rest is laid out, about 10 million instructions in all for a long sheet. A key interrupts it. In the simulator no key is ever waiting, so that interruption is not tested there.
- **HOME's search:** one key had become 3 % dearer than on `main`, because the text was longer. With the tables moved out it is 4 % cheaper.

## Faults found on the way, mended

- DOWN could do nothing for a press, or light a link that was below the screen.
- Search for a heading opened the part before it.
- In Spanish a letter of the notice was taken for the end of a line.

## Tests

New: `v210sheetstest` (355), in `baseline.txt` and `public.txt`. `v110learntest` went from 121 to 124. The suites that had the old page's lines, screens or key counts pinned were recorded again:
`v110learntest`, `v110edexceltest`, `gcseboardtest`, `v210ocrmathstest`, `v200readingtest`, `v200fonttest`, `v200langtexttest`, `critsubjectsfixtest`, `edxstatstest`, `v200edgestest`, `oct21stattest`. No baseline is lower.

Without the OS image `v210sheetstest` passes 350: the other five look at the notice in another language, which needs it.

The last step is `run.sh --touched` on the final commit; its result is in the job's closing message, as nothing is committed after it. Inbox: no notes. For Criftal: nothing found.
