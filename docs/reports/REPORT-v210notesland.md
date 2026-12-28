# v210notesland: every subject's notes on main, and in the ordinary build

851 topics in seven subjects (Maths 94, Further Maths 180, Biology 102, Chemistry 110, Physics 173, Computer Science 97, GCSE Maths 95), with every formula drawn. `./build.sh cgos` now makes
their files, and parts.json tells an installer which subject each belongs to.

![The icon Notes, a subject's groups, a word found in HOME's search](../shots/v210notesland/notes.png)

## To decide: the storage of a normal calculator

With the notes, everything that is ticked by default is 5,775,004 bytes. A calculator without the 15 MB unlock holds 4,718,592. One person's subjects mostly fit; **A-level Maths, Further Maths and
Physics together are 98 KB too much**, unless Python with numpy (182 KB) or Geometry and Financial (127 KB) stays off. Maths, Further Maths and Computer Science leave 106 KB. The table is in
docs/PARTS-FORMAT.md. An installer has to add up what is ticked; copying every file by hand no longer works there.

## What build and release must know

| File | Bytes | Topics | Goes with |
|---|---|---|---|
| CGNMATHS.CGP | 129,444 | 94 | maths |
| CGNFURTH.CGP | 239,988 | 180 | further |
| CGNBIO.CGP | 186,236 | 102 | biology |
| CGNCHEM.CGP | 178,136 | 110 | chemistry |
| CGNPHYS.CGP | 280,288 | 173 | physics |
| CGNCS.CGP | 150,092 | 97 | computing |
| CGNGCSE.CGP | 101,472 | 95 | gcse |
| together | 1,265,656 | 851 | |
| CGNOTES.CGP (what draws and searches them) | 28,324 | | everyone: "required": true |

- Each is in parts.json with "default": true, "needs": CGNOTES.CGP, and the subject, level and boards of the subject's tools. It stands behind the tools, because an installer names a subject
  after its first file. Casio Unlocked's own list maker (`tools/cgplus-list.py` of its v220osclean branch) took this build's parts.json as it is; no installer was built or started.
- They have the mark `CGNOTE_1` and no code, so a file fits every build of 2.1.
- The three GCSE sciences have no notes on main yet. Their entries are ready and come into parts.json with their files.

## Item by item

| What was wrong | What changed | Checked by |
|---|---|---|
| The notes were on calc-28, not on main | calc-28 is merged. Main had nothing newer | all suites below |
| calc-28 did **not** have the links between the practicals and their topics: they were only on v210pract-private | That branch is merged too: RP1 to RP12 of Biology, Chemistry and Physics are linked from a topic and link back. Two conflicts: the same link twice in physics 3.6.1.3, and `cudb.c`, where calc-28's version does the same | `v210practicaltest`, 2 new checks |
| Chemistry 0.8: the table was still too wide (416 of 384 pixels), "chromatography" broken in two. `v210notestest` can't have been 268 of 268 with it | K_w and pK_a have rows of their own, and the row is called TLC. It now also has the larger letters | `v210notestest` 268 of 268; looked at in all three sizes |
| `latetest`: the pack with the largest letters for maths was never opened. The keys were meant to open Simple Harmonic Motion; with all of Physics they stopped at a list, so none of the page's own ways was tried. One way (UP to the last link) never got there, not even with a single topic | It has a file with that topic alone, and says so when the keys don't get there | `latetest` 3801 of 3801, 3 checks more |
| No build made the subjects' files | `tools/notes-files.py`, from build.sh. The names of the forms come from a simulator of the same source, which is built if need be; without CASIO's OS image, from the stand-in: the same bytes | `v210notesbuildtest` (new, 31) |
| With a simulator that didn't start, `notes.py build` made files without any link to a form, and said nothing | It stops and says why | `v210notesbuildtest` |
| `public.txt` had some suites two or three times | One line each | `run.sh --public` |

`notes.py check` on every folder: nothing WRONG.

![Chemistry 0.8 before and now](../shots/v210notesland/chemistry-0.8-before-after.png)

## Why the build makes them

- **Made by the build** (chosen): what is sent is always of the notes and the forms of that commit. It costs about 3 s a build, and one build of the simulator when the source changed.
- Kept in the repository as files: nothing to build, but 1.3 MB more in the history at each change, and links go stale when a form is renamed.
- Made by the release script only: then the suites and the nightly builds never see what people get.

## The suites

`run.sh --touched` chose every suite, the 54 slow ones too, and all are at baseline. Four count more now and their baselines went up: `partstest` 535 and `partsgiactest` 391 (they check the
notes' files as they do every part), `crithomefixtest` 238, `resetalltest` 235. The four builds have no errors.

## Not done

- **Nothing was run on a real calculator by this job.** One line is added to DEVICE-TODO.md.
- No branches in other repositories. There were no notes in the inbox.
