# MENUNUMBERS: numbers on the full-screen menus

With the + on, the screens that are a menu have the numbers Casio's pop-up lists have, and the number opens the row at once:
Equation, Select Distribution, Inequality's Degree and Type, Physical Constants, Formulae and the sciences' lists.

![The menus in Light and Femboy Dark](../shots/menunumbers/menus.png)

- 1 to 9, 0 for the tenth, then A to E with ALPHA, counted from the top of the whole list; no number after the 15th.
- Settings > Show Option Numbers off hides them; the keys still work, as in the pop-up lists.
- With the + off nothing changes: no number, and the keys do nothing.
- Not numbered: where a digit types a value (the constants themselves, setup pages), Equation's list of 2 to 6 unknowns,
  files (Memory, My files) and System.

`menu_number()` and `menu_num_key()` (popup.c, os.h) draw one and read the key, with `cards.c`'s number.

Checked in the simulator only: `tests/menunumtest.py`, 198 of 198. Not run on a calculator.
