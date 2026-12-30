# Financial as cards (with the + on)

Pictures: `docs/shots/FIN-CARDS/`, from the simulator, Light and Femboy Dark.

- **The list** is nine numbered cards with plain names; the number opens it. A line under them says what the lit one is for.
- **The form** has the names a person would say ("Start amount") with Casio's letter beside them, "you pay" or "you get"
  in place of a minus sign (LEFT and RIGHT change it), and "? Find this" on the one that is wanted. EXE goes on, VARIABLE
  finds the lit row. In compound interest the end amount is wanted at first.
- **A number** is typed in its row, in the size of the values; a long one takes the whole row. UP: you pay or you get.
  A date is one page: month, day and year side by side. The form has five rows, not seven, and larger values.
- **The answer** is a card: the value rounded to pence, all its digits under it, what it means, and Working, Graph, Change.
- **The bars** show what was paid in and the interest on it, year by year. The next tab is Casio's own graph.
- With the + off Financial is as it was: pixels, words and keys.

Code: `cgos/src/fin_cards.inc` (part of `fin.c`), and `cgos/src/cards.c`, cards any app can draw.
Tests: `v1fintest.py`, part 4b, and its themes. Not run on a real calculator.
