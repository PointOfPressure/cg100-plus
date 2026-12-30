# Fixes of 30 December: the see-through bar, Geometry, the ring on HOME

Found by going through every emulator test that was red after the last merge. Measured with CASIO's OS 02.20 in the emulator. Not run on a real calculator.

## The see-through top bar was mixed again for every frame

`bar_in()` (src/topbar.c) mixed all 23 rows for each frame and for each turn of the busy ring: about 4 ms a time. The mix is kept now. Only
the pixels that changed since the last frame are mixed again, and a small box that is sent (the ring) touches only its own columns.

| | before | now | Solid bar |
|---|---|---|---|
| Python in `sleep()`, ms awake a second | 20.6 | 5.9 | 4.0 |
| Python waiting in `getkey()` | 31.7 | 17.4 | 15.5 |
| RIGHT on HOME, first pixel | 7.2 ms | 3.5 ms | 2.6 ms |
| PLUS in Calculate | 11.8 ms | 8.3 ms | 7.0 ms |
| UP in Statistics | 11.6 ms | 7.8 ms | 6.9 ms |

It keeps 18 KB more on the heap while a see-through bar is used. Without that room it mixes everything each time, as before.
`SIM_BARMIX=1` prints for each frame how many pixels were mixed and whether what is kept is what a fresh mix gives; topbartest walks five apps with it.

## Geometry sent a wide strip every second

The blinking point is found by comparing the screen with a new drawing of it. The battery's icon is put into the frame as it is sent, so the new
drawing did not have it, and the box went from the icon to the point: 12,700 pixels a second for 225. Idle there: 9.1 ms awake a second before, 0.9 now.

## The busy ring stayed on HOME

The power-off's picture is made ahead, in a quiet moment, and reads the owner's name from a file (CG100P.USR). With no theme that read showed CASIO's
own hourglass, and nothing was drawn after it. These reads are quiet now. On a see-through bar CG100+ draws its own ring for a file being written:
CASIO's is a black box there.

## A new text size in a long text file

Every letter in the large size was looked at row by row each time a line was measured. Its width is kept now (512 bytes). PLUS in My files' text page:
277 ms, before 587.

## Tests that were wrong

- critpythonemutest, "a big file": AC ends the script at once, then the 200,000 letters it had written are saved (1.5 s). The test asked for 1.2 s in all.
- v200animtest: a frame that was being drawn when the key went up may come up to 25 ms later.
- partstest: "no busy ring" counted every pixel that wasn't black; the tinted bar isn't.

## Still red, on purpose or not to be told here

- Reference pictures of v101filestest, gcseboardtest, ux2test and ux9test differ where our screens were changed (E-CON5's icon, "My Files", TOOLS'
  rows, the length of the Question list). Looked at one by one; they need recording again with the OS image.
- The light's level and USB screens: the emulator doesn't have them.
- v103perftest: 47 of 90, it was 15 of 82 (upstream b096f4654 in the same emulator: 87 of 93; this code with the bar set to Solid: 69 of 90). What is
  left is what we show: a page is drawn on under the see-through bar (a moved graph is there after 66 ms, the part under the bar 0.1 s later), the
  Question list's pictures (22 ms a key), Database and Table (4 to 5 ms a key).

## The emulator's sets on this code

partstest 550 of 550 (before: 542), v200powertest 150 of 182 (the 32 left all read the light), critpythonemutest 87 of 88 (the last one ends in CASIO's
own first-start page, upstream too), v200animtest 308 of 314 (the 6 need the giac build). They ran before the text size change.
