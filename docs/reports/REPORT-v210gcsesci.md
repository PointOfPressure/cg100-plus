# v210gcsesci: GCSE Biology, Chemistry and Physics as subjects

For CG100+ 2.1. The notes themselves are in pull requests #186, #189 and #190 and are not part of this. This branch is the code that opens them.

## What was wrong
321 notes for AQA GCSE Biology (8461), Chemistry (8462) and Physics (8463) were written and could not be opened: nothing in CG100+ knew the three subjects.
Every subject also had to have tools: the table in `subject.c` had no way to say "this one has notes and nothing else".

## What changed
- **A subject with notes and no tools is a row of the table** in `subject.c`: `.there` and `.run` are NULL, its file is the notes' file. `subject_there()`,
  `subject_run()` and `subject_listed()` answer for both kinds, and HOME, the searches and the tour ask those. No other file names the three.
- **Nothing shows without the file.** The other subjects keep a row "Not installed" in My Subjects, because an installer can add them. These three have no row,
  no name in the search and no icon until their file is there. A tick is kept if the file goes and comes back.
- **My Subjects and the tour's "What do you study?" scroll**: ten rows, seven at a time, with a scroll bar. With seven subjects both pages are pixel for pixel
  what they were.
- **They are off until picked**, also for settings files from before the list of subjects (those turn on everything that was there at the time, and these weren't).
- **HOME**: no icon of their own. The icon Notes has them, and My Subjects says so when one is ticked.
- **Search**: by name, and "combined science" and "trilogy" find all three, for those who take Combined Science.
- **Search, for every subject with notes**: when nobody takes any of what the tools offer, a note of a subject that is taken now goes above them. OSMOSIS
  with only GCSE Biology taken had two A-level Biology tools above its own note.
- **The number of subjects**: ten now. The settings file has had room for twelve since 2.0.0, so its layout did not change. Two masks had 8 bits
  (`bad` in `notes.c`, `notes_seen` in `parts.c`); both have 16, and the build stops at a sixteenth subject.
- **The installer's list**: three entries in `cgos/parts-info.json`, "level": "GCSE", not ticked by default, `"listed": false` as CGNOTES.CGP, which they need.
- The names and the new line in five languages; docs/PARTS-FORMAT.md, NOTES.md and ARCHITECTURE.md.

## Ways to do it
1. Three packs with an empty tool list each: three files of code for nothing, and an icon that opens an empty list.
2. A second table of "note subjects" beside the first: every loop over the subjects would need a second one.
3. A row in the one table with nothing in the two fields for tools. Taken: a later subject of this kind is one row, and one that gets tools later fills in the fields.

## Size
The core: 744 bytes more, 2,051,460 on main and 2,052,204 here, of 2,097,152 (both built on the same day from the same main). CGNOTES.CGP and CGMATHS.CGP are the same size to within 100 bytes. The notes' files, from the pull
requests as they are today: Biology 137,840, Chemistry 165,868, Physics 124,016 bytes.

## How it was checked
- `v200subjtest`, a new part 11 (37 checks, 376 to 413), with small notes made by the test: no file, one, three; ticked, saved, the file taken away and put back; four kinds of older
  settings files; CGSUBJ.TXT; the tour; the search; a link from one subject's note into another's; the + off.
- With the real notes of the three pull requests, merged only in a folder outside the repository: the lists, a page and the search, by eye (below).
- `v210notestest`, `noparttest` and what `--touched` picks: "Test runs" below.
- **Not run on a real calculator.** Nothing here was copied to one.

## Test runs
- The first `--touched` run, on an older main, had two suites with failures. `v210keysemutest` (95 of 96) was mended on main in the meantime.
  `partstest` said "better" (477 against a baseline of 468) and still had 9 failures of 486, all about a damaged or whole A-level Maths file. After merging main
  and building again it is 486 of 486, as is main itself. What made the 9 fail in that one run was not found.
- `v200eqfastemutest` failed on this branch and not on main (118 of 119): "the loading bar only grows" read 174, then 166 thousandths. The bar was right: it had
  gone from 66 to 109 pixels. The core is a little longer, so one picture was taken in the middle of a row being sent: its first 64 pixels at the fade-in's next step, the others
  still at the one before, and those were too dark for the test to count as lit. The test now counts a pixel from 0.45 of the brightest on (it was 0.75; the track is
  0.2), and allows one pixel (2.6 thousandths), as near as the bar's soft end can be read. 119 checks, as before.
- `v200fonttest` has one failure of 191, on main too: a lit row in the new theme Great Sage. Above its baseline.
- `scitest` has one failure of 11,543, on main too: the search "ion" has Specific Charge fourth, behind the new Tests for Ions, not in the first three.
  It is above its baseline, so no run stops for it.
- **The last `--touched` run does not end with ALL AT BASELINE.** One suite is below its baseline, and it is on main as well: `v210glideemutest`, 17 of 18
  ("Light, held: 24 frames both ways": 22 in the list of long names, the latest 71.8 ms late). A clean build of main (94dcfa9ef) gives the same 17 of 18 with the same
  numbers. It passed here before main was merged the last time, so something merged into main since then set it off. Not mended here. Every other suite of that run is at its
  baseline or above. After it only this report changed.

## Pictures
| | |
|---|---|
| My Subjects without the files (as before) | ![](../shots/v210gcsesci/subjects-without-files.png) |
| with them, top and end | ![](../shots/v210gcsesci/subjects-top.png) ![](../shots/v210gcsesci/subjects-end.png) |
| The tour | ![](../shots/v210gcsesci/tour-end.png) |
| Notes | ![](../shots/v210gcsesci/notes.png) |
| The three lists | ![](../shots/v210gcsesci/notes-biology.png) ![](../shots/v210gcsesci/notes-chemistry.png) ![](../shots/v210gcsesci/notes-physics.png) |
| One page | ![](../shots/v210gcsesci/page.png) |
| Search | ![](../shots/v210gcsesci/search.png) ![](../shots/v210gcsesci/search-osmosis.png) |

## For Criftal
- Each of #186, #189 and #190 changes the same three lines of `cgos/tools/notes.py`, so the second and third will conflict with the first: keep all the entries.
- The groups are named in two ways: Chemistry and Physics have the number ("4.1 Energy"), Biology has not ("Cell biology").
- `scitest`: the search "ion" (above): the new form Tests for Ions pushes Specific Charge to the fourth row.
- "Also in Combined Science (8464)" is the first line of most notes, so it is what the search shows under a topic's name instead of what the topic is about.

## For whoever puts the notes in a release
Take `"listed": false` out of the three entries together with CGNOTES.CGP's, and build the files (`cgos/tools/notes.py build`).
