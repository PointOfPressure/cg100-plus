ref: G10b
group: G: Geometry and measures
find: prove circle theorems proof angle at the centre is twice prove opposite angles cyclic quadrilateral prove alternate segment theorem
find: prove that the angle at the centre is twice the angle at the circumference, prove that angle ABC + angle ADC = 180

# Proving Circle Theorems

Use only **radii are equal** (isosceles triangles) and the angle sum of a triangle.
```fig 142
circle 90 66 54
line 46 97 81 13 134 97 blue
line 46 97 90 66 134 97 red
line 81 13 99 119 dash grey
dot 90 66 3
text 36 103 "A" c bold
text 144 103 "B" c bold
text 81 6 "C" c bold
text 102 128 "D" c bold
text 101 60 "O" c bold
text 180 14 "Draw CO on to D."
text 180 34 "OA = OC, so ∠OAC = ∠OCA = x" blue
text 180 54 "∠AOD = 2x (exterior angle)" red
text 180 74 "OB = OC, so ∠OBC = ∠OCB = y" blue
text 180 94 "∠BOD = 2y (exterior angle)" red
text 180 114 "∠AOB = 2x + 2y"
text 180 134 "= 2(x + y) = 2 × ∠ACB" bold
```
**The angle at the centre is twice the angle at the circumference.**

## From it: three more
find: prove angle in a semicircle is 90, prove same segment, prove cyclic quadrilateral

- **Semicircle**: the angle at the centre is a straight line, 180°. Half of it is 90°.
- **Same segment**: both angles are half of the same angle at the centre, so equal.
- **Cyclic quadrilateral**: opposite angles x and y stand on the two arcs. At the centre: 2x + 2y = 360°, so x + y = **180°**.

## Alternate segment
find: prove the alternate segment theorem

Tangent at A, chord AB, C on the circle, x = angle between tangent and AB.
1. Angle OAB = 90° − x (tangent and radius)
2. OA = OB, so angle OBA = 90° − x
3. Angle AOB = 180° − 2(90° − x) = 2x
4. Angle ACB = half of it = **x**

## Equal tangents
find: prove tangents from a point are equal

T outside, A and B where they touch:
1. OA = OB (radii)
2. OT = OT (common side)
3. Angles OAT and OBT = 90° (tangent and radius)
4. Congruent, **RHS**, so TA = TB.

## The chord
1. OA = OB (radii), OM = OM (common), angles at M = 90°
2. Congruent, RHS, so AM = MB.

+ Every line has its reason. Letters for angles, never numbers.
! Using the theorem you are asked to prove.

## Go on
[Circle theorems](note:G10)
[Congruent triangles](note:G5)
