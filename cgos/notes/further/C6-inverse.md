ref: aqa C6, edexcel 3.6, ocr 4.03n, mei Pm11
group: Matrices
find: mei Pm12 Pm13 Pm14 Pm15
find: ocr 4.03o, ocr 4.03p, ocr 4.03q
find: how do I know if a matrix has an inverse, when does a matrix have no inverse
find: inverse matrix singular non-singular 2x2 3x3 minors cofactors transpose adjugate (AB)^-1 = B^-1 A^-1 solve matrix equation
find: find the inverse of the matrix, given that AB = C find B, reverse the transformation

# Inverse Matrices

$MM^(-1)=M^(-1)*M=I$. $M^(-1)$ undoes the transformation. It exists only if **det M ≠ 0** (M is non-singular).

$$[[a,b],[c,d]]^(-1)=1/(ad-bc)*[[d,-b],[-c,a]]$$ learn
Swap a and d, change the signs of b and c, divide by det.

## 3 × 3 by hand
find: steps to invert a 3x3 matrix, matrix of minors, cofactors, transpose

$$A=[[2,1,0],[1,3,1],[0,2,4]]$$
1. **Determinant:** 16
2. **Minors:** for each place cross out its row and column, take the 2 × 2 determinant.
$$[[10,4,2],[4,8,4],[1,2,5]]$$
3. **Signs** + − + / − + − / + − +:
$$[[10,-4,2],[-4,8,-4],[1,-2,5]]$$
4. **Transpose** (rows become columns) and divide by det:
$$A^(-1)=1/16*[[10,-4,1],[-4,8,-2],[2,-4,5]]$$
+ Check one row of A times one column of $A^(-1)$: 1 on the diagonal, 0 off it.
! Forgetting to transpose.

## Rules
find: inverse of a product, prove (AB)^-1 = B^-1 A^-1

$$(AB)^(-1)=B^(-1)A^(-1)$$ learn
**Proof:** multiply the two:
$$(AB)(B^(-1)A^(-1))=A(BB^(-1))A^(-1)$$
$$=AIA^(-1)$$
$$=AA^(-1)=I$$
The order turns round, like taking off shoes, then socks.

## Matrix equations
find: solve AX = B for X, pre-multiply post-multiply

| Equation | Multiply by A⁻¹ | X |
|---|---|---|
| AX = B | on the **left** | $A^(-1)*B$ |
| XA = B | on the **right** | $BA^(-1)$ |

## When AB = 0
find: find a non-zero matrix B such that AB = 0

If det A = 0 there are vectors v ≠ 0 with Av = 0. Make each column of B such a vector.
$$A=[[2,-1],[-4,2]]$$
2x − y = 0, so $vec(v)=col(1,2)$. So for example
$$B=[[1,3],[2,6]]$$
If det A ≠ 0, only B = 0 works: multiply by $A^(-1)$.

## Go on
[Work one out](solve:Further: Matrices)
[Three equations](note:C7)
