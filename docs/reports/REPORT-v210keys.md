# REPORT v210keys: in and out of CG100+ by a key the user picks

**Release: 2.1. System > CG100+ > Shortcut Keys: TOOLS on Casio's HOME can open CG100+ at once, CATALOG or VARIABLE can do the same, and SHIFT HOME or ALPHA HOME can go
straight back to Casio's HOME. Everything starts as it always was. Checked in the simulator and on Casio's OS in the emulator. Nothing here has run on a real calculator.**

**A release needs two things replaced, not only CGOS.g3a: `mpm.bin` and the OS image (02.20 and 02.00), both from cu-loader, branch `v210keys`.** The table below says what works without them.

![The page](../shots/v210keys/page.png)

## What was asked

People who mostly use Casio's own OS want to get into CG100+ fast, and out to the normal HOME fast. Going in took TOOLS, then EXE in the add-in menu. Going out took HOME, TOOLS, Exit CG100+,
and ended in the add-in menu, one more HOME away from Casio's.

## What changed

1. **TOOLS Key** (Add-in Menu, or CG100+). With CG100+ a tap opens it at once. **Holding TOOLS is the menu**; the page says so. The add-in is read in first and the key is looked at 0.4 s after
   that, so a tap loses no time.
2. **Extra Key** (Off, CATALOG, VARIABLE). It does what TOOLS does; TOOLS always works too. This was to be built only if it is sure, and it is: every key of Casio's HOME was pressed in the emulator and
   the screen compared. CATALOG and VARIABLE do nothing there. The OS image hands on only those two, and with the setting off pressing them still changes nothing. No other key costs a file read.
3. **Exit Key** (Off, SHIFT HOME, ALPHA HOME). From any page, popup, dialog, form or subject, also from Casio's Catalog and Variable, where HOME alone does nothing. It saves what Exit CG100+ saves and asks
   nothing, except "Save this file?" for a changed Python file or text, as today. BACK there stays in CG100+, and a later HOME is a plain HOME.
   HOME alone never leaves. SHIFT, another key, HOME doesn't; ALPHA HOME doesn't in ALPHA's lock.
4. **Exit CG100+ in TOOLS lands on Casio's HOME too**, for everybody. It ended in the add-in menu when CG100+ had been opened there. Someone who leaves wants Casio's HOME; the menu is one TOOLS away.
5. **Search** finds the page with KEY, KEYBIND, SHORTCUT, HOTKEY, TOOLS, EXIT, ADD IN MENU, CASIO HOME. Six languages.

![In and out, on Casio's OS in the emulator](../shots/v210keys/emulator.png)

**Left out: holding HOME to leave.** CG100+ acts on HOME as it goes down, so a long press would first go to CG100+'s HOME, and every HOME would have to wait to tell the two apart.

## What works with which files

| loader (mpm.bin) | OS image | TOOLS Key | Extra Key | leaving goes to |
|---|---|---|---|---|
| new | new | yes | yes | Casio's HOME |
| new | old | yes | row hidden | Casio's HOME |
| old | new or old | row hidden | row hidden | the add-in menu, if opened there (as today) |

The pairs were run in the emulator. A choice that can't work isn't shown.

## How it works

- CG100+ writes the two ways in to `CUKEYS.BIN` (32 bytes) and deletes it when both are as they start. The loader takes it only when every byte is right; else TOOLS is the menu, always. CG100+'s Memory app
  and Python can't change or delete it.
- The settings file was full. It has a third block now, written once one of these three is chosen. An older CG100+ reads the rest of the file as before.
- Exam Mode: nothing was touched. The loader's own Exam Mode tests ran with all three keys. DEL held at ON is Casio's HOME, as ever.

## Mistakes found on the way (all mine, all mended before this report)

- Going back to the starting values would have brought the old choice back: a file doesn't get shorter in its place. The third block now stays once it is there.
- ALPHA HOME in Geometry was a plain HOME, because Geometry uses ALPHA itself.
- The search CUT had this page first, because of "Shortcut", in front of a circle's centre and a network's cut. It isn't listed for CUT now.
- The new row pushed "Open Help" off the screen; it is below it now.

## Checks

| | |
|---|---|
| `v210keystest.py` (new) | 342 of 342: the page, the files byte for byte, the Exit Key from 21 apps in 12 states each and 20 other places, unsaved work |
| `v210keysemutest.py` (new) | 96 of 96, Casio's OS 02.20: each setting; in by the menu, TOOLS, CATALOG, VARIABLE, ON and a cold start; the key held on; damaged files; older loaders and images |
| ... in and out 24 times | the OS's memory is steady. One counter moves by 1 at each start of CG100+; it does the same with the old loader |
| ... the first key after leaving | is Casio's: RIGHT moves its HOME, EXE opens Equation |
| `v200boottest.py` with the new loader and image | 177 of 177, OS 02.00 and the mixed pairs of 1.0.x among them |
| cu-loader `tests/run-all.sh` | 8 of 8 |

v210newcoretest pokes the build's name at its place in RAM now: whether its page was in the TLB depended on where the linker put it. opt1test: SH has one more row below the
screen, SHO has Shortcut Keys on its fifth row, before Point to Line Distance (SHORTEST finds that as before). Changed for the new rows and the longer settings file: v200onbtest, crithomefixtest, memfilestest, py129test, onbtest, v200dimtest, v200hometiletest.

**Only a real calculator can say** (in DEVICE-TODO.md): whether 0.4 s is the right time for a held TOOLS under a finger, and the way in and out on the real keyboard.

## Branches in other repositories

- cu-loader: `v210keys` (from v200gint). Its NOTES.md has a section "Shortcut keys". Not public.

No notes were left in the inbox.
