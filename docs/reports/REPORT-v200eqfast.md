# v200eqfast: Equation rows draw quickly, and a loading bar (CG100+ 2.0.0)

## In short

- **cos(x)²=sin(x)² is drawn in 0.14 s; it took 4.1 s.** An arrow shows the moved graph after 0.05 s (it was 4.2 s), a held arrow moves about 20 times a
  second. x²+y²=9: 0.15 s, was 1.2 s.
- **cos(x)²=sin(y)² is the slow one still**: 0.5 to 1.2 s, was 7 to 10 s. The 0.3 s asked for is missed there; the arrows are about at their target.
- **No dot of a finished picture is different.** 800 pictures (equations, inequalities, windows, moved, zoomed) are the same as main's.
- **Trace and Graph Solve on such rows gain too**, two to seven times in most searches.
- **What takes long has a loading bar**: a thin line under the status bar in the theme's accent. It costs 0.9 to 1.8 % of the time.
- With the + off everything is Casio's. **Nothing here has run on a real calculator**: all times are the emulated calculator's.

![The loading bar: an Equation row in Light (top two rows), a graph in a dark theme in Full Screen (bottom two)](../shots/v200eqfast/bar.png)

[The same, moving](../shots/v200eqfast/bar.gif)

## Before and after, in ms

"First arrow" is the first picture that shows the move; the exact one follows when no more keys come, in the time in brackets (from the key).

| row and window | draw | | first arrow | | zoom | |
|---|---|---|---|---|---|---|
| | before | now | before | now (exact) | before | now (exact) |
| cos(x)²=sin(x)², Radian | 4123 | **140** | 4247 | **49** (187) | 2066 | **57** (138) |
| the same, Degree, Trig window | 6124 | **192** | 6145 | **55** (240) | 3049 | **75** (180) |
| the same, Degree, x ±540, y ±270 | 6061 | **192** | 6083 | **54** (238) | not measured | not measured |
| the same, Radian, Casio's lines | 4095 | **139** | 4219 | **93** (224) | 2052 | **56** |
| cos(x)²=sin(y)², Radian | 6840 | **493** | 6947 | **68** (547) | 3679 | **145** (425) |
| the same, Degree, x ±540, y ±270 | 9563 | **659** | 10176 | **80** (724 to 806) | 5849 | **188** (567) |
| the same, Degree, Trig window (y ±1.6) | over 9000 | **1174** | not measured | **52** (1197) | not measured | **98** (290) |
| x²+y²=9 | 1230 | **152** | 1241 | **34** (194) | 822 | **58** (171) |
| cos(2x)=0 | 3104 | **128** | 3176 | **47** (177) | 1531 | **51** |
| xy=4 | 749 | **116** | 747 | **34** (159) | 246 | **30** |
| y²=x³-x | 961 | **110** | 974 | **32** (149) | 1208 | **65** |
| y=cos(x)² (a y= row) | 200 | **85** | 199 | **84** | 118 | **71** |
| x²+y²<9 | 1633 | **315** | 1647 | **55** (381) | 1146 | **132** |
| y<x² | 290 | **177** | 289 | **74** (261) | 211 | **167** |
| x²+y²<9 and y<x+2 | 1940 | **488** | 1958 | **95** (596) | 1487 | **205** |

Against what was asked:

| wanted | is |
|---|---|
| drawn within 300 ms | yes for every equation in the table but cos(x)²=sin(y)²; shaded inequalities 177 to 488 |
| an arrow step under 80 ms | 32 to 80 for equations. Over it: 93 with Casio's lines, 95 with two inequalities, 84 for y=cos(x)² |
| a held arrow smooth | about 50 ms a step in most; 66 to 87 for cos(x)²=sin(y)², about 90 with two inequalities or Casio's lines |
| a key during a drawing answered within 50 ms | the drawing stops within 10 to 25 ms, but the next picture is on the screen after about 70 |

| Trace and Graph Solve | before | now |
|---|---|---|
| Trace comes on, x²+y²=9 | 143 | 84 |
| Trace comes on, cos(x)²=sin(y)² | 281 | 99 |
| a Trace step, x²+y²=9 | 31 | 25 |
| a Trace step, cos(x)²=sin(y)² | 99 | 50 |
| Root, x²+y²=9 | 99 | 75 |
| Root, cos(x)²=sin(x)² | 613 | 287 |
| Root, cos(x)²=sin(y)² | 648 | 190 |
| Maximum, x²+y²=9 | 1453 | 205 |
| Minimum, y²=x³-x | 1367 | 309 |
| Intersection of the circle with y²=x³-x | 1600 | 308 |
| Maximum, cos(x)²=sin(y)² ("Not Found") | 60917 | 19105 |

## 1. The drawing

**What was wrong.** The picture is found by asking boxes of the screen "can the curve be in here?", smaller and smaller. Each box worked out the whole
equation again, cos(x)² too when only y had changed, and an arrow began again from nothing.

**What changed.** What depends on x alone or y alone is worked out once for each column or row and kept; the box work is compiled for speed. Nothing is
estimated: the same boxes get the same answers, so the dots are the same.

**Why cos(x)²=sin(y)² stays slower.** Its curves cross the whole screen in both directions, so far fewer boxes can be ruled out. Getting it
under 0.3 s would need fewer boxes, and that would change dots.

## 2. Arrows

An arrow moves the picture that is there and works out only the strip that came in. While keys come these pictures are quick ones: a curve may show a small
kink where the strip joins. At rest the exact picture replaces it. Any key ends a drawing; AC says "Break", as before.

## 3. The loading bar

- **When:** only if the work will take more than about 0.4 s, judged from its first 0.1 s. Never while a held arrow moves the graph, never with the + off.
- **True:** it counts work done, never goes back, and is full before it goes.
- **How it looks:** three rows under the status bar, empty on the pages looked at in six apps and in Full Screen. About 30 steps a second, only those rows are sent. It fades out; without
  the fade when Opening Animations are off.
- **Keys** work as before. A key or AC stops the work and the bar is gone within 10 to 25 ms.
- **One routine for all** (`cgos/src/busy.c`; `os.h` says how to use it): Graph&Table's rows of every type, shading, integrals, Graph Solve's searches,
  long tables, Recursion, Distribution, Statistics' regressions and tests.

| cost | without | with |
|---|---|---|
| y= graphs | 604 | 615 |
| an Equation row (made heavy) | 1172 | 1183 |
| a dark theme, Full Screen | 768 | 777 |
| Opening Animations off | 598 | 604 |
| inequalities | 816 | 826 |

**Where it isn't:** 3D Graph and Dynamic Graph keep the progress they have; 3D Graph's is Casio's own "One Moment Please" bar. Conic Graphs and
the sketches count their work too, but were quick in everything tried, so the bar was never seen there.

## How it was checked

- `v200eqfasttest.py` (new, 310 checks, simulator): 150 pictures against main's, quick pictures settling to the exact one, the bar for each kind of
  heavy work, no bar for quick work, + off, AC.
- `v200eqfastemutest.py` (new, 118 checks, emulated calculator): times, held arrows, a key and AC half way, the bar's cost.
- 800 pictures compared dot by dot with main's: 0 different. Every Trace and Graph Solve result in the table is main's too.
- The bar looked at in six themes and in Full Screen.
- `v200smoothtest.py` failed 82 of its checks on main already: a key list was out of date since critgraphfix. Mended, all 354 pass.
- `v200stoptest.py` and `v200g3dtest.py` look up a table of the calculator build by name, and the compiler has called it something else since v200chars. They
  find it under both names now.
- **Not checked:** a real calculator. The checks for it are in the maintainer's list.

## Left as it was, worth a look

- **Sinusoidal regression with 999 rows takes over two minutes**, with a truthful bar now. Its loops over all pairs are the first place to look.
- **Maximum on cos(x)²=sin(y)²** still takes 19 s to say "Not Found".

No inbox notes came. No other repository was changed. Nothing for Criftal.
