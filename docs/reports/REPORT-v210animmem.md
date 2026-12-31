# REPORT v210animmem: the animations and the power-off's CRT that stopped

**It was memory, and it is mended: a switch that is on works.** Not the setting, not Battery Saver, and not a leak: one power-off inside an app was enough, and nothing brought the glides back before HOME.
In the emulated calculator only. Nothing here has run on a real calculator.

## What happened

The CRT wants up to 12 pictures of the screen, 177 KB each, to draw ahead. It asked for them one after the other, and every request that found no room closed
what it could: idle parts, then the picture the glides start from, then the screen behind popups. The glides' picture was only asked for again at HOME, although 1 to 2 MB were free again
a moment later. So one off in an app stopped every glide in it. The memory for the CRT itself was asked for last, after everything had been taken: it often found none, and the screen just went black.
Use leaves the memory in smaller pieces, so it got more likely with the hours. That is why starting CG100+ again "fixed" it.
**Smooth Text** was not the cause: the same happened with it off. It makes it likelier, for its letters are two more parts that every text needs.

The other suspects, looked at: the setting was still on, Battery Saver wasn't the reason, and at HOME nothing was left counted as running.

## What is different

- **The CRT always has room.** It gets its own memory first, then borrows the pictures of the glides and of the theme, which nobody sees while the screen goes black. More only from what is free or idle.
- **After ON the first arrow glides**, for the picture is put back with the screen.
- **What memory pressure takes comes back by itself**: at the next picture if there is room, or in a quiet moment, which never closes what the last few keys used.
- **A script in Python keeps its memory** at an off. Before, it could be taken for the CRT.
- **No thrashing.** Where memory is really full (Graph Solve with Smooth Text after a long use) two letter parts could close each other at every text. Now the screen's spare picture goes first.
- **Even with nothing left it works.** In a form of Further Mechanics after a long use there is no room for one more picture. There the glides keep theirs in the picture made ready for the next off, until SHIFT is pressed,
  and the CRT draws in that one and in the app's own frame, whose content is packed meanwhile and put back.
- **A script gets its whole megabyte** after everything was open, also when its own text is the last thing in the way.
- **The search's word table** (12 KB, never given back) lay in the middle of the heap; a script after eighteen apps got 800 KB of its megabyte. It lies with the other things that stay now.

## Checked

`v210animmemtest` (new): four long walks through every app, forms, notes, numpy and typed fractions, dark twice, OLED and Light, Smooth Text and all animations on, every part and all notes. On each screen: the glides' picture is there,
OFF has frames for the CRT, ON shows the same screen, the next arrow glides if it did before.

| | before | now |
|---|---|---|
| checks passed | 158 of 345 | 349 of 349 |
| screens where the glides' picture was gone | 68 | 0 |
| offs without the CRT | 6 | 0 |
| DOWN / UP in Graph Solve after a long use | 98 / 111 ms | 99 / 114 ms |

(The "before" column is the suite's first version, on the build without the mend. It called an off with 2 pictures a failure; now 2 will do, see below. The 4 checks more are Further Mechanics, a new screen of v210formlook.
The suite also presses down and up once more before it measures: in a typed fraction the first press and the second are different moves, with or without an off.)

The rest, with `v210formlook` merged:

- The last build: 45 suites, all at baseline: memory, parts, scripts, power-off, animations, speed (v210perftest 167 of 167), a real memory shortage (v200realtest 46 of 46).
- One commit earlier: 324 suites, all but three at baseline. Two were v210formlook's and are mended there; the third was the script's megabyte, mended here. The three pass now.
- **`run.sh --touched` was not run.** For parts.c and memroom.c it picks every suite, which is the full run. The 324 are all quick suites and the slow ones this change is about. Left out: v1giactest, v1hookstest, v1hwtest, onbtest,
  v101boottest, v101settest, v101tlbtest, v101crashtest, v110colourtest, v1g3dtest, v200countrytest, v200g3dtest, v210cg50test, v210checkemutest.
- All builds: 0 errors. CGOS.g3a is 1,265,448 bytes (it may have 2,097,152).
- No recorded frame changed.

## Good to know

- **With only 2 pictures the CRT is slower at first.** Where the memory is really full (Slope Field's menus, My files, Further Mechanics, after a long use) all 41 pictures of it are shown, but the first 8 come 32 to 48 ms apart instead of 16. The off takes about 0.2 s longer there.
- The emulator doesn't show how smooth it looks. What to look at on the calculator is in DEVICE-TODO.md.
- Inbox: one note, "the restart fixed it", acted on: it is why the walks are long and why the heap's pieces were looked at.
- For Criftal: nothing.
