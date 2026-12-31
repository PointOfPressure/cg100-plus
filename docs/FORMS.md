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

Solve a Question's types have it (`x_eqx_view.inc` is the engine's side, `x_look.c` and `x_flook.c` the looks), and so do the Formula Solver's Mechanics
(`x_formula_view.inc`, `x_xlook.c`). A type without a look is drawn as it always was; `LOOK_TYPE` (Further Maths: `LOOK_FTYPE`) and `LOOK_FORMULA` in `x_look.h` say which have one, so
that the others don't open the view's part.

**What it does by itself**, once a form has a look: words first and the letter small beside them; the sentence about the lit row over the tabs; "finds it",
"smooth", "needed" in the rows and "Still needed: mass" when Execute can't yet; a direction in words beside its value, turned with LEFT and RIGHT; the
answer as rows of the same words, to 3 significant figures, FORMAT for all digits; the drawing with what was found; What Is This? and Input
Descriptions in TOOLS; Smooth Text, themes, Large Text, languages, Full Screen.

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
   Two engines with the same question share the drawing: `.map` says which row of this form is each row of the other one (`FP_NONE`: none,
   `FP_IS(k)`: a choice this form doesn't have, always its k-th).
5. Its line in `xl_look()` (Formula Solver: `xl_formula()`). Nothing else: Show Me, Practise, Send, Check and Documents talk to the engine through `formio.h` and see no difference.
6. Its lesson (`cgos/lessons/forms/`) and the old tests press the rows in their new order. `tests/v210formlooktest.py` finds what is cut, overlaps, has no
   words or solves differently.

**An empty row** is found if the others settle it. Only if that can't be is it taken as what not being mentioned means, the fewest of them, and it is
always said: in the row, as the answer's first line and in the Working. A mass, a length or a speed is never taken: it is "still needed". An answer
that doesn't depend on it is given all the same (`FV_LETTER`).

**Letters.** A letter typed for something not known (`3k`) brings the rows with `FV_FORLET` out of More ("Also given"), and is the first answer. `.with` (a bit
for each row): what an empty row is taken as counts only when one of those has something in it (a beam is light when something else is on it). [DEL] on an
empty row says that the question asks for it: the form's `.asked`.

**Answers in words.** An entry whose `lab` begins with `*` is for a line that ends so ("*above i"); `"then v"` names the v that goes with the answer
before it ("Greatest v at t=5.9"); `"Across m/s"` tells a speed from a distance the engine gives the same label. The look compares English with
English: `fio_answer_t.en` is the label before it was translated, because two of ours can be one word in another language.

**Words.** No sentence for what the name says already. No keys that anyone would guess. Sentences fit one line of the screen, in every language: about 52
letters; a longer one is cut at the end of a sentence, so the first has to stand alone. New ones go into `cgos/lang/*.tsv`. No name ends in
a full stop (the translator takes it off), and a word CASIO's own dictionary has ("Range", "Times", "Angle", "Formula") comes out as CASIO means it: write
"Horizontal range". Lists have a few grey words at the right (`menu_say`) and What Is This? in TOOLS (`menu_what`), never a line under them.

**Time.** What "finds it" and "needed" are is worked out after the screen is drawn, by solving quietly, and any key ends that at once (`work_stop()`, busy.c).
A form never waits for it.

**What the simulator says**, for tests, with `SIM_TEXTLOG=1`: `CUT` a sentence that lost something, `OVER` a name that runs into its value, `PIC` a label with no room
(100) or ink outside the drawing (50), `LOOK`, `LOOKROW`, `LOOKEND` the look as written, `LOOKTR` a word and its translation, `LOOKANS` an answer's row, sign and value.
`SIM_FONTLOG=1`: `FONT` for each text. `SIM_ROWS=1`: the rows in the engine's order, for older tests that count DOWNs; `SIM_ALLROWS=1`: with those a choice makes idle.
