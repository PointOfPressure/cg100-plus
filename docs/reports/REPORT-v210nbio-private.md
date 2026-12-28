# v210nbio-private: the Biology notes (AQA A-level, 7402)

For 2.1. All of the specification as notes that open on the calculator: 90 notes, 95 drawings, in `cgos/notes/biology/`, in the format of `docs/NOTES.md`. For revision with past papers.
No code was changed. **Not run on a real calculator**, and in no release: no build makes the subjects' files yet.

Pictures, every screen of four notes: ![heart](../shots/v210nbio-private/heart.png) ![meiosis](../shots/v210nbio-private/meiosis.png)
![impulses](../shots/v210nbio-private/impulses.png) ![statistics](../shots/v210nbio-private/statistics.png)

## What is in them
| Part | Notes |
|---|---|
| 3.1 to 3.8 | every point of the specification: the short answer first, then the detail, definitions in words that earn the mark, the usual mistakes |
| The 12 required practicals | each with its method, the reason for each step, and a calculation where it has one |
| Answering questions (0.1 to 0.6) | command words and marks, maths skills with the equations that must be learnt, which statistical test and how to word its conclusion, judging data and planning an experiment, the list of practicals, the essay |

- 21 notes have drawings that go step by step, 14 drawings have a slider (Bohr effect, Hardy-Weinberg, a tangent, PCR).
- Links go to other notes and to CG100+'s Biology forms. Links to Practise are written and are left out until Practise is there.

## What was checked
| Check | Result |
|---|---|
| `notes.py check` on the folder | nothing wrong; some notes have a first part of 1.4 to 2 screens, where one is the aim (a WARNING) |
| Every drawing | looked at, in the light theme only |
| Numbers of the worked examples | 3.3 to 3.8 and 0.x: worked again by a script, with the critical values of chi-squared and t; 3.1 and 3.2: worked again by hand |
| Words of the specification that are in no note | listed by a script: only everyday words were left, after nine terms were added |
| The calculator's build | no errors; CGOS.g3a is 2,029,840 bytes, limit 2,097,152 |

No test suites were run: only notes changed.

## Three papers, and three more
Each question was read against the notes: is there what an answer needs? This is the writer's own judgement, not a marked answer.

| Papers | Parts | Before filling gaps | After |
|---|---|---|---|
| June 2025, papers 1, 2, 3 | 97 | 80 | **94** |
| June 2022, papers 1, 2, 3 | 104 | 92 | **101** |

- The mark schemes of June 2023 to 2025 had been read before the notes were written, so June 2025 is not a blind test. June 2022 had not been read.
- The six that are left ask for an idea about the passage itself (why a scan and not a biopsy, why the sample was taken in August, how poison helps a slow-growing tree).

## Finding them
88 phrases, most from those six papers, typed in HOME's search with Maths and Biology taken (simulator): **85 have the right note first, 3 second**. The words of five notes were added to after a first run,
so new phrases will do a little worse. Spelling slips work ("photosythesis", "mitocondria").

## Size
CGNBIO.CGP: **172,620 bytes**. The text is 240,163 bytes, packed to 117,604; the index of 3,661 words 54,820.

## For other jobs
- For v210notes (written in its inbox): `notes.py check` says nothing when a table is wider than the screen and its last column is cut; and the ** marks of bold words are counted as letters when a
  column's width is worked out, so bold makes columns too wide. The tables here were made narrow enough by hand.
- No branches in other repositories. This branch is to be put together with the other subjects' after it has been looked at.

## Not done
- Other boards. The notes have no board sections.
- The notes in the other themes, in the emulator and on a calculator.
