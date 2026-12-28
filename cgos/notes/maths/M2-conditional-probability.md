ref: aqa M2, edexcel S3.2
group: aqa M: Probability, edexcel S3 Probability
find: conditional probability given that tree diagram two way table venn diagram P(A|B) without replacement false positive bayes
find: given that it is late find the probability that, two are chosen at random, at least one, probability that both are the same colour

# Conditional Probability

$$P(A|B)=(P(A∩B))/(P(B))$$ learn
"**Given** B": only B counts now, so divide by $P(B)$.
$$P(A∩B)=P(A)*P(B|A)$$ given
Independent means $P(A|B)=P(A)$.

```fig 130
line 16 64 90 30
line 16 64 90 100
line 118 30 200 12
line 118 30 200 48
line 118 100 200 84
line 118 100 200 118
text 104 30 "ill" c bold
text 104 100 "well" c bold
text 208 12 "+"
text 208 48 "−"
text 208 84 "+"
text 208 118 "−"
text 44 36 "0.02" c
text 44 92 "0.98" c
text 156 12 "0.95" c
text 156 48 "0.05" c
text 156 82 "0.04" c
text 156 118 "0.96" c
text 226 12 "0.02 × 0.95 = 0.019" red
text 226 84 "0.98 × 0.04 = 0.0392" red
```
**Along** the branches multiply, **between** the ends add. Each fork adds up to 1.

## Backwards through a tree
find: positive test probability ill given positive, false positive, reverse conditional

> 2% are ill. The test is + for 95% of the ill and 4% of the well. Find $P("ill"|"+")$.
1. All the +: $P("+")=0.019+0.0392=0.0582$
2. Ill and +: $P("ill"∩"+")=0.019$
3. Divide:
**$$P("ill"|"+")=0.019/0.0582=0.326$$**
! $P("ill"|"+")$ is not $P("+"|"ill")=0.95$.

## From a Venn diagram
find: given not B, P(A' | B'), complement, conditional from venn

Only the **given** region counts. For "given not B": only A ÷ everything outside B.
$$P(A|B')=(P(A∩B'))/(P(B'))$$
With only A 0.2, both 0.2, only B 0.3, outside 0.3:
**$$P(A|B')=0.2/(0.2+0.3)=0.4$$**

## Two-way table
find: two way table given that, row total column total

| | Car | No car | Total |
|---|---|---|---|
| Girls | 18 | 12 | 30 |
| Boys | 22 | 8 | 30 |
| Total | 40 | 20 | 60 |
**$$P("girl"|"car")=18/40=0.45$$**
**$$P("car"|"girl")=18/30=0.6$$**
The number after "given" is the total of its row or column.

## Pick two, no replacement
find: without replacement, both red, one of each colour, at least one

> 5 red and 3 blue, take 2
- Both red: **$5/8×4/7=5/14$**
- One of each: **$5/8×3/7+3/8×5/7=15/28$**. Two orders!
- **At least one** blue: **$1-P("none")=1-5/14=9/14$**

## Go on
[Conditional Probability](solve:Conditional Probability)
[Two-Way Table: Probability](solve:Two-Way Table: Probability)
[Picked at Random: Two or More](solve:Picked at Random: Two or More)
