# v200reading: big letters in every subject's lists, and pages that use the whole screen

- **Nothing here has run on a real calculator.** Simulator and calculator builds only.
- Every list of topics and forms is in Casio's big letters now. In our own 528 names no row falls back to small ones.
- A page that is read (notes, results, Workings, formula sheets) scrolls its title away with the text.
- New test: `v200readingtest`, 1207 checks. Most of it fails on the build from before.
- This branch has v200menunum merged in, which was finished but not on main.
- One picture went to the private channel before landing. No notes came in the inbox. No branch in another repository, no change in `lib/`.

![](../shots/v200reading/before-after.png)

Left before, right after. All pictures here are the simulator's.

## 1. The lists

**Was:** a list with one name too wide for the big letters was drawn small, all of it. So Biology, Physics, Computer Science, GCSE and Discrete were small and Casio's lists beside them big.

**Now:** each row is decided by itself, in this order:

1. The whole name, if it fits in big letters: 19 characters with Menu Numbers off, 18 with them on.
2. A shorter name written beside the whole one in the sources (`.list`).
3. The English name, if only Casio's own words for it in the chosen language are too long.
4. Two small lines in that one row. Its neighbours stay big. None of our names needs this today; the test forces it.

The whole name stays the form's title and what search shows. Three titles were wider than the screen and lost their last letter: "Travelling Salesperson" is "Salesperson Problem" on its screens now, "Identity: Find a and b"
and "nth Term of a Sequence" use the short name. Physics's five option topics are called by their subject: "Option: Astrophysics" is "Astrophysics", and so on.

The three copies of the list's code (sciences, Computer Science, Formulae) are one now, `menu_list()` in popup.c.

![](../shots/v200reading/lists-notes-light.png)
![](../shots/v200reading/lists-notes-femboy-dark.png)
![](../shots/v200reading/lists-more.png)
![](../shots/v200reading/numbers-long-name.png)

The last one: Menu Numbers on, and a name longer than any of ours, put in for the test.

**Checked:** every such list opened, in six languages, numbers off and on: each name's place, its letters' height, free pixels before the arrow, no dots, no row missing. HOME's search finds each form by its short name's words
(little words such as "from" and "two" left out). A few of them come after ten or more maths rows, because maths goes first; the whole names are where they were.

### The names that did not fit

528 names, in English 110 too wide with numbers off and 167 with them on. The names are English in every language but for words Casio's own tables have, so the other languages differ only here:

| Language | Off | On | Different from English |
|---|---|---|---|
| French | 110 | 167 | Pie Chart (Diagramme circulaire) does not fit; Cumulative Frequency does |
| Spanish | 112 | 169 | Circle: Area (Circunferencia: Area), Pie Chart (Diagrama de sectores) do not fit |
| Portuguese | 109 | 166 | Cumulative Frequency fits |
| Italian | 110 | 167 | none |
| Dutch | 111 | 168 | Area: 1/2 ab sin C (Oppervlakte: ...) does not fit |

Pie Chart, Circle: Area and Area: 1/2 ab sin C are in English there.

**Too wide with numbers off and on:** AC: rms, Oscilloscope → AC, Oscilloscope; Adders, Flip-Flop, Laws → Adders, Flip-Flop; Adiabatic, Isothermal → Isotherm, Adiabat; Allocation, Hungarian → Allocation; Angles, Circle Theorems → Angles, Circles; Angular Acceleration → Angular Motion; Arc, Sector (Degrees) → Arc and Sector; Beam on Two Supports → Beam, Two Supports; Biological Molecules → Biomolecules; Bits, Buses, Opcodes → Buses, Opcodes; Cell from Half-Cells → Cell: Half-Cells; Character Codes (ASCII) → Character Codes; Circle Theorem Angle → Circle Angle; Circular Motion, SHM → Circular and SHM; Combine Uncertainties → Two Uncertainties; Conc. from Absorbance → Absorbance, Conc.; Constant Acceleration → suvat Equations; Consumers: N=I-(F+R) → N = I - (F + R); Count Rate, Dead Time → Count Rate; Critical Path Analysis → Critical Paths; Cumulative Frequency → Cumulative Freq.; Current, V, R, Power → I, V, R and Power; Curve: Gradient, Area → Gradient, Area; CxHy from Gas Volumes → CxHy from Volumes; Density, Mass, Volume → Density, Mass; Energy of a Reaction → Reaction Energy; Enthalpy of Solution → Solution Enthalpy; Estimate by Rounding → Estimate; Euler's Formula, v-e+f=2 → Euler's Formula; Exponential, Log-Log → Log Graphs; Expression from a Table → From a Truth Table; Falling and Spinning → Falling, Spinning; Finite State Machine → State Machine; Fraction, Decimal, % → Fractions and %; Fractions, then Ratio → Fraction to Ratio; Functions, Sequences → Sequences, f(x); Gas Before and After → Gas: Before, After; Generations, x Number → Generations; Genetics, Populations → Genes, Populations; Gravity, Electric Fields → Gravity, E Fields; Gravity: Force, g, V → Gravity: F, g, V; Growth Rate Constant → Growth Rate; Hess: Combustion Data → Hess: Combustion; Hess: Formation Data → Hess: Formation; Identity: Find a and b → Identity: a and b; Inequalities: Region → Inequality Region; Iteration, Next Term → Iteration; Journey, Two Bearings → Two Bearings; K of Another Equation → K of New Equation; Least Distance: Dijkstra → Dijkstra, Floyd; Light, Inverse Square → Light Intensity; Line at Right Angles → Perpendicular Line; Mean of Grouped Data → Grouped Mean; Meiosis: Combinations → Meiosis, Gametes; Minimum Spanning Tree → Spanning Tree; Momentum, Collisions → Momentum; Nerves and Responses → Responses, Nerves; Nuclide After Decays → Alpha, Beta Decay; Osmosis: Mass Change → Osmosis: % Change; Other Boards: Decision → Other Boards; Parity, Checksum, Digits → Parity, Checksum; Particles and Quantum → Particles, Quantum; Percentage of Amount → % of an Amount; Photoelectric Effect → Photoelectric; Pressure, Force, Area → Pressure, Force; Probability: Multiply → Probability: Both; Product Rule Counting → Product Rule; Production: NPP=GPP-R → NPP = GPP - R; Properties of a Graph → Graph Properties; Proportion, Best Buy → Proportion; Proportional, Powers → Proportional; Protons and Electrons → Protons, Electrons; Pulmonary Ventilation → Ventilation Rate; Quick Sort, Shuttle Sort → Sorting; Rate: Flow, Pay, Work → Rate: Flow, Pay; Ratio after a Change → Ratio Changes; Ratio, then One Gives → Ratio: One Gives; Reacting Gas Volumes → Reacting Gases; Reacting Mass, Yield → Reacting Mass; Refraction, Critical → Refraction; Relative Atomic Mass → Ar from Isotopes; Respiratory Quotient → RQ (Respiration); Restriction Fragments → DNA Fragments; Reverse Polish (RPN) → Reverse Polish; Right-Angled Triangle → Right Triangle; Samples and Estimates → Sample Estimates; Security, Encryption → Security; Sequence with Letters → Letter Sequence; Software, Translators → Software; Solids: Volume, Area → Solids, Volume; Sound, Images, Coding → Sound, Images; Speed, Density, Rates → Speed, Density; Speed, Distance, Time → Speed, Distance; Springs: Hooke's Law → Hooke's Law; Stability of Benzene → Benzene Stability; Star: Wien and Stefan → Wien and Stefan; Surface Area: Volume → SA:Volume Ratio; Telescope Resolution → Resolution; Theory of Computation → Computation Theory; Total=Rate x Area x Time → Total Over a Time; Travelling Salesperson → Salesperson (TSP); Two Densities, Ratios → Density Ratios; Two Pressures, Ratios → Pressure Ratios; Ultrasound Reflection → Acoustic Impedance; Variation, Diversity → Meiosis, Diversity; Vectors, Dot Product → Vectors; Wave Speed and Phase → Wave Speed, Phase; de Broglie Wavelength → de Broglie; ln k Graph: Gradient → ln k Gradient; nth Term of a Sequence → nth Term.

**Too wide only with numbers on:** AM and FM Bandwidth → AM, FM Bandwidth; Algebraic Fractions → Algebra Fractions; Amount of Substance → Moles and Amounts; Annihilation, Pairs → Annihilation; Averages and Charts → Averages, Charts; Balance an Equation → Balance Equation; Binary Star's Orbit → Binary Star; Binary, Denary, Hex → Binary, Hex; Binary, Files, Bits → Binary, Files; Binomial Cumulative → Binomial Tables; Bit Rate, Baud Rate → Bit and Baud Rate; Bounds of a Formula → Bounds; Brightness of Stars → Star Brightness; Calorimeter: Energy → Calorimeter; Capacitor Discharge → RC Discharge; Carbon-13 NMR Table → C-13 NMR Table; Charts and Averages → Chart Averages; Combustion Analysis → Combustion Data; Compare % of Totals → Compare Totals; Deflected by Plates → Deflect by Plates; Diffraction Grating → Diffraction; Do SD Bars Overlap? → SD Bars Overlap?; Dynamic Programming → Dynamic Prog.; Effective Half-Life → Half-Life in Body; Energy Conservation → Energy Conserved; Exchange, Transport → Exchange; Filling a Container → Fill a Container; Game as LP, Simplex → Game as LP; Gas Volume (24 dm³) → Gas Volume; Gradient of a Graph → Graph Gradient; HCF and LCM, Primes → HCF, LCM, Primes; Half-Life and Decay → Half-Life, Decay; Hess: Same Products → Hess: Same Product; LC Filter, Q Factor → LC Filter, Q; Letters from Points → Find the Letters; Loci, Constructions → Constructions; Magnetic Fields, AC → Magnetism, AC; Magnitude, Distance → Magnitude; Millikan's Oil Drop → Millikan Oil Drop; Mixing Hot and Cold → Mix Hot and Cold; Newton's Second Law → Newton's 2nd Law; Pendulum and Spring → Pendulum, Spring; Percentages, Graphs → Maths Skills; Ratio, Price, Total → Ratio and Price; Resistor for an LED → LED Resistor; Resultant of Forces → Resultant Force; Speed in a Material → Speed in Material; Statistics in Words → Stats in Words; Test a Relationship → Test a Relation; Thermistor: B, R, T → Thermistor; Transfer Efficiency → Efficiency; Two Orbits Compared → Compare Orbits; Two Right Triangles → 2 Right Triangles; Work and Efficiency → Work, Efficiency; n or M in a Formula → n or M in Formula; pH of a Strong Acid → pH of Strong Acid; pH of a Strong Base → pH of Strong Base.

## 2. The pages that are read

DOWN takes the title off the top with the text. UP brings it back. One press is still one line. Page keys move by what is seen, less one line. The scroll bar counts the title as a line. A line that rests at the top is whole.

![](../shots/v200reading/pages-scrolled.png)

**The title scrolls now on:**

- Computer Science and Discrete: facts, notes and results
- The sciences and GCSE: Notes, results, and tables such as Proton NMR
- Formulae and Learn: the A-level, Edexcel and GCSE sheets, Must Know, Large Data Set, Statistics in Words
- Every Working: Calculate, Solver, Equation, Graph, Financial, and Statistics Help with its sentences and Assumptions
- Equation's setup forms, Solve a Question, Formula Solver and Free Body: the result. PGUP and PGDOWN work on the setup forms' and Solve a Question's results too; they did nothing there

**The title stays on:** forms with values to type, a table wider than the screen (its arrows stand beside the title), Edexcel's statistical tables and random numbers, the constants, the unit circle.

**Not changed because it was so already:** My files (its title is in the status bar) and CG100+ Help. Casio's own pages are as they were.

**Found on the way:** without the title a root or a tall bracket touched the black status bar. Text scrolled up starts two pixels lower for that. The numbers under a chart (Critical Paths' Gantt diagram) were left out when only their first rows were on the page; they are drawn cut now, as other rows are.

**Checked:** 7,872 screens of 19 suites that were below their baseline were drawn by an older build and by this one. 4,802 were the same and 345 differ only in the scroll bar. Of the 2,725 others, all but 54 are pages after a scrolling key.
I looked at 12 of those, and at one of each of the first 16 of the 20 kinds the 54 fall into: the title gone, big lists, or a graph change that came to main after the older build was made.
That was before the two pixels; the same comparison after them had nothing left on the status bar. 214 recorded pictures changed: 172 in the scroll bar only, 40 with the title gone, 2 with the bar seen behind Tools. The formula sheets' recorded lines are the same ones.
Seven checks expected a title at the top of a scrolled page, or a page's old last line. They say what is there now.

## 3. Lines that are always there and tell nothing

None changed.

- **Setup / Result** under a result takes 24 pixels. It is how you go back to the form, and Casio's Equation has it.
- **"TOOLS: Working"** in grey takes no line: it stands beside the answer, and is not drawn over text when the page is scrolled.
- **The status bar** is nearly empty in the subjects (a battery). Casio's Physical Constants has the same.

The bottom row of the picture above shows the tab bar.

## 4. Speed and size

- A step in Biology's list costs 18% more in the simulator's count: more pixels in bigger letters. The keys I counted on notes, Workings, results and sheets cost at most 3% more, most of them less.
- `costtest` says SLOWER for the same keys as on main.
- The core is 1,893,876 bytes, under 2 MiB.

## 5. A suite that came red with v200menunum

`critgraphfixtest` was at 570 of 572 after that merge: it chose Conic Graphs' rows with digits, which do nothing with Menu Numbers off. It uses DOWN and EXE now: 572.

## For Criftal

The sciences' and GCSE's forms got a short name where theirs is wide (`.list = "..."` at the end of the form). A new form with a name over 18 characters wants one too; `v200readingtest` does not fail without it, the row is then in two small lines and the test says "not a big row".
