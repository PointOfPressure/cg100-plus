# v200oneask: the subjects are asked for once

The installer asks "What do you study?", and CG100+'s welcome tour asked it again, only ticked already. Now the installer is where it is asked, and CG100+
asks only when nobody has.

## For the installer (its side must change, one line)

**One way through it leaves the question asked in both.** Somebody who unticks every subject has answered, but `List::answers` gives no CGSUBJ.TXT when nothing is
ticked, so CG100+ asks. Since this job the file's first line alone means "none" (docs/PARTS-FORMAT.md): the installer should send that whenever the page was answered.
Until it does, that person sees the question once more in CG100+, as today.

The other ways were read through in its source (`tells`, `fresh`, `asks`, `plan`; nothing was changed there):

| way | installer | CG100+ |
|---|---|---|
| first install, or from 1.0.x | asks, sends the file | doesn't ask |
| an update, or Python alone | sends no file | doesn't ask: it remembers |
| a copy cut off and mended | sends the file again | doesn't ask |
| files copied by hand | not used | asks once |
| copied by hand, and the installer used before CG100+ was ever started, ticks left as they are | shows its page, sends nothing (the parts are there, so it isn't "fresh") | asks once: **asked in both**, rare, and better left: the installer can't tell this from somebody who has already answered in CG100+, whose list a file would overwrite |

No way was found that leaves the question unasked in both.

## What was wrong, what changed

1. **Answers from the installer.** *Was:* they were ticked on the same page in the tour. *Now:* the tour has six pages; dots, LEFT and RIGHT count six, and the page
   doesn't come alone either. That it was answered is saved with the settings (`SI_SUBJASKED`), so it holds when the calculator is switched off in the middle of the tour,
   and in a tour opened by hand later. *Checked:* v200subjtest 8, onbtest 2b, and the emulated calculator with a real CGSUBJ.TXT: the last page and, after leaving CG100+ and
   starting it again, the tour from HOME's TOOLS, pixel for pixel as the simulator's.
2. **No answers.** As before: the page in the tour, or alone for somebody who saw the first tour, once. *Was:* a file CG100+ couldn't read counted as an answer.
   *Now:* it asks then. *Checked:* ten starts (new, from 1.0, first tour seen, this tour seen; each with the file and without), three starts each.
3. **Never twice.** Answered is: the installer's file, Next or Done on the page, a tick changed there or in My Subjects. A tour skipped before that page isn't shown again by itself;
   opened by hand it has the page, until it is answered.
   **After a Reset:** System > Reset > Settings and Main Memory keep the subjects, as they always did, and nothing is asked: a reset of the angle unit is no reason to lose
   one's subjects. Casio's own storage resets delete CG100+ with everything else, so it is put on again and the installer asks. If only CG100P.CFG is deleted, the answers are
   gone with it and CG100+ asks once, as a new one. CG100+'s extras are no longer a switch in it (one leaves for Casio's HOME instead), so nothing can be asked there.
4. **My Subjects** stays in System > CG100+, and search finds it. *Was:* a ticked subject whose file is missing said "Casio Unlocked on a computer adds it", once, and then the line under the
   list said "It has an icon on HOME", which was wrong. *Now:* the message says "Add it with the installer: Your subjects" (its button's name) and the file, and the line under the
   list says the same for as long as the file is missing.
5. **The tour's words** were read again: nothing else in it speaks of the question. Next, Start and the keys are as they were.

**Six languages:** the new texts go through the translation table and are in cgos/tools/langlist.txt; like all of CG100+'s own words they are English in every language until the
translation job. Looked at in French and Dutch.

## Pictures

| | |
|---|---|
| The page before the last, installer asked: six dots | ![](../shots/v200oneask/tour_page5_of_6.png) |
| The last one | ![](../shots/v200oneask/tour_last_of_6.png) |
| HOME after it | ![](../shots/v200oneask/home_after.png) |
| Copied by hand: the page, as before | ![](../shots/v200oneask/tour_asks_without_installer.png) |
| Ticked, its file isn't there | ![](../shots/v200oneask/not_installed_how.png) |
| ... and the line that stays | ![](../shots/v200oneask/not_installed_line.png) |

## Tests

- v200subjtest 338 -> 369: one check (the tour showing the installer's answers ticked) now checks that the page isn't there; "empty lines only" is now "none taken".
- onbtest 184 -> 202: six pages, four new frames, two runs on the emulated calculator. The frames that were there didn't change.
- v200carettest, v200dimtest, v200hometiletest: the settings file has one value more; the last two took Selector Animation for the last one and now go by its place.

Nothing was run on a real calculator. No other repository was changed. No inbox notes.
