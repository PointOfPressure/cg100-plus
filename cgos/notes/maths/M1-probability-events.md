ref: aqa M1, edexcel S3.1
group: aqa M: Probability, edexcel S3 Probability
find: probability venn diagram mutually exclusive independent events union intersection complement set notation addition rule exhaustive
find: show that A and B are independent, find P(A or B), find P(A' and B), are the events mutually exclusive

# Probability: Events

```fig 112
box 6 10 104 68
circle 44 44 24 fill:teal
circle 72 44 24 fill:teal
circle 44 44 24
circle 72 44 24
box 126 10 104 68
circle 164 44 24
circle 192 44 24
shape 178 25 184.5 32 188 44 184.5 56 178 63 171.5 56 168 44 171.5 32 fill:teal
box 246 10 104 68 fill:teal
circle 296 44 24 full:white
circle 296 44 24
text 34 44 "A" c bold
text 82 44 "B" c bold
text 152 44 "A" c bold
text 204 44 "B" c bold
text 296 44 "A" c bold
text 58 88 "A ∪ B" c bold
text 178 88 "A ∩ B" c bold
text 298 88 "A'" c bold
text 58 103 "A or B or both" c
text 178 103 "both" c
text 298 103 "not A" c
```
$$P(A∪B)=P(A)+P(B)-P(A∩B)$$ given
$P(A')=1-P(A)$. All chances add up to 1.

## Exclusive or independent?
find: mutually exclusive, independent, difference, how to show, test for independence

| | Means | Test |
|---|---|---|
| **Mutually exclusive** | can't both happen | $P(A∩B)=0$ |
| **Independent** | one doesn't affect the other | $P(A∩B)=P(A)×P(B)$ |
> $P(A)=0.4$, $P(B)=0.5$, $P(A∪B)=0.7$. Independent?
1. $P(A∩B)=0.4+0.5-0.7=0.2$
2. $P(A)×P(B)=0.4×0.5=0.2$
3. Equal, so **independent**.
+ Write both numbers, say if they are equal, then the word.
! Independent is not the same as exclusive. Two exclusive events (with chances above 0) are never independent.

## Fill a Venn diagram
find: complete the venn diagram, only A, neither, three sets

Start **in the middle** and work outwards. Only A is $P(A)-P(A∩B)$. Last: outside = 1 − everything else.
Above: middle 0.2, only A 0.2, only B 0.3, outside 0.3.
With three sets: the middle first, then the parts where two overlap, then each alone. "Exclusive" sets don't overlap: a 0 there.
$P(A'∩B)$ is "B but not A": 0.3. $P(A'∩B')$ is "neither": 0.3.

## Go on
[Conditional Probability](solve:Conditional Probability)
[Venn Diagram: Three Sets](solve:Venn Diagram: Three Sets)
[Conditional probability](note:M2)
