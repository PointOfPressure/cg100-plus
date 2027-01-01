# v300worthfix1: wrong answers, notes and search put right

All 13 items of the job are done. Each was reproduced in the simulator first and has its test in
`cgos/tests/v300worthfix1test.py` (45 checks). Nothing was run on a calculator.

## Wrong answers
1. **Point Charges:** a charge smaller than an electron's in nC ("3.2e-19") is no longer answered: "The charge is in nC. Is it in C?",
   "LEFT on its row changes the unit". The unit is still the student's to choose.
2. **Transformer:** the four rows say rms, with "peak ÷ √2" as their hint.
3. **Rotating Coil:** "Mean emf over a whole turn 0 V" is among the answers.
4. **Impulse:** a mass over 100 kg is questioned ("Grams? 410 g is 0.41"). The unit already stands beside the number as it is typed.
   ![impulse](../shots/v300worthfix1/impulse-grams.png)
5. **Stationary Waves:** the string's mass and whole length are straight under mass per unit length.

## Notes
6. A long page starts with the list of its sections; EXE goes there. The page's text follows the list.
   ![long page](../shots/v300worthfix1/long-page.png)
7. After SHIFT AC and on again: the same page at the same line.
8. A search result that is a page of facts opens at the line that has the words.
9. Added, in our own words: electron capture needs the atom's orbital electrons; strain has no unit; the limits of closest approach;
   why assembly language is used; distributed processing, linked from functional programming to Big Data.
10. A tool with a note page: FORMAT opens it, and the form says "[FORMAT]: Notes" beside its title (where the title leaves room).
    ![key](../shots/v300worthfix1/form-notes-key.png)

## Search
11. A statistics command (InvChiCD) is never first for physics words. ![gamma](../shots/v300worthfix1/gamma-search.png)
12. "magnetic flux density" offers Force on a Wire and Charge in a Field. "file size" offers File Size and the Bitmap Images note;
    with Computer Science ticked, Physics' Digital Sampling is not offered for it (with Physics alone it still is).
    ![file size](../shots/v300worthfix1/file-size.png)
13. HOME 0 "Question": when no maths form or type leads, the ticked subjects' tools that have every word go first.
    ![question](../shots/v300worthfix1/question.png)
    This runs in Question only, so HOME's search is no slower.

## What it costs (please look)
- A form that has a note page now draws the hint at every key: about **3 ms a key** more in the emulator (10.4 → 13.5 ms on a GCSE form).
  Opening a Further Mechanics form also looks the note up: 376 → 421 ms to the last change. `v210perftest.txt` is moved to these numbers.
- The other lines moved in that file are Notes keys: the same keys now show the section list or a page further up, so they draw other
  screens. Scrolling a list in the dark themes takes about 76 ms (a text page there took 48).
- Dropping the "[FORMAT]: Notes" words would take the 3 ms back, but then only OPTN says the note is there.

## Tests changed, and why
- `latetest.py`, `v210notesemutest.py`: one PGDOWN more, past the section list.
- `gcseboard_alevel.txt`: recorded again; "density", "empty field" and "sexlinked cross" now list Charge in a Field in another place
  ("flux density tesla" are its words too).
- The new texts have their French, Spanish, Portuguese, Italian and Dutch lines.

Inbox: there was none for this job.
