ref: aqa DF1, edexcel D2 5.1, ocr 7.08a
boards: aqa edexcel ocr
group: Discrete: Game Theory, edexcel D2: Game Theory
option: Discrete, edexcel D2
find: ocr 7.08d
find: game theory zero-sum game pay-off matrix play-safe strategy stable solution saddle point value of the game dominated strategy dominance aqa DF2 DF3 DF4 ocr 7.08b 7.08c payoff
find: explain what is meant by a zero-sum game, show that the game does not have a stable solution, determine the play-safe strategy for each player

# Play-Safe Strategies

**Zero-sum:** what one player wins the other loses, so each pair of pay-offs adds up to 0. The matrix shows the **row** player's winnings.

| | B₁ | B₂ | B₃ | Row min |
|---|---|---|---|---|
| A₁ | 4 | **2** | 5 | **2** |
| A₂ | 1 | −1 | 3 | −1 |
| A₃ | 0 | 1 | 6 | 0 |
| Col max | 4 | **2** | 6 | |

> Row player: **largest row minimum**. Column player: **smallest column maximum**.
> **Stable** exactly when they are equal: that is the value of the game.
Here 2 = 2: stable, A plays A₁, B plays B₂, value 2 to A.

## Write it for the mark
find: prove that the game has a stable solution, show there is no stable solution

1. Write every row minimum and every column maximum.
2. max(row minima) = 2, min(column maxima) = 2.
3. "Equal, so there is a stable solution." Or "2 ≠ 3, so there is none."
! Taking the row maxima. Both players expect the worst.
! Value for B: it is **−2**.

Stable means: neither player gains by changing alone.
@ ocr
That is a **Nash equilibrium**: each strategy is the best answer to the other. In a game that isn't zero-sum: mark each player's best answers, a cell with both marks is one.
@ all

## Dominance
find: explain why strategy should never be played, reduce the matrix dominated

- **Row** out if another row is at least as good for A **in every column** (numbers ≥).
- **Column** out if another column is at least as good for B **in every row** (numbers **≤**).
A₁ dominates A₂: 4 > 1, 2 > −1, 5 > 3.
B₂ against B₃: 2 < 5, −1 < 3, 1 < 6: B₃ goes.
+ Compare **every** pair of numbers in your reason.
- For the column player small numbers are good.
After one is out look again: more may go.

## Write the matrix for the other player
find: pay-off matrix for the column player

Swap rows and columns **and** change all signs.

## If B is known to play safe
find: explain how to maximise pay-off when the opponent always plays the play-safe strategy

Look only at that column, take the largest number in it.

## Go on
[Work out a game](form:Zero-Sum Game)
[No stable solution](note:DF5)
