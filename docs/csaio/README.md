# eActivity, System, Link, a password, and the rest of this branch

This folder describes what this branch adds to CG100+ and how to use it. Everything here is a CG100+ extra: with the
+ off, Casio's screens stay as they are on `main` (see "Checked" below).

| Page | What is in it |
|---|---|
| This page | HOME, the first-start pages, themes, popups, power off |
| [eactivity.md](eactivity.md) | eActivity: pages of text, calculations, pictures and strips; My files |
| [maths.md](maths.md) | Simultaneous > Any, big integers, menus while typing, Question's Type list |
| [system-link-password.md](system-link-password.md) | System, Password & Username, Link, CATALOG, Periodic Table |
| [science-memory-python.md](science-memory-python.md) | Science, Memory's file explorer and editor, Python 1.29 |
| [../g4e.md](../g4e.md) | the file format of an eActivity page |

## Where this replaces what is on `main`

These are choices, not fixes. Each can be taken out on its own if the maintainers prefer the screen on `main`.

| On `main` | Here |
|---|---|
| System's list and pages | our list, with pictures and values on the rows; every setting on `main` is still there |
| Database on HOME: Periodic Table, Physical Constants, My files, Formulae, Chemistry, Biology | Periodic Table and Science on HOME; the constants in CATALOG > Sci Constants; Formulae in CATALOG; My files in eActivity |
| Question on HOME: off until chosen, second cell | on until switched off, after E-CON5 |
| Question's small icons (`xq_icons`) | a picture for each question type (`logos.c`, 17 KB packed) |
| Popup messages of one to three lines | the same up to three lines; longer ones wrap, the panel grows, then it scrolls |
| A grey "TOOLS: Working" row under an answer | no row; `TOOLS` still opens on Show Working |
| CATALOG's search: the typed words centred in the title | "Search:" with a line to type on |
| Dark themes: the popup's shadow in the frame's colour | the shadow stays black, the frame is one line |
| Exam Board, Digits: rows in Calculate's Settings and System | Exam Board stays in Calculate's Settings; Digits is in System > CG100+ |

What `main` gained lately and this branch keeps: Country, Edexcel's question types, off and on at once, HOME's search, Python, Recent, undo and redo, the copy offers, Large
Text, Colour-blind Safe, Menu Animations, custom themes, Edexcel, and PGUP and PGDOWN in lists.

## HOME

![HOME, first and last page](../shots/csaio/home.png)

- After Casio's apps come **Question**, **Link**, **eActivity** and **Science**, then add-ins in storage.
- `ALPHA` and a cell's letter opens it: `ALPHA 7` is Question (M).
- Apps that are not built yet (Exam Mode, E-CON5) are grey. Opening one says so and stays on HOME.
- `CATALOG` searches every app, tool, formula and setting.
- With Country set to International, the apps are in the order of Casio's international models.

![An app that is not built yet](../shots/csaio/coming-soon.png)

## The first-start pages

![The first-start pages](../shots/csaio/first-start-1.png)
![Exam board and first choices](../shots/csaio/first-start-2.png)

Seven pages, shown once after installing. `OK` goes on, `BACK` skips. The last page sets Theme, Full Screen, Power Mode,
Start in CG100+ and Question on HOME. When a password is set, choosing Start in CG100+ asks for it.

## Themes and popups

![Femboy Dark](../shots/csaio/femboy-dark.png)

- **Femboy Dark** is new: the Femboy theme's bars on a dark page, with its heart and sparkle on popups.
- In dark themes a popup has one light frame and Casio's black shadow.
- A message that is too long for its box wraps between words, or after a comma in a function's arguments. Past three
  lines the box grows. Past that, `UP` and `DOWN` scroll it.
- Typing a file's name: `ALPHA` goes from capitals to small letters to off, and `SHIFT` after it locks the case. The
  Python app's editor does the same. With the + off both work as Casio's do.

## Power off

- A cable plugged in while CG100+ is open no longer turns the calculator back on straight after `SHIFT AC`
  (`lib/power.c`). The cause: the OS notes the cable for its own key loop, which an add-in never runs.
- After an off inside one of Casio's apps, `ON` comes back to CG100+ when Start in CG100+ is on (`cgos/hook/offhook.c`).
- In Exam Mode the hook does not restart the OS, because a restart would lose what was typed.

## Checked

- **In the PC simulator only.** This merged version has not run on a real calculator.
- With the + off, 477 key sequences were compared with `main`. All end on the same screen but those on the Exam Mode page,
  where the message has other words.
- 48 screens were looked at side by side in Light and in Femboy Dark:
  [1](../shots/csaio/light-and-femboy-dark-1.png), [2](../shots/csaio/light-and-femboy-dark-2.png),
  [3](../shots/csaio/light-and-femboy-dark-3.png), [4](../shots/csaio/light-and-femboy-dark-4.png).
- The numbers for each suite, the sizes and what is not known yet are in
  [REPORT-csaio.md](../reports/REPORT-csaio.md).
