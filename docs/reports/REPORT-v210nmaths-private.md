# v210nmaths-private: the notes for A-level Maths

For 2.1. The branch is not merged by the chain. Content only: nothing but `cgos/notes/maths/`, this report and its pictures.

**In one line:** 94 notes, AQA 7357 complete and Edexcel 9MA0's differences in them, 125,280 bytes packed. Nothing was run on a real calculator.

## What there is

| | |
|---|---|
| Notes | 94: every point of AQA's A to S, and five to start with (command words, signs and sets, formulas to know, the large data set, words of models) |
| Sections | 524, each found by the search on its own |
| Drawings | 68, of which some move, go step by step or have a number to change |
| Edexcel | the same notes under Edexcel's numbers, with what only Edexcel asks as lines a student of AQA doesn't see: quartics, x² + y² + 2fx + 2gy + c = 0, change of base, families of curves, census, drawing diagrams, coding, interpolation, the Normal instead of the binomial, ladders, forces at an angle, the weather data set |
| Size | CGNMATHS.CGP **125,280 bytes**: 169,621 bytes of text packed to 83,500, the search's index 58,508 packed to 41,596 |

Each note opens with the short answer, then the formulas (marked Given or Learn), a worked example, the usual mistakes, and rows that go to CG100+'s own forms.

![The lists, AQA above, Edexcel below](../shots/v210nmaths-private/lists.png)
![Turning points](../shots/v210nmaths-private/turning-points.png)
![Projectiles, with the angle to change](../shots/v210nmaths-private/projectiles.png)
![Moments, as Edexcel sees it](../shots/v210nmaths-private/moments-edexcel.png)
![Iteration, step by step, in the OLED theme](../shots/v210nmaths-private/iteration-oled.png)

## Complete?

- **The map:** a checklist of 99 rows was written from the specifications first. All 99 are ticked, each after its note was read against the row.
- **Three past papers:** every question of AQA 7357/1, /2 and /3, June 2025, was read against the notes. Their text has 128 question parts with a readable mark line (294 of the 300 marks).
  Every part had its topic in the notes, but **15 missed something the question needs, so 113 of 128 (88%) were covered at first. The 15 are written now: 128 of 128.**
  This is a judgement made by reading, by the job that wrote the notes. The three papers have been used for filling, so a fair new number needs other papers.
- The 15: a sum in a small-angle fraction; T = c − Ae⁻ᵏᵗ as a straight line; the nearest point on a curve; angles of a triangle add to π; what is wrong with a constant acceleration; parallel velocities;
  bearings of forces; a rope at an angle on a slope; a load that moves along a beam; why frequency density; do data fit B(n, p); quartiles of a Normal; three sets in a Venn diagram; P(A | B') from a Venn diagram; scalene.
- **Edexcel:** no 9MA0 paper is in the papers folder, so the Edexcel side was only checked against its specification.

## Found by the search?

244 searches on HOME in the simulator, with the words of those papers, wrong spellings and names of methods: **220 have the right note as the first note, 15 as the second, 3 further down, and 6 find none** (below). 17 more for Edexcel: 15 first.
The `find:` lines were mended after a first round (208 of 244). The searches were written by the same job.

![The search](../shots/v210nmaths-private/search.png)

The 6 are of three kinds, and no `find:` line can mend them (written to v210notes' inbox):

- "hence", "fully justify", "show that": the command words are left out of the search even when nothing else is typed. "command words" finds the note.
- "p value": the single letter p is not in the index, but the search still asks for it. The same for words like "each".
- "ln": two letters.

## True?

- 222 numbers and results of the worked examples were worked out again by a script (SymPy, and exact sums of the distributions): 0 wrong. One slip was found by it on the way and mended.
- Every note was read a second time, line by line. Mended:
  - Partial fractions said that 1/(x − 2)² integrates to 1/(x − 2). It is **−**1/(x − 2).
  - Small angles were called good "up to about half a radian". tan is 9% out there. It now says within 0.4% at 0.1 radians.
  - Moments: a load that moves was only right for one that comes nearer to the point.
  - What is in the booklet was said for both boards where only AQA's had been seen.
- AQA's "given" was read from the pages of its formulae booklet (June 2025).
- **Not certain:** Edexcel's booklet could not be fetched. Its "given" comes from the specification's list of what to learn. This and Edexcel's rounding with g = 9.8 are on the list for the second reader (v210cmaths).
- AQA's figures for the cars and the mean temperatures of Edexcel's weather stations were worked out from the boards' own files.

## Cover the Answers

The questions of the worked examples were in bold, so they were covered along with the answers. 112 of them now stand behind a line at the left and stay to be read.

![Friction, covered](../shots/v210nmaths-private/covered.png)

## What was run

- The notes' own check on all 94, for each board: nothing WRONG. 20 warnings, all "the short answer is 1.4 to 2.2 screens". They were left: a table or a drawing stands there.
- Pictures looked at: nearly every drawing, whole pages of many notes, and samples in OLED, Amber and Femboy Dark and with the answers covered.
- One build for the calculator: 0 errors, CGOS.g3a 2,028,244 bytes. No build makes the notes' files yet; `cgos/tools/notes.py build DIR` does.
- Not run, as the job says: the test suites and the emulator.
- **Not run on a real calculator.** Two lines are in the list of checks for it.

## Notes from others, other branches

- No inbox note came for this job. The branch v210notes is merged in twice, for its format and drawings.
- No branch in another repository.
- For Criftal: nothing was changed or found in the parts for Edexcel, GCSE or the sciences.
