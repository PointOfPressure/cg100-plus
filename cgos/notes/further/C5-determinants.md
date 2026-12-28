ref: aqa C5, edexcel 3.5, ocr 4.03h, mei Pm7
group: Matrices
find: mei Pm8 Pm9 Pm10
find: ocr 4.03i, ocr 4.03j, ocr 4.03k, ocr 4.03l, ocr 4.03m
find: determinant det 2x2 3x3 area scale factor volume scale factor orientation reversed singular ad-bc determinent
find: find the area of the image, find the values of k for which the matrix is singular, minors expand along a row

# Determinants

det M is the **scale factor for area** (2 × 2) or **volume** (3 × 3). Negative: the shape is also turned over (orientation reversed). Zero: M is **singular**, it has no inverse.

$$det([[a,b],[c,d]])=ad-bc$$ learn

## 3 × 3
find: how to find the determinant of a 3x3 matrix by hand

Go along the top row: entry × the 2 × 2 determinant left when its row and column are crossed out, with signs **+ − +**.
$$det([[2,1,0],[1,3,1],[0,2,4]])$$
1. $2×(3×4-1×2)=20$
2. $-1×(1×4-1×0)=-4$
3. +0
4. Added: **det = 16**
+ Any row or column will do: choose one with zeros. The signs go + − + / − + − / + − +.

## Area and volume
find: area of image triangle, volume of image, transformation of unit square

New area = |det M| × old area.
A triangle of area 6 goes through a matrix with $det=-5/2$. Its area is $5/2×6=15$, and its corners go round the other way.

## Rules
find: det(AB), determinant of inverse, determinant of kA

| | |
|---|---|
| $det(AB)$ | $det(A)×det(B)$ |
| $det(M^(-1))$ | $1/det(M)$ |
| $det(kM)", 2 × 2"$ | $k^2*det(M)$ |
| $det(kM)", 3 × 3"$ | $k^3*det(M)$ |
| $det(M^n)$ | $(det(M))^n$ |

! Area scale factor −3. An area is positive: say 3, and that the orientation is reversed.

## Go on
[Work one out](solve:Further: Matrices)
@ aqa
[Factorise a determinant](note:C9)
@ all
[Inverses](note:C6)
