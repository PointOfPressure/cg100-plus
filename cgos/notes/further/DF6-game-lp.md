ref: aqa DF6, edexcel D2 5.4, ocr 7.08f
boards: aqa edexcel ocr
group: Discrete: Game Theory, edexcel D2: Game Theory
option: Discrete, edexcel D2
find: game as a linear programming problem higher order game simplex 3 by 3 game add a constant positive value
find: formulate the game as a linear programming problem, explain why a constant is added to each element

# Games as Linear Programs

For 3 or more strategies on each side (after dominance).
**Example:** A's pay-offs
| | B₁ | B₂ | B₃ |
|---|---|---|---|
| A₁ (p₁) | 2 | −1 | 0 |
| A₂ (p₂) | −2 | 1 | 1 |
| A₃ (p₃) | 1 | 0 | −1 |

## Method
1. **Make every number positive:** add the same number, here **3**. The value goes up by 3, the best strategy stays.
2. V = value of the new game. B can pick any column, so V is at most each expected pay-off.
3. Write it out:
Maximise P = V, with
$V≤5p_1+p_2+4p_3$
$V≤2p_1+4p_2+3p_3$
$V≤3p_1+4p_2+2p_3$
$p_1+p_2+p_3≤1$
V, p₁, p₂, p₃ ≥ 0
+ Why add 3: the simplex algorithm needs V ≥ 0, and with only positive pay-offs the value is positive.
+ Why ≤ 1 and not = 1: the simplex needs ≤. At the best point the sum **is** 1, as larger probabilities raise V.

## Into the tableau
find: initial simplex tableau for a game slack variables

Bring all to the left and add slack variables:
$V-5p_1-p_2-4p_3+r=0$
$V-2p_1-4p_2-3p_3+s=0$
$V-3p_1-4p_2-2p_3+t=0$
$p_1+p_2+p_3+u=1$
P − V = 0
First pivot column: V. Rows with value 0 have ratio 0.

## At the end
1. Read p₁, p₂, p₃. A column that isn't basic means 0.
2. **Take the constant off:** value = V − 3.
Here p₁ = 0.3, p₂ = 0.4, p₃ = 0.3, V = 3.1, value **0.1**.
! Forgetting to take it off.
+ Check: $5(0.3)+0.4+4(0.3)=3.1$, and the same for the other columns.

## Go on
[Do it](form:Game as LP, Simplex)
[Simplex](note:DD3)
[2 strategies: draw it](note:DF5)
