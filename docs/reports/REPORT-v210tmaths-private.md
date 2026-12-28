# v210tmaths-private: every formula in the maths notes is drawn

All 94 topics in `cgos/notes/maths` were gone through one after the other. Worked examples and derivations have one step a line, drawn, with a few words
saying what was done. Formulas in tables are drawn. A short plain thing (x = 3) is still text.

| | before | after |
|---|---|---|
| WRONG in `notes.py check` | 0 | 0 |
| WARNING, all | 523 | 44 |
| of these: maths typed out | the rest | 0 |
| of these: "the short answer is N screens" | 21 | 44 |
| words, all topics, each board counted | 31,802 | 34,791 |
| screens, the same | 595.7 | 769.8 |

**Longer than wanted.** All together the notes are 1.29 times as long. Most topics are under 1.6 times. The longest: H6 2.0, H5 1.9, E2 1.85, H3 and H7 1.8. There
the old text had three or four steps in one line, and each is a drawn fraction or integral now. Words were cut, steps were not.
The 44 warnings are the first part of a topic, which should be about one screen: a drawn formula is two to three lines high.

## The maths itself

**No old maths was found to be wrong.** What was checked:

- Old and new compared term by term by a script, and every difference looked at: all are other wording or another way to write the same thing.
- SymPy: 1,546 formulas read; 169 comparisons of numbers and 575 with letters, none wrong. A formula that has no = in it can't be checked like this.
- The integrals, derivatives, differential equations, distributions, tests and mechanics values of the examples, worked out again separately.

One in physics was drawn wrongly: 3.6.1.3, step 2 of the example, showed "7.85 0.050" with no sign between. It is `×` now.

## Five notes before and after

H5 Substitution and By Parts: ![H5](../shots/v210tmaths-private/H5.png)
G3 Using Derivatives: ![G3](../shots/v210tmaths-private/G3.png)
D1b Binomial: Any Power: ![D1b](../shots/v210tmaths-private/D1b.png)
R6 Friction: ![R6](../shots/v210tmaths-private/R6.png)
M2 Conditional Probability: ![M2](../shots/v210tmaths-private/M2.png)

## "Cover the Answers" covers a formula too

It covers bold words, and many results were bold. A drawn formula could not be bold, so about 260 places would have been lost. A formula between
`**` is covered now, in a line of words and on a line of its own (`cudb.c`, a few lines); it looks the same as without the stars. 204 formulas have them.
The others were the question itself, or stand in a table.

![covered](../shots/v210tmaths-private/cover.png)

## The check and docs/NOTES.md

Three formulas can be read but are drawn as another one. The check has a WARNING for each, and they are in docs/NOTES.md:

- words or letters straight after a fraction go under its line: `2/3x`, `a/b" and "r`
- `|a/b|` comes apart at the line: `abs(a/b)`
- `5*6` is drawn with nothing between: `5×6`

Also in docs/NOTES.md, but not checked: words in a formula need their spaces inside the quotes; how much room a fraction takes in a drawing.
`v210notestest` has 28 new checks (253).

## How it was looked at

- Every topic as a picture: light and OLED, AQA, and Edexcel where it differs. That was with the letters of v210tex, then light again with the letters of this branch.
  Those are larger: formulas ran into words in the drawings of A1, C1, D5, E1 and H4, and a table in E7 was 4 pixels too wide. All six are mended and looked at again.
- Search: `v210notestest` passes; the `find:` lines are as they were.
- All four builds: no error, no new warning. CGOS.g3a is under its limit (the change adds about 500 bytes of code).
- **Not run on a real calculator.** What to look at there is in DEVICE-TODO.md.

## Good to know

- **v210tex is not in `main`**, though the job's text says so. The notes were looked at with its letters in a copy of that branch. Two things for whoever merges it: it
  changes `cudb.c` close to the lines for covered formulas, so keep both; and its ∫ touches a tall bracket straight behind it (H6, `∫(x+1+2/(x-1))`).
- **Chemistry 3.2.6**, the table that is too wide, is in neither this branch nor `main`: not mended.
- Physics 3.6.1.3 still has two lines with typed maths (48 and 83). Physics was not part of this job.
- `public.txt` had two lines for `v210notestest`, left from a merge. There is one now.
- `v200langtest` was one below its baseline: v210cmaths had put "is" and "but" into the search's word list (`notes.c`), and `lang/same.txt` had the old list. Mended.
- Branches in other repositories: none. Inbox notes: none came.

## For Criftal

Nothing of yours was changed. If you write notes: a formula goes between `$` signs, a result to be covered between `**$` and `$**`, and `notes.py check` says which
lines still have typed maths.
