ref: G25b
group: G: Geometry and measures
find: vector proof prove straight line collinear parallel ratio geometric proof with vectors
find: show that OXY is a straight line, prove that MN is parallel to AB, find the ratio AX : XB, is ABC a straight line

# Vector Proof

**Straight line P, Q, R**: show that PQ and QR are multiples of the same vector, **and** they share the point Q.
+ "PR = 3PQ, so parallel; both go through P, so P, Q, R is a straight line."
! Showing parallel and stopping. The common point is a mark.

## Worked example: parallel
find: midpoints of two sides of a triangle

> OA = a, OB = b. M and N are the midpoints of OA and OB. Prove that MN is parallel to AB.
1. AB = b − a
2. $MN=-1/2*a+1/2*b=1/2*(b-a)$
3. $MN=1/2*AB$, so MN is **parallel** to AB and half as long.

## Worked example: straight line
find: show that O, P and Q lie on a straight line

```fig 110
line 30 96 130 96 thick blue
line 30 96 80 12 thick red
line 80 12 130 96
line 30 96 113 68 green thick
dot 113 68 4 green
text 125 64 "P" c bold green
text 20 100 "O" c bold
text 140 102 "A" c bold
text 80 4 "B" c bold
text 78 105 "a" c blue bold
text 46 50 "b" c red bold
text 180 24 "OA = a, OB = b"
text 180 44 "P on AB, AP : PB = 1 : 2"
text 180 64 "OQ = 2a + b"
```
1. $OP=a+1/3*(b-a)=2/3*a+1/3*b$
2. $=1/3*(2a+b)$
3. OQ = 2a + b = 3 × OP
4. OP and OQ are parallel and share O, so **O, P, Q is a straight line**.
OP : PQ = 1 : 2.

## Find where lines cross
find: find the value of k, OX = k OP, ratio

Write the vector in **two** ways; the numbers of a must match, and the numbers of b.
> X is on OP: $OX=k(2/3*a+1/3*b)$. X is also on the line from B to the midpoint of OA: $OX=b+m(1/2*a-b)$.
1. a: $(2k)/3=m/2$. b: $k/3=1-m$
2. $m=(4k)/3$, so $k/3=1-(4k)/3$
3. **$k=3/5$**, $m=4/5$

## Set out the answer
1. A route for each vector, in letters first: MN = MO + ON
2. Then a and b, brackets out, collect
3. Take out the factor
4. A sentence

## Go on
[Vectors in a and b](form:Vectors in a and b)
[Vectors](note:G25)
