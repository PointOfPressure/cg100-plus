# CG100+

Casio's OS for the fx-CG100, drawn again as an add-in, with exact answers, written working and tools for your subjects inside its apps.

<p><img src="docs/img/calculator.webp" width="1000" alt="Three fx-CG100 calculators running CG100+: the working of an integral, HOME, and a surface in 3D Graph"></p>

**[Install it with Casio Unlocked](https://casio.sayer.dev)** · [Discord](https://discord.gg/RHapgDBtj7) · [Build](#build) · [Contribute](#contribute)

For the Casio fx-CG100, also sold as Graph Math+, model 876. It runs on OS 02.20, which the installer writes for you.

The apps, menus and keys are the ones you know, with more inside them. Casio's own OS stays on the calculator beside it.

## What you get

### Exact answers, with the working

Integrals, derivatives, equations and series give exact answers. Press TOOLS and choose Show Working for the lines in between.

<p><img src="docs/img/working.png" width="792" alt="The working for the integral of x squared sin x, by parts"></p>

### Type the words in the question

On HOME, press CATALOG and type what the question asks for, like stationary points. Fill in what you are given. The answer comes with its method.

The letters printed on the keys type straight away. If you would rather have them in QWERTY order, press **TOOLS** in Search: the arrows and **OK** type on the screen, **EXE** goes to the list, and **TOOLS** again puts the keyboard away.

<p><img src="docs/img/solve.gif" width="792" alt="Typing stationary points on HOME, filling in a cubic, and reading its turning points and the method"></p>

### Maths

- **Question** opens on topics, each with its own short list and a picture for every type.
- **Simultaneous (Curves)**: 2 to 6 equations of any kind, with every solution (the first ten when there is no end of them).
- **Graph&Table**: an equation in x and y has a table and can be traced anywhere. Equations can be long, and graph lines are thick. [Report](docs/reports/REPORT-eqtable.md).
- **Long whole numbers** up to 2700 digits, with Prime Factorization in FORMAT.
- TOOLS and SETTINGS work while you are typing in a field.

<p><img src="docs/shots/casio/question-list.png" width="396" alt="Question's list of topics"> <img src="docs/shots/casio/curves-two.png" width="396" alt="Two solutions of a pair of curves"></p>

[More on the maths](docs/casio/maths.md).

### Choose your subjects

A-level Maths, Further Maths, Biology, Chemistry, Physics, Computer Science and GCSE Maths. Only the ones you tick are shown.

A-level Maths and Further Maths have AQA, Edexcel, OCR and OCR MEI: each with its own formulae, its rounding and its order of topics. [OCR's page](docs/exam-boards/OCR-MATHS.md) says what is different there, what was checked and what is not there yet. The sciences and Computer Science are made for AQA.

<p><img src="docs/img/subjects.png" width="792" alt="My Subjects, with a tick and an exam board for each subject"></p>

<p><img src="docs/img/titration.png" width="792" alt="A titration curve in Chemistry with its equivalence point"></p>

### CAS (experimental)

Algebra with letters on a page of its own: expand, factorise, solve, differentiate, integrate. Each line can use the ones above it. It is off until you turn it on in System, CG100+. Check answers that matter.

<p><img src="docs/img/cas.png" width="792" alt="A CAS page: x cubed minus 6 x squared plus 9x factorised, and an integral worked out"></p>

### Graphs and 3D

Graphs with their roots, turning points and where they meet, as exact values where there are any. Curves such as x²+y²=9 and inequalities can be typed as they are.

<p><img src="docs/img/graph.png" width="792" alt="The graph of y = 3x - x cubed with a root at minus root 3"></p>

3D Graph draws surfaces and turns them while you hold an arrow key.

<p><img src="docs/img/graph3d.gif" width="792" alt="A wavy surface in 3D Graph turning once around"></p>

Dyna Graph, Conic Graphs, Geometry, Financial, Statistics, Distribution, Recursion and Spreadsheet are there too, as on Casio's OS.

### Python

MicroPython 1.29, with files, statistics, fractions, json and more. Scripts written for Casio's Python still run, and so do compiled `.mpy` files. [What it can do](docs/PYTHON.md).

<p><img src="docs/img/python.png" width="792" alt="A Python script that prints the mean and standard deviation of five marks"></p>

### Your own files

Put notes, tables, pictures and PDFs on the calculator. They are in eActivity, My Files. Notes and tables can be searched for the words in them.

<p><img src="docs/img/files.png" width="792" alt="A page of biology notes from a PDF, with a labelled drawing of a cell"></p>

### Formulae

The formula booklet, the unit circle and exact values are in CATALOG, with the physical constants. The Periodic Table has its own icon on HOME.

<p><img src="docs/img/unit-circle.png" width="792" alt="The unit circle at 30 degrees, with exact values of sin, cos and tan"></p>

### eActivity, Science, sensors and a password

- **eActivity**: pages that mix text, calculations, pictures, live graphs, the work of other apps, and notes with LaTeX formulas, tables and moving drawings. It is a second add-in, `EACT.g3a`. [How to use it](docs/casio/eactivity.md).
- **Everything CG100+ has to read, as eActivity pages**: `.g4e` pages in folders by subject and grade. `python3 cgos/tools/allnotes.py FOLDER` makes them (build the simulator first).
- **E-CON5**: sensors on the 2.5 mm jack through an ESP32-C3 box you wire yourself, laid out after CASIO's data logger app: any channel number, your own sensor files, timed or manual capture, graph, table, lists and CSV. [How to use and wire it](docs/ECON5.md). Never run on a calculator or a board: measure the jack's voltage before connecting anything.
- **Science** and **Periodic Table** on HOME. Science has Biology, Chemistry and Physics in one place.
- **A password** for CG100+, asked at the start and after ON, with a recovery code. It does not encrypt anything. [How it works](docs/casio/system-link-password.md).

<p><img src="docs/shots/casio/science.png" width="792" alt="Science: the three sciences, Chemistry's topics, and the forms in Amount of Substance"></p>

<p><img src="docs/shots/casio/eact-text.png" width="384" alt="An eActivity page with a heading, text and a calculation"></p>

### Vietnam

- **Tiếng Việt** as a language of CG100+, with its own letters in every font.
- **School science and maths for grades 9 to 12** when that language is on, and school atomic masses and valencies in the Periodic Table.
- **C++ pages** for the school informatics contest (HSG Tin học), with search, in Computer Science.

No teacher has checked these pages.

### Link and memory

- **Screen Receiver** has three choices: Casio's program on the computer, a faster one in this repository (`tools/screenview_pc.py`), or the computer's screen on the calculator (`tools/screenrecv_pc.py`). [What was measured](docs/reports/REPORT-screenreceiver-smooth.md).
- **Memory** shows what a Main Memory entry holds, can hide files whose names start with ".", and scrolls long names.

### Your own background

Put your own picture behind every screen, from a PNG, BMP or JPEG: System, Display Settings, Background. [How](docs/reports/REPORT-background.md).

<p><img src="docs/shots/background/levels.png" width="792" alt="A background picture at its three strengths"></p>

### Themes

Light, Dark, OLED, Femboy, Syrup, Blueprint, high contrast and others. The flag themes are plain stripes. You can make up to six of your own, [on the calculator or in a file](docs/THEMES.md).

<table>
<tr>
<td width="50%"><img src="docs/img/home-light.png" alt="HOME in the theme Light"></td>
<td width="50%"><img src="docs/img/home-dark.png" alt="HOME in the theme Dark"></td>
</tr>
<tr>
<td><img src="docs/img/home-femboy.png" alt="HOME in the theme Femboy Dark"></td>
<td><img src="docs/img/home-syrup.png" alt="HOME in the theme Syrup"></td>
</tr>
</table>

### Every day

- Search on HOME finds every app, tool, formula and setting by name.
- SHIFT BACK undoes and SHIFT OK redoes, in any editor.
- SHIFT 0 copies an answer and SHIFT . pastes it in another app.
- CG100+ is in English, French, Spanish, Portuguese, Italian, Dutch and Vietnamese, menus and its own pages. CAS and some of the exam content stay in English.
- The top bar can be see-through and hide as you scroll down: System, Display Settings, Top Bar.
- Everything is written in the calculator's own letters, notes included.
- Larger text in menus, and graph colours for colour-blind eyes.
- [Animations](docs/ANIMATIONS.md) for menus, power-off and start-up, in several styles. They can be turned off.
- ON can open CG100+ straight away: System, Power Properties, Start in CG100+.

## Install and update

You need the calculator, its USB cable and a Windows or Linux computer.

1. Get [Casio Unlocked](https://casio.sayer.dev), open it and plug the calculator in. The app says what to press at every step. The first time takes about 20 minutes, most of it waiting.
2. On the calculator press HOME, then TOOLS, and open CG100+.
3. To update, or to change your subjects, plug the calculator in and open the same app.

Casio Unlocked installs released versions, which can be behind what this page describes. For the newest work, [build it](#build).

At the first install your files are copied to the computer and put back afterwards. The same app can put Casio's own OS back at any time.

Coming from CG100+ 1.0? [What is new, and what the update does](docs/release-2.0.0/notes.md).

## Going back to Casio's own screens

CG100+ has no switch that turns its additions off. Leave it instead, and you are in Casio's OS, unchanged:

- To leave: HOME, TOOLS, OK, then HOME.
- To come back: TOOLS on Casio's HOME, then EXE on CG100+.

## Exams

CG100+ is not for exams. Before one, put Casio's own OS back: open Casio Unlocked, then Games and more, then Restore stock OS.

## The files on the calculator

`CGOS.g3a` is CG100+ itself, the core. The `.CG*.CGP` files beside it are its parts, hidden by the dot at the start of their names: one for each subject, one for Python, one for Geometry and Financial, one for Casio's own apps. Only the ones you chose are there, and a part takes no memory until it is opened. `.CGMATHS.CGP` and `.CGCASIO.CGP` are always needed. The core and its parts must come from the same version.

`.CGGIAC.CGP` is giac, a second maths engine for answers CG100+ can't find by itself. It needs the 15 MB storage that Casio Unlocked sets up.

[How it is put together](docs/ARCHITECTURE.md).

## Known limits

- Model 875, the older screen: CG100+ is experimental on it. It runs (its self-test passed on a real one), but expect bugs, and the storage stays 4.7 MB.
- Much of 2.0.0 was tested in a simulator and in an emulator running Casio's OS, and less on a real calculator. If something is wrong, [open an issue](https://github.com/PointOfPressure/cg100-plus/issues) or say so on [Discord](https://discord.gg/RHapgDBtj7).
- Not every answer is exact, and not every answer has its working. Where CG100+ finds no exact form you get a decimal, or it says that it can't do it.
- Most of Casio's screens match the real OS pixel for pixel. Some still differ in small ways.
- What CG100+ adds to Casio's apps is in English only.
- PDFs have to be added with Casio Unlocked, which converts them. They are found by title, not by the words in them.
- Checked in the PC simulator, and in part in an emulator running Casio's OS, but not on a real calculator: eActivity, the password, Science, the Vietnamese language, the faster Screen Receiver, background pictures and the Graph&Table table and trace.
- No teacher has checked the Vietnamese school and C++ pages.

## Build

**Without installing anything:** [open it in GitHub Codespaces](https://codespaces.new/PointOfPressure/cg100-plus), a Linux machine in your browser. The free hours are those of your own GitHub account. When it is ready, type in its terminal:

    cgos/sim/page.py                    # try it: the simulator's screen and keys, on a page
    ./build.sh cgos                     # build the files for the calculator
    cgos/tests/run.sh --public cqtest   # run a test suite

[More on that](docs/DEVELOPING.md#in-the-browser-github-codespaces), with how to get the files onto your calculator.

**On your own PC:** Linux x86_64, with curl, xz, git, cmake, make, gcc, libpng, and python3 with Pillow (7-Zip makes the core a little smaller, and it may not fit without it):

    git clone https://github.com/PointOfPressure/cg100-plus && cd cg100-plus
    tools/get-toolchain.sh          # the compiler and fxSDK, prebuilt, and gint-cu, built from source
    ./build.sh cgos                 # cgos/CGOS.g3a, the core, and its parts cgos/.CG*.CGP
    ./build.sh eactivity            # eactivity/EACT.g3a and its part eactivity/.CGEACT.CGP

Copy those files to the top folder of the calculator in USB Flash mode. The part files' names start with ".", so your computer may hide them. Add-ins only open on a calculator that has Casio Unlocked's add-in menu.

[docs/DEVELOPING.md](docs/DEVELOPING.md) has the PC simulator, the tests, giac's part and the add-in base.

| Repository | What it is |
|---|---|
| [casio-unlocked](https://github.com/PointOfPressure/casio-unlocked) | the installer |
| [cu-loader](https://github.com/PointOfPressure/cu-loader) | the add-in loader and OS hooks |
| [gint-cu](https://github.com/PointOfPressure/gint-cu) | the kernel CG100+ is linked with |
| [khicas-cg100](https://github.com/PointOfPressure/khicas-cg100) | giac as built for CG100+ |
| [cg100-sdk](https://github.com/PointOfPressure/cg100-sdk) | for writing your own add-ins |

## Contribute

[AGENTS.md](AGENTS.md) has the rules, for people and for coding agents. Issues labelled [agent-ready](https://github.com/PointOfPressure/cg100-plus/issues?q=is%3Aissue+is%3Aopen+label%3Aagent-ready) say what to change, where, and how to check it. Every pull request is built and tested on GitHub.

`main` is work in progress. Every job lands on it with its own commits, and says what it did in [docs/reports](docs/reports), with pictures in [docs/shots](docs/shots).

## Credits

- [PointOfPressure](https://github.com/PointOfPressure) makes and maintains it.
- [Criftal](https://github.com/Criftal): Edexcel, GCSE Maths, Biology, Chemistry, Physics, and statistics checked against real papers.
- [Kin](https://github.com/Kin1009): the MicroPython 1.29 port, Memory's file tools, Geometry's toolbox, Financial's cards, pictures in the question list, long whole numbers, the Gay themes; eActivity, the password, Vietnamese, Screen Receiver's faster program and background pictures.
- [bash-zip](https://github.com/bash-zip): a fix to the simulator.
- Thanks to OverheatedSyrup for support and early testing, and to hexfalk for support.
- [gint](https://git.planet-casio.com/Lephenixnoir/gint) and the [fxSDK](https://git.planet-casio.com/Lephenixnoir/fxsdk) by Lephenixnoir, with the fx-CG100 port of gint from [cgdoom-cg100](https://github.com/cheparukhin/cgdoom-cg100) by Sasha Cheparukhin.
- [giac and KhiCAS](https://www-fourier.univ-grenoble-alpes.fr/~parisse/giac.html) by Bernard Parisse.
- [MicroPython](https://micropython.org) by Damien P. George and others.
- [Michroma](https://github.com/googlefonts/Michroma-font), for the wordmark at start-up.

## Licence

CG100+ (`cgos/`) is GPL-3.0-or-later. The add-in base (`lib/`) and the rest are LGPL-3.0-or-later. MicroPython is MIT, Michroma is OFL 1.1. Casio's screen artwork isn't covered by these, and its OS and fonts aren't included. The details are in [NOTICE.md](NOTICE.md).

Not affiliated with or endorsed by Casio.
