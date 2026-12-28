ref: aqa E6, edexcel 5.6
group: aqa E: Trigonometry, edexcel 5 Trigonometry
find: compound angle formulae addition formulae double angle sin(A+B) cos(A-B) tan 2A sin 2x cos 2x harmonic form R sin(x + alpha) R cos(x - alpha) half angle
find: express in the form R cos(x - a), find the maximum value and the smallest x at which it occurs, exact value of sin 75, show that sin 3x =

# Compound and Double Angles

**$$sin(A±B)=sin(A)*cos(B)±cos(A)*sin(B)$$**
**$$cos(A±B)=cos(A)*cos(B)∓sin(A)*sin(B)$$**
$$tan(A±B)=(tan(A)±tan(B))/(1∓tan(A)*tan(B))$$ given
All three are given. **Double angles** (B = A) are not:
**$$sin(2A)=2sin(A)*cos(A)$$** learn
**$$cos(2A)=cos^2(A)-sin^2(A)$$** learn
**$$=2cos^2(A)-1$$**
**$$=1-2sin^2(A)$$**
$$tan(2A)=(2tan(A))/(1-tan^2(A))$$ learn
! In cos(A + B) the sign turns round: it has a **minus**.

## Use them
find: exact value of cos 15, sin 75, power reducing, half angles, sin squared in terms of cos 2x

> sin 75° exactly
$$sin(45°+30°)=sin(45°)*cos(30°)+cos(45°)*sin(30°)$$
$$=sqrt(2)/2×sqrt(3)/2+sqrt(2)/2×1/2$$
**$$=(sqrt(6)+sqrt(2))/4$$**

**To get rid of a square** (for integrals):
$$sin^2(A)=1/2*(1-cos(2A))$$
$$cos^2(A)=1/2*(1+cos(2A))$$
**Half and other angles:**
$$sin(4x)=2sin(2x)*cos(2x)$$
$$cos(x)=2cos^2(x/2)-1$$

> $sin(3x)$, as $sin(2x+x)$
$$=2sin(x)*cos^2(x)+(1-2sin^2(x))*sin(x)$$
**$$=3sin(x)-4sin^3(x)$$**

## R sin(x + α)
find: harmonic form, a sin x + b cos x, find R and alpha, wave form, combine

> Write $3sin(x)+4cos(x)$ as $R*sin(x+α)$, R > 0, 0° < α < 90°.
1. Expand:
$$R*sin(x+α)=R*cos(α)*sin(x)+R*sin(α)*cos(x)$$
2. Match with the question: $R*cos(α)=3$ and $R*sin(α)=4$
3. Pythagoras:
**$$R=sqrt(3^2+4^2)=5$$**
4. Divide:
$$tan(α)=4/3$$
so **α = 53.1°**.
5. **$5sin(x+53.1°)$**
+ Write line 2. It shows where tan α comes from.
! Match it yourself each time: in $R*cos(x-α)$ for the same sum, $tan(α)=3/4$.

## Largest and smallest value
find: maximum of 3 sin x + 4 cos x, minimum value of a fraction, value of x at which the maximum occurs

$R*sin(x+α)$ lies between **−R and R**.
- Maximum 5 when x + 53.1° = 90°, so x = 36.9°.
- $1/(10+3sin(x)+4cos(x))$: the bottom is from 5 to 15, so the largest value is $1/5$.
- Of $(3sin(x)+4cos(x))^2$: largest 25, smallest **0**.

## Prove the addition formula
find: geometric proof of sin(A+B), proof of the compound angle formula

```fig 150
line 16 140 200 140 grey
step 1-
line 16 140 86 18.8 blue thick
line 16 140 121 79.4 blue thick
line 86 18.8 121 79.4 blue thick
line 112.3 84.4 107.3 75.7 blue
line 107.3 75.7 116 70.7 blue
text 40 74 "1" blue
arc 16 140 30 0 30
text 52 131 "A"
arc 16 140 36 30 60
text 44 106 "B"
text 84 116 "cos B" blue
text 112 44 "sin B" blue
step 2-
line 121 79.4 121 140 red thick
text 126 112 "cos B sin A" red
step 3-
line 86 18.8 86 79.4 green thick
line 86 79.4 121 79.4 grey dash
arc 86 18.8 24 270 300
text 91 58 "A"
text 4 24 "sin B cos A" green
step
step 1
cap A right-angled triangle on top of angle A. Its long side is 1.
step 2
cap The red height, from the lower triangle.
step 3
cap The same angle A is at the top. That gives the green height.
```
The top is **sin(A + B)** above the ground, and that is green + red:
**$$sin(A+B)=sin(A)*cos(B)+cos(A)*sin(B)$$**
For cos(A + B) do the same with the distances across:
$$cos(A+B)=cos(A)*cos(B)-sin(A)*sin(B)$$
For minus, put −B for B.

## Go on
[R sin(x+α)](solve:R sin(x+α), Max and Min)
[Prove an identity](note:E8)
[Trig in real situations](note:E9)
