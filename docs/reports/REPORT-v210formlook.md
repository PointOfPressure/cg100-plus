# Forms that can be read (v210formlook, for 2.1)

**What you see now**

1. Every Mechanics form (Solve a Question, A-level and Further, and the Formula Solver's) says in words what each row is: "Mass m 5 kg", "Friction F finds it", "Pull up the slope P none", with a sentence about the lit row and a drawing that fills in as you type.
2. You type only what the question gives. What isn't mentioned is taken as smooth, light, from rest ... and says so; what can't be guessed is named: "Still needed: mass". The answer is rows of words to 3 significant figures ("Acceleration a 3.20 m/s² down"), with the arrows in the drawing, and EXE opens the Working.
3. TOOLS has What Is This? for every row of a list and for the form, and Input Descriptions is one readable list that opens at the lit row.

**What is still weak**

- Nothing here was run on a real calculator by me. Your build (3893557f5) is older than the last fixes.
- Moments takes no relation between two unknowns ("R₂ = 2R₁"): you have to write the equation yourself. The moment of a force given as a vector (7367/3M 2025 Q7) has no form that search finds.
- "Lift" in search gives Constant Acceleration and Physics first, not Connected Particles. Words for vector formulas in t give Motion with Vectors, not Variable Acceleration.
- An answer with e to a long power is tall, so only three or four answers are on the screen.
- A row says "gmu" if you type a small u where you meant μ.
- In Spanish a projectile's answers have no drawing: "sobre la horizontal" needs the whole width. In all other languages it is there.
- With one value typed, "finds it" can come late: 1.2 s on the emulated calculator in Constant Acceleration, longer in Projectile. It is worked out behind the screen and any key ends it, so typing doesn't wait.
- Opening a Mechanics form takes 47 ms longer than before (212 instead of 165).
- After Calculate or a search, Distribution or Statistics takes 48 ms to open instead of 12, and Graph now and then 62: there isn't room for all of Casio's apps beside a Further form, so they are closed and read again. The tab bar still comes in 3 ms. Going back to the search from a Further form or a note with a drawing takes 50 to 90 ms longer, for the same reason.
- A row that has to be typed even when it is nothing: "B before" in a Further collision wants its 0 (it says so). The old form took it as 0.
- Smooth letters outside forms, the switch per place and LaTeX typing are v210fonts-private's, as you said on 31 Dec.

![before and after](../shots/v210formlook/forms.png)

More: [Tools and Working](../shots/v210formlook/tools.png), [springs, moments, pulleys, collisions](../shots/v210formlook/more.png), [four dark themes](../shots/v210formlook/themes.png), [letters: Casio's spacing and set close](../shots/v210formlook/close.png).

## The structure, and why

One view for all engines: `formview.c` (rows, answer, TOOLS) and `fpic.c` (drawings). An engine keeps its values, solving and key loop, and hands over a table of words (`x_look.c`, `x_flook.c`, `x_xlook.c`) and a few functions that read its rows.

Why not a new form engine: the four engines' answers are tested by thousands of checks, and Show Me, Practise, Send, Check and Documents talk to them through `formio.h`. A table of words can't change an answer. `docs/FORMS.md` says how a form is moved; for most it is only the table.

Both parts are in CGFORMS.CGP, which every installation has. The core didn't get them.

## Item by item

| wanted | was | now | checked by |
|---|---|---|---|
| words first | θ=, m=, μ= in Casio's big maths letters | words, the letter small and grey beside them, value and unit at the right, six rows | v210formlooktest `rows`: no row without words and a sentence |
| the lit row's sentence | all of it in one long text behind TOOLS | one line over the tabs, only when it says more than the name | `look`: nothing cut in six languages, both letter settings |
| a drawing | none, or in some forms filled cards | thin lines beside the rows, the lit part in the accent colour, values as typed. One function places every label: 3 px clear of everything | `look`: short, long and minus values; no label left out, no ink outside |
| order | the engine's | the question's; seldom used ones under More, which opens by itself when something is in it | `rows`: every field of the engine is there once |
| what is found | nothing until EXE, then "Not enough given" | "finds it", "needed", "Still needed: ...", "These don't fit together" while typing | `taken` |
| empty rows | refused | a found one is never assumed; then the fewest assumptions; said in the row, first in the answer and in the Working | `taken`: one case for each form that assumes something |
| direction | a minus sign you had to think of | up/down, towards/away in words, LEFT and RIGHT turn it. a = 2 up a slope with no pull says it can't, a = 2 down gives μ = 0.342 | `taken` |
| the answer | a=-3.202590209 | words, 3 s.f. (said so), FORMAT for all digits, exact stays exact, most wanted first | `same`, `engines` |
| descriptions | "Fill in what is given; the rest are found..." | What Is This? and Input Descriptions, written once | `tools`: every form there is |
| letters | three sizes and two fonts on a page | Casio's smaller letters set close; or all smooth (Smooth Text, off by default). Smooth Notes is apart | `fonts`: no screen has two sets |
| languages | labels in letters | every new word in five languages (871 each) | `langs`: each answer has the same row, number and place in all six |

**Casio's letters set close.** Each letter comes as near the one before as an even gap allows, by its ink. The pixels are Casio's. Screens Casio's OS has keep Casio's spacing.

**Found on the way in the engines**

- Two discs that collide off centre: the velocity after was refused or wrong when both parts change. Momentum is now taken as a whole.
- A spring let go on a rough slope was refused. It answers now (1.52 m, 2.61 m/s in the test).
- BACK out of TOOLS crashed on forms in the old look; 2D shapes could crash. Both mended.
- In other languages an answer lost its words, its place and its number in the drawing, because the engine's label was already translated. The engine now gives the English one too.

## The same answers as before

A sweep over all 36 Mechanics types of Solve a Question, up to 400 partly filled forms each, with AQA's and with Edexcel's board, old simulator against new: 3,233 cases, every answer identical; 134 more (Slope and Moments) are answered now where nothing came out before, because friction or the beam's mass wasn't given. The Formula Solver's 17 mechanics tools: 196 cases, every number identical. What it couldn't find it listed as "?"; those lines are gone.

## Speed and memory

Milliseconds on the emulated calculator (`v103perfemu.py 'Question solver'`, Constant Acceleration), from the key to the last change on the screen that isn't the cursor or the working out behind it:

| key | before | after |
|---|---|---|
| DOWN in the form | 9 | 14 |
| a digit | 10 | 15 |
| EXE after a value | 10 | 18 |
| to the answer | 241 | 37 |
| DOWN in the answer | 14 | 11 |
| back to the form | 11 | 18 |
| opening a form from the list | 165 | 212 |

- The limit was 10 ms a key. Every key keeps to it; **opening doesn't: 47 ms more**, because the form view is a part of its own that is read and unpacked first. Forms without the new look don't pay for it.
- My first numbers here were wrong. I had counted instructions on the PC, where the drawing's decimals cost nothing; on the calculator a DOWN took 41 ms. The drawing now counts in whole numbers.
- After a value, what it will find is worked out behind the screen: up to 1.2 s with one value in Constant Acceleration, and any key ends it.
- Letters are drawn faster everywhere than on main (a search list 2% less work, counted on the PC).
- Memory: the forms' words and drawings lie in two parts of their own (`fview`; `flook` for Further Maths), not in the solver's, so what isn't a Mechanics form has what it had.
- Found late: with every app open, a Further collision said "Memory ERROR" while you typed, because the new parts took what the symbolic maths needs. CG100+ now keeps about 200 KB more free for a form: when Calculate or a search opens, Statistics and Spreadsheet are closed for it first, Graph last. With the answer worked out about 300 KB are free, on main 260 to 300. The form is in `v210perftest` now.
- In the same place saving what you typed could fail for want of 64 KB; it asks for 2 KB now.
- Leaving a form gives back all its memory, and 200 openings leave nothing behind (`same`).

## The student's day

About 32 questions, from HOME, by what the screen says: AS 2025; A-level Paper 2 of 2019, 2022, 2023, 2024 and 2025; Further 7367/3M 2025. What stopped it, all mended unless it is in the weak list above:

- "Taken as smooth" where nothing can rub (two hanging masses); friction hidden under More; the angle of a pull hidden.
- A letter asked for wasn't the first answer; no visible place for "v = 10 when t = 3"; "(k)i+(5k)j".
- A beam with nothing on it was taken as light; support 1 drawn when there is none.
- Answers as bare text ("F=-R=10i-5j"), the same name twice, a velocity with no name after "Greatest v".
- "needed" on a form nobody had touched; "Finds: length of string" for a typed row; the wrong message for a position in t.
- Sentences longer than the screen, long vectors not rounded, a flat slope drawn steep and a steep one flat, labels running into each other.
- Searching "ball released from rest" or "hits the ground" led to statistics.

## Tests

- New: `v210formlooktest`, 5,594 checks (0 need the OS image). In run.sh's lists, baseline.txt, public.txt and groups.
- Old suites that count DOWNs run with `SIM_ROWS=1` (the rows in the engine's order), so no case was dropped.
- The first `--touched` run was red. Mended in the forms: a key's cost, the memory in Further forms, Casio's apps opening late, and Edexcel's "how to sketch a graph", which I had switched off for an empty form.
- Changed because the screen changed on purpose: `critcalcfixtest`, `edxsearchtest`, `gcseboardtest` ("Radius=" on AQA too), `gcsestattest` (EXE for the Working), `opt1test`, `perf2test`, `pfix1test`, `roundhalftest`, `ux9test`, `v110auditmathstest`, `v200animtest`, `v200animalltest` (a form's drawing changes at once), `v200fmoptstest`. No case was dropped.
- The last `--touched` run: 336 of 338 suites at their baseline. The other two were test bookkeeping: `packcoreemutest` wanted the form view opened at HOME too (it isn't, on purpose), and `v210ghfasttest` read latetest's time in GitHub's plan as I had measured it on a busy PC (993 s). I put in the time there was before, by its number of checks (489 s, an estimate). After that only these suites were run again, not all of them.
- `latetest` took elog.c's last keys (bytes) for an address. It now knows them by name.
- Constant Acceleration takes 19 keys in `v200uxtasktest`, it was 18: the Working is one EXE behind the answer.
- `lettertest`: 10 screens recorded again, all of moved forms.
- `v210bigsearchtest`'s cost was recorded again: a list has grey words now.
- `formtest.py` isn't in the baseline. It compares old screens and passes 282 of 486. I left it alone.

## Not done, on purpose

- `cards.c` stays until Financial and Geometry are off it (v210uncard).
- Free Body is an app of its own, not a form.
- Search still finds forms by its own words, not by the new sentences.
- All other forms: v210formall.

## For Criftal

- Edexcel's own rows (Slope, Projectile, Variable Acceleration, F = ma, Ladder, Stages, Vertical Line) still have the old look. They work as before. They need only a table each, docs/FORMS.md.

## The inbox

- 30 Dec 21:20, shared parts first: done, the first four commits.
- 30 Dec 23:30, the friction sentence cut (1/31, 1/147) and a label missing (1/146): mended.
- 31 Dec 00:35, leave the fonts, end soon: done so.
