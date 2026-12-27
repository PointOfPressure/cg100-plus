# A-level Physics for Edexcel (9PH0) and OCR A (H556)

Branch `v210phys`, on top of `sci-boards`. Issue #174. A board is a setting of the Physics that was there: one tool serves every board, and the board's
list, names, letters, data sheet and method lines are lines in tables (`cgos/src/sci_phys.c`). AQA (7408) keeps its 124 tools, words, answers and searches.

![Edexcel](../shots/v210phys/topics-edexcel.png) ![OCR A](../shots/v210phys/topics-ocr.png) ![a practical's graph](../shots/v210phys/graphs-setup.png)
![collision in 2D](../shots/v210phys/collision-2d.png) ![two cells](../shots/v210phys/two-emfs.png) ![capacitors](../shots/v210phys/capacitors.png)

## What each board has

| | Edexcel | OCR A |
|---|---|---|
| Tools | 100 | 107 |
| Data sheet | the list of data, 2022 | the Data, Formulae and Relationships booklet, 2025 |
| Only there | Viscosity (Stokes), Lens Equation, Lenses in Contact, Pulse-Echo, Parallax without parsecs, Gamma Absorption | Capacitors Together, Stopping Distance, Ultrasound Doppler, Oscilloscope |
| In both | Graphs of Mechanics, Circuits, Waves, Gas and Decay (what a practical's gradient stands for), Base Units, Collisions in 2D, Upthrust and Floating, Drift Velocity, Potentiometer Wire, Intensity, two sources in EMF, Internal R; decay and capacitor discharge worked in steps | the same |

## What differs

- **Values.** Each comes from the board's own sheet, its page in a comment. One the sheet doesn't have starts empty and is asked for: H₀ at both; R, NA and
  the neutron's mass at Edexcel; Wien's constant at OCR. 1 u in MeV is worked out from the board's own u, c and e, not taken as 931.5. Pure changes of unit are
  done, Edexcel's parsec among them.
- **One reading's uncertainty.** Edexcel: half the resolution; OCR: the whole one. The row says which, the board's first, and it can be changed.
- **Names and letters.** Standing Waves, Black Body Radiation, mass deficit, w for a fringe's width at Edexcel; X-ray Attenuation, fringe separation x, ε and
  KE at OCR; H₀ at both.
- **Method lines.** pV=NkT at Edexcel, pV=nRT=NkT at OCR; sizes at Edexcel and the minus of g and F as vectors at OCR; energies in J with the masses in kg.

## Left out, and why

- **A gap, to be named in the release notes: quarks and conservation laws.** Edexcel has them in points 140 to 142, OCR in 6.4.2, and neither board gets a tool
  for them: no quark make-up of a hadron, no check that charge, baryon number and lepton number are kept in a reaction. It is a
  table to look things up in and a yes or no, not a form with an unknown, so none of the forms there are fits it. Nothing the program says is wrong for it.
- Tools stay listed where a course might need them: Two Wires One Bar, Thermistor, LED resistor, Velocity Selector and Double Slit for Edexcel, the Rotating
  Coil for both, Black Hole for OCR.
- AQA's options (engineering, turning points, electronics, most of medical and astrophysics) aren't listed where the course has nothing of them.
- Not added after the independent check: a beam's diameter out of power and intensity (the area is there; not every area is a circle), divisions on the
  oscilloscope from frequency and time base, and the star's surface area as an answer of its own (it is in the working).

## Mended after the independent check

An independent check (`cgos/tests/v210physind_check.py`, 1179 cases) found 22 faults. What AQA has too was mended in its own branch, `sci-aqa-phys`, and
merged here. Edexcel and OCR alone:

- Charge in a Field, Edexcel: the radius with an angle to the field was that of 90°. r=mv sin θ/BQ now, for a fast particle's p=BQr as well.
- SHM from the middle with a displacement below 0: the time after half a swing, no refusal.
- Collisions in 2D: equal and opposite momenta stop; two equal opposed emfs give no current. Both were refused.
- Ideal Gas, Edexcel: the density from p, T and a molecule's mass, without a volume.
- Binding Energy, Edexcel: asks for the proton's and the neutron's mass by name. Pulse-Echo refuses a wave faster than light.
- Graphs: a gradient (or intercept) of the wrong sign is taken as its size, and the working says so. % Uncertainty says "repeatable" of repeats only.
- Stationary Waves, OCR: g only for a string. Six choices are shorter, clear of the arrow.

## Switched on (27 December, `v210bio`, `sci-boards` and `sci-aqa-phys` merged in)

- My Subjects, the welcome tour and the installer's list offer AQA, Edexcel and OCR for Physics (simulator: `SIM_SUBJ=physics=ocr` or `edexcel`). OCR has two courses,
  A and B (Advancing Physics); the bottom line of My Subjects says "OCR here is OCR A, not OCR B".
- **Forms with another name** are found by Practise and a note's link by AQA's name (REPORT-v210chem.md): Standing Waves and Black Body Radiation (Edexcel), Background Count
  (both), X-ray Attenuation (OCR).
- **Practise's questions** are written for AQA's rows. At a board where they don't fit a form, Practise doesn't offer it (`NOT_ASKED`): Annihilation, Pairs; Gravity: Force, g, V;
  Orbits, Satellites; Hubble's Law (both boards); Ideal Gas, Speed of Molecules, Binding Energy, Parallax (Edexcel); Star: Wien and Stefan (OCR). Without that they said "Memory ERROR",
  or showed a row without its value. For questions there `practise_sci.inc` needs recipes for these boards.
- `run.sh --public`, 28 suites at their numbers: scitest 26962 of 26964 and v200subjtest 393 of 395 (the rest need CASIO's image), scitabletest 1812, sciboardtest 316,
  v210formstest 14257, v210practest, v210notestest, latetest, noparttest, the languages, the searches and others. `sizetest`: all files together had grown by 71,120 bytes
  since `sizes.txt` was written, 1.4 % where 1 % is allowed: the three subjects' boards, in their parts. `sizes.txt` has the new sizes.
- AQA against `sci-aqa-phys`: 3434 runs, 0 different in picture or text. The board changed in My Subjects while CG100+ runs: 1324 times, 0 different from a fresh start.
- CGOS.g3a 2053560 (`v210bio` 2047196, `sci-boards` 2038736), CGPHYS.CGP 93644, CGFORMS.CGP 45060. Of the core's 6364 more, about 800 are `sci-aqa-phys`.

## Checked

- `cgos/tests/v210phys_check.py`: 382 cases of our own with our own numbers. The expected values are worked out in that file from the definitions (arithmetic, and
  halving an interval where there is no formula for the unknown), never taken from the program: each quantity as the unknown, other units, zero, negative, impossible,
  too little filled in. With AQA's cases run again at each board, 1003 of the 1537 physics cases are at Edexcel or OCR. A table with an entry
  typed over was done by hand.
- `aqa-same` against `sci-boards`: 9117 screens, lists and searches, 0 different.
- After the check's faults were mended and `sci-boards` merged (the engine a part of its own): sciboardtest 220, scitest 17,910 of 17,912 (the other 2 need
  the OS image), scitabletest 1810, v210formstest 11,461. AQA's 3518 inputs give the same text as on `sci-aqa-phys`. Core 2,045,068 bytes, CGPHYS.CGP 93,480.
- Every own case drawn to its end in English: no text over another, none off the screen; every choice of every form fits its row. Setups and results looked at in Light and Dark.
- French, Spanish, Portuguese, Italian and Dutch: no text without a translation, every name and choice on one line. Some rows with an old long name
  (`Constante de desintegración`) still touch a long value, as they do for AQA.
- `searchtest` gives the same 693 lines as `sci-boards`, the failures too.
- Not run on a calculator, and no real papers yet.
