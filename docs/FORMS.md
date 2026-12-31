# One way to talk to a form

CG100+ has four kinds of form, each with an engine of its own:

| engine | what | file |
|---|---|---|
| `FIO_SCI` | the subjects' forms (Chemistry, Physics, Biology, GCSE Maths) | `sci.c`, adapter `sci_io.inc` |
| `FIO_EQX` | Solve a Question's types and the Working tools | `x_eqx.c` + `x_solve.c`, adapter `x_eqx_io.inc` |
| `FIO_FORMULA` | the Formula Solver | `x_formula.c`, adapter `x_formula_io.inc` |
| `FIO_CS` | Computer Science's and Discrete's tools | `cs.c`, `dm.c`, adapter `cs_io.inc` |

What works with forms (practice, showing, checking, sending) uses `src/formio.h` and needs to know none of them.

    char t[64];
    fio_field_t f;
    fio_answer_t a;
    fio_line_t l;
    if(fio_open(FIO_ID(FIO_EQX, XS_SUVAT), FIO_FRESH)) {
        for(int i = 0; fio_field(i, &f); i++) ...               /* name, unit, kind, shown, needed, usual range lo to hi, its letter (sciences) */
        if(fio_set(1, "4") && fio_set(3, "2") && fio_set(4, "5") && fio_solve()) {
            for(int i = 0; fio_answer(i, &a); i++) ...          /* a.name, a.text, a.unit, a.v (NAN: no number), a.e to draw */
            for(int i = 0; fio_line(i, &l); i++) ...            /* the Working, l.kind: a line, a heading, a note, a table row */
        }
        else ...                                                /* fio_err: the words the screen would say; fio_err_field */
        fio_close();
    }

**What it promises.** A value goes through the form's own editor and `fio_solve` through its own Execute: what the screen refuses is refused in
the same words, and an answer is the one the screen shows. Nothing is drawn and no key is waited for. With `FIO_FRESH` the student's own values,
and the result under it if one is on the screen, are there again after `fio_close`.

**Three ways to open.** `FIO_FRESH`: an empty form, to work something out. `FIO_MINE`: the student's own values, to read them or to put a question
there and then `fio_show(id)`. `FIO_HERE`: the form that is on the screen now with its result, only to be read; `fio_id()` says which it is.

**Rules**

- Open, use and close in one go: no key wait and no drawing of the form below in between. One form is open at a time.
- Choices first: they say which rows are shown (`f.shown`). A choice is set by its words or as `#0`, `#1`; numbers are safer, words are translated.
- Values are the evaluator's text: `2x^(2)-3x`, `(x+1)/(2)`, `sqrt(3)`, `1.5E-3`. `e` is the number, `E` the power of ten; other letters become
  capitals, `x` stays. A table has tabs between cells and new lines between rows. `""` empties a field.
- `a.e` and `l.e` are good until the next call. An answer whose `v` is NAN is a text, a point, an expression or a binary number: compare its text.
- A form may have no answers, only lines (Sign Change), and an answer may carry `set` (Solution 1, 2).
- Field numbers of a type can differ between exam boards. Find a field by asking, or stay with one board.
- A long sum typed into a field can come back shortened to 8 digits by `fio_get`, as the form itself does it: keep your own text if you need all of them.
- Some calls take as long as the key would: `fio_solve` as Execute, `fio_lines` as opening the Working.

**Usual values.** `f.lo`, `f.hi` is what is usual in a question, in the unit picked; NAN: not known. The subjects' forms have theirs in `sci.c`; the 60 most
used maths types (all 55 A-level types of Solve a Question and five Working tools) in `x_usual.c`, one line each. `fio_fill_usual(seed)` puts such
values into a fresh form of these 60 and solves it, up to 12 draws; the same seed gives the same question. It is false where nothing is known: the
other forms, and a type that has other rows on Edexcel's board.

**Not covered.** Free Body (a drawing, not a form), Computer Science's pages of facts, and the row in Discrete that only chooses a topic. Transformation, Range,
Inverse and Composite choose among Graph & Table's graphs, so they open only when there is one.

**A new form** in one of the engines needs nothing but a line in `tests/v210forms_cases.py` (the test names the forms without one). **A new engine**
is one function like `cs_io` (the calls are the `FIO_..._` list in `formio.h`) and its row in `call()` in `formio.c`.

**Trying it.** The simulator takes the calls from a script, one a line, tabs between the words:

    printf 'open\t1\t30\t0\nfill\t7\nfields\nsolve\ndump\n' | SIM_APP=forms cgos/sim/build/sim

`FORMIO_LOG=file` on any simulator run compares the form its keys end on with the same values through the interface;
`tests/v210formstest.py --log file` reads that, so every suite that fills in forms also checks this page's promise.
Not for suites that count what is unpacked or drawn (`latetest`, `v200langtexttest`): the comparison opens every part, and they fail.

# How a form looks

A form that is filled in has one look, drawn in one place: `formview.c` (the rows, the answer, TOOLS) and `fpic.c` (the drawing beside them), in the
part CGFORMS.CGP that every installation has. An engine doesn't draw. It keeps its values, its solving and its key loop, and hands `formview.h` two things:

- a **look** (`fv_look_t`): data. What the rows are called, what is said of them, what the answers are called, the drawing.
- a **form** (`fv_form_t`): a few functions that read the engine's own rows, and solve quietly. One for the engine, not one for each form.

Every form has it. The engines' sides are `x_eqx_view.inc` (Solve a Question, the Working tools), `sci_view.inc` (the subjects), `cs_view.inc` (Computer
Science, Discrete) and `x_formula_view.inc` (Formula Solver). The looks written by hand are `x_look.c`, `x_flook.c`, `x_xlook.c` and `lk_pure.c`, `lk_fpure.c`,
`lk_fmore.c`, `lk_stat.c`, `lk_form.c`; the drawings that several of them use are in `lk_draw.c`.

**A form without a look of its own** gets one made from its engine's table when it opens (`auto_look()`): the name, the letter, the sentence and what an empty
row means are taken from there. So a new form is in the view from its first day. Where the table's name is only a letter, its words are one line in
`lk_words.c`, by the form's title and the row's label; the simulator says `BARE` for a name that is still only a letter. The subjects' forms have
their names, sentences and pictures in their own table (`sci.c`). Write a look by hand when the order, a direction, a drawing or "taken as" needs it.

**What it does by itself**, once a form has a look: words first and the letter small beside them; the sentence about the lit row over the tabs; "finds it",
"smooth", "needed" in the rows and "Still needed: mass" when Execute can't yet; a direction in words beside its value, turned with LEFT and RIGHT; the
answer as rows of the same words, to 3 significant figures, FORMAT for all digits; the drawing with what was found; What Is This? and Input
Descriptions in TOOLS; Fonts, themes, Large Text, languages, Full Screen.

**Moving a form**

1. Write its rows, in the order a question gives them. The row's number is the engine's, the place is yours:

       { SL_Q, 0, "Coeff. of friction", MU, "0 for smooth. Not given and not asked for: leave empty", "smooth", "0", "Taken as smooth (no friction given)" },

   the words, the letter the exam uses, one sentence, what an empty one means, what the engine is given then, the answer's first line then.
   `FV_MORE`: seldom needed, under the row More at the end (it opens in place, and by itself when something is in it). `FV_PLAIN`: the sentence
   says no more than the name, so it is only in Input Descriptions. `.way`: its direction in words. `.unit`: where the engine has none.
   `.only`: the choices of the first row it belongs to; with the others it isn't there, unless something is in it. `"Mass that falls|Mass in front"`: words
   by the first row's choice. Another row decides: the look's `.pick`. `FV_MUST`: the engine takes an empty one as 0 without a word, so it is asked for.
2. Name the answers whose label is a letter or a shorthand (`fv_ans_t`); a label that is a row's letter has that row's words already.
3. What Is This?: what it is, when a question needs it, one short example.
4. A drawing, if there is something to draw (else leave it out: the rows then have the whole width). It is a function that is told the room
   (`p->w`, `p->h`), asks for values with `fp_num(row, if empty)` and draws with `fp_line`, `fp_arrow`, `fp_arc` ... Each part names the row it belongs to and is lit
   with it. Labels go through `fp_row` (the row's value, or its letter) and `fp_label`, which only say at which point and on which side: the place that
   is free, 3 px from every line and other label, is found for them. Never place a label by hand, and draw no boxes, panels or fills round things.
   `FP_HERE` is a label that stands on its point or not at all: a number inside one part of a Venn diagram. `fp_bell()` and `fp_shade()` are the normal
   curve. `fp_at(row, x)` is the value of a curve that was typed, so a graph is that curve and no other; with a letter in it, or no ends yet,
   draw the sketch. A drawing has 90 pieces at most.
   Two engines with the same question share the drawing: `.map` says which row of this form is each row of the other one (`FP_NONE`: none,
   `FP_IS(k)`: a choice this form doesn't have, always its k-th).
5. Its line in `xl_look()` (Formula Solver: `xl_formula()`). Nothing else: Show Me, Practise, Send, Check and Documents talk to the engine through `formio.h` and see no difference.
6. Its lesson (`cgos/lessons/forms/`) and the old tests press the rows in their new order. `tests/v210formlooktest.py` and `tests/v210formalltest.py` (every
   form of every engine and board, paper questions from HOME, the search) find what is cut, overlaps, has no
   words or solves differently.

**An empty row** is found if the others settle it. Only if that can't be is it taken as what not being mentioned means, the fewest of them, and it is
always said: in the row, as the answer's first line and in the Working. A mass, a length or a speed is never taken: it is "still needed". An answer
that doesn't depend on it is given all the same (`FV_LETTER`).

**What else an engine can say** (`fv_form_t`; NULL or false: nothing). `grid`: a table over or under the rows. `line`: a row that is text and not maths (a program's
line, a list of sets). `turns`: LEFT and RIGHT change this row's unit. `key`: changes when something changes that the values don't show. `digits`: the answers
keep all their digits, for the values an iteration goes through. `kept`: they stay in the engine's order ("Solution 1" and what is under it). `ready`: the engine
rounds by itself. `caps`: the letters are a diagram's, ABC and never abc. `then`: one more thing to do with the answer, a row in TOOLS. `other`: a key of the
engine's own beside an answer. `FV_SHOWN`: a row that is only read. The look's `.found`: answers are called as another look has them, and
`.speaks`: it has something to say with nothing typed. FORMAT turns every answer on the page to decimals and back (`fv_decimals()`).

**Letters.** A letter typed for something not known (`3k`) brings the rows with `FV_FORLET` out of More ("Also given"), and is the first answer. `.with` (a bit
for each row): what an empty row is taken as counts only when one of those has something in it (a beam is light when something else is on it). [DEL] on an
empty row says that the question asks for it: the form's `.asked`.

**Answers in words.** An entry whose `lab` begins with `*` is for a line that ends so ("*above i"); `"then v"` names the v that goes with the answer
before it ("Greatest v at t=5.9"); `"Across m/s"` tells a speed from a distance the engine gives the same label. The look compares English with
English: `fio_answer_t.en` is the label before it was translated, because two of ours can be one word in another language.

**Words.** No sentence for what the name says already. No keys that anyone would guess. Sentences fit one line of the screen, in every language: about 52
letters; a longer one is shortened at the end of a sentence or of one of its parts, never inside brackets or after "e.g.", so its start has to stand alone. New ones go into `cgos/lang/*.tsv`. No name ends in
a full stop (the translator takes it off), and a word CASIO's own dictionary has ("Range", "Times", "Angle", "Formula") comes out as CASIO means it: write
"Horizontal range". Lists have a few grey words at the right (`menu_say`) and What Is This? in TOOLS (`menu_what`), never a line under them.

**Typed as printed.** A curve typed with its name ("y=4-x²" in the row y, "f(x)=..." in the row f(x)) is taken without it (`own_name()`, x_eqx.c).

**Time.** What "finds it" and "needed" are is worked out after the screen is drawn, by solving quietly, and any key ends that at once (`work_stop()`, busy.c).
A form never waits for it.

**What the simulator says**, for tests, with `SIM_TEXTLOG=1`: `CUT` a sentence that lost something (`CUT what is shown << the whole`; `CUT WORD`: in the middle of a part, which is a fault), `BARE` a name that is only a letter, `OVER` a name that runs into its value, `PIC` a label with no room
(100) or ink outside the drawing (50), `LOOK`, `LOOKROW`, `LOOKEND` the look as written, `LOOKTR` a word and its translation, `LOOKANS` an answer's row, sign and value.
`SIM_FONTLOG=1`: `FONT` for each text. `SIM_ROWS=1`: the rows in the engine's order, for older tests that count DOWNs; `SIM_ALLROWS=1`: with those a choice makes idle.
