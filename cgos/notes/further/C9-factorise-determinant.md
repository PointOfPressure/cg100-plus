ref: C9
boards: aqa
group: Matrices
find: factorise determinant row operations column operations factor theorem subtract columns common factor express as a product of linear factors
find: use row and column operations to factorise fully, show that (a-b) is a factor

# Factorise a Determinant

Subtract one row or column from another until it has a **common factor**, take the factor out, and repeat. Don't expand first.

## What changes the value
find: effect of row operations on the determinant

| Do | det |
|---|---|
| add a multiple of one row to another | the same |
| swap two rows | × −1 |
| take a factor k out of one row | k × the new one |
| two equal rows | 0 |

All of it works for columns as well.

## Worked example
Factorise Δ:
$$det([[1,1,1],[a,b,c],[bc,ca,ab]])$$
1. New C2 is C2 − C1, new C3 is C3 − C1. With $b-a=p$ and $c-a=q$:
$$det([[1,0,0],[a,p,q],[bc,-cp,-bq]])$$
2. Take p out of C2 and q out of C3:
$$(b-a)(c-a)*det([[1,0,0],[a,1,1],[bc,-c,-b]])$$
3. Expand along the top row: −b + c
4. Together:
$$Δ=(b-a)(c-a)(c-b)$$
**$$=(a-b)(b-c)(c-a)$$**
+ Make two zeros in a row or column, then expand along it.
+ Write the operation beside each step: C2 − C1.

## Check it
Put in numbers: a = 1, b = 2, c = 3. The answer gives $(-1)(-1)(2)=2$, and so does the determinant.
+ Degree: here every term has degree 3, so there are three linear factors.
+ If a = b makes two columns equal, (a − b) is a factor: that is the factor theorem.
! Changing two rows with each other in one step (R1 − R2 and R2 − R1 together). That gives 0 for nothing.

## Go on
[Work one out](solve:Further: Factorise a Determinant)
[Determinants](note:C5)
