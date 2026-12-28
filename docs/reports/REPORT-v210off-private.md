# REPORT v210off-private: one tube for every power-off and start-up

**Release: 2.1. Not to be merged before Sayer has looked at the pictures. Checked in the simulator and on the emulated calculator. Nothing here has run on a real one.**

CG100+ with CRT is as it was, to the pixel and the tick. Every other style now closes the same way, with the same code. Shutter, Dissolve, Glitch, Rings, Theme and
Minimal are gone. CGOS.g3a is **228 bytes smaller** than main's (2,051,232 against 2,051,460): what went has paid for the new letters and the new tube, and little more.

![2.0.0 above, now below, beside CG100+ with CRT](../shots/v210off-private/now-against-new.png)

## Look at these first

Real speed; each has a `-slow` one beside it, four times slower. Four themes in each: Amber, OLED, Light, Femboy Dark. A GIF can't show a frame every 16 ms, so at real speed one in five is left out; the slow ones have all.

| Style | CRT | Fade |
|---|---|---|
| CG100+ | [real](../shots/v210off-private/off-cg100-crt.gif), [slow](../shots/v210off-private/off-cg100-crt-slow.gif) | [real](../shots/v210off-private/off-cg100-fade.gif), [slow](../shots/v210off-private/off-cg100-fade-slow.gif) |
| Your Screen | [real](../shots/v210off-private/off-your-screen-crt.gif), [slow](../shots/v210off-private/off-your-screen-crt-slow.gif) | [real](../shots/v210off-private/off-your-screen-fade.gif), [slow](../shots/v210off-private/off-your-screen-fade-slow.gif) |
| Name | [real](../shots/v210off-private/off-name-crt.gif), [slow](../shots/v210off-private/off-name-crt-slow.gif) | [real](../shots/v210off-private/off-name-fade.gif), [slow](../shots/v210off-private/off-name-fade-slow.gif) |
| Your Own File | [real](../shots/v210off-private/off-your-own-file-crt.gif), [slow](../shots/v210off-private/off-your-own-file-crt-slow.gif) | [real](../shots/v210off-private/off-your-own-file-fade.gif), [slow](../shots/v210off-private/off-your-own-file-fade-slow.gif) |

| Start-up | |
|---|---|
| CG100+ | [real](../shots/v210off-private/start-cg100.gif), [slow](../shots/v210off-private/start-cg100-slow.gif) |
| Fade | [real](../shots/v210off-private/start-fade.gif), [slow](../shots/v210off-private/start-fade-slow.gif) |
| CRT | [real](../shots/v210off-private/start-crt.gif), [slow](../shots/v210off-private/start-crt-slow.gif) |
| Your Own File | [real](../shots/v210off-private/start-your-own-file.gif), [slow](../shots/v210off-private/start-your-own-file-slow.gif) |

![CRT in the four themes](../shots/v210off-private/off-crt-themes.png)

## What changed

1. **Effects: CRT and Fade.** The other four went with their code, texts in six languages, search words and tests. Fade's frames are the same bytes as 2.0.0's.
2. **CG100+ with CRT.** Every frame is compared with 2.0.0's by its sum, in Amber and Light, with and without a name: all the same. In the emulator its frames come at the same times.
3. **CRT everywhere else.** The picture is squashed, gets brighter and takes the beam's colour; its top and bottom end softly; then the line with soft ends, then the dot. The colour is the theme's
   own (what is lit on HOME). On a light theme the picture gets darker towards that colour as it closes, so it never flashes white. One piece of code (`boot.c`) does the logo, the name and any picture.
4. **Name** is drawn anew: first letter big with scan lines and a glow in the theme's colour, the name in white beside it. Orbitron Black and Michroma, both SIL OFL, only the glyphs needed, 6,183 bytes packed,
   made by `cgos/tools/mknamefont.py`; licences in `docs/licences/` and NOTICE.md. Accents, one letter, digits and signs are drawn; a long name gets smaller, then only its first word is shown. Without a name the row isn't there.
5. **Start-up.** CG100+ comes on as a tube does, stands, then the screen comes through: finished 0.88 s after ON. CRT is the power-off's backwards. A key ends either at once. Great Sage, new on main, plays as it did.
6. **Old settings.** A gone effect is CRT, Theme and Minimal are CG100+, on the page and in what is shown. Tested from saved files with each old number.
7. **The settings page** plays the new ones in its small picture. ANIMATIONS.md, help and search follow.

![Start-up](../shots/v210off-private/start-themes.png)

![The page](../shots/v210off-private/settings.png)

## Every frame's time

The emulated calculator, SHIFT AC after a calculation, in ms. "Frames" are those of the closing itself. One tick is 16 ms; the trace counts whole ms, so a 17 is a rounded 16.

| Style, effect, theme | picture stands | between frames | dark |
|---|---|---|---|
| CG100+, CRT, Amber | 183 | 16, all | 974 |
| CG100+, Fade, Amber | 201 | 16, all | 601 |
| Your Screen, CRT, Amber | 113 | 16, all | 901 |
| Your Screen, CRT, Light | 120 | 16, all | 892 |
| Your Screen, CRT, OLED | 113 | 16, all | 900 |
| Your Screen, CRT, Femboy Dark | 134 | 16, all | 944 |
| Your Screen, Fade, Amber | 34 | 16, **one of 32** | 486 |
| Name, CRT, Amber | 177 | 16, all | 948 |
| Name, CRT, Femboy Dark | 184 | 16, all | 976 |
| Name, Fade, Light | 198 | 16, all | 580 |
| Your Own File (12 pictures), CRT, Amber | the file's own, 48 to 64 | 16, all | 1410 |
| Your Own File (12 pictures), Fade, Amber | the file's own, 48 to 64 | 16, all | 1060 |
| Your Own File, a photo, CRT, Light and Amber | 607 and 601 | 16, all | 1379 and 1392 |

- **The one late frame is Your Screen's Fade.** 2.0.0 has it too, and Fade was to stay as it is.
- **A photo stands for 0.6 s before it closes.** Its frames take about 70 ms each to draw. A picture's closing now starts only when the frames left will be ready in time; before that they stuttered.
- HOME, Settings, Catalog and a graph as the screen: also even, tested.
- Start-up: CG100+ and CRT every 16 ms in the tube. Fade has two gaps of 32 ms.

## Found on the way

- **The power-off in other add-ins could write to address 0** with CG100+'s picture: the OS hook had no room for the new tables. They now lie where its table area is free; v1pwrtest found it and passes. This was in this job's own code, never in a release.
- The new styles made each key's wait cost slightly more; put right, v200powertest is back at its number.

- **v210glideemutest fails one check of 18, here and on main** ("Light, held": 50.8 ms here, 50.7 on main 1ff50ee22's merge). While DOWN is held and the list scrolls, two frames now and then become one, by how the
  clock falls; with one small file more in storage main passes and with two it fails again. Not from this job, and left to the one who owns it.
- v200pridetest checked the flag as the sun of the style Theme. It checks now that CRT closes in each flag theme's own colour. Nonbinary's lit row is grey, so its beam takes the violet of its icons.

## How it was checked

- v200animtest has 317 checks (204 before): each style with both effects, frame times, old settings files read from storage, names, a photo, damaged files, a key in the middle, and no memory: each big allocation refused in turn.
- At their baseline after merging main: v200animalltest 68, v103powertest 43, v200powertest 182, v200boottest 177, v1pwrtest 46, v1hookstest 59, v200crashtest 71, greatsagetest 70, opt1test 408, latetest 2839, crithomefixtest 236.
  The full `run.sh --touched` ran before (313 suites, all at baseline but the two above) and runs again after this commit.
- All four builds compile. No warning is in the files of this job.
- The frames were looked at large in all four themes, and in Great Sage.

## Left as it is

- Another way would have been a tube for pictures beside the logo's. It would have been faster to write and would have drifted from the logo's. One tube cost more work on speed.
- `Casio` and `Off` are untouched.
- No other repository was changed; there are no branches elsewhere.

## Only a real calculator can tell

- Whether the beam's colour and the soft edges look right on the panel, most of all in Light.
- Whether the closing is as even there as in the emulator.
- The off in another add-in, with Name and with Your Screen.
