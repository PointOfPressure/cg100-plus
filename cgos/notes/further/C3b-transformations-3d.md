ref: aqa C3b, edexcel 3.3b, ocr 4.03f, mei Pm4b
group: Matrices
find: 3D transformation matrix reflection in the plane x=0 y=0 z=0 rotation about the x-axis y-axis z-axis three dimensions 3x3
find: describe the transformation represented by the 3 by 3 matrix

# Transformations in 3D

The three columns are where i, j and k go. You need only **reflections** in x = 0, y = 0, z = 0 and **rotations** about the axes.

## Reflections
| Plane | What changes | Matrix |
|---|---|---|
| x = 0 | x becomes −x | $[[-1,0,0],[0,1,0],[0,0,1]]$ |
| y = 0 | y becomes −y | $[[1,0,0],[0,-1,0],[0,0,1]]$ |
| z = 0 | z becomes −z | $[[1,0,0],[0,1,0],[0,0,-1]]$ |

Learn these.

## Rotations through θ
find: rotation about the z axis matrix

The axis you turn about keeps its row and column from I.
@ aqa ocr
About the x-axis (all three are **given**):
@ edexcel
About the x-axis (**learn** all three: only the 2D rotation is given):
@ mei
About the x-axis (**learn** them; MEI asks for multiples of 90°):
@ all
$$[[1,0,0],[0,cosθ,-sinθ],[0,sinθ,cosθ]]$$
About the y-axis:
$$[[cosθ,0,sinθ],[0,1,0],[-sinθ,0,cosθ]]$$
About the z-axis:
$$[[cosθ,-sinθ,0],[sinθ,cosθ,0],[0,0,1]]$$
+ The y-axis one has its minus sign at the **bottom left**.
+ θ is anticlockwise when you look along the axis **towards O**.

## Read a matrix
find: which axis, find the angle of rotation

1. A row and column of I? That is the axis (rotation) if det = 1.
2. Read cos θ and sin θ from their places, sign included.
$$[[0,0,1],[0,1,0],[-1,0,0]]$$
The middle row is from I: the y-axis. $cosθ=0$ and $sinθ=1$: **90° about the y-axis**.

## Go on
[Find the matrix](solve:Further: Transformation to Matrix)
[In 2D](note:C3)
