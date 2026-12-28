ref: aqa ME1, edexcel FM2 2.1, ocr 6.04a, mei MG1
group: Mechanics: Centres of Mass, Moments, edexcel FM2: Centres of Mass, Statics
option: Mechanics, edexcel FM2
find: mei MG2 MG3 MG4
find: centre of mass system of particles composite body lamina removed hole uniform centre of gravity aqa ME2 edexcel FM2 2.2 ocr 6.04b 6.04c framework
find: find the distance of the centre of mass from AB, a square is removed from the lamina

# Centre of Mass

$$bar(x)=(m_1*x_1+m_2*x_2+...)/(m_1+m_2+...)$$ learn
The same for y. For a uniform body use areas (or lengths, or volumes) as masses.

## Method: a table
find: composite lamina, shape with a piece cut out

A rectangle 6 by 4 with a 2 by 2 square cut from the top right corner:
```fig 98
poly 30 90 150 90 150 50 110 50 110 10 30 10 blue fill:blue
poly 110 10 150 10 150 50 110 50 grey dash
dot 82 54
text 88 62 "G"
text 90 98 "6" c
text 20 50 "4" c
text 158 70 "2"
```
| | Area | x | y |
|---|---|---|---|
| rectangle | 24 | 3 | 2 |
| square | **−4** | 5 | 3 |
| shape | 20 | ? | ? |

1. 20 × x-distance = 24 × 3 − 4 × 5 = 52: **2.6** from the left
2. 20 × y-distance = 24 × 2 − 4 × 3 = 36: **1.8** from the bottom
+ On a line of symmetry you get one of them free: say "by symmetry".
! Measuring the parts from different places. One corner for all.

## Where standard shapes have it
find: centre of mass of a triangle semicircle hemisphere cone arc sector

| Shape | Distance | From |
|---|---|---|
| triangle | $2/3$ | the corner, along the median |
| arc, angle 2α | $(r*sin(α))/α$ | the centre |
| sector, angle 2α | $(2r*sin(α))/(3α)$ | the centre |
| semicircle, area | $(4r)/(3π)$ | the centre |
| hemisphere, solid | $3/8*r$ | the centre |
| hemisphere, shell | $1/2*r$ | the centre |
| cone, solid | $1/4*h$ | the base |
| cone, shell | $1/3*h$ | the base |

@ aqa edexcel ocr
Given (the semicircle: put $α=π/2$ in the sector).
@ mei
Not in the booklet. Know the triangle; the question gives any other that you need.
@ all
- α is **half** the angle, in radians.

## Two solids
A cone, r = 3, h = 4, on a solid hemisphere, r = 3, same material.
1. Volumes 12π and 18π
2. From the join, up is +: the cone at $1/4×4=1$, the hemisphere at $-3/8×3=-9/8$
3. Together:
$$(12×1-18×9/8)/30$$
**$$=-0.275$$**
just inside the hemisphere.
+ Different density: multiply the volume by it.

## A wire
Use the **lengths**, each with its middle point. A framework is not the same as the lamina it surrounds.

## Go on
[Work one out](solve:Further: Centre of Mass, Parts)
[By integration](note:ME3)
[Hang it, tilt it](note:ME5)
