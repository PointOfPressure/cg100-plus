# Screen Receiver, smoother, and the other way round

Branch `screen-receiver`. Nothing here has run on a calculator, and no real USB cable has been used.

## Calculator to PC (CASIO's Screen Receiver)

CASIO's program was the limit: about 6 ms for each 4096 bytes and 12 ms for each packet. Every change used to send the whole picture, 165,888 bytes.
Now only the first picture is whole; then only rectangles go out, and big changes that go on use CASIO's 8 colours until the screen is still.

Measured behind the receive and decode code of CASIO's Mac program 3.03, with a made-up cable that takes 0.5 ms a command. No picture had a wrong pixel.
Not in the numbers: the real cable, the calculator's own work, drawing the window. CASIO's Windows program was not tried.

| on the screen | pictures a second |
|---|---|
| typing | 48 |
| the top fifth moves | 23 |
| a 160 x 90 animation | 13.7 |
| a list scrolls | 12.7 |
| a new screen all the time | 5.0 |
| before: any change, whole and in all colours | 3.9 at most |

## PC to calculator: Link > Screen Receiver > 3 Receive PC screen

New: `cgos/src/recvproto.c`, `cgos/src/screenrecv.c`, `tools/screenrecv_pc.py`. Only changed pixels are sent, at most two pictures are on their way, and the
newest always goes next, so it can drop pictures but not fall behind. How fast it really is depends on the calculator's USB, which is not known:
`tools/screenrecv_pc.py --speed` measures it.

Later, for things that move: what scrolled is moved on the calculator, and a lot that changes goes as blocks of 4 x 4 pixels with four colours, put right once it
is still. Average size of a picture while it moves, made-up desktop pictures: text scrolling 6.6 KB (whole: 173 KB), text scrolling in a shrunk
screen 37 KB, full-screen video 58 KB, a window dragged 35 KB.

## Calculator to PC with our own program

Screen Receiver now asks: 1 Official software, 2 Our software (faster). The second is `lib/scrfast.c` and `tools/screenview_pc.py`, a window with the calculator's screen
in all its colours and all 396 x 224. The calculator sends as soon as something was drawn. Bytes for the simulator's screens (whole: 177,408):

| on the screen | bytes |
|---|---|
| a digit typed | 530 to 640 |
| the Home menu, one step | 2,600 to 3,100 |
| the Catalog, one step down | 3,700 to 13,000 |
| another app opened | 6,800 to 9,800 |
| the first picture | 8,200 to 60,000 |

Pictures a second are not known: that takes a calculator.

### Where the ideas come from

Looked at before writing it: DisplayLink's USB displays (Linux `udl_transfer.c`: runs and copies), GUD (changed rectangles, LZ4, RGB565), VNC's Tight and TurboVNC
(CopyRect for scrolling, lossy while it moves and exact when still), Microsoft Video 1 (4 x 4 blocks of few colours), QOI565, Cinepak. LZ4 and
zlib were left out: on the same pictures the blocks are half the size of zlib's, and a table look-up a pixel is what the calculator can do quickly.

## Checked

On a Mac, not on a calculator:

- v210viewtest 108 of 108 (new: our program and `lib/scrfast.c` on one wire, 40 random orders of cable, keys and answers), v200screentest 102 of 102 (with the choice),
  v110linktest 57 of 57, v210recvtest 235 of 235.
- Before the choice was added: crithomefixtest 231, v200uxtasktest 100, v200kinfixtest 132 of 132 (its other 8 need files this Mac doesn't have, so its baseline is left at 140).
- CASIO's Mac app 3.03, its own code for reading and drawing with a made-up cable: 0 wrong pixels. The rates in the first table are from that, so a real cable and the
  calculator's own work come on top.
- The calculator build: 1,947,272 bytes, under the limit.

Not run: a real calculator, either way; CASIO's Windows app; the USB of `tools/screenrecv_pc.py` and `tools/screenview_pc.py`, the first's screen capture; v200usbtest,
v200realtest and v200screenemu (they need files that are not here; v200screenemu's model of the computer, `usbemu.py`, doesn't know `TYPB1` and `1RC3` yet, so expect it to fail).

`lib/scrfast.c`, `lib/scrfast.h`, `lib/scrusb.c`, `lib/scrusb.h`, `lib/usbflash.c`, `lib/usbflash.h`, `lib/cable.c`, `lib/cable.h`, `lib/remote.c`, `lib/scrproto.c` and `lib/scrproto.h` changed: cg100-sdk needs the same.

## Link's list

Four rows alike: USB Flash, OS Update, Screen Receiver, When plugged in, each with its number, what it is for and a picture. The computer's screen on the calculator is
no row of its own any more: it is the third answer of Screen Receiver's question. HOME's box, for a cable that goes in, asks only for the first two.

## All suites, 27 December 2026, on a Mac

`public.py run` over all 232 suites in three parts: 118,063 checks passed, 22 suites below `public.txt`. The same 22 on 27e0e7e0, the version before this work with only the
Mac support:

- Two were this work's: opt1test and v110merge2test. `mkpacked.py` had not been run after `link_pics.png` changed, so the calculator's build drew the old pictures at the new
  places. Fixed, and both run again: v110merge2test 56 of 56, opt1test's picture checks pass (its 12 others that fail, failed before).
- Ten score the same there or lower: v1smalltest, v110polishtest, cqtest, theme2test, v1pwrtest, v110mergetest, groupstest, v101worktest, v101crashtest, v1giactest.
- Ten give no score on this Mac with either version, so they say nothing about this work: recurtest, py129safetest, v200crashtest, v1fintest, py129test, py129libtest, latetest,
  v200animtest, v110ontest, pycmptest. Run them on Linux.

All suites were not run again after the fix, which changed only the packed pictures and their recorded sum.

## The calculator's build in the emulator

The CGOS.g3a of 104b5df9 (1,947,556 bytes), put into the emulator's storage with no other CG100+ there and opened from the launcher's ADD-INS list: it starts, Welcome and HOME
show, Link has its four rows with the right pictures, Screen Receiver's question has its three answers, "Receive PC screen" and "Our software" open and close, no fault. The
emulator has no computer at the other end of the cable, so no picture was sent.

Mind the image: `15mb-control` has an older CG100+ built in, and TOOLS starts that one, not the file. Check the file's name and size on ADD-IN INFO (VARS).

## On the real calculator, 27 December 2026 (fx-CG100, run by its owner)

The version before this section. The cable: 1,000 bytes at 10,226 KB/s, 16,000 at 8,376, 177,000 at 7,326. Receive PC screen, pictures a second as streamed: every pixel new 40,
one colour 57, scrolling text 72, video 160 x 90 140, typing 643. With the Mac's own screen it showed about 6 a second. Not known yet: whether the Mac took so few pictures or
so little changed.

**Our software never connected** ("waiting"), over the cable Receive had just used. The Mac's log: each USB request that came right after another got no answer. The likely
cause is `control()` in `lib/scrusb.c`: a request that came just after CTRT was cleared sets CTRT and VALID again; control() cleared VALID, saw CTRT and left the request to its
interrupt, which then found VALID 0 and did nothing. gint's driver, which Receive uses, always answers. Now the registers are read again there and then. Casio's program uses the
same code. `v211usbtest.py` runs scrusb.c against a model of the module: the old one fails 20 of its 320 checks, this one none. **The mended version has not run on a real
calculator**, so the cause is not proven.

Also changed: the Mac makes its screen's picture small itself (CoreGraphics; mss is still there for other computers, and with `--mss`), two threads take pictures, blocks are
packed in 6 ms instead of 14 to 18, and up to 60 pictures a second are tried. `--capture` measures the computer's part alone. `screenview_pc.py` says on the terminal what it is
waiting for. The capture itself has not been run: only the making small, with a made-up picture (2.6 ms for 1440 x 900).

## The second run on the real calculator (27 December 2026)

The mended USB code connects: both directions gave pictures (fx-CG100 model 875, OS 2.20, CG100+ 089b921b, macOS 15.7 on a 2013 MacBook Pro that was busy with builds).

| | Measured | What limits it |
|---|---|---|
| Computer to calculator | 7.9 pictures/s, 27 KB/s, 181 ms for a screenshot | the Mac's screenshots: alone, without a calculator, 14.6/s with CoreGraphics (125 ms each), 6.4/s with mss |
| Calculator to computer | 1 to 7 pictures/s while something changed, up to 48 KB/s, 0 for long stretches | not the cable. Pictures go out only when the screen changes; what was on the calculator then is not known |

So on macOS 13 and newer the system now sends the pictures itself (`tools/screengrab_mac.swift`, ScreenCaptureKit): when something changed, already made small by the graphics
chip. `screenrecv_pc.py` builds it the first time and starts it; without Xcode's command line tools, or if it ends, screenshots go on as before (`--shots` asks for them).
**Tested with made-up pictures and a made-up program only (`v210recvtest.py`): no real screen has been captured with it, so its speed is not known.** `--capture` measures all
three ways.

`screenview_pc.py --count` says that the screen stays the same instead of 0.0, and the shortest time between two pictures: a held cursor key asks for one every 30 to 50 ms.
