ref: P8
group: P: Probability
find: tree diagram independent events dependent without replacement and or probability rules at least one combined events counters picked
find: work out the probability that both, exactly one, at least one, without replacement, two counters are taken at random, show that n^2 - n - 90 = 0

# Tree Diagrams

**Along** the branches: ×. **Different** routes: +.
> 5 red and 3 blue counters. Two are taken, **not put back**.

```fig 128
line 14 64 90 30 thick
line 14 64 90 98 thick
line 106 30 190 12
line 106 30 190 48
line 106 98 190 80
line 106 98 190 116
text 98 30 "R" c bold red
text 98 98 "B" c bold blue
text 198 12 "R" c bold red
text 198 48 "B" c bold blue
text 198 80 "R" c bold red
text 198 116 "B" c bold blue
text 44 36 "5/8" c
text 44 94 "3/8" c
text 146 10 "4/7" c
text 146 49 "3/7" c
text 146 78 "5/7" c
text 146 117 "2/7" c
text 212 12 "5/8 × 4/7 = 20/56"
text 212 48 "5/8 × 3/7 = 15/56" green
text 212 80 "3/8 × 5/7 = 15/56" green
text 212 116 "3/8 × 2/7 = 6/56"
```
One of each: $15/56+15/56=30/56$ = **$15/28$**. The branches from one point add up to 1.
+ The changed bottom number, 7, is a mark.
! $5/8×5/8$. Without replacement the second one is out of 7.

## Which way?
find: and rule, or rule, multiply or add

| Words | Do |
|---|---|
| both, and, then | × |
| either ... or (separate routes) | + |
| **at least one** | **1 − P(none)** |
| exactly one | two routes, added |
> At least one red: $1-6/56=50/56$ = **$25/28$**

## Independent
find: show that the events are independent, assumption

Independent: P(A and B) = P(A) × P(B). The second branches are the same in both halves.
+ "Assumption: the events are independent" (one does not change the other).

## An unknown branch
find: probability of passing only one of the two tests, work out the probability of passing the second
> P(A) = 0.6. A and B are independent, P(only one happens) = 0.44. Find P(B) = p.
1. A and not B, or not A and B: 0.6(1 − p) + 0.4p = 0.44
2. 0.6 − 0.2p = 0.44
3. **p = 0.8**

## Three picks
find: three cards taken at random, the sum is even, odd and even numbers
List the routes, count the **orders**.
> Cards 1 to 7, three are taken. P(the sum is even)?
1. 4 odd, 3 even. Even sum: E E E, or two odd and one even
2. E E E: $3/7×2/6×1/5=6/210$
3. O O E: $4/7×3/6×3/5=36/210$, in 3 orders: $108/210$
4. Add: $114/210$ = **$19/35$**

## Unknown number: an equation
find: there are n counters in a bag, show that n^2, probability both are red is 1/3

> n counters, 6 are red. Two taken without replacement: P(both red) = $1/3$. Show that $n^2-n-90=0$.
1. $6/n×5/(n-1)=1/3$
2. 30 × 3 = n(n − 1)
3. $90=n^2-n$, so **$n^2-n-90=0$**
4. (n − 10)(n + 9) = 0, so n is **10** (not −9)

## Go on
[Tree Diagram](form:Tree Diagram)
[Picking Counters](form:Picking Counters)
[Given that](note:P9)
