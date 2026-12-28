# v210glide: a long row shows all of itself

Asked for: "some titles get so long they turn into ··· when you get to one of those, it should show full the line and just scroll, fast-ish so u
see the full line".

![one row, on its way](../shots/v210glide/strip.png)

| A subject's topics | HOME's search, with the line of text under the name | A page's title |
|---|---|---|
| ![](../shots/v210glide/topics.gif) | ![](../shots/v210glide/search.gif) | ![](../shots/v210glide/title.gif) |

(The topics are made up for the test. The GIFs run at the calculator's speed with every third step.)

## What it does

- A lit row whose text is cut: after 0.4 s it slides left, 2 pixels every 16 ms (125 a second), until its end is at the right edge. It stays a
  second, is back at the start at once, and goes again. After three times it rests as it was drawn, and nothing runs any more.
- A page's title that is cut slides once, when the page opens. The same title drawn again (a page further, another key) doesn't.
- A line of text found by the search starts from the words that were found, as it always stood; the second time it goes from its beginning.
  The name above it goes first, then the line, in turns: only one is on its way at a time, a title before both.
- Any key puts the row back and is acted on at once. While an arrow is held nothing slides.
- With Selector Animation off, or Battery Saver: the end after a second, back after another. A line longer than two rows of text has a stop in
  between, 40 pixels of the last one still in view, so none of it is left out.
- With the + off (Casio's own) nothing slides, and the screens are Casio's to the pixel as before.

125 pixels a second is about 17 letters a second. The longest line there is (800 pixels) takes 4 s, a topic of 60 letters 2 s. Faster was
harder to read, 1 pixel a step made the long ones a wait of 8 s.

## How

`src/slide.c`. As the typing cursor's glide, it exists only on the way to the panel: the screen in memory keeps the row as it was drawn, cut.
So nothing that draws knows of it, a screenshot is as it was, and every suite that compares screens still does. The line is drawn once, when
it begins to go, into a picture as long as the line; a step sends the row's own strip out of it and nothing else. The steps are time-outs of
the wait for a key, between which the clock, the saves, the dimming and the switching off go on by their own timers.

`row_fit()` (slide.h) draws a text in a given width: whole if it fits, else cut with the OS's dots, and says "this one can slide" when it is
the lit row, its second line or a title. `text_cut()` is the same cut for a text that stands inside another one ("Delete [name···]?").

### Ways that were looked at

1. Draw the row again at each step, as a new frame. Simple, but each list would need a timer of its own, and a frame is 15 to 35 ms: no even steps.
2. A wrapped second line for the lit row. Shows all at once, but the list jumps as you go down it, and popups have no room.
3. The strip on the way to the panel (this one). One place knows of it, a step is a few milliseconds, and a key never waits for a redraw.

## Where text was cut

Now `row_fit` or `text_cut` (the old cutting code is gone):

| Place | File |
|---|---|
| Catalog's lists, History, the hint box over the keys | catalog.c |
| Search: names, "Name···  Subject", the line of text under a name | catalog.c, notefind.c |
| Pop-up lists: names and values, folders and files; their titles, "Settings > ..." too | popup.c |
| The small lists: a subject's topics, Contents | popup.c |
| TOOLS' heading with the line you typed | calc.c, popup.c |
| VARIABLE's functions, lists, matrices (the lit one's text now goes on for 420 characters, it was 96) | varmenu.c |
| Statistics: the function to draw or save | stat.c |
| The CAS app's letters (their values) | cw_menu.c |
| My files: names, the line found, the title in the bar, the word looked for, Delete | cudb.c, database.c |
| Memory's files: names, the folder's path, a file's own page, the questions | explorer.c |
| The text editor's title | textedit.c |
| The blue title of a page or a form | equation.c |
| Python's Catalog: one word of Casio's (with the + off cut as Casio cuts it) | python.c |
| Add-ins' names on HOME (they had no dots at all) | home.c |

Some of these had no dots before: a title in the bar or an add-in's name just stopped. The page's number after a title in the bar stays now when
the title is too long for both.

Left as they are, and why:

- What you are typing (the search's own line, file names): the end you type at is in view.
- Catalog's own title "··· > A > B": Casio's, cut in front.
- Cells: Spreadsheet, Statistics, matrices, tables in My files and documents. Casio's cells, and the whole value is in the line below or opens with OK.
- Formulas in the Graph list and under a graph: they are drawn as maths, Casio's own way.
- Geometry's measurement box and Show Me's bar: small boxes beside a drawing that moves; Show Me's words are already shortened at a sentence.
- Forms: their rows are two small lines or smaller letters where they are long, nothing is cut.
- HOME's Recent: all of its names fit.

One more thing this showed: the notes' search files kept the first 90 letters of a topic's text and stopped in the middle of a word
("twice the len"). `notes.py` ends it at a word, with dots.

![other places](../shots/v210glide/places.png)

## How it was checked

- `v210glidetest` (new, simulator), 130 checks: when each step comes and where the row is then; every picture on the way is the one
  before it moved by two pixels and nothing outside the strip changes, in all themes, with Full Screen and without, for a list and the search;
  a name that fits to the pixel doesn't move, one pixel more does; a key before, during and after; SHIFT; DOWN held gives the same frames at the same
  moments as in a list of short names; titles; animations off; the + off; six languages; My files, Memory, VARIABLE.
- `v210glideemutest` (new, the calculator build in the emulator), 18 checks: a step every 16 ms in Light and in a theme, nothing starts while
  DOWN is held, it starts when DOWN is let go, and after three times the processor sleeps as much as beside a short name (4 ms in 4 s).
- DOWN held in a list of eight long names, against the build before this: each frame comes 1 to 10 ms earlier, for a name used to be
  measured many times over.
- Tests that changed with it: opt1test (two headings stand 3 and 4 pixels further left), critpythonfixtest (`···` where `...` was), py129test (one
  word of Casio's has a letter more with the + on), bat2test (looks a little further down theme.c).
- The core: 2,804 bytes more than without it; with today's main 2,087,444 bytes, 9,708 under its limit.

Not on a real calculator: only the simulator and the emulator. What to look at there is in the maintainer's list (sharpness of moving text on the
panel, tearing).

## Inbox

27 Dec 16:05 (the small lists have circled numbers and rows of 24; merge main first): it was in main when this began. The words slide from
where they begin there.

## For Criftal

Notes: a topic's name may be as long as it needs to be; the list and the page's title show all of it. Short is still better to scan.

## Branches in other repos

None.
