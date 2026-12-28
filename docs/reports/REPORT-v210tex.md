# v210tex: maths in notes looks like a printed book

The maths of what is read (the subjects' notes, their drawings, notes and sheets in My files) is in TeX's letters, set by TeX's rules. A switch, **Bold Maths**,
makes it heavier. Calculate, the apps, forms and lists are as they were.

![before and now](../shots/v210tex/before-now.png)

## A better path

**An engine of its own, not TeX's letters in Casio's boxes.** Three ways were compared:

| | Why (not) |
|---|---|
| Put TeX's letters into v210typeset's table `face_t` (math2d.c) | Its letters stand in Casio's cells. Slanted letters lean out of them, and TeX's spaces depend on what stands on both sides. It would also stay in the core, which has little room |
| **`tex.c`: a second way through the same formula, in CGFONT.CGP** (chosen) | TeX's own rules, one pass, nothing measured twice. The core only asks "is TeX on?" in three places. Without the part, Casio's drawing is still there |
| Pictures made on the PC | Not for My files, not for three sizes and every theme |

The cost: a new form of maths has to be added in two files (`math2d.c` and `tex.c`). `v210textest` finds one that is only in the first.

**Help and lessons have no maths in them**, only text, so nothing changes there. Documents (experimental) keep Casio's letters: they are worked in, not only read.

## Per item

| | What was wrong | What changed | Checked by |
|---|---|---|---|
| 1. Letters | Casio's screen letters, made for a calculation, not for reading | Computer Modern, made from the AMS's own Type 1 fonts by `tools/mktexfont.py`: letters slanted, numbers and names upright, vectors and matrices as below, Greek, all signs of docs/NOTES.md. Each is moved to whole rows, so its foot and middle are sharp. The small x is 7, 7, 8, 10 and 12 px high in the five sets, so what is raised is never under 7 | `v210textest` forms, sizes |
| 2. Set as TeX does | Even spaces, brackets and signs of a few fixed sizes | Room round = + − and names, none in a product; ∫ ∑ ∏ with their ends; brackets, bars and roots as high as what they hold; fractions full size on their own line, small in a sentence; a formula in a sentence on the words' base line, as high as the words | `v210textest` rules, sizes |
| 3. Heavier | | **Bold Maths**: in TOOLS of a note and of My files, under Text Size; in System > Display Settings, under Smooth Text; HOME's search finds it. Off to begin with. The open page changes at once and nothing moves. In all five languages | `v210textest` heavier, `v210notesemutest` |
| 4. Themes | | Looked at in all 43. The thin letters' lines stand out at least 8.6 to 1 (Retro; Amber 11.8, OLED 16.3), so **no theme had to be made darker** | `v210textest` themes |
| 5. Its place | | In CGFONT.CGP. Without it, or with Smooth Text off: Casio's letters as before, and no Bold Maths row | `v210textest` off, `partstest` |
| 6. Speed | A page of formulas: 17 ms | Thin: 17 ms, Bold Maths: 37 ms, wanted: 100 | `v210notesemutest` |

- Vectors: `vec(a)` is bold and upright, as print has it. With Casio's letters it is still underlined. A matrix's own letter (M) is slanted, as typed: nothing in a note says that M is a matrix.
- Bold Maths thickens the thin letters while drawing. A second set of letters would be 93 KB, over the 40 KB allowed.
- The font is under the SIL Open Font License 1.1. Its text is `docs/licences/AMSFonts-OFL.txt`; NOTICE.md, README.md and Version > Licence name it. The licence reserves the fonts' names, so ours don't bear them.

## Pictures

Light theme, thin and Bold Maths:

![light](../shots/v210tex/light.png)

Dark theme:

![dark](../shots/v210tex/dark.png)

Small, Normal, Large:

![sizes](../shots/v210tex/sizes.png)

Every theme, thin and Bold Maths:

![themes](../shots/v210tex/themes.png)

## What it takes

| | Before | Now |
|---|---|---|
| Storage: CGFONT.CGP | 127 KB | 239 KB |
| Memory, a page with maths, Small | 75 KB | 165 KB |
| ... Normal | 94 KB | 229 KB |
| ... Large | 125 KB | 315 KB |
| Memory, a page without maths in My files | | as before: the letters aren't opened |
| A topic opens (emulator) | 107 ms | 191 ms, once; limit 250 |

**The 112 KB count.** All parts together already didn't fit a calculator without the 15 MB unlock, and now fit a little less. On OS 02.00 the self-test's emulator run
needed one more part left out (Geometry) to have room.

There are 30 packs in the parts now, and 32 places for them (`PARTS_MAX`). The next jobs will need more places.

## All notes there are

631 notes of the other branches (only read, none of their text is here), both boards, three sizes: all 3,253 formulas are set by `tex.c`, none falls back to Casio's letters, and
none is too wide.

## Found on the way

- The emulator suites' settings file couldn't hold settings past the 107th (`v200animemu.py`): it can now.
- `v210notesemutest`: the drawing of the example note is on the page before, because the formulas above it are lower than they were.
- **Red on main without this job** (tried at main's own commit): `v210glideemutest` "Light, held" (a frame comes 51 ms late there, 72 here); `scitest` "search 'ion'"; `v200fonttest` "Great Sage: a lit row".
  The last two are hidden there because those suites count as "better than their baseline".

## For Criftal

- `$[H^+]$` can't be read: a + after ^ needs brackets or the sign ⁺. `$[H⁺]$` is right, and upright.
- `$v_max$` is v with a low m, then "ax". `$v_(max)$` is right, and upright.
- Units inside a formula go in quotes: `9.81 "m s⁻¹"`.

## Not done

- **Not on a real calculator.** The lines for it are in DEVICE-TODO.md. The emulator has no waits for memory: a real one is about twice as slow.

No other repository was changed.
