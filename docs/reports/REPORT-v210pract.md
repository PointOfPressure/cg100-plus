# v210pract: AQA's required practicals, by Karanvir

36 pages, 12 each in Chemistry, Physics and Biology, from the pull requests #197, #198 and #199. They are in the notes as RP1 to RP12, checked, mended where something was
wrong, and written the way the other notes are. No inbox notes came for this job.

## A note for Karanvir (for the maintainer to post)

> Thank you, Karanvir! All 36 of your required practicals are in CG100+ 2.1, under your name. We checked each one against AQA's handbooks and most of it was right as you wrote it.
> We mended a few things (where the string's length ends, how long a root tip to cut, methylene blue and oxygen, for example), added drawn formulas, graphs, safety and links to the forms that do the sums, and moved
> the Biology ones to cgos/notes/biology. Every change is listed in docs/reports/REPORT-v210pract.md. More pages like these are very welcome.

## How they came in

- Merged, not squashed: every commit keeps its author, date and message. The files were renamed in a commit of our own: `RP7-oscillations.md` and so on, Biology's out of
  `docs/biology-practicals`.
- The oscillation practical was a section inside the topic Simple Harmonic Motion. It is a page of its own now, and the two link to each other.
- **#198 won't show as merged by itself.** Two of its commits had an ordinary mail address as the author's, which our check before a push refuses. They were made again with the author's own
  GitHub noreply address, the one on the other commits. Name, dates, messages and files are the same (compared: the same tree). Please close #198 by hand with a word about it. #197 and #199 are merged as they are.

## 1. The science: what was wrong

Read against AQA's specification and practical handbooks, all 36. Nothing is copied out of them.

| Page | It said | Now |
| --- | --- | --- |
| Physics RP1 | the length is measured from the bridge to the pulley | from the vibration generator to the bridge, the part that vibrates; with a drawing |
| Physics RP4 | a reference wire beside a wire that goes over a pulley | the reference wire belongs to the other method, two hanging wires: a section of its own |
| Physics RP7 | the release counted as oscillation one | the count starts at 0 |
| Physics RP8 | heat slowly | hot water that cools, as AQA has it; the tube is sealed at the bottom |
| Physics RP9 | charging and discharging, with one equation | both equations; the ln V line is the discharge's |
| Chemistry RP2 | m is the mass of the solution | of the water or solution, 1 cm³ as 1 g; readings go on to minute 10 at least |
| Biology RP2 | cut about 5 mm from the tip | the last 1 to 2 mm, where cells divide |
| Biology RP9 | methylene blue stood under "With oxygen" | oxygen turns it blue again, so the tube isn't shaken; a respirometer was promised and is there now |

Missing, and added:

- **Physics:** RP2 the gradient of w against D, and that 10 bright fringes have 9 spacings. RP3 the method with two light gates. RP4 taking the load off again. RP7, RP9, RP10 the result from the gradient.
  RP8 Boyle's law with hanging masses.
- **Chemistry:** RP3 the activation energy. RP5 letting the pressure out of the funnel. RP6 the tests with sodium and for halogenoalkanes. RP7 the second equation, the tangent at t = 0. RP8 a cell worked out.
  RP10 wet crystals. RP11 the colours at the start. RP4 no sulfuric acid before barium chloride. RP12 measuring from the pencil line.
- **Biology:** RP1 AQA's trypsin and milk. RP3 a dilution worked out, the graph. RP4 all at one temperature. RP6 sterile pipettes, plates upside down. RP8 what DCPIP does, what each control shows. RP10 a control.
  RP11 why a red filter. RP12 which sampling when.
- **Safety** on every page (Ethics for the animals in Biology RP10).

## 2. The standard of the other notes

The short answer first, one step a line, formulas drawn, and at the end the forms that do the sums. Karanvir's titles stay, and the wording where it was right.
Three drawings are new: the string (Physics RP1), the cooling curve (Chemistry RP2) and the osmosis graph (Biology RP3); and there are tables where a practical has two methods.

| Page | Before and after |
| --- | --- |
| Physics RP1 | ![](../shots/v210pract/physics-RP1-strings.png) |
| Physics RP9 | ![](../shots/v210pract/physics-RP9-capacitors.png) |
| Chemistry RP3 | ![](../shots/v210pract/chemistry-RP3-rate-temperature.png) |
| Biology RP2 | ![](../shots/v210pract/biology-RP2-root-tip.png) |
| Biology RP9 | ![](../shots/v210pract/biology-RP9-respiration.png) |

## 3. Finding them

![](../shots/v210pract/find.png)

- They stand together, last in the subject, RP1 to RP12, under "Required practicals".
- "practical", "required practical", "rp7", and what the practical is about find them, from HOME and in the subject.
- **"required practical 7" didn't work**: the search left out a number of one digit, and the page wasn't the first (or was not in the list). "required practical 7", "practical 7", "rp 7" and "rp7" now give that page of each
  subject taken (`src/notes.c`).
- **Languages:** none. The notes are in English only, all of them; pull request #196 translated the chemistry pages that are programs, not notes. So there is nothing here that others have and these lack.

## 4. Looking at them

`notes.py check`: nothing wrong on the 36, no warning in letters of normal size. In large letters two pages have more than one screen before the first heading (Chemistry RP6 and RP11: their tables).
Every page was looked at in normal, small and large letters, three in the OLED theme. For that `notes.py check` has `--letters small` and `--letters large`.

**That showed a fault of every note, now mended:** where a line ended at a bold word, the next line could begin with a space or with the comma (`src/cudb.c`). My files has it from the same place.

[small letters](../shots/v210pract/letters-small.png), [large letters](../shots/v210pract/letters-large.png)

## Tests

- New: `v210practicaltest`, 186 checks in about 5 seconds: every page is there with its number, words, safety and links; the list; 41 searches a subject from HOME; the science that was wrong; the lines in three sizes. With the old
  code 33 of them fail.
- It runs too when only notes change (`tests/groups.py`), beside `v210notestest` (225 of 225).
- `v210notestest`, `notestest` (97) and `groupstest` (105) pass.

Not run on a real calculator. Nothing here needs one: it is text and the search, the same code as in the simulator. So no line for the device list.

## Seen on the way

- `cgos/tests/public.txt` on `main` has some suites twice with different numbers (greatsagetest, groupstest, latecalltest, latetest, opt1test), from a merge. `run.sh --public --update SUITE` then drops lines of
  other suites, so the new line was put in by hand. Not mended here: which of the numbers is right needs a run of those suites.
- `docs/NOTES.md` calls `cgos/tools/notes.py` as a program, but the file isn't marked as one in git: `python3 cgos/tools/notes.py` works.

## Branches

`v210pract` in this repository. None in other repositories.
