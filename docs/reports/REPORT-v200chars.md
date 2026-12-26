# v200chars: every character in people's own files is shown

In a note, "é" was "e", and "ł", "Ω", "₂" and "⇌" were "?". In Python they were gaps. Now each is itself, in Casio's style: from Casio's own font where it has
the character, drawn by us where it doesn't. What nobody can draw is an empty box, one for each character seen. No "?" stands for a letter any more.

- 1678 characters are known. 204 of them Casio does not have: 95 are drawn, 109 are Casio's letter with an accent of ours.
- **The text editor loses nothing**: a text with all of them, emoji, Chinese and broken bytes is opened, a line typed, saved: every byte is there.
- Test: `v200charstest` (134 checks, simulator). **Nothing here has run on a real calculator.**

![](../shots/v200chars/note.png)

## A better path

**File names.** `élève.txt` is right now, but `żółw.txt` or `O₂.txt` still can't be opened: `lib/files.c` gives names on as Latin-1, with "?" for any letter
past it, and a "?" can't be opened. The list shows a box there and says to rename the file on a computer. If `lib/files.c` gave names on as UTF-8 and turned them back for the OS, all of
them would open. That is a change to the base, which the SDK needs too, and every slow suite; so it is not done here.

## What changed, by place

| Place | Before | Now |
|---|---|---|
| Notes, headings, bold, tables, titles in My files | accents dropped, the rest "?" | all shown |
| Maths between `$` in a sheet | a line with λ, ≤, ½ or ² was left as typed, dollars too | drawn as maths; ½ is a fraction |
| Search in My files, in a file, HOME's | "eleve" found "élève" | also "zolw" for żółw, "O2" for O₂, "1/2" for ½ |
| File and folder names in Memory | é was e, others "?" | é is é; letters past Latin-1: a box (above) |
| Text editor | as in a note: e for é, "?" for the rest | all shown; DEL and the arrows take one character as it is seen, a family of emoji too |
| Python, editor and shell | gaps, two or three for a letter | all shown, one column each |
| casioplot `draw_string` | gaps | medium and large: all; small: letters with accents only, that font has no more |

![](../shots/v200chars/places.png)

(Left before, right now: the list, a table, a sheet, Python's editor and shell, the text editor.)

- **A Mac writes é as e and an accent**: joined first. Of two accents on a letter, those that can be drawn stay.
- **Bytes that are not UTF-8** are read as Windows's letters: "£5" and "café" from Notepad or Excel come out right. They were "?".
- **Three things look different on purpose**: `•` is a dot (was `*`), curly quotes are curly, `…` is one character.
- With the + off nothing changes: Casio's screens, and Python's, are as they were.

## Ours

![](../shots/v200chars/ours.png)

Drawn by hand on Casio's grid: 18 rows, lines 2 wide, small letters 9 high, capitals 13. Nothing is taken from another font. The codes start with E8, which
no character of Casio's does. `tools/mkchars.py` holds the drawings and the whole list, and writes `src/chars_map.h` and `src/chars_own.h`; `--list` prints it.

## Still a box

Looked for in the code pages of Windows, Mac and DOS for Europe, and in Unicode's blocks of signs:

- Emoji, Chinese, Japanese, Korean, Arabic, Hebrew. They need fonts far bigger than this.
- Serbian and Macedonian letters (ђ ћ љ њ џ), and ₹ ₽ ₺ ₩.
- Rarer signs: ∄ ≉ ≮ ≯ ⊙ ⟦ ⟧, notes of music, ☺ ⚠.
- In maths between `$`, what only we draw except fractions: `$ħ/2$` stays as typed, because the big font of maths has only Casio's.

## To know

- **`len("é")` is 2 in Python here**, and "é"[0] is half a letter: this MicroPython counts bytes. It was so before; only the picture is new.
- The core is 1,916,772 bytes, 20,700 more than `main`'s: 17 KB of tables and drawings, the rest code. 180 KB are left under 2 MiB. `sizes.txt` has the
  new size: it can't go in a part, because notes, names and Python need it at any time.
- Drawing text takes no longer: plain letters skip a step they went through before (a letter typed in HOME's search costs as much as on `main` or a little less).

## How it was checked

- **Nothing blank, no "?", no box**: each character is sent through and must leave ink, inside its width. No two of ours are the same.
- **Right, not only there**: every Casio code beside the same character of a PC's font, looked at one by one, all right. (A row of signs that was one off had been found before that, by the check for blank ones.)
- **The editor**: the whole list, accents apart, broken bytes, typing at the start, in the middle and at the end, cut and paste; 40 random places with DEL against a model.
- **Broken files**: the fuzz test of My files' readers (`v1dbtest`, with the address checker) passes.
- Six frames of four suites were recorded again, each looked at beside the old one: £, é, boxes for "?", the quotes and the dots.
  In `v101filestest` the expected words changed the same way.

Inbox notes: none came. Branches in other repositories: none. `lib/` is untouched.
