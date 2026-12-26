# v200hometile: HOME's lit tile moves cleanly

The tile glides and stops. No bounce, no lines beside it, a list's end to its start without melting icons, and two settings for what was one.

- **The lines were seen in the simulator, not guessed, and are mended.** They had three causes (2 below). Whether the real screen shows anything
  else is for the calculator to say: **nothing here has run on a real one.**
- Tests: `v200hometiletest`, 115 checks, 20 to 30 seconds. It looks at every pixel of every step, in pictures put together by the
  calculator's own code. With the old behaviour HOME passes 3 of 16 checks, the lists 15 of 23, the lists' ends 1 of 15; now all pass.
- With the + off nothing moves and nothing changed.
- No branch in another repository. No notes came in the inbox. No change in `lib/`.

## A better path

**The simulator now draws a glide with the calculator's own code.** The steps' picture was put together in theme.c for the calculator and by a second,
simpler piece of code in the simulator. That is why the lines had never shown in a test. The calculator's part is now `cgos/src/animstep.c`, used by both.
theme.c and sim.c only send the finished picture.

## 1. The bounce

- **Was:** at the end of a glide HOME's tile rose two pixels and came back.
- **Now:** it is taken out, with everything only it needed. A move takes 5 steps where it took 10.
- **Others looked for:** the easing never passes its end, in any menu, popup or tab. The one thing left that goes back and forth is the short shake of an
  error's popup. It is part of that popup's opening and says "no", so it stays.
- **Checked:** in every glide on HOME, in lists, popups and cards, each step is nearer to its place than the last and none is past it.

![](../shots/v200hometile/1-bounce-Light.png)
![](../shots/v200hometile/1-bounce-FemboyDark.png)

## 2. The lines

1. **A key pressed while the tile was still gliding (seen, mended).** The step is sent in whole rows of the screen, and what is beside the tile was filled in
   from the last page. After a key cut the glide short, that was a page the screen never showed: pieces of a lit tile, 1 to 12 pixels high or wide, stood
   under and beside the tile, and stayed through the next glides. Now those rows are filled in from what the screen really shows.
   ![](../shots/v200hometile/2-lines-Light.png)
   ![](../shots/v200hometile/2-lines-FemboyDark.png)
2. **The bounce itself (seen, gone with it).** While it rose the tile was one pixel too wide, with a sliver at its left side and a nick in the corner. This one
   needed no quick keys: it is in the pictures of 1.
3. **HOME scrolling to its next row (seen, mended).** The round corners of the tile that comes in turned the lit colour: four small marks round it.
   ![](../shots/v200hometile/4-scroll-corners-FemboyDark.png)

Also: the last step of a glide has the soft corners of the finished tile now (8 to 12 pixels came a moment later).

**What only the real screen shows.** Worked out from the driver: a step is one picture, sent as one window, in step with the screen's refresh, and the
next one waits until the transfer is over. That was so before this job, so tearing or an unfinished transfer is not a likely cause. Only when there is no
memory for the step's picture does it go box by box, in several windows; the pixels are right then too (checked), but a tear is possible.

**Checked:** 12 tiles, every arrow at every millisecond; the three speeds; all 32 themes; Full Screen and not; a key at the 1st, 2nd, 3rd, 4th and 9th step;
a held arrow; no memory; HOME scrolling both ways. Recent (HOME pressed on HOME) is a popup: it is checked with the lists. A shortcut key opens its app at once,
nothing glides.

## 3. Lists, popups, tabs and cards

Equation, Distribution, Database, System, Display Settings, SETTINGS, CATALOG, TOOLS, HOME's Recent, Physics and Financial's cards are checked in the same way, tapped, and with a
key at the 1st and 2nd step. The full-width lists had fault 1 too, the popups a missing pixel at two corners of the last step. All pass now.

- **The lit tab** glided only when the bar's arrows at the far left and right stayed the same, so mostly not. Now it does whenever the lit tab changes
  places, and the arrow between two tabs leaves no wedge in it. When the bar itself moves on under the lit tab, nothing glides: the lit tab stays where it is.
  ![](../shots/v200hometile/6-tab.png)

## 4. From the last row to the first

- **Was:** a jump from one end to the other was a short blend of the two pages, so one row's icon melted into another's.
- **Now:** the new page is there at once, whole, with the lit row on it. The same for PGUP and PGDOWN, and for a list that fits its page.
- **Checked:** HOME, Equation, Distribution, Database, System, Display Settings, SETTINGS, CATALOG, TOOLS, Recent, Physics, Question and a setting's popup, both
  ways: each picture is the old page or the new one, or a row's glide or scroll. Also with a key in the middle and with a held arrow.

![](../shots/v200hometile/3-last-to-first-Light.png)
![](../shots/v200hometile/3-last-to-first-FemboyDark.png)

## 5. Two settings

System > Display Settings has **Opening Animations** (Off, Slide, Fade, Zoom, Push, CRT) and **Selector Animation** (On, Off). **Animation Speed** is for both
and shows while either is on.

![](../shots/v200hometile/5-display-settings.png)

- A switch's knob goes with Selector Animation. An answer coming in and a popup's tick go with Opening Animations. The typing cursor keeps its own setting.
- **After the update nothing looks different:** Menu Animations Off is both Off, a style is that style and Selector On. Tried with files of before, from
  each age of the settings file.
- "Opening Animations" leaves no room for its value at Casio's letter size, so its row shows only the arrow, as Backlight Level does. Its page has the tick.
- HOME's search finds both with "menu animations" and "animations". Battery Saver's message names the setting that was switched. A new
  CG100+ starts with Slide and On. Reset > Settings leaves both alone, as it did Menu Animations.
- **Languages:** the new words are in `cgos/tools/langlist.txt`. CG100+'s own words have no translations yet, in any of the five other languages, so these show
  in English there like the rest.
- **Checked:** all four combinations on HOME, a list, a list that scrolls, a popup, its rows, an app, a tab, a switch, an answer, BACK and a held arrow.

## Other tests that changed

- `opt1test`: nine recorded screens. Only the scroll bar's length differs (3 pixels wide), because there is one row more to find.
- `v200animtest`, `v200animalltest`, `v110mythemetest`, `v200dimtest`, `v200carettest`: the two names, one more row, no bounce, no blend at a list's end.
- The emulator suites' settings files counted the settings after the subjects wrongly; `onbcfg.settings()` is the one list now.
- `v1imptest` failed one check on `main` where giac isn't installed (GitHub): it never opened the page it looked for. Mended.
- `v200powertest`: one check began to measure while the end of a script was still being drawn (until 750 ms after the key, on `main` too), and 3 ms more
  or less decided it. It begins 200 ms later; the limit is the same.
- `costtest`: no key needs more than on `main` (the largest difference is 0.7 %, the sum is smaller).

## For the calculator

Four lines are in the maintainer's list: no bounce, no lines with quick arrows and when HOME scrolls, a list's last row to its first, the two settings after
the update.
