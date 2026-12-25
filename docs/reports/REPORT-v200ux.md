# v200ux: CG100+ 2.0.0 as one product

Not covered, because they are open pull requests and not on `main`: **#149** (eActivity, password, Link, Science, Python 1.29, the new System) and
**#173** (the CGU update handoff). Criftal's Edexcel, GCSE and science screens that are on `main` were in the tasks and searches; notes for them are
at the end.

## In short

- **61 everyday jobs, played from HOME with every key counted.** 10 of them were longer, hidden or impossible; the other 51 were already
  as short as Casio's or had nothing to take out. None needs more keys than Casio's OS.
- **The jobs are a test now** (`v200uxtasktest`): a change that makes one longer fails.
- **What could only be reached by a hidden key has a row**: the tour, the help, the search and the last apps are in HOME's TOOLS; the tour and
  the help are in System > CG100+ too.
- **A search never says No Match on the way to a word**: SUVA, TOU, LADD find what SUVAT, TOUR, LADDER find.
- **The same key does the same thing**: SHIFT CATALOG is the search in every app that has a Catalog, EXE goes through every form the same way, a list of
  CG100+ opens on what is chosen.
- With the + off everything is Casio's; Casio's own keys for 26 of the jobs are played with the + off in the same test.
- **Nothing here has run on a real calculator.**

## What Sayer might not want

Each is a commit: `git revert` it. Numbers 4 and 6 share theirs with a fix, so there it is a few lines, not the commit.

1. **HOME, TOOLS is a list, not the question "Exit CG100+?"** (`31b1ddef7`). Exit is first, so TOOLS OK still leaves, with the same two keys. It no longer
   asks again. With the + off it asks as before.

   ![](../shots/v200ux/home-tools.png)
2. **Question on HOME moved from Display Settings to System > CG100+** (`1439f4e89`; asked for on 25 Dec), with the tour and the help beside it. It is still off
   until somebody turns it on.

   ![](../shots/v200ux/cgplus-page.png)
3. **The tour's "What do you study?" has Next lit first** (`f800a9e22`). OK used to open A-level Maths' board, close it, and open it again: five OKs and
   you were stuck. The subjects are one DOWN or UP away.

   ![](../shots/v200ux/tour-next.png)
4. **Search calls every question type "Question"** (it was "Solve a Question" on the short names only), a type named by the word typed comes before a note that opens nothing,
   RADIANS lists the Angle setting first, and EDEXCEL has one row, which opens My Subjects at once (`bf6c2f11a` for the last two).

   ![](../shots/v200ux/question-names.png)
5. **Tips have a blue i, not the red triangle** (`f1b44d203`), and Show Working says so when there is none.

   ![](../shots/v200ux/tips.png)
6. **System's lists of CG100+ open on the current choice** (`33a7b8b83`). OK OK to look at Power Mode switched it to Battery Saver. Casio's own lists still open on their
   first row, as Casio's do.

   ![](../shots/v200ux/open-on-current.png)
7. **One letter size in a subject's lists** (`827e10a39`): they went smaller on some pages, for one long name.

## The jobs

"Before" is `main` as it was when this began. Keys are counted from HOME, HOME not counted.

| Job | Before | Now | Casio's OS |
|---|---|---|---|
| 3/4 + 2/5 | 10 | 10 | 10 |
| 11/3 as a decimal | 7 | 7 | 7 |
| √50 simplified | 5 | 5 | 5 |
| sin 30° | 5 | 5 | 5 |
| Degrees to radians, then sin π/6 | 12 | 12 | 12 |
| Find the setting for radians | 11 | **10** | can't |
| 10C3 | 8 | 8 | 8 |
| 3x10^8 / 2 | 8 | 8 | 8 |
| Store an answer in A, use it | 12 | 12 | 12 |
| Get back a line cleared with AC | 9 | 9 | can't |
| Copy an answer down | 12 | 12 | can't |
| Integral template | 4 | 4 | 4 |
| Prime factors of 360 | 7 | 7 | 7 |
| Differentiate x³ | 11 | 11 | can't |
| Integrate x² | 14 | 14 | can't |
| Solve x²-5x+6=0 with its method | 17 | 17 | can't |
| Quadratic in Equation | 12 | 12 | 12 |
| Its method | not there | **14** | can't |
| Simultaneous equations | 17 | 17 | 17 |
| Solver: x²=5 | 11 | 11 | 11 |
| Every root of sin x=0.5 | 15 | 15 | can't |
| x²-5x+6>0 | 11 | 11 | 11 |
| Draw x²-4x+1 | 11 | 11 | 11 |
| Its roots | 14 | 14 | 14 |
| Table of x² | 5 | 5 | 5 |
| Find sin by its name in a graph row | not there | **7** | can't |
| Table of a sequence | 4 | 4 | 4 |
| Two cells | 7 | 7 | 7 |
| Mean and SD of 3, 5, 8 | 9 | 9 | 9 |
| Binomial P(X≤3), n=10, p=0.5 | 14 | 14 | 14 |
| Normal P(X≤110) | 18 | 18 | 18 |
| A coin | 2 | 2 | 2 |
| Loan payments | 2 | 2 | can't |
| SUVAT with its method | 18 | 18 | can't |
| Hypothesis test form | 12 | 12 | can't |
| Stationary points | 19 | 19 | can't |
| Tangent to a curve | 11 | **9** | can't |
| Triangle form | 11 | 11 | can't |
| Area under a curve | 6 | 6 | can't |
| Solve a triangle: a form to its end, EXE each time | 26 | **25** | can't |
| Moles | 7 | 7 | can't |
| Magnification | 15 | 15 | can't |
| Percentage uncertainty | 13 | 13 | can't |
| g in the constants | 9 | 9 | can't |
| Iron in the periodic table | 6 | 6 | can't |
| Change to Edexcel | 13 | **12** | can't |
| Theme, by its name | 8 | 8 | can't |
| Theme, by the menus | 8 | 8 | can't |
| Full Screen | 9 | 9 | can't |
| Language | 7 | 7 | 7 |
| Auto Power Off | 8 | 8 | 8 |
| Look at Power Mode, change nothing | 15, and OK OK changed it | **14** | can't |
| Question on HOME | 15 | **5** | can't |
| My Subjects | 4 | 4 | can't |
| The tour again | 6, by search only | **2** | can't |
| Help | 3, a hidden key | **2** | can't |
| Back to Casio | 2 | 2 | can't |
| The app used before | 3 | 3 | can't |
| Link, for the cable | 2 | 2 | can't |
| My files | 10 | 10 | can't |
| A new Python script | 1 | 1 | 1 |

`cgos/tests/v200uxtasktest.py --table` prints them with their keys.

## What else changed

- **Polynomial's result has its method** under TOOLS, as the Solver's and Calculate's have it, and says so in grey (degree 2 and 3 with real roots).

  ![](../shots/v200ux/polynomial-working.png)
- **SHIFT CATALOG is the search** in Graph&Table, Recursion, Spreadsheet and Num Ineq too. There it opened the plain Catalog, where each letter of a
  word picked something.

  ![](../shots/v200ux/search-in-apps.png)
- **EXE in a question's form** goes past Accuracy to Execute, as in the science forms. OK opens its list.
- **HOME keeps its lit icon** when Question comes or goes; it lit the one next to it.
- **Key F** picks the sixteenth row of a list, and Geometry's tiles A to E take their key without ALPHA: the badges were there, the keys did nothing.
- **RENAME, DELETE, FREE SPACE and TURTLE** find Memory and Python in HOME's search; two of them found nothing.
- **A theme's name** opens with the cursor after it.
- **cg100-remote** names 2.0.0.
- A letter in the search costs what it did, but for the third one: about a third more work, about what opening the search takes.

Every new screen, in the three themes: [Amber](../shots/v200ux/sheet-amber.png), [Femboy Dark](../shots/v200ux/sheet-femboy-dark.png), [OLED](../shots/v200ux/sheet-oled.png).

![](../shots/v200ux/sheet-amber.png)

## Notes that came in while it ran

- Question on HOME to System > CG100+: done. CAS on HOME goes beside it with its own job.
- Link and the cable's box are on `main` and in the jobs (Link: LEFT OK). None of the other running jobs was on `main` at the last merge.
- All six critiques were read. Taken from them, because it is about one thing being the same everywhere: tips drawn as errors, the tour's endless OK,
  lists that open on the wrong row, SHIFT CATALOG, the letter keys A to F of long lists and of Geometry's tiles, the theme's name, Polynomial's working,
  a Show Working that did nothing, System > CG100+ with one row, words the search didn't know. The rest is for their own jobs.
- The Question icon wasn't touched.

## What is left

- **Simultaneous has no Show Working**: `simult()` doesn't write steps yet.
- **SETTINGS on HOME** is Casio's Website page. Somebody looking for settings has to know System; the search finds each one.
- **The search opens on symbols** (sum, modulus, greater than). A first list of what a new owner looks for would be better, but needs a decision.
- **Two Differential Equations, two Constant Accelerations, two Triangles**: a Question form and an older screen or command for the same job, with different output.
  Merging them is maths work, not wording.
- **Financial's cards and its Mode list** have different names (Loan payments, Amortization): the second is Casio's.
- **sin 30 = 0.5 but sin(π/6) = 1/2** is how Casio does it.
- The opt1, pfix4 and ux frames of some searches were recorded again: the lists have the rows found by their beginnings at the end, and tips have the blue i.

## For Criftal

- MOLES lists the Moles form only once Chemistry is ticked. With maths alone it shows Avogadro's constant and "Other subjects (7)": as meant, but a
  student who skipped the question may not look there.
- Nothing in the papers or the science content was changed.

## How it was checked

- The simulator, in Amber, Femboy Dark and OLED with Full Screen, in Light where it is compared with Casio's; every new screen was looked at.
- `costtest`: the same 22 keys over its baseline as `main`, none new.
- Core `CGOS.g3a`: 1.86 MB of 2 MiB. This job adds 6 KB: the search's beginnings, HOME's TOOLS list and the new rows. `main` had already grown 14 KB since the size was
  last recorded, so together they passed `sizetest`'s 1 %; it is recorded again.
- The first run of the suites found 13 below their baseline. Nine counted keys through a list or form that behaves differently now on purpose
  (it opens on the current choice, its rows moved, EXE passes Accuracy); two were recorded pictures; one was the size above; one was a real fault, mended (SIGN
  listed Binomial Test again).
- New: `v200uxtasktest` (100 checks), `v200uxsearchtest` (21). The lines to look at on a real calculator are in the maintainer's list.
