ref: aqa DG10, edexcel FP2 1.4, ocr 8.03f, mei Xa5
group: Discrete: Groups, edexcel Groups, ocr Groups, mei Groups
option: Discrete, edexcel FP2, ocr Additional Pure, mei Extra Pure
find: subgroup proper trivial non-trivial Lagrange's theorem order of a subgroup divides generator aqa DG11 ocr 8.03k mei Xa6 lagrange
find: find all the proper non-trivial subgroups, explain why G has no subgroup of order, state with a reason the possible orders of the subgroups

# Subgroups, Lagrange

**Subgroup** of G: a subset that is itself a group under the **same** operation.
> **Lagrange's theorem:** the order of a subgroup of a finite group divides the order of the group.
Order 12: subgroups can only have order 1, 2, 3, 4, 6, 12.
Trivial :: the subgroup {e}
Proper :: any subgroup except G itself

## Say it for the mark
find: explain why there is no subgroup of order 3

"H would have order 3. 3 does not divide 8, so by Lagrange's theorem there is no such subgroup."
! Turning it round. 4 divides 12, but that alone doesn't prove that a subgroup of order 4 exists.
**The order of an element divides the order of the group too**, as ⟨a⟩ is a subgroup.
**Prime order p:** only {e} and G. So G is cyclic.

## Is it a subgroup?
find: show that H is a subgroup

H is not empty, and:
1. **closed:** a, b in H, then a ∗ b in H
2. **e** is in H
3. **inverses:** a in H, then $a^(-1)$ in H
Associative comes from G.
+ For a **finite** H closed (and not empty) is enough.

## Find them all
find: find all of the subgroups

1. Possible orders: the factors of |G|.
2. Order 2: {e, a} for each a with a² = e.
3. ⟨a⟩ for every element: all cyclic subgroups. Those of prime order are all of this kind.
4. Larger ones: put two elements together and close it.

**Example:** ×₇ on {1, 2, 3, 4, 5, 6}, order 6
3 → 3, 2, 6, 4, 5, 1: a generator.
| Order | Subgroup |
|---|---|
| 1 | {1} |
| 2 | {1, 6} = ⟨6⟩ |
| 3 | {1, 2, 4} = ⟨2⟩ |
| 6 | all: ⟨3⟩, and also ⟨5⟩ |

A cyclic group of order n has exactly **one** subgroup for each factor of n: as many as n has factors.
**Triangle's symmetries:** {e, r, r²} and three of order 2: {e, q}, {e, qr}, {e, qr²}.

## Infinite groups
The integers under + : the multiples of k are a subgroup for each k. Lagrange is only about finite groups.

## Go on
[A table](solve:Further: Groups, Cayley Table)
[Groups](note:DG7)
[Same structure?](note:DG12)
