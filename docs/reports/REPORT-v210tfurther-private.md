# v210tfurther-private: every formula in the Further Maths notes is drawn

All 180 topics in `cgos/notes/further` were gone through one after the other. Worked examples and derivations have one step a line, drawn, with a few words
saying what was done. Formulas in tables are drawn. A short plain thing (x = 3) is still text.

| `notes.py check`, all boards | before | after |
|---|---|---|
| WRONG | 0 | 0 |
| WARNING, all | 882 | 63 |
| of these: maths typed out | 857 | 19 |
| of these: drawn as something else | 1 | 0 |
| of these: "the short answer is N screens" | 24 | 44 |
| screens, every topic and board counted | 1,380 | about 1,700 (+24 %) |
| words, the same | 72,176 | about 78,200 (+8 %) |

**The 19 lines left** are sentences or lists with two or three plain equations in them, such as "A = 2, B = 1", and read well as they are: 5.07, A1, D2, D10, FP2.5d, FP2.5e, FS1.6, I3, J1 (2),
MD1 (2), Md1 (2), Mv3, NU1, SA1, SC1, SD1 (the check stops at the first few of a note). The 44 are the first part of a topic: a drawn formula is two to three lines high.

**Longer than wanted** (over 1.6 times): H5 and E5 about twice, then E7, F6b, H3, SD7, ME3, G3, I1, SF1, D1, E8, SD6, SA6, B6. They are integrals and proofs that had three
or four steps in a line. Words were cut, steps were not.

## The maths itself

**No old maths was found to be wrong.** What was checked:

- Old and new compared term by term by a script, and every difference looked at: other wording, or the same thing written another way.
- SymPy: 2,512 formulas read; 200 comparisons of numbers and 853 with letters. Those that didn't come out equal are definitions, equations to solve, arithmetic modulo n or
  things the script can't read. A formula with no = in it can't be checked like this.
- `cgos/notes/further/check.py`: its 707 facts are right. Its trap for `det(` is gone, as that is drawn properly now.
- Added: "+ …" at the end of the series of eˣ, and some steps between two old ones.

Drawing mistakes of my own, seen in the pictures and mended: the cube root of 3 − x drawn as the (3 − x)th root of 3 (Ne1), y/x under the limit instead of beside it (TC1), "gradg" (8.05),
(tan α)² that read like tan(α²) (Mv3), "xarctan(x)" (E5).

## Five notes before and after

H5 Integrals with x² ± a²: ![H5](../shots/v210tfurther-private/H5.png)
E5 Inverse Trig Calculus: ![E5](../shots/v210tfurther-private/E5.png)
FP1 4.3 Conics, Tangents, Loci: ![FP1.7](../shots/v210tfurther-private/FP1.7.png)
SF1 Exponential Distribution: ![SF1](../shots/v210tfurther-private/SF1.png)
MD1 Circular Motion: ![MD1](../shots/v210tfurther-private/MD1.png)

## The check and docs/NOTES.md

Two more formulas can be read but are drawn as another one. The check has a WARNING for each, and they are in docs/NOTES.md:

- words or `lim_(…)` straight before a fraction go on top of its line: `"at "1/c` has to be `"at "*1/c`, `lim_(x→0) y/x` has to be `lim_(x→0) (y/x)`
- `root(3-x,3)`: the index comes first, `root(3,3-x)`

`v210notestest` has 10 new checks (263).

## How it was looked at

- Every topic as a picture, light and OLED: in light with the letters of v210tex, in OLED with the letters of this branch. One board each, another one in OLED where the topic has more.
  Not every board of every topic was looked at; the check draws them all.
- Search: no `find:` line, heading or link was lost; the search part of `v210notestest` passes.
- **Not run on a real calculator.** What to look at there is in DEVICE-TODO.md.

## Good to know

- **v210tex is not in `main`**, though the job's text says so. The notes were looked at with its letters in a copy of that branch.
- **A bug in v210tex**, not mended there as the branch isn't mine: a power with a subscript inside it, e^(iθ₁), is drawn lowered. `scripts()` in `cgos/src/tex.c` comes back to itself for the
  subscript and writes over its own static list. This mends it (tried in the copy: B9 is right with it):

```diff
diff --git a/cgos/src/tex.c b/cgos/src/tex.c
index d2fc1ff60..116afa7dd 100644
--- a/cgos/src/tex.c
+++ b/cgos/src/tex.c
@@ -345,7 +345,7 @@ static int scripts(expr_t const *e, int i, int b, box_t *n, int s, int look, boo
     box_t hi = { 0, 0, 0 }, lo = { 0, 0, 0 };
     int const t = up(s), at = tn;
     int his = 0;                            /* (the raised ones are kept first in the list by a mark: their y is moved after) */
-    static uint8_t which[64];
+    uint8_t which[64];                      /* (not static: slot() below comes here again for an x_1 inside a power) */
     int groups = 0, start[64];
     for(; i < b && is_script(&e->it[i]); i++) {
         item_t const *it = &e->it[i];
```

- Smaller ones in v210tex: "in" inside a power is taken for a word and set upright (the notes write e^(niθ)); cosech isn't in its list of functions; "xy dx" in a small fraction runs together.
- **Chemistry 3.2.6**, the table that is too wide, is in neither this branch nor `main`: not mended.
- This branch has v210cfurther-private and v210tmaths-private in it, which are not in `main` yet: merge those first, or this one brings them.
- `public.txt` had second lines for five suites, left from merges. There is one each now.
- Branches in other repositories: none. Inbox notes: none came.

## For Criftal

Nothing of yours was changed.
