# v210findit: where is the tool?

**Decided (Sayer, 29 Dec, from the pictures): yes to all five.**
1. **Maths and Further Maths have icons on HOME** when they are ticked, after E-CON5 and in front of the sciences. So the letters of the icons after them move by one or two (Physics: M to O). They stay in front of the sciences.
2. **HOME says "[CATALOG]: Search" at the top right** until three things were opened from the search, then never again.
3. **The search with nothing typed** begins with the tools used last (three at most), the subjects, Show Me, Practise, My Subjects, Theme, CG100+; the signs (sum, modulus, >) are below. They were on top.
4. **In Calculate, CATALOG twice is the search**; it closed CASIO's Catalog before (BACK and AC still do). Its last row is "Search everywhere".
5. **Question stays off HOME**: its tools are now in the two subjects' topics, which needs fewer keys.

Pictures, before and after: [HOME](../shots/v210findit/home.png), [its last icons](../shots/v210findit/home-end.png), [the search](../shots/v210findit/search.png),
[Calculate](../shots/v210findit/calculate.png), [the new pages](../shots/v210findit/pages.png).

**Not run on a real calculator.** Everything below is from the simulator and the emulator.

## What was measured

| | before | now |
|---|---|---|
| Ten tools by the lists alone, keys from HOME, together | 322 | 106 |
| Discriminant · Proof · Moments | 50 · 51 · 43 | 9 · 6 · 11 |
| What people asked for, typed in the search: the right tool in the first three rows (74) | 56 | 73 |
| ... words of the A-level specifications and papers (72) | 72 | 72 |
| ... of Further Maths (22) | 22 | 22 |
| ... of GCSE (20) | 18 | 19 |
| Drawing HOME, instructions (one arrow key) | 304,251 | 304,431 |
| Opening the search, instructions | 3.42 M | 3.50 M |

"Before" for the ten tools is the way there was without the search: Calculate, TOOLS, Solve a Question, down the list. The two words still missed are "notes" without the notes installed
(with them it is the first row) and "ratio" with GCSE (the fourth row).

## The ways considered

| way | for | against |
|---|---|---|
| **Subjects as icons, tools by topic, every tool in one place (chosen)** | the question has a topic, the student knows it from the lessons; HOME has the sciences like this already; nothing new to learn | up to two more icons, letters after them move |
| Question back on HOME, its list sorted by topic | one icon | nobody asked "where is Question": they asked for Maths. It leaves out the commands of Calculate |
| Only a better search | nothing on HOME changes | who doesn't know the search is there isn't helped, and that is most of those who asked |

## Item by item

**1. Maths has no place on HOME.** *Was:* the sciences had an icon, Maths and Further Maths had none; their tools were behind Calculate's TOOLS. *Now:* an icon each, the topics of the
specification in its order, the tools with their picture, and for the lit one a line at the bottom that says what it is for. Tools of another board are not shown. HOME leaves it, opening it again is
the same place, BACK out of it starts at the top. *Checked:* on all five boards every type of question is in one topic and only one; all 149 tools open and BACK is the
list with the same row lit; every line fits in six languages; Light, Dark, OLED, Full Screen; only sciences ticked, only GCSE, nothing ticked: no icon.

**2. Nobody knows CATALOG searches everything.** *Now:* HOME says it, until three things were opened from there. Looking and leaving doesn't count. *Checked:* with the + off HOME is CASIO's to the pixel.

**3. The search began with signs.** *Now:* as in point 3 above; the tools used last are kept over an off. *Checked:* with each choice of subjects; a tool of a subject no longer taken isn't shown.

**4. CATALOG in Calculate doesn't find the tools.** *Now:* CASIO's Catalog says "[CATALOG]: Search" beside its name; CATALOG there searches; the last row "Search everywhere" goes on with the same words in HOME's
search. A command goes into the line that was open, a tool opens over it, BACK comes back to it, AC closes it all. With the + off CATALOG closes the Catalog as CASIO's does. *Checked:* the line typed is still there; nothing found moves for the new row.

**5. A search that finds nothing.** *Was:* "No Match". *Now:* also "Try one word of the question: tangent, roots, friction, mean"; "features", "all tools" and "topics" give the subjects; about twenty more groups of words people use
("nth term", "line meets curve", "colour scheme", "show working"). *Checked:* the 188 words in `cgos/tests/v210findit_words.txt`, each with the row it should give.

**6. The tour.** Its page of keys says "CATALOG  Search: try it now", and CATALOG there is the search; BACK is the tour again.

**7. A fault found on the way.** The selector slid sideways when the search went round from its first row to its last: words in two rows were taken for its two ends (`menuanim.c`). Now it jumps, as it did.

## The lists (AQA)

**A-level Maths** (64 tools)

- **Proof**: Proof, Counter Example · Show That
- **Algebra**: Simultaneous (Any) · Polynomial · Discriminant: How Many Roots · Factor Theorem · Partial Fractions · Function: Domain, Range, Inverse · Transformations of a Graph
- **Coordinates**: Lines and Points · Circle: Centre, Radius, Points · Parametric Curve · Points: Parallel, Which Shape?
- **Sequences**: Binomial Expansion · Binomial: One Coefficient, Find k · Arithmetic Series · Geometric Series · Sequence: p and q, Limit, Sum S∞
- **Trigonometry**: Trig Equation · R sin(x+α), Max and Min · Triangle: Sine, Cosine Rule · Arc and Sector
- **Exponentials, Logs**: Equation with Logs · Exponential Model · Model: a Formula Given
- **Differentiation**: Stationary Points · Tangent and Normal · Gradient from First Principles · Implicit Curve · Largest or Smallest: Area, Volume · Connected Rates of Change
- **Integration**: Area Between · Integration by Substitution · Integration by Parts · Integral from Given Integrals · Differential Equation
- **Numerical Methods**: Root: Sign Change, Iteration · Newton-Raphson · Trapezium Rule · Percentage Error
- **Vectors**: Vectors: Points A, B, C
- **Data**: Mean, SD, Outliers, Compare · Large Data Set: Cars · Regression
- **Probability**: Conditional Probability · Two-Way Table: Probability · Venn Diagram: Three Sets · Picked at Random: Two or More
- **Distributions**: Binomial Distribution · Normal Distribution
- **Hypothesis Tests**: Binomial Hypothesis Test · Normal Hypothesis Test · Correlation Hypothesis Test
- **Motion, Speed**: Constant Acceleration · Velocity-Time Graph · Variable Acceleration · Motion with Vectors i, j · Projectiles
- **Forces**: Forces as Vectors: F=ma · Forces on a Slope, or Flat · Connected Particles: Pulley · Hanging from Two Strings · Moments · Assumptions, Comment on a Model

**Further Maths** (85 tools)

- **Complex Numbers**: Complex Numbers · Complex Equation · Regular Polygon · Argand Diagram, Loci · de Moivre, sin 5θ · Series C+PS
- **Matrices**: Matrices · Transformation to Matrix · Three Planes · Factorise a Determinant · Eigenvalues, M=UDU⁻¹
- **3D Vectors**: 3D Lines and Planes · Vector Product u×v
- **Induction**: Induction, Sum · Induction, Divisible · Induction, Matrix · Induction, Sequence · Induction, Derivative
- **Algebra, Series**: Roots of Polynomials · Sum of a Series · Maclaurin Series · Limit, l'Hôpital · Inequality, 
- **Curves**: Rational Function · Conics, Asymptotes · Polar Curve
- **Calculus**: Integral, Mean, Volume · Arc Length, Surface · Reduction Formula Iₙ
- **Hyperbolic**: Hyperbolic Equation · sinh, cosh, tanh
- **Diff. Equations**: Differential Equation · dx/dt and dy/dt · Springs and Damping
- **Numerical Methods**: Simpson's Rule · Euler's Method
- **Random Variables**: Discrete X: E, Var · Poisson Distribution · First or rth Success · Uniform Distribution · Exponential Distribution · pdf f(x), cdf F(x) · Total of Normal Values · Several People, Tries · Simulation, Estimate P
- **Tests, Estimates**: Association, χ² Test · Goodness of Fit, χ² · t Test, Wilcoxon Test · Confidence Interval · Test, Type I and II · Spearman's Rank Test · r and Regression Line · RSS, Line from Sxx · Estimate from a Line · Explain, Comment
- **Momentum, Energy**: Collision in a Line · Another Collision · Bounce, Wall or Floor · Oblique Collision · Impulse and Momentum · Work and Energy · Power, P=Fv · Blocks, String and Pulley · Springs, Elastic Strings · Dimensions
- **Circles, SHM**: Horizontal Circle · Vertical Circle · Simple Harmonic Motion
- **Equilibrium**: Centre of Mass, Parts · Centre of Mass, Curve · Slide or Topple · Forces at a Point · Forces and a Couple · Rod or Prism, Rough Wall · Rod, Peg or Hinge
- **More Motion**: Projectile on a Slope · Projectile, Trajectory · Motion with Vectors · Variable Force · Two Meet in the Air · Explain, Mechanics
- **Discrete, Numbers**: Discrete, Decision · Groups, Cayley Table · Binary Operation a*b · Congruences, mod n

## Suites whose expectations changed

- An icon more in front of Link or the sciences: v200kinfixtest, v201homekeystest, critsubjectsfixtest, v210notestest, frames of v110polishtest and v110edexceltest, and opt1test's screens.
- "Search everywhere" as the last row: nov1fix3test, nov3fix2test (two DOWNs that only went round the list), nov3fix3test, frames of uxtest, pfix1test, pfix2test, pfix4test, opt1test.
- The signs are lower: v110maths1test. The tour's words: v110fixtest. The new setting's reason: v200onbtest.
- v200holdtest: scrolling the search a second time in French or Spanish may cost 295,000 instructions (was 260,000): its rows are whole words now. The first time was allowed 335,000 already.
- The hint on a fresh install: onbtest's frames of the tour and v200countrytest expect it; the other emulator suites start with it gone (`onbcfg.py`), and so does the Self-test, so its screens
  don't depend on how often somebody has searched.
- packstest and v200usbtest: the first expects the hint of a new CG100+, the second starts with it gone.
- v210perftest: leaving a document may take 25 ms more than recorded. It is Casio's OS writing the file: 165 to 185 ms by where the storage's files lie (tried with seven sizes of a file beside it).
- A copy of this branch without the icons, the last row and the new order gave the old screens in opt1test, v110polishtest, v110edexceltest, v200holdtest, v200kinfixtest, v201homekeystest and pfix1test, so nothing else changed there.

New: `v210findittest.py` (232 checks). The last step is `run.sh --touched` on the final commit, with `main` merged in; its result is in the job's closing message, as nothing is committed after it.

## For Criftal

- GCSE: "ratio" finds the ratio form in the fourth row, under rows whose name begins with the word.

Inbox: one note, 29 Dec 22:12, acted on: yes to all five points; the larger search panel is a job of its own and was not begun. No branches in other repositories. The questions people asked stay out of the repository.
