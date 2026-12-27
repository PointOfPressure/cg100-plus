# V210CHEM: A-level Chemistry for Edexcel (9CH0) and OCR A (H432)

The two boards are a setting of the subject that AQA has: My Subjects and the welcome tour offer AQA, Edexcel and OCR for Chemistry, the installer's list
(`parts-info.json`) too. In the simulator: `SIM_SUBJ=chemistry=ocr` (or `edexcel`). OCR has two courses in Chemistry, A and B (Salters), and this is A: the bottom line
of My Subjects says "OCR here is OCR A, not OCR B" while Chemistry is lit and OCR is picked. The tour has the same list without that line.

## What each board has

| | AQA | Edexcel | OCR A |
|---|---|---|---|
| Tools | 64 | 76 | 73 |
| Not listed | | Time of Flight, Colour: ΔE=hf | Time of Flight, Precise Mr, Colour: ΔE=hf |
| Only here | | Total Entropy, ΔG and K, Mass Spectrum of X₂ | Gas Chromatogram |
| Both boards, not AQA | | Conc.-Time Graph, Rate-Conc. Graph, Half-Life and k, Temp.-Time Graph, Hess: Any Cycle, Formula from Ions, Ionisation Energies, NMR Peak Areas, Energy from a Fuel, Mr of a Polymer, Formula of a Complex | the same |

## What differs in the tools they share

- **Data sheets:** R, the Avogadro constant, Ar values, infrared and NMR tables, indicators. Each value was compared with a picture of the page; the comments name
  document and page. The NMR ranges and Edexcel's Ar values, which one person had read from pictures, were read a second time: 0 of them differ.
- **Words:** standard emf (Edexcel) and standard cell potential (OCR), oxidation number, Calibration Curve (OCR), lattice energy (Edexcel) and lattice enthalpy (OCR),
  ΔSsystem (Edexcel), Arrhenius constant and pre-exponential factor, r.t.p. and RTP.
- **Weak acids:** the answer is the approximation that is taught, [H⁺]=√(Ka×c). When the exact pH differs at 2 decimal places, a line gives it and says that the
  approximation is poor there.
- **Atom economy:** divided by all the products.
- **More questions in tools that were there:** percentage error; the two closest titres when none are concordant (OCR's practical handbook); a rate or a time instead
  of k in a ln k graph; the volumes of a buffer's two solutions; a given indicator against the steep part; pKw (Edexcel); ions such as NH₄⁺ in Protons and Electrons;
  a gas volume from another substance in the equation.

## Choices worth knowing

- Conc.-Time Graph fits a line for order 0, 1 and 2 and names an order only if one fits within 5 % and the others clearly don't. Otherwise it says that the points don't show it.
- Ionisation Energies names a group from the first great jump. It was tried on the elements of the main groups from Li to Ba: the right group or "No clear jump" (Ga to Kr,
  and the d block).
- NMR Peak Areas takes a ratio of whole numbers up to 4 times the simplest one. With H in the molecule filled in it shares out exactly that number.
- Gas Chromatogram has the same sum as part of NMR Peak Areas, but is a tool of its own: a student looks for another thing.

## Left out

- Shapes and angles: not a calculation. Electronegativity, and the list of electrode potentials: the student has both in the data booklet in the exam.

## Checked

- 199 cases for the two boards. `cgos/tests/v210chem_check.py` works every expected value out from the definition with the constants typed from the data sheets; it doesn't
  read the program's output. Run alone it compares them with the cases.
- `scitest.py -b Chemistry` 1973 of 1973; `scitest`, `scitabletest`, `sciboardtest`, `v200langtest`, `v200langtexttest`, `v200subjtest`, `v200subjsearchtest`, `noparttest`,
  `homesearchtest`, `sizetest`, `critsubjectsfixtest` and the others that were run are at their numbers. `searchtest` is one below, as on main on this PC.
- AQA against `sci-boards`, `aqa-same`: 6742 comparisons for Chemistry, 0 different.
- Screens looked at in Light and Dark (some in `docs/shots/v210chem/`). Each case was drawn in five languages too.

## Sizes (bytes)

| | sci-boards | now |
|---|---|---|
| CGOS.g3a | 2016348 | 2020568 |
| CGCHEM.CGP | 65920 | 87272 |

The core grew by 4.1 KB: names and search words, which HOME's search needs while the part is not loaded.

With `main` 2.1, `sci-aqa-fixes` and `sci-aqa-chem` merged in (27 December): CGOS.g3a 2094520, CGCHEM.CGP 92176.

## After the independent check (tests/sci_chemind_cases.py)

- What AQA has too is mended in `sci-aqa-chem` (#188) and merged: the unit of A and k, the volume at equivalence's figures, titres, dilutions, pH values and elements that
  can't be, an Ea that doesn't fit two rate constants, a typed 0 that took a figure away.
- **Titration Curve and Buffer:** [H⁺]=Ka[HA]/[A⁻] stays the answer up to 0.2 pH from the exact value (at AQA 0.05), since it is what both boards teach. From 0.05 on, the
  exact pH stands in the working and "A poor approximation here" above the answer. Further off, the answer is the exact pH. Over 904 mixtures the greatest distance is 0.20.
- **Percentage error** says difference/accepted value. **Ionisation Energies** has numbered rows and names a missing energy. **Mass Spectrum of X₂:** the label of a low
  peak stands above the axis.
- Left as it is: the figures of [H⁺] from a pH, a convention.

## Switched on (27 December, with `sci-boards` and `sci-aqa-chem` merged in)

- **Forms with another name.** Practise and the notes find a form by AQA's name. The lookup that they use now gives that name at every board (`sci_known` in
  `sci_core.c`), so nothing in Practise or the notes had to change: Calorimetry Q=mcΔT (Edexcel), Standard Emf (Edexcel) and Cell Potential (OCR), Oxidation Number
  (both), Calibration Curve (OCR). The question has the board's name over it. Practise's own list still shows AQA's short name; that is in `practise.c`.
- **Practise's questions** are written for AQA's rows. All of them were asked at both boards. One form's don't fit: Enthalpy of Solution chooses between lattice formation
  and dissociation, which these boards don't, and it said "Memory ERROR". It isn't offered there now (`NOT_ASKED` in its search words, `sci.h`). For a question at these boards
  `practise_sci.inc` needs a recipe of its own.
- **Notes.** `tools/notes.py` has lists for AQA only. With notes made from today's table the row Notes stood at Edexcel and OCR too, its list was empty, and OK on it opened
  AQA's first topic. `notes_there` (`subject.c`) now says that a science at another board has no notes: no row Notes, no Topic Notes in TOOLS, nothing in the searches.
  Whoever makes notes for these boards takes `noted()` away. The simulator shows them with `SIM_NOTESBOARDS=1`.
- **Changing the board** in My Subjects while CG100+ runs: 828 times, from each board to each other one and back, a form opened before and after: the same picture as after a
  fresh start, and what was typed at the first board is there again on the way back.
- **AQA** against `sci-aqa-chem`: 3432 runs (every form, cases, searches, menus, five themes and languages, random keys), 0 different in picture or text.
- `run.sh --public`, 24 suites at their numbers: scitest 15347 of 15349 (the two need CASIO's image), scitabletest 1812, sciboardtest 251, v210formstest 8942, v200subjtest
  385 of 387 (the same), v210practest, v210notestest, latetest, noparttest, the languages, the searches and others.
- CGOS.g3a 2043404, CGCHEM.CGP 92140, CGFORMS.CGP 44396; `sci-boards` has 2038736, 67148 and 44060.

## After two papers sat with the tools (branch `chem-round1`)

- **Mended for AQA too** (`sci-aqa-chem`): Kp and Kc take halves, thirds and quarters as the equation's numbers; sums and relative atomic masses keep their decimals; a
  tangent's gradient has the rate's unit; Fe3+ typed as on paper is Fe^3+; OK on an empty Mr row waits for what is typed; a hint keeps clear of the unit's arrow.
- **New, Edexcel and OCR only:** Energy from a Fuel, Mr of a Polymer, Formula of a Complex; tablets in Titration; moles of product always in Reacting Mass; the unit K of a
  ln k graph's gradient; more words for the search.
- **Rounding:** an answer "As the data" has 3 figures at least at Edexcel and OCR (`K_LEAST`): the boards take a mark for too few figures, not for too many. A sum that keeps every
  decimal of its data (17 kJ mol⁻¹, an emf of 0.77 V) and fixed decimals (pH, titres) are as they were.
- The cases are worked out in `tests/v210chem_check.py`. AQA against `sci-aqa-chem`: 735 cases with their working, 0 different.

## Not done, not known

- Not run on a calculator, nor in the emulator.
- In the other languages, a line under an answer that is longer than the screen stays English (on AQA too): the engine breaks it before it looks for the translation.
- In French, Italian and Dutch some long row names run into the value and its unit, with names that AQA has as well (Gibbs Free Energy, Moles).
- AQA, not changed here: in Arrhenius Equation the value of A runs into its unit when that is mol⁻¹ dm³ s⁻¹; in Gibbs Free Energy the choice
  "T where it is just feasible" is cut at the screen's edge.
