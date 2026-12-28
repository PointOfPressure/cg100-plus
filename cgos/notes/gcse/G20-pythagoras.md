ref: G20
group: G: Geometry and measures
find: pythagoras theorem right angled triangle hypotenuse missing side pythagorus
find: work out the length of AB, is the triangle right angled, diagonal of a rectangle, find the shorter side

# Pythagoras

$$a^2+b^2=c^2$$ given
c is the **hypotenuse**: the longest, opposite the right angle.
```fig 82
poly 30 72 130 72 30 12 fill:blue blue
line 30 64 38 64 38 72
text 22 42 "a" c bold
text 80 79 "b" c bold
text 88 34 "c" c bold red
text 170 24 "long side: add, root" red
text 170 48 "short side: take away, root"
```
- Long side of 5 and 12: $sqrt(25+144)$ = **13**
- Short side, 10 and 6: $sqrt(100-36)$ = **8**
! Adding when you want a short side. The answer must be shorter than c.

## Is there a right angle?
find: show that the triangle is right angled, not a right angled triangle

Work out both sides, compare.
> 7, 24, 25: $49+576=625=25^2$. **Yes**.
+ "$7^2+24^2=25^2$, so it is right-angled."

## Hidden right angles
find: isosceles triangle height, area of an isosceles triangle, distance between points

| Where | The triangle |
|---|---|
| isosceles | the height halves the base |
| rectangle | diagonal |
| two points | change in x, change in y |
| chord | radius, half the chord |
| ladder, ship | wall and ground, N and E |
> Isosceles, sides 13, 13, 10: height $sqrt(169-25)=12$, area **60**.

## With surds or x
find: exact length, form an equation using pythagoras

> Sides x, x + 1 and hypotenuse 5
1. $x^2+(x+1)^2=25$
2. $2x^2+2x-24=0$, so $x^2+x-12=0$
3. (x + 4)(x − 3) = 0, so **x = 3**

## Shapes on the three sides
find: semicircles on the sides of a right angled triangle, show that area A = area B + area C
> Semicircles on the sides a, b and c (the hypotenuse). Show that the big one equals the other two.
1. Areas: $(πa^2)/8*", "*(πb^2)/8*", "*(πc^2)/8$, because the radius is half the side
2. Add two: $(πa^2)/8+(πb^2)/8=(π(a^2+b^2))/8$
3. $a^2+b^2=c^2$, so this is **$(πc^2)/8$**, the big one.

## Go on
[Right-Angled Triangle](form:Right-Angled Triangle)
[Sin, cos, tan](note:G20b)
[In 3-D](note:G20c)
