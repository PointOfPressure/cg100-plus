# v210bigsearch: a larger panel for the search and our own long lists

**To decide (from the pictures):**
1. **The search from HOME, from Calculate and Question's list in a panel of 374 x 187 with six rows** (CASIO's is 331 x 168 with five). It never changes its size while you type.
2. **Our own lists of more than five rows have it too; everything of CASIO's and every short list keeps CASIO's panel.** So our own TOOLS menu is small on a page where it has four rows, and large on one where it has nine.
3. **The letter keyboard shows three found rows above the letters**; it was two.

**Names cut short in the search, of 1,346** (with AQA; "cut" is a name that had to lose its command, its place or its end):

| | English | French | Spanish | Portuguese | Italian | Dutch |
|---|---|---|---|---|---|---|
| before | 211 (3 ended in dots) | 360 | 415 | 420 | 413 | 389 |
| now | 81 (none) | 137 | 210 | 194 | 210 | 120 |

Pictures, before and after: [the search](../shots/v210bigsearch/search.png), [long names](../shots/v210bigsearch/long-titles.png), [the letters](../shots/v210bigsearch/keyboard.png),
[Calculate and Search everywhere](../shots/v210bigsearch/calculate.png), [long lists](../shots/v210bigsearch/long-list.png).

**Not run on a real calculator.** Everything below is from the simulator.

## The size

As wide as fits with a few pixels of the screen behind on both sides, and as high as fits between the status bar and the end of the screen, so it lies over the tab bar as CASIO's panel already does in part.
Seven rows would need 212 pixels; there are 192. It is the same with Full Screen on and off.

## The ways considered

| way | for | against |
|---|---|---|
| **One description of a panel's size; the drawing asks it; a list says that it is CG100+'s own (chosen)** | rows, scroll bar, title, corners, shadow, sliding names and the opening animation follow from six numbers; a menu of CASIO's can't become large by accident | each of our lists had to say so once |
| Every list of more than five rows is large | nothing to say at each list | CASIO's Tools, Catalog and Settings would change, in what is meant to look like CASIO's |
| A window of its own for the search | nothing else is touched | a second copy of everything a list does; our other long lists stay small |

The size is `pop_large` in `popup.c`, with everything derived from it in `popup_panel.h`. There is no new picture: CASIO's panel is drawn with its middle column and row repeated.

## Every pop-up: large or small

| | which |
|---|---|
| **Large, always** | the search from HOME, on a subject's page and from Calculate; "Search everywhere"; Solve a Question's list |
| **Large when it has more than five rows (it is ours)** | Lines & Planes; Formula Solver > Mechanics; Show Me; Computer Science; CAS menus and variables; Clipboard; Units and Convert to; a document's Headings, Links, Insert, Answer, Picture, New Document, Copy to Document; a note's Contents; Send to List; Copy Colours From; differential equation Method and Examples; the choices in the forms of Question, the sciences and Computer Science (Shape, Count, Rate, From, It moves ...); Free Body's lists; the lists of System > CG100+ (Theme, Opening Animations ...); My Subjects' boards; the TOOLS of our own pages |
| **Small: ours, but short** | HOME's Tools; Text Size; Sign; Circle; Divide; New Roots; Expansions; Integration Methods; Numerical Methods; Differential Equation; Form a DE; Complex Series; Sampling; Comment; Which Test?; Power-off Style; Start-up Animation; A-level Maths' boards. Six rows would be half empty |
| **Small: CASIO's** | Tools, Settings, Catalog, Variable, FORMAT and Language in every app, also where CG100+ added an entry; graph, statistics, spreadsheet, geometry, financial, recursion, 3D and conic menus; Recall, Load, View Window; Python's menus |
| **Not lists, unchanged** | yes/no questions, error boxes, messages, input boxes, My files' own search box |

The subjects' tools are pages, not pop-ups, so they stay as they are.

## Cost (simulator, instructions)

| | before | now |
|---|---|---|
| Opening the search from HOME | 3,595,490 | 3,486,835 (-3.0 %) |
| ... from Calculate | 1,970,481 | 1,855,911 (-5.8 %) |
| One arrow key | 94,806 | 94,955 (+0.2 %) |
| An arrow that scrolls | 94,379 | 94,178 (-0.2 %) |
| PAGE DOWN in Question's list (six rows, not five) | 204,280 | 251,186 (+23 %) |
| Opening the letter keyboard (three rows, not two) | 175,000 | 216,000 (+23 %) |
| Moving on it | 10,900 | 11,500 (+5.5 %) |
| Typing a letter | | +0.8 to +1.7 % |

A search that shows a line from the notes under a name redrew its whole list at every arrow. With six rows such a line is in view sooner, so now only the rows that change are drawn there too.

**Over 2 %:** a whole page and the keyboard's opening, because they draw one row more, and a move among the letters, because they are further apart. No picture or buffer was added; the core is
1,229,412 bytes with `main` merged in, 2.7 KB of it from this job.

## Item by item

**1. The search was as narrow as CASIO's Tools.** *Now:* the large panel. *Checked:* the same box after 34 ways of typing and moving, with fifty rows, one or none, SHIFT, ALPHA and the letters, from HOME and from Calculate.

**2. Our long lists.** *Now:* as in the table. *Checked:* CASIO's lists have CASIO's box with the + on and off; the suites that compare with frames of the real OS are unchanged.

**3. Long names in a document's lists were cut with dots before they were drawn.** *Now:* they are given whole, and slide when lit, as everywhere else.

**4. The scroll bar's thumb** is at least 13 rows, as in CASIO's longest list.

**5. A step through lines found in the notes.** *Checked:* 450 random steps in Light, Dark and French, every frame the same as drawing all of it.

**6. All looks.** *Checked:* the outline in all 42 themes, six languages, Large Text, Full Screen, sciences only, GCSE only, nothing ticked; no word past the end of its row. Looked at by eye: the search in every theme, Question's
list in six languages, the five opening animations, and fifteen of the other long lists.

## Suites whose expectations changed

A copy of this branch with the large panel given the small one's size passed pfix1test, pfix2test, pfix4test, homes2test, opt1test and v1dbtest with their old pictures, to the pixel, and uxtest's pictures too. So nothing but the size changed there, and they were recorded again.

- Where the list is on the screen is in one file now, `cgos/tests/searchlist.py`; the suites that read the search take it from there.
- Six rows instead of five, names in full: searchtest, edxsearchtest (its AQA lists: the same rows in the same order, a sixth added), v1solvetest, v1solve2test, v101indextest, v110learntest, v110searchtest, v110filestest, critdatafixtest, crithomefixtest, v200qpicstest, v200pridetest, v200subjtest.
- v200holdtest: a page of the large panel may cost a quarter more (six rows, each an eighth wider). The limit for a single arrow is the old one.
- v200dimtest knows both boxes. v210glidetest makes its own name that is three pixels too long: none of ours is any more. nov0fix2test types a longer question, because the old one fits now. v200animtest's list of Power-off styles shows its sixth row; packstest compares the large panel's inside; onbtest's picture of the search is recorded again.
- v210perftest, a page of notes opened from the search in Dark and OLED: the first change on the screen is now the page itself. It was the lit line sliding back to its start, at 0.1 ms; that line fits now. The page is there as soon as before (235 ms).

New: `v210bigsearchtest.py` (100 checks). The last step is `run.sh --touched` on the final commit; its result is in the job's closing message, as nothing is committed after it.

## Not from this job

`main` with v210findit merged in, without this branch, gives in v210perftest the same as with it on the Slope Field page: 764 KB of memory left (the file has 822; OLED 426, 485), and 220 ms for its picture in Dark (174; OLED 216, 170).
Those four checks fail there and here (143 of 147). Their numbers were not changed, so whoever lands v210findit sees them.

## For Criftal

Nothing found.

Inbox: no notes. No branches in other repositories. For the real calculator: DEVICE-TODO, "v210bigsearch".
