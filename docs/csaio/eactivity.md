# eActivity

eActivity keeps text, calculations, pictures and the work of other apps together on one page. It is a separate
add-in, `EACT.g3a`. HOME has a cell for it.

![A page with a heading, text, a calculation and a strip](../shots/csaio/eact-text.png)

## Open it and make a page

1. Copy `EACT.g3a` to the calculator's storage, next to `CGOS.g3a`.
2. On HOME, choose eActivity and press OK. If the file is missing, CG100+ says so and offers My Files.
3. Choose New eActivity, press EXE, type a title and press EXE.

![The list of pages](../shots/csaio/eact-list.png)

In the list, a letter key searches the titles. TOOLS has New, Search, Rename, Duplicate and Delete.

## Keys on a page

| key | what it does |
|---|---|
| NEXT TAB, PREV TAB | makes the line a calculation, or text |
| EXE on text | starts a new line, or splits the line at the cursor |
| EXE on a calculation | works it out, and every calculation after it down to the next Stop line |
| EXE on a strip or a picture | opens it |
| ALPHA on text | changes from letters to numbers and maths, and back |
| VARIABLE on text | changes between Abc, ABC and abc |
| CATALOG on text | opens the list of characters |
| FORMAT | on text: heading, bullet and colour. On an answer: exact or decimal |
| SHIFT UP, SHIFT DOWN | goes to the first or the last line |
| SHIFT BACK, SHIFT OK | undo and redo in the line |
| LEFT, RIGHT on a picture | changes its size |
| DEL on a strip or a picture | deletes it, after a question |
| TOOLS | Insert, Line (copy, cut, paste, move), Memo, Page Title, and what fits the line |
| BACK, HOME | saves and goes to the list, or to HOME |

![TOOLS > Insert](../shots/csaio/eact-insert.png)

## Strips

A strip is an app that keeps its own work inside the page. To add one, press TOOLS > Insert > Strip and pick
Calculate, Graph&Table, Equation, Statistics, Distribution, Recursion, Num Ineq or Notes.

Press EXE to open the strip and HOME to come back to the page. The strip has its own lists, functions and equations.
What you had in the app itself is not changed.

![A strip on the page](../shots/csaio/eact-page.png)

## Pictures

Put PNG, JPEG, BMP or `.CUI` files in the `My files` folder from a computer. Then press TOOLS > Insert > Picture. A big
picture is made to fit the screen. A file that can't be read gives "Can't use this picture" and adds nothing.

![A picture on the page](../shots/csaio/eact-picture.png)

## Files

A page is one `.g4e` file in the `EACT` folder. [cgos/tools/g4e.py](../../cgos/tools/g4e.py) shows a page as text, and
makes a page from a text file, on a computer. The format is in [g4e.md](../g4e.md).

A page is saved when you stop typing, when you leave it and at power-off. The new file is written and checked before the
old one goes. If the storage is full, the old page stays and eActivity says so.

## How it was tested

Everything here was tested in the PC simulator, with `cgos/tests/eacttest.py`: typing, answers, strips, pictures, undo,
full storage, damaged files, and every theme with and without Full Screen. One test stops the power at each step of a save
and checks that the page is the old one or the new one.

`EACT.g3a` also builds for the calculator (1,885,504 bytes). **This version has not run on a real calculator.** How fast it
is, and how saving behaves on real storage, are not known.

## Limits

- With System > Language set to another language, the words eActivity shares with CASIO's apps are translated. Its own
  words, such as New eActivity, stay in English. What you type is never translated.
- 500 lines on a page, 600 characters in a line, 1 MiB in a file.
- Casio's `.g3e` pages from other models don't open, and `.g4e` pages don't open on those models.
- A Notes strip can't hold another Notes strip.
- Undo works inside a line. It does not bring back a deleted line, strip or picture.
