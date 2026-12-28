ref: aqa J5, edexcel 10.5
group: aqa J: Vectors, edexcel 10 Vectors
find: vector geometry parallelogram fourth vertex ratio divides the line show triangle is right angled isosceles rhombus angle between vectors prove
find: find the position vector of D such that ABCD is a parallelogram, find angle BAC, point P divides AB in the ratio, equate coefficients, find the area of the triangle

# Vector Problems

| Asked for | Do |
|---|---|
| ABCD a parallelogram | $vec(d)=vec(a)+vec(c)-vec(b)$ |
| point P with AP : PB = m : n | $vec(p)=vec(a)+m/(m+n)*(vec(b)-vec(a))$ |
| right angle at A | $AB^2+AC^2=BC^2$ |
| isosceles, rhombus | compare lengths |
| scalene | three different lengths |
| angle BAC | cosine rule with the 3 lengths |
In the parallelogram, **$vec(AB)=vec(DC)$**.

## Worked example
find: triangle in 3D, right angled isosceles, area

> A(1, 2, 3), B(3, 4, 4), C(2, 0, 5)
1. $vec(AB)=col(2,2,1)$ has length 3
2. $vec(AC)=col(1,-2,2)$ has length 3
3. $vec(BC)=col(-1,-4,1)$ has length $√18$
4. Pythagoras:
$$3^2+3^2=18=BC^2$$
so there is a **right angle at A**, and AB = AC: isosceles
5. Area: **$1/2×3×3=4.5$**
6. **D for a parallelogram ABCD:**
$$vec(d)=vec(a)+vec(c)-vec(b)=col(0,-2,4)$$
! Go round the letters in order: in ABCD, D is next to A and C.

## An angle
find: angle between two lines, cosine rule vectors, angle ABC

> AB = 3, AC = 5, BC = 7
$$cos(A)=(3^2+5^2-7^2)/(2×3×5)=-1/2$$
so A = **120°**.

## Two routes to one point
find: prove using vectors, intersection of two lines, compare coefficients, medians, OAB triangle with M midpoint

```fig 118
poly 30 104 80 14 200 104 30 104 blue
line 30 104 140 59 red thick
line 80 14 115 104 green thick
dot 103.3 74 4
text 18 106 "O" bold
text 80 6 "A" bold c
text 208 104 "B" bold
text 148 54 "M" bold
text 115 114 "N" bold c
text 87 63 "P" bold
text 240 24 "M: middle of AB"
text 240 42 "N: middle of OB"
text 240 66 "P is on both lines"
```
1. By M, a part s of OM:
$$vec(OP)=s(1/2*vec(a)+1/2*vec(b))$$
2. By A and N, a part t of AN:
$$vec(OP)=vec(a)+t(1/2*vec(b)-vec(a))$$
3. Compare **a**: $1/2*s=1-t$. Compare **b**: $1/2*s=1/2*t$.
4. So $t=2/3$ and $s=2/3$: **OP : PM = 2 : 1**
+ Say "a and b are not parallel, so compare them".

## Go on
[Vectors: Points A, B, C](solve:Vectors: Points A, B, C)
[Points: Parallel, Which Shape?](solve:Points: Parallel, Which Shape?)
[Triangles](note:E1)
