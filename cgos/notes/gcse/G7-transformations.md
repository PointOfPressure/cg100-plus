ref: G7
group: G: Geometry and measures
find: transformation describe fully reflection rotation translation enlargement column vector mirror line centre of rotation G8 G24 invariant points
find: describe fully the single transformation that maps A onto B, rotate 90 degrees clockwise about, reflect in the line y = x, translate by the vector

# Transformations

| Name | Also say |
|---|---|
| **translation** | the column vector |
| **reflection** | the mirror line's equation |
| **rotation** | angle, direction, centre |
| **enlargement** | scale factor, centre |
+ "Single transformation": **one** name, then every detail in the table.
! "Moved", "flipped", "turned", or two moves one after the other: 0 marks.

## See them
find: rotation 90 clockwise, column vector, reflect in x = 1

```fig 146
view 20 6 200 126 -6 6 -4 4
axes "x" "y"
poly 1 1 3 1 1 2 fill:blue blue
text 2.6 2.3 "A" bold
step 1
poly -4 -2 -2 -2 -4 -1 fill:red red
view
text 215 40 "5 left, 3 down" red
math 225 60 "[[-5],[-3]]"
cap **Translation.** Top number: right +. Bottom number: up +.
step 2
view 20 6 200 126 -6 6 -4 4
poly -1 1 -3 1 -1 2 fill:red red
line 0 -4 0 4 green thick dash
view
text 215 50 "mirror: x = 0" green
cap **Reflection** in the y-axis. Each corner is as far behind the mirror.
step 3
view 20 6 200 126 -6 6 -4 4
poly 1 -1 1 -3 2 -1 fill:red red
dot 0 0 4 green
view
text 215 50 "90° clockwise" red
text 215 70 "centre (0, 0)" green
cap **Rotation.** Turn tracing paper round the centre.
```

## Useful changes
| Move | (x, y) goes to |
|---|---|
| reflect in the x-axis | (x, −y) |
| reflect in the y-axis | (−x, y) |
| reflect in y = x | (y, x) |
| reflect in y = −x | (−y, −x) |
| 90° clockwise, (0, 0) | (y, −x) |
| 90° anticlockwise, (0, 0) | (−y, x) |
| 180°, (0, 0) | (−x, −y) |
180° needs no direction. y = 2 is a **horizontal** line, x = 2 vertical.

## Two moves, one name
find: combination of transformations, single transformation equivalent

Do them on a grid, then compare the **first** and the **last** shape.
- Two reflections in crossing lines: a rotation about the crossing.
- Two reflections in parallel lines: a translation.
> Reflect in the x-axis, then in the y-axis: a rotation of 180° about (0, 0).

## What stays the same
find: invariant point, invariant line

**Invariant** point: it does not move. In a reflection: the points on the mirror line. In a rotation: the centre. In a translation: none.
Reflection, rotation, translation: the image is **congruent**. Enlargement: **similar**.

## Go on
[Describe the Move](form:Describe the Move)
[Rotate a Shape](form:Rotate a Shape)
[Enlargement](note:G7b)
[Moving a graph](note:A13)
