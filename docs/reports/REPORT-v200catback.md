# REPORT v200catback: BACK acts at once, held keys type on (CG100+ 2.0.0)

**In short, for Sayer.**

- **BACK after CATALOG: found and mended.** The calculator slept up to a second and missed the key. It was not the search or the animation. If BACK went down just after CATALOG
  came up, nothing woke CG100+: BACK acted "after like a second", or never if you had let go by then. This could happen with any two keys in any app.
- **A second fault beside it:** a key tapped and let go while CG100+ was busy (making the list, drawing) was thrown away. Now all of them are kept, in order.
- **Now:** in the emulator BACK at every 10 ms after CATALOG, in all six animation styles, is never lost and is taken within 43 ms.
- **Held keys type on:** half a second, then 20 a second, as DEL does. **System > CG100+ > Key Repeat** turns it off.
- **Not run on a real calculator.** All of this is the simulator and the calculator's build on Casio's OS 02.20 in the emulator.

![a held 7](../shots/v200catback/held.png)
![Key Repeat](../shots/v200catback/setting.png)
![HOME's search finds it](../shots/v200catback/search.png)

**To check on the calculator, five lines:**

1. HOME, CATALOG, then BACK as fast as you can, twenty times: HOME is back every time.
2. The same in Calculate, and BACK while you type a word fast in the search.
3. Calculate: hold 7 for two seconds, let go: it stops at once. One UNDO takes the whole run away.
4. Tap 7 slowly (about a third of a second): one 7.
5. System > CG100+ > Key Repeat off: a held 7 types one, held arrows and DEL still repeat.

## A. BACK

**What was wrong**

1. *The sleep.* While nobody presses anything CG100+ sleeps up to 1 s and trusts the key scanner to wake it. The scanner looks 33 times a second and tells
   of a key only if it had found none down before. BACK pressed before it had seen CATALOG go up woke nobody. (`lib/sys.c`, `lib/idle.h`)
2. *The moment of falling asleep.* A key that went down just after CG100+ looked, and before the wake-up was armed, had the same end: nothing woke it. That gap is less than
   a thousandth of a second wide and is older than this job. The full test run found it: an UP in 3D Graph's list was missing. (`lib/sys.c`, `wait_for_key`)
3. *The dropped taps.* A tap that began and ended inside our own work was dropped, except while a part was being unpacked.

**What changed**

- For 0.2 s after any key was last down, every tick (16 ms) looks at the keys itself.
- The sleep that a key ends is now CG100+'s own: the wake-up is armed first, then the keys are looked at, then it sleeps. No key can fall in between.
- One queue keeps every tap made during work, and hands them on in order. BACK, HOME and AC get a place even when it is full.
- The search and Solve a Question's list stop making the list when a key waits. Files are read in 64 KB pieces.
- Keys pressed during a storage call are seen as soon as it ends. Keys pressed in Casio's own USB screens stay Casio's.

**How it was checked** (`v200catbacktest`, 146 checks)

| | before | now |
|---|---|---|
| BACK every 10 ms after CATALOG, styles Off and Slide | lost at 100 to 120 ms, else up to 126 ms late | none lost, 43 ms at most |
| the same, all six styles, HOME and Calculate | not measured | none lost, 43 ms at most |
| the next key at every ms from 270 to 329 after the last (the moment of falling asleep) | not measured | all seen within 50 ms |
| keys rolled over each other, 20 to 80 ms apart | not measured | all there, in order |

The other full-screen lists and pop-ups were tried the same way, and the search with a storage 20 times slower than the emulator's (110 KB in 62 ms).

**What is still slower than 50 ms**

- **Solve a Question, the first time it is opened:** BACK is kept, but acts up to 185 ms later. Its part is being opened.
- **Settings from HOME:** up to 64 ms.
- **A tap wholly inside one single storage call** cannot be seen by anybody. With the slowed storage, one such moment was found: BACK at 300 to 340 ms, while My files' folder is listed at a search's first letter.
- **A long calculation** is stopped by AC, not by BACK, as before.

**Found on the way:** AC took up to 0.65 s to stop SinReg over 999 rows. It looked for AC once a pass; now it looks inside the pass as well. The old check never saw this,
because a key was lost on its way there and it was stopping something else.

## B. Held keys

- **What repeats:** digits, point, x, letters (after ALPHA, or in alpha lock), + - × ÷ ( ) and comma. A held ALPHA or SHIFT character repeats as the same character.
- **What doesn't:** templates, functions, keys that open or choose something, the key that opened the screen, a key that found the field full.
- **Letting go** stops at once; nothing is queued. A repeat that falls due before the last is on screen is dropped.
- **UNDO** takes a held run back as one step in the Python and text editors, too.
- **+ off:** exactly as before. The switch is in `lib/keys.c` and is off unless a program asks for it.
- **The setting** is the last value in the settings file. A file without it gets On.

**How it was checked:** `v200keyreptest`, 302 checks: a held key gives the same picture, to the pixel, as that many presses. In the emulator 300 and 400 ms gave 1 character,
1 s gave 11, 3 s gave 52. In HOME's search each letter makes a new list, so a held letter comes about 7 times a second there (11 in 2 s).

## Tests changed, and why

- `v200powertest`: looking for keys for 0.2 s costs about 12 short wakes a key press. The limits for wakes went up for "menu slides in" (72.5 to 88 a second) and "bar glides"
  (166.7 to 178), and 12 are allowed after a script ends. The time awake while the bar glides may be 3% longer (95.8 to 98.5 ms a second). One measurement starts 0.8 s
  later, past the save.
- `v200holdtest`: its "one key, one step" checks run with Key Repeat off.
- `v101settest`: one more DOWN to reach Level, past the new row.
- `v200dimtest`, `v200carettest`: one more value in the settings file. `v200timetest`: the name of a function it looks for.
- `opt1test`: one search picture in seven lists ("Key Repeat" is a new hit for PE, so the scroll bar is shorter). `v1hwtest`: one address, a few bytes on, in four pictures.

## For later

- **Translations.** CG100+'s own words are English in every language until the translation job. Proposed: Répétition des touches, Repetición de teclas, Repetição de teclas,
  Ripetizione tasti, Toetsherhaling.
- **The SDK** has the same `lib/`: keys.c, cg.h, files.c, sys.c and idle.h changed here and were **not** copied there. The sleep fault is in it as well.
- **For Criftal:** nothing.
- Merged with v200ux: Key Repeat stands beside Question on HOME in System > CG100+.
- Inbox: no notes. Branches in other repositories: none.
