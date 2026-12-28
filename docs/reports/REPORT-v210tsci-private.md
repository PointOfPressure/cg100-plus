# v210tsci-private: every formula in the Physics, Chemistry, Biology, Computer Science and GCSE notes is drawn

All 541 topics were gone through, subject by subject. Worked examples and derivations have one step a line, drawn, with a few words saying what was done. Formulas in tables are
drawn. A short plain thing (x = 3) is still text, and so are chemical and nuclear equations.

| `notes.py check` | topics | warnings before | after | maths typed out before | after | drawn as something else before | after | screens before | after |
|---|---|---|---|---|---|---|---|---|---|
| Physics | 161 | 383 | 102 | 290 | 9 | 3 | 0 | 980 | 1105 |
| Chemistry | 98 | 71 | 36 | 40 | 3 | 0 | 0 | 615 | 635 |
| Biology | 90 | 46 | 27 | 24 | 3 | 0 | 0 | 610 | 626 |
| Computer Science | 97 | 58 | 40 | 20 | 2 | 0 | 0 | 555 | 560 |
| GCSE Maths | 95 | 209 | 25 | 195 | 4 | 0 | 0 | 408 | 454 |

WRONG: 0 before and after. "Before" is the five subject branches merged, with the stricter check of v210tfurther-private; the check on main counted 294, 44, 23, 20 and 201 typed.
Most of what is left says "the short answer is N screens". There are 14 more of those than before (195, now 209): a drawn formula is two to three lines high.

**The 21 lines left typed out**, each on purpose:

- values or a sentence with plain equations: physics 3.1.2, 3.2.1.6, 3.4.1.3, 3.4.1.6, 3.6.1.1, 3.7.5.4; chemistry 3.1.4.4, 3.1.7; biology 3.1.5.1; GCSE A22b, G10b, P9
- not a formula: U/D is a pin (physics 3.13.5.2), Cl₂/Cl⁻ an electrode (chemistry 3.1.11.1), 10ˣ a key (biology 0.2), 0ⁿ1ⁿ a string of n zeros, no power (computing 4.4.2.2,
  4.4.2.3), √ the sign itself (GCSE N6)
- units: days⁻¹ (physics 3.8.1.3), Mpc⁻¹ (3.9.3.2), ha⁻¹ (biology 3.5.3)

**Labels inside drawings** (R cos θ = mg beside a banked track, ½r² sin θ) are still text, as docs/NOTES.md advises for the small letters there.

**Longest growth:** physics 3.7.3.2 and GCSE G18 about 1.52 times, physics 3.7.4.4 and 3.10.6.2 1.48 times. Everything else is under 1.5.

## The maths itself

**No wrong answer was found in the old maths.** In some places the figures shown didn't give the printed answer, because a rounded number was printed and the full one used. More
figures are shown now, the answers are the same:

| Note | Shown before | Now |
|---|---|---|
| physics 3.2.1.1 | 2.00×10⁻²⁶ | 2.004×10⁻²⁶ |
| physics 3.2.2.4 | 1.37×10⁻²³ | 1.3665×10⁻²³ |
| physics 3.4.1.3 | 23.2 | 23.16 |
| physics 3.4.1.4 | 10.3, 14.7, 1.05, 2.10 | 10.32, 14.74, 1.052, 2.105 |
| physics 3.4.2.2 | 1.26×10⁻⁷ | 1.257×10⁻⁷ |
| physics 3.6.1.1 | 4.71 | 4.712 |
| physics 3.6.1.3 | 39.2 | 39.24 |
| physics 3.9.2.6b | 1.2×10¹⁰ | 1.18×10¹⁰ |
| physics 3.9.3.1 | 0.0238 | 0.02377 |
| physics 3.10.1.1 | 1.8×10⁻⁴ | 1.82×10⁻⁴ |
| physics 3.10.1.2 | 0.17/0.25 | 0.167/0.25 |
| chemistry 3.1.4.2 | 0.0196 | 0.01957 |
| chemistry 3.1.12.1 | 0.0167 | 0.01667 |

Two formulas that were drawn already had lost their spaces: "ratioofintensities" (physics 3.9.2.1), and "mK" for metre kelvin in Wien's law, which reads as millikelvin (3.9.2.3).

How it was checked:

- Old and new compared by a script, every number and every minus sign, note by note. What differs is the table above, "20 000" written 20000 inside a fraction, and added steps.
- 526 chains of numbers in the drawn formulas worked out by a script. 29 don't come out equal: 19 are rounding or a unit (31 000 W = 31 kW), 10 are GCSE estimates or
  mistakes shown as mistakes. The examples were also worked out again by hand. SymPy was not used on the notes, apart from `cgos/notes/gcse/check.py`: its 347 facts are right.

**Chemistry 3.2.6**, the table that was too wide, had been mended in v210cchem-private already (four columns instead of six). It fits.

## Five notes before and after

Physics 3.7.3.2 Electric Field Strength: ![3.7.3.2](../shots/v210tsci-private/physics-3.7.3.2.png)
Chemistry 3.1.9.1b Arrhenius Equation: ![3.1.9.1b](../shots/v210tsci-private/chemistry-3.1.9.1b.png)
Biology 3.7.2 Hardy-Weinberg: ![3.7.2](../shots/v210tsci-private/biology-3.7.2.png)
Computer Science 4.5.4.4 Fixed, Floating Point: ![4.5.4.4](../shots/v210tsci-private/computing-4.5.4.4.png)
GCSE G18 Arcs and Sectors: ![G18](../shots/v210tsci-private/gcse-G18.png)

## The check

- "$V_1$ = 0.40 V, $V_2$ = 0.30 V" are two values, not two steps: no warning any more.
- Words after a fraction with square brackets at the bottom go under its line, `[H⁺]/[HA]", "`: a warning now.
- `v210notestest` has 4 new checks (267).
- `v210notesemutest`, a damaged file: the check put one wrong byte near the end of the Physics file and opened Simple Harmonic Motion. The notes
  now fill 17 blocks of text and that topic isn't in the last one, so it opened as it should and the check failed. Now every block has a wrong
  byte, and the message has to look as in the simulator (before, any other picture was enough).

## How it was looked at

- Every topic in the OLED theme, as small pictures (half to 0.6 of the size). In the light theme only the screens that changed, at a readable size. GCSE notes with the AQA board; the
  formulae sheet with Edexcel too.
- In Biology from 3.2.1.3 on and in Computer Science only the lines with maths in them were read in the source, not all the prose.
- No `find:` line, heading or reference was changed, so the search has the same words.
- **Not run on a real calculator.** What to look at there is in DEVICE-TODO.md.

## Good to know

- Merged here: v210cphys-, v210cchem-, v210cbio-, v210ccs- and v210cgcse-private, all without conflicts and nothing newer in them at the end. **Also v210tfurther-private**, with
  v210tmaths-private in it, which wasn't asked for: it has the covering of drawn formulas (Cover the Answers) and the stricter check.
- **v210tex is not in main** (v210typeset is). These pictures have the letters of this branch; the notes look different again when v210tex lands and should be looked through then.
- No branches in other repositories. No notes in the inbox.

## For Criftal

- After bold words a line can break before a comma or a bracket (", disulfide" in biology 3.1.4.1, "( sucrose" in 3.3.4.2b). It was like this before; not touched here.
