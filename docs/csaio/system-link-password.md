# System, Password & Username, Link, CATALOG and the Periodic Table

All of this is there with the + on. With the + off, these screens are Casio's own.

## System

![System, its first and last rows](../shots/csaio/system-menu.png)

HOME > System. `UP` and `DOWN` choose a row, `OK` opens it, `BACK` goes back. On a row with a switch, `OK` flips it.

| Row | What is in it |
|---|---|
| Display | Theme, Full Screen, Backlight Level, Backlight Duration, Large Text, Colour-blind Safe, Question on HOME, Menu Animations |
| Power | Auto Power Off (1 minute to 3 hours), Power-off Effect, Power Mode, Start in CG100+ |
| Battery | Battery Type, Battery Warning, Battery Log |
| Language, Country, Capture Format | a list opens over the menu, and the row shows the value |
| CSV Format | Separator, Decimal Separator, Import Sub Name |
| Password & Username | see below |
| Version | the OS, CG100+, how to update the OS, the licence |
| Reset | Settings, Main Memory, Storage Memory, Main&Storage, Initialize All |

![Display (top and end), Power and Battery](../shots/csaio/system-pages.png)

- The maths settings (Answer Form, Unlimited Integers, Exam Board and so on) are in Calculate: press `SETTINGS`.
- `CATALOG` on HOME finds any of these rows by name. `EXE` opens the page with that row lit.
- Start in CG100+ is saved as soon as you flip it, so the next start already follows it.
- Backlight Duration goes from 10 seconds to 10 minutes. It is never longer than Auto Power Off: when you pick a shorter
  Auto Power Off, a box says that the Backlight changed with it.
- On OS 02.00 Backlight Level is left out: where that OS keeps it is not known.

## Password & Username

![Making a password](../shots/csaio/password-make.png)

To make a password:

1. HOME > System > Password & Username, then `OK` on Password.
2. Choose 4, 6 or 8 digits, or Custom (4 to 16 letters or digits).
3. Type it twice. After a custom one, press `EXE`.
4. Write down the 12-digit recovery code. It is shown only this once. Press `OK`.

Start in CG100+ is then turned on, and it stays on while there is a password.

![The lock screen, and TOOLS for a forgotten password](../shots/csaio/password-lock.png)

- CG100+ asks for the password when it starts and after `ON`.
- With no key for one minute, the lock screen turns the calculator off.
- After 5 wrong tries you wait 30 seconds, then 1, 5 and 15 minutes. Turning it off does not shorten the wait.
- Forgot it? Press `TOOLS`, type the recovery code and choose a new password.
- `OK` on Password, once there is one, offers Change Password, New Recovery Code and Delete Password.
- Username and Organization are Casio's own User Name, kept in the OS. `ALPHA` changes between abc, ABC and 123. With a
  password on, changing them asks for it first.

### What the password does not do

- It asks before CG100+ opens. It does not encrypt anything: someone with a computer may
  still be able to read or erase the storage.
- It needs an OS and loader that can start CG100+ at power-on. If they can't, CG100+ says so.
- In Casio's Exam Mode it does not ask. To know that, it reads the OS's own record of Exam Mode (`cgos/src/exam.h`).
  It only reads it. `main` has a test, `tests/noexamtest.py`, that keeps the old exam check out of CG100+. This is a new
  use, so please say if you would rather not have it.
- If both of its files are damaged, the lock turns itself off and says so.

## Link

![Link with no cable, with a cable, and with a computer](../shots/csaio/link.png)

HOME > Link. The line at the top changes by itself:

- **USB: Not connected**: no cable.
- **USB: Cable in**: a cable, but no computer has answered. A charger stays like this.
- **USB: Connected**: a computer has answered.

| Key | What it does |
|---|---|
| `1` USB Flash | the calculator's files show up as a drive on the computer |
| `2` OS Update | asks first, then starts the OS's update mode |
| `3` Select Connection Mode | opens the OS's own box |

**On every other screen a cable opens nothing.** This is a choice, and it differs from `main`. The processor can sleep
between key presses with a cable in. Before, a due look for the cable kept the key wait running without a pause.

Because of that, a tool on a computer (`cg100-remote`, or the installer's update by cable) can only connect if CG100+ was
started with the cable in, or after Link has been opened. My Files > `TOOLS` > Add files still opens the OS's box when the
cable goes in, because that page asks for the cable.

## CATALOG: Sci Constants and Formulae

![CATALOG > Sci Constants](../shots/csaio/catalog-constants.png)

In Calculate press `CATALOG`, then `A` for Sci Constants. Choose a group, then a constant. `OK` puts it in the line.
With Country set to International, Sci Constants is row 6.

![CATALOG > Formulae](../shots/csaio/catalog-formulae.png)

The row after it is Formulae: the formula booklet, what to know by heart, the GCSE sheet, the unit circle and exact
values. They are the screens `main` has in Database. Exam Board in Calculate's `SETTINGS` picks AQA or Edexcel.

## Periodic Table

![The table, zoomed in, an element, and TOOLS](../shots/csaio/periodic-table.png)

HOME > Periodic Table (`ALPHA` and its letter, or choose it). It is Casio's table, opened directly.

- The arrow keys move, `OK` shows the element, `+` and `-` zoom.
- `TOOLS` has Series, Clear, Store, Initialize Weight and Search.

## How it was tested

Everything here ran in the PC simulator with an OS 02.20 image. Each suite is in `cgos/tests/`.

| Suite | What it covers |
|---|---|
| `set2test`, `v101settest`, `boot1test`, `v1imptest`, `apps1test`, `clk1test` | System's rows, that they fit, that they are saved, and search |
| `locktest` | the password's files and hashes, wrong tries, the recovery code, Exam Mode, damaged files |
| `linktest`, `v110linktest` | cables in and out, chargers, a computer, sleep, power off, and that no other screen opens a box |
| `cntrytest`, `searchtest`, `homesearchtest` | CATALOG's order in each country, and search |
| `v110learntest` | Formulae |
| `v1dbtest` | the Periodic Table and the constants against frames of the real OS |
| `v103themetest`, `theme3test` | these screens in every theme |

`v101settest` and `clk1test` ran only in part: some of their checks need Casio's stock OS images or tools that were not on
the computer used. Every check they made in the simulator passed.

**Not tested on a real calculator:** this merged version of all of it. That matters most for Link and sleep with a real
cable, and for the password at power-on.
