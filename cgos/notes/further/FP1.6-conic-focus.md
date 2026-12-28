ref: edexcel FP1 4.2
boards: edexcel
group: FP1: Conics
option: edexcel FP1
find: focus directrix eccentricity foci ellipse hyperbola parabola rectangular hyperbola parametric equations standard form edexcel FP1 4.1 SP = e PM
find: find the coordinates of the foci and the equations of the directrices, find the eccentricity

# Focus, Directrix

A conic is all points P with **SP = e × PM**: S the focus, PM the distance to the directrix, e the **eccentricity**.

| | Ellipse | Hyperbola |
|---|---|---|
| Equation | $x^2/a^2+y^2/b^2=1$ | $x^2/a^2-y^2/b^2=1$ |
| e | 0 < e < 1 | e > 1 |
| b² | $a^2*(1-e^2)$ | $a^2*(e^2-1)$ |
| Focus | (±ae, 0) | (±ae, 0) |
| Directrix | $x=±a/e$ | $x=±a/e$ |

Points of the ellipse: $(a*cos(t),b*sin(t))$
Of the hyperbola: $(a*sec(t),b*tan(t))$ or $(±a*cosh(t),b*sinh(t))$
**Parabola** $y^2=4ax$: e = 1, focus (a, 0), directrix x = −a, points $(at^2,2at)$.

All this is given. Learn SP = e × PM.

## See it
```fig 120
slider T 50 10 350 20 "Angle t / °"
let U=T*pi/180
view 40 6 322 114 -7 7 -2.68 2.68
ell 0 0 100.7 60.4 blue thick
line 6.25 -2.68 6.25 2.68 red dash
dot 4 0 4 red
dot -4 0 4 grey
line 4 0 5*cos(U) 3*sin(U) red
line 5*cos(U) 3*sin(U) 6.25 3*sin(U) green
line -4 0 5*cos(U) 3*sin(U) grey dash
dot 5*cos(U) 3*sin(U) 4
view
num 4 10 "SP = " 5-4*cos(U) 3
num 4 26 "PM = " 6.25-5*cos(U) 3
num 330 60 "" (5-4*cos(U))/(6.25-5*cos(U)) 2
text 334 46 "ratio"
```
For $x^2/25+y^2/9=1$:
1. $9=25(1-e^2)$, so **e = 0.8**
2. Foci at ±5 × 0.8: **(±4, 0)**
3. Directrices $x=±5/0.8$ = **±6.25**
For an ellipse also SP + S′P = **2a**, for a hyperbola the difference is 2a.

## Which way round?
find: foci on the y axis

If b > a in the ellipse, the foci are on the y-axis: $a^2=b^2*(1-e^2)$, foci (0, ±be), directrices $y=±b/e$.
- 1 − e² for the ellipse, e² − 1 for the hyperbola.

## Rectangular hyperbola
find: xy = c^2 eccentricity root 2

$xy=c^2$: points $(ct,c/t)$, the axes are its asymptotes. $x^2-y^2=a^2$ is one too. **$e=√2$**.
Hyperbola's asymptotes: $y=±b/a*x$

## Go on
[Work one out](solve:Further: Conic from its Focus)
[Tangents, normals, loci](note:FP1 4.3)
