ref: aqa DB3, edexcel D1 3.1, ocr 7.04e
boards: aqa edexcel ocr
group: Discrete: Networks, edexcel D1: Route Inspection, TSP
option: Discrete, edexcel D1
find: route inspection problem Chinese postman problem odd vertices pairing repeat edges shortest route along every edge gritting inspect
find: find the length of an optimal route that uses each road at least once and returns to the start

# Route Inspection

Go along **every edge** and come back. Every odd vertex must be made even by **repeating** paths.
> Length = all edges + the cheapest way to pair the odd vertices

## Method
1. Find the **odd** vertices.
2. List every way to put them in pairs.
3. For each pair take the **shortest path** (it may go over other vertices).
4. Take the smallest total. Add it to the sum of all edges.

## Worked example
```fig 100
size 10
node A 60 18
node B 220 18
node C 220 84
node D 60 84
edge A B "5"
edge B C "6"
edge C D "4"
edge D A "7"
edge A C "8"
text 250 30 "BD = 9 is a"
text 250 46 "road round"
text 250 62 "the outside"
nodes
```
All edges: 5 + 6 + 4 + 7 + 8 + 9 = 39. All four vertices are odd.
| Pairs | Length |
|---|---|
| AB + CD | 5 + 4 = **9** |
| AC + BD | 8 + 9 = 17 |
| AD + BC | 7 + 6 = 13 |

Repeat AB and CD: 39 + 9 = **48**
+ Show **all three** pairings: they carry marks. Six odd vertices would have 15.

## Start and end can differ
find: route starts and finishes at different vertices

Then two odd vertices may stay odd: repeat only **one** pair. Choose the pair with the shortest path: CD = 4. Start at A, end at B: 39 + 4 = **43**.

## How often through a vertex?
A closed route passes a vertex with (final) degree d exactly $d/2$ times.

## Go on
[Do one](form:Route Inspection)
[Why odd ones matter](note:DA2)
