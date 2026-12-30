# REPORT memkeep: "Not enough memory" after a while

**Upstream's V210PARTERR is in, with three things of this fork's own. Run in the simulator and built for the calculator. Nothing of this has run on a real calculator. In CASIO's OS 02.20 in the
emulator the old failures are gone (Tests, below).**

## What was wrong

"Can't open Further Maths / Not enough memory" from Question, and "Memory ERROR" at de Moivre. A form of Further Maths needs three parts open at once (Solve a Question, Further Maths, the symbolic maths): 2.1 MB
of a 4 MB heap, each in one unbroken block. Other things were held in the same heap and nobody asked for them back:

| Held | KB on the calculator | Now |
|---|---|---|
| The screens kept for popups and Menu Animations, in a dark theme | up to 3 x 173 | upstream: given back, there again at HOME |
| Python's memory after a script, until another app opened | 1024 | upstream: given back; the Shell keeps its lines and starts anew |
| The variables of every part, at the first opening of any | 246 | upstream: a part's own, when it opens |
| The Background picture | 173 | given back; HOME reads it again when there is room |
| What a script drew | 144 | given back with the script's memory |
| Calculate's last 30 answers with their Working | up to about 490 (reckoned from the PC's 979) | about 275: no empty places |

And a part can lie in several blocks (upstream, `scatter`): 1.5 MB free in pieces used to be no room for 700 KB.

## The order in which memory is given back (`shut_one`, `cgos/src/parts.c`)

1. Parts and giac that nothing runs in, the one used least recently first.
2. The darkened screen behind popups (`theme_give`), then the animations' pictures (`anim_give`).
3. The Background picture (`back_give`). `back_again`, at HOME, only closes idle parts for it (`parts_spare_room`): it never costs a script its variables.
4. A finished script's memory with its drawing (`py_give`). Not one that waits at `input()`.

This is what there is of a garbage collector: C has no way to find memory nobody uses, so everything that is only nice to have says what it holds (`x_held`) and can give it back (`x_give`).
**Something new that keeps more than some 20 KB belongs in that list.**

## Is there a leak?

None was found. 689 key routes from HOME (one in every app, every Question topic, `crashhunt_routes.txt`) ran under LeakSanitizer: no block that nobody points to. The same routes over and over from HOME: what is held stops growing
once the lists that are meant to be kept are full. `memkeeptest` keeps ten of those: 70 times over may hold no more than 35 times.

## Tests

- `memkeeptest` (new, 11): the above, and the size of 30 answers with Working (731 KB on a PC, 1,142 before).
- `backpictest` (+4): the picture's memory taken in an app, the plain page there, the picture again at HOME.
- `partstest`, CASIO's OS 02.20 in the emulator on a Mac, this work at bad3352e with the two corrections below: 401 of 402, with three new cases of a Background picture (alone, after two subjects, after Python).
  The one that fails is the busy ring on HOME; this emulator shows it on CASIO's own HOME too.
- By hand in the same emulator, 9f588b78 (before) failed all three and bad3352e gave the answer, with no message and no restart: de Moivre with sin(5x) in OLED with Menu Animations; the same search
  after Python; the same after two subjects.
- Two mistakes in the tests came out of that run: `cfg()` in `v200animemu.py` put Background in the second part of CG100P.CFG, over its count, and it belongs in the third; `partstest`'s keys to the
  Documents part no longer reached it, and now go through Background in Display Settings.

## What can be noticed

After a shortage screens change without animation, and over a plain page, until HOME. Python says "* SHELL Initialized *" at the next line and variables set before are gone.
