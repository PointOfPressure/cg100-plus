# V210BOARDS: exam boards in the engine of the science forms

The forms of Chemistry, Biology and Physics can now differ by exam board. Nothing changes on the calculator yet: subject.c still offers AQA only,
and each subject's own branch switches its boards on. `cgos/src/sci.h`, HOW TO ADD A BOARD, says how rows are written; this is why it is so.

## What was chosen

- **Marks inside the texts** (`"Titration" FOR_OCR "Acid-Base Titration"`), not a second table. The core keeps a copy of every form's name and
  search words; a mark costs it 2 bytes and the text, a table of its own 20 to 45 bytes a row. One rule holds for names, notes, rows, units, options,
  equations, pages and lines of working.
- **Numbers** in rows of the form (`SCI_BY`), **constants** in one table a subject (`.k`, with the Ar and the rounding rules of a sheet in it).
- **A course is a level at a board**, one bit of six. A GCSE lists only forms that have its mark. A GCSE subject is one more row of `subj[]` in sci.c with
  the same tables; its forms get numbers of their own, and `SCI_MAX` (512) has to rise then.
- **A copy when a form opens.** It has the course's texts and numbers, so the code that draws and works out did not change. It is freed when the form closes.
- **A form in two topics** by board is two rows with the same fields. Moving a row would have needed code in the lists, the numbers and the searches.

## Since the engine is a part (v210sciengine)

- `sci_core.c`, in the core, has what the searches ask while no form is open: a subject's course (`course_of`), a text's part for it (`has_name`, `name_for`, `words_for`, `text_for`),
  `sci_form` and `sci_notes`. None of them calls the engine; `latetest` fails if one does. `sci.c` uses them by their old short names.
- `sci.c`, the part `CGFORMS.CGP`, has the rest: the copy of a form, the constants, the lists.
- Practise opens forms by way of `sci_io.inc`: it gets the course's copy too, and no form that the board doesn't have.
- **By name:** Practise and the notes look a form up by its name. A form that has another name at a board has no row Practise and no Topic Notes in its TOOLS there, and a link to it in
  the notes says "Can't open this". No form has one yet. The subject that gives a form another name has to look at this.

Two mistakes were mended with it:

- A form's memory was as big as its table was at the first board. At a board with more rows it was too small. It is made anew now.
- On `main`: a form, Search in its TOOLS, another form, BACK twice. TOOLS then had the other form's Practise. Now it is the first one's.

The rule of #179, an answer isn't made longer by noughts, starts at a sheet's `K_LEAST` where it has one.

## Checked

- AQA: the same keys in this simulator and in one of `sci-aqa-fixes` (#179: `main` and the AQA fixes): 3,426 runs, 86,039 keys (every form, solved cases, menus over them, searches, Practise,
  French and Italian, two themes, + off, random keys). No picture and no drawn text differs.
- Edexcel and OCR: no form has a line of its own yet, so the same keys have to give AQA's screens: 3,426 runs each, none differs.
- Edexcel and OCR against this branch before the merge (880c4c67): 382 forms and 1,334 solved cases. What differs is what #179 changed at AQA too: the notes of Kc and Kp, the fields of
  Precise Mr, 21 cases (9 answers without a nought at the end, 12 lines of working).
- `sciboardtest` 220 of 220. Two of its old lines had to follow #179: 2.0 mol of 24 dm3 is 48 dm3, not 48.0, and what shows `K_WHOLE3` is now 13 dm3 in mol (0.54, 0.542).
- GitHub's PC, every suite as far as it goes without CASIO's OS: 266 suites, 144,297 checks passed (`main`: 265 and 143,813). No suite has fewer
  than on `main`. At bec1b62b.
- `latetest` never closed the engine on GitHub's PCs: it took every address on the stack for a call in progress, and old ones lie there too. It goes by the calls that have not returned
  now, as a debugger lists them. A pointer planted on purpose is found.

## Sizes (bytes)

| | `main` (d892fa6d) | with #179 and #185 | |
|---|---|---|---|
| CGOS.g3a | 2,089,276 (7,876 left) | 2,038,736 (58,416 left) | -50,540 |
| CGFORMS.CGP | | 44,060 | new; 59,880 in memory while it is open |
| CGCHEM.CGP | 65,888 | 67,148 | +1,260 |
| CGBIO.CGP | 45,072 | 45,140 | +68 |
| CGPHYS.CGP | 74,336 | 74,456 | +120 |
| CGGCSE.CGP | 229,452 | 229,456 | +4 |
| the core and the parts, languages too | 8,220,452 | 8,216,396 | -4,056 |

The boards alone, over #185: 1,124 bytes in the core (before the engine was a part: 3.4 KB) and 1,780 in CGFORMS.CGP. CGCHEM.CGP grew by #179.

## Not done, not known

- Not run on a calculator, nor in the emulator (`partstest` and `latecodetest` need it).
- `scitest.py -b` compares a form that is row for row AQA's by its answers and its working. A line of working that is wrong for a board but the same as
  AQA's is not found that way: the board's own cases have to ask for it.
- The factor of a unit that all subjects share (sci.c's `SU_` lists) is the same for every board. A subject that needs another writes its own list.
