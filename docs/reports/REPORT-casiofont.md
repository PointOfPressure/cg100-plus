# casiofont: CASIO's letters everywhere

**What was asked:** always CASIO's font, in the whole interface, Notes too.

**Was:** what is read (notes, tables, results in lines, Help, words in the notes' drawings) was in Inter, "Smooth Text", from a file of its own. The User Name on the
power-off picture was in Inter too. The PT and US badges on HOME were letters of our own.

**Now:** all of it is drawn from the fonts in the calculator's OS. None of them is in this repository.

| Size | Font | A line |
|---|---|---|
| Small | the narrow one | 18 rows |
| Normal | the menus' | 20 rows |
| Large | Calculate's, set close | 26 rows |

- [+], [-] and TOOLS > Text Size work as before. Display Settings has Text Size where Smooth Text was. The old setting's place in the settings file stays, unused.
- A sign that the narrow or the large font lacks is the menu font's, on the same base line. Vietnamese works in all three.
- Bold is a letter drawn twice, a pixel apart. The narrow letters also get a pixel more between them, or they close up.
- The power-off name is CASIO's large font, four times as large with its corners rounded, then made smaller to fit.
- `CGFONT.CGP` (127 KB) is gone, and the core is about 10 KB smaller.

**Found on the way**
- A note of the sciences was cut in the middle of a two-byte letter when it was wrapped: it could split a Vietnamese syllable.
- The bar over NOT B in a truth table touched the letter in Small and Large.

**Checked** in the simulator only: `v200fonttest` (two colours a page in every theme, the same words in every size, Vietnamese), and the suites the change touches.
Not run on a calculator.
