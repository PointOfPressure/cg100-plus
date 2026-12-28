# v210findgcse: an A-level student finds GCSE Maths' tools by what they are called

Reported by an A-level student on 2.0.1: SUBJECT and REARRANGE, typed to rearrange a formula, never led to Change the Subject, not even as "Other subjects",
also with GCSE Maths on the calculator but not ticked.

Before (left) and after (right), A-level Maths ticked, `CGGCSE.CGP` there: ![before and after](../shots/v210findgcse/before-after.png)

Without the file, what OK opens, BOUNDS: ![without the file, and opened](../shots/v210findgcse/missing-and-open.png)

## What was wrong

GCSE Maths' tools were left out of the search of anybody with A-level maths, unless nothing else was found. SUBJECT also finds My Subjects and REARRANGE finds
Solver, so the tool was never told of. With both subjects ticked, CHANGE THE SUBJECT had it fifth, under four rows that only have CHANGE or SUBJECT.

## What changed

One rule for all of GCSE Maths' tools, in `catalog.c` (`gcse_named`), for HOME's search and Question's search over HOME:

| | |
|---|---|
| Listed | Every word typed is a whole word of the tool's name, or of its first four key words (what it is most often called), or its whole name is typed with some of those |
| Not listed | A word further back in the key words (TRIANGLE, CURVE, GRADIENT). A tool of whose name A-level maths has one of its own (HISTOGRAM, VENN DIAGRAM, VECTORS). An everyday word that five or more of A-level's rows have |
| Where | Under A-level's first five rows; two tools at most. First only when its whole name is typed and no other row has all the words (CHANGE THE SUBJECT, ERROR INTERVAL) |
| `CGGCSE.CGP` not there | One row in the same place, "GCSE Maths  My Subjects". OK shows "Not installed" there, and OK again how to get it |
| GCSE Maths ticked too | The same rows as before; a tool typed by its name moves up to the same place |
| GCSE Maths alone, + off | As before |

Other tools this brings: Bounds of a Formula and Error Interval (BOUNDS), HCF and LCM, Share in a Ratio, Percentage Change, Bearings, Standard Form, Recurring Decimal.
There is no list of them: the names and key words the tools already have decide.

Two things to know:

- **REARRANGE FORMULA has Change the Subject fifth**, the last row of the first page. It could be second, but the same rule would then put GCSE rows among A-level's first
  five for PASSES THROUGH, SIMPLEST FORM and a few more, which the job rules out.
- **Calculate's Catalog is left as it was.** With the rule there too, opt1test's A-level paper searches got new rows.

## How it was checked

- New suite `v210findgcsetest`, 1283 checks: the words on four calculators (A-level alone, with the file but not ticked, both ticked, GCSE alone), what OK opens, the missing
  file, every tool by its own name, what it stands under, loose words, and the words of `edxsearch_words.txt` and `edxsearch_aqa.txt`.
- **A-level's word lists**: 993 words of those two files and 865 taken from the other search suites, typed into the simulator before and after. In none of them did a
  row among the first five move or go. 48 and 24 of them gained a GCSE row below, where there was room or further down.
- **Speed**: two searches typed letter by letter are new in `costtest`, with the cost before this job as their baseline. 16 typed searches before and after: +0.5 % in all. Most
  letters cost the same or a little less; a letter that lists a row more costs 1 to 3 % more for drawing it. The tools' names are read once, after the second
  letter and between keys, about a tenth of a letter's work; a key pressed meanwhile goes first.
- `v200subjsearchtest`: SEGMENTS now also has Arc, Sector (Degrees), so the note that check opens is one row lower. Its keys have one DOWN more.
- Nothing was run on a real calculator. One line for it is in the list of device checks.

No other repository was changed.
