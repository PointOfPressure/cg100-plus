# critgraphfix: what a critic found wrong in the graphs

A critic drew, traced and slid some hundred graphs as a new owner would. This job plays each finding again on `main`, mends what is still there, and puts each
in a test: `cgos/tests/critgraphfixtest.py` (572 checks). Before is on the left in the pictures, now on the right. **Nothing here has run on a real calculator**:
simulator, and CG100+ and CASIO's OS 02.20 in the emulator.

## In short

- **Wrong answers are gone**: `X=3,2` for the cube root of 2, circles that were a dot in Degree, `1<x<3` as a line, sentences about the wrong curves.
- **Strict inequalities are broken lines**, shading goes under the axes and their numbers, both as CASIO's OS does; it is drawn 2 to 6 times faster.
- **A row knows what it is**: x²+y²=9 typed in an r= row is an equation, x=3 in a y= row an X= row. 40 rows from each of five types.
- **An empty graph says why** and offers what shows it.
- Not there any more on `main`: Geometry's tiles A to E (9).

## Wrong answers

**1. n-th roots.** The root's index was written like a list: `X=3,2`. Graph Solve now shows ³√2 with the index raised, Key Points' small font 2^(1/3). Tested by value for
x³-2, x³+2, 2x³-3, x⁴-2 and x⁵-7. ![](../shots/critgraphfix/01-roots.png)

**2. Round curves in Degree.** The range of T and θ stayed 0 to 2π, two pi *degrees*. It follows the angle unit now (0 to 360), as the OS's does.
Param rows without sin, cos or tan keep 0 to 2π with the + on: in Degree the OS steps T by 3, and x=4(4t+1)², y=e^(-4t) would be a flat line.
![](../shots/critgraphfix/02-circle-degree.png)

**3. Strict inequalities.** `<` and `>` get a broken line and its badge as they are typed or chosen; `≤` and `≥` a whole one; relations too. The rules were measured on OS 02.20 in the
emulator. With the + off, 16 graphs (broken y=, r=, Param; X= and r= Thick) are the OS's to the dot; shaded ones differ in 5 to 49 dots, all on the edge.
![](../shots/critgraphfix/03-strict.png)

**4. The slider's sentence** is worked out from the green and the blue curve, from the old value to the new. It says nothing when they are the same curve, when one of
them is the flat one, or when another letter moved. ![](../shots/critgraphfix/07-sliders.png)

**5. `1<x<3`** is a strip. Two signs that don't go together (`1<x>3`) are the usual Syntax ERROR. ![](../shots/critgraphfix/05-strip.png)

**6. Range** is `[-3, 1]`, without brackets round the -3.

## What didn't work

**7. Sliders** work for every type of row: circles, X=, r=, Param. **8.** Under a slider an inequality's region is clean, and its label keeps the `<`, in Graph Solve too.

**9. Geometry's tiles A to E: does not reproduce**, mended on `main` before this job.

**10. (x²+y²-4)²=0** draws its circle: a curve that only touches 0 is found as well as one that crosses it, and poles (tan x, 1/x) still draw nothing. A relation without points says so.
Table for an equation: "An equation has no table". ![](../shots/critgraphfix/10-squared.png)

## Every day

**11. Labels** of Trace and Key Points take the first of twelve places that is free, wholly on the screen, off the axis numbers and the readouts, with a white edge. One that has to go
further away has a dotted line to its point. ![](../shots/critgraphfix/11-key-points.png)

**12. Axis numbers** are over the shading, as CASIO's. Where rows overlap the pattern is CASIO's. ![](../shots/critgraphfix/08-two-inequalities.png)

**13. Shading's speed**, the calculator's build in the emulator, from the key to the last change on the screen:

| | before | now |
|---|---|---|
| y<x² | 2.3 s | 0.4 s |
| x²+y²<9 | 4.0 s | 1.8 s |
| y<x+2 and x²+y²<9 | 5.9 s | 2.1 s |
| one pan step of x²+y²<9 | 4.0 s | 1.8 s |
| x²+y²=9, not shaded | 1.2 s | **1.4 s, slower** |

The plain circle pays for the search for curves that only touch (10).

## Small

**14.** README no longer says 3D Graph is being built; a number that the tab bar would cut isn't drawn; the title is `Z=x²-y²`; √10/2 without brackets.
![](../shots/critgraphfix/14-3d.png)

## An empty graph

With the + on, a graph with nothing in the window opens CASIO's box: "Nothing here in Degree from x=-6.3 to 6.3." with Trig Window and Change to Radian; else "Nothing in this window" with
Show the graph; else "No points found". BACK or AC leaves the empty graph; the same rows in the same window don't ask twice; rows with a slider's letter never do.
![](../shots/critgraphfix/15-empty.png)

- cos²x=sin²y in Degree has no false dots, in Radian no gap where its lines cross; 24 curves with thin loops, near misses and double lines are compared with a fine grid.
- Trig Window sets y to ±270 with marks at 90 when there is trig of y as well.
- **No hint for a flat sin x**: on `main` the first draw of a trig y= row already takes the trig window.

## The row knows what it is

With the + on, any row at EXE, and an old one when it is drawn. Colour and line stay; Undo takes the type back too. Dyna Graph and the + off are as they were.
![](../shots/critgraphfix/16-row-types.png)

What was decided:

- x² in an r= row becomes y=; a row that reads well in its own type is left alone.
- An Equation row that is really y=f(x) or x=f(y) becomes that type, so Trace and Table work for it.
- ALPHA X counts as x where there is a relation or the row isn't y=. Alone in a y= row it stays the stored letter X.
- x²+y² with no = says "Add = and the other side" and keeps what was typed.
- The family `ax²,[a=1,2,3]` is a y= row again; `main` took its = for an equation's and drew nothing.

## How it was checked

- 21 graph suites at or above their baseline. Raised: v110slidertest 90 to 108, v1dynatest 422 to 423.
- Recorded again after looking at each: frames of v110implicittest, homes4test, perf2test, pfix4test, ux2test and ux7test and three lines of opt1_screens.txt, where a label moved, a root
  or an interval lost its brackets, or a Param graph with the + off steps T in degrees as the OS does. pfix2test presses BACK on the new box over y=x²+5.
- The core grows by 19 KB, to 1.9 MB of 2 MiB; sizes.txt has the new size.
- costtest: no key slower than on `main`, but for the family above, which now has something to draw.

## What is left

- **Broken 1/x** differs from the OS in 546 dots near its pole, + off.
- **(x²+y²-4)²=0.01**, two circles 1.5 dots apart, has 8 of 944 dots missing. The test allows 1%.
- Shading for five or more overlapping rows was not measured on the OS; it is drawn in stripes.
- With the + off, x² in an r= row and `1<x<3` in an X= row draw something where the OS says Syntax ERROR: as on `main`, not touched here.
- 3D Graph and Conic rows don't choose their type: not a small change.
- (2,3) as a point is still a Syntax ERROR.

No branches in other repositories. No inbox notes came.
