ref: P6
group: P: Probability
find: venn diagram set notation union intersection complement universal set element of A' sets P(A or B)
find: complete the Venn diagram, write down the numbers in the set, shade the region, a person is chosen at random find the probability that they

# Venn Diagrams and Sets

| Sign | Means |
|---|---|
| A ∩ B | in **both** (and) |
| A ∪ B | in A **or** B or both |
| A′ | **not** in A |
| ξ | everything (the box) |
| 5 ∈ A | 5 is a member of A |
| { } | the list of members |

```fig 92
step 1
box 8 6 100 62
circle 44 37 22
circle 70 37 22
curve 57 20 64 28 66 37 64 46 57 54 50 46 48 37 50 28 57 20 full:blue blue thick
text 58 78 "A ∩ B" c bold
box 130 6 100 62
circle 166 37 22 fill:blue
circle 192 37 22 fill:blue
circle 166 37 22
text 180 78 "A ∪ B" c bold
box 252 6 100 62 fill:blue
circle 288 37 22 full:white
circle 314 37 22
text 302 78 "A′" c bold
```

## Fill one in
find: how many like both, start with the middle

**Start in the middle**, then take away.
> 40 people: 22 play tennis, 17 golf, 9 both.

```fig 96
box 20 4 190 86
circle 90 48 36 blue
circle 140 48 36 red
text 40 14 "T 22" blue bold
text 178 14 "G 17" red bold
text 76 48 "13" c bold
text 115 48 "9" c bold
text 154 48 "8" c bold
text 196 80 "10" c bold
text 226 24 "22 − 9 = 13" blue
text 226 44 "17 − 9 = 8" red
text 226 64 "40 − 30 = 10 outside"
```
! 22 in the left part. The 9 are part of the 22.
Both not known: 22 + 17 − (number in at least one).

## Probabilities
- $P(T∩G)=9/40$, $P(T∪G)=30/40$
- P(T, given G) = $9/17$
$$P(A∪B)=P(A)+P(B)-P(A∩B)$$ given

## Three circles
find: venn diagram with 3 circles

All three first, then each pair (take away the middle), then each single one, then outside.

## Go on
[Venn Diagram](form:Venn Diagram)
[Given that](note:P9)
[HCF and LCM](note:N4)
