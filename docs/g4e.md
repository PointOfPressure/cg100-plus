# .g4e: eActivity pages for CG100+ (version 1)

A `.g4e` file is one eActivity page: text, calculations, pictures, stop lines, strips and memos. It is a new
format made for CG100+. It is not Casio's `.g3e` (fx-CG50) and neither opens the other.

Pages live in the `EACT` folder of the calculator's storage, with names of 1 to 8 letters and digits
(`EACT\QUADRATI.G4E`). The title inside the page is what the list shows. Numbers are big-endian. Text is UTF-8.
`tools/g4e.py` reads and writes these files on a computer; `src/g4e.c` does on the calculator.

## The header (32 bytes)

| at | size | what |
|---|---|---|
| 0 | 4 | `G4EA` |
| 4 | 1 | version of the writer: 1 |
| 5 | 1 | the oldest version that can read it: 1 |
| 6 | 2 | size of this header: 32 (more in a later version; the chunks start after it) |
| 8 | 4 | bytes of chunks |
| 12 | 4 | CRC-32 (as in zip and png) of the chunks |
| 16 | 4 | goes up by one with every save |
| 20 | 2 | the line the cursor was on, from 0 |
| 22 | 2 | number of lines |
| 24 | 8 | 0 |

## The chunks

Each: type (1), flags (1, 0), 0 (2), length of the data (4), the data, zeros up to a multiple of 4.
The title comes first, then the page's lines from top to bottom.

| type | what | data |
|---|---|---|
| 1 | title | text, at most 32 characters |
| 2 | text | style (0 normal, 1 heading, 2 bullet), colour (0 automatic, 1 black, 2 blue, 3 red, 4 magenta, 5 green, 6 cyan, 7 yellow), then runs |
| 3 | calculation | three parts, each a length (2) and that many bytes: the calculation, its answer (none: 0 bytes), the note or error under it (text) |
| 4 | stop | nothing. EXE works out calculations from the cursor down to the next stop |
| 5 | picture | size on the page in 16ths (1), then one picture: width (2), height (2), length of the rows (4), each row's offset (4 each), the rows |
| 6 | strip | app (1), length of the title (1), title, CRC-32 of the rest (4), the app's work |
| 7 | memo | text, at most 120 characters: belongs to the line before it |

A reader keeps a chunk of any other type as it is and writes it back, so an older CG100+ does not lose what a
newer one added.

**Runs** (text): kind (1), length (2), bytes. Kind 0 is UTF-8 text, kind 1 an expression drawn inside the line.
A Casio character that Unicode lacks is U+100000 plus its Casio code.

**Expressions**: number of items (2, the top bit: drawn small), then each item: kind in the low 4 bits and the
parts present in the high 4 (1), code (2), then its parts, each an expression.

| kind | | parts |
|---|---|---|
| 0 | a character: code is Casio's (`F000`-`F009`: sin( cos( tan( sin⁻¹( cos⁻¹( tan⁻¹( log( ln( Ans List) | |
| 1, 4 | fraction; mixed number | 2; 3 |
| 2, 5 | square root; n-th root | 1; 2 |
| 3, 7 | power of what is before it; power with its own base | 1; 2 |
| 6, 8 | log with a base; absolute value | 2; 1 |
| 9, 10, 11 | integral; derivative; sum | 3; 2; 4 |
| 12, 13 | matrix (code: rows, columns), its cells | 1; 1 |

An item whose first byte is `0F` is a CATALOG word by its name: 1 value or 0 function (1), length (1), name.

**Picture rows**: a byte n under 128, then n + 1 pixels; or 128 + n, then one pixel to repeat n + 1 times.
A pixel is RGB565. The same as a page of a `.CUI` picture (docs/cudb.md).

**Strips**: app 0 Calculate, 1 Graph&Table, 2 Equation, 3 Statistics, 4 Distribution, 5 Recursion, 6 Num Ineq,
7 Notes. The work of Notes is a whole `.g4e` file. The others' is the records of `CG100P.VAR` (src/vars.c) that the
app uses: type (1), index (1), length (4, little-endian), data.

## Limits

500 lines, 600 characters in a line, 1 MiB in a file.

## Saving

A page is saved on a pause of the keys, on leaving it and at power-off. The new page is written to `NAME.G4T`, read
back and compared, then `NAME.G4E` is deleted and `NAME.G4T` takes its name. So:

- the power goes at any moment: the page is the one before the save or the one after it, never half of each;
- storage is full: the page before stays, eActivity says so, and leaving asks first;
- a leftover `.G4T` is put right when eActivity opens.

A page whose CRC is wrong is not trusted: eActivity offers to open what can be read as a new page, and leaves the
damaged file as it is.
