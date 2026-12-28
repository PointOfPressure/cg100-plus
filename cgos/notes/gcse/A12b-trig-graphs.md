ref: A12b
group: A: Algebra
find: trig graphs sin cos tan graph sine curve cosine curve period 360 180 maximum minimum trigonometric
find: sketch the graph of y = sin x for 0 to 360, write down the coordinates of the maximum point, find another angle with the same sine, negative angle on the calculator, solve sin x = 0.5 from the graph

# Graphs of sin, cos, tan

```fig 172
view 30 8 345 50 0 360 -1.3 1.3
axes "" ""
plot sin(x*pi/180) blue thick
tick y 1 "1"
tick y -1 "-1"
view 30 62 345 104 0 360 -1.3 1.3
axes "" ""
plot cos(x*pi/180) red thick
tick y 1 "1"
tick y -1 "-1"
view 30 116 345 160 0 360 -4 4
axes "" ""
plot tan(x*pi/180) 0 76 green thick
plot tan(x*pi/180) 104 256 green thick
plot tan(x*pi/180) 284 360 green thick
line 90 -4 90 4 dash grey
line 270 -4 270 4 dash grey
view
text 60 44 "sin" l blue bold
text 60 98 "cos" l red bold
text 60 150 "tan" l green bold
text 109 166 "90°" c
text 188 166 "180°" c
text 266 166 "270°" c
text 340 166 "360°" c
```

## Points to know
| x | 0° | 90° | 180° | 270° | 360° |
|---|---|---|---|---|---|
| sin | 0 | 1 | 0 | −1 | 0 |
| cos | 1 | 0 | −1 | 0 | 1 |

- sin and cos repeat every **360°** and stay from −1 to 1.
- tan repeats every **180°**. It has no value at 90° and 270°.

## A second angle
find: sin x = sin(180 - x), other solution between 0 and 360, calculator gives a negative angle

| Same value | Second angle |
|---|---|
| sin x | 180° − x |
| cos x | 360° − x |
| tan x | 180° + x |
> sin x = 0.5, 0° to 360°: 30°, and 180° − 30° = **150°**
> cos x = −0.5: 120°, and 360° − 120° = **240°**

The calculator gives a **negative** angle? Add 360°.
> sin x = −0.5: it says −30°. −30° + 360° = **330°**
and the other one: 180° − (−30°) = **210°**

## Go on
[Move a graph](note:A13)
[Exact sin, cos, tan](note:G21)
[Graph Shapes](form:Graph Shapes)
