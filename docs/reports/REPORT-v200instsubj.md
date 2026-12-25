# v200instsubj: the installer asks "What do you study?" (CG100+ 2.0.0)

The work is in the installer (Casio Unlocked), branch `v200instsubj`, on top of `v200notefind` and `v200inst`. Here there is only this report and
its pictures. Nothing was pushed or published, and **nothing here has run on a real calculator.**

## A better path

**CG100+ should leave its list where the installer can read it.** Today it reads CGSUBJ.TXT and deletes it, and its own list is in a settings file
without a fixed format. So the installer knows what *it* was told, not what somebody ticked on the calculator since. If CG100+ wrote its list back
as a small text file in the same format whenever it changes, the page would always show the truth, and the question about unknown boards (below)
could go. It is a small change in `subject.c` and one more section in PARTS-FORMAT.md; the installer would read that file before its own record.

## In short

- **One page, "What do you study?"**: a tile for each subject with its level and exam board; Python and Geometry, Financial under them. What it all
  takes and what is left on the calculator stands at the foot.
- **CG100+ doesn't ask again**: it gets the answers with the files.
- **Pressing on is fine**: A-level Maths with AQA, Python, Geometry and Financial are ticked.
- **Later it is behind "Your subjects".** Unticking says what will be taken off before it happens. Settings and own files are never touched.
- **An update keeps the choice.** A new subject is shown once, marked New, not ticked.
- **The list comes from parts.json**: no subject's name is in the app.
- Also done, from the inbox: the Linux crash of 1.0.2, and "Join the Discord" on the Done page.

![The page at a first install; Edexcel, Biology, Physics and Further Maths ticked](../shots/v200instsubj/first.png)

![Later: Your subjects; taking two things off; a new subject in a later version; a calculator filled by hand](../shots/v200instsubj/later.png)

![A calculator with 4.7 MB: what fits, and what doesn't](../shots/v200instsubj/small.png)

![No room left; the Done page](../shots/v200instsubj/other.png)

## For Sayer to decide

1. **Coming from 1.0.x, someone who just presses Update gets A-level Maths only.** That is CG100+'s own rule, but Base-N's TOOLS were in 1.0.x and are now in
   Computer Science's file, so they go unless it is ticked. The page is shown once at that update, so nobody loses them unasked.
2. **At least one subject has to be ticked.** With an empty list CG100+ would ask again by itself.
3. **"Join the Discord"** is one line and one button in `src/ui.rs` (`DISCORD`), easy to take out.

## The four points

### 1. The page

It comes at a first install, when CG100+ is added, and once for whoever comes from 1.0.x. The ticks are, in this order: what was chosen in the
installer before; else the files that are there; else the usual ones.

- **A-level Maths has no size**: its file is always sent. Its tick only says whether CG100+ shows it.
- **Further Maths' size includes Computer Science's file**, because its Discrete needs it. Computer Science itself stays unticked.
- **Boards that aren't known are not guessed.** If CG100+ was put on by hand, no board is lit. Changing a subject then asks for the board first, because the
  answers replace the whole list on the calculator.

### 2. Sending and removing

CGSUBJ.TXT goes after the parts and before the core, as the format says, and only if somebody answered or changed a subject. An update alone, or
Python alone, doesn't send it: the list on the calculator stays.

Files of CG100+ that no version has any more (CGSCI.CGP of the test builds) go too. Before, they would have shown "damaged" for ever.

On 4.7 MB, what doesn't fit isn't ticked by itself, a tile that wouldn't fit says "No room", and the button stays off until it fits.

### 3. Updates

The choice is kept on the calculator, in the installer's own CGPLUS.INF, so another computer knows it. If the cable comes out, the repair sends the new answers too.

If the calculator has a later CG100+ than the app knows, "Your subjects" isn't offered. It would have put the older version back.

### 4. The list

`tools/cgplus-list.py` takes subject, level and boards from parts.json. It also knows giac's file (its own mark, 15 MB only), which this branch of CG100+ doesn't
build yet: checked with a stand-in.

Three ways were weighed:

| way | verdict |
|---|---|
| **ticks are subjects; the files follow from them** | **chosen**: it is what a student is asked, and a subject can have two files or share one |
| ticks stay files, with nicer titles | no: "Discrete" would be a tick of its own, and A-level Maths could not be left out by a GCSE student |
| the app has its own table of subjects | no: every new subject would need a new installer |

## From the inbox

- **The Linux crash** ("RefCell already borrowed", client.rs:1388) happens when the window is closed from its title bar. v110instfix had fixed it on this line of
  branches; 1.0.2 is still out with it. I read the rest of that file for the same mistake and found none.
  A new test, `tools/test-x11-use.py`, moves and minimises the window, changes light and dark, uses the file dialog, drops files, pastes and closes. With the window
  code of 1.0.2 it fails at the close, with the same message and line as the logs; the other steps pass there too. `make-dist.sh` runs it.
- **Join the Discord** is on the Done page, not on the one after Restore.
- **The new gint**: CG100+ was built again with it before the last suites.

## How it was checked

| what | result |
|---|---|
| installer's selftest, Linux | 357 ok, passed |
| the same with a real 2.0.0 build and a stand-in giac inside the app | 357 ok, passed |
| the same, Windows build under Wine | 354 ok, passed |
| `tools/fake-calc.py`: the real window with this build of CG100+; tiles and boards clicked; first install, other subjects later, update from 1.0.2, a cut-off update | 11 of 11 |
| `tools/test-x11-use.py` | 8 of 8 |
| the release tool, check only | list accepted |
| the CGSUBJ.TXT that walk left, read by CG100+ in the simulator | Edexcel and Physics ticked, file gone |

The selftest has a new section for all this. It pulls the cable at every step of a copy that brings new answers, with much room and with little: one press mends it each time.

![CG100+ after the installer's answers](../shots/v200instsubj/calculator.png)

**Not checked:** a real calculator (three lines in the device list); the window on Windows; a real download. These were quick builds, not the release build.

## Small things for CG100+'s parts list

Not changed here, because `parts-info.json` touches every suite:

- parts.json has GCSE Maths before Computer Science; CG100+ and PARTS-FORMAT.md have it last. The installer follows parts.json.
- The page shows no "about" lines: Python's ("Casio's MicroPython 1.9.4, and 1.29 with CG100+ extras on") isn't in a student's words. For the same
  reason giac's part needs a title a student understands.

## Branches

- installer: `v200instsubj` (all screens: shots/v200instsubj/ there, `all.png` is the same on one page)
- cg100-addins: `v200instsubj` (this report)

## For Criftal

Nothing.
