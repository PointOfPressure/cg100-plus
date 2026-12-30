# eActivity, Link, a password and more

This folder describes these additions to CG100+ and how to use them. Everything here is a CG100+ extra: with the
+ off, Casio's screens stay as they are (see "Checked" below).

| Page | What is in it |
|---|---|
| This page | HOME, the first-start pages, themes, popups, power off |
| [eactivity.md](eactivity.md) | eActivity: pages of text, calculations, pictures and strips; My files |
| [maths.md](maths.md) | Simultaneous (Curves) with every solution, big integers, menus while typing, Question's Type list |
| [system-link-password.md](system-link-password.md) | Password & Username, Link, CATALOG, Periodic Table |
| [science-memory-python.md](science-memory-python.md) | Science, Memory's file explorer and editor, Python 1.29 |
| [../g4e.md](../g4e.md) | the file format of an eActivity page |

## Where this replaces earlier screens

These are choices, not fixes. Each can be taken out on its own.

| Before | Now |
|---|---|
| System > User Name | Password/Username, on the same row |
| Database on HOME: Periodic Table, Physical Constants, My files, Formulae, Chemistry, Biology | Periodic Table and Science on HOME; the constants in CATALOG > Sci Constants; Formulae in CATALOG; My files in eActivity |
| Question on HOME: off until chosen, second cell | on until switched off, after E-CON5; its types are sorted into topics |
| Question's small icons (`xq_icons`) | a picture for each question type (`logos.c`, 17 KB packed) |
| Popup messages of one to three lines | the same up to three lines; longer ones wrap, the panel grows, then it scrolls |
| Prime Factorization in Calculate's TOOLS | in `FORMAT`, for long whole numbers too |
| Four of the LGBTQ+ themes with blended colours | plain stripes in the flags' own colours |
| A grey "TOOLS: Working" row under an answer | no row; `TOOLS` still opens on Show Working |
| CATALOG's search: the typed words centred in the title | "Search:" with a line to type on |
| Dark themes: the popup's shadow in the frame's colour | the shadow stays black, the frame is one line |

## HOME

![HOME, first and last page](../shots/casio/home.png)

- After Casio's apps come **Question**, **Link**, **eActivity** (once its two files are on the calculator) and **Science**,
  then Comp Science, GCSE Maths and CAS if they are on, and add-ins in storage. **Notes** is the last one, once a notes file is there.
- `ALPHA` and a cell's letter opens it: `ALPHA 7` is Question (M). The letters follow the order of the cells: one that isn't there (eActivity not installed, Question switched off) leaves no letter out.
- Exam Mode is not built yet and is grey. Opening it says so and stays on HOME.
- **E-CON5** is grey without its part file ([how to use it](../ECON5.md)).
- `CATALOG` searches every app, tool, formula and setting.
- With Country set to International, the apps are in the order of Casio's international models.

![An app that is not built yet](../shots/casio/coming-soon.png)

## The first-start pages

![The first-start pages](../shots/casio/first-start-1.png)
![Exam board and first choices](../shots/casio/first-start-2.png)

Seven pages, with the words that name these apps. `OK` goes on, `BACK` skips. When a password is set, choosing
Start in CG100+ asks for it.

## Themes and popups

![Femboy Dark](../shots/casio/femboy-dark.png)

- **Femboy Dark** is new: the Femboy theme's bars on a dark page, with its heart and sparkle on popups.
- In dark themes a popup has one light frame and Casio's black shadow.
- A message that is too long for its box wraps between words, or after a comma in a function's arguments. Past three
  lines the box grows. Past that, `UP` and `DOWN` scroll it.
- Typing a file's name: `ALPHA` goes from capitals to small letters to off, and `SHIFT` after it locks the case. The
  Python app's editor does the same. With the + off both work as Casio's do.

## Power off

- After an off inside one of Casio's apps, `ON` comes back to CG100+ when Start in CG100+ is on (`cgos/hook/offhook.c`).
- In Exam Mode the hook does not restart the OS, because a restart would lose what was typed.

## Checked

- **In the PC simulator, and in part in an emulator with Casio's OS.** These have not run on a real calculator.
- Some of the screens, side by side in Light and in Femboy Dark:
  [1](../shots/casio/light-and-femboy-dark-1.png), [2](../shots/casio/light-and-femboy-dark-2.png),
  [3](../shots/casio/light-and-femboy-dark-3.png), [4](../shots/casio/light-and-femboy-dark-4.png).
- The numbers for each suite, the sizes and what is not known yet are in
  [REPORT-casio.md](../reports/REPORT-casio.md).
