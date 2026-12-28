# v210nphys: the notes for A-level Physics (AQA 7408)

For 2.1. The whole course as notes to look things up in: the core (3.1 to 3.8), all twelve required practicals and all five options (Astrophysics, Medical physics, Engineering
physics, Turning points in physics, Electronics). They are for revision and past papers at home. Only files in `cgos/notes/physics/`; no code was changed.

**161 notes with 185 drawings, 266,528 bytes packed** (CGNPHYS.CGP). They are in no release yet: `docs/reports/REPORT-v210notes.md` says what that needs.

Pictures, from the simulator: [the core](../shots/v210nphys-private/core.png), [practicals](../shots/v210nphys-private/practicals.png), [options](../shots/v210nphys-private/options.png),
[pages the papers added to](../shots/v210nphys-private/new.png), [finding a note](../shots/v210nphys-private/finding.png).

## A better path
- **One question for the reviewer.** In June 2025 the Astrophysics mark scheme (03.3) credits type 1a supernovae that are "brighter" than expected as evidence for dark energy. The board's own
  guide and the standard physics say **dimmer**, and so does the note (3.9.2.6).
- **The notes check could catch cut tables.** A table wider than the page loses its last column and `notes.py check` says nothing. Eight tables here had it. They were found with a changed copy
  of the simulator, which isn't in this branch.

## What a note has
The short answer first, then the equations with symbols, units and "given" or "learn", definitions in the words that earn the mark, a worked example, the usual mistakes, a drawing where
one helps, and links to the matching form and the next topics. Four more notes are about the papers: command words and marks, maths and graphs, practical questions, and what the booklet
gives.

Words and drawings are our own. Nothing is copied from a specification, mark scheme, book or website.

## Is it complete?
- **The specification:** every point is ticked off against a note; none is left.
- **June 2025, every paper and all five options, 195 question parts.** About 172 had what they need in the notes at first; about 23 had a gap, now filled. The option papers (73 parts)
  had been read while the options were written, so they were no blind test.
- **June 2024, Papers 1, 2 and 3 Section A, 122 parts, not looked at before:** about 25 small gaps, all filled. Its option papers weren't checked, and no third year was.
- How: for each part, the idea its marks are for was looked up in the note where it belongs. The first counts are estimates, and no student has tried it.

## Is it right?
- Every note was read again from the start at the end, line by line, with the numbers of the worked examples. That was the writer's own reading, not a second person's.
- Physics that is uncertain isn't in the notes. There is one such point, the question above.

## Is it found?
Searches on HOME in the simulator, with Maths and Physics taken; the place is the one among the notes. Forms and tools can stand above them on the screen.

| Searches | Right note first | In the first three |
|---|---|---|
| 84 phrases from the topics, before mending | 76 | 80 |
| the same, search words added | 83 | 84 |
| 58 other phrases, before mending | 53 | 57 |
| the same, search words added | 54 | 58 |

Three of the 84 were mistakes in the trial, not in the notes: two expected the wrong note, and one had a digit the trial couldn't type.

## Tests
- `cgos/tools/notes.py check` on all 161 notes: nothing wrong. Its remaining warnings are short answers longer than one screen.
- One calculator build: 0 errors. CGOS.g3a is 2,029,852 bytes; the notes are not in it.
- Pictures of every kind of page were looked at, not every screen of every note.
- As the job asked, no suite and no emulator was run. **Nothing was tried on a real calculator.**

## Also
- The pilot note, Simple Harmonic Motion, wasn't written by this job. It got its number in the specification (3.6.1.2), its group, new last links and a paragraph on the graph of a against x.
- Notes from other jobs: the warning about tables that are too wide was acted on. No message came for this job.
- No branches in other repositories.
