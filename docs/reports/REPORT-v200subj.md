# v200subj: My Subjects (CG100+ 2.0.0)

## In short

- **CG100+ asks once: "What do you study?"** Tick your subjects, choose the exam board where there is a choice, done. The same page is
  in System > CG100+ > My Subjects, and search finds it ("subjects", "exam board", any subject's name).
- **Each ticked subject is an icon on HOME**, after Casio's apps: Biology, Chemistry, Physics, Computer Science, GCSE Maths. Casio's cells,
  their order and badges haven't moved. Database is Casio's again, with Formulae and My files.
- **Searches show your subjects.** Everything else is one last row, "Other subjects (12)". "No Match" is never said of something CG100+ has.
- **Every subject is a file of its own**, Further Maths too. Solve a Question opens in 0.30 s the first time (it was 0.45) and leaves 0.7 MB more memory.
- **Nobody loses anything.** Whoever had an exam board set keeps all they saw. Skipping the question gives A-level Maths with AQA.
- **The installer can ask instead**: it puts a small text file beside the parts, and CG100+ shows those answers ticked. The format is in
  [PARTS-FORMAT.md](../PARTS-FORMAT.md), handed over to v200instsubj early.
- With the + off, everything is Casio's, pixel for pixel. **Nothing here has run on a real calculator.**

![HOME with 1, 3 and 7 subjects, in Light, Dark and Femboy Dark](../shots/v200subj/home.png)

![The welcome's page](../shots/v200subj/tour.png)

![My Subjects, and a subject's board](../shots/v200subj/my-subjects.png)

![Search: A-level Maths alone (top), with Biology and Physics (bottom)](../shots/v200subj/search.png)

## For Sayer to decide (each is a small change)

1. **GCSE Maths' board changes only the sheet's name** (AQA's Formulae sheet, Edexcel's Exam Aid): the question types are the same for both. The
   choice is offered as you asked, but by the rule "only where the content follows it" it is the thinnest one.
2. **Calculate's Catalog now lists the ticked subjects' forms too**, under all its commands, from the third letter on. Before, only HOME's search did.
3. **A-level Maths and Further Maths have no icon.** Their page is Solve a Question, which is in Equation, in search, and on HOME if switched on.
   An icon would open the same page a second way.

## The seven points

### 1. One list

Before, one setting said AQA, Edexcel or GCSE for everything. GCSE hid the A-levels, and nothing knew about the sciences.

Now there is one table (`cgos/src/subject.c`): a row for each subject with its names, level, boards, file, icon, what opens it and the words that
find it. The welcome, My Subjects, HOME, the searches, the installer's answers and every question about a board read it. A new subject or board is
one row; `subject.h` says how.

| settings from | what they get |
|---|---|
| 1.0.x | A-level Maths with AQA; the welcome's new page asks once |
| test builds of 2.0.0, board AQA or Edexcel | all they saw: maths with that board, Further Maths with all boards, the sciences, Computer Science |
| the same, board GCSE | GCSE Maths and the sciences, no A-level Maths, as they had it |

An older CG100+ put back on still finds its board. The settings file only got longer at its end.

Three ways were weighed:

| way | verdict |
|---|---|
| **a table of subjects, each with a saved number (not taken, or its board)** | **chosen**: one place to ask, room for five more subjects, boards per subject |
| keep the board setting and add a tick for each science | no: two sources of truth, and "GCSE" would still be a board |
| no ticks: whatever files are there is what you study | no: by hand people copy all the files, and would see everything |

What is on the calculator says what *can* be used; a tick says what somebody *wants* to see.

### 2. Boards, honestly

| subject | choice | why |
|---|---|---|
| A-level Maths | AQA, Edexcel | question types, methods, booklet and tables differ |
| Further Maths | AQA, Edexcel, OCR, OCR MEI, All boards | the option papers of each are in |
| GCSE Maths | AQA, Edexcel | the sheet (above) |
| Biology, Chemistry, Physics, Computer Science | none: "Made for AQA" | made from AQA's specifications |

### 3. The welcome, and My Subjects

One page, page 6. Skip leaves A-level Maths with AQA. Calculate > Settings > Exam Board leads to My Subjects. A subject whose file isn't there can be
ticked; it says "Not installed" and that Casio Unlocked on a computer adds it. Whoever saw the welcome before gets this page alone, once.

### 4. HOME

Icons in Casio's line weight and colours, made by `tools/mksubjects.py`, looked at in 384 x 216 and in every theme. A subject left with HOME opens where it was. An
icon whose file is missing isn't shown.

On the way: CG100+'s busy ring stood on HOME's status bar for 5 s after the welcome. The look for the subjects' files is quiet now; HOME is on the screen as soon as before.

### 5. Search

- Your subjects' tools, forms and question types; a subject's own name puts it first.
- A row always says whose it is ("Activity  Physics"). Too wide: the subject's name is shortened first, then the tool's.
- "Other subjects (n)" opens the rest. When nothing of yours matches, they are shown at once.
- **Ranking for A-level Maths is as it was**: the recorded searches of ten suites give the same rows in the same order (`tests/mathsonly.py`).
- The list first made each letter typed on HOME slower (87 ms in the emulator, 64 before). Measured, found, mended: 65 ms. A test keeps it there.

### 6. Files

| file | bytes | | file | bytes |
|---|---|---|---|---|
| CGOS.g3a (the core) | 1,833,076 | | CGCS.CGP Computer Science | 98,360 |
| CGMATHS.CGP A-level Maths | 882,748 | | CGDISC.CGP Discrete | 94,360 |
| CGFURTH.CGP Further Maths | 471,672 | | CGGCSE.CGP GCSE Maths | 229,016 |
| CGBIO.CGP Biology | 44,796 | | CGPYTHON.CGP Python | 207,768 |
| CGCHEM.CGP Chemistry | 65,636 | | CGAPPS.CGP Geometry, Financial | 126,600 |
| CGPHYS.CGP Physics | 73,824 | | together | 4,127,856 |

A-level Maths alone is 2.7 MB, everything 4.1 MB. All files together are 91 KB more than before, 72 of them because Further Maths and A-level Maths no longer share their
packing. (With what main got meanwhile, Behind Menus, the cable and the 3D box: `cgos/tests/sizes.txt`.) No code is there twice. What the sciences share (the engine of the forms) is in the core.

**Discrete stays a file of its own**, part of the subject Further Maths: it needs Computer Science's screens, which the rest of Further Maths doesn't.
**Probability with letters stays in A-level Maths' file**: Edexcel's A-level asks it.

| emulated calculator | before | now |
|---|---|---|
| Solve a Question, first opening / again | 454 / 74 ms | **299 / 77 ms** |
| memory free then | 1,626,868 | **2,340,796** |
| a Further Maths type, first / again | 11 / 11 ms | 177 / 11 ms (its own file opens) |
| a Chemistry form, first | 63 ms | 45 ms |
| HOME after a start | 718 ms | 720 ms |

Splitting left two things pointing into Further Maths' file after a question: the reason of a way that failed before another worked, and the letter (λ) a matrix question is written in. Nothing read them; both are cleared now.
`tests/latetest.py` found it.

### 7. The installer's answers

`CGSUBJ.TXT`: a first line `CG100+ subjects 1`, then a line for each subject (`physics`, `maths=edexcel`). Read once at the next start, saved, deleted.
While the + is off it waits. Checked on Casio's OS in the emulator: taken over, saved, still so after the next start, the file gone.

**For whoever merges v200giac:** a part's table says how it is packed. v200giac uses the number 2 for "not packed", and since v200size 2 is the new packing. One of the two needs
another number. PARTS-FORMAT.md says so too.

## How it was checked

| Suite | Checks | What it looks at |
|---|---|---|
| v200subjtest (new) | 338 | settings files of every version carried over; each subject alone, all, none; a part missing for a ticked subject; the + off against Casio's pixels; searches for each profile; every place that asks for a board; the installer's file; what a typed letter costs in the search |
| latetest, latecalltest | 2035, 15 | the parts in turn, in and out of memory: the same screens, and nothing left pointing into a part that is closed |
| partstest, partsgiactest | 240, 162 | each part missing, old, damaged or cut short: the screen says so and nothing stops |
| opt1test, edxsearchtest | 406, 1376 | the recorded searches of someone with Maths AQA only: the same results in the same order |
| gcseboardtest, v110edexceltest, scitest | 284, 152, 11374 | GCSE's, Edexcel's and the sciences' forms, their answers unchanged |
| onbtest, v101settest | 184, 96 | the welcome tour with its new page; System > CG100+ |
| v200langtest | 9797 | the texts in six languages |

Every suite above is at its baseline or above it, and no baseline went down. All the other suites that need no emulator (about 210) ran by name during the job; the emulated
calculator's suites (cable, memory, power, start, crash records, Python; 23 of them) ran too, before the last two small changes. The full pass on the finished commit is the job's last step, so its result isn't in here.

Speed was measured in the emulated calculator, v200real's build against this one.

Frames recorded again, each looked at first: Database (four rows, as Casio's with Formulae and My files), dialogs over HOME (more cells behind them), the welcome's pages 1 and
6, lists that are one row longer (only their scroll bar differs), the giac build's HOME (the same).

The six languages: every new text goes through the translation table, and the rows fit. CG100+'s own words are English in all of them until the translation job, as everywhere else.

The job began on v200real's branch and has all of it and main merged in (to v200g3dbox, 25 Dec), and the file format went over early. Two places both sides had changed:
the cable's code is main's (v200cable goes off the bus first in the same way), and a 3D graph without memory both says so and leaves its line in the log.

## For Criftal

Nothing of the content was changed. Two things seen:
- GCSE Maths: the forms are the same for AQA and Edexcel (above). If one board asks something the other doesn't, the form can ask `subject_board(SJ_GCSE)`.
- The small pictures of the subjects' rows in Database were taken out of `sci_*.c`, for those rows are gone.

## Not run on a real calculator

All of it. The lines are in DEVICE-TODO.md. No branches in other repositories.
