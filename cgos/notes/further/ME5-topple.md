ref: aqa ME5, edexcel FM2 3.3, ocr 6.04e, mei MG5
group: Mechanics: Centres of Mass, Moments, edexcel FM2: Centres of Mass, Statics
option: Mechanics, edexcel FM2
find: mei Md16
find: slide or topple inclined plane suspended freely hangs in equilibrium angle with the vertical point of toppling about to tip
find: determine whether the block slides or topples first, find the angle that AB makes with the vertical when suspended

# Hang, Slide, Topple

**Hung up:** the centre of mass is **vertically below** the point it hangs from. **On a slope:** it topples when the vertical through the centre of mass passes outside the base.

## Hanging
find: freely suspended from a corner, equilibrium angle

1. Find the centre of mass G.
2. Draw the line from the point A to G: that is the vertical.
3. The angle: tan θ = (one distance) ÷ (the other), from A.
A lamina hung at the corner A, G is 2.6 along AB and 1.8 across: AB makes $tan^(-1)(1.8/2.6)$ = **34.7°** with the vertical.
! Distances from another corner. Take them from A.

## On a slope
```fig 124
slider Q 15 0 40 1 "slope / °"
let S=sin(Q*pi/180)
let C=cos(Q*pi/180)
line 30 100 250 100 grey
line 30 100 30+220*C 100-220*S thick
poly 90*C+30 100-90*S 90*C+30+30*C 100-90*S-30*S 90*C+30+30*C-75*S 100-90*S-30*S-75*C 90*C+30-75*S 100-90*S-75*C blue fill:blue
dot 30+105*C-37.5*S 100-105*S-37.5*C
arrow 30+105*C-37.5*S 100-105*S-37.5*C 30+105*C-37.5*S 112 red thick
num 262 20 "tan θ = " tan(Q*pi/180) 3
text 262 40 "base 0.4 m" grey
text 262 56 "height 1 m" grey
text 262 76 "topples at" grey
text 262 92 "21.8°" grey
```
| | When |
|---|---|
| **topples** | tan θ > (half the base) ÷ (height of G) |
| **slides** | tan θ > μ |

Base 0.4 m, height 1 m:
1. Topples when $tan(θ)=0.2/0.5=0.4$: at 21.8°
2. With μ = 0.5 it would slide only at 26.6°: **it topples first**.
+ Compare the two numbers and say which comes first as θ grows.

## Pushed
find: horizontal force applied to the top, slide or topple block pushed

A push P at height h, block of weight W, base b:
1. Slides when P = μW
2. Topples about the far edge when $P*h=W×b/2$: the reaction then acts **at that edge**
3. The smaller P happens first.

## Marks
+ "At the point of toppling the reaction acts through the edge."
+ "The weight acts through this edge."

## Go on
[Slide or topple](solve:Further: Slide or Topple)
[Centre of mass](note:ME1)
[Moments](note:ME6)
