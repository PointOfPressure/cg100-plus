# v210nfurther-private: the notes for A-level Further Maths

For 2.1. 180 notes in `cgos/notes/further/`: AQA 7367 first and complete (Core, Mechanics, Statistics, Discrete), then what differs in Edexcel 9FM0, OCR A H245 and OCR MEI H645.
Only notes, their check and pictures: no code of CG100+ was changed. Pictures: `docs/shots/v210nfurther-private/`.

## A better path
- **The search leaves out nothing of another board**: with AQA, "hungarian" finds "Which Network Method?", where the word stands only in Edexcel's lines. The index could keep a word's boards.
- **Edexcel's formula booklet** has to be put beside the specifications: until then Edexcel's students see "Given" almost nowhere, and "In the Booklet" has no page for them.

## What there is

| | AQA | Edexcel | OCR A | MEI |
|---|---|---|---|---|
| Notes a student sees | 120 | 150 | 126 | 130 |

(The student sees all options of the board; the option stands beside the note's name.)

- **A note**: the short answer first, then how the marks are earned, a worked example, usual mistakes, links to Solve a Question (111 types), forms (25) and other notes. 86 notes have
  drawings: Argand diagrams, damping, polar curves, conics, flows, Dijkstra and simplex step by step, Gantt charts, games.
- **Start pages**: command words, what to learn, what is in the booklet (AQA, OCR, MEI), models and assumptions, which network method, which test.
- **Board marks**: one note for all boards where the topic is the same; lines of one board only where they differ (Yates' correction, when classes are joined, r < 0, activity on node or arc,
  the pivot of quick sort).
- **Size**: CGNFURTH.CGP 230,332 bytes: text 153,988 packed (325,011 before), index 76,136. That is 1.3 KB a note.

## How it was checked

| What | How | Result |
|---|---|---|
| Every note's form, maths, width, links | `cgos/tools/notes.py check`, the whole folder, once for each board | nothing wrong; 14 to 16 short answers a board are 1.4 to 3 screens long instead of one |
| Numbers and worked examples | `cgos/notes/further/check.py`: SymPy and numbers, not CG100+'s own answers | 671 facts, all right |
| AQA's specification | a map of every line, ticked | all have a note |
| Edexcel's, MEI's Mechanics and Statistics | read again line by line at the end | found missing and written: skewness, permutation groups, groups of order 8, power function, continuity correction, Kolmogorov-Smirnov, change of units |
| OCR's 298 numbers | a script | each is in a note's number or search words. That a number is there doesn't prove that every word of its line is |
| MEI's Core Pure | by topic, not number by number | |
| Past papers, AQA June 2025 and June 2024, all ten booklets | each question read, and the notes for it | 132 questions. About 115 had all they needed at first; the rest lacked a point, now written. One (a stretched graph) needs the A-level Maths notes |
| Finding | 232 searches in HOME in words I expect of students, four boards, 22 of them misspelled | 216 have the right note first, 228 in the first three |
| Looks | the pictures of most notes and of all kinds of drawing, one in a dark theme, one with covered answers | a rotation drawn as a reflection, crossing labels, seven-column tables that lost a column, 46 links that led nowhere: mended |
| Calculator build | `./build.sh cgos` | 0 errors. CGOS.g3a 2,029,844 bytes; the notes are not in it |

**Not run**: the suites, the emulator, a real calculator. Other boards' papers were used less: MEI's Numerical Methods and Further Pure with Technology only. There were none of
Edexcel Decision, OCR Discrete or MEI Modelling with Algorithms.

**Crosses**: a red cross now only stands before a mistake. 55 crosses stood before a true sentence, which could be read as "this is false"; they are points now.

## What I am not certain of
A list for the job that checks every line is with the map: how AQA wants r < 0 drawn, the letters in Floyd's route table, "proper subgroup", expected values of exactly 5, and the
numbers with a letter behind them that are mine where a topic has two notes (B8b, C3b, 6.04e2 ...).

## Other
- No inbox notes came for this job. To v210notes I wrote what the format lacked; one is open: a table with more than six columns loses the rest without a word.
- Branches in other repositories: none.
- `v210notes` is merged into this branch. The branch is not merged into `main`: it waits for a look.
