# v200font: smooth notes in three sizes

- **Everything in the job is done.** Nothing is left for after the deadline.
- **Nothing here has run on a real calculator.** Simulator, calculator builds and the emulated calculator only. Which weight reads best on the real screen is for eyes: section 6.
- What is read (notes, tables, results in lines, Help) is in smooth letters, in three sizes. [+] and [-] change the size at once.
- Menus, lists, titles, HOME, the status bar, Results of the question solver and Show Working keep Casio's letters, pixel for pixel.
- It costs 126 KB of storage in a file of its own, CGFONT.CGP, and about 3 KB of the core. Without the file, or with Smooth Text off, the pages are in Casio's letters.
- No dotted line under a Result's headline any more, a gap instead (v200rule).
- New test: `v200fonttest`, 169 checks. One picture went to the private channel. No notes came in the inbox. No branch in another repository, no change in `lib/`.

![](../shots/v200font/sizes.png)

All pictures are the simulator's.

## 1. The letters

**Was:** Casio's menu font, one size, one colour a pixel.

**Now:** Inter (SIL Open Font License 1.1), drawn for this screen by `tools/mkreadfont.py`: 13, 15 and 18 px, weight 580 and 700 for bold, 16 shades a pixel, whole-pixel steps. The l has a tail and the I has bars, the 0 has no stroke.
684 characters: all that v200chars shows. What Inter lacks, or what came out blurred, is drawn in the tool. Only the four pointing hands (☜ ☞ ☝ ☟) fall back to Casio's.

The licence is `docs/licences/Inter-OFL.txt`. The credit is in NOTICE.md and on the calculator, System > Version > TOOLS > Licence. Menus call it Smooth Text.

**Checked:** every letter looked at four times as large, in each size and weight.

## 2. The pages

| Page | Smooth, [+] [-], Text Size in TOOLS |
|---|---|
| My files: notes, formula sheets, tables | yes |
| Computer Science and Discrete: results and facts | yes |
| Biology, Chemistry, Physics, GCSE: a form's Notes, data tables | yes |
| Statistics: Conditions, Comment, When to Use It | yes |
| Large Data Set, Statistics in Words | yes |
| Help | yes |
| My files: pictures and PDFs | no: + and - zoom there, as before |
| Formula Booklet, Must Know, GCSE's formula sheets | no: every row is a formula, and those stay Casio's |
| Show Working, the question solver's Result | no: decided |

- The line at the top stays at the top. Up a size and down again is exactly where it was.
- One size for all pages, kept in the settings. Three letters A in the status bar show which one, until the next key.
- Code and what is typed as maths keep Casio's fixed letters. In GCSE's notes a row with maths in it is wholly Casio's, on the same base line.
- Tables in Computer Science are as wide as their cells now, so more of them fit. All 72 tools' examples give the same words as before.

**A fault found on the way:** a formula in a line of words sat 3 pixels too low, in Casio's letters too. It stands on the words' line now.

![](../shots/v200font/pages.png)

**Checked:** `v200fonttest` opens each page from HOME: sizes, both ends, the sign, TOOLS, the same words in every size, the place kept.

## 3. The setting

Display Settings > Smooth Text, on for everyone, under Large Text. HOME's search finds it with FONT, TEXT SIZE, LETTERS, SMOOTH and SIZE. It comes after the rows that were there. Help and `docs/cudb.md` say it.
With the + off there is no such row and nothing smooth.

Off, Computer Science's results are in the menu font instead of the fixed one.

![](../shots/v200font/setting.png)
![](../shots/v200font/off.png)

**The six languages:** our own words have no translation in any language yet, so the new ones are English there too, but for Normal, which is Casio's word. They are in `cgos/tools/langlist.txt`.

## 4. Colours, speed, size

**Colours.** The test goes through every theme and three custom ones, on plain and lit rows. Each pixel is the ink, the ground or a mixture of the two, and the strokes' middle is the ink itself, so contrast is what Casio's letters have.

![](../shots/v200font/themes.png)

**Speed**, on the emulated calculator, from the key to the new screen (looked at every 10 ms):

| | Casio's letters | Small | Normal | Large |
|---|---|---|---|---|
| A note, DOWN | 20 ms | 30 | 30 | 30 |
| A note, a page on | 20 ms | 40 | 30 | 30 |
| Help, DOWN | 20 ms | 30 | 30 | 30 |
| Help, a page on | 20 ms | 30 | 30 | 20 |

The first time a size is used its letters are read from storage: 70 to 130 ms, with Casio's busy sign, and the page stays on the screen meanwhile.

**Size.** CGFONT.CGP is 126,016 bytes, each size a pack of its own (35, 41 and 49 KB) that is opened when it is used. The core grew by about 3 KB. An installer finds the new file in parts.json; `docs/PARTS-FORMAT.md` has the line.

## 5. No dotted line under the answer (v200rule)

![](../shots/v200font/gap.png)

The 14 suites were run on this build and on the same build with only that change taken back:

- With it back, 12 of the 14 pass in full. So the change is all there is in them.
- 874 pictures differ. In 678 the line is gone and the rest is 8 pixels lower, to the pixel. 177 are pages further down, moved by the gap. I looked at the other 19: tall maths that touched the line, or a menu on top.
- 26 screens differ for another reason: 25 are search lists and Display Settings, which have the new row Smooth Text, and one is the search for SMALL. The first rows are the same as before.

The new screens are stored. One check in `ux9test` needed one DOWN more to see the same row.

## 6. For the real screen

`Weights.cui` (kept with the fonts, not in this repository) has one text in Casio's letters and in ours at weights 500, 580 and 650, in all sizes, light and dark. Copied into My files it shows pixel for pixel. The list of things to try on the calculator has it.

![](../shots/v200font/weights.png)

## 7. Tests changed

- `run.sh` has Smooth Text off for the older suites, whose pictures are in Casio's letters.
- `latetest` closed a part whose tables were in use. The calculator counts those and never does; the test counts them too now, and opens all three sizes.
- `partstest` opens the new file on the emulated calculator: there, missing, damaged, from another build.
- `v110filestest`, `v110fixtest`, `v110mergetest`: one row more in Display Settings. `v200readingtest`: its table that is wider than the screen fits now, so it is looked at in Large.
- `boot2test` (Display Settings has a row more, so its scroll bar is shorter), `v200carettest` (two settings more in the file; searching SMOOTH has Smooth Text first, Smooth Cursor second).
- Stored again after looking: the Licence page with its new line (`v101tlbtest`, `v1giactest`), and four pages with a formula in them, which stands 3 pixels higher (`v1dbtest`, `v1insttest`, `v101insttest`).
- `critsubjectsfixtest` came from `main` and picks rows by number. Here that is a setting (Menu Numbers, off), so the test switches it on, and one title it looks for has its shorter name.

**With main's newest work joined in:** My files opens a note where it was left. That holds here when the text size was changed in between, and a long address is cut to rows by the smooth letters' own widths. `v200fonttest` checks both.

## For Criftal

- Edexcel's Statistics in Words and Large Data Set, and the sciences' notes, changed only in their letters. No text was touched.
