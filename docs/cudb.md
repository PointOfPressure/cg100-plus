# CUDB: your own files in CG100+'s Database app

Version 1 (17 Dec 2026; the "My files" folder 20 Dec 2026, CG100+ 1.0.3). CG100+ shows people's own files in
**Database > My files**. There are two ways in:

- **The "My files" folder, no installer needed** (below): the calculator as a USB stick. Plug it into a computer,
  choose USB Flash, drag files into the folder, eject. Notes, tables and pictures open as they are.
- **The CUDB folder**, which the Casio Unlocked installer (or any other program) writes: everything converted on
  the PC first (PDFs, and pictures the calculator cannot read itself), with titles chosen there.

Notes (`.txt`, `.md`) can be written on the calculator too: docs/documents.md. A `.md` with lines that start with `= ` is a document and is worked
out there. Everything else the calculator only reads, apart from Delete.

## The "My files" folder (no installer)

`\fls0\My files\` (the name with its space, as a computer shows it). Opening My files makes the folder if it
is not there yet, so it is there to find the first time the calculator is plugged in.

**Putting files there.** In My files, TOOLS > Add files (or OK on the empty list) says "Plug the USB cable into
this calculator and a computer". When the cable goes in, CG100+ starts the OS's own USB Flash (EXE starts it if the cable was
in already), and the calculator is a USB drive on the computer. Drag files into "My files", eject the
calculator on the computer (or unplug it after ending the connection there), and My files comes straight back
with the new files listed. On an OS that CG100+ does not know (only 02.20 is), Add files gives the steps from
HOME instead: plug in at HOME, choose USB Flash, drag the files in, eject, open My files again.

**What is listed.** Every file in the folder, no index needed; folders inside it, and hidden files (names
starting with a dot, such as `.DS_Store` and the `._` files a Mac makes, `Thumbs.db`, `desktop.ini`), are
left out. The title is the file's name without its extension ("Photo of board.jpg" is "Photo of board"),
at most 40 characters. The list is in order of title, A to Z with numbers in number order ("data 9" before
"data 10") and capitals ignored, after anything an index names (below). At most 250 files of a folder are read; when there are more, a line under the last one says so
and 400 entries listed in all.

| extension | listed as | opens as |
|---|---|---|
| `.txt` | note | a note (below) |
| `.md` | formula sheet | a sheet: Markdown with maths (below) |
| `.csv` | table | a table (below) |
| `.png`, `.jpg`, `.jpeg`, `.bmp` | picture | the picture, read on the calculator (below) |
| `.cui` | picture, or pdf when it has more pages | as in CUDB |
| `.pdf` | pdf | "PDFs need converting: add them with Casio Unlocked on a PC." |
| `.heic`, `.heif`, `.webp`, `.gif`, `.tif`, `.tiff` | picture | "Can't open this picture: convert it with Casio Unlocked", and the kind |
| anything else | file | "Can't open this kind of file. These open: .txt .md .csv .png .jpg .bmp" |

**Names.** Long names and spaces work (the OS's file calls take them). A name of more than 40 characters is
listed cut short and opening it says to rename it on a computer; so does a name with letters outside Latin-1
(é and the like are fine; Chinese, Greek and so on are not), which is listed as "??" at the end.

**An index is still read.** An `INDEX.TXT` in the folder (the format below, `FILE` names from the same
folder) gives those files its titles and order; the index itself is not listed, and other files are listed after
its entries as above.

**Pictures read on the calculator.** Each picture is read from storage in 64 KB pieces and scaled down while it
is read, to fit 768 x 432 (twice the screen: + zooms in), so a 12-megapixel phone photo needs about 1 MB of
memory and no more. The status bar's busy icon turns while it reads; AC stops it. The last picture stays in
memory while My files is open, so BACK and OK again is at once.

| | read | not read (the message says which) |
|---|---|---|
| PNG | every colour type and bit depth (1-16), palettes, transparency (drawn over white) | interlaced |
| JPEG | baseline and extended (8-bit Huffman), grey or colour, any subsampling, restart markers, the EXIF orientation (a phone's portrait photo stands up) | progressive, CMYK, 12-bit, lossless, arithmetic coding |
| BMP | 1, 4, 8, 16, 24 and 32 bits, plain or bitfields, top-down or bottom-up | compressed (RLE), rows over 32 KB |

A picture at most 65535 pixels a side and 120 megapixels in all. A damaged file says "File damaged" and what is
wrong; one that stops early shows the part that was there. Timings (cgemu, at the 45 M instructions a second the
emulator takes for the calculator): a 3.2 MB 12-megapixel phone JPEG 7-8 s, a phone screenshot (1170 x 2532
PNG) about 3 s, a 12-megapixel PNG about 14 s (every row of a PNG must be unpacked); a real calculator may be
quicker (DEVICE-TODO).

## Looking for words (V200NOTEFIND)

A letter key in My files opens the search: letters, digits, [.] for a space. Files with all the words in their title come
first, then the notes, formula sheets and tables that have them in their text, each with the line they stand in. Capitals,
accents and apostrophes don't matter, `-` and `_` count as spaces, Greek letters go by their names (theta). PDFs and pictures
are found by their title only. OK opens a file at the place; OK again goes to the next one; TOOLS > Find looks for another
word in the open file. Nothing is kept on the storage: the files are read when the search runs (AC stops it), through one
fixed buffer, so an edited or deleted file is never found by what it used to say.

## The CUDB folder (the installer)

The reference writer is `tools/cudb.py` in this repository (Python 3, Pillow; PDFs need `pdftoppm`).
Its output is what CG100+'s tests read.

### Where the files go

Everything is in one folder of the calculator's storage, `\fls0\CUDB\`:

    \fls0\CUDB\INDEX.TXT      the index: what is there, in the order it is listed
    \fls0\CUDB\TRIG.MD        a file named by the index
    \fls0\CUDB\CIRCLE.CUI     ...

A file in the folder that the index does not name is not shown. A name in the index whose file is missing is
shown, and opening it says "File missing".

## The index: INDEX.TXT

Plain text (UTF-8, lines end with LF or CR LF). The first line is exactly

    CUDB 1

(the version). A higher version than the calculator knows shows "These files need a newer CG100+." and nothing else. Every
other line is either empty, a comment starting with `#`, or an entry of three fields separated by a TAB:

    TYPE<TAB>FILE<TAB>TITLE

| field | what | limits |
|---|---|---|
| TYPE | `note`, `sheet`, `table`, `image` or `pdf` | another word: listed, opening it says "Needs a newer CG100+" |
| FILE | the file's name in `\fls0\CUDB\` | 1-8 characters A-Z 0-9 _ then a dot and the extension of its type (below); upper case |
| TITLE | what the list shows and the search looks in | 1-40 characters; UTF-8 (see "Text" below) |

At most 200 entries are read; lines after that are ignored. The whole index is at most 32 KB. A line that does not
have three fields, or whose FILE breaks the rule above, is skipped (the others still show). The order of the lines is
the order of the list. Deleting an entry on the calculator rewrites INDEX.TXT without its line (comments and other
lines are kept as they were) and deletes its file.

| TYPE | extension | what it is | the viewer |
|---|---|---|---|
| `note` | `.TXT` or `.MD` | text, with a little Markdown | scrolls up and down |
| `sheet` | `.MD` | a formula sheet: Markdown with maths | as a note, maths drawn as Calculate draws it |
| `table` | `.CSV` | a table, first row the headings | headings stay at the top; scrolls both ways; a column can go to a List |
| `image` | `.CUI` | a picture, one page | fits the screen; + and - zoom, the arrows move |
| `pdf` | `.CUI` | a document, one picture per page | fits the width; scrolls; the next page follows the last line |

## Text (notes, sheets, tables, titles)

UTF-8. Every character is drawn as itself, in Casio's style, if there is a picture of it: what Casio's menu font has (Latin
letters with accents, Greek, Cyrillic, super- and subscript figures, arrows, the signs of maths and sets, figures in a circle) and
what CG100+ draws (`⇌`, fractions such as `½`, super- and subscript letters, ℝ ℤ ℕ ℚ ℂ, ħ ℓ ⟨⟩ ⌊⌋ ⌈⌉ ∛ ✓ ✗ ‰ ♀ ♂ — …, and the letters of
Turkish, Romanian, Ukrainian and more that Casio lacks). The list is `python3 tools/mkchars.py --list`; the same characters show in
Memory's text editor and in Python.

- A letter with its accent as a character of its own after it (as a Mac writes) is the letter with the accent.
- A letter with two accents, of which only one can be drawn (Vietnamese, old Greek), has that one.
- Some are drawn as what looks the same: a no-break space as a space, `–` and `−` as `-`, a bold or italic letter of Word's
  equations as the letter, the lines of a drawn table as `-` `|` `+`.
- Anything else (emoji, Chinese, Arabic ...) is an empty box, one for each character seen: a family of emoji is one.
- Bytes that are not UTF-8 are read as Windows-1252 (old Notepad, Excel's CSV).

A TAB is four spaces. A UTF-8 byte-order mark at the start is skipped. A search finds letters without their accents and small
figures as figures: "eleve" finds "élève", "O2" finds "O₂".

## note: text with a little Markdown

At most 64 KB (a bigger file shows its first 64 KB, then a line "(cut: over 64 KB)"). Per line:

| line starts with | drawn as |
|---|---|
| `# ` | a heading: bold, blue |
| `## `, `### ` | a smaller heading: bold |
| `- `, `* `, `+ ` | a list item: a bullet, the text indented |
| `1. ` (any number) | a numbered item, number kept |
| `> ` | a quote: indented, grey bar on the left |
| `---` (only that) | a line across |
| (empty) | a gap |
| anything else | text |

Inside a line, `**bold**` is bold. Long lines wrap at spaces (a word wider than the screen, a web
address say, goes on on the next line). Nothing else is Markdown (no links, tables or images): it is drawn as typed.

### The letters (V200FONT)

Notes, formula sheets and tables are in CG100+'s smooth letters, in three sizes: [+] and [-] change them at once, or TOOLS > Text Size,
and the status bar shows which one it is until the next key. The line at the top stays there. The size is kept, and is the same for
everything that is read: Computer Science's and Discrete's results, the sciences' notes and tables, Statistics' Help, CG100+ Help. A character
the smooth letters don't have is drawn as Casio's. Maths in notes and sheets is in TeX's letters (V210TEX: Computer Modern, `tex.h`), heavier with TOOLS > Bold Maths or
System > Display Settings > Bold Maths. System > Display Settings > Fonts > Notes and Working on Casio (or `CGFONT.CGP`
not installed): all of it in Casio's menu font, one size. In pictures and PDFs + and - zoom.

## sheet: a formula sheet

A note (same rules, same limit) where maths is written between dollar signs:

    ## Circles
    Area: $A=pi*r^2$
    $$C=2*pi*r$$

`$...$` inside a line is drawn in 2D, in the line. A line that is only `$$...$$` is drawn on its own,
centred. `\$` is a dollar sign. Maths that is longer than 200 characters, or that the calculator cannot read,
is drawn as the text typed.

The maths is CG100+'s line form (what Calculate's `m2_to_ascii` writes):

| type | drawn as |
|---|---|
| `a/b`, `(a+1)/(b-2)` | a fraction; brackets round a whole top or bottom are dropped |
| `x^2`, `e^(2x)` | a power; brackets round a whole exponent are dropped |
| `sqrt(x)`, `√(x)`, `√2`, `root(3,x)` | √x, √x, √2, ³√x |
| `abs(x)` | \|x\| |
| `sin(x)` `cos` `tan` `asin` `acos` `atan` `ln` `log` | as Calculate |
| `log(2,x)` | log₂x |
| `int(f,a,b)` | ∫ from a to b of f dx; `int(f,u,a,b)` of f du; `int(f,u)` without ends |
| `sum(f,k,a,b)` | Σ for k = a to b of f |
| `∫_0^2 x*dx`, `∑_(r=1)^n r` | the large sign with its ends |
| `[x^2]_0^2`, `col(1,2)`, `cases([[1,x<0],[2,x>0]])` | square brackets with ends; a column vector; one brace |
| `*` | × between two numbers (`2*3`), else nothing (`2*pi*r` is 2πr) |  `<=` `>=` `<>` | ≤ ≥ ≠ |
| `pi` `theta` | π θ |

Letters, digits, `+ - = , . ( ) ! < >` are themselves, and so are Casio's other letters and signs (`λ`, `é`, `×`, `≤`, `²`, `→`);
`½` is a fraction. Maths with a character that only CG100+ draws, such as `ħ`, is drawn as the text typed.

## table: CSV

At most 256 KB, 26 columns and 999 rows after the headings (more: the first ones are shown and the title says
"(cut)"). The first row is the headings. Fields are separated by commas; if the first line has no comma but has
a semicolon, by semicolons. A field can be in double quotes (then it may hold commas, and `""` is one quote; a
quoted field cannot run over a line end in version 1). A row with fewer fields than the headings has empty cells;
extra fields are ignored. A cell shows at most 14 characters, and the columns are as wide as the letters in use need.

TOOLS > Send to List copies the column the cursor is in to a List of Statistics (List 1-26, current file):
cells that are numbers (`12`, `-3.5`, `1.2e-3`) go in, in order; an empty cell or one with text stops it
with "Not a number in row R" and nothing is changed.

## image and pdf: .CUI pictures

Every number is big-endian.

    offset  size  what
    0       4     "CUIM"
    4       1     version: 1
    5       1     0
    6       2     N: the number of pages, 1-999 (an image has 1)
    8       4N    the offset of each page from the start of the file

    a page, at its offset:
    0       2     width, 1-2048
    2       2     height, 1-4096
    4       4     L: the bytes of row data
    8       4H    the offset of each row in the row data (H = height), from the start of the row data
    8+4H    L     the row data

Each row is packets of pixels, colours as RGB565 (two bytes):

- a byte `h` below 128 is followed by `h + 1` pixels (1-128 different colours);
- a byte `h` of 128 or more is followed by one pixel that is repeated `h - 127` times (1-128).

A row ends when it has `width` pixels. A row that is short is filled with white; extra bytes are ignored. L is at
most 1 MB (the calculator reads one page into memory). The whole file is at most 16 MB. A file that breaks any
of this shows "File damaged" (with what is wrong, e.g. "page 3: row 120 outside the data").

What the PC should make (tools/cudb.py does this):
- **image**: the picture scaled to fit 384 x 216 (the screen) at 1x, or up to 3x that (1152 x 648) when it has fine
  detail; the calculator fits it to the screen and + zooms to 1:1 and further.
- **pdf**: each page rendered 384 pixels wide (A4: 384 x 543) or 768 wide for small print; the calculator fits the
  width. A page that does not fit 1 MB is rendered smaller.

## Limits, in one place

| | limit |
|---|---|
| entries in the index | 200 |
| INDEX.TXT | 32 KB |
| title | 40 characters |
| file name | 8 + 3 characters, A-Z 0-9 _ |
| note / sheet | 64 KB shown |
| one maths part of a sheet | 200 characters |
| table | 256 KB, 26 columns, 999 rows, 14 characters shown per cell |
| picture | 2048 x 4096 per page, 999 pages, 1 MB of row data per page, 16 MB a file |

## Versions

- 1 (17 Dec 2026, CG100+ 1.0.0): the first.
- The "My files" folder (20 Dec 2026, CG100+ 1.0.3): files listed and read as they are, no index needed;
  `\CUDB\` is still read, before it.

A later version may add types or fields; CG100+ 1.0.0 lists entries of types it does not know and says "Needs a
newer CG100+" when they are opened, so an index can mix them.
