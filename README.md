# CG100+

Casio's OS for the fx-CG100, drawn again as an add-in, with exact answers, written working and tools for your subjects inside its apps.

<p><img src="docs/img/calculator.webp" width="1000" alt="Three fx-CG100 calculators running CG100+: the working of an integral, HOME, and a surface in 3D Graph"></p>

**[Install it with Casio Unlocked](https://casio.sayer.dev)** · [Discord](https://discord.gg/RHapgDBtj7) · [Build](#build) · [Contribute](#contribute)

For the Casio fx-CG100, also sold as Graph Math+, model 876. It runs on OS 02.20, which the installer writes for you.

## Install

You need the calculator, its USB cable, fresh batteries and a Windows or Linux computer.

1. Get [Casio Unlocked](https://casio.sayer.dev), open it, plug the calculator in and follow it. The first time takes about 20 minutes, most of it waiting.
2. On the calculator press HOME, then TOOLS, and open CG100+.

To update, or to change your subjects, plug the calculator in and open the same app. Your files are copied to the computer first and put back afterwards. Coming from 1.0? [What the update does](docs/release-2.0.0/notes.md).

To leave CG100+ for Casio's own screens: HOME, TOOLS, OK, then HOME. To come back: TOOLS on Casio's HOME, then EXE on CG100+.

**Not for exams.** Before one, put Casio's own OS back: in Casio Unlocked open Games and more, then Restore stock OS.

## What you get

### Exact answers, with the working

Integrals, derivatives, equations and series give exact answers. Press TOOLS and choose Show Working for the lines in between.

<p><img src="docs/img/working.png" width="792" alt="The working for the integral of x squared sin x, by parts"></p>

### Type the words in the question

On HOME, press CATALOG, type what the question asks for, like stationary points, and fill in what you are given.

<p><img src="docs/img/solve.gif" width="792" alt="Typing stationary points on HOME, filling in a cubic, and reading its turning points and the method"></p>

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

In **Recursion → TOOLS → Find Formula**, enter each term with **EXE**. Select **Execute** or press **EXE** on the blank row to solve. Switching to **Result** saves the term being entered and solves immediately. Use the arrows to select a term, then press **OK** to edit it, type to replace it or press **DEL** to remove it. **BACK** from the answer returns to the list. For example, 1, 4, 9, 16 gives u(n) = n² and predicts 25. The first term is u(1). A finite list can fit more than one rule.

Scroll down on **Result** for the working. Enter fractions with the fraction or division key to keep rational values exact within the calculator's limits. The finder checks arithmetic and geometric progressions, triangular numbers, factorials, reciprocals, Fibonacci-type and first-order linear recurrences, polynomials through degree five and repeating blocks of up to 64 terms. A repeating block needs two complete cycles. General quartic and quintic fits need six and seven terms respectively. Pure integer powers of the index and repeated powers can be recognised from three terms. For instance, 9, 81, 6561 follows repeated squaring and gives 43046721 next. The finder also checks products of the two previous terms and second-order linear recurrences.

### Python

MicroPython 1.29, with files, statistics, fractions, json and more. Scripts written for Casio's Python still run. [What it can do](docs/PYTHON.md).

<p><img src="docs/img/python.png" width="792" alt="A Python script that prints the mean and standard deviation of five marks"></p>

### Your own files

Put notes, tables, pictures and PDFs on the calculator. They are in Database, My files. Notes and tables can be searched for the words in them.

<p><img src="docs/img/files.png" width="792" alt="A page of biology notes from a PDF, with a labelled drawing of a cell"></p>

### Formulae

The formula booklet, the unit circle and exact values are in Database, with Casio's periodic table and constants.

<p><img src="docs/img/unit-circle.png" width="792" alt="The unit circle at 30 degrees, with exact values of sin, cos and tan"></p>

### Themes

Light, Dark, OLED, Femboy, Syrup, Blueprint, high contrast and others. You can make up to six of your own, [on the calculator or in a file](docs/THEMES.md).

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

- Search on HOME finds every app, tool, formula and setting by name. TOOLS there gives a QWERTY keyboard.
- SHIFT BACK undoes and SHIFT OK redoes, in any editor.
- SHIFT 0 copies an answer and SHIFT . pastes it in another app.
- CG100+ is in English, French, Spanish, Portuguese, Italian and Dutch, menus and its own pages. CAS and some of the exam content stay in English.
- Larger text in menus, and graph colours for colour-blind eyes.
- [Animations](docs/ANIMATIONS.md) for menus, power-off and start-up, in several styles. They can be turned off.
- ON can open CG100+ straight away: System, Power Properties, Start in CG100+.

## Known limits

- Model 875, the older screen: CG100+ is experimental on it. It runs (its self-test passed on a real one), but expect bugs, and the storage stays 4.7 MB.
- Much of 2.0.0 was tested in a simulator and in an emulator running Casio's OS, and less on a real calculator. If something is wrong, [open an issue](https://github.com/PointOfPressure/cg100-plus/issues) or say so on [Discord](https://discord.gg/RHapgDBtj7).
- Not every answer is exact, and not every answer has its working. Where CG100+ finds no exact form you get a decimal, or it says that it can't do it.
- Most of Casio's screens match the real OS pixel for pixel. Some still differ in small ways.
- PDFs have to be added with Casio Unlocked, which converts them. They are found by title, not by the words in them.

## Build

**In your browser:** [open it in GitHub Codespaces](https://codespaces.new/PointOfPressure/cg100-plus); [what to type there](docs/DEVELOPING.md#in-the-browser-github-codespaces).

**On your own PC:** Linux x86_64, with curl, xz, git, cmake, make, gcc, libpng, and python3 with Pillow:

    git clone https://github.com/PointOfPressure/cg100-plus && cd cg100-plus
    tools/get-toolchain.sh          # the compiler and fxSDK, prebuilt, and gint-cu, built from source
    ./build.sh cgos                 # cgos/CGOS.g3a and its parts, cgos/CG*.CGP

Copy those files to the top folder of the calculator in USB Flash mode. Add-ins only open on a calculator that has Casio Unlocked's add-in menu.

[docs/DEVELOPING.md](docs/DEVELOPING.md) has the PC simulator, the tests, giac's part and the add-in base. [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) says how it is split into files and what each one is for.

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
- [Kin1009](https://github.com/Kin1009): the MicroPython 1.29 port, Memory's file tools, work on Geometry and Financial, pictures in the question list, long whole numbers, and themes.
- [bash-zip](https://github.com/bash-zip): a fix to the simulator.
- Thanks to OverheatedSyrup for support and early testing, and to hexfalk for support.
- [gint](https://git.planet-casio.com/Lephenixnoir/gint) and the [fxSDK](https://git.planet-casio.com/Lephenixnoir/fxsdk) by Lephenixnoir, with the fx-CG100 port of gint from [cgdoom-cg100](https://github.com/cheparukhin/cgdoom-cg100) by Sasha Cheparukhin.
- [giac and KhiCAS](https://www-fourier.univ-grenoble-alpes.fr/~parisse/giac.html) by Bernard Parisse.
- [MicroPython](https://micropython.org) by Damien P. George and others.
- [Inter](https://rsms.me/inter/) by Rasmus Andersson, for Smooth Text; [Michroma](https://github.com/googlefonts/Michroma-font) and
  [Orbitron](https://github.com/theleagueof/orbitron), for the name on the power-off picture.
- Computer Modern by Donald Knuth, in the [AMS's version](https://ctan.org/pkg/amsfonts), for the maths in notes.
- [JetBrains Mono](https://www.jetbrains.com/lp/mono/) by JetBrains, for code in notes.

## Licence

CG100+ (`cgos/`) is GPL-3.0-or-later. The add-in base (`lib/`) and the rest are LGPL-3.0-or-later. MicroPython is MIT, Inter, Michroma, Orbitron, Computer Modern and JetBrains Mono are OFL 1.1. Casio's screen artwork isn't covered by these, and its OS and fonts aren't included. The details are in [NOTICE.md](NOTICE.md).

Not affiliated with or endorsed by Casio.
