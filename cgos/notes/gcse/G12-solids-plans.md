ref: G12
group: G: Geometry and measures
find: 3d shapes faces edges vertices plan front elevation side elevation cube cuboid prism pyramid cylinder cone sphere net G13
find: draw the plan of the solid, draw the front elevation, how many faces, how many edges

# Solids, Plans, Elevations

**Plan**: from above. **Front** and **side elevation**: straight from the front, from the side.
```fig 128
poly 15 100 75 100 75 75 45 75 45 50 15 50 fill:blue
poly 15 50 45 50 65 36 35 36 fill:green
poly 45 75 75 75 95 61 65 61 fill:green
poly 75 100 95 86 95 61 75 75 fill:red
poly 45 50 65 36 65 61 45 75 fill:red
text 45 114 "front" c blue
text 112 86 "side" c red
poly 150 20 210 20 210 45 150 45 fill:green
line 180 20 180 45
text 180 56 "plan" c green
poly 150 118 210 118 210 93 180 93 180 68 150 68 fill:blue
text 222 100 "front" l blue
poly 285 118 310 118 310 68 285 68 fill:red
line 285 93 310 93
text 298 56 "side" c red
```
A line inside means a step: a change of height or depth.
+ Same measurements as the solid: plan and front have the same width, and the side is as wide as the plan is deep.
! A drawing with depth. An elevation is flat.

## Faces, edges, vertices
| Solid | Faces | Edges | Vertices |
|---|---|---|---|
| cube, cuboid | 6 | 12 | 8 |
| triangular prism | 5 | 9 | 6 |
| square pyramid | 5 | 8 | 5 |
| tetrahedron | 4 | 6 | 4 |
| n-sided prism | n + 2 | 3n | 2n |
Cylinder: 2 flat faces, 1 curved. Cone: 1 flat, 1 curved, 1 vertex. Sphere: 1 curved.

## Views of round solids
| Solid | Plan | Front |
|---|---|---|
| cylinder, standing | circle | rectangle |
| cone | circle, dot in the middle | triangle |
| square pyramid | square with diagonals | triangle |

## Go on
[Plans, Elevations](form:Plans, Elevations)
[Volume of a prism](note:G16)
[Cones, spheres, pyramids](note:G17b)
