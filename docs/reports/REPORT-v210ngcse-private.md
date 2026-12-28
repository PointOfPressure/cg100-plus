# v210ngcse-private: the notes for GCSE Maths, Higher (AQA 8300 and Edexcel 1MA1)

For 2.1. 95 notes in `cgos/notes/gcse/`, one set for both boards. Only notes, a check of their numbers, this report and its pictures: no code, no test list, no baseline was touched.

**Seen in the simulator only. Nothing was run on a real calculator, and no full test run was made** (the job is content). Two things to look at there are in the list of checks for the calculator.

## A better path
- The two boards have the same content with the same numbers, so one `ref:` serves both. Only the name of the formulae sheet, the circle-and-tick questions (AQA) and the constant acceleration formulas (AQA's appendix) differ.
- **Every "given" depends on the formulae sheet**, which is agreed for the exams of 2025, 2026 and 2027 only. If it is dropped, the notes that say so must change: 0.2, A18, G16, G17, G20, G20b, G22, P6, P9, R16.

## What was made

| What | How | Checked |
|---|---|---|
| The map | every point of both specifications (N1-16, A1-25, R1-16, G1-25, P1-9, S1-6), what must be known, what is given, which form does it | every row ticked, each has its note |
| 95 notes | the short answer first, then methods with a worked example, the words that earn the mark (tick), the usual mistakes (cross), links to the forms and to other notes | read again line by line against the map after the last one was written; five lines changed |
| 64 drawings | circle theorems, constructions in steps, graphs with sliders, trees, solids | seen as pictures, in the light theme; four notes in OLED or Femboy Dark too |
| The numbers | `cgos/notes/gcse/check.py` works out the examples again with SymPy | 340 facts, all right |
| Start here | command words and marks, the formulae sheet (given or learn), "Which method?" for somebody who is stuck | |

## Do they have what a paper asks?
Every question of nine papers, by hand: does a note have the method it needs? "Before" is what I found on reading the paper; the gaps were then filled.

| Papers | Questions | Before | Now |
|---|---|---|---|
| AQA Nov 2025, 1H 2H 3H | 69 | 64 | 69 |
| Edexcel June 2022, 1H 2H 3H | 65 | 55 | 65 |
| AQA June 2024, 1H 2H 3H, read last | 74 | 70 | 74 |

- **The honest number is the "before" of the last row, 70 of 74 (95 %)**: papers that the notes had not been mended for. Expect about one question in twenty of a new paper to want something that isn't there.
- It is my own judgement of my own notes. That a note has the method does not say that a student gets the marks with it.
- Filled: a cube on a cuboid, a sector from its perimeter, circles that overlap, semicircles on a right-angled triangle, a tangent to a circle with another centre, an unknown branch of a tree, three picks,
  two proportions in one question, two inequalities at once, a constant in a recurrence, a sequence of fractions, faulty goods and profit, vectors the opposite way, the greatest whole number that rounds,
  the next square number, a power of a number in standard form, edges in a ratio.
- Edexcel's papers after June 2022 could not be downloaded, so its newer questions were not seen.

## Are they found?
210 phrases as a student types them, from the papers' questions and with 14 misspellings, in HOME's search in the simulator with only GCSE Maths taken. The same with either board:
**193 have the right note first, 16 second or third, 1 not at all** ("percentage of students that study tap": the words of the story match nothing). I wrote both the phrases and the notes, and ten notes got more words after the first try.

## What it takes
CGNGCSE.CGP: **100,188 bytes** (the text 129 KB, packed to 64; the index of 2048 words 54 KB, packed to 36), 1.05 KB a topic. With only this subject's notes read in, the index takes about 54 KB of memory.

## What was run
- `notes.py check` on the whole folder, both boards: nothing WRONG, so every link leads somewhere and nothing is wider than the page. 15 warnings, all "the short answer is more than a screen".
- `check.py`: 340 facts right.
- The calculator's build, once, after the last change to a note: 0 errors, CGOS.g3a 2,029,840 bytes. Its warnings are in the C files, which this job didn't touch.
- Not run: the full tests, the emulator, a real calculator.

## What is left
- **Links to Practise and Show Me** are not in these notes. Forms and one question type are linked. They can be added when those are on the same branch.
- A long phrase with words of the question's story finds nothing: the search wants most of the words. Not mended here (not this job's code).
- What I am not certain of is in the private folder's list for this subject: 10 points, none of them a number.

## Inbox and other branches
No note came for this job. No branch was made in another repository.

## Pictures
`docs/shots/v210ngcse-private/`: [circle theorems](../shots/v210ngcse-private/circle-theorems.png) and [in OLED](../shots/v210ngcse-private/circle-theorems-oled.png),
[constructions](../shots/v210ngcse-private/constructions.png), [transformations](../shots/v210ngcse-private/transformations.png), [moving graphs](../shots/v210ngcse-private/moving-graphs.png),
[area under a curve](../shots/v210ngcse-private/area-under-a-curve.png), [tree diagrams](../shots/v210ngcse-private/tree-diagrams.png), [cumulative frequency](../shots/v210ngcse-private/cumulative-frequency.png),
[histograms in Femboy Dark](../shots/v210ngcse-private/histograms-femboy-dark.png), [formulas, Edexcel](../shots/v210ngcse-private/formulas-edexcel.png).
