ref: aqa B9, edexcel 2.9
group: aqa B: Algebra and functions, edexcel 2 Algebra and functions
find: transformation transformations translation stretch reflection vector scale factor maps onto graph transform
find: describe fully the single transformation, describe a sequence of transformations, sketch y = 2f(x), sketch y = f(x+3), sketch y = f(2x)

# Transformations of Graphs

| Graph | What it does |
|---|---|
| f(x) + a | translation: **up** a |
| f(x + a) | translation: **left** a |
| a f(x) | stretch in y, scale factor a |
| f(ax) | stretch in x, **x divided by a** |
| −f(x) | reflection in the x-axis |
| f(−x) | reflection in the y-axis |
For f(ax) the scale factor is **$1/a$**.
**Outside** the bracket: y changes, as you expect. **Inside**: x changes, the **opposite** of what you expect.

## Try it
find: effect of a and b on the graph, slider

```fig 94
slider A 1 0.5 3 0.5 "a : stretch in y"
slider B 1 0.5 3 0.5 "b : inside, times x"
slider C 0 -3 3 1 "c : inside, plus"
slider D 0 -2 2 1 "d : outside, plus"
view 14 12 348 90 -6 6 -5 5
axes "x" "y"
plot sin(x) -6 6 grey dash
plot A*sin(B*x+C)+D -6 6 blue thick
```
Dashed: $y=sin(x)$. Blue: $y=a*sin(bx+c)+d$. OK goes to the next number, LEFT and RIGHT change it.

## Say it for the marks
find: describe the transformation that maps, words examiners accept

- **Translation** by the vector $col(-3,0)$, written as a column. Not "move", not "shift".
- **Stretch**, **scale factor** $1/2$, **parallel to the x-axis** (in the x-direction).
- **Reflection** in the **x-axis**.
+ A stretch needs three things: the word, the scale factor, the direction.
! A "stretch by 2 along x" is $f(x/2)$. f(2x) squashes it: scale factor **$1/2$**.

## Move a point
find: the point (4, -2) on y = f(x) find the coordinates on, minimum point after transformation

The point **(4, −2)** lies on y = f(x). On the new graph it is at:
| Graph | Point |
|---|---|
| f(x) + 5 | (4, 3) |
| f(x − 1) | (5, −2) |
| 3f(x) | (4, −6) |
| f(2x) | (2, −2) |
| −f(x) | (4, 2) |
| 2f(x + 1) − 3 | (3, −7) |

## Two or more, in order
find: sequence of two transformations, order of transformations matters, combined transformations

- Outside: **times first, then plus**. 2f(x) + 3: stretch by 2 in y, then up 3.
- Inside, f(ax + b): **translate by −b first, then stretch by** $1/a$. f(2x + 6): left 6, then stretch by $1/2$ in x.
- Or take the factor out: f(2(x + 3)): stretch by $1/2$ in x, then left 3. The same graph.
- An inside change and an outside change can go in either order.
! Changing the order of a stretch and a translation in the **same** direction gives a different graph.

## Go on
[Transformations of a Graph](solve:Transformations of a Graph)
[Search: transformation](search:transformation)
