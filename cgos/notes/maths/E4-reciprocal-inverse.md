ref: aqa E4, edexcel 5.4
group: aqa E: Trigonometry, edexcel 5 Trigonometry
find: sec cosec cot secant cosecant cotangent reciprocal trig functions arcsin arccos arctan inverse trig sin^-1 domain range principal value
find: sketch y = sec x, state the domain and range, exact value of arcsin, graph of arccos

# Sec, Cosec, Cot, Arcsin...

**$$sec(x)=1/cos(x)$$** learn
**$$cosec(x)=1/sin(x)$$** learn
**$$cot(x)=1/tan(x)=cos(x)/sin(x)$$** learn
Remember: the **third** letter. seC: Cos. coSec: Sin. coT: Tan.
! $sin^(-1)(x)$ is **arcsin**, not $1/sin(x)$.
On the calculator type 1 ÷ cos(x).

## Graphs of sec, cosec, cot
find: sketch sec x, asymptotes of cosec, turning points of sec, range of sec x

```fig 126
view 14 8 118 108 0 360 -4 4
axes "" ""
plot cos(x*0.0174533) 0 360 grey dash
plot 1/cos(x*0.0174533) 0 75 blue thick
plot 1/cos(x*0.0174533) 105 255 blue thick
plot 1/cos(x*0.0174533) 285 360 blue thick
line 90 -4 90 4 red dash
line 270 -4 270 4 red dash
view 132 8 236 108 0 360 -4 4
axes "" ""
plot sin(x*0.0174533) 0 360 grey dash
plot 1/sin(x*0.0174533) 15 165 blue thick
plot 1/sin(x*0.0174533) 195 345 blue thick
line 180 -4 180 4 red dash
line 360 -4 360 4 red dash
view 250 8 354 108 0 360 -4 4
axes "" ""
plot 1/tan(x*0.0174533) 14 166 blue thick
plot 1/tan(x*0.0174533) 194 346 blue thick
line 180 -4 180 4 red dash
line 360 -4 360 4 red dash
view
text 66 118 "sec x" c bold
text 184 118 "cosec x" c bold
text 302 118 "cot x" c bold
```
| | sec x | cosec x | cot x |
|---|---|---|---|
| None at | 90°, 270° | 0°, 180° | 0°, 180° |
| Range | ≤ −1, ≥ 1 | ≤ −1, ≥ 1 | any number |
| Period | 360° | 360° | 180° |

## Arcsin, arccos, arctan
find: inverse trig graphs, domain of arcsin, range of arccos, principal values, why must the domain be restricted

```fig 122
view 18 8 108 108 -1.3 1.3 -1.8 1.8
axes "" ""
plot asin(x) -1 1 blue thick
dot 1 1.5708 blue
dot -1 -1.5708 blue
view 138 8 228 108 -1.3 1.3 -0.3 3.4
axes "" ""
plot acos(x) -1 1 blue thick
dot 1 0 blue
dot -1 3.1416 blue
view 250 8 354 108 -6 6 -1.9 1.9
axes "" ""
plot atan(x) -6 6 blue thick
line -6 1.5708 6 1.5708 red dash
line -6 -1.5708 6 -1.5708 red dash
view
text 63 115 "arcsin x" c bold
text 183 115 "arccos x" c bold
text 302 115 "arctan x" c bold
```
| | Domain (x) | Range (y) |
|---|---|---|
| arcsin | −1 ≤ x ≤ 1 | $-π/2≤y≤π/2$ |
| arccos | −1 ≤ x ≤ 1 | 0 ≤ y ≤ π |
| arctan | every number | $-π/2<y<π/2$ |
sin, cos and tan are cut down to a part where they are **one-to-one**. Only then is there an inverse. Each graph is the mirror image in y = x.
**Exact:**
$$"arcsin"(1/2)=π/6$$
$$"arccos"(-1/2)=(2π)/3$$
$$"arctan"(1)=π/4$$

## Solve with sec, cosec, cot
find: solve sec x = 2, cosec x = -2

Turn it over: **sec x = 2** means $cos(x)=1/2$, so x = 60° or 300° (0° to 360°).

## Go on
[Trig identities](note:E5)
[Trig equations](note:E7)
[Inverse functions](note:B8)
