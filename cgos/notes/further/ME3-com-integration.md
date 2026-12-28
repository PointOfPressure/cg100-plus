ref: aqa ME3, edexcel FM2 3.1, ocr 6.04d, mei MG7
group: Mechanics: Centres of Mass, Moments, edexcel FM2: Centres of Mass, Statics
option: Mechanics, edexcel FM2
find: mei MG6 MG8 MG9 MG10
find: centre of mass by integration lamina solid of revolution region under a curve rotated about the x-axis aqa ME4 edexcel FM2 3.2 derive hemisphere cone
find: use integration to show that the centre of mass is, find the coordinates of the centre of mass of the lamina

# Centre of Mass: Integrals

| Uniform | From the y-axis | From the x-axis |
|---|---|---|
| area under a curve | $(∫x×y*dx)/(∫y*dx)$ | $(1/2*∫y^2*dx)/(∫y*dx)$ |
| solid, turned about the x-axis | $(∫x*y^2*dx)/(∫y^2*dx)$ | 0 |

Learn them, or make them from strips. The π of the solid cancels.

## Why
find: derive using strips, elementary strip

A thin strip: area y δx, its centre at $(x,1/2*y)$. So the moments are $x×y$ δx and $1/2*y×y$ δx. Add them up and divide by the whole area.
A thin disc: volume $π*y^2$ δx, centre at (x, 0).

## A lamina
Under $y=x^2$ from 0 to 2:
1. Area: $∫_0^2 x^2*dx=8/3$
2. $∫_0^2 x×x^2*dx=4$, so across: $4÷8/3$ = **1.5**
3. $1/2*∫_0^2 x^4*dx=16/5$, so up: $16/5÷8/3$ = **1.2**
! Leaving out the $1/2$ for the height.

## A solid
$y=√x$ from 0 to 4 turned about the x-axis:
1. $∫_0^4 y^2*dx=∫_0^4 x*dx=8$
2. $∫_0^4 x*y^2*dx=∫_0^4 x^2*dx=64/3$
3. Divide: $64/3÷8$ = **$8/3$** from O

@ edexcel ocr mei
## Turned about the y-axis
find: centre of mass solid of revolution rotated about the y-axis

Now everything goes with y, limits in y. From the x-axis:
**$$(∫y*x^2*dy)/(∫x^2*dy)$$**
$y=x^2$ from y = 0 to 4:
1. $∫_0^4 y×y*dy=64/3$
2. $∫_0^4 y*dy=8$
3. **$8/3$** above O
@ all

## Prove the hemisphere
find: show the centre of mass of a hemisphere is 3r/8, cone h/4

$y^2=r^2-x^2$, x from 0 to r:
1. $∫_0^r (r^2-x^2)*dx=(2r^3)/3$
2. $∫_0^r x(r^2-x^2)*dx=r^4/4$
3. Divide:
$$r^4/4÷(2r^3)/3$$
**$$=(3r)/8$$**
**Cone:** $y=(rx)/h$ from the tip gives $3/4*h$ from the tip, so $1/4*h$ from the base.
@ edexcel

## Density that changes
find: rod with variable density

A rod with mass m(x) a metre:
$$(∫x*m(x)*dx)/(∫m(x)*dx)$$
@ all

## Go on
[Work one out](solve:Further: Centre of Mass, Curve)
[Composite bodies](note:ME1)
