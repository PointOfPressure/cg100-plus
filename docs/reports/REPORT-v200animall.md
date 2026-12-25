# REPORT v200animall: every change of the screen moves

Reported on a real calculator: "sometimes the animations dont apply to certain things, an example is the periodic table entering doesnt trigger it".

## What was wrong

1. **The Periodic Table never said that it was a new page.** The animations learned that from the call that clears the screen. The table is a picture that
   covers everything, so it never clears. Every other page of that kind had the same gap.
2. **Only the arrows, OK, EXE, BACK and the tab keys could move anything.** A menu's number, TOOLS, VARIABLE, FORMAT and the like changed the page or the list
   at once.
3. Three kinds of change were not known at all: a popup in place of another popup, a form that goes on to its next field, and a page of text that moves by a part.

## What changed

All of it is in the shared place (`cgos/src/menuanim.c`), so a new app gets it for nothing:

- The status bar being drawn now also says "a page of its own", and a page is known by its title, whatever key it was and however it draws itself.
- Any key that is no typing can move the screen. What is left over after the known kinds (page, tab, popup, selector, list) gets the short fade that the
  jump from a list's end to its start had already.
- A popup that takes another one's place opens like any popup.

Menu Animations Off, Battery Saver and the + off show none, as before. These stay at once on purpose: typing (and the list a search finds with each letter), the cursor in a formula,
undo, DEL and AC, a graph's zoom, trace and scroll, and a held key beyond the selector and the list.

| Periodic Table from Database | |
|---|---|
| ![](../shots/v200animall/periodic.png) | ![](../shots/v200animall/number.png) |

The second is a menu's number in the Catalog; [help.png](../shots/v200animall/help.png) is RIGHT in CG100+ Help.

## The walk, and the test

The simulator now writes `JUMP` (with SIM_ANIMLOG) for a frame that changed the panel without one step. `v200animalltest.py` plays the 1,282 different routes of
`crashhunt_routes.txt`, which reach nearly all of the code, and fails for each jump of more than 60 rows that is not in its short list of exceptions, each with
its reason. It also checks:

- the ways into the Periodic Table (Database, HOME's search) and back,
- every style, with the same last screen as without animations,
- that Off shows nothing, and that typing has no step.

| Over the same routes | before | now |
|---|---|---|
| pages, tabs and popups that slid | 6,768 | 7,760 |
| short fades | 2,849 | 4,516 |

What still changes at once is the exceptions: mostly typing, the first frame of a run, and HOME's tile just before its app slides in. With the new rule switched off, 23 of the 45 checks of
its parts `ways` and `walk` fail.

**A new exception costs a line with a reason, a new screen needs a route in `crashhunt_routes.txt`.** A screen that no route reaches is not looked at.

## Found on the way

Asking whether the text cursor is on the screen also forgot the cursor when it was on its way to its place. The new code asks in that very moment, and the
cursor stopped blinking (v200carettest saw it on the Cursor page). There is now a question that only asks (`m2_blink_shown`).

## Run, and not run

- **In the emulator** (Casio's OS 02.20 with this add-in): the Periodic Table in, out, an element and HOME from it, and nine apps from HOME, among them ones kept as
  parts (Python, Geometry, Prob Sim, Financial, Base-N). All moved, in 11 steps: loading a part does not lose the last screen.
- **On a real calculator: nothing.** Worth a look there: the Periodic Table from Database, TOOLS in any app, a form's EXE from field to field.
- No inbox note had come. No recorded frame was changed and no baseline lowered.
