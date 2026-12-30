# Geometry's toolbox (with the + on)

Pictures: `docs/shots/GEOM-BOX/`, from the simulator, Light and Femboy Dark.

- **An empty drawing** asks what to draw: five numbered cards.
- **While drawing** the status bar says the next step and a bubble shows the length, the radius or the slope so far.
- **What is selected** is blue and thick, with a card for its name and first measurement, the exact value too.
- **VARIABLE** shows all its measurements side by side: a number typed changes one, EXE locks it.
- **TOOLS** has every tool as a numbered picture on five pages: Draw, Build, Move, View, File. Past 9: 0, then ALPHA and A to E.
- The bar at the bottom says what the keys do now. The squared paper is TOOLS > View > Grid.
- With the + off Geometry is as it was: pixels, words and keys.

Code: `cgos/src/geom_box.inc` (part of `geom.c`), and `cgos/src/cards.c`, cards any app can draw.
Tests: `v200geomboxtest.py`; `v101geomtest.py` and `v110geomtest.py` now ask for Casio's own screens. Not run on a real calculator.

- **Typing a number** (sides, a turn, a size, View Window, Slide by) is a strip under the drawing; it grows for a
  fraction or a root, so nothing is cut off.
