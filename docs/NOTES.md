# Notes: how a topic is written

The notes are one text file a topic, in cgos/notes/SUBJECT/. This page is all you need to write them. cgos/notes/example.md has one of every kind of
drawing, and cgos/notes/physics/3.6.1.3-shm.md is a whole topic.

Check a note, or a folder, and get a picture of every screen of it:

    cgos/sim/build.sh                                   # once, and after a git pull
    cgos/tools/notes.py check cgos/notes/physics/3.6.1.3-shm.md

It prints what is wrong with the line's number, and writes cgos/notes/build/SUBJECT-NAME.png. **Look at the picture.** More: --cover (the answers
covered), --theme OLED, --theme Amber, --letters small, --letters large, --board edexcel, --no-picture. WRONG must be mended. A WARNING is only worth a look.

## Rules

- **The top answers.** What stands before the first ## is about one screen: the answer to the question most people open the page with. The detail is
  below it.
- **Your own words, numbers and drawings.** Nothing is copied from a specification, a paper, a mark scheme, a book or a website: no sentence, no table,
  no picture.
- **Right, or not there.** Check every fact, value and equation against a second source. Leave out what you can't check.
- **It is for past papers.** Think of the question that sends somebody here. Say what earns each mark (+ lines), what loses it (! lines), and how many
  points so many marks want.
- Short sentences and plain words. No praise, no jokes, no "remember that".
- It is a page for revising: nothing in it is about having it in an exam.

## Where a note goes

| Folder | Subject | Boards |
|---|---|---|
| cgos/notes/maths | A-level Maths | aqa, edexcel, ocr, mei |
| cgos/notes/further | Further Maths | aqa, edexcel, ocr, mei |
| cgos/notes/biology | Biology | aqa |
| cgos/notes/chemistry | Chemistry | aqa |
| cgos/notes/physics | Physics | aqa |
| cgos/notes/computing | Computer Science | aqa |
| cgos/notes/gcse | GCSE Maths (Higher) | aqa, edexcel |
| cgos/notes/gcsebio | GCSE Biology (Higher; Combined Science marked) | aqa |
| cgos/notes/gcsechem | GCSE Chemistry (the same) | aqa |
| cgos/notes/gcsephys | GCSE Physics (the same) | aqa |
| cgos/notes/appliedscience | Applied Science | btec |

One file is one topic: what a student would revise in one go, about 200 to 600 words and 3 to 10 screens. The file's name is the topic's number and a
short name: 3.6.1.3-shm.md. A new file is all it takes. There is no list to add it to.

## The head

    ref: 3.6.1.3
    group: Further mechanics
    find: shm oscillation restoring force
    find: show that the motion is simple harmonic

    # Simple Harmonic Motion

| Line | What it is |
|---|---|
| ref: | The number in the board's specification. It is shown with the title, puts the topic in the board's order, and is found when typed |
| group: | The heading it stands under in the subject's list. Topics with the same words here stand together, in the order of their numbers. The board's letter or number before it ("B: Algebra") is left out: the list numbers its rows |
| find: | Words that should find this topic and are not on the page: other names, wrong spellings, how a question puts it. As many lines as you like |
| boards: | Only if not every board of the subject has the topic: boards: aqa edexcel |
| option: | Only for an option: its name, as the board writes it: option: Mechanics |
| # Title | Short: up to about 28 letters with the number |

Where the boards differ, name them, with a comma between: "ref: aqa 3.6.1.3, edexcel 5.1". The same goes for group: and option:. A value without a board
is for the boards not named. (So a comma can't be in a ref: or a group:.)

A required practical is a topic of its own: "ref: RP7", "group: Required practicals", the file RP7-short-name.md. They stand last in the subject, RP1 to RP12, and
"required practical 7", "practical 7" and "rp7" find it. What the practical is about stays in its own topic: link both ways.

Numbers that start with 0 are for what goes with no topic, and stand first in the list without their number: 0.1 command words, 0.2 maths skills,
0.3 practical questions.

## The page

| Written | Shown |
|---|---|
| ## Heading | A section. TOOLS > Contents lists them, and a search opens the page at the right one |
| find: words | Right under a heading: words that find this section |
| - text | A point |
| 1. text | A numbered step |
| + text | A green tick: this earns a mark |
| ! text | A red cross: a usual mistake, written as the mistake (`! "Mass is a force."`). Advice is a + line |
| > text | A line at its left: a statement to know as it stands |
| **words** | Bold: the key words. "Cover the Answers" covers them |
| **$x=2$**, **$$x=2$$** | A formula that is covered too: the result of an example. Without "Cover the Answers" it looks as it does without the stars |
| Word :: what it means | A definition. Its meaning is covered as a whole |
| $a=F/m$ | Maths in a line |
| $$a=-ω^2x$$ | Maths on a line of its own |
| $$a=-ω^2x$$ given | The same, marked: the exam's booklet has it |
| $$F=ma$$ learn | The same, marked: it has to be known by heart |
| ---  | A line across |

An empty line is a small gap. Every line of the file is a line on the page, which goes on in the next row when it is long: write a paragraph as one line.

**Characters.** Write Greek, ², ₂, ⁻¹, ×, ÷, ±, √, ≤, →, ⇌, °, Δ as they are: H₂SO₄, m s⁻¹, 10⁻³. The check names one the calculator doesn't have.

### Maths is drawn

Maths looks as it does in a printed book: letters slanted, numbers and names (sin, ln, lim) upright, + and = with room round them. All of that comes by itself; what is typed is in
the table below. Names of more than one letter are upright too: v_(max), pH, E_(total). Typed out in a line of words it is very hard to follow, so:

- **Drawn**, between $ signs: every fraction, root, integral, sum, matrix and column vector, every derivative dy/dx, every power that isn't one plain digit, and
  every step that is worked out.
- **Plain text**: single letters and numbers in a sentence, x = 3, units (m s⁻¹), H₂SO₄, 3 × 10⁸.
- **One step a line.** The words say what was done, the line under them ($$) shows it. Not three steps with = between them in one row.
- Steps that begin with = stand under each other, their = signs in one column, also with words between them. A heading, a drawing, a table, a link or a $$ line that
  doesn't begin with = ends the column.

Bad:

    3. ∫ 2u/(1 + u) du = ∫ (2 − 2/(1 + u)) du
    4. = [2u − 2 ln|1 + u|] from 0 to 2
    5. = **4 − 2 ln 3**

Good:

    3. Divide:
    $$∫_0^2 (2u)/(1+u)*du=∫_0^2 (2-2/(1+u))*du$$
    4. Integrate:
    $$=[2u-2ln(1+u)]_0^2$$
    5. Put the ends in:
    $$=4-2ln(3)$$

![The same five lines, typed out and drawn](shots/v210typeset/bad-good.png)

The check has a WARNING, with the line's number, for maths that is typed out: a / between letters or brackets, ∫ or √ outside $ signs, ½e²ˣ, more than one = in a line. It
leaves units (m/s), and/or and dates alone. It is sometimes wrong: then leave the line as it is.

Five formulas can be read but are drawn as something else, and the check has a WARNING for them too:

- What stands straight after a fraction goes under its line: 2/3x is 2/(3x), and so are words, a/b "and" r. Write 2/3*x and a/b*" and "*r. The same after [..]: [H⁺]/[HA]*", "*pK_a.
- |a/b| comes apart at the line. Write abs(a/b).
- 5*6 is drawn with nothing between the numbers. Write 5×6.
- What stands straight before a fraction goes on top of it: "at "1/c and lim_(x→0) y/x. Write "at "*1/c and lim_(x→0) (y/x).
- root(3-x,3) is the (3 − x)th root of 3: the index comes first. Write root(3,3-x).

Words in a formula need their own spaces, inside the quotes: x=1" or "x=2.

In a line of words maths is small, on a line of its own ($$) large. Steps that are too wide are all drawn small, and one that still is goes on in the next row, before an = or a +.
A formula in a line of words can't go on: the check reports it. A page turn never cuts a formula, a line or a table's row: what doesn't fit is on the next page.

| Written between $ signs | Drawn |
|---|---|
| (a+b)/(2c) | A fraction. Brackets round what is above and below |
| ∑x^2/n, ∫1/x*dx | The sign stands in front of the fraction. For a sum over n, brackets: (∑x)/n |
| dy/dx, d^2*y/dx^2 | Each one fraction |
| x^2, e^(-kt), u_n, u_(n+1) | Raised, lowered. z* with nothing behind it to multiply: the conjugate |
| sqrt(x), √(x), root(3,x) | Roots |
| ∫_0^2 u*du, ∑_(r=1)^n r^2, ∏_(k=1)^n k | The large sign with its ends. An end longer than one letter or number in brackets: ∫_0^(π/2). Without ends: ∫y*dx/dt*dt |
| int(f,u,0,2), int(f,u), int(f,0,2) | The same: f by u from 0 to 2; without ends; by x |
| sum(r^2,r,1,n) | The sum of r² for r = 1 to n |
| [x^3/3]_0^2 | What is left after integrating: square brackets, the ends at their right |
| lim(h→0, f(h)) | lim, with h→0 under it |
| abs(a/b) | Bars as high as what is between them |
| col(1,2,3), col([[1,2],[3,4]]) | A column vector, or a matrix, in round brackets |
| cases([[x^2,x<0],[2x,x>=0]]) | One brace, a row for each case: the value, then when |
| "if", "m s⁻¹" | Words and units inside a formula: upright, with a space round them |
| ≠ ≈ ≤ ≥ ≡ ⇒ ⇔ → ± | As they are, or <> <= >= |
| [[1,2],[3,4]] and [[1],[2]] | A matrix, a row in each inner bracket; a column. Up to 36 numbers. A fraction before it: 1/16*[[1,2],[3,4]], with the * |
| det([[a,b],[c,d]]) | The same between bars. det(A-λI), of anything else: the word det |
| bar(x), bar(A·B) | A line over it: a mean, NOT |
| vec(a) | Bold and upright: a vector, as print has it (with System > Display Settings > Fonts > Notes and Working on Casio: a line under it, as written by hand) |
| dot(x), ddot(x) | One dot, two dots over it |
| abs(x), P(A\|B), f'(x), (a, b) | As they are written |
| theta, pi, ω, λ, ·, ⊕, ∩, ≤, → | Greek by name or as it is, and signs |

Outside $ signs a letter can't have a bar or dots; the check says so.

**Tables.** A row begins and ends with |. The first row is the heading. Up to 6 columns; 2 or 3 read best. A cell goes on in the next row by itself. A cell can be
one whole formula: $1/cos(x)^2$. For a | inside a cell write \|. When its longest words don't fit side by side, a table is drawn in smaller letters. When that isn't enough
either, the words are broken, and the check says how much too wide it is.

    | Mitosis | Meiosis |
    |---|---|
    | two cells, the same | four cells, all **different** |

**Code.** Between a line ```code and a line ```: pseudo-code, a program, SQL, assembly language. The letters are all as wide as each other (JetBrains Mono; CASIO's with that row on Casio), one size, spaces stay, and
nothing in it means anything else. Up to 39 characters a line.

## Boards

A note serves every board that has the topic. A board **adds** to it. What only some boards need goes between two lines that start with @:

    @ edexcel ocr
    ## Proof by contradiction
    ...
    @ all

From the first line on, only those boards see it, up to the next @ line. "@ all" is everybody again. Headings, drawings, find: lines and single
lines can all stand there. A student sees only their own board's text, and it is not said that another has more. The check goes through every board.

## Links

A link stands on a line of its own and becomes a row to choose:

| Written | Opens |
|---|---|
| [Damping](note:3.6.1.4) | Another topic of the subject, by its number |
| [Resonance](note:3.6.1.4#Resonance) | One section of it: the words of its heading |
| [Vectors](note:maths/J1) | A topic of another subject: its folder, a stroke, its number |
| [SHM: put numbers in](form:SHM) | A subject's form, by the name it has on the calculator. Also Computer Science's tools and Discrete's topics |
| [This one in the form](form:SHM;Amplitude=0.05;Period=0.80) | The form with numbers filled in: a row's name = what is typed, in the unit the row starts with |
| [Solve one](solve:Binomial Hypothesis Test) | A type of Solve a Question, by its name |
| [Practise](practise:SHM) | Questions of this kind |
| [Show me](show:SHM) | The lesson |
| [More](search:damping) | HOME's search with these words |

The check knows the forms, their rows and the types, and offers the nearest names. A link to a note that isn't there yet, and practise: and show: until those
are in CG100+, are not shown: write them now.

## Drawings

Between a line ```fig HEIGHT and a line ```. A drawing is 362 wide and HEIGHT high, in the calculator's pixels; (0, 0) is its top left corner, y goes down.
With its sliders (20 each) and its caption (19 a line) it should stay under 195, or it doesn't fit on a screen.

    ```fig 60
    circle 40 30 20 fill:blue
    label 120 30 50 30 "Nucleus"
    ```

One thing a line. Words in "quotes" may have spaces and any character. A # starts a remark. Every number may be a calculation without spaces: 80+7*A*cos(W*Z),
with pi, sqrt( ), sin( ) cos( ) tan( ) (radians), exp is e^( ), ln( ), int( ) (whole part), abs( ).

**How it looks**: anywhere behind the first word, as many as needed:
black blue red green purple teal yellow grey white; fill:blue (a light tint), full:blue (the colour itself); thick, thin, dash, dot; bold; mono (letters as wide as each other); l c r (the text begins,
is centred or ends at its place). Only these colours: they are right in every theme.

### Shapes

| Line | Draws |
|---|---|
| line x y x y ... | A line through the points |
| arrow x y x y ... | The same with a head at its end |
| both x y x y | A head at both ends (a length) |
| poly x y x y x y ... | Straight sides, closed |
| curve x y x y x y ... | A smooth line through the points: up to 64, as for line, poly and shape |
| shape x y x y x y ... | Smooth and closed: a cell, an organ |
| circle x y r | |
| ell x y rx ry turn | An ellipse, turned by so many degrees (may be left out) |
| arc x y r from to | Degrees, 0 is to the right, anticlockwise: an angle's mark |
| dot x y r | A full dot (r may be left out) |
| box x y wide high "words" "second line" | A box with words in its middle. Words wider than the box are WRONG: widen it |
| curly x y x y bend | A curly arrow from the first point to the second, bent by so many pixels to its left; minus: to its right |
| spring x y x y turns halfwidth | A spring between two points |

### Words

| Line | Draws |
|---|---|
| text x y "words" | Small letters; y is their middle |
| label x y tox toy "words" | A name with a thin line to what it names. "Cover the Answers" makes it a question mark, OK brings back one after the other. Use it for everything a student has to be able to name |
| math x y "F=ma" | Maths as between $ signs. It is large: text is usually better. y is the top of an ordinary letter: a fraction starts about 12 above it and ends about 36 below, so 48 from one to the next |
| num x y "T = " number figures "s" | A number that is worked out, to so many significant figures |
| cap words | The caption under the drawing. It wraps, and has ** for bold. No quotes |

### Graphs

"view left top right bottom x0 x1 y0 y1" gives a part of the drawing its own numbers: the first four are pixels, the others what the edges stand for. After it
every **place** is in those numbers (sizes stay pixels). "view" alone: pixels again. A drawing can have several.

| Line | Draws |
|---|---|
| axes "t / s" "x / cm" | Both axes where they are 0, or at the edge |
| tick x 2 "2" and tick y 4 "4" | A mark on an axis, and its number |
| plot 4*cos(pi*x) 0 8 | y of x, from 0 to 8 (without them: the whole width). With fill:blue: the area down to the axis |

### Networks

| Line | Draws |
|---|---|
| size 12 | The radius of the nodes that follow |
| node A 30 65 | A node (a name of up to 3 letters) and its place |
| mark A C full:green green | How those nodes look; a name of two nodes, AC, is the edge between them. **Before** the edges |
| edge A B "4" | A line between two nodes, its weight in the middle |
| to A B "4" | The same with an arrow |
| nodes | Draws the nodes, on top of their edges |

### Trace tables and arrays

"grid x y rowheight width width ..." says where, then "row "a" "b" "c"" a line each, "" for an empty cell; fill: colours the row.

### Step by step

"step 2-" begins what is there from step 2 on, "step 2" what is there only then, "step 2-4" what is there from 2 to 4, and "step" alone what is always there.
What stands before the first step line is always there. LEFT and RIGHT go through the steps. Give each a caption: "step 2" and then "cap ...".

### Sliders and movement

| Line | Does |
|---|---|
| slider A 4 1 5 1 "Amplitude A / cm" | A number to change: its letter, where it starts, lowest, highest, how much a key changes it, its name. Up to 4 |
| clock Z 24 | Z is the time in seconds; after 24 it starts again. The drawing moves while it is chosen, and stops by itself after 20 s |
| let W=2*pi/T | A letter for a calculation. It stands before the lines that use it |

Letters are capitals, A to Z; x is only for plot. A drawing can have steps, or sliders, or sliders and a clock.

## The sheets of Formulae

The boards' formula sheets (Database > Formulae: the booklets, Must Know, GCSE: Formulae, Large Data Set) are the same kind of page, drawn by the same code, and are written the same
way: `cgos/sheets/*.md`. After a change run `python3 cgos/tools/mksheets.py`, which packs them into `src/sheets_packed.c`. What is different from a note:

- They are in the core, not in a file of a subject: they open, and HOME's search finds them, with no notes installed. Edexcel's printed tables (`.tsv`) are not searched and go with the
  page that shows them (`src/sheet_tables.h`).
- They have no head and no `find:` lines. Where a sheet's text comes from stands in a comment at its top; `@ ocr`, `@ mei` and `@ all` as in a note.
- A formula has a line of its own (`$$...$$`), what it holds for is the line under it, and the link that opens its screen is the last line of its part: `[Geometric Series](open:geometric)`.
  The words after `open:` are in `mksheets.py` (OPENS), the screens in `src/dblearn.c` (`to[]`), in the same order. A formula, its line and its link stay on one screen.
- The words are the board's. `tests/v210sheetstest.py` compares every line with the text that was checked against the documents (`tests/v210sheets_text.txt`); what is
  meant to be different stands there with its reason.

## The files

`cgos/tools/notes.py build DIR` packs the notes for the calculator, one file a subject, so that nobody carries a subject they don't take: CGNMATHS.CGP, CGNFURTH.CGP,
CGNBIO.CGP, CGNCHEM.CGP, CGNPHYS.CGP, CGNCS.CGP, CGNGCSE.CGP, CGNGBIO.CGP, CGNGCHEM.CGP, CGNGPHYS.CGP, CGNAPP.CGP. A subject without notes gets no file. `--notes FOLDER` takes notes from another folder too, `--sizes` says what
each takes. What draws, lists and searches them is one part, CGNOTES.CGP.

`./build.sh cgos` makes all of these beside CGOS.g3a and lists them in parts.json, each with its subject: whoever takes the subject gets its notes. So a changed note is on
the calculator with the next build, and a new subject needs its folder here, its lines in `tools/notes.py` and its entry in `cgos/parts-info.json`.
`tests/v210notesbuildtest.py` says when one is missing or old.

**To try them** in the simulator, as on a calculator that has the files:

    cgos/tools/notes.py build /tmp/notes
    SIM_APP=os SIM_NOTES=/tmp/notes SIM_FULL=1 SIM_SUBJ=maths=edexcel,physics cgos/sim/build/sim CATALOG MUL SIN 7 > screen.ppm     # (S, H, M by their keys)

A file has the topics' texts in blocks of 24 KB, packed, and an index: the lists, the headings, the links and every word with the sections it stands in. The index of a
subject is read once, in a moment without keys after the search is opened; a block when a topic in it is opened. A topic takes 1.1 to 1.6 KB with its share of the index. The index of
40 topics takes 22 to 28 KB of memory. The exact layout is in `tools/notes.py` and `src/notes.c`.

## How they are found

- **HOME**: the icon Notes, the last one, has the subjects that somebody takes and that have notes; with one alone, its topics at once. It is only there with notes on the calculator.
  System > CG100+ > Notes on HOME takes it away.
- **The subject**: "Notes" is the first row of a subject on HOME. It has the groups in the order of the board's specification, then the topics.
- **HOME's search and the subject's**: by any word of the note. What counts, from most to least: the title, the note's `find:` line, a heading, a section's `find:` line, bold words,
  the rest. It knows other forms of a word (oscillate, oscillations; matrix, matrices; sulphate, sulfate), forgives a slip in a long one, and leaves
  little words and command words (why, explain, show that, fully justify) out unless they are all there is. A single letter counts with the word behind it: p value, z score. `7.3` lists what the specification has under that number.
  So put the words of the question in `find:`, above all those that the note itself doesn't use.
- **Where it opens**: at the section whose heading or `find:` line has the words, also when the note's own `find:` line has them too. What the title or that line has and
  no section does opens the top. The place a note opens at doesn't change its rank in the list.
- **HOME's order**: tools and types of question that have all the words come first, then the topics. A tool that has only one of the words stands under a topic that has them all
  (OSBORNS RULE: the note, then Trapezium Rule). When no topic has them all, tools with half of them come before the topics.
- **From a form**: TOOLS > Topic Notes, in every form that a note links to. A link to a form is all it takes.
- A link to a note that isn't written yet is left out when the files are made. So are `practise:` and `show:` links, and the numbers after a form's name are not filled in, until the
  calculator has what they need. Write them now all the same.

## Keys

UP and DOWN go through the page and choose a drawing or a link on the way; LEFT and RIGHT work the chosen drawing, else they turn the page. OK opens a link, starts and
stops movement, goes to the next slider, and with the answers covered brings back the next one. TOOLS has Contents, Cover the Answers, Find, Text Size and Bold Maths. BACK leaves.

## What it was chosen over

- **A viewer of its own, or a second kind of Markdown**: My files already had one that lays out text and maths, finds words and has three sizes of letters. It got what was missing.
- **The page that works out sums (docs/documents.md)**: a sum in a page is a form's job here, and that part would have to be opened for every note.
- **Pictures**: a drawing as pixels takes 3 to 10 KB, has one theme's colours, and can't be covered, stepped or moved. As text it takes 0.3 to 1 KB.
- **A function in C for each drawing**: faster, but a mistake in one stops the calculator, and only a build could show it.
