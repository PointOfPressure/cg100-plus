<div align="center">

# CG100+

**The fx-CG100 OS, rebuilt as an add-in, with A-level maths added inside the apps.**

<img src="docs/img/home.png" width="600" alt="HOME screen">

[Install](https://casio-unlocked.pages.dev) · [Build](#build) · [Developing](docs/DEVELOPING.md) · [Contributing](AGENTS.md) · [Discord](https://discord.gg/RHapgDBtj7)

</div>

CG100+ redraws CASIO's OS 02.20 for the fx-CG100 / Graph Math+, so the apps, menus and keys work the way they already do.
On top of that it adds exact answers, written Working and A-level tools, inside the apps you already use. For revision and homework.

CASIO's own OS stays on the calculator. To use it, leave CG100+: HOME, TOOLS, OK, then HOME. To come back: TOOLS on CASIO's
HOME, then EXE on CG100+.

**`main` is 2.0.0, in progress.** The released version is the one [Casio Unlocked](https://casio-unlocked.pages.dev) installs.

## Install

You need an fx-CG100 / Graph Math+ and a Windows or Linux computer.

1. Get [Casio Unlocked](https://casio-unlocked.pages.dev). It jailbreaks the calculator and puts CG100+ on it.
2. On the calculator: HOME, TOOLS, CG100+, EXE.
3. To update later, plug the calculator in and use the same app.

## Screens

<table>
<tr>
<td width="50%"><img src="docs/img/integrate.png" alt="Integration"><br>Integrals with an exact answer.</td>
<td width="50%"><img src="docs/img/trig-working.png" alt="Trig solve working"><br>Trig equations: every root in the interval, with Working.</td>
</tr>
<tr>
<td><img src="docs/img/ztest.png" alt="Z test"><br>Hypothesis tests end with a written conclusion.</td>
<td><img src="docs/img/binomial.png" alt="Binomial expansion"><br>Binomial expansion with its range of validity.</td>
</tr>
<tr>
<td><img src="docs/img/implicit.png" alt="Graph of a circle"><br>Graphs of any relation in x and y.</td>
<td><img src="docs/img/unit-circle.png" alt="Unit circle"><br>The unit circle, the formula booklet and exact values.</td>
</tr>
<tr>
<td><img src="docs/img/interest-working.png" alt="Compound interest working"><br>Financial, with Working.</td>
<td><img src="docs/img/geometry.png" alt="Geometry"><br>Geometry, drawn and measured as on the OS.</td>
</tr>
</table>

## What it adds

- **Exact answers** (fractions, surds, π) and **Show Working** on results.
- **Calculus and algebra**: differentiate, integrate, simplify, expand, factorise, binomial and Maclaurin series.
- **Equation**: trig solve beside Solver, Polynomial and Simultaneous.
- **Graphs**: exact roots, turning points and intersections.
- **Statistics and Distribution**: tests with a written conclusion, inverse Normal setups.
- **Database**: Periodic Table, Constants, and My files for your own notes, tables, pictures and PDFs.
- **Themes**, light and dark, and Full Screen.
- **giac**: on calculators with the 15 MB storage unlock, Bernard Parisse's giac does the maths CG100+'s own engine can't.

New in 2.0.0 so far:

- Dyna Graph, Conic Graphs, Geometry, Financial and Python. 3D Graph is being built.
- Search from HOME (CATALOG) for every app, tool, formula and setting.
- Edexcel beside AQA: its formula booklet, tables and wording.
- Geometry with a toolbox of pictures, Financial with a card for each calculation, and numbers on the full-screen menus that open their rows.
- Implicit graphs and inequalities, sliders for letters in graphs, and a Trace that stops at the points that matter.
- The unit circle, formula booklet and exact values in Database.
- Python is MicroPython 1.29, with files, statistics, fractions, json and more: [what it can do](docs/PYTHON.md).
- Undo and redo, use any answer in another app, and carry on where you left off.
- Your own themes, made on the calculator or [as a file](docs/THEMES.md).
- Menu, power-off and start-up animations in several styles, or [your own](docs/ANIMATIONS.md).

## Build

Linux x86_64, with curl, git, cmake, make, gcc, python3 with Pillow, and libpng:

    git clone https://github.com/PointOfPressure/cg100-plus && cd cg100-plus
    tools/get-toolchain.sh          # the compiler and fxSDK, prebuilt, and gint-cu, built from source
    ./build.sh cgos                 # cgos/CGOS.g3a, the core, and its parts cgos/CG*.CGP

Copy `CGOS.g3a` and the `CG*.CGP` files (all, or those you want: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)) to the calculator in USB Flash mode. The simulator, the screen tests and building the toolchain yourself
are in [docs/DEVELOPING.md](docs/DEVELOPING.md).

For giac's part, put a [khicas-cg100](https://github.com/PointOfPressure/khicas-cg100) checkout next to this one, build its core
(its README), then:

    ./build.sh cgos                 # as above, and cgos/CGGIAC.CGP: giac, 3 MB, for calculators with 15 MB storage

| Repository | What it is |
|---|---|
| [casio-unlocked](https://github.com/PointOfPressure/casio-unlocked) | the installer app |
| [cu-loader](https://github.com/PointOfPressure/cu-loader) | the add-in loader and OS hooks on the calculator |
| [gint-cu](https://github.com/PointOfPressure/gint-cu) | the gint kernel CG100+ is linked with |
| [khicas-cg100](https://github.com/PointOfPressure/khicas-cg100) | giac's core as built into CG100+ |
| [cg100-sdk](https://github.com/PointOfPressure/cg100-sdk) | the same add-in base, for writing your own add-ins |
| [toolchain](https://github.com/PointOfPressure/cg100-sdk/releases/tag/toolchain-1) | the prebuilt compiler and fxSDK |

## Follow along or help

Every finished job lands on `main` with its own commits, back to the first one on 27 November 2026.
[docs/reports](docs/reports) says what each one did and [docs/shots](docs/shots) shows it, often before and after.

To contribute, read [AGENTS.md](AGENTS.md). With a coding agent (Claude Code, Codex, ...) and `gh` signed in, paste:

    Clone https://github.com/PointOfPressure/cg100-plus, read AGENTS.md and follow
    "Working through the queue": take one open agent-ready issue, do it, check it, and open a pull request.

## Credits and licence

- [PointOfPressure](https://github.com/PointOfPressure), maintainer. [Criftal](https://github.com/Criftal), main contributor:
  AQA Paper 3 statistics, checked against real papers and mark schemes. bash-zip, contributor.
- [gint](https://git.planet-casio.com/Lephenixnoir/gint) and the [fxSDK](https://git.planet-casio.com/Lephenixnoir/fxsdk) by
  Lephenixnoir, with the fx-CG100 port from [cgdoom-cg100](https://github.com/cheparukhin/cgdoom-cg100) by Sasha Cheparukhin.
- [giac and KhiCAS](https://www-fourier.univ-grenoble-alpes.fr/~parisse/giac.html) by Bernard Parisse.

CG100+ (`cgos/`) is GPL-3.0-or-later. The add-in base (`lib/`) and the rest are LGPL-3.0-or-later. CASIO's screen artwork
isn't covered, and its fonts and OS aren't included: [NOTICE.md](NOTICE.md). Not affiliated with or endorsed by CASIO.
