# critsubjectsfix: what the critic of the subjects, Discrete, Formulae and My files found on 25 December

26 things were on the list. Each was tried again on `main` (`121657633`) first. **22 were still there and are mended. Three had come right already**
(10, 14, 26). **One is named here and left** (7: a filled form after an off).

- Tests: `critsubjectsfixtest`, 75 checks, nearly all played from HOME by keys, the numbers worked out again in the test. On `main` 28 of its first 74 passed.
- With the + off nothing changed: the frames against CASIO's OS pass.
- **Nothing here has run on a real calculator.** What only one can show is in the maintainer's list of things to try.
- No Biology, Chemistry or Physics tool was changed. What the critic found in them is at the end, for Criftal. Three things in the screens they
  all share were mended (5, 6, 11), so they changed in the sciences too.
- Pictures: before on the left, after on the right.

## A better path

A form's values are kept in four places, one for each engine: the sciences (`sci.c`), Computer Science (`cs.c`), its tables (`dm_sheet.c`) and Further Maths
(`x_eqx.c`). Undo, copying and Clear All had to be written four times here, and number 7 would be too. One small "form values" module that the
four use (take, put back, save) would make 7 one job.

## Decide, or know

1. **200 in 8 bits is 1100 1000.** The form opens with Two's Complement, so the result says beside it that 200 doesn't fit in that. 300 still "does not fit in
   8 bits", and negatives are as before.
2. **A binary sum without Bits shows the whole sum**, and under it what is kept in the bits of the longer number. With Bits typed the overflow answer
   is first, as before.
3. **A hex answer like FF pastes as the letters F F.** That is right in Base-N. Calculate reads it as F×F.
4. **The search only moves a subject's rows over rows that have a similar word** (deforce() has "resistance", not "resistor"). What maths has for exactly the word
   typed stays first: quotient is still diff(). Only Computer Science's tools whose name is the word (binary) go over exact matches, and only over apps and types of question.
   Of 187 words tried, 8 lists changed with every subject taken and 3 with A-level maths alone, none of them on a word of the A-level maths course.
5. **DEL on a file asks to delete it**, with the file's name, as TOOLS > Delete does. It did nothing before.

## Wrong answers

1. **± in the working**: it was a character the font has no picture for, in all of Further Maths' workings.
    ![](../shots/critsubjectsfix/01-plus-minus.png)
2. **Number Bases, base left empty**: it is 10, as the hint says. 45 is 101101, 255 is FF.
    ![](../shots/critsubjectsfix/02-no-base.png)
3. **Binary, Denary, Hex**: 200 and 150 are converted.
    ![](../shots/critsubjectsfix/03-200-in-binary.png)
4. **Binary addition**: 1011+110 is 10001 and 1101+1011 is 11000. `basen1test` had two checks for the old answers; they have the new ones.
    ![](../shots/critsubjectsfix/04-binary-sum.png)

## Didn't work

5. **SHIFT 0 on a result** lists the answers as in the other apps, and SHIFT . pastes the one picked, in the sciences, Computer Science, Discrete and Further Maths.
   Further Maths' answers in words ("HCF=18") give their number.
    ![](../shots/critsubjectsfix/05-copy-an-answer.png)
6. **SHIFT BACK in a form** brings back what DEL, a new value or Clear All took, SHIFT OK does it again. It works until the form is left. Help and README are true now, so
   their words stayed.
    ![](../shots/critsubjectsfix/06-undo-in-a-form.png)
7. **Left: a filled form after SHIFT AC and on.** It reproduces: the subject opens at its list. Calculate and Equation do come back with what was typed.
   To do the same, each of the four engines has to write its values to storage at the off, and the way back through the lists has to be kept too. That is a
   job of its own. README's "carry on where you left off" is too much for these forms until then.
8. **Critical Path, Predecessors**: the comma key types a comma after a name. Where a name begins it is still G.
    ![](../shots/critsubjectsfix/08-comma.png)
9. **Floating point** takes 0.1101000. A point anywhere else is told where it goes.
    ![](../shots/critsubjectsfix/09-mantissa.png)
10. **Rows A to E without ALPHA**: right already on `main` (v200ux). Physics' list and Biology's Genetics are in the test now.
11. **Clear All asks**, in all the forms and tables, and can be undone.
    ![](../shots/critsubjectsfix/11-clear-all.png)

## My files

12. **A word wider than the page** goes on on the next line.
    ![](../shots/critsubjectsfix/12-long-address.png)
13. **More files than the list holds**: a grey line under the last row says so, and under a search too.
    ![](../shots/critsubjectsfix/13-more-files.png)
14. **Windows text**: right already on `main` (v200chars). In the test now.
15. **A note opens where it was left**, while My files stays open. (Deleting or adding a file reads the list again, and the places go.)
    ![](../shots/critsubjectsfix/15-place-kept.png)
16. **An empty note** says "This note is empty."
    ![](../shots/critsubjectsfix/16-empty-note.png)
19. **Delete names the file**, and a name that is too long ends in "…".
    ![](../shots/critsubjectsfix/19-delete.png)
    ![](../shots/critsubjectsfix/19-long-name.png)
20. **Add files** has a line about PDFs.
    ![](../shots/critsubjectsfix/20-pdfs.png)

## Search

17. **"resistor" and "binary"** list the tool of that name first ("Decide, or know", 4).
    ![](../shots/critsubjectsfix/17-search-resistor.png)
    ![](../shots/critsubjectsfix/17-search-binary.png)
18. **"further", OK**: the first Further Maths row is the top one.
    ![](../shots/critsubjectsfix/18-further-maths.png)

## Looked wrong

21. **Titles too wide for the big letters** are in the smaller ones.
    ![](../shots/critsubjectsfix/21-title.png)
22. **The mask is seen whole**; its row is called Mask/Bits.
    ![](../shots/critsubjectsfix/22-mask.png)
23. **Formulae**: a formula on several lines is one bar, and Edexcel's power is written xln(a), with no spaces to fall apart at.
    ![](../shots/critsubjectsfix/23-highlight.png)
    ![](../shots/critsubjectsfix/23-power.png)
24. **Unit circle**: the lit letter lies over the lines, in every quadrant.
    ![](../shots/critsubjectsfix/24-unit-circle.png)
25. **1 row, 3 columns.**
    ![](../shots/critsubjectsfix/25-one-row.png)
26. **Letters of answers with gaps**: right already on `main` (critcalcfix takes them off when one is missing). Maclaurin is in the test now.

## For Criftal

Copied from the critique, not tried again and not touched:

- Oxidation State, KO₂ and NaO₂: O is -0.50, then "Not whole: the atoms of O are not all in the same state". In a superoxide both are -1/2.
- Gravity: Force, g, V says "Height above surface (or empty)", but empty with mass and radius given is "Not enough values". Typing 0 works.
- "Accuracy: As the data" isn't: Biology gives 80.0 for 40 mm ÷ 500, 33.3 for 1 of 3 and 91.00 for 9 %; Physics gives 0.33 for the same 1 and 3.
- "Fill in one more value" on an empty form that needs two.
- A slip in a formula (NH4No3, XY) wipes the box after "Not a formula. Check capitals".
- Weak and strong acid begin with "Conc. before dilution"; the Concentration most people want is the 9th row.
- Lists of choices have "(choose)" as number 1, so OK 1 picks nothing.
- TAB while a value is being typed does nothing.
- Mole Fraction's column heads overlap. Calorimeter's "(=its mass, g)" is printed into "cm³".
- Powers fall apart (10¹ ⁵, 10⁻¹ ⁹); a list says "Q1 0".
- The working says a number twice ("=0.5=0.50 Ω", "=3=3.0"), and "The total is the charge, +0".
- "200 J or W": one of them. A sphere's capacitance under two point charges, which nobody asked for.
- Three Alleles has an empty row with "← →".

## Notes

- Nothing came into the job's inbox. No other repository has a branch from it.
- The core grew by about 4 KB (undo and copy in the shared screens, the search's order, My files). `sizes.txt` has the new size.
- Frames recorded again, each looked at: five of My files, Delete's question, a binary file as a note, one page of Edexcel's booklet.
- What the critic wrote and this job's list did not have was left alone.
