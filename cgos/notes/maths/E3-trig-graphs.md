ref: aqa E3, edexcel 5.3
group: aqa E: Trigonometry, edexcel 5 Trigonometry
find: trig graphs sine graph cosine graph tan graph tangent graph period amplitude symmetry asymptotes exact values surds sin 30 cos 45 tan 60
find: sketch the graph of y = sin x, exact value of sin 60, exact value of cos 30, state the period, write down the maximum value

# Trig Graphs, Exact Values

```fig 128
view 22 10 350 62 -360 360 -1.15 1.15
axes "" ""
plot sin(x*0.0174533) -360 360 blue thick
plot cos(x*0.0174533) -360 360 red thick
tick x -180 "−180°"
tick x 180 "180°"
tick x 360 "360°"
tick x -360 "−360°"
view 22 78 350 126 -360 360 -4 4
axes "" ""
plot tan(x*0.0174533) -360 -286 green thick
plot tan(x*0.0174533) -254 -106 green thick
plot tan(x*0.0174533) -74 74 green thick
plot tan(x*0.0174533) 106 254 green thick
plot tan(x*0.0174533) 286 360 green thick
line -270 -4 -270 4 grey dash
line -90 -4 -90 4 grey dash
line 90 -4 90 4 grey dash
line 270 -4 270 4 grey dash
view
text 18 6 "sin x" blue
text 60 6 "cos x" red
text 18 72 "tan x" green
```
| | sin x | cos x | tan x |
|---|---|---|---|
| Period | 360° (2π) | 360° (2π) | **180°** (π) |
| Range | −1 to 1 | −1 to 1 | every number |
| x = 0 | 0 | 1 | 0 |
| Undefined | never | never | 90°, 270°, ... |

## Exact values
find: exact value of sin cos tan, surd form, special angles, pi/6 pi/4 pi/3

| | 0° | 30° | 45° | 60° | 90° |
|---|---|---|---|---|---|
| rad | 0 | $π/6$ | $π/4$ | $π/3$ | $π/2$ |
| sin | 0 | $1/2$ | $sqrt(2)/2$ | $sqrt(3)/2$ | 1 |
| cos | 1 | $sqrt(3)/2$ | $sqrt(2)/2$ | $1/2$ | 0 |
| tan | 0 | $sqrt(3)/3$ | 1 | $√3$ | none |
Also printed as $sqrt(2)/2=1/sqrt(2)$ and $sqrt(3)/3=1/sqrt(3)$.
```fig 104
poly 20 88 94 88 94 14 20 88 blue thick
line 84 88 84 78
line 84 78 94 78
text 56 98 "1" c
text 104 50 "1" c
math 32 28 "√2"
text 40 80 "45°"
poly 168 88 214 88 214 8.3 168 88 red thick
line 204 88 204 78
line 204 78 214 78
text 191 98 "1" c
math 220 36 "√3"
text 182 46 "2" c
text 176 80 "60°"
text 218 14 "30°"
text 256 30 "Two triangles"
text 256 48 "give the table."
```
Other angles: use the graph.
$$sin(120°)=sin(60°)=sqrt(3)/2$$
$$cos(120°)=-cos(60°)=-1/2$$
$$sin(210°)=-sin(30°)=-1/2$$

## Symmetry
find: sin(180-x), cos(360-x), sin(-x), related angles, odd even

- **$sin(180°-x)=sin(x)$** and $sin(-x)=-sin(x)$
- **$cos(360°-x)=cos(x)$** and $cos(-x)=cos(x)$
- **$tan(180°+x)=tan(x)$** and $tan(-x)=-tan(x)$
- $cos(x)=sin(90°-x)$

## Change the graph
find: y = sin 2x, period of sin kx, amplitude, translate trig graph, y = 3 sin x + 1

```fig 128
slider A 2 0.5 3 0.5 "a"
slider B 2 1 4 1 "b"
view 14 6 350 84 0 360 -3.2 3.2
axes "" ""
plot sin(x*0.0174533) 0 360 grey dash
plot A*sin(B*x*0.0174533) 0 360 blue thick
tick x 90
tick x 180 "180°"
tick x 270
tick x 360 "360°"
view
text 200 14 "y = a sin(bx)" blue bold
```
$y=a*sin(bx+c)+d$ has **amplitude** a, **period** $360°/b$, and lies between d − a and d + a.
tan(bx) has the period $180°/b$.

## Go on
[Transformations](note:B9)
[Sine, Cosine and Tangent graphs](search:sin graph)
[Trig equations](note:E7)
