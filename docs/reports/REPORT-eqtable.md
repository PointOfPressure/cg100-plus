# Equations in x and y: the Table, Trace, long ones; thicker graph lines (29 December 2026)

Graph&Table already draws any relation in x and y (REPORT-v110implicit.md). About 40 equations were tried in the simulator; this is what did not work, and now does.
There is still one engine: `ev_box` and `eq_walk`. **Nothing here has run on a calculator.**

## What changed

- **Table.** An Equation row was refused ("An equation has no table"), or left out without a word beside a y= row. Now it has a column for each y at one x, top first, headed
  Eq1. `gt_eq_ys` (gt_graph.c): a line or a quadratic in y by its roots; anything else outwards from 0, halving the stretches of y where `ev_box` says the sides may meet.
  - At most four columns. Where there are more y's (sin y = x), the four nearest 0.
  - An empty cell: fewer y's here than columns. ERROR: none at this x.
  - Graph Points, Store List, CSV (Eq1Y1, Eq1Y2) and Graph-Link (the top y) take them. An inequality gives its edge, as a y< row does.
  - x^2=4 and 1<y<3 have no y to give: "It has no y for a table". X= rows are refused as in CASIO's OS.
  - A long table's columns are counted from 16 of its x's; the y's last worked out are kept (about 2 KB of heap, given back with the graph's picture).
- **Trace.** It looked for a start in the plot's middle column only: nothing on x^2-y^2=1 or a circle to the side, and off the screen on xy=1. Else it now starts at the place
  nearest the middle. Typing an x went nowhere when that point was over 8 dots from the pointer; now it goes to the nearest y there, or says "No points found".
- **Long equations.** Up to about 500 characters (it was 200, then Syntax ERROR), and lines of up to 255 characters and 96 steps go through the boxes (128 and 48).
  What is still worked out point by point goes in boxes of 3 dots where the curve is: two branches under 6 dots apart were joined by a false end.
- **Graph lines** (Smooth): Normal 2.75 dots wide (1.75), as wide as CASIO's own 3; Thick 4.5 (3.25); Broken and Dot to match; Thin as it was. Every app that
  draws with Normal has it: Statistics, Distribution, Recursion, Conic Graphs, Dyna Graph. Graph Lines > Casio, and the + off, are untouched.

## How it was checked

- `eqtabletest.py`: every y of 17 equations at x = 1 to 5 against NumPy's roots or the formula (2 in 10^9), the cells, Trace, long equations against short ones.
- `v200eqfasttest.py`: its reference pictures were recorded again, with a simulator of the code before plus only the new widths; the new code draws the same 150.
- `v200smoothtest.py`: the widths it expects are the new ones.
- `critgraphfixtest.py`: x^2=4 for "has no table", not a circle.

## Left

- To time on a calculator: the Table of y^3-3y=x-2 (about as much work as drawing it), and an equation of 300 characters.
- A long or unusual text (logs to a base, hyperbolic functions) that only touches 0 is not drawn, as before.
- Settings > Derivative gives y' columns to y= rows only; Trace has dy/dx for equations.
