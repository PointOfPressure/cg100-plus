# v210cchem-private: the Chemistry notes (AQA 7405) checked

All 98 notes were read line by line, twice, against the specification, mark schemes, the data booklet and AQA's practical handbook. 54 of them were changed. The branch isn't merged by the chain.

**A better path.** The notes' own check looks at links and widths, not at chemistry. Three kinds of mistake got past it that a program can find:

- **A shown figure that doesn't give the shown answer** (six notes). A script worked out 55 worked results again.
- **An equation that doesn't balance** (none found). A script balanced the 245 it could read.
- **A red cross beside a true sentence** (about 30). `docs/NOTES.md` should say it: a cross stands only on the mistake itself. No program finds this one for certain.

I'd put the first two into `notes.py check` before the other sciences are checked. The scripts I used are throwaway ones and aren't in the repository.

## Pictures

[Metal ions: the table](../shots/v210cchem-private/metal-ions.png), [bromine and sulfuric acid with ethene](../shots/v210cchem-private/bromine-sulfuric-acid.png),
[cyanide and ammonia](../shots/v210cchem-private/cyanide-ammonia.png), [enthalpy of solution](../shots/v210cchem-private/enthalpy-of-solution.png), [RP3's curve](../shots/v210cchem-private/rp3-curve.png).
Left is before, right is now.

## Wrong facts and numbers

| Note | It said | Right | Source |
|---|---|---|---|
| 3.2.6, 0.4 metal ions | [Fe(H₂O)₆]³⁺ yellow-brown, "pale purple" by itself | purple; the solution usually looks yellow-brown; the brown precipitate can look orange-brown | AQA's sheet on reactions of metal ions |
| 3.1.8.1b enthalpy of solution | NaCl +786 − 406 − 364 = **+16** (measured: about +4) | +771 − 406 − 364 = **+1** kJ mol⁻¹, in the drawing too | AQA June 2024 data |
| 3.1.8.1 Born–Haber | Cl's electron affinity −349 for NaCl but −364 for MgCl₂; NaCl lattice −786 | −364 in both; −771. A line says other tables have −349: use the question's | AQA papers Nov 2021, June 2023 |
| 3.2.5.5 vanadium | more acid makes **E°** more positive | makes **E** more positive: E° is for standard conditions only | what E° means |
| 3.3.9.2 aspirin | concentrated phosphoric acid, 85 °C | a few drops of concentrated sulfuric (or phosphoric) acid, about 60 °C | AQA practical handbook |
| 3.3.1.3, 0.6 stereoisomers | "arrangement of **bonds**" in space | **atoms** arranged differently in space | June 2022 Paper 3 mark scheme |
| 0.6 enthalpy definitions | began in the middle | a line says each begins with "the enthalpy change when" | mark schemes |
| 3.1.2.5b purity | 90.7% | 90.8% (1.361 ÷ 1.50) | worked out |
| 3.1.9.1b Arrhenius | A = 6.4×10⁶ s⁻¹ | 6.5×10⁶ s⁻¹ | worked out |
| 3.1.2.4 water of crystallisation | 0.0911 ÷ 0.0130 = 6.99 (gives 7.01) | 0.0911 ÷ 0.01304 | worked out |
| 3.1.2.1, 3.1.2.3, 3.1.1.2 | 0.0200 mol, 2.30×10⁻³ mol, 1.31×10⁻²⁵ kg, rounded too early for the answer below them | 0.02003, 2.303×10⁻³, 1.312×10⁻²⁵ | worked out |
| 3.1.5.3 RP3 | the curve rose 1.5 times for each 10 °C, the text says twice | the curve doubles | its own text |
| 3.2.5.2 ligand exchange | cobalt(II) as if it had to be learnt | a question gives cobalt's reactions | the same AQA sheet |
| 3.3.8 aldehydes | KCN: "don't let acid in before it has reacted", which can be read as safe afterwards | taken out: fume cupboard and gloves | safety |
| 3.3.6.2 exact masses | "the isotope is why Ar isn't the booklet's" | single isotopes here, an average of all in the booklet | data booklet |
| 0.2 maths skills | the rule for units under a root named a² × b, which isn't the example | a square root halves the powers: mol² dm⁻⁶ gives mol dm⁻³ | worked out |

## Missing from the specification's points

The map had a note for every point. Inside the notes these were missing and are there now:

- **3.3.4.1:** the mechanisms with Br₂ and with H₂SO₄ were only told in words. Each is drawn in 4 steps.
- **3.3.3.1:** the mechanism with CN⁻ is drawn. The arrow starts at C's lone pair.
- **3.1.12.5, RP9:** also for a strong acid with a weak base.
- **3.1.2.5:** the ethical reason for a high atom economy.

## Red crosses beside true sentences

A student who only looks at the cross learns that the sentence is wrong. Each now names the mistake, or has a green tick or a plain point.

| Example | It said, with a cross | Now |
|---|---|---|
| 3.1.12.3 | Ba(OH)₂ gives 2 OH⁻ | green tick |
| 3.1.8.1 | atomisation of chlorine is half the bond enthalpy | green tick |
| 3.1.5.2 | a higher curve that ends above the first at the peak | drawing the hotter curve with a higher peak, or crossing the first one twice |
| 3.3.13.1 | the + must be beside N, the − beside O | the + beside H, or the − beside C |

The same in 3.1.1.3, 3.1.2.3, 3.1.3.7, 3.1.4.4, 3.1.5.1, 3.1.6.1, 3.1.8.1b, 3.1.8.2, 3.1.9.1, 3.1.9.1b, 3.1.9.2b, 3.1.11.1, 3.1.12.1, 3.1.12.5, 3.2.3.2b, 3.2.5.1, 3.3.1.1, 3.3.1.3, 3.3.6.1, 3.3.6.3, 3.3.10.2 and 3.3.12.1.

## Drawings

Every drawing was looked at, each step of it, and every mechanism's arrow followed from where it starts to where it ends. No arrow went the wrong way. Mended:

- **3.3.3.1** (ammonia, step 2) and **3.3.5.1** (step 3): the arrow of the N–H and O–H bond lay on the letters.
- **3.1.4.1:** the activation energy had an arrow at both ends. It points up now.
- **3.1.3.2:** the metal's electrons were drawn on top of the ions. Now 24 stand between 12 Mg²⁺.
- **3.2.6:** six columns were too many for the screen, so words broke ("brow n ppt", "solutio n"). It has four columns now, not six.
- **3.3.4.1, 3.3.9.1, 3.3.12.1:** bonds or an arrow ran into letters. **3.1.1.2, 3.1.3.4, 3.1.3.7, 3.1.9.1b, 3.3.6.3:** labels cut or in the way.

## Wording

- **Too close to the specification's own words, written anew:** electronegativity, ionic bond, catalyst, ligand, complex, co-ordination number, biodiesel, nucleotide. A script looks for eight words in a row shared with
  AQA's texts. What is left are short set phrases such as "when one mole of a solid ionic compound".
- **Hard to follow, made plainer:** 3.3.1.2 (dots in radical steps), 3.3.4.3 (side groups), 3.3.3.1 (propanenitrile), 3.3.7.

## Ten questions as a student types them

HOME's search in the simulator, with Maths and Chemistry taken. "One step" is OK on the first row.

| Typed | Opens | Steps |
|---|---|---|
| mechanism for bromine and ethene | Electrophilic Addition, at bromine | one |
| copper sulfate with ammonia colour | Every Colour and Test, at the metal ions (before: at "Other ions") | one |
| ph of a buffer after adding acid | Buffers, at a little acid or alkali | one |
| how do i calculate atom economy | Equations, Yield, Atom Economy, at atom economy (before: at a worked example of a yield) | one |
| enthalpy of solution of sodium chloride | Enthalpy of Solution (before: Group 7, and this note not on the screen) | one |
| why does aluminium have a higher melting point than sodium | Period 3 Trends (before: second row) | one |
| titration with strong acid and weak base | pH Curves, at the curves | one |
| test for an aldehyde | Tests for Functional Groups | one |
| how to find the order of a reaction | the form Rate Equation; the note is the row "Equations" | two |
| colour of iron three solution | Metal Ions in Solution, but at "Why 3+ ions are more acidic" | two: the colours are at the top of the note |

About twenty more were typed. All open the right note, or a tool for the question, on the first row.

## Checks

- **Specification:** the file AQA has on its site today (version 1.2, July 2026) is the same, byte for byte, as the one used.
- **The notes' own check:** every note, nothing wrong. It still warns that many short answers are longer than one screen; that was so before.
- **Worked numbers:** 55 worked out again. 54 agree; the last is 69.75 mg, given as 69.8 in the note, where the script rounds down.
- **Equations:** 245 read by the script. Six don't balance and shouldn't: steps on the way to a half-equation, and chains such as NH₃ → RNH₂. Equations with letters such as HA were read by eye.
- **One calculator build:** finished without errors, CGOS.g3a 2,046,716 bytes. The compiler gave 52 warnings; this branch changes no code, only notes.
- **Not run:** the test suites and the emulator, as the job says. Nothing was run on a real calculator; one line is in the device list.
- **Not confirmed:** the data in worked examples that no AQA paper gives (some boiling points, bond enthalpies and E°) are usual textbook values. I have no second printed source for them.

## Other

- **Inbox:** one note, on drawing all typed-out maths. It leaves that to `v210tsci-private` and asks this job only to mend what is wrong. Done so: nothing was converted.
- **When the branches meet:** `v210tsci-private` changes the same worked examples. Its numbers must be the ones in the table above.
- **For Criftal:** nothing. Branches in other repositories: none.
- No sentence, table or picture of a specification or mark scheme is in the repository.
