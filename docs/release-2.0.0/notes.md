# CG100+ 2.0.0

![CG100+ on the fx-CG100](https://raw.githubusercontent.com/PointOfPressure/cg100-plus/main/docs/img/calculator.webp)

For the Casio fx-CG100 / Graph Math+, model 876. Install or update it with [Casio Unlocked](https://casio.sayer.dev).

## Updating from 1.0

Open Casio Unlocked, plug the calculator in and press OK for USB Flash. The app offers its own update first, then CG100+ 2.0.0. Your settings and files stay.

**The OS has to be written once more.** The new start-up is part of the OS. The app says so before it writes anything. Put in fresh batteries and keep the cable in.

| Your storage | How long |
|---|---|
| 15 MB | about 5 minutes |
| 4.7 MB | about 20 minutes: your files are copied to the computer and put back |

If you say no, CG100+ 1.0 stays as it is.

## New

- **Your subjects.** Tick what you study and choose the exam board: A-level Maths, Further Maths, Biology, Chemistry, Physics, Computer Science, GCSE Maths. Only those are shown.
- **Edexcel** beside AQA for Maths and GCSE Maths. Further Maths is for AQA, Edexcel, OCR and OCR MEI.
- **3D Graph, Dyna Graph, Conic Graphs, Geometry and Financial.**
- **Search on HOME** for every app, tool, formula and setting. Type the words in the question.
- **Python** is MicroPython 1.29, with files, statistics, fractions, json and more. [What it can do](https://github.com/PointOfPressure/cg100-plus/blob/main/docs/PYTHON.md).
- **Graphs** of any relation in x and y, inequalities, and sliders for letters.
- **The formula booklet, the unit circle and exact values** in Database.
- **Undo and redo** (SHIFT BACK, SHIFT OK), and an answer copied from one app to another (SHIFT 0, then SHIFT .).
- **My files** works as a folder: drag notes, tables and pictures into it. Notes and tables can be searched.
- **Your own themes**, up to six, and new built-in ones: Femboy Dark, Syrup, Blueprint and others.
- **Animations** for menus, power-off and start-up, and a cursor that glides. They can be turned off.
- **French, Spanish, Portuguese, Italian and Dutch**, for the menus and for CG100+'s own pages. Tick your language in the app.
- **CAS, as an experiment**: algebra with letters on a page of its own. It is off until you turn it on: System, CG100+, CAS (Experimental). Check answers that matter.

## Changed

- CG100+ comes in several files: `CGOS.g3a` and one part for each subject or large app. A part takes no memory until it is opened. Copying by hand: copy all files of one version.
- giac is one of these files, not a separate version of CG100+. It needs the 15 MB storage.
- ON can open CG100+ without showing Casio's HOME first. It is on for a new CG100+. If you update, your setting stays: System, Power Properties, Start in CG100+.
- The Base-N tools are now part of Computer Science. Tick it if you use them.

## Fixed

- CG100+ could hang with a computer on the USB cable.
- Python said Memory ERROR after several apps had been open.
- Pictures tore while a key was held.
- A key pressed at the wrong moment came a second late or was lost.
- Many wrong answers and missing lines of working, found by working through real papers. [The reports](https://github.com/PointOfPressure/cg100-plus/blob/main/docs/reports) say which.

## Known limits

- Model 875: CG100+ hasn't been tested on one, so the app doesn't put it on.
- Much of this version was tested in a simulator and in an emulator running Casio's OS, and less on a real calculator.
- CAS and some of the exam content are in English only.
- The sciences and Computer Science are made for AQA only.
- Not every answer is exact, and not every answer has its working.
