# v200casiolink: everything the cable can do, from inside CG100+ (CG100+ 2.0.0)

## In short

- **Nobody has to leave CG100+ for the cable any more.** The box that comes when the cable goes in has Casio's three choices now: USB Flash, OS Update, Screen Receiver.
  Link has the same three. After each of them you are in CG100+ again, on the screen you were on.
- **Screen Receiver is new, and Beta.** The computer shows CG100+ itself, whatever app you use, while you use it. It ends when you press Stop in Link, when the cable goes
  out, and when the calculator goes off.
- **It has never talked to a real computer.** It was checked in the emulator against a model of one. The same model was put on Casio's own OS, and both say the same things.
  Whether Casio's program for Windows is content with it, only a try can show: "What Sayer has to try", below.
- **OS Update** is the same page from Casio's HOME, from the box, from Link and from System > Version > TOOLS. The words "leave CG100+" are gone from it.
- **USB Flash** is as v200cable left it. Its suite passes unchanged.
- **Nothing here has run on a real calculator.**

## A better path

1. **Screen Receiver is not Casio's code, on purpose.** Casio's own sends Casio's screen, not ours, and it answers the computer from an interrupt that doesn't run while an add-in does.
   So CG100+ has its own end of the cable that says the same things (`lib/scrproto.c`, `lib/scrusb.c`). The two ways side by side: docs/ARCHITECTURE.md, "Screen Receiver".
   A gain on the side: it holds no address of Casio's, so another OS version needs only the cable's own addresses.
2. **The cable still has one owner.** Screen Receiver is a third session in `lib/cable.c`, started through the same door as Casio's two. Nothing goes round it.
3. **Worth doing next: Remote over the same end.** CG100+'s other link (cg100-remote, the rig) uses gint's USB driver, which has to close for every save.
   The new driver stays up through saves. If it proves itself on a real calculator, Remote should move onto it, and then there is one driver instead of two. Not done here.

## 1. USB Flash

- **Was and is:** v200cable's. Nothing changed in it.
- **Checked:** v200usbtest, 158 checks, and one more in v200screenemu: chosen while Screen Receiver is on, ours goes off the bus first, then Casio's drive comes.

## 2. OS Update

- **Was:** in Link and in System > Version > TOOLS since v200cable. On an OS that CG100+ doesn't know, it still said "leave CG100+ and use the OS's System app".
- **Now:** the box has it too. An unknown OS says "Not on this OS version (02.00 and 02.20 only)".
- **AC on Casio's page:** back in CG100+, the same screen, nothing changed.
- **What the installer sees:** the model computer asked the installer's first questions three times: with the page opened from Casio's HOME, from the box and from Version > TOOLS.
  The device it saw and every answer were the same all three times.
- **What that does not show:** in the emulator Casio's page doesn't answer those first questions, from Casio's own HOME either. So "the same" is proven, "an update goes through" is not.
- **After a finished update** the calculator restarts by itself, with the cable in. With a cable in, the start goes to Casio's HOME, also with Start in CG100+ on. CG100+ is then opened
  from there, or by OFF and ON without the cable. If the new OS is a plain one from Casio, there is nothing that starts CG100+ until the installer has been used again. The files in storage stay.
  (From REPORT-v103power and REPORT-v200direct, not tried here: no update was written, not in the emulator either.)

## 3. Screen Receiver

![](../shots/v200casiolink/start.png)

**How to use it:** put the cable in on HOME and press 3, or HOME > Link > Screen Receiver. "Screen Receiver is on. Stop it in Link." Then use the calculator as always.

![](../shots/v200casiolink/computer.png)

- **It goes on through everything:** apps, saves, themes. The computer sees one device all the time.
- **The picture is exactly the panel's**, in your theme, 384 x 216, the size Casio's program is known to take. With Full Screen on, CG100+ is drawn in that size as long as Screen
  Receiver is on, so that nothing is cut off. Afterwards Full Screen is back; the saved setting isn't touched.

![](../shots/v200casiolink/full-screen.png)

- **A new picture goes out when something changed**, at most about 6 a second. Casio's OS leaves 450 ms between two, and its keys wait meanwhile. Ours don't.
- **You don't feel it in the keys:** typing comes to the panel 1.7 ms later on average, 5.7 at most (of about 65 ms), in the emulator.
- **It ends cleanly:** Stop, cable out, SHIFT AC, USB Flash, OS Update, leaving CG100+. In each case it is off the bus before anything else happens.
- **A charger, or a computer without the program:** Link says "Screen Receiver: waiting". No pictures are made then, and the calculator sleeps between keys.
- **Both OS versions**, 02.20 and 02.00, ran in the emulator.

![](../shots/v200casiolink/link-states.png)

**How the protocol was found.** From the way Casio's OS 02.20 behaves in the emulator with a model computer on its cable. It is described in our own words in docs/ARCHITECTURE.md. No code and no data
of Casio's is in the repository. Asking Casio's OS paid off: two things I had read out of it wrongly (the length of a picture's head, and what happens when no program answers) showed at once.

**Two known differences from Casio's:**
- To a very old program (one that calls itself version 01) Casio's OS sends pictures in four greys. Ours sends colour pictures to everybody.
- Casio's OS shows a page about settings before it starts. Ours starts at once.

**The one risk to know about.** In November, calling the OS with the USB link open froze a real calculator, so CG100+'s other link closes for every save. v200real found
two faults in gint's USB driver that explain it: a request the computer sent twice was waited for without an end, and a closed link plugged itself in again at every OS call. The new driver isn't
gint's and has neither, and in the emulator the OS's code doesn't touch the module once. That is good evidence, not proof. So everything is
saved first, and one harmless OS call comes at once when it starts: if it freezes, it does so there, with nothing to lose, and RESTART brings it back.

**Checked:**
- v200screentest, 82 checks, on any PC: what is said (with every USB command there is, and 60 random computers), the screens, and rules about the source.
- v200screenemu, 37 checks: the calculator build in the emulator against the model computer, next to Casio's own OS. Among them computers that are slow, ask twice, reset, send odd pieces, close the program and open it again.
- v110linktest runs the cable's owner through random orders of cable, keys, saves and sessions; it has 54 checks now.

### What Sayer has to try

1. **Cable to a PC, HOME, 3.** Does it freeze? If so, RESTART, and tell me. Nothing is lost.
2. **Linux:** `cg100-screen shot`, then `cg100-screen watch`. Is it CG100+'s screen?
3. **Windows:** Casio's Screen Receiver program. Does it show CG100+? If it stays empty: does Device Manager show the calculator, and does the program say anything?
4. **With it on:** type, open apps, wait for a save, change the theme. Does the picture follow, and do the keys feel as always?
5. **The end:** Stop in Link; the cable out; SHIFT AC, then ON. Then USB Flash: is the drive there?
6. **Full Screen on:** smaller while it is on, back afterwards.
7. **Close the program on the PC and open it again.** Does the picture come back within some seconds?
8. **The installer open while Screen Receiver is on:** what does it say? After Stop, does it find USB Flash and OS Update as always?

If 1 to 3 are right, "Beta" can go: it is one word in `cgos/src/usblink.c`.

## 4. Every other place that sends people out of CG100+

| Where | What it says | |
|---|---|---|
| Link, OS Update on an unknown OS | "leave CG100+ and use the OS's System app" | **Changed**, see 2 |
| Memory > TOOLS > Backup, Save As | "Use the OS's own Memory app for this" | Proposed: Backup is Casio's own file format, so either Casio's code run as a session or our own backup of CG100+'s files. A job of its own |
| System > Reset > Storage Memory, Initialize All | "Storage is reset by the OS's own System app" | Proposed: leave it. It deletes CG100+ itself, so ending on Casio's HOME is right. The words could say that |
| Welcome tour | "Back: [TOOLS] on Casio's HOME, then [EXE]", "Leave CG100+, start it on Casio's HOME" | Meant: how to go back and forth |
| The crash screen | "AC: leave CG100+" | Meant |
| The installer (its repository was only read) | "press HOME on the calculator to leave CG100+, unplug the cable, plug it back in, and choose a mode" | Proposed: "In CG100+, open HOME > Link and choose USB Flash or OS Update" |

**The installer and Screen Receiver.** With Screen Receiver on, a computer sees the same product number as in OS Update (07CF:6102); Casio's own does the same. So the installer will take it for OS Update
and ask its first question. Ours takes that as something it doesn't know, and nothing can be written: there is no code for it. By its source the installer then runs into its time limit; that was read, not tried.
Proposed for it: when the first question isn't answered, say "If Screen Receiver is on, stop it in Link, then choose OS Update".

## Cost

- **Size:** CGOS.g3a is 1,853,448 of 2,097,152 bytes, 7.9 KB more than main's (both with the new gint).
- **Memory:** Screen Receiver takes about 166 KB of the heap while it is on, and nothing else of note: the base has 16 bytes more static RAM. The test add-in HwBig prints that address, so its four recorded pictures were taken again; it is the only difference in them.
- **Waiting:** a screen that waits costs what it did. HOME before the first key may be awake 4624 microseconds a second. Main is at 4629 with the new gint, 5 over, so v200powertest fails there. Now the clock isn't read
  any more when no link is open, and it is at 4532. No limit was raised.
- **Speed without it:** the count of work per key, against main's: 576 of costtest's 579 keys are within 1%, two are 4% cheaper, one is 1.8% dearer. (costtest's old list calls 21 keys slower; on main it is 21 too.)

## Two suites of others that were changed

- **v200teartest and v200caretemutest counted wrongly.** They count pictures by the emulator's stops at a function. It stops twice for one call or once, depending on where the function lies in the file.
  Main got 16 for 8 pictures and passed; this build got 8 for the same 8, at the same moments, and failed. A call counts once now (`hits()` in v200animemu.py). The numbers to reach were
  halved where they had been doubled (100, 90, 100, 70, 56), so they are as strict as before. Main and this build pass them with the same counts.
- **v200realtest** chooses Remote in Link with key 4 now; Screen Receiver has taken 3.

## What stays open

- v200powertest's "Geometry: the point blinks, a second each" failed twice before main was merged the last time, and passes since. It compares pictures exactly one blink apart, so I take it for the
  moment at which they are taken; that wasn't looked into further.
- Everything under "What Sayer has to try".
- The model computer is ours. It knows what Casio's OS and `cg100-screen` showed, and nothing about Casio's program for Windows.
- The new texts are English in the other five languages, as Link's others are.

## Notes from the inbox

Two. 25 Dec 03:08: the shared toolchain has a new gint (cu-365cb60), build all four again. Done, and every number under "Cost" is from builds with it on both sides, except costtest's, which is the simulator's.

25 Dec 03:56: v1hwtest and v200powertest fail everywhere with the new gint until v200gint has landed, don't record HwBig again. Both pass here. HwBig's four pictures had been taken again at 02:31,
before that note, for this job's own 16 bytes. **Whoever merges v200gint:** if its pictures of HwBig and these differ, build hwbig from the merged tree and look at which are right.

## For Criftal

Nothing.

## For others

- **Branches in other repositories:** none.
- **For the SDK:** new `lib/scrproto.c/.h`, `lib/scrusb.c/.h`; changed `cable.c/.h`, `usbflash.c/.h`, `power.c`. An add-in that wants Screen Receiver calls
  `cg_usb_session(CG_USB_RECEIVER)` and tells `cg_screen_drawn()` when it has sent a picture to the panel.
- **For the emulator:** its USB module lacks the stages of a control request, takes an interrupt back too late, and has no data pipes. The tests add these to their own copy
  (`cgos/tests/usbemu.py`, `v200usb_emu/usbdata.go.txt`). They belong in the emulator itself.
