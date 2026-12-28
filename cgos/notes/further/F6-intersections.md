ref: aqa F6, edexcel 6.5, ocr 4.04e, mei Pv12
group: Further Vectors
find: intersection of two lines skew parallel intersect line and plane point of intersection line of intersection of two planes foot of perpendicular ocr 4.04f mei Pv11 Pv14
find: show that the lines are skew, determine whether the lines intersect, find the coordinates of the point where the line meets the plane

# Where They Meet

**Two lines:** put them equal, solve two coordinates for λ and μ, test the third. **Line and plane:** put the line into the plane's equation.

## Two lines
find: skew lines, show lines do not intersect

$$vec(r)=col(1,2,3)+λ*col(2,1,-1)$$
$$vec(r)=col(4,1,1)+μ*col(-1,2,1)$$
1. x: 1 + 2λ = 4 − μ
2. y: 2 + λ = 1 + 2μ
3. These give λ = 1 and μ = 1.
4. z: $3-λ=2$ and $1+μ=2$. They agree.
5. They meet at **(3, 3, 2)**
| Directions | Third equation | The lines are |
|---|---|---|
| multiples | | **parallel** (or the same) |
| not multiples | agrees | **intersecting** |
| not multiples | fails | **skew** |

+ For skew, say both: "the directions are not multiples, so not parallel; the equations are inconsistent, so they don't meet".
! The same letter for both lines. Use λ and μ.

## Line and plane
The first line and 2x − 4y + z = 4:
1. $2(1+2λ)-4(2+λ)+(3-λ)=4$
2. −3 − λ = 4, so λ = −7
3. Point **(−13, −5, 10)**
+ λ disappears: 0 = 0 means the line is **in** the plane, 0 = 5 means it is **parallel** to it.

## Two planes
find: line of intersection of two planes

x + y + z = 6 and 2x − y + z = 3
1. Direction:
$$col(1,1,1)×col(2,-1,1)=col(2,1,-3)$$
2. A point: put z = 0. x + y = 6 and 2x − y = 3 give (3, 3, 0)
3. The line:
**$$vec(r)=col(3,3,0)+t*col(2,1,-3)$$**

## Go on
[Work one out](solve:Further: 3D Lines and Planes)
[Distances](note:F6b)
[Three planes](note:C7)
