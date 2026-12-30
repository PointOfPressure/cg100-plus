# Password & Username, Link, CATALOG and the Periodic Table

All of this is there with the + on. With the + off, these screens are Casio's own.

## Password & Username

This is the row above CG100+ in System (`User Name` with the + off). The rest of System is as on `main`, except that
Start in CG100+ stays on while there is a password.

![The row in System, and its page](../shots/casio/system-password.png)

![Making a password](../shots/casio/password-make.png)

To make a password:

1. HOME > System > Password/Username, then `OK` on Password.
2. Choose 4, 6 or 8 digits, or Custom (4 to 16 letters or digits).
3. Type it twice. After a custom one, press `EXE`.
4. Write down the 12-digit recovery code. It is shown only this once. Press `OK`.

Start in CG100+ is then turned on, and it stays on while there is a password.

![The lock screen, and TOOLS for a forgotten password](../shots/casio/password-lock.png)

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

![Link](../shots/casio/link.png)

HOME > Link has `main`'s four rows, each with a line that says what it is for: USB Flash, OS Update, Screen Receiver (Beta) and
When plugged in. The line under the title says what the cable is doing. When plugged in decides what a cable does on the other
screens: Ask, Nothing or Remote.

**Screen Receiver** asks how:

1. **Official software**: CASIO's Screen Receiver on the computer, as on `main`.
2. **Our software (faster)**: a protocol of our own that sends only what changed. The computer runs `tools/screenview_pc.py`.
3. **Receive PC screen**: the other way round, the computer's screen on the calculator. The computer runs `tools/screenrecv_pc.py`.

How it works and what was measured: [REPORT-screenreceiver-smooth.md](../reports/REPORT-screenreceiver-smooth.md).

With a password set, nothing opens for a cable until the password has been typed.

## CATALOG: Sci Constants and Formulae

![CATALOG > Sci Constants](../shots/casio/catalog-constants.png)

In Calculate press `CATALOG`, then `A` for Sci Constants. Choose a group, then a constant. `OK` puts it in the line.
With Country set to International, Sci Constants is row 6.

![CATALOG > Formulae](../shots/casio/catalog-formulae.png)

The row after it is Formulae: the formula booklet, what to know by heart, the GCSE sheet, the unit circle and exact
values. They are the screens `main` has in Database. Exam Board in Calculate's `SETTINGS` picks AQA or Edexcel.

## Periodic Table

![The table, zoomed in, an element, and TOOLS](../shots/casio/periodic-table.png)

HOME > Periodic Table (`ALPHA` and its letter, or choose it). It is Casio's table, opened directly.

- The arrow keys move, `OK` shows the element, `+` and `-` zoom.
- `TOOLS` has Series, Clear, Store, Initialize Weight and Search.

## How it was tested

Everything here ran in the PC simulator with an OS 02.20 image. Each suite is in `cgos/tests/`.

| Suite | What it covers |
|---|---|
| `locktest` | the password's files and hashes, wrong tries, the recovery code, Exam Mode, damaged files |
| `v110linktest`, `v200usbtest` | `main`'s own: cables in and out, chargers, a computer, sleep, power off |
| `cntrytest`, `searchtest`, `homesearchtest` | CATALOG's order in each country, and search |
| `v110learntest` | Formulae |
| `v1dbtest` | the Periodic Table and the constants against frames of the real OS |
| `v103themetest`, `theme3test` | these screens in every theme |

**Not tested on a real calculator:** any of it in this version. That matters most for the password at power-on.
