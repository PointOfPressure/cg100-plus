# v200onb: the welcome tour ends with the new settings, and CG100+ Help is a setting

- **Nothing here has run on a real calculator.** It was looked at in the simulator, and the calculator's build in the emulator.
- The tour's last page is five groups of settings. OK on every page still gets through it.
- CG100+ Help is off unless switched on, also for people who update.
- Somebody who saw the tour before gets the settings page alone, once.
- **Start in CG100+ is On for a new CG100+.** That came as a note while this job ran. It works from the first start on, also when the tour is skipped.
- One picture went to the private channel before landing. No answer was waited for. No branch in another repository. No change in `lib/`.

![](../shots/v200onb/groups-light.png)

## 1. CG100+ Help is a setting, off

- **Was:** a row in the TOOLS of Calculate and HOME, a row in System, and SHIFT TOOLS, whether wanted or not. It was one long page.
- **Now:** System > CG100+ > CG100+ Help, Off. Off, those rows are gone and SHIFT TOOLS does nothing; the tour doesn't mention it either. HOME's search finds the switch by "help" or "manual".
- **On:** the rows and the key are back, and Help is a list of 13 parts. OK opens one, LEFT and RIGHT go to its neighbours, BACK is the list. The texts are shorter, and those that were no longer true are mended.
- The Catalog's own help about a command stays, whatever the switch says.

![](../shots/v200onb/help.png)

Above: TOOLS without and with it, the list, two parts, the list in Dark.

## 2. The end of the tour

Two layouts were built and compared:

| | five pages, one a group | one page of groups (chosen) |
|---|---|---|
| Pages in the tour | 11 or 12 | 6 or 7, as before |
| Presses of OK to get through | one more for each group | as before |
| What it feels like | five pages of questions before the calculator can be used | a list to look into, or not |

![](../shots/v200onb/tried-five-pages.png)

*The one not taken: five pages.*

- Start is lit first. HOME is Start from any group; BACK or LEFT goes back to the groups with the same one lit.
- One line says it all: "Change what you like, now or in System".
- The rows are System's own: the same table, values and saving. Each belongs to one group.
- The line under the rows is an example where that is possible. For Smooth Text, Large Text, Menu Numbers, Colour-blind Safe and Graph Lines it is drawn with the setting; the Cursor group has a line with the cursor in it.

![](../shots/v200onb/live.png)
![](../shots/v200onb/groups-dark.png)

| Group | Settings |
|---|---|
| Look | Theme, Full Screen, Power-off, Start-up, Behind Menus |
| Movement | Opening Animations, Selector Animation, Animation Speed (while one of them is on) |
| Cursor | Smooth Cursor, Blink, Shape |
| Typing and Reading | Key Repeat, Menu Numbers, Smooth Text, Large Text, Colour-blind Safe |
| Extras | Question on HOME, CG100+ Help, Graph Lines, Power Mode, Start in CG100+ |

Different from the plan: Behind Menus is in Look. Full Screen, Power Mode and Start in CG100+ were on the old last page and moved into the groups. Text Size has no row: [+] and [-] change it on
Smooth Text, as on the pages it is for.

**Not in the tour, because:** My Subjects has its own page. Power-off's Effect is on the page its row opens. Level shows only once it does something. The battery warning shouldn't be
switched off on the first day. How Calculate writes answers (Exact ln and e, Error Reasons and so on) is in Calculate's Settings, where it matters. Casio's own settings are where they were.
`v200onbtest` has this list, and fails when a new setting is neither in the tour nor in it.

## 3. People who update

- Tour seen in 1.0, subjects not asked yet: "What do you study?" at the first start, the settings at the next. Never two at once.
- Tour seen, subjects answered: "New in CG100+ 2.0.0", the same groups, with Done in place of Start.
- BACK leaves at once and everything stays as it was. It comes once.

![](../shots/v200onb/new-in-2.png)

## 4. Start in CG100+ is On for a new CG100+

- **Was:** Off for everybody, unless switched on in the tour or in System.
- **Now:** On when there is no settings file yet. Leaving the tour on any page keeps it On; in the tour (Extras) and in System it can be switched off.
- **People who update** keep what they have. If it is Off, it is Off in the new-settings pages too, and can be switched on there.
- **Where it can't work it stays Off:** an OS image without the start hook, or a loader from before it. Otherwise System would say On and nothing would happen.
- **Damaged settings:** Off, so Casio's HOME. With CG100+'s files deleted it is a new one: On.
- CG100+ has no row called "Reset CG100+". System > Reset > Settings resets Casio's settings only, and leaves this one alone, as before.

Nothing in the OS image or the loader changed. What they do with the setting On is checked again in the emulator, now with the setting nobody touched: ON after a battery change and after short and long offs;
DEL held at ON; a missing, cut or damaged file; a CG100+ that crashes or hangs; and ON with the USB cable in, which is Casio's HOME, as the installer needs. That is with the 2.0.0 image
(`v200boottest`) and with the image of 1.0.0 (`v103powertest`). The "Select Connection Mode" box itself needs a real cable, which the emulator doesn't have.

## 5. Languages

The new texts are in `langlist.txt` for the translators. Until they are translated they show in English, as CG100+'s other own texts do. In Portuguese the word on the Start button was wider than the
button; the button is now as wide as its word needs.

![](../shots/v200onb/languages.png)

## Found on the way

- **The last parts would not have opened.** The loader's table held 16 parts. With the reading letters and the self-test both in, there are 18, and the self-test's was past the end. It holds 24 now. `partstest` found it.
- **Turning from one short part of Help to the next jumped**, because too little of the screen changed to count as a new page. It slides now.

## Checks

- `v200onbtest` is new, 385 checks. Every setting changed in the tour is in the file, and in System after a restart, as when it is changed there; who sees what at the first start; BACK, LEFT and HOME in every
  group; the examples; Help off and on; Start in CG100+ for a new one, an update and damaged files; six languages.
- `onbtest` has 228 checks (202 before), in the emulator too.
- **One limit was raised.** `v200subjtest` allows a search on HOME 1.36 million instructions, 1.33 before. The new row in the settings costs about 3,000, and the old limit was within what it varies from run to run.
  What it guards against was 1.41 million.
- Frames recorded again, each looked at: the tour's last page, Help, and TOOLS (Calculate's and HOME's) without its Help row. In `opt1_screens.txt` 24 screens changed, all of them that menu.
- Other suites reached rows by counting: their keys were changed, not what they check. The emulator suites turn Full Screen off through Look now, and Start in CG100+ off where they were written for that.

## For Criftal

Nothing.
