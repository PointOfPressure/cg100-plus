ref: aqa C10, edexcel FP2 3.1, mei Xm1
boards: aqa edexcel mei
option: edexcel FP2, mei Extra Pure
group: Matrices
find: mei Xm2 Xm6
find: eigenvalue eigenvector characteristic equation det(M - lambda I) = 0 invariant line direction eigen value vector lambda
find: find the eigenvalues and corresponding eigenvectors of the matrix, geometrical significance of eigenvectors

# Eigenvalues, Eigenvectors

If **Mv = λv** with v ≠ 0, v is an **eigenvector** and λ its **eigenvalue**. M only stretches v: the line through O along v is an invariant line, and lengths on it are × |λ|.

## Method
1. Solve the **characteristic equation** det(M − λI) = 0.
2. For each λ solve $(M-λI)*vec(v)=0$
3. Give one vector. Any multiple is right too, except 0.
$$det(M-λI)=0$$ learn
For 2 × 2: $λ^2-(a+d)*λ+det(M)=0$

## 2 × 2 example
$$M=[[3,1],[2,2]]$$
1. $λ^2-5λ+4=0$, so λ = 1 or 4
2. λ = 1: 2x + y = 0, so **$vec(v)=col(1,-2)$**
3. λ = 4: −x + y = 0, so **$vec(v)=col(1,1)$**

## 3 × 3 example
$$[[2,0,0],[1,2,1],[1,1,2]]$$
1. Expand along the top:
$$(2-λ)((2-λ)^2-1)=0$$
2. λ = 2, 1, 3
3. λ = 2: x + z = 0 and x + y = 0, so **$vec(v)=col(1,-1,-1)$**
4. λ = 1: x = 0 and y + z = 0, so **$vec(v)=col(0,1,-1)$**
5. λ = 3: x = 0 and −y + z = 0, so **$vec(v)=col(0,1,1)$**
+ Quick check: the eigenvalues add up to the diagonal's sum, and multiply to det M. Here 6 and 6.

## What they mean
find: geometrical significance of eigenvalue 1, eigenvalue -1, plane of invariant points

| λ | On the line along v |
|---|---|
| 1 | every point is **invariant** |
| −1 | points go to the other side of O, same distance |
| 0 | everything goes to O: M is singular |
| not real | no invariant line through O (such as a rotation) |

In 3D, a reflection has λ = 1, 1, −1; the vector for −1 is **normal to the mirror**. A rotation's axis is the vector for λ = 1.
! Giving v = 0 as an eigenvector.

## A repeated eigenvalue
find: repeated eigenvalue, full set of eigenvectors, plane of eigenvectors

It may have one eigenvector or two independent ones: see what (M − λI)v = 0 leaves free.
$$[[2,1,1],[1,2,1],[1,1,2]]$$
1. λ = 1, 1, 4
2. λ = 1: all three rows say x + y + z = 0. Two letters are free, so give **two** vectors: $col(1,-1,0)$ and $col(1,0,-1)$
3. λ = 4: $col(1,1,1)$

Meaning: every point of the **plane** x + y + z = 0 is invariant; along (1, 1, 1) lengths are × 4.
@ edexcel

## Complex, normalised
find: complex eigenvalues, unit eigenvector

A complex λ has a complex eigenvector; the conjugate goes with the conjugate. **Normalised** means length 1: divide v by |v|.
@ all

## Go on
[Work one out](solve:Further: Eigenvalues, M=UDU⁻¹)
[Diagonalise](note:C11)
